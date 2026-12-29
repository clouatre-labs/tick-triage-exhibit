from PIL import Image
from lib import ask
# Arm 1 (protocol tuning/ablation-2026-12-29/protocol.md): no zoom; the full photo is
# the only image. Guard-encode to <= 8,000 px longest side ONLY when the original
# exceeds 8 MiB file size or 24 MP; every guarded photo id is logged below.
CUTOFF=0.60
GUARDED=[]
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
def guard(src,tmpdir,pid):
    import os
    im=Image.open(src); w,h=im.size
    if os.path.getsize(src)<=8*1024*1024 and w*h<=24_000_000: return src
    GUARDED.append(pid); im.thumbnail((8000,8000)); t=f"{tmpdir}/g.jpg"; im.save(t,quality=92); return t
def predict(files,tmpdir):
    g=guard(files[0],tmpdir,files[0])
    b=ask(Q,[g]); s=b["answers"]
    p=(s["pale_detail"]["noul"]+sum(s["stage"]["probabilities"].get(k,0) for k in ("dog_female","dog_male","dog_engorged")))/2
    return {"p_clear":p,"tokens":b["usage"]["input_tokens"],"calls":1}
