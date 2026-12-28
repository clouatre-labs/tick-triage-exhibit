from PIL import Image
from lib import ask
CUTOFF=0.75
def predict(files,tmpdir):
    im=Image.open(files[0]); W,H=im.size; ts=[]; bx=[]
    for j in range(3):
        for i in range(3):
            b=(i*W//4,j*H//4,i*W//4+W//2,j*H//4+H//2); t=f"{tmpdir}/t{j*3+i+1}.jpg"; c=im.crop(b); c.thumbnail((700,700)); c.save(t,quality=88); ts.append(t); bx.append(b)
    a=ask({"tile":{"type":"choice","instructions":"Images 1 to 9 are overlapping crops of one photo. In which crop is the tick most completely visible and nearest the centre?","criteria":{f"image_{n}":f"image {n}" for n in range(1,10)}}},ts)
    z=tmpdir+"/z.jpg"; im.crop(bx[int(a["answers"]["tile"]["choice"].split("_")[1])-1]).save(z,quality=93)
    b=ask({"pale":{"type":"noul","instructions":"Does the tick in image 1 have a cream, white or silver mottled pattern on its scutum or back?","criteria":{"true":"a pale mottled pattern that belongs to the tick itself","false":"plain dark scutum, or only glare, reflection or engorged grey body"}}},[z])
    return {"p_clear":b["answers"]["pale"]["noul"],"tokens":a["usage"]["input_tokens"]+b["usage"]["input_tokens"],"calls":2}
