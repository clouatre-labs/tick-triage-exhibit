"""Recompute phase C numbers from saved answers, without score.py. Usage: python3 check.py (from the repository root)."""
import csv, json
SP = {(r["set"], r["id"]): r["species"] for r in csv.DictReader(open("tuning/photos.csv"))}
CUT = {"wording": .6, "autocrop": .6, "autocrop-narrow": .574, "autocrop-fused": .6, "autocrop-ref": .84}
def load(m, d): return {r["id"]: r for r in json.load(open(f"tuning/methods/{m}/predict.{d}.json"))}
for d, ms in (("practice", list(CUT)), ("hidden", ["wording", "autocrop-ref"])):
    for m in ms:
        P = load(m, d); bad = [i for i, r in P.items() if (r["label"] == "blacklegged") != SP[d, i].startswith("Ixodes")]
        b = [r["p_clear"] for r in P.values() if r["label"] == "blacklegged"]; o = [r["p_clear"] for r in P.values() if r["label"] != "blacklegged"]
        auc = sum((x > y) + .5 * (x == y) for x in o for y in b) / len(b) / len(o)
        print(d, m, f"cleared {sum(x >= CUT[m] for x in o)}/{len(o)} missed {sum(x >= CUT[m] for x in b)}/{len(b)} auc {auc:.3f} label mismatches {len(bad)}")
W, A = load("wording", "hidden"), load("autocrop-ref", "hidden"); O = {r["id"]: r["tile"] for r in map(json.loads, open("tuning/ablation-2026-12-29-c/bar.jsonl"))}
dog = {i for i in W if W[i]["label"] != "blacklegged"}; both = {i for i in W if W[i]["p_clear"] >= .6 and A[i]["p_clear"] >= .84}
clef = sum(W[i]["tokens"] + A[i]["tokens"] for i in W) / len(W) * .24e-6
for low in (0, .1, .2, .3):
    ask = {i for i in W if i not in both and max(W[i]["p_clear"], A[i]["p_clear"]) >= low and W[i]["p_clear"] >= low}
    f = both | {i for i in ask if O[i].get("answer") == "dog_tick"}
    print(f"agree, else Opus when wording p>={low}: dog {len(f & dog)}/{len(dog)} missed {len(f - dog)} Opus calls {len(ask)} usd/photo {clef + sum(O[i].get('usd', 0) for i in ask) / len(W):.4f}")
