"""Paired, budget-capped counterfactuals from a shared Day 26 v3 snapshot."""
import copy
import json
import random
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path
from statistics import fmean

from run_l2_benchmark_s3 import (BilingualChunkWorld, L2InteractionMode,
                                 L2PublicObservation, XiaoyangL2V3Policy)

ROOT = Path(__file__).resolve().parents[2]
SEEDS = list(range(501, 533))
ARMS = ("v3", "fewest_reviews", "most_reviews")
BOOT = 5000


class ReviewPolicy(XiaoyangL2V3Policy):
    arm = "v3"

    def _pick_item_v2(self, t_days):
        if self.arm == "v3" or self.current_day < 26:
            return super()._pick_item_v2(t_days)
        direction = 1 if self.arm == "fewest_reviews" else -1

        def key(i):
            state = self.states[i]
            return (state.reviewed_today, direction * state.reps,
                    state.last_review - t_days - 3 * self._coupled_d90_risk(i))

        return min((i for i, s in self.states.items() if s.introduced), key=key), False


def train_day(world, policy, day, strict=True):
    policy.start_day(day)
    now = day + 0.75
    left = 7200  # deciseconds
    while left > 0:
        # Reserve the full 2 s potential error surcharge before choosing a mode.
        act = policy.select_action(now, left / 10 - (2 if strict else 0))
        if act is None:
            break
        result = world.interact(t_days=now, **asdict(act))
        cost = round(10 * result.time_cost_sec)
        if act.mode == L2InteractionMode.L2_P5_PROD_RT_LADDER and act.slot_variant_id > 0:
            cost += 8
        left -= cost
        if strict and left < 0:
            raise RuntimeError("daily cap breached")
        now += cost / 864000
        obs = L2PublicObservation(**{**asdict(result), "time_cost_sec": cost / 10})
        policy.observe(now, act, obs)
    world.step_sleep(day + 0.92)
    return (7200 - left) / 10


def init(seed, legacy):
    world = BilingualChunkWorld(seed=seed, legacy_double_decay=legacy)
    policy = ReviewPolicy()
    policy.reset(world.item_ids, world.get_public_metadata(),
                 world.get_frame_graph(noisy=True), seed * 37 + 11)
    return world, policy


def paired_run(task):
    seed, legacy = task
    w, p = init(seed, legacy)
    first = [train_day(w, p, d) for d in range(26)]
    out = {}
    for arm in ARMS:
        world, policy = copy.deepcopy((w, p))
        policy.arm = arm
        spent = first[:]
        for day in range(26, 30):
            # Match by day and ordinal trial even after unequal daily counts.
            world.rng.seed(100 * seed + day)
            spent.append(train_day(world, policy, day))
        out[arm] = {
            "daily_seconds": spent,
            "coverage": sum(s.introduced for s in policy.states.values()),
            "surge_distinct": sum(s.last_review >= 26 for s in policy.states.values()),
            "surge_trials": sum(s.reps for s in policy.states.values()) -
                            sum(s.reps for s in p.states.values()),
            "D30": world.evaluate_all(30),
        }
        for d in range(30, 60):
            world.step_sleep(d + 0.92)
        out[arm]["D60"] = world.evaluate_all(60)
    return {"seed": seed, "arms": out}


def historical_budget(seed):
    world, policy = init(seed, legacy=True)
    spent = [train_day(world, policy, d, strict=False) for d in range(30)]
    return {"seed": seed, "daily_seconds": spent}


def summarize(rows):
    summary = {}
    for arm in ARMS:
        eps = [r["arms"][arm] for r in rows]
        summary[arm] = {
            "seconds_mean": fmean(sum(e["daily_seconds"]) for e in eps),
            "max_daily_seconds": max(max(e["daily_seconds"]) for e in eps),
            "coverage_min": min(e["coverage"] for e in eps),
            "surge_distinct_mean": fmean(e["surge_distinct"] for e in eps),
            "surge_trials_mean": fmean(e["surge_trials"] for e in eps),
        }
        for day in ("D30", "D60"):
            for metric in ("R_prod", "Xfer", "Calque_Err"):
                x = [e[day][metric] * 100 for e in eps]
                stats = {"mean_pct": fmean(x)}
                if arm != "v3":
                    diffs = [a - r["arms"]["v3"][day][metric] * 100 for a, r in zip(x, rows)]
                    rng = random.Random(21012)
                    boot = sorted(fmean(rng.choices(diffs, k=len(rows))) for _ in range(BOOT))
                    stats.update(delta_pp=fmean(diffs),
                                 ci95_pp=[boot[BOOT // 40], boot[-1 - BOOT // 40]],
                                 positive_seeds=sum(d > 0 for d in diffs))
                summary[arm][day + "_" + metric] = stats
    return summary


def main():
    with ProcessPoolExecutor(max_workers=5) as pool:
        audit = list(pool.map(historical_budget, range(101, 116)))
        output = {"budget_replay_decisecond": audit, "seeds": SEEDS, "bootstrap": BOOT}
        for legacy in (False, True):
            rows = list(pool.map(paired_run, [(s, legacy) for s in SEEDS]))
            output["BilingualChunkWorld" if legacy else "SingleDecayWorld"] = {"summary": summarize(rows), "episodes": rows}
    path = ROOT / "data" / "lab__l2_innovation_stress.json"
    path.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
