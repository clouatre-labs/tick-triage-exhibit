"""Judge each photo with the tuned method, the untuned method and Claude Opus 5.6.

Usage: uv run --with pillow python final-test/run.py           the final test, once PREREGISTRATION.txt holds the DOI
       uv run --with pillow python final-test/run.py --check N  N practice photos, to check answer format and cost
Needs hwo and OPENROUTER_API_KEY. Finished photos are kept, so a stopped run resumes.
"""
import base64, csv, datetime, importlib.util, io, json, os, sys, tempfile, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
TUNING = os.path.join(HERE, "..", "tuning")
os.environ.setdefault("TICK_CACHE", os.path.join(HERE, "cache"))
sys.path.insert(0, TUNING)
BUDGET_USD = 10.0
OPUS = "anthropic/claude-opus-5.6"


def method(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(TUNING, "methods", name, "predict.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


TUNED, UNTUNED = method("wording"), method("start")


def opus_prompt():
    """The same written descriptions clef-2 receives."""
    pale, stage = TUNED.Q["pale_detail"], TUNED.Q["stage"]
    lines = ["Image 1 is a close-up from a photo submitted by a member of the public.",
             "It shows an American dog tick or a blacklegged tick. Decide which.", "",
             pale["instructions"], f"Yes (dog tick): {pale['criteria']['true']}",
             f"No: {pale['criteria']['false']}", "", stage["instructions"]]
    lines += [f"- {k}: {v}" for k, v in stage["criteria"].items()]
    lines += ["", "Answer dog_tick, blacklegged or unsure. A dog_tick answer removes the photo from a person's queue, "
              "so calling a blacklegged tick a dog tick is the costly mistake. Answer unsure if you cannot tell."]
    return "\n".join(lines)


def ask_opus(crop):
    with open(crop, "rb") as f:
        image = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()
    body = {"model": OPUS, "max_tokens": 4000, "reasoning": {"effort": "medium"},
            "provider": {"only": ["anthropic"], "allow_fallbacks": False},
            "messages": [{"role": "user", "content": [{"type": "image_url", "image_url": {"url": image}},
                                                      {"type": "text", "text": opus_prompt()}]}],
            "response_format": {"type": "json_schema", "json_schema": {"name": "tick", "strict": True, "schema": {
                "type": "object", "additionalProperties": False, "required": ["answer"],
                "properties": {"answer": {"type": "string", "enum": ["dog_tick", "blacklegged", "unsure"]}}}}}}
    request = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(body).encode(),
                                     {"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"],
                                      "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=180) as response:
        reply = json.load(response)
    usage, choice = reply["usage"], reply["choices"][0]
    out = {"model": reply.get("model"), "finish": choice.get("finish_reason"), "input_tokens": usage["prompt_tokens"],
           "output_tokens": usage["completion_tokens"], "usd": usage["cost"]}
    try:
        out["answer"] = json.loads(choice["message"]["content"])["answer"]
    except (KeyError, TypeError, ValueError):
        out["answer"] = "invalid"  # goes to a person; never asked again
    return out


def attempt(call, *args):
    """Retry failed connections only. A photo with no answer goes to a person."""
    for wait in (5, 20, None):
        try:
            return call(*args)
        except Exception as e:
            if wait is None:
                return {"error": f"{type(e).__name__}: {e}"[:200]}
            time.sleep(wait)


def fetch(url, path):
    request = urllib.request.Request(url, headers={"User-Agent": "image-dataset-research/0.1"})
    with urllib.request.urlopen(request, timeout=90) as response:
        image = ImageOps.exif_transpose(Image.open(io.BytesIO(response.read()))).convert("RGB")
    image.thumbnail((2048, 2048))
    image.save(path, quality=92)
    return {}


def main():
    check = int(sys.argv[2]) if sys.argv[1:2] == ["--check"] else 0
    if not check and not os.path.exists(os.path.join(HERE, "PREREGISTRATION.txt")):
        sys.exit("Pre-register first: PREREGISTRATION.txt must hold the DOI.")
    if check:
        with open(os.path.join(TUNING, "photos.csv")) as f:
            rows = [{**r, "photo_url": r["photo_urls"].split()[0]} for r in csv.DictReader(f) if r["set"] == "practice"][:check]
    else:
        with open(os.path.join(HERE, "photos.csv")) as f:
            rows = list(csv.DictReader(f))
    path = os.path.join(HERE, "check.jsonl" if check else "raw.jsonl")
    done = {}
    if os.path.exists(path):
        with open(path) as f:
            done = {r["id"]: r for r in map(json.loads, f)}
    spent = sum(r["opus"].get("usd", 0) for r in done.values())

    def judge(row):
        if spent >= BUDGET_USD:
            return None
        with tempfile.TemporaryDirectory() as tmp:
            photo = os.path.join(tmp, "photo.jpg")
            result = {"id": row["id"], "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
            failed = attempt(fetch, row["photo_url"], photo)
            result["tuned"] = failed or attempt(TUNED.predict, [photo], tmp)
            crop = os.path.join(tmp, "z.jpg")
            result["opus"] = attempt(ask_opus, crop) if "p_clear" in result["tuned"] else {"error": "no crop"}
            result["untuned"] = failed or attempt(UNTUNED.predict, [photo], tmp)
            return result

    with open(path, "a") as out, ThreadPoolExecutor(6) as pool:
        for r in pool.map(judge, [r for r in rows if r["id"] not in done]):
            if r:
                spent += r["opus"].get("usd", 0)
                out.write(json.dumps(r) + "\n")
                out.flush()
    print(f"spent on Opus: ${spent:.2f}")


if __name__ == "__main__":
    main()
