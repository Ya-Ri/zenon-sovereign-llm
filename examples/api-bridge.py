#!/usr/bin/env python3
"""Internal OpenAI-compatible bridge.

Routes /v1/chat/completions to the default fleet provider, with an opt-in
Zenon lab backend. No secrets in code; keys come from the environment.
Never expose this service through NPMplus or WAN.

Env:
  DEFAULT_URL   default OpenAI-compatible upstream (remote Hermes / 1agent)
  DEFAULT_KEY   key for default upstream (server-side only)
  LAB_URL       optional internal Zenon lab URL
  LAB_MODEL     model name to request from the lab
  PREFER_LAB    "1" to try lab first (default "0")
  BIND          bind address (default 127.0.0.1)
  PORT          port (default 8766)
"""
import json
import os
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DEFAULT_URL = os.environ.get("DEFAULT_URL", "")
DEFAULT_KEY = os.environ.get("DEFAULT_KEY", "")
LAB_URL = os.environ.get("LAB_URL", "http://127.0.0.1:8099/v1/chat/completions")
LAB_MODEL = os.environ.get("LAB_MODEL", "qwen3-0.6b")
PREFER_LAB = os.environ.get("PREFER_LAB", "0") == "1"
BIND = os.environ.get("BIND", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8766"))


def call(url, payload, key=""):
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.status, r.read()


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path.rstrip("/") not in ("/v1/chat/completions", "/chat/completions"):
            self.send_error(404)
            return
        n = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(n) or b"{}")
        payload.setdefault("stream", False)

        lab_payload = dict(payload)
        lab_payload["model"] = LAB_MODEL
        targets = (
            [(LAB_URL, lab_payload, ""), (DEFAULT_URL, payload, DEFAULT_KEY)]
            if PREFER_LAB
            else [(DEFAULT_URL, payload, DEFAULT_KEY), (LAB_URL, lab_payload, "")]
        )
        last_err = None
        for url, body, key in targets:
            if not url:
                continue
            try:
                status, raw = call(url, body, key)
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(raw)
                return
            except Exception as exc:  # do not log keys or payloads
                last_err = type(exc).__name__
        self.send_response(502)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"error": "upstream unavailable", "detail": last_err}).encode())

    def log_message(self, fmt, *args):
        # Sanitized: no URLs with keys, no bodies.
        print("[zenon-bridge] " + (fmt % args).split("?")[0])


if __name__ == "__main__":
    print(f"[zenon-bridge] internal only on {BIND}:{PORT}; prefer_lab={PREFER_LAB}")
    ThreadingHTTPServer((BIND, PORT), Handler).serve_forever()
