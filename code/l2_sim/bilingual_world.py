"""Non-circular Bilingual L1-L2 Mental Lexicon & Chunk-Graph Cognitive Simulator.

100% pure Python stdlib (zero external dependencies).
Strictly enforces anti-cheat observation sanitization: policies NEVER see latent
brain states (h_rec, c_rec, c_prod, slot_flex, calque_trace, l1_propensity).

Built-in L2 Cognitive-Science Physical Traps:
  - L2-01 (Cowan 4-Slot WM Overload): chunk_tokens > 4 triggers nonlinear WM
    encoding collapse AND billed reading-time tax (+1.8s/extra token).
  - L2-02 (Frozen-Slot Rigidity): repeating static chunks or whole sentences
    without slot substitution caps slot_flex and collapses novel-slot Xfer.
  - L2-03 (L1 Negative Transfer / Calque Interference): isolated word drills
    leave L1 calque competition intact; ungated calque exposure on immature
    traces or simultaneous confusable presentation (a_j >= 0.80) spikes
    calque_trace via NMPH representational blending.
  - L2-04 (Receptive-Productive Asymmetry & Timed RT Penalty): passive recognition
    barely transfers (~22%) to active production c_prod; timed production R_prod
    requires both c_prod and passing a 2800ms fluency RT gate.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from enum import Enum
from typing import Any


class ChunkType(str, Enum):
    TRANSPARENT_COLLOC = "transparent_colloc"
    SEMI_PHRASAL_VERB = "semi_phrasal_verb"
    OPAQUE_IDIOM = "opaque_idiom"


class L2InteractionMode(str, Enum):
    ISOLATED_FLASHCARD = "isolated_flashcard"
    STATIC_CHUNK = "static_chunk"
    WHOLE_SENTENCE = "whole_sentence"
    OVERLONG_CHUNK_7TOK = "overlong_chunk_7tok"
    L2_P1_PSER_SLOT = "l2_p1_pser_slot"
    L2_P2_ASP_CALQUE_GATED = "l2_p2_asp_calque_gated"
    L2_P2_ASP_CALQUE_UNGATED = "l2_p2_asp_calque_ungated"
    L2_P3_CMTF_FRAME = "l2_p3_cmtf_frame"
    L2_P4_NMPH_MINIMAL_PAIR = "l2_p4_nmph_minimal_pair"
    L2_P4_SAMESCREEN_CONFUSABLE = "l2_p4_samescreen_confusable"
    L2_P5_PROD_RT_LADDER = "l2_p5_prod_rt_ladder"


@dataclass(frozen=True)
class L2PublicObservation:
    """Strictly sanitized behavioral observation (zero latent state leakage)."""

    item_id: int
    recalled_rec: bool
    recalled_prod: bool
    rating: int  # 1=Again, 2=Hard, 3=Good, 4=Easy
    rt_ms: float
    time_cost_sec: float
    calque_error: bool
    slot_variant_id: int


@dataclass
class L2InteractionResult:
    """Internal world return object (sanitized to L2PublicObservation before reaching policy)."""

    item_id: int
    recalled_rec: bool
    recalled_prod: bool
    rating: int
    rt_ms: float
    time_cost_sec: float
    calque_error: bool
    slot_variant_id: int


@dataclass
class _LatentL2Item:
    item_id: int
    chunk_type: ChunkType
    frame_id: int  # -1 for opaque idioms (no compositional frame)
    intrinsic_diff: float  # [0.2, 0.85]
    l1_propensity: float  # [0.15, 0.85] susceptibility to L1 literal calque
    h_rec: float = 0.0
    c_rec: float = 0.0
    c_prod: float = 0.0
    slot_flex: float = 0.05
    rigidity: float = 0.0
    calque_trace: float = 0.0
    last_t_days: float = -1e9  # last state integration, including sleep
    last_practice_days: float = -1e9
    exposures: int = 0
    unique_slots_seen: int = 0
    seen_slot_ids: set[int] | None = None

    def __post_init__(self) -> None:
        if self.seen_slot_ids is None:
            self.seen_slot_ids = set()


def _sigmoid(x: float) -> float:
    if x >= 25.0:
        return 1.0
    if x <= -25.0:
        return 0.0
    return 1.0 / (1.0 + math.exp(-x))


class BilingualChunkWorld:
    """Bilingual simulator with explicit assumptions about learning and scoring."""

    # Sensitivity hooks. Use the same decay scale in training and evaluation.
    production_tau_scale = 1.0
    production_threshold = 0.52

    def __init__(
        self,
        seed: int = 101,
        n_transparent: int = 120,
        n_phrasal: int = 60,
        n_idioms: int = 60,
        n_frames: int = 12,
        rt_deadline_ms: float = 2800.0,
        *,
        legacy_double_decay: bool = False,
        separate_spacing_clock: bool = False,
    ) -> None:
        self.legacy_double_decay = legacy_double_decay
        # Default reproduces published S1-S3. New experiments opt into the
        # practice-to-practice interval independently of decay integration.
        self.separate_spacing_clock = separate_spacing_clock
        self.seed = seed
        self.rng = random.Random(seed)
        self.rt_deadline_ms = rt_deadline_ms
        self.n_transparent = n_transparent
        self.n_phrasal = n_phrasal
        self.n_idioms = n_idioms
        self.n_items = n_transparent + n_phrasal + n_idioms
        self.n_frames = n_frames

        self.items: dict[int, _LatentL2Item] = {}
        self.item_ids: list[int] = list(range(self.n_items))
        self._frame_graph: dict[int, list[int]] = {i: [] for i in self.item_ids}
        self._item_meta_public: dict[int, dict[str, Any]] = {}
        self._build_lexicon()

    def _build_lexicon(self) -> None:
        idx = 0
        frame_members: dict[int, list[int]] = {f: [] for f in range(self.n_frames)}

        # 120 transparent collocations + 60 semi-transparent phrasal verbs -> 180 framed L2 units
        for _ in range(self.n_transparent):
            fid = idx % self.n_frames
            diff = self.rng.uniform(0.25, 0.65)
            l1_p = self.rng.uniform(0.22, 0.58)
            it = _LatentL2Item(
                item_id=idx,
                chunk_type=ChunkType.TRANSPARENT_COLLOC,
                frame_id=fid,
                intrinsic_diff=diff,
                l1_propensity=l1_p,
                calque_trace=0.18 + 0.35 * l1_p,
            )
            self.items[idx] = it
            frame_members[fid].append(idx)
            self._item_meta_public[idx] = {
                "chunk_type": ChunkType.TRANSPARENT_COLLOC.value,
                "frame_id": fid,
                "canonical_tokens": self.rng.choice([2, 3, 3, 4]),
            }
            idx += 1

        for _ in range(self.n_phrasal):
            fid = idx % self.n_frames
            diff = self.rng.uniform(0.40, 0.78)
            l1_p = self.rng.uniform(0.45, 0.82)
            it = _LatentL2Item(
                item_id=idx,
                chunk_type=ChunkType.SEMI_PHRASAL_VERB,
                frame_id=fid,
                intrinsic_diff=diff,
                l1_propensity=l1_p,
                calque_trace=0.25 + 0.42 * l1_p,
            )
            self.items[idx] = it
            frame_members[fid].append(idx)
            self._item_meta_public[idx] = {
                "chunk_type": ChunkType.SEMI_PHRASAL_VERB.value,
                "frame_id": fid,
                "canonical_tokens": self.rng.choice([2, 3]),
            }
            idx += 1

        # 60 opaque idioms (flat arbitrary multi-word expressions, no compositional frame)
        for _ in range(self.n_idioms):
            diff = self.rng.uniform(0.48, 0.85)
            l1_p = self.rng.uniform(0.40, 0.85)
            it = _LatentL2Item(
                item_id=idx,
                chunk_type=ChunkType.OPAQUE_IDIOM,
                frame_id=-1,
                intrinsic_diff=diff,
                l1_propensity=l1_p,
                calque_trace=0.28 + 0.40 * l1_p,
            )
            self.items[idx] = it
            self._item_meta_public[idx] = {
                "chunk_type": ChunkType.OPAQUE_IDIOM.value,
                "frame_id": -1,
                "canonical_tokens": self.rng.choice([3, 3, 4]),
            }
            idx += 1

        # Build frame-collocation graph among framed items (transparent + phrasal)
        for fid, members in frame_members.items():
            for i_pos, u in enumerate(members):
                # Connect to 4 local frame peers
                for offset in (1, 2, 3, 4):
                    v = members[(i_pos + offset) % len(members)]
                    if v != u and v not in self._frame_graph[u]:
                        self._frame_graph[u].append(v)
                        self._frame_graph[v].append(u)

    def get_public_metadata(self) -> dict[int, dict[str, Any]]:
        """Public curriculum metadata (chunk_type, frame_id, canonical_tokens) — zero latent states."""
        return {k: dict(v) for k, v in self._item_meta_public.items()}

    def get_frame_graph(self, noisy: bool = True) -> dict[int, list[int]]:
        """Return public collocation/frame graph (with ~15% edge dropout when noisy=True)."""
        if not noisy:
            return {k: list(v) for k, v in self._frame_graph.items()}
        rng_g = random.Random(self.seed * 97 + 13)
        out: dict[int, list[int]] = {k: [] for k in self.item_ids}
        for u, nbs in self._frame_graph.items():
            for v in nbs:
                if u < v and rng_g.random() > 0.15:
                    out[u].append(v)
                    out[v].append(u)
        return out

    # --- Decay & Memory Readouts ---

    def _decay_item(self, it: _LatentL2Item, t_days: float) -> None:
        if it.last_t_days < -1e8:
            return
        dt = max(0.0, t_days - it.last_t_days)
        if dt <= 0.0:
            return
        # Denominators are exponential time constants in days, not half-lives.
        # Productive decay also depends on current recognition strength.
        it.h_rec *= math.exp(-dt / (2.4 - 0.8 * it.intrinsic_diff))
        it.c_rec *= math.exp(-dt / (42.0 - 12.0 * it.intrinsic_diff))
        it.c_prod *= math.exp(-dt / (self.production_tau_scale * (20.0 + 18.0 * it.c_rec - 6.0 * it.intrinsic_diff)))
        # L1 calque interference spontaneously recovers slowly toward baseline l1_propensity over long gaps!
        l1_base = 0.22 + 0.36 * it.l1_propensity
        it.calque_trace = it.calque_trace + (l1_base - it.calque_trace) * (1.0 - math.exp(-dt / 45.0))

    def _recall_probs(self, it: _LatentL2Item, t_days: float) -> tuple[float, float, float, float, float]:
        """Compute (p_rec, p_prod, xfer, p_calque_err, expected_rt_ms) at t_days."""
        # Non-mutating decay projection
        if it.last_t_days < -1e8:
            h_r, c_r, c_p, calq = it.h_rec, it.c_rec, it.c_prod, it.calque_trace
        else:
            dt = max(0.0, t_days - it.last_t_days)
            h_r = it.h_rec * math.exp(-dt / (2.4 - 0.8 * it.intrinsic_diff))
            c_r = it.c_rec * math.exp(-dt / (42.0 - 12.0 * it.intrinsic_diff))
            c_p = it.c_prod * math.exp(-dt / (self.production_tau_scale * (20.0 + 18.0 * it.c_rec - 6.0 * it.intrinsic_diff)))
            l1_base = 0.22 + 0.36 * it.l1_propensity
            calq = it.calque_trace + (l1_base - it.calque_trace) * (1.0 - math.exp(-dt / 45.0))

        # Receptive recognition probability
        rec_strength = 1.15 * h_r + 1.55 * c_r - 0.32 * calq - 0.55 * it.intrinsic_diff
        p_rec = _sigmoid(2.6 * (rec_strength - 0.42))

        # Expected retrieval RT (ms): decreases with c_prod and c_rec, increases with calque competition
        expected_rt_ms = max(
            650.0,
            4300.0 - 2100.0 * min(1.3, c_p) - 650.0 * min(1.2, c_r) + 1250.0 * calq + 420.0 * it.intrinsic_diff,
        )

        # Timed production probability (L2-04: requires BOTH strong c_prod AND passing RT deadline)
        rt_gate = _sigmoid((self.rt_deadline_ms - expected_rt_ms) / 360.0)
        prod_strength = 0.30 * h_r + 0.42 * c_r + 1.65 * c_p - 0.72 * calq - 0.62 * it.intrinsic_diff
        p_prod = _sigmoid(2.7 * (prod_strength - self.production_threshold)) * (0.25 + 0.75 * rt_gate)

        # Novel-slot transfer accuracy (L2-02: penalized by rigidity, boosted by slot_flex)
        if it.chunk_type == ChunkType.OPAQUE_IDIOM:
            # Idioms transfer primarily via holistic productive mastery + low calque
            xfer = p_prod * (0.65 + 0.35 * min(1.0, it.slot_flex))
        else:
            # Compositional collocations & phrasal verbs REQUIRE slot_flex to transfer to novel fillers!
            flex_factor = max(0.08, min(1.0, it.slot_flex - 0.38 * it.rigidity))
            xfer = (0.35 * p_rec + 0.65 * p_prod) * flex_factor

        # Calque / L1 literal-translation error rate during production attempt
        p_calque_err = _sigmoid(3.0 * (calq - 0.58 * c_p - 0.22 * c_r - 0.05))
        return p_rec, p_prod, xfer, p_calque_err, expected_rt_ms

    # --- Physical Mode Costs & Dynamics ---

    @staticmethod
    def wm_overload_factor(chunk_tokens: int) -> float:
        """L2-01 Cowan 4-slot WM capacity penalty: 1.0 for <=4 tokens, sharp drop for >4."""
        if chunk_tokens <= 4:
            return 1.0
        excess = chunk_tokens - 4
        return 1.0 / (1.0 + 0.55 * (excess ** 1.6))

    @staticmethod
    def nmph_plasticity(coactivation_a: float) -> float:
        """L2-03 NMPH non-monotonic plasticity:
        moderate co-activation (~0.45) -> positive repulsion (+1.0);
        high co-activation (>=0.75, same-screen confusables) -> negative blending (-1.2).
        """
        if coactivation_a <= 0.05:
            return 0.0
        if coactivation_a < 0.65:
            # Peak near a = 0.45
            return math.exp(-((coactivation_a - 0.45) ** 2) / 0.035)
        # Simultaneous high co-activation triggers representational blending trap!
        return -1.25 * min(1.2, (coactivation_a - 0.60) / 0.25)

    def _spacing_multiplier(self, dt_prev: float, recalled_prod: bool) -> float:
        """Default gain is independent of success. Override for sensitivity studies."""
        return 1.0 + 0.55 * math.log1p(min(14.0, dt_prev))

    def interact(
        self,
        item_id: int,
        t_days: float,
        mode: L2InteractionMode,
        partner_id: int | None = None,
        chunk_tokens: int | None = None,
        slot_variant_id: int = 0,
        coactivation_a: float = 0.0,
        post_trial_rest_sec: float = 0.0,
    ) -> L2InteractionResult:
        """Execute one strictly time-billed L2 learning interaction."""
        it = self.items[item_id]
        self._decay_item(it, t_days)
        # Traces are already at t_days. Project zero additional time while
        # keeping last_t_days intact for spacing below. Replay the former
        # second projection only for historical benchmark comparisons.
        projection_time = t_days if self.legacy_double_decay else it.last_t_days
        p_rec, p_prod, _xfer, p_calq, exp_rt = self._recall_probs(it, projection_time)

        # Sample behavioral outcomes BEFORE updating latent traces
        recalled_rec = self.rng.random() < p_rec
        recalled_prod = self.rng.random() < p_prod
        calque_err = self.rng.random() < p_calq
        rt_ms = max(450.0, self.rng.gauss(exp_rt, 240.0))

        # Determine token length & strictly billed time cost (L2-01 reading-time tax!)
        canon_tok = int(self._item_meta_public[item_id]["canonical_tokens"])
        if chunk_tokens is None:
            if mode == L2InteractionMode.ISOLATED_FLASHCARD:
                tok = 1
            elif mode == L2InteractionMode.WHOLE_SENTENCE:
                tok = 9
            elif mode == L2InteractionMode.OVERLONG_CHUNK_7TOK:
                tok = 7
            elif mode == L2InteractionMode.L2_P4_SAMESCREEN_CONFUSABLE:
                tok = 6
            else:
                tok = canon_tok  # 2..4 tokens (within Cowan's 4-slot limit)
        else:
            tok = max(1, int(chunk_tokens))

        base_cost_map = {
            L2InteractionMode.ISOLATED_FLASHCARD: 6.5,
            L2InteractionMode.STATIC_CHUNK: 10.5,
            L2InteractionMode.WHOLE_SENTENCE: 13.0,  # + 5 extra tokens * 1.8 = 22.0s total
            L2InteractionMode.OVERLONG_CHUNK_7TOK: 13.1,  # + 3 extra tokens * 1.8 = 18.5s total
            L2InteractionMode.L2_P1_PSER_SLOT: 15.0,
            L2InteractionMode.L2_P2_ASP_CALQUE_GATED: 14.5,  # + billed rest_sec (e.g. 4s)
            L2InteractionMode.L2_P2_ASP_CALQUE_UNGATED: 15.5,
            L2InteractionMode.L2_P3_CMTF_FRAME: 17.0,
            L2InteractionMode.L2_P4_NMPH_MINIMAL_PAIR: 16.0,
            L2InteractionMode.L2_P4_SAMESCREEN_CONFUSABLE: 15.0,
            L2InteractionMode.L2_P5_PROD_RT_LADDER: 14.5,  # + billed rest_sec
        }
        extra_tok_tax = 1.8 * max(0, tok - 4)
        error_tax = 2.0 if not recalled_rec else 0.0
        time_cost_sec = base_cost_map[mode] + extra_tok_tax + error_tax + max(0.0, post_trial_rest_sec)

        # WM overload factor (L2-01)
        wm_eff = self.wm_overload_factor(tok)
        # Spacing multiplier (desirable difficulty)
        previous = it.last_practice_days if self.separate_spacing_clock else it.last_t_days
        dt_prev = max(0.0, t_days - previous) if previous > -1e8 else 0.0
        spacing_mult = self._spacing_multiplier(dt_prev, recalled_prod)
        # Waking rest consolidation bonus (only when explicitly billed!)
        rest_mult = 1.0 + 0.14 * min(1.0, post_trial_rest_sec / 6.0)

        # Track slot diversity
        if it.seen_slot_ids is None:
            it.seen_slot_ids = set()
        is_new_slot = slot_variant_id not in it.seen_slot_ids
        it.seen_slot_ids.add(slot_variant_id)
        it.unique_slots_seen = len(it.seen_slot_ids)

        # --- Mode-Specific Non-Circular Cognitive Dynamics ---
        if mode == L2InteractionMode.ISOLATED_FLASHCARD:
            # Fast receptive boost, weak productive transfer, ZERO slot flexibility, L1 calque stays high
            it.h_rec = min(1.6, it.h_rec + 0.42 * wm_eff)
            it.c_rec = min(1.4, it.c_rec + 0.11 * spacing_mult * wm_eff)
            it.c_prod = min(1.4, it.c_prod + 0.03 * spacing_mult)
            it.slot_flex = max(0.05, it.slot_flex - 0.01)
            # Isolated words fail to suppress L1 collocation calques
            it.calque_trace = min(1.0, it.calque_trace + 0.015 * it.l1_propensity)

        elif mode == L2InteractionMode.STATIC_CHUNK:
            # Optimal 2-4 tok length -> good chunk reception, moderate prod, BUT builds Frozen-Slot Rigidity (L2-02)!
            it.h_rec = min(1.6, it.h_rec + 0.46 * wm_eff)
            it.c_rec = min(1.4, it.c_rec + 0.16 * spacing_mult * wm_eff)
            it.c_prod = min(1.4, it.c_prod + 0.07 * spacing_mult * wm_eff)
            it.rigidity = min(0.75, it.rigidity + 0.09)
            it.slot_flex = min(0.28, it.slot_flex + 0.015)
            it.calque_trace = max(0.05, it.calque_trace - 0.03)

        elif mode in (L2InteractionMode.WHOLE_SENTENCE, L2InteractionMode.OVERLONG_CHUNK_7TOK):
            # L2-01 Cowan WM overload severely degrades encoding AND builds sentence-frame rigidity!
            it.h_rec = min(1.6, it.h_rec + 0.34 * wm_eff)
            it.c_rec = min(1.4, it.c_rec + 0.13 * spacing_mult * wm_eff)
            it.c_prod = min(1.4, it.c_prod + 0.05 * spacing_mult * wm_eff)
            it.rigidity = min(0.85, it.rigidity + 0.11)
            it.slot_flex = min(0.22, it.slot_flex + 0.01)

        elif mode == L2InteractionMode.L2_P1_PSER_SLOT:
            # Progressive Slot Erasure + Dynamic Variant Generation: directly breaks L2-02 rigidity!
            slot_bonus = 1.25 if is_new_slot else 0.85
            it.h_rec = min(1.6, it.h_rec + 0.44 * wm_eff)
            it.c_rec = min(1.4, it.c_rec + 0.20 * spacing_mult * wm_eff * rest_mult)
            it.c_prod = min(1.4, it.c_prod + 0.14 * spacing_mult * wm_eff * slot_bonus)
            if it.chunk_type != ChunkType.OPAQUE_IDIOM:
                it.slot_flex = min(1.0, it.slot_flex + (0.22 if is_new_slot else 0.06))
                it.rigidity = max(0.0, it.rigidity - 0.12)
            else:
                # On opaque idioms, slot erasure acts like standard chunk retrieval (less flex gain)
                it.slot_flex = min(0.65, it.slot_flex + 0.06)
            it.calque_trace = max(0.02, it.calque_trace - 0.05)

        elif mode in (L2InteractionMode.L2_P2_ASP_CALQUE_GATED, L2InteractionMode.L2_P2_ASP_CALQUE_UNGATED):
            # L2-03 Maturity Gate: exposing immature traces to L1 calque distractors SPIKES calque_trace!
            is_mature = (it.c_rec >= 0.32 or it.exposures >= 2) and it.calque_trace < 0.75
            if mode == L2InteractionMode.L2_P2_ASP_CALQUE_UNGATED and not is_mature:
                # Negative suggestion / false-memory calque fossilization penalty!
                it.calque_trace = min(1.0, it.calque_trace + 0.26 * (0.6 + 0.4 * it.l1_propensity))
                it.c_prod = max(0.0, it.c_prod - 0.05)
                it.h_rec = min(1.6, it.h_rec + 0.12)
            elif is_mature:
                # Mature error-spotting powerfully extinguishes L1 calque interference!
                it.calque_trace = max(0.01, it.calque_trace - 0.24 * rest_mult)
                it.c_rec = min(1.4, it.c_rec + 0.19 * spacing_mult * wm_eff * rest_mult)
                it.c_prod = min(1.4, it.c_prod + 0.13 * spacing_mult * wm_eff * rest_mult)
                it.slot_flex = min(1.0, it.slot_flex + 0.08)
            else:
                # Even gated mode pays a mild penalty if called prematurely by a sloppy policy
                it.calque_trace = min(1.0, it.calque_trace + 0.14)
                it.c_rec = min(1.4, it.c_rec + 0.08 * wm_eff)

        elif mode == L2InteractionMode.L2_P3_CMTF_FRAME:
            # Frame-partner relational folding: strong on compositional collocations/phrasals,
            # wasteful / slight extraneous overload on opaque idioms (frame_id == -1)!
            valid_partner = (
                partner_id is not None
                and partner_id in self.items
                and partner_id != item_id
                and it.frame_id >= 0
                and self.items[partner_id].frame_id == it.frame_id
            )
            if valid_partner:
                it.h_rec = min(1.6, it.h_rec + 0.42 * wm_eff)
                it.c_rec = min(1.4, it.c_rec + 0.24 * spacing_mult * wm_eff * rest_mult)
                it.c_prod = min(1.4, it.c_prod + 0.12 * spacing_mult * wm_eff)
                it.slot_flex = min(1.0, it.slot_flex + 0.18)
                it.rigidity = max(0.0, it.rigidity - 0.08)
                # Partner also receives gentle cross-frame cortical co-consolidation
                p_it = self.items[partner_id]  # type: ignore[index]
                p_it.c_rec = min(1.4, p_it.c_rec + 0.06 * wm_eff)
                p_it.slot_flex = min(1.0, p_it.slot_flex + 0.05)
            else:
                # Forced CMTF on opaque idiom or unrelated partner -> spatial/frame overload!
                it.h_rec = min(1.6, it.h_rec + 0.20 * wm_eff)
                it.c_rec = min(1.4, it.c_rec + 0.07 * wm_eff)
                time_cost_sec += 4.5  # extraneous cognitive load cost

        elif mode in (L2InteractionMode.L2_P4_NMPH_MINIMAL_PAIR, L2InteractionMode.L2_P4_SAMESCREEN_CONFUSABLE):
            a_val = coactivation_a if coactivation_a > 0.0 else (
                0.85 if mode == L2InteractionMode.L2_P4_SAMESCREEN_CONFUSABLE else 0.45
            )
            nmph = self.nmph_plasticity(a_val)
            if nmph >= 0.0:
                # Moderate co-activation -> orthogonal repulsion suppresses L1 & L2 collocation interference!
                it.h_rec = min(1.6, it.h_rec + 0.40 * wm_eff)
                it.c_rec = min(1.4, it.c_rec + (0.17 + 0.08 * nmph) * spacing_mult * wm_eff)
                it.c_prod = min(1.4, it.c_prod + (0.11 + 0.06 * nmph) * spacing_mult * wm_eff)
                it.calque_trace = max(0.01, it.calque_trace - 0.20 * nmph)
                it.slot_flex = min(1.0, it.slot_flex + 0.09 * nmph)
            else:
                # High co-activation (a_j >= 0.75) -> Same-Screen Blending Trap!
                it.calque_trace = min(1.0, it.calque_trace + 0.24 * abs(nmph))
                it.c_rec = max(0.0, it.c_rec - 0.04 * abs(nmph))
                it.c_prod = max(0.0, it.c_prod - 0.06 * abs(nmph))

        elif mode == L2InteractionMode.L2_P5_PROD_RT_LADDER:
            # Timed active production ladder: directly trains c_prod and lowers retrieval RT (breaks L2-04!)
            it.h_rec = min(1.6, it.h_rec + 0.38 * wm_eff)
            it.c_rec = min(1.4, it.c_rec + 0.16 * spacing_mult * wm_eff * rest_mult)
            it.c_prod = min(1.4, it.c_prod + 0.26 * spacing_mult * wm_eff * rest_mult)
            it.calque_trace = max(0.01, it.calque_trace - 0.08)
            it.slot_flex = min(1.0, it.slot_flex + (0.10 if is_new_slot else 0.03))
            it.rigidity = max(0.0, it.rigidity - 0.04)

        it.last_t_days = t_days
        it.last_practice_days = t_days
        it.exposures += 1

        # Derive sanitized 1..4 rating strictly from behavioral outcomes (recalled_rec, recalled_prod, rt_ms)
        if not recalled_rec:
            rating = 1
        elif not recalled_prod or calque_err:
            rating = 2
        elif rt_ms <= 1900.0:
            rating = 4
        else:
            rating = 3

        return L2InteractionResult(
            item_id=item_id,
            recalled_rec=recalled_rec,
            recalled_prod=recalled_prod,
            rating=rating,
            rt_ms=round(rt_ms, 1),
            time_cost_sec=round(time_cost_sec, 2),
            calque_error=calque_err,
            slot_variant_id=slot_variant_id,
        )

    def step_sleep(self, t_night: float, sleep_hours: float = 7.5) -> None:
        """Overnight passive systems consolidation (transfers a fraction of h_rec -> c_rec)."""
        gain_scale = 0.085 * min(1.0, sleep_hours / 7.5)
        for it in self.items.values():
            if it.exposures == 0:
                continue
            self._decay_item(it, t_night)
            if it.h_rec > 0.05:
                delta_c = gain_scale * it.h_rec * (1.0 - 0.35 * it.intrinsic_diff)
                it.c_rec = min(1.4, it.c_rec + delta_c)
                it.c_prod = min(1.4, it.c_prod + 0.25 * delta_c)
            it.last_t_days = t_night

    def evaluate_all(self, t_days: float) -> dict[str, float]:
        """Evaluate global R_rec, R_prod, Xfer, Calque_Err, and idiom/colloc breakdown."""
        r_recs: list[float] = []
        r_prods: list[float] = []
        xfers: list[float] = []
        calqs: list[float] = []
        idiom_prods: list[float] = []
        colloc_xfers: list[float] = []
        for it in self.items.values():
            pr, pp, xf, ce, _rt = self._recall_probs(it, t_days)
            r_recs.append(pr)
            r_prods.append(pp)
            xfers.append(xf)
            calqs.append(ce)
            if it.chunk_type == ChunkType.OPAQUE_IDIOM:
                idiom_prods.append(pp)
            else:
                colloc_xfers.append(xf)
        n = float(len(r_recs))
        return {
            "R_rec": sum(r_recs) / n,
            "R_prod": sum(r_prods) / n,
            "Xfer": sum(xfers) / n,
            "Calque_Err": sum(calqs) / n,
            "Idiom_R_prod": sum(idiom_prods) / max(1, len(idiom_prods)),
            "Colloc_Xfer": sum(colloc_xfers) / max(1, len(colloc_xfers)),
        }
