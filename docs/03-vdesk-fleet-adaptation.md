# 03 — vdesk fleet adaptation

Target: expose Zenon-lab capability to the fleet **without touching the public perimeter** or changing model defaults.

## Fleet map

| Source tag | Component | Role in Zenon plan |
|---|---|---|
| `[SRC:VM]` | PVE `10.10.10.1`, Xeon D-1531, 6 online cores, AVX2/FMA/F16C | Hosts isolated lab VM 250; benchmark control host |
| `[SRC:VM]` | pfSense `192.168.10.100` / WAN `10.10.10.100` | Untouched. No firewall change, no WAN 11000 |
| `[SRC:VM]` | NPMplus `172.16.10.233` | Public TLS terminates here; lab never exposed |
| `[SRC:NCAIO]` | Nextcloud AIO / VM108 `172.16.10.199` | HA + Music Assistant containers; dashboard widget |
| `[SRC:OWUI]` | OpenWebUI `172.16.10.214` / `y.vdesk.space` | Chat client; optional lab backend via internal bridge |
| `[SRC:HA]` | `hass.vdesk.space` | HA core `music_assistant` integration; fleet device view |
| `[SRC:SENTINEL]` | automation `aut_22297e5c8001kNqV2lgc0nZ7A3` | Low-bandwidth read-only watch |

## Rules

1. Lab VM 250: isolated bridge, diskless, 2 GiB fixed RAM, balloon off, ≤6 vCPUs, serial console only, **no WAN**, no production data.
2. Public HTTPS/443 and the TCP/UDP 443 OpenVPN split remain exactly as-is.
3. No BBB/Talk restarts. No provider/default/credit changes. No paid image fallback.
4. `gpt-6-luna` remote stays default everywhere except image generation; `local-hermes.gpt-6-luna` stays the local fallback.
5. Secrets stay server-side; fingerprints only in docs and email.
6. Provenance tag every action and report.

## Internal bridge pattern

```text
OWUI / Hermes ──▶ internal bridge (/v1/chat/completions) ──▶ Zenon lab (optional)
                         │
                         └──▶ default: gpt-6-luna remote / local-hermes fallback
```

The bridge is an internal-only OpenAI-compatible endpoint. It must not be published through NPMplus. See [examples/api-bridge.py](../examples/api-bridge.py).

## Acceptance criteria before any integration

- Reproducible tok/s table on our own hardware, including the OS-overhead control ladder.
- No measurable regression on production HA/MA/Talk/BBB.
- Explicit operator approval.
- Rollback: disable bridge, leave defaults unchanged.
