# Lean llama.cpp container for Qwen3-0.6B — no weights baked in.
# Build: docker build -t zenon-infer:cpu .
FROM debian:bookworm-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential cmake git ca-certificates libcurl4-openssl-dev \
    && rm -rf /var/lib/apt/lists/*
ARG LLAMA_COMMIT=master
RUN git clone --depth 1 https://github.com/ggml-org/llama.cpp.git /src/llama.cpp \
    && cd /src/llama.cpp \
    && git checkout ${LLAMA_COMMIT} || true \
    && cmake -B build -DGGML_NATIVE=ON -DLLAMA_CURL=ON \
    && cmake --build build --config Release -j$(nproc)

FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates libcurl4 libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -r -u 10001 zenon
COPY --from=build /src/llama.cpp/build/bin/llama-server /usr/local/bin/llama-server
USER zenon
EXPOSE 8080
ENTRYPOINT ["llama-server"]
CMD ["--host", "0.0.0.0", "--port", "8080"]
