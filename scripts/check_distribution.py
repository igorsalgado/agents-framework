"""Run the distribution contracts and check their evidence against the tested revision."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-B"]


def run():
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    commands = {name: PY + ["-m", "unittest", "discover", "-s", "tests/" + name, "-v"]
                for name in ("quality", "adapters", "distribution")}
    ps = "whisper/tests/test-transcribe.ps1"
    commands["whisper"] = (["powershell.exe", "-NoProfile", "-File", ps]
                           if (ROOT / ps).exists() else PY + ["whisper/tests/test_transcribe.py"])
    with TemporaryDirectory(prefix="framework-check-") as folder:
        results = Path(folder) / "results.json"
        rows = []
        for name, command in commands.items():
            log = results.with_name(name + ".log")
            try:
                result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, timeout=180)
                output = result.stdout
                status = "fail" if result.returncode else "pass"
                if b"Ran 0 tests" in output or not output.strip():
                    status = "blocked"
            except (OSError, subprocess.TimeoutExpired) as exc:
                output, status = str(exc).encode(), "blocked"
            log.write_bytes(output)
            print(name, status, flush=True)
            sys.stdout.buffer.write(output)
            sys.stdout.buffer.flush()
            rows.append(dict(id=name, status=status, evidence=log.name))
        results.write_text(json.dumps(dict(unit="framework", commit=sha, scenarios=rows)),
                           encoding="utf-8")
        return subprocess.call(PY + ["scripts/quality_gate.py", "--unit", "framework",
                                     "--required", "tests/distribution/policy.json",
                                     "--evidence", str(results)], cwd=ROOT)


if __name__ == "__main__":
    sys.exit(run())
