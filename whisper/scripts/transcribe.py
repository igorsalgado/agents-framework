#!/usr/bin/env python3
"""Comando único do agente Whisper: start -> submit -> wait -> result.

Roda em Windows, Linux ou macOS com Python 3.8+ (somente biblioteca padrão).
stdout recebe exatamente um JSON final; stderr recebe diagnóstico do Docker e
um evento com o job_id para reconexão.
"""
import argparse
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

ARTIFACTS = ("text", "srt", "segments", "metadata")
LANGUAGES = ("pt", "en", "es", "auto")


class Finished(Exception):
    def __init__(self, body: dict, code: int):
        super().__init__(code)
        self.body = body
        self.code = code


class ArgumentError(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ArgumentError(message)


def parse(argv):
    parser = Parser(description="Transcreve uma gravação com o Whisper Box e devolve os caminhos da saída.")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--input", help="Caminho de uma gravação finalizada.")
    target.add_argument("--job", help="job_id existente para retomar o acompanhamento.")
    parser.add_argument("--language", choices=LANGUAGES, default=None, help="pt (padrão), en, es ou auto.")
    parser.add_argument("--project-root", help="Raiz do Whisper Box; padrão: WHISPER_BOX_ROOT ou ~/Desktop/Dev/whisper-box.")
    parser.add_argument("--timeout-seconds", type=int, default=7200, help="Orçamento total de espera (1 a 86400).")
    args = parser.parse_args(argv)
    if args.job and args.language:
        raise ArgumentError("--language só se aplica a --input.")
    if not 1 <= args.timeout_seconds <= 86400:
        raise ArgumentError("--timeout-seconds deve estar entre 1 e 86400.")
    return args


def project_root(explicit):
    root = explicit or os.environ.get("WHISPER_BOX_ROOT")
    return Path(root) if root else Path.home() / "Desktop" / "Dev" / "whisper-box"


def make_box(runner: Path):
    def box(*arguments):
        completed = subprocess.run([sys.executable, str(runner)] + list(arguments), stdout=subprocess.PIPE)
        lines = [line for line in completed.stdout.decode("utf-8", "replace").splitlines() if line.strip()]
        if len(lines) != 1:
            raise RuntimeError("O projeto deve retornar uma linha JSON em stdout.")
        return json.loads(lines[0]), completed.returncode
    return box


def run(args) -> None:
    runner = project_root(args.project_root) / "whisper-box.py"
    if not runner.is_file():
        raise Finished({"error": {"code": "project_not_found",
                                  "message": "Configure WHISPER_BOX_ROOT ou --project-root com o projeto "
                                             "Whisper Box preparado."}}, 1)
    if args.input and not Path(args.input).is_file():
        raise Finished({"error": {"code": "input_not_found",
                                  "message": "Informe uma gravacao finalizada existente."}}, 3)
    box = make_box(runner)
    body, code = box("start")
    if code != 0:
        raise Finished(body, code)
    job_id = args.job
    if args.input:
        body, code = box("submit", "--input", str(Path(args.input).resolve()), "--language", args.language or "pt")
        if code != 0:
            raise Finished(body, code)
        job_id = body.get("job_id")
    if not job_id:
        raise RuntimeError("O projeto nao devolveu um job_id.")
    args.known_job = job_id
    print(json.dumps({"event": "whisper_waiting", "job_id": job_id}), file=sys.stderr, flush=True)

    deadline = time.monotonic() + args.timeout_seconds
    observed = None
    while True:
        remaining = math.ceil(deadline - time.monotonic())
        if remaining <= 0:
            raise Finished({"job_id": job_id, "status": (observed or {}).get("status"),
                            "timed_out": True, "wait_budget_exhausted": True}, 2)
        observed, code = box("wait", "--job", job_id, "--timeout", str(min(30, remaining)))
        if code == 2:
            continue
        if code != 0:
            raise Finished(observed, code)
        result, code = box("result", "--job", job_id)
        if code == 4:
            continue
        if code != 0:
            raise Finished(result, code)
        if result.get("status") != "succeeded":
            raise RuntimeError("Estado final inesperado.")
        files = result.get("files") or {}
        for key in ARTIFACTS:
            if not files.get(key) or not Path(files[key]).is_file():
                raise RuntimeError("Artefatos finais ausentes ou inacessiveis.")
        raise Finished(result, 0)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    args = None
    try:
        args = parse(sys.argv[1:] if argv is None else argv)
        args.known_job = args.job
        run(args)
        raise RuntimeError("Fluxo encerrado sem resultado.")
    except Finished as finished:
        body, code = finished.body, finished.code
    except ArgumentError as error:
        body, code = {"error": {"code": "invalid_arguments", "message": str(error)}}, 3
    except Exception as error:  # Qualquer falha vira JSON, preservando o job_id conhecido.
        body = {"job_id": getattr(args, "known_job", None),
                "error": {"code": "agent_operation_failed", "message": str(error)}}
        code = 1
    print(json.dumps(body, ensure_ascii=False, separators=(",", ":")), flush=True)
    return code


if __name__ == "__main__":
    sys.exit(main())
