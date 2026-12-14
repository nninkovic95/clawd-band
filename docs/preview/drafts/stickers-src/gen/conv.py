# Converts the sticker GIFs into clawd-band frames: 28x14, our palette, 400 ms.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
from stickers import STICKERS, ZIP, RESERVE
O = (215, 119, 87)
P = {'#': (217, 119, 87), 'w': (235, 232, 225), 'y': (240, 190, 60), 'k': (70, 60, 55), 'm': (150, 155, 165),
     'l': (150, 120, 100), 'g': (170, 200, 220), 'r': (220, 80, 70), 'd': (34, 36, 46), 'c': (120, 210, 140), 'u': (95, 160, 230)}
BASE = {(26, 26, 26): '.', (58, 58, 66): '.', (232, 132, 95): '#', (215, 119, 87): '#'}
def near(c, cmap):
    if c is None: return '.'
    if c in cmap: return cmap[c]
    if c in BASE: return BASE[c]
    return min(P, key=lambda k: sum((a - b) ** 2 for a, b in zip(P[k], c)))

def anchor(cells, prev):
    rows = [j for j, r in enumerate(cells) if sum(1 for v in r if v == O) >= 9]
    best = None
    for j in rows:
        run = 0
        for i in range(26):
            if i < 25 and cells[j][i] == O: run += 1
            else:
                if run >= 9 and run <= 12: best = best or (i - run, j)
                run = 0
        if best: break
    return best or prev

def convert(cells, ax, ay, cmap, ox, oy, top=None):
    g = [['.'] * 28 for _ in range(14)]
    def src_x(xp):
        c = xp - 8 - (ax - 7) - ox
        if c <= 5: return c + ax
        return c - 1 + ax
    def src_y(yp):
        if top is not None and yp < 4: return top[yp]
        r = yp - 4 - (ay - 13) - oy
        if r <= 4: return r + ay
        return r - 1 + ay
    for yp in range(14):
        y = src_y(yp)
        if not 0 <= y < len(cells): continue
        for xp in range(28):
            x = src_x(xp)
            if not 0 <= x < 25: continue
            v = cells[y][x]
            # their arms span body rows 3-4, ours 4-5: drop the arm from row 3
            if y - ay == 3 and v == O and not (ax <= x <= ax + 10): v = None
            g[yp][xp] = near(v, cmap)
    return g

def clean_anchor(cells):
    # (left, top) of an upright Clawd: a box of 11 by 7 with straight sides, or None
    H = len(cells)
    def o(i, j): return 0 <= j < H and 0 <= i < 25 and cells[j][i] == O
    for j in range(H - 7):
        for i in range(15):
            if not all(o(i + k, j) for k in range(11)): continue
            if not all(o(i + k, j + 6) for k in range(11)): continue
            if not all(o(i, j + r) and o(i + 10, j + r) for r in range(7)): continue
            if any(o(i - 1, j + r) or o(i + 11, j + r) for r in (0, 1, 5, 6)): continue
            if any(o(i + k, j - 1) for k in range(11)): continue
            return (i, j)
    return None

def lean_of(cells):
    pts = [(i, j) for j, r in enumerate(cells) for i, v in enumerate(r) if v == O and j >= 9]
    if not pts: return 0
    ys = sorted(set(j for _, j in pts)); mid = (ys[0] + ys[-1]) / 2
    up = [i for i, j in pts if j < mid]; lo = [i for i, j in pts if j >= mid]
    if not up or not lo: return 0
    d = sum(up) / len(up) - sum(lo) / len(lo)
    return 1 if d > 0.4 else -1 if d < -0.4 else 0

BODY_ROWS = range(4, 14)
EYE = (26, 26, 26)
def eyes_of(cells):
    pts = [(i, j) for j, r in enumerate(cells) for i, v in enumerate(r) if v == O and j >= 9]
    eyes = [(i, j) for j, r in enumerate(cells) for i, v in enumerate(r) if v == EYE and j >= 9]
    if not pts or not eyes: return None
    # the body without arms and legs: rows and columns with many orange cells
    cx = sum(i for i, _ in pts) / len(pts); cy = sum(j for _, j in pts) / len(pts)
    return [(round(13.5 + (i - cx) * 12 / 11 - 0.5 * (i < cx) + 0.5 * (i > cx)), round(7.6 + (j - cy) * 8 / 7)) for i, j in eyes]

def rebuild(g, last, lean, shift, eyes=None):
    # Clawd as the last clean frame drew him, his head and shoulders leaning
    out = [row[:] for row in g]
    for y in BODY_ROWS:
        for x in range(28):
            if out[y][x] == '#': out[y][x] = '.'
    for y in BODY_ROWS:
        d = shift + (lean if y < 12 else 0)
        for x in range(28):
            if last[y][x] == '#' or (last[y][x] == '.' and 8 <= x <= 19 and y <= 11 and last[y][max(0,x-1)] == '#'):
                pass
        src = last[y]
        for x in range(28):
            sx = x - d
            if 0 <= sx < 28 and src[sx] in '#E': out[y][x] = '#'
        for x in range(28):
            sx = x - d
            if eyes is None and 0 <= sx < 28 and src[sx] == 'E': out[y][x] = '.'
    if eyes:
        for x, y in eyes:
            x += lean
            if 4 <= y <= 11 and 0 <= x < 28 and out[y][x] == '#': out[y][x] = '.'
    return out

def mark_eyes(g, ax=8):
    # holes inside the body: the eyes, kept apart from what is behind him
    m = [row[:] for row in g]
    for y in range(4, 12):
        for x in range(9, 19):
            if m[y][x] == '.' and m[y][x-1] in '#E' and any(m[y][k] == '#' for k in range(x+1, min(28, x+4))):
                m[y][x] = 'E'
    return m

def frames_of(s):
    fr, T = load(os.path.join(ZIP, s['gif'] + '.gif'))
    step = s.get('step', 400)
    times = s.get('times') or [s.get('start', 0) + k * step for k in range(max(1, round((T - s.get('start', 0)) / step)))]
    out = []
    a = (7, 13)
    anchors = []
    for f in fr:
        a = anchor(f[2], a) if s.get('track', True) else (s.get('ax', 7), s.get('ay', 13))
        anchors.append(a)
    top = s.get('top')
    if top is None:
        text = set(s.get('text', []))
        best = None
        for j0 in range(0, 10):
            rows = [j0 + k for k in range(4)]
            if any(r in text for r in rows): continue
            n = sum(1 for f in fr for r in rows for v in f[2][r] if v is not None)
            if best is None or n > best[0] or (n == best[0] and j0 > best[1]): best = (n, j0)
        top = [best[1] + k for k in range(4)] if best and best[0] else None
    last = None
    for t in times:
        i = max(k for k, f in enumerate(fr) if f[0] <= t % T)
        ax, ay = anchors[i]
        cells = [[None if (j in s.get('text', [])) else v for v in row] for j, row in enumerate(fr[i][2])]
        g = convert(cells, ax, ay, s.get('colors', {}), s.get('ox', 0), s.get('oy', 0), top)
        if s.get('clean'):
            good = lambda k: fr[k][3] <= s.get('tolerance', 8) and clean_anchor(fr[k][2]) is not None
            messy = fr[i][3] > s.get('tolerance', 8) or len(out) in s.get('messy', [])
            if messy and len(out) not in s.get('keep', []):
                near_k = min((k for k in range(len(fr)) if good(k)), key=lambda k: min(abs(k - i), len(fr) - abs(k - i)), default=None)
                if near_k is not None:
                    bx, by = anchors[near_k]
                    src = mark_eyes(convert(fr[near_k][2], bx, by, s.get('colors', {}), s.get('ox', 0), s.get('oy', 0), top))
                    g = rebuild(g, src, lean_of(fr[i][2]), 0)
        for fn in s.get('post', []): g = fn(g, len(out)) or g
        out.append(g)
    if s.get('frames'): out = [out[i] for i in s['frames']]
    return out

def main(outdir):
    ts = ["// Generated from the sticker GIFs by gen/conv.py: one literal picture per frame.",
          "import { art, type Art, type Loop } from './core.ts'", "",
          "const pic = (...rows: string[]): Art => art(rows.map(row => row.split('')))", ""]
    labels = {}
    for n, s in enumerate(STICKERS, 1):
        fs = frames_of(s)
        name = f"S{n:02d}"
        ts.append(f"// #{n} {s['gif']}: {len(fs)} frames")
        ts.append(f"export const {name}: Loop<Art> = [")
        for g in fs:
            ts.append("  pic(")
            for row in g: ts.append(f"    '{''.join(row)}',")
            ts.append("  ),")
        ts.append("]\n")
        labels[name] = {'n': n, 'gif': s['gif'], 'pose': s['pose'], 'reserve': n in RESERVE, 'note': RESERVE.get(n, '')}
    # BY_POSE: the stickers the plugin plays. ALL_BY_POSE adds the reserve, for the review page only.
    for const, keep in (('BY_POSE', lambda l: not l['reserve']), ('ALL_BY_POSE', lambda l: True)):
        poses = {}
        for name, l in labels.items():
            if keep(l): poses.setdefault(l['pose'], []).append(name)
        ts.append(f'export const {const}: Record<string, Loop<Art>[]> = {{')
        for p, ns in poses.items(): ts.append(f"  {p}: [{', '.join(ns)}],")
        ts.append('}\n')
    open(os.path.join(outdir, 'stickers.ts'), 'w').write('\n'.join(ts))
    json.dump(labels, open(os.path.join(outdir, 'stickers.json'), 'w'), indent=1)
    print('wrote', len(labels))

if __name__ == '__main__': main(sys.argv[1])
