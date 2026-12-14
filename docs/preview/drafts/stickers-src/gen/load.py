# Load a sticker GIF as a list of (start_ms, duration_ms, cells) where cells is a
# 24x25 grid of RGB tuples or None, sampled at the centre of each 12px cell.
from PIL import Image, ImageSequence
def load(path):
    im = Image.open(path); out = []; t = 0; prev = None
    for fr in ImageSequence.Iterator(im):
        f = fr.convert('RGBA'); px = f.load(); W, H = f.size; d = fr.info.get('duration', 0)
        # how many edges of the body fall between grid lines: a turned or slid Clawd
        off = 0
        for y in range(0, H, 2):
            for x in range(1, W):
                a, b = px[x - 1, y], px[x, y]
                if (a[:3] == (215, 119, 87)) != (b[:3] == (215, 119, 87)) and (a[3] > 127 or b[3] > 127) and (x - 6) % 12: off += 1
        cells = []
        for j in range(H // 12):
            row = []
            for i in range(25):
                x = 12 * i; y = 12 * j + 6
                if x >= W: row.append(None); continue
                c = px[x, y]
                row.append(c[:3] if c[3] >= 128 else None)
            cells.append(row)
        if prev is not None and cells == prev[2]:
            prev[1] += d
        else:
            prev = [t, d, cells, off]; out.append(prev)
        t += d
    return out, t
