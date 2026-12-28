"""Baseline zoom step, then clef-2 compares the zoomed crop with one sheet of labelled reference photos."""
import os
from PIL import Image,ImageOps
from lib import ask
SHEET=os.path.join(os.path.dirname(os.path.abspath(__file__)),"reference_sheet.jpg")
CUTOFF=0.84
G={"dog":"same species as the top row of image 1","blacklegged":"same species as the bottom row of image 1"}
def questions(tick,note=""):
    ex="Labelled examples: the top row of image 1 shows American dog ticks; the bottom row of image 1 shows blacklegged ticks. "+note
    ask_=ex+f"Which group does the tick in {tick} belong to?"
    return {"m1":{"type":"choice","instructions":ask_,"criteria":G},
            "m2":{"type":"choice","instructions":ask_,"criteria":dict(reversed(G.items()))},
            "n":{"type":"noul","instructions":ex+f"Is the tick in {tick} the same species as the American dog ticks in the top row of image 1?"}}
Q=questions("image 2"); Q2=questions("images 2 and 3","Images 2 and 3 show one other tick, image 3 being the mirror image of image 2. ")
def dog(r): A=r["answers"]; return (A["m1"]["probabilities"]["dog"]+A["m2"]["probabilities"]["dog"]+A["n"]["noul"])/3
def predict(files,tmpdir):
    im=Image.open(files[0]); W,H=im.size; ts=[]; bx=[]
    for j in range(3):
        for i in range(3):
            b=(i*W//4,j*H//4,i*W//4+W//2,j*H//4+H//2); t=f"{tmpdir}/t{j*3+i+1}.jpg"; c=im.crop(b); c.thumbnail((700,700)); c.save(t,quality=88); ts.append(t); bx.append(b)
    a=ask({"tile":{"type":"choice","instructions":"Images 1 to 9 are overlapping crops of one photo. In which crop is the tick most completely visible and nearest the centre?","criteria":{f"image_{n}":f"image {n}" for n in range(1,10)}}},ts)
    z=tmpdir+"/z.jpg"; im.crop(bx[int(a["answers"]["tile"]["choice"].split("_")[1])-1]).save(z,quality=93)
    m=tmpdir+"/m.jpg"; ImageOps.mirror(Image.open(z)).save(m,quality=93)
    r=ask(Q,[SHEET,z]); r2=ask(Q2,[SHEET,z,m])
    return {"p_clear":(dog(r)+dog(r2))/2,"tokens":sum(x["usage"]["input_tokens"] for x in (a,r,r2)),"calls":3}
