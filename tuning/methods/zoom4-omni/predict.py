import base64,hashlib,json,mimetypes,os,subprocess,time
from PIL import Image
import importlib.util
# Arm 5 (protocol tuning/ablation-2026-12-29/protocol.md): arm 3 (zoom4) shape sent
# to clef-omni via the Workers AI REST endpoint directly, because hwo excludes omni
# per its SPEC in this phase. 4-image cap respected. Same retry discipline as
# tuning/lib.py (3 attempts) and the same content-hash cache.
CUTOFF=0.60
HERE=os.path.dirname(os.path.abspath(__file__)); CACHE=os.environ.get("TICK_CACHE",HERE+"/../../cache"); os.makedirs(CACHE,exist_ok=True)
URL=lambda: f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CLOUDFLARE_ACCOUNT_ID']}/ai/run/@cf/cloudflare/clef-omni"
def rest_ask(questions,images,evidence="Photos submitted by a member of the public."):
    # REST body per Workers AI /ai/run convention: {state, questions, images[]} with
    # base64 image objects; response is the standard {success, result} envelope.
    imgs=[{"content_type":mimetypes.guess_type(f)[0] or "image/jpeg","base64":base64.b64encode(open(f,"rb").read()).decode()} for f in images]
    body=json.dumps({"state":{"evidence":evidence},"questions":questions,"images":imgs})
    h=hashlib.sha256(("clef-omni"+body).encode()); c=f"{CACHE}/{h.hexdigest()}.json"
    if os.path.exists(c): return json.load(open(c))
    err=None
    for _ in range(3):
        p=subprocess.run(["curl","-s","-X","POST",URL(),"-H",f"Authorization: Bearer {os.environ['CLOUDFLARE_API_TOKEN']}","-H","Content-Type: application/json","-d",body],capture_output=True,text=True)
        try:
            o=json.loads(p.stdout)
            if o.get("success"): json.dump(o,open(c,"w")); return o
            err=(p.stdout or p.stderr)[:300]
        except Exception: err=(p.stdout+p.stderr)[:300]
        time.sleep(2)
    raise RuntimeError(f"clef-omni REST failed: {err}")
_spec=importlib.util.spec_from_file_location("z4",os.path.join(HERE,"../zoom4/predict.py")); _z4=importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_z4)
Q=_z4.Q
def pclear(s):
    return (s["pale_detail"]["noul"]+sum(s["stage"]["probabilities"].get(k,0) for k in ("dog_female","dog_male","dog_engorged")))/2
def predict(files,tmpdir):
    im=Image.open(files[0]); W,H=im.size; ts=[]; bx=[]
    for j in range(2):
        for i in range(2):
            b=(i*W//2,j*H//2,i*W//2+W//2,j*H//2+H//2); t=f"{tmpdir}/t{j*2+i+1}.jpg"; c=im.crop(b); c.thumbnail((700,700)); c.save(t,quality=88); ts.append(t); bx.append(b)
    tq={"tile":{"type":"choice","instructions":"Images 1 to 4 are crops of one photo. In which crop is the tick most completely visible and nearest the centre?","criteria":{f"image_{k}":f"image {k}" for k in range(1,5)}}}
    a=rest_ask(tq,ts)
    z=tmpdir+"/z.jpg"; im.crop(bx[int(a["result"]["answers"]["tile"]["choice"].split("_")[1])-1]).save(z,quality=93)
    b=rest_ask(Q,[z]); s=b["result"]["answers"]
    return {"p_clear":pclear(s),"tokens":a["result"]["usage"]["input_tokens"]+b["result"]["usage"]["input_tokens"],"calls":2}
