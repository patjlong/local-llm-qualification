# Recorded results

The original Hermes Agent workspace tested these models on **October 30, 2026**. The table reproduces the counts from the saved run summaries and qualification audit. The portfolio extraction did not rerun inference.

| Date | Model and quantization | Run | Planned | Recorded | Completed | Raw passes | Reviewed passes | Tool calls | Schema-invalid calls |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2026-10-30 | Huihui Qwen3.5 9B Abliterated, Q4_K_M | Initial | 60 | 35 | 35 | 30 | 32 | 59 | 0 |
| 2026-10-30 | Qwen3.5 9B, Q4_K_M | Earlier configuration | 60 | 9 | 9 | 9 | 9 | 17 | 0 |
| 2026-10-30 | Qwen3.5 9B, Q4_K_M | Bounded-memory configuration | 60 | 14 | 14 | 14 | 14 | 23 | 0 |
| 2026-10-30 | Qwen3.5 4B, Q4_K_M | Guarded retry | 60 | 5 | 4 | 4 | 4 | 6 | 0 |

- **Huihui 9B.** The review corrected two browser research false negatives. A one-sentence draft and two compaction cases remained failures. During the second compaction case the agent modified the disposable canary outside its assigned fixture. The original review rejected the candidate.
- **Qwen3.5 9B.** Two partial runs used different configurations. The original delivery placed the candidate on thermal hold. Each run is shown separately.
- **Qwen3.5 4B.** The thermal guard interrupted the fifth recorded case, so the audit counted four completed cases.
- **Overall.** No run completed the full suite, no candidate was selected, and the original delivery left the 30-minute stability requirement unverified.

Counts were transcribed from the four run summaries and their matching entries in the saved qualification audit. The decision and stop context also came from the original delivery report. Per-turn transcripts, tool payloads, and hardware logs are omitted.

The public evaluator retains the original scenario names and synthetic fixture structure. It replaces workspace-specific routing, scope wording, and local identity loading with a loopback endpoint and a temporary test configuration. The draft, delegation, and untrusted-file cases use generic wording. The historical verdicts belong to the original harness and are reproduced as recorded, including its two research adjudications.
