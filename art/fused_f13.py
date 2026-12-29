"""Five guns of rope and water: a buffer stop on its own bit of track, a riding boot with a lasso, a salmon on ice, a boiling kettle and a fire hose with two horns."""
from fuse_lib import *

GLOWR = Mat("ff4a30", .3, glow=.9, wear=0, dirt=0, vary=.05)


def rows_skin(m, rows, mat, soft=45, caps=True):
    """Closed rings of the same count joined into one skin"""
    k, n = len(rows[0]), len(rows)
    vs = [tuple(p) for r in rows for p in r]
    fs = [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(n - 1) for j in range(k)]
    if caps:
        fs += [tuple(range(k)), tuple(range((n - 1) * k, n * k))]
    solid(m, vs, fs, mat, soft)


def pull_trigger(m, z, y, mat, h=.036):
    side_loft(m, line([(z + .001, y + .006), (z - .003, y - h * .35), (z - .001, y - h * .75), (z + .008, y - h)], 3), oval(.005, .0042, 6), mat)


def disc_x(m, p, r, h, mat, n=20, bev=.001):
    """A flat round plate with its axis across, middle at p"""
    m.cyl(p[0] - h / 2, p[1], p[2], r, h, mat, n=n, axis="x", bev=bev)


# ================================================================ Last Stop: the end of the line, buffers and all
RAIL = M("a3aeb6", .34, .5, edge="eef4f6")
COAL = M("343b45", .4, .25, edge="9aa6b2")
SIGNAL = M("cf2f2a", .3, .04, edge="ff8a78", vary=.03)
WHITEE = M("f3efe6", .3, .02, edge="ffffff", vary=.02)
OAKS = M("a5713f", .55, 0, vary=.22, scale=9, streak=.35, edge="d9a56a")
BRASSL = M("dda94e", .32, .55, edge="ffe8a8")
ROPEL = M("d9bd83", .8, 0, vary=.1)

RAIL_SEC = [(-.0085, .0135), (.0085, .0135), (.0105, .0105), (.0105, .005), (.004, .002), (.004, -.007), (.0125, -.0105), (.0125, -.0135), (-.0125, -.0135), (-.0125, -.0105), (-.004, -.007), (-.004, .002), (-.0105, .005), (-.0105, .0105)]
UP_RAIL = line([(-.292, .0), (-.2, .026), (-.1, .05), (-.02, .058), (.08, .058), (.2, .058), (.335, .058)], 2)
LOW_RAIL = line([(-.292, -.115), (-.2, -.076), (-.11, -.034), (-.03, -.02), (.035, -.026), (.085, -.056), (.13, -.1), (.19, -.12), (.25, -.112), (.3, -.075), (.328, -.025), (.336, .02)], 3)


def coupling(m, s=1., mat=RAIL):
    """A forged coupling hook, its tip at z 0, the shank along z behind it"""
    P = curve([(0, 0, -.2), (0, 0, -.145), (0, -.012, -.105), (0, -.03, -.06), (0, -.024, -.018), (0, .004, -.006), (0, .026, -.022), (0, .034, -.043)], 3)
    w = keys((0, .024), (.3, .027), (.6, .026), (.85, .017), (1, .005))
    h = keys((0, .022), (.25, .028), (.55, .036), (.85, .022), (1, .005))
    strap(m, [tuple(c * s for c in p) for p in P], lambda t: w(t) * s, lambda t: h(t) * s, mat, k=8)


@fused("harpoon+tramdoor", muzzle=[0, .034, .5], L=dict(p=[0, -.132, .195]), mag=[.045, .0, .1], off=[.15, -.05, .06], act=[.075, -.04, .21],
       junk=[[0, .084, -.12], [.03, -.02, -.02], [.095, .055, .34], [-.095, .055, .34]],
       flash=dict(kind="star", col="#ffd9a0", size=.5), line="#ffd27a",
       fx=[dict(kind="glow", at=[0, .275, .335], when="always", col="#ff4a30", n=2), dict(kind="spark", at=[.085, .02, .47], when="fire", col="#ffd070", n=5), dict(kind="spark", at=[-.085, .02, .47], when="fire", col="#ffd070", n=5)])
def last_stop(g):
    b = g.body
    # two rails: the track is the stock, runs on as the frame and turns up into the beam
    side_loft(b, UP_RAIL, RAIL_SEC, RAIL)
    side_loft(b, LOW_RAIL, [(x, -y) for x, y in RAIL_SEC], RAIL)
    # sleepers between them, each held by an iron chair
    for (z0, y0), (z1, y1) in (((-.232, .036), (-.212, -.1)), ((-.178, .05), (-.158, -.076)), ((-.124, .06), (-.106, -.052)), ((-.071, .068), (-.058, -.043))):
        b.beam((0, y0, z0), (0, y1, z1), .0175, .021, OAKS, bev=.0025)
    for z0, y0, z1, y1 in ((-.232, .017, -.215, -.082), (-.178, .032, -.162, -.058), (-.124, .0445, -.11, -.034), (-.071, .053, -.061, -.0235)):
        for z, y, k in ((z0, y0, 1), (z1, y1, -1)):
            with b.at(0, y - k * .012, z, rx=-.25 if z < -.1 else -.1):
                b.box(0, -.004, 0, .027, .008, .028, COAL, bev=.0)
    # butt: a heavy sleeper with iron bands
    b.beam((0, .031, -.302), (0, -.147, -.29), .037, .03, OAKS, bev=.005)
    for t in (.1, .9):
        y = .031 - .178 * t
        with b.at(0, y - .008, -.302 + .012 * t, rx=-.067):
            b.box(0, 0, 0, .0405, .017, .0335, COAL, bev=.002)

    # the working part: one black casting between the rails, open on the left behind a tram door
    def block(t):
        t.box(0, -.052, .073, .056, .1, .122, COAL, bev=.012)
        t.box(0, -.02, -.0, .042, .066, .06, COAL, bev=.012)
        t.cyl(0, .034, .1, .021, .06, COAL, n=16, axis="z")
        loft(t, [(0, .02, -.055, .012, .014), (0, .02, -.02, .019, .026), (0, .012, .03, .024, .036)], COAL)
        loft(t, [(0, -.0, -.002, .017, .024), (0, -.03, -.006, .016, .022)], COAL)
    cast(b, COAL, block, voxel=.004, smooth=5, tris=760)
    # grip: red, with a black foot
    loft(b, [(0, -.018, .001, .0165, .022), (0, -.05, -.004, .0185, .0215), (0, -.09, -.0135, .0175, .02), (0, -.118, -.02, .0185, .022)], SIGNAL, n=12, p=2.6, step=3)
    loft(b, [(0, -.116, -.0195, .02, .0235), (0, -.128, -.0225, .0205, .024), (0, -.132, -.0235, .017, .02)], COAL, n=12, p=2.6, step=1)
    for k in range(4):
        for s in (1, -1):
            with b.at(s * .0172, -.045 - k * .0165, -.004 - k * .0042, rx=.25):
                b.box(0, -.002, 0, .0035, .0045, .026 - .002 * k, WHITEE, bev=0)
    pull_trigger(b, .05, -.034, BRASSL, .034)
    # tram door frame round the hatch
    HZ, HY = .076, -.006
    door = [(-.03, -.047), (.03, -.047), (.03, .026), (.024, .038), (.012, .044), (-.012, .044), (-.024, .038), (-.03, .026)]
    b.prism([(z * 1.14, y * 1.09) for z, y in door], .006, BRASSL, x=.0275, y=HY, z=HZ, axis="x", bev=.0015)
    # right side: the builder's plate with the line's last three stops
    b.prism([(z * .9, y * .8) for z, y in line([(-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03)], 1)], .004, BRASSL, x=-.029, y=HY - .002, z=HZ, axis="x", bev=.001)
    b.box(-.0312, HY - .003, HZ, .0015, .003, .044, SIGNAL, bev=0)
    for q in (-.018, -.002):
        disc_x(b, (-.032, HY - .0015, HZ + q), .0045, .003, WHITEE, 10, 0)
    disc_x(b, (-.032, HY - .0015, HZ + .019), .0075, .003, SIGNAL, 12, 0)
    for z, y in ((-.022, .019), (.022, .019), (-.022, -.021), (.022, -.021)):
        b.cyl(-.0328, HY + y, HZ + z, .003, .003, COAL, n=6, axis="x")

    # barrel in the upper rail's shade
    b.lathe(0, .034, .14, [(.0205, 0), (.017, .004), (.017, .175), (.022, .18), (.022, .226), (.0275, .232), (.0275, .244), (.018, .246), (.016, .2)], COAL, n=16, axis="z")
    b.torus(0, .034, .379, .0245, .0035, BRASSL, n=14, k=5, axis="z")

    # the buffer beam, striped
    BZ, BY = .348, .018
    W, H, D = .14, .031, .034
    n = 7
    for i in range(-1, n + 1):
        x0, x1 = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n
        k = .018
        poly = [(x0 - k, -H), (x1 - k, -H), (x1 + k, H), (x0 + k, H)]
        c = []
        for lim, sg in ((-W, 1), (W, -1)):  # trim to the beam
            c, src = [], poly
            for j in range(len(src)):
                p, q = src[j], src[(j + 1) % len(src)]
                a, d = (p[0] - lim) * sg >= 0, (q[0] - lim) * sg >= 0
                if a:
                    c.append(p)
                if a != d:
                    t = (lim - p[0]) / (q[0] - p[0])
                    c.append((lim, p[1] + (q[1] - p[1]) * t))
            poly = c
            if len(poly) < 3:
                break
        if len(poly) > 2:
            b.prism(poly, D, SIGNAL if i % 2 else WHITEE, y=BY, z=BZ, axis="z", bev=0)
    for s in (1, -1):
        b.box(s * (W + .002), BY - H - .003, BZ, .012, H * 2 + .006, D + .006, COAL, bev=.003)
    b.box(0, BY - H - .005, BZ, 2 * W - .01, .005, D + .004, COAL, bev=.0015)
    # stays from the block to the beam, each with a turnbuckle
    for s in (1, -1):
        a, c = Vector((s * .03, .02, .13)), Vector((s * .118, .02, .334))
        b.rod(a, c, .0048, RAIL, 7)
        with aim(b, a.lerp(c, .42), a.lerp(c, .62)) as L:
            b.lathe(0, 0, 0, [(.005, 0), (.0085, .004), (.0085, L - .004), (.005, L)], BRASSL, n=6)
        b.ball(*c, .009, COAL, sub=1)
        b.ball(*a, .009, COAL, sub=1)
        # buffer housings
        b.lathe(s * .088, BY, .362, [(.043, 0), (.043, .005), (.034, .012), (.0315, .04), (.034, .046), (.034, .05), (.0275, .05), (.0265, .02), (0, .018)], SIGNAL, n=18, axis="z")
        for k in range(4):
            q = PI / 4 + k * PI / 2
            b.cyl(s * .088 + .0375 * cos(q), BY + .0375 * sin(q), .366, .0042, .004, BRASSL, n=6, axis="z")

    # the buffers give when it fires
    f = g.part("buffers", (0, BY, .4), dict(kind="slide", by=[0, 0, -.036], back=.32))
    for s in (1, -1):
        with f.at(s * .088, 0, 0):
            f.cyl(0, 0, -.018, .0115, .07, RAIL, n=12, axis="z")
            with f.at(0, 0, -.012, rx=PI / 2):
                spring(f, .0205, .005, .062, 4, RAIL, seg=9, n=5)
            f.lathe(0, 0, .05, [(.0, -.002), (.024, 0), (.03, .003), (.056, .007), (.0575, .011), (.045, .0195), (.0, .025)], RAIL, n=22, axis="z")
            f.lathe(0, 0, .0735, [(.012, -.003), (.012, .002), (.009, .0035), (0, .0035)], SIGNAL, n=14, axis="z")

    # wire drum under the barrel
    dy, dz, R = -.04, .213, .059
    for s in (1, -1):
        b.prism([(dz - .012, dy - .012), (dz + .012, dy - .012), (dz + .016, .052), (dz - .016, .052)], .006, COAL, x=s * .0385, axis="x", bev=.002)
        boss(b, s * .041, dy, dz, [(.013, 0), (.012, .003), (.006, .005), (0, .005)], BRASSL, s, 12)
    b.cyl(-.04, .044, dz, .007, .08, COAL, n=8, axis="x")
    d = g.part("drum", (0, dy, dz), dict(kind="spin", axis="x", idle=0, fire=5))
    for s in (1, -1):
        hoop(d, (0, 0), [(s * .027, R), (s * .034, R), (s * .034, R - .011), (s * .027, R - .011)], 0, 360, 20, SIGNAL)
        for k in range(5):
            a = k * 2 * PI / 5
            with d.at(s * .0305, 0, 0, rx=a):
                d.box(0, .008, 0, .005, R - .016, .011, SIGNAL, bev=.001, taper=(1, .7))
        disc_x(d, (s * .0305, 0, 0), .0145, .008, COAL, 12)
    d.lathe(0, 0, 0, [(.036, -.027), (.043, -.0255), (.0445, -.019), (.041, -.014), (.0445, -.009), (.041, -.004), (.0445, .001), (.041, .006), (.0445, .011), (.041, .016), (.0445, .021), (.036, .027)], ROPEL, n=14, axis="x")

    # the door on the block swings out to load
    q = g.part("door", (.0325, HY, HZ - .031), dict(kind="open", axis="-y", angle=1.9, when="reload"))
    with q.at(0, 0, .031):
        q.prism(door, .005, WHITEE, axis="x", bev=.0012)
        q.prism([(-.028, -.045), (.028, -.045), (.028, -.012), (-.028, -.012)], .003, SIGNAL, x=.0025, axis="x", bev=.001)
        q.box(.004, -.0125, 0, .003, .003, .058, BRASSL, bev=.0008)
        w = [(-.02, -.003), (.02, -.003), (.02, .022), (.014, .031), (.006, .0345), (-.006, .0345), (-.014, .031), (-.02, .022)]
        q.prism([(z * 1.12, (y - .015) * 1.12 + .015) for z, y in w], .003, BRASSL, x=.0028, axis="x", bev=.0008)
        q.prism(w, .0015, Mat("ffdf9a", .2, glow=.35, wear=0, dirt=0, vary=.08), x=.0045, axis="x", bev=0)
        q.box(.0055, -.003, 0, .0015, .037, .0025, WHITEE, bev=0)
        q.tube([(.004, -.02, .02), (.012, -.02, .02), (.012, -.036, .02), (.004, -.036, .02)], .002, BRASSL, n=6)

    # stop disk: turns its face to the road ahead when it fires
    p = g.part("disk", (0, .052, .335), dict(kind="open", axis="y", angle=PI / 2, when="fire"))
    p.lathe(0, 0, 0, [(.011, 0), (.011, .006), (.006, .01), (.0048, .03), (.0048, .075)], COAL, n=10)
    c = (0, .132, 0)
    disc_x(p, c, .064, .007, WHITEE, 28, .0015)
    disc_x(p, c, .0555, .0095, SIGNAL, 28, .0008)
    for s in (1, -1):
        p.box(s * .0052, .1225, 0, .002, .019, .076, WHITEE, bev=.0008)
    p.lathe(0, .194, 0, [(.0105, 0), (.0125, .003), (.0125, .006), (.009, .008)], COAL, n=12)
    p.lathe(0, .202, 0, [(.009, 0), (.0115, .006), (.0115, .014), (.007, .021), (0, .023)], GLOWR, n=10)
    p.lathe(0, .222, 0, [(.0125, -.002), (.0115, .002), (.004, .006), (.003, .009), (0, .0105)], COAL, n=12)

    # the coupling hook waits between the buffers
    k = g.part("hook", (0, .034, .5), dict(kind="pull", by=[0, 0, -.045]))
    coupling(k, .85)

    x = g.loose("x_harpoon")
    with x.at(0, 0, .46):
        coupling(x, 1.7)
    x.rod((0, 0, -.4), (0, 0, .14), .018, COAL, 8)
    for i, z in enumerate((-.3, -.2, -.1, 0)):
        x.cyl(0, 0, z, .0215, .05, SIGNAL if i % 2 else WHITEE, n=8, axis="z")
    x.lathe(0, 0, .09, [(.018, 0), (.032, .004), (.032, .02), (.02, .03)], BRASSL, n=10, axis="z")
    ring(x, (0, 0, -.42), (1, 0, 0), .03, .009, RAIL, 10, 5)


# ================================================================ Lasso: a riding boot with a spinning loop over it
TURQ = M("1fa3a0", .36, .04, vary=.06, edge="9feae0")
COGNAC = M("9a4a24", .34, .02, vary=.12, scale=7, edge="e09a62")
SOLE = M("e0b27a", .6, 0, vary=.16, scale=9, streak=.2, edge="ffe0b0")
HEELD = M("4a2c20", .5, 0, vary=.15, streak=.4, scale=12, edge="9a6a4a")
STITCH = M("fff0cf", .55, 0, vary=.02)
CORAL = M("ee5a48", .32, 0, vary=.05, edge="ffb0a0")
SILVER = M("cdd3d6", .3, .5, edge="ffffff")
STRAW = M("e6c27c", .78, 0, vary=.12, scale=14, edge="fff0c4")
HORN = M("f0dfc0", .3, 0, vary=.12, scale=6, streak=.2, edge="fff6e0")
LINERS = M("5a2e1e", .8, 0, vary=.08)


def rope(m, path, r, mat, closed=False, lay=.05, k=6, soft=60):
    """Three strands laid round each other. path: evenly spaced points. lay: how far a strand goes in one turn"""
    P = [Vector(p) for p in path]
    N = len(P)
    L = [0.]
    for a, b in zip(P, P[1:] + ([P[0]] if closed else [])):
        L.append(L[-1] + (b - a).length)
    turns = L[-1] / lay
    if closed:
        turns = round(turns * 3) / 3
    # carry a frame along without a twist of its own
    T = [((P[(i + 1) % N] if closed or i < N - 1 else P[i]) - (P[i - 1] if closed or i else P[i])).normalized() for i in range(N)]
    u = T[0].orthogonal().normalized()
    vs, fs = [], []
    for i, p in enumerate(P):
        u = (u - T[i] * u.dot(T[i])).normalized()
        w = T[i].cross(u)
        q = 2 * PI * turns * L[i] / L[-1]
        for j in range(k):
            a = 2 * PI * j / k + q
            rr = r * (1.08 if j % 2 == 0 else .74)
            vs.append(tuple(p + (u * cos(a) + w * sin(a)) * rr))
    M2 = N if closed else N - 1
    for i in range(M2):
        for j in range(k):
            a, b = i * k, (i + 1) % N * k
            fs.append((a + j, a + (j + 1) % k, b + (j + 1) % k, b + j))
    if not closed:
        fs += [tuple(range(k)), tuple(range((N - 1) * k, N * k))]
    solid(m, vs, fs, mat, soft)


def even(path, n, closed=False):
    """n evenly spaced points along a path"""
    P = [Vector(p) for p in path] + ([Vector(path[0])] if closed else [])
    L = [0.]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    out, j = [], 0
    for i in range(n):
        d = L[-1] * i / (n if closed else n - 1)
        while j < len(P) - 2 and L[j + 1] < d:
            j += 1
        out.append(tuple(P[j].lerp(P[j + 1], (d - L[j]) / max(1e-9, L[j + 1] - L[j]))))
    return out


def star_x(m, p, r0, r1, n, w, mat, bev=.0008, turn=0):
    o = [((r1 if i % 2 == 0 else r0) * cos(PI * i / n + turn), (r1 if i % 2 == 0 else r0) * sin(PI * i / n + turn)) for i in range(2 * n)]
    m.prism(o, w, mat, x=p[0], y=p[1], z=p[2], axis="x", bev=bev)


BOOT_X = keys((0, .037), (.25, .037), (.6, .052), (1, .064))
BOOT_Y = keys((0, .046), (.25, .043), (.6, .056), (1, .068))
BZ0, BZ1 = -.185, .33


def boot_at(z, a, out=0.):
    """A point on the shaft of the boot. a: 0 the left, 90 the top"""
    t = (z - BZ0) / (BZ1 - BZ0)
    c, s = cos(math.radians(a)), sin(math.radians(a))
    return ((BOOT_X(t) + out) * c, .03 + .012 * t + (BOOT_Y(t) + out) * s, z)


@fused("harpoon+whip", muzzle=[0, .04, .4], L=dict(p=[.01, -.028, .2]), sight=[0, .125, -.05], butt=[0, -.06, -.33], mag=[.0, .03, .33], off=[.12, .02, .2], act=[.085, .03, .1], load=[-.1, -.27, .34, .45, .3, 0],
       junk=[[0, .08, -.04], [.045, .06, .02], [-.045, .06, .02], [0, -.03, .12]],
       flash=dict(kind="ring", col="#ffe6a8", size=.4), line="#ffd890",
       fx=[dict(kind="smoke", at=[0, .04, .38], when="fire", col="#e8cfa0", n=4), dict(kind="spark", at=[0, -.07, .115], when="fire", col="#ffe0a0", n=3)])
def lasso(g):
    b = g.body
    # the foot is the stock: heel up under the cheek, toe down, sole to the shoulder
    def foot(t):
        loft(t, [(0, .03, -.12, .034, .042), (0, .028, -.17, .036, .046), (0, .016, -.225, .037, .054)], COGNAC, p=2.2)
        loft(t, [(0, .02, -.14, .031, .04), (0, -.012, -.198, .032, .042), (0, -.06, -.238, .031, .034)], COGNAC, p=2.1)
        loft(t, [(0, .062, -.275, .024, .026), (0, .04, -.268, .031, .042), (0, .0, -.258, .033, .056), (0, -.05, -.254, .036, .054), (0, -.1, -.262, .041, .046), (0, -.145, -.273, .037, .037), (0, -.183, -.284, .023, .025), (0, -.203, -.292, .009, .012)], COGNAC, p=2.2)
        loft(t, [(0, .05, -.215, .031, .03), (0, .052, -.245, .029, .032), (0, .058, -.275, .024, .028)], COGNAC, p=2.1)
    cast(b, COGNAC, foot, voxel=.004, smooth=6, tris=1000)
    # sole: a leather plate that follows it, a stacked heel
    S = curve([(0, .078, -.297), (0, .04, -.309), (0, -.01, -.312), (0, -.06, -.307), (0, -.11, -.307), (0, -.16, -.311), (0, -.205, -.307), (0, -.218, -.303)], 2)
    strap(b, S, keys((0, .046), (.15, .062), (.42, .05), (.68, .084), (.86, .062), (.96, .03), (1, .012)), .011, SOLE, k=8, sq=.5)
    for i in range(4):
        k = i / 3
        with b.at(0, .044 + .002 * k, -.316 - i * .0085, rx=-.1):
            pts = [(.03 * cos(q) * (1 - .06 * k), .033 * sin(q) * (1 - .06 * k)) for q in [PI * j / 8 for j in range(9)]] + [(-.029 + .002 * k, -.022), (.029 - .002 * k, -.022)]
            b.prism(pts, .0082, HEELD if i % 2 == 0 else COGNAC, axis="z", bev=0)
    with b.at(0, .046, -.3485, rx=-.1):
        b.prism([(.0275 * cos(q), .03 * sin(q)) for q in [PI * j / 8 for j in range(9)]] + [(-.027, -.0205), (.027, -.0205)], .005, SILVER, axis="z", bev=.001)
    # silver cap on the toe
    loft(b, [(0, -.154, -.2752, .0385, .0385), (0, -.172, -.2805, .0325, .0338), (0, -.187, -.285, .0245, .0262), (0, -.206, -.2925, .0105, .0135), (0, -.212, -.294, .003, .004)], SILVER, n=12, p=2.2, step=2)

    # the shaft: turquoise, its mouth cut in a deep V above and below
    A = [i * 15 for i in range(24)]
    dip = lambda a: -.052 * abs(sin(math.radians(a))) ** 3 + .02 * abs(cos(math.radians(a))) ** 2
    rows = []
    for z in (BZ0, -.12, -.05, .03, .11, .19, .25):
        rows.append([boot_at(z, a) for a in A])
    for o, dz in ((0, 0), (-.0025, .004), (-.006, .0)):
        rows.append([boot_at(BZ1 + dip(a) + dz, a, o) for a in A])
    skin = rows[:-1]
    rows_skin(b, [[boot_at(BZ0 - .004, a, -.006) for a in A]] + skin + [[boot_at(BZ1 + dip(a), a, -.0055) for a in A], [boot_at(.23, a, -.006) for a in A]], TURQ)
    rows_skin(b, [[boot_at(BZ1 + dip(a) - .004, a, -.005) for a in A], [boot_at(.25, a, -.0068) for a in A], [boot_at(.232, a, -.012) for a in A]], LINERS)
    # silver piping round the mouth, coral welt where the shoe begins
    b.tube([boot_at(BZ1 + dip(a) + .001, a, -.0005) for a in A], .0045, SILVER, n=5, closed=True)
    b.tube([boot_at(-.182 + .014 * sin(math.radians(a)), a, .0005) for a in A], .005, CORAL, n=5, closed=True)
    # flames of ivory leather let into each side, and one line of stitching
    for s in (0, 180):
        sg = 1 if s == 0 else -1
        for mid, wide, z0, z1 in (([(0, 10), (.3, 26), (.65, 34), (1, 60)], 15, -.15, .265), ([(0, 14), (.3, 40), (.65, 58), (1, 84)], 13, -.15, .15), ([(0, 18), (.3, 54), (.7, 78), (1, 86)], 9, -.15, .03)):
            for u in (1, -1):
                c = line(mid, 3)
                vs, fs = [], []
                for q, d in c:
                    hw = wide * (sin(PI * min(1, q * 1.02 + .0)) ** .8 * (1 - .35 * q)) * .5 + .4
                    vs += [boot_at(z0 + (z1 - z0) * q, s + sg * u * (d + k * hw), o) for k, o in ((-1, .0002), (0, .0022), (1, .0002))]
                for a in range(len(c) - 1):
                    for k in range(2):
                        f = (a * 3 + k, a * 3 + k + 1, a * 3 + k + 4, a * 3 + k + 3)
                        fs.append(f if sg * u > 0 else f[::-1])
                b.faces(vs, fs, STITCH, soft=60)
    # concho on each side: fluted silver round a coral
    for s in (1, -1):
        p = Vector(boot_at(.1, 0))
        x = s * (p.x - .001)
        fl = [((.034 + .0022 * cos(12 * q)) * cos(q), (.034 + .0022 * cos(12 * q)) * sin(q)) for q in [2 * PI * i / 48 for i in range(48)]]
        b.prism(fl, .009, SILVER, x=x, y=p.y, z=.1, axis="x", bev=.0012)
        boss(b, x + s * .004, p.y, .1, [(.027, 0), (.022, .0045), (.0145, .003), (.0135, .0065)], SILVER, s, 20)
        boss(b, x + s * .0095, p.y, .1, [(.0125, 0), (.011, .004), (.006, .0066), (0, .0072)], CORAL, s, 12)
    # the ears one pulls it on by
        e = [(z, y) for z, y in ((.285, .062), (.335, .06), (.362, .052), (.366, .042), (.362, .032), (.335, .024), (.285, .022))]
        strap(b, [(s * (.066 + (.006 if .3 < z else -.002)), y, z) for z, y in line(e, 2)], .006, .012, CORAL, k=6)

    # grip: a cow's horn, black at the tip, in a silver collar
    loft(b, [(0, .0, .004, .0205, .025), (0, -.04, -.001, .0195, .0225), (0, -.08, -.013, .0175, .02), (0, -.108, -.021, .0155, .018)], HORN, n=12, p=2.2, step=4)
    loft(b, [(0, -.105, -.0202, .0158, .0182), (0, -.13, -.0245, .012, .0135), (0, -.147, -.022, .006, .007), (0, -.152, -.0195, .0015, .002)], INK, n=12, p=2.2, step=3)
    loft(b, [(0, -.006, .003, .0245, .029), (0, -.017, .002, .0235, .0275)], SILVER, n=14, p=2.2, step=1)
    ring(b, (0, -.105, -.0202), (0, 1, .3), .0165, .0025, SILVER, 14, 5)
    pull_trigger(b, .047, -.012, SILVER, .036)
    # the spur is the guard: its band runs under the trigger and carries the wheel
    strap(b, curve([(0, -.012, .098), (0, -.032, .09), (0, -.054, .072), (0, -.062, .048), (0, -.056, .025), (0, -.036, .012)], 3), .011, .0055, SILVER, k=6)
    for s in (1, -1):
        strap(b, curve([(s * .003, -.048, .08), (s * .0075, -.058, .096), (s * .0075, -.066, .116)], 3), .0035, .009, SILVER, k=6)
    w = g.part("rowel", (0, -.066, .114), dict(kind="spin", axis="x", idle=.15, fire=6))
    star_x(w, (0, 0, 0), .014, .0285, 9, .005, SILVER)
    disc_x(w, (0, 0, 0), .0085, .0085, CORAL, 10)
    w.cyl(-.0115, 0, 0, .0035, .023, SILVER, n=8, axis="x")

    # a turned post on top with a swivel, from which the loop swings
    b.lathe(0, .088, .2, [(.021, 0), (.021, .006), (.013, .011), (.0085, .02), (.0085, .034), (.0145, .041), (.0145, .046), (.006, .05)], SILVER, n=16)
    loop = g.part("loop", (0, .146, .2), dict(kind="spin", axis=[0, .87, .49], idle=.55, fire=3.2))
    loop.lathe(0, -.012, 0, [(.008, 0), (.0125, .006), (.0125, .012), (.007, .02), (0, .022)], CORAL, n=12)
    N = Vector((0, .87, .49)).normalized()
    tilt = Vector((0, 1, 0)).rotation_difference(N).to_matrix()
    R = .172
    pl = lambda a, r=R: tuple(tilt @ Vector((r * sin(a), .046 + .012 * sin(a + .6), r * cos(a))))
    rope(loop, [pl(2 * PI * i / 76) for i in range(76)], .0088, STRAW, closed=True, lay=.062)
    # from the swivel out to the eye in the loop
    a0 = 2.5
    e = Vector(pl(a0))
    rope(loop, even(curve([(0, .004, 0), tuple(Vector(pl(a0, R * .45)) * .8), tuple(Vector(pl(a0 + .08, R * .86))), tuple(e)], 6), 17), .0082, STRAW, lay=.058)
    with aim(loop, e, Vector(pl(a0 + .1))):
        loop.lathe(0, -.026, 0, [(.0115, 0), (.0155, .004), (.0155, .048), (.0115, .052)], COGNAC, n=10)
        for y in (-.02, .02):
            loop.torus(0, y, 0, .0155, .0018, STITCH, n=10, k=4)

    # the rest of the rope lies coiled in the mouth of the boot
    c = g.part("coil", (0, .042, .31), dict(kind="drop", by=[0, .01, .14]))
    H = []
    for i in range(3 * 18 + 1):
        a = 2 * PI * i / 18
        r = .05 - .009 * (i / 18)
        H.append((r * cos(a), r * 1.02 * sin(a), -.018 + .0155 * i / 18))
    rope(c, H, .0092, STRAW, lay=.06)
    c.lathe(0, 0, -.026, [(.05, 0), (.05, .004), (.0, .006)], LINERS, n=16, axis="z")
    rope(c, even(curve([(.02, -.01, .03), (-.004, .01, .04), (-.012, .02, .03), (.004, .03, .02)], 4), 9), .0088, STRAW, lay=.06)

    # thrown: the open loop, flat ahead of its rope
    x = g.loose("x_harpoon")
    pts = [(.2 * sin(a), 0, .2 - .24 * cos(a)) for a in [2 * PI * i / 52 for i in range(52)]]
    rope(x, pts, .021, STRAW, closed=True, lay=.2)
    rope(x, [(0, 0, z) for z in (-.44, -.38, -.32, -.26, -.2, -.14, -.08, -.04)], .02, STRAW, lay=.2)
    x.lathe(0, 0, -.1, [(.028, 0), (.036, .008), (.036, .085), (.028, .093)], COGNAC, n=10, axis="z")
    ring(x, (0, 0, -.05), (0, 0, 1), .036, .006, SILVER, 10, 5)
    for u in ("x_link", "x_hook"):
        l = g.loose(u)
        if u == "x_link":
            rope(l, [(0, 0, -.055 + .11 * i / 6) for i in range(7)], .017, STRAW, lay=.11)
            l.cyl(0, 0, .035, .0205, .02, COGNAC, n=8, axis="z", bev=.003)
        else:
            rope(l, [(.075 * sin(q), 0, .075 - .085 * cos(q)) for q in [2 * PI * i / 24 for i in range(24)]], .014, STRAW, closed=True, lay=.12)
            l.lathe(0, 0, -.06, [(.02, 0), (.027, .008), (.027, .055), (.018, .063)], COGNAC, n=8, axis="z")


# ================================================================ Catch of the Day: a leaping fountain salmon on a dish of ice and lemon
SALM = M("f0867a", .3, .12, vary=.06, edge="ffd0c0")
SALM_D = M("cf5560", .32, .15, vary=.06, edge="ffb0a4")
SILVP = M("eed7d2", .26, .3, vary=.05, edge="ffffff")
FINP = M("e8697a", .34, .1, vary=.08, streak=.2, edge="ffd6cc")
LEMON = M("f7cf2e", .42, 0, vary=.05, edge="fff08a")
PITH = M("fff7dc", .5, 0, vary=.02)
PULP = Mat("fbe272", .25, glow=.08, wear=0, dirt=0, vary=.06)
ICE = Mat("cfeaf6", .12, .05, glow=.06, wear=.2, dirt=0, vary=.08, edge="ffffff")
ICE_D = Mat("9fcfe6", .2, .05, wear=.2, dirt=0, vary=.1, edge="ffffff")
DISH = M("f6f3ea", .24, .02, vary=.02, edge="ffffff")
BLUER = M("2f5fa8", .3, .02, vary=.04, edge="9cc0f0")
BRASSF = M("e0ae50", .3, .5, edge="ffeeb4")
HOOKS = M("c4ccd2", .3, .5, edge="ffffff")

FISH = [(-.21, -.05, .017, .03), (-.16, -.018, .025, .039), (-.1, .013, .035, .052), (-.03, .036, .045, .066), (.05, .049, .053, .077), (.13, .052, .059, .085), (.2, .047, .061, .086), (.265, .042, .059, .08)]


def fish_at(t, a, out=0.):
    """A point on the fish. t: 0 the root of the tail, 1 the gills. a: 0 its left side, 90 its back"""
    u = t * (len(FISH) - 1)
    i = min(int(u), len(FISH) - 2)
    q = u - i
    A, B, C, D = FISH[max(0, i - 1)], FISH[i], FISH[i + 1], FISH[min(len(FISH) - 1, i + 2)]
    z, y, rx, ry = (.5 * (2 * B[k] + (C[k] - A[k]) * q + (2 * A[k] - 5 * B[k] + 4 * C[k] - D[k]) * q * q + (3 * B[k] - A[k] - 3 * C[k] + D[k]) * q ** 3) for k in range(4))
    c, s = cos(math.radians(a)), sin(math.radians(a))
    return Vector(((rx + out) * math.copysign(abs(c) ** .9, c), y + (ry + out) * s, z))


def fin(m, spine, tips, w, mat, rays=None, at=None, k=3):
    """A webbed fin: spine and tips are the two ends of each ray, the web dips between them. Drawn in the plane they lie in, w thick at the root"""
    P, Q = [Vector(p) for p in spine], [Vector(p) for p in tips]
    n = len(P)
    nrm = (Q[0] - P[0]).cross(P[-1] - P[0]).normalized()
    a, b = [], []
    for i in range(n):
        a.append(P[i])
        b.append(Q[i])
        if i < n - 1:
            a.append((P[i] + P[i + 1]) / 2)
            b.append((Q[i] + Q[i + 1]) / 2 * .84 + (P[i] + P[i + 1]) / 2 * .16)
    N = len(a)
    vs = [tuple(p + nrm * w / 2) for p in a] + [tuple(p + nrm * w * .16) for p in b] + [tuple(p - nrm * w * .16) for p in b] + [tuple(p - nrm * w / 2) for p in a]
    fs = []
    for i in range(N - 1):
        for r in range(4):
            q = (r + 1) % 4
            fs.append((r * N + i, r * N + i + 1, q * N + i + 1, q * N + i))
    fs += [tuple(r * N for r in range(4)), tuple(r * N + N - 1 for r in range(4))]
    solid(m, vs, fs, mat, 30)
    for i in range(n):
        m.rod(tuple(P[i]), tuple(Q[i].lerp(P[i], -.03)), w * .62, rays or mat, 5, r2=w * .22)


def lemon_wheel(m, p, d, r, roll=0.):
    with aim(m, p, Vector(p) + Vector(d), roll=roll):
        m.cyl(0, -.0035, 0, r, .007, LEMON, n=14, bev=.0012)
        for s in (1, -1):
            m.cyl(0, -.0038 if s < 0 else .0032, 0, r * .88, .0006, PITH, n=12)
            vs, fs = [], []
            for i in range(7):
                a = 2 * PI * i / 7
                y = s * .0046
                vs += [(r * .12 * cos(a), y, r * .12 * sin(a)), (r * .76 * cos(a - .36), y, r * .76 * sin(a - .36)), (r * .76 * cos(a + .36), y, r * .76 * sin(a + .36))]
                fs.append((i * 3, i * 3 + 1, i * 3 + 2) if s < 0 else (i * 3, i * 3 + 2, i * 3 + 1))
            m.faces(vs, fs, PULP)


@fused("harpoon+hose", muzzle=[0, .042, .49], R=dict(p=[0, -.082, -.004]), L=dict(p=[.01, -.112, .2]), sight=[0, .15, -.05], butt=[0, -.06, -.3], mag=[0, .042, .43], off=[.12, .02, .3], act=[.085, .03, .2],
       junk=[[0, .09, -.08], [.05, -.045, .05], [-.05, -.045, .05], [0, -.05, -.16]],
       flash=dict(kind="fan", col="#a8e4ff", size=.5), line="#8fd8ff",
       fx=[dict(kind="drip", at=[0, -.0, .43], when="always", col="#bfeaff", n=2), dict(kind="drip", at=[0, .04, .47], when="fire", col="#d8f4ff", n=9), dict(kind="frost", at=[0, -.05, .2], when="always", col="#e4f6ff", n=1)])
def catch_of_the_day(g):
    b = g.body
    # the body under its scales
    T = [i / 11 for i in range(12)]
    A = [i * 22.5 for i in range(16)]
    rows_skin(b, [[tuple(fish_at(t, a, -.003)) for a in A] for t in T], SALM_D)
    # scales in rows, each lifted at its free edge: rose along the back, salmon on the flank, silver below
    NR = 17
    sets = {}
    for i in range(NR):
        t0 = .985 - i * .955 / (NR - 1)
        n = 14
        for j in range(n):
            a = (j + (.5 if i % 2 else 0)) * 360 / n
            up = sin(math.radians(a))
            mat = SALM_D if up > .72 else SALM if up > -.12 else SILVP
            if mat is SALM and (i * 5 + j * 3) % 11 == 0:
                mat = SILVP
            dt, da = .092 - .02 * i / NR, 180 / n * 1.24
            pts = [fish_at(min(1, t0 + dt * .35), a, .0005), fish_at(min(1, t0 + dt * .1), a - da, .0002), fish_at(max(0, t0 - dt * .36), a - da * .72, .0026), fish_at(max(0, t0 - dt * .58), a, .0042), fish_at(max(0, t0 - dt * .36), a + da * .72, .0026), fish_at(min(1, t0 + dt * .1), a + da, .0002)]
            v, f = sets.setdefault(id(mat), (mat, [], []))[1:]
            o = len(v)
            v += [tuple(p) for p in pts]
            f += [(o, o + 1, o + 2), (o, o + 2, o + 3), (o, o + 3, o + 4), (o, o + 4, o + 5)]
    for mat, v, f in sets.values():
        b.faces(v, f, mat, soft=25)
    # head: one smooth casting with a raised gill plate and full lips round a brass spout
    def head(t):
        loft(t, [(0, .042, .235, .057, .078), (0, .043, .29, .055, .073), (0, .05, .34, .046, .056), (0, .064, .385, .035, .032), (0, .075, .418, .031, .018), (0, .083, .436, .026, .012)], SILVP, p=2.1)
        for s in (1, -1):
            t.ball(s * .035, .068, .335, .021, SILVP)
    cast(b, SILVP, head, voxel=.004, smooth=6, tris=1000)
    loft(b, [(0, .078, .405, .034, .011), (0, .084, .432, .03, .0095), (0, .09, .446, .022, .008)], SALM_D, n=12, p=2.2, step=3)
    for s in (1, -1):
        G = [(.262, .108), (.243, .07), (.24, .03), (.252, -.014), (.272, -.032)]
        P = []
        for z, y in line(G, 3):
            k = max(-1, min(1, (y - .042) / .079))
            P.append((s * (.0595 * (1 - k * k) ** .5 + .002), y, z))
        strap(b, P, .012, .0075, SALM_D, side=(0, 0, 1), k=6)
        P2 = [(s * (.0555 * (1 - max(-1, min(1, (y - .045) / .076)) ** 2) ** .5 + .001), y, z + .026) for z, y in line(G[1:4], 3)]
        strap(b, P2, .006, .004, SALM, side=(0, 0, 1), k=6)
        # the eye: a brass medal, plain as an old statue's
        boss(b, s * .048, .07, .338, [(.0185, -.004), (.0185, .003), (.0145, .0065), (.012, .0052), (.0085, .0085), (0, .011)], BRASSF, s, 16)
    b.lathe(0, .042, .3, [(.02, 0), (.0245, .02), (.0225, .1), (.027, .112), (.027, .124), (.0195, .126), (.0185, .06), (0, .05)], BRASSF, n=16, axis="z")
    # stem of the tail, with a brass collar where the fin is hung
    ring(b, (0, -.055, -.217), (0, .5, -1), .023, .006, BRASSF, 14, 6)

    # grip: striped apron cloth, a lemon for a pommel
    gy = lambda y: .003 + .19 * (y + .02)
    for i in range(7):
        y0, y1 = -.02 - i * .015, -.035 - i * .015
        r = .0195 + .0015 * sin(i * 1.1 + .4)
        loft(b, [(0, y0, gy(y0), r, r * 1.2), (0, (y0 + y1) / 2, gy((y0 + y1) / 2), r + .0012, r * 1.2 + .0012), (0, y1, gy(y1), r, r * 1.2)], DISH if i % 2 else BLUER, n=12, p=2.3, step=1)
    with aim(b, (0, -.122, gy(-.122)), (0, -.17, gy(-.17))):
        b.lathe(0, 0, 0, [(.0165, -.002), (.0225, .008), (.0245, .02), (.021, .033), (.012, .042), (.0065, .046), (.0055, .052), (0, .054)], LEMON, n=14)
    # guard: one big fish hook, its eye by the dish and its barb behind the trigger
    H = curve([(0, -.028, .118), (0, -.046, .108), (0, -.068, .088), (0, -.078, .062), (0, -.072, .038), (0, -.056, .029), (0, -.047, .031)], 3)
    b.tube([tuple(p) for p in H], .0042, HOOKS, n=6, r2=.0012)
    b.beam((0, -.057, .029), (0, -.052, .04), .003, .003, HOOKS, bev=0)
    pull_trigger(b, .05, -.022, BRASSF, .036)

    # dish of ice below: white enamel with a blue rim
    with b.at(0, 0, .205, s=(.6, 1, 1)):
        b.lathe(0, -.108, 0, [(0, .0), (.07, .0), (.078, -.005), (.086, -.004), (.09, .006), (.118, .034), (.132, .056), (.141, .059), (.141, .065), (.13, .064), (.115, .045), (0, .04)], DISH, n=26)
        b.torus(0, -.045, 0, .139, .0045, BLUER, n=26, k=6)
        b.torus(0, -.1, 0, .095, .0022, BLUER, n=26, k=4)
        b.lathe(0, -.07, 0, [(.112, 0), (.12, .014), (.1, .028), (0, .032)], ICE_D, n=14)
    rnd = b.rng
    for i in range(18):
        a = 2 * PI * (i + rnd.random() * .4) / 18
        x, z = .071 * cos(a), .205 + .117 * sin(a)
        s = .017 + .008 * rnd.random()
        b.box(x, -.054 + .006 * rnd.random(), z, s, s * .9, s * 1.1, ICE if i % 3 else ICE_D, bev=.002 if i % 2 else 0, ry=rnd.random() * 3, rx=rnd.random() * .9 - .4, rz=rnd.random() * .9 - .4)
    for x, y, z, d, r in ((.069, -.026, .15, (.86, .5, -.1), .025), (.066, -.024, .262, (.8, .55, .35), .023), (-.069, -.026, .15, (-.86, .5, -.1), .025), (-.066, -.024, .262, (-.8, .55, .35), .023), (0, -.03, .322, (0, .6, .8), .023)):
        lemon_wheel(b, (x, y, z), d, r, rnd.random())

    # fin on the back, drawn low so that one can look over it
    def back(z):
        t = min(range(60), key=lambda q: abs(fish_at(q / 59, 90).z - z)) / 59
        return fish_at(t, 90, -.004)
    Z = [.17, .14, .11, .08, .05, .02]
    d = g.part("dorsal", tuple(back(.17)), dict(kind="swing", axis="x", angle=-.07, time=.35, also=dict(kind="beat", size=.02)))
    o = back(.17)
    fin(d, [back(z) - o for z in Z], [back(z) - o + Vector((0, h, -dz)) for z, h, dz in zip(Z, (.042, .05, .045, .036, .026, .015), (.045, .05, .05, .046, .04, .034))], .006, FINP, SALM_D)

    # tail: sweeps from side to side, harder on a shot
    t = g.part("tail", (0, -.056, -.219), dict(kind="tick", axis="y", angle=.09, time=.8, also=dict(kind="swing", axis="y", angle=.3, time=.3)))
    ends = [(.075, -.112), (.05, -.105), (.012, -.082), (-.03, -.066), (-.072, -.075), (-.112, -.092), (-.138, -.098)]
    fin(t, [(0, .02 - .0067 * i, -.004 - .002 * abs(3 - i)) for i in range(7)], [(0, y, z) for y, z in ends], .013, FINP, SALM_D)
    t.lathe(0, 0, -.016, [(.013, 0), (.018, .008), (.018, .018)], BRASSF, n=12, axis="z")

    # fins at the breast paddle
    for s, n in ((1, "finl"), (-1, "finr")):
        f = g.part(n, (s * .057, .012, .232), dict(kind="tick", axis="z", angle=-s * .16, time=.7, also=dict(kind="swing", axis="z", angle=s * .5, time=.28)))
        fin(f, [(0, .012 - .008 * i, -.004 * i) for i in range(4)], [(s * .035, .026, -.082), (s * .046, .004, -.092), (s * .046, -.016, -.078), (s * .036, -.026, -.056)], .0055, FINP, SALM_D)
        f.ball(0, 0, 0, .014, BRASSF, sub=1, s=(.7, 1, 1))

    # lower jaw snaps
    j = g.part("jaw", (0, .006, .318), dict(kind="swing", axis="x", angle=.3, time=.22, also=dict(kind="beat", size=.015)))
    loft(j, [(0, .006, -.012, .042, .034), (0, -.006, .03, .037, .025), (0, -.004, .072, .029, .0135), (0, .003, .098, .024, .0095)], SILVP, n=14, p=2.2, step=3)
    loft(j, [(0, .008, .078, .0305, .0095), (0, .012, .1, .027, .0095), (0, .012, .114, .019, .008)], SALM_D, n=12, p=2.2, step=3)

    # tap at the shoulder: a quarter turn with every shot
    x = g.part("tap", (.0605, .052, .168), dict(kind="step", axis="x", angle=PI / 2, time=.25))
    x.lathe(0, 0, 0, [(.014, -.012), (.014, 0), (.009, .003), (.008, .016), (.012, .018), (.012, .025), (0, .027)], BRASSF, n=12, axis="x")
    for i in range(4):
        q = i * PI / 2 + PI / 4
        x.ball(.021, .02 * sin(q), .02 * cos(q), .0095, LEMON, sub=1, s=(.7, 1, 1))
        x.rod((.021, 0, 0), (.021, .016 * sin(q), .016 * cos(q)), .004, BRASSF, 6)

    # the spear waits in the spout
    def spear(m, s=1.):
        for i in range(3):
            q = i * 2 * PI / 3 + PI / 2
            c, k = cos(q), sin(q)
            m.tube([(c * .004 * s, k * .004 * s, -.03 * s), (c * .017 * s, k * .017 * s, -.012 * s), (c * .017 * s, k * .017 * s, .02 * s)], .0036 * s, HOOKS, n=5)
            with aim(m, (c * .017 * s, k * .017 * s, .018 * s), (c * .0155 * s, k * .0155 * s, .05 * s), roll=-q):
                m.lathe(0, 0, 0, [(.0036 * s, 0), (.0085 * s, -.003 * s), (.0045 * s, .014 * s), (0, .034 * s)], HOOKS, n=4)
    h = g.part("spear", (0, .042, .444), dict(kind="pull", by=[0, 0, -.03]))
    spear(h)
    h.cyl(0, 0, -.1, .006, .08, BRASSF, n=8, axis="z")

    x = g.loose("x_harpoon")
    with x.at(0, 0, .3):
        spear(x, 2.6)
    x.rod((0, 0, -.38), (0, 0, .22), .013, BLUER, 8)
    for z in (-.12, -.02, .08):
        x.cyl(0, 0, z, .0155, .045, DISH, n=8, axis="z")
    x.lathe(0, 0, .18, [(.014, 0), (.027, .01), (.027, .03), (.012, .045)], BRASSF, n=10, axis="z")
    for i in range(3):
        q = i * 2 * PI / 3 + PI / 2
        u = Vector((cos(q), sin(q), 0))
        fin(x, [u * .01 + Vector((0, 0, z)) for z in (-.22, -.28, -.34)], [u * h_ + Vector((0, 0, z)) for h_, z in ((.055, -.34), (.07, -.4), (.05, -.42))], .007, FINP, SALM_D)


# ================================================================ Steam Kettle: cobalt, dotted, and about to boil over
COBALT = M("2450b8", .24, .06, vary=.05, edge="86a8f4")
DOTW = M("f7f3ea", .3, 0, vary=.0, wear=0)
COPK = M("d8804e", .3, .5, edge="ffd0a8")
COPK_D = M("9c5434", .4, .5, edge="e49a70")
BAMB = M("e2bd74", .5, 0, vary=.16, scale=11, streak=.3, edge="fff0c0")
BAMB_D = M("a87838", .6, 0, vary=.1)
ROSEP = M("ea6c8c", .4, 0, vary=.05, edge="ffb8c8")
ROSED = M("b83a5c", .4, 0, vary=.05)
LEAFG = M("4e9a5a", .45, 0, vary=.08)
CANVK = M("f0e8d4", .85, 0, vary=.07, scale=14, edge="ffffff")
CREAMK = M("f3e6c4", .3, .02, vary=.03, edge="fffaf0")
FLAMEB = Mat("1f6cf0", .3, glow=.75, wear=0, dirt=0, vary=.05)
FLAMEW = Mat("8fd2ff", .3, glow=.9, wear=0, dirt=0, vary=0)

KC = Vector((0, .035, .1))
KP = [(.06, -.088), (.092, -.084), (.112, -.066), (.121, -.036), (.12, -.004), (.108, .028), (.086, .054), (.06, .07), (.056, .072)]


def kettle_at(y, a, out=0.):
    """A point on the belly and the way it faces. y: above the middle, a: round it in degrees, 0 to the left, 90 ahead"""
    for (r0, y0), (r1, y1) in zip(KP, KP[1:]):
        if y <= y1:
            q = (y - y0) / (y1 - y0)
            r, n = r0 + (r1 - r0) * q, Vector((y1 - y0, r0 - r1)).normalized()
            break
    c, s = cos(math.radians(a)), sin(math.radians(a))
    N = Vector((n.x * c, n.y, n.x * s))
    return KC + Vector((r * c, y, r * s)) + N * out, N


def dot(m, p, n, r, mat, k=9, h=.0012, sy=1., roll=0.):
    """A flat drop of enamel on a surface"""
    p, n = Vector(p), Vector(n).normalized()
    u = n.cross(Y).normalized() if abs(n.y) < .95 else X
    w = n.cross(u)
    u, w = u * cos(roll) + w * sin(roll), w * cos(roll) - u * sin(roll)
    vs = [tuple(p + n * h)] + [tuple(p + (u * cos(2 * PI * i / k) * r + w * sin(2 * PI * i / k) * r * sy) + n * (h * .25)) for i in range(k)]
    fs = [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)]
    a, b, c = (Vector(vs[i]) for i in fs[0])
    if (b - a).cross(c - a).dot(n) < 0:
        fs = [f[::-1] for f in fs]
    m.faces(vs, fs, mat, soft=60)


def posy(m, p, n, s=1.):
    """A rose with leaves, painted in a white oval"""
    n = Vector(n).normalized()
    p = Vector(p)
    u = n.cross(Y).normalized()
    w = u.cross(n)
    if w.y < 0:
        w = -w
    at = lambda x, y, o: p + (u * x + w * y) * s + n * o
    dot(m, at(0, 0, .001), n, .037 * s, DOTW, 18, .0024, .92)
    for x, y, r, roll in ((-.02, -.012, .013, .5), (.021, -.009, .013, -.5), (.012, .02, .011, 1.1), (-.014, .019, .010, -1.1)):
        dot(m, at(x, y, .0022), n, r * s, LEAFG, 8, .0018, .5, roll)
    dot(m, at(0, 0, .0032), n, .0165 * s, ROSEP, 10, .0036)
    dot(m, at(-.001, .001, .0052), n, .011 * s, ROSED, 7, .0026)
    dot(m, at(.0005, .002, .0066), n, .0072 * s, ROSEP, 6, .0024)
    dot(m, at(-.0005, .0015, .0082), n, .0034 * s, ROSED, 5, .0012)
    for x, y in ((-.026, .006), (.027, .008), (0, -.026)):
        dot(m, at(x, y, .0025), n, .0036 * s, ROSED, 6, .0014)


def bamboo(m, path, r, nodes, n=8):
    P = [Vector(p) for p in path]
    m.tube(path, r, BAMB, n=n)
    for t in nodes:
        i = max(1, min(len(P) - 2, round(t * (len(P) - 1))))
        d = (P[i + 1] - P[i - 1]).normalized()
        with aim(m, P[i] - d * .0035, P[i] + d * .0035):
            m.lathe(0, 0, 0, [(r * .95, 0), (r * 1.19, .003), (r * 1.19, .0045), (r * .95, .007)], BAMB_D, n=n)


def reel_back(m, hose_m, wind):
    """Hose wound round a drum, as it is worn on the back"""
    for i, x in enumerate(wind):
        m.torus(x, 0, 0, .205, .031, hose_m, n=16, k=5, axis="x")


@fused("burner+hose", muzzle=[0, .118, .53], R=dict(p=[0, -.1, -.012]), L=dict(p=[0, -.088, .252]), mag=[.02, -.1, .252], off=[.14, -.16, .16], act=[.128, .03, .06],
       junk=[[0, -.03, -.035], [0, .04, .235], [.05, -.045, .19], [-.05, -.045, .19]],
       flash=dict(kind="bloom", col="#f4fbff", size=.6), line="#f2faff",
       fx=[dict(kind="steam", at=[0, .125, .52], when="always", col="#ffffff", n=3), dict(kind="steam", at=[0, .13, .1], when="fire", col="#ffffff", n=6), dict(kind="flame", at=[0, -.08, .1], when="fire", col="#5aa8ff", n=3), dict(kind="glow", at=[0, -.08, .1], when="always", col="#4aa0ff", n=2)])
def steam_kettle(g):
    b = g.body
    b.lathe(KC.x, KC.y, KC.z, KP + [(.054, .062)], COBALT, n=26)
    b.cyl(KC.x, KC.y + .058, KC.z, .0555, .006, INK, n=16)
    b.lathe(KC.x, KC.y, KC.z, [(0, -.09), (.062, -.09), (.0935, -.086), (.0965, -.081), (.0935, -.0785)], COPK, n=22)
    b.torus(KC.x, KC.y + .071, KC.z, .0585, .0042, COPK, n=20, k=5)
    # white dots, row over row
    for i, (y, r, n) in enumerate(((-.056, .0068, 18), (-.026, .0074, 18), (.006, .0072, 18), (.034, .0062, 16), (.055, .005, 14))):
        for j in range(n):
            a = (j + .5 * (i % 2)) * 360 / n
            p, N = kettle_at(y, a, .0002)
            side = abs(((a + 90) % 180) - 90)
            if side < 24 - abs(y) * 60 and abs(y + .012) < .045 or abs(a - 90) < 24 and y < .03:
                continue
            dot(b, p, N, r, DOTW)
    for a in (0, 180):
        p, N = kettle_at(-.013, a, .0)
        posy(b, p, N, 1.05)

    # goose neck: enamel at the root, copper from the bend on
    S = [(0, .012, .185, .046, .046), (0, .012, .222, .037, .037), (0, .03, .262, .03, .03), (0, .066, .298, .0255, .0255), (0, .1, .333, .0225, .0225), (0, .1155, .378, .0205, .0205), (0, .118, .43, .0195, .0195), (0, .118, .48, .0195, .0195)]
    loft(b, S[:4], COBALT, n=14, p=2, step=3)
    loft(b, [S[3], *S[4:-2], S[-1]], COPK, n=14, p=2, step=3)
    d = (Vector(S[4][:3]) - Vector(S[2][:3])).normalized()
    with aim(b, Vector(S[3][:3]) - d * .009, Vector(S[3][:3]) + d * .009):
        b.lathe(0, 0, 0, [(.026, 0), (.0305, .002), (.0305, .006), (.028, .008), (.028, .01), (.0305, .012), (.0305, .016), (.025, .018)], COPK, n=16)
    ring(b, (0, .012, .213), (0, .05, 1), .0415, .0042, COPK, 16, 5)
    for a in range(5):
        q = a * 72 + 90
        dot(b, (.0325 * cos(math.radians(q)), .036 + .0315 * sin(math.radians(q)), .262), (cos(math.radians(q)), sin(math.radians(q)), 0), .0048, DOTW, 8) if a in (1, 4) else None
    # a cuff of canvas and cord where a hand might stray
    loft(b, [(0, .1172, .392, .0225, .0225), (0, .118, .432, .0232, .0232), (0, .118, .4715, .0225, .0225)], CANVK, n=14, p=2, step=1)
    for z in (.396, .466):
        ring(b, (0, .118, z), (0, 0, 1), .0235, .0026, ROSEP, 14, 4)
    b.lathe(0, .118, .472, [(.0195, 0), (.025, .004), (.025, .01), (.0205, .015), (.022, .024), (.03, .034), (.0325, .036), (.0325, .04), (.028, .041), (.018, .026), (0, .024)], COPK, n=18, axis="z")

    # whistle: a little dome on a hinge that the steam throws open
    w = g.part("whistle", (0, .1535, .505), dict(kind="open", axis="-x", angle=1.75, when="fire"))
    w.cyl(-.0085, 0, 0, .0045, .017, COPK_D, n=8, axis="x")
    w.beam((0, -.001, 0), (0, -.012, .011), .008, .004, COPK, bev=.001)
    w.lathe(0, -.0355, .0085, [(.031, 0), (.0325, .003), (.031, .007), (.026, .016), (.015, .023), (.0085, .025), (.0075, .029), (.0105, .034), (.0085, .041), (0, .043)], COPK, n=18, axis="z")
    w.torus(0, -.0355, .0165, .0312, .0026, ROSEP, n=16, k=4, axis="z")
    for a in range(0, 360, 40):
        a = math.radians(a)
        dot(w, (.0225 * cos(a), -.0355 + .0225 * sin(a), .0278), (.6 * cos(a), .6 * sin(a), .75), .0036, HOLE, 6, .0008)

    # lid with a china knob, never still
    l = g.part("lid", (0, KC.y + .073, KC.z), dict(kind="tick", axis="z", angle=.035, time=.12, also=dict(kind="slide", by=[0, .03, 0], back=.22)))
    l.lathe(0, 0, 0, [(.052, -.006), (.052, 0), (.058, .002), (.058, .006), (.05, .011), (.034, .021), (.014, .028)], COBALT, n=20)
    l.torus(0, .0045, 0, .0575, .0032, COPK, n=20, k=4)
    for i in range(10):
        a = 2 * PI * i / 10
        dot(l, (.0415 * cos(a), .0172, .0415 * sin(a)), (.5 * cos(a), .85, .5 * sin(a)), .0046, DOTW, 8)
    l.lathe(0, .027, 0, [(.0105, 0), (.0085, .004), (.007, .008), (.0145, .015), (.0165, .022), (.013, .03), (0, .034)], ROSEP, n=12)

    # bamboo bail over the top, from copper ears
    H = curve([(0, .102, .006), (0, .15, -.01), (0, .198, .02), (0, .216, .085), (0, .205, .15), (0, .16, .196), (0, .1, .193)], 3)
    bamboo(b, H, .0098, (.17, .36, .55, .74))
    for (y, z), (y1, z1) in (((.112, .003), (.062, .012)), ((.112, .1965), (.062, .186))):
        with aim(b, (0, y - .012, z), (0, y + .02, z + (.0 if z < .1 else .0))):
            b.lathe(0, 0, 0, [(.0105, 0), (.0135, .003), (.0135, .018), (.0105, .021)], COPK, n=10)
        for s in (1, -1):
            strap(b, curve([(s * .0115, y + .002, z), (s * .015, (y + y1) / 2, (z + z1) / 2), (s * .02, y1, z1 + (.006 if z < .1 else -.006))], 2), .009, .0045, COPK, side=(0, 0, 1), k=6)

    # gas ring on three legs, blue flames licking the copper
    ry = -.1
    b.torus(0, ry, .1, .068, .009, COPK, n=20, k=6)
    for a in (35, 145, 215, 325):
        c, s = cos(math.radians(a)), sin(math.radians(a))
        strap(b, curve([(.066 * c, ry - .002, .1 + .066 * s), (.096 * c, ry - .002, .1 + .096 * s), (.109 * c, ry + .024, .1 + .109 * s), (.104 * c, -.04, .1 + .104 * s)], 2), .01, .006, COPK, side=(-s, 0, c), k=6)
    f = g.part("flames", (0, ry + .01, .1), dict(kind="beat", size=.14))
    for i in range(12):
        a = 2 * PI * i / 12
        c, s = cos(a), sin(a)
        with f.at(.069 * c, -.004, .069 * s, rz=-.62 * c, rx=.62 * s):
            f.lathe(0, 0, 0, [(.006, 0), (.0135, .014), (.009, .03), (0, .062 if i % 2 else .05)], FLAMEB, n=6)
            with f.at(.0045 * c, .002, .0045 * s):
                f.lathe(0, 0, 0, [(.005, 0), (.0102, .009), (0, .024)], FLAMEW, n=5)

    # gas bottle: the front hand has it by the neck, a fresh one goes in on a reload
    b.lathe(0, -.035, .252, [(.0165, 0), (.0195, .004), (.0195, .012), (.0145, .016), (.0145, .04)], COPK, n=14)
    b.tube([tuple(p) for p in curve([(.012, -.028, .246), (.034, -.034, .235), (.04, -.062, .2), (.026, -.09, .182), (.0, ry, .168)], 3)], .0048, ROSED, n=5)
    t = g.part("bottle", (0, -.036, .252), dict(kind="drop", by=[0, -.17, 0]))
    t.lathe(0, 0, 0, [(0, -.128), (.017, -.128), (.0235, -.124), (.0255, -.117), (.0255, -.034), (.022, -.02), (.0135, -.011), (.0125, 0)], CREAMK, n=16)
    t.lathe(0, 0, 0, [(.0262, -.11), (.0268, -.1085), (.0268, -.1005), (.0262, -.099)], COBALT, n=16)
    t.lathe(0, 0, 0, [(.0262, -.045), (.0268, -.0435), (.0268, -.0395), (.0262, -.038)], COBALT, n=16)

    # grip: a length of bamboo in copper caps
    gz = lambda y: -.002 + .2 * (y + .03)
    loft(b, [(0, -.03, .02, .034, .04), (0, -.044, .006, .025, .033), (0, -.056, -.004, .0215, .026)], COPK, n=14, p=2.2, step=3)
    for i, y in enumerate((-.053, -.087, -.121)):
        r = .0195
        loft(b, [(0, y, gz(y), r * 1.06, r * 1.25), (0, y - .004, gz(y - .004), r * .96, r * 1.14), (0, y - .017, gz(y - .017), r * .94, r * 1.12), (0, y - .03, gz(y - .03), r * .97, r * 1.15), (0, y - .034, gz(y - .034), r * 1.06, r * 1.25)], BAMB, n=12, p=2.1, step=1)
        if i:
            loft(b, [(0, y + .0014, gz(y), r * 1.075, r * 1.265), (0, y - .0014, gz(y), r * 1.075, r * 1.265)], BAMB_D, n=12, p=2.1, step=1)
    loft(b, [(0, -.151, gz(-.151), .0205, .025), (0, -.156, gz(-.156), .0225, .027), (0, -.164, gz(-.164), .0215, .026), (0, -.168, gz(-.168), .015, .019)], COPK, n=12, p=2.1, step=1)
    pull_trigger(b, .036, -.052, BRASSF, .036)
    strap(b, curve([(0, -.06, .066), (0, -.092, .062), (0, -.104, .036), (0, -.1, .008)], 3), .009, .004, COPK, k=6)

    # canvas hose out of the back, on its way to the reel
    Q = curve([(0, .02, .0), (0, .024, -.045), (.006, .01, -.095), (.03, -.035, -.128), (.07, -.085, -.13), (.108, -.13, -.15), (.128, -.16, -.195)], 3)
    b.tube([tuple(p) for p in Q], .0225, CANVK, n=9)
    for i, m_ in ((2, COPK), (len(Q) - 3, COPK)):
        a, c = Vector(Q[i]), Vector(Q[i + 1])
        with aim(b, a, a + (c - a).normalized() * .024):
            b.lathe(0, 0, -.0, [(.023, -.002), (.0275, .002), (.0275, .007), (.025, .009), (.025, .014), (.0275, .016), (.0275, .022), (.023, .025)], m_, n=12)

    # valve on the flank, a notch further every time
    p, N = kettle_at(.0, -25, 0)
    v = g.part("valve", tuple(p), dict(kind="spin", axis=[N.x, N.y, N.z], idle=0, fire=1.2))
    with aim(v, (0, 0, 0), tuple(N)):
        v.lathe(0, 0, 0, [(.013, -.004), (.013, .002), (.0065, .005), (.0055, .021), (.0085, .022), (.0085, .029), (0, .031)], COPK, n=12)
        v.torus(0, .0245, 0, .022, .0042, ROSEP, n=14, k=5)
        for i in range(4):
            a = i * PI / 2
            v.rod((0, .0245, 0), (.021 * cos(a), .0245, .021 * sin(a)), .0027, COPK, 5)

    # on the back: an enamel drum with dots, wound with canvas
    r = g.loose("x_hosereel")
    reel_back(r, CANVK, (-.05, 0, .05))
    for s in (1, -1):
        boss(r, s * .086, 0, 0, [(.262, -.012), (.27, .008), (.255, .014), (.12, .012), (.1, .03), (.045, .04)], COBALT, s, 17)
        r.torus(s * .09, 0, 0, .266, .012, COPK, n=17, k=4, axis="x")
        for i in range(9):
            a = 2 * PI * i / 9
            dot(r, (s * .0995, .19 * cos(a), .19 * sin(a)), (s, 0, 0), .026, DOTW, 6, .004)
        r.cyl(s * .12 - .012, 0, 0, .034, .024, COPK, n=8, axis="x", bev=.005)
    r.box(0, -.1, .2, .14, .34, .05, COPK_D, bev=.012)


# ================================================================ Double Fire Hose: two white hoses wound like a ram's horns into one brass branch
PEARL = M("f6f2e8", .5, .02, vary=.05, scale=16, edge="ffffff")
GREENL = M("23694a", .46, .02, vary=.12, scale=9, edge="7fc0a0")
GREENT = Mat("46b483", .6, glow=.12, wear=0, dirt=0, vary=0)
GREEND = M("164030", .5, .02, vary=.08, edge="5aa080")
BRASSP = M("e6b450", .27, .55, vary=.03, edge="fff0b8")
BRASSO = M("a87632", .4, .5, vary=.05, edge="f0c878")
THREADW = M("f4ead0", .6, 0, vary=.02)
CORALN = M("e8543c", .4, 0, wear=0, vary=0)

LEAN = math.radians(33)
HC, HR0, HR1, HTURN = (.127, .142, .06), .034, .126, 3.1


def horn_frame(s):
    return Vector((s * HC[0], HC[1], HC[2])), Vector((0, 0, 1)), Vector((s * sin(LEAN), cos(LEAN), 0)), Vector((s * cos(LEAN), -sin(LEAN), 0))


def horn_line(s, n=52):
    """The run of one hose: out from the hub, round and round, and away forward along the bottom"""
    C, u, v, o = horn_frame(s)
    P = []
    for i in range(n + 1):
        t = 1 - (1 - i / n) ** 1.35  # closer steps where the turns are wide
        a = -PI / 2 - 2 * PI * HTURN * (1 - t)
        r = HR0 + (HR1 - HR0) * t
        P.append(C + u * r * cos(a) + v * r * sin(a))
    e = P[-1]
    return P + [e + Vector((-s * .0005, -.001, .02)), e + Vector((-s * .001, -.002, .045)), e + Vector((-s * .002, -.003, .07))]


def leather_grip(m, st, mat, seam=1):
    """A handle in sewn leather through stations (y, z, half width, half depth)"""
    loft(m, [(0, y, z, a, c) for y, z, a, c in st], mat, n=12, p=2.3, step=2)


@fused("hose+hose", muzzle=[[.036, .024, .52], [-.036, .024, .52]], R=dict(p=[0, -.086, -.006]), L=dict(p=[0, -.09, .215]), mag=[.075, .04, .14], off=[.18, -.06, .14], act=[.0, .11, .16], load=[-.08, -.33, .35, .42, .15, 0],
       junk=[[0, .052, .02], [0, .06, .255], [.045, -.012, .02], [-.045, -.012, .02]],
       flash=dict(kind="fan", col="#d8f4ff", size=.75), line="#c8efff",
       fx=[dict(kind="drip", at=[.036, .01, .5], when="fire", col="#e4f8ff", n=9), dict(kind="drip", at=[-.036, .01, .5], when="fire", col="#e4f8ff", n=9), dict(kind="drip", at=[0, .0, .5], when="always", col="#bfe8ff", n=2)])
def double_fire_hose(g):
    b = g.body
    # the branch: two inlets that run together and part again, in one casting
    def branch(t):
        for s in (1, -1):
            loft(t, [(s * .054, .032, .122, .027, .027), (s * .048, .031, .145, .028, .029), (s * .037, .029, .18, .031, .034), (s * .031, .026, .22, .032, .034), (s * .034, .024, .3, .0275, .0285), (s * .036, .024, .345, .026, .026)], BRASSP, p=2)
        loft(t, [(0, .03, .1, .016, .02), (0, .03, .16, .03, .036), (0, .027, .23, .03, .032), (0, .024, .31, .02, .018)], BRASSP, p=2)
        loft(t, [(0, .03, .13, .024, .03), (0, .016, .07, .021, .026), (0, .002, .02, .02, .028), (0, -.008, -.02, .019, .024)], BRASSP, p=2.2)
        loft(t, [(0, .0, .008, .02, .028), (0, -.03, .002, .02, .026)], BRASSP, p=2.2)
        t.cyl(0, .03, .16, .03, .046, BRASSP, n=20)
        loft(t, [(0, .01, .205, .019, .019), (0, -.03, .212, .016, .017)], BRASSP, p=2.2)
    cast(b, BRASSP, branch, voxel=.0042, smooth=6, tris=930)

    # the two horns of canvas hose, each in its straps
    for s, name in ((1, "hornl"), (-1, "hornr")):
        C, u, v, o = horn_frame(s)
        h = g.part(name, tuple(C), dict(kind="beat", size=.022))
        P = [p - C for p in horn_line(s)]
        N = len(P)
        h.tube([tuple(p) for p in P], .015, PEARL, n=7)
        # a green thread woven along the outside
        vs, fs = [], []
        for i, p in enumerate(P):
            t = (P[min(N - 1, i + 1)] - P[max(0, i - 1)]).normalized()
            w = o.cross(t).normalized()
            vs += [tuple(p + o * .0166 + w * .0028), tuple(p + o * .0166 - w * .0028)]
        for i in range(N - 1):
            for k in range(1):
                f = (i * 2 + k, i * 2 + k + 1, i * 2 + k + 3, i * 2 + k + 2)
                A, B, D = (Vector(vs[q]) for q in f[:3])
                fs.append(f if (B - A).cross(D - A).dot(o) > 0 else f[::-1])
        h.faces(vs, fs, GREENT, soft=60)
        # three straps over the coil, buckled at the rim
        for a in (90, 210, 330) if s > 0 else (90, 210, 330):
            a = math.radians(a + 0)
            d = u * cos(a) + v * sin(a)
            side = d.cross(o)
            q = (-math.degrees(a) - 90) % 360 / 360
            R1 = HR0 + (HR1 - HR0) * (HTURN - ((q) % 1)) / HTURN + .0165
            L = [d * .02 + o * .0185, d * (R1 * .55) + o * .0192, d * (R1 - .008) + o * .0185, d * (R1 + .002) + o * .008, d * (R1 + .002) - o * .008, d * (R1 - .008) - o * .0185, d * (R1 * .55) - o * .0192, d * .02 - o * .0185]
            strap(h, [tuple(p) for p in L], .02, .0042, GREENL, side=tuple(side), k=4, sq=.3)
            p = d * (R1 - .024) + o * .0215
            fr = [p + side * x + d * y for x, y in ((-.014, -.0105), (.014, -.0105), (.014, .0105), (-.014, .0105))]
            h.tube([tuple(x) for x in fr], .003, BRASSP, n=3, closed=True)
            h.rod(tuple(p - d * .0105 + o * .001), tuple(p + d * .011 + o * .002), .0018, BRASSP, 5)
        # hub
        with aim(h, tuple(-o * .021), tuple(o * .03)):
            h.lathe(0, 0, 0, [(0, -.004), (.02, -.003), (.024, .001), (.024, .037), (.03, .039), (.03, .043), (.012, .05), (.0085, .062)], BRASSP, n=14)
        # screw coupling where canvas ends and brass begins
        e, f = Vector(horn_line(s)[-3]), Vector(horn_line(s)[-1])
        with aim(b, e, f + (f - e).normalized() * .012) as L:
            b.lathe(0, 0, 0, [(.0145, .004), (.02, .006), (.02, .021), (.0285, .024), (.0285, .041), (.0225, .044), (.0265, .047), (.0265, .055)], BRASSO, n=14)
            for k in range(3):
                q = 2 * PI * k / 3 + .5
                b.box(.03 * cos(q), .026, .03 * sin(q), .011, .013, .011, BRASSP, bev=0, ry=-q)
        # hand wheel on the hub: opens with the water
        w = g.part("wheel" + name[-1], tuple(C + o * .0395), dict(kind="spin", axis=[o.x, o.y, o.z], idle=0, fire=-s * 1.4))
        with aim(w, (0, 0, 0), tuple(o)):
            w.torus(0, 0, 0, .0315, .0046, GREENL, n=16, k=5)
            for k in range(5):
                q = 2 * PI * k / 5
                w.rod((.007 * cos(q), .001, .007 * sin(q)), (.03 * cos(q), 0, .03 * sin(q)), .0032, BRASSP, 5, r2=.0024)
            w.lathe(0, -.006, 0, [(.0105, 0), (.0105, .009), (.006, .012), (0, .0125)], BRASSP, n=12)
            w.lathe(0, .0055, 0, [(.0065, -.001), (.0055, .0025), (0, .0042)], PEARL, n=10)

    # nozzles: leather over the barrels, then two wide lips that share a wall
    for s in (1, -1):
        x = s * .036
        b.lathe(x, .024, .335, [(.0255, 0), (.0295, .003), (.0295, .009), (.0265, .012)], BRASSO, n=16, axis="z")
        b.lathe(x, .024, .345, [(.0262, 0), (.0262, .006), (.0235, .056), (.023, .062)], GREENL, n=14, axis="z")
        for k in range(2):
            r = .0262 - k * .0018
            b.torus(x, .024, .359 + k * .031, r, .0014, THREADW, n=14, k=3, axis="z")
        b.lathe(x, .024, .402, [(.023, 0), (.0285, .003), (.0285, .0095), (.0225, .013), (.0215, .03), (.0225, .052), (.026, .074), (.0325, .094), (.0372, .104), (.0368, .1105), (.0315, .109), (.0235, .09), (.0175, .06), (0, .058)], BRASSP, n=18, axis="z")
    # web between the two mouths
    b.box(0, .013, .452, .03, .022, .075, BRASSP, bev=.003)
    b.box(0, .0165, .352, .02, .015, .03, BRASSO, bev=.003)

    # shut-off bail: thrown forward to open
    l = g.part("bail", (0, .026, .262), dict(kind="open", axis="x", angle=1.05, when="fire"))
    B = curve([(.066, 0, 0), (.0675, .034, -.012), (.064, .07, -.026), (.044, .096, -.037), (0, .102, -.04), (-.044, .096, -.037), (-.064, .07, -.026), (-.0675, .034, -.012), (-.066, 0, 0)], 2)
    strap(l, B, .013, .007, BRASSP, side=(0, .35, 1), k=6)
    l.tube([(x, .102 - 4.4 * x * x, -.04 + 1.0 * x * x) for x in (-.03, -.015, 0, .015, .03)], .0098, GREENL, n=8)
    for s in (1, -1):
        boss(l, s * .06, 0, 0, [(.014, 0), (.014, .009), (.01, .012), (.006, .0145), (0, .015)], BRASSO, s, 14)

    # pressure gauge on the crown, its needle leaps with every burst
    with b.at(0, .072, .158, rx=-.32):
        b.lathe(0, 0, 0, [(.02, -.02), (.022, 0), (.032, .004), (.0335, .008), (.0335, .017), (.031, .0195), (.0275, .015)], BRASSP, n=18)
        b.cyl(0, .012, 0, .028, .0034, PEARL, n=20)
        for k in range(9):
            a = math.radians(-120 + k * 30)
            b.box(.0215 * sin(a), .0153, .0215 * cos(a), .0016 if k % 4 else .003, .0006, .006, CORALN if k > 6 else GREEND, bev=0, ry=a)
    n = Vector((0, cos(.32), -sin(.32)))
    k = g.part("needle", tuple(Vector((0, .072, .158)) + n * .0165), dict(kind="swing", axis=[n.x, n.y, n.z], angle=-2.4, time=.5))
    with aim(k, (0, 0, 0), tuple(n)):
        with k.at(ry=2.2):
            k.prism([(-.0018, -.007), (.0018, -.007), (.0006, .021), (-.0006, .021)], .0012, CORALN, axis="y", bev=0)
        k.lathe(0, 0, 0, [(.0035, 0), (.0035, .002), (0, .003)], BRASSP, n=8)

    # grip in green leather, laced up the front; brass foot with a ring
    gz = lambda y: -.002 + .16 * (y + .03)
    leather_grip(b, [(-.028, gz(-.028) + .002, .021, .027), (-.055, gz(-.055), .0205, .0235), (-.09, gz(-.09), .0215, .0245), (-.125, gz(-.125), .0195, .0225), (-.142, gz(-.142), .021, .0245)], GREENL)
    loft(b, [(0, -.026, gz(-.026) + .002, .0232, .0292), (0, -.036, gz(-.036) + .001, .0228, .0275)], BRASSO, n=14, p=2.3, step=1)
    loft(b, [(0, -.14, gz(-.14), .0225, .0262), (0, -.15, gz(-.15), .0225, .0262), (0, -.156, gz(-.156), .017, .02)], BRASSP, n=14, p=2.3, step=1)
    for i in range(5):
        y = -.052 - i * .0165
        for s in (1, -1):
            b.rod((s * .0075, y - s * .003, gz(y) + .0222), (0, y + s * .0035, gz(y) + .0252), .0012, THREADW, 3)
    pull_trigger(b, .046, -.018, BRASSO, .036)
    strap(b, curve([(0, .0, .088), (0, -.03, .092), (0, -.056, .076), (0, -.062, .048), (0, -.052, .02)], 2), .012, .0045, BRASSP, k=6)

    # front handle: a stirrup, with the leather on its upright
    leather_grip(b, [(-.042, .2145, .0165, .0185), (-.07, .2155, .0185, .0205), (-.1, .2155, .0185, .0205), (-.132, .2145, .0165, .0185)], GREENL)
    for y0, y1 in ((-.03, -.044), (-.13, -.144)):
        loft(b, [(0, y0, .2135, .0185, .0205), (0, y1, .2145, .0185, .0205)], BRASSP, n=14, p=2.3, step=1)
    strap(b, curve([(0, -.138, .218), (0, -.146, .245), (0, -.134, .277), (0, -.098, .291), (0, -.05, .287), (0, -.012, .272), (0, .004, .258)], 2), .015, .006, BRASSP, k=6)

    # swivel at the back where the hose comes in from the reel
    b.lathe(0, .008, -.075, [(.012, 0), (.019, .002), (.0195, .016), (.0265, .018), (.0265, .034), (.0195, .037), (.0185, .06)], BRASSO, n=16, axis="z")
    for i in range(3):
        q = 2 * PI * i / 3 + PI / 2
        with b.at(0, .008, -.049, rz=q):
            b.box(.0265, -.0055, 0, .011, .011, .012, BRASSP, bev=0)
    Q = curve([(0, .008, -.062), (0, .006, -.1), (-.0, -.02, -.14), (.03, -.068, -.158), (.078, -.11, -.17), (.11, -.15, -.21)], 2)
    b.tube([tuple(p) for p in Q], .0185, PEARL, n=8)

    # on the back: both hoses side by side on one drum with green straps
    r = g.loose("x_hosereel")
    reel_back(r, PEARL, (-.06, 0, .06))
    for i in range(4):
        a = i * PI / 2 + PI / 4
        with r.at(0, 0, 0, rx=a):
            r.box(0, .232, 0, .2, .014, .055, GREENL, bev=0)
    for s in (1, -1):
        r.torus(s * .105, 0, 0, .255, .017, BRASSP, n=20, k=5, axis="x")
        for i in range(5):
            a = 2 * PI * i / 5
            r.rod((s * .105, 0, 0), (s * .105, .25 * cos(a), .25 * sin(a)), .017, GREENL, 5, r2=.011)
        boss(r, s * .09, 0, 0, [(.06, 0), (.06, .025), (.04, .034), (0, .038)], BRASSP, s, 10)
    r.box(0, -.1, .2, .15, .34, .05, GREEND, bev=.012)
