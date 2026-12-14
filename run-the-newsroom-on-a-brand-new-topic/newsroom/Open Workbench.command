#!/bin/sh
cd "$(dirname "$0")" || exit 1
[ -d .venv ] || python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt && .venv/bin/python workbench.py
