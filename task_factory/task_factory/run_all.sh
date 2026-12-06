#!/usr/bin/env bash
# Build -> validate -> rebuild (repeatability) -> report.  Needs only Python 3.9+ and `patch`.
set -euo pipefail
cd "$(dirname "$0")"
SEED=${SEED:-0}
python3 -m factory.build --seed "$SEED" --out tasks
python3 -m factory.validate tasks --reps 3 --json results/validation.json
python3 -m factory.build --seed "$SEED" --out tasks_run2 >/dev/null
python3 -m factory.report tasks results/validation.json tasks_run2
