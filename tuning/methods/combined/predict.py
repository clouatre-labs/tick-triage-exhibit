"""Baseline zoom, then three narrow questions on the crop and on its mirror image.
Rule (fixed, no fitted weights): mean log-odds of "pale pattern" and "NOT a dark front with a lighter rear", averaged over both views."""
import math
from PIL import Image,ImageOps
from lib import ask
CUTOFF=0.574  # log-odds 0.3; the highest blacklegged tick in the dev simulation was at about 0.0
Q={"pale":{"type":"noul","instructions":"Does the tick in image 1 have a cream, white or silver mottled pattern on its scutum or back?","criteria":{"true":"a pale mottled pattern that belongs to the tick itself","false":"plain dark scutum, or only glare, reflection or engorged grey body"}},
"plain":{"type":"noul","instructions":"Is the shield just behind the head of the tick in image 1 one plain dark colour, with no pale markings?","criteria":{"true":"uniform dark brown or black shield","false":"shield has pale streaks, spots or marbling, or cannot be seen"}},
"dark_front":{"type":"noul","instructions":"In image 1, is the front part of the tick's back darker than the rear part?","criteria":{"true":"dark front shield with a lighter orange, red, tan or grey rear","false":"front is paler than the rear, or the whole back is alike"}}}
def lo(p): p=min(max(p,.005),.995); return math.log(p/(1-p))
def predict(files,tmpdir):
    im=Image.open(files[0]); W,H=im.size; ts=[]; bx=[]
    for j in range(3):
        for i in range(3):
            b=(i*W//4,j*H//4,i*W//4+W//2,j*H//4+H//2); t=f"{tmpdir}/t{j*3+i+1}.jpg"; c=im.crop(b); c.thumbnail((700,700)); c.save(t,quality=88); ts.append(t); bx.append(b)
    a=ask({"tile":{"type":"choice","instructions":"Images 1 to 9 are overlapping crops of one photo. In which crop is the tick most completely visible and nearest the centre?","criteria":{f"image_{n}":f"image {n}" for n in range(1,10)}}},ts)
    c=im.crop(bx[int(a["answers"]["tile"]["choice"].split("_")[1])-1]); tok=a["usage"]["input_tokens"]; s=[]
    for n,v in enumerate((c,ImageOps.mirror(c))):
        z=f"{tmpdir}/z{n}.jpg"; v.save(z,quality=93); r=ask(Q,[z]); g=r["answers"]; tok+=r["usage"]["input_tokens"]; s+=[lo(g["pale"]["noul"]),-lo(g["dark_front"]["noul"])]
    return {"p_clear":1/(1+math.exp(-sum(s)/4)),"tokens":tok,"calls":3,"parts":[round(x,3) for x in s]}
