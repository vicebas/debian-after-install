#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

python3 -m pip install -r requirements.txt pyinstaller

pyinstaller   --onefile   --name debian-after-install   --add-data "config:config"   --add-data "web:web"   app.py

echo "Binary created at dist/debian-after-install"
