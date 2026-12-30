"""Phase D results from saved answers. Usage: python3 tuning/agreement-2026-12-29/analyse.py (from the repository root)."""
import csv, json
SP = {r["id"]: r["species"] for r in csv.DictReader(open("final-test-2/photos.csv"))}
B = {r["id"]: r for r in map(json.loads, open("final-test-2/raw.jsonl"))}; N = {r["id"]: r for r in map(json.loads, open("tuning/agreement-2026-12-29/raw.jsonl"))}
dog = {i for i in SP if SP[i].startswith("Dermacentor")}; w = {i: B[i]["frozen"]["p_clear"] for i in SP}; a = {i: N[i]["ref"].get("p_clear", 0) for i in SP}
opus = {i: N[i]["opus"] or B[i]["frozen_opus"] for i in SP}
W, A = {i for i in SP if w[i] >= .6}, {i for i in SP if a[i] >= .84}
def show(name, s, ask=(), clef=0):
    print(f"{name:34} dog {len(s & dog)}/{len(dog)} missed {len(s - dog)}/{len(SP) - len(dog)} {sorted(s - dog)} Opus calls {len(ask)} usd/photo {(clef * .24e-6 + sum(opus[i].get('usd', 0) for i in ask) / len(SP)):.4f}")
tw = sum(B[i]["frozen"]["tokens"] for i in SP) / len(SP); ta = sum(N[i]["ref"].get("tokens", 0) for i in SP) / len(SP)
print("photos", len(N), "errors", sum("error" in N[i]["ref"] or "error" in N[i]["opus"] for i in SP), "no box", sum(N[i]["ref"].get("det", 0) is None for i in SP))
show("wording", W, clef=tw); show("autocrop-ref", A, clef=ta); show("agreement", W & A, clef=tw + ta)
for name, base, clef, low in (("wording, then Opus", W, tw, 0), ("wording, then Opus, floor 0.20", W, tw, .2), ("agreement, then Opus", W & A, tw + ta, 0), ("ROUTE agreement, Opus, floor 0.20", W & A, tw + ta, .2)):
    ask = {i for i in SP if i not in base and w[i] >= low}; show(name, base | {i for i in ask if opus[i].get("answer") == "dog_tick"}, ask, clef)
pairs = [(w[i], a[i]) for i in SP if i not in dog]
for d in ("practice", "hidden"):
    x, y = ({r["id"]: r for r in json.load(open(f"tuning/methods/{m}/predict.{d}.json"))} for m in ("wording", "autocrop-ref"))
    pairs += [(x[i]["p_clear"], y[i]["p_clear"]) for i in x if x[i]["label"] == "blacklegged"]
def ranks(v):
    o = sorted(range(len(v)), key=v.__getitem__); r = [0] * len(v)
    for k, i in enumerate(o): r[i] = k
    return r
rx, ry = ranks([p[0] for p in pairs]), ranks([p[1] for p in pairs]); n = len(pairs); m = (n - 1) / 2
print("blacklegged pooled", n, "spearman", round(sum((x - m) * (y - m) for x, y in zip(rx, ry)) / sum((x - m) ** 2 for x in rx), 3))
for q in (.05, .1):
    k = round(q * n); both = sum(x >= n - k and y >= n - k for x, y in zip(rx, ry)); print(f"top {q:.0%} ({k} each): in both {both}, expected if independent {k * k / n:.1f}")
