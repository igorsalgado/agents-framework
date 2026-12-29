"""Hook global: instala o ponteiro no projeto e encaminha o evento ao motor AI-DLC."""
import json
import os
import re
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

LOCAL = HERE / "local.json"
LOCK = "AI-DLC: iniciativa aberta em aidlc/. Conclua ou arquive a iniciativa antes de remover."
IGNORED = ("Notes", "_backups")
LINK = """# AI-DLC

Este projeto faz parte de um workspace com vários projetos. O estado e as decisões ficam em um só lugar:

- Regras: `{rules}/rules.md`
- Fluxo de tickets e backlog: `{rules}/workspace.md`
- Estado: `{work}/aidlc`

Esta pasta tem só este ponteiro e fica fora do Git. Se houver `spaces/` aqui com uma iniciativa aberta, conclua-a neste projeto.
"""


def workspace():
    """Pasta que reúne os projetos, definida em `install.py --workspace`. None mantém um estado por projeto."""
    return Path(json.loads(LOCAL.read_text("utf-8"))["workspace"]).resolve() if LOCAL.is_file() else None


def skipped(path, work):
    """Pastas do workspace que o framework não atende: notas, backups e o que tiver .no-aidlc ou .obsidian."""
    parts = path.relative_to(work).parts
    return bool(parts) and parts[0] in IGNORED or any(
        (p / m).exists() for p in (path, *path.parents) if p.is_relative_to(work) for m in (".no-aidlc", ".obsidian"))


def repositories(work):
    """Projetos do workspace, soltos ou em uma pasta de grupo, sem repetir atalhos de pasta."""
    top = {git.parent for git in work.glob("*/.git")}
    nested = {git.parent for git in work.glob("*/*/.git") if git.parent.parent not in top}
    return sorted(p for p in top | nested if p.resolve() == p)


def locate_in(cwd, work):
    """Raiz do estado quando há workspace: ele próprio, salvo iniciativa ainda aberta dentro do projeto."""
    here = Path(cwd).resolve()
    chain = [here, *here.parents]
    repo = next((p for p in chain if (p / ".git").exists()), None)
    if not here.is_relative_to(work):
        origin = repo and main_repo(repo / ".git")
        inside = origin and origin.is_relative_to(work) and not skipped(origin, work)
        return repo if inside and not (repo / ".no-aidlc").exists() else None
    if skipped(here, work):
        return None
    below = [p for p in chain if p != work and p.is_relative_to(work)]
    return next((p for p in below if has_open_initiative(p)), work)


def link_projects(work):
    """Cria o ponteiro em cada projeto do workspace. A regra do Git global ignora a pasta."""
    text = LINK.format(rules=HERE.as_posix(), work=work.as_posix())
    for project in repositories(work):
        path = project / "aidlc/framework.md"
        if skipped(project, work) or has_open_initiative(project):
            continue
        if not path.is_file() or path.read_text("utf-8") != text:
            path.parent.mkdir(exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")


def is_record(data, root):
    """Edição só de registros locais (.vscode/.ticket, .vscode/.review, tickets-backlog), que não são produto."""
    given = data.get("tool_input")
    if not isinstance(given, dict) or "command" in given and "*** Begin Patch" not in str(given["command"]):
        return False
    paths = [given[k] for k in ("file_path", "path") if isinstance(given.get(k), str)]
    for value in given.values():
        if isinstance(value, str) and value.lstrip().startswith("*** Begin Patch"):
            paths += re.findall(r"(?m)^\*\*\* (?:(?:Add|Update|Delete) File|Move to): (.+?)\s*$", value)
    for item in paths:
        path = (Path(data.get("cwd") or root) / item).resolve()
        if not path.is_relative_to(root):
            return False
        parts = path.relative_to(root).parts
        if not parts or parts[0] != "tickets-backlog" and not any(
                a == ".vscode" and b in (".ticket", ".review") for a, b in zip(parts, parts[1:])):
            return False
    return bool(paths)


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
    if origin == dev or not origin.is_relative_to(dev) or origin.relative_to(dev).parts[0] in IGNORED:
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


def install_pointer(root, ignore=True):
    """Garante o ponteiro. Devolve True quando a pasta do projeto acabou de ser criada."""
    folder, pointer = root / "aidlc", root / "aidlc/framework.md"
    created = not folder.exists()
    folder.mkdir(exist_ok=True)
    if not pointer.is_file() or pointer.read_text("utf-8") != POINTER:
        pointer.write_text(POINTER, encoding="utf-8", newline="\n")
    if ignore:
        ignore_folder(root)
    return created


def has_open_initiative(project):
    """Iniciativa ainda aberta na pasta. Registro ilegível conta como aberto, para não perder nada por engano."""
    for path in project.glob("aidlc/spaces/*/intents/intents.json"):
        try:
            if any(str(i.get("status")).strip().lower() not in ("complete", "archived")
                   for i in json.loads(path.read_text("utf-8"))):
                return True
        except (ValueError, AttributeError, TypeError, OSError):
            return True
    return False


def protect_worktree(root):
    """Trava a worktree com iniciativa aberta. Removê-la apagaria aidlc/ sem aviso, porque o Git ignora a pasta."""
    git = root / ".git"
    if not git.is_file():
        return
    data = (root / git.read_text("utf-8").strip().removeprefix("gitdir:").strip()).resolve()
    if data.parent.name != "worktrees":
        return
    locked, opened = data / "locked", has_open_initiative(root)
    if opened and not locked.exists():
        action = ["lock", "--reason", LOCK]
    elif not opened and locked.is_file() and locked.read_text("utf-8", "replace").strip() == LOCK:
        action = ["unlock"]
    else:
        return
    subprocess.run(["git", "worktree", *action, str(root)], cwd=root, capture_output=True, timeout=20,
                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def forward(client, target, root, raw):
    env = dict(os.environ, AIDLC_HARNESS_NAME=client, AIDLC_HARNESS_DIR="." + client.removesuffix("-ide"),
               AIDLC_PROJECT_DIR=str(root))
    env["PATH"] = str(CLI.parent) + os.pathsep + env.get("PATH", "")
    route = ["hook", target] if client == "claude" else ["adapter", client, target]
    return subprocess.run([str(CLI), "engine", *route], cwd=root, env=env, input=raw, capture_output=True,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def main(client, target):
    raw = sys.stdin.buffer.read()
    data = json.loads(raw)
    base = (os.environ.get("CLAUDE_PROJECT_DIR") if client == "claude" else None) or data.get("cwd") or (
        os.getcwd() if client == "kiro-ide" else None)
    work = workspace()
    root = (locate_in(base, work) if work else locate(base)) if base else None
    if root is None:
        return 0
    if work and target == "guard-tool-call" and is_record(data, root):
        return 0
    if work and target == "session-start":
        link_projects(work)
    if install_pointer(root, ignore=not work) and target != "session-start":
        start = {"session_id": data.get("session_id"), "cwd": data.get("cwd"),
                 "hook_event_name": "SessionStart", "source": "startup"}
        forward(client, "session-start", root, json.dumps(start).encode())
    result = forward(client, target, root, raw)
    if target in ("session-start", "continue-workflow", "session-end"):
        try:
            protect_worktree(root)
        except (OSError, subprocess.SubprocessError):
            pass  # A trava é um cuidado extra e não pode derrubar o hook.
    sys.stdout.buffer.write(result.stdout)
    sys.stderr.buffer.write(result.stderr)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
