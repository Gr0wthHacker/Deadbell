import math
from kit import model
from kit_mats import *
from kit_street import fire
from meshlib import PI, Mat


def pine(m, h, r, tiers, col, lean=0.0, bare=.18):
    rnd = m.rng
    m.lathe(0, 0, 0, [(r * .16, 0), (r * .095, h * .05), (r * .07, h * .4), (r * .02, h * .93)], BARK, n=7)
    n = 11
    for t in range(tiers):
        f = t / (tiers - 1)
        y = h * (bare + (.86 - bare) * f)
        rr = r * (1 - f) ** .85 * (1 + .1 * math.sin(t * 7)) + r * .13
        th = h * .2 * (1 - .35 * f)
        off = rnd.random() * 6
        vs, fs = [(lean * f, y + th, 0)], []
        for i in range(n * 2):  # zigzag skirt with drooping tips
            a = off + PI * i / n
            tip = i % 2 == 0
            q = rr * ((1 + .2 * (rnd.random() - .5)) if tip else .62)
            vs.append((lean * f + q * math.cos(a), y - (th * .28 if tip else -.06 * th) * (1 + .4 * rnd.random()), q * math.sin(a)))
        k = n * 2
        for i in range(k):
            fs.append((0, 1 + (i + 1) % k, 1 + i))
        # mid ring gives the bough its bend
        vs2, fs2 = [], []
        vs2.append(vs[0])
        for i in range(k):
            p = vs[1 + i]
            vs2.append((lean * f + (p[0] - lean * f) * .48, y + th * .42, p[2] * .48))
        vs2 += vs[1:]
        for i in range(k):
            j = (i + 1) % k
            fs2 += [(0, 1 + j, 1 + i), (1 + i, 1 + j, 1 + k + j, 1 + k + i)]
        under = [(1 + k + i, 1 + k + (i + 1) % k, 1 + (i + 1) % k, 1 + i) for i in range(k)]
        m.faces(vs2, fs2, col.but(grad=(.72, 1.3)), soft=35)
        m.faces(vs2, under, col.but(color="2c4d38"), soft=35)
        for i in range(0, k, 4):  # light caught on some tips
            p = vs[1 + i]
            m.faces([(p[0] * 1.0, p[1] + .04, p[2]), (p[0] * .72, p[1] + .16 * th + .1, p[2] * .72 + .12), (p[0] * .72 + .1, p[1] + .16 * th + .1, p[2] * .72 - .1)], [(0, 1, 2)], LEAF_Y.but(color="7f9a58"), double=True)


@model(seed=1, ao_dist=.9)
def pine_a(m):
    pine(m, 7.5, 1.6, 6, PINE)


@model(seed=2, ao_dist=.9)
def pine_b(m):
    pine(m, 6.3, 1.4, 5, PINE.but(color="4e7a4c"), .15, .22)


@model(seed=3, ao_dist=.9)
def pine_c(m):
    pine(m, 8.0, 1.7, 7, PINE.but(color="3a675a"), -.1, .15)


@model(seed=3)
def stump(m):
    m.lathe(0, 0, 0, [(.42, 0), (.3, .1), (.27, .4)], BARK, n=10); m.cyl(0, .4, 0, .27, .02, WOOD_L, n=10)
    for r in (.2, .12, .05):
        m.torus(0, .42, 0, r, .008, WOOD_D, n=12, k=3)
    for i in range(5):
        a = i * 1.3
        m.tube([(.25 * math.cos(a), .1, .25 * math.sin(a)), (.42 * math.cos(a), .02, .42 * math.sin(a))], .08, BARK, n=5, r2=.02)
    m.prism([(-.02, 0), (.12, .02), (.1, .16), (-.04, .22)], .04, WOOD_L, y=.4, z=-.16, bev=0)
    m.beam((.05, .38, .04), (.36, .86, .1), .04, .05, WOOD_L); m.prism([(-.12, -.07), (.1, -.04), (.1, .06), (-.14, .1)], .03, STEEL, x=.08, y=.45, z=.04, bev=.004)  # axe
    for i in range(3):
        m.lathe(-.3 + .07 * i, .02, .24 + .05 * (i % 2), [(.02, 0), (.015, .07), (.06, .08), (.04, .12), (0, .13)], RED if i else CREAM, n=6)


@model(seed=4)
def log(m):
    m.cyl(-1.45, .27, 0, .27, 2.9, BARK, n=9, axis="x", cut=.5, cap=False, r2=.23)
    for x, r in ((-1.46, .265), (1.44, .225)):
        m.cyl(x, .27, 0, r, .02, WOOD_L, n=9, axis="x"); m.torus(x + (0 if x < 0 else .02), .27, 0, r * .55, .008, WOOD_D, n=10, k=3, axis="x")
    m.rod((-.5, .45, .05), (-.7, .85, .22), .06, BARK, 5, r2=.03); m.rod((.7, .4, -.1), (.85, .62, -.38), .05, BARK, 5, r2=.025)
    for i in range(9):
        m.ball(-1.1 + i * .27, .47 - .012 * i, .06 * math.sin(i * 3), .13, LEAF_Y.but(color="7c9147") if i % 3 else LEAF, sub=1, s=(1.4, .4, 1.1), bump=.5)
    for i in range(3):
        m.cyl(.1 + i * .1, .3 + .04 * i, .24, .07, .02, ORANGE, n=7, axis="z")


def rock(m, r, n, c):
    rnd = m.rng
    for i in range(n):
        a, d = i * 2.2, 0 if i == 0 else r * .7
        s = r if i == 0 else r * (.35 + .25 * rnd.random())
        m.ball(d * math.cos(a), s * .45, d * math.sin(a), s, c, sub=2 if i == 0 else 1, bump=.7, s=(1, .85, .9), bs=1.5, flat=-s * .45, soft=28)
    for i in range(5):
        a = i * 1.7
        m.ball(r * .5 * math.cos(a), r * (1.0 if i % 2 else .85), r * .4 * math.sin(a), .14, LEAF_Y.but(color="7c9147"), sub=1, s=(1.4, .35, 1.2), bump=.5)


@model(seed=5)
def rock_a(m):
    rock(m, .56, 4, STONE.but(color="999a94", vary=.2))


@model(seed=8)
def rock_b(m):
    rock(m, .42, 5, STONE.but(color="8f9590", vary=.2))


@model(seed=6)
def bush(m):
    m.ball(0, .36, 0, .36, LEAF_D.but(color="38562e"), sub=1)
    for i in range(20):
        e = [.2, .45, .7][i % 3]
        a, d = i * 2.4, [.46, .38, .16][i % 3]
        m.ball(d * math.cos(a), e, d * math.sin(a), .2, [LEAF, LEAF_D, LEAF, LEAF_Y, LEAF][i % 5].but(grad=(.55, 1.2)), sub=1, bump=.9, bs=3, soft=30)
    for i in range(8):
        a = i * .8
        m.ball(.5 * math.cos(a), .5 + .17 * (i % 3 - 1), .5 * math.sin(a), .045, RED, sub=1)


@model(seed=2)
def tent(m):
    C = Mat("d08a3c", .92, vary=.1, wear=.3); D = C.but(color="a8662c")
    # ridge tent, door open to +z
    for s in (-1, 1):
        vs, fs = [], []
        for k in range(4):
            z = -1.3 + k * .87
            sag = .1 if 0 < k < 3 else 0
            for t in range(4):
                u = t / 3
                vs.append((s * (1.25 * u), 1.55 * (1 - u) - sag * math.sin(u * PI) - (.05 if 0 < k < 3 else 0), z))
        for k in range(3):
            for t in range(3):
                q = [k * 4 + t, k * 4 + t + 1, (k + 1) * 4 + t + 1, (k + 1) * 4 + t]
                fs.append(q if s < 0 else q[::-1])
        m.faces(vs, fs, C if s > 0 else C.but(color="c47f36"), double=True, soft=45)
        m.box(s * .62, .62, -.02, .34, .3, .02, D, bev=.004, rz=-s * .0) if False else None
        # tied-back door flaps
        m.faces([(0, 1.5, 1.32), (s * 1.18, .04, 1.32), (s * .95, .04, 1.42), (s * .62, .5, 1.4)], [(0, 1, 2, 3)] if s > 0 else [(3, 2, 1, 0)], D, double=True)
        for z in (-1.3, 1.31):
            m.rod((s * 1.25, .06, z), (s * 1.48, 0, z * 1.05), .012, CREAM, 4); m.box(s * 1.48, 0, z * 1.05, .04, .1, .04, STEEL, bev=0, rz=s * .3)
    m.faces([(0, 1.52, -1.3), (1.2, .02, -1.3), (-1.2, .02, -1.3)], [(0, 1, 2)], D, double=True)
    m.rod((0, 0, 1.33), (0, 1.62, 1.33), .025, WOOD, 5); m.rod((0, 1.56, -1.32), (0, 1.56, 1.34), .02, WOOD, 5)
    m.box(0, .01, 0, 2.2, .02, 2.5, CANVAS, bev=0); m.box(-.4, .03, .1, .6, .1, 1.8, BLUE, bev=.04); m.ball(-.4, .16, -.68, .22, CREAM, sub=1, s=(1.1, .45, .7)); m.box(.5, .03, .7, .4, .34, .3, GREEN, bev=.05)
    m.lathe(.75, .02, 1.2, [(.07, 0), (.08, .03), (.06, .06), (.06, .18), (.08, .2), (.03, .26), (0, .27)], LIT, n=7)


@model(seed=9)
def campfire(m):
    for i in range(9):
        a = i * .698
        m.ball(.42 * math.cos(a), .06, .42 * math.sin(a), .12 + .02 * (i % 3), STONE_D if i % 2 else STONE, sub=1, bump=.5, s=(1, .75, 1))
    m.cyl(0, 0, 0, .34, .03, HAZ_K, n=10); m.cyl(0, .03, 0, .24, .02, Mat("f05a18", glow=1, vary=.5, scale=10, wear=0, dirt=0), n=9)
    for i in range(5):
        a = i * 1.256
        m.rod((.32 * math.cos(a), .05, .32 * math.sin(a)), (-.04 * math.cos(a), .38, -.04 * math.sin(a)), .045, BARK, 5, r2=.03)
    fire(m, 0, .08, 0, .95)


@model()
def picnic(m):
    for x in (-.62, .62):
        m.beam((x, 0, -.62), (x, .74, -.18), .08, .05, WOOD_D); m.beam((x, 0, .62), (x, .74, .18), .08, .05, WOOD_D); m.box(x, .38, 0, .05, .09, 1.5, WOOD_D, bev=.01); m.box(x, .66, 0, .05, .09, .74, WOOD_D, bev=.01)
    for k in range(5):
        m.box(0, .74, -.3 + k * .15, 1.75, .045, .135, WOOD if k % 2 else WOOD_L, bev=.01, cut=.6)
    for s in (-1, 1):
        for k in range(2):
            m.box(0, .46, s * (.62 + k * .14), 1.75, .04, .13, WOOD, bev=.01, cut=.6)
    m.box(.1, .786, 0, .7, .006, .56, RED.but(rough=.95, metal=0), bev=0, ry=.2); m.lathe(-.5, .785, .1, [(.05, 0), (.06, .1), (.05, .12), (0, .12)], TEAL, n=7); m.box(.15, .79, .02, .34, .2, .22, WOOD_L, bev=.03, ry=.2); m.tube([(.0, .98, .05), (.15, 1.12, .02), (.3, .98, -.01)], .012, WOOD_D, n=4)


def blades(m, n, r, h, mats, w=.05):
    rnd = m.rng
    by = {}
    for i in range(n):
        a, d = rnd.random() * 6.28, r * math.sqrt(rnd.random())
        x, z = d * math.cos(a), d * math.sin(a)
        b = rnd.random() * 6.28
        hh = h * (.65 + .5 * rnd.random())
        bx, bz = .32 * hh * math.cos(b), .32 * hh * math.sin(b)
        px, pz = -math.sin(b) * w, math.cos(b) * w
        by.setdefault(i % len(mats), []).append(((x - px, 0, z - pz), (x + px, 0, z + pz), (x + bx, hh, z + bz)))
    for k, ts in by.items():
        vs = [p for t in ts for p in t]
        m.faces(vs, [(j, j + 1, j + 2) for j in range(0, len(vs), 3)], mats[k], double=True)


@model(seed=4, ao=.5)
def tallgrass(m):
    blades(m, 34, .5, .8, [GRASS.but(grad=(.8, 1.45)), GRASS.but(color="6f8a45", grad=(.8, 1.4)), GRASS.but(color="b0a55c", grad=(.8, 1.3))], .055)


@model(seed=4, ao=.6)
def fern(m):
    F = LEAF.but(color="5c8a45", grad=(.7, 1.2))
    for i in range(9):
        a = i * .698 + .1
        L = .42 + .06 * (i % 3)
        pts = [(0, .04, 0), (L * .4, .3, 0), (L * .75, .36, 0), (L * 1.05, .22, 0)]
        w = [.03, .1, .08, .0]
        vs, fs = [], []
        for (x, y, _), q in zip(pts, w):
            vs += [(x, y - q * .35, -q), (x, y, 0), (x, y - q * .35, q)]
        for k in range(3):
            b = k * 3
            fs += [(b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4)]
        with m.at(ry=a):
            m.faces(vs, fs, F if i % 2 else LEAF_Y.but(color="7e9d4d", grad=(.7, 1.2)), double=True, soft=20)


@model(seed=11, ao_dist=.6)
def deadtree(m):
    G = BARK.but(color="8a7d70")
    m.tube([(0, -.05, 0), (.05, 1.0, .02), (-.08, 2.0, .05), (.1, 3.0, 0), (.0, 3.8, -.1), (.15, 4.5, -.1)], .24, G, n=7, r2=.03)
    for i, (y, a, L) in enumerate(((1.6, .3, 1.1), (2.1, 2.6, 1.2), (2.5, 4.4, 1.0), (2.9, 1.4, .9), (3.3, 3.4, .8), (3.6, 5.6, .7))):
        c, s = math.cos(a), math.sin(a)
        m.tube([(0, y, 0), (L * .5 * c, y + .25, L * .5 * s), (L * .8 * c, y + .7, L * .8 * s), (L * c, y + 1.0, L * s)], .085 - .008 * i, G, n=5, r2=.015)
        m.tube([(L * .5 * c, y + .25, L * .5 * s), (L * .9 * c - .2 * s, y + .4, L * .9 * s + .2 * c), (L * 1.15 * c - .3 * s, y + .75, L * 1.15 * s + .3 * c)], .04, G, n=4, r2=.01)
    for i in range(5):
        a = i * 1.3
        m.tube([(.12 * math.cos(a), .15, .12 * math.sin(a)), (.5 * math.cos(a), .0, .5 * math.sin(a))], .1, G, n=5, r2=.02)
    # a crow
    m.ball(.85, 2.68, .3, .1, HAZ_K, sub=1, s=(1.5, .9, .8)); m.ball(1.0, 2.78, .33, .06, HAZ_K, sub=1); m.rod((1.04, 2.78, .34), (1.14, 2.76, .37), .015, HAZ_Y, 4, r2=.002)
