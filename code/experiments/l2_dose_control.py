"""Replay P/P with dose logs, fill idle time and compare at 40 trials/day."""
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from statistics import fmean

from l2_delayed_retrieval import (BilingualChunkWorld, DelayedPolicy, ROOT, compare,
                                  train_day)

SEEDS = range(1501, 1549)
ARMS = {
    # Underlying arm, allow same-day fallback if pool exhausted, daily count
    "v3": ("v3", False, None),
    "combined": ("combined", False, None),
    "filled": ("combined", True, None),
    "v3_40": ("v3", False, 40),
    "filled_40": ("combined", True, 40),
}


class LoggedPolicy(DelayedPolicy):
    def start_day(self, day):
        super().start_day(day)
        self.count = self.repeats = self.spent_ds = 0
        self.modes = Counter()

    def _pick_item_v2(self, t_days):
        item, new = super()._pick_item_v2(t_days)
        if item is None and self.fallback:
            # All introduced items already reviewed. Choose least recent.
            pool = [i for i, s in self.states.items() if s.introduced]
            if pool:
                return min(pool, key=lambda i: self.states[i].last_review), False
        return item, new

    def select_action(self, t_days, remaining_sec):
        # train_day already withholds the current trial's maximum error charge.
        if self.limit is not None:
            if self.count == self.limit:
                return None
            # Keep enough for one static trial plus error tax per future slot.
            remaining_sec -= (self.limit - self.count - 1) * 12.5
        return super().select_action(t_days, remaining_sec)

    def observe(self, t_days, action, obs):
        item = action.item_id
        if not self.states[item].introduced:
            self.first_ds[item] = (self.current_day * 864000 + 648000 + self.spent_ds)
        self.repeats += int(self.states[item].reviewed_today > 0)
        self.spent_ds += round(obs.time_cost_sec * 10)
        self.modes[action.mode.value] += 1
        self.count += 1
        super().observe(t_days, action, obs)


def run(task):
    seed, arm = task
    world = BilingualChunkWorld(seed=seed, separate_spacing_clock=True)
    p = LoggedPolicy()
    p.reset(world.item_ids, world.get_public_metadata(), world.get_frame_graph(noisy=True),
            seed * 37 + 11)
    p.arm, p.fallback, p.limit = ARMS[arm]
    p.first_ds = {}
    spent, modes, repeats = [], [], []
    for day in range(30):
        world.rng.seed(100 * seed + day)
        seconds = train_day(world, p, day)
        assert seconds == p.spent_ds / 10 <= 720
        assert sum(p.modes.values()) == p.count
        assert p.limit is None or p.count == p.limit
        spent.append(seconds)
        modes.append(p.modes)
        repeats.append(p.repeats)
    trials = sum(sum(m.values()) for m in modes)
    assert trials == sum(s.reps for s in p.states.values())
    assert set(p.first_ds) == set(world.item_ids)
    out = dict(seed=seed, seconds=sum(spent), max_day=max(spent), trials=trials,
               daily_seconds=spent, daily_repeats=repeats, mode_counts=modes,
               introduction_ds=p.first_ds, coverage=len(p.first_ds),
               distinct_last_four=sum(s.last_review >= 26 for s in p.states.values()))
    for day in range(30, 91):
        if day in (30, 60, 90):
            out[str(day)] = world.evaluate_all(day)
        if day < 90:
            world.step_sleep(day + .92)
    return out


def summarize(rows):
    return dict(mean_seconds=fmean(r["seconds"] for r in rows),
                max_day=max(r["max_day"] for r in rows),
                mean_trials=fmean(r["trials"] for r in rows),
                mean_repeats=fmean(sum(r["daily_repeats"]) for r in rows),
                last_intro_day=max(max(r["introduction_ds"].values()) // 864000 + 1 for r in rows),
                mean_percent={d: {k: 100*fmean(r[d][k] for r in rows)
                                   for k in rows[0][d]} for d in ("30", "60", "90")})


def main():
    if not __debug__:
        raise RuntimeError("Run without -O for dose checks")
    old = json.loads((ROOT / "data/l2_delayed_retrieval.json").read_text())["episodes"]["PP"]
    data = {}
    with ProcessPoolExecutor(max_workers=3) as pool:
        for arm in ARMS:
            rows = list(pool.map(run, [(seed, arm) for seed in SEEDS]))
            if arm in ("v3", "combined"):
                # Match original dosing and all readouts at these three dates.
                for x, y in zip(rows, old[arm], strict=True):
                    assert all(x[key] == y[key] for key in x.keys() & y.keys())
            data[arm] = rows
            print(arm, summarize(rows), flush=True)
    contrasts = {}
    for name, reference in (("combined", "v3"), ("filled", "v3"),
                             ("filled", "combined"), ("filled_40", "v3_40")):
        pair = {"PP": {"v3": data[reference], name: data[name]}}
        stats = compare(pair)["PP"][name]
        delta = [x["seconds"] - y["seconds"] for x, y in zip(data[name], data[reference])]
        contrasts[name + "_minus_" + reference] = dict(
            delta_seconds=fmean(delta), seconds_range=[min(delta), max(delta)],
            metrics=stats["vs_v3"], reversals=stats["reversal_count"])
    results = dict(arms=ARMS, episodes=data, contrasts=contrasts,
                   summary={a: summarize(rows) for a, rows in data.items()})
    (ROOT / "data/l2_dose_control.json").write_text(
        json.dumps(results, allow_nan=False, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
