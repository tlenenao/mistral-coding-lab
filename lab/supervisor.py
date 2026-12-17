#!/usr/local/bin/python
"""Small, restartable Vibe session supervisor. No external orchestration framework."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/data")
WORK = ROOT / "workspace"
STATE = ROOT / "state"
LOGS = ROOT / "logs"
REPORTS = ROOT / "reports"
STOP = False


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def env_int(name: str, default: int) -> int:
    return int(os.environ.get(name, default))


def paths() -> None:
    for p in (WORK, STATE, LOGS, REPORTS, ROOT / "vibe"):
        p.mkdir(parents=True, exist_ok=True)


def read_json(path: Path, default):
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return default


def write_json(path: Path, value) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
    tmp.replace(path)


def signal_stop(_signum, _frame):
    global STOP
    STOP = True


def model_probe() -> dict:
    base = os.environ["VLLM_BASE_URL"].rstrip("/")
    req = urllib.request.Request(base + "/models", headers={
        "Authorization": "Bearer " + os.environ.get("VLLM_API_KEY", "not-needed")
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            payload = json.loads(response.read())
        ids = [m.get("id") for m in payload.get("data", [])]
        expected = os.environ["VLLM_MODEL"]
        return {"ok": expected in ids, "expected": expected, "available": ids}
    except (OSError, urllib.error.URLError, json.JSONDecodeError) as exc:
        return {"ok": False, "error": str(exc)}


def doctor() -> int:
    probe = model_probe()
    print(json.dumps({"vllm": probe, "vibe": subprocess.run(
        ["vibe", "--version"], capture_output=True, text=True
    ).stdout.strip()}, indent=2))
    return 0 if probe.get("ok") else 1


def status() -> None:
    print(json.dumps(read_json(STATE / "status.json", {"state": "not-started"}), indent=2))


def export() -> None:
    paths()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    target = REPORTS / f"mistral-coding-lab-{stamp}.tar.gz"
    with tarfile.open(target, "w:gz") as archive:
        for name in ("workspace", "state", "logs", "reports", "vibe"):
            archive.add(ROOT / name, arcname=name)
    print(f"Archive créée : {target} ({target.stat().st_size} octets)")


def run_cycle(cycle: int, deadline: float, max_turns: int) -> int:
    prompt_file = WORK / "MISSION.md"
    if not prompt_file.exists() or not prompt_file.read_text().strip() or "Remplacer ce modèle" in prompt_file.read_text():
        print("MISSION.md absent, vide ou encore au format modèle : aucune exécution.")
        return 2

    task_file = STATE / "NEXT_TASK.md"
    if not task_file.exists():
        task_file.write_text(
            "Lis MISSION.md et l'état du projet. Détermine la prochaine tâche "
            "petite et vérifiable. Si aucune tâche n'est définie, commence par "
            "l'analyse et la planification, sans prétendre avoir terminé le projet. "
            "Mets à jour NEXT_TASK.md, PROGRESS.md et DECISIONS.md. "
            "N'effectue qu'une seule unité de travail vérifiable par session."
        )

    prompt = WORK / ".cycle-prompt.md"
    prompt.write_text(
        "Tu travailles dans /data/workspace. Lis MISSION.md, AGENTS.md s'il existe, "
        "ainsi que ../state/NEXT_TASK.md, PROGRESS.md et DECISIONS.md.\n"
        "Exécute uniquement la tâche courante. Vérifie le résultat avec des tests "
        "ou contrôles reproductibles. Mets à jour ../state/PROGRESS.md, "
        "NEXT_TASK.md et DECISIONS.md. Ne déclare pas le projet terminé sans "
        "preuves correspondant aux critères d'acceptation. Ne pousse jamais vers "
        "un dépôt distant. Un commit Git local est autorisé.\n"
        "Limite la session à une unité de travail.\n"
    )
    started = time.monotonic()
    logfile = LOGS / f"cycle-{cycle:04d}.log"
    cmd = ["vibe", "--workdir", str(WORK), "--prompt-file", str(prompt),
           "--max-turns", str(max_turns), "--output", "json", "--auto-approve"]
    with logfile.open("w") as out:
        proc = subprocess.Popen(cmd, cwd=WORK, stdout=out, stderr=subprocess.STDOUT)
        while proc.poll() is None and not STOP and time.monotonic() < deadline:
            if (STATE / "STOP_REQUESTED").exists():
                signal_stop(None, None)
                break
            time.sleep(2)
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=20)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        code = proc.returncode if proc.returncode is not None else 124
    record = {"cycle": cycle, "started_at": now(), "duration_seconds": round(time.monotonic()-started, 2),
              "exit_code": code, "log": str(logfile)}
    with (LOGS / "cycles.jsonl").open("a") as f:
        f.write(json.dumps(record) + "\n")
    return code


def start() -> int:
    paths()
    duration = env_int("LAB_DURATION_HOURS", 5)
    if duration not in (5, 72):
        raise SystemExit("LAB_DURATION_HOURS doit valoir 5 ou 72")
    max_cycles = env_int("LAB_MAX_CYCLES", 60)
    max_turns = env_int("LAB_MAX_TURNS", 12)
    deadline = time.monotonic() + duration * 3600
    status_data = {"state": "running", "started_at": now(), "duration_hours": duration, "cycle": 0}
    write_json(STATE / "status.json", status_data)
    signal.signal(signal.SIGTERM, signal_stop)
    signal.signal(signal.SIGINT, signal_stop)
    probe = model_probe()
    write_json(STATE / "preflight.json", probe)
    if not probe.get("ok"):
        status_data.update(state="blocked", reason="vLLM preflight failed", finished_at=now())
        write_json(STATE / "status.json", status_data)
        print("Préflight vLLM échoué. Vérifier URL, clé et identifiant modèle.")
        return 1
    for cycle in range(1, max_cycles + 1):
        if STOP or time.monotonic() >= deadline:
            break
        status_data.update(cycle=cycle, updated_at=now())
        write_json(STATE / "status.json", status_data)
        code = run_cycle(cycle, deadline, max_turns)
        if code == 2:
            time.sleep(env_int("LAB_IDLE_SLEEP_SECONDS", 15))
            continue
        if STOP:
            break
        time.sleep(2)
    status_data.update(state="stopped", finished_at=now())
    write_json(STATE / "status.json", status_data)
    (STATE / "STOP_REQUESTED").unlink(missing_ok=True)
    return 0


def main() -> int:
    paths()
    command = sys.argv[1] if len(sys.argv) > 1 else "status"
    if command == "doctor":
        return doctor()
    if command == "status":
        status()
        return 0
    if command == "export":
        export()
        return 0
    if command == "stop":
        (STATE / "STOP_REQUESTED").touch()
        print("Arrêt demandé. Le superviseur terminera la session Vibe en cours.")
        return 0
    if command == "serve":
        print("Conteneur prêt. Utiliser 'lab start' après dépôt du cahier des charges.")
        while True:
            time.sleep(3600)
    if command == "start":
        return start()
    raise SystemExit(f"Commande inconnue : {command}")


if __name__ == "__main__":
    raise SystemExit(main())
