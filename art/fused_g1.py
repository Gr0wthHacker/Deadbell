"""Fused guns that play: a loudspeaker that listens to itself, a singing shell with a flame for a tongue, two lilies in a vase, a record with teeth, a whole brass section."""
from fuse_lib import *

DARK = Mat("0b0b0f", .9, wear=0, dirt=0, vary=0)


def G(c, k=1., **o):
    """Something that gives light"""
    return Mat(c, .4, glow=k, **{**dict(wear=0, dirt=0, vary=0), **o})


def frames(P):
    """Directions along a line that do not twist: (across, up, ahead) at each point. Across is what points up at its start"""
    P = [Vector(p) for p in P]
    out, u = [], None
    for i in range(len(P)):
        t = (P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        if u is None:
            u = Y - t * t.y if abs(t.y) < .93 else -Z - t * (-t.z)
        u = (u - t * t.dot(u)).normalized()
        out.append((u, t.cross(u), t))
    return P, out


def horn(m, path, rf, outer, inner, n=24, wall=.0025, deep=.35, shape=None, cap=DARK, soft=70):
    """A bell along a line, open at its far end. rf(t): how wide. shape(t, a): (times wider, further ahead) round the rim, for petals. deep: how far in one can look"""
    P, F = frames(path)
    N = len(P) - 1

    def row(i, dr):
        t = i / N
        u, w, d = F[i]
        o = []
        for j in range(n):
            a = 2 * PI * j / n
            k, z = shape(t, a) if shape else (1, 0)
            o.append(P[i] + (u * cos(a) + w * sin(a)) * max(.001, rf(t) * k + dr) + d * z)
        return o
    A = [row(i, 0) for i in range(N + 1)]
    k0 = max(1, int(deep * N))
    B = [row(i, -wall) for i in range(k0, N + 1)]
    q = lambda r, i, j: r * n + j % n
    vs = [p for r in A for p in r]
    m.faces(vs, [(q(i, i, j) if 0 else i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(N) for j in range(n)] + [tuple(range(n))[::-1]], outer, soft=soft)
    B = [A[N]] + B[::-1]
    vs = [p for r in B for p in r]
    m.faces(vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(B) - 1) for j in range(n)], inner, soft=soft)
    if cap:
        e = B[-1]
        m.faces(list(e), [tuple(range(n))], cap)
    return A


def rim(m, row, r, mat, k=5):
    m.tube(row, r, mat, n=k, closed=True)


def ribbed(m, path, r0, r1, mat, n=9, per=2):
    """A neck of rings: a tube that swells and narrows from point to point"""
    P, F = frames(path)
    vs = [P[i] + (F[i][0] * cos(2 * PI * j / n) + F[i][1] * sin(2 * PI * j / n)) * (r1 if i % per else r0) for i in range(len(P)) for j in range(n)]
    N = len(P)
    m.faces(vs, [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(N - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range(N * n - n, N * n))], mat, soft=30)


def egg(z, x, y, a, b, n=20, p=2.6):
    return [(x + u, y + v, z) for u, v in oval(a, b, n, p)]


def star(r, k=.42, n=5, a0=PI / 2):
    return [((r if i % 2 == 0 else r * k) * cos(a0 + PI * i / n), (r if i % 2 == 0 else r * k) * sin(a0 + PI * i / n)) for i in range(2 * n)]


# ================================================================ Feedback: a loudspeaker with its own microphone in front of it
CAB = M("23263a", .34, .12, edge="737b90")
SILV = M("cfd6dc", .26, .5, edge="ffffff")
SILD = M("7c868f", .36, .5, edge="d3dbe0")
TANG = M("f07a2c", .8, 0, vary=.12, scale=60, edge="ffa862")
TAND = M("b94f16", .85, 0, vary=.1, scale=40)
RUBB = M("2a2b33", .7, 0, edge="666a78")
DIALF = M("f6ecd2", .4, 0, vary=.02)
REDP = M("d8322a", .4, 0)
VIO, VIOH, AMBG = G("8a4dff", .75), G("e2ccff", 1), G("ff9a3c", 1)
FX, FY = .05, .035


@fused("arcrod+gramophone", muzzle=[FX, FY, .44], L=dict(p=[FX, -.078, .13]), mag=[.05, .14, -.05], off=[.16, .1, -.05], act=[-.115, -.05, .02],
       junk=[[.128, .03, -.1], [-.02, -.045, -.1], [.05, -.04, -.12]],
       flash=dict(kind="ring", col="#b07cff", size=.7),
       fx=[dict(kind="arc", at=[FX, FY + .02, .2], to=[FX, FY, .32], when="always", col="#c9a0ff", n=2), dict(kind="arc", at=[FX + .06, FY + .1, .2], to=[FX - .02, FY, .34], when="fire", col="#ecdcff", n=8), dict(kind="glow", at=[FX, FY, .22], when="always", col="#8a4dff", n=3)])
def feedback(g):
    """The loudspeaker plays into the microphone, the microphone feeds the loudspeaker, and round it goes until the air between them burns violet."""
    b = g.body
    # the amplifier: a black lacquered teardrop
    S = [(FX, .02, -.205, .02, .018), (FX, .02, -.18, .045, .042), (FX, .02, -.12, .066, .06), (FX, .022, -.04, .074, .066), (FX, .03, .04, .076, .072), (FX, FY, .1, .085, .085)]
    loft(b, S, CAB, n=20, p=2.7, step=2)

    for z, a, c in ((-.15, .059, .054), (-.004, .078, .0715), (.072, .0835, .082)):
        rim(b, egg(z, FX, .021 if z < .05 else .033, a, c, 20, 2.7), .0044, SILV, 3)
    b.lathe(FX, .02, -.226, [(0, 0), (.008, .001), (.011, .006), (.008, .013), (.022, .022)], SILV, n=12, axis="z")
    # tangerine cloth behind bars on both cheeks
    for s in (1,):
        x = FX + s * .0745
        P = line([(-.128, .02), (-.11, .053), (-.07, .06), (-.03, .056), (-.017, .02), (-.03, -.016), (-.07, -.02), (-.11, -.014), (-.128, .02)], 2)[:-1]
        with b.at(x - s * .001, 0, 0, ry=s * .06):
            plate(b, P, .008, TANG, bev=.001)
            b.tube([(s * .0035, v, u) for u, v in P], .003, SILV, n=4, closed=True)
            for k in range(4):
                z = -.107 + k * .024
                b.tube([(s * .005, .02 - .034, z), (s * .0062, .02, z), (s * .005, .056, z)], .0022, SILV, n=4)
    # the driver: a magnet, a basket with long windows, the cone's tangerine back behind them
    b.lathe(FX, FY, .082, [(.05, 0), (.062, .002), (.064, .008), (.064, .024), (.06, .03), (.045, .031)], SILD, n=18, axis="z")
    b.lathe(FX, FY, .108, [(.046, 0), (.066, .02), (.104, .052), (.137, .083)], TAND, n=18, axis="z")
    for i in range(8):
        a = 2 * PI * (i + .5) / 8
        u = Vector((cos(a), sin(a), 0))
        c = Vector((FX, FY, 0))
        strap(b, [c + u * .056 + Z * .1, c + u * .085 + Z * .122, c + u * .124 + Z * .162, c + u * .152 + Z * .198], keys((0, .026), (.5, .014), (1, .03)), .006, CAB, side=(-sin(a), cos(a), 0), k=5)
    b.lathe(FX, FY, .19, [(.136, 0), (.158, .001), (.1625, .005), (.1625, .016), (.158, .022), (.148, .0235), (.141, .02), (.1385, .012), (.1385, .004)], SILV, n=28, axis="z")
    for i in range(8):
        a = 2 * PI * i / 8
        b.cyl(FX + .1505 * cos(a), FY + .1505 * sin(a), .212, .0055, .0032, SILD, n=6, axis="z")
    c = g.part("cone", (FX, FY, .13), dict(kind="slide", by=[0, 0, .016], back=.16))
    c.lathe(0, 0, 0, [(.1385, .066), (.133, .074), (.126, .075), (.12, .068), (.117, .063), (.085, .035), (.06, .017), (.036, .004)], TANG, n=24, axis="z")
    c.torus(0, 0, .0665, .127, .0066, RUBB, n=24, k=4, axis="z")
    for r, z in ((.1, .0502), (.08, .0325), (.06, .0185)):
        c.torus(0, 0, z, r, .0022, TAND, n=18, k=3, axis="z")
    c.torus(0, 0, .006, .0415, .004, SILV, n=18, k=4, axis="z")
    c.lathe(0, 0, .003, [(.041, 0), (.0375, .012), (.027, .022), (.014, .0275), (0, .029)], VIO, n=18, axis="z")
    c.lathe(0, 0, .0245, [(.017, 0), (.012, .0055), (0, .0082)], VIOH, n=12, axis="z")
    # the arm: from under the driver forward, ribbed like a swan's neck of steel, up to the microphone
    A = curve([(FX, -.045, .02), (FX, -.078, .075), (FX, -.086, .14), (FX, -.108, .2), (FX, -.142, .26), (FX, -.138, .325), (FX, -.095, .362), (FX, -.055, .372)], 5)
    b.tube(A[:5], .0125, SILD, n=7)
    b.tube(A[12:19], .0125, SILD, n=8)
    b.lathe(FX, -.03, .03, [(.02, -.05), (.026, -.045), (.03, -.02), (.03, 0)], CAB, n=14)
    ribbed(b, curve([A[17], A[20], A[23], A[26], A[29], A[32], A[34]], 4), .0112, .0175, SILV, n=8)
    strap(b, A[4:13:2], .034, .034, RUBB, k=10)
    for i in (4, 12):
        d = Vector(A[i + 1]) - Vector(A[i])
        ring(b, A[i], d, .0165, .0035, SILV, n=12, k=4)
    for i in (6, 8, 10):
        d = Vector(A[i + 1]) - Vector(A[i])
        ring(b, A[i], d, .0166, .0024, TANG, n=10, k=3)
    # the microphone, all ribs, hung in a yoke
    mz = .372
    for s in (1, -1):
        strap(b, curve([(FX, -.056, mz), (FX + s * .05, -.05, mz), (FX + s * .083, -.015, mz), (FX + s * .088, FY, mz)], 2), .013, .007, SILV, side=Z, k=8)
        boss(b, FX + s * .084, FY, mz, [(.013, 0), (.013, .008), (.009, .013), (0, .014)], SILD, s=s, n=12)
        boss(b, FX + s * .097, FY, mz, [(.006, 0), (.0055, .006), (0, .008)], TANG, s=s, n=8)
    m = g.part("mike", (FX, FY, mz), dict(kind="swing", axis="x", angle=-.13, time=.4))
    R = .074
    m.ball(0, 0, 0, R * .9, DARK, sub=2, s=(1, 1, .66))
    for i in range(8):
        y = -.0605 + i * .0173
        r = math.sqrt(R * R - y * y)
        P = [(r * cos(2 * PI * k / 12), y, r * .72 * sin(2 * PI * k / 12)) for k in range(12)]
        m.tube(P, .0044, SILV, n=4, closed=True)
    # one broad band over the top, three fins on its brow
    B = [(0, R * 1.02 * cos(a), R * .76 * sin(a)) for a in [2 * PI * k / 12 for k in range(12)]]
    strap(m, B[1:6], .02, .005, SILV, k=6)
    strap(m, B[7:12], .02, .005, SILV, k=6)
    P = [(R * 1.03 * cos(2 * PI * k / 20), R * 1.03 * sin(2 * PI * k / 20), 0) for k in range(20)]
    m.tube(P, .0062, SILD, n=5, closed=True)
    m.lathe(0, R * 1.0, 0, [(.014, 0), (.014, .01), (.009, .016), (.006, .028)], SILD, n=12)
    m.prism(star(.013, .45, 5), .004, TANG, z=R * .765, bev=.0008)
    # the cable coils home over the valves
    C = curve([(FX, FY + R + .026, mz), (FX + .01, .165, .368), (FX + .03, .212, .318), (FX + .045, .232, .235), (FX + .052, .222, .14), (FX + .046, .182, .055), (FX + .036, .13, .005), (FX + .03, .094, -.012)], 10)
    P, F = frames(C)
    T = 21
    N = T * 6
    co = []
    for i in range(N + 1):
        t = i / N * (len(P) - 1)
        k = min(len(P) - 2, int(t))
        p = P[k].lerp(P[k + 1], t - k)
        e = min(1, i / 14, (N - i) / 14)
        a = 2 * PI * i / 6
        co.append(p + (F[k][0] * cos(a) + F[k][1] * sin(a)) * .0135 * e)
    b.tube(co,   .0046, TANG, n=3)
    b.lathe(FX + .03, .082, -.012, [(.014, 0), (.014, .006), (.0095, .009), (.0095, .02), (.006, .024)], SILV, n=12)
    # valves on the roof, each a little taller
    for i, (z, h, r) in enumerate(((-.138, .036, .0125), (-.1, .046, .0145), (-.057, .058, .017))):
        y = (.074, .082, .087)[i]
        b.lathe(FX, y - .008, z, [(r + .005, 0), (r + .005, .01), (r + .002, .013), (r * .8, .014)], SILD, n=10)
        v = g.part(f"valve{i}", (FX, y + .006, z), dict(kind="beat", size=.05))
        v.lathe(0, 0, 0, [(r * .85, 0), (r * .8, h * .1), (r * 1.18, h * .42), (r * 1.18, h * .56), (r * .82, h * .72)], G("ff8a2e", .62), n=10)
        v.lathe(0, h * .7, 0, [(r * .84, 0), (r * .78, h * .16), (r * .5, h * .27), (0, h * .33)], SILV, n=10)
        for q in range(4):
            a = 2 * PI * (q + .25) / 4
            u = Vector((cos(a), 0, sin(a)))
            v.tube([u * r * .84 + Y * h * .1, u * r * 1.2 + Y * h * .43, u * r * 1.2 + Y * h * .56], .0024, G("fff0c0", 1), n=3)
    # the big dial on the right cheek goes one past ten
    DZ, DY = -.072, .02
    with b.at(FX - .0745, DY, DZ):
        boss(b, 0, 0, 0, [(.05, -.012), (.05, .003), (.0465, .0065), (.044, .0045)], SILV, s=-1, n=24)
        boss(b, 0, 0, 0, [(.0445, .001), (.0445, .003), (0, .0032)], DIALF, s=-1, n=20)
        for k in range(11):
            a = 3.75 - k * .42
            v = Vector((0, sin(a), cos(a)))
            b.rod(v * .032 - X * .0034, v * .0405 - X * .0034, .0018 if k < 10 else .0036, INK if k < 10 else REDP, n=3)
        b.tube([(-.0034, .0365 * sin(a), .0365 * cos(a)) for a in [-.02 - .055 * k for k in range(8)]], .004, REDP, n=3)
        b.prism([(-.0075, -.026), (.0015, -.0265), (-.0015, -.017), (.0075, -.0178), (-.004, -.003), (-.001, -.0125), (-.009, -.012)][::-1], .0012, TANG, x=-.0036, axis="x", bev=0)
    n = g.part("needle", (FX - .0795, DY, DZ), dict(kind="swing", axis="x", angle=2.1, time=.4))
    n.tube([(0, -.006, -.005), (0, .021, .018)], .0026, REDP, n=5, r2=.001)
    boss(n, 0, 0, 0, [(.009, -.002), (.0085, .003), (0, .0045)], INK, s=-1, n=12)
    # a carrying handle on the right, for the fist
    H = curve([(FX - .062, .03, .02), (-.05, .034, .02), (-.1, .03, .02), (-.115, .008, .02), (-.115, -.05, .02), (-.115, -.105, .02), (-.1, -.126, .02), (-.05, -.118, .02), (FX - .05, -.03, .02)], 2)
    strap(b, H, .022, .013, SILV, side=Z, k=6)
    b.lathe(-.115, -.104, .02, [(.0165, 0), (.0195, .004), (.0205, .03), (.0185, .06), (.0205, .09), (.0185, .108), (.013, .11)], RUBB, n=12)
    for k in (0, 1, 2):
        b.torus(-.115, -.075 + k * .021, .02, .0198, .0026, TANG, n=10, k=3)
    b.lathe(-.115, -.018, .042, [(.0085, -.008), (.0085, 0), (0, .001)], TANG, n=10, axis="z")


# ================================================================ Torch Song: a scallop footlight that opens its mouth, and the singer in it is a flame
SCAR = M("c81f2c", .36, .08, edge="ff7a6a", vary=.08)
SCAD = M("8c1220", .5, .05, edge="d84848")
PEARL = Mat("ffd2b0", .3, .05, glow=.12, wear=0, dirt=0, vary=.06, scale=9)
PEARLD = Mat("ee8068", .35, .05, glow=.16, wear=0, dirt=0, vary=.06)
GOLD = M("e0aa48", .32, .5, edge="fff0b8")
GOLDD = M("a87428", .42, .45, edge="e8bc68")
WAX = M("f7efdc", .45, 0, edge="ffffff", vary=.03)
FRNG = M("f0c25c", .6, .25, vary=.15, scale=40)
RUBY = Mat("b01838", .12, .1, glow=.14, wear=0, dirt=0, vary=.05)
FL1, FL2, FL3 = G("ff6a1e", .85), G("ffb638", 1), G("fff2c4", 1)
TX = .06


def scallop(m, L, D, ribs, out, inn, edge, spread=1.12, rows=8, sub=4, th=.005, up=1, amp=.0075):
    """One half of a scallop: its hinge at 0,0,0, its fan ahead. D: how deep it is. up: 1 it bulges upward, -1 down"""
    nv = ribs * sub

    def at(i, j, d):
        u = i / rows
        v = 2 * j / nv - 1
        a = v * spread
        w = abs(cos(PI * ribs * (v + 1) / 2 + PI / 2)) ** .8
        r = L * (cos(a * .52) ** .55) * (.06 + .94 * u) * (1 + .035 * w * u)
        h = D * (1 - (1 - u) ** 2.4) * (1 - .86 * u ** 2.6) * (1 - v ** 6 * .9)
        h += amp * (w - .3) * min(1, u * 1.6) * (1 - v ** 8)
        return Vector((r * sin(a), up * (h - d), r * cos(a)))
    n = nv + 1
    for d, mt, flip in ((0, out, 0), (th, inn, 1)):
        vs = [at(i, j, d) for i in range(rows + 1) for j in range(n)]
        fs = [(i * n + j, i * n + n + j, i * n + n + j + 1, i * n + j + 1) for i in range(rows) for j in range(nv)]
        if bool(flip) == (up > 0):
            fs = [f[::-1] for f in fs]
        if d:
            q = 2 * nv
            m.faces(vs[:3 * n], fs[:q], PEARLD, soft=75)
            m.faces(vs[2 * n:], [tuple(k - 2 * n for k in f) for f in fs[q:]], mt, soft=75)
        else:
            m.faces(vs, fs, mt, soft=75)
    E = [at(rows, j, th / 2) for j in range(n)]
    m.tube([at(1, 0, th / 2), at(rows // 2, 0, th / 2)] + E + [at(rows // 2, nv, th / 2), at(1, nv, th / 2)], edge, GOLD, n=4)
    return E, at


def tongue(m, a, h, r, mat, lean=(0, 0, 0), n=6, P=((0, .3), (.12, .8), (.3, 1), (.55, .7), (.8, .28), (1, 0))):
    """A flame, or anything else with a waist: P = [(how high, how wide)...], both of h and r"""
    a, lean = Vector(a), Vector(lean)
    vs, fs = [], []
    for q, w in P:
        c = a + Y * h * q + lean * h * q * q
        vs += [c + Vector((sin(2 * PI * j / n), 0, cos(2 * PI * j / n))) * max(.0003, r * w) for j in range(n)]
    for i in range(len(P) - 1):
        fs += [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for j in range(n)]
    m.faces(vs, fs, mat, soft=90)


@fused("burner+gramophone", muzzle=[TX, .03, .36], L=dict(p=[TX, -.062, .1]), mag=[.06, .03, -.12], off=[.17, .06, -.1], act=[-.115, -.05, .02],
       junk=[[.12, .0, -.05], [.0, .02, -.05], [.06, -.045, -.03]],
       flash=dict(kind="bloom", col="#ff8a3c", size=.75),
       fx=[dict(kind="flame", at=[TX, .06, .2], when="fire", col="#ff7a2a", n=8), dict(kind="ember", at=[TX, .1, .2], when="fire", col="#ffc060", n=5), dict(kind="glow", at=[TX, .06, .19], when="always", col="#ff9a4a", n=4), dict(kind="smoke", at=[-.115, .17, .02], when="reload", col="#d8d0c8", n=2)])
def torch_song(g):
    """A footlight in the form of a scallop, its two halves hinged like a jaw. The flame between them stands on a little round stage and sings."""
    b = g.body
    # the lower half is the stage
    LT = .1
    with b.at(TX, 0, .03, rx=LT):
        E, at = scallop(b, .29, .05, 9, SCAR, PEARL, .0042, rows=6, up=-1)
    u = g.part("shell", (TX, .012, .03), dict(kind="swing", axis="x", angle=-.27, time=.7))
    with u.at(0, 0, 0, rx=-.86):
        E2, at2 = scallop(u, .33, .055, 11, SCAR, PEARL, .005, rows=6, sub=4, up=1)
        # a gold star at the root of the fan
        with u.at(0, .046, .062, rx=-1.12):
            u.prism(star(.043, .44), .007, GOLD, bev=.002)
            u.prism(star(.023, .44), .003, SCAR, z=.0045, bev=0)
    for s in (1, -1):
        u.cyl(s * .03 - .012, 0, 0, .0125, .024, GOLD, n=12, axis="x", bev=.002)
        strap(u, [(s * .03, 0, .002), (s * .034, .02, .018), (s * .03, .05, .038)], keys((0, .022), (1, .012)), .006, GOLD, k=6)
    # the hinge, a gold casting that also holds the candlestick and the scent bottle
    HP = (TX, .012, .03)

    def hinge(t):
        t.ball(TX, -.012, .012, .034, GOLD, sub=3, s=(1.25, .95, 1))
        loft(t, [(TX, -.012, .03, .034, .026), (TX, -.03, .07, .028, .014), (TX, -.046, .12, .018, .008), (TX, -.054, .16, .006, .004)], GOLD, n=12)
        for s in (1, -1):
            strap(t, curve([(TX + s * .04, -.02, .03), (TX + s * .1, -.022, .075), (TX + s * .15, -.014, .1)], 4), keys((0, .034), (1, .01)), keys((0, .016), (1, .006)), GOLD, side=(0, 0, 1))
        t.lathe(TX, -.008, -.05, [(.0, 0), (.026, .002), (.026, .02), (.02, .045), (.02, .06)], GOLD, n=16, axis="z")
        t.tube(curve([(TX - .02, -.012, .012), (.0, -.02, .0), (-.045, -.05, .0), (-.085, -.036, .012), (-.11, -.012, .02)], 5), .0095, GOLD, n=10)
        t.tube(curve([(-.03, -.045, .0), (-.02, -.085, .0), (.012, -.092, .0), (.024, -.066, .0), (.006, -.056, .0)], 4), .0075, GOLD, n=8, r2=.0045)
    cast(b, GOLD, hinge, voxel=.0036, tris=850)
    b.cyl(TX - .058, .012, .03, .0062, .116, GOLDD, n=10, axis="x")
    for s in (1, -1):
        boss(b, TX + s * .056, .012, .03, [(.011, 0), (.0115, .005), (.007, .011), (0, .013)], GOLDD, s=s, n=12)
    # the round stage, and the footlights along the edge
    sy, sz = -.052, .195
    b.lathe(TX, sy, sz, [(.046, 0), (.046, .009), (.042, .011), (.038, .0115), (.038, .021), (.034, .0235), (0, .0235)], GOLD, n=20)
    b.torus(TX, sy + .0155, sz, .0384, .002, SCAR, n=20, k=3)
    with b.at(TX, 0, .03, rx=LT):
        for k in range(7):
            c = at(6, 4 * (k + 1) + 2, 0)
            q = c * .83
            q.y = c.y - .012
            b.lathe(q.x, q.y - .01, q.z, [(.006, 0), (.005, .008), (.0105, .018), (0, .017)], GOLD, n=6)
            tongue(b, (q.x, q.y + .008, q.z), .03, .0065, FL3, n=4)
        # satin swags under the rim, with a long gold fringe
        D = Vector((0, -cos(LT), -sin(LT)))
        for k in range(1, 8):
            top = [E[4 * k + i] for i in range(5)]
            rows = []
            for q in range(4):
                row = []
                for i, p in enumerate(top):
                    sag = sin(PI * i / 4)
                    drop = q / 3 * (.018 + .034 * sag)
                    o = p.normalized() * ((.004 if q % 2 else -.003) * (q > 0) * (1 + sag) + .002)
                    row.append(p + D * drop + o)
                rows.append(row)
            vs = [p for w in rows for p in w]
            b.faces(vs, [(w * 5 + i, w * 5 + 5 + i, w * 5 + 6 + i, w * 5 + 1 + i) for w in range(3) for i in range(4)], SCAR, soft=60, double=True)
            b.tube([p - D * .001 for p in rows[3]], .0026, GOLD, n=4)
            for i in range(9):
                t = i / 8 * 4
                j = min(3, int(t))
                p = rows[3][j].lerp(rows[3][j + 1], t - j)
                l = .03 + .006 * (i % 2)
                e = p.normalized().cross(D).normalized() * .0024
                b.faces([p - e, p + e, p + D * l + e * .8, p + D * l - e * .8], [(0, 1, 2, 3)], FRNG, double=True)
            b.lathe(*(top[0] + D * .006), [(0, -.008), (.007, -.004), (.0075, .002), (0, .008)], GOLD, n=7)
    # the singer: a gown, a waist, two arms thrown up, all of it fire
    f = g.part("singer", (TX, sy + .0235, sz), dict(kind="beat", size=.1, also=dict(kind="tick", axis="y", angle=.45, time=.7)))
    tongue(f, (0, 0, 0), .075, .034, FL1, n=9, P=((0, .95), (.08, 1), (.3, .66), (.62, .42), (1, .3)))
    for i in range(6):
        a = i * 1.047 + .3
        tongue(f, (sin(a) * .023, 0, cos(a) * .023), .045 + .012 * (i % 3), .0115, FL2 if i % 2 else FL1, lean=(sin(a) * .25, 0, cos(a) * .25), n=4)
    tongue(f, (0, .05, 0), .05, .0165, FL2, lean=(.1, 0, 0), n=8, P=((0, .55), (.28, .5), (.6, .92), (.82, .75), (1, .3)))
    f.ball(.006, .111, 0, .0105, FL3, sub=1, s=(1, 1.2, 1))
    tongue(f, (.006, .11, -.003), .042, .0105, FL2, lean=(-.35, 0, -.2), n=6)
    f.tube(curve([(.012, .092, 0), (.03, .104, .003), (.034, .13, .003), (.024, .158, .0)], 3), .0056, FL2, n=5, r2=.0012)
    f.tube(curve([(-.01, .092, 0), (-.03, .082, .003), (-.048, .092, .006), (-.062, .112, .004)], 3), .0056, FL2, n=5, r2=.0012)
    # the scent bottle with her fuel, red glass in a gold cage, and the bulb that feeds the flame
    BZ = -.118
    b.lathe(TX, -.008, BZ, [(0, -.058), (.02, -.056), (.044, -.036), (.054, -.006), (.05, .022), (.034, .044), (.02, .052), (.02, .07)], RUBY, n=18, axis="z")
    for i in range(6):
        a = 2 * PI * i / 6
        d = Vector((cos(a), sin(a), 0))
        c = Vector((TX, -.008, BZ))
        b.tube([c + d * .013 - Z * .0585, c + d * .046 - Z * .036, c + d * .0565 - Z * .006, c + d * .052 + Z * .022, c + d * .03 + Z * .048], .0028, GOLD, n=4)
    b.torus(TX, -.008, BZ - .006, .0555, .0034, GOLD, n=20, k=4, axis="z")
    b.lathe(TX, -.008, BZ - .078, [(0, 0), (.007, .003), (.01, .01), (.006, .016), (.015, .02), (.016, .026)], GOLD, n=12, axis="z")
    b.tube(curve([(TX, .04, -.082), (TX, .066, -.084), (TX + .012, .078, -.104), (TX + .02, .064, -.14), (TX + .02, .05, -.165)], 4), .0052, SCAD, n=6)
    b.lathe(TX, .026, -.082, [(.009, 0), (.009, .012), (.006, .016)], GOLD, n=10)
    q = g.part("bulb", (TX + .02, .05, -.168), dict(kind="beat", size=.1))
    with q.at(0, 0, 0, rx=-.5):
        q.lathe(0, 0, 0, [(.006, .004), (.012, -.004), (.025, -.02), (.027, -.036), (.018, -.054), (.0, -.061)][::-1], SCAR, n=12, axis="z")
        for i in range(6):
            a = 2 * PI * i / 6
            q.tube([(r * cos(a + h), r * sin(a + h), z) for r, z, h in ((.013, -.004, 0), (.0262, -.02, .25), (.0282, -.036, .5), (.019, -.054, .75))], .0016, GOLD, n=3)
        q.lathe(0, 0, 0, [(.0085, -.006), (.0095, .0), (.0065, .008)], GOLD, n=10, axis="z")
    t = g.part("tassel", (TX + .02, .012, -.215), dict(kind="lag", axis="x", angle=.5))
    t.tube([(0, .02, .004), (0, .0, 0)], .002, GOLD, n=4)
    t.ball(0, -.004, 0, .0085, GOLD, sub=1)
    t.lathe(0, -.058, 0, [(0, .002), (.014, 0), (.0115, .026), (.006, .046), (.0085, .05)], FRNG, n=9)
    # the candlestick for the right hand, and its candle
    cx, cz = -.115, .02
    b.lathe(cx, -.142, cz, [(0, .004), (.03, .002), (.036, .0), (.039, .004), (.036, .009), (.02, .013), (.0155, .021), (.0185, .034), (.021, .052), (.019, .072), (.015, .088), (.0175, .1), (.015, .108), (.013, .118), (.022, .13), (.034, .138), (.0365, .143), (.033, .146), (.02, .142)], GOLD, n=13)
    for y, r in ((-.118, .0185), (-.09, .0215), (-.062, .0185)):
        b.torus(cx, y, cz, r, .0026, SCAR, n=12, k=3)
    b.lathe(cx, -.002, cz, [(.0195, 0), (.0195, .05), (.021, .074), (.0195, .082), (.013, .0785), (0, .076)], WAX, n=12)
    for a, y0, l, r in ((.4, .078, .05, .0052), (1.5, .079, .075, .006), (2.7, .076, .036, .005), (3.9, .08, .066, .0062), (5.2, .077, .044, .005)):
        d = Vector((sin(a), 0, cos(a)))
        c = Vector((cx, 0, cz))
        b.tube([c + d * .017 + Y * (y0 + .001), c + d * .0215 + Y * (y0 - .006), c + d * .0215 + Y * (y0 - l)], r * .75, WAX, n=5)
        b.ball(*(c + d * .0215 + Y * (y0 - l)), r, WAX, sub=1, s=(1, 1.4, 1))
    b.tube([(cx, .074, cz), (cx + .001, .088, cz)], .0016, INK, n=4)
    w = g.part("wick", (cx, .083, cz), dict(kind="beat", size=.12))
    tongue(w, (0, 0, 0), .046, .0105, FL2, n=7)
    tongue(w, (0, .004, .004), .026, .0072, FL3, n=6)


# ================================================================ Double Gramophone: two lilies in a vase, white and rose, and each sings the same song
SWAN = M("f6f1e6", .28, 0, edge="ffffff", vary=.03)
SWANI = M("fff3cf", .4, 0, edge="ffffff", vary=.04)
ROSE = M("e0708e", .3, 0, edge="ffc4d0", vary=.05)
ROSEI = M("f7b4c0", .4, 0, edge="ffe4ea", vary=.05)
THRO = M("9fb24a", .5, 0, vary=.1)
THROR = M("8e2448", .5, 0, vary=.1)
VGLA = Mat("0f7a56", .1, .12, glow=.06, wear=0, dirt=0, vary=.1, scale=6)
VGLB = Mat("49b98a", .12, .08, glow=.1, wear=0, dirt=0, vary=.08, scale=6)
STEM = M("2f8f58", .3, .1, edge="9fe0b4", vary=.08)
LEAF = M("1f7d50", .3, .12, edge="8fd8a8", vary=.1)
LEAFD = M("145c3c", .4, .1, edge="5fae84")
AUR = M("dcae52", .3, .52, edge="fff2c0")
AURD = M("a67a34", .42, .45, edge="e6c274")
SHEL = M("15141a", .7, 0, edge="5c5866", vary=.03)
GROO = M("4c4656", .6, 0, vary=0)
WING = Mat("bfeee6", .15, .1, glow=.12, wear=0, dirt=0, vary=.05)
VX = .055
VPROF = [(.026, 0), (.036, .012), (.049, .035), (.056, .065), (.0545, .095), (.044, .128), (.031, .156), (.024, .18), (.0235, .2), (.03, .216), (.041, .226)]
VY = -.18


def vr(h):
    for (r0, a), (r1, c) in zip(VPROF, VPROF[1:]):
        if h <= c:
            return r0 + (r1 - r0) * (h - a) / (c - a)
    return VPROF[-1][0]


def lily(b, st, R, L0, out, inn, thr, tip, to, n=18):
    """A calla: one leaf rolled into a trumpet, its edge drawn out to a point on one side. tip: how far the point reaches, to: which way it looks"""
    P = curve(st, 3)
    N = len(P) - 1
    F = frames(P)[1][-1]
    roll = math.atan2(F[1].dot(Vector(to)), F[0].dot(Vector(to)))

    def rf(t):
        q = max(0, (t - L0) / (1 - L0))
        return .0095 + .012 * t + (R - .0215) * (.62 * q ** 1.7 + .38 * q ** 5)

    def shape(t, a):
        q = max(0, (t - .62) / .38)
        c = .5 + .5 * cos(a - roll)
        return 1 + q * (.3 * c ** 5 - .07 * (1 - c)), q ** 2 * (tip * (c ** 4) - .03 * (1 - c) - .012)
    A = horn(b, P, rf, out, inn, n=n, wall=.0032, deep=.42, shape=shape, cap=thr)
    rim(b, [Vector(p) for p in A[-1]], .0034, out, 5)
    return P, A, rf


@fused("gramophone+gramophone", muzzle=[[.15, .17, .37], [-.03, .05, .4]], L=dict(p=[VX, -.188, .01]), mag=[VX + .02, .09, -.12], off=[.18, .1, -.12], act=[-.115, -.05, .02],
       junk=[[VX + .05, -.06, .03], [VX + .045, -.12, -.03], [.0, -.03, -.03]],
       flash=dict(kind="ring", col="#ffb0c8", size=.7), fx=[dict(kind="glow", at=[.12, .15, .3], when="fire", col="#fff0c8", n=5), dict(kind="glow", at=[-.02, .04, .32], when="fire", col="#ff9ab8", n=5)])
def double_gramophone(g):
    """Two callas cross in a slim green vase; behind them two small records turn like lily pads on one stalk, and a dragonfly reads the upper one."""
    b = g.body
    b.lathe(VX, VY, 0, VPROF[:6], VGLA, n=22)
    b.lathe(VX, VY, 0, VPROF[5:] + [(.037, .224), (.027, .212), (0, .206)], VGLB, n=22)
    W = [(VX, .0, .004), (VX - .03, .075, -.012), (VX - .025, .15, .03), (VX + .02, .178, .115), (VX + .07, .165, .21), (VX + .1, .14, .3)]
    Q = [(VX + .005, .0, .004), (VX + .035, .05, .01), (VX + .03, .092, .065), (VX - .015, .088, .15), (VX - .065, .06, .24), (VX - .095, .03, .325)]
    Pw, Aw, rw = lily(b, W, .108, .3, SWAN, SWANI, THRO, .07, (.5, .85, 0))
    Pq, Aq, rq = lily(b, Q, .1, .26, ROSE, ROSEI, THROR, .075, (-.75, -.65, 0))
    # green stalks as far as the first bend, and a gold ring where each flower begins
    for P, rf, e in ((Pw, rw, 7), (Pq, rq, 5)):
        N = len(P) - 1
        K = [P[i] for i in range(e + 1)]
        S = frames(K)[1]
        n = 9
        vs = [Vector(K[i]) + (S[i][0] * cos(2 * PI * j / n) + S[i][1] * sin(2 * PI * j / n)) * (rf(i / N) + .0016) for i in range(e + 1) for j in range(n)]
        b.faces(vs, [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(e) for j in range(n)], STEM, soft=60)
        ring(b, P[e], S[e][2], rf(e / N) + .003, .0036, AUR, n=14, k=5)
        ring(b, P[e - 1], S[e - 1][2], rf((e - 1) / N) + .0024, .002, AUR, n=12, k=4)
    # a golden spadix sounds in each
    for nm, P, e, by in (("pistil", Pw, 9, .02), ("pistil2", Pq, 9, .02)):
        a, c = Vector(P[e]), Vector(P[-1])
        d = (c - a).normalized()
        q = g.part(nm, a, dict(kind="slide", by=list(d * by), back=.22, also=dict(kind="beat", size=.05)))
        with aim(q, (0, 0, 0), d):
            L = (c - a).length * .92
            q.lathe(0, 0, 0, [(.004, 0), (.007, L * .3), (.0095, L * .42), (.0098, L * .8), (.007, L * .95), (0, L)], AUR, n=9)
            for k in range(5):
                q.torus(0, L * (.45 + .1 * k), 0, .0096, .002, G("ffd878", .35), n=9, k=3)
    # gold that grows over the glass: a foot of roots, long lines like a whip's
    b.lathe(VX, VY - .012, 0, [(0, 0), (.036, .0), (.041, .004), (.038, .009), (.029, .013), (.028, .018)], AUR, n=20)
    for i in range(4):
        a0 = i * PI / 2 + .4
        c = [(a0 + .0, .012, .001), (a0 + .5, .035, .001), (a0 + .62, .07, .001), (a0 + .25, .11, .001), (a0 - .05, .145, .001), (a0 + .2, .178, .001), (a0 + .7, .19, .001)]
        L = curve([(a, h, 0) for a, h, _ in c], 3)
        b.tube([(VX + (vr(h) + .0012) * sin(a), VY + h, (vr(h) + .0012) * cos(a)) for a, h, _ in L], .0036, AUR, n=3, r2=.0018)
        L = curve([(a0 + .62, .066, 0), (a0 + 1.0, .095, 0), (a0 + 1.25, .092, 0), (a0 + 1.28, .075, 0), (a0 + 1.12, .07, 0)], 3)
        b.tube([(VX + (vr(h) + .0012) * sin(a), VY + h, (vr(h) + .0012) * cos(a)) for a, h, _ in L], .003, AUR, n=3, r2=.0016)
        a, h = a0 + .2, .125
        b.ball(VX + vr(h) * sin(a), VY + h, vr(h) * cos(a), .0085, ROSE if i % 2 else SWAN, sub=1, s=(1, 1.4, 1))
    b.torus(VX, VY + .128, 0, .0445, .0034, AUR, n=22, k=4)
    rim(b, [(VX + .042 * cos(2 * PI * k / 20), VY + .2265, .042 * sin(2 * PI * k / 20)) for k in range(20)], .0036, AUR, 4)

    def leaf(P, w, fold=.35):
        P = curve(P, 4)
        N = len(P) - 1
        vs = []
        for i, p in enumerate(P):
            p = Vector(p)
            t = (Vector(P[min(N, i + 1)]) - Vector(P[max(0, i - 1)])).normalized()
            s = t.cross(X if abs(t.x) < .8 else Z).cross(t).normalized()
            up = t.cross(s)
            k = i / N
            h = w * (sin(PI * min(1, k * .93 + .07)) ** .8) if i < N else .0008
            vs += [p + s * h + up * h * fold, p, p - s * h + up * h * fold]
        fs = [f for i in range(N) for f in ((i * 3, i * 3 + 1, i * 3 + 4, i * 3 + 3), (i * 3 + 1, i * 3 + 2, i * 3 + 5, i * 3 + 4))]
        o = Vector((0, .0012, 0))
        b.faces([v + o for v in vs], fs, LEAF, soft=60, double=True)
        b.tube([Vector(p) + o * 2 for p in P], .0024, AUR, n=4, r2=.0008)
    leaf([(VX + .01, .02, .015), (VX + .045, .07, .035), (VX + .1, .078, .07), (VX + .15, .035, .1), (VX + .17, -.03, .11)], .024)
    leaf([(VX - .01, .02, .02), (VX - .02, .05, .05), (VX - .005, .035, .11), (VX + .01, -.03, .155), (VX + .012, -.085, .165)], .022)
    # a tendril for the right hand, bound with cord
    H = curve([(VX - .02, .025, .005), (.0, .055, .012), (-.06, .052, .018), (-.105, .02, .02), (-.116, -.045, .02), (-.112, -.105, .02), (-.075, -.15, .016), (-.02, -.16, .01), (VX - .036, -.142, .006)], 3)
    b.tube(H, .0088, AUR, n=7)
    b.tube(curve([(-.112, -.1, .02), (-.128, -.145, .02), (-.112, -.172, .02), (-.092, -.163, .02), (-.096, -.148, .02)], 4), .006, AUR, n=6, r2=.003)
    K = [q for q in H if -.103 < q[1] < .012 and q[0] < -.1]
    strap(b, K, .036, .032, LEAFD, k=10)
    for q in range(7):
        t = q / 6 * (len(K) - 1)
        j = min(len(K) - 2, int(t))
        p = Vector(K[j]).lerp(Vector(K[j + 1]), t - j)
        ring(b, p, Vector(K[j + 1]) - Vector(K[j]), .0172, .0022, AUR, n=10, k=3)
    # the stalk with two small records, one over the other like the leaves of a water lily
    RC = Vector((VX + .02, .035, -.118))
    b.tube(curve([(VX - .005, .0, -.02), (VX, .03, -.045), (VX + .008, .012, -.08), (RC.x, -.004, RC.z), RC], 4), .0062, STEM, n=7)
    b.tube(curve([(VX + .004, .018, -.066), (VX + .03, .004, -.055), (VX + .044, -.02, -.07), (VX + .034, -.034, -.085), (VX + .024, -.022, -.08)], 3), .0036, AUR, n=5, r2=.0018)
    b.lathe(RC.x, RC.y - .012, RC.z, [(.006, 0), (.016, .006), (.022, .0105), (.022, .013), (0, .0135)], AUR, n=14)
    for nm, y, r, lab, sp in (("record", .003, .082, SWAN, .55), ("record2", .03, .06, ROSE, .75)):
        d = g.part(nm, RC + Y * y, dict(kind="spin", axis="y", idle=sp, fire=2.5))
        d.lathe(0, 0, 0, [(0, 0), (r - .003, 0), (r, .0022), (r - .003, .0044), (r * .4, .0044)], SHEL, n=22)
        d.lathe(0, 0, 0, [(r * .42, .0044), (r * .4, .0054), (0, .0056)], lab, n=16)
        for q in (.55, .7, .85):
            d.torus(0, .0044, 0, r * q, .0011, GROO, n=18, k=3)
        d.prism([(-.0025, r * .14), (.0025, r * .14), (.0025, r * .36), (-.0025, r * .36)][::-1], .0008, LEAF, y=.0054, axis="y", bev=0)
        for q in (1.9, 4.4):  # light on the shellac
            d.faces([(r * u * sin(q + v), .0047, r * u * cos(q + v)) for u, v in ((.46, -.1), (.95, -.13), (.95, .13), (.46, .1))], [(0, 1, 2, 3)], M("6d6880", .2, .3, vary=0))
        d.cyl(0, .004, 0, .0042, .026 if nm == "record" else .012, AUR, n=7)
    # a dragonfly reads the upper one: its tail is the needle
    f = g.part("dragonfly", RC + Vector((.034, .043, .012)), dict(kind="tick", axis="y", angle=.12, time=1.2))
    f.tube([(-.006, -.0085, -.012), (0, 0, -.004), (.006, .006, .008), (.012, .008, .02), (.02, .0085, .036)], .0026, AUR, n=5, r2=.0052)
    f.ball(.023, .0095, .042, .0072, LEAF, sub=1)
    for sx, a, l in ((1, .1, .056), (1, -.5, .048), (-1, .1, .056), (-1, -.5, .048)):
        with f.at(.016, .0115, .027, ry=-.46 + a * sx * -1 + (0 if sx > 0 else PI), rz=.2):
            f.prism([(.002, -.002), (l * .5, -.0085), (l * .92, -.007), (l, 0), (l * .85, .006), (l * .4, .0045)], .0014, WING, axis="y", bev=0)


# ================================================================ Broken Record: the record is the blade
VIN = M("15151b", .68, 0, edge="8d8aa0", vary=.03)
VING = M("34333f", .6, 0, vary=0)
VINL = M("5b5a70", .25, .25, vary=0)
VINS = M("474655", .25, .25, vary=0)
CRAK = M("b9b4cc", .5, .1, vary=0)
LABR = M("d92b23", .45, 0, vary=.04, edge="ff8a78")
LABC = M("f5e6c2", .5, 0, vary=.03)
TORT = Mat("b8641c", .22, .05, wear=.15, dirt=0, rust=0, vary=.85, scale=16, edge="ffc46a")
TORD = M("5a2a10", .3, .05, vary=.3, scale=16, edge="c07a34")
BUTR = M("f1e4c4", .32, .02, edge="ffffff", vary=.03)
NIK = M("c6ccd0", .28, .55, edge="ffffff")
NIKD = M("737c84", .38, .5, edge="c4ccd2")
GRIL = M("c99a3e", .5, .35, edge="ffe0a0")
RX = .05
RC4, RT = Vector((RX, .088, .205)), .26


def broken(R, teeth, bite, half, deep, seed=5, hook=.075):
    """The outline of a record with teeth all round and a piece gone. bite: where, half: half its width, deep: how far in, share of R"""
    import random
    q = random.Random(seed)
    o = []
    n = teeth
    for i in range(n):
        a = 2 * PI * i / n
        for da, k in ((0, 1), (.16, 1 - hook), (.6, 1 - hook * .8)):
            b = a + da * 2 * PI / n
            d = (b - bite + PI) % (2 * PI) - PI
            if abs(d) < half:
                continue
            o.append((b, R * (k + q.uniform(-.012, .006))))
    # the broken edge zigzags in and out again
    for t, r in ((-1, .93), (-.62, .8), (-.5, .7), (-.2, 1 - deep + .1), (-.06, 1 - deep), (.2, 1 - deep + .13), (.34, .68), (.52, .74), (.74, .84), (1, .95)):
        o.append(((bite + t * half * .98) % (2 * PI), R * r))
    o.sort()
    return [(r * sin(a), r * cos(a)) for a, r in o]


@fused("gramophone+sawcaster", muzzle=[RX, .03, .5], L=dict(p=[RX, -.062, .1]), mag=[RX + .02, .1, .12], off=[.2, .12, .02], act=[-.115, -.05, .02], item=["sawblade", .5],
       junk=[[RX + .055, -.01, -.06], [RX - .045, -.02, -.08], [RX + .04, -.03, .3]],
       flash=dict(kind="ring", col="#ffb45e", size=.65), fx=[dict(kind="spark", at=[RX - .1, .07, .39], when="fire", col="#ffe2a8", n=7), dict(kind="spark", at=[RX + .02, .12, .13], when="fire", col="#ffffff", n=3)])
def broken_record(g):
    """A great black record with saw teeth and a bite out of it lies aslant over a slim cream arm. The needle jumps at every turn, and so does everyone in front."""
    b = g.body
    nrm = (-sin(RT), cos(RT), 0)
    d = g.part("disc", RC4, dict(kind="spin", axis=list(nrm), idle=.45, fire=3.5))
    R = .222
    O = broken(R, 24, .55, .42, .4)
    with d.at(0, 0, 0, rz=RT):
        d.prism(O[::-1], .0085, VIN, y=-.004, axis="y", bev=.0014)
        def groove(r, a0, a1, n, mat, w=.0011, y=.0047):
            vs = []
            for i in range(n + 1):
                a = a0 + (a1 - a0) * i / n
                vs += [((r - w) * sin(a), y, (r - w) * cos(a)), ((r + w) * sin(a), y, (r + w) * cos(a))]
            d.faces(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], mat)
        for r in (.08, .0905, .101, .1115, .122):
            groove(r, 0, 2 * PI, 26, VING)
        for r in (.1335, .145, .1565, .168, .1795, .191):
            groove(r, .55 + .47, .55 + 2 * PI - .47, 24, VING if r != .168 else VINL)
        # the label, and a star where the hole is
        d.lathe(0, 0, 0, [(.068, .0045), (.0665, .0062), (0, .0064)], LABR, n=26)
        d.lathe(0, 0, 0, [(.0675, -.0042), (.0665, -.006), (0, -.0062)][::-1], LABR, n=20)
        groove(.0575, 0, 2 * PI, 26, LABC, w=.0022, y=.0067)
        d.prism(star(.04, .36, 8), .0012, LABC, y=.0062, axis="y", bev=0)
        d.prism(star(.024, .5, 8, .2), .0012, LABR, y=.0068, axis="y", bev=0)
        # cracks run in from the bite; three brass staples hold them
        for K in ([(.05, .125), (.062, .108), (.05, .094), (.045, .068)], [(.11, .062), (.098, .038), (.1, .012), (.082, -.008), (.066, -.012)]):
            d.tube([(x, .0044, z) for x, z in K], .0021, CRAK, n=3)
            for i in range(1, len(K) - 1):
                u = Vector((K[i][0] + K[i + 1][0], 0, K[i][1] + K[i + 1][1])) / 2
                w = Vector((K[i + 1][0] - K[i][0], 0, K[i + 1][1] - K[i][1])).normalized().cross(Y) * .0115
                d.beam(u - w + Y * .0055, u + w + Y * .0055, .0042, .0022, BRASS, bev=0)
        d.lathe(0, 0, 0, [(.012, .006), (.012, .01), (.008, .0125), (.0065, .021), (.0085, .024), (.006, .03), (0, .031)], NIK, n=14)

    def on(u, h, v):
        """A place on the slanted record: across, above it, ahead"""
        return RC4 + Vector((u * cos(RT) - h * sin(RT), u * sin(RT) + h * cos(RT), v))
    # two more wait under it
    q = g.part("spares", RC4, dict(kind="drop", by=[.2, .06, .02]))
    with q.at(0, 0, 0, rz=RT):
        for h, r in ((-.0165, .168), (-.0275, .15)):
            q.prism([(r * k * sin(2 * PI * (i + e) / 22), r * k * cos(2 * PI * (i + e) / 22)) for i in range(22) for e, k in ((0, 1), (.2, .93))][::-1], .0058, VIN, y=h, axis="y", bev=0)
            q.lathe(0, h - .001, 0, [(0, 0), (.05, 0), (.05, .0078), (0, .0078)], LABR if h > -.02 else LABC, n=16)
    with b.at(*RC4, rz=RT):
        b.lathe(0, -.062, 0, [(.03, -.02), (.034, 0), (.05, .008), (.086, .013), (.09, .018), (.09, .024), (.086, .027), (0, .027)], NIK, n=26)
        b.torus(0, -.0415, 0, .0905, .0028, LABR, n=26, k=4)
        for s in (0, PI):  # lamplight that lies on the grooves
            for a0, a1, mt in ((-.24, -.1, VING), (-.1, .1, VINS), (.1, .24, VING)):
                b.faces([(r * sin(2.2 + s + a), .0052, r * cos(2.2 + s + a)) for r, a in ((.07, a0), (.128, a0), (.128, a1), (.07, a1))], [(0, 1, 2, 3)], mt)
    # one slim cream arm from the spring drum to the horn
    HX = -.115

    def arm(t):
        loft(t, [(RX, -.02, -.155, .012, .012), (RX, -.022, -.13, .03, .03), (RX, -.026, -.07, .036, .034), (RX, -.034, .0, .03, .026), (RX, -.036, .08, .026, .022), (RX, -.024, .15, .034, .022), (RX, -.004, .205, .046, .026), (RX, -.014, .262, .032, .022), (RX, -.024, .315, .027, .027), (RX, -.026, .35, .03, .03)], BUTR, n=16, p=2.6)
        t.lathe(RX - .004, -.02, .205, [(.044, 0), (.034, .03), (.03, .055)], BUTR, n=16)
        loft(t, [(RX - .01, -.034, .07, .02, .016), (-.03, -.04, .096, .014, .014), (-.08, -.038, .104, .012, .016), (HX, -.036, .1, .01, .024)], BUTR, n=12)
        loft(t, [(RX + .01, -.03, -.03, .02, .018), (RX + .07, -.018, -.026, .014, .014), (RX + .1, .01, -.02, .014, .018), (RX + .1, .06, -.02, .012, .012), (RX + .1, .128, -.02, .012, .012)], BUTR, n=12)
    cast(b, BUTR, arm, voxel=.0038, tris=1250)
    for z, y, r in ((-.036, -.031, .0355), (.05, -.0355, .0275), (.29, -.02, .0315)):
        rim(b, egg(z, RX, y, r, r * (.9 if z < .2 else .92), 18, 2.6), .003, NIK, 4)
    # the spring in its drum, and the key that winds it
    DR = (-.1, -.014)
    b.cyl(RX - .044, DR[1], DR[0], .056, .088, NIK, n=24, axis="x", bev=.004)
    for x in (-.026, .026):
        hoop(b, DR, [(x - .004, .054), (x - .003, .0578), (x + .003, .0578), (x + .004, .054)], 0, 360, 24, NIKD, x=RX)
    for s in (1, -1):
        boss(b, RX + s * .044, DR[1], DR[0], [(.05, 0), (.049, .004), (.035, .0085), (.014, .0105), (0, .0105)], LABR, s=s, n=22)
        for k in range(6):
            a = k * PI / 3
            b.cyl(RX + s * .0465 - .002, DR[1] + .0425 * sin(a), DR[0] + .0425 * cos(a), .0042, .005, NIK, n=6, axis="x")
    k = g.part("key", (RX - .054, DR[1], DR[0]), dict(kind="step", axis="-x", angle=.52, time=.18))
    boss(k, 0, 0, 0, [(.0085, -.002), (.0085, .016), (.006, .019), (0, .0195)], NIK, s=-1, n=10)
    for s in (1, -1):
        K = line([(.004, -.0055), (.018, -.013), (.031, -.011), (.036, 0), (.031, .011), (.018, .013), (.004, .0055)], 2)
        k.prism([(s * u, v) for u, v in K], .005, NIK, x=-.014, axis="x", bev=.0012)
        k.cyl(-.0175, 0, s * .0235, .0055, .007, DARK, n=8, axis="x")
    # the mouth: a square horn of tortoiseshell
    sq = lambda t, a: ((abs(cos(a)) ** 7 + abs(sin(a)) ** 7) ** (-1 / 7), 0)
    HP = [(RX, -.026 + .004 * i / 9, .328 + .0155 * i) for i in range(10)]
    A = horn(b, HP, lambda t: .031 + .042 * t ** 1.7, TORT, TORD, n=24, wall=.004, deep=.3, shape=sq, cap=DARK)
    rim(b, [Vector(p) for p in A[-1]], .005, NIK, 5)
    rim(b, [Vector(p) * 1 for p in A[0]], .0045, NIK, 4)
    for i in range(5):
        u = -.044 + i * .022
        b.tube([(RX + u, -.022 - .058, .452), (RX + u * .8, -.022, .462), (RX + u, -.022 + .058, .452)], .0024, GRIL, n=4)
    b.torus(RX, -.022, .461, .026, .0026, GRIL, n=16, k=4, axis="z")
    # the needle on its long bent arm
    t = g.part("tone", (RX + .1, .13, -.02), dict(kind="swing", axis=[-.25, -1, 0], angle=.2, time=.22))
    o = Vector((RX + .1, .13, -.02))
    H = on(.052, .021, -.086)
    t.lathe(0, 0, 0, [(.0155, 0), (.0165, .004), (.0165, .02), (.012, .026), (.012, .034), (.007, .038), (0, .0385)], NIK, n=14)
    P = curve([Vector((0, .027, -.075)), Vector((0, .027, -.03)), Vector((0, .03, .02)), Vector((-.008, .033, .05)), Vector((-.028, .026, .072)) , H - o + Vector((.006, .008, -.012))], 3)
    t.tube(P, .0066, NIK, n=8)
    t.lathe(0, .027, -.092, [(0, 0), (.013, .001), (.019, .005), (.019, .026), (.013, .031), (.008, .033)], LABR, n=14, axis="z")
    t.torus(0, .027, -.0765, .0192, .0022, NIK, n=14, k=4, axis="z")
    with t.at(*(H - o), rz=RT, ry=-.5):
        t.box(0, -.006, .004, .023, .013, .038, TORT, bev=.003)
        t.box(0, .006, .006, .016, .003, .026, NIK, bev=.001)
        t.lathe(0, -.018, .014, [(0, 0), (.0022, .005), (.0035, .012), (.0035, .014)], M("e8fbff", .1, .3, glow=.35), n=6)
        t.tube([(.0, .004, .022), (.004, .014, .034), (.004, .022, .036)], .0022, NIK, n=5)
    # a saw's closed handle for the right hand
    out = line([(-.014, .04), (.0, .012), (.002, -.03), (-.004, -.07), (-.026, -.106), (-.018, -.122), (.03, -.124), (.078, -.118), (.112, -.09), (.124, -.045), (.112, .0), (.082, .024), (.045, .022), (.014, .036), (.0, .05), (-.014, .04)], 2)[:-1]
    hole = line([(.044, .0), (.05, -.05), (.04, -.088), (.056, -.1), (.082, -.09), (.095, -.05), (.084, -.008), (.062, .004), (.044, .0)], 2)[:-1]
    cut(b, TORT, lambda m: m.prism(out, .026, TORT, x=HX, axis="x", bev=.0), lambda m: m.prism(hole, .06, TORT, x=HX, axis="x", bev=0), bev=.005)
    for s in (1, -1):
        for z, y in ((.103, -.028), (.1, -.064), (.02, -.112)):
            boss(b, HX + s * .012, y, z, [(.0085, 0), (.0085, .0025), (.006, .0035), (0, .0035)], NIK, s=s, n=10)
    b.lathe(HX, -.02, .04, [(.0075, 0), (.0075, .007), (.005, .01), (0, .0105)], LABR, n=8, axis="z")
    # what flies: a chipped record of its own
    x = g.loose("x_blade")
    x.prism(broken(.2, 16, 2.4, .42, .42, 8, .1)[::-1], .016, VIN, y=-.008, axis="y", bev=0)
    for s in (1, -1):
        x.lathe(0, 0, 0, [(.066, 0), (.064, .0105), (0, .0108)] if s > 0 else [(0, -.0108), (.064, -.0105), (.066, 0)], LABR, n=16)
        x.cyl(0, .0105 if s > 0 else -.0118, 0, .014, .0014, LABC, n=8)
        for r in (.085, .105):
            vs = [((r + e) * sin(2 * PI * i / 20), s * .0088, (r + e) * cos(2 * PI * i / 20)) for i in range(20) for e in (-.0022, .0022)]
            fs = [(2 * i, 2 * i + 1, (2 * i + 3) % 40, (2 * i + 2) % 40) for i in range(20)]
            x.faces(vs, fs if s > 0 else [f[::-1] for f in fs], VINL)


# ================================================================ Brass Section: five bells stand in a row, the biggest at the back, all leaning in
BRS = M("ecb84e", .22, .5, edge="fff6cc", vary=.03)
BRSI = M("f3cf78", .34, .45, edge="fff6d4", vary=.03)
BRSD = M("a9772c", .4, .45, edge="eac474")
ROSB = M("d9825a", .26, .5, edge="ffd0b0", vary=.03)
ROSBI = M("f0a884", .34, .4, edge="ffe0cc", vary=.03)
SLV = M("d3d9dc", .24, .55, edge="ffffff")
SLVI = M("eef0ee", .34, .4, edge="ffffff")
LACQ = M("c7202b", .2, .05, edge="ff8a7c", vary=.04)
LACD = M("7d101c", .4, 0)
PRL = M("f4eee8", .16, .05, edge="ffffff", vary=.06)
BLUV = M("23407e", .75, 0, edge="6f92d8", vary=.12)
CARD = M("f7efd8", .7, 0, vary=.02)


@fused("gramophone+scattergun", muzzle=[[.13, .16, .24], [.0, .1, .31], [.09, .04, .37]], L=dict(p=[.045, -.128, .12]), mag=[.05, -.02, -.1], off=[.2, .1, -.08], act=[-.115, -.05, .02],
       junk=[[.075, .0, -.03], [.05, -.075, -.05], [.1, .0, .12]],
       flash=dict(kind="fan", col="#ffd36a", size=.95), fx=[dict(kind="glow", at=[.13, .16, .2], when="fire", col="#ff6a5a", n=6), dict(kind="glow", at=[.0, .1, .28], when="fire", col="#ffdc80", n=5), dict(kind="drip", at=[.045, -.11, .3], when="fire", col="#cfe8ff", n=2)])
def brass_section(g):
    """Tuba, trombone, trumpet, cornet and post horn grow out of one valve block, each a step lower and a step further ahead."""
    b = g.body
    BELLS = [
        ([(.05, -.07, .03), (.09, -.105, -.03), (.125, -.075, -.105), (.135, .02, -.14), (.13, .11, -.115), (.13, .148, -.04), (.13, .152, .06), (.13, .158, .185)], .0125, .034, .135, .55, 22, BRS, LACQ),
        ([(.02, -.03, -.03), (.005, -.02, -.1), (-.002, .04, -.125), (.0, .09, -.09), (.0, .098, .0), (.0, .096, .12), (.0, .1, .28)], .0105, .017, .096, .5, 16, BRS, BRSI),
        ([(.05, .0, -.02), (.075, .03, -.05), (.092, .05, -.01), (.092, .046, .1), (.092, .042, .345)], .0095, .0135, .076, .42, 14, SLV, SLVI),
        ([(.02, -.01, .03), (.008, .012, .09), (.002, .004, .17), (.0, -.012, .392)], .009, .012, .06, .3, 12, ROSB, ROSBI),
        ([(.05, -.03, .03), (.08, -.05, .1), (.086, -.056, .18), (.086, -.066, .438)], .0085, .011, .05, .3, 12, BRS, BRSI)]
    for st, r0, r1, R, L0, n, out, inn in BELLS:
        fine = curve(st, 8)
        c = 11 if L0 > .5 else 9 if L0 > .45 else 5 if L0 > .4 else 4
        T = [L0 * k / c for k in range(c)] + [L0 + (1 - L0) * (1 - (1 - k / 5) ** 1.7) for k in range(6)]
        K = len(T) - 1
        P = [fine[round(t * (len(fine) - 1))] for t in T]

        def rf(u):
            t = T[round(u * (len(T) - 1))]
            q = max(0, (t - L0) / (1 - L0))
            return r0 + (r1 - r0) * min(1, t / L0) + (R - r1) * (.34 * q ** 2 + .66 * q ** 6)
        A = horn(b, P, rf, out, inn, n=n, wall=.0024, deep=c / K, cap=LACD if inn is LACQ else DARK)
        rim(b, [Vector(p) for p in A[-1]], .0038 if R > .07 else .003, out, 3)
        F = frames(P)[1]
        for k, m_, e in ((c, SLV if out is not SLV else BRS, .0034), (3, SLV, .0032))[:2 if R > .09 else 1]:
            ring(b, P[k], F[k][2], rf(k / K) + .0008, e, m_, n=14 if R > .09 else 12, k=4 if R > .1 else 3)
    # three valves with pearl keys, bolted side by side
    VXX, VZ = -.012, (-.062, -.018, .026)
    for k, z in enumerate(VZ):
        b.lathe(VXX, -.112, z, [(0, 0), (.006, .001), (.0075, .006), (.018, .009), (.019, .022), (.0172, .024), (.0172, .098), (.0192, .1), (.0185, .112), (.007, .114)], SLV, n=12)
        for y in (-.078, -.04):
            b.torus(VXX, y, z, .0178, .003, BRS, n=12, k=3)
    for a, c in ((0, 1), (1, 2)):
        for y in (-.078, -.04):
            b.rod((VXX, y, VZ[a] + .017), (VXX, y, VZ[c] - .017), .007, BRS, n=6)
    for nm, zs, back in (("keys", (0, 2), .12), ("key", (1,), .2)):
        q = g.part(nm, (VXX, .0, VZ[1]), dict(kind="slide", by=[0, -.013, 0], back=back))
        for k in zs:
            z = VZ[k] - VZ[1]
            q.cyl(0, -.004, z, .0042, .022, SLV, n=8)
            q.lathe(0, .016, z, [(0, 0), (.011, .001), (.0125, .004), (.0115, .0062)], BRS, n=12)
            q.lathe(0, .0215, z, [(.0105, 0), (.0085, .003), (0, .0042)], PRL, n=10)
    # crooks: tubes that leave the valves, turn, and come back
    for pts, r, mt in (
            ([(VXX, -.05, -.062), (VXX - .012, -.05, -.1), (VXX - .012, -.075, -.128), (VXX - .012, -.1, -.1), (VXX, -.1, -.062)], .0078, BRS),
            ([(VXX, -.03, .026), (VXX - .012, -.026, .07), (VXX - .012, -.05, .1), (VXX - .012, -.082, .078), (VXX, -.09, .026)], .0078, BRS),
            ([(VXX, -.06, -.018), (VXX + .04, -.058, -.018), (.05, -.075, .005), (.05, -.07, .034)], .009, BRS),
            ([(VXX, -.03, -.018), (.02, -.02, -.018), (.05, -.012, -.02), (.052, -.004, -.026)], .009, BRS),
            ([(VXX, -.035, .02), (.02, -.034, .03), (.045, -.034, .032)], .008, BRS)):
        P = curve(pts, 3)
        b.tube(P, r, mt, n=7)
        if len(pts) == 5:
            for e in (4, 8):
                ring(b, P[e], Vector(P[e + 1]) - Vector(P[e - 1]), r + .0006, .003, SLV, n=9, k=3)
    b.cyl(VXX - .024, -.075, -.128, .003, .024, SLV, n=6, axis="x")
    # the slide: two long tubes under everything, the bow at their end runs out on each beat
    SY = -.112
    for x in (.024, .068):
        b.tube(curve([(VXX if x < .05 else .05, -.098 if x < .05 else -.09, .0 if x < .05 else .03), (x, SY, .06), (x, SY, .1), (x, SY, .24)], 2), .0092, BRS, n=8)
        for z in (.075, .235):
            b.torus(x, SY, z, .0096, .0034, SLV, n=9, k=3, axis="z")
    for z in (.078, .162):
        b.rod((.024, SY, z), (.068, SY, z), .0055, SLV, n=8)
    strap(b, [(.046, SY, .078), (.046, SY, .12), (.046, SY, .162)], .036, .02, BLUV, k=8)
    q = g.part("slide", (.046, SY, .24), dict(kind="slide", by=[0, 0, .085], back=.32))
    for x in (-.022, .022):
        q.cyl(x, 0, -.1, .0062, .135, SLV, n=9, axis="z")
        q.lathe(x, 0, .012, [(.0066, 0), (.01, .002), (.01, .014), (.0085, .017)], BRS, n=10, axis="z")
    q.tube([(.022 * cos(a), 0, .034 + .03 * sin(a)) for a in [PI * k / 9 for k in range(10)]], .0085, BRS, n=9)
    q.rod((-.022, 0, .02), (.022, 0, .02), .0045, SLV, n=7)
    q.lathe(0, -.004, .062, [(.0, -.012), (.0055, -.01), (.0055, .012), (0, .014)], SLV, n=8)
    # stays between the bells
    for a, c in (((.13, .115, .08), (.02, .1, .1)), ((.0, .085, .16), (.082, .046, .16)), ((.005, -.008, .24), (.082, -.056, .24)), ((.08, -.066, .2), (.066, SY + .006, .2))):
        a, c = Vector(a), Vector(c)
        m_ = (a + c) / 2
        side = (c - a).cross(Z).normalized() * .008
        b.tube([a, a.lerp(c, .3) + side, a.lerp(c, .7) - side, c], .0036, SLV, n=5)
        b.ball(*m_, .0072, SLV, sub=1)
    # the right hand's loop, lapped in blue leather with a white lace
    H = curve([(VXX, -.03, -.03), (-.05, .008, -.012), (-.09, .014, .01), (-.114, -.012, .02), (-.115, -.055, .02), (-.112, -.098, .02), (-.085, -.118, .014), (-.045, -.108, -.004), (VXX, -.094, -.018)], 3)
    b.tube(H, .0078, BRS, n=7)
    K = [p for p in H if p[0] < -.106]
    strap(b, K, .037, .033, BLUV, k=8)
    for e in (0, len(K) - 1):
        ring(b, K[e], Vector(K[min(len(K) - 1, e + 1)]) - Vector(K[max(0, e - 1)]), .0165, .0036, BRS, n=12, k=3)
    for i in range(4):
        y = -.082 + i * .019
        for s in (1, -1):
            b.tube([(-.115 - .0192, y - s * .006, .02 - .008), (-.1158 - .0192, y, .02), (-.115 - .0192, y + s * .006, .02 + .008)], .0014, PRL, n=3)
    b.lathe(-.111, -.008, .037, [(.0085, 0), (.0085, .008), (.006, .0105), (0, .0112)], PRL, n=9, axis="z")
    # a lyre with the marching card, clipped to the trombone
    y0 = .112
    b.lathe(0, .1, -.055, [(.014, -.012), (.0155, -.008), (.0155, .008), (.013, .012), (.006, .016), (.0045, .024)], SLV, n=12)
    l = g.part("card", (0, y0 + .01, -.055), dict(kind="swing", axis="x", angle=.22, time=.5))
    with l.at(0, 0, 0, rx=-.25):
        for s in (1, -1):
            l.tube(curve([(0, .002, 0), (s * .02, .01, 0), (s * .027, .03, 0), (s * .016, .05, 0), (s * .021, .066, 0), (s * .031, .068, 0), (s * .032, .06, 0)], 2), .003, SLV, n=4)
        l.rod((-.018, .053, 0), (.018, .053, 0), .0022, SLV, n=5)
        l.box(0, .014, .0045, .078, .056, .0022, CARD, bev=.0006, rz=.05)
        l.box(0, .0125, .0063, .082, .059, .0016, LACQ, bev=.0005, rz=.05)
        with l.at(0, .014, .0045, rz=.05):
            for k in range(4):
                l.box(0, .014 + k * .0085, -.0013, .066, .0013, .0006, INK, bev=0)
            for u, v in ((-.024, .018), (-.012, .026), (.002, .022), (.014, .032), (.025, .036)):
                l.ball(u, v, -.0014, .0036, LACQ if u > .02 else INK, sub=1, s=(1.2, .9, .3))
                l.box(u + .0034, v, -.0014, .0014, .014, .0008, LACQ if u > .02 else INK, bev=0)
