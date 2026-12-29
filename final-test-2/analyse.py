"""Turn raw.jsonl into the phase B registered results. Usage: uv run python final-test-2/analyse.py"""
import csv, json, os
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
CUTOFF = 0.60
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


def stage_clear(record, arm):
    """frozen / fullphoto / twostage decisions."""
    entry = record.get(arm, {})
    return entry.get("decision") is True


def opus_clear(record, arm):
    return record.get(arm, {}).get("answer") == "dog_tick"


def cascade_clear(record, stage_arm, opus_arm):
    return stage_clear(record, stage_arm) or opus_clear(record, opus_arm)


def cleared(record, arm):
    if arm == "frozen":
        return stage_clear(record, "frozen")
    if arm == "fullphoto":
        return stage_clear(record, "fullphoto")
    if arm == "twostage":
        return stage_clear(record, "twostage")
    if arm == "frozen->opus":
        return cascade_clear(record, "frozen", "frozen_opus")
    if arm == "twostage->opus":
        return cascade_clear(record, "twostage", "twostage_opus")
    raise ValueError(arm)


ARMS = ("frozen", "fullphoto", "twostage", "frozen->opus", "twostage->opus")


def main():
    with open(os.path.join(HERE, "photos.csv")) as f:
        info = {r["id"]: r for r in csv.DictReader(f)}
    with open(os.path.join(HERE, "raw.jsonl")) as f:
        records = [json.loads(line) for line in f]
    out = []
    show = lambda k, n: "{}/{} ({:.1%} to {:.1%})".format(k, n, *interval(k, n)) if n else "none"

    # tokens per photo per stage route from steps.csv
    steps = {}
    with open(os.path.join(HERE, "steps.csv")) as f:
        for r in csv.DictReader(f):
            steps.setdefault(r["id"], {})[r["step"]] = int(r["tokens"])
    opus_usd = lambda r: sum(r.get(a, {}).get("usd", 0.0) for a in ("frozen_opus", "twostage_opus"))
    spent_opus = sum(opus_usd(r) for r in records)

    for title, keep in (("All photos", ("CA", "US")), ("Canada only", ("CA",)), ("US only", ("US",))):
        rows = [r for r in records if info[r["id"]].get("country", "US") in keep]
        black = [r for r in rows if info[r["id"]]["species"] == "Ixodes scapularis"]
        dog = [r for r in rows if info[r["id"]]["species"] != "Ixodes scapularis"]
        out += [f"## {title}", "",
                "| Route | Blacklegged wrongly cleared (95% CI) | Dog ticks cleared (95% CI) |", "|---|---|---|"]
        out += [f"| {a} | {show(sum(cleared(r, a) for r in black), len(black))} | "
                f"{show(sum(cleared(r, a) for r in dog), len(dog))} |" for a in ARMS]
        out.append("")
        for a, b in (("frozen", "twostage"),):
            for name, group in (("blacklegged", black), ("dog tick", dog)):
                x = sum(cleared(r, a) and not cleared(r, b) for r in group)
                y = sum(cleared(r, b) and not cleared(r, a) for r in group)
                out.append(f"- {a} vs {b}, {name}: cleared by {a} only {x}, by {b} only {y}, exact McNemar p = {mcnemar(x, y):.3g}")
        out.append("")

    out += ["## Unclear-set sizes", ""]
    n = len(records)
    for a in ("frozen", "fullphoto", "twostage"):
        unc = sum(not stage_clear(r, a) and "p_clear" in r.get(a, {}) for r in records)
        err = sum("p_clear" not in r.get(a, {}) and "error" not in r.get(a, {}) for r in records)
        out.append(f"- {a}: unclear {unc}/{n}; no answer (person) {sum('error' in r.get(a, {}) or 'error' in r for r in records)}")
    out.append(f"- photos with download error: {sum('error' in r for r in records)}")
    out += ["", "## Cost per photo", ""]
    for arm, keys in (("frozen", ("frozen_tile", "frozen_judge")),
                      ("fullphoto", ("fullphoto",)),
                      ("twostage", ("fullphoto",))):
        toks = [sum(steps.get(r["id"], {}).get(k, 0) for k in keys)
                + (steps.get(r["id"], {}).get("frozen_judge", 0) if arm == "twostage" and r["twostage"].get("escalated") else 0)
                for r in records if "error" not in r]
        out.append(f"- {arm}: {sum(toks) / len(toks):,.0f} input tokens, ${sum(toks) / len(toks) * CLEF_USD_PER_TOKEN:.5f} per photo")
    ok = [r for r in records if r.get("frozen_opus", {}).get("usd") is not None and r["frozen_opus"]]
    mean = lambda rs, key: sum(x[key] for x in rs) / len(rs) if rs else 0
    out.append(f"- opus on frozen unclear: {len(ok)} photos, {mean([r['frozen_opus'] for r in ok], 'input_tokens'):,.0f} in / "
               f"{mean([r['frozen_opus'] for r in ok], 'output_tokens'):,.0f} out tokens, ${mean([r['frozen_opus'] for r in ok], 'usd'):.5f} each")
    ok2 = [r["twostage_opus"] for r in records if r.get("twostage_opus")]
    out.append(f"- opus on twostage unclear: {len(ok2)} photos, ${mean(ok2, 'usd'):.5f} each")
    out.append(f"- Opus total spend: ${spent_opus:.4f}")
    errors = {a: sum("error" in r.get(a, {}) or r.get(a, {}).get("answer") == "invalid" for r in records) for a in
              ("frozen", "fullphoto", "frozen_opus", "twostage_opus")}
    out += ["", f"Route entries with errors (sent to a person): {errors}", "", "## To look at by hand", ""]
    for r in records:
        calls = {a: cleared(r, a) for a in ARMS}
        species = info[r["id"]]["species"]
        wrong = species == "Ixodes scapularis" and any(calls.values())
        disagree = stage_clear(r, "frozen") != stage_clear(r, "twostage")
        if wrong or disagree:
            out.append(f"- {r['id']} {species}, cleared by: {', '.join(a for a in ARMS if calls[a]) or 'none'}"
                       f"{'; frozen-vs-twostage disagreement' if disagree else ''}: {info[r['id']]['source']}")
    print("\n".join(out))


if __name__ == "__main__":
    main()
