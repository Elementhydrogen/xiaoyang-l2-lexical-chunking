"""Holdout stress checks for the exercise-format candidate under weaker gains."""
import json
from concurrent.futures import ProcessPoolExecutor
from copy import copy
from statistics import fmean

from l2_delayed_retrieval import BilingualChunkWorld, M, ROOT, compare, simulate


class Attenuated(BilingualChunkWorld):
    """Scale realized increments after saturation, relative to the decayed state."""
    affected = ()

    def interact(self, item_id, t_days, mode, **kwargs):
        if mode not in self.affected:
            return super().interact(item_id, t_days, mode, **kwargs)
        before = copy(self.items[item_id])
        self._decay_item(before, t_days)
        response = super().interact(item_id, t_days, mode, **kwargs)
        item = self.items[item_id]
        for field in ("h_rec", "c_rec", "c_prod", "slot_flex", "rigidity", "calque_trace"):
            baseline = getattr(before, field)
            setattr(item, field, baseline + .75 * (getattr(item, field) - baseline))
        return response


class WeakerSlots(Attenuated):
    affected = (M.L2_P1_PSER_SLOT,)


class WeakerProduction(Attenuated):
    affected = (M.L2_P5_PROD_RT_LADDER,)


class WeakerCorrection(Attenuated):
    affected = (M.L2_P4_NMPH_MINIMAL_PAIR,)


if __name__ == "__main__":
    records = {}
    with ProcessPoolExecutor(max_workers=6) as pool:
        for model in (BilingualChunkWorld, WeakerSlots, WeakerProduction, WeakerCorrection):
            arms = {}
            for arm in ("v3", "format", "combined"):
                arms[arm] = list(pool.map(simulate, [(s, "PP", arm, model) for s in range(1801, 1825)]))
                print(model.__name__, arm, *[round(100*fmean(r["60"][k] for r in arms[arm]), 4)
                                            for k in ("R_prod", "Xfer", "Calque_Err")], flush=True)
            records[model.__name__] = arms
    (ROOT / "data/l2_format_robustness.json").write_text(
        json.dumps(dict(summary=compare(records), episodes=records), allow_nan=False) + "\n",
        encoding="utf-8")
