import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import migrate_adapters as migration


class AdapterTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        target = self.home / "framework"
        target.mkdir()
        (target / "README.md").write_text("V2")
        self.backup = self.home / "backup"
        self.args = ["--home", str(self.home), "--target", str(target)]
        self.apply = [*self.args, "--apply", "--backup", str(self.backup)]
        self.restore = [*self.args, "--restore", str(self.backup)]
        self.files = {
            ".codex/skills/infra/SKILL.md": b"---\nname: infra\ndescription: Thin Codex adapter. Use when needed\n---\nDesktop/Dev/agents",
            ".claude/agents/infra/agent.md": b"---\nname: infra\n---\nDesktop/Dev/agents",
            ".codex/skills/infra/agents/openai.yaml": b"interface:\n  default_prompt: old\n",
        }
        hashes = {key: hashlib.sha256(data).hexdigest() for key, data in self.files.items()}
        mock = patch.dict(migration.V1, hashes, clear=True)
        mock.start()
        self.addCleanup(mock.stop)
        self.manual = ["AGENTS.md", ".claude/CLAUDE.md", ".codex/skills/whisper/SKILL.md"]
        for key, data in self.files.items():
            self.write(key, data)
        for key in self.manual:
            self.write(key, b"Desktop/Dev/agents")

    def write(self, key, data):
        path = self.home / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def test_round_trip(self):
        migration.main(self.args)
        self.assertFalse(self.backup.exists())
        for key, data in self.files.items():
            self.assertEqual((self.home / key).read_bytes(), data)
        migration.main(self.apply)
        migration.main(self.restore)
        for key in self.files:
            self.assertIn(b"only in projects already configured", (self.home / key).read_bytes())
        for key in self.manual:
            self.assertEqual((self.home / key).read_bytes(), b"Desktop/Dev/agents")
        migration.main(self.restore + ["--apply"])
        for key, data in self.files.items():
            self.assertEqual((self.home / key).read_bytes(), data)

    def test_manual_changes_are_preserved(self):
        key = next(iter(self.files))
        self.write(key, self.files[key] + b" edited")
        migration.main(self.apply)
        self.assertTrue((self.home / key).read_bytes().endswith(b" edited"))
        self.assertFalse((self.backup / key).exists())

    def test_refuse_overwrite_after_edit(self):
        migration.main(self.apply)
        self.write(next(iter(self.files)), b"new")
        with self.assertRaises(ValueError):
            migration.main(self.restore + ["--apply"])

    def test_refuse_existing_backup(self):
        self.backup.mkdir()
        with self.assertRaises(FileExistsError):
            migration.main(self.apply)
        for key, data in self.files.items():
            self.assertEqual((self.home / key).read_bytes(), data)
