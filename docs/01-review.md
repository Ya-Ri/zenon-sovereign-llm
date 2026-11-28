# 01 — Review and honest limitations

Credit: **Alexey Fateev / `alesha-pro`**, `llm.asm · 02-baremetal-os` (MIT). Reviewed by OpenCode `[SRC:VM]` on 2026-11-28 for vdesk.space.

## What is claimed

- Stripped Multiboot ELF of **24,252 bytes**, written from scratch in x86-64 NASM. No Linux, Windows, C, Rust, libc, or general-purpose kernel.
- Boots in **74–94 ms** to an interactive `asm-llm>` prompt with persistent multi-turn KV-cache.
- Maps a ~614–649 MiB Qwen3-0.6B `.asmbin` zero-copy from physical RAM using **2 MiB huge pages**.
- Wakes all cores via ACPI MADT + Local APIC INIT-SIPI-SIPI; handwritten VGA, PS/2 keyboard, and COM1 serial drivers.
- Author-reported greedy Q8_0 CPU decode on EPYC 7642: **23.67 / 78.89 / 118.08 / 134.94 tok/s** at 1 / 4 / 8 / 16 threads, claimed **+42 / +54 / +46 / +31%** over llama.cpp Linux.
- Diskless Proxmox demo on Xeon E5-2670 v3: ~**55 tok/s** decode, ~**87 tok/s** prefill in 2 GiB RAM.

All numbers are author-reported on author-selected hardware. They are a reason to benchmark, not a reason to migrate.

## What it is not

| Limitation | Consequence for vdesk.space |
|---|---|
| **No GPU path at all** | A GPU will run laps around even the cleanest CPU implementation. Hand-written x86 assembly cannot address tensor cores or HBM bandwidth. To "destroy CUDA" you would need a comparable hand-written GPU kernel/runtime effort — a different project. This does not beat CUDA today. |
| No POSIX, no networking stack, no TLS | Cannot serve HTTPS, cannot sit behind NPMplus, cannot authenticate, cannot be multi-tenant. |
| Single model, greedy path | No dynamic model switching, tool/function calling, streaming API, or OWUI-compatible endpoint. |
| No isolation / sandboxing | Bare metal means one workload owns the machine. Not acceptable for production fleet hardware. |
| Author-only benchmarks | Need independent reproduction on our own Xeon D-1531 before believing the deltas. |
| x86-64 only | Cannot boot on ARM Android phones; the single-APK path needs a separate on-device runtime. |

## The OS overhead point — well taken

> "OS always has overhead ... we get used to it so much not knowing how much of it is there."

Correct. Generality is useful, but not free. Linux accumulated scheduler, VFS, network, cgroup, syscall, page-fault, and TLB costs over decades. The bare-metal result is essentially a **measurement instrument**: it tells us how much of our inference time is model math versus general-purpose OS machinery.

The missing experiment the operator asked for: **llama.cpp vs llama.cpp without the OS overhead**. We cannot literally delete the OS under llama.cpp, but we can isolate the overhead with a control ladder — see [docs/07-benchmark-plan.md](07-benchmark-plan.md):

1. bare-metal asm kernel (author's upper-bound reference);
2. minimal static llama.cpp on a tiny initramfs, `isolcpus`/`nohz_full`, pinned IRQ, 2 MiB huge pages, no container, no daemons;
3. same llama.cpp in a lean Docker container on the same kernel;
4. full normal Linux distribution with our production services.

The delta between (2) and (4) is the OS-overhead tax; the delta between (1) and (2) is the "general-purpose runtime" tax beyond the kernel itself.

## MPP echo

The operator's Teradata/MPP intuition is useful: slice work across small units, ask in parallel, join by stream. For **multi-request throughput**, independent shards each holding the full small model are a natural fit. For **a single request**, splitting by dimension groups is closer to tensor/pipeline parallelism and needs careful KV/all-reduce handling — see [docs/06-mpp-sharding.md](06-mpp-sharding.md).

## Verdict

Impressive as a special-purpose demonstration and a valuable overhead probe. **Not a drop-in replacement** for the vdesk LLM stack. Keep the ideas — huge pages, zero-copy weights, lean runtime, measured overhead — and discard the "delete Linux everywhere" framing. Lab only, isolated, after approval.
