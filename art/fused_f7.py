"""Fused guns: Needlepoint, Cloudburst, Water Bomb, Bath Time, Skittle Alley."""
import random

from fuse_lib import *


def smooth(a, b, t):
    t = max(0, min(1, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def leaf(m, p, d, up, L, w, mat, rib=None, droop=.25, th=.0022, n=6):
    """A leaf from p along d, its face toward up: folded a little at the rib, the tip hanging"""
    p, d, up = Vector(p), Vector(d).normalized(), Vector(up)
    up = (up - d * up.dot(d)).normalized()
    s = d.cross(up)
    top, mid = [], []
    for i in range(n + 1):
        t = i / n
        c = p + d * L * t - up * L * droop * t * t
        h = w * (sin(PI * t ** .72) ** .85 if 0 < t < 1 else .06)
        top.append((c + s * h + up * h * .28, c, c - s * h + up * h * .28))
        mid.append(c)
    vs, fs = [], []
    for a, c, b in top:
        vs += [a, c, b, b - up * th, c - up * th * 1.4, a - up * th]
    for i in range(n):
        for j in range(6):
            q = (j + 1) % 6
            fs.append((i * 6 + j, i * 6 + q, i * 6 + 6 + q, i * 6 + 6 + j))
    fs += [tuple(range(6)), tuple(range(n * 6, n * 6 + 6))]
    solid(m, vs, fs, mat, 25)
    if rib:
        m.tube([c + up * .0006 for c in mid], .0016, rib, n=4, r2=.0006)


# ================================================================ Needlepoint: a rose half stitched on a round frame, and two long needles that go through the linen
BEECH = M("dba469", .42, 0, vary=.16, scale=8, streak=.2, edge="f8d8a6")
BEECH_D = M("b4763f", .45, 0, vary=.16, scale=8, streak=.2, edge="e4b27a")
LINEN = M("f1e8d2", .88, 0, vary=.05, scale=40, edge="fff8e8")
STEMG = M("5f9a3c", .3, .08, edge="c4e696", vary=.05)
STEMD = M("3f742e", .4, .05, edge="98c873", vary=.06)
ROSE = [M(c, .62, 0, vary=.05, edge=c) for c in ("a51538", "cf2547", "e8486a", "f58aa0", "fcc3cc")]
LEAFS = [M(c, .62, 0, vary=.05, edge=c) for c in ("3c7a34", "6fa53f", "a3c65a")]
GOLDT = M("f2b730", .5, .1, edge="ffe390")
BERRY = M("d5283a", .7, 0, edge="f26a70", vary=.07, scale=14)
PEARL = M("fbf3e6", .2, 0, edge="ffffff")
NEEDLE = M("c7d2d8", .26, .5, edge="ffffff")

NC, NL, NR = Vector((0, .085, .3)), math.radians(46), .155


def hoop_at(u, v, w=0.):
    """A place on the leaning frame: across, up the linen, out of it"""
    return NC + Vector((u, v * cos(NL) + w * sin(NL), -v * sin(NL) + w * cos(NL)))


def satin(m, base, edge, mats, z=.0016, h=.0028, back=0.):
    """Satin stitch: threads side by side from the points of base to the points of edge, each a little ridge"""
    n = len(edge) - 1
    for k in range(n):
        a0, a1 = Vector((*base(k / n), 0)), Vector((*base((k + 1) / n), 0))
        b0, b1 = Vector((*edge[k], 0)), Vector((*edge[k + 1], 0))
        up = Vector((0, 0, h))
        o = Vector((0, 0, z))
        c, d = (a0 + a1) / 2, (b0 + b1) / 2
        q = c.lerp(d, .55)
        vs = [a0 + o, a1 + o, b0 + o, b1 + o, c + o + up * .7, q + o + up * 1.25, d + o + up * .35]
        F = [(0, 4, 5), (0, 5, 2), (2, 5, 6), (4, 1, 5), (1, 3, 5), (5, 3, 6)]
        if (a1 + b1 - a0 - b0).cross(d - c).z < 0:
            F = [f[::-1] for f in F]
        m.faces(vs, F, mats[k % len(mats)], soft=30)


def petal(m, c, a, r0, r1, wide, mats, z, n=7):
    """A petal that opens from r0 to r1 in the direction a, wide in radians, with a dip in the middle of its edge"""
    e = []
    for k in range(n + 1):
        t = 2 * k / n - 1
        r = r1 * (1 - .3 * abs(t) ** 2.6 - .05 * math.exp(-(t * 3.2) ** 2))
        e.append((c[0] + r * cos(a + t * wide), c[1] + r * sin(a + t * wide)))
    satin(m, lambda t: (c[0] + r0 * cos(a + (2 * t - 1) * wide * .8), c[1] + r0 * sin(a + (2 * t - 1) * wide * .8)), e, mats, z)


def sewn_leaf(m, p, a, L, w, z=.0012):
    """Two rows of slanting stitches that meet at the rib"""
    d, s = Vector((cos(a), sin(a))), Vector((-sin(a), cos(a)))
    p = Vector(p)
    n = 5
    for sd, mt in ((1, LEAFS[1:]), (-1, LEAFS[:2])):
        e = [tuple(p + d * L * min(1, (k / n) * .9 + .1) + s * sd * w * (sin(PI * (k / n) ** .8) if 0 < k < n else 0)) for k in range(n + 1)]
        satin(m, lambda t: tuple(p + d * L * t * .86), e, mt, z, .002)


def spool(m, thread, r=.016, h=.044, wood=BEECH_D):
    m.lathe(0, 0, 0, [(0, 0), (r, 0), (r, .005), (r * .62, .009), (r * .62, h - .009), (r, h - .005), (r, h), (r * .3, h), (r * .3, h - .003), (0, h - .003)], wood, n=11)
    m.lathe(0, .008, 0, [(r * .6, 0)] + [(r * (.9 if i % 2 else .8), (h - .016) * (i + .5) / 6) for i in range(6)] + [(r * .6, h - .016)], thread, n=10, soft=25)


@fused("crossbow+treadle", muzzle=[[.026, .035, .5], [-.026, .035, .5]], L=dict(p=[0, -.026, .165]), sight=[0, .222, .03], butt=[0, -.012, -.345], mag=[0, .075, .1], off=[.13, .1, -.02], act=[0, .05, .15], back=[0, .05, .05],
       junk=[[.024, .0, -.1], [-.024, .0, -.1], [0, -.048, .25], [0, .038, -.12]],
       flash=dict(kind="spit", col="#ffd9dc", size=.28), line="#e8486a", fx=[dict(kind="spark", at=[0, .035, .37], when="fire", col="#f5a0b0", n=4)])
def needlepoint(g):
    b = g.body
    # a rose's stem for a stock: thick at the hand, slender on its way under the frame
    def stem(t):
        loft(t, [(0, -.012, -.255, .013, .014), (0, -.006, -.17, .0135, .018), (0, .003, -.075, .018, .026), (0, .002, .02, .024, .031), (0, -.002, .1, .021, .026), (0, -.012, .2, .016, .018), (0, -.032, .31, .0145, .014), (0, -.052, .4, .016, .013), (0, -.055, .425, .013, .012)], STEMG, n=16, p=2.3)
        loft(t, [(0, -.01, -.008, .017, .026), (0, -.036, -.016, .0165, .022)], STEMG, n=12, step=2)
    cast(b, STEMG, stem, voxel=.0045, tris=760)
    strap(b, [(0, .0325, -.05), (0, .035, .02), (0, .0265, .1), (0, .012, .175)], keys((0, .02), (.3, .032), (1, .02)), .006, BRASS, k=8)
    # the grip is a skein of rose silk, held by two paper bands
    G = curve([(0, -.03, -.0165), (0, -.075, -.027), (0, -.12, -.042)], 3)
    vs, fs, n = [], [], 20
    for i, p in enumerate(G):
        t = i / (len(G) - 1)
        k = (.92 + .16 * sin(PI * smooth(.0, 1, t))) * (1 - .35 * smooth(.88, 1, t))
        for j in range(n):
            a = 2 * PI * j / n + t * .9
            r = k * (1.05 if j % 2 else .93)
            vs.append((.0165 * r * cos(a), p[1], p[2] + .0235 * r * sin(a)))
    for i in range(len(G) - 1):
        for j in range(n):
            fs.append((i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j))
    fs += [tuple(range(n)), tuple(range((len(G) - 1) * n, len(G) * n))]
    solid(b, vs, fs, ROSE[1], 20)
    for y, z, c in ((-.05, -.0208, INK), (-.107, -.0375, INK)):
        strap(b, [(0, y + .007, z + .002), (0, y - .007, z - .002)], .0385, .053, c, k=14)
        strap(b, [(0, y + .0015, z + .0005), (0, y - .0015, z - .0005)], .0395, .054, GOLDT, k=14)
    # tendril round the trigger, with a leaf
    b.tube(curve([(0, -.024, .098), (0, -.05, .098), (0, -.066, .08), (0, -.068, .055), (0, -.06, .03), (0, -.05, .016), (0, -.046, .003)], 3), .0036, STEMD, n=6)
    b.tube(curve([(0, -.062, .088), (0, -.074, .1), (0, -.072, .115), (0, -.06, .117), (0, -.057, .107), (0, -.063, .104)], 3), .0028, STEMD, n=5, r2=.0014)
    side_loft(b, line([(.05, -.022), (.047, -.036), (.0485, -.047), (.055, -.056)], 3), oval(.004, .0036, 6), BRASS)
    # the strawberry at the end of it, stuffed with emery, for pins and for the shoulder
    with b.at(0, -.012, -.262, rx=PI):
        b.lathe(0, 0, 0, [(0, -.006), (.026, -.004), (.042, .008), (.0475, .025), (.045, .045), (.036, .065), (.022, .08), (.009, .087), (0, .088)], BERRY, n=16, axis="z")
        for row, (z, r) in enumerate(((.016, .0455), (.033, .0472), (.05, .043), (.066, .0352))):
            for i in range(7):
                a = 2 * PI * (i + .5 * (row % 2)) / 7
                with b.at(r * cos(a), r * sin(a), z, rz=a):
                    b.faces([(.002, 0, .005), (.0005, .0028, 0), (.002, 0, -.005), (.0005, -.0028, 0)], [(0, 2, 1), (0, 3, 2)], GOLDT, soft=80)
        for i in range(6):
            a = 2 * PI * i / 6 + .5
            o = Vector((cos(a), sin(a), 0))
            leaf(b, o * .008 + Z * -.008, o + Z * .12, -Z, .05, .0145, STEMG, None, droop=-.42, n=4)
    for x, y, z, q in ((.018, .034, -.285, .024), (-.014, .036, -.3, .032), (.004, .034, -.272, .018)):
        d = Vector((x * 1.2, .03, -.012)).normalized()
        b.rod((x, y - .01, z), Vector((x, y, z)) + d * q, .0011, NEEDLE, 4)
        b.ball(*(Vector((x, y, z)) + d * q), .0058, (PEARL, GOLDT, PEARL)[int(q * 1000) % 3], sub=1)
    # leaves where the stem turns
    leaf(b, (.01, .004, -.165), (.75, .5, -.4), (-.2, 1, .1), .075, .02, STEMG, STEMD, droop=.3)
    leaf(b, (-.01, .0, -.135), (-.75, .45, -.45), (.2, 1, .1), .07, .019, STEMG, STEMD, droop=.3)
    leaf(b, (.006, -.03, .262), (.6, -.65, .25), (.3, .5, .8), .06, .017, STEMG, STEMD, droop=.25)
    # beech sleeve for the other hand, turned like a bobbin
    with b.at(0, -.009, .165, rx=math.radians(6)):
        b.lathe(0, 0, -.056, [(.018, 0), (.0265, .001), (.0275, .006), (.0245, .012), (.0225, .02), (.0245, .056), (.0225, .092), (.0245, .1), (.0275, .106), (.0265, .111), (.017, .112)], BEECH, n=16, axis="z")
        for z in (-.036, .036):
            b.torus(0, 0, z, .0232, .0017, ROSE[1], n=16, k=4, axis="z")
    # the frame: linen stretched between two rings of bent beech
    with b.at(*NC, rx=-NL):
        b.lathe(0, 0, 0, [(NR - .012, .0045), (NR - .02, .001), (0, 0)], LINEN, n=28, axis="z")
        b.lathe(0, 0, 0, [(0, -.0012), (NR - .012, -.0012)][::-1], LINEN, n=28, axis="z")
        b.lathe(0, 0, -.0095, [(NR - .013, .0), (NR - .004, 0), (NR - .004, .0215), (NR - .0065, .0235), (NR - .0125, .0235), (NR - .013, .0)], BEECH_D, n=32, axis="z", soft=30)
        b.lathe(0, 0, -.0095, [(NR - .003, 0), (NR + .0065, 0), (NR + .009, .003), (NR + .009, .016), (NR + .0065, .019), (NR - .003, .019), (NR - .003, 0)], BEECH, n=32, axis="z", soft=30)
        # the cloth gathered behind it
        vs, fs, n = [], [], 32
        for i in range(n):
            a = 2 * PI * i / n
            q = .008 * (1 if i % 2 else -1)
            vs += [((NR - .003) * cos(a), (NR - .003) * sin(a), -.006), ((NR + .004 + q * .5) * cos(a), (NR + .004 + q * .5) * sin(a), -.02), ((NR - .004 + q * 1.2) * cos(a + .02), (NR - .004 + q * 1.2) * sin(a + .02), -.034 - .004 * sin(a * 3))]
        for i in range(n):
            j = (i + 1) % n
            for k in range(2):
                fs.append((i * 3 + k, j * 3 + k, j * 3 + k + 1, i * 3 + k + 1))
        b.faces(vs, fs, LINEN, soft=60, double=True)
        # clamp with its thumbscrew
        t = math.radians(52)
        with b.at(NR * cos(t), NR * sin(t), 0, rz=t):
            b.box(.0105, -.0075, 0, .005, .015, .021, BRASS, bev=.0015)
            for y in (-.0105, .0055):
                b.box(.018, y, 0, .018, .005, .017, BRASS, bev=.0015)
            b.cyl(.0205, -.022, 0, .0032, .04, BRASS_D, n=8)
            b.cyl(.0205, -.027, 0, .0062, .005, BRASS_D, n=6)
            b.box(.0205, .016, 0, .021, .013, .004, BRASS, bev=.0015)
        # cross stitch all round
        N = 25
        for i in range(N):
            a = 2 * PI * i / N
            r = NR - .0245
            c, s = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
            for q in (1, -1):
                u = (c + s * q).normalized() * .0062
                v = Vector((-u.y, u.x, 0)) * .26
                p = c * r + Z * (.0018 + (.0008 if q > 0 else 0))
                b.faces([p - u - v, p + u - v, p + u + v, p - u + v], [(0, 1, 2, 3)], ROSE[1] if i % 5 == 0 else LEAFS[0])
        # the rose
        c = (0, .03)
        for i in range(5):
            petal(b, c, PI / 2 + 2 * PI * (i + .5) / 5, .03, .077, .63, [ROSE[1], ROSE[2]], .001, 7)
        for i in range(5):
            petal(b, c, PI / 2 + 2 * PI * i / 5, .018, .054, .64, [ROSE[3], ROSE[4]], .0036, 6)
        for i in range(4):
            petal(b, c, .4 + 2 * PI * i / 4, .006, .033, .8, [ROSE[0], ROSE[1]], .0062, 5)
        for i in range(3):
            petal(b, c, 1.2 + 2 * PI * i / 3, .001, .0165, 1.0, [ROSE[3], ROSE[4]], .0088, 4)
        for i in range(5):
            a = 2 * PI * i / 5
            b.ball(c[0] + .0052 * cos(a), c[1] + .0052 * sin(a), .0125, .0026, GOLDT, sub=1)
        # leaves, a bud on each side
        for s in (1, -1):
            f = lambda a: a if s > 0 else PI - a
            sewn_leaf(b, (s * .04, -.026), f(-.45), .068, .017)
            sewn_leaf(b, (s * .03, -.04), f(-1.02), .05, .0145)
            b.tube([hq + Z * .0015 for hq in (Vector((s * .058, .062, 0)), Vector((s * .078, .068, 0)), Vector((s * .092, .06, 0)))], .0016, LEAFS[0], n=4)
            petal(b, (s * .09, .061), f(-.5), .001, .02, .7, [ROSE[2], ROSE[3]], .001, 5)
        # where the needles go in
        for x in (-.026, .026):
            b.lathe(x, (.035 - NC.y) / cos(NL), .0, [(.0125, .0012), (.011, .0032), (.0075, .0012)], GOLDT, n=12, axis="z")
    # limbs of the bow: bent round the foot of the frame, and out past it
    def limb(s):
        P = [hoop_at(s * (NR + .012) * sin(q), -(NR + .012) * cos(q)) for q in (.12, .4, .7, 1.0)] + [Vector((s * .186, .075, .287)), Vector((s * .222, .094, .243)), Vector((s * .244, .108, .205)), Vector((s * .262, .125, .2)), Vector((s * .27, .138, .21))]
        strap(b, curve(P, 3), keys((0, .024), (.5, .022), (1, .009)), keys((0, .011), (.45, .012), (1, .008)), BEECH_D, side=(0, sin(NL), cos(NL)), k=8)
        for q in (.62,):
            p = hoop_at(s * (NR + .006) * sin(q), -(NR + .006) * cos(q))
            d = hoop_at(s * cos(q), sin(q)) - NC
            with aim(b, p - d * .006, p + d * .006):
                b.cyl(0, 0, 0, .0205, .012, ROSE[1], n=10)
        t = Vector((s * .243, .107, .206))
        ring(b, t, (s * .4, .3, -.9), .0085, .0026, ROSE[1], n=10, k=5)
        h = g.part("cord%d" % (s > 0), tuple(t), dict(kind="swing", axis="y", angle=s * .32, time=.25))
        h.rod((0, 0, 0), Vector((s * .002, .037, .058)) - t, .0026, ROSE[1], 5)
    mirror(limb)
    # foot of the frame, a brass shoe over the stem's end
    p = hoop_at(0, -NR)
    b.box(0, p.y - .016, p.z, .034, .02, .03, BRASS, bev=.004, rx=-NL)
    screw(b, p + Vector((0, -.004, .0205)) , (0, sin(-.2), 1), .006, BRASS_D)
    # the catch, and two spools on their pins
    b.box(0, .03, .03, .03, .016, .022, BRASS, bev=.004)
    b.cyl(-.019, .038, .034, .005, .038, BRASS_D, n=8, axis="x")
    strap(b, [(-.04, .032, -.022), (0, .034, -.022), (.04, .032, -.022)], .016, .006, BRASS, side=Z, k=8)
    for s, c in ((1, ROSE[2]), (-1, LEAFS[1])):
        b.cyl(s * .032, .034, -.022, .0024, .056, NEEDLE, n=6)
        b.ball(s * .032, .092, -.022, .0042, BRASS, sub=1)
        w = g.part("spool%d" % (s > 0), (s * .032, .038, -.022), dict(kind="spin", axis="y", idle=0, fire=5))
        spool(w, c)
    # the needles, each with its thread
    for s, c in ((1, ROSE[2]), (-1, LEAFS[1])):
        q = g.part("needle%d" % (s > 0), (s * .026, .035, .5), dict(kind="pull", by=[0, 0, -.05]))
        q.lathe(0, 0, -.375, [(.0035, 0), (.006, .02), (.0062, .16), (.0052, .27), (.0028, .35), (0, .378)], NEEDLE, n=10, axis="z")
        q.tube([(.0, .0042 * sin(a) , -.391 + .024 * cos(a)) for a in [2 * PI * k / 10 for k in range(10)]], .0027, BRASS, n=4, closed=True)
        T = curve([(0, 0, -.398), (s * .006, .02, -.43), (s * .02, .05, -.452), (s * .022, .055, -.49), (s * .007, .03, -.51)], 3)
        q.tube(T, .0022, c, n=4)
        t = g.part("tail%d" % (s > 0), (s * .03, .032, .112), dict(kind="lag", axis="z", angle=.35))
        t.tube(curve([(0, 0, 0), (s * .02, .004, .006), (s * .034, -.03, .01), (s * .03, -.075, .0), (s * .042, -.12, .012), (s * .036, -.15, .0)], 3), .0022, c, n=4)


# ================================================================ Cloudburst: a rain butt of red cedar on the pipe that drains a roof, and a shower rose as wide as a plate
RAIN = M("7f9db0", .34, .08, edge="d3e6f0", vary=.05)
RAIND = M("4d6b80", .4, .08, edge="9dbccd", vary=.05)
CEDAR = [M(c, .8, 0, vary=.18, scale=10, streak=.3, edge="f3b083") for c in ("c96a38", "b95c2f", "d57a45")]
CEDARD = M("7a3a1f", .7, 0, vary=.15, scale=8, streak=.3, edge="b96f47")
ROSEB = M("f2bb4e", .32, .4, edge="fff0bd", vary=.04)
WATER = Mat("49a9e6", .08, .05, glow=.16, wear=0, dirt=0, vary=.08, scale=20)
DROP = Mat("7cc8f2", .06, .05, glow=.2, wear=0, dirt=0, vary=.04)
CLOUDW = M("f0f3f2", .35, 0, edge="ffffff", vary=.02)
TWINE = M("2f3d52", .8, 0, vary=.12, scale=30, edge="70839c")


def drop_of(m, p, r, mat, up=Y, n=8):
    """A drop of water: round below, drawn to a point above"""
    with aim(m, p, Vector(p) + Vector(up)):
        m.lathe(0, 0, 0, [(0, -r), (r * .72, -r * .7), (r, 0), (r * .72, r * .75), (r * .3, r * 1.6), (0, r * 2.3)], mat, n=n, soft=70)


def staves(m, r, h, belly, n, mats, th=.009, gap=.1, rows=4):
    """A barrel of n staves standing on 0,0,0"""
    f = lambda t: r + belly * (1 - (2 * t - 1) ** 2)
    for i in range(n):
        a0, a1 = 2 * PI * (i + gap / 2) / n, 2 * PI * (i + 1 - gap / 2) / n
        am = (a0 + a1) / 2
        vs, fs = [], []
        for k in range(rows + 1):
            t = k / rows
            q = f(t)
            for a, e in ((a0, 0), (am, .0012), (a1, 0)):
                vs.append(((q + e) * sin(a), h * t, (q + e) * cos(a)))
            for a in (a1, a0):
                vs.append(((q - th) * sin(a), h * t, (q - th) * cos(a)))
        for k in range(rows):
            for j in range(5):
                q = (j + 1) % 5
                if j == 3:
                    continue
                fs.append((k * 5 + j, k * 5 + q, k * 5 + 5 + q, k * 5 + 5 + j))
        fs += [(0, 1, 2, 3, 4), tuple(rows * 5 + j for j in range(5))]
        m.faces([tuple(v) for v in vs], fs[:-2] + [fs[-2][::-1], fs[-1]], mats[(i * 5 + i // 3) % len(mats)], soft=35)
    return f


BZ, BY, BT = .088, -.012, math.radians(7)


@fused("hose+scattergun", muzzle=[0, .08, .5], L=dict(p=[0, -.026, .232]), sight=[0, .225, .02], butt=[0, -.045, -.335], mag=[.03, .19, .1], off=[.15, .1, .02], act=[.0, -.026, .232],
       junk=[[.031, .012, .3], [-.031, .012, .3], [0, .03, -.12], [0, -.046, .1]],
       flash=dict(kind="fan", col="#a8dcff", size=.6), line="#7cc8f2",
       fx=[dict(kind="drip", at=[.05, -.03, .49], when="always", col="#7cc8f2", n=1), dict(kind="drip", at=[0, .02, .5], when="fire", col="#a8dcff", n=8), dict(kind="drip", at=[0, .16, .1], when="reload", col="#7cc8f2", n=3)])
def cloudburst(g):
    b = g.body
    # rain head for a stock: the neck is a pipe, the end the box that takes the water from the gutter
    def shell(t):
        loft(t, [(0, .002, .03, .024, .026), (0, .0, -.03, .019, .021), (0, -.004, -.1, .0165, .02), (0, -.013, -.165, .017, .023), (0, -.022, -.21, .0185, .032), (0, -.032, -.245, .0215, .052), (0, -.038, -.275, .025, .069), (0, -.04, -.3, .027, .076)], RAIN, n=20, p=3.4)
        # a dish for the barrel, and the block the two pipes start from
        with t.at(0, BY, BZ, rx=BT):
            t.lathe(0, -.026, 0, [(0, 0), (.03, 0), (.055, .01), (.07, .026), (.072, .038), (0, .038)], RAIN, n=24)
        t.box(0, -.028, .14, .078, .05, .07, RAIN, bev=.012)
    cast(b, RAIN, shell, voxel=.0045, tris=740)
    # steps of the cornice, and the grid that keeps the leaves out
    for z, w, h, d, c in ((-.304, .066, .166, .013, RAIN), (-.317, .076, .18, .014, RAIND), (-.329, .068, .168, .012, RAIN)):
        b.box(0, -.041 - h / 2, z, w, h, d, c, bev=.004)
    b.box(0, -.041 - .073, -.3355, .052, .146, .003, HOLE, bev=0)
    for k in range(5):
        b.box(0, -.0385 + .029 * (k - 2) - .005, -.3365, .054, .006, .0045, ROSEB, bev=0)
    # on each side a cloud, and rain
    def cloud(s):
        with b.at(s * .0258, -.022, -.272, ry=s * PI / 2, s=1.0):
            for x, y, r in ((-.02, 0, .0125), (-.003, .009, .0165), (.017, .001, .0125), (.004, -.004, .012), (-.008, -.004, .011)):
                b.lathe(x, y, 0, [(r, 0), (r * .9, .0035), (r * .5, .0052), (0, .0056)], CLOUDW, n=11, axis="z", soft=70)
        for z, y in ((-.258, -.058), (-.272, -.068), (-.286, -.056)):
            drop_of(b, (s * .0268, y - .0, z), .0048, DROP, up=(0, 1, .25), n=6)
    mirror(cloud)
    # the neck is bound with tarred twine
    b.lathe(0, -.002, -.105, [(.0195, 0)] + [(.0222 if i % 2 else .0202, .0062 * i + .002) for i in range(13)] + [(.019, .081)], TWINE, n=12, axis="z", soft=25)
    for z in (-.111, -.026):
        b.lathe(0, -.002, z, [(.019, 0), (.0245, .001), (.0245, .007), (.019, .008)], ROSEB, n=16, axis="z", soft=25)
    trigger(b, .048, -.022, ROSEB, None)
    side_loft(b, line([(.108, -.024), (.112, -.05), (.094, -.074), (.062, -.078), (.03, -.064), (.012, -.036), (.004, -.02)], 3), oval(.0058, .003, 6), ROSEB)
    # the butt: staves of cedar in hoops of copper
    with b.at(0, BY, BZ, rx=BT):
        f = staves(b, .063, .165, .0115, 16, CEDAR)
        b.cyl(0, .004, 0, .06, .125, CEDARD, n=16)
        for y in (.018, .058, .108, .147):
            t = (y + .004) / .165
            r0, r1 = f(t - .025), f(t + .025)
            b.lathe(0, y, 0, [(r0 - .001, -.001), (r0 + .0028, 0), (r1 + .0028, .0085), (r1 - .001, .0095)], COPPER, n=20, soft=25)
            for q in (.35, .55):
                b.ball((r0 + .003) * sin(q + PI / 2), y + .0042, (r0 + .003) * cos(q + PI / 2), .0026, COPPER, sub=0)
        b.lathe(0, .138, 0, [(.058, 0), (.03, .001), (0, .0)], WATER, n=20)
        # the glass that shows how much is in it
        with b.at(ry=PI + .5):
            x = .0785
            for y in (.03, .122):
                b.cyl(.06, y, .0, .0055, .022, ROSEB, n=8, axis="x")
                b.lathe(x + .003, y - .0075, 0, [(.0045, 0), (.0072, .002), (.0072, .013), (.0045, .015)], ROSEB, n=10)
            b.cyl(x + .003, .036, 0, .0045, .05, WATER, n=8)
            b.cyl(x + .003, .086, 0, .0045, .031, CLOUDW, n=8)
    # its lid, hinged at the back
    hy, hz = .168, -.062
    p = Vector((0, BY + hy * cos(BT) - hz * sin(BT), BZ + hy * sin(BT) + hz * cos(BT)))
    l = g.part("lid", tuple(p), dict(kind="open", axis="-x", angle=1.35, when="reload"))
    with l.at(rx=BT):
        for i in range(6):
            x0, x1 = -.0675 + .0225 * i + .0006, -.0675 + .0225 * (i + 1) - .0006
            c = lambda x: math.sqrt(max(0, .0675 ** 2 - x * x))
            xs = [x0, (x0 + x1) / 2, x1]
            l.prism([(x, .062 + c(x)) for x in xs] + [(x, .062 - c(x)) for x in xs[::-1]], .009, CEDAR[(i * 2) % 3], axis="y", bev=0)
        l.box(0, .009, .062, .1, .005, .016, COPPER, bev=.0015)
        l.cyl(-.022, .0035, .0, .005, .044, COPPER, n=8, axis="x")
        l.tube(curve([(-.02, .011, .062), (-.02, .026, .062), (0, .032, .062), (.02, .026, .062), (.02, .011, .062)], 3), .0036, ROSEB, n=6)
    # two downpipes with a swan's bend
    def pipe(s):
        x = s * .0225
        P = [(x, -.002, .165)] + curve([(x, -.004, .29), (x, -.004, .322), (x, .01, .349), (x * .95, .05, .361), (x * .8, .076, .381), (x * .6, .08, .42)], 3)
        b.tube(P, .0195, RAIN, n=12)
        for z in (.172, .305):
            b.lathe(x, -.002, z, [(.0195, 0), (.0238, .001), (.0238, .015), (.0195, .016)], RAIND, n=12, axis="z", soft=30)
        with aim(b, P[8], P[10]):
            b.lathe(0, -.004, 0, [(.0195, 0), (.0228, .001), (.0228, .008), (.0195, .009)], RAIND, n=12, soft=30)
        # brackets like leaves off a wet plane tree
        o = Vector((x + s * .02, -.0, .334))
        for a, L, w in ((0, .044, .013), (.8, .032, .01), (-.8, .032, .01)):
            leaf(b, o, (s * .32, .9 * sin(a) + .1, cos(a) * .75), (s, 0, -.2), L, w, ROSEB, None, droop=.12, n=4)
    mirror(pipe)
    b.box(0, -.024, .327, .07, .044, .009, ROSEB, bev=.003)
    # cedar slats for the other hand: they run back and forth
    f = g.part("pump", (0, -.004, .238), dict(kind="slide", by=[0, 0, -.045], back=.4))
    for i in range(9):
        a = PI * (.94 + 1.12 * i / 8)
        c, s = cos(a), sin(a)
        f.box(.049 * c, .031 * s, 0, .0155, .009, .096, CEDAR[i % 3], bev=.0022, rz=a - PI / 2)
    for z in (-.034, .034):
        P = [(.0545 * cos(PI * (.94 + 1.12 * i / 12)), .0365 * sin(PI * (.94 + 1.12 * i / 12)) + .0, z) for i in range(13)]
        strap(f, P, .009, .003, COPPER, side=Z, k=6)
    # the rose: neck, flare, rolled rim
    b.lathe(0, .08, .4, [(.0, .0), (.033, .0), (.036, .004), (.036, .013), (.03, .017), (.027, .026), (.03, .038), (.042, .05), (.066, .062), (.094, .07), (.108, .0745), (.112, .079), (.112, .086), (.108, .09), (.1, .089)], ROSEB, n=28, axis="z", soft=35)
    for r, z in ((.052, .0565), (.083, .0675)):
        b.torus(0, .08, .4 + z, r, .0022, ROSEB, n=24, k=3, axis="z")
    q = g.part("rose", (0, .08, .487), dict(kind="spin", axis="z", idle=.04, fire=1.6))
    dome = lambda r: .02 * (1 - (r / .103) ** 2)
    q.lathe(0, 0, 0, [(.104, -.003), (.103, .0)] + [(r, dome(r)) for r in (.08, .055, .028)] + [(0, .02)], ROSEB, n=28, axis="z", soft=60)
    q.torus(0, 0, .0012, .1, .003, ROSEB, n=24, k=3, axis="z")
    for r, n in ((.016, 5), (.038, 11), (.061, 17), (.084, 23)):
        z, sl = dome(r), 2 * .02 * r / .103 ** 2
        for i in range(n):
            a = 2 * PI * i / n + r * 9
            o = Vector((cos(a), sin(a), 0))
            nn = (o * sl + Z).normalized()
            u = Vector((-sin(a), cos(a), 0))
            v = nn.cross(u)
            c = o * r + Z * (z + .0006)
            q.faces([c + (u * cos(2 * PI * j / 6) + v * sin(2 * PI * j / 6)) * .0046 for j in range(6)], [tuple(range(6))], HOLE)
    # what still hangs from it
    for a, r, d in ((-1.3, .098, .011), (-1.75, .101, .008), (-2.25, .1, .01), (-.75, .1, .008)):
        drop_of(b, (r * 1.1 * cos(a), .08 + r * 1.12 * sin(a) - d, .483), d, DROP, n=8)


# ================================================================ Water Bomb: six full balloons on a soda siphon, and a tap that fills the next one
CHROME = M("dcebf5", .1, .22, edge="ffffff", vary=.03, grad=(.42, 1.12))
CHROMED = M("7d9bb4", .22, .45, edge="e6f2fa", grad=(.6, 1.15))
SODA = Mat("1d5fd0", .1, .05, glow=.1, wear=0, dirt=0, vary=.1, scale=6)
SODAL = Mat("4f94f2", .1, .05, glow=.14, wear=0, dirt=0, vary=.06)
SHINE = Mat("ffffff", .1, 0, glow=.35, wear=0, dirt=0, vary=0)
FROST = M("e6f0fa", .7, 0, vary=.02)
RUBP = M("f4e9d6", .6, 0, edge="fffaf0", vary=.03)


def candy(c, e):
    return Mat(c, .13, 0, glow=.1, wear=0, dirt=0, vary=.05, scale=6, edge=e, ao=.6)


PINK, YEL, AQUA, TANG, LILAC, LIME = [candy(*q) for q in (("ff3f8e", "ffa3c8"), ("ffd021", "fff0a0"), ("16c4cf", "a5f3f5"), ("ff7a1f", "ffc496"), ("9a5be8", "d5b8ff"), ("86d32c", "d2f59a"))]
BAL = [(0, .0), (.115, .012), (.09, .05), (.12, .13), (.36, .28), (.72, .54), (.95, .85), (1, 1.15), (.93, 1.5), (.74, 1.79), (.42, 1.98), (0, 2.045)]


def gleam_on(m, c, r, e, d, w=.15, h=.3):
    """Light on a round thing: a long oval on the shoulder that looks toward e, and a dot below it"""
    e, d = Vector(e).normalized(), Vector(d)
    d = (d - e * d.dot(e)).normalized()
    s = d.cross(e)
    for u0, v0, a, b, n in ((0, -.1, w, h, 10), (.02, .42, w * .5, w * .55, 6)):
        P = []
        for i in range(n):
            q = 2 * PI * i / n
            u, v = u0 + a * cos(q), v0 + b * sin(q)
            P.append(Vector(c) + ((e * cos(u) + s * sin(u)) * cos(v) + d * sin(v)) * r * 1.008)
        P.append(Vector(c) + ((e * cos(u0) + s * sin(u0)) * cos(v0) + d * sin(v0)) * r * 1.018)
        out = P[-1] - Vector(c)
        F = [(i, (i + 1) % n, n) for i in range(n)]
        if (P[1] - P[0]).cross(P[-1] - P[0]).dot(out) < 0:
            F = [f[::-1] for f in F]
        m.faces(P, F, SHINE, soft=80)


def balloon(m, a, d, r, mat, n=16, gleam=(0, 0, 1)):
    """A full water balloon: its neck at a, hanging along d, r at the thickest. gleam: where the light lies on it"""
    a, d = Vector(a), Vector(d).normalized()
    with aim(m, a, a + d):
        m.lathe(0, 0, 0, [(q * r, h * r) for q, h in BAL], mat, n=n, soft=85)
    gleam_on(m, a + d * r * 1.12, r, gleam, d)


WY, WZ = .04, .132


@fused("hose+thumper", muzzle=[0, .04, .5], L=dict(p=[0, -.052, .285]), sight=[0, .215, .03], butt=[0, -.02, -.315], mag=[.05, .15, .13], off=[.2, .08, .02], act=[.03, .125, .28], turn=.03,
       junk=[[.028, .03, -.02], [-.028, .03, -.02], [.03, .045, .235], [-.03, .045, .235]],
       flash=dict(kind="ring", col="#9fdcff", size=.62), line="#7cc8f2",
       fx=[dict(kind="drip", at=[0, .0, .4], when="always", col="#8fd4f7", n=2), dict(kind="drip", at=[0, .04, .42], when="fire", col="#bfe8ff", n=10), dict(kind="drip", at=[0, -.09, .14], when="reload", col="#8fd4f7", n=4)])
def water_bomb(g):
    b = g.body
    # a soda siphon for a stock: cut blue glass, a frosted shield on it, a chrome foot
    with b.at(0, .02, -.075, rx=PI - math.radians(9.5)):
        b.lathe(0, 0, 0, [(.0165, -.012), (.0175, .01), (.021, .02), (.034, .042), (.0425, .062), (.0445, .076), (.0445, .19), (.043, .2), (0, .2)], SODA, n=12, axis="z", soft=12)
        for k in range(12):  # the light runs down every other edge
            a = 2 * PI * k / 12
            if k % 2:
                b.rod((.0447 * sin(a), .0447 * -cos(a), .074), (.0447 * sin(a), .0447 * -cos(a), .186), .0013, SODAL, 4)
        b.lathe(0, 0, .186, [(.0455, 0), (.048, .002), (.048, .02), (.046, .024), (.036, .026)], CHROME, n=24, axis="z", soft=30)
        b.lathe(0, 0, .211, [(.0465, 0), (.049, .004), (.049, .02), (.044, .026), (0, .027)], RUBP, n=24, axis="z", soft=40)
        for s in (1, -1):
            with b.at(s * .0432, 0, .13, ry=s * PI / 2):
                b.lathe(0, 0, 0, [(.0245, 0), (.0245, .0022), (.0, .0022)], FROST, n=20, axis="z")
                for x, y, q in ((0, -.008, .0075), (-.009, .004, .005), (.008, .006, .0058), (-.001, .0145, .0035)):
                    b.torus(x, y, .0026, q, .0011, SODA, n=10, k=4, axis="z")
    # its head: collar, cap, and a tube that runs through the balloons to the tap
    with b.at(0, .02, -.075, rx=-math.radians(9.5) * .6):
        b.lathe(0, 0, -.006, [(.0185, 0), (.0245, .001), (.0255, .005), (.0255, .017), (.0235, .021), (.0235, .026)], CHROMED, n=18, axis="z", soft=28)
    def head(t):
        loft(t, [(0, .022, -.056, .022, .022), (0, .028, -.035, .0265, .028), (0, .031, -.005, .0275, .03), (0, .035, .025, .0255, .027), (0, .04, .055, .021, .021)], CHROME, n=18, p=2.2)
        loft(t, [(0, .008, -.02, .0185, .026), (0, -.026, -.024, .0175, .0235)], CHROME, n=14, step=2)
        t.ball(0, .058, -.022, .017, CHROME)
    cast(b, CHROME, head, voxel=.004, tris=600)
    b.lathe(0, .04, .05, [(.0215, 0), (.026, .001), (.026, .009), (.018, .01), (.018, .15)], CHROME, n=16, axis="z", soft=30)
    # the grip: cream rubber, ribbed like a handlebar's
    P = [(0, -.024 - .0062 * i, -.02 - .0017 * i - .004 * (i / 17) ** 2) for i in range(18)]
    wave = lambda t: (1.0 if round(t * 17) % 2 else .88) * (1 + .06 * sin(PI * t))
    strap(b, P, lambda t: .037 * wave(t), lambda t: .051 * wave(t), RUBP, k=11, sq=.9, soft=30)
    strap(b, [(0, -.128, -.0515), (0, -.134, -.0535), (0, -.139, -.055)], keys((0, .039), (1, .03)), keys((0, .053), (1, .042)), PINK, k=12, sq=.9)
    side_loft(b, line([(.04, .008), (.036, -.008), (.0375, -.022), (.046, -.034)], 3), oval(.0046, .0038, 6), PINK)
    side_loft(b, line([(.054, .02), (.071, -.002), (.069, -.034), (.05, -.052), (.022, -.05), (.004, -.036)], 3), oval(.0055, .003, 6), CHROME)
    # lever of the siphon, thrown over its back
    v = g.part("lever", (0, .066, -.03), dict(kind="swing", axis="-x", angle=.2, time=.25))
    v.cyl(-.0165, 0, 0, .0062, .033, CHROMED, n=10, axis="x", bev=.001)
    strap(v, curve([(0, .0, .012), (0, .008, -.006), (0, .013, -.04), (0, .006, -.085), (0, -.012, -.122), (0, -.018, -.134)], 3), keys((0, .014), (.4, .012), (.85, .021), (1, .012)), .0055, CHROME, k=8)
    # six balloons on six teats, one further with every shot
    c = g.part("bunch", (0, WY, WZ), dict(kind="step", axis="z", angle=PI / 3, time=.3))
    c.lathe(0, 0, -.03, [(.018, 0), (.027, .002), (.03, .008), (.03, .052), (.027, .058), (.018, .06)], CHROMED, n=18, axis="z", soft=30)
    for i, (m_, k, dz) in enumerate(((PINK, 1.0, .011), (AQUA, .95, -.012), (TANG, 1.02, .013), (LILAC, 1.0, -.013), (LIME, .96, .012), (YEL, 1.0, -.011))):
        a = PI / 2 + i * PI / 3 + .2
        o = Vector((cos(a), sin(a), 0))
        c.rod(o * .026 + Z * dz, o * .036 + Z * dz, .0068, CHROME, 8)
        balloon(c, o * .033 + Z * dz, o + Z * dz * 5, .0535 * k, m_, gleam=(o + Vector((-.5 if cos(a) < 0 else .5, .9, .25))))
    # the tap: a fat body, a bonnet, a mouth that looks ahead
    def tap(t):
        loft(t, [(0, .04, .196, .021, .021), (0, .04, .225, .024, .024), (0, .04, .262, .034, .034), (0, .04, .288, .035, .035), (0, .04, .316, .026, .026), (0, .04, .345, .0225, .0225), (0, .04, .368, .024, .024)], CHROME, n=20, p=2)
        t.cyl(0, .04, .275, .023, .056, CHROME, n=20)
        t.cyl(0, -.005, .285, .016, .03, CHROME, n=16)
    cast(b, CHROME, tap, voxel=.004, tris=720)
    b.lathe(0, .04, .204, [(.021, 0), (.03, .001), (.0315, .004), (.0315, .014), (.03, .017), (.021, .018)], CHROMED, n=6, axis="z", soft=20)
    b.lathe(0, .09, .275, [(.0245, 0), (.0275, .002), (.0275, .011), (.0245, .014), (.013, .017), (.0105, .02), (.0105, .034)], CHROMED, n=16, soft=28)
    b.lathe(0, .04, .358, [(.023, 0), (.0275, .001), (.0285, .005), (.0285, .011), (.026, .014), (.021, .015)], CHROMED, n=20, axis="z", soft=28)
    # its handle: a cross with a china button in the middle
    h = g.part("cross", (0, .124, .275), dict(kind="step", axis="y", angle=PI / 2, time=.35))
    h.lathe(0, -.004, 0, [(.012, 0), (.0165, .004), (.0185, .012), (.0165, .02), (.0125, .023)], CHROME, n=14, soft=40)
    h.lathe(0, .018, 0, [(.0128, 0), (.0128, .003), (.008, .0062), (0, .0072)], PORCELAIN, n=14, soft=60)
    h.lathe(0, .0242, 0, [(.0045, 0), (.0025, .0014), (0, .0015)], SODAL, n=10)
    for i in range(4):
        a = PI / 4 + i * PI / 2
        with aim(h, (0, .008, 0), (cos(a), .008, sin(a))):
            h.lathe(0, 0, 0, [(.0075, .01), (.006, .02), (.0068, .034), (.0105, .041), (.012, .048), (.0095, .055), (0, .058)], CHROME, n=9, soft=60)
    # china for the other hand, blue rings on it
    b.lathe(0, -.121, .285, [(0, 0), (.012, .001), (.0185, .007), (.0205, .02), (.0185, .044), (.0165, .068), (.017, .09), (.0195, .104), (.018, .11)], PORCELAIN, n=16, soft=60)
    for y in (-.104, -.026):
        b.lathe(0, y, .285, [(.0185, 0), (.0212, .001), (.0212, .006), (.0185, .007)], SODA, n=16)
    b.ball(0, -.125, .285, .0085, CHROME, sub=1)
    # the one on the tap swells until it flies
    f = g.part("full", (0, .04, .368), dict(kind="slide", by=[0, -.01, .22], back=.5, also=dict(kind="beat", size=.05)))
    f.lathe(0, 0, -.004, [(.0235, 0), (.0262, .001), (.0262, .005), (.0235, .007)], PINK, n=16, axis="z")
    with f.at(0, 0, 0):
        f.lathe(0, 0, 0, [(.0225, 0), (.0225, .006), (.027, .014), (.043, .034), (.057, .056), (.063, .08), (.06, .104), (.0475, .126), (.0285, .139), (.01, .1445), (0, .145)], PINK, n=24, axis="z", soft=85)
    for x in (-.45, .45):
        gleam_on(f, (0, 0, .08), .063, (x, .75, .1), Z)
    x = g.loose("x_bomb")
    balloon(x, (0, .15, 0), (0, -1, 0), .142, PINK, n=18, gleam=(1, 0, .3))
    x.torus(0, .128, 0, .02, .008, CORD, n=10, k=5)


# ================================================================ Bath Time: a bath on claw feet at the end of a china staff, a lamp plugged in on the tray across it
AQ = M("35b8b4", .2, .04, edge="b4f1ea", vary=.04)
AQD = M("1c8587", .3, .04, edge="7fd3ce")
CHINA = M("f3f2ec", .18, 0, edge="ffffff", vary=.02)
GILT = M("e9b04a", .28, .45, edge="fff0bc", vary=.04)
GILTD = M("b67f2e", .35, .45, edge="f0c878")
FOAM = M("fbfdfe", .6, 0, vary=.02, ao=.55)
BUB = [Mat(c, .08, .05, glow=.1, wear=0, dirt=0, vary=.1, scale=30) for c in ("c9ecff", "ffd6ee", "d9d2ff")]
DUCK = M("ffcb1f", .3, 0, edge="fff0a0", vary=.03)
BEAK = M("f26a1b", .35, 0, edge="ffb27a")
LAMPL = Mat("ffe3a0", .5, glow=.75, wear=0, dirt=0, vary=.04)
LAMPS = Mat("ff9f7a", .6, glow=.32, wear=0, dirt=0, vary=.05)
TOWEL = M("f4f1e8", .95, 0, vary=.05, scale=60)
CABLE = M("5a3a2a", .7, 0, edge="a07a5a")

TZ = .425


def tub_at(a, k, y):
    """A place on the wall of the bath: round it, how wide, how high. The end at the holder's side is the broader one"""
    q = 1 + .07 * -cos(a)
    return Vector((.078 * k * q * math.copysign(abs(sin(a)) ** .92, sin(a)), y, TZ + .148 * (1 - (1 - k) * .82) * math.copysign(abs(cos(a)) ** .92, cos(a))))


def rim_y(a):
    return .128 + .036 * max(0, -cos(a)) ** 1.6 + .006 * max(0, cos(a)) ** 2


@fused("arcrod+hose", muzzle=[0, .186, .69], L=dict(p=[0, -.022, .125]), load=[-.06, -.36, .27, .42, .12, 0], mag=[.05, .17, .3], off=[.18, .08, .02], act=[.045, .16, .585], turn=.02,
       junk=[[0, .026, .2], [.026, 0, .2], [-.026, 0, .2], [0, -.026, .3]],
       flash=dict(kind="bloom", col="#b8f1ff", size=.6), line="#8fe6ff",
       fx=[dict(kind="arc", at=[0, .222, .43], to=[0, .186, .67], when="fire", col="#c8f4ff", n=3), dict(kind="arc", at=[.0, .222, .43], to=[.05, .14, .34], when="fire", col="#a8ecff", n=2), dict(kind="glow", at=[0, .218, .43], when="always", col="#ffc070", n=3),
           dict(kind="drip", at=[0, .16, .68], when="always", col="#8fd4f7", n=1), dict(kind="spark", at=[-.03, .012, .215], when="fire", col="#fff0b0", n=5), dict(kind="steam", at=[0, .16, .36], when="hot", col="#eef8fa", n=2)])
def bath_time(g):
    b = g.body
    # the staff is a china column in gilt rings; a big plug stops its foot
    b.lathe(0, 0, -.236, [(.0, 0), (.017, .001), (.021, .006), (.0225, .02), (.0195, .038), (.0185, .06), (.0185, .19)], CHINA, n=14, axis="z", soft=50)
    b.lathe(0, 0, -.03, [(.018, 0), (.0195, .02), (.0175, .035), (.0175, .1), (.0215, .12), (.0225, .15), (.0215, .19), (.0205, .215), (.026, .24), (.026, .25), (0, .252)], CHINA, n=16, axis="z", soft=50)
    for z, w, r_ in ((-.052, .011, .0245), (-.196, .01, .0245), (.082, .009, .0238), (.171, .008, .0245), (.208, .01, .029)):
        b.lathe(0, 0, z, [(r_ - .006, 0), (r_, w * .22), (r_, w * .78), (r_ - .006, w)], GILT, n=14, axis="z", soft=40)
    b.lathe(0, 0, -.272, [(0, 0), (.017, .001), (.0205, .005), (.0265, .03), (.0265, .036), (.017, .038)], INK, n=16, axis="z", soft=40)
    b.lathe(0, 0, -.279, [(0, 0), (.006, .001), (.011, .004), (.011, .008)], GILT, n=12, axis="z")
    b.torus(0, 0, -.284, .0085, .0028, GILT, n=10, k=4, axis="x")
    # a bath towel wound on for a grip, its end left hanging
    b.lathe(0, 0, -.178, [(.018, 0), (.0235, .002), (.0255, .012), (.0245, .035), (.0258, .06), (.025, .09), (.0235, .103), (.018, .105)], TOWEL, n=14, axis="z", soft=60)
    for z in (-.166, -.158, -.1, -.092):
        b.lathe(0, 0, z - .0025, [(.024, 0), (.0263, .0006), (.0263, .0044), (.024, .005)], AQ, n=12, axis="z")
    t = g.part("towel", (.018, -.014, -.086), dict(kind="lag", axis="z", angle=.4))
    P = curve([(0, .006, 0), (.009, -.004, .001), (.012, -.03, .003), (.006, -.065, .0), (.011, -.098, .005)], 3)
    strap(t, P, .046, .0065, TOWEL, side=Z, k=8)
    for k in (8, 9, 10):
        c, d = Vector(P[k]), Vector(P[k + 1])
        if k != 9:
            strap(t, [c, c.lerp(d, .55)], .0468, .0078, AQ, side=Z, k=8)
    for k in range(7):
        q = Vector(P[-1]) + Z * (.0062 * (k - 3))
        t.rod(q, q + Vector((.001, -.013, .001 * (k % 3 - 1))), .0021, TOWEL, 4, r2=.0014)
    # gilt hose wound round the staff like a coil, then up to the shower
    helix(b, .0262, .0074, -.034, .076, 7.5, GILT, per=9, n=4)
    # the bath: enamel without, white within, a rolled rim
    n = 26
    prof = [(.34, .042), (.6, .046), (.76, .058), (.875, .082), (.94, None)]
    rows = []
    for k, y in prof:
        rows.append([tub_at(2 * PI * i / n, k, y if y else .108 + (rim_y(2 * PI * i / n) - .128) * .75) for i in range(n)])
    A = [2 * PI * i / n for i in range(n)]
    lip = [[tub_at(a, k, rim_y(a) + dy) for a in A] for k, dy in ((.95, -.017), (1.06, -.0135), (1.11, -.004), (1.07, .0035), (.965, .0015), (.91, -.014), (.88, -.04))]
    v0 = rows[0]
    turn = (v0[1] - v0[0]).cross(rows[1][0] - v0[0]).dot(v0[0] - Vector((0, .1, TZ))) < 0
    def put_skin(rs, mat, soft, cap=False):
        vs = [v for r_ in rs for v in r_]
        fs = [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(len(rs) - 1) for j in range(n)]
        if turn:
            fs = [f[::-1] for f in fs]
        b.faces(vs, fs, mat, soft=soft)
        if cap:
            b.faces([v for v in rs[0]], [tuple(range(n))], mat, double=True)
    put_skin(rows, AQ, 70, True)
    put_skin(lip, CHINA, 70)
    # a gilt line round it, and a garland medallion on each side
    b.tube([tub_at(a, .915, .1 + (rim_y(a) - .128) * .6) + Vector((sin(a), 0, cos(a))) * .0022 for a in A], .002, GILT, n=3, closed=True)
    # claw feet
    def foot(s, z, e):
        def leg(t):
            loft(t, [(s * .05, .064, z, .012, .02), (s * .07, .048, z + e * .004, .012, .017), (s * .084, .022, z + e * .01, .0085, .012), (s * .08, -.004, z + e * .012, .0075, .009), (s * .086, -.024, z + e * .016, .0105, .01)], GILT, n=10, step=3, p=2)
            for q in (-.75, 0, .75):
                d = Vector((s * cos(q), 0, sin(q) + e * .2))
                t.tube(curve([Vector((s * .085, -.02, z + e * .016)), Vector((s * .086, -.026, z + e * .016)) + d * .012, Vector((s * .086, -.043, z + e * .016)) + d * .0135], 2), .0046, GILT, n=6, r2=.003)
        cast(b, GILT, leg, voxel=.0032, smooth=3, tris=142)
    for z, e in ((TZ - .085, -1), (TZ + .085, 1)):
        mirror(lambda s: foot(s, z, e))
    # the staff's collar under its belly, and the drain
    def saddle(t):
        loft(t, [(0, .0, .213, .029, .029), (0, .0, .228, .031, .031), (0, .006, .275, .034, .034), (0, .022, .33, .034, .026), (0, .034, .39, .026, .014)], GILT, n=18, p=2)
        t.tube(curve([(0, .004, .27), (0, .0, .36), (0, .002, .46), (0, .012, .55), (0, .035, .6), (0, .08, .609), (0, .148, .609)], 4), .0115, GILT, n=12)
    cast(b, GILT, saddle, voxel=.0042, tris=450)
    b.lathe(0, .072, .609, [(.012, 0), (.0165, .001), (.0165, .009), (.012, .01)], GILTD, n=12)
    # the mixer: a bar with two china taps, a fork for the telephone
    b.lathe(-.052, .138, .606, [(0, 0), (.0105, .001), (.0125, .006), (.0125, .018), (.0105, .022), (.0105, .082), (.0125, .086), (.0125, .098), (.0105, .103), (0, .104)], GILT, n=14, axis="x", soft=40)
    for s, c in ((1, BEAK), (-1, AQD)):
        h = g.part("tap%d" % (s > 0), (s * .053, .138, .606), dict(kind="step", axis="x", angle=PI / 2, time=.3))
        with h.at(0, 0, 0, rz=-s * PI / 2):
            h.lathe(0, 0, 0, [(.008, 0), (.007, .008), (.0125, .011), (.014, .016), (.012, .021), (.0, .0225)], GILT, n=12, soft=40)
            h.lathe(0, .0205, 0, [(.0085, 0), (.007, .0025), (0, .0034)], CHINA, n=10, soft=60)
            h.lathe(0, .0236, 0, [(.0034, 0), (0, .0008)], c, n=8)
            for k in range(4):
                a = k * PI / 2 + PI / 4
                d = Vector((cos(a), 0, sin(a)))
                h.rod(d * .01 + Y * .0155, d * .022 + Y * .0155, .0042, GILT, 7, r2=.0052)
                with aim(h, d * .0215 + Y * .0155, d * .03 + Y * .0155):
                    h.lathe(0, 0, 0, [(.0052, 0), (.0068, .0035), (.005, .0075), (0, .009)], CHINA, n=7, soft=70)
    for z in (.58, .628):
        b.tube(curve([(-.017, .184, z), (-.014, .168, z), (0, .16, z), (.014, .168, z), (.017, .184, z)], 2), .004, GILT, n=4)
        b.rod((0, .146, .606), (0, .16, z), .005, GILT, 7)
    # the telephone shower: china handle, gilt rose that looks ahead
    q = g.part("shower", (0, .176, .605), dict(kind="slide", by=[0, .004, -.022], back=.3))
    q.lathe(0, 0, -.062, [(0, 0), (.0062, .0), (.0085, .004), (.0085, .012), (.0068, .015)], GILT, n=12, axis="z", soft=35)
    q.lathe(0, 0, -.048, [(.0068, 0), (.0098, .012), (.0112, .034), (.0098, .062), (.0072, .078)], CHINA, n=12, axis="z", soft=70)
    q.lathe(0, 0, .029, [(.0072, 0), (.0105, .001), (.0105, .006), (.008, .008)], GILT, n=12, axis="z", soft=35)
    q.tube(curve([(0, 0, .034), (0, .006, .046), (0, .009, .056)], 2), .0082, GILT, n=8)
    q.lathe(0, .01, .05, [(.008, 0), (.013, .004), (.03, .013), (.0385, .017), (.041, .021), (.041, .027), (.0375, .03), (.035, .0285)], GILT, n=22, axis="z", soft=35)
    q.lathe(0, .01, .0785, [(.036, 0), (.02, .0045), (0, .0062)], CHINA, n=22, axis="z", soft=60)
    for r_, m_ in ((0, 1), (.0125, 6), (.0245, 11)):
        for i in range(m_):
            a = 2 * PI * i / m_ + r_ * 20
            z = .0785 + .0066 * (1 - r_ / .036) + .0004
            q.faces([(r_ * cos(a) + .0028 * cos(2 * PI * j / 6), .01 + r_ * sin(a) + .0028 * sin(2 * PI * j / 6), z - (.0006 if r_ and cos(2 * PI * j / 6 - a) > .3 else 0) + .0005) for j in range(6)], [tuple(range(6))], AQD)
    # its hose, down and back to the coil on the staff
    H = curve([(0, .176, .546), (.012, .172, .522), (.05, .168, .497), (.093, .13, .47), (.1, .07, .42), (.07, .018, .33), (.045, .0, .24), (.036, .004, .17), (.032, .004, .11), (.0255, .006, .078)], 3)
    b.tube(H, .006, GILT, n=5)
    # foam to the brim and over it
    f = g.part("foam", (0, .12, TZ - .01), dict(kind="beat", size=.05))
    R = random.Random(11)
    def suds(t):
        for i in range(24):
            a = i * 2.399963
            k = .84 * math.sqrt((i + .5) / 24)
            v = tub_at(a, k, 0)
            t.ball(v.x, .0 + .022 * (1 - k) + R.uniform(-.004, .006) + (rim_y(a) - .128) * k * .7, v.z - TZ + .01, R.uniform(.021, .031), FOAM, sub=2)
        for x, y, z, r_ in ((.07, .008, .03, .02), (.081, -.007, .035, .016), (.083, -.022, .032, .011), (-.072, .012, -.05, .022), (-.084, -.004, -.048, .017), (-.086, -.022, -.05, .012)):
            t.ball(x, y, z, r_, FOAM, sub=2)
    cast(f, FOAM, suds, voxel=.0048, smooth=2, tris=620, soft=70)
    for i, (x, y, z, r_) in enumerate(((.035, .034, .05, .0095), (-.03, .036, .035, .012), (.02, .042, -.045, .007), (-.02, .03, .09, .009))):
        f.ball(x, y, z, r_, BUB[i % 3], sub=1)
    # the tray across it, and on it the lamp
    ty = .152
    for z in (.413, .447):
        b.tube(curve([(-.094, .118, z), (-.097, .14, z), (-.088, ty, z), (0, ty, z), (.088, ty, z), (.097, .14, z), (.094, .118, z)], 2), .0034, GILT, n=4)
    b.box(0, ty + .0005, .43, .13, .0055, .046, WALNUT.but(color=(.72, .45, .25)), bev=.0018)
    b.lathe(0, ty + .006, .43, [(0, 0), (.0215, 0), (.0215, .003), (.018, .006), (.0085, .01), (.007, .015), (.0125, .023), (.0135, .03), (.009, .037), (.0052, .041), (.0052, .052)], AQ, n=14, soft=50)
    b.lathe(0, ty + .0055, .43, [(.0225, 0), (.0235, .0015), (.0225, .003)], GILT, n=14)
    w = [(.036 if i % 2 else .0335, .0225 if i % 2 else .021) for i in range(24)]
    vs = [(r0 * cos(2 * PI * i / 24), ty + .046, .43 + r0 * sin(2 * PI * i / 24)) for i, (r0, r1) in enumerate(w)] + [(r1 * cos(2 * PI * i / 24), ty + .088, .43 + r1 * sin(2 * PI * i / 24)) for i, (r0, r1) in enumerate(w)]
    b.faces(vs, [(i, i + 24, (i + 1) % 24 + 24, (i + 1) % 24) for i in range(24)], LAMPS, soft=20, double=True)
    for y, r_ in ((ty + .0455, .0352), (ty + .0885, .0222)):
        b.torus(0, y, .43, r_, .002, GILT, n=14, k=3)
    b.ball(0, ty + .067, .43, .0135, LAMPL, sub=1)
    b.lathe(0, ty + .08, .43, [(.004, 0), (.004, .014), (.0065, .018), (.0045, .024), (0, .026)], GILT, n=8)
    # its cord, over the rim and down to a socket on the staff, with a plug in it
    C = curve([(-.02, ty + .009, .43), (-.045, ty + .007, .425), (-.08, ty + .004, .405), (-.103, .128, .372), (-.098, .07, .32), (-.078, .045, .265), (-.066, .028, .222), (-.052, .012, .208)], 3)
    b.tube(C, .0029, CABLE, n=4)
    boss(b, -.022, .0, .196, [(.0145, 0), (.0165, .003), (.0165, .009), (.0135, .012)], CHINA, -1, n=14)
    with aim(b, (-.034, .002, .197), (-.054, .0125, .2085)):
        b.lathe(0, 0, 0, [(.0095, 0), (.011, .002), (.011, .008), (.0075, .013), (.0045, .021), (0, .022)], CABLE, n=10, soft=40)
    # somebody's duck
    d = g.part("duck", (.0, .158, TZ - .088), dict(kind="tick", axis="x", angle=.13, time=.6, also=dict(kind="swing", axis="z", angle=.35, time=.4)))
    def duck(t):
        t.ball(0, .012, 0, .03, DUCK, sub=2, s=(.82, .68, 1))
        t.ball(0, .045, .015, .0195, DUCK, sub=2)
        t.rod((0, .02, .008), (0, .044, .014), .013, DUCK, 10)
        t.rod((0, .018, -.02), (0, .038, -.038), .012, DUCK, 8, r2=.003)
    cast(d, DUCK, duck, voxel=.0042, smooth=3, tris=300, soft=70)
    d.ball(0, .0415, .0355, .0088, BEAK, sub=1, s=(1.05, .42, 1.1))
    mirror(lambda s: d.ball(s * .0125, .0505, .0275, .0031, INK, sub=1))
    mirror(lambda s: leaf(d, (s * .0225, .012, .012), (s * .12, .28, -1), (s, .3, 0), .036, .011, DUCK, None, droop=-.1, n=4))


# ================================================================ Skittle Alley: ten pins on their steps for a shield, and the ball comes out of the hatch below them
CHERRY = M("a5402a", .26, .03, vary=.14, scale=5, streak=.25, edge="e98d66")
CHERRYD = M("6f2519", .32, .03, vary=.14, scale=5, streak=.25, edge="c4694a")
MAPLE = M("dfa85e", .42, 0, vary=.12, scale=7, streak=.2, edge="ffe6b8")
MAPLED = M("a86f35", .4, 0, vary=.12, scale=7, streak=.2, edge="ecc48c")
LANE = M("dca057", .85, 0, vary=.12, scale=7, streak=.2, edge="f3cc90")
PINW = M("f7f3e8", .22, 0, edge="ffffff", vary=.02)
PINR = M("d8222a", .25, 0, edge="ff8a80", vary=.03)
BALLB = Mat("1c4fb4", .1, .06, glow=.05, wear=.1, dirt=0, vary=.16, scale=7, edge="7fb0f5")
BALLC = Mat("f5ead0", .14, 0, glow=.03, wear=.1, dirt=0, vary=.03)
TRIM = M("edb350", .28, .42, edge="fff0c0", vary=.03)

SA, SZ, SX = -.36, .185, .13


def on_wall(x, y, z):
    """A place on the leaning board: across from its middle, up, ahead of it"""
    c, s = cos(SA), sin(SA)
    return (SX + x, y * c - z * s, SZ + y * s + z * c)


def wall_way(v):
    return [round(q, 4) for q in Matrix.Rotation(SA, 3, "X") @ Vector(v)]


PINP = [(0, 0), (.066, 0), (.075, .012), (.112, .11), (.147, .27), (.145, .37), (.108, .52), (.068, .635), (.0585, .7), (.0615, .75), (.077, .83), (.083, .89), (.068, .96), (.034, .993), (0, 1)]


def pin(m, x, y, z, h, n=12):
    """A tenpin: maple under white lacquer, two red rings at the neck"""
    at = lambda i0, i1: [(q * h, t * h) for q, t in PINP[i0:i1 + 1]]
    m.lathe(x, y, z, at(0, 6), PINW, n=n, soft=70)
    # rings: where the neck is thinnest, and one over it
    f = lambda t: next(a[0] + (b[0] - a[0]) * (t - a[1]) / (b[1] - a[1]) for a, b in zip(PINP, PINP[1:]) if a[1] <= t <= b[1]) * h
    for a, b, c in ((.52, .635, PINW), (.635, .685, PINR), (.685, .72, PINW), (.72, .765, PINR)):
        m.lathe(x, y, z, [(f(a), a * h), (f(b), b * h)], c, n=n, soft=70)
    m.lathe(x, y, z, [(f(.765), .765 * h)] + at(10, 14), PINW, n=n, soft=70)


def alley_ball(m, r, n=22, k=11, roll=.5):
    """Blue marble with a cream belt, three holes for the fingers"""
    with m.at(0, 0, 0, rz=roll, ry=.35):
        pr = lambda q: (r * cos(q), r * sin(q))
        b = .2
        lat = [-PI / 2 + (PI / 2 - b) * i / 5 for i in range(6)]
        m.lathe(0, 0, 0, [(0, -r)] + [pr(q) for q in lat[1:]], BALLB, n=n, soft=80)
        m.lathe(0, 0, 0, [pr(-b), pr(0), pr(b)], BALLC, n=n, soft=80)
        m.lathe(0, 0, 0, [pr(-q) for q in lat[1:]][::-1] + [(0, r)], BALLB, n=n, soft=80)
        for u, v in ((-.2, .62), (.2, .62), (0, .98)):
            d = Vector((sin(u) * cos(v), sin(v), cos(u) * cos(v)))
            with aim(m, d * r * .985, d * r * 1.1):
                m.lathe(0, 0, 0, [(r * .098, 0), (r * .09, r * .026), (r * .07, r * .024)], BALLC, n=9)
                m.lathe(0, 0, 0, [(r * .072, r * .022), (0, r * .022)], HOLE, n=9)


@fused("kegler+tramdoor", muzzle=list(on_wall(0, -.36, .26)), L=dict(p=[.26, 0, 0], d=[.4, .1, .9]), s=1.17, junk=[list(on_wall(-.25, -.02, .03)), list(on_wall(.25, -.02, .03)), list(on_wall(-.19, -.42, .03)), list(on_wall(.19, -.42, .03))],
       mag=[.13, .02, -.02], off=[.05, .05, -.12], act=[.26, .1, .05],
       flash=dict(kind="ring", col="#ffe6b0", size=.55), fx=[dict(kind="spark", at=on_wall(-.12, .2, .12), when="fire", col="#fff4dc", n=4), dict(kind="spark", at=on_wall(.12, .2, .12), when="fire", col="#fff4dc", n=4), dict(kind="smoke", at=on_wall(0, -.42, .15), when="fire", col="#e9d4a8", n=2)])
def skittle_alley(g):
    b = g.body
    HY, HR = -.348, .098
    half = line([(0, -.5), (.2, -.5), (.236, -.485), (.228, -.42), (.204, -.3), (.202, -.2), (.238, -.07), (.292, .08), (.312, .2), (.302, .275), (.268, .3), (.2, .285), (.1, .305), (0, .33)], 3)
    P = half + [(-x, y) for x, y in half[::-1][1:-1]]
    def inset(d):
        n, o = len(P), []
        for i in range(n):
            t = (Vector(P[(i + 1) % n]) - Vector(P[i - 1])).normalized()
            o.append((P[i][0] - t.y * d, P[i][1] + t.x * d))
        return o
    with b.at(SX, 0, SZ, rx=SA):
        # the board, in a darker frame with a gilt line
        circ = [(HR * cos(2 * PI * i / 22), HY + HR * sin(2 * PI * i / 22)) for i in range(22)]
        cut(b, CHERRYD, lambda t: t.prism(P, .036, CHERRYD, bev=0), lambda t: (t.prism(inset(.022), .012, CHERRYD, z=.0195, bev=0), t.prism(circ, .2, HOLE, bev=0)), bev=.004, soft=40)
        cut(b, CHERRY, lambda t: t.prism(inset(.0225), .006, CHERRY, z=.013, bev=0), lambda t: t.prism(circ, .2, HOLE, bev=0), bev=0)
        b.tube([(x, y, .0165) for x, y in inset(.03)][::1], .0019, TRIM, n=3, closed=True)
        # four steps, each wide enough for its row
        rows = []
        for k, (n, y, z) in enumerate(((4, .1, .046), (3, -.005, .087), (2, -.105, .128), (1, -.2, .168))):
            w = .148 * n - .02
            q = .021
            O = [(-w / 2, .014), (w / 2, .014), (w / 2, z + .032 - q), (w / 2 - q * .3, z + .032 - q * .3), (w / 2 - q, z + .032), (-w / 2 + q, z + .032), (-w / 2 + q * .3, z + .032 - q * .3), (-w / 2, z + .032 - q)]
            b.prism(O, .02, MAPLE, y=y - .02, axis="y", bev=.003)
            b.prism([(x * (1 - .012 / w * 2), zz - (.006 if zz > .02 else 0)) for x, zz in O], .009, CHERRYD, y=y - .029, axis="y", bev=0)
            for x in ([-w / 2 + .03, w / 2 - .03] if n > 1 else [0]):
                plate(b, [(.012, y - .1), (.02, y - .1), (.03, y - .062), (z * .6 + .01, y - .04), (z + .016, y - .03), (.012, y - .03)], .014, CHERRYD, x=x, bev=.002)
            rows.append([((i - (n - 1) / 2) * .148, y, z) for i in range(n)])
        for x, y, z in rows[0]:
            pin(b, x, y, z, .325)
        # the hatch: a turned ring, the dark behind it
        b.lathe(0, HY, .012, [(HR - .002, -.03), (HR - .003, .006), (HR + .003, .014), (HR + .011, .014), (HR + .017, .009), (HR + .023, .0085), (HR + .027, .004), (HR + .027, 0)], TRIM, n=32, axis="z", soft=35)
        for i in range(8):
            a = 2 * PI * (i + .5) / 8
            screw(b, (cos(a) * (HR + .0195), HY + sin(a) * (HR + .0195), .02), (0, 0, 1), .0042, TRIM.but(color=(.6, .42, .2)), h=.002)
        # a bit of lane before it, let down until it lies level: boards and arrows, a gutter on each side
        with b.at(0, HY - HR - .003, .012, rx=.33):
            b.box(0, -.0105, .105, .15, .014, .21, LANE, bev=.003)
            for x in (-.025, .025):
                b.box(x, .003, .105, .0012, .0012, .204, MAPLED, bev=0)
            for x, z in ((0, .18), (-.047, .15), (.047, .15)):
                b.faces([(x - .009, .0043, z - .012), (x + .009, .0043, z - .012), (x, .0043, z + .012)], [(0, 2, 1)], CHERRYD)
            for s in (-1, 1):
                U = [(.017 * cos(PI * (1 + i / 6)), .0045 + .017 * sin(PI * (1 + i / 6))) for i in range(7)]
                U += [(.013 * cos(PI * (2 - i / 6)), .0045 + .013 * sin(PI * (2 - i / 6))) for i in range(7)]
                b.prism([(x + s * .0935, y) for x, y in U], .2, CHERRY, z=.106, bev=0)
            b.box(0, -.0165, .211, .226, .024, .011, TRIM, bev=.003)
        # lane arrows let into the board on both sides of the hatch
        for s in (-1, 1):
            for k in range(3):
                cx, cy = s * (.166 + .004 * abs(k - 1)), -.27 - .042 * k
                b.prism([(cx + x, cy + y) for x, y in ((-.0105, 0), (0, .007), (.0105, 0), (0, .023))], .003, TRIM, z=.0165, bev=0)
        # behind: braces, felt, and the round box the next ball waits in
        for y in (-.18, .2):
            b.box(0, y, -.027, .345 if y < 0 else .53, .044, .02, MAPLED, bev=.004)
        for x in (-.13, .13):
            b.box(x, -.46, -.03, .04, .72, .016, MAPLED, bev=.004)
        b.lathe(0, HY, -.018, [(HR + .012, 0), (HR + .014, -.01), (HR + .01, -.04), (HR - .01, -.075), (HR * .6, -.098), (HR * .3, -.104), (0, -.105)][::-1], CHERRY, n=22, axis="z", soft=50)
        for z, r_ in ((-.024, HR + .0145), (-.066, HR - .001)):
            b.lathe(0, HY, z, [(r_ - .003, -.005), (r_ + .003, -.004), (r_ + .003, .004), (r_ - .003, .005)], TRIM, n=22, axis="z", soft=30)
        b.lathe(0, HY, -.0165, [(HR - .003, .02), (HR - .012, -.035), (HR * .6, -.075), (0, -.08)], HOLE, n=18, axis="z")
        b.lathe(0, HY, -.121, [(0, -.008), (.012, -.006), (.014, 0), (.009, .006), (.009, .02)], TRIM, n=12, axis="z")
    # two maple bars turned like the pins, for the hands
    bk = lambda y: on_wall(0, y / cos(SA), -.036)[2]
    for x in (0, .26):
        y = .096
        b.tube(curve([(x, -y, bk(-y)), (x, -y, .028), (x, -y + .009, .007), (x, -y + .034, 0)], 2) + curve([(x, y - .034, 0), (x, y - .009, .007), (x, y, .026), (x, y, bk(y) + .012)], 2), .0085, TRIM, n=7)
        b.lathe(x, -.068, 0, [(.011, 0), (.0165, .004), (.0175, .014), (.0195, .05), (.0205, .068), (.0195, .086), (.0175, .122), (.0165, .132), (.011, .136)], MAPLE, n=14, soft=60)
        for yy in (-.056, .044):
            b.lathe(x, yy, 0, [(.0175, 0), (.0192, .001), (.0192, .008), (.0175, .009)], PINR, n=14)
    # pins of the lower rows rock on their feet
    i = 0
    for k in (1, 2, 3):
        for x, y, z in rows[k]:
            sgn = 1 if x > 0 or (x == 0 and k == 1) else -1
            w = g.part("pin%d" % i, on_wall(x, y + .001, z), dict(kind="swing", axis=wall_way((0, 0, 1)), angle=round(-sgn * (.08 + .03 * k), 3), time=round(.35 + .05 * (i % 3), 2), also=dict(kind="lag", axis=wall_way((0, 0, 1)), angle=.05)))
            with w.at(0, 0, 0, rx=SA):
                pin(w, 0, 0, 0, .325)
            i += 1
    # the ball
    u = g.part("ball", on_wall(0, HY - .003, .06), dict(kind="slide", by=[0, -.035, .42], back=.7, also=dict(kind="spin", axis="x", idle=0, fire=2.5)))
    alley_ball(u, .0885)
    x = g.loose("x_ball")
    alley_ball(x, .3)
