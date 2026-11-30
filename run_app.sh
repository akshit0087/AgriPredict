#!/usr/bin/env bash
# One-click start for macOS / Linux: creates .venv on first run, installs packages, launches the app.
set -e
cd "$(dirname "$0")"
if [ ! -d ".venv" ]; then
  echo "Creating virtual environment (.venv)..."
  python3 -m venv .venv
  .venv/bin/pip install --upgrade pip
  .venv/bin/pip install -r requirements.txt
fi
.venv/bin/python -m streamlit run app.py
