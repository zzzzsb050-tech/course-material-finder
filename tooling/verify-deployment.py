"""Check two independent local starts using the same indexed sample database."""

import json
import os
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from urllib.error import URLError
from urllib.request import Request, urlopen


BACKEND = Path(__file__).resolve().parents[1] / "backend"


def get_json(port, path, payload=None):
    body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode()
    request = Request(
        f"http://127.0.0.1:{port}{path}",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=3) as response:
        return json.load(response)


def check_start(database):
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]

    env = {name: value for name, value in os.environ.items() if not name.startswith("LLM_")}
    env["COURSE_DB_PATH"] = str(database)
    env["COURSE_MATERIALS_DIR"] = str(BACKEND / "samples")
    args = [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", str(port)]
    service = subprocess.Popen(
        args, cwd=BACKEND, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    try:
        for _ in range(40):
            if service.poll() is not None:
                raise RuntimeError("The verification backend exited before becoming healthy.")
            try:
                health = get_json(port, "/api/health")
                break
            except (URLError, TimeoutError):
                time.sleep(0.25)
        else:
            raise RuntimeError("The verification backend did not become healthy.")

        materials = get_json(port, "/api/materials")
        query = get_json(port, "/api/search", {"query": "合法域名", "expand": True})
        assert health == {"status": "ok", "modelConfigured": False}, health
        assert len(materials) == 3, materials
        assert query["mode"] == "fallback", query
        target = next(item for item in query["results"] if item["materialId"] == "mobile-network-md")
        assert target["page"] == 2, target
        page = get_json(port, "/api/materials/mobile-network-md/pages/2")
        assert target["excerpt"] in " ".join(page["text"].split())
        return {"health": 200, "materials": len(materials), "mode": query["mode"], "source": [target["materialId"], target["page"]]}
    finally:
        if service.poll() is None:
            service.terminate()
        try:
            logs, _ = service.communicate(timeout=8)
        except subprocess.TimeoutExpired:
            service.kill()
            logs, _ = service.communicate(timeout=8)
        if sys.exc_info()[0] is not None:
            print(logs, file=sys.stderr, end="")


if __name__ == "__main__":
    scratch = BACKEND / "runtime"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="deployment-check-", dir=scratch) as directory:
        root = Path(directory)
        database = root / "catalog.sqlite3"
        startup = check_start(database)
        assert database.is_file()
        restart = check_start(database)
        assert startup == restart, (startup, restart)
        print(json.dumps({"startup": startup, "restart": restart}))
