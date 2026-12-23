"""Localiza os registros locais de um ou mais tickets no workspace. Não altera nada."""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

LOCAL = Path(__file__).resolve().parents[1] / "engine/local.json"


def ticket_id(text):
    """Número do item em um link do Monday (/pulses/<id>) ou o próprio número."""
    found = re.search(r"/pulses/(\d+)", text) or re.fullmatch(r"\s*#?(\d{6,})\s*", text)
    return found[1] if found else None


def branch(project):
    done = subprocess.run(["git", "-C", str(project), "branch", "--show-current"], capture_output=True, text=True)
    return done.stdout.strip()


def projects(work):
    """Projetos do workspace e sua branch, sem repetir atalhos de pasta."""
    found = {git.parent.resolve() for git in work.glob("*/.git")}
    repos = sorted(p for p in found if p.is_relative_to(work))
    with ThreadPoolExecutor(8) as pool:
        return dict(zip(repos, pool.map(branch, repos)))


def find(work, number, repos):
    rows = []
    for project, current in repos.items():
        folder = project / ".vscode/.ticket" / number
        files = sorted(f.name for f in folder.glob("*.md") if f.stat().st_size) if folder.is_dir() else []
        if folder.is_dir() or number in current:
            rows.append({"projeto": project.name, "branch": current, "branch_do_ticket": number in current,
                         "pasta": folder.as_posix(), "registros": files})
    backlog = [f.as_posix() for f in (work / f"tickets-backlog/{number}.md",
                                      work / f"tickets-backlog/review-{number}.md") if f.is_file()]
    return {"ticket": number, "projetos": sorted(rows, key=lambda r: not r["branch_do_ticket"]), "backlog": backlog}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tickets", nargs="+")
    ap.add_argument("--workspace", type=Path)
    args = ap.parse_args()
    if not args.workspace and not LOCAL.is_file():
        raise SystemExit("Workspace não configurado. Use --workspace ou instale com --workspace.")
    work = (args.workspace or Path(json.loads(LOCAL.read_text("utf-8"))["workspace"])).resolve()
    sys.stdout.reconfigure(encoding="utf-8")
    numbers, bad = [], []
    for text in args.tickets:
        number = ticket_id(text)
        (numbers if number else bad).append(number or text)
    repos = projects(work)
    out = [find(work, n, repos) for n in dict.fromkeys(numbers)]
    print(json.dumps({"tickets": out, "nao_reconhecidos": bad}, ensure_ascii=False, indent=2))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
