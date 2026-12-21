#!/usr/bin/env python3
"""
LexiChunk L2 (Project #2) — Sprint-2 Frontier Simulation (L2-C1..C4)
Strictly implements docs/frontier/L2_AI_COADAPTIVE_CHUNKING_SPEC.md:
  - L2-C1: 15-seed (M=15), 365-day longitudinal simulation (N=360 chunks: 216 transparent
           collocations + 72 semi-opaque phrasal verbs + 72 opaque idioms; Days 180-193
           vacation gap) comparing Standard-AI-Translator, Isolated-Word-FSRS6,
           Static-Chunk-FSRS6, and Xiaoyang-L2-C1..C4 across:
             * normal_users
             * adversarial_lazy_translator_users (lazy_copy_prob=0.50 + frustration shock)
             * vark_null_control (random V/A/R/K vs none)
             * oracle_vs_noisy_observable ablation
  - L2-C2: Cascaded decorrelated dual-verifier for semantic hallucinations AND
           grammatical-yet-unidiomatic L1 calques (bivariate Gaussian copula, N=10,000/setting,
           rho_tet sweep {0.0, 0.25, 0.35, 0.50, 0.70, 0.90, 1.0}, V1-only, random-verifier,
           and unverified baselines). Reports BOTH overall and conditional escape rates.
  - L2-C3: Federated DP minority-L1 transfer (M=15, N_u=100, n=24, exact DP post-processing):
           MP/BBP drift gate (delta_m=0.35) + soft-EM + pooled-variance Spiked-Wigner EB fusion,
           explicitly testing trimmed-mean Rank-1 centering + BY-FDR + c_floor in {0.50, 0.65, 0.80}
           on C3-Hybrid-Partial (8 structured interference items + 16 flat opaque idioms).
  - L2-C4: 365-day B1->C1 collocation-seed renormalization (M=15, 14-day gap, 85% noisy coupling)
           with imperfect transparency misclassification FP in {0%, 5%, 15%} with vs without
           15% hidden spot-checks, plus blind-ungated compression negative control.

Pure Python 3.10+ stdlib only. Fully deterministic. Zero oracle leakage.
DISCLAIMER: Synthetic simulation bounds only; NOT empirical human RCT effect sizes.
"""

from __future__ import annotations

import json
import math
import pathlib
import random
import statistics
from typing import Any


ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_PATH = ROOT / "data" / "frontier__l2_c1_c4_365d.json"

M_SEEDS = 15
HORIZON_DAYS = 365
VACATION_START = 180
VACATION_END = 193

# 360 target L2 chunks organized in groups of 6 (m=6)
GROUP_SIZE = 6
N_TRANS_GROUPS = 36          # 216 transparent collocations (60%)
N_SEMI_GROUPS = 12           # 72 semi-opaque phrasal verbs (20%)
N_OPAQUE_GROUPS = 12         # 72 opaque idioms (20%)
N_GROUPS = N_TRANS_GROUPS + N_SEMI_GROUPS + N_OPAQUE_GROUPS
N_TRANS = N_TRANS_GROUPS * GROUP_SIZE
N_SEMI = N_SEMI_GROUPS * GROUP_SIZE
N_OPAQUE = N_OPAQUE_GROUPS * GROUP_SIZE
N_ITEMS = N_TRANS + N_SEMI + N_OPAQUE
TARGET_R = 0.85


def sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))


def recall_prob(dt: float, stab: float) -> float:
    return (1.0 + max(0.0, dt) / (9.0 * max(stab, 0.4))) ** (-1.0)


def mean_std(vals: list[float]) -> tuple[float, float]:
    m = statistics.mean(vals)
    s = statistics.stdev(vals) if len(vals) > 1 else 0.0
    return m, s


def paired_ttest_approx(a: list[float], b: list[float]) -> tuple[float, float]:
    diffs = [x - y for x, y in zip(a, b)]
    n = len(diffs)
    m = statistics.mean(diffs)
    sd = statistics.stdev(diffs) if n > 1 else 0.0
    if sd < 1e-12:
        return (0.0 if abs(m) < 1e-12 else math.copysign(99.9, m)), (1.0 if abs(m) < 1e-12 else 0.0)
    t = m / (sd / math.sqrt(n))
    p = math.erfc(abs(t) / math.sqrt(2.0))
    return t, p


def l2_stackelberg_u(s_est: float, opacity: float, fatigue: bool, spam_lock: bool = False) -> float:
    """
    L2-C1 Stackelberg sub-threshold slot scaffolding controller.
    Hard cap u_max = 0.78 (no direct full-sentence emission on first demand).
    Fatigue floor u_min = 0.22 (Tier 2 frame only, never full giveaway).
    """
    gamma_s = 0.62
    alpha_off_est = 0.74
    theta_floor = 0.34 + 0.16 * opacity
    best_u, best_val = 0.0, -1.0
    for step in range(40):
        u = (step / 39.0) * 0.78
        prox = sigmoid(9.0 * (s_est + gamma_s * u - theta_floor))
        eff = prox * max(0.0, 1.0 - alpha_off_est * u)
        p_succ = sigmoid(7.2 * (s_est + gamma_s * u - theta_floor))
        val = eff * p_succ
        if val > best_val:
            best_val = val
            best_u = u
    if spam_lock:
        best_u = max(0.0, best_u - 0.18)
    if fatigue:
        best_u = max(best_u, 0.22)
    return min(0.78, best_u)


def simulate_l2_one_seed(
    seed: int,
    policy: str,
    cohort: str,
    vark_label: str = "none",
    use_oracle_s: bool = False,
    fp_trans_rate: float = 0.05,
    spot_check_enabled: bool = True,
    c4_mode: str = "gated",
    discontinuous_dropout: bool = False,
) -> dict[str, float]:
    """
    Unified 365-day longitudinal L2 simulation supporting L2-C1 and L2-C4 benchmarks.
    Policies: standard_ai_translator | isolated_word_fsrs6 | static_chunk_fsrs6 | xiaoyang_l2_c1_c4
    c4_mode:  gated | atomic | blind_ungated
    """
    rng = random.Random(seed)

    if cohort == "normal_users":
        alpha_off = 0.68
        lazy_copy_prob = 0.06
        dropout_base = 0.0022
        fatigue_prob = 0.14
    elif cohort == "adversarial_lazy_translator_users":
        alpha_off = 0.90
        lazy_copy_prob = 0.50
        dropout_base = 0.0065
        fatigue_prob = 0.22
    else:
        raise ValueError(f"Unknown cohort: {cohort}")

    # Item typology & opacity (0=transparent, 0.5=semi-opaque phrasal verb, 1.0=opaque idiom)
    opacity = [0.0 if i < N_TRANS else (0.5 if i < N_TRANS + N_SEMI else 1.0) for i in range(N_ITEMS)]
    group_is_trans = [g < N_TRANS_GROUPS for g in range(N_GROUPS)]
    group_gate_trans = list(group_is_trans)

    if policy == "xiaoyang_l2_c1_c4":
        if c4_mode == "atomic":
            group_gate_trans = [False] * N_GROUPS
        elif c4_mode == "blind_ungated":
            group_gate_trans = [True] * N_GROUPS
        elif c4_mode == "gated" and fp_trans_rate > 0.0:
            for g in range(N_TRANS_GROUPS, N_GROUPS):
                if rng.random() < fp_trans_rate:
                    group_gate_trans[g] = True

    stab_rec = [rng.uniform(2.5, 5.0) for _ in range(N_ITEMS)]
    stab_prod = [rng.uniform(1.6, 3.2) for _ in range(N_ITEMS)]
    s_prod = [rng.uniform(0.12, 0.22) for _ in range(N_ITEMS)]
    s_est = [0.18 + rng.gauss(0.0, 0.07) for _ in range(N_ITEMS)]
    slot_flex = [rng.uniform(0.25, 0.45) if opacity[i] == 0.0 else rng.uniform(0.08, 0.18) for i in range(N_ITEMS)]
    calque_risk = [rng.uniform(0.22, 0.38) + 0.18 * opacity[i] for i in range(N_ITEMS)]
    last_rev = [0] * N_ITEMS
    streak_fail = [0] * N_ITEMS
    dropped = [False] * N_ITEMS
    compressed = [False] * N_GROUPS
    recent_calque_rate = [0.25] * N_GROUPS

    # Strict zero-VARK invariance
    vark_bonus = 0.0 if vark_label in ("none", "V", "A", "R", "K") else 0.0

    total_sec = 0.0
    assisted_hits = 0
    assisted_trials = 0
    u_early_sum = u_late_sum = 0.0
    u_early_n = u_late_n = 0
    offload_events = 0
    dropout_events = 0
    decompressions = 0
    spot_checks = 0
    spot_catches = 0

    gamma_s = 0.62
    t_base_sec = 10.5 if policy == "static_chunk_fsrs6" else (8.5 if policy == "isolated_word_fsrs6" else 11.0)
    t_seed_sec = 15.0

    def compute_effort(u: float, i: int, fatigue: bool, full_emit: bool) -> tuple[float, bool]:
        nonlocal offload_events
        if full_emit and rng.random() < lazy_copy_prob:
            offload_events += 1
            return 0.03, True
        if u >= 0.25 and rng.random() < lazy_copy_prob * 0.55 * (u / 0.78):
            offload_events += 1
            return 0.05, True
        theta_f = 0.34 + 0.16 * opacity[i]
        prox = sigmoid(9.0 * (s_prod[i] + gamma_s * u - theta_f))
        eff = prox * max(0.0, 1.0 - alpha_off * u)
        if full_emit:
            eff *= 0.45
        if fatigue:
            eff *= 0.85
        return eff, False

    def review_one(i: int, day: int, u: float, fatigue: bool) -> bool:
        nonlocal total_sec, assisted_hits, assisted_trials, dropout_events
        nonlocal u_early_sum, u_early_n, u_late_sum, u_late_n
        if dropped[i]:
            return False
        g = i // GROUP_SIZE
        dt = day - last_rev[i]
        r_mem = recall_prob(dt, stab_prod[i])
        theta_f = 0.34 + 0.16 * opacity[i]
        full_emit = policy == "standard_ai_translator"

        eff_base = max(0.02, min(0.99, r_mem * (0.40 + 0.60 * s_prod[i]) + vark_bonus))
        if policy in ("isolated_word_fsrs6", "static_chunk_fsrs6"):
            p_trial = eff_base
            total_sec += t_base_sec
        elif policy == "standard_ai_translator":
            p_trial = max(0.02, min(0.99, eff_base + (1.0 - eff_base) * sigmoid(7.5 * (s_prod[i] + gamma_s * u - theta_f))))
            total_sec += t_base_sec + 1.5
        else:
            p_trial = max(0.02, min(0.99, eff_base + (1.0 - eff_base) * sigmoid(7.2 * (s_prod[i] + gamma_s * u - theta_f))))
            total_sec += t_base_sec + (0.6 if u > 0.15 else 0.0)

        if day <= 45:
            u_early_sum += u
            u_early_n += 1
        elif day >= 300:
            u_late_sum += u
            u_late_n += 1

        ok = rng.random() < p_trial
        assisted_hits += 1 if ok else 0
        assisted_trials += 1

        eff, copied = compute_effort(u, i, fatigue, full_emit)
        # L1 calque error event
        p_calque_evt = min(0.92, calque_risk[i] * (1.15 if full_emit and copied else 1.0) * (1.20 if policy == "isolated_word_fsrs6" else 1.0))
        q_calque = 1 if (not ok and rng.random() < p_calque_evt) or (ok and copied and rng.random() < 0.28 * calque_risk[i]) else 0
        recent_calque_rate[g] = 0.80 * recent_calque_rate[g] + 0.20 * q_calque

        if ok:
            streak_fail[i] = 0
            if policy == "standard_ai_translator":
                gain_p = 1.04 + 0.22 * eff if not copied else 1.01
                s_delta = 0.006 + 0.070 * eff
                flex_delta = 0.004
                calque_drop = 0.005 * eff
            elif policy == "isolated_word_fsrs6":
                gain_p = 1.48
                s_delta = 0.045
                flex_delta = 0.006
                calque_drop = 0.008
            elif policy == "static_chunk_fsrs6":
                gain_p = 1.66
                s_delta = 0.062
                flex_delta = 0.012 if opacity[i] == 0.0 else 0.008
                calque_drop = 0.016
            else:
                # Xiaoyang-L2: active slot assembly + contrastive calque feedback (zero ungrammatical spam)
                gain_p = 1.18 + 0.92 * eff
                s_delta = 0.012 + 0.120 * eff
                flex_delta = 0.050 * eff if opacity[i] == 0.0 else 0.025 * eff
                calque_drop = 0.040 * eff

            stab_prod[i] = min(180.0, stab_prod[i] * gain_p)
            stab_rec[i] = min(220.0, stab_rec[i] * (gain_p + 0.14))
            s_prod[i] = min(0.98, s_prod[i] * 0.986 + s_delta)
            slot_flex[i] = min(0.97, slot_flex[i] + flex_delta * (1.0 - slot_flex[i]))
            if q_calque == 0:
                calque_risk[i] = max(0.01, calque_risk[i] - calque_drop)
            else:
                calque_risk[i] = min(0.75, calque_risk[i] + 0.02)
        else:
            streak_fail[i] += 1
            stab_prod[i] = max(1.0, stab_prod[i] * 0.50)
            stab_rec[i] = max(1.4, stab_rec[i] * 0.62)
            s_prod[i] = max(0.04, s_prod[i] * 0.91)
            if q_calque == 1:
                calque_risk[i] = min(0.78, calque_risk[i] + 0.03)
            # Frustration dropout (includes optional discontinuous shock under abrupt weaning)
            if streak_fail[i] >= 3 and u < 0.12:
                d_prob = dropout_base * (2.6 if cohort == "adversarial_lazy_translator_users" else 1.0)
                if discontinuous_dropout and policy == "xiaoyang_l2_c1_c4" and day <= 60:
                    d_prob = min(0.40, d_prob * 8.0)
                if rng.random() < d_prob:
                    dropped[i] = True
                    dropout_events += 1

        # Strictly causal noisy observable s_est (zero oracle)
        rt_fluency = max(0.50, min(1.40, 1.0 + rng.gauss(0.0, 0.12) - (0.15 if fatigue else 0.0)))
        obs = (1.0 if ok else 0.0) * (0.65 + 0.35 * rt_fluency) - 0.25 * q_calque
        s_est[i] = max(0.02, min(0.98, 0.72 * s_est[i] + 0.28 * obs))
        last_rev[i] = day
        return ok

    # 365-day longitudinal simulation
    for day in range(1, HORIZON_DAYS + 1):
        if VACATION_START <= day <= VACATION_END:
            continue
        fatigue = rng.random() < fatigue_prob
        for g in range(N_GROUPS):
            members = list(range(g * GROUP_SIZE, (g + 1) * GROUP_SIZE))
            if not compressed[g]:
                for i in members:
                    if dropped[i]:
                        continue
                    if recall_prob(day - last_rev[i], stab_prod[i]) < TARGET_R:
                        if policy == "standard_ai_translator":
                            u = 0.90
                        elif policy in ("isolated_word_fsrs6", "static_chunk_fsrs6"):
                            u = 0.0
                        else:
                            state_ctrl = s_prod[i] if use_oracle_s else s_est[i]
                            spam = cohort == "adversarial_lazy_translator_users" and rng.random() < 0.20
                            u = l2_stackelberg_u(state_ctrl, opacity[i], fatigue, spam_lock=spam)
                        review_one(i, day, u, fatigue)

                # L2-C4 four-way hard compression gate
                if (
                    policy == "xiaoyang_l2_c1_c4"
                    and c4_mode != "atomic"
                    and group_gate_trans[g]
                    and all(not dropped[i] for i in members)
                    and min(stab_prod[i] for i in members) >= 22.0
                    and min(s_prod[i] for i in members) >= 0.65
                    and (c4_mode == "blind_ungated" or (statistics.mean(slot_flex[i] for i in members) >= 0.70 and recent_calque_rate[g] < 0.08))
                ):
                    compressed[g] = True
            else:
                rep = members[0]
                r_seed = recall_prob(day - last_rev[rep], stab_prod[rep])
                if r_seed < TARGET_R:
                    total_sec += t_seed_sec
                    state_ctrl = s_prod[rep] if use_oracle_s else s_est[rep]
                    u_seed = l2_stackelberg_u(state_ctrl, opacity[rep], fatigue)
                    ok_seed = rng.random() < max(0.02, min(0.99, r_seed * (0.45 + 0.55 * s_prod[rep])))
                    eff, copied = compute_effort(u_seed, rep, fatigue, False)
                    last_rev[rep] = day
                    if ok_seed and not copied:
                        stab_prod[rep] = min(180.0, stab_prod[rep] * (1.22 + 0.76 * eff))
                        stab_rec[rep] = min(220.0, stab_rec[rep] * (1.35 + 0.76 * eff))
                        s_prod[rep] = min(0.98, s_prod[rep] * 0.99 + 0.08 * eff)
                        slot_flex[rep] = min(0.98, slot_flex[rep] + 0.04 * (1.0 - slot_flex[rep]))
                        calque_risk[rep] = max(0.01, calque_risk[rep] - 0.025 * eff)
                        if group_is_trans[g]:
                            # Realistic noisy coupling (0.85, NOT deterministic 1.0)
                            for ch in members[1:]:
                                if rng.random() < 0.85:
                                    stab_prod[ch] = min(180.0, stab_prod[ch] * (1.16 + 0.66 * eff))
                                    stab_rec[ch] = min(220.0, stab_rec[ch] * (1.28 + 0.66 * eff))
                                    s_prod[ch] = min(0.98, s_prod[ch] * 0.99 + 0.06 * eff)
                                    slot_flex[ch] = min(0.97, slot_flex[ch] + 0.03 * (1.0 - slot_flex[ch]))
                                    calque_risk[ch] = max(0.01, calque_risk[ch] - 0.018 * eff)
                                    last_rev[ch] = day
                        else:
                            # Opaque/semi-opaque wrongly compressed: children silently decay & calques creep!
                            for ch in members[1:]:
                                calque_risk[ch] = min(0.75, calque_risk[ch] + 0.012)
                    else:
                        stab_prod[rep] = max(1.8, stab_prod[rep] * 0.55)
                        if c4_mode != "blind_ungated":
                            compressed[g] = False
                            decompressions += 1

                    if spot_check_enabled and c4_mode == "gated" and compressed[g] and rng.random() < 0.15:
                        spot_checks += 1
                        total_sec += t_base_sec * 0.85
                        ch = rng.choice(members[1:])
                        ch_ok = rng.random() < recall_prob(day - last_rev[ch], stab_prod[ch])
                        if not ch_ok:
                            spot_catches += 1
                            compressed[g] = False
                            decompressions += 1
                            stab_prod[ch] = max(1.8, stab_prod[ch] * 0.55)
                            last_rev[ch] = day
                            if not group_is_trans[g]:
                                group_gate_trans[g] = False

    def eval_r_rec(i: int) -> float:
        return recall_prob(HORIZON_DAYS - last_rev[i], stab_rec[i]) * (0.45 + 0.55 * s_prod[i]) * (0.0 if dropped[i] else 1.0)

    def eval_r_prod(i: int) -> float:
        # Timed unassisted production (stricter than recognition)
        return recall_prob(HORIZON_DAYS - last_rev[i], stab_prod[i]) * (0.30 + 0.70 * s_prod[i]) * (0.0 if dropped[i] else 1.0)

    def eval_xfer(i: int) -> float:
        return eval_r_prod(i) * (0.35 + 0.65 * slot_flex[i])

    def eval_calque(i: int) -> float:
        if dropped[i]:
            return 1.0
        return max(0.0, min(1.0, (1.0 - 0.55 * s_prod[i]) * calque_risk[i]))

    return {
        "d365_r_rec": statistics.mean(eval_r_rec(i) for i in range(N_ITEMS)),
        "d365_r_prod_all": statistics.mean(eval_r_prod(i) for i in range(N_ITEMS)),
        "d365_r_prod_trans": statistics.mean(eval_r_prod(i) for i in range(N_TRANS)),
        "d365_r_prod_semi": statistics.mean(eval_r_prod(i) for i in range(N_TRANS, N_TRANS + N_SEMI)),
        "d365_r_prod_opaque": statistics.mean(eval_r_prod(i) for i in range(N_TRANS + N_SEMI, N_ITEMS)),
        "d365_xfer": statistics.mean(eval_xfer(i) for i in range(N_TRANS)),
        "d365_calque_err": statistics.mean(eval_calque(i) for i in range(N_ITEMS)),
        "assisted_acc": assisted_hits / max(1, assisted_trials),
        "hours_yr": total_sec / 3600.0,
        "u_early": u_early_sum / max(1, u_early_n),
        "u_late": u_late_sum / max(1, u_late_n),
        "offload_events": float(offload_events),
        "dropout_events": float(dropout_events),
        "decompressions": float(decompressions),
        "spot_checks": float(spot_checks),
        "spot_catches": float(spot_catches),
    }


def run_l2_c1_cohort(cohort: str, seeds: list[int]) -> dict[str, Any]:
    policies = ["standard_ai_translator", "isolated_word_fsrs6", "static_chunk_fsrs6", "xiaoyang_l2_c1_c4"]
    raw: dict[str, list[dict[str, float]]] = {}
    summary: dict[str, Any] = {}
    for p in policies:
        runs = [simulate_l2_one_seed(s, p, cohort) for s in seeds]
        raw[p] = runs
        s_dict: dict[str, float] = {}
        for k in runs[0].keys():
            m, sd = mean_std([r[k] for r in runs])
            s_dict[f"{k}_mean"] = round(m, 4)
            s_dict[f"{k}_std"] = round(sd, 4)
        summary[p] = s_dict

    xy_p = [r["d365_r_prod_all"] for r in raw["xiaoyang_l2_c1_c4"]]
    ai_p = [r["d365_r_prod_all"] for r in raw["standard_ai_translator"]]
    sc_p = [r["d365_r_prod_all"] for r in raw["static_chunk_fsrs6"]]
    iw_p = [r["d365_r_prod_all"] for r in raw["isolated_word_fsrs6"]]
    xy_h = [r["hours_yr"] for r in raw["xiaoyang_l2_c1_c4"]]
    sc_h = [r["hours_yr"] for r in raw["static_chunk_fsrs6"]]
    t_ai, p_ai = paired_ttest_approx(xy_p, ai_p)
    t_sc, p_sc = paired_ttest_approx(xy_p, sc_p)
    t_iw, p_iw = paired_ttest_approx(xy_p, iw_p)
    return {
        "summary": summary,
        "paired_comparisons": {
            "xy_vs_std_ai_r_prod_pp": round((statistics.mean(xy_p) - statistics.mean(ai_p)) * 100.0, 2),
            "xy_vs_std_ai_t": round(t_ai, 3),
            "xy_vs_std_ai_p": float(f"{p_ai:.3e}"),
            "xy_vs_static_chunk_r_prod_pp": round((statistics.mean(xy_p) - statistics.mean(sc_p)) * 100.0, 2),
            "xy_vs_static_chunk_t": round(t_sc, 3),
            "xy_vs_static_chunk_p": float(f"{p_sc:.3e}"),
            "xy_vs_isolated_word_r_prod_pp": round((statistics.mean(xy_p) - statistics.mean(iw_p)) * 100.0, 2),
            "xy_vs_isolated_word_t": round(t_iw, 3),
            "xy_vs_isolated_word_p": float(f"{p_iw:.3e}"),
            "hours_saved_vs_static_chunk_pct": round((1.0 - statistics.mean(xy_h) / statistics.mean(sc_h)) * 100.0, 2),
        },
    }


def run_l2_c2_dual_verifier(n_items: int = 10000) -> dict[str, Any]:
    """
    L2-C2 Cascaded Decorrelated Dual-Verifier for BOTH:
      1. Semantic / idiomatic hallucinations (p_sem = 0.08): V1 neural strong (0.96), V2 corpus moderate (0.78)
      2. Grammatical-yet-unidiomatic L1 calques (p_calque = 0.16): V1 neural weak (0.72), V2 corpus strong (0.92)
    Exact bivariate Gaussian copula, rho_retry=0.25, K_max=3.
    Cost units: gen=1.0, v1=0.25, v2=0.05 (statistical PMI/n-gram lookup).
    """
    norm = statistics.NormalDist()
    p_sem, p_calque = 0.08, 0.16
    tpr1_sem, tpr1_cal = 0.96, 0.72
    fpr1 = 0.10
    tpr2_sem, tpr2_cal = 0.78, 0.92
    fpr2 = 0.08
    rho_retry = 0.25
    k_max = 3
    d_sem, d_cal, d_fallback = 0.06, 0.04, 0.035

    t1_sem, t1_cal = norm.inv_cdf(tpr1_sem), norm.inv_cdf(tpr1_cal)
    t2_sem, t2_cal = norm.inv_cdf(tpr2_sem), norm.inv_cdf(tpr2_cal)
    s1, s2 = norm.inv_cdf(1.0 - fpr1), norm.inv_cdf(1.0 - fpr2)

    def sim(seed: int, rho_tet: float, mode: str = "cascade") -> dict[str, float]:
        rng = random.Random(seed)
        orth = math.sqrt(max(0.0, 1.0 - rho_tet * rho_tet))
        sem_esc = cal_esc = abst = gen_c = v1_c = v2_c = 0
        dists, raw_dists = [], []

        for _ in range(n_items):
            # Baseline unverified raw draw
            rs0 = rng.random() < p_sem
            rc0 = (not rs0) and (rng.random() < p_calque)
            raw_dists.append((d_sem if rs0 else 0.0) + (d_cal if rc0 else 0.0))

            if mode == "unverified":
                gen_c += 1
                if rs0:
                    sem_esc += 1
                if rc0:
                    cal_esc += 1
                dists.append(raw_dists[-1])
                continue

            accepted = False
            prev_def = False
            ch_sem = ch_cal = False
            ch_d = d_fallback

            for k in range(k_max):
                gen_c += 1
                ps = p_sem if k == 0 else (rho_retry + (1.0 - rho_retry) * p_sem if prev_def else p_sem)
                pc = p_calque if k == 0 else (rho_retry + (1.0 - rho_retry) * p_calque if prev_def else p_calque)
                is_sem = rng.random() < ps
                is_cal = (not is_sem) and (rng.random() < pc)
                prev_def = is_sem or is_cal

                if mode == "random":
                    v1_c += 1
                    if rng.random() < 0.50:
                        accepted = True
                        ch_sem, ch_cal = is_sem, is_cal
                        ch_d = (d_sem if is_sem else 0.0) + (d_cal if is_cal else 0.0)
                        break
                    continue

                v1_c += 1
                z1 = rng.gauss(0.0, 1.0)
                z2 = rho_tet * z1 + orth * rng.gauss(0.0, 1.0)
                if is_sem:
                    v1_pass = z1 > t1_sem
                elif is_cal:
                    v1_pass = z1 > t1_cal
                else:
                    v1_pass = z1 <= s1

                if mode == "v1_only":
                    if v1_pass:
                        accepted = True
                        ch_sem, ch_cal = is_sem, is_cal
                        ch_d = (d_sem if is_sem else 0.0) + (d_cal if is_cal else 0.0)
                        break
                elif v1_pass:
                    # Strictly cascaded V2 (only when V1 passes)
                    v2_c += 1
                    if is_sem:
                        v2_pass = z2 > t2_sem
                    elif is_cal:
                        v2_pass = z2 > t2_cal
                    else:
                        v2_pass = z2 <= s2
                    if v2_pass:
                        accepted = True
                        ch_sem, ch_cal = is_sem, is_cal
                        ch_d = (d_sem if is_sem else 0.0) + (d_cal if is_cal else 0.0)
                        break

            if not accepted:
                abst += 1
                ch_sem = ch_cal = False
                ch_d = d_fallback

            if ch_sem:
                sem_esc += 1
            if ch_cal:
                cal_esc += 1
            dists.append(ch_d)

        n_non = max(1, n_items - abst)
        m_gen, m_v1, m_v2 = gen_c / n_items, v1_c / n_items, v2_c / n_items
        m_d, m_raw = statistics.mean(dists), statistics.mean(raw_dists)
        return {
            "escaped_sem_overall_pct": round((sem_esc / n_items) * 100.0, 3),
            "escaped_sem_conditional_pct": round((sem_esc / n_non) * 100.0, 3),
            "escaped_calque_overall_pct": round((cal_esc / n_items) * 100.0, 3),
            "escaped_calque_conditional_pct": round((cal_esc / n_non) * 100.0, 3),
            "abstention_rate_pct": round((abst / n_items) * 100.0, 3),
            "mean_distortion": round(m_d, 4),
            "raw_baseline_distortion": round(m_raw, 4),
            "distortion_reduction_pct": round((1.0 - m_d / max(1e-9, m_raw)) * 100.0, 2),
            "mean_gen_calls": round(m_gen, 3),
            "mean_v1_calls": round(m_v1, 3),
            "mean_v2_calls": round(m_v2, 3),
            "effective_cost_units": round(m_gen + 0.25 * m_v1 + 0.05 * m_v2, 3),
        }

    sweep = {
        f"rho_{int(r * 100):03d}": sim(41000 + int(r * 100), rho_tet=r, mode="cascade")
        for r in (0.0, 0.25, 0.35, 0.50, 0.70, 0.90, 1.0)
    }
    return {
        "n_items_per_setting": n_items,
        "operating_params": {
            "p_sem": p_sem, "p_calque": p_calque,
            "tpr1_sem": tpr1_sem, "tpr1_calque": tpr1_cal, "fpr1": fpr1,
            "tpr2_sem": tpr2_sem, "tpr2_calque": tpr2_cal, "fpr2": fpr2,
            "k_max": k_max, "rho_retry": rho_retry,
            "cost_weights": {"gen": 1.0, "v1": 0.25, "v2": 0.05},
        },
        "unverified_llm_baseline": sim(41901, 0.0, mode="unverified"),
        "random_verifier_control": sim(41902, 0.0, mode="random"),
        "v1_neural_only": sim(41903, 0.0, mode="v1_only"),
        "primary_rho_035": sweep["rho_035"],
        "duplicate_verifier_rho_100": sweep["rho_100"],
        "rho_tet_sweep": sweep,
    }


def _power_iter_orth(gram: list[list[float]], n_iters: int = 30) -> tuple[float, list[float]]:
    n_u = len(gram)
    q = [math.cos(2.0 * math.pi * (u + 0.5) / n_u) for u in range(n_u)]
    qm = sum(q) / n_u
    q = [x - qm for x in q]
    qn = math.sqrt(sum(x * x for x in q)) or 1.0
    q = [x / qn for x in q]
    for _ in range(n_iters):
        nq = [sum(gram[u][w] * q[w] for w in range(n_u)) for u in range(n_u)]
        nm = sum(nq) / n_u
        nq = [x - nm for x in nq]
        nn = math.sqrt(sum(x * x for x in nq))
        if nn < 1e-12:
            return 0.0, q
        q = [x / nn for x in nq]
    lam = sum(q[u] * sum(gram[u][w] * q[w] for w in range(n_u)) for u in range(n_u))
    return lam, q


def _wigner_eb(
    mu_vec: list[float],
    s_entry: float,
    n_items: int,
    pairs: list[tuple[int, int]],
    c_floor: float = 0.50,
    delta_w: float = 0.15,
    r_max: int = 6,
) -> tuple[list[float], float, float, float]:
    s_mat = [[0.0] * n_items for _ in range(n_items)]
    for idx, (i, j) in enumerate(pairs):
        v = mu_vec[idx]
        s_mat[i][j] = v
        s_mat[j][i] = v
    tau_w = math.sqrt(max(1, n_items - 1)) * max(1e-12, s_entry)
    thresh = (1.0 + delta_w) * 2.0 * tau_w
    b_shift = max(sum(abs(s_mat[i][j]) for j in range(n_items)) for i in range(n_items)) + 1e-12
    m_mat = [[s_mat[i][j] + (b_shift if i == j else 0.0) for j in range(n_items)] for i in range(n_items)]

    kept: list[tuple[float, float, list[float]]] = []
    for k in range(r_max):
        u = [math.cos(2.0 * math.pi * (k + 1) * (i + 0.5) / n_items) for i in range(n_items)]
        for _, _, pu in kept:
            dot = sum(u[i] * pu[i] for i in range(n_items))
            u = [u[i] - dot * pu[i] for i in range(n_items)]
        un = math.sqrt(sum(x * x for x in u))
        if un < 1e-12:
            break
        u = [x / un for x in u]
        for _ in range(45):
            nu = [sum(m_mat[i][j] * u[j] for j in range(n_items)) for i in range(n_items)]
            for _, _, pu in kept:
                dot = sum(nu[i] * pu[i] for i in range(n_items))
                nu = [nu[i] - dot * pu[i] for i in range(n_items)]
            nn = math.sqrt(sum(x * x for x in nu))
            if nn < 1e-12:
                break
            u = [x / nn for x in nu]
        lam_shift = sum(u[i] * sum(m_mat[i][j] * u[j] for j in range(n_items)) for i in range(n_items))
        lam = lam_shift - b_shift
        if lam <= thresh:
            break
        eta = math.sqrt(max(0.0, lam * lam - 4.0 * tau_w * tau_w))
        kept.append((lam, eta, u))
        for i in range(n_items):
            ui = lam_shift * u[i]
            row = m_mat[i]
            for j in range(n_items):
                row[j] -= ui * u[j]

    if not kept:
        return [0.0] * len(mu_vec), 0.0, s_entry, 0.0
    r_eff = sum((eta / lam) ** 2 for lam, eta, _ in kept)
    eb_factor = math.sqrt(max(0.0, r_eff * (2.0 * n_items - r_eff)) / max(1.0, n_items * (n_items - 1)))
    se_safe = s_entry * max(c_floor, eb_factor)
    den = [sum(eta * u[i] * u[j] for _, eta, u in kept) for i, j in pairs]
    return den, s_entry * eb_factor, se_safe, r_eff


def _fdr_select(
    mu_vec: list[float],
    se_val: float,
    pairs: list[tuple[int, int]],
    q: float = 0.01,
    method: str = "BH",
) -> set[tuple[int, int]]:
    m = len(mu_vec)
    pvals = sorted((0.5 * math.erfc((mu_vec[e] / max(1e-12, se_val)) / math.sqrt(2.0)), e) for e in range(m))
    harmonic = sum(1.0 / k for k in range(1, m + 1)) if method == "BY" else 1.0
    k_star = 0
    for rk, (pv, _) in enumerate(pvals, start=1):
        if pv <= (rk / (m * harmonic)) * q:
            k_star = rk
    if k_star == 0:
        return set()
    pcut = pvals[k_star - 1][0]
    return {pairs[e] for pv, e in pvals if pv <= pcut}


def _score_f1(pred: set[tuple[int, int]], truth: set[tuple[int, int]], m_total: int) -> tuple[float, float]:
    tp = len(pred & truth)
    fp = len(pred - truth)
    fn = len(truth - pred)
    if not truth:
        return 0.0, fp / max(1, m_total)
    prec = tp / max(1, tp + fp)
    rec = tp / max(1, tp + fn)
    return (2.0 * prec * rec / max(1e-9, prec + rec)), fp / max(1, m_total - len(truth))


def run_l2_c3_minority_l1(seeds: list[int]) -> dict[str, Any]:
    """
    L2-C3 Federated DP Minority-L1 Transfer + Hybrid-Partial Safe Guard Remedies.
    Explicitly tests trimmed-mean Rank-1 centering + BY-FDR + c_floor in {0.50, 0.65, 0.80}
    on L2-Hybrid-Partial (8 L1-interference items + 16 independent opaque idioms).
    """
    n_items = 24
    n_u = 100
    s_client = 35
    dp_sigma = 0.08
    delta_m = 0.35
    pairs = [(i, j) for i in range(n_items) for j in range(i + 1, n_items)]
    m = len(pairs)
    pop0 = [i // 8 for i in range(n_items)]
    pop1 = [(i + 4) // 8 % 3 for i in range(n_items)]
    true0 = {(i, j) for i, j in pairs if pop0[i] == pop0[j]}
    true1 = {(i, j) for i, j in pairs if pop1[i] == pop1[j]}
    hyb_true = {(i, j) for i, j in pairs if i < 8 and j < 8}
    hyb_flat = {(i, j) for i, j in pairs if i >= 8 and j >= 8}

    def gen_vec(rng: random.Random, mode: str, n_sess: int, add_dp: bool, trimmed_center: bool) -> list[float]:
        errs: list[list[float]] = []
        for _ in range(n_sess):
            fat = rng.gauss(0.0, 0.75)
            if mode == "flat":
                row = [1.0 if (fat + 0.85 * rng.gauss(0.0, 1.0)) > 0.0 else 0.0 for _ in range(n_items)]
            elif mode == "hybrid":
                c0 = rng.gauss(0.0, 1.0)
                row = [1.0 if (fat + (0.90 * c0 + 0.50 * rng.gauss(0.0, 1.0) if i < 8 else 0.85 * rng.gauss(0.0, 1.0))) > 0.0 else 0.0 for i in range(n_items)]
            else:
                pop = pop1 if mode == "pop1" else pop0
                cz = [rng.gauss(0.0, 1.0) for _ in range(3)]
                row = [1.0 if (fat + 0.90 * cz[pop[i]] + 0.50 * rng.gauss(0.0, 1.0)) > 0.0 else 0.0 for i in range(n_items)]
            if trimmed_center:
                # 25% trimmed mean reduces cross-block coupling from a structured cluster into flat items
                sr = sorted(row)
                lo, hi = n_items // 4, n_items - n_items // 4
                mu = sum(sr[lo:hi]) / max(1, hi - lo)
            else:
                mu = sum(row) / n_items
            errs.append([x - mu for x in row])
        means = [sum(errs[s][i] for s in range(n_sess)) / n_sess for i in range(n_items)]
        vec = [0.0] * m
        for idx, (i, j) in enumerate(pairs):
            vec[idx] = sum((errs[s][i] - means[i]) * (errs[s][j] - means[j]) for s in range(n_sess)) / n_sess + (rng.gauss(0.0, dp_sigma) if add_dp else 0.0)
        return vec

    def eval_cfg(
        regime: str,
        shift_frac: float = 0.0,
        trimmed: bool = False,
        fdr_method: str = "BH",
        c_floor: float = 0.50,
    ) -> dict[str, Any]:
        cold_f1s, cold_fprs, warm_f1s, warm_fprs, hyb_fprs = [], [], [], [], []
        triggers = 0
        for sd in seeds:
            rng = random.Random(sd + 52000 + int(shift_frac * 1000) + (777 if regime == "hybrid" else (999 if regime == "flat" else 0)))
            vecs = []
            for u in range(n_u):
                if regime in ("flat", "hybrid"):
                    vecs.append(gen_vec(rng, regime, s_client, True, trimmed))
                else:
                    vecs.append(gen_vec(rng, "pop1" if (u / n_u) < shift_frac else "pop0", s_client, True, trimmed))

            mean_v = [sum(vecs[u][e] for u in range(n_u)) / n_u for e in range(m)]
            vc = [[vecs[u][e] - mean_v[e] for e in range(m)] for u in range(n_u)]
            gram = [[0.0] * n_u for _ in range(n_u)]
            for u in range(n_u):
                ru = vc[u]
                for w in range(u, n_u):
                    rw = vc[w]
                    val = sum(ru[e] * rw[e] for e in range(m)) / n_u
                    gram[u][w] = val
                    gram[w][u] = val
            lam1, q1 = _power_iter_orth(gram)
            tr_g = sum(gram[u][u] for u in range(n_u))
            sb2 = max(1e-9, (tr_g - lam1) / (m * (n_u - 2) / n_u))
            lam_p = sb2 * (1.0 + math.sqrt(m / n_u)) ** 2
            fired = (lam1 / max(1e-12, lam_p)) > (1.0 + delta_m)
            if fired:
                triggers += 1

            if regime == "standard" and fired:
                i0 = [u for u in range(n_u) if q1[u] >= 0.0] or list(range(n_u // 2))
                i1 = [u for u in range(n_u) if q1[u] < 0.0] or list(range(n_u // 2, n_u))
                mu_em = [[sum(vecs[u][e] for u in idx) / len(idx) for e in range(m)] for idx in (i0, i1)]
                pi_em = [len(i0) / n_u, len(i1) / n_u]
                r_em = [[1.0 if u in i0 else 0.0, 1.0 if u in i1 else 0.0] for u in range(n_u)]
                for _ in range(10):
                    rss = sum(r_em[u][c] * sum((vecs[u][e] - mu_em[c][e]) ** 2 for e in range(m)) for u in range(n_u) for c in range(2))
                    st2 = max(1e-6, rss / (n_u * m))
                    for u in range(n_u):
                        vu = vecs[u]
                        l0 = math.log(max(1e-9, pi_em[0])) - sum((vu[e] - mu_em[0][e]) ** 2 for e in range(m)) / (2.0 * st2)
                        l1 = math.log(max(1e-9, pi_em[1])) - sum((vu[e] - mu_em[1][e]) ** 2 for e in range(m)) / (2.0 * st2)
                        lm = max(l0, l1)
                        e0, e1 = math.exp(l0 - lm), math.exp(l1 - lm)
                        r_em[u][0], r_em[u][1] = e0 / (e0 + e1), e1 / (e0 + e1)
                    for c in range(2):
                        rs = max(1e-9, sum(r_em[u][c] for u in range(n_u)))
                        pi_em[c] = rs / n_u
                        mu_em[c] = [sum(r_em[u][c] * vecs[u][e] for u in range(n_u)) / rs for e in range(m)]
                k_c = 2
            else:
                mu_em, pi_em, r_em, k_c = [mean_v], [1.0], [[1.0] for _ in range(n_u)], 1

            rss_p = sum(r_em[u][c] * sum((vecs[u][e] - mu_em[c][e]) ** 2 for e in range(m)) for u in range(n_u) for c in range(k_c))
            sig2_p = max(1e-8, rss_p / (m * max(1, n_u - k_c)))
            sf2_l, wig_l = [], []
            for c in range(k_c):
                rs = max(1e-9, sum(r_em[u][c] for u in range(n_u)))
                wc = [r_em[u][c] / rs for u in range(n_u)]
                n_eff = 1.0 / max(1e-12, sum(ww * ww for ww in wc))
                sf2 = sig2_p / n_eff
                sf2_l.append(sf2)
                wig_l.append(_wigner_eb(mu_em[c], math.sqrt(sf2), n_items, pairs, c_floor=c_floor))

            c_maj = 0 if k_c == 1 else (0 if pi_em[0] >= pi_em[1] else 1)
            den_c, _, se_c, reff_c = wig_l[c_maj]
            pred_c = set() if reff_c == 0.0 else _fdr_select(den_c, se_c, pairs, q=0.01, method=fdr_method)
            truth_c = set() if regime == "flat" else (hyb_true if regime == "hybrid" else true0)
            cf1, cfpr = _score_f1(pred_c, truth_c, m)
            cold_f1s.append(cf1)
            cold_fprs.append(cfpr)
            if regime == "hybrid":
                hyb_fprs.append(len(pred_c & hyb_flat) / max(1, len(hyb_flat)))

            if regime == "standard" and shift_frac > 0.0 and k_c == 2:
                vt = gen_vec(rng, "pop1", 15, False, trimmed)
                bvar = max(1e-4, min(sum((vt[e] - wig_l[c][0][e]) ** 2 for e in range(m)) / m for c in range(2)))
                sc = [
                    math.log(max(1e-9, pi_em[c])) - 0.5 * m * math.log(bvar + wig_l[c][1] ** 2) - sum((vt[e] - wig_l[c][0][e]) ** 2 for e in range(m)) / (2.0 * (bvar + wig_l[c][1] ** 2))
                    for c in range(2)
                ]
                cs = 0 if sc[0] >= sc[1] else 1
                rdv = sum((vt[e] - mu_em[cs][e]) ** 2 for e in range(m)) / m
                stn2 = max(1e-4, rdv - sf2_l[cs])
                wf, wt = 1.0 / sf2_l[cs], 1.0 / stn2
                mp = [(wf * mu_em[cs][e] + wt * vt[e]) / (wf + wt) for e in range(m)]
                sp = 1.0 / math.sqrt(wf + wt)
                den_w, _, se_w, reff_w = _wigner_eb(mp, sp, n_items, pairs, c_floor=c_floor)
                pred_w = set() if reff_w == 0.0 else _fdr_select(den_w, se_w, pairs, q=0.01, method=fdr_method)
                wf1, wfpr = _score_f1(pred_w, true1, m)
                warm_f1s.append(wf1)
                warm_fprs.append(wfpr)

        out: dict[str, Any] = {
            "cold_f1_mean": round(statistics.mean(cold_f1s), 4),
            "cold_f1_std": round(statistics.stdev(cold_f1s), 4) if len(cold_f1s) > 1 else 0.0,
            "cold_fpr_mean": round(statistics.mean(cold_fprs), 4),
            "drift_trigger_rate": round(triggers / len(seeds), 4),
        }
        if warm_f1s:
            out["warm_minority_s15_f1_mean"] = round(statistics.mean(warm_f1s), 4)
            out["warm_minority_s15_f1_std"] = round(statistics.stdev(warm_f1s), 4) if len(warm_f1s) > 1 else 0.0
            out["warm_minority_s15_fpr_mean"] = round(statistics.mean(warm_fprs), 4)
        if hyb_fprs:
            out["flat_16_items_fpr_mean"] = round(statistics.mean(hyb_fprs), 4)
            out["flat_16_items_fpr_max"] = round(max(hyb_fprs), 4)
            out["meets_fpr_le_001"] = statistics.mean(hyb_fprs) <= 0.01
        return out

    return {
        "m_seeds": len(seeds),
        "iid_0pct": eval_cfg("standard", 0.0),
        "shift_10pct": eval_cfg("standard", 0.10),
        "shift_20pct": eval_cfg("standard", 0.20),
        "shift_40pct": eval_cfg("standard", 0.40),
        "flat_null": eval_cfg("flat"),
        "hybrid_partial_ablation": {
            "baseline_arith_BH_c050": eval_cfg("hybrid", trimmed=False, fdr_method="BH", c_floor=0.50),
            "arith_BY_c050": eval_cfg("hybrid", trimmed=False, fdr_method="BY", c_floor=0.50),
            "arith_BY_c065": eval_cfg("hybrid", trimmed=False, fdr_method="BY", c_floor=0.65),
            "arith_BY_c080": eval_cfg("hybrid", trimmed=False, fdr_method="BY", c_floor=0.80),
            "arith_BY_c100_unshrunk_se": eval_cfg("hybrid", trimmed=False, fdr_method="BY", c_floor=1.00),
            "trimmed_binary_diagnostic_BH_c050": eval_cfg("hybrid", trimmed=True, fdr_method="BH", c_floor=0.50),
        },
    }


def run_l2_c4_ablation(seeds: list[int]) -> dict[str, Any]:
    """
    Dedicated 365-day mature B1->C1 lifelong maintenance benchmark for L2-C4 (N=360:
    216 transparent collocations in 36 groups of m=6, 72 semi-opaque phrasal verbs,
    72 opaque idioms; Days 180-193 vacation gap; 85% noisy child coupling).
    Tests atomic FSRS-6 vs blind-ungated compression vs 4-way gated L2-C4 across
    imperfect transparency misclassification FP in {0%, 5%, 15%} with/without 15% spot-checks.
    """
    t_atomic = 11.0
    t_seed = 15.0

    def sim_maintenance(seed: int, mode: str, fp_rate: float, spot_on: bool) -> dict[str, float]:
        rng = random.Random(seed + 88000)
        opacity = [0.0 if i < N_TRANS else (0.5 if i < N_TRANS + N_SEMI else 1.0) for i in range(N_ITEMS)]
        group_is_trans = [g < N_TRANS_GROUPS for g in range(N_GROUPS)]
        group_gate = list(group_is_trans)
        if mode == "atomic":
            group_gate = [False] * N_GROUPS
        elif mode == "blind_ungated":
            group_gate = [True] * N_GROUPS
        elif fp_rate > 0.0:
            for g in range(N_TRANS_GROUPS, N_GROUPS):
                if rng.random() < fp_rate:
                    group_gate[g] = True

        stab = [rng.uniform(18.0, 28.0) for _ in range(N_ITEMS)]
        calque = [rng.uniform(0.02, 0.06) if opacity[i] == 0.0 else rng.uniform(0.06, 0.14) for i in range(N_ITEMS)]
        last_rev = [0] * N_ITEMS
        compressed = [mode != "atomic" and group_gate[g] for g in range(N_GROUPS)]
        total_sec = 0.0
        decomp = 0
        spot_catches = 0

        for day in range(1, HORIZON_DAYS + 1):
            if VACATION_START <= day <= VACATION_END:
                continue
            for g in range(N_GROUPS):
                members = list(range(g * GROUP_SIZE, (g + 1) * GROUP_SIZE))
                if not compressed[g]:
                    for i in members:
                        r = recall_prob(day - last_rev[i], stab[i])
                        if r < TARGET_R:
                            total_sec += t_atomic
                            if rng.random() < r:
                                stab[i] = min(220.0, stab[i] * 1.82)
                                calque[i] = max(0.01, calque[i] * 0.90)
                            else:
                                stab[i] = max(4.0, stab[i] * 0.55)
                                calque[i] = min(0.65, calque[i] + 0.03)
                            last_rev[i] = day
                    if mode == "gated" and group_gate[g] and min(stab[i] for i in members) >= 28.0 and max(calque[i] for i in members) < 0.05:
                        compressed[g] = True
                else:
                    rep = members[0]
                    r_s = recall_prob(day - last_rev[rep], stab[rep])
                    if r_s < TARGET_R:
                        total_sec += t_seed
                        ok_s = rng.random() < r_s
                        last_rev[rep] = day
                        if ok_s:
                            stab[rep] = min(220.0, stab[rep] * 1.88)
                            calque[rep] = max(0.01, calque[rep] * 0.90)
                            if group_is_trans[g]:
                                # Realistic noisy coupling (0.85, NOT deterministic 1.0)
                                for ch in members[1:]:
                                    if rng.random() < 0.85:
                                        stab[ch] = min(220.0, stab[ch] * 1.78)
                                        calque[ch] = max(0.01, calque[ch] * 0.92)
                                        last_rev[ch] = day
                            else:
                                # Misclassified opaque/semi-opaque: silent decay + calque creep
                                for ch in members[1:]:
                                    calque[ch] = min(0.65, calque[ch] + 0.015)
                        else:
                            stab[rep] = max(4.0, stab[rep] * 0.55)
                            calque[rep] = min(0.65, calque[rep] + 0.03)
                            if mode == "gated":
                                compressed[g] = False
                                decomp += 1

                        if spot_on and mode == "gated" and compressed[g] and rng.random() < 0.15:
                            total_sec += t_atomic * 0.85
                            ch = rng.choice(members[1:])
                            if rng.random() >= recall_prob(day - last_rev[ch], stab[ch]):
                                spot_catches += 1
                                compressed[g] = False
                                decomp += 1
                                stab[ch] = max(4.0, stab[ch] * 0.55)
                                last_rev[ch] = day
                                if not group_is_trans[g]:
                                    group_gate[g] = False

        def r365(i: int) -> float:
            return recall_prob(HORIZON_DAYS - last_rev[i], stab[i])

        return {
            "hours_yr": total_sec / 3600.0,
            "r_prod_trans": statistics.mean(r365(i) for i in range(N_TRANS)),
            "r_prod_semi": statistics.mean(r365(i) for i in range(N_TRANS, N_TRANS + N_SEMI)),
            "r_prod_opaque": statistics.mean(r365(i) for i in range(N_TRANS + N_SEMI, N_ITEMS)),
            "calque_err": statistics.mean(calque),
            "decompressions": float(decomp),
            "spot_catches": float(spot_catches),
        }

    def agg(mode: str, fp: float, spot: bool) -> dict[str, float]:
        runs = [sim_maintenance(s, mode, fp, spot) for s in seeds]
        return {
            "hours_yr": round(statistics.mean(r["hours_yr"] for r in runs), 3),
            "r_prod_trans": round(statistics.mean(r["r_prod_trans"] for r in runs), 4),
            "r_prod_semi": round(statistics.mean(r["r_prod_semi"] for r in runs), 4),
            "r_prod_opaque": round(statistics.mean(r["r_prod_opaque"] for r in runs), 4),
            "calque_err": round(statistics.mean(r["calque_err"] for r in runs), 4),
            "decompressions": round(statistics.mean(r["decompressions"] for r in runs), 2),
            "spot_catches": round(statistics.mean(r["spot_catches"] for r in runs), 2),
        }

    atomic = agg("atomic", 0.0, False)
    blind = agg("blind_ungated", 0.0, False)
    fp0 = agg("gated", 0.0, True)
    fp5_no_spot = agg("gated", 0.05, False)
    fp5_spot = agg("gated", 0.05, True)
    fp15_no_spot = agg("gated", 0.15, False)
    fp15_spot = agg("gated", 0.15, True)

    for label_d in (blind, fp0, fp5_no_spot, fp5_spot, fp15_no_spot, fp15_spot):
        label_d["hours_saved_vs_atomic_pct"] = round((1.0 - label_d["hours_yr"] / atomic["hours_yr"]) * 100.0, 2)
    return {
        "regime": "mature_b1_to_c1_365d_maintenance_m6",
        "atomic_no_compression": atomic,
        "blind_ungated_negative_control": blind,
        "gated_fp0_with_spot": fp0,
        "gated_fp5_no_spot": fp5_no_spot,
        "gated_fp5_with_spot": fp5_spot,
        "gated_fp15_no_spot": fp15_no_spot,
        "gated_fp15_with_spot": fp15_spot,
    }


def main() -> None:
    seeds = [2000 + i * 41 for i in range(M_SEEDS)]
    normal_res = run_l2_c1_cohort("normal_users", seeds)
    lazy_res = run_l2_c1_cohort("adversarial_lazy_translator_users", seeds)

    # VARK-null control
    vn = [simulate_l2_one_seed(s, "xiaoyang_l2_c1_c4", "normal_users", vark_label="none")["d365_r_prod_all"] for s in seeds]
    vr = [simulate_l2_one_seed(s, "xiaoyang_l2_c1_c4", "normal_users", vark_label=random.Random(s + 77).choice(["V", "A", "R", "K"]))["d365_r_prod_all"] for s in seeds]
    t_vark, p_vark = paired_ttest_approx(vr, vn)

    # L2-C1 oracle vs noisy & discontinuous dropout shock
    or_r = statistics.mean(simulate_l2_one_seed(s, "xiaoyang_l2_c1_c4", "normal_users", use_oracle_s=True)["d365_r_prod_all"] for s in seeds)
    ns_r = statistics.mean(vn)
    shock_runs = [simulate_l2_one_seed(s, "xiaoyang_l2_c1_c4", "adversarial_lazy_translator_users", discontinuous_dropout=True) for s in seeds]

    c2_res = run_l2_c2_dual_verifier(n_items=10000)
    c3_res = run_l2_c3_minority_l1(seeds)
    c4_res = run_l2_c4_ablation(seeds)

    results = {
        "meta": {
            "project": "LexiChunk L2 (Project #2) — Sprint-2 Frontier C1-C4",
            "spec": "docs/frontier/L2_AI_COADAPTIVE_CHUNKING_SPEC.md",
            "m_seeds": M_SEEDS,
            "horizon_days": HORIZON_DAYS,
            "n_items": N_ITEMS,
            "n_transparent": N_TRANS,
            "n_semi_opaque": N_SEMI,
            "n_opaque": N_OPAQUE,
            "vacation_gap_days": f"{VACATION_START}-{VACATION_END}",
            "disclaimer": "Synthetic longitudinal simulation bounds only; NOT empirical human RCT effect sizes.",
        },
        "l2_c1_normal_users": normal_res,
        "l2_c1_adversarial_lazy_users": lazy_res,
        "l2_c1_ablations": {
            "oracle_vs_noisy": {
                "oracle_d365_r_prod_mean": round(or_r, 4),
                "noisy_observable_d365_r_prod_mean": round(ns_r, 4),
                "gap_pp": round((or_r - ns_r) * 100.0, 2),
            },
            "discontinuous_dropout_shock_lazy": {
                "d365_r_prod_mean": round(statistics.mean(r["d365_r_prod_all"] for r in shock_runs), 4),
                "dropout_events_mean": round(statistics.mean(r["dropout_events"] for r in shock_runs), 2),
            },
        },
        "vark_null_control": {
            "none_d365_r_prod_mean": round(statistics.mean(vn), 4),
            "random_vark_d365_r_prod_mean": round(statistics.mean(vr), 4),
            "diff_pp": round((statistics.mean(vr) - statistics.mean(vn)) * 100.0, 4),
            "t_stat": round(t_vark, 4),
            "p_value": round(p_vark, 4),
        },
        "l2_c2_dual_verifier": c2_res,
        "l2_c3_minority_l1": c3_res,
        "l2_c4_collocation_seeds": c4_res,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("=== LexiChunk L2 Sprint-2 Frontier C1-C4 (M=15 x 365d) ===")
    for cname, cres in (("normal_users", normal_res), ("adversarial_lazy_users", lazy_res)):
        s = cres["summary"]
        pc = cres["paired_comparisons"]
        print(f"\n[L2-C1 {cname}]")
        for p in ("standard_ai_translator", "isolated_word_fsrs6", "static_chunk_fsrs6", "xiaoyang_l2_c1_c4"):
            print(
                f"  {p:24s}: R_rec={s[p]['d365_r_rec_mean']*100:5.2f}%  R_prod={s[p]['d365_r_prod_all_mean']*100:5.2f}%±{s[p]['d365_r_prod_all_std']*100:4.2f}%  "
                f"Xfer={s[p]['d365_xfer_mean']*100:5.2f}%  Calque={s[p]['d365_calque_err_mean']*100:5.2f}%  hrs={s[p]['hours_yr_mean']:5.2f}h  "
                f"off={s[p]['offload_events_mean']:6.1f}  drop={s[p]['dropout_events_mean']:4.1f}"
            )
        print(f"  delta R_prod vs Std-AI={pc['xy_vs_std_ai_r_prod_pp']:+.2f}pp (p={pc['xy_vs_std_ai_p']:.2e}) | vs Static-Chunk={pc['xy_vs_static_chunk_r_prod_pp']:+.2f}pp | hrs saved vs Static={pc['hours_saved_vs_static_chunk_pct']:+.2f}%")
    print(f"\n[VARK-null] diff={results['vark_null_control']['diff_pp']:+.4f}pp (p={p_vark:.4f})")
    print("\n[L2-C2 primary rho=0.35]", json.dumps(c2_res["primary_rho_035"], ensure_ascii=False))
    print("[L2-C2 dup rho=1.00]", json.dumps(c2_res["duplicate_verifier_rho_100"], ensure_ascii=False))
    print("[L2-C2 v1_only]", json.dumps(c2_res["v1_neural_only"], ensure_ascii=False))
    print("\n[L2-C3 hybrid_partial]", json.dumps(c3_res["hybrid_partial_ablation"], ensure_ascii=False))
    print("[L2-C3 shift_20pct]", json.dumps(c3_res["shift_20pct"], ensure_ascii=False))
    print("\n[L2-C4]", json.dumps(c4_res, ensure_ascii=False))
    print(f"\nSaved -> {OUT_PATH}")


if __name__ == "__main__":
    main()
