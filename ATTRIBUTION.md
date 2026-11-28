# Attribution

Zenon is an original review/adaptation scaffold by Ya-Ri for the vdesk.space fleet. Credit belongs where it is due:

- **Alexey Fateev / `@superalesha` / `alesha-pro`** — original `llm.asm` work, including `02-baremetal-os`, the 24,252-byte pure x86-64 NASM Multiboot kernel that boots directly into Qwen3-0.6B inference. Upstream repository: **https://github.com/alesha-pro/llm.asm** . Phase 2 post: **https://github.com/alesha-pro/llm.asm/blob/main/02-baremetal-os/README.md** . Our grounded review of his post: [docs/09-upstream-post-review.md](docs/09-upstream-post-review.md). Upstream license: **MIT**.
- **Qwen team / Alibaba** — Qwen3-0.6B model family.
- **llama.cpp contributors** — reference CPU/GPU inference runtime used as our baseline.
- **Firebase AI Logic team** — cloud Gemini access from apps (optional path).
- **Android / llama.cpp / MLC / ExecuTorch communities** — on-device mobile runtime options for the single-APK path.

Zenon does **not** vendor upstream binaries, ISO images, or model weights. It documents how we evaluate, isolate, and expose the *ideas* safely inside vdesk.space.

See [docs/01-review.md](docs/01-review.md) for the claim summary and honest limitations.
