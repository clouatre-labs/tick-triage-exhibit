import importlib.util,os
from lib import ask
from PIL import Image
# Arm 4 (protocol tuning/ablation-2026-12-29/protocol.md): identical shape to arm 3
# (zoom4), sent to clef-flash via the existing ask(..., model=...) parameter.
CUTOFF=0.60
_spec=importlib.util.spec_from_file_location("z4",os.path.join(os.path.dirname(os.path.abspath(__file__)),"../zoom4/predict.py")); _z4=importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_z4)
Q=_z4.Q
def predict(files,tmpdir):
    im=Image.open(files[0]); a,z=_z4.zoom_step(im,tmpdir,model="clef-flash")
    b=ask(Q,[z],model="clef-flash"); s=b["answers"]
    p=(s["pale_detail"]["noul"]+sum(s["stage"]["probabilities"].get(k,0) for k in ("dog_female","dog_male","dog_engorged")))/2
    return {"p_clear":p,"tokens":a["usage"]["input_tokens"]+b["usage"]["input_tokens"],"calls":2}
