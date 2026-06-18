#!/usr/bin/env bash
# Reproduce the pilot (offline) and build the dashboard.
set -euo pipefail

echo "==> Building seed dataset"
python datasets/build_seed.py

echo "==> Validating dataset"
aup validate --path datasets/seed/seed_v1.jsonl || true

echo "==> Running pilot (mock model, offline)"
aup run --config configs/pilot.yaml

echo "==> Building dashboard"
python dashboards/build_dashboard.py results/pilot_mock

echo "==> Done. See results/pilot_mock/results.md and dashboards/dashboard.html"
