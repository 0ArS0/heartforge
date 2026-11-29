"""Animated loading banner: video -> looping JPEG frames inside the mod.
The video does not loop by itself, so its last second is crossfaded into its first second (seamless loop).
Writes assets/comamigos_balance/textures/gui/loading_anim/NNN.jpg and index.json {frames, fps, width, height}.
usage: python make_banner_anim.py <frames_dir (12 fps jpg from ffmpeg)>"""
import glob, json, os, sys
from PIL import Image

src = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'src/main/resources/assets/comamigos_balance/textures/gui/loading_anim')
FPS, FADE, QUALITY = 12, 12, 70
frames = [Image.open(f).convert('RGB') for f in sorted(glob.glob(os.path.join(src, '*.jpg')))]
n = len(frames)
seq = frames[FADE:n - FADE]
for i in range(FADE):                        # end of the video dissolving into its beginning
    t = (i + 1) / (FADE + 1)
    seq.append(Image.blend(frames[n - FADE + i], frames[i], t))
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))
for i, im in enumerate(seq):
    im.save(os.path.join(OUT, f'{i:03d}.jpg'), quality=QUALITY, optimize=True, progressive=False)
w, h = seq[0].size
json.dump({"frames": len(seq), "fps": FPS, "width": w, "height": h}, open(os.path.join(OUT, 'index.json'), 'w'))
size = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
print(f'{len(seq)} frames {w}x{h} @ {FPS} fps = {len(seq) / FPS:.1f}s loop, {size / 1e6:.1f} MB')
