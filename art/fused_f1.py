"""Fused guns that lay wire: Hot Wire, Cheese Cutter, Black Ice, Egg Slicer, Cobweb."""
from fuse_lib import *

RX = lambda a: Matrix.Rotation(a, 3, "X")


def skin(m, rows, mat, soft=50, caps=True, closed=True):
    """Rings of points joined into one surface, turned outward"""
    k, n = len(rows[0]), len(rows)
    vs = [tuple(p) for r in rows for p in r]
    fs = [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]
    if caps:
        fs += [tuple(range(k)), tuple(range((n - 1) * k, n * k))]
    solid(m, vs, fs, mat, soft)


def ease(P, z):
    """Values between stations [(z, a, b...)...], smooth"""
    if z <= P[0][0]:
        return P[0][1:]
    for i in range(len(P) - 1):
        if z <= P[i + 1][0]:
            a, b = P[i], P[i + 1]
            p, q = P[max(0, i - 1)], P[min(len(P) - 1, i + 2)]
            h = b[0] - a[0]
            t = (z - a[0]) / h
            o = []
            for j in range(1, len(a)):
                d1 = (b[j] - p[j]) / (b[0] - p[0]) * h
                d2 = (q[j] - a[j]) / (q[0] - a[0]) * h
                t2, t3 = t * t, t * t * t
                o.append((2 * t3 - 3 * t2 + 1) * a[j] + (t3 - 2 * t2 + t) * d1 + (-2 * t3 + 3 * t2) * b[j] + (t3 - t2) * d2)
            return tuple(o)
    return P[-1][1:]


def bend(m, fn, n=1):
    """Moves every corner of the last n pieces drawn: fn(point) gives its new place"""
    for bm, _, mm, _s in m.parts[-n:]:
        mi = mm.inverted()
        for v in bm.verts:
            v.co = mi @ Vector(fn(mm @ v.co))
        bm.normal_update()


def limb(m, st, mat, k=16, step=5, sq=.85, side=X):
    """A shaped limb in the upright middle plane, however steep: stations (x, y, z, half width, half height)"""
    P = curve([q[:3] for q in st], step)
    S = curve([(q[3], q[4], 0) for q in st], step)
    N = len(P) - 1
    strap(m, P, lambda t: 2 * S[round(t * N)][0], lambda t: 2 * S[round(t * N)][1], mat, side=side, k=k, sq=sq)


def grip(m, st, mat, n=16, p=2.3, step=4):
    """An upright grip through (y, z, half across, half along)"""
    rows = []
    P = [(-y, z, a, b) for y, z, a, b in st]
    N = (len(st) - 1) * step
    for i in range(N + 1):
        y = P[0][0] + (P[-1][0] - P[0][0]) * i / N
        z, a, b = ease(P, y)
        rows.append([(u, -y, z + w) for u, w in oval(a, b, n, p)])
    skin(m, rows, mat, 55)


def twist(m, path, R, r, mats, turns, n=4):
    """Cloth cable: strands laid round each other"""
    P = [Vector(p) for p in path]
    for k, mt in enumerate(mats):
        o = []
        for i, p in enumerate(P):
            t = (P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]).normalized()
            u = t.cross(X if abs(t.x) < .9 else Y).normalized()
            w = t.cross(u)
            a = 2 * PI * (turns * i / (len(P) - 1) + k / len(mats))
            o.append(p + (u * cos(a) + w * sin(a)) * R)
        m.tube(o, r, mt, n=n)


def crank(g, name, at, R, arm, knob, L=.034, move=None, side=1, prof=None):
    """A crank on the holder's left that goes round once with each shot"""
    w = g.part(name, at, move or dict(kind="step", axis="x", angle=2 * PI, time=.45))
    w.lathe(0, 0, 0, [(0, -.002), (.012, -.002), (.012, .006), (.0085, .0095), (0, .0105)], arm, n=14, axis="x")
    strap(w, curve([(.006, 0, 0), (.0085, R * .45, .002), (.0085, R, 0)], 4), lambda t: .0125 - .004 * t, .0055, arm, side=Z, k=8)
    w.lathe(.008, R, 0, prof or [(0, 0), (.0065, .001), (.0055, .006), (.0095, .016), (.0095, L * .75), (.006, L), (0, L + .001)], knob, n=12, axis="x")
    return w


# ================================================================ Hot Wire: an electric fire whose glowing coil is the reel
CU = M("d8814f", .27, .5, edge="ffc9a4")
CU_IN = [Mat("ffb070", .22, .35, glow=.8, wear=0, dirt=0, vary=.03), Mat("f59a5e", .22, .42, glow=.5, wear=0, dirt=0, vary=.03), Mat("e58c58", .22, .48, glow=.3, wear=0, dirt=0, vary=.03), Mat("d98455", .22, .5, glow=.14, wear=.1, dirt=0, vary=.03)]
MINT = M("8fd3b6", .3, .02, edge="d8f5e6")
MINT_D = M("3f7f6b", .4, .05, edge="8cc7b0")
CHINA = M("f3f0e8", .18, 0, edge="ffffff", vary=.02)
HOT = Mat("ff5e18", .5, glow=.85, wear=0, dirt=0, vary=.06, ao=0)
HOTTER = Mat("ffb45a", .5, glow=1., wear=0, dirt=0, vary=.04, ao=0)
CLOTH_A, CLOTH_B = M("2f5e50", .85), M("f0e8d4", .85)
DY = .172  # how high the dish and its wire are


@fused("burner+wiregun", muzzle=[0, DY, .5], L=dict(p=[0, -.012, .185]), item=["spool", .17], mag=[.05, DY, .11], off=[.16, .06, .04], act=[.075, .012, .085], turn=.034,
       junk=[[.03, .02, .02], [-.03, .02, .02], [0, .075, .345]],
       flash=dict(kind="spit", col="#ff9a40", size=.5), line="#ff8a30",
       fx=[dict(kind="glow", at=[0, DY, .06], when="always", col="#ff8a3c", n=4), dict(kind="ember", at=[0, DY, .12], when="fire", col="#ffb050", n=5), dict(kind="spark", at=[0, DY, .48], when="fire", col="#ffd080", n=6), dict(kind="steam", at=[0, DY + .14, .0], when="hot", col="#ffd9b8", n=2)])
def hot_wire(g):
    b = g.body
    # one mint casting: hub behind the dish, down over the hand, along under the wire and up again to the nozzle
    ARM = [(0, DY, -.118, .021, .023), (0, .135, -.135, .0185, .02), (0, .082, -.128, .0165, .019), (0, .036, -.092, .019, .021), (0, .013, -.045, .0225, .024), (0, .004, .01, .0225, .0225), (0, -.004, .1, .0205, .019), (0, -.009, .2, .0195, .017), (0, .0, .29, .0185, .0165), (0, .032, .358, .0165, .0165), (0, .083, .398, .015, .0165), (0, .13, .408, .016, .0165)]

    def arm(t):
        limb(t, ARM, MINT)
        t.lathe(0, DY, -.14, [(0, 0), (.022, .002), (.031, .013), (.034, .03), (.043, .05), (.043, .056), (0, .056)], MINT, n=24, axis="z")
        t.lathe(0, DY, .388, [(0, 0), (.0385, 0), (.041, .004), (.041, .034), (.0385, .038), (0, .038)], MINT, n=24, axis="z")
        grip(t, [(.004, -.006, .021, .032), (-.02, -.008, .0175, .0265), (-.034, -.012, .0165, .0245)], MINT)
    cast(b, MINT, arm, voxel=.0042, smooth=6, tris=1580)
    # the dish: beaten copper in flutes, drawn deep, with a rolled edge
    FL, N = 15, 60
    PR = [(.034, -.083), (.066, -.074), (.1, -.054), (.13, -.024), (.15, .012)]
    fl = lambda i, r, z, o: ((r + o) * (1 + .032 * (r / .15) ** 2 * cos(2 * PI * i * FL / N)) * cos(2 * PI * i / N), DY + (r + o) * (1 + .032 * (r / .15) ** 2 * cos(2 * PI * i * FL / N)) * sin(2 * PI * i / N), z)
    vs = [fl(i, r, z - .004, .0025) for r, z in PR for i in range(N)]
    b.faces(vs, [(a * N + i, a * N + (i + 1) % N, (a + 1) * N + (i + 1) % N, (a + 1) * N + i) for a in range(4) for i in range(N)], CU, soft=60)
    for a in range(4):
        r0, z0, r1, z1 = *PR[a], *PR[a + 1]
        vs = [fl(i, r, z, -.001) for r, z in ((r0, z0), (r1, z1)) for i in range(N)]
        b.faces(vs, [(i, N + i, N + (i + 1) % N, (i + 1) % N) for i in range(N)], CU_IN[a], soft=60)
    b.torus(0, DY, .0125, .1525, .0058, CU, n=36, k=6, axis="z")
    b.lathe(0, DY, -.088, [(.043, 0), (.041, .004), (.03, .011), (.024, .012), (.024, .03), (0, .03)], CHINA, n=20, axis="z")
    # guard: eight bright wires from the edge to a ring in front of the coil
    for i in range(8):
        a = 2 * PI * (i + .5) / 8
        q = lambda r, z: (r * cos(a), DY + r * sin(a), z)
        b.tube(curve([q(.151, .012), q(.142, .052), q(.112, .083), q(.072, .098)], 2), .0026, NICKEL, n=4)
        b.ball(*q(.153, .016), .0065, NICKEL, sub=1)
    b.torus(0, DY, .098, .071, .0036, NICKEL, n=24, k=5, axis="z")
    # nozzle: a porcelain bushing in petticoats, copper before and behind
    b.lathe(0, DY, .37, [(0, .003), (.011, .003), (.013, 0), (.016, .002), (.018, .012), (.03, .017), (.0315, .022), (.0315, .056), (.0335, .058), (.0335, .063), (.0205, .067), (.0205, .071), (.03, .074), (.03, .079), (.0185, .083), (.0185, .087), (.026, .09), (.026, .095), (.0165, .099), (.0155, .112)], CHINA, n=16, axis="z", soft=45)
    b.lathe(0, DY, .478, [(.0155, 0), (.018, .002), (.018, .009), (.0135, .013), (.0125, .021), (.0145, .025), (.0125, .028), (.007, .027), (.006, .015), (0, .014)], CU, n=18, axis="z")
    # the wire itself, burning in the open from the coil to the nozzle
    b.rod((0, DY, .152), (0, DY, .372), .0032, HOTTER, 6)
    # hand rest under the arm: fluted porcelain between copper collars
    for z in (.128, .243):
        y = ease([(s[2], s[1]) for s in ARM[5:9]], z)[0]
        b.lathe(0, y, z - .0045, [(.017, 0), (.0245, .0015), (.0245, .0075), (.017, .009)], CU, n=18, axis="z")
    rows = []
    for i in range(9):
        z = .132 + .107 * i / 8
        y, a = ease([(s[2], s[1], s[3]) for s in ARM[5:9]], z)
        k = 1.13 + .06 * sin(PI * i / 8)
        rows.append([(a * k * (1 + .05 * (j % 2)) * cos(2 * PI * j / 20), y + a * k * (1 + .05 * (j % 2)) * sin(2 * PI * j / 20), z) for j in range(20)])
    skin(b, rows, CHINA, 25)
    # grip: porcelain in soft rings like a bell pull, a copper foot
    G = [(-.034, -.0115, .0185, .0265), (-.055, -.0155, .0195, .0275), (-.08, -.021, .0185, .0265), (-.104, -.0265, .0185, .0275), (-.118, -.03, .0165, .025)]
    rows = []
    for i in range(15):
        y = .034 + .084 * i / 14
        z, w, d = ease([(-q[0], *q[1:]) for q in G], y)
        k = 1 + .06 * (-1) ** i
        rows.append([(u, -y, z + v) for u, v in oval(w * k, d * k, 12, 2.3)])
    skin(b, rows, CHINA, 60)
    grip(b, [(-.114, -.0295, .0195, .0295), (-.12, -.031, .0205, .0305), (-.127, -.0325, .0195, .029), (-.131, -.034, .013, .021)], CU, step=1)
    grip(b, [(-.0305, -.0108, .0185, .027), (-.033, -.0112, .0205, .029), (-.037, -.0122, .0205, .029), (-.0395, -.0127, .0185, .027)], CU, step=1)
    trigger(b, z=.026, y=-.016, mat=CU, guard=None)
    # cloth cable from the foot of the grip to the arm, which guards the trigger as well
    P = curve([(0, -.122, -.012), (0, -.125, .022), (0, -.106, .062), (0, -.07, .077), (0, -.04, .082), (0, -.018, .092)], 6)
    twist(b, P, .0031, .0037, (CLOTH_A, CLOTH_B), 9)
    b.lathe(0, -.034, .083, [(.006, 0), (.0095, .002), (.0095, .012), (.0125, .016)], CU, n=12)
    # maker's plate with a small sun, one on each side of the hub
    for s in (-1, 1):
        boss(b, s * .0195, .009, -.022, [(.0145, 0), (.0145, .003), (.012, .0046), (0, .0046)], CU, s=s, n=20)
        boss(b, s * .024, .009, -.022, [(.0048, 0), (.0042, .0012), (0, .0014)], HOT, s=s, n=10)
        for i in range(8):
            a = 2 * PI * i / 8
            b.rod((s * .0244, .009 + .0062 * sin(a), -.022 + .0062 * cos(a)), (s * .0244, .009 + .0098 * sin(a), -.022 + .0098 * cos(a)), .0009, MINT_D, 4)
        boss(b, s * .0385, DY, .407, [(.007, 0), (.007, .0045), (.0045, .006), (0, .006)], CU, s=s, n=12)
    # coil: burning wire wound on a fluted fire-clay cone. It turns as the wire runs off
    w = g.part("coil", (0, DY, -.055), dict(kind="spin", axis="z", idle=.12, fire=3.5))
    w.lathe(0, 0, 0, [(.0, -.001), (.04, 0), (.044, .004), (.044, .012), (.036, .017), (.0165, .175), (.021, .179), (.021, .188), (.013, .194), (.006, .208), (0, .209)], CHINA, n=18, axis="z", soft=40)
    helix(w, 0, .0047, .024, .17, 9, HOT, per=14, n=4, rk=lambda t: .0375 - .0185 * t)
    # the knob that winds it on
    crank(g, "winder", (.0215, .0, .085), .034, CU, CHINA)
    # loose: a china post with a burning tip, on three copper feet
    p = g.loose("x_peg")
    p.lathe(0, 0, 0, [(.0, .03), (.05, .03), (.055, .05), (.035, .075), (.032, .13), (.062, .14), (.062, .165), (.03, .18), (.03, .23), (.055, .24), (.055, .265), (.027, .28), (.027, .34), (.046, .35), (.046, .375), (.02, .39), (.018, .42)], CHINA, n=12)
    p.lathe(0, .415, 0, [(.024, 0), (.024, .02), (.012, .03)], CU, n=10)
    p.lathe(0, .44, 0, [(.013, 0), (.02, .035), (.014, .075), (0, .1)], HOT, n=8)
    p.torus(0, .305, 0, .034, .011, HOTTER, n=10, k=4)
    for i in range(3):
        a = 2 * PI * i / 3
        p.tube(curve([(.035 * cos(a), .05, .035 * sin(a)), (.09 * cos(a), .055, .09 * sin(a)), (.13 * cos(a), .0, .13 * sin(a))], 3), .012, CU, n=5)


# ================================================================ Cheese Cutter: a board gun with a cheese for a reel and a wire bow that chops
OLIVE = M("b98a4e", .6, 0, vary=.22, scale=13, streak=.35, edge="e6c48c")
OLIVE_D = M("7d5528", .45, 0, vary=.25, scale=13, streak=.35, edge="b98a4e")
MARBLE = M("e9e8e3", .45, 0, vary=.05, scale=9, edge="ffffff")
VEIN = M("a9adb2", .25, 0, wear=0)
CHEESE = M("ffc72e", .75, 0, glow=.16, ao=.3, vary=.05, edge="ffe27e")
CHEESE_H = M("c97f12", .8, 0, ao=.3, vary=.05, wear=0)
WAX = M("c5222e", .28, 0, edge="f0626a", vary=.03)
CHROME = M("cfd6d9", .22, .55, edge="ffffff")
PEWTER = M("8f979b", .38, .5, edge="dfe6e8")
GLINT = Mat("e8f6fb", .2, glow=.5, wear=0, dirt=0, vary=0, ao=0)
DOME = Mat("8fb3b8", .1, .05, glow=.1, wear=0, dirt=0, vary=.03, ao=.25)
FELT = M("3f7a4d", .95, 0, vary=.1)
KZ, KY, KR = .035, .058, .094  # middle, foot and size of the glass


def round_box(z0, z1, w0, w1, r, n=5):
    """An outline seen from above with round corners, wider at one end, (x, z)"""
    o = []
    for (x, z), a in (((w1 - r, z1 - r), 0), ((-w1 + r, z1 - r), 90), ((-w0 + r, z0 + r), 180), ((w0 - r, z0 + r), 270)):
        for i in range(n + 1):
            q = math.radians(a + 90 * i / n)
            o.append((x + r * cos(q), z + r * sin(q)))
    return o


@fused("crossbow+wiregun", muzzle=[0, .062, .35], L=dict(p=[0, -.012, .17]), item=["spool", .17], mag=[.02, .1, KZ], off=[.16, .06, .0], act=[.118, .034, .155], turn=.034,
       junk=[[.06, .062, .19], [-.06, .062, .19], [0, .062, -.13]],
       flash=dict(kind="none", col="#ffffff", size=.2), line="#e8f0f2",
       fx=[dict(kind="glow", at=[0, .16, .36], when="fire", col="#f4fbff", n=1)])
def cheese_cutter(g):
    b = g.body
    # the board: olive wood, a paddle with a hole to hang it by, the edge rounded over
    half = line([(.0, -.262), (.02, -.257), (.03, -.236), (.026, -.205), (.022, -.17), (.03, -.135), (.062, -.108), (.088, -.075), (.0975, -.02), (.0985, .06), (.094, .15), (.08, .235), (.056, .288), (.03, .31), (0, .314)], 2)
    out = half + [(-x, z) for x, z in half[-2:0:-1]]
    cut(b, OLIVE, lambda t: t.prism(out, .024, OLIVE, y=.03, axis="y", bev=.005, seg=2), lambda t: t.cyl(0, .0, -.226, .0115, .1, OLIVE, n=16), bev=.0015)
    b.torus(0, .042, -.226, .0118, .0018, OLIVE_D, n=16, k=4)
    # the handle of the paddle droops to the shoulder like a stock
    bend(b, lambda p: (p.x, p.y - 2.6 * max(0, -.095 - p.z) ** 2, p.z), 2)
    # marble let into the board, with a few gray veins and a groove for the wire
    slab = round_box(-.085, .262, .084, .058, .03)
    b.prism(slab, .0055, MARBLE, y=.0525, axis="y", bev=.0018)
    for P in ([(-.08, .13), (-.05, .15), (-.035, .143), (-.012, .17), (-.012, .19)], [(-.035, .143), (-.02, .125)], [(.012, .235), (.03, .215), (.034, .19), (.055, .175), (.072, .15)], [(.034, .19), (.02, .17)]):
        b.tube([(x, .0578, z) for x, z in P], .0009, VEIN, n=3)
    b.box(0, .0575, .195, .0075, .0012, .13, OLIVE_D, bev=0)
    # keel under the board: a rounded rail of dark olive, cut in at the fingers; the grip grows out of it
    def keel(t):
        loft(t, [(0, .024, -.095, .017, .008), (0, .017, -.06, .021, .017), (0, .012, .0, .0215, .022), (0, .012, .07, .02, .021), (0, .009, .12, .021, .021), (0, .006, .17, .0225, .0225), (0, .01, .225, .02, .02), (0, .02, .275, .015, .01)], OLIVE_D, n=16)
        t.box(0, .018, .09, .05, .016, .33, OLIVE_D, bev=.006)
        grip(t, [(.01, -.004, .022, .036), (-.018, -.008, .0175, .0275), (-.032, -.011, .0165, .025)], OLIVE_D)
    cast(b, OLIVE_D, keel, voxel=.0042, smooth=6, tris=800)
    # grip: the handle of a cheese knife, two scales on a steel tang with three rivets and a hooked heel
    H = [(-.028, -.0095, .0165, .0245), (-.05, -.0135, .018, .0265), (-.075, -.0175, .0175, .0255), (-.098, -.0225, .0185, .0275), (-.117, -.031, .0185, .031), (-.126, -.038, .015, .027)]
    grip(b, H, OLIVE_D, n=14, p=2.7, step=3)
    side_loft(b, [(z, y) for y, z, _, _ in H], oval(.0026, .0001, 4), CHROME)
    P = [(-q[0], q[1], q[3]) for q in H]
    fr, bk = [], []
    for i in range(11):
        y = .024 + .104 * i / 10
        z, d = ease(P, y)
        fr.append((z + d + .0016, -y))
        bk.append((z - d - .0016, -y))
    b.prism((fr + bk[::-1])[::-1], .0052, CHROME, axis="x", bev=.0008)
    for y, z in ((-.045, -.0125), (-.071, -.017), (-.099, -.0235)):
        for s in (-1, 1):
            boss(b, s * .0165, y, z, [(.0046, 0), (.0046, .0022), (.003, .003), (0, .0031)], CHROME, s=s, n=8)
    for s in (-1, 1):
        boss(b, s * .0172, -.014, -.0085, [(.0001, 0), (.0001, .0005)], CHROME, s=s, n=6)
    trigger(b, z=.036, y=-.004, mat=CHROME, guard=CHROME, z1=.098, low=-.052)
    # brass sill the glass stands on, and the arch the wire leaves by
    b.lathe(0, KY - .0005, KZ, [(KR - .004, 0), (KR + .0035, 0), (KR + .0035, .004), (KR + .001, .0055), (KR - .004, .0055)], CHROME, n=30)
    # nose of the board: an eye of steel in a red wax collar
    b.lathe(0, .062, .286, [(0, 0), (.0135, .001), (.0155, .006), (.0155, .016), (.012, .022)], WAX, n=18, axis="z")
    b.lathe(0, .062, .306, [(.0115, 0), (.0115, .026), (.0145, .03), (.0135, .038), (.0065, .038), (.006, .028), (0, .027)], CHROME, n=18, axis="z")
    b.box(0, .05, .297, .022, .012, .026, OLIVE, bev=.004)
    b.tube(curve([(0, .078, KZ + .055), (0, .068, KZ + .095), (0, .062, .17), (0, .062, .3)], 5), .0016, CHROME, n=4)
    # green felt under the board, so that nothing is heard
    for s in (-1, 1):
        for z in (-.055, .2):
            b.cyl(s * .06, .0265, z, .012, .005, FELT, n=9)

    # the cheese: the reel. Red wax above and below, wire wound in the waist, a slice already gone
    w = g.part("cheese", (0, KY + .003, KZ), dict(kind="spin", axis="y", idle=0, fire=1.6))
    A0, A1, NA = math.radians(28), math.radians(332), 26
    ang = [A0 + (A1 - A0) * i / NA for i in range(NA + 1)]
    pt = lambda r, y, a: (r * sin(a), y, r * cos(a))
    SEC = [(.0, 0), (.066, 0), (.0725, .004), (.0725, .009), (.0665, .012), (.0665, .03), (.0735, .034), (.0745, .053), (.069, .0595), (0, .0595)]
    def band(i0, i1, mat):
        q = SEC[i0:i1 + 1]
        k = len(q)
        v = [pt(r, y, a) for a in ang for r, y in q]
        w.faces(v, [(i * k + j, i * k + k + j, i * k + k + j + 1, i * k + j + 1) for i in range(NA) for j in range(k - 1)], mat, soft=40)
    band(0, 4, WAX); band(5, 9, CHEESE); band(4, 5, CHEESE)
    for a, fl in ((A0, 1), (A1, -1)):
        v = [pt(r, y, a) for r, y in SEC]
        w.faces(v, [tuple(range(len(v)))[::fl]], CHEESE)
    for a, y, q in ((.7, .046, .0065), (1.15, .042, .0045), (1.75, .047, .0075), (2.3, .041, .004), (2.75, .047, .006), (3.4, .044, .0075), (3.95, .048, .004), (4.4, .043, .0065), (4.95, .047, .005), (5.45, .042, .007)):
        c = Vector(pt(.0739, y, a))
        with aim(w, c, c + Vector((sin(a), 0, cos(a)))):
            w.lathe(0, 0, 0, [(q, 0), (q * .85, .0005), (0, .0007)], CHEESE_H, n=7)
    for i in range(4):  # wire
        w.tube([pt(.0685, .0145 + i * .0042, a) for a in ang[::2]], .0021, CHROME, n=3)
    # a round of yellow shows where the wax was scraped away on top
    v = [pt(r, .0602, a) for a in ang for r in (0.002, .054)]
    w.faces(v, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2)[::1] for i in range(NA)], CHEESE)
    for x, z, r in ((-.02, -.03, .009), (.022, -.034, .0055), (-.041, .006, .0062), (.036, -.006, .008), (-.01, -.006, .0045), (.008, -.047, .004), (-.031, -.018, .0035)):
        w.lathe(x, .0604, z, [(r, 0), (r * .8, .0004), (0, .0006)], CHEESE_H, n=9)
    for a, fl in ((A0, 1), (A1, -1)):
        d = Vector((sin(a), 0, cos(a)))
        nn = Vector((cos(a), 0, -sin(a))) * (-fl)
        for r, y, q in ((.022, .034, .009), (.043, .022, .0068), (.05, .043, .0048), (.032, .012, .004)):
            c = d * r + Vector((0, y, 0))
            with aim(w, c, c + nn):
                w.lathe(0, 0, 0, [(q, 0), (q * .85, .0005), (0, .0007)], CHEESE_H, n=8)

    # the glass: only its far side is drawn, so the cheese shows; it lifts at the back for a new one
    d = g.part("glass", (0, KY + .005, KZ - KR), dict(kind="open", axis="x", angle=-1.05, when="reload"))
    HGT = .088
    prof = [(KR * .985, 0), (KR, .008), (KR, HGT * .4)] + [(KR * cos(e), HGT * .4 + KR * .78 * sin(e)) for e in [PI / 2 * i / 6 for i in range(1, 6)]] + [(0, HGT * .4 + KR * .78)]
    d.lathe(0, 0, KR, [(r, y) for r, y in prof][::-1], DOME, n=28, soft=80)
    d.lathe(0, 0, KR, [(KR - .0025, 0), (KR + .0018, 0), (KR + .0022, .003), (KR + .0014, .006), (KR - .002, .006)], GLINT, n=28)
    top = HGT * .4 + KR * .78
    on = lambda a, e, k=1.008: Vector((KR * k * cos(e) * cos(a), HGT * .4 + KR * .78 * k * sin(e), KR + KR * k * cos(e) * sin(a)))
    for s in (1, -1):
        d.tube([on((0 if s > 0 else PI) + s * (.95 - .75 * i / 8), .62 - .1 * sin(PI * i / 8)) for i in range(9)], .0021, GLINT, n=4)
        d.tube([on((0 if s > 0 else PI) + s * (.45 - .22 * i / 3), .36) for i in range(4)], .0015, GLINT, n=4)
        # hoop of steel over the glass that holds the knob
        d.tube([on(PI / 2 * s, e, 1.012) for e in [PI / 2 * i / 9 for i in range(10)]], .003, CHROME, n=5)
        d.rod(on(PI / 2 * s, 0, 1.012), (0, .002, KR + s * KR * 1.012), .003, CHROME, 5)
    d.rod((-.02, .0, -.001), (.02, .0, -.001), .0045, CHROME, 10)
    # knob: a pewter mouse on a button, tail curled round it
    d.lathe(0, top - .002, KR, [(0, 0), (.0135, .001), (.0125, .004), (.007, .007), (.009, .0105), (0, .012)], CHROME, n=16)
    ym = top + .009
    d.lathe(0, ym + .0085, KR - .014, [(0, 0), (.0085, .003), (.0115, .0095), (.0105, .018), (.0068, .0275), (.0032, .034), (0, .036)], PEWTER, n=12, axis="z", soft=80)
    for s in (-1, 1):
        d.ball(s * .0068, ym + .0185, KR + .007, .0058, PEWTER, sub=1, s=(1, 1, .35))
        d.ball(s * .0046, ym + .0115, KR + .0155, .0012, INK, sub=1)
    d.ball(0, ym + .0082, KR + .022, .0016, WAX, sub=1)
    d.tube(curve([(0, ym + .006, KR - .012), (.004, ym + .003, KR - .02), (.013, ym + .002, KR - .013), (.0135, ym + .003, KR + .0)], 4), .0013, PEWTER, n=4)

    # the bow: a steel fork with one taut wire, standing up; a shot brings it down through whatever is there
    UPA = 1.0
    f = g.part("bow", (0, .064, .225), dict(kind="swing", axis="x", angle=.66, time=.32))
    q = lambda x, y, z: tuple(RX(-UPA) @ Vector((x, y, z)))
    side = RX(-UPA) @ Vector((0, 1, 0))
    for s in (-1, 1):
        P = [q(*p) for p in curve([(s * .02, 0, .006), (s * .062, 0, .012), (s * .102, 0, .045), (s * .112, 0, .095), (s * .1, 0, .145), (s * .108, 0, .185), (s * .124, 0, .2)], 3)]
        strap(f, P, lambda t: .019 - .008 * t, lambda t: .012 - .0045 * t, CHROME, side=side, k=8)
        e = Vector(q(s * .1125, 0, .1835))
        with aim(f, e - Vector((s * .012, 0, 0)), e + Vector((s * .012, 0, 0))):
            f.lathe(0, 0, 0, [(0, -.0015), (.0055, -.001), (.007, .004), (.007, .02), (.0095, .022), (.0095, .028), (.006, .031), (0, .031)], WAX, n=10)
        # ears that hold the fork on the board
        strap(b, [(s * .031, .052, .225), (s * .031, .066, .225), (s * .031, .0725, .225)], .02, .006, CHROME, side=Z, k=8)
        boss(b, s * .033, .064, .225, [(.0075, 0), (.0075, .004), (.005, .006), (0, .006)], CHROME, s=s, n=14)
    f.cyl(-.03, 0, 0, .0085, .06, CHROME, n=14, axis="x")
    f.rod(q(-.112, 0, .1835), q(.112, 0, .1835), .0017, GLINT, 5)
    # wooden toggle by which the wire is drawn tight
    t0 = q(0, 0, .016)
    with aim(f, t0, q(0, 0, .09)):
        f.lathe(0, 0, 0, [(.008, 0), (.0095, .004), (.0085, .01), (.0125, .025), (.014, .042), (.0115, .058), (.0085, .064), (.011, .07), (.0085, .076), (0, .078)], OLIVE, n=14)
    crank(g, "winder", (.098, .034, .155), .034, CHROME, OLIVE)
    # loose: a flag on a stick, planted in a lump of cheese
    p = g.loose("x_peg")
    p.cyl(0, .0, 0, .013, .56, OLIVE, n=6, r2=.011)
    p.ball(0, .56, 0, .02, OLIVE, sub=1)
    p.prism([(-.12, -.09), (.13, 0), (-.12, .09)][::1], .11, CHEESE, y=0, axis="y", bev=.012)
    for x, z, r in ((-.06, .03, .022), (.02, -.01, .016), (-.07, -.04, .013)):
        p.lathe(x, .1095, z, [(r, 0), (r * .8, .002), (0, .003)], CHEESE_H, n=8)
    p.box(-.124, .0, 0, .014, .115, .186, WAX, bev=.004)
    fl = [(0, .39), (.09, .4), (.17, .385), (.14, .45), (.18, .52), (.09, .53), (0, .525)]
    p.prism(fl, .008, WAX, z=0, axis="z", bev=0)
    p.torus(0, .3, 0, .018, .007, CHROME, n=8, k=4)


# ================================================================ Black Ice: a black streamliner whose reel is a frozen puddle
JET = M("192236", .24, .3, edge="6f93b4", wear=.12, vary=.02)
JET_S = M("0c1018", .4, .1, wear=0, vary=.02)
ICE_D = Mat("1b3340", .08, .15, wear=0, dirt=0, vary=.12, scale=9, glow=.05)
ICE_R = Mat("7fb9cf", .15, 0, glow=.22, wear=0, dirt=0, vary=.08)
FROST = M("e6f3f8", .45, .1, wear=0, vary=.04, glow=.16)
PANE = Mat("4f9bb8", .12, .1, glow=.16, wear=0, dirt=0, vary=.1, scale=12)
COLD = Mat("9fe6ff", .3, glow=1., wear=0, dirt=0, vary=0, ao=0)
SILVER = M("d3dbe0", .2, .55, edge="ffffff")
CRACK = Mat("cfeaf4", .4, glow=.4, wear=0, dirt=0, vary=0, ao=0)
#          z     top   belly  half  belt
TEAR = [(-.33, -.036, -.041, .0015, -.0385), (-.28, -.002, -.026, .013, -.014), (-.21, .046, -.008, .031, .017), (-.13, .096, .003, .046, .044), (-.05, .14, .006, .056, .058), (.02, .157, .007, .0615, .063), (.08, .15, .007, .0625, .063), (.14, .122, .007, .061, .061), (.21, .11, .008, .0585, .06), (.29, .105, .012, .054, .061), (.355, .096, .023, .044, .061), (.39, .084, .039, .028, .0615), (.402, .076, .047, .018, .0615)]
PUD = .092  # how high the puddle lies


def tear(z, a, k=1.):
    """A point of the black body: a goes round it, 0 is the left side, a quarter is the top. k: how far out"""
    t, l, w, c = ease(TEAR, z)
    s, q = sin(a), cos(a)
    p = 2 / 2.15
    h = t - c if s > 0 else c - l
    return Vector((k * w * math.copysign(abs(q) ** p, q), c + k * h * math.copysign(abs(s) ** p, s), z))


def fern(m, path, up, size, mat, n=9):
    """A feather of frost along a path: a stem and leaves that shorten to its tip. up(i): the way it faces"""
    P = [Vector(p) for p in path]
    N = len(P) - 1
    m.tube(P, .0017, mat, n=3, r2=.0004)
    for i in range(1, n + 1):
        t = .12 + .86 * i / (n + 1)
        j = min(N - 1, int(t * N))
        p = P[j].lerp(P[j + 1], t * N - j)
        d = (P[j + 1] - P[j]).normalized()
        u = Vector(up(p)).normalized()
        s = d.cross(u).normalized()
        L = size * (1 - t) ** .7 * (.75 + .35 * (i % 2)) + .003
        for q in (-1, 1):
            e = (d * .75 + s * q).normalized()
            f = u.cross(e).normalized()
            a, b = p, p + e * L + u * L * .12
            w = L * .15
            c = p + e * L * .42
            solid(m, [a, c + f * w, b, c - f * w, c + u * w * .7], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)], mat, 20)


@fused("icebox+wiregun", muzzle=[0, .0615, .43], L=dict(p=[0, -.004, .17]), item=["spool", .16], mag=[.02, .15, .03], off=[.17, .05, .0], act=[.085, .045, .075], turn=.034,
       junk=[[.05, .05, .2], [-.05, .05, .2], [0, .06, -.21]],
       flash=dict(kind="ring", col="#bfefff", size=.3), line="#8fdcff",
       fx=[dict(kind="frost", at=[0, .0615, .43], when="always", col="#dff6ff", n=2), dict(kind="frost", at=[0, .0615, .45], when="fire", col="#e8faff", n=7), dict(kind="glow", at=[0, PUD, .04], when="fire", col="#8fdcff", n=3)])
def black_ice(g):
    b = g.body
    # the drop: one unbroken skin, blunt ahead, drawn out behind into nothing
    zs = [-.33, -.312, -.29, -.262, -.23, -.19, -.15, -.11, -.07, -.03, .01, .04, .064, .084, .104, .124, .144, .17, .21, .25, .29, .32, .345, .365, .38, .392, .402]
    K = 26
    skin(b, [[tear(z, 2 * PI * i / K) for i in range(K)] for z in zs], JET, 80)
    # grip: a fin that runs out of the belly
    grip(b, [(.034, .012, .03, .098), (.012, .003, .025, .064), (-.006, -.0045, .0205, .0385), (-.026, -.0095, .0178, .0285), (-.055, -.0165, .0172, .0265), (-.085, -.0245, .0168, .026), (-.112, -.035, .015, .0265), (-.124, -.043, .0095, .022)], JET, n=18, p=2.15, step=4)
    # a hair of silver round the foot of the grip and down its back
    P = [(-.112, -.035, .0152, .0268), (-.116, -.0385, .0152, .0268)]
    grip(b, P, SILVER, n=18, p=2.15, step=1)
    side_loft(b, line([(.03, .006), (.026, -.008), (.0265, -.021), (.034, -.034)], 4), oval(.0036, .0034, 6), SILVER)
    # guard: one thin line from belly to fin
    side_loft(b, line([(.096, .012), (.092, -.012), (.073, -.037), (.043, -.05), (.004, -.053)], 4), oval(.005, .0026, 8), JET, size=lambda t: (1 + .6 * (1 - t) ** 3, 1 + 1.2 * (1 - t) ** 3))
    # the line of light, set in a groove along the belt
    for s in (-1, 1):
        zz = [-.235 + .56 * i / 26 for i in range(27)]
        A = lambda z: (-.32 if s > 0 else PI + .32)
        strap(b, [tear(z, A(z), 1.004) for z in zz], .0085, .0025, JET_S, side=Y, k=6)
        b.tube([tear(z, A(z), 1.012) for z in zz], .0022, COLD, n=4)
        # glass of the cabin: a round-cornered light behind, one that runs to a point ahead of it, and half of the windscreen
        F = lambda z, a, k: tear(z, a if s > 0 else PI - a, k)
        for z0, z1, lo, hi in ((-.118, -.028, lambda t: .62, lambda t: .62 + .46 * sin(PI * (.12 + .4 * t)) ** .7), (-.018, .062, lambda t: .62, lambda t: 1.08 - .1 * t * t), (.082, .142, lambda t: .66 + .1 * t, lambda t: 1.47)):
            n = 7
            zw = [z0 + (z1 - z0) * i / (n - 1) for i in range(n)]
            row = lambda t: [F(z, lo(i / (n - 1)) * (1 - t) + hi(i / (n - 1)) * t, 1.018) for i, z in enumerate(zw)]
            R5 = [row(j / 4) for j in range(5)]
            lw, up = R5[0], R5[4]
            fs = [q for o in range(0, 4 * n, n) for q in [(o + i, o + i + 1, o + n + i + 1, o + n + i) for i in range(n - 1)]]
            b.faces([q for w_ in R5 for q in w_], [f[::-1] if s > 0 else f for f in fs], PANE, soft=80)
            b.tube(lw + up[::-1], .0016, SILVER, n=4, closed=True)
    # a fin down the back, thin as a blade, its edge in silver
    zf = [.0 - .3 * i / 14 for i in range(15)]
    top = [tear(z, PI / 2, 1.) + Vector((0, .044 * sin(PI * min(1, (i / 14) ** .8)) ** .85 * (1 - .25 * i / 14), -.012 * sin(PI * i / 14))) for i, z in enumerate(zf)]
    vs, fs = [], []
    for z, q in zip(zf, top):
        q0 = tear(z, PI / 2, .97)
        h = max(.0005, q.y - q0.y)
        vs += [(-.0065, q0.y, z), (-.0022, q0.y + h * .4, q.z * .4 + z * .6), (-.0012, q.y, q.z), (.0012, q.y, q.z), (.0022, q0.y + h * .4, q.z * .4 + z * .6), (.0065, q0.y, z)]
    for i in range(14):
        fs += [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for j in range(6)]
    solid(b, vs, fs + [tuple(range(6)), tuple(range(84, 90))], JET, 60)
    strap(b, top, .0042, .003, SILVER, side=X, k=6)
    # mouth: silver lip, dark throat
    b.lathe(0, .0615, .393, [(.0175, 0), (.0205, .004), (.0205, .012), (.017, .03), (.0145, .037), (.0105, .036), (.009, .02), (0, .018)], SILVER, n=20, axis="z")
    b.lathe(0, .0615, .4105, [(.0092, 0), (0, .001)], HOLE, n=10, axis="z")
    # frost grows back from the mouth over the black
    r0 = 0
    for a, z1, sz, bend_ in ((PI / 2, .205, .03, .12), (PI / 2 + .75, .27, .023, .3), (PI / 2 - .8, .255, .025, -.28), (.05, .285, .02, -.2), (PI - .02, .275, .021, .22), (-.95, .3, .017, -.3), (PI + .95, .3, .017, .3)):
        path = [tear(.398 - (.398 - z1) * i / 8, a + bend_ * (i / 8) ** 1.5, 1.012) for i in range(9)]
        fern(b, path, lambda p: (p.x, p.y - .06, 0), sz, FROST, n=9)

    # the puddle: clear dark ice with the wire frozen into it. It turns as the wire is drawn out
    w = g.part("puddle", (0, PUD, .03), dict(kind="spin", axis="y", idle=.03, fire=1.5))
    N = 44
    R = lambda a: .148 + .012 * sin(2 * a + .6) + .008 * sin(3 * a + 2) + .004 * sin(5 * a)
    ring_ = lambda k, y: [((R(2 * PI * i / N) - k) * sin(2 * PI * i / N), y, (R(2 * PI * i / N) - k) * cos(2 * PI * i / N)) for i in range(N)]
    mid = lambda q, y: [(q * R(2 * PI * i / N) * sin(2 * PI * i / N), y, q * R(2 * PI * i / N) * cos(2 * PI * i / N)) for i in range(N)]
    skin(w, [mid(.3, -.0045), mid(.93, -.0045), ring_(.002, -.003)], ICE_D, 60, caps=False)
    skin(w, [ring_(.002, -.003), ring_(0, 0), ring_(.003, .0032)], ICE_R, 60, caps=False)
    skin(w, [ring_(.003, .0032), mid(.93, .0042), mid(.3, .0042)], ICE_D, 60, caps=False)
    for i in range(3):  # wire in the ice
        q = .58 + .13 * i
        w.tube(mid(q, .0044), .0013, COLD if i == 1 else CRACK, n=3, closed=True)
    # cracks
    for a, L in ((.5, .5), (2.3, .42), (3.9, .48), (5.2, .35)):
        P, r = [], .985
        for i in range(5):
            aa = a + .11 * (-1) ** i * (i > 0) + .04 * i
            P.append(((r * R(aa)) * sin(aa), .0046, (r * R(aa)) * cos(aa)))
            r -= L / 4
        w.tube(P, .0011, CRACK, n=3, r2=.0004)

    # window winder, as in a car door
    c = g.part("winder", (.0595, .045, .075), dict(kind="step", axis="x", angle=2 * PI, time=.45))
    c.lathe(0, 0, 0, [(0, -.004), (.0125, -.004), (.0125, .002), (.0085, .006), (0, .007)], SILVER, n=14, axis="x")
    strap(c, curve([(.004, 0, 0), (.009, -.016, -.004), (.0085, -.034, 0)], 4), lambda t: .011 - .004 * t, .005, SILVER, side=Z, k=8)
    c.lathe(.0085, -.034, 0, [(0, 0), (.0058, .001), (.005, .005), (.008, .013), (.006, .021), (0, .023)], JET, n=12, axis="x")

    # loose: a splinter of black ice standing in the ground
    p = g.loose("x_peg")
    for x, z, h, r, tx, tz, k in ((0, 0, .56, .075, .06, .03, 5), (.07, .03, .3, .05, .13, .02, 5), (-.06, .035, .22, .045, -.1, .05, 4), (.01, -.07, .2, .04, .02, -.09, 4)):
        base = [(x + r * cos(2 * PI * i / k + h), -.02, z + r * sin(2 * PI * i / k + h) * .8) for i in range(k)]
        mid_ = [(x + tx * .55 + r * .8 * cos(2 * PI * i / k + h), h * (.62 + .06 * (i % 2)), z + tz * .55 + r * .62 * sin(2 * PI * i / k + h)) for i in range(k)]
        vs = base + mid_ + [(x + tx, h, z + tz)]
        solid(p, vs, [tuple(range(k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [(k + i, k + (i + 1) % k, 2 * k) for i in range(k)], ICE_D, 10)
        for i in range(0, k, 2):
            p.tube([base[i], mid_[i], vs[-1]], .0055, COLD if h > .5 and i == 0 else ICE_R, n=3)
    p.torus(.042, .4, .02, .056, .008, SILVER, n=10, k=4)
    p.lathe(0, 0, 0, [(.13, 0), (.11, .02), (0, .03)], FROST, n=9)


# ================================================================ Egg Slicer: a harp of ten wires claps shut over an egg in a fluted cradle
ALU = M("bcc4c8", .4, .45, edge="ffffff", vary=.03)
ALU_D = M("7f8a90", .5, .4, edge="c6ccce")
SKY = M("5fb2de", .26, .03, edge="c9ecff", vary=.03)
SKY_D = M("2f7199", .4, .05, edge="8cc7e6")
SUN = M("ffc21f", .35, 0, edge="ffe88f", vary=.03)
WHITE = M("fbf8ef", .4, 0, wear=0, vary=.02, ao=.6)
YOLK = M("ffae17", .5, 0, wear=0, vary=.05, glow=.12)
STRING = Mat("eef6fa", .25, .3, glow=.35, wear=0, dirt=0, vary=0, ao=0)
SP = .0168  # from one wire to the next
EY, EZ, ER = .098, .072, .058  # the egg: how high, how far ahead, how thick


@fused("sawcaster+wiregun", muzzle=[0, .072, .445], L=dict(p=[0, -.02, .15]), item=["spool", .16], mag=[.02, .16, EZ], off=[.17, .08, .02], act=[.075, .055, .285], turn=.034,
       junk=[[.095, .035, .02], [-.095, .035, .02], [0, .03, -.075]],
       flash=dict(kind="none", col="#ffffff", size=.2), line="#fff2c0",
       fx=[dict(kind="glow", at=[0, EY, EZ], when="fire", col="#fff6d8", n=2), dict(kind="spark", at=[0, .072, .43], when="fire", col="#ffe9a0", n=3)])
def egg_slicer(g):
    b = g.body
    # cradle: an enameled dish, square with round corners, drawn in to the hand
    rows = []
    for y, x, z0, z1, rr in ((-.004, .03, .012, .15, .028), (.003, .052, -.006, .172, .036), (.018, .078, -.026, .192, .044), (.038, .0935, -.041, .206, .046), (.058, .099, -.047, .212, .046), (.064, .099, -.047, .212, .046)):
        rows.append([(u, y, w) for u, w in round_box(z0, z1, x, x, rr, 5)])
    skin(b, rows, SKY, 60)
    b.tube([(u * 1.005, .066, .0825 + (w - .0825) * 1.005) for u, w in round_box(-.047, .212, .099, .099, .046, 5)], .0055, ALU, n=6, closed=True)
    # a band of yellow round it, and the maker's hen's egg on each side
    b.tube([(u, .05, w) for u, w in round_box(-.0465, .2115, .0985, .0985, .046, 5)], .0022, SUN, n=4, closed=True)
    # flutes: eleven aluminum combs, hollowed to the shape of the egg; the wires fall between them
    for i in range(11):
        x = (i - 5) * SP
        k = math.sqrt(max(0, 1 - (x / .125) ** 2))
        r = (ER + .002) * k
        top = []
        for j in range(15):
            z = -.034 + .233 * j / 14
            d = 1 - ((z - EZ) / r) ** 2
            y = .0725 if d <= 0 else min(.0725, EY - r * math.sqrt(d))
            top.append((z, y))
        e = .01 if abs(i - 5) == 5 else 0
        lo = .03 if abs(i - 5) < 4 else .056
        pr = [(-.032 + e, lo)] + [(max(-.034 + e, min(.199 - e, z)), y - (.008 if j in (0, 14) else 0)) for j, (z, y) in enumerate(top)] + [(.197 - e, lo)]
        b.prism(pr[::-1], .0098, ALU, x=x, axis="x", bev=0)
    # one limb of blue enamel: from the grip under the dish, round the wheel and up to the spout
    def limb_(t):
        limb(t, [(0, .012, -.035, .02, .012), (0, .0, .0, .0225, .018), (0, -.006, .07, .0215, .0165), (0, -.007, .15, .0205, .0155), (0, -.013, .21, .0175, .0145), (0, -.0285, .262, .0165, .0125), (0, -.021, .318, .0165, .0125), (0, .014, .352, .0165, .013), (0, .05, .366, .017, .015)], SKY)
        t.lathe(0, .072, .345, [(0, 0), (.019, .002), (.024, .008), (.024, .03), (.02, .036), (0, .036)], SKY, n=20, axis="z")
        grip(t, [(.01, .002, .02, .034), (-.014, -.004, .0185, .029), (-.03, -.008, .0172, .026)], SKY)
    cast(b, SKY, limb_, voxel=.0042, smooth=6, tris=1150)
    # grip: aluminum, ribbed across like the cradle, swelling to a yolk-yellow foot
    H = [(.028, -.0075, .0172, .0258), (.05, -.013, .0182, .0272), (.075, -.0195, .0176, .0262), (.1, -.027, .0186, .0275), (.112, -.031, .0186, .0275)]
    rows = []
    for i in range(19):
        y = .028 + .084 * i / 18
        z, w, d = ease(H, y)
        k = 1.05 if i % 2 else .97
        rows.append([(u, -y, z + v) for u, v in oval(w * k, d * k, 12, 2.5)])
    skin(b, rows, ALU, 30)
    grip(b, [(-.109, -.03, .0195, .0285), (-.115, -.032, .0215, .031), (-.123, -.0345, .0205, .0295), (-.13, -.0365, .0135, .02)], SUN, n=16, p=2.3, step=2)
    trigger(b, z=.032, y=-.012, mat=SUN, guard=ALU, z1=.092, low=-.058)
    # hinge: two ears behind the dish, a pin, and a spring wound on it at each side
    HY, HZ = .088, -.06
    for s in (-1, 1):
        strap(b, [(s * .06, .035, -.041), (s * .06, .06, -.056), (s * .06, HY, HZ), (s * .06, HY + .009, HZ)], .011, lambda t: .022 - .006 * t, ALU, side=X, k=8)
        boss(b, s * .0655, HY, HZ, [(.0085, 0), (.0085, .004), (.0055, .0065), (0, .0065)], SUN, s=s, n=12)
        b.tube([(s * (.018 + .034 * i / 35), HY + .0098 * sin(2 * PI * i / 7), HZ + .0098 * cos(2 * PI * i / 7)) for i in range(0, 36)] + [(s * .053, HY - .02, HZ + .012)], .0026, SUN, n=3)
    b.cyl(-.066, HY, HZ, .0048, .132, ALU_D, n=8, axis="x")
    # spout
    b.lathe(0, .072, .378, [(.0205, 0), (.0225, .003), (.0225, .008), (.0165, .011)], SUN, n=18, axis="z")
    b.lathe(0, .072, .386, [(.0165, 0), (.0135, .02), (.0095, .04), (.0085, .05), (.0105, .054), (.0105, .059), (.006, .059), (.0055, .045), (0, .044)], ALU, n=16, axis="z")
    b.lathe(0, .072, .34, [(.0, .001), (.008, .001), (.0095, .003), (.0095, .006)], ALU, n=12, axis="z")
    # fork that carries the wheel
    WY, WZ, WR = .05, .278, .062
    for s in (-1, 1):
        strap(b, curve([(s * .012, -.026, WZ + .004), (s * .03, -.014, WZ + .002), (s * .0335, .015, WZ), (s * .0335, WY + .008, WZ)], 3), lambda t: .02 - .006 * t, .006, ALU, side=Z, k=8)
        boss(b, s * .036, WY, WZ, [(.0095, 0), (.0095, .003), (.006, .006), (0, .006)], SUN, s=s, n=12)
    b.rod((0, WY + .034, WZ + .008), (0, .073, .345), .0017, STRING, 4)

    # the wheel: a yolk-yellow drum between two blades, wound with wire
    w = g.part("wheel", (0, WY, WZ), dict(kind="spin", axis="x", idle=0, fire=3))
    for s in (-1, 1):
        sawdisc(w, s * .0225, 0, 0, WR, 16, .0045, ALU, bite=.2)
        boss(w, s * .0247, 0, 0, [(.034, 0), (.032, .0018), (.016, .0022), (.014, .004), (0, .004)], SUN, s=s, n=20)
        for i in range(5):
            a = 2 * PI * i / 5
            boss(w, s * .0264, .024 * sin(a), .024 * cos(a), [(.0042, 0), (.0036, .0009), (0, .001)], SKY_D, s=s, n=6)
    w.lathe(-.021, 0, 0, [(.032, 0)] + [(.0335 + .0022 * (i % 2), .003 + .036 * i / 10) for i in range(11)] + [(.032, .042)], ALU_D, n=14, axis="x")

    # the egg, already in slices: white all round and the yolk at both ends
    e = g.part("egg", (0, EY, EZ), dict(kind="drop", by=[0, .11, .075]))
    R = lambda x: ER * math.sqrt(1 - (x / .125) ** 2)
    prof = [(0, -4.5 * SP), (.027, -4.5 * SP), (R(4.5 * SP) - .003, -4.5 * SP)]
    for i in range(9):
        x0, x1 = (i - 4.5) * SP, (i - 3.5) * SP
        prof += [(R(x0 + .0015), x0 + .0015), (R(x1 - .0015), x1 - .0015)]
        prof.append((R(x1) - (.005 if i < 8 else .003), x1))
    prof += [(.027, 4.5 * SP), (0, 4.5 * SP)]
    e.lathe(0, 0, 0, prof, WHITE, n=18, axis="x", soft=25)
    for s in (-1, 1):
        boss(e, s * 4.5 * SP, 0, 0, [(.0265, 0), (.0255, .0016), (.015, .0032), (0, .0036)], YOLK, s=s, n=18)

    # the harp: a frame of aluminum on the hinge, ten wires, a tab for the thumb. A shot claps it down
    UP = .92
    f = g.part("harp", (0, HY, HZ), dict(kind="swing", axis="x", angle=UP, time=.3))
    q = lambda x, y, z: tuple(RX(-UP) @ Vector((x, y, z)))
    side = RX(-UP) @ Vector((0, 1, 0))
    W0, Z1, CR = .093, .262, .05
    pts = [(-.048, 0, .0), (-.085, 0, .012), (-W0, 0, .045), (-W0, 0, .12), (-W0, 0, Z1 - CR)] + [(-W0 + CR - CR * cos(a), 0, Z1 - CR + CR * sin(a)) for a in (PI / 8, PI / 4, 3 * PI / 8, PI / 2)] + [(0, 0, Z1 + .003)]
    pts = pts + [(-x, y, z) for x, y, z in pts[-2::-1]]
    strap(f, [q(*p) for p in pts], .0145, .0115, ALU, side=side, k=8)
    f.cyl(-.0565, 0, 0, .0085, .113, ALU, n=12, axis="x")
    for i in range(10):
        x = (i - 4.5) * SP
        zz = Z1 if abs(x) < W0 - CR else Z1 - CR + math.sqrt(CR * CR - (abs(x) - W0 + CR) ** 2)
        z0 = .004 if abs(x) < .055 else .004 + (abs(x) - .055) * .45
        f.rod(q(x, 0, z0), q(x, 0, zz), .0013, STRING, 3)
        with aim(f, q(x, .006, zz), q(x, .012, zz)):
            f.lathe(0, 0, 0, [(.0042, 0), (.0042, .002), (.0026, .0034), (0, .0034)], SUN, n=6)
    strap(f, [q(*p) for p in curve([(0, .0, Z1), (0, .004, Z1 + .018), (0, .013, Z1 + .034)], 3)], lambda t: .03 + .01 * sin(PI * t), .0065, SUN, side=X, k=8)

    crank(g, "winder", (.0405, WY, WZ), .036, ALU, SKY, side=1)
    # loose: half an egg in a cup, on a stake
    p = g.loose("x_peg")
    p.lathe(0, 0, 0, [(0, -.02), (.09, 0), (.085, .02), (.035, .045), (.024, .09), (.03, .13), (.028, .2), (.05, .235), (.1, .28), (.122, .34), (.125, .385), (.112, .385), (.1, .37)], SKY, n=14)
    p.lathe(0, .36, 0, [(.108, 0), (.112, .06), (.104, .125), (.098, .13), (.062, .13)], WHITE, n=14)
    p.lathe(0, .487, 0, [(.064, 0), (.056, .016), (.03, .028), (0, .031)], YOLK, n=12)
    p.torus(0, .375, 0, .122, .009, SUN, n=14, k=4)
    p.torus(0, .125, 0, .032, .01, SUN, n=10, k=4)
    p.torus(0, .3, 0, .115, .008, ALU, n=12, k=4)


# ================================================================ Cobweb: a silver web held across two barrels by eight jointed stays, fed from a ball of thread
DUSK = M("5a4f78", .3, .2, edge="a79bc9", vary=.05)
DUSK_D = M("332c47", .42, .2, edge="7a6d9c")
PALE = M("cfd2dc", .28, .5, edge="ffffff", vary=.03)
PALE_D = M("8b8ca0", .4, .45, edge="d5d6e4")
SILK = Mat("eef0fb", .35, .2, glow=.42, wear=0, dirt=0, vary=0, ao=.2)
FLOSS = M("cdcfe4", .5, .1, edge="ffffff", vary=.08)
GARNET = Mat("a30f30", .12, .1, glow=.16, wear=0, dirt=0, vary=.04, ao=.3)
HUBY, HUBZ = .078, .325
#         angle from the left side, length of the spoke
SPOKES = [(72, .2), (108, .205), (145, .185), (186, .165), (240, .125), (300, .122), (354, .162), (35, .18)]


def web(i, k):
    """A point on a spoke of the web, k of the way out; the web leans back toward its rim. From the middle of the web"""
    a, L = SPOKES[i % 8]
    a, r = math.radians(a), L * k
    return Vector((r * cos(a), r * sin(a), -.06 * (r / .2) ** 1.5))


def bead(m, p, r, mat):
    """A drop hanging on a thread"""
    m.lathe(p[0], p[1] - r * 1.15, p[2], [(0, 0), (r * .75, r * .35), (r, r), (r * .6, r * 1.75), (0, r * 2.5)], mat, n=5, soft=80)


@fused("scattergun+wiregun", muzzle=[[.018, HUBY, .415], [-.018, HUBY, .415]], L=dict(p=[0, -.004, .165]), item=["spool", .15], mag=[.03, .15, -.01], off=[.16, .08, -.02], act=[.075, .02, .1], turn=.034,
       junk=[[.036, .05, .1], [-.036, .05, .1], [0, .1, .13]],
       flash=dict(kind="fan", col="#e8e6ff", size=.4), line="#e6e8ff",
       fx=[dict(kind="glow", at=[0, HUBY, .33], when="fire", col="#e4e2ff", n=3), dict(kind="spark", at=[0, HUBY, .41], when="fire", col="#f0f0ff", n=6), dict(kind="drip", at=[0, .0, .31], when="hot", col="#c01645", n=1)])
def cobweb(g):
    b = g.body
    BY, BZ, BR = .088, -.022, .078  # the ball of thread
    # frame in one pour: grip neck, belly under the ball, breech, fore end
    def frame(t):
        limb(t, [(0, .03, -.105, .02, .009), (0, .008, -.07, .023, .012), (0, .001, -.02, .0235, .0155), (0, .004, .04, .025, .021), (0, .016, .1, .025, .022), (0, .02, .16, .0245, .0205), (0, .03, .215, .022, .015), (0, .044, .25, .017, .008)], DUSK)
        t.lathe(0, HUBY, .046, [(0, 0), (.044, .002), (.047, .01), (.042, .026), (.036, .036), (.035, .05), (0, .051)], DUSK, n=24, axis="z")
        t.lathe(0, BY, -.118, [(0, 0), (.02, .001), (.043, .01), (.057, .024), (.061, .032), (.045, .034), (0, .034)], DUSK, n=24, axis="z")
        limb(t, [(0, .094, -.112, .017, .008), (0, .06, -.119, .019, .01), (0, .03, -.106, .021, .011)], DUSK)
        t.box(0, .046, .075, .05, .05, .06, DUSK, bev=.01)
        grip(t, [(.012, -.004, .0215, .036), (-.012, -.007, .0185, .029), (-.03, -.012, .0165, .0255)], DUSK)
        grip(t, [(-.098, -.036, .016, .025), (-.112, -.045, .021, .031), (-.127, -.054, .021, .03), (-.138, -.058, .012, .018)], DUSK)
    cast(b, DUSK, frame, voxel=.0042, smooth=6, tris=1290)
    # the grip is bound in silver thread between the neck and the round heel
    H = [(.026, -.0105, .0172, .0268), (.045, -.0155, .0178, .0272), (.065, -.0215, .0174, .0262), (.085, -.029, .0165, .025), (.103, -.0395, .0172, .0258)]
    rows = []
    for i in range(19):
        y = .026 + .077 * i / 18
        z, w, d = ease(H, y)
        k = 1.045 if i % 2 else .965
        rows.append([(u, -y, z + v) for u, v in oval(w * k, d * k, 11, 2.2)])
    skin(b, rows, FLOSS, 30)
    trigger(b, z=.034, y=-.01, mat=PALE, guard=None)
    side_loft(b, line([(.104, .004), (.102, -.022), (.078, -.046), (.048, -.05), (.026, -.04), (.0145, -.046)], 3), oval(.0045, .003, 6), PALE)
    # garnet set in the back, and a pin on each side of the breech
    b.lathe(0, BY, -.1165, [(.0225, 0), (.0225, -.0035), (.018, -.006), (.0165, -.004)][::-1], PALE, n=20, axis="z")
    b.lathe(0, BY, -.134, [(0, 0), (.009, .002), (.0145, .007), (.0165, .013)], GARNET, n=12, axis="z", soft=80)
    # two barrels side by side, a rib between them, ending in one flared mouth
    for s in (-1, 1):
        b.lathe(s * .0175, HUBY, .09, [(.0205, 0), (.0205, .012), (.0172, .016), (.0158, .1), (.0152, .285), (.0165, .295), (.0212, .318), (.0235, .323), (.0225, .327), (.0165, .322), (.0125, .3), (0, .298)], DUSK_D, n=16, axis="z")
        b.torus(s * .0175, HUBY, .4135, .0226, .0019, PALE, n=16, k=3, axis="z")
        for z in (.106, .285):
            b.torus(s * .0175, HUBY, z, .0168 if z < .2 else .0157, .0024, PALE, n=12, k=3, axis="z")
    b.box(0, HUBY + .013, .24, .008, .006, .27, PALE_D, bev=.0015)
    # an engraved web on each side of the breech
    for s in (-1, 1):
        c = Vector((s * .0262, .048, .078))
        for i in range(5):
            a = -.35 + i * .8
            b.rod(c, c + Vector((0, .017 * sin(a), .02 * cos(a))), .0007, PALE, 3)
        for k in (.45, .8):
            b.tube([c + Vector((0, .017 * k * sin(-.35 + i * .8), .02 * k * cos(-.35 + i * .8))) for i in range(5)], .0007, PALE, n=3)

    # stays, the near half of each: out of a silver collar at the breech, up to a knee
    b.lathe(0, HUBY, .083, [(.036, 0), (.041, .001), (.0425, .006), (.041, .012), (.036, .013)], PALE, n=24, axis="z")
    b.lathe(0, HUBY - .012, .24, [(.0, 0), (.036, 0), (.038, .004), (.038, .009), (.036, .012), (0, .012)], PALE, n=20, axis="z")
    KN = []
    for i, (a, L) in enumerate(SPOKES):
        a = math.radians(a)
        u = Vector((cos(a), sin(a), 0))
        o = Vector((0, HUBY, 0))
        if i in (4, 5):
            p0, k = o + Vector((0, -.012, 0)) + u * .03 + Z * .246, o + u * (L * 1.04) + Z * .235
            mid = [(p0 + k) / 2 + Vector((0, 0, -.018))]
        else:
            p0, k = o + u * .034 + Z * .09, o + u * (L * 1.06) + Z * .165
            mid = [p0.lerp(k, .5) + u * .012 + Vector((0, 0, -.022))]
        KN.append(k)
        b.tube(curve([p0, *mid, k], 4), .0054, PALE_D, n=5, r2=.0036)
        b.ball(*p0, .0085, PALE, sub=1)
        with aim(b, k - (k - p0).normalized() * .008, k + (k - p0).normalized() * .006):
            b.lathe(0, 0, 0, [(.0062, 0), (.0062, .004), (.0045, .006)], PALE, n=6)

    # ball of silver thread that turns as it is paid out
    w = g.part("floss", (0, BY, BZ), dict(kind="spin", axis="z", idle=0, fire=2.2))
    n = 15
    pr = []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        pr.append((BR * math.sqrt(max(.0, 1 - (t * .8) ** 2)) * (1 + .022 * (-1) ** i), t * .8 * BR))
    w.lathe(0, 0, 0, [(0, pr[0][1])] + pr + [(0, pr[-1][1])], FLOSS, n=18, axis="z", soft=25)
    for t0, tl in ((0, .5), (2.1, -.55), (4.2, .45)):  # threads laid across the others
        w.tube([Vector((cos(q), sin(q) * cos(tl), sin(q) * sin(tl))) * BR * 1.022 for q in [t0 + .25 * j for j in range(16)]], .0024, PALE_D, n=3)

    # the web, with the far half of every stay
    v = g.part("web", (0, HUBY, HUBZ), dict(kind="beat", size=.035))
    c0 = Vector((0, HUBY, HUBZ))
    for i in range(8):
        tip, k = web(i, 1.0), KN[i] - c0
        d = (tip - k)
        u = Vector((tip.x, tip.y, 0)).normalized()
        v.tube(curve([k, k.lerp(tip, .5) + u * .01, tip], 3), .0045, PALE_D, n=5, r2=.0026)
        v.ball(*k, .0078, GARNET if i in (0, 1, 4, 5) else PALE, sub=1)
        v.rod(web(i, .2), web(i, 1.0), .0019, SILK, 4)
        v.ball(*tip, .0055, PALE, sub=0)
    v.torus(0, 0, .002, .0395, .0032, PALE, n=20, k=4, axis="z")
    # the thread goes round in one line, sagging a little between two spokes
    T, P = 5, []
    for j in range(8 * T + 1):
        k = .3 + .56 * (j / (8 * T))
        p, q = web(j, k), web(j + 1, k + .56 / (8 * T))
        P += [p, (p + q) / 2 * .925]
    v.tube(P[:-1], .0014, SILK, n=3)
    rim = []
    for j in range(8):
        p, q = web(j, .985), web(j + 1, .985)
        m_ = (p + q) / 2
        rim += [p, p.lerp(q, .25).lerp(m_ * .5, .1), m_ * .915, p.lerp(q, .75).lerp(m_ * .5, .1)]
    v.tube(rim, .0024, SILK, n=4, closed=True)
    # dew
    for j, r in ((3, .0062), (13, .005), (22, .0066), (27, .0048), (36, .006), (42, .0052), (50, .007), (57, .005), (61, .0062), (67, .0055), (73, .0072), (77, .005)):
        bead(v, P[j], r, GARNET)

    # hammers: two silver hooks with garnet thumb pieces
    for s, nm in ((1, "hammer_l"), (-1, "hammer_r")):
        h = g.part(nm, (s * .0215, .118, .058), dict(kind="swing", axis="x", angle=.75, time=.16))
        side_loft(h, line([(0, -.004), (-.002, .012), (-.012, .024), (-.022, .025)], 4), oval(.0045, .005, 7), PALE, size=lambda t: 1.15 - .45 * t)
        boss(h, 0, 0, 0, [(.0075, -.005), (.0075, .005), (.005, .0065), (0, .0065)], PALE, s=s, n=12)
        h.ball(0, .0255, -.0225, .0052, GARNET, sub=1)
        side_loft(h, [(-.001, .01), (.008, .014), (.013, .01)], oval(.004, .0035, 6), PALE)
        strap(b, [(s * .0215, .1, .062), (s * .0215, .117, .058)], .008, .016, DUSK_D, side=X, k=8)

    crank(g, "winder", (.0255, .02, .1), .034, PALE, GARNET)
    # loose: a bent stay driven into the ground, a bead at its knee, a scrap of web under it
    p = g.loose("x_peg")
    K, T0, E = (-.11, .44, 0), (.02, -.02, 0), (.1, .5, 0)
    p.tube(curve([T0, (-.06, .2, 0), K], 4), .017, PALE_D, n=6, r2=.011)
    p.tube(curve([K, (-.01, .56, 0), E], 4), .011, PALE_D, n=6, r2=.006)
    p.ball(*K, .032, GARNET, sub=1)
    p.ball(*E, .02, PALE, sub=1)
    sp = [Vector(E), Vector((-.01, .56, 0)), Vector(K), Vector((-.072, .24, 0)), Vector((0, .08, 0))]
    hb = Vector((.03, .34, 0))
    for q in sp:
        p.rod(hb, q, .005, SILK, 3)
    for k in (.35, .62, .88):
        L_ = []
        for q, r in zip(sp, sp[1:]):
            L_ += [hb.lerp(q, k), hb.lerp((q + r) / 2, k * .86)]
        p.tube(L_ + [hb.lerp(sp[-1], k)], .0045, SILK, n=3)
    bead(p, (.0, .27, 0), .024, GARNET)
    p.lathe(.012, 0, 0, [(.045, 0), (.035, .015), (.02, .03)], PALE, n=8)
