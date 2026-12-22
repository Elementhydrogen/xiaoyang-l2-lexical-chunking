"""Decompose the paired, fixed-order follow-up by seed and item."""
from concurrent.futures import ProcessPoolExecutor
import json
from statistics import fmean
from unittest.mock import patch

import l2_robust_order as order

ROOT = order.ROOT
EPS = (0., .001, .01, .1, .5)
VIEWS = ("timed", "ungated")


def replay(task):
    seed, setting, expected = task
    traces = []

    class Capture(order.GridWorld):
        def evaluate_all(self, day):
            result = super().evaluate_all(day)
            if day in (30, 60):
                if self.item_ids != list(range(240)):
                    raise ValueError("Item IDs changed")
                deadline = self.rt_deadline_ms
                try:
                    readings = []
                    for ms in (deadline, 100000):
                        self.rt_deadline_ms = ms
                        readings.append([self._recall_probs(self.items[i], day)[1] for i in self.item_ids])
                    traces.append(readings)
                finally:
                    self.rt_deadline_ms = deadline
            return result

    with patch.object(order, "GridWorld", Capture):
        arms = order.trial((seed, setting, None))
    if arms != expected or list(arms) != ["SSPP", "SPSP"] or len(traces) != 4:
        raise RuntimeError("Archived replicate or order mismatch")
    out = {}
    for k, key in enumerate(VIEWS):
        pairs = [[100*(a-b), 100*(c-d)] for a, c, b, d in zip(*(v[k] for v in traces), strict=True)]
        if not k:
            for j, day in enumerate(("30", "60")):
                target = 100*(arms["SSPP"][day]["R_prod"] - arms["SPSP"][day]["R_prod"])
                if abs(fmean(p[j] for p in pairs) - target) > 1e-10:
                    raise ValueError("Item sum mismatch")
        out[key] = pairs
    return dict(seed=seed, **out)


def total(pairs, n):
    scores = [sum(r[j] for r in pairs) / n for j in (0, 1)]
    return dict(count=len(pairs), D30=scores[0], D60=scores[1], change=scores[1]-scores[0])


def decompose(groups):
    pairs = [p for group in groups for p in group]
    n = len(pairs)
    out = dict(n=n, all_items=total(pairs, n))
    for eps in EPS:
        parts = {k: [] for k in ("+-", "-+", "++", "--", "other")}
        for p in pairs:
            signs = "".join("+" if v > eps else "-" if v < -eps else "0" for v in p)
            parts[signs if "0" not in signs else "other"].append(p)
        out[str(eps)] = {k: total(part, n) for k, part in parts.items()}
        for field in ("D30", "D60", "change"):
            if abs(sum(r[field] for r in out[str(eps)].values())-out["all_items"][field]) > 1e-10:
                raise ValueError("Contribution mismatch")
    return out


def analyze(rows, view):
    groups = [r[view] for r in rows]
    reversed_groups = [g for g in groups if sum(a for a,b in g) > 0 > sum(b for a,b in g)]
    out = dict(reversals=len(reversed_groups), full=decompose(groups))
    def still_reversed(g):
        kept = [(a, b) for a, b in g if not a > 0 > b]
        return sum(a for a, _ in kept) > 0 > sum(b for _, b in kept)
    out["after_zeroing_flips"] = sum(map(still_reversed, groups))
    out["retained_reversals"] = sum(map(still_reversed, reversed_groups))
    if reversed_groups:
        out["conditional"] = decompose(reversed_groups)
        out["with_item_flip"] = sum(any(a > 0 > b for a, b in g) for g in reversed_groups)
    return out


if __name__ == "__main__":
    data = json.loads((ROOT / "data/l2_robust_order.json").read_text())["followup_rows"]
    if [r["seed"] for r in data] != list(order.FOLLOWUP):
        raise ValueError("Unexpected follow-up seeds")
    result = dict(units="SSPP - SPSP, percentage points, paired D30/D60 ordered by item_id",
                  cutoffs=EPS, summary={}, episodes={})
    with ProcessPoolExecutor(max_workers=4) as pool:
        for setting in order.CROSS:
            rows = list(pool.map(replay, [(r["seed"], setting, r["settings"][setting]) for r in data]))
            result["summary"][setting] = {view: analyze(rows, view) for view in VIEWS}
            result["episodes"][setting] = rows
    (ROOT / "data/l2_order_items.json").write_text(json.dumps(result, allow_nan=False) + "\n")
