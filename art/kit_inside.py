import math
from kit import model
from kit_mats import *
from meshlib import PI, Mat

TILE_W = WHITE.but(rough=.35)


def books(m, x0, x1, y, z, seed=0, d=.2):
    cols = [RED, BLUE, GREEN, CREAM, ORANGE, TEAL, BRONZE_D.but(metal=0, rough=.8)]
    x, k = x0, seed
    while x < x1 - .04:
        w = .035 + .012 * ((k * 5) % 4)
        h = .17 + .03 * ((k * 7) % 4)
        lean = .18 if k % 6 == 5 else 0
        m.box(x + w / 2, y, z, w - .004, h, d, cols[(k * 3) % 7].but(metal=0), bev=0, rz=lean)
        x += w + lean * .2
        k += 1


@model()
def kiosk(m):
    m.prism([(-1, -.55), (-.55, -1), (.55, -1), (1, -.55), (1, .55), (.55, 1), (-.55, 1), (-1, .55)][::-1], .1, WOOD_D, axis="y", bev=.02)
    o = [(-.95, -.52), (-.52, -.95), (.52, -.95), (.95, -.52), (.95, .52), (.52, .95), (-.52, .95), (-.95, .52)][::-1]
    m.prism(o, .82, TEAL, axis="y", y=.1, bev=.02, cut=.5); m.prism([(a * 1.06, b * 1.06) for a, b in o], .06, CREAM, axis="y", y=.92, bev=.015)
    m.prism([(a * .72, b * .72) for a, b in o], .02, HAZ_K, axis="y", y=.985, bev=0)
    for x in (-.8, .8):
        for z in (-.42, .42):
            m.box(x, .95, z, .07, 1.25, .07, BRONZE_D, bev=.012)
    m.prism([(a * 1.1, b * 1.1) for a, b in o], .2, RED.but(metal=0), axis="y", y=2.16, bev=.03, cut=.5); m.prism([(a * .8, b * .8) for a, b in o], .12, CREAM, axis="y", y=2.36, bev=.03)
    for k in range(4):
        with m.at(ry=k * PI / 2):
            m.box(0, 2.19, 1.05, .86, .13, .012, LIT.but(glow=.8), bev=0); m.box(0, .3, .955, .7, .42, .02, CREAM, bev=.005)
            for i in range(4):
                m.lathe(-.36 + .24 * i, .98, .72, [(.05, 0), (.06, .12), (.045, .17), (.05, .2), (0, .21)], [ORANGE, LEAF_Y, RED, BLUE][(i + k) % 4], n=6)
    m.box(.25, .98, -.1, .34, .3, .26, STEEL_D, bev=.02); m.lathe(-.3, .98, .05, [(.16, 0), (.18, .3), (.1, .38), (0, .4)], GLASS, n=9)
    m.ball(0, 2.62, 0, .2, LIT.but(color="ffd9a0", glow=.8), sub=2)


@model()
def shelf(m):
    for x in (-.47, .47):
        m.box(x, 0, 0, .05, 1.65, .46, STEEL.but(color="b3b6b2"), bev=.008)
    m.box(0, .05, -.21, .92, 1.58, .02, STEEL.but(color="a3a6a2"), bev=0)
    goods = [RED, CREAM, BLUE, ORANGE, GREEN, LEAF_Y, TEAL]
    for r in range(4):
        y = .08 + r * .42
        m.box(0, y, 0, .92, .035, .46, CREAM, bev=.006); m.box(0, y - .005, .235, .92, .055, .012, [RED, BLUE, RED, ORANGE][r].but(metal=0), bev=0)
        x, k = -.4, r * 3
        while x < .38:
            k += 1
            if (k * 7 + r) % 6 == 0:
                x += .13; continue
            c = goods[(k * 3 + r) % 7].but(metal=0)
            if (k + r) % 3 == 0:
                m.cyl(x + .05, y + .035, .08, .05, .15, c, n=7); m.cyl(x + .05, y + .07, .08, .052, .06, PAPER, n=7, cap=False); x += .13
            else:
                w = .1 + .03 * (k % 2)
                m.box(x + w / 2, y + .035, .05, w - .01, .2 + .06 * (k % 3), .22, c, bev=0); m.box(x + w / 2, y + .09, .163, w * .6, .07, .004, PAPER, bev=0); x += w + .01
    m.box(0, 1.65, 0, 1.0, .04, .5, STEEL.but(color="b3b6b2"), bev=.008)


@model()
def clothes_rack(m):
    for x in (-.45, .45):
        m.box(x, .05, 0, .04, .03, .46, STEEL, bev=.006); m.rod((x, .06, 0), (x, 1.45, 0), .018, STEEL, 6)
        for z in (-.2, .2):
            m.cyl(x - .02, .03, z, .03, .04, RUBBER, n=6, axis="x")
    m.rod((-.47, 1.45, 0), (.47, 1.45, 0), .018, STEEL, 6)
    cs = [RED, CREAM, BLUE, ORANGE, TEAL, PAPER, GREEN, RED.but(color="8a4766")]
    for i, c in enumerate(cs):
        x = -.36 + i * .1 + (.02 if i > 4 else 0)
        c = c.but(metal=0, rough=.95, rust=0)
        L = .7 + .14 * ((i * 5) % 3)
        with m.at(x, 1.4, 0, ry=.12 * ((i * 3) % 3 - 1)):
            m.prism([(-.21, -.12), (0, -.03), (.21, -.12), (.3, -.45), (.22, -.48), (.17, -.3), (.2, -L), (-.2, -L), (-.17, -.3), (-.22, -.48), (-.3, -.45)][::-1], .055, c, axis="x", bev=.012)
            m.rod((0, -.05, 0), (0, .05, 0), .008, STEEL, 4)


@model()
def mannequin(m):
    S = CREAM.but(rough=.45, streak=0, dirt=0)
    m.cyl(0, 0, 0, .24, .03, STEEL, n=12, bev=.008); m.rod((0, .03, -.05), (0, .7, 0), .015, STEEL, 5)
    for s in (-1, 1):
        m.lathe(s * .09, .04, .02 * s, [(.05, 0), (.045, .1), (.07, .4), (.095, .75), (.09, .85)], S, n=7)
        m.box(s * .09, .03, .05 + .02 * s, .08, .05, .2, S, bev=.02)
    m.lathe(0, .82, 0, [(.17, 0), (.18, .06), (.125, .22), (.18, .46), (.15, .56), (.055, .62), (.05, .7)], S, n=9)
    m.lathe(0, .72, 0, [(.3, 0), (.14, .32), (.185, .55), (.15, .665), (.07, .7)], RED.but(metal=0, rust=0, color="b5476a", rough=.95), n=10)
    m.ball(0, 1.63, 0, .1, S, sub=2, s=(.85, 1.2, 1))
    m.tube([(.18, 1.36, 0), (.3, 1.14, .02), (.2, .95, .14)], .038, S, n=6, r2=.028); m.tube([(-.18, 1.36, 0), (-.3, 1.16, 0), (-.38, .95, .1)], .038, S, n=6, r2=.028)


@model(seed=3)
def plant_pot(m):
    m.lathe(0, 0, 0, [(.22, 0), (.32, .4), (.35, .42), (.35, .5), (.29, .5), (.28, .43), (0, .43)], CREAM.but(rough=.4), n=10); m.cyl(0, .43, 0, .28, .02, SOIL, n=10)
    for i in range(9):
        a = i * 2.4
        L, H = .3 + .05 * (i % 3), .55 + .1 * (i % 4)
        c = LEAF if i % 2 else LEAF_D
        with m.at(0, .44, 0, ry=a):
            m.tube([(0, 0, 0), (L * .5, H * .7, 0), (L, H, 0)], .014, LEAF_D, n=4)
            m.faces([(L * .75, H * .85, 0), (L * 1.0, H + .06, -.13), (L * 1.55, H - .02, 0), (L * 1.0, H + .06, .13), (L * 1.05, H, 0)], [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)], c, double=True, soft=20)


@model()
def counter(m):
    m.box(0, 0, 0, 1.0, .08, .5, HAZ_K, bev=.01); m.box(0, .08, 0, 1.0, .82, .54, WOOD, bev=.012, cut=.5)
    for x in (-.25, .25):
        m.box(x, .16, .275, .44, .62, .02, WOOD_L, bev=.01)
    m.box(0, .9, .01, 1.02, .05, .62, CREAM.but(rough=.4, streak=0), bev=.012)
    m.box(-.2, .95, -.02, .38, .12, .36, STEEL_D, bev=.02); m.box(-.2, 1.06, -.14, .34, .2, .08, STEEL_D, bev=.02, rx=-.3); m.box(-.2, 1.1, -.085, .24, .1, .012, LIT_G, bev=0, rx=-.3)
    for i in range(6):
        m.box(-.29 + .09 * (i % 3), 1.065, .03 + .07 * (i // 3), .06, .02, .05, CREAM, bev=0)
    m.box(.3, .95, .05, .22, .16, .2, PAPER, bev=.01); m.lathe(.3, 1.02, .28, [(.05, 0), (.05, .02), (.03, .05), (0, .06)], BRONZE, n=8)


@model()
def vending(m):
    R = RED.but(streak=.2)
    m.box(0, .06, 0, .94, 1.82, .74, R, bev=.035, cut=.6); m.box(0, 0, 0, .86, .07, .66, HAZ_K, bev=0)
    m.box(-.12, .55, .372, .6, 1.2, .02, LIT_C.but(color="cfeef0", glow=.55), bev=0)
    cs = [ORANGE, LEAF_Y, BLUE, CREAM, RED, TEAL]
    for r in range(5):
        m.box(-.12, .6 + r * .23, .39, .58, .02, .03, STEEL, bev=0)
        for i in range(5):
            if (i + r * 3) % 7:
                m.cyl(-.35 + i * .115, .62 + r * .23, .4, .038, .14, cs[(i + r) % 6].but(metal=0), n=6)
    m.box(-.12, .22, .375, .58, .2, .03, HAZ_K, bev=.01); m.box(.33, .55, .375, .2, 1.2, .02, STEEL, bev=.01)
    m.box(.33, 1.45, .39, .14, .16, .012, LIT_G, bev=0)
    for i in range(6):
        m.box(.29 + .08 * (i % 2), 1.15 + .08 * (i // 2), .39, .05, .05, .015, CREAM, bev=0)
    m.box(0, 1.76, .38, .84, .1, .015, LIT_W, bev=0)
    for k in range(4):
        m.box(0, 1.885, -.24 + k * .14, .7, .015, .05, HAZ_K, bev=0)


@model()
def bench_mall(m):
    for x in (-.36, .36):
        m.box(x, 0, 0, .1, .36, .46, BRONZE_D, bev=.02)
    for k in range(4):
        m.box(0, .36, -.2 + k * .135, 1.0, .06, .12, WOOD_L if k % 2 else WOOD, bev=.012, cut=.4)
    m.box(.22, .42, .02, .3, .34, .2, RED.but(metal=0, rough=.95), bev=.05, ry=.4); m.tube([(.12, .74, .02), (.2, .9, .04), (.3, .74, .06)], .012, BRONZE, n=4)


@model()
def bed(m):
    for x in (-.44, .44):
        for z in (-.86, .86):
            m.box(x, 0, z, .07, .5 + (.42 if z < 0 else .1), .07, WOOD_D, bev=.012)
    m.box(0, .5, -.88, .86, .34, .04, WOOD, bev=.015); m.box(0, .22, .88, .86, .3, .04, WOOD, bev=.015); m.box(0, .22, 0, .92, .12, 1.72, WOOD_D, bev=.012)
    m.box(0, .33, 0, .88, .17, 1.7, CREAM.but(rough=.95), bev=.05); m.box(0, .5, -.62, .62, .12, .34, WHITE.but(rough=.95), bev=.055, ry=.08)
    m.box(.02, .47, .22, .95, .07, 1.24, BLUE.but(metal=0, rough=.95, rust=0), bev=.03, cut=.35)
    for k in range(4):
        for i in range(3):
            if (i + k) % 2:
                m.box(-.29 + .31 * i, .538, -.22 + .3 * k, .28, .012, .27, CREAM if k % 2 else ORANGE.but(metal=0), bev=0)
    m.box(.44, .2, .2, .05, .3, 1.1, BLUE.but(metal=0, rough=.95), bev=.015)


@model()
def table(m):
    for x in (-.42, .42):
        for z in (-.36, .36):
            m.box(x, 0, z, .07, .7, .07, WOOD_D, bev=.012)
    m.box(0, .62, 0, .9, .08, .78, WOOD_D, bev=.01)
    for k in range(5):
        m.box(0, .7, -.36 + k * .18, 1.0, .04, .17, WOOD, bev=.008, cut=.5)
    m.cyl(-.2, .74, .12, .12, .015, WHITE, n=10); m.cyl(-.2, .755, .12, .08, .008, ORANGE.but(metal=0), n=8)
    m.lathe(.2, .74, -.1, [(.07, 0), (.09, .1), (.05, .2), (.06, .24), (0, .2)], BLUE, n=8)
    for i in range(5):
        a = i * 1.256
        m.rod((.2, .95, -.1), (.2 + .1 * math.cos(a), 1.12, -.1 + .1 * math.sin(a)), .008, LEAF_D, 3); m.ball(.2 + .1 * math.cos(a), 1.13, -.1 + .1 * math.sin(a), .04, LEAF_Y if i % 2 else RED, sub=1)
    m.box(.28, .74, .22, .18, .01, .24, PAPER, bev=0, ry=.4)


@model()
def chair(m):
    for x in (-.19, .19):
        m.beam((x, 0, .19), (x, .45, .17), .045, .045, WOOD_D); m.beam((x, 0, -.22), (x, .93, -.23), .045, .045, WOOD_D)
    m.box(0, .44, -.02, .44, .045, .44, WOOD, bev=.012); m.box(0, .485, -.01, .36, .035, .36, RED.but(metal=0, rough=.95), bev=.015)
    for y in (.62, .76, .86):
        m.box(0, y, -.23, .36, .065, .025, WOOD, bev=.008)


@model()
def sofa(m):
    C = Mat("5f7f86", .95, vary=.12, wear=.35, edge="93aeb0")
    for x in (-.42, .42):
        for z in (-.33, .33):
            m.box(x, 0, z, .06, .1, .06, WOOD_D, bev=.01)
    m.box(0, .08, 0, .98, .24, .8, C, bev=.04); m.box(0, .3, -.3, .98, .5, .22, C, bev=.08, rx=-.08, cut=.4)
    for x in (-.43, .43):
        m.box(x, .1, .02, .15, .48, .78, C, bev=.06)
    m.box(0, .32, .06, .7, .15, .56, C.but(color="6e9096"), bev=.055, cut=.35); m.box(-.17, .46, -.12, .32, .3, .11, ORANGE.but(metal=0, rough=.95), bev=.045, rx=-.35, rz=.15)
    m.box(.2, .47, .1, .3, .025, .62, CREAM.but(rough=.95), bev=.01, ry=.1)


@model()
def fridge(m):
    F = CREAM.but(color="cfd8cf", rough=.35, rust=.1, streak=.2)
    m.box(0, .05, 0, .76, 1.72, .68, F, bev=.05, cut=.6); m.box(0, 0, 0, .68, .06, .6, HAZ_K, bev=0)
    m.box(0, .1, .35, .74, 1.05, .05, F, bev=.025); m.box(0, 1.19, .35, .74, .55, .05, F, bev=.025)
    for y, h in ((.75, .32), (1.25, .26)):
        m.box(.28, y, .4, .04, h, .04, STEEL, bev=.01)
    for x, y, c in ((-.2, .95, RED), (-.08, .8, LEAF_Y), (-.22, 1.5, BLUE)):
        m.box(x, y, .378, .06, .06, .01, c, bev=0)
    m.box(-.1, .86, .378, .2, .24, .005, PAPER, bev=0, rz=.06); m.box(-.12, 1.77, .05, .4, .2, .3, WOOD, bev=.02)
    m.lathe(.22, 1.77, .1, [(.06, 0), (.09, .1), (.05, .2), (0, .2)], TEAL, n=7)


@model()
def stove(m):
    m.box(0, .04, 0, .7, .84, .6, WHITE.but(rough=.35, rust=.12), bev=.02, cut=.5); m.box(0, .88, 0, .7, .03, .6, STEEL_D, bev=.01)
    for x in (-.17, .17):
        for z in (-.14, .14):
            m.torus(x, .92, z, .095, .014, IRON, n=10, k=4); m.cyl(x, .905, z, .04, .012, HAZ_K, n=7)
    m.box(0, .2, .305, .54, .42, .02, STEEL_D, bev=.01); m.box(0, .28, .318, .4, .24, .01, LIT.but(color="d9762c", glow=.35), bev=0); m.rod((-.24, .67, .35), (.24, .67, .35), .014, STEEL, 5)
    for i in range(5):
        m.cyl(-.24 + .12 * i, .79, .3, .028, .035, HAZ_K if i != 2 else RED, n=7, axis="z")
    m.box(0, .9, -.28, .7, .16, .04, WHITE, bev=.01)
    m.lathe(-.17, .93, .14, [(.1, 0), (.11, .02), (.11, .14), (.095, .14), (.09, .04), (0, .04)], RED, n=10); m.rod((-.07, 1.03, .14), (.12, 1.05, .22), .014, WOOD_D, 5)
    m.lathe(.17, .93, -.14, [(.11, 0), (.12, .1), (.05, .17), (.02, .2), (0, .21)], TEAL, n=9)


@model()
def wardrobe(m):
    m.box(0, 0, 0, .96, .1, .54, WOOD_D, bev=.015); m.box(0, .1, -.01, .98, 1.8, .52, WOOD, bev=.02, cut=.55); m.box(0, 1.9, 0, 1.06, .08, .6, WOOD_D, bev=.02)
    for s in (-1, 1):
        m.box(s * .24, .16, .26, .45, 1.68, .03, WOOD, bev=.01)
        m.box(s * .24, .26, .278, .32, .62, .015, WOOD_L, bev=.008); m.box(s * .24, .98, .278, .32, .74, .015, WOOD_L, bev=.008); m.ball(s * .05, .95, .3, .022, BRONZE, sub=1)
    m.box(-.15, 1.98, 0, .5, .2, .36, BLUE, bev=.03); m.box(-.15, 2.07, .19, .1, .03, .02, BRONZE, bev=0)


@model()
def desk(m):
    m.box(0, .7, 0, 1.0, .045, .62, WOOD, bev=.01, cut=.5); m.box(.31, .05, 0, .34, .65, .56, WOOD_D, bev=.015); m.box(-.46, 0, 0, .05, .7, .56, WOOD_D, bev=.01)
    for k in range(3):
        m.box(.31, .1 + k * .2, .29, .3, .18, .02, WOOD_L, bev=.008); m.box(.31, .18 + k * .2, .305, .1, .02, .02, BRONZE, bev=0)
    m.box(-.12, .745, -.16, .2, .02, .14, PLASTIC, bev=0); m.box(-.12, .76, -.18, .04, .1, .03, PLASTIC, bev=0); m.box(-.12, .84, -.17, .48, .32, .04, PLASTIC, bev=.012); m.box(-.12, .87, -.147, .42, .26, .008, LIT_C.but(glow=.5), bev=0)
    m.box(-.14, .745, .1, .38, .02, .14, CREAM, bev=.005); m.box(.25, .745, .08, .22, .05, .28, PAPER, bev=0, ry=.2); m.lathe(.38, .745, -.18, [(.04, 0), (.045, .1), (.035, .1), (0, .02)], RED, n=7)


@model()
def locker(m):
    for i, c in enumerate((BLUE, BLUE.but(color="4a7f9c"), BLUE)):
        x = -.29 + i * .29
        m.box(x, .06, 0, .28, 1.78, .46, c.but(rust=.2), bev=.012, cut=.6)
        for y, h in ((.1, .82), (.96, .82)):
            m.box(x, y, .235, .24, h, .02, c.but(color="4f86a3", rust=.22), bev=.008)
            for k in range(3):
                m.box(x, y + h - .12 - k * .05, .248, .14, .018, .008, HAZ_K, bev=0)
            m.box(x + .08, y + h * .45, .25, .025, .09, .02, STEEL, bev=0)
    m.box(0, 0, 0, .84, .07, .42, HAZ_K, bev=0); m.ball(-.2, 1.94, .02, .17, CANVAS, sub=1, s=(1.4, .7, .9), bump=.3)


@model()
def bookshelf(m):
    for x in (-.47, .47):
        m.box(x, 0, 0, .05, 1.85, .34, WOOD_D, bev=.01)
    m.box(0, .03, -.155, .92, 1.8, .02, WOOD_D, bev=0)
    for r in range(5):
        y = .04 + r * .37
        m.box(0, y, 0, .9, .035, .33, WOOD, bev=.006)
        if r == 2:
            books(m, -.43, .08, y + .035, .03, r * 5); m.lathe(.26, y + .035, .02, [(.07, 0), (.1, .1), (.05, .18), (0, .2)], BRONZE, n=8)
        else:
            books(m, -.43 + (.1 if r == 3 else 0), .43 - (.14 if r == 1 else 0), y + .035, .03, r * 5 + 1)
    m.box(0, 1.85, 0, 1.0, .05, .37, WOOD_D, bev=.012)


@model()
def bathtub(m):
    P = WHITE.but(rough=.25, rust=.12)
    def ov(sx, sz):
        return [(sx * math.sin(2 * PI * i / 14), sz * math.cos(2 * PI * i / 14)) for i in range(14)]
    vs, fs = [], []
    for sx, sz, y in ((.3, .58, .1), (.4, .72, .3), (.44, .78, .55), (.49, .83, .58), (.49, .83, .62), (.4, .74, .62), (.36, .68, .35), (.26, .55, .22)):
        vs += [(a, y, b) for a, b in ov(sx, sz)]
    for r in range(7):
        for i in range(14):
            fs.append((r * 14 + i, r * 14 + (i + 1) % 14, (r + 1) * 14 + (i + 1) % 14, (r + 1) * 14 + i))
    fs.append(tuple(7 * 14 + i for i in range(14)))
    m.faces(vs, fs, P, soft=40)
    m.faces([(a, .4, b) for a, b in ov(.37, .69)], [tuple(range(14))], Mat("6f9a8c", .12, .1, wear=0, dirt=0))
    for x in (-.28, .28):
        for z in (-.5, .5):
            m.lathe(x, 0, z, [(.05, 0), (.03, .06), (.06, .16), (0, .18)], BRONZE, n=6)
    m.tube([(0, .1, -.86), (0, .8, -.86), (0, .84, -.76), (0, .76, -.68)], .025, BRONZE, n=6)
    for x in (-.1, .1):
        m.cyl(x, .72, -.86, .035, .03, BRONZE, n=6)
    m.ball(.1, .42, .2, .06, HAZ_Y, sub=1, s=(1.2, .8, 1)); m.ball(.15, .49, .2, .035, HAZ_Y, sub=1)


@model()
def tv(m):
    m.box(0, 0, 0, .98, .42, .42, WOOD, bev=.015, cut=.5)
    for x in (-.24, .24):
        m.box(x, .06, .215, .44, .3, .015, WOOD_L, bev=.008); m.ball(x * .2, .22, .235, .018, BRONZE, sub=1)
    m.box(0, .44, -.02, .74, .52, .32, WOOD_D, bev=.04); m.box(0, .44, -.2, .5, .4, .14, PLASTIC, bev=.05)
    m.box(-.07, .5, .142, .52, .4, .02, LIT_C.but(color="a5d9e6", glow=.6), bev=.008)
    for k in range(3):
        m.box(-.07, .56 + .11 * k, .154, .5, .012, .004, LIT_W.but(glow=.8), bev=0)
    for y in (.82, .7):
        m.cyl(.28, y, .14, .035, .025, BRONZE, n=8, axis="z")
    m.box(.28, .52, .145, .1, .1, .01, HAZ_K, bev=0)
    m.rod((0, .96, -.05), (-.22, 1.32, -.08), .008, STEEL, 4); m.rod((0, .96, -.05), (.18, 1.36, -.08), .008, STEEL, 4); m.ball(0, .97, -.05, .04, PLASTIC, sub=1)
