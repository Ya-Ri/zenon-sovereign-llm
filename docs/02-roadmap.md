# 02 — Practical roadmap: from record score to developer utility

Principle from the operator: translate experimental achievements into **practical solutions developers can easily utilize**, rather than simply achieving record-breaking test scores.

## Phase 0 — Sentinel (active now)

- Read-only checks only. No ISO download (~661 MiB), no VM creation, no restarts, no perimeter edits.
- Log at `/tmp/opencode/sentinel.log`; automation `aut_22297e5c8001kNqV2lgc0nZ7A3` runs every 15 min, expires 2026-11-29T16:00Z.
- Publish this repo, brief the gang, and prepare the benchmark harness. No production impact.

## Phase 1 — Reproduce (after explicit approval)

1. Create isolated lab VM on PVE `10.10.10.1`: VMID 250, diskless, 2 GiB fixed RAM, balloon off, host CPU, ≤6 vCPUs (Xeon D-1531 has 6 online cores, AVX2/FMA/F16C present), serial console only, isolated bridge, **no WAN**.
2. Boot upstream ISO from local storage after bandwidth window ends. Capture boot time, `asm-llm>` prompt, multi-turn parity output.
3. Compare against llama.cpp Qwen3-0.6B Q8_0 on the *same* host with identical frequency/affinity/huge pages.

## Phase 2 — Isolate overhead

Run the four-rung control ladder from [07-benchmark-plan.md](07-benchmark-plan.md). Report cycles/token, prefill, decode, p50/p99 latency, page faults, TLB misses, and context resets. Publish raw tables — not just peak tok/s.

## Phase 3 — Wrap, do not replace

- Provide a narrow **internal** OpenAI-compatible bridge ([examples/api-bridge.py](../examples/api-bridge.py)) so Hermes/OWUI can call the lab as an *optional* backend.
- Keep `gpt-6-luna` remote default and `local-hermes.gpt-6-luna` fallback unchanged. No provider/default/credit changes without approval.
- Never expose the lab through NPMplus or WAN 443.

## Phase 4 — Developer surfaces

- Docker image pattern: [04-dockerization.md](04-dockerization.md).
- App path: Firebase AI Logic cloud fallback OR single offline APK: [05-firebase-apk.md](05-firebase-apk.md).
- SDK/CLI example, benchmark harness, and reproducible Compose file.

## Phase 5 — Research branches

- GPU-native experiment (separate project; not assembly-portable).
- MPP-style sharding experiment: [06-mpp-sharding.md](06-mpp-sharding.md).
- Offline AI-first app/security-workflow patterns ("offline CAI OS in the making").

## Decision gate

If the win does not survive our own benchmark, keep the optimization ideas and drop the binary. If it does, integrate only behind an internal bridge with explicit approval. **Go sovereign, preserve the perimeter.**
