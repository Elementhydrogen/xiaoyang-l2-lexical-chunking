"""Regenerate the figure from the 48 paired seeds (requires matplotlib)."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parents[2]
data = json.loads((root / "data/l2_delayed_retrieval.json").read_text())["episodes"]
fig, axes = plt.subplots(1, 2, figsize=(10, 4.45))
fig.subplots_adjust(left=.08, right=.985, bottom=.21, top=.76, wspace=.12)
fig.text(.08, .915, "How the spacing clock changes delayed production", fontsize=17, weight="bold")
fig.text(.08, .851, "Difference from v3 in percentage points  •  48 paired simulations  •  Training ends on day 30",
         fontsize=10, color="#465869")
for ax, clock, title in zip(axes, ("HH", "PP"), ("A   Historical clock", "B   Practice-to-practice clock")):
    arms = data[clock]
    days = sorted(int(k) for k in arms["v3"][0] if k.isdigit())
    for name, label, color in (("fewest_reviews", "Fewest reviews first", "#bd501e"),
                               ("format", "Varied retrieval + correction", "#006d76")):
        ys = np.array([[100 * (r[str(d)]["R_prod"] - ref[str(d)]["R_prod"]) for d in days]
                       for r, ref in zip(arms[name], arms["v3"])])
        draws = np.random.default_rng(31001).integers(len(ys), size=(5000, len(ys)))
        lo, hi = np.quantile(ys[draws].mean(1), [.025, .975], axis=0)
        ax.fill_between(days, lo, hi, alpha=.19, color=color, linewidth=0)
        ax.plot(days, ys.mean(0), color=color, linewidth=2, label=label, marker="o", markersize=4)
    ax.set_title(title, loc="left", fontsize=11, pad=9, weight="bold")
    ax.set(xticks=[30, 40, 50, 60, 75, 90], xlim=(29,91), ylim=(-2.65,4.4))
    ax.set_xlabel("Day from start")
    ax.axhline(0, color="#61737d", lw=1, zorder=0)
    ax.grid(axis="y", alpha=.18)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=5, labelsize=9)
axes[0].legend(loc="upper right", frameon=False, fontsize=9)
fig.text(.08, .035, "Shading: pointwise 95% bootstrap intervals over seeds. Simulated outcomes only.",
         color="#465869", fontsize=9)
fig.savefig(root / "docs/reversal.png", dpi=160)
