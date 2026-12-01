"""Bar chart of the judge's mean scores per rubric dimension, read from results.csv.

Usage (from the repo root): pip install matplotlib, then
    python docs/plot_judge_scores.py results.csv docs/judge_scores.png
"""
import csv, sys, collections
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

src, out = sys.argv[1], sys.argv[2]
dims = ["accuracy", "reasoning_quality", "completeness", "conciseness", "overall"]
scores = collections.defaultdict(lambda: collections.defaultdict(list))
for row in csv.DictReader(open(src, encoding="utf-8")):
    for d in dims:
        scores[row["model"]][d].append(float(row[d]))
models = sorted(scores)
fig, ax = plt.subplots(figsize=(8, 4.4), dpi=150)
w = 0.38
colors = ["#7a8ca3", "#2a6f97"]
for i, m in enumerate(models):
    means = [sum(scores[m][d]) / len(scores[m][d]) for d in dims]
    xs = [j + (i - 0.5) * w for j in range(len(dims))]
    bars = ax.bar(xs, means, w, label=f"{m} (n={len(scores[m]['overall'])})", color=colors[i])
    for x, v in zip(xs, means):
        ax.text(x, v + 0.05, f"{v:.2f}", ha="center", va="bottom", fontsize=8)
ax.set_xticks(range(len(dims)))
ax.set_xticklabels([d.replace("_", " ") for d in dims])
ax.set_ylim(0, 5.6)
ax.set_ylabel("Mean judge score (1-5)")
ax.set_title("LLM judge scores on 5 reasoning questions (judge: gpt-4o-mini)")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
fig.tight_layout()
fig.savefig(out)
print("saved", out)
