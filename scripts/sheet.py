"""usage: sheet.py <chapter> <stem> <SceneClass> <outdir>  -> end-of-beat frames + sheet*.png contact sheets"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw
ch, stem, cls, out = sys.argv[1:5]
R = "/home/krishna/llmvideo"
os.makedirs(out, exist_ok=True)
vid = f"{R}/media/{ch}/videos/{stem}/480p15/{cls}.mp4"
tm = json.load(open(f"{R}/media/timings/{ch}_{stem}.json"))
ims = []
for b in tm:
    t = b["start"] + b["duration"]
    p = f"{out}/{b['id']}.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", vid, "-frames:v", "1", p], check=True)
    im = Image.open(p); ImageDraw.Draw(im).text((5, 5), b["id"], fill="red"); ims.append(im)
w, h = ims[0].size
for k in range(0, len(ims), 12):
    chunk = ims[k:k + 12]; M = Image.new("RGB", (w * 3 + 12, h * 4 + 18), "gray")
    for i, im in enumerate(chunk):
        M.paste(im, ((i % 3) * (w + 6), (i // 3) * (h + 6)))
    M.save(f"{out}/sheet{k // 12}.png")
print("sheets in", out)
