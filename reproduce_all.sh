#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONDONTWRITEBYTECODE=1

MODE="${1:---fast}"
EXT_DIR="${LEXICHUNK_EXT_DATA_DIR:-/tmp/xiaoyang_l2_datasets/parsed}"

echo "=== Xiaoyang AI Research Group · LexiChunk L2 Reproducibility Suite ($MODE) ==="

echo ""
echo "--- Part A: Offline Self-Contained Verification (zero external data required) ---"

echo "[A1/4] Running bilingual simulator unit tests (l2_sim.test_l2_sim)..."
PYTHONPATH="$ROOT/code" python3 -m unittest l2_sim.test_l2_sim -v

echo "[A2/4] Running Sprint-1 model-derived proposition checks (verify_l2_chunk_theory.py)..."
PYTHONPATH="$ROOT/code" python3 "$ROOT/code/theory/verify_l2_chunk_theory.py"

echo "[A3/4] Running Sprint-3 Pareto PMP & KKT 3-class syntax-edit checks (verify_l2_pareto_and_syntax_edit.py)..."
PYTHONPATH="$ROOT/code" python3 "$ROOT/code/theory/verify_l2_pareto_and_syntax_edit.py"

echo "[A4/4] Running Sprint-2 L2-C1..C4 365-day longitudinal simulation (run_l2_c1_c4_365d.py)..."
PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_c1_c4_365d.py"

echo ""
echo "--- Part B: External Human Corpus Checks (requires $EXT_DIR) ---"
if [[ -d "$EXT_DIR" ]] && [[ -n "$(ls -A "$EXT_DIR" 2>/dev/null)" ]]; then
  echo "[B1/3] Running Sprint-2 6-corpus empirical calibration (verify_l2_empirical_calibration.py)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/theory/verify_l2_empirical_calibration.py"

  echo "[B2/3] Running Sprint-2 4-corpus real human L2 evaluation (run_l2_real_human_eval.py)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_real_human_eval.py"

  echo "[B3/3] Running Sprint-3 data-driven memory digital twin & OPE (run_l2_digital_twin_ope.py)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_digital_twin_ope.py"
else
  echo "[SKIP] External parsed dataset directory not found or empty: $EXT_DIR"
  echo "       To run Part B (6-corpus calibration, 4-corpus human eval, digital twin OPE):"
  echo "       1. Download public open-access corpora listed in data/l2_public_data_catalog.md"
  echo "       2. Place parsed CSV/TSV files under $EXT_DIR (or set LEXICHUNK_EXT_DATA_DIR)"
  echo "       3. Re-run: bash reproduce_all.sh $MODE"
fi

if [[ "$MODE" == "--full" ]]; then
  echo ""
  echo "--- Part C: Full M=15 Iso-Time Simulation Benchmarks (--full) ---"
  echo "[C1/3] Running Sprint-1 M=15 iso-time benchmark (run_l2_benchmark_s1.py)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_benchmark_s1.py"

  echo "[C2/3] Running Sprint-2 M=15 iso-time benchmark (run_l2_benchmark_s2.py)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_benchmark_s2.py"

  echo "[C3/3] Running Sprint-3 M=15 Pareto benchmark (run_l2_benchmark_s3.py)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_benchmark_s3.py"
else
  echo ""
  echo "[INFO] Fast mode skipped M=15 benchmark reruns (pass --full to include run_l2_benchmark_s1/s2/s3.py)."
fi

echo ""
echo "=== ALL LEXICHUNK L2 REPRODUCIBILITY CHECKS COMPLETED (EXIT 0) ==="
