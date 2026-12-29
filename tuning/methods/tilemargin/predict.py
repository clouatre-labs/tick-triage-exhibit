from PIL import Image
from lib import ask
# Arm 8 (protocol tuning/ablation-2026-12-29/protocol.md): decisions additionally
# gated on the zoom tile margin (top option minus runner-up probability). The zoom
# request is byte-identical to the arm-0 wording method so the cache is hit. The
# scored run here applies no margin gate (m=0); the registered post-hoc sweep over
# m in {0.05..0.50} is computed from this run's recorded margins in report.json.
CUTOFF=0.60
Q={"pale_detail":{"type":"noul","instructions":"Look at the scutum, the hard shield just behind the tick's head, in image 1. Does it carry pale ornamentation: cream, white or silver marbling, streaks or a pale patch, as on an American dog tick?","criteria":{
"true":"Pale marks are part of the shield. Female: a small whitish or cream marbled shield behind the head, still visible when the body is swollen. Male: pale lines and streaks over the whole back.",
"false":"The shield is one plain dark colour; or the only light areas are shine, flash glare, a pale or orange body behind a dark shield, gut showing through a translucent young tick, or a grey swollen body; or the shield is not visible, for example the tick is seen from below."}},
"stage":{"type":"choice","instructions":"Which description best fits the tick in image 1?","criteria":{
"dog_female":"small whitish or cream marbled shield behind the head, brown body",
"dog_male":"pale lines and streaks over the whole dark back",
"dog_engorged":"swollen grey or tan body with a pale marbled shield at the front",
"blacklegged_female":"plain dark shield, orange-red or brown body behind it",
"blacklegged_male":"whole back plain dark brown or black, thin pale rim at most",
"blacklegged_nymph":"tiny, translucent body with a plain dark shield",
"blacklegged_engorged":"swollen grey or brown body with a small plain dark shield at the front",
"underside_or_unclear":"seen from below, or too unclear to say"}}}
def zoom(files,tmpdir):
    # Byte-identical to tuning/methods/wording/predict.py zoom step (cache hit).
    im=Image.open(files[0]); W,H=im.size; ts=[]; bx=[]
    for j in range(3):
        for i in range(3):
            b=(i*W//4,j*H//4,i*W//4+W//2,j*H//4+H//2); t=f"{tmpdir}/t{j*3+i+1}.jpg"; c=im.crop(b); c.thumbnail((700,700)); c.save(t,quality=88); ts.append(t); bx.append(b)
    a=ask({"tile":{"type":"choice","instructions":"Images 1 to 9 are overlapping crops of one photo. In which crop is the tick most completely visible and nearest the centre?","criteria":{f"image_{n}":f"image {n}" for n in range(1,10)}}},ts)
    z=tmpdir+"/z.jpg"; im.crop(bx[int(a["answers"]["tile"]["choice"].split("_")[1])-1]).save(z,quality=93)
    pr=a["answers"]["tile"]["probabilities"]; vs=sorted(pr.values(),reverse=True)
    return a,z,vs[0]-vs[1]
def predict(files,tmpdir):
    a,z,margin=zoom(files,tmpdir)
    b=ask(Q,[z]); s=b["answers"]
    p=(s["pale_detail"]["noul"]+sum(s["stage"]["probabilities"].get(k,0) for k in ("dog_female","dog_male","dog_engorged")))/2
    return {"p_clear":p,"tokens":a["usage"]["input_tokens"]+b["usage"]["input_tokens"],"calls":2,"margin":margin}
