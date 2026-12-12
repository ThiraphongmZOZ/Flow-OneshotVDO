#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "===================================================================="
echo "  Flow-OneshotVDO (auto-make-short) — One-Click macOS/Linux Setup"
echo "===================================================================="
echo ""
echo "[1/4] Installing Python dependencies..."
python3 -m pip install -r "$ROOT/skills/auto-make-short/scripts/requirements.txt"

echo ""
echo "[2/4] Initializing studio folders, Thai fonts, 7 Mood BGMs & 16 SFX..."
python3 "$ROOT/skills/auto-make-short/scripts/init_studio.py" --workspace "$ROOT"

echo ""
echo "[3/4] Running interactive config setup wizard (press Enter for defaults)..."
python3 "$ROOT/skills/auto-make-short/scripts/setup_config.py" --workspace "$ROOT"

echo ""
echo "[4/4] Running System Doctor pre-flight check..."
python3 "$ROOT/skills/auto-make-short/scripts/setup_config.py" --workspace "$ROOT" --doctor

echo ""
echo "===================================================================="
echo "  Setup complete! Open this folder in Antigravity / Claude / Cursor"
echo "  and send any topic to start producing videos One-Shot!"
echo "===================================================================="
