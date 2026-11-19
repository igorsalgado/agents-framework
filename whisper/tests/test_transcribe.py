#!/usr/bin/env python3
"""Testes de contrato do agente Whisper em processos isolados.

Backend simulado em diretório temporário; não depende de Docker nem de modelo.
Execute na raiz do framework: python whisper/tests/test_transcribe.py
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HELPER = Path(__file__).resolve().parents[1] / "scripts" / "transcribe.py"

FAKE_BACKEND = r'''
import json, os, sys, time
from pathlib import Path
here = Path(__file__).resolve().parent
command = sys.argv[1]
case = os.environ["WHISPER_AGENT_TEST_CASE"]
history = here / "calls.txt"
with history.open("a", encoding="utf-8") as stream:
    stream.write(command + "\n")
calls = history.read_text(encoding="utf-8").split()

def reply(body, code):
    print(json.dumps(body))
    sys.exit(code)

if command == "start":
    if case == "start-failed":
        reply({"error": {"code": "docker_error", "message": "not ready"}}, 1)
    reply({"status": "ready"}, 0)
if command == "submit":
    reply({"job_id": "test-job", "status": "queued"}, 0)
if command == "wait":
    if case == "failure":
        reply({"job_id": "test-job", "status": "failed", "error": {"code": "invalid_media"}}, 1)
    if case == "unknown":
        reply({"error": {"code": "job_not_found"}}, 3)
    if case == "timeout":
        time.sleep(1)
        reply({"job_id": "test-job", "status": "running", "timed_out": True}, 2)
    if case == "loop" and calls.count("wait") < 3:
        reply({"job_id": "test-job", "status": "running", "timed_out": True}, 2)
    reply({"job_id": "test-job", "status": "succeeded"}, 0)
if command == "result":
    if case == "pending-result" and calls.count("result") == 1:
        reply({"job_id": "test-job", "status": "running"}, 4)
    files = {}
    for key in ("text", "srt", "segments", "metadata"):
        path = here / (key + ".fixture")
        files[key] = str(path)
        if case != "missing-file":
            path.write_text("fixture", encoding="utf-8")
    reply({"job_id": "test-job", "status": "succeeded", "files": files}, 0)
sys.exit(1)
'''


class TranscribeContractTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "whisper-box.py").write_text(FAKE_BACKEND, encoding="utf-8")
        self.fixture = self.root / "gravação teste.wav"
        self.fixture.write_bytes(bytes([0, 1, 2]))

    def tearDown(self):
        self.temp.cleanup()

    def run_case(self, case, expected, *options):
        history = self.root / "calls.txt"
        if history.exists():
            history.unlink()
        for fixture in self.root.glob("*.fixture"):
            fixture.unlink()
        env = dict(os.environ, WHISPER_AGENT_TEST_CASE=case, WHISPER_BOX_ROOT=str(self.root))
        completed = subprocess.run([sys.executable, str(HELPER)] + list(options), env=env,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(completed.returncode, expected, f"codigo incorreto no caso {case}")
        lines = [line for line in completed.stdout.decode("utf-8").splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, f"stdout incorreto: {case}")
        calls = history.read_text(encoding="utf-8").split() if history.exists() else []
        return json.loads(lines[0]), calls

    def test_wait_is_renewed_without_resubmitting(self):
        body, calls = self.run_case("loop", 0, "--input", str(self.fixture))
        self.assertEqual(calls, ["start", "submit", "wait", "wait", "wait", "result"])
        self.assertEqual(body["status"], "succeeded")

    def test_resume_does_not_submit(self):
        _, calls = self.run_case("resume", 0, "--job", "test-job")
        self.assertEqual(calls, ["start", "wait", "result"])

    def test_budget_exhausted_preserves_job_id(self):
        body, _ = self.run_case("timeout", 2, "--job", "test-job", "--timeout-seconds", "1")
        self.assertEqual(body["job_id"], "test-job")
        self.assertTrue(body["wait_budget_exhausted"])

    def test_job_failure_is_not_resubmitted(self):
        _, calls = self.run_case("failure", 1, "--input", str(self.fixture))
        self.assertEqual(calls, ["start", "submit", "wait"])

    def test_start_failure_ends_flow(self):
        _, calls = self.run_case("start-failed", 1, "--input", str(self.fixture))
        self.assertEqual(calls, ["start"])

    def test_pending_result_is_not_announced(self):
        _, calls = self.run_case("pending-result", 0, "--job", "test-job")
        self.assertEqual(calls, ["start", "wait", "result", "wait", "result"])

    def test_missing_output_file_fails(self):
        body, _ = self.run_case("missing-file", 1, "--job", "test-job")
        self.assertEqual(body["error"]["code"], "agent_operation_failed")
        self.assertEqual(body["job_id"], "test-job")

    def test_unknown_job_returns_code_3(self):
        self.run_case("unknown", 3, "--job", "missing")

    def test_missing_input_does_not_start_worker(self):
        body, calls = self.run_case("missing-input", 3, "--input", str(self.root / "missing.wav"))
        self.assertEqual(body["error"]["code"], "input_not_found")
        self.assertEqual(calls, [])

    def test_missing_project_fails(self):
        body, _ = self.run_case("missing-project", 1, "--job", "test-job",
                                "--project-root", str(self.root / "missing-project"))
        self.assertEqual(body["error"]["code"], "project_not_found")

    def test_invalid_arguments_return_json(self):
        for options in ((), ("--input", "a", "--job", "b"), ("--job", "x", "--language", "en"),
                        ("--job", "x", "--timeout-seconds", "0")):
            body, calls = self.run_case("invalid", 3, *options)
            self.assertEqual(body["error"]["code"], "invalid_arguments")
            self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
