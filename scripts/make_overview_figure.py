"""Build the overview figure for README and docs/ from the aggregate tables in steam_v04/outputs and switch_v05/outputs."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "steam_v04" / "outputs"
W = ROOT / "switch_v05" / "outputs"
OUT = ROOT / "docs" / "figures" / "overview.png"

plt.rcParams.update({"font.family": "sans-serif", "font.size": 11,
                     "axes.edgecolor": "#c9c9c9", "axes.labelcolor": "#666666",
                     "xtick.color": "#666666", "ytick.color": "#191919"})
BLUE, INK, MUTED, GRID = "#257de0", "#191919", "#666666", "#e6e6e6"

# Left: how much the focal-game-history model (A) beats a constant-probability baseline
sm = pd.read_csv(S / "metrics.csv").query("group=='all' and weighting=='event'").set_index("model").brier
wm = pd.read_csv(W / "metrics.csv").query("weighting=='event'").set_index("model").brier
skill = {"Steam": 1 - sm["A"] / sm["constant"], "Switch": 1 - wm["A"] / wm["constant"]}

# Right: gain from adding all other information to A (relative Brier improvement, player-level bootstrap 95% CI)
sb = pd.read_csv(S / "paired_brier_bootstrap.csv").query("group=='all' and weighting=='event' and comparison=='D minus A'").iloc[0]
steam_gain = (-sb.delta_brier / sm["A"], -sb.ci_high / sm["A"], -sb.ci_low / sm["A"])
wr = pd.read_csv(W / "relative_gain_threshold.csv").query("weighting=='event'").set_index("comparison")
sw = wr.loc["ABCD minus A"]; rr = wr.loc["ACDTR minus ACDT"]
rows = [("Steam: rhythm + other games", steam_gain),
        ("Switch: rhythm + other games", (sw.relative_gain, sw.ci_low, sw.ci_high)),
        ("Switch: weekday × hour regularity", (rr.relative_gain, rr.ci_low, rr.ci_high))]

fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.6), gridspec_kw={"width_ratios": [1, 1.5]})
fig.patch.set_facecolor("white")

names = list(skill)[::-1]; vals = [skill[k] * 100 for k in names]
a1.barh(names, vals, color=BLUE, height=0.45)
for y, v in enumerate(vals):
    a1.text(v + 0.2, y, f"{v:.1f}%", va="center", color=INK)
a1.set_xlim(0, 12); a1.set_xlabel("Brier improvement over a constant baseline (%)")
a1.set_title("Recent play of the game alone\nimproves prediction by 7–9%", loc="left", color=INK, fontsize=12, fontweight="bold")

for i, (label, (g, lo, hi)) in enumerate(rows[::-1]):
    a2.plot([lo * 100, hi * 100], [i, i], color=BLUE, lw=2, solid_capstyle="round")
    a2.plot(g * 100, i, "o", color=BLUE, ms=8, mec="white", mew=2)
a2.set_yticks(range(len(rows))); a2.set_yticklabels([r[0] for r in rows[::-1]])
a2.axvline(0, color="#999999", lw=1)
a2.axvline(1, color=MUTED, lw=1, ls=(0, (4, 3)))
a2.text(1.03, len(rows) - 0.55, "Threshold for a\nmeaningful gain: 1%", color=MUTED, fontsize=9, va="top")
a2.set_xlim(-0.5, 1.6); a2.set_xlabel("Additional gain (%; dot = estimate, line = 95% interval)")
a2.set_title("Adding other information\ngains less than 1%", loc="left", color=INK, fontsize=12, fontweight="bold")

for ax in (a1, a2):
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
fig.tight_layout(w_pad=3)
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=200)
print("saved", OUT)
for k, v in skill.items(): print(k, "A skill", round(v * 100, 2))
for label, (g, lo, hi) in rows: print(label, round(g * 100, 3), round(lo * 100, 3), round(hi * 100, 3))
