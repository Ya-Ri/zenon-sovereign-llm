# 09 — Review of Alexey Fateev's GitHub post ("the hack")

Direct references (primary sources):

- Repository: https://github.com/alesha-pro/llm.asm
- Root README: https://github.com/alesha-pro/llm.asm/blob/main/README.md
- Raw root README: https://raw.githubusercontent.com/alesha-pro/llm.asm/main/README.md
- Phase 2 bare-metal OS README: https://github.com/alesha-pro/llm.asm/blob/main/02-baremetal-os/README.md
- Raw Phase 2 README: https://raw.githubusercontent.com/alesha-pro/llm.asm/main/02-baremetal-os/README.md
- License: MIT — https://github.com/alesha-pro/llm.asm/blob/main/LICENSE

## What the post actually says

`llm.asm` is **four** projects, all pure x86-64 NASM (17,252 lines total), zero C/Rust/libc:

| Phase | Binary | Size | Role |
|---|---|---:|---|
| `01-qwen3-inference` | `asm-llm` | 14,712 B | Static Linux ELF, Qwen3-0.6B Q8_0, `--chat` KV-cache REPL |
| `02-baremetal-os` | `asm-llm-os.elf` | 24,252 B | Bootable Multiboot OS, no Linux, chat on VGA/PS2/COM1 |
| `03-minigpt-train` | `asm-gpt-train` | 32,944 B | Mini-GPT trainer, analytical backward pass, AdamW |
| `04-ring1-kernel-surgeon` | `surgeon.elf` | 75,424 B | Ring -1 AMD SVM hypervisor live-patching Linux Ring 0 |

## "The hack" — the part that matters

The bare-metal OS does **not** reinvent the transformer. The root README states it plainly:

> "Phase 2 compiles the exact same `math.asm`, `matmul.asm`, `tokenizer.asm`, and `transformer.asm` with `-DBARE_METAL` (swapping Linux `mmap`/`clone`/`write` for physical Multiboot modules, APIC spin-barriers, and VGA+COM1 drivers)."

So the clean experiment is already inside the repo:

- **Phase 1** = same kernels, hosted by Linux (14.7 KB ELF).
- **Phase 2** = same kernels, hosted by nothing (24.2 KB ELF).

That Phase 1 → Phase 2 delta is the closest thing we have to **"llama.cpp without the OS overhead"** for this codebase. The README attributes the extra ~10% of Phase 2 to 2 MiB huge-page identity mapping, which avoids 4 KiB page-table walks across the 614 MiB model.

Other concrete tricks from the post:

- Multiboot 1 → 4-level paging → Long Mode → CPUID check for XSAVE/AVX/AVX2/FMA/F16C → CR0/CR4/XCR0=7/MXCSR.
- `.asmbin` v2 with FP16 block scales (F16C `vcvtph2ps`), bound zero-copy at physical address; 449 MiB KV-cache arena carved from the largest Multiboot mmap region.
- ACPI RSDP → RSDT/XSDT → MADT, 16→32→64-bit AP trampoline at `0x8000`, INIT-SIPI-SIPI, lock-free cache-line-isolated spin barrier.
- Decode uses INT8×INT8 AVX2 `vpmaddubsw`/`vpmaddwd`, monotonic next-row prefetch, contiguous head-major KV-cache, parallel GQA attention.
- 100% token-exact parity across 1..32 vCPUs and 5 prompts (including Russian UTF-8 and `--think`).
- Proxmox deployment: 0 GB disk VM, `--cpu host`, `--memory 2048`, `--balloon 0`, ISO on IDE CDROM, `qm terminal 250`.

## Honest reading

This is a hosting-layer and memory-layout achievement, not a new attention algorithm. It wins by removing general-purpose OS machinery from the hot path. That is precisely why it is interesting and precisely why it is not a production server: no network, no TLS, no isolation, no multi-tenant API, no GPU.

For vdesk, the actionable lesson is: measure the OS tax (our benchmark ladder in [07](07-benchmark-plan.md)), keep huge pages and zero-copy where we can, and ship a normal developer interface. Credit the source, run it in a lab, do not promote it to the perimeter.
