"""Project #2 (LexiChunk L2) Real Public Human L2 Evaluation (External-Audit Hardened).

Implements strict zero-leakage evaluation, equal-feature concurrent baselines,
TRUE item-disjoint & within-item companion splits on OSF:t7mj4, and user-clustered
bootstrap 95% CIs (B=500, fixed seed=2026) with 4-decimal reporting across 4
independent real public human L2 datasets in `/tmp/xiaoyang_l2_datasets/parsed/`:

1. OSF:75pwg L2 Collocations + Eye-Tracking (64 learners x 12 collocations):
   - Stratified 80/20 learner holdout (zero learner leakage).
   - Evaluates Form Recognition (R_rec) and Form Recall (R_prod).
   - Equal-feature baselines: Global-Mean, Freq-Only, Item-Only-EB, EyeTRT-Only,
     Item-EB+EyeTRT, Xiaoyang-L2-Observable-Base, Xiaoyang-L2-Observable+EyeTRT.

2. OSF:renwd L2 Collocations Form Recall + LDT (36 learners x 15 collocations):
   - Stratified 80/20 learner holdout (zero learner leakage).
   - Equal-feature baselines: Global-Mean, Item-Only-EB, Condition-Only,
     FormRec-Only, Item-EB+FormRec, Xiaoyang-L2-Observable-PreTest,
     Xiaoyang-L2-Observable+FormRecBridge.

3. DV:NXEJ0Z (2025, CC0) L2 Chinese Chunk Formation & Working Memory:
   - Exp.01 WM overload (32 Learners vs 32 Natives) + WorkingMemory span.
   - Exp.02 Longitudinal T1..T3 -> DualT4 (N=20, 5-fold OOF subject CV,
     user-clustered bootstrap 95% CI).

4. OSF:t7mj4 Chinese 3-Char MWEs (115,164 trials, 42 participants x 2,742 MWEs):
   - Split A (TRUE item-disjoint 80/20 by stim_id; asserted zero overlap):
     uses ONLY independent external psycholinguistic norms (ccl_fre, MI_CCL,
     familiarity, transparency, ambiguity — ZERO trial-outcome aggregates!)
     standardized strictly on train items + causal online participant EB & prior RT.
   - Split B (Companion within-item / participant-disjoint 80/20 split, where
     all 2,742 items overlap between train and test): verifies non-trivial
     Item-Only-EB (AUC >> 0.50) and head-to-head comparison with Xiaoyang-L2-Observable.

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


def _core_metrics_raw(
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
        "logloss": ll,
        "rmse_bins": rmse_bins,
        "ece": ece,
        "auc": auc,
        "brier": brier,
        "mae": mae,
    }


def evaluate_clustered_metrics(
    p_hat: np.ndarray,
    y_rate: np.ndarray,
    total_w: np.ndarray,
    pos_w: np.ndarray,
    cluster_ids: np.ndarray,
    n_bins: int = 10,
    n_boot: int = 500,
    seed: int = 2026,
) -> dict[str, Any]:
    """Compute exact point estimates + user-clustered bootstrap 95% CIs (B=500, 4 decimals)."""
    point = _core_metrics_raw(p_hat, y_rate, total_w, pos_w, n_bins=n_bins)

    # Group indices by user/participant cluster for valid clustered bootstrap
    uniq_clusters = np.unique(cluster_ids)
    n_c = len(uniq_clusters)
    cluster_slices = [np.where(cluster_ids == cid)[0] for cid in uniq_clusters]

    rng = np.random.default_rng(seed)
    boot_vals: dict[str, list[float]] = {k: [] for k in ("logloss", "rmse_bins", "ece", "auc", "brier")}

    for _ in range(n_boot):
        sampled_c = rng.integers(0, n_c, size=n_c)
        idx = np.concatenate([cluster_slices[c] for c in sampled_c])
        bm = _core_metrics_raw(p_hat[idx], y_rate[idx], total_w[idx], pos_w[idx], n_bins=n_bins)
        for k in boot_vals:
            boot_vals[k].append(bm[k])

    out: dict[str, Any] = {k: round(v, 4) for k, v in point.items()}
    out["ci95_user_clustered"] = {
        k: [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]
        for k, vals in boot_vals.items()
    }
    out["n_clusters"] = int(n_c)
    return out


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
        "best_inner_cv_logloss": round(best_ll, 4),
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
# 1. OSF:75pwg L2 Collocations + Eye-Tracking (+ EyeTRT-Only & Item-EB+EyeTRT)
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
            test_pids.update(pids[int(math.floor(0.8 * len(pids))) :])

        pids_arr = np.asarray([r["Participant"].strip() for r in rows], dtype=object)
        te_m = np.asarray([pid in test_pids for pid in pids_arr], dtype=bool)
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

        def _eval(p_all: np.ndarray) -> dict[str, Any]:
            return evaluate_clustered_metrics(p_all[te_m], y[te_m], w[te_m], y[te_m], pids_arr[te_m], n_bins=10, n_boot=500, seed=2026)

        models: dict[str, Any] = {}
        models["Global-Mean"] = {"metrics_test": _eval(np.full(len(y), p0_tr))}

        Z_fr = np.column_stack([np.ones(len(y)), freq_z])
        models["Freq-Only"] = {"metrics_test": _eval(_clip_prob(_sigmoid(Z_fr @ _fit_ridge_logistic(Z_fr[tr_m], w[tr_m], y[tr_m], np.array([0.0, 5e-3])))))}

        Z_it = np.column_stack([np.ones(len(y)), item_eb])
        models["Item-Only-EB"] = {"metrics_test": _eval(_clip_prob(_sigmoid(Z_it @ _fit_ridge_logistic(Z_it[tr_m], w[tr_m], y[tr_m], np.array([0.0, 5e-3])))))}

        # Equal-feature concurrent baselines requested by external audit
        Z_trt_only = np.column_stack([np.ones(len(y)), trt_z])
        models["EyeTRT-Only"] = {"metrics_test": _eval(_clip_prob(_sigmoid(Z_trt_only @ _fit_ridge_logistic(Z_trt_only[tr_m], w[tr_m], y[tr_m], np.array([0.0, 5e-3])))))}

        Z_it_trt = np.column_stack([np.ones(len(y)), item_eb, trt_z])
        models["Item-EB+EyeTRT"] = {"metrics_test": _eval(_clip_prob(_sigmoid(Z_it_trt @ _fit_ridge_logistic(Z_it_trt[tr_m], w[tr_m], y[tr_m], np.array([0.0, 5e-3, 5e-3])))))}

        Z_base = np.column_stack([np.ones(len(y)), item_eb, vst_z, prior_k, freq_z, is_enh])
        th_b, gi_b = _fit_adaptive_eb_ridge(Z_base[tr_m], w[tr_m], y[tr_m], n_core_cols=2)
        models["Xiaoyang-L2-Observable-Base"] = {"metrics_test": _eval(_clip_prob(_sigmoid(Z_base @ th_b))), "gate_info": gi_b}

        Z_full = np.column_stack([Z_base, trt_z])
        th_t, gi_t = _fit_adaptive_eb_ridge(Z_full[tr_m], w[tr_m], y[tr_m], n_core_cols=2)
        models["Xiaoyang-L2-Observable+EyeTRT"] = {
            "metrics_test": _eval(_clip_prob(_sigmoid(Z_full @ th_t))),
            "gate_info": gi_t,
            "trt_weight": round(float(th_t[-1]), 4),
        }

        m_xy = models["Xiaoyang-L2-Observable+EyeTRT"]["metrics_test"]
        m_it_trt = models["Item-EB+EyeTRT"]["metrics_test"]
        out_tasks[task_key] = {
            "stats": {
                "total_rows": len(rows),
                "train_learners": int(len(seen_p) - len(test_pids)),
                "test_learners": int(len(test_pids)),
                "test_rows": int(te_m.sum()),
                "test_acc": round(float(y[te_m].mean()), 4),
            },
            "models": models,
            "deltas": {
                "xy_trt_minus_item_eb_plus_eyetrt": {
                    k: round(m_xy[k] - m_it_trt[k], 4) for k in ("logloss", "rmse_bins", "ece", "auc", "brier")
                },
            },
        }
    return {
        "corpus": "OSF:75pwg L2 Collocations + Eye-Tracking (64 learners x 12 collocations)",
        "split_protocol": "Strict 80/20 learner holdout stratified by TE; user-clustered bootstrap 95% CI (B=500)",
        "tasks": out_tasks,
    }


# ---------------------------------------------------------------------------
# 2. OSF:renwd L2 Collocations (+ FormRec-Only & Item-EB+FormRec)
# ---------------------------------------------------------------------------


def eval_osf_renwd(data_root: Path) -> dict[str, Any]:
    with (data_root / "osf_renwd_formrecall.csv").open("r", encoding="utf-8-sig", newline="") as f:
        prd_rows = list(csv.DictReader(f))
    with (data_root / "osf_renwd_formrecognition.csv").open("r", encoding="utf-8-sig", newline="") as f:
        rec_map = {(r["Participant Public ID"].strip(), r["ItemNumber"].strip()): _opt_float(r["Correct"]) for r in csv.DictReader(f)}
    with (data_root / "osf_renwd_meaningrecall.csv").open("r", encoding="utf-8-sig", newline="") as f:
        mng_map = {
            (r["Participant Public ID"].strip(), r["ItemNumber"].strip()): (
                _opt_float(r["Prior Knowledge"]),
                _opt_float(r["VST"]),
            )
            for r in csv.DictReader(f)
        }
    ldt_rts: dict[str, list[float]] = defaultdict(list)
    with (data_root / "osf_renwd_ldt_alltrials.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            pid_num = r["Participant Public ID"].strip()
            pid_key = pid_num if pid_num.startswith("p") else f"p{pid_num}"
            rt = _opt_float(r["Reaction Time"], -1.0)
            if 150.0 <= rt <= 5000.0:
                ldt_rts[pid_key].append(rt)
    ldt_med = {k: float(np.median(v)) for k, v in ldt_rts.items() if v}
    global_ldt = float(np.median(list(ldt_med.values()))) if ldt_med else 806.0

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
        test_pids.update(pids[int(math.floor(0.8 * len(pids))) :])

    pids_arr = np.asarray([r["Participant Public ID"].strip() for r in prd_rows], dtype=object)
    te_m = np.asarray([pid in test_pids for pid in pids_arr], dtype=bool)
    tr_m = ~te_m
    y = np.asarray([1.0 if _opt_float(r["Correct"]) >= 0.5 else 0.0 for r in prd_rows], dtype=np.float64)
    w = np.ones_like(y)
    p0_tr = float(y[tr_m].mean())
    logit_p0 = math.log(p0_tr / (1.0 - p0_tr))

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

    def _eval(p_all: np.ndarray) -> dict[str, Any]:
        return evaluate_clustered_metrics(p_all[te_m], y[te_m], w[te_m], y[te_m], pids_arr[te_m], n_bins=8, n_boot=500, seed=2026)

    models: dict[str, Any] = {}
    models["Global-Mean"] = {"metrics_test": _eval(np.full(len(y), p0_tr))}

    Z_it = np.column_stack([np.ones(len(y)), item_eb])
    models["Item-Only-EB"] = {"metrics_test": _eval(_clip_prob(_sigmoid(Z_it @ _fit_ridge_logistic(Z_it[tr_m], w[tr_m], y[tr_m], np.array([0.0, 5e-3])))))}

    Z_c = np.column_stack([np.ones(len(y)), is_read_only])
    models["Condition-Only"] = {"metrics_test": _eval(_clip_prob(_sigmoid(Z_c @ _fit_ridge_logistic(Z_c[tr_m], w[tr_m], y[tr_m], np.array([0.0, 5e-3])))))}

    # Equal-feature concurrent baselines requested by external audit
    Z_fr_only = np.column_stack([np.ones(len(y)), form_rec])
    models["FormRec-Only"] = {"metrics_test": _eval(_clip_prob(_sigmoid(Z_fr_only @ _fit_ridge_logistic(Z_fr_only[tr_m], w[tr_m], y[tr_m], np.array([0.0, 5e-3])))))}

    Z_it_fr = np.column_stack([np.ones(len(y)), item_eb, form_rec])
    models["Item-EB+FormRec"] = {"metrics_test": _eval(_clip_prob(_sigmoid(Z_it_fr @ _fit_ridge_logistic(Z_it_fr[tr_m], w[tr_m], y[tr_m], np.array([0.0, 5e-3, 5e-3])))))}

    Z_pre = np.column_stack([np.ones(len(y)), item_eb, vst_z, prior_k, is_read_only, ldt_log])
    th_pre, gi_pre = _fit_adaptive_eb_ridge(Z_pre[tr_m], w[tr_m], y[tr_m], n_core_cols=2)
    models["Xiaoyang-L2-Observable-PreTest"] = {"metrics_test": _eval(_clip_prob(_sigmoid(Z_pre @ th_pre))), "gate_info": gi_pre}

    Z_br = np.column_stack([Z_pre, form_rec])
    th_br, gi_br = _fit_adaptive_eb_ridge(Z_br[tr_m], w[tr_m], y[tr_m], n_core_cols=2)
    models["Xiaoyang-L2-Observable+FormRecBridge"] = {"metrics_test": _eval(_clip_prob(_sigmoid(Z_br @ th_br))), "gate_info": gi_br}

    m_br = models["Xiaoyang-L2-Observable+FormRecBridge"]["metrics_test"]
    m_it_fr = models["Item-EB+FormRec"]["metrics_test"]
    return {
        "corpus": "OSF:renwd L2 Collocations Form Recall (36 learners x 15 collocations = 540 trials)",
        "split_protocol": "Strict 80/20 learner holdout stratified by Condition; user-clustered bootstrap 95% CI (B=500)",
        "stats": {
            "total_rows": len(prd_rows),
            "train_learners": int(len(seen_p) - len(test_pids)),
            "test_learners": int(len(test_pids)),
            "test_rows": int(te_m.sum()),
            "test_form_recall_acc": round(float(y[te_m].mean()), 4),
            "empirical_L2_04_gap_pp": round(float((form_rec.mean() - y.mean()) * 100.0), 2),
        },
        "models": models,
        "deltas": {
            "xy_bridge_minus_item_eb_plus_formrec": {
                k: round(m_br[k] - m_it_fr[k], 4) for k in ("logloss", "rmse_bins", "ece", "auc", "brier")
            },
        },
    }


# ---------------------------------------------------------------------------
# 3. DV:NXEJ0Z (2025, CC0) L2 Chinese Chunk Formation & Working Memory
# ---------------------------------------------------------------------------


def eval_dv_nxej0z(data_root: Path) -> dict[str, Any]:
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

    with (data_root / "dv_nxej0z_exp2_completion_t1_t4.csv").open("r", encoding="utf-8-sig", newline="") as f:
        e2 = list(csv.DictReader(f))
    n2 = len(e2)
    subj_ids = np.asarray([r["Subj"].strip() for r in e2], dtype=object)
    y_t4 = np.asarray([max(0.0, min(1.0, float(r["DualT4"]))) for r in e2], dtype=np.float64)
    w_t4 = np.full(n2, 20.0, dtype=np.float64)
    pos_t4 = y_t4 * w_t4

    s13 = np.asarray([(float(r["SingleT1"]) + float(r["SingleT2"]) + float(r["SingleT3"])) / 3.0 for r in e2], dtype=np.float64)
    d13 = np.asarray([(float(r["DualT1"]) + float(r["DualT2"]) + float(r["DualT3"])) / 3.0 for r in e2], dtype=np.float64)
    d3 = np.asarray([float(r["DualT3"]) for r in e2], dtype=np.float64)
    d_slope = np.asarray([float(r["DualT3"]) - float(r["DualT1"]) for r in e2], dtype=np.float64)

    folds = np.arange(n2) % 5
    oof_glob = np.empty(n2)
    oof_last = _clip_prob(d3)
    oof_single = np.empty(n2)
    oof_xy = np.empty(n2)

    for fk in range(5):
        vm = folds == fk
        tm = ~vm
        oof_glob[vm] = float(y_t4[tm].mean())
        Zs = np.column_stack([np.ones(n2), _logit(s13)])
        ths = _fit_ridge_logistic(Zs[tm], w_t4[tm], pos_t4[tm], np.array([0.0, 1e-2]))
        oof_single[vm] = _clip_prob(_sigmoid(Zs[vm] @ ths))
        Zx = np.column_stack([np.ones(n2), _logit(d13), _logit(s13), d_slope])
        thx, _ = _fit_adaptive_eb_ridge(Zx[tm], w_t4[tm], pos_t4[tm], n_core_cols=1, base_l2=1e-2)
        oof_xy[vm] = _clip_prob(_sigmoid(Zx[vm] @ thx))

    def _ev(p_oof: np.ndarray) -> dict[str, Any]:
        return evaluate_clustered_metrics(p_oof, y_t4, w_t4, pos_t4, subj_ids, n_bins=5, n_boot=500, seed=2026)

    models = {
        "Global-Mean": {"metrics_oof_cv5": _ev(oof_glob)},
        "Last-Step-Persistence (DualT3)": {"metrics_oof_cv5": _ev(oof_last)},
        "Single-Task-Only (T1..T3)": {"metrics_oof_cv5": _ev(oof_single)},
        "Xiaoyang-L2-Observable": {"metrics_oof_cv5": _ev(oof_xy)},
    }
    return {
        "corpus": "DV:NXEJ0Z (2025) L2 Chinese Chunk Formation & Working Memory",
        "small_n_boundary_note": "Exp.02 has N=20 longitudinal learners (T1..T4); strict 5-fold OOF subject CV with user-clustered bootstrap 95% CI (B=500).",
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
# 4. OSF:t7mj4 Chinese 3-Char MWEs (TRUE Item-Disjoint + Within-Item Companion)
# ---------------------------------------------------------------------------


def eval_osf_t7mj4(data_root: Path) -> dict[str, Any]:
    trials_p = data_root / "osf_t7mj4_clean_trials_rt_err.csv"
    norms_p = data_root / "osf_t7mj4_mix_rate_level_item.csv"
    if not trials_p.exists() or not norms_p.exists():
        return {"skipped": True, "reason": "OSF:t7mj4 files not found"}

    # External independent psycholinguistic norms ONLY (NEVER trial acc_count or Mean_RT_ms!)
    ext_norms: dict[str, tuple[float, float, float, float, float]] = {}
    with norms_p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ext_norms[r["stim_id"].strip()] = (
                math.log1p(max(0.0, _opt_float(r.get("ccl_fre")))),
                _opt_float(r.get("MI_CCL")),
                _opt_float(r.get("familiarity_overall_mean"), 4.0),
                _opt_float(r.get("transparency_overall_mean"), 4.0),
                _opt_float(r.get("ambiguity_overall_mean"), 2.0),
            )

    by_user: dict[str, list[tuple[int, str, float, float]]] = defaultdict(list)
    all_stims_set: set[str] = set()
    with trials_p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            uid = r["ID"].strip()
            t_idx = int(_opt_float(r.get("trial_index"), 0.0))
            sid = r["stim_id"].strip()
            corr = 1.0 if _opt_float(r.get("block1_key_resp.corr"), 0.0) >= 0.5 else 0.0
            rt = max(100.0, min(15000.0, _opt_float(r.get("rt_ms"), 623.0)))
            by_user[uid].append((t_idx, sid, corr, rt))
            all_stims_set.add(sid)

    # Flatten trials chronologically per participant & compute STRICTLY CAUSAL online user stats
    uid_l: list[str] = []
    sid_l: list[str] = []
    y_l: list[float] = []
    u_prior_n: list[float] = []
    u_prior_c: list[float] = []
    u_prior_rt: list[float] = []
    f_fre, f_mi, f_fam, f_trn, f_amb = [], [], [], [], []

    for uid in sorted(by_user):
        evs = sorted(by_user[uid], key=lambda x: x[0])
        un, uc, rt_ema = 0.0, 0.0, 623.0
        for _ti, sid, corr, rt in evs:
            uid_l.append(uid)
            sid_l.append(sid)
            y_l.append(corr)
            u_prior_n.append(un)
            u_prior_c.append(uc)
            u_prior_rt.append(rt_ema)
            fre, mi, fam, trn, amb = ext_norms.get(sid, (0.0, 0.0, 4.0, 4.0, 2.0))
            f_fre.append(fre)
            f_mi.append(mi)
            f_fam.append(fam)
            f_trn.append(trn)
            f_amb.append(amb)
            # Predict-then-update: strictly AFTER recording features
            un += 1.0
            uc += corr
            rt_ema = 0.95 * rt_ema + 0.05 * rt

    n_all = len(y_l)
    uid_arr = np.asarray(uid_l, dtype=object)
    sid_arr = np.asarray(sid_l, dtype=object)
    y_arr = np.asarray(y_l, dtype=np.float64)
    w_arr = np.ones(n_all, dtype=np.float64)
    un_arr = np.asarray(u_prior_n, dtype=np.float64)
    uc_arr = np.asarray(u_prior_c, dtype=np.float64)
    urt_arr = np.log(np.asarray(u_prior_rt, dtype=np.float64) / 623.0)
    raw_feats = {
        "fre": np.asarray(f_fre, dtype=np.float64),
        "mi": np.asarray(f_mi, dtype=np.float64),
        "fam": np.asarray(f_fam, dtype=np.float64),
        "trn": np.asarray(f_trn, dtype=np.float64),
        "amb": np.asarray(f_amb, dtype=np.float64),
    }

    def _run_t7mj4_split(
        tr_m: np.ndarray,
        te_m: np.ndarray,
        split_label: str,
        include_item_eb_in_xy: bool,
    ) -> dict[str, Any]:
        p0_tr = float(y_arr[tr_m].mean())
        logit_p0 = math.log(p0_tr / (1.0 - p0_tr))

        # Recompute trial-based Item-EB STRICTLY on tr_m
        ic: dict[str, float] = defaultdict(float)
        in_: dict[str, float] = defaultdict(float)
        for idx in np.where(tr_m)[0]:
            s = sid_l[idx]
            ic[s] += y_arr[idx]
            in_[s] += 1.0
        item_eb = np.asarray(
            [
                math.log(((ic.get(s, 0.0) + 15.0 * p0_tr) / (in_.get(s, 0.0) + 15.0))
                         / (1.0 - ((ic.get(s, 0.0) + 15.0 * p0_tr) / (in_.get(s, 0.0) + 15.0))))
                - logit_p0
                for s in sid_l
            ],
            dtype=np.float64,
        )
        user_eb = _logit((uc_arr + 30.0 * p0_tr) / (un_arr + 30.0)) - logit_p0

        # Standardize external norms STRICTLY using tr_m mean/std
        z_f = {k: (v - v[tr_m].mean()) / max(1e-6, v[tr_m].std()) for k, v in raw_feats.items()}

        def _ev(p_all: np.ndarray) -> dict[str, Any]:
            return evaluate_clustered_metrics(p_all[te_m], y_arr[te_m], w_arr[te_m], y_arr[te_m], uid_arr[te_m], n_bins=15, n_boot=500, seed=2026)

        models: dict[str, Any] = {}
        models["Global-Mean"] = {"metrics_test": _ev(np.full(n_all, p0_tr))}

        Z_fr = np.column_stack([np.ones(n_all), z_f["fre"]])
        models["Freq-Only"] = {"metrics_test": _ev(_clip_prob(_sigmoid(Z_fr @ _fit_ridge_logistic(Z_fr[tr_m], w_arr[tr_m], y_arr[tr_m], np.array([0.0, 1e-4])))))}

        Z_it = np.column_stack([np.ones(n_all), item_eb])
        models["Item-Only-EB"] = {"metrics_test": _ev(_clip_prob(_sigmoid(Z_it @ _fit_ridge_logistic(Z_it[tr_m], w_arr[tr_m], y_arr[tr_m], np.array([0.0, 1e-4])))))}

        # External-Norms-Only (no online user EB/RT) for clean ablation
        Z_ext = np.column_stack([np.ones(n_all), z_f["fre"], z_f["mi"], z_f["fam"], z_f["trn"], z_f["amb"]])
        models["External-Norms-Only"] = {"metrics_test": _ev(_clip_prob(_sigmoid(Z_ext @ _fit_ridge_logistic(Z_ext[tr_m], w_arr[tr_m], y_arr[tr_m], np.array([0.0] + [1e-4] * 5)))))}

        if include_item_eb_in_xy:
            Z_xy = np.column_stack([np.ones(n_all), item_eb, user_eb, urt_arr, z_f["fre"], z_f["mi"], z_f["fam"], z_f["trn"], z_f["amb"]])
            th_xy, gi_xy = _fit_adaptive_eb_ridge(Z_xy[tr_m], w_arr[tr_m], y_arr[tr_m], n_core_cols=3, base_l2=1e-4)
        else:
            Z_xy = np.column_stack([np.ones(n_all), user_eb, urt_arr, z_f["fre"], z_f["mi"], z_f["fam"], z_f["trn"], z_f["amb"]])
            th_xy, gi_xy = _fit_adaptive_eb_ridge(Z_xy[tr_m], w_arr[tr_m], y_arr[tr_m], n_core_cols=2, base_l2=1e-4)
        models["Xiaoyang-L2-Observable"] = {
            "metrics_test": _ev(_clip_prob(_sigmoid(Z_xy @ th_xy))),
            "gate_info": gi_xy,
        }

        tr_items = set(sid_arr[tr_m].tolist())
        te_items = set(sid_arr[te_m].tolist())
        return {
            "split_label": split_label,
            "stats": {
                "train_trials": int(tr_m.sum()),
                "test_trials": int(te_m.sum()),
                "train_unique_items": len(tr_items),
                "test_unique_items": len(te_items),
                "item_overlap": len(tr_items & te_items),
                "test_acc": round(float(y_arr[te_m].mean()), 4),
            },
            "models": models,
        }

    # Split A: TRUE Item-Disjoint 80/20 split by stim_id (fixed deterministic shuffle)
    rng_s = np.random.default_rng(2026)
    sorted_stims = sorted(all_stims_set)
    perm_stims = list(rng_s.permutation(sorted_stims))
    cut_s = int(math.floor(0.8 * len(perm_stims)))
    train_stims = set(perm_stims[:cut_s])
    test_stims = set(perm_stims[cut_s:])
    assert len(train_stims & test_stims) == 0, "Item-disjoint split violated!"
    te_item_disjoint = np.asarray([s in test_stims for s in sid_l], dtype=bool)
    tr_item_disjoint = ~te_item_disjoint

    split_a = _run_t7mj4_split(
        tr_item_disjoint,
        te_item_disjoint,
        split_label="TRUE Item-Disjoint 80/20 (asserted 0 item overlap; independent external norms standardized on train only)",
        include_item_eb_in_xy=False,
    )
    assert split_a["stats"]["item_overlap"] == 0

    # Split B: Companion Within-Item / Participant-Disjoint 80/20 split (100% item overlap, 0 participant overlap)
    sorted_users = sorted(by_user.keys())
    cut_u = int(math.floor(0.8 * len(sorted_users)))
    test_users = set(sorted_users[cut_u:])
    te_within_item = np.asarray([u in test_users for u in uid_l], dtype=bool)
    tr_within_item = ~te_within_item

    split_b = _run_t7mj4_split(
        tr_within_item,
        te_within_item,
        split_label="Companion Within-Item / Participant-Disjoint 80/20 (100% item overlap; verifies non-trivial Item-Only-EB AUC >> 0.50)",
        include_item_eb_in_xy=True,
    )
    assert split_b["models"]["Item-Only-EB"]["metrics_test"]["auc"] > 0.65

    return {
        "corpus": "OSF:t7mj4 Chinese 3-Char MWEs (115,164 trials, 42 participants x 2,742 MWEs)",
        "norm_leakage_audit": (
            "External psycholinguistic norms (ccl_fre, MI_CCL, familiarity, transparency, ambiguity) "
            "come from independent corpus/norming ratings (NEVER trial acc_count/Mean_RT_ms) and are "
            "standardized strictly on the train split. Trial-based Item-EB is recomputed strictly on train."
        ),
        "split_A_true_item_disjoint": split_a,
        "split_B_within_item_participant_disjoint": split_b,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Project #2 Hardened Real Human L2 Evaluation")
    parser.add_argument("--data-root", type=str, default=str(DEFAULT_DATA_ROOT))
    parser.add_argument("--output-json", type=str, default=str(DEFAULT_OUTPUT_JSON))
    args = parser.parse_args()

    t0 = time.time()
    data_root = Path(args.data_root)

    print("[L2-Real] 1/4 Evaluating OSF:75pwg (+ EyeTRT-Only & Item-EB+EyeTRT, B=500 clustered CI)...", flush=True)
    r1 = eval_osf_75pwg(data_root)
    for tk, tv in r1["tasks"].items():
        print(f"  [75pwg:{tk}]", flush=True)
        for m, mv in tv["models"].items():
            mt = mv["metrics_test"]
            print(f"    {m:32s}: LL={mt['logloss']:.4f} {mt['ci95_user_clustered']['logloss']} | ECE={mt['ece']:.4f} | AUC={mt['auc']:.4f} {mt['ci95_user_clustered']['auc']}", flush=True)

    print("[L2-Real] 2/4 Evaluating OSF:renwd (+ FormRec-Only & Item-EB+FormRec, B=500 clustered CI)...", flush=True)
    r2 = eval_osf_renwd(data_root)
    for m, mv in r2["models"].items():
        mt = mv["metrics_test"]
        print(f"  [renwd] {m:34s}: LL={mt['logloss']:.4f} {mt['ci95_user_clustered']['logloss']} | ECE={mt['ece']:.4f} | AUC={mt['auc']:.4f} {mt['ci95_user_clustered']['auc']}", flush=True)

    print("[L2-Real] 3/4 Evaluating DV:NXEJ0Z (5-fold OOF + B=500 clustered CI)...", flush=True)
    r3 = eval_dv_nxej0z(data_root)
    for m, mv in r3["exp2_longitudinal_models"].items():
        mt = mv["metrics_oof_cv5"]
        print(f"  [NXEJ0Z] {m:33s}: LL={mt['logloss']:.4f} {mt['ci95_user_clustered']['logloss']} | AUC={mt['auc']:.4f}", flush=True)

    print("[L2-Real] 4/4 Evaluating OSF:t7mj4 (TRUE item-disjoint + within-item companion, B=500 clustered CI)...", flush=True)
    r4 = eval_osf_t7mj4(data_root)
    for sk in ("split_A_true_item_disjoint", "split_B_within_item_participant_disjoint"):
        sv = r4[sk]
        print(f"  [t7mj4:{sk}] overlap={sv['stats']['item_overlap']}", flush=True)
        for m, mv in sv["models"].items():
            mt = mv["metrics_test"]
            print(f"    {m:28s}: LL={mt['logloss']:.4f} {mt['ci95_user_clustered']['logloss']} | ECE={mt['ece']:.4f} | AUC={mt['auc']:.4f} {mt['ci95_user_clustered']['auc']}", flush=True)

    out = {
        "protocol": "Project #2 LexiChunk L2 Real Public Human L2 Evaluation (External-Audit Hardened: Equal-Feature Baselines, TRUE Item-Disjoint & Within-Item t7mj4 Splits, B=500 User-Clustered Bootstrap 95% CIs, 4-Decimal Reporting)",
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
