"""Wall panels: 1 m wide, 2.7 m high, facing +Z from a back plane at z = 0. Copies sit side by side, so nothing marks the seams."""
import math
from kit import add, model
from kit_mats import *
from meshlib import PI, Mat

H = 2.7
WALL = dict(dirt=.5)
PL = Mat("d8c7a3", .92, vary=.08, scale=1.3, wear=.3, streak=.0, dirt=.6)
SID = Mat("8fb0ae", .8, vary=.05, wear=.35, dirt=.6)
MET = Mat("8c9c9c", .55, .3, vary=.08, wear=.4, rust=.14, dirt=.6)
SHOP = Mat("4f7f78", .5, .08, vary=.05, wear=.5, dirt=.5, edge="9fc9bd")
CON = Mat("a6a69d", .92, vary=.09, wear=.35, dirt=.6)
BRK = [Mat("a9614a", .9, vary=.05, wear=0, dirt=.6), Mat("9a5340", .9, vary=.05, wear=0, dirt=.6), Mat("b5715a", .9, vary=.05, wear=0, dirt=.6), Mat("8a4b3c", .9, vary=.05, wear=0, dirt=.6)]
MORT = Mat("8d8478", .95, vary=.05, wear=0, dirt=.6)
TRIMS = {"brick": STONE, "plaster": WOOD_D.but(color="7d5b41"), "siding": WHITE, "metal": STEEL_D, "shop": BRONZE_D, "concrete": CONC_D}


def quad(m, x0, y0, x1, y1, z, mat, top=0.0):
    """Flat piece facing +z, with an optional top lip going back so it catches light."""
    vs = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    fs = [(0, 1, 2, 3)]
    if top:
        vs += [(x1, y1, z - top), (x0, y1, z - top)]
        fs.append((3, 2, 4, 5))
    m.faces(vs, fs, mat, soft=10)


def slab(m, mat, z=.05, hole=None, cut=.55):
    """Wall face with an optional opening (x0, y0, x1, y1), plus reveals and the top edge."""
    ys = sorted({0, .55, 1.1, 1.65, 2.2, H} | ({hole[1], hole[3]} if hole else set()))
    xs = sorted({-.5, 0, .5} | ({hole[0], hole[2]} if hole else set()))
    vs = [(x, y, z) for y in ys for x in xs]
    k, fs = len(xs), []
    for j in range(len(ys) - 1):
        for i in range(k - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if hole and hole[0] < cx < hole[2] and hole[1] < cy < hole[3]:
                continue
            a = j * k + i
            fs.append((a, a + 1, a + 1 + k, a + k))
    m.faces(vs, fs, mat, soft=10)
    m.faces([(-.5, H, z), (.5, H, z), (.5, H, 0), (-.5, H, 0)], [(0, 1, 2, 3)], mat)
    if hole:
        x0, y0, x1, y1 = hole
        b = .004
        for q in (((x0, y0, z), (x0, y1, z), (x0, y1, b), (x0, y0, b)), ((x1, y1, z), (x1, y0, z), (x1, y0, b), (x1, y1, b)), ((x0, y0, b), (x1, y0, b), (x1, y0, z), (x0, y0, z)), ((x0, y1, z), (x1, y1, z), (x1, y1, b), (x0, y1, b))):
            m.faces(q, [(0, 1, 2, 3)], mat.but(dirt=0))


def bricks(m, hole=None, z=.06, skip=()):
    ch = .1705
    rows = int(round((H - .26) / ch))
    for r in range(rows):
        y0, y1 = .26 + r * ch + .012, .26 + (r + 1) * ch
        ed = [-.5, -.17, .17, .5] if r % 2 else [-.5, -.335, 0, .335, .5]
        for i in range(len(ed) - 1):
            a, b = ed[i], ed[i + 1]
            end = i in (0, len(ed) - 2)
            x0, x1 = a + (0 if a == -.5 and not r % 2 else .007), b - (0 if b == .5 and not r % 2 else .007)
            if hole:
                if y1 > hole[1] and y0 < hole[3]:
                    if x0 >= hole[0] - .02 and x1 <= hole[2] + .02:
                        continue
                    if x0 < hole[0] < x1:
                        x1 = hole[0]
                    elif x0 < hole[2] < x1:
                        x0 = hole[2]
                    if x1 - x0 < .03:
                        continue
            if (r, i) in skip:
                continue
            c = BRK[(r * 2) % 4] if end and not r % 2 else BRK[(r * 5 + i * 3) % 4]
            quad(m, x0, y0, x1, y1, z + .006 * ((r * 7 + i * 5) % 3 - 1), c, top=.014)


def base(m, skin, hole=None):
    t = TRIMS[skin]
    if skin == "brick":
        slab(m, MORT, .046, hole); bricks(m, hole)
        quad(m, -.5, 0, .5, .25, .085, STONE_D.but(wear=0), top=.04); quad(m, -.5, 2.58, .5, H, .1, STONE.but(wear=0), top=.1); quad(m, -.5, 2.5, .5, 2.58, .075, STONE_D.but(wear=0))
    elif skin == "plaster":
        slab(m, PL, .05, hole)
        quad(m, -.5, 0, .5, .32, .075, STONE_D.but(wear=0), top=.03); quad(m, -.5, 2.54, .5, H, .1, t.but(wear=0), top=.1); quad(m, -.5, 2.5, .5, 2.54, .07, t.but(wear=0, color="5f4330"))
    elif skin == "siding":
        slab(m, SID.but(color="6f8f8d"), .03, hole)
        n = 15
        for i in range(n):
            y0, y1 = .2 + i * 2.32 / n, .2 + (i + 1) * 2.32 / n
            for a, b in ([(-.5, .5)] if not hole or y1 <= hole[1] + .02 or y0 >= hole[3] - .02 else [(-.5, hole[0]), (hole[2], .5)]):
                c = SID if (i * 7) % 5 else SID.but(color="86a5a3")
                m.faces([(a, y0, .078), (b, y0, .078), (b, y1, .05), (a, y1, .05), (a, y0, .045), (b, y0, .045)], [(0, 1, 2, 3), (4, 5, 1, 0)], c, soft=10)
        quad(m, -.5, 0, .5, .2, .08, STONE_D.but(wear=0), top=.03); quad(m, -.5, 2.52, .5, H, .1, WHITE.but(wear=0), top=.1)
    elif skin == "metal":
        slab(m, MET, .03, hole)
        n = 5
        for i in range(n):
            x = -.5 + (i + .5) / n
            for y0, y1 in ([(.18, 2.56)] if not hole or x + .05 < hole[0] or x - .05 > hole[2] else [(.18, hole[1]), (hole[3], 2.56)]):
                vs, k = [], 4
                for j in range(4):
                    y = y0 + (y1 - y0) * j / 3
                    vs += [(x - .06, y, .03), (x - .035, y, .078), (x + .035, y, .078), (x + .06, y, .03)]
                m.faces(vs, [(j * 4 + q, j * 4 + q + 1, j * 4 + q + 5, j * 4 + q + 4) for j in range(3) for q in range(3)], MET, soft=10)
        quad(m, -.5, 0, .5, .18, .085, CONC_D.but(wear=0), top=.04); quad(m, -.5, 2.56, .5, H, .1, STEEL_D.but(wear=0), top=.1)
    elif skin == "shop":
        slab(m, SHOP, .045, hole)
        quad(m, -.5, 0, .5, .12, .085, STONE_D.but(wear=0), top=.03); quad(m, -.5, 2.6, .5, H, .1, BRONZE_D.but(wear=0), top=.1)
        quad(m, -.5, 2.24, .5, 2.6, .085, CREAM.but(wear=0), top=.0); quad(m, -.5, 2.2, .5, 2.24, .1, BRONZE.but(wear=0), top=.05)
    else:
        slab(m, CON, .06, hole)
        for y in (.9, 1.8):
            if not hole:
                quad(m, -.5, y - .012, .5, y + .012, .062, CONC_D.but(color="6d6d67", wear=0))
        quad(m, -.5, 0, .5, .16, .085, CONC_D.but(wear=0), top=.03); quad(m, -.5, 2.6, .5, H, .1, CONC.but(wear=0), top=.1)


def window(m, skin, lit, x0=-.36, y0=.95, x1=.36, y1=2.2):
    t = TRIMS[skin]
    g = LIT.but(color="f2a94c", glow=.8) if lit else GLASS_D.but(color="4d6c7b")
    w, h, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
    quad(m, x0, y0, x1, y1, .008, g)
    if lit:  # curtains and somebody's lamp
        for s in (-1, 1):
            m.faces([(cx + s * w * .5, y0, .014), (cx + s * w * .28, y0, .014), (cx + s * w * .16, y1, .014), (cx + s * w * .5, y1, .014)], [(0, 1, 2, 3)] if s < 0 else [(1, 0, 3, 2)], LIT.but(color="c4682f", glow=.45))
    else:
        m.faces([(x0 + w * .1, y0, .012), (x0 + w * .3, y0, .012), (x0 + w * .75, y1, .012), (x0 + w * .55, y1, .012)], [(0, 1, 2, 3)], GLASS_D.but(color="7fa2b0"))
    f = t if skin not in ("shop",) else BRONZE_D
    fr = .055
    for bx, by, bw, bh in ((x0, y0, fr, h), (x1 - fr, y0, fr, h), (x0, y1 - fr, w, fr), (x0, y0, w, fr), (cx - .018, y0, .036, h), (x0, cy - .018, w, .036)):
        m.box(bx + bw / 2, by, .025, bw, bh, .045, f, bev=0)
    m.box(cx, y0 - .07, .085, w + .16, .07, .13, STONE if skin != "siding" else WHITE, bev=.012)
    if skin in ("brick", "concrete"):
        m.box(cx, y1, .07, w + .14, .15, .07, STONE, bev=.012)
    if skin == "brick":
        m.box(cx, y1 - .005, .085, .12, .19, .07, STONE_D, bev=.012)
    if skin in ("plaster", "siding"):
        c = GREEN.but(color="4d7a63") if skin == "plaster" else RED.but(color="a24a3a", metal=0)
        for s in (-1, 1):
            sx = cx + s * (w / 2 + .07)
            m.box(sx, y0, .075, .125, h, .03, c, bev=.006)
            for k in range(5):
                m.box(sx, y0 + .1 + k * h * .18, .094, .09, .025, .01, c.but(color=tuple(v * .75 for v in c.color)), bev=0)
        m.box(cx, y1, .07, w + .1, .07, .06, t, bev=.01)
    if skin == "plaster" and lit:
        m.box(cx, y0 - .03, .16, w, .13, .13, WOOD, bev=.01)
        for i in range(5):
            m.ball(cx - .28 + .14 * i, y0 + .13, .17, .075, [LEAF, RED, LEAF_Y][i % 3].but(metal=0), sub=1, bump=.4)
    if skin == "metal":
        for k in range(3):
            m.rod((x0 + .18 + k * .18, y0, .05), (x0 + .18 + k * .18, y1, .05), .01, IRON, 4)


def make(skin, var):
    def fn(m):
        t = TRIMS[skin]
        if var in ("window", "lit"):
            if skin == "shop":
                x0, y0, x1, y1 = -.46, .42, .46, 2.18
                base(m, skin, (x0, y0, x1, y1))
                lit = var == "lit"
                quad(m, x0, y0, x1, y1, .006, (LIT.but(color="e8a04a", glow=.7) if lit else GLASS_D.but(color="3f5964")))
                # things on show behind the glass
                m.box(0, y0, .03, .92, .1, .05, WOOD, bev=0)
                for x, h, c in ((-.3, .5, RED), (-.08, .32, CREAM), (.12, .62, BLUE), (.32, .4, ORANGE)):
                    m.box(x, y0 + .1, .026, .14, h, .03, c.but(metal=0), bev=.008)
                if not lit:
                    m.faces([(-.4, y0, .05), (-.18, y0, .05), (.3, y1, .05), (.08, y1, .05)], [(0, 1, 2, 3)], GLASS_D.but(color="86a5b0"))
                for x in (x0 + .02, x1 - .02):
                    m.box(x, y0, .03, .05, y1 - y0, .07, BRONZE_D, bev=0)
                m.box(0, y1 - .32, .02, .92, .03, .04, BRONZE_D, bev=0); m.box(0, y0 - .04, .07, 1.0, .05, .08, BRONZE, bev=0)
                quad(m, -.4, .16, .4, .36, .055, SHOP.but(color="5f948c", wear=0))
                for i in range(4):
                    m.box(-.375 + i * .25, 2.02, .16, .25, .16, .02, (RED if i % 2 else CREAM).but(metal=0, rough=.95), bev=0, rx=.0)
                    m.faces([(-.5 + i * .25, 2.18, .17), (-.25 + i * .25, 2.18, .17), (-.25 + i * .25, 2.32, .08), (-.5 + i * .25, 2.32, .08)], [(0, 1, 2, 3)], (RED if i % 2 else CREAM).but(metal=0, rough=.95), double=True)
            else:
                hole = (-.36, .95, .36, 2.2)
                base(m, skin, hole); window(m, skin, var == "lit")
        elif var == "plain":
            base(m, skin)
            if skin == "shop":
                quad(m, -.4, .3, .4, 2.05, .052, SHOP.but(color="5b8f87", wear=0), top=.01); quad(m, -.33, .37, .33, 1.98, .056, SHOP.but(wear=0))
            if skin == "concrete":
                for x in (-.25, .25):
                    for y in (.45, 1.35, 2.2):
                        m.cyl(x, y, .055, .025, .008, CONC_D.but(color="5f5f5a"), n=7, axis="z")
            if skin == "plaster":
                m.faces([(-.3, .7, .052), (.05, .62, .052), (.22, .9, .052), (-.1, 1.05, .052)], [(0, 1, 2, 3)], PL.but(color="c7b48e"))
        elif var == "worn":
            base(m, skin)
            r = m.rng
            if skin == "brick":
                for (x, y, w, h) in ((-.18, 1.2, .34, .5), (.2, .9, .22, .3)):
                    quad(m, x - w / 2, y, x + w / 2, y + h, .071, MORT.but(color="6d655b"))
                for i in range(4):
                    m.box(-.3 + .2 * i, 0, .16 + .05 * (i % 2), .16, .08, .1, BRK[i], ry=i, bev=.01)
                m.tube([(.36, .3, .09), (.3, .9, .1), (.38, 1.5, .1), (.2, 2.1, .09)], .018, BARK, n=4)
                for i in range(12):
                    m.ball(.33 + .1 * math.sin(i * 2.4), .35 + i * .16, .11, .085, LEAF if i % 3 else LEAF_D, sub=1, s=(1, 1, .4), bump=.6)
            elif skin == "plaster":  # plaster fallen away from the brick
                poly = [(-.4, .5), (-.05, .4), (.3, .62), (.36, 1.15), (.12, 1.5), (-.22, 1.38), (-.42, .95)]
                m.faces([(a, b, .053) for a, b in poly], [tuple(range(7))], MORT)
                for k in range(8):
                    y = .52 + k * .115
                    lo, hi = -.33 + .06 * abs(k - 3) * .8, .27 - .05 * max(0, k - 4)
                    x = lo
                    q = k
                    while x < hi - .08:
                        w = min(.2 if (x > lo or k % 2) else .1, hi - x)
                        quad(m, x, y, x + w - .012, y + .1, .06, BRK[q % 4], top=.008); x += w; q += 1
                m.tube([(.12, 1.5, .053), (.2, 1.8, .053), (.1, 2.1, .053), (.22, 2.45, .053)], .006, PL.but(color="6b5c48"), n=3)
            elif skin == "siding":
                for y, x, z, a in ((.75, -.1, .1, .12), (1.45, .12, .1, -.18), (1.95, -.05, .095, .05)):
                    m.box(x, y, z, .85, .13, .025, WOOD_G, bev=.006, rz=a)
                    for s in (-.35, .35):
                        m.cyl(x + s, y + .06 + s * math.tan(a), z + .012, .012, .006, IRON, n=5, axis="z")
                m.faces([(-.25, .85, .081), (.2, .9, .081), (.24, 1.35, .081), (-.2, 1.3, .081)], [(0, 1, 2, 3)], HAZ_K)
            elif skin == "metal":
                m.box(-.12, .8, .09, .5, .62, .02, RUSTY, bev=.006, rz=.06); m.box(.2, 1.5, .09, .42, .5, .02, RUSTY.but(rust=.6), bev=.006, rz=-.08)
                for x, y in ((-.33, .85), (.09, .87), (-.35, 1.36), (.06, 1.38), (.02, 1.55), (.38, 1.93)):
                    m.cyl(x, y, .098, .016, .01, STEEL, n=6, axis="z")
            elif skin == "shop":
                quad(m, -.42, .36, .42, 2.1, .06, HAZ_K)
                for k in range(5):
                    m.box(0, .42 + k * .34, .085, .98, .2, .03, WOOD if k % 2 else WOOD_L, bev=.006, rz=[.03, -.05, .02, .06, -.02][k])
                m.box(.12, 1.2, .105, .34, .26, .008, PAPER, bev=0, rz=-.08); m.box(.12, 1.36, .111, .24, .04, .004, RED, bev=0, rz=-.08)
            else:
                m.tube([(-.2, .2, .062), (-.1, .7, .062), (-.24, 1.1, .062), (.02, 1.6, .062), (-.06, 2.2, .062)], .01, CONC_D.but(color="55554f"), n=3); m.tube([(-.24, 1.1, .062), (.2, 1.0, .062), (.4, 1.2, .062)], .008, CONC_D.but(color="55554f"), n=3)
                m.faces([(.1, 1.7, .064), (.38, 1.66, .064), (.4, 2.0, .064), (.22, 2.12, .064), (.08, 1.95, .064)], [(0, 1, 2, 3, 4)], CONC_D.but(color="6d6a62"))
                for y in (1.76, 1.86, 1.96):
                    m.rod((.1, y, .07), (.4, y + .02, .075), .012, RUSTY, 4)
                m.faces([(-.36, .5, .064), (.1, .42, .064), (.16, .6, .064), (-.3, .72, .064)], [(0, 1, 2, 3)], BLUE.but(metal=0, rough=.9))
        else:  # trim
            base(m, skin)
            if skin == "brick":
                m.box(0, .22, .085, .34, 2.3, .07, STONE, bev=.02, cut=.6); m.box(0, .22, .1, .44, .22, .09, STONE_D, bev=.02); m.box(0, 2.34, .1, .44, .18, .09, STONE_D, bev=.02)
                m.lathe(0, 1.72, .125, [(.09, 0), (.08, .02), (.0, .035)], BRONZE, n=9, axis="z"); m.lathe(0, 1.55, .19, [(.07, 0), (.09, .03), (.08, .18), (.04, .24), (0, .26)], LIT, n=7); m.box(0, 1.83, .16, .03, .03, .12, IRON, bev=0)
            elif skin == "plaster":
                for a, b in (((-.4, .32), (.4, 2.52)), ((.4, .32), (-.4, 2.52))):
                    m.beam((a[0], a[1], .07), (b[0], b[1], .07), .1, .045, t, bev=.008)
                m.box(0, 1.38, .075, 1.0, .1, .05, t, bev=.008)
                for x in (-.44, .44):
                    m.box(x, .3, .075, .1, 2.24, .05, t, bev=.008, cut=.8)
            elif skin == "siding":
                m.cyl(.0, .1, .13, .045, 2.42, WHITE, n=7); m.tube([(0, 2.5, .13), (0, 2.6, .1), (0, 2.66, .02)], .045, WHITE, n=7); m.tube([(0, .16, .13), (0, .06, .16), (0, .03, .28)], .045, WHITE, n=7)
                for y in (.6, 1.5, 2.3):
                    m.box(0, y, .1, .15, .04, .07, STEEL, bev=.006)
                m.box(-.3, .9, .1, .24, .34, .1, STEEL, bev=.015); m.cyl(-.3, 1.08, .15, .07, .02, GLASS, n=9, axis="z"); m.rod((-.3, 1.22, .1), (-.3, 2.5, .1), .014, STEEL_D, 4)
            elif skin == "metal":
                m.box(0, .5, .09, .62, .9, .03, HAZ_Y, bev=.01)
                m.box(0, .5, .1, .5, .78, .03, STEEL_D, bev=.006)
                for k in range(6):
                    m.box(0, .56 + k * .12, .125, .46, .05, .03, STEEL, bev=0, rx=.5)
                m.box(0, 1.6, .11, .3, .12, .1, STEEL_D, bev=.02); m.box(0, 1.58, .16, .24, .03, .06, LIT_W, bev=0)
                m.rod((.42, .2, .1), (.42, 2.5, .1), .03, ORANGE, 6)
            elif skin == "shop":
                m.box(0, .1, .08, .3, 2.12, .06, BRONZE_D, bev=.015); m.box(0, .1, .1, .4, .2, .08, STONE_D, bev=.015); m.box(0, 2.02, .1, .42, .16, .08, BRONZE, bev=.015)
                m.box(0, .5, .115, .18, 1.35, .01, SHOP, bev=0)
                m.rod((0, 1.95, .1), (0, 1.95, .5), .015, IRON, 4)
                m.prism([(-.17, 0), (.17, 0), (.13, .08), (.1, .24), (.05, .3), (-.05, .3), (-.1, .24), (-.13, .08)], .04, BRONZE, y=1.58, z=.36, bev=.008)
            else:
                m.box(0, .14, .09, .4, 2.48, .08, CONC, bev=.025, cut=.6)
                for k in range(8):
                    m.prism([(-.2, 0), (0, .14), (.2, 0), (.2, .1), (0, .24), (-.2, .1)], .012, HAZ_Y if k % 2 == 0 else HAZ_K, y=.3 + k * .11, z=.134, bev=0) if k < 6 else None
                m.box(0, 1.85, .16, .26, .16, .1, HAZ_K, bev=.02); m.box(0, 1.87, .212, .2, .1, .008, LIT_W, bev=0)
    return fn


for sk in ("brick", "plaster", "siding", "metal", "shop", "concrete"):
    for v in ("plain", "window", "worn", "trim", "lit"):
        add(f"panel_{sk}_{v}", make(sk, v), ground=True, ao_dist=.22, tilex=True, seed=["plain", "window", "worn", "trim", "lit"].index(v) + 1)


@model(ao_dist=.3)
def corner_post(m):
    m.box(0, 0, 0, .26, .3, .26, STONE_D, bev=.025); m.box(0, .3, 0, .2, 2.24, .2, STONE, bev=.03, cut=.6); m.box(0, 2.52, 0, .28, .2, .28, STONE_D, bev=.025)
    for y in (.75, 1.3, 1.85):
        m.box(0, y, 0, .225, .24, .225, STONE_D.but(color="8f8b82"), bev=.02)


@model(ao_dist=.4)
def door_frame(m):
    for x in (-1.03, 1.03):
        m.box(x, 0, 0, .14, 2.24, .3, WOOD_D, bev=.02, cut=.7); m.box(x, 0, 0, .18, .2, .34, STONE_D, bev=.02)
    m.box(0, 2.2, 0, 2.24, .5, .28, WOOD_D, bev=.025, cut=.6); m.box(0, 2.18, 0, 2.3, .08, .34, BRONZE_D, bev=.012); m.box(0, 2.66, 0, 2.32, .06, .36, BRONZE_D, bev=.012)
    m.box(0, 2.3, .15, 1.2, .28, .03, TEAL, bev=.01)
    m.prism([(-.13, 0), (.13, 0), (.1, .06), (.075, .17), (.03, .21), (-.03, .21), (-.075, .17), (-.1, .06)], .02, BRONZE, y=2.34, z=.175, bev=0)
    m.box(0, 0, 0, 1.94, .03, .36, STONE, bev=.01)
    # the door itself, off one hinge
    with m.at(-.95, .02, .1, ry=-1.25, rz=.04):
        m.box(.46, 0, 0, .9, 2.1, .05, RED.but(metal=0, color="9c4634"), bev=.012, cut=.7)
        for y in (.2, 1.15):
            m.box(.46, y, .03, .62, .75, .02, RED.but(metal=0, color="ad5542"), bev=.01)
        m.ball(.82, 1.0, .06, .035, BRONZE, sub=1)
    m.lathe(1.03, 1.55, .22, [(.05, 0), (.07, .03), (.065, .17), (.03, .22), (0, .24)], LIT, n=7); m.box(1.03, 1.78, .18, .025, .025, .12, IRON, bev=0)
