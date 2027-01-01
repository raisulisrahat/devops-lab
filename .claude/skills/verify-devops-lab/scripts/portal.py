#!/usr/bin/env python3
"""Start, check and stop a disposable DevOps Lab portal for verification.

Run it with the repository's virtual environment:
  .venv/bin/python .claude/skills/verify-devops-lab/scripts/portal.py start [--real-vm] [--port N]
  .venv/bin/python .claude/skills/verify-devops-lab/scripts/portal.py doctor RUN
  .venv/bin/python .claude/skills/verify-devops-lab/scripts/portal.py stop RUN

Each run gets its own folder in ~/.devlab-verify. `stop` deletes its data and keeps its evidence.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import psutil

REPO = Path(__file__).resolve().parents[4]
CONTROLLER = REPO / "apps" / "controller"
STATIC = CONTROLLER / "devlab" / "static"
RUNS = Path.home() / ".devlab-verify"


def serve_fake(port: int) -> None:
    sys.path[:0] = [str(CONTROLLER), str(CONTROLLER / "tests")]
    import uvicorn
    from conftest import FakeRuntime
    from devlab.main import create_app

    uvicorn.run(create_app(runtime=FakeRuntime()), host="127.0.0.1", port=port)


def fetch(url: str) -> str:
    with urllib.request.urlopen(url, timeout=5) as response:
        return response.read().decode()


def load(name: str) -> tuple[Path, dict]:
    folder = RUNS / name
    record = folder / "run.json"
    if Path(name).name != name or not record.is_file():
        known = sorted(p.parent.name for p in RUNS.glob("*/run.json"))
        sys.exit(f"unknown run '{name}'. Known runs: {', '.join(known) or 'none'}")
    return folder, json.loads(record.read_text())


def owned_process(run: dict) -> psutil.Process | None:
    """The process this run started, or None if it exited or its PID was reused."""
    try:
        process = psutil.Process(run["pid"])
        if process.create_time() == run["created"] and process.status() != psutil.STATUS_ZOMBIE:
            return process
    except psutil.NoSuchProcess:
        pass
    return None


def problems(run: dict) -> list[str]:
    process = owned_process(run)
    if process is None:
        return ["the portal process is not running"]
    found = []
    if run["repo"] != str(REPO):
        found.append(f"the portal serves another checkout: {run['repo']}")
    listening = {c.laddr.port for p in [process, *process.children(recursive=True)]
                 for c in p.net_connections("tcp") if c.status == psutil.CONN_LISTEN}
    if run["port"] not in listening:
        return [*found, f"this run's process does not listen on port {run['port']}"]
    try:
        health = json.loads(fetch(run["url"] + "/api/health"))
        if health["lab_errors"] or not health["labs"]:
            found.append(f"loaded {health['labs']} labs, errors: {health['lab_errors']}")
        if 'id="stages"' not in fetch(run["url"] + "/"):
            found.append("the roadmap page did not render")
    except OSError as error:
        found.append(f"the portal does not answer: {error}")
    return found


def start(args: argparse.Namespace) -> int:
    port = args.port
    with socket.socket() as probe:
        try:
            probe.bind(("127.0.0.1", port))
        except OSError:
            sys.exit(f"port {port} is in use. Omit --port to pick a free one.")
        port = probe.getsockname()[1]

    name = f"{time.strftime('%Y%m%d-%H%M%S')}-{port}"
    folder = RUNS / name
    (folder / "evidence").mkdir(parents=True)
    command = ([sys.executable, "-m", "devlab", "--port", str(port)] if args.real_vm
               else [sys.executable, str(Path(__file__).resolve()), "_serve-fake", "--port", str(port)])
    env = {**os.environ, "PYTHONPATH": str(CONTROLLER), "PYTHONUNBUFFERED": "1",
           "DEVLAB_DATA_DIR": str(folder / "data"), "DEVLAB_LABS_DIR": str(REPO / "labs")}
    with (folder / "server.log").open("w") as log:
        child = subprocess.Popen(command, cwd=REPO, env=env, stdin=subprocess.DEVNULL, stdout=log,
                                 stderr=subprocess.STDOUT, start_new_session=True)
    run = {"repo": str(REPO), "url": f"http://127.0.0.1:{port}", "port": port, "pid": child.pid,
           "created": psutil.Process(child.pid).create_time(), "vm": "real" if args.real_vm else "fake"}
    (folder / "run.json").write_text(json.dumps(run, indent=2))

    deadline = time.monotonic() + 30
    while (found := problems(run)) and child.poll() is None and time.monotonic() < deadline:
        time.sleep(0.2)
    if found:
        print((folder / "server.log").read_text(), file=sys.stderr)
        stop_run(folder, run)
        sys.exit(f"the portal did not start: {'; '.join(found)}")
    print(f"RUN={name}\nURL={run['url']}\nEVIDENCE={folder / 'evidence'}")
    return 0


def doctor(args: argparse.Namespace) -> int:
    folder, run = load(args.run)
    found = problems(run)
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True)
    print(f"url       {run['url']} (pid {run['pid']})")
    print(f"checkout  {run['repo']} at {head.stdout.strip()}")
    print(f"data      {folder / 'data'}")
    print(f"vm        {run['vm']}")
    print(f"/labs     {'React client' if (STATIC / 'dist/catalog.js').is_file() else 'server-rendered'}")
    print(f"libraries {'local' if (STATIC / 'vendor').is_dir() else 'CDN, needs internet access'}")
    for problem in found:
        print(f"FAIL      {problem}")
    print("not worth driving" if found else "ready")
    return 1 if found else 0


def stop_run(folder: Path, run: dict) -> None:
    process = owned_process(run)
    if process:
        process.terminate()
        try:
            process.wait(10)
        except psutil.TimeoutExpired:
            process.kill()
            process.wait(5)
    shutil.rmtree(folder / "data", ignore_errors=True)


def stop(args: argparse.Namespace) -> int:
    folder, run = load(args.run)
    stop_run(folder, run)
    print(f"stopped. Evidence kept in {folder / 'evidence'}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a disposable DevOps Lab portal for verification.")
    commands = parser.add_subparsers(dest="command", required=True)
    begin = commands.add_parser("start", help="start a portal and wait until it is usable")
    begin.add_argument("--port", type=int, default=0, help="default: any free port")
    begin.add_argument("--real-vm", action="store_true", help="use Vagrant and VirtualBox, not the fake VM")
    begin.set_defaults(func=start)
    for name, func, text in (("doctor", doctor, "check that a run is worth driving"),
                             ("stop", stop, "stop a run, delete its data and keep its evidence")):
        command = commands.add_parser(name, help=text)
        command.add_argument("run", help="the RUN value that start printed")
        command.set_defaults(func=func)
    if sys.argv[1:2] == ["_serve-fake"]:
        serve_fake(int(sys.argv[3]))
        return 0
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
