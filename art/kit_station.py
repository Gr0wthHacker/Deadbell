"""The old tram terminus: iron-and-glass canopy, clock, bell post, boards, kiosk, luggage, plants."""
import math
import random

import numpy as np

from kit import model as kit_model
from kit_mats import *
from meshlib import PI, Mat



def model(**kw):
    """As in kit.py, but the finished mesh is rounded: about 2 mm in place and 32 steps of each color, which packs to a fifth less"""
    def wrap(fn):
        def go(m):
            fn(m)
            done = m.finish

            def finish(rays=20):
                d = done(rays)
                P, C = d["P"].astype(np.float64), d["C"].copy()
                lo, size = P.min(0), P.max(0) - P.min(0) + 1e-9
                P = lo + np.round((P - lo) / size * 65535 / 32) * 32 / 65535 * size
                C[:, :3] = np.minimum(255, np.round(C[:, :3] / 8.0) * 8).astype(np.uint8)
                keys, ix = {}, []
                for i in range(len(P)):
                    ix.append(keys.setdefault((*np.round(P[i], 5), *d["N"][i], *C[i], *d["M"][i]), (len(keys), i))[0])
                keep = [i for _, i in keys.values()]
                I = np.array(ix)[d["I"].reshape(-1, 3)]
                I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
                d.update(P=P[keep].astype(np.float32), N=d["N"][keep], C=C[keep], M=d["M"][keep], I=I.reshape(-1).astype(d["I"].dtype))
                return d
            m.finish = finish
        go.__name__ = fn.__name__
        return kit_model(**kw)(go)
    return wrap


CAST = Mat("3f6f62", .5, .2, vary=.12, wear=.75, rust=.16, edge="9db3a0", streak=.3, dirt=.45)
CAST_D = Mat("345a52", .55, .2, vary=.14, wear=.6, rust=.22, edge="8ea394", streak=.35, dirt=.5)
GILT = Mat("b98c48", .4, .5, vary=.14, wear=.7, edge="ecc988")
PAINT = Mat("d8caa4", .78, vary=.12, scale=3, wear=.7, streak=.5, dirt=.5, edge="8f7a58")
PAINT_G = Mat("4f7d6c", .75, vary=.14, scale=3, wear=.75, streak=.45, dirt=.45, edge="a99a76")
PANE = Mat("527f94", .42, .0, glow=.12, ao=.5, vary=.16, scale=2.2, wear=0, dirt=.35)
PANE_D = Mat("3c6172", .5, .0, glow=.08, ao=.5, vary=.2, scale=2.6, wear=0, dirt=.5)
TIN = Mat("8f8d86", .55, .5, vary=.14, wear=.6, rust=.35, streak=.4)
TARP = Mat("5b7f8c", .85, vary=.12, wear=.3, dirt=.4)
MOSS = Mat("5f7040", .97, vary=.3, scale=5, wear=0, dirt=.2)
ENAMEL = Mat("2f5f55", .3, .1, vary=.05, wear=.45, edge="22282a", dirt=.2)
ENAMEL_W = Mat("e9e2cc", .35, glow=.45, vary=.04, wear=.2, dirt=.1)
BULB = Mat("ffe2ac", .4, glow=1, wear=0, dirt=0, vary=.02)
LEATHER = Mat("8a5638", .6, vary=.16, scale=3, wear=.75, edge="c79a6c", dirt=.4)
LEATHER_D = Mat("5f4034", .62, vary=.16, scale=3, wear=.75, edge="a87c58", dirt=.4)
SACK = Mat("b09c74", .96, vary=.16, scale=3, wear=.25, dirt=.45)
INK = Mat("3b3a38", .9, wear=0, dirt=0, vary=.05)
FACE = Mat("f3e6c2", .5, glow=.62, wear=0, dirt=.05, vary=.03)

V, ZO, ZI, RO, RI = 2.98, -1.1, 2.85, .42, .77  # valley height, outer and inner reach, how far each side rises
BAY = 3.2


def roof(z):
    return V + (RO * z / ZO if z < 0 else RI * z / ZI)


def lerp(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


# letters as short strokes on a 4 x 6 grid
GLYPH = {
    "T": [((0, 6), (4, 6)), ((2, 6), (2, 0))], "E": [((0, 0), (0, 6)), ((0, 6), (3.6, 6)), ((0, 3.1), (3, 3.1)), ((0, 0), (3.6, 0))],
    "R": [((0, 0), (0, 6)), ((0, 6), (2.6, 6)), ((2.6, 6), (3.6, 5.2)), ((3.6, 5.2), (3.6, 3.9)), ((3.6, 3.9), (2.6, 3)), ((2.6, 3), (0, 3)), ((1.7, 3), (3.8, 0))],
    "M": [((0, 0), (0, 6)), ((0, 6), (2.2, 2.4)), ((2.2, 2.4), (4.4, 6)), ((4.4, 6), (4.4, 0))], "I": [((.6, 0), (.6, 6))],
    "N": [((0, 0), (0, 6)), ((0, 6), (3.8, 0)), ((3.8, 0), (3.8, 6))], "U": [((0, 6), (0, 1.2)), ((0, 1.2), (1.1, 0)), ((1.1, 0), (2.7, 0)), ((2.7, 0), (3.8, 1.2)), ((3.8, 1.2), (3.8, 6))],
    "S": [((3.6, 5.2), (2.6, 6)), ((2.6, 6), (1, 6)), ((1, 6), (0, 5.1)), ((0, 5.1), (.3, 3.7)), ((.3, 3.7), (3.3, 2.4)), ((3.3, 2.4), (3.6, 1)), ((3.6, 1), (2.7, 0)), ((2.7, 0), (.9, 0)), ((.9, 0), (0, .8))],
    "C": [((3.7, 4.9), (2.7, 6)), ((2.7, 6), (1.2, 6)), ((1.2, 6), (0, 4.8)), ((0, 4.8), (0, 1.2)), ((0, 1.2), (1.2, 0)), ((1.2, 0), (2.7, 0)), ((2.7, 0), (3.7, 1.1))],
    "K": [((0, 0), (0, 6)), ((0, 2.4), (3.6, 6)), ((1.2, 3.5), (3.8, 0))],
}
WIDE = {"I": 1.2, "M": 4.4, "T": 4}


def text(m, s, x, y, z, h, mat, face=1, w=.15):
    """Painted letters centered on x, standing on y, on a board that faces +z (or -z)."""
    u = h / 6
    total = sum((WIDE.get(c, 3.8) + 1.5) if c != " " else 2.6 for c in s) * u - 1.5 * u
    o = -total / 2
    for c in s:
        if c == " ":
            o += 2.6 * u
            continue
        for (a, b), (p, q) in GLYPH[c]:
            ax, ay, bx, by = o + a * u, b * u, o + p * u, q * u
            L = math.hypot(bx - ax, by - ay)
            dx, dy = (bx - ax) / L * w * h / 2, (by - ay) / L * w * h / 2
            ax, ay, bx, by = ax - dx * .8, ay - dy * .8, bx + dx * .8, by + dy * .8
            v = [(ax + dy, ay - dx), (bx + dy, by - dx), (bx - dy, by + dx), (ax - dy, ay + dx)]
            v = [(x + face * i, y + j, z) for i, j in v]
            m.faces(v, [(0, 1, 2, 3)], mat)
        o += (WIDE.get(c, 3.8) + 1.5) * u


# ------------------------------------------------------------------ canopy
@model(ao_dist=.7, bevmin=1)
def st_col(m):
    """A fluted cast iron column with its brackets across the platform"""
    m.box(0, 0, 0, .34, .1, .34, STONE_D, bev=.02)
    m.lathe(0, .1, 0, [(.15, 0), (.15, .05), (.12, .09), (.125, .3), (.145, .36), (.11, .42), (.085, .5)], CAST, n=9, soft=35)
    n = 12
    pts = [((.078 if i % 2 else .063) * math.cos(2 * PI * i / n), -(.078 if i % 2 else .063) * math.sin(2 * PI * i / n)) for i in range(n)]
    m.prism(pts, 1.62, CAST, y=.58, axis="y", bev=0)
    m.lathe(0, 2.18, 0, [(.08, 0), (.1, .03), (.08, .06), (.075, .12), (.12, .22), (.13, .27), (.075, .32), (.075, .78)], CAST, n=9, soft=35)
    m.lathe(0, 2.2, 0, [(.09, 0), (.115, .017), (.09, .034)], GILT, n=9)
    for s, reach in ((-1, .98), (1, 1.5)):  # curved arms to the rafters, with a ring in the corner
        end = roof(s * reach) - .05
        arc = []
        for k in range(7):
            a = k / 6 * PI / 2
            arc.append((0, 2.32 + (end - 2.32) * math.sin(a), s * (.08 + (reach - .08) * (1 - math.cos(a)))))
        m.tube(arc, .026, CAST, n=5)
        m.torus(0, end - .2 if s < 0 else end - .27, s * (.24 if s < 0 else .3), .13 if s < 0 else .17, .015, CAST, n=10, k=4, axis="x")
    for z0, z1 in ((0, ZO), (0, ZI)):  # the main rafter
        m.beam((0, roof(z0) - .03, z0), (0, roof(z1) - .03, z1), .05, .1, CAST_D, bev=.012)


def valance(m, x0, x1, y, z, seed):
    """Sawn boards along an edge, with worn paint and one or two gone"""
    r = random.Random(seed)
    n = int(round((x1 - x0) / .2))
    w = (x1 - x0) / n
    m.box((x0 + x1) / 2, y + .0, z, x1 - x0, .1, .05, PAINT_G, bev=.012)
    m.box((x0 + x1) / 2, y + .1, z, x1 - x0, .035, .085, PAINT, bev=0)
    for i in range(n):
        x = x0 + (i + .5) * w
        if r.random() < .06:
            continue
        d, h = (r.random() - .5) * .02, w / 2 * .93
        L = .2 if i % 2 else .26
        prof = [(-h, 0), (-h, -L + .07), (-h * .55, -L + .03), (0, -L - .03), (h * .55, -L + .03), (h, -L + .07), (h, 0)]
        m.faces([(x + a, y + .02 + b + d, z) for a, b in prof], [tuple(range(7))], PAINT if i % 2 else PAINT_G, double=True)


@model(ao_dist=.7, bevmin=1)
def st_bay(m):
    """3.2 m of roof steel to the left of a column: purlins, glazing bars, gutter, edge boards, arch along the edge"""
    x0, x1 = -BAY, 0
    xm = (x0 + x1) / 2
    m.prism([(-.12, V - .02), (-.09, V - .1), (.09, V - .1), (.12, V - .02), (.09, V - .02), (.07, V - .07), (-.07, V - .07), (-.09, V - .02)], BAY, CAST_D, x=xm, axis="x", bev=0)
    for z in (ZO + .04, .95, 1.9, ZI - .04):
        m.box(xm, roof(z) - .075, z, BAY, .065, .045, CAST_D, bev=0)
    for i in range(6):  # glazing bars
        x = x0 + BAY * (i + .5) / 6 + BAY / 12
        if i == 5:
            continue
        for z in (ZO, ZI):
            m.beam((x, roof(0) + .012, .1 * (1 if z > 0 else -1)), (x, roof(z) + .012, z), .028, .05, CAST, bev=0)
    for s in (-1, 1):  # arch from column to column, low and flat
        pts = []
        for k in range(6):
            a = k / 5 * PI / 2
            pts.append(((x0 if s < 0 else x1) - s * (.08 + .95 * (1 - math.cos(a))), 2.36 + .5 * math.sin(a), 0))
        m.tube(pts, .02, CAST, n=5)
        c = (x0 if s < 0 else x1) - s * .24
        m.torus(c, 2.72, 0, .12, .013, CAST, n=9, k=3, axis="z")
    m.rod((x0 + 1.0, 2.86, 0), (x1 - 1.0, 2.86, 0), .02, CAST, n=5)
    valance(m, x0, x1, roof(ZO) - .04, ZO - .03, 4)
    valance(m, x0, x1, roof(ZI) - .04, ZI + .03, 9)


def panes(m, seed, odd):
    """Six by three sheets of old wired glass; odd says what has happened to some of them"""
    r = random.Random(seed)
    w = BAY / 6
    rows = [(ZO, -.1), (.1, .98), (.98, 1.92), (1.92, ZI)]
    for i in range(6):
        for k, (a, b) in enumerate(rows):
            what = odd.get((i, k), "")
            x0, x1 = -BAY + i * w + .015, -BAY + (i + 1) * w - .015
            ya, yb, d = roof(a), roof(b), .012 * (k % 2)
            mat = (PANE if r.random() < .6 else PANE_D).but(glow=.09 + r.random() * .1)
            if what == "gone":
                # shards left in the frame
                m.faces([(x0, ya, a), (x0 + .16, ya, a), (x0, ya + (yb - ya) * .35, a + (b - a) * .35)], [(0, 2, 1)], mat, double=True)
                m.faces([(x1, yb, b), (x1 - .2, yb, b), (x1, yb + (ya - yb) * .22, b + (a - b) * .22)], [(0, 2, 1)], mat, double=True)
                continue
            if what == "tin":
                m.box((x0 + x1) / 2, (ya + yb) / 2 + .02, (a + b) / 2, w * 1.02, .012, abs(b - a) * .96, TIN, rx=-math.atan2(yb - ya, b - a), bev=0, rz=.02)
                continue
            if what == "tarp":
                n = 3
                vs, fs = [], []
                for p in range(n + 1):
                    for q in range(n + 1):
                        u, v = p / n, q / n
                        sag = .1 * math.sin(u * PI) * math.sin(v * PI) + .012 * math.sin(u * 17 + v * 5)
                        vs.append((x0 - w * .5 + (x1 - x0 + w) * u, ya + (yb - ya) * v + .05 - sag, a + (b - a) * v))
                for p in range(n):
                    for q in range(n):
                        c = p * (n + 1) + q
                        fs.append((c, c + n + 1, c + n + 2, c + 1))
                m.faces(vs, fs, TARP, double=True, soft=80)
                continue
            y = [(x0, ya + d, a), (x1, ya + d, a), (x1, yb + d, b), (x0, yb + d, b)]
            if what == "crack":
                c = (x0 + (x1 - x0) * .4, (ya + yb) / 2 + d, (a + b) / 2)
                g = [mat.but(glow=.05), mat.but(glow=.16), mat.but(glow=.09), mat]
                for e in range(4):
                    p, q = y[e], y[(e + 1) % 4]
                    m.faces([lerp(p, c, .02), lerp(q, c, .03), lerp(c, lerp(p, q, .5), .03)], [(0, 1, 2)], g[e], double=True)
            else:
                m.faces(y, [(0, 1, 2, 3)], mat, double=True)
    for i in range(5):  # leaves and moss that have slid to the gutter
        x = -BAY + .2 + r.random() * 2.8
        m.ball(x, V + .02, (.1 + r.random() * .12) * (1 if i % 3 else -1), .07 + r.random() * .06, MOSS, sub=1, s=(1.8, .35, .7), bump=.3)


@model(ao_dist=.5, bevmin=1)
def st_glass_a(m):
    panes(m, 3, {(1, 2): "gone", (3, 1): "crack", (4, 3): "tin", (5, 0): "gone", (2, 0): "crack"})


@model(ao_dist=.5, bevmin=1)
def st_glass_b(m):
    panes(m, 8, {(2, 2): "tarp", (3, 2): "skip", (0, 1): "crack", (4, 1): "gone", (5, 3): "crack", (1, 0): "tin", (3, 3): "gone"})


@model(ao_dist=.7, bevmin=1)
def st_gable(m):
    """The end of the roof: bargeboards, a fan of ironwork and a finial"""
    x = .42
    for z in (ZO, ZI):
        m.beam((x, roof(0) - .06, 0), (x, roof(z) - .06 + .0, z * 1.01), .05, .17, PAINT_G, bev=.012)
        m.beam((x + .035, roof(0) + .015, 0), (x + .035, roof(z) + .015, z * 1.02), .035, .045, PAINT, bev=0)
        n = 4 if z < 0 else 9
        for i in range(n):  # drop boards that follow the slope
            zz = z * (i + .7) / n
            y = roof(zz) - .13
            w = abs(z) / n * .46
            m.faces([(x, y + .02, zz - w), (x, y - .1, zz - w), (x, y - .17, zz), (x, y - .1, zz + w), (x, y + .02, zz + w)], [(0, 1, 2, 3, 4)], PAINT if i % 2 else PAINT_G, double=True)
    for z in (ZO + .04, .95, 1.9, ZI - .04):
        m.box(x / 2, roof(z) - .075, z, x, .065, .045, CAST_D, bev=0)
    m.prism([(-.12, V - .02), (-.09, V - .1), (.09, V - .1), (.12, V - .02)], x, CAST_D, x=x / 2, axis="x", bev=0)
    m.lathe(x, V - .36, 0, [(0, 0), (.022, .03), (.05, .09), (.03, .15), (.045, .2), (.045, .3)], GILT, n=8)
    for a, b in ((ZO, -.1), (.1, ZI)):  # the last strip of glass
        m.faces([(.02, roof(a), a), (x, roof(a), a), (x, roof(b), b), (.02, roof(b), b)], [(0, 1, 2, 3)], PANE, double=True)
    # downpipe: from the gutter into the column's side and away
    m.tube([(.1, V - .1, 0), (.14, V - .2, 0), (.13, V - .34, -.02), (.12, 2.3, -.02), (.12, .35, -.02), (.16, .2, -.04), (.24, .13, -.08)], .035, CAST_D, n=6)
    for y in (.6, 1.4, 2.1):
        m.cyl(.12, y, -.02, .046, .035, IRON, n=6)
    # the bell's arm, scrolled, on the track side of nothing else
    m.box(-.38, 2.71, 0, .74, .04, .035, CAST, bev=.01)
    m.tube([(-.07, 2.32, 0), (-.16, 2.44, 0), (-.34, 2.5, 0), (-.5, 2.58, 0), (-.56, 2.7, 0)], .017, GILT, n=4)
    m.torus(-.2, 2.6, 0, .07, .012, CAST, n=9, k=3, axis="z")
    m.ball(-.77, 2.73, 0, .03, GILT, sub=1)


@model(ao_dist=.25, ground=False, bevmin=1)
def st_pendant(m):
    """Enamel lamp on a rod. Hangs from y = 0; the bulb is at -.66"""
    m.lathe(0, -.03, 0, [(.04, 0), (.045, .03)], IRON, n=8)
    m.rod((0, -.42, 0), (0, 0, 0), .009, IRON, n=5)
    m.lathe(0, -.66, 0, [(.24, 0), (.245, .012), (.2, .07), (.11, .13), (.06, .17), (.05, .25), (.02, .27)], ENAMEL, n=12, soft=50)
    m.lathe(0, -.66, 0, [(.235, .004), (.19, .06), (0, .13)][::-1], ENAMEL_W, n=12, soft=60)
    m.ball(0, -.63, 0, .052, BULB, sub=1)


# ------------------------------------------------------------------ clock, lamp, boards
@model(ao_dist=.3, ground=False, bevmin=1)
def st_clock(m):
    """Clock on a bracket that reaches out along +x from y = 0. The hands say ten past nine"""
    m.box(.02, -.26, 0, .04, .42, .1, CAST, bev=.012)
    m.tube([(.03, -.02, 0), (.2, .07, 0), (.42, .08, 0), (.56, .02, 0)], .02, CAST, n=5)
    m.tube([(.03, -.22, 0), (.12, -.13, 0), (.2, -.01, 0), (.3, .06, 0)], .013, GILT, n=4)
    m.rod((.56, -.06, 0), (.56, .04, 0), .02, CAST, n=6)
    y = -.33
    m.lathe(.56, y, -.075, [(.24, 0), (.285, .012), (.285, .045), (.265, .055), (.265, .095), (.285, .105), (.285, .138), (.24, .15)], CAST, n=18, axis="z", soft=40)
    m.ball(.56, y + .3, 0, .035, GILT, sub=1)
    m.ball(.56, y - .3, 0, .035, GILT, sub=1, s=(1, 1.5, 1))
    for f in (-1, 1):
        z = f * .076
        m.cyl(.56, y, z if f > 0 else z - .004, .245, .004, FACE, n=18, axis="z")
        if f < 0:
            continue
        zz = z + f * .008
        for k in range(12):
            a = k * PI / 6
            s, c = math.sin(a), math.cos(a)
            r0, r1, w = .175 if k % 3 == 0 else .195, .222, .011 if k % 3 == 0 else .006
            v = [(s * r0 + c * w, c * r0 - s * w), (s * r1 + c * w, c * r1 - s * w), (s * r1 - c * w, c * r1 + s * w), (s * r0 - c * w, c * r0 + s * w)]
            m.faces([(.56 + f * p, y + q, zz) for p, q in v], [(3, 2, 1, 0)], INK, double=True)
        for a, L, w in ((PI * 1.5 + .09, .12, .012), (PI / 3, .185, .008)):
            s, c = math.sin(a), math.cos(a)
            v = [(c * w - s * .03, -s * w - c * .03), (s * L + c * w * .4, c * L - s * w * .4), (s * L - c * w * .4, c * L + s * w * .4), (-c * w - s * .03, s * w - c * .03)]
            m.faces([(.56 + f * p, y + q, zz + f * .004) for p, q in v], [(3, 2, 1, 0)], INK, double=True)


@model(ao_dist=.8, bevmin=1)
def st_post(m):
    """Lamp post with one swan neck toward +x. Bulb at (.62, 3.18, 0)"""
    m.box(0, 0, 0, .36, .08, .36, STONE_D, bev=.02)
    m.lathe(0, .08, 0, [(.15, 0), (.15, .07), (.12, .11), (.11, .5), (.135, .56), (.08, .64), (.06, .74)], CAST, n=9, soft=35)
    m.cyl(0, .8, 0, .055, 2.15, CAST, n=8, r2=.046, cap=False)
    m.lathe(0, 2.93, 0, [(.055, 0), (.085, .03), (.045, .08), (.045, .5), (.068, .54), (0, .76)], CAST, n=7, soft=35)
    m.torus(0, 2.97, 0, .078, .014, GILT, n=8, k=4)
    m.tube([(.03, 3.02, 0), (.12, 3.3, 0), (.28, 3.52, 0), (.47, 3.55, 0), (.6, 3.46, 0), (.62, 3.36, 0)], .02, CAST, n=5)
    m.tube([(.05, 3.4, 0), (.14, 3.32, 0), (.24, 3.36, 0), (.26, 3.46, 0)], .012, GILT, n=4)
    m.rod((-.25, 2.86, 0), (.25, 2.86, 0), .014, CAST, n=5)
    m.lathe(.62, 3.14, 0, [(.25, 0), (.255, .012), (.2, .08), (.1, .14), (.055, .18), (.045, .25), (.02, .27)], ENAMEL, n=12, soft=50)
    m.lathe(.62, 3.14, 0, [(0, .14), (.19, .07), (.245, .004)], ENAMEL_W, n=12, soft=60)
    m.ball(.62, 3.17, 0, .055, BULB, sub=1)


@model(ao_dist=.5, bevmin=1)
def st_name(m):
    """The station's name on two posts"""
    for s in (-.8, .8):
        m.lathe(s, 0, 0, [(.07, 0), (.07, .1), (.045, .14), (.04, 2.35), (.06, 2.4), (0, 2.52)], CAST, n=7, soft=35)
    m.box(0, 1.86, .0, 1.56, .46, .05, PAINT_G, bev=.012)
    for y in (1.84, 2.28):
        m.box(0, y, .0, 1.62, .05, .085, PAINT, bev=.012)
    for s in (-1, 1):
        m.box(s * .785, 1.86, 0, .05, .46, .08, PAINT, bev=.012)
    text(m, "TERMINUS NINE", 0, 2.005, .028, .145, PAINT.but(wear=.3, dirt=.2, streak=.2), w=.18)


@model(ao_dist=.35, bevmin=1)
def st_notice(m):
    """Notice board with a little roof: maps, lists, a photo or two, a scrap of ribbon"""
    r = random.Random(12)
    for s in (-.62, .62):
        m.box(s, 0, 0, .09, 2.02, .09, WOOD_D, bev=.015)
        m.box(s, 0, 0, .15, .14, .3, WOOD_D, bev=.015)
    m.box(0, .82, -.01, 1.2, .98, .04, WOOD.but(color="9a7a52"), bev=.006)
    for y in (.78, 1.78):
        m.box(0, y, .01, 1.3, .06, .08, WOOD_D, bev=.012)
    for s in (-1, 1):  # shingled roof
        m.box(0, 2.0, s * .12, 1.6, .03, .3, WOOD_G, rx=s * .5, bev=.008)
    m.box(0, 2.055, 0, 1.62, .04, .06, WOOD_D, bev=.01)
    spots = [(-.38, 1.4, .36, .28, "map"), (.1, 1.46, .22, .29, "list"), (.42, 1.42, .2, .26, "face"), (-.46, 1.02, .2, .28, "list"), (-.15, 1.0, .26, .2, "list"), (.18, 1.08, .17, .2, "face"), (.44, .98, .22, .3, "list"), (.02, 1.23, .16, .1, "strip")]
    cols = ["e8e0c8", "ddd0ac", "e4d8bb", "d3dccf", "e8c9a0"]
    for i, (x, y, w, h, k) in enumerate(spots):
        a = (r.random() - .5) * .16
        with m.at(x, y, .02 + .004 * (i % 4), rz=a):
            c = Mat(cols[i % 5], .92, vary=.08, wear=.1, dirt=.25)
            m.faces([(-w / 2, -h / 2, .008), (w / 2, -h / 2, .018), (w / 2, h / 2, .006), (-w / 2, h / 2, .0)], [(0, 1, 2, 3)], c)
            if k == "list":
                for j in range(3):
                    yy = h * .3 - j * h * .18
                    m.faces([(-w * .36, yy, .02), (w * (.1 + .26 * r.random()), yy, .024), (w * .3, yy + .008, .024), (-w * .36, yy + .008, .02)], [(0, 1, 2, 3)], INK)
            if k == "map":
                for j, col in enumerate(("7f9a78", "8fb0b8", "b98a5a")):
                    q = [(-.14 + j * .08, -.08 + j * .02), (.02 + j * .05, -.1 + j * .05), (.05 + j * .04, .02 + j * .02), (-.1 + j * .07, .06 + j * .01)]
                    m.faces([(p, o, .02 + j * .002) for p, o in q], [(0, 1, 2, 3)], Mat(col, .9, wear=0, dirt=.1))
                m.rod((-.12, -.09, .026), (.13, .1, .028), .004, RED, n=3)
            if k == "face":
                m.faces([(-w * .36, -h * .28, .022), (w * .36, -h * .28, .026), (w * .36, h * .4, .02), (-w * .36, h * .4, .018)], [(0, 1, 2, 3)], Mat("6b6a60", .8, wear=0, dirt=.1))
                m.ball(0, h * .1, .022, w * .15, Mat("a99c86", .8, wear=0), sub=0, s=(1, 1.2, .15))
                m.ball(0, -h * .17, .022, w * .26, Mat("4c4f50", .8, wear=0), sub=0, s=(1, .6, .1))
            m.box(0, h * .42, .02, .018, .018, .018, RED if i % 2 else BRONZE, rz=.6)
    m.tube([(.55, 1.76, .06), (.57, 1.6, .08), (.53, 1.45, .06), (.56, 1.3, .07)], .012, Mat("c2564a", .9, wear=0), n=4)
    m.box(0, .84, .07, 1.1, .03, .13, WOOD, bev=.008)
    for i, x in enumerate((-.4, -.3, .32)):
        m.lathe(x, .87, .07, [(.025, 0), (.028, .06), (0, .06)], (BRONZE, TIN, WHITE)[i], n=7)


@model(ao_dist=.45, bevmin=1)
def st_bench(m):
    """Slatted bench with scrolled iron ends"""
    for s in (-.78, .78):
        m.tube([(s, 0, .3), (s, .2, .23), (s, .42, .24), (s, .44, .0), (s, .42, -.2), (s, .62, -.27), (s, .93, -.36)], .022, CAST, n=5)
        m.tube([(s, 0, -.32), (s, .16, -.24), (s, .42, -.2)], .022, CAST, n=4)
        m.tube([(s, .42, .22), (s, .62, .25), (s, .66, .02), (s, .64, -.26)], .018, CAST, n=4)
        m.torus(s, .3, 0, .09, .013, CAST, n=8, k=3, axis="x")
        for z in (.3, -.32):
            m.box(s, 0, z, .06, .025, .1, CAST, bev=.008)
    m.rod((-.78, .16, 0), (.78, .16, 0), .014, CAST, n=5)
    for i in range(5):
        m.box(0, .445 - .004 * abs(i - 2), .2 - i * .098, 1.72, .028, .076, WOOD.but(streak=.4), bev=.009, ry=.003 * (i - 2))
    for i in range(4):
        m.box(0, .55 + i * .095, -.225 - i * .028, 1.72, .07, .026, WOOD.but(streak=.4), bev=.009, rx=-.25)


# ------------------------------------------------------------------ luggage, goods
def trunk(m, x, y, z, w, h, d, mat, ry=0, band=WOOD_L):
    with m.at(x, y, z, ry=ry):
        m.box(0, 0, 0, w, h * .68, d, mat, bev=.018)
        m.prism([(-d / 2, 0), (d / 2, 0), (d / 2, h * .2), (d * .36, h * .3), (0, h * .33), (-d * .36, h * .3), (-d / 2, h * .2)], w, mat, y=h * .69, axis="x", bev=.012)
        for s in (-.32, .32):
            m.box(s * w, -.003, 0, .05, h * .69, d + .018, band, bev=.006)
            m.prism([(-d / 2 - .01, 0), (d / 2 + .01, 0), (d / 2 + .01, h * .21), (d * .37, h * .315), (0, h * .345), (-d * .37, h * .315), (-d / 2 - .01, h * .21)], .05, band, x=s * w, y=h * .69, axis="x", bev=0)
        m.box(0, h * .58, d / 2 + .008, .1, .12, .02, BRONZE, bev=.006)
        m.tube([(w / 2 + .005, h * .4, -.08), (w / 2 + .035, h * .36, -.05), (w / 2 + .035, h * .36, .05), (w / 2 + .005, h * .4, .08)], .012, LEATHER_D, n=4)


def case(m, x, y, z, w, h, d, mat, ry=0, rx=0):
    """A flat suitcase lying down"""
    with m.at(x, y, z, ry=ry, rx=rx):
        m.box(0, 0, 0, w, h, d, mat, bev=.03, seg=2)
        m.box(0, h * .47, 0, w + .008, .012, d + .008, BRONZE_D, bev=0)
        for s in (-.28, .28):
            m.box(s * w, h * .3, d / 2 + .004, .05, .09, .016, BRONZE, bev=.004)
        m.tube([(-.07, h * .5, d / 2), (-.05, h * .5, d / 2 + .05), (.05, h * .5, d / 2 + .05), (.07, h * .5, d / 2)], .012, LEATHER_D, n=4)


def sack(m, x, y, z, r, h, seed, mat=SACK, ry=0, rz=0):
    with m.at(x, y, z, ry=ry, rz=rz):
        m.lathe(0, 0, 0, [(r * .7, 0), (r * .98, h * .1), (r * 1.04, h * .3), (r * .88, h * .58), (r * .45, h * .78), (r * .22, h * .84), (r * .4, h)], mat, n=7, soft=70)
        m.lathe(0, h * .82, 0, [(r * .29, 0), (r * .29, .03)], LEATHER_D, n=6)


@model(ao_dist=.4, bevmin=1)
def st_trolley(m):
    """Luggage trolley, handle toward -x, loaded with trunks and mail"""
    for z in (-.36, .36):
        m.beam((-.95, .5, z), (.95, .5, z), .07, .09, WOOD_D, bev=.01)
    for i in range(6):
        m.box(-.8 + i * .32, .545, 0, .29, .03, .84, WOOD if i % 3 else WOOD_L, bev=.008)
    for x in (-.55, .62):
        for z in (-.42, .42):
            R = .24
            m.torus(x, R, z, R - .02, .024, IRON, n=13, k=3, axis="z")
            m.lathe(x, R, z - .045, [(0, 0), (.05, .01), (.05, .08), (0, .09)], IRON, n=6, axis="z")
            for k in range(5):
                a = k * PI / 2.5 + .2
                m.rod((x, R, z), (x + (R - .02) * math.cos(a), R + (R - .02) * math.sin(a), z), .012, CAST, n=3)
        m.rod((x, .24, -.44), (x, .24, .44), .022, IRON, n=4)
    for z in (-.36, .36):
        m.tube([(-.92, .56, z), (-1.0, .8, z), (-1.12, 1.02, z)], .018, CAST, n=4)
    m.rod((-1.12, 1.02, -.42), (-1.12, 1.02, .42), .022, WOOD_L, n=7)
    for z in (-.36, .36):
        m.rod((.9, .56, z), (.94, .98, z), .015, CAST, n=3)
    m.rod((.94, .97, -.37), (.94, .97, .37), .015, CAST, n=4)
    trunk(m, .4, .578, -.02, .84, .5, .56, LEATHER_D.but(color="4c6357", edge="a3b39a"), ry=.04)
    case(m, .36, 1.09, 0, .66, .17, .44, LEATHER, ry=-.12)
    case(m, .42, 1.265, .02, .5, .14, .36, Mat("a3543f", .62, vary=.14, wear=.7, edge="d8a184", dirt=.35), ry=.2)
    sack(m, -.3, .575, .14, .23, .62, 1, ry=.4, rz=.07)
    sack(m, -.62, .575, -.12, .21, .55, 2, SACK.but(color="8f927a"), rz=-.1)
    m.box(-.64, .58, .24, .26, .1, .2, PAPER.but(color="cdbb92"), bev=.01, ry=.3)
    m.tube([(.0, .6, .43), (.05, .95, .3), (.3, 1.42, .2), (.55, 1.42, -.1), (.82, .9, -.36), (.84, .6, -.42)], .01, SACK, n=3)


@model(ao_dist=.35, bevmin=1)
def st_crates(m):
    """Open-slatted crates of trade goods, stacked with care"""
    def slat(x, y, z, w, h, d, ry, mat=WOOD):
        with m.at(x, y, z, ry=ry):
            for s in (-1, 1):
                for k in range(2):
                    m.box(0, .04 + k * h * .49, s * (d / 2 - .01), w, h * .41, .02, mat)
                    m.box(s * (w / 2 - .01), .04 + k * h * .49, 0, .02, h * .41, d - .04, mat)
                for t in (1,):
                    m.box(s * (w / 2 - .035), 0, t * (d / 2 - .035), .045, h, .045, WOOD_D, bev=.006)
            m.box(0, .02, 0, w - .05, .03, d - .05, WOOD_D, bev=0)
    slat(-.36, 0, 0, .66, .42, .5, .05)
    slat(.38, 0, .03, .64, .42, .5, -.09, WOOD_L)
    slat(-.02, .43, -.02, .66, .36, .46, .12, WOOD.but(color="96795a"))
    r = random.Random(4)
    for i in range(4):  # jars and tins in the top one
        x, z = -.22 + (i % 3) * .2, -.12 + (i // 3) * .2
        c = [Mat("8fae9a", .2, wear=0, glow=.04), Mat("c08a4a", .25, wear=0, glow=.05), TIN, Mat("a5503c", .5), Mat("b8b28e", .3, wear=0, glow=.04), TIN][i]
        h = .24 + r.random() * .06
        m.lathe(x, .48, z, [(.065, 0), (.072, .02), (.072, h * .75), (.045, h * .9), (0, h)], c, n=7, soft=40)
    for i in range(6):  # apples in the left one, cloth in the right one
        a = i * 2.4
        m.ball(-.42 + .12 * math.cos(a), .4 + .03 * (i % 2), .02 + .13 * math.sin(a) * (1 if i else 0), .055, RED.but(color="b5543a" if i % 3 else "a99a48", metal=0, rust=0), sub=1, soft=180)
    m.box(.5, .36, .03, .3, .1, .4, Mat("6f8791", .95, vary=.14, wear=.2), bev=.03, seg=2, ry=-.09)


@model(ao_dist=.35, bevmin=1)
def st_trade(m):
    """A plank counter on two crates: sorted scrap in trays, a scale, a ledger, a lantern"""
    for s in (-.52, .52):
        with m.at(s, 0, 0, ry=.06 * s):
            m.box(0, 0, 0, .46, .74, .5, WOOD.but(color="a88560"), bev=.012)
            for y in (.03, .35, .66):
                m.box(0, y, .255, .48, .08, .02, WOOD, bev=.005)
    for i in range(3):
        m.box(.0, .745, -.2 + i * .2, 1.62 - .05 * (i % 2), .035, .19, WOOD_L if i % 2 else WOOD, bev=.008, ry=.004 * (i - 1))
    y = .782
    for i, (x, w) in enumerate(((-.55, .38), (-.13, .36))):  # trays with bolts, cogs and springs
        m.box(x, y, .08, w, .012, .3, TIN, bev=0)
        for s in (-1, 1):
            m.box(x, y, .08 + s * .145, w, .06, .012, TIN, bev=.003)
            m.box(x + s * w / 2, y, .08, .012, .06, .3, TIN, bev=.003)
        r = random.Random(20 + i)
        for k in range(4):
            px, pz = x + (k % 2 - .5) * .16 + r.random() * .03, .0 + (k // 2) * .13
            if i == 0:
                m.lathe(px, y + .012, pz, [(.036, 0), (.036, .02), (.018, .02), (.018, .035)], (BRONZE, STEEL, RUSTY)[k % 3], n=6)
            else:
                m.cyl(px, y + .03, pz, .014, .07, (STEEL, BRONZE_D, IRON)[k % 3], n=5, axis="x", tilt=(0, 0))
    # scale
    with m.at(.3, y, -.02, ry=.2):
        m.box(0, 0, 0, .22, .04, .14, CAST, bev=.01)
        m.rod((0, .03, 0), (0, .3, 0), .011, GILT, n=4)
        m.rod((-.17, .29, 0), (.17, .315, 0), .008, GILT, n=4)
        for s, d in ((-1, .29), (1, .315)):
            m.lathe(s * .17, d - .2, 0, [(0, 0), (.07, .012), (.08, .03)], GILT, n=8)
            for a in (0, 2.1, 4.2):
                m.rod((s * .17, d, 0), (s * .17 + .076 * math.cos(a), d - .17, .076 * math.sin(a)), .003, IRON, n=3)
        m.ball(.17, .155, 0, .03, STEEL, sub=1)
    m.box(.62, y, .1, .24, .03, .17, LEATHER_D, bev=.006, ry=-.25)
    m.box(.62, y + .026, .1, .225, .014, .155, PAPER, bev=0, ry=-.25)
    # lantern. Flame at (.62, .95, -.16)
    with m.at(.62, y, -.16):
        m.lathe(0, 0, 0, [(.075, 0), (.08, .02), (.035, .06)], CAST, n=8, soft=40)
        m.lathe(0, .06, 0, [(.04, 0), (.058, .05), (.058, .12), (.04, .17)], LIT.but(color="ffc672", glow=.85), n=8)
        m.lathe(0, .23, 0, [(.055, 0), (.02, .05), (0, .08)], CAST, n=8, soft=40)
        for s in (-1, 1):
            m.rod((s * .066, .03, 0), (s * .058, .24, 0), .006, CAST, n=4)
        m.tube([(-.055, .27, 0), (-.05, .36, 0), (0, .39, 0), (.05, .36, 0), (.055, .27, 0)], .005, IRON, n=4)



@model(ao_dist=.4, ground=True, bevmin=1)
def st_tub(m):
    """Half barrel with a shrub, ferns and a few late flowers"""
    m.lathe(0, 0, 0, [(.27, 0), (.33, .2), (.36, .42), (.335, .42), (0, .37)], WOOD.but(streak=.5, vary=.22, scale=4), n=12, soft=30)
    for y, r in ((.07, .295), (.32, .352)):
        m.lathe(0, y, 0, [(r + .008, 0), (r + .014, .045)], IRON.but(rust=.4), n=12, soft=40)
    m.ball(0, .36, 0, .31, SOIL, sub=1, s=(1, .15, 1), bump=.3)
    r = random.Random(6)

    def leaf(p, a, tilt, L, w, mat, bend=.5):
        """one bent blade, folded along its middle"""
        d = (math.cos(a), math.sin(a))
        n = (-d[1], d[0])
        at = [(p[0] + d[0] * L * t * math.cos(tilt), p[1] + L * (math.sin(tilt) * t - bend * t * t), p[2] + d[1] * L * t * math.cos(tilt)) for t in (0, .5, 1)]
        q = at[1]
        v = [at[0], (q[0] - n[0] * w, q[1] + w * .4, q[2] - n[1] * w), q, (q[0] + n[0] * w, q[1] + w * .4, q[2] + n[1] * w), at[2]]
        m.faces(v, [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)], mat, soft=70, double=True)
    for i in range(9):  # ferns over the rim
        a = i * 2.4 + r.random() * .5
        leaf((.14 * math.cos(a), .4, .14 * math.sin(a)), a, .75 + r.random() * .4, .42 + r.random() * .16, .036, LEAF_D if i % 3 else LEAF, .95)
    for i in range(22):  # the shrub: leaves set along a few upright stems
        a, h = i * 2.399, .1 + .62 * (i / 22)
        q = .1 + .05 * math.sin(i * 1.7)
        leaf((q * math.cos(a), .42 + h, q * math.sin(a)), a, .5 + r.random() * .35, (.27 - .12 * i / 22) * (1.0 + r.random() * .35), .078, [LEAF, LEAF_D, LEAF_D, LEAF_Y][i % 4], .5)
    for i in range(3):
        a = i * 1.7
        m.rod((.04 * math.cos(a), .38, .04 * math.sin(a)), (.12 * math.cos(a), 1.02 - .06 * i, .12 * math.sin(a)), .011, BARK, n=3)
    for i in range(5):
        a = i * 1.1 + .4
        p = (.24 * math.cos(a), .62 + .1 * (i % 3), .24 * math.sin(a))
        m.rod((.12 * math.cos(a), .4, .12 * math.sin(a)), p, .006, LEAF_D, n=3)
        m.ball(p[0], p[1], p[2], .042, Mat("c9634e" if i % 2 else "d99a5a", .8, vary=.15, wear=0, dirt=0), sub=0, bump=.35, bs=4, s=(1, .7, 1))


# ------------------------------------------------------------------ kiosk
@model(ao_dist=.7, bevmin=1)
def st_kiosk(m):
    """Old ticket booth, 2.3 x 1.7 x 3.1, window to +z, now the place to trade tickets for food. Light inside at (0, 1.9, .2)"""
    W, D, H = 2.2, 1.6, 2.25
    m.box(0, 0, 0, W + .16, .14, D + .16, STONE_D, bev=.02)
    # panelled base
    m.box(0, .14, 0, W, .92, D, PAINT_G, bev=.012)
    for f in range(4):
        z = D / 2 + .012
        x = -W / 2 + (f + .5) * W / 4
        m.box(x, .26, z, W / 4 - .1, .62, .03, PAINT_G.but(color="5c8c79"), bev=.012)
    for s in (-1, 1):
        for f in range(2):
            m.box(s * (W / 2 + .012), .26, -D / 2 + (f + .5) * D / 2, .03, .62, D / 2 - .1, PAINT_G.but(color="5c8c79"), bev=.012)
    m.box(0, 1.04, .02, W + .1, .055, D + .1, PAINT, bev=.012)
    # corner posts, header
    for x in (-W / 2 + .05, W / 2 - .05):
        for z in (-D / 2 + .05, D / 2 - .05):
            m.box(x, 1.09, z, .11, H - 1.09, .11, PAINT, bev=.012)
    m.box(0, H - .02, 0, W + .04, .36, D + .04, PAINT_G, bev=.012)
    m.box(0, H + .33, 0, W + .22, .06, D + .22, PAINT, bev=.015)
    for i in range(6):
        m.box(-W / 2 + .12 + i * (W - .24) / 5, H + .25, D / 2 + .06, .05, .08, .08, PAINT, bev=.008)
    # back wall inside, warm, with shelves of tickets and tins
    warm = Mat("c98a4e", .8, glow=.34, vary=.16, scale=2, wear=.2, dirt=.2)
    m.faces([(-W / 2 + .06, 1.09, -.25), (W / 2 - .06, 1.09, -.25), (W / 2 - .06, H, -.25), (-W / 2 + .06, H, -.25)], [(0, 1, 2, 3)], warm)
    for s in (-1, 1):
        m.faces([(s * (W / 2 - .06), 1.09, -.25), (s * (W / 2 - .06), 1.09, D / 2), (s * (W / 2 - .06), H, D / 2), (s * (W / 2 - .06), H, -.25)], [(0, 1, 2, 3)] if s < 0 else [(3, 2, 1, 0)], warm.but(color="b57a44", glow=.26), double=True)
    r = random.Random(3)
    for y in (1.42, 1.8):
        m.box(0, y, -.17, W - .2, .025, .16, WOOD_D.but(glow=.08), bev=0)
        x = -W / 2 + .2
        while x < W / 2 - .2:
            w, h = .05 + r.random() * .09, .08 + r.random() * .18
            c = r.choice(["8f4a38", "5f7d74", "c9b27c", "56687a", "a88448", "7f8a5e"])
            if r.random() < .5:
                m.box(x + w / 2, y + .025, -.16, w, h, .1, Mat(c, .7, glow=.12, vary=.1), bev=0)
            else:
                m.lathe(x + w / 2, y + .025, -.16, [(w / 2, 0), (w / 2, h * .8), (0, h)], Mat(c, .5, glow=.14, vary=.1), n=6)
            x += w + .07 + r.random() * .14
    m.lathe(.0, H - .3, .2, [(.13, 0), (.1, .06), (.015, .3)], ENAMEL, n=9, soft=50)
    m.ball(0, H - .29, .2, .055, BULB, sub=1)
    # front: glazing bars, one half open, a counter with a grille
    z = D / 2 - .03
    for x in (-.52, .52):
        m.box(x, 1.09, z, .06, H - 1.1, .06, PAINT, bev=.01)
    m.box(-.79, 1.62, z, .48, .035, .04, PAINT, bev=.006); m.box(.79, 1.62, z, .48, .035, .04, PAINT, bev=.006)
    for i in range(5):
        m.rod((-.42 + i * .21, 1.52, z), (-.42 + i * .21, 2.05, z), .009, GILT, n=3)
    for y in (1.52, 2.05):
        m.rod((-.5, y, z), (.5, y, z), .012, GILT, n=4)
    for k in range(4):
        a0, a1 = PI * k / 4, PI * (k + 1) / 4
        m.rod((.42 * math.cos(a0), 2.05 + .13 * math.sin(a0), z), (.42 * math.cos(a1), 2.05 + .13 * math.sin(a1), z), .01, GILT, n=3)
    m.box(0, 1.05, D / 2 + .1, 1.16, .045, .34, WOOD_L, bev=.012)
    for s in (-.45, .45):
        m.prism([(0, 0), (.2, .22), (.2, .26), (0, .26)], .05, PAINT, x=s, y=.79, z=D / 2 + .02, axis="x", bev=.008)
    m.lathe(-.35, 1.095, D / 2 + .12, [(.05, 0), (.055, .015), (.04, .05), (0, .085)], BRONZE, n=8)  # counter bell
    m.box(.3, 1.095, D / 2 + .1, .2, .1, .14, WOOD, bev=.008, ry=.2)
    for i in range(2):
        m.box(.26 + i * .07, 1.19, D / 2 + .1, .035, .05, .1, (PAPER, RED, PAPER)[i], bev=0, ry=.2, rz=.08 * (i - 1))
    # sign over the window
    m.box(0, H + .03, D / 2 + .035, 1.5, .27, .035, INK.but(color="23413b", vary=.1, wear=.5, edge="a99a76", dirt=.3), bev=.01)
    text(m, "TICKETS", 0, H + .085, D / 2 + .056, .155, PAINT.but(wear=.3, dirt=.2, streak=.2), w=.17)
    # hipped tin roof with standing seams and a finial
    y0, y1, ov, rd = H + .39, H + .92, .3, .42
    a = [(-W / 2 - ov, y0, D / 2 + ov), (W / 2 + ov, y0, D / 2 + ov), (W / 2 + ov, y0, -D / 2 - ov), (-W / 2 - ov, y0, -D / 2 - ov)]
    b = [(-rd, y1, 0), (rd, y1, 0)]
    tin = TIN.but(color="6f8580", rust=.3, metal=.35)
    m.faces(a + b, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)], tin, soft=10)
    for i in range(5):
        t = (i + .5) / 5
        for s in (1, -1):
            p, q = lerp(a[0] if s > 0 else a[3], a[1] if s > 0 else a[2], t), lerp(b[0], b[1], t)
            m.beam((p[0], p[1] + .012, p[2]), (q[0], q[1] + .012, q[2]), .022, .022, tin, bev=0)
    for s in (0, 1):
        for t in (0,):
            p, q = a[[0, 1][s]] if t == 0 else a[[3, 2][s]], b[s]
            m.beam(p, (q[0], q[1] + .01, q[2]), .05, .04, tin.but(rust=.45), bev=.008)
    m.lathe(0, y1 + .02, 0, [(.05, 0), (.03, .05), (.06, .1), (.012, .2), (0, .36)], GILT, n=7)
    m.tube([(-W / 2 - ov, y0 - .01, D / 2 + ov + .02), (W / 2 + ov, y0 - .03, D / 2 + ov + .02)], .035, CAST_D, n=6)
    # striped canvas put up to patch the front, rolled back
    m.cyl(-W / 2 - .02, H - .1, D / 2 + .1, .055, W + .04, Mat("b9a77e", .95, vary=.2, scale=5, wear=.3, dirt=.5), n=7, axis="x")
    for x in (-.8, 0, .8):
        m.torus(x, H - .1, D / 2 + .1, .06, .008, LEATHER_D, n=7, k=3, axis="x")
