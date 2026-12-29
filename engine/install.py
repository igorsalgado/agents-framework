"""Instala o AI-DLC uma vez no perfil do usuário. Sem --apply, apenas simula."""
import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORE = HERE / "core"
LOCAL = HERE / "local.json"
MODELS = HERE / "models.json"
VERSION = (HERE / "VERSION").read_text("utf-8").strip()
RUNTIME = Path(os.environ.get("LOCALAPPDATA", "")) / "aidlc/versions" / VERSION / "runtime"
PARTS = "agents|aidlc-common|knowledge|rules|aidlc-rules|scopes|sensors|skills|tools|CLAUDE\\.md|onboarding\\.md"
REL = re.compile(r"(?:(?<![\w~/\\.>])|(?<=file://))\.(claude|codex|agents|kiro)/(?=(?:" + PARTS + r")\b)")
OURS = re.compile(r"/engine/gate\.py\"? ")
CLIENTS = {"claude": ".claude", "codex": ".codex", "kiro-ide": ".kiro"}
OWNER = {".claude": "claude", ".codex": "codex", ".agents": "codex", ".kiro": "kiro-ide"}
BEGIN, END = "# BEGIN agents-framework aidlc", "# END agents-framework aidlc"


def absolute(text):
    def swap(m):
        return f"{(CORE / OWNER['.' + m[1]]).as_posix()}/.{m[1]}/"
    return REL.sub(swap, text)


def with_model(text, suffix, chosen):
    """Grava modelo e esforço no cabeçalho do agente: frontmatter no .md, chaves no .toml."""
    if not chosen:
        return text
    if suffix == ".toml":
        head, key, body = text.partition("developer_instructions")
        for name, value in (("model", chosen.get("model")), ("model_reasoning_effort", chosen.get("effort"))):
            if value:
                head = re.sub(rf"(?m)^{name} = .*\n", "", head) + f"{name} = {json.dumps(value)}\n"
        return head + key + body
    start, head, body = text.split("---\n", 2)
    for name in ("model", "effort"):
        if chosen.get(name):
            head = re.sub(rf"(?m)^{name}:.*\n", "", head) + f"{name}: {chosen[name]}\n"
    return "---\n".join((start, head, body))


def agent(path):
    """Persona oficial com caminhos globais, o modelo do papel e o complemento do framework."""
    client = path.parents[2].name
    chosen = json.loads(MODELS.read_text("utf-8")).get(path.stem, {}).get(client)
    text = with_model(absolute(path.read_text("utf-8")), path.suffix, chosen)
    extra = HERE / "overlays" / (path.stem + ".md")
    if not extra.is_file():
        return text
    more = extra.read_text("utf-8")
    if path.suffix == ".md":
        return text.rstrip("\n") + "\n" + more
    head, end, tail = text.rpartition('"""')
    return head + more + end + tail


def pointer(client):
    call = "$aidlc" if client == "codex" else "/aidlc"
    base, folder = (CORE / client).as_posix(), CLIENTS[client]
    skill = f"{base}/{'.agents' if client == 'codex' else folder}/skills/aidlc/SKILL.md"
    extra = ("\nPrefixos `.agents/` seguem a mesma regra." if client == "codex" else "")
    return f"""---
name: aidlc
description: AI-DLC. Inicia, retoma ou gerencia o ciclo de desenvolvimento de software. Use em toda ordem de alteração de software e nos comandos --status, --stage, --scope, intent e space.
---

# AI-DLC global

1. Leia `{HERE.as_posix()}/rules.md`. Essas regras prevalecem sobre o texto do motor.
2. Leia `{skill}` por inteiro e siga-o com os argumentos recebidos por `{call}`.

O motor não fica no projeto. Todo caminho `{folder}/...` citado pelo motor que não exista no projeto está em `{base}/{folder}/...`.{extra}
Os caminhos `aidlc/...` são da raiz indicada em `aidlc/framework.md`.
"""


def render_core():
    if CORE.exists():
        shutil.rmtree(CORE)
    for client in CLIENTS:
        shutil.copytree(RUNTIME / client, CORE / client, ignore=lambda d, names: [
            n for n in names if n in ("aidlc", "hooks", "hooks.json", "settings.json", "config.toml", "trust-seed.toml",
                                      "settings.local.json.example", ".gitignore", ".gitattributes", ".mcp.json",
                                      "AGENTS.md", "steering", "settings") and not d.endswith("skills") or n.endswith(".ts")])
    for f in CORE.rglob("*"):
        if f.suffix in (".md", ".toml"):
            text = agent(f) if f.parent.name == "agents" else absolute(f.read_text("utf-8"))
            f.write_text(text, encoding="utf-8", newline="\n")


def without_spaces(path):
    """O próprio caminho ou, se ele tiver espaços, a forma curta do Windows (C:/PROGRA~1/...)."""
    if " " in path and sys.platform == "win32":
        import ctypes
        buffer = ctypes.create_unicode_buffer(1024)
        if 0 < ctypes.windll.kernel32.GetShortPathNameW(path, buffer, 1024) < 1024:
            path = buffer.value.replace("\\", "/")
    if " " in path:
        raise SystemExit(f"Este caminho não pode ter espaços: {path}. Mova o clone ou o Python.")
    return path


def hook_command(client, target, python=sys.executable, gate=HERE / "gate.py"):
    """Sem aspas: é a única forma aceita tanto pelo cmd quanto pelo PowerShell. O Claude usa bash."""
    python, gate = Path(python).as_posix(), Path(gate).as_posix()
    if client == "claude":
        return f'"{python}" -B "{gate}" {client} {target}'
    return f"{without_spaces(python)} -B {without_spaces(gate)} {client} {target}"


def merge_hooks(current, client, add):
    hooks = current.setdefault("hooks", {})
    for event in list(hooks):
        for group in hooks[event]:
            group["hooks"] = [h for h in group["hooks"] if not OURS.search(h.get("command", ""))]
        hooks[event] = [g for g in hooks[event] if g["hooks"]]
        if not hooks[event]:
            del hooks[event]
    if add:
        source = ".claude/settings.json" if client == "claude" else ".codex/hooks.json"
        shipped = json.loads((RUNTIME / client / source).read_text("utf-8"))["hooks"]
        for event, groups in shipped.items():
            for group in groups:
                for h in group["hooks"]:
                    h["command"] = hook_command(client, h["command"].split()[-1])
                hooks.setdefault(event, []).append(group)
    return current


def kiro_hook(path):
    data = json.loads(path.read_text("utf-8"))
    for h in data["hooks"]:
        h["action"]["command"] = hook_command("kiro-ide", h["action"]["command"].split()[-1])
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def codex_env(text, add):
    text = re.sub(rf"(?ms)^{BEGIN}\n.*?^{END}\n", "", text)
    if not add:
        return text
    body = f'{BEGIN}\nAIDLC_HARNESS_NAME = "codex"\nAIDLC_HARNESS_DIR = ".codex"\n{END}\n'
    head = "[shell_environment_policy.set]\n"
    if head in text:
        return text.replace(head, head + body, 1)
    if re.search(r"(?m)^\[shell_environment_policy\]", text):
        raise SystemExit("Configure shell_environment_policy.set no Codex antes de instalar.")
    return text.rstrip("\n") + f"\n\n{head}{body}"


def git_ignore(text, add):
    text = re.sub(rf"(?ms)^{BEGIN}\n.*?^{END}\n", "", text)
    return text.rstrip("\n") + f"\n{BEGIN}\n/aidlc/\n{END}\n" if add else text


def plan(home, add):
    out = {}
    for client, path in (("claude", home / ".claude/settings.json"), ("codex", home / ".codex/hooks.json")):
        data = json.loads(path.read_text("utf-8")) if path.exists() else {}
        out[path] = json.dumps(merge_hooks(data, client, add), ensure_ascii=False, indent=2) + "\n"
    for path, edit in ((home / ".codex/config.toml", codex_env), (home / ".config/git/ignore", git_ignore)):
        out[path] = edit(path.read_text("utf-8") if path.exists() else "", add)
    skills = {"claude": home / ".claude/skills/aidlc/SKILL.md", "codex": home / ".agents/skills/aidlc/SKILL.md",
              "kiro-ide": home / ".kiro/skills/aidlc/SKILL.md"}
    for client, path in skills.items():
        out[path] = pointer(client) if add else None
        folder = CLIENTS[client]
        for f in sorted((RUNTIME / client / folder / "agents").glob("aidlc-*")):
            if client != "codex" or f.suffix == ".toml":
                out[home / folder / "agents" / f.name] = agent(f) if add else None
    for f in sorted((RUNTIME / "kiro-ide/.kiro/hooks").glob("aidlc-*.json")):
        out[home / ".kiro/hooks" / f.name] = kiro_hook(f) if add else None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--remove", action="store_true")
    ap.add_argument("--home", type=Path, default=Path.home())
    ap.add_argument("--workspace", type=Path, help="pasta que reúne os projetos e guarda um único estado")
    args = ap.parse_args()
    if not RUNTIME.is_dir():
        raise SystemExit(f"AI-DLC {VERSION} não está instalado neste computador.")
    changes = plan(args.home, not args.remove)
    if args.remove:
        changes[LOCAL] = None
    elif args.workspace:
        if not args.workspace.is_dir():
            raise SystemExit(f"Pasta não encontrada: {args.workspace}")
        changes[LOCAL] = json.dumps({"workspace": args.workspace.resolve().as_posix()}, ensure_ascii=False) + "\n"
    for path, text in changes.items():
        old = path.read_text("utf-8") if path.exists() else None
        if old == text:
            continue
        print("remover" if text is None else "criar" if old is None else "alterar", path)
        if not args.apply:
            continue
        if text is None:
            path.unlink()
            if path.name == "SKILL.md" and not any(path.parent.iterdir()):
                path.parent.rmdir()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_name(path.name + ".aidlc-tmp")
            tmp.write_text(text, encoding="utf-8", newline="\n")
            os.replace(tmp, path)
    if args.apply:
        if args.remove:
            shutil.rmtree(CORE, ignore_errors=True)
        else:
            render_core()
    sys.stdout.reconfigure(encoding="utf-8")
    print("aplicado" if args.apply else "simulação, nada foi alterado")


if __name__ == "__main__":
    main()
