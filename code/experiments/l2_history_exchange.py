"""Cross decision lists with fixed terminal practice opportunities and histories."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

import numpy as np

import l2_net_return as net
from l2_net_crossover import SEEDS as PREVIOUS

SEEDS = range(8701, 8725)
MODES = {"B": "base_1", "N": "none_1", "F": "fail_1"}
ARMS = ("long", "short", "priority")
OUTPUT = net.ROOT/"data/l2_history_exchange.json"


# Freeze the actual prediction table across machines, not the local Python path.
FROZEN_TABLE = "c7d84ac453b3c58cdd2cd995c27dc57379a0da6ba4b1f62437294b7b1c25e027"


def load_table():
    d = json.loads((net.ROOT/"data/l2_net_return.json").read_text())
    if (net.digest(d["table"]) != FROZEN_TABLE or list(net.DEV) != d["development"] or
            set(SEEDS).intersection(d["development"]+d["test"]+list(PREVIOUS))):
        raise ValueError("Check fitting sample and historical overlap")
    return {tuple(k): (n, t) for k, n, t in d["table"]}


def decisions(prefix, table):
    _, policy, ids, _ = prefix
    masks = net.policies(net.features(policy, ids), table)
    for name in ARMS:
        if not (masks[name].reshape(40, 6).sum(1) == 1).all():
            raise ValueError("Must allocate exactly once per slot")
    return {name: masks[name] for name in ARMS}


def evaluate(prefix, donor, lists, verify):
    origin, policy, ids, _ = prefix
    world = deepcopy(origin)
    world.params = net.WORLD["base_1"][0]
    for i in ids:
        if world.items[i].last_t_days != donor.items[i].last_t_days:
            raise ValueError("Mismatched state clocks")
        world.items[i].c_prod = donor.items[i].c_prod
    base, active, bill, stream = net.paths(world, policy, ids)
    out = {}
    for source, arms in lists.items():
        out[source] = {}
        for arm, mask in arms.items():
            scores = np.where(mask[:, None], active, base)
            cost = float(bill[mask].sum())
            if not 0 < cost <= 720:
                raise ValueError("Daily cap exceeded")
            if verify:
                direct, paid, end = net.replay(world, policy, ids, mask)
                if end != stream or not np.array_equal(bill*mask, paid) or not np.array_equal(scores, direct):
                    raise ValueError("Item interaction or mismatched random stream")
            out[source][arm] = [*scores.mean(0), cost]
    return out, bill, stream


def trial(seed, table):
    histories = {k: net.prefix(seed, v) for k, v in MODES.items()}
    lists = {k: decisions(h, table) for k, h in histories.items()}
    anchor, _, ids, _ = histories["B"]
    states = {}
    for hist, prefix in histories.items():
        w, _, items, _ = prefix
        if (ids != items or w.get_public_metadata() != anchor.get_public_metadata()
                or w.rng.getstate() != anchor.rng.getstate()
                or any((w.items[i].intrinsic_diff, w.items[i].l1_propensity) !=
                       (anchor.items[i].intrinsic_diff, anchor.items[i].l1_propensity) for i in ids)):
            raise ValueError("Unpaired items")
        donors = MODES if hist == "B" else (hist, "B")
        for donor in donors:
            result, bill, end = evaluate(prefix, histories[donor][0], lists, seed == SEEDS.start)
            if donor == hist:
                ref_bill = bill
            elif not np.array_equal(ref_bill, bill):
                raise ValueError("c_prod changed recognition charges")
            if not states:
                terminal_stream = end
            if end != terminal_stream:
                raise ValueError("Unpaired final draw")
            states[hist+donor] = result
    return dict(seed=seed, states=states, prior_seconds={k: h[3] for k, h in histories.items()},
                choices={k: {a: np.array(ids)[mask].tolist() for a, mask in arms.items()}
                         for k, arms in lists.items()})


def stamp(table):
    info = [net.tag(), list(SEEDS), [(k, n, v) for k, (n, v) in sorted(table.items())]]
    return hashlib.sha256(net.digest(info).encode()+Path(__file__).read_bytes()).hexdigest()


def saved_trial(path, seed, table):
    try:
        saved = json.loads(path.read_text())
        row = saved["row"]
        if row["seed"] == seed and saved["digest"] == net.digest(row):
            return row
    except (OSError, TypeError, KeyError, ValueError):
        pass
    row = trial(seed, table)
    net.atomic_save(path, dict(row=row, digest=net.digest(row)))
    return row


def main():
    table = load_table()
    tag = stamp(table)
    folder = net.ROOT/".repair-progress"/tag
    rows = []
    for seed in SEEDS:
        rows.append(saved_trial(folder/f"{seed}.json", seed, table))
        if seed % 4 == 0:
            print("Checked through", seed, flush=True)
    if stamp(load_table()) != tag:
        raise ValueError("Inputs changed during simulation")
    net.atomic_save(OUTPUT, dict(tag=tag, seeds=list(SEEDS), histories=MODES,
                                metrics=net.METRICS[:-1]+["terminal_seconds"], rows=rows))


if __name__ == "__main__":
    main()
