"""Five guns with tin birds in them: a woodpecker, a birdwatcher's rifle, a cloud of starlings, a pigeon house and a raven."""
from fuse_lib import *

GILT = M("e3ae4c", .33, .5, edge="fff0b8")
IRONK = M("3c434d", .42, .4, edge="8b97a5")
SILVER = M("cfd6dc", .26, .55, edge="ffffff")
EYEB = M("101116", .12, 0, wear=0)


def key(m, h=.03, R=.013, r=.0042, mat=GILT, n=10):
    """A winding key that stands on 0,0,0"""
    m.cyl(0, -.004, 0, r * 1.05, h, mat, n=7)
    m.lathe(0, 0, 0, [(r * 2.3, 0), (r * 2.3, r * .8), (r * 1.2, r * 1.5)], mat, n=9)
    for k in (-1, 1):
        m.torus(0, h + R * .75, k * R * .95, R, r, mat, n=n, k=4 if n > 8 else 3, axis="x")


def feather(m, path, w, h, mat, side=X, k=6):
    """A stiff feather, broad in the middle, along a path"""
    strap(m, path, keys((0, w * .55), (.6, w), (.88, w * .72), (1, w * .15)), h, mat, side=side, k=k, sq=1)


# ================================================================ Woodpecker: a birch with a nest hole in it. The bird clings to the back of the trunk and its beak is the hammer
BIRCH = M("f1ebdd", .5, 0, vary=.07, scale=9, edge="ffffff", wear=.12)
PEEL = M("d9a06a", .45, 0, vary=.15, scale=14, streak=.2, edge="f0c899")
BMARK = M("2a2727", .7, 0, wear=0)
PITCH = M("20283a", .24, .25, edge="6d86b4", wear=.2)
WPW = M("fbf6ea", .32, 0, edge="ffffff", wear=.1)
CREST = M("e0242c", .3, .08, edge="ff8d80")
NUT = M("a9602b", .22, .1, vary=.12, scale=12, edge="eab07a")
FUNG, FUNG2 = M("d98a3a", .6, 0, vary=.15, scale=22, edge="f7cf90"), M("f6e6c2", .6, 0)
LEAFB = M("5fae46", .42, .05, vary=.12, scale=20, edge="b9ea86")
RED_C = M("c22730", .8, 0, vary=.1, edge="e8706a")


def wp_body(m, n=14):
    """From tail to neck along Z, belly down"""
    m.lathe(0, 0, 0, [(0, -.075), (.012, -.07), (.024, -.05), (.0345, -.02), (.037, .01), (.033, .038), (.024, .06), (.018, .07)], PITCH, n=n, axis="z", soft=80)
    m.ball(0, -.0115, .008, .0305, WPW, sub=2, s=(.9, .95, 1.75))
    m.ball(0, -.0085, -.046, .0205, CREST, sub=2, s=(.95, .92, 1.25))


def wp_wing(m, s):
    """Folded, with white shoulder and white bars"""
    P = curve([(s * .026, .012, .05), (s * .0375, .009, .015), (s * .034, .012, -.03), (s * .016, .019, -.085)], 3)
    sd = Vector((s * .45, 1, 0))
    strap(m, P, keys((0, .02), (.3, .042), (.7, .03), (1, .004)), .009, PITCH, side=sd, k=6, sq=1)
    strap(m, [Vector(p) + Vector((s * .0035, .002, 0)) for p in P[1:5]], keys((0, .012), (.5, .024), (1, .01)), .007, WPW, side=sd, k=6, sq=1)
    for i, z in enumerate((-.022, -.038, -.054)):
        x = (.0382, .0345, .028)[i]
        m.rod((s * x, -.004 + i * .003, z), (s * (x - .009), .028, z - .004), .0033, WPW, 5)


def wp_tail(m, y1=-.02):
    for k in (-1, 0, 1):
        feather(m, [(k * .006, 0, -.055), (k * .011, .0, -.085), (k * .014, y1, -.125 + abs(k) * .01)], .016, .0045, PITCH, k=4)


def wp_head(m, n=12):
    """Neck at 0,0,0, looks along Z"""
    m.lathe(0, -.022, -.002, [(.0215, 0), (.023, .012), (.0195, .026)], PITCH, n=n)
    m.ball(0, .021, .006, .0265, PITCH, sub=2, s=(.92, .95, 1.1))
    for s in (-1, 1):
        # white cheek, black line below the eye
        strap(m, curve([(s * .0095, .0215, .031), (s * .0225, .015, .016), (s * .0245, .008, -.004), (s * .0205, -.004, -.017)], 2), keys((0, .006), (.5, .014), (1, .012)), .006, WPW, side=Y, k=6, sq=1)
        m.ball(s * .0182, .0275, .0165, .0074, FUNG2, sub=1)
        m.ball(s * .0222, .0277, .0178, .0042, EYEB, sub=1)
    # crest like a flame blown back
    vs = [(.029, .0355), (.017, .049), (-.004, .0625), (-.034, .0745), (-.064, .079), (-.046, .066), (-.063, .06), (-.04, .049), (-.05, .038), (-.029, .031), (-.02, .03), (0, .036)]
    m.prism(vs, .015, CREST, axis="x", bev=.0045)
    m.ball(0, .037, -.002, .019, CREST, sub=2, s=(.8, .7, 1.45))
    # the beak: a steel chisel in two halves
    m.lathe(0, .019, .028, [(.0125, 0), (.0115, .005), (.0064, .03), (.0046, .043), (.0022, .048), (0, .0485)], STEEL, n=8, axis="z")
    m.box(0, .0183, .05, .0165, .0012, .034, IRONK, bev=0)


def acorn(m, s=1., n=16):
    """Hangs from 0,0,0"""
    with m.at(s=s):
        m.lathe(0, 0, 0, [(0, -.082), (.0035, -.0815), (.006, -.075), (.017, -.066), (.0245, -.05), (.0262, -.036), (.025, -.024)], NUT, n=n, soft=70)
        m.lathe(0, 0, 0, [(.026, -.031), (.0315, -.03), (.0325, -.022), (.029, -.01), (.019, -.001), (.007, .003), (.006, .012)], GILT, n=n, soft=60)
        for j, (r, y) in enumerate(((.0322, -.0245), (.0295, -.0115))):
            for i in range(11):
                a = 2 * PI * (i + .5 * (j % 2)) / 11
                with aim(m, (r * .93 * cos(a), y, r * .93 * sin(a)), (r * 2 * cos(a), y + .02 * j, r * 2 * sin(a))):
                    m.cyl(0, 0, 0, .0062, .006, BRASS_D, n=4, r2=.0008)


TRZ = .272


def trunk_r(y):
    return keys((0, .0215), (.22, .0225), (.33, .037), (.42, .0435), (.7, .042), (1, .037))((y + .155) / .39)


def tz(y):
    return TRZ + .012 * sin((y + .05) * 9) + .0


@fused("flock+nailer", muzzle=[0, .189, .345], L=dict(p=[0, -.098, .268]), sight=[0, .262, -.02], load=[-.05, -.2, .34, .55, .45, -.5], mag=[.0, -.07, .15], off=[.05, -.17, .07], act=[.03, .06, .02], junk=[[.032, .015, .09], [-.032, .015, .09], [.0, .03, -.095]],
       flash=dict(kind="spit", col="#ffe0a0", size=.42), fx=[dict(kind="spark", at=[0, .18, .235], when="fire", col="#ffd890", n=4), dict(kind="smoke", at=[0, .18, .345], when="fire", col="#e8dcc4", n=2)])
def woodpecker(g):
    """A birch bough with a trunk standing on it. The bird on the back of the trunk drives each nail through it with its beak."""
    b = g.body

    def wood(t):
        ys = [-.155 + .39 * i / 22 for i in range(23)]
        for y0, y1 in zip(ys, ys[1:]):
            t.rod((0, y0 - .002, tz(y0)), (0, y1 + .002, tz(y1)), trunk_r(y0), BIRCH, 20, r2=trunk_r(y1))
        loft(t, [(0, .012, .262, .03, .046), (0, .003, .2, .025, .03), (0, .004, .12, .0235, .025), (0, .01, .04, .025, .027), (0, .016, -.03, .0245, .026), (0, .03, -.085, .021, .022), (0, .05, -.125, .019, .02)], BIRCH, n=14, p=2)
        loft(t, [(0, .015, -.004, .022, .03), (0, -.03, -.012, .0165, .022), (0, -.08, -.024, .0155, .0205), (0, -.128, -.037, .0185, .024)], BIRCH, n=12, p=2)
        # the stump of a twig on the side of the trunk
        t.rod((.02, .03, .275), (.072, .075, .285), .0125, BIRCH, 10, r2=.0085)
    cast(b, BIRCH, wood, voxel=.0045, tris=1300)
    # bark: dark strokes that go part of the way round
    import random
    rnd = random.Random(8)

    def stroke(y, a, w, h):
        P = []
        for i in range(4):
            q = a + w * (i / 3 - .5)
            r = trunk_r(y) + .0002
            P.append((r * sin(q), y + .0015 * sin(i * 2.1), tz(y) + r * cos(q)))
        strap(b, P, keys((0, .001), (.5, h), (1, .001)), .0022, BMARK, side=Y, k=4, sq=1)
    for i in range(22):
        y = -.016 + .233 * i / 21
        stroke(y, i * 2.4 + rnd.uniform(-.3, .3), rnd.uniform(.5, 1.3), rnd.uniform(.004, .0095))
    for i in range(15):  # and on the bough
        z = -.105 + .021 * i
        a = (1.2, -1.0, 2.2, -.4, 1.5, -2.0, .5, -1.4, 1.7, .2, -1.6, 1.1, -.8, 2.0, -1.9)[i]
        cy = keys((0, .042), (.3, .0165), (.55, .009), (.75, .004), (1, .003))((z + .105) / .3)
        P = [((.0205 if z < -.05 else .0243) * sin(a + q), cy + (.0225 if z < -.05 else .0262) * cos(a + q), z + .0012 * sin(i)) for q in (-.6, -.2, .2, .6)]
        strap(b, P, keys((0, .001), (.5, .006), (1, .001)), .0022, BMARK, side=Z, k=4, sq=1)
    for s in (-1, 1):  # the black brow where the bough leaves the trunk
        strap(b, curve([(s * .012, .054, .232), (s * .03, .04, .236), (s * .039, .012, .25), (s * .038, -.012, .262)], 3), keys((0, .002), (.5, .012), (1, .002)), .003, BMARK, side=Vector((0, .5, -1)), k=4, sq=1)
    # sawn ends with their rings: the top, the back, the twig
    def rings(p, d, r):
        with aim(b, p, Vector(p) + Vector(d)):
            b.lathe(0, 0, 0, [(r * 1.0, -.004), (r * .97, .001), (r * .9, .0022), (0, .0026)], PEEL, n=16)
            for q in (.76, .52, .28) if r > .03 else (.66, .33):
                b.lathe(0, 0, 0, [(r * q + .001, .0018), (r * q, .0036), (r * q - .001, .0018)], NUT, n=14 if r > .03 else 8)
    rings((0, .2365, tz(.236)), (0, 1, 0), .0355)
    rings((0, .0535, -.1265), (0, .42, -1), .0172)
    rings((.0735, .0763, .2852), (1, .9, .2), .0078)
    # the peeled handle for the left hand, cut in with a knife
    with aim(b, (0, -.105, tz(-.105)), (0, -.0, tz(.0))):
        b.lathe(0, 0, 0, [(0, -.064), (.018, -.063), (.0255, -.057), (.0265, -.049), (.0235, -.042), (.0238, -.02), (.0258, .004), (.0248, .024), (.0262, .036), (.0325, .046), (.0345, .05), (.031, .052)], PEEL, n=16)
        for y in (-.028, -.016, .02, .032):
            b.torus(0, y, 0, .0243 + .0006 * (y > 0), .0015, NUT, n=12, k=3)
    # the barrel goes right through the trunk
    y = .189
    b.lathe(0, y, tz(y), [(.0135, .03), (.022, .036), (.0245, .042), (.024, .049), (.019, .056), (.0165, .068), (.0145, .072), (.0105, .072), (.0095, .04), (0, .04)], GILT, n=18, axis="z")
    b.lathe(0, y, tz(y), [(.0095, .05), (0, .05)], HOLE, n=12, axis="z")
    b.lathe(0, y, tz(y) - .046, [(0, 0), (.0125, 0), (.0145, .002), (.0145, .006), (.011, .012)], GILT, n=14, axis="z")
    # nest hole in the front of the trunk, with a lip of bark
    yh = .098
    with b.at(0, yh, tz(yh) + trunk_r(yh) - .0035):
        b.lathe(0, 0, 0, [(.0275, -.003), (.0272, .0035), (.0225, .006), (.0195, .003), (.0185, -.001), (0, -.001)], PEEL, n=18, axis="z")
        b.lathe(0, 0, 0, [(.0188, .0005), (0, .0005)], HOLE, n=16, axis="z")
    c = g.part("chick", (0, yh, tz(yh) + trunk_r(yh) - .022), dict(kind="slide", by=[0, 0, .016], back=.45, also=dict(kind="tick", axis="z", angle=.3, time=.8)))
    c.ball(0, 0, .009, .0158, PITCH, sub=2)
    c.ball(0, .008, .006, .0125, CREST, sub=1)
    for s in (-1, 1):
        c.ball(s * .0095, -.0015, .016, .0062, WPW, sub=1)
        c.ball(s * .0078, .0045, .0205, .0032, EYEB, sub=1)
    c.lathe(0, .0005, .021, [(.0052, 0), (.0035, .008), (0, .018)], STEEL, n=6, axis="z")
    # three brackets of fungus up the sides, the top one is the sight
    for (y, a, r) in ((.052, 1.95, .032), (.128, -1.35, .036), (.2, 1.35, .026)):
        cr = trunk_r(y) - .006
        with b.at(cr * sin(a), y, tz(y) + cr * cos(a), ry=a):
            pr = [(0, -.0)] + [(r * .92 * cos(q), r * sin(q) * .95) for q in [PI * i / 9 for i in range(10)]]
            pr = [(x, z) for x, z in pr[1:]]
            b.prism(pr[::-1], .0085, FUNG, y=.0, axis="y", bev=.0025)
            b.prism([(x * .8, z * .8) for x, z in pr][::-1], .005, FUNG2, y=-.0035, axis="y", bev=0)
            b.prism([(x * .66, z * .66) for x, z in pr][::-1], .003, NUT, y=.0072, axis="y", bev=0)
    # a spray of three leaves on the twig at the back
    b.tube(curve([(-.012, .04, -.075), (-.03, .062, -.085), (-.04, .085, -.1)], 3), .003, NUT, n=5, r2=.0015)
    for p, q in (((-.04, .084, -.1), (-.055, .15, -.125)), ((-.034, .07, -.091), (-.092, .1, -.075)), ((-.028, .06, -.083), (-.03, .115, -.045))):
        p, q = Vector(p), Vector(q)
        birchleaf(b, p, q)
    # the woodpecker
    BZ, S = .163, 1.15
    with b.at(0, .098, BZ, rx=-PI / 2 - .06, s=S):
        wp_body(b)
        for s in (-1, 1):
            wp_wing(b, s)
        wp_tail(b, -.012)
    for s in (-1, 1):  # claws round the trunk
        for y0, y1 in ((.108, .128), (.106, .108), (.102, .086)):
            b.tube(curve([(s * .024, .097, .18), (s * .034, (y0 + .097) / 2, .214), (s * .043, y0, .243), (s * .0435, y1, .272)], 2), .0042, IRONK, n=4, r2=.0018)
    h = g.part("head", (0, .166, BZ - .009), dict(kind="swing", axis="x", angle=.52, time=.085))
    with h.at(rx=-.52, s=S):
        wp_head(h)
    k = g.part("key", (0, .105, BZ - .042), dict(kind="spin", axis="z", idle=.12, fire=1.2))
    with k.at(rx=-PI / 2):
        key(k, .026, .0125, .004)
    # the acorn below the bough holds the nails
    b.lathe(0, -.03, .15, [(.013, .012), (.015, .004), (.0125, 0)], GILT, n=12)
    a = g.part("acorn", (0, -.034, .15), dict(kind="drop", by=[.02, -.12, -.03], also=dict(kind="lag", axis="x", angle=.1)))
    acorn(a, .86)
    # right hand: red cord wound round the bough
    b.tube([(.0172 * cos(q), -.024 - .0872 * q / (16 * PI) + .26 * .0222 * -sin(q), -.0105 - .0215 * q / (16 * PI) + .0222 * sin(q)) for q in [2 * PI * j / 12 for j in range(97)]], 0.0056, RED_C, n=4)
    with b.at(0, -.126, -.0365, rx=.26):
        b.lathe(0, 0, 0, [(0, -.012), (.014, -.0115), (.0205, -.007), (.0215, 0), (.0195, .006)], PITCH, n=16)
    trigger(b, .05, .0, GILT, IRONK, z1=.108, low=-.056)
    # the bird that flies out
    x = g.loose("x_bird")
    with x.at(0, -.0, -.01, s=2.35):
        wp_body(x, 10)
        wp_tail(x, .004)
        with x.at(0, .004, .068, s=.98):
            wp_head(x, 8)
        with x.at(0, .034, -.012):
            key(x, .02, .011, .0036)
    w = g.loose("x_wing")
    birdwing(w, PITCH, WPW, bars=2)


def birchleaf(m, p, q, mat=LEAFB):
    d = q - p
    s = d.cross(Vector((.3, .2, 1))).normalized()
    u = s.cross(d).normalized()
    L = d.length
    o = [(0, 0), (.12, .2), (.3, .3), (.42, .26), (.55, .25), (.75, .13), (1, 0)]
    v = [p + d * a + s * L * w + u * L * w * .3 for a, w in o] + [p + d * a - s * L * w + u * L * w * .3 for a, w in o[1:-1]]
    f = [(0, 1, 7), (1, 2, 8, 7), (2, 3, 9, 8), (3, 4, 10, 9), (4, 5, 11, 10), (5, 6, 11)]
    e = u * .0016
    n = len(v)
    vs = v + [a - e for a in v]
    fs = f + [tuple(i + n for i in q[::-1]) for q in f]
    m.faces(vs, fs, mat, soft=20)
    m.rod(p, p + d * .9, .0012, FUNG2, 3)


def birdwing(m, top, bar, tip=None, bars=0, s=1., pts=None, edge=None):
    """The left wing, spread, in one pressed sheet: a round front edge and scalloped feathers behind. Hinge at 0,0,0. pts: its feather tips, from the body out"""
    pts = pts or [(.035, -.125), (.075, -.135), (.115, -.13), (.152, -.112), (.186, -.082), (.216, -.045)]
    front = line([(-.012, .05), (.04, .07), (.1, .078), (.16, .06), (.212, .012)], 3)
    with m.at(s=s):
        o = [(-.012, -.075)]
        for i, (x, z) in enumerate(pts):
            a = Vector(pts[i - 1]) if i else Vector((-.012, -.1))
            v = Vector((x, z))
            d = (a - v) * .5
            nx = Vector(pts[i + 1]) if i + 1 < len(pts) else Vector((.222, -.0))
            o += [tuple(v + d * .55), tuple(v), tuple(v + (nx - v) * .22), tuple((v + nx) / 2 * .93 + Vector((.0, .012)) * .4)]
        o += front[::-1][:-1]
        m.prism(o, .009, top, y=-.004, axis="y", bev=0)
        # the lower half of every feather in the second color
        if tip:
            for i, (x, z) in enumerate(pts):
                v = Vector((x, z))
                q = Vector((x * .8 + .01, z * .3 + .02))
                n = (v - q).normalized()
                t = Vector((-n.y, n.x)) * .0125
                m.prism([tuple(q.lerp(v, .52) + t), tuple(q.lerp(v, .52) - t), tuple(q.lerp(v, .9) - t * .9), tuple(q.lerp(v, .97)), tuple(q.lerp(v, .9) + t * .9)], .0125, tip, y=-.0058, axis="y", bev=0)
        for j in range(bars):
            k = .32 + .3 * j
            for i, (x, z) in enumerate(pts):
                q = Vector((x * .8 + .01, z * .3 + .02))
                c = q.lerp(Vector((x, z)), k)
                n = (Vector((x, z)) - q).normalized() * .0075
                t = Vector((-n.y, n.x)) * 1.75
                m.prism([tuple(c + n + t), tuple(c + n - t), tuple(c - n - t), tuple(c - n + t)], .0125, bar, y=-.0058, axis="y", bev=0)
        strap(m, [(a, .002, b - .012) for a, b in front], keys((0, .05), (.5, .045), (1, .012)), .02, edge or top, side=Z, k=8, sq=1)
        strap(m, [(a, .0085, b - .017) for a, b in front[1:9]], keys((0, .01), (.5, .024), (1, .008)), .014, bar, side=Z, k=6, sq=1)


# ================================================================ Birdwatcher: binoculars to look through, a field telescope to shoot through, a bird book for a stock
OLIVE = M("818c3f", .62, 0, vary=.1, scale=40, edge="aab45f")
OLIVD = M("66743a", .42, .1, edge="b4c276", vary=.06)
CLOTH = M("bd3f2b", .62, 0, vary=.08, scale=30, edge="f08c6c")
PENC = M("f0bd3c", .4, 0, edge="ffe59a")
PAGE = M("f4ead0", .8, 0, wear=0, vary=.04)
PAGEL = M("cbb98c", .8, 0, wear=0)
LENS = M("6fc0c4", .08, .2, wear=0, vary=.02, glow=.14)
LENS2 = M("d9f3ea", .08, 0, wear=0, glow=.3)
ROBR, ROBB, ROBW = M("ee5426", .42, .04, edge="ffb08c", wear=.12), M("7d6042", .5, .04, edge="bb9b74", wear=.15), M("f3ecdc", .5, 0, wear=.1)
LEAF1, LEAF2, LEAF3 = M("6f9a35", .5, 0, vary=.14, scale=18, edge="b9dc78"), M("9aa83c", .5, 0, vary=.14, scale=18, edge="dbe388"), M("4e7a38", .5, 0, vary=.14, scale=18, edge="94c471")


def robin(m, n=12, legs=True, sub=2):
    """A round robin that looks along Z, feet at 0,0,0"""
    m.lathe(0, .036, 0, [(0, -.032), (.012, -.029), (.0215, -.017), (.025, -.001), (.0228, .013), (.017, .024), (0, .031)], ROBB, n=n, axis="z", soft=80)
    m.ball(0, .0305, .003, .0215, ROBW, sub=sub, s=(.98, .93, 1.12))
    m.ball(0, .0395, .0125, .0205, ROBR, sub=sub, s=(1.03, 1.02, .98))
    m.ball(0, .056, .0145, .0175, ROBB, sub=sub, s=(1, .92, 1.02))
    m.ball(0, .0525, .0205, .0148, ROBR, sub=sub, s=(.96, .88, .9))
    for s in (-1, 1):
        m.ball(s * .0142, .0585, .0232, .0036, EYEB, sub=1)
    m.lathe(0, .054, .032, [(.0042, 0), (.0026, .006), (0, .0135)], IRONK, n=6, axis="z")
    for s in (-1, 0, 1):
        feather(m, [(s * .002, .036, -.026), (s * .005, .038, -.045), (s * .008, .046, -.064)], .009, .003, ROBB, k=4)
    if legs:
        for s in (-1, 1):
            strap(m, curve([(s * .0195, .045, .012), (s * .0265, .037, -.006), (s * .0215, .034, -.024), (s * .009, .036, -.044)], 2), keys((0, .012), (.4, .021), (1, .003)), .006, ROBB, side=Vector((s * .4, 1, 0)), k=6, sq=1)
            m.rod((s * .008, .014, .0), (s * .0085, .0005, .003), .0016, IRONK, 4)
            for q in (-.5, .1, .7):
                m.rod((s * .0085, .001, .002), (s * .0085 + .009 * sin(q * s), .001, .002 + .0095 * cos(q)), .0013, IRONK, 3)
            m.rod((s * .0085, .001, .002), (s * .0085, .001, -.006), .0013, IRONK, 3)


def oakleaf(m, p, d, L, mat, up=Y, curl=.25, fat=1.):
    """A lobed leaf from p along d"""
    p, d = Vector(p), Vector(d).normalized()
    s = d.cross(Vector(up)).normalized()
    u = s.cross(d).normalized()
    o = [(0, .02), (.12, .06), (.22, .2), (.32, .15), (.46, .3), (.58, .19), (.7, .28), (.82, .15), (1, .0)]
    mid = [p + d * L * a - u * L * curl * a * a for a, w in o]
    A = [q + s * L * w * fat + u * L * w * .25 for q, (a, w) in zip(mid, o)]
    B = [q - s * L * w * fat + u * L * w * .25 for q, (a, w) in zip(mid, o)]
    n = len(o)
    v = mid + A[:-1] + B[:-1]
    f = []
    for i in range(n - 1):
        a0, a1 = n + i, n + i + 1 if i < n - 2 else n - 1
        b0, b1 = 2 * n - 1 + i, 2 * n + i if i < n - 2 else n - 1
        f.append((i, a0, a1, i + 1) if i < n - 2 else (i, a0, n - 1))
        f.append((i, i + 1, b1, b0) if i < n - 2 else (i, n - 1, b0))
    N = len(v)
    vs = v + [q + u * .0014 for q in v]
    m.faces(vs, [q[::-1] for q in f] + [tuple(i + N for i in q) for q in f], mat, soft=30)


@fused("flock+repeater", muzzle=[0, .03, .705], sight=[0, .128, .0], butt=[0, -.035, -.375], L=dict(p=[0, -.022, .2]), mag=[.05, -.04, -.27], off=[.13, -.1, -.24], act=[.02, -.02, .06], junk=[[-.03, .0, -.0], [0, -.033, .33], [-.024, -.03, -.3]],
       flash=dict(kind="ring", col="#dfffe8", size=.5), fx=[dict(kind="glow", at=[.078, .128, .4], when="fire", col="#a8fff0", n=4), dict(kind="glow", at=[-.078, .128, .4], when="fire", col="#a8fff0", n=4), dict(kind="smoke", at=[0, .03, .7], when="fire", col="#dfe6cc", n=2)])
def birdwatcher(g):
    """Big field glasses sit on a long brass telescope, which is the barrel. The stock is a bird book with its pencil. A robin has taken the front sight."""
    b = g.body
    ty = .03
    # frame: wrist, cradle for the telescope and pillar for the glasses, in one casting
    def frame(t):
        loft(t, [(0, -.045, -.262, .013, .03), (0, -.036, -.2, .0145, .023), (0, -.012, -.12, .0165, .021), (0, -.003, -.06, .0175, .0225), (0, .006, .0, .02, .028), (0, .012, .06, .0235, .036), (0, .01, .12, .025, .032), (0, .006, .2, .0215, .0265), (0, .009, .29, .021, .024), (0, .016, .345, .019, .016)], OLIVD, n=14, p=2.2)
        t.box(0, .03, .16, .026, .07, .075, OLIVD, bev=.008, taper=(.7, .7))
    cast(b, OLIVD, frame, voxel=.0045, tris=860)
    # the telescope: leather on the big tube, three brass draws
    b.lathe(0, ty, 0, [(0, .03), (.019, .031), (.024, .036), (.0255, .06), (.031, .064), (.0325, .071), (.029, .08)], GILT, n=16, axis="z")
    b.lathe(0, ty, 0, [(.0292, .078), (.0298, .084), (.0298, .4), (.0292, .406)], OLIVE, n=17, axis="z")
    for z in (.225, .4):
        b.lathe(0, ty, z, [(.0295, -.008), (.0325, -.006), (.0325, .006), (.0295, .008)], GILT, n=16, axis="z")
    b.lathe(0, ty, 0, [(.0325, .408), (.029, .416), (.0245, .418)], GILT, n=16, axis="z")
    d = g.part("draws", (0, ty, .41), dict(kind="slide", by=[0, 0, -.075], back=.32))
    d.lathe(0, 0, 0, [(.0232, -.02), (.0232, .114), (.0262, .116), (.0268, .121), (.0268, .13), (.0255, .134), (.0195, .137)], GILT, n=16, axis="z")
    d.lathe(0, 0, 0, [(.019, .13), (.019, .222), (.0222, .224), (.0222, .234)], NICKEL, n=18, axis="z")
    d.lathe(0, 0, 0, [(.0222, .232), (.0222, .242), (.027, .27), (.0285, .281), (.024, .288), (.0165, .262)], GILT, n=16, axis="z")
    d.lathe(0, 0, 0, [(.018, .268), (.012, .271), (0, .2725)], LENS, n=16, axis="z")
    # the robin on the muzzle
    d.box(0, .0265, .252, .012, .005, .026, GILT, bev=.0015)
    r = g.part("robin", (0, ty + .0315, .665), dict(kind="slide", by=[0, .032, -.045], back=.3, also=dict(kind="tick", axis="y", angle=.45, time=1.1)))
    with r.at(s=.98):
        robin(r, 10)
    # the glasses
    yb = .0
    GS, GY, GZ = 1.22, .128, .012
    b.at(0, GY, GZ, s=GS)
    for s in (-1, 1):
        ex, ox = s * .033, s * .0645
        # eyepiece
        b.lathe(ex, yb, 0, [(.012, .022), (.0215, .018), (.025, .025), (.0175, .045), (.0175, .068), (.0205, .07), (.0205, .085)], GILT, n=13, axis="z")
        b.lathe(ex, yb, 0, [(0, .0255), (.0145, .024)], LENS, n=14, axis="z")
        b.lathe(ex, yb, 0, [(.0248, .0195), (.0265, .024), (.0248, .029)], IRONK, n=13, axis="z")
        # prism house, a rounded lozenge from one tube to the other
        prof = [(ex + .0235 * cos(a) * 1., yb + .0265 * sin(a)) for a in [PI / 2 + PI * i / 6 for i in range(7)]] + [(ox + .034 * cos(a), yb + .0355 * sin(a)) for a in [-PI / 2 + PI * i / 6 for i in range(7)]]
        if s < 0:
            prof = [(ox + .034 * cos(a), yb + .0355 * sin(a)) for a in [PI / 2 + PI * i / 6 for i in range(7)]] + [(ex + .0235 * cos(a), yb + .0265 * sin(a)) for a in [-PI / 2 + PI * i / 6 for i in range(7)]]
        b.prism(prof, .062, OLIVE, z=.116, axis="z", bev=.004)
        for z in (.0845, .1475):
            b.prism([((x - (ex + ox) / 2) * 1.03 + (ex + ox) / 2, (y - yb) * 1.04 + yb) for x, y in prof], .006, GILT, z=z, axis="z", bev=0)
        # the long tube that widens to the front glass
        b.lathe(ox, yb, 0, [(.0275, .15), (.0275, .162), (.0305, .165)], GILT, n=16, axis="z")
        b.lathe(ox, yb, 0, [(.0285, .163), (.0305, .19), (.037, .25), (.0385, .275)], OLIVE, n=17, axis="z")
        b.lathe(ox, yb, 0, [(.0385, .272), (.043, .276), (.0445, .284), (.0445, .31), (.0455, .317), (.042, .322), (.036, .302)], GILT, n=18, axis="z")
        b.lathe(ox, yb, 0, [(.0385, .303), (.03, .3085), (.016, .3125), (0, .314)], LENS, n=16, axis="z")
        b.ball(ox - .012, yb + .014, .3085, .0085, LENS2, sub=1, s=(1.2, .8, .4))
        b.ball(ox, yb + .0355, .116, .0055, GILT, sub=1, s=(1, .5, 1))
        # stitches along the leather
        for i in range(5):
            z = .186 + i * .018
            rr = .0302 + (z - .186) * .1
            b.box(ox - s * rr * .5, yb + rr * .845, z, .0028, .002, .009, CORD, bev=0, rz=s * .5)
    # hinge: two bridges, the spindle and its wheel
    for z in (.1, .158):
        b.box(0, yb - .012, z, .05, .021, .014, GILT, bev=.003)
    b.cyl(0, yb, .078, .0075, .15, GILT, n=12, axis="z", bev=.0015)
    b.lathe(0, yb, .228, [(.0075, 0), (.0115, .002), (.0115, .008), (.006, .012), (0, .013)], GILT, n=12, axis="z")
    b.prism([(-.012, yb - .035), (.012, yb - .035), (.016, yb - .006), (-.016, yb - .006)], .044, GILT, z=.128, axis="z", bev=.003)
    w = g.part("focus", (0, GY, GZ + .129 * GS), dict(kind="step", axis="z", angle=.7, time=.2))
    b.stack.pop()
    w.cyl(0, 0, -.022, .02, .044, IRONK, n=14, axis="z", bev=.002)
    for i in range(9):
        a = 2 * PI * i / 9
        w.box(.02 * cos(a), .02 * sin(a) - .001, 0, .004, .0024, .037, NICKEL, bev=0, rz=a)
    # a cap for the front glass, hanging by its string
    s = 1
    b.torus(.0645 * GS + .0445 * GS, GY - .012, .297 * GS + GZ, .005, .0014, GILT, n=8, k=4, axis="z")
    c = g.part("cap", (.1345, GY - .017, .297 * GS + GZ), dict(kind="lag", axis="x", angle=.35, also=dict(kind="tick", axis="z", angle=.05, time=1.4)))
    c.tube([(0, 0, 0), (.001, -.02, .001), (0, -.036, 0)], .0014, CORD, n=4)
    with c.at(0, -.082, 0, ry=.5, s=1.22):
        c.lathe(0, 0, -.005, [(0, 0), (.034, 0), (.038, .002), (.039, .006), (.039, .013), (.036, .013), (.035, .004), (0, .004)], OLIVD, n=18, axis="z")
        c.lathe(0, 0, -.005, [(.025, .0), (.0235, -.0016), (.022, .0)], GILT, n=16, axis="z")
    # two ash legs of a field stand, folded under the barrel
    b.lathe(0, -.012, .372, [(.013, -.014), (.015, -.012), (.015, .012), (.013, .014)], GILT, n=14, axis="z")
    b.box(0, -.012, .372, .008, .02, .02, GILT, bev=.002)
    for s in (-1, 1):
        a, e = Vector((s * .012, -.014, .372)), Vector((s * .036, -.062, .6))
        q = a.lerp(e, .42)
        b.rod(a, q, .0068, PEEL, 8, r2=.0066)
        b.rod(a.lerp(e, .38), e, .0048, PEEL, 8, r2=.0042)
        for k in (.4, .46):
            b.rod(a.lerp(e, k - .012), a.lerp(e, k + .012), .0082, GILT, 10)
        b.rod(a.lerp(e, .95), a.lerp(e, 1.03), .0056, GILT, 8)
        b.rod(a.lerp(e, 1.03), a.lerp(e, 1.09), .0036, IRONK, 6, r2=.0008)
        b.ball(*a, .0095, GILT, sub=1)
    # oak leaves tucked under the ring of the telescope
    for i, (a, L, mt) in enumerate(((.3, .13, LEAF1), (.95, .13, LEAF2), (1.57, .12, LEAF1), (2.2, .13, LEAF3), (2.85, .13, LEAF2), (3.6, .11, LEAF1), (5.8, .11, LEAF3), (.62, .1, LEAF3), (2.5, .1, LEAF1), (3.2, .1, LEAF3))):
        o = Vector((cos(a), sin(a) * .9, 0))
        oakleaf(b, o * .0305 + Vector((0, ty, .397)), o * (1. if i < 7 else .8) + Vector((0, 0, -.35 if i < 7 else .45)), L, mt, up=o, curl=.16)
    for a in (1.4, 2.3):  # and two acorn cups
        o = Vector((cos(a), sin(a), 0))
        b.ball(*(o * .036 + Vector((0, ty, .388))), .0075, NUT, sub=1, s=(1, 1, 1.35))
    # the bird book
    x0 = .017
    zf, zb, y0, y1 = -.272, -.374, -.128, .042
    b.prism([(zb + .003, y0 + .004), (zf - .004, y0 + .004), (zf - .004, y1 - .004), (zb + .003, y1 - .004)], .026, PAGE, axis="x", bev=0)
    for k in range(5):
        for z, h in ((zb + .0028, None),):
            b.box(-.0095 + k * .0047, y0 + .008, z - .0004, .0009, y1 - y0 - .016, .001, PAGEL, bev=0)
        b.box(-.0095 + k * .0047, y1 - .0045, (zf + zb) / 2, .0009, .001, zf - zb - .012, PAGEL, bev=0)
        b.box(-.0095 + k * .0047, y0 + .0035, (zf + zb) / 2, .0009, .001, zf - zb - .012, PAGEL, bev=0)
    # back cover and round spine
    b.box(-x0 + .0015, y0, (zf + zb) / 2, .0045, y1 - y0, zf - zb, CLOTH, bev=.0012)
    b.prism([(-.0185, zf - .004), (.0185, zf - .004), (.0185, zf + .004), (.013, zf + .011), (0, zf + .014), (-.013, zf + .011), (-.0185, zf + .004)], y1 - y0, CLOTH, y=y0, axis="y", bev=.0012)
    for y in (y0 + .022, y0 + .06, y1 - .06, y1 - .022):
        b.prism([(-.0195, zf + .0), (.0195, zf + .0), (.0193, zf + .005), (.014, zf + .0125), (0, zf + .0158), (-.014, zf + .0125), (-.0193, zf + .005)], .005, GILT, y=y - .0025, axis="y", bev=0)
    for y in (y0, y1 - .02):  # brass corners at the shoulder end
        b.prism([(zb - .001, y - .001), (zb + .024, y - .001 if y == y0 else y + .021), (zb - .001, y + .021)] if y == y0 else [(zb - .001, y - .001), (zb + .024, y + .021), (zb - .001, y + .021)], .0066, GILT, x=-x0 + .0015, axis="x", bev=.0008)
    b.tube(curve([(.004, y0 + .004, zf - .03), (.005, y0 - .02, zf - .034), (.0, y0 - .038, zf - .028), (.004, y0 - .052, zf - .036)], 3), .003, ROBR, n=4)  # ribbon
    cv = g.part("cover", (x0 + .0015, (y0 + y1) / 2, zf), dict(kind="open", axis="y", angle=.85, when="reload"))
    H = (y1 - y0) / 2
    cv.box(-.0015, -H, (zb - zf) / 2, .0045, H * 2, zf - zb, CLOTH, bev=.0012)
    for q in (-1, 1):
        cv.prism([(zb - zf - .001, q * H + q * .001), (zb - zf + .024, q * H + q * .001), (zb - zf - .001, q * H - q * .021)][::q], .0066, GILT, x=-.0015, axis="x", bev=.0008)
    # on the cover: a gilt frame with a bird in it
    fr = [(-.05 + .034 * cos(a), .012 + .05 * sin(a)) for a in [2 * PI * i / 20 for i in range(20)]]
    cv.prism(fr, .0016, PAGE, x=.0012, axis="x", bev=0)
    cv.tube([(.0022, y, z) for z, y in fr], .0022, GILT, n=4, closed=True)
    with cv.at(.0028, .013, -.052, ry=0):
        cv.prism(line([(-.026, .02), (-.017, .006), (-.012, -.008), (0, -.02), (.014, -.016), (.018, 0), (.017, .012), (.026, .015), (.018, .02), (.012, .027), (.003, .024), (-.004, .012), (-.014, .016), (-.026, .02)][:-1], 1), .0014, ROBB, axis="x", bev=0)
        cv.prism(line([(.002, -.017), (.013, -.013), (.0165, 0), (.016, .01), (.0125, .0135), (.006, .008), (.003, -.003), (.002, -.017)][:-1], 1), .0026, ROBR, axis="x", bev=0)
    cv.box(.001, -.068, -.05, .0016, .006, .05, GILT, bev=0)
    with b.at(-x0 - .0012, .0, -.324, rx=.45):
        b.prism(line([(-.004, -.05), (.012, -.02), (.017, .01), (.009, .042), (-.002, .056), (-.012, .03), (-.013, 0), (-.009, -.03), (-.004, -.05)][:-1], 1), .0016, GILT, axis="x", bev=0)
        b.rod((-.0008, -.072, -.006), (-.0008, .04, 0), .0012, PAGE, 4)
        for i in range(4):
            b.box(-.0009, -.028 + i * .018, .008, .0008, .0016, .015, CLOTH, bev=0, rx=-.7)
            b.box(-.0009, -.028 + i * .018, -.007, .0008, .0016, .013, CLOTH, bev=0, rx=.7)
    # its pencil, in two loops along the top
    with b.at(.0, y1 + .0065, zb + .008):
        b.cyl(0, 0, .0, .0052, .092, PENC, n=6, axis="z")
        b.lathe(0, 0, .092, [(.0052, 0), (.0016, .014), (0, .019)], PEEL, n=6, axis="z")
        b.cyl(0, 0, -.012, .0055, .012, GILT, n=8, axis="z")
        for z in (.022, .068):
            b.torus(0, -.001, z, .0066, .0018, CLOTH, n=10, k=4, axis="z")
    # collar where the wrist enters the spine
    b.lathe(0, -.0445, -.258, [(.0165, .012), (.021, .01), (.024, .002), (.024, -.004)], GILT, n=14, axis="z")
    # lever with a loop for the fingers, and the trigger in front of it
    l = g.part("lever", (0, -.024, .062), dict(kind="swing", axis="x", angle=-.62, time=.24, also=dict(kind="open", axis="x", angle=-.5, when="reload")))
    side_loft(l, line([(.006, .004), (.002, -.012), (-.014, -.022), (-.045, -.026), (-.07, -.03), (-.1, -.046), (-.135, -.056), (-.158, -.042), (-.154, -.02), (-.13, -.01), (-.1, -.01), (-.078, -.022)], 3), oval(.0062, .0036, 5), GILT)
    l.cyl(-.0085, 0, 0, .0085, .017, GILT, n=12, axis="x")
    side_loft(b, line([(.03, -.018), (.026, -.03), (.03, -.043)], 3), oval(.004, .0034, 6), IRONK)
    # brass plate with a spray of leaves let into both sides
    for s in (-1, 1):
        b.prism(line([(-.02, .004), (.0, -.012), (.05, -.017), (.1, -.012), (.118, .004), (.1, .015), (.05, .017), (.0, .015), (-.02, .004)][:-1], 1), .003, GILT, x=s * .0232, axis="x", bev=.0008)
        for z in (.0, .1):
            b.ball(s * .0245, .003, z, .0042, NICKEL, sub=1, s=(.5, 1, 1))
        b.tube([(s * .0248, -.003, .02), (s * .0252, .001, .05), (s * .0248, .004, .08)], .0011, OLIVD, n=3)
        for i in range(4):
            z = .03 + i * .014
            q = 1 if i % 2 else -1
            b.prism([(z, .001), (z + .009, q * .008), (z + .014, q * .009), (z + .009, q * .002)][::q], .0014, OLIVD, x=s * .025, axis="x", bev=0)
    # the bird that flies out
    x = g.loose("x_bird")
    with x.at(0, -.125, -.02, s=3.0):
        robin(x, 10, legs=False, sub=2)
        with x.at(0, .06, -.012):
            key(x, .013, .0085, .003)
    w = g.loose("x_wing")
    birdwing(w, ROBB, M("b08c62", .5, .04), s=.92, pts=[(.04, -.105), (.08, -.112), (.12, -.105), (.158, -.085), (.19, -.05)])


# ================================================================ Starlings: at dusk over the roofs a flock goes up in a twist. The bowl is the sky, the ring round it has beaks for teeth
OILG = M("1f6353", .22, .4, edge="4fd0a4", vary=.15, scale=14, wear=.2)
OILV = M("4b3a8c", .22, .4, edge="b49cff", vary=.15, scale=14, wear=.2)
SPECK = M("fff0c8", .5, 0, wear=0)
BEAKY = M("f6b92c", .35, .05, edge="ffe79a", wear=.15)
DUSK = [M(c, .3, .08, vary=.03, edge=e, wear=.15) for c, e in (("4c3a86", "9f8ae0"), ("8c4a9a", "d79be0"), ("d2597f", "ffa9bd"), ("f58a5c", "ffd0a8"), ("ffc56a", "fff0bc"))]
SUNK = M("ffb95c", .5, 0, glow=.45, wear=0, vary=.03)
ROOFS = M("241c3c", .5, .1, edge="6a5a9c", wear=.25)
PANE = M("ffd878", .5, 0, glow=.7, wear=0)
BAND = [M(c, .34, .12, vary=.03, edge=e, wear=.12) for c, e in (("ffc766", "fff2c8"), ("f9975c", "ffd9b4"), ("ea6f86", "ffc0c8"), ("cc7fc8", "f2c4f0"), ("a99bea", "dcd4ff"))]
EVE = M("7461b8", .3, .12, edge="c3b4f6", vary=.04, wear=.15)
ROOF2 = M("a4566c", .5, .05, edge="eea4ae", wear=.15)


def spot(m, p, out, w=.0034, h=.0044, along=Z, mat=None):
    """A flat fleck of paint on a skin, two triangles"""
    p, o = Vector(p), Vector(out).normalized()
    a = (Vector(along) - o * o.dot(Vector(along))).normalized()
    t = a.cross(o)
    m.faces([p - t * w / 2, p + a * h / 2, p + t * w / 2, p - a * h / 2], [(0, 3, 2, 1)], mat or SPECK)


def starling(m, s=1., bank=0., specks=True, n=7, up=.25):
    """A small starling in flight that looks along Z, two sheens on black, a yellow beak"""
    with m.at(s=s, rz=bank):
        m.lathe(0, 0, 0, [(.0125, .004), (.0118, .014), (.0085, .021), (.0096, .027), (.0085, .034), (.0035, .039)], OILV, n=n, axis="z", soft=80)
        m.lathe(0, 0, 0, [(0, -.037), (.0055, -.03), (.0105, -.014), (.0125, .004)], OILG, n=n, axis="z", soft=80)
        m.rod((0, -.0005, .036), (0, -.0015, .0545), .0036, BEAKY, 5, r2=.0005)
        m.prism([(-.004, -.026), (.004, -.026), (.0115, -.054), (.0035, -.05), (0, -.0475), (-.0035, -.05), (-.0115, -.054)], .002, OILG, y=0, axis="y", bev=0)
        for k in (-1, 1):
            with m.at(k * .008, .003, .006, rz=k * up):
                m.prism([(0, .013), (k * .018, .0165), (k * .036, .005), (k * .057, -.021), (k * .032, -.0145), (k * .016, -.018), (0, -.014)][::k], .0024, OILV, axis="y", bev=0)
                if specks:
                    for u, w in ((.012, .004), (.026, -.002)):
                        spot(m, (k * u, .0029, w), Y, .0045, .0062)
            spot(m, (k * .0094, .004, .0285), (k, .35, .2), .0036, .0036)
        if specks:
            for x, y, z in ((.006, .0092, -.002), (-.005, .0098, .008), (.001, .0095, -.014), (.0, -.0125, .003), (.006, -.0098, .01), (-.006, -.0085, -.007)):
                spot(m, Vector((x, y, z)) * 1.12, (x, y, 0), .0042, .0058)


TILT = .55
DU = Vector((0, cos(TILT), sin(TILT)))
BO = Vector((0, .055, .105))


@fused("flock+sawcaster", muzzle=[0, .36, .36], L=dict(p=[0, -.03, .135]), junk=[[.034, .0, -.03], [-.034, .0, -.03], [0, .018, -.075]], mag=[.09, .12, .16], off=[.2, .12, .1],
       flash=dict(kind="ring", col="#c8a4ff", size=.55), fx=[dict(kind="glow", at=[0, .09, .13], when="always", col="#ffb060", n=4), dict(kind="glow", at=[0, .3, .3], when="fire", col="#b48aff", n=5)])
def starlings(g):
    """A bowl the color of the evening with a row of roofs on its edge. A flock of starlings winds up out of it on a ribbon, wider with every turn."""
    b = g.body

    def frame(t):
        loft(t, [(0, .015, -.04, .02, .03), (0, -.04, -.047, .0165, .024), (0, -.09, -.06, .0165, .023), (0, -.125, -.07, .02, .026)], EVE, n=12, p=2.2)
        loft(t, [(0, .008, -.095, .017, .02), (0, .008, -.05, .022, .027), (0, -.001, .01, .022, .025), (0, -.008, .08, .025, .021), (0, -.008, .15, .024, .019), (0, .002, .2, .018, .014), (0, .018, .235, .01, .009)], EVE, n=14, p=2.2)
        t.rod(BO - DU * .085, BO - DU * .04, .03, EVE, 14, r2=.045)
    cast(b, EVE, frame, voxel=.0045, tris=900)
    with aim(b, BO, BO + DU):
        # the evening sky, five bands of enamel with a fine gilt line between
        n = 28
        P = [(.03, -.064), (.055, -.054), (.074, -.038), (.0855, -.018), (.0925, .004), (.0955, .024)]
        for (p, q), mt in zip(zip(P, P[1:]), DUSK):
            b.lathe(0, 0, 0, [p, ((p[0] + q[0]) / 2 + .0012, (p[1] + q[1]) / 2 - .0008), q], mt, n=n, soft=80)
        for r, y in P[1:3]:
            b.lathe(0, y, 0, [(r - .0005, -.0016), (r + .0014, .0), (r - .0002, .0016)], GILT, n=n)
        b.lathe(0, 0, 0, [(.0945, .02), (.0985, .023), (.0985, .029), (.093, .031), (.0905, .028)], GILT, n=n)
        b.lathe(0, 0, 0, [(.0915, .029), (.075, .008), (.045, -.006), (0, -.01)], SUNK, n=n, soft=80)
        # the town under it, cut from thin sheet and set against the last light
        H = [(.036, .024, 1), (.024, .031, 1), (.036, .021, 2), (.02, .043, 3), (.036, .023, 1), (.028, .028, 1), (.036, .02, 2), (.026, .03, 1), (.036, .022, 1), (.022, .038, 4), (.036, .023, 1), (.028, .028, 2), (.032, .021, 1), (.024, .031, 1), (.036, .022, 2), (.02, .04, 3), (.034, .023, 1), (.028, .027, 1)]
        tot = sum(h[0] for h in H)
        a = -PI / 2
        for i, (w, h, k) in enumerate(H):
            da = w / tot * 2 * PI
            q = a + da / 2
            a += da
            with b.at(.0874 * cos(q), -.0185, .0874 * sin(q), ry=PI / 2 - q):
                with b.at(rx=.24):
                    u = da * .0905 / 2
                    y1 = h * .58
                    o = {1: [(-u, 0), (u, 0), (u, y1), (0, h), (-u, y1)], 2: [(-u, 0), (u, 0), (u, y1), (u * .62, h * .92), (u * .3, h * .92), (u * .3, h * 1.12), (u * .02, h * 1.12), (u * .02, h * .92), (-u * .62, h * .92), (-u, y1)],
                         3: [(-u, 0), (u, 0), (u, h * .5), (0, h), (-u, h * .5)], 4: [(-u, 0), (u, 0), (u, h * .66), (u * 1.25, h * .68), (0, h), (-u * 1.25, h * .68), (-u, h * .66)]}[k]
                    b.prism(o, .0052, ROOFS, axis="z", bev=0)
                    for w2 in (-.42, .42) if k < 3 else (0,):
                        if (i + (w2 > 0)) % 3:
                            spot(b, (u * w2, y1 * .5, .003), Z, .0068, .0082, along=Vector((.7, .7, 0)), mat=PANE)
    # the ring of beaks runs round the bowl
    bl = g.part("beaks", tuple(BO - DU * .029), dict(kind="spin", axis=[0, round(-DU.y, 4), round(-DU.z, 4)], idle=.25, fire=4))
    with aim(bl, (0, 0, 0), DU):
        bl.lathe(0, 0, 0, [(.082, -.0035), (.114, -.0035), (.118, 0), (.114, .0035), (.082, .0035), (.082, -.0035)], STEEL, n=28)
        bl.lathe(0, 0, 0, [(.098, .0034), (.1, .0052), (.104, .0052), (.106, .0034)], OILV, n=28)
        N = 13
        for i in range(N):
            a = 2 * PI * i / N
            with bl.at(.115 * cos(a), 0, .115 * sin(a), ry=-a):
                # a head and an open beak: it leans the way it turns
                bl.ball(.003, 0, 0, .0112, OILG if i % 2 else OILV, sub=1, s=(1.05, .85, 1.2))
                for q in (-1, 1):
                    bl.rod((.0075, 0, .004 + q * .0022), (.03, 0, .019 + q * .006), .0056, BEAKY, 4, r2=.0004)
                for q in (-1, 1):
                    spot(bl, (.0065, q * .0095, .004), (.3, q, .2), .0044, .0044)
    # the ribbon and the flock
    fl = g.part("flock", tuple(BO), dict(kind="spin", axis=[0, round(-DU.y, 4), round(-DU.z, 4)], idle=.1, fire=.85, also=dict(kind="slide", by=[0, .022, .03], back=.3)))
    TURNS, LEN = 2.2, .4

    def hel(t):
        a = 1.2 + t * TURNS * 2 * PI
        r = .028 + .078 * t ** .9
        return Vector((r * cos(a), .0 + LEN * t, r * sin(a)))
    with aim(fl, (0, 0, 0), DU):
        K = 60
        path = [hel(i / K) for i in range(K + 1)]
        wide = keys((0, .012), (.2, .034), (.8, .05), (1, .012))
        for j in range(5):  # the colors of the sky run along it
            i0, i1 = j * 12, (j + 1) * 12
            strap(fl, path[i0:i1 + 1], (lambda u, i0=i0: wide((i0 + u * 12) / K)), .003, BAND[j], side=Y, k=4, sq=1)
        for q in (-1, 1):
            fl.tube([p + Y * q * wide(i / K) * .36 for i, p in enumerate(path) if i % 2 == 0], .0019, GILT, n=3)
        fl.lathe(0, 0, 0, [(.045, -.0065), (.03, -.002), (.0, .0)], ROOFS, n=16)
        ts = (.24, .335, .425, .51, .59, .67, .745, .815, .885, .95, 1.01)
        for i, t in enumerate(ts):
            p, q = hel(t), hel(t + .012)
            d = (q - p).normalized()
            rad = Vector((p.x, 0, p.z)).normalized()
            x = rad.cross(d).normalized()
            y = d.cross(x)
            sc = .8 + .5 * t
            e = p + rad * (.016 + .004 * (i % 3)) + Y * (.007, -.008, .002, .009, -.004)[i % 5]
            fl.rod(p, e, .003, GILT, 4)
            fl.stack.append(fl.stack[-1] @ Matrix.Translation(e) @ Matrix((x, y, d)).transposed().to_4x4())
            starling(fl, sc, 0, n=7, up=(.2, .05, .3, .12)[i % 4])
            fl.stack.pop()
    # right hand: speckled plumage, row upon row of small feathers
    for j in range(5):
        t = j / 4
        y = -.03 - .074 * t
        zc = -.0465 - .0185 * t
        rx, rz = .0185, .0262
        with b.at(0, y, zc, rx=.22):
            for i in range(10):
                a = 2 * PI * (i + .5 * (j % 2)) / 10
                c, s = cos(a), sin(a)
                v = Vector((rx * c, 0, rz * s))
                tn = Vector((-rx * s, 0, rz * c)).normalized() * .0078
                o = Vector((c, 0, s))
                P = [v * .96 + tn + Y * .012, v * .96 - tn + Y * .012, v * 1.05 - tn * .95 - Y * .004, v * 1.07 - Y * .0125, v * 1.05 + tn * .95 - Y * .004]
                solid(b, [tuple(p) for p in P] + [tuple(p - o * .004) for p in P], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(k, (k + 1) % 5, 5 + (k + 1) % 5, 5 + k) for k in range(5)], OILG if (i + j) % 2 else OILV, 30)
                spot(b, v * 1.075 - Y * .0075, o, .0048, .0062, along=Y)
    with b.at(0, -.131, -.0715, rx=.22):
        b.lathe(0, 0, 0, [(0, -.011), (.015, -.0105), (.0235, -.005), (.0245, .003), (.021, .01)], GILT, n=16)
    trigger(b, .012, -.006, BEAKY, GILT, z1=.07, low=-.058)
    # a beak and two eyes at the front end: the frame is a starling too
    for q in (-1, 1):
        with aim(b, (0, .0215 + q * .0022, .234), (0, .036 + q * .005, .275)):
            b.lathe(0, 0, 0, [(.0082, -.006), (.0075, .004), (.004, .024), (0, .037)], BEAKY, n=8)
        b.ball(q * .0105, .021, .219, .0052, SPECK, sub=1)
        b.ball(q * .0133, .0216, .2205, .0033, EYEB, sub=1)
    for i in range(26):  # flecks down its sides
        q = 1 if i % 2 else -1
        z = -.085 + .0112 * i
        h = (.35, -.25, .75, -.6)[i // 2 % 4]
        cy = keys((0, .008), (.4, .0), (.65, -.008), (.8, -.007), (1, .012))((z + .095) / .3)
        w = keys((0, .018), (.18, .0225), (.55, .025), (.75, .0245), (.9, .0175), (1, .011))((z + .095) / .3)
        ht = keys((0, .021), (.18, .027), (.55, .022), (.75, .0195), (.9, .0145), (1, .01))((z + .095) / .3)
        spot(b, (q * w * cos(h) * 1.0, cy + ht * sin(h) * 1.0, z), (q * cos(h), sin(h), 0), .0055, .0085)
    # the key that winds the flock
    b.lathe(0, .008, -.118, [(0, 0), (.011, .0005), (.0145, .005), (.017, .018), (.018, .026)], GILT, n=14, axis="z")
    k = g.part("key", (0, .008, -.118), dict(kind="spin", axis="z", idle=.12, fire=1.5))
    with k.at(rx=-PI / 2):
        key(k, .03, .017, .005)
    # the bird that flies out, and its left wing
    x = g.loose("x_bird")
    with x.at(0, 0, .01, s=6.2):
        x.lathe(0, 0, 0, [(.0132, .002), (.0125, .013), (.0092, .0205), (.0104, .027), (.009, .034), (.0035, .039)], OILV, n=10, axis="z", soft=80)
        x.lathe(0, 0, 0, [(0, -.038), (.0055, -.031), (.0112, -.014), (.0132, .002)], OILG, n=10, axis="z", soft=80)
        for q in (-1, 1):
            x.rod((0, q * .001, .036), (0, q * .0028 - .0005, .056), .0036, BEAKY, 5, r2=.0005)
            x.ball(q * .0088, .0035, .0295, .0024, SPECK, sub=1)
            x.ball(q * .0098, .0036, .0302, .0015, EYEB, sub=1)
        x.prism([(-.004, -.026), (.004, -.026), (.012, -.058), (.0035, -.052), (0, -.0495), (-.0035, -.052), (-.012, -.058)], .0024, OILG, y=-.001, axis="y", bev=0)
        for i in range(22):
            a, z = i * 2.4, .012 - .036 * (i / 21)
            r = .0128 if z > -.008 else .0128 - (-.008 - z) * .32
            c, s = cos(a), sin(a)
            with x.at(r * c, r * s, z, rz=a):
                x.box(0, -.0016, 0, .0012, .0032, .0042, SPECK, bev=0)
        with x.at(0, .012, -.004):
            key(x, .0075, .0043, .0014)
    w = g.loose("x_wing")
    # the blade that goes out with them: a ring of open beaks round an evening sky
    q = g.loose("x_blade")
    q.lathe(0, 0, 0, [(0, -.011), (.125, -.008), (.14, 0), (.125, .008), (.11, .009)], OILV, n=20, soft=40)
    q.lathe(0, 0, 0, [(.11, .009), (.075, .0115)], BAND[1], n=20)
    q.lathe(0, 0, 0, [(.075, .0115), (.04, .0135), (0, .014)], BAND[0], n=16)
    for i in range(9):
        a = 2 * PI * i / 9
        with q.at(.14 * cos(a), 0, .14 * sin(a), ry=-a):
            q.ball(.004, 0, 0, .0225, OILG if i % 2 else OILV, sub=1, s=(1.05, .75, 1.2))
            for k in (-1, 1):
                q.rod((.014, 0, .008 + k * .005), (.056, 0, .037 + k * .011), .0115, BEAKY, 4, r2=.0008)
            spot(q, (.009, .0168, .006), Y, .009, .009)
    birdwing(w, OILV, SPECK, tip=OILG, pts=[(.035, -.115), (.075, -.112), (.115, -.108), (.158, -.104), (.205, -.1), (.245, -.09)])


# ================================================================ Pigeon Loft: a round white pigeon house on a post, two doors side by side, and a belt of red message tubes
LIME = M("f4f1e6", .55, 0, vary=.05, scale=14, edge="ffffff", wear=.15)
LIMED = M("dcd8cb", .6, 0, vary=.04, edge="ffffff", wear=.1)
SLATE = [M(c, .42, .12, vary=.06, edge=e, wear=.25) for c, e in (("5f7f9e", "a9c9e4"), ("7393b0", "bcd8ee"), ("4d6a88", "93b4d2"))]
DOVEB = M("3f6f96", .34, .12, edge="9cc8e8", vary=.05)
SHELLR = M("dc3f35", .34, .04, edge="ff9f90")
PGRAY, PGRAYL, PDARK = M("8fa0b2", .45, .05, edge="c9d6e2", wear=.12), M("c3ced8", .45, .03, edge="eef4f8", wear=.12), M("3b4250", .45, .05, edge="7a8494", wear=.1)
PNECK, PROSE = M("3f8f78", .2, .5, edge="8fe8c4", wear=.1), M("a86a9e", .22, .45, edge="e8a8dc", wear=.1)
PINKF = M("ee7f78", .5, 0, edge="ffc0b8", wear=.1)
STRAW = M("e4bb58", .8, 0, vary=.2, scale=40, edge="ffe9a8")
AMBER = M("ff9a2c", .2, 0, wear=0)


def phead(m, n=9, neck=True, white=False):
    """Head of a pigeon that looks along Z, the root of its neck at 0,0,0"""
    if neck:
        m.lathe(0, 0, 0, [(.0165, -.006), (.0152, .006), (.0122, .0145)], LIME if white else PROSE, n=n, soft=80)
        m.lathe(0, 0, 0, [(.0122, .0145), (.0108, .0225), (.0108, .028)], LIME if white else PNECK, n=n, soft=80)
    m.ball(0, .032, .0035, .0128, LIME if white else PGRAY, sub=2 if n > 8 else 1, s=(.92, .95, 1.12))
    m.lathe(0, .0305, .0145, [(.0042, 0), (.003, .006), (.0026, .0105), (0, .0135)], PDARK if not white else PINKF, n=6, axis="z")
    m.ball(0, .0335, .0175, .0032, LIME, sub=0, s=(1.15, .8, 1.1))
    for k in (-1, 1):
        m.ball(k * .0106, .034, .0065, .0036, AMBER, sub=1 if n > 9 else 0)
        m.ball(k * .0124, .0341, .0068, .0021, EYEB, sub=0)


def pbody(m, n=10, white=False, fan=False, wings=True):
    """Body along Z, breast ahead"""
    a, b2 = (LIME, LIME) if white else (PGRAYL, PGRAY)
    m.lathe(0, 0, 0, [(0, -.042), (.008, -.037), (.0185, -.02), (.0245, .0), (.0245, .015)], a, n=n, axis="z", soft=80)
    m.lathe(0, 0, 0, [(.0245, .015), (.0215, .027), (.0135, .037), (0, .042)], LIME if white else PROSE, n=n, axis="z", soft=80)
    if fan:  # a white fantail
        N = 9
        for i in range(N):
            q = PI * (.02 + .96 * i / (N - 1))
            d = Vector((cos(q), sin(q), 0))
            t = Vector((-sin(q), cos(q), 0))
            o = Vector((0, .002, -.03 - .001 * (i % 2)))
            c = [o + d * .008 - t * .003, o + d * .046 - t * .0092 - Z * .012, o + d * .055 - Z * .015, o + d * .046 + t * .0092 - Z * .012, o + d * .008 + t * .003]
            solid(m, [tuple(p) for p in c] + [tuple(p - Z * .002) for p in c], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(k, (k + 1) % 5, 5 + (k + 1) % 5, 5 + k) for k in range(5)], LIME if i % 2 else LIMED, 20)
    else:
        for k in (-1, 0, 1):
            strap(m, [(k * .004, .004 - abs(k) * .001, -.03), (k * .0075, .004 - abs(k) * .001, -.05), (k * .0115, .003 - abs(k) * .001, -.074)], keys((0, .009), (1, .0135)), .0032, b2, side=X, k=4, sq=1)
            strap(m, [(k * .0104, .0035 - abs(k) * .001, -.066), (k * .0118, .003 - abs(k) * .001, -.0755)], .0142, .0038, PDARK if not white else LIMED, side=X, k=4, sq=1)
    if wings:
        for k in (-1, 1):
            strap(m, curve([(k * .017, .01, .018), (k * .0255, .006, .002), (k * .0225, .008, -.022), (k * .0085, .0125, -.058)], 2), keys((0, .014), (.35, .031), (.7, .022), (1, .004)), .0065, LIME if white else PGRAY, side=Vector((k * .4, 1, 0)), k=6, sq=1)
            if not white:
                for z, x in ((-.012, .0268), (-.024, .0252)):
                    m.rod((k * x, -.002, z + .003), (k * (x - .0055), .019, z - .003), .0026, PDARK, 4)


def peeker(m, white=False):
    """Only what a hole shows of a pigeon: breast, neck, head"""
    c, k, h = (LIME, LIME, LIME) if white else (PROSE, PNECK, PGRAY)
    m.lathe(0, 0, 0, [(.0165, -.006), (.0155, .006), (.0115, .015)], c, n=7, soft=80)
    m.lathe(0, 0, 0, [(.0115, .015), (.0105, .027)], k, n=7, soft=80)
    m.ball(0, .032, .003, .0132, h, sub=1, s=(.92, .95, 1.1))
    m.rod((0, .031, .013), (0, .0285, .0265), .0042, PINKF if white else PDARK, 5, r2=.0008)
    for q in (-1, 1):
        spot(m, (q * .0122, .0345, .0068), (q, .15, .35), .0072, .0072, mat=AMBER)
        spot(m, (q * .0126, .0346, .0071), (q, .15, .35), .0044, .0044, mat=EYEB)


def pigeonhole(m, w, h, i):
    """A dark arch with a raised white frame and a slate ledge. The wall is at z 0"""
    N = 7
    o = [(w * 1.0, 0)] + [(w * cos(PI * k / N), h - w + w * sin(PI * k / N)) for k in range(N + 1)] + [(-w, 0)]
    e = w + .005
    f = [(e, -.001)] + [(e * cos(PI * k / N), h - w + e * sin(PI * k / N)) for k in range(N + 1)] + [(-e, -.001)]
    n = len(o)
    v = [(x, y, -.006) for x, y in f] + [(x, y, .0052) for x, y in f] + [(x, y, .0052) for x, y in o] + [(x, y, -.001) for x, y in o]
    fs = [tuple(a + b for a in t) for b in range(n - 1) for t in ((0, 1, n + 1, n), (n, n + 1, 2 * n + 1, 2 * n), (2 * n, 2 * n + 1, 3 * n + 1, 3 * n))]
    m.faces(v, fs, LIMED, soft=35)
    m.faces([(x, y, .0008) for x, y in o], [tuple(range(n))], HOLE)
    m.box(0, -.0065, .009, w * 2 + .015, .006, .022, SLATE[i % 3], bev=0)


def arch(w, h, n=6):
    """A round-topped opening, foot in the middle at 0,0"""
    return [(-w, 0), (w, 0)] + [(w * cos(PI * i / n), h - w + w * sin(PI * i / n)) for i in range(n + 1)]


TZ, TR = .125, .088


@fused("flock+scattergun", muzzle=[[.036, .075, .29], [-.036, .075, .29]], L=dict(p=[0, -.082, .125], n=[-.98, .06, -.1], d=[-.12, .05, 1]), junk=[[.0, .028, -.03], [.03, -.012, .03], [-.03, -.012, .03]], mag=[.07, .24, .14], off=[.2, .2, .1], act=[.05, .2, .04], item=["x_bird", .4],
       load=[-.04, -.36, .36, .3, .12, 0], flash=dict(kind="fan", col="#fff2d8", size=.42), fx=[dict(kind="smoke", at=[0, .08, .26], when="fire", col="#f4f1e6", n=2), dict(kind="glow", at=[0, .23, .12], when="reload", col="#ffd890", n=4)])
def pigeon_loft(g):
    """A whitewashed pigeon house with a slate cap that lifts on a hinge. Its two front doors fall open together and make the landing boards."""
    b = g.body

    def frame(t):
        loft(t, [(0, .012, -.02, .0205, .03), (0, -.045, -.035, .0165, .024), (0, -.095, -.05, .016, .0225), (0, -.132, -.063, .0195, .026)], DOVEB, n=12, p=2.2)
        loft(t, [(0, .014, -.075, .015, .017), (0, .008, -.03, .0215, .026), (0, -.006, .02, .0215, .022), (0, -.012, .08, .024, .018), (0, -.012, .125, .034, .018)], DOVEB, n=14, p=2.2)
        t.lathe(0, 0, TZ, [(.0, -.05), (.021, -.05), (.025, -.034), (.042, -.018), (.066, -.006), (.076, .002), (.0, .003)], DOVEB, n=24)
        # a scroll under the bracket
        t.tube(curve([(0, -.018, .03), (0, -.03, .052), (0, -.048, .085), (0, -.05, .108)], 3), .0095, DOVEB, n=8)
    cast(b, DOVEB, frame, voxel=.0045, tris=760)
    # the post, turned and painted, for the left hand
    b.lathe(0, 0, TZ, [(0, -.158), (.011, -.157), (.02, -.15), (.0225, -.142), (.02, -.134), (.0195, -.13), (.0215, -.112), (.0235, -.085), (.022, -.06), (.019, -.05), (.0265, -.042), (.0245, -.036)], LIME, n=14)
    for y, r in ((-.142, .0225), (-.0475, .0235)):
        b.lathe(0, y, TZ, [(r - .001, -.0042), (r + .0022, -.002), (r + .0022, .002), (r - .001, .0042)], SHELLR, n=14)
    # walls: a skirt, the round tower, a string course, a cornice
    b.lathe(0, 0, TZ, [(.074, .0), (.0915, .001), (.0935, .008), (.0885, .012), (.0885, .036), (.0985, .039), (.0975, .0455), (TR, .048), (TR, .113), (TR + .0062, .117), (TR + .0058, .123), (TR, .126), (TR, .176), (TR + .0105, .186), (TR + .0105, .193), (TR - .006, .194), (TR - .008, .188)], LIME, n=24)
    # the belt of message tubes round the skirt
    b.lathe(0, 0, TZ, [(.0888, .0185), (.0905, .0195), (.0905, .0275), (.0888, .0285)], DOVEB, n=24)
    for i in range(14):
        a = PI / 2 + 2 * PI * (i + .5) / 14
        x, z = .0945 * cos(a), TZ + .0945 * sin(a)
        b.lathe(x, .0115, z, [(0, 0), (.0072, .0), (.0072, .0185)], SHELLR, n=6)
        b.lathe(x, .0115, z, [(.0079, .0165), (.0079, .0235), (0, .0262)], GILT, n=6)

    def at_wall(m, a, y, r=TR):
        return m.at(r * sin(a), y, TZ + r * cos(a), ry=a)
    # pigeon holes: an upper row all round, a lower row on the sides and the back
    holes = [(2 * PI * i / 9, .13, .0135, .036) for i in range(9)] + [(a, .055, .0155, .045) for a in (1.28, 1.92, 2.56, 3.72, 4.36, 5.0)]
    for i, (a, y, w, h) in enumerate(holes):
        with at_wall(b, a, y):
            pigeonhole(b, w, h, i)
    # who is at home: heads in the holes, two of them come out to look
    for j, (i, tn, out) in enumerate(((1, .3, .0), (5, -.2, .002), (7, .5, .0), (10, -.3, .0), (13, .3, .002))):
        a, y, w, h = holes[i]
        with at_wall(b, a, y - .003, TR - .004 + out):
            with b.at(0, 0, 0, ry=tn, s=.92):
                peeker(b, j == 2)
    for j, (i, w0) in enumerate(((8, False), (9, True))):
        a, y, w, h = holes[i]
        p = g.part("peek%d" % j, ((TR - .006) * sin(a), y - .003, TZ + (TR - .006) * cos(a)), dict(kind="slide", by=[round(.014 * sin(a), 4), 0, round(.014 * cos(a), 4)], back=.6, also=dict(kind="tick", axis="y", angle=.4, time=(1.2, .8)[j])))
        with p.at(ry=a, s=.95):
            peeker(p, w0)
    # the two doorways, brass framed like muzzles
    for s in (-1, 1):
        dx = s * .036
        with b.at(dx, .05, TZ + .0855):
            b.prism(arch(.0305, .064, 9), .022, LIME, z=-.006, axis="z", bev=0)
            b.prism(arch(.0275, .0595, 9), .0225, GILT, y=.0015, z=-.0045, axis="z", bev=0)
            b.prism(arch(.0235, .0545, 9), .023, HOLE, y=.003, z=-.0042, axis="z", bev=0)
        d = g.part("door%d" % (0 if s < 0 else 1), (dx, .0525, TZ + .0955), dict(kind="open", axis="x", angle=1.5, when="fire"))
        d.prism(arch(.0225, .0515, 8), .0045, DOVEB, z=.0024, axis="z", bev=0)
        for q in (-1, 1):
            d.box(q * .0078, .006, .0052, .0014, .032, .001, SLATE[1], bev=0)
        d.box(0, .012, .0055, .036, .005, .0016, SLATE[1], bev=0)
        d.torus(0, .0335, .0072, .0048, .0013, GILT, n=8, k=3, axis="z")
        d.ball(0, .0385, .0058, .0026, GILT, sub=0)
        d.cyl(-.021, 0, .0015, .0032, .042, GILT, n=7, axis="x")
        # the one behind the door
        p = g.part("out%d" % (0 if s < 0 else 1), (dx, .058, TZ + .072), dict(kind="slide", by=[0, .002, .06], back=.4))
        with p.at(0, .012, -.026, s=.72):
            pbody(p, 8, wings=False)
            with p.at(0, .008, .024):
                peeker(p)
    # straw and two eggs inside, seen when the roof goes up
    b.lathe(0, 0, TZ, [(TR - .006, .19), (.06, .181), (.03, .176), (0, .176)], STRAW, n=12)
    for x, z in ((-.018, .01), (.02, -.008)):
        b.ball(x, .186, TZ + z, .0155, LIME, sub=1, s=(.9, .85, 1.15))
    # the slate cap
    rf = g.part("roof", (0, .1945, TZ + .092), dict(kind="open", axis="x", angle=.95, when="reload"))
    RZ = 0
    rf.at(0, 0, -.092)
    prof = [(.117, -.001), (.094, .02), (.07, .05), (.044, .088), (.018, .13), (.009, .148)]
    rf.lathe(0, 0, RZ, [(.0, .004), (.09, .002), (.112, -.006), (.118, -.0045)] + prof, SLATE[2], n=20, soft=60)
    C = [Vector(p[:2]) for p in curve([(r, y, 0) for r, y in prof], 4)]
    L = [0]
    for p, q in zip(C, C[1:]):
        L.append(L[-1] + (q - p).length)

    def onroof(u):
        u = max(0, min(1, u)) * L[-1]
        for i in range(len(L) - 1):
            if u <= L[i + 1]:
                return C[i].lerp(C[i + 1], (u - L[i]) / (L[i + 1] - L[i]))
        return C[-1]
    rows = ((-.02, .2, 18), (.155, .37, 15), (.325, .54, 12), (.495, .71, 10), (.665, .87, 7))
    for j, (u0, u1, n) in enumerate(rows):
        lo, hi = onroof(u0), onroof(u1)
        if j == 0:
            lo = Vector((.121, -.006))
        dn = (lo - hi).normalized()
        nrm = Vector((-dn.y, dn.x))
        if nrm.y < 0:
            nrm = -nrm
        lo = lo + nrm * .0055
        for i in range(n):
            a = 2 * PI * (i + .5 * (j % 2)) / n
            e = Vector((sin(a), 0, cos(a)))
            t = Vector((cos(a), 0, -sin(a)))
            w0, w1 = PI * lo.x / n * .97, PI * hi.x / n
            P = lambda q, u: e * q.x + Y * q.y + t * u + Z * RZ
            m1 = lo.lerp(hi, .3)
            pts = [P(hi, -w1), P(hi, w1), P(m1, w0), P(lo.lerp(hi, .06), w0 * .55), P(lo, 0), P(lo.lerp(hi, .06), -w0 * .55), P(m1, -w0)]
            dnv = (e * nrm.x + Y * nrm.y) * -.0045
            v = pts + [p + dnv for p in pts[2:]]
            rf.faces(v, [tuple(range(7))[::-1]] + [(k + 1, k, k + 5, k + 6) for k in range(2, 6)], SLATE[(i * 3 + j * 2 + i // 3) % 3], soft=15)
    rf.lathe(0, 0, RZ, [(.0165, .126), (.0175, .132), (.012, .142), (.0085, .15), (.0125, .156), (.0125, .162), (.006, .168), (.0055, .173), (0, .174)], GILT, n=14)
    rf.box(0, -.004, .086, .036, .007, .014, GILT, bev=.0015)
    # a white fantail on the very top
    fd = rf
    with rf.at(0, .172, 0):
        for s in (-1, 1):
            fd.rod((s * .006, -.003, .0), (s * .0075, .014, -.002), .002, PINKF, 5)
            for q in (-.4, .4):
                fd.rod((s * .006, -.001, 0), (s * .006 + .006 * sin(q), -.002, .0095), .0016, PINKF, 4)
        with fd.at(0, .0325, .0, rx=-.35, s=.88):
            pbody(fd, 10, white=True, fan=True)
        with fd.at(0, .046, .021, rx=-.15, s=.88):
            phead(fd, 9, white=True)
    # hinge of the roof and the ladder that the keeper climbs
    b.cyl(-.022, .1935, TZ + .0935, .005, .044, GILT, n=8, axis="x")
    A, E = Vector((0, .026, -.052)), Vector((0, .172, TZ - .1005))
    for s in (-1, 1):
        b.rod(A + X * s * .0165, E + X * s * .0125, .0036, PEEL, 6)
        b.ball(*(E + X * s * .0125), .005, PEEL, sub=1)
    for i in range(7):
        t = .1 + i * .135
        q = A.lerp(E, t)
        w = .0165 - .004 * t
        b.rod(q - X * (w + .003), q + X * (w + .003), .0026, PEEL, 5)
    # grip: white string lines and a pigeon's leg ring at the end
    for t in (.24, .36, .48, .6, .72, .84):
        y = -.02 - .11 * t
        zc = -.027 - .036 * t
        rx, rz = .0188 - .0025 * sin(t * PI), .0265 - .0035 * sin(t * PI)
        with b.at(0, y, zc, rx=.3):
            b.tube([(rx * cos(q), 0, rz * sin(q)) for q in [2 * PI * i / 12 for i in range(12)]], .0017, LIME, n=3, closed=True)
    with b.at(0, -.13, -.0625, rx=.3):
        b.lathe(0, 0, 0, [(0, -.0135), (.0145, -.0125), (.0215, -.007), (.0225, -.001)], LIME, n=16)
        b.lathe(0, 0, 0, [(.0225, -.002), (.0255, 0), (.0255, .006), (.0225, .008)], SHELLR, n=14)
    # two triggers, one for each door
    for z in (.018, .034):
        side_loft(b, line([(z, -.012), (z - .003, -.026), (z + .001, -.036), (z + .007, -.043)], 2), oval(.0038, .0034, 6), GILT)
    side_loft(b, line([(.075, -.028), (.073, -.045), (.055, -.06), (.02, -.06), (-.012, -.054), (-.024, -.046)], 2), oval(.0058, .003, 6), GILT)
    # the end of the frame: a gilt button
    b.lathe(0, .0145, -.074, [(0, -.017), (.008, -.0155), (.0125, -.01), (.0135, -.003), (.0155, .002)], GILT, n=12, axis="z")
    # the pigeon that flies out with a letter on its leg
    x = g.loose("x_bird")
    with x.at(0, 0, -.01, s=3.7):
        pbody(x, 10, wings=False)
        with x.at(0, .004, .03, rx=.75):
            phead(x, 10)
        for s in (-1, 1):
            x.rod((s * .008, -.021, -.012), (s * .0085, -.026, -.036), .003, PINKF, 5)
            for q in (-.5, .5):
                x.rod((s * .0085, -.026, -.035), (s * .0085 + .008 * q, -.0265, -.048), .0022, PINKF, 3)
        x.cyl(.0085, -.0265, -.03, .0052, .016, SHELLR, n=8, axis="z")
        x.cyl(.0085, -.0265, -.0145, .0056, .004, GILT, n=8, axis="z")
        with x.at(0, .0235, -.004):
            key(x, .0125, .0072, .0024)
    w = g.loose("x_wing")
    birdwing(w, PGRAY, PDARK, bars=2, edge=PGRAYL, pts=[(.035, -.115), (.075, -.122), (.115, -.12), (.155, -.108), (.195, -.088), (.228, -.055)])


# ================================================================ Ravens: a raven of black tar in what is left of a castle window, with a silver ring in its beak
TARG = M("171b26", .1, .1, edge="6f8fc4", wear=.12, vary=.03)
RVN = M("2f3c5c", .3, .28, edge="8fb0ea", wear=.22, vary=.08, scale=16)
RVN2 = M("46427a", .3, .28, edge="b4a8f0", wear=.22, vary=.08, scale=16)
STONE = [M(c, .8, 0, vary=.12, scale=22, edge=e, wear=.3) for c, e in (("b9b2a2", "e8e2d2"), ("a8a294", "dcd5c6"), ("c7c0ae", "f0ead8"))]
VELV = M("9c1f38", .75, 0, vary=.08, edge="e0607c", wear=.2)
BEAKR = M("2f3543", .2, .35, edge="93a6c6", wear=.3)
RUBY = M("e0213f", .08, .1, glow=.25, wear=0)
IRIS = M("f2c14a", .15, .1, glow=.25, wear=0)


def rfeather(m, a, b, w, mat, out, th=.0035, drop=0):
    """A long flat feather with a ridge, from a to b, its face turned to out"""
    a, b, out = Vector(a), Vector(b), Vector(out).normalized()
    d = b - a
    s = d.cross(out).normalized()
    o = s.cross(d).normalized()
    if o.dot(out) < 0:
        o = -o
    st = ((0, .55), (.3, .95), (.7, 1.), (.9, .62), (1, 0))
    v, n = [], len(st)
    for t, k in st:
        bow = o * (.12 * d.length * t * (1 - t))
        c = a + d * t + bow
        v += [c - s * w * k / 2, c + o * th, c + s * w * k / 2]
    f = []
    for i in range(n - 1):
        for j in range(2):
            f.append((i * 3 + j, i * 3 + j + 1, i * 3 + 4 + j, i * 3 + 3 + j))
    m.faces(v + [p - o * .0012 for p in v], f + [tuple(q + 3 * n for q in g[::-1]) for g in f], mat, soft=25) if (v[1] - v[0]).cross(v[3] - v[0]).dot(o) > 0 else m.faces(v + [p - o * .0012 for p in v], [g[::-1] for g in f] + [tuple(q + 3 * n for q in g) for g in f], mat, soft=25)


def drip(m, p, L, r, n=7):
    """A run of tar with a drop at its end"""
    m.lathe(p[0], p[1], p[2], [(0, -L - r * 1.5), (r * .75, -L - r * 1.1), (r, -L - r * .2), (r * .75, -L + r * .8), (r * .36, -L + r * 2.4), (r * .42, -L * .3), (r * .95, .002)], TARG, n=n, soft=80)


def raven_head(m, n=12, sub=2, ring_=True):
    """Neck at 0,0,0, looks along Z"""
    m.lathe(0, -.03, -.012, [(.036, 0), (.0375, .014), (.034, .032), (.028, .046)], RVN, n=n, soft=80)
    m.ball(0, .026, .012, .0325, RVN, sub=sub, s=(.93, .9, 1.2))
    # the beak, deep and bent at its end
    side_loft(m, line([(.036, .0315), (.06, .0335), (.085, .031), (.107, .0225), (.116, .0135)], 2), oval(1, 1, 8, 2.2), BEAKR, size=lambda t: (.0152 * (1 - t ** 1.8 * .85), .0135 * (1 - t ** 2.2 * .8)))
    side_loft(m, line([(.034, .0135), (.06, .0125), (.085, .0125), (.1, .0145)], 2), oval(1, 1, 8, 2.2), BEAKR, size=lambda t: (.0125 * (1 - t * .72), .0062 * (1 - t * .65)))
    for k in (-1, 1):
        # bristles over the root of the beak, a brow, the eye
        for i in range(3):
            rfeather(m, (k * (.006 + .004 * i), .046 - .006 * i, .032 - .002 * i), (k * (.006 + .0045 * i), .0415 - .0065 * i, .0675 - .006 * i), .0085, RVN2 if i == 1 else RVN, (k * (.3 + i * .4), 1, 0), .002)
        m.ball(k * .0258, .0315, .0255, .0078, IRIS, sub=1, s=(.6, 1, 1))
        m.ball(k * .0288, .0316, .0268, .005, EYEB, sub=1, s=(.6, 1, 1))
        spot(m, (k * .0322, .034, .029), (k, .2, .2), .0028, .0028, mat=LIME)
        strap(m, [(k * .019, .0465, .04), (k * .0275, .0415, .029), (k * .0275, .04, .012)], keys((0, .003), (.5, .008), (1, .003)), .005, RVN, side=Y, k=4, sq=1)
    if ring_:
        m.lathe(0, -.0195, .1, [(.0285, -.0045), (.0345, -.0045), (.0365, 0), (.0345, .0045), (.0285, .0045), (.027, 0), (.0285, -.0045)], SILVER, n=22, axis="z")
        for i in range(8):
            a = -PI / 2 + (i - 3.5 + (.6 if i > 3 else -.6)) * .32
            m.box(.0362 * cos(a), -.0195 + .0362 * sin(a) - .001, .1, .0024, .002, .0052, STEEL_D, bev=0, rz=a)
        with aim(m, (0, -.053, .1), (0, -.07, .1)):
            m.lathe(0, 0, 0, [(.0065, 0), (.0098, .003), (.0092, .0065)], SILVER, n=10)
            m.lathe(0, 0, 0, [(.0088, .005), (.0074, .0095), (.0042, .012), (0, .012)], RUBY, n=8, soft=10)


@fused("flock+tarpot", muzzle=[0, .19, .29], L=dict(p=[0, -.052, .13]), load=[-.04, -.37, .38, .22, .1, 0], junk=[[.03, -.005, -.03], [-.03, -.005, -.03], [0, .03, -.082]], mag=[.07, .13, .2], off=[.17, .1, .14],
       flash=dict(kind="spit", col="#5f79b8", size=.5), fx=[dict(kind="drip", at=[.058, -.03, .02], when="always", col="#141824", n=2), dict(kind="drip", at=[0, -.03, .25], when="fire", col="#141824", n=4), dict(kind="smoke", at=[0, .19, .28], when="fire", col="#3a4460", n=2)])
def ravens(g):
    """The raven sits on the sill of a broken castle window. Its wings hang round it like a cloak and run into the tar on the stone. It lifts them when a bird goes out."""
    b = g.body
    import random
    rnd = random.Random(4)
    # sill and corbel, one stone carved for the hand, and the grip
    def base(t):
        t.box(0, -.022, .085, .088, .026, .335, STONE[0], bev=.006)
        loft(t, [(0, -.028, -.06, .022, .02), (0, -.034, .0, .026, .022), (0, -.042, .06, .028, .026), (0, -.048, .13, .03, .026), (0, -.036, .2, .03, .02), (0, -.022, .24, .026, .012)], STONE[0], n=14, p=2.4)
        for z, w in ((.035, .064), (.215, .07)):
            t.box(0, -.037, z, w, .024, .018, STONE[0], bev=.005)
    cast(b, STONE[0], base, voxel=.0045, smooth=4, tris=900)
    # the arch: dressed blocks, each a little out of line
    BW, BD = .042, .05

    def block(p0, p1, n0, n1, mt, w=BW, d=BD, ch=.0075, jag=0.):
        p0, p1 = Vector((0, *p0)), Vector((0, *p1))
        n0, n1 = Vector((0, *n0)).normalized(), Vector((0, *n1)).normalized()
        t = (p1 - p0).normalized() * .0003
        dx, dn = rnd.uniform(-.0014, .0014), rnd.uniform(-.0014, .0014)
        sec = [(-d / 2 + ch, -w / 2), (d / 2 - ch, -w / 2), (d / 2, -w / 2 + ch), (d / 2, w / 2 - ch), (d / 2 - ch, w / 2), (-d / 2 + ch, w / 2), (-d / 2, w / 2 - ch), (-d / 2, -w / 2 + ch)]
        r0 = [p0 + t + X * (x + dx) + n0 * (u + dn) for x, u in sec]
        r1 = [p1 - t + X * (x + dx) + n1 * (u + dn) + (t * 3300 * jag * rnd.uniform(-.009, .012) if jag else Vector()) for x, u in sec]
        k = len(sec)
        if jag:
            r1.append(sum(r1, Vector()) / k + t * 27)
            caps = [(k + i, k + (i + 1) % k, 2 * k) for i in range(k)]
        else:
            caps = [tuple(range(k, 2 * k))]
        solid(b, [tuple(v) for v in r0 + r1], [tuple(range(k))] + caps + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], mt, 18)
    zj = -.052
    b.box(0, .003, zj, .062, .012, .054, STONE[2], bev=.003)
    ys = (.0145, .052, .084, .125)
    for i, (a, c) in enumerate(zip(ys, ys[1:])):
        block((a, zj), (c, zj), (0, -1), (0, -1), STONE[(i * 2 + 1) % 3])
    b.box(0, .1255, zj, .06, .009, .052, STONE[2], bev=.0025)
    R0, cy = .222, .135

    def onarc(cz, deg):
        q = math.radians(deg)
        return (cy + R0 * sin(q), cz + R0 * cos(q)), (sin(q), cos(q))
    cz1 = zj + R0
    A = [180 - 65.5 * i / 5 for i in range(6)]
    for i, (u, v) in enumerate(zip(A, A[1:])):
        (p0, n0), (p1, n1) = onarc(cz1, u), onarc(cz1, v)
        block(p0, p1, n0, n1, STONE[(i * 2) % 3])
    apex = onarc(cz1, A[-1])[0]
    cz2 = apex[1] - R0 * cos(math.radians(65.5))
    B = (65.5, 55, 43)
    for i, (u, v) in enumerate(zip(B, B[1:])):
        (p0, n0), (p1, n1) = onarc(cz2, u), onarc(cz2, v)
        block(p0, p1, n0, n1, STONE[(i * 2 + 1) % 3], jag=1. if i == 1 else 0)
    # the keystone stands proud
    with b.at(0, apex[0] - .004, apex[1]):
        b.prism([(-.0135, -.027), (.0135, -.027), (.0195, .024), (.011, .031), (-.011, .031), (-.0195, .024)], .06, STONE[2], axis="x", bev=.003)
        for s in (-1, 1):
            b.lathe(s * .0305, .003, 0, [(.0105, -.002), (.0105, .0015), (.006, .003), (.005, .001), (0, .001)] if s > 0 else [(0, -.001), (.005, -.001), (.006, -.003), (.0105, -.0015), (.0105, .002)], STONE[1], n=10, axis="x")
    # a cusp on the inside of the arch
    (p0, n0) = onarc(cz1, 148)
    q = Vector((0, *p0)) - Vector((0, *n0)) * (BW / 2 - .002)
    t1 = Vector((0, n0[1], -n0[0]))
    pts = [q + t1 * .03, q + t1 * .012 - Vector((0, *n0)) * .012, q - Vector((0, *n0)) * .026, q - t1 * .012 - Vector((0, *n0)) * .012, q - t1 * .03]
    b.prism([(p.z, p.y) for p in pts], .02, STONE[2], axis="x", bev=.002)
    # stump of the front jamb
    block((.004, .222), (.034, .222), (0, 1), (0, 1), STONE[1])
    block((.035, .222), (.052, .222), (0, 1), (0, 1), STONE[2], jag=.8)

    # tar over the sill
    def tar(t):
        for x, z, r in ((0, .1, .034), (.018, .04, .03), (-.02, .05, .03), (.012, .155, .03), (-.014, .16, .028), (0, .0, .022), (0, .19, .018)):
            t.ball(x, .003, z, r, TARG, sub=2, s=(1, .2, 1.15))
        for s, z, L in ((1, .148, .034), (1, .098, .05), (-1, .118, .044), (-1, .165, .026), (1, .008, .03), (-1, .058, .03), (1, .18, .018)):
            t.tube(curve([(s * .02, .005, z), (s * .04, .005, z), (s * .0465, -.003, z), (s * .0465, -.003 - L, z)], 3), .0068, TARG, n=7, r2=.0048)
            t.ball(s * .0465, -.004 - L, z, .0068, TARG, sub=1, s=(.85, 1.3, 1))
    cast(b, TARG, tar, voxel=.004, smooth=3, tris=780)
    # the bird
    loft(b, [(0, .05, .005, .02, .016), (0, .066, .03, .04, .032), (0, .1, .068, .052, .046), (0, .14, .108, .053, .05), (0, .178, .143, .044, .043), (0, .206, .168, .036, .034)], RVN, n=16, p=2, step=3, soft=80)
    for s in (-1, 1):  # legs and claws
        b.rod((s * .02, .065, .1), (s * .022, .02, .112), .0125, RVN, 7, r2=.0055)
        b.rod((s * .022, .022, .112), (s * .022, .008, .116), .0045, BEAKR, 6)
        for q in (-.45, .05, .55):
            b.tube([(s * .022, .011, .115), (s * .022 + .018 * sin(q), .0145, .115 + .02 * cos(q)), (s * .022 + .03 * sin(q), .0065, .115 + .034 * cos(q))], .0038, BEAKR, n=5, r2=.0014)
    # the shaggy throat and breast
    for j in range(5):
        n = (5, 6, 7, 6, 5)[j]
        for i in range(n):
            a = (i - (n - 1) / 2) * .4
            c = Vector((0, .204 - .029 * j, .166 - .017 * j))
            r = (.034, .043, .05, .052, .05)[j]
            nrm = Vector((sin(a), -.28 * cos(a), cos(a) * .96))
            p = c + Vector((sin(a) * r * .98, -.12 * r, cos(a) * r * .99))
            rfeather(b, p + Vector((0, .012, -.003)), p + Vector((sin(a) * .008, -.034, .006 + .006 * (j < 2))), .018, (RVN2, RVN, RVN)[(i + j) % 3], nrm, .0032)
    # back feathers and tail
    for j in range(3):
        for i in range(4):
            a = (i - 1.5) * .5
            c = Vector((0, .196 - .036 * j, .157 - .036 * j))
            r = (.041, .049, .05)[j]
            d = Vector((sin(a), .72 * cos(a), -.7 * cos(a)))
            p = c + d * r
            rfeather(b, p, p + Vector((sin(a) * .004, -.034, -.034)) - d * .003, .024, RVN2 if (i + j) % 2 else RVN, d, .003)
    for i in range(5):
        k = i - 2
        rfeather(b, (k * .007, .062, .012), (k * .0135, .0135 + abs(k) * .003, -.026 + abs(k) * .006), .019, RVN2 if i % 2 else RVN, (k * .15, .6, -.8), .003)
    # wings like a cloak, the longest feathers end in tar
    for s in (-1, 1):
        w = g.part("wing%d" % (0 if s < 0 else 1), (s * .036, .186, .128), dict(kind="swing", axis="z", angle=s * .62, time=.34, also=dict(kind="lag", axis="z", angle=.05)))
        o = Vector((s * .036, .186, .128))

        def P(x, y, z):
            return Vector((s * x, y, z)) - o
        out = (s, .25, .1)
        # long ones
        for i in range(7):
            t = i / 6
            a = P(.052 + .004 * sin(t * PI), .128 - .012 * t, .118 - .062 * t)
            e = P(.0635 - .008 * t, -.03 + .03 * t ** 1.5, .098 - .112 * t)
            rfeather(w, a, e, .026, RVN2 if i % 2 else RVN, (s, .1, .05 - .3 * t), .0036)
            if i in (0, 2, 4):
                L = (.022, 0, .03, 0, .018)[i]
                drip(w, tuple(e + Vector((0, .01, .001))), L, .0058, 6)
        for i in range(6):
            t = i / 5
            a = P(.052, .165 - .022 * t, .138 - .07 * t)
            e = P(.0665 - .006 * t, .072 - .004 * t, .124 - .088 * t)
            rfeather(w, a, e, .027, RVN if i % 2 else RVN2, (s, .2, .1 - .25 * t), .004)
        for i in range(4):
            t = i / 3
            a = P(.043, .196 - .012 * t, .142 - .05 * t)
            e = P(.0635, .134 - .006 * t, .144 - .076 * t)
            rfeather(w, a, e, .029, RVN2 if i % 2 else RVN, (s, .45, .15 - .2 * t), .0045)
        strap(w, [P(.036, .2, .148), P(.05, .176, .142), P(.0605, .13, .13), P(.0625, .07, .113), P(.0615, .02, .1)], keys((0, .02), (.3, .026), (1, .006)), .013, TARG, side=Z, k=8, sq=.8)
    h = g.part("head", (0, .214, .164), dict(kind="swing", axis="x", angle=-.3, time=.22, also=dict(kind="tick", axis="y", angle=.2, time=1.7)))
    with h.at(rx=.05, s=1.08):
        raven_head(h, 14)
    # the grip in red velvet with a silver cord
    def grip(t):
        loft(t, [(0, -.03, -.03, .021, .031), (0, -.066, -.04, .0168, .0235), (0, -.1, -.05, .0168, .023), (0, -.135, -.061, .019, .026)], VELV, n=12, p=2.2)
    cast(b, VELV, grip, voxel=.0045, tris=420)
    for ph in (0, PI):
        b.tube([(.0182 * cos(q + ph), -.045 - .084 * q / (6 * PI) + .29 * .025 * sin(q + ph), -.034 - .025 * q / (6 * PI) + .0252 * sin(q + ph)) for q in [2 * PI * j / 12 for j in range(37)]], .0021, SILVER, n=3)
    with b.at(0, -.1365, -.0625, rx=.29):
        b.lathe(0, 0, 0, [(0, -.017), (.0075, -.0155), (.0095, -.011), (.017, -.008), (.0225, -.002), (.0225, .003), (.0205, .006)], SILVER, n=14)
    with b.at(0, -.0405, -.034, rx=.29):
        sweep(b, [(.0215 * cos(q), 0, .0305 * sin(q)) for q in [2 * PI * j / 16 for j in range(17)]], oval(.0032, .0042, 4), SILVER)
    side_loft(b, line([(.012, -.056), (.009, -.068), (.012, -.078), (.019, -.085)], 2), oval(.0042, .0036, 6), SILVER)
    side_loft(b, line([(.052, -.064), (.05, -.084), (.034, -.099), (.005, -.1), (-.02, -.094), (-.03, -.088)], 2), oval(.0056, .003, 6), STEEL_D)
    # a red tassel at the back of the sill
    b.torus(0, -.012, -.086, .0075, .0021, SILVER, n=10, k=4, axis="z")
    t = g.part("tassel", (0, -.0185, -.086), dict(kind="lag", axis="x", angle=.6))
    t.tube([(0, 0, 0), (0, -.012, -.002), (0, -.024, 0)], .002, SILVER, n=5)
    t.lathe(0, -.062, 0, [(.0125, 0), (.0118, .008), (.0085, .024), (.0068, .03)], VELV, n=10)
    t.lathe(0, -.062, 0, [(.0, .002), (.0125, 0)], VELV, n=10)
    t.lathe(0, -.036, 0, [(.0072, 0), (.0088, .003), (.0088, .007), (.005, .0125), (0, .014)], SILVER, n=10)
    # the raven that flies out, and what it lets fall
    x = g.loose("x_bird")
    with x.at(0, 0, -.03, s=2.0):
        x.lathe(0, 0, 0, [(0, -.085), (.02, -.07), (.04, -.035), (.0475, .0), (.0455, .035), (.035, .062), (.028, .075)], RVN, n=10, axis="z", soft=80)
        with x.at(0, .0, .078, s=.98):
            raven_head(x, 9, 1, False)
        for i in range(5):
            k = i - 2
            rfeather(x, (k * .008, .006, -.06), (k * .024, .004, -.165 + abs(k) * .014), .027, RVN2 if i % 2 else RVN, (k * .1, 1, 0), .004)
        for i in range(3):
            a = (i - 1) * .8
            rfeather(x, (sin(a) * .034, -.022 - .008 * cos(a), .066), (sin(a) * .045, -.047 * cos(a) - .004, .026), .02, RVN2 if i % 2 else RVN, (sin(a), -cos(a), .2), .004)
        for p, L in (((0, -.0, -.158), .024), ((.03, -.0, -.142), .014)):
            drip(x, p, L, .0062, 6)
        with x.at(0, .043, -.01):
            key(x, .022, .0125, .0038, SILVER, 8)
    w = g.loose("x_wing")
    pts = [(.035, -.125), (.075, -.14), (.118, -.142), (.16, -.132), (.2, -.11), (.236, -.076)]
    birdwing(w, RVN, TARG, tip=RVN2, pts=pts, s=1.08)
    x = g.loose("x_tar")

    def blob(t):
        t.ball(0, 0, 0, .13, TARG, sub=2, s=(1, .85, 1.15), bump=.35, bs=1.6)
        for p, r in (((.05, .02, -.15), .065), ((-.05, .0, -.2), .042), ((.0, .02, -.27), .03), ((.09, -.02, .06), .06), ((-.08, .05, .05), .055)):
            t.ball(*p, r, TARG, sub=2)
        t.tube([(0, 0, -.1), (.0, .01, -.2), (0, .02, -.27)], .035, TARG, n=8, r2=.018)
    cast(x, TARG, blob, voxel=.016, smooth=3, tris=620)
    for a, q in (((.02, .102, .06), (.05, .125, -.15)), ((-.075, .065, .06), (-.13, .06, -.12))):
        rfeather(x, a, q, .06, RVN2, (0, 1, .5), .01)
