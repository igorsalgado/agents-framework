import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "engine"))
import gate  # noqa: E402
import install  # noqa: E402


class Gate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dev = Path(self.tmp.name).resolve() / "Dev"
        for p in ("app/.git", "app/src", "Notes/.git", "grupo/a/.git", "solto"):
            (self.dev / p).mkdir(parents=True)

    def test_locates_git_root_from_subfolder(self):
        self.assertEqual(gate.locate(self.dev / "app/src", self.dev), self.dev / "app")

    def test_excludes(self):
        for p in ("", "Notes", "solto", ".."):
            self.assertIsNone(gate.locate(self.dev / p, self.dev), p)
        (self.dev / "app/.no-aidlc").touch()
        self.assertIsNone(gate.locate(self.dev / "app", self.dev))

    def test_workspace_above_wins_unless_repo_opts_out(self):
        (self.dev / "grupo/aidlc/spaces").mkdir(parents=True)
        self.assertEqual(gate.locate(self.dev / "grupo/a", self.dev), self.dev / "grupo")
        (self.dev / "grupo/a/.no-aidlc").touch()
        self.assertIsNone(gate.locate(self.dev / "grupo/a", self.dev))

    def test_worktree_outside_dev_belongs_to_its_repo(self):
        (self.dev / "app/.git/worktrees/w").mkdir(parents=True)
        tree = self.dev.parent / "fora/w"
        tree.mkdir(parents=True)
        (tree / ".git").write_text(f"gitdir: {self.dev.as_posix()}/app/.git/worktrees/w\n", encoding="utf-8")
        self.assertEqual(gate.locate(tree, self.dev), tree)
        (self.dev.parent / "outro/.git").mkdir(parents=True)
        self.assertIsNone(gate.locate(self.dev.parent / "outro", self.dev))

    def test_worktree_with_open_initiative_is_locked(self):
        repo, tree = self.dev / "real", self.dev / "real-1"
        run = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=repo,
                                        capture_output=True, text=True, encoding="utf-8")
        repo.mkdir()
        run("init", "-q")
        run("commit", "-q", "--allow-empty", "-m", "i")
        run("worktree", "add", "-q", str(tree))
        record = tree / "aidlc/spaces/default/intents/intents.json"
        record.parent.mkdir(parents=True)
        (repo / ".git/info/exclude").write_text("/aidlc/\n")
        locked = repo / ".git/worktrees/real-1/locked"
        for status, expected in (("in-flight", True), ("complete", False), ("in-flight", True), ("archived", False)):
            record.write_text(json.dumps([{"status": status}]))
            gate.protect_worktree(tree)
            self.assertEqual(locked.exists(), expected, status)
        run("worktree", "lock", "--reason", "da pessoa", str(tree))
        gate.protect_worktree(tree)
        self.assertEqual(locked.read_text("utf-8").strip(), "da pessoa")
        run("worktree", "unlock", str(tree))
        record.write_text('[{"status": "in-flight"}]')
        gate.protect_worktree(tree)
        self.assertNotEqual(run("worktree", "remove", str(tree)).returncode, 0)
        self.assertTrue(record.exists())
        gate.protect_worktree(repo)

    def test_pointer_is_the_only_file_and_is_repaired(self):
        app = self.dev / "app"
        self.assertTrue(gate.install_pointer(app))
        self.assertEqual([p.name for p in (app / "aidlc").iterdir()], ["framework.md"])
        (app / "aidlc/framework.md").write_text("antigo", encoding="utf-8")
        self.assertFalse(gate.install_pointer(app))
        self.assertIn(gate.HERE.as_posix(), (app / "aidlc/framework.md").read_text("utf-8"))


    def test_gitignore_gets_one_line_and_keeps_content(self):
        app = self.dev / "app"
        ignore = app / ".gitignore"
        for before, after in ((None, b"/aidlc/\n"), (b"*.log", b"*.log\n/aidlc/\n"),
                              (b"*.log\r\n", b"*.log\r\n/aidlc/\r\n"), (b"aidlc/\n", b"aidlc/\n")):
            ignore.unlink(missing_ok=True)
            if before is not None:
                ignore.write_bytes(before)
            gate.install_pointer(app)
            gate.install_pointer(app)
            self.assertEqual(ignore.read_bytes(), after)

    def test_workspace_without_git_gets_no_gitignore(self):
        gate.install_pointer(self.dev / "grupo")
        self.assertFalse((self.dev / "grupo/.gitignore").exists())


class Install(unittest.TestCase):
    def test_model_goes_into_the_agent_header(self):
        md = "---\nname: a\nmodel: inherit\n---\nbody model: x\n"
        self.assertEqual(install.with_model(md, ".md", {"model": "m", "effort": "high"}),
                         "---\nname: a\nmodel: m\neffort: high\n---\nbody model: x\n")
        toml = 'name = "a"\nmodel_reasoning_effort = "medium"\ndeveloper_instructions = """\nmodel = x\n"""\n'
        self.assertEqual(install.with_model(toml, ".toml", {"model": "m", "effort": "high"}),
                         'name = "a"\nmodel = "m"\nmodel_reasoning_effort = "high"\n'
                         'developer_instructions = """\nmodel = x\n"""\n')
        for text, suffix in ((md, ".md"), (toml, ".toml")):
            self.assertEqual(install.with_model(text, suffix, None), text)

    @unittest.skipUnless(install.RUNTIME.is_dir(), "motor não instalado")
    def test_every_configured_model_reaches_an_agent(self):
        for name, clients in json.loads(install.MODELS.read_text("utf-8")).items():
            for client, chosen in clients.items():
                found = sorted((install.RUNTIME / client).glob(f".*/agents/{name}.{'toml' if client == 'codex' else 'md'}"))
                self.assertTrue(found, f"{client}: {name}")
                self.assertIn(chosen["model"], install.agent(found[0]))

    def test_absolute_paths(self):
        core = install.CORE.as_posix()
        self.assertEqual(install.absolute("`.claude/knowledge/x`"), f"`{core}/claude/.claude/knowledge/x`")
        self.assertEqual(install.absolute(".agents/skills/x"), f"{core}/codex/.agents/skills/x")
        for same in ("~/.claude/agents/x", ".claude/settings.json", "C:/p/.codex/agents"):
            self.assertEqual(install.absolute(same), same)

    @unittest.skipUnless(install.RUNTIME.is_dir(), "motor não instalado")
    def test_quality_overlay_in_both_clients(self):
        import tomllib
        for client, ext in (("claude", "md"), ("codex", "toml")):
            text = install.agent(install.RUNTIME / client / f".{client}/agents/aidlc-quality-agent.{ext}")
            self.assertIn("Evidências por unidade", text)
            if ext == "toml":
                self.assertIn("Evidências por unidade", tomllib.loads(text)["developer_instructions"])

    def test_text_edits_are_idempotent_and_reversible(self):
        toml = "[a]\nx = 1\n\n[shell_environment_policy.set]\nK = \"v\"\n"
        for edit, base in ((install.codex_env, toml), (install.git_ignore, "*.log\n")):
            once = edit(base, True)
            self.assertEqual(edit(once, True), once)
            self.assertEqual(edit(once, False), base)

    @unittest.skipUnless(install.RUNTIME.is_dir(), "motor não instalado")
    def test_hooks_keep_foreign_entries(self):
        other = {"type": "command", "command": "outro"}
        old = {"type": "command", "command": '"py" -B "C:/antigo/engine/gate.py" claude stop'}
        base = {"env": {"A": "1"}, "hooks": {"UserPromptSubmit": [{"hooks": [old]}, {"hooks": [other]}]}}
        for client in ("claude", "codex"):
            once = install.merge_hooks(json.loads(json.dumps(base)), client, True)
            text = json.dumps(once)
            self.assertNotIn("C:/antigo", text)
            self.assertIn("gate.py", text)
            self.assertEqual(json.dumps(install.merge_hooks(json.loads(text), client, True)), text)
            clean = install.merge_hooks(json.loads(text), client, False)
            self.assertEqual(clean, {"env": {"A": "1"}, "hooks": {"UserPromptSubmit": [{"hooks": [other]}]}})

    @unittest.skipUnless(sys.platform == "win32", "shells do Windows")
    def test_codex_command_runs_in_windows_shells(self):
        line = install.hook_command("codex", "session-start")
        event = json.dumps({"cwd": tempfile.gettempdir()}).encode()
        for shell in (["cmd.exe", "/C", line], f'cmd.exe /C "{line}"',
                      ["powershell.exe", "-NoProfile", "-Command", line]):
            done = subprocess.run(shell, input=event, capture_output=True, timeout=60)
            self.assertEqual(done.returncode, 0, (shell, done.stderr))

    @unittest.skipUnless(sys.platform == "win32", "caminho curto do Windows")
    def test_codex_command_uses_short_path_when_available(self):
        with tempfile.TemporaryDirectory(prefix="com espaço ") as tmp:
            path = Path(tmp) / "gate.py"
            path.touch()
            try:
                line = install.hook_command("codex", "stop", gate=path)
            except SystemExit:
                self.skipTest("nomes curtos desligados neste volume")
            self.assertEqual(len(line.split()), 5)
            self.assertTrue(Path(line.split()[2]).samefile(path))

    def test_codex_command_refuses_spaces(self):
        with self.assertRaises(SystemExit):
            install.hook_command("codex", "stop", python="C:/Program Files/python.exe")
        self.assertIn('"C:/Program Files/python.exe"', install.hook_command("claude", "stop", "C:/Program Files/python.exe"))


if __name__ == "__main__":
    unittest.main()
