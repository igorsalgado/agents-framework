import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "engine"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import gate  # noqa: E402
import install  # noqa: E402
import ticket  # noqa: E402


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


class Workspace(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name).resolve() / "apps"
        for p in ("a/.git/worktrees/w", "a/src", "b/.git", "solto"):
            (self.work / p).mkdir(parents=True)

    def test_every_project_shares_the_workspace_state(self):
        for p in ("", "a", "a/src", "b", "solto"):
            self.assertEqual(gate.locate_in(self.work / p, self.work), self.work, p)
        self.assertIsNone(gate.locate_in(self.work.parent, self.work))

    def test_open_initiative_in_project_is_kept(self):
        (self.work / "a/aidlc/spaces/default/intents").mkdir(parents=True)
        self.assertEqual(gate.locate_in(self.work / "a", self.work), self.work)
        (self.work / "a/aidlc/spaces/default/intents/intents.json").write_text("[]")
        self.assertEqual(gate.locate_in(self.work / "a/src", self.work), self.work / "a")

    def test_opt_out_and_outside_worktree(self):
        (self.work / "b/.no-aidlc").touch()
        self.assertIsNone(gate.locate_in(self.work / "b", self.work))
        tree = self.work.parent / "w"
        tree.mkdir()
        (tree / ".git").write_text(f"gitdir: {self.work.as_posix()}/a/.git/worktrees/w\n", encoding="utf-8")
        self.assertEqual(gate.locate_in(tree, self.work), tree)

    def test_projects_get_only_a_pointer(self):
        (self.work / "b/.no-aidlc").touch()
        gate.link_projects(self.work)
        self.assertEqual([p.name for p in (self.work / "a/aidlc").iterdir()], ["framework.md"])
        self.assertIn(self.work.as_posix(), (self.work / "a/aidlc/framework.md").read_text("utf-8"))
        self.assertFalse((self.work / "b/aidlc").exists())
        self.assertFalse((self.work / "a/.gitignore").exists())
        gate.install_pointer(self.work, ignore=False)
        self.assertFalse((self.work / ".gitignore").exists())

    def test_only_local_records_skip_the_guard(self):
        def check(**given):
            return gate.is_record({"cwd": str(self.work), "tool_input": given}, self.work)
        self.assertTrue(check(file_path=str(self.work / "a/.vscode/.ticket/1/action.md")))
        self.assertTrue(check(path="tickets-backlog/review-1.md"))
        self.assertTrue(check(command="*** Begin Patch\n*** Add File: a/.vscode/.review/pr-1.md\n+x\n*** End Patch"))
        for given in ({"path": "a/src/x.php"}, {"path": "a/.vscode/settings.json"}, {},
                      {"path": "a/.vscode/.ticket/../../src/x.php"}, {"path": "../fora/.vscode/.ticket/x"},
                      {"command": "rm a/src/x.php", "path": "tickets-backlog/x"},
                      {"command": "*** Begin Patch\n*** Update File: tickets-backlog/x.md\n"
                                  "*** Update File: a/src/x.php\n*** End Patch"}):
            self.assertFalse(check(**given), given)


class Tickets(unittest.TestCase):
    def test_reads_links_and_numbers(self):
        for text in ("https://x.monday.com/boards/123456789/pulses/13699839850?a=1", "13699839850", "#13699839850"):
            self.assertEqual(ticket.ticket_id(text), "13699839850")
        self.assertIsNone(ticket.ticket_id("https://x.monday.com/boards/123456789"))

    def test_finds_records_and_puts_ticket_branch_first(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp).resolve()
            for p in ("a", "b"):
                (work / p / ".vscode/.ticket/1234567").mkdir(parents=True)
            (work / "a/.vscode/.ticket/1234567/ticket.md").write_text("x")
            (work / "a/.vscode/.ticket/1234567/review.md").touch()
            (work / "tickets-backlog").mkdir()
            (work / "tickets-backlog/1234567.md").write_text("x")
            got = ticket.find(work, "1234567", {work / "a": "master", work / "b": "sprint/1234567"})
            self.assertEqual([r["projeto"] for r in got["projetos"]], ["b", "a"])
            self.assertEqual(got["projetos"][1]["arquivos"], ["ticket.md"])
            self.assertEqual(len(got["backlog"]), 1)
            self.assertEqual(got["iniciativas"], [])

    def test_finds_initiatives_in_workspace_and_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp).resolve()
            for root, name in ((work, "261223-1234567-x"), (work / "a", "261222-7654321-y")):
                folder = root / "aidlc/spaces/default/intents"
                folder.mkdir(parents=True)
                (folder / "intents.json").write_text(json.dumps([{"dirName": name, "status": "in-flight"}]))
            got = ticket.find(work, "1234567", {}, ticket.initiatives(work))
            self.assertEqual([i["nome"] for i in got["iniciativas"]], ["261223-1234567-x"])
            self.assertEqual(ticket.find(work, "7654321", {}, ticket.initiatives(work))["iniciativas"][0]["raiz"],
                             (work / "a").as_posix())
            by_branch = ticket.find(work, "5555555", {work / "a": "poc/5555555"}, ticket.initiatives(work))
            self.assertEqual([i["nome"] for i in by_branch["iniciativas"]], ["261222-7654321-y"])
            self.assertEqual(ticket.find(work, "9999999", {}, ticket.initiatives(work))["projetos"], [])


class Install(unittest.TestCase):
    def test_absolute_paths(self):
        core = install.CORE.as_posix()
        self.assertEqual(install.absolute("`.claude/knowledge/x`"), f"`{core}/claude/.claude/knowledge/x`")
        self.assertEqual(install.absolute(".agents/skills/x"), f"{core}/codex/.agents/skills/x")
        self.assertEqual(install.absolute("file://.kiro/knowledge/x"), f"file://{core}/kiro-ide/.kiro/knowledge/x")
        for same in (".kiro/steering/x.md", "~/.claude/agents/x", ".claude/settings.json", "C:/p/.codex/agents"):
            self.assertEqual(install.absolute(same), same)

    @unittest.skipUnless(install.RUNTIME.is_dir(), "motor não instalado")
    def test_quality_overlay_in_both_clients(self):
        import tomllib
        for client, ext in (("claude", "md"), ("codex", "toml"), ("kiro-ide", "md")):
            text = install.agent(install.RUNTIME / client / install.CLIENTS[client] / f"agents/aidlc-quality-agent.{ext}")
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
    def test_kiro_hooks_call_the_gate(self):
        files = list((install.RUNTIME / "kiro-ide/.kiro/hooks").glob("aidlc-*.json"))
        self.assertTrue(files)
        for f in files:
            command = json.loads(install.kiro_hook(f))["hooks"][0]["action"]["command"]
            self.assertIn("gate.py\" kiro-ide ", command)
            self.assertFalse(command.startswith('"'))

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


if __name__ == "__main__":
    unittest.main()
