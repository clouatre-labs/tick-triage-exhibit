"""Choose the third final test's photos from GBIF and write final-test-3/photos.csv. No model is called.

Usage: uv run python final-test-3/select_photos.py
GBIF grows over time, so a later run can pick other photos. The committed photos.csv is the sample.
Reuses the GBIF helpers of final-test-2/select_photos.py.
"""
import csv, importlib.util, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
spec = importlib.util.spec_from_file_location("phase_b_select", os.path.join(ROOT, "final-test-2", "select_photos.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
S.OPEN = ("licenses/by-nc/", "licenses/by-nc-sa/")  # one licence family for both species
SEED, YEARS = 5303, range(2026, 2009, -1)
NEED = {"Ixodes scapularis": 200, "Dermacentor variabilis": 150}  # per country


def main():
    rng, used, seen = random.Random(SEED), set(), set()
    for path in ("tuning", "final-test", "final-test-2"):
        with open(os.path.join(ROOT, path, "photos.csv")) as f:
            for r in csv.DictReader(f):
                used.add(" ".join(r["credit"].casefold().split()))
                seen.add(r["source"].rsplit("/", 1)[-1])
    with open(os.path.join(ROOT, "tuning", "early-pilot-observations.txt")) as f:
        pilot = set(f.read().split())
    pool = {(s, c): [r for y in YEARS for r in S.records(s, c, year=y)] for s in NEED for c in ("CA", "US")}
    observation = lambda r: (r.get("references") or "").rsplit("/", 1)[-1]
    for records in pool.values():  # anyone who took an earlier photo, under any name on that record
        for r in records:
            if observation(r) in seen | pilot:
                used |= S.names(r)
    print("names excluded:", len(used))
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
        w.writerows({"id": f"c{i:03d}", **r} for i, r in enumerate(rows))


if __name__ == "__main__":
    main()
