"""Judge each photo once with wording, autocrop-ref and Claude Opus 5.6. One pass; resumes.

Usage: see PROTOCOL.md. `run.py check <practice set dir>` judges 6 practice photos into check.jsonl instead;
`run.py pilot` judges pilot/photos.csv into pilot/raw.jsonl.
Needs hwo and OPENROUTER_API_KEY. The full run starts only when PREREGISTRATION.txt exists.
"""
import csv, datetime, importlib.util, json, os, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
os.environ.setdefault("TICK_CACHE", os.path.join(HERE, "cache"))
BUDGET_USD = 10.0


def load(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


B = load("phase_b", "final-test-2", "run.py")  # fetch, ask_opus, attempt and the wording method
REF = load("autocrop_ref", "tuning", "methods", "autocrop-ref", "predict.py")

LOCAL, _ask = threading.local(), B.TUNED.ask


def ask(questions, images):
    """Same call as before; keeps the zoom step's tokens, which Opus alone also pays for."""
    out = _ask(questions, images)
    if "tile" in questions:
        LOCAL.zoom_tokens = out["usage"]["input_tokens"]
    return out


B.TUNED.ask = ask


def judge(item):
    photo_id, photo, url = item
    out = {"id": photo_id, "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    failed = {} if os.path.exists(photo) else B.attempt(B.fetch, url, photo)
    if failed:
        return {**out, "error": failed["error"]}  # goes to a person, never replaced
    with tempfile.TemporaryDirectory() as tmp:
        out["wording"] = B.attempt(B.TUNED.predict, [photo], tmp)  # leaves its crop at z.jpg
        out["zoom_tokens"] = LOCAL.__dict__.pop("zoom_tokens", 0)
        out["ref"] = B.attempt(REF.predict, [photo], tmp)
        out["opus"] = B.attempt(B.ask_opus, os.path.join(tmp, "z.jpg")) if "p_clear" in out["wording"] else {"error": "no crop"}
    return out


def main():
    if sys.argv[1:2] == ["check"]:
        with open(os.path.join(sys.argv[2], "labels.json")) as f:
            items = [(r["id"], os.path.join(sys.argv[2], r["files"][0]), None) for r in json.load(f)[:6]]
        path = os.path.join(HERE, "check.jsonl")
    else:
        pilot = sys.argv[1:2] == ["pilot"]
        base = os.path.join(HERE, "pilot") if pilot else HERE
        if not pilot and not os.path.exists(os.path.join(HERE, "PREREGISTRATION.txt")):
            sys.exit("PREREGISTRATION.txt is missing: register the protocol first")
        os.makedirs(os.path.join(HERE, "photos"), exist_ok=True)
        with open(os.path.join(base, "photos.csv")) as f:
            items = [(r["id"], os.path.join(HERE, "photos", r["id"] + ".jpg"), r["photo_url"]) for r in csv.DictReader(f)]
        path = os.path.join(base, "raw.jsonl")
    done = {}
    if os.path.exists(path):
        with open(path) as f:
            done = {r["id"]: r for r in map(json.loads, f)}
    spent = sum(r.get("opus", {}).get("usd", 0) for r in done.values())
    todo = [i for i in items if i[0] not in done]
    with ThreadPoolExecutor(6) as pool, open(path, "a") as out:
        for k in range(0, len(todo), 12):
            if spent >= BUDGET_USD:
                print("Opus budget reached; test incomplete")
                break
            for r in pool.map(judge, todo[k:k + 12]):
                out.write(json.dumps(r) + "\n")
                out.flush()
                spent += r.get("opus", {}).get("usd", 0)
    print(f"spent on Opus: ${spent:.2f}")


if __name__ == "__main__":
    main()
