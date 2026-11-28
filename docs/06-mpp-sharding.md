# 06 — MPP-style slicing: Teradata for a small model?

Operator idea: "slice a model by some groups of dimensions? Put on a cluster of small pieces? Hmmmm like Teradata, ask all in parallel and do the final join by stream."

That is a good instinct, but two very different designs hide behind it.

## A — Request-parallel shards (the Teradata-like fit)

Each small worker holds the **whole** Qwen3-0.6B model. A queue fans independent prompts out to workers; results stream back and are joined by request id.

```text
prompt queue ─┬─▶ worker 1 (full model) ─┐
              ├─▶ worker 2 (full model) ─┼─▶ stream join by request id ─▶ client
              └─▶ worker N (full model) ─┘
```

- Best for many simultaneous users / agents.
- Almost no model surgery required; scale by adding cheap machines.
- Failure isolation is natural: one worker dies, others continue.
- This is what vdesk could actually use for a burst of Hermes/OWUI requests.

## B — Dimension-group model slicing (tensor / pipeline parallel)

Split weight matrices across workers along hidden/attention dimensions, or split layers pipeline-style.

```text
layer 0-7  ─▶ layer 8-15 ─▶ layer 16-23 ─▶ ...
  worker A      worker B       worker C
```

- Every token needs cross-worker communication (all-reduce or stage handoff).
- Attention needs consistent K/V across heads; careless slicing breaks correctness.
- Only wins if interconnect latency/bandwidth is excellent and the model is too large for one device.
- Qwen3-0.6B fits easily on one machine, so sharding it is usually **slower**, not faster.

## Rule of thumb

> Shard for capacity and parallelism, not because slicing looks elegant.

For a 0.6B model, prefer request-parallel shards over tensor slicing. If you later move to larger models, revisit tensor/pipeline parallel with NVLink/InfiniBand-class interconnect and a real benchmark.

## Experiment to run

1. One worker vs 4 request-parallel workers under synthetic OWUI-like load.
2. Measure throughput, p50/p99 latency, and correctness parity.
3. Only then try tensor slicing and compare — expect communication overhead to dominate.
4. Publish the table. No claims without numbers.

This is the practical bridge from "record-breaking test score" to "developers can utilize it".
