"""Can an earlier timed-production miss help choose a final practice item?"""
from collections import defaultdict
from pathlib import Path
import json

import numpy as np

from l2_history_exchange import MODES, net
from l2_net_summary import flips

DEV, TEST = range(8901, 8917), range(9001, 9025)
OUTPUT = net.ROOT/"data/l2_history_signal.json"
LEVELS = {"basic": 3, "last": 4, "earlier": 5}


class Observed(net.CachedV3):
    def reset(self, *args):
        super().reset(*args)
        self.responses = defaultdict(list)

    def observe(self, t_days, action, obs):
        super().observe(t_days, action, obs)
        if action.mode == net.M.L2_P5_PROD_RT_LADDER:
            self.responses[obs.item_id].append(bool(obs.recalled_prod))


def extend(key, answers):
    latest = "missing" if not answers else ("ok" if answers[-1] else "miss")
    result = (*key, f"{min(2, len(answers))}:{latest}")
    if len(answers) < 2:
        return result
    return (*result, "clean" if all(answers[:-1]) else "prior_error")


def context(seed, history):
    w, p, ids, _ = net.prefix(seed, MODES[history], Observed)
    keys, gap, risk = net.features(p, ids)
    if any(p.states[i].prod_drills != len(p.responses[i]) for i in ids):
        raise ValueError("Production counts do not match")
    fields = [extend(key, p.responses[i]) for i, key in zip(ids, keys, strict=True)]
    w.params = net.WORLD["base_1"][0]
    return w, p, ids, fields, net.choose(gap+3*risk)


def fit(history):
    bins = defaultdict(list)
    for s in DEV:
        w, p, ids, keys, _ = context(s, history)
        base, active, _, _ = net.paths(w, p, ids)
        for key, score in zip(keys, (active-base)[:, 1], strict=True):
            for j in range(1, len(key)+1):
                bins[key[:j]].append(score)
    return {k: (len(v), float(np.mean(v))) for k, v in bins.items() if len(k) == 1 or len(v) >= 16}


def allocate(keys, table, depth):
    used = [next(k[:j] for j in range(min(depth, len(k)), 0, -1) if k[:j] in table) for k in keys]
    return np.array([table[k][1] for k in used]), sum(len(k) == depth for k in used)


def resolution(keys, table, latest, extended):
    # A usable lookup can still return the previous value or leave the winner unchanged.
    both = sum(len(k) == 5 and all((*k[:4], state) in table for state in ("clean", "prior_error"))
               for k in keys)
    def order(scores):
        return np.argsort(-scores.reshape(40, 6), kind="stable")
    a, b = order(latest), order(extended)
    return dict(both_supported=both, changed_scores=int(np.count_nonzero(abs(latest-extended) > net.EPS)),
                reordered=int(np.any(a != b, axis=1).sum()), changed_winners=int((a[:, 0] != b[:, 0]).sum()))


def trial(s, h, tables):
    w, p, ids, keys, priority = context(s, h)
    checks = {}
    masks, usage = {"priority": priority}, {}
    for label, table in (("base", tables["B"]), ("matched", tables[h])):
        scores = {}
        for level, depth in LEVELS.items():
            name = label+"_"+level
            scores[level], usage[name] = allocate(keys, table, depth)
            masks[name] = net.choose(scores[level])
        checks[label] = resolution(keys, table, scores["last"], scores["earlier"])
    base, active, bill, stream = net.paths(w, p, ids)
    values = {}
    for name, mask in masks.items():
        if not (mask.reshape(40, 6).sum(1) == 1).all() or bill[mask].sum() > 720:
            raise ValueError("Invalid allocation")
        scores = np.where(mask[:, None], active, base)
        if s == TEST.start:
            direct, paid, end = net.replay(w, p, ids, mask)
            if end != stream or not np.array_equal(direct, scores) or not np.array_equal(paid, mask*bill):
                raise ValueError("Replay mismatch")
        values[name] = [*scores.mean(0), bill[mask].sum()]
    return dict(seed=s, history=h, values=values, resolution=checks, usage=usage, two_or_more=sum(len(k) == 5 for k in keys),
                slots={k: np.flatnonzero(v).tolist() for k, v in masks.items()})


def summarize(rows):
    if [(r["history"], r["seed"]) for r in rows] != [(h, s) for h in MODES for s in TEST]:
        raise ValueError("Check paired rows")
    n = len(TEST)
    draws = np.random.default_rng(9000).integers(n, size=(5000, n))
    weights = np.stack([np.bincount(x, minlength=n) for x in draws])/n
    pairs = [("matched_"+k, "base_"+k) for k in LEVELS]
    for fit_type in ("base_", "matched_"):
        pairs.extend([(fit_type+"earlier", fit_type+"last"), (fit_type+"last", fit_type+"basic")])
        pairs.extend((fit_type+k, "priority") for k in LEVELS)
    out = {}
    for h in MODES:
        group = [r for r in rows if r["history"] == h]
        result = {}
        for a, b in pairs:
            d = np.array([np.subtract(r["values"][a], r["values"][b]) for r in group])
            switches = [np.count_nonzero(np.subtract(r["slots"][a], r["slots"][b])) for r in group]
            result[a+"-"+b] = dict(delta=d.mean(0).tolist(), swaps=float(np.mean(switches)),
                ci95=np.quantile(weights @ d, [.025, .975], axis=0).T.tolist(),
                **{k: int(v.sum()) for k, v in flips(d).items()})
        usage = {k: np.mean([r["usage"][k] for r in group]) for k in group[0]["usage"]}
        totals = {k: {m: sum(r["resolution"][k][m] for r in group) for m in v}
                  for k, v in group[0]["resolution"].items()}
        for k, counts in totals.items():
            if counts["changed_winners"] != round(result[k+"_earlier-"+k+"_last"]["swaps"]*n):
                raise ValueError("Ranking and allocation disagree")
        out[h] = dict(contrasts=result, resolution=totals, usage=usage, two_or_more=np.mean([r["two_or_more"] for r in group]))
    return out


def main():
    if set(DEV).intersection(TEST):
        raise ValueError("Development and test overlap")
    token = net.digest([net.tag(), Path(__file__).read_text(), MODES])
    folder = net.ROOT/".repair-progress"/token
    tables = {}
    for h in MODES:
        tables[h] = fit(h)
        print("Fitted", h, flush=True)
    locked = {h: [[list(k), n, v] for k, (n, v) in sorted(t.items())] for h, t in tables.items()}
    folder = folder/net.digest(locked)
    net.atomic_save(folder/"locked.json", locked)
    rows = []
    for h in MODES:
        for start in TEST[::4]:
            path = folder/f"{h}-{start}.json"
            seeds = list(range(start, start+4))
            try:
                obj = json.loads(path.read_text())
                block = obj["rows"]
                if (obj["digest"] != net.digest(block)
                        or [(r["seed"], r["history"]) for r in block] != [(s, h) for s in seeds]):
                    raise ValueError("Bad batch")
            except (OSError, TypeError, ValueError, KeyError):
                block = [trial(s, h, tables) for s in seeds]
                net.atomic_save(path, dict(rows=block, digest=net.digest(block)))
            rows.extend(block)
        print("Checked", h, flush=True)
    if token != net.digest([net.tag(), Path(__file__).read_text(), MODES]):
        raise ValueError("Inputs changed")
    net.atomic_save(OUTPUT, dict(version=token, development=list(DEV), test=list(TEST), tables=locked,
                    metrics=net.METRICS[:-1]+["terminal_seconds"], bootstrap=5000, bootstrap_seed=9000,
                    rows=rows, summary=summarize(rows)))


if __name__ == "__main__":
    main()
