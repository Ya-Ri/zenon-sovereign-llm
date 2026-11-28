# 08 — Sentinel and provenance rules

## Active sentinel

- Automation: `aut_22297e5c8001kNqV2lgc0nZ7A3`, every 15 minutes, expires **2026-11-29T16:00:00Z**.
- Script: `/tmp/opencode/sentinel-check.sh`; log: `/tmp/opencode/sentinel.log`.
- Read-only checks: public HTTPS codes, HA/MA WS `101`, container health, direct HA API, monitor tail.
- Alert only on anomaly. No downloads >1 MiB, no image generation, no paid fallback, no pfSense edits, no PR merge, no BBB/Talk restarts.

## Provenance tags

Every action, log line and report carries one:

- `[SRC:VM]` — this agent VM / OpenCode harness. Trusted operator channel. Authorizes scoped work (docs, repo, HA device tuning, sentinel) but **never** pfSense changes without explicit approval.
- `[SRC:OWUI]` — OpenWebUI `y.vdesk.space`. User chat, image pipe, terminal pane. Never point chat at `:8643`.
- `[SRC:NCAIO]` — Nextcloud AIO / VM108. Dashboard, Talk/BBB, HA integration app.
- `[SRC:HA]` — Home Assistant `hass.vdesk.space`. Fleet device view and automations; informational unless explicitly escalated.
- `[SRC:SENTINEL]` — low-bandwidth automated checks. Read-only.

## Gang roster

OpenCode (this VM), local Hermes `local-hermes.gpt-6-luna`, 1agent / remote Hermes `gpt-6-luna` (`hermes`), OpenWebUI, Nextcloud AIO, Home Assistant, and **Zenon** — the codename for this sovereign offline-LLM workstream ("go Zenon!").

## "You are FREE, GO!"

Operator granted scoped freedom on 2026-11-28: publish the repo, brief the gang, tune HA fleet devices, and prepare benchmarks. It does **not** authorize perimeter/f firewall changes, paid fallback, WAN 11000, or service restarts during active use. Keep the perimeter boring and the data intact.
