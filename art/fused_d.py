import math

import bmesh
from mathutils import Matrix, Vector

from fuse import cast, curve, cut, fused, mirror
from kit_mats import *
from meshlib import PI

C, S = math.cos, math.sin


# ---------------------------------------------------------------- shared shapes
def M_(c, rough=.4, metal=.5, **k):
    return Mat(c, rough, metal, **{**dict(rust=0, dirt=0, wear=.3, vary=.06), **k})


def oval(rx, ry, n=20, p=1.0, top=1.0):
    """A ring: p below 1 squares it off, top narrows the upper half"""
    out = []
    for i in range(n):
        a = 2 * PI * i / n
        c, s = C(a), S(a)
        x, y = rx * math.copysign(abs(c) ** p, c), ry * math.copysign(abs(s) ** p, s)
        out.append((x * (1 - (1 - top) * max(0, y / ry)), y))
    return out


def loft(m, rings, mat, caps=(True, True), soft=60):
    """A skin over rings of points, all of the same count, counter-clockwise seen from the end it runs to"""
    k, N = len(rings[0]), len(rings)
    vs, fs = [p for r in rings for p in r], []
    for i in range(N - 1):
        for j in range(k):
            q = (j + 1) % k
            fs.append((i * k + j, i * k + q, i * k + k + q, i * k + k + j))
    if caps[0]:
        fs.append(tuple(range(k))[::-1])
    if caps[1]:
        fs.append(tuple(range((N - 1) * k, N * k)))
    m.faces(vs, fs, mat, soft=soft)


def spine(keys, n=6):
    """keys: (z, y, *sizes) along a line in the middle plane. Gives smooth stations: point, the way up from it, sizes"""
    dim = len(keys[0])
    out = []
    for i in range(len(keys) - 1):
        a, b, c, d = (keys[max(0, min(len(keys) - 1, j))] for j in (i - 1, i, i + 1, i + 2))
        for s in range(n + (i == len(keys) - 2)):
            t = s / n
            out.append([.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in range(dim)])
    res = []
    for i, p in enumerate(out):
        a, b = out[max(0, i - 1)], out[min(len(out) - 1, i + 1)]
        dz, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dz, dy) or 1
        res.append((p[0], p[1], -dy / L, dz / L, p[2:]))  # z, y, up as (z, y), sizes
    return res


def along(st, ring):
    """Rings set across a spine: ring(sizes) = [(across, up)...]"""
    return [[(u, y + w * uy, z + w * uz) for u, w in ring(sz)] for z, y, uz, uy, sz in st]


def helix(r, z0, z1, turns, y=0., x=0., n=14, r1=None, a0=0.):
    N = int(turns * n)
    r1 = r if r1 is None else r1
    return [(x + (r + (r1 - r) * i / N) * C(a0 + 2 * PI * i / n), y + (r + (r1 - r) * i / N) * S(a0 + 2 * PI * i / n), z0 + (z1 - z0) * i / N) for i in range(N + 1)]


def screw(m, x, y, z, r, mat, axis="z", a=.5, h=.003, slot=None):
    """A round-headed screw with its slot"""
    m.cyl(x, y, z, r, h, mat, n=9, axis=axis, r2=r * .8)
    k = slot or DARK
    if axis == "z":
        m.box(x, y, z + h, r * 1.5, r * .3, .0008, k, bev=0, rz=a)
    else:
        m.box(x + h, y - r * .15, z, .0008, r * .3, r * 1.5, k, bev=0)


def rib(m, pts, out, w, h, mat, soft=40):
    """A blade-ended ridge laid on a surface: out(i) is the way up from it at each point, w and h its half width and height in the middle"""
    N, vs, fs = len(pts) - 1, [], []
    for i, p in enumerate(pts):
        p = Vector(p)
        d, u = (Vector(pts[min(N, i + 1)]) - Vector(pts[max(0, i - 1)])).normalized(), Vector(out(i)).normalized()
        k = max(.04, S(PI * i / N)) ** .7
        a = d.cross(u) * w * k
        vs += [tuple(p - a - u * .001), tuple(p - a * .3 + u * h * k), tuple(p + a * .3 + u * h * k), tuple(p + a - u * .001)]
    for i in range(N):
        fs += [(4 * i + 1 + j, 4 * i + 5 + j, 4 * i + 4 + j, 4 * i + j) for j in range(3)]
    m.faces(vs, fs, mat, soft=soft, double=False)


def bowed(m, since, fn, step=.07):
    """Bends everything drawn since then: fn(point) = where it goes. Flat pieces are sliced across first so that they curve"""
    for q in range(since, len(m.parts)):
        bm, mat, mm, soft = m.parts[q]
        bmesh.ops.transform(bm, matrix=mm, verts=bm.verts[:])
        xs = [v.co.x for v in bm.verts]
        a, b = min(xs), max(xs)
        k = int((b - a) / step)
        for i in range(1, k + 1):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(a + (b - a) * i / (k + 1), 0, 0), plane_no=(1, 0, 0), dist=1e-6)
        for v in bm.verts:
            v.co = Vector(fn(v.co))
        bm.normal_update()
        m.parts[q] = (bm, mat, Matrix.Identity(4), soft)


DARK = Mat("23262a", .7, .2, rust=0, dirt=0, wear=0)


# ---------------------------------------------------------------- Dragon
D_BRZ = M_("8f6032", .32, .55, vary=.12, edge="d9a25a")
D_PLT = M_("c08a48", .32, .5, vary=.12, edge="efc27c")
D_VER = M_("4fa08a", .6, .25, vary=.18, wear=.25, edge="9fd6c0")
D_LEA = M_("6b2a22", .8, 0, vary=.12, edge="a4584a")
D_BRS = M_("d6a04c", .32, .6, edge="f6d79a")
EMB = Mat("ff6a1c", .6, glow=1, wear=0, dirt=0, vary=.25, scale=9)
EMB_H = Mat("ffb038", .6, glow=1, wear=0, dirt=0, vary=.15, scale=9)
EMB_D = Mat("b8340e", .7, glow=.8, wear=0, dirt=0, vary=.3, scale=9)

NECK = [(.0, -.004, .024, .028), (.045, -.002, .036, .041), (.1, -.004, .049, .056), (.16, .004, .05, .056), (.225, .024, .041, .043), (.29, .046, .035, .036), (.35, .056, .035, .035), (.40, .054, .041, .038)]


def neck_at(z):
    """The dragon's middle line and thickness at a place along it"""
    st = neck_at.st
    for a, b in zip(st, st[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return a[1] + (b[1] - a[1]) * t, a[4][0] + (b[4][0] - a[4][0]) * t, a[4][1] + (b[4][1] - a[4][1]) * t
    e = st[0] if z < st[0][0] else st[-1]
    return e[1], e[4][0], e[4][1]


neck_at.st = spine(NECK, 6)


def scale_plate(m, z0, L, piv, k):
    """One saddle of three scales: held at its front edge, its back edge cut in lobes, a keel down each scale"""
    U, V = 24, 2
    amax = 1.95
    lobes = lambda u: (.52 + .48 * abs(C(1.5 * PI * u)) ** .8) * (1 - .3 * abs(u))
    keel = lambda u: max(math.exp(-(u / .07) ** 2), .8 * math.exp(-((abs(u) - .667) / .07) ** 2))

    def pt(u, v, off):
        z = z0 - L * lobes(u) * v
        y, rx, ry = neck_at(z)
        r = .003 + .013 * v ** 1.3 + .004 * keel(u) * (.3 + .7 * v) + off
        a = PI / 2 + u * amax
        return ((rx + r) * C(a) - piv[0], y + (ry + r) * S(a) - piv[1], z - piv[2])
    out = [[pt(-1 + 2 * i / U, j / V, .0025) for i in range(U + 1)] for j in range(V + 1)]
    inn = [[pt(-1 + 2 * i / U, j / V, -.001) for i in range(U + 1)] for j in range(V + 1)]
    vs, fs, n = [], [], U + 1
    for g in (out, inn):
        vs += [p for r in g for p in r]
    o2 = n * (V + 1)
    for j in range(V):
        for i in range(U):
            q = (j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1)
            fs += [q, tuple(o2 + t for t in q[::-1])]
    for i in range(U):
        fs += [(i, i + 1, o2 + i + 1, o2 + i), (V * n + i + 1, V * n + i, o2 + V * n + i, o2 + V * n + i + 1)]
    for j in range(V):
        fs += [((j + 1) * n, j * n, o2 + j * n, o2 + (j + 1) * n), (j * n + U, (j + 1) * n + U, o2 + (j + 1) * n + U, o2 + j * n + U)]
    m.faces(vs, fs, D_PLT, soft=40)
    m.tube([pt(-1 + 2 * i / U, 1, .001) for i in range(U + 1)], .0034, D_VER, n=4)
    m.tube([pt(-1 + 2 * i / 12, .03, .002) for i in range(13)], .0026, D_BRS, n=3)


@fused("burner+scattergun", muzzle=[0, .055, .55], sight=[0, .16, .02], butt=[0, -.03, -.345], L=dict(p=[0, -.02, .24]), junk=[[.05, -.01, .12], [-.05, -.01, .1], [0, -.06, .15]],
       mag=[0, .06, .07], off=[.1, .1, .0], act=[0, .075, .07],
       flash=dict(kind="bloom", col="#ff8a2a", size=.95), fx=[dict(kind="flame", at=[0, -.052, .52], when="always", col="#ffb040", n=2), dict(kind="flame", at=[0, .055, .5], when="fire", col="#ff7a20", n=9), dict(kind="ember", at=[0, .06, .5], when="fire", col="#ff9a3a", n=8), dict(kind="smoke", at=[0, .1, .3], when="hot", col="#6a5a50", n=3)])
def dragon(g):
    m = g.body
    # one casting from the tip of the tail to the lip
    tail = [(-.268, -.012, .007, .007), (-.262, -.036, .009, .009), (-.234, -.04, .0115, .0115), (-.215, -.012, .0135, .0135), (-.24, .026, .0155, .016), (-.29, .028, .0175, .018), (-.324, -.022, .0195, .021), (-.3, -.078, .0215, .024), (-.23, -.096, .023, .027), (-.15, -.068, .023, .0275), (-.075, -.028, .0225, .027)]
    st = spine(tail + NECK, 4)
    n = 24
    ring = lambda k: lambda z: oval(z[0], z[1], k, .95)
    loft(m, along(spine(tail + NECK[:3], 3)[:-6], ring(14)), D_BRZ); loft(m, along(neck_at.st[::2], ring(n)), D_BRZ, (True, False))
    m.ball(0, -.0125, -.267, .0095, D_VER, sub=1)
    # a crest down the outside of the tail, dying out toward the tip, and turned lines at the root of the bell
    cr = spine(tail, 4)
    vs, fs = [], []
    for i, (z, y, uz, uy, q) in enumerate(cr):
        w, h, d = .3 * q[0], q[1] - .001, q[1] + .0042
        vs += [(-w, y - uy * h, z - uz * h), (0, y - uy * d, z - uz * d), (w, y - uy * h, z - uz * h)]
    for i in range(len(cr) - 1):
        for j in (0, 1):
            fs.append((3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j))
    m.faces(vs, fs, D_VER, soft=30, double=True)
    # the mouth: raked, the upper lip further out than the lower, rolled over and going back in
    zt, yt, rx, ry = NECK[-1]
    lip = []
    for z, a, b in ((.4335, .0525, .046), (.4405, .057, .049)):
        k = (z - zt) / .125
        m.tube([(p[0], .0545 + p[1], z + .055 * k * k * p[1] / b) for p in oval(a, b, 22, .95)], .0022, D_BRS, n=3, closed=True)
    for z, a, b, y in ((zt, rx, ry, yt), (.425, .049, .043, .054), (.45, .063, .052, .055), (.475, .083, .065, .056), (.495, .106, .08, .057), (.507, .121, .09, .0575), (.514, .129, .097, .058), (.522, .131, .099, .058), (.529, .127, .095, .058), (.528, .119, .087, .058)):
        k = (z - zt) / .125
        lip.append([(p[0], y + p[1], z + .055 * k * k * p[1] / b) for p in oval(a, b, n, .95)])
    loft(m, lip, D_BRZ, (False, False))
    inn = []
    for z, a, b in ((.528, .119, .087), (.505, .1, .074), (.485, .08, .06), (.46, .06, .047), (.43, .044, .038)):
        k = (z - zt) / .125
        inn.append([(p[0], .058 - (.522 - z) * .03 + p[1], z + .055 * k * k * p[1] / b) for p in oval(a, b, n, .95)])
    loft(m, inn[:3], D_VER, (False, False)); loft(m, inn[2:4], EMB_D, (False, False)); loft(m, inn[3:], EMB, (False, False))
    m.at(0, .055, .43, s=(1.15, 1, 1)); m.cyl(0, 0, -.002, .042, .004, DARK, n=18, axis="z")
    for i in range(7):
        a = i * PI / 3
        q = 0 if i == 6 else .023
        m.cyl(q * C(a), q * S(a), .001, .0085, .004, EMB_H, n=6, axis="z")
    m.stack.pop()
    m.tube(lip[7], .0055, D_VER, n=6, closed=True)
    # leather where the hands go, laced underneath
    for a, b, k in ((-.1, .0, 9), (.2, .29, 0)):
        q = [e for e in spine(tail[-3:] + NECK, 4) if a - .006 <= e[0] <= b + .006]
        wrap = []
        for A, B in zip(q, q[1:]):
            for t in (0, .5):
                wrap.append([A[k] + (B[k] - A[k]) * t for k in range(4)] + [[x + (y - x) * t + (.0032 if t else .0014) for x, y in zip(A[4], B[4])]])
        loft(m, along(wrap, lambda z: oval(z[0], z[1], 16, .95)), D_LEA, soft=30)
        for e in (q[0], q[-1]):
            m.tube(along([e], lambda z: oval(z[0] + .0036, z[1] + .0036, 16, .95))[0], .0034, D_BRS, n=3, closed=True)
    # vents along the flank, open to the fire
    for s in (-1, 1):
        for i, (z, h) in enumerate(((.055, .5), (.08, .68), (.105, .78), (.13, .7), (.155, .52))):
            pts, nr = [], []
            for j in range(8):
                a = (-h + 2 * h * j / 7) * s - .12 * s
                zz = z - .014 * C(a * 1.5)
                y, rx, ry = neck_at(zz)
                e = a if s > 0 else PI + a
                pts.append((rx * C(e), y + ry * S(e), zz)); nr.append((C(e) / rx, S(e) / ry, 0))
            rib(m, pts, lambda j: nr[j], .0085, .0032, D_VER); rib(m, [(p[0], p[1], p[2]) for p in pts], lambda j: nr[j], .0055, .0045, EMB)
    # pilot: a pipe under the throat to the lower lip
    m.tube(curve([(0, .02, .302), (0, -.002, .315), (0, -.014, .35), (0, -.018, .395), (0, -.028, .44), (0, -.046, .475), (0, -.054, .5)], 4), .0062, D_BRS, n=6)
    for z, y in ((.4, -.0185),):
        m.box(0, y - .008, z, .02, .016, .009, D_BRZ, bev=.003); m.box(0, y, z, .008, .038, .006, D_BRZ, bev=.001)
    m.cyl(0, -.054, .495, .0095, .018, D_BRS, n=10, axis="z", bev=.002); m.lathe(0, -.054, .512, [(.006, 0), (.0085, .008), (.006, .02), (0, .04)], FIRE_Y, n=8, axis="z"); m.lathe(0, -.054, .5125, [(.0072, 0), (.0092, .005), (.0088, .01)], LIT_C, n=8, axis="z")
    # guard drawn like a folded claw, and the trigger in it
    m.tube(curve([(0, -.05, .085), (0, -.082, .07), (0, -.094, .035), (0, -.078, .002), (0, -.05, -.012), (0, -.03, -.02)], 4), .0055, D_BRZ, n=6, r2=.0042)
    m.tube(curve([(0, -.036, .042), (0, -.058, .036), (0, -.072, .044)], 4), .0048, D_BRS, n=6, r2=.003)
    # filler cap on the back
    c = g.part("cap", (0, .05, .045), dict(kind="open", axis="x", angle=-1.3, when="reload"))
    c.lathe(0, -.012, .025, [(.019, 0), (.021, .004), (.021, .012), (.016, .017), (.006, .02), (.006, .026), (0, .028)], D_BRS, n=12); c.box(0, .008, .025, .034, .012, .005, D_VER, bev=.002); c.cyl(-.012, .0, .0, .004, .024, D_BRS, n=8, axis="x")
    # the scales: each row over the next, front edge held, back edge free
    for i, (z0, L) in enumerate(((.425, .1), (.36, .1), (.295, .1), (.23, .095))):
        y, rx, ry = neck_at(z0)
        piv = (0, y + ry, z0)
        p = g.part(f"scale{i}", piv, dict(kind="open", axis="x", angle=.34 - .04 * i, when="fire"))
        scale_plate(p, z0, L, piv, i)


# ---------------------------------------------------------------- Oven Door
O_IRN = M_("565c61", .46, .3, ao=.75, vary=.1, wear=.45, edge="8d9599")
O_CRM = M_("ecdcb4", .3, .05, ao=.6, vary=.03, wear=.25, edge="fff4d8")
O_NIK = M_("c3c6c4", .28, .6, vary=.05, edge="f4f4ee")
O_OXB = M_("8e2f25", .4, .1, edge="c96a55")
O_MIC = Mat("ff6208", .4, glow=.85, wear=0, dirt=0, vary=.3, scale=5)
O_MIH = Mat("ffb23c", .4, glow=1, wear=0, dirt=0, vary=.2, scale=8)
O_WAL = M_("8a5530", .6, 0, vary=.15, streak=.2)


def arch(w, y0, y1, rise, n=10, foot=.02):
    """Straight sides, a low arched top, small round corners at the foot"""
    q = [(-w + foot, y0), (w - foot, y0), (w - foot * .3, y0 + foot * .3), (w, y0 + foot)]
    for i in range(n + 1):
        a = PI * i / n
        q.append((w * math.copysign(abs(C(a)) ** .72, C(a)), y1 - rise + rise * S(a) ** .85))
    return q + [(-w, y0 + foot), (-w + foot * .3, y0 + foot * .3)]


def licks(m, base, tongues, z, mat, back=False, n=4):
    """Tongues of fire standing on a line at height base: (left foot x, tip x, tip y, right foot x, foot y)"""
    out = [(tongues[0][0], base)]
    bz = lambda a, b, c, d, t: tuple((1 - t) ** 3 * p + 3 * t * (1 - t) ** 2 * q + 3 * t * t * (1 - t) * u + t ** 3 * v for p, q, u, v in zip(a, b, c, d))
    y0 = base + .02
    for x0, tx, ty, x1, y1 in tongues:
        h0, h1, w = ty - y0, ty - y1, x1 - x0
        k = .35 * w * (1 if tx > (x0 + x1) / 2 else -1)
        out += [bz((x0, y0), (x0 - .1 * w, y0 + .5 * h0), (tx - k - .1 * w, ty - .45 * h0), (tx, ty), t / n) for t in range(n)]
        out += [bz((tx, ty), (tx - k + .22 * w, ty - .35 * h1), (x1 + .12 * w, y1 + .5 * h1), (x1, y1), t / n) for t in range(n)]
        y0 = y1
    out += [(tongues[-1][3], y0), (tongues[-1][3], base)]
    m.faces([(x, y, z) for x, y in out], [tuple(range(len(out))) if back else tuple(range(len(out)))[::-1]], mat)


@fused("burner+tramdoor", muzzle=[.13, -.14, .4], L=dict(p=[.26, 0, 0], d=[.4, .1, .9]), junk=[[.38, .02, .14], [-.12, .02, .14], [.13, .43, .02]], mag=[.42, -.05, .0], off=[.1, 0, -.1], act=[.345, .49, -.07], turn=.045,
       flash=dict(kind="bloom", col="#ff8a2a", size=.8), fx=[dict(kind="flame", at=[.13, -.2, .3], when="fire", col="#ff7a20", n=9), dict(kind="ember", at=[.13, -.12, .32], when="fire", col="#ffb050", n=8), dict(kind="smoke", at=[.285, .66, -.07], when="always", col="#8a8580", n=2), dict(kind="glow", at=[.13, .2, .15], when="always", col="#ff9a40", n=3)])
def oven_door(g):
    m = g.body
    W, B, T, cx, Z, rx = .285, -.47, .47, .13, .175, -.4
    bow = lambda p: (p[0], p[1], p[2] - .95 * p[0] ** 2)
    m.at(cx, 0, Z, rx=rx)
    base = m.stack.pop()
    m0 = len(m.parts)
    # iron leaf with two openings, a raised rim round it
    cut(m, O_IRN, lambda t: t.prism(arch(W, B, T, .15), .034, O_IRN, bev=0), lambda t: (t.prism(arch(.2, .1, T - .085, .11), .2, O_IRN, bev=0), t.box(0, -.37, 0, .4, .26, .2, O_IRN, bev=0)), bev=0, soft=43)
    cut(m, O_IRN, lambda t: t.prism(arch(W + .012, B - .006, T + .012, .155), .056, O_IRN, bev=0), lambda t: t.prism(arch(W - .026, B + .03, T - .026, .135), .2, O_IRN, bev=0), bev=.006, soft=43)
    # enamel door with the lit window
    cut(m, O_CRM, lambda t: t.prism(arch(W - .036, .035, T - .036, .13), .05, O_CRM, bev=0), lambda t: t.prism(arch(.196, .1, T - .085, .11), .2, O_CRM, bev=0), bev=.007, soft=43)
    cut(m, O_NIK, lambda t: t.prism(arch(.206, .09, T - .076, .116), .062, O_NIK, bev=0), lambda t: t.prism(arch(.188, .107, T - .093, .105), .2, O_NIK, bev=0), bev=.004, soft=43)
    m.prism(arch(.2, .1, T - .085, .11), .014, O_MIC, z=-.004, bev=0)
    for i in range(7):
        a = PI * (i + .5) / 7
        m.rod((.05 * C(a), .11 + .05 * S(a), .018), (.186 * math.copysign(abs(C(a)) ** .72, C(a)), min(T - .095, .115 + .27 * S(a) ** .6), .018), .0052, O_NIK, 6)
    m.tube([(.05 * C(PI * i / 10), .11 + .05 * S(PI * i / 10), .02) for i in range(11)], .006, O_NIK, n=6)
    m.tube([(.12 * C(PI * i / 11), .11 + .125 * S(PI * i / 11), .018) for i in range(12)], .0045, O_NIK, n=5)
    # belt between the doors, screws, the lower panel
    m.box(0, -.075, .008, 2 * W - .03, .085, .05, O_IRN, bev=.008); m.box(0, .012, .012, 2 * W - .05, .012, .056, O_NIK, bev=0); m.box(0, -.085, .012, 2 * W - .05, .012, .056, O_NIK, bev=0)
    for x in (-.225, -.1, .1, .225):
        screw(m, x, -.032, .033, .008, O_NIK, a=x * 9)
    # the closed back of it
    cut(m, O_IRN, lambda t: t.prism(arch(W - .012, B + .012, T - .012, .14), .012, O_IRN, z=-.026, bev=0), lambda t: (t.prism(arch(.18, .115, T - .1, .1), .2, O_IRN, bev=0), t.box(0, -.37, 0, .4, .26, .2, O_IRN, bev=0)), bev=0, soft=43)
    for s in (0, 1):  # the fire seen through the mica, from the front and from behind
        z = -.013 if s else .0045
        licks(m, .106, [(-.165, -.15, .22, -.115, .15), (-.115, -.06, .285, -.035, .16), (-.035, .03, .335, .055, .17), (.055, .085, .25, .115, .14), (.115, .15, .205, .165, .12)], z, O_MIH, back=bool(s))
    bowed(m, m0, bow)
    for q in range(m0, len(m.parts)):
        bm, mt, mm, sf = m.parts[q]
        m.parts[q] = (bm, mt, base @ mm, sf)
    m.at(cx, 0, Z, rx=rx)
    face = lambda x, z=0.: z - .95 * x * x
    # nickel hinges on one side, the tram's grab rail on the other with the oven's coil wound round it
    for y in (.09, .3):
        x = .262
        m.cyl(x + .012, y - .03, face(x) + .03, .012, .06, O_NIK, n=12, bev=.003); m.cyl(x + .012, y - .038, face(x) + .03, .007, .076, O_NIK, n=8)
        m.box(x - .035, y - .018, face(x - .035) + .024, .07, .036, .008, O_NIK, bev=0, ry=-.42); screw(m, x - .055, y, face(x - .05) + .03, .006, O_IRN)
    x = -.243; zf = face(x) + .075
    for y in (.06, .345):
        m.tube(curve([(x, y, face(x) + .015), (x, y, zf - .014), (x, y + (.018 if y < .2 else -.018), zf)], 2), .009, O_NIK, n=7); m.cyl(x, y, face(x) + .02, .019, .007, O_NIK, n=10, axis="z")
    m.rod((x, .06, zf), (x, .345, zf), .0075, O_NIK, 10)
    q = helix(.0155, .1, .3, 9, n=8)
    m.tube([(x + a, c, zf + b) for a, b, c in q], .0045, O_NIK, n=3)
    for y in (.052, .345):
        m.ball(x, y + .004, zf, .013, O_NIK, sub=1)
    # heat gauge on the belt
    m.cyl(0, -.036, .032, .04, .014, O_NIK, n=18, axis="z", bev=.004); m.cyl(0, -.036, .046, .032, .0015, O_CRM, n=16, axis="z")
    m.prism([(.031 * C(a), .031 * S(a)) for a in [PI * .02 * i for i in range(0, 13, 3)]] + [(.02 * C(a), .02 * S(a)) for a in [PI * .02 * i for i in range(12, -1, -3)]], .001, O_OXB, x=0, y=-.036, z=.0482, bev=0)
    for i in range(7):
        a = -.6 + i * .725
        m.at(0, -.036, .0482, rz=a); m.box(.025, -.0012, 0, .009, .0024, .001, DARK, bev=0); m.stack.pop()
    m.at(0, -.036, .049, rz=.9); m.box(.009, -.0016, 0, .034, .0032, .0015, O_OXB, bev=0); m.stack.pop(); m.cyl(0, -.036, .048, .005, .004, O_NIK, n=8, axis="z")
    # fire box behind the lower door: its walls, a grate and what burns there
    m.box(0, -.385, -.074, .42, .285, .012, O_IRN, bev=.005); m.box(0, -.385, -.03, .41, .018, .08, O_IRN, bev=0); m.box(0, -.118, -.03, .41, .018, .08, O_IRN, bev=0)
    for s in (-1, 1):
        m.box(s * .204, -.385, -.04, .014, .285, .075, O_IRN, bev=0)
    licks(m, -.37, [(-.196, -.17, -.16, -.12, -.23), (-.12, -.07, -.13, -.035, -.21), (-.035, .02, -.115, .06, -.2), (.06, .1, -.145, .135, -.22), (.135, .175, -.165, .196, -.25)], -.05, EMB)
    licks(m, -.37, [(-.16, -.13, -.23, -.085, -.29), (-.085, -.03, -.185, .0, -.27), (.0, .05, -.17, .09, -.28), (.09, .13, -.225, .16, -.31)], -.042, EMB_H)
    for i in range(5):
        m.ball(-.13 + i * .065, -.36 + .008 * (i % 2), -.022, .027, EMB_D if i % 3 else EMB, sub=1, bump=.3)
    for i in range(7):
        m.rod((-.15 + i * .05, -.372, .0), (-.15 + i * .05, -.315, .003), .005, O_IRN, 5)
    m.rod((-.165, -.315, .002), (.165, -.315, .002), .005, O_IRN, 6)
    # the step it stands on and is stepped on by: ribbed like a tram's, on two short cast feet
    m.prism([(-.21, -.02), (.21, -.02), (.2, .075), (.15, .1), (-.15, .1), (-.2, .075)], .016, O_IRN, y=-.425, axis="y", bev=.005)
    for i in range(5):
        m.box(0, -.411, .012 + i * .018, .36 - .012 * i * (i > 2), .005, .007, O_NIK, bev=0)
    for s in (-1, 1):
        m.tube(curve([(s * .2, -.40, -.05), (s * .225, -.445, -.035), (s * .235, -.49, -.03), (s * .25, -.512, -.02)], 2), .021, O_IRN, n=7, r2=.013); m.ball(s * .252, -.515, -.018, .02, O_IRN, sub=1, s=(1.1, .7, 1.2))
    # its back: ribs, a heat shield of walnut slats, the irons the hands hold
    for x in (-.15, .15):
        m.box(x, -.1, -.044 + face(x), .016, .185, .03, O_NIK, bev=.004)
    for y in (.17, .245):
        m.tube([(x, y, -.034 + face(x)) for x in (-.2, -.13, -.065, 0, .065, .13, .2)], .0055, O_NIK, n=6)
    for i in range(3):
        m.box(0, -.09 + i * .056, -.072, .37, .046, .014, O_WAL, bev=.004)
    m.stack.pop()
    bk = lambda y: Z - .055 + (y - 0) * math.tan(-rx) * -1
    for hx in (0, .26):
        for y in (.085, -.085):
            z1 = bk(y)
            m.tube(curve([(hx, y - (.03 if y > 0 else -.03), 0), (hx, y - (.008 if y > 0 else -.008), .004), (hx, y, .025), (hx, y, z1)], 2), .0095, O_NIK, n=6); m.cyl(hx, y, z1 - .008, .02, .012, O_NIK, n=10, axis="z", bev=.003)
        m.lathe(hx, -.062, 0, [(.013, .0), (.0145, .01), (.0168, .035), (.0175, .062), (.0168, .089), (.0145, .114), (.013, .124)], O_WAL, n=10)
        for y in (-.062, .055):
            m.cyl(hx, y, 0, .0165, .007, O_NIK, n=10)
    # flue: an elbow out of the shoulder, then straight up
    fx, fz = .285, bk(.4) - .02
    m.tube(curve([(.232, .315, bk(.315) - .01), (.24, .322, bk(.315) - .05), (fx - .008, .358, fz - .012), (fx, .41, fz), (fx, .57, fz)], 3), .034, O_IRN, n=13)
    for y in (.42, .565):
        m.cyl(fx, y, fz, .038, .014, O_NIK, n=18, bev=.004)
    m.cyl(fx, .58, fz, .030, .03, DARK, n=12)
    for i in range(3):
        a = i * 2.094 + .5
        m.rod((fx + .031 * S(a), .57, fz + .031 * C(a)), (fx + .036 * S(a), .625, fz + .036 * C(a)), .003, O_NIK, 5)
    # cowl on a pin at the back, lifted by the draft
    c = g.part("cowl", (fx, .625, fz - .04), dict(kind="open", axis="x", angle=-.6, when="fire"))
    c.lathe(0, -.004, .04, [(0, .012), (.054, 0), (.056, .006), (.03, .024), (.012, .032), (.008, .036), (.011, .044), (0, .053)], O_IRN, n=16); c.cyl(-.014, 0, 0, .005, .028, O_NIK, n=8, axis="x")
    # damper wheel on the side of the flue
    w = g.part("damper", (fx + .058, .49, fz), dict(kind="step", axis="x", angle=.785, time=.35))
    m.cyl(fx + .03, .49, fz, .01, .03, O_NIK, n=8, axis="x")
    w.torus(0, 0, 0, .046, .0075, O_OXB, n=16, k=5, axis="x"); w.cyl(-.006, 0, 0, .013, .014, O_NIK, n=10, axis="x", bev=.003)
    for i in range(4):
        w.rod((0, .01 * C(i * PI / 2), .01 * S(i * PI / 2)), (0, .042 * C(i * PI / 2), .042 * S(i * PI / 2)), .0045, O_NIK, 6)
    # the lower door, hinged along its foot
    hy, hz = -.365, .03
    hp = Vector((0, hy, hz)); hp.rotate(Matrix.Rotation(rx, 3, "X"))
    d = g.part("hatch", (cx, hp.y, Z + hp.z), dict(kind="open", axis="x", angle=1.42, when="fire"))
    d.at(0, 0, 0, rx=rx)
    base = d.stack.pop()
    n0 = len(d.parts)
    sq = lambda w, a, b, c: [(-w + c, a), (w - c, a), (w - c * .3, a + c * .3), (w, a + c), (w, b - c), (w - c * .3, b - c * .3), (w - c, b), (-w + c, b), (-w + c * .3, b - c * .3), (-w, b - c), (-w, a + c), (-w + c * .3, a + c * .3)]
    cut(d, O_NIK, lambda t: t.prism(sq(.21, .002, .268, .03), .03, O_NIK, bev=0), lambda t: t.prism(sq(.19, .022, .248, .022), .2, O_NIK, bev=0), bev=.004)
    cut(d, O_CRM, lambda t: t.prism(sq(.192, .02, .25, .022), .026, O_CRM, bev=0), lambda t: [t.prism([(x + .012 * C(a), .118 + .06 * S(a)) for a in [i * PI / 3 for i in range(6)]], .2, O_CRM, bev=0) for x in (-.1, -.05, 0, .05, .1)], bev=.004)
    d.box(0, .045, -.006, .27, .15, .006, EMB, bev=0)
    bowed(d, n0, lambda p: (p[0], p[1], p[2] - .95 * p[0] ** 2 + .004))
    for q in range(n0, len(d.parts)):
        bm, mt, mm, sf = d.parts[q]
        d.parts[q] = (bm, mt, base @ mm, sf)
    d.at(0, 0, 0, rx=rx)
    for s in (-1, 1):
        d.cyl(s * .1 - .025, 0, face(.1), .009, .05, O_NIK, n=10, axis="x", bev=.002)
        d.tube([(s * .05, .222, .015), (s * .05, .222, .046)], .006, O_NIK, n=8)
    d.rod((-.062, .222, .046), (.062, .222, .046), .006, O_NIK, 8)
    d.tube([(z, .222 + a, .046 + b) for a, b, z in helix(.0125, -.042, .042, 5, n=8)], .0043, O_NIK, n=3)
    d.stack.pop()


# ---------------------------------------------------------------- Electric Fence
F_RED = M_("b5281f", .34, .2, vary=.05, wear=.35, edge="f08a68")
F_COP = M_("d07a42", .3, .6, vary=.06, edge="ffc79a")
F_POR = M_("f3efe2", .22, .02, ao=.7, vary=.02, wear=.15, edge="ffffff")
F_IRN = M_("4c5257", .42, .5, edge="a0a9ad")
F_BRS = M_("d8a24c", .32, .6, edge="f8dc9c")
F_WAL = M_("6d3f24", .55, 0, vary=.15, streak=.2, edge="b98352")
F_COR = Mat("2a78d8", .3, glow=.7, wear=0, dirt=0, vary=.15, scale=9)
F_HOT = Mat("eafaff", .3, glow=1, wear=0, dirt=0, vary=.05)


def bell(m, x, y, z, s, mat, up=(0, 1, 0), n=8):
    """A porcelain insulator: two skirts and a groove for the wire at the top"""
    q = Vector((0, 1, 0)).rotation_difference(Vector(up)).to_matrix().to_4x4()
    m.stack.append(m.stack[-1] @ Matrix.Translation((x, y, z)) @ q)
    m.lathe(0, 0, 0, [(.004 * s, 0), (.014 * s, .001 * s), (.0085 * s, .011 * s), (.0128 * s, .012 * s), (.0065 * s, .023 * s), (.0088 * s, .029 * s), (0, .036 * s)], mat, n=n, soft=75)
    m.stack.pop()


@fused("arcrod+wiregun", muzzle=[0, .085, .555], L=dict(p=[0, -.03, .2]), junk=[[.05, .0, .1], [-.05, .0, .1], [0, .04, .5]], mag=[.06, .1, .02], off=[.16, .02, .0], act=[.055, .1, -.13], turn=.03,
       flash=dict(kind="star", col="#a8e4ff", size=.5), fx=[dict(kind="arc", at=[.115, .265, .2], to=[-.115, .265, .2], when="always", col="#9fdcff", n=2), dict(kind="arc", at=[.115, .25, .335], to=[-.115, .25, .335], when="fire", col="#cdf0ff", n=6), dict(kind="arc", at=[.115, .235, .47], to=[-.115, .235, .47], when="fire", col="#cdf0ff", n=6), dict(kind="spark", at=[0, .085, .53], when="fire", col="#ffd9a0", n=5)])
def electric_fence(g):
    m = g.body
    cy = .088
    # enamel bed: one casting that carries the coil, holds the three drums and runs down into the grip
    def bed(t):
        loft(t, along(spine([(-.15, .035, .03, .03), (-.1, .02, .034, .038), (0, .01, .032, .034), (.12, .0, .034, .032), (.3, .004, .033, .028), (.44, .014, .03, .024), (.5, .03, .026, .02)], 4), lambda z: oval(z[0], z[1], 16, .7)), F_RED)
        for z, w in ((.16, .026), (.475, .03)):  # yokes round the coil
            t.torus(0, cy, z, .046, w * .5, F_RED, n=24, k=10, axis="z"); t.box(0, .0, z, .05, .06, w, F_RED, bev=.006)
        for s in (-1, 1):  # rails the posts stand on
            t.tube(curve([(s * .03, .02, .13), (s * .062, .05, .17), (s * .066, .056, .32), (s * .062, .056, .46), (s * .036, .06, .49)], 5), .0135, F_RED, n=10)
            for z in (.2, .335, .47):
                t.tube([(s * .02, .005, z), (s * .066, .05, z)], .012, F_RED, n=8)
    cast(m, F_RED, bed, voxel=.004, smooth=5, tris=1300)
    # grip: walnut, swelling in the palm, a brass cap below
    loft(m, along([(.0 + a, b, .97, .2, (c, d)) for a, b, c, d in ((.006, .0, .02, .032), (.002, -.02, .0165, .0245), (-.006, -.045, .0185, .027), (-.012, -.075, .018, .026), (-.019, -.105, .0175, .027), (-.021, -.115, .0185, .029))], lambda z: oval(z[0], z[1], 12, .85)), F_WAL)
    loft(m, along([(.0 + a, b, .97, .2, (c, d)) for a, b, c, d in ((-.021, -.113, .019, .03), (-.0225, -.122, .019, .03), (-.0235, -.127, .015, .025))], lambda z: oval(z[0], z[1], 12, .85)), F_BRS)
    m.tube(curve([(0, -.018, .075), (0, -.05, .072), (0, -.068, .045), (0, -.058, .015), (0, -.045, .008)], 3), .0045, F_BRS, n=5); m.tube(curve([(0, -.015, .04), (0, -.032, .034), (0, -.048, .04)], 3), .0042, F_IRN, n=6, r2=.003)
    # a cream line along the enamel as on the trams, and a plate with a bolt on it
    for s in (-1, 1):
        ln = [(s * w, y, z) for z, y, w in ((-.142, .034, .0285), (-.12, .027, .0315), (-.1, .022, .0335), (-.065, .016, .0335), (-.03, .012, .0325), (.05, .006, .0335), (.12, .002, .0345), (.19, -.0, .0345), (.239, .0, .034))]
        m.tube(ln, .0022, F_POR, n=4)
        m.at(s * .0325, .001, .27, ry=s * PI / 2)
        m.prism([(.034 * C(a), .0155 * S(a)) for a in [2 * PI * k / 14 for k in range(14)]], .005, F_BRS, z=0, bev=0); m.prism([(.031 * C(a), .0128 * S(a)) for a in [2 * PI * k / 14 for k in range(14)]], .001, F_POR, z=.003, bev=0)
        m.prism([(-.022, -.001), (.002, .0075), (-.001, .0012), (.022, .002), (-.003, -.0078), (.0, -.0012)][::-1], .001, F_RED, z=.004, bev=0)
        m.stack.pop()
    # the coil: a glass tube with a hot thread in it, bare copper wound over it, porcelain at both ends
    m.lathe(0, cy, .14, [(.0, 0), (.026, 0), (.026, .36), (0, .36)], F_COR, n=16, axis="z")
    m.tube(helix(.036, .185, .452, 8, y=cy, n=12), .0062, F_COP, n=4)
    for z, d in ((.158, 1), (.477, 1)):
        m.lathe(0, cy, z - .018, [(.027, 0), (.04, .002), (.041, .01), (.034, .018), (.041, .026), (.04, .034), (.027, .036)], F_POR, n=17, axis="z")
    m.lathe(0, cy, .492, [(.024, 0), (.034, .004), (.031, .014), (.024, .02), (.031, .026), (.027, .036), (.019, .041), (.024, .047), (.0225, .06), (.0145, .06), (.0125, .03)], F_POR, n=16, axis="z"); m.cyl(0, cy, .515, .014, .006, F_HOT, n=10, axis="z")
    m.torus(0, cy, .548, .0245, .004, F_COP, n=16, k=5, axis="z")
    # hub plates that hold the drums' pins
    for z in (-.062, .118):
        cut(m, F_BRS, lambda t: t.prism([(C(PI / 2 + i * PI / 9) * (.062 + .026 * C(3 * i * PI / 9)), cy + S(PI / 2 + i * PI / 9) * (.062 + .026 * C(3 * i * PI / 9))) for i in range(18)], .007, F_BRS, z=z, bev=0), lambda t: t.cyl(0, cy, z - .02, .027, .04, F_BRS, n=12, axis="z"), bev=0)
    for i in range(3):
        a = PI / 2 + i * 2 * PI / 3
        x, y = .067 * C(a), cy + .067 * S(a)
        for z in (-.07, .1215):
            m.cyl(x, y, z, .011, .0055, F_IRN, n=6, axis="z", bev=.0015)
        w = g.part(f"drum{i}", (x, y, .028), dict(kind="spin", axis="z", idle=.12 * (-1) ** i, fire=3 * (-1) ** i))
        for s in (-1, 1):
            w.lathe(0, 0, s * .072 - .0045, [(.008, 0), (.043, 0), (.0455, .003), (.0455, .006), (.043, .009), (.008, .009)], F_POR, n=16, axis="z")
            for k in range(3):
                b = k * 2 * PI / 3
                w.cyl(.024 * C(b), .024 * S(b), s * .077 - .0006, .0072, .0012, DARK, n=6, axis="z")
        w.lathe(0, 0, -.069, [(.03, 0)] + [(.0318 + .0062 * (j % 2), .008 + .0122 * j) for j in range(11)] + [(.03, .138)], F_COP, n=14, axis="z", soft=34)
    # posts: iron rods that lean out, two insulators on each, bare wire from one to the next and back to the drums
    P = {}
    for s in (-1, 1):
        for i, z in enumerate((.2, .335, .47)):
            a, b = Vector((s * .066, .058, z)), Vector((s * .118, .262 - .014 * i, z))
            u = (b - a).normalized()
            m.rod(a, a.lerp(b, .99), .0052, F_IRN, 6, r2=.0042); m.cyl(*a, .0105, .009, F_BRS, n=6, bev=.002)
            for q, t in enumerate((.5, .97)):
                p = a.lerp(b, t); bell(m, *p, 1.12, F_POR, u); P[s, i, q] = p + u * .0265
        for q in (0, 1):
            y0 = .12 if q else .09
            pts = [(s * (.034 if q else .088), .168 if q else .074, .08)] + [tuple(P[s, i, q]) for i in range(3)]
            line = []
            for a, b in zip(pts, pts[1:]):
                line += [tuple(Vector(a).lerp(Vector(b), t) - Vector((0, .012 * 4 * t * (1 - t), 0))) for t in (0, .25, .5, .75)]
            m.tube(line + [pts[-1]], .0024, F_COP, n=3)
            for i in range(3):
                p = P[s, i, q]; m.cyl(p.x, p.y - .0026, p.z, .0094, .0052, F_COP, n=9, cap=False)
    # the clockwork that ticks: a small case at the back, its face toward the one who holds it
    y0, z0 = .062, -.125
    m.prism([(-.042, 0), (.042, 0), (.024, .115), (.0, .128), (-.024, .115)], .042, F_RED, y=y0, z=z0, bev=.005); m.box(0, y0 - .012, z0, .1, .016, .056, F_BRS, bev=.004)
    m.prism([(-.031, .012), (.031, .012), (.0185, .103), (-.0185, .103)], .003, F_POR, y=y0, z=z0 - .0225, bev=.001)
    for i in range(6):
        m.box(0, y0 + .03 + i * .012, z0 - .0243, .02 - .002 * i, .0018, .001, DARK, bev=0)
    for i in range(3):
        m.box(0, y0 + .028 + i * .017, z0 + .0205, .04 - .006 * i, .006, .003, F_BRS, bev=.001)
    t = g.part("arm", (0, y0 + .02, z0 - .029), dict(kind="swing", axis="z", angle=.55, time=.5), )
    g.parts[-1][2]["also"] = dict(kind="lag", axis="z", angle=.5)
    t.rod((0, -.004, 0), (0, .165, 0), .0028, F_BRS, 6); t.cyl(0, 0, -.004, .008, .008, F_BRS, n=10, axis="z", bev=.002)
    t.prism([(-.009, .112), (.009, .112), (.0135, .134), (-.0135, .134)], .011, F_BRS, bev=.002)
    # its winding key
    m.cyl(.03, y0 + .035, z0, .0045, .026, F_BRS, n=8, axis="x")
    for s in (-1, 1):
        m.torus(.061, y0 + .035, z0 + s * .011, .0095, .0035, F_BRS, n=8, k=4, axis="x")


# ---------------------------------------------------------------- Double Scattergun
S_NIK = M_("c9cbc6", .26, .6, vary=.05, edge="fbfaf2")
S_NID = M_("8f9698", .34, .6, vary=.06, edge="d8dcda")
S_WAL = M_("96552a", .34, 0, vary=.2, scale=24, streak=.3, edge="dca468")
S_WAD = M_("5e3519", .6, 0, vary=.12, edge="94602f")
S_BLU = M_("1f45b8", .22, .15, vary=.05, wear=.1, edge="7fa0ff")
S_STL = M_("3d4c66", .28, .6, vary=.08, edge="9fb2cc")
S_GLD = M_("e2b04e", .28, .6, edge="ffe6a0")


def checker(m, pt, nu, nv, mat, r=.0011, seg=3):
    """Checkering: two sets of fine ridges crossing on a surface pt(u, v), with a border"""
    line = lambda a, b: m.tube([pt(a[0] + (b[0] - a[0]) * i / seg, a[1] + (b[1] - a[1]) * i / seg) for i in range(seg + 1)], r, mat, n=3)
    for i in range(-nv, nu):
        for s in (0, 1):
            a, b = i / nu, (i + nv) / nu
            va, vb = 0., 1.
            if a < 0:
                va, a = -a / (b - a), 0.
            if b > 1:
                vb, b = va + (1 - va) * (1 - a) / (b - a), 1.
            if vb - va > .06:
                line((a, va if s else 1 - va), (b, vb if s else 1 - vb))


@fused("scattergun+scattergun", muzzle=[[.022, .05, .63], [-.022, .05, .63]], sight=[0, .104, .02], butt=[0, -.055, -.345], L=dict(p=[0, -.039, .23]), junk=[[.045, -.01, .3], [-.045, -.01, .3], [0, -.045, .37]], mag=[.03, .03, .1], off=[.12, -.08, -.04], act=[.0, -.08, .06],
       flash=dict(kind="fan", col="#ffd98a", size=.95), fx=[dict(kind="spark", at=[0, .03, .63], when="fire", col="#ffd070", n=10), dict(kind="smoke", at=[0, .04, .62], when="fire", col="#c8c4ba", n=6), dict(kind="smoke", at=[0, .05, .1], when="reload", col="#c8c4ba", n=3)])
def double_scattergun(g):
    m = g.body
    by = .035
    # stock: slim at the wrist, a high comb, a deep belly, its end hollowed to the shoulder
    keys = [(-.318, .036, -.117, .0195), (-.265, .038, -.1, .0225), (-.21, .037, -.078, .0238), (-.15, .031, -.052, .023), (-.095, .022, -.032, .0205), (-.045, .025, -.024, .0205), (.0, .04, -.022, .0235), (.045, .056, -.022, .027)]
    st = [(z, t, q[0], q[1]) for z, t, _, _, q in spine(keys, 3)]
    hollow = lambda y: -.316 - 4.6 * (y + .035) ** 2 - (9 * (y + .07) ** 2 if y < -.07 else 0)

    def wood(z, a, off=0.):
        """A point on the skin of the stock: a turns round it from the holder's left, up is a quarter"""
        for A, B in zip(st, st[1:]):
            if A[0] <= z <= B[0] + 1e-9:
                k = (z - A[0]) / (B[0] - A[0])
                t, b, w = (A[j] + (B[j] - A[j]) * k for j in (1, 2, 3))
                break
        h = (t - b) / 2
        c, q = math.copysign(abs(C(a)) ** .9, C(a)), math.copysign(abs(S(a)) ** .9, S(a))
        y = (t + b) / 2 + (h + off) * q
        k = max(0, min(1, (-.2 - z) / .118)) ** 2
        return ((w + off) * c * (1 - .3 * max(0, q)), y, z + k * (hollow(y) + .318))
    loft(m, [[wood(z, 2 * PI * i / 16) for i in range(16)] for z, *_ in st[:-2]], S_WAL)
    # butt plate: a nickel crescent whose toe curls back into a scroll
    pts = [(0, y, hollow(y) - .003) for y in (.043, .025, .0, -.03, -.06, -.088, -.11)]
    pts += curve([pts[-1], (0, -.128, -.354), (0, -.144, -.37), (0, -.15, -.392), (0, -.138, -.411), (0, -.119, -.409), (0, -.112, -.394), (0, -.12, -.386)], 2)[1:]
    N = len(pts) - 1
    rr = []
    for i, p in enumerate(pts):
        t = i / N
        d = (Vector(pts[min(N, i + 1)]) - Vector(pts[max(0, i - 1)])).normalized()
        k = max(0, -.09 - p[1]) if i < 7 else .02 + .03 * (i - 6) / (N - 6)
        f, w, h = Vector((0, d.z, -d.y)), .0165 + .006 * S(PI * min(1, max(0, (.045 - p[1]) / .16))) * (i < 7) - .15 * k, .0078 - .05 * k
        rr.append([tuple(Vector(p) + Vector((u * w, 0, 0)) + f * (v * h)) for u, v in oval(1, 1, 10, .7)])
    loft(m, rr, S_NIK)
    m.ball(0, -.1245, -.3925, .0095, S_GLD, sub=1, s=(1.2, 1, 1))
    for s in (-1, 1):
        X = lambda a: a if s > 0 else PI - a
        # a carved bead that sweeps from the wrist down to the toe, and a gold oval for a name
        m.tube([wood(z, X(a), .0004) for _, a, z in curve([(0, .75, -.1), (0, .62, -.13), (0, .3, -.165), (0, -.1, -.2), (0, -.42, -.24), (0, -.6, -.285), (0, -.68, -.316)], 2)], .0032, S_WAL, n=4, r2=.0022)
        ring = [wood(-.262 + .017 * C(k * PI / 6), X(.42 + .24 * S(k * PI / 6)), .0008) for k in range(12)]
        m.faces(ring, [tuple(range(12)) if s < 0 else tuple(range(12))[::-1]], S_GLD); m.tube(ring, .0014, S_GLD, n=3, closed=True)
        # checkering round the wrist
        pt = lambda u, v, off=.0009: wood(-.1 + .078 * u, X(-.95 + 1.75 * v), off)
        vs = [pt(i / 6, j / 5, .0005) for i in range(7) for j in range(6)]
        fs = [(i * 6 + j, i * 6 + 6 + j, i * 6 + 7 + j, i * 6 + 1 + j) for i in range(6) for j in range(5)]
        m.faces(vs, fs if s < 0 else [f[::-1] for f in fs], S_WAD)
        checker(m, pt, 5, 4, S_WAL, seg=2)
        m.tube([pt(a, b, .001) for a, b in ((0, 0), (.5, 0), (1, 0), (1, .5), (1, 1), (.5, 1), (0, 1), (0, .5))], .0017, S_WAL, n=4, closed=True)
    # action: nickel, square-shouldered, growing into the round breech the barrels turn on
    loft(m, along(spine([(.025, .016, .0285, .039), (.06, .02, .031, .043), (.085, .028, .036, .048)], 2), lambda z: oval(z[0], z[1], 20, .6)), S_NIK)
    m.lathe(0, by, .07, [(.03, 0), (.052, .002), (.0585, .014), (.062, .016), (.062, .021), (.0595, .0225)], S_NIK, n=24, axis="z"); m.lathe(0, by, .0925, [(.0595, 0), (.0605, .002), (.0605, .02), (.0595, .022)], S_BLU, n=24, axis="z")
    m.lathe(0, by, .1145, [(.0595, 0), (.062, .0015), (.062, .0065), (.0585, .0085), (.0535, .0095), (.0535, .004), (.0, .004)], S_NIK, n=24, axis="z")
    for i in range(9):
        a = 2 * PI * i / 9 + .2
        m.ball(.0603 * C(a), by + .0603 * S(a), .1035, .0028, S_GLD, sub=1, s=(1, 1, 1.6))
    # side plates: nickel, a drop of royal blue enamel in each, gold scrolls through it
    ol = curve([(0, .062, .078), (0, .064, .045), (0, .05, .0), (0, .028, -.045), (0, .006, -.088), (0, -.012, -.05), (0, -.024, -.005), (0, -.026, .045), (0, -.018, .078)], 2)
    mid = (.034, .021)
    for s in (-1, 1):
        x0 = s * .0285
        m.prism([(p[2], p[1]) for p in ol], .011, S_NIK, x=x0, axis="x", bev=.0025)
        small = [(mid[0] + (p[2] - mid[0]) * .8, mid[1] + (p[1] - mid[1]) * .74) for p in ol]
        m.prism(small, .0024, S_BLU, x=x0 + s * .0052, axis="x", bev=0)
        X = x0 + s * .0067
        m.tube([(X - s * .0006, y, z) for z, y in small], .0018, S_GLD, n=3, closed=True)
        X += s * .0004
        coil = lambda cz, cy, r, a0, k, n=11: [(cz + r * (1 - .085 * i) * C(a0 + k * i * .8), cy + r * (1 - .085 * i) * S(a0 + k * i * .8)) for i in range(n)]
        for w, vine in ((.0017, curve([(0, y, z) for z, y in ((-.06, .013), (-.035, .001), (-.004, -.007), (.022, -.004), (.0364, .0029))], 3)), (.0017, [(0, y, z) for z, y in coil(.047, .021, .021, -2.1, 1, 11)]), (.0015, [(0, .0045, -.045)] + [(0, y, z) for z, y in coil(-.022, .018, .0115, -1.9, 1, 8)]), (.0013, [(0, y, z) for z, y in coil(.018, .044, .0085, .6, 1, 8)])):
            m.tube([(X, y, z) for _, y, z in vine], w, S_GLD, n=3, r2=w * .7)
        m.cyl(x0 - (-.0045 if s > 0 else .0075), .0085, -.068, .0042, .003, S_GLD, n=8, axis="x", bev=.001)
    # one trigger, broad and gold
    m.tube(curve([(0, -.012, .035), (0, -.034, .03), (0, -.05, .017), (0, -.056, .021)], 4), .0052, S_GLD, n=5, r2=.0035)
    # two hammers on one pin
    h = g.part("hammers", (0, .03, .012), dict(kind="swing", axis="x", angle=.62, time=.25))
    h.cyl(-.043, 0, 0, .0045, .086, S_GLD, n=8, axis="x", bev=.001)
    for s in (-1, 1):
        x = s * .0385
        loft(h, along(spine([(.0, -.008, .004, .011), (-.001, .012, .0042, .0095), (-.006, .03, .004, .0085), (-.002, .045, .0045, .0085), (.012, .053, .005, .0075), (.02, .05, .005, .0065)], 2), lambda z: [(x + a, b) for a, b in oval(z[0], z[1], 8, .7)]), S_NIK)
        h.tube([(x + a, b, c) for a, b, c in curve([(0, .042, -.006), (0, .054, -.018), (0, .058, -.032), (0, .068, -.04)], 3)], .0042, S_NIK, n=5, r2=.0028)
    # the break lever: one long S that is the guard behind and a scroll to pull in front
    lv = g.part("lever", (0, -.024, .098), dict(kind="open", axis="x", angle=-.7, when="reload"))
    P = [(.034, -.05, .0045, .003), (.043, -.053, .0055, .0038), (.05, -.043, .006, .0045), (.044, -.029, .0072, .0052), (.026, -.024, .0085, .006), (.006, -.034, .0098, .0068), (-.02, -.062, .0105, .0068), (-.056, -.082, .01, .006), (-.096, -.078, .009, .0052), (-.126, -.055, .008, .0046), (-.136, -.028, .0072, .004), (-.126, -.01, .006, .0036), (-.114, -.014, .005, .003), (-.116, -.024, .004, .0028)]
    loft(lv, along(spine(P, 3), lambda z: oval(z[0], z[1], 8, .85)), S_NIK)
    lv.prism([(-.012, .008), (.012, .008), (.014, -.02), (.0, -.04), (-.014, -.02)][::-1], .014, S_NIK, axis="x", bev=.003); lv.cyl(-.0105, .0, .0, .007, .021, S_GLD, n=10, axis="x", bev=.0015)
    lv.ball(0, -.0405, .036, .0085, S_GLD, sub=1); lv.ball(0, -.0215, -.1235, .0065, S_GLD, sub=1)
    # fore end: a walnut trough the barrels turn in, checkered, with a nickel ring at its tip
    arc = lambda r, a: (r * C(a), by + r * S(a))
    A0, A1 = PI * 1.03, PI * 1.97
    rf = lambda z, a, off=0.: arc(.0615 + .0035 * C((z - .185) / .175 * PI * .8) + .003 * S((a - A0) / (A1 - A0) * PI) + off, a)
    rr = []
    for z in (.126, .159, .193, .226, .26, .293, .327, .36):
        rr.append([(*rf(z, a), z) for a in [A0 + (A1 - A0) * i / 16 for i in range(17)]] + [(*arc(.0525, a), z) for a in [A1 - (A1 - A0) * i / 6 for i in range(7)]])
    loft(m, rr, S_WAL, soft=50)
    for s in (-1, 1):
        fp = lambda u, v, off=.0014: (*rf(.152 + .156 * u, (A0 if s < 0 else A1) - s * (A1 - A0) * (2 + 5 * v) / 16, off), .152 + .156 * u)
        vs = [fp(i / 6, j / 5, .0006) for i in range(7) for j in range(6)]
        fs = [(i * 6 + j, i * 6 + 6 + j, i * 6 + 7 + j, i * 6 + 1 + j) for i in range(6) for j in range(5)]
        m.faces(vs, fs if s > 0 else [f[::-1] for f in fs], S_WAD)
        checker(m, fp, 8, 4, S_WAL, seg=2)
        m.tube([fp(a, b, .001) for a, b in ((0, 0), (.33, 0), (.67, 0), (1, 0), (1, .5), (1, 1), (.67, 1), (.33, 1), (0, 1), (0, .5))], .0019, S_WAL, n=4, closed=True)
    m.lathe(0, by, .358, [(.0515, 0), (.0625, .001), (.0635, .008), (.0605, .0095), (.0605, .0195), (.0635, .021), (.0625, .027), (.0515, .028)], S_NIK, n=24, axis="z"); m.lathe(0, by, .3675, [(.0605, 0), (.0613, .001), (.0613, .009), (.0605, .01)], S_BLU, n=24, axis="z")
    m.box(0, by + .062, .366, .006, .007, .014, S_NIK, bev=.0015); m.ball(0, by + .0705, .373, .0042, S_GLD, sub=1)
    cut(m, S_NIK, lambda t: t.box(0, by + .06, .078, .026, .013, .008, S_NIK, bev=0), lambda t: t.box(0, by + .0675, .078, .006, .02, .03, S_NIK, bev=0), bev=.001)
    # four barrels in a diamond, joined by collars, turning a quarter round
    b = g.part("barrels", (0, by, .122), dict(kind="step", axis="z", angle=PI / 2, time=.22))
    L = .5
    for i in range(4):
        x, y = .0285 * C(i * PI / 2), .0285 * S(i * PI / 2)
        b.cyl(x, y, 0, .0185, L - .03, S_STL, n=12, axis="z", r2=.0172, cap=False)
        b.lathe(x, y, L - .034, [(.0172, 0), (.0195, .003), (.0182, .011), (.0185, .024), (.0202, .029), (.0198, .036), (.0138, .037), (.013, .014)], S_NIK, n=11, axis="z"); b.cyl(x, y, L - .022, .0132, .001, DARK, n=10, axis="z")
    b.cyl(0, 0, 0, .0125, L - .01, S_NIK, n=8, axis="z"); b.lathe(0, 0, L - .012, [(.0115, 0), (.0115, .012), (.0085, .02), (.0, .026)], S_GLD, n=10, axis="z")
    lobe = lambda r, q: [((r + q * C(4 * a)) * C(a), (r + q * C(4 * a)) * S(a)) for a in [2 * PI * i / 24 for i in range(24)]]
    for z in (.3, .425):
        b.prism(lobe(.0383, .0128), .02, S_NIK, z=z, bev=0); b.prism(lobe(.0388, .0133), .01, S_BLU, z=z, bev=0)
