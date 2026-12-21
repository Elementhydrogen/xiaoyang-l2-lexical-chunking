"""Retrospective within-learner ranking on observed candidate sets.

The historical CLI and output path are retained. Schema 2 replaces the former
logged-bandit interpretation. Each observed row has an outcome, so ranking
requires neither estimated propensities nor imputation of unobserved outcomes.
"""
import argparse
import csv
import json
import os
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[2]
SEED = 2026
B = 2000


def read(root, name):
    with (root / f"osf_{name}.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def predict(x, y, train, test):
    """Standardize on training records only. Fit error risk and log duration."""
    z = (x - x[train].mean(0)) / np.maximum(x[train].std(0), 1e-8)
    design = np.column_stack([np.ones(len(z)), z])
    a, b = design[train], design[test]
    penalty = np.diag([0.] + [0.01] * x.shape[1])

    def loss(theta):
        eta = a @ theta
        cost = np.mean(np.logaddexp(0, eta) - y[train, 0] * eta)
        grad = a.T @ (expit(eta) - y[train, 0]) / len(a)
        return cost + theta @ penalty @ theta / 2, grad + penalty @ theta

    fit = minimize(loss, np.zeros(a.shape[1]), jac=True, method="L-BFGS-B")
    if not fit.success:
        raise RuntimeError(fit.message)
    beta = np.linalg.solve(a.T @ a / len(a) + penalty, a.T @ np.log(y[train, 1]) / len(a))
    return expit(b @ fit.x), np.exp(b @ beta)


def top_weights(scores, fraction):
    """Give tied items equal probability at the top-k cutoff."""
    k = max(1, int(np.ceil(fraction * len(scores))))
    cutoff = np.partition(scores, -k)[-k]
    above, tied = scores > cutoff, scores == cutoff
    return (above + tied * ((k - above.sum()) / tied.sum())) / k


def summarize(values, draws):
    return dict(mean=float(values.mean()),
                ci95=np.quantile(values[draws].mean(1), [.025, .975]).tolist())


def evaluate_fold(records, split_by_item, baseline, seed):
    users, items, errors, seconds, features = zip(*sorted(records))
    u, i = np.asarray(users), np.asarray(items)
    y = np.column_stack([errors, seconds])
    x = np.asarray(features, float)
    if (len(set(zip(users, items))) != len(users) or not np.isfinite(x).all()
            or not np.isfinite(y).all() or (y[:, 1] <= 0).any()
            or not np.isin(y[:, 0], [0, 1]).all()):
        raise ValueError("Expected unique learner-item records with finite inputs and positive times")
    groups = i if split_by_item else u
    folds = np.array_split(np.random.default_rng(seed).permutation(np.unique(groups)), 5)
    scores = {k: np.full(len(u), np.nan) for k in ("uniform", baseline, "risk", "risk_per_time")}
    scores["uniform"][:] = 0
    fold_id = np.empty(len(u), dtype=int)
    for fold, held in enumerate(folds):
        test = np.isin(groups, held)
        fold_id[test] = fold
        train = ~test
        if split_by_item:
            scores[baseline][test] = -x[test, 3]  # lower transparency
            design = x
        else:
            # The baseline estimates risk from other learners. The richer
            # models use item indicators, never a target-encoded training row.
            for item in np.unique(i):
                mask = train & (i == item)
                scores[baseline][test & (i == item)] = (y[mask, 0].sum() + 6 * y[train, 0].mean()) / (mask.sum() + 6)
            design = np.column_stack([x, i[:, None] == np.unique(i[train])])
        prob, duration = predict(design, y, train, test)
        scores["risk"][test] = prob
        scores["risk_per_time"][test] = prob / duration
    people = np.unique(u)
    draws = np.random.default_rng(SEED).integers(len(people), size=(B, len(people)))
    out = dict(rows=len(u), learners=len(people), items=len(np.unique(i)),
               holdout="item" if split_by_item else "learner", by_fraction={})
    # Rank only within each held-out candidate set. A training outcome
    # cannot influence any competitor in its own ranking.
    panels = []
    for person in people:
        idx = np.flatnonzero(u == person)
        panels.append([idx[fold_id[idx] == f] for f in np.unique(fold_id[idx])])
    for frac in (.2, .5):
        results = {}
        for name, score in scores.items():
            if not np.isfinite(score).all():
                raise ValueError(name)
            means = np.array([
                np.average([top_weights(score[idx], frac) @ y[idx] for idx in panel],
                           weights=[len(idx) for idx in panel], axis=0)
                for panel in panels
            ])
            results[name] = dict(error_rate=means[:, 0], errors_per_second=means[:, 0] / means[:, 1])
        metrics = {}
        for name, values in results.items():
            metrics[name] = {key: summarize(v, draws) for key, v in values.items()}
            for ref in ("uniform", baseline, "risk"):
                if ref != name:
                    metrics[name]["delta_vs_" + ref] = {
                        key: summarize(v - results[ref][key], draws) for key, v in values.items()}
        out["by_fraction"][str(frac)] = metrics
    return out

def evaluate(records, split_by_item, baseline):
    # The same learners and outcomes recur. These are sensitivity checks,
    # not independent replications or confidence intervals.
    primary = evaluate_fold(records, split_by_item, baseline, SEED)
    sensitivity = {}
    for seed in range(SEED, SEED + 10):
        result = primary if seed == SEED else evaluate_fold(records, split_by_item, baseline, seed)
        sensitivity[str(seed)] = {
            frac: {metric: stats["mean"] for metric, stats in
                   values["risk_per_time"]["delta_vs_risk"].items()}
            for frac, values in result["by_fraction"].items()
        }
    primary["split_sensitivity_time_minus_risk"] = sensitivity
    return primary


def enhancement(rows):
    by_user = {}
    for r in rows:
        if r["TE"] in ("enhanced", "unenhanced"):
            pair = by_user.setdefault(r["Participant"], {"enhanced": [], "unenhanced": []})
            pair[r["TE"]].append(float(r["Accuracy"]))
    delta = np.array([np.mean(v["enhanced"]) - np.mean(v["unenhanced"])
                      for v in by_user.values() if all(v.values())])
    draws = np.random.default_rng(SEED).integers(len(delta), size=(B, len(delta)))
    return dict(paired_learners=len(delta), excluded_without_condition=sum(
        r["TE"] not in ("enhanced", "unenhanced") for r in rows),
        enhanced_minus_unenhanced_pp=summarize(100 * delta, draws))


def run(root):
    norms = {r["stim_id"]: [np.log1p(float(r["ccl_fre"])), float(r["MI_CCL"]),
             float(r["familiarity_overall_mean"]), float(r["transparency_overall_mean"]),
             float(r["ambiguity_overall_mean"])] for r in read(root, "t7mj4_mix_rate_level_item")}
    mwe = [(r["ID"], r["stim_id"], 1 - float(r["block1_key_resp.corr"]),
            float(r["rt_ms"]) / 1000, norms[r["stim_id"]])
           for r in read(root, "t7mj4_clean_trials_rt_err")]
    recall = read(root, "75pwg_form_recall")
    eye = [(r["Participant"], r["Item"], 1 - float(r["Accuracy"]),
            float(r["Summed_TRT"]) / 1000, [float(r["VST"]), float(r["Prior_knowledge"]),
            np.log1p(float(r["Frequency_word1"])), np.log1p(float(r["Frequency_word2"])),
            float(r["TE"] == "enhanced")]) for r in recall
           if r["TE"] in ("enhanced", "unenhanced") and r["Summed_TRT"] not in ("NA", "")]
    coll = [(r["Participant Public ID"], r["ItemNumber"], 1 - float(r["Correct"]),
             float(r["Reaction Time"]) / 1000, [float(r["VST"]), float(r["Prior Knowledge"])])
            for r in read(root, "renwd_formrecall")]
    return dict(schema=2, protocol="Observed candidate ranking, 5-fold cross-fitting; descriptive only",
                seed=SEED, learner_bootstrap=B, corpora={
                    "t7mj4": evaluate(mwe, True, "opacity"),
                    "75pwg": evaluate(eye, False, "item_eb"),
                    "renwd": evaluate(coll, False, "item_eb")},
                paired_descriptive_TE={"recall": enhancement(recall),
                                       "recognition": enhancement(read(root, "75pwg_form_recognition"))})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=os.getenv(
        "LEXICHUNK_EXT_DATA_DIR", "/tmp/xiaoyang_l2_datasets/parsed"))
    parser.add_argument("--output-json", type=Path, default=ROOT / "data/lab__l2_digital_twin_ope.json")
    args = parser.parse_args()
    report = run(args.data_root)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print("Wrote descriptive ranking results to", args.output_json)
