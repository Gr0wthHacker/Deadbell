"""Four guns that throw small metal: the Saw Gun, the Stitcher, the Riveter and the Porcupine.

All are held by a pistol grip at 0,0,0 with the other hand further ahead. Side views below are drawn in (z, y): ahead, up."""
import math

import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import fused_loose as loose
from fuse import cast, curve, cut, fused, mirror
from meshlib import PI, Mat, Model

X = None  # inside a casting the surface comes from the casting


def M(c, rough=.45, metal=0., **k):
    return Mat(c, rough, metal, **{**dict(rust=0, dirt=0, wear=.3, vary=.05, scale=5), **k})


STEEL = M("c6d0d4", .34, .55, edge="f2f6f6")
STEEL_D = M("667078", .42, .5, edge="b9c4c8")
BLUED = M("52779c", .36, .4, edge="b4d2ea")
BRASS = M("d6a24a", .34, .55, edge="ffe2a0")
BRASS_D = M("99692c", .42, .5, edge="e2b264")
COPPER = M("cf7a4c", .34, .55, edge="ffc09a")
WALNUT = M("80502f", .5, 0, vary=.2, scale=9, streak=.25, edge="b98556")
INK = M("2b2f36", .6, .2, edge="69727a")
GOLD = M("e8bd62", .4, .4, wear=0)
CREAM = M("efe3c6", .4, 0, edge="fffaf0")


# ---------------------------------------------------------------- shapes
def solid(m, vs, fs, mat, soft=40, bev=0):
    """Closed shape from corners and faces, turned the right way out"""
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in vs]
    for f in fs:
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    Model._bevel(bm, bev)
    m.add(bm, mat, None, soft)


def hoop(m, c, sec, a0, a1, n, mat, soft=40, x=0):
    """A cross section [(x, r)...] turned round an axle that lies across at c = (z, y), from angle a0 to a1 in degrees. 0 is ahead, 90 is up. A full turn closes"""
    full = abs(a1 - a0) >= 359.9
    k, N = len(sec), n if full else n + 1
    vs, fs = [], []
    for i in range(N):
        a = math.radians(a0 + (a1 - a0) * i / n)
        vs += [(x + u, c[1] + r * math.sin(a), c[0] + r * math.cos(a)) for u, r in sec]
    for i in range(n):
        for j in range(k):
            a, b, q = i * k, (i + 1) % N * k, (j + 1) % k
            fs.append((a + j, a + q, b + q, b + j))
    if not full:
        fs += [tuple(range(k)), tuple(range((N - 1) * k, N * k))]
    solid(m, vs, fs, mat, soft)


def loft(m, path, ring, mat, size=None, soft=50):
    """A cross section [(across, up)...] along a path [(z, y)...] in the middle plane. size(t): its size on the way, one number or (across, up)"""
    N, k = len(path), len(ring)
    vs, fs = [], []
    for i, (z, y) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(N - 1, i + 1)]
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        s = size(i / (N - 1)) if size else 1
        sx, sy = s if isinstance(s, tuple) else (s, s)
        vs += [(u * sx, y + d.x * w * sy, z - d.y * w * sy) for u, w in ring]
    for i in range(N - 1):
        for j in range(k):
            q = (j + 1) % k
            fs.append((i * k + j, i * k + q, i * k + k + q, i * k + k + j))
    fs += [tuple(range(k)), tuple(range((N - 1) * k, N * k))]
    solid(m, vs, fs, mat, soft)


def oval(a, b, n=12, p=2.):
    """p above 2: squarer"""
    o = []
    for i in range(n):
        c, s = math.cos(2 * PI * i / n), math.sin(2 * PI * i / n)
        o.append((a * math.copysign(abs(c) ** (2 / p), c), b * math.copysign(abs(s) ** (2 / p), s)))
    return o


def line(pts, n=6):
    """A smooth line through (a, b) points"""
    return [(p[0], p[1]) for p in curve([(a, b, 0) for a, b in pts], n)]


def plate(m, pts, w, mat, x=0, bev=.003, n=0, seg=1):
    """A flat piece, seen from the side, w thick"""
    p = line(list(pts) + [pts[0]], n)[:-1] if n else pts
    m.prism(p, w, mat, x=x, axis="x", bev=bev, seg=seg)


def screw(m, x, y, z, r=.0055, mat=BRASS, s=1):
    """Round head with a slot, in a side"""
    with m.at(x, y, z, rz=-s * PI / 2):
        m.lathe(0, 0, 0, [(r, 0), (r, r * .35), (r * .7, r * .7), (0, r * .75)], mat, n=8)
        m.box(0, r * .62, 0, r * 1.3, r * .2, r * .28, INK, bev=0, ry=.6)


def rivet(m, x, y, z, r=.004, mat=BRASS, s=1):
    with m.at(x, y, z, rz=-s * PI / 2):
        m.lathe(0, 0, 0, [(r, 0), (r * .8, r * .55), (0, r * .8)], mat, n=7)


def boss(m, x, y, z, prof, mat, s=1, n=16):
    """Something round that stands out of a side: prof = [(radius, how far out)...]"""
    with m.at(x, y, z, rz=-s * PI / 2):
        m.lathe(0, 0, 0, prof, mat, n=n)


def pour(m, mat, draw, **k):
    """A casting, and its skin, to lay lines on"""
    cast(m, mat, draw, **{**dict(voxel=.0036, smooth=5, soft=70), **k})
    return BVHTree.FromBMesh(m.parts[-1][0])


def inlay(m, skin, pts, mat, r=.001, n=4, both=(1, -1)):
    """A fine line of metal laid into the skin of a casting: pts are smooth through (z, y), found from the side"""
    for s in both:
        run = []
        for z, y in line(pts, n):
            h = skin.ray_cast(Vector((s * .3, y, z)), Vector((-s, 0, 0)))
            if h[0] is not None:
                run.append(h[0] + h[1] * r * .3)
        if len(run) > 1:
            m.tube(run, r, mat, n=4)


def trigger(m, z=.045, y=-.008, mat=BRASS, guard=STEEL_D, z1=.105, low=-.062):
    loft(m, line([(z + .002, y + .004), (z - .002, y - .012), (z - .001, y - .026), (z + .0075, y - .038)], 3), oval(.0046, .0038, 6), mat)
    if guard:
        loft(m, line([(z1, y + .006), (z1 + .002, y - .02), (z1 - .016, low + .004), (z1 - .042, low), (.022, low + .006), (.012, low + .02)], 3), oval(.0062, .0032, 6), guard)


def sawdisc(m, x, y, z, r, n, th, mat, bite=.13, phase=0., bev=0.):
    """A blade that stands upright: hooked teeth all round"""
    o = []
    for i in range(n):
        a = 2 * PI * (i + phase) / n
        for da, k in ((0, 1), (.2, 1 - bite), (.55, 1 - bite * 1.05), (.8, 1 - bite * .55)):
            b = a + da * 2 * PI / n
            o.append((r * k * math.cos(b), r * k * math.sin(b)))
    m.prism(o[::-1], th, mat, x=x, y=y, z=z, axis="x", bev=bev)


def grip(m, mat, cap, z=0., fat=1., medal=None):
    """A pistol grip that fills the hand: a swell in the palm, a flare at the heel, metal at both ends"""
    p = line([(.0005 + z, -.012), (-.003 + z, -.036), (-.009 + z, -.07), (-.019 + z, -.112), (-.022 + z, -.122)], 3)
    big = lambda t: (1 + .16 * math.sin(PI * min(1, t * 1.25)) - .05 * t, .98 + .1 * math.sin(PI * t) + .14 * t ** 3)
    loft(m, p, oval(.0165 * fat, .022, 12, 2.6), mat, big)
    loft(m, [(-.0205 + z, -.1185), (-.0225 + z, -.127), (-.0235 + z, -.1315)], oval(.0168 * fat, .0262, 14, 2.6), cap, lambda t: 1 if t < .7 else .8)
    loft(m, [(.0012 + z, -.0085), (.0009 + z, -.0105), (-.0002 + z, -.0165), (-.0006 + z, -.0185)], oval(.0195 * fat, .0247, 14, 2.6), cap, lambda t: .93 if t in (0, 1) else 1)
    for s in (-1, 1):
        for y in (-.085, -.0915, -.098):  # cut lines for the fingers
            zz = z - .012 + (y + .085) * .27
            m.rod((s * .0186 * fat, y + .004, zz + .014), (s * .0186 * fat, y - .004, zz - .014), .0011, INK, 4)
        boss(m, s * .0182 * fat, -.056, -.006 + z, [(.0068, 0), (.0068, .001), (.0055, .0019), (0, .0022)], medal or cap, s, 12)


# ---------------------------------------------------------------- the Saw Gun
RED = M("c8341f", .3, .05, edge="f0a070", vary=.03)
STEEL_B, RED_B, CREAM_B = STEEL.but(ao=.35), RED.but(ao=.35), CREAM.but(ao=.35)
W = (.135, .128)  # the axle of the big blade
FEED = line([(.158, .02), (.170, -.03), (.193, -.082), (.232, -.128)], 6)  # the way the small ones come up


@fused("nailer+sawcaster", muzzle=[0, .024, .3], L=dict(p=[0, -.085, .19]), sight=[0, .25, .03], mag=[0, -.1, .2], off=[.02, -.2, .12], act=[.05, .128, .135],
       junk=[[-.03, .06, .02], [.03, .2, .075], [0, .238, .12]], flash=dict(kind="spit", col="#ffd080", size=.38),
       fx=[dict(kind="spark", at=[0, .036, .17], when="fire", col="#ffb850", n=8), dict(kind="glow", at=[0, .128, .135], when="hot", col="#ff7030", n=3)])
def saw_gun(g):
    """A big toothed blade stands in a round guard and is the flywheel: small blades roll up out of the curved magazine, touch it from below and are gone."""
    b = g.body
    cz, cy = W

    def shape(t):
        hoop(t, W, [(-.027, .086), (-.028, .098), (-.022, .107), (0, .1095), (.022, .107), (.028, .098), (.027, .086), (.017, .086), (.017, .096), (-.017, .096), (-.017, .086)], 34, 268, 44, X)
        # one line from the top of the guard down the back into the grip
        loft(t, line([(.06, .19), (.0405, .15), (.031, .105), (.018, .06), (.002, .022), (.0002, -.0165)], 5), oval(.0245, .02, 14, 2.6), X, lambda k: (1 - .3 * k, .5 + .68 * min(1, k * 1.6)))
        # the race under the blade
        loft(t, line([(-.012, .02), (.04, .012), (.1, .014), (.16, .018), (.226, .024)], 5), oval(.0235, .024, 14, 3), X, lambda k: (1.02 - .12 * math.sin(PI * k) - .1 * k ** 4, 1 - .16 * math.sin(PI * k) + .03 * k ** 6))
        plate(t, [(.026, .1), (.04, .066), (.066, .042), (.105, .03), (.105, .005), (.01, .005), (.012, .05)], .037, X, n=2)
        loft(t, line([(.15, .02), (.168, -.004), (.18, -.024)], 3), oval(.019, .026, 12, 3), X)
    skin = pour(b, RED, shape, tris=1470)
    inlay(b, skin, [(.004, .03), (.026, .062), (.036, .1), (.046, .142)], GOLD)
    inlay(b, skin, [(.06, .0135), (.1, .013), (.15, .016), (.196, .022)], GOLD)
    hoop(b, W, [(-.0045, .106), (-.0045, .1095), (-.003, .1106), (.003, .1106), (.0045, .1095), (.0045, .106)], 37, 158, 14, BRASS)  # a spine over the crown
    hoop(b, W, [(-.0275, .084), (-.0285, .098), (-.022, .1085), (0, .111), (.022, .1085), (.0285, .098), (.0275, .084), (.016, .084), (.0165, .094), (-.0165, .094), (-.016, .084)], 32, 37, 2, BRASS)  # and a shoe at its open end
    # brass lips on the guard, crisp
    for s in (-1, 1):
        hoop(b, W, [(s * .0285, .0865), (s * .0285, .0915), (s * .026, .0935), (s * .0225, .0915), (s * .0225, .0865)], 38, 262, 20, BRASS)
        # three bowed arms carry the axle
        for k in range(3):
            a = math.radians(62 + 82 * k)
            p = [(cz + r * math.cos(a + tw), cy + r * math.sin(a + tw)) for r, tw in ((.014, -.5), (.04, -.36), (.066, -.12), (.092, .1))]
            q = line(p, 3)
            vs = []
            N = len(q)
            for i, (z, y) in enumerate(q):
                u, v = q[max(0, i - 1)], q[min(N - 1, i + 1)]
                d = Vector((v[0] - u[0], v[1] - u[1])).normalized() * (.0068 - .002 * math.sin(PI * i / (N - 1)))
                xx = s * (.03 - .006 * (i / (N - 1)) ** 2)
                vs += [(xx, y + d.x, z - d.y), (xx + s * .004, y + d.x * .45, z - d.y * .45), (xx + s * .004, y - d.x * .45, z + d.y * .45), (xx, y - d.x, z + d.y), (xx - s * .004, y, z)]
            solid(b, vs, [(i * 5 + j, i * 5 + (j + 1) % 5, i * 5 + 5 + (j + 1) % 5, i * 5 + 5 + j) for i in range(N - 1) for j in range(5)] + [tuple(range(5)), tuple(range(N * 5 - 5, N * 5))], RED)
        boss(b, s * .02, cy, cz, [(.0185, 0), (.0185, .011), (.0155, .0145), (.0115, .015), (.0105, .019), (.0075, .0215), (0, .022)], BRASS, s)
        for a in (52, 98, 144, 190):
            a = math.radians(a)
            rivet(b, s * .0278, cy + .0975 * math.sin(a), cz + .0975 * math.cos(a), .0036, BRASS, s)
    grip(b, WALNUT, BRASS)
    trigger(b)
    # jaws: two brass cheeks with a slit for one small blade
    for s in (-1, 1):
        def cheek(t):
            plate(t, line([(.2, .042), (.232, .0505), (.262, .049), (.29, .036), (.303, .0225), (.287, .009), (.255, -.0015), (.2, .004)], 3), .0105, X, x=s * .0128, bev=0)

        def eye(t):
            t.cyl(s * .0128 - .02, .024, .266, .0135, .04, X, n=16, axis="x")
        cut(b, BRASS, cheek, eye, bev=.0026)
        hoop(b, (.266, .024), [(s * .0178, .0132), (s * .0196, .0138), (s * .0196, .0158), (s * .0178, .0164)], 0, 360, 16, STEEL_D)
        for z, y in ((.2215, .036), (.2215, .012)):
            screw(b, s * .0178, y, z, .0042, STEEL, s)
    big = g.part("blade", (0, cy, cz), dict(kind="spin", axis="x", idle=-.25, fire=-7))
    sawdisc(big, 0, 0, 0, .094, 18, .006, STEEL, .14)
    for s in (-1, 1):
        boss(big, s * .003, 0, 0, [(.06, 0), (.058, .0025), (.047, .0035), (.045, .006), (.022, .007), (0, .0075)], CREAM, s, 20)
        hoop(big, (0, 0), [(s * .003, .066), (s * .0045, .066), (s * .0045, .0635), (s * .003, .0635)], 0, 360, 18, RED)
        for k in range(6):
            a = k * PI / 3
            boss(big, s * .0085, .0335 * math.sin(a), .0335 * math.cos(a), [(.006, 0), (.006, .0009), (0, .001)], INK, s, 9)
    mg = g.part("magazine", (0, 0, 0), dict(kind="drop", by=[0, -.16, .05]))
    N = len(FEED)
    rail = [p for i, p in enumerate(FEED) if i > 1]
    loft(mg, [(z - .0215, y - .0065) for z, y in rail], oval(.0125, .008, 10, 3), WALNUT)
    loft(mg, [(z + .0215, y + .005) for z, y in rail], oval(.0085, .0032, 8, 3), BRASS)
    for s in (-1, 1):
        plate(mg, [(.224, -.122), (.258, -.119), (.262, -.136), (.236, -.149), (.21, -.136)], .0045, BRASS, x=s * .0095, n=3, bev=.0012)
    plate(mg, [(.22, -.126), (.257, -.122), (.26, -.135), (.236, -.147), (.212, -.135)], .016, BRASS_D, n=2, bev=.001)
    for k in range(5):
        z, y = FEED[min(len(FEED) - 1, 2 + round(k * 3.3))]
        sawdisc(mg, (k % 2 - .5) * .007, y, z, .0205, 8, .003, STEEL_B, .22, phase=k * .37)
        for s in (-1, 1):
            boss(mg, (k % 2 - .5) * .007, y, z, [(.0095, .001), (.0088, .0035), (0, .004)], CREAM_B if k % 2 else RED_B, s, 8)
    sh = g.part("next", (0, .024, .278), dict(kind="slide", by=[0, 0, .05], back=.12), )
    sawdisc(sh, 0, 0, 0, .0205, 10, .003, STEEL_B, .22)
    for s in (-1, 1):
        boss(sh, 0, 0, 0, [(.009, .001), (.0083, .0035), (0, .004)], RED_B, s, 9)
    loose.saw_gun(g.loose("x_blade"), STEEL, RED, CREAM)


# ---------------------------------------------------------------- the Stitcher
IVORY = M("efe2c4", .3, .05, edge="fffdf4", vary=.02)
THREAD = M("c22a2c", .7, 0, wear=0, vary=.08, scale=30)
ROSE = M("5e2a24", .45, 0, vary=.2, scale=9, streak=.25, edge="9c5a48")
LIMB = curve([(.02, .043, .236), (.085, .046, .268), (.15, .050, .250), (.197, .054, .192), (.214, .057, .125), (.222, .058, .085)], 4)  # the left arm of the bow, root to tip


def band(m, path, w, h, mat, side=0., lift=None, soft=35, size=None):
    """A flat bar along a level path: w thick sideways, h tall, moved over by side(t) and up by lift(t)"""
    P = [Vector(p) for p in path]
    N, vs = len(P), []
    for i, p in enumerate(P):
        d = P[min(N - 1, i + 1)] - P[max(0, i - 1)]
        o = Vector((d.z, 0, -d.x)).normalized()
        t = i / (N - 1)
        k = size(t) if size else 1
        c = p + o * (side(t) if callable(side) else side) + Vector((0, lift(t) if lift else 0, 0))
        for u, v in ((-w, -h), (w, -h), (w, h), (-w, h)):
            vs.append(tuple(c + o * u * k + Vector((0, v * k, 0))))
    solid(m, vs, [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(N - 1) for j in range(4)] + [(0, 1, 2, 3), tuple(range(N * 4 - 4, N * 4))], mat, soft)


def nail(m, a, d, L, r, mat, head=True, n=6):
    """a: under the head. d: which way it points"""
    a, d = Vector(a), Vector(d).normalized()
    m.rod(a, a + d * L * .8, r, mat, n)
    m.rod(a + d * L * .8, a + d * L, r, mat, n, r2=r * .12)
    if head:
        m.rod(a - d * r * .9, a, r * 2.1, mat, 8)


@fused("crossbow+nailer", muzzle=[0, .054, .29], L=dict(p=[0, -.068, .15]), sight=[0, .145, .0], mag=[.1, .05, .26], off=[.1, -.12, .05], act=[0, .054, .02],
       junk=[[.025, .02, .08], [-.025, .02, .08], [0, .03, -.06]], flash=dict(kind="ring", col="#fff0d0", size=.22),
       fx=[dict(kind="smoke", at=[0, .055, .27], when="fire", col="#efe6d6", n=1)])
def stitcher(g):
    """A pocket bow with the arm of a sewing machine: the belt of nails is laced in and out through its ladder limbs, the red string throws three at a time from under the presser foot."""
    b = g.body

    def shape(t):
        loft(t, line([(-.066, .03), (-.03, .03), (.03, .022), (.11, .02), (.19, .024), (.245, .034), (.27, .038)], 5), oval(.02, .018, 16, 2.4), X, lambda k: (1.02 - .3 * math.sin(PI * k) + .45 * max(0, k - .72), 1.05 - .2 * math.sin(PI * k) - .35 * max(0, k - .8)))
        loft(t, line([(-.052, .035), (-.036, .07), (-.004, .098), (.05, .108), (.12, .107), (.172, .103), (.2, .092)], 5), oval(.0125, .011, 14, 2.4), X, lambda k: (1.35 - .6 * math.sin(PI * min(1, k * 1.1)) ** .8 + .25 * max(0, k - .7), 1.55 - .75 * math.sin(PI * min(1, k * 1.05)) ** .7 + .5 * max(0, k - .7)))
        t.cyl(0, .068, .198, .0145, .044, X, n=18)
        loft(t, [(.002, .03), (.0002, -.0165)], oval(.0185, .0225, 14, 2.6), X)
        t.cyl(0, -.022, .15, .017, .05, X, n=16, r2=.02)
    skin = pour(b, IVORY, shape, voxel=.0034, smooth=6, tris=1500)
    grip(b, ROSE, BRASS, medal=THREAD)
    trigger(b, guard=BLUED)
    # gold lines on the enamel, as on the machine at home
    inlay(b, skin, [(-.044, .046), (-.03, .072), (-.004, .0935), (.05, .1045), (.12, .1045), (.175, .1015)], GOLD, .0009)
    inlay(b, skin, [(.032, .017), (.08, .0145), (.126, .0165)], GOLD, .0009)
    inlay(b, skin, [(.174, .0175), (.21, .0215), (.25, .03)], GOLD, .0009)
    for s in (-1, 1):
        screw(b, s * .0188, .026, -.03, .0052, BRASS, s)
        boss(b, s * .013, .088, .198, [(.0085, 0), (.0085, .0028), (.0065, .0042), (0, .0045)], BRASS, s, 14)
    # the rail and the comb the nails leave through
    b.box(0, .036, .125, .034, .0075, .262, BLUED, bev=.002)
    for x in (-.0055, .0055):
        b.box(x, .043, .14, .002, .003, .22, BRASS, bev=0)

    def comb(t):
        t.prism([(-.022, .252), (.022, .252), (.0235, .268), (.018, .281), (.0, .287), (-.018, .281), (-.0235, .268)], .0265, X, y=.0355, axis="y", bev=0)

    def teeth(t):
        for x in (-.0125, 0, .0125):
            t.cyl(x, .054, .24, .005, .06, X, n=10, axis="z")
            t.box(x, .054, .268, .0062, .03, .06, X, bev=0)
    cut(b, BRASS, comb, teeth, bev=.0016)
    # the thimble behind
    b.lathe(0, .03, -.062, [(0, -.035), (.009, -.0335), (.0165, -.027), (.0195, -.016), (.0205, -.006), (.0225, -.0045), (.0225, -.001), (.0205, .001)], BRASS, n=18, axis="z")
    for r0, z0, n in ((.0196, -.0125, 9), (.0186, -.0205, 8), (.0132, -.030, 5)):
        for k in range(n):
            a = 2 * PI * (k + .5 * (n == 8)) / n
            with b.at(r0 * math.sin(a), .03 + r0 * math.cos(a), -.062 + z0):
                b.ball(0, 0, 0, .0024, BRASS_D, sub=1)
    # the hand on the bobbin
    b.lathe(0, -.12, .15, [(0, 0), (.018, 0), (.0225, .004), (.0225, .008), (.017, .012), (.0165, .015)] + [(.0174 + .0021 * (k % 2) + .0024 * math.sin(PI * k / 14), .017 + k * .00503) for k in range(15)] + [(.0165, .09), (.017, .092), (.0225, .096), (.0225, .1), (.016, .105)], THREAD, n=12, soft=45)
    for y in (-.1165, -.0245):
        b.lathe(0, y, .15, [(.0188, -.0035), (.0232, 0), (.0232, .0045), (.018, .0075)], ROSE, n=18)
    b.lathe(0, -.1255, .15, [(0, 0), (.009, .001), (.012, .006), (.012, .009)], BRASS, n=12)
    # the bow: two blued leaves to a side, brass rungs, and the belt that goes over one and under the next
    R = 7
    for s in (-1, 1):
        P = [(s * x, y, z) for x, y, z in LIMB]
        gap = lambda t: .0135 * (1 - .97 * max(0, (t - .55) / .45) ** 1.6)
        for q in (-1, 1):
            band(b, P, .0026, .0068, BLUED, side=lambda t: q * gap(t), size=lambda t: 1.1 - .5 * t)
        V = [Vector(p) for p in P]
        N = len(V) - 1

        def place(t):
            i = min(N - 1, int(t * N))
            p = V[i].lerp(V[i + 1], t * N - i)
            d = (V[i + 1] - V[i]).normalized()
            return p, d, Vector((d.z, 0, -d.x))
        for k in range(R):
            p, d, o = place((k + .5) / R * .86 + .03)
            w = gap((k + .5) / R * .86 + .03)
            b.rod(p - o * w, p + o * w, .0032, BRASS, 6)
        lace = [tuple(place(t / 35 * .84 + .03)[0]) for t in range(36)]
        band(b, lace, .0096, .0011, THREAD, lift=lambda t: .0088 * math.cos(PI * (t * .84 / .86 * R - .5)), soft=60)
        for k in range(0, R - 1, 2):
            t = (k + .5) / R * .86 + .03
            for e in (-.022, .022):
                p, d, o = place(max(0, min(1, t + e)))
                h = p + Vector((0, .0112, 0))
                nail(b, h + o * s * .0175, -o * s, .042, .0025, STEEL_B, n=5)
        p, d, o = place(.985)
        b.lathe(p.x, p.y - .0085, p.z, [(.0055, 0), (.009, .002), (.0065, .0065), (.0065, .0105), (.009, .015), (.0055, .017)], BRASS, n=12)
        b.box(s * .024, .031, .238, .018, .025, .03, BRASS, bev=.004)
        if s == 1:
            tail = Vector(lace[-1])
    # what is left of the belt hangs from the left limb
    tl = g.part("tail", tuple(tail), dict(kind="lag", axis="z", angle=.35))
    tp = curve([(0, .0, .006), (.004, -.014, -.003), (.007, -.036, -.008), (.004, -.06, -.005), (.006, -.084, -.011)], 4)
    for k in (4, 8, 12):
        x, y, z = tp[k]
        nail(tl, (x + .0035, y, z - .021), (0, 0, 1), .042, .0025, STEEL_B, n=5)
    solid(tl, [(x + e, y, z + w) for x, y, z in tp for e, w in ((-.001, -.0096), (.001, -.0096), (.001, .0096), (-.001, .0096))], [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(len(tp) - 1) for j in range(4)] + [(0, 1, 2, 3), tuple(range(len(tp) * 4 - 4, len(tp) * 4))], THREAD)
    # the string, one half to a side, turns about the tip of its limb
    T = LIMB[-2]
    for s, n in ((1, "left"), (-1, "right")):
        st = g.part("string_" + n, (s * T[0], .0585, T[2]), dict(kind="swing", axis="y", angle=s * .37, time=.16))
        st.rod((0, 0, 0), (-s * T[0], -.0045, .012 - T[2]), .0024, THREAD, 6)
        st.torus(0, 0, 0, .0072, .0021, THREAD, n=8, k=4)
    n3 = g.part("three", (0, .0535, .0), dict(kind="slide", by=[0, 0, .1], back=.16))
    for x in (-.0125, 0, .0125):
        nail(n3, (x, 0, .024), (0, 0, 1), .185, .0036, STEEL_B, n=8)
    n3.box(0, -.0065, .03, .041, .01, .013, BRASS, bev=.002)
    # needle bar and presser foot
    f = g.part("foot", (0, .062, .198), dict(kind="slide", by=[0, .012, 0], back=.14))
    f.cyl(0, .002, 0, .005, .06, STEEL, n=10)
    f.box(0, -.002, .004, .04, .005, .02, STEEL, bev=.0015, taper=(.8, .7))
    for x in (-.0185, .0185):
        f.box(x, -.012, .006, .004, .012, .022, STEEL, bev=.001)
    f.ball(0, .066, 0, .0075, BRASS, sub=2)


# ---------------------------------------------------------------- the Riveter
HARBOR = M("2c6a86", .34, .1, edge="a9d3dd", vary=.03)
RACK = [(.035 + .0225 * k) for k in range(7)]
BRIDGE = line([(-.03, .012), (-.018, .05), (-.0005, .082), (.03, .1055), (.065, .1175), (.1025, .1215), (.14, .1175), (.175, .1055), (.2055, .082), (.222, .05), (.225, .02)], 4)
ARCH = lambda z: .024 + .083 * math.sqrt(max(0, 1 - ((z - .1025) / .096) ** 2))  # the inside of the arch over the rivets


@fused("nailer+repeater", muzzle=[0, .048, .665], L=dict(p=[0, -.022, .32], n=[-.18, .98, .05], d=[-.74, -.1, .66]), sight=[0, .142, .03], butt=[0, -.02, -.3], mag=[0, .06, .1], off=[.12, .1, .06], act=[0, -.04, .08],
       junk=[[.022, .03, -.03], [-.022, .03, -.03], [0, .074, .23]], flash=dict(kind="star", col="#ffd9a0", size=.42),
       fx=[dict(kind="steam", at=[0, .008, .44], when="fire", col="#e8f0f0", n=5), dict(kind="spark", at=[0, .048, .66], when="fire", col="#ffb060", n=5)])
def riveter(g):
    """A shipyard's carbine: copper rivets stand like organ pipes under a bridge arch, the lever underneath pumps the air that sends them across the street."""
    b = g.body

    def shape(t):
        bar = oval(.013, .0068, 12, 3)
        top = [(-.29, .042), (-.2, .05), (-.11, .054), (-.05, .06), (-.018, .072)]
        low = [(-.29, -.082), (-.2, -.05), (-.11, -.018), (-.05, .002), (.0, .006)]
        loft(t, line(top, 4), bar, X)
        loft(t, line(low, 4), bar, X)
        for a, c in (((-.285, .04), (-.285, -.08)), ((-.283, -.07), (-.205, .046)), ((-.2, .046), (-.135, -.024)), ((-.135, -.022), (-.09, .054)), ((-.09, .052), (-.045, .006))):
            loft(t, [a, c], oval(.0085, .0052, 10, 3), X)
        # arch
        loft(t, BRIDGE, oval(.021, .0085, 14, 3), X, lambda k: (1, 1.25 - .45 * math.sin(PI * k)))
        loft(t, line([(-.04, .03), (.0, .008), (.06, .004), (.15, .004), (.23, .01)], 4), oval(.021, .0125, 14, 3), X)
        t.cyl(0, .048, .2, .029, .045, X, n=20, axis="z")
        t.cyl(0, .01, .2, .025, .04, X, n=20, axis="z")
        t.cyl(0, -.0195, .188, .0095, .055, X, n=14, axis="z")  # where the piston goes in
        loft(t, [(.002, .02), (.0002, -.0165)], oval(.0185, .0225, 14, 2.6), X)
    pour(b, HARBOR, shape, smooth=4, tris=1950)
    grip(b, WALNUT, COPPER)
    trigger(b, guard=None)
    loft(b, line([(-.2965, .062), (-.2965, .052), (-.3, .03), (-.297, -.02), (-.301, -.07), (-.298, -.096), (-.297, -.105)], 3), oval(.0165, .0125, 14, 2.6), WALNUT, lambda k: .3 + .7 * min(1, 1.7 * abs(math.sin(PI * k)) ** .6))
    # seam rivets, where a shipwright would put them
    for s in (-1, 1):
        for z, y in ((-.285, .036), (-.285, -.074), (-.2, .045), (-.135, -.018), (-.09, .05), (-.047, .008)):
            rivet(b, s * .0118, y, z, .0042, COPPER, s)
        for z, y in BRIDGE[4:36:4]:
            rivet(b, s * .0195, y, z, .0036, COPPER, s)
    # shelf and comb the rivets stand in
    b.box(0, .0145, .1025, .03, .005, .165, BRASS, bev=.0015)
    # barrel: fluted, in a slotted sleeve
    n = 10
    o = []
    for i in range(n):
        for da, r in ((-.32, .0128), (-.12, .0128), (.0, .0098), (.12, .0128)):
            a = 2 * PI * (i + da + .1) / n
            o.append((r * math.cos(a), r * math.sin(a)))
    b.prism(o, .4, STEEL, y=.048, z=.42, axis="z", bev=0)

    A = [math.radians(q) for q in (-19, -7, 7, 19)]
    stave = [(.0225 * math.sin(a), .0225 * math.cos(a)) for a in A] + [(.0188 * math.sin(a), .0188 * math.cos(a)) for a in A[::-1]]
    for k in range(6):
        with b.at(0, .048, 0, rz=k * PI / 3 + PI / 6):
            loft(b, [(.235, 0), (.46, 0)], stave, BLUED, soft=30)
    for z in (.2885, .3265, .3645):
        b.lathe(0, .048, z - .0045, [(.0186, 0), (.0232, 0), (.0236, .001), (.0236, .008), (.0232, .009), (.0186, .009)], BLUED, n=24, axis="z", soft=30)
    # the air bottle below, copper, with a walnut hand under it
    b.lathe(0, .006, .225, [(.0175, 0), (.0195, .006), (.0195, .205), (.0165, .218), (.009, .226), (.007, .236), (0, .237)], COPPER, n=20, axis="z")
    U = [(.0245 * math.sin(a), -.0245 * math.cos(a)) for a in [math.radians(q) for q in range(-88, 89, 22)]] + [(.018 * math.sin(a), -.018 * math.cos(a)) for a in [math.radians(q) for q in range(88, -89, -22)]]
    loft(b, line([(.255, .006), (.262, .006), (.32, .005), (.378, .006), (.385, .006)], 3), U, WALNUT, lambda k: 1.0 + .13 * math.sin(PI * k) ** .5)
    for z in (.247, .4, .452):
        b.lathe(0, .048, z - .006, [(.0225, 0), (.0252, .0015), (.0252, .0105), (.0225, .012)], BRASS, n=24, axis="z")
        if z < .45:
            b.lathe(0, .006, z - .006, [(.0195, 0), (.0222, .0015), (.0222, .0105), (.0195, .012)], BRASS, n=20, axis="z")
    # the set: the cup that heads the rivet
    b.lathe(0, .048, .585, [(.0128, 0), (.0165, .003), (.0165, .02), (.0205, .026), (.0205, .05), (.0225, .054), (.0225, .064), (.019, .07), (.0135, .07), (.0085, .055), (0, .053)], BRASS, n=20, axis="z")
    for z in (.609,):
        b.torus(0, .048, z, .0168, .0016, COPPER, n=18, k=5, axis="z")
    # sights
    b.torus(0, .1375, .03, .0088, .0018, BRASS, n=12, k=5, axis="z")
    b.box(0, .106, .03, .006, .024, .006, BRASS, bev=.001)
    b.box(0, .07, .628, .003, .03, .01, BLUED, bev=.001, taper=(1, .5))
    b.ball(0, .101, .628, .0034, CREAM, sub=1)
    # the gauge looks back at its owner
    with b.at(0, .083, -.032, rx=-1.05):
        b.lathe(0, 0, 0, [(.008, -.02), (.0165, -.006), (.0195, -.003), (.0195, .006), (.0175, .008), (.0155, .0055), (0, .0055)], BRASS, n=20)
        b.cyl(0, .0052, 0, .0158, .0012, CREAM, n=18)
        for k in range(7):
            a = -2.1 + k * .7
            b.box(.012 * math.sin(a), .0063, .012 * math.cos(a), .0011, .0006, .004, INK, bev=0, ry=a)
        b.box(.003, .0068, .003, .0016, .0008, .013, THREAD, bev=0, ry=.8)
    rk = g.part("rivets", (0, .0195, 0), dict(kind="slide", by=[0, 0, .0225], back=.12))
    for z in RACK:
        h = ARCH(z) - .0195 - .009
        rk.cyl(0, 0, z, .0062, h, COPPER, n=10)
        rk.lathe(0, h, z, [(.0098, 0), (.0094, .003), (.0066, .0062), (0, .0076)], COPPER, n=10)
        rk.cyl(0, h - .006, z, .0072, .0035, BRASS, n=10)
    lv = g.part("lever", (0, -.004, .128), dict(kind="swing", axis="x", angle=-.55, time=.35))
    loft(lv, line([(.0, .006), (.002, -.022), (-.012, -.052), (-.045, -.066), (-.082, -.06), (-.1, -.044), (-.101, -.03)], 4), oval(.0085, .0044, 8, 3), BRASS)
    for s in (-1, 1):
        boss(lv, s * .007, 0, 0, [(.0105, 0), (.0105, .012), (.008, .0142), (0, .0145)], STEEL, s, 12)
    pr = g.part("piston", (0, -.022, .142), dict(kind="slide", by=[0, 0, .013], back=.3))
    pr.cyl(0, .0015, 0, .0045, .085, STEEL, n=8, axis="z")
    pr.cyl(0, 0, -.006, .008, .012, BRASS, n=10, axis="z")


# ---------------------------------------------------------------- the Porcupine
MUSTARD = M("dd9f2c", .32, .05, edge="ffe6a4", vary=.03)
COAT = M("36445a", .36, .15, edge="f2e6c8", wear=1.6, vary=.08)
FACE = M("a8742e", .4, .5, edge="e8bd70")
D = Vector((0, .052, .135))
COATLINE = line([(.182, .069), (.16, .0745), (.135, .0765), (.105, .074), (.07, .0655), (.035, .052), (.0, .037), (-.032, .024), (-.06, .013)], 6)  # (z, how far from the middle), from the face to the tail


def scale(m, z1, ph, L, w, flare, mat, under):
    """One scale of the coat: its tip lies at z1, ph round, L long, w wide in radians, and stands off by flare. Broad and round, with a small point"""
    def at(z):
        for (a, ra), (c, rc) in zip(COATLINE, COATLINE[1:]):
            if a >= z >= c:
                return ra + (rc - ra) * (a - z) / (a - c)
        return COATLINE[0][1] if z > 0 else COATLINE[-1][1]
    T = (0, .4, .7, .87, .95, 1) if under else (0, .5, .8, .93, 1)
    A, B = len(T) - 1, 4
    top, bot = [], []
    for i in range(A + 1):
        t = T[i]  # 0 at the root, 1 at the tip
        half = w * (.82 + .18 * math.sin(PI * min(1, t * 1.3))) * max(.0, 1 - t ** 3.4) ** .55
        for j in range(B + 1):
            e = (-1, -.86, 0, .86, 1)[j]
            z = z1 - L * (1 - t) - .1 * L * abs(e) ** 1.5 * t
            rr = at(z) + flare * t ** 1.8 + .0042 * (1 - abs(e) ** 1.6)
            q = ph + e * max(half, .012)
            top.append((D.x + math.cos(q) * (rr + .0022), D.y + math.sin(q) * (rr + .0022), z))
            bot.append((D.x + math.cos(q) * (rr - .0022), D.y + math.sin(q) * (rr - .0022), z - .001))
    k, n = B + 1, (A + 1) * (B + 1)
    bm = bmesh.new()
    lay = bm.faces.layers.int.new("bev")
    v = [bm.verts.new(p) for p in top + bot]
    for i in range(A):
        for j in range(B):
            a = i * k + j
            bm.faces.new([v[c] for c in (a, a + 1, a + k + 1, a + k)])[lay] = int(i > 0 and (i == A - 1 or j in (0, B - 1)))
            if under:
                bm.faces.new([v[n + c] for c in (a, a + k, a + k + 1, a + 1)])
    rim = [i * k + B for i in range(1, A + 1)] + [A * k + j for j in range(B - 1, -1, -1)] + [i * k for i in range(A - 1, 0, -1)]
    for a, c in zip(rim, rim[1:]):
        bm.faces.new((v[a], v[c], v[n + c], v[n + a]))[lay] = 1
    bm.normal_update()
    f = next(iter(bm.faces))
    c = f.calc_center_median() - D
    if f.normal.dot(Vector((c.x, c.y, 0))) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    m.add(bm, mat, None, 60)


def pipe(m, rows, d, mat, n=5):
    """An open round piece along d: rows = [(how far, radius)...]"""
    d = Vector(d).normalized()
    u = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized()
    w = d.cross(u)
    o = rows[0][2]
    vs = [tuple(Vector(o) + d * a + (u * math.cos(2 * PI * i / n) + w * math.sin(2 * PI * i / n)) * r) for a, r, _ in rows for i in range(n)]
    m.faces(vs, [(k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i) for k in range(len(rows) - 1) for i in range(n)], mat, soft=80)


@fused("nailer+scattergun", muzzle=[0, .052, .27], L=dict(p=[0, -.078, .15]), sight=[0, .16, .0], mag=[0, .05, .16], off=[.04, -.12, .12], act=[0, .05, -.06],
       junk=[[.018, .0, .05], [-.018, .0, .05], [0, -.03, .11]], flash=dict(kind="fan", col="#ffe2a8", size=.7),
       fx=[dict(kind="smoke", at=[0, .052, .23], when="fire", col="#d8d2c4", n=4), dict(kind="glow", at=[0, .052, .19], when="hot", col="#ff9040", n=2)])
def porcupine(g):
    """A round thing in a coat of scales, dark with pale edges. Out of its face stand thirty-seven nails, and all of them go at once."""
    b = g.body

    def shape(t):
        with t.at(0, D.y, 0):
            t.lathe(0, 0, 0, [(0, -.066), (.012, -.062), (.0165, -.05), (.021, -.03), (.0335, .0), (.049, .035), (.062, .07), (.07, .105), (.07, .15), (0, .15)], X, n=28, axis="z")
        loft(t, line([(.0002, -.0165), (.001, .01), (.006, .035), (.02, .05)], 4), oval(.0205, .0235, 14, 2.4), X)
        loft(t, line([(.0, .004), (.05, -.008), (.1, -.026), (.15, -.034), (.172, -.026), (.176, .0)], 4), oval(.0185, .010, 14, 2.6), X)
        t.cyl(0, -.05, .15, .0185, .03, X, n=16, r2=.024)
    skin = pour(b, MUSTARD, shape, tris=940)
    inlay(b, skin, [(.02, .0), (.05, -.0075), (.1, -.025), (.135, -.032)], INK, .0011)
    grip(b, WALNUT, BRASS)
    trigger(b, y=-.012, low=-.066, z1=.1)
    b.lathe(0, -.124, .15, [(0, 0), (.012, .0), (.019, .005), (.0225, .015), (.0205, .029), (.017, .045), (.0175, .06), (.0205, .072)], WALNUT, n=16)
    b.lathe(0, -.0565, .15, [(.021, 0), (.0236, .0015), (.0236, .0065), (.0205, .0085)], BRASS, n=18)
    b.lathe(0, -.1275, .15, [(0, 0), (.007, .0005), (.0095, .0035), (.0095, .006)], BRASS, n=10)
    # the pot and its face
    b.lathe(D.x, D.y, D.z, [(.066, .0), (.0725, .012), (.0735, .022), (.0725, .03), (.069, .032)], BRASS, n=28, axis="z")
    b.lathe(D.x, D.y, D.z, [(.067, .02)] + [(.068 * math.sin(a), .012 + .068 * math.cos(a)) for a in [math.radians(q) for q in (76, 60, 45, 30, 15, 0)]], FACE, n=24, axis="z")
    F = D + Vector((0, 0, .012))
    qs = g.part("quills", tuple(D), dict(kind="slide", by=[0, 0, -.036], back=.35, also=dict(kind="beat", size=.07)))
    for th, n, o in ((0, 1, 0), (.36, 6, 0), (.72, 12, .5), (1.07, 18, 0)):
        for k in range(n):
            ph = 2 * PI * (k + o) / n
            v = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            e = (v + Vector((0, 0, .55))).normalized()
            b.stack.append(Matrix.Translation(F + v * .0665) @ Vector((0, 1, 0)).rotation_difference(e).to_matrix().to_4x4())
            b.lathe(0, 0, 0, [(.0086, -.002), (.0082, .0035), (0, .004)], BRASS, n=6, soft=30)
            b.stack.pop()
            r = F - D + v * .0665
            pipe(qs, [(-.03, .0045, r), (.022, .0045, 0)], e, STEEL_B)
            pipe(qs, [(.022, .0045, r), (.034, .0045, 0)], e, INK)
            pipe(qs, [(.034, .0045, r), (.043, .0040, 0), (.056, .0004, 0)], e, CREAM_B)
    sc = g.part("scales", tuple(D), dict(kind="beat", size=.05))
    with sc.at(-D.x, -D.y, -D.z):
        for q, (z1, n, L, fl) in enumerate(((.176, 11, .05, .011), (.141, 11, .05, .009), (.107, 10, .05, .008), (.073, 9, .048, .007), (.041, 7, .046, .006), (.010, 6, .042, .005), (-.018, 5, .036, .003))):
            for k in range(n):
                scale(sc, z1, 2 * PI * (k + .5 * (q % 2)) / n + PI / 2, L, PI / n * 1.16, fl, COAT, q == 0)
    # the plunger behind
    pl = g.part("plunger", (0, .052, -.05), dict(kind="slide", by=[0, 0, .02], back=.35))
    pl.cyl(0, 0, -.034, .0055, .05, STEEL, n=10, axis="z")
    pl.lathe(0, 0, -.034, [(0, -.027), (.0065, -.0258), (.012, -.0225), (.0155, -.0175), (.0165, -.0115), (.015, -.0055), (.011, -.001), (.0065, .003)], RED, n=14, axis="z")
