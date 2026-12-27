"""Big set pieces: town edges and the buildings of Terminus Nine."""
import math
from kit import model
from kit_mats import *
from kit_street import crate_at, fire
from meshlib import PI, Mat

BIG = dict(ao_dist=1.3, bevmin=.03)
SLATE = Mat("5f7480", .75, vary=.12, scale=1.2, wear=.4, streak=.3)
RTILE = Mat("a8583f", .85, vary=.14, scale=1.5, wear=.4, streak=.25)
ZINC = Mat("7f9396", .6, .2, vary=.1, wear=.4, streak=.4, rust=.1)
OBRICK = Mat("a3634c", .9, vary=.14, scale=2.2, wear=.4, streak=.25)
DBRICK = Mat("8a5344", .9, vary=.14, scale=2.2, wear=.4, streak=.25)
YPL = Mat("d6bd88", .92, vary=.08, scale=1, wear=.35, streak=.3)
WARM = LIT.but(color="f0a548", glow=.85)


def win(m, x, y, z, w, h, lit, frame=WHITE, ry=0.0, bars=2, sill=STONE, arch=False):
    """Window on a wall whose surface is at the local z."""
    with m.at(x, y, z, ry=ry):
        g = WARM if lit else GLASS_D
        m.box(0, 0, .02, w, h, .04, g, bev=0, nob=True)
        for s in (-1, 1):
            m.box(s * w / 2, -.02, .045, .08, h + .06, .09, frame, bev=0, nob=True)
        m.box(0, h, .045, w + .16, .1, .1, frame, bev=0, nob=True); m.box(0, -.1, .08, w + .24, .1, .18, sill, bev=0, nob=True)
        for i in range(1, bars):
            m.box(-w / 2 + w * i / bars, 0, .05, .045, h, .05, frame, bev=0, nob=True)
        m.box(0, h * .52, .05, w, .045, .05, frame, bev=0, nob=True)
        if arch:
            n = 5
            pts = [(w / 2 * math.cos(PI * i / n), w * .42 * math.sin(PI * i / n)) for i in range(n + 1)]
            m.prism(pts, .04, g, y=h + .08, z=.02, bev=0); m.tube([(a * 1.06, h + .08 + b * 1.1, .05) for a, b in pts], .055, frame, n=4)


def gable(m, w, d, y, rise, mat, over=.35, ax="x", rows=5, th=.12, wall=None):
    """Pitched roof with stepped courses; ridge along x (or z)."""
    ry = 0 if ax == "x" else PI / 2
    if ax != "x":
        w, d = d, w
    with m.at(0, y, 0, ry=ry):
        run = d / 2 + over
        a = math.atan2(rise, d / 2)
        L = run / math.cos(a)
        for s in (-1, 1):
            for r in range(rows):
                t0 = r / rows
                zc, yc = run * (1 - t0), -over * math.tan(a) + run * t0 * math.tan(a)
                with m.at(0, yc, s * zc, rx=s * (a - PI / 2) if False else 0):
                    pass
                z1 = run * (1 - (r + 1) / rows)
                y0, y1 = yc, yc + run / rows * math.tan(a)
                W = w / 2 + over
                lift = .055
                n = max(2, int(W * 2 / 1.1))
                vs, fs = [], []
                for i in range(n + 1):
                    x = -W + 2 * W * i / n
                    vs += [(x, y0 + th + lift, s * zc), (x, y1 + th, s * z1), (x, y0 + th - .02, s * zc)]
                for i in range(n):
                    q = i * 3
                    fs += [(q, q + 3, q + 4, q + 1), (q + 2, q + 5, q + 3, q)]
                if s < 0:
                    fs = [f[::-1] for f in fs]
                m.faces(vs, fs, mat if r % 2 else mat.but(color=tuple(c * .93 for c in mat.color)), soft=10)
            # barge boards and gutter
            for sx in (-1, 1):
                m.beam((sx * (w / 2 + over), -over * math.tan(a) + .02, s * run), (sx * (w / 2 + over), rise + .02, 0), .09, .2, WOOD_D.but(color="8a6b50"), bev=0)
            m.box(0, -over * math.tan(a) - .02, s * (run + .04), w + over * 2, .11, .12, STEEL_D, bev=0)
        m.box(0, rise + th - .02, 0, w + over * 2 + .04, .13, .24, mat.but(color=tuple(min(1, c * 1.15) for c in mat.color)), bev=.03)
        if wall:
            for sx in (-1, 1):
                m.prism([(-d / 2, 0), (d / 2, 0), (0, rise)] if True else [], .12, wall, x=sx * (w / 2 - .06), axis="x", bev=0, cut=1.0)


def brickwork(m, w, y0, y1, z, mat, ry=0.0, n=26, skip=()):
    """Scattered proud bricks so a big wall reads as brick from far off."""
    r = m.rng
    tones = [tuple(c * k for c in mat.color) for k in (1.16, .82, 1.3, .9)]
    with m.at(0, 0, 0, ry=ry):
        for i in range(n):
            x = round((r.random() - .5) * (w - .9) / .36) * .36
            y = y0 + round(r.random() * (y1 - y0 - .3) / .17) * .17
            if any(a < x + .2 and x - .2 < b and c < y + .15 and y < d for a, b, c, d in skip):
                continue
            for k in range(1 + i % 3):
                xx, yy = x + (k % 2) * .18 * (1 if i % 2 else -1), y + k * .17
                m.faces([(xx - .16, yy, z), (xx + .16, yy, z), (xx + .16, yy + .14, z), (xx - .16, yy + .14, z), (xx + .16, yy + .14, z - .03), (xx - .16, yy + .14, z - .03)], [(0, 1, 2, 3), (3, 2, 4, 5)], mat.but(color=tones[(i + k) % 4], vary=.03), soft=10)


def lamp(m, x, y, z, s=1.0, c=None):
    m.lathe(x, y, z, [(.05 * s, 0), (.09 * s, .05 * s), (.09 * s, .2 * s), (.05 * s, .26 * s), (0, .3 * s)], c or LIT, n=7)
    m.lathe(x, y + .24 * s, z, [(.14 * s, 0), (.04 * s, .1 * s), (0, .12 * s)], BRONZE_D, n=7)


def bell(m, x, y, z, r, h):
    m.lathe(x, y, z, [(r, 0), (r * 1.04, h * .05), (r * .84, h * .2), (r * .66, h * .55), (r * .56, h * .82), (r * .3, h * .96), (0, h)], BRONZE, n=12); m.ball(x, y, z, r * .2, IRON, sub=1)


def quoins(m, x, z, y0, y1, s=.34):
    k, y = 0, y0
    while y < y1 - .2:
        m.box(x, y, z, s if k % 2 else s * .78, .26, s * .78 if k % 2 else s, STONE, bev=0); y += .3; k += 1


# ---------------------------------------------------------------- town edge
def townhouse(m, h, wall, roof, style, trim):
    W, D = 3.96, 2.9
    m.box(0, 0, 0, W, .45, D, STONE_D, bev=.03, cut=1.5); m.box(0, .45, 0, W - .06, h - .45, D - .06, wall, bev=0, cut=1.1)
    zf = D / 2 - .03
    fl = int((h - .5) // 1.9)
    for f in range(fl):
        y = .95 + f * 1.95
        for i, x in enumerate((-1.25, 0, 1.25)):
            lit = (f * 5 + i * 3 + style) % 4 == 0
            if f == 0 and i == style % 3:
                m.box(x, .4, zf + .04, .95, 1.75, .1, trim, bev=0); m.box(x, .4, zf + .1, .72, 1.6, .04, [RED, GREEN, BLUE][style].but(metal=0), bev=0); m.box(x, 1.6, zf + .125, .5, .28, .02, WARM, bev=0); m.box(x, 0, zf + .25, 1.0, .2, .5, STONE, bev=.03); m.box(x, .2, zf + .15, .9, .2, .3, STONE, bev=.03)
                m.box(x, 2.18, zf + .22, 1.1, .1, .5, trim, bev=.03)
            else:
                win(m, x, y, zf, .74, 1.15, lit, trim, arch=style == 2 and f == 1)
                if style == 1:
                    for s in (-1, 1):
                        m.box(x + s * .54, y, zf + .03, .26, 1.15, .05, GREEN.but(color="4c7466"), bev=0)
        for z in (-.6, .6):
            for s in (-1, 1):
                win(m, s * (W / 2 - .03), y, z, .66, 1.1, (f * 3 + (z > 0) + (s > 0)) % 5 == 0, trim, ry=s * PI / 2)
        for x in (-.95, .95):
            win(m, x, y, -zf, .7, 1.1, (f + (x > 0) + style) % 4 == 0, trim, ry=PI)
        if f:
            m.box(0, .72 + f * 1.95 - .22, 0, W + .06, .1, D + .06, trim, bev=0, cut=2)
    m.box(0, h - .1, 0, W + .16, .2, D + .16, trim, bev=.03, cut=2)


@model(**BIG)
def rimhouse_a(m):
    townhouse(m, 5.1, OBRICK, RTILE, 0, STONE)
    for ry in (0, PI):
        brickwork(m, 3.9, .6, 4.9, 1.435, OBRICK, ry, 30)
    for ry in (PI / 2, -PI / 2):
        brickwork(m, 2.8, .6, 4.9, 1.965, OBRICK, ry, 22)
    gable(m, 3.96, 2.9, 5.1, 1.5, RTILE, wall=OBRICK, over=.22, rows=4)
    m.box(-1.2, 5.7, -.5, .55, 1.6, .5, DBRICK, bev=0); m.box(-1.2, 7.25, -.5, .68, .12, .62, STONE, bev=.03)
    for x in (-1.33, -1.07):
        m.cyl(x, 7.35, -.5, .09, .24, RTILE, n=7)
    m.box(.7, 5.5, .95, .9, .95, .8, OBRICK, bev=0); win(m, .7, 5.62, 1.35, .6, .66, True, STONE); m.prism([(-.6, 0), (.6, 0), (0, .5)], 1.0, RTILE, x=.7, y=6.42, z=.98, bev=0)


@model(**BIG)
def rimhouse_b(m):
    townhouse(m, 4.7, YPL, SLATE, 1, WOOD_D.but(color="8f6d50"))
    B = WOOD_D.but(color="7a583f")
    for x in (-1.95, -.63, .63, 1.95):
        m.box(x, 2.45, 1.45, .13, 2.2, .06, B, bev=0)
    m.beam((-1.88, 2.5, 1.46), (-.7, 2.86, 1.46), .1, .05, B, bev=0); m.beam((1.88, 2.5, 1.46), (.7, 2.86, 1.46), .1, .05, B, bev=0); m.beam((-1.6, 4.72, 1.44), (-.5, 5.0, 1.44), .1, .05, B, bev=0); m.beam((1.6, 4.72, 1.44), (.5, 5.0, 1.44), .1, .05, B, bev=0)
    gable(m, 3.96, 2.9, 4.7, 1.9, SLATE, wall=YPL, over=.3, ax="z", rows=5)
    win(m, 0, 5.05, 1.42, .62, .75, True, WOOD_D)
    m.beam((0, 5.98, 1.4), (0, 5.98, 2.0), .1, .1, B, bev=0); m.rod((0, 5.98, 1.9), (0, 5.6, 1.9), .012, IRON, 3); bell(m, 0, 5.35, 1.9, .16, .26)


@model(**BIG)
def rimhouse_c(m):
    townhouse(m, 6.4, Mat("93a29a", .92, vary=.09, wear=.35, streak=.35), ZINC, 2, CREAM)
    # mansard
    b, t = (2.05, 1.52), (1.55, 1.05)
    vs = [(-b[0], 6.5, -b[1]), (b[0], 6.5, -b[1]), (b[0], 6.5, b[1]), (-b[0], 6.5, b[1]), (-t[0], 7.7, -t[1]), (t[0], 7.7, -t[1]), (t[0], 7.7, t[1]), (-t[0], 7.7, t[1])]
    m.faces(vs, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (7, 6, 5, 4)], ZINC, soft=10)
    for k in range(6):
        f = -1 + k * .4
        m.beam((f * b[0], 6.52, b[1]), (f * t[0], 7.72, t[1]), .05, .05, ZINC.but(color="98abad"), bev=0)
    m.box(0, 7.66, 0, 3.2, .1, 2.2, CREAM, bev=.03)
    for x in (-.85, .85):
        m.box(x, 6.55, 1.2, .8, .95, .7, CREAM, bev=0); win(m, x, 6.7, 1.55, .5, .62, x > 0, CREAM); m.prism([(-.48, 0), (.48, 0), (.3, .22), (0, .3), (-.3, .22)], .8, ZINC, x=x, y=7.48, z=1.22, bev=0)
    m.box(1.2, 7.7, -.6, .5, .7, .45, OBRICK, bev=0); m.box(1.2, 8.4, -.6, .6, .1, .55, STONE, bev=0)
    m.box(0, 2.3, 1.75, 3.0, .09, .65, IRON, bev=0)
    for i in range(13):
        m.rod((-1.45 + i * .242, 2.38, 2.04), (-1.45 + i * .242, 2.85, 2.04), .012, IRON, 3)
    m.box(0, 2.84, 2.04, 3.0, .05, .05, IRON, bev=0)


@model(ao_dist=.6)
def noisewall(m):
    for x in (-1.96, 0, 1.96):
        m.box(x, 0, 0, .2, 3.05, .34, STEEL_D, bev=.02, cut=1.0)
    for i in range(6):
        for x in (-.98, .98):
            c = [CONC, CONC_D, CONC][i % 3] if i < 5 else TEAL
            m.box(x, .02 + i * .49, 0, 1.78, .475, .16, c, bev=.022, cut=.9)
            if i < 5 and i % 2:
                for k in range(5):
                    m.box(x - .7 + k * .35, .1 + i * .49, .085, .2, .3, .02, c.but(color=tuple(v * .88 for v in c.color)), bev=0)
    m.box(0, 2.98, 0, 4.0, .09, .3, STEEL_D, bev=.015)
    # painted bell with sound rings, a warning anyone can read
    m.prism([(-.32, 0), (.32, 0), (.26, .12), (.2, .4), (.1, .54), (-.1, .54), (-.2, .4), (-.26, .12)], .012, HAZ_Y, x=-.98, y=1.15, z=.092, bev=0)
    for r in (.5, .7):
        for a0 in (-.5, PI - .5):
            m.tube([(-.98 + r * math.cos(a0 + k * .25), 1.42 + r * math.sin(a0 + k * .25), .095) for k in range(5)], .02, HAZ_Y, n=3)
    for i in range(16):
        m.ball(1.2 + .5 * math.sin(i * 2.4), .15 + i * .11, .13, .13, LEAF if i % 3 else LEAF_D, sub=1, s=(1, 1, .4), bump=.6)


# ---------------------------------------------------------------- the depot
@model(**BIG)
def depot_workshop(m):
    W, D, H = 7.0, 5.2, 3.3
    m.box(0, 0, 0, W + .3, .25, D + .3, CONC_D, bev=.04, cut=2); m.box(0, .25, 0, W, H - .25, D, OBRICK, bev=0, cut=1.2)
    z = D / 2
    brickwork(m, W, .4, H, z + .015, OBRICK, 0, 40, [(-3.1, .5, 0, 3.2)])
    for ry in (PI / 2, -PI / 2):
        brickwork(m, D, .4, H, W / 2 + .015, OBRICK, ry, 34)
    for x in (-W / 2, W / 2):
        quoins(m, x, z, .25, H, .4)
    # saw-tooth roof with glowing north lights
    for i in range(3):
        x0 = -W / 2 + i * W / 3
        x1 = x0 + W / 3
        m.prism([(x0, H), (x1, H), (x0 + .12, H + 1.25)], D, OBRICK, bev=0)
        a = math.atan2(1.25, W / 3 - .12)
        m.beam((x1 + .06, H + .02, 0), (x0 + .06, H + 1.32, 0), .12, D + .3, ZINC, bev=0)
        for k in range(5):
            m.beam((x1, H + .1, -2.4 + k * 1.2), (x0 + .1, H + 1.4, -2.4 + k * 1.2), .06, .08, ZINC.but(color="a0b2b3"), bev=0)
        for k in range(4):
            m.box(x0 + .02, H + .2, -1.9 + k * 1.27, .06, .9, 1.05, WARM, bev=0)
    # big open door, warm inside, something being built
    m.box(-1.3, .25, z + .02, 3.0, 2.6, .06, WARM.but(color="d98a3c", glow=.6), bev=0); m.box(-1.3, 2.85, z + .1, 3.4, .28, .25, STEEL_D, bev=.03)
    for s in (-1, 1):
        m.box(-1.3 + s * 1.62, .25, z + .1, .24, 2.62, .22, STEEL_D, bev=.03)
    for k in range(4):
        m.box(-1.3, 2.42 + k * .11, z + .12, 3.0, .1, .06, STEEL, bev=0)
    m.box(-2.1, .25, z + .3, 1.2, .8, .5, WOOD, bev=.03); m.box(-2.3, 1.05, z + .3, .3, .25, .3, RED, bev=.03); m.cyl(-1.8, 1.05, z + .3, .1, .3, STEEL, n=7)
    m.torus(-.7, .75, z + .35, .42, .06, BRONZE, n=14, k=5, axis="z"); m.cyl(-.7, .75, z + .3, .12, .1, BRONZE_D, n=8, axis="z")
    for k in range(4):
        a = k * PI / 4
        m.rod((-.7 + .4 * math.cos(a), .75 + .4 * math.sin(a), z + .35), (-.7 - .4 * math.cos(a), .75 - .4 * math.sin(a), z + .35), .03, BRONZE_D, 4)
    win(m, 1.6, 1.1, z, 1.3, 1.3, True, STEEL_D, bars=3); win(m, 2.9, 1.1, z, .7, 1.3, False, STEEL_D)
    for s in (-1, 1):
        for zz in (-1.4, .2, 1.6):
            win(m, s * W / 2, 1.1, zz, .9, 1.3, (zz > 0) == (s > 0), STEEL_D, ry=s * PI / 2)
    # sign: a gear and a hammer
    with m.at(1.95, 2.95, z + .12):
        m.cyl(0, 0, -.05, .45, .1, BRONZE, n=16, axis="z", bev=.03)
        for i in range(8):
            a = i * PI / 4
            m.box(.5 * math.cos(a), .5 * math.sin(a) - .08, 0, .16, .16, .1, BRONZE, bev=0)
        m.beam((-.2, -.25, .09), (.14, .2, .09), .08, .06, WOOD_L, bev=0); m.beam((0, .3, .09), (.3, .05, .09), .16, .1, STEEL, bev=0)
    m.box(3.9, .0, 1.2, .8, .9, 1.2, TEAL, bev=.05); m.cyl(3.9, .9, 1.2, .25, .4, STEEL, n=9); crate_at(m, 3.0, 0, z + .75, .9, .3); m.cyl(2.2, 0, z + .7, .32, .9, RED, n=10, bev=.03); m.cyl(1.5, 0, z + .75, .32, .5, RUBBER, n=11, bev=.05)
    lamp(m, .55, 2.3, z + .25, 1.4); m.cyl(2.6, H, -1.8, .16, 2.0, STEEL_D, n=8); m.lathe(2.6, H + 1.95, -1.8, [(.28, 0), (.05, .22), (0, .24)], STEEL, n=8)


@model(**BIG)
def depot_foundry(m):
    W, D, H = 6.8, 5.2, 3.6
    m.box(0, 0, 0, W + .3, .25, D + .3, CONC_D, bev=.04, cut=2); m.box(0, .25, 0, W, H - .25, D, DBRICK, bev=0, cut=1.2)
    z = D / 2
    gable(m, W, D, H, 1.7, ZINC, wall=DBRICK, over=.3, rows=4)
    brickwork(m, W, .4, H, z + .015, DBRICK, 0, 44, [(-2.8, .4, 0, 3.2)])
    for ry in (PI / 2, -PI / 2):
        brickwork(m, D, .4, H, W / 2 + .015, DBRICK, ry, 34)
    m.box(-.6, 5.1, 0, 3.0, .5, 1.1, STEEL_D, bev=.04)
    for s in (-1, 1):
        m.box(-.6, 5.2, s * .56, 2.7, .28, .04, WARM.but(color="ff8a30"), bev=0)
    gable_top = 5.6
    m.box(-.6, gable_top, 0, 3.3, .1, 1.5, ZINC, bev=.03)
    # chimney stack with glow at the lip
    m.lathe(2.3, .2, -1.3, [(.85, 0), (.8, .5), (.62, 1.0), (.5, 6.9), (.62, 7.05), (.62, 7.35), (.4, 7.35), (.38, 6.9), (0, 6.9)], OBRICK, n=12, soft=30); m.cyl(2.3, 7.2, -1.3, .4, .06, LIT.but(color="ff7a2a"), n=10)
    for y in (2.5, 4.4, 6.2):
        m.cyl(2.3, y, -1.3, .66 - .02 * y, .14, IRON, n=12)
    # arched furnace mouth and pouring bell
    m.prism([(-1.2, 0), (1.2, 0), (1.2, 1.5)] + [(1.2 * math.cos(PI * i / 8), 1.5 + 1.05 * math.sin(PI * i / 8)) for i in range(1, 8)] + [(-1.2, 1.5)], .06, LIT.but(color="ff8228", glow=.9), x=-1.2, y=.25, z=z + .03, bev=0)
    for i in range(9):
        a = PI * i / 8
        m.box(-1.2 + 1.36 * math.cos(a), 1.62 + 1.2 * math.sin(a), z + .1, .36, .3, .3, STONE, bev=.03, rz=a - PI / 2)
    for s in (-1, 1):
        for k in range(4):
            m.box(-1.2 + s * 1.36, .25 + k * .36, z + .1, .34, .33, .3, STONE, bev=.03)
    m.beam((-2.5, .25, z + 1.2), (-2.5, 3.0, z + 1.2), .16, .16, IRON); m.beam((.1, .25, z + 1.2), (.1, 3.0, z + 1.2), .16, .16, IRON); m.box(-1.2, 2.95, z + 1.2, 2.9, .2, .22, IRON, bev=.03)
    m.rod((-1.2, 2.95, z + 1.2), (-1.2, 2.2, z + 1.2), .03, STEEL, 5); bell(m, -1.2, 1.15, z + 1.2, .62, 1.05)
    m.box(-1.2, .25, z + 1.2, 1.5, .3, 1.0, SOIL.but(color="86694c"), bev=.05)
    # crucible and ingots
    m.lathe(1.5, .1, z + .9, [(.3, 0), (.45, .5), (.42, .75), (.34, .75), (.3, .6), (0, .6)], IRON, n=11); m.cyl(1.5, .72, z + .9, .34, .03, LIT.but(color="ffb03a"), n=10)
    for i in range(6):
        m.box(2.6 + (i % 2) * .5 + (.0 if i < 4 else .0), .0 + (i // 2) * .16, z + .85, .42, .15, .75, BRONZE, bev=.03, taper=(.8, .85), ry=PI / 2 * ((i // 2) % 2))
    win(m, 1.7, 1.2, z, 1.2, 1.5, True, STEEL_D, bars=3, arch=True)
    for s in (-1, 1):
        for zz in (-1.3, .9):
            if s > 0 and zz < 0:
                continue
            win(m, s * W / 2, 1.2, zz, 1.0, 1.5, zz > 0, STEEL_D, ry=s * PI / 2, arch=True)
    lamp(m, .55, 2.6, z + .3, 1.3)


@model(**BIG)
def depot_infirmary(m):
    W, D, H = 6.4, 5.0, 3.2
    P = Mat("dfe0d2", .85, vary=.06, wear=.3, streak=.25)
    G = Mat("5d9a8b", .7, vary=.06, wear=.4)
    m.box(0, 0, 0, W + .3, .3, D + .3, STONE, bev=.04, cut=2); m.box(0, .3, 0, W, H - .3, D, P, bev=0, cut=1.2); m.box(0, .3, 0, W + .06, .9, D + .06, G, bev=0, cut=1.6); m.box(0, 1.2, 0, W + .1, .1, D + .1, WHITE, bev=0, cut=2)
    z = D / 2
    gable(m, W, D, H, 1.5, RTILE.but(color="b0614a"), wall=P, over=.4, rows=5)
    # gabled porch with a red cross lamp
    for s in (-1, 1):
        m.cyl(s * 1.1, .3, z + 1.3, .1, 2.2, WHITE, n=8); m.box(s * 1.1, .3, z + 1.3, .3, .2, .3, STONE, bev=.03)
    m.box(0, 0, z + .8, 2.8, .3, 1.5, STONE, bev=.04); m.box(0, .0, z + 1.75, 2.0, .15, .5, STONE, bev=.03)
    with m.at(0, 0, z + .7):
        gable(m, 2.7, 1.7, 2.5, .85, RTILE.but(color="b0614a"), wall=P, over=.18, ax="z", rows=3)
    m.cyl(0, 2.98, z + 1.56, .36, .06, WHITE, n=16, axis="z"); m.box(0, 2.72, z + 1.63, .16, .52, .03, LIT_R, bev=0); m.box(0, 2.9, z + 1.63, .52, .16, .03, LIT_R, bev=0)
    m.box(0, .3, z + .04, 1.5, 2.1, .08, G, bev=0)
    for s in (-1, 1):
        m.box(s * .36, .35, z + .1, .64, 1.95, .05, WHITE, bev=0); m.box(s * .36, 1.2, z + .13, .4, .8, .02, WARM, bev=0)
    for x in (-2.3, 2.3):
        win(m, x, 1.35, z, 1.1, 1.25, True, WHITE)
        m.box(x, 1.0, z + .2, 1.2, .24, .3, WOOD, bev=.03)
        for i in range(6):
            m.ball(x - .5 + i * .2, 1.3, z + .22, .13, [LEAF, RED.but(metal=0), LEAF, CREAM][i % 4], sub=1, bump=.4)
    for s in (-1, 1):
        for zz in (-1.4, .1, 1.5):
            win(m, s * W / 2, 1.35, zz, .9, 1.2, (zz < 1) == (s > 0), WHITE, ry=s * PI / 2)
    # stretcher and supplies outside
    with m.at(2.6, 0, z + 1.0, ry=.3):
        for s in (-1, 1):
            m.rod((-1.0, .5, s * .28), (1.0, .5, s * .28), .03, WOOD, 5)
            for x in (-.6, .6):
                m.rod((x, 0, s * .28), (x, .5, s * .28), .025, STEEL, 4)
        m.box(0, .5, 0, 1.6, .05, .5, CREAM.but(rough=.95), bev=.03); m.box(-.6, .55, 0, .35, .1, .4, WHITE, bev=.04); m.box(.2, .55, 0, 1.0, .05, .52, RED.but(metal=0, rough=.95), bev=.03)
    m.box(-2.7, 0, z + .8, .8, .6, .6, WHITE, bev=.04); m.box(-2.7, .2, z + 1.11, .1, .3, .02, RED, bev=0); m.box(-2.7, .3, z + 1.11, .3, .1, .02, RED, bev=0)
    m.box(1.7, 3.6, -1.0, .5, 1.6, .5, OBRICK, bev=0); m.box(1.7, 5.2, -1.0, .62, .12, .62, STONE, bev=0)
    lamp(m, -.95, 2.0, z + .25, 1.3); lamp(m, .95, 2.0, z + .25, 1.3)


@model(ao_dist=1.0, bevmin=.03)
def depot_mast(m):
    # lattice radio mast over a small lit hut
    def leg(s, t, y):
        w = 1.5 * (1 - y / 12.5) + .16
        return (s * w, y, t * w)
    R_, W_ = RED.but(rust=.15), WHITE.but(rust=.1)
    ys = [0, 2.2, 4.2, 6.0, 7.6, 9.0, 10.2, 11.2]
    for a, b, k in zip(ys, ys[1:], range(9)):
        c = R_ if k % 2 == 0 else W_
        for s in (-1, 1):
            for t in (-1, 1):
                m.beam(leg(s, t, a), leg(s, t, b), .12, .12, c, bev=0)
        for s, t, u, v in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            m.beam(leg(s, t, b), leg(u, v, b), .07, .07, c, bev=0); m.beam(leg(s, t, a), leg(u, v, b), .05, .05, c, bev=0); m.beam(leg(u, v, a), leg(s, t, b), .05, .05, c, bev=0)
    for s in (-1, 1):
        for t in (-1, 1):
            m.box(s * 1.66, 0, t * 1.66, .6, .25, .6, CONC, bev=.04)
    m.cyl(0, 11.1, 0, .05, 1.5, STEEL, n=6); m.ball(0, 12.65, 0, .13, LIT_R, sub=2)
    for a in (0, PI / 2):
        m.box(0, 11.9, 0, 1.4 if a == 0 else .06, .05, .06 if a == 0 else 1.4, STEEL, bev=0)
    m.box(0, 7.55, 0, 1.9, .08, 1.9, STEEL_D, bev=0)
    for k in range(4):
        with m.at(0, 7.6, 0, ry=k * PI / 2):
            m.box(0, .75, .93, 1.9, .05, .05, HAZ_Y, bev=0); m.box(0, .4, .93, 1.9, .04, .04, HAZ_Y, bev=0)
    for y, ry, r in ((8.3, .4, .6), (6.6, 2.4, .5), (9.3, -1.6, .4)):
        with m.at(0, y, 0, ry=ry):
            with m.at(0, 0, .75, rx=PI / 2 - .15):
                m.lathe(0, 0, 0, [(0, -.05), (r * .5, .0), (r, .2), (r * 1.03, .18), (r * .5, -.05), (0, -.1)][::-1], WHITE.but(rust=.1), n=14, soft=60); m.rod((0, 0, 0), (0, .5, 0), .02, STEEL, 4); m.cyl(0, .45, 0, .06, .12, RED, n=6)
            m.rod((0, 0, .2), (0, 0, .75), .05, STEEL_D, 5)
    # hut
    with m.at(.2, 0, .9):
        m.box(0, 0, .6, 2.6, 2.1, 1.9, TEAL.but(rust=.12, streak=.3), bev=.04, cut=.9); m.box(0, 2.1, .6, 2.9, .14, 2.2, ZINC, bev=.03, rx=.05); m.box(-.6, .1, 1.57, .75, 1.75, .05, WOOD, bev=0); win(m, .5, .95, 1.55, .9, .75, True, CREAM); lamp(m, -.6, 1.9, 1.75, 1.0)
    m.box(-2.0, 0, 1.9, .9, .8, .6, STEEL_D, bev=.05); m.tube([(-1.7, .6, 1.8), (-1.2, .9, 1.4), (-.6, 1.5, .7), (0, 2.6, 0), (0, 7, 0)], .04, RUBBER, n=5)
    for i in range(3):
        m.cyl(-2.15 + .2 * i, .8, 1.9, .05, .06, [LIT_R, LIT, LIT_G][i], n=6)


@model(**BIG)
def depot_greenhouse(m):
    W, D = 6.6, 4.4
    m.box(0, 0, 0, W + .2, .6, D + .2, OBRICK, bev=.04, cut=1.3); m.box(0, .6, 0, W + .3, .1, D + .3, STONE, bev=.03, cut=2)
    F = WHITE.but(color="d3dfd6"); G = LIT.but(color="c9d98a", glow=.28, metal=0, rough=.2)
    ez, ey, ry_ = D / 2, 2.4, 3.9
    # glass skin: dim green glow from the beds within
    for s in (-1, 1):
        m.faces([(-W / 2, .7, s * ez), (W / 2, .7, s * ez), (W / 2, ey, s * ez), (-W / 2, ey, s * ez)], [(0, 1, 2, 3)] if s > 0 else [(3, 2, 1, 0)], G)
        m.faces([(-W / 2, ey, s * ez), (W / 2, ey, s * ez), (W / 2, ry_, 0), (-W / 2, ry_, 0)], [(0, 1, 2, 3)] if s > 0 else [(3, 2, 1, 0)], G.but(color="b9cfa0", glow=.2))
        m.faces([(s * W / 2, .7, -ez), (s * W / 2, .7, ez), (s * W / 2, ey, ez), (s * W / 2, ry_, 0), (s * W / 2, ey, -ez)], [(4, 3, 2, 1, 0)] if s < 0 else [(0, 1, 2, 3, 4)][::1] if False else [(4, 3, 2, 1, 0)] if s > 0 else [(0, 1, 2, 3, 4)], G)
        n = 9
        for i in range(n + 1):
            x = -W / 2 + W * i / n
            t = .09 if i % 3 == 0 else .05
            m.beam((x, .7, s * (ez + .01)), (x, ey, s * (ez + .01)), t, t, F, bev=0); m.beam((x, ey, s * (ez + .01)), (x, ry_ + .03, 0), t, t, F, bev=0)
        m.box(0, ey - .05, s * (ez + .02), W + .1, .12, .14, F, bev=0); m.box(0, 1.55, s * (ez + .01), W, .05, .06, F, bev=0)
        m.beam((-W / 2, 3.15, s * ez * .5), (W / 2, 3.15, s * ez * .5), .06, .06, F, bev=0)
        for zz in (-1.45, -.7, .7, 1.45):
            m.box(s * (W / 2 + .01), .7, zz, .06, 1.7 + (1.5 * (1 - abs(zz) / ez)), .06, F, bev=0)
    m.box(0, ry_ - .02, 0, W + .2, .14, .2, F, bev=.03)
    for i in range(9):
        m.ball(-W / 2 + .4 + i * .75, ry_ + .16, 0, .05, BRONZE, sub=1)
    # plants pressed against the glass, seen as shapes
    for s in (-1, 1):
        for i in range(13):
            m.ball(-3.0 + i * .5, .95 + .25 * ((i * 5) % 4), s * (ez + .0), .3 + .06 * (i % 3), [LEAF_D, LEAF, LEAF_Y][i % 3], sub=1, s=(1, 1.1, .25), bump=.7)
    m.box(-1.6, .1, ez + .05, 1.1, 2.15, .1, F, bev=0); m.box(-1.6, .2, ez + .1, .9, 1.95, .04, G.but(glow=.5, color="ffd27a"), bev=0); m.box(-1.6, 1.0, ez + .13, .9, .06, .03, F, bev=0)
    # raised beds, barrel and pots in front
    for x, c in ((.6, ORANGE), (2.3, RED)):
        m.box(x, 0, ez + .9, 1.4, .42, .8, WOOD, bev=.03); m.box(x, .4, ez + .9, 1.25, .06, .65, SOIL, bev=0)
        for i in range(8):
            px, pz = x - .5 + (i % 4) * .33, ez + .72 + .36 * (i // 4)
            m.ball(px, .6, pz, .19, LEAF if i % 2 else LEAF_Y, sub=1, bump=.6); m.ball(px + .06, .62, pz + .15, .07, c.but(metal=0), sub=1)
    m.lathe(-2.9, 0, ez + .7, [(.3, 0), (.38, .3), (.38, .6), (.32, .95), (.28, .95), (.27, .85), (0, .85)], WOOD, n=11); m.cyl(-2.9, .84, ez + .7, .27, .02, Mat("4f8f98", .1, wear=0), n=10); m.cyl(-2.9, .3, ez + .7, .385, .06, IRON, n=11); m.tube([(-3.2, 2.3, ez + .1), (-3.1, 1.4, ez + .3), (-2.95, 1.0, ez + .65)], .05, STEEL, n=5)
    for i, x in enumerate((-.7, -.35, -.05)):
        m.lathe(x, 0, ez + .5, [(.1, 0), (.15, .24), (.13, .24), (0, .2)], ORANGE.but(color="b5653c", metal=0), n=8); m.ball(x, .36, ez + .5, .15, [LEAF, LEAF_Y, LEAF_D][i], sub=1, bump=.6)
    lamp(m, -.75, 1.9, ez + .25, 1.2)


@model(**BIG)
def depot_bunkhouse(m):
    W, D, H = 7.4, 5.0, 3.4
    P = Mat("b98a5a", .85, vary=.12, wear=.4, streak=.35)
    m.box(0, 0, 0, W + .3, .35, D + .3, STONE_D, bev=.04, cut=2)
    n = 11
    m.box(0, .35, 0, W - .1, H - .35, D - .1, WOOD_D, bev=0)
    for s in (-1, 1):  # board walls
        for k in range(n):
            y = .35 + k * (H - .35) / n
            c = P if (k * 7) % 3 else P.but(color="ab7d50")
            m.box(0, y, s * (D / 2 - .02), W, (H - .35) / n - .02, .1, c, bev=0); m.box(s * (W / 2 - .02), y, 0, .1, (H - .35) / n - .02, D, c, bev=0)
    for x in (-W / 2, W / 2):
        for zz in (-D / 2, D / 2):
            m.box(x, .35, zz, .24, H - .35, .24, WOOD_D, bev=.03)
    z = D / 2
    gable(m, W, D, H, 1.9, SLATE, wall=P, over=.45, rows=6)
    for i, x in enumerate((-2.2, 0, 2.2)):  # dormers
        m.box(x, H + .3, 1.55, 1.1, 1.15, 1.3, P, bev=0); win(m, x, H + .48, 2.2, .7, .78, i != 1, WHITE)
        with m.at(x, 0, 1.45):
            gable(m, 1.15, 1.5, H + 1.45, .5, SLATE, over=.12, ax="z", rows=2, wall=P)
    # porch along the front
    m.box(0, 0, z + .75, W, .35, 1.4, WOOD, bev=.03, cut=1.2); m.box(0, 2.55, z + .8, W + .3, .1, 1.65, ZINC, bev=.03, rx=.14, cut=1.6)
    for x in (-3.5, -1.2, 1.2, 3.5):
        m.box(x, .35, z + 1.35, .14, 2.1, .14, WHITE, bev=0)
        if x != -1.2:
            m.box(x + (1.15 if x < 0 else -1.15) * (1 if abs(x) > 2 else 0), 1.05, z + 1.36, 2.2 if abs(x) > 2 else .1, .07, .07, WHITE, bev=0)
    m.box(0, 0, z + 1.65, 1.8, .18, .5, STONE, bev=.03)
    m.box(0, .35, z + .06, 1.1, 2.0, .08, WHITE, bev=0); m.box(0, .4, z + .11, .86, 1.85, .05, GREEN.but(metal=0), bev=0); m.box(0, 1.45, z + .14, .5, .5, .02, WARM, bev=0)
    for x in (-2.3, 2.3):
        win(m, x, 1.1, z, 1.2, 1.1, True, WHITE, bars=3)
    for s in (-1, 1):
        for zz in (-1.2, 1.2):
            win(m, s * W / 2, 1.1, zz, .9, 1.1, zz * s > 0, WHITE, ry=s * PI / 2)
        win(m, s * (W / 2 - .0), H + .35, 0, .7, .8, True, WHITE, ry=s * PI / 2)
    # washing line, chairs, boots
    m.tube([(1.3, 2.1, z + 1.4), (2.4, 1.95, z + 1.45), (3.5, 2.1, z + 1.4)], .01, CREAM, n=3)
    for i, c in enumerate((RED, CREAM, BLUE, ORANGE)):
        m.box(1.62 + i * .5, 1.38 + .05 * (i % 2), z + 1.44, .36, .6, .02, c.but(metal=0, rough=.95), bev=0)
    for x in (-2.7, -1.9):
        m.box(x, .7, z + .6, .5, .06, .5, WOOD_L, bev=0); m.box(x, .75, z + .37, .5, .6, .05, WOOD_L, bev=0, rx=-.15)
        for s in (-.2, .2):
            m.box(x + s, .35, z + .6, .05, .36, .42, WOOD_D, bev=0)
    m.box(-2.6, 4.0, -1.2, .6, 1.8, .6, OBRICK, bev=0); m.box(-2.6, 5.8, -1.2, .74, .12, .74, STONE, bev=0)
    lamp(m, -.8, 1.75, z + .3, 1.2); lamp(m, .8, 1.75, z + .3, 1.2)


@model(**BIG)
def depot_platform(m):
    L = 12.4
    m.box(0, 0, 0, L, .55, 4.0, CONC, bev=.04, cut=1.3); m.box(0, .55, 0, L, .05, 4.0, STONE.but(color="b3aa98"), bev=0, cut=1.1); m.box(0, .56, 1.86, L, .06, .3, HAZ_Y, bev=0, cut=2)
    for k in range(12):
        m.box(-L / 2 + .55 + k * 1.03, .595, 0, .03, .012, 3.4, CONC_D, bev=0)
    for z in (-1.0, 0, 1.0):
        m.box(0, .595, z, L, .012, .03, CONC_D, bev=0)
    for s in (-1, 1):
        for k in range(3):
            m.box(s * (L / 2 + .2 + k * .28), 0, 0, .3, .42 - k * .15, 1.8, STONE, bev=.03)
    # shelter: butterfly canopy on bronze posts
    for x in (-4.2, -1.4, 1.4, 4.2):
        m.lathe(x, .6, -.6, [(.2, 0), (.2, .12), (.1, .2), (.08, 2.2), (.12, 2.3), (.12, 2.4)], TEAL, n=8)
        for s in (-1, 1):
            m.tube([(x, 2.5, -.6), (x, 2.85, -.6 + s * .5), (x, 3.3, -.6 + s * 1.5)], .06, BRONZE_D, n=5); m.tube([(x, 2.1, -.6), (x, 2.5, -.6 + s * .32), (x, 2.92, -.6 + s * .75)], .035, BRONZE, n=4)
    for s in (-1, 1):
        th = .3
        m.beam((0, 2.98, -.6), (0, 3.42, -.6 + s * 1.75), 10.2, .09, ZINC, bev=0) if False else None
        for i in range(8):
            x = -4.55 + i * 1.3
            m.faces([(x - .64, 2.98, -.6), (x + .64, 2.98, -.6), (x + .64, 3.42, -.6 + s * 1.8), (x - .64, 3.42, -.6 + s * 1.8)], [(3, 2, 1, 0)] if s < 0 else [(0, 3, 2, 1)][::1] if False else [(0, 1, 2, 3)] if s < 0 else [(3, 2, 1, 0)], (ZINC if i % 2 else GLASS.but(color="9db9bb")), double=True)
        m.box(0, 3.34, -.6 + s * 1.82, 10.5, .2, .07, BRONZE_D, bev=0, cut=2.5)
        for i in range(7):
            lamp(m, -4.2 + i * 1.4, 2.98, -.6 + s * 1.5, .9)
    m.box(0, 2.92, -.6, 10.4, .1, .22, STEEL_D, bev=0)
    # back wall, benches, clock, board, luggage
    m.box(-2.8, .6, -1.8, 2.6, 1.9, .12, TEAL, bev=.03, cut=.9); m.box(-2.8, 1.0, -1.73, 2.3, 1.3, .03, CREAM, bev=0)
    for i in range(4):  # route map
        m.tube([(-3.8, 1.2 + i * .26, -1.7), (-3.0 + i * .15, 1.2 + i * .26, -1.7), (-2.7 + i * .15, 1.45 + i * .16, -1.7), (-1.8, 1.45 + i * .16, -1.7)], .022, [RED, BLUE, ORANGE, GREEN][i].but(metal=0), n=4)
        for k in range(3):
            m.cyl(-3.7 + k * .3, 1.2 + i * .26, -1.7, .045, .02, WHITE, n=7, axis="z")
    for x in (1.2, 3.4):
        m.box(x, 1.0, -.95, 1.7, .07, .45, WOOD, bev=.03); m.box(x, 1.2, -1.2, 1.7, .45, .06, WOOD, bev=0, rx=-.15)
        for s in (-.7, .7):
            m.box(x + s, .6, -1.0, .08, .42, .45, IRON, bev=0)
    m.box(0, 2.25, 1.0, .08, .7, .08, IRON, bev=0); m.cyl(0, 2.35, .86, .36, .28, BRONZE, n=16, axis="z", bev=.03); m.cyl(0, 2.35, 1.14, .3, .02, LIT_W.but(glow=.8), n=16, axis="z"); m.box(0, 2.35, 1.17, .03, .22, .01, HAZ_K, bev=0); m.box(.07, 2.34, 1.17, .16, .03, .01, HAZ_K, bev=0)
    m.box(5.2, .6, -.9, .8, .6, .5, RED.but(metal=0), bev=.04); m.box(5.1, 1.2, -.9, .6, .35, .4, WOOD_D, bev=.04, ry=.2); m.box(-5.2, .6, .2, .7, .7, .7, WOOD, bev=.03, ry=.2); m.cyl(-5.3, .6, -.9, .3, .85, BLUE, n=9, bev=.03)
    bell(m, 5.6, 2.0, 1.2, .26, .42); m.box(5.6, .6, 1.2, .12, 2.1, .12, WOOD_D, bev=0) if False else m.tube([(5.95, .6, 1.2), (5.95, 2.5, 1.2), (5.6, 2.62, 1.2), (5.6, 2.42, 1.2)], .05, IRON, n=5)
    for x in (-5.8, 3.0):
        m.lathe(x, .6, 1.2, [(.2, 0), (.28, .35), (.3, .4), (0, .36)], ORANGE.but(color="b5653c", metal=0), n=8); m.ball(x, 1.15, 1.2, .3, LEAF, sub=1, bump=.7)


@model(ao_dist=1.6, bevmin=.04)
def guildhall(m):
    W, D, H = 11.0, 7.0, 4.6
    B = OBRICK.but(color="a8694f"); S = STONE.but(color="bdb39f")
    m.box(0, 0, 0, W + .8, .3, D + .8, S, bev=.05, cut=2.2); m.box(0, .3, 0, W, H - .3, D, B, bev=0, cut=1.4); m.box(0, .3, 0, W + .14, .5, D + .14, S, bev=0, cut=2.4); m.box(0, H - .3, 0, W + .3, .35, D + .3, S, bev=.05, cut=2.4)
    z = D / 2
    gable(m, W, D, H, 2.6, SLATE.but(color="577079"), wall=B, over=.45, rows=7)
    brickwork(m, W, .9, H - .3, z + .015, B, 0, 60, [(-5.2, -1.9, 0, 3.9), (1.9, 5.2, 0, 3.9), (-1.5, 1.5, 0, 9)])
    brickwork(m, 2.6, 3.7, H + 1.6, z + .565, B, 0, 26, [(-.8, .8, 4.0, 5.6)])
    for ry in (PI / 2, -PI / 2):
        brickwork(m, D, .9, H - .3, W / 2 + .015, B, ry, 40)
    # glazed ridge like an old tram shed
    m.box(0, H + 2.35, 0, 7.6, .5, 1.3, STEEL_D, bev=0)
    for s in (-1, 1):
        for i in range(8):
            m.box(-3.3 + i * .95, H + 2.45, s * .66, .78, .34, .04, WARM, bev=0)
    m.box(0, H + 2.85, 0, 8.0, .12, 1.8, ZINC, bev=.04)
    # two arched tram doors, a tram nose in one
    for k, x in enumerate((-3.55, 3.55)):
        A = [(-1.35, 0), (1.35, 0), (1.35, 2.2)] + [(1.35 * math.cos(PI * i / 10), 2.2 + 1.2 * math.sin(PI * i / 10)) for i in range(1, 10)] + [(-1.35, 2.2)]
        m.prism(A, .06, WARM.but(color="dd8f3f", glow=.65), x=x, y=.3, z=z + .03, bev=0)
        for i in range(11):
            a = PI * i / 10
            m.box(x + 1.52 * math.cos(a), 2.38 + 1.36 * math.sin(a), z + .12, .42, .34, .34, S if i != 5 else BRONZE, bev=0, rz=a - PI / 2)
        for s in (-1, 1):
            for j in range(5):
                m.box(x + s * 1.52, .3 + j * .44, z + .12, .4 if j % 2 else .32, .41, .34, S, bev=0)
        if k == 0:
            G = Mat("2f7a72", .5, .1, vary=.06, wear=.5)
            m.box(x, .75, z + .45, 1.9, 1.0, .9, G, bev=.1); m.box(x, 1.72, z + .42, 1.75, .8, .8, CREAM, bev=.08); m.box(x, 1.8, z + .83, 1.4, .6, .04, WARM, bev=0); m.box(x, 1.7, z + .9, 2.0, .08, .1, BRONZE, bev=0); m.box(x, 2.52, z + .42, 1.95, .14, .95, STEEL, bev=.05)
            for s in (-.6, .6):
                m.cyl(x + s, 1.2, z + .88, .16, .08, BRONZE, n=10, axis="z"); m.cyl(x + s, 1.2, z + .96, .12, .02, LIT_W, n=10, axis="z")
            bell(m, x, 1.95, z + 1.05, .2, .32)
            for s in (-.7, .7):
                m.box(x + s, .3, z + 1.2, .08, .08, 2.2, STEEL, bev=0)
        else:  # half-open timber doors
            for s in (-1, 1):
                with m.at(x + s * 1.3, .3, z + .2, ry=-s * 1.05):
                    m.box(-s * .62, 0, 0, 1.24, 2.7, .09, GREEN.but(metal=0, color="4b7560"), bev=0, cut=1.0)
                    for y in (.2, 1.4, 2.4):
                        m.box(-s * .62, y, .06, 1.2, .14, .04, BRONZE_D, bev=0)
            m.box(x, .3, z + .3, 1.6, .75, .5, WOOD, bev=.04); m.box(x, 1.05, z + .3, 1.7, .06, .6, WOOD_L, bev=0)
    # center: steps, great door, bell tower
    for k in range(3):
        m.box(0, 0, z + .5 + .35 * (2 - k), 3.0 - k * .3, .12 * (k + 1), 1.0, S, bev=0)
    m.box(0, .3, z - .2, 2.9, H + 1.5, 1.5, B, bev=0, cut=1.3)
    zt = z + .55
    for s in (-1, 1):
        quoins(m, s * 1.45, zt, .3, H + 1.7, .42)
    m.box(0, .36, zt + .05, 1.7, 2.5, .12, S, bev=0)
    for s in (-1, 1):
        m.box(s * .36, .36, zt + .13, .68, 2.2, .06, WOOD_D, bev=0); m.box(s * .36, 1.5, zt + .165, .44, .7, .02, WARM, bev=0); m.box(s * .08, 1.2, zt + .18, .05, .3, .05, BRONZE, bev=0)
    m.prism([(-1.1, 0), (1.1, 0), (0, .75)], .3, S, y=2.86, z=zt + .16, bev=0); m.cyl(0, 3.02, zt + .3, .18, .05, BRONZE, n=12, axis="z")
    m.cyl(0, 4.75, zt - .02, .72, .1, S, n=20, axis="z"); m.cyl(0, 4.75, zt + .06, .6, .05, LIT_W.but(glow=.75), n=20, axis="z")  # clock
    for i in range(12):
        a = i * PI / 6
        m.box(.5 * math.sin(a), 4.75 + .5 * math.cos(a) - .04, zt + .12, .05, .08, .02, HAZ_K, bev=0)
    m.beam((0, 4.75, zt + .13), (.28, 5.05, zt + .13), .05, .02, HAZ_K, bev=0); m.beam((0, 4.75, zt + .14), (-.08, 4.32, zt + .14), .06, .02, HAZ_K, bev=0)
    yb = H + 1.8
    m.box(0, yb - .02, z - .2, 3.2, .25, 1.8, S, bev=.05)
    with m.at(0, yb + .2, z - .2):
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.box(sx * 1.2, 0, sz * .6, .36, 2.1, .3, B, bev=0, cut=1.0)
            m.beam((sx * 1.2, 1.75, .6), (0, 2.1, .6), .16, .28, S, bev=0)
        m.box(0, 2.0, 0, 3.1, .22, 1.8, S, bev=.05)
        m.rod((-1.1, 1.8, 0), (1.1, 1.8, 0), .06, IRON, 6); bell(m, 0, .35, 0, .72, 1.3); m.torus(0, .6, 0, .64, .03, BRONZE_D, n=14, k=4)
        # copper spire
        m.lathe(0, 2.2, 0, [(1.7, 0), (1.15, .5), (.55, 1.5), (.12, 2.6), (.05, 3.0), (0, 3.05)], VERDI, n=4, soft=20); m.ball(0, 5.35, 0, .14, BRONZE, sub=1)
        m.rod((0, 5.4, 0), (0, 6.0, 0), .025, BRONZE, 4); m.prism([(0, 0), (.45, .1), (.1, .26), (0, .22)], .02, BRONZE, y=5.65, bev=0)
    for x in (-5.35, -1.75, 1.75, 5.35):  # buttress lamps and banners
        m.box(x, .3, z + .14, .42, H - .6, .3, S, bev=0, cut=1.5); lamp(m, x, 2.4, z + .45, 1.6)
    for x in (-1.98, 1.98):
        m.rod((x - .32, H - .5, z + .5), (x + .32, H - .5, z + .5), .03, BRONZE, 5)
    for s in (-1, 1):
        for zz in (-2.2, 0, 2.2):
            win(m, s * W / 2, 1.2, zz, 1.2, 1.9, True, S, ry=s * PI / 2, bars=3, arch=True); m.box(s * (W / 2 + .1), .3, zz + 1.1, .34, H - .6, .4, S, bev=0)
        m.cyl(s * W / 2 - (.0 if s > 0 else .06), H + 1.0, 0, .62, .06, WARM, n=16, axis="x"); m.torus(s * (W / 2 + .05), H + 1.0, 0, .66, .08, S, n=16, k=4, axis="x")
    for x in (-3.4, 0, 3.4):
        win(m, x, 1.2, -z, 1.3, 1.9, x != 0, S, ry=PI, bars=3, arch=True)


@model(ao_dist=.5)
def banner(m):
    m.cyl(0, 0, 0, .24, .12, STONE, n=10, bev=.02); m.cyl(0, .1, 0, .045, 3.75, WOOD_D, n=7); m.lathe(0, 3.84, 0, [(.07, 0), (.03, .05), (.07, .1), (0, .22)], BRONZE, n=8)
    m.rod((-.55, 3.55, .08), (.55, 3.55, .08), .028, BRONZE, 6)
    for s in (-1, 1):
        m.ball(s * .57, 3.55, .08, .05, BRONZE, sub=1)
    C = Mat("cfccc4", .95, tint=1, vary=.06, wear=0, dirt=0)
    cols, rows = 6, 9
    vs, fs = [], []
    for r in range(rows + 1):
        for c in range(cols + 1):
            x = -.48 + .96 * c / cols
            y = 3.53 - 2.2 * r / rows
            if r == rows:
                y -= .32 * (1 - abs(x) / .48) - .02
            vs.append((x, y, .09 + .07 * math.sin(c * 1.4 + r * .5) * (r / rows)))
    for r in range(rows):
        for c in range(cols):
            a = r * (cols + 1) + c
            fs.append((a + cols + 1, a + cols + 2, a + 1, a))
    m.faces(vs, fs, C, double=True, soft=60)
    m.tube([(-.46, 1.36, .1), (0, 1.02, .16), (.46, 1.36, .1)], .02, BRONZE, n=4)
    m.prism([(-.26, 0), (.26, 0), (.21, .1), (.16, .34), (.08, .44), (-.08, .44), (-.16, .34), (-.21, .1)], .02, BRONZE.but(metal=.3), y=2.35, z=.17, bev=0); m.ball(0, 2.33, .18, .05, BRONZE, sub=1)
    for y in (3.3, 1.75):
        m.box(0, y, .135 if y > 3 else .16, .94, .05, .012, BRONZE.but(metal=.3), bev=0)


@model(ao_dist=.4)
def trophy(m):
    m.box(0, 0, 0, .76, .14, .76, STONE_D, bev=.03); m.box(0, .14, 0, .6, .5, .6, STONE, bev=.03, taper=(.9, .9), cut=.3); m.box(0, .64, 0, .66, .08, .66, STONE_D, bev=.02); m.box(0, .3, .3, .36, .2, .03, BRONZE, bev=.008, rx=-.06)
    m.lathe(0, .72, 0, [(.2, 0), (.2, .04), (.09, .08), (.05, .16), (.07, .2), (.05, .24)], BRONZE, n=12)
    m.lathe(0, .95, 0, [(.05, 0), (.17, .08), (.24, .26), (.25, .46), (.28, .5), (.24, .5), (.21, .3), (0, .12)], BRONZE.but(edge="ffe0a0"), n=14)
    for s in (-1, 1):
        m.tube([(s * .24, 1.38, 0), (s * .38, 1.36, 0), (s * .38, 1.18, 0), (s * .2, 1.08, 0)], .022, BRONZE, n=5)
    bell(m, 0, 1.32, 0, .12, .2); m.torus(0, 1.55, 0, .035, .01, BRONZE, n=8, k=4, axis="z")
