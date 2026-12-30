"""Choose the pilot photos, with no photographer from the main list. No model is called.

Usage: uv run python final-test-3/pilot/select_photos.py [saved GBIF records.json]
Without a file it queries GBIF, as the main selection does.
"""
import csv, importlib.util, json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
spec = importlib.util.spec_from_file_location("main_select", os.path.join(HERE, "..", "select_photos.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)
S, NEED = M.S, {"Ixodes scapularis": 30, "Dermacentor variabilis": 20}  # per country
rng, used, seen = random.Random(5304), set(), set()
for path in ("tuning", "final-test", "final-test-2", "final-test-3"):
    with open(os.path.join(ROOT, path, "photos.csv")) as f:
        for r in csv.DictReader(f):
            used.add(" ".join(r["credit"].casefold().split()))
            seen.add(r["source"].rsplit("/", 1)[-1])
with open(os.path.join(ROOT, "tuning", "early-pilot-observations.txt")) as f:
    seen |= set(f.read().split())
saved = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else None
pool = {(s, c): [r for r in saved[s] if r["countryCode"] == c] if saved else [r for y in M.YEARS for r in S.records(s, c, year=y)]
        for s in NEED for c in ("CA", "US")}
for records in pool.values():
    for r in records:
        if (r.get("references") or "").rsplit("/", 1)[-1] in seen:
            used |= S.names(r)
rows = []
for (s, c), records in pool.items():
    chosen, available = S.pick(records, used, NEED[s], rng)
    print(f"{s} {c}: {len(chosen)} chosen of {available} photographers")
    for r in chosen:
        photo = S.open_photo(r)
        rows.append(dict(species=s, country=c, year=r.get("year"), source=r["references"], photo_url=photo["identifier"],
                         credit=r.get("rightsHolder") or r.get("recordedBy"), license=photo["license"]))
rng.shuffle(rows)
with open(os.path.join(HERE, "photos.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, ["id", *rows[0]], lineterminator="\n")
    w.writeheader()
    w.writerows({"id": f"p{i:03d}", **r} for i, r in enumerate(rows))
