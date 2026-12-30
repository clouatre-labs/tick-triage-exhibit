"""Figure 1: dog ticks cleared and blacklegged ticks wrongly cleared, with exact 95% intervals."""
from common import BLACKLEGGED, BLUE, DOG, GREY, GRID, METHODS, MUTED, count, finish, plt, stats

fig, axes = plt.subplots(1, 2, figsize=(10, 5), sharey=True)
fig.subplots_adjust(left=0.22, right=0.97, top=0.76, bottom=0.17, wspace=0.2)
for ax, ids, title in ((axes[0], DOG, "Dog ticks cleared (more is better)"), (axes[1], BLACKLEGGED, "Blacklegged wrongly cleared (fewer is better)")):
    for y, name in enumerate(METHODS):
        k, n = count(name, ids), len(ids)
        low, high = (100 * x for x in stats.interval(k, n))
        colour = BLUE if name == "route" else MUTED
        ax.plot([low, high], [y, y], color=colour, linewidth=2, solid_capstyle="round")
        ax.plot(100 * k / n, y, "o", color=colour, markersize=9, markeredgecolor="white", markeredgewidth=1.5, clip_on=False, zorder=3)
        ax.annotate(f"{k}/{n}", (100 * k / n, y), (0, 9), textcoords="offset points", ha="left" if k == 0 else "center", fontweight="bold" if name == "route" else "normal")
    ax.set_title(title, loc="left", fontsize=11)
    ax.xaxis.set_major_formatter("{x:.0f}%" if ids is DOG else "{x:.0f}%")
    ax.grid(axis="x", color=GRID, linewidth=0.7)
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
axes[0].set_xlim(65, 100)
axes[0].set_xticks(range(70, 101, 10))
axes[1].set_xlim(0, 3)
axes[1].set_xticks(range(4))
axes[1].axvline(2.5, color=GREY, linewidth=1.1, linestyle=(0, (6, 4)))
axes[1].annotate("safety limit, 2.5%", (2.5, 4.35), (-5, 0), textcoords="offset points", ha="right", va="center", color=GREY, fontsize=10)
axes[0].set_yticks(range(len(METHODS)), METHODS.values())
axes[0].set_ylim(4.6, -0.6)
finish(fig, "fig1-accuracy.png", "The route wrongly clears no blacklegged tick and stays close to Opus",
       "700 new photos: 300 dog ticks, 400 blacklegged. Bars are exact 95% intervals.")
