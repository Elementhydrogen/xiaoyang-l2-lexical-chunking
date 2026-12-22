"""Single-process development replay. Use OPENBLAS_NUM_THREADS=1. Writes no files."""
import json
from statistics import fmean
from time import perf_counter

import numpy as np

import l2_adaptive_order as study


def reference(obs, spsp, sspp, rules):
    """Original scalar algorithm. Re-rank per rule and average the assigned paths."""
    values = []
    for rule in rules:
        chosen = study.decide(obs, rule)
        values.append(fmean(sspp[i] if i in chosen else spsp[i] for i in range(len(obs))))
    return values


def main():
    saved = json.loads((study.ROOT/"data/l2_adaptive_order.json").read_text())
    dense = [(metric, n) for metric in study.RANKINGS for n in range(1, 241)]
    seconds = dict(paths=0., scalar27=0., batch27=0., scalar720=0., batch720=0.)
    largest = 0.
    rows = []
    for seed, stored in zip(study.DEV, saved["development"], strict=True):
        if seed != stored["seed"]:
            raise ValueError("Unexpected development seed")
        settings = {}
        for setting in study.WORLD:
            start = perf_counter()
            first, a, obs, _, state = study.simulate(seed, setting, "SPSP", None)
            second, b, obs2, _, state2 = study.simulate(seed, setting, "SSPP", None)
            seconds["paths"] += perf_counter()-start
            if (obs, state) != (obs2, state2):
                raise ValueError("Mismatched observations or random streams")
            start = perf_counter()
            old = reference(obs, a, b, study.POLICIES)
            seconds["scalar27"] += perf_counter()-start
            start = perf_counter()
            new = study.candidate_scores(obs, a, b)
            seconds["batch27"] += perf_counter()-start
            start = perf_counter()
            full = reference(obs, a, b, dense)
            seconds["scalar720"] += perf_counter()-start
            start = perf_counter()
            scores = study.prefix_scores(obs, a, b)[:, 1:].ravel().tolist()
            seconds["batch720"] += perf_counter()-start
            settings[setting] = [first["D60"], second["D60"], *new]
            for actual, expected in [(new, old), (scores, full),
                                     (settings[setting], stored["settings"][setting])]:
                np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-10)
                largest = max(largest, max(abs(np.subtract(actual, expected))))
        rows.append(dict(seed=seed, settings=settings))
    selected = study.select(rows)
    if (list(selected["rule"]) != saved["selected"]["rule"] or
            selected["mix_count"] != saved["selected"]["mix_count"]):
        raise ValueError("Different selected rule or random quota")
    print("Locked", selected["rule"], selected["mix_count"], "max error (pp)", largest)
    print("Seconds (excluding archive checks, startup and I/O)", seconds)
    for count in ("27", "720"):
        old, new = seconds["scalar"+count], seconds["batch"+count]
        print(count, "scoring speedup", old/new,
              "with paths", (old+seconds["paths"])/(new+seconds["paths"]))


if __name__ == "__main__":
    main()
