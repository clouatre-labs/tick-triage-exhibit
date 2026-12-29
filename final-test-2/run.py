"""Judge each phase B photo with the five registered routes. One pass; resumes.

Usage: uv run --with pillow python final-test-2/run.py [--limit N]
Needs hwo and OPENROUTER_API_KEY. Finished photos are kept, so a stopped run resumes.
"""
import base64, csv, datetime, importlib.util, io, json, os, sys, tempfile, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TUNING = os.path.join(HERE, "..", "tuning")
os.environ.setdefault("TICK_CACHE", os.path.join(HERE, "cache"))
sys.path.insert(0, TUNING)

import lib  # tuning/lib.py; ask() is patched below BEFORE the method modules bind it

BUDGET_USD = 10.0
CUTOFF = 0.60
OPUS = "anthropic/claude-opus-5.6"

STEPS = []  # one row per clef call: id, step, tokens
_CURRENT = {"id": None}
_ask_real = lib.ask


def _ask_logged(questions, images, evidence="Photos submitted by a member of the public.", model="clef-2"):
    out = _ask_real(questions, images, evidence, model)
    if "usage" in out:
        STEPS.append({"id": _CURRENT["id"], "step": "+".join(questions),
                      "tokens": out["usage"]["input_tokens"]})
    return out


lib.ask = _ask_logged


def method(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(TUNING, "methods", name, "predict.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


TUNED, FULLPHOTO = method("wording"), method("fullphoto")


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
        from PIL import Image, ImageOps
        image = ImageOps.exif_transpose(Image.open(io.BytesIO(response.read()))).convert("RGB")
    image.thumbnail((2048, 2048))
    image.save(path, quality=92)
    return {}


def run_photo(row):
    """Five routes on one photo. Returns (result, opus_usd_spent)."""
    photo_dir = os.path.join(HERE, "photos")
    os.makedirs(photo_dir, exist_ok=True)
    photo = os.path.join(photo_dir, row["id"] + ".jpg")
    result = {"id": row["id"], "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    _CURRENT["id"] = row["id"]
    start = len(STEPS)
    failed = {} if os.path.exists(photo) else fetch(row["photo_url"], photo)
    if failed:
        result["error"] = failed["error"]
        return result, 0.0  # sent to a person, never replaced

    with tempfile.TemporaryDirectory() as tmp:
        # frozen route: 9-tile zoom then judge; predict leaves the winning crop at tmp/z.jpg
        frozen = attempt(TUNED.predict, [photo], tmp)
        result["frozen"] = frozen
        if "p_clear" in frozen:
            frozen["decision"] = frozen["p_clear"] >= CUTOFF

        # fullphoto route: one call, guard-encoded full photo
        fullphoto = attempt(FULLPHOTO.predict, [photo], tmp)
        result["fullphoto"] = fullphoto
        if "p_clear" in fullphoto:
            fullphoto["decision"] = fullphoto["p_clear"] >= CUTOFF

        # twostage route: fullphoto; escalation runs the frozen zoom+judge and REPLACES the answer
        if "p_clear" in fullphoto and fullphoto["decision"]:
            twostage = {"p_clear": fullphoto["p_clear"], "decision": True, "escalated": False, "tokens": 0, "calls": 0}
        elif "p_clear" in frozen:
            twostage = {"p_clear": frozen["p_clear"], "decision": frozen["p_clear"] >= CUTOFF,
                        "escalated": True, "tokens": 0, "calls": 0}  # judge call shared with frozen
        else:
            twostage = {"error": "no answer in either stage"}
        result["twostage"] = twostage

        # cascade arms: only still-unclear photos, always the frozen zoom crop
        crop = os.path.join(tmp, "z.jpg")
        result["frozen_opus"] = attempt(ask_opus, crop) if "p_clear" in frozen and not frozen["decision"] else {}
        result["twostage_opus"] = attempt(ask_opus, crop) if "decision" in twostage and not twostage["decision"] else {}
        for arm in ("frozen_opus", "twostage_opus"):
            if result[arm].get("answer"):
                result[arm]["decision"] = result[arm]["answer"] == "dog_tick"
        usd = sum(result[arm].get("usd", 0.0) for arm in ("frozen_opus", "twostage_opus"))
    result["steps"] = STEPS[start:]
    return result, usd


def main():
    limit = int(sys.argv[2]) if sys.argv[1:2] == ["--limit"] else None
    with open(os.path.join(HERE, "photos.csv")) as f:
        rows = list(csv.DictReader(f))
    if limit:
        rows = rows[:limit]
    path = os.path.join(HERE, "raw.jsonl")
    done = set()
    if os.path.exists(path):
        with open(path) as f:
            done = {json.loads(line)["id"] for line in f}
    spent = 0.0
    steps_path = os.path.join(HERE, "steps.csv")
    new_steps = not os.path.exists(steps_path)
    with open(path, "a") as out, open(steps_path, "a", newline="") as sfile:
        w = csv.DictWriter(sfile, ["id", "step", "tokens"], lineterminator="\n")
        if new_steps:
            w.writeheader()
        for row in rows:
            if row["id"] in done:
                continue
            if spent >= BUDGET_USD:
                print("Opus budget exhausted; cascade arms incomplete")
                break
            result, usd = run_photo(row)
            spent += usd
            labels = ("frozen_tile", "frozen_judge", "fullphoto")  # calls per photo, in order
            for i, s in enumerate(result.get("steps", [])):
                w.writerow({"id": s["id"], "step": labels[i] if i < 3 else f"extra_{i}", "tokens": s["tokens"]})
            sfile.flush()
            out.write(json.dumps(result) + "\n")
            out.flush()
    print(f"spent on Opus: ${spent:.2f}")


if __name__ == "__main__":
    main()
