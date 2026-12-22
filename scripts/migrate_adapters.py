"""Audit Codex/Claude adapters. Writes require --apply and a fresh --backup or --restore."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

# Only byte-identical v1 installations (apart from line endings) are eligible.
# Other versions and local customizations always require manual review.
V1 = {
    ".claude/agents/code-reviewer/agent.md": "37fbd1ad7edb4fe1d8b41486431477d8972b44a7f33f0fa4d99331b54a56f0f9",
    ".claude/agents/data-engineer/agent.md": "9e8abf344423f56d595d625623cbf958ea2e7c20876f4860f9f485753eadb322",
    ".claude/agents/designer/agent.md": "9dc75eaa2c91727d6a6532c3cd7686462f4fa0a4176a7573c4ddcf598c1e43fc",
    ".claude/agents/dev-backend/agent.md": "c29edd15c8289282cbd6a695383b303214a611ec8b19b5d950689d8b72516d14",
    ".claude/agents/dev-frontend/agent.md": "7a84d8af4a000dd94cbf4306ede7944e657d23f6384aa4bd04e9e3128df34d3d",
    ".claude/agents/infra/agent.md": "7e396e12319cc43183f42428d5c297eb0fb4b96ddd36a616c3754b7168995b83",
    ".claude/agents/product-owner/agent.md": "1a068dfa8d5ce58dc1729c336c8921a3b2823d12f35c53b2a97baf92242a910f",
    ".claude/agents/qa-engineer/agent.md": "4f99edf680d52ae0ee5a65dd625ded2b705c84317e316a740607db61146f0510",
    ".codex/skills/code-reviewer/agents/openai.yaml": "caa6732e487e484f80132b193692a5fb66eb7a20582f03149695b4258249392c",
    ".codex/skills/code-reviewer/SKILL.md": "8e4e5e7bdbc70f1a6e3763bea78a3ed1da0f203142685b5f6bdc6d3843012f34",
    ".codex/skills/data-engineer/agents/openai.yaml": "994bc3e62a5a610b7a26b2d612bc5bfdb25f562ed6b34742cf5da15de0661f49",
    ".codex/skills/data-engineer/SKILL.md": "43aa69fb9e5746c9b660afff85cc24b0853af8131e732b62b63537b42562b6fc",
    ".codex/skills/designer/agents/openai.yaml": "26f64ec3a644f0ad0ab514f3805014aabdd4dca2fb9e05479dc23848fad9608b",
    ".codex/skills/designer/SKILL.md": "929481c57b947e1905a773477be948e1ae6bc0b9741ccbf97a90e299d4b12614",
    ".codex/skills/dev-agents-router/agents/openai.yaml": "67c63de93120e3af95d5b7abf52c2ea0158de182769ad47bf319ff22ae22a5e9",
    ".codex/skills/dev-agents-router/SKILL.md": "a84578ce437002a9591e70cdca5b9c145e88d62f59cdd26cdc2f946f67881fdc",
    ".codex/skills/dev-backend/agents/openai.yaml": "ac361cea90be05eb407c8b91211764055ee1c4a33a28c973db1e82310c07deec",
    ".codex/skills/dev-backend/SKILL.md": "da37119bd419f0cb4ee3a9a8fdaed97ba819b62adfaeb3be47c6e4073498d29c",
    ".codex/skills/dev-frontend/agents/openai.yaml": "6d5228b32173528c135c00dc165ccd0f834b9279d27fc3a704102e2556696c22",
    ".codex/skills/dev-frontend/SKILL.md": "eafaef814abf4e17edd64bcbe2c2135f263d1240d43dab3236a7e07f2e3bdc50",
    ".codex/skills/infra/agents/openai.yaml": "6a16657d9137c2e403834d888370779b21ca5af71dd4ae010e6c82bbb4af977e",
    ".codex/skills/infra/SKILL.md": "c71cccfe418f0810073b900292771f97643044a89a67b16093ecf397da8dd7c9",
    ".codex/skills/product-owner/agents/openai.yaml": "2c3c9efaeffd07d6a151efbc0a80abb509ae07e66ac7f36d6afbef92dd97d2b5",
    ".codex/skills/product-owner/SKILL.md": "e40901455cf2c5fd186a66074ca15a1d8aa47b20ea905f71527b9c48e43f7975",
    ".codex/skills/qa-engineer/agents/openai.yaml": "6a7618729c412e59129326acfe4324e6fcbbe078e2746316f37fa00d93f15f7a",
    ".codex/skills/qa-engineer/SKILL.md": "629188d3f176ce985c074b733c9e4a5189fc9d1312f1cebe3e93b50b105ca053",
}
PATTERNS = (
    "AGENTS.md", ".codex/AGENTS.md", ".codex/config.toml", ".claude/CLAUDE.md",
    ".codex/skills/*/SKILL.md", ".codex/skills/*/agents/openai.yaml",
    ".codex/agents/*.toml", ".claude/agents/*/agent.md", ".claude/agents/*.md",
    ".claude/skills/*/SKILL.md",
)
REFERENCE = re.compile(r"desktop/+dev/+agents\b|\.codex/agents/|\.claude/agents/", re.I)
MARKER = "AI-DLC adapter v2"


def known(name, data):
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest() == V1.get(name)


def render(data, target):
    text = data.decode("utf-8-sig").replace("\r\n", "\n")
    readme = (target / "README.md").as_posix()
    instruction = (f"Read {readme} for the {MARKER}. Use AI-DLC only in projects "
                   "already configured for it. Otherwise follow local project instructions.")
    if text.startswith("interface:"):
        text = re.sub(r"(?m)^  default_prompt: .*",
                      lambda _: "  default_prompt: " + json.dumps(instruction), text)
        text = text.replace(" from Dev/agents", "")
    else:
        header = text.split("\n---\n", 1)[0]
        header = re.sub(r"(?m)^description: Thin Codex .*?\. Use when ",
                        "description: Use when ", header)
        text = header + "\n---\n\n" + instruction + "\n"
    return text.replace("\n", "\r\n" if b"\r\n" in data else "\n").encode()


def regular(path):
    return path.resolve() == path and path.is_file() and path.stat().st_nlink == 1


def audit(home, target):
    changes = {}
    for path in sorted({p for pattern in PATTERNS for p in home.glob(pattern)}):
        name = path.relative_to(home).as_posix()
        if not regular(path):
            print("SKIP-LINK", name)
            continue
        data = path.read_bytes()
        text = data.decode("utf-8-sig", errors="replace")
        if known(name, data):
            changes[name] = (data, render(data, target))
            print("MIGRATE", name)
        elif MARKER in text:
            print("V2", name)
        elif REFERENCE.search(text.replace("\\", "/")):
            print("MANUAL", name)
    return changes


def save(home, target, backup, changes):
    backup.mkdir(mode=0o700)
    for name, (original, _) in changes.items():
        path = backup / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(original)
    manifest = dict(home=str(home), target=str(target), files=list(changes))
    (backup / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


def restore(home, backup):
    manifest = json.loads((backup / "manifest.json").read_text(encoding="utf-8"))
    if manifest["home"] != str(home):
        raise ValueError("Backup belongs to a different home")
    changes = {}
    for name in manifest["files"]:
        if name not in V1 or not regular(backup / name):
            raise ValueError(f"Invalid backup path: {name}")
        data = (backup / name).read_bytes()
        if not known(name, data):
            raise ValueError(f"Modified backup: {name}")
        if not regular(home / name):
            raise ValueError(f"Missing or linked adapter: {name}")
        if (home / name).read_bytes() != data:
            changes[name] = (render(data, Path(manifest["target"])), data)
            print("RESTORE", name)
    return changes


def check(path, expected):
    if not regular(path) or path.read_bytes() != expected:
        raise ValueError(f"Refusing to overwrite changed adapter: {path}")


def replace(path, before, after):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(after)
    try:
        check(path, before)
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument("--target", type=Path, default=Path(__file__).resolve().parents[1])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--backup", type=Path, help="New directory outside the repository")
    mode.add_argument("--restore", type=Path, help="Existing backup directory")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    home, target = args.home.resolve(strict=True), args.target.resolve()
    if args.apply and not (args.restore or args.backup):
        parser.error("--apply requires --backup DIR or --restore DIR")
    changes = restore(home, args.restore.resolve()) if args.restore else audit(home, target)
    for name, (before, _) in changes.items():
        check(home / name, before)
    print("APPLY" if args.apply else "DRY-RUN", len(changes), "files")
    if not args.apply or not changes:
        return
    if args.backup:
        backup = args.backup.resolve()
        if backup.is_relative_to(target) or not (target / "README.md").is_file():
            parser.error("Require target README.md and backup outside target")
        save(home, target, backup, changes)
    for name, (before, after) in changes.items():
        replace(home / name, before, after)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(str(exc)) from exc
