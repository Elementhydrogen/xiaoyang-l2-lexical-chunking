"""Paired fixed calendars for the incremental return of a last-day P."""
import json
import random

import numpy as np

import l2_net_return as net
from l2_delayed_retrieval import L2PolicyAction
from l2_order_control import MODES

SEEDS = range(8801, 8825)
HISTORIES = ("base_1", "none_1", "fail_1")
STARTS = {"early": (0, 6, 12, 23), "late": (0, 6, 17, 23)}
RULES = ("long", "short")
OUTPUT = net.ROOT/"data/l2_history_calendar.json"


def source_table():
    src = json.loads((net.ROOT/"data/l2_net_return.json").read_text())
    if src["tag"] != net.tag() or set(SEEDS).intersection(src["development"]+src["test"]):
        raise ValueError("Check frozen model and seeds")
    return {tuple(k): (n, v) for k, n, v in src["table"]}


def calendar(seed, history, starts):
    params, scale = net.WORLD[history]
    w = net.GridWorld(seed=seed, separate_spacing_clock=True, params=params)
    w.production_tau_scale = scale
    p = net.DelayedPolicy()
    p.reset(w.item_ids, w.get_public_metadata(), w.get_frame_graph(noisy=True), seed*37+11)
    items = list(w.item_ids)
    random.Random(31*seed).shuffle(items)
    plan = {start+j: (r, j) for r, start in enumerate(starts) for j in range(6)}
    daily, streams = [], []
    for day in range(29):
        used = 0
        p.start_day(day)
        if day in plan:
            r, j = plan[day]
            code = "ISPS"[r]
            # The same item has the same ordinal position and draw in either calendar.
            w.rng.seed(seed*100+6*r+j)
            for k, i in enumerate(items[40*j:40*(j+1)]):
                t = day+.75+18*k/86400
                obs = w.interact(i, t, MODES[code], slot_variant_id=r)
                fee = round(10*obs.time_cost_sec)+(8 if code == "P" else 0)
                if not 0 < fee <= 180:
                    raise ValueError("Slot overflow")
                used += fee
                p.observe(t, L2PolicyAction(i, MODES[code], slot_variant_id=r), obs)
            streams.append(net.digest(w.rng.getstate()))
        daily.append(used/10)
        w.step_sleep(day+.92)
    if len(streams) != 24 or max(daily) > 720 or any(
            w.items[i].exposures != 4 or p.states_v2[i].reps != 4 or
            w.items[i].last_practice_days != p.states_v2[i].last_review or
            p.states_v2[i].slot_counter != 3 for i in items):
        raise ValueError("Dose, context or clock mismatch")
    w.params, final_scale = net.WORLD["base_1"]
    if final_scale != scale:
        raise ValueError("Unexpected decay change")
    w.rng.seed(seed*100+29)
    ids = list(w.item_ids)
    random.Random(seed*73+19).shuffle(ids)
    return w, p, ids, daily, streams


def signs(values):
    a, b = values[:, 0], values[:, 1]
    return dict(plus_minus=int(((a > net.EPS) & (b < -net.EPS)).sum()),
                minus_plus=int(((a < -net.EPS) & (b > net.EPS)).sum()))


def paired(seed, history, table):
    row = dict(seed=seed, history=history)
    gains = {}
    for name, starts in STARTS.items():
        w, p, ids, daily, streams = calendar(seed, history, starts)
        public = net.features(p, ids)
        masks = net.policies(public, table)
        anchor = (ids, public[0], public[1].tolist(), streams, [masks[k].tolist() for k in RULES])
        if name == "early":
            first = anchor
        elif anchor != first:
            raise ValueError("Different items, public keys, gaps, draws or allocations")
        base, active, cost, stream = net.paths(w, p, ids)
        if name == "early":
            last_stream = stream
        elif stream != last_stream:
            raise ValueError("Different last-day draws")
        diff = active-base
        gains[name] = diff
        spent = sum(daily)
        cell = dict(skip=[*base.mean(0), spent], all_gain=diff.mean(0).tolist(), daily=daily)
        for rule in RULES:
            mask = masks[rule]
            if not (mask.reshape(40, 6).sum(1) == 1).all() or cost[mask].sum() > 720+net.EPS:
                raise ValueError("Last day budget or allocation")
            scores = np.where(mask[:, None], active, base)
            if seed == SEEDS.start:
                direct, bill, end = net.replay(w, p, ids, mask)
                if end != stream or not np.array_equal(direct, scores) or not np.array_equal(bill, cost*mask):
                    raise ValueError("Direct replay mismatch")
            cell[rule] = [*scores.mean(0), spent+cost[mask].sum()]
            cell[rule+"_gain"] = diff[mask].mean(0).tolist()
            np.testing.assert_allclose(scores.mean(0)-base.mean(0), diff[mask].mean(0)/6,
                                       atol=net.EPS, rtol=0)
        row[name] = cell
    delta = gains["late"]-gains["early"]
    row["swaps"] = int(sum(masks["long"] & ~masks["short"]))
    row["items"] = {}
    for name, d in [("all", delta), *((k, delta[masks[k]]) for k in RULES)]:
        row["items"][name] = dict(**signs(d), changed60=int((abs(d[:, 1]) > net.EPS).sum()))
    return row


def summarize(rows):
    draws = np.random.default_rng(8825).integers(len(SEEDS), size=(5000, len(SEEDS)))
    weights = np.stack([np.bincount(x, minlength=len(SEEDS))/len(SEEDS) for x in draws])

    def estimate(values):
        return dict(mean=values.mean(0).tolist(), **signs(values),
                    ci95=np.quantile(weights@values, [.025, .975], axis=0).T.tolist())

    out = {}
    for h in HISTORIES:
        group = [r for r in rows if r["history"] == h]
        if [r["seed"] for r in group] != list(SEEDS):
            raise ValueError("Incomplete pairs")
        cells = {}
        for name in STARTS:
            arms = {key: np.array([r[name][key] for r in group])
                    for key in ("skip", *RULES, "all_gain", "long_gain", "short_gain")}
            arms["long_minus_short"] = arms["long"]-arms["short"]
            cells[name] = arms
        cells["late_minus_early"] = {k: cells["late"][k]-cells["early"][k] for k in arms}
        out[h] = {name: {k: estimate(x) for k, x in arms.items()} for name, arms in cells.items()}
        out[h]["items"] = {name: {k: sum(r["items"][name][k] for r in group)
                                    for k in ("plus_minus", "minus_plus", "changed60")}
                            for name in ("all", *RULES)}
    return out


if __name__ == "__main__":
    table = source_table()
    rows = [paired(s, h, table) for s in SEEDS for h in HISTORIES]
    net.atomic_save(OUTPUT, dict(source=net.tag(), starts=STARTS, seeds=list(SEEDS),
                    bootstrap=5000, bootstrap_seed=8825, metrics=net.METRICS,
                    gain_metrics=net.METRICS[:-1], rows=rows, summary=summarize(rows)))
