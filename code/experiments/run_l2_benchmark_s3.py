"""Use --corrected for single decay, a hard daily cap and equal P5 tax.
Without that flag, reproduce the historical double decay and nominal budget.

Historical design: Project #2 (LexiChunk L2) Sprint-3 Iso-Time Benchmark Runner: Xiaoyang-L2-v3 (M=15).

Implements approved Sprint-3 MUPS-v3 Pareto upgrade (`#127 [APPROVED]` w/ C1-C4)
on the historical simulator under a nominal 6.0h (720s/d x 30d) iso-time budget:
  - Phase-switched MUPS-v3 weights aligned with Pontryagin Maximum Principle
    (`t_switch* = 18.0d`, `#124`):
      * Phase I (u_i < 3 and day < 18):
          compositional: w_early_comp = (0.14, 0.24, 0.44, 0.18) -> guarantees PSER-Slot
          opaque idiom : w_early_idiom = (0.16, 0.42, 0.10, 0.32) -> Prod + NMPH
      * Phase II (u_i >= 3 or day >= 18):
          w_late = (0.16, 0.48, 0.12, 0.24) + C1 explicit high-calque override
          (d_calq >= 0.45 -> L2_P4_NMPH_MINIMAL_PAIR, a=0.45 <= 0.60).
  - Full-coverage domain-isolated active-deck pacing (C_comp=108, C_idiom=36,
    1-prod slot release decoupled from Prod-FSRS).
  - C3 explicit 4-day pre-blackout Horizon Surge (0-indexed days 26..29 = Days 27-30,
    2,880s total).
  - C4 strict +0.8s novel-slot tax deducted directly from remaining_sec (never via
    post_trial_rest_sec), MUPS-v3-FixedWeights-Only ablation, and Day-30 coverage X/240.

Output:
  - data/lab__l2_benchmark_s3.json
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, Callable

_THIS_DIR = Path(__file__).resolve().parent
_CODE_DIR = _THIS_DIR.parent
_REPO_ROOT = _CODE_DIR.parent
if str(_CODE_DIR) not in sys.path:
    sys.path.insert(0, str(_CODE_DIR))
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

from l2_sim.bilingual_world import (  # noqa: E402
    BilingualChunkWorld,
    ChunkType,
    L2InteractionMode,
    L2PublicObservation,
)
from run_l2_benchmark_s1 import (  # noqa: E402
    L2PolicyAction,
    XiaoyangL2CorePolicy,
    _BaseL2FSRS6Policy,
    _FixedModePolicy,
    _paired_wilcoxon_p,
    _summarize,
)
from run_l2_benchmark_s2 import (  # noqa: E402
    XiaoyangL2V2Policy,
    _sig,
    compute_exact_physical_ceiling,
)


class XiaoyangL2V3Policy(XiaoyangL2V2Policy):
    """Xiaoyang-L2-v3: Phase-Switched MUPS-v3 + Full-Coverage Domain Pacing + 4-Day Surge."""

    def __init__(
        self,
        name: str = "Xiaoyang-L2-v3 (+0.8sTax)",
        enable_phase_switch: bool = True,
        enable_c1_calque_override: bool = True,
        slot_piggyback_tax_sec: float = 0.8,
        c_comp: int = 108,
        c_idiom: int = 36,
        t_switch_day: int = 18,
        surge_days: int = 4,  # 0-indexed days 26..29 = Days 27-30 (exact 4 days, C3)
        train_days: int = 30,
    ) -> None:
        super().__init__(
            name=name,
            enable_mups=True,
            enable_deck_horizon=True,
            slot_piggyback_tax_sec=slot_piggyback_tax_sec,
            n_cap_global=240,
            c_comp=c_comp,
            c_idiom=c_idiom,
            train_days=train_days,
        )
        self.enable_phase_switch = enable_phase_switch
        self.enable_c1_calque_override = enable_c1_calque_override
        self.t_switch_day = t_switch_day
        self.surge_days = surge_days

    def _unfluent_counts(self) -> tuple[int, int, int]:
        """1-prod release (fluent_streak < 1) decoupled from Prod-FSRS for full 240/240 coverage."""
        comp_u, idiom_u, total_intro = 0, 0, 0
        for iid, st in self.states_v2.items():
            if not st.introduced:
                continue
            total_intro += 1
            if st.fluent_streak < 1:
                if self.meta[iid]["chunk_type"] == ChunkType.OPAQUE_IDIOM.value:
                    idiom_u += 1
                else:
                    comp_u += 1
        return comp_u, idiom_u, total_intro

    def _next_allowed_unseen(self) -> int | None:
        if not self.unseen:
            return None
        # Exact 4-day surge freeze: day >= 26 (0-indexed 26, 27, 28, 29 = Days 27-30, C3)
        if self.current_day >= (self.train_days - self.surge_days):
            return None
        comp_u, idiom_u, total_intro = self._unfluent_counts()
        if total_intro >= self.n_cap_global:
            return None
        for iid in self.unseen:
            is_id = self.meta[iid]["chunk_type"] == ChunkType.OPAQUE_IDIOM.value
            if is_id and idiom_u < self.c_idiom:
                return iid
            if (not is_id) and comp_u < self.c_comp:
                return iid
        return None

    def _pick_item_v2(self, t_days: float) -> tuple[int | None, bool]:
        in_surge = self.current_day >= (self.train_days - self.surge_days)
        if not in_surge and self.new_today < self.new_per_day:
            cand_new = self._next_allowed_unseen()
            if cand_new is not None:
                due_u = [i for i, s in self.states_v2.items() if s.introduced and s.due_day <= t_days and s.reviewed_today == 0]
                if not due_u or self.new_today < 12:
                    return cand_new, True

        if in_surge:
            pool = [i for i, s in self.states_v2.items() if s.introduced and s.reviewed_today == 0]
            if not pool:
                pool = [i for i, s in self.states_v2.items() if s.introduced]
            if not pool:
                return None, False
            pool.sort(key=lambda i: (self.states_v2[i].reviewed_today, -(t_days - self.states_v2[i].last_review) - 3.0 * self._coupled_d90_risk(i)))
            return pool[0], False

        due = [i for i, s in self.states_v2.items() if s.introduced and s.due_day <= t_days and s.reviewed_today == 0]
        if due:
            due.sort(key=lambda i: -self._coupled_d90_risk(i))
            return due[0], False

        cand_new = self._next_allowed_unseen()
        if cand_new is not None:
            return cand_new, True

        pool = [i for i, s in self.states_v2.items() if s.introduced and s.reviewed_today == 0]
        if not pool:
            pool = [i for i, s in self.states_v2.items() if s.introduced]
        if not pool:
            return None, False
        pool.sort(key=lambda i: (self.states_v2[i].reviewed_today, -self._coupled_d90_risk(i)))
        return pool[0], False

    def _select_mups_mode(self, iid: int, t_days: float, remaining_sec: float) -> L2PolicyAction:
        st = self.states_v2[iid]
        is_idiom = self.meta[iid]["chunk_type"] == ChunkType.OPAQUE_IDIOM.value

        d_rec = max(0.0, min(1.0, 1.0 - self._r_hat(iid, t_days)))
        rt_gate = _sig((2800.0 - st.prior_rt_ema) / 400.0)
        d_prod = max(0.0, min(1.0, 1.0 - st.p_prod_ema * rt_gate))
        if not is_idiom:
            d_flex = math.exp(-0.55 * max(0, st.unique_slots - 1))
        else:
            d_flex = 0.25 * math.exp(-0.40 * max(0, st.unique_slots - 1))
        d_calq = max(0.0, min(1.0, st.calq_ema))

        in_phase2 = (st.unique_slots >= 3) or (self.current_day >= self.t_switch_day)
        if not self.enable_phase_switch:
            w_rec, w_prod, w_flex, w_calq = 0.18, 0.40, 0.24, 0.18
        elif not in_phase2:
            if not is_idiom:
                w_rec, w_prod, w_flex, w_calq = 0.14, 0.24, 0.44, 0.18
            else:
                w_rec, w_prod, w_flex, w_calq = 0.16, 0.42, 0.10, 0.32
        else:
            w_rec, w_prod, w_flex, w_calq = 0.16, 0.48, 0.12, 0.24

        # C1 explicit high-calque override in Phase II (d_calq >= 0.45 -> NMPH a=0.45)
        if (
            self.enable_phase_switch
            and self.enable_c1_calque_override
            and in_phase2
            and d_calq >= 0.45
            and remaining_sec >= 16.5
        ):
            return L2PolicyAction(
                item_id=iid,
                mode=L2InteractionMode.L2_P4_NMPH_MINIMAL_PAIR,
                coactivation_a=0.45,
            )

        cands: list[tuple[float, L2PolicyAction]] = []
        if remaining_sec >= 15.5:
            u = w_rec * d_rec * 0.75 + w_prod * d_prod * 0.58 + w_flex * d_flex * 1.00 + w_calq * d_calq * 0.25
            cands.append((
                u / 15.0,
                L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P1_PSER_SLOT, slot_variant_id=st.slot_counter + 1),
            ))
        if (
            remaining_sec >= 19.0
            and st.asp_drills < 1
            and self._is_mature_for_asp(iid, t_days)
            and 0.42 <= d_calq <= 0.70
        ):
            u = w_rec * d_rec * 0.72 + w_prod * d_prod * 0.52 + w_flex * d_flex * 0.35 + w_calq * d_calq * 1.00
            cands.append((
                u / 18.5,
                L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P2_ASP_CALQUE_GATED, post_trial_rest_sec=4.0),
            ))
        if (not is_idiom) and st.cmtf_drills < 1 and remaining_sec >= 17.5:
            partner = self._pick_frame_partner(iid)
            if partner is not None:
                u = w_rec * d_rec * 1.00 + w_prod * d_prod * 0.45 + w_flex * d_flex * 0.78
                cands.append((
                    u / 17.0,
                    L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P3_CMTF_FRAME, partner_id=partner),
                ))
        if remaining_sec >= 16.5:
            u = w_rec * d_rec * 0.90 + w_prod * d_prod * 0.66 + w_flex * d_flex * 0.42 + w_calq * d_calq * 0.85
            cands.append((
                u / 16.0,
                L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P4_NMPH_MINIMAL_PAIR, coactivation_a=0.45),
            ))
        eff_p5_cost = 14.5 + self.slot_piggyback_tax_sec
        if remaining_sec >= eff_p5_cost + 0.5:
            u = w_rec * d_rec * 0.68 + w_prod * d_prod * 1.00 + w_flex * d_flex * 0.45 + w_calq * d_calq * 0.35
            cands.append((
                u / eff_p5_cost,
                L2PolicyAction(
                    item_id=iid,
                    mode=L2InteractionMode.L2_P5_PROD_RT_LADDER,
                    slot_variant_id=st.slot_counter + 1,
                    post_trial_rest_sec=0.0,
                ),
            ))
        if cands:
            cands.sort(key=lambda kv: -kv[0])
            return cands[0][1]
        return L2PolicyAction(item_id=iid, mode=L2InteractionMode.STATIC_CHUNK, slot_variant_id=0)


def _policy_factories_s3() -> list[tuple[str, Callable[[], _BaseL2FSRS6Policy]]]:
    return [
        ("Isolated-Word-FSRS6", lambda: _FixedModePolicy("Isolated-Word-FSRS6", L2InteractionMode.ISOLATED_FLASHCARD, 6.5, chunk_tokens=1)),
        ("Static-Chunk-FSRS6", lambda: _FixedModePolicy("Static-Chunk-FSRS6", L2InteractionMode.STATIC_CHUNK, 10.5, chunk_tokens=None)),
        ("Xiaoyang-L2-Core (S1)", lambda: XiaoyangL2CorePolicy()),
        ("Xiaoyang-L2-v2 (+0.8sTax)", lambda: XiaoyangL2V2Policy("Xiaoyang-L2-v2 (+0.8sTax)", enable_mups=True, enable_deck_horizon=True, slot_piggyback_tax_sec=0.8, n_cap_global=240)),
        ("MUPS-v3-FixedWeights-Only", lambda: XiaoyangL2V3Policy("MUPS-v3-FixedWeights-Only", enable_phase_switch=False, enable_c1_calque_override=False, slot_piggyback_tax_sec=0.8)),
        ("Xiaoyang-L2-v3 (+0.8sTax)", lambda: XiaoyangL2V3Policy("Xiaoyang-L2-v3 (+0.8sTax)", enable_phase_switch=True, enable_c1_calque_override=True, slot_piggyback_tax_sec=0.8)),
        ("ASP-Calque-Ungated", lambda: _FixedModePolicy("ASP-Calque-Ungated", L2InteractionMode.L2_P2_ASP_CALQUE_UNGATED, 15.5)),
        ("Overlong-Chunk-7tok", lambda: _FixedModePolicy("Overlong-Chunk-7tok", L2InteractionMode.OVERLONG_CHUNK_7TOK, 18.5, chunk_tokens=7)),
        ("SameScreen-Confusable-Colloc", lambda: _FixedModePolicy("SameScreen-Confusable-Colloc", L2InteractionMode.L2_P4_SAMESCREEN_CONFUSABLE, 15.0, chunk_tokens=6, coactivation_a=0.85)),
    ]


def _run_ep_s3(args: tuple[str, int, bool]) -> dict[str, Any]:
    pname, seed, corrected = args
    world = BilingualChunkWorld(seed=seed, legacy_double_decay=not corrected)
    policy = dict(_policy_factories_s3())[pname]()
    policy.reset(
        item_ids=world.item_ids,
        public_meta=world.get_public_metadata(),
        frame_graph=world.get_frame_graph(noisy=True),
        seed=seed * 37 + 11,
    )
    slot_tax = getattr(policy, "slot_piggyback_tax_sec", 0.0)
    daily_seconds = []
    reserve = 0.0
    if corrected:
        slot_tax = 0.8
        # Policies quote base costs. Hold back the maximum recognition
        # penalty, plus any missing allowance in the action threshold.
        reserve = 2.0
        if pname == "SameScreen-Confusable-Colloc":
            reserve += 3.6  # 6 tokens, threshold 15.0 vs true cost 18.6
        elif pname == "Xiaoyang-L2-Core (S1)":
            reserve += 0.3  # P5 costs 14.5 + 2 rest + 0.8 tax vs 17.0
    total_sec = 0.0
    modes: Counter[str] = Counter()
    ckpts: dict[int, dict[str, float]] = {}

    for day in range(90):
        if day < 30:
            policy.start_day(day)
            rem = 720.0
            t_now = float(day) + 0.75
            steps = 0
            while rem > 0.0 and steps < 400:
                act = policy.select_action(t_now, round(rem - reserve, 1) if corrected else rem)
                if act is None:
                    break
                res = world.interact(
                    item_id=act.item_id,
                    t_days=t_now,
                    mode=act.mode,
                    partner_id=act.partner_id,
                    chunk_tokens=act.chunk_tokens,
                    slot_variant_id=act.slot_variant_id,
                    coactivation_a=act.coactivation_a,
                    post_trial_rest_sec=act.post_trial_rest_sec,
                )
                extra_slot = slot_tax if (act.mode == L2InteractionMode.L2_P5_PROD_RT_LADDER and act.slot_variant_id > 0) else 0.0
                billed = res.time_cost_sec + extra_slot
                rem = round(rem - billed, 1) if corrected else rem - billed
                if corrected and rem < 0:
                    raise RuntimeError(f"Daily budget overrun: {pname}, {seed=}, {day=}, {rem=}")
                total_sec += billed
                t_now += billed / 86400.0
                modes[act.mode.value] += 1
                steps += 1
                obs = L2PublicObservation(
                    item_id=res.item_id,
                    recalled_rec=res.recalled_rec,
                    recalled_prod=res.recalled_prod,
                    rating=res.rating,
                    rt_ms=res.rt_ms,
                    time_cost_sec=billed,
                    calque_error=res.calque_error,
                    slot_variant_id=res.slot_variant_id,
                )
                policy.observe(t_now, act, obs)
            daily_seconds.append(round(720.0 - rem, 1))
        world.step_sleep(float(day) + 0.92, sleep_hours=7.5)
        eval_day = day + 1
        if eval_day in (30, 60, 90):
            ckpts[eval_day] = world.evaluate_all(float(eval_day))

    cov_d30 = sum(1 for st in policy.states.values() if st.introduced)
    return {
        "policy": pname,
        "seed": seed,
        "study_hours": round(total_sec / 3600.0, 4),
        "coverage_d30": cov_d30,
        "daily_seconds": daily_seconds,
        "mode_counts": dict(modes),
        "d30": ckpts[30],
        "d60": ckpts[60],
        "d90": ckpts[90],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Project #2 Sprint-3 L2 Benchmark (Xiaoyang-L2-v3)")
    parser.add_argument("--output-json", type=Path)
    parser.add_argument("--corrected", action="store_true",
                        help="Single decay, hard daily cap and uniform P5 slot surcharge")
    args = parser.parse_args()
    protocol = ("Corrected Sprint-3: single decay, hard 720s/day, uniform 0.8s P5 slot tax"
                if args.corrected else
                "Historical Sprint-3 replay: legacy double decay, nominal 720s/day (overruns possible)")
    print(protocol, flush=True)
    suffix = "_corrected" if args.corrected else ""
    out_path = args.output_json or _REPO_ROOT / "data" / f"lab__l2_benchmark_s3{suffix}.json"

    t0 = time.time()
    seeds = list(range(101, 116))  # M=15
    pnames = [p[0] for p in _policy_factories_s3()]
    max_workers = min(8, os.cpu_count() or 4)
    ceiling = compute_exact_physical_ceiling(seeds, legacy_double_decay=not args.corrected)

    ep_map: dict[str, list[dict[str, Any]]] = {}
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        for pn in pnames:
            eps = list(pool.map(_run_ep_s3, [(pn, s, args.corrected) for s in seeds]))
            ep_map[pn] = eps
            cov = sum(e["coverage_d30"] for e in eps) / len(eps)
            d30p = sum(e["d30"]["R_prod"] for e in eps) / len(eps) * 100
            d30x = sum(e["d30"]["Xfer"] for e in eps) / len(eps) * 100
            d30c = sum(e["d30"]["Calque_Err"] for e in eps) / len(eps) * 100
            d60p = sum(e["d60"]["R_prod"] for e in eps) / len(eps) * 100
            d60x = sum(e["d60"]["Xfer"] for e in eps) / len(eps) * 100
            d90p = sum(e["d90"]["R_prod"] for e in eps) / len(eps) * 100
            d90x = sum(e["d90"]["Xfer"] for e in eps) / len(eps) * 100
            p4_cnt = sum(e["mode_counts"].get("l2_p4_nmph_minimal_pair", 0) for e in eps) / len(eps)
            print(f"  {pn:28s} | cov={cov:5.1f}/240 | D30 P={d30p:5.1f} X={d30x:5.1f} C={d30c:4.1f} | D60 P={d60p:5.1f} X={d60x:4.1f} | D90 P={d90p:4.2f} X={d90x:4.1f} | P4={p4_cnt:5.1f}", flush=True)

    ref_s1 = ep_map["Xiaoyang-L2-Core (S1)"]
    ref_v2 = ep_map["Xiaoyang-L2-v2 (+0.8sTax)"]
    summary: dict[str, Any] = {}
    for idx_p, pn in enumerate(pnames):
        eps = ep_map[pn]
        all_modes = sorted({m for e in eps for m in e["mode_counts"]})
        ps: dict[str, Any] = {
            "study_hours": _summarize([e["study_hours"] for e in eps], 402600 + idx_p),
            "coverage_d30": _summarize([float(e["coverage_d30"]) for e in eps], 402700 + idx_p),
            "mean_mode_counts": {m: round(sum(e["mode_counts"].get(m, 0) for e in eps) / len(eps), 1) for m in all_modes},
        }
        for dk in ("d30", "d60", "d90"):
            ps[dk] = {
                m: _summarize([e[dk][m] for e in eps], 402800 + idx_p * 10 + mi)
                for mi, m in enumerate(("R_rec", "R_prod", "Xfer", "Calque_Err", "Idiom_R_prod", "Colloc_Xfer"))
            }
        ps["vs_S1_Core"] = {
            dk: {
                m: {
                    "diff_pp": round((ps[dk][m]["mean"] - sum(e[dk][m] for e in ref_s1) / len(ref_s1)) * 100.0, 2),
                    "wilcoxon_p": round(_paired_wilcoxon_p([e[dk][m] for e in eps], [e[dk][m] for e in ref_s1]), 5),
                }
                for m in ("R_rec", "R_prod", "Xfer", "Calque_Err")
            }
            for dk in ("d30", "d60", "d90")
        }
        ps["vs_S2_v2"] = {
            dk: {
                m: {
                    "diff_pp": round((ps[dk][m]["mean"] - sum(e[dk][m] for e in ref_v2) / len(ref_v2)) * 100.0, 2),
                    "wilcoxon_p": round(_paired_wilcoxon_p([e[dk][m] for e in eps], [e[dk][m] for e in ref_v2]), 5),
                }
                for m in ("R_rec", "R_prod", "Xfer", "Calque_Err")
            }
            for dk in ("d30", "d60", "d90")
        }
        summary[pn] = ps

    out = {
        "config": {
            "protocol": protocol,
            "conditions_enforced": [
                "C1 (explicit Phase-II high-calque override d_calq>=0.45 -> P4_NMPH + exact P4 counts logged)",
                "C3 (exact 4-day pre-blackout surge: 0-indexed days 26..29 = Days 27-30, 2,880s)",
                "C4 (+0.8s direct slot tax billed, MUPS-v3-FixedWeights-Only ablation, Day-30 coverage X/240)",
            ],
            "seeds": seeds,
        },
        "exact_physical_ceiling_30d_plus_60d_blackout": ceiling,
        "summary": summary,
        "runtime_sec": round(time.time() - t0, 2),
    }
    if args.corrected:
        out["episodes"] = ep_map
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"[Done] Wrote {out_path} in {out['runtime_sec']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
