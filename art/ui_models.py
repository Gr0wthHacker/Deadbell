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


# ------------------------------------------------------------------ find emblems and rule seals (pictures find_ID, rule_ID)
# Each family has its own tile: color and outline. The object sits in front of it, about 1 unit tall, facing +Z.
GOLD = BRASS.but(color="e8ad48", rough=.28, edge="fff0b8"); SILV = STEEL.but(color="c4ced2", wear=1, rust=0, edge="ffffff"); COP = Mat("d8713a", .3, .55, vary=.08, wear=.9, edge="ffc090", dirt=.12); CRM = ENC.but(color="f8ecd0"); SOOT = Mat("38393d", .6, .2, vary=.08, wear=.7, edge="8a9092", dirt=.05); HEART = ENR.but(color="e03a2c", wear=.4, edge="ff9a80"); ZAP = Mat("ffe06a", .4, .1, glow=.55, vary=.04, wear=.3, dirt=0, edge="fffbe0"); ICE = Mat("9fe6ff", .4, .0, glow=.6, vary=.05, wear=0, dirt=0); HOT = Mat("fff2c8", .5, glow=.95, wear=0, dirt=0, vary=.03); SKIN = Mat("c98558", .7, vary=.08, wear=.2, dirt=.1, edge="eab088"); FELT = Mat("c9d3d6", .98, vary=.14, wear=.1, dirt=.08, scale=6); ROPE = Mat("d9bd84", .9, vary=.15, wear=.3, dirt=.2, scale=8)
def ring_poly(n, a, b): return [((a if i % 2 else b) * -S(PI * i / n), (a if i % 2 else b) * C(PI * i / n)) for i in range(2 * n)]
def round_sq(R, r=.2, k=4):
    o = []
    for q, (cx, cy) in enumerate(((R - r, R - r), (-R + r, R - r), (-R + r, -R + r), (R - r, -R + r))):
        for i in range(k + 1): a = PI / 2 * (q + i / k); o.append((cx + r * C(a), cy + r * S(a)))
    return o
ARCH = [(-.54, -.6), (.54, -.6)] + [(.56 * C(PI * i / 14), .06 + .56 * S(PI * i / 14)) for i in range(15)]
TILES = {"quiet": ("3f9ab4", ngon(36, .62)), "loud": ("cf4c10", ngon(8, .66, PI / 8)), "bell": ("6e4210", ARCH), "fire": ("cc3018", ring_poly(14, .655, .59)), "volt": ("5468e0", ngon(6, .67)), "grit": ("5c8436", round_sq(.57))}
def tile(m, col, poly):
    k = lambda q: [(x * q, y * q) for x, y in poly]
    m.prism(poly, .08, BRASS, bev=.018); m.prism(k(.92), .03, Mat(col, .4, .03, glow=.3, vary=.07, wear=.3, edge="f0e2b8", dirt=.06, ao=.3), z=.036, bev=.004, cut=.2); m.tube([(x * .95, y * .95, .045) for x, y in poly], .03, GOLD, n=6, closed=True)
def find(fam):
    def w(fn):
        def g(m): tile(m, *TILES[fam]); fn(m)
        g.__name__ = "f_" + fn.__name__[2:]; B[g.__name__] = (g, dict(ground=False)); return fn
    return w
FL = [(0, -.5), (.22, -.43), (.34, -.2), (.31, .04), (.2, .2), (.18, .02), (.1, .2), (.02, .5), (-.1, .3), (-.14, .1), (-.22, .24), (-.33, .0), (-.34, -.22), (-.2, -.43)]
HP = [(0, -.46), (.24, -.22), (.42, .02), (.46, .2), (.38, .37), (.22, .42), (.08, .35), (0, .23), (-.08, .35), (-.22, .42), (-.38, .37), (-.46, .2), (-.42, .02), (-.24, -.22)]
DR = [(0, .5), (-.12, .22), (-.27, -.06), (-.28, -.26), (-.16, -.43), (0, -.48), (.16, -.43), (.28, -.26), (.27, -.06), (.12, .22)]
sc = lambda P, s, sy=None: [(x * s, y * (sy or s)) for x, y in P]
def fire(m, x, y, z, s, a=FIRE, b=FIRE_Y, c=HOT):
    with m.at(x, y, z, s=s): m.prism(FL, .16, a, bev=.04); m.prism(sc(FL, .66), .2, b, y=-.13, z=.02, bev=.03); m.prism(sc(FL, .36), .24, c, y=-.25, z=.03, bev=.02)
def zap(m, x, y, z, s, rz=0, mat=ZAP):
    with m.at(x, y, z, rz=rz, s=s): m.prism(BOLT, .14, mat, bev=.035)
def heart(m, x, y, z, s, rz=0, mat=HEART):
    with m.at(x, y, z, rz=rz, s=s): m.prism(HP, .3, mat, bev=.11, seg=3); m.ball(-.22, .2, .15, .06, CRM, sub=2, s=(1, .7, .35))
def slug(m, R, L, case, tip, n=18):
    m.lathe(0, -L / 2, 0, [(0, 0), (R * 1.12, 0), (R * 1.12, L * .05), (R * .9, L * .07), (R * .9, L * .1), (R, L * .13), (R, L * .56), (R * .97, L * .58)], case, n=n); m.lathe(0, -L / 2, 0, [(R * .97, L * .575), (R * .93, L * .7), (R * .76, L * .85), (R * .46, L * .96), (0, L)], tip, n=n)
def paw(m, mat, cuff=None, bend=0.0):
    m.ball(0, 0, 0, .17, mat, sub=3, s=(1, 1.1, .5))
    for i in range(4):
        x = -.117 + i * .078; L = (.2, .25, .24, .18)[i]; limb(m, [((x, .08, 0), .046), ((x * 1.1, .16 + L * .4, bend * .3), .046), ((x * 1.15, .14 + L, bend), .04)], mat, 10); m.ball(x * 1.15, .14 + L, bend, .041, mat, sub=2)
    limb(m, [((.1, -.06, .02), .05), ((.21, .03, .05), .05), ((.26, .12, .06), .042)], mat, 10); m.ball(.26, .12, .06, .043, mat, sub=2)
    if cuff: loft(m, [((0, -.32, 0), .15, .09), ((0, -.14, 0), .125, .075)], cuff, n=16); loft(m, [((0, -.34, 0), .165, .105), ((0, -.27, 0), .165, .105)], CRM, n=16)
def boot(m, mat, trim=CRM):
    m.prism([(-.17, 0), (-.05, 0), (-.04, .025), (.03, .025), (.05, 0), (.27, 0), (.305, .03), (.3, .075), (-.17, .075)], .2, SOOT, axis="x", bev=.012)
    loft(m, [((0, .075, .055), .09, .226), ((0, .13, .05), .092, .222), ((0, .18, .02), .088, .178), ((0, .23, -.03), .084, .118), ((0, .32, -.055), .086, .1), ((0, .44, -.06), .094, .108)], mat, n=18); loft(m, [((0, .43, -.06), .112, .126), ((0, .5, -.06), .115, .13)], trim, n=18)
    m.ball(0, .11, .19, .097, GOLD, sub=3, s=(1, .78, 1.12), flat=-.03); loft(m, [((0, .3, -.056), .096, .112), ((0, .35, -.057), .097, .113)], LEATHER_D, n=18)
def bellx(m, s, mat=GOLD, n=22, ton=True):
    """bell with its mouth at y=-.3 s, crown at .3 s"""
    m.lathe(0, 0, 0, [(x * s, y * s) for x, y in ((.36, -.3), (.375, -.27), (.33, -.2), (.26, -.06), (.225, .1), (.19, .22), (.1, .295), (0, .31))], mat, n=n); m.torus(0, -.195 * s, 0, .325 * s, .02 * s, BRASS_D, n=n, k=5); m.torus(0, .12 * s, 0, .222 * s, .014 * s, BRASS_D, n=n, k=5); m.lathe(0, -.3 * s, 0, [(.36 * s, 0), (.3 * s, .03 * s), (.2 * s, .25 * s), (0, .3 * s)][::-1], SOOT, n=n)
    if ton: m.ball(0, -.33 * s, .02, .085 * s, BRASS_D, sub=2)
def swoosh(m, x, y, z, R, a0, a1, r, mat, n=12, axis="z"): m.tube([(x + R * C(a0 + (a1 - a0) * i / n), y + R * S(a0 + (a1 - a0) * i / n), z) for i in range(n + 1)], r, mat, n=6)

# ---- quiet
@find("quiet")
def f_softsoles(m):
    for x, y, rz, k in ((-.22, .05, .22, 0), (.2, -.03, -.16, 1)):
        with m.at(x, y, .2 + k * .06, rx=1.0, ry=-rz * 1.3, s=1.12):
            loft(m, [((0, -.06, 0), .15, .37), ((0, 0, 0), .155, .375)], LEATHER, n=22, p=2.1); loft(m, [((0, 0, 0), .165, .385), ((0, .07, 0), .165, .38), ((0, .1, 0), .145, .35)], FELT, n=22, p=2.1)
            m.ball(0, .06, .13, .165, FELT, sub=3, s=(1, .95, 1.42), flat=0); m.torus(0, .1, -.13, .125, .05, ENR.but(rough=.95, metal=0), n=20, k=7); m.cyl(0, .06, -.13, .12, .045, INK, n=18); m.ball(0, .235, .16, .06, ENR.but(rough=.95, metal=0), sub=2, bump=.3, bs=4)
@find("quiet")
def f_keenedge(m):
    heart(m, .2, -.2, .13, .5)
    with m.at(-.02, .03, .27, rz=.72, s=1.12):
        m.prism([(-.075, -.02), (.075, -.02), (.085, .3), (.03, .5), (-.075, .6)], .06, SILV, bev=.026); m.prism([(-.02, .02), (.015, .02), (.015, .34), (-.02, .4)], .075, STEEL_D, bev=.004)
        m.box(0, -.075, 0, .28, .06, .1, GOLD, bev=.02); m.cyl(0, -.36, 0, .05, .3, LEATHER, n=12, r2=.058); m.ball(0, -.4, 0, .07, GOLD, sub=2)
        for k in range(4): m.torus(0, -.31 + k * .065, 0, .055, .013, ROPE, n=12, k=5)
@find("quiet")
def f_longreach(m):
    with m.at(0, 0, .24, rz=-.72):
        m.cyl(0, -.62, 0, .062, .9, WOOD_L, n=12, cut=.2); m.cyl(0, -.66, 0, .08, .12, GOLD, n=12, bev=.01); m.cyl(0, .2, 0, .085, .17, GOLD, n=12, bev=.012)
        m.tube([(0, .34, 0), (0, .5, 0), (-.03, .58, 0), (-.09, .63, 0), (-.17, .65, 0), (-.25, .62, 0), (-.31, .54, 0), (-.32, .44, 0), (-.29, .35, 0)], .075, SILV, n=12, r2=.014); m.rod((0, .4, 0), (.06, .7, 0), .058, SILV, 10, r2=.004)
        for k in range(5): m.torus(0, -.2 + k * .05, 0, .066, .024, ENR.but(rough=.9), n=12, k=5)
@find("quiet")
def f_firstword(m):
    m.prism([(-.46, -.16), (-.3, -.27), (-.36, -.5), (-.1, -.31), (.3, -.31), (.46, -.18), (.5, .08), (.44, .32), (.26, .42), (-.26, .42), (-.44, .32), (-.5, .08)], .12, CRM, z=.17, bev=.035)
    with m.at(.02, .055, .31, rz=-1.05): slug(m, .125, .62, GOLD, COP)
@find("quiet")
def f_wrapped(m):
    with m.at(0, 0, .25, rz=-.78):
        m.cyl(0, -.66, 0, .1, 1.3, SOOT, n=18); m.cyl(0, .56, 0, .125, .1, STEEL_D, n=18, bev=.015); m.cyl(0, .655, 0, .075, .008, INK, n=16); m.cyl(0, -.7, 0, .15, .2, WOOD, n=16, bev=.02)
        for k in range(6):
            y = -.36 + k * .14
            with m.at(0, y, 0, rz=.28 * (1 if k % 2 else .7)): loft(m, [((0, -.065, 0), .148, .148), ((0, -.02, 0), .172, .172), ((0, .05, 0), .17, .17), ((0, .085, 0), .145, .145)], (CRM if k % 2 else ROPE).but(rough=.98, metal=0, vary=.16), n=18, p=2)
        m.torus(0, .02, 0, .18, .022, ENR.but(rough=.9), n=18, k=5); m.torus(0, .3, 0, .176, .022, ENR.but(rough=.9), n=18, k=5)
        m.tube([(.03, .02, .18), (.14, -.05, .24), (.12, -.18, .24)], .02, ENR.but(rough=.9), n=6); m.tube([(-.03, .02, .18), (-.13, -.08, .24), (-.08, -.2, .24)], .02, ENR.but(rough=.9), n=6)
@find("quiet")
def f_lightstep(m):
    with m.at(-.26, -.2, .06, rz=.3): loft_pts = [(-.09, -.2), (.09, -.2), (.1, -.08), (-.1, -.08)]; m.prism(loft_pts, .05, INK, bev=.02); m.prism([(-.09, -.04), (.09, -.04), (.13, .14), (.1, .28), (0, .33), (-.1, .28), (-.12, .14)], .05, INK, bev=.02)
    with m.at(.1, .02, .26, rz=-.5, ry=.15, s=1.15):
        for s in (-1, 1):
            pts = [(0, -.26), (s * .1, -.24), (s * .15, -.12), (s * .11, -.1), (s * .19, .02), (s * .14, .04), (s * .2, .16), (s * .14, .19), (s * .16, .3), (s * .1, .42), (0, .54)]
            with m.at(ry=-s * .3): m.prism(pts if s > 0 else pts[::-1], .045, WHITE.but(color="fbf8ee", rough=.8) if s > 0 else WHITE.but(color="dfe8ea", rough=.8), bev=.014, cut=.15)
        m.tube([(0, -.56, .0), (.01, -.3, .03), (0, .1, .04), (0, .5, .02)], .026, GOLD, n=7, r2=.008)
@find("quiet")
def f_lullaby(m):
    ph, A, D = -.12, .921, 1.465; moon = [(.5 * C(t), .5 * S(t)) for t in [ph + A + (2 * PI - 2 * A) * i / 24 for i in range(25)]]; inn = [(.261 * C(ph) + .4 * C(t), .261 * S(ph) + .4 * S(t)) for t in [ph - D + 2 * PI - (2 * PI - 2 * D) * i / 20 for i in range(1, 20)]]
    m.prism(moon + inn, .16, Mat("ffd878", .5, .05, glow=.2, vary=.06, wear=.3, dirt=.05, edge="fffae0"), z=.18, bev=.03)
    swoosh(m, -.31, .07, .27, .075, PI * 1.1, PI * 1.9, .02, INK, 8); swoosh(m, -.24, -.17, .27, .05, PI * 1.15, PI * 1.85, .017, INK, 6)
    m.lathe(-.06, .4, .2, [(.2, -.04), (.21, .0), (.14, .1), (.0, .2)], ENR.but(rough=.9), n=16) if False else None
    m.rod((.27, .4, .2), (.27, .16, .24), .014, ROPE, 6)
    with m.at(.27, -.02, .25, rz=.12, s=.62): bellx(m, 1)
    for x, y, s in ((.06, .14, .16), (.02, -.14, .11)): m.prism(star_poly(5, s * .7, s * .3), .05, CRM, x=x, y=y, z=.1, bev=.01)

# ---- loud
@find("loud")
def f_fortissimo(m):
    with m.at(-.08, -.04, .25, rz=-.95, ry=-.1):
        m.lathe(0, -.5, 0, [(0, 0), (.06, 0), (.065, .03), (.035, .08), (.032, .5), (.05, .65), (.1, .8), (.21, .94), (.33, 1.03), (.345, 1.05), (.33, 1.06), (.2, .97), (.08, .83), (0, .7)], GOLD, n=24); m.torus(0, .55, 0, .335, .018, BRASS, n=24, k=5)
        m.tube([(.0, -.3, .0), (.14, -.32, .02), (.2, -.2, .03), (.2, .0, .03), (.12, .1, .02), (0, .1, 0)], .032, GOLD, n=8)
        for k in range(3): m.cyl(.07, -.2 + k * .085, .05, .03, .1, SILV, n=10, axis="z"); m.cyl(.07, -.2 + k * .085, .15, .04, .018, CRM, n=10, axis="z")
    m.prism([(-.32, .0), (-.22, .0), (-.22, .32), (-.02, .27), (-.02, .4), (-.32, .47)], .08, CRM, x=-.12, y=.04, z=.13, bev=.015) if False else None
    for a in (.15, .75, 1.35): m.rod((.36 + .16 * C(a) * .3, .2 + .16 * S(a) * .6, .3), (.36 + .28 * C(a), .16 + .36 * S(a), .3), .024, CRM, 7)
@find("loud")
def f_bigbore(m):
    with m.at(0, 0, .27, rz=-.42):
        m.lathe(0, -.48, 0, [(0, 0), (.26, 0), (.265, .02), (.265, .055), (.235, .07), (.235, .28), (.24, .3)], GOLD, n=24); m.lathe(0, -.48, 0, [(.23, .29), (.23, .84), (.2, .9), (.12, .92), (0, .9)], ENR.but(color="b01e16"), n=24)
        for i in range(12): a = 2 * PI * i / 12; m.rod((.222 * S(a), -.16, .222 * C(a)), (.222 * S(a), .34, .222 * C(a)), .02, ENR.but(color="d23424"), 6)
        m.torus(0, .02, 0, .235, .02, CRM, n=24, k=5); m.cyl(0, .43, 0, .1, .01, INK, n=12)
        for i in range(5): a = 2 * PI * i / 5; m.ball(.1 * S(a), .42, .1 * C(a), .055, SILV, sub=2)
@find("loud")
def f_throughline(m):
    with m.at(0, 0, .26, rz=-1.0, ry=.0):
        for k, y in enumerate((-.3, .0, .3)):
            with m.at(0, y, 0, rx=0): m.cyl(0, -.03, 0, .27, .06, WOOD_L if k != 1 else CRM, n=22, bev=.012); m.torus(0, 0, 0, .27, .02, (ENR, INK, ENR)[k], n=22, k=5); m.cyl(0, .031, 0, .085, .006, INK, n=9)
        m.cyl(0, -.62, 0, .04, 1.15, SILV, n=12); m.cyl(0, .5, 0, .1, .22, SILV, n=12, r2=.002)
        for i in range(3):
            with m.at(0, -.55, 0, ry=2 * PI * i / 3 + .5): m.box(.08, -.1, 0, .14, .2, .02, ENR, bev=.006)
@find("loud")
def f_blastcap(m):
    m.prism(star_poly(11, .6, .37, .1), .06, ENR.but(color="a81c14"), z=.09, bev=.015); m.prism(star_poly(11, .47, .28, .35), .07, FIRE_Y, z=.14, bev=.02); m.prism(star_poly(9, .31, .18, .1), .07, HOT, z=.19, bev=.02)
    with m.at(0, -.03, .33, rz=-.5, ry=.2):
        m.cyl(0, -.24, 0, .095, .4, SILV, n=18, bev=.012); m.cyl(0, .16, 0, .1, .05, COP, n=18, bev=.01); m.torus(0, .02, 0, .098, .012, STEEL_D, n=18, k=5); m.torus(0, -.1, 0, .098, .012, STEEL_D, n=18, k=5); m.cyl(0, .2, 0, .06, .06, INK, n=14)
        m.tube([(-.02, .24, 0), (-.06, .36, .02), (-.2, .4, .03), (-.26, .3, .04)], .022, ENR, n=7); m.tube([(.02, .24, 0), (.05, .38, .02), (.2, .44, .02), (.3, .36, .03)], .022, ENG, n=7)
@find("loud")
def f_powder(m):
    with m.at(-.03, -.08, .28, rz=.14, rx=.2):
        m.lathe(0, -.36, 0, [(0, 0), (.24, 0), (.29, .16), (.305, .33), (.29, .5), (.24, .66), (.22, .66), (.22, .63), (0, .63)], WOOD, n=16, soft=20)
        for y, r in ((-.31, .262), (-.16, .3), (.13, .3), (.27, .262)): m.cyl(0, y - .025, 0, r, .05, SOOT, n=16)
        m.cyl(0, -.09, .292, .13, .025, CRM, n=20, axis="z"); 
        with m.at(0, -.09, .325, s=.21): m.prism(FL, .1, HEART, bev=.02)
        m.tube([(.04, .28, 0), (.06, .42, .02), (.18, .52, .04), (.3, .5, .05)], .028, ROPE, n=7)
    m.prism(star_poly(8, .19, .075), .07, HOT, x=.3, y=.42, z=.34, bev=.015); m.prism(star_poly(8, .25, .1, .3), .05, FIRE_Y, x=.3, y=.42, z=.3, bev=.015)
@find("loud")
def f_encore(m):
    CU = Mat("c4261c", .8, vary=.1, wear=.3, dirt=.1, edge="f07a5a")
    m.box(0, -.45, .13, .96, .1, .2, WOOD, bev=.015)
    for s in (-1, 1):
        for i in range(5):
            x = s * (.45 - i * .06); limb(m, [((s * (.45 - i * .1), .4, .17), .06), ((s * (.44 - i * .082), .1, .18), .055), ((s * (.45 - i * .03), -.12, .19), .042), ((s * (.455 - i * .045), -.37, .19), .058)], CU, 8)
        m.torus(s * .4, -.12, .19, .085, .022, GOLD, n=14, k=5)
    for i in range(5): m.ball(-.38 + i * .19, .4, .2, .115, CU, sub=2, s=(1, .75, .6)); m.ball(-.38 + i * .19, .315, .24, .03, GOLD, sub=1)
    m.rod((-.52, .5, .2), (.52, .5, .2), .036, GOLD, 10); [m.ball(s * .54, .5, .2, .058, GOLD, sub=2) for s in (-1, 1)]
    m.prism(star_poly(5, .29, .125), .11, GOLD, y=-.05, z=.27, bev=.04)
@find("loud")
def f_quickhands(m):
    with m.at(0, -.02, .26, rz=-.12, ry=-.35):
        m.prism([(-.15, -.4), (.13, -.4), (.15, -.1), (.14, .26), (-.14, .26), (-.13, -.1)], .2, STEEL_D.but(color="59646a"), bev=.03); m.box(0, -.46, 0, .33, .08, .24, GOLD, bev=.02)
        for y in (-.27, -.12, .03): m.box(0, y, .1, .2, .05, .02, SOOT, bev=.008)
        for x in (-.07, .07):
            with m.at(x, .33, 0): slug(m, .055, .34, GOLD, COP, 12)
    for a in (.25, PI + .25):
        swoosh(m, 0, 0, .3, .48, a, a + 1.75, .042, CRM, 12)
        e = a + 1.95
        with m.at(.48 * C(e), .48 * S(e), .3, rz=e): m.prism([(-.12, -.1), (.12, -.1), (0, .12)], .09, CRM, bev=.02)

# ---- bell
@find("bell")
def f_oiled(m):
    with m.at(-.1, -.1, .28, rz=-.16):
        m.lathe(0, -.3, 0, [(0, 0), (.27, 0), (.285, .025), (.27, .06), (.22, .2), (.1, .36), (.07, .42), (.0, .44)], ENT.but(color="2f9a8c"), n=24); m.torus(0, -.26, 0, .275, .022, GOLD, n=24, k=5); m.cyl(0, .08, 0, .085, .07, GOLD, n=16, bev=.01)
        m.tube([(0, .14, 0), (.02, .24, 0), (.06, .34, 0), (.13, .42, .0), (.22, .48, 0), (.32, .5, 0), (.4, .48, 0), (.45, .42, 0)], .048, GOLD, n=10, r2=.022); m.tube([(-.2, -.14, 0), (-.3, -.13, 0), (-.37, -.06, 0), (-.38, .04, 0), (-.33, .13, 0), (-.24, .17, 0), (-.14, .16, 0), (-.06, .1, 0)], .036, GOLD, n=8)
        with m.at(0, -.13, .255, rx=-.45, s=.2): m.prism(bell_poly(), .12, CRM, bev=.03)
    with m.at(.385, .06, .3, s=.3): m.ball(0, -.12, 0, .26, Mat("7fe0d0", .12, .1, glow=.25, dirt=0, wear=0), sub=3); m.lathe(0, 0, 0, [(.235, 0), (.12, .22), (0, .45)], Mat("7fe0d0", .12, .1, glow=.25, dirt=0, wear=0), n=14)
    with m.at(.385, -.28, .22, s=.42): bellx(m, 1)
@find("bell")
def f_longnote(m):
    with m.at(-.2, -.24, .24, rz=.35): m.ball(0, 0, 0, .19, CRM, sub=3, s=(1.25, .88, .6))
    m.box(-.005, -.22, .24, .055, .68, .08, CRM, bev=.015)
    for k, (dy, r) in enumerate(((0, .05), (-.13, .036), (-.24, .026))): m.tube([(.01 + .055 * t, .45 + dy - .011 * t * 1.9 + .075 * S(t * .85) * min(1, t / 3), .26 + .02 * k) for t in range(11 - k)], r, (CRM, GOLD, HEART)[k], n=8, r2=r * .4)
    with m.at(-.22, -.24, .36, s=.24): m.prism(bell_poly(), .1, HEART, bev=.03)
@find("bell")
def f_sharptongue(m):
    with m.at(0, .17, .26, rx=-.12, s=1.15): bellx(m, 1, ton=False); m.torus(0, .35, 0, .055, .022, BRASS, n=12, k=5, axis="z")
    m.rod((0, -.05, .28), (0, -.22, .32), .03, SOOT, 8); m.ball(0, -.32, .33, .125, SILV, sub=2)
    for i in range(12):
        a = 2 * PI * i / 8; d = Vector((C(a), S(a), .12)) if i < 8 else Vector((C(a * 2 + .7) * .55, S(a * 2 + .7) * .55, .8)); d.normalize(); p = Vector((0, -.32, .33)); m.rod(p + d * .1, p + d * .24, .042, SILV, 7, r2=.002)
@find("bell")
def f_bigbronze(m):
    for k, r in enumerate((.3, .42, .54)): 
        for s in (0, PI): swoosh(m, 0, -.08, .12, r + .04, s - .5, s + .5, .02, CRM, 9)
    m.box(0, .36, .26, .86, .13, .15, WOOD, bev=.02); [m.cyl(s * .33, .355, .26, .02, .14, SOOT, n=8) for s in (-1, 1)]; [m.box(s * .09, .33, .345, .04, .2, .02, SOOT, bev=.004) for s in (-1, 1)]
    with m.at(0, -.05, .28, s=1.28): bellx(m, 1, Mat("c27a38", .32, .55, vary=.12, wear=.9, edge="ffcf8a", dirt=.2), n=26)
    m.prism(star_poly(5, .085, .037), .04, GOLD, y=-.08, z=.62, bev=.012)
@find("bell")
def f_spare(m):
    for s, mt, z in ((1, SILV, .2), (-1, GOLD, .34)):
        with m.at(s * .17, -.12, z, rz=-s * .3, s=.84):
            with m.at(0, -.18, 0): bellx(m, .95, mt)
            m.cyl(0, .1, 0, .05, .05, BRASS, n=12, bev=.01); m.lathe(0, .14, 0, [(.035, 0), (.062, .07), (.045, .2), (.068, .3), (.05, .37), (0, .39)], WOOD if s < 0 else ENR.but(color="a02c22"), n=14)
    with m.at(0, .4, .3): m.box(0, -.12, 0, .075, .24, .07, CRM, bev=.018); m.box(0, -.037, 0, .24, .075, .07, CRM, bev=.018)
@find("bell")
def f_goodarm(m):
    SL = ENR.but(rough=.9, metal=0, color="c23a28")
    limb(m, [((-.52, -.36, .2), .13), ((-.3, -.38, .22), .15), ((-.06, -.36, .24), .14), ((.05, -.27, .25), .125)], SKIN, 14); m.ball(-.23, -.26, .24, .145, SKIN, sub=3, s=(1.3, .8, 1)); limb(m, [((.0, -.34, .25), .115), ((.09, -.2, .25), .125), ((.1, .0, .26), .1), ((.07, .12, .27), .075)], SKIN, 14); limb(m, [((-.56, -.35, .2), .16), ((-.36, -.36, .22), .175)], SL, 14); limb(m, [((-.4, -.36, .22), .19), ((-.34, -.36, .22), .19)], CRM, 14)
    m.ball(.06, .19, .28, .11, SKIN, sub=3, s=(1, .85, .9)); [m.ball(-.02 + k * .052, .2 - k * .004, .37, .036, SKIN, sub=2, s=(.9, 1.6, .9)) for k in range(4)]
    with m.at(-.1, .27, .3, rz=1.0): m.cyl(0, -.24, 0, .04, .28, WOOD_D, n=10)
    with m.at(-.27, .37, .3, rz=1.0, s=.62): bellx(m, 1)
    for r in (.5, .6): swoosh(m, .0, -.08, .16, r, .25, 1.0, .022, CRM, 8)
@find("bell")
def f_lastring(m):
    m.prism(star_poly(12, .56, .3, .1), .05, CRM, y=-.2, z=.09, bev=.012) if False else m.prism(star_poly(12, .54, .33, .1), .05, FIRE_Y, y=-.03, z=.09, bev=.012)
    with m.at(0, .04, .26, rz=.3, s=1.18):
        bellx(m, 1); m.torus(0, .35, 0, .055, .022, BRASS, n=12, k=5, axis="z")
        pts = [(.02, -.28, .385), (-.06, -.17, .335), (.04, -.09, .3), (-.03, .0, .265), (.03, .1, .245)]
        for a, b in zip(pts, pts[1:]): m.rod(a, b, .024, INK, 6)
    for x, y, a in ((-.4, -.4, .4), (.05, -.5, .0), (.42, -.3, -.7)): zap(m, x, y, .36, .24, a, HEART)

# ---- fire
@find("fire")
def f_tracers(m):
    for x, y, s in ((-.2, .12, .8), (.1, -.22, .62)):
        with m.at(x + .15, y + .12, .28 if s > .7 else .2, rz=-.95, s=s):
            slug(m, .14, .6, GOLD, COP)
            with m.at(0, -.6, 0, rz=PI): m.prism([(-.17, -.32), (.17, -.32), (.14, .0), (.06, -.08), (.0, .42), (-.07, -.02), (-.14, .06)], .14, FIRE_Y, bev=.03); m.prism([(-.09, -.32), (.09, -.32), (.05, -.05), (0, .16), (-.05, -.05)], .2, HOT, bev=.03)
@find("fire")
def f_slowburn(m):
    pts = [((.12 + .0105 * i) * C(i * .33), (.12 + .0105 * i) * S(i * .33) - .04, .15 + (i % 2) * .0) for i in range(27)]
    pts += [(pts[-1][0] + a, pts[-1][1] + b, .2 + c) for a, b, c in ((.12, .1, .03), (.2, .28, .06), (.13, .44, .08))]
    m.tube(pts, .05, ROPE, n=9)
    for i in range(1, 29, 2): m.torus(*pts[i], .035, .024, WOOD_D, n=8, k=4, axis="z") if False else None
    e = pts[-1]; m.ball(e[0], e[1], e[2], .075, FIRE, sub=2); m.prism(star_poly(8, .22, .09), .06, FIRE_Y, x=e[0] - .02, y=e[1] + .03, z=e[2] + .02, bev=.015); m.prism(star_poly(8, .14, .06, .3), .07, HOT, x=e[0] - .02, y=e[1] + .03, z=e[2] + .05, bev=.015)
    m.cyl(0, -.04, .11, .09, .16, ENR.but(color="7a1812"), n=18, axis="z", bev=.015)
@find("fire")
def f_whitehot(m):
    fire(m, 0, .1, .22, .92, FIRE_Y, Mat("fff6dc", .5, glow=1, wear=0, dirt=0, vary=0), Mat("d8f4ff", .5, glow=1, wear=0, dirt=0, vary=0))
    m.lathe(0, -.52, .24, [(0, 0), (.16, 0), (.17, .04), (.09, .07), (.09, .1), (.26, .17), (.37, .29), (.38, .32), (.34, .32), (.2, .2), (0, .18)], SOOT, n=22); m.torus(0, -.2, .24, .365, .026, GOLD, n=22, k=5)
@find("fire")
def f_popping(m):
    m.prism(star_poly(12, .57, .38, .1), .05, FIRE_Y, z=.09, bev=.012); fire(m, -.26, .27, .16, .48); fire(m, .27, .25, .16, .5); fire(m, 0, .36, .14, .5)
    BN = Mat("f4ead0", .7, vary=.08, wear=.2, dirt=.15); m.ball(0, .03, .24, .29, BN, sub=3, s=(1, .92, .85)); m.box(0, -.35, .27, .29, .2, .26, BN, bev=.05, taper=(1.15, 1))
    for s in (-1, 1): m.ball(s * .115, .0, .455, .082, INK, sub=2, s=(1, 1.1, .5)); m.ball(s * .115, .0, .49, .035, HOT, sub=2, s=(1, 1, .6))
    m.prism([(-.035, -.13), (.035, -.13), (0, -.05)], .04, INK, z=.475, bev=0)
    for k in range(4): m.box(-.09 + k * .06, -.34, .405, .013, .11, .02, INK, bev=0)
@find("fire")
def f_asbestos(m):
    global OIL, OIL_D, LEATHER
    fire(m, -.3, -.08, .12, .85); fire(m, .3, -.08, .12, .85); keep = (OIL, OIL_D, LEATHER)
    OIL = Mat("d2dade", .34, .35, vary=.18, wear=.5, dirt=.15, edge="ffffff", scale=4); OIL_D = OIL.but(color="a8b4ba"); LEATHER = SOOT
    with m.at(0, -.46, .3, ry=.15, s=.9): u_coat(m)
    OIL, OIL_D, LEATHER = keep
@find("fire")
def f_firewatch(m):
    T = lambda R, r=.12: [(p[0] + r * C(a), p[1] + r * S(a)) for q, p in enumerate(((0, R - .06), (-R * .87, -R * .5), (R * .87, -R * .5))) for a in [PI * (.17 + q * .667 + i / 5 * .667) for i in range(6)]]
    m.prism(T(.48, .13), .08, SOOT, y=-.06, z=.12, bev=.02); m.prism(T(.42, .1), .06, HAZ_Y.but(color="ffc62e", rust=0), y=-.06, z=.17, bev=.015)
    with m.at(0, -.07, .22, s=.58): m.prism(FL, .1, SOOT, bev=.03); m.prism(sc(FL, .5), .13, HEART, y=-.19, z=.01, bev=.03)
@find("fire")
def f_spares(m):
    DN = Mat("3f6b94", .95, vary=.14, wear=.5, edge="9cc0dc", dirt=.12, scale=5)
    with m.at(-.16, .2, .2, rz=.2): m.lathe(0, -.35, 0, [(0, 0), (.12, 0), (.125, .02), (.125, .36), (.045, .5), (.045, .6), (.055, .63), (0, .63)], Mat("6fae4c", .2, .05, glow=.12, dirt=.1, wear=.2, edge="d0f0a0"), n=16)
    with m.at(-.22, .52, .2, rz=.2, s=.28): m.prism(FL, .2, FIRE_Y, bev=.04)
    with m.at(.17, .16, .2, rz=-.16): m.cyl(0, -.3, 0, .135, .52, CRM, n=18, bev=.02); m.cyl(0, .06, 0, .138, .09, ENR, n=18); m.cyl(0, .22, 0, .1, .04, GOLD, n=16, bev=.01); m.torus(.0, .3, 0, .05, .016, SILV, n=12, k=5, axis="z")
    m.prism([(-.42, .06), (-.4, -.32), (-.0, -.52), (.4, -.32), (.42, .06)], .16, DN, z=.33, bev=.045); m.prism([(-.45, .0), (.45, .0), (.45, .13), (-.45, .13)], .2, DN.but(color="5583ac"), z=.34, bev=.03)
    P = [(-.35, -.03), (-.34, -.28), (0, -.45), (.34, -.28), (.35, -.03)]
    for a, b in zip(P, P[1:]):
        k = max(2, round(math.dist(a, b) / .07))
        for i in range(k): u, v = (i + .2) / k, (i + .75) / k; m.rod((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, .413), (a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v, .413), .01, FIRE_Y.but(glow=.1), 5)
    m.cyl(0, .065, .435, .042, .025, GOLD, n=14, axis="z", bev=.008)

# ---- volt
@find("volt")
def f_copper(m):
    with m.at(0, 0, .27, rz=-.5):
        slug(m, .19, .95, COP, COP.but(color="f09058"), 24)
        for k in range(5): m.torus(0, -.3 + k * .075, 0, .2, .025, GOLD, n=22, k=6)
    zap(m, -.36, .2, .3, .46, .35); zap(m, .38, -.18, .34, .5, -.1)
@find("volt")
def f_static(m):
    with m.at(.06, -.12, .28, ry=1.25, rz=0, s=1.22):
        with m.at(rx=-.38): boot(m, LEATHER.but(color="a8482e"))
    for x, y, s, a in ((-.36, -.3, .56, .5), (-.02, -.42, .5, 1.15)): zap(m, x, y, .34, s, a)
@find("volt")
def f_grounded(m):
    for s, mt in ((-1, SOOT), (1, HEART.but(rough=.6))):
        m.tube([(s * .5, -.42, .16), (s * .44, -.18, .2), (s * .36, .0, .25), (s * .24, .08, .28)], .085, mt, n=14); 
        for k in range(7): a = 2 * PI * k / 7; m.tube([(s * .24, .08 + .035 * S(a), .28 + .035 * C(a)), (s * .17, .1 + .06 * S(a), .28 + .06 * C(a)), (s * .1, .11 + .12 * S(a), .28 + .1 * C(a))], .017, COP, n=6, r2=.008)
    m.prism(star_poly(9, .22, .08, .2), .06, ICE, y=.12, z=.24, bev=.015); m.prism(star_poly(7, .13, .055), .08, HOT, y=.12, z=.27, bev=.015)
    zap(m, 0, .43, .27, .36, .1); zap(m, 0, -.24, .3, .44, -.15)
@find("volt")
def f_seize(m):
    for s in (-1, 1):
        with m.at(s * .27, .12 * s * -1, .26, rz=s * .3): m.torus(0, 0, 0, .19, .05, SILV, n=22, k=8, axis="z"); m.box(-s * .19, -.09, 0, .11, .18, .14, STEEL_D, bev=.02); m.cyl(-s * .19, .02, .07, .022, .012, INK, n=10, axis="z"); m.torus(0, 0, .0, .19, .055, STEEL_D, n=6, k=6, axis="z") if False else None
    for k in range(3): m.torus(-.07 + k * .07, .03 - k * .03, .27, .045, .017, SILV, n=10, k=5, axis="z" if k % 2 else "y")
    zap(m, .0, .02, .4, .86, .05)
@find("volt")
def f_forked(m):
    E = lambda P, w, z: m.prism(P, w, ZAP, z=z, bev=.03)
    E([(-.08, .56), (-.2, .1), (-.02, .14), (-.12, -.1), (.08, -.04), (.05, .1), (.16, .16), (.02, .26), (.16, .56)], .14, .24)
    for P, z in (([(-.12, -.06), (-.02, .04), (-.2, -.16), (-.12, -.2), (-.42, -.5), (-.33, -.24), (-.4, -.18)], .24), ([(-.04, -.08), (.08, -.06), (.05, -.24), (.12, -.24), (.0, -.6), (-.05, -.28), (-.1, -.26)], .26), ([(.04, .06), (.14, .08), (.27, -.1), (.34, -.04), (.48, -.4), (.24, -.22), (.18, -.26)], .22)): E(P, .12, z)
    for x, y in ((-.43, -.5), (.0, -.6), (.49, -.42)): m.ball(x, y, .26, .07, ICE, sub=2)
@find("volt")
def f_overclock(m):
    m.cyl(0, -.04, .08, .46, .14, GOLD, n=34, axis="z", bev=.025); m.cyl(0, -.04, .215, .4, .012, CRM, n=34, axis="z"); m.torus(0, -.04, .22, .42, .028, GOLD, n=34, k=6, axis="z")
    for i in range(9):
        a = PI * (1.2 - 1.4 * i / 8); col = HEART if i > 5 else (HAZ_Y if i > 3 else ENT)
        with m.at(.31 * C(a), -.04 + .31 * S(a), .24, rz=a - PI / 2): m.box(0, -.06, 0, .07, .12, .02, col, bev=.006)
    with m.at(0, -.04, .27, rz=-.95): m.prism([(-.045, -.1), (.045, -.1), (.012, .33), (-.012, .33)], .03, HEART, bev=.008)
    m.cyl(0, -.04, .24, .07, .06, SOOT, n=16, axis="z", bev=.012); m.cyl(0, .41, .15, .07, .1, GOLD, n=14, bev=.012); zap(m, 0, -.27, .27, .28)
@find("volt")
def f_gather(m):
    GL = Mat("8fd8f0", .12, .05, glow=.35, dirt=0, wear=.1, vary=.05, edge="ffffff")
    m.lathe(0, -.46, .26, [(0, 0), (.25, 0), (.28, .03), (.285, .06)], GOLD, n=24); m.lathe(0, -.4, .26, [(.262, 0), (.275, .04), (.275, .5), (.2, .6), (.17, .62)], Mat("3a7fd0", .12, .05, glow=.3, dirt=0, wear=.1, vary=.1, edge="d8f4ff"), n=24)
    m.cyl(0, .2, .26, .2, .1, GOLD, n=20, bev=.015); m.cyl(0, .3, .26, .03, .1, GOLD, n=10); m.ball(0, .45, .26, .09, GOLD, sub=3)
    zap(m, 0, -.12, .55, .56, .08); [m.torus(0, y, .26, .283, .018, GOLD, n=24, k=5) for y in (-.36, .09)]
    for s in (-1, 1): swoosh(m, s * .16, .45, .3, .16, (0 if s > 0 else PI) - .9, (0 if s > 0 else PI) + .9, .016, ICE, 7)

# ---- grit
@find("grit")
def f_thickcoat(m):
    Q = Mat("a8472e", .92, vary=.12, wear=.4, dirt=.15, edge="dd8a62", scale=4)
    with m.at(0, -.5, .25, s=1.05):
        for k in range(5): y = .02 + k * .15; w = (.36, .35, .34, .35, .33)[k]; loft(m, [((0, y, 0), w * .94, .17), ((0, y + .04, 0), w * 1.03, .205), ((0, y + .11, 0), w * 1.03, .205), ((0, y + .15, 0), w * .94, .17)], Q, n=20)
        for s in (-1, 1): m.ball(s * .33, .7, 0, .14, Q, sub=3, s=(1, 1, .95)); m.ball(s * .4, .57, .02, .125, Q, sub=3); m.ball(s * .43, .44, .04, .115, Q, sub=3); m.torus(s * .435, .345, .05, .08, .045, FLEECE, n=12, k=6)
        for i in range(15): a = -2.6 + 5.2 * i / 14; m.ball(.2 * S(a), .82 - .04 * C(a), .13 * C(a) + .02, .092, FLEECE, sub=2, bump=.22, bs=3)
        m.ball(0, .8, 0, .13, INK, sub=2, s=(1, .5, .8)); m.box(0, .02, .205, .03, .72, .02, GOLD, bev=.006)
    heart(m, .17, -.12, .47, .34, -.1)
@find("grit")
def f_rooted(m):
    BK = BARK.but(color="8a6242", edge="c09468", wear=.5); m.lathe(0, -.12, .26, [(.27, -.12), (.215, .0), (.19, .15), (.2, .36), (.18, .37), (0, .37)], BK, n=14); m.cyl(0, .245, .26, .185, .018, WOOD_L, n=16); [m.torus(0, .266, .26, r, .009, WOOD, n=18, k=4) for r in (.06, .115, .165)]
    for x, y, z in ((-.52, -.36, .2), (-.3, -.54, .3), (.0, -.58, .4), (.3, -.54, .32), (.53, -.34, .2), (-.42, -.18, .14), (.44, -.16, .14)): m.tube([(x * .2, -.08, .26 + (z - .26) * .3), (x * .5, -.2, .26 + (z - .2) * .6), (x * .8, y * .75, z), (x, y, z)], .085, BK, n=9, r2=.015)
    m.tube([(.06, .25, .28), (.08, .36, .3), (.06, .46, .3)], .02, LEAF, n=6)
    for s in (-1, 1):
        with m.at(.06, .44, .3, rz=-s * .95): m.prism([(0, 0), (.075, .09), (.06, .2), (0, .27), (-.06, .2), (-.075, .09)], .035, Mat("a4dc4c", .7, vary=.1, wear=.2, dirt=0, edge="e8ffa0"), bev=.01)
    with m.at(0, .06, .475, s=.36): m.prism([(0, -.5), (.32, -.22), (.4, .1), (.38, .4), (0, .5), (-.38, .4), (-.4, .1), (-.32, -.22)], .12, GOLD, bev=.03); m.prism([(0, -.38), (.24, -.16), (.3, .1), (.28, .31), (0, .39), (-.28, .31), (-.3, .1), (-.24, -.16)], .16, ENR, bev=.02)
@find("grit")
def f_secondwind(m):
    for s in (-1, 1):
        for k, (L, a) in enumerate(((.52, .62), (.47, .28), (.4, -.06), (.3, -.4))):
            with m.at(s * .1, .02 - k * .03, .17 + k * .03, rz=s * (a - PI / 2)): m.prism([(-.075, .05), (.075, .05), (.085, L * .7), (.04, L), (-.04, L), (-.085, L * .7)], .05, WHITE.but(color="fdfaf0" if k % 2 == 0 else "dfe9ea", rough=.7), bev=.016)
    heart(m, 0, -.06, .36, .68); 
    with m.at(0, -.05, .53, rz=.4): m.box(0, -.045, 0, .24, .09, .035, ROPE.but(color="f0d2a0"), bev=.012); m.box(0, -.03, .018, .08, .06, .01, CRM, bev=.003)
@find("grit")
def f_scartissue(m):
    SH = [(0, -.55), (.3, -.32), (.42, -.02), (.42, .4), (.2, .46), (0, .52), (-.2, .46), (-.42, .4), (-.42, -.02), (-.3, -.32)]
    m.prism(SH, .1, SILV, z=.16, bev=.03); m.prism(sc(SH, .85), .1, LEATHER.but(color="b4683c"), z=.2, bev=.035, cut=.18)
    with m.at(0, .0, .27, rz=-.62):
        m.prism([(-.02, -.36), (.03, -.2), (.045, .0), (.03, .22), (-.01, .38), (-.04, .2), (-.05, 0), (-.035, -.2)], .05, HEART.but(color="8c1f18"), bev=.01)
        for k in range(5): y = -.24 + k * .12; m.tube([(-.13, y - .02, -.01), (-.1, y - .01, .035), (.0, y, .05), (.1, y + .01, .035), (.13, y + .02, -.01)], .021, CRM, n=6)
    for x, y in ((-.31, .33), (.31, .33), (0, -.42)): m.cyl(x, y, .23, .035, .035, GOLD, n=12, axis="z", bev=.01)
@find("grit")
def f_restless(m):
    m.tube([(.17 * C(a * .62) - .02, -.52 + a * .0082, .26 + .15 * S(a * .62)) for a in range(56)], .032, SILV, n=7); m.cyl(-.02, -.56, .26, .22, .05, GOLD, n=18, bev=.012); m.cyl(-.02, -.07, .26, .2, .035, GOLD, n=18, bev=.01)
    with m.at(-.06, -.04, .27, ry=1.05, s=1.12): boot(m, LEATHER.but(color="c06a34"), ENT.but(rough=.9, metal=0))
    for y, L in ((.36, .2), (.24, .26), (.12, .18)): m.rod((-.26, y, .2), (-.26 - L, y - .02, .2), .024, CRM, 7, r2=.006)
@find("grit")
def f_cornered(m):
    G = ENR.but(color="d42c20", rough=.3, wear=.35, edge="ff9a80")
    m.prism(star_poly(10, .57, .4, .1), .05, HAZ_Y.but(color="ffd04a", rust=0), z=.09, bev=.012)
    with m.at(.02, .04, .3, rz=.32, ry=-.25):
        m.ball(.02, .12, .0, .27, G, sub=3, s=(1.02, .95, .8)); m.ball(.03, -.06, 0, .22, G, sub=3, s=(1, 1, .8)); m.ball(-.22, .02, .12, .115, G, sub=3, s=(.8, 1.35, .85)); m.tube([(.24, .05, .1), (.1, .0, .225), (-.06, .01, .235)], .012, SOOT, n=6)
        loft(m, [((.03, -.44, 0), .19, .15), ((.03, -.22, 0), .165, .135)], CRM, n=18); loft(m, [((.03, -.39, 0), .2, .16), ((.03, -.33, 0), .197, .158)], ENG, n=18)
@find("grit")
def f_applause(m):
    for s, mt in ((-1, SKIN.but(color="8a5434", edge="c48a60")), (1, SKIN.but(color="e0a070", edge="ffd0a0"))):
        with m.at(s * .15, -.1, .26 + (s < 0) * .08, rz=-s * .02 + (.42 if s < 0 else -.42) * -1, ry=-s * .75, s=(1.15 * (1 if s < 0 else -1), 1.15, 1.15)): paw(m, mt, ENT if s < 0 else ENR)
    for a in (.0, .5, -.5): m.rod((.34 * S(a), .3 + .12 * C(a), .3), (.52 * S(a), .3 + .28 * C(a), .3), .028, GOLD, 8, r2=.018)

# ---- zone rules: round enamel seals with a scalloped brass edge
def rule(col):
    def w(fn):
        def g(m):
            m.prism(ring_poly(16, .66, .61), .09, BRASS, bev=.02); m.cyl(0, 0, .03, .54, .03, Mat(col, .4, .03, glow=.28, vary=.07, wear=.2, edge="f0e2b8", dirt=.06, ao=.3), n=36, axis="z"); m.torus(0, 0, .055, .545, .035, GOLD, n=36, k=6, axis="z"); fn(m)
        g.__name__ = fn.__name__; B[g.__name__] = (g, dict(ground=False)); return fn
    return w
def slash(m, mat=HEART): m.rod((-.4, .4, .3), (.4, -.4, .3), .05, mat, 8)
@rule("26304e")
def r_blackout(m):
    m.ball(0, .1, .18, .25, Mat("8fa0b8", .2, .1, vary=.05, wear=.2, dirt=.1, edge="e8f0ff"), sub=3, s=(1, 1, .6)); m.prism([(-.13, -.2), (.13, -.2), (.2, -.02), (-.2, -.02)], .22, Mat("8fa0b8", .2, .1, vary=.05, wear=.2, dirt=.1), z=.17, bev=.04)
    for k in range(3): m.cyl(0, -.27 - k * .06, .17, .12 - k * .015, .05, GOLD, n=14, bev=.01)
    m.tube([(-.07, -.1, .3), (-.09, .06, .33), (-.03, .0, .34), (.03, .08, .34), (.08, .0, .33), (.07, -.1, .3)], .016, SOOT, n=6); slash(m)
@rule("2f6fa8")
def r_downpour(m):
    CL = Mat("eef4f6", .7, vary=.06, wear=.2, dirt=.1)
    for x, y, r in ((-.22, .1, .16), (0, .2, .21), (.21, .11, .17), (0, .08, .17)): m.ball(x, y, .16, r, CL, sub=3, s=(1, 1, .65))
    m.prism([(-.32, -.04), (.33, -.04), (.33, .1), (-.32, .1)], .2, CL, z=.16, bev=.05)
    for x, y in ((-.22, -.22), (0, -.3), (.22, -.22)):
        with m.at(x, y, .16, rz=-.25, s=.3): m.prism(DR, .4, ICE.but(color="7fd8ff"), bev=.08)
@rule("7fb4cc")
def r_whiteout(m):
    for i in range(6):
        a = PI * i / 3; d = lambda q, b=0: (q * S(a + b), q * C(a + b), .14); m.rod((0, 0, .14), d(.42), .042, WHITE.but(color="ffffff", wear=0, dirt=0), 8)
        for s in (-1, 1): m.rod(d(.22), (d(.22)[0] + .15 * S(a + s * .85), d(.22)[1] + .15 * C(a + s * .85), .14), .034, WHITE.but(color="ffffff", wear=0, dirt=0), 8)
    m.prism(ngon(6, .1), .1, GOLD, z=.17, bev=.02)
@rule("5f8534")
def r_spores(m):
    m.lathe(0, -.4, .18, [(0, 0), (.13, 0), (.1, .12), (.085, .3), (.1, .4), (0, .4)], CRM, n=16); m.ball(0, -.02, .18, .33, Mat("9a4aa8", .5, .05, vary=.08, wear=.3, dirt=.1, edge="e0a0ea"), sub=3, s=(1, .95, .7), flat=-.03)
    for x, y, z, r in ((-.16, .1, .36, .065), (.05, .18, .37, .08), (.2, .06, .33, .055), (-.02, .03, .42, .045)): m.ball(x, y, z, r, CRM, sub=2, s=(1, 1, .5))
    for x, y, r in ((-.38, -.12, .045), (.36, -.16, .06), (-.3, -.29, .055), (.27, -.33, .04), (-.36, .24, .04), (.37, .22, .045)): m.ball(x, y, .16, r, Mat("d4ff70", .5, glow=.6, dirt=0, wear=0), sub=2)
@rule("b8791c")
def r_thinwalls(m):
    BR = BRICK.but(color="c25a3e", edge="f0a07c")
    for j in range(4):
        for i in range(-1, 2):
            x = -.17 + i * .19 + (j % 2) * .095
            if -.42 < x < .12: m.box(x, -.3 + j * .15, .14, .175, .13, .16, BR, bev=.015)
    for k in range(3): swoosh(m, .06, .0, .2, .14 + k * .12, -.75, .75, .034, CRM, 10)
@rule("b5301c")
def r_restless(m):
    with m.at(0, .0, .2, rz=.38, s=.95): bellx(m, 1); m.torus(0, .35, 0, .05, .02, BRASS, n=12, k=5, axis="z")
    for s, a in ((1, .1), (-1, PI - .1)):
        for r in (.36, .46): swoosh(m, 0, .02, .16, r, a - .42, a + .42, .024, CRM, 8)
@rule("6c7f88")
def r_fog(m):
    m.prism([(-.4, .1), (-.2, -.06), (0, -.1), (.2, -.06), (.4, .1), (.2, .28), (0, .33), (-.2, .28)], .1, CRM, z=.11, bev=.03); m.cyl(0, .11, .15, .135, .03, ENT, n=20, axis="z"); m.cyl(0, .11, .18, .065, .02, INK, n=14, axis="z"); m.ball(-.05, .17, .2, .03, WHITE, sub=1)
    for y, x0, x1, r in ((.0, -.42, .2, .055), (-.15, -.3, .42, .06), (-.3, -.33, .24, .052)): m.tube([(x0 + (x1 - x0) * i / 12, y + .025 * S(i * 1.05), .24) for i in range(13)], r, WHITE.but(color="d8e4e8"), n=9); m.ball(x0, y, .24, r, WHITE.but(color="d8e4e8"), sub=2); m.ball(x1, y, .24, r, WHITE.but(color="d8e4e8"), sub=2)
@rule("c8641c")
def r_runners(m):
    K = CRM; z = .18; m.ball(.15, .3, z, .1, K, sub=3)
    for pts, r in (([(.08, .18), (-.04, -.06)], .085), ([(-.04, -.06), (.14, -.12), (.1, -.36), (.2, -.38)], .055), ([(-.04, -.08), (-.12, -.26), (-.34, -.22), (-.36, -.14)], .055), ([(.08, .16), (.24, .06), (.36, .16)], .045), ([(.05, .17), (-.14, .14), (-.18, -.02)], .045)): limb(m, [((x, y, z), r) for x, y in pts], K, 10); [m.ball(x, y, z, r, K, sub=2) for x, y in pts]
    for y, x in ((.24, -.2), (.06, -.26), (-.06, -.22)): m.rod((x, y, .14), (x - .17, y, .14), .022, SOOT, 6)
@rule("3f7a5c")
def r_scarce(m):
    m.box(0, -.25, .14, .5, .5, .14, CRM, bev=.05)
    for w, h in ((.36, .13), (.13, .36)): m.box(0, -h / 2, .22, w, h, .05, ENT.but(color="2f9a8c"), bev=.012)
    slash(m)
@rule("7a2c3c")
def r_lasttram(m):
    with m.at(-.06, -.03, .03, s=1.32):
        m.box(0, -.3, .15, .46, .52, .16, ENG.but(color="2f8a6c"), bev=.05); m.box(0, .2, .15, .4, .07, .16, CRM, bev=.02); m.box(0, -.03, .235, .36, .2, .02, LIT_W.but(glow=.7), bev=.01); m.box(0, -.03, .245, .025, .2, .02, SOOT, bev=0)
        m.cyl(0, -.15, .23, .055, .03, LIT_W, n=14, axis="z"); m.box(0, -.35, .18, .5, .07, .2, GOLD, bev=.02); m.tube([(-.13, .27, .15), (0, .38, .15), (.13, .27, .15)], .016, SOOT, n=6)
    with m.at(.3, .27, .36, s=1.15): m.cyl(0, 0, 0, .17, .05, GOLD, n=22, axis="z", bev=.015); m.cyl(0, 0, .05, .135, .01, CRM, n=22, axis="z"); m.rod((0, 0, .07), (0, .1, .07), .017, INK, 6); m.rod((0, 0, .07), (.07, -.02, .07), .017, HEART, 6)

# ---- store bells
@model(ground=False)
def u_ship(m):
    with m.at(0, -.05, 0, s=1.3): bellx(m, 1, GOLD, n=28); m.torus(0, .36, 0, .06, .026, BRASS, n=14, k=6, axis="z"); m.torus(0, -.06, 0, .272, .028, BLUE.but(color="3f86c0", rust=0), n=28, k=6)
    m.tube([(0, -.46, .04), (.0, -.54, .06), (.02, -.6, .06)], .04, ROPE, n=8); m.ball(.02, -.64, .06, .07, ROPE, sub=2); m.torus(0, -.54, .055, .042, .018, BLUE.but(color="3f86c0", rust=0), n=10, k=5)
    m.box(0, .5, -.02, .5, .1, .16, WOOD, bev=.025); m.tube([(-.05, .4, 0), (-.04, .5, .08), (.04, .5, .08), (.05, .4, 0)], .022, BRASS, n=7)
@model(ground=False)
def u_glass(m):
    GL = Mat("7cc4dc", .06, .1, glow=.16, vary=.12, wear=1, dirt=0, edge="f4ffff", ao=.6)
    with m.at(0, -.12, 0, s=1.2): bellx(m, 1, GL, n=26, ton=False); m.torus(0, -.29, 0, .365, .022, WHITE.but(color="ffffff"), n=26, k=5); m.ball(0, -.36, .02, .08, GOLD, sub=3)
    m.lathe(0, .25, 0, [(.04, 0), (.075, .06), (.05, .13), (.07, .22), (.09, .33), (.06, .41), (0, .43)], GL, n=16); m.torus(0, .27, 0, .06, .022, GOLD, n=14, k=5)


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
