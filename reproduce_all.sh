#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONDONTWRITEBYTECODE=1

MODE="${1:---fast}"
case "$MODE" in
  --rt-scale|--rt-traces|--rt-exchange|--rt-deadline|--retry-rt|--choice-limit|--retry-choice|--retry-slot|--error-timing|--history|--net-return|--net-check)
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
    if [[ "$MODE" == "--rt-scale" ]]; then
      python3 -B "$ROOT/code/experiments/l2_rt_scale.py"
    elif [[ "$MODE" == "--rt-traces" ]]; then
      python3 -B "$ROOT/code/experiments/l2_rt_traces.py"
    elif [[ "$MODE" == "--rt-exchange" ]]; then
      python3 -B "$ROOT/code/experiments/l2_rt_exchange.py"
    elif [[ "$MODE" == "--rt-deadline" ]]; then
      python3 -B "$ROOT/code/experiments/l2_rt_deadline.py"
    elif [[ "$MODE" == "--retry-rt" ]]; then
      python3 -B "$ROOT/code/experiments/l2_retry_rt.py"
    elif [[ "$MODE" == "--choice-limit" ]]; then
      python3 -B "$ROOT/code/experiments/l2_choice_limit.py"
    elif [[ "$MODE" == "--retry-choice" ]]; then
      python3 -B "$ROOT/code/experiments/l2_retry_choice.py"
    elif [[ "$MODE" == "--retry-slot" ]]; then
      python3 -B "$ROOT/code/experiments/l2_retry_slot.py"
      python3 -B "$ROOT/code/experiments/l2_retry_summary.py"
      python3 -B "$ROOT/code/experiments/plot_retry_slot.py"
    elif [[ "$MODE" == "--error-timing" ]]; then
      for script in l2_error_timing l2_error_timing_summary l2_streak_policy l2_streak_cap; do
        python3 -B "$ROOT/code/experiments/$script.py"
      done
    elif [[ "$MODE" == "--history" ]]; then
      for script in l2_history_exchange l2_history_summary l2_history_calendar l2_history_signal; do
        python3 -B "$ROOT/code/experiments/$script.py"
      done
    elif [[ "$MODE" == "--net-return" ]]; then
      for script in l2_net_return l2_net_summary l2_net_crossover plot_net_return; do
        python3 -B "$ROOT/code/experiments/$script.py"
      done
    fi
    python3 -B -m unittest discover -s "$ROOT/code/experiments" -p 'test_l2*.py'
    PYTHONPATH="$ROOT/code" python3 -B -m unittest l2_sim.test_l2_sim
    exit 0
    ;;
  --fast|--full|--external|--schedules) ;;
  *) echo "Usage: bash reproduce_all.sh [--fast|--full|--external|--schedules|--net-check|--net-return|--history|--error-timing|--retry-slot|--retry-choice|--choice-limit|--retry-rt|--rt-deadline|--rt-exchange|--rt-traces|--rt-scale]" >&2; exit 2 ;;
esac
EXT_DIR="${LEXICHUNK_EXT_DATA_DIR:-/tmp/xiaoyang_l2_datasets/parsed}"

export LEXICHUNK_EXT_DATA_DIR="$EXT_DIR"
run_schedules() {
  export OPENBLAS_NUM_THREADS=1
  echo "Recomputing scheduling experiments (offline)"
  for script in l2_reversal_mechanism l2_reversal_sensitivity l2_delayed_retrieval l2_order_control l2_format_robustness l2_error_retry l2_gain_grid l2_dose_control l2_review_calendar l2_staggered l2_robust_order l2_order_items; do
    echo "  -> $script"
    PYTHONPATH="$ROOT/code" python3 -B "$ROOT/code/experiments/$script.py"
  done
  python3 -B "$ROOT/code/experiments/l2_delayed_retrieval.py" --replay-exploration
}
if [[ "$MODE" == "--schedules" ]]; then
  run_schedules
  exit 0
fi

echo "=== Xiaoyang AI Research Group · LexiChunk L2 Reproducibility Suite ($MODE) ==="

echo ""
if [[ "$MODE" != "--external" ]]; then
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
fi
echo "--- Part B: External Human Corpus Checks (requires $EXT_DIR) ---"
if [[ -d "$EXT_DIR" ]] && [[ -n "$(ls -A "$EXT_DIR" 2>/dev/null)" ]]; then
  echo "[B1/3] Running Sprint-2 6-corpus empirical calibration (verify_l2_empirical_calibration.py)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/theory/verify_l2_empirical_calibration.py"

  echo "[B2/3] Running Sprint-2 4-corpus real human L2 evaluation (run_l2_real_human_eval.py)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_real_human_eval.py" --data-root "$EXT_DIR"

  echo "[B3/3] Running learner-level retrospective ranking (run_l2_digital_twin_ope.py)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_digital_twin_ope.py"
else
  if [[ "$MODE" == "--external" ]]; then
    echo "No external data in $EXT_DIR" >&2
    exit 1
  fi
  echo "[SKIP] External parsed dataset directory not found or empty: $EXT_DIR"
  echo "       To run Part B (6-corpus calibration, 4-corpus human eval, retrospective ranking):"
  echo "       1. Download public open-access corpora listed in data/l2_public_data_catalog.md"
  echo "       2. Place parsed CSV/TSV files under $EXT_DIR (or set LEXICHUNK_EXT_DATA_DIR)"
  echo "       3. Re-run: bash reproduce_all.sh $MODE"
fi

if [[ "$MODE" == "--full" ]]; then
  echo ""
  echo "--- Part C: Historical benchmarks and corrected simulations (--full) ---"
  echo "[C1/5] Historical replay of Sprint-1 M=15 iso-time benchmark (run_l2_benchmark_s1.py)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_benchmark_s1.py"

  echo "[C2/5] Historical replay of Sprint-2 M=15 iso-time benchmark (run_l2_benchmark_s2.py)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_benchmark_s2.py"

  echo "[C3/5] Historical replay of Sprint-3 M=15 Pareto benchmark (run_l2_benchmark_s3.py)..."
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_benchmark_s3.py"
  echo "[C4/5] Corrected S3, single decay and strict daily budget"
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_benchmark_s3.py" --corrected
  echo "[C5/5] Paired 32-seed stress experiment"
  PYTHONPATH="$ROOT/code" python3 "$ROOT/code/experiments/run_l2_innovation_stress.py"
elif [[ "$MODE" == "--fast" ]]; then
  echo ""
  echo "[INFO] Fast mode skipped M=15 benchmark reruns (pass --full to include run_l2_benchmark_s1/s2/s3.py)."
fi

echo ""
if [[ "$MODE" == "--full" ]]; then run_schedules; fi
echo "=== ALL LEXICHUNK L2 REPRODUCIBILITY CHECKS COMPLETED (EXIT 0) ==="
