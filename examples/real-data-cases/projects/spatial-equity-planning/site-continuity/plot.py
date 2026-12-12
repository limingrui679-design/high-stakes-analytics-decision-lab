"""Render the study figure from committed outputs (requires matplotlib)."""

import csv
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
mpl.rcParams.update(
    {
        "svg.hashsalt": "evidence-v1",
        "svg.fonttype": "path",
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.edgecolor": "#c4ccca",
        "axes.labelcolor": "#263a3d",
        "text.color": "#192e32",
        "xtick.color": "#45585c",
        "ytick.color": "#45585c",
    }
)
TEAL = "#08796d"
BLUE = "#315e91"
RUST = "#a2472b"

with (HERE / "closures.csv").open() as file:
    data = [r for r in csv.DictReader(file) if r["radius_km"] == "10"]
fig, ax = plt.subplots(figsize=(10, 4.8))
fig.subplots_adjust(left=0.235, right=0.92, top=0.70, bottom=0.22)
fig.suptitle(
    "What if one of five service sites closes?",
    x=0.035,
    y=0.965,
    ha="left",
    fontsize=21,
    fontweight="bold",
)
fig.text(
    0.035,
    0.865,
    "Massachusetts  /  1,495 scored census tracts  /  share of composite need inside a 10 "
    "km radius",
    fontsize=10,
)
plans = ["outage-aware-one-swap", "composite-equity", "poverty-priority", "transit-priority"]
labels = ["Outage-aware swap", "Composite-need baseline", "Poverty priority", "Transit priority"]
for idx, p in enumerate(plans):
    rows = [r for r in data if r["plan"] == p]
    lo = min(float(r["remaining_need_share"]) for r in rows) * 100
    hi = float(rows[0]["intact_need_share"]) * 100
    y = 3 - idx
    ax.plot([lo, hi], [y, y], color="#9dafae", lw=3, zorder=1)
    ax.scatter(
        lo,
        y,
        s=70,
        color=RUST,
        marker="D",
        zorder=2,
        label="Worst single closure" if idx == 0 else None,
    )
    ax.scatter(hi, y, s=76, color=TEAL, zorder=2, label="All sites open" if idx == 0 else None)
    ax.text(lo - 1.4, y, f"{lo:.1f}%", ha="right", va="center", color=RUST, fontsize=9)
    ax.text(hi + 1.4, y, f"{hi:.1f}%", ha="left", va="center", color=TEAL, fontsize=9)
ax.set(
    ylim=(-0.5, 3.5),
    xlim=(0, 95),
    yticks=[3, 2, 1, 0],
    yticklabels=labels,
    xlabel="Covered share of weighted need (%)",
)
ax.grid(axis="x", color="#dde4e3")
ax.set_axisbelow(True)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(axis="y", length=0, pad=8)
fig.legend(loc="lower right", bbox_to_anchor=(0.98, 0.765), ncols=2, frameon=False, fontsize=9)
fig.text(
    0.035,
    0.045,
    "2019-2023 ACS  /  476 candidate portfolios  /  geographic coverage under "
    "hypothetical closures; service capacity and travel routes are unobserved.",
    fontsize=8,
)
output = HERE / "continuity.svg"
fig.savefig(output, metadata={"Date": None})
title = "What if one of five service sites closes?"
description = (
    "At 10 km, modeled coverage of weighted need under the worst individual "
    "closure rises from 26.4 percent under the composite-need plan to 69.1 "
    "percent after one site swap. Intact coverage changes from 79.3 to 78.5 "
    "percent. "
)
svg = output.read_text().replace(
    "<svg ", '<svg role="img" aria-labelledby="chart-title chart-desc" ', 1
)
end = svg.index(">", svg.index("<svg ")) + 1
labels = (
    f'<title id="chart-title">{title}</title>\n<desc id="chart-desc">{description.strip()}</desc>\n'
)
svg = svg[:end] + "\n" + labels + svg[end:]
output.write_text("\n".join(line.rstrip() for line in svg.splitlines()) + "\n")
