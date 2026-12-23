"""Mostra o que já existe no workspace sobre um ou mais tickets. Não altera nada."""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[1] / "engine"
LOCAL = ENGINE / "local.json"
sys.path.insert(0, str(ENGINE))
from gate import repositories  # noqa: E402


def ticket_id(text):
    """Número do item em um link do Monday (/pulses/<id>) ou o próprio número."""
    found = re.search(r"/pulses/(\d+)", text) or re.fullmatch(r"\s*#?(\d{6,})\s*", text)
    return found[1] if found else None


def branch(project):
    done = subprocess.run(["git", "-C", str(project), "branch", "--show-current"], capture_output=True, text=True)
    return done.stdout.strip()


def projects(work):
    """Projetos do workspace e sua branch, sem repetir atalhos de pasta."""
    repos = repositories(work)
    with ThreadPoolExecutor(8) as pool:
        return dict(zip(repos, pool.map(branch, repos)))


def initiatives(work):
    """Iniciativas do AI-DLC no workspace e as que ficaram abertas dentro de um projeto."""
    found = []
    for pattern in ("aidlc/spaces/*/intents/intents.json", "*/aidlc/spaces/*/intents/intents.json",
                    "*/*/aidlc/spaces/*/intents/intents.json"):
        for path in work.glob(pattern):
            root = path.parents[4]
            if root == root.resolve():
                found += [{"nome": i["dirName"], "estado": i.get("status"), "projetos": i.get("repos") or [],
                           "raiz": root.as_posix()} for i in json.loads(path.read_text("utf-8"))]
    return found


def find(work, number, repos, intents=()):
    rows = []
    for project, current in repos.items():
        folder = project / ".vscode/.ticket" / number
        files = sorted(f.name for f in folder.glob("*.md") if f.stat().st_size) if folder.is_dir() else []
        if folder.is_dir() or number in current:
            rows.append({"projeto": project.relative_to(work).as_posix(), "branch": current, "branch_do_ticket": number in current,
                         "historico": folder.as_posix() if folder.is_dir() else None, "arquivos": files})
    backlog = [f.as_posix() for f in (work / f"tickets-backlog/{number}.md",
                                      work / f"tickets-backlog/review-{number}.md") if f.is_file()]
    own = {(work / r["projeto"]).as_posix() for r in rows if r["branch_do_ticket"]}
    return {"ticket": number, "iniciativas": [i for i in intents if number in i["nome"] or i["raiz"] in own],
            "projetos": sorted(rows, key=lambda r: not r["branch_do_ticket"]), "backlog": backlog}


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
    repos, intents = projects(work), initiatives(work)
    out = [find(work, n, repos, intents) for n in dict.fromkeys(numbers)]
    print(json.dumps({"tickets": out, "nao_reconhecidos": bad}, ensure_ascii=False, indent=2))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
