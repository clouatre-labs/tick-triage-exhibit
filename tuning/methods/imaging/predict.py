"""Look at every photo of the case (up to 4). Per photo: find the tick with nine small overlapping crops, cut a half-size window
centred on it, and ask the baseline question on that window and on its mirror image. A photo counts only as far as both
orientations agree (min); the case takes its clearest photo (max), because the pale pattern may show in one view only."""
from PIL import Image,ImageOps
from lib import ask
CUTOFF=0.84
MAX_PHOTOS=4
TILE="Images 1 to 9 are overlapping crops of one photo. In which crop is the tick most completely visible and nearest the centre?"
PALE={"pale":{"type":"noul","instructions":"Does the tick in image 1 have a cream, white or silver mottled pattern on its scutum or back?","criteria":{"true":"a pale mottled pattern that belongs to the tick itself","false":"plain dark scutum, or only glare, reflection or engorged grey body"}}}
def fit(c,s,up):
    k=s/max(c.size)
    return c.resize((max(28,round(c.width*k)),max(28,round(c.height*k))),Image.LANCZOS) if k<1 or up else c
def window(im,cx,cy):
    """Half-size window centred on (cx,cy), shifted to stay inside the photo so the tick is not cut."""
    W,H=im.size; x=min(max(0,cx-W/4),W/2); y=min(max(0,cy-H/4),H/2)
    return tuple(int(round(v)) for v in (x,y,x+W/2,y+H/2))
def locate(im,tmp):
    W,H=im.size; ps=[]; cs=[]
    for j in range(3):
        for i in range(3):
            cx,cy=(i+1)*W/4,(j+1)*H/4; p=f"{tmp}_t{j*3+i+1}.jpg"; fit(im.crop(window(im,cx,cy)),320,False).save(p,quality=90); ps.append(p); cs.append((cx,cy))
    a=ask({"tile":{"type":"choice","instructions":TILE,"criteria":{f"image_{n}":f"image {n}" for n in range(1,10)}}},ps)
    w=[a["answers"]["tile"]["probabilities"][f"image_{n}"] for n in range(1,10)]; w=[v if v>=.05*max(w) else 0 for v in w]; s=sum(w)
    return sum(v*c[0] for v,c in zip(w,cs))/s,sum(v*c[1] for v,c in zip(w,cs))/s,a["usage"]["input_tokens"]
def predict(files,tmpdir):
    best=0.0; tok=calls=0
    for n,f in enumerate(files[:MAX_PHOTOS]):
        im=Image.open(f).convert("RGB"); cx,cy,t=locate(im,f"{tmpdir}/p{n}"); tok+=t; calls+=1
        c=fit(im.crop(window(im,cx,cy)),768,True); v=[]
        for k,g in enumerate((c,ImageOps.mirror(c))):
            p=f"{tmpdir}/p{n}_z{k}.jpg"; g.save(p,quality=93); a=ask(PALE,[p]); v.append(a["answers"]["pale"]["noul"]); tok+=a["usage"]["input_tokens"]; calls+=1
        best=max(best,min(v))
    return {"p_clear":best,"tokens":tok,"calls":calls}
