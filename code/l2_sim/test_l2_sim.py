"""Unit tests verifying all 4 L2 cognitive-science physical traps and anti-cheat contract."""

from __future__ import annotations

import unittest

from l2_sim.bilingual_world import (
    BilingualChunkWorld,
    ChunkType,
    L2InteractionMode,
    L2PublicObservation,
)


class TestBilingualChunkWorld(unittest.TestCase):
    def test_workload_composition_and_sanitized_metadata(self) -> None:
        w = BilingualChunkWorld(seed=101)
        self.assertEqual(w.n_items, 240)
        meta = w.get_public_metadata()
        self.assertEqual(len(meta), 240)
        counts = {ct.value: 0 for ct in ChunkType}
        for m in meta.values():
            counts[m["chunk_type"]] += 1
            # Zero latent fields leaked in public metadata
            for forbidden in ("h_rec", "c_rec", "c_prod", "calque_trace", "l1_propensity", "slot_flex"):
                self.assertNotIn(forbidden, m)
        self.assertEqual(counts[ChunkType.TRANSPARENT_COLLOC.value], 120)
        self.assertEqual(counts[ChunkType.SEMI_PHRASAL_VERB.value], 60)
        self.assertEqual(counts[ChunkType.OPAQUE_IDIOM.value], 60)

    def test_l2_01_cowan_4_slot_wm_overload_and_time_tax(self) -> None:
        # Tokens <= 4 have wm_eff=1.0; tokens > 4 suffer sharp overload
        self.assertEqual(BilingualChunkWorld.wm_overload_factor(3), 1.0)
        self.assertEqual(BilingualChunkWorld.wm_overload_factor(4), 1.0)
        self.assertLess(BilingualChunkWorld.wm_overload_factor(7), 0.35)
        self.assertLess(BilingualChunkWorld.wm_overload_factor(9), 0.15)

        # Overlong 7-tok chunk must cost MORE time AND build LESS cortical trace than 3-tok static chunk
        w_ok = BilingualChunkWorld(seed=101)
        w_ov = BilingualChunkWorld(seed=101)
        r_ok = w_ok.interact(0, 1.0, L2InteractionMode.STATIC_CHUNK, chunk_tokens=3)
        r_ov = w_ov.interact(0, 1.0, L2InteractionMode.OVERLONG_CHUNK_7TOK, chunk_tokens=7)
        self.assertGreater(r_ov.time_cost_sec, r_ok.time_cost_sec + 5.0)
        self.assertLess(w_ov.items[0].c_rec, w_ok.items[0].c_rec)

    def test_l2_02_frozen_slot_rigidity_vs_pser_slot(self) -> None:
        w_static = BilingualChunkWorld(seed=101)
        w_pser = BilingualChunkWorld(seed=101)
        for day in range(1, 6):
            w_static.interact(0, float(day), L2InteractionMode.STATIC_CHUNK, slot_variant_id=0)
            w_pser.interact(0, float(day), L2InteractionMode.L2_P1_PSER_SLOT, slot_variant_id=day)
        _, _, xfer_static, _, _ = w_static._recall_probs(w_static.items[0], 10.0)
        _, _, xfer_pser, _, _ = w_pser._recall_probs(w_pser.items[0], 10.0)
        self.assertGreater(w_static.items[0].rigidity, 0.35)
        self.assertGreater(xfer_pser, xfer_static + 0.15)

    def test_l2_03_l1_calque_ungated_and_samescreen_traps(self) -> None:
        # 1. Ungated ASP on immature item spikes calque_trace
        w_ung = BilingualChunkWorld(seed=101)
        calq_before = w_ung.items[125].calque_trace
        w_ung.interact(125, 0.5, L2InteractionMode.L2_P2_ASP_CALQUE_UNGATED)
        self.assertGreater(w_ung.items[125].calque_trace, calq_before + 0.15)

        # 2. Mature gated ASP suppresses calque_trace
        w_gat = BilingualChunkWorld(seed=101)
        w_gat.interact(125, 0.5, L2InteractionMode.L2_P1_PSER_SLOT, slot_variant_id=1)
        w_gat.interact(125, 2.0, L2InteractionMode.L2_P1_PSER_SLOT, slot_variant_id=2)
        calq_pre_asp = w_gat.items[125].calque_trace
        w_gat.interact(125, 4.0, L2InteractionMode.L2_P2_ASP_CALQUE_GATED, post_trial_rest_sec=4.0)
        self.assertLess(w_gat.items[125].calque_trace, calq_pre_asp - 0.10)

        # 3. Same-screen confusable (a_j=0.85) spikes calque vs moderate NMPH (a_j=0.45) suppresses it
        w_ss = BilingualChunkWorld(seed=101)
        w_nm = BilingualChunkWorld(seed=101)
        w_ss.interact(125, 1.0, L2InteractionMode.L2_P4_SAMESCREEN_CONFUSABLE, coactivation_a=0.85)
        w_nm.interact(125, 1.0, L2InteractionMode.L2_P4_NMPH_MINIMAL_PAIR, coactivation_a=0.45)
        self.assertGreater(w_ss.items[125].calque_trace, w_nm.items[125].calque_trace + 0.25)

    def test_l2_04_receptive_productive_asymmetry_and_rt(self) -> None:
        w_iso = BilingualChunkWorld(seed=101)
        w_lad = BilingualChunkWorld(seed=101)
        for day in range(1, 7):
            w_iso.interact(5, float(day), L2InteractionMode.ISOLATED_FLASHCARD)
            w_lad.interact(5, float(day), L2InteractionMode.L2_P5_PROD_RT_LADDER, post_trial_rest_sec=2.0)
        pr_iso, pp_iso, _, _, rt_iso = w_iso._recall_probs(w_iso.items[5], 12.0)
        pr_lad, pp_lad, _, _, rt_lad = w_lad._recall_probs(w_lad.items[5], 12.0)
        # Receptive exceeds productive on isolated flashcards
        self.assertGreater(pr_iso, pp_iso + 0.15)
        # Timed production ladder dramatically raises R_prod and lowers expected RT
        self.assertGreater(pp_lad, pp_iso + 0.25)
        self.assertLess(rt_lad, rt_iso - 500.0)

    def test_cmtf_frame_overload_on_opaque_idiom(self) -> None:
        w = BilingualChunkWorld(seed=101)
        idiom_id = 200  # opaque idiom (frame_id == -1)
        self.assertEqual(w.items[idiom_id].frame_id, -1)
        r = w.interact(idiom_id, 1.0, L2InteractionMode.L2_P3_CMTF_FRAME, partner_id=201)
        # Pays extraneous load penalty (> 20s)
        self.assertGreater(r.time_cost_sec, 20.0)

    def test_sleep_decay_non_compounding(self) -> None:
        w = BilingualChunkWorld(seed=101)
        for d in range(1, 8):
            w.interact(0, float(d), L2InteractionMode.L2_P5_PROD_RT_LADDER, slot_variant_id=d, post_trial_rest_sec=2.0)
        for d in range(8, 68):
            w.step_sleep(float(d) + 0.92, sleep_hours=7.5)
        # After 60 days of zero study, cortical trace must NOT have been double-decayed to 0
        self.assertGreater(w.items[0].c_rec, 0.15)
        self.assertGreater(w.items[0].c_prod, 0.10)


if __name__ == "__main__":
    unittest.main()
