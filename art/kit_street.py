import math
from kit import model
from kit_mats import *
from meshlib import PI, Mat

WATER = Mat("4f8f98", .1, .2, vary=.12, scale=3, wear=0, dirt=0)


def fire(m, x, y, z, s=1.0, n=5):
    for i in range(n):
        a = i * 2.4
        r = .14 * s * (i % 3) / 2
        h = s * (.55 - .07 * i) * (1 + .2 * math.sin(i * 5))
        px, pz = x + r * math.cos(a), z + r * math.sin(a)
        prof = [(.0, 0), (.13 * s, h * .18), (.10 * s, h * .45), (.04 * s, h * .78), (0, h)]
        m.lathe(px, y, pz, prof, FIRE if i % 2 else FIRE_Y, n=5)


@model(seed=3)
def fountain(m):
    m.lathe(0, 0, 0, [(2.45, 0), (2.45, .12), (2.3, .16), (2.3, .42), (2.45, .5), (2.45, .62), (2.05, .62), (2.05, .3), (0, .3)], STONE, n=16, soft=30)
    m.cyl(0, .3, 0, 2.06, .14, WATER, n=16)
    for i in range(8):
        a = i * PI / 4 + PI / 8
        m.box(2.28 * math.sin(a), .08, 2.28 * math.cos(a), .42, .5, .26, STONE_D, ry=a, bev=.04)
    m.lathe(0, .3, 0, [(.55, 0), (.5, .18), (.24, .34), (.2, .7), (.34, .84), (1.05, 1.06), (1.12, 1.16), (1.0, 1.16), (.3, 1.02)], STONE, n=12, soft=35)
    m.cyl(0, 1.32, 0, 1.0, .06, WATER, n=12)
    m.lathe(0, 1.3, 0, [(.2, 0), (.13, .2), (.13, .38), (.22, .46)], STONE, n=8)
    # bronze bell on top: the town's old bell motif
    m.lathe(0, 1.74, 0, [(.32, 0), (.28, .06), (.2, .2), (.17, .34), (.08, .44), (0, .46)], VERDI, n=10)
    m.torus(0, 2.24, 0, .06, .02, BRONZE, n=8, k=5, axis="z")
    for i in range(4):  # frozen spouts
        a = i * PI / 2
        m.tube([(.95 * math.sin(a), 1.4, .95 * math.cos(a)), (1.25 * math.sin(a), 1.36, 1.25 * math.cos(a)), (1.42 * math.sin(a), .9, 1.42 * math.cos(a)), (1.46 * math.sin(a), .44, 1.46 * math.cos(a))], .035, WATER.but(color="a9d5d6"), n=5)
    m.box(1.2, .4, -1.1, .5, .1, .3, WOOD_D, ry=.7, rz=.15)


@model(seed=4)
def statue(m):
    m.box(0, 0, 0, 1.9, .22, 1.9, STONE, bev=.05)
    m.box(0, .22, 0, 1.45, .2, 1.45, STONE, bev=.04)
    m.box(0, .42, 0, 1.05, .95, 1.05, STONE, bev=.05, taper=(.88, .88), cut=.5)
    m.box(0, 1.37, 0, 1.12, .12, 1.12, STONE, bev=.04)
    m.box(0, .68, .51, .6, .4, .05, BRONZE_D, bev=.015, rx=-.06)
    with m.at(0, 1.49, 0):  # bell ringer with raised arm
        m.box(-.13, 0, .02, .2, .1, .34, VERDI, bev=.03); m.box(.13, 0, .02, .2, .1, .34, VERDI, bev=.03)
        m.lathe(0, .08, 0, [(.34, 0), (.3, .3), (.2, .62), (.26, .9), (.24, 1.05), (.1, 1.13)], VERDI, n=9)
        m.ball(0, 1.3, .02, .14, VERDI, sub=2, s=(.9, 1.1, 1))
        m.lathe(0, 1.33, .02, [(.24, 0), (.22, .03), (.12, .06), (.11, .15), (0, .18)], VERDI, n=9)
        m.tube([(.2, .98, 0), (.42, 1.08, .06), (.5, 1.42, .12)], .065, VERDI, n=6)
        m.tube([(-.2, .98, 0), (-.36, .74, .08), (-.24, .56, .22)], .065, VERDI, n=6)
        m.lathe(.5, 1.34, .13, [(.17, 0), (.14, .06), (.1, .2), (0, .27)], BRONZE, n=9)
    m.torus(0, .3, 0, .001, .001, STONE, n=3, k=3)


@model()
def bench(m):
    for s in (-.62, .62):
        m.prism([(-.3, 0), (-.22, 0), (-.16, .36), (.18, .36), (.24, 0), (.32, 0), (.26, .46), (-.16, .46), (-.27, .9), (-.35, .88)], .06, IRON, x=s, axis="x", bev=.012)
    for k in range(3):
        m.box(0, .45, -.1 + k * .15, 1.6, .045, .12, WOOD, bev=.012, cut=.6, rz=.004 * (k - 1))
    m.box(0, .62, -.215, 1.6, .12, .04, WOOD, bev=.012, rx=-.2, cut=.6)
    m.box(-.18, .78, -.255, 1.22, .11, .04, WOOD_D, bev=.012, rx=-.2, rz=.02, cut=.6)


@model()
def planter(m):
    m.lathe(0, 0, 0, [(.36, 0), (.42, .06), (.36, .1), (.48, .46), (.54, .5), (.54, .58), (.44, .58), (.42, .48), (0, .48)], STONE, n=10, soft=30)
    m.cyl(0, .5, 0, .44, .02, SOIL, n=10)
    for i in range(6):
        a = i * 1.05
        m.ball(.2 * math.cos(a), .66 + .07 * (i % 2), .2 * math.sin(a), .19, LEAF if i % 2 else LEAF_D, sub=1, bump=.5)
    m.ball(0, .8, 0, .2, LEAF_Y, sub=1, bump=.5)
    for i in range(7):
        a = i * .9 + .3
        m.ball(.28 * math.cos(a), .76 + .08 * (i % 3), .28 * math.sin(a), .045, RED if i % 2 else CREAM, sub=1)


@model()
def cafe_table(m):
    m.cyl(0, 0, 0, .24, .03, IRON, n=10, bev=.008); m.cyl(0, .03, 0, .03, .68, IRON, n=6)
    m.cyl(0, .7, 0, .36, .035, CREAM, n=12, bev=.01); m.torus(0, .717, 0, .36, .018, BRONZE, n=14, k=5)
    m.lathe(.1, .735, .05, [(.035, 0), (.045, .08), (.03, .08), (.02, .02)], WHITE, n=7)
    m.lathe(-.13, .735, -.08, [(.03, 0), (.035, .13), (.013, .19), (.013, .24), (0, .24)], GREEN, n=7)
    with m.at(.36, .0, -.34, ry=-2.2, rx=0):
        for sx in (-.15, .15):
            m.rod((sx, 0, .16), (sx * .9, .43, .13), .013, IRON, 4); m.rod((sx, 0, -.18), (sx, .85, -.2), .013, IRON, 4)
        m.cyl(0, .42, 0, .19, .03, TEAL, n=9, bev=.008)
        m.box(0, .66, -.2, .32, .17, .025, TEAL, bev=.008)
    with m.at(-.36, .13, .3, ry=1.0, rx=PI / 2 - .15):  # tipped over
        for sx in (-.15, .15):
            m.rod((sx, 0, .16), (sx * .9, .43, .13), .013, IRON, 4); m.rod((sx, 0, -.18), (sx, .8, -.2), .013, IRON, 4)
        m.cyl(0, .42, 0, .19, .03, TEAL, n=9, bev=.008)
        m.box(0, .62, -.2, .32, .17, .025, TEAL, bev=.008)


@model(seed=6)
def market_stall(m):
    for x in (-1.4, 1.4):
        for z in (-.85, .85):
            m.beam((x, 0, z), (x, 2.0 + (.25 if z < 0 else 0), z), .08, .08, WOOD_D)
    m.box(0, .75, .1, 2.8, .07, 1.5, WOOD, bev=.02, cut=.7)
    m.box(0, .12, .82, 2.75, .6, .04, WOOD_D, bev=.015, cut=.6)
    for k in range(4):
        m.box(-1.02 + k * .68, .14, .85, .05, .56, .03, WOOD_L, bev=.01)
    # striped awning, sagging, with scalloped edge
    n = 10
    for i in range(n):
        x0, x1 = -1.55 + 3.1 * i / n, -1.55 + 3.1 * (i + 1) / n
        c = RED.but(rough=.95, metal=0, rust=0) if i % 2 else CREAM
        pts, fs = [], []
        prof = [(-1.0, 2.42), (-.2, 2.24), (.6, 2.0), (1.02, 1.86), (1.04, 1.64)]
        for x in (x0, x1):
            for z, y in prof:
                sag = .05 * math.sin((x + 1.55) / 3.1 * PI)
                pts.append((x, y - sag, z))
        pts.append(((x0 + x1) / 2, 1.57, 1.045))
        k = len(prof)
        fs = [(j, j + 1, k + j + 1, k + j) for j in range(k - 1)] + [(k - 1, 2 * k, 2 * k - 1)]
        m.faces(pts, fs, c, double=True, soft=60)
    fruit = [ORANGE, RED, LEAF_Y, GREEN]
    for b in range(4):
        x = -1.03 + b * .69
        with m.at(x, .82, .25, rx=.18):
            m.box(0, 0, 0, .6, .04, .75, WOOD_L, bev=.01)
            for s in (-1, 1):
                m.box(s * .29, 0, 0, .03, .16, .75, WOOD_L, bev=.008); m.box(0, 0, s * .36, .6, .16, .03, WOOD_L, bev=.008)
            for i in range(9 if b != 2 else 5):
                m.ball(-.18 + .18 * (i % 3), .1, -.2 + .2 * (i // 3), .085, fruit[b], sub=1)
    m.rod((-1.4, 1.95, .8), (1.4, 1.95, .8), .012, IRON, 4)
    m.lathe(-.8, 1.62, .8, [(.07, 0), (.09, .05), (.09, .18), (.05, .24)], LIT, n=7)
    m.box(.95, .05, -.4, .6, .5, .5, WOOD, bev=.02)


@model(ao_dist=.5)
def lamp_street(m):
    m.lathe(0, 0, 0, [(.24, 0), (.24, .1), (.17, .16), (.14, .5), (.17, .56), (.08, .64), (.06, 1.0), (.055, 3.3), (.08, 3.36), (.08, 3.44), (.05, 3.5)], IRON, n=8, soft=40)
    m.tube([(0, 3.4, 0), (0, 3.85, 0), (.12, 4.08, 0), (.36, 4.14, 0), (.56, 4.02, 0), (.6, 3.86, 0)], .035, IRON, n=6)
    m.tube([(0, 3.3, 0), (.2, 3.5, 0), (.22, 3.75, 0), (.1, 3.82, 0)], .018, BRONZE_D, n=5)
    m.lathe(.6, 3.5, 0, [(.3, 0), (.28, .06), (.14, .24), (.06, .3), (.05, .38), (0, .4)], TEAL.but(rust=.2), n=10)
    m.lathe(.6, 3.36, 0, [(0, 0), (.13, .05), (.17, .14), (0, .17)], LIT, n=9)
    m.torus(.6, 3.5, 0, .29, .018, BRONZE, n=12, k=4)
    m.box(0, .72, .12, .16, .22, .05, STEEL_D, bev=.01)


def crate_at(m, x, y, z, s, ry=0, w=WOOD, d=WOOD_D.but(color="a37c55")):
    with m.at(x, y, z, ry=ry):
        m.box(0, .02 * s, 0, .8 * s, .78 * s, .8 * s, d, bev=.01, cut=.35)
        for a in (-1, 1):
            for b in (-1, 1):
                m.box(a * .39 * s, 0, b * .39 * s, .1 * s, .84 * s, .1 * s, w, bev=.012)
        for yy in (0, .74):
            for a in (-1, 1):
                m.box(0, yy * s, a * .4 * s, .7 * s, .1 * s, .06 * s, w, bev=.01)
                m.box(a * .4 * s, yy * s, 0, .06 * s, .1 * s, .7 * s, w, bev=.01)
        for k in range(4):
            m.box((-.27 + .18 * k) * s, .8 * s, 0, .16 * s, .035 * s, .8 * s, w, bev=.008, cut=.4)
        m.beam((-.3 * s, .1 * s, .41 * s), (.3 * s, .74 * s, .41 * s), .09 * s, .04 * s, w)
        m.beam((.41 * s, .1 * s, -.3 * s), (.41 * s, .74 * s, .3 * s), .09 * s, .04 * s, w)


@model()
def crate(m):
    crate_at(m, 0, 0, 0, 1)


@model()
def barrel(m):
    m.lathe(0, 0, 0, [(.27, 0), (.33, .25), (.355, .48), (.33, .72), (.27, .96), (.24, .96), (.24, .91), (0, .91)], WOOD, n=12, soft=35)
    for y, r in ((.07, .295), (.28, .342), (.66, .342), (.87, .295)):
        m.cyl(0, y, 0, r, .055, IRON, n=12, r2=r + .001, cap=False)
    m.cyl(.1, .9, .08, .035, .03, BRONZE_D, n=6)


@model(seed=8)
def trashbags(m):
    B = Mat("4a5158", .38, .05, vary=.12, scale=4, wear=.2, dirt=.3)
    for x, z, s, c in ((-.2, -.12, .33, B), (.22, -.05, .3, B.but(color="566058")), (.0, .22, .29, B), (.03, .0, .25, B.but(color="626a72"))):
        y = s * .62 if z != .0 else .5
        m.ball(x, y, z, s, c, sub=2, s=(1, .85, 1), bump=.35, bs=2.6, soft=50)
        m.lathe(x, y + s * .74, z, [(.05, 0), (.03, .05), (.08, .13), (0, .1)], c, n=6)
    m.box(.3, 0, .3, .28, .2, .2, Mat("b08a5c", .95), ry=.5, bev=.01)
    m.cyl(-.36, .0, .26, .035, .13, RED, n=7)


@model()
def bin(m):
    G = GREEN.but(rough=.7)
    m.box(0, .1, 0, .56, .78, .6, G, bev=.03, taper=(1.12, 1.12), cut=.45)
    for x in (-.18, 0, .18):
        m.box(x, .2, .315, .05, .6, .03, G, bev=.01, rx=.05)
    m.box(0, .88, .02, .68, .07, .74, G.but(color="6a9560"), bev=.025, rx=.05)
    m.box(0, .9, .38, .3, .05, .06, PLASTIC, bev=.01)
    for x in (-.26, .26):
        m.cyl(x - .03, .1, -.26, .1, .06, RUBBER, n=10, axis="x")
    m.rod((-.3, .86, -.36), (.3, .86, -.36), .02, PLASTIC, 5)
    m.box(0, .5, .335, .24, .16, .01, WHITE, bev=.003, rx=.05)


@model()
def bollard(m):
    m.lathe(0, 0, 0, [(.15, 0), (.15, .08), (.1, .12), (.09, .62), (.12, .66), (.12, .72), (.09, .8), (0, .85)], IRON, n=9)
    m.cyl(0, .48, 0, .097, .09, WHITE, n=9, cap=False)
    m.cyl(0, .68, 0, .125, .03, BRONZE, n=9)


@model(seed=5)
def handcart(m):
    m.box(0, .5, .05, .72, .05, 1.1, WOOD, bev=.012, cut=.4)
    for s in (-1, 1):
        m.box(s * .36, .52, .05, .05, .26, 1.12, WOOD_L, bev=.012, cut=.5)
        m.beam((s * .3, .5, -.45), (s * .3, .82, -.9), .05, .05, WOOD_D)
        with m.at(s * .46, .33, .15):
            m.torus(0, 0, 0, .3, .028, IRON, n=14, k=5, axis="x")
            m.cyl(-.04, 0, 0, .05, .08, WOOD_D, n=7, axis="x")
            for k in range(3):
                a = k * PI / 3
                m.beam((0, -.29 * math.cos(a), -.29 * math.sin(a)), (0, .29 * math.cos(a), .29 * math.sin(a)), .035, .025, WOOD)
    m.box(0, .52, .6, .74, .26, .05, WOOD_L, bev=.012); m.rod((-.3, .82, -.88), (.3, .82, -.88), .02, WOOD_D, 5)
    m.beam((0, .5, .45), (0, 0, .5), .05, .05, WOOD_D)
    m.ball(-.12, .68, .2, .2, CLOTH, sub=1, s=(1, .8, 1.2), bump=.3); m.ball(.14, .66, -.12, .2, CLOTH.but(color="9a8a6a"), sub=1, s=(1, .8, 1.1), bump=.3)
    m.box(.12, .55, .38, .26, .24, .24, BLUE, bev=.015, ry=.3)


@model()
def jersey(m):
    p = [(-.27, 0), (.27, 0), (.27, .1), (.14, .28), (.09, .82), (-.09, .82), (-.14, .28), (-.27, .1)]
    m.prism(p, .98, CONC, axis="x", bev=.02, cut=.35)
    for x in (-.36, -.12, .12, .36):
        m.box(x, .56, .118, .13, .12, .012, HAZ_Y if x in (-.36, .12) else RED, bev=.002, rx=-.09)
        m.box(x, .56, -.118, .13, .12, .012, HAZ_Y if x in (-.36, .12) else RED, bev=.002, rx=.09)
    for x in (-.48, .48):
        m.torus(x, .6, 0, .05, .012, IRON, n=8, k=4, axis="y")


@model()
def hydrant(m):
    m.lathe(0, 0, 0, [(.2, 0), (.2, .06), (.14, .08), (.13, .5), (.17, .53), (.17, .58), (.14, .6), (.12, .72), (.05, .78), (.05, .84), (0, .85)], RED, n=9, soft=35)
    for x, r in ((-.2, .07), (.12, .07)):
        m.cyl(x, .42, 0, r, .1, RED, n=8, axis="x"); m.cyl(x - .015 if x < 0 else x + .09, .42, 0, r + .02, .03, BRONZE, n=6, axis="x")
    m.cyl(0, .4, .1, .085, .1, RED, n=8, axis="z"); m.cyl(0, .4, .19, .105, .035, BRONZE, n=6, axis="z")


@model()
def phonebox(m):
    R = RED.but(streak=.3)
    m.box(0, 0, 0, .94, .12, .94, STONE_D, bev=.02)
    for a in (-1, 1):
        for b in (-1, 1):
            m.box(a * .41, .1, b * .41, .1, 2.0, .1, R, bev=.015)
    for k in range(4):
        with m.at(ry=k * PI / 2):
            m.box(0, .12, .41, .74, .3, .05, R, bev=.012)
            m.box(0, .42, .4, .74, 1.55, .02, GLASS if k else GLASS_D, bev=0)
            for y in (.8, 1.18, 1.56):
                m.box(0, y, .415, .74, .035, .03, R, bev=.005)
            m.box(0, .42, .415, .035, 1.5, .03, R, bev=.005)
            m.box(0, 1.98, .42, .86, .2, .06, R, bev=.012)
            m.box(0, 2.02, .455, .6, .12, .012, LIT_W, bev=0)
    m.box(0, 2.18, 0, .96, .1, .96, R, bev=.03); m.lathe(0, 2.28, 0, [(.42, 0), (.3, .1), (0, .15)], R, n=8)
    m.box(0, 1.0, -.2, .3, .45, .14, STEEL, bev=.02)


@model()
def newsstand(m):
    B = BLUE
    m.box(0, 0, -.05, .86, 1.0, .55, B, bev=.025, cut=.5)
    m.prism([(-.33, 1.0), (.3, 1.0), (-.33, 1.42)], .86, B, axis="x", bev=.02)
    for i in range(3):
        for j in range(2):
            with m.at(-.27 + .27 * i, 1.03 + j * .19, .28 - j * .285, rx=-.983):
                m.box(0, 0, 0, .21, .24, .03, [PAPER, CREAM, ORANGE, PAPER, RED, PAPER][(i + j * 2) % 6], bev=.004)
                m.box(0, .15, .018, .16, .04, .006, HAZ_K, bev=0)
    m.box(0, .5, .235, .6, .34, .02, PAPER, bev=.004); m.box(0, .72, .247, .5, .07, .008, HAZ_K, bev=0); m.box(-.12, .53, .247, .22, .15, .008, STONE_D, bev=0)
    m.box(0, 1.4, -.36, .9, .12, .08, BRONZE_D, bev=.015)
    m.box(.2, 0, .34, .3, .14, .22, PAPER, bev=.01, ry=.2)


@model(seed=9)
def sandbags(m):
    S = Mat("b5a27c", .95, vary=.16, scale=3, wear=.3)
    k = 0
    for row, (n, y, off) in enumerate(((3, .11, 0), (2, .31, .17), (3, .5, 0), (2, .68, .17))):
        for i in range(n):
            for z in ((-.16, .16) if row < 2 else (0,)):
                x = -.36 + i * .36 + off
                k += 1
                m.ball(x, y, z + .02 * ((k * 7) % 3 - 1), .2, S if k % 3 else S.but(color="a3916e"), sub=2, s=(1.02, .56, .82), bump=.12, soft=60)


@model(seed=12)
def rubble(m):
    r = m.rng
    for i in range(16):
        a, d = r.random() * 6.28, .5 * math.sqrt(r.random())
        s = .3 - .2 * d
        m.box(d * math.cos(a), max(0, .3 - d * .55) * r.random(), d * math.sin(a), s * (1 + r.random()), s * .9, s * (.8 + r.random()), [CONC, BRICK, BRICK, CONC_D, STONE][i % 5], bev=.03,
              ry=r.random() * 6, rx=(r.random() - .5) * .9, rz=(r.random() - .5) * .9)
    for a in ((-.3, .1, .1, .1, .62, .3), (.1, .1, -.3, .45, .5, -.1), (0, .2, 0, -.35, .6, -.35)):
        m.rod(a[:3], a[3:], .015, RUSTY, 5)
    m.beam((-.5, .05, .35), (.4, .35, -.1), .1, .05, WOOD_D)


@model()
def firebarrel(m):
    m.lathe(0, 0, 0, [(.3, 0), (.3, .28), (.325, .3), (.325, .34), (.3, .36), (.3, .58), (.325, .6), (.325, .64), (.3, .66), (.3, .86), (.325, .88), (.27, .88), (.26, .6), (0, .6)], RUSTY, n=12, soft=30)
    for i in range(5):
        a = i * 1.26 + .3
        m.box(.302 * math.sin(a), .16, .302 * math.cos(a), .09, .09, .02, LIT.but(color="ff8a2a"), ry=a, bev=0)
    m.cyl(0, .66, 0, .26, .03, Mat("ff6a1e", glow=1, vary=.4, scale=9, wear=0, dirt=0), n=10)
    for a, b in (((-.2, .66, .1), (.2, .98, -.1)), ((.1, .66, .2), (-.12, .96, -.16))):
        m.rod(a, b, .035, WOOD_D, 5)
    fire(m, 0, .66, 0, 1.0)


@model(ao_dist=.5)
def floodlight(m):
    for i in range(3):
        a = i * 2.094
        m.beam((.45 * math.sin(a), 0, .45 * math.cos(a)), (0, .8, 0), .045, .045, HAZ_Y)
    m.cyl(0, .6, 0, .035, 1.35, STEEL, n=7)
    m.box(0, 1.92, 0, 1.0, .06, .06, STEEL_D, bev=.01)
    for x in (-.28, .28):
        with m.at(x, 1.98, .02, rx=.5):
            m.box(0, 0, 0, .46, .34, .16, HAZ_Y, bev=.025); m.box(0, .04, .085, .38, .26, .012, LIT_W, bev=0)
            for k in range(3):
                m.box(-.15 + .15 * k, .04, -.1, .03, .26, .06, STEEL_D, bev=.005)
    m.box(-.05, 0, -.28, .34, .26, .22, STEEL_D, bev=.02); m.tube([(-.05, .2, -.18), (.05, .4, -.1), (0, .8, 0)], .014, RUBBER, n=4)


@model(ao_dist=.5)
def sign_post(m):
    m.cyl(0, 0, 0, .035, 2.3, STEEL, n=7); m.cyl(0, 0, 0, .1, .05, CONC_D, n=8)
    with m.at(0, 1.98, .03, rz=.06):
        m.prism([(-.34, -.13), (.26, -.13), (.38, 0), (.26, .13), (-.34, .13)], .035, GREEN, bev=.008); m.box(-.06, -.03, .02, .42, .055, .012, WHITE, bev=0)
    with m.at(0, 1.66, .03, rz=-.05):
        m.prism([(.34, .12), (-.26, .12), (-.38, 0), (-.26, -.12), (.34, -.12)], .035, BLUE, bev=.008); m.box(.05, -.03, .02, .4, .055, .012, WHITE, bev=0)
    with m.at(0, 1.26, .035, rz=.1):
        m.prism([(-.24, -.15), (.24, -.15), (0, .26)], .03, HAZ_Y, bev=.008); m.box(0, -.05, .02, .05, .16, .01, HAZ_K, bev=0); m.box(0, -.11, .02, .05, .04, .01, HAZ_K, bev=0)


@model(seed=4)
def bus_stop(m):
    for x in (-1.4, 1.4):
        for z in (-.5, .45):
            m.box(x, 0, z, .08, 2.3, .08, TEAL, bev=.015)
    m.box(0, 2.28, 0, 3.05, .1, 1.3, TEAL, bev=.03, rx=.05, cut=.8); m.box(0, 2.2, .62, 3.0, .2, .05, BRONZE_D, bev=.012); m.box(-.1, 2.24, .648, 1.7, .11, .01, LIT_W, bev=0)
    for x in (-1.0, -.33, .33, 1.0):
        m.box(x, 2.375, 0, .06, .04, 1.26, STEEL, bev=.01, rx=.05)
    m.box(-.66, 2.375, .05, .5, .03, .8, GLASS, bev=.01, rx=.05); m.box(.66, 2.375, .05, .5, .03, .8, GLASS, bev=.01, rx=.05)
    for i, (x, z) in enumerate(((-.2, -.3), (.1, .2), (1.25, .3), (-1.3, -.2), (.25, -.45), (-.05, .5))):
        m.ball(x, 2.4, z, .1 + .03 * (i % 3), LEAF_D if i % 2 else LEAF_Y, sub=1, s=(1.3, .35, 1), bump=.4)
    for x in (-.93, 0, .93):
        m.box(x, .35, -.52, .86, 1.75, .025, GLASS if x else GLASS_D, bev=0); m.box(x + .465, .2, -.52, .05, 2.0, .05, STEEL, bev=.01)
    m.box(0, .2, -.52, 2.8, .1, .05, STEEL, bev=.01)
    m.box(-.35, .42, -.25, 1.7, .06, .36, WOOD, bev=.015, cut=.6)
    for x in (-1.05, .35):
        m.box(x, 0, -.25, .06, .42, .3, IRON, bev=.01)
    m.box(1.4, .5, -.02, .06, 1.4, .82, STEEL_D, bev=.015); m.box(1.36, .6, -.02, .03, 1.2, .68, LIT.but(color="e9b56a", glow=.75), bev=0)
    m.box(1.34, .95, -.02, .02, .45, .4, RED, bev=0); m.lathe(1.33, 1.2, -.02, [(.12, 0), (.1, .03), (0, .05)], CREAM, n=8, axis="x")
