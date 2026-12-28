"""Download the tuning photos listed in photos.csv into sets/<practice|hidden>/. Usage: uv run --with pillow python tuning/fetch.py"""
import csv,io,json,os,time,urllib.request
from PIL import Image,ImageOps
H=os.path.dirname(os.path.abspath(__file__)); L={"practice":[],"hidden":[]}
for r in csv.DictReader(open(H+"/photos.csv")):
    d=f"{H}/sets/{r['set']}"; os.makedirs(d+"/img",exist_ok=True); fs=[]
    for j,u in enumerate(r["photo_urls"].split()):
        f=f"img/{r['id']}_{j}.jpg"; fs.append(f)
        if os.path.exists(f"{d}/{f}"): continue
        b=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"image-dataset-research/0.1"}),timeout=90).read(); time.sleep(.3)
        im=ImageOps.exif_transpose(Image.open(io.BytesIO(b))).convert("RGB"); im.thumbnail((2048,2048)); im.save(f"{d}/{f}",quality=92)
    L[r["set"]].append({"id":r["id"],"label":"blacklegged" if r["species"]=="Ixodes scapularis" else "other","files":fs})
for k,v in L.items(): json.dump(v,open(f"{H}/sets/{k}/labels.json","w"))
