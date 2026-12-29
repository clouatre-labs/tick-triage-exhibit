"""Detector crop, then the reference method's questions and photo sheet, same rule."""
import importlib.util,os
from PIL import Image,ImageOps
from crop import crop
from lib import ask
s=importlib.util.spec_from_file_location("reference",os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","reference","predict.py")); R=importlib.util.module_from_spec(s); s.loader.exec_module(R); CUTOFF=R.CUTOFF
def predict(files,tmpdir):
    z=tmpdir+"/auto.jpg"; d=crop(files[0],z)
    if d is None: return {"p_clear":0.0,"tokens":0,"calls":0,"det":None}
    m=tmpdir+"/auto_m.jpg"; ImageOps.mirror(Image.open(z)).save(m,quality=93); r,r2=ask(R.Q,[R.SHEET,z]),ask(R.Q2,[R.SHEET,z,m])
    return {"p_clear":(R.dog(r)+R.dog(r2))/2,"tokens":r["usage"]["input_tokens"]+r2["usage"]["input_tokens"],"calls":2,"det":round(d,3)}
