"""Time each step on the 20 practice photos of check.jsonl and compare the decisions with that earlier run.

Usage: uv run --with pillow python final-test/timing.py
Not registered, and run after the final test. One photo at a time, with fresh model calls. Writes timing.jsonl.
"""
import csv, json, os, statistics, sys, tempfile, time

os.environ["TICK_CACHE"] = tempfile.mkdtemp()  # no saved answers
import run
from analyse import cleared


def main():
    with open(os.path.join(run.HERE, "check.jsonl")) as f:
        before = {r["id"]: r for r in map(json.loads, f)}
    with open(os.path.join(run.TUNING, "photos.csv")) as f:
        photos = {r["id"]: r["photo_urls"].split()[0] for r in csv.DictReader(f) if r["set"] == "practice"}
    rows = []
    for i, old in before.items():
        with tempfile.TemporaryDirectory() as tmp:
            photo = os.path.join(tmp, "photo.jpg")
            run.fetch(photos[i], photo)
            t0 = time.perf_counter()
            tuned = run.TUNED.predict([photo], tmp)
            t1 = time.perf_counter()
            opus = run.ask_opus(os.path.join(tmp, "z.jpg"))
            t2 = time.perf_counter()
        new = {"tuned": tuned, "opus": opus}
        rows.append({"id": i, "clef_seconds": round(t1 - t0, 2), "opus_seconds": round(t2 - t1, 2), **new,
                     "same_decision": {a: cleared(new, a) == cleared(old, a) for a in new}})
    with open(os.path.join(run.HERE, "timing.jsonl"), "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in rows)
    for key in ("clef_seconds", "opus_seconds"):
        values = [r[key] for r in rows]
        print(f"{key}: median {statistics.median(values):.1f}, range {min(values):.1f} to {max(values):.1f}")
    for a in ("tuned", "opus"):
        print(f"{a}: same decision as before on {sum(r['same_decision'][a] for r in rows)}/{len(rows)}")
    print(f"largest score change: {max(abs(r['tuned']['p_clear'] - before[r['id']]['tuned']['p_clear']) for r in rows):.3f}")
    print(f"Opus cost: ${sum(r['opus']['usd'] for r in rows):.2f}")


if __name__ == "__main__":
    main()
