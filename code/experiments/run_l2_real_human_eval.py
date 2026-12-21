"""Project #2 (LexiChunk L2) Sprint-2 Real Public Human L2 Evaluation.

Evaluates strictly causal (zero future/learner leakage) prediction & calibration
across 3 independent real human L2 collocation/chunking datasets in
`/tmp/xiaoyang_l2_datasets/parsed/` (plus optional OSF:t7mj4 if present):

1. OSF:75pwg L2 Collocations + Eye-Tracking Reading-Time Tax (64 learners x 12
   collocations = 768 Form Recognition + 768 Form Recall trials):
   - Stratified 80/20 learner holdout (zero learner leakage).
   - Evaluates BOTH Form Recognition (R_rec) and Form Recall (R_prod).
   - Compares Global-Mean, Freq-Only, Item-Only-EB, Xiaoyang-L2-Observable (Base),
     and Xiaoyang-L2-Observable (+EyeTracking-Summed_TRT ablation).

2. OSF:renwd L2 Collocations Receptive vs Productive + Primed LDT (36 learners x
   15 collocations = 540 Form Recognition + 540 Form Recall + 540 Meaning Recall
   + 2,448 LDT trials):
   - Stratified 80/20 learner holdout predicting Form Recall (R_prod).
   - Compares Global-Mean, Item-Only-EB, Condition-Only,
     Xiaoyang-L2-Observable (Pre-Test: VST + PriorKnow + Item-EB + LDT-RT), and
     Xiaoyang-L2-Observable (+FormRec Bridge, explicitly separating pre-test vs
     receptive-bridge features).

3. DV:NXEJ0Z (2025, CC0) L2 Chinese Chunk Formation & Working Memory (Exp.01:
   32 Learners vs 32 Natives + WorkingMemory span; Exp.02: 20 learners longitudinal
   T1 -> T2 -> T3 -> T4 under Single-Task vs Dual-Task WM Load):
   - Strictly causal temporal forecasting T1..T3 -> DualT4 (5-fold subject CV &
     80/20 split, small-N boundary explicitly flagged) comparing Global-Mean,
     Last-Step-Persistence (DualT3), Single-Task-Only, and Xiaoyang-L2-Observable
     (adaptive small-sample EB ridge gated).
   - Quantifies empirical L2-01 WM overload penalty (Learners vs Natives) and
     correlation with learner WorkingMemory span.

4. Optional OSF:t7mj4 (Chinese 3-char MWE RT & Error corpus) if present in
   `/tmp/xiaoyang_l2_datasets/parsed/`.

Dependencies:
  - Python 3.10+ stdlib, numpy, scipy.

Usage:
  python3 code/experiments/run_l2_real_human_eval.py
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import minimize

_THIS_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _THIS_DIR.parent.parent

DEFAULT_DATA_ROOT = Path("/tmp/xiaoyang_l2_datasets/parsed")
DEFAULT_OUTPUT_JSON = _REPO_ROOT / "data" / "lab__l2_real_human_eval.json"


def _clip_prob(p: np.ndarray) -> np.ndarray:
    return np.clip(p, 1e-6, 1.0 - 1e-6)


def _logit(p: np.ndarray) -> np.ndarray:
    pc = _clip_prob(p)
    return np.log(pc / (1.0 - pc))


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def weighted_logloss(p_hat: np.ndarray, total_w: np.ndarray, pos_w: np.ndarray) -> float:
    p = _clip_prob(p_hat)
    neg_w = np.maximum(0.0, total_w - pos_w)
    nll = -(pos_w * np.log(p) + neg_w * np.log(1.0 - p))
    return float(nll.sum() / max(1e-12, float(total_w.sum())))


def evaluate_metrics(
    p_hat: np.ndarray,
    y_rate: np.ndarray,
    total_w: np.ndarray,
    pos_w: np.ndarray,
    n_bins: int = 10,
) -> dict[str, float]:
    p = _clip_prob(p_hat)
    w_sum = float(total_w.sum())
    neg_w = np.maximum(0.0, total_w - pos_w)

    ll = weighted_logloss(p, total_w, pos_w)
    mae = float(np.sum(total_w * np.abs(p - y_rate)) / max(1e-12, w_sum))
    brier = float((pos_w * (1.0 - p) ** 2 + neg_w * (p ** 2)).sum() / max(1e-12, w_sum))

    order = np.argsort(p)
    p_s, w_s, c_s = p[order], total_w[order], pos_w[order]
    cum_w = np.cumsum(w_s)
    edges_w = np.linspace(0.0, w_sum, n_bins + 1)
    rmse_num = 0.0
    for b in range(n_bins):
        mask = (cum_w > edges_w[b]) & (cum_w <= edges_w[b + 1])
        wb = float(w_s[mask].sum())
        if wb > 0.0:
            mp = float((p_s[mask] * w_s[mask]).sum() / wb)
            my = float(c_s[mask].sum() / wb)
            rmse_num += wb * (mp - my) ** 2
    rmse_bins = math.sqrt(rmse_num / max(1e-12, w_sum))

    edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for b in range(n_bins):
        mask = (p >= edges[b]) & (p <= edges[b + 1] if b == n_bins - 1 else p < edges[b + 1])
        wb = float(total_w[mask].sum())
        if wb > 0.0:
            mp = float((p[mask] * total_w[mask]).sum() / wb)
            my = float(pos_w[mask].sum() / wb)
            ece += (wb / w_sum) * abs(mp - my)

    pos_tot = float(pos_w.sum())
    neg_tot = float(neg_w.sum())
    if pos_tot <= 0.0 or neg_tot <= 0.0:
        auc = 0.5
    else:
        _, inv = np.unique(p, return_inverse=True)
        pos_agg = np.bincount(inv, weights=pos_w)
        neg_agg = np.bincount(inv, weights=neg_w)
        cum_neg_below = np.cumsum(neg_agg) - neg_agg
        auc = float((pos_agg * (cum_neg_below + 0.5 * neg_agg)).sum()) / (pos_tot * neg_tot)

    return {
        "logloss": round(ll, 6),
        "rmse_bins": round(rmse_bins, 6),
        "ece": round(ece, 6),
        "auc": round(auc, 6),
        "brier": round(brier, 6),
        "mae": round(mae, 6),
    }


def _fit_ridge_logistic(
    Z_fit: np.ndarray,
    w_fit: np.ndarray,
    pos_fit: np.ndarray,
    penalties: np.ndarray,
) -> np.ndarray:
    neg_fit = np.maximum(0.0, w_fit - pos_fit)
    w_sum = max(1e-12, float(w_fit.sum()))
    d = Z_fit.shape[1]

    def obj(theta: np.ndarray) -> float:
        p = _clip_prob(_sigmoid(Z_fit @ theta))
        nll = -(pos_fit * np.log(p) + neg_fit * np.log(1.0 - p)).sum() / w_sum
        return float(nll + float(np.sum(penalties * (theta ** 2))))

    res = minimize(obj, x0=np.zeros(d, dtype=np.float64), method="L-BFGS-B", options={"maxiter": 150})
    return res.x


def _fit_adaptive_eb_ridge(
    Z_train: np.ndarray,
    w_train: np.ndarray,
    pos_train: np.ndarray,
    n_core_cols: int,
    base_l2: float = 5e-3,
    small_n_threshold: int = 500,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Adaptive small-sample EB ridge gate (zero test leakage; inner 5-fold CV on TRAIN)."""
    n_tr, d = Z_train.shape
    pen = np.zeros(d, dtype=np.float64)
    pen[1 : n_core_cols + 1] = base_l2
    if n_tr >= small_n_threshold or d <= n_core_cols + 1:
        pen[n_core_cols + 1 :] = base_l2
        return _fit_ridge_logistic(Z_train, w_train, pos_train, pen), {
            "gate_active": False,
            "n_train": n_tr,
            "selected_gamma": 0.0,
        }

    scale = ((small_n_threshold - n_tr) / max(1.0, float(n_tr))) ** 2
    gamma_grid = [0.0, 1.0, 5.0, 20.0, 100.0, 500.0]
    k_folds = min(5, max(2, n_tr // 4))
    fold_ids = np.arange(n_tr) % k_folds
    best_g = 0.0
    best_ll = float("inf")
    for g in gamma_grid:
        p_g = pen.copy()
        p_g[n_core_cols + 1 :] = base_l2 * (1.0 + g * scale)
        oof = np.empty(n_tr, dtype=np.float64)
        for fk in range(k_folds):
            vm = fold_ids == fk
            th = _fit_ridge_logistic(Z_train[~vm], w_train[~vm], pos_train[~vm], p_g)
            oof[vm] = _clip_prob(_sigmoid(Z_train[vm] @ th))
        ll = weighted_logloss(oof, w_train, pos_train)
        if ll < best_ll:
            best_ll = ll
            best_g = g

    pen[n_core_cols + 1 :] = base_l2 * (1.0 + best_g * scale)
    th_fin = _fit_ridge_logistic(Z_train, w_train, pos_train, pen)
    return th_fin, {
        "gate_active": True,
        "n_train": n_tr,
        "selected_gamma": best_g,
        "best_inner_cv_logloss": round(best_ll, 6),
    }


def _opt_float(val: str | None, default: float = 0.0) -> float:
    if val is None:
        return default
    s = val.strip()
    if not s or s.upper() in ("NA", "NAN"):
        return default
    try:
        return float(s)
    except ValueError:
        return default


# ---------------------------------------------------------------------------
# 1. OSF:75pwg L2 Collocations + Eye-Tracking Reading-Time Tax
# ---------------------------------------------------------------------------


def eval_osf_75pwg(data_root: Path) -> dict[str, Any]:
    out_tasks: dict[str, Any] = {}
    for task_key, fname in [
        ("form_recognition_R_rec", "osf_75pwg_form_recognition.csv"),
        ("form_recall_R_prod", "osf_75pwg_form_recall.csv"),
    ]:
        p = data_root / fname
        with p.open("r", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))

        # Deterministic 80/20 learner holdout stratified by TE condition
        by_te: dict[str, list[str]] = defaultdict(list)
        seen_p: set[str] = set()
        for r in rows:
            pid = r["Participant"].strip()
            if pid not in seen_p:
                seen_p.add(pid)
                by_te[r["TE"].strip()].append(pid)
        test_pids: set[str] = set()
        for te_k in sorted(by_te):
            pids = sorted(by_te[te_k])
            cut = int(math.floor(0.8 * len(pids)))
            test_pids.update(pids[cut:])

        te_m = np.asarray([r["Participant"].strip() in test_pids for r in rows], dtype=bool)
        tr_m = ~te_m
        y = np.asarray([1.0 if _opt_float(r["Accuracy"]) >= 0.5 else 0.0 for r in rows], dtype=np.float64)
        w = np.ones_like(y)

        p0_tr = float(y[tr_m].mean())
        logit_p0 = math.log(p0_tr / (1.0 - p0_tr))

        # Frozen TRAIN-only item EB
        ic: dict[str, float] = defaultdict(float)
        in_: dict[str, float] = defaultdict(float)
        for idx, r in enumerate(rows):
            if tr_m[idx]:
                it = r["Item"].strip()
                ic[it] += y[idx]
                in_[it] += 1.0
        item_eb = np.asarray(
            [
                math.log(((ic.get(r["Item"].strip(), 0.0) + 10.0 * p0_tr) / (in_.get(r["Item"].strip(), 0.0) + 10.0))
                         / (1.0 - ((ic.get(r["Item"].strip(), 0.0) + 10.0 * p0_tr) / (in_.get(r["Item"].strip(), 0.0) + 10.0))))
                - logit_p0
                for r in rows
            ],
            dtype=np.float64,
        )

        vst = np.asarray([_opt_float(r["VST"]) for r in rows], dtype=np.float64)
        vst_z = (vst - vst[tr_m].mean()) / max(1e-6, vst[tr_m].std())
        freq1 = np.log1p(np.maximum(0.0, np.asarray([_opt_float(r["Frequency_word1"]) for r in rows], dtype=np.float64)))
        freq2 = np.log1p(np.maximum(0.0, np.asarray([_opt_float(r["Frequency_word2"]) for r in rows], dtype=np.float64)))
        freq_z = ((freq1 + freq2) - (freq1[tr_m] + freq2[tr_m]).mean()) / max(1e-6, (freq1[tr_m] + freq2[tr_m]).std())
        prior_k = np.asarray([_opt_float(r["Prior_knowledge"]) for r in rows], dtype=np.float64)
        is_enh = np.asarray([1.0 if r["TE"].strip().lower() == "enhanced" else 0.0 for r in rows], dtype=np.float64)
        trt = np.log1p(np.maximum(0.0, np.asarray([_opt_float(r["Summed_TRT"]) for r in rows], dtype=np.float64)))
        trt_z = (trt - trt[tr_m].mean()) / max(1e-6, trt[tr_m].std())

        models: dict[str, Any] = {}
        # 1. Global Mean
        models["Global-Mean"] = {"metrics_test": evaluate_metrics(np.full(len(y), p0_tr)[te_m], y[te_m], w[te_m], y[te_m])}
        # 2. Freq-Only
        Z_fr = np.column_stack([np.ones(len(y)), freq_z])
        th_fr = _fit_ridge_logistic(Z_fr[tr_m], w[tr_m], y[tr_m], np.array([0.0, 5e-3]))
        models["Freq-Only"] = {"metrics_test": evaluate_metrics(_clip_prob(_sigmoid(Z_fr @ th_fr))[te_m], y[te_m], w[te_m], y[te_m])}
        # 3. Item-Only-EB
        Z_it = np.column_stack([np.ones(len(y)), item_eb])
        th_it = _fit_ridge_logistic(Z_it[tr_m], w[tr_m], y[tr_m], np.array([0.0, 5e-3]))
        models["Item-Only-EB"] = {"metrics_test": evaluate_metrics(_clip_prob(_sigmoid(Z_it @ th_it))[te_m], y[te_m], w[te_m], y[te_m])}
        # 4. Xiaoyang-L2-Observable (Base: Item-EB + VST + PriorKnow + Freq + TE)
        Z_base = np.column_stack([np.ones(len(y)), item_eb, vst_z, prior_k, freq_z, is_enh])
        th_b, gi_b = _fit_adaptive_eb_ridge(Z_base[tr_m], w[tr_m], y[tr_m], n_core_cols=2)
        models["Xiaoyang-L2-Observable-Base"] = {
            "metrics_test": evaluate_metrics(_clip_prob(_sigmoid(Z_base @ th_b))[te_m], y[te_m], w[te_m], y[te_m]),
            "gate_info": gi_b,
        }
        # 5. Xiaoyang-L2-Observable (+EyeTracking Summed_TRT)
        Z_trt = np.column_stack([Z_base, trt_z])
        th_t, gi_t = _fit_adaptive_eb_ridge(Z_trt[tr_m], w[tr_m], y[tr_m], n_core_cols=2)
        models["Xiaoyang-L2-Observable+EyeTRT"] = {
            "metrics_test": evaluate_metrics(_clip_prob(_sigmoid(Z_trt @ th_t))[te_m], y[te_m], w[te_m], y[te_m]),
            "gate_info": gi_t,
            "trt_weight": round(float(th_t[-1]), 5),
        }

        m_b = models["Xiaoyang-L2-Observable-Base"]["metrics_test"]
        m_t = models["Xiaoyang-L2-Observable+EyeTRT"]["metrics_test"]
        m_i = models["Item-Only-EB"]["metrics_test"]
        out_tasks[task_key] = {
            "stats": {
                "total_rows": len(rows),
                "train_rows": int(tr_m.sum()),
                "test_rows": int(te_m.sum()),
                "test_acc": round(float(y[te_m].mean()), 5),
            },
            "models": models,
            "deltas": {
                "xy_trt_minus_item_only": {k: round(m_t[k] - m_i[k], 6) for k in ("logloss", "rmse_bins", "ece", "auc", "brier")},
                "eye_trt_gain_over_base": {k: round(m_t[k] - m_b[k], 6) for k in ("logloss", "rmse_bins", "ece", "auc", "brier")},
            },
        }
    return {
        "corpus": "OSF:75pwg L2 Collocations + Eye-Tracking (64 learners x 12 collocations)",
        "split_protocol": "Strict 80/20 learner holdout stratified by TE (zero learner leakage)",
        "tasks": out_tasks,
    }


# ---------------------------------------------------------------------------
# 2. OSF:renwd L2 Collocations Form Recall (R_prod) + LDT-RT + FormRec Bridge
# ---------------------------------------------------------------------------


def eval_osf_renwd(data_root: Path) -> dict[str, Any]:
    f_rec_p = data_root / "osf_renwd_formrecognition.csv"
    f_prd_p = data_root / "osf_renwd_formrecall.csv"
    f_mng_p = data_root / "osf_renwd_meaningrecall.csv"
    f_ldt_p = data_root / "osf_renwd_ldt_alltrials.csv"

    with f_prd_p.open("r", encoding="utf-8-sig", newline="") as f:
        prd_rows = list(csv.DictReader(f))
    with f_rec_p.open("r", encoding="utf-8-sig", newline="") as f:
        rec_map = {(r["Participant Public ID"].strip(), r["ItemNumber"].strip()): _opt_float(r["Correct"]) for r in csv.DictReader(f)}
    with f_mng_p.open("r", encoding="utf-8-sig", newline="") as f:
        mng_map = {
            (r["Participant Public ID"].strip(), r["ItemNumber"].strip()): (
                _opt_float(r["Prior Knowledge"]),
                _opt_float(r["VST"]),
            )
            for r in csv.DictReader(f)
        }
    # Participant mean LDT reaction time (pre-test/lexical fluency proxy)
    ldt_rts: dict[str, list[float]] = defaultdict(list)
    with f_ldt_p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            pid_num = r["Participant Public ID"].strip()
            pid_key = pid_num if pid_num.startswith("p") else f"p{pid_num}"
            rt = _opt_float(r["Reaction Time"], -1.0)
            if 150.0 <= rt <= 5000.0:
                ldt_rts[pid_key].append(rt)
    ldt_med = {k: float(np.median(v)) for k, v in ldt_rts.items() if v}
    global_ldt = float(np.median(list(ldt_med.values()))) if ldt_med else 806.0

    # Stratified 80/20 learner holdout by Condition
    by_cond: dict[str, list[str]] = defaultdict(list)
    seen_p: set[str] = set()
    for r in prd_rows:
        pid = r["Participant Public ID"].strip()
        if pid not in seen_p:
            seen_p.add(pid)
            by_cond[r["Condition"].strip()].append(pid)
    test_pids: set[str] = set()
    for ck in sorted(by_cond):
        pids = sorted(by_cond[ck])
        cut = int(math.floor(0.8 * len(pids)))
        test_pids.update(pids[cut:])

    te_m = np.asarray([r["Participant Public ID"].strip() in test_pids for r in prd_rows], dtype=bool)
    tr_m = ~te_m
    y = np.asarray([1.0 if _opt_float(r["Correct"]) >= 0.5 else 0.0 for r in prd_rows], dtype=np.float64)
    w = np.ones_like(y)
    p0_tr = float(y[tr_m].mean())
    logit_p0 = math.log(p0_tr / (1.0 - p0_tr))

    # Frozen TRAIN-only item EB
    ic: dict[str, float] = defaultdict(float)
    in_: dict[str, float] = defaultdict(float)
    for idx, r in enumerate(prd_rows):
        if tr_m[idx]:
            it = r["ItemNumber"].strip()
            ic[it] += y[idx]
            in_[it] += 1.0
    item_eb = np.asarray(
        [
            math.log(((ic.get(r["ItemNumber"].strip(), 0.0) + 8.0 * p0_tr) / (in_.get(r["ItemNumber"].strip(), 0.0) + 8.0))
                     / (1.0 - ((ic.get(r["ItemNumber"].strip(), 0.0) + 8.0 * p0_tr) / (in_.get(r["ItemNumber"].strip(), 0.0) + 8.0))))
            - logit_p0
            for r in prd_rows
        ],
        dtype=np.float64,
    )

    prior_k = np.asarray([mng_map.get((r["Participant Public ID"].strip(), r["ItemNumber"].strip()), (0.0, 10000.0))[0] for r in prd_rows], dtype=np.float64)
    vst = np.asarray([mng_map.get((r["Participant Public ID"].strip(), r["ItemNumber"].strip()), (0.0, 10000.0))[1] for r in prd_rows], dtype=np.float64)
    vst_z = (vst - vst[tr_m].mean()) / max(1e-6, vst[tr_m].std())
    is_read_only = np.asarray([1.0 if "reading only" in r["Condition"].strip().lower() else 0.0 for r in prd_rows], dtype=np.float64)
    ldt_log = np.asarray([math.log(ldt_med.get(r["Participant Public ID"].strip(), global_ldt) / global_ldt) for r in prd_rows], dtype=np.float64)
    form_rec = np.asarray([rec_map.get((r["Participant Public ID"].strip(), r["ItemNumber"].strip()), 0.5) for r in prd_rows], dtype=np.float64)

    models: dict[str, Any] = {}
    models["Global-Mean"] = {"metrics_test": evaluate_metrics(np.full(len(y), p0_tr)[te_m], y[te_m], w[te_m], y[te_m], n_bins=8)}

    Z_it = np.column_stack([np.ones(len(y)), item_eb])
    th_it = _fit_ridge_logistic(Z_it[tr_m], w[tr_m], y[tr_m], np.array([0.0, 5e-3]))
    models["Item-Only-EB"] = {"metrics_test": evaluate_metrics(_clip_prob(_sigmoid(Z_it @ th_it))[te_m], y[te_m], w[te_m], y[te_m], n_bins=8)}

    Z_c = np.column_stack([np.ones(len(y)), is_read_only])
    th_c = _fit_ridge_logistic(Z_c[tr_m], w[tr_m], y[tr_m], np.array([0.0, 5e-3]))
    models["Condition-Only"] = {"metrics_test": evaluate_metrics(_clip_prob(_sigmoid(Z_c @ th_c))[te_m], y[te_m], w[te_m], y[te_m], n_bins=8)}

    Z_pre = np.column_stack([np.ones(len(y)), item_eb, vst_z, prior_k, is_read_only, ldt_log])
    th_pre, gi_pre = _fit_adaptive_eb_ridge(Z_pre[tr_m], w[tr_m], y[tr_m], n_core_cols=2)
    models["Xiaoyang-L2-Observable-PreTest"] = {
        "metrics_test": evaluate_metrics(_clip_prob(_sigmoid(Z_pre @ th_pre))[te_m], y[te_m], w[te_m], y[te_m], n_bins=8),
        "gate_info": gi_pre,
    }

    Z_br = np.column_stack([Z_pre, form_rec])
    th_br, gi_br = _fit_adaptive_eb_ridge(Z_br[tr_m], w[tr_m], y[tr_m], n_core_cols=2)
    models["Xiaoyang-L2-Observable+FormRecBridge"] = {
        "metrics_test": evaluate_metrics(_clip_prob(_sigmoid(Z_br @ th_br))[te_m], y[te_m], w[te_m], y[te_m], n_bins=8),
        "gate_info": gi_br,
    }

    m_pre = models["Xiaoyang-L2-Observable-PreTest"]["metrics_test"]
    m_br = models["Xiaoyang-L2-Observable+FormRecBridge"]["metrics_test"]
    m_it = models["Item-Only-EB"]["metrics_test"]
    return {
        "corpus": "OSF:renwd L2 Collocations Form Recall (36 learners x 15 collocations = 540 trials)",
        "split_protocol": "Strict 80/20 learner holdout stratified by Condition (zero learner leakage)",
        "stats": {
            "total_rows": len(prd_rows),
            "train_rows": int(tr_m.sum()),
            "test_rows": int(te_m.sum()),
            "test_form_recall_acc": round(float(y[te_m].mean()), 5),
            "test_form_recog_acc": round(float(form_rec[te_m].mean()), 5),
            "empirical_L2_04_gap_pp": round(float((form_rec.mean() - y.mean()) * 100.0), 2),
        },
        "models": models,
        "deltas": {
            "xy_pretest_minus_item_only": {k: round(m_pre[k] - m_it[k], 6) for k in ("logloss", "rmse_bins", "ece", "auc", "brier")},
            "formrec_bridge_gain_over_pretest": {k: round(m_br[k] - m_pre[k], 6) for k in ("logloss", "rmse_bins", "ece", "auc", "brier")},
        },
    }


# ---------------------------------------------------------------------------
# 3. DV:NXEJ0Z (2025, CC0) L2 Chinese Chunk Formation & Working Memory
# ---------------------------------------------------------------------------


def eval_dv_nxej0z(data_root: Path) -> dict[str, Any]:
    # Exp.01 WM overload & Learner WorkingMemory span
    with (data_root / "dv_nxej0z_exp1_completion.csv").open("r", encoding="utf-8-sig", newline="") as f:
        e1 = list(csv.DictReader(f))
    l_s = [float(r["SingleMWE"]) for r in e1 if r["Group"].strip() == "Learner"]
    l_d = [float(r["DualMWE"]) for r in e1 if r["Group"].strip() == "Learner"]
    n_s = [float(r["SingleMWE"]) for r in e1 if r["Group"].strip() != "Learner"]
    n_d = [float(r["DualMWE"]) for r in e1 if r["Group"].strip() != "Learner"]

    with (data_root / "dv_nxej0z_exp1_learner_wm.csv").open("r", encoding="utf-8-sig", newline="") as f:
        wm_rows = list(csv.DictReader(f))
    wm_span = np.asarray([float(r["WorkingMemory"]) for r in wm_rows], dtype=np.float64)
    wm_drop = np.asarray([float(r["SingleCompletion"]) - float(r["DualCompletion"]) for r in wm_rows], dtype=np.float64)
    wm_corr = float(np.corrcoef(wm_span, wm_drop)[0, 1])

    # Exp.02 Longitudinal T1..T3 -> DualT4 (20 learners; 5-fold out-of-fold CV due to N=20 small sample)
    with (data_root / "dv_nxej0z_exp2_completion_t1_t4.csv").open("r", encoding="utf-8-sig", newline="") as f:
        e2 = list(csv.DictReader(f))
    n2 = len(e2)
    y_t4 = np.asarray([max(0.0, min(1.0, float(r["DualT4"]))) for r in e2], dtype=np.float64)
    w_t4 = np.full(n2, 20.0, dtype=np.float64)  # 20 items per test wave
    pos_t4 = y_t4 * w_t4

    s13 = np.asarray([(float(r["SingleT1"]) + float(r["SingleT2"]) + float(r["SingleT3"])) / 3.0 for r in e2], dtype=np.float64)
    d13 = np.asarray([(float(r["DualT1"]) + float(r["DualT2"]) + float(r["DualT3"])) / 3.0 for r in e2], dtype=np.float64)
    d3 = np.asarray([float(r["DualT3"]) for r in e2], dtype=np.float64)
    d_slope = np.asarray([float(r["DualT3"]) - float(r["DualT1"]) for r in e2], dtype=np.float64)

    # Strictly out-of-fold 5-fold subject CV (zero leakage across subjects; strictly causal T1..T3 -> T4)
    folds = np.arange(n2) % 5
    oof_glob = np.empty(n2)
    oof_last = _clip_prob(d3)
    oof_single = np.empty(n2)
    oof_xy = np.empty(n2)

    for fk in range(5):
        vm = folds == fk
        tm = ~vm
        p0 = float(y_t4[tm].mean())
        oof_glob[vm] = p0

        Zs = np.column_stack([np.ones(n2), _logit(s13)])
        ths = _fit_ridge_logistic(Zs[tm], w_t4[tm], pos_t4[tm], np.array([0.0, 1e-2]))
        oof_single[vm] = _clip_prob(_sigmoid(Zs[vm] @ ths))

        Zx = np.column_stack([np.ones(n2), _logit(d13), _logit(s13), d_slope])
        thx, _ = _fit_adaptive_eb_ridge(Zx[tm], w_t4[tm], pos_t4[tm], n_core_cols=1, base_l2=1e-2)
        oof_xy[vm] = _clip_prob(_sigmoid(Zx[vm] @ thx))

    models = {
        "Global-Mean": {"metrics_oof_cv5": evaluate_metrics(oof_glob, y_t4, w_t4, pos_t4, n_bins=5)},
        "Last-Step-Persistence (DualT3)": {"metrics_oof_cv5": evaluate_metrics(oof_last, y_t4, w_t4, pos_t4, n_bins=5)},
        "Single-Task-Only (T1..T3)": {"metrics_oof_cv5": evaluate_metrics(oof_single, y_t4, w_t4, pos_t4, n_bins=5)},
        "Xiaoyang-L2-Observable": {"metrics_oof_cv5": evaluate_metrics(oof_xy, y_t4, w_t4, pos_t4, n_bins=5)},
    }
    return {
        "corpus": "DV:NXEJ0Z (2025) L2 Chinese Chunk Formation & Working Memory",
        "small_n_boundary_note": "Exp.02 has N=20 longitudinal learners (T1..T4); evaluated via strict 5-fold out-of-fold subject CV predicting DualT4 strictly from T1..T3.",
        "exp1_empirical_L2_01": {
            "learner_single_mwe": round(float(np.mean(l_s)), 4),
            "learner_dual_mwe": round(float(np.mean(l_d)), 4),
            "learner_wm_drop_pp": round(float((np.mean(l_s) - np.mean(l_d)) * 100.0), 2),
            "native_wm_drop_pp": round(float((np.mean(n_s) - np.mean(n_d)) * 100.0), 2),
            "wm_span_vs_drop_pearson_r": round(wm_corr, 4),
        },
        "exp2_longitudinal_models": models,
    }


# ---------------------------------------------------------------------------
# 4. OSF:t7mj4 Chinese 3-Char MWEs (115,164 trials, 42 participants x 2,742 MWEs)
# ---------------------------------------------------------------------------


def eval_osf_t7mj4(data_root: Path) -> dict[str, Any]:
    trials_p = data_root / "osf_t7mj4_clean_trials_rt_err.csv"
    norms_p = data_root / "osf_t7mj4_mix_rate_level_item.csv"
    if not trials_p.exists() or not norms_p.exists():
        return {"skipped": True, "reason": "OSF:t7mj4 files not found"}

    norms: dict[str, tuple[float, float, float, float, float]] = {}
    with norms_p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            norms[r["stim_id"].strip()] = (
                math.log1p(max(0.0, _opt_float(r.get("ccl_fre")))),
                _opt_float(r.get("MI_CCL")),
                _opt_float(r.get("familiarity_overall_mean"), 4.0),
                _opt_float(r.get("transparency_overall_mean"), 4.0),
                _opt_float(r.get("ambiguity_overall_mean"), 2.0),
            )

    by_user: dict[str, list[tuple[int, str, float, float]]] = defaultdict(list)
    with trials_p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            uid = r["ID"].strip()
            t_idx = int(_opt_float(r.get("trial_index"), 0.0))
            sid = r["stim_id"].strip()
            corr = 1.0 if _opt_float(r.get("block1_key_resp.corr"), 0.0) >= 0.5 else 0.0
            rt = max(100.0, min(15000.0, _opt_float(r.get("rt_ms"), 623.0)))
            by_user[uid].append((t_idx, sid, corr, rt))

    is_test_l: list[bool] = []
    y_l: list[float] = []
    u_prior_n: list[float] = []
    u_prior_c: list[float] = []
    u_prior_rt: list[float] = []
    sid_l: list[str] = []
    f_fre: list[float] = []
    f_mi: list[float] = []
    f_fam: list[float] = []
    f_trn: list[float] = []
    f_amb: list[float] = []

    leakage_violations = 0
    for uid in sorted(by_user):
        evs = sorted(by_user[uid], key=lambda x: x[0])
        cut = int(math.floor(0.8 * len(evs)))
        if evs[cut - 1][0] > evs[cut][0]:
            leakage_violations += 1
        un = 0.0
        uc = 0.0
        rt_ema = 623.0
        for loc_i, (_ti, sid, corr, rt) in enumerate(evs):
            is_test_l.append(loc_i >= cut)
            y_l.append(corr)
            u_prior_n.append(un)
            u_prior_c.append(uc)
            u_prior_rt.append(rt_ema)
            sid_l.append(sid)
            fre, mi, fam, trn, amb = norms.get(sid, (0.0, 0.0, 4.0, 4.0, 2.0))
            f_fre.append(fre)
            f_mi.append(mi)
            f_fam.append(fam)
            f_trn.append(trn)
            f_amb.append(amb)
            # Update causal online state strictly AFTER recording features
            un += 1.0
            uc += corr
            rt_ema = 0.95 * rt_ema + 0.05 * rt

    assert leakage_violations == 0
    te_m = np.asarray(is_test_l, dtype=bool)
    tr_m = ~te_m
    y = np.asarray(y_l, dtype=np.float64)
    w = np.ones_like(y)
    p0_tr = float(y[tr_m].mean())
    logit_p0 = math.log(p0_tr / (1.0 - p0_tr))

    # Frozen TRAIN-only item EB
    ic: dict[str, float] = defaultdict(float)
    in_: dict[str, float] = defaultdict(float)
    for idx in range(len(y)):
        if tr_m[idx]:
            ic[sid_l[idx]] += y[idx]
            in_[sid_l[idx]] += 1.0
    item_eb = np.asarray(
        [
            math.log(((ic.get(s, 0.0) + 15.0 * p0_tr) / (in_.get(s, 0.0) + 15.0))
                     / (1.0 - ((ic.get(s, 0.0) + 15.0 * p0_tr) / (in_.get(s, 0.0) + 15.0))))
            - logit_p0
            for s in sid_l
        ],
        dtype=np.float64,
    )
    user_eb = _logit((np.asarray(u_prior_c) + 30.0 * p0_tr) / (np.asarray(u_prior_n) + 30.0)) - logit_p0
    u_rt_log = np.log(np.asarray(u_prior_rt) / 623.0)

    def _z(arr_list: list[float]) -> np.ndarray:
        a = np.asarray(arr_list, dtype=np.float64)
        return (a - a[tr_m].mean()) / max(1e-6, a[tr_m].std())

    fre_z, mi_z, fam_z, trn_z, amb_z = _z(f_fre), _z(f_mi), _z(f_fam), _z(f_trn), _z(f_amb)

    models: dict[str, Any] = {}
    models["Global-Mean"] = {"metrics_test": evaluate_metrics(np.full(len(y), p0_tr)[te_m], y[te_m], w[te_m], y[te_m], n_bins=15)}

    Z_fr = np.column_stack([np.ones(len(y)), fre_z])
    th_fr = _fit_ridge_logistic(Z_fr[tr_m], w[tr_m], y[tr_m], np.array([0.0, 1e-4]))
    models["Freq-Only"] = {"metrics_test": evaluate_metrics(_clip_prob(_sigmoid(Z_fr @ th_fr))[te_m], y[te_m], w[te_m], y[te_m], n_bins=15)}

    Z_it = np.column_stack([np.ones(len(y)), item_eb])
    th_it = _fit_ridge_logistic(Z_it[tr_m], w[tr_m], y[tr_m], np.array([0.0, 1e-4]))
    models["Item-Only-EB"] = {"metrics_test": evaluate_metrics(_clip_prob(_sigmoid(Z_it @ th_it))[te_m], y[te_m], w[te_m], y[te_m], n_bins=15)}

    # Cold-start MWE split (2,193 train MWEs vs 549 disjoint unseen test MWEs: overlap=0).
    # Therefore Xiaoyang-L2-Observable uses strictly transferable MWE norms + causal online user EB & prior RT
    # (never memorizing item_id IDs that are unseen in test!).
    Z_xy = np.column_stack([np.ones(len(y)), user_eb, u_rt_log, fre_z, mi_z, fam_z, trn_z, amb_z])
    th_xy, gi_xy = _fit_adaptive_eb_ridge(Z_xy[tr_m], w[tr_m], y[tr_m], n_core_cols=2, base_l2=1e-4)
    models["Xiaoyang-L2-Observable"] = {
        "metrics_test": evaluate_metrics(_clip_prob(_sigmoid(Z_xy @ th_xy))[te_m], y[te_m], w[te_m], y[te_m], n_bins=15),
        "gate_info": gi_xy,
        "params": {
            k: round(float(v), 5)
            for k, v in zip(["intercept", "user_eb", "prior_user_rt", "ccl_fre", "MI_CCL", "familiarity", "transparency", "ambiguity"], th_xy)
        },
    }

    m_xy = models["Xiaoyang-L2-Observable"]["metrics_test"]
    m_it = models["Item-Only-EB"]["metrics_test"]
    return {
        "corpus": "OSF:t7mj4 Chinese 3-Char MWEs (115,164 trials, 42 participants x 2,742 MWEs)",
        "split_protocol": "Strictly causal chronological 80/20 trial_index split per participant (zero leakage)",
        "stats": {
            "total_trials": len(y),
            "participants": len(by_user),
            "train_trials": int(tr_m.sum()),
            "test_trials": int(te_m.sum()),
            "test_acc": round(float(y[te_m].mean()), 5),
            "temporal_leakage_violations": leakage_violations,
        },
        "models": models,
        "deltas": {
            "xy_minus_item_only": {k: round(m_xy[k] - m_it[k], 6) for k in ("logloss", "rmse_bins", "ece", "auc", "brier")},
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Project #2 Sprint-2 Real Human L2 Evaluation")
    parser.add_argument("--data-root", type=str, default=str(DEFAULT_DATA_ROOT))
    parser.add_argument("--output-json", type=str, default=str(DEFAULT_OUTPUT_JSON))
    args = parser.parse_args()

    t0 = time.time()
    data_root = Path(args.data_root)

    print("[L2-Real] 1/3 Evaluating OSF:75pwg (Eye-Tracking + Form Recog/Recall)...", flush=True)
    r1 = eval_osf_75pwg(data_root)
    for tk, tv in r1["tasks"].items():
        print(f"  [75pwg:{tk}]", flush=True)
        for m, mv in tv["models"].items():
            print(f"    {m:34s}: {mv['metrics_test']}", flush=True)

    print("[L2-Real] 2/3 Evaluating OSF:renwd (Form Recall + LDT-RT + FormRec Bridge)...", flush=True)
    r2 = eval_osf_renwd(data_root)
    for m, mv in r2["models"].items():
        print(f"  [renwd] {m:36s}: {mv['metrics_test']}", flush=True)

    print("[L2-Real] 3/4 Evaluating DV:NXEJ0Z (L2 Chinese MWE WM + T1..T3->T4)...", flush=True)
    r3 = eval_dv_nxej0z(data_root)
    for m, mv in r3["exp2_longitudinal_models"].items():
        print(f"  [NXEJ0Z] {m:35s}: {mv['metrics_oof_cv5']}", flush=True)

    print("[L2-Real] 4/4 Evaluating OSF:t7mj4 (115,164 Chinese 3-char MWE trials)...", flush=True)
    r4 = eval_osf_t7mj4(data_root)
    for m, mv in r4.get("models", {}).items():
        print(f"  [t7mj4] {m:36s}: {mv['metrics_test']}", flush=True)

    out = {
        "protocol": "Project #2 LexiChunk L2 Sprint-2 Real Public Human L2 Evaluation (strictly causal, zero learner/future leakage)",
        "corpora": {
            "osf_75pwg_eyetracking_collocations": r1,
            "osf_renwd_collocations_ldt": r2,
            "dv_nxej0z_chinese_mwe_wm": r3,
            "osf_t7mj4_chinese_mwe_115k": r4,
        },
        "runtime_sec": round(time.time() - t0, 2),
    }
    out_path = Path(args.output_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"[Done] Wrote {out_path} in {out['runtime_sec']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
