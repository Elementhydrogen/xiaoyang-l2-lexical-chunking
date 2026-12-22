"""Compare selection and retrieval formats under two spacing-clock assumptions."""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from statistics import fmean

import numpy as np
from run_l2_benchmark_s3 import (BilingualChunkWorld, ChunkType, L2InteractionMode as M,
                                 L2PolicyAction, XiaoyangL2V3Policy)
from run_l2_innovation_stress import ROOT, ReviewPolicy, train_day

ARMS = ("v3", "fewest_reviews", "rotation", "format", "combined", "production",
        "alternation_only", "no_alternation")
DAYS = (30, 31, 33, 37, 40, 44, 51, 60, 75, 90)


class DelayedPolicy(ReviewPolicy):
    """Use only public history for scheduling."""
    def _pick_item_v2(self, t_days):
        if self.arm in ("rotation", "combined", "production"):
            if self.unseen and self.new_today < 24 and self.current_day < 26:
                return self.unseen[0], True
            pool = [i for i, s in self.states.items() if s.introduced and not s.reviewed_today]
            if not pool:
                return None, False
            return min(pool, key=lambda i: self.states[i].last_review), False
        if self.arm in ("format", "alternation_only", "no_alternation"):
            return XiaoyangL2V3Policy._pick_item_v2(self, t_days)
        return super()._pick_item_v2(t_days)

    def _select_mups_mode(self, iid, t_days, remaining_sec):
        if self.arm not in ("format", "combined", "production", "alternation_only", "no_alternation"):
            return super()._select_mups_mode(iid, t_days, remaining_sec)
        s = self.states[iid]
        if remaining_sec < 15.3:
            return L2PolicyAction(iid, M.STATIC_CHUNK)
        idiom = self.meta[iid]["chunk_type"] == ChunkType.OPAQUE_IDIOM.value
        if self.arm != "production":
            if self.arm != "alternation_only" and s.last_calque_err and s.nmph_drills == 0 and remaining_sec >= 16:
                return L2PolicyAction(iid, M.L2_P4_NMPH_MINIMAL_PAIR, coactivation_a=0.45)
            if self.arm != "no_alternation" and not idiom and s.pser_drills < 2 and s.pser_drills <= s.prod_drills:
                return L2PolicyAction(iid, M.L2_P1_PSER_SLOT, slot_variant_id=s.slot_counter + 1)
        return L2PolicyAction(iid, M.L2_P5_PROD_RT_LADDER, slot_variant_id=s.slot_counter + 1)


def simulate(task):
    seed, clock, arm, *options = task
    model = options[0] if options else BilingualChunkWorld
    world = model(seed=seed, separate_spacing_clock=clock[0] == "P")
    policy_type = options[1] if len(options) > 1 else DelayedPolicy
    policy = policy_type()
    policy.reset(world.item_ids, world.get_public_metadata(), world.get_frame_graph(noisy=True),
                 seed * 37 + 11)
    policy.arm = arm
    spent = []
    for day in range(30):
        if day == 26:
            world.separate_spacing_clock = clock[1] == "P"
        world.rng.seed(100 * seed + day)
        spent.append(train_day(world, policy, day))
    result = dict(seed=seed, seconds=sum(spent), max_day=max(spent),
                  coverage=sum(s.introduced for s in policy.states.values()),
                  trials=sum(s.reps for s in policy.states.values()),
                  distinct_last_four=sum(s.last_review >= 26 for s in policy.states.values()))
    for day in range(30, 91):
        if day in DAYS:
            result[str(day)] = world.evaluate_all(day)
        if day < 90:
            world.step_sleep(day + .92)
    return result


def run(seeds, workers):
    output = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for clock in ("PP", "HH", "PH", "HP"):
            data = {}
            for arm in (ARMS if clock[0] == clock[1] else ARMS[:2]):
                rows = list(pool.map(simulate, [(s, clock, arm) for s in seeds]))
                data[arm] = rows
                print(clock, arm, round(fmean(r["seconds"] for r in rows)),
                      min(r["coverage"] for r in rows),
                      *[round(100 * fmean(r[day][key] for r in rows), 3)
                        for day in ("30", "60", "90") for key in ("R_prod", "Xfer", "Calque_Err")],
                      flush=True)
            output[clock] = data
    return output


def compare(data):
    summary = {}
    for clock, arms in data.items():
        entries = {}
        for name, rows in arms.items():
            reference = arms["v3"]
            rng = np.random.default_rng(31001)
            draws = rng.integers(len(rows), size=(5000, len(rows)))
            differences = {}
            for day in ("30", "60", "90"):
                differences[day] = {}
                for key in ("R_prod", "Xfer", "Calque_Err", "Idiom_R_prod"):
                    diff = np.array([100 * (a[day][key] - b[day][key])
                                     for a, b in zip(rows, reference)])
                    differences[day][key] = {
                        "delta_pp": float(diff.mean()),
                        "ci95_pp": np.quantile(diff[draws].mean(1), [.025, .975]).tolist(),
                        "positive": int((diff > 0).sum())}
            entries[name] = dict(vs_v3=differences, reversal_count=sum(
                a["30"]["R_prod"] > b["30"]["R_prod"] and a["60"]["R_prod"] < b["60"]["R_prod"]
                for a, b in zip(rows, reference)))
        summary[clock] = entries
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--replay-exploration", action="store_true",
                        help="Reconstruct the six early seeds using the final protocol only")
    args = parser.parse_args()
    if args.replay_exploration:
        raw = run(range(1401, 1407), args.workers)
        path = ROOT / "data/l2_exploration_replay.json"
    else:
        raw = run(range(1501, 1549), args.workers)
        path = ROOT / "data/l2_delayed_retrieval.json"
    path.write_text(json.dumps(dict(summary=compare(raw), episodes=raw),
                               allow_nan=False, ensure_ascii=False) + "\n", encoding="utf-8")
