"""Detector crop, then the two wording questions unchanged."""
import importlib.util,os
from crop import crop
from lib import ask
def load(n):
    s=importlib.util.spec_from_file_location(n.replace("-","_"),os.path.join(os.path.dirname(os.path.abspath(__file__)),"..",n,"predict.py")); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
W=load("wording"); CUTOFF=0.60
def judge(z):
    r=ask(W.Q,[z]); s=r["answers"]; p=(s["pale_detail"]["noul"]+sum(s["stage"]["probabilities"].get(k,0) for k in ("dog_female","dog_male","dog_engorged")))/2
    return {"p_clear":p,"tokens":r["usage"]["input_tokens"],"calls":1}
def predict(files,tmpdir):
    z=tmpdir+"/auto.jpg"; d=crop(files[0],z)
    return {"p_clear":0.0,"tokens":0,"calls":0,"det":None} if d is None else {**judge(z),"det":round(d,3)}
