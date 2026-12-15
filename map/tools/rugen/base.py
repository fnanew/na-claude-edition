"""Raster base for the Isle Rugen map: relief, land cover, contours, rivers, built-up
areas, runways. Reads terrain.npz, writes base.npz (rgb + helper masks)."""
import math
import numpy as np
from scipy import ndimage as nd
from skimage.graph import MCP_Geometric
from sites import TOWNS, TOWN_R, AIRFIELDS, RIVERS
from terrain import fractal

PX = 50.0  # px per km
t = np.load('/tmp/rg/terrain.npz')
land, e, depth = t['land'], t['elev'].copy(), t['depth']
dist_in, dist_out = t['dist_in'], t['dist_out']
N = land.shape[0]
Y, X = np.mgrid[0:N, 0:N].astype(np.float32)


def kp(p):
    return p[0] * PX, p[1] * PX


# ---- runways: flatten the ground under them ----
runway_mask = np.zeros_like(land)
apron_mask = np.zeros_like(land)
for name, c, rws, _ in AIRFIELDS:
    cx, cy = kp(c)
    for L, brg in rws:
        a = math.radians(brg)
        ux, uy = math.sin(a), -math.cos(a)
        along = (X - cx) * ux + (Y - cy) * uy
        across = -(X - cx) * uy + (Y - cy) * ux
        runway_mask |= (np.abs(along) < L * PX / 2) & (np.abs(across) < 1.1)
    apron_mask |= ((X - cx) ** 2 + (Y - cy) ** 2) < (1.3 * PX) ** 2
apron_mask &= land
for name, c, rws, _ in AIRFIELDS:
    cx, cy = kp(c)
    m = ((X - cx) ** 2 + (Y - cy) ** 2) < (1.6 * PX) ** 2
    lvl = float(np.median(e[m & land]))
    w = np.clip(1 - (np.sqrt((X - cx) ** 2 + (Y - cy) ** 2) - 1.2 * PX) / (0.8 * PX), 0, 1)
    e = np.where(land, e * (1 - w) + lvl * w, e)

# ---- towns (built-up) ----
bn = fractal((N, N), 40, 3, 41)
built = np.zeros_like(land)
town_core = {}
for name, p, kind, side, src in TOWNS:
    cx, cy = kp(p)
    r = TOWN_R[kind] * PX
    d = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
    built |= (d < r * (1 + 0.45 * bn)) & land
built = nd.binary_opening(built, iterations=2)

# ---- land cover ----
fn = fractal((N, N), 10, 6, 51) + 0.4 * fractal((N, N), 40, 3, 52)
forest_bias = np.zeros((N, N), np.float32)
for (cx, cy), sx, sy, a in [((40.6, 21.0), 4.5, 3.6, 1.6), ((40.4, 38.6), 3.4, 3.0, 1.5),
                            ((22.0, 23.5), 4.0, 2.8, 1.0), ((17.0, 38.0), 3.5, 2.5, 0.8)]:
    forest_bias += a * np.exp(-(((X / PX - cx) / sx) ** 2 + ((Y / PX - cy) / sy) ** 2))
forest = (fn + forest_bias + 0.004 * e > 0.95) & land & ~built & ~apron_mask & (dist_in > 0.08)
marsh = (e < 9) & land & (fractal((N, N), 16, 4, 61) > 0.05) & ~built & ~forest & (dist_in < 2.5)
# cliffs on the Stubnitz coast
cx, cy = kp((43.0, 19.5))
cliffzone = (((X - cx) / (6.5 * PX)) ** 2 + ((Y - cy) / (4.6 * PX)) ** 2) < 1

# ---- hypsometric land colour ----
stops = [(0, (198, 214, 160)), (25, (214, 222, 166)), (60, (226, 220, 170)),
         (100, (222, 202, 152)), (140, (206, 180, 136)), (200, (190, 160, 120))]


def ramp(v, stops):
    out = np.zeros(v.shape + (3,), np.float32)
    for (a, ca), (b, cb) in zip(stops[:-1], stops[1:]):
        m = (v >= a) & (v < b)
        f = ((v[m] - a) / (b - a))[:, None]
        out[m] = np.array(ca) * (1 - f) + np.array(cb) * f
    out[v >= stops[-1][0]] = stops[-1][1]
    out[v < stops[0][0]] = stops[0][1]
    return out


rgb = ramp(e, stops)
# farm parcels: rotated grid with random tone per field
th = 0.6 * fractal((N, N), 3, 2, 71)
u = (X * np.cos(th) + Y * np.sin(th)) / 34.0
v = (-X * np.sin(th) + Y * np.cos(th)) / 22.0
cell = (np.floor(u).astype(np.int64) * 73856093) ^ (np.floor(v).astype(np.int64) * 19349663)
tone = ((cell % 1000) / 1000.0 - 0.5).astype(np.float32)
farm_tint = np.stack([1 + 0.10 * tone, 1 + 0.08 * tone, 1 - 0.05 * tone], -1)
rgb *= farm_tint
# field edges (hedgerows)
# forest
fcol = np.array([120, 160, 100], np.float32)
spk = fractal((N, N), 300, 1, 81)
rgb[forest] = fcol * (1 + 0.10 * spk[forest, None])
# marsh
rgb[marsh] = rgb[marsh] * 0.5 + np.array([170, 200, 185]) * 0.5
mline = marsh & ((Y.astype(int) % 9) == 0) & ((X.astype(int) // 5 + Y.astype(int) // 9) % 3 == 0)
rgb[mline] = (80, 120, 120)
# beaches: sand fringe, wider on low ground
sand = land & (dist_in < 0.07 + 0.06 * (e < 8)) & ~cliffzone & ~built
rgb[sand] = (238, 226, 180)
# built-up
rgb[built] = (226, 196, 186)
blocks = built & (((X.astype(int) % 11) < 1) | ((Y.astype(int) % 9) < 1))
rgb[blocks] = (196, 150, 140)
# airfield grass

# ---- hillshade ----
ez = nd.gaussian_filter(e, 1.0) * 6.0
gy, gx = np.gradient(ez)
az, alt = math.radians(315), math.radians(40)
slope = np.arctan(np.hypot(gx, gy) / 20.0 * 3)
aspect = np.arctan2(-gx, gy)
hs = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
hs = np.clip(hs, 0, 1)
shade = 0.62 + 0.55 * (hs - np.sin(alt))
rgb[land] *= np.clip(shade[land], 0.55, 1.25)[:, None]

# ---- sea ----
sea_stops = [(0, (190, 222, 236)), (5, (170, 208, 228)), (10, (150, 194, 222)),
             (20, (128, 176, 212)), (50, (104, 154, 198)), (120, (86, 134, 184)), (220, (74, 118, 170))]
sea = ramp(depth, sea_stops)
rgb[~land] = sea[~land]

# ---- contours ----
def contour(field, levels, mask):
    out = np.zeros_like(mask)
    for lv in levels:
        b = field >= lv
        edgeb = b ^ nd.binary_erosion(b)
        out |= edgeb & mask
    return out

ec = nd.gaussian_filter(e, 2.0)
c20 = contour(ec, range(20, 200, 20), land & ~built)
c100 = contour(ec, [100], land & ~built)
rgb[c20] = rgb[c20] * 0.55 + np.array([150, 100, 60]) * 0.45
rgb[nd.binary_dilation(c100)] = (150, 100, 60)
dc = nd.gaussian_filter(depth, 2.0)
d5 = contour(dc, [5, 10, 20, 50, 100], ~land & (dist_out > 0.05))
rgb[d5] = rgb[d5] * 0.5 + np.array([60, 110, 160]) * 0.5
# coastline
coast = land ^ nd.binary_erosion(land)
coast = nd.binary_dilation(coast)
rgb[coast] = (40, 60, 80)
# cliff hachures on the Stubnitz coast
ch = cliffzone & land & (dist_in < 0.16) & (dist_in > 0.03) & (((X + Y).astype(int) % 7) < 2)
rgb[ch] = (110, 70, 40)

# ---- rivers: priority-flood fill, D8 flow accumulation ----
import heapq
s = 4
es = (nd.gaussian_filter(e, 2) + 4.0 * fractal((N, N), 30, 3, 91))[::s, ::s].astype(np.float64)
ls = land[::s, ::s]
n = es.shape[0]
filled = np.where(ls, np.inf, es)
done = ~ls.copy()
heap = []
seed = ls & nd.binary_dilation(~ls)
for yy, xx in zip(*np.nonzero(seed)):
    filled[yy, xx] = es[yy, xx]
    done[yy, xx] = True
    heapq.heappush(heap, (es[yy, xx], yy, xx))
nb = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
rec = np.full((n, n, 2), -1, np.int32)
while heap:
    h, yy, xx = heapq.heappop(heap)
    for dy, dx in nb:
        y2, x2 = yy + dy, xx + dx
        if 0 <= y2 < n and 0 <= x2 < n and not done[y2, x2]:
            done[y2, x2] = True
            filled[y2, x2] = max(es[y2, x2], h + 1e-3)
            rec[y2, x2] = (yy, xx)           # drains to the cell it was reached from
            heapq.heappush(heap, (filled[y2, x2], y2, x2))
acc = np.where(ls, 1.0, 0.0)
order = np.argsort(-np.where(ls, filled, -1).ravel())
for k in order:
    yy, xx = divmod(int(k), n)
    if not ls[yy, xx]:
        break
    ry, rx = rec[yy, xx]
    if ry >= 0:
        acc[ry, rx] += acc[yy, xx]
np.save('/tmp/rg/acc.npy', acc)
np.save('/tmp/rg/rec.npy', rec)
river_paths = []
rgb[runway_mask] = (110, 110, 110)
rgb = np.clip(rgb, 0, 255).astype(np.uint8)
np.savez_compressed('/tmp/rg/base.npz', rgb=rgb, land=land, elev=e.astype(np.float32), built=built,
                    forest=forest, cliff=cliffzone, depth=depth)
np.save('/tmp/rg/rivers.npy', np.array(river_paths, dtype=object), allow_pickle=True)
print('ok', forest.mean() / land.mean(), marsh.mean() / land.mean())
