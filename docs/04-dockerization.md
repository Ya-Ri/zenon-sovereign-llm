# 04 — Dockerization pattern

Important distinction: the 24 KB bare-metal **kernel itself cannot be dockerized** — it *is* an operating system. What we can dockerize is the **inference runtime pattern** so developers get a repeatable, portable interface: a minimal container running a lean llama.cpp/Qwen3-0.6B build with an OpenAI-compatible HTTP API.

## Goals

- Small image, pinned commit, no weights baked in (mounted read-only at runtime).
- AVX2/FMA/F16C build for our Xeon D-1531; optional CUDA/ROCm/Vulkan variant for a GPU host.
- 2 MiB huge pages where the host allows it.
- OpenAI-compatible `/v1/chat/completions` so existing clients work unchanged.
- No secrets in image, no public port exposure.

## Example

See [examples/Dockerfile](../examples/Dockerfile) and [examples/docker-compose.yml](../examples/docker-compose.yml).

```bash
cd examples
# Build without downloading weights into the image
docker build -t zenon-infer:cpu .
# Place a Qwen3-0.6B Q8_0 GGUF on the host, then mount it read-only:
docker run --rm -p 127.0.0.1:8099:8080 \
  --mount type=bind,source=/srv/models/qwen3-0.6b-q8.gguf,target=/models/model.gguf,readonly \
  --mount type=bind,source=/dev/hugepages,target=/dev/hugepages \
  --ulimit memlock=-1 --shm-size=1g \
  zenon-infer:cpu --model /models/model.gguf --host 0.0.0.0 --port 8080
```

Bind to `127.0.0.1` only. For fleet use, put the bridge on an internal Docker network; never publish it through NPMplus.

## GPU variant

Use an NVIDIA base image and build llama.cpp with `LLAMA_CUDA=1`; run with `--gpus all`. This is the honest path to real speed — the assembly kernel is a CPU experiment, not a CUDA competitor.

## What to measure in the container

Compare rung (3) of the control ladder: containerised llama.cpp vs minimal static llama.cpp vs bare metal. Record the container tax separately from the OS tax.
