from __future__ import annotations

import json
import os
import shlex
import subprocess
from pathlib import Path
from typing import Dict, Any, List

from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
CONFIG_DIR = BASE_DIR / "config"
WEB_DIR = BASE_DIR / "web"

app = Flask(__name__, static_folder=str(WEB_DIR), static_url_path="")

def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)

PACKAGES: Dict[str, Any] = load_json(CONFIG_DIR / "packages.json")
PROFILES: Dict[str, Any] = load_json(CONFIG_DIR / "profiles.json")

def run_command(command: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        command,
        shell=True,
        cwd=str(BASE_DIR),
        capture_output=True,
        text=True,
        executable="/bin/bash",
        env=os.environ.copy(),
    )

def package_status(package_key: str) -> str:
    package = PACKAGES[package_key]
    check_cmd = package.get("check")
    if not check_cmd:
        return "unknown"
    result = run_command(check_cmd)
    return "installed" if result.returncode == 0 else "not_installed"

def install_package(package_key: str) -> Dict[str, Any]:
    package = PACKAGES[package_key]
    steps: List[str] = package.get("install", [])
    logs: List[Dict[str, Any]] = []

    if package_status(package_key) == "installed":
        return {
            "package": package_key,
            "status": "already_installed",
            "logs": [],
            "note": package.get("post_install_note"),
        }

    for index, step in enumerate(steps, start=1):
        result = run_command(step)
        logs.append(
            {
                "step": index,
                "command": step,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
            }
        )
        if result.returncode != 0:
            return {
                "package": package_key,
                "status": "failed",
                "logs": logs,
                "note": package.get("post_install_note"),
            }

    final_status = package_status(package_key)
    return {
        "package": package_key,
        "status": "ok" if final_status == "installed" else "completed_with_warning",
        "logs": logs,
        "note": package.get("post_install_note"),
    }

@app.get("/api/health")
def health():
    return jsonify({"ok": True})

@app.get("/api/packages")
def packages():
    payload = {}
    for key, value in PACKAGES.items():
        payload[key] = {
            "label": value["label"],
            "description": value.get("description", ""),
            "category": value.get("category", "Other"),
            "status": package_status(key),
        }
    return jsonify(payload)

@app.get("/api/profiles")
def profiles():
    return jsonify(PROFILES)

@app.post("/api/install")
def install():
    data = request.get_json(force=True, silent=True) or {}
    selected = data.get("packages", [])

    results = []
    for package_key in selected:
        if package_key not in PACKAGES:
            results.append(
                {
                    "package": package_key,
                    "status": "unknown_package",
                    "logs": [],
                    "note": None,
                }
            )
            continue
        results.append(install_package(package_key))

    return jsonify({"results": results})

@app.get("/")
def index():
    return send_from_directory(WEB_DIR, "index.html")

@app.get("/<path:path>")
def static_proxy(path: str):
    return send_from_directory(WEB_DIR, path)

if __name__ == "__main__":
    host = os.environ.get("DEV_SETUP_HOST", "127.0.0.1")
    port = int(os.environ.get("DEV_SETUP_PORT", "3000"))
    app.run(host=host, port=port, debug=False)
