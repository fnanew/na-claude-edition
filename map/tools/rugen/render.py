"""Isle Rugen detailed map. Run terrain.py, then base.py, then this.
Usage: python3 render.py OUT.png"""
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from skimage.graph import MCP_Geometric
from skimage.measure import approximate_polygon
from sites import TOWNS, TOWN_R, AIRFIELDS, ROADS, RAIL, FORESTS, WATERS, BEACHES

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/rg/rugen.png'
PX = 50.0
FX0, FY0, FKM = 4.0, 4.0, 50.0       # frame in km
MW = int(FKM * PX)                    # 2500
SS = 2
ML, MT = 90, 170                      # map offset on canvas
PANEL_X = ML + MW + 90
W, H = PANEL_X + 1010, MT + MW + 100

D = '/usr/share/fonts/truetype/'
FR, FB = D + 'dejavu/DejaVuSans.ttf', D + 'dejavu/DejaVuSans-Bold.ttf'
FSI, FSB = D + 'freefont/FreeSerifItalic.ttf', D + 'dejavu/DejaVuSerif-Bold.ttf'
FCI, FCB = D + 'crosextra/Carlito-Italic.ttf', D + 'crosextra/Carlito-Bold.ttf'
FC = D + 'crosextra/Carlito-Regular.ttf'
_fc = {}


def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]


b = np.load('/tmp/rg/base.npz')
rgb, land, elev, built, forest, depth = b['rgb'], b['land'], b['elev'], b['built'], b['forest'], b['depth']
N = land.shape[0]
acc = np.load('/tmp/rg/acc.npy')
rec = np.load('/tmp/rg/rec.npy')

# nearest-land / nearest-sea lookups
_, near_land = nd.distance_transform_edt(~land, return_indices=True)
_, near_sea = nd.distance_transform_edt(land, return_indices=True)
TP = {t[0]: t[1] for t in TOWNS}


def to_land(p, inland=0.25):
    """Move a km point onto land, at least `inland` km from the sea."""
    x, y = int(p[0] * PX), int(p[1] * PX)
    if not land[y, x]:
        y, x = near_land[0][y, x], near_land[1][y, x]
    sy, sx = near_sea[0][y, x], near_sea[1][y, x]
    dvec = np.array([x - sx, y - sy], float)
    dist = np.hypot(*dvec) / PX
    if dist < inland and dist > 0:
        x, y = sx + dvec[0] / np.hypot(*dvec) * inland * PX, sy + dvec[1] / np.hypot(*dvec) * inland * PX
    return x / PX, y / PX


def to_sea(p, off=0.3):
    x, y = int(p[0] * PX), int(p[1] * PX)
    if land[y, x]:
        y, x = near_sea[0][y, x], near_sea[1][y, x]
    ly, lx = near_land[0][y, x], near_land[1][y, x]
    dvec = np.array([x - lx, y - ly], float)
    n = np.hypot(*dvec) or 1
    if n / PX < off:
        x, y = lx + dvec[0] / n * off * PX, ly + dvec[1] / n * off * PX
    return x / PX, y / PX


def seaward(p):
    """Bearing (radians, x right / y down) from a land point to the nearest sea."""
    x, y = int(p[0] * PX), int(p[1] * PX)
    sy, sx = near_sea[0][y, x], near_sea[1][y, x]
    return math.atan2(sy - y, sx - x)


# ---------------- canvas ----------------
canvas = Image.new('RGB', (W, H), (238, 232, 214))
mapimg = Image.fromarray(rgb[int(FY0 * PX):int(FY0 * PX) + MW, int(FX0 * PX):int(FX0 * PX) + MW])
ov = Image.new('RGBA', (MW * SS, MW * SS), (0, 0, 0, 0))
d = ImageDraw.Draw(ov)


def P(p):
    return ((p[0] - FX0) * PX * SS, (p[1] - FY0) * PX * SS)


def line(pts, fill, width, dash=None):
    pts = [P(p) for p in pts]
    if dash is None:
        d.line(pts, fill=fill, width=int(width * SS), joint='curve')
        return
    on, off = dash[0] * SS, dash[1] * SS
    pos, draw_on = 0.0, True
    seg_left = on
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        t = 0.0
        while t < L:
            step = min(seg_left, L - t)
            if draw_on:
                a = (x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L)
                bpt = (x0 + (x1 - x0) * (t + step) / L, y0 + (y1 - y0) * (t + step) / L)
                d.line([a, bpt], fill=fill, width=int(width * SS))
            t += step
            seg_left -= step
            if seg_left <= 1e-6:
                draw_on = not draw_on
                seg_left = on if draw_on else off


def text(p, s, f, fill=(0, 0, 0), anchor='mm', stroke=3, sfill=(255, 255, 255), dxy=(0, 0)):
    x, y = P(p)
    d.text((x + dxy[0] * SS, y + dxy[1] * SS), s, font=f, fill=fill, anchor=anchor,
           stroke_width=stroke * SS if stroke else 0, stroke_fill=sfill)


def spaced(p, s, f, fill, spacing=0.35, stroke=2, sfill=(255, 255, 255, 160)):
    s2 = (' ' * 1).join(s) if spacing else s
    text(p, s2, f, fill=fill, stroke=stroke, sfill=sfill)


def chaikin(pts, n=2):
    for _ in range(n):
        out = [pts[0]]
        for a, c in zip(pts[:-1], pts[1:]):
            out += [(0.75 * a[0] + 0.25 * c[0], 0.75 * a[1] + 0.25 * c[1]),
                    (0.25 * a[0] + 0.75 * c[0], 0.25 * a[1] + 0.75 * c[1])]
        out.append(pts[-1])
        pts = out
    return pts


# ---------------- rivers (traced from flow accumulation, smoothed) ----------------
s4 = 4
T = 420
big = acc > T
up = np.zeros_like(big)
ys, xs = np.nonzero(big)
for yy, xx in zip(ys, xs):
    ry, rx = rec[yy, xx]
    if ry >= 0:
        up[ry, rx] = True
seen = np.zeros_like(big)
streams = []
for yy, xx in zip(ys, xs):
    if up[yy, xx]:
        continue                     # not a stream head
    pts = []
    cy, cx = yy, xx
    while cy >= 0:
        pts.append((cy, cx))
        if seen[cy, cx]:
            break
        seen[cy, cx] = True
        cy, cx = rec[cy, cx]
    if len(pts) > 3:
        streams.append(pts)
for pts in streams:
    arr = np.array(pts, float)
    if len(arr) > 6:
        for _ in range(3):
            sm = arr.copy()
            for i in range(3, len(arr) - 3):
                sm[i] = arr[i - 3:i + 4].mean(0)
            arr = sm
    km = [((x * s4 + 2) / PX, (y * s4 + 2) / PX) for y, x in arr]
    for (p0, p1), (y0, x0) in zip(zip(km[:-1], km[1:]), pts[:-1]):
        w = 1.0 + 1.6 * math.log10(acc[y0, x0] / T + 1)
        d.line([P(p0), P(p1)], fill=(60, 120, 190, 255), width=max(2, int(w * SS)))

# ---------------- roads and rail (least-cost routing) ----------------
s = 4
es = elev[::s, ::s]
ls = land[::s, ::s]
fs = forest[::s, ::s]
gy, gx = np.gradient(es)
slope = np.hypot(gx, gy) / (s * 20)  # m per m
base_cost = 1 + slope * 60 + fs * 0.6
base_cost = np.where(ls, base_cost, 120.0)
Ys, Xs = np.mgrid[0:es.shape[0], 0:es.shape[1]] * s / PX
for _n, _c, _r, _ in AIRFIELDS:
    base_cost = np.where((Xs - _c[0]) ** 2 + (Ys - _c[1]) ** 2 < 1.25 ** 2, 60.0, base_cost)
road_cost = base_cost.copy()
rail_cost = np.where(ls, 1 + slope * 250 + fs * 0.4, 400.0)
for _n, _c, _r, _ in AIRFIELDS:
    rail_cost = np.where((Xs - _c[0]) ** 2 + (Ys - _c[1]) ** 2 < 1.25 ** 2, 200.0, rail_cost)


def route(cost, a, b):
    m = MCP_Geometric(cost)
    A = (int(a[1] * PX / s), int(a[0] * PX / s))
    B = (int(b[1] * PX / s), int(b[0] * PX / s))
    m.find_costs([A], [B])
    path = np.array(m.traceback(B))
    return path


def path_km(path):
    ap = approximate_polygon(path.astype(float), tolerance=1.2)
    pts = [((x * s + 2) / PX, (y * s + 2) / PX) for y, x in ap]
    return chaikin(pts, 3)


road_lines = []
for cls, way in ROADS:
    pts_all = []
    for a, c in zip(way[:-1], way[1:]):
        path = route(road_cost, TP[a], TP[c])
        for y, x in path:
            road_cost[y, x] = min(road_cost[y, x], 0.35)
        pts_all += path_km(path)
    road_lines.append((cls, pts_all))
rail_lines = []
for way in RAIL:
    pts_all = []
    for a, c in zip(way[:-1], way[1:]):
        path = route(rail_cost, TP[a], TP[c])
        for y, x in path:
            rail_cost[y, x] = min(rail_cost[y, x], 0.4)
        pts_all += path_km(path)
    rail_lines.append(pts_all)

STY = {'E': ((70, 35, 20), 8.5, (236, 120, 50), 5.5), 'main': ((70, 50, 20), 6.5, (250, 214, 90), 4.0),
       'minor': ((90, 80, 70), 4.5, (255, 255, 255), 2.6)}
for cls in ['minor', 'main', 'E']:
    for c, pts in road_lines:
        if c == cls:
            line(pts, STY[c][0], STY[c][1])
for cls in ['minor', 'main', 'E']:
    for c, pts in road_lines:
        if c == cls:
            line(pts, STY[c][2], STY[c][3])
for pts in rail_lines:
    line(pts, (20, 20, 20), 4.0)
    line(pts, (255, 255, 255), 2.0, dash=(9, 9))

# E3 shield
e3 = [pts for c, pts in road_lines if c == 'E'][0]
for k in [len(e3) // 9, len(e3) * 4 // 5]:
    x, y = P(e3[k])
    d.rounded_rectangle([x - 26 * SS, y - 13 * SS, x + 26 * SS, y + 13 * SS], radius=5 * SS, fill=(30, 120, 60),
                        outline=(255, 255, 255), width=2 * SS)
    d.text((x, y), 'E3', font=font(FB, 17 * SS), fill='white', anchor='mm')

# ---------------- ferry route ----------------
sas = to_sea(TP['Sassnitz'], 0.4)
ferry = [sas, (47.5, 21.0), (51.0, 15.0), (53.9, 9.5)]
line(chaikin(ferry, 3), (40, 60, 120), 2.5, dash=(14, 8))
text((51.0, 12.8), 'Train ferry to the mainland', font(FCI, 22 * SS), fill=(30, 50, 110), stroke=3)
text((51.0, 14.0), '(Koingrad south coast, about 25 km)', font(FCI, 19 * SS), fill=(30, 50, 110), stroke=3)

# ---------------- oil and gas ----------------
rnd = random.Random(1800)
OILC = (20, 20, 20)
wells, gas = [], []
while len(wells) < 14:
    p = (rnd.uniform(11.0, 17.2), rnd.uniform(31.0, 37.8))
    if land[int(p[1] * PX), int(p[0] * PX)] and not built[int(p[1] * PX), int(p[0] * PX)]:
        wells.append(p)
while len(gas) < 6:
    p = (rnd.uniform(18.8, 22.4), rnd.uniform(35.6, 38.8))
    if land[int(p[1] * PX), int(p[0] * PX)] and not built[int(p[1] * PX), int(p[0] * PX)]:
        gas.append(p)
plats = [(6.0, 45.2), (7.8, 46.6), (5.6, 48.4), (8.6, 49.4), (10.6, 47.4)]
terminal = to_land((25.4, 48.4), 0.2)
gasplant = (21.2, 37.0)
# pipelines
line(chaikin([plats[4], (13.0, 50.4), (18.0, 51.2), to_sea((22.0, 50.6), 0.5), to_sea(terminal, 0.2), terminal], 2),
     (90, 40, 40), 2.2, dash=(7, 5))
for a, c in [(plats[0], plats[1]), (plats[1], plats[4]), (plats[2], plats[3]), (plats[3], plats[4])]:
    line([a, c], (90, 40, 40), 2.0, dash=(7, 5))
line(chaikin([(14.4, 34.6), (18.0, 38.8), (21.0, 43.0), (23.6, 46.6), terminal], 2), (90, 40, 40), 2.2, dash=(7, 5))
line([gasplant, (19.2, 39.4)], (90, 40, 40), 2.0, dash=(7, 5))


def oil_well(p, gasw=False):
    x, y = P(p)
    r = 5 * SS
    if gasw:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=OILC, width=2 * SS)
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=OILC)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        d.line([(x + r * math.cos(a), y + r * math.sin(a)), (x + 2 * r * math.cos(a), y + 2 * r * math.sin(a))],
               fill=OILC, width=2 * SS)


for p in wells:
    oil_well(p)
for p in gas:
    oil_well(p, True)
for p in plats:
    x, y = P(p)
    r = 8 * SS
    d.rectangle([x - r, y - r, x + r, y + r], fill=(250, 250, 250), outline=OILC, width=2 * SS)
    d.line([(x - r, y - r), (x + r, y + r)], fill=OILC, width=2 * SS)
    d.line([(x - r, y + r), (x + r, y - r)], fill=OILC, width=2 * SS)
# tank farm
tx, ty = P(terminal)
for i in range(3):
    for j in range(2):
        cx, cy = tx + (i - 1) * 15 * SS, ty + (j - 0.5) * 15 * SS
        d.ellipse([cx - 6 * SS, cy - 6 * SS, cx + 6 * SS, cy + 6 * SS], fill=(200, 200, 200), outline=OILC, width=2 * SS)
gx_, gy_ = P(gasplant)
d.rectangle([gx_ - 10 * SS, gy_ - 7 * SS, gx_ + 10 * SS, gy_ + 7 * SS], fill=(255, 255, 255), outline=OILC, width=2 * SS)
d.text((gx_, gy_), 'G', font=font(FB, 11 * SS), fill=OILC, anchor='mm')

# ---------------- beaches ----------------
coastpix = np.argwhere(land & ~nd.binary_erosion(land))


def beach(code, name, a, c, note):
    a, c = np.array(a), np.array(c)
    pts = coastpix[:, ::-1] / PX
    v = c - a
    t = np.clip(((pts - a) @ v) / (v @ v), 0, 1)
    proj = a + t[:, None] * v
    sel = pts[np.hypot(*(pts - proj).T) < 1.0]
    for x, y in sel[::2]:
        X_, Y_ = P((x, y))
        d.ellipse([X_ - 5 * SS, Y_ - 5 * SS, X_ + 5 * SS, Y_ + 5 * SS], fill=(240, 150, 20, 255))
    mid = sel.mean(0)
    ang = seaward(to_land(tuple(mid), 0.1))
    lp = (mid[0] + 1.6 * math.cos(ang), mid[1] + 1.6 * math.sin(ang))
    lab = f'{code} {name}'
    x, y = P(lp)
    f = font(FB, 17 * SS)
    tw = d.textlength(lab, font=f)
    h = 30 * SS if not note else 52 * SS
    d.rounded_rectangle([x - tw / 2 - 8 * SS, y - 15 * SS, x + tw / 2 + 8 * SS, y - 15 * SS + h], radius=4 * SS,
                        fill=(255, 236, 190, 235), outline=(200, 110, 10), width=2 * SS)
    d.text((x, y), lab, font=f, fill=(120, 60, 0), anchor='mm')
    if note:
        d.text((x, y + 21 * SS), note, font=font(FCI, 17 * SS), fill=(120, 60, 0), anchor='mm')


for bb in BEACHES:
    beach(*bb)

# ---------------- airfields ----------------
for name, c, rws, note in AIRFIELDS:
    cx, cy = c
    for L, brg in rws:
        a = math.radians(brg)
        ux, uy = math.sin(a), -math.cos(a)
        p0 = (cx - ux * L / 2, cy - uy * L / 2)
        p1 = (cx + ux * L / 2, cy + uy * L / 2)
        line([p0, p1], (60, 60, 60), 7)
        line([p0, p1], (255, 255, 255), 0.6, dash=(10, 10))
        # perimeter taxiway with hardstands
        px_, py_ = -uy, ux
        t0 = (p0[0] + px_ * 0.18, p0[1] + py_ * 0.18)
        t1 = (p1[0] + px_ * 0.18, p1[1] + py_ * 0.18)
        line([p0, t0, t1, p1], (110, 110, 110), 2)
        for k in range(1, 7):
            q = (t0[0] + (t1[0] - t0[0]) * k / 7, t0[1] + (t1[1] - t0[1]) * k / 7)
            r = (q[0] + px_ * 0.13, q[1] + py_ * 0.13)
            line([q, r], (110, 110, 110), 2)
            X_, Y_ = P(r)
            d.ellipse([X_ - 4 * SS, Y_ - 4 * SS, X_ + 4 * SS, Y_ + 4 * SS], fill=(110, 110, 110))
    X_, Y_ = P((cx, cy))
    d.text((X_, Y_), '✈', font=font(FR, 34 * SS), fill=(20, 40, 90), anchor='mm', stroke_width=3 * SS,
           stroke_fill='white')
AF_LAB = {'Rügen Naval Air Station': ((31.2, 33.9), ['J23AS sqn (24), JB6/JB6B det.']),
          'Garz Airfield': ((17.8, 42.0), ['18 R4D-8, 8 J18B, 6 H-5'])}
for name, c, rws, note in AIRFIELDS:
    lp, sub = AF_LAB[name]
    up_ = name == 'Garz Airfield'
    text(lp, name, font(FCB, 20 * SS), fill=(20, 40, 90), anchor='md' if up_ else 'ma', dxy=(0, -20 if up_ else 0), stroke=4)
    text(lp, sub[0], font(FCI, 16 * SS), fill=(20, 40, 90), anchor='md' if up_ else 'ma', dxy=(0, 0 if up_ else 22), stroke=3)

# ---------------- towns ----------------
for name, p, kind, side, src in TOWNS:
    f = {'city': font(FSB, 34 * SS), 'town': font(FSB, 25 * SS), 'village': font(FR, 19 * SS)}[kind]
    off = {'city': 2.2, 'town': 1.15, 'village': 0.6}[kind]
    x, y = P(p)
    r = {'city': 9, 'town': 7, 'village': 5}[kind] * SS
    if kind == 'city':
        d.rectangle([x - r, y - r, x + r, y + r], fill=(0, 0, 0))
        d.rectangle([x - r / 2, y - r / 2, x + r / 2, y + r / 2], fill=(255, 255, 255))
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(0, 0, 0) if kind == 'town' else (255, 255, 255),
                  outline=(0, 0, 0), width=2 * SS)
    q = {'r': ((p[0] + off, p[1]), 'lm'), 'l': ((p[0] - off, p[1]), 'rm'), 't': ((p[0], p[1] - off), 'md'),
         'b': ((p[0], p[1] + off), 'ma')}[side]
    text(q[0], name, f, fill=(20, 20, 20), anchor=q[1], stroke=4)

# ---------------- terrain and water names ----------------
for name, p in FORESTS:
    spaced(p, name, font(FCB, 24 * SS), (40, 80, 30), stroke=3, sfill=(225, 235, 205))
for name, p, sz in WATERS:
    spaced(p, name, font(FSI, sz * SS), (30, 70, 130), spacing=0.3 if sz > 40 else 0, stroke=3,
           sfill=(200, 225, 240))

# spot heights
PEAKS = [('Königsstuhl', (37.5, 15.5, 46.0, 25.0)), ('Piekberg', (17.0, 19.0, 28.0, 28.0)),
         ('Tempelberg', (36.0, 34.0, 45.0, 42.0)), ('Garzer Höhe', (12.0, 37.0, 17.5, 44.0)), (' ', (29.0, 20.0, 36.0, 26.0))]
peak_pos = {}
for nm, (x0, y0, x1, y1) in PEAKS:
    sub = elev[int(y0 * PX):int(y1 * PX), int(x0 * PX):int(x1 * PX)] * ~built[int(y0 * PX):int(y1 * PX), int(x0 * PX):int(x1 * PX)]
    iy, ix = np.unravel_index(np.argmax(sub), sub.shape)
    pk = (x0 + ix / PX, y0 + iy / PX)
    hgt = int(round(sub[iy, ix]))
    peak_pos[nm] = (pk, hgt)
    x, y = P(pk)
    d.polygon([(x, y - 9 * SS), (x - 8 * SS, y + 6 * SS), (x + 8 * SS, y + 6 * SS)], fill=(90, 50, 20))
    lab = f'{nm} {hgt}' if nm.strip() else f'{hgt}'
    text(pk, lab, font(FCB if nm.strip() else FC, (20 if nm.strip() else 17) * SS), fill=(90, 50, 20), anchor='lm', dxy=(12, 0),
         stroke=3)

# ---------------- military symbols ----------------
FRIEND = (128, 200, 255)
UW, UH = 52 * SS, 34 * SS


def unit(p, kind, ech, label, sub=None, col=FRIEND, hq=False):
    x, y = P(p)
    x0, y0, x1, y1 = x - UW / 2, y - UH / 2, x + UW / 2, y + UH / 2
    if hq:
        d.line([(x0, y1), (x0, y1 + 26 * SS)], fill=(0, 0, 0), width=3 * SS)
    d.rectangle([x0, y0, x1, y1], fill=col, outline=(0, 0, 0), width=2 * SS)
    k = 2 * SS
    if kind in ('inf', 'res'):
        d.line([(x0, y0), (x1, y1)], fill='black', width=k)
        d.line([(x0, y1), (x1, y0)], fill='black', width=k)
    if kind == 'tank':
        d.ellipse([x0 + UW * .18, y0 + UH * .25, x1 - UW * .18, y1 - UH * .25], outline='black', width=k)
    if kind in ('arty', 'spg', 'coast'):
        r = 5 * SS
        d.ellipse([x - r, y - r, x + r, y + r], fill='black')
    if kind == 'spg':
        d.ellipse([x0 + UW * .14, y0 + UH * .2, x1 - UW * .14, y1 - UH * .2], outline='black', width=k)
    if kind == 'ag':
        d.ellipse([x0 + UW * .18, y0 + UH * .25, x1 - UW * .18, y1 - UH * .25], outline='black', width=k)
        d.line([(x0 + UW * .18, y0 + UH * .3), (x1 - UW * .18, y1 - UH * .3)], fill='black', width=k)
    if kind == 'coast':
        for i in range(3):
            xx = x0 + UW * (0.2 + 0.2 * i)
            d.arc([xx, y1 - UH * .32, xx + UW * .2, y1 - UH * .08], 180, 360, fill='black', width=k)
    if kind == 'at':
        d.line([(x0, y0), (x, y1)], fill='black', width=k)
        d.line([(x1, y0), (x, y1)], fill='black', width=k)
    if kind in ('aa', 'aar'):
        d.arc([x0 + UW * .1, y0 + UH * .35, x1 - UW * .1, y1 + UH * .65], 180, 360, fill='black', width=k)
        if kind == 'aar':
            d.line([(x, y + 6 * SS), (x, y - 10 * SS)], fill='black', width=k)
            d.polygon([(x, y - 13 * SS), (x - 5 * SS, y - 6 * SS), (x + 5 * SS, y - 6 * SS)], fill='black')
    if kind in ('txt',):
        d.text((x, y), sub, font=font(FB, 13 * SS), fill='black', anchor='mm')
    if kind == 'res':
        d.text((x, y1 - 1 * SS), 'R', font=font(FB, 11 * SS), fill='black', anchor='md')
    if ech:
        d.text((x, y0 - 2 * SS), ech, font=font(FB, 14 * SS), fill='black', anchor='md')
    if label:
        d.text((x, y1 + 3 * SS + (4 * SS if hq else 0)), label, font=font(FCB, 18 * SS), fill=(10, 20, 60),
               anchor='ma', stroke_width=3 * SS, stroke_fill='white')


def battery(p, label, col=(150, 20, 20), big=False, label_side='r', sub=None):
    p = to_land(p, 0.3)
    ang = seaward(p)
    x, y = P(p)
    r = (11 if big else 7) * SS
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline='black', width=2 * SS)
    L = (34 if big else 22) * SS
    d.line([(x, y), (x + L * math.cos(ang), y + L * math.sin(ang))], fill='black', width=(5 if big else 3) * SS)
    off = (16 if big else 11)
    anc = {'r': 'lm', 'l': 'rm', 'b': 'ma', 't': 'md'}[label_side]
    dxy = {'r': (off, 0), 'l': (-off, 0), 'b': (0, off), 't': (0, -off)}[label_side]
    text(p, label, font(FCB, (20 if big else 17) * SS), fill=col, anchor=anc, dxy=dxy, stroke=3)
    if sub:
        text(p, sub, font(FCI, 16 * SS), fill=col, anchor=anc, dxy=(dxy[0], dxy[1] + 19), stroke=3)
    return p


def turrets(p, label, label_side='r'):
    p = to_land(p, 0.25)
    ang = seaward(p)
    x, y = P(p)
    for i in range(-1, 2):
        cx = x + i * 13 * SS * math.cos(ang + math.pi / 2)
        cy = y + i * 13 * SS * math.sin(ang + math.pi / 2)
        d.rectangle([cx - 5 * SS, cy - 5 * SS, cx + 5 * SS, cy + 5 * SS], fill=(60, 60, 60), outline='black')
        d.line([(cx, cy), (cx + 13 * SS * math.cos(ang), cy + 13 * SS * math.sin(ang))], fill='black', width=2 * SS)
    anc = {'r': 'lm', 'l': 'rm', 'b': 'ma', 't': 'md'}[label_side]
    dxy = {'r': (24, 0), 'l': (-24, 0), 'b': (0, 20), 't': (0, -20)}[label_side]
    text(p, label, font(FCB, 17 * SS), fill=(40, 40, 40), anchor=anc, dxy=dxy, stroke=3)


def radar(p, label, chain=False, label_side='r'):
    x, y = P(p)
    s_ = (1.5 if chain else 1.0) * SS
    col = (110, 30, 140)
    d.line([(x, y), (x, y - 16 * s_)], fill=col, width=int(3 * s_))
    d.arc([x - 14 * s_, y - 30 * s_, x + 14 * s_, y - 6 * s_], 200, 340, fill=col, width=int(4 * s_))
    d.ellipse([x - 4 * s_, y - 4 * s_, x + 4 * s_, y + 4 * s_], fill=col)
    if chain:
        for rr in (22, 30):
            d.arc([x - rr * s_, y - 18 * s_ - rr * s_, x + rr * s_, y - 18 * s_ + rr * s_], 300, 360, fill=col,
                  width=int(2 * s_))
    anc = {'r': 'lm', 'l': 'rm', 'b': 'ma', 't': 'md'}[label_side]
    dxy = {'r': (14, -8), 'l': (-14, -8), 'b': (0, 8), 't': (0, -36)}[label_side]
    text(p, label, font(FCB, (19 if chain else 16) * SS), fill=col, anchor=anc, dxy=dxy, stroke=3)


def depot(p, label, sub, col=(200, 120, 20)):
    x, y = P(p)
    r = 16 * SS
    d.polygon([(x, y - r), (x - r, y + r * .7), (x + r, y + r * .7)], fill=col, outline='black')
    d.text((x, y + 2 * SS), sub, font=font(FB, 10 * SS), fill='black', anchor='mm')
    text(p, label, font(FCB, 17 * SS), fill=(80, 40, 0), anchor='lm', dxy=(19, 0), stroke=3)


def anchor_sym(p, label, sub=None, side='r', big=True):
    x, y = P(p)
    d.text((x, y), '⚓', font=font(FR, (34 if big else 24) * SS), fill=(20, 40, 110), anchor='mm', stroke_width=3 * SS,
           stroke_fill='white')
    anc = {'r': 'lm', 'l': 'rm'}[side]
    dx = 22 if side == 'r' else -22
    text(p, label, font(FCB, 19 * SS), fill=(20, 40, 110), anchor=anc, dxy=(dx, -6), stroke=3)
    if sub:
        for i, sline in enumerate(sub):
            text(p, sline, font(FCI, 16 * SS), fill=(20, 40, 110), anchor=anc, dxy=(dx, 14 + 18 * i), stroke=3)


# 356 mm range rings (38 km) first, so they sit under everything else
BN = to_land((36.8, 19.4), 0.9)
BSE = to_land((42.4, 43.8), 0.9)
for bp in (BN, BSE):
    cx, cy = P(bp)
    R = 38 * PX * SS
    for k in range(0, 600):
        a0 = k * 0.6
        if k % 2 == 0:
            d.arc([cx - R, cy - R, cx + R, cy + R], a0, a0 + 0.6, fill=(170, 20, 20, 170), width=3 * SS)
text((BN[0] - 20.0, BN[1] + 31.0), '356 mm max. range 38 km (Battery North)', font(FCI, 19 * SS), fill=(150, 20, 20))
text((48.6, 5.3), '356 mm max. range 38 km (Battery South-East)', font(FCI, 19 * SS), fill=(150, 20, 20))

# coastal guns
battery(BN, 'Battery North  2 × 356 mm', big=True, label_side='l', sub='under construction, in action ~Turn 25')
battery(BSE, 'Battery South-East  2 × 356 mm', big=True, label_side='l', sub='under construction, ~Turn 29')
battery((17.2, 7.8), 'Arkona Bty 4 × 15 cm', label_side='r')
battery((26.0, 51.0), 'Bay Bty 4 × 15 cm', label_side='l')
battery((45.6, 22.4), 'Sassnitz Bty 4 × 10.5 cm', label_side='r')
battery((9.6, 24.2), 'Dranske Bty 4 × 10.5 cm', label_side='r')
turrets((21.8, 10.9), 'CB1/1  6 × T-45', 'b')
turrets((30.4, 16.6), 'CB1/2  6 × T-45', 't')
turrets((12.6, 10.2), 'CB1/3  6 × T-45', 'l')
turrets((46.6, 31.0), 'CB2/1  6 × T-45', 'r')
turrets((38.2, 48.6), 'CB2/2  6 × T-45', 'b')
turrets((29.8, 50.8), 'CB2/3  6 × T-45', 'r')

# radar
kp_, kh = peak_pos['Königsstuhl']
radar(kp_, 'CHAIN main station', chain=True, label_side='t')
radar(to_land((28.2, 16.4), 0.5), 'SCR-584 (CB1)')
radar(to_land((35.0, 47.0), 0.6), 'SCR-584 (CB2)')
radar((34.6, 33.4), 'SCR-584 (AA)')
radar((29.6, 45.2), 'SCR-584 (AA)')
radar((15.6, 45.2), 'SCR-584 (AA)', label_side='l')

# ports
nav = to_sea((26.4, 46.6), 0.15)
anchor_sym(to_land((26.2, 46.4), 0.3), 'Naval Harbour', ['9 Ineboulet MTBs, Coast Guard', 'cutters, Special Forces boats'],
           side='l')
anchor_sym(to_land((28.9, 48.6), 0.3), 'Ageir Pier', ['deep-water quay, 11 m+', 'Belkan liners, yearly call'], side='r')
anchor_sym(to_land(TP['Sassnitz'], 0.15), 'Ferry port', None, side='r', big=False)
text(terminal, 'Oil terminal & tank farm', font(FCB, 17 * SS), fill=(60, 20, 20), anchor='rm', dxy=(-30, 0), stroke=3)
text(gasplant, 'Gas plant', font(FCB, 16 * SS), fill=(60, 20, 20), anchor='lm', dxy=(16, 0), stroke=3)
text((14.2, 31.0), 'GINGST OIL FIELD', font(FCB, 18 * SS), fill=(60, 20, 20), stroke=3)
text((20.6, 39.8), 'SAMTENS GAS', font(FCB, 16 * SS), fill=(60, 20, 20), stroke=3)
text((8.6, 50.4), 'WESTERN SHALLOWS FIELD (offshore)', font(FCB, 17 * SS), fill=(60, 20, 20), stroke=3)

# depots, hospital
depot((40.2, 40.8), 'Ammunition depot (bunkered)', 'AMMO')
depot((24.8, 32.4), 'Garrison supply depot', 'SUP')
depot(to_land((23.6, 47.6), 0.4), 'Fuel depot', 'FUEL')
hx, hy = P((28.2, 40.6))
d.rectangle([hx - 11 * SS, hy - 11 * SS, hx + 11 * SS, hy + 11 * SS], fill='white', outline=(200, 0, 0), width=2 * SS)
d.rectangle([hx - 3 * SS, hy - 8 * SS, hx + 3 * SS, hy + 8 * SS], fill=(220, 0, 0))
d.rectangle([hx - 8 * SS, hy - 3 * SS, hx + 8 * SS, hy + 3 * SS], fill=(220, 0, 0))
text((28.2, 40.6), 'Garrison hospital', font(FCB, 16 * SS), fill=(160, 0, 0), anchor='lm', dxy=(15, 0), stroke=3)

# ground units
unit((25.8, 38.6), 'txt', 'XXX', '1st Corps HQ', sub='HQ', hq=True)
unit((30.0, 38.6), 'txt', 'XX', 'Garrison HQ', sub='HQ', hq=True)
unit((22.6, 18.6), 'inf', 'X', 'Def Group A', hq=True)
unit((19.6, 15.0), 'inf', 'II', 'A/1')
unit((28.2, 19.8), 'inf', 'II', 'A/2')
unit((29.6, 22.6), 'tank', 'I', 'A tank coy')
unit((39.2, 35.6), 'inf', 'X', 'Def Group B', hq=True)
unit((43.2, 39.8), 'inf', 'II', 'B/1')
unit((33.6, 45.8), 'inf', 'II', 'B/2')
unit((36.4, 41.6), 'tank', 'I', 'B tank coy')
unit((23.0, 27.8), 'res', 'X', 'Def Group C (reserve)', hq=True)
unit((20.6, 30.6), 'res', 'II', 'C/1')
unit((29.2, 26.0), 'res', 'II', 'C/2')
unit((33.4, 22.2), 'spg', 'II', 'SPG Bn')
unit((18.0, 22.4), 'at', 'II', 'AT Bn')
unit((29.8, 35.4), 'ag', 'II', 'Aslt Gun Bn')
unit((26.4, 17.2), 'coast', 'II', 'Coastal Bn 1')
unit((37.8, 44.8), 'coast', 'II', 'Coastal Bn 2')
unit((35.6, 29.6), 'aa', 'X', 'AA Defence HQ', hq=True)
unit((30.0, 32.4), 'aa', 'II', 'AA Arty Bn 1')
unit((25.4, 44.4), 'aa', 'II', 'AA Arty Bn 2')
unit((21.2, 42.4), 'aa', 'II', 'AA Arty Bn 3')
unit((26.0, 24.8), 'aar', 'II', 'AA Rocket Bn 1')
unit((33.8, 40.0), 'aar', 'II', 'AA Rocket Bn 2')
unit((36.0, 32.2), 'txt', 'II', 'Bofors Bn', sub='40')
unit((26.2, 34.0), 'txt', 'X', 'Island Support', sub='SPT', hq=True)
unit((13.2, 36.8), 'txt', 'II', 'Oil & Gas Security', sub='SEC')
unit((17.0, 45.6), 'txt', 'I', 'Supply flights / recon', sub='AVN')
unit((22.4, 36.4), 'txt', 'II', 'Engineer Bn', sub='E')
unit((31.6, 28.2), 'txt', 'II', 'Signal Bn', sub='SIG')
pk = peak_pos['Piekberg'][0]
unit((pk[0] - 2.2, pk[1] + 0.2), 'txt', 'II', 'EW Bn', sub='EW')
unit((24.0, 40.0), 'txt', 'X', 'Mil. Admin', sub='ADM', hq=True)
unit((37.4, 27.2), 'txt', 'II', 'Traffic Control', sub='TC')

# ---------------- composite map ----------------
ovs = ov.resize((MW, MW), Image.LANCZOS)
mapimg = mapimg.convert('RGBA')
mapimg.alpha_composite(ovs)
canvas.paste(mapimg.convert('RGB'), (ML, MT))
cd = ImageDraw.Draw(canvas)

# grid (5 km) and border
GC = (40, 40, 40)
cols = 'ABCDEFGHIJ'
for i in range(11):
    gxp = ML + i * 5 * PX
    gyp = MT + i * 5 * PX
    cd.line([(gxp, MT), (gxp, MT + MW)], fill=(60, 60, 60), width=1)
    cd.line([(ML, gyp), (ML + MW, gyp)], fill=(60, 60, 60), width=1)
for i in range(10):
    cxp = ML + (i + 0.5) * 5 * PX
    cyp = MT + (i + 0.5) * 5 * PX
    for yy in (MT - 22, MT + MW + 22):
        cd.text((cxp, yy), cols[i], font=font(FB, 26), fill=GC, anchor='mm')
    for xx in (ML - 24, ML + MW + 24):
        cd.text((xx, cyp), str(i + 1), font=font(FB, 26), fill=GC, anchor='mm')
cd.rectangle([ML - 1, MT - 1, ML + MW, MT + MW], outline=(20, 20, 20), width=4)
cd.rectangle([ML - 46, MT - 46, ML + MW + 45, MT + MW + 45], outline=(20, 20, 20), width=2)

# title band
cd.text((ML - 46, 22), 'ISLE RÜGEN', font=font(FSB, 72), fill=(20, 24, 32), anchor='la')
cd.text((ML + 560, 40), 'Koingrad  ·  1st Infantry Corps, southern coast  ·  Isle Rügen Garrison (XX)',
        font=font(FC, 34), fill=(40, 40, 40), anchor='la')
cd.text((ML + 560, 82), 'Military topographic map, situation 1 January 1800  ·  Grid squares 5 km  ·  1 km = 50 px',
        font=font(FCI, 28), fill=(70, 70, 70), anchor='la')

# scale bar and north arrow (bottom-left of map)
sx0, sy0 = ML + 40, MT + MW - 70
cd.rectangle([sx0 - 14, sy0 - 46, sx0 + 10 * PX + 40, sy0 + 34], fill=(250, 248, 240), outline=(40, 40, 40))
for k in range(10):
    cd.rectangle([sx0 + k * PX, sy0, sx0 + (k + 1) * PX, sy0 + 12], fill=(20, 20, 20) if k % 2 == 0 else 'white',
                 outline=(20, 20, 20))
for k in (0, 2, 4, 6, 8, 10):
    cd.text((sx0 + k * PX, sy0 - 6), str(k), font=font(FB, 20), fill=(20, 20, 20), anchor='md')
cd.text((sx0 + 10 * PX + 12, sy0 + 6), 'km', font=font(FB, 20), fill=(20, 20, 20), anchor='lm')
cd.text((sx0 + 5 * PX, sy0 + 26), '1 km = 50 px  ·  1 nautical mile = 1.85 km', font=font(FC, 18), fill=(40, 40, 40),
        anchor='mm')
nx, ny = ML + MW - 80, MT + 110
cd.polygon([(nx, ny - 70), (nx - 26, ny + 20), (nx, ny), (nx + 26, ny + 20)], fill=(20, 20, 20))
cd.polygon([(nx, ny - 70), (nx, ny), (nx + 26, ny + 20)], fill=(120, 120, 120))
cd.text((nx, ny + 46), 'N', font=font(FSB, 40), fill=(20, 20, 20), anchor='mm')

# ---------------- legend panel ----------------
PW, PH = W - PANEL_X - 20, MT + MW + 45 - (MT - 46)
PY0 = MT - 46
pan = Image.new('RGBA', (PW * SS, PH * SS), (250, 247, 236, 255))
d = ImageDraw.Draw(pan)
P = lambda p: (p[0] * SS, p[1] * SS)          # panel pixels from here on
d.rectangle([0, 0, PW * SS - 1, PH * SS - 1], outline=(20, 20, 20), width=2 * SS)


def hdr(y, s_):
    d.text((24 * SS, y * SS), s_, font=font(FSB, 30 * SS), fill=(20, 24, 32), anchor='ls')
    d.line([(24 * SS, (y + 8) * SS), ((PW - 24) * SS, (y + 8) * SS)], fill=(20, 24, 32), width=2 * SS)


def lab(x, y, s_, f=None, fill=(30, 30, 30)):
    d.text((x * SS, y * SS), s_, font=f or font(FC, 21 * SS), fill=fill, anchor='lm')


hdr(48, 'KEY')
C1, C2, LX = 30, 500, 78
rows1 = []
y0 = 84
RH = 38


def sw_line(x, y, cas, w1, fil, w2, dash=None):
    line([(x, y), (x + 40, y)], cas, w1)
    if fil:
        line([(x, y), (x + 40, y)], fil, w2, dash=dash)


items_left = [
    ('city', 'City (City Rügen)'), ('town', 'Town'), ('village', 'Village'), ('built', 'Built-up area'),
    ('E', 'E3 trunk road'), ('main', 'Main road'), ('minor', 'Minor road'), ('rail', 'Railway'),
    ('ferry', 'Train ferry route'), ('river', 'Stream / river'), ('forest', 'Forest'), ('marsh', 'Marsh'),
    ('c20', 'Contour 20 m (100 m bold)'), ('depth', 'Depth contour 5/10/20/50/100 m'),
    ('peak', 'Spot height (m)'), ('beach', 'Beach sector (code + name)'), ('air', 'Airfield and runway'),
    ('port', 'Harbour / pier'),
]
items_right = [
    ('u_inf', 'Infantry (R = reservist)'), ('u_tank', 'Tank company'), ('u_spg', 'SPG / assault gun'),
    ('u_at', 'Anti-tank (76 mm)'), ('u_coast', 'Coastal artillery'), ('u_aa', 'AA artillery (KN-15)'),
    ('u_aar', 'AA rockets (KAA-762)'), ('u_hq', 'HQ (II bn, X bde, XX div, XXX corps)'),
    ('bty', 'Fixed coastal battery'), ('tur', 'Dug-in T-45 turrets (100 mm)'), ('rad', 'SCR-584 radar'),
    ('chain', 'Chain early-warning station'), ('ring', '356 mm range, 38 km'), ('well', 'Oil well'),
    ('gas', 'Gas well'), ('plat', 'Offshore platform'), ('pipe', 'Pipeline'), ('depot', 'Depot / hospital'),
]


def swatch(kind, x, y):
    if kind == 'city':
        d.rectangle([(x + 11) * SS, (y - 9) * SS, (x + 29) * SS, (y + 9) * SS], fill='black')
        d.rectangle([(x + 16) * SS, (y - 4) * SS, (x + 24) * SS, (y + 4) * SS], fill='white')
    elif kind in ('town', 'village'):
        r = 7 if kind == 'town' else 5
        d.ellipse([(x + 20 - r) * SS, (y - r) * SS, (x + 20 + r) * SS, (y + r) * SS],
                  fill='black' if kind == 'town' else 'white', outline='black', width=2 * SS)
    elif kind == 'built':
        d.rectangle([x * SS, (y - 12) * SS, (x + 40) * SS, (y + 12) * SS], fill=(226, 196, 186))
        for k in range(0, 40, 6):
            d.line([((x + k) * SS, (y - 12) * SS), ((x + k) * SS, (y + 12) * SS)], fill=(196, 150, 140), width=SS)
    elif kind in STY:
        sw_line(x, y, STY[kind][0], STY[kind][1], STY[kind][2], STY[kind][3])
    elif kind == 'rail':
        sw_line(x, y, (20, 20, 20), 4, (255, 255, 255), 2, dash=(9, 9))
    elif kind == 'ferry':
        line([(x, y), (x + 40, y)], (40, 60, 120), 2.5, dash=(14, 8))
    elif kind == 'river':
        line([(x, y + 4), (x + 14, y - 3), (x + 26, y + 3), (x + 40, y - 4)], (60, 120, 190), 3)
    elif kind in ('forest', 'marsh'):
        col = (120, 160, 100) if kind == 'forest' else (190, 215, 195)
        d.rectangle([x * SS, (y - 12) * SS, (x + 40) * SS, (y + 12) * SS], fill=col, outline=(90, 90, 90))
        if kind == 'marsh':
            for k in range(4):
                d.line([((x + 4 + k * 9) * SS, (y - 4 + (k % 2) * 8) * SS), ((x + 10 + k * 9) * SS, (y - 4 + (k % 2) * 8) * SS)],
                       fill=(80, 120, 120), width=2 * SS)
    elif kind == 'c20':
        line([(x, y - 5), (x + 40, y - 5)], (180, 130, 90), 1.2)
        line([(x, y + 5), (x + 40, y + 5)], (150, 100, 60), 2.5)
    elif kind == 'depth':
        d.rectangle([x * SS, (y - 12) * SS, (x + 40) * SS, (y + 12) * SS], fill=(150, 194, 222))
        line([(x, y), (x + 40, y)], (60, 110, 160), 1.2)
    elif kind == 'peak':
        d.polygon([((x + 20) * SS, (y - 9) * SS), ((x + 12) * SS, (y + 6) * SS), ((x + 28) * SS, (y + 6) * SS)],
                  fill=(90, 50, 20))
    elif kind == 'beach':
        for k in range(0, 41, 5):
            d.ellipse([(x + k - 5) * SS, (y - 5) * SS, (x + k + 5) * SS, (y + 5) * SS], fill=(240, 150, 20))
    elif kind == 'air':
        line([(x, y), (x + 40, y)], (60, 60, 60), 7)
        d.text(((x + 20) * SS, y * SS), '✈', font=font(FR, 26 * SS), fill=(20, 40, 90), anchor='mm',
               stroke_width=2 * SS, stroke_fill='white')
    elif kind == 'port':
        d.text(((x + 20) * SS, y * SS), '⚓', font=font(FR, 28 * SS), fill=(20, 40, 110), anchor='mm')
    elif kind.startswith('u_'):
        k = kind[2:]
        mp = {'inf': ('res', None), 'tank': ('tank', None), 'spg': ('spg', None), 'at': ('at', None),
              'coast': ('coast', None), 'aa': ('aa', None), 'aar': ('aar', None), 'hq': ('txt', 'HQ')}[k]
        unit((x + 20, y - 2), mp[0], None, None, sub=mp[1], hq=(k == 'hq'))
    elif kind == 'bty':
        r = 8
        d.ellipse([(x + 12 - r) * SS, (y - r) * SS, (x + 12 + r) * SS, (y + r) * SS], fill=(150, 20, 20), outline='black',
                  width=2 * SS)
        d.line([((x + 12) * SS, y * SS), ((x + 40) * SS, (y - 10) * SS)], fill='black', width=4 * SS)
    elif kind == 'tur':
        for i in range(3):
            cx = x + 8 + i * 12
            d.rectangle([(cx - 5) * SS, (y - 5) * SS, (cx + 5) * SS, (y + 5) * SS], fill=(60, 60, 60), outline='black')
            d.line([(cx * SS, y * SS), (cx * SS, (y - 13) * SS)], fill='black', width=2 * SS)
    elif kind in ('rad', 'chain'):
        radar((x + 20, y + 10), '', chain=(kind == 'chain'))
    elif kind == 'ring':
        for k in range(0, 40, 10):
            line([(x + k, y), (x + k + 6, y)], (170, 20, 20), 3)
    elif kind in ('well', 'gas'):
        oil_well((x + 20, y), kind == 'gas')
    elif kind == 'plat':
        r = 8
        cx = x + 20
        d.rectangle([(cx - r) * SS, (y - r) * SS, (cx + r) * SS, (y + r) * SS], fill='white', outline='black', width=2 * SS)
        d.line([((cx - r) * SS, (y - r) * SS), ((cx + r) * SS, (y + r) * SS)], fill='black', width=2 * SS)
        d.line([((cx - r) * SS, (y + r) * SS), ((cx + r) * SS, (y - r) * SS)], fill='black', width=2 * SS)
    elif kind == 'pipe':
        line([(x, y), (x + 40, y)], (90, 40, 40), 2.2, dash=(7, 5))
    elif kind == 'depot':
        r = 13
        cx = x + 12
        d.polygon([(cx * SS, (y - r) * SS), ((cx - r) * SS, (y + r * .7) * SS), ((cx + r) * SS, (y + r * .7) * SS)],
                  fill=(200, 120, 20), outline='black')
        hx_ = x + 36
        d.rectangle([(hx_ - 9) * SS, (y - 9) * SS, (hx_ + 9) * SS, (y + 9) * SS], fill='white', outline=(200, 0, 0),
                    width=2 * SS)
        d.rectangle([(hx_ - 2.5) * SS, (y - 6) * SS, (hx_ + 2.5) * SS, (y + 6) * SS], fill=(220, 0, 0))
        d.rectangle([(hx_ - 6) * SS, (y - 2.5) * SS, (hx_ + 6) * SS, (y + 2.5) * SS], fill=(220, 0, 0))


for i, (k, s_) in enumerate(items_left):
    y = y0 + i * RH
    swatch(k, C1, y)
    lab(C1 + 56, y, s_)
for i, (k, s_) in enumerate(items_right):
    y = y0 + i * RH
    swatch(k, C2, y)
    lab(C2 + 56, y, s_)
yk = y0 + len(items_left) * RH + 10


def grid_ref(p):
    return f"{'ABCDEFGHIJ'[int((p[0] - 4) // 5)]}{int((p[1] - 4) // 5) + 1}"


hdr(yk + 40, 'WHERE THINGS ARE  (grid square)')
TBL = [
    ('Garrison HQ, 1st Corps HQ, Mil. Admin, hospital', TP['City Rügen']),
    ('Def Group A (north coast): A/1, A/2, tank coy', (22.6, 18.6)),
    ('Def Group B (east and south-east): B/1, B/2, tank coy', (39.2, 35.6)),
    ('Def Group C, reservists (central reserve, Bergen)', (23.0, 27.8)),
    ('Coastal Bn 1: CB1/1-3, 18 T-45 turrets, north coast', (26.4, 17.2)),
    ('Coastal Bn 2: CB2/1-3, 18 T-45 turrets, east and south', (37.8, 44.8)),
    ('Battery North, 2 × 356 mm (in action ~Turn 25)', BN),
    ('Battery South-East, 2 × 356 mm (~Turn 29)', BSE),
    ('Island Artillery: SPG Bn, AT Bn, Assault Gun Bn', (33.4, 22.2)),
    ('AA Defence HQ, Bofors Bn, AA Arty Bn 1 (air station)', (35.6, 29.6)),
    ('Rügen Naval Air Station: J23AS sqn, JB6/JB6B det.', AIRFIELDS[0][1]),
    ('Garz Airfield: 18 R4D-8, 8 J18B, 6 H-5', AIRFIELDS[1][1]),
    ('Naval Harbour: 9 Ineboulet MTBs, Coast Guard', (26.2, 46.4)),
    ('Ageir Pier (Belkan liner calls)', (28.9, 48.6)),
    ('Chain early-warning main station, Königsstuhl', kp_),
    ('Ammunition depot (Granitz forest)', (40.2, 40.8)),
    ('Gingst oil field, Oil & Gas Security Bn', (14.2, 33.0)),
    ('Western Shallows offshore field', (7.8, 47.0)),
    ('Oil terminal, tank farm, fuel depot', terminal),
    ('Train ferry port (Sassnitz)', TP['Sassnitz']),
]
ty = yk + 76
for s_, p in TBL:
    d.text((30 * SS, ty * SS), grid_ref(p), font=font(FB, 20 * SS), fill=(120, 20, 20), anchor='lm')
    lab(86, ty, s_, font(FC, 21 * SS))
    ty += 31
ty += 6
lab(30, ty, 'Beaches: ' + ', '.join(f"{c} {grid_ref(((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2))}" for c, n_, a, b_, _ in BEACHES),
    font(FCB, 21 * SS), fill=(120, 60, 0))
ty += 30

hdr(ty + 44, 'NOTES')
NOTES = [
    'Coastline traced from the Koingrad cities map (about 1,100 km² of land).',
    'From the game record: City Rügen, Binz, E3, the garrison OOB (about 12,150),',
    '356 mm batteries North and South-East, T-45 turrets, 15 cm and 10.5 cm guns,',
    'SCR-584s, KAA-762s, the air units, MTBs, oil and gas, the Belkan liner calls,',
    'and the SS99 landing on the north coast.',
    'Invented by the mediator (players may change them): every other town and name,',
    'terrain, forests, rivers, the bay and lagoon, roads and railway, beach codes,',
    'airfield sites, unit positions, depots, the oil and gas field layout, the ferry,',
    'and the split of the 15 cm and 10.5 cm guns (4 + 4 each on Rügen).',
]
ny_ = ty + 80
for s_ in NOTES:
    lab(30, ny_, s_, font(FC, 20 * SS))
    ny_ += 28

# locator inset from the Koingrad map
loc = Image.open('/mnt/project-files/world/koingrad-cities-map.png').convert('RGB').crop((60, 960, 760, 1410))
IW = PW - 60
loc = loc.resize((IW * SS, int(loc.height * IW / loc.width) * SS), Image.LANCZOS)
ly = PH - loc.height // SS - 26
hdr(ly - 14, 'LOCATION')
pan.paste(loc, (30 * SS, ly * SS))
sc = IW / 700
fx0 = (250 + 45 + 4 / 0.405 - 60) * sc + 30
fy0 = (1120 + 55 + 4 / 0.405 - 960) * sc + ly
fw = (50 / 0.405) * sc
d.rectangle([fx0 * SS, fy0 * SS, (fx0 + fw) * SS, (fy0 + fw) * SS], outline=(230, 30, 30), width=4 * SS)
d.rectangle([30 * SS, ly * SS, (30 + IW) * SS, (ly + loc.height // SS) * SS], outline=(20, 20, 20), width=2 * SS)
d.text(((fx0 + fw + 8) * SS, (fy0 + 10) * SS), 'this map', font=font(FB, 20 * SS), fill=(230, 30, 30), anchor='lt',
       stroke_width=3 * SS, stroke_fill='white')
pan = pan.resize((PW, PH), Image.LANCZOS)
canvas.paste(pan.convert('RGB'), (PANEL_X, PY0))

canvas.save(OUT)
np.save('/tmp/rg/peaks.npy', np.array([(k, v[0][0], v[0][1], v[1]) for k, v in peak_pos.items()], dtype=object),
        allow_pickle=True)
print('saved', OUT, canvas.size, {k: v for k, v in peak_pos.items()})
