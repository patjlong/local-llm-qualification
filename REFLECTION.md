# Reflection

## Skills applied

- Designed repeatable agent tasks in Python with disposable files, expected outputs, and independent checks.
- Used Hermes Agent to exercise tool calls, streamed cancellation, and session persistence through a local model endpoint.
- Used JSON Schema to validate tool arguments and file snapshots to check read-only behavior.
- Preserved original and reviewed verdicts so a grading correction stayed traceable.
- Used Python's `unittest` and mocked runtime objects to verify scoring and reporting without inference.

## What I learned

- I needed independent evidence for a claim like "the tests pass." The repair case reruns the tests and verifies that their source stayed intact.
- The first scorer for the browser case was too literal. It missed two valid responses, and the review corrected both while keeping the original totals.
- A protected file changed during a compaction case. That stopped the run even though every observed tool call met its schema.
- I learned to keep partial runs visible. A run can pass every completed case and still leave most of the qualification suite untested.
- Short model probes and a sustained agent workload answer different questions. The original runs left the sustained requirement open.

## Real-world use and career relevance

I would use this approach before routing routine file review, extraction, or test work to a local model. It connects AI governance to evidence a reviewer can inspect, including what was attempted, what passed, and why a run stopped. The same approach applies to secure agent deployment, where model selection depends on scope control and accurate reporting as well as output quality.
