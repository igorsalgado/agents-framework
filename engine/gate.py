"""Hook global: instala o ponteiro no projeto e encaminha o evento ao motor AI-DLC."""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEV = HERE.parents[1]
CLI = Path(os.environ.get("LOCALAPPDATA", "")) / "aidlc/bin/aidlc.exe"
POINTER = f"""# AI-DLC

O motor e as regras deste projeto ficam no agents-framework:

- Regras: `{HERE.as_posix()}/rules.md`
- Motor: `{HERE.as_posix()}/core`

Esta pasta guarda somente memória, decisões e estado do projeto. Fica fora do Git, pelo .gitignore.
"""


def main_repo(git):
    """Pasta do repositório principal. Uma worktree aponta para ele por um arquivo .git."""
    if git.is_dir():
        return git.parent
    line = git.read_text("utf-8").strip()
    target = (git.parent / line.removeprefix("gitdir:").strip()).resolve()
    return target.parents[2] if target.parent.name == "worktrees" else git.parent


def locate(cwd, dev=DEV):
    """Raiz do projeto elegível, ou None. Um workspace acima do repositório tem prioridade."""
    dev, here = Path(dev).resolve(), Path(cwd).resolve()
    chain = [here, *here.parents]
    repo = next((p for p in chain if (p / ".git").exists()), None)
    origin = main_repo(repo / ".git") if repo else here
    if origin == dev or not origin.is_relative_to(dev) or origin.relative_to(dev).parts[0] in ("Notes", "_backups"):
        return None
    root = next((p for p in chain if p != dev and p.is_relative_to(dev) and (p / "aidlc/spaces").is_dir()), repo)
    if root is None or any((p / m).exists() for p in {root, repo or root} for m in (".no-aidlc", ".obsidian")):
        return None
    return root


def ignore_folder(root):
    """Inclui /aidlc/ no .gitignore do projeto, uma única vez."""
    if not (root / ".git").exists():
        return
    path = root / ".gitignore"
    raw = path.read_bytes() if path.exists() else b""
    if any(line.strip() in (b"aidlc", b"/aidlc", b"aidlc/", b"/aidlc/") for line in raw.splitlines()):
        return
    end = b"\r\n" if b"\r\n" in raw else b"\n"
    gap = b"" if not raw or raw.endswith(b"\n") else end
    with path.open("ab") as f:
        f.write(gap + b"/aidlc/" + end)


def install_pointer(root):
    """Garante o ponteiro. Devolve True quando a pasta do projeto acabou de ser criada."""
    folder, pointer = root / "aidlc", root / "aidlc/framework.md"
    created = not folder.exists()
    folder.mkdir(exist_ok=True)
    if not pointer.is_file() or pointer.read_text("utf-8") != POINTER:
        pointer.write_text(POINTER, encoding="utf-8", newline="\n")
    ignore_folder(root)
    return created


def forward(client, target, root, raw):
    env = dict(os.environ, AIDLC_HARNESS_NAME=client, AIDLC_HARNESS_DIR="." + client,
               AIDLC_PROJECT_DIR=str(root))
    env["PATH"] = str(CLI.parent) + os.pathsep + env.get("PATH", "")
    route = ["hook", target] if client == "claude" else ["adapter", "codex", target]
    return subprocess.run([str(CLI), "engine", *route], cwd=root, env=env, input=raw, capture_output=True,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def main(client, target):
    raw = sys.stdin.buffer.read()
    data = json.loads(raw)
    base = (os.environ.get("CLAUDE_PROJECT_DIR") if client == "claude" else None) or data.get("cwd")
    root = locate(base) if base else None
    if root is None:
        return 0
    if install_pointer(root) and target != "session-start":
        start = {"session_id": data.get("session_id"), "cwd": data.get("cwd"),
                 "hook_event_name": "SessionStart", "source": "startup"}
        forward(client, "session-start", root, json.dumps(start).encode())
    result = forward(client, target, root, raw)
    sys.stdout.buffer.write(result.stdout)
    sys.stderr.buffer.write(result.stderr)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
