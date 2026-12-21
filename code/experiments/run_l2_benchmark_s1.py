"""Historical replay. Legacy sampling and nominal time budget.

Sprint-1 Iso-Time-Budget L2 Chunking Benchmark Runner (M=15 seeds, pure stdlib).

Evaluates 12 policies on BilingualChunkWorld (180 framed L2 words/collocations +
60 opaque idioms = 240 units; 6.0h nominal budget = 720s/day x 30 days,
zero study Days 30->90; 100% reading/production/rest time billing; strictly
sanitized L2PublicObservation with zero latent state leakage):

Baselines (3):
  - Isolated-Word-FSRS6
  - Naive-Whole-Sentence-FSRS6
  - Static-Chunk-FSRS6

Individual L2 Paradigms (5):
  - L2-P1-PSER-Slot
  - L2-P2-ASP-Calque
  - L2-P3-CMTF-Frame
  - L2-P4-NMPH-MinimalPair
  - L2-P5-Prod-RT-Ladder

Flagship Fusion (1):
  - Xiaoyang-L2-Core

Mandatory Anti-Cheat Negative Controls (3):
  - ASP-Calque-Ungated
  - Overlong-Chunk-7tok
  - SameScreen-Confusable-Colloc

Output:
  - data/lab__l2_benchmark_s1.json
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

from l2_sim.bilingual_world import (  # noqa: E402
    BilingualChunkWorld,
    ChunkType,
    L2InteractionMode,
    L2PublicObservation,
)

# Standard published FSRS-6 default weights (21 params) for observable R_hat scheduling
FSRS6_W = (
    0.212, 1.2931, 2.3065, 8.2956, 6.4133, 0.8334, 3.0194,
    0.001, 1.8722, 0.1666, 0.796, 1.4835, 0.0614, 0.2629,
    1.6483, 0.6014, 1.8729, 0.5425, 0.0912, 0.0658, 0.1542,
)


@dataclass(frozen=True)
class L2PolicyAction:
    item_id: int
    mode: L2InteractionMode
    partner_id: int | None = None
    chunk_tokens: int | None = None
    slot_variant_id: int = 0
    coactivation_a: float = 0.0
    post_trial_rest_sec: float = 0.0


@dataclass
class _ItemTracker:
    stability: float = 0.0
    difficulty: float = 5.0
    last_review: float = -1e9
    due_day: float = 0.0
    reps: int = 0
    lapses: int = 0
    introduced: bool = False
    reviewed_today: int = 0
    last_recalled_rec: bool = False
    last_recalled_prod: bool = False
    last_calque_err: bool = False
    last_rt_ms: float = 4000.0
    slot_counter: int = 0
    pser_drills: int = 0
    asp_drills: int = 0
    cmtf_drills: int = 0
    nmph_drills: int = 0
    prod_drills: int = 0


class _BaseL2FSRS6Policy:
    """FSRS-6 observable scheduler shared by all policies (strictly zero latent state)."""

    name = "Base"

    def __init__(self, desired_retention: float = 0.80, new_per_day: int = 24) -> None:
        self.desired_retention = desired_retention
        self.new_per_day = new_per_day
        self.decay = -FSRS6_W[20]
        self.factor = (0.9 ** (1.0 / self.decay)) - 1.0
        self.item_ids: list[int] = []
        self.meta: dict[int, dict[str, Any]] = {}
        self.frame_graph: dict[int, list[int]] = {}
        self.frame_clusters: dict[int, list[int]] = {}
        self.states: dict[int, _ItemTracker] = {}
        self.unseen: list[int] = []
        self.rng = random.Random(0)
        self.new_today = 0

    def reset(
        self,
        item_ids: list[int],
        public_meta: dict[int, dict[str, Any]],
        frame_graph: dict[int, list[int]],
        seed: int,
    ) -> None:
        self.item_ids = list(item_ids)
        self.meta = public_meta
        self.frame_graph = frame_graph
        self.rng = random.Random(seed)
        self.states = {iid: _ItemTracker() for iid in self.item_ids}
        self.frame_clusters = {}
        for iid in self.item_ids:
            fid = int(self.meta[iid]["frame_id"])
            self.frame_clusters.setdefault(fid, []).append(iid)
        self.unseen = self._init_queue()
        self.new_today = 0

    def _init_queue(self) -> list[int]:
        q = list(self.item_ids)
        self.rng.shuffle(q)
        return q

    def start_day(self, day: int) -> None:
        self.new_today = 0
        for st in self.states.values():
            st.reviewed_today = 0

    def _r_hat(self, iid: int, t_days: float) -> float:
        st = self.states[iid]
        if not st.introduced or st.stability <= 0.0:
            return 0.0
        return (1.0 + self.factor * max(0.0, t_days - st.last_review) / st.stability) ** self.decay

    def _horizon_r_hat(self, iid: int, h_day: float = 90.0) -> float:
        st = self.states[iid]
        if not st.introduced or st.stability <= 0.0:
            return 0.0
        return (1.0 + self.factor * max(0.0, h_day - st.last_review) / st.stability) ** self.decay

    def _pick_item(self, t_days: float) -> tuple[int | None, bool]:
        """Return (item_id, is_new)."""
        if self.unseen and self.new_today < self.new_per_day:
            due_u = [i for i, s in self.states.items() if s.introduced and s.due_day <= t_days and s.reviewed_today == 0]
            if not due_u or self.new_today < 12:
                return self.unseen[0], True
        due = [i for i, s in self.states.items() if s.introduced and s.due_day <= t_days and s.reviewed_today == 0]
        if due:
            due.sort(key=lambda i: (self._horizon_r_hat(i), self._r_hat(i, t_days)))
            return due[0], False
        if self.unseen:
            return self.unseen[0], True
        pool = [i for i, s in self.states.items() if s.introduced and s.reviewed_today == 0]
        if not pool:
            pool = [i for i, s in self.states.items() if s.introduced]
        if not pool:
            return None, False
        pool.sort(key=lambda i: (self.states[i].reviewed_today, self._horizon_r_hat(i)))
        return pool[0], False

    def _pick_frame_partner(self, iid: int) -> int | None:
        fid = int(self.meta[iid]["frame_id"])
        if fid < 0:
            return None
        nbs = [nb for nb in self.frame_graph.get(iid, []) if self.states[nb].introduced]
        if not nbs:
            nbs = [p for p in self.frame_clusters.get(fid, []) if p != iid and self.states[p].introduced]
        if not nbs:
            return None
        nbs.sort(key=lambda nb: (self.states[nb].cmtf_drills, self._horizon_r_hat(nb)))
        return nbs[0]

    def _is_mature_for_asp(self, iid: int, t_days: float) -> bool:
        st = self.states[iid]
        return (
            st.introduced
            and st.reps >= 2
            and st.stability >= 1.4
            and st.last_recalled_rec
            and (t_days - st.last_review) >= 0.85
        )

    def select_action(self, t_days: float, remaining_sec: float) -> L2PolicyAction | None:
        raise NotImplementedError

    def observe(self, t_days: float, action: L2PolicyAction, obs: L2PublicObservation) -> None:
        st = self.states[obs.item_id]
        if not st.introduced:
            st.introduced = True
            self.new_today += 1
            if self.unseen and self.unseen[0] == obs.item_id:
                self.unseen.pop(0)
            elif obs.item_id in self.unseen:
                self.unseen.remove(obs.item_id)

        g = max(1, min(4, obs.rating))
        if st.reps == 0:
            st.stability = FSRS6_W[g - 1]
            st.difficulty = max(1.0, min(10.0, FSRS6_W[4] - math.exp(FSRS6_W[5] * (g - 1)) + 1.0))
        else:
            r_est = self._r_hat(obs.item_id, t_days)
            if g == 1:
                st.lapses += 1
                st.stability = (
                    FSRS6_W[11]
                    * (st.difficulty ** (-FSRS6_W[12]))
                    * (((st.stability + 1.0) ** FSRS6_W[13]) - 1.0)
                    * math.exp(FSRS6_W[14] * (1.0 - r_est))
                )
            else:
                hp = FSRS6_W[15] if g == 2 else 1.0
                eb = FSRS6_W[16] if g == 4 else 1.0
                inc = (
                    math.exp(FSRS6_W[8])
                    * (11.0 - st.difficulty)
                    * (st.stability ** (-FSRS6_W[9]))
                    * (math.exp(FSRS6_W[10] * (1.0 - r_est)) - 1.0)
                    * hp
                    * eb
                )
                st.stability = st.stability * (1.0 + max(0.0, inc))
            d_next = st.difficulty - FSRS6_W[6] * (g - 3)
            st.difficulty = max(1.0, min(10.0, FSRS6_W[7] * FSRS6_W[4] + (1.0 - FSRS6_W[7]) * d_next))

        st.stability = max(0.2, min(36500.0, st.stability))
        ivl = max(0.5, (st.stability / self.factor) * ((self.desired_retention ** (1.0 / self.decay)) - 1.0))
        st.last_review = t_days
        st.due_day = t_days + ivl
        st.reps += 1
        st.reviewed_today += 1
        st.last_recalled_rec = obs.recalled_rec
        st.last_recalled_prod = obs.recalled_prod
        st.last_calque_err = obs.calque_error
        st.last_rt_ms = obs.rt_ms

        if action.mode == L2InteractionMode.L2_P1_PSER_SLOT:
            st.pser_drills += 1
            st.slot_counter += 1
        elif action.mode in (L2InteractionMode.L2_P2_ASP_CALQUE_GATED, L2InteractionMode.L2_P2_ASP_CALQUE_UNGATED):
            st.asp_drills += 1
        elif action.mode == L2InteractionMode.L2_P3_CMTF_FRAME:
            st.cmtf_drills += 1
        elif action.mode == L2InteractionMode.L2_P4_NMPH_MINIMAL_PAIR:
            st.nmph_drills += 1
        elif action.mode == L2InteractionMode.L2_P5_PROD_RT_LADDER:
            st.prod_drills += 1
            st.slot_counter += 1


# --- 3 Baselines ---

class _FixedModePolicy(_BaseL2FSRS6Policy):
    def __init__(
        self,
        name: str,
        mode: L2InteractionMode,
        min_sec: float,
        chunk_tokens: int | None = None,
        coactivation_a: float = 0.0,
    ) -> None:
        super().__init__()
        self.name = name
        self._mode = mode
        self._min_sec = min_sec
        self._tok = chunk_tokens
        self._a = coactivation_a

    def select_action(self, t_days: float, remaining_sec: float) -> L2PolicyAction | None:
        if remaining_sec < self._min_sec:
            return None
        iid, _ = self._pick_item(t_days)
        if iid is None:
            return None
        return L2PolicyAction(item_id=iid, mode=self._mode, chunk_tokens=self._tok, slot_variant_id=0, coactivation_a=self._a)


# --- 5 Individual L2 Paradigms ---

class L2P1PSERSlotPolicy(_BaseL2FSRS6Policy):
    name = "L2-P1-PSER-Slot"

    def select_action(self, t_days: float, remaining_sec: float) -> L2PolicyAction | None:
        if remaining_sec < 10.5:
            return None
        iid, is_new = self._pick_item(t_days)
        if iid is None:
            return None
        if is_new or remaining_sec < 15.5:
            return L2PolicyAction(item_id=iid, mode=L2InteractionMode.STATIC_CHUNK, slot_variant_id=0)
        st = self.states[iid]
        return L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P1_PSER_SLOT, slot_variant_id=st.slot_counter + 1)


class L2P2ASPCalquePolicy(_BaseL2FSRS6Policy):
    name = "L2-P2-ASP-Calque"

    def select_action(self, t_days: float, remaining_sec: float) -> L2PolicyAction | None:
        if remaining_sec < 10.5:
            return None
        iid, is_new = self._pick_item(t_days)
        if iid is None:
            return None
        if not is_new and remaining_sec >= 19.0 and self._is_mature_for_asp(iid, t_days) and self.states[iid].asp_drills < 3:
            return L2PolicyAction(
                item_id=iid,
                mode=L2InteractionMode.L2_P2_ASP_CALQUE_GATED,
                post_trial_rest_sec=4.0,
            )
        return L2PolicyAction(item_id=iid, mode=L2InteractionMode.STATIC_CHUNK, slot_variant_id=0)


class L2P3CMTFFramePolicy(_BaseL2FSRS6Policy):
    name = "L2-P3-CMTF-Frame"

    def _init_queue(self) -> list[int]:
        fids = list(self.frame_clusters.keys())
        self.rng.shuffle(fids)
        out: list[int] = []
        for f in fids:
            m = list(self.frame_clusters[f])
            self.rng.shuffle(m)
            out.extend(m)
        return out

    def select_action(self, t_days: float, remaining_sec: float) -> L2PolicyAction | None:
        if remaining_sec < 10.5:
            return None
        iid, is_new = self._pick_item(t_days)
        if iid is None:
            return None
        if not is_new and remaining_sec >= 17.5:
            partner = self._pick_frame_partner(iid)
            if partner is not None:
                return L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P3_CMTF_FRAME, partner_id=partner)
        return L2PolicyAction(item_id=iid, mode=L2InteractionMode.STATIC_CHUNK, slot_variant_id=0)


class L2P4NMPHMinimalPairPolicy(_BaseL2FSRS6Policy):
    name = "L2-P4-NMPH-MinimalPair"

    def select_action(self, t_days: float, remaining_sec: float) -> L2PolicyAction | None:
        if remaining_sec < 10.5:
            return None
        iid, is_new = self._pick_item(t_days)
        if iid is None:
            return None
        if not is_new and remaining_sec >= 16.5:
            return L2PolicyAction(item_id=iid, mode=L2InteractionMode.L2_P4_NMPH_MINIMAL_PAIR, coactivation_a=0.45)
        return L2PolicyAction(item_id=iid, mode=L2InteractionMode.STATIC_CHUNK, slot_variant_id=0)


class L2P5ProdRTLadderPolicy(_BaseL2FSRS6Policy):
    name = "L2-P5-Prod-RT-Ladder"

    def select_action(self, t_days: float, remaining_sec: float) -> L2PolicyAction | None:
        if remaining_sec < 10.5:
            return None
        iid, is_new = self._pick_item(t_days)
        if iid is None:
            return None
        if not is_new and remaining_sec >= 17.0:
            st = self.states[iid]
            return L2PolicyAction(
                item_id=iid,
                mode=L2InteractionMode.L2_P5_PROD_RT_LADDER,
                slot_variant_id=st.slot_counter + 1,
                post_trial_rest_sec=2.0,
            )
        return L2PolicyAction(item_id=iid, mode=L2InteractionMode.STATIC_CHUNK, slot_variant_id=0)


# --- Flagship Fusion: Xiaoyang-L2-Core ---

class XiaoyangL2CorePolicy(_BaseL2FSRS6Policy):
    """Domain-routed L2 Chunking Fusion (P1..P5 strictly gated, zero unbilled rest)."""

    name = "Xiaoyang-L2-Core"

    def _init_queue(self) -> list[int]:
        fids = list(self.frame_clusters.keys())
        self.rng.shuffle(fids)
        out: list[int] = []
        for f in fids:
            m = list(self.frame_clusters[f])
            self.rng.shuffle(m)
            out.extend(m)
        return out

    def select_action(self, t_days: float, remaining_sec: float) -> L2PolicyAction | None:
        if remaining_sec < 10.5:
            return None
        iid, is_new = self._pick_item(t_days)
        if iid is None:
            return None

        # Errorless holistic first encounter (3-tok chunk within Cowan 4-slot limit)
        if is_new:
            return L2PolicyAction(item_id=iid, mode=L2InteractionMode.STATIC_CHUNK, slot_variant_id=0)

        st = self.states[iid]
        is_idiom = self.meta[iid]["chunk_type"] == ChunkType.OPAQUE_IDIOM

        # Stage 1: Maturity-gated ASP-Calque when calque error observed or item mature (<=2 drills)
        if (
            remaining_sec >= 19.0
            and st.asp_drills < 2
            and self._is_mature_for_asp(iid, t_days)
            and (st.last_calque_err or st.asp_drills == 0)
        ):
            return L2PolicyAction(
                item_id=iid,
                mode=L2InteractionMode.L2_P2_ASP_CALQUE_GATED,
                post_trial_rest_sec=4.0,
            )

        # Stage 2: Compositional items (transparent & phrasal) -> PSER-Slot + CMTF-Frame
        if not is_idiom:
            if st.pser_drills < 2 and remaining_sec >= 15.5:
                return L2PolicyAction(
                    item_id=iid,
                    mode=L2InteractionMode.L2_P1_PSER_SLOT,
                    slot_variant_id=st.slot_counter + 1,
                )
            if st.cmtf_drills < 2 and remaining_sec >= 17.5:
                partner = self._pick_frame_partner(iid)
                if partner is not None:
                    return L2PolicyAction(
                        item_id=iid,
                        mode=L2InteractionMode.L2_P3_CMTF_FRAME,
                        partner_id=partner,
                    )

        # Stage 3: Moderate-coactivation NMPH minimal-pair contrast for calque/interference suppression
        if st.nmph_drills < 2 and remaining_sec >= 16.5 and (is_idiom or st.last_calque_err or st.nmph_drills == 0):
            return L2PolicyAction(
                item_id=iid,
                mode=L2InteractionMode.L2_P4_NMPH_MINIMAL_PAIR,
                coactivation_a=0.45,
            )

        # Stage 4: Timed Production RT Ladder to break receptive-productive asymmetry (L2-04)
        if remaining_sec >= 17.0:
            return L2PolicyAction(
                item_id=iid,
                mode=L2InteractionMode.L2_P5_PROD_RT_LADDER,
                slot_variant_id=st.slot_counter + 1,
                post_trial_rest_sec=2.0,
            )

        return L2PolicyAction(item_id=iid, mode=L2InteractionMode.STATIC_CHUNK, slot_variant_id=0)


# --- Exact Paired Stats (Pure Stdlib) ---

def _summarize(vals: list[float], seed: int) -> dict[str, float]:
    n = len(vals)
    mean = sum(vals) / n
    var = sum((x - mean) ** 2 for x in vals) / max(1, n - 1)
    rng = random.Random(seed)
    boots = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(1000))
    return {
        "mean": round(mean, 5),
        "std": round(math.sqrt(var), 5),
        "ci_low": round(boots[25], 5),
        "ci_high": round(boots[975], 5),
    }


def _paired_wilcoxon_p(a: list[float], b: list[float]) -> float:
    diffs = [x - y for x, y in zip(a, b) if abs(x - y) > 1e-12]
    n = len(diffs)
    if n == 0:
        return 1.0
    ranked = sorted(enumerate(diffs), key=lambda kv: abs(kv[1]))
    w_plus = 0.0
    for rank_i, (_, d) in enumerate(ranked, start=1):
        if d > 0:
            w_plus += rank_i
    w_stat = min(w_plus, n * (n + 1) / 2.0 - w_plus)
    # Exact enumeration for n <= 15
    total = 1 << n
    extreme = 0
    for mask in range(total):
        s = 0
        for bit in range(n):
            if (mask >> bit) & 1:
                s += bit + 1
        if s <= w_stat + 1e-9:
            extreme += 1
    return min(1.0, 2.0 * extreme / total)


def _policy_factories() -> list[tuple[str, Callable[[], _BaseL2FSRS6Policy]]]:
    return [
        ("Isolated-Word-FSRS6", lambda: _FixedModePolicy("Isolated-Word-FSRS6", L2InteractionMode.ISOLATED_FLASHCARD, 6.5, chunk_tokens=1)),
        ("Naive-Whole-Sentence-FSRS6", lambda: _FixedModePolicy("Naive-Whole-Sentence-FSRS6", L2InteractionMode.WHOLE_SENTENCE, 22.0, chunk_tokens=9)),
        ("Static-Chunk-FSRS6", lambda: _FixedModePolicy("Static-Chunk-FSRS6", L2InteractionMode.STATIC_CHUNK, 10.5, chunk_tokens=None)),
        ("L2-P1-PSER-Slot", lambda: L2P1PSERSlotPolicy()),
        ("L2-P2-ASP-Calque", lambda: L2P2ASPCalquePolicy()),
        ("L2-P3-CMTF-Frame", lambda: L2P3CMTFFramePolicy()),
        ("L2-P4-NMPH-MinimalPair", lambda: L2P4NMPHMinimalPairPolicy()),
        ("L2-P5-Prod-RT-Ladder", lambda: L2P5ProdRTLadderPolicy()),
        ("Xiaoyang-L2-Core", lambda: XiaoyangL2CorePolicy()),
        ("ASP-Calque-Ungated", lambda: _FixedModePolicy("ASP-Calque-Ungated", L2InteractionMode.L2_P2_ASP_CALQUE_UNGATED, 15.5)),
        ("Overlong-Chunk-7tok", lambda: _FixedModePolicy("Overlong-Chunk-7tok", L2InteractionMode.OVERLONG_CHUNK_7TOK, 18.5, chunk_tokens=7)),
        ("SameScreen-Confusable-Colloc", lambda: _FixedModePolicy("SameScreen-Confusable-Colloc", L2InteractionMode.L2_P4_SAMESCREEN_CONFUSABLE, 15.0, chunk_tokens=6, coactivation_a=0.85)),
    ]


def _run_episode(args: tuple[str, int, int, int, float]) -> dict[str, Any]:
    pname, seed, train_days, total_days, daily_budget = args
    world = BilingualChunkWorld(seed=seed, legacy_double_decay=True)
    policy = dict(_policy_factories())[pname]()
    policy.reset(
        item_ids=world.item_ids,
        public_meta=world.get_public_metadata(),
        frame_graph=world.get_frame_graph(noisy=True),
        seed=seed * 37 + 11,
    )

    total_sec = 0.0
    total_rest = 0.0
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
                rem -= res.time_cost_sec
                total_sec += res.time_cost_sec
                total_rest += act.post_trial_rest_sec
                t_now += res.time_cost_sec / 86400.0
                modes[act.mode.value] += 1
                steps += 1
                # Strictly sanitized observation
                obs = L2PublicObservation(
                    item_id=res.item_id,
                    recalled_rec=res.recalled_rec,
                    recalled_prod=res.recalled_prod,
                    rating=res.rating,
                    rt_ms=res.rt_ms,
                    time_cost_sec=res.time_cost_sec,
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
        "rest_sec": round(total_rest, 1),
        "mode_counts": dict(modes),
        "d30": ckpts[30],
        "d60": ckpts[60],
        "d90": ckpts[90],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Project #2 Sprint-1 L2 Chunking Iso-Time Benchmark")
    parser.add_argument("--output-json", type=str, default=str(_REPO_ROOT / "data" / "lab__l2_benchmark_s1.json"))
    args = parser.parse_args()
    print("Historical replay: legacy double decay and nominal daily budget.")

    t0 = time.time()
    seeds = list(range(101, 116))  # M=15
    train_days, total_days, daily_budget = 30, 90, 720.0  # 6.0h nominal budget
    policies = _policy_factories()
    max_workers = min(8, os.cpu_count() or 4)

    ep_map: dict[str, list[dict[str, Any]]] = {}
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        for pname, _ in policies:
            tasks = [(pname, s, train_days, total_days, daily_budget) for s in seeds]
            eps = list(pool.map(_run_episode, tasks))
            ep_map[pname] = eps
            r90 = sum(e["d90"]["R_rec"] for e in eps) / len(eps) * 100
            p90 = sum(e["d90"]["R_prod"] for e in eps) / len(eps) * 100
            x90 = sum(e["d90"]["Xfer"] for e in eps) / len(eps) * 100
            c90 = sum(e["d90"]["Calque_Err"] for e in eps) / len(eps) * 100
            hrs = sum(e["study_hours"] for e in eps) / len(eps)
            print(f"  {pname:30s} | hrs={hrs:.2f} | D90 Rec={r90:5.1f}% Prod={p90:5.1f}% Xfer={x90:5.1f}% Calq={c90:5.1f}%", flush=True)

    summary: dict[str, Any] = {}
    ref_static = ep_map["Static-Chunk-FSRS6"]
    ref_iso = ep_map["Isolated-Word-FSRS6"]
    for idx_p, (pname, _) in enumerate(policies):
        eps = ep_map[pname]
        ps: dict[str, Any] = {
            "study_hours": _summarize([e["study_hours"] for e in eps], 202600 + idx_p),
            "rest_sec": _summarize([e["rest_sec"] for e in eps], 202700 + idx_p),
        }
        for day_k in ("d30", "d60", "d90"):
            ps[day_k] = {
                m: _summarize([e[day_k][m] for e in eps], 202800 + idx_p * 10 + mi)
                for mi, m in enumerate(("R_rec", "R_prod", "Xfer", "Calque_Err", "Idiom_R_prod", "Colloc_Xfer"))
            }
        ps["vs_Static_Chunk_d90"] = {
            m: {
                "diff_pp": round((ps["d90"][m]["mean"] - sum(e["d90"][m] for e in ref_static) / len(ref_static)) * 100.0, 2),
                "wilcoxon_p": round(_paired_wilcoxon_p([e["d90"][m] for e in eps], [e["d90"][m] for e in ref_static]), 5),
            }
            for m in ("R_rec", "R_prod", "Xfer", "Calque_Err")
        }
        ps["vs_Isolated_Word_d90"] = {
            m: {
                "diff_pp": round((ps["d90"][m]["mean"] - sum(e["d90"][m] for e in ref_iso) / len(ref_iso)) * 100.0, 2),
                "wilcoxon_p": round(_paired_wilcoxon_p([e["d90"][m] for e in eps], [e["d90"][m] for e in ref_iso]), 5),
            }
            for m in ("R_rec", "R_prod", "Xfer", "Calque_Err")
        }
        summary[pname] = ps

    out = {
        "config": {
            "protocol": "Historical Sprint-1 replay: legacy double decay, nominal 720s/day (overruns possible)",
            "workload": {"n_transparent": 120, "n_phrasal": 60, "n_idioms": 60, "total_units": 240, "n_frames": 12},
            "seeds": seeds,
            "policies": [p[0] for p in policies],
            "anti_cheat_sanitized_observation": True,
        },
        "summary": summary,
        "runtime_sec": round(time.time() - t0, 2),
    }
    out_path = Path(args.output_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"[Done] Wrote {out_path} in {out['runtime_sec']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
