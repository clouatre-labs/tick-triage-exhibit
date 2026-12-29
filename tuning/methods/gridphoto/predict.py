from PIL import Image,ImageDraw
from lib import ask
# Arm 2 (protocol tuning/ablation-2026-12-29/protocol.md): no zoom; the photo is
# pre-encoded to <= 1,024 px longest side, a 3x3 grid is drawn on it, and one
# request carries the tile question over the 9 cells plus the two judging questions.
CUTOFF=0.60
Q={"tile":{"type":"choice","instructions":"The image is one photo divided into a 3x3 grid by drawn lines, numbered 1 to 9 left to right, top to bottom. In which cell is the tick most completely visible and nearest the centre?","criteria":{
"cell_1":"cell 1, top left","cell_2":"cell 2, top centre","cell_3":"cell 3, top right",
"cell_4":"cell 4, middle left","cell_5":"cell 5, centre","cell_6":"cell 6, middle right",
"cell_7":"cell 7, bottom left","cell_8":"cell 8, bottom centre","cell_9":"cell 9, bottom right"}},
"pale_detail":{"type":"noul","instructions":"Look at the scutum, the hard shield just behind the tick's head, in the image. Does it carry pale ornamentation: cream, white or silver marbling, streaks or a pale patch, as on an American dog tick?","criteria":{
"true":"Pale marks are part of the shield. Female: a small whitish or cream marbled shield behind the head, still visible when the body is swollen. Male: pale lines and streaks over the whole back.",
"false":"The shield is one plain dark colour; or the only light areas are shine, flash glare, a pale or orange body behind a dark shield, gut showing through a translucent young tick, or a grey swollen body; or the shield is not visible, for example the tick is seen from below."}},
"stage":{"type":"choice","instructions":"Which description best fits the tick in the image?","criteria":{
"dog_female":"small whitish or cream marbled shield behind the head, brown body",
"dog_male":"pale lines and streaks over the whole dark back",
"dog_engorged":"swollen grey or tan body with a pale marbled shield at the front",
"blacklegged_female":"plain dark shield, orange-red or brown body behind it",
"blacklegged_male":"whole back plain dark brown or black, thin pale rim at most",
"blacklegged_nymph":"tiny, translucent body with a plain dark shield",
"blacklegged_engorged":"swollen grey or brown body with a small plain dark shield at the front",
"underside_or_unclear":"seen from below, or too unclear to say"}}}
def predict(files,tmpdir):
    im=Image.open(files[0]).convert("RGB"); im.thumbnail((1024,1024))
    d=ImageDraw.Draw(im); W,H=im.size
    for i in (1,2):
        d.line([(i*W//3,0),(i*W//3,H)],fill=(255,255,0),width=2)
        d.line([(0,i*H//3),(W,i*H//3)],fill=(255,255,0),width=2)
    g=f"{tmpdir}/grid.jpg"; im.save(g,quality=92)
    b=ask(Q,[g]); s=b["answers"]
    p=(s["pale_detail"]["noul"]+sum(s["stage"]["probabilities"].get(k,0) for k in ("dog_female","dog_male","dog_engorged")))/2
    return {"p_clear":p,"tokens":b["usage"]["input_tokens"],"calls":1}
