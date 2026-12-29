"""Detector crop, then the combined method's three questions on the crop and its mirror, same rule."""
import importlib.util,math,os
from PIL import Image,ImageOps
from crop import crop
from lib import ask
s=importlib.util.spec_from_file_location("combined",os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","combined","predict.py")); C=importlib.util.module_from_spec(s); s.loader.exec_module(C); CUTOFF=C.CUTOFF
def judge(z):
    m=z[:-4]+"_m.jpg"; ImageOps.mirror(Image.open(z)).save(m,quality=93); t=0; p=[]
    for f in (z,m): r=ask(C.Q,[f]); g=r["answers"]; t+=r["usage"]["input_tokens"]; p+=[C.lo(g["pale"]["noul"]),-C.lo(g["dark_front"]["noul"])]
    return {"p_clear":1/(1+math.exp(-sum(p)/4)),"tokens":t,"calls":2,"parts":[round(x,3) for x in p]}
def predict(files,tmpdir):
    z=tmpdir+"/auto.jpg"; d=crop(files[0],z)
    return {"p_clear":0.0,"tokens":0,"calls":0,"det":None} if d is None else {**judge(z),"det":round(d,3)}
