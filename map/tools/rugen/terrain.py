"""Isle Rugen terrain model: land mask, elevation, depth. Saves terrain.npz.
Coastline traced from world/koingrad-cities-map.png (1 px there = 0.405 km).
Output grid: 20 m per pixel."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd

SRC = '/mnt/project-files/world/koingrad-cities-map.png'
CX0, CY0 = 250, 1120           # crop origin on the Koingrad map
FX0, FY0, FW = 45, 55, 145     # frame inside the crop (crop px)
S = 20.25                      # output px per crop px (0.405 km / 20 m)
N = int(FW * S)                # 2936
rng = np.random.default_rng(1800)


def fractal(shape, cells, octaves, seed, persistence=0.5):
    r = np.random.default_rng(seed)
    out = np.zeros(shape, np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = cells * 2 ** o
        g = r.standard_normal((c + 3, c + 3)).astype(np.float32)
        z = nd.zoom(g, (shape[0] / c, shape[1] / c), order=3)[:shape[0], :shape[1]]
        out += amp * z
        tot += amp
        amp *= persistence
    return out / tot


def crop_to_px(x, y):
    return (x - FX0) * S, (y - FY0) * S


def gauss_bump(X, Y, cx, cy, sx, sy, a):
    return a * np.exp(-(((X - cx) / sx) ** 2 + ((Y - cy) / sy) ** 2))


def build():
    im = np.array(Image.open(SRC).convert('RGB')).astype(int)
    c = im[CY0:CY0 + 230, CX0:CX0 + 230]
    water = np.abs(c - [83, 104, 135]).sum(2) < 20
    red = (c[..., 0] > 150) & (c[..., 1] < 120)
    idx = nd.distance_transform_edt(red, return_indices=True)[1]
    water = water[idx[0], idx[1]]
    land = ~water
    lab, n = nd.label(land)
    sizes = nd.sum(land, lab, range(1, n + 1))
    land = np.isin(lab, 1 + np.where(sizes > 200)[0])
    # signed distance in crop px (positive on land), coast at the border's centre
    sd = nd.distance_transform_edt(land) - nd.distance_transform_edt(~land) - 6.5
    sd = sd[FY0:FY0 + FW, FX0:FX0 + FW]
    sd = nd.gaussian_filter(sd, 1.2)
    sdh = nd.zoom(sd, S, order=3)[:N, :N] * 0.405  # km
    Y, X = np.mgrid[0:N, 0:N].astype(np.float32)

    # --- deliberate coastal features (km offsets to the signed distance) ---
    f = sdh.copy()
    from skimage.draw import line as skline

    def carve(f, pts, radii):
        for (a, b), r in zip(zip(pts[:-1], pts[1:]), radii):
            m = np.zeros((N, N), bool)
            (x0, y0), (x1, y1) = crop_to_px(*a), crop_to_px(*b)
            rr, cc = skline(int(y0), int(x0), int(y1), int(x1))
            ok = (rr >= 0) & (rr < N) & (cc >= 0) & (cc < N)
            m[rr[ok], cc[ok]] = True
            dt = nd.distance_transform_edt(~m) * 0.02
            f = np.minimum(f, dt - r)
        return f

    # harbour bay reaching north towards City Rugen (Rugen Bay)
    f = carve(f, [(117, 196), (113, 184), (115, 174), (112, 166)], [1.6, 1.0, 0.65])
    # Wiek lagoon (north-west), joined to the west coast by a narrow channel
    lx, ly = crop_to_px(80, 108)
    ell = np.sqrt(((X - lx) / 190) ** 2 + ((Y - ly) / 120) ** 2)
    f = np.minimum(f, (ell - 1) * 2.5)
    f = carve(f, [(74, 107), (63, 103)], [0.4])
    # small bays on the north coast (landing beaches) and the east coast
    for (cx, cy, sx, sy, a) in [(100, 70, 260, 120, 0.9), (122, 76, 200, 110, 0.8),
                                (160, 150, 160, 260, 0.9), (63, 140, 150, 260, 0.8)]:
        px, py = crop_to_px(cx, cy)
        f -= gauss_bump(X, Y, px, py, sx, sy, a)
    # Jasmund-like headland pushing north-east (chalk cliffs)
    hx, hy = crop_to_px(152, 100)
    f += gauss_bump(X, Y, hx, hy, 300, 260, 1.1)

    n1 = fractal((N, N), 6, 7, 11)
    n2 = fractal((N, N), 24, 5, 12)
    n3 = fractal((N, N), 70, 3, 13)
    coast_noise = 0.9 * n1 + 0.4 * n2 + 0.18 * n3
    f = f + coast_noise
    land = f > 0
    lab, n = nd.label(land)
    sizes = nd.sum(land, lab, range(1, n + 1))
    land = np.isin(lab, 1 + np.where(sizes > 400)[0])
    # fill tiny lakes, but keep the lagoon
    holes = nd.binary_fill_holes(land) & ~land
    hl, hn = nd.label(holes)
    hs = nd.sum(holes, hl, range(1, hn + 1))
    land |= np.isin(hl, 1 + np.where(hs < 3000)[0])

    dist_in = nd.distance_transform_edt(land) * 0.02    # km
    dist_out = nd.distance_transform_edt(~land) * 0.02

    # --- elevation (m) ---
    e = 18 * np.sqrt(np.clip(dist_in, 0, None))
    e += 30 * fractal((N, N), 5, 6, 21) + 12 * fractal((N, N), 20, 4, 22)
    hills = [((150, 100), 420, 360, 120),   # Stubnitz chalk plateau (NE)
             ((104, 112), 520, 300, 70),    # Rugen Hills (centre-north)
             ((150, 150), 300, 260, 75),    # Granitz (east)
             ((88, 150), 380, 260, 35)]     # western ridge
    for (cx, cy), sx, sy, a in hills:
        px, py = crop_to_px(cx, cy)
        e += gauss_bump(X, Y, px, py, sx, sy, a)
    # lowlands: west (oil country) and the bay shore
    px, py = crop_to_px(70, 125)
    e -= gauss_bump(X, Y, px, py, 420, 500, 18)
    e = np.where(land, np.clip(e, 1, None), 0)
    # cliffs: steepen the NE coast
    cliff_zone = gauss_bump(X, Y, hx, hy, 420, 360, 1.0)
    e = np.where(land, e + cliff_zone * 60 * np.clip(dist_in / 0.15, 0, 1), e)
    e = nd.gaussian_filter(e, 1.5) * land + 0.0

    # --- depth (m, positive downwards) ---
    d = 4 + 9 * dist_out + 6 * fractal((N, N), 8, 5, 31)
    ox, oy = crop_to_px(58, 178)       # western shallows (offshore oil)
    d -= gauss_bump(X, Y, ox, oy, 700, 600, 14)
    d += gauss_bump(X, Y, *crop_to_px(140, 200), 900, 500, 25)  # deep water SE
    d = np.where(land, 0, np.clip(d, 1, None))
    np.savez_compressed('/tmp/rg/terrain.npz', land=land, elev=e.astype(np.float32),
                        depth=d.astype(np.float32), dist_in=dist_in.astype(np.float32),
                        dist_out=dist_out.astype(np.float32))
    return land, e, d


if __name__ == '__main__':
    land, e, d = build()
    print(land.shape, land.mean(), e.max(), d.max(), (land.sum() * 0.0004), 'km2 land')
    v = np.zeros(land.shape + (3,), np.uint8)
    v[~land] = (90, 120, 160)
    v[land] = np.stack([np.clip(80 + e[land], 0, 255)] * 3, 1).astype(np.uint8)
    Image.fromarray(v).resize((900, 900)).save('/tmp/rg/prev.png')
