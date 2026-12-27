# Which sticker goes to which pose, in the order they are numbered, and any hand fixes.
ZIP = '/var/tmp/claude-1000/stickers/zip-in'
NOCLEAN = {'clone', 'detached', 'conflict', 'limit', 'ultrathink', 'banned', 'notfound', 'loop', 'subagents', 'compact', 'plan', 'simple', 'deadline', 'leak', 'overflow'}
# Hand fixes, run on each of our frames after the port: fn(grid, frame index).
def no_bulb(g, i):
    # #6: the light bulb and its sparks above the head go
    for y in range(4):
        g[y] = ['.' if v == 'y' else v for v in g[y]]
def no_press_text(g, i):
    # #23: the press plate is plain, the "/compact" letters go
    for y in range(14):
        if g[y].count('k') >= 15: g[y] = ['k' if v == 'w' else v for v in g[y]]
def blank_key(g, i):
    # #30: the key has no letters on it, only its face
    for y in range(14):
        for x in range(19, 28):
            if g[y][x] == 'k': g[y][x] = 'w'
def put(g, x, y, k):
    if 0 <= y < 14 and 0 <= x < 28: g[y][x] = k
def stamp(g, x0, y0, rows, k):
    # rows of a small glyph: any letter but '.' is drawn in colour k
    for j, r in enumerate(rows):
        for i, v in enumerate(r):
            if v != '.': put(g, x0 + i, y0 + j, k if v == 'x' else v)
def clear_top(g, rows=range(4)):
    for y in rows: g[y] = ['.'] * 28

def sleep_cap(g, i):
    # #2: a nightcap on the head and z's rising on the left
    clear_top(g)
    g[4] = ['g' if 8 <= x <= 19 else v for x, v in enumerate(g[4])]
    for x in range(9, 19): put(g, x, 3, 'u')
    for x in range(12, 19): put(g, x, 2, 'u')
    for x in range(16, 20): put(g, x, 1, 'u')
    stamp(g, 20, 0, ['ww', 'ww'], 'w')
    ph = i % 3
    put(g, 6, 3, 'g')
    if ph >= 1: put(g, 5, 1, 'g'); put(g, 6, 1, 'g')
    if ph == 2: stamp(g, 1, 0, ['xxx', '..x', '.x.', 'xxx'], 'g')

HEART = ['x.x', 'xxx', '.x.']
def fish_hearts(g, i):
    # #3: Clawd hugging a fish, hearts popping up on either side
    clear_top(g)
    for y in range(8, 14):
        g[y] = ['#' if v not in '.#' else v for v in g[y]]
    for x in range(8, 20): put(g, x, 12, '.')
    for x in (9, 11, 16, 18): put(g, x, 12, '#')
    stamp(g, 11, 8, ['.xxxxx..x', 'xdxxxxxxx', 'xxwwwwxx.', '.xxxxx..x'], 'u')
    a = 1 if i % 2 == 0 else 0
    if i % 4 != 3: stamp(g, 4, a, HEART, 'r')
    if i % 4 != 1: stamp(g, 21, 1 - a, HEART, 'r')

GLYPHS = {'dot': ['...', '.x.', '...'], 'plus': ['.x.', 'xxx', '.x.'], 'x': ['x.x', '.x.', 'x.x'], 'star': ['x.x.x', '.xxx.', 'x.x.x']}
THINK = [('dot', 0), ('plus', 0), ('x', 2), ('star', 3), ('x', 3), ('plus', 0), ('plus', 1), ('x', 2), ('star', 3), ('x', 0)]
def think_glyphs(g, i):
    # #5: one sign at a time floating clear of the head, dots trailing off
    clear_top(g)
    name, dots = THINK[i % len(THINK)]
    gl = GLYPHS[name]; x0 = 14 - len(gl[0]) // 2
    stamp(g, x0, 0, gl, '#')
    for d in range(dots): put(g, x0 + len(gl[0]) + 1 + 2 * d, 2, '#')
    g[4] = ['#' if 8 <= x <= 19 and v != '.' else v for x, v in enumerate(g[4])]

def duck_bubble(g, i):
    # #7: a speech bubble with lines being written, then a light bulb
    clear_top(g)
    if i <= 5:
        for y in range(3):
            for x in range(4, 19): put(g, x, y, 'w')
        put(g, 9, 3, 'w'); put(g, 10, 3, 'w')
        if i == 5:
            for x in (9, 11, 13): put(g, x, 1, 'm')
        else:
            words = 'mmmm.mmm.mmmmm.mm.mmm'[:[4, 8, 13, 16, 21][i]]
            stamp(g, 5, 1, [words[:13]], 'm')
            if len(words) > 13: stamp(g, 5, 2, [words[13:]], 'm')
    else:
        stamp(g, 8, 0, ['.yy.', 'yyyy', '.yy.', '.mm.'], 'y')

CHECK = ['....x', '...x.', 'x.x..', '.x...']
def deadline_bar(g, i):
    # #10: the countdown is a red bar running out, then a green tick when it is sent
    clear_top(g)
    left = [10, 9, 7, 5, 4, 2, 0]
    if i < len(left):
        for x in range(8, 20): put(g, x, 1, 'k'); put(g, x, 2, 'k')
        for x in range(8, 8 + round(12 * left[i] / 10)): put(g, x, 1, 'r'); put(g, x, 2, 'r')
    else:
        stamp(g, 12, 0, CHECK, 'c')

def screen(g, x0=6, x1=21):
    # a small dark screen over rows 0-3 with a grey frame
    for y in range(4):
        for x in range(x0, x1 + 1): put(g, x, y, 'm' if y in (0, 3) or x in (x0, x1) else 'd')

def blame_screen(g, i):
    # #12: git blame on a small screen, the blamed line lighting up red
    clear_top(g); screen(g)
    for x in range(8, 8 + min(12, 4 + 2 * i)): put(g, x, 1, 'r')
    for x in range(8, 14): put(g, x, 2, 'w')
    if i >= 4: put(g, 18, 2, 'r'); put(g, 19, 2, 'r')

def todo_screen(g, i):
    # #13: a to-do list on a small screen, ticked off one line at a time, then confetti
    clear_top(g); screen(g)
    done = 0 if i < 2 else 1 if i < 4 else 2
    for row, y in enumerate((1, 2)):
        put(g, 8, y, 'c' if row < done else 'w')
        for x in range(10, (18, 15)[row]): put(g, x, y, '#' if row == done else 'm')
    if i >= 8:
        for x, k in zip(range(7, 21, 2), 'yrcuywr'[i % 2:] + 'y'): put(g, x, 0, k)

def deploy_fuses(g, i):
    # #17: the dynamite's fuses fizzing, smoke drifting up
    clear_top(g)
    sticks = [(x, min(y for y in range(14) if g[y][x] == 'l')) for x in range(28) if any(g[y][x] == 'l' for y in range(14))]
    lit = [sticks[0], sticks[len(sticks) // 2], sticks[-1]] if sticks else []
    for n, (x, top) in enumerate(lit):
        put(g, x, top - 1, 'k')
        put(g, x, top - 2, 'y' if (i + n) % 2 else 'r')
    for n, x in enumerate((10, 14, 18)):
        y = (i + n) % 3
        if y <= min(t for _, t in lit) - 3: put(g, x + (i + n) % 2, y, 'm')

STAND = ['........############........', '........############........', '........##.######.##........', '........##.######.##........',
         '......################......', '......################......', '........############........', '........############........',
         '.........#.#....#.#.........', '.........#.#....#.#.........']
def stand(g, dy=0):
    # the plain upright Clawd on rows 4-13, moved up by -dy; other colours stay where they are
    for y in range(4, 14):
        g[y] = [('.' if v == '#' else v) for v in g[y]]
    for j, row in enumerate(STAND):
        for x, v in enumerate(row):
            if v == '#': put(g, x, 4 + j + dy, '#')

def clear_screen(g, i):
    # #24: a terminal full of text, /clear typed, then an empty screen with a blinking cursor
    clear_top(g); screen(g)
    if i < 4:
        for x in range(8, 19): put(g, x, 1, 'm')
        put(g, 8, 2, '#')
        typed = [0, 1, 3, 5][i]
        for x in range(10, 10 + typed): put(g, x, 2, 'w')
        put(g, 10 + typed, 2, 'w' if i % 2 == 0 else 'd')
    else:
        put(g, 8, 1, '#')
        if i % 2 == 0: put(g, 10, 1, 'w')

def passed_check(g, i):
    # #25: a green tick drawn in, then a jump in the confetti; the body stays Clawd's own shape
    clear_top(g)
    if i >= 1:
        stamp(g, 15, 0, ['....x', 'x..x.', '.xx..'] if i >= 2 else ['.....', '.....', '.xx..'], 'c')
    if i >= 3: stand(g, -1 if i % 2 else 0)

def battery(g, i):
    # #31: a battery running down to empty, Clawd flat out, then charging back up
    clear_top(g)
    if i <= 4: stand(g)
    fill = [(6, 'c'), (5, 'c'), (4, 'c'), (2, 'y'), (1, 'r')] + [(0, 'r')] * 6 + [(3, 'y'), (6, 'c'), (6, 'c')]
    n, k = fill[min(i, len(fill) - 1)]
    for x in range(10, 18): put(g, x, 0, 'w'); put(g, x, 3, 'w')
    for y in (1, 2): put(g, 10, y, 'w'); put(g, 17, y, 'w'); put(g, 18, y, 'w')
    for x in range(11, 11 + n):
        for y in (1, 2): put(g, x, y, k)

NO = ['.xx.', 'xxwx', 'xwxx', '.xx.']
def banned_sign(g, i):
    # #33: the gavel comes down, then a no-entry sign instead of the BANNED stamp
    clear_top(g)
    if i <= 1:
        stamp(g, 17, 0, ['mmm', 'mmm'], 'm'); put(g, 20, 2, 'l'); put(g, 21, 3, 'l')
    elif i == 2:
        stamp(g, 14, 2, ['mmm', 'mmm'], 'm')
        for x in range(17, 22): put(g, x, 2, 'l')
    elif i not in (7, 10):
        stamp(g, 12, 0, NO, 'r')

def S(gif, pose, **kw): return dict(gif=gif, pose=pose, **{"clean": gif not in NOCLEAN, "tolerance": 150, **kw})
STICKERS = [
    S('coffee', 'idle'), S('sleep', 'idle', top=[3,5,7,8], post=[sleep_cap]), S('fish', 'idle', top=[4,5,6,8], colors={(245,154,154):'r'}, post=[fish_hearts]),
    S('hello', 'loading', text=[0, 1, 2, 3]),
    S('thinking', 'thinking', top=[1,2,3,4], post=[think_glyphs]), S('ultrathink', 'thinking', text=[0, 1, 2, 3], top=[5,6,7,8], post=[no_bulb]), S('duck', 'thinking', top=[5,6,7,8], post=[duck_bubble]),
    S('proceed', 'questioning', text=[0, 1, 2, 3, 4, 5, 6, 7, 8]),
    S('overtime', 'working', text=[1, 2]), S('deadline', 'working', text=[0, 1, 2, 3, 4], post=[deadline_bar]), S('simple', 'working'),
    S('blame', 'reading', text=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10], post=[blame_screen]),
    S('todo', 'writing', text=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10], post=[todo_screen]), S('plan', 'writing'),
    S('rmrf', 'running', text=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9]), S('forcepush', 'running'), S('deploy', 'running', post=[deploy_fuses]), S('loop', 'running'),
    S('clone', 'running', text=[0, 1, 2]), S('stash', 'running', text=[0, 1, 2]), S('cherry', 'running', text=[0, 1]),
    S('subagents', 'delegating', text=[0, 1, 2]),
    S('compact', 'compacting', post=[no_press_text]), S('clear', 'compacting', text=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10], post=[clear_screen]),
    S('passed', 'finished', text=[0, 1], post=[passed_check]), S('lgtm', 'finished'), S('right', 'finished', text=[0, 1]), S('works', 'finished', text=[0, 1, 2]), S('bye', 'finished', text=[0, 1, 2, 3, 4, 5, 6, 7]),
    S('esc', 'interrupted', post=[blank_key]), S('limit', 'interrupted', text=[0, 1, 2, 3], post=[battery]), S('offwork', 'interrupted', text=[0, 1, 2, 3, 4, 5, 6]),
    S('banned', 'refused', post=[banned_sign]), S('notfound', 'refused'),
    S('error', 'failed', text=[0, 1, 2, 3], tolerance=100), S('bug', 'failed'), S('leak', 'failed', text=[0, 1, 2]), S('conflict', 'failed', text=[0, 1, 2]), S('overflow', 'failed'), S('detached', 'failed', text=[0, 1, 2]),
]

# Kept for later, pose not yet chosen (user's call). Numbers stay as they are.
RESERVE = {35: 'error', 34: 'notfound', 32: 'offwork', 29: 'bye', 26: 'lgtm', 23: 'compact: remove the /compact text', 22: 'subagents', 19: 'clone: for orchestrating', 18: 'loop', 15: 'rmrf', 8: 'proceed', 6: 'ultrathink: remove the light bulb', 30: 'esc: the button must not say esc (no letters on it)'}
