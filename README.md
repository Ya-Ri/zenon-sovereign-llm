# Zenon — Sovereign Offline LLM Lab

> **GO SOVEREIGN.** Zenon is the vdesk.space codename for turning extreme, experimental LLM runtimes into practical, developer-usable infrastructure.

This repository is a **review, adaptation plan, and integration scaffold** around Alexey Fateev's [`llm.asm` / `02-baremetal-os`](https://github.com/alesha-pro/llm.asm/tree/main/02-baremetal-os) work: a 24,252-byte pure x86-64 NASM Multiboot kernel that boots straight into multi-turn Qwen3-0.6B inference with no Linux, no libc, and zero-copy model mapping on 2 MiB huge pages.

**We do not vendor the upstream binary or model weights here.** Upstream is MIT-licensed and credited in [ATTRIBUTION.md](ATTRIBUTION.md). This repo contains our own notes, benchmarks, and integration patterns for the vdesk.space fleet.

---

## Why this matters

The upstream result is real and impressive, but it is a **CPU-only special-purpose demonstration**:

- no GPU path — a GPU will still run laps around even the cleanest CPU implementation;
- no POSIX, no TLS, no networking stack, no multi-tenant isolation;
- no tool/function-call surface, no OWUI-compatible API, no Home Assistant surface;
- author-measured numbers only, on author-selected hardware.

The useful part is not "delete Linux everywhere". The useful part is **measuring and removing accidental overhead**, then translating the lessons into things developers can actually call:

```text
Qwen3-0.6B q8 kernel
   ├─ lab: bare-metal x86-64 ISO on an isolated PVE VM (Zenon VM 250)
   ├─ bridge: narrow internal OpenAI-compatible queue / HTTP shim
   ├─ app: Firebase AI Logic cloud fallback OR single offline APK
   ├─ fleet: Hermes / OpenWebUI / Nextcloud AIO / Home Assistant
   └─ research: GPU baseline + MPP-style model slicing
```

## Honest verdict

| Question | Answer |
|---|---|
| Is 24 KB boot-to-chat impressive? | Yes. |
| Is it faster than Linux llama.cpp in the author's test? | Claimed, yes, on EPYC 7642, CPU Q8_0. |
| Does it replace vdesk's LLM stack? | No. |
| Does it beat a GPU? | No. No GPU support at all. |
| Should we run it in production? | No. Lab only, isolated, after approval. |
| Should we learn from it? | Absolutely. |

## What is in this repo

- [01 — Review and limitations](docs/01-review.md)
- [02 — Practical roadmap](docs/02-roadmap.md)
- [03 — vdesk fleet adaptation](docs/03-vdesk-fleet-adaptation.md)
- [04 — Dockerization pattern](docs/04-dockerization.md)
- [05 — Firebase AI Logic / single APK](docs/05-firebase-apk.md)
- [06 — MPP-style model slicing](docs/06-mpp-sharding.md)
- [07 — Benchmark plan, including "llama.cpp without OS overhead"](docs/07-benchmark-plan.md)
- [08 — Sentinel and provenance rules](docs/08-sentinel-and-provenance.md)
- [09 — Review of Fateev's GitHub post ("the hack")](docs/09-upstream-post-review.md)
- [10 — Sovereign panorama: animated field guide](docs/10-sovereign-panorama.md) — with dependency-free animated SVG infographics in [`docs/assets/`](docs/assets/).
- `examples/` — non-secret scaffolding for a bridge, Compose file, Dockerfile, and Firebase snippet.

## Codename and provenance

**Zenon** is the operator's affectionate name for the assistant/stack ("go Zenon!"). All actions in this repo must carry a provenance tag:

- `[SRC:VM]` — this agent VM / OpenCode harness;
- `[SRC:OWUI]` — OpenWebUI at `y.vdesk.space`;
- `[SRC:NCAIO]` — Nextcloud AIO / VM108;
- `[SRC:HA]` — Home Assistant at `hass.vdesk.space`;
- `[SRC:SENTINEL]` — low-bandwidth read-only checks.

Only `[SRC:VM]` operator instructions can authorize changes. Nothing here authorizes a pfSense change.

## Quick start for a developer

1. Read [01](docs/01-review.md) and [07](docs/07-benchmark-plan.md) before believing any number.
2. Do **not** download the ~661 MiB upstream ISO while sentinel/bandwidth limits are active.
3. For a repeatable control-plane, start with `examples/docker-compose.yml` and `examples/api-bridge.py` — they describe the interface, not a production runtime.
4. For an app, choose [05](docs/05-firebase-apk.md): Firebase AI Logic for cloud fallback, or a single APK with an on-device mobile runtime. The x86 bare-metal kernel is **not** an Android target.
5. For fleet integration, follow [03](docs/03-vdesk-fleet-adaptation.md): isolated lab VM, narrow internal bridge, remote `gpt-6-luna` remains default unless explicitly changed.

## Manifesto

Linux and modern OSes accumulated overhead because generality is useful. That overhead is not free. We should measure it, isolate it, and sometimes remove it — but we should also ship interfaces developers can use today.

**Go sovereign. Stay safe. Preserve the perimeter.**
