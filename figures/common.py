"""Decisions, costs and shared style for the figures. Reads the third final test's saved answers."""
import csv, importlib.util, json
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
INK, GREY, GRID = "#222222", "#555555", "#DDDDDD"
BLUE, VERMILION, MUTED = "#0072B2", "#D55E00", "#8A8A8A"
spec = importlib.util.spec_from_file_location("phase_b_analyse", ROOT / "final-test-2/analyse.py")
stats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stats)  # exact 95% interval

with open(ROOT / "final-test-3/photos.csv") as f:
    species = {r["id"]: r["species"] for r in csv.DictReader(f)}
with open(ROOT / "final-test-3/raw.jsonl") as f:
    raw = {r["id"]: r for r in map(json.loads, f)}
DOG = [i for i in species if species[i].startswith("Dermacentor")]
BLACKLEGGED = [i for i in species if species[i].startswith("Ixodes")]
first = {i: raw[i]["wording"]["p_clear"] for i in species}
second = {i: raw[i]["ref"]["p_clear"] for i in species}
opus = {i: raw[i]["opus"]["answer"] == "dog_tick" for i in species}


def decide(i, name):
    """(cleared, USD) for one photo, by the rules in final-test-3/PROTOCOL.md."""
    r, token = raw[i], stats.CLEF_USD_PER_TOKEN
    c1, c2, usd = r["wording"]["tokens"] * token, r["ref"]["tokens"] * token, r["opus"]["usd"]
    if name == "opus":
        return opus[i], r["zoom_tokens"] * token + usd
    if name == "first":
        return first[i] >= 0.60, c1
    if name == "second":
        return second[i] >= 0.84, c2
    clear = first[i] >= 0.60 and (name == "single" or second[i] >= 0.84)
    asks = not clear and first[i] >= 0.20
    return clear or (asks and opus[i]), c1 + (c2 if name == "route" and first[i] >= 0.60 else 0) + (usd if asks else 0)


METHODS = {"route": "Two clef-2 methods agree,\nelse Opus if doubtful", "single": "One clef-2 method,\nelse Opus if doubtful",
           "opus": "Opus 5.6 on\nevery photo", "second": "Second clef-2\nmethod alone", "first": "First clef-2\nmethod alone"}


def count(name, ids):
    return sum(decide(i, name)[0] for i in ids)


def cost(name):
    return sum(decide(i, name)[1] for i in species) / len(species)


plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": INK, "xtick.color": GREY, "ytick.color": INK})


def finish(fig, name, title, subtitle):
    fig.text(0.02, 0.94, title, fontsize=14, fontweight="bold")
    fig.text(0.02, 0.88, subtitle)
    fig.text(0.02, 0.025, "Source: final-test-3/raw.jsonl", fontsize=9, color=GREY)
    fig.savefig(ROOT / "figures" / name, dpi=200, facecolor="white")
