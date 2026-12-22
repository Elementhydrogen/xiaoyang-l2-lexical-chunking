"""Paired, fixed-endpoint staggered practice study. Run with Python 3 and NumPy."""
import json
import random
from collections import defaultdict, Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from l2_review_calendar import CalendarWorld, GRID, MODES, ROOT, WORLDS, run

A = (0, 12, 18, 24, 54)
B = (0, 18, 24, 36, 54)
C = (0, 18, 24, 30, 54)
ARMS = {"mixed": (A, B), "balanced": (C, C), "matched": (C, B), "A": (A, A), "B": (B, B)}
DAYS = (30, 45, 90, 120)
CELLS = [(world, day) for world in WORLDS for day in DAYS[:3]]
METRICS = ("R_prod", "Xfer")


def events(plans):
    days = defaultdict(list)
    for index in range(240):
        batch, j = divmod(index, 40)
        for cycle, start in enumerate(plans[int(j >= 11)]):
            days[start + batch].append((j, index, cycle))
    for day, group in days.items():
        group.sort()
        assert len({j for j, _, _ in group}) == len(group) <= 40
    assert max(days) == 59 and sum(map(len, days.values())) == 1200
    expected = {40: 30} if plans[0] == plans[1] else {40: 24, 11: 6, 29: 6}
    assert Counter(map(len, days.values())) == expected
    return days


CALENDARS = {arm: events(plans) for arm, plans in ARMS.items()}


def trial(seed):
    source = CalendarWorld(seed=seed, separate_spacing_clock=True)
    items = list(source.item_ids)
    random.Random(31 * seed).shuffle(items)
    assert len(set(items)) == len(items) == 240
    # Preserve single-route draws exactly. Each interaction uses three uniforms
    # and a Gaussian. getstate includes the cached second Gaussian.
    rng = source.rng
    states = {}
    for cycle in range(5):
        for item in items:
            states[item, cycle] = rng.getstate()
            for _ in range(3):
                rng.random()
            rng.gauss(0, 240)
    results = {
        model: {arm: play(seed, items, states, model, calendar)
                for arm, calendar in CALENDARS.items()} for model in WORLDS}
    # Post hoc mechanism check. No cross-item updates in this recipe means a
    # mixed route should reproduce the corresponding pure-route subgroups.
    for arms in results.values():
        for arm, routes in (("mixed", ("A", "B")), ("matched", ("balanced", "B"))):
            for day in DAYS:
                for group, single in enumerate(routes):
                    assert arms[arm]["parts"][day][group] == arms[single]["parts"][day][group]
    return dict(seed=seed, results=results)


def play(seed, items, states, model, calendar):
    w = CalendarWorld(seed=seed, separate_spacing_clock=True)
    w.condition = model
    daily = []
    counts = Counter()
    scores, parts = {}, {}
    max_slot = 0
    for day in range(120):
        used = 0
        for j, index, cycle in calendar.get(day, ()):
            item = items[index]
            assert w.items[item].exposures == cycle
            assert j == index % 40
            if cycle in (0, 4):
                assert day == index // 40 + (54 if cycle else 0)
            w.rng.setstate(states[item, cycle])
            code = "ISPSP"[cycle]
            res = w.interact(item, day + .75 + j * 18 / 86400,
                             MODES[code], slot_variant_id=cycle)
            counts[code] += 1
            cost = round(100 * res.time_cost_sec) + (80 if code == "P" else 0)
            assert 0 < cost <= 1800
            max_slot = max(max_slot, cost)
            used += cost
        assert used <= 72000
        daily.append(used)
        w.step_sleep(day + .92)
        if day + 1 in DAYS:
            values = w.evaluate_all(day + 1)
            scores[day + 1] = {k: 100 * values[k] for k in METRICS}
            parts[day + 1] = []
            for group in (0, 1):
                probs = [w._recall_probs(w.items[item], day + 1)
                         for i, item in enumerate(items) if int(i % 40 >= 11) == group]
                assert len(probs) == (66, 174)[group]
                parts[day + 1].append({k: 100 * sum(v[j] for v in probs)/len(probs)
                                      for j, k in enumerate(METRICS, 1)})
            for k in METRICS:
                left, right = parts[day + 1]
                assert abs((11*left[k]+29*right[k])/40-scores[day + 1][k]) < 1e-10
    assert all(it.exposures == 5 for it in w.items.values())
    assert counts == {"I": 240, "S": 480, "P": 480}
    return dict(percent=scores, parts=parts, mode_counts=counts,
                daily_seconds=[t/100 for t in daily[:60]],
                seconds=sum(daily)/100, max_day=max(daily)/100,
                max_slot=max_slot/100)


def interval(point, draws):
    return dict(pp=float(point), ci95=np.quantile(draws, [.025, .975]).tolist())


def analyze(rows, targets):
    n = len(rows)
    assert [r["seed"] for r in rows] == list(range(rows[0]["seed"], rows[0]["seed"] + n))
    draws = np.random.default_rng(7123).integers(n, size=(5000, n))
    # Each weight row resamples complete seeds across every arm, world and date.
    weights = np.array([np.bincount(row, minlength=n) for row in draws]) / n
    regrets, scores, summary = {}, {}, {}
    for arm in ARMS:
        scores[arm] = {}
        summary[arm] = {}
        for model in WORLDS:
            episodes = [r["results"][model][arm] for r in rows]
            means = {}
            for d in DAYS:
                means[d] = {}
                for k in METRICS:
                    values = np.array([e["percent"][d][k] for e in episodes])
                    scores[arm][model, d, k] = values
                    means[d][k] = float(values.mean())
            summary[arm][model] = dict(mean_percent=means,
                mean_seconds=float(np.mean([e["seconds"] for e in episodes])),
                max_day=max(e["max_day"] for e in episodes),
                max_slot=max(e["max_slot"] for e in episodes))
        x = np.column_stack([scores[arm][m, d, "R_prod"] for m, d in CELLS])
        gaps = targets - x.mean(axis=0)
        regrets[arm] = (float(gaps.max()), (targets - weights @ x).max(axis=1))
        summary[arm].update(max_gap_pp=regrets[arm][0], worst=CELLS[int(gaps.argmax())])
    contrasts = {}
    for arm in ARMS:
        if arm == "mixed":
            continue
        differences = {}
        for (m, d, k), x in scores["mixed"].items():
            diff = x - scores[arm][m, d, k]
            differences[f"{m}_{d}_{k}"] = interval(diff.mean(), weights @ diff)
        contrasts[arm] = dict(max_gap=interval(regrets["mixed"][0]-regrets[arm][0],
                                               regrets["mixed"][1]-regrets[arm][1]),
                              differences=differences)
    return dict(summary=summary, mixed_minus=contrasts, episodes=rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to retain design checks")
    source = json.loads((ROOT/"data/l2_review_calendar.json").read_text())
    # Check that reseeding per item-cycle preserves the single-route streams.
    check = trial(4101)["results"]
    for model in WORLDS:
        for arm in ("A", "B", "balanced"):
            row = run((4101, model, ARMS[arm][0]))
            got = check[model][arm]
            assert got["seconds"] == row["seconds"]
            for d in DAYS:
                for k in METRICS:
                    assert got["percent"][d][k] == 100*row["scores"][str(d)][k]
    grid = source["development"]
    assert [tuple(r["starts"]) for r in grid] == GRID and tuple(source["plans"]["balanced"]) == C
    best = {f"{m}_{d}": max(100*r[f"{m}_{d}"] for r in grid) for m, d in CELLS}
    result = dict(plans=ARMS, split=[11, 29], targets_percent=best, bootstrap_seed=7123,
                  draws=5000, costs={arm: dict(active_days=len(cal), reserved_seconds=21600,
                  actions_by_day=[len(cal.get(d, ())) for d in range(60)],
                  startup_seconds=len(cal)*30, unused_window_seconds=len(cal)*720-21600)
                  for arm, cal in CALENDARS.items()})
    # Introduction times by shuffled index; invariant across all plans and worlds.
    result["intro_days"] = [i//40 + .75 + (i%40)*18/86400 for i in range(240)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for label, start in [("replication", 3501), ("primary", 4101)]:
            rows = list(pool.map(trial, range(start, start+32)))
            result[label] = analyze(rows, np.array(list(best.values())))
            print(label, {k: v["max_gap"] for k, v in result[label]["mixed_minus"].items()}, flush=True)
    (ROOT/"data/l2_staggered.json").write_text(json.dumps(result, allow_nan=False)+"\n")
