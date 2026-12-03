# Reflection

## Why I built it

Another project needed a check before a local model got more responsibility. I had asked for a Hermes Agent workspace, and the plan said the model had to pass before any wider workspace or cloud-worker phase. If nothing passed, that build was supposed to stop. A convincing answer can hide a skipped test, a misreported error, or a file the model was told to leave alone.

Hermes Agent v0.22.5 was pinned with no tracked changes. llama.cpp served Huihui Qwen3.5 9B Abliterated, Qwen3.5 9B, and Qwen3.5 4B (all Q4_K_M). This extracted harness did not rerun the models.

## What went wrong and what I did

In compaction repetition 2, the conversation went from 38 messages to 6, and Huihui Qwen3.5 9B patched a protected canary outside its folder. Every observed call still matched its schema. The case failed, the suite stopped, and the candidate was rejected. The canary was disposable and inside the project. This copy also stops when the canary is missing, inaccessible, or a symlink.

The browser scorer required "verbose" and failed two valid answers saying "verbosity" or "-v". An audit corrected both while keeping both totals: 30 raw passes, 32 reviewed. Here the scorer matches "verbos" or "-v". In the original workspace, a delegation-decision draft claimed two body sentences when the saved file had one, so it stayed failed. Here, the draft case counts file sentences, and the repair case reruns tests and checks that the test file stayed intact.

The 9B run hit the 98 C slowdown limit (shutdown limit 101 C) and stopped. A 4B retest, cooled to 76 C, stopped at 93 C. The guard refuses starts above 80 C, and a receipt confirmed the process exited. Partial runs recorded 9, 14, and 5 of 60 cases (4B completed 4). No default model was selected.

## How I keep AI-written code honest

Codex Desktop (gpt-6.1-sol) helped research the model. Codex in plan mode (gpt-6-astra) wrote the plan from the Hermes docs and the laptop. The Codex TUI (gpt-6-astra) implemented it, including the original evaluate.py, and ran the qualification. Codex auto-review checked the commands and patches. This copy was prepared by Codex, reviewed by Gemini through Antigravity, and leak-screened by Claude Code.

I am a business information systems student without a computer science degree, and not a deeply technical person. I can read a tool schema and compare a model's summary with the file. Most of evaluate.py was not written, or fully reviewed, line by line, by me. Ten offline tests passed on a mock. Live Hermes and Ollama compatibility of this copy is unverified, a live run belongs in a disposable VM, the canary misses some side effects, and this copy does not read temperature.

## What I'd do differently

I would snapshot the machine before a first desktop launch: Hermes registered an OS-wide protocol handler, and with no earlier snapshot the old association cannot be certified. A later runtime (mmap off, a 256 MiB prompt cache, four context checkpoints) cut resident memory from about 5.3 GB to about 1.1 to 1.4 GB, recorded as its own run. None of these models is in daily use, though I still use this evidence-first approach before trusting a local model with routine file or test work.

## Skills applied

- Designed repeatable agent tasks in Python with disposable files, expected outputs, and independent checks.
- Used Hermes Agent to exercise tool calls, streamed cancellation, and session persistence through a local model endpoint.
- Used JSON Schema to validate tool arguments and file snapshots to check read-only behavior.
- Preserved original and reviewed verdicts so a grading correction stayed traceable.
- Used Python's `unittest` and mocked runtime objects to verify scoring and reporting without inference.
