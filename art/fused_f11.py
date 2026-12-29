"""Fused harpoon guns: a ray, a smokehouse, a ship's wheel between oars, a runabout and a block of ice."""
from fuse_lib import *


def skin(m, rows, mat, soft=50, caps=True, close=True):
    """A skin over rows of points, every row a ring round the shape. mat: one surface, or mat(i, j) for the patch from row i and point j on"""
    f = mat if callable(mat) else (lambda i, j: mat)
    k, N = len(rows[0]), len(rows)
    vs = [tuple(p) for r in rows for p in r]
    by = {}
    for i in range(N - 1):
        for j in range(k if close else k - 1):
            q = (j + 1) % k
            s = f(i, j)
            by.setdefault(id(s), (s, []))[1].append((i * k + j, i * k + q, i * k + k + q, i * k + k + j))
    if caps:
        for i, r in ((0, tuple(range(k))[::-1]), (N - 1, tuple(range((N - 1) * k, N * k)))):
            s = f(min(i, N - 2), 0)
            by.setdefault(id(s), (s, []))[1].append(r)
    # which way is out: the whole thing decides, not each patch
    c = [Vector(v) for v in vs]
    vol = sum(c[q[0]].dot(c[q[a]].cross(c[q[a + 1]])) for _, fs in by.values() for q in fs for a in range(1, len(q) - 1))
    for s, fs in by.values():
        used = sorted({v for q in fs for v in q})
        ix = {v: n for n, v in enumerate(used)}
        m.faces([vs[v] for v in used], [tuple(ix[v] for v in (q if vol > 0 else q[::-1])) for q in fs], s, soft=soft)


def button(m, p, n, r, mat, h=.0022, k=8):
    """A low round button lying on a surface that faces n"""
    p, n = Vector(p), Vector(n).normalized()
    with aim(m, p - n * .0015, p + n):
        m.lathe(0, 0, 0, [(r, 0), (r * .93, .0015 + h * .55), (r * .5, .0015 + h), (0, .0015 + h * 1.08)], mat, n=k, soft=60)


# ================================================================ Stingray: a ray whose wings ripple, white buttons on its back, a current down its line
INDIGO = M("3338a0", .5, .1, edge="8f99f4", vary=.1, scale=7)
INDIGO_D = M("262a72", .36, .15, edge="7f88e6")
BELLY = M("dfe6f0", .42, 0, edge="ffffff", vary=.04)
SHAG = M("cfd9e4", .7, 0, vary=.14, scale=120, edge="ffffff")
KNOTS = M("1f2352", .7, 0, vary=.1, edge="5a62b0")
VOLT = Mat("8ff0ff", .3, glow=1, wear=0, dirt=0, rust=0, vary=.02)
VOLT_D = Mat("4ab6ff", .3, glow=.6, wear=0, dirt=0, rust=0, vary=.02)
SEALINE = M("f2e6a6", .7, 0, vary=.08, scale=60, edge="fffbe0")


def barb(m, s, L, coil=6, shaft=.0, glow=True):
    """A ray's sting with its tip at z = L: a flat blade with teeth that look back, a live core along its middle, copper wound round its root"""
    b = L - .2 * s
    e = [(L, 0)]
    for i in range(5):
        z = L - .042 * s - i * .028 * s
        w = (.013 + .0035 * i) * s
        e += [(z, w * 1.02), (z - .011 * s, w * 1.28), (z - .006 * s, w * .74)]
    e += [(b + .012 * s, .012 * s), (b, .009 * s)]
    m.prism([(y, z) for z, y in e] + [(-y, z) for z, y in e[:0:-1]], .011 * s, BELLY, y=-.0055 * s, axis="y", bev=.0026 * s)
    if glow:
        for k in (1, -1):
            m.prism([(-.0028 * s, b + .02 * s), (.0028 * s, b + .02 * s), (.0034 * s, L - .09 * s), (0, L - .035 * s), (-.0034 * s, L - .09 * s)], .002 * s, VOLT, y=k * .0055 * s - .001 * s, axis="y", bev=0)
    m.lathe(0, 0, b - .012 * s, [(.008 * s, 0), (.0145 * s, .004 * s), (.0145 * s, .013 * s), (.01 * s, .022 * s), (.0, .023 * s)], COPPER, n=10, axis="z")
    m.cyl(0, 0, shaft, .0075 * s, b - shaft, INDIGO_D, n=8, axis="z")
    helix(m, .0105 * s, .0032 * s, b - .012 * s - coil * .0072 * s, b - .014 * s, coil, COPPER, per=8, n=4)


WR = .064


def wing_at(u, v, top):
    """A place on the left wing. u: 0 at the root, 1 at the tip. v: 0 at the front edge, 1 at the back"""
    x = WR + (.285 - WR) * u
    lead = .335 - .02 * u - .235 * u ** 1.75
    trail = -.12 + .035 * sin(PI * min(1, u * 1.05)) * 1.3 + .178 * u ** 2.6
    z = lead + (trail - lead) * v
    th = (.03 * (1 - u) ** 1.25 + .0035) * (sin(PI * min(1, v * 1.02) ** .62) ** .75 if 0 < v < 1 else 0)
    mid = .026 + .012 * sin(PI * u) * (1 - v) + .085 * u ** 2.4 - .02 * u * v + .013 * u * sin(v * 6.2 + u * 1.5)
    return Vector((x, mid + (th if top else -th * .8), z))


@fused("arcrod+harpoon", muzzle=[0, .03, .5], line="#8ff0ff", L=dict(p=[0, -.1, .19], n=[-.98, .06, -.1], d=[-.12, .05, 1]), butt=[0, -.045, -.325], sight=[0, .125, -.06], mag=[.02, .06, .42], off=[.1, .03, .36], act=[.05, .08, .1],
       junk=[[.055, .055, .24], [-.055, .055, .24], [0, .052, -.09], [0, -.03, .3]],
       flash=dict(kind="spit", col="#8ff0ff", size=.6), fx=[dict(kind="arc", at=[.058, .024, .43], to=[-.058, .024, .43], when="fire", col="#a8f4ff", n=7), dict(kind="arc", at=[.058, .024, .43], to=[0, .03, .5], when="always", col="#7fe0ff", n=1), dict(kind="glow", at=[0, .02, .12], when="always", col="#69c8ff", n=2), dict(kind="spark", at=[0, .03, .46], when="fire", col="#d8fbff", n=7)])
def stingray(g):
    b = g.body
    # the trunk: indigo above, pale below, thick over the shoulders and thin to both ends
    wd = keys((0, .019), (.2, .05), (.5, .083), (.72, .08), (.9, .056), (1, .04))
    hi = keys((0, .046), (.25, .06), (.52, .074), (.75, .071), (1, .058))
    lo = keys((0, .012), (.25, -.014), (.5, -.036), (.8, -.03), (1, .002))
    Z0, ZL, K, N = -.145, .52, 22, 15
    rows = []
    for i in range(N + 1):
        t = i / N
        w, a, c = wd(t), hi(t), lo(t)
        e = .026 + .004 * (1 - t)
        r = []
        for j in range(K):
            q = 2 * PI * j / K
            s, k = sin(q), cos(q)
            r.append((w * math.copysign(abs(k) ** .82, k), e + (a - e if s > 0 else e - c) * math.copysign(abs(s) ** .9, s), Z0 + ZL * t))
        rows.append(r)
    skin(b, rows, lambda i, j: INDIGO if j < K / 2 else BELLY, soft=60)
    # wings: one sheet each, they ripple
    for s in (1, -1):
        w = g.part("wing_l" if s > 0 else "wing_r", (s * WR, .026, .1), dict(kind="tick", axis="z", angle=-s * .055, time=1.1, also=dict(kind="swing", axis="z", angle=s * .3, time=.5)))
        P = lambda u, v, top: Vector((s * (wing_at(u, v, top).x - WR), wing_at(u, v, top).y - .026, wing_at(u, v, top).z - .1))
        U, V = 10, 9
        rows = []
        for i in range(U + 1):
            u = (i / U) ** .9
            u = -.12 if i == 0 else min(u, .995)
            uu = max(u, 0)
            top = [P(uu, (j / V) ** 1.15, 1) for j in range(V + 1)]
            bot = [P(uu, (j / V) ** 1.15, 0) for j in range(1, V)]
            r = top + bot[::-1]
            if i == 0:
                r = [Vector((p.x - s * .02, p.y, p.z * .94)) for p in r]
            rows.append(r)
        skin(w, rows, lambda i, j: INDIGO if j < V else BELLY, soft=60)
        # porcelain buttons, big ones inland and small ones to the edge
        spots = [(.2, .3, .0125), (.16, .56, .0105), (.33, .47, .0135), (.34, .73, .0095), (.42, .24, .0095), (.5, .6, .0105), (.56, .38, .01), (.66, .56, .0085), (.7, .33, .007), (.79, .48, .0065), (.88, .45, .005), (.26, .13, .0075), (.18, .8, .008), (.48, .84, .0065), (.62, .77, .006)]
        for u, v, r in spots:
            p = P(u, v, 1)
            n = (P(u + .02, v, 1) - p).cross(P(u, v + .02, 1) - p)
            button(w, p, n if n.y > 0 else -n, r, PORCELAIN, k=8 if r > .009 else 6)
        # a copper wire let in along the back edge
        w.tube([tuple(P(u, .985, 1) + Vector((0, .0005, 0))) for u in [.02, .15, .3, .45, .6, .75, .88, .97]], .0028, COPPER, n=5)
    # gill slits, lit from within
    for s in (1, -1):
        for i in range(5):
            z = .2 - i * .031
            t = (z - Z0) / ZL
            pt = []
            for q in (.42, .62, .82, 1.0):
                a = q * PI / 2 * .74 + .1
                k, h = cos(a), sin(a)
                e = .026 + .004 * (1 - t)
                pt.append((s * wd(t) * k ** .82 * 1.004, e + (hi(t) - e) * h ** .9 * 1.004, z + .012 * (1 - q)))
            strap(b, curve(pt, 2), keys((0, .003), (.5, .0085), (1, .003)), .003, VOLT_D, side=Z, k=6)
    # the reel sunk in the middle of the back, with the line wound flat on it
    b.lathe(0, .066, .115, [(.047, -.006), (.049, .006), (.0465, .0095), (.0425, .0095), (.041, .004), (0, .004)], COPPER, n=20)
    r = g.part("reel", (0, .0715, .115), dict(kind="spin", axis="y", idle=0, fire=2.5))
    for i, R in enumerate((.0375, .031, .0245, .018)):
        r.torus(0, .001 + .0006 * i, 0, R, .0039, SEALINE, n=16, k=4)
    r.lathe(0, 0, 0, [(.015, 0), (.0145, .006), (.009, .0085), (.0075, .013), (0, .014)], COPPER, n=12)
    r.rod((-.013, .0075, 0), (.013, .0075, 0), .003, PORCELAIN, 6)
    b.tube(curve([(0, .0775, .15), (.003, .083, .175), (0, .076, .23), (0, .068, .3)], 4), .0034, SEALINE, n=5)
    # snout: a copper collar, and two horns that curl in front of it
    b.lathe(0, .03, .355, [(.041, 0), (.043, .008), (.039, .016), (.031, .024), (.03, .04), (.034, .044), (.034, .052), (.025, .053), (.024, .03), (0, .03)], COPPER, n=20, axis="z")
    b.torus(0, .03, .372, .0375, .0042, PORCELAIN, n=18, k=6, axis="z")
    for s in (1, -1):
        loft(b, [(s * .05, .024, .3, .026, .016), (s * .071, .022, .352, .02, .0145), (s * .078, .02, .4, .013, .012), (s * .068, .022, .438, .0085, .009)], INDIGO, n=8, p=2, step=3)
        b.lathe(s * .0675, .0222, .431, [(.0095, 0), (.0105, .004), (.0082, .009), (.007, .02), (0, .026)], COPPER, n=8, axis="z")
    h = g.part("sting", (0, .03, .2), dict(kind="slide", by=[0, 0, .07], back=.45, also=dict(kind="drop", by=[0, 0, .2])))
    barb(h, 1.0, .385, coil=7, shaft=.1)
    # tail: thin, banded, round under itself; the sting at its end glows
    path = curve([(0, .029, -.13), (0, .026, -.19), (0, .012, -.255), (0, -.024, -.312), (0, -.075, -.318), (0, -.108, -.278), (0, -.112, -.232)], 4)
    n = len(path) - 1
    rt = keys((0, .0175), (.35, .0115), (.6, .0125), (1, .006))
    sweep(b, path, oval(1, 1, 9), INDIGO, scale=lambda t: (rt(t) * (1 + .5 * math.exp(-((t - .56) / .16) ** 2)), rt(t)), soft=60)
    for t in (.16, .3, .42, .74, .86):
        i = round(t * n)
        p, q = Vector(path[i]), Vector(path[i + 1])
        with aim(b, p, q):
            b.lathe(0, -.004, 0, [(rt(t) * .95, 0), (rt(t) + .0026, .0015), (rt(t) + .0026, .0065), (rt(t) * .95, .008)], PORCELAIN if t < .8 else COPPER, n=10)
    strap(b, [tuple(Vector(p) + Vector((0, 0, -.009))) for p in path[11:17]], keys((0, .012), (.5, .032), (1, .014)), .009, SHAG, side=X, k=8)
    p, q = Vector(path[-1]), Vector(path[-1]) - Vector(path[-3])
    with aim(b, p - q.normalized() * .004, p + q.normalized() * .05):
        b.lathe(0, 0, 0, [(.0085, 0), (.0085, .006), (.0055, .008), (.0095, .016), (.006, .03), (0, .058)], VOLT, n=8)
    # grips: ray skin laced with dark cord, and a stack of porcelain in front
    loft(b, [(0, -.02, .012, .021, .032), (0, -.045, .006, .0165, .0245), (0, -.09, -.006, .0185, .027), (0, -.135, -.02, .0165, .0245), (0, -.152, -.026, .019, .027)], SHAG, n=12, p=2.3, step=3)
    for d in (1, -1):
        for k in range(2):
            pt = []
            for i in range(15):
                t = i / 14
                a = d * (t * 2.0 * 2 * PI + k * PI)
                y = -.048 - .088 * t
                pt.append((.0192 * cos(a), y, .005 - .024 * t + .0278 * sin(a)))
            b.tube(pt, .0024, KNOTS, n=3)
    b.lathe(0, -.166, -.028, [(0, 0), (.012, .001), (.02, .007), (.021, .014), (.017, .018)], COPPER, n=14)
    b.lathe(0, -.158, .19, [(0, -.004), (.01, -.003), (.013, .004), (.0125, .012)], COPPER, n=12)
    pr = [(.0115, .008)]
    for i in range(4):
        y = .014 + i * .025
        pr += [(.0155, y - .002), (.0195, y + .003), (.0195, y + .0085), (.0145, y + .016)]
    b.lathe(0, -.158, .19, pr + [(.0165, .115), (.027, .128), (.03, .14)], PORCELAIN, n=12, soft=60)
    trigger(b, z=.05, y=-.03, mat=COPPER, guard=INDIGO_D, z1=.112, low=-.085)
    for s in (1, -1):
        screw(b, (s * .066, .052, .02), (s * .75, .6, 0), .005, COPPER)
    x = g.loose("x_harpoon")
    with x.at(0, 0, 0):
        barb(x, 2.15, .48, coil=6, shaft=-.36)
        x.lathe(0, 0, -.4, [(0, 0), (.012, .003), (.02, .012), (.02, .024), (.013, .034), (.013, .06)], PORCELAIN, n=10, axis="z")
        x.torus(0, 0, -.41, .022, .007, COPPER, n=10, k=4, axis="x")


# ================================================================ Smokehouse: a tarred shed over a fire, golden fish on a rail over the hot barrel, a ham for a stock
TARRED = M("41383a", .62, .05, vary=.18, scale=22, streak=.3, edge="9a8678")
TARRED_L = M("574a48", .62, .05, vary=.16, scale=22, streak=.3, edge="b39c8a")
TRIMW = M("f1ead8", .5, 0, vary=.05, edge="ffffff")
DOORRED = M("d8352a", .4, .05, vary=.07, edge="ff9a80")
SHINGLE = M("a3b9bc", .7, 0, vary=.2, scale=40, edge="dfeceb")
SHINGLE_D = M("809aa0", .7, 0, vary=.2, scale=40, edge="c4d6d8")
FISH = M("ffc044", .3, .15, vary=.14, scale=30, edge="fff0a8")
FISH_B = M("c8641e", .32, .2, vary=.14, scale=30, edge="ffc070")
STOVE = M("3f444c", .46, .4, edge="98a2ae")
HAM = M("b2492f", .28, .02, vary=.16, scale=16, edge="f0a070")
HAMCUT = M("f08d86", .45, 0, vary=.1, scale=30, edge="ffc4ba")
FAT = M("fbe9cf", .5, 0, vary=.05, edge="ffffff")
TWINE = M("ecd9a8", .85, 0, vary=.08, edge="fff5d8")
BIRCH = M("efe8da", .6, 0, vary=.12, scale=40, streak=.3, edge="ffffff")
HOOKS = M("8b949b", .36, .5, edge="e4ecf0")
COAL = Mat("ff8a2a", .6, glow=1, wear=0, dirt=0, rust=0, vary=.35, scale=40)
COALLOW = Mat("ff6a1c", .6, glow=.8, wear=0, dirt=0, rust=0, vary=.3, scale=40)


def smoked(m, x, y, z, L, face=1):
    """A smoked fish hung by its tail: head down, back to one side"""
    st = [(-.13, .1, .13), (-.2, .13, .2), (-.33, .3, .52), (-.5, .42, .9), (-.66, .46, 1.0), (-.8, .42, .86), (-.91, .3, .58), (-.985, .14, .26)]
    K = 8
    rows = [[(x + L * .26 * b * cos(2 * PI * j / K + .3), y + L * a, z + face * L * .21 * c * sin(2 * PI * j / K + .3)) for j in range(K)] for a, b, c in st]
    skin(m, rows, lambda i, j: FISH_B if sin(2 * PI * (j + .5) / K + .3) > .45 else FISH, soft=70)
    t = [(-.022, -.17), (.022, -.17), (.05, -.08), (.13, .035), (.055, .0), (0, -.03), (-.055, .0), (-.13, .035), (-.05, -.08)]
    m.prism([(z + a * L * 1.05, y + c * L) for a, c in t], .0032, FISH_B, x=x, axis="x", bev=0)
    m.prism([(z + face * L * q, y + L * r) for q, r in ((.17, -.42), (.27, -.42), (.19, -.64))][::face], .003, FISH_B, x=x, axis="x", bev=0)
    for s in (1, -1):
        m.cyl(x + s * L * .062, y - L * .87, z + L * .03 * face, L * .028, s * L * .02, INK, n=6, axis="x")


def roastfork(m, s, L, shaft=.0, grip=None):
    """A big two-pronged fork, tips at z = L"""
    b = L - .2 * s
    for k in (1, -1):
        pt = curve([(k * .004 * s, 0, b - .006 * s), (k * .024 * s, 0, b + .018 * s), (k * .031 * s, 0, b + .06 * s), (k * .03 * s, 0, b + .13 * s), (k * .027 * s, 0, L)], 3)
        m.tube(pt, .009 * s, HOOKS, n=6, r2=.002 * s)
        m.prism([(k * (.026 * s), L - .05 * s), (k * (.008 * s), L - .085 * s), (k * .026 * s, L - .075 * s)][::k], .005 * s, HOOKS, y=-.0025 * s, axis="y", bev=0)
    m.lathe(0, 0, b - .03 * s, [(.0075 * s, 0), (.012 * s, .006 * s), (.012 * s, .018 * s), (.009 * s, .026 * s), (.011 * s, .032 * s), (0, .036 * s)], HOOKS, n=10, axis="z")
    m.cyl(0, 0, shaft, .0072 * s, b - .02 * s - shaft, grip or HOOKS, n=8, axis="z")


@fused("burner+harpoon", muzzle=[0, .035, .56], line="#ffae5a", L=dict(p=[0, -.105, .215], n=[-.98, .06, -.1], d=[-.12, .05, 1]), butt=[0, -.045, -.325], sight=[0, .13, -.06], mag=[.1, .09, .1], off=[.16, .05, .06], act=[.07, .1, .16], load=[-.1, -.54, .42, .42, .3, 0],
       junk=[[0, .07, -.06], [.03, .06, .23], [-.03, .06, .23], [0, -.045, .29]],
       flash=dict(kind="bloom", col="#ff9a3c", size=.7), fx=[dict(kind="smoke", at=[0, .33, .11], when="always", col="#b9b4b0", n=2), dict(kind="smoke", at=[0, .33, .11], when="fire", col="#e4ded6", n=9), dict(kind="glow", at=[0, .05, .3], when="always", col="#ff8a30", n=2), dict(kind="ember", at=[0, .06, .34], when="fire", col="#ffb050", n=6), dict(kind="flame", at=[0, .035, .5], when="fire", col="#ff8a2c", n=5)])
def smokehouse(g):
    b = g.body
    HZ, W, D, BASE, EAVE = .11, .056, .078, .03, .165
    # the cast hearth everything stands on: it runs back to the wrist and ahead into the barrel
    cast(b, STOVE, lambda t: (
        t.box(0, -.022, HZ, .112, .056, .16, STOVE, bev=.014),
        t.box(0, -.012, -.01, .05, .06, .12, STOVE, bev=.018),
        t.cyl(0, .035, .16, .03, .1, STOVE, n=20, r2=.027, axis="z"),
        t.lathe(0, .02, -.085, [(0, -.05), (.022, -.05), (.026, 0), (.032, .05), (.036, .1), (0, .1)], STOVE, n=16, axis="z"),
        t.box(0, -.034, .2, .036, .03, .12, STOVE, bev=.01)), tris=880)
    # the walls: a box with the stepped gables at both sides, boards and battens
    b.box(0, BASE, HZ, W * 2 - .012, EAVE - BASE, D * 2, TARRED, bev=.002)
    step = [(HZ - D - .004, BASE - .004)]
    n = 4
    left = []
    for i in range(n):
        z = D + .004 - i * .0205
        y = EAVE + .006 + i * .0235
        left += [(z, y), (z - .0205, y)]
    prof = [(HZ + D + .004, BASE - .004)] + [(HZ + z, y) for z, y in left] + [(HZ - z, y) for z, y in left[::-1]] + [(HZ - D - .004, BASE - .004)]
    for s in (1, -1):
        b.prism(prof[::-1], .01, TARRED, x=s * W, axis="x", bev=.0015)
        # white caps on the steps
        for i in range(n):
            z = D + .004 - i * .0205
            y = EAVE + .006 + i * .0235
            for q in (1, -1) if i < n - 1 else (1,):
                w = .0245 if i < n - 1 else 2 * z + .006
                b.box(s * W, y - .001, HZ + q * (z - .0205 / 2 + .0005) if i < n - 1 else HZ, .0155, .0055, w, TRIMW, bev=.0015)
        for k in range(7):
            z = HZ + (k - 3) * .0245
            top = EAVE + .004 + .0235 * max(0, min(3, int((D + .004 - abs(z - HZ)) / .0205)))
            if abs(k - 3) > 1:
                b.box(s * (W + .0055), BASE, z, .003, top - BASE - .004, .005, TARRED_L, bev=0)
        # louvers under the gable, firelight behind them
        b.box(s * (W + .0045), .186, HZ, .003, .042, .044, COALLOW, bev=0)
        for i in range(4):
            b.box(s * (W + .0075), .187 + i * .0107, HZ, .009, .003, .046, TRIMW, bev=0, rz=-s * .6)
        for q in (1, -1):
            b.box(s * (W + .0065), .183, HZ + q * .0245, .007, .049, .005, TRIMW, bev=0)
    # roof: rows of shingles on both slopes, a lead ridge
    rise, run = .0235 * 3 + .012, D
    L = math.hypot(rise, run)
    ang = math.atan2(rise, run)
    for q in (1, -1):
        for i in range(5):
            t = (i + .5) / 5
            y, z = EAVE + rise * t + .003, HZ + q * run * (1 - t)
            for k in range(4):
                x = -W + .012 + (k + (.5 if i % 2 else 0)) * .0272
                w = .0258
                if x + w / 2 > W - .003:
                    w = max(.004, (W - .003) - (x - w / 2)); x = W - .003 - w / 2
                b.box(x, y - .002, z, w, .0045, L / 5 * 1.25, (SHINGLE, SHINGLE_D)[(i * 3 + k * 2 + (q > 0)) % 5 > 2], bev=0, rx=q * ang + q * .09)
    # the smoke hood on the ridge: louvers under a peaked copper hat that hops
    b.box(0, .232, HZ, .058, .03, .04, TARRED, bev=.002)
    for s in (1, -1):
        for i in range(2):
            b.box(0, .262 + i * .011, HZ + s * .0155, .05, .0028, .01, TRIMW, bev=0, rx=s * .6)
    for x in (.024, -.024):
        for z in (.016, -.016):
            b.box(x, .258, HZ + z, .006, .03, .006, TARRED_L, bev=0)
    b.box(0, .258, HZ, .034, .026, .018, COALLOW, bev=0)
    h = g.part("hood", (0, .286, HZ), dict(kind="slide", by=[0, .022, 0], back=.45, also=dict(kind="swing", axis="x", angle=.16, time=.4)))
    prf = [(-.037, -.003), (0, .026), (.037, -.003), (.034, -.0075), (0, .017), (-.034, -.0075)]
    h.prism([(z, y) for z, y in prf][::-1], .076, COPPER, axis="x", bev=.0012)
    for x in (-.02, .02):
        h.prism([(z * 1.04, y + .0016) for z, y in prf][::-1], .0035, COPPER, x=x, axis="x", bev=0)
    h.lathe(0, .024, 0, [(.006, 0), (.0045, .008), (.0085, .015), (.006, .023), (0, .026)], BRASS, n=9)
    # doors: red planks with a white cross and a heart cut through, one of them opens
    def door(m, s):
        """Hinge along x 0, z 0; the leaf runs ahead"""
        m.box(s * .003, 0, .026, .006, .088, .052, DOORRED, bev=.0015)
        for y in (.006, .036, .078):
            m.box(s * .0072, y, .026, .0032, .0055, .05, TRIMW, bev=0)
        m.beam((s * .0074, .012, .005), (s * .0074, .036, .047), .0055, .003, TRIMW, bev=0, roll=PI / 2)
        for y in (.02, .07):
            m.cyl(s * .006, y - .006, 0, .0036, .012, HOOKS, n=7)
        hz, hy = .026, .058
        ht = [(0, -.0105), (.0105, .001), (.0095, .0065), (.005, .0085), (0, .005), (-.005, .0085), (-.0095, .0065), (-.0105, .001)]
        m.prism([(hz + z, hy + y) for z, y in ht], .0075, COAL, x=s * .0035, axis="x", bev=0)
        m.ball(s * .0105, .046, .046, .0042, BRASS, sub=1)
    for s in (1, -1):
        b.box(s * (W + .0052), BASE - .001, HZ, .003, .098, .06, TRIMW, bev=0)
        b.box(s * (W + .0062), BASE + .003, HZ, .003, .09, .052, COAL if s > 0 else TARRED, bev=0)
        b.box(s * (W + .008), BASE - .012, HZ, .024, .008, .064, STOVE, bev=.002)
        at = (s * (W + .0075), BASE + .004, HZ - .026)
        if s > 0:
            door(g.part("door", at, dict(kind="open", axis="y", angle=1.9, when="reload")), 1)
        else:
            with b.at(*at):
                door(b, -1)
    # fire door in the hearth, a row of glowing bars
    for s in (1, -1):
        for i in range(5):
            b.box(s * .0555, -.012, HZ + (i - 2) * .021, .004, .022, .009, COAL, bev=0)
    # the hot barrel: iron with glowing slots on its back, a flared mouth
    b.lathe(0, .035, .235, [(.029, 0), (.031, .004), (.031, .012), (.0255, .016), (.0245, .15), (.027, .165), (.027, .172), (.0245, .176), (.026, .2), (.036, .232), (.038, .238), (.034, .241), (.024, .215), (.02, .17), (0, .165)], STOVE, n=18, axis="z")
    for i in range(6):
        b.box(0, .0555, .268 + i * .0225, .024, .0055, .0105, COAL, bev=0)
        b.box(0, .0545, .2795 + i * .0225, .03, .0062, .0045, STOVE, bev=0)
    b.lathe(0, .035, .448, [(.0305, 0), (.034, .003), (.034, .009), (.0315, .012)], COPPER, n=18, axis="z")
    # the rail over it, wrought in one piece with a scroll at the front foot
    RY = .19
    rail = curve([(0, RY, .19), (0, RY, .3), (0, RY, .43), (0, RY - .01, .468), (0, RY - .045, .488), (0, .1, .478), (0, .07, .455)], 4)
    b.tube(rail, .0055, HOOKS, n=6)
    b.lathe(0, .054, .452, [(.012, 0), (.012, .005), (.007, .01), (.0065, .022)], HOOKS, n=10)
    b.tube([(0, .16 + (.018 - .0011 * i) * sin(i * .62 - .4), .503 - .0 + (.018 - .0011 * i) * cos(i * .62 + PI - .4) * -1 - .018) for i in range(13)], .0038, HOOKS, n=5)
    # the catch: golden fish, tails up, they swing out of step
    groups = [g.part("fish_a", (0, RY, .34), dict(kind="lag", axis="z", angle=.24, also=dict(kind="swing", axis="z", angle=.45, time=.5))),
              g.part("fish_b", (0, RY, .34), dict(kind="lag", axis="-z", angle=.18, also=dict(kind="swing", axis="-z", angle=.55, time=.65)))]
    for i in range(5):
        m, z = groups[i % 2], .222 + i * .0495
        m.tube([(0, .006, z - .34), (.0045, 0, z - .34), (.0025, -.011, z - .34), (0, -.013, z - .34)], .0016, HOOKS, n=4)
        smoked(m, 0, -.012, z - .34, .118 + .006 * (i % 3 == 1), 1)
    f = g.part("fork", (0, .035, .3), dict(kind="slide", by=[0, 0, .075], back=.45, also=dict(kind="drop", by=[0, 0, .22])))
    with f.at(rz=.7):
        roastfork(f, .95, .315, shaft=.09)
    # the ham: shank to the hand, cut face to the shoulder, netted with twine
    hs = [(0, .012, -.1, .019, .021), (0, .008, -.135, .021, .024), (0, -.004, -.18, .032, .042), (0, -.018, -.235, .044, .062), (0, -.026, -.285, .045, .066), (0, -.028, -.315, .04, .058)]
    loft(b, hs, HAM, n=16, p=2.1, step=2, soft=70)
    b.lathe(0, .012, -.112, [(.021, -.004), (.026, 0), (.026, .012), (.021, .018)], COPPER, n=14, axis="z")
    for i, (k, mat) in enumerate(((1, FAT), (.86, HAMCUT), (.27, FAT), (.16, HAM))):
        z = -.314 - .0022 * (i + 1)
        cy = -.028 if i < 2 else -.012
        rw = [[(.04 * k * f_ * cos(2 * PI * j / 18), cy + .058 * k * f_ * sin(2 * PI * j / 18), z + dz) for j in range(18)] for f_, dz in ((1, .003), (.97, 0))]
        skin(b, rw, mat, soft=30)
    for i, (z, y, w, h_) in enumerate(((-.175, -.003, .032, .042), (-.212, -.013, .0405, .055), (-.25, -.021, .0455, .0645), (-.288, -.0265, .046, .067))):
        b.tube([(w * cos(q), y + h_ * sin(q), z + .012 * cos(2 * q)) for q in [2 * PI * j / 16 for j in range(16)]], .0028, TWINE, n=3, closed=True)
    for q in (.6, 2.54, -.6, -2.54, PI / 2, -PI / 2):
        b.tube([(w * cos(q) * 1.01, y + h_ * sin(q) * 1.01, z) for z, y, w, h_ in ((-.14, .006, .023, .027), (-.175, -.003, .032, .042), (-.212, -.013, .0405, .055), (-.25, -.021, .0455, .0645), (-.288, -.0265, .046, .067), (-.313, -.028, .0415, .061))], .0028, TWINE, n=3)
    # the grip: a carving knife's handle, black scales on a steel tang; in front a birch log with its bark on
    loft(b, [(0, -.01, .014, .017, .032), (0, -.05, .004, .0155, .023), (0, -.09, -.008, .0175, .0265), (0, -.13, -.02, .0165, .025), (0, -.158, -.03, .0185, .031), (0, -.168, -.032, .013, .026)], TARRED_L, n=10, p=3, step=2)
    loft(b, [(0, -.03, .009, .004, .0275), (0, -.06, .001, .004, .0255), (0, -.09, -.008, .004, .028), (0, -.13, -.02, .004, .0265), (0, -.16, -.03, .004, .032), (0, -.1715, -.0325, .003, .024)], HOOKS, n=8, p=4, step=2)
    for y, z in ((-.056, .002), (-.095, -.009), (-.134, -.021)):
        for s in (1, -1):
            b.cyl(s * .012, y, z, .0055, s * .0075, BRASS, n=8, axis="x", bev=.001)
    b.lathe(0, -.17, .215, [(.0, 0), (.0185, 0), (.021, .004), (.0205, .045), (.0215, .09), (.0205, .13)], BIRCH, n=13, soft=50)
    for i, a in enumerate((.3, 1.7, 2.9, 4.1, 5.3, 2.2, .9)):
        y = -.158 + i * .0155
        b.tube([(.0212 * cos(a + d), y, .215 + .0212 * sin(a + d)) for d in (-.32, 0, .32)], .0016, TARRED, n=4)
    for y in (-.052, ):
        b.lathe(0, y, .215, [(.0205, 0), (.0255, .002), (.0255, .012), (.0205, .014)], COPPER, n=14)
    b.lathe(0, -.1705, .215, [(0, 0), (.012, 0), (.012, .0012)], TWINE, n=12)
    trigger(b, z=.05, y=-.02, mat=DOORRED, guard=STOVE, z1=.114, low=-.078)
    x = g.loose("x_harpoon")
    with x.at(rz=.5):
        roastfork(x, 2.5, .48, shaft=-.3)
        for z in (-.1,):
            x.torus(0, 0, z, .02, .0075, COPPER, n=10, k=5, axis="z")
        x.lathe(0, 0, -.42, [(0, 0), (.02, .004), (.027, .02), (.022, .06), (.026, .11), (.0195, .14), (.018, .16)], DOORRED, n=10, axis="z")
        x.torus(0, 0, -.43, .024, .007, HOOKS, n=10, k=4, axis="x")


# ================================================================ Old Salt: two oars for limbs, a double helm for a windlass, a rudder in the shoulder
NAVY = M("3a5480", .55, .05, vary=.16, scale=16, streak=.2, edge="b9c9de")
NAVY_D = M("2b3f63", .55, .05, vary=.14, scale=16, streak=.2, edge="8fa6c6")
BONE = M("f3ead2", .42, 0, vary=.08, scale=24, edge="ffffff")
TEAK = M("b8763c", .42, 0, vary=.2, scale=14, streak=.25, edge="f0bd80")
TARROPE = M("a07a45", .8, 0, vary=.2, scale=90, edge="e6c388")
TARROPE_D = M("6e5232", .8, 0, vary=.2, scale=90, edge="b8935c")
IRONS = M("aeb8bd", .32, .5, edge="f4fafc")
LAMPLIT = Mat("ffc861", .4, glow=1, wear=0, dirt=0, rust=0, vary=.1)
SCRIM = M("2c4468", .7, 0, wear=0, vary=0)


def turkshead(m, R, h, r, mat, turns=3, arcs=4, n=40, k=4):
    """A woven knot round an upright post standing on 0,0,0: one strand that goes round several times"""
    pt = []
    for i in range(n):
        a = 2 * PI * i / n
        t = a * turns
        pt.append(((R + r * .5 * cos(a * arcs * 2 + .6)) * cos(t), h / 2 * sin(a * arcs), (R + r * .5 * cos(a * arcs * 2 + .6)) * sin(t)))
    m.tube(pt, r, mat, n=k, closed=True)


def ropewind(m, z0, z1, R, r, mat, n=16, axis="x"):
    """Rope lying turn beside turn: a drum with a scalloped back"""
    c = max(1, round((z1 - z0) / (2 * r)))
    st = (z1 - z0) / c
    pr = [(R - r, z0)]
    for i in range(c):
        a = z0 + i * st
        pr += [(R, a + st * .05), (R + r, a + st * .35), (R + r, a + st * .75)]
    m.lathe(0, 0, 0, pr + [(R - r, z1)], mat, n=n, axis=axis, soft=45)


def oar(m, a, b, roll, s=1.):
    """An oar from its handle at a to the end of its blade at b"""
    with aim(m, a, b, roll=roll) as L:
        bl = .125 * s
        loft(m, [(0, 0, 0, .0095 * s, .0095 * s), (0, .02 * s, 0, .0085 * s, .0085 * s), (0, L - bl - .02 * s, 0, .0072 * s, .0078 * s), (0, L - bl + .012 * s, 0, .0062 * s, .013 * s)], BONE, n=8, p=2, step=1)
        loft(m, [(0, L - bl, 0, .0062 * s, .011 * s), (0, L - bl + .03 * s, 0, .0052 * s, .025 * s), (0, L - .055 * s, 0, .0042 * s, .0305 * s)], BONE, n=8, p=2.2, step=2)
        loft(m, [(0, L - .0555 * s, 0, .0045 * s, .0308 * s), (0, L - .012 * s, 0, .0038 * s, .031 * s), (0, L, 0, .0026 * s, .027 * s)], NAVY_D, n=8, p=2.4, step=1)
        m.box(0, L - .073 * s, 0, .0105 * s, .009 * s, .0595 * s, DOORRED, bev=.001)
        ln = .044 * s
        m.lathe(0, .03 * s, 0, [(.0085 * s, 0), (.0118 * s, .002 * s), (.0118 * s, ln), (.0085 * s, ln + .002 * s)], TARROPE_D, n=9)


def whaler(m, s, L, shaft=0.):
    """A forged harpoon with two flukes, tip at z = L; at its tail small oar blades for feathers"""
    b = L - .15 * s
    e = [(0, L), (.012 * s, L - .035 * s), (.034 * s, L - .088 * s), (.041 * s, L - .115 * s), (.022 * s, L - .098 * s), (.0085 * s, L - .09 * s), (.0075 * s, b)]
    m.prism(e + [(-x, z) for x, z in e[:0:-1]], .009 * s, IRONS, y=-.0045 * s, axis="y", bev=.0022 * s)
    m.cyl(0, 0, b - .06 * s, .0062 * s, .09 * s, IRONS, n=8, axis="z")
    m.lathe(0, 0, b - .085 * s, [(.0085 * s, 0), (.012 * s, .004 * s), (.012 * s, .022 * s), (.0075 * s, .04 * s)], BRASS, n=9, axis="z")
    m.cyl(0, 0, shaft, .0085 * s, b - .08 * s - shaft, TEAK, n=8, axis="z")


@fused("crossbow+harpoon", muzzle=[0, .068, .52], line="#e8c88a", L=dict(p=[0, -.1, .245], n=[-.98, .06, -.1], d=[-.12, .05, 1]), butt=[0, -.04, -.325], sight=[0, .125, -.06], mag=[.02, .085, .36], off=[.12, .06, .3], act=[.1, .05, .12], back=[.1, .1, .06], turn=.075, load=[-.08, -.34, .34, .42, .2, 0],
       junk=[[0, .042, -.05], [.03, .03, .27], [-.03, .03, .27], [0, -.01, .35]],
       flash=dict(kind="spit", col="#fff0cc", size=.45), fx=[dict(kind="glow", at=[0, -.075, .415], when="always", col="#ffbf58", n=2), dict(kind="drip", at=[.25, .1, .25], when="fire", col="#bfe4ff", n=3), dict(kind="drip", at=[-.25, .1, .25], when="fire", col="#bfe4ff", n=3), dict(kind="smoke", at=[0, .068, .44], when="fire", col="#dfe6ea", n=3)])
def old_salt(g):
    b = g.body
    HY, CZ, CY = .068, .115, .05
    # the keel: a clinker boat drawn long, bow ahead, open where the drum turns
    wd = keys((0, .017), (.25, .024), (.45, .031), (.8, .032), (.95, .016), (1, .004))
    hi = keys((0, .03), (.2, .034), (.35, .028), (.55, .04), (.85, .046), (1, .062))
    lo = keys((0, -.012), (.2, -.022), (.5, -.028), (.8, -.026), (1, -.05))
    Z0, ZL, N = -.13, .58, 12
    ring_ = [(1, 0), (1.0, .2), (.9, .24), (.9, .46), (.78, .5), (.76, .74), (.5, .8), (.3, 1), (0, 1.03)]
    ring_ = ring_ + [(-x, y) for x, y in ring_[-2::-1]]
    rows = []
    for i in range(N + 1):
        t = i / N
        rows.append([(x * wd(t), hi(t) - y * (hi(t) - lo(t)), Z0 + ZL * t) for x, y in ring_])
    nr = len(ring_)
    skin(b, rows, lambda i, j: BONE if j in (0, nr - 2) else NAVY, soft=30)
    # bone cutwater at the stem, a brass shoe under it
    strap(b, curve([(0, .068, .452), (0, .03, .4545), (0, -.02, .452), (0, -.053, .44), (0, -.05, .4), (0, -.036, .34)], 3), .012, .008, BONE, side=X, k=8)
    # the rudder in the shoulder: planks, two straps, a bone inlay with an anchor cut in it
    rud = [(-.125, .034), (-.2, .036), (-.31, .03), (-.327, .022), (-.334, -.06), (-.33, -.128), (-.318, -.138), (-.262, -.13), (-.235, -.1), (-.215, -.06), (-.185, -.03), (-.13, -.018), (-.11, -.012), (-.11, .03)]
    plate(b, rud, .034, NAVY, bev=.006, seg=2)
    for z in (-.262, -.297):
        for s in (1, -1):
            b.beam((s * .0168, .027, z), (s * .0168, -.122 if z < -.27 else -.115, z), .0016, .0018, NAVY_D, bev=0)
    for y, z1 in ((.012, -.17), (-.098, -.243)):
        for s in (1, -1):
            b.box(s * .0185, y - .007, (z1 - .335) / 2, .0035, .013, z1 + .335, BRASS, bev=.001)
            b.cyl(s * .0165, y - .0005, z1, .0095, s * .0045, BRASS, n=10, axis="x")
            for z in (z1 - .03, z1 - .06):
                b.cyl(s * .019, y - .0005, z, .003, s * .0028, BRASS_D, n=6, axis="x")
        b.box(0, y - .007, -.334, .04, .013, .006, BRASS, bev=.001)
        b.cyl(0, y - .013, -.342, .007, .025, BRASS, n=9, bev=.001)
    for s in (1, -1):
        o = oval(.0235, .033, 16)
        b.prism([(-.283 + a * .92, -.042 + c) for a, c in o], .005, BONE, x=s * .0165, axis="x", bev=.0012)
        x = s * .0198
        q = lambda dz, dy: (x, -.042 + dy, -.283 + dz)
        b.tube([q(0, .014), q(0, -.018)], .0015, SCRIM, n=4)
        b.tube([q(-.0075, .0085), q(.0075, .0085)], .0014, SCRIM, n=4)
        b.tube([q(-.0135, -.006), q(-.0105, -.0145), q(0, -.0195), q(.0105, -.0145), q(.0135, -.006)], .0015, SCRIM, n=4)
        b.tube([q(.0035 * cos(a), .018 + .0035 * sin(a)) for a in [i * PI / 3 for i in range(6)]], .0012, SCRIM, n=4, closed=True)
    # cheeks that carry the axle
    for s in (1, -1):
        plate(b, line([(CZ - .05, .015), (CZ + .05, .015), (CZ + .032, .04), (CZ + .018, .066), (CZ, .073), (CZ - .018, .066), (CZ - .032, .04), (CZ - .05, .015)], 2)[:-1], .009, NAVY_D, x=s * .034, bev=.002)
        boss(b, s * .038, CY, CZ, [(.017, 0), (.017, .0025), (.013, .004)], BRASS, s=s, n=12)
    # the double helm on its drum, wound with tarred line
    h = g.part("helm", (0, CY, CZ), dict(kind="spin", axis="-x", idle=0, fire=1.6))
    ropewind(h, -.027, .027, .031, .0045, TARROPE, n=12)
    h.cyl(-.07, 0, 0, .0065, .14, BRASS, n=8, axis="x")
    for s in (1, -1):
        x = s * .058
        sec = [(-.0055, .066), (.0055, .066), (.0065, .072), (.0055, .081), (-.0055, .081), (-.0065, .072)]
        hoop(h, (0, 0), sec, 0, 360, 22, TEAK, x=x)
        hoop(h, (0, 0), [(0, .0705), (.002, .0735), (0, .0765)] if s > 0 else [(0, .0765), (-.002, .0735), (0, .0705)], 0, 360, 22, BRASS, x=x + s * .0058)
        for i in range(8):
            a = 2 * PI * (i + .5) / 8
            with aim(h, (x, .01 * sin(a), .01 * cos(a)), (x, sin(a), cos(a))):
                h.lathe(0, 0, 0, [(.0045, .008), (.0068, .034), (.0045, .058)], TEAK, n=5)
                h.lathe(0, .07, 0, [(.0045, .002), (.0045, .01), (.0078, .02), (.0055, .032), (0, .035)], TEAK if i else BONE, n=6)
        boss(h, x - s * .006, 0, 0, [(.019, 0), (.02, .003), (.018, .013), (.01, .017), (.008, .023), (0, .025)], BRASS, s=s, n=14)
    # rowlocks and the oars in them; drawn back by the line, they pull a stroke on the shot
    P0, PZ, PY = .058, .372, .075
    for s in (1, -1):
        loft(b, [(s * .02, .03, PZ - .004, .009, .016), (s * .042, .034, PZ, .009, .011), (s * P0, .046, PZ, .0085, .0085)], BRASS, n=8, p=2.4, step=2)
        b.lathe(s * P0, .044, PZ, [(.0105, 0), (.0105, .006), (.006, .009), (.006, .02)], BRASS, n=10)
        dv = Vector((.86 * s, .24, -.45)).normalized()
        sd = Vector((dv.z, 0, -dv.x)).normalized()
        b.tube(curve([tuple(Vector((s * P0, PY, PZ)) + sd * a + Y * c) for a, c in ((-.0165, .017), (-.014, .0), (0, -.0135), (.014, .0), (.0165, .017))], 3), .0042, BRASS, n=6)
        o = g.part("oar_l" if s > 0 else "oar_r", (s * P0, PY, PZ), dict(kind="swing", axis="y", angle=-s * .34, time=.55))
        oar(o, tuple(-dv * .045), tuple(dv * .27), -s * .55, 1.18)
        tip = dv * .15
        o.tube([tuple(tip), (-s * P0 + s * .006, HY - PY, .205 - PZ)], .0036, TARROPE, n=6)
        with aim(o, tip - dv * .008, tip):
            o.lathe(0, 0, 0, [(.0085, -.002), (.0118, 0), (.0118, .013), (.0085, .015)], TARROPE_D, n=9)
    # the harpoon in its tray, a brass claw over its tail, a guide at the bow
    b.box(0, .036, .3, .02, .02, .24, NAVY_D, bev=.004)
    for z in (.27, .425):
        b.tube(curve([(.013, .04, z), (.0165, .058, z), (.0155, HY + .004, z), (.009, HY + .0125, z)], 2), .0036, BRASS, n=5)
        b.tube(curve([(-.013, .04, z), (-.0165, .058, z), (-.0155, HY + .004, z), (-.009, HY + .0125, z)], 2), .0036, BRASS, n=5)
    q = g.part("iron", (0, HY, .2), dict(kind="slide", by=[0, 0, .06], back=.5, also=dict(kind="drop", by=[0, .03, .22])))
    whaler(q, 1.0, .375, shaft=.0)
    for i in range(3):
        q.torus(0, 0, .13 + i * .0068, .0105, .0036, TARROPE, n=8, k=4, axis="z")
    b.tube(curve([(.008, .078, .135), (.013, .072, .18), (.015, .062, .25), (.012, .066, .33)], 3), .0034, TARROPE, n=5)
    # a riding lamp under the bow, it sways
    b.tube(curve([(0, -.046, .405), (0, -.052, .418), (0, -.05, .428), (0, -.04, .43)], 2), .003, BRASS, n=5)
    l = g.part("lamp", (0, -.052, .415), dict(kind="lag", axis="x", angle=.3))
    l.torus(0, -.006, 0, .0085, .0019, BRASS, n=10, k=4, axis="x")
    l.lathe(0, -.062, 0, [(0, 0), (.0205, 0), (.0225, .004), (.0165, .01)], BRASS, n=10)
    l.lathe(0, -.052, 0, [(.015, 0), (.0195, .006), (.0195, .016), (.0145, .024)], LAMPLIT, n=10, soft=60)
    l.lathe(0, -.029, 0, [(.0145, 0), (.0215, .001), (.0205, .0045), (.0115, .011), (.0095, .016), (0, .018)], BRASS, n=10)
    for i in range(4):
        a = i * PI / 2 + .4
        l.rod((.0205 * cos(a), -.053, .0205 * sin(a)), (.0205 * cos(a), -.027, .0205 * sin(a)), .0014, BRASS, 4)
    # right hand: bone wound with tarred cord, a big knot for a foot
    loft(b, [(0, -.012, .012, .0165, .027), (0, -.05, .003, .015, .0215), (0, -.1, -.012, .0165, .024), (0, -.15, -.027, .0145, .02)], BONE, n=12, p=2.3, step=2)
    for i in range(8):
        y = -.053 - i * .0098
        z = .0025 - i * .003
        loft(b, [(0, y + .0043, z, .0158, .023), (0, y, z, .0186, .0258), (0, y - .0043, z, .0158, .023)], TARROPE if i % 3 else TARROPE_D, n=8, p=2.2, step=1)
    b.ball(0, -.155, -.0275, .0205, TARROPE_D, sub=1, s=(1, .85, 1.05))
    with b.at(0, -.155, -.0275):
        turkshead(b, .0205, .021, .0048, TARROPE, turns=3, arcs=4, n=32, k=3)
    # left hand: a belaying pin set in the keel
    b.lathe(0, -.17, .245, [(0, 0), (.009, .001), (.0125, .008), (.0105, .017), (.0175, .034), (.0185, .056), (.0145, .083), (.0115, .1), (.0115, .112), (.018, .117), (.02, .124), (.02, .134), (.013, .142), (.013, .15)], TEAK, n=11, soft=60)
    with b.at(0, -.046, .245):
        turkshead(b, .0215, .017, .0042, TARROPE, turns=3, arcs=4, n=33, k=3)
    trigger(b, z=.045, y=-.018, mat=BRASS, guard=BRASS_D, z1=.11, low=-.076)
    x = g.loose("x_harpoon")
    whaler(x, 2.6, .48, shaft=-.4)
    for i in range(3):
        x.torus(0, 0, -.12 + i * .021, .026, .0105, TARROPE, n=8, k=4, axis="z")
    for i in range(3):
        a = PI / 2 + i * 2 * PI / 3
        with x.at(0, 0, 0, rz=a - PI / 2):
            x.prism([(-.27, .018), (-.31, .05), (-.4, .066), (-.45, .056), (-.45, .034), (-.4, .018)][::-1], .009, BONE, axis="x", bev=0)
            x.box(0, .036, -.405, .0115, .031, .018, DOORRED, bev=0)
    x.lathe(0, 0, -.43, [(0, 0), (.02, .002), (.024, .012), (.022, .03)], BRASS, n=9, axis="z")


# ================================================================ Double Harpoon: a mahogany runabout with a chrome tube on each cheek and two reels that turn against each other
MAHOGANY = M("b0622e", .32, .05, vary=.2, scale=16, streak=.35, edge="f4b27a")
MAHOGANY_D = M("74381d", .32, .05, vary=.18, scale=16, streak=.3, edge="d0704a")
CAULK = M("f6e2b4", .45, 0, vary=.03, edge="ffffff")
CHROME = M("d3dce2", .2, .62, vary=.03, edge="ffffff", wear=.15)
CHROME_D = M("8e9ba6", .3, .55, vary=.03, edge="e8f0f4", wear=.2)
LEATHER = M("f5ead0", .55, 0, vary=.07, scale=30, edge="ffffff")
PIPING = M("b53a26", .5, 0, edge="f08a70")
HULLW = M("f2f0e6", .28, 0, vary=.03, edge="ffffff")
AQUA = Mat("9fe0e4", .1, .1, glow=.16, wear=0, dirt=0, rust=0, vary=.04)
LINEW = M("fbf4dc", .6, 0, vary=.08, scale=80, edge="ffffff")
DIAL = Mat("fff3cf", .4, glow=.6, wear=0, dirt=0, rust=0, vary=0)


def trident(m, s, L, shaft=0.):
    """Three polished tines on a turned socket, the middle one longest, tip at z = L"""
    b = L - .13 * s
    for k in (-1, 0, 1):
        l = L if k == 0 else L - .022 * s
        x = k * .031 * s
        pt = [(0, 0, b), (0, 0, l - .03 * s)] if k == 0 else curve([(0, 0, b + .004 * s), (k * .02 * s, 0, b + .008 * s), (x, 0, b + .03 * s), (x, 0, l - .03 * s)], 3)
        m.tube(pt, .0055 * s, CHROME, n=6, r2=.0045 * s)
        m.prism([(x, l), (x + .0125 * s, l - .036 * s), (x + .0045 * s, l - .03 * s), (x - .0045 * s, l - .03 * s), (x - .0125 * s, l - .036 * s)][::-1], .0075 * s, CHROME, y=-.00375 * s, axis="y", bev=.0016 * s)
    m.lathe(0, 0, b - .045 * s, [(.0075 * s, 0), (.0115 * s, .004 * s), (.0115 * s, .012 * s), (.0085 * s, .018 * s), (.0085 * s, .03 * s), (.0125 * s, .038 * s), (.0125 * s, .046 * s), (.006 * s, .056 * s)], CHROME, n=10, axis="z")
    m.cyl(0, 0, shaft, .0072 * s, b - .042 * s - shaft, MAHOGANY, n=8, axis="z")


TX, TY = .074, .03


@fused("harpoon+harpoon", muzzle=[[TX, TY, .52], [-TX, TY, .52]], line="#fff2cc", L=dict(p=[0, -.115, .2], n=[-.98, .06, -.1], d=[-.12, .05, 1]), butt=[0, -.02, -.325], sight=[0, .12, -.06], mag=[.1, .04, .4], off=[.17, .0, .3], act=[.13, .03, .13], turn=.05, load=[-.08, -.34, .32, .42, .22, 0],
       junk=[[0, .075, .24], [0, .06, -.14], [.035, .07, .19], [-.035, .07, .19]],
       flash=dict(kind="star", col="#fff6da", size=.45), fx=[dict(kind="smoke", at=[.04, -.012, -.25], when="fire", col="#e2ecf2", n=4), dict(kind="smoke", at=[-.04, -.012, -.25], when="fire", col="#e2ecf2", n=4), dict(kind="drip", at=[0, .0, .42], when="fire", col="#c4ecff", n=5), dict(kind="spark", at=[0, TY, .43], when="fire", col="#fff0c8", n=4)])
def double_harpoon(g):
    b = g.body
    # the hull: a round barrel-back stern, a waist, a flared bow. Planks run the whole way, pale caulking between them
    way = lambda *kv: (lambda q: (lambda t: q[min(len(q) - 1, max(0, round(t * 200)))]))([v for v in _way(kv)])

    def _way(kv):
        for i in range(201):
            t = i / 200
            k = next((j for j in range(len(kv) - 2) if t <= kv[j + 1][0]), len(kv) - 2)
            (a, u), (c, v) = kv[k], kv[k + 1]
            m0 = (v - kv[k - 1][1]) / (c - kv[k - 1][0]) if k else (v - u) / (c - a)
            m1 = (kv[k + 2][1] - u) / (kv[k + 2][0] - a) if k + 2 < len(kv) else (v - u) / (c - a)
            w, L = (t - a) / (c - a), c - a
            yield u * (2 * w ** 3 - 3 * w * w + 1) + m0 * L * (w ** 3 - 2 * w * w + w) + v * (3 * w * w - 2 * w ** 3) + m1 * L * (w ** 3 - w * w)
    wd = way((0, .024), (.15, .037), (.4, .054), (.62, .06), (.8, .05), (.93, .024), (1, .0035))
    hi = way((0, .014), (.2, .037), (.45, .05), (.65, .058), (.82, .076), (1, .112))
    lo = way((0, -.046), (.2, -.036), (.4, -.032), (.66, -.042), (.8, -.03), (.91, .012), (1, .094))
    Z0, ZL = -.305, .785
    C0, C1 = .29, .47   # the cockpit
    ts = sorted([i / 12 for i in range(13)] + [C0 - .0005, C0 + .0005, C1 - .0005, C1 + .0005, .965])
    deck = [(.9, 1.0), (.56, 1.03), (.53, 1.03), (.2, 1.045), (.17, 1.045)]
    side = [(1.0, .93), (1.04, .72), (1.0, .45), (.985, .4), (.62, .1), (0, 0)]
    half = deck + side[:0]
    ring_ = [(x, y) for x, y in deck[::-1]] + side + [(-x, y) for x, y in side[-2::-1]] + [(-x, y) for x, y in deck]
    nr = len(ring_)
    mats = []
    for j in range(nr):
        a, c = ring_[j], ring_[(j + 1) % nr]
        x, y = abs(a[0] + c[0]) / 2, (a[1] + c[1]) / 2
        if y > .98:
            mats.append(CAULK if .17 < x < .2 or .53 < x < .56 else MAHOGANY if x > .56 or x < .17 else MAHOGANY_D)
        elif y > .95:
            mats.append(MAHOGANY)
        else:
            mats.append(MAHOGANY if y > .44 else CHROME if y > .41 else HULLW)
    rows = []
    for t in ts:
        w, a, c = wd(t), hi(t), lo(t)
        in_ = C0 < t < C1
        fl = 1 + .8 * max(0, t - .6)       # flare
        r = []
        for x, y in ring_:
            yy = c + (a - c) * y
            xx = x * w * (fl if y > .9 else 1)
            if in_ and y > 1.02:
                yy = a - .034
                if abs(x) > .5:
                    xx = math.copysign(w * .72, x)
            r.append((xx, yy, Z0 + ZL * t))
        rows.append(r)
    zc = lambda t: Z0 + ZL * t
    skin(b, rows, lambda i, j: (LEATHER if C0 - .001 < ts[i] and ts[i + 1] < C1 + .001 and (ring_[j][1] > 1.02 or ring_[(j + 1) % nr][1] > 1.02) else mats[j]), soft=38)
    # chrome: rub rail, cutwater, bow lamp
    tt = [i / 12 for i in range(13)]
    for s in (1, -1):
        b.tube([(s * wd(t) * (1 + .8 * max(0, t - .6)) * 1.0, lo(t) + (hi(t) - lo(t)) * .965, zc(t)) for t in tt], .0045, CHROME, n=5)
    strap(b, curve([(0, .114, .47), (0, .1, .484), (0, .07, .465), (0, .025, .423), (0, -.012, .37), (0, -.036, .31), (0, -.043, .24)], 3), keys((0, .02), (.5, .011), (1, .004)), .008, CHROME, side=X, k=8)
    with b.at(0, .02, .012, rx=-.13):
        b.lathe(0, .015, .365, [(.017, -.006), (.0165, .003), (.009, .007)], CHROME, n=12)
        loft(b, [(0, .028, .325, .003, .003), (0, .03, .35, .0085, .008), (0, .031, .372, .0115, .0105), (0, .031, .382, .012, .011)], CHROME, n=10, p=2, step=2)
        b.lathe(0, .031, .381, [(.0105, 0), (.0085, .004), (0, .0055)], DIAL, n=10, axis="z")
    # windscreen: two panes in a chrome frame, raked and wrapped round the cockpit
    zw, yb = zc(C1) + .012, .0535
    pts = [(0, .0, .024), (.036, -.001, .008), (.047, -.003, -.03)]
    up = lambda p, h: Vector((p[0] * (1 - h * 1.6), yb + p[1] + h, zw + p[2] - h * .75))
    for s in (1, -1):
        q = [Vector((s * x, y, z)) for x, y, z in pts]
        U = lambda p, h: Vector((s * up((abs(p.x), p.y, p.z), h).x, up((abs(p.x), p.y, p.z), h).y, up((abs(p.x), p.y, p.z), h).z))
        hs = (.058, .056, .02)
        for i in range(2):
            v = [U(q[i], .003), U(q[i + 1], .003), U(q[i + 1], hs[i + 1]), U(q[i], hs[i])]
            nn = (v[1] - v[0]).cross(v[2] - v[0]).normalized() * .0012
            solid(b, [tuple(w + nn) for w in v] + [tuple(w - nn) for w in v], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], AQUA, 20)
        b.tube([tuple(U(q[i], hs[i])) for i in range(3)] + [tuple(U(q[2], 0))], .0026, CHROME, n=5)
        b.tube([tuple(U(q[i], .002)) for i in range(3)], .003, CHROME, n=5)
        b.tube([tuple(U(q[1], .0)), tuple(U(q[1], hs[1]))], .0022, CHROME, n=5)
    b.tube([(0, yb, zw + .024), tuple(up((0, 0, .024), .058))], .0026, CHROME, n=5)
    # cockpit: dash with two dials, a little wheel, a buttoned bench
    b.box(0, .022, zc(C1) - .006, .074, .026, .01, MAHOGANY_D, bev=.003)
    for x in (.02, -.02):
        b.lathe(x, .036, zc(C1) - .0115, [(0, -.003), (.0085, -.003), (.0095, 0), (.0095, .002)], CHROME, n=10, axis="z")
        b.lathe(x, .036, zc(C1) - .0147, [(0, 0), (.007, 0), (.007, .001)], DIAL, n=10, axis="z")
    for i in range(4):
        x = (i - 1.5) * .0185
        loft(b, [(x, .012, zc(C0) + .036, .0088, .012), (x, .026, zc(C0) + .016, .0092, .011), (x, .05, zc(C0) + .007, .0092, .009), (x, .059, zc(C0) + .002, .0086, .005)], LEATHER, n=8, p=2.2, step=2)
        b.box(x, .012, zc(C0) + .045, .0176, .013, .04, LEATHER, bev=.004)
    b.tube([(-.04, .057, zc(C0) + .001), (0, .0615, zc(C0) + .0), (.04, .057, zc(C0) + .001)], .0032, PIPING, n=5)
    wv = Vector((0, .75, -.66)).normalized()
    b.rod((0, .034, zc(C1) - .01), (0, .046, zc(C1) - .03), .003, CHROME, 6)
    st = g.part("wheel", (0, .046, zc(C1) - .03), dict(kind="swing", axis="z", angle=.9, time=.7))
    with aim(st, (0, 0, 0), wv):
        st.torus(0, .002, 0, .0195, .0026, LEATHER, n=16, k=5)
        for i in range(3):
            a = i * 2 * PI / 3 + PI / 2
            st.rod((0, .001, 0), (.019 * cos(a), .002, .019 * sin(a)), .0018, CHROME, 4)
        st.lathe(0, 0, 0, [(.006, 0), (.005, .004), (0, .0055)], CHROME, n=8)
    # rear deck: louvers over the engine, a pipe at each quarter, a rolled cushion for the shoulder
    for s in (1, -1):
        for i in range(4):
            z = -.13 - i * .018
            t = (z - Z0) / ZL
            strap(b, [(s * .011, hi(t) + .0035, z), (s * .019, hi(t) + .0052, z), (s * .027, hi(t) + .0032, z)], .0085, .005, CHROME, side=Z, k=6)
        b.lathe(s * .0345, -.014, -.262, [(.0055, -.005), (.0085, -.005), (.0095, .0), (.0085, .03), (.006, .05), (0, .052)], CHROME, n=9, axis="z")
        b.cyl(s * .0345, -.014, -.266, .0058, .004, HOLE, n=9, axis="z")
    for i in range(3):
        y = -.038 + i * .021
        loft(b, [(-.024, y, -.306, .0105, .008), (-.014, y, -.314, .0117, .0125), (.014, y, -.314, .0117, .0125), (.024, y, -.306, .0105, .008)], LEATHER, n=8, p=2, step=1, soft=70)
    b.box(0, -.05, -.306, .053, .066, .008, CHROME, bev=.003)
    # a chrome tube on each cheek, its reel behind it: one lets go while the other winds in
    for s in (1, -1):
        x = s * TX
        b.lathe(x, TY, .205, [(.0, 0), (.009, 0), (.0165, .02), (.0165, .19), (.0195, .194), (.0195, .204), (.0168, .212), (.025, .236), (.0245, .24), (.013, .21), (0, .205)], CHROME, n=15, axis="z")
        for z in (.245, .345):
            b.lathe(x, TY, z, [(.0163, 0), (.0195, .0015), (.0195, .0145), (.0163, .016)], MAHOGANY_D, n=15, axis="z")
            t = (z + .008 - Z0) / ZL
            loft(b, [(s * wd(t) * .8, TY - .004, z + .008, .013, .008), (s * (wd(t) + TX - .014) / 2, TY - .001, z + .008, .008, .0055), (x - s * .013, TY, z + .008, .008, .01)], CHROME, n=8, p=2.4, step=2)
        r = g.part("reel_l" if s > 0 else "reel_r", (s * .0555, .012, .135), dict(kind="spin", axis="-x" if s > 0 else "x", idle=0, fire=3))
        pr = [(.03, .006)]
        for i in range(3):
            a = .009 + i * .0085
            pr += [(.034, a), (.0372, a + .0032)]
        r.lathe(0, 0, 0, [(p, s * h) for p, h in pr + [(.034, .034)]][::1 if s > 0 else -1], LINEW, n=14, axis="x", soft=60)
        for a in (.002, .034):
            r.lathe(0, 0, 0, [(p, s * h) for p, h in (((0, a), (.05, a), (.0525, a + .0015), (.0525, a + .004), (.049, a + .0055), (.024, a + .0045), (0, a + .0045)) if a > .01 else ((0, a), (.052, a), (.052, a + .004), (.03, a + .004)))][::1 if s > 0 else -1], CHROME, n=20, axis="x")
        for i in range(6):
            a = i * PI / 3
            r.cyl(.036 if s > 0 else -.0415, .036 * sin(a), .036 * cos(a), .0085, .0055, MAHOGANY_D, n=9, axis="x")
        boss(r, s * .039, 0, 0, [(.017, 0), (.016, .004), (.009, .007), (.007, .011), (0, .012)], CHROME, s=s, n=12)
        r.beam((s * .0465, 0, 0), (s * .0475, .0, .032), .008, .004, CHROME, bev=.001, roll=0)
        r.lathe(s * .047, 0, .032, [(p, s * h) for p, h in ((.0045, 0), (.0065, .004), (.0075, .012), (.005, .019), (0, .02))][::1 if s > 0 else -1], MAHOGANY, n=9, axis="x")
        b.lathe(s * .04, .012, .135, [(p, s * h) for p, h in ((.026, 0), (.024, .012), (.012, .02))][::1 if s > 0 else -1], CHROME_D, n=14, axis="x")
        b.tube(curve([(s * .074, .047, .142), (s * .0745, .046, .17), (s * TX, TY + .004, .206)], 3), .0032, LINEW, n=5)
        q = g.part("spear_l" if s > 0 else "spear_r", (x, TY, .3), dict(kind="slide", by=[0, 0, s * .06], back=.5, also=dict(kind="drop", by=[0, 0, .2])))
        with q.at(rz=s * .5):
            trident(q, .92, .265, shaft=.04)
    # right hand: stitched cream leather; left hand: a gear lever set under the keel
    loft(b, [(0, -.02, .012, .019, .031), (0, -.055, .003, .0165, .0235), (0, -.1, -.01, .0185, .0268), (0, -.145, -.024, .0168, .0245), (0, -.158, -.028, .018, .026)], LEATHER, n=12, p=2.3, step=2)
    for s in (1, -1):
        b.tube(curve([(s * .0088, -.05, .0255), (s * .0095, -.1, .0148), (s * .009, -.15, -.002)], 3), .0018, PIPING, n=4)
        b.tube(curve([(s * .0088, -.05, -.0185), (s * .0095, -.1, -.0345), (s * .009, -.15, -.0485)], 3), .0018, PIPING, n=4)
    loft(b, [(0, -.156, -.0275, .0195, .0275), (0, -.166, -.0305, .0195, .0275), (0, -.171, -.032, .014, .021)], CHROME, n=12, p=2.3, step=1)
    b.lathe(0, -.18, .2, [(0, 0), (.0125, .002), (.019, .012), (.019, .022), (.012, .032)], CHROME, n=12, soft=70)
    b.lathe(0, -.151, .2, [(.012, 0), (.0165, .006), (.019, .035), (.0165, .07), (.013, .08)], LEATHER, n=12, soft=60)
    b.lathe(0, -.074, .2, [(.0135, 0), (.021, .003), (.021, .009), (.0145, .013), (.018, .03), (.03, .044)], CHROME, n=14, soft=50)
    trigger(b, z=.05, y=-.034, mat=CHROME, guard=CHROME, z1=.114, low=-.09)
    x = g.loose("x_harpoon")
    trident(x, 2.75, .5, shaft=-.32)
    x.lathe(0, 0, -.4, [(0, 0), (.018, .002), (.026, .014), (.026, .03), (.019, .042), (.019, .085)], CHROME, n=10, axis="z")
    x.torus(0, 0, -.41, .024, .007, CHROME, n=10, k=4, axis="x")
    for i in range(3):
        x.torus(0, 0, -.06 + i * .02, .0245, .0095, LINEW, n=8, k=4, axis="z")


# ================================================================ Ice Fishing: a block of clear ice with the catch in it, a hand auger for a barrel, a tip-up flag, a folding stool
SPRUCE = M("2c6b52", .36, .12, vary=.08, edge="93d6b6")
SPRUCE_D = M("1f4b3c", .4, .12, vary=.08, edge="6fae93")
AUGER = M("c4d2da", .26, .5, vary=.04, edge="ffffff")
FLAG = M("ff7a22", .7, 0, vary=.08, scale=40, edge="ffc890")
ASH = M("dcae70", .55, 0, vary=.16, scale=16, streak=.3, edge="ffe2b4")
CORK = M("d9a873", .85, 0, vary=.35, scale=150, edge="f2d2a6")
CORK_D = M("9a6a40", .85, 0, vary=.3, scale=150, edge="d0a070")
SEAT = M("2f7a5c", .8, 0, vary=.1, scale=70, edge="93d6b6")
DEEPICE = Mat("5fb4dc", .2, 0, glow=.16, wear=0, dirt=0, rust=0, vary=.12, scale=14, ao=.25)
PALEICE = Mat("a9e2f6", .2, 0, glow=.2, wear=0, dirt=0, rust=0, vary=.12, scale=14, ao=.25)
EDGEICE = Mat("dff6ff", .16, .05, glow=.18, wear=0, dirt=0, rust=0, vary=.05, scale=20, ao=.4)
FROST = Mat("f6fcff", .8, 0, glow=.12, wear=0, dirt=0, rust=0, vary=.05, scale=40, ao=.6)
SCALES = M("9cc862", .34, .05, vary=.22, scale=40, edge="d6f0a0")
BELLYF = M("f6e6b8", .3, .15, vary=.1, scale=40, edge="ffffff")
FINF = M("ff8a34", .4, .05, vary=.1, edge="ffd0a0")


def flight(m, r0, R, z0, z1, turns, th, face, rim, per=14):
    """A ribbon wound edgewise round the axis, as on a drill. R may change along the way"""
    N = int(turns * per)
    f = R if callable(R) else (lambda t: R)
    rows = []
    for i in range(N + 1):
        t = i / N
        a = 2 * PI * i / per
        c, s, z, q = cos(a), sin(a), z0 + (z1 - z0) * t, f(t)
        h = r0 + (q - r0) * .5
        rows.append([(r0 * c, r0 * s, z - th), (h * c, h * s, z - th * .7), (q * c, q * s, z - th * .45), (q * c, q * s, z + th * .45), (h * c, h * s, z + th * .7), (r0 * c, r0 * s, z + th)])
    skin(m, rows, lambda i, j: rim if 1 <= j <= 3 else face, soft=35)


def crystals(m, at, n, size, seed=1, spread=(1, 1, 1), mat=None):
    """Bits of ice frozen on: short six-sided stones pointing every way"""
    for i in range(n):
        a, h = i * 2.4 + seed, ((i * .618 + seed * .37) % 1) * 2 - 1
        r = math.sqrt(1 - h * h)
        d = Vector((r * cos(a) * spread[0], h * spread[1], r * sin(a) * spread[2]))
        s = size * (.7 + .6 * ((i * .414 + seed) % 1))
        with aim(m, Vector(at) + d * size * .2, Vector(at) + d):
            m.lathe(0, 0, 0, [(s * .3, -s * .2), (s * .36, s * .6), (0, s * 1.15)], mat or (EDGEICE if i % 3 else FROST), n=5, soft=15)


def trout(m, L):
    """The one that did not struggle: nose at z = L / 2"""
    st = [(-.5, .03, .1), (-.42, .035, .055), (-.3, .055, .085), (-.12, .085, .15), (.08, .1, .18), (.26, .095, .165), (.39, .07, .12), (.47, .04, .07), (.5, .012, .025)]
    K = 12
    rows = [[(L * b * cos(2 * PI * j / K), L * (c * sin(2 * PI * j / K) - .012 * (a > .1)), L * a) for j in range(K)] for a, b, c in st]
    skin(m, rows, lambda i, j: SCALES if j < K / 2 else BELLYF, soft=70)
    m.prism([(L * z, L * y) for z, y in ((-.44, .05), (-.56, .2), (-.63, .22), (-.58, .0), (-.63, -.2), (-.56, -.18), (-.44, -.05))][::-1], L * .022, FINF, axis="x", bev=0)
    m.prism([(L * z, L * y) for z, y in ((.1, .15), (.02, .3), (-.08, .28), (-.14, .13))], L * .02, FINF, axis="x", bev=0)
    m.prism([(L * z, L * y) for z, y in ((-.08, -.12), (-.18, -.24), (-.24, -.22), (-.2, -.09))][::-1], L * .02, FINF, axis="x", bev=0)
    for s in (1, -1):
        m.prism([(L * z, L * y) for z, y in ((.22, -.05), (.06, -.12), (.03, -.05))], L * .02, FINF, x=s * L * .1, axis="x", bev=0)
        m.cyl(s * L * .06, L * .03, L * .385, L * .026, s * L * .018, INK, n=7, axis="x")
        for z, y in ((.2, .05), (.1, .09), (.0, .055), (-.1, .07), (-.2, .035), (.05, .015)):
            m.cyl(s * L * .07, L * y, L * z, L * .015, s * L * .028, FINF, n=6, axis="x")


@fused("harpoon+icebox", muzzle=[0, .035, .56], line="#c4efff", L=dict(p=[0, -.105, .175], n=[-.98, .06, -.1], d=[-.12, .05, 1]), butt=[0, -.045, -.32], sight=[0, .125, -.06], mag=[.06, .1, .1], off=[.16, .06, .04], act=[.105, -.014, .0], turn=.035, load=[-.08, -.42, .38, .4, .2, 0],
       junk=[[0, .035, -.045], [.042, -.012, .1], [-.042, -.012, .1], [0, .172, .03]],
       flash=dict(kind="spit", col="#d8f6ff", size=.65), fx=[dict(kind="frost", at=[0, .09, .09], when="always", col="#dff6ff", n=2), dict(kind="frost", at=[0, .035, .5], when="fire", col="#f2fcff", n=9), dict(kind="drip", at=[0, .02, .05], when="always", col="#bfeaff", n=1), dict(kind="glow", at=[0, .09, .09], when="always", col="#8fdcff", n=1)])
def ice_fishing(g):
    b = g.body
    AY, IZ = .035, .088
    # the sledge: a green enamel cradle the ice stands in, running back to the wrist and ahead to the auger's bearing
    cast(b, SPRUCE, lambda t: (
        t.box(0, -.034, IZ, .1, .034, .19, SPRUCE, bev=.012),
        t.box(0, -.024, -.055, .046, .05, .085, SPRUCE, bev=.014),
        t.cyl(0, AY, .184, .034, .038, SPRUCE, n=20, r2=.029, axis="z"),
        t.box(0, -.02, .19, .05, .04, .04, SPRUCE, bev=.012),
        t.box(0, -.04, .175, .04, .03, .06, SPRUCE, bev=.01)), tris=1000)
    # the block, sawn from the lake and knocked at its corners: you look through the near side at the far one, so its walls face inward
    q = lambda x, y, z: Vector((x, y, z))
    lo, hi, xw, z0, z1 = .004, .162, .054, IZ - .092, IZ + .09
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = q(v.co.x * 2 * xw, lo + (v.co.y + .5) * (hi - lo), z0 + (v.co.z + .5) * (z1 - z0))
    for c, n in (((xw, hi, z0 + .03), (1, .9, -.8)), ((xw - .012, hi, z1), (.75, 1.1, .35)), ((-xw, hi - .02, z1), (-1, .55, .9)), ((-xw + .016, hi, z0), (-.8, 1, -.3)), ((xw, .05, z1), (.8, -.12, 1)), ((-xw, .06, z0), (-1, .1, -1)), ((xw - .002, .08, z0), (1, .05, -.9))):
        n = q(*n).normalized()
        # each knock takes a splinter, never a slice
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=q(*c) - n * .0035, plane_no=n, clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        n = f.normal
        mat = DEEPICE if n.y < -.5 or abs(n.z) > .8 else PALEICE if abs(n.x) > .8 or n.y > .8 else EDGEICE
        b.faces([tuple(v.co) for v in f.verts][::-1], [tuple(range(len(f.verts)))], mat, soft=5)
    for k, e in enumerate(sorted(bm.edges, key=lambda e: round(e.verts[0].co.x + 3 * e.verts[1].co.z + 7 * e.verts[0].co.y, 5))):
        a_, c_ = e.verts[0].co, e.verts[1].co
        low = a_.y + c_.y < .02
        r_ = .0042 if low else .0013 + .0016 * ((k * .618) % 1)
        b.rod(tuple(a_), tuple(c_), r_, FROST if low else EDGEICE, 5, r2=r_ * (.5 + .9 * ((k * .414) % 1)))
    bm.free()
    # rime climbing the outside from the cradle, highest at the corners
    for s in (1, -1):
        zs = [z0 + .008 + (z1 - z0 - .012) * i / 12 for i in range(13)]
        up_ = [.05, .031, .036, .02, .024, .012, .016, .009, .015, .012, .026, .024, .044]
        up_ = up_ if s > 0 else up_[::-1]
        x = s * (xw + .0012)
        for i in range(12):
            b.faces([(x, lo, zs[i]), (x, lo, zs[i + 1]), (x, lo + up_[i + 1], zs[i + 1]), (x, lo + up_[i], zs[i])][::-1 if s > 0 else 1], [(0, 1, 2, 3)], FROST, soft=10)
    # two flaws run through it like sheets of torn silver
    for pts in ([(-.03, .02, .15), (.01, .05, .163), (.036, .1, .158), (.02, .12, .14), (-.01, .08, .142)], [(-.04, .1, .018), (-.018, .135, .03), (.012, .142, .02), (-.005, .11, .012)]):
        b.faces(pts, [tuple(range(len(pts)))], FROST, soft=10, double=True)
    # light lying on the near faces, a crack, and bubbles that rose and stopped
    def streak(side, z, y, L, w):
        x = side * (xw * 1.005 + .0012)
        b.faces([(x, y, z), (x, y, z + w), (x, y + L, z + w + L * .45), (x, y + L, z + L * .45)][::-1 if side > 0 else 1], [(0, 1, 2, 3)], FROST, soft=20)
    for s in (1, -1):
        streak(s, IZ - .08, .095, .048, .009)
        streak(s, IZ - .064, .103, .04, .0035)
        streak(s, IZ + .055, .012, .03, .006)
    b.faces([(-.04, hi + .0022, IZ - .06), (-.03, hi + .0022, IZ - .06), (.012, hi + .0022, IZ + .0), (.002, hi + .0022, IZ + .0)][::-1], [(0, 1, 2, 3)], FROST, soft=20)
    for x, y, z, r in ((.02, .128, .05, .0045), (-.012, .137, .066, .003), (.03, .143, .1, .0035), (-.03, .125, .12, .0042), (.01, .142, .14, .003), (-.025, .03, .03, .0035), (.028, .035, .145, .004)):
        b.ball(x, y, z, r, EDGEICE, sub=1)
    # the catch hangs in the middle; it turns a hair when the gun kicks
    f = g.part("catch", (0, .084, IZ - .002), dict(kind="swing", axis="y", angle=.09, time=.9))
    with f.at(rx=-.12):
        trout(f, .158)
    # iron straps over both ends of the block, screwed to the cradle
    for z in (IZ - .072, IZ + .066):
        for s in (1, -1):
            strap(b, [(s * .0515, -.02, z), (s * .058, .0, z), (s * .0585, .02, z), (s * .0565, .03, z)], .015, .004, SPRUCE_D, side=Z, k=6)
            screw(b, (s * .0595, .009, z), (s, 0, 0), .0045, BRASS)
    # the auger: bright flights with a green web, two cutters at the end; it bores as it fires
    b.lathe(0, AY, .2, [(.0305, 0), (.037, .002), (.037, .01), (.03, .013), (.024, .02), (.0, .02)], BRASS, n=18, axis="z")
    a = g.part("auger", (0, AY, .222), dict(kind="spin", axis="z", idle=0, fire=2.5))
    a.lathe(0, 0, 0, [(0, -.004), (.021, -.004), (.021, .006), (.0155, .012), (.0145, .27), (.017, .276), (.017, .284), (.0125, .286), (.0105, .25), (0, .25)], SPRUCE_D, n=12, axis="z")
    flight(a, .0135, keys((0, .03), (.12, .049), (1, .051)), .016, .272, 4.0, .0036, SPRUCE, AUGER, per=15)
    for k in range(2):
        with a.at(rz=k * PI + .0):
            a.prism([(.012, .262), (.053, .262), (.056, .29), (.042, .298), (.03, .285), (.016, .283)], .0045, AUGER, y=-.002, axis="y", bev=.0012)
            a.cyl(.03, .001, .273, .004, .004, BRASS, n=7)
    # what goes out: the hook with a drill for a nose
    h = g.part("hook", (0, AY, .4), dict(kind="slide", by=[0, 0, .07], back=.5, also=dict(kind="drop", by=[0, 0, .2])))
    drillhook(h, .82, .175, shaft=.03, ice=False)
    # tip-up: a strip of spring steel with a flag and a bell, bowed over; a bite makes it nod
    b.box(0, .158, IZ + .078, .03, .012, .018, SPRUCE_D, bev=.003)
    for s in (1, -1):
        b.box(s * .0095, .166, IZ + .078, .004, .02, .012, SPRUCE_D, bev=.0012)
    b.cyl(-.014, .179, IZ + .078, .0032, .028, BRASS, n=7, axis="x")
    u = g.part("tipup", (0, .179, IZ + .078), dict(kind="swing", axis="x", angle=.55, time=.7, also=dict(kind="lag", axis="z", angle=.12)))
    u.lathe(-.0065, 0, 0, [(.0065, 0), (.0065, .013)], SPRUCE, n=9, axis="x")
    way = curve([(0, .0, 0), (0, .05, -.012), (0, .095, .004), (0, .118, .046), (0, .112, .092)], 4)
    strap(u, way, keys((0, .009), (1, .0045)), .0024, AUGER, side=X, k=5)
    rows = []
    for i, (z, y) in enumerate(((-.0085, .066), (-.0015, .0905), (.018, .1085), (.044, .117))):
        w = .003 * sin(i * 1.9)
        rows.append((z, y, w))
    # the flag is laced along the strip and hangs out of the bow
    vs = []
    for i, (z, y, w) in enumerate(rows):
        t = i / 3
        for k in range(4):
            e = k / 3
            zz, yy = z + e * (.056 - .03 * t), y - e * (.012 + .046 * t)
            vs.append((w + .006 * sin(e * 4 + i * 1.3) * e, yy, zz))
    fs = [(i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4) for i in range(3) for k in range(3)]
    u.faces(vs, fs, FLAG, soft=60, double=True)
    u.lathe(0, .078, .094, [(.0, .001), (.014, 0), (.0155, .002), (.011, .009), (.0095, .02), (.005, .0265), (.0, .0275)], BRASS, n=12)
    u.torus(0, .1075, .094, .0042, .0014, BRASS, n=8, k=4, axis="x")
    u.ball(0, .077, .094, .0042, AUGER, sub=1)
    # reel for the line, low on the holder's side of the cradle
    b.cyl(.044, -.014, .0, .007, .02, BRASS, n=9, axis="x")
    r = g.part("reel", (.06, -.014, 0), dict(kind="spin", axis="-x", idle=0, fire=3))
    r.lathe(0, 0, 0, [(0, -.001), (.03, -.001), (.031, .001), (.03, .003), (.018, .004), (.02, .009), (.018, .014), (.03, .015), (.031, .017), (.03, .019), (.012, .02), (.008, .024), (0, .025)], FLAG, n=16, axis="x", soft=35)
    ropewind(r, .004, .014, .0205, .0026, FROST, n=14)
    for i in range(5):
        c = i * 2 * PI / 5
        r.cyl(.0175, .0195 * sin(c), .0195 * cos(c), .0045, .0022, SPRUCE_D, n=7, axis="x")
    r.lathe(.019, .022, .008, [(.003, 0), (.0045, .003), (.0055, .011), (0, .014)], CORK, n=8, axis="x")
    # the stool: two crossed frames of ash on a pin, canvas between the feet for the shoulder
    A0, A1, B0, B1 = (0, .022, -.055), (0, -.128, -.302), (0, -.018, -.06), (0, .052, -.302)
    for s in (1, -1):
        for a_, c_, x in ((A0, A1, .0185), (B0, B1, .0285)):
            a_, c_ = Vector(a_) + X * s * x, Vector(c_) + X * s * x
            dv = (c_ - a_).normalized()
            loft(b, [tuple(a_) + (.0055, .0095), tuple(a_ + (c_ - a_) * .5) + (.0055, .0105), tuple(c_ - dv * .004) + (.0055, .0095), tuple(c_ + dv * .004) + (.004, .007)], ASH, n=8, p=3, step=1)
    # cross pin: found where the lines meet
    d1, d2 = Vector(A1) - Vector(A0), Vector(B1) - Vector(B0)
    dn = d1.z * d2.y - d1.y * d2.z
    tt = ((B0[2] - A0[2]) * d2.y - (B0[1] - A0[1]) * d2.z) / dn
    pin = Vector(A0) + d1 * tt
    b.rod((-.037, pin.y, pin.z), (.037, pin.y, pin.z), .0042, BRASS, 8)
    for s in (1, -1):
        boss(b, s * .034, pin.y, pin.z, [(.0095, 0), (.0095, .002), (.006, .0045), (0, .005)], BRASS, s=s, n=10)
    b.box(0, -.024, -.052, .05, .052, .02, SPRUCE_D, bev=.005)
    for y in (B1[1] - .004, A1[1] + .006):
        b.rod((-.034, y, -.3), (.034, y, -.3), .0068, ASH, 10)
    rows = []
    for i in range(9):
        t = i / 8
        y = B1[1] + .004 + (A1[1] - .002 - B1[1]) * t
        z = -.3035 + .016 * sin(PI * t)
        rows.append([(x, y, z + dz + .003 * (x / .027) ** 2 * sin(PI * t)) for x, dz in ((-.027, 0), (-.014, .0), (.0, .0), (.014, .0), (.027, 0), (.027, -.005), (.014, -.0065), (0, -.007), (-.014, -.0065), (-.027, -.005))])
    skin(b, rows, lambda i, j: FLAG if i in (0, 7) else SEAT, soft=60)
    # right hand: rings of cork on a rod; left hand: the flask that keeps the fingers warm
    pr = []
    for i in range(6):
        t0, t1 = i / 6, (i + .86) / 6
        st = []
        for t in (t0, t1):
            y = -.036 - .118 * t
            w = .0172 + .0022 * sin(PI * min(1, t * 1.2 + .1))
            st.append((0, y, .009 - .028 * t, w, w * 1.42))
        loft(b, [st[0], st[1]], CORK, n=12, p=2.2, step=1)
        t = t1
        y = -.036 - .118 * (t + .012)
        loft(b, [(0, y + .0025, .009 - .028 * t, .0162, .0232), (0, y - .0022, .009 - .028 * t, .0162, .0232)], CORK_D, n=10, p=2.2, step=1)
    loft(b, [(0, -.153, -.0185, .0185, .0262), (0, -.162, -.0205, .0185, .0262), (0, -.169, -.022, .012, .018)], BRASS, n=12, p=2.2, step=1)
    loft(b, [(0, -.015, .012, .02, .032), (0, -.03, .0095, .0185, .0275), (0, -.038, .008, .018, .026)], SPRUCE_D, n=12, p=2.4, step=2)
    b.lathe(0, -.176, .175, [(0, 0), (.015, 0), (.0185, .002), (.0205, .03), (.0195, .033)], FLAG, n=14)
    b.lathe(0, -.143, .175, [(.0195, 0), (.0222, .0015), (.0222, .0065), (.0205, .0085)], AUGER, n=14)
    b.lathe(0, -.1345, .175, [(.0205, 0), (.0205, .062), (.017, .072), (.017, .078)], SPRUCE, n=14, soft=50)
    for y in (-.118, -.093):
        b.lathe(0, y, .175, [(.0205, 0), (.0217, .001), (.0217, .003), (.0205, .004)], AUGER, n=14)
    b.lathe(0, -.058, .175, [(.0165, 0), (.0225, .002), (.0225, .012), (.018, .018)], AUGER, n=14)
    # frost creeping over the cradle
    for x, z, r in ((.05, .15, .009), (-.049, .1, .01), (.049, .04, .008), (-.05, .02, .008), (.02, -.006, .009), (-.02, -.006, .008), (.0, .184, .009)):
        b.ball(x, .0035, z, r, FROST, sub=1, s=(1, .5, 1.5))
    trigger(b, z=.05, y=-.026, mat=FLAG, guard=SPRUCE_D, z1=.112, low=-.082)
    x = g.loose("x_harpoon")
    drillhook(x, 2.35, .48, shaft=-.32)


def drillhook(m, s, L, shaft=0., ice=True):
    """A drill nose, two hooks that curl back from it, ice grown on the shank. Tip at z = L"""
    b = L - .105 * s
    m.lathe(0, 0, b - .004 * s, [(.0, 0), (.0085 * s, .001 * s), (.0085 * s, .012 * s), (.0075 * s, .07 * s), (0, .109 * s)], AUGER, n=8, axis="z")
    flight(m, .005 * s, keys((0, .021 * s), (.5, .0165 * s), (1, .006 * s)), b + .012 * s, L - .016 * s, 2.5, .0026 * s, AUGER, FLAG, per=11)
    for k in (1, -1):
        pt = curve([(k * .003 * s, 0, b + .004 * s), (k * .02 * s, 0, b + .003 * s), (k * .038 * s, 0, b - .012 * s), (k * .041 * s, 0, b - .036 * s), (k * .032 * s, 0, b - .054 * s)], 3)
        m.tube(pt, .0052 * s, AUGER, n=6, r2=.0012 * s)
    m.cyl(0, 0, shaft, .0068 * s, b - shaft, SPRUCE, n=8, axis="z")
    m.lathe(0, 0, b - .03 * s, [(.007 * s, 0), (.0105 * s, .003 * s), (.0105 * s, .012 * s), (.007 * s, .015 * s)], BRASS, n=9, axis="z")
    if ice:
        crystals(m, (0, 0, b - .055 * s), 9, .019 * s, seed=2, spread=(1, 1, .8))
        m.lathe(0, 0, shaft - .09, [(0, 0), (.02, .003), (.027, .02), (.024, .06), (.026, .095), (.019, .115)], CORK, n=10, axis="z")
        m.torus(0, 0, shaft - .1, .022, .0065, BRASS, n=10, k=4, axis="x")
