"""Optimize one shared lookup table for all simulated worlds and bound its gain."""
from itertools import product

import json
import numpy as np
from scipy.optimize import linprog

import l2_retry_choice as study
from l2_retry_choice import inputs, slot

OUTPUT = inputs.ROOT/"data/l2_choice_limit.json"
STATES = list(product(slot.GAPS, range(len(slot.RUNS))))
I, J = np.triu_indices(len(STATES), 1)
SIGN = np.array([1, 1, 1, 1, -1, 1, -1])
TOL = 1e-7


def policy(tables, name):
    scores = np.array([tables[g][name][k] for g, k in STATES])
    return .5+.5*np.sign(scores[I]-scores[J])


def coefficients(grid):
    """Aggregate both orientations of each observable pair before fitting."""
    p = np.stack([grid[g][0][k] for g, k in STATES])
    v = np.stack([grid[g][1][k] for g, k in STATES])
    # [state, word]. Each interval has probability 1/4 on each side.
    p = p/len(slot.GAPS)
    a, b = p[:, :20], p[:, 20:]
    joint = a @ b.T/20
    np.testing.assert_allclose(joint.sum(), 1., rtol=0, atol=1e-12)
    fields = []
    for col in range(v.shape[-1]):
        diff = ((a*v[:, :20, col]) @ b.T-a @ (b*v[:, 20:, col]).T)/20
        fields.append(diff[I, J]-diff[J, I])
    return np.array(fields)


def samples():
    archive = json.loads(study.OUTPUT.read_text())
    source = json.loads(slot.OUTPUT.read_text())
    stamp = inputs.version()
    if (archive["source"] != slot.timing.digest(source) or archive["input_tag"] != stamp
            or [r["seed"] for r in archive["rows"]] != list(inputs.SEEDS)):
        raise ValueError("Stale choice data, rebuild --retry-choice first")
    tables = study.freeze(source)
    base = policy(tables, "status")
    earlier = {k: policy(tables, k) for k in ("gap", "status", "short", "long")}
    values = []
    for row in archive["rows"]:
        grid = inputs.load(row["seed"], stamp)
        x = np.stack([coefficients(grid[m]) for m in inputs.MODELS])
        for i, label in enumerate(archive["contrasts"]):
            a, b = label.split("-")
            if a in earlier and b in earlier:
                ref = [row[m]["all"][i][:-1] for m in inputs.MODELS]
                np.testing.assert_allclose(x @ (earlier[a]-earlier[b]), ref, rtol=0, atol=1e-10)
        values.append(x)
    return base, np.stack(values)


def optimize(raw, base, metrics, worst, by_list=None):
    """Optimize in delta from baseline. A weighted sum bounds the minimum D60."""
    matrix = raw*SIGN[None, :, None]
    goals = matrix[:, 1] if worst else matrix[[inputs.MODELS.index("B")], 1]
    protect = matrix[:, :metrics].reshape(-1, len(base))
    if by_list is not None:
        protect = (by_list[:, :, :metrics]*SIGN[None, None, :metrics, None]).reshape(-1, len(base))
    rows = np.vstack((protect, goals))
    rhs = np.r_[np.zeros(len(protect)), np.ones(len(goals))]
    scale = np.maximum(np.max(np.abs(rows), axis=1), 1e-10)
    constraints = np.column_stack((-rows, rhs))/scale[:, None]
    fit = linprog(np.r_[np.zeros(len(base)), -1.], A_ub=constraints, b_ub=np.zeros(len(rows)),
                  bounds=list(zip(-base, 1.-base))+[(None, None)],
                  method="highs-ds", options={"primal_feasibility_tolerance": 1e-9,
                                              "dual_feasibility_tolerance": 1e-9})
    if not fit.success:
        raise ArithmeticError(fit.message)
    delta = np.clip(base+fit.x[:-1], 0., 1.)-base
    gain = float((goals @ delta).min())
    slack = float((protect @ delta).min())
    # For any feasible change, adding nonnegative multiples of protected gains
    # can only raise a weighted mean of D60 gains. Maximize that sum on the box.
    dual = np.maximum(0., -fit.ineqlin.marginals/scale)
    mass = dual[len(protect):].sum()
    if mass <= 0:
        raise ArithmeticError("Missing weights for the objective")
    dual /= mass
    linear = dual @ rows
    upper = float(np.maximum(linear*(1-base), -linear*base).sum())
    if min(slack, gain, upper-gain) < -TOL or max(abs(gain+fit.fun), upper-gain) > TOL:
        raise ArithmeticError("Failed feasibility or upper bound check")
    return delta, dict(gain=gain, upper=upper, min_slack=slack, dual=dual.tolist(),
                       native=(raw @ delta).tolist(), changes=int((np.abs(delta) > TOL).sum()))


def leave_out(x, base, worst, strict=False):
    saved = []
    for i in range(len(x)):
        train = np.delete(x, i, axis=0)
        delta, _ = optimize(train.mean(0), base, len(SIGN), worst, train if strict else None)
        saved.append(x[i] @ delta)
    values = np.array(saved)
    failed = values*SIGN < -TOL
    return dict(mean=values.mean(0).tolist(), violations=failed.sum(0).tolist(),
                least_favorable=((values*SIGN).min(0)*SIGN).tolist(),
                any_violation=int(failed.any(axis=(1, 2)).sum()),
                all_d60_positive=int((values[:, :, 1] > TOL).all(1).sum()))


def run():
    base, x = samples()
    out = {}
    for label, size in (("production", 3), ("quality", 5), ("all", 7)):
        out[label] = {}
        for target, worst in (("B", False), ("worst", True)):
            _, result = optimize(x.mean(0), base, size, worst)
            if size == 7:
                result["held_out"] = leave_out(x, base, worst)
            out[label][target] = result
    out["per_list"] = {}
    for target, worst in (("B", False), ("worst", True)):
        _, result = optimize(x.mean(0), base, 7, worst, by_list=x)
        result["held_out"] = leave_out(x, base, worst, strict=True)
        out["per_list"][target] = result
    return dict(metrics=study.COLUMNS[:-1], models=inputs.MODELS, states=len(STATES),
                pairs=len(base), seeds=list(inputs.SEEDS), tolerance=TOL, results=out)


if __name__ == "__main__":
    slot.timing.atomic_save(OUTPUT, run())
