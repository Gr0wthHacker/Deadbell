"""Five harpoon guns: a fly fisher's rod, a viaduct, a swordfish, a trawler with its net out and a diver's helmet."""
import random

from fuse_lib import *


def leaf(m, a, d, side, L, w, mat, bend=0., th=.0022, prof=((.3, .8), (.68, 1.))):
    """A feather or a blade of grass: grows from a along d, w wide along side, bent toward its own back"""
    a, d = Vector(a), Vector(d).normalized()
    s = Vector(side)
    s = (s - d * s.dot(d)).normalized()
    n = d.cross(s)
    vs = [tuple(a)]
    for t, k in prof:
        c = a + d * (L * t) + n * (bend * t * t)
        vs += [tuple(c + s * (w * k / 2)), tuple(c + n * th), tuple(c - s * (w * k / 2)), tuple(c - n * th)]
    vs.append(tuple(a + d * L + n * bend))
    K, e = len(prof), len(vs) - 1
    fs = []
    for j in range(4):
        q = (j + 1) % 4
        fs.append((0, 1 + j, 1 + q))
        fs += [(1 + i * 4 + j, 5 + i * 4 + j, 5 + i * 4 + q, 1 + i * 4 + q) for i in range(K - 1)]
        fs.append((e, e - 4 + q, e - 4 + j))
    solid(m, vs, fs, mat, 25)


def disc(m, prof, n, holes, x, mat, soft=35):
    """A round plate that stands upright with holes right through: prof = (radius, half thickness), holes = [(from the middle, angle, radius)...]"""
    r, h = prof
    cut(m, mat, lambda t: t.cyl(x - h, 0, 0, r, 2 * h, mat, n=n, axis="x"),
        lambda t: [t.cyl(x - .05, q * sin(a), q * cos(a), k, .1, mat, n=8 if k > .01 else 5, axis="x") for q, a, k in holes], bev=0, soft=soft)


# ---------------------------------------------------------------- surfaces of the Angler
CANE = M("dba44e", .36, .0, vary=.12, scale=9, streak=.2, edge="f6d794")
CANE_D = M("a86c2c", .42, .0, edge="d9a55c")
COBALT = M("2059d8", .26, .35, edge="86b0ff", vary=.04)
SILVER = M("e9e4d6", .28, .42, edge="ffffff")
ORANGE = M("ff7a1c", .5, 0, edge="ffb870")
WICK = M("c79a5c", .7, 0, vary=.16, scale=14, edge="ecca92")
WICK_D = M("95683a", .75, 0, vary=.16, scale=14, edge="c99a62")
CORK = M("d9b283", .8, 0, vary=.16, scale=26, edge="efd3ab")
CORK_D = M("b98d5e", .85, 0, vary=.16, scale=26, edge="d9b283")
LEATHER = M("6e2f1d", .5, 0, vary=.1, edge="b0664a")
FLEECE = M("f3ead6", .95, 0, vary=.06, scale=30, edge="ffffff")
HOOKS = M("dfe4e6", .28, .55, edge="ffffff")
COB_F = M("2a66e8", .6, 0, vary=.12, edge="8fb6ff")
WHITE_F = M("f6f1e2", .65, 0, edge="ffffff")


def fly(m, k=1., hooks=2, n=9, pr=((.3, .8), (.68, 1.))):
    """A salmon fly that flies hook first, its nose at 0,0,0 and its feathers trailing behind"""
    m.lathe(0, 0, -.105 * k, [(.004 * k, 0), (.0085 * k, .012 * k), (.011 * k, .04 * k), (.009 * k, .07 * k), (.005 * k, .105 * k)], ORANGE, n=8, axis="z")
    for z in (-.09, -.066):
        m.cyl(0, 0, z * k, .0115 * k, .006 * k, BRASS, n=6, axis="z")
    for i in range(n):
        a = 2 * PI * i / n + .2
        r = Vector((cos(a), sin(a), 0))
        t = Vector((-sin(a), cos(a), 0))
        leaf(m, r * .006 * k + Z * -.022 * k, r * .75 - Z, t, .085 * k, .021 * k, COB_F if i % 3 else WHITE_F, bend=.012 * k, th=.0016 * k, prof=pr)
        if i % 2:
            leaf(m, r * .006 * k + Z * -.03 * k, r * 1.7 - Z, t, .05 * k, .017 * k, ORANGE, bend=.01 * k, th=.0014 * k, prof=pr)
    for i in range(4):  # the tail, striped wings laid together
        a = PI / 2 * i + .4
        r = Vector((cos(a), sin(a), 0))
        leaf(m, r * .003 * k + Z * -.085 * k, r * .28 - Z, (-sin(a), cos(a), 0), .1 * k, .022 * k, ORANGE if i % 2 else COB_F, bend=.01 * k, th=.0016 * k, prof=pr)
    m.cyl(0, 0, -.03 * k, .0125 * k, .014 * k, LEATHER, n=8, axis="z")
    m.rod((0, 0, -.02 * k), (0, 0, .045 * k), .0052 * k, HOOKS, 6)
    for i in range(hooks):
        a = 2 * PI * i / hooks
        q = Vector((cos(a), sin(a), 0))
        P = [(q * u + Z * v) * k for u, v in ((.0, .03), (.004, .062), (.022, .08), (.042, .066), (.045, .04), (.044, .02))]
        m.tube(curve([tuple(p) for p in P], 2 if k > .7 else 1), .0052 * k, HOOKS, n=5 if k > .7 else 3, r2=.003 * k)
        m.lathe(q.x * .044 * k, q.y * .044 * k, .034 * k, [(.0, -.03 * k), (.009 * k, -.004 * k), (.003 * k, 0)], HOOKS, n=5, axis="z")
    m.lathe(0, 0, .04 * k, [(.0055 * k, 0), (.011 * k, .012 * k), (.007 * k, .03 * k), (0, .062 * k)], HOOKS, n=6, axis="z")


def woven(m, rings, n, out, A, B, x=0):
    """A basket wall: rings = [(y, z middle, half across, half along)...] from below up. Each row is one flat withy that goes in and out of the uprights, the next row the other way round"""
    def at(r, j, k):
        y, z, a, b = r
        c, s = cos(2 * PI * j / n), sin(2 * PI * j / n)
        return (x + (a + k) * math.copysign(abs(c) ** .7, c), y, z + (b + k) * math.copysign(abs(s) ** .8, s))
    for tone, mat in ((0, A), (1, B)):
        vs, fs = [], []
        for i in range(len(rings) - 1):
            for j in range(n):
                if ((j + i) // 2 + i // 2) % 2 != tone:
                    continue
                q = (j + 1) % n
                u, v = (out if (i + j) % 2 else 0), (out if (i + q) % 2 else 0)
                e = len(vs)
                vs += [at(rings[i], j, u), at(rings[i], q, v), at(rings[i + 1], q, v), at(rings[i + 1], j, u)]
                fs.append((e, e + 3, e + 2, e + 1))
        m.faces(vs, fs, mat, soft=20)


# ================================================================ Angler
@fused("harpoon+nailer", muzzle=[0, .035, .66], L=dict(p=[0, -.158, .205]), mag=[.03, -.09, .4], off=[.1, -.14, .3], act=[.075, -.068, .205],
       sight=[0, .1, -.06], butt=[0, -.045, -.31], load=[-.1, -.3, .32, .42, .35, 0], line="#ff8a30",
       junk=[[-.03, .02, .02], [.012, .06, .3], [-.045, -.02, -.24], [.045, -.06, -.17]],
       flash=dict(kind="spit", col="#ffc890", size=.24),
       fx=[dict(kind="drip", at=[0, .1, .74], when="fire", col="#bfe4ff", n=4), dict(kind="spark", at=[0, -.068, .205], when="fire", col="#ffd8a0", n=2)])
def angler(g):
    b = g.body
    y0 = .035
    # cork handle turned like the butt of a rod
    with aim(b, (0, .006, .002), (0, -.128, -.03)):
        with b.at(s=(.86, 1, 1.18)):
            pr = [(.0165, 0), (.0215, .016), (.0205, .032), (.0175, .05), (.0168, .066), (.0178, .082), (.0205, .098), (.0225, .112), (.019, .126)]
            for i, (p, q) in enumerate(zip(pr, pr[1:])):
                b.lathe(0, 0, 0, [(p[0] - .001, p[1]), ((p[0] + q[0]) / 2 + .0006, (p[1] + q[1]) / 2), (q[0] - .001, q[1])], CORK_D if i % 3 == 1 else CORK, n=10)
            b.lathe(0, .125, 0, [(.02, 0), (.0225, .002), (.0225, .007), (.0, .013)], SILVER, n=12)
            b.lathe(0, .118, 0, [(.0212, 0), (.0225, .0035), (.0212, .007)], COBALT, n=12)
    # the frame: one silver casting from the basket's collar to the foot of the reel
    def frame(t):
        loft(t, [(0, .0, -.15, .013, .04), (0, .006, -.11, .014, .028), (0, .014, -.06, .017, .022), (0, .021, 0, .0215, .027), (0, .028, .07, .02, .022), (0, .033, .13, .0185, .018)], SILVER)
        strap(t, curve([(0, .02, -.01), (0, 0, 0), (0, -.014, .003)]), .032, .044, SILVER)
        strap(t, curve([(0, .02, .1), (0, .008, .15), (0, .012, .2), (0, .008, .25), (0, .02, .3)]), .016, keys((0, .02), (.5, .016), (1, .012)), SILVER)
        loft(t, [(.02, .03, -.065, .009, .009), (.024, .043, -.03, .0125, .0125), (.024, .062, .01, .0125, .0125), (.022, .082, .034, .0115, .0115)], SILVER)  # the socket of the rod
    cast(b, SILVER, frame, voxel=.0036, tris=960)
    trigger(b, .05, .0, ORANGE, SILVER, z1=.1, low=-.05)
    # six strips of cane glued into one barrel, whipped with silk
    b.cyl(0, y0, .1, .0175, .43, CANE, n=6, axis="z", r2=.0155, soft=20)
    for z in (.31, .43):
        b.lathe(0, y0, z, [(.0165, -.006), (.019, -.002), (.019, .002), (.0165, .006)], CANE_D, n=6, axis="z")
    for z, w, c in ((.13, .024, COBALT), (.157, .006, ORANGE), (.265, .018, COBALT), (.471, .026, COBALT)):
        b.cyl(0, y0, z, .0186, w, c, n=10, axis="z", bev=.001 if w > .01 else 0)
    b.lathe(0, y0, .5, [(.0165, 0), (.0215, .004), (.0225, .012), (.0195, .018), (.0195, .038), (.0255, .048), (.0245, .057), (.012, .058), (.011, .04)], SILVER, n=14, axis="z")
    b.cyl(0, y0, .53, .0125, .012, HOLE, n=10, axis="z")
    # basket stock
    N = 28
    R = []
    H = 13
    for i in range(H + 1):
        t = i / H
        q = sin(min(1, t * 1.25 + .12) * PI / 2)
        R.append((-.128 + .16 * t, -.222 - .006 * t, .012 + .025 * q, .034 + .047 * q ** .9))
    b.prism([(-.254, -.127), (-.19, -.127), (-.18, -.12), (-.264, -.12)], .03, WICK_D, axis="x", bev=.002)
    woven(b, R, N, .004, WICK, WICK_D)
    b.tube([(.0415 * math.copysign(abs(cos(a)) ** .7, cos(a)), .034, -.2275 + .0855 * math.copysign(abs(sin(a)) ** .8, sin(a))) for a in [2 * PI * j / 24 for j in range(24)]], .006, WICK_D, n=4, closed=True)
    # its lid, a low dome, with a hole to drop a catch through
    woven(b, [(.036, -.2275, .039, .083), (.044, -.2275, .036, .078), (.0495, -.2275, .028, .068), (.054, -.2275, .008, .036)], 20, .002, WICK, WICK_D)
    b.box(0, .049, -.2275, .016, .007, .078, LEATHER, bev=.002)
    b.box(0, .054, -.226, .009, .003, .03, HOLE, bev=.001)
    for s in (-1, 1):  # two straps with buckles
        for z in (-.268, -.186):
            strap(b, curve([(s * .012, .056, z), (s * .036, .047, z), (s * .0465, .03, z), (s * .0455, -.01, z), (s * .042, -.052, z)], 1), .013, .0045, LEATHER, side=Z, k=5)
            b.box(s * .0475, -.002, z, .004, .016, .019, BRASS, bev=0)
            b.box(s * .0493, .0015, z, .003, .009, .011, LEATHER, bev=0)
    strap(b, curve([(0, .034, -.318), (0, .0, -.322), (0, -.05, -.316), (0, -.095, -.298)], 2), keys((0, .034), (.5, .044), (1, .03)), .012, LEATHER, side=X, k=8)
    # the cage the reel turns in: two rims and their pillars
    C = (0, -.079, .205)
    for s in (-1, 1):
        ring(b, (s * .031, C[1], C[2]), X, .0975, .0045, SILVER, n=24, k=4)
    for i in range(6):
        a = PI / 2 + (i - 2.5) * .74 + PI
        b.rod((-.031, C[1] + .0975 * sin(a), C[2] + .0975 * cos(a)), (.031, C[1] + .0975 * sin(a), C[2] + .0975 * cos(a)), .004, SILVER, 5)
    strap(b, [(0, C[1] + .1005 * sin(a), C[2] + .1005 * cos(a)) for a in [PI * 1.5 + (i - 3) * .16 for i in range(7)]], .054, .008, CORK, k=8)
    # the reel
    r = g.part("reel", C, dict(kind="spin", axis="x", idle=.05, fire=5))
    H = [(.064, i * PI / 3, .0165) for i in range(6)]
    for s in (-1, 1):
        disc(r, (.089, .002), 24, H, s * .031, COBALT)
        ring(r, (s * .031, 0, 0), X, .089, .0038, SILVER, n=24, k=4)
        boss(r, s * .0325, 0, 0, [(.036, -.001), (.036, .0025), (.03, .0035), (.02, .0025), (.013, .012), (0, .016)], SILVER, s, n=12)
    r.lathe(-.029, 0, 0, [(.074, 0), (.082, .009), (.076, .0145), (.083, .02), (.077, .025), (.083, .031), (.077, .037), (.083, .042), (.076, .048), (.074, .058)], ORANGE, n=20, axis="x")
    for s, L in ((1, .036), (-1, .012)):
        boss(r, s * .032, .05 * s, 0, [(.008, 0), (.0055, .2 * L), (.011, .55 * L), (.0085, .9 * L), (0, L)], CREAM, s, n=8)
    # the rod leans out a little to the right, so that its bow shows from above as well
    Q = Vector((.023, .072, .024))
    rod = g.part("rod", tuple(Q), dict(kind="swing", axis="x", angle=-.15, time=.5))
    P = curve([(0, 0, 0), (-.012, .062, .046), (-.042, .132, .105), (-.076, .192, .19), (-.1, .228, .3), (-.104, .232, .42), (-.086, .206, .53), (-.052, .164, .63), (-.023, .1, .698)], 4)
    N = len(P)
    rod.tube(P, .0112, CANE, n=6, r2=.0048)
    E = []
    for i, w in ((3, 1), (8, .95), (13, .86), (18, .78), (23, .7), (28, .6)):
        p, q = Vector(P[i]), Vector(P[i + 1])
        d = (q - p).normalized()
        o = (Vector((0, -1, 0)) - d * -d.y).normalized()
        rod.rod(p - d * .013, p + d * .013, .013 * w, COBALT, 6)
        rod.rod(p + d * .013, p + d * .018, .0136 * w, ORANGE, 6)
        E.append(tuple(p + o * .023 * w))
        ring(rod, E[-1], d, .0115 * w, .0019, SILVER, n=8, k=3)
    rod.tube([(-.023, -.09, .16), (-.018, -.01, .08)] + E + [P[-1]], .0024, ORANGE, n=4)
    rod.ball(*P[-1], .0078, SILVER, sub=1)
    # a small fly at the end of the line
    with rod.at(*P[-1]):
        rod.tube([(0, 0, 0), (0, -.02, .003), (0, -.05, .002)], .0018, ORANGE, n=3)
        with rod.at(0, -.05, .002, rx=PI / 2):
            with rod.at(0, 0, .055):
                fly(rod, .56, 2, 6, pr=((.5, 1.),))
    # the magazine: a strip of sheepskin with flies hooked in it side by side
    A, B = Vector((0, .012, .352)), Vector((0, -.115, .437))
    m = g.part("strip", tuple(A), dict(kind="drop", by=[0, -.12, .06]))
    D = B - A
    rnd = random.Random(4)

    def wool(t):
        strap(t, [tuple(D * .06), tuple(D * .5), tuple(D * .96)], .026, .046, FLEECE)
        for i in range(34):
            p = D * rnd.uniform(.08, .94)
            a = rnd.uniform(0, 2 * PI)
            f = Vector((0, D.z, -D.y)).normalized()
            t.ball(*(p + X * .012 * cos(a) + f * .021 * sin(a)), rnd.uniform(.006, .0095), FLEECE, sub=1)
    cast(m, FLEECE, wool, voxel=.004, smooth=2, tris=330, soft=60)
    strap(m, [tuple(D * -.02), tuple(D * .1)], .034, .055, SILVER, k=10)
    strap(m, [tuple(D * .92), tuple(D * 1.02)], .033, .054, LEATHER, k=10)
    f = Vector((0, D.z, -D.y)).normalized()
    for s in (-1, 1):
        for i in range(4):
            p = D * (.2 + .2 * i) + X * s * .017
            cA, cB = (COB_F, ORANGE) if (i + (s > 0)) % 2 else (ORANGE, COB_F)
            for k in range(3):
                leaf(m, p + X * s * .002 - f * .004, f * -1 + D.normalized() * (.55 * (k - 1)) + X * s * .35, D, .04, .016, cA if k != 1 else WHITE_F, th=.0018, prof=((.6, 1.),))
            m.rod(p - f * .008, p + f * .014, .0055, cB, 5)
            m.tube([tuple(p + f * .012), tuple(p + f * .026 + X * s * .008), tuple(p + f * .016 + X * s * .013)], .0018, HOOKS, n=3)
    # the great fly in the muzzle
    h = g.part("fly", (0, y0, .56), dict(kind="pull", by=[0, 0, -.03]))
    with h.at(0, 0, .085):
        fly(h, 1.05, 2, 8)
    h.rod((0, 0, -.03), (0, 0, 0), .006, CANE, 6)
    x = g.loose("x_harpoon")
    with x.at(0, 0, .29):
        fly(x, 2.6, 2, 9)
    x.cyl(0, 0, -.36, .012, .4, CANE, n=6, axis="z")
    ring(x, (0, 0, -.38), X, .026, .008, SILVER, n=10, k=4)


# ================================================================ Long Line: a viaduct that carries the barrel, with a tram on top
SAND = M("edbd4e", .42, .05, vary=.1, scale=7, edge="ffe9a6")
SAND_D = M("b98430", .5, .05, edge="e8bc62")
CHALK = M("f6f2e8", .34, 0, edge="ffffff", vary=.03)
GLO = M("ff5a10", .45, 0, edge="ffb27a", vary=.03)
LINE = M("ff6a1a", .6, 0, vary=.08, glow=.12, edge="ffb080")
ASPH = M("46545e", .42, .3, edge="a4b4be")
LAMP = M("fff0b8", .3, 0, glow=.9)
PANE = M("ffe9a8", .25, 0, glow=.45)


def arch(z0, z1, foot0, foot1, top, n=8):
    """The inside of one arch, from the foot behind to the foot in front, as (z, y)"""
    r = (z1 - z0) / 2
    k = min(1., (top - max(foot0, foot1)) / r * .9)
    return [(z0, foot0)] + [((z0 + z1) / 2 - r * cos(PI * i / n), top - r * k + r * k * sin(PI * i / n)) for i in range(n + 1)] + [(z1, foot1)]


def buoy(m, z, R, r, n=24, k=8):
    """A life ring round the line ahead: white with four orange quarters and a grab line"""
    for q in range(8):
        a0 = q * PI / 4 + PI / 8
        mat, rr = (GLO, r * 1.05) if q % 2 else (CHALK, r)
        s = n // 8
        m.tube([(R * cos(a0 + PI / 4 * i / s), R * sin(a0 + PI / 4 * i / s), z) for i in range(s + 1)], rr, mat, n=k)


def dart(m, k=1., n=8, tail=True):
    """Its nose at 0,0,0"""
    m.lathe(0, 0, -.1 * k, [(.011 * k, 0), (.0125 * k, .02 * k), (.017 * k, .03 * k), (.019 * k, .05 * k), (.014 * k, .075 * k), (0, .1 * k)], GLO, n=n + 2, axis="z")
    m.lathe(0, 0, -.074 * k, [(.0165 * k, 0), (.0195 * k, .004 * k), (.0205 * k, .013 * k), (.0195 * k, .02 * k)], CHALK, n=n + 2, axis="z")
    m.cyl(0, 0, -.24 * k, .0085 * k, .145 * k, CHALK, n=n, axis="z")
    for i in range(3):
        a = 2 * PI * i / 3 + PI / 2
        with m.at(0, 0, -.1 * k, rz=a):
            m.prism([(.01 * k, .012 * k), (.036 * k, -.02 * k), (.032 * k, -.03 * k), (.01 * k, -.014 * k)], .004 * k, STEEL, axis="y", y=-.002 * k, bev=0)
    for i in range(4 if tail else 0):
        with m.at(0, 0, -.24 * k, rz=PI / 2 * i + PI / 4):
            m.prism([(.006 * k, .075 * k), (.036 * k, .028 * k), (.036 * k, -.012 * k), (.006 * k, .008 * k)], .005 * k, GLO if i % 2 else CHALK, axis="y", y=-.0025 * k, bev=0)


@fused("harpoon+repeater", muzzle=[0, .038, .72], L=dict(p=[0, -.132, .215]), mag=[.03, -.12, .23], off=[.16, -.16, .16], act=[.062, -.035, .168], turn=.03,
       sight=[0, .118, -.06], butt=[0, -.05, -.37], line="#ff7a2a",
       junk=[[-.02, .01, -.17], [.02, .01, .02], [-.02, .0, .33], [.018, .0, .46]],
       flash=dict(kind="ring", col="#ffd9a0", size=.26),
       fx=[dict(kind="steam", at=[0, .04, .66], when="fire", col="#fff4e0", n=4), dict(kind="glow", at=[0, .1, .575], when="always", col="#ffe0a0", n=2)])
def long_line(g):
    b = g.body
    top, W = .018, .032
    # one wall from the grip to the far bank, its arches smaller and smaller ahead
    A = [(.03, .11, -.062, -.104, -.006), (.134, .206, -.104, -.104, -.008), (.226, .29, -.104, -.104, -.006), (.306, .362, -.104, -.078, -.004), (.376, .424, -.078, -.06, -.002), (.436, .478, -.06, -.045, .0), (.489, .525, -.045, -.034, .001), (.535, .566, -.034, -.026, .002)]
    rows = [arch(*a) for a in A]
    wall = [(-.075, top), (-.06, .0), (-.04, -.03), (-.034, -.062)] + [p for q in rows for p in q] + [(.585, -.026), (.6, .0), (.6, top)]
    b.prism(wall, W, SAND, axis="x", bev=.0022)
    for q in rows[1:]:
        strap(b, [(0, y, z) for z, y in q], W + .01, .007, CHALK, k=4)
    strap(b, [(0, top + .003, -.36), (0, top + .003, .604)], W + .018, .01, CHALK, k=6)
    # feet of the piers, a string course and a round eye above every pier
    for z, y, w in ((.122, -.104, .024), (.216, -.104, .02), (.298, -.104, .018), (.369, -.078, .016), (.43, -.06, .014), (.4835, -.045, .013), (.53, -.034, .012), (.576, -.026, .02)):
        b.box(0, y - .008, z, W + .014, .012, w + .006, CHALK, bev=.002)
        b.box(0, y + .01, z, W + .006, .004, w - .001, SAND_D, bev=0)
        if z < .5:
            for s in (-1, 1):
                boss(b, s * (W / 2 - .001), -.001 + .003 * (z > .4), z, [(.0085, 0), (.0085, .0025), (.006, .0025), (.005, .0012), (0, .0012)], ASPH if z > .7 else CHALK, s, n=8)
    # the stock: one wide rib from the grip to the butt, and slim columns that carry the road on it
    def rib(z):
        t = (z + .19) / .172
        return -.012 - .116 * (1 - max(0, 1 - t * t) ** .5) if abs(t) < 1 else -.128
    Z0 = [-.362, -.36, -.352, -.335, -.305, -.265, -.22, -.17, -.12, -.075, -.048, -.034]
    strap(b, [(0, rib(z) if i else -.13, z) for i, z in enumerate(Z0)], W, .017, SAND, k=8)
    b.box(0, .004, -.21, W - .002, .012, .3, SAND, bev=.002)
    cols = [-.35, -.322, -.292, -.26]
    for u, v in zip(cols, cols[1:]):
        yt, h = .007, (v - u) / 2 - .003
        for k in range(1):
            q = arch(u + .003, v - .003, yt - h - .004, yt - h - .004, yt - .001, 6)
            strap(b, [(0, y, z) for z, y in q[1:-1]], W - .006, .005, CHALK, k=4)
    for z in cols:
        b.box(0, rib(z) - .002, z, W - .006, .008 - rib(z), .007, SAND, bev=0)
    # butt: a rubber buffer
    strap(b, curve([(0, .024, -.362), (0, -.02, -.372), (0, -.08, -.372), (0, -.138, -.36)], 3), keys((0, .036), (.5, .046), (1, .036)), .018, GLO, k=8)
    # barrel and rail
    b.cyl(0, .038, -.05, .0145, .62, ASPH, n=14, axis="z")
    b.lathe(0, .038, .56, [(.0145, 0), (.02, .004), (.022, .02), (.02, .034), (.026, .042), (.028, .056), (.023, .062), (.014, .062), (.013, .03)], CHALK, n=18, axis="z")
    b.lathe(0, .038, -.105, [(0, 0), (.012, .004), (.019, .016), (.021, .05), (.0165, .06)], GLO, n=16, axis="z")
    for x in (-.009, .009):
        b.box(x, .053, .25, .004, .0045, .59, NICKEL, bev=0)
    for i in range(12):
        b.box(0, .049, -.03 + i * .05, .03, .005, .009, SAND, bev=0)
    b.box(0, .05, .548, .03, .016, .008, GLO, bev=.0015)
    # a street lamp at the far bank is the front sight
    b.rod((0, .06, .592), (0, .088, .592), .003, ASPH, 6)
    b.lathe(0, .086, .592, [(.004, 0), (.0085, .012), (.0085, .013)], LAMP, n=6)
    b.lathe(0, .0985, .592, [(.0115, 0), (.009, .004), (.002, .008), (0, .011)], ASPH, n=8)
    # grip, bound with line
    loft(b, [(0, .0, .002, .0165, .021), (0, -.03, -.004, .0165, .019), (0, -.065, -.013, .018, .021), (0, -.1, -.022, .019, .022), (0, -.118, -.027, .0215, .025)], CHALK, n=12, step=2)
    for i in range(7):
        t = i / 6
        c = Vector((0, -.036 - .056 * t, -.0055 - .015 * t))
        d = Vector((0, -1, -.25)).normalized()
        with aim(b, c, c + d):
            with b.at(s=(1, 1, 1.2)):
                b.lathe(0, -.0042, 0, [(.0165 + .0025 * t, 0), (.0192 + .0025 * t, .0042), (.0165 + .0025 * t, .0084)], LINE, n=10)
    trigger(b, .052, -.004, GLO, None)
    # the lever that closes the first arch
    v = g.part("lever", (0, -.1, .118), dict(kind="swing", axis="x", angle=.55, time=.45))
    strap(v, curve([(0, .008, .002), (0, -.016, -.006), (0, -.024, -.034), (0, -.018, -.07), (0, .012, -.092), (0, .03, -.089)], 3), .014, .006, NICKEL, k=6)
    # the winding wheel on the second pier
    w = g.part("wheel", (.018, -.045, .216), dict(kind="spin", axis="x", idle=0, fire=3))
    ring(w, (.012, 0, 0), X, .029, .0036, GLO, n=18, k=5)
    for i in range(3):
        a = PI / 3 * i
        w.rod((.012, .029 * sin(a), .029 * cos(a)), (.012, -.029 * sin(a), -.029 * cos(a)), .0026, NICKEL, 4)
    boss(w, -.002, 0, 0, [(.009, 0), (.008, .016), (.004, .02), (0, .02)], NICKEL, 1, n=10)
    boss(w, .012, .024, 0, [(.004, 0), (.004, .008), (.0075, .016), (.006, .028), (0, .03)], CHALK, 1, n=8)
    # the tray with the line laid in zigzags
    t = g.part("tray", (0, -.118, .215), dict(kind="drop", by=[.03, -.13, 0]))
    out = [(x * .098, z * .118) for x, z in oval(1, 1, 24, 5)]
    t.prism(out[::-1], .006, SAND, axis="y", y=-.004, bev=0)
    t.tube([(x, .0, z) for x, z in out], .0055, CHALK, n=6, closed=True)
    t.tube([(x * 1.03, .02, z * 1.025) for x, z in out], .0045, CHALK, n=6, closed=True)
    for i in range(0, 24, 2):
        x, z = out[i]
        t.rod((x, 0, z), (x * 1.03, .02, z * 1.025), .003, SAND, 4)
    loft(t, [(0, -.014, -.075, .016, .007), (0, -.016, 0, .02, .009), (0, -.014, .075, .016, .007)], CHALK, n=10, step=3)
    for s in (-1, 1):
        for lay, (xa, xb, y, n, z0) in enumerate(((.03, .083, .0085, 9, -.098), (.034, .078, .0195, 8, -.088))):
            P = []
            for i in range(n):
                z = z0 + i * (-2 * z0) / (n - 1)
                h = -z0 / (n - 1)
                e = [(xa, z - h * .45), (xa, z + h * .45)], [(xb, z - h * .45), (xb, z + h * .45)]
                P += [(s * (xa + .006), y, z - h * .62), (s * (xb - .006), y, z - h * .38), (s * xb, y, z)] if i % 2 == 0 else [(s * (xb - .006), y, z - h * .62), (s * (xa + .006), y, z - h * .38), (s * xa, y, z)]
            t.tube(P, .0058, LINE if lay else GLO, n=5)
    # the tram that crosses to the far bank and comes back
    q = g.part("tram", (0, .058, .035), dict(kind="slide", by=[0, 0, .42], back=1.1))
    q.box(0, .003, 0, .029, .014, .086, GLO, bev=.003)
    q.box(0, .017, 0, .026, .011, .08, PANE, bev=.001)
    for z in (-.039, -.02, 0, .02, .039):
        q.box(0, .016, z, .0275, .013, .004, CHALK, bev=0)
    side_loft(q, [(-.046, .0285), (-.038, .031), (.038, .031), (.046, .0285)], oval(.0165, .0045, 10), CHALK)
    for z in (-.026, .026):
        q.cyl(-.0125, .0015, z, .006, .025, ASPH, n=8, axis="x")
    q.cyl(0, .01, .043, .004, .003, LAMP, n=6, axis="z")
    # the dart and its life ring
    d = g.part("dart", (0, .038, .62), dict(kind="pull", by=[0, 0, -.028]))
    with d.at(0, 0, .145):
        dart(d, 1.08, tail=False)
    buoy(d, .034, .034, .0105)
    for i in range(4):
        a = PI / 2 * i + PI / 4
        d.rod((.008 * cos(a), .008 * sin(a), .034), (.03 * cos(a), .03 * sin(a), .034), .0022, LINE, 4)
    # the line from the tray up to the dart
    b.tube(curve([(-.05, -.1, .3), (-.052, -.092, .35), (-.034, -.085, .44), (-.026, -.05, .53), (-.027, .0, .59), (-.03, .03, .64)], 4), .0036, GLO, n=5)
    x = g.loose("x_harpoon")
    with x.at(0, 0, .42):
        dart(x, 2.5)
    buoy(x, -.02, .085, .026, n=16, k=6)
    for i in range(4):
        a = PI / 2 * i + PI / 4
        x.rod((.01 * cos(a), .01 * sin(a), -.02), (.08 * cos(a), .08 * sin(a), -.02), .006, LINE, 4)


# ================================================================ Swordfish: a steel fish with a toothed bill, a sail of leaves and a crescent for a stock
DEEP = M("2c5fa0", .27, .42, edge="9cc8f4", vary=.05)
BELLY = M("dfe6ea", .25, .42, edge="ffffff", vary=.04)
BAND = M("7fb2e6", .28, .4, edge="d4ecff")
VIOLET = M("4a3fc4", .34, .25, edge="a9a0ff", vary=.06)
VIOLET2 = M("6a5ce6", .34, .25, edge="c4bcff", vary=.06)
VIOLET3 = M("9a90ff", .4, .2, edge="c4bcff")
BRONZE = M("b8742e", .32, .5, edge="ffcf8a")
EDGE = M("eef4f6", .2, .5, edge="ffffff")
RAY = M("1f2f4a", .6, .1, vary=.25, scale=40, edge="6f8cb4")
LILAC = M("d9d2ff", .7, 0, vary=.08, glow=.08, edge="ffffff")
STONE = M("a9988a", .9, 0, vary=.22, scale=40, edge="d8ccbc")

FISH = [(-.225, -.026, .0095, .014), (-.16, -.012, .0135, .019), (-.09, .006, .0205, .028), (-.01, .021, .0295, .038), (.07, .027, .037, .049), (.16, .028, .04, .054), (.25, .029, .036, .047), (.32, .031, .027, .033), (.38, .033, .018, .02), (.425, .034, .0125, .0115)]


def fish(z):
    """Middle, half width and half height of the fish at z"""
    F = FISH
    i = max(0, min(len(F) - 2, next((k for k in range(len(F) - 1) if z <= F[k + 1][0]), len(F) - 2)))
    a, b, c, d = F[max(0, i - 1)], F[i], F[i + 1], F[min(len(F) - 1, i + 2)]
    t = (z - b[0]) / (c[0] - b[0])
    return [.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (1, 2, 3)]


def skin(m, zs, a0, a1, n, mat, out=0., p=2.2, soft=60):
    """A piece of the fish's skin between two angles, 90 is the back, out: how far it stands proud"""
    full = not callable(a0) and a1 - a0 >= 359
    rows = []
    for z in zs:
        y, w, h = fish(z)
        rows.append([])
        for j in range(n if full else n + 1):
            u0, u1 = (f(z) if callable(f) else f for f in (a0, a1)) if not full else (a0, a1)
            a = math.radians(u0 + (u1 - u0) * j / n)
            c, s = cos(a), sin(a)
            rows[-1].append(((w + out) * math.copysign(abs(c) ** (2 / p), c), y + (h + out) * math.copysign(abs(s) ** (2 / p), s), z))
        if not full:
            rows[-1].append((0, y, z))
    k = len(rows[0])
    vs = [v for r in rows for v in r]
    fs = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rows) - 1) for j in range(k)]
    fs += [tuple(range(k)), tuple(range((len(rows) - 1) * k, len(rows) * k))]
    solid(m, vs, fs, mat, soft)


def bill(m, z0, z1, w0, w1, teeth, th=.0065, bite=.012):
    """A long flat sword with teeth down both edges and a ridge along its middle"""
    L = z1 - z0
    f = lambda t: w0 + (w1 - w0) * t
    for s in (-1, 1):
        P = [(0, z0)]
        for i in range(teeth):
            t, u = i / teeth, (i + 1) / teeth
            P += [(s * f(t), z0 + L * .93 * t), (s * (f(t) + bite * (1 - .4 * t)), z0 + L * .93 * (t + (u - t) * .72))]
        P += [(s * f(1), z0 + L * .93), (0, z1)]
        m.prism(P, .0035, EDGE, axis="y", y=-.00175, bev=0)
    vs = []
    for z, k in ((z0, 1), (z0 + L * .93, 1), (z1 - .004, .1)):
        w = f((z - z0) / L) * .9 * k
        vs += [(w, 0, z), (0, th * k + .001, z), (-w, 0, z), (0, -th * k - .001, z)]
    fs = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(2) for j in range(4)] + [(0, 1, 2, 3), (8, 9, 10, 11)]
    solid(m, vs, fs, BLUED, 20)


@fused("harpoon+sawcaster", muzzle=[0, .036, .62], L=dict(p=[0, -.034, .19]), mag=[.03, .03, .4], off=[.16, .0, .34], act=[.045, .02, .1],
       sight=[.036, .108, -.06], butt=[0, -.045, -.3], line="#a8b8ff",
       junk=[[-.03, .0, .02], [.034, .02, .24], [-.036, .04, .16], [.0, -.03, -.16]],
       flash=dict(kind="star", col="#cfe4ff", size=.32),
       fx=[dict(kind="spark", at=[-.03, .034, .47], when="fire", col="#ffd070", n=7), dict(kind="spark", at=[.03, .034, .47], when="reload", col="#ffd070", n=4)])
def swordfish(g):
    b = g.body
    zs = [-.225, -.19, -.15, -.11, -.07, -.03, .01, .05, .1, .15, .2, .25, .29, .325, .36, .395, .425]
    skin(b, zs, 0, 360, 16, BELLY)
    edge = lambda z: 8 + 10 * sin((z + .22) * 5)
    skin(b, zs, edge, lambda z: 180 - edge(z), 10, DEEP, .0022)
    # crescent tail
    strap(b, curve([(0, .075, -.352), (0, .04, -.312), (0, -.002, -.283), (0, -.045, -.276), (0, -.09, -.29), (0, -.135, -.325), (0, -.16, -.352)], 3), keys((0, .006), (.5, .026), (1, .006)), keys((0, .004), (.28, .034), (.5, .05), (.72, .034), (1, .004)), DEEP, k=8)
    loft(b, [(0, -.045, -.285, .009, .018), (0, -.036, -.25, .011, .015), (0, -.027, -.222, .011, .0145)], DEEP, n=10, step=3)
    # grip like a fin
    strap(b, curve([(0, .0, .004), (0, -.03, .0), (0, -.07, -.012), (0, -.105, -.026), (0, -.13, -.044)], 3), keys((0, .034), (.8, .033), (1, .02)), keys((0, .05), (.35, .042), (.75, .05), (1, .06)), RAY, k=10)
    # sail
    R = [(.268, 20, .15), (.228, 24, .196), (.187, 29, .205), (.145, 35, .19), (.103, 42, .16), (.062, 50, .12), (.026, 59, .08)]
    base = lambda z: fish(z)[0] + fish(z)[2]
    tip = lambda r, q=1: Vector((0, base(r[0]) - .006 + r[2] * q * cos(math.radians(r[1])), r[0] - r[2] * q * sin(math.radians(r[1]))))
    for name, I, x, ang in (("sail1", (0, 1, 2), 0, .34), ("sail2", (3, 4), .0035, .3), ("sail3", (5, 6), .007, .26)):
        o = Vector((0, base(R[I[len(I) // 2]][0]) - .006, R[I[len(I) // 2]][0]))
        t = g.part(name, tuple(o), dict(kind="open", axis="x", angle=ang, when="fire"))
        for i in I:
            r = R[i]
            q = R[i + 1] if i + 1 < len(R) else (-.004, 66, .03)
            A, B = tip(r, 0) - o, tip(r) - o
            C, D = tip(q) - o, tip(q, 0) - o
            m1, m2 = B.lerp(C, .33), B.lerp(C, .7)
            dn = (A - B).normalized()
            P = [A, B, m1 + dn * .012, m2 + dn * .014, C, D]
            t.prism([(v.z, v.y) for v in P], .003, VIOLET if i % 2 else VIOLET2, x=x * .5, axis="x", bev=0)
            for e in (.36, .68):
                U, V = A.lerp(D, e), B.lerp(C, e) + dn * .022
                t.tube([tuple(U + X * x * .5), tuple(V + X * x * .5)], .003, VIOLET3, n=4, r2=.002)
            t.tube([tuple(A + X * x * .5), tuple(A.lerp(B, .5) + Vector((x * .5, .0, .003))), tuple(B + (B - A).normalized() * .008 + X * x * .5)], .0046, BRONZE, n=5, r2=.0022)
    # the slot the sail stands in
    for k in (-1, 1):
        b.tube([(k * .0065, base(z) + .0012, z) for z in (.285, .24, .19, .14, .09, .04, -.005)], .0034, BRONZE, n=5)
    # a bronze line down each flank, pale bars over the back, gills
    for k in (-1, 1):
        L = []
        for z in zs[1:-1]:
            y, w, h = fish(z)
            a = math.radians(edge(z))
            L.append((k * (w + .0022) * cos(a) ** (2 / 2.2), y + (h + .0022) * abs(sin(a)) ** (2 / 2.2), z))
        b.tube(L, .0024, BRONZE, n=4)
        for z in (-.12, -.075, -.03, .19, .222, .254):
            lo = edge(z) + 9
            A = (lo, 74) if k > 0 else (106, 180 - lo)
            skin(b, [z - .0045, z + .0045], *A, 4, BAND, .0034)
        for z, d in ((.292, 0), (.308, 4), (.324, 8)):
            A = (-44 + d, 40 - d) if k > 0 else (140 + d, 224 - d)
            skin(b, [z - .0055, z + .0035], *A, 6, BRONZE, .0046)
        for z in (-.15, -.04, .035, .16, .23):  # rivets under the line
            y, w, h = fish(z)
            screw(b, (k * w * .97, y - h * .28, z), (k, -.25, 0), .0042, BRONZE, .002)
    # breast fins: steel leaves swept back
    for k in (-1, 1):
        a = Vector((k * .034, .004, .262))
        d = Vector((k * .62, -.3, -.72)).normalized()
        n = d.cross(Vector((0, 1, 0))).cross(d).normalized()
        P = [a + d * q + Z * w for q, w in ((-.006, .006), (.05, .007), (.1, .003), (.15, -.008), (.098, -.017), (.045, -.024), (-.006, -.024))]
        solid(b, [tuple(p + n * .0022) for p in P] + [tuple(p - n * .0022) for p in P], [tuple(range(7)), tuple(range(7, 14))] + [(j, (j + 1) % 7, 7 + (j + 1) % 7, 7 + j) for j in range(7)], DEEP, 30)
        for e, w0, w1 in ((.146, .004, -.0065), (.1, -.006, -.012), (.052, -.015, -.02)):
            b.tube([tuple(a + d * -.004 + Z * w0 * .6), tuple(a + d * e + Z * w1)], .0034, BRONZE, n=5, r2=.0018)
    # little fins before the tail
    for z in (-.125, -.155, -.185):
        y, w, h = fish(z)
        for k in (-1, 1):
            q = y + k * (h - .002)
            b.prism([(z + .012, q), (z - .006, q + k * .014), (z - .016, q + k * .012), (z - .009, q)], .005, DEEP if k > 0 else BELLY, axis="x", bev=0)
    # rays of the tail
    for k, tips in ((1, ((.0, -.294), (.03, -.31), (.052, -.327))), (-1, ((-.088, -.296), (-.12, -.317), (-.14, -.336)))):
        for i, (y, z) in enumerate(tips):
            strap(b, [(0, -.044 + k * .004 * i, -.264), (0, -.044 + (y + .044) * .5, -.278 + (z + .278) * .4), (0, y, z)], keys((0, .027), (.5, .0262), (1, .02 - .004 * i)), .0036, BRONZE, k=4)
    # foot of the grip, trigger, a guard like a hind fin
    strap(b, curve([(0, -.119, -.034), (0, -.127, -.0395), (0, -.134, -.046)], 2), .029, keys((0, .058), (1, .064)), BRONZE, k=10)
    trigger(b, .05, -.012, BRONZE, None)
    strap(b, curve([(0, -.012, .118), (0, -.045, .1), (0, -.066, .066), (0, -.064, .034), (0, -.05, .012)], 3), .011, keys((0, .016), (.4, .007), (1, .005)), DEEP, k=6)
    # the lower jaw and the arms that hold two whetstones to the bill
    loft(b, [(0, .02, .37, .012, .01), (0, .02, .42, .0095, .007), (0, .024, .47, .006, .004), (0, .0275, .505, .002, .0015)], BELLY, n=10, step=3)
    ring(b, (0, .0345, .423), Z, .0145, .004, BRONZE, n=14, k=6)
    for k in (-1, 1):
        for y, dy in ((.0235, -.004), (.0475, .003)):  # a fork, one flat arm above the stone and one below
            strap(b, curve([(k * .009, .034 + dy * 2, .385), (k * .03, y, .402), (k * .049, y, .424), (k * .053, y, .447), (k * .053, y, .458)], 3), keys((0, .012), (.4, .013), (.8, .018), (1, .01)), .004, BRONZE, side=(k * .8, 0, -.6), k=6)
        b.cyl(k * .053, .02, .447, .004, .031, STEEL, n=6)
        b.lathe(k * .053, .049, .447, [(.0075, 0), (.0075, .003), (.003, .005), (0, .0055)], STEEL, n=6)
        t = g.part("stone" + "lr"[k > 0], (k * .053, .0355, .447), dict(kind="spin", axis="y", idle=0, fire=9 * k))
        t.lathe(0, -.0065, 0, [(.006, 0), (.0225, 0), (.0245, .002), (.0245, .011), (.0225, .013), (.006, .013)], STONE, n=20)
        t.lathe(0, .0065, 0, [(.012, 0), (.012, .001), (.0045, .0015)], CREAM, n=10)
        t.box(.015, .006, 0, .009, .0012, .003, INK, bev=0)
    # the line lies on a flat reel that goes right through the fish
    C = (0, .02, .1)
    y, w, h = fish(C[2])
    w += .0005
    for k in (-1, 1):
        boss(b, k * (w - .006), C[1], C[2], [(.0365, 0), (.0365, .0085), (.034, .0105), (.0315, .0105), (.031, .006), (0, .006)], BRONZE, k, n=22)
    q = g.part("reel", C, dict(kind="spin", axis="x", idle=.04, fire=4))
    for k in (-1, 1):
        for i, R0 in enumerate((.0275, .021, .0145)):
            ring(q, (k * (w + .0022), 0, 0), X, R0, .0036, LILAC, n=18 - 3 * i, k=5)
        boss(q, k * w, 0, 0, [(.0105, 0), (.0105, .005), (.006, .0075), (0, .008)], BRONZE, k, n=10)
        for i in range(3):
            a = 2 * PI * i / 3
            q.rod((k * (w + .0055), .009 * sin(a), .009 * cos(a)), (k * (w + .0055), .0305 * sin(a), .0305 * cos(a)), .0022, BRONZE, 4)
    boss(q, w + .005, -.024, 0, [(.0035, 0), (.0035, .006), (.0068, .012), (.0055, .024), (0, .026)], CREAM, 1, n=8)
    # a peep sight that looks past the sail
    b.tube(curve([(.012, .058, -.02), (.028, .072, -.02), (.036, .09, -.02)], 3), .003, BRONZE, n=5, r2=.0024)
    ring(b, (.036, .1, -.02), Z, .0095, .0022, BRONZE, n=12, k=5)
    s = g.part("bill", (0, .036, .4), dict(kind="pull", by=[0, 0, -.035]))
    bill(s, 0, .5, .017, .006, 13)
    s.box(0, .0035, .13, .007, .003, .19, BRONZE, bev=.0008)
    x = g.loose("x_harpoon")
    with x.at(s=(1.6, 1.8, 1)):
        bill(x, -.2, .48, .03, .012, 11, bite=.02)
        x.box(0, .006, .02, .012, .004, .3, BRONZE, bev=0)
    x.lathe(0, 0, -.36, [(.0, 0), (.02, .012), (.024, .05), (.034, .1), (.034, .15), (.026, .19)], DEEP, n=10, axis="z")
    x.torus(0, 0, -.2, .036, .008, BRONZE, n=10, k=4, axis="z")
    for i in range(4):
        with x.at(0, 0, -.32, rz=PI / 2 * i + PI / 4):
            x.prism([(.01, .09), (.075, -.02), (.07, -.045), (.01, .0)], .007, VIOLET2 if i % 2 else VIOLET, axis="y", y=-.0035, bev=0)


# ================================================================ Trawler: two booms with a net slung between them, corks, glass balls and a winch
SEA = M("1f6b5c", .36, .15, edge="7fc4ae", vary=.06)
SEA_D = M("16483f", .45, .15, edge="5c9a88")
HULL = M("f3efe2", .36, 0, edge="ffffff", vary=.04)
SPRUCE = M("d9a05a", .42, 0, vary=.14, scale=10, streak=.2, edge="f4cf92")
TARRED = M("5f8040", .8, 0, vary=.15, scale=20, edge="94ad6c")
KNOT = M("6f8c4c", .8, 0, vary=.12, scale=20, edge="b0c884")
HEMP = M("cdb27a", .85, 0, vary=.12, scale=20, edge="efdcae")
FLOAT = M("e8a228", .7, 0, vary=.14, scale=24, edge="ffd47c")
GLASS = M("3fae7c", .12, .1, glow=.12, edge="c8ffe0", vary=.05)
GALV = M("b7c2c4", .34, .5, edge="f2f8f8")
PORT = M("ff4030", .25, 0, glow=.8)
STARB = M("40ff90", .25, 0, glow=.8)


def cork(m, p, d, r=.013, L=.017, mat=None, n=8):
    p, d = Vector(p), Vector(d).normalized()
    with aim(m, p - d * L / 2, p + d * L / 2):
        m.lathe(0, 0, 0, [(0, 0), (r * .82, 0), (r, L * .25), (r, L * .75), (r * .82, L), (0, L)], mat or FLOAT, n=n)


def net(m, S, U, V, r=.0028, knots=True):
    """A knotted net of diamonds on the surface S(u, v), U cells one way and V the other, each cell a diamond"""
    P = lambda i, j: tuple(S(i / (2 * U), j / (2 * V)))
    for s in (1, -1):
        starts = [(i, 0) for i in range(0, 2 * U + 1, 2)] + [(0 if s > 0 else 2 * U, j) for j in range(2, 2 * V, 2)]
        for i, j in starts:
            L = []
            while 0 <= i <= 2 * U and 0 <= j <= 2 * V:
                L.append(P(i, j))
                i, j = i + s, j + 1
            if len(L) > 1:
                m.tube(L, r, TARRED, n=3)
    if knots:
        for j in range(1, 2 * V):
            for i in range(j % 2, 2 * U + 1, 2):
                if 0 < i < 2 * U:
                    p, k = Vector(P(i, j)), r * 2.3
                    solid(m, [tuple(p + d * k) for d in (X, Z, -X, -Z, Y, -Y)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], KNOT)


def grapnel(m, k=1., n=4, seg=3):
    """Its foot at 0,0,0, the eye behind"""
    m.rod((0, 0, -.14 * k), (0, 0, 0), .0065 * k, GALV, 8)
    m.lathe(0, 0, -.022 * k, [(.0065 * k, 0), (.012 * k, .008 * k), (.012 * k, .02 * k), (.006 * k, .028 * k), (0, .03 * k)], GALV, n=8, axis="z")
    for i in range(n):
        a = 2 * PI * i / n + PI / 4
        q = Vector((cos(a), sin(a), 0))
        P = [tuple((q * u + Z * v) * k) for u, v in ((.004, -.006), (.03, .012), (.055, .0), (.066, -.028))]
        m.tube(curve(P, seg), .006 * k, GALV, n=5, r2=.0042 * k)
        c, t = Vector(P[-1]), (q * .012 + Z * -.05) * k
        s = Vector((-q.y, q.x, 0)) * .012 * k
        o = q * .003 * k
        solid(m, [tuple(c + t * .7), tuple(c - t * .22 + s), tuple(c - t * .22 - s), tuple(c + o), tuple(c - o)], [(0, 1, 3), (0, 3, 2), (0, 4, 1), (0, 2, 4), (1, 4, 3), (2, 3, 4)], HOOKS, 10)


@fused("harpoon+scattergun", muzzle=[[.0215, .034, .53], [-.0215, .034, .53]], L=dict(p=[0, -.137, .2]), mag=[0, .03, .5], off=[.14, -.1, .36], act=[.105, -.07, .2],
       sight=[0, .1, -.06], butt=[0, -.045, -.31], line="#b8d070",
       junk=[[.0, .06, .06], [-.03, .0, .05], [.024, -.03, -.17], [0, .062, .3]],
       flash=dict(kind="fan", col="#fff0c8", size=.5),
       fx=[dict(kind="drip", at=[.16, -.03, .4], when="always", col="#bfe8e0", n=1), dict(kind="drip", at=[-.16, -.02, .4], when="fire", col="#bfe8e0", n=5), dict(kind="smoke", at=[0, .034, .54], when="fire", col="#e8e4d8", n=4)])
def trawler(g):
    b = g.body
    y0 = .034
    # two barrels side by side, painted at the mouth like a ship's funnels
    for s in (-1, 1):
        x = s * .0215
        b.lathe(x, y0, .02, [(.0, -.008), (.014, -.006), (.0205, 0), (.0205, .012), (.0185, .016), (.0175, .4), (.0195, .43)], GALV, n=14, axis="z")
        b.lathe(x, y0, .45, [(.0195, 0), (.0225, .024)], HULL, n=16, axis="z")
        b.lathe(x, y0, .473, [(.0228, 0), (.0258, .015)], FLOAT, n=16, axis="z")
        b.lathe(x, y0, .488, [(.0258, 0), (.0275, .015), (.0292, .024), (.026, .025), (.0165, -.03), (0, -.034)], HULL, n=16, axis="z")
    for z in (.1, .29, .4):
        strap(b, curve([(.0405, y0 - .012, z), (.0415, y0 + .008, z), (.024, y0 + .0205, z), (0, y0 + .0165, z), (-.024, y0 + .0205, z), (-.0415, y0 + .008, z), (-.0405, y0 - .012, z)], 1), .013, .0035, BRASS, side=Z, k=5)

    # one hull from the neck to under the mouths
    def hull(t):
        loft(t, [(0, .0, -.13, .013, .02), (0, .008, -.08, .0155, .024), (0, .016, -.03, .023, .028), (0, .018, .03, .034, .03), (0, .01, .12, .04, .034), (0, .006, .22, .037, .032), (0, .012, .34, .027, .024), (0, .022, .43, .01, .01)], SEA)
        strap(t, curve([(0, .01, .0), (0, -.02, -.003), (0, -.034, -.006)]), .032, .046, SEA)
    cast(b, SEA, hull, voxel=.004, tris=640)
    for s in (-1, 1):
        b.tube(curve([(s * .021, .022, -.05), (s * .0345, .018, .03), (s * .0405, .01, .12), (s * .0375, .007, .22), (s * .0275, .012, .34), (s * .008, .021, .435)], 2), .0038, HULL, n=4)
        for z in (.055,):
            y, xx = .0, .0335 + (z - .035) * .1
            boss(b, s * xx, y - .004, z, [(.0105, 0), (.0105, .005), (.007, .005), (.0065, .002), (0, .002)], BRASS, s, n=10)
    # the stock is a rudder: green over white, a yellow waterline, two iron straps, and a rope fender for the shoulder
    up = line([(-.085, .028), (-.18, .024), (-.29, .016)], 3) + line([(-.307, -.03), (-.31, -.058)], 1) + [(-.17, -.058)] + line([(-.145, -.04), (-.112, -.022), (-.085, -.018)], 3)
    b.prism(up, .027, SEA, axis="x", bev=.003)
    lo = [(-.176, -.0675), (-.31, -.0675)] + line([(-.308, -.1), (-.296, -.142), (-.27, -.146), (-.225, -.115)], 3)
    b.prism(lo, .025, HULL, axis="x", bev=.003)
    b.prism([(-.168, -.056), (-.174, -.069), (-.311, -.069), (-.311, -.056)], .0285, FLOAT, axis="x", bev=.001)
    for y, z0, z1 in ((-.004, -.3, -.175), (-.104, -.302, -.238)):
        for s in (-1, 1):
            b.prism([(z0, y - .008), (z1, y - .005), (z1 + .008, y), (z1, y + .005), (z0, y + .008)], .004, GALV, x=s * .0145, axis="x", bev=0)
            for q in (.2, .55, .9):
                b.rod((s * .016, y, z0 + (z1 - z0) * q), (s * .0182, y, z0 + (z1 - z0) * q), .0038, BRASS, 4)
    fen = curve([(0, .014, -.306), (0, -.045, -.322), (0, -.1, -.32), (0, -.142, -.302)], 6)
    sweep(b, fen, oval(1, 1, 7), HEMP, scale=lambda t: .0195 if round(t * (len(fen) - 1)) % 2 else .0165, soft=12)
    # grip like the loom of an oar, whipped with twine
    with aim(b, (0, -.02, -.002), (0, -.128, -.032)):
        with b.at(s=(.88, 1, 1.16)):
            b.lathe(0, 0, 0, [(.0195, 0), (.0195, .02), (.018, .05), (.0195, .085), (.0235, .1), (.0225, .112), (.0, .115)], SPRUCE, n=14)
            for i in range(3):
                b.lathe(0, .036 + i * .0075, 0, [(.0178, 0), (.0202, .0035), (.0178, .007)], TARRED, n=10)
    trigger(b, .05, -.018, BRASS, GALV, z1=.105, low=-.066)
    # the winch
    C = (0, -.082, .2)
    for s in (-1, 1):
        b.prism(line([(.165, -.014), (.182, -.07), (.192, -.092), (.208, -.092), (.218, -.07), (.238, -.018)], 1), .007, GALV, x=s * .068, axis="x", bev=.0015)
        b.box(s * .05, -.026, .2, .042, .012, .056, SEA_D, bev=.003)
        boss(b, s * .07, C[1], C[2], [(.012, 0), (.012, .004), (.007, .007), (0, .007)], BRASS, s, n=10)
    strap(b, curve([(0, -.1, .125), (0, -.13, .155), (0, -.139, .2), (0, -.13, .245), (0, -.1, .275)], 3), keys((0, .05), (.5, .062), (1, .05)), .01, SPRUCE, k=6)
    for s in (-1, 1):
        b.tube(curve([(s * .068, -.072, .2), (s * .058, -.105, .14), (s * .018, -.106, .13)], 2), .0045, GALV, n=4)
        b.tube(curve([(s * .068, -.072, .2), (s * .058, -.105, .26), (s * .018, -.106, .27)], 2), .0045, GALV, n=4)
    w = g.part("winch", C, dict(kind="spin", axis="x", idle=0, fire=4))
    for s in (-1, 1):
        w.lathe(s * .056 - .003, 0, 0, [(.0, 0), (.046, 0), (.0485, .003), (.046, .006), (0, .006)], FLOAT, n=20, axis="x")
    w.lathe(-.053, 0, 0, [(.03, 0)] + [(.036 + .006 * (i % 2), .0106 * i) for i in range(11)] + [(.03, .106)], HEMP, n=13, axis="x")
    w.cyl(.06, 0, 0, .006, .026, GALV, n=8, axis="x")
    strap(w, [(.086, -.006, 0), (.086, .02, 0), (.087, .045, 0)], .006, .012, GALV, side=X, k=6)
    boss(w, .087, .04, 0, [(.0045, 0), (.005, .006), (.0095, .014), (.008, .032), (0, .035)], SPRUCE, 1, n=8)
    # booms, and the net slung from them to the barrels
    BO = [Vector(p) for p in ((.034, .03, .1), (.09, .042, .125), (.155, .072, .19), (.202, .112, .28), (.226, .15, .375), (.236, .176, .455))]
    Q = curve(BO, 4)
    for s in (-1, 1):
        o = Vector((s * .036, y0 - .006, 0))
        t = g.part("boom" + "lr"[s > 0], tuple(o), dict(kind="swing", axis="z", angle=.3 * s, time=.5))
        f = lambda p: Vector((s * p[0], p[1], p[2])) - o
        t.tube([tuple(f(p)) for p in Q], .0125, SPRUCE, n=7, r2=.0075)
        for i, k in ((0, 1.), (5, .93), (10, .85), (15, .75)):
            p, d = f(Q[i]), (f(Q[i + 1]) - f(Q[i])).normalized()
            t.rod(p - d * .002, p + d * .016, .0145 * k, HEMP if i else BRASS, 7)
        e, d = f(Q[-1]), (f(Q[-1]) - f(Q[-2])).normalized()
        t.rod(e - d * .012, e + d * .004, .0095, BRASS, 8)
        with aim(t, e, e + d):  # the lamp, red to port and green to starboard
            t.lathe(0, .004, 0, [(.0075, 0), (.0105, .007), (.0105, .014), (.006, .021), (0, .022)], PORT if s > 0 else STARB, n=10)

        def S(u, v):
            i = min(len(Q) - 2, int(v * (len(Q) - 1)))
            q = Vector(Q[i]).lerp(Vector(Q[i + 1]), v * (len(Q) - 1) - i)
            a = Vector((.038, y0 - .008, .12 + .34 * v))
            k = 4 * u * (1 - u)
            return f(a.lerp(q, u) + Vector((0, -.155 * k * (.12 + .88 * v), -.07 * k * v * v)))
        net(t, S, 4, 4)
        H = [S(i / 12, 1) for i in range(13)]
        t.tube([tuple(p) for p in H], .0045, HEMP, n=4)
        for i in (1, 3, 5, 7, 9, 11):
            cork(t, H[i], H[i + 1] - H[i - 1], .0165, .021, n=6)
        for i in (2, 4, 6, 8, 10):  # hooks along the foot of the net
            p = H[i]
            t.tube([tuple(p), tuple(p + Vector((0, -.022, .004))), tuple(p + Vector((0, -.032, .013))), tuple(p + Vector((0, -.022, .023)))], .0028, HOOKS, n=4, r2=.0012)
        t.tube([tuple(f((.03, .062, .09))), tuple(f((.13, .088, .27))), tuple(f(Q[-2]))], .0022, HEMP, n=4)
        # a glass ball in twine under the end of the boom
        c = f(Q[-3])
        with t.at(*c):
            t.rod((0, -.006, 0), (0, -.03, 0), .0024, HEMP, 4)
            t.lathe(0, -.057, 0, [(.028 * sin(PI * j / 7), -.028 * cos(PI * j / 7)) for j in range(8)], GLASS, n=11, soft=80)
            for a in (0, 1.5):
                t.tube([(cos(a * PI / 3) * .0292 * cos(q), -.057 + .0292 * sin(q), sin(a * PI / 3) * .0292 * cos(q)) for q in [2 * PI * j / 11 for j in range(11)]], .0026, HEMP, n=3, closed=True)
            ring(t, (0, -.057, 0), Y, .0292, .0026, HEMP, n=11, k=3)
    # the grapnel between the mouths, its rope back to the winch
    d = g.part("grapnel", (0, .012, .46), dict(kind="pull", by=[0, 0, -.03]))
    with d.at(0, 0, .085):
        grapnel(d, .9, n=3, seg=2)
    b.cyl(0, .012, .4, .0105, .06, BRASS, n=10, axis="z")
    b.tube(curve([(0, -.046, .215), (0, -.045, .26), (0, -.022, .34), (0, -.004, .42), (0, .0, .455)], 3), .0042, HEMP, n=5)
    x = g.loose("x_harpoon")
    with x.at(0, 0, .3):
        grapnel(x, 2.3, seg=2)
    x.lathe(0, 0, -.12, [(0, 0), (.032, 0), (.04, .02), (.04, .07), (.032, .09), (0, .09)], FLOAT, n=10, axis="z")
    x.rod((0, 0, -.36), (0, 0, .0), .011, HEMP, 5)
    ring(x, (0, 0, -.38), X, .026, .008, GALV, n=10, k=4)
    # the scrap of net that trails from it
    net(x, lambda u, v: Vector(((.03 + .15 * v) * cos(2.6 * (u - .5) + PI / 2) * 1.2, (.02 + .11 * v) * sin(2.6 * (u - .5) + PI / 2) + .015 * sin(9 * u) * v, .1 - .42 * v)), 3, 3, .006)
    net(x, lambda u, v: Vector((-(.03 + .15 * v) * cos(2.6 * (u - .5) + PI / 2) * 1.2, -(.02 + .11 * v) * sin(2.6 * (u - .5) + PI / 2) - .015 * sin(9 * u) * v, .1 - .42 * v)), 3, 3, .006)


# ================================================================ Depth Charge: a diver's helmet that throws the barrels which roll up behind it
HELM = M("dba247", .3, .5, edge="ffe7ac", vary=.07, scale=6)
HELM_D = M("a87430", .4, .45, edge="ecc070")
OXIDE = M("d9481f", .5, .1, edge="ff9a70", vary=.08)
OXIDE_D = M("a83318", .55, .1, edge="e87850")
DECK = M("3f5763", .5, .25, edge="9ab6c2", vary=.08)
CANVAS = M("dccfae", .9, 0, vary=.12, scale=26, edge="f4ead0")
CANVAS_D = M("ab9870", .9, 0, vary=.12, scale=26, edge="d4c49c")
RIM = M("c3cbcd", .34, .5, edge="ffffff")
RUB = M("7a3b2a", .7, 0, vary=.08, edge="c0785c")
DIM = Mat("1c5a60", .18, wear=0, dirt=0, vary=0, glow=.3)
STRIPE = M("f4efe2", .45, 0, edge="ffffff")


def keg(m, R, H, n=12, a="x"):
    """A charge as a barrel lying across the middle: rims, sunk ends, a white band"""
    lay = lambda x, prof, mat: m.lathe(x if a == "x" else 0, 0, x if a == "z" else 0, prof, mat, n=n, axis=a)
    e = R * .2
    lay(-H, [(0, R * .1), (R * .86, 0)], OXIDE_D)
    lay(-H, [(R * .86, 0), (R * 1.03, 0), (R * 1.03, e)], RIM)
    lay(-H + e, [(R, 0), (R, H * .8 - e)], OXIDE)
    lay(-H * .2, [(R * 1.012, 0), (R * 1.012, H * .4)], STRIPE)
    lay(H * .2, [(R, 0), (R, H * .8 - e)], OXIDE)
    lay(H - e, [(R * 1.03, 0), (R * 1.03, e), (R * .86, e)], RIM)
    lay(H, [(R * .86, 0), (0, -R * .1)], OXIDE_D)


def wingnut(m, p, out, k=1., roll=0.):
    p = Vector(p)
    with aim(m, p, p + Vector(out), roll):
        m.cyl(0, 0, 0, .0052 * k, .009 * k, HELM_D, n=6)
        m.prism([(-.012 * k, .013 * k), (-.004 * k, .004 * k), (.004 * k, .004 * k), (.012 * k, .013 * k), (.008 * k, .017 * k), (0, .009 * k), (-.008 * k, .017 * k)], .0035 * k, HELM, axis="z", bev=0)


def port(m, R, bars=3, n=20, glass=True):
    """A round window that looks along +Y, its foot at 0,0,0"""
    m.lathe(0, 0, 0, [(R * 1.22, -.012), (R * 1.22, .004), (R * 1.14, .008), (R * 1.06, .014), (R * .94, .014), (R * .88, .004), (0, .004) if glass else (R * .88, -.012)], HELM, n=n)
    if glass:
        m.lathe(0, .0045, 0, [(R * .89, 0), (R * .5, .0035), (0, .005)], DIM, n=12)
    for i in range(bars):
        x = R * (i - (bars - 1) / 2) * 1.1 / max(1, bars - 1) * 1.05
        h = (R * R * .98 - x * x) ** .5
        m.tube([(x, .011, -h), (x, .021, -h * .5), (x, .024, 0), (x, .021, h * .5), (x, .011, h)], .0038, HELM_D, n=4)
    m.tube([(-R * .98, .012, 0), (-R * .5, .026, 0), (0, .0285, 0), (R * .5, .026, 0), (R * .98, .012, 0)], .0038, HELM_D, n=4)


def charge(m, R, L, z):
    """A barrel that flies hook first, L long and with its front end at z, fins and a hoop behind"""
    with m.at(0, 0, z - L / 2):
        keg(m, R, L / 2, 14, "z")
    k = R / .036
    m.lathe(0, 0, z - .001, [(.02 * k, 0), (.017 * k, .008 * k), (.008 * k, .012 * k), (.0065 * k, .03 * k), (.0095 * k, .034 * k), (.0095 * k, .042 * k), (0, .046 * k)], RIM, n=10, axis="z")
    P = [(0, .0, .038), (0, -.013, .056), (0, -.011, .083), (0, .011, .097), (0, .034, .087), (0, .042, .064)]
    m.tube(curve([(x * k, y * k, z + v * k) for x, y, v in P], 2), .0066 * k, RIM, n=6, r2=.0044 * k)
    e = Vector((0, .044 * k, z + .058 * k))
    solid(m, [tuple(e + Vector(p) * k) for p in ((0, .002, -.022), (.009, .001, .006), (-.009, .001, .006), (0, .006, .008), (0, -.013, .004))], [(0, 1, 3), (0, 3, 2), (0, 4, 1), (0, 2, 4), (1, 4, 3), (2, 3, 4)], RIM, 10)
    if L > .1:
        for i in range(4):
            with m.at(0, 0, z - L, rz=PI / 2 * i + PI / 4):
                m.prism([(R * .2, .02), (R * .85, .0), (R * 1.15, -.06), (R * 1.15, -.13), (R * .2, -.07)], .008, OXIDE_D, axis="y", y=-.004, bev=0)
        m.lathe(0, 0, z - L - .13, [(R * 1.1, 0), (R * 1.2, 0), (R * 1.2, .055), (R * 1.1, .055), (R * 1.1, 0)], STRIPE, n=16, axis="z")


@fused("harpoon+thumper", muzzle=[0, .004, .44], L=dict(p=[0, -.146, .245]), mag=[.03, .03, .4], off=[.17, -.04, .3], act=[.1, -.02, .25], turn=.02,
       sight=[0, .124, -.06], butt=[0, -.045, -.31], line="#8fe0d4",
       junk=[[-.03, -.03, .1], [.03, -.045, -.12], [-.062, .075, .24], [.06, .08, .2]],
       flash=dict(kind="ring", col="#bff4f0", size=.55),
       fx=[dict(kind="steam", at=[0, .0, .42], when="fire", col="#dffaf6", n=7), dict(kind="drip", at=[0, -.09, .33], when="always", col="#9fe0e0", n=1), dict(kind="glow", at=[0, .02, .27], when="hot", col="#a0f0e0", n=2)])
def depth_charge(g):
    b = g.body
    C = Vector((0, .002, .25))
    R = .094
    # the helmet: a dome beaten from one sheet, open at the front
    prof = [(.079, -.079)] + [(R * cos(math.radians(a)), R * 1.03 * sin(math.radians(a))) for a in (-46, -30, -15, 0, 15, 30, 45, 60, 74)] + [(0, R * 1.03)]
    b.lathe(*C, prof, HELM, n=26, soft=60)
    # collar with the line wound on it, breastplate
    b.lathe(C.x, C.y, C.z, [(.0, -.146), (.05, -.147), (.076, -.138), (.092, -.12), (.094, -.112), (.086, -.108), (.072, -.106)], HELM, n=24)
    b.lathe(C.x, C.y - .1065, C.z, [(.074 + .0065 * (i % 2), .0043 * i) for i in range(7)], CANVAS, n=18, soft=30)
    b.lathe(C.x, C.y, C.z, [(.072, -.081), (.0915, -.081), (.0935, -.077), (.0915, -.071), (.076, -.068)], HELM, n=24)
    for i in range(6):
        a = 2 * PI * (i + .5) / 6 + PI / 2
        wingnut(b, C + Vector((.0885 * sin(a) * .98, -.114 + .003, .0885 * cos(a) * .98)), (0, 1, 0), 1.1, a)
    # ports left, right and above
    for s in (-1, 1):
        with aim(b, C + Vector((s * (R - .009), .012, 0)), C + Vector((s * R * 2, .016, 0)), PI / 2):
            port(b, .036, n=18)
    with aim(b, C + Vector((0, .066, .058)), C + Vector((0, .15, .14))):
        port(b, .024, 2, 16)
    # the front port stands open: this is the muzzle
    b.lathe(0, C.y, C.z, [(.057, .062), (.057, .098), (.054, .104), (.046, .108), (.0415, .104), (.0405, .07), (0, .068)], HELM, n=24, axis="z")
    for i in range(4):
        a = 2 * PI * (i + .5) / 4 + PI / 4 + PI / 2
        wingnut(b, (.0535 * cos(a), C.y + .0535 * sin(a), C.z + .102), (0, 0, 1), 1., a)
    b.tube([(0, C.y + (R * 1.03 + .0005) * sin(math.radians(a)), C.z + (R + .0005) * cos(math.radians(a))) for a in (90, 105, 120, 135, 150, 163)], .0034, HELM_D, n=5)
    # the throat the barrels roll into
    def hood(m, z, d, k, mat):
        P = [(-.056, .004), (-.056, .05), (-.044, .066), (.044, .066), (.056, .05), (.056, .004)]
        for (x0, u0), (x1, u1) in zip(P, P[1:]):
            m.faces([(x0 * k, u0 * k, z), (x1 * k, u1 * k, z), (x1, u1, z + d), (x0, u0, z + d)], [(0, 1, 2, 3)], mat, double=True)
        m.tube([(x * k, u * k, z) for x, u in P], .0052, HELM, n=6)
    hood(b, .118, .062, 1.06, HELM_D)
    # a pressure gauge on the throat, tipped toward whoever aims
    with aim(b, (0, .078, .15), (0, .088, .115)):
        b.lathe(0, -.012, 0, [(.0, 0), (.012, 0), (.0165, .006), (.0185, .02), (.0185, .025), (.0155, .025), (.015, .022)], HELM, n=14)
        b.cyl(0, .0225, 0, .0148, .0008, STRIPE, n=16)
        b.box(.003, .0235, -.0035, .0018, .0008, .013, OXIDE, bev=0, ry=.7)
        for i in range(7):
            a = -2.3 + i * 4.6 / 6
            b.box(.0118 * sin(a), .0233, .0118 * cos(a), .0014, .0006, .003, INK, bev=0, ry=a)
    # the rack: a bed, two rails that curl up at the back, and a ship's bracket under it
    b.box(0, -.0065, -.075, .082, .007, .42, DECK, bev=.0015)
    for i in range(7):
        b.box(0, .0, -.25 + i * .061 - .0305 + .03, .07, .003, .006, RIM, bev=0)
    for s in (-1, 1):
        rail = curve([(s * .0535, .012, .14), (s * .0535, .012, -.1), (s * .0535, .012, -.25), (s * .0535, .024, -.29), (s * .052, .05, -.3)], 3)
        strap(b, rail, .007, keys((0, .02), (.8, .02), (1, .014)), OXIDE, k=6, sq=.5)
        for z in (-.24, -.12, .0, .1):
            b.rod((s * .055, .012, z), (s * .0595, .012, z), .0048, RIM, 5)
            if z in (-.24, .0):
                b.box(s * .046, -.008, z, .02, .012, .016, DECK, bev=0)
    b.tube([(-.052, .05, -.3), (0, .051, -.301), (.052, .05, -.3)], .006, OXIDE, n=6)
    P = [(-.298, -.004), (-.305, -.06), (-.3, -.128)] + line([(-.283, -.132), (-.225, -.105), (-.15, -.066), (-.085, -.05), (-.03, -.05)], 3) + [(.03, -.034)] + line([(.1, -.034), (.14, -.045), (.158, -.075), (.166, -.128)], 3) + [(.19, -.128), (.19, -.004)]
    cut(b, DECK, lambda t: t.prism(P, .024, DECK, axis="x", bev=0), lambda t: [t.cyl(-.05, y, z, k, .1, DECK, n=11, axis="x") for y, z, k in ((-.063, -.262, .029), (-.05, -.202, .021), (-.038, -.158, .013))], bev=.0022)
    for y, z, k in ((-.063, -.262, .029), (-.05, -.202, .021), (-.038, -.158, .013)):
        for s in (-1, 1):
            ring(b, (s * .012, y, z), X, k + .002, .004, OXIDE, n=14, k=3)
    # butt: a canvas cushion with stitched bands
    strap(b, curve([(0, .036, -.312), (0, .0, -.32), (0, -.06, -.324), (0, -.115, -.318), (0, -.142, -.304)], 3), keys((0, .05), (.5, .056), (1, .042)), keys((0, .02), (.5, .028), (1, .02)), CANVAS, k=8)
    for y, z, w in ((.012, -.3185, .055), (-.055, -.3235, .0585), (-.12, -.3155, .05)):
        strap(b, [(0, y + .007, z), (0, y - .007, z - .0005)], w, .0315, HELM_D, k=8)
    # grip in canvas wound crosswise
    loft(b, [(0, -.028, .001, .017, .023), (0, -.058, -.009, .017, .0205), (0, -.09, -.018, .0185, .0215), (0, -.12, -.027, .02, .023)], CANVAS, n=12, step=2)
    for y, z, w in ((-.05, -.0065, .0182), (-.085, -.0165, .0193)):
        loft(b, [(0, y, z, w, w + .004), (0, y - .009, z - .0027, w + .0003, w + .0043)], HELM_D, n=12, step=1)
    loft(b, [(0, -.119, -.0265, .0215, .025), (0, -.127, -.0295, .0215, .025), (0, -.131, -.0305, .016, .018)], HELM, n=12, step=1)
    trigger(b, .052, -.032, OXIDE, HELM_D, z1=.112, low=-.082)
    # air hose from the helmet round under the fist to the stock
    H = curve([(.052, -.045, .172), (.064, -.09, .125), (.066, -.15, .055), (.058, -.178, -.03), (.046, -.165, -.12), (.03, -.128, -.19), (.013, -.1, -.215)], 5)
    sweep(b, H, oval(1, 1, 7), RUB, scale=lambda t: .0118 if round(t * (len(H) - 1)) % 2 else .0092, soft=20)
    for i in (0, len(H) - 2):
        p, q = Vector(H[i]), Vector(H[i + 1])
        d = (q - p).normalized()
        b.rod(p - d * .008, p + d * .02, .0145, HELM, 8)
    # a valve wheel by the collar, turned to let the next one go
    v = g.part("valve", (.088, -.05, .2), dict(kind="spin", axis="x", idle=0, fire=2.5))
    b.rod((.06, -.045, .21), (.09, -.05, .2), .0085, HELM_D, 8)
    ring(v, (.016, 0, 0), X, .021, .0044, OXIDE, n=14, k=4)
    for i in range(2):
        a = PI / 2 * i
        v.rod((.016, .02 * sin(a), .02 * cos(a)), (.016, -.02 * sin(a), -.02 * cos(a)), .003, OXIDE, 4)
    boss(v, .0, 0, 0, [(.005, 0), (.005, .016), (.0075, .016), (.006, .021), (0, .021)], HELM, 1, n=8)
    # the window of the front port, thrown open on its hinge
    h = Vector((-.06, C.y, C.z + .1))
    b.rod(h + Vector((.001, -.016, 0)), h + Vector((.001, .016, 0)), .0055, HELM_D, 8)
    w = g.part("window", tuple(h), dict(kind="swing", axis="y", angle=-.5, time=.5))
    di, no = Vector((-.8, 0, .6)), Vector((.6, 0, .8))
    w.rod((0, -.007, 0), (0, .007, 0), .007, HELM, 8)
    w.rod((0, 0, 0), di * .02, .006, HELM, 6)
    with aim(w, di * .056 - no * .002, di * .056 + no):
        port(w, .034, 3, 16)
        w.lathe(0, -.0125, 0, [(0, 0), (.0412, .0), (.0415, .002)], HELM_D, n=16)
    # the charge that is up
    c = g.part("charge", (0, C.y, .33), dict(kind="pull", by=[0, 0, -.03]))
    charge(c, .036, .05, .03)
    x = g.loose("x_harpoon")
    charge(x, .088, .28, 0)
    # barrels
    q = g.part("kegs", (0, .03, -.06), dict(kind="slide", by=[0, 0, .061], back=.7))
    for i in range(6):
        with q.at(0, 0, -.19 + i * .061):
            keg(q, .0285, .045)
