# 10 — Sovereign panorama: animated field guide

This is the visual companion to the whole repo. Every diagram is a small, dependency-free SVG with CSS motion and a `prefers-reduced-motion` off switch. No external CDN, no web font, no tracking, no image-generation quota.

> **Go sovereign. You are FREE, GO.**

## 1. The loop

![Animated sovereign control loop](assets/sovereign-loop.svg)

The interesting part of [`llm.asm`](https://github.com/alesha-pro/llm.asm) is not that it deletes an operating system. It is that it proves the **kernel work and the host tax can be separated**. Zenon keeps that separation as a design rule:

1. benchmark the kernel path,
2. wrap it in the smallest possible bridge,
3. expose a normal developer interface,
4. measure again,
5. keep the perimeter intact.

Credit: **Alexey Fateev / `@alesha-pro`**, MIT-licensed upstream. Our grounded review of his post is in [09](09-upstream-post-review.md).

## 2. The OS-overhead ladder

![Animated OS overhead ladder](assets/os-overhead-ladder.svg)

The honest ladder is:

```text
bare-metal kernels  <  static Linux ELF  <  container  <  full API stack
```

Fateev's Phase 1 → Phase 2 comparison holds the math kernels constant and swaps only the host. That is the cleanest available "OS tax" experiment for this codebase. The README attributes about 10% of Phase 2's gain to 2 MiB huge-page identity mapping over a 614 MiB model — a memory-layout win, not a new attention algorithm.

For vdesk, the takeaway is operational:

- keep huge pages and zero-copy where we can;
- do not confuse a lab benchmark with a production SLA;
- publish numbers with CPU, core count, model format, context length and thermal state.

## 3. MPP-style slicing, done honestly

![Animated request-parallel shards](assets/mpp-shards.svg)

Qwen3-0.6B fits in one runtime. Forcing tensor parallelism across nodes would add synchronization and network cost for no benefit. The MPP/Teradata-style lesson we *can* use is **request parallelism**:

- whole model per worker;
- ordered result stream back to the caller;
- queue-aware routing rather than tensor slicing;
- scale out only when concurrent requests justify it.

GPU work remains a separate baseline. This repo does not claim CPU assembly beats CUDA.

## 4. Fleet topology

![Animated fleet topology](assets/fleet-topology.svg)

The lab never sits on the public perimeter. Public 443 stays with the reverse proxy; OpenVPN's port-share hands browser TLS to NPMplus; the Zenon shim is internal-only; `gpt-6-luna` remains the remote Hermes default with `hermes` as an explicit alias and `local-hermes.gpt-6-luna` reserved for the local backend.

## 5. Practical developer paths

| If you are… | Start here | What you get |
|---|---|---|
| curious about the "hack" | [09](09-upstream-post-review.md) | Source-grounded explanation, no folklore |
| benchmarking | [07](07-benchmark-plan.md) | OS-overhead isolation ladder, reproducible notes |
| shipping a service | [04](04-dockerization.md) | Container pattern with a narrow interface |
| building an app | [05](05-firebase-apk.md) | Firebase AI Logic **or** one offline APK |
| integrating with vdesk | [03](03-vdesk-fleet-adaptation.md) | HA plugin, fleet devices, safe defaults |
| watching the estate | [08](08-sentinel-and-provenance.md) | Low-bandwidth read-only sentinel, provenance |

## 6. Why the animations are here

A benchmark headline is easy to repeat and hard to reason about. The moving diagrams make the *boundaries* visible: what changes between phases, where the overhead enters, and where the trust boundary sits. That is the point of Zenon — not "smaller binary wins", but **understand the stack, then choose the smallest honest interface**.

**Go sovereign. Preserve the perimeter. You are FREE, GO!**
