"""Usage: score.py <predict.py> [set_dir]. predict.py defines CUTOFF and predict(files, tmpdir) -> {"p_clear":0..1,"tokens":int,"calls":int}.
A photo is CLEARED when p_clear >= CUTOFF (model is sure it is NOT a blacklegged tick). Everything else goes to a person."""
import importlib.util,json,os,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageOps
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); D=sys.argv[2] if len(sys.argv)>2 else H+"/sets/practice"
s=importlib.util.spec_from_file_location("cand",sys.argv[1]); M=importlib.util.module_from_spec(s); s.loader.exec_module(M); L=json.load(open(D+"/labels.json")); T=tempfile.mkdtemp()
def one(a):
    r,flip=a; d=f"{T}/{r['id']}_{flip}"; os.makedirs(d); fs=[]
    for f in r["files"]:
        g=f"{d}/{os.path.basename(f)}"; im=Image.open(f"{D}/{f}").convert("RGB"); (ImageOps.mirror(im) if flip else im).save(g,quality=92); fs.append(g)
    try: return M.predict(fs,d)
    except Exception as e: return {"p_clear":0.0,"tokens":0,"calls":0,"err":str(e)[:200]}
with ThreadPoolExecutor(6) as ex: P=list(ex.map(one,[(r,0) for r in L])); F=list(ex.map(one,[(r,1) for r in L]))
B=[p["p_clear"] for r,p in zip(L,P) if r["label"]=="blacklegged"]; O=[p["p_clear"] for r,p in zip(L,P) if r["label"]!="blacklegged"]; c=M.CUTOFF
miss=sum(x>=c for x in B); clr=sum(x>=c for x in O); auc=sum((o>b)+.5*(o==b) for b in B for o in O)/(len(B)*len(O))
stable=sum((p["p_clear"]>=c)==(f["p_clear"]>=c) for p,f in zip(P,F))/len(L); tok=sum(p["tokens"] for p in P)/len(P); gate=miss/len(B)<=0.02
pts=60*clr/len(O)+20*max(0,(auc-.5)/.5)+10*stable+10*max(0,min(1,(20000-tok)/15000))
print(json.dumps(dict(gate_pass=gate,score=round(pts if gate else 0,1),points_ignoring_gate=round(pts,1),missed=f"{miss}/{len(B)}",cleared=f"{clr}/{len(O)}",auc=round(auc,3),stable=round(stable,3),tokens=round(tok),errors=sum("err" in p for p in P+F),missed_ids=[r["id"] for r,p in zip(L,P) if r["label"]=="blacklegged" and p["p_clear"]>=c])))
json.dump([dict(id=r["id"],label=r["label"],**p) for r,p in zip(L,P)],open(os.path.splitext(sys.argv[1])[0]+f".{os.path.basename(D)}.json","w"))
