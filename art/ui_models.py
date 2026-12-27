"""Extra models that only appear in menu pictures (tools/pics.mjs): coat, boots, ingots, tokens, emblems.

  /opt/venv/bpy/bin/python art/ui_models.py [name name]   ->  art/.cache/ui_kit.{json,bin}
"""
import math, os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: F401
from mathutils import Vector
import kit  # noqa: F401
from kit_mats import *
from kit_held import bell_shape
from meshlib import PI, Mat, Model, pack

HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, ".cache")
B = {}
def model(**kw):
    def w(fn): B[fn.__name__] = (fn, kw); return fn
    return w
S = lambda a: math.sin(a)
C = lambda a: math.cos(a)
BRASS = Mat("d29a48", .34, .55, vary=.1, wear=.9, edge="ffdc92", dirt=.25)
BRASS_D = Mat("9a6c34", .42, .55, vary=.12, wear=.8, edge="dba85a", dirt=.4)
OIL = Mat("d08f30", .62, .02, vary=.16, wear=.35, dirt=.3, edge="efbd62", scale=3)
OIL_D = OIL.but(color="ad7127")
FLEECE = Mat("efe3c6", .98, vary=.16, wear=.1, dirt=.12, scale=6)
LEATHER = Mat("9a5a34", .6, vary=.16, wear=.75, edge="d0905c", dirt=.25, scale=3)
LEATHER_D = Mat("6c4430", .7, vary=.14, wear=.6, edge="a87450", dirt=.2)
ENR = Mat("c63a26", .34, .08, vary=.06, wear=.7, edge="e8d8b8", dirt=.15)
ENT = Mat("2f8a80", .34, .08, vary=.06, wear=.7, edge="e8d8b8", dirt=.15)
ENG = Mat("2f5f4a", .34, .08, vary=.06, wear=.7, edge="e8d8b8", dirt=.15)
ENC = Mat("f0e4c4", .4, .04, vary=.05, wear=.4, edge="c9a872", dirt=.15)
INK = Mat("3a3634", .8, vary=.05, wear=.1, dirt=0)


def loft(m, rings, mat, n=16, cap=True, soft=60, p=2.4):
    """rings: (center, half x, half z[, tilt around x]) bottom to top, superellipse sections"""
    vs, fs = [], []
    for r in rings:
        c, rx, rz = r[0], r[1], r[2]; t = r[3] if len(r) > 3 else 0
        for i in range(n):
            a = 2 * PI * i / n; x = math.copysign(abs(S(a)) ** (2 / p), S(a)) * rx; z = math.copysign(abs(C(a)) ** (2 / p), C(a)) * rz
            vs.append((c[0] + x, c[1] - S(t) * z, c[2] + z * C(t)))
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n; fs.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    if cap:
        fs.append(tuple(range(n))[::-1]); fs.append(tuple((len(rings) - 1) * n + i for i in range(n)))
    m.faces(vs, fs, mat, soft)


def limb(m, pts, mat, n=12, soft=60):
    """a sleeve: (point, radius) along a path"""
    import bmesh
    bm = bmesh.new(); rows = []; prev = None; P = [Vector(p[0]) for p in pts]
    for k, p in enumerate(P):
        t = (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized()
        u = (prev - t * prev.dot(t)).normalized() if prev else t.cross(Vector((0, 0, 1))).normalized(); prev = u; w = t.cross(u)
        rows.append([bm.verts.new(p + (u * C(2 * PI * i / n) + w * S(2 * PI * i / n)) * pts[k][1]) for i in range(n)])
    for a, b in zip(rows, rows[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); m._bevel(bm, 0); m.add(bm, mat, None, soft)


def bell_poly(s=1.0):
    r = [(.36, -.3), (.36, -.24), (.29, -.17), (.25, -.02), (.21, .14), (.12, .24), (.05, .27), (.05, .32)]
    return [(x * s, y * s) for x, y in r] + [(-x * s, y * s) for x, y in reversed(r)]


def star_poly(n, R, r, rot=0):
    return [((R if i % 2 == 0 else r) * -S(PI * i / n + rot), (R if i % 2 == 0 else r) * C(PI * i / n + rot)) for i in range(2 * n)]


def ngon(n, R, rot=0):
    return [(-R * S(2 * PI * i / n + rot), R * C(2 * PI * i / n + rot)) for i in range(n)]


BOLT = [(.09, .5), (-.3, -.06), (-.05, -.06), (-.15, -.5), (.3, .1), (.05, .1), (.24, .5)]


@model()
def u_coat(m):
    # conductor's oilskin: wide, collar up, sleeves held out as if worn
    loft(m, [((0, 0, 0), .33, .2), ((0, .03, 0), .345, .21), ((0, .28, 0), .285, .175), ((0, .46, 0), .25, .15), ((0, .5, 0), .245, .148), ((0, .7, 0), .29, .165), ((0, .86, 0), .29, .16), ((0, .95, 0), .2, .125), ((0, .99, 0), .13, .1)], OIL, n=20)
    for s in (-1, 1):
        limb(m, [((s * .22, .87, 0), .115), ((s * .31, .83, 0), .112), ((s * .39, .7, .02), .102), ((s * .445, .5, .05), .096), ((s * .46, .36, .09), .1)], OIL, 12)
        limb(m, [((s * .447, .47, .055), .108), ((s * .46, .345, .092), .114)], OIL_D, 12); limb(m, [((s * .459, .36, .089), .117), ((s * .462, .335, .094), .117)], FLEECE, 12)
        m.cyl(s * .47, .42, .175, .016, .012, BRASS, n=9, axis="z")
        # shoulder straps, pockets with flaps, lapels
        m.box(s * .2, .925, 0, .16, .025, .075, OIL_D, bev=.008, rz=-s * .45); m.cyl(s * .26, .92, .01, .018, .016, BRASS, n=9)
        m.box(s * .165, .15, .178, .15, .15, .03, OIL_D, bev=.01, rx=-.16, ry=s * .3); m.box(s * .167, .275, .172, .165, .055, .04, OIL, bev=.01, rx=-.16, ry=s * .3); m.cyl(s * .172, .29, .19, .014, .012, BRASS, n=8, axis="z")
        m.prism([(0, .62), (s * .03, .62), (s * .15, .86), (s * .1, .97), (s * .045, .93)] if s > 0 else [(s * .045, .93), (s * .1, .97), (s * .15, .86), (s * .03, .62), (0, .62)], .02, FLEECE, z=.168, bev=.006)
        for y in (.1, .2, .31, .415, .56, .65): m.cyl(s * .055, y, .2 - y * .06 if y < .45 else .162, .02, .02, BRASS, n=10, axis="z", bev=.004)
    # front edge, belt, buckle
    m.box(.012, .02, .197, .012, .42, .02, OIL_D, bev=.003, rx=-.13); m.box(0, .5, .155, .012, .16, .012, OIL_D, bev=.003)
    loft(m, [((0, .455, 0), .262, .165), ((0, .515, 0), .262, .163)], LEATHER, n=20, soft=35)
    m.box(0, .445, .168, .1, .08, .02, BRASS, bev=.008); m.box(0, .463, .176, .055, .044, .014, LEATHER_D, bev=.003); m.box(.0, .48, .186, .05, .01, .008, BRASS, bev=0)
    # fleece collar standing up behind
    for i in range(13):
        a = -2.35 + 4.7 * i / 12; m.ball(.15 * S(a), .985 + .035 * C(a) * -1, -.115 * C(a) + .015, .062, FLEECE, sub=2, bump=.22, bs=3)
    m.torus(0, 1.02, 0, .095, .02, LEATHER_D, n=14, k=5); m.torus(0, 1.09, -.115, .028, .008, BRASS, n=10, k=4, axis="z")
    m.box(-.15, .74, .165, .07, .05, .01, ENR, bev=.004, ry=-.25); m.box(-.15, .757, .172, .045, .014, .006, ENC, bev=0, ry=-.25)


@model()
def u_boots(m):
    def boot(sx):
        sole = [(-.17, 0), (-.05, 0), (-.04, .025), (.03, .025), (.05, 0), (.27, 0), (.305, .03), (.3, .065), (-.17, .065)]
        m.prism(sole, .19, RUBBER.but(color="5a5450"), axis="x", bev=.012)
        m.prism([(-.165, .066), (.285, .066), (.285, .082), (-.165, .082)], .182, BRASS_D.but(color="d8b078", metal=0, rough=.8), axis="x", bev=.004)
        loft(m, [((0, .08, .055), .088, .225), ((0, .13, .05), .089, .22), ((0, .17, .02), .084, .175), ((0, .22, -.03), .08, .115), ((0, .3, -.055), .082, .098), ((0, .42, -.06), .09, .104), ((0, .5, -.06), .094, .108)], LEATHER, n=18)
        m.ball(0, .105, .19, .093, BRASS, sub=3, s=(1.0, .78, 1.12), flat=-.02)
        loft(m, [((0, .09, .125), .093, .045), ((0, .165, .115), .088, .04)], LEATHER_D, n=14)
        loft(m, [((0, .5, -.06), .104, .118), ((0, .56, -.06), .108, .122)], FLEECE.but(vary=.2), n=18); m.cyl(0, .553, -.06, .078, .012, INK, n=14)
        m.box(0, .2, .062, .05, .3, .012, LEATHER_D, bev=.004, rx=-.03)
        for k in range(6):
            y = .2 + k * .052; z = .1 - min(k, 3) * .014 if k < 2 else .058 + (k - 2) * .001
            for s in (-1, 1): m.cyl(s * .042, y, z - .006, .012, .016, BRASS, n=8, axis="z")
            m.rod((-.042, y, z + .014), (.042, y + (.03 if k < 5 else 0), z + .012), .0085, ENC, 5); m.rod((.042, y, z + .014), (-.042, y + (.03 if k < 5 else 0), z + .012), .0085, ENC, 5)
        for s in (-1, 1): m.torus(s * .035, .475, .075, .028, .008, ENC, n=9, k=4, axis="z")
        m.box(0, .37, -.165, .035, .13, .014, LEATHER_D, bev=.004)
        loft(m, [((0, .345, -.058), .096, .112), ((0, .385, -.058), .098, .114)], LEATHER_D, n=18, soft=35); m.box(sx * .098, .335, -.03, .014, .06, .05, BRASS, bev=.005)
    with m.at(-.12, 0, -.05, ry=-.12): boot(-1)
    with m.at(.13, 0, .06, ry=.3): boot(1)


@model(ground=False)
def u_charm(m):
    # big tram token with a small bell and a teal bead on a red cord
    CORD = ENR.but(rough=.8)
    m.tube([(0, .16, 0), (-.1, .24, .01), (-.13, .34, 0), (-.07, .43, -.01), (.03, .45, 0), (.12, .39, .01), (.13, .29, 0), (.08, .2, -.01), (0, .16, .0)], .026, CORD, n=8)
    m.ball(0, .13, 0, .062, ENT, sub=3); m.torus(0, .13, 0, .045, .018, BRASS, n=14, k=5, axis="y"); m.torus(0, .05, 0, .045, .016, BRASS_D, n=12, k=5, axis="x")
    m.cyl(0, -.25, -.03, .3, .06, BRASS, n=32, axis="z", bev=.012); m.torus(0, -.25, .032, .265, .022, BRASS, n=32, k=6, axis="z"); m.cyl(0, -.25, .026, .245, .008, ENT, n=30, axis="z")
    with m.at(0, -.235, .05, s=.6): m.prism(bell_poly(), .07, BRASS, bev=.02); m.ball(0, -.33, 0, .08, BRASS, sub=2)
    m.tube([(.03, .12, .04), (.16, .06, .08), (.24, -.04, .1)], .02, CORD, n=7)
    with m.at(.26, -.13, .1, rz=.25, s=1.05): bell_shape(m, .13, .19, -.12, BRASS); m.torus(0, .09, 0, .028, .011, BRASS_D, n=10, k=5, axis="z"); m.ball(.0, -.13, 0, .035, IRON, sub=1)


@model()
def u_caltrops(m):
    # three forged iron stars, red paint on the welds
    SP = STEEL.but(color="b8c0c2", wear=1, rust=.12)
    for x, z, k, ro in ((-.2, .02, 1, .3), (.2, .12, .92, 1.1), (.05, -.3, .95, 2.0)):
        with m.at(x, .125 * k, z, ry=ro, s=k):
            m.ball(0, 0, 0, .05, ENR, sub=2)
            for d in ((0, 1, 0), (.943, -.333, 0), (-.471, -.333, .816), (-.471, -.333, -.816)):
                q = [c * .33 for c in d]; b = [c * .03 for c in d]; m.rod(b, q, .042, SP, 7, r2=.002); m.rod([c * .035 for c in d], [c * .1 for c in d], .052, ENR, 7, r2=.045)


def gear(m, R, r, t, n, mat, hole=.3, spokes=5):
    pts = []
    for i in range(n):
        a = 2 * PI * i / n; w = PI / n
        for da, q in ((-w * .62, r), (-w * .38, R), (w * .38, R), (w * .62, r)): pts.append((-q * S(a + da), q * C(a + da)))
    m.prism(pts, t, mat, bev=min(.012, t * .2)); m.cyl(0, 0, -t * .75, R * .36, t * 1.5, mat.but(wear=1), n=14, axis="z", bev=.008); m.cyl(0, 0, t * .74, R * .17, .012, INK, n=6, axis="z")
    for i in range(spokes):
        a = 2 * PI * i / spokes; m.cyl(R * .6 * S(a), R * .6 * C(a), t * .46, R * .13, .012, INK, n=10, axis="z")


@model()
def u_scrap(m):
    with m.at(-.1, .27, -.04, rx=-.18, rz=.2, ry=.15): gear(m, .3, .24, .09, 11, RED.but(wear=.9, rust=.2, metal=.3))
    with m.at(.24, .17, .08, rx=-.35, ry=-.4): gear(m, .19, .148, .07, 9, BRASS)
    # corrugated sheet behind, pipe elbow, spring, nuts, plate
    with m.at(.12, .0, -.24, rx=-.3, rz=-.22): m.corrugated(0, 0, 0, .5, .46, .035, .09, TEAL.but(wear=.9, rust=.3), rows=2)
    m.tube([(-.42, .06, .14), (-.2, .06, .24), (-.06, .07, .27), (.0, .11, .27), (.01, .2, .25)], .05, STEEL.but(rust=.2), n=10); m.torus(.01, .2, .25, .052, .017, STEEL_D, n=12, k=5); m.torus(-.4, .06, .15, .05, .017, STEEL_D, n=12, k=5, axis="x")
    m.tube([(.2 + .055 * C(a * .8) , .055 + .055 * S(a * .8), .22 + a * .0062) for a in range(36)], .013, STEEL.but(wear=1), n=5)
    for x, y, z, s, r in ((-.27, .0, .33, 1, .3), (.1, .0, .4, .8, 1.0), (.36, 0, .33, .9, .2)):
        m.cyl(x, y, z, .065 * s, .05 * s, STEEL.but(wear=1), n=6, bev=.008, rot=r); m.cyl(x, y + .05 * s, z, .034 * s, .003, INK, n=10)
    m.box(-.33, 0, -.02, .3, .05, .3, RUSTY, bev=.01, ry=.4); m.box(.3, 0, -.1, .34, .06, .26, IRON, bev=.01, ry=-.3); m.box(0, 0, .02, .5, .08, .4, STEEL_D, bev=.015, ry=.1)


@model()
def u_bronze(m):
    def bar(x, y, z, ry, mt=BRASS):
        with m.at(x, y, z, ry=ry):
            m.box(0, 0, 0, .46, .15, .2, mt, bev=.018, taper=(.84, .7), cut=.12); m.box(0, .148, 0, .26, .006, .08, BRASS_D, bev=.002)
            with m.at(0, .157, 0, rx=-PI / 2, s=.11): m.prism(bell_poly(), .06, mt, bev=.01)
    bar(-.02, 0, .13, .06); bar(.03, 0, -.13, -.05, BRASS.but(color="c98a3e")); bar(.0, .151, .0, .34)


@model()
def u_meds(m):
    # amber pill bottle, blue vial, bandage roll with a red cross
    AMB = Mat("e07a22", .25, .02, glow=.12, vary=.08, wear=.2, dirt=.05, edge="ffb060")
    m.lathe(-.1, 0, -.05, [(0, 0), (.15, 0), (.16, .02), (.16, .33), (.13, .37), (.13, .39)], AMB, n=20); m.cyl(-.1, .385, -.05, .158, .11, WHITE, n=20, bev=.014)
    for i in range(20): a = 2 * PI * i / 20; m.box(-.1 + .158 * S(a), .4, -.05 + .158 * C(a), .016, .075, .012, WHITE, bev=0, ry=a)
    m.cyl(-.1, .07, -.05, .1635, .2, ENC, n=20); 
    for w, h in ((.13, .045), (.045, .13)): m.box(-.1, .17 - h / 2, .112, w, h, .016, ENR, bev=.004)
    m.lathe(.2, 0, -.1, [(0, 0), (.075, 0), (.08, .015), (.08, .2), (.035, .26), (.035, .3)], Mat("3f9ec4", .15, .05, glow=.15, dirt=.05, edge="a8e8ff"), n=14); m.cyl(.2, .3, -.1, .05, .05, BRASS, n=12, bev=.008); m.cyl(.2, .06, -.1, .082, .1, ENC, n=14)
    m.cyl(.13, .115, .16, .115, .15, FLEECE.but(vary=.05), n=20, axis="x", bev=.012) if False else m.cyl(.18, .11, .1, .11, .15, WHITE.but(color="f0e8d8"), n=20, axis="z", bev=.014)
    for r in (.085, .06, .035): m.torus(.18, .11, .252, r, .005, CLOTH, n=16, k=4, axis="z")
    m.box(.3, 0, .175, .2, .02, .15, WHITE.but(color="f0e8d8"), bev=.006, ry=0)
    for x, z, c in ((-.08, .22, ENR), (-.2, .2, ENC), (.02, .27, ENC)): m.ball(x, .024, z, .036, c, sub=2, s=(1.4, .65, 1))


@model(ground=False)
def u_core(m):
    # what is left of a boss: a glowing heart grown through a cracked bronze bell
    FL = Mat("a03a56", .4, .0, vary=.3, scale=5, wear=.4, edge="f08a80", dirt=.1); GL = Mat("d8ff4a", .4, glow=1, wear=0, dirt=0, vary=.1)
    m.ball(0, .02, 0, .27, FL, sub=3, s=(1.05, 1.1, .95), bump=.3, bs=2.2); 
    for i in range(16):
        a = i * 2.4; y = -.2 + .42 * i / 15; r = math.sqrt(max(0, .072 - y * y)); m.ball(r * S(a), y + .02, r * C(a), .075 if i % 3 else .06, GL if i % 3 == 0 else FL, sub=2, bump=.2)
    for k, (tz, ry) in enumerate(((0, .5), (0, 2.1))):
        with m.at(0, .02, 0, ry=ry): m.torus(0, 0, 0, .325, .026, BRASS, n=26, k=6, axis="z")
    with m.at(0, .02, 0, rx=.12): m.torus(0, 0, 0, .33, .03, BRASS, n=28, k=6, axis="y")
    for i in range(8):
        a = i * PI / 4 + .2; m.ball(.352 * S(a), .02 - .12 * C(a) * .33, .352 * C(a), .03, BRASS_D, sub=1)
    m.lathe(0, .33, 0, [(.13, 0), (.12, .04), (.06, .07), (.045, .1), (0, .11)], BRASS, n=14); m.torus(0, .48, 0, .05, .018, BRASS_D, n=12, k=5, axis="z")
    m.lathe(0, -.38, 0, [(0, -.03), (.05, -.02), (.06, .02), (.12, .06), (.13, .09)], BRASS, n=14)
    for i in range(5):
        a = i * 1.257 + .3; m.tube([(.1 * S(a), .22, .1 * C(a)), (.22 * S(a), .31, .22 * C(a)), (.34 * S(a + .15), .3, .34 * C(a + .15)), (.41 * S(a + .3), .21, .41 * C(a + .3))], .034, FL, n=7, r2=.008)


def token(m, big=True):
    m.cyl(0, 0, -.025, .3, .05, BRASS, n=32, axis="z", bev=.01); m.torus(0, 0, .024, .268, .018, BRASS, n=32, k=5, axis="z"); m.cyl(0, 0, .021, .25, .006, BRASS_D, n=30, axis="z")
    if big:
        with m.at(0, .015, .036, s=.5): m.prism(bell_poly(), .06, BRASS, bev=.02); m.ball(0, -.33, 0, .08, BRASS, sub=1)
        for i in range(12): a = 2 * PI * i / 12; m.ball(.215 * S(a), .215 * C(a), .027, .012, BRASS, sub=1)


@model()
def u_marks(m):
    for k in range(4):
        with m.at(.2 + .02 * S(k * 2.3), .026 + k * .052, -.12 + .02 * C(k * 1.7), rx=-PI / 2): token(m, k == 3)
    for k in range(2):
        with m.at(-.27 + .02 * k, .026 + k * .052, -.1, rx=-PI / 2): token(m, k == 1)
    with m.at(-.03, .295, .13, rx=-.16, ry=.1, rz=.1): token(m)


@model()
def u_token(m):
    with m.at(0, .3, 0): token(m)


@model()
def u_chest(m):
    # enamel strongbox, lid ajar, warm light spilling out
    m.box(0, .03, 0, .8, .36, .5, ENT, bev=.02, cut=.12)
    for x in (-.4, .4):
        for z in (-.25, .25): m.box(x * .97, 0, z * .96, .09, .4, .09, BRASS, bev=.014)
    for y in (.02, .35): m.box(0, y, .25, .8, .05, .03, BRASS, bev=.008); m.box(-.4, y, 0, .03, .05, .5, BRASS, bev=.008); m.box(.4, y, 0, .03, .05, .5, BRASS, bev=.008)
    m.box(0, .385, 0, .74, .02, .44, Mat("f0a030", .5, glow=.55, dirt=0), bev=0)
    for i, (x, z, a, t) in enumerate(((-.24, .1, .5, .3), (-.08, .12, -.4, .1), (.1, .1, .3, -.2), (.25, .08, -.6, .2), (-.18, -.08, .2, -.3), (.02, -.05, .9, .25), (.2, -.1, -.3, -.1), (0, .02, .1, .5), (-.12, .03, -.2, -.5))):
        with m.at(x, .415 + .022 * (i % 3) + (.03 if i > 6 else 0), z, rx=-PI / 2 + a * .6, rz=t, s=.36): token(m)
    with m.at(0, .42, -.25, rx=-.62):
        N = 9; out = [(.52 * (.5 + .5 * -C(PI * i / N)), .25 * S(PI * i / N) + .02) for i in range(N + 1)]
        m.prism([(a, b) for a, b in reversed(out)], .8, ENT, axis="x", bev=.01)
        for x in (-.36, 0, .36): m.prism([(.26 + (a - .26) * 1.05, b * 1.09) for a, b in reversed(out)], .085, BRASS, x=x, axis="x", bev=.008)
        m.box(0, -.015, .26, .82, .045, .54, BRASS, bev=.01); m.box(0, -.022, .26, .74, .01, .46, Mat("e89a34", .5, glow=.5, dirt=0), bev=0)
        m.box(0, -.1, .53, .12, .14, .03, BRASS, bev=.01)
    m.cyl(0, .23, .262, .1, .035, BRASS, n=20, axis="z", bev=.008); m.cyl(0, .23, .295, .08, .006, ENR, n=20, axis="z")
    with m.at(0, .235, .306, s=.17): m.prism(bell_poly(), .1, ENC, bev=.02); m.ball(0, -.34, 0, .09, ENC, sub=1)
    for s in (-1, 1): m.tube([(s * .415, .27, -.09), (s * .47, .24, -.09), (s * .47, .24, .09), (s * .415, .27, .09)], .02, BRASS_D, n=6)


@model(ground=False)
def u_xp(m):
    # teal enamel badge with a brass star
    m.cyl(0, 0, -.04, .42, .08, BRASS, n=8, axis="z", bev=.02, rot=PI / 8); m.cyl(0, 0, .036, .37, .012, ENT, n=8, axis="z", rot=PI / 8); 
    m.prism(star_poly(5, .33, .15), .1, BRASS, z=.06, bev=.035); m.ball(0, 0, .1, .07, ENC, sub=2, s=(1, 1, .4))
    for i in range(8): a = i * PI / 4 + PI / 8; m.ball(.385 * S(a), .385 * C(a), .042, .022, BRASS_D, sub=1)
    

@model(ground=False)
def u_power(m):
    # red enamel shield plate with a big brass bolt
    sh = [(0, -.5), (.24, -.36), (.4, -.12), (.42, .36), (.2, .4), (0, .48), (-.2, .4), (-.42, .36), (-.4, -.12), (-.24, -.36)]
    m.prism(sh, .1, BRASS, bev=.025); m.prism([(x * .86, y * .87) for x, y in sh], .03, ENR, z=.05, bev=.008)
    with m.at(0, 0, .1, s=.8, rz=-.05): m.prism(BOLT[::-1] if False else BOLT, .1, Mat("ffb92e", .3, .3, glow=.16, vary=.05, wear=.9, edge="fff0b0", dirt=.05), bev=.022)


@model(ground=False)
def u_star(m):
    m.prism(star_poly(5, .5, .22), .14, BRASS, bev=.05)


@model(ground=False)
def u_moon(m):
    ph, A, D = math.atan2(.14, .22), .921, 1.465
    a = [(.5 * C(t), .5 * S(t)) for t in [ph + A + (2 * PI - 2 * A) * i / 24 for i in range(25)]]
    b = [(.22 + .4 * C(t), .14 + .4 * S(t)) for t in [ph - D + 2 * PI - (2 * PI - 2 * D) * i / 20 for i in range(1, 20)]]
    m.prism(a + b, .14, Mat("f2c566", .5, .05, glow=.3, vary=.1, wear=.4, dirt=.1), bev=.03)


@model()
def u_calendar(m):
    # tear-off day calendar with brass rings and a bell
    m.box(0, 0, 0, .7, .78, .1, WOOD_D, bev=.02); m.box(0, .04, .06, .62, .7, .05, PAPER, bev=.006); m.box(.006, .034, .05, .63, .7, .03, PAPER.but(color="cfc3a2"), bev=.004)
    m.box(0, .56, .07, .64, .19, .06, ENR, bev=.012)
    for x in (-.2, .2): m.torus(x, .77, .06, .05, .017, BRASS, n=12, k=5, axis="x"); m.cyl(x, .68, .1, .03, .01, INK, n=10, axis="z")
    with m.at(0, .315, .1, s=.62): m.prism(bell_poly(), .06, BRASS, bev=.02); m.ball(0, -.34, 0, .08, BRASS, sub=1)
    m.prism([(-.31, .04), (-.18, .04), (-.31, .16)][::-1], .012, PAPER.but(color="b8aa86"), z=.092, bev=0)


@model()
def u_week(m):
    # wall board with seven brass tabs, the last one red
    m.box(0, 0, 0, .96, .8, .08, WOOD_D, bev=.02); m.box(0, .05, .035, .86, .7, .03, ENG, bev=.01); m.box(0, .6, .055, .8, .13, .03, ENC, bev=.01)
    with m.at(0, .665, .075, s=.16): m.prism(bell_poly(), .1, ENR, bev=.02)
    for i in range(7):
        x = -.33 + (i % 4) * .22 if i < 4 else -.22 + (i - 4) * .22; y = .43 if i < 4 else .19
        m.torus(x, y, .06, .085, .017, BRASS, n=16, k=5, axis="z"); m.cyl(x, y, .06, .08, .02, BRASS if i < 5 else ENR if i == 6 else INK, n=16, axis="z", bev=.004)
        if i < 5: m.prism([(-.045, .0), (-.02, -.03), (.05, .045), (.03, .06), (-.018, .01), (-.03, .02)], .014, ENC, x=x, y=y, z=.09, bev=0)
        if i == 6:
            with m.at(x, y, .09, s=.1): m.prism(star_poly(5, .6, .26), .1, BRASS, bev=.03)


@model()
def u_ticket(m):
    def tk(x, y, z, rz, col, ry=0):
        with m.at(x, y, z, rz=rz, ry=ry):
            w, h, r = .42, .23, .055; p = []
            for cx, cy, a0 in ((w, -h, PI), (w, h, 1.5 * PI), (-w, h, 0), (-w, -h, .5 * PI)):
                p += [(cx + r * C(a0 - t * PI / 2 * -1 * -1 + PI / 2 * 0), cy + r * S(a0 - t * PI / 2)) for t in (0, .33, .67, 1)]
            m.prism(p, .025, col, bev=.004)
            for s in (-1, 1): m.box(0, s * .185 - .007, .016, .72, .014, .006, ENR, bev=0)
            m.box(.2, -.17, .016, .01, .34, .006, INK, bev=0)
            with m.at(-.1, .0, .022, s=.42): m.prism(bell_poly(), .04, ENR, bev=.006); m.ball(0, -.34, 0, .07, ENR, sub=1)
            for k, q in enumerate((.09, .03, -.03, -.09)): m.box(.3, q - .01, .016, .12 if k % 2 else .16, .022, .006, INK, bev=0)
    tk(.03, .42, -.07, -.32, Mat("e6b45a", .8, vary=.06, wear=.3, dirt=.1)); tk(-.03, .32, 0, .12, PAPER.but(color="f2e6c6"))


@model()
def u_route(m):
    # enamel line sign: stations on a line, last one is a skull red terminus
    m.box(0, 0, 0, 1.0, .62, .07, BRASS, bev=.02); m.box(0, .035, .03, .93, .55, .03, ENG, bev=.01); m.box(0, .43, .045, .93, .15, .025, ENC, bev=.008)
    for i in range(3): m.box(-.26 + i * .24, .492, .06, .18, .028, .01, INK, bev=0)
    m.rod((-.36, .13, .06), (-.12, .13, .06), .022, ENC, 8); m.rod((-.12, .13, .06), (.06, .29, .06), .022, ENC, 8); m.rod((.06, .29, .06), (.34, .29, .06), .022, ENC, 8)
    for x, y in ((-.36, .13), (-.12, .13), (.06, .29)): m.cyl(x, y, .045, .058, .04, BRASS, n=16, axis="z", bev=.006); m.cyl(x, y, .085, .032, .006, ENC, n=12, axis="z")
    m.cyl(.34, .29, .045, .098, .045, BRASS, n=18, axis="z", bev=.008); m.cyl(.34, .29, .09, .075, .008, ENR, n=18, axis="z")
    for x in (-.45, .45):
        for y in (.05, .56): m.cyl(x, y, .045, .018, .012, BRASS_D, n=6, axis="z")
    for x in (-.35, .35): m.torus(x, .65, 0, .04, .013, BRASS_D, n=10, k=5, axis="z")


@model()
def u_deep(m):
    # tunnel mouth going down, rails, stone arch, red lamp
    n = 11; R = .4
    for i in range(n):
        a = PI * (i + .5) / n; m.at(-C(a) * R * 1.02, .3 + S(a) * R * 1.02, 0, rz=PI / 2 - a if False else -(PI / 2 - a) * -1)
        m.box(0, -.075, 0, .14, .17, .3, STONE if i % 2 else STONE_D.but(color="948e84"), bev=.018, taper=(1.12, 1)); m.__exit__()
    for s in (-1, 1):
        for k in range(2): m.box(s * R * 1.02, k * .15, 0, .17, .148, .3, STONE if k else STONE_D.but(color="948e84"), bev=.018)
    m.box(0, 0, -.13, .8, .32, .02, INK.but(color="1c2422"), bev=0); m.cyl(0, .3, -.14, .4, .02, INK.but(color="1c2422"), n=22, axis="z")
    for k in range(4): m.torus(0, .3, -.02 - k * .035, .33 - k * .055, .012, Mat("e07a2a", .5, glow=.75 - k * .18, dirt=0), n=22, k=4, axis="z")
    m.box(0, 0, .3, .78, .04, .7, SOIL.but(color="7a6a58"), bev=.012, cut=.12)
    for k in range(4): m.box(0, .035, .05 + k * .17, .56, .035, .075, WOOD_D, bev=.008)
    for s in (-1, 1): m.box(s * .19, .065, .3, .035, .05, .7, STEEL.but(wear=1), bev=.006)
    m.box(0, .72, .13, .15, .2, .05, BRASS, bev=.012); m.cyl(0, .82, .15, .05, .03, LIT_R, n=14, axis="z")


@model(ground=False)
def u_shield(m):
    # guild war shield: quartered red and cream, brass rim, bell boss
    sh = [(0, -.52), (.26, -.34), (.4, -.06), (.42, .4), (0, .46), (-.42, .4), (-.4, -.06), (-.26, -.34)]
    m.prism(sh, .08, BRASS, bev=.02); i = [(x * .88, y * .89) for x, y in sh]
    m.prism([i[0], i[1], i[2], i[3], i[4]], .03, ENR, z=.04, bev=.004); m.prism([i[4], i[5], i[6], i[7], i[0]], .03, ENT, z=.04, bev=.004)
    m.box(0, -.45, .055, .05, .88, .02, BRASS, bev=.005); m.cyl(0, .0, .05, .2, .04, BRASS, n=24, axis="z", bev=.01); m.cyl(0, 0, .092, .165, .006, ENC, n=24, axis="z")
    with m.at(0, .01, .11, s=.36): m.prism(bell_poly(), .08, ENR, bev=.02); m.ball(0, -.34, 0, .08, ENR, sub=1)


@model(ground=False)
def u_sight(m):
    R = ENR.but(glow=.3)
    m.torus(0, 0, 0, .42, .035, R, n=36, k=6, axis="z")
    for i in range(4): a = i * PI / 2; m.box(.42 * S(a), .42 * C(a) - .1, 0, .05, .2, .05, R, bev=.01, rz=-a) if i % 2 == 0 else m.box(.42 * S(a), -.025, 0, .2, .05, .05, R, bev=.01)


@model()
def u_lantern(m):
    m.lathe(0, 0, 0, [(0, 0), (.24, 0), (.25, .03), (.22, .09), (.16, .12), (.15, .15)], ENR, n=16); m.lathe(0, .14, 0, [(.13, 0), (.175, .08), (.18, .18), (.13, .3), (.1, .32)], Mat("ffca6a", .2, .02, glow=.5, wear=0, dirt=0, vary=.05), n=16)
    m.lathe(0, .45, 0, [(.13, 0), (.2, .02), (.19, .05), (.1, .11), (.09, .17), (.12, .19), (.05, .24), (0, .25)], ENR, n=16)
    for i in range(4): a = i * PI / 2 + .4; m.tube([(.2 * S(a), .08, .2 * C(a)), (.215 * S(a), .28, .215 * C(a)), (.17 * S(a), .48, .17 * C(a))], .012, BRASS, n=5)
    m.torus(0, .3, 0, .205, .01, BRASS, n=20, k=5); m.tube([(-.19, .47, 0), (-.23, .62, 0), (-.12, .8, 0), (0, .85, 0), (.12, .8, 0), (.23, .62, 0), (.19, .47, 0)], .014, BRASS, n=6)


@model()
def u_toolbox(m):
    m.box(0, 0, 0, .74, .3, .34, ENR, bev=.02, cut=.12); m.box(0, .29, 0, .77, .04, .37, BRASS, bev=.01); m.box(0, .325, 0, .68, .02, .28, INK, bev=0)
    for s in (-1, 1): m.box(s * .33, .3, 0, .035, .28, .06, STEEL, bev=.008); m.box(s * .25, .1, .172, .09, .12, .02, BRASS, bev=.008)
    m.cyl(-.36, .55, 0, .032, .72, WOOD, n=10, axis="x", bev=.006)
    with m.at(0, .15, .185, s=.2): m.prism(bell_poly(), .1, ENC, bev=.02); m.ball(0, -.34, 0, .09, ENC, sub=1)


@model()
def u_base(m):
    pass


def lathe_plinth(m, R, h, mat, top):
    m.lathe(0, -h, 0, [(0, 0), (R * .97, 0), (R, h * .2), (R, h * .85), (R * .97, h)], mat, n=40, soft=30); m.cyl(0, -.02, 0, R * .965, .025, top, n=40)


@model()
def u_plinth(m):
    lathe_plinth(m, 1, .14, STONE_D, GRASS.but(color="7c8a48"))


@model()
def u_beds(m):
    # infirmary cot with red blanket, cross on the end board
    for s in (-1, 1):
        m.tube([(-.42, 0, s * .95), (-.42, .8 if s < 0 else .62, s * .95), (.42, .8 if s < 0 else .62, s * .95), (.42, 0, s * .95)], .028, WHITE, n=8)
        for x in (-.2, 0, .2): m.rod((x, .35, s * .95), (x, .78 if s < 0 else .6, s * .95), .014, WHITE, 6)
    m.box(0, .32, 0, .8, .06, 1.86, STEEL_D, bev=.01); m.box(0, .38, 0, .8, .15, 1.84, WHITE, bev=.04, cut=.2); m.box(0, .4, .28, .84, .155, 1.26, ENR.but(rough=.95), bev=.04, cut=.15); m.box(0, .42, -.4, .845, .145, .2, WHITE, bev=.03); m.box(0, .5, -.7, .56, .12, .32, WHITE, bev=.05, seg=2)
    m.box(0, .3, .97, .3, .3, .02, ENC, bev=.01); m.box(0, .425, .985, .2, .055, .012, ENR, bev=0); m.box(0, .35, .985, .055, .2, .012, ENR, bev=0)


@model()
def u_rack(m):
    # weapon rack for the armory wall, back at z = 0
    m.box(0, .5, .03, 2.0, 1.45, .05, WOOD_D, bev=.015, cut=.25)
    for y in (.75, 1.25, 1.75): m.box(0, y - .02, .08, 2.06, .07, .07, WOOD, bev=.012)
    for s in (-1, 1): m.box(s * 1.0, .45, .06, .09, 1.55, .1, WOOD_D, bev=.015)


@model()
def u_forge(m):
    # brick furnace with a glowing mouth and a crucible
    m.box(0, 0, 0, 1.7, 1.5, 1.0, BRICK, bev=.03, cut=.2)
    for y in range(6):
        for x in range(5):
            if 1 <= y <= 3 and 1 <= x <= 3: continue
            m.box(-.68 + x * .34 + (.0 if y % 2 else .06), .02 + y * .245, .5, .3, .21, .03, BRICK.but(color=("b06a4e", "96543f", "a45f48")[(x * 2 + y) % 3]), bev=.01)
    m.box(0, .24, .5, 1.0, .75, .05, INK, bev=.0); m.box(0, .27, .515, .86, .66, .05, Mat("ff8a2a", .6, glow=.7, wear=0, dirt=0, vary=.2, scale=6), bev=0)
    for i in range(6): m.ball(-.35 + i * .14, .33, .56, .1, FIRE if i % 2 else FIRE_Y, sub=2, bump=.4)
    m.box(0, .98, .56, 1.2, .14, .1, IRON, bev=.02); m.box(0, .16, .62, 1.2, .09, .26, IRON, bev=.02); m.box(0, 1.48, 0, 1.86, .12, 1.14, STONE, bev=.03); m.box(0, 1.6, -.1, 1.0, 1.4, .7, BRICK, bev=.03, taper=(.7, .8), cut=.2)


@model()
def u_crucible(m):
    m.lathe(0, 0, 0, [(0, 0), (.2, 0), (.27, .1), (.32, .38), (.34, .42), (.29, .42), (.28, .36), (0, .36)], IRON, n=16); m.cyl(0, .355, 0, .285, .015, Mat("ffb03a", .5, glow=1.1, dirt=0, wear=0), n=16)
    for s in (-1, 1): m.cyl(s * .32, .3, 0, .035, .08, STEEL, n=8, axis="x")


@model()
def u_ingots(m):
    u_bronze(m)


@model()
def u_maptable(m):
    m.box(0, .74, 0, 1.9, .08, 1.15, WOOD, bev=.02, cut=.2)
    for x in (-.82, .82):
        for z in (-.45, .45): m.box(x, 0, z, .12, .74, .12, WOOD_D, bev=.02)
    m.box(0, .5, 0, 1.6, .1, .08, WOOD_D, bev=.01); m.box(0, .82, 0, 1.55, .012, .9, PAPER.but(color="ecdcb0"), bev=.003, ry=.03)
    # streets, a river and the tram line
    for i in range(6): m.box(-.6 + i * .24, .833, 0, .018, .003, .8, STONE_D, bev=0, ry=.03 + .1 * S(i))
    for i in range(4): m.box(0, .833, -.33 + i * .2, 1.4, .003, .016, STONE_D, bev=0, ry=.06 * C(i))
    for i in range(8): m.box(-.63 + i * .18, .834, .14 * S(i * .7) - .05, .2, .003, .07, BLUE.but(color="6aa6be"), bev=0, ry=-.4 * C(i * .7))
    R = [(-.62, -.25), (-.3, -.22), (-.05, .1), (.3, .06), (.55, .3)]
    for a, b in zip(R, R[1:]): m.rod((a[0], .842, a[1]), (b[0], .842, b[1]), .013, ENR, 6)
    for k, (x, z) in enumerate(R): m.cyl(x, .838, z, .034, .1 if k == 4 else .03, ENR if k == 4 else BRASS, n=12, bev=.004)
    for x, z in ((.1, -.28), (-.45, .22), (.5, -.12)): m.rod((x, .84, z), (x, .97, z), .008, STEEL, 5); m.prism([(0, 0), (.1, .035), (0, .07)][::-1], .008, ENT, x=x, y=.9, z=z, bev=0)
    m.cyl(.68, .82, .34, .07, .05, BRASS, n=16, bev=.008); m.cyl(.68, .87, .34, .055, .004, ENC, n=16); m.lathe(-.7, .82, -.38, [(0, 0), (.05, 0), (.055, .1), (.03, .12), (0, .12)], ENC, n=12)


@model()
def u_shelfwall(m):
    # trophy shelves, back at z = 0
    m.box(0, 0, .16, 2.6, 2.1, .04, WOOD_D, bev=.01, cut=.3)
    for y in (0, .62, 1.26, 2.02): m.box(0, y, .33, 2.66, .07, .42, WOOD, bev=.014, cut=.4)
    for x in (-1.3, 1.3): m.box(x, 0, .32, .09, 2.1, .44, WOOD, bev=.014)


@model()
def u_kettle(m):
    m.lathe(0, 0, 0, [(0, 0), (.15, 0), (.17, .05), (.15, .14), (.08, .2), (0, .21)], ENT, n=14); m.ball(0, .22, 0, .025, BRASS, sub=1); m.tube([(.13, .08, 0), (.22, .13, 0), (.25, .2, 0)], .025, ENT, n=7, r2=.015); m.tube([(-.1, .17, 0), (-.08, .3, 0), (.08, .3, 0), (.1, .17, 0)], .012, WOOD_D, n=6)


@model()
def u_pot(m):
    m.lathe(0, 0, 0, [(0, 0), (.18, 0), (.19, .02), (.19, .2), (.21, .21), (.17, .21), (.17, .17), (0, .17)], BRASS, n=16); m.cyl(0, .17, 0, .17, .01, Mat("d8742e", .5, glow=.1), n=16)
    for s in (-1, 1): m.torus(s * .21, .15, 0, .035, .01, BRASS_D, n=8, k=4, axis="z")


@model()
def u_kitchen(m):
    # cast range with ovens, fire door, hood and hanging pans; back at z = 0
    m.box(0, .1, .36, 1.7, .78, .7, IRON.but(color="5a6a66"), bev=.02, cut=.25); m.box(0, .88, .36, 1.8, .06, .8, STEEL_D, bev=.014)
    for x in (-.8, .8): m.box(x, 0, .6, .1, .12, .1, BRASS_D, bev=.01)
    for x in (-.5, .5): m.box(x, .25, .715, .56, .5, .04, ENC if x < 0 else ENC, bev=.02); m.box(x, .66, .75, .36, .03, .04, BRASS, bev=.008); m.cyl(x, .45, .735, .07, .012, BRASS, n=14, axis="z")
    m.box(0, .3, .72, .28, .3, .03, Mat("ff8a2a", .6, glow=1.0, dirt=0, vary=.2, scale=6), bev=.0)
    for i in range(4): m.box(-.1 + i * .066, .28, .74, .02, .34, .02, IRON, bev=0)
    m.box(0, 1.75, .36, 1.75, .5, .74, BRASS, bev=.02, taper=(.35, .5), cut=.2); m.box(0, 1.68, .36, 1.8, .08, .78, BRASS_D, bev=.01); m.cyl(0, 2.24, .36, .16, .8, BRASS_D, n=12)
    m.rod((-.85, 1.62, .74), (.85, 1.62, .74), .014, STEEL, 6)
    for i, x in enumerate((-.62, -.36, .4, .66)): m.rod((x, 1.62, .74), (x, 1.42, .74), .01, STEEL, 5); m.cyl(x, 1.32, .72, .11 - .015 * (i % 2), .04, BRASS if i % 2 else STEEL, n=16, axis="z", bev=.006)


@model()
def u_pennant(m):
    # guild banner: broad red cloth on a brass bar, gold bell
    N = 12; cl = []; W = .78
    def pt(u, v): return ((u - .5) * W, 1.0 - v, .035 * S(u * 9 + v * 2) * (.25 + v))
    rows = [[pt(i / N, min(1, j / 10) * (.86 if True else 1) + (.14 * (1 - abs(i / N - .5) * 2) if j == 10 else 0)) for i in range(N + 1)] for j in range(11)]
    vs = [p for r in rows for p in r]; fs = [(j * (N + 1) + i, (j + 1) * (N + 1) + i, (j + 1) * (N + 1) + i + 1, j * (N + 1) + i + 1) for j in range(10) for i in range(N)]
    m.faces(vs, fs, Mat("c8341f", .9, vary=.1, wear=.1, dirt=.12), double=True)
    for e in (0, N): m.tube([(rows[j][e][0], rows[j][e][1], rows[j][e][2] + .006) for j in range(11)], .02, BRASS, n=6)
    m.tube([(p[0], p[1], p[2] + .006) for p in rows[10]], .02, BRASS, n=6)
    m.cyl(-.47, 1.02, 0, .034, .94, WOOD_D, n=10, axis="x"); 
    for s in (-1, 1): m.ball(s * .5, 1.02, 0, .062, BRASS, sub=2)
    for x in (-.3, -.1, .1, .3): m.torus(x, 1.015, 0, .046, .016, BRASS, n=12, k=5, axis="x")
    with m.at(0, .56, .06, s=.82): m.prism(bell_poly(), .07, BRASS.but(color="f0bc58"), bev=.02); m.ball(0, -.34, 0, .085, BRASS.but(color="f0bc58"), sub=2)


@model()
def u_cup(m):
    # league cup: two big handles, enamel bell badge, stepped green base
    G = BRASS.but(color="e6a944", rough=.28)
    m.box(0, 0, 0, .56, .13, .5, ENG, bev=.02); m.box(0, .13, 0, .46, .05, .4, BRASS_D, bev=.012); m.box(0, .035, .252, .3, .06, .015, ENC, bev=.004)
    m.lathe(0, .18, 0, [(0, 0), (.17, 0), (.18, .02), (.12, .06), (.05, .1), (.045, .15), (.075, .175), (.045, .2), (.1, .235), (.2, .31), (.27, .44), (.3, .6), (.31, .68), (.335, .7), (.335, .725), (.3, .73), (.285, .7), (.26, .5), (0, .36)], G, n=28)
    m.torus(0, .74, 0, .288, .016, BRASS, n=28, k=5)
    for s in (-1, 1): m.tube([(s * .29, .83, 0), (s * .42, .87, 0), (s * .5, .79, 0), (s * .49, .66, 0), (s * .4, .56, 0), (s * .24, .5, 0)], .034, G, n=8)
    with m.at(0, .665, .262, rx=.14): m.cyl(0, 0, 0, .125, .03, BRASS, n=22, axis="z", bev=.006); m.cyl(0, 0, .03, .1, .006, ENR, n=22, axis="z"); m.at(0, .005, .042, s=.21); m.prism(bell_poly(), .1, ENC, bev=.02); m.ball(0, -.34, 0, .09, ENC, sub=1); m.__exit__()


@model()
def u_books(m):
    for i, (c, w, h) in enumerate(((ENR, .3, .05), (ENG, .27, .045), (BLUE, .29, .055), (ENC, .24, .035))): m.box(.01 * S(i * 2), sum((.05, .045, .055, .035)[:i]), 0, w, h, .21, c, bev=.006, ry=.25 * S(i * 1.7)); 


@model()
def u_planks(m):
    # 1 m of old floor boards along x, 6 long
    for i in range(4): m.box(-.375 + i * .25, -.06, 0, .243, .06, 6, WOOD.but(color=("9c7048", "a87a50", "8f6642", "a2744a")[i], wear=.3, dirt=.3), bev=.008, cut=.5)


@model()
def u_beam(m):
    m.box(0, 0, 0, 8, .24, .22, WOOD_D, bev=.02, cut=.5)


@model()
def u_rug(m):
    m.box(0, 0, 0, 2.4, .02, 1.5, ENR.but(rough=.95), bev=.004); m.box(0, .018, 0, 2.2, .006, 1.3, CREAM.but(rough=.95), bev=0); m.box(0, .022, 0, 2.08, .006, 1.18, ENG.but(rough=.95), bev=0)


if __name__ == "__main__":
    want = sys.argv[1:]; out = {}
    for n, (fn, kw) in B.items():
        cp = os.path.join(CACHE, "ui__" + n + ".pkl")
        if n == "u_base": continue
        if want and n not in want and os.path.exists(cp): out[n] = pickle.load(open(cp, "rb")); continue
        try:
            m = Model(n, **kw); fn(m); r = m.finish(24); out[n] = r; pickle.dump(r, open(cp, "wb")); print(n, len(r["I"]) // 3)
        except Exception as e:
            import traceback; print("FAILED", n, e); traceback.print_exc(limit=-3)
    print(pack(out, os.path.join(CACHE, "ui_kit")))
