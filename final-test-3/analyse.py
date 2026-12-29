"""Print the registered results as Markdown. Usage: uv run python final-test-3/analyse.py [raw.jsonl photos.csv]"""
import csv, importlib.util, json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("phase_b_analyse", os.path.join(HERE, "..", "final-test-2", "analyse.py"))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)  # exact interval and McNemar test
RAW, PHOTOS = sys.argv[1:3] if len(sys.argv) > 2 else (os.path.join(HERE, "raw.jsonl"), os.path.join(HERE, "photos.csv"))
with open(PHOTOS) as f:
    photos = {r["id"]: r for r in csv.DictReader(f)}
with open(RAW) as f:
    raw = {r["id"]: r for r in map(json.loads, f)}
USD = P.CLEF_USD_PER_TOKEN


def facts(i):
    """Decisions and costs for one photo. A missing answer never clears a photo."""
    r = raw.get(i, {})
    w, a, o = r.get("wording", {}), r.get("ref", {}), r.get("opus", {})
    pw, pa, dog = w.get("p_clear", 0), a.get("p_clear", 0), o.get("answer") == "dog_tick"
    both, usd = pw >= 0.60 and pa >= 0.84, o.get("usd", 0)
    cw, ca = w.get("tokens", 0) * USD, a.get("tokens", 0) * USD
    zoom = r.get("zoom_tokens", 0) * USD
    asks, asks_plain = not both and pw >= 0.20, 0.20 <= pw < 0.60
    return {"pw": pw, "pa": pa,
            "Route": (both or (asks and dog), cw + (ca if pw >= 0.60 else 0) + (usd if asks else 0)),
            "Opus alone": (dog, zoom + usd),
            "Route without agreement": (pw >= 0.60 or (asks_plain and dog), cw + (usd if asks_plain else 0)),
            "wording": (pw >= 0.60, cw), "autocrop-ref": (pa >= 0.84, ca), "Agreement alone": (both, cw + (ca if pw >= 0.60 else 0)),
            "asks": asks}


F = {i: facts(i) for i in photos}
METHODS = ("Route", "Opus alone", "Route without agreement", "wording", "autocrop-ref", "Agreement alone")
DOG = [i for i in photos if photos[i]["species"].startswith("Dermacentor")]
BL = [i for i in photos if photos[i]["species"].startswith("Ixodes")]


def share(k, n):
    low, high = P.interval(k, n)
    return f"{k}/{n} ({low:.1%} to {high:.1%})"


def clears(method, ids):
    return [i for i in ids if F[i][method][0]]


def table(title, dog, bl):
    if not dog or not bl:
        return
    print(f"\n## {title}\n\n| Method | Dog ticks cleared | Blacklegged wrongly cleared | Cost per photo |\n|---|---|---|---|")
    for m in METHODS:
        usd = sum(F[i][m][1] for i in dog + bl) / len(dog + bl)
        print(f"| {m} | {share(len(clears(m, dog)), len(dog))} | {share(len(clears(m, bl)), len(bl))} | ${usd:.4f} |")


def ranks(values):
    """Average ranks, so ties are handled."""
    order, out, k = sorted(range(len(values)), key=values.__getitem__), [0.0] * len(values), 0
    while k < len(order):
        e = k
        while e + 1 < len(order) and values[order[e + 1]] == values[order[k]]:
            e += 1
        for j in range(k, e + 1):
            out[order[j]] = (k + e) / 2
        k = e + 1
    return out


def correlation(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** 0.5


failed = [i for i in photos if i not in raw or "error" in raw[i] or any("error" in raw[i].get(k, {}) for k in ("wording", "ref", "opus"))]
print(f"# Analysis\n\nPhotos: {len(photos)} ({len(DOG)} dog, {len(BL)} blacklegged). Judged: {sum(i in raw for i in photos)}. With a failed call: {len(failed)} {failed}")
table("All photos", DOG, BL)
for c, name in (("CA", "Canada"), ("US", "United States")):
    table(name, [i for i in DOG if photos[i]["country"] == c], [i for i in BL if photos[i]["country"] == c])

missed = clears("Route", BL)
high = P.interval(len(missed), len(BL))[1]
lost = [i for i in DOG if F[i]["Opus alone"][0] and not F[i]["Route"][0]]
gained = [i for i in DOG if F[i]["Route"][0] and not F[i]["Opus alone"][0]]
lost_high = P.interval(len(lost), len(DOG))[1]
ids, rng, ratios = list(photos), random.Random(5303), []
for _ in range(10000):
    s = rng.choices(ids, k=len(ids))
    ratios.append(sum(F[i]["Route"][1] for i in s) / sum(F[i]["Opus alone"][1] for i in s))
ratios.sort()
ratio = sum(F[i]["Route"][1] for i in ids) / sum(F[i]["Opus alone"][1] for i in ids)
passed = [high < 0.025, lost_high < 0.05, ratios[9749] < 0.50]
notes = (f"route wrongly cleared {share(len(missed), len(BL))} {missed}",
         f"Opus alone cleared and the route did not: {share(len(lost), len(DOG))} {lost}; the reverse: {len(gained)}",
         f"cost ratio {ratio:.3f} ({ratios[249]:.3f} to {ratios[9749]:.3f})")
print("\n## Hypotheses, in registered order\n")
for k, (ok, note) in enumerate(zip(passed, notes)):
    kind = "confirmatory" if all(passed[:k]) else "descriptive only, an earlier hypothesis failed"
    print(f"- **H{k + 1} {'passes' if ok else 'fails'}** ({kind}): {note}")

print("\n## Secondary\n")
for m in METHODS:
    print(f"- {m}: blacklegged wrongly cleared {clears(m, BL)}")
a, b = set(missed), set(clears("Route without agreement", BL))
print(f"- Route against route without agreement, blacklegged: {len(a - b)} and {len(b - a)} discordant, exact McNemar p = {P.mcnemar(len(a - b), len(b - a)):.3f}")
print(f"- Spearman correlation of the two clef-2 scores on blacklegged ticks: {correlation(ranks([F[i]['pw'] for i in BL]), ranks([F[i]['pa'] for i in BL])):.2f}")
print(f"- Opus calls made by the route: {sum(F[i]['asks'] for i in photos)} of {len(photos)}")
