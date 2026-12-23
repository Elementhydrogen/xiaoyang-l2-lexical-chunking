"""Reuse the existing simulator without giving held-out latent data to the selector."""
import hashlib
import json
from pathlib import Path

import numpy as np

import l2_retry_slot as slot

SEEDS = range(9601, 9625)
ROOT = slot.timing.ROOT
MODELS = tuple(slot.timing.MODELS)


def version():
    return hashlib.sha256(slot.version().encode()+Path(__file__).read_bytes()).hexdigest()


def compute(seed):
    ids = slot.words(seed)
    return {m: {str(g): [a.tolist() for a in slot.integrate(seed, ids, m, g)[:2]]
                for g in slot.GAPS} for m in MODELS}


def load(seed, stamp):
    path = ROOT/".repair-progress"/stamp/f"{seed}.json"
    try:
        rec = json.loads(path.read_text())
        if rec["seed"] != seed or rec["tag"] != stamp or slot.timing.digest(rec["grid"]) != rec["digest"]:
            raise ValueError("Stale checkpoint")
        grid = rec["grid"]
    except (ValueError, KeyError, TypeError, OSError):
        grid = compute(seed)
        slot.timing.atomic_save(path, dict(seed=seed, tag=stamp, grid=grid, digest=slot.timing.digest(grid)))
    result = {}
    for m in MODELS:
        result[m] = {}
        for g in slot.GAPS:
            p, v = map(np.asarray, grid[m][str(g)])
            if p.shape != (6, 40) or v.shape != (6, 40, 7) or not np.isfinite(v).all():
                raise ValueError("Bad input grid")
            np.testing.assert_allclose(p.sum(0), 1., rtol=0, atol=1e-12)
            if (p <= 0).any() or (v[:, :, 6] > 18).any():
                raise ValueError("Invalid history or bill")
            result[m][g] = (p, v)
    return result


if __name__ == "__main__":
    stamp = version()
    for seed in SEEDS:
        load(seed, stamp)
        print("Saved", seed, flush=True)
    if stamp != version():
        raise ValueError("Source changed")
