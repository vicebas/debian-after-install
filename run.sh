#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 is required"
  exit 1
fi

if ! python3 -c "import flask" >/dev/null 2>&1; then
  echo "Installing Python dependencies..."
  python3 -m pip install -r requirements.txt
fi

echo "Starting debian-after-install on http://127.0.0.1:3000"
python3 app.py
