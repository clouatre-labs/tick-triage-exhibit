"""Figure 3: the two clef-2 scores for every photo, and the three wrongful clears that agreement stopped."""
from common import BLACKLEGGED, BLUE, DOG, GREY, GRID, VERMILION, finish, first, plt, second

fig, ax = plt.subplots(figsize=(8.5, 6.6))
fig.subplots_adjust(left=0.1, right=0.97, top=0.8, bottom=0.14)
ax.fill_between([0.60, 1], 0.84, 1, color="#E3EEF6", linewidth=0, zorder=0)
ax.plot([0.60, 0.60], [0, 1], color=GREY, linewidth=1.1, linestyle=(0, (6, 4)))
ax.plot([0, 1], [0.84, 0.84], color=GREY, linewidth=1.1, linestyle=(0, (6, 4)))
for ids, colour, marker, label in ((DOG, BLUE, "o", "dog tick"), (BLACKLEGGED, VERMILION, "^", "blacklegged tick")):
    ax.scatter([first[i] for i in ids], [second[i] for i in ids], s=34, color=colour, marker=marker, alpha=0.75, edgecolor="white", linewidth=0.6, label=label, zorder=2)
for i in BLACKLEGGED:
    if first[i] >= 0.60:
        ax.plot(first[i], second[i], "o", markersize=15, markerfacecolor="none", markeredgecolor="#222222", markeredgewidth=1.4, zorder=4)
        ax.annotate(i, (first[i], second[i]), (11, -13), textcoords="offset points", fontsize=10, fontweight="bold")
ax.annotate("both agree: cleared", (0.8, 1.012), ha="center", fontsize=10, fontweight="bold", annotation_clip=False)
ax.annotate("first method's cutoff, 0.60", (0.61, 0.02), fontsize=10, color=GREY)
ax.annotate("second method's cutoff, 0.84", (0.01, 0.85), fontsize=10, color=GREY)
ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="First clef-2 score (wording)", ylabel="Second clef-2 score (autocrop-ref)")
ax.grid(color=GRID, linewidth=0.7)
ax.set_axisbelow(True)
ax.spines[:].set_visible(False)
ax.tick_params(length=0)
fig.legend(loc="upper left", bbox_to_anchor=(0.01, 0.875), ncols=2, frameon=False, handletextpad=0.3)
finish(fig, "fig3-agreement.png", "The second method stopped all three wrongful clears, one of them barely",
       "Every photo's two scores. Circled: blacklegged ticks the first method alone would clear.")
