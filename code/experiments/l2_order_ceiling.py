"""Post-hoc D60 ceilings on the existing validation set. Never used for training."""
from statistics import fmean
import json

import l2_adaptive_order as study
from l2_repair import atomic_save


def bounds(a, b, quota):
    """Scores in percentage points. Quota fixes the number of SSPP assignments."""
    if not 0 <= quota <= len(a):
        raise ValueError("Invalid quota")
    differences = sorted((y-x for x, y in zip(a, b, strict=True)), reverse=True)
    uniform = fmean(a) + quota / len(a) * fmean(differences)
    constrained = fmean(a) + sum(differences[:quota]) / len(a)
    free = fmean(max(x, y) for x, y in zip(a, b))
    return uniform, constrained, free


def replay(seed, setting, reference, rule):
    first, a, obs, _, state = study.simulate(seed, setting, "SPSP", None)
    second, b, obs2, _, state2 = study.simulate(seed, setting, "SSPP", None)
    if obs != obs2 or state != state2:
        raise ValueError("Mismatched observations or random stream")
    for arm, row in zip(study.FIXED, (first, second)):
        if row != reference[arm]:
            raise ValueError(f"Changed fixed path {seed} {setting} {arm}")
    selected = study.decide(obs, rule)
    adaptive = fmean(b[i] if i in selected else a[i] for i in range(len(a)))
    if abs(adaptive-reference["adaptive"]["D60"]) > 1e-10:
        raise ValueError("Cannot reconstruct adaptive D60 from the two paths")
    uniform, constrained, free = bounds(a, b, rule[1])
    if constrained+1e-10 < max(uniform, adaptive) or free+1e-10 < constrained:
        raise ValueError("Violates attainable bounds")
    return dict(SPSP=fmean(a), SSPP=fmean(b), adaptive=adaptive,
                random_expected=uniform, quota_ceiling=constrained, free_ceiling=free)


def main():
    source = json.loads((study.ROOT/"data/l2_adaptive_order.json").read_text())
    rule = source["selected"]["rule"]
    if rule != ["miss_first", 120] or [r["seed"] for r in source["validation"]] != list(study.TEST):
        raise ValueError("Expected the original locked rule and validation seeds")
    summary = {}
    for setting in study.WORLD:
        rows = [replay(r["seed"], setting, r["settings"][setting], rule)
                for r in source["validation"]]
        avg = {key: fmean(r[key] for r in rows) for key in rows[0]}
        # Pick ONE fixed order across seeds within a setting, as in model selection.
        summary[setting] = dict(means=avg,
            free_minus_best_fixed=avg["free_ceiling"]-max(avg["SPSP"], avg["SSPP"]),
            quota_minus_random=avg["quota_ceiling"]-avg["random_expected"],
            adaptive_minus_random=avg["adaptive"]-avg["random_expected"])
        print(setting, summary[setting], flush=True)
    atomic_save(study.ROOT/"data/l2_order_ceiling.json",
                dict(metric="D60 mean production (%)", seeds=list(study.TEST),
                     rule=rule, items=240, post_hoc=True, summary=summary))


if __name__ == "__main__":
    main()
