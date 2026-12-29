"""Four bows that are also something else: a rifle, a fan, a lightning conductor and a garden hose."""
import math
from contextlib import contextmanager

import bmesh
from mathutils import Matrix, Vector

from fuse import cast, cut, curve, fused, mirror
from meshlib import PI, Mat

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
K = dict(rust=0, dirt=0, wear=.3)
BRS = Mat("dcb05c", .34, .5, vary=.06, edge="ffe6ae", **K)
BRS_D = Mat("9a7038", .42, .5, vary=.08, edge="e0b468", **K)
DARK = Mat("2b2f33", .6, .2, vary=.05, edge="6d757a", **K)
STEEL = Mat("a9b0b2", .36, .55, vary=.05, edge="e8ecec", **K)
CORD = Mat("eadfc2", .85, vary=.08, **K)


# ---------------------------------------------------------------- small shapes used by all four
def fn(v):
    return v if callable(v) else (lambda t: v)


def strap(m, path, w, h, mat, side=X, k=10, sq=.75, soft=50):
    """A bar with rounded edges along a path. w: its width along side, h: its thickness across, both may be functions of 0 to 1 along the way"""
    P = [Vector(p) for p in path]
    N = len(P)
    w, h, side = fn(w), fn(h), Vector(side).normalized()
    bm = bmesh.new()
    rows = []
    for i, p in enumerate(P):
        t = (P[min(N - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        a = (side - t * side.dot(t)).normalized()
        b = t.cross(a)
        q = i / (N - 1)
        row = []
        for j in range(k):
            g = 2 * PI * (j + .5) / k
            c, s = math.cos(g), math.sin(g)
            row.append(bm.verts.new(p + a * (math.copysign(abs(c) ** sq, c) * w(q) / 2) + b * (math.copysign(abs(s) ** sq, s) * h(q) / 2)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(k):
            bm.faces.new((a[j], a[(j + 1) % k], b[(j + 1) % k], b[j]))
    bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    m._bevel(bm, 0)
    m.add(bm, mat, None, soft)


def keys(*kv):
    """A soft step through (place, value) pairs, places from 0 to 1"""
    def f(t):
        for (a, u), (b, v) in zip(kv, kv[1:]):
            if t <= b:
                q = (t - a) / max(1e-6, b - a)
                q = max(0, min(1, q))
                return u + (v - u) * q * q * (3 - 2 * q)
        return kv[-1][1]
    return f


@contextmanager
def aim(m, a, b=None, roll=0):
    """Draw as if standing at a and looking up at b: +Y runs from a to b"""
    a = Vector(a)
    d = (Vector(b) - a) if b is not None else Y
    q = Y.rotation_difference(d).to_matrix().to_4x4()
    m.stack.append(m.stack[-1] @ Matrix.Translation(a) @ q @ Matrix.Rotation(roll, 4, "Y"))
    try:
        yield d.length
    finally:
        m.stack.pop()


def coil(m, R, r, h, turns, mat, seg=12, n=5, R2=None):
    """A spring standing on 0,0,0"""
    N = int(turns * seg)
    R2 = R if R2 is None else R2
    m.tube([((R + (R2 - R) * i / N) * math.cos(2 * PI * i / seg), h * i / N, (R + (R2 - R) * i / N) * math.sin(2 * PI * i / seg)) for i in range(N + 1)], r, mat, n=n)


def screw(m, p, out, r=.006, mat=BRS, h=.003):
    """A slotted screw head, out: the way it faces"""
    p = Vector(p)
    with aim(m, p - Vector(out) * .001, p + Vector(out) * h, roll=.6):
        m.cyl(0, 0, 0, r, h + .001, mat, n=10, bev=.0008)
        m.box(0, h + .0008, 0, r * 1.5, .0007, r * .3, DARK, bev=0)


def ring(m, p, d, R, r, mat, n=16, k=6):
    with aim(m, p, Vector(p) + Vector(d)):
        m.torus(0, 0, 0, R, r, mat, n=n, k=k)


def fletch(m, z, L, h, r, mat, turn=0.0, n=3):
    """Feathers round a bolt that lies along Z on the line 0,0"""
    for i in range(n):
        a = turn + i * 2 * PI / n
        c, s = math.sin(a), math.cos(a)
        v = [(c * r, s * r, z), (c * (r + h * .75), s * (r + h * .75), z - .004), (c * (r + h), s * (r + h), z + L * .15), (c * (r + h * .55), s * (r + h * .55), z + L * .6), (c * r, s * r, z + L)]
        o = Vector((s, -c, 0)) * .0009
        vs = [tuple(Vector(q) + o) for q in v] + [tuple(Vector(q) - o) for q in v]
        bm = bmesh.new()
        q = [bm.verts.new(p) for p in vs]
        bm.faces.new(q[:5])
        bm.faces.new(q[5:][::-1])
        for j in range(5):
            bm.faces.new((q[j], q[5 + j], q[5 + (j + 1) % 5], q[(j + 1) % 5]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        m._bevel(bm, 0)
        m.add(bm, mat)


def bolt(m, L, r, shaft, tip, feather, turn=0.0, fl=.06, fh=.014, head=.05):
    """A bolt along Z, its nock at 0"""
    m.cyl(0, 0, 0, r, L - head * .8, shaft, n=8, axis="z")
    m.cyl(0, 0, -.004, r * 1.35, .012, tip, n=8, axis="z")
    m.lathe(0, 0, L - head, [(r * 1.05, 0), (r * 1.7, head * .12), (r * 1.7, head * .3), (r * 1.15, head * .4), (r * 1.9, head * .55), (0, head)], tip, n=8, axis="z")
    fletch(m, .018, fl, fh, r * .8, feather, turn)


# ================================================================ Long Reach: a rifle as slender as a heron
WAL = Mat("86502f", .42, vary=.2, scale=5, streak=.25, edge="c99a68", **K)
GRN = Mat("2f7159", .34, .18, vary=.05, edge="8fc0a4", **K)
GRN_F = Mat("3c8a6c", .7, vary=.08, **K)
ASHW = Mat("e2c794", .6, vary=.1, **K)


@fused("crossbow+repeater", muzzle=[0, .056, .76], L=dict(p=[0, -.034, .18]), sight=[0, .128, .0], butt=[0, -.01, -.345],
       act=[0, .056, .3], back=[0, .056, .1], mag=[.04, .01, -.14], off=[.14, -.02, -.12],
       junk=[[.024, .02, .4], [-.024, .02, .33], [.02, -.03, -.3], [-.03, .03, .1]],
       flash=dict(kind="ring", col="#d9f2c8", size=.22),
       fx=[dict(kind="smoke", at=[0, .056, .72], when="fire", col="#e8efe0", n=2)])
def long_reach(g):
    b = g.body
    # walnut stock with a window for the drum
    def stock(t):
        strap(t, curve([(0, -.012, -.336), (0, -.01, -.3), (0, -.004, -.262), (0, 0, -.225)]), keys((0, .036), (1, .03)), keys((0, .128), (.5, .118), (1, .112)), WAL)
        strap(t, curve([(0, .04, -.3), (0, .056, -.25), (0, .067, -.19), (0, .068, -.12), (0, .054, -.05), (0, .03, .03)]), .029, keys((0, .03), (.4, .019), (.7, .019), (1, .04)), WAL)
        strap(t, curve([(0, -.055, -.3), (0, -.052, -.23), (0, -.047, -.15), (0, -.036, -.07), (0, -.01, -.02)]), .027, keys((0, .032), (.4, .02), (.7, .019), (1, .04)), WAL)
        strap(t, curve([(0, .015, -.018), (0, -.04, -.022), (0, -.09, -.04), (0, -.132, -.05)]), keys((0, .034), (.6, .031), (1, .036)), keys((0, .055), (.45, .042), (.8, .038), (1, .046)), WAL)
    cast(b, WAL, stock, voxel=.0036, tris=1350)
    strap(b, curve([(0, .055, -.316), (0, .051, -.331), (0, .03, -.335), (0, -.012, -.337), (0, -.056, -.335), (0, -.0755, -.331), (0, -.077, -.316)], 3), keys((0, .034), (.2, .038), (.8, .038), (1, .034)), keys((0, .005), (.25, .012), (.75, .012), (1, .005)), BRS, k=12)
    strap(b, [(0, -.128, -.0495), (0, -.137, -.0515)], keys((0, .04), (1, .036)), keys((0, .05), (1, .045)), BRS, k=12)
    for s in (-1, 1):  # a feather let into the wood
        F = [(-.325, -.03), (-.312, -.006), (-.288, .02), (-.256, .034), (-.262, .006), (-.284, -.018)]
        b.prism(F, .0025, BRS, x=s * .0162, axis="x", bev=.0006)
        b.rod((s * .0178, -.036, -.329), (s * .0168, .03, -.262), .0011, WAL, 4)
    # the drum turns on this axle
    b.cyl(0, .008, -.236, .006, .185, STEEL, n=8, axis="z")
    b.lathe(0, .008, -.236, [(.018, 0), (.018, .008), (.01, .012), (0, .012)], BRS, n=12, axis="z")
    
    # green enamel receiver
    def rec(t):
        strap(t, curve([(0, .02, -.056), (0, .022, 0), (0, .02, .07), (0, .02, .15)]), keys((0, .032), (.3, .044), (.7, .042), (1, .036)), keys((0, .078), (.35, .068), (1, .05)), GRN)
        strap(t, curve([(0, 0, .02), (0, -.018, .06), (0, 0, .1)]), .024, .034, GRN)
    cast(b, GRN, rec, voxel=.0034, tris=700)
    # walnut fore-end, slit from below for the lower string
    cut(b, WAL, lambda t: strap(t, curve([(0, .019, .135), (0, .018, .2), (0, .021, .3), (0, .023, .45), (0, .024, .6)]), keys((0, .036), (.2, .041), (.45, .03), (1, .025)), keys((0, .05), (.2, .053), (.45, .042), (1, .034)), WAL, k=12),
        lambda t: t.box(0, -.06, .275, .006, .085, .13, DARK, bev=0), bev=0)
    for z, w, h in ((.146, .043, .057), (.36, .034, .044), (.57, .03, .04)):
        strap(b, [(0, .0205, z - .006), (0, .0205, z + .006)], w, h, BRS, k=12)
    # rail
    mirror(lambda s: b.box(s * .0062, .043, .35, .004, .0095, .6, BRS, bev=.001))
    # the breast: a green casting that opens into an eye to look through, and grows into both limbs
    def breast(t):
        strap(t, curve([(0, .026, .56), (0, .028, .62), (0, .044, .68), (0, .054, .715)]), keys((0, .026), (.4, .042), (1, .034)), keys((0, .036), (.4, .062), (1, .036)), GRN)
        for s in (-1, 1):
            strap(t, curve([(s * .013, .04, .635), (s * .023, .085, .612), (s * .025, .125, .592), (s * .014, .165, .58), (0, .195, .582)]), .013, keys((0, .034), (.5, .02), (1, .02)), GRN)
        strap(t, curve([(0, .02, .63), (0, -.03, .607), (0, -.07, .592), (0, -.115, .594)]), keys((0, .034), (.5, .022), (1, .02)), keys((0, .05), (.5, .024), (1, .018)), GRN)
    cast(b, GRN, breast, voxel=.0034, tris=1250)
    b.lathe(0, .056, .708, [(.012, 0), (.0195, .002), (.0205, .008), (.0165, .014), (.0165, .03), (.0195, .036), (.019, .044), (.0125, .046), (.0105, .03)], BRS, n=16, axis="z")
    b.cyl(0, .056, .72, .011, .006, DARK, n=12, axis="z")
    # limbs with the curve of a long neck
    U = curve([(0, .185, .58), (0, .235, .586), (0, .285, .622), (0, .318, .682), (0, .326, .735)], 5)
    D = curve([(0, -.105, .592), (0, -.15, .598), (0, -.19, .63), (0, -.212, .68), (0, -.216, .722)], 5)
    for P in (U, D):
        strap(b, P, keys((0, .027), (1, .013)), keys((0, .021), (.5, .016), (1, .008)), GRN, k=8)
        q = Vector(P[-1])
        d = (q - Vector(P[-3])).normalized()
        strap(b, [q - d * .034, q - d * .012, q + d * .008], keys((0, .0165), (1, .013)), keys((0, .0125), (1, .009)), BRS)
        b.ball(*(q + d * .01), .0085, BRS, sub=1)
        strap(b, P[2:5], .0292, .023, CORD, k=8)
    # tall thin sight
    mirror(lambda s: b.box(s * .0085, .05, .012, .003, .1, .004, BRS, bev=.0008))
    b.box(0, .15, .012, .02, .004, .004, BRS, bev=.001)
    b.box(0, .054, .012, .024, .008, .02, BRS_D, bev=.002)
    ring(b, (0, .128, .012), Z, .0068, .0016, BRS, n=14, k=5)
    ring(b, (0, .128, .612), Z, .009, .0014, BRS, n=14, k=5)
    b.rod((0, .137, .612), (0, .178, .592), .0014, BRS)
    # side plates and screws
    for s in (-1, 1):
        strap(b, curve([(s * .0212, .02, -.022), (s * .0222, .024, .03), (s * .0205, .02, .095)], 5), .003, keys((0, .012), (.4, .032), (1, .01)), BRS, k=8)
        screw(b, (s * .0235, .024, .022), (s, 0, 0), .0055, STEEL)
        screw(b, (s * .0225, .021, .07), (s, 0, 0), .0035, STEEL)
        screw(b, (s * .012, -.018, .06), (s, 0, 0), .0075, BRS)
    b.tube(curve([(0, -.012, .022), (0, -.03, .02), (0, -.043, .028)], 4), .0032, STEEL, n=6)
    # a drum of six bolts behind the grip
    d = g.part("drum", (0, .008, -.145), dict(kind="step", axis="z", angle=PI / 3, time=.4))
    for z in (-.082, .052):
        cut(d, GRN, lambda t: t.cyl(0, 0, z, .0405, .024, GRN, n=18, axis="z"), lambda t: [t.cyl(.046 * math.cos(i * PI / 3 + PI / 6), .046 * math.sin(i * PI / 3 + PI / 6), z - .01, .012, .05, GRN, n=6, axis="z") for i in range(6)], bev=.0012)
        d.lathe(0, 0, z - .002 if z < 0 else z + .02, [(.0, 0), (.016, 0), (.018, .004), (.016, .008), (0, .008)], BRS, n=12, axis="z")
    d.cyl(0, 0, -.06, .013, .115, BRS_D, n=10, axis="z")
    for i in range(6):
        a = i * PI / 3 + PI / 2
        with d.at(.0275 * math.cos(a), .0275 * math.sin(a), -.088):
            d.cyl(0, 0, 0, .0058, .148, ASHW, n=6, axis="z")
            d.lathe(0, 0, .144, [(.0065, 0), (.0085, .005), (0, .022)], BRS, n=6, axis="z")
            d.cyl(0, 0, -.004, .008, .008, BRS, n=6, axis="z")
    # the lever: a brass loop with the curl of a treble clef
    v = g.part("lever", (0, -.018, .06), dict(kind="swing", axis="x", angle=-.75, time=.45))
    strap(v, curve([(0, .004, .002), (0, -.03, .006), (0, -.075, .002), (0, -.122, -.022), (0, -.146, -.066), (0, -.14, -.112), (0, -.112, -.13), (0, -.093, -.112), (0, -.1, -.094)], 4), keys((0, .017), (.3, .013), (1, .01)), keys((0, .017), (.25, .009), (1, .0085)), BRS, k=8)
    v.ball(0, -.102, -.095, .009, BRS, sub=1)
    # the string, up and down
    n = Vector((0, .056, .1))
    for name, tip, a in (("high", (0, .318, .702), -.1), ("low", (0, -.211, .69), .1)):
        s = g.part(name, tip, dict(kind="swing", axis="x", angle=a, time=.22))
        s.rod((0, 0, 0), n - Vector(tip), .0019, CORD, 5)
        e = (n - Vector(tip)).normalized()
        s.rod(e * -.004, e * .045, .0034, GRN_F, 6)
        s.rod((n - Vector(tip)) - e * .03, (n - Vector(tip)), .0032, GRN_F, 6)
    # the bolt that lies ready, and the claw that brings it
    q = g.part("bolt", (0, .056, .1), dict(kind="slide", by=[0, 0, -.16], back=.4))
    bolt(q, .5, .0044, ASHW, BRS, GRN_F, turn=PI / 3, fl=.085, fh=.013, head=.06)
    q.box(0, -.012, -.01, .016, .016, .02, STEEL, bev=.003)


# ================================================================ Harrow: a hand fan with five bolts on its ribs
PLUM = Mat("7a2840", .3, .08, vary=.05, edge="d98a94", **K)
PLUM_D = Mat("5e2036", .34, .08, vary=.06, edge="b06a78", **K)
SILK = Mat("efe2c4", .62, vary=.04, ao=.7, **K)
ASH2 = Mat("c08a4a", .45, vary=.1, **K)
GOLD = Mat("e2b75e", .6, .2, vary=.06, **K)
SILK_R = Mat("b03c52", .6, vary=.04, ao=.7, **K)
HUB = Vector((0, .04, .075))
RIB = [(k, math.radians(17) * k, math.radians((0, 4, 11)[abs(k)])) for k in range(-2, 3)]


def fan(a, e, r, up=0.0):
    """A place on the fan, from its hub: a to the side, e of lift, r out, up above the rib"""
    return Vector((math.sin(a) * math.cos(e) * r, math.sin(e) * r + up, math.cos(a) * math.cos(e) * r))


def lift(a):
    return math.radians(11) * (abs(a) / math.radians(34)) ** 1.6


@fused("crossbow+scattergun", muzzle=[[math.sin(a) * .47, .062 + .47 * math.sin(e), .075 + math.cos(a) * .47] for _, a, e in RIB], L=dict(p=[0, -.038, .19]), sight=[0, .1, .02], butt=[0, -.03, -.335],
       act=[0, .06, .3], back=[0, .06, .17], mag=[0, .06, .2], off=[.12, .1, -.04],
       junk=[[.03, .0, .12], [-.03, .0, .12], [.026, -.03, -.2], [-.026, -.03, -.24]],
       flash=dict(kind="fan", col="#ffe2c0", size=.4),
       fx=[dict(kind="smoke", at=[0, .06, .5], when="fire", col="#f2e6d6", n=2)])
def harrow(g):
    b = g.body
    def stock(t):
        strap(t, curve([(0, -.04, -.33), (0, -.034, -.27), (0, -.016, -.18), (0, .008, -.09), (0, .018, -.02), (0, .016, .07)]), keys((0, .042), (.3, .046), (.6, .036), (1, .05)), keys((0, .138), (.2, .124), (.5, .064), (.72, .05), (1, .044)), PLUM, k=14)
        strap(t, curve([(0, .012, -.015), (0, -.045, -.022), (0, -.09, -.04), (0, -.125, -.05)]), keys((0, .034), (.6, .031), (1, .035)), keys((0, .055), (.45, .042), (.8, .037), (1, .043)), PLUM)
        strap(t, curve([(0, .012, .05), (0, -.004, .11), (0, -.012, .18), (0, -.008, .26), (0, .01, .35), (0, .036, .43), (0, .044, .47)]), keys((0, .05), (.4, .046), (.7, .026), (1, .022)), keys((0, .05), (.35, .036), (.65, .02), (1, .02)), PLUM)
        t.cyl(0, -.004, .075, .036, .03, PLUM, n=20)
    cast(b, PLUM, stock, voxel=.0038, tris=2000)
    strap(b, curve([(0, .033, -.31), (0, .0295, -.329), (0, .008, -.3335), (0, -.04, -.335), (0, -.09, -.333), (0, -.11, -.329), (0, -.107, -.308)], 3), keys((0, .04), (.2, .045), (.8, .045), (1, .04)), keys((0, .005), (.25, .014), (.75, .014), (1, .005)), BRS, k=12)
    strap(b, [(0, -.121, -.0485), (0, -.131, -.0515)], keys((0, .039), (1, .035)), keys((0, .047), (1, .042)), BRS, k=12)
    for s in (-1, 1):  # a small gilt fan let into each side of the stock
        for i in range(5):
            a = PI + .1 + (i - 2) * .27
            c = Vector((s * .0222, -.022, -.2))
            u = Vector((0, math.sin(a), math.cos(a)))
            b.rod(c + u * .016, c + u * .062, .0014, BRS, 4, r2=.0022)
        b.tube([c + Vector((s * .0003, math.sin(PI + .1 + d * .09) * .066, math.cos(PI + .1 + d * .09) * .066)) for d in range(-7, 8, 2)], .0018, BRS, n=5)
        screw(b, c, (s, 0, 0), .0055, BRS)
    # hub: the hinge pin the whole fan turns on
    b.lathe(*(HUB + Vector((0, -.02, 0))), [(.036, 0), (.043, .003), (.044, .009), (.04, .013), (.02, .0145)], BRS, n=22)
    b.cyl(*(HUB + Vector((0, -.01, 0))), .0135, .03, BRS_D, n=14)
    b.lathe(*(HUB + Vector((0, .013, 0))), [(.0, -.002), (.026, -.002), (.03, .001), (.029, .005), (.02, .008), (.011, .0095), (.0105, .014), (0, .0155)], BRS, n=22)
    b.box(HUB.x, HUB.y + .0282, HUB.z, .017, .0008, .003, DARK, bev=0, ry=.5)
    # middle rib, the spine
    strap(b, [HUB + fan(0, 0, .0), HUB + fan(0, 0, .2), HUB + fan(0, 0, .4)], keys((0, .02), (1, .026)), .013, PLUM_D)
    # the sear: a brass comb with a notch for every nock
    strap(b, curve([HUB + fan(math.radians(d), lift(math.radians(d)), .1, .009) for d in (-42, -30, -15, 0, 15, 30, 42)], 3), .012, .009, BRS, side=Y)
    # one stave across all five
    A = [math.radians(d) for d in range(-40, 41, 5)]
    P = [HUB + fan(a, lift(a), .4) for a in A]
    E = lambda s: [HUB + Vector((s * x, y, z)) for x, y, z in ((.312, .094, .247), (.358, .108, .212), (.398, .116, .204), (.428, .12, .226))]
    strap(b, curve(E(-1)[::-1] + P + E(1), 2), keys((0, .011), (.16, .02), (.5, .036), (.84, .02), (1, .011)), keys((0, .009), (.16, .016), (.5, .022), (.84, .016), (1, .009)), PLUM, side=Y, k=10)
    for s in (-1, 1):
        q = [Vector(p) for p in E(s)]
        d = (q[3] - q[2]).normalized()
        strap(b, [q[3] - d * .02, q[3], q[3] + d * .006], keys((0, .0145), (1, .01)), keys((0, .0125), (1, .009)), BRS, side=Y, k=8)
        for i, a in enumerate((29, 42)):  # bindings
            c = [HUB + fan(math.radians(s * (a + d)), lift(math.radians(a + d)), .4) for d in (-1.3, 1.3)]
            strap(b, c, .031 - i * .003, .0245 - i * .003, GOLD, side=Y, k=10)
        o = q[3] - d * .012
        w = g.part("string" + "lr"[s < 0], o, dict(kind="swing", axis="y", angle=s * .1, time=.22))
        w.tube([p - o for p in [o] + [HUB + fan(s * abs(a), e, .115, .021) for _, a, e in RIB[:3]]], .0021, CORD, n=5)
        w.rod((0, 0, 0), (HUB + fan(s * math.radians(34), math.radians(11), .115, .021) - o) * .1, .0036, GOLD, 6)
    # rests on the stave
    for k, a, e in RIB:
        with b.at(*(HUB + fan(a, e, .4, .0125)), ry=a, rx=-e):
            b.prism([(-.013, -.006), (.013, -.006), (.011, .009), (.007, .009), (.0, .002), (-.007, .009), (-.011, .009)], .022, BRS, bev=.0012)
    # twin hammers, two triggers
    h = g.part("hammers", (0, .034, .022), dict(kind="swing", axis="x", angle=.8, time=.3))
    for s in (-1, 1):
        strap(h, curve([(s * .013, -.004, 0), (s * .013, .018, -.004), (s * .013, .032, -.017), (s * .013, .036, -.032)], 3), keys((0, .008), (1, .011)), keys((0, .014), (.5, .009), (1, .006)), STEEL, k=8)
        b.tube(curve([(0, -.004, .012 + s * .01), (0, -.022, .009 + s * .01), (0, -.036, .015 + s * .01)], 3), .003, STEEL, n=6)
        strap(b, curve([(s * .021, .02, -.052), (s * .0245, .02, 0), (s * .0265, .014, .05)]), .0035, keys((0, .008), (.4, .026), (1, .014)), BRS, k=8)
        screw(b, (s * .026, .0195, -.002), (s, 0, 0), .0055, STEEL)
        screw(b, (s * .0255, .0195, -.03), (s, 0, 0), .003, STEEL)
    h.cyl(-.022, 0, 0, .006, .044, BRS, n=10, axis="x")
    b.tube(curve([(0, -.006, .055), (0, -.036, .052), (0, -.056, .028), (0, -.054, .0), (0, -.048, -.01)], 4), .004, BRS, n=7)
    # silk cord and tassel
    t = g.part("tassel", (0, -.133, -.052), dict(kind="lag", axis="x", angle=.6))
    t.torus(0, -.006, 0, .006, .0022, BRS, n=10, k=5, axis="x")
    t.tube(curve([(0, -.012, 0), (.002, -.028, .001), (-.001, -.044, 0)], 4), .0026, GOLD, n=5)
    t.ball(0, -.05, 0, .0095, GOLD, sub=2)
    t.lathe(0, -.112, 0, [(.0, .002), (.0125, 0), (.0115, .02), (.009, .04), (.0075, .054), (0, .056)], SILK_R, n=12)
    t.lathe(0, -.066, 0, [(.0088, 0), (.0096, .003), (.0088, .006)], GOLD, n=12)
    for k, a, e in RIB:
        m = b if k == 0 else g.part(f"rib{k + 2}", HUB, dict(kind="open", axis="y", angle=-a * .85, when="reload"))
        O = HUB if k == 0 else Vector((0, 0, 0))
        if k:
            strap(m, [O + fan(a, e, .02), O + fan(a, e, .2), O + fan(a, e, .385)], keys((0, .018), (1, .024)), .011, PLUM_D, side=fan(a + PI / 2, 0, 1))
            a1, e1 = a * (abs(k) - 1) / abs(k), math.radians((0, 4, 11)[abs(k) - 1])
            N = 6
            for r0, r1, mt in ((.14, .165, SILK_R), (.165, .325, SILK), (.325, .331, GOLD), (.331, .376, SILK_R)):
                vs = []
                for i in range(N + 1):
                    q = i / N
                    for r in (r0, r1):
                        vs.append(tuple(fan(a1 + (a - a1) * q, e1 + (e - e1) * q, r, (.007 if i % 2 else -.004) * r / .37)))
                fs = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N)]
                m.faces(vs, fs if k > 0 else [f[::-1] for f in fs], mt, soft=10, double=True)
        m.stack.append(m.stack[-1] @ Matrix.Translation(O + fan(a, e, .115, .022)) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Rotation(-e, 4, "X"))
        bolt(m, .36, .0054, ASH2, BRS, PLUM, turn=PI / 3, fl=.07, fh=.013, head=.055)
        m.stack.pop()


# ================================================================ Lightning Rod: two conductors with a wire between them
PORC = Mat("567fa3", .22, .05, vary=.04, edge="b9d2e2", **K)
PORC_L = Mat("dbe4e4", .22, .03, vary=.03, edge="ffffff", **K)
COP = Mat("d98658", .3, .5, vary=.06, edge="ffc8a0", **K)
COP_D = Mat("8a4e30", .42, .45, vary=.08, edge="d99468", **K)
HIDE = Mat("38454f", .8, vary=.1, edge="70828e", **K)
BLUE = Mat("54c4ff", .4, glow=.95, wear=0, dirt=0, vary=.03)


def sheds(n, R0, R1, step, r=.02, lip=.0035, fine=True):
    """The outline of a porcelain insulator with n skirts, from its foot up"""
    p = [(0, 0), (r + .002, 0), (r + .003, .004)]
    for i in range(n):
        R, y = R0 + (R1 - R0) * i / max(1, n - 1), .006 + i * step
        if not fine:
            p += [(r, y + step * .16), (R - lip * .4, y + step * .02), (R, y + step * .02 + lip * 1.2), (r + (R - r) * .36, y + step * .55)]
            continue
        p += [(r, y + step * .16), (R - lip, y + step * .02), (R, y + step * .02 + lip * .8), (R - lip, y + step * .02 + lip * 2), (r + (R - r) * .38, y + step * .5), (r, y + step * .8)]
    h = .006 + n * step
    return p + [(r, h), (0, h)]


@fused("arcrod+crossbow", muzzle=[0, .066, .62], L=dict(p=[0, -.026, .18]), sight=[0, .108, 0], butt=[0, 0, -.335],
       act=[0, .066, .3], back=[0, .066, .09], mag=[0, .066, .2], off=[.12, .1, -.04],
       junk=[[.03, .0, .1], [-.03, .0, .1], [.026, -.0, .35], [-.03, .01, -.08]],
       flash=dict(kind="star", col="#7fd4ff", size=.45),
       fx=[dict(kind="arc", at=[.262, .236, .612], to=[-.262, .236, .612], when="always", col="#8fdcff", n=2), dict(kind="arc", at=[.262, .236, .612], to=[0, .066, .62], when="fire", col="#c8f2ff", n=5), dict(kind="arc", at=[-.262, .236, .612], to=[0, .066, .62], when="fire", col="#c8f2ff", n=5)])
def lightning_rod(g):
    b = g.body
    # the stock is one great line insulator with a leather shoulder pad
    b.lathe(0, .006, -.302, sheds(4, .058, .043, .046, .0205, .0038), PORC_L, n=20, axis="z")
    b.lathe(0, .006, -.332, [(0, 0), (.034, 0), (.043, .004), (.045, .012), (.041, .02), (.026, .024), (.024, .032), (0, .032)], HIDE, n=18, axis="z")
    b.lathe(0, .006, -.116, [(.022, 0), (.0275, .002), (.0285, .01), (.0255, .018), (.0255, .03)], COP, n=14, axis="z")
    # porcelain body and grip, poured in one
    def rec(t):
        strap(t, curve([(0, .008, -.1), (0, .014, -.04), (0, .02, .03), (0, .016, .09), (0, .012, .125)]), keys((0, .046), (.45, .056), (1, .048)), keys((0, .046), (.45, .078), (1, .048)), PORC, k=16, sq=.9)
        strap(t, curve([(0, .0, -.015), (0, -.045, -.022), (0, -.09, -.04), (0, -.128, -.05)]), keys((0, .038), (.45, .033), (.75, .034), (1, .036)), keys((0, .06), (.4, .042), (.7, .042), (1, .042)), PORC, k=14, sq=.85)
        strap(t, curve([(0, -.012, .05), (0, -.022, .075), (0, -.006, .11)]), .03, .03, PORC)
    cast(b, PORC, rec, voxel=.0036, tris=860)
    strap(b, [(0, -.124, -.0492), (0, -.1345, -.0522)], keys((0, .04), (1, .036)), keys((0, .047), (1, .042)), COP, k=14)
    # a window on each side with a coil that glows
    for s in (-1, 1):
        with aim(b, (s * .0225, .02, .025), (s * .04, .02, .025)):
            b.lathe(0, 0, 0, [(.02, 0), (.02, .007), (.0165, .0085), (.0145, .006), (.0145, .002)], COP, n=14)
            b.cyl(0, .002, 0, .0148, .0015, DARK, n=16)
        for i in range(4):
            b.rod((s * .0262, .012, .0155 + i * .0063), (s * .0262, .028, .0155 + i * .0063), .0017, BLUE, 5)
        screw(b, (s * .0262, .02, .062), (s, 0, 0), .0045, COP)
        screw(b, (s * .0268, .016, -.018), (s, 0, 0), .0045, COP)
    b.tube(curve([(0, -.01, .024), (0, -.03, .02), (0, -.043, .027)], 3), .0034, COP_D, n=6)
    b.tube(curve([(0, -.012, .07), (0, -.04, .064), (0, -.058, .036), (0, -.055, .002), (0, -.05, -.004)], 4), .004, COP, n=7)
    # the core: white porcelain, a leather sleeve for the hand, then a winding of copper
    b.cyl(0, .012, .11, .018, .32, PORC_L, n=16, axis="z")
    b.lathe(0, .012, .12, [(.022, 0), (.0275, .002), (.0275, .01), (.022, .012)], COP, n=14, axis="z")
    b.lathe(0, .012, .132, [(.022, 0), (.0245, .004), (.0255, .045), (.0245, .09), (.022, .094)], HIDE, n=16, axis="z")
    b.lathe(0, .012, .226, [(.022, 0), (.0275, .002), (.0275, .01), (.022, .012)], COP, n=14, axis="z")
    for i in range(7):
        ring(b, (0, .012, .251 + i * .0195), Z, .0205, .0074, COP, n=12, k=4)
    # bridge that carries the bolt over the winding
    for z in (.1, .238):
        b.box(0, .03, z, .016, .031, .01, COP, bev=.002)
    mirror(lambda s: b.box(s * .0062, .0575, .245, .0035, .007, .31, COP, bev=.001))
    # the fork
    def yoke(t):
        t.ball(0, .016, .425, .036, PORC, sub=3, s=(1.1, 1, 1.3))
        t.ball(0, .042, .432, .02, PORC, sub=3, s=(1.1, 1, 1.6))
        for s in (-1, 1):
            t.rod((0, .02, .425), (s * .068, .066, .467), .023, PORC, 14, r2=.0195)
    cast(b, PORC, yoke, voxel=.0036, tris=470)
    b.lathe(0, .016, .458, [(.021, 0), (.021, .012), (.015, .017), (0, .018)], COP, n=18, axis="z")
    b.box(0, .056, .41, .02, .008, .03, COP, bev=.002)
    for s in (-1, 1):
        A, T = Vector((s * .06, .061, .462)), Vector((s * .262, .236, .612))
        with aim(b, A, T) as L:
            b.lathe(0, 0, 0, [(.0195, 0), (.0235, .002), (.0235, .01), (.018, .013)], COP, n=14)
            b.lathe(0, .008, 0, sheds(3, .041, .031, .023, .0125, .003, False), PORC_L, n=15)
            b.lathe(0, .083, 0, [(.0145, 0), (.0195, .002), (.0195, .007), (.01, .01)], COP, n=16)
            b.cyl(0, .085, 0, .0062, L - .085, COP, n=8, r2=.0045)
            with b.at(0, .094, 0):
                coil(b, .0165, .0042, .103, 5, COP, seg=8, n=4, R2=.0088)
            b.lathe(0, .197, 0, [(.0045, 0), (.0115, .002), (.0115, .007), (.005, .01)], COP, n=12)
            b.lathe(0, L, 0, [(.0245 * math.sin(PI * i / 9), -.0245 * math.cos(PI * i / 8)) for i in range(8)] + [(.0055, .0242), (.0036, .0285), (0, .046)], COP, n=12, soft=60)
        n = Vector((0, .066, .09))
        q = g.part("wire" + "lr"[s < 0], T, dict(kind="swing", axis="y", angle=s * .1, time=.22))
        q.rod((0, 0, 0), n - T, .0022, BLUE, 5)
    # compass ring to aim through
    ring(b, (0, .108, .0), Z, .0165, .0022, COP, n=16, k=4)
    b.box(0, .052, 0, .012, .04, .006, COP, bev=.0015)
    for i in range(4):
        a = i * PI / 2
        b.rod((.0155 * math.cos(a), .108 + .0155 * math.sin(a), 0), (.0055 * math.cos(a), .108 + .0055 * math.sin(a), 0), .0012, COP, 4)
    # the bolt is the arrow of a weather vane
    q = g.part("bolt", (0, .066, .09), dict(kind="slide", by=[0, 0, -.08], back=.4))
    q.cyl(0, 0, 0, .0048, .43, COP, n=8, axis="z")
    q.prism([(-.034, .388), (0, .408), (.034, .388), (0, .505)], .007, COP, y=-.0035, axis="y", bev=.0022)
    mirror(lambda s: q.prism([(s * x, z) for x, z in [(.003, .028), (.033, .002), (.038, .052), (.03, .072), (.033, .09), (.003, .15)][::s]], .0045, PORC_L, y=-.00225, axis="y", bev=.001))
    q.lathe(0, 0, .168, [(.0048, 0), (.009, .003), (.009, .009), (.0048, .012)], COP, n=8, axis="z")
    q.lathe(0, 0, .36, [(.0048, 0), (.008, .004), (.0048, .008)], COP, n=8, axis="z")
    # four cups that turn in the wind and charge the winding
    w = g.part("cups", (0, -.03, .425), dict(kind="spin", axis="y", idle=.35, fire=5))
    w.cyl(0, -.04, 0, .0045, .07, COP, n=8)
    w.lathe(0, -.044, 0, [(0, -.004), (.0085, 0), (.01, .006), (.0085, .013), (0, .014)], COP, n=12)
    for i in range(3):
        a = i * 2 * PI / 3 + .4
        with w.at(0, -.037, 0, ry=a):
            w.rod((0, 0, 0), (.044, 0, 0), .0024, COP, 5)
            w.lathe(.054, 0, -.004, [(0, -.0165), (.009, -.014), (.0145, -.007), (.0162, .001), (.0145, .0012), (.012, -.006), (0, -.012)], PORC_L, n=10, axis="z")
    # and a chain to earth
    c = g.part("earth", (0, -.03, -.108), dict(kind="lag", axis="x", angle=.5))
    b.torus(0, -.024, -.105, .0065, .002, COP, n=10, k=5, axis="x")
    for i in range(5):
        with c.at(0, -.006 - i * .0125, 0, ry=(i % 2) * PI / 2, s=(1, 1.45, 1)):
            c.torus(0, 0, 0, .0052, .0016, COP, n=7, k=3, axis="z")
    c.lathe(0, -.0995, 0, [(0, 0), (.0045, .01), (.007, .026), (.0045, .03), (0, .031)], COP, n=10)


# ================================================================ Water Pistol: a bow with a goldfish bowl for a belly and a hose for a string
RED = Mat("d23a2a", .28, .06, vary=.04, edge="ff9a80", **K)
GLS = Mat("a9dbe8", .08, .05, glow=.06, vary=.02, ao=.3, wear=0, dirt=0)
WAT = Mat("3fa3cc", .1, .05, glow=.12, vary=.08, scale=9, ao=.3, wear=0, dirt=0)
WAT_L = Mat("8fd6ea", .1, .05, glow=.14, vary=.05, scale=9, ao=.3, wear=0, dirt=0)
COPW = Mat("d08455", .32, .5, vary=.06, edge="ffc8a0", **K)
HOSE = Mat("eadcb8", .9, vary=.08, scale=8, **K)
FISH = Mat("ff8a2a", .3, .05, glow=.12, vary=.12, scale=14, wear=0, dirt=0)
FISH_L = Mat("ffe0b0", .35, .05, glow=.1, vary=.05, wear=0, dirt=0)
C0 = Vector((0, .082, .03))
BOWL = [(.03, -.122), (.054, -.112), (.079, -.092), (.098, -.062), (.109, -.028), (.112, .006), (.109, .038), (.098, .07), (.082, .094), (.062, .112), (.05, .12)]


def bowl_r(z):
    for (r0, a), (r1, c) in zip(BOWL, BOWL[1:]):
        if z <= c:
            return r0 + (r1 - r0) * max(0, z - a) / (c - a)
    return BOWL[-1][0]


@fused("crossbow+hose", muzzle=[0, .075, .62], L=dict(p=[0, -.085, .2]),
       mag=[0, .21, .03], off=[.1, .3, 0], act=[.03, .145, .264], turn=.03,
       junk=[[.045, -.015, .2], [-.045, -.015, .2], [.03, .1, .3], [-.03, -.045, .06]],
       flash=dict(kind="spit", col="#bfeaff", size=.45),
       fx=[dict(kind="steam", at=[0, .075, .62], when="fire", col="#d8f4ff", n=5), dict(kind="drip", at=[0, .045, .61], when="always", col="#9fdcf4", n=1)])
def water_pistol(g):
    b = g.body
    # clear glass, so what shows is the water, its surface, and the light on the glass
    lvl = .022
    solid = [(0, BOWL[0][1])] + [(r - .002, z) for r, z in BOWL] + [(0, BOWL[-1][1])]
    cut(b, WAT, lambda t: t.lathe(*C0, solid, WAT, n=26, axis="z"), lambda t: t.box(0, C0.y + lvl, 0, .5, .3, .8, WAT, bev=0), bev=0, soft=50)
    W = lambda z: math.sqrt(max(0, (bowl_r(z) - .002) ** 2 - lvl ** 2))
    zs = [z for _, z in BOWL if bowl_r(z) > lvl + .006]
    edge = [(W(z), z) for z in zs] + [(-W(z), z) for z in zs[::-1]]
    b.tube([(x, C0.y + lvl, C0.z + z) for x, z in edge], .0022, WAT_L, n=5, closed=True)
    for r, a0, a1, z0 in ((.04, -1.0, .8, .0), (.055, -.6, 1.2, .0), (.05, 2.6, 4.2, 0)):
        b.tube([(r * math.sin(a0 + (a1 - a0) * i / 8), C0.y + lvl, C0.z + .01 + z0 + 1.05 * r * math.cos(a0 + (a1 - a0) * i / 8)) for i in range(9)], .0014, WAT_L, n=3)
    # the thick rims of the glass, held in the end caps
    for z0, z1 in ((-.1, -.092), (.09, .099)):
        q = [z0, z1]
        b.lathe(*C0, [(bowl_r(z) + .0015, z) for z in q] + [(bowl_r(z) - .005, z) for z in q[::-1]] + [(bowl_r(z0) + .0015, z0)], GLS, n=24, axis="z")
    # red enamel: cradle, both grips and the collar in one casting
    def frame(t):
        und = [(0, C0.y - bowl_r(z) - .004, C0.z + z) for z in (-.115, -.1, -.08, -.05, -.01, .035, .08, .112)] + [(0, .024, .165)]
        strap(t, und, keys((0, .03), (.5, .042), (1, .05)), .018, RED, k=12)
        strap(t, curve([(0, -.012, .004), (0, -.06, -.006), (0, -.105, -.022), (0, -.142, -.034)]), keys((0, .042), (.45, .034), (.75, .036), (1, .037)), keys((0, .064), (.4, .043), (.75, .043), (1, .044)), RED, k=14, sq=.85)
        strap(t, curve([(0, .045, .17), (0, .0, .178), (0, -.06, .192), (0, -.1, .199), (0, -.136, .202)]), keys((0, .05), (.3, .044), (.6, .033), (1, .035)), keys((0, .05), (.3, .05), (.6, .036), (1, .037)), RED, k=14, sq=.85)
        t.lathe(0, C0.y - .002, .15, [(.0, 0), (.062, .0), (.066, .008), (.063, .026), (.05, .05), (.038, .066), (0, .066)], RED, n=24, axis="z")
        t.lathe(0, C0.y - .002, -.107, [(0, 0), (.03, 0), (.039, .006), (.058, .022), (.056, .028), (0, .028)], RED, n=24, axis="z")
        for s in (-1, 1):
            t.rod((s * .02, .078, .185), (s * .062, .079, .2), .018, RED, 12, r2=.0165)
    cast(b, RED, frame, voxel=.0038, tris=1360)
    for q0, q1, w, h in (((0, -.138, -.0327), (0, -.1475, -.0358), .041, .048), ((0, -.131, .2016), (0, -.141, .2026), .039, .041)):
        strap(b, [q0, q1], keys((0, w), (1, w - .004)), keys((0, h), (1, h - .005)), BRS, k=14)
    # brass hoops round the glass
    for z in (-.046, .062):
        b.torus(C0.x, C0.y, C0.z + z, bowl_r(z) + .0015, .0036, BRS, n=24, k=4, axis="z")
    P = [(0, C0.y + bowl_r(z) + .002, C0.z + z) for z in (-.108, -.092, -.07, -.045, -.02, .006, .035, .065, .09, .106)]
    strap(b, [(0, .125, -.09)] + P + [(0, .143, .152), (0, .14, .16)], keys((0, .01), (.35, .012), (.6, .018), (1, .014)), .0045, BRS, k=8)
    # filler neck
    b.lathe(0, C0.y + .106, .03, [(.03, 0), (.029, .007), (.02, .011), (.02, .02), (.0, .02)], BRS, n=20)
    k = g.part("cap", (0, C0.y + .126, .008), dict(kind="open", axis="x", angle=-1.7, when="reload"))
    k.lathe(0, 0, .022, [(0, 0), (.0235, 0), (.0245, .003), (.0245, .01), (.0215, .013), (.01, .0145), (.0055, .018), (.0055, .022), (0, .022)], RED, n=16)
    k.ball(0, .028, .022, .009, BRS, sub=1)
    k.cyl(-.01, .003, 0, .0042, .02, BRS, n=8, axis="x")
    b.box(0, C0.y + .1145, .007, .012, .012, .008, BRS, bev=.002)
    # gauge, facing whoever holds it
    with aim(b, (.0, .138, .19), (.0, .176, .158)):
        b.lathe(0, 0, 0, [(.012, 0), (.012, .012), (.021, .016), (.0225, .022), (.0215, .03), (.019, .031), (.018, .0275), (0, .0275)], BRS, n=16)
        b.cyl(0, .0272, 0, .0182, .0012, CORD, n=18)
        for i in range(7):
            a = -2.1 + i * .7
            b.box(.014 * math.sin(a), .0284, .014 * math.cos(a), .0012, .0006, .0035, RED if i > 4 else DARK, bev=0, ry=a)
        b.box(.004, .0288, .003, .0016, .0008, .014, RED, bev=0, ry=.9)
        b.cyl(0, .0284, 0, .0025, .0014, BRS, n=8)
    # the branch: tapered brass, cord round the middle, a wide lip
    b.lathe(0, .08, .214, [(.04, 0), (.046, .003), (.046, .012), (.038, .017), (.034, .028), (.03, .075), (.0285, .08), (.0255, .2), (.0265, .205), (.0235, .25), (.0225, .275), (.0285, .282), (.0305, .291), (.0285, .3), (.0235, .305), (.026, .33), (.036, .358), (.0405, .378), (.0395, .384), (.035, .383), (.027, .355), (.018, .33), (0, .325)], BRS, n=16, axis="z")
    b.lathe(0, .08, .214, [(.03, .082)] + [(.0305 - .0032 * i / 7 + (.0014 if j else -.0006), .084 + (i + j * .5) * .0147) for i in range(8) for j in (0, 1)] + [(.026, .203)], CORD, n=14, axis="z")
    b.lathe(0, .08, .214, [(.0236, .25), (.0268, .252), (.0262, .266), (.023, .268)], RED, n=20, axis="z")
    for i in range(3):
        a = i * 2 * PI / 3 + PI / 2
        b.box(.047 * math.cos(a), .08 + .047 * math.sin(a) - .006, .2205, .012, .012, .011, BRS, bev=.002, rz=0)
    # valve wheel on the collar
    b.cyl(0, .106, .264, .008, .03, BRS, n=12, bev=.001)
    w = g.part("wheel", (0, .141, .264), dict(kind="step", axis="y", angle=1.05, time=.35))
    w.torus(0, 0, 0, .026, .0042, RED, n=18, k=5)
    w.cyl(0, -.006, 0, .0075, .013, BRS, n=10, bev=.0015)
    for i in range(5):
        a = i * 2 * PI / 5
        w.rod((0, 0, 0), (.025 * math.cos(a), 0, .025 * math.sin(a)), .0028, RED, 6)
    # copper pipes for limbs
    for s in (-1, 1):
        P = curve([(s * .055, .079, .197), (s * .11, .08, .225), (s * .18, .083, .235), (s * .245, .087, .2), (s * .282, .09, .14), (s * .3, .092, .09), (s * .328, .094, .062)], 4)
        b.tube(P, .0135, COPW, n=8, r2=.0105)
        for i, d in ((3, 0), (12, 0)):
            u = (Vector(P[i + 1]) - Vector(P[i])).normalized()
            with aim(b, Vector(P[i]) - u * .012, Vector(P[i]) + u * .012):
                b.lathe(0, 0, 0, [(.013, 0), (.0185, .002), (.0185, .01), (.0162, .012), (.0185, .014), (.0185, .022), (.013, .024)], BRS, n=10)
        e = Vector(P[-1]); u = (e - Vector(P[-2])).normalized()
        with aim(b, e - u * .004, e + u):
            b.lathe(0, 0, 0, [(.0115, 0), (.0155, .002), (.0155, .01), (.009, .014), (.006, .02), (0, .022)], BRS, n=12)
        # canvas hose for a string
        T, n = Vector((s * .291, .091, .112)), Vector((s * .03, .08, -.172))
        d = (n - T).normalized()
        with aim(b, T - d * .004, T + d):
            b.lathe(0, 0, 0, [(.0, 0), (.0145, 0), (.0165, .003), (.0165, .02), (.0135, .024), (0, .024)], BRS, n=14)
        q = g.part("hose" + "lr"[s < 0], T, dict(kind="swing", axis="y", angle=s * .11, time=.3))
        N = 9
        with aim(q, d * .018, n - T) as L:
            L -= 0
            q.lathe(0, 0, 0, [(.0118 + (.0011 if i % 2 else 0), L * i / N) for i in range(N + 1)], HOSE, n=8)
            q.lathe(0, L - .02, 0, [(.0118, 0), (.0155, .002), (.0155, .009), (.0135, .011), (.0155, .013), (.0155, .02), (.01, .023)], BRS, n=10)
            q.lathe(0, L * .5 - .008, 0, [(.0125, 0), (.0136, .001), (.0136, .015), (.0125, .016)], RED, n=10)
    # the pump the hose pulls on
    q = g.part("pump", (0, .08, -.172), dict(kind="slide", by=[0, 0, .045], back=.35))
    q.cyl(0, 0, 0, .0085, .075, STEEL, n=12, axis="z")
    q.lathe(-.034, 0, 0, [(0, 0), (.013, .0), (.0165, .003), (.0165, .014), (.0135, .018), (.0135, .05), (.0165, .054), (.0165, .065), (.013, .068), (0, .068)], BRS, n=12, axis="x")
    q.ball(0, 0, -.004, .019, BRS, sub=1)
    q.lathe(0, 0, -.052, [(0, 0), (.009, .001), (.0125, .007), (.011, .014), (.006, .02), (.006, .036)], RED, n=14, axis="z")
    # and somebody lives in the tank
    f = g.part("fish", (-.046, C0.y + lvl + .001, .016), dict(kind="lag", axis="y", angle=.6))
    with f.at(ry=.22, s=1.5):
        f.lathe(0, 0, 0, [(0, -.03), (.0035, -.026), (.009, -.014), (.0135, 0), (.014, .013), (.0095, .024), (.004, .029), (0, .031)], FISH, n=12, axis="z")
        mirror(lambda s: f.ball(s * .0095, .0062, .018, .0036, DARK, sub=1))
        f.prism([(-.016, .008), (.012, .011), (.002, .0235), (-.014, .021)], .0025, FISH_L, axis="x", bev=.0006)
        mirror(lambda s: f.prism([(s * x, z) for x, z in [(0, -.024), (.012, -.044), (.021, -.058), (.008, -.053), (0, -.043)][::s]], .003, FISH_L, y=.0005, axis="y", bev=.0006))
        mirror(lambda s: f.prism([(s * x, z) for x, z in [(.011, .008), (.024, -.006), (.012, -.004)][::s]], .002, FISH_L, y=.0005, axis="y", bev=.0004))
