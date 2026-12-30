"""Figure 2: cost per photo against dog ticks cleared."""
from common import BLUE, DOG, GRID, METHODS, MUTED, cost, count, finish, plt

fig, ax = plt.subplots(figsize=(8.5, 5))
fig.subplots_adjust(left=0.1, right=0.97, top=0.82, bottom=0.17)
place = {"route": (12, -16, "left"), "single": (-2, 16, "center"), "opus": (0, -30, "center"), "second": (12, -6, "left"), "first": (12, -14, "left")}
for name, label in METHODS.items():
    x, y = 1000 * cost(name), 100 * count(name, DOG) / len(DOG)
    ax.plot(x, y, "o", color=BLUE if name == "route" else MUTED, markersize=11, markeredgecolor="white", markeredgewidth=1.5, zorder=3)
    dx, dy, ha = place[name]
    ax.annotate(f"{label}\n${x / 1000:.4f}" if name == "route" else f"{label.replace(chr(10), ' ')}\n${x / 1000:.4f}", (x, y), (dx, dy), textcoords="offset points",
                ha=ha, va="bottom" if dy > 0 else "center" if abs(dy) < 10 else "center", fontweight="bold" if name == "route" else "normal", fontsize=10)
ax.set_xlim(0, 9)
ax.set_xticks(range(0, 9, 2))
ax.set_ylim(70, 100)
ax.xaxis.set_major_formatter(lambda v, _: f"${v / 1000:.3f}")
ax.yaxis.set_major_formatter("{x:.0f}%")
ax.set_xlabel("Model cost per photo")
ax.grid(color=GRID, linewidth=0.7)
ax.set_axisbelow(True)
ax.spines[:].set_visible(False)
ax.tick_params(length=0, pad=8)
finish(fig, "fig2-cost.png", "Most of what Opus clears, for 44% of its cost", "Share of 300 dog ticks cleared, by model cost per photo")
