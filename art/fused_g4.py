"""Fused guns that keep time: a roll of drums, a typewriter, a parade, a concert grand, a tree full of birds at sunrise."""
from fuse_lib import *


def globe(m, c, r, mat, n=16, k=8, a0=-90, a1=90, soft=80):
    """A round ball made of rings, or a cap of one from height a0 to a1 in degrees"""
    P = [(max(0, r * cos(math.radians(a0 + (a1 - a0) * i / k))), r * sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]
    m.lathe(*c, [(0 if q < 1e-4 else q, y) for q, y in P], mat, n=n, soft=soft)


def star(r, k=.42, n=5, a0=PI / 2):
    return [((r if i % 2 == 0 else r * k) * cos(a0 + PI * i / n), (r if i % 2 == 0 else r * k) * sin(a0 + PI * i / n)) for i in range(2 * n)]


def harlequin(m, R, h, n, rows, A, B, y0=0):
    """The wall of a drum in two tones of lozenges, standing on y0"""
    vs = {}
    def v(L, i, j):
        k = (i % (2 * n), j)
        if k not in L:
            L[k] = len(L)
        return L[k]
    for col, mat in ((0, A), (1, B)):
        L, fs = {}, []
        for j in range(2 * rows):  # every small triangle belongs to one lozenge
            for i in range(2 * n):
                if (i + j) % 2 == 0:
                    t = [(i, j), (i + 1, j + 1), (i - 1, j + 1)]
                    fs.append((t, j, i, 1))
                else:
                    t = [(i, j + 1), (i - 1, j), (i + 1, j)]
                    fs.append((t, j, i, 0))
        keep = []
        for t, j, i, up in fs:
            # the lozenge's own middle row: even rows of middles are light, odd rows dark
            mid = j + 1 if up else j
            if (mid % 2) == col:
                keep.append(tuple(v(L, *p) for p in t))
        pts = [None] * len(L)
        for (i, j), k in L.items():
            a = PI * i / n
            pts[k] = (R * sin(a), y0 + h * j / (2 * rows), R * cos(a))
        bm = bmesh.new()
        V = [bm.verts.new(p) for p in pts]
        for t in keep:
            f = bm.faces.new([V[q] for q in t])
            f.normal_update()
            c = f.calc_center_median()
            if f.normal.x * c.x + f.normal.z * c.z < 0:
                f.normal_flip()
        m._bevel(bm, 0)
        m.add(bm, mat, None, 60)


# ================================================================ Drum Roll: three drums, each bigger than the last, bent into the shape of a horn
PEA = M("0f6d8e", .3, .35, vary=.1, edge="7fd6e6")
PEAL = M("35b3b6", .3, .35, vary=.1, edge="c4fbf4")
CHROME = M("cfd6da", .26, .55, edge="ffffff")
CHROMD = M("8b979e", .36, .5, edge="dfe8ec")
SKIN = M("f4ead2", .6, 0, vary=.05, edge="fffaf0")
MAPLE = M("dba45e", .45, 0, vary=.12, scale=12, streak=.2, edge="ffdca4")
TANG = M("e8622c", .42, .05, edge="ffb48c")
CYMB = M("e6b440", .3, .55, edge="fff0b0")
FELT = M("efe7d8", .95, 0, vary=.06)


def drum(m, a, d, R, H, n, rows, lugs, back=True):
    """One drum from a along d: lozenge shell, a chrome hoop at each end, lugs with their tension rods"""
    a, d = Vector(a), Vector(d).normalized()
    with aim(m, a, a + d):
        harlequin(m, R, H, n, rows, PEA, PEAL)
        for y, s in ((0, 1), (H, -1)):
            m.lathe(0, 0, 0, [(R - .004, y - s * .002), (R + .009, y - s * .004), (R + .0105, y + s * .002), (R + .009, y + s * .014), (R + .001, y + s * .016)][::s], CHROME, n=2 * n)
        for i in range(lugs):
            g = 2 * PI * (i + .5) / lugs
            with m.at(ry=g):
                m.rod((0, .006, R + .0085), (0, H - .006, R + .0085), .0026, CHROMD, 5)
                m.box(0, H * .5 - H * .13, R + .005, .013, H * .26, .015, CHROME, bev=.004)


def jingleball(m, r, n=18, jing=6):
    """A ball of two calfskin halves in a maple tambourine ring with pairs of small cymbals"""
    for s in (1, -1):
        with m.at(rx=0 if s > 0 else PI):
            globe(m, (0, 0, 0), r * .97, SKIN, n=n, k=5, a0=14, a1=90)
            m.lathe(0, 0, 0, [(r * .985, r * .2), (r * 1.03, r * .2), (r * 1.03, r * .3), (r * .94, r * .31)], CHROME, n=n)
            m.prism(star(r * .42, .42, 6), r * .05, TANG, y=r * .93, axis="y", bev=0)
    N = jing * 3
    for s in (1, -1):
        m.lathe(0, 0, 0, [(r * .96, s * r * .11), (r * 1.02, s * r * .11), (r * 1.02, s * r * .21), (r * .96, s * r * .21)][::s], MAPLE, n=n)
    m.lathe(0, 0, 0, [(r * .84, -r * .16), (r * .84, r * .16)], PEA, n=n)
    for i in range(jing):
        with m.at(ry=2 * PI * i / jing):
            m.box(r * .5, -r * .12, r * .87, r * .13, r * .24, r * .16, MAPLE, bev=0)
            for s in (1, -1):
                m.lathe(0, 0, r * .97, [(r * .2, s * r * .015), (r * .1, s * r * .05), (0, s * r * .085)][::s], CYMB, n=9)


D0, D1, D2 = Vector((0, -.707, .707)), Vector((0, -.375, .927)), Vector((0, .05, 1)).normalized()
A0, A1, A2 = Vector((0, .186, -.182)), Vector((0, .1, -.095)), Vector((0, .06, .068))


@fused("gramophone+kegler", muzzle=[0, .075, .38], L=dict(p=[0, -.145, .2], n=[-.98, .06, -.1], d=[-.12, .05, 1]), mag=[.03, .16, .32], off=[.16, .08, .22], act=[.128, .07, -.055], back=[.128, .05, -.1],
       load=[-.08, -.4, .34, .4, .16, 0], junk=[[.074, .125, -.07], [-.088, .07, .02], [-.1, .16, .2]],
       flash=dict(kind="ring", col="#bff4ff", size=.6), fx=[dict(kind="glow", at=[0, .07, .3], when="fire", col="#ffc79a", n=5), dict(kind="spark", at=[0, .2, -.17], when="fire", col="#ffe6b0", n=3)])
def drum_roll(g):
    """Three drums, each bigger than the last, go one into the other in the bend of a horn. Two sticks roll on the little one, the ball comes out of the big one."""
    b = g.body
    drum(b, A0, D0, .056, .105, 9, 2, 6)
    drum(b, A1, D1, .084, .2, 12, 3, 7)
    with aim(b, A0, A0 + D0):
        b.lathe(0, 0, 0, [(0, -.0042), (.03, -.0042), (.0555, -.0035), (.057, .001)][::-1], SKIN, n=18)
        b.prism(star(.02, .42, 6), .001, TANG, y=-.0052, axis="y", bev=0)
        # the lever that lets the snares off, on the left
        b.box(.0625, .03, 0, .014, .036, .02, CHROME, bev=.004)
        strap(b, [(.07, .04, 0), (.082, .026, 0), (.086, .006, 0)], .011, .004, CHROME, side=Z, k=6)
    with aim(b, A1, A1 + D1):
        b.lathe(0, 0, 0, [(.045, -.006), (.084, .001)], SKIN, n=24)
    # the big drum slides out over the middle one with every beat
    w = g.part("big", tuple(A2), dict(kind="slide", by=[0, .003, .06], back=.4))
    drum(w, (0, 0, 0), D2, .132, .195, 13, 3, 8)
    with aim(w, (0, 0, 0), D2):
        w.lathe(0, 0, 0, [(.083, -.004), (.132, .001)], SKIN, n=26)
        # a horn's lip in front, lacquered inside
        w.lathe(0, 0, 0, [(.134, .19), (.141, .205), (.156, .222), (.1625, .23)], CHROME, n=28)
        w.lathe(0, 0, 0, [(.1625, .23), (.164, .234), (.1615, .2365), (.158, .234)], CYMB, n=28)
        w.lathe(0, 0, 0, [(.158, .234), (.145, .222), (.124, .211), (.1, .206)], TANG, n=28)
        w.lathe(0, 0, 0, [(.1, .204), (.1005, .211), (.096, .214), (.091, .21), (.088, .19), (.06, .1), (0, .1)], CHROMD, n=24)
    # a plate with a star on the big drum
    for s in (-1, 1):
        with w.at(s * .13, .005, .1, rz=-s * PI / 2, ry=0):
            w.lathe(0, 0, 0, [(.021, 0), (.021, .006), (.018, .0085), (0, .0085)], CYMB, n=18)
            w.prism(star(.0145, .42, 5), .002, TANG, y=.008, axis="y", bev=0)
    x = g.part("ball", (0, .074, .268), dict(kind="spin", axis=[1, .25, 0], idle=.1, fire=3, also=dict(kind="slide", by=[0, 0, .09], back=.45)))
    with x.at(rx=1.0, rz=.45):
        jingleball(x, .083)
    # the cradle that carries it all: one chrome casting from the hand to the front grip
    def spine(t):
        loft(t, [(0, .018, -.105, .012, .008), (0, .0, -.06, .017, .015), (0, -.026, .0, .021, .018), (0, -.058, .05, .02, .013), (0, -.0945, .1, .017, .009), (0, -.096, .17, .018, .009), (0, -.093, .25, .015, .008), (0, -.088, .28, .01, .005)], CHROMD, n=12)
        t.cyl(0, -.108, .2, .02, .015, CHROMD, n=16)
        strap(t, [(0, -.015, .0), (0, -.045, -.003)], .036, keys((0, .06), (1, .046)), CHROMD)
    cast(b, CHROMD, spine, voxel=.0042, tris=700)
    # right hand: ribbed rubber in drummer's orange
    for k in range(7):
        y, z = -.05 - .0155 * k, -.003 - .0034 * k
        strap(b, [(0, y + .0068, z + .0015), (0, y - .0068, z - .0015)], .036 + .0035 * (k == 6), .046 + .004 * (k == 6), TANG, k=12)
    strap(b, [(0, -.1485, -.0245), (0, -.156, -.026)], .04, .05, CHROME, k=12)
    trigger(b, .046, -.045, CYMB, CHROMD, z1=.1, low=-.1)
    # left hand: a mallet, head down
    b.lathe(0, 0, .2, [(.0, -.238), (.017, -.236), (.026, -.226), (.0285, -.213), (.026, -.2), (.0175, -.192)], FELT, n=16)
    b.lathe(0, 0, .2, [(.0145, -.194), (.0165, -.185), (.0195, -.165), (.0205, -.14), (.018, -.118), (.0165, -.106)], MAPLE, n=14)
    b.lathe(0, 0, .2, [(.0185, -.19), (.0195, -.187), (.0185, -.184)], TANG, n=14)
    # two sticks in sprung clips
    for sx in (-1, 1):
        q = Vector((sx * .066, .142, .012))
        b.rod((sx * .06, .105, -.0), tuple(q), .006, CHROME, 8)
        b.cyl(q.x - .009, q.y, q.z, .0105, .018, CHROME, n=12, axis="x", bev=.002)
        k = g.part("stick%d" % (sx > 0), tuple(q), dict(kind="swing", axis="x", angle=-.26, time=.14 if sx > 0 else .2))
        d = Vector((-sx * .046, .106, -.2))
        k.tube([d * t for t in (-.24, -.22, .3, .72, .93)], .0078, MAPLE, n=8, r2=.0042)
        with aim(k, d * .915, d * 1.05):
            k.lathe(0, 0, 0, [(.0035, 0), (.0068, .007), (.0062, .014), (0, .02)], MAPLE, n=8)
        with aim(k, d * .06, d):
            k.lathe(0, 0, 0, [(.0078, 0), (.0092, .004), (.0088, .04), (.0072, .044)], TANG, n=8)
    # the cymbal on its arm
    b.tube(curve([(0, .108, .0), (0, .17, .01), (0, .205, .035), (0, .236, .062)], 3), .006, CHROME, n=8)
    b.cyl(0, .098, -.0, .013, .016, CHROME, n=12, bev=.002)
    c = g.part("cymbal", (0, .24, .066), dict(kind="swing", axis="x", angle=.35, time=.8))
    with c.at(rx=.28):
        P = [(.09, -.006), (.078, -.0025), (.0765, -.0032), (.063, .0002), (.0615, -.0004), (.048, .0025), (.0465, .002), (.027, .0062), (.0225, .011), (.016, .0165), (.007, .018)]
        c.lathe(0, 0, 0, P, CYMB, n=26, soft=30)
        c.lathe(0, 0, 0, [(.007, .014), (.02, .009), (.045, .0), (.09, -.007), (.09, -.006)], CYMB, n=26)
        c.lathe(0, .016, 0, [(.012, 0), (.012, .006), (.006, .007)], FELT, n=10)
        c.cyl(0, .02, 0, .004, .016, CHROME, n=6)
        c.box(0, .025, 0, .024, .007, .005, CHROME, bev=.0015)
        c.lathe(0, -.006, 0, [(.006, -.002), (.012, 0), (.012, .012)], FELT, n=10)
    # the crank of a gramophone: it winds the drummer up
    boss(b, .076, .07, -.03, [(.02, 0), (.02, .012), (.016, .016), (.009, .018), (.009, .026)], CYMB, 1, n=16)
    strap(b, curve([(.103, .07, -.028), (.106, .064, -.045), (.106, .058, -.062)], 3), .013, .007, CHROME, side=Y, k=8)
    b.cyl(.105, .058, -.062, .005, .012, CHROME, n=8, axis="x")
    b.lathe(.112, .058, -.062, [(.008, 0), (.013, .008), (.0125, .02), (.007, .028), (0, .029)], SKIN, n=12, axis="x")
    jingleball(g.loose("x_ball"), .3, 16)


# ================================================================ Typewriter: a portable that types nails, with the horn it dictates through
JADE = M("3f9b7c", .38, .12, vary=.12, scale=30, edge="a8ecd0")
JADED = M("246650", .5, .1, vary=.1, scale=30, edge="6fbf9f")
IVK = M("f6ecd2", .3, 0, edge="ffffff", vary=.03)
RUBB = M("24262c", .55, .05, vary=.05, edge="6a7078")
PAPER = M("fbf6e8", .8, 0, vary=.02, edge="ffffff")
TYPED = M("3a3f4a", .8, 0, wear=0)
RIBR = M("c8303a", .6, 0, edge="ff8a88")
PINKR = M("f0a0a0", .85, 0, edge="ffd0cc")


def deck(z):
    """How high the key deck stands at z"""
    return .062 + (z + .13) * .3


@fused("gramophone+nailer", muzzle=[0, .066, .4], L=dict(p=[0, -.066, .165]), sight=[0, .25, -.02], mag=[.062, .15, .055], off=[.17, .1, .03], act=[.12, .165, .09], item=["spool", .1],
       load=[-.05, -.2, .32, .45, .4, -.3], junk=[[.09, .06, .13], [-.09, .06, .13], [-.088, .05, -.04]],
       flash=dict(kind="star", col="#fff2cc", size=.42), fx=[dict(kind="spark", at=[0, .16, .1], when="fire", col="#ffe9b0", n=3), dict(kind="smoke", at=[0, .07, .38], when="hot", col="#d8d2c4", n=2)])
def typewriter(g):
    b = g.body
    def case(t):
        # two cheeks with the key deck sunk between them, and a round nose
        for s in (-1, 1):
            t.prism(line([(-.142, .024), (-.05, .016), (.08, .016), (.17, .022), (.196, .06), (.178, .108), (.13, .128), (.06, .13), (.02, .116), (-.03, .094), (-.1, .072), (-.146, .052)], 4), .022, JADE, x=s * .078, axis="x", bev=.004)
        t.prism(line([(-.144, .02), (.0, .012), (.17, .02), (.196, .06), (.178, .1), (.14, .112), (.1, .06), (.04, .05), (-.1, .046), (-.142, .046)], 4), .15, JADE, axis="x", bev=.004)
        strap(t, curve([(0, .03, .0), (0, -.04, -.006), (0, -.09, -.018), (0, -.124, -.028)]), keys((0, .04), (.5, .034), (1, .038)), keys((0, .07), (.35, .045), (1, .046)), JADE)
    cast(b, JADE, case, voxel=.0042, tris=1900)
    # a trim line of chrome along each cheek and the maker's plate on the nose
    for sx in (-1, 1):
        b.tube([(sx * .0905, y, z) for z, y in line([(-.13, .038), (-.05, .034), (.08, .034), (.15, .042), (.166, .066), (.152, .094), (.11, .108), (.06, .108)], 2)], .0028, CHROME, n=4)
        screw(b, (sx * .089, .058, .0), (sx, 0, 0), .006, CHROME)
    # keys: four rows on their steps, ivory in chrome rims
    for r in range(4):
        z = -.118 + r * .027
        y = deck(z) - .004
        b.box(0, y - .02, z + .003, .132, .019, .0235, JADED, bev=.002, rx=-.05)
    b.box(0, .041, -.139, .09, .009, .011, IVK, bev=.003)
    ks = [g.part("keys%d" % k, (0, 0, 0), dict(kind="slide", by=[0, -.007, 0], back=(.09, .16, .12)[k])) for k in range(3)]
    for r in range(4):
        z = -.118 + r * .027
        n = 8 if r % 2 else 7
        for i in range(n):
            x, y = (i - (n - 1) / 2) * .0172, deck(z)
            m = ks[(i * 2 + r) % 3]
            m.cyl(x, y - .012, z, .0022, .014, CHROMD, n=4, cap=False)
            m.lathe(x, y, z, [(.0084, 0), (.0069, .0047)], CHROME, n=10)
            m.lathe(x, y, z, [(.0069, .0046), (0, .004)], RIBR if (r, i) == (3, 0) else IVK, n=10)
            if (r, i) != (3, 0):  # the letter
                for k in range(2):
                    q = (i * 5 + r * 3 + k * 4) % 8 * PI / 4
                    o, u, v = Vector((x + .0018 * cos(q), y + .0048, z + .0018 * sin(q))), Vector((cos(q), 0, -sin(q))) * .0029, Vector((sin(q), 0, cos(q))) * .0007
                    m.faces([o - u - v, o - u + v, o + u + v, o + u - v], [(0, 1, 2, 3)], TYPED)
    # the well and the type bars lying in it like a fan
    W = Vector((0, .084, .066))
    b.lathe(W.x, W.y - .018, W.z, [(0, .0), (.05, .004), (.064, .024)], RUBB, n=20)
    def bar(m, a, o):
        d = Vector((sin(a), .34, -cos(a))) * .058
        q = Vector((cos(a), 0, sin(a)))
        strap(m, [o, o + d], .0034, .005, CHROME, side=q, k=4, sq=1)
        with aim(m, o + d * .98, o + d * 1.16):
            m.box(0, 0, 0, .0062, .009, .0085, CHROME, bev=0)
    fan = [(-6 + i) * .235 for i in range(13)]
    for i, a in enumerate(fan):
        o = Vector((sin(a), 0, -cos(a))) * .012
        if i in (3, 6, 8, 10):
            k = g.part("type%d" % i, tuple(W + o), dict(kind="swing", axis=[round(cos(a), 3), 0, round(sin(a), 3)], angle=1.45, time=(.12, .17, .14, .21)[(3, 6, 8, 10).index(i)]))
            bar(k, a, Vector((0, 0, 0)))
        else:
            bar(b, a, W + o)
    # ribbon spools, black and red
    for s in (-1, 1):
        k = g.part("spool%d" % (s > 0), (s * .066, .126, .05), dict(kind="spin", axis="y", idle=.0, fire=1.2, **(dict(also=dict(kind="drop", by=[.03, .1, 0])) if s > 0 else {})))
        k.lathe(0, 0, 0, [(.0335, 0), (.0335, .003), (.027, .004)], CHROME, n=18)
        k.lathe(0, 0, 0, [(.027, .003), (.027, .0085)], RUBB, n=16)
        k.lathe(0, 0, 0, [(.027, .0085), (.027, .014)], RIBR, n=16)
        k.lathe(0, 0, 0, [(.03, .0135), (.0345, .0155), (.0335, .018), (.026, .0185), (.02, .0165), (.008, .017), (.0075, .026), (0, .028)], CHROME, n=18)
        for i in range(3):
            with k.at(ry=i * 2 * PI / 3):
                k.cyl(.0145, .0155, 0, .0045, .0022, JADED, n=8)
        b.tube([(s * .036, .133, .062), (s * .03, .142, .083), (s * .012, .152, .0865)], .0035, RIBR, n=4)
    b.box(0, .146, .0865, .03, .014, .002, RIBR, bev=0)
    # rails for the carriage
    for z, y in ((.088, .124), (.138, .126)):
        b.cyl(-.104, y, z, .0045, .208, CHROME, n=8, axis="x", bev=.001)
    c = g.part("carriage", (0, .154, .113), dict(kind="slide", by=[-.035, 0, 0], back=.22))
    CW = .25
    c.box(0, -.026, .004, CW - .03, .008, .06, JADED, bev=.003)
    c.cyl(-CW / 2 + .012, 0, 0, .0195, CW - .024, RUBB, n=20, axis="x")
    for s in (-1, 1):
        c.prism(line([(-.028, -.026), (.032, -.026), (.034, -.004), (.02, .02), (-.004, .027), (-.024, .016)], 2), .011, JADE, x=s * (CW / 2 - .01), axis="x", bev=.0025)
        with c.at(s * (CW / 2 - .005), 0, 0, rz=-s * PI / 2):
            c.lathe(0, 0, 0, [(.007, 0), (.007, .01), (.017, .011), (.019, .014), (.019, .027), (.016, .03), (0, .031)], RUBB, n=14)
            c.lathe(0, 0, 0, [(.0195, .018), (.0205, .0205), (.0195, .023)], CHROME, n=14)
    # paper: up behind the roller, over the bail and away in a wave
    P = [(y - .154, z - .113) for z, y, _ in curve([(.133, .13, 0), (.139, .17, 0), (.15, .215, 0), (.178, .25, 0), (.214, .256, 0), (.243, .235, 0), (.262, .222, 0), (.283, .23, 0)], 3)]
    strap(c, [(0, y, z) for y, z in P], .19, .0045, PAPER, side=X, k=4, sq=1)
    L = [0]
    for a, q in zip(P, P[1:]):
        L.append(L[-1] + math.dist(a, q))
    def at(d):
        for i in range(len(P) - 1):
            if L[i + 1] >= d:
                t = (d - L[i]) / (L[i + 1] - L[i])
                a, q = Vector((0, *P[i])), Vector((0, *P[i + 1]))
                return a.lerp(q, t), (q - a).normalized()
    n = 0
    d = .045
    while d < L[-1] - .012:
        p, t = at(d)
        u = Vector((0, t.z, -t.y))
        x = -.058
        words = ((.03, .018, .04), (.016, .034, .022), (.04, .024), (.022, .014, .03, .012))[n % 4] if n else (.05,)
        x = -.058 if n else -.025
        for w in words:
            for s in (-1, 1):
                o = p + u * s * .0021
                e = t * .0021
                q = [(-(x), *(o - e).yz), (-(x + w), *(o - e).yz), (-(x + w), *(o + e).yz), (-(x), *(o + e).yz)]
                c.faces(q, [(0, 1, 2, 3)[::s]], TYPED)
            x += w + .007
        d += .0105 if n else .016
        n += 1
    # the bail with its two rubber wheels, and the lever that starts a new line
    c.cyl(-.108, .024, -.002, .0022, .216, CHROME, n=6, axis="x")
    for s in (-1, 1):
        c.cyl(s * .045 - .005, .024, -.002, .0065, .01, RUBB, n=10, axis="x", bev=.001)
    strap(c, curve([(.118, .028, .0), (.134, .036, -.012), (.146, .036, -.04), (.146, .03, -.072)], 3), keys((0, .008), (.7, .009), (1, .014)), .0045, CHROME, side=Y, k=6)
    # the horn it dictates through
    H = [(.024, .188), (.024, .2), (.0195, .206), (.0195, .25), (.0225, .29), (.032, .335), (.05, .37), (.0665, .388)]
    b.lathe(0, .066, 0, H, JADE, n=24, axis="z")
    b.lathe(0, .066, 0, [(.0665, .388), (.0685, .391), (.067, .3945), (.064, .393)], CHROME, n=24, axis="z")
    b.lathe(0, .066, 0, [(.064, .393), (.047, .374), (.029, .34), (.0175, .3), (.012, .26), (0, .26)], IVK, n=24, axis="z")
    for z, r in ((.198, .0255), (.214, .022), (.262, .0215)):
        ring(b, (0, .066, z), Z, r, .003, CHROME, n=16, k=4)
    for i in range(6):  # ribs of the flower
        a = i * PI / 3 + PI / 6
        b.tube([((r + .0006) * cos(a), .066 + (r + .0006) * sin(a), z) for r, z in H[4:]], .0022, CHROME, n=4)
    # the bell at the end of the line, on the right cheek
    with b.at(-.0895, .078, .118, rz=PI / 2):
        b.cyl(0, 0, 0, .005, .012, CHROMD, n=8)
        b.lathe(0, .006, 0, [(.026, 0), (.0275, .003), (.025, .012), (.016, .0195), (.006, .022), (.0055, .026), (0, .027)], CYMB, n=20)
    k = g.part("clapper", (-.096, .05, .13), dict(kind="swing", axis="x", angle=.5, time=.18))
    k.tube([(0, -.018, .012), (-.004, .0, .004), (-.006, .014, .014)], .002, CHROMD, n=5)
    k.ball(-.006, .017, .016, .005, CHROME, sub=1)
    # right hand: black rubber panels with a chrome shoe
    for s in (-1, 1):
        P = line([(-.017, -.028), (.012, -.03), (.008, -.07), (-.004, -.112), (-.041, -.109), (-.029, -.07)], 2)
        b.prism(P, .006, RUBB, x=s * .0178, axis="x", bev=.002)
        for i in range(4):
            y = -.05 - i * .014
            b.box(s * .0212, y, -.006 - i * .0045, .0015, .003, .024, CHROMD, bev=0, rx=-.2)
    strap(b, [(0, -.119, -.027), (0, -.1275, -.029)], .043, .051, CHROME, k=12)
    trigger(b, .046, .016, CHROME, CHROMD, z1=.1, low=-.046)
    # left hand: the red pencil that corrects everything, rubber end down
    b.lathe(0, 0, .165, [(.024, .012), (.024, .004), (.019, -.002)][::-1], CHROME, n=16)
    b.cyl(0, -.106, .165, .0175, .108, RIBR, n=6, soft=20)
    for y in (-.118, -.112, -.106):
        b.lathe(0, y, .165, [(.0175, -.003), (.0188, 0), (.0175, .003)], CYMB, n=14)
    b.lathe(0, 0, .165, [(0, -.148), (.012, -.147), (.0165, -.141), (.0168, -.12)], PINKR, n=14)


# ================================================================ Marching Band: a glockenspiel in a lyre, a plume on each horn, and a tall hat that keeps the time
LACQ = M("f3efe4", .28, 0, edge="ffffff", vary=.02)
UNIF = M("2c4bb0", .7, 0, vary=.08, scale=20, edge="7f9af0")
UNIFD = M("1d2f70", .75, 0, vary=.08, scale=20, edge="5a72c8")
SILV = M("d5dbe0", .26, .55, edge="ffffff")
BRAID = M("eeb942", .4, .4, edge="fff0b0")
PLW = M("fbf7ee", .9, 0, vary=.05, edge="ffffff")
PLR = M("f0482e", .85, 0, vary=.12, scale=20, edge="ff9d7c")
PATENT = M("20222a", .16, .1, edge="8890a4")


def fluted(m, c, d, prof, n, mat, deep=.16, hem=0., lean=(0, 0), under=None, seed=1):
    """Hair combed over a form: prof = [(radius, height)...] from the crown down or up along d, with a lock at every corner. hem: how ragged its end is. lean: how far the end hangs over, sideways and ahead"""
    import random
    rnd = random.Random(seed)
    K = len(prof)
    vs, fs = [], []
    L = [rnd.uniform(.5, 1) for _ in range(n)]
    for k, (r, y) in enumerate(prof):
        t = k / (K - 1)
        for i in range(n):
            a = 2 * PI * (i + .35 * t) / n
            q = r * (1 + (deep if i % 2 else -deep) * min(1, t * 2.5))
            dy = -hem * L[i] * (1 if i % 2 else -.4) * max(0, t * 2 - 1)
            vs.append((q * cos(a) + lean[0] * t * t, y + dy, q * sin(a) + lean[1] * t * t))
    for k in range(K - 1):
        for i in range(n):
            j = (i + 1) % n
            fs.append((k * n + i, k * n + j, k * n + n + j, k * n + n + i))
    vs.append((lean[0], prof[-1][1] + (abs(prof[0][1] - prof[-1][1]) * .35 if hem else 0), lean[1]))
    fs += [((K - 1) * n + i, (K - 1) * n + (i + 1) % n, K * n) for i in range(n)]
    vs.append((0, prof[0][1], 0))
    fs += [(i, (i + 1) % n, K * n + 1) for i in range(n)]
    with aim(m, c, Vector(c) + Vector(d)):
        solid(m, vs, fs, mat, soft=75)


def mop(m, c, R, up, fall, lean=(0, 0), seed=1):
    """A bell-lyre's horsehair: a scarlet crest over a long white fall, out of a gilt cup"""
    c = Vector(c)
    fluted(m, c, Y, [(R * .2, up), (R * .62, up * .92), (R * .95, up * .45), (R * 1.08, -fall * .2), (R * 1.0, -fall * .65), (R * .82, -fall)], 18, PLW, hem=fall * .3, lean=lean, seed=seed)
    fluted(m, c, Y, [(R * .12, up * 1.32), (R * .5, up * 1.24), (R * .86, up * .86), (R * 1.02, up * .3), (R * 1.0, -fall * .02)], 14, PLR, deep=.13, hem=fall * .3, lean=(lean[0] * .3, lean[1] * .3), seed=seed + 5)
    m.lathe(c.x, c.y + up * 1.26, c.z, [(R * .2, 0), (R * .22, .006), (R * .1, .012), (R * .13, .018), (R * .1, .025), (0, .027)], BRAID, n=10)


RL = [(.02, .015, .1), (.085, .02, .135), (.142, .03, .22), (.128, .04, .33), (.09, .046, .42), (.095, .056, .5), (.14, .075, .55), (.175, .11, .54), (.18, .15, .51)]
HATY, HATZ = .05, .055


@fused("gramophone+repeater", muzzle=[0, .02, .74], sight=[-.068, .12, .0], butt=[0, -.045, -.36], L=dict(p=[0, -.032, .19]), mag=[.04, .15, .07], off=[.14, .05, .0], act=[.03, .0, .03],
       junk=[[.05, .0, .1], [-.05, .0, .1], [0, .035, -.18]],
       flash=dict(kind="ring", col="#fff0c0", size=.45), fx=[dict(kind="spark", at=[0, .08, .34], when="fire", col="#e8f4ff", n=5)])
def marching_band(g):
    """The stock wears a parade jacket, the breech a shako. The front is a bell lyre with nine silver bars, the barrel a fanfare trumpet that runs through under them."""
    b = g.body
    def stock(t):
        t.prism(line([(-.352, .02), (-.36, -.05), (-.352, -.125), (-.32, -.135), (-.22, -.09), (-.12, -.045), (-.04, -.028), (.04, -.026), (.135, -.02), (.14, .03), (.12, .052), (.0, .05), (-.05, .032), (-.12, .025), (-.25, .024)], 4), .05, UNIF, axis="x", bev=.012, seg=2)
    cast(b, UNIF, stock, voxel=.0045, tris=1000)
    # frogs: five gold cords across each side, a button in the middle and a loop at each end
    def frogs(sx):
        for i in range(5):
            z = -.31 + i * .043
            yb, yt = -.128 + (i ** .8) * .0215, .012
            ym = (yb + yt) / 2
            h = (yt - yb) * .4
            X0 = .0262
            for q in (-1, 1):
                b.rod((sx * X0, ym - h * .78, z + q * .0045), (sx * X0, ym + h * .78, z + q * .0045), .003, BRAID, 3)
                ring(b, (sx * X0, ym + q * h * .92, z), X, .0068, .0028, BRAID, n=8, k=3)
            b.lathe(sx * (X0 + .001), ym, z, [(.0085, 0), (.0068, .005), (0, .0068)] if sx > 0 else [(0, -.0068), (.0068, -.005), (.0085, 0)], SILV, n=8, axis="x")
    mirror(frogs)
    # a scarlet collar round the neck of it, and the cuff in front
    for z0, z1, w, y0, y1 in ((-.105, -.085, .0535, -.044, .032),):
        b.prism([(z0, y0 + .004), (z1, y0 + .01), (z1, y1), (z0, y1 - .002)], w, PLR, axis="x", bev=.004)
    # the butt is an epaulette: a gilt plate with a fringe that hangs from it
    b.prism(line([(-.348, .03), (-.372, .026), (-.378, -.05), (-.37, -.128), (-.346, -.142), (-.352, -.05)], 3), .058, BRAID, axis="x", bev=.004)
    k = g.part("fringe", (0, -.138, -.345), dict(kind="lag", axis="x", angle=.35))
    for i in range(7):
        x = (i - 3) * .0082
        for z in (-.01, .01):
            k.lathe(x, 0, z, [(0, -.045), (.0048, -.043), (.0048, -.006), (.003, .002)], BRAID, n=5)
    # receiver: silver collar, trigger, barrel, trumpet
    b.lathe(0, .02, .125, [(.032, 0), (.036, .004), (.036, .014), (.03, .02), (.022, .03), (.0165, .034)], SILV, n=20, axis="z")
    b.cyl(0, .02, .15, .0135, .42, SILV, n=14, axis="z")
    trigger(b, .046, -.022, BRAID, BRAID, z1=.1, low=-.08)
    b.lathe(0, .02, .555, [(.0135, 0), (.0165, .004), (.017, .05), (.023, .09), (.035, .128), (.053, .16), (.074, .178)], BRAID, n=26, axis="z")
    b.lathe(0, .02, .555, [(.074, .178), (.0765, .181), (.075, .185), (.072, .184)], SILV, n=26, axis="z")
    b.lathe(0, .02, .555, [(.072, .184), (.051, .165), (.031, .13), (.018, .09), (.012, .04), (0, .04)], PLR, n=26, axis="z")
    for z in (.545, .575):
        b.lathe(0, .02, z, [(.0165, 0), (.0205, .003), (.0205, .007), (.0165, .01)], SILV, n=16, axis="z")
    # left hand: white pipeclayed cord round the forearm
    b.lathe(0, 0, .13, [(.013, .0), (.021, .006), (.0225, .03), (.0215, .09), (.0165, .106)], LACQ, n=14, axis="z")
    # lyre
    for s in (-1, 1):
        P = curve([(s * x, y, z) for x, y, z in RL], 3)
        sweep(b, P, oval(1, 1, 8), LACQ, scale=keys((0, .017), (.25, .0145), (.7, .0125), (1, .011)))
        c = Vector((s * .18, .15, .51))
        b.lathe(c.x, c.y - .012, c.z, [(.011, -.012), (.017, -.008), (.017, -.002), (.011, .002)], BRAID, n=12)
        ring(b, P[4], Vector(P[5]) - Vector(P[4]), .0175, .004, BRAID, n=11, k=4)
        w = g.part("plume%d" % (s > 0), tuple(c), dict(kind="lag", axis="x", angle=.3))
        mop(w, (0, 0, 0), .052, .062, .085, lean=(s * .016, -.012), seed=4 + s)
        b.rod(P[-1], (c.x, c.y + .07, c.z), .006, BRAID, 6)
    strap(b, curve([(-.092, .046, .43), (0, .034, .437), (.092, .046, .43)], 4), .016, .01, LACQ, side=Z, k=8)
    # bars
    for s in (-1, 1):
        b.tube([(s * .1, .05, .172), (s * .074, .056, .418)], .004, UNIFD, n=5)
    rows = [g.part("bars%d" % k, (0, .058, .3), dict(kind="slide", by=[0, -.009, 0], back=(.1, .2, .15)[k])) for k in range(3)]
    for i in range(9):
        z = .182 + i * .029
        x = .124 - i * .0062
        m = rows[i % 3]
        m.box(0, -.001, z - .3, 2 * x, .008, .0215, SILV, bev=.002)
        for s in (-1, 1):
            m.lathe(s * (x - .022), .007, z - .3, [(.0052, 0), (.004, .003), (0, .004)], PLR if i % 7 == 0 else BRAID, n=6)
    # shako
    h = g.part("shako", (0, HATY + .004, HATZ - .045), dict(kind="swing", axis="x", angle=.16, time=.3, also=dict(kind="open", axis="x", angle=-.7, when="reload")))
    o = (0, -.004, .045)
    H = [(.05, .0), (.0505, .012), (.0505, .05), (.055, .1), (.0615, .132)]
    h.lathe(*o, H, UNIFD, n=26)
    h.lathe(*o, [(.0505, .0), (.0525, .002), (.0525, .013), (.0508, .015)], PATENT, n=26)
    h.lathe(*o, [(.0605, .124), (.0635, .127), (.0645, .137), (.062, .141)], BRAID, n=26)
    h.lathe(*o, [(.062, .141), (.052, .138), (0, .136)], PATENT, n=26)
    # its peak, in patent leather
    vs, fs = [], []
    N = 12
    for i in range(N + 1):
        a = -1.05 + 2.1 * i / N
        q = max(0, cos(a * 1.47)) ** .7
        for r, y in ((.05, .008), (.05 + .036 * q, -.006 + .004 * (1 - q)), (.05 + .036 * q, -.010 + .004 * (1 - q)), (.05, .003)):
            vs.append((r * sin(a), o[1] + y, o[2] + r * cos(a)))
    for i in range(N):
        for j in range(4):
            fs.append((i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j))
    fs += [(0, 1, 2, 3), tuple(range(N * 4, N * 4 + 4))]
    solid(h, vs, fs, PATENT, 60)
    # gilt sunburst plate with a clef's silver disk
    with h.at(0, o[1] + .068, o[2] + .0535, rx=PI / 2 - .11):
        h.prism(star(.034, .72, 11), .004, BRAID, axis="y", bev=0)
        h.lathe(0, .003, 0, [(.0165, 0), (.0165, .003), (.013, .005), (0, .0055)], SILV, n=16)
        h.prism([(-.0075, -.003), (-.003, -.0065), (.002, -.005), (.003, .001), (.003, .009), (.001, .009), (.0, -.0), (-.004, .001), (-.0075, .0)], .002, UNIFD, y=.008, axis="y", bev=0)
    # chin cord looped in front, a tassel on the left
    for q, dy in ((1, .0), (.86, .011)):
        h.tube([(sin(a) * .0615, o[1] + .108 + dy - .034 * q * cos(a * .98) ** 2, o[2] + cos(a) * .0625) for a in [(-1.5 + 3 * i / 12) for i in range(13)]], .003, LACQ, n=3)
    # its plume stands straight up
    h.lathe(0, o[1] + .128, o[2] + .062, [(.006, -.012), (.013, .0), (.0135, .014), (.011, .018)], BRAID, n=12)
    fluted(h, (0, o[1] + .144, o[2] + .062), (0, 1, -.05), [(.008, 0), (.0185, .018), (.023, .05), (.0195, .085), (.009, .112), (.002, .12)], 12, PLW, deep=.14)
    fluted(h, (0, o[1] + .141, o[2] + .062), (0, 1, -.05), [(.009, 0), (.0205, .012), (.0225, .026), (.015, .036)], 12, PLR, deep=.12)
    # braided cord and tassels under the receiver
    t = g.part("tassel", (-.03, .012, .118), dict(kind="lag", axis="x", angle=.6))
    t.tube(curve([(0, 0, 0), (-.006, -.03, .012), (-.003, -.075, .004)], 4), .0036, BRAID, n=5)
    t.ball(-.003, -.08, .004, .0085, BRAID, sub=1)
    t.lathe(-.003, 0, .004, [(.011, -.125), (.0095, -.1), (.007, -.084)], BRAID, n=10)


# ================================================================ Piano Wire: a concert grand with its lid up, strung a turn tighter with every note
EBON = M("2a2940", .13, .12, edge="8f96b4", vary=.02)
EBOND = M("16171d", .3, .05, edge="5a5f74")
IRON_G = M("dba53c", .36, .5, edge="ffedae")
LEAF_G = M("f0bd55", .4, .3, glow=.16, ao=.4, edge="fff0ba")
SPRUCE = M("e2b878", .55, 0, vary=.12, scale=10, streak=.3, edge="ffe0ac")
LIDIN = M("c8384a", .3, .0, glow=.12, ao=.5, edge="d8707c", vary=.06)
STRC = M("cd7443", .34, .55, edge="ffb892")
STRS = M("dfe5ea", .28, .5, edge="ffffff")
FELTR = M("c92e3a", .9, 0, vary=.06, edge="f08088")


def inset(P, d):
    """An outline drawn d further in. It runs the way that keeps its inside on the left"""
    n, o = len(P), []
    A = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))
    s = 1 if A > 0 else -1
    for i in range(n):
        a, p, c = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % n])
        u, v = (p - a).normalized(), (c - p).normalized()
        k = Vector((-u.y - v.y, u.x + v.x)).normalized()
        o.append(tuple(p + k * s * d / max(.45, k.dot(Vector((-u.y, u.x))))))
    return o


def rim(m, P, y0, y1, t, mat, lip=.002):
    """A bent wall of thickness t that follows an outline in plan"""
    n = len(P)
    rows = [(P, y0), (P, y1 - lip), (inset(P, lip), y1), (inset(P, t - lip), y1), (inset(P, t), y1 - lip), (inset(P, t), y0)]
    vs = [(x, y, z) for q, y in rows for x, z in q]
    solid(m, vs, [(r * n + i, r * n + (i + 1) % n, (r + 1) % 6 * n + (i + 1) % n, (r + 1) % 6 * n + i) for r in range(6) for i in range(n)], mat, 42)


# the outline of the case from above: straight along the left, round the tail, and the long bend back along the right
OX = -.035
BEND = curve([(.13, .22, 0), (.128, .3, 0), (.112, .365, 0), (.065, .4, 0), (.01, .392, 0), (-.028, .35, 0), (-.048, .29, 0), (-.072, .22, 0), (-.108, .15, 0), (-.128, .08, 0), (-.13, .0, 0), (-.13, -.055, 0)], 2)
CASE = [(.13 + OX, -.055)] + [(x + OX, z) for x, z, _ in BEND]
YR = .108


def right_wall(z, d=0.):
    """Where the bent side stands at z, d further in"""
    P = CASE[2:]
    for (x0, z0), (x1, z1) in zip(P[6:], P[7:]):
        if z1 <= z <= z0:
            return x0 + (x1 - x0) * (z0 - z) / max(1e-6, z0 - z1) + d
    return P[-1][0] + d


def tuningpin(m, s=1.):
    """A tuning pin: square head, threaded steel, and the eye of copper wire that catches"""
    with m.at(s=s):
        m.lathe(0, 0, 0, [(0, .02), (.006, .03), (.009, .05), (.009, .12), (.0075, .125), (.0075, .16)], STRS, n=10)
        for i in range(5):
            m.lathe(0, .056 + i * .012, 0, [(.0085, -.002), (.0115, .001), (.0085, .004)], STRC, n=10)
        m.box(0, .16, 0, .013, .03, .013, STRS, bev=.002)


@fused("gramophone+wiregun", muzzle=[.0, .081, .53], L=dict(p=[0, -.082, .185], n=[-.98, .06, -.1], d=[-.12, .05, 1]), mag=[.135, .066, .12], off=[.24, .02, .06], act=[.155, .066, .12], turn=.034, item=["spool", .14],
       junk=[[-.172, .06, .02], [.1, .06, .26], [.03, .012, .3]], line="#ffc27a",
       flash=dict(kind="spit", col="#ffd9a0", size=.35), fx=[dict(kind="glow", at=[0, .11, .12], when="fire", col="#ffd28a", n=4), dict(kind="spark", at=[.0, .085, .47], when="fire", col="#ffe0b0", n=5)])
def piano_wire(g):
    """A concert grand held by two of its legs. Every string runs over the bridge and out through a gilt spout in the tail, with a tuning pin on the end."""
    b = g.body
    rim(b, CASE, .024, YR, .011, EBON)
    b.prism([(x, z) for x, z in inset(CASE, .002)], .009, EBOND, y=.022, axis="y", bev=.002)
    # a thread of gilt let into the side
    G = inset(CASE, -.0002)
    for y in (.036, .098):
        b.tube([(x, y, z) for x, z in G], .0016, IRON_G, n=3, closed=True)
    # keybed and cheeks
    x0, x1 = -.13 + OX, .13 + OX
    b.box(OX, .022, -.094, .26, .034, .082, EBON, bev=.003)
    for x in (x0 + .009, x1 - .009):
        b.prism(line([(-.137, .03), (-.05, .03), (-.05, YR), (-.066, YR - .004), (-.082, .082), (-.115, .076), (-.137, .07)], 2), .018, EBON, x=x, axis="x", bev=.002)
    b.box(OX, .07, -.056, .226, .036, .01, EBON, bev=.002)
    b.box(OX, .066, -.0612, .224, .0035, .003, FELTR, bev=0)
    # keys in three choirs that go down by turns
    ks = [g.part("keys%d" % k, (0, 0, -.06), dict(kind="slide", by=[0, -.006, 0], back=(.1, .18, .13)[k])) for k in range(3)]
    n = 14
    for i in range(n):
        x = OX + (i - (n - 1) / 2) * .0158
        ks[(i * 2) % 3].box(x, .055, -.036, .0149, .0125, .072, IVK, bev=.0012)
        if i % 7 not in (2, 6) and i < n - 1:
            ks[(i * 2 + 1) % 3].box(x + .0079, .066, -.024, .0088, .0085, .046, EBON, bev=0, taper=(.8, .94))
    # soundboard, and the iron frame over it
    IN = inset(CASE, .0105)
    b.prism(IN, .004, SPRUCE, y=.05, axis="y", bev=0)
    A = [q for q in inset(CASE, .0105) if q[1] > .055]
    A = [(IN[0][0], .055)] + A + [(IN[-1][0], .055)]
    B = [(x, max(.075, z)) for x, z in inset(A, .021)]
    k = len(A)
    vs = [(x, .066, z) for x, z in A] + [(x, .066, z) for x, z in B] + [(x, .056, z) for x, z in B]
    fs = [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)] + [(k + i, k + i + 1, 2 * k + i + 1, 2 * k + i) for i in range(k - 1)]
    b.faces(vs, fs, IRON_G, soft=30)
    b.faces(vs, [f[::-1] for f in fs[:k - 1]], IRON_G, soft=30)
    b.box(OX, .05, .012, .239, .018, .092, IRON_G, bev=.003)
    for i in range(2, k - 3, 2):  # round holes in the iron
        x, z = (Vector(A[i]) + Vector(A[i + 1]) + Vector(B[i]) + Vector(B[i + 1])) / 4
        b.lathe(x, .0655, z, [(.0066, 0), (.005, .0026), (0, .0005)], IRON_G if i % 4 else FELTR, n=8)
    for xa, xb, z in ((.05, .055, .37), (-.03, .015, .385), (-.095, right_wall(.2, .025), .2)):
        strap(b, [(xa, .07, .05), ((xa + xb) / 2, .0745, (z + .05) / 2), (xb, .07, z)], .008, .011, IRON_G, side=X, k=6)
    # tuning pins in two ranks and the strings from them: copper on the left, steel on the right
    N = Vector((.0, .081, .366))
    for i in range(20):
        x = .078 - i * .0112
        z = .004 + .02 * (i % 2)
        b.cyl(x, .067, z, .0034, .019, STRS, n=5)
        m = STRC if i < 8 else STRS
        e = Vector((.045 - i * .0042, .0805, .335 - .002 * i)) if i < 11 else Vector((right_wall(.33 - (i - 10) * .031, .02), .0735, .33 - (i - 10) * .031))
        b.rod((x, .0805, z), e, .0025 if i < 8 else .0015, m, 3)
        if i < 11:
            b.rod(e, N + Vector(((5 - i) * .0012, 0, 0)), .0014, m, 3)
    # the bridge the strings lean on
    strap(b, curve([(.062, .072, .29), (.02, .072, .31), (-.03, .072, .265), (-.07, .072, .2), (-.12, .072, .12)], 3), .007, .014, EBON, side=X, k=6)
    # dampers: a row of black heads in red felt, that lift when it plays
    for k in range(2):
        d = g.part("dampers%d" % k, (0, .083, .07), dict(kind="slide", by=[0, .013, 0], back=(.16, .24)[k]))
        for i in range(k, 20, 2):
            x = .078 - i * .0112 - (.0016 * (i - 6) if i < 8 else 0) * .4
            d.box(x, 0, 0, .0072, .0045, .02, FELTR, bev=0)
            d.box(x, .0045, 0, .0074, .0085, .017, EBON, bev=0, taper=(.8, .7))
    # lid
    l = g.part("lid", (x1, YR + .002, 0), dict(kind="swing", axis="z", angle=-.05, time=.35))
    TH = .7
    with l.at(rz=-TH):
        Q = [(x - x1, z) for x, z in inset(CASE, -.004)]
        l.prism(Q, .008, EBON, axis="y", bev=.0015)
        # its inside: red lacquer, a line of gilt, and a rising note
        l.prism(inset(Q, .012), .001, LIDIN, y=-.0008, axis="y", bev=0)
        l.tube([(x, -.0008, z) for x, z in inset(Q, .017)], .0017, IRON_G, n=3, closed=True)
        l.tube([(x, .0082, z) for x, z in inset(Q, .016)], .0017, IRON_G, n=3, closed=True)
        for y0 in (-.0022, .0072):  # a lyre in gold leaf on both faces
            cx, cz = -.12, .115
            for q in (-1, 1):
                l.tube(curve([(cx - .034, y0 + .001, cz), (cx - .03, y0 + .001, cz + q * .03), (cx, y0 + .001, cz + q * .036), (cx + .026, y0 + .001, cz + q * .021), (cx + .05, y0 + .001, cz + q * .032), (cx + .046, y0 + .001, cz + q * .046)], 2), .0036, LEAF_G if y0 < 0 else IRON_G, n=3, r2=.0016)
                l.rod((cx - .03, y0 + .001, cz + q * .007), (cx + .036, y0 + .001, cz + q * .007), .0011, IRON_G, 3)
            l.rod((cx + .036, y0 + .001, cz - .028), (cx + .036, y0 + .001, cz + .028), .0024, IRON_G, 4)
        for z in (.0, .13, .26):
            l.cyl(.002, -.0015, z - .012, .0045, .024, IRON_G, n=8, axis="z")
    # the stick that holds it up
    px, pz = right_wall(.035, .006), .035
    dx = x1 - px
    e = Vector((x1 - dx * .93 * cos(TH), YR + dx * .93 * sin(TH) - .001, pz + .02))
    b.rod((px, YR - .004, pz), e, .0042, IRON_G, 8, r2=.0035)
    b.ball(px, YR, pz, .0075, IRON_G, sub=1)
    # music desk with tonight's sheet
    with b.at(OX, YR - .002, -.03, rx=-.32):
        for q in (-1, 1):
            b.tube(curve([(q * .012, .0, 0), (q * .05, .008, 0), (q * .078, .03, 0), (q * .07, .056, 0), (q * .05, .054, 0), (q * .053, .04, 0)], 2), .0036, IRON_G, n=4, r2=.002)
        b.box(0, -.001, -.006, .17, .005, .015, IRON_G, bev=.0015)
        for q in (-1, 1):
            with b.at(q * .029, .004, -.003, ry=q * .12):
                b.box(0, 0, 0, .056, .074, .0012, PAPER, bev=0)
                for j in range(4):
                    b.box(0, .011 + j * .015, -.0009, .044, .0009, .0004, TYPED, bev=0)
                    for i in range(3):
                        b.box(-.015 + i * .014 + (j % 2) * .004, .0115 + j * .015 + (i * 2 + j) % 3 * .0014, -.0012, .0042, .0032, .0006, TYPED, bev=0)
    # the spout in the tail
    b.lathe(0, .081, .36, [(.012, 0), (.0155, .004), (.0155, .026), (.024, .03), (.027, .036), (.024, .042), (.0145, .046), (.012, .056), (.0145, .08), (.022, .098), (.034, .11), (.036, .1125), (.034, .114)], IRON_G, n=16, axis="z")
    b.lathe(0, .081, .36, [(.034, .114), (.02, .1), (.011, .08), (0, .07)], LIDIN, n=18, axis="z")
    p = g.part("pin", (0, .081, .435), dict(kind="slide", by=[0, 0, -.05], back=.3))
    with p.at(rx=PI / 2):
        tuningpin(p, .72)
    # the string wound ready on its reel at the left side
    with b.at(x1 - .002, .066, .12, rz=-PI / 2):
        b.lathe(0, 0, 0, [(.02, 0), (.02, .006), (.012, .008), (.012, .012)], IRON_G, n=16)
    r = g.part("reel", (x1 + .012, .066, .12), dict(kind="spin", axis="x", idle=0, fire=1.4))
    with r.at(rz=-PI / 2):
        for y in (0, .024):
            r.lathe(0, y, 0, [(.012, 0), (.042, .0), (.042, .004), (.012, .004)], EBON, n=20)
        r.lathe(0, 0, 0, [(.033, .004), (.035, .007), (.0335, .0095), (.036, .0125), (.0335, .0155), (.035, .018), (.033, .024)], STRC, n=20)
        r.lathe(0, .028, 0, [(.014, 0), (.014, .003), (.009, .007), (0, .008)], IRON_G, n=14)
        r.lathe(0, .028, .032, [(.004, 0), (.004, .006), (.0075, .009), (.0085, .018), (.006, .026), (0, .027)], IVK, n=10)
    b.tube(curve([(x1 + .026, .1, .125), (x1 + .02, .114, .15), (x1 - .006, .1115, .19), (.05, .098, .23), (.02, .083, .33)], 3), .0022, STRC, n=4)
    # right hand: a fluted leg with a gilt collar, a brass caster below
    def leg(t):
        strap(t, curve([(0, .026, .002), (0, -.03, -.003), (0, -.08, -.013), (0, -.122, -.024)]), keys((0, .046), (.35, .035), (1, .031)), keys((0, .062), (.35, .048), (1, .04)), EBON, k=12)
        for s in (-1, 1):
            t.box(s * .012, .008, .006, .05, .016, .09, EBON, bev=.004)
    cast(b, EBON, leg, voxel=.0042, tris=620)
    for s in (-1, 1):
        for j in range(3):
            z = -.004 + (j - 1) * .0115
            b.tube([(s * (.0182 - .0006 * k), -.034 - .02 * k, z - .0055 * k + .001) for k in range(5)], .0021, IRON_G, n=4)
    strap(b, [(0, -.118, -.0225), (0, -.129, -.026)], .036, .045, IRON_G, k=12)
    b.box(0, -.142, -.028, .012, .014, .016, IRON_G, bev=.002)
    b.cyl(-.0045, -.15, -.034, .013, .009, IRON_G, n=14, axis="x", bev=.0015)
    trigger(b, .046, .014, IRON_G, IRON_G, z1=.105, low=-.048)
    # left hand: a turned leg
    b.lathe(0, 0, .185, [(.0085, -.166), (.013, -.163), (.013, -.156), (.0095, -.151), (.0135, -.14), (.017, -.115), (.02, -.08), (.0195, -.055), (.014, -.04), (.014, -.033), (.024, -.026), (.026, -.018), (.022, -.01), (.022, .024)], EBON, n=14)
    for y, r in ((-.0365, .0155), (-.1525, .011)):
        b.lathe(0, y, .185, [(r, -.004), (r + .0035, 0), (r, .004)], IRON_G, n=14)
    b.cyl(-.0045, -.178, .179, .013, .009, IRON_G, n=14, axis="x", bev=.0015)
    b.box(0, -.172, .183, .013, .012, .014, IRON_G, bev=.002)
    # what stands in the street: the pin, and the eye of its wire
    x = g.loose("x_peg")
    x.lathe(0, 0, 0, [(.05, .02), (.055, .03), (.03, .05), (.024, .07), (.034, .1), (.038, .15), (.026, .25), (.022, .3), (.034, .31), (.034, .33), (.02, .34), (.02, .5)], EBON, n=12)
    for y, r in ((.32, .036), (.075, .03)):
        x.lathe(0, y, 0, [(r, -.014), (r + .012, 0), (r, .014)], IRON_G, n=12)
    for i in range(5):
        x.lathe(0, .37 + i * .024, 0, [(.021, -.011), (.037, 0), (.021, .011)], STRC, n=10)
    x.box(0, .49, 0, .046, .08, .046, STRS, bev=.008)
    x.tube([(.036, .43, 0), (.07, .45, .02), (.085, .49, .05), (.06, .52, .07), (.03, .5, .06), (.035, .46, .035)], .01, STRC, n=4)
    for i in range(3):
        a = i * 2.094
        x.tube(curve([(.02 * cos(a), .06, .02 * sin(a)), (.09 * cos(a), .06, .09 * sin(a)), (.14 * cos(a), .015, .14 * sin(a)), (.165 * cos(a), .03, .165 * sin(a))], 2), .015, IRON_G, n=5)


# ================================================================ Dawn Chorus: a music box with a tree on it, the sun coming up behind, and it starts with one bird
MOSS = M("5f7f35", .38, .1, vary=.12, scale=24, edge="b8d27c")
TURF = M("86a544", .9, 0, vary=.25, scale=30, edge="c6dd86")
BARK = M("7a4a34", .5, .2, vary=.15, scale=20, edge="c98f68")
LEAFM = M("4f9a4a", .5, .1, vary=.15, scale=20, edge="b4e08c")
GOLD = M("eebb4e", .32, .5, edge="fff2c0")
SUN0 = Mat("ffd75e", .5, glow=.6, wear=0, dirt=0, vary=.03)
SUN1 = Mat("ffb04a", .5, glow=.42, wear=0, dirt=0, vary=.04)
SUN2 = Mat("fb8648", .5, glow=.3, wear=0, dirt=0, vary=.04)
SUN3 = Mat("ea5c50", .5, glow=.2, wear=0, dirt=0, vary=.04)
CORAL, LEMON, SKYB = M("f2664e", .3, .1, edge="ffc4b0"), M("f7cf3c", .3, .1, edge="fff4b0"), M("3f9fd8", .3, .1, edge="bfe6ff")
BWHITE, BEAK, EYE = M("fdf6e6", .4, 0, edge="ffffff"), M("f08a24", .4, .05, edge="ffcf90"), M("1b1c22", .15, 0, wear=0)


def songbird(m, A, B, C, s=1., sing=.0, wings=True, n=10, key=True):
    """A plump tin songbird that looks ahead. A its coat, B its breast, C its wing. sing: how wide the beak is open"""
    with m.at(s=s):
        # breast and coat, pressed from two sheets with a seam between
        P = [(.006, -.044), (.017, -.034), (.0265, -.016), (.0295, .002), (.027, .018), (.021, .028)]
        m.lathe(0, 0, 0, P + [(0, .034)], A, n=n, axis="z", soft=70)
        m.ball(0, -.0065, .006, .0262, B, sub=2, s=(.96, .96, 1.16))
        m.ball(0, .021, .026, .0205, A, sub=2)
        m.ball(0, .015, .0325, .0165, B, sub=1, s=(.92, .72, .95))
        for k in (-1, 1):
            m.ball(k * .0142, .0255, .0372, .0052, BWHITE, sub=1)
            m.ball(k * .0168, .026, .0386, .0034, EYE, sub=1)
        # beak, in two halves
        for q in (1, -1):
            with m.at(0, .0195 + q * .0012, .043, rx=-q * sing + (.12 if q > 0 else -.12)):
                m.rod((0, 0, 0), (0, 0, .019 if q > 0 else .016), .0058, BEAK, 5, r2=.0006)
        # tail: three feathers
        for k in (-1, 0, 1):
            strap(m, [(k * .004, .006, -.034), (k * .01, .012, -.058), (k * .015, .017, -.08)], keys((0, .007), (.7, .0125), (1, .008)), .0035, C if k else A, side=X, k=4, sq=1)
        if wings:
            for k in (-1, 1):
                strap(m, curve([(k * .0225, .012, .014), (k * .031, .006, -.006), (k * .0265, .006, -.03), (k * .016, .01, -.052)], 2 if n > 10 else 1), keys((0, .014), (.35, .024), (.75, .013), (1, .002)), .007, C, side=Vector((k * .35, 1, 0)), k=6 if n > 10 else 4, sq=1)
        # a crest of two small feathers
        for k in (0, 1):
            m.rod((0, .037, .03 - k * .008), (0, .05 - k * .004, .016 - k * .01), .0042, C, 4, r2=.0008)
        if key:
            m.cyl(0, .024, -.012, .0028, .018, GOLD, n=6)
            for k in (-1, 1):
                m.torus(0, .046, -.012 + k * .0078, .0074, .0025, GOLD, n=8, k=3, axis="x")


CX, CZ = .1, .02
BIRDS = [((.1, .062, .255), .0, 1.25, CORAL, LEMON, SKYB, .32), ((-.035, .09, .16), -.45, 1., SKYB, BWHITE, CORAL, .0), ((.235, .09, .16), .45, 1., LEMON, BWHITE, SKYB, .28),
         ((.018, .19, .095), -.25, .95, LEMON, CORAL, MOSS, .28), ((.182, .19, .095), .25, .95, CORAL, BWHITE, LEMON, .0), ((.1, .262, .045), .0, 1.0, SKYB, LEMON, CORAL, .32)]


def leaf(m, p, d, L, mat, up=Y):
    """A small leaf folded along its middle"""
    p, d = Vector(p), Vector(d).normalized()
    s = d.cross(Vector(up)).normalized()
    u = s.cross(d)
    v = [p, p + d * L * .45 + s * L * .27 + u * L * .1, p + d * L, p + d * L * .45 - s * L * .27 + u * L * .1, p + d * L * .5 - u * L * .02]
    f = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
    m.faces(v, f, mat, soft=20)
    m.faces(v, [q[::-1] for q in f], mat, soft=20)


@fused("flock+gramophone", muzzle=[.1, .1, .33], L=dict(p=[.15, -.14, .05]), mag=[.2, -.07, .11], off=[.28, -.08, .12], junk=[[.2, -.1, -.04], [.02, -.1, .11], [.1, -.05, -.1]],
       flash=dict(kind="ring", col="#ffd68a", size=.6), fx=[dict(kind="glow", at=[.1, .12, .0], when="always", col="#ffb060", n=4), dict(kind="glow", at=[.1, .14, .05], when="fire", col="#ffd890", n=7)])
def dawn_chorus(g):
    """A round music box with a green hill for a lid. The sun behind the hill is its horn, a gilded record of a dish. Six tin birds sit in the tree and take it up one after the other."""
    b = g.body
    # the box
    b.lathe(CX, -.132, CZ, [(0, .002), (.1, .002), (.104, .005), (.104, .02), (.109, .026), (.109, .072), (.104, .078), (.113, .086), (.114, .094), (.109, .098)], MOSS, n=26)
    for y, r in ((.0235, .1075), (.0755, .1075), (.0965, .1125)):
        b.lathe(CX, -.132 + y, CZ, [(r - .003, -.0035), (r + .0025, 0), (r - .003, .0035)], GOLD, n=26)
    # the hill
    b.lathe(CX, -.132, CZ, [(.1095, .097), (.107, .102), (.094, .111), (.07, .12), (.035, .128), (0, .131)], TURF, n=24, soft=70)
    import random
    rnd = random.Random(5)
    for i in range(12):
        a, r = i * 2.4, .1 * math.sqrt((i + 2) / 14)
        y = -.132 + .131 - .034 * (r / .11) ** 2.2
        p = Vector((CX + r * cos(a), y - .003, CZ + r * sin(a)))
        for k in range(2):
            leaf(b, p, (rnd.uniform(-.6, .6), 1.1, rnd.uniform(-.6, .6)), .02, LEAFM if (i + k) % 2 else TURF, up=X)
    for a, r in ((.5, .085), (1.35, .09), (2.5, .084)):  # three daisies in front
        p = Vector((CX + r * cos(a), -.012, CZ + r * sin(a)))
        b.rod(p, p + Vector((0, .012, .004)), .0014, LEAFM, 3)
        with b.at(p.x, p.y + .012, p.z + .004, rx=.5):
            b.lathe(0, 0, 0, [(.0085, 0), (.007, .002), (.003, .0015)], BWHITE, n=8)
            b.lathe(0, .0012, 0, [(.0034, 0), (0, .0025)], LEMON, n=6)
    # feet like acorns
    for a in (.785, 2.356, 3.927, 5.498):
        x, z = CX + .085 * cos(a), CZ + .085 * sin(a)
        b.lathe(x, -.151, z, [(0, 0), (.007, .004), (.0105, .012), (.0125, .02), (.008, .023)], GOLD, n=8)
    # the pinned cylinder in its window on the front, and the steel comb that reads it
    b.box(CX, -.107, CZ + .098, .13, .054, .034, GOLD, bev=.004)
    c = g.part("cylinder", (CX, -.08, CZ + .113), dict(kind="spin", axis="x", idle=.08, fire=.7, also=dict(kind="drop", by=[.12, -.02, .06])))
    c.cyl(-.055, 0, 0, .021, .11, CYMB, n=18, axis="x", bev=.0015)
    for s in (-1, 1):
        c.lathe(s * .0555, 0, 0, [(.0235, -.002), (.0235, .002), (.008, .0035), (0, .0035)] if s > 0 else [(0, -.0035), (.008, -.0035), (.0235, -.002), (.0235, .002)], MOSS, n=16, axis="x")
    for i in range(28):
        a = i * 2.4
        x = -.049 + .098 * i / 27
        d = Vector((0, cos(a), sin(a)))
        c.rod(Vector((x, 0, 0)) + d * .02, Vector((x, 0, 0)) + d * .0248, .0019, STRS, 3)
    b.box(CX, -.0535, CZ + .104, .104, .003, .012, STRS, bev=.0006)
    for i in range(12):
        b.box(CX - .0495 + i * .009, -.0545, CZ + .1185, .0066, .0022, .02, STRS, bev=0, rx=.28)
    for s in (-1, 1):
        b.prism(line([(CZ + .1, -.108), (CZ + .118, -.107), (CZ + .127, -.08), (CZ + .118, -.056), (CZ + .1, -.053)], 1), .006, GOLD, x=CX + s * .0635, axis="x", bev=.0015)
    # the sun
    with b.at(CX, .034, -.045, rx=-.3):
        N = 30
        for q, mt in (([(.078, -.013), (.04, -.018), (0, -.02)], SUN0), ([(.106, -.0075), (.078, -.013)], SUN1), ([(.133, .001), (.106, -.0075)], SUN2), ([(.16, .016), (.133, .001)], SUN3)):
            b.lathe(0, 0, 0, q, mt, n=N, axis="z", soft=80)
        b.lathe(0, 0, 0, [(0, -.03), (.08, -.024), (.164, .006), (.169, .017), (.16, .02), (.158, .015)], GOLD, n=N, axis="z")
        # the grooves of the record it is
        for r, z in ((.092, -.0103), (.146, .0082)):
            b.lathe(0, 0, 0, [(r + .0018, z + .0012), (r - .0018, z + .0003)], GOLD, n=N, axis="z")
        # a boss and three stays on its back
        b.lathe(0, 0, 0, [(0, -.046), (.012, -.044), (.018, -.036), (.034, -.028)], GOLD, n=14, axis="z")
    b.tube(curve([(CX, .02, -.09), (CX, -.03, -.108), (CX, -.075, -.09)], 3), .008, GOLD, n=8)
    rays = g.part("rays", (CX, .034, -.045), dict(kind="beat", size=.07))
    with rays.at(rx=-.3):
        for i in range(13):
            a = -.05 + i * (PI + .1) / 12
            big = i % 2 == 0
            d, s = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
            r0, r1, w = .161, .161 + (.1 if big else .06), .017 if big else .013
            z = .012
            v = [d * r0 + s * w + Z * z, d * (r0 + r1) * .5 + s * w * (.72 if big else .55) + Z * z, d * r1 + Z * z, d * (r0 + r1) * .5 - s * w * (.72 if big else .55) + Z * z, d * r0 - s * w + Z * z]
            v += [d * r0 + Z * (z + .007), d * (r0 + r1) * .5 + Z * (z + .006), d * r0 + Z * (z - .006), d * (r0 + r1) * .5 + Z * (z - .005)]
            f = [(0, 1, 6, 5), (1, 2, 6), (2, 3, 6), (3, 4, 5, 6), (0, 1, 8, 7), (1, 2, 8), (2, 3, 8), (3, 4, 7, 8), (0, 5, 4, 7)]
            solid(rays, v, f, GOLD if big else SUN3, 12)
    # the tree: a short stout trunk, a twig for every bird, and leaves in the forks
    T = Vector((CX, -.006, .058))
    loft(b, [(CX, -.02, .05, .026, .024), (CX, .0, .055, .016, .016), (CX, .03, .066, .013, .014), (CX, .055, .07, .009, .01)], BARK, n=10, p=2, step=3)
    for a in (.4, 1.6, 2.7, 4.2, 5.4):
        b.tube([(CX + .01 * cos(a), .006, .056 + .01 * sin(a)), (CX + .026 * cos(a), -.006, .056 + .022 * sin(a)), (CX + .044 * cos(a), -.016, .056 + .036 * sin(a))], .0065, BARK, n=5, r2=.002)
    for k, (p, ry, s, A, B, C, sing) in enumerate(BIRDS):
        p = Vector(p)
        foot = p - Vector((0, .0315 * s, 0))
        o = T + Vector((0, (.03, .02, .02, .05, .05, .055)[k], .01))
        mid = (o + foot) / 2 + (Vector((0, -.018, .02)) if k < 3 else Vector((0, .0, .028)))
        P = [Vector(q) for q in curve([tuple(o - Vector((0, .012, 0))), tuple(mid), tuple(foot - Vector((0, .006, 0))), tuple(foot + Vector((0, .0, .0)))], 2)]
        b.tube(P, .0078 if k else .0095, BARK, n=5, r2=.0042)
        b.lathe(foot.x, foot.y - .004, foot.z, [(.0045, -.003), (.009, .003), (0, .006)], GOLD, n=9)
        for j, t in enumerate((.42, .58, .74, .86)):
            q = P[int(t * (len(P) - 1))]
            side = 1 if j % 2 else -1
            leaf(b, q, (side * .8, .5, .35 - .4 * (j % 3)), .034 - .003 * j, LEAFM if (j + k) % 3 else TURF)
        w = g.part("bird%d" % k, tuple(foot), dict(kind="swing", axis=[round(cos(ry), 3), 0, round(-sin(ry), 3)], angle=(-.38, .3, -.3, .32, -.34, .3)[k], time=(.16, .24, .3, .36, .42, .5)[k], also=dict(kind="tick", axis="y", angle=.16, time=(.9, 1.3, .75, 1.1, .85, 1.5)[k])))
        with w.at(0, .0315 * s, 0, ry=ry):
            songbird(w, A, B, C, s, sing, n=8)
    # right hand: a bent bough with cord round it, let into two gilt sockets
    Q = curve([(.012, -.078, -.03), (-.05, -.066, -.052), (-.1, -.052, -.04), (-.115, -.05, -.01), (-.115, -.05, .05), (-.1, -.054, .082), (-.05, -.068, .09), (.012, -.08, .07)], 3)
    b.tube(Q, .0125, BARK, n=8)
    n = len(Q)
    for i in range(6):
        z = -.012 + i * .013
        b.lathe(-.115, -.05, z, [(.0125, -.0068), (.0168, 0), (.0125, .0068)], LEMON if i in (0, 5) else SKYB, n=10, axis="z")
    for q in (Q[1], Q[-2]):
        with aim(b, q, Vector(q) + (Vector((CX, q[1], CZ)) - Vector(q))):
            b.lathe(0, -.012, 0, [(.013, 0), (.018, .003), (.018, .012), (.022, .02)], GOLD, n=12)
    # the bird that flies: the first one, coral and lemon with sky-blue wings
    x = g.loose("x_bird")
    songbird(x, CORAL, LEMON, SKYB, 4.2, .3, wings=False, n=12)
    w = g.loose("x_wing")
    for (P, mt, y0, th) in (([(.0, .075), (.09, .1), (.18, .075), (.26, .01), (.225, -.012), (.235, -.05), (.18, -.045), (.18, -.09), (.12, -.07), (.1, -.115), (.05, -.08), (0, -.075)], SKYB, .0, .014), ([(.0, .06), (.085, .082), (.15, .05), (.12, .0), (.05, -.02), (0, -.03)], CORAL, -.004, .022)):
        w.prism([(.1 + a, c + .04) for a, c in P], th, mt, y=.03 + y0, axis="y", bev=.003)
    w.lathe(.1, .037, .04, [(.03, -.016), (.034, 0), (.03, .016)], GOLD, n=10)
