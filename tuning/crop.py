"""Frame the tick with a zero-shot detector. Needs torch, torchvision and transformers."""
import threading
from PIL import Image
MODEL,REV="IDEA-Research/grounding-dino-tiny","a2bb814dd30d776dcf7e30523b00659f4f141c71"; _L=threading.Lock(); _M=[]
def box(im):
    import torch
    from transformers import AutoModelForZeroShotObjectDetection,AutoProcessor
    with _L:
        if not _M:
            d="mps" if torch.backends.mps.is_available() else "cpu"; _M.extend([AutoProcessor.from_pretrained(MODEL,revision=REV),AutoModelForZeroShotObjectDetection.from_pretrained(MODEL,revision=REV).to(d).eval(),d])
        P,D,d=_M; x=P(images=im,text="a tick.",return_tensors="pt").to(d)
        with torch.no_grad(): o=D(**x)
        r=P.post_process_grounded_object_detection(o,x.input_ids,threshold=.15,text_threshold=.1,target_sizes=[im.size[::-1]])[0]
        if not len(r["scores"]): return None
        i=int(r["scores"].argmax()); return float(r["scores"][i]),[float(v) for v in r["boxes"][i]]
def crop(path,out):
    """Save a square crop 1.3 times the tick's long side, 1,024 px on its long side. Returns the detector score, or None."""
    im=Image.open(path).convert("RGB"); b=box(im)
    if b is None: return None
    s,(x0,y0,x1,y1)=b; h=max(x1-x0,y1-y0)*.65; cx,cy=(x0+x1)/2,(y0+y1)/2; W,H=im.size
    c=im.crop((int(max(0,cx-h)),int(max(0,cy-h)),int(min(W,cx+h)),int(min(H,cy+h)))); k=1024/max(c.size)
    c.resize((max(1,round(c.width*k)),max(1,round(c.height*k))),Image.LANCZOS).save(out,quality=93); return s
