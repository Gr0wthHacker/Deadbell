"""The corner of the platform where people live: the fire, what they sit and sleep on, washing, wood, small belongings."""
import math

import bmesh
from mathutils import Matrix, Vector, noise

from kit import model
from kit_mats import *  # noqa: F401,F403
from meshlib import Mat, PI

HIDE = Mat("8a5238", .5, vary=.2, scale=3, wear=.8, edge="c48a5e", dirt=.3)
HIDE_D = HIDE.but(color="6f3f2c", edge=None)
WOOL_R = Mat("a8483a", .97, vary=.14, wear=.15, dirt=.2)
WOOL_O = Mat("c98645", .97, vary=.12, wear=.15, dirt=.2)
WOOL_T = Mat("4c7a74", .97, vary=.14, wear=.15, dirt=.2)
WOOL_C = Mat("d9c9a4", .97, vary=.1, wear=.15, dirt=.25)
WOOL_B = Mat("4d6480", .97, vary=.12, wear=.15, dirt=.2)
WOOL_G = Mat("7c8a5c", .97, vary=.12, wear=.15, dirt=.2)
SOOT = Mat("3b3a3a", .6, .35, vary=.2, wear=.5, edge="7d7a76", dirt=.1)
CHAR = Mat("33291f", .95, vary=.4, scale=6, wear=.5, edge="7a5a3c", dirt=0)
ASH = Mat("9a948b", .98, vary=.25, scale=7, wear=0, dirt=0)
COAL = Mat("ff6a1e", .8, glow=.95, vary=.35, scale=9, wear=0, dirt=0)
SLATE = Mat("8a857c", .92, vary=.2, scale=3, wear=.55, streak=.15, dirt=.5)
ENAM = Mat("dfe2d8", .3, .05, vary=.04, wear=.5, edge="50545a", dirt=.2)
ENAM_B = Mat("3f6480", .32, .05, vary=.06, wear=.6, edge="b8c4c8", dirt=.2)
WAX = Mat("efe0bb", .6, vary=.05, wear=0, dirt=.1)
FLAME = Mat("ffd27a", .5, glow=1, wear=0, dirt=0)
BREAD = Mat("b9793c", .85, vary=.25, scale=9, wear=.3, edge="e2b878", dirt=0)
PINE_W = Mat("b98d58", .8, vary=.18, scale=3, wear=.5, streak=.2)
SPLIT = Mat("c8995f", .85, vary=.22, scale=5, wear=.2, streak=.3, dirt=.15)


def fold(m, f, nu, nv, mat, t=.02, u0=0, u1=1, v0=0, v1=1, soft=70):
    """A piece of cloth with two sides and an edge. f(u, v) is the outer side, t how thick it is"""
    bm = bmesh.new()

    def P(u, v):
        return Vector(f(u, v))

    A, B = [], []
    for i in range(nu + 1):
        u = u0 + (u1 - u0) * i / nu
        ra, rb = [], []
        for j in range(nv + 1):
            v = v0 + (v1 - v0) * j / nv
            e = .004
            n = (P(u + e, v) - P(u - e, v)).cross(P(u, v + e) - P(u, v - e))
            n = n.normalized() if n.length > 1e-9 else Vector((0, 1, 0))
            p = P(u, v)
            ra.append(bm.verts.new(p))
            rb.append(bm.verts.new(p - n * t))
        A.append(ra)
        B.append(rb)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((A[i][j], A[i + 1][j], A[i + 1][j + 1], A[i][j + 1]))
            bm.faces.new((B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j]))
    for i in range(nu):
        bm.faces.new((A[i][0], B[i][0], B[i + 1][0], A[i + 1][0]))
        bm.faces.new((A[i][nv], A[i + 1][nv], B[i + 1][nv], B[i][nv]))
    for j in range(nv):
        bm.faces.new((A[0][j], A[0][j + 1], B[0][j + 1], B[0][j]))
        bm.faces.new((A[nu][j], B[nu][j], B[nu][j + 1], A[nu][j + 1]))
    m._bevel(bm, 0)
    m.add(bm, mat, None, soft)


def sheet(m, f, nu, nv, mat, u0=0, u1=1, v0=0, v1=1, soft=70, back=False):
    """One side only, for cloth lying on something. back turns it over"""
    m.faces([f(u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv) for i in range(nu + 1) for j in range(nv + 1)],
            [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1)[::-1 if back else 1] for i in range(nu) for j in range(nv)], mat, soft=soft)


def pad(m, x, y, z, w, h, d, mat, cuts=3, p=4.5, sag=0.0, ry=0, rx=0, rz=0, bump=.03, soft=80):
    """A stuffed cushion: a soft-cornered block, y its middle, sunk by sag where people sit"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    o = m.rng.random() * 40
    for v in bm.verts:
        c = v.co
        k = (abs(c.x) ** p + abs(c.y) ** p + abs(c.z) ** p) ** (-1 / p)
        q = c * k
        n = 1 + bump * noise.noise(q * 1.7 + Vector((o, -o, o)))
        yy = q.y * h / 2 * n
        if q.y > 0:
            yy -= sag * max(0, 1 - q.x * q.x) * max(0, 1 - q.z * q.z)
        v.co = Vector((q.x * w / 2 * n, yy, q.z * d / 2 * n))
    m._bevel(bm, 0)
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X") @ Matrix.Rotation(rz, 4, "Z")
    m.add(bm, mat, M, soft)


def rock(m, x, y, z, w, h, d, mat, ry=0, cuts=2):
    """a rough field stone, flat enough to stay where it is put"""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=cuts, radius=1)
    o = m.rng.random() * 90
    for v in bm.verts:
        q = v.co.copy()
        k = (abs(q.x) ** 3.4 + abs(q.y) ** 3.4 + abs(q.z) ** 3.4) ** (-1 / 3.4)
        k *= 1 + .26 * noise.noise(q * 1.3 + Vector((o, o, 0)))
        q *= k
        v.co = Vector((q.x * w / 2, max(-.42, q.y) * h / 2, q.z * d / 2))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(v.co.y for v in f.verts) < -.2 * h], context="FACES")  # what the ground hides
    m._bevel(bm, 0)
    m.add(bm, mat, Matrix.Translation((x, y + h * .21, z)) @ Matrix.Rotation(ry, 4, "Y"), 100)


def candle(m, x, y, z, h=.07, r=.018, jar=None):
    m.lathe(x, y, z, [(0, 0), (r, 0), (r, h), (r * .5, h - .006), (0, h - .004)], WAX, n=7)
    m.lathe(x, y + h, z, [(0, 0), (.009, .012), (0, .038)], FLAME, n=5)
    if jar:
        m.lathe(x, y, z, [(jar, 0), (jar * 1.05, .02), (jar * 1.05, h * 1.25), (jar * .9, h * 1.4), (jar * .8, h * 1.4), (jar * .95, h * 1.2)], GLASS.but(color="9db4a8", glow=.25), n=9)


# ---------------------------------------------------------------- the fire
@model(ao_dist=.5, bevmin=.009)
def camp_fire(m):
    m.lathe(0, 0, 0, [(.86, 0), (.83, .022), (.5, .03), (0, .035)], Mat("4a4540", .95, vary=.35, scale=5, wear=.2, dirt=.2), n=14)
    sheet(m, lambda u, v: (math.sin(v * 2 * PI) * u * .52, .105 - .09 * u * u + .03 * noise.noise(Vector((math.sin(v * 2 * PI) * u * 4, math.cos(v * 2 * PI) * u * 4, 2))), math.cos(v * 2 * PI) * u * .52), 2, 9, ASH, u0=.02)
    R = m.rng
    a = 0
    k = 0
    while a < 6.05:
        w = .36 + R.random() * .08
        h = .15 + R.random() * .11
        a2 = a + w / .64
        if a2 > 6.3:
            w *= .8
        rr = .62 + (R.random() - .5) * .05
        c = a + w / 1.28
        rock(m, math.sin(c) * rr, .0, math.cos(c) * rr, w * 1.02, h * 1.35, .2 + R.random() * .07, SLATE.but(color=["8a857c", "7a6a5e", "97907f", "6f706d", "8d7464"][k % 5]), ry=c + (R.random() - .5) * .3)
        a = a2 + .015
        k += 1
    # coals under, charred ends over
    for i in range(5):
        c = i * 2.4
        r = .06 + .055 * i
        m.ball(math.sin(c) * r, .1, math.cos(c) * r, .065 + .02 * R.random(), COAL if i % 3 else CHAR, sub=1, bump=.4)
    for i, (c, l) in enumerate([(.3, .46), (1.85, .5), (3.4, .44), (4.9, .5)]):
        s, q = math.sin(c), math.cos(c)
        m.rod((s * l, .1 + .02 * (i % 2), q * l), (s * -.06, .31 + .03 * i, q * -.06), .052, CHAR if i % 2 else BARK.but(color="5a4230"), n=5, r2=.036)
        if i % 2 == 0:
            m.rod((s * .06, .27 + .03 * i, q * .06), (s * -.07, .325 + .03 * i, q * -.07), .043, COAL, n=4, r2=.03)
    # what stands by to keep warm: a pan with a lid ajar, on the stones
    m.at(-.6, .22, .3, ry=.5)
    m.lathe(0, 0, 0, [(.125, 0), (.168, .05), (.155, .046), (.12, .012), (0, .01)], SOOT, n=9)
    m.rod((.15, .042, .02), (.42, .085, .06), .011, SOOT, n=5)
    m.ball(-.03, .018, .02, .06, BREAD, sub=1, s=(1, .5, .9))
    m.stack.pop()


@model(ground=False, ao_dist=.35, bevmin=.009)
def camp_tripod(m):
    top = (0, 1.5, 0)
    for i in range(3):
        a = i * 2.094 + .35
        s, c = math.sin(a), math.cos(a)
        m.rod((s * .8, 0, c * .8), (-s * .05, 1.6, -c * .05), .017, SOOT, n=5)
    m.lathe(0, 1.45, 0, [(.05, 0), (.055, .02), (.05, .05), (.035, .06)], STEEL_D, n=7)
    for i in range(4):  # chain
        m.box(0, 1.34 - i * .072, 0, .034, .08, .008, SOOT, bev=0, ry=1.57 * (i % 2))
    m.rod((0, 1.13, 0), (0, 1.04, 0), .008, SOOT, n=4)
    # kettle
    y = .7
    m.lathe(0, y, 0, [(0, 0), (.13, 0), (.168, .028), (.178, .075), (.16, .14), (.075, .2), (.075, .22), (0, .242)], SOOT, n=10)
    m.lathe(0, y + .242, 0, [(.0, 0), (.012, .002), (.02, .018), (.012, .032), (0, .034)], BRONZE_D, n=8)
    m.tube([(.15, y + .07, 0), (.22, y + .1, 0), (.25, y + .165, 0), (.3, y + .2, 0)], .03, SOOT, n=7, r2=.014)
    m.tube([(-.13, y + .16, 0), (-.09, y + .33, 0), (.09, y + .33, 0), (.13, y + .16, 0)], .009, SOOT, n=5)


# ---------------------------------------------------------------- seats
@model(ao_dist=.5, bevmin=.009)
def camp_sofa(m):
    for x in (-.7, .7):
        for z in (-.32, .33):
            m.lathe(x, 0, z, [(.025, 0), (.04, .02), (.032, .06), (.045, .12)], WOOD_D, n=6)
    m.box(0, .1, 0, 1.6, .24, .82, HIDE_D, bev=.03)
    pad(m, 0, .6, -.33, 1.5, .62, .24, HIDE, cuts=2, p=5, rx=-.16, bump=.05)
    for s in (-1, 1):  # rolled arms
        pad(m, s * .75, .36, .02, .2, .42, .84, HIDE_D, cuts=1, p=7, bump=.02)
        m.lathe(s * .77, .58, -.4, [(0, -.0), (.1, .0), (.122, .03), (.118, .4), (.124, .8), (.1, .83), (0, .835)], HIDE, n=9, axis="z")
    pad(m, -.325, .4, .07, .66, .17, .68, HIDE, cuts=2, p=5, sag=.05, rz=-.015)
    pad(m, .33, .4, .075, .65, .17, .68, HIDE, cuts=3, p=5, sag=.065, rz=.02)
    pad(m, -.3, .68, -.17, .62, .4, .15, HIDE, cuts=1, p=3.6, rx=-.24, rz=.03, bump=.08)
    pad(m, -.5, .6, -.04, .36, .36, .13, WOOL_O, cuts=1, p=3.2, rx=-.42, rz=-.3, ry=.35, bump=.06)
    # patchwork over the back and down across the seat
    path = [(.4, -.52), (.66, -.54), (.9, -.47), (.955, -.36), (.9, -.23), (.72, -.165), (.55, -.12), (.475, -.02), (.462, .12), (.468, .28), (.462, .39), (.38, .445), (.27, .45), (.19, .46)]

    def at(u, v):
        k = v * (len(path) - 1)
        i = min(len(path) - 2, int(k))
        t = k - i
        (y0, z0), (y1, z1) = path[i], path[i + 1]
        w = .03 * noise.noise(Vector((u * 3, v * 5, 1)))
        lift = .022 + .014 * math.sin(u * 17 + v * 6) * (.35 + .65 * (v > .72)) + w * .5
        return y0 + (y1 - y0) * t, z0 + (z1 - z0) * t, lift, w

    def drape(u, v):
        e = .02
        y0, z0, _, _ = at(u, max(0, v - e))
        y1, z1, _, _ = at(u, min(1, v + e))
        y, z, l, w = at(u, v)
        d = math.hypot(y1 - y0, z1 - z0) or 1
        ny, nz = (z1 - z0) / d, -(y1 - y0) / d
        return (.27 + (u - .5) * .62 * (1 + .06 * v) + .06 * v + w, y + ny * l, z + nz * l)

    C = [WOOL_R, WOOL_C, WOOL_T, WOOL_O, WOOL_B, WOOL_G]
    order = [0, 1, 2, 3, 0, 1, 2, 4, 1, 5, 3, 0, 1, 3, 2, 0, 5, 1, 4, 1, 0, 3, 2, 1]
    nv = 8
    for j in range(nv):
        for i in range(3):
            sheet(m, drape, 2, 2, C[order[j * 3 + i]], u0=i / 3 + .004, u1=(i + 1) / 3 - .004, v0=j / nv + .0015, v1=(j + 1) / nv - .0015, back=True)


@model(ao_dist=.4, bevmin=.009)
def camp_log(m):
    """A trunk with a seat hewn into it, on two short bearers"""
    n = 6
    L = 1.3
    rows = []
    bark = BARK.but(color="6d5241")
    vs, fs = [], []
    N = 11
    for i in range(n + 1):
        x = -L / 2 + L * i / n
        for k in range(N):
            a = 2 * PI * k / N
            r = .235 * (1 + .07 * noise.noise(Vector((x * 2.2, math.cos(a) * 1.4, math.sin(a) * 1.4 + 4))) + .03 * noise.noise(Vector((x * 7, math.cos(a) * 5, math.sin(a) * 5))))
            y = r * math.cos(a)
            y = min(y, .135 + .008 * noise.noise(Vector((x * 6, a, 2))))
            vs.append((x, .33 + y, r * math.sin(a)))
    for i in range(n):
        for k in range(N):
            j = (k + 1) % N
            top = vs[i * N + k][1] > .455 and vs[i * N + j][1] > .455
            (rows if top else fs).append((i * N + k, i * N + j, (i + 1) * N + j, (i + 1) * N + k))
    m.faces(vs, fs, bark, soft=60)
    m.faces(vs, rows, SPLIT.but(color="b98a58"), soft=30)
    for e, x in ((0, -L / 2), (n, L / 2)):
        ring = [vs[e * N + k] for k in range(N)]
        inner = [(x + (.004 if e else -.004), .33 + (p[1] - .33) * .86, p[2] * .86) for p in ring]
        cen = (x, .31, 0)
        f1 = [(k, (k + 1) % N, N + (k + 1) % N, N + k) for k in range(N)]
        f2 = [(k, (k + 1) % N, N) for k in range(N)]
        if not e:
            f1 = [f[::-1] for f in f1]
            f2 = [f[::-1] for f in f2]
        m.faces(ring + inner, f1, bark)
        m.faces(inner + [cen], f2, SPLIT)
    for x in (-.42, .42):
        m.box(x, 0, 0, .16, .12, .46, WOOD_D, bev=0, taper=(.9, .9))
    # a folded coat to sit on
    def pad_f(u, v):
        return (-.24 + u * .5, .478 + .02 * math.sin(u * 7) * math.sin(v * 5) + .012 - .25 * max(0, v - .82), -.2 + v * .44)
    fold(m, pad_f, 3, 4, WOOL_T, t=.02)


@model(ao_dist=.4, bevmin=.009)
def camp_crate(m):
    """A fruit crate on end with a cushion on it"""
    W, H, D = .52, .46, .46
    for x in (-1, 1):
        for z in (-1, 1):
            m.box(x * (W / 2 - .03), 0, z * (D / 2 - .03), .045, H, .045, PINE_W, bev=.006)
    for i in range(4):
        y = .015 + i * .113
        for z in (1,):
            m.box(0, y, z * (D / 2), W + .02, .098, .018, PINE_W.but(color=["b98d58", "a87c4b", "c39a66", "9f7748"][(i + z) % 4]), bev=.005, rz=.006 * (i - 1.5))
        for x in (-1,):
            m.box(x * (W / 2), y, 0, .018, .098, D - .0, PINE_W.but(color=["a87c4b", "b98d58", "9f7748", "c39a66"][(i + x) % 4]), bev=.005)
    m.box(0, H, 0, W + .05, .022, D + .05, PINE_W.but(color="b08350"), bev=.006)
    m.box(0, .15, D / 2 + .012, .3, .13, .004, WOOL_R.but(color="8f3f30", wear=.7, edge="c49a66"), bev=0)
    pad(m, .0, H + .065, .0, .5, .1, .44, WOOL_B, cuts=2, p=4.5, sag=.03, bump=.05)


# ---------------------------------------------------------------- table
@model(ao_dist=.45, bevmin=.009)
def camp_table(m):
    """A cable drum on its side, and supper"""
    plank = WOOD_L.but(color="b08a5c")
    m.lathe(0, 0, 0, [(.4, 0), (.4, .042), (0, .043)], plank.but(color="8f6d46"), n=16)
    for y, r in ((.42, .43),):
        for i in range(5):  # boards of a round top
            z0, z1 = -r + i * r * .4 + .003, -r + (i + 1) * r * .4 - .003
            pts = []
            for k in range(4):
                z = z0 + (z1 - z0) * k / 3
                pts.append((math.sqrt(max(.0004, r * r - z * z)), z))
            poly = pts + [(-x, z) for x, z in reversed(pts)]
            m.prism(poly[::-1], .042, plank.but(color=["b08a5c", "a17a4e", "bb9566", "987249", "ab8456"][i]), axis="y", y=y, bev=.006)
    m.lathe(0, .04, 0, [(.21, 0), (.2, .19), (.21, .38)], WOOD.but(color="94704a"), n=11)
    y = .465
    for x, z, c, a in ((.17, -.18, ENAM_B, .8), (.22, .16, ENAM, 2.6)):
        m.lathe(x, y, z, [(0, 0), (.036, 0), (.04, .01), (.04, .075), (.043, .08), (.037, .078), (.036, .05), (0, .05)], c, n=8)
        s, q = math.sin(a), math.cos(a)
        m.tube([(x + s * .036, y + .065, z + q * .036), (x + s * .068, y + .06, z + q * .068), (x + s * .066, y + .03, z + q * .066), (x + s * .036, y + .018, z + q * .036)], .006, c, n=4)
    # board, loaf, knife
    m.box(-.08, y, .16, .34, .016, .2, WOOD.but(color="8b6238"), bev=.006, ry=.35)
    pad(m, -.13, y + .06, .14, .2, .09, .115, BREAD, cuts=2, p=2.6, ry=.35, bump=.12)
    m.box(.02, y + .02, .2, .012, .075, .09, BREAD.but(color="e6cb9a"), bev=.004, ry=.45, rz=-1.2)
    m.box(-.02, y + .017, .245, .13, .004, .018, STEEL, bev=0, ry=.15)
    # a hand of cards left face down
    for i in range(3):
        m.box(.1 + i * .03, y + .001 * i, .02 - i * .004, .055, .0025, .085, WOOL_R.but(rough=.6) if i % 2 else PAPER, bev=0, ry=-.4 + i * .2)


def lantern(m, s=1.0):
    """A storm lantern of plain tin with a glowing glass"""
    T = Mat("8f3f2c", .45, .25, vary=.1, wear=.8, rust=.25, edge="b9a48a")
    m.lathe(0, 0, 0, [(0, 0), (.066 * s, 0), (.072 * s, .012 * s), (.07 * s, .05 * s), (.035 * s, .075 * s), (.045 * s, .088 * s)], T, n=6)
    m.lathe(0, .086 * s, 0, [(.036 * s, 0), (.055 * s, .035 * s), (.05 * s, .085 * s), (.034 * s, .115 * s)], LIT_W.but(color="ffc271", glow=.85), n=6)
    m.lathe(0, .2 * s, 0, [(.038 * s, 0), (.058 * s, .004 * s), (.05 * s, .02 * s), (.026 * s, .03 * s), (.03 * s, .052 * s), (.045 * s, .058 * s), (.02 * s, .075 * s), (0, .078 * s)], T, n=6)
    for q in (-1, 1):
        m.tube([(q * .064 * s, .04 * s, 0), (q * .085 * s, .12 * s, 0), (q * .05 * s, .215 * s, 0)], .006 * s, T, n=4)
    m.tube([(-.06 * s, .22 * s, 0), (-.045 * s, .31 * s, 0), (.045 * s, .31 * s, 0), (.06 * s, .22 * s, 0)], .0035 * s, STEEL_D, n=3)


@model(ground=False, bevmin=.009)
def camp_lantern(m):
    """Hangs from its ring at the origin"""
    m.at(0, -.455, 0)
    lantern(m, 1.3)
    m.stack.pop()


# ---------------------------------------------------------------- bed
@model(ao_dist=.6, bevmin=.009)
def camp_bunk(m):
    """A bed built low against three old doors stood up as a screen"""
    D = [(-.86, .84, 2.02, -.1, Mat("5e7f78", .75, vary=.12, wear=.7, streak=.3, edge="b8a27c")), (0, .84, 2.1, .06, Mat("a3734a", .75, vary=.18, wear=.6, streak=.35, edge="d0a878")), (.86, .82, 1.98, -.09, Mat("c2b492", .8, vary=.1, wear=.7, streak=.35, edge="7c6a4c"))]
    for i, (x, w, h, r, c) in enumerate(D):
        m.at(x, 0, -.55, ry=r, rx=-.035)
        m.box(0, 0, 0, w, h, .04, c, bev=0, cut=1.2)
        for px, py, pw, ph in ((0, .2, w * .7, h * .3), (0, h * .5, w * .7, h * .42)):
            m.box(px, py, .021, pw, ph, .012, c.but(dirt=.9, wear=.3), bev=0, nob=True)
        m.lathe(w * .42, h * .47, .02, [(.02, 0), (.012, .01), (.012, .03), (.026, .04), (.02, .06), (0, .064)], BRONZE, n=6, axis="z")
        m.stack.pop()
    for x in (-.95, .95):
        for z in (-.36, .4):
            m.box(x, 0, z, .07, .42 if z > 0 else .62, .07, WOOD_D, bev=0)
    m.box(0, .2, .42, 1.9, .11, .035, WOOD, bev=0, cut=.7); m.box(-.95, .2, .02, .035, .11, .74, WOOD, bev=0); m.box(.95, .2, .02, .035, .11, .74, WOOD, bev=0)
    pad(m, 0, .33, .02, 1.84, .15, .76, WOOL_C.but(color="b9ad90"), cuts=1, p=8, bump=.02)
    pad(m, -.68, .455, .0, .4, .14, .58, ENAM.but(rough=.95, wear=0, metal=0, color="d8d2c0"), cuts=1, p=3.4, sag=.04, ry=.05, bump=.08)

    def cover(u, v):
        x = -.36 + u * 1.3
        n = noise.noise(Vector((u * 4, v * 3, 3)))
        z = -.38 + v * .84
        over = max(0, v - .86) / .14
        y = .43 + .05 * n + .035 * math.sin(v * PI) - over * (.2 + .04 * math.sin(u * 21))
        return (x, y, min(z, .43) + over * .012 * math.sin(u * 21) + (.02 if over else 0))
    sheet(m, cover, 6, 5, WOOL_R.but(color="8e4a3c"), back=True)
    sheet(m, lambda u, v: tuple(a + b for a, b in zip(cover(.02 + u * .13, v), (0, .02, .008))), 1, 5, WOOL_C, back=True)
    # bedroll and a satchel stowed below
    m.lathe(-.35, .13, -.05, [(0, 0), (.05, .005), (.115, 0), (.125, .03), (.125, .47), (.115, .5), (.05, .495), (0, .5)], WOOL_G, n=7, axis="z")


# ---------------------------------------------------------------- washing
def garment(m, x, w, mat, kind):
    """hangs from y = 0 at x. kind: shirt, trousers, cloth, sock"""
    ph = x * 9

    def wav(u, y):
        return .028 * math.sin(u * 11 + ph) * min(1, .25 - y * 1.4) + .02 * math.sin(y * 7 + ph + u * 3)
    if kind == "cloth":
        L = .66
        sheet(m, lambda v, u: (x + (u - .5) * w * (1 - .04 * v), .012 - v * L - .012 * math.sin(u * PI * 3) ** 2 * (v < .1), wav(u, -v * L)), 4, 8, mat)
        return
    if kind == "sock":
        m.tube([(x, .0, wav(0, 0)), (x + .005, -.1, wav(0, -.1)), (x, -.2, .012), (x + .03, -.255, .03), (x + .09, -.275, .035)], .032, mat, n=6)
        return
    if kind == "trousers":
        for s in (-1, 1):
            def leg(u, v, s=s):
                a = u * 2 * PI
                yy = -v * .86
                r = .1 - .03 * v
                return (x + s * (w * .24) + math.sin(a) * r * 1.15, yy, wav(s * .3, yy) + math.cos(a) * r * .32)
            sheet(m, leg, 6, 4, mat, back=True)
        m.box(x, -.02, 0, w * .98, .06, .06, mat.but(dirt=.5), bev=.015)
        return
    # a shirt pegged at the shoulders, sleeves hanging
    B = .66

    def body(u, v):
        a = u * 2 * PI
        c = math.cos(a)
        yy = -v * B - (.05 * max(0, 1 - abs(math.sin(a)) * 2.2) * (1 - v) ** 3 if c > 0 else 0)
        return (x + math.sin(a) * w * (.5 - .04 * math.sin(v * PI)), yy, wav(math.sin(a) * .5, yy) + c * (.02 + .03 * v))
    sheet(m, body, 9, 4, mat, back=True)
    for s in (-1, 1):
        m.tube([(x + s * w * .4, -.045, 0), (x + s * (w * .5 + .035), -.09, .005), (x + s * (w * .5 + .075), -.27, .02 + .02 * s), (x + s * (w * .5 + .06), -.5, .03)], .062, mat, n=6, r2=.045)
    m.box(x, -.075, .024, .12, .035, .012, mat.but(dirt=.7), bev=0); m.box(x, -.62, .05, .02, .5, .006, mat.but(dirt=.7), bev=0)


@model(ground=False, ao_dist=.25, ao=.8, bevmin=.009)
def camp_washing(m):
    """2.8 m of line with washing. The line runs along x at y = 0 and dips .1 in the middle"""
    L = 2.8

    def dip(x):
        return -.1 * (1 - (2 * x / L) ** 2)
    m.tube([(-L / 2 + L * i / 10, dip(-L / 2 + L * i / 10), 0) for i in range(0, 11, 2)], .006, WOOL_C, n=3)
    peg = WOOD_L
    for x, w, mat, k in ((-1.06, .4, WOOL_B.but(color="6d86a3"), "shirt"), (-.52, .5, WOOL_C.but(color="cfc6ac"), "cloth"), (-.12, .1, WOOL_R, "sock"), (.03, .1, WOOL_R, "sock"), (.44, .44, WOOL_C.but(color="d6cfbb"), "shirt"), (1.02, .36, WOOL_G.but(color="96a07a"), "trousers")):
        y = dip(x)
        with m.at(0, y, 0):
            garment(m, x, w, mat, k)
        for q in ((-1, 1) if k != "sock" else (0,)):
            m.box(x + q * w * .4, dip(x + q * w * .4) - .035, 0, .014, .07, .02, peg, bev=0)


@model(ao_dist=.5, bevmin=.009)
def camp_pole(m):
    """A scaffold pole in a tin of concrete, forked at the top"""
    m.lathe(0, 0, 0, [(.15, 0), (.152, .235), (.136, .235), (.135, .21), (0, .215)], Mat("7c8a86", .55, .35, vary=.1, wear=.7, rust=.35), n=10)
    m.rod((0, .2, 0), (.012, 2.18, 0), .034, WOOD.but(color="8a6a48"), n=8, r2=.027)
    m.tube([(.012, 2.1, 0), (.04, 2.22, 0), (.1, 2.25, 0), (.13, 2.19, 0)], .012, IRON, n=4)
    


# ---------------------------------------------------------------- wood, wireless
@model(ao_dist=.35, bevmin=.009)
def camp_wood(m):
    W, H, D = 1.2, .72, .36
    R = m.rng
    for x in (-1, 1):
        for z in (-1, 1):
            m.box(x * W / 2, 0, z * D * .42, .05, H + (.12 if z < 0 else .02), .05, WOOD_D, bev=.008)
    for z in (.12,):
        m.box(0, .06, z, W, .05, .06, WOOD_D, bev=.008)
    y = .115
    r = 0
    while y < H - .05:  # quarters laid bark up and bark down
        x = -W / 2 + .1 + .035 * (r % 2)
        while x < W / 2 - .08:
            a = R.random() * 6.28
            s = .096 + R.random() * .018
            k = 4  # a quarter: its heart, then the round of the bark
            q = .72 + R.random() * .3
            poly = [(math.cos(a) * s * -.62, math.sin(a) * s * -.62)] + [(math.cos(a + e * q) * s * .78, math.sin(a + e * q) * s * .78) for e in (-1.1, 0, 1.1)]
            dz = (R.random() - .5) * .05
            bm = bmesh.new()
            f = [bm.verts.new((px, py, D / 2 + dz)) for px, py in poly]
            b = [bm.verts.new((px, py, -D / 2 + .1)) for px, py in poly]
            bm.faces.new(f)
            for i in range(k):
                bm.faces.new((f[i], b[i], b[(i + 1) % k], f[(i + 1) % k]))
            m._bevel(bm, 0)
            m.add(bm, SPLIT.but(color=["c8995f", "b98a55", "d0a56c", "a87a4c"][int(R.random() * 4)], ao=1.25), Matrix.Translation((x, y + .03, 0)))
            x += .172 + R.random() * .014
        y += .143
        r += 1
    m.box(0, .1, -.1, W - .04, H - .12, .03, WOOD_D.but(color="4f3b2b"), bev=0)
    tin = Mat("7f8f8c", .5, .4, vary=.12, wear=.6, rust=.4, streak=.4)
    fold(m, lambda u, v: ((u - .5) * (W + .2), H + .17 + .014 * math.sin(u * 46) - .13 * v - .02 * max(0, u - .8), -.24 + v * .56), 22, 1, tin, t=.004, soft=60)
    m.box(.42, 0, .34, .05, .62, .03, WOOD, bev=0, rx=-.3, rz=.12)
    m.box(.385, .575, .165, .19, .1, .022, STEEL, bev=0, rx=-.3, rz=.12, taper=(.7, 1))


@model(ao_dist=.4, bevmin=.009)
def camp_radio(m):
    """A wireless on two trunks, its aerial wire run up a cane, with books and candles"""
    T1 = Mat("6d4a34", .6, vary=.07, wear=.7, edge="b98f64")
    T2 = Mat("5d6f58", .65, vary=.06, wear=.7, edge="a89b72")
    for y, w, h, d, c, r in ((0, .78, .27, .44, T1, .03), (.27, .68, .22, .4, T2, -.06)):
        with m.at(0, y, 0, ry=r):
            m.box(0, 0, 0, w, h, d, c, bev=.015)
            m.box(0, h * .62, 0, w + .012, .014, d + .012, HIDE_D, bev=0)
            for x in (-w * .3, w * .3) if y == 0 else ():
                m.box(x, -.002, 0, .045, h + .006, d + .014, HIDE_D, bev=0); m.box(x, h * .52, d / 2 + .012, .055, .05, .012, BRONZE, bev=0)
            m.box(0, h * .42, d / 2 + .014, .15, .022, .02, HIDE_D, bev=0)
    y = .49
    # case: rounded shoulders, cloth over the speaker, a lit dial
    prof = [(-.23, 0), (.23, 0), (.23, .2), (.215, .25), (.17, .285), (.1, .3), (-.1, .3), (-.17, .285), (-.215, .25), (-.23, .2)]
    with m.at(-.05, y, -.02, ry=.05):
        m.prism(prof, .2, Mat("8f5a34", .38, vary=.2, scale=3, wear=.6, streak=.25, edge="c9935c"), bev=.012)
        m.prism([(-.2, .03), (.03, .03), (.03, .255), (-.1, .27), (-.165, .258), (-.2, .225)], .012, WOOL_O.but(color="b59a6a"), z=.1, bev=.004)
        for i in range(3):
            m.box(-.15 + i * .065, .03, .11, .009, .225, .012, BRONZE_D, bev=0)
        m.box(.125, .15, .1, .13, .075, .014, LIT_W.but(color="ffc46a", glow=.8), bev=0); m.box(.125, .145, .098, .15, .088, .01, BRONZE, bev=0)
        m.box(.14, .155, .108, .004, .064, .003, WOOL_R, bev=0)
        for x in (.085, .165):
            m.lathe(x, .085, .1, [(.024, 0), (.022, .02), (0, .024)], HIDE_D, n=6, axis="z")
    m.rod((.27, .45, -.15), (.3, 1.75, -.18), .009, WOOD_L, n=5, r2=.005)
    m.tube([(.1, y + .16, -.12), (.2, y + .2, -.17), (.27, .95, -.165), (.285, 1.3, -.16), (.3, 1.72, -.18)], .004, BRONZE, n=3)
    for i in range(2):
        m.lathe(.29 + .003 * i, 1.38 + i * .1, -.172, [(.02, 0), (.04, .015), (.02, .03)], BRONZE, n=6)
    for i, (w, h, c, r) in enumerate(((.17, .03, WOOL_R, .1), (.15, .035, WOOL_T, -.15))):
        yy = y + [0, .03, .065][i]
        m.box(.255, yy, .06, w, h, .12, c.but(rough=.7), bev=.004, ry=r)
    candle(m, .25, y + .065, .055, h=.06, jar=.032)


# ---------------------------------------------------------------- small things
@model(ground=False, ao=.6, bevmin=.009)
def camp_rug(m):
    """A woven rug, worn thin in the middle, one corner turned"""
    W, D = 1.7, 1.15
    bands = [(0, .06, WOOL_C), (.06, .16, WOOL_R), (.16, .2, WOOL_O), (.2, .36, WOOL_T), (.36, .4, WOOL_C), (.4, .6, WOOL_R.but(color="98473a")), (.6, .64, WOOL_C), (.64, .8, WOOL_T), (.8, .84, WOOL_O), (.84, .94, WOOL_R), (.94, 1, WOOL_C)]

    def f(u, v):
        n = noise.noise(Vector((u * 5, v * 4, 8)))
        c = max(0, u + (1 - v) - 1.8) * 5
        return ((u - .5) * W + .02 * math.sin(v * 5), .016 + .009 * n + .055 * c * c, (v - .5) * D + .02 * n)
    for a, b, c in bands:
        sheet(m, f, max(1, round((b - a) / .12)), 5, c.but(vary=.22, dirt=.5), u0=a, u1=b, back=True)
    for e in (0, 1):
        for k in range(13):
            v = (k + .5) / 13
            x, y, z = f(e, v)
            s = 1 if e else -1
            m.faces([(x, y, z - .018), (x, y, z + .018), (x + s * .055, .004, z + .006 + .01 * math.sin(k * 5)), (x + s * .055, .004, z - .006 + .01 * math.sin(k * 5))], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], WOOL_C)


@model(ground=False, ao_dist=.2, bevmin=.009)
def camp_dogbed(m):
    fold(m, lambda u, v: ((u - .5) * .82 + .04 * math.sin(v * 9), .03 + .02 * noise.noise(Vector((u * 5, v * 5, 2))) + .018 * math.sin(u * 13 + v * 7) * math.sin(v * 3) + .01, (v - .5) * .62 + .03 * math.sin(u * 8)), 5, 5, WOOL_B.but(color="5d7082"), t=.03)
    for i in range(2):
        sheet(m, lambda u, v: ((u - .5) * .8 + .04 * math.sin(v * 9), .05 + .02 * noise.noise(Vector((u * 5, v * 5, 2))) + .018 * math.sin(u * 13 + v * 7) * math.sin(v * 3), (v - .5) * .62 + .03 * math.sin(u * 8)), 7, 1, WOOL_C, v0=.12 + i * .08, v1=.16 + i * .08, back=True)
    m.lathe(.66, 0, .12, [(.115, 0), (.1, .06), (.105, .066), (.092, .064), (0, .055)], ENAM_B, n=10)
    m.tube([(.42, .02, .3), (.47, .024, .32), (.53, .022, .31)], .013, WOOL_C, n=5)
    for x, z in ((.41, .3), (.54, .312)):
        m.ball(x, .022, z, .022, WOOL_C, sub=1)


@model(ao_dist=.3, bevmin=.009)
def camp_lute(m):
    """A round-backed instrument with five strings and a bent head. Stands leaning back, foot at the origin"""
    top = Mat("d0a263", .4, vary=.12, scale=5, wear=.5, streak=.3, edge="8a5c34")
    with m.at(0, .02, 0, rx=-.26, rz=.1):
        prof = [(0, 0), (.09, .02), (.15, .08), (.175, .17), (.165, .27), (.12, .37), (.065, .45), (.032, .5)]
        out = [(x, y) for x, y in prof[1:]] + [(-x, y) for x, y in reversed(prof[1:])]
        m.prism(out, .012, top, z=.0, bev=.004)
        bm = bmesh.new()  # ribbed bowl behind
        rows = []
        K = 5
        for x, y in prof:
            rows.append([bm.verts.new((x * math.cos(PI * k / K), y, -.006 - x * .72 * math.sin(PI * k / K))) for k in range(K + 1)] if x > 0 else [bm.verts.new((0, y, -.006))])
        for a, b in zip(rows, rows[1:]):
            for k in range(K):
                bm.faces.new((a[0], b[k + 1], b[k]) if len(a) == 1 else (a[k], a[k + 1], b[k + 1], b[k]))
        m._bevel(bm, 0)
        m.add(bm, Mat("7c4a2c", .35, vary=.25, scale=4, wear=.5, edge="b98350"), None, 24)
        m.lathe(0, .27, .006, [(.045, 0), (.043, .002), (0, .002)], HIDE_D.but(color="3a2418"), n=12, axis="z")
        m.lathe(0, .27, .004, [(.054, 0), (.054, .003), (.044, .003)], BRONZE, n=12, axis="z")
        m.box(0, .1, .007, .12, .016, .014, HIDE_D, bev=.004)
        m.box(0, .44, .004, .046, .48, .022, WOOD_D.but(color="5a3a26"), bev=.006, taper=(.75, 1))
        for i in range(4):
            m.box(0, .5 + .1 * i, .0155, .042 - .001 * i, .004, .004, BRONZE, bev=0)
        with m.at(0, .915, .0, rx=-1.0):
            m.box(0, 0, 0, .05, .18, .022, WOOD_D.but(color="6a432a"), bev=.006, taper=(.7, 1))
            for i in range(3):
                s = 1 if i % 2 else -1
                m.rod((0, .03 + i * .05, 0), (s * .05, .03 + i * .05, 0), .006, WOOL_C, n=3)
        for i in range(2):
            x = (i - .5) * .02
            m.rod((x * 1.8, .112, .02), (x, .915, .017), .0014, STEEL, n=3)


@model(ao_dist=.25, bevmin=.009)
def camp_boots(m):
    """A pair drying, laces loose"""
    B = HIDE.but(color="7a5638", wear=.9)
    for x, r, t in ((-.085, .12, 0), (.085, -.2, 0)):
        with m.at(x, 0, 0, ry=r):
            pad(m, 0, .055, .055, .098, .085, .23, B, cuts=1, p=3.4, bump=.05)
            m.box(0, 0, .035, .1, .02, .275, HIDE_D.but(color="3f342c"), bev=.006); m.box(0, .0, -.075, .085, .035, .07, HIDE_D.but(color="3f342c"), bev=.005)
            m.lathe(0, .05, -.055, [(.052, 0), (.05, .08), (.064, .2), (.055, .2), (.045, .1), (0, .1)], B, n=8)
            m.box(0, .11, -.0, .05, .014, .008, WOOL_C, bev=0); m.box(0, .15, -.004, .05, .014, .008, WOOL_C, bev=0)


@model(ao_dist=.35, bevmin=.009)
def camp_herbs(m):
    """A drawer full of herbs, with their names on sticks"""
    W, H, D = .7, .2, .3
    for z in (-1, 1):
        m.box(0, .03, z * D / 2, W, H, .025, WOOD.but(color="8a6a4a"), bev=.006)
    for x in (-1, 1):
        m.box(x * W / 2, .03, 0, .025, H, D, WOOD.but(color="7d5f42"), bev=.006); m.box(x * .25, 0, 0, .06, .035, D + .02, WOOD_D, bev=.005)
    m.box(0, .15, 0, W - .03, .03, D - .03, SOIL, bev=0)
    m.box(0, .12, D / 2 + .018, .09, .02, .014, BRONZE, bev=0)
    R = m.rng
    for i in range(9):  # tufts: a few bent blades from one root
        x, z = -.28 + (i % 5) * .14 + (R.random() - .5) * .05, -.08 + (i // 5) * .1
        c = [LEAF, LEAF_D, LEAF_Y, LEAF.but(color="7a9a74")][(i % 5 * 2 + i // 5) % 4]
        for k in range(3):
            a = k * 2.09 + R.random()
            s, q = math.sin(a), math.cos(a)
            h = .12 + R.random() * .1
            w = .022
            v = [(x, .18, z), (x + s * .04 + q * w, .18 + h * .6, z + q * .04 - s * w), (x + s * .1, .18 + h, z + q * .1), (x + s * .04 - q * w, .18 + h * .6, z + q * .04 + s * w)]
            m.faces(v, [(0, 1, 2, 3)], c, double=True)
    for x in (-.2,):
        m.box(x, .17, .11, .012, .13, .006, WOOD_L, bev=0); m.box(x, .27, .114, .06, .04, .005, PAPER, bev=0)
