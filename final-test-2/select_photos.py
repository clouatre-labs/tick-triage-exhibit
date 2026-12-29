"""Choose the phase B photos from GBIF and write final-test-2/photos.csv. No model is called.

Usage: uv run python final-test-2/select_photos.py
GBIF grows over time, so a later run can pick other photos. The committed photos.csv is the sample.
Adapted from final-test/select_photos.py. Seed 4211. Exclusions: exactly the four
sets named in PROTOCOL.md (practice, hidden, early pilot, published final test),
by name. The inherited blanket exclusion of every photographer who ever recorded
in Canada is dropped: it is not in the protocol and it empties the US pool (see
RESULTS.md Departures). The year fallback runs 2026 down to 2005 or until twice
the need is available.
"""
import collections, csv, json, os, random, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DATASET = "50c9509d-22c7-4a22-a47d-8c48425ef4a7"  # iNaturalist research-grade observations
OPEN = ("publicdomain/zero", "licenses/by/", "licenses/by-sa/")
SPECIES = ("Ixodes scapularis", "Dermacentor variabilis")  # scarcer species picks first
PER_SPECIES, SEED = 200, 4211


def get(path, **params):
    url = f"https://api.gbif.org/v1/{path}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"User-Agent": "image-dataset-research/0.1"})
    time.sleep(1)
    with urllib.request.urlopen(request, timeout=90) as response:
        return json.load(response)


def records(species, country, **extra):
    key, offset = get("species/match", name=species)["usageKey"], 0
    while True:
        page = get("occurrence/search", datasetKey=DATASET, country=country, taxonKey=key,
                   mediaType="StillImage", limit=300, offset=offset, **extra)
        yield from page["results"]
        offset += 300
        if page["endOfRecords"]:
            return


def names(record):
    return {" ".join(n.casefold().split()) for n in (record.get("recordedBy"), record.get("rightsHolder")) if n}


def open_photo(record):
    """The first photo, if it is openly licensed. Later photos are never used."""
    photos = [m for m in record.get("media", []) if m.get("type") == "StillImage" and m.get("identifier")]
    if photos and "inaturalist-open-data" in photos[0]["identifier"]:
        if any(x in (photos[0].get("license") or "").lower() for x in OPEN):
            return photos[0]
    return None


def pick(pool, used, count, rng):
    """One random record per photographer, skipping photographers already used."""
    by_person = collections.defaultdict(list)
    for r in sorted(pool, key=lambda r: r["key"]):
        if names(r) and open_photo(r) and not names(r) & used:
            by_person[min(names(r))].append(r)
    people = sorted(by_person)
    rng.shuffle(people)
    chosen = []
    for person in people:
        r = rng.choice(by_person[person])
        if len(chosen) < count and not names(r) & used:
            used |= names(r)
            chosen.append(r)
    return chosen, len(people)


def main():
    rng = random.Random(SEED)
    used = set()
    for path in (os.path.join(ROOT, "tuning", "photos.csv"), os.path.join(HERE, "..", "final-test", "photos.csv")):
        with open(path) as f:
            used |= {" ".join(r["credit"].casefold().split()) for r in csv.DictReader(f)}
    with open(os.path.join(ROOT, "tuning", "early-pilot-observations.txt")) as f:
        pilot = set(f.read().split())
    canada = {s: list(records(s, "CA")) for s in SPECIES}
    found = [r for rs in canada.values() for r in rs if (r.get("references") or "").rsplit("/", 1)[-1] in pilot]
    for r in found:
        used |= names(r)
    print(f"early pilot records matched to a photographer: {len(found)}/{len(pilot)}; names excluded: {len(used)}")
    chosen = {}
    for s in SPECIES:
        chosen[s], available = pick(canada[s], used, PER_SPECIES, rng)
        print(f"{s}: Canada {len(chosen[s])} chosen of {available} photographers")
    for s in SPECIES:
        need, pool = PER_SPECIES - len(chosen[s]), []
        for year in range(2026, 2004, -1):
            pool += records(s, "US", year=year)
            people = {min(names(r)) for r in pool if names(r) and open_photo(r) and not names(r) & used}
            if len(people) >= 2 * need:
                break
        extra, available = pick(pool, used, need, rng)
        for r in extra:
            used |= names(r)
        chosen[s] += extra
        print(f"{s}: US {len(extra)} chosen of {available} photographers, years back to {year}, need {need}")
    rows = [dict(species=s, country=r["countryCode"], year=r.get("year"), source=r["references"],
                 photo_url=open_photo(r)["identifier"], credit=r.get("rightsHolder") or r.get("recordedBy"),
                 license=open_photo(r)["license"]) for s in SPECIES for r in chosen[s]]
    rng.shuffle(rows)
    with open(os.path.join(HERE, "photos.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, ["id", *rows[0]], lineterminator="\n")
        w.writeheader()
        w.writerows({"id": f"b{i:03d}", **r} for i, r in enumerate(rows))


if __name__ == "__main__":
    main()
