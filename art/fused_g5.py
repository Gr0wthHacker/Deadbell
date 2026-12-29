"""Five pots of tar: a camp fire, a whirlpool, a core of frozen ground, a desk set and two copper cauldrons."""
from fuse_lib import *
from mathutils import Matrix, noise

TAR = M("15161c", .13, .12, edge="5a6272", wear=.12, vary=.02)
GOLD = M("e0ae4e", .3, .5, edge="fff0b8", vary=.03)
IRON = M("3a3e48", .38, .35, edge="98a2b2", vary=.03)
LEATHER = M("a8583a", .6, 0, edge="dc9470", vary=.06)


def tear(m, x, y, z, L, r, mat=TAR, n=9):
    """A drop on its thread, hanging down from y"""
    m.lathe(x, y - L, z, [(0, -r * 1.05), (r * .72, -r * .7), (r, 0), (r * .8, r * .85), (r * .38, r * 2.1), (r * .3, L * .7), (r * .95, L)], mat, n=n)


def run(t, pts, w, d, mat=TAR, bead=1.15, n=9, step=4):
    """A run of something thick down a wall, with a fat bead at its end. w: how wide, d: how deep"""
    N = len(pts)
    st = [(*p, w * (1.35 - .6 * min(1, i / max(1, N - 2))), d) for i, p in enumerate(pts)]
    st[-1] = (*pts[-1], w * bead, d * 1.25)
    loft(t, st, mat, n=n, step=step)
    t.ball(*pts[-1], w * bead, mat, sub=2, s=(1, 1.3, .9))


# ================================================================ Campfire: a tripod of green branches, a pot of tar on a chain, and a fire that wants it
BARK = M("8f5c36", .62, 0, vary=.22, scale=14, streak=.3, edge="c98f5c")
WOOD = M("f0cd92", .55, 0, vary=.08, edge="fff0cc")
SOD = M("5f9a3c", .8, 0, vary=.2, scale=22, edge="a6d468")
SOIL = M("5a3b2a", .85, 0, vary=.15, scale=16, edge="8a6248")
STONE = [M("a7b2b6", .62, 0, vary=.1, scale=12, edge="dbe4e4"), M("d2bd9a", .62, 0, vary=.1, scale=12, edge="f0e8d6"), M("8a7f86", .6, 0, vary=.1, scale=12, edge="b9c9d4")]
FL_O = Mat("ff6a1a", .5, glow=.75, wear=0, dirt=0, vary=.06)
FL_A = Mat("ffab2e", .5, glow=.9, wear=0, dirt=0, vary=.04)
FL_Y = Mat("ffe58a", .5, glow=1., wear=0, dirt=0, vary=0)
CHAR = M("2c2624", .7, 0, edge="6a5a50")
CREAMEN = M("fff3d6", .24, .03, edge="ffffff", vary=.03)
CLOTH_R, CLOTH_M, CLOTH_C = M("c9302c", .85, 0, wear=.1), M("e58a78", .85, 0, wear=.1), M("fbeedc", .85, 0, wear=.1)
ROPE = M("e6cf9c", .8, 0, vary=.08, scale=20)
SAUS = M("b8472c", .3, 0, edge="f09a68", vary=.2, scale=26)


def flame(m, x, y, z, h, w, mat, bend=(0, 0), th=.62, turn=0., n=6, step=2):
    """One tongue: round at the foot, licking over to one side and back at the tip"""
    bx, bz = bend
    with m.at(x, y, z, ry=turn):
        loft(m, [(0, 0, 0, w * .5, w * .5 * th), (-bx * .35, h * .2, -bz * .3, w, w * th), (-bx * .25, h * .42, -bz * .2, w * .82, w * .8 * th), (bx * .45, h * .68, bz * .5, w * .42, w * .42 * th), (bx, h, bz, w * .03, w * .03)], mat, n=n, p=2.1, step=step)


def branch(m, a, b, r0, r1, mat, end, kink=.006, seed=0, n=8):
    """A stick cut from a hedge: a little crooked, thinner at the top, both ends cut clean"""
    a, b = Vector(a), Vector(b)
    q = []
    for i in range(6):
        t = i / 5
        o = noise.noise_vector(Vector((seed * 7.3 + t * 2.4, seed, 0))) * (kink * 2 if 0 < i < 5 else 0)
        q.append(tuple(a.lerp(b, t) + o))
    P = curve(q, 2)
    sweep(m, P, oval(1, 1, n), mat, scale=lambda t: ((r0 + (r1 - r0) * t) * (1 + .1 * sin(t * 23 + seed)),) * 2)
    for p, d, r in ((P[0], Vector(P[0]) - Vector(P[1]), r0), (P[-1], Vector(P[-1]) - Vector(P[-2]), r1)):
        d.normalize()
        with aim(m, Vector(p) - d * .001, Vector(p) + d):
            m.lathe(0, 0, 0, [(r * .98, 0), (r * .8, .0022), (0, .0026)], end, n=n)
    return P


def gingham(m, z0, z1, r, na, nz, R, Q, C):
    """A roll of checked cloth that lies along the barrel"""
    v = [[(r * (1 - .05 * (i == 0)) * sin(2 * PI * j / na), r * cos(2 * PI * j / na), z0 + (z1 - z0) * i / nz) for j in range(na)] for i in range(nz + 1)]
    pts = [p for row in v for p in row]
    f = {0: [], 1: [], 2: []}
    for i in range(nz):
        for j in range(na):
            f[(i % 2) + (j % 2)].append((i * na + j, (i + 1) * na + j, (i + 1) * na + (j + 1) % na, i * na + (j + 1) % na))
    for k, mat in ((0, R), (1, Q), (2, C)):
        used = sorted({a for q in f[k] for a in q})
        ix = {a: n for n, a in enumerate(used)}
        m.faces([pts[a] for a in used], [tuple(ix[a] for a in q) for q in f[k]], mat, soft=60)


@fused("burner+tarpot", muzzle=[0, .115, .25], L=dict(p=[.074, .08, .19], n=[-.93, -.3, -.1], d=[-.12, .05, 1]), mag=[.05, .17, .15], off=[.16, .06, .05], act=[.06, .2, .12],
       junk=[[.105, -.115, .06], [-.105, -.115, .06], [0, -.12, .29]], line="#ff9a3c", flash=dict(kind="bloom", col="#ff9a30", size=.5),
       fx=[dict(kind="flame", at=[0, -.03, .15], when="always", col="#ff9a30", n=4), dict(kind="ember", at=[0, .05, .15], when="fire", col="#ffb050", n=8), dict(kind="smoke", at=[0, .2, .14], when="always", col="#8a8078", n=2), dict(kind="glow", at=[0, -.02, .15], when="always", col="#ff8a2a", n=5)])
def campfire(g):
    b = g.body
    cz, y0 = .15, -.098
    ap = Vector((0, .262, .142))
    # a round of turf lifted out of the park in an iron hoop
    b.lathe(0, 0, cz, [(0, y0 - .046), (.1, y0 - .046), (.128, y0 - .04), (.138, y0 - .028)], SOIL, n=24)
    b.lathe(0, 0, cz, [(.136, y0 - .031), (.146, y0 - .031), (.148, y0 - .028), (.148, y0 - .008), (.146, y0 - .005), (.136, y0 - .005)], IRON, n=24)
    b.lathe(0, 0, cz, [(.137, y0 - .009), (.144, y0 - .001), (.138, y0 + .009), (.1, y0 + .01), (0, y0 + .006)], SOD, n=24)
    for i in range(4):
        a = i * PI / 2 + .75
        d = Vector((sin(a), 0, cos(a)))
        screw(b, d * .148 + Vector((0, y0 - .018, cz)), d, .0052, GOLD)
    for i in range(17):  # tufts that hang over the hoop
        a = i * 2.4
        d, u = Vector((sin(a), 0, cos(a))), Vector((cos(a), 0, -sin(a)))
        o = d * .137 + Vector((0, y0 + .004, cz))
        for k, (h, l) in enumerate(((.03, -.008), (.036, .004), (.024, .013))):
            q = o + u * (l * .6)
            solid(b, [tuple(q - u * .0042), tuple(q + u * .0042), tuple(q - d * .006), tuple(q + Y * h + d * .012 + u * l)], [(0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)], SOD, 60)
    # stones
    for k in range(3):
        def ring_of(t):
            for i in range(11):
                if (i * 2 + i // 4) % 3 == k:
                    a = 2 * PI * (i + .5) / 11
                    with t.at(.102 * sin(a), y0 + .014, cz + .102 * cos(a), ry=a, rz=.3 * sin(i * 5)):
                        t.ball(0, .004, 0, .029, SOD, sub=2, s=(1.04 + .08 * (i % 2), .74 + .14 * (i % 3), .8), bump=.5, bs=1.2)
        cast(b, STONE[k], ring_of, voxel=.0045, tris=230, smooth=3, soft=60)
    # charred logs and what burns on them
    for i, a in enumerate((.3, 1.4, 2.5)):
        d = Vector((sin(a), 0, cos(a))) * .066
        o = Vector((0, y0 + .022 + .012 * i, cz))
        b.rod(o - d, o + d, .0125, CHAR, 8)
        for s in (-1, 1):
            with aim(b, o + d * s * .99, o + d * s * 2):
                b.lathe(0, 0, 0, [(.012, 0), (.009, .002), (0, .0025)], FL_O, n=8)
    # the tripod: one leg behind, two ahead, so there is room to pour between them
    feet = [(0, y0 - .01, -.004), (.133, y0 - .01, .236), (-.133, y0 - .01, .236)]
    tops = []
    for i, f in enumerate(feet):
        f = Vector(f)
        d = (ap - f).normalized()
        off = [Vector((.006, 0, .009)), Vector((-.008, .003, -.002)), Vector((.004, -.005, -.01))][i]
        e = ap + off + d * (.085, .06, .072)[i]
        branch(b, f, e, .0125, .0078, BARK, WOOD, kink=.005, seed=i + 1)
        tops.append((f, d, e))
    for i, (f, d, e) in enumerate(tops):  # forks and cut twigs
        for t, L, s in ((.93, .036, 1), (.36 + .12 * i, .015, -1)):
            p = f.lerp(e, t)
            w = (d.cross(Y).normalized() * s + d * 1.1).normalized() if i else (X * s + d * 1.1).normalized()
            b.rod(p, p + w * L, .0056, BARK, 6, r2=.0044)
            with aim(b, p + w * L, p + w):
                b.lathe(0, -.0005, 0, [(.0044, 0), (.003, .0016), (0, .002)], WOOD, n=6)
    for i, (t, q) in enumerate(((0, 0), (1, .6), (2, -.6), (3, .3), (4, -.3))):  # the lashing where they cross
        ring(b, ap + Vector((0, -.014 + .0065 * t, 0)), (sin(q) * .5, 1, cos(q * 3) * .3), .0185, .0048, ROPE, n=10, k=4)
    b.tube(curve([ap + Vector((.016, -.01, .008)), ap + Vector((.026, -.022, .014)), ap + Vector((.024, -.05, .016)), ap + Vector((.03, -.066, .013))], 3), .0036, ROPE, n=5)
    # leather where the left hand carries it, laced on
    f, d, e = tops[1]
    L = (ap - f).length
    with aim(b, f + d * L * .32, f + d * L * .66) as h:
        b.lathe(0, 0, 0, [(.012, 0), (.0168, .002)] + [(.0168 - .0012 * (k % 2), h * (k + .6) / 10) for k in range(9)] + [(.0165, h - .002), (.011, h)], LEATHER, n=10)
    # the grip: a blanket rolled up tight and buckled to an iron tongue under the turf
    b.stack.append(Matrix.Translation((0, -.022, 0)))
    gingham(b, -.15, .008, .0245, 16, 14, CLOTH_R, CLOTH_M, CLOTH_C)
    for z, s in ((-.15, -1), (.008, 1)):
        with aim(b, (0, 0, z), (0, 0, z + s)):
            b.lathe(0, 0, 0, [(.0236, 0), (.0205, .004), (.0175, .001), (.015, .004), (.0118, .001), (.009, .004), (.0055, .001), (0, .004)], CLOTH_C, n=12)
    for z in (-.128, -.012):
        b.lathe(0, 0, z - .0055, [(.024, 0), (.0275, .0012), (.0275, .0098), (.024, .011)], LEATHER, n=16, axis="z")
        b.box(-.0285, -.006, z, .003, .012, .015, GOLD, bev=.001)
    b.stack.pop()
    strap(b, curve([(0, -.051, -.13), (0, -.053, -.07), (0, -.056, -.01), (0, -.085, .025), (0, -.118, .045), (0, -.147, .08), (0, -.149, .13)], 2), .02, .007, IRON, k=6)
    for z in (-.122, -.02):
        screw(b, (0, -.056, z), (0, -1, 0), .0052, GOLD)

    # flames, breathing
    fl = g.part("fire", (0, y0 + .03, cz), dict(kind="beat", size=.13))
    for i in range(7):
        a = 2 * PI * i / 7 + .2
        flame(fl, .046 * sin(a), 0, .046 * cos(a), (.112, .075, .13, .08, .105, .135, .07)[i], .0175, FL_O if i % 2 == 0 else FL_A, bend=(.012 * (-1) ** i, -.012), turn=a)
    for i in range(5):
        a = 2 * PI * i / 5 + .7
        flame(fl, .03 * sin(a), .002, .03 * cos(a) + .003, (.08, .1, .075, .092, .085)[i], .0155, FL_A, bend=(-.01 * (-1) ** i, .004), turn=a)
    for i, (x, z, h) in enumerate(((.004, .062, .062), (-.06, .012, .058), (.052, .034, .06))):
        flame(fl, x, .0, z, h, .0115, FL_Y, bend=(.006, .004), turn=i)

    # the pot on its chain
    pv = Vector((0, .205, .142))
    k = g.part("kettle", pv, dict(kind="swing", axis="x", angle=.2, time=.6, also=dict(kind="lag", axis="z", angle=.12)))
    ky = -.142
    k.stack.append(Matrix.Scale(.97, 4))
    for i in range(3):
        with k.at(0, .037 - .0155 * i, 0, ry=PI / 2 * (i % 2)):
            k.tube([(.0052 * cos(q), .0105 * sin(q), 0) for q in (2 * PI * j / 8 for j in range(8))], .0024, IRON, n=4, closed=True)
    k.lathe(0, ky, 0, [(0, -.056), (.03, -.055), (.05, -.043), (.061, -.022), (.063, -.002), (.057, .018), (.049, .03), (.051, .036), (.06, .0415), (.061, .045), (.058, .0465), (.05, .041), (.046, .034)], CREAMEN, n=20)
    k.torus(0, ky + .0435, 0, .0595, .0032, IRON, n=20, k=4)
    for i in range(3):  # stub feet
        a = i * 2 * PI / 3 + PI
        k.rod((.036 * sin(a), ky - .046, .036 * cos(a)), (.044 * sin(a), ky - .068, .044 * cos(a)), .0075, CREAMEN, 7, r2=.0055)
    k.tube(curve([(.057, ky + .022, 0), (.069, ky + .03, 0), (.064, ky + .075, 0), (.034, ky + .115, 0), (0, ky + .127, 0), (-.034, ky + .115, 0), (-.064, ky + .075, 0), (-.069, ky + .03, 0), (-.057, ky + .022, 0)], 2), .0036, IRON, n=6)
    for s in (-1, 1):
        k.ball(s * .06, ky + .021, 0, .0085, IRON, sub=1)

    def boil(t):
        t.lathe(0, ky, 0, [(0, .02), (.044, .034), (.05, .044), (.047, .05), (.03, .056), (0, .058)], TAR, n=18)
        for x, z, r in ((.02, .012, .02), (-.022, .006, .017), (.002, -.024, .018), (-.004, .034, .016)):
            t.ball(x, ky + .055, z, r, TAR, sub=2)
        for a, q, w in ((-.25, .096, .019), (-1.5, .05, .0165), (1.5, .062, .0165), (3.2, .034, .02)):
            d = Vector((sin(a), 0, cos(a)))
            f = lambda r, y: tuple(d * r + Y * (ky + y))
            if q > .07:
                run(t, [f(.03, .054), f(.055, .052), f(.067, .042), f(.0635, .026), f(.067, .0), f(.063, .044 - q)], w, .0085)
            else:
                run(t, [f(.03, .054), f(.055, .052), f(.066, .042), f(.063, .028), f(.066, .044 - q)], w, .0085)
    cast(k, TAR, boil, voxel=.0042, tris=700, soft=80)
    dr = g.part("drop", pv, dict(kind="swing", axis="x", angle=.2, time=.6, also=dict(kind="slide", by=[0, -.04, .02], back=.6)))
    tear(dr, -.0155, (ky - .044) * .97, .058, .03, .0105)

    # somebody's supper, on a long fork
    tf = g.part("fork", (-.132, y0 + .052, .075), dict(kind="lag", axis="x", angle=.1, also=dict(kind="swing", axis="x", angle=-.22, time=.5)))
    P = [Vector((.004, -.026, -.115)), Vector((0, 0, 0)), Vector((.02, .075, .235))]
    u = (P[2] - P[1]).normalized()
    tf.tube([tuple(P[1] - u * .055), tuple(P[2])], .0034, STEEL, n=6)
    with aim(tf, P[1] - u * .14, P[1] - u * .05) as h:
        tf.lathe(0, 0, 0, [(0, 0), (.007, .001), (.0095, .012), (.0075, .04), (.0085, h - .01), (.0055, h)], WOOD, n=10)
        tf.lathe(0, h - .012, 0, [(.0085, 0), (.0095, .002), (.0095, .008), (.005, .013)], GOLD, n=10)
    w = u.cross(X).normalized()
    for s in (-1, 1):
        tf.tube(curve([tuple(P[2] - u * .004), tuple(P[2] + X * s * .013 + u * .01), tuple(P[2] + X * s * .013 + u * .085)], 3), .0026, STEEL, n=5)
    o = P[2] + u * .048
    loft(tf, [(*(o + X * q * .046 + u * (.0 if abs(q) < .9 else -.004) - u * abs(q) ** 2 * .01), r, r) for q, r in ((-1, .003), (-.85, .0125), (-.4, .0155), (.1, .016), (.6, .015), (.88, .0125), (1, .003))], SAUS, n=9, step=2)
    # the forked twig it lies in
    q = Vector((-.132, y0 + .052, .075))
    b.rod(q + Vector((.012, -.06, 0)), q + Vector((.002, -.012, 0)), .0056, BARK, 6)
    for s in (-1, 1):
        b.rod(q + Vector((.002, -.014, 0)), q + Vector((s * .012, .012, 0)), .0046, BARK, 6, r2=.0036)

    # what is lobbed: a burning gob with a stick in it
    x = g.loose("x_tar")

    def gob(t):
        for px, py, pz, r in ((0, 0, .02, .115), (.05, .02, -.05, .078), (-.05, -.02, -.04, .08), (.0, .02, -.13, .055), (.02, .0, -.2, .034)):
            t.ball(px, py, pz, r, TAR, sub=2)
    cast(x, TAR, gob, voxel=.014, tris=420, soft=80)
    for i, (px, py, pz, h, r) in enumerate(((0, .07, .03, .2, .055), (.06, .05, -.04, .17, .045), (-.06, .04, -.03, .18, .045), (.0, .05, -.13, .13, .032))):
        with x.at(px, py, pz, rx=-.75):
            flame(x, 0, 0, 0, h, r, FL_O if i else FL_A, bend=(.02 * (-1) ** i, 0), n=7, step=2)
    x.rod((-.12, -.05, .11), (.1, .06, .06), .016, BARK, 7)
    x.ball(.1, .06, .06, .018, WOOD, sub=1)


# ================================================================ Undertow: a whirlpool with a wave breaking over it, and a line that comes back
GLASS = M("0d4d47", .1, .12, edge="7fe0c4", vary=.05, scale=6, wear=.2)
DEEP = M("06262a", .09, .15, edge="3c9c8c", vary=.03, wear=.15)
SEA = M("1b7a6c", .12, .08, edge="a8f2dc", vary=.06, wear=.2)
SEA2 = M("2f9a88", .12, .08, edge="c8fff0", vary=.06, wear=.2)
FOAM = M("f2fbf6", .42, 0, edge="ffffff", vary=.03)
CORAL = M("f0523c", .3, .03, edge="ffb09a", vary=.03)
MANILA = M("e2c485", .8, 0, vary=.1, scale=26, edge="fff0c8")
TEAK = M("b9743c", .4, 0, vary=.16, scale=10, streak=.25, edge="e8ae72")


def grid(m, rows, mat, soft=70, wrap=True, pick=None, flip=False):
    """A skin through rows of points. pick(i, j) gives the surface of one patch"""
    n = len(rows[0])
    by = {}
    for i in range(len(rows) - 1):
        for j in range(n if wrap else n - 1):
            q = (j + 1) % n
            f = [(i, j), (i, q), (i + 1, q), (i + 1, j)]
            k = pick(i, j) if pick else mat
            by.setdefault(id(k), (k, []))[1].append(f[::-1] if flip else f)
    for k, fs in by.values():
        ix, vs, out = {}, [], []
        for f in fs:
            for a in f:
                if a not in ix:
                    ix[a] = len(vs)
                    vs.append(tuple(rows[a[0]][a[1]]))
            out.append([ix[a] for a in f])
        m.faces(vs, out, k, soft=soft)


def bowl_r(h):
    """How wide the whirlpool is, h above its throat"""
    return keyline(h, ((0, .024), (.03, .029), (.06, .047), (.086, .076), (.108, .11), (.128, .15)))


def keyline(t, kv):
    for (a, u), (b, v) in zip(kv, kv[1:]):
        if t <= b:
            return u + (v - u) * max(0, (t - a) / (b - a))
    return kv[-1][1]


def anchor(m, L, mat, stock=None):
    """A small anchor that hangs down from 0,0,0"""
    m.torus(0, -.006, 0, .0085, .0024, mat, n=10, k=5, axis="z")
    m.lathe(0, -L, 0, [(.0055, 0), (.0042, L * .3), (.0036, L * .8), (.0055, L * .86), (0, L * .88)], mat, n=8)
    m.rod((-L * .26, -L * .24, 0), (L * .26, -L * .24, 0), .0032, stock or mat, 6)
    for s in (-1, 1):
        m.ball(s * L * .26, -L * .24, 0, .0052, stock or mat, sub=1)
        P = curve([(0, -L, 0), (s * L * .2, -L * .97, 0), (s * L * .37, -L * .82, 0), (s * L * .43, -L * .64, 0)], 2)
        m.tube(P, .0052, mat, n=6, r2=.003)
        m.prism([(s * L * .30, -L * .70), (s * L * .56, -L * .72), (s * L * .45, -L * .47)][::s], .005, mat, axis="z", bev=.0012)
    m.ball(0, -L, 0, .0068, mat, sub=1)


@fused("harpoon+tarpot", muzzle=[0, -.035, .56], L=dict(p=[0, -.108, .3], n=[-.18, .98, .05], d=[-.74, -.1, .66], slip=.03), mag=[.1, .1, .14], off=[.2, .08, .08], act=[-.06, -.06, .18], load=[-.08, -.42, .36, .3, .1, 0],
       junk=[[.05, -.09, .17], [0, -.04, .02], [.03, -.06, .41]], line="#bff5e2", flash=dict(kind="ring", col="#d8fff2", size=.4),
       fx=[dict(kind="drip", at=[0, -.09, .46], when="always", col="#0a2024", n=2), dict(kind="steam", at=[0, .16, .14], when="fire", col="#eefff8", n=6), dict(kind="steam", at=[0, .2, .05], when="always", col="#eefff8", n=1), dict(kind="drip", at=[0, .1, .28], when="fire", col="#d8fff2", n=6)])
def undertow(g):
    b = g.body
    base, tilt = Vector((0, -.05, .165)), .3
    n, K = 36, 11
    # the bowl, and the sea that stands up behind it and breaks
    crest = PI + .12

    def big(a):
        d = (a - crest + PI) % (2 * PI) - PI
        return math.exp(-(d / .82) ** 2)

    def lip(a, u):
        """From the rim outward, up, over and down again: u 0 to 1. Where the sea is calm it only rolls over the edge"""
        s = big(a)
        q = min(1, s * 1.25)
        L, r, h, k = .034 + .326 * s, .15, .128, 16
        for i in range(k):
            v = (i + .5) / k
            if v > u:
                break
            calm = .6 - 2.6 * v
            wild = .55 + 1.2 * min(1, v / .22) if v < .22 else 1.75 + 3.3 * ((v - .22) / .78) ** 1.25
            g0 = calm + (wild - calm) * q
            w = L / k * (1 - .45 * v)
            r += cos(g0) * w
            h += sin(g0) * w
        return r, h

    def at(a, r, h):
        return (r * sin(a), h, r * cos(a))
    b.stack.append(Matrix.Translation(base) @ Matrix.Rotation(tilt, 4, "X"))
    hs = [0, .03, .055, .08, .1, .118, .128]
    A = [2 * PI * j / n for j in range(n)]
    ridge = lambda a, h: 1 + .045 * sin(6 * a + h * 50) * min(1, h / .05) * min(1, max(0, (.135 - h) / .03))
    out = [[at(a, bowl_r(h) * ridge(a, h) + .007, h - .005) for a in A] for h in hs]
    F = 6

    def way(i, a, back):
        """Row i of the wave: the foam starts at row F, and its edge is scalloped"""
        s = big(a)
        ub = (.74 if back else .66) * s + .34 * (1 - s) + (.1 * sin(9 * a) + .05 * sin(4 * a + 1)) * (1 - .35 * (1 - s))
        return i / F * ub if i <= F else ub + (1 - ub) * (i - F) / (K - F)
    top = [[at(a, *lip(a, way(i, a, 0))) for a in A] for i in range(1, K + 1)]
    th = [[None] * n for _ in range(K)]
    for i in range(K):  # the back of the wave, a finger's width behind its face
        for j, a in enumerate(A):
            u = way(i + 1, a, 1)
            r0, h0 = lip(a, max(0, u - 1.5 / K))
            r1, h1 = lip(a, u)
            d = Vector((r1 - r0, h1 - h0)).normalized()
            w = (.005 + .009 * big(a)) * (1 - .7 * u)
            th[i][j] = at(a, r1 + d.y * w, h1 - d.x * w)
    k0 = len(hs)
    grid(b, out + th, GLASS, pick=lambda i, j: FOAM if i >= k0 + F - 1 else SEA if i >= k0 + 1 or j % 6 == 2 else GLASS)
    grid(b, [[at(a, bowl_r(.12), .117) for a in A]] + top, SEA, flip=True, pick=lambda i, j: FOAM if i >= F or (j % 4 == 0 and big(A[j]) > .25) else SEA2 if j % 4 == 2 else SEA)
    grid(b, [th[-1], top[-1]], FOAM)
    for j in range(n):  # claws of foam along the edge, and flecks where it is calm
        a = A[j]
        s = big(a)
        if s > .3:
            for o, l in ((0, .034), (.5, .022)):
                a2 = a + o * 2 * PI / n
                s2 = big(a2)
                r0, h0 = lip(a2, 1 - 1.6 / K)
                r1, h1 = lip(a2, 1)
                d = Vector((r1 - r0, h1 - h0)).normalized()
                e = Vector((-d.y, d.x))
                l *= (.6 + .5 * s2) * (1.15 if j % 3 == 1 else .85)
                P = [at(a2 + .03 * k * (-1) ** j, r1 + d.x * l * k / 3 + e.x * l * .12 * k * k / 3, h1 + d.y * l * k / 3 + e.y * l * .12 * k * k / 3) for k in (-.5, .8, 2, 3)]
                b.tube(P, .0075, FOAM, n=5, r2=.0018)
    b.stack.pop()

    # the throat bends round and becomes the barrel
    B = [Vector(p) for p in curve([(0, -.045, .1635), (0, -.082, .155), (0, -.115, .175), (0, -.122, .215), (0, -.108, .28), (0, -.083, .36), (0, -.058, .45)], 4)]
    N = len(B) - 1
    rr = keys((0, .031), (.25, .034), (.6, .025), (.85, .0225), (1, .025))
    rows = []
    for i, p in enumerate(B):
        d = (B[min(N, i + 1)] - B[max(0, i - 1)]).normalized()
        u = d.cross(X).normalized()
        rows.append([p + (X * cos(a) + u * sin(a)) * rr(i / N) * (1 + .05 * cos(4 * (a - i * .17))) for a in (2 * PI * j / 20 + i * .17 for j in range(20))])
    grid(b, rows, GLASS, pick=lambda i, j: FOAM if j == 0 else SEA2 if j % 5 == 1 else SEA if j % 5 < 3 else GLASS)
    d = (B[N] - B[N - 1]).normalized()
    with aim(b, B[N] - d * .006, B[N] + d):  # brass mouth, turned like a hose end
        b.lathe(0, 0, 0, [(.024, -.006), (.031, -.004), (.0325, .002), (.0275, .008), (.027, .03), (.032, .052), (.04, .066), (.0425, .072), (.04, .076), (.034, .07), (.025, .052), (.0215, .03), (.02, .02), (0, .02)], GOLD, n=22)
        b.lathe(0, 0, 0, [(.0275, .012), (.03, .015), (.03, .023), (.0275, .026)], CORAL, n=22)
    for t, q in ((.02, .0335), (.36, .038)):
        i = round(t * N)
        e = (B[i + 1] - B[i]).normalized()
        with aim(b, B[i] - e * .006, B[i] + e):
            b.lathe(0, 0, 0, [(q - .005, 0), (q, .002), (q + .0015, .006), (q, .01), (q - .005, .012)], GOLD, n=20)
    # rope where the left hand holds on
    i0, i1 = round(.55 * N), round(.86 * N)
    rows = []
    T = 11 * 3
    for k in range(T + 1):
        t = i0 + (i1 - i0) * k / T
        i = min(N - 1, int(t))
        p = B[i].lerp(B[i + 1], t - i)
        d = (B[i + 1] - B[i]).normalized()
        u = d.cross(X).normalized()
        rows.append([p + (X * cos(a) + u * sin(a)) * (rr(t / N) + (.0005 if k in (0, T) else .0046 + .0034 * sin(2 * PI * k / 3 + a))) for a in (2 * PI * q / 12 for q in range(12))])
    grid(b, rows, MANILA)

    # the tiller
    b.tube(curve([(0, -.075, .14), (0, -.055, .085), (0, -.03, .035), (0, -.022, .0)], 3), .0125, GOLD, n=10, r2=.0145)
    with aim(b, (0, -.022, .004), (0, -.016, -.2)):
        b.lathe(0, 0, 0, [(.0145, -.006), (.019, -.003), (.019, .005), (.016, .008), (.0165, .02), (.0205, .05), (.0215, .08), (.019, .115), (.0165, .135), (.018, .14), (.0215, .144), (.0215, .15)], TEAK, n=14)
        for h in (.022, .124):
            b.lathe(0, h, 0, [(.0165, -.001), (.0205, .001), (.0205, .006), (.0165, .008)], CORAL, n=14)
        b.lathe(0, .15, 0, [(.019, 0), (.024, .003), (.0265, .012), (.0235, .022), (.013, .029), (.004, .031), (0, .031)], CORAL, n=16)

    # everything that goes round and does not come back
    w = g.part("whirl", base, dict(kind="spin", axis=[0, round(cos(tilt), 4), round(sin(tilt), 4)], idle=-.22, fire=-2.4))
    w.stack.append(Matrix.Rotation(tilt, 4, "X"))
    m = 36
    tw = lambda h: -7. * (1 - h / .128) ** 1.3
    H = [.012, .032, .052, .07, .086, .1, .113, .124]
    rows = [[at(2 * PI * j / m + tw(h), bowl_r(h) * (1 - .035 * (j % 6 in (0, 5))) - .0035, h + .003 * (j % 6 in (0, 1))) for j in range(m)] for h in H]
    grid(w, rows, GLASS, flip=True, pick=lambda i, j: FOAM if (j % 9 == 0 and i > 0) or (j % 9 == 5 and i > 3) else TAR if i < 2 else (DEEP if i < 4 else GLASS) if j % 9 in (3, 4, 7, 8) else GLASS if i < 4 else SEA2 if j % 9 == 1 else SEA)
    w.lathe(0, 0, 0, [(.024, .02), (.012, .011), (0, .006)], TAR, n=12)
    R = []
    for k in range(43):
        t = k / 42
        h = .02 + .1 * t
        R.append(at(tw(h) + .42 - 2.2 * (1 - t), bowl_r(h) - .008, h + .005))
    w.tube(R, .0046, MANILA, n=5)
    # a rowing boat, and the ring somebody threw after it
    h = .104
    a = 1.75
    with w.at(*at(a, bowl_r(h) - .012, h + .012), ry=a + PI / 2, rz=-.62), w.at(rx=.16):
        ring_ = lambda z, bw, y: [(-bw, y + .018, z), (-bw * .86, y + .006, z), (-bw * .4, y, z), (bw * .4, y, z), (bw * .86, y + .006, z), (bw, y + .018, z)]
        S = [(-.036, .011, .002), (-.02, .0165, 0), (.002, .018, -.001), (.022, .0135, .001), (.041, .0012, .006)]
        grid(w, [ring_(*s) for s in S], CORAL, wrap=False, flip=True, soft=60)
        grid(w, [[(x * .84, y + .003, z * .94) for x, y, z in ring_(*s)] for s in S], FOAM, wrap=False, soft=60)
        w.tube([ring_(*s)[0] for s in S] + [ring_(*s)[5] for s in S[::-1]], .0021, FOAM, n=4, closed=True)
        w.box(0, .012, -.012, .03, .003, .008, TEAK, bev=0)
        w.box(0, .012, .012, .03, .003, .008, TEAK, bev=0)
        for s in (-1, 1):
            w.rod((s * .006, .019, -.004), (s * .042, .012, .012 * s), .0017, TEAK, 5)
    h = .088
    a = -.7
    with w.at(*at(a, bowl_r(h) - .008, h + .009), ry=a, rx=-.95):
        for i in range(8):
            P = [(.0125 * sin(q), 0, .0125 * cos(q)) for q in (2 * PI * (i + k / 2) / 8 for k in range(3))]
            w.tube(P, .0046, FOAM if i % 2 else CORAL, n=6)

    # the anchor that winds it in
    c = g.part("crank", (-.036, -.112, .182), dict(kind="step", axis="x", angle=PI / 2, time=.35))
    c.lathe(.004, 0, 0, [(.019, 0), (.019, -.006), (.015, -.0085), (.0085, -.0095), (.0085, -.015), (0, -.0165)][::-1], GOLD, n=16, axis="x")
    with c.at(-.014, .012, 0, ry=PI / 2):
        anchor(c, .07, GOLD, CORAL)

    # the harpoon waiting in the mouth
    d = (B[N] - B[N - 1]).normalized()
    h = g.part("harpoon", B[N] + d * .03, dict(kind="slide", by=[0, round(d.y * .06, 4), round(d.z * .06, 4)], back=.35, also=dict(kind="drop", by=[0, .012, .06])))
    with aim(h, (0, 0, 0), d):
        fluke(h, .12)

    # in the street: the same iron with its line, and a turn of black water
    x = g.loose("x_harpoon")
    with x.at(0, 0, 0, rx=PI / 2, s=1):
        x.lathe(0, -.42, 0, [(0, 0), (.022, .003), (.026, .02), (.017, .04), (.016, .3), (.02, .42), (.02, .5)], TEAK, n=9)
        for y in (-.3, -.06):
            x.lathe(0, y, 0, [(.016, 0), (.028, .006), (.028, .026), (.016, .032)], CORAL, n=9)
        x.tube([(.029 * cos(k * .9), -.24 + .0032 * k, .029 * sin(k * .9)) for k in range(46)], .011, MANILA, n=4)
        with x.at(0, .03, 0, s=3.1):
            fluke(x, .13)
    x.torus(0, 0, -.44, .034, .01, GOLD, n=10, k=5, axis="x")
    y = g.loose("x_tar")
    m = 24
    f = lambda t: .035 + .15 * t
    rows = [[(f(t) * (1 + .1 * sin(j * PI / 4)) * sin(2 * PI * j / m - 3.2 * t), -.09 + .17 * t ** .7 + .02 * (j % 6 == 0) - (.05 if t == 1 else 0), f(t) * (1.1 + .1 * sin(j * PI / 4)) * cos(2 * PI * j / m - 3.2 * t)) for j in range(m)] for t in (0, .3, .6, .85, 1)]
    grid(y, rows, DEEP, flip=True, pick=lambda i, j: FOAM if j % 6 == 0 or (i == 3 and j % 3 == 0) else GLASS if j % 6 < 3 else DEEP)
    y.ball(0, -.06, 0, .15, TAR, sub=2, s=(1.05, .62, 1.15), bump=.3)
    y.ball(.02, -.04, -.2, .06, TAR, sub=1, bump=.3)
    y.ball(-.03, -.02, -.28, .034, FOAM, sub=1)


def fluke(m, L):
    """A harpoon's head shaped like an anchor that means it: points along up"""
    m.lathe(0, -.02, 0, [(.0085, 0), (.0085, L * .5), (.0062, L * .8), (.0055, L)], STEEL, n=8)
    m.lathe(0, L * .56, 0, [(.007, 0), (.012, .003), (.012, .01), (.007, .013)], GOLD, n=10)
    solid(m, [(0, L * 1.25, 0), (.017, L * .84, 0), (0, L * .84, .008), (-.017, L * .84, 0), (0, L * .84, -.008), (0, L * .76, 0)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)], STEEL, 20)
    for s in (-1, 1):
        P = curve([(s * .004, L * .78, 0), (s * .02, L * .68, 0), (s * .032, L * .5, 0), (s * .033, L * .32, 0)], 3)
        m.tube(P, .0046, STEEL, n=6, r2=.0022)
        m.prism([(s * .024, L * .4), (s * .044, L * .42), (s * .034, L * .2)][::-s], .0045, STEEL, axis="z", bev=.001)


# ================================================================ Permafrost: a core drilled out of ground that never thawed, on runners of mammoth tusk
SNOW = M("f6fbff", .7, 0, edge="ffffff", vary=.03)
ICE_L = Mat("c4efff", .1, .02, glow=.1, wear=.1, dirt=0, rust=0, vary=.06, scale=9, edge="ffffff")
ICE_B = Mat("4fb0e8", .08, .05, glow=.1, wear=.15, dirt=0, rust=0, vary=.1, scale=7, edge="d8f6ff")
ICE_D = Mat("1f6fb8", .1, .05, glow=.05, wear=.15, dirt=0, rust=0, vary=.1, scale=7, edge="a8dcff")
UMBER = M("7a4a2c", .8, 0, vary=.2, scale=16, edge="b98058")
CLAY = M("cf9552", .75, 0, vary=.12, scale=14, edge="f0c890")
FERN = M("f0d9a0", .6, 0, edge="fff2cc", vary=.03)
BEAST = M("173a66", .35, .02, edge="3c78b0", vary=.04)
IVORY = M("f7e9c4", .3, 0, vary=.08, scale=9, streak=.1, edge="fffbe8")
DRILL = M("aebac2", .3, .5, edge="ffffff", vary=.03)
WOOL_N, WOOL_W, WOOL_R = M("223f78", .9, 0, wear=.1), M("f4efe2", .9, 0, wear=.1), M("d63a30", .9, 0, wear=.1)


def knit(m, z0, z1, r, rows, mats):
    """A knitted sleeve that lies along the barrel. rows: one line of letters for every round of stitches, repeated round it"""
    na, nz = 16, len(rows)
    bulge = lambda t: 1 + .1 * sin(PI * t)
    P = [[(r * bulge(i / nz) * sin(2 * PI * j / na), r * bulge(i / nz) * cos(2 * PI * j / na), z0 + (z1 - z0) * i / nz) for j in range(na)] for i in range(nz + 1)]
    grid(m, P, None, pick=lambda i, j: mats[rows[i][j % len(rows[i])]], flip=True)


@fused("icebox+tarpot", muzzle=[0, .045, .56], mag=[.08, .1, .14], off=[.2, .06, .1], act=[.07, .05, .06],
       junk=[[.055, -.05, .0], [-.055, -.05, .0], [0, -.075, .1]], line="#a8e6ff", flash=dict(kind="ring", col="#c8f2ff", size=.42),
       fx=[dict(kind="frost", at=[0, .045, .2], when="always", col="#dff6ff", n=3), dict(kind="drip", at=[0, -.02, .53], when="always", col="#0c0d12", n=2), dict(kind="frost", at=[0, .045, .54], when="fire", col="#e8faff", n=8), dict(kind="steam", at=[0, .13, .2], when="reload", col="#e8faff", n=5)])
def permafrost(g):
    b = g.body
    cy = .045
    # the runners: two tusks that sweep up ahead of the drill and curl in
    def tusk(s):
        P = [(s * .052, -.052, -.028), (s * .068, -.075, .06), (s * .088, -.088, .18), (s * .11, -.08, .31), (s * .132, -.035, .435), (s * .138, .045, .525), (s * .12, .128, .56), (s * .085, .18, .54), (s * .055, .196, .5)]
        R = (.0225, .0225, .0215, .02, .018, .0155, .0125, .0085, .003)
        loft(b, [(*p, r, r) for p, r in zip(P, R)], IVORY, n=10, p=2, step=2)
        for t, q in ((1.0, .0225), (3.1, .02)):  # steel sleeves that carry the frame
            i = int(t)
            p, e = Vector(P[i]), (Vector(P[i + 1]) - Vector(P[i - 1])).normalized()
            with aim(b, p - e * .011, p + e):
                b.lathe(0, 0, 0, [(q - .002, 0), (q + .0035, .002), (q + .0035, .02), (q - .002, .022)], DRILL, n=12)
        with aim(b, P[0], Vector(P[0]) * 2 - Vector(P[1])):
            b.lathe(0, -.016, 0, [(.0215, 0), (.026, .003), (.026, .02), (.02, .026), (0, .028)], DRILL, n=14)
    mirror(tusk)
    # the frame: a cast yoke behind, two hoops with feet on the tusks
    def frame(t):
        t.lathe(0, cy, -.012, [(0, -.026), (.03, -.024), (.05, -.014), (.09, -.004), (.094, .004), (.094, .018), (.088, .022)], STEEL_D, n=28, axis="z")
        loft(t, [(0, .02, -.03, .02, .024), (0, -.01, -.036, .017, .02), (0, -.022, -.05, .015, .015)], STEEL_D, n=12)
        for s in (-1, 1):
            loft(t, [(s * .03, .0, -.012, .02, .011), (s * .042, -.03, -.02, .016, .012), (s * .052, -.05, -.028, .02, .018)], STEEL_D, n=10)
    cast(b, DRILL, frame, voxel=.0042, tris=680, soft=40)
    for z, foot in ((.06, -.075), (.31, -.08)):
        ring_ = [(.0885, -.011), (.094, -.0105), (.096, -.007), (.096, .007), (.094, .0105), (.0885, .011)]
        b.lathe(0, cy, z, ring_, DRILL, n=26, axis="z", soft=35)
        w = .068 if z < .1 else .11
        for s in (-1, 1):
            strap(b, curve([(s * .066, cy - .066, z), (s * (w + .068) / 2, (cy - .066 + foot) / 2, z), (s * w, foot + .008, z)], 2), .02, .011, DRILL, side=Z, k=6)
            screw(b, (s * .096, cy, z), (s, 0, 0), .006, GOLD)
    # the bail, bound in red wool
    H = curve([(-.093, cy + .02, .06), (-.09, .14, .062), (-.064, .225, .074), (-.03, .256, .08), (.03, .256, .08), (.064, .225, .074), (.09, .14, .062), (.093, cy + .02, .06)], 2)
    b.tube(H, .0064, DRILL, n=7)
    b.lathe(-.04, .257, .08, [(.007, 0), (.013, .002)] + [(.013 + .0022 * (k % 2), .004 + .0072 * k) for k in range(11)] + [(.013, .078), (.007, .08)], WOOL_R, n=10, axis="x")
    # the handle: ash, in somebody's knitted sleeve
    b.lathe(0, -.022, -.195, [(0, -.004), (.012, -.003), (.0185, .003), (.02, .012), (.0165, .024), (.0155, .04), (.0155, .15)], WOOD, n=12, axis="z")
    b.lathe(0, -.022, -.052, [(.0155, 0), (.021, .002), (.021, .014), (.0165, .017)], GOLD, n=14, axis="z")
    knit(b, -.166, -.054, .0205, ("R", "NW", "N", "NNWN", "NWRW", "WRRR", "NWRW", "NNWN", "N", "WN", "R"), dict(N=WOOL_N, W=WOOL_W, R=WOOL_R))
    b.tube([(0, -.038, -.186), (0, -.052, -.19), (.002, -.066, -.187)], .0022, WOOL_R, n=5)
    b.lathe(.002, -.098, -.187, [(.0085, 0), (.0095, .012), (.007, .026), (.0045, .033), (0, .035)], WOOL_R, n=8)

    # the core, turning in its hoops
    c = g.part("core", (0, cy, 0), dict(kind="step", axis="z", angle=round(2 * PI, 4), time=.7))
    n = 26
    wob = lambda k, a: .0075 * sin(a + k * 1.9) + .004 * sin(3 * a + k * 2.7) + .002 * sin(5 * a + k)

    def layer(m, k, z0, z1, r, mat, e=.0045, pick=None, r2=None, wave=1.):
        f = lambda t, a: (z0 + wob(k, a) * wave) * (1 - t) + (z1 + wob(k + 1, a) * wave) * t
        lo, hi = r, r2 or r
        q = e / (z1 - z0)
        S = [(0, lo - e), (q, lo), (1 - q, hi), (1, hi - e)]
        grid(m, [[(rr * sin(a), rr * cos(a), f(t, a)) for a in (2 * PI * j / n for j in range(n))] for t, rr in S], mat, flip=True, pick=pick, soft=45)
    layer(c, 0, .012, .098, .083, SNOW, e=.007, r2=.085)
    layer(c, 1, .098, .128, .081, ICE_L)
    layer(c, 2, .128, .234, .0815, ICE_B)
    layer(c, 3, .234, .262, .0785, ICE_D)
    layer(c, 4, .262, .30, .0835, TAR, e=.009)
    layer(c, 5, .30, .366, .080, UMBER, e=.003)
    layer(c, 6, .366, .384, .082, STONE[0], e=.004)
    layer(c, 7, .384, .432, .0795, CLAY, e=.003, wave=.6)
    on = lambda a, z, r: Vector((r * sin(a), r * cos(a), z))
    # pebbles in the frozen soil, bubbles in the ice
    for i in range(9):
        a = i * 2.4 + .6
        c.ball(*on(a, .322 + .034 * ((i * .618) % 1), .0785), .0065 + .003 * (i % 2), STONE[i % 3], sub=1, s=(1, .8, 1.2))
    for i in range(9):
        a = i * 2.4
        c.ball(*on(a, .15 + .06 * ((i * .618) % 1), .0808), .0026 + .0012 * (i % 3), SNOW, sub=1)

    for i in range(5):  # cracks that ran and froze again
        a = i * 1.257 + .55
        P = [tuple(on(a + .09 * q * (-1) ** (q + i) + .05 * q, .132 + .023 * q, .0819)) for q in range(5)]
        c.tube(P, .0016, SNOW, n=3, r2=.0005)

    # the beast in the ice, both sides: a back, a hump, a high head
    prof = [(0, .30, .10), (.05, .52, -.02), (.10, .60, -.5), (.2, .66, -.5), (.205, .66, 0), (.42, .74, .02), (.5, .82, -.03), (.505, .82, -.5), (.6, .84, -.5), (.605, .84, .02), (.68, .74, .1), (.74, .88, .18), (.83, .97, .2), (.92, .84, .12), (.97, .55, .0), (1., .3, -.1)]
    for a0 in (-PI / 2 + .12, PI / 2 + .12):
        sg = 1
        zz = lambda u: .136 + .088 * u
        aa = lambda v: a0 + (.8 * (v - .25)) * (1 if a0 < 0 else -1)
        P = [[tuple(on(aa(v0 + (v1 - v0) * t), zz(u), .0826)) for u, v1, v0 in prof] for t in (0, .33, .66, 1)]
        grid(c, P, BEAST, wrap=False, flip=a0 > 0, soft=80)
        c.tube([tuple(on(aa(v), zz(u), .0828)) for u, v in ((.95, .3), (1.0, .02), (1.0, -.28), (1.06, -.44), (1.13, -.36))], .0032, BEAST, n=5, r2=.0018)
        c.tube([tuple(on(aa(v), zz(u), .0836)) for u, v in ((.93, .26), (1.05, .02), (1.17, .02), (1.2, .2))], .0021, IVORY, n=5, r2=.001)
    # a fern and a shell pressed into the soil
    for a0 in (-PI / 2 - .35, .5, PI / 2 + .6):
        st = [(a0 - .5 + 1.0 * t, .312 + .044 * t - .02 * sin(PI * t)) for t in (i / 10 for i in range(11))]
        c.tube([tuple(on(a, z, .0803)) for a, z in st], .0014, FERN, n=4)
        for i in range(1, 11):
            a, z = st[i]
            l = .021 * (1 - .085 * i)
            for s in (-1, 1):
                tip = on(a + .09, z + s * l, .0818)
                p, q, k = on(a - .035, z + s * .001, .0812), on(a + .035, z + s * .001, .0812), on(a + .085, z + s * l * .55, .0822)
                c.faces([tuple(p), tuple(q), tuple(k), tuple(tip)], [(0, 1, 2), (0, 2, 3)], FERN, double=True)
    for a0 in (-PI / 2 + .55, PI / 2 - .3):
        P = [tuple(on(a0 + (.021 * (.84 ** (k * .55)) * sin(k * .8)) / .08, .408 + .021 * (.84 ** (k * .55)) * cos(k * .8), .0805)) for k in range(17)]
        c.tube(P, .0062, FERN, n=4, r2=.0012)

    # icicles under the hoop
    for i, (x, z, L) in enumerate(((.0, .085, .05), (.035, .088, .034), (-.036, .09, .04), (.018, .1, .028), (-.018, .098, .03))):
        y = cy - math.sqrt(.096 ** 2 - x * x) + .004
        b.rod((x, y, .06 + (z - .085) * .4), (x, y - L * .6, .061), .0058, ICE_L, 6, r2=.0036)
        b.rod((x, y - L * .6, .061), (x, y - L, .061), .0036, ICE_L, 6, r2=.0004)

    # the crown, the other way round and faster
    k = g.part("crown", (0, cy, .438), dict(kind="spin", axis="z", idle=0, fire=-2.2))
    k.lathe(0, 0, -.004, [(.07, 0), (.083, .001), (.0865, .004), (.0865, .012), (.083, .015), (.083, .042), (.087, .046), (.087, .06), (.081, .066), (.069, .066), (.066, .05)], DRILL, n=26, axis="z", soft=35)
    for i in range(12):
        a = 2 * PI * i / 12
        with k.at(0, 0, 0, rz=a):
            o = .003 * (1 if i % 2 else -1)
            solid(k, [(-.015, .0695, .058), (.013, .0695, .058), (.013, .0855, .058), (-.015, .0855, .058), (.014, .071 + o, .094), (.007, .071 + o, .094), (.007, .084 + o, .094), (.014, .084 + o, .094)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 4, 5), (1, 2, 7, 4), (2, 3, 6, 7), (3, 0, 5, 6)], STEEL if i % 2 else GOLD, 20, bev=.0008)
    for i in range(6):  # flutes that carry the chips away
        a = 2 * PI * i / 6
        P = [(.0835 * sin(a + t * .55), .0835 * cos(a + t * .55), .013 + .024 * t) for t in (0, .33, .66, 1)]
        k.tube(P, .0036, BLUED, n=4)
    # what oozes out of the middle
    def ooze(t):
        t.lathe(0, 0, 0, [(0, .0), (.066, .004), (.0665, .036), (.055, .052), (.032, .062), (0, .065)], TAR, n=24, axis="z")
        for x, y, r in ((.02, .02, .03), (-.024, .012, .026), (.004, -.03, .03)):
            t.ball(x, y, .043, r, TAR, sub=2)
        run(t, [(.0, -.02, .062), (.0, -.05, .082), (.0, -.078, .1), (.0, -.1, .102), (.0, -.145, .1)], .015, .012)
        run(t, [(.024, -.022, .062), (.03, -.05, .08), (.034, -.07, .096), (.034, -.095, .098)], .01, .009)
    o = g.part("ooze", (0, cy, .438), dict(kind="beat", size=.04))
    cast(o, TAR, ooze, voxel=.0045, tris=640, soft=80)
    # a dial that has given up
    b.lathe(0, cy + .062, -.004, [(.024, .004), (.024, -.012), (.0205, -.0155), (.019, -.013), (0, -.013)][::-1], GOLD, n=18, axis="z")
    d = g.part("needle", (0, cy + .062, -.018), dict(kind="swing", axis="z", angle=1.4, time=.5))
    b.lathe(0, cy + .062, -.0172, [(0, -.0008), (.0188, 0), (.0188, .002)], PORCELAIN, n=16, axis="z")
    b.box(-.011, cy + .05, -.0182, .008, .004, .001, ICE_D, bev=0, rz=.6)
    d.prism([(-.002, -.004), (.002, -.004), (.0006, .016), (-.0006, .016)], .0014, CORAL, x=0, y=0, z=-.001, axis="z", bev=0)
    d.lathe(0, 0, -.003, [(0, 0), (.003, .0006), (.003, .003)], GOLD, n=8, axis="z")

    # in the street: a slice of the same ground
    x = g.loose("x_tar")
    n = 18
    for q, (z0, z1, r, mat) in enumerate(((-.17, -.115, .135, SNOW), (-.115, -.02, .13, ICE_B), (-.02, .06, .138, TAR), (.06, .15, .128, UMBER))):
        layer(x, q, z0, z1, r, mat, e=.012, wave=1.6)
    x.lathe(0, 0, -.168, [(0, -.012), (.07, -.01), (.125, .004)], SNOW, n=18, axis="z")
    x.lathe(0, 0, .142, [(.12, 0), (.07, .012), (0, .016)], UMBER, n=18, axis="z")
    for a, L in ((PI, .15), (PI + .8, .1), (PI - .7, .11), (.4, .07)):
        d = Vector((sin(a), cos(a), -.3))
        x.rod(tuple(d * .12 + Vector((0, 0, .02))), tuple(d * (.12 + L * .6)), .03, TAR, 7, r2=.012)
        x.ball(*(d * (.12 + L * .6)), .02, TAR, sub=1)


# ================================================================ Spilled Ink: a writing set in silver, both wells tipped over, and a feather that saw it all
SILV = M("d3dbe0", .26, .5, edge="ffffff", vary=.02)
SILV_D = M("8c98a4", .36, .5, edge="dfe8ee", vary=.03)
CUTG = Mat("a9dcee", .06, .06, glow=.07, wear=.5, dirt=0, rust=0, vary=.06, scale=9, edge="ffffff")
CUTG2 = Mat("dff6fc", .06, .04, glow=.1, wear=.5, dirt=0, rust=0, vary=.05, scale=9, edge="ffffff")
CUTG_D = Mat("5f9fc4", .08, .08, glow=.03, wear=.5, dirt=0, rust=0, vary=.06, scale=9, edge="e4f8ff")
CUTG_I = Mat("2c46b4", .07, .08, glow=.04, wear=.5, dirt=0, rust=0, vary=.06, scale=9, edge="b8d0ff")
CUTG_I2 = Mat("6f90e6", .07, .06, glow=.06, wear=.5, dirt=0, rust=0, vary=.06, scale=9, edge="e0ecff")
BLUEINK = M("131c5c", .1, .1, edge="5872e0", vary=.04, wear=.15)
PLUME = M("fffdf6", .7, 0, glow=.16, edge="ffffff", vary=.0, wear=.1, ao=.12)
PLUME_S = M("eef3f8", .7, 0, glow=.14, edge="ffffff", vary=.0, wear=.1, ao=.12)
QUILL = M("f3dfae", .3, 0, edge="fff6da")
WAX = M("c4181f", .22, .03, edge="ff7a70", vary=.05)
BLOT = M("f2a7a0", .9, 0, vary=.05, scale=20)
ROSEW = M("6b2a2c", .3, 0, vary=.15, scale=10, streak=.25, edge="b8686a")


def inkwell(m, full=lambda q: False):
    """A square well of cut glass, its mouth up along Y from 0. full(point): is there ink behind this facet. Corners cut away, every side a star of facets"""
    def oct_(w, c, y):
        return [(x, y, z) for x, z in ((w, c), (c, w), (-c, w), (-w, c), (-w, -c), (-c, -w), (c, -w), (w, -c))]
    st = [(.030, .018, 0), (.040, .025, .010), (.0405, .026, .054), (.029, .014, .073), (.0185, .0095, .078)]
    R = [oct_(*s) for s in st]
    vs = [p for r in R for p in r]
    fs = [tuple(range(8))[::-1]]
    sides = []
    for i in range(4):
        for j in range(8):
            q = (j + 1) % 8
            f = (i * 8 + j, i * 8 + q, i * 8 + 8 + q, i * 8 + 8 + j)
            if i == 1 and j % 2:
                sides.append(f)
            else:
                fs.append(f)
    mid = lambda V, f: sum((Vector(V[a]) for a in f), Vector()) / len(f)
    for wet, mat in ((False, CUTG), (True, CUTG_I)):
        m.faces(vs, [f[::-1] for f in fs if full(mid(vs, f)) == wet], mat, soft=10)
    for f in sides:  # the four big sides: a hobnail cross of facets
        A, B, C, D = (Vector(vs[a]) for a in f)
        n = (B - A).cross(D - A).normalized()
        n = n if n.dot((A + B + C + D) / 4 - Vector((0, .03, 0))) > 0 else -n
        P = lambda u, v, o: tuple(A * (1 - u) * (1 - v) + B * u * (1 - v) + C * u * v + D * (1 - u) * v + n * o)
        V, F1, F2, F3 = [], [], [], []
        for i in range(2):
            for j in range(2):
                k = len(V)
                u0, u1, v0, v1 = i / 2, (i + 1) / 2, j / 2, (j + 1) / 2
                V += [P(u0, v0, 0), P(u1, v0, 0), P(u1, v1, 0), P(u0, v1, 0), P((u0 + u1) / 2, (v0 + v1) / 2, .0055)]
                F1 += [(k + 2, k + 3, k + 4)]
                F2 += [(k + 1, k + 2, k + 4), (k + 3, k, k + 4)]
                F3 += [(k, k + 1, k + 4)]
        for F, mat in ((F1, CUTG2), (F2, CUTG), (F3, CUTG_D)):
            if (Vector(V[F[0][1]]) - Vector(V[F[0][0]])).cross(Vector(V[F[0][2]]) - Vector(V[F[0][0]])).dot(n) < 0:
                F = [q[::-1] for q in F]
            for wet in (False, True):
                G = [q for q in F if full(mid(V, q)) == wet]
                if G:
                    m.faces(V, G, (CUTG_I2 if mat is CUTG2 else CUTG_I if mat is CUTG else BLUEINK) if wet else mat, soft=8)
    m.lathe(0, .076, 0, [(.019, -.004), (.024, -.002), (.0245, .004), (.021, .008), (.021, .012), (.0255, .016), (.0255, .02), (.018, .021), (.0165, .012)], SILV, n=16)
    m.lathe(0, .076, 0, [(.0175, .013), (0, .0135)], BLUEINK, n=14)


def feather(m, st, half, lean, mat, shade, rib, n=6, cuts=()):
    """A feather along a line in the middle plane. half(t, side): how far the vane reaches. lean: turned toward the one who looks from above. The vane is bent like a gutter and combed back"""
    P = [Vector(p) for p in curve(st, n)]
    N = len(P) - 1
    D = [(P[min(N, i + 1)] - P[max(0, i - 1)]).normalized() for i in range(N + 1)]
    for s in (-1, 1):
        rows, W = [], []
        for i in range(N + 1):
            t = i / N
            side = X.cross(D[i]).normalized()
            u = side * cos(lean) + X * sin(lean)
            w = D[i].cross(u)
            h = half(t, s)
            if (i, s) in cuts:
                h *= .72
            rows.append([P[i] + u * s * h * k - D[i] * h * .1 * k + D[i] * h * .75 * k * k * (1 - max(0, t - .7) / .3) + w * (h * .16 * k * k) for k in (0, .5, 1)])
            W.append(w * .0015)
        grid(m, [[p + w for p in r] for r, w in zip(rows, W)], mat, wrap=False, flip=s < 0, pick=lambda i, j: shade if i % 3 == 0 and j == 1 else mat)
        grid(m, [[p - w for p in r] for r, w in zip(rows, W)], mat, wrap=False, flip=s > 0, pick=lambda i, j: shade if j == 0 else mat)
    m.tube([tuple(p) for p in P], .0048, rib, n=5, r2=.0012)


@fused("scattergun+tarpot", muzzle=[[.06, .05, .33], [-.06, .04, .33]], L=dict(p=[0, -.112, .235], n=[-.18, .98, .05], d=[-.74, -.1, .66], slip=.02), mag=[.08, .1, .2], off=[.2, .05, .14], act=[.02, .06, .1], load=[-.08, -.46, .36, .3, .02, 0],
       junk=[[0, .012, .18], [.08, -.055, .1], [-.08, -.055, .1]], line="#8fa4ff", flash=dict(kind="fan", col="#5a74ff", size=.42),
       fx=[dict(kind="drip", at=[-.06, -.14, .32], when="always", col="#141c5c", n=3), dict(kind="drip", at=[.06, .03, .32], when="fire", col="#141c5c", n=8), dict(kind="drip", at=[-.06, .03, .32], when="fire", col="#141c5c", n=8)])
def spilled_ink(g):
    b = g.body
    # the stand: a silver tray with a pierced gallery, swept up behind into a scroll
    def tray(t):
        P = [(x * 1.0, z) for x, z in ((.05, 0), (.095, .012), (.108, .06), (.1, .115), (.108, .17), (.1, .225), (.062, .262), (.03, .27))]
        P = P + [(-x, z) for x, z in P[::-1]]
        P = [(p[0], p[1]) for p in curve([(a, c, 0) for a, c in P + P[:1]], 2)][:-1]
        t.prism(P, .012, SILV, y=-.052, z=.035, axis="y", bev=.003)
        loft(t, [(0, -.046, .05, .05, .01), (0, -.035, .02, .034, .013), (0, -.024, -.01, .02, .016), (0, -.022, -.03, .0165, .0165)], SILV, n=14)
        for s in (-1, 1):  # cradles the wells lean in
            loft(t, [(s * .056, -.046, .17, .028, .012), (s * .056, -.02, .2, .022, .012), (s * .056, -.008, .215, .02, .011)], SILV, n=12)
            loft(t, [(s * .056, -.046, .1, .026, .012), (s * .056, -.012, .098, .018, .01), (s * .056, .012, .1, .016, .009)], SILV, n=12)
        # the pillar the quill stands in
        t.lathe(0, -.044, .1, [(0, 0), (.034, .0), (.024, .012), (.014, .028), (.013, .05), (.019, .064), (.021, .076), (.017, .08), (0, .08)], SILV, n=18)
    cast(b, SILV, tray, voxel=.0042, tris=1380, soft=40)
    b.tube([(x, -.0385, z + .035) for x, z in line([(.05, .006), (.09, .018), (.101, .06), (.094, .115), (.101, .17), (.094, .22), (.06, .254), (0, .264)], 3)], .0032, SILV_D, n=5)
    b.tube([(-x, -.0385, z + .035) for x, z in line([(.05, .006), (.09, .018), (.101, .06), (.094, .115), (.101, .17), (.094, .22), (.06, .254), (0, .264)], 3)], .0032, SILV_D, n=5)
    for s in (-1, 1):  # little ball feet
        for z in (.075, .255):
            b.ball(s * .07, -.057, z, .0105, SILV, sub=1)
    # spots on the tray, and who walked through them
    for x, z, r in ((-.07, .27, .016), (-.03, .283, .011), (.062, .277, .013)):
        b.ball(x, -.041, z, r, BLUEINK, sub=1, s=(1.2, .22, 1))
    for i in range(5):
        x, z = -.022 + .012 * (-1) ** i, .245 - .031 * i
        b.ball(x, -.0405, z, .0052, BLUEINK, sub=1, s=(1, .3, 1.1))
        for q in (-1, 0, 1):
            b.ball(x + q * .0048, -.0405, z - .0072 + abs(q) * .0016, .0021, BLUEINK, sub=0, s=(1, .4, 1))

    # the wells
    K = 1.3
    TIP = {1: 1.34, -1: 1.46}
    for s in (-1, 1):
        o = Vector((s * .06, .03, .155))
        with b.at(*o, rx=TIP[s], s=K):
            T = Matrix.Rotation(TIP[s], 3, "X")
            inkwell(b, lambda q: (T @ (q - Vector((0, .04, 0)))).y < .002)
            b.box(0, .078, -.026, .018, .008, .006, SILV, bev=.001)
        # its lid, thrown back
        lid = g.part("lid" + "rl"[s > 0], o + Matrix.Rotation(TIP[s], 3, "X") @ Vector((0, .086 * K, -.028 * K)), dict(kind="swing", axis="x", angle=.55, time=.4, also=dict(kind="lag", axis="x", angle=.12)))
        with lid.at(0, 0, 0, rx=-.35 if s > 0 else -.1, s=K):
            lid.cyl(-.009, 0, 0, .0036, .018, SILV_D, n=8, axis="x")
            with lid.at(0, .026, -.001, rx=-PI / 2):
                lid.lathe(0, 0, 0, [(.024, -.003), (.0255, 0), (.0255, .004), (.022, .009), (.0165, .013), (.010, .0145), (.005, .016), (.0035, .019), (.0062, .023), (.0055, .028), (0, .030)], SILV, n=16)
                lid.lathe(0, -.003, 0, [(0, .003), (.02, .002), (.024, 0)], SILV_D, n=16)

    # ink on its way out: one well in a sheet, the other thinks nobody has noticed
    def pour(t):
        t.ball(-.06, .044, .29, .024, BLUEINK, sub=2, s=(1, .9, .8))
        loft(t, [(-.06, .044, .272, .018, .016), (-.06, .034, .298, .023, .014), (-.06, .008, .316, .024, .011), (-.0605, -.03, .322, .019, .0095), (-.061, -.07, .322, .0125, .0095), (-.061, -.105, .321, .0095, .0095), (-.061, -.128, .32, .0125, .0125)], BLUEINK, n=12)
        t.ball(-.061, -.136, .32, .0152, BLUEINK, sub=2, s=(1, 1.25, 1))
        run(t, [(-.044, .03, .296), (-.041, .005, .31), (-.0405, -.03, .315), (-.0405, -.055, .315)], .0095, .0085, BLUEINK)
        run(t, [(-.077, .03, .296), (-.08, .008, .308), (-.081, -.012, .312)], .0085, .008, BLUEINK)
    p = g.part("pour", (0, 0, 0), dict(kind="slide", by=[0, -.008, .012], back=.25))
    cast(p, BLUEINK, pour, voxel=.004, tris=900, soft=80)

    def swell(t):
        t.ball(.06, .056, .285, .023, BLUEINK, sub=2, s=(1, .9, .8))
        run(t, [(.06, .05, .285), (.06, .034, .305), (.06, .012, .313), (.06, -.006, .314)], .0135, .0095, BLUEINK)
    q = g.part("swell", (0, 0, 0), dict(kind="slide", by=[0, -.006, .012], back=.25))
    cast(q, BLUEINK, swell, voxel=.004, tris=360, soft=80)
    for x, y, L, r in ((-.0405, -.054, .05, .0085),):
        d = g.part("drop", (x, y, .315), dict(kind="slide", by=[0, -.05, 0], back=.7))
        tear(d, 0, .004, 0, L, r, BLUEINK)

    # the feather
    f = g.part("quill", (0, .03, .1), dict(kind="lag", axis="z", angle=.14, also=dict(kind="swing", axis="x", angle=.16, time=.6)))
    vane = keys((0, 0), (.2, 0), (.3, .03), (.52, .07), (.74, .064), (.9, .036), (1, .001))
    feather(f, [(0, -.04, .002), (0, .05, -.016), (0, .15, -.022), (0, .25, .012), (0, .325, .085), (0, .355, .185), (0, .335, .275), (0, .29, .33)], lambda t, s: max(.002, vane(t) * (1.1 if s > 0 else .72)), .5, PLUME, PLUME_S, QUILL, n=5, cuts=((17, 1), (25, 1), (21, -1)))
    for k in range(4):  # down at the foot of the vane
        a = k * 1.6
        P = [(0, .052 + .012 * k, -.0165 - .001 * k), (.012 * cos(a), .062 + .012 * k, -.0165 + .012 * sin(a)), (.021 * cos(a), .082 + .012 * k, -.0165 + .018 * sin(a))]
        f.tube(P, .0036, PLUME, n=4, r2=.0008)

    # the grip: a stick of sealing wax, with the seal still warm at its end
    b.lathe(0, -.022, -.042, [(.0165, 0), (.0215, .002), (.0215, .008), (.0185, .011), (.0215, .014), (.0215, .02), (.0165, .024)], SILV, n=16, axis="z")
    ring8 = [(.0205 * cos(PI / 8 + PI / 4 * i), .0205 * sin(PI / 8 + PI / 4 * i)) for i in range(8)]
    b.stack.append(Matrix.Translation((0, -.022, 0)))
    b.prism(ring8, .115, WAX, z=-.0995, axis="z", bev=.003)
    for i in range(4):  # it says so in gold, as on a pencil
        b.box(0, .0188, -.075 - .012 * i, .008 if i % 3 else .012, .0006, .004, GOLD, bev=0)
    b.stack.pop()

    def seal(t):
        t.lathe(0, -.022, -.176, [(0, .001), (.02, .001), (.0225, -.003), (.029, -.002), (.032, .004), (.031, .011), (.026, .016), (.019, .02), (0, .022)], WAX, n=22, axis="z")
        for a, r in ((.4, .012), (1.7, .009), (2.9, .013), (4.3, .010), (5.4, .012)):
            t.ball(.026 * sin(a), -.022 + .026 * cos(a), -.167, r, WAX, sub=2, s=(1, 1, .62))
        run(t, [(.003, -.044, -.158), (.003, -.05, -.15), (.003, -.06, -.148), (.003, -.071, -.148)], .008, .007, WAX)
        for a, L in ((.6, .045), (2.0, .03), (4.6, .05)):
            loft(t, [(.021 * sin(a), -.022 + .021 * cos(a), -.158, .009, .005), (.0205 * sin(a), -.022 + .0205 * cos(a), -.158 + L * .6, .006, .004), (.0205 * sin(a), -.022 + .0205 * cos(a), -.158 + L, .0065, .0045)], WAX, n=8)
    cast(b, WAX, seal, voxel=.0034, tris=600, soft=60)
    st = [(.0165 * (1 if i % 2 == 0 else .42) * sin(PI * i / 5), .0165 * (1 if i % 2 == 0 else .42) * cos(PI * i / 5)) for i in range(10)]
    b.prism([(x, y - .022) for x, y in st][::-1], .003, WAX, z=-.1755, axis="z", bev=.001)

    # the blotter that rocks along under the left hand
    r = g.part("rocker", (0, -.062, .235), dict(kind="slide", by=[0, 0, -.045], back=.45, also=dict(kind="swing", axis="x", angle=.2, time=.45)))
    arc = [(.075 * sin(a), .016 - .068 * cos(a) + .0) for a in (-1.12 + 2.24 * i / 14 for i in range(15))]
    r.prism([(z, y) for z, y in arc] + [(.066, -.006), (-.066, -.006)], .052, ROSEW, axis="x", bev=.003)
    side_loft(r, [(z * 1.02, y - .0022) for z, y in arc], [(-.024, -.0022), (.024, -.0022), (.024, .0022), (-.024, .0022)], BLOT, soft=30)
    r.box(0, -.0075, 0, .058, .006, .142, SILV, bev=.0018)
    for z in (-.07, .07):
        r.cyl(-.029, -.005, z, .0052, .058, SILV, n=10, axis="x", bev=.001)
    r.ball(.005, -.0525, .012, .011, BLUEINK, sub=1, s=(1.1, .25, 1.4))
    r.ball(-.012, -.051, -.018, .007, BLUEINK, sub=1, s=(1.1, .3, 1.2))

    # the one who did it, looking the other way
    def cat(t):
        z = .038
        loft(t, [(0, -.02, z - .004, .0165, .0175), (0, -.002, z - .002, .0165, .0165), (0, .018, z + .003, .0115, .0125), (0, .032, z + .005, .008, .009)], PORCELAIN, n=12)
        t.ball(0, .043, z + .003, .0128, PORCELAIN, sub=2, s=(1.05, .95, 1))
        t.ball(0, .0395, z - .0085, .0062, PORCELAIN, sub=2, s=(1.1, .8, .8))
        for s in (-1, 1):
            t.cyl(s * .0078, .049, z + .003, .0052, .0125, PORCELAIN, n=6, r2=.0008)
            t.rod((s * .0065, .01, z - .012), (s * .0068, -.02, z - .0165), .0046, PORCELAIN, 8)
            t.ball(s * .0068, -.022, z - .019, .0056, PORCELAIN, sub=1)
    cast(b, PORCELAIN, cat, voxel=.0026, tris=620, smooth=4, soft=70)
    tl = g.part("tail", (.012, -.018, .047), dict(kind="tick", axis="y", angle=.5, time=.9))
    T = curve([(0, 0, 0), (.022, -.004, .006), (.036, .006, .0), (.038, .026, -.004), (.03, .038, -.004)], 3)
    tl.tube(T[:10], .0052, PORCELAIN, n=7, r2=.0044)
    tl.tube(T[9:], .0048, BLUEINK, n=7, r2=.0024)
    tl.ball(*T[-1], .0038, BLUEINK, sub=1)
    for s in (-1, 1):
        b.ball(s * .0068, -.0232, .0185, .0062, BLUEINK, sub=1, s=(1.05, .8, 1.05))
        b.ball(s * .0052, .0455, .0292, .0019, BLUEINK, sub=1)
    b.ball(0, .0415, .0245, .0016, CORAL, sub=1)
    b.torus(0, .0305, .0425, .0098, .0022, CORAL, n=12, k=5)
    b.ball(0, .0275, .033, .0032, GOLD, sub=1)

    # in the street: a blot with arms, and the stopper that went with it
    x = g.loose("x_tar")

    def blot(t):
        t.ball(0, 0, 0, .115, BLUEINK, sub=2, s=(1.1, .8, 1.15))
        for a, L, r in ((.3, .2, .034), (1.3, .15, .026), (2.2, .19, .03), (3.3, .13, .026), (4.2, .2, .032), (5.3, .16, .028)):
            d = Vector((sin(a), .25 * sin(a * 3), cos(a)))
            t.rod((0, 0, 0), tuple(d * L), r * 1.2, BLUEINK, 8, r2=r * .55)
            t.ball(*(d * L), r, BLUEINK, sub=2)
    cast(x, BLUEINK, blot, voxel=.012, tris=640, soft=80)
    x.ball(.05, .05, -.27, .026, BLUEINK, sub=1)
    x.ball(-.09, .02, -.24, .017, BLUEINK, sub=1)
    with x.at(.0, .075, .0, rx=-.5, rz=.4):
        x.lathe(0, 0, 0, [(.05, 0), (.056, .008), (.056, .018), (.045, .032), (.02, .042), (.012, .05), (.022, .062), (.018, .078), (0, .084)], SILV, n=12)


# ================================================================ Double Tar Pot: two copper drums on one beam, and a road that rolls out between them
ROSEC = M("e0855f", .24, .5, edge="ffd2b4", vary=.03, wear=.25)
ROSEC_D = M("a5543a", .32, .5, edge="eea684", vary=.03)
WHITE = M("f7f4ea", .22, .03, edge="ffffff", vary=.02)
GREEN = M("0f5a3c", .2, .05, edge="5cc494", vary=.04)
ROAD = M("24272f", .55, .02, edge="565d6a", vary=.12, scale=40, wear=.15)
EYE = Mat("ffc24a", .2, glow=.8, wear=0, dirt=0, vary=0)


@fused("tarpot+tarpot", muzzle=[[.135, .06, .31], [-.135, .06, .31]], L=dict(p=[0, .258, .15]), mag=[.12, .16, .17], off=[.26, .12, .12], act=[.05, .2, .16], load=[-.08, -.42, .3, .3, .1, 0],
       junk=[[0, .0, .05], [0, -.055, .3], [.0, .2, .185]], line="#ffb07a", flash=dict(kind="spit", col="#ffb888", size=.4),
       fx=[dict(kind="drip", at=[-.135, -.03, .305], when="always", col="#101116", n=2), dict(kind="drip", at=[.135, .02, .3], when="fire", col="#101116", n=8), dict(kind="drip", at=[-.135, .02, .3], when="fire", col="#101116", n=8), dict(kind="smoke", at=[.135, .11, .17], when="always", col="#9a94a0", n=1), dict(kind="smoke", at=[-.135, .11, .17], when="always", col="#9a94a0", n=1)])
def double_tar_pot(g):
    b = g.body
    zc, xc, yr, R = .17, .135, .055, .083
    # the road over the bridge
    way = line([(-.022, -.022), (.02, -.014), (.06, .008), (.11, .046), (.17, .064), (.23, .046), (.285, .006), (.33, -.022), (.375, -.034), (.4085, -.036)], 2)
    W = .034


    def road(m, path, under, over, soft=40):
        """Two layers, black over white, seen from the edge as well"""
        N, rows = len(path), []
        for i, (z, y) in enumerate(path):
            (z0, y0), (z1, y1) = path[max(0, i - 1)], path[min(N - 1, i + 1)]
            d = Vector((z1 - z0, y1 - y0)).normalized()
            rows.append([(u, y + d.x * v, z - d.y * v) for u, v in ((-W, under), (W, under), (W, 0), (W, over), (-W, over), (-W, 0))])
        grid(m, rows, ROAD, pick=lambda i, j: WHITE if j in (0, 1, 5) else ROAD, soft=soft)
    road(b, way, -.0078, .0065)
    for s in (-1, 1):  # copper kerbs
        side_loft(b, way[2:], [(s * (W - .001), -.011), (s * (W + .0055), -.011), (s * (W + .0055), .0085), (s * (W + .003), .0105), (s * (W - .001), .0085)], ROSEC, soft=30)

    def along(P, d):
        """The place and slope d meters down the road"""
        for (z0, y0), (z1, y1) in zip(P, P[1:]):
            l = math.hypot(z1 - z0, y1 - y0)
            if d <= l:
                return z0 + (z1 - z0) * d / l, y0 + (y1 - y0) * d / l, math.atan2(y1 - y0, z1 - z0)
            d -= l
        return *P[-1], 0
    def dash(m, P, d, L=.02, w=.0052, lift=.0062):
        z, y, a = along(P, d)
        with m.at(0, y, z, rx=-a):
            m.box(0, lift, 0, w, .0014, L, WHITE, bev=0)
    for i in range(12):
        dash(b, way, .05 + .034 * i)
    for i in range(7):  # cat's eyes along both kerbs
        z, y, a = along(way, .068 + .062 * i)
        for s in (-1, 1):
            with b.at(s * (W + .0028), y, z, rx=-a):
                b.box(0, .009, 0, .0075, .0055, .011, WHITE, bev=0, taper=(.7, .7))
                b.box(0, .0106, .0052, .0052, .003, .0018, EYE, bev=0)
    # what carries it: a cast rib under the deck, pierced like a viaduct
    under = [(z, y - .011) for z, y in way[2:17]]
    lo = [(.30, -.038), (.24, -.028), (.17, -.026), (.1, -.03), (.05, -.04), (.0, -.038)]
    def rib(t):
        t.prism((under + lo)[::-1], .017, WHITE, axis="x", bev=0)
    def holes(t):
        for z, y, r in ((.17, .012, .024), (.12, .001, .0165), (.22, .001, .0165)):
            t.cyl(-.05, y, z, r, .1, WHITE, n=12, axis="x")
    cut(b, WHITE, rib, holes, bev=0)

    # the roll of road that is still to come
    c = Vector((0, .018, .408))
    ro = g.part("roll", c, dict(kind="swing", axis="x", angle=.75, time=.5))
    P, a = [], -PI / 2
    while a < 4.4 * PI:  # finer where it is wide
        r = .054 - .0158 * (a + PI / 2) / (2 * PI)
        P.append((r * cos(a), r * sin(a)))
        a += .0165 / r
    road(ro, P, -.0072, .0062, soft=60)
    ro.cyl(-W - .008, 0, 0, .0085, 2 * W + .016, ROSEC, n=12, axis="x", bev=.0015)
    for s in (-1, 1):
        boss(ro, s * (W + .006), 0, 0, [(.0145, 0), (.0145, .003), (.011, .006), (.005, .0075), (0, .008)], ROSEC, s=s, n=14)

    # the gate over the road and the beam of a pair of scales
    for s in (-1, 1):
        strap(b, curve([(s * .043, .03, zc), (s * .0425, .08, zc), (s * .036, .13, zc), (s * .012, .172, zc)], 3), keys((0, .034), (.4, .021), (1, .024)), keys((0, .017), (.4, .0125), (1, .015)), WHITE, side=Z, k=6, sq=.8)
        strap(b, curve([(0, .178, zc), (s * .035, .184, zc), (s * .075, .173, zc), (s * .108, .163, zc), (s * .135, .168, zc), (s * .151, .184, zc), (s * .146, .202, zc), (s * .132, .2, zc)], 3), keys((0, .028), (.45, .018), (1, .0085)), keys((0, .021), (.45, .0145), (1, .007)), WHITE, side=Z, k=6, sq=.8)
        b.ball(s * .1325, .2, zc, .0056, ROSEC, sub=1)
        strap(b, curve([(s * .008, .178, zc), (s * .026, .207, zc - .008), (s * .046, .232, zc - .017), (s * .051, .25, zc - .02), (s * .049, .264, zc - .02)], 3), keys((0, .022), (.5, .0135), (1, .0145)), keys((0, .017), (.5, .0105), (1, .0115)), WHITE, side=Z, k=6, sq=.8)
    b.lathe(0, .178, zc - .014, [(.0195, 0), (.021, .002), (.021, .026), (.0195, .028)], WHITE, n=20, axis="z")
    b.lathe(-.048, .258, .15, [(0, 0), (.0105, .0005), (.0125, .003), (.0125, .007), (.0105, .0095)], ROSEC, n=14, axis="x")
    b.lathe(.048, .258, .15, [(0, 0), (.0105, -.0005), (.0125, -.003), (.0125, -.007), (.0105, -.0095)][::-1], ROSEC, n=14, axis="x")
    b.lathe(-.040, .258, .15, [(.0105, 0), (.0135, .016), (.0148, .04), (.0135, .064), (.0105, .08)], GREEN, n=14, axis="x")
    # the pointer that says how even they are
    for s in (-1, 1):
        b.lathe(0, .178, zc + s * .0125, [(.0165, 0), (.0165, .0025), (.0135, .0035), (0, .0035)][::1], ROSEC, n=18, axis="z") if s > 0 else b.lathe(0, .178, zc - .016, [(0, 0), (.0135, 0), (.0165, .001), (.0165, .0035)], ROSEC, n=18, axis="z")
    nd = g.part("pointer", (0, .178, zc + .017), dict(kind="tick", axis="z", angle=.2, time=1.1))
    nd.prism([(-.0042, .0), (.0042, .0), (.0022, -.045), (0, -.056), (-.0022, -.045)][::-1], .0024, ROSEC, axis="z", bev=.0006)
    nd.ball(0, 0, .001, .0062, GOLD, sub=1)
    nd.torus(0, -.063, 0, .0068, .002, ROSEC, n=12, k=5, axis="z")

    # the bails the pots hang in
    def bail(s):
        x = s * xc
        Q = curve([(x - .0925, yr + .004, zc), (x - .09, yr + .035, zc), (x - .062, yr + .083, zc), (x - .012, yr + .1, zc), (x + .012, yr + .1, zc), (x + .062, yr + .083, zc), (x + .09, yr + .035, zc), (x + .0925, yr + .004, zc)], 2)
        b.tube(Q, .0052, ROSEC, n=6)
        b.torus(x, yr + .107, zc, .0105, .0036, GOLD, n=12, k=4, axis="z")
        for q in (-1, 1):
            b.lathe(x + q * .0925 - .0045, yr, zc, [(0, 0), (.011, .001), (.011, .008), (0, .009)], GOLD, n=10, axis="x")
    mirror(bail)

    # the pots, that tip together
    def pot(s):
        p = g.part("pot" + "rl"[s > 0], (s * xc, yr, zc), dict(kind="swing", axis="x", angle=.32, time=.65, also=dict(kind="lag", axis="x", angle=.1)))
        n = 26
        prof = [(.027, -.0975), (.05, -.087), (.067, -.07), (.077, -.048), (.0815, -.024), (.083, -.004)]
        p.lathe(0, 0, 0, prof, ROSEC, n=n, soft=60)
        # the rim, drawn out into a lip ahead
        def lipped(r, y, k):
            o = []
            for j in range(n):
                a = 2 * PI * j / n
                d = (a + PI) % (2 * PI) - PI
                e = math.exp(-(d / .3) ** 2) * k
                o.append((r * sin(a) * (1 - .12 * e / .05), y - e * .12, r * cos(a) + e))
            return o
        S = [(.083, -.005, 0), (.088, .002, .026), (.0928, .007, .044), (.0915, .012, .046), (.084, .008, .032), (.0795, -.01, .0)]
        grid(p, [lipped(*q) for q in S], ROSEC, soft=50)
        # white band with its middle line, a bead below it
        q = lambda y: keyline(y, tuple((h, r) for r, h in prof))
        p.lathe(0, 0, 0, [(q(-.030), -.030), (q(-.028) + .0022, -.029), (q(-.014) + .0022, -.013), (q(-.012), -.012)], WHITE, n=n, soft=60)
        p.torus(0, -.0335, 0, q(-.0335) + .0005, .0024, GOLD, n=n, k=3)
        for j in range(10):
            a = 2 * PI * (j + .5) / 10
            with p.at(0, -.0232, 0, ry=a):
                p.box(0, 0, q(-.02) + .0021, .022, .0042, .0014, ROAD, bev=0)
        # tuning keys, as on a drum
        for j in range(6):
            a = 2 * PI * (j + .5) / 6
            if j in (0, 5):
                a += -.28 if j else .28
            u, v = sin(a), cos(a)
            p.rod((.091 * u, -.047, .091 * v), (.0935 * u, .013, .0935 * v), .0027, GOLD, 5)
            p.ball(.0905 * u, -.049, .0905 * v, .0056, GOLD, sub=0)
            p.rod((.0935 * u - .009 * v, .0165, .0935 * v + .009 * u), (.0935 * u + .009 * v, .0165, .0935 * v - .009 * u), .003, GOLD, 5)
        # the foot: a white drop
        p.lathe(0, 0, 0, [(0, -.123), (.005, -.121), (.0072, -.115), (.0045, -.109), (.014, -.105), (.03, -.0965)], WHITE, n=12)

        def tar(t):
            t.lathe(0, 0, 0, [(0, -.014), (.08, -.012), (.08, .0), (.066, .007), (.03, .012), (0, .013)], TAR, n=24)
            for x, z, r in ((.028, -.02, .021), (-.03, .008, .024), (.012, .035, .019)):
                t.ball(x, .008, z, r, TAR, sub=2, s=(1, .6, 1))
            L = .15 if s < 0 else .085
            loft(t, [(0, .002, .05, .034, .009), (0, .004, .09, .027, .009), (0, .0035, .124, .0205, .010), (0, -.012, .1385, .017, .0095), (0, -.012 - L * .4, .1385, .0105, .0085), (0, -.012 - L * .75, .137, .008, .008), (0, -.012 - L, .1365, .0115, .0115)], TAR, n=12)
            t.ball(0, -.018 - L, .1365, .0145, TAR, sub=2, s=(1, 1.3, 1))
            if s > 0:
                run(t, [(.022, .004, .1), (.024, -.004, .118), (.024, -.026, .1185), (.024, -.044, .118)], .0078, .0075)
            else:
                run(t, [(-.02, .004, .1), (-.0225, -.004, .118), (-.0225, -.03, .1185), (-.0225, -.062, .1175)], .008, .0075)
        cast(p, TAR, tar, voxel=.004, tris=500, soft=80)
    mirror(pot)

    # the grip: green lacquer, fluted, a copper dome behind
    b.lathe(0, -.022, -.034, [(.0165, 0), (.021, .002), (.0225, .008), (.0195, .014), (.025, .022), (.022, .036)], ROSEC, n=16, axis="z")
    fl = lambda k: [((1 - .09 * (i % 2)) * cos(PI * i / k), (1 - .09 * (i % 2)) * sin(PI * i / k)) for i in range(2 * k)]
    Zs = (-.158, -.150, -.13, -.1, -.066, -.042, -.033)
    Rs = (.0165, .0185, .0215, .0228, .0205, .0172, .0165)
    sweep(b, [(0, -.022, z) for z in Zs], fl(9), GREEN, scale=lambda t: Rs[round(t * 6)], soft=35)
    b.lathe(0, -.022, -.186, [(0, 0), (.009, .001), (.018, .006), (.0225, .014), (.0225, .02), (.018, .026)], ROSEC, n=16, axis="z")
    b.lathe(0, -.022, -.1605, [(.0195, 0), (.0222, .001), (.0222, .005), (.0195, .006)], WHITE, n=18, axis="z")

    # in the street: a slab of the road itself, still soft
    x = g.loose("x_tar")
    Q = line([(-.24, .0), (-.15, .04), (-.02, .045), (.09, .0), (.15, -.06), (.13, -.12)], 3)
    side_loft(x, Q, [(-.11, -.02), (.11, -.02), (.11, .02), (-.11, .02)], ROAD, soft=35)
    for d in (.05, .16, .27, .38):
        z, y, a = along(Q, d)
        with x.at(0, y, z, rx=-a):
            x.box(0, .019, 0, .03, .008, .062, WHITE, bev=0)

    def wet(t):
        t.ball(0, -.02, .0, .1, TAR, sub=2, s=(1.15, .6, 1.3))
        for px, pz, L in ((.07, .06, .09), (-.06, -.03, .11), (.03, -.13, .07), (-.03, .11, .06)):
            t.rod((px, -.02, pz), (px, -.05 - L, pz - .03), .034, TAR, 8, r2=.018)
            t.ball(px, -.05 - L, pz - .03, .024, TAR, sub=2)
    cast(x, TAR, wet, voxel=.012, tris=520, soft=80)
