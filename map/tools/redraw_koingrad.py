"""Redraw Koingrad deployment maps for the 1800 OOB (05-koingrad-OOB-army-1800.md).
Usage: python3 redraw_koingrad.py REPO_DIR"""
import sys
from PIL import Image, ImageDraw, ImageFont

R = sys.argv[1]
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
BLACK = (0, 0, 0)
PANEL = (245, 245, 240)
TITLE = (20, 24, 32)

COL = {
    '5G': (230, 170, 20),    # 5th Guards Infantry Corps
    '3': (110, 170, 235),    # 3rd Infantry Corps
    '4TD': (120, 200, 110),  # 4th Tank Division
    '2S': (195, 150, 230),   # 2nd Specialized Infantry Corps
    '1': (245, 135, 105),    # 1st Infantry Corps
    'N': (215, 215, 215),    # Navy / MoD
}
NAMES = {
    '5G': '5th Guards Infantry Corps (southern Nuenberg border)',
    '3': '3rd Infantry Corps (northern Nuenberg border)',
    '4TD': '4th Tank Division (eastern shore, reserve)',
    '2S': '2nd Specialized Infantry Corps (Sovion border)',
    '1': '1st Infantry Corps (southern coast)',
    'N': 'Navy and Ministry of Defence units',
}


def symbol(d, cx, cy, w, h, kind, col, ech, lw=2):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    d.rectangle([x0, y0, x1, y1], fill=col, outline=BLACK, width=lw)
    if kind in ('inf', 'mtn', 'mar'):
        d.line([x0, y0, x1, y1], fill=BLACK, width=lw)
        d.line([x0, y1, x1, y0], fill=BLACK, width=lw)
    if kind == 'mtn':
        d.polygon([(cx - w * .14, y1), (cx + w * .14, y1), (cx, y1 - h * .4)], fill=BLACK)
    if kind == 'mar':
        d.line([cx - w * .12, cy + h * .25, cx + w * .12, cy + h * .25], fill=BLACK, width=lw)
        d.line([cx, cy - h * .05, cx, cy + h * .35], fill=BLACK, width=lw)
    if kind == 'tank':
        d.ellipse([x0 + w * .2, y0 + h * .25, x1 - w * .2, y1 - h * .25], outline=BLACK, width=lw)
    if kind == 'log':
        d.line([x0, cy + h * .2, x1, cy + h * .2], fill=BLACK, width=lw)
    if kind == 'air':  # air support: propeller-like double loop
        r = h * .22
        d.ellipse([cx - 2 * r, cy - r, cx, cy + r], outline=BLACK, width=lw)
        d.ellipse([cx, cy - r, cx + 2 * r, cy + r], outline=BLACK, width=lw)
    if kind == 'gar':
        d.text((cx, cy), 'G', font=fnt(int(h * .55), True), fill=BLACK, anchor='mm')
    if kind == 'sf':
        d.text((cx, cy), 'SF', font=fnt(int(h * .45), True), fill=BLACK, anchor='mm')
    if kind == 'hq':
        pass
    if ech:
        d.text((cx, y0 - 2), ech, font=fnt(max(10, int(h * .38)), True), fill=BLACK, anchor='md',
               stroke_width=2, stroke_fill='white')


def label(d, xy, s, size=13, anchor='ma'):
    d.text(xy, s, font=fnt(size, True), fill='white', anchor=anchor, stroke_width=3, stroke_fill=BLACK)


# ---------------------------------------------------------------- detail map
TOWN = {'Kalinenberg': (754, 336), 'Munkedal': (968, 160), 'Gunnarn': (1090, 197), 'Køge': (1157, 310),
        'Borås': (757, 459), 'Visby': (972, 660), 'Söderhamn': (1112, 679), 'Solna': (920, 732),
        'Malmö': (924, 832), 'Hovås': (299, 842), 'Taberg': (611, 1006), 'Fårö': (981, 1008),
        'Koingrad': (1044, 1118), 'Rønne': (832, 1174), 'Höllviken': (535, 1260), 'Helsingborg': (163, 1066),
        'Rødby': (1100, 1262), 'City Rügen': (363, 1282)}

BW, BH, GAP = 46, 30, 10
# (town, row centre, hq or None, [(kind, corps, label)])
GROUPS = [
    ('Solna', (790, 735), ('5G', '5th Guards Corps HQ'), [('tank', '5G', '1 Gds'), ('air', '5G', '2 Gds'), ('log', '5G', '3 Log')]),
    ('Visby', (905, 600), None, [('inf', '5G', '1 Gds'), ('inf', '5G', '7 Gds')]),
    ('Söderhamn', (1150, 615), None, [('inf', '5G', '5 Gds')]),
    ('Køge', (1075, 445), ('3', '3rd Corps HQ'), [('inf', '3', '2'), ('inf', '3', '8'), ('tank', '3', '2'), ('log', '3', '12 Log')]),
    ('Gunnarn', (1060, 265), None, [('inf', '3', '10'), ('mtn', '2S', '5 Mtn')]),
    ('Borås', (870, 480), None, [('air', '3', '4')]),
    ('Kalinenberg', (590, 345), ('2S', '2nd Specialized Corps HQ'), [('tank', '2S', '6')]),
    ('Munkedal', (870, 110), None, [('mtn', '2S', '4 Mtn')]),
    ('Koingrad', (1190, 1145), ('4TD', '4th Tank Division HQ'), [('inf', '4TD', '3'), ('air', '4TD', '3'), ('log', '4TD', '4 Log'), ('sf', 'N', 'SF Coy')]),
    ('Rødby', (1235, 1330), None, [('tank', '4TD', '3')]),
    ('Fårö', (1150, 960), None, [('tank', '4TD', '4')]),
    ('Malmö', (820, 880), None, [('tank', '4TD', '5')]),
    ('City Rügen', (190, 1335), ('1', '1st Corps HQ'), [('gar', '1', 'Rügen Garrison')]),
    ('Höllviken', (520, 1345), None, [('inf', '1', '15')]),
    ('Helsingborg', (90, 1160), None, [('inf', '1', '16')]),
    ('Rønne', (870, 1300), None, [('inf', '1', '21')]),
    ('Taberg', (500, 990), None, [('tank', '1', '7')]),
    ('Hovås', (400, 905), None, [('mar', 'N', 'Marine Bde')]),
]
ECH = {'sf': 'I', 'gar': 'XX'}


def draw_detail():
    img = Image.open(f'{R}/world/koingrad-cities-map.png').convert('RGB')
    d = ImageDraw.Draw(img, 'RGBA')
    for town, (cx, cy), hq, units in GROUPS:
        tx, ty = TOWN[town]
        n = len(units)
        width = n * BW + (n - 1) * GAP
        top = cy - BH / 2 - (60 if hq else 0)
        # leader line from group to town
        ax = min(max(tx, cx - width / 2), cx + width / 2)
        ay = cy - BH / 2 - 16 if ty < cy else cy + BH / 2 + 18
        if hq:
            ay = top - 18 if ty < top else cy + BH / 2 + 18
        d.line([tx, ty, ax, ay], fill=BLACK, width=3)
        d.line([tx, ty, ax, ay], fill='white', width=1)
        if hq:
            corps, name = hq
            symbol(d, cx, cy - 60, 70, 40, 'hq', COL[corps], {'4TD': 'XX'}.get(corps, 'XXX'), lw=3)
            d.text((cx, cy - 60), {'5G': '5 Gds', '3': '3', '4TD': '4 Tk', '2S': '2 Spec', '1': '1'}[corps],
                   font=fnt(14, True), fill=BLACK, anchor='mm')
            label(d, (cx + 40, cy - 60), name, 14, 'lm')
        for i, (kind, corps, lab) in enumerate(units):
            ux = cx - width / 2 + BW / 2 + i * (BW + GAP)
            symbol(d, ux, cy, BW, BH, kind, COL[corps], ECH.get(kind, 'X'))
            label(d, (ux, cy + BH / 2 + 3), lab, 12)
    # title bar
    d.rectangle([0, 0, img.width, 60], fill=TITLE)
    d.text((18, 30), 'Koingrad: Army deployment, 1 January 1800 (1800 OOB)', font=fnt(28, True), fill='white', anchor='lm')
    # legend
    x0, y0 = 20, 80
    d.rectangle([x0, y0, x0 + 520, y0 + 505], fill=PANEL, outline=BLACK, width=2)
    d.text((x0 + 12, y0 + 10), 'Key', font=fnt(16, True), fill=BLACK)
    y = y0 + 62
    for kind, s, ech in [('hq', 'Corps or division HQ (XXX corps, XX division)', 'XXX'), ('inf', 'Infantry brigade', 'X'),
                         ('tank', 'Tank brigade', 'X'), ('mtn', 'Mountain rifle brigade', 'X'),
                         ('air', 'Separate air support brigade (J23FB squadron)', 'X'), ('log', 'Logistics brigade', 'X'),
                         ('gar', 'Isle Rügen Garrison', 'XX'), ('mar', 'Marine brigade (Navy)', 'X'), ('sf', 'Special forces company', 'I')]:
        symbol(d, x0 + 40, y, 34, 20, kind, (230, 230, 230), ech, lw=2)
        d.text((x0 + 75, y), s, font=fnt(14), fill=BLACK, anchor='lm')
        y += 34
    y += 2
    for k in COL:
        d.rectangle([x0 + 24, y - 8, x0 + 56, y + 8], fill=COL[k], outline=BLACK, width=1)
        d.text((x0 + 75, y), NAMES[k], font=fnt(13), fill=BLACK, anchor='lm')
        y += 22
    img.save(f'{R}/map/deployment-1800-koingrad.png')


# ---------------------------------------------------------------- overview map
# Overview map pixels = stonksland-base-clean.png pixels shifted by (-150, -50).
OLD_BOXES = [(205, 605, 300, 672), (268, 678, 352, 745), (225, 770, 308, 845), (115, 848, 198, 918)]
# number, corps, kind, echelon, box centre, title, subtitle
OV = [
    (18, '2S', 'inf', 'XXX', (245, 640), 'Koingrad 2nd Specialized Infantry Corps', 'Kalinenberg; Sovion border, Northern Mountains'),
    (19, '3', 'inf', 'XXX', (318, 712), 'Koingrad 3rd Infantry Corps', 'Køge; northern Nuenberg border'),
    (20, '5G', 'inf', 'XXX', (262, 790), 'Koingrad 5th Guards Infantry Corps', 'Solna; southern Nuenberg border'),
    (21, '4TD', 'tank', 'XX', (318, 905), 'Koingrad 4th Tank Division', 'Koingrad; eastern shore, mobile reserve'),
    (22, '1', 'inf', 'XXX', (150, 885), 'Koingrad 1st Infantry Corps', 'City Rügen; southern coast, incl. Isle Rügen Garrison'),
]


def badge(d, x, y, n, r=12, col=(230, 170, 20)):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=BLACK, width=2)
    d.text((x, y), str(n), font=fnt(11 if n > 9 else 13, True), fill=BLACK, anchor='mm')


def draw_overview():
    base = Image.open(f'/mnt/project-files/map/stonksland-base-clean.png').convert('RGB')
    img = Image.open(f'{R}/map/deployment-1800-overview.png').convert('RGB')
    for (x0, y0, x1, y1) in OLD_BOXES:
        img.paste(base.crop((x0 + 150, y0 + 50, x1 + 150, y1 + 50)), (x0, y0))
    d = ImageDraw.Draw(img, 'RGBA')
    # restore the big Koingrad label that the old symbols overlapped
    label_f = fnt(22, True)
    d.text((195, 822), 'Koingrad', font=label_f, fill='white', anchor='mm', stroke_width=3, stroke_fill=BLACK)
    for n, corps, kind, ech, (cx, cy), _, _ in OV:
        symbol(d, cx, cy, 40, 26, kind, COL['5G'], ech)
        badge(d, cx + 28, cy + 14, n)
    # legend entries 18-22
    d.rectangle([958, 760, 1608, 922], fill=PANEL)
    y = 772
    for n, corps, kind, ech, _, title, sub in OV:
        badge(d, 980, y + 6, n)
        d.text((1002, y - 2), title, font=fnt(14, True), fill=BLACK)
        d.text((1002, y + 15), sub, font=fnt(11), fill=(70, 70, 70))
        y += 31
    # title note
    img.save(f'{R}/map/deployment-1800-overview.png')


draw_detail()
draw_overview()
