# 07 — Benchmark plan

The missing comparison the operator asked for: **llama.cpp vs llama.cpp without the OS overhead**, plus a GPU baseline to keep the CPU result honest.

## Control ladder

| Rung | Setup | What it isolates |
|---|---|---|
| 1 | Bare-metal asm kernel (upstream) | Author's upper bound: no general-purpose OS |
| 2 | Minimal static llama.cpp on tiny initramfs; `isolcpus`, `nohz_full`, pinned IRQs, 2 MiB huge pages, no container, no daemons | "llama.cpp without the OS overhead" approximation |
| 3 | Same llama.cpp build, lean Docker container, huge pages mounted | Container tax |
| 4 | Full Linux distro with normal vdesk services | Real-world OS tax |

The delta 2→4 is the OS-overhead tax. The delta 1→2 is the general-purpose runtime tax beyond the kernel.

## Controls

- Same physical host, same CPU frequency governor, same core affinity, same Qwen3-0.6B Q8_0 weights, same prompt set, same context length, greedy decoding.
- Run each rung 5+ times; discard warm-up. Report median and p95, not just best.
- Pin IRQs away from benchmark cores; disable turbo if unstable.
- Confirm 2 MiB huge pages actually allocated (`/proc/meminfo`, `HugePages_Free`).
- Record page faults, TLB misses, context switches and syscalls with `perf stat`.

## Metrics table template

| Rung | Prefill tok/s | Decode tok/s | p50 latency | p99 latency | cycles/token | page faults | TLB misses | parity |
|---|---|---|---|---|---|---|---|---|
| 1 bare metal | | | | | | n/a | n/a | |
| 2 static minimal | | | | | | | | |
| 3 container | | | | | | | | |
| 4 full Linux | | | | | | | | |
| GPU (CUDA) | | | | | | | | |

## GPU baseline (separate, honest)

Run llama.cpp with `LLAMA_CUDA=1` on any available GPU host. This is not a fair contest with the x86 kernel — it is a reality check. If a GPU gives 5–20x decode, we say so plainly: the assembly work is an elegant CPU/runtime study, not a CUDA killer.

## Deliverable

A markdown report with raw tables, scripts, and environment details in this repo. No screenshots-only claims. Reproducibility beats headlines.
