# For stickers by number: original frames at our sample times (top) over our frames (bottom).
import sys, json, re, os
sys.path.insert(0, 'gen')
from PIL import Image, ImageDraw, ImageSequence
from stickers import STICKERS
html = open('/home/slept/dev/clawd-band/docs/preview/drafts/stickers.html').read()
W, H = 28, 16
poses = {int(p['name'].split()[0][1:]): p for p in json.loads(re.search(r'const POSES = (\[.*?\])\nconst draws', html, re.S)[1])}
nums = [int(n) for n in sys.argv[2:]]
Z = 5; T = 96
rows = []
for n in nums:
    s = STICKERS[n - 1]; im = Image.open(f'zip-in/{s["gif"]}.gif')
    fr = []; t = 0
    for f in ImageSequence.Iterator(im):
        fr.append((t, f.convert('RGBA'))); t += f.info.get('duration', 0)
    total = t; ours = poses[n]['frames']
    times = s.get('times') or [s.get('start', 0) + k * s.get('step', 400) for k in range(max(1, round((total - s.get('start', 0)) / s.get('step', 400))))]
    rows.append((n, s['gif'], [max((f for f in fr if f[0] <= tt % total), key=lambda f: f[0])[1] for tt in times], ours))
cw = max(T, W * Z) + 4
img = Image.new('RGB', (60 + cw * max(len(r[3]) for r in rows), len(rows) * (T + H * Z + 14)), (27, 27, 31)); d = ImageDraw.Draw(img)
y = 0
for n, g, orig, ours in rows:
    d.text((4, y + 4), f'#{n}\n{g}', fill=(230, 230, 230))
    for j, f in enumerate(orig):
        bg = Image.new('RGBA', f.size, (36, 36, 42, 255)); bg.alpha_composite(f)
        img.paste(bg.convert('RGB').resize((T, T)), (60 + j * cw, y))
        d.text((60 + j * cw + 2, y + 2), str(j), fill=(255, 255, 0))
    for j, f in enumerate(ours):
        x0 = 60 + j * cw; y0 = y + T + 4
        d.rectangle([x0, y0, x0 + W * Z - 1, y0 + H * Z - 1], fill=(36, 36, 42))
        for k, c in enumerate(f['art']):
            if c: d.rectangle([x0 + (k % W) * Z, y0 + (k // W) * Z, x0 + (k % W) * Z + Z - 1, y0 + (k // W) * Z + Z - 1], fill=c)
    y += T + H * Z + 14
img.save(sys.argv[1])
