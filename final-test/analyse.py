"""Turn raw.jsonl into the pre-registered results. Usage: uv run python final-test/analyse.py [raw.jsonl photos.csv]"""
import csv, json, os, sys
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
CUTOFF = {"tuned": 0.60, "untuned": 0.75}
CLEF_USD_PER_TOKEN = 0.24 / 1e6


def cdf(k, n, p):
    return sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))


def solve(f):
    low, high = 0.0, 1.0
    for _ in range(60):
        mid = (low + high) / 2
        low, high = (mid, high) if f(mid) else (low, mid)
    return low


def interval(k, n):
    """Exact (Clopper-Pearson) 95% interval."""
    lower = 0.0 if k == 0 else solve(lambda p: 1 - cdf(k - 1, n, p) < 0.025)
    upper = 1.0 if k == n else solve(lambda p: cdf(k, n, p) > 0.025)
    return lower, upper


def mcnemar(a_only, b_only):
    n = a_only + b_only
    return min(1.0, 2 * cdf(min(a_only, b_only), n, 0.5)) if n else 1.0


def cleared(record, arm):
    if arm == "opus":
        return record["opus"].get("answer") == "dog_tick"
    return record[arm].get("p_clear", 0) >= CUTOFF[arm]


def main():
    raw, photos = sys.argv[1:3] if len(sys.argv) > 2 else (os.path.join(HERE, "raw.jsonl"), os.path.join(HERE, "photos.csv"))
    with open(photos) as f:
        info = {r["id"]: r for r in csv.DictReader(f)}
    with open(raw) as f:
        records = [json.loads(line) for line in f]
    arms, out = ("tuned", "untuned", "opus"), []
    show = lambda k, n: "{}/{} ({:.1%} to {:.1%})".format(k, n, *interval(k, n)) if n else "none"
    for title, keep in (("All photos", ("CA", "US")), ("Canada only", ("CA",)), ("US only", ("US",))):
        rows = [r for r in records if info[r["id"]].get("country", "US") in keep]
        black = [r for r in rows if info[r["id"]]["species"] == "Ixodes scapularis"]
        dog = [r for r in rows if info[r["id"]]["species"] != "Ixodes scapularis"]
        out += [f"## {title}", "", "| Method | Blacklegged wrongly cleared (95% CI) | Dog ticks cleared (95% CI) |", "|---|---|---|"]
        out += [f"| {a} | {show(sum(cleared(r, a) for r in black), len(black))} | {show(sum(cleared(r, a) for r in dog), len(dog))} |" for a in arms]
        out.append("")
        for other in ("untuned", "opus"):
            for name, group in (("blacklegged", black), ("dog tick", dog)):
                a = sum(cleared(r, "tuned") and not cleared(r, other) for r in group)
                b = sum(cleared(r, other) and not cleared(r, "tuned") for r in group)
                out.append(f"- Tuned vs {other}, {name}: cleared by tuned only {a}, by {other} only {b}, exact McNemar p = {mcnemar(a, b):.3g}")
        out.append("")
    out += ["## Cost per photo", ""]
    for a in ("tuned", "untuned"):
        ok = [r[a]["tokens"] for r in records if "tokens" in r[a]]
        out.append(f"- {a}: {sum(ok) / len(ok):,.0f} input tokens, ${sum(ok) / len(ok) * CLEF_USD_PER_TOKEN:.5f}")
    ok = [r["opus"] for r in records if "usd" in r["opus"]]
    mean = lambda key: sum(o[key] for o in ok) / len(ok)
    out.append(f"- opus: {mean('input_tokens'):,.0f} input and {mean('output_tokens'):,.0f} output tokens, ${mean('usd'):.5f}; total ${mean('usd') * len(ok):.2f}")
    errors = {a: sum("error" in r[a] or r[a].get("answer") == "invalid" for r in records) for a in arms}
    out += ["", f"Photos with no usable answer, sent to a person: {errors}", "", "## To look at by hand", ""]
    for r in records:
        calls, species = {a: cleared(r, a) for a in arms}, info[r["id"]]["species"]
        if len(set(calls.values())) > 1 or (species == "Ixodes scapularis" and any(calls.values())):
            out.append(f"- {r['id']} {species}, cleared by: {', '.join(a for a in arms if calls[a]) or 'none'}: {info[r['id']]['source']}")
    print("\n".join(out))


if __name__ == "__main__":
    main()
