import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "quality_gate.py"


class QualityGateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.policy = {"unit": "U1", "required": ["smoke"]}
        self.row = {"id": "smoke", "status": "pass", "evidence": "smoke.log"}
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True)
        self.report = {"unit": "U1", "commit": head.strip(), "scenarios": [self.row]}
        (self.folder / "smoke.log").write_text("smoke output", encoding="utf-8")

    def verify(self, status):
        policy = self.folder / "policy.json"
        report = self.folder / "results.json"
        policy.write_text(json.dumps(self.policy), encoding="utf-8")
        report.write_text(json.dumps(self.report), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--unit", "U1",
             "--required", str(policy), "--evidence", str(report)],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, {"pass": 0, "fail": 1, "blocked": 2}[status],
                         result.stdout + result.stderr)
        self.assertTrue(result.stdout.startswith(status + ":"), result.stdout + result.stderr)

    def test_statuses(self):
        for value in ("pass", "fail", "blocked"):
            with self.subTest(value=value):
                self.row["status"] = value
                self.verify(value)

    def test_wrong_commit(self):
        self.report["commit"] = "0" * 40
        self.verify("blocked")

    def test_wrong_unit(self):
        self.report["unit"] = "other"
        self.verify("blocked")
        self.policy["unit"] = "other"
        self.verify("blocked")

    def test_policy_controls_coverage(self):
        for ids in ([], ["smoke", "flow"], ["smoke", "smoke"], [None]):
            with self.subTest(ids=ids):
                self.policy["required"] = ids
                self.verify("blocked")

    def test_duplicate_scenario(self):
        self.report["scenarios"].append(dict(self.row))
        self.verify("blocked")

    def test_invalid_status(self):
        self.row["status"] = "skipped"
        self.verify("blocked")

    def test_additional_failure(self):
        self.report["scenarios"].append(dict(self.row, id="extra", status="fail"))
        self.verify("fail")

    def test_invalid_evidence(self):
        (self.folder / "empty").touch()
        for ref in ("missing", "empty", "results.json", "policy.json", str(SCRIPT),
                    "../outside.log", None):
            with self.subTest(ref=ref):
                self.row["evidence"] = ref
                self.verify("blocked")

    def test_malformed_report(self):
        self.report = []
        self.verify("blocked")
