"""Mean log-odds of autocrop and autocrop-narrow on one detector crop."""
import importlib.util,math,os
from crop import crop
H=os.path.dirname(os.path.abspath(__file__)); CUTOFF=0.60
def load(n):
    s=importlib.util.spec_from_file_location(n.replace("-","_"),os.path.join(H,"..",n,"predict.py")); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
A,N=load("autocrop"),load("autocrop-narrow")
def predict(files,tmpdir):
    z=tmpdir+"/auto.jpg"; d=crop(files[0],z)
    if d is None: return {"p_clear":0.0,"tokens":0,"calls":0,"det":None}
    a,n=A.judge(z),N.judge(z); x=(N.C.lo(a["p_clear"])+N.C.lo(n["p_clear"]))/2
    return {"p_clear":1/(1+math.exp(-x)),"tokens":a["tokens"]+n["tokens"],"calls":3,"det":round(d,3)}
