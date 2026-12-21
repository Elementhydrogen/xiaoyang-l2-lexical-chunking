"""Exploratory second correction after renewed literal translation errors."""
import json
from concurrent.futures import ProcessPoolExecutor
from l2_delayed_retrieval import (DelayedPolicy, M, L2PolicyAction, ROOT, compare, simulate)
from l2_format_robustness import BilingualChunkWorld, WeakerCorrection, WeakerProduction, WeakerSlots


class ErrorRetry(DelayedPolicy):
    def _select_mups_mode(self, iid, t_days, remaining_sec):
        s = self.states[iid]
        if s.last_calque_err and s.nmph_drills == 1 and remaining_sec >= 16:
            return L2PolicyAction(iid, M.L2_P4_NMPH_MINIMAL_PAIR, coactivation_a=0.45)
        return super()._select_mups_mode(iid, t_days, remaining_sec)


if __name__ == "__main__":
    records = {}
    settings = [("HH", BilingualChunkWorld), ("PP", BilingualChunkWorld),
                ("PP", WeakerSlots), ("PP", WeakerProduction), ("PP", WeakerCorrection)]
    with ProcessPoolExecutor(max_workers=7) as pool:
        for clock, model in settings:
            name = clock + "_" + model.__name__
            arms = {}
            for group, arm, policy in (("v3", "v3", DelayedPolicy),
                                       ("format", "format", DelayedPolicy),
                                       ("retry", "format", ErrorRetry)):
                tasks = [(s, clock, arm, model, policy) for s in range(1901, 1933)]
                arms[group] = list(pool.map(simulate, tasks))
                print(name, group, flush=True)
            records[name] = arms
    (ROOT / "data/l2_error_retry.json").write_text(
        json.dumps(dict(summary=compare(records), episodes=records), allow_nan=False) + "\n",
        encoding="utf-8")
