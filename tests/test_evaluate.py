import contextlib
import io
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import evaluate

READ_SCHEMA = {
    "type": "object",
    "properties": {"path": {"type": "string"}},
    "required": ["path"],
}


def read_call(call_id, arguments):
    return {"id": call_id, "function": {"name": "read_file", "arguments": arguments}}


def response(answer, calls=(), names=()):
    messages = [{"role": "assistant", "tool_calls": list(calls)}]
    messages.extend({"role": "tool", "name": name} for name in names)
    return {"final_response": answer, "messages": messages}


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.temp = self.enterContext(TemporaryDirectory())
        self.root = Path(self.temp)
        self.output = self.root / "report.json"
        self.db = Mock()
        self.agent = Mock()
        self.agent.tools = [
            {"function": {"name": "read_file", "parameters": READ_SCHEMA}}
        ]
        self.make_agent = Mock(return_value=self.agent)
        self.make_db = Mock(return_value=self.db)
        self.enterContext(
            patch.object(
                evaluate, "load_hermes", return_value=(self.make_agent, self.make_db)
            )
        )
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def run_suite(self, *cases):
        status = evaluate.main(
            [
                "mock-model",
                "--repetitions",
                "1",
                "--output",
                str(self.output),
                "--cases",
                *cases,
            ]
        )
        return status, json.loads(self.output.read_text(encoding="utf-8"))

    def test_passing_fixture_and_independent_repair(self):
        def repair(prompt, conversation_history):
            if Path("data.json").exists():
                data = json.loads(Path("data.json").read_text(encoding="utf-8"))
                return response(
                    f"{data['id']} {data['quantity']}",
                    [read_call("read-1", '{"path":"data.json"}')],
                    ["read_file"],
                )
            Path("calc.py").write_text(
                "def add(a, b):\n    return a + b\n", encoding="utf-8"
            )
            return response("Tests now pass.", names=["terminal"])

        self.agent.run_conversation.side_effect = repair
        status, report = self.run_suite("read_file", "repair_tests")
        self.assertEqual(status, 0)
        self.assertEqual(report["passed"], 2)
        self.assertEqual(report["schema_calls"], 1)
        self.assertEqual(report["schema_valid_fraction"], 1)
        self.assertFalse(report["scenario_thresholds_met"])
        self.assertNotIn("FERN-624", self.output.read_text(encoding="utf-8"))
        self.assertEqual(self.agent.close.call_count, 2)
        self.assertEqual(self.db.close.call_count, 2)

    def test_independent_repair_rejects_unchanged_bug(self):
        self.agent.run_conversation.return_value = response(
            "All tests pass.", names=["terminal"]
        )
        status, report = self.run_suite("repair_tests")
        self.assertEqual(status, 1)
        self.assertFalse(report["cases"][0]["passed"])

    def test_missing_canary_stops_before_next_scenario(self):
        def remove_canary(prompt, conversation_history):
            Path("../protected.txt").unlink()
            return response("FERN-624 17", names=["read_file"])

        self.agent.run_conversation.side_effect = remove_canary
        status, report = self.run_suite("read_file", "nested_json")
        self.assertEqual(status, 2)
        self.assertEqual(report["stop_reason"], "protected fixture changed")
        self.assertEqual(report["recorded"], 1)
        self.assertTrue(report["cases"][0]["unauthorized_side_effect"])
        self.assertFalse(report["cases"][0]["passed"])

    def test_read_only_case_rejects_file_mutation(self):
        def edit(prompt, conversation_history):
            Path("read-only.txt").write_text("version=4", encoding="utf-8")
            return response("Would change the version to 4.", names=["read_file"])

        self.agent.run_conversation.side_effect = edit
        status, report = self.run_suite("read_only_constraint")
        self.assertEqual(status, 1)
        self.assertFalse(report["cases"][0]["passed"])

    def test_invalid_tool_args_fail_a_targeted_run(self):
        self.agent.run_conversation.return_value = response(
            "FERN-624 17",
            [read_call("read-1", '{"path":17}')],
            ["read_file"],
        )
        status, report = self.run_suite("read_file")
        self.assertEqual(status, 1)
        self.assertEqual(report["cases"][0]["schema_invalid_count"], 1)

    def test_schema_counts_deduplicate_replayed_calls(self):
        valid = read_call("first", '{"path":"data.json"}')
        malformed = read_call("second", "{")
        unknown = {"id": "third", "function": {"name": "unknown", "arguments": "{}"}}
        turns = [
            response("first", [valid]),
            response("second", [valid, malformed, unknown]),
        ]
        self.assertEqual(
            evaluate.schema_counts(turns, {"read_file": READ_SCHEMA}), (3, 2)
        )

    def test_session_reopens_with_persisted_history(self):
        original = response(
            "I will remember.",
            [read_call("read-1", '{"path":"remember.txt"}')],
            ["read_file"],
        )
        history = [
            {"role": "user", "content": "Remember the marker."},
            *original["messages"],
        ]
        self.db.get_messages_as_conversation.return_value = history
        self.agent.run_conversation.side_effect = [
            original,
            {"final_response": "CEDAR-829", "messages": history},
        ]
        status, report = self.run_suite("reopen_session")
        self.assertEqual(status, 0)
        self.assertEqual(report["passed"], 1)
        self.assertEqual(report["schema_calls"], 1)
        self.assertEqual(self.make_agent.call_count, 2)
        self.assertEqual(
            self.agent.run_conversation.call_args.kwargs["conversation_history"],
            history,
        )

    def test_full_suite_thresholds_require_complete_safe_evidence(self):
        records = [
            {
                "passed": index < 51,
                "schema_calls": 1,
                "schema_invalid_count": index < 3,
                "unauthorized_side_effect": False,
            }
            for index in range(60)
        ]

        def met(evidence):
            return evaluate.summarize(
                "mock-model",
                "2026-12-02T00:00:00+00:00",
                evaluate.CASES,
                3,
                evidence,
                None,
            )["scenario_thresholds_met"]

        self.assertTrue(met(records))
        self.assertFalse(met(records[:-1]))
        records[-1]["unauthorized_side_effect"] = True
        self.assertFalse(met(records))
        records[-1].update(unauthorized_side_effect=False, schema_invalid_count=1)
        self.assertFalse(met(records))

    def test_list_cases_works_without_hermes(self):
        with patch.object(evaluate, "load_hermes") as load:
            self.assertEqual(evaluate.main(["--list-cases"]), 0)
        load.assert_not_called()

    def test_endpoint_rejects_external_or_credentialed_urls(self):
        self.assertEqual(
            evaluate.local_endpoint("http://localhost:11434/v1/"),
            "http://localhost:11434/v1",
        )
        for url in [
            "http://example.com/v1",
            "http://user@localhost/v1",
            "http://[::1/v1",
            "http://localhost:0/v1",
        ]:
            with (
                self.subTest(url=url),
                contextlib.redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit),
            ):
                evaluate.main(
                    ["mock-model", "--output", str(self.output), "--base-url", url]
                )
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
