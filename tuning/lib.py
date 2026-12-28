"""Shared helpers. ask() is cached, so repeating an identical request is free and deterministic."""
import hashlib,json,os,subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); CACHE=os.environ.get("TICK_CACHE",HERE+"/cache"); os.makedirs(CACHE,exist_ok=True)
def ask(questions,images,evidence="Photos submitted by a member of the public.",model="clef-2"):
    body=json.dumps({"state":{"evidence":evidence},"questions":questions})
    h=hashlib.sha256((model+body).encode())
    for f in images: h.update(open(f,"rb").read())
    c=f"{CACHE}/{h.hexdigest()}.json"
    if os.path.exists(c): return json.load(open(c))
    a=["hwo","judge","-","--model",model]
    for f in images: a+=["--image",f]
    for _ in range(3):
        p=subprocess.run(a,input=body,capture_output=True,text=True,env=dict(os.environ,HWO_LOG_DIR=CACHE+"/log"))
        try: o=json.loads(p.stdout); o["answers"]; json.dump(o,open(c,"w")); return o
        except Exception: err=(p.stdout+p.stderr)[:300]
    raise RuntimeError(err)
