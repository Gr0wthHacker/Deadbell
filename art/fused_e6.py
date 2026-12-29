"""Five guns with blades: a dynamo in a horseshoe magnet, a swallow that throws a boomerang, a water mill, a cutlery drawer and a lawn mower."""
import fused_loose as loose
from fuse_lib import *

TAU = 2 * PI


# ---------------------------------------------------------------- small helpers
def slab(m, pts, y, h, mat, bev=.003, seg=1):
    """A flat piece seen from above, pts = [(x, z)...], h thick from y up"""
    m.prism(pts, h, mat, y=y, axis="y", bev=bev, seg=seg)


def disc(m, y, r, n, th, mat, bite=.13, holes=0, rh=.5, hr=.02, bev=.0):
    """A saw blade that lies flat round 0,0: hooked teeth, and round holes in it"""
    o = []
    for i in range(n):
        a = TAU * i / n
        for da, k in ((0, 1), (.22, 1 - bite), (.6, 1 - bite * 1.05), (.85, 1 - bite * .5)):
            b = a + da * TAU / n
            o.append((r * k * sin(b), r * k * cos(b)))
    if not holes:
        return m.prism(o, th, mat, y=y, axis="y", bev=bev)

    def away(t):
        for i in range(holes):
            a = TAU * (i + .5) / holes
            t.cyl(r * rh * sin(a), y - th, r * rh * cos(a), hr, th * 3, mat, n=10)
    cut(m, mat, lambda t: t.prism(o, th, mat, y=y, axis="y", bev=0), away, bev=bev)


def grip(m, mat, st, n=12, p=2.6, z=0., step=4):
    """A pistol grip through stations (z, y, half width, half depth)"""
    P = [(a, b) for a, b, _, _ in st]
    pts = line([(z + a, b) for a, b in P], step)
    K = len(pts) - 1

    def size(t):
        q = t * K / step
        i = min(int(q), len(st) - 2)
        f = q - i
        f = f * f * (3 - 2 * f)
        return tuple(st[i][k] + (st[i + 1][k] - st[i][k]) * f for k in (2, 3))
    side_loft(m, pts, oval(1, 1, n, p), mat, size=size)


# ================================================================ Dynamo
PRUS = M("2b5c96", .56, .0, edge="9cc4ea", vary=.04)
PRUS_D = M("22406a", .34, .2, edge="7fa6cf", vary=.04)
TIP = M("dc3a2a", .44, .0, edge="ffb49a", vary=.03)
EBON = M("e3d5b4", .42, 0, edge="fffaf0", vary=.04)
BLADE = M("98a5ad", .5, .35, edge="eef4f6", vary=.04)
GOLDW = M("e0ae58", .34, .5, edge="ffe6ae", wear=.2)
FIL = Mat("ffc25a", .5, glow=1, wear=0, dirt=0, vary=0)
BULB = Mat("ffe7b0", .12, glow=.45, wear=0, dirt=0, vary=.02, ao=.4)


def lift(z):
    """The bend of the magnet rises over the hand"""
    q = max(0, min(1, (.17 - z) / .27))
    return .034 * q * q * (3 - 2 * q)


def shoe(m, z1, y, w, h, mat, r=.15, k=14, zc=.085, n=8):
    """One horseshoe lying flat, its bend behind, its arms reaching ahead to z1"""
    P = [(r, z1), (r, .2), (r, .14)] + [(r * cos(-PI * i / k), zc + r * 1.03 * sin(-PI * i / k)) for i in range(k + 1)] + [(-r, .14), (-r, .2), (-r, z1)]
    sweep(m, [(x, y + lift(z), z) for x, z in P], oval(w, h, n, 3.6), mat, soft=40)


@fused("arcrod+sawcaster", muzzle=[0, .036, .5], L=dict(p=[0, -.034, .15]), mag=[0, .075, .37], off=[.2, .06, .05], act=[.045, .058, -.15], turn=.045,
       junk=[[.145, .062, .2], [-.145, .062, .13], [.09, .088, -.03], [-.05, -.03, .25]],
       flash=dict(kind="star", col="#bfe4ff", size=.5),
       fx=[dict(kind="spark", at=[.12, .045, .37], when="fire", col="#ffd68a", n=7), dict(kind="spark", at=[-.12, .045, .37], when="fire", col="#ffd68a", n=7),
           dict(kind="arc", at=[.115, .05, .41], to=[-.115, .05, .41], when="fire", col="#bfe4ff", n=4), dict(kind="arc", at=[.115, .045, .33], to=[.09, .045, .36], when="always", col="#bfe4ff", n=1),
           dict(kind="glow", at=[0, .165, -.045], when="fire", col="#ffd68a", n=4)])
def dynamo(g):
    b = g.body
    RO, RI, Y0 = .176, .124, .008
    # the magnet: three horseshoes laid on each other, the poles red
    for k, d in enumerate((0, .003, 0)):
        y = Y0 + .009 + k * .0185
        shoe(b, .335, y, .026 - d, .0091, PRUS)
        for s in (-1, 1):
            sweep(b, [(s * .15, y, z) for z in (.339, .447, .458, .464)], oval(.026 - d, .0091, 8, 3.6), TIP, scale=lambda t: (1, 1, .93, .7)[round(t * 3)], soft=40)
    for s in (-1, 1):
        for z in (.17, .29):
            b.cyl(s * .15, Y0 + .006, z, .012, .045, GOLDW, n=8)
    for s in (-1, 1):
        # cream lines between blue and red, bolts through the pack
        b.box(s * (RO + RI) / 2, Y0 - .0012, .337, RO - RI + .0035, .0555, .006, CREAM, bev=.0012)
        for z in (.17, .29):
            for yy, u in ((Y0 + .0535, 1), (Y0, -1)):
                with b.at(s * (RO + RI) / 2, yy, z, rx=0 if u > 0 else PI):
                    if u > 0:
                        b.lathe(0, 0, 0, [(.0125, -.002), (.0125, .0018), (.0085, .0022)], GOLDW, n=12)
                    b.cyl(0, 0, 0, .0078, .0072, GOLDW, n=6)
    # the frame: grip block, a keel below the armature, a gear case below the blade
    def frame(t):
        loft(t, [(0, .056, -.118, .027, .024), (0, .046, -.075, .034, .034), (0, .03, -.03, .03, .034), (0, .008, .0, .024, .03), (0, -.012, .06, .02, .016), (0, -.02, .15, .024, .012), (0, -.016, .24, .021, .014), (0, -.004, .31, .026, .018), (0, .0, .37, .034, .018), (0, .002, .4, .026, .014)], None, n=16, p=2.8)
        t.cyl(0, -.022, .37, .041, .034, None, n=24, bev=.004)
        for s in (-1, 1):
            t.rod((s * .02, .035, -.05), (s * .138, .045, .02), .013, None, 12)
            t.rod((s * .02, -.006, .29), (s * .135, .008, .315), .0105, None, 12, r2=.013)
    cast(b, PRUS_D, frame, voxel=.0042, smooth=5, tris=880)
    # grip of cream ebonite, two copper rings let into it
    G = [(.0, .012, .0165, .024), (-.004, -.02, .0155, .021), (-.012, -.055, .0165, .0225), (-.022, -.092, .0165, .0215), (-.031, -.118, .0185, .025)]
    grip(b, EBON, G, n=12, step=3)
    for z, y in ((-.0098, -.047), (-.0162, -.07)):
        with b.at(0, y, z, rx=.27):
            sweep(b, [(.0182 * cos(TAU * i / 16), 0, .0236 * sin(TAU * i / 16)) for i in range(17)], [(-.0012, -.0022), (.0016, -.0016), (.0016, .0016), (-.0012, .0022)], COPPER)
    with b.at(0, -.121, -.032, rx=.27):
        b.lathe(0, 0, 0, [(0, -.004), (.016, -.004), (.0195, 0), (.0195, .006), (.016, .008)], COPPER, n=16)
    trigger(b, z=.043, y=-.012, mat=COPPER, guard=PRUS_D, z1=.1, low=-.06)
    # end brackets that the armature turns in
    for z, r in ((.046, .024), (.252, .02)):
        plate_ = [(-.0, -.02), (.012, -.02), (.012, .03), (0, .03)]
        b.box(0, -.018, z, .03, .05, .011, GOLDW, bev=.003)
        b.cyl(0, .036, z - .0065, r, .013, GOLDW, n=18, axis="z")
        b.lathe(0, .036, z + .0065, [(.013, 0), (.011, .003), (0, .003)], STEEL_D, n=8, axis="z")
    # brushes on the commutator
    for s in (-1, 1):
        b.box(s * .034, .026, .02, .024, .02, .016, GOLDW, bev=.002)
        b.box(s * .021, .03, .02, .009, .012, .01, INK, bev=.001)
        b.tube(curve([(s * .046, .036, .02), (s * .06, .044, .018), (s * .066, .05, .0), (s * .05, .06, -.03), (s * .022, .07, -.05)], 3), .0028, COPPER, n=5)
    # brushes on the rim of the blade: copper leaves on red posts
    for s in (-1, 1):
        b.lathe(s * .149, Y0 + .054, .4, [(.011, 0), (.011, .006), (.006, .008), (.006, .016), (.0085, .017), (.0085, .022), (0, .024)], GOLDW, n=9)
        strap(b, curve([(s * .149, .075, .4), (s * .13, .076, .392), (s * .112, .06, .384), (s * .1, .042, .379)], 3), .022, .0036, COPPER, side=Z, k=6)
    # the lamp on its swan neck
    b.tube(curve([(0, .075, -.085), (0, .09, -.1), (0, .115, -.09), (0, .124, -.065), (0, .127, -.047)], 4), .0065, GOLDW, n=8)
    b.lathe(0, .078, -.085, [(.019, -.006), (.019, .004), (.012, .012), (.008, .02)], GOLDW, n=12)
    b.lathe(0, .112, -.045, [(.004, 0), (.0135, .004), (.0145, .012), (.0125, .02), (.0145, .022), (.0145, .026), (.01, .028)], GOLDW, n=12)
    for i in range(4):
        a = TAU * (i + .5) / 4
        b.tube([(r * cos(a), y, -.045 + r * sin(a)) for r, y in ((.0135, .136), (.029, .148), (.034, .166), (.027, .188), (.001, .206))], .0018, GOLDW, n=4)
    b.torus(0, .166, -.045, .034, .0018, GOLDW, n=18, k=4)
    lamp = g.part("lamp", (0, .167, -.045), dict(kind="beat", size=.05))
    lamp.lathe(0, 0, 0, [(.0095, -.03), (.011, -.022), (.021, -.012), (.027, 0), (.0255, .012), (.0175, .023), (.006, .029), (0, .0305)], BULB, n=14, soft=80)
    # the wound armature
    w = g.part("armature", (0, .036, .148), dict(kind="spin", axis="z", idle=.35, fire=9))
    w.cyl(0, 0, -.115, .0075, .22, STEEL, n=10, axis="z")
    w.cyl(0, 0, -.136, .0165, .028, COPPER, n=16, axis="z", bev=.0015)
    for i in range(8):
        a = TAU * i / 8
        w.box(.0165 * cos(a), .0165 * sin(a) - .0008, -.122, .0016, .0016, .0284, INK, bev=0)
    R1 = .047
    for i in range(6):
        a = TAU * i / 6
        c, s = cos(a), sin(a)
        with w.at(0, 0, 0, rz=a):
            sec = [((R1 + .004) * sin(q), (R1 + .004) * cos(q)) for q in (-.27, -.09, .09, .27)]
            o = sec + [((R1 - .008) * sin(q), (R1 - .008) * cos(q)) for q in (.22, -.22)]
            w.prism([(x, y) for x, y in o], .17, STEEL_D, axis="z", bev=.0014)
        with w.at(0, 0, 0, rz=a + PI / 6):
            # a bundle of wire in the slot, bent over at both ends
            strap(w, [(0, .016, -.092), (0, .032, -.097), (0, .044, -.09), (0, .047, -.075), (0, .047, .075), (0, .044, .09), (0, .032, .097), (0, .016, .092)], .031, .012, COPPER, side=X, k=6)
            for q in (-.006, 0, .006):
                w.box(q, .0524, 0, .0013, .0012, .15, BRASS_D, bev=0)
    w.cyl(0, 0, -.085, .036, .17, INK, n=12, axis="z")
    for z in (-.103, .095):
        w.lathe(0, 0, z, [(.008, 0), (.024, .001), (.024, .007), (.008, .008)], TIP, n=16, axis="z")
    # the blade
    d = g.part("blade", (0, .036, .37), dict(kind="spin", axis="y", idle=.5, fire=7))
    disc(d, -.0022, .117, 16, .0044, BLADE, bite=.13, holes=6, rh=.6, hr=.017)
    for r in (.093,):
        d.lathe(0, .0018, 0, [(r, 0), (r, .0009), (r + .0022, .0009), (r + .0022, 0)], STEEL_D, n=24)
    d.lathe(0, 0, 0, [(.041, -.0048), (.041, .0048), (.036, .006), (.036, .0052), (.02, .0052), (.018, .012), (.0115, .015), (.0115, .019), (.0, .022)], GOLDW, n=20)
    d.cyl(0, -.022, 0, .012, .02, STEEL_D, n=12)
    for i in range(6):
        a = TAU * i / 6
        d.cyl(.029 * cos(a), .005, .029 * sin(a), .0032, .0022, TIP, n=6)
    # the crank behind
    h = g.part("crank", (0, .057, -.124), dict(kind="spin", axis="z", idle=0, fire=1.2))
    h.lathe(0, 0, -.02, [(0, 0), (.009, .001), (.0125, .005), (.0125, .014), (.018, .017), (.018, .022)], GOLDW, n=16, axis="z")
    strap(h, curve([(0, 0, -.01), (.02, .004, -.012), (.046, 0, -.014)], 4), lambda t: .015 - .004 * t, .006, GOLDW, side=Y, k=8)
    h.lathe(.046, 0, -.052, [(0, 0), (.0075, .001), (.01, .008), (.0085, .02), (.0105, .031), (.0075, .036), (.004, .04)], TIP, n=12, axis="z")
    loose.dynamo(g.loose("x_blade"), BLADE, PRUS, TIP, GOLDW, FIL)


# ================================================================ Buzzbolt
BIRCH = M("d3a96c", .55, 0, vary=.2, scale=7, streak=.4, edge="f3d9a6")
BIRCH_D = M("b98a54", .5, 0, vary=.16, scale=7, streak=.3, edge="ecc890")
MOSS = M("47692f", .52, 0, edge="a5c27a", vary=.06)
FELT = M("5f7f3a", .95, 0, vary=.14, scale=30, wear=0)
SNOW = M("f1ede2", .42, 0, edge="ffffff", vary=.03)
EDGE = M("5d6f78", .45, .35, edge="f0f6f6")
BR2 = M("c79a4a", .4, .5, edge="ffe2a0")
TIPX, TIPY, TIPZ = .355, .094, .098


def _wing(t):
    """Middle of the wing, x from -1 to 1 along it: forward and low at the body, up over the shoulder, back at the tips"""
    a = abs(t)
    return (t * TIPX, .052 + .062 * a ** 1.1 - .02 * a ** 4, .318 - .1 * a ** 1.6 - .122 * a ** 5)


def _arm(r, L, w, k, teeth=0, bend=.42):
    """Half of one arm of the three-armed blade, as (radius, angle, half width)"""
    P = []
    for i in range(k + 1):
        t = i / k
        a = bend * t ** 1.4
        P.append((r + (L - r) * t, a, w * (1 - .42 * t) * (1 if t < .82 else math.sqrt(max(0, 1 - ((t - .82) / .18) ** 2)) * .98 + .02)))
    return P


def star(L, w, teeth=False, k=9):
    """The outline of a blade with three bent arms, seen from above"""
    o = []
    for q in range(3):
        A = _arm(.034, L, w, k)
        lead, trail = [], []
        for i, (r, a, h) in enumerate(A):
            c = TAU * q / 3 + a
            d = Vector((sin(c), cos(c)))
            n = Vector((cos(c), -sin(c)))
            p = d * r
            lead.append(p + n * h)
            trail.append(p - n * h)
        if teeth:
            z = [lead[0]]
            for a, b in zip(lead[1:-2], lead[2:-1]):
                e = (b - a)
                n = Vector((e.y, -e.x)).normalized()
                n = n if n.dot(a) >= -9 else n
                z += [a, a + e * .3 - Vector((-e.y, e.x)).normalized() * -.0055, a + e * .55]
            lead = z + lead[-2:]
        o += [tuple(v) for v in trail + lead[::-1]]
    return o[::-1]


@fused("crossbow+sawcaster", muzzle=[0, .092, .42], L=dict(p=[0, -.03, .16]), mag=[.05, .1, .06], off=[.2, .06, .02], act=[0, .1, .15], back=[0, .1, .02],
       junk=[[.14, .088, .29], [-.14, .088, .29], [.0, -.012, .27], [0, .045, -.1]],
       flash=dict(kind="ring", col="#eaf4d8", size=.3),
       fx=[dict(kind="smoke", at=[0, .085, .34], when="fire", col="#eef2e2", n=2)])
def buzzbolt(g):
    b = g.body
    # the wing: birch above and below, a layer of green between
    P = [_wing(-1 + 2 * i / 26) for i in range(27)]
    ch = lambda t: .03 + .062 * (1 - abs(2 * t - 1) ** 1.5)
    strap(b, P, ch, lambda t: .0085 + .0105 * (1 - abs(2 * t - 1) ** 1.5), BIRCH, side=Z, k=10, sq=.9)
    strap(b, P, lambda t: ch(t) + .009, lambda t: .0058, MOSS, side=Z, k=6, sq=.7)
    # a green stripe let in along the ridge, and one feather line behind it
    strap(b, P[2:-2], lambda t: .3 * ch(.077 + t * .846), lambda t: .0098 + .0105 * (1 - abs(2 * (.077 + t * .846) - 1) ** 1.5), MOSS, side=Z, k=6, sq=.8)
    for s in (-1, 1):
        # green tips that hold the string, two white bands inboard
        T = [_wing(s * (.86 + .14 * i / 5)) for i in range(6)] + [(s * (TIPX + .004), TIPY + .006, TIPZ - .022), (s * (TIPX - .003), TIPY + .014, TIPZ - .04)]
        strap(b, T, lambda t: .05 - .035 * t ** 1.5, lambda t: .0165 - .006 * t, MOSS, side=Z, k=8, sq=.8)
        for u in (.6, .665):
            strap(b, [_wing(s * (u + d)) for d in (0, .03)], lambda t: ch(.5 + (u + .015) / 2) + .008, lambda t: .0205, SNOW, side=Z, k=8, sq=.85)
        with b.at(s * (TIPX - .004), TIPY - .008, TIPZ + .006):
            b.lathe(0, 0, 0, [(0, -.006), (.0075, -.005), (.0075, .001), (.0045, .003), (.0045, .013), (.0075, .015), (.0065, .02), (0, .021)], BR2, n=10)
    # the body of the bird
    BODY = [(0, .023, -.198, .0075, .007), (0, .022, -.165, .0125, .0125), (0, .02, -.08, .019, .021), (0, .016, .0, .0235, .03), (0, .008, .08, .025, .032), (0, .004, .17, .0245, .033), (0, .012, .26, .026, .033), (0, .024, .33, .027, .03), (0, .034, .39, .022, .022)]
    loft(b, BODY, BIRCH, n=16, p=2.3, step=3)
    b.lathe(0, .036, .385, [(.0235, 0), (.0245, .004), (.021, .012), (.02, .02), (.0125, .034), (.0045, .046), (0, .049)], SNOW, n=18, axis="z")
    # a white line and a row of brass pins along the flank
    for s in (-1, 1):
        def flank(z, y):
            for u, v in zip(BODY, BODY[1:]):
                if u[2] <= z <= v[2]:
                    f = (z - u[2]) / (v[2] - u[2])
                    c, w, h = (u[k] + (v[k] - u[k]) * f for k in (1, 3, 4))
                    return (s * w * (1 - min(1, abs(y / h)) ** 2.3) ** (1 / 2.3) * 1.01, c + y, z)
        for z0, z1 in ((-.15, .098), (.222, .37)):
            b.tube([flank(z0 + (z1 - z0) * i / 8, .006) for i in range(9)], .0017, SNOW, n=4)
        for z in (.235, .27, .305, .34):
            x, y, _ = flank(z, -.008)
            b.ball(x * .985, y, z, .0033, BR2, sub=1)
    b.torus(0, .036, .387, .0235, .003, BR2, n=18, k=5, axis="z")
    # the forked tail
    for s in (-1, 1):
        Q = curve([(s * .003, .021, -.15), (s * .022, .026, -.195), (s * .062, .038, -.24), (s * .125, .06, -.3)], 4)
        strap(b, Q, lambda t: .022 + .03 * sin(PI * min(1, t * 1.1)) - .012 * t ** 4, lambda t: .0085 - .004 * t, BIRCH, side=X, k=8, sq=.85)
        strap(b, Q[-5:], lambda t: .0555 - .046 * t ** 1.6, lambda t: .0092 - .004 * t, MOSS, side=X, k=8, sq=.85)
    b.lathe(0, .0215, -.176, [(.0135, 0), (.0158, .002), (.0158, .012), (.0142, .014)], SNOW, n=16, axis="z")
    # a white saddle holds the wing on the body, two wing nuts on it
    strap(b, curve([(0, .058, .263), (0, .069, .285), (0, .069, .33), (0, .058, .352)], 3), .05, .009, SNOW, side=X, k=8, sq=.6)
    for s in (-1, 1):
        b.cyl(s * .0145, .07, .308, .0068, .008, BR2, n=10)
        strap(b, [(s * .0145 - .012, .083, .304), (s * .0145 - .005, .078, .307), (s * .0145 + .005, .078, .309), (s * .0145 + .012, .083, .312)], .009, .0035, BR2, side=Y, k=6)
    # rail for the blade, felt under it
    b.box(0, .04, .11, .022, .013, .22, SNOW, bev=.003)
    b.box(0, .0525, .11, .0085, .002, .216, INK, bev=0)
    for s in (-1, 1):
        for z in (-.004, .178):
            b.rod((s * .016, .035, z), (s * .05, .062, z), .0048, BR2, 8)
            b.lathe(s * .051, .06, z, [(.0, -.002), (.012, 0), (.012, .004), (.0145, .006), (.0145, .016), (.011, .0195), (0, .0205)], FELT, n=12)
    # felt where the left hand lies
    loft(b, [(0, .0045, .105, .0262, .034), (0, .001, .115, .0285, .0345), (0, -.001, .16, .0295, .036), (0, .003, .205, .029, .036), (0, .0065, .215, .0262, .034)], FELT, n=16, p=2.3, step=2)
    # the grip: felt, laced with white cord
    G = [(.002, .0, .0165, .025), (-.004, -.03, .0165, .021), (-.012, -.062, .018, .0235), (-.024, -.098, .017, .021), (-.031, -.116, .0195, .0245)]
    grip(b, FELT, G, n=14, p=2.3, step=3)
    for s in (-1, 1):
        for k in range(4):
            y0, y1 = -.022 - .021 * k, -.043 - .021 * k
            zz = lambda y: -.004 + (y + .03) * .29
            for u in (1, -1):
                b.tube([(s * .0172, y0 if u > 0 else y1, zz(y0) - .011 * u), (s * .0196, (y0 + y1) / 2, zz((y0 + y1) / 2)), (s * .0172, y1 if u > 0 else y0, zz(y1) + .011 * u)], .0016, CORD, n=4)
    with b.at(0, -.117, -.0315, rx=.24):
        b.lathe(0, 0, 0, [(0, -.012), (.012, -.011), (.0205, -.004), (.0215, .002), (.018, .005)], BIRCH_D, n=16)
    trigger(b, z=.043, y=-.018, mat=BR2, guard=BIRCH_D, z1=.1, low=-.066)
    # the string: each half turns about its tip
    O = (0, .0705, .026)
    for s, n in ((1, "l"), (-1, "r")):
        T = Vector((s * (TIPX - .004), TIPY + .001, TIPZ + .006))
        w = g.part("string_" + n, T, dict(kind="swing", axis="y", angle=s * .3, time=.16))
        d = Vector(O) - T
        w.tube([(0, 0, 0), d * .5, d], .0024, CORD, n=5)
        ring(w, (0, 0, 0), (0, 1, 0), .0062, .0024, CORD, n=10, k=5)
        with aim(w, d * .82, d):
            w.cyl(0, 0, 0, .0038, d.length * .17, MOSS, n=6)
    # the blade that comes back
    d = g.part("blade", (0, .083, .085), dict(kind="pull", by=[0, .02, .2], also=dict(kind="spin", axis="y", idle=0, fire=8)))
    slab(d, star(.162, .027, True), -.0014, .0028, EDGE, bev=0)
    slab(d, star(.15, .0165), -.0042, .0084, SNOW, bev=.0018)
    d.lathe(0, 0, 0, [(0, -.013), (.013, -.013), (.013, -.008), (.034, -.0062), (.034, .0062), (.028, .009), (.012, .0095), (.0095, .014), (.0, .0155)], MOSS, n=20)
    d.lathe(0, 0, 0, [(.0165, .0095), (.0165, .0112), (.0185, .0112), (.0185, .009)], BR2, n=18)
    loose.buzzbolt(g.loose("x_blade"), star, SNOW, EDGE, MOSS, BR2)


# ================================================================ Millwheel
OAK = M("a8845a", .72, 0, vary=.22, scale=8, streak=.45, edge="dcc096")
OAK_D = M("775a3c", .75, 0, vary=.22, scale=8, streak=.45, edge="b8986c")
SLATE = M("4f6f8e", .55, .05, edge="a7c0d6", vary=.08)
SLATE_L = M("6787a3", .6, .05, edge="b9cfe0", vary=.08)
SLATE_D = M("3b566f", .55, .1, edge="8ba7bf", vary=.08)
BRM = M("d8a649", .36, .5, edge="ffe6a8")
SACK = M("e9dcbc", .92, 0, vary=.1, scale=25, wear=0)
WATER = M("86b9d8", .12, .1, edge="e6f6ff", vary=.12, scale=14)
IRONB = M("55606b", .45, .4, edge="a9b6c0")


@fused("repeater+sawcaster", muzzle=[0, .043, .70], L=dict(p=[0, -.022, .325]), sight=[0, .148, .0], butt=[0, -.035, -.375], mag=[0, .13, .215], off=[.14, .0, .02], act=[0, -.06, .03],
       junk=[[.03, .05, .19], [.024, .045, .46], [-.03, .01, .3], [.026, -.03, -.24]],
       flash=dict(kind="star", col="#ffe0a0", size=.42),
       fx=[dict(kind="drip", at=[-.06, -.07, .06], when="always", col="#9cc7e6", n=2), dict(kind="drip", at=[-.06, .09, .2], when="fire", col="#b6dcf4", n=8), dict(kind="smoke", at=[0, .045, .66], when="fire", col="#d9d4c8", n=4)])
def millwheel(g):
    b = g.body
    CZ, CY, WX = .099, .052, -.0705
    # one oak timber from the heel to the mill house
    STOCK = [(0, -.035, -.365, .0215, .058), (0, -.034, -.29, .0225, .053), (0, -.022, -.2, .0215, .04), (0, -.004, -.12, .0185, .026), (0, .006, -.06, .0175, .0225), (0, .012, -.01, .0215, .03), (0, .016, .03, .0235, .036)]
    loft(b, STOCK, OAK, n=14, p=3, step=2)
    # the heel shod with iron
    loft(b, [(0, -.035, -.344, .0238, .0595), (0, -.035, -.35, .0245, .0605), (0, -.035, -.374, .0243, .061), (0, -.035, -.382, .02, .055)], SLATE_D, n=16, p=3, step=1)
    # a flour sack for the cheek, tied down
    loft(b, [(0, .024, -.312, .008, .006), (0, .02, -.3, .0225, .016), (0, .018, -.27, .0285, .0225), (0, .02, -.225, .0275, .0215), (0, .024, -.185, .0225, .016), (0, .027, -.168, .0105, .0075), (0, .031, -.158, .0075, .0065), (0, .036, -.142, .016, .012), (0, .037, -.139, .011, .008)], SACK, n=12, p=2.3, step=2)
    for z, k in ((-.268, 1.0), (-.208, .95)):
        c, w, h = (-.029, .0232, .05) if z < -.25 else (-.0225, .0222, .0405)
        q = [(0, .042, z), (.02, .0395, z), (.0295, .022, z), (.0265, .0, z), (w, c, z), (w * .8, c - h * .93, z), (0, c - h - .001, z)]
        q = curve(q, 2)
        b.tube(q + [(-x, y, zz) for x, y, zz in q[-2:0:-1]], .0022, CORD, n=4, closed=True)
    b.torus(0, .0305, -.158, .0085, .0025, CORD, n=12, k=4, axis="z")
    # the mill house: planks between corner posts, stone-blue sill
    b.box(0, -.018, .083, .04, .102, .15, OAK, bev=.002)
    for x in (-.0205, .0205):
        for z in (.011, .155):
            b.box(x, -.022, z, .009, .112, .012, OAK_D, bev=.0018)
        for y in (-.024, .072):
            b.box(x, y, .083, .0085, .011, .156, OAK_D, bev=.0018)
    for z in (.034, .058, .108, .132):
        b.box(-.0202, -.012, z, .0008, .083, .0016, INK, bev=0)
    b.box(0, -.029, .083, .054, .009, .168, SLATE_D, bev=.002)
    # the gables and the roof: four courses of slates to a side
    for z in (.012, .154):
        b.prism([(-.021, .083), (.021, .083), (0, .121)], .012, OAK, z=z, bev=0)
    rng = b.rng
    e0, e1 = Vector((.044, .0795)), Vector((.0, .1265))
    d = (e1 - e0)
    ln = d.length
    u = d / ln
    tilt = math.atan2(-u.x, u.y)
    for s in (-1, 1):
        with b.at(s * .021, .102, .083, rz=s * (PI / 2 - math.atan2(d.y, -d.x)) * 1):
            b.box(0, -ln / 2, 0, .004, ln, .196, OAK_D, bev=.001)
        for r in range(4):
            n = 6
            for i in range(n + (r % 2)):
                w = .2 / n
                z0 = .083 - .1 + (i - .5 * (r % 2)) * w
                a, c = max(z0, -.017), min(z0 + w, .183)
                p = e0 + d * (r / 4 - .02)
                L = ln * .31
                with b.at(s * (p.x + .0035 + u.y * .002), p.y + .003, (a + c) / 2, rz=s * (PI / 2 - math.atan2(d.y, -d.x) + .1)):
                    b.box(0, rng.uniform(-.0012, .0006), 0, .0036, L, c - a - .0016, (SLATE, SLATE_L, SLATE)[rng.randrange(3)] if rng.random() < .8 else SLATE_D, bev=0)
    b.tube([(0, .1285, -.019), (0, .1285, .185)], .005, BRM, n=8)
    for z in (-.02, .186):
        b.ball(0, .1285, z, .0075, BRM, sub=1)
    # notch and bead that stand on the ridge
    for s in (-1, 1):
        b.box(s * .0055, .13, .004, .005, .017, .006, BRM, bev=.001)
    # bearings of the axle
    for s in (-1, 1):
        boss(b, s * .0205, CY, CZ, [(.023, 0), (.023, .006), (.0185, .0085), (.0185, .012), (.012, .0125)], BRM, s=s, n=14)
    # barrel, eight-sided, held by a wooden flume
    b.cyl(0, .043, .155, .0175, .505, SLATE_D, n=8, axis="z", r2=.0145, rot=PI / 8, soft=20)
    FORE = [(0, .02, .158, .0235, .03), (0, .017, .2, .0262, .0335), (0, .016, .29, .027, .0345), (0, .021, .37, .0235, .0285), (0, .029, .415, .019, .0205), (0, .036, .437, .0165, .0135)]
    loft(b, FORE, OAK, n=16, p=2.8, step=2)
    for (x, y, z, w, h) in ((0, .0175, .185, .0268, .034), (0, .0245, .392, .0225, .0262)):
        loft(b, [(0, y, z - .006, w - .001, h - .001), (0, y, z - .004, w + .0012, h + .0012), (0, y, z + .006, w + .0012, h + .0012), (0, y, z + .008, w - .001, h - .001)], SLATE, n=16, p=2.8, step=1)
    # carved water on its flanks
    for s in (-1, 1):
        for k in range(1, 2):
            b.tube([(s * (.0268 - .0016 * max(0, (i - 6) / 4)), .018 + .0045 * sin(i * 1.5) - .008 * k, .208 + i * .0165) for i in range(11)], .0014, SLATE_L, n=4)
    # the race: a trough on trestles that swings out from above the barrel to the wheel
    R = curve([(0, .094, .585), (0, .092, .5), (-.008, .0895, .42), (-.033, .087, .34), (-.0615, .084, .285), (-.0685, .082, .239)], 3)
    strap(b, R, .034, .005, OAK_D, side=X, k=4, sq=1)
    for q in (-1, 1):
        strap(b, [(x + q * .0165, y + .0095, z) for x, y, z in R], .0045, .021, OAK, side=X, k=4, sq=1)
    strap(b, [(x, y + .0105, z) for x, y, z in R], .029, .004, WATER, side=X, k=4, sq=1)
    for z in (.32, .425, .53):
        x = [p for p in R if p[2] <= z][0][0]
        b.lathe(0, .043, z - .006, [(.012, 0), (.0195, .001), (.0195, .011), (.012, .012)], BRM, n=14, axis="z")
        for q in (-1, 1):
            b.beam((q * .013, .05, z), (x + q * .0185, .107, z), .006, .008, OAK_D, bev=0)
        b.beam((x - .024, .0895, z), (x + .024, .0895, z), .007, .009, OAK_D, bev=0)
    # the sluice gate at its head, with the sight bead on top
    for q in (-1, 1):
        b.box(q * .0195, .086, .585, .006, .043, .009, OAK_D, bev=.001)
    b.box(0, .126, .585, .05, .0065, .011, OAK_D, bev=.001)
    b.box(0, .09, .585, .032, .024, .004, SLATE, bev=.001)
    b.rod((0, .11, .585), (0, .142, .585), .0022, BRM, 6)
    b.ball(0, .1455, .585, .0048, BRM, sub=1)
    b.lathe(0, .043, .579, [(.012, 0), (.019, .001), (.019, .011), (.012, .012)], BRM, n=16, axis="z")
    b.beam((0, .055, .585), (0, .09, .585), .02, .009, OAK_D, bev=0)
    # bands and a crown of teeth at the muzzle
    for z, r in ((.625, .0165),):
        b.lathe(0, .043, z, [(.012, 0), (r + .001, .0), (r + .003, .003), (r + .003, .011), (r + .001, .014), (.012, .014)], BRM, n=18, axis="z")
    o = []
    for i in range(12):
        for q, r in ((0, .0215), (.25, .0275), (.6, .0275), (.85, .0215)):
            a = TAU * (i + q) / 12
            o.append((r * cos(a), .043 + r * sin(a)))
    b.prism(o, .014, BRM, z=.655, bev=0)
    b.lathe(0, .043, .662, [(.02, 0), (.0225, .004), (.0225, .022), (.0245, .028), (.022, .031), (.0125, .0305), (.0115, .01), (0, .009)], BRM, n=18, axis="z")
    b.cyl(0, .043, .676, .0112, .002, HOLE, n=14, axis="z")
    # the hopper: a square funnel of boards, toothed rounds heaped in it
    HZ = .218
    for k in range(4):
        with b.at(0, 0, HZ, ry=k * PI / 2):
            A, B = (.016, .062, .018), (.043, .128, .045)
            v = [(-A[0], A[1], A[2]), (A[0], A[1], A[2]), (B[0], B[1], B[2]), (-B[0], B[1], B[2])]
            solid(b, v + [(x * .86, y, z - .0045) for x, y, z in v], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], OAK, soft=20, bev=.001)
            b.beam((-.0475, .122, .0455), (.0475, .122, .0455), .009, .0055, SLATE, bev=.0012, roll=PI / 2)
    b.box(0, .056, HZ, .038, .011, .04, IRONB, bev=.002)
    b.box(0, .092, HZ, .056, .004, .056, INK, bev=0)
    for x, y, z, rx, rz in ((-.016, .104, -.014, .5, .3), (.014, .103, -.016, -.4, .5), (.0, .106, .014, .35, -.4), (-.02, .102, .018, 1.2, .1), (.021, .102, .013, .2, 1.1), (0, .111, -.002, .9, .4)):
        with b.at(x, y, HZ + z, rx=rx, rz=rz):
            o = [((.0125 if i % 2 else .0098) * cos(TAU * i / 14), (.0125 if i % 2 else .0098) * sin(TAU * i / 14)) for i in range(14)]
            b.prism(o, .0055, BRM, axis="y", bev=0)
            b.cyl(0, .005, 0, .006, .009, IRONB, n=6, r2=.003)
    side_loft(b, line([(.028, -.02), (.024, -.036), (.0255, -.05), (.033, -.061)], 2), oval(.0046, .0038, 6), BRM)
    # the wheel, its axle, and the cog on the far side: all one piece
    w = g.part("wheel", (0, CY, CZ), dict(kind="spin", axis="x", idle=.12, fire=1.6))
    N = 12
    for x in (WX - .0215, WX + .0215):
        hoop(w, (0, 0), [(-.0035, .092), (.0035, .092), (.0035, .108), (-.0035, .108)], 0, 360, 24, SLATE, x=x, soft=30)
        for i in range(6):
            a = TAU * (i + .5) / 6
            w.beam((x, .012 * sin(a), .012 * cos(a)), (x, .095 * sin(a), .095 * cos(a)), .0062, .012, OAK, bev=0)
    for i in range(N):
        a = TAU * i / N
        w.cyl(WX - .0275, .1 * sin(a), .1 * cos(a), .0036, .0025, BRM, n=6, axis="x")
    hoop(w, (0, 0), [(-.019, .089), (.019, .089), (.019, .093), (-.019, .093)], 0, 360, 24, OAK_D, x=WX, soft=30)
    for i in range(N):
        a = TAU * i / N
        with w.at(WX, 0, 0, rx=-a):
            w.box(0, -.0032, .109, .056, .006, .038, OAK, bev=0, rx=-.2)
    with w.at(0, 0, 0, rz=PI):
        w.lathe(-WX - .031, 0, 0, [(0, 0), (.015, .0005), (.0205, .004), (.0205, .013), (.018, .015), (.018, .046), (.0205, .048), (.0205, .057), (.015, .0605), (.0095, .062), (.0085, .069), (0, .071)], BRM, n=12, axis="x")
    w.cyl(-.045, 0, 0, .0085, .099, IRONB, n=10, axis="x")
    # the cog of apple wood with its pegs
    w.lathe(.036, 0, 0, [(0, 0), (.046, .0), (.0495, .003), (.0495, .009), (.046, .0115), (.017, .0115), (.017, .0145), (0, .0145)], OAK, n=20, axis="x")
    hoop(w, (0, 0), [(0, .032), (.0012, .032), (.0012, .035), (0, .035)], 0, 360, 20, SLATE, x=.0474)
    for i in range(16):
        a = TAU * i / 16
        with w.at(.042, 0, 0, rx=-a):
            w.box(0, -.0042, .054, .0095, .0084, .017, OAK_D, bev=0)
    w.lathe(.049, 0, 0, [(.0085, 0), (.0085, .003), (.006, .007), (0, .008)], BRM, n=12, axis="x")
    # the lever that lifts the sluice
    v = g.part("lever", (0, -.026, .068), dict(kind="swing", axis="x", angle=-.6, time=.3))
    side_loft(v, line([(.006, .004), (.004, -.018), (-.012, -.04), (-.04, -.054), (-.072, -.058), (-.108, -.052), (-.124, -.034), (-.112, -.017), (-.082, -.014), (-.05, -.018), (-.024, -.016), (-.004, -.004)], 2), oval(.0068, .0042, 6), IRONB)
    v.cyl(-.015, 0, 0, .0075, .03, BRM, n=12, axis="x", bev=.0012)
    loose.millwheel(g.loose("x_blade"), OAK, SLATE, BRM)


# ================================================================ Kitchen Drawer
ENAM = M("eee2c4", .42, 0, edge="fffaf0", vary=.03)
CHK = M("3a68ad", .42, 0, edge="a9c6ec", vary=.04)
CHERRY = M("b0693a", .55, 0, vary=.2, scale=9, streak=.35, edge="e3a873")
MAPLE = M("dcb27c", .55, 0, vary=.16, scale=9, streak=.35, edge="f6dfb4")
RHAND = M("cf3628", .4, 0, edge="ffa48e", vary=.03)
KNIFE = M("c6d2d8", .36, .45, edge="f4fafa", vary=.05)
WIRE = M("c3cdd1", .32, .5, edge="ffffff")
BLK = M("33343c", .45, .05, edge="8c8f9a")


def handle(m, L, r, mat, z=0., pins=2, band=KNIFE):
    """A turned kitchen handle along Z that ends at z"""
    m.lathe(0, 0, z - L, [(0, 0), (r * .8, .001), (r * 1.05, L * .08), (r, L * .3), (r * .78, L * .72), (r * .9, L * .93), (r * .7, L)], mat, n=8, axis="z")
    m.cyl(0, 0, z - L * .02, r * .72, .008, band, n=8, axis="z")


@fused("sawcaster+scattergun", muzzle=[0, .024, .52], L=dict(p=[0, -.056, .245]), sight=[0, .186, .0], butt=[0, -.05, -.335], mag=[.1, .11, .2], off=[.18, .06, .02], act=[0, -.03, .24], load=[-.07, -.3, .3, .34, .5, -.45],
       junk=[[.098, .1, .05], [.031, .03, .40], [-.03, -.05, -.25], [.098, .05, .02]],
       flash=dict(kind="fan", col="#fff0cc", size=.6),
       fx=[dict(kind="spark", at=[0, .22, .34], when="fire", col="#e8f2f6", n=9), dict(kind="smoke", at=[0, .024, .5], when="fire", col="#efe8d8", n=4)])
def kitchen_drawer(g):
    b = g.body
    TILT = .15
    # a bread board for a stock: its handle is the neck, stripes of maple in cherry wood
    BD = line([(.012, .03), (-.03, .024), (-.075, .016), (-.105, .02), (-.135, .03), (-.17, .034), (-.3, .026), (-.325, .02), (-.334, .0), (-.334, -.115), (-.326, -.134), (-.305, -.14), (-.19, -.112), (-.155, -.098), (-.128, -.066), (-.1, -.04), (-.06, -.03), (-.02, -.028), (.012, -.03)], 2)
    cut(b, CHERRY, lambda t: t.prism(BD[::-1], .034, CHERRY, axis="x", bev=0), lambda t: t.cyl(-.05, -.04, -.283, .019, .1, CHERRY, n=18, axis="x"), bev=.0045)
    for s in (-1, 1):
        for y0, y1, h in ((.004, -.004, .011), (-.0235, -.0785, .013)):
            q = [(-.314, y1 - .02), (-.314, y1 - .02 + h), (-.155, y0 - .012 + h), (-.07, y0 + .004 + h * .35), (-.07, y0 + .004), (-.155, y0 - .012)] if y0 > 0 else [(-.31, -.1), (-.31, -.1 + h), (-.16, -.071 + h), (-.16, -.071)]
            b.prism(q[::-1], .0016, MAPLE, x=s * .017, axis="x", bev=0)
    b.lathe(-.0185, -.04, -.283, [(.0185, 0), (.0225, .0), (.0225, .0015), (.0225, .0355), (.0225, .037), (.0185, .037), (.0185, 0)], CHK, n=14, axis="x")
    b.tube(curve([(0, -.058, -.29), (.012, -.05, -.3), (.016, -.07, -.345), (.004, -.12, -.355), (-.008, -.125, -.352), (-.016, -.07, -.345), (-.012, -.05, -.3), (0, -.058, -.29)], 3)[:-1], .0028, RHAND, n=5, closed=True)
    # the dresser: one enameled casting, open ahead for the drawer, and the barrel below it
    def body(t):
        with t.at(0, .058, .045, rx=-TILT):
            t.box(0, .004, 0, .196, .088, .15, None, bev=.016, seg=2)
        t.box(0, -.022, .05, .056, .09, .12, None, bev=.014)
        t.rod((0, .0, .02), (0, .0, -.026), .031, None, 16, r2=.0245)
        t.cyl(0, .024, .08, .036, .1, None, n=24, axis="z")
    def hole(t):
        with t.at(0, .058, .07, rx=-TILT):
            t.box(0, .0165, .0, .172, .063, .15, None, bev=0)
    cut(b, ENAM, lambda t: cast(t, ENAM, body, voxel=.0045, smooth=4, tris=800), hole, bev=0, soft=45)
    # a blue line round its mouth and a plinth of checks along the sides
    with b.at(0, .058, .045, rx=-TILT):
        for y in (.0085, .0835):
            b.box(0, y, .0765, .184, .0045, .004, CHK, bev=.001)
        for s in (-1, 1):
            b.box(s * .0915, .009, .0765, .0045, .079, .004, CHK, bev=.001)
            for i in range(8):
                for k in range(2):
                    if (i + k) % 2:
                        b.box(s * .0972, .012 + k * .0125, -.0445 + i * .0125, .002, .0125, .0125, CHK, bev=0)
        b.box(0, .0925, -.046, .13, .0035, .012, CHK, bev=.001)
        # rear notch
        for s in (-1, 1):
            b.box(s * .0062, .0915, -.02, .006, .026, .007, RHAND, bev=.0015)
        # the egg timer
        boss(b, -.0965, .052, .012, [(.027, 0), (.029, .002), (.029, .007), (.0265, .0095), (.0235, .0085), (0, .0085)], WIRE, s=-1, n=18)
        boss(b, -.105, .052, .012, [(.0235, 0), (0, .0003)], PORCELAIN, s=-1, n=18)
        for i in range(12):
            a = TAU * i / 12
            with b.at(-.1055, .052, .012, rx=-a):
                b.box(0, .0165, 0, .0009, .0045, .0024 if i % 3 == 0 else .0012, INK, bev=0)
    t_ = g.part("timer", (-.1055, .058 + .052 * cos(TILT) + .012 * sin(TILT), .045 - .052 * sin(TILT) + .012 * cos(TILT)), dict(kind="step", axis="-x", angle=.5236, time=.25))
    t_.prism([(-.003, -.006), (.003, -.006), (.0012, .0165), (-.0012, .0165)], .0018, RHAND, x=-.001, axis="x", bev=0)
    boss(t_, 0, 0, 0, [(.0052, 0), (.0052, .004), (.003, .0055), (0, .006)], RHAND, s=-1, n=10)
    # the wide barrel, a colander for a muzzle
    b.lathe(0, .024, .17, [(.034, 0), (.0305, .004), (.0305, .245), (.034, .249), (.034, .255)], ENAM, n=24, axis="z")
    for z in (.178, .405):
        b.lathe(0, .024, z, [(.030, 0), (.0332, .001), (.0332, .008), (.030, .009)], CHK, n=20, axis="z")
    CO = [(.031, .418), (.042, .421), (.056, .432), (.0675, .45), (.0745, .475), (.077, .497)]
    b.lathe(0, .024, 0, CO + [(.0835, .5), (.0835, .5035), (.073, .5015)] + [(r - .004, z + .0015) for r, z in CO[::-1][1:]] + [(.024, .421)], ENAM, n=22, axis="z", soft=45)
    b.lathe(0, .024, .4985, [(.0815, 0), (.0845, .001), (.0845, .0052), (.0815, .0062)], CHK, n=22, axis="z")
    b.cyl(0, .024, .42, .0285, .003, HOLE, n=20, axis="z")
    for k, n in ((1, 9), (2, 12), (3, 14)):
        (r0, z0), (r1, z1) = CO[k], CO[k + 1]
        r, z = (r0 + r1) / 2, (z0 + z1) / 2
        nz, nr = -(r1 - r0), (z1 - z0)
        q = math.hypot(nz, nr)
        for i in range(n):
            a = TAU * (i + .5 * (k % 2)) / n
            for u in (1, -1):
                o = (r - (0 if u > 0 else .004))
                with aim(b, (o * cos(a), .024 + o * sin(a), z + (0 if u > 0 else .0015)), Vector((o * cos(a), .024 + o * sin(a), z)) + Vector((nr / q * cos(a), nr / q * sin(a), nz / q)) * u):
                    b.lathe(0, 0, 0, [(.0044, -.0003), (0, .0009)], HOLE, n=7)
    for s in (-1, 1):
        b.tube(curve([(s * .079, .042, .493), (s * .096, .042, .488), (s * .102, .024, .486), (s * .096, .006, .488), (s * .079, .006, .493)], 2), .0036, CHK, n=5)
    # brackets of the rolling pin
    for z in (.128, .372):
        strap(b, curve([(0, -.004, z), (0, -.018, z), (0, -.0295, z)], 3), .018, .01, CHK, side=X, k=8)
        b.torus(0, -.0305, z, .0098, .0042, CHK, n=12, k=5, axis="z")
    # trigger like a teaspoon
    side_loft(b, line([(.045, -.018), (.04, -.032), (.041, -.046), (.049, -.058)], 3), oval(1, 1, 8), WIRE, size=lambda t: (.0028 + .0045 * max(0, t - .45) * 1.8, .003))
    side_loft(b, line([(.098, -.016), (.1, -.036), (.087, -.06), (.055, -.071), (.02, -.067), (.0, -.05), (-.012, -.028)], 3), oval(.0065, .0032, 6), CHK)
    # the rolling pin turns in the left hand
    r = g.part("pin", (0, -.0305, .25), dict(kind="step", axis="z", angle=1.0472, time=.3))
    r.lathe(0, 0, -.106, [(.008, 0), (.0225, .001), (.0255, .005), (.0262, .02), (.0262, .192), (.0255, .207), (.0225, .211), (.008, .212)], MAPLE, n=18, axis="z")
    for z in (-.088, .084):
        r.cyl(0, 0, z, .0267, .003, RHAND, n=16, axis="z")
    for u in (1, -1):
        with r.at(0, 0, 0, ry=0 if u > 0 else PI):
            r.lathe(0, 0, .104, [(.006, 0), (.006, .024), (.0085, .028), (.0125, .034), (.0135, .044), (.0105, .056), (0, .0615)], RHAND, n=10, axis="z")
    # the drawer
    D0 = (0, .0738, .115)
    back = Vector((0, -sin(TILT), -cos(TILT))) * .068
    d = g.part("drawer", D0, dict(kind="slide", by=[0, round(back.y, 4), round(back.z, 4)], back=.22))
    LZ = .192
    with d.at(0, 0, 0, rx=-TILT):
        z0, z1 = -.04, LZ
        d.box(0, .002, (z0 + z1) / 2, .164, .005, z1 - z0, MAPLE, bev=0)
        for s in (-1, 1):
            d.box(s * .0795, .002, (z0 + z1) / 2, .0075, .05, z1 - z0, MAPLE, bev=.0015)
        d.box(0, .002, z0, .164, .05, .007, MAPLE, bev=.0015)
        for x in (-.032, .03):
            d.box(x, .006, (z0 + z1) / 2, .0045, .037, z1 - z0 - .004, MAPLE, bev=.001)
        d.box(0, .0072, (z0 + z1) / 2, .15, .001, z1 - z0 - .01, CHK, bev=0)
        d.box(0, -.004, z1 + .002, .19, .064, .012, ENAM, bev=.004)
        for i in range(13):
            for k in range(4):
                if (i + k) % 2:
                    d.box(-.078 + i * .013, .002 + k * .013, z1 + .0083, .013, .013, .0012, CHK, bev=0)
        # cup handle and a knob
        d.lathe(0, .028, z1 + .008, [(.016, 0), (.016, .003), (.008, .005), (.007, .011), (.0135, .016), (.0145, .021), (.011, .026), (0, .028)], RHAND, n=12, axis="z")
        d.rod((0, .058, z1 + .002), (0, .075, z1), .0022, WIRE, 6)
        d.ball(0, .077, z1, .0046, RHAND, sub=1)
    # what is in it
    c = g.part("cutlery", (0, .0738 + .02, .115), dict(kind="slide", by=[0, round(back.y, 4), round(back.z, 4)], back=.22, also=dict(kind="swing", axis="x", angle=.07, time=.16)))

    def lay(x, y, z, up, out=0., roll=0.):
        return c.at(x, y, z, ry=out, rx=-up, rz=roll)
    # the cleaver
    with lay(-.06, .083, .153, .74, -.3, .1):
        handle(c, .085, .0095, BLK)
        BL = [(.004, -.011), (.018, -.04), (.112, -.046), (.122, -.038), (.122, .034), (.114, .04), (.02, .026), (.004, .012)]
        cut(c, KNIFE, lambda t: t.prism(BL[::-1], .005, KNIFE, axis="x", bev=0), lambda t: t.cyl(-.03, .022, .104, .0065, .06, KNIFE, n=12, axis="x"), bev=.0014)
        for s in (-1, 1):
            c.prism([(.018, -.0405), (.112, -.0465), (.1125, -.035), (.0185, -.0285)][::-1], .0012, WIRE, x=s * .0022, axis="x", bev=0)
    # the whisk
    with lay(.057, .083, .15, .86, .3):
        handle(c, .08, .0085, RHAND)
        c.lathe(0, 0, .004, [(.0062, 0), (.0062, .018), (.0045, .02)], WIRE, n=8, axis="z")
        for i in range(4):
            a = PI * i / 4
            q = curve([(.003, .015), (.012, .045), (.0265, .088), (.0265, .112), (.015, .132), (0, .1385)], 2)[::1]
            q = [(p[0], p[1]) for p in q]
            q += [(-x, z) for x, z in q[-2::-1]]
            c.tube([(x * cos(a), x * sin(a), z - .0006 * i) for x, z in q], .0017, WIRE, n=3)
    # the pizza wheel
    with lay(-.0235, .077, .163, .46, -.1, .15):
        handle(c, .085, .0085, RHAND)
        for s in (-1, 1):
            c.beam((s * .003, 0, .002), (s * .0052, 0, .046), .003, .009, KNIFE, bev=0, roll=PI / 2)
    # a serving fork, a bread knife, a can opener
    with lay(.0195, .077, .163, .56, .1):
        handle(c, .08, .0075, BLK)
        strap(c, [(0, 0, .0), (0, .001, .03), (0, .005, .05), (0, .006, .06)], lambda t: .006 + .017 * t ** 3, .0032, WIRE, side=X, k=6)
        for x in (-.0095, 0, .0095):
            c.tube([(x, .006, .058), (x, .005, .08), (x, .009, .108)], .0021, WIRE, n=5, r2=.0006)
    with lay(.0385, .082, .145, 1.25, .2, -.1):
        handle(c, .08, .0085, CHERRY)
        q = [(.0, -.007)] + [(.012 + k * .0125 + u, -.011 + v) for k in range(9) for u, v in ((0, 0), (.007, .004))] + [(.128, .002), (.12, .01), (.0, .0075)]
        c.prism(q[::-1], .003, KNIFE, axis="x", bev=0)
    with lay(-.041, .08, .145, 1.42, -.2):
        handle(c, .075, .0082, CHERRY)
        c.prism([(.0, -.005), (.03, -.006), (.035, -.018), (.043, -.02), (.046, -.008), (.066, .002), (.058, .014), (.03, .008), (.0, .006)][::-1], .0042, WIRE, axis="x", bev=.0008)
        c.torus(.0035, .001, .038, .0085, .0018, CHK, n=10, k=4, axis="x")
    # its wheel turns by itself
    M4 = Matrix.Translation((-.0235, .077, .163)) @ Matrix.Rotation(-.1, 4, "Y") @ Matrix.Rotation(-.46, 4, "X") @ Matrix.Rotation(.15, 4, "Z")
    p = Vector((0, .0738 + .02, .115)) + M4 @ Vector((0, 0, .044))
    ax = M4.to_3x3() @ X
    w = g.part("wheel", [round(v, 4) for v in p], dict(kind="slide", by=[0, round(back.y, 4), round(back.z, 4)], back=.22, also=dict(kind="spin", axis=[round(v, 4) for v in ax], idle=0, fire=4)))
    w.stack.append(Matrix.Translation((0, 0, 0)) @ M4.to_3x3().to_4x4())
    w.lathe(-.0016, 0, 0, [(0, 0), (.026, .0), (.0325, .0016), (.026, .0032), (0, .0032)], KNIFE, n=20, axis="x")
    w.lathe(-.0062, 0, 0, [(0, 0), (.0062, .0008), (.0062, .0116), (0, .0124)], RHAND, n=10, axis="x")
    for i in range(5):
        a = TAU * i / 5
        w.cyl(-.0019, .017 * sin(a), .017 * cos(a), .0034, .0038, HOLE, n=7, axis="x")
    loose.cleaver(g.loose("x_blade"), KNIFE, WIRE, RHAND)


# ================================================================ Lawn Care
GRASS = M("4f9a34", .45, .05, edge="b8e38e", vary=.05)
GRASS_D = M("2f6a2c", .48, .05, edge="86bd6a", vary=.05)
WHEEL = M("d4382a", .45, .05, edge="ffa48e", vary=.03)
LINEC = M("f3e6c0", .5, 0, edge="fffaf0", vary=.02)
TIRE = M("3d3d42", .85, 0, edge="7a7a80", vary=.05)
ASHG = M("d9a868", .55, 0, vary=.16, scale=9, streak=.35, edge="f6dcae")
SHARP = M("b3c0c6", .38, .45, edge="ffffff")
STEELM = M("6e7a82", .42, .45, edge="c3ced4")
BRL = M("dba545", .36, .5, edge="ffe6a8")


@fused("sawcaster+thumper", muzzle=[0, .035, .5], L=dict(p=[0, -.036, .135]), mag=[.085, .05, .12], off=[.2, .0, .02], act=[.04, .075, -.01], turn=.04,
       junk=[[0, .137, .305], [.05, .115, .05], [-.05, .115, .16], [.125, .06, .25]],
       flash=dict(kind="bloom", col="#ffd37a", size=.55),
       fx=[dict(kind="spark", at=[.07, .02, .45], when="fire", col="#ffcf70", n=6), dict(kind="spark", at=[-.07, .02, .45], when="fire", col="#ffcf70", n=6),
           dict(kind="smoke", at=[0, .08, .4], when="fire", col="#d6e0c4", n=6), dict(kind="ember", at=[0, .04, .44], when="fire", col="#9ed860", n=8)])
def lawn_care(g):
    b = g.body
    AY, AZ, WX, WR = .03, .37, .158, .118
    DY = .052
    # the frame: a heart of cast iron from the hand to the drum, two cheeks that carry the reel, a yoke between
    def frame(t):
        loft(t, [(0, .03, -.05, .017, .02), (0, .026, -.015, .0235, .033), (0, .02, .03, .026, .034), (0, .05, .058, .035, .046)], None, n=16, p=2.6)
        t.cyl(0, DY, .046, .056, .016, None, n=28, axis="z")
        t.cyl(0, DY, .206, .066, .018, None, n=28, axis="z", r2=.05)
        for s in (-1, 1):
            loft(t, [(s * .02, DY - .0, .214, .03, .036), (s * .075, .048, .245, .022, .024), (s * .122, .04, .29, .011, .021), (s * .1335, .032, .345, .0062, .026), (s * .1335, AY, AZ, .0062, .03), (s * .1335, AY - .004, .395, .0062, .018)], None, n=14, p=2.8)
            loft(t, [(s * .1335, .028, .33, .006, .022), (s * .1335, -.015, .305, .006, .016), (s * .1335, -.042, .285, .006, .0145)], None, n=12, p=2.8)
    cast(b, GRASS_D, frame, voxel=.0043, smooth=5, tris=1050)
    # grass guard over the back of the reel, two cream lines on it
    sec = [(-.128, .0835), (.128, .0835), (.128, .0875), (-.128, .0875)]
    hoop(b, (AZ, AY), sec, 72, 172, 10, GRASS, soft=40)
    for x in (-.106, .106):
        hoop(b, (AZ, AY), [(-.003, .087), (.003, .087), (.003, .0886), (-.003, .0886)], 76, 168, 10, LINEC, x=x)
    hoop(b, (AZ, AY), [(-.1315, .0815), (.1315, .0815), (.1315, .0895), (-.1315, .0895)], 68, 73, 1, LINEC)
    # a daisy on it
    a = math.radians(112)
    n = Vector((0, sin(a), cos(a)))
    q = Vector((0, AY, AZ)) + n * .0872
    with aim(b, q, q + n):
        for i in range(9):
            with b.at(0, 0, 0, ry=TAU * i / 9):
                loft(b, [(0, .0012, .006, .003, .0012), (0, .0026, .016, .0056, .0016), (0, .0022, .0255, .0022, .001)], SNOW, n=6, step=1)
        b.lathe(0, 0, 0, [(.0088, .0), (.0088, .003), (.006, .0056), (0, .0066)], BRL, n=12)
    # the fixed knife under the reel and the wooden roller behind it
    b.beam((-.13, -.043, .352), (.13, -.043, .352), .026, .007, SHARP, bev=.001, roll=.35)
    b.rod((-.137, -.046, .285), (.137, -.046, .285), .0055, STEELM, 8)
    for x in (-.0855, 0, .0855):
        b.lathe(x - .0405, -.046, .285, [(.006, 0), (.0195, .001), (.0215, .004), (.0215, .077), (.0195, .08), (.006, .081)], ASHG, n=10, axis="x")
    # the long handle: two green rails from the axle up over the drum to a cross bar
    BARY, BARZ = .19, -.112
    for s in (-1, 1):
        R = curve([(s * .1405, AY, AZ - .002), (s * .138, .075, .315), (s * .122, .118, .235), (s * .09, .138, .13), (s * .052, .15, .02), (s * .026, .168, -.07), (s * .018, BARY - .004, BARZ)], 3)
        b.tube(R, .0066, GRASS, n=7)
        b.lathe(s * .1335, AY, AZ, [(.0165, .004), (.0165, .013), (.011, .0145), (0, .0145)] if s > 0 else [(0, -.0145), (.011, -.0145), (.0165, -.013), (.0165, -.004)], BRL, n=14, axis="x")
        with aim(b, R[11], R[12]):
            b.cyl(0, 0, 0, .0088, .012, LINEC, n=10)
    for k, (x, y, z) in enumerate(((.0905, .138, .13), (.0375, .16, -.027))):
        b.rod((-x, y, z), (x, y, z), .005, GRASS_D, 8)
    b.lathe(0, .03, -.062, [(0, 0), (.0105, .001), (.0135, .005), (.0135, .009), (.0195, .0125), (.0195, .019)], BRL, n=16, axis="z")
    b.rod((0, .16, -.027), (0, .056, -.012), .0062, GRASS_D, 8, r2=.0095)
    b.lathe(-.048, BARY, BARZ, [(.0065, 0), (.0115, .001), (.0115, .095), (.0065, .096)], GRASS_D, n=12, axis="x")
    for s in (-1, 1):
        with b.at(s * .046, BARY, BARZ, rz=-s * PI / 2):
            b.lathe(0, 0, 0, [(.0125, 0), (.0135, .002), (.0125, .005), (.0132, .012), (.0155, .028), (.0145, .05), (.0125, .06), (.0135, .066), (.009, .071), (0, .072)], WHEEL, n=12)
    # the grip: turned ash like the handle of a spade
    G = [(.002, .004, .0165, .0225), (-.003, -.02, .0145, .018), (-.012, -.052, .0175, .0225), (-.022, -.082, .0155, .0185), (-.028, -.1, .0165, .0195), (-.032, -.114, .02, .024)]
    grip(b, ASHG, G, n=14, p=2.1, step=3)
    with b.at(0, -.026, -.0045, rx=.26):
        b.lathe(0, 0, 0, [(.0152, -.004), (.0185, -.0025), (.0185, .003), (.0152, .0045)], LINEC, n=14)
    trigger(b, z=.043, y=-.012, mat=BRL, guard=GRASS_D, z1=.095, low=-.06)
    # the drum of charges: turns one place with every bite
    w = g.part("drum", (0, DY, .132), dict(kind="step", axis="z", angle=round(TAU / 6, 4), time=.18))
    K = 48
    def rr(i):
        q = cos(6 * TAU * i / K)
        return .0745 - .013 * max(0, q) ** 1.2
    sweep(w, [(0, 0, z) for z in (-.066, -.062, -.03, .03, .064, .069)], [(rr(i) * cos(TAU * i / K), rr(i) * sin(TAU * i / K)) for i in range(K)], GRASS, scale=lambda t: (.94, 1, 1, 1, 1, .94)[round(t * 5)], soft=40)
    for i in range(6):
        a = TAU * i / 6
        c, s = cos(a), sin(a)
        # a charge lies in every flute: red paper, brass ends
        w.lathe(.0655 * c, .0655 * s, -.052, [(0, 0), (.0105, .001), (.0125, .003), (.0125, .017), (.0115, .018)], BRL, n=9, axis="z")
        w.lathe(.0655 * c, .0655 * s, -.034, [(.0115, 0), (.0115, .071), (0, .0765)], WHEEL, n=9, axis="z")
        a += TAU / 12
        with w.at(0, 0, 0, rz=a - PI / 2):
            w.box(0, .0725, 0, .0036, .0032, .112, LINEC, bev=0)
    w.lathe(0, 0, -.074, [(.0, 0), (.02, 0), (.02, .006), (.04, .009)], BRL, n=18, axis="z")
    # the wheels
    for s, nm in ((1, "l"), (-1, "r")):
        h = g.part("wheel_" + nm, (s * WX, AY, AZ), dict(kind="spin", axis="x", idle=0, fire=1.1))
        hoop(h, (0, 0), [(-.0115, WR - .009), (.0115, WR - .009), (.0125, WR - .004), (.0085, WR), (-.0085, WR), (-.0125, WR - .004)], 0, 360, 26, TIRE, soft=35)
        hoop(h, (0, 0), [(-.0105, WR - .0165), (.0105, WR - .0165), (.0105, WR - .008), (-.0105, WR - .008)], 0, 360, 26, WHEEL, soft=35)
        for i in range(7):
            a = TAU * i / 7
            P = [(0, r * sin(a + t), r * cos(a + t)) for r, t in ((.014, 0), (.04, .1), (.07, .32), (.104, .66))]
            strap(h, curve(P, 2), lambda t: .0135 - .004 * t, .0085, WHEEL, side=X, k=4, sq=1)
        with h.at(0, 0, 0, rz=-s * PI / 2):
            h.lathe(0, 0, 0, [(.017, -.012), (.0215, -.009), (.0215, .008), (.0165, .013), (.0165, .0155), (.011, .018), (0, .0195)], LINEC, n=14)
            h.cyl(0, .018, 0, .0062, .005, BRL, n=6)
    # the reel: five blades that wind round the axle
    r = g.part("reel", (0, AY, AZ), dict(kind="spin", axis="x", idle=.35, fire=5))
    r.cyl(-.13, 0, 0, .0085, .26, STEELM, n=10, axis="x")
    HX, RR = .122, .074
    for x in (-HX + .008, -.04, .04, HX - .008):
        r.cyl(x - .0035, 0, 0, .017, .007, WHEEL, n=12, axis="x")
        for i in range(5):
            a = TAU * i / 5 + 1.25 * (x / HX)
            r.beam((x, .012 * sin(a), .012 * cos(a)), (x, .064 * sin(a), .064 * cos(a)), .0055, .012, WHEEL, bev=0, roll=PI / 2)
    N = 12
    for i in range(5):
        vs, fs = [], []
        for k in range(N + 1):
            x = -HX + 2 * HX * k / N
            a = TAU * i / 5 + 1.25 * (x / HX)
            u = Vector((0, sin(a), cos(a)))
            v = Vector((0, cos(a), -sin(a)))
            for rad, off in ((RR, .004), (RR - .002, .0072), (RR - .02, -.0015), (RR - .02, -.0055)):
                vs.append(tuple(Vector((x, 0, 0)) + u * rad + v * off))
        for k in range(N):
            for j in range(4):
                q0, q1 = k * 4 + j, k * 4 + (j + 1) % 4
                fs.append((q0, q1, q1 + 4, q0 + 4))
        fs += [(0, 1, 2, 3), tuple(N * 4 + j for j in range(4))]
        solid(r, vs, fs, SHARP, soft=30)
    # the pull cord at the back
    h = g.part("cord", (.026, DY + .012, .045), dict(kind="slide", by=[0, .012, -.05], back=.3))
    h.tube([(0, 0, .0), (0, .002, -.03), (0, .005, -.052)], .0022, CORD, n=5)
    with h.at(-.016, .005, -.056, rz=-PI / 2):
        h.lathe(0, 0, 0, [(0, 0), (.005, .001), (.0065, .006), (.0052, .016), (.0065, .026), (.005, .031), (0, .032)], WHEEL, n=10)
    loose.lawn_care(g.loose("x_blade"), SHARP, WHEEL, GRASS, LINEC)
