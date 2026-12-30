"""Ask Claude Opus 5.6 once about each hidden photo, on the wording crop and on the detector crop. Resumes; $4 cap.

Usage: PYTHONPATH=tuning uv run --with torch --with torchvision --with transformers --with pillow python bar.py <hidden set dir>
"""
import importlib.util, json, os, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; OUT = H + "/bar.jsonl"
os.environ.setdefault("TICK_CACHE", H + "/../cache")
s = importlib.util.spec_from_file_location("phase_b", H + "/../../final-test-2/run.py")
B = importlib.util.module_from_spec(s); s.loader.exec_module(B)
from crop import crop
done = {json.loads(l)["id"]: json.loads(l) for l in open(OUT)} if os.path.exists(OUT) else {}
spent = sum(r[k].get("usd", 0) for r in done.values() for k in ("tile", "auto"))
def one(r):
    with tempfile.TemporaryDirectory() as t:
        g = t + "/p.jpg"; Image.open(f"{D}/{r['files'][0]}").convert("RGB").save(g, quality=92)
        f = B.attempt(B.TUNED.predict, [g], t); a = t + "/auto.jpg"; d = crop(g, a)
        tile = B.attempt(B.ask_opus, t + "/z.jpg") if "error" not in f else f
        return {"id": r["id"], "label": r["label"], "tile": tile, "auto": B.attempt(B.ask_opus, a) if d is not None else {"answer": "unsure"}}
todo = [r for r in json.load(open(D + "/labels.json")) if r["id"] not in done]
with ThreadPoolExecutor(6) as ex, open(OUT, "a") as out:
    for i in range(0, len(todo), 12):
        if spent > 4: print("cap reached"); break
        for r in ex.map(one, todo[i:i + 12]):
            out.write(json.dumps(r) + "\n"); out.flush(); spent += sum(r[k].get("usd", 0) for k in ("tile", "auto"))
print("usd", round(spent, 2))
