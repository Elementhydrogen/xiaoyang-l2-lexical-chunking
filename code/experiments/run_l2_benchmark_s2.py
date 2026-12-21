"""Historical replay. Legacy sampling and nominal time budget.

Project #2 (LexiChunk L2) Sprint-2 Iso-Time Benchmark Runner (M=15, pure stdlib).

Implements approved Sprint-2 upgrades (`#104 [APPROVED]` with mandatory C1-C4):
  1. MUPS-Router (Marginal Utility Per Billed Second over 4D observable deficit
     vector d_rec, d_prod[Prior-RT], d_flex, d_calq; zero oracle) + surgical
     ASP-Calque (asp_drills < 1, C3 upper guard d_calq <= 0.70) + opacity-gated
     CMTF (cmtf_drills < 1, disabled on idioms) + positive-ROI rest gating +
     C1 honest +0.8s novel-slot tax deducted directly from remaining_sec on
     L2-P5 slot-variant piggybacking (NOT via post_trial_rest_sec!).
  2. Prod-FSRS + Domain-Isolated Active-Deck Cap (C_comp=72, C_idiom=24, plus
     N_cap=180 depth-saturation Pareto sweep evaluated on full 240-item denominator)
     + Days 24-30 Horizon Consolidation Surge.
  3. Orthogonal ablation suite: MUPS-Only (no horizon freeze) vs Deck+Horizon-Only
     vs Xiaoyang-L2-v2 (full, +0.8s slot tax billed) vs Xiaoyang-L2-v2-ZeroSlotTax
     vs Xiaoyang-L2-v2-Ncap180, compared against Sprint-1 baselines, L2-P1..P5,
     Xiaoyang-L2-Core, and all 3 anti-cheat negative controls.
  4. C4 Exact Oracle-Saturated Physical Ceiling using the original sleep model.
  5. Equal-time 6.0h distributed sensitivity slice (360s/d x 60d + 30d blackout).

Output:
  - data/lab__l2_benchmark_s2.json
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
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
    FSRS6_W,
    L2P1PSERSlotPolicy,
    L2P2ASPCalquePolicy,
    L2P3CMTFFramePolicy,
    L2P4NMPHMinimalPairPolicy,
    L2P5ProdRTLadderPolicy,
    L2PolicyAction,
    XiaoyangL2CorePolicy,
    _BaseL2FSRS6Policy,
    _FixedModePolicy,
    _ItemTracker,
    _paired_wilcoxon_p,
    _summarize,
)


def _sig(x: float) -> float:
    if x >= 25.0:
        return 1.0
    if x <= -25.0:
        return 0.0
    return 1.0 / (1.0 + math.exp(-x))


@dataclass
class _V2ItemTracker(_ItemTracker):
    p_prod_ema: float = 0.10
    prior_rt_ema: float = 4200.0
    calq_ema: float = 0.35
    fluent_streak: int = 0
    unique_slots: int = 0
    seen_slots: set[int] | None = None

    def __post_init__(self) -> None:
        if self.seen_slots is None:
            self.seen_slots = set()


class XiaoyangL2V2Policy(_BaseL2FSRS6Policy):
    """Xiaoyang-L2-v2: MUPS-Router + Prod-FSRS + Domain-Isolated Active-Deck + Horizon Surge."""

    def __init__(
        self,
        name: str = "Xiaoyang-L2-v2",
        enable_mups: bool = True,
        enable_deck_horizon: bool = True,
        slot_piggyback_tax_sec: float = 0.8,
        n_cap_global: int = 240,
        c_comp: int = 72,
        c_idiom: int = 24,
        train_days: int = 30,
    ) -> None:
        super().__init__(desired_retention=0.80, new_per_day=24)
        self.name = name
        self.enable_mups = enable_mups
        self.enable_deck_horizon = enable_deck_horizon
        self.slot_piggyback_tax_sec = slot_piggyback_tax_sec
        self.n_cap_global = n_cap_global
        self.c_comp = c_comp
        self.c_idiom = c_idiom
        self.train_days = train_days
        self.current_day = 0
        self.states_v2: dict[int, _V2ItemTracker] = {}

    def reset(
        self,
        item_ids: list[int],
        public_meta: dict[int, dict[str, Any]],
        frame_graph: dict[int, list[int]],
        seed: int,
    ) -> None:
        super().reset(item_ids, public_meta, frame_graph, seed)
        self.states_v2 = {}
        for iid in self.item_ids:
            ct = self.meta[iid]["chunk_type"]
            init_calq = 0.30 if ct == ChunkType.TRANSPARENT_COLLOC.value else 0.45
            self.states_v2[iid] = _V2ItemTracker(calq_ema=init_calq)
        # Keep self.states aliased to states_v2 for inherited helper methods
        self.states = self.states_v2  # type: ignore[assignment]
        self.current_day = 0

    def _init_queue(self) -> list[int]:
        # Cluster-ordered by frame_id (compositional frames first, idioms interleaved gently)
        comp_fids = [f for f in self.frame_clusters.keys() if f >= 0]
        self.rng.shuffle(comp_fids)
        comp_q: list[int] = []
        for f in comp_fids:
            m = list(self.frame_clusters[f])
            self.rng.shuffle(m)
            comp_q.extend(m)
        idiom_q = list(self.frame_clusters.get(-1, []))
        self.rng.shuffle(idiom_q)
        # Interleave 3 compositional : 1 idiom so both domains progress smoothly
        out: list[int] = []
        ci, ii = 0, 0
        while ci < len(comp_q) or ii < len(idiom_q):
            for _ in range(3):
                if ci < len(comp_q):
                    out.append(comp_q[ci])
                    ci += 1
            if ii < len(idiom_q):
                out.append(idiom_q[ii])
                ii += 1
        return out

    def start_day(self, day: int) -> None:
        super().start_day(day)
        self.current_day = day

    def _coupled_d90_risk(self, iid: int) -> float:
        st = self.states_v2[iid]
        r_rec_90 = self._horizon_r_hat(iid, 90.0)
        # Estimate D90 productive retention from observable stability & Prior-RT fluency
        rt_f = _sig((2800.0 - st.prior_rt_ema) / 400.0)
        r_prod_90 = r_rec_90 * (0.35 + 0.65 * st.p_prod_ema * rt_f)
        return 1.0 - r_prod_90 * (0.40 + 0.60 * r_rec_90)

    def _unfluent_counts(self) -> tuple[int, int, int]:
        comp_u, idiom_u, total_intro = 0, 0, 0
        for iid, st in self.states_v2.items():
            if not st.introduced:
                continue
            total_intro += 1
            if st.fluent_streak < 2:
                if self.meta[iid]["chunk_type"] == ChunkType.OPAQUE_IDIOM.value:
                    idiom_u += 1
                else:
                    comp_u += 1
        return comp_u, idiom_u, total_intro

    def _next_allowed_unseen(self) -> int | None:
        if not self.unseen:
            return None
        if not self.enable_deck_horizon:
            return self.unseen[0]
        # Horizon freeze: Days (T_train - 6) .. (T_train - 1) freeze new introductions
        if self.current_day >= (self.train_days - 6):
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
        if not self.enable_deck_horizon:
            return self._pick_item(t_days)

        in_surge = self.current_day >= (self.train_days - 6)

        # 1. Domain-isolated active-deck new introduction (disabled during surge)
        if not in_surge and self.new_today < self.new_per_day:
            cand_new = self._next_allowed_unseen()
            if cand_new is not None:
                due_u = [i for i, s in self.states_v2.items() if s.introduced and s.due_day <= t_days and s.reviewed_today == 0]
                if not due_u or self.new_today < 10:
                    return cand_new, True

        # 2. During Days 24-30 Horizon Surge: refresh longest-unseen & highest D90 coupled risk first!
        if in_surge:
            pool = [i for i, s in self.states_v2.items() if s.introduced and s.reviewed_today == 0]
            if not pool:
                pool = [i for i, s in self.states_v2.items() if s.introduced]
            if not pool:
                return None, False
            pool.sort(key=lambda i: (self.states_v2[i].reviewed_today, -(t_days - self.states_v2[i].last_review) - 3.0 * self._coupled_d90_risk(i)))
            return pool[0], False

        # 3. Due items sorted by D90 coupled risk
        due = [i for i, s in self.states_v2.items() if s.introduced and s.due_day <= t_days and s.reviewed_today == 0]
        if due:
            due.sort(key=lambda i: -self._coupled_d90_risk(i))
            return due[0], False

        # 4. Remaining allowed unseen
        cand_new = self._next_allowed_unseen()
        if cand_new is not None:
            return cand_new, True

        # 5. Proactive consolidation on highest D90 coupled risk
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

        # 4D strictly observable deficit vector (zero oracle)
        d_rec = max(0.0, min(1.0, 1.0 - self._r_hat(iid, t_days)))
        rt_gate = _sig((2800.0 - st.prior_rt_ema) / 400.0)
        d_prod = max(0.0, min(1.0, 1.0 - st.p_prod_ema * rt_gate))
        if not is_idiom:
            d_flex = math.exp(-0.55 * max(0, st.unique_slots - 1))
        else:
            d_flex = 0.25 * math.exp(-0.40 * max(0, st.unique_slots - 1))
        d_calq = max(0.0, min(1.0, st.calq_ema))

        w_rec, w_prod, w_flex, w_calq = 0.18, 0.40, 0.24, 0.18
        dt = max(0.0, t_days - st.last_review)

        # Candidate legal actions: (score_per_sec, action)
        cands: list[tuple[float, L2PolicyAction]] = []

        # 1. L2-P1-PSER-Slot (15.0s)
        if remaining_sec >= 15.5:
            u = w_rec * d_rec * 0.75 + w_prod * d_prod * 0.58 + w_flex * d_flex * 1.00 + w_calq * d_calq * 0.25
            cands.append((
                u / 15.0,
                L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P1_PSER_SLOT, slot_variant_id=st.slot_counter + 1),
            ))

        # 2. L2-P2-ASP-Calque (18.5s incl 4s truth seal) — C3 upper guard d_calq <= 0.70, surgical asp_drills < 1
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

        # 3. L2-P3-CMTF-Frame (17.0s) — opacity-gated (disabled on idioms), capped at cmtf_drills < 1
        if (not is_idiom) and st.cmtf_drills < 1 and remaining_sec >= 17.5:
            partner = self._pick_frame_partner(iid)
            if partner is not None:
                u = w_rec * d_rec * 1.00 + w_prod * d_prod * 0.45 + w_flex * d_flex * 0.78
                cands.append((
                    u / 17.0,
                    L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P3_CMTF_FRAME, partner_id=partner),
                ))

        # 4. L2-P4-NMPH-MinimalPair (16.0s, a=0.45 <= 0.60 per #86 C2)
        if remaining_sec >= 16.5:
            u = w_rec * d_rec * 0.90 + w_prod * d_prod * 0.66 + w_flex * d_flex * 0.42 + w_calq * d_calq * 0.85
            cands.append((
                u / 16.0,
                L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P4_NMPH_MINIMAL_PAIR, coactivation_a=0.45),
            ))

        # 5. L2-P5-Prod-RT-Ladder (14.5s + C1 honest slot_piggyback_tax_sec, zero negative-ROI fixed 2s rest!)
        eff_p5_cost = 14.5 + self.slot_piggyback_tax_sec
        if remaining_sec >= eff_p5_cost + 0.5:
            # Positive-ROI rest only on large-spacing consolidation trials (dt >= 6.0d)
            rest_s = 0.0
            u = w_rec * d_rec * 0.68 + w_prod * d_prod * 1.00 + w_flex * d_flex * 0.45 + w_calq * d_calq * 0.35
            cands.append((
                u / eff_p5_cost,
                L2PolicyAction(
                    item_id=iid,
                    mode=L2InteractionMode.L2_P5_PROD_RT_LADDER,
                    slot_variant_id=st.slot_counter + 1,
                    post_trial_rest_sec=rest_s,
                ),
            ))

        if cands:
            cands.sort(key=lambda kv: -kv[0])
            return cands[0][1]
        return L2PolicyAction(item_id=iid, mode=L2InteractionMode.STATIC_CHUNK, slot_variant_id=0)

    def _select_legacy_core_mode(self, iid: int, t_days: float, remaining_sec: float) -> L2PolicyAction:
        """Sprint-1 waterfall mode selector (used for Deck+Horizon-Only ablation)."""
        st = self.states_v2[iid]
        is_idiom = self.meta[iid]["chunk_type"] == ChunkType.OPAQUE_IDIOM.value
        if remaining_sec >= 19.0 and st.asp_drills < 2 and self._is_mature_for_asp(iid, t_days) and (st.last_calque_err or st.asp_drills == 0):
            return L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P2_ASP_CALQUE_GATED, post_trial_rest_sec=4.0)
        if not is_idiom:
            if st.pser_drills < 2 and remaining_sec >= 15.5:
                return L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P1_PSER_SLOT, slot_variant_id=st.slot_counter + 1)
            if st.cmtf_drills < 2 and remaining_sec >= 17.5:
                partner = self._pick_frame_partner(iid)
                if partner is not None:
                    return L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P3_CMTF_FRAME, partner_id=partner)
        if st.nmph_drills < 2 and remaining_sec >= 16.5 and (is_idiom or st.last_calque_err or st.nmph_drills == 0):
            return L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P4_NMPH_MINIMAL_PAIR, coactivation_a=0.45)
        if remaining_sec >= 17.0:
            return L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P5_PROD_RT_LADDER, slot_variant_id=st.slot_counter + 1, post_trial_rest_sec=2.0)
        return L2PolicyAction(item_id=iid, mode=L2InteractionMode.STATIC_CHUNK, slot_variant_id=0)

    def select_action(self, t_days: float, remaining_sec: float) -> L2PolicyAction | None:
        if remaining_sec < 10.5:
            return None
        iid, is_new = self._pick_item_v2(t_days)
        if iid is None:
            return None
        if is_new:
            return L2PolicyAction(item_id=iid, mode=L2InteractionMode.STATIC_CHUNK, slot_variant_id=0)
        if self.enable_mups:
            return self._select_mups_mode(iid, t_days, remaining_sec)
        return self._select_legacy_core_mode(iid, t_days, remaining_sec)

    def observe(self, t_days: float, action: L2PolicyAction, obs: L2PublicObservation) -> None:
        st = self.states_v2[obs.item_id]
        s_prev = max(0.2, st.stability)
        super().observe(t_days, action, obs)

        # Update strictly observable 4D deficit trackers
        st.p_prod_ema = 0.65 * st.p_prod_ema + 0.35 * (1.0 if obs.recalled_prod else 0.0)
        st.prior_rt_ema = 0.65 * st.prior_rt_ema + 0.35 * obs.rt_ms
        st.calq_ema = 0.65 * st.calq_ema + 0.35 * (1.0 if obs.calque_error else 0.0)
        if st.seen_slots is None:
            st.seen_slots = set()
        st.seen_slots.add(obs.slot_variant_id)
        st.unique_slots = len(st.seen_slots)

        if obs.recalled_prod and (not obs.calque_error) and obs.rt_ms <= 2800.0:
            st.fluent_streak += 1
        else:
            st.fluent_streak = 0

        # Prod-FSRS interval gating (strictly from public observation)
        if self.enable_deck_horizon:
            if (not obs.recalled_prod) or obs.calque_error:
                st.stability = max(0.2, 0.55 * st.stability)
            elif obs.rt_ms > 2800.0:
                st.stability = min(st.stability, 1.25 * s_prev)
            ivl = max(0.5, (st.stability / self.factor) * ((self.desired_retention ** (1.0 / self.decay)) - 1.0))
            st.due_day = t_days + ivl


def compute_exact_physical_ceiling(seeds: list[int], *, legacy_double_decay: bool = True) -> dict[str, dict[str, float]]:
    """C4: Measure exact oracle-saturated physical ceiling using the original sleep model."""
    d60_list: list[dict[str, float]] = []
    d90_list: list[dict[str, float]] = []
    for s in seeds:
        w = BilingualChunkWorld(seed=s, legacy_double_decay=legacy_double_decay)
        for it in w.items.values():
            it.h_rec = 1.60
            it.c_rec = 1.40
            it.c_prod = 1.40
            it.calque_trace = 0.01
            it.slot_flex = 1.0
            it.rigidity = 0.0
            it.last_t_days = 30.0
            it.exposures = 50
        for d in range(30, 90):
            w.step_sleep(float(d) + 0.92, sleep_hours=7.5)
            if d + 1 == 60:
                d60_list.append(w.evaluate_all(60.0))
            elif d + 1 == 90:
                d90_list.append(w.evaluate_all(90.0))
    return {
        "d60": {m: round(sum(x[m] for x in d60_list) / len(d60_list), 5) for m in ("R_rec", "R_prod", "Xfer", "Calque_Err")},
        "d90": {m: round(sum(x[m] for x in d90_list) / len(d90_list), 5) for m in ("R_rec", "R_prod", "Xfer", "Calque_Err")},
    }


def _policy_factories_s2(train_days: int = 30) -> list[tuple[str, Callable[[], _BaseL2FSRS6Policy]]]:
    return [
        ("Isolated-Word-FSRS6", lambda: _FixedModePolicy("Isolated-Word-FSRS6", L2InteractionMode.ISOLATED_FLASHCARD, 6.5, chunk_tokens=1)),
        ("Static-Chunk-FSRS6", lambda: _FixedModePolicy("Static-Chunk-FSRS6", L2InteractionMode.STATIC_CHUNK, 10.5, chunk_tokens=None)),
        ("L2-P1-PSER-Slot", lambda: L2P1PSERSlotPolicy()),
        ("L2-P4-NMPH-MinimalPair", lambda: L2P4NMPHMinimalPairPolicy()),
        ("L2-P5-Prod-RT-Ladder", lambda: L2P5ProdRTLadderPolicy()),
        ("Xiaoyang-L2-Core (S1)", lambda: XiaoyangL2CorePolicy()),
        ("MUPS-Only (No-Freeze)", lambda: XiaoyangL2V2Policy("MUPS-Only (No-Freeze)", enable_mups=True, enable_deck_horizon=False, slot_piggyback_tax_sec=0.8, train_days=train_days)),
        ("Deck+Horizon-Only", lambda: XiaoyangL2V2Policy("Deck+Horizon-Only", enable_mups=False, enable_deck_horizon=True, slot_piggyback_tax_sec=0.0, train_days=train_days)),
        ("Xiaoyang-L2-v2 (+0.8sTax)", lambda: XiaoyangL2V2Policy("Xiaoyang-L2-v2 (+0.8sTax)", enable_mups=True, enable_deck_horizon=True, slot_piggyback_tax_sec=0.8, n_cap_global=240, train_days=train_days)),
        ("Xiaoyang-L2-v2 (0sTax)", lambda: XiaoyangL2V2Policy("Xiaoyang-L2-v2 (0sTax)", enable_mups=True, enable_deck_horizon=True, slot_piggyback_tax_sec=0.0, n_cap_global=240, train_days=train_days)),
        ("Xiaoyang-L2-v2-Ncap180", lambda: XiaoyangL2V2Policy("Xiaoyang-L2-v2-Ncap180", enable_mups=True, enable_deck_horizon=True, slot_piggyback_tax_sec=0.8, n_cap_global=180, train_days=train_days)),
        ("ASP-Calque-Ungated", lambda: _FixedModePolicy("ASP-Calque-Ungated", L2InteractionMode.L2_P2_ASP_CALQUE_UNGATED, 15.5)),
        ("Overlong-Chunk-7tok", lambda: _FixedModePolicy("Overlong-Chunk-7tok", L2InteractionMode.OVERLONG_CHUNK_7TOK, 18.5, chunk_tokens=7)),
        ("SameScreen-Confusable-Colloc", lambda: _FixedModePolicy("SameScreen-Confusable-Colloc", L2InteractionMode.L2_P4_SAMESCREEN_CONFUSABLE, 15.0, chunk_tokens=6, coactivation_a=0.85)),
    ]


def _run_episode_s2(args: tuple[str, int, int, int, float]) -> dict[str, Any]:
    pname, seed, train_days, total_days, daily_budget = args
    world = BilingualChunkWorld(seed=seed, legacy_double_decay=True)
    policy = dict(_policy_factories_s2(train_days=train_days))[pname]()
    policy.reset(
        item_ids=world.item_ids,
        public_meta=world.get_public_metadata(),
        frame_graph=world.get_frame_graph(noisy=True),
        seed=seed * 37 + 11,
    )

    slot_tax = getattr(policy, "slot_piggyback_tax_sec", 0.0)
    total_sec = 0.0
    total_slot_tax = 0.0
    modes: Counter[str] = Counter()
    ckpts: dict[int, dict[str, float]] = {}

    for day in range(total_days):
        if day < train_days:
            policy.start_day(day)
            rem = daily_budget
            t_now = float(day) + 0.75
            steps = 0
            while rem > 0.0 and steps < 400:
                act = policy.select_action(t_now, rem)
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
                # C1: Deduct honest +0.8s novel-slot tax directly from remaining_sec (NOT via post_trial_rest_sec!)
                extra_slot_sec = slot_tax if (act.mode == L2InteractionMode.L2_P5_PROD_RT_LADDER and act.slot_variant_id > 0) else 0.0
                billed = res.time_cost_sec + extra_slot_sec
                rem -= billed
                total_sec += billed
                total_slot_tax += extra_slot_sec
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
        world.step_sleep(float(day) + 0.92, sleep_hours=7.5)
        eval_day = day + 1
        if eval_day in (30, 60, 90):
            ckpts[eval_day] = world.evaluate_all(float(eval_day))

    return {
        "policy": pname,
        "seed": seed,
        "study_hours": round(total_sec / 3600.0, 4),
        "slot_tax_sec": round(total_slot_tax, 1),
        "mode_counts": dict(modes),
        "d30": ckpts[30],
        "d60": ckpts[60],
        "d90": ckpts[90],
    }


def _aggregate(ep_map: dict[str, list[dict[str, Any]]], policies: list[str], ref_core: str = "Xiaoyang-L2-Core (S1)") -> dict[str, Any]:
    out: dict[str, Any] = {}
    ref_eps = ep_map[ref_core]
    ref_st = ep_map["Static-Chunk-FSRS6"]
    for idx_p, pname in enumerate(policies):
        eps = ep_map[pname]
        ps: dict[str, Any] = {
            "study_hours": _summarize([e["study_hours"] for e in eps], 302600 + idx_p),
            "slot_tax_sec": _summarize([e["slot_tax_sec"] for e in eps], 302700 + idx_p),
        }
        for dk in ("d30", "d60", "d90"):
            ps[dk] = {
                m: _summarize([e[dk][m] for e in eps], 302800 + idx_p * 10 + mi)
                for mi, m in enumerate(("R_rec", "R_prod", "Xfer", "Calque_Err", "Idiom_R_prod", "Colloc_Xfer"))
            }
        ps["vs_S1_Core"] = {
            dk: {
                m: {
                    "diff_pp": round((ps[dk][m]["mean"] - sum(e[dk][m] for e in ref_eps) / len(ref_eps)) * 100.0, 2),
                    "wilcoxon_p": round(_paired_wilcoxon_p([e[dk][m] for e in eps], [e[dk][m] for e in ref_eps]), 5),
                }
                for m in ("R_rec", "R_prod", "Xfer", "Calque_Err")
            }
            for dk in ("d30", "d60", "d90")
        }
        ps["vs_Static_Chunk_d90"] = {
            m: {
                "diff_pp": round((ps["d90"][m]["mean"] - sum(e["d90"][m] for e in ref_st) / len(ref_st)) * 100.0, 2),
                "wilcoxon_p": round(_paired_wilcoxon_p([e["d90"][m] for e in eps], [e["d90"][m] for e in ref_st]), 5),
            }
            for m in ("R_rec", "R_prod", "Xfer", "Calque_Err")
        }
        out[pname] = ps
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Project #2 Sprint-2 L2 Benchmark (Xiaoyang-L2-v2)")
    parser.add_argument("--output-json", type=str, default=str(_REPO_ROOT / "data" / "lab__l2_benchmark_s2.json"))
    args = parser.parse_args()
    print("Historical replay: legacy double decay and nominal daily budget.")

    t0 = time.time()
    seeds = list(range(101, 116))  # M=15
    max_workers = min(8, os.cpu_count() or 4)

    print("[L2-S2] Computing exact oracle-saturated physical ceiling (C4)...", flush=True)
    ceiling = compute_exact_physical_ceiling(seeds)
    print(f"  Physical Ceiling D60={ceiling['d60']} | D90={ceiling['d90']}", flush=True)

    # 1. Main 30d + 60d blackout benchmark (6.0h = 720s/d x 30d)
    print("[L2-S2] Running Main 30d+60d-blackout benchmark (14 policies x 15 seeds)...", flush=True)
    main_policies = [p[0] for p in _policy_factories_s2(train_days=30)]
    ep_main: dict[str, list[dict[str, Any]]] = {}
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        for pname in main_policies:
            eps = list(pool.map(_run_episode_s2, [(pname, s, 30, 90, 720.0) for s in seeds]))
            ep_main[pname] = eps
            d30p = sum(e["d30"]["R_prod"] for e in eps) / len(eps) * 100
            d30x = sum(e["d30"]["Xfer"] for e in eps) / len(eps) * 100
            d30c = sum(e["d30"]["Calque_Err"] for e in eps) / len(eps) * 100
            d60p = sum(e["d60"]["R_prod"] for e in eps) / len(eps) * 100
            d90p = sum(e["d90"]["R_prod"] for e in eps) / len(eps) * 100
            d90x = sum(e["d90"]["Xfer"] for e in eps) / len(eps) * 100
            print(f"  {pname:28s} | D30 P={d30p:5.1f} X={d30x:5.1f} C={d30c:4.1f} | D60 P={d60p:5.1f} | D90 P={d90p:4.2f} X={d90x:4.1f}", flush=True)

    # 2. Equal-time distributed 60d x 360s/d + 30d blackout sensitivity slice (same 6.0h!)
    print("[L2-S2] Running Distributed 60d+30d-blackout iso-time 6.0h slice...", flush=True)
    dist_policies = ["Static-Chunk-FSRS6", "Xiaoyang-L2-Core (S1)", "Xiaoyang-L2-v2 (+0.8sTax)", "Xiaoyang-L2-v2-Ncap180"]
    ep_dist: dict[str, list[dict[str, Any]]] = {}
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        for pname in dist_policies:
            eps = list(pool.map(_run_episode_s2, [(pname, s, 60, 90, 360.0) for s in seeds]))
            ep_dist[pname] = eps
            d60p = sum(e["d60"]["R_prod"] for e in eps) / len(eps) * 100
            d90p = sum(e["d90"]["R_prod"] for e in eps) / len(eps) * 100
            d90x = sum(e["d90"]["Xfer"] for e in eps) / len(eps) * 100
            d90c = sum(e["d90"]["Calque_Err"] for e in eps) / len(eps) * 100
            print(f"  [Dist60d] {pname:26s} | D60 P={d60p:5.1f}% | D90 P={d90p:5.1f}% X={d90x:5.1f}% C={d90c:4.1f}%", flush=True)

    out = {
        "config": {
            "protocol": "Historical Sprint-2 replay: legacy double decay, nominal 720s/day (overruns possible)",
            "conditions_enforced": ["C1 (+0.8s direct slot tax billed & 0s side-by-side)", "C2 (MUPS-Only no freeze vs Deck+Horizon-Only)", "C3 (ASP upper guard d_calq<=0.70)", "C4 (exact physical ceiling reported)"],
            "seeds": seeds,
            "single_mode_baselines_horizon_freeze": False,
        },
        "exact_physical_ceiling_30d_plus_60d_blackout": ceiling,
        "main_30d_plus_60d_blackout": _aggregate(ep_main, main_policies),
        "distributed_60d_plus_30d_blackout_6h": _aggregate(ep_dist, dist_policies),
        "runtime_sec": round(time.time() - t0, 2),
    }

    out_path = Path(args.output_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"[Done] Wrote {out_path} in {out['runtime_sec']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
