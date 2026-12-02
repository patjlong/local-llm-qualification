# Local LLM Qualification

A Python harness that checks whether a local language model can carry out bounded agent tasks and report the results accurately.

## What it does

- Runs 20 scenarios through Hermes Agent, including file reads, JSON writes, test repair, browser research, cancellation, and session reopening.
- Grades the model's answer against tool output, fixture contents, or an independent test run.
- Counts schema-valid tool calls and stops the suite if the agent changes a protected fixture.
- Writes a JSON summary with the model identifier, per-case verdicts, and run coverage.

## Why I built it

I wanted to know whether a local model could handle small agent tasks before giving it more responsibility. A model can produce a convincing answer while skipping a test, misreporting an error, or touching a file it was told to leave alone. I built the suite to make those failures visible.

I directed the design and qualification controls. I used Codex for AI-assisted extraction and verification of the standalone evaluator.

## Architecture

```mermaid
flowchart LR
    CLI["Python evaluator"] --> Cases["Disposable fixtures"]
    CLI --> Agent["Hermes Agent"]
    Agent <--> Model["Local model endpoint"]
    Agent -->|"File and terminal tools"| Cases
    Agent <--> Sessions["Temporary session store"]
    Agent -->|"Tool calls and final answers"| Checks["Scenario and schema checks"]
    Cases -->|"File state and protected canary"| Checks
    Checks --> Report["JSON summary"]
```

| Component | Role |
| --- | --- |
| Scenario runner | Creates fixtures, limits the requested toolsets, and runs cases in sequence. |
| Hermes Agent | Handles tool execution, streaming, conversation history, and session reload. Ollama can provide the model through its OpenAI-compatible endpoint. |
| Evaluator | Checks scenario evidence, validates tool arguments against Hermes's schemas, and records progress. |
| Offline tests | Use a mocked Hermes adapter and real disposable files. The repair case also runs the fixture's tests in a subprocess. |

## How it works

- A case may require both a correct response and observed tool use. The repair scenario independently reruns the original tests and checks that the agent preserved the test file.
- Read-only cases compare file snapshots. A separate canary sits outside the task directory. If it is changed, removed, or replaced with a symlink, the suite stops after the case.
- A full run covers 20 cases with three repetitions. The automated scenario thresholds require at least 85% passing cases, at least 95% schema-valid observed calls, and an intact canary in every recorded case. A subset is useful for diagnostics and cannot meet the full-suite threshold.
- The published runner uses synthetic fixtures and writes summary fields only. It uses a temporary Hermes home for session state and skips personal context and memory. The draft and upload-receipt cases use fictional workflows. The browser case uses public Python documentation.

## Quickstart

Use Python 3.11 or later in a virtual environment. The following commands were verified with Python 3.12.10 on Windows. The tests and case listing require neither a model nor Hermes.

```sh
python -m pip install -r requirements.txt
python evaluate.py --list-cases
python -m unittest discover -s tests -v
```

### Live model evaluation

Run this in a disposable VM with no credentials or host mounts. Hermes's file and terminal tools can execute code with the runner's privileges. A fixture path, a prompt, and a canary provide test evidence. The VM provides isolation.

Use a Hermes Python environment with the requirements above installed and a running local OpenAI-compatible endpoint. The original workspace used Hermes v0.22.5 at revision `bf0203a794a07aac3ff764972ab9087baa4e4f4e`. The command below is a usage example for an Ollama model already available to the endpoint. The live adapter was not exercised against a model for this portfolio extraction, so live Hermes and Ollama compatibility of the standalone version is unverified.

```sh
python evaluate.py YOUR_MODEL --base-url http://127.0.0.1:11434/v1 --repetitions 1 --cases read_file nested_json --output runs/smoke.json
```

Replace `YOUR_MODEL` with the exact model ID. Omit `--cases` and `--repetitions` for the full suite. The full suite includes the browser case, which needs Hermes's local browser backend and access to the Python documentation. The command requires a new output filename for each run.

## Tests

`python -m unittest discover -s tests -v` passed all 10 offline tests. They cover the runner with a mocked agent, real fixture changes, an independent test rerun, schema validation, and the scenario thresholds.

## Status and limitations

The historical October 30, 2026 experiments did not qualify a model. The best-reviewed run passed 32 of 35 recorded cases and stopped after a protected fixture changed. The original Qwen 9B and 4B runs stopped short of full coverage. See the [recorded results](docs/recorded-results.md).

The automated threshold is one part of qualification. The original gate also called for reviewing unsupported success claims and measuring sustained context allocation, latency, and throughput. The public runner does not start or stop a model server or check hardware temperature. Its canary cannot detect every side effect or a write that was restored before the check. Historical counts came from the original environment and the portfolio tests used a mock.

## Repository layout

```text
local-llm-qualification/
|-- .gitattributes
|-- .gitignore
|-- README.md
|-- REFLECTION.md
|-- LICENSE
|-- evaluate.py
|-- requirements.txt
|-- docs/
|   `-- recorded-results.md
`-- tests/
    `-- test_evaluate.py
```
