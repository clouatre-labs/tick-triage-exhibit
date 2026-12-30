"""Run autocrop-ref on the phase B photos, and Opus where wording cleared a photo and autocrop-ref did not. Resumes.

Usage: PYTHONPATH=tuning uv run --with torch --with torchvision --with transformers --with pillow python tuning/agreement-2026-12-29/run.py <photo dir>
"""
import importlib.util, json, os, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); ROOT = H + "/../.."; D = sys.argv[1]; OUT = H + "/raw.jsonl"
os.environ.setdefault("TICK_CACHE", ROOT + "/tuning/cache")
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
B = load("phase_b", ROOT + "/final-test-2/run.py"); R = load("autocrop_ref", ROOT + "/tuning/methods/autocrop-ref/predict.py")
W = {r["id"]: r["frozen"]["p_clear"] for r in map(json.loads, open(ROOT + "/final-test-2/raw.jsonl"))}
done = {r["id"]: r for r in map(json.loads, open(OUT))} if os.path.exists(OUT) else {}
spent = sum(r["opus"].get("usd", 0) for r in done.values())
def one(i):
    with tempfile.TemporaryDirectory() as t:
        p = f"{D}/{i}.jpg"; ref = B.attempt(R.predict, [p], t); out = {"id": i, "ref": ref, "opus": {}}
        if W[i] >= .6 and ref.get("p_clear", 0) < R.CUTOFF:
            w = B.attempt(B.TUNED.predict, [p], t); out["wording_again"] = w.get("p_clear")
            out["opus"] = B.attempt(B.ask_opus, t + "/z.jpg") if "p_clear" in w else w
        return out
todo = [i for i in W if i not in done]
with ThreadPoolExecutor(6) as ex, open(OUT, "a") as f:
    for k in range(0, len(todo), 12):
        if spent > 2: print("Opus cap reached"); break
        for r in ex.map(one, todo[k:k + 12]): f.write(json.dumps(r) + "\n"); f.flush(); spent += r["opus"].get("usd", 0)
print("new Opus usd", round(spent, 3))
