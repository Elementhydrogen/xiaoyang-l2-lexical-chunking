#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONDONTWRITEBYTECODE=1

MODE="${1:---fast}"
echo "=== Xiaoyang AI Research Group · LexiChunk L2 Reproducibility Suite ($MODE) ==="

echo "[1/5] Running bilingual simulator unit tests (l2_sim.test_l2_sim)..."
PYTHONPATH="$ROOT/code" python3 -m unittest l2_sim.test_l2_sim -v

echo "[2/5] Running Sprint-1 mathematical theory verification (verify_l2_chunk_theory.py)..."
PYTHONPATH="$ROOT/code" python3 "$ROOT/code/theory/verify_l2_chunk_theory.py" > /dev/null

echo "[3/5] Running Sprint-2 6-corpus empirical theory calibration (verify_l2_empirical_calibration.py)..."
PYTHONPATH="$ROOT/code" python3 "$ROOT/code/theory/verify_l2_empirical_calibration.py" > /dev/null

echo "[4/5] Running Sprint-2 4-corpus real human L2 evaluation (run_l2_real_human_eval.py)..."
PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_real_human_eval.py" > /dev/null

echo "[5/5] Running Sprint-2 L2-C1..C4 365-day longitudinal simulation (run_l2_c1_c4_365d.py)..."
PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_c1_c4_365d.py" > /dev/null

if [[ "$MODE" == "--full" ]]; then
  echo "[FULL 1/2] Rerunning Sprint-1 M=15 iso-time benchmark (run_l2_benchmark_s1.py)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_benchmark_s1.py" > /dev/null
  echo "[FULL 2/2] Rerunning Sprint-2 M=15 iso-time benchmark (run_l2_benchmark_s2.py)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_benchmark_s2.py" > /dev/null
else
  echo "[INFO] Fast mode skipped M=15 benchmark reruns (pass --full to include run_l2_benchmark_s1.py & s2.py)."
fi

echo "=== ALL LEXICHUNK L2 REPRODUCIBILITY CHECKS PASSED (EXIT 0) ==="
