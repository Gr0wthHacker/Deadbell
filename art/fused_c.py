"""Four guns: a rifle that flares like a broom, a telegraph line with a trigger, a storm cloud on a lightning stock, and a pistol fed by a hoop of live cable."""
from mathutils import Matrix, Vector
from fuse import cast, cut, curve, fused, mirror, sweep
from kit_mats import *
from meshlib import PI, math, mix

C = dict(rust=0, dirt=0, wear=.3)
BRASS = Mat("cf9d4e", .34, .55, vary=.06, edge="ffe0a0", **C)
BRASS_D = Mat("96703a", .42, .5, vary=.06, edge="dcae66", **C)
WALNUT = Mat("6f3f25", .42, vary=.2, scale=5, streak=.3, edge="b98254", **C)
STEELB = Mat("7f8b98", .34, .55, vary=.05, edge="d4dee6", **C)
STEELK = Mat("4b535d", .4, .45, vary=.05, edge="a5b1bc", **C)
HOLE = Mat("0d0d10", .9, wear=0, dirt=0, vary=0)
sin, cos = math.sin, math.cos


# ---------------------------------------------------------------- small helpers
def oval(n=14, p=2.4):
    """An even rounded section, one unit to each side; higher p is squarer"""
    f = lambda v: math.copysign(abs(v) ** (2 / p), v)
    return [(f(cos(2 * PI * i / n)), f(sin(2 * PI * i / n))) for i in range(n)]


def loft(m, st, mat, n=14, p=2.4, step=5, soft=50):
    """A shaped limb through stations (x, y, z, half width, half height), smooth in place and in size"""
    out = []
    for i in range(len(st) - 1):
        a, b, c, d = st[max(0, i - 1)], st[i], st[i + 1], st[min(len(st) - 1, i + 2)]
        for k in range(step):
            t = k / step
            out.append([.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in range(5)] if step > 1 else b)
    out.append(st[-1])
    K = len(out) - 1
    sweep(m, [o[:3] for o in out], oval(n, p), mat, scale=lambda t: tuple(out[round(t * K)][3:5]), soft=soft)


def skin(st, y, z, p=2.4):
    """How far to the side the surface of a limb is at this height and place"""
    for a, b in zip(st, st[1:]):
        if b[2] <= z <= a[2] or a[2] <= z <= b[2]:
            f = (z - a[2]) / (b[2] - a[2])
            c, w, h = (a[k] + (b[k] - a[k]) * f for k in (1, 3, 4))
            return w * (1 - min(1, abs((y - c) / h)) ** p) ** (1 / p)
    return 0


def along(m, p, d):
    """Turns the pen so that up points along d, from p"""
    q = Vector((0, 1, 0)).rotation_difference(Vector(d)).to_matrix().to_4x4()
    m.stack.append(m.stack[-1] @ Matrix.Translation(Vector(p)) @ q)
    return m


def side(m, s, x, y, z):
    """Turns the pen so that up points out of the side s of the gun"""
    return m.at(s * x, y, z, rz=-s * PI / 2)


def screw(m, s, x, y, z, r=.005, mat=BRASS):
    with side(m, s, x, y, z):
        m.lathe(0, 0, 0, [(r, -.002), (r, .001), (r * .7, .0026), (0, .003)], mat, n=8)
        m.box(0, .0024, 0, r * 1.5, .0009, r * .28, HOLE, bev=0, ry=.6)


def helix(m, R, r, z0, z1, turns, mat, per=12, n=5, rk=None):
    """Wire wound round the barrel's axis"""
    N = int(turns * per)
    m.tube([((R if rk is None else rk(i / N)) * cos(2 * PI * i / per), (R if rk is None else rk(i / N)) * sin(2 * PI * i / per), z0 + (z1 - z0) * i / N) for i in range(N + 1)], r, mat, n=n)


# ================================================================ Street Sweeper
OX = Mat("8e2b2a", .3, .15, vary=.05, edge="d98a6a", **C)
STRAW = Mat("e0bf7e", .85, vary=.12, scale=9, rust=0, dirt=0, wear=0)
CASE_R = Mat("c23b2c", .5, rust=0, dirt=0, wear=.2)
AX = .03


def _broom_r(z):
    t = max(0, (z - .36) / .29)
    return .0205 + .083 * t ** 1.7


@fused("repeater+scattergun", muzzle=[[.07, .127, .67], [.114, -.007, .67], [0, -.09, .67], [-.114, -.007, .67], [-.07, .127, .67]], sight=[0, .108, .0], L=dict(p=[0, -.016, .27]), butt=[0, -.05, -.38],
       mag=[.03, .03, .1], off=[.12, -.08, -.02], act=[0, -.06, -.03], junk=[[.034, .02, .0], [-.034, .02, .0], [0, -.05, .1], [.03, -.05, -.26]],
       flash=dict(kind="fan", col="#ffd48a", size=.62), fx=[dict(kind="smoke", at=[0, .03, .6], when="fire", col="#cbb9a4", n=5), dict(kind="spark", at=[0, .03, .64], when="fire", col="#ffc060", n=5)])
def street_sweeper(g):
    b = g.body
    # walnut stock, brass heel
    STOCK = [(0, .02, .0, .019, .026), (0, .008, -.055, .0175, .022), (0, -.014, -.12, .0185, .03), (0, -.034, -.2, .022, .046), (0, -.045, -.29, .0245, .058), (0, -.05, -.372, .0235, .066)]
    loft(b, STOCK, WALNUT, n=16, step=4)
    loft(b, [(0, -.05, -.37, .0245, .0675), (0, -.05, -.378, .0255, .069), (0, -.05, -.386, .024, .066), (0, -.05, -.39, .014, .054)], BRASS, n=16, step=1)
    # a brass diamond let into the wood
    mirror(lambda s: b.prism([(-.3, -.048), (-.275, -.062), (-.25, -.048), (-.275, -.034)], .003, BRASS, x=s * .0242, axis="x", bev=.0006))
    # and a brass wire laid round it
    def wire(s):
        P = []
        for z, y, _ in curve([(-.14, -.022, 0), (-.21, -.013, 0), (-.28, -.013, 0), (-.335, -.015, 0), (-.347, -.03, 0), (-.347, -.076, 0), (-.335, -.09, 0), (-.275, -.079, 0), (-.2, -.052, 0), (-.14, -.022, 0)], 3):
            P.append((s * skin(STOCK, y, z), y, z))
        b.tube(P[:-1], .0011, BRASS, n=4, closed=True)
    mirror(wire)
    # the frame: one casting that opens round the cylinder and closes again on the barrels
    def frame(t):
        t.box(0, -.024, .012, .046, .1, .062, OX, bev=.012)
        t.ball(0, .03, .0, .036, OX, s=(.68, 1.1, 1))
        t.box(0, .083, .1, .026, .014, .15, OX, bev=.004)
        t.box(0, -.038, .1, .03, .016, .15, OX, bev=.004)
        t.cyl(0, AX, .163, .049, .02, OX, n=28, axis="z", bev=.004)
        t.cyl(0, AX, .18, .044, .04, OX, n=28, axis="z", r2=.036)
        t.rod((0, .012, -.02), (0, .006, -.05), .021, OX, 14, r2=.018)
    cast(b, OX, frame, voxel=.0036, smooth=5, tris=1430)
    b.torus(0, AX, .222, .0365, .0035, BRASS, n=24, k=5, axis="z")

    def cheek(s):
        # brass side plate, a line of inlay round it
        with side(b, s, .0225, .032, .012):
            b.lathe(0, 0, 0, [(.017, -.002), (.017, .0018), (.0145, .003), (.012, .0022), (0, .0032)], BRASS, n=20)
        for a in range(3):
            screw(b, s, .0225, .032 + .023 * sin(a * 2.094 + PI / 2), .012 + .021 * cos(a * 2.094 + PI / 2), .0028)
        screw(b, s, .0135, .09, .163, .0035)
        screw(b, s, .015, -.03, .163, .0035)
    mirror(cheek)
    # five barrels: a bundle at the breech, a broom at the end
    zs = [.205, .36, .4, .44, .48, .515, .55, .585, .62]
    for i in range(5):
        a = math.radians(54 + 72 * i)
        P = [(_broom_r(z) * cos(a), AX + _broom_r(z) * sin(a), z) for z in zs]
        b.tube(P, .0104, STEELB, n=8)
        d = Vector(P[-1]) - Vector(P[-2])
        with along(b, P[-1], d):
            b.lathe(0, -.004, 0, [(.0102, 0), (.0128, .002), (.0116, .008), (.0165, .042), (.0232, .054), (.0208, .0565), (.011, .034)], BRASS, n=13)
            b.cyl(0, .03, 0, .0118, .002, HOLE, n=12)
    # the horn they lie on
    prof = [(_broom_r(z) - .0015, z) for z in (.4, .44, .475, .51, .545, .565)]
    b.lathe(0, AX, 0, prof, OX, n=26, axis="z")
    b.lathe(0, AX, 0, [(prof[-1][0], .564), (prof[-1][0] + .004, .567), (prof[-1][0] + .003, .5715), (prof[-1][0] - .004, .569), (.045, .537), (.018, .48), (0, .44)], BRASS, n=26, axis="z")
    # bound with waxed twine like a broom
    tw = [(.03, .357)]
    for k in range(8):
        tw += [(.0335, .3585 + k * .0056), (.0366, .3612 + k * .0056)]
    b.lathe(0, AX, 0, tw + [(.0325, .4035), (.03, .404)], STRAW, n=20, axis="z", soft=60)
    b.tube(curve([(-.0345, AX + .006, .36), (-.0375, AX + .012, .378), (-.0375, AX - .008, .392), (-.0345, AX - .002, .404)], 4), .0032, STRAW, n=5)
    # fore end
    loft(b, [(0, .01, .226, .03, .03), (0, .007, .25, .034, .034), (0, .005, .3, .0345, .035), (0, .01, .345, .032, .03), (0, .016, .357, .027, .022)], WALNUT, n=18, p=2.2, step=3)
    for k in range(2):
        b.torus(0, .006, .275 + .03 * k, .035, .0014, BRASS_D, n=18, k=4, axis="z")
    # sights: a notch on the strap, a bead on the horn between the two upper barrels
    b.box(0, .096, .04, .016, .009, .008, BRASS, bev=.0015)
    b.box(0, .1015, .04, .004, .004, .0084, HOLE, bev=0)
    b.rod((0, AX + .073, .568), (0, .112, .568), .0024, BRASS, 6)
    b.ball(0, .114, .568, .0044, BRASS, sub=1)
    b.tube([(0, -.028, .018), (0, -.045, .012), (0, -.06, .016)], .0032, BRASS, n=6)
    # the turning cylinder
    w = g.part("cylinder", (0, AX, .1), dict(kind="step", axis="z", angle=round(2 * PI / 5, 4), time=.16))
    R = [(lambda a: ((.0465 - .0085 * max(0, cos(5 * a)) ** 1.5) * cos(a + PI * .3), (.0465 - .0085 * max(0, cos(5 * a)) ** 1.5) * sin(a + PI * .3)))(2 * PI * i / 40) for i in range(40)]
    sweep(w, [(0, 0, -.047), (0, 0, -.044), (0, 0, .03), (0, 0, .046), (0, 0, .05)], R, BRASS, scale=lambda t: (.95, 1, 1, .97, .9)[round(t * 4)], soft=40)
    w.lathe(0, 0, -.036, [(.0474, 0), (.0474, .004)], OX, n=30, axis="z")
    for i in range(5):
        a = math.radians(54 + 72 * i + 36)
        w.cyl(.03 * cos(a), .03 * sin(a), -.05, .0105, .004, CASE_R, n=10, axis="z")
    w.cyl(0, 0, -.054, .008, .108, STEELK, n=10, axis="z")
    # finger lever
    v = g.part("lever", (0, -.03, .05), dict(kind="swing", axis="x", angle=-.55, time=.3))
    pts = [(.0, .002), (-.001, -.028), (-.018, -.056), (-.055, -.072), (-.105, -.082), (-.146, -.078), (-.166, -.058), (-.156, -.037), (-.12, -.03), (-.075, -.031), (-.045, -.024), (-.02, -.012)]
    sweep(v, curve([(0, y, z) for z, y in pts], 2), oval(8, 2.6), BRASS, scale=lambda t: (.0088 - .0025 * t, .0052))
    v.cyl(-.017, 0, 0, .0075, .034, BRASS, n=12, axis="x", bev=.0015)
    h = g.part("hammer", (0, .055, -.026), dict(kind="swing", axis="x", angle=.55, time=.12))
    sweep(h, curve([(0, 0, 0), (0, .02, -.008), (0, .034, -.024), (0, .036, -.036)], 3), oval(8, 3), STEELK, scale=lambda t: (.006 + .003 * t, .007 - .004 * t))


# ================================================================ Telegraph
LACQ = Mat("3a414e", .27, .15, vary=.04, edge="a98f5e", **C)
PORC = Mat("dfe5e4", .22, .02, vary=.02, edge="ffffff", ao=.7, **C)
TAPE = Mat("f3e9cc", .85, vary=.04, rust=0, dirt=0, wear=0)
COPPER = Mat("d07a48", .36, .5, vary=.05, edge="ffc79a", **C)
SILK = Mat("2f7a6a", .6, .1, vary=.1, scale=20, rust=0, dirt=0, wear=0)


TABLE = Mat("a87a3c", .55, .15, vary=.06, edge="ffe0a0", **C)


def insulator(m, x, y, z, s=1.0, up=1):
    with m.at(x, y, z, rx=0 if up > 0 else PI, s=s):
        m.cyl(0, -.004, 0, .005, .014, BRASS, n=5)
        m.lathe(0, .007, 0, [(.004, .004), (.021, 0), (.0215, .005), (.0165, .017), (.0135, .0205), (.0178, .024), (.0165, .032), (.0095, .0365), (.0132, .041), (.0122, .048), (0, .0505)], PORC, n=11, soft=45)


@fused("arcrod+repeater", muzzle=[0, .03, .7], sight=[0, .116, -.04], L=dict(p=[0, -.012, .27]), butt=[0, -.045, -.38],
       mag=[-.04, .005, .07], off=[.06, -.1, .02], act=[0, .075, -.05], junk=[[.03, .01, .1], [.03, .005, .02], [0, -.035, .16], [0, .055, .36]],
       flash=dict(kind="star", col="#cfeaff", size=.42), fx=[dict(kind="arc", at=[.135, .1, .56], to=[-.135, .1, .56], when="fire", col="#d8f0ff", n=4), dict(kind="arc", at=[.1, .095, .42], to=[.02, .06, .17], when="fire", col="#d8f0ff", n=3), dict(kind="spark", at=[0, .07, .03], when="fire", col="#e8f6ff", n=4)])
def telegraph(g):
    b = g.body
    # an open stock, braced like a line pole
    def stock(t):
        for P in ([(0, .018, .02, .021, .026), (0, .006, -.05, .0175, .021), (0, .0, -.12, .016, .017), (0, .006, -.22, .014, .0125), (0, .008, -.36, .014, .012)],
                  [(0, .0, -.04, .016, .016), (0, -.02, -.11, .014, .014), (0, -.062, -.2, .0125, .012), (0, -.092, -.29, .0125, .012), (0, -.1, -.365, .014, .013)],
                  [(0, .018, -.366, .0165, .012), (0, -.045, -.36, .015, .011), (0, -.112, -.366, .0165, .012)]):
            loft(t, P, LACQ, n=12)
        loft(t, [(0, .02, .0, .021, .026), (0, .012, .06, .0225, .032), (0, .012, .14, .0225, .031), (0, .02, .2, .021, .024), (0, .024, .24, .018, .018)], LACQ, n=14, p=3)
    cast(b, LACQ, stock, voxel=.0036, smooth=5, tris=1360)
    b.rod((0, .0, -.32), (0, -.075, -.23), .0032, BRASS, 8)
    b.box(0, -.12, -.3765, .03, .146, .008, BRASS, bev=.003)
    for y in (-.1, .012):
        b.cyl(0, y, -.3835, .004, .003, BRASS_D, n=8, axis="z")
    b.torus(0, -.002, -.1, .0185, .003, BRASS, n=16, k=6, axis="z")
    # brass table with the instrument on it
    b.box(0, .04, .05, .044, .006, .2, TABLE, bev=.002)
    for x in (-.017, .017):
        for z in (-.042, .142):
            b.cyl(x, .045, z, .0032, .003, BRASS_D, n=8)
    mirror(lambda s: b.prism([(.018, .044), (.042, .044), (.035, .066), (.025, .066)], .004, BRASS, x=s * .0115, axis="x", bev=.001))
    b.cyl(-.0155, .06, .03, .004, .031, STEELB, n=10, axis="x")
    # sounder coils
    for x in (-.0125, .0125):
        b.lathe(x, .045, .1, [(.0115, 0), (.0115, .004), (.0085, .0045), (.0085, .0325), (.0115, .033), (.0115, .037), (.004, .038), (0, .042)], LACQ, n=12)
        b.lathe(x, .0495, .1, [q for k in range(4) for q in ((.0096, k * .007), (.0112, k * .007 + .0035))] + [(.0098, .028)], SILK, n=12, soft=60)
    # terminals that the wires come home to
    b.box(0, .034, .172, .062, .016, .016, LACQ, bev=.003)
    for x in (-.026, -.009, .009, .026):
        b.lathe(x, .049, .172, [(.0055, 0), (.0055, .003), (.003, .004), (.003, .009), (.0052, .01), (.0048, .016), (0, .017)], BRASS, n=7)
    # gold lines on the lacquer
    for s in (-1, 1):
        for y, z0, z1 in ((.03, -.03, .19), (-.004, -.02, .175)):
            b.box(s * .0222, y, (z0 + z1) / 2, .0014, .0016, z1 - z0, BRASS, bev=0)
    # barrel and fore end
    b.cyl(0, .03, .18, .0125, .46, STEELK, n=14, axis="z")
    loft(b, [(0, .012, .2, .02, .022), (0, .008, .25, .0225, .026), (0, .009, .31, .022, .025), (0, .018, .37, .017, .017), (0, .023, .385, .012, .01)], LACQ, n=14, p=2.3, step=3)
    for z in (.212, .36):
        b.torus(0, .02 if z > .3 else .016, z, .0205 if z > .3 else .0245, .003, BRASS, n=16, k=4, axis="z")
    b.lathe(0, .03, .63, [(.0125, -.01), (.0165, -.008), (.0165, .0), (.0135, .003), (.0135, .02), (.018, .032), (.024, .038), (.0255, .042), (.023, .045), (.008, .034)], BRASS, n=18, axis="z")
    b.cyl(0, .03, .665, .0088, .003, HOLE, n=12, axis="z")
    # two crossarms, porcelain on them, four copper wires home to the breech
    A, B = (.56, .145, .066), (.42, .1, .046)
    for z, w, i in (A, B):
        loft(b, [(-w, .052, z, .006, .006), (-w * .55, .046, z, .0075, .0095), (0, .032, z, .009, .02), (w * .55, .046, z, .0075, .0095), (w, .052, z, .006, .006)], LACQ, n=8, p=4, step=2)
        b.lathe(0, .03, z - .014, [(.0125, 0), (.0165, 0), (.0185, .003), (.0185, .025), (.0165, .028), (.0125, .028)], BRASS, n=16, axis="z")
        for x in (-w * .95, -i, i, w * .95):
            insulator(b, x, .05 if abs(x) > .07 else .049, z, 1.3 if w > .12 else 1.1)
        mirror(lambda s: b.rod((s * w * .6, .042, z), (s * .012, .024, z - .06), .0028, BRASS, 6))
    for s in (-1, 1):
        for xa, xb, xc in ((A[1] * .95, B[1] * .95, .026), (A[2], B[2], .009)):
            for (x0, y0, z0), (x1, y1, z1), sag in (((xa, .107, A[0]), (xb, .0975, B[0]), .006), ((xb, .0975, B[0]), (xc, .0575, .172), .012)):
                b.tube([(s * (x0 + (x1 - x0) * t), y0 + (y1 - y0) * t - sag * 4 * t * (1 - t), z0 + (z1 - z0) * t) for t in (0, .33, .67, 1)], .002, COPPER, n=4)
    # reel bracket
    with side(b, -1, .022, .006, .066):
        b.lathe(0, 0, 0, [(.02, -.004), (.02, .001), (.012, .004), (.006, .006), (.006, .032), (.009, .033), (.009, .037), (.004, .039), (0, .039)], BRASS, n=16)
    b.tube([(0, -.018, .03), (0, -.05, .034), (0, -.062, .01), (0, -.056, -.018), (0, -.012, -.034)], .0032, BRASS, n=6)
    b.tube([(0, -.018, .008), (0, -.034, .004), (0, -.046, .008)], .003, BRASS, n=6)
    # the key: strikes when it fires
    k = g.part("key", (0, .061, .03), dict(kind="swing", axis="x", angle=-.2, time=.12))
    loft(k, [(0, .001, .05, .0045, .003), (0, .003, .02, .006, .004), (0, .004, .0, .0085, .0065), (0, .006, -.03, .0055, .0038), (0, .004, -.075, .005, .003)], BRASS, n=10, p=3, step=3)
    k.lathe(0, .006, -.072, [(.006, 0), (.006, .003), (.0145, .005), (.0155, .009), (.0135, .013), (.004, .0145), (0, .0145)], LACQ, n=18)
    k.cyl(0, -.012, .045, .0025, .018, STEELB, n=8)
    # paper tape
    r = g.part("reel", (-.0405, .006, .066), dict(kind="step", axis="x", angle=.7, time=.2))
    r.cyl(-.0085, 0, 0, .053, .017, TAPE, n=28, axis="x")
    for q in range(2):
        r.torus(-.0086, 0, 0, .045 - .012 * q, .001, TAPE.but(color="c9bb98"), n=22, k=3, axis="x")
    for x in (-.0105, .0105):
        r.torus(x, 0, 0, .0585, .0026, BRASS, n=24, k=4, axis="x")
        r.cyl(x - .0015, 0, 0, .017, .003, BRASS, n=18, axis="x")
        for i in range(5):
            a = i * 2 * PI / 5
            r.beam((x, .014 * sin(a), .014 * cos(a)), (x, .058 * sin(a), .058 * cos(a)), .0022, .005, BRASS, bev=0)
    t = g.part("tape", (-.0405, -.046, .075), dict(kind="lag", axis="x", angle=.35))
    P = [Vector(p) for p in curve([(0, .014, -.006), (0, -.004, .003), (0, -.03, .018), (-.004, -.062, .018), (-.01, -.092, -.006), (-.006, -.122, -.012), (.006, -.138, .012), (.012, -.122, .03), (.01, -.106, .018), (.006, -.112, .006)], 4)]
    vs, fs, ink = [], [], []
    for i, p in enumerate(P):  # it twists as it hangs
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        a = -1.0 * min(1, i / 18)
        w = (Vector((1, 0, 0)) * cos(a) + d.cross(Vector((1, 0, 0))) * sin(a)).normalized()
        q = w.cross(d).normalized()
        vs += [p - w * .0079 - q * .0006, p + w * .0079 - q * .0006, p + w * .0079 + q * .0006, p - w * .0079 + q * .0006]
        if 5 < i < len(P) - 4 and i % 5 != 2:  # dots and dashes
            u = d * (.0042 if i % 3 else .0016)
            for k in (1, -1):
                ink += [[p + q * k * .0009 - w * .0016 - u, p + q * k * .0009 + w * .0016 - u, p + q * k * .0009 + w * .0016 + u, p + q * k * .0009 - w * .0016 + u][::k]]
    for i in range(len(P) - 1):
        fs += [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for k in range(4)]
    t.faces(vs, fs + [(3, 2, 1, 0), tuple(len(vs) - 4 + k for k in range(4))], TAPE, soft=30)
    for q in ink:
        t.faces(q, [(0, 1, 2, 3)], LACQ)


# ================================================================ Thundercloud
PEWTER = Mat("7b8396", .3, .55, vary=.06, scale=5, edge="c9d2e2", grad=(.62, 1.18), **C)
PEWTER_D = PEWTER.but(grad=None, color="646b7c")
PLUM = Mat("66365a", .36, .05, vary=.2, scale=7, streak=.45, edge="d9a650", rust=0, dirt=0, wear=1.4)
VIOLET = Mat("6a35e0", .5, glow=.75, wear=0, dirt=0, vary=.04)
VIOLET_L = Mat("a678ff", .5, glow=1, wear=0, dirt=0, vary=.02)
LOBES = [(-.03, .08, .19, .088), (.045, .055, .13, .072), (.055, .045, .235, .07), (-.058, .035, .285, .056), (.04, .035, .315, .054), (-.04, .042, .085, .058), (.05, .02, .055, .042), (-.085, .02, .18, .05), (.092, .015, .18, .04), (.012, .072, .275, .056), (.02, .1, .15, .058), (0, .03, .035, .044), (-.075, .06, .235, .042), (-.072, .008, .235, .042)]


@fused("arcrod+scattergun", muzzle=[[.035, .035, .47], [-.035, .035, .47]], sight=[0, .172, .02], L=dict(p=[0, -.056, .225]), butt=[0, -.05, -.35],
       mag=[.03, .03, .4], off=[.12, -.06, .1], act=[0, -.055, .22], junk=[[.1, .09, .23], [-.1, .09, .14], [-.05, .16, .2], [.045, -.06, -.25]],
       flash=dict(kind="bloom", col="#c9a0ff", size=.7), fx=[dict(kind="arc", at=[.085, .09, .4], to=[-.085, .09, .4], when="fire", col="#c49aff", n=6), dict(kind="arc", at=[.035, .035, .45], to=[-.035, .035, .45], when="always", col="#b07cff", n=1), dict(kind="smoke", at=[0, .06, .44], when="fire", col="#8d86a6", n=6)])
def thundercloud(g):
    b = g.body
    base = -.022
    # the cloud, flat below and heaped above
    def cloud(t):
        for x, y, z, r in LOBES:
            t.ball(x, y, z, r, PEWTER, sub=3, flat=base - y)
            t.cyl(x, base, z, r * .86, .03, PEWTER, n=24)
        t.box(0, base, .18, .1, .08, .26, PEWTER, bev=.02)
        t.rod((0, .014, .05), (0, .006, -.035), .034, PEWTER, 16, r2=.0235)
        for s in (-1, 1):
            t.cyl(s * .035, .035, .3, .04, .083, PEWTER, n=20, axis="z")
    cast(b, PEWTER, cloud, voxel=.0072, smooth=3, tris=2540, soft=80)
    # the storm shows below it, and then its lining
    def under(t):
        for x, y, z, r in LOBES:
            t.cyl(x, base - .007, z, r * .86 - .001, .012, VIOLET, n=20)
        t.box(0, base - .007, .18, .1, .012, .26, VIOLET, bev=0)
    cast(b, VIOLET, under, voxel=.0055, smooth=1, tris=340)
    def lining(t):
        for x, y, z, r in LOBES:
            t.cyl(x, base - .0125, z, r * .86 + .0055, .009, BRASS, n=24)
        t.box(0, base - .0125, .18, .1, .01, .26, BRASS, bev=0)
    cast(b, BRASS, lining, voxel=.004, smooth=2, tris=560)
    # and the dark belly of it hangs down a little inside the rim
    def belly(t):
        for x, y, z, r in LOBES:
            t.ball(x, base - .008, z, r * .8, PEWTER, sub=3, s=(1, .24, 1))
        t.ball(0, base - .008, .18, .07, PEWTER, sub=3, s=(.8, .3, 1.9))
    cast(b, PEWTER, belly, voxel=.006, smooth=3, tris=620, soft=80)
    # lightning for a stock
    Z = [(.0, .03), (-.15, .002), (-.1, .044), (-.35, .024), (-.35, -.108), (-.145, -.102), (-.192, -.048), (-.0, -.022)]
    b.prism(Z[::-1], .038, PLUM, axis="x", bev=.0065)
    mirror(lambda s: [screw(b, s, .019, y, z, .006) for z, y in ((-.315, -.04), (-.215, .0), (-.06, .005))])
    b.box(0, -.113, -.355, .042, .142, .01, BRASS, bev=.003)
    # rods at the rim, in a collar round both barrels
    ring = [(.035 * (cos(a) > .001) - .035 * (cos(a) < -.001) + .0425 * cos(a), .035 + .0425 * sin(a), .378) for a in [2 * PI * i / 28 for i in range(28)]]
    b.tube(ring, .0052, BRASS, n=7, closed=True)
    for a in (20, 90, 160, 200, 340):
        c, q = cos(math.radians(a)), sin(math.radians(a))
        x = .035 * (1 if c > .1 else -1 if c < -.1 else 0)
        p, d = Vector((x + .044 * c, .035 + .044 * q, .372)), Vector((c * .5, q * .5, 1)).normalized()
        with along(b, p, d):
            b.lathe(0, 0, 0, [(.0065, -.004), (.0075, 0), (.0075, .012), (.0032, .016), (.0024, .053), (.0062, .0545), (.0068, .059), (.004, .0635), (0, .0645)], BRASS, n=9)
    # two wide barrels that jump back into the cloud
    q = g.part("barrels", (0, .035, .38), dict(kind="slide", by=[0, 0, -.035], back=.22))
    for s in (-1, 1):
        with q.at(s * .035, 0, 0):
            q.lathe(0, 0, 0, [(.0295, -.06), (.0295, .056), (.034, .058), (.034, .066), (.0365, .078), (.0355, .083), (.031, .081), (.027, .07), (.027, .02), (0, .015)], PEWTER_D, n=24, axis="z")
            helix(q, .0312, .0036, .016, .052, 3.5, VIOLET, per=14, n=4)
            helix(q, .0195, .003, .03, .072, 3, VIOLET_L, per=11, n=4)
            q.torus(0, 0, .009, .0315, .003, BRASS, n=18, k=4, axis="z")
    # pump
    mirror(lambda s: b.rod((s * .012, -.046, .1), (s * .012, -.046, .325), .0045, STEELB, 8))
    for z in (.1, .322):
        b.box(0, -.055, z, .038, .022, .012, BRASS, bev=.003)
    p = g.part("pump", (0, -.058, .225), dict(kind="slide", by=[0, 0, -.05], back=.35))
    loft(p, [(0, .004, -.06, .022, .013), (0, .0, -.045, .03, .021), (0, -.002, .0, .031, .022), (0, .0, .045, .03, .021), (0, .004, .06, .022, .013)], PLUM, n=16)
    for z in (-.028, 0, .028):
        loft(p, [(0, -.0015, z - .002, .0315, .0225), (0, -.0015, z + .002, .0315, .0225)], BRASS, n=16, step=1)


# ================================================================ Live Wire
TEALE = Mat("1f7f7c", .28, .15, vary=.04, edge="9fd6c4", **C)
CLOTHC = Mat("efe0ba", .9, vary=.08, scale=14, rust=0, dirt=0, wear=0)
CLOTHR = Mat("c8573a", .9, vary=.08, rust=0, dirt=0, wear=0)
AMBER = Mat("d4862a", .3, glow=.32, wear=0, dirt=0, vary=.05, ao=.3)
SHINE = Mat("fff3d6", .3, glow=.7, wear=0, dirt=0, vary=0)
NAIL = Mat("aab6c1", .3, .5, vary=.04, edge="eef4f8", **C)
FILA = Mat("fff0c0", .5, glow=1, wear=0, dirt=0, vary=0)
HC, HR, NN = (0, .155, .1), .125, 15


def _hoop(a, r=HR):
    a = math.radians(a)
    return (0, HC[1] + r * sin(a), HC[2] + r * cos(a))


@fused("arcrod+nailer", muzzle=[0, .032, .42], sight=[-.044, .07, -.02], L=dict(p=[0, -.065, .15]),
       mag=[0, .2, .2], off=[.12, .12, .1], act=[.03, .06, .0], junk=[[.03, .02, .1], [-.03, .02, .1], [0, .06, .27], [0, -.015, .06]],
       flash=dict(kind="spit", col="#ffd27a", size=.36), fx=[dict(kind="glow", at=[0, .083, -.002], when="always", col="#ffb648", n=2), dict(kind="arc", at=[0, .083, -.002], to=[0, .032, .4], when="fire", col="#ffd890", n=3), dict(kind="spark", at=[0, .032, .42], when="fire", col="#ffd070", n=4)])
def live_wire(g):
    b = g.body
    def frame(t):
        A = [-131, -120, -105, -88, -70, -52, -40]
        W = [.017, .021, .0245, .026, .0255, .022, .0165]
        H = [.017, .026, .033, .035, .031, .02, .012]
        loft(t, [(0, _hoop(a, HR + h * .8)[1], _hoop(a, HR + h * .8)[2], w, h) for a, w, h in zip(A, W, H)], TEALE, n=16, p=2.6)
        loft(t, [(0, .0, .1, .018, .02), (0, .024, .165, .0225, .027), (0, .032, .22, .021, .022), (0, .032, .285, .0185, .0185)], TEALE, n=16, p=2.1)
        loft(t, [(0, .045, .012, .017, .022), (0, .012, .006, .018, .026), (0, -.02, -.004, .0175, .0245), (0, -.036, -.009, .0165, .0225)], TEALE, n=16)
        loft(t, [(0, .01, .148, .019, .03), (0, -.014, .15, .0165, .021), (0, -.034, .154, .0145, .0155)], TEALE, n=14)
    cast(b, TEALE, frame, voxel=.0036, smooth=6, tris=1540)
    # the right grip is wound with the same cable
    N, S = 8, []
    for k in range(N):
        for f, q in ((0, .88), (.35, 1), (.65, 1)):
            u = (k + f) / N
            S.append((0, -.034 - .084 * u, -.009 - .032 * u, .0172 * q * (1 + .1 * sin(u * PI)), .0235 * q * (1 + .1 * sin(u * PI))))
    loft(b, S, CLOTHC, n=12, p=2.2, step=1, soft=70)
    loft(b, [(0, -.111, -.0385, .016, .022), (0, -.119, -.041, .0195, .0265), (0, -.1245, -.043, .0195, .0265), (0, -.129, -.0445, .014, .02)], BRASS, n=16, p=2.2, step=1)
    # the left one is turned wood, and the cable comes out of its foot
    with along(b, (0, -.034, .154), (0, -1, .16)):
        b.lathe(0, 0, 0, [(.0165, -.004), (.0178, -.002), (.0178, .004), (.0155, .006)], BRASS, n=16)
        b.lathe(0, 0, 0, [(.0142, .005), (.0165, .014), (.0178, .026), (.0165, .042), (.0158, .05), (.0185, .062), (.0205, .072), (.0185, .081), (.012, .086)], WALNUT, n=16)
        b.lathe(0, 0, 0, [(.0125, .084), (.0125, .088), (.0095, .092), (.0095, .099), (.007, .1)], BRASS, n=12)
    b.tube(curve([(0, -.128, .169), (0, -.146, .184), (0, -.143, .22), (0, -.1, .268), (0, -.045, .293), (0, .005, .3)], 3), .0068, CLOTHC, n=8)
    b.lathe(0, .0, .3, [(.0095, 0), (.0108, .002), (.0108, .012), (.0085, .015)], BRASS, n=12)
    # voltmeter
    with side(b, -1, .0245, .006, .098):
        b.lathe(0, 0, 0, [(.0225, -.008), (.0225, .003), (.0205, .0055), (.0185, .0045), (.0185, .0025), (0, .0025)], BRASS, n=22)
        b.cyl(0, .0024, 0, .018, .0006, CLOTHC, n=18)
        b.box(-.003, .003, .002, .0014, .001, .02, CLOTHR, bev=0, ry=-.7)
        for k in range(5):
            a = -1.2 + .6 * k
            b.box(.0135 * cos(a) * -1, .003, .0135 * sin(a), .004, .0006, .0012, HOLE, bev=0, ry=a)
    mirror(lambda s: [screw(b, s, .0215, y, z, .0036) for z, y in ((.045, .03), (.17, .012))])
    with side(b, 1, .0245, .006, .098):
        b.lathe(0, 0, 0, [(.019, -.006), (.019, .002), (.016, .0035), (.014, .002), (.005, .003), (.0045, .006), (0, .0065)], BRASS, n=18)
    # barrel
    b.lathe(0, .032, .28, [(.02, 0), (.0225, .002), (.0225, .016), (.0145, .02), (.0145, .096), (.018, .098), (.019, .108), (.0175, .126), (.012, .136), (.008, .136), (.0065, .126), (0, .124)], BRASS, n=20, axis="z")
    for k in range(4):
        b.lathe(0, .032, .3035 + k * .0175, [(.0145, 0), (.021, .0025), (.021, .007), (.0145, .0095)], PORC, n=15, axis="z")
    # trigger and guard
    b.tube(curve([(0, -.02, .074), (0, -.05, .072), (0, -.066, .046), (0, -.06, .02), (0, -.052, .004)], 4), .0036, BRASS, n=6)
    b.tube([(0, -.014, .04), (0, -.034, .034), (0, -.048, .04)], .0034, BRASS, n=6)
    # offset sights, clear of the hoop
    for z, r in ((.046, .006), (.262, .003)):
        b.tube([(-.012, .034, z), (-.03, .039, z), (-.0405, .048, z), (-.044, .07 - r, z)], .0052, BRASS, n=8, r2=.0026)
        if r > .004:
            b.torus(-.044, .07, z, .006, .0017, BRASS, n=12, k=5, axis="z")
        else:
            b.ball(-.044, .07, z, .0038, CLOTHC, sub=1)
    # guides where the hoop goes in and comes out
    p0 = Vector(_hoop(-34)); d0 = Vector(_hoop(-33)) - Vector(_hoop(-35))
    with along(b, p0, d0):
        b.lathe(0, -.012, 0, [(.017, 0), (.019, .003), (.019, .009), (.0145, .013), (.0145, .02), (.0125, .021)], BRASS, n=16)
    # the glass
    p1 = Vector(_hoop(-146)); d1 = Vector(_hoop(-147)) - Vector(_hoop(-145))
    u = g.part("bulb", tuple(p1), dict(kind="beat", size=.05))
    with along(u, (0, 0, 0), d1):
        # clear glass: only its far wall is drawn, so the filament shows from every side
        G = [(.016, -.034), (.026, -.027), (.036, -.013), (.0405, .002), (.0375, .016), (.028, .028), (.017, .036)]
        u.lathe(0, 0, 0, G[::-1], AMBER, n=24)
        N = 50
        u.tube([(.0175 * cos(10 * PI * i / N), -.021 + .042 * i / N, .0175 * sin(10 * PI * i / N)) for i in range(N + 1)], .0013, FILA, n=3)
        for q in (1.1, 4.0):
            u.tube([(rr * 1.015 * sin(q), y, rr * 1.015 * cos(q)) for rr, y in curve([(a, b, 0) for a, b in G[2:6]], 3) and [(a, b) for a, b, _ in curve([(a, b, 0) for a, b in G[2:6]], 3)]], .0011, SHINE, n=4)
        u.lathe(0, 0, 0, [(.02, -.044), (.02, -.036), (.0225, -.034), (.0225, -.029), (.0195, -.027)], BRASS, n=18)
        u.lathe(0, 0, 0, [(.0195, .031), (.0205, .034), (.0205, .038), (.0155, .041), (.0155, .048), (.0105, .05)], BRASS, n=18)
    h = g.part("hoop", HC, dict(kind="step", axis="x", angle=round(2 * PI / NN, 4), time=.12))
    n = NN * 4
    # a red tracer thread in the weave
    h.tube([(.0088 * cos(9 * 2 * PI * i / 72), (HR + .0088 * sin(9 * 2 * PI * i / 72)) * sin(2 * PI * i / 72), (HR + .0088 * sin(9 * 2 * PI * i / 72)) * cos(2 * PI * i / 72)) for i in range(72)], .0018, CLOTHR, n=3, closed=True)
    h.tube([(0, HR * sin(2 * PI * i / n), HR * cos(2 * PI * i / n)) for i in range(n)], .0092, CLOTHC, n=8, closed=True)
    for i in range(NN):
        a = 2 * PI * i / NN
        with along(h, (0, HR * sin(a), HR * cos(a)), (0, sin(a), cos(a))):
            h.lathe(0, 0, 0, [(0, -.031), (.0032, -.022), (.0032, .013)], NAIL, n=6)
            h.cyl(0, .012, 0, .007, .0032, NAIL, n=7)
            h.cyl(0, -.0112, 0, .0054, .0224, BRASS, n=6)
        with along(h, (0, HR * sin(a), HR * cos(a)), (0, cos(a), -sin(a))):
            h.cyl(0, -.0045, 0, .0108, .009, BRASS, n=8)
