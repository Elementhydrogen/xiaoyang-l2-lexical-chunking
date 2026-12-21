"""Hold item, exposure count and practice times fixed across six permutations."""
import json
import random
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations
from statistics import fmean

from run_l2_innovation_stress import BilingualChunkWorld, L2InteractionMode as Mode, ROOT

ORDERS = sorted(set(map("".join, permutations("SSPP"))))
MODES = {"I": Mode.STATIC_CHUNK, "S": Mode.L2_P1_PSER_SLOT, "P": Mode.L2_P5_PROD_RT_LADDER}


def play(seed):
    items = list(BilingualChunkWorld(seed=seed).item_ids)
    random.Random(31 * seed).shuffle(items)
    results = {}
    for order in ORDERS:
        w = BilingualChunkWorld(seed=seed, separate_spacing_clock=True)
        daily = []
        for day in range(30):
            cycle, batch = divmod(day, 6)
            code = ("I" + order)[cycle]
            used = 0
            for j in range(40):
                item = items[batch * 40 + j]
                res = w.interact(item, day + .75 + 18 * j / 86400, MODES[code],
                                 slot_variant_id=cycle)
                deciseconds = round(10 * res.time_cost_sec) + (8 if code == "P" else 0)
                if deciseconds > 180:
                    raise ValueError("Exceeds slot")
                used += deciseconds
            daily.append(used / 10)
            w.step_sleep(day + .92)
        row = {"seconds": sum(daily), "max_day": max(daily)}
        for d in range(30, 91):
            if d in (30, 60, 90):
                row[str(d)] = w.evaluate_all(d)
            if d < 90:
                w.step_sleep(d + .92)
        results[order] = row
    return dict(seed=seed, outcomes=results)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(play, range(1701, 1733)))
    for name in ORDERS:
        print(name, *[round(fmean(r["outcomes"][name][d][k] * 100 for r in rows), 4)
                      for d in ("30", "60", "90") for k in ("R_prod", "Xfer")])
    (ROOT / "data/l2_order_control.json").write_text(
        json.dumps(rows, ensure_ascii=False, allow_nan=False, indent=2) + "\n", encoding="utf-8")
