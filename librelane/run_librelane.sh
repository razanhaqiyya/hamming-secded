#!/usr/bin/env bash
# ============================================================================
# Helper script to run LibreLane RTL-to-GDSII flow on Sky130 (and optional GF180MCU)
# Prerequisites:
#   1. Start Docker Desktop on Windows (WSL2 backend enabled)
#   2. Install LibreLane in WSL2: pip install librelane
# Usage:
#   bash run_librelane.sh              # Run hamming_core & detect_only on Sky130
#   bash run_librelane.sh --cross-pdk  # Also run hamming_core on GF180MCU
# ============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

echo "[1/3] Running LibreLane Sky130 for hamming_core..."
librelane --dockerized librelane/config.json

echo "[2/3] Running LibreLane Sky130 for detect_only (PPA comparison)..."
librelane --dockerized librelane/config_detect.json

if [[ "${1:-}" == "--cross-pdk" ]]; then
    echo "[3/3] Running LibreLane GF180MCU (Cross-PDK comparison)..."
    librelane --dockerized --pdk gf180mcuD librelane/config.json
fi

echo "[DONE] Parsing metrics from latest runs..."
python3 "$SCRIPT_DIR/parse_logs.py"
