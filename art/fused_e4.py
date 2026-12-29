"""Five whips: Electric Eel, Cat's Claws, Cat o' Nine, Double Chain Whip, Hedge Trimmer.

Each has a handle that is held in one fist (the body), a lash that hangs from it in a shape of its own (the part "lash", put away while it flies)
and the links and the end that fly out over the street (x_link, x_hook)."""
from fuse_lib import *

LEAN = -.8  # links fly with a roll of .2 and 1.4 in turn: drawn this far back, both show their broad side to a camera high above


class Way:
    """A smooth line with a frame on it. at(s): the place s meters along, the way on, the side, the back"""

    def __init__(self, pts, n=10, side=X):
        self.P = [Vector(p) for p in curve(pts, n)]
        self.side, self.S = Vector(side), [0.]
        for a, b in zip(self.P, self.P[1:]):
            self.S.append(self.S[-1] + (b - a).length)
        self.L = self.S[-1]

    def spot(self, s):
        S, P = self.S, self.P
        if s <= 0:
            return P[0] + (P[1] - P[0]).normalized() * s
        if s >= self.L:
            return P[-1] + (P[-1] - P[-2]).normalized() * (s - self.L)
        i = next(k for k in range(len(S) - 1) if S[k + 1] >= s)
        return P[i].lerp(P[i + 1], (s - S[i]) / max(1e-9, S[i + 1] - S[i]))

    def at(self, s, h=.006):
        t = (self.spot(s + h) - self.spot(s - h)).normalized()
        a = (self.side - t * self.side.dot(t)).normalized()
        return self.spot(s), t, a, t.cross(a)

    @contextmanager
    def on(self, m, s, roll=0.):
        """Draw at s: +Z runs on along the line, +Y to its back, +X to its side"""
        p, t, a, b = self.at(s)
        m.stack.append(m.stack[-1] @ Matrix.Translation(p) @ Matrix((a, b, t)).transposed().to_4x4() @ Matrix.Rotation(roll, 4, "Z"))
        try:
            yield
        finally:
            m.stack.pop()


def hide(m, way, st, ring, soft=50, caps=None):
    """A skin round a line. st = [(s, half width, half height)...], ring = [(x, y, surface of the strip up to the next point)...]"""
    rows = []
    for s, w, h in st:
        p, _, a, b = way.at(s)
        rows.append([p + a * (u * w) + b * (v * h) for u, v, _ in ring])
    k = len(ring)
    for mat in {id(q[2]): q[2] for q in ring}.values():
        vs, fs, ix = [], [], {}

        def v(i, j):
            if (i, j) not in ix:
                ix[i, j] = len(vs)
                vs.append(tuple(rows[i][j]))
            return ix[i, j]
        for i in range(len(rows) - 1):
            for j in range(k):
                if ring[j][2] is mat:
                    q = (j + 1) % k
                    fs.append((v(i, j), v(i, q), v(i + 1, q), v(i + 1, j)))
        m.faces(vs, fs, mat, soft=soft)
    if caps:
        for i, back in ((0, True), (len(rows) - 1, False)):
            f = tuple(range(k))
            m.faces([tuple(q) for q in rows[i]], [f[::-1] if back else f], caps, soft=soft)


def round_ring(mat, n=8):
    return [(cos(2 * PI * i / n), sin(2 * PI * i / n), mat) for i in range(n)]


def wound(r, z0, z1, n, k, swell=lambda t: 1.):
    """The outline of a grip wound with cord: n turns, k deep"""
    out = []
    for i in range(n):
        a, d = z0 + (z1 - z0) * i / n, (z1 - z0) / n
        w = r * swell((i + .5) / n)
        out += [(w - k, a), (w, a + d * .3), (w, a + d * .7)]
    return out + [(r * swell(1) - k, z1)]


# ================================================================ Electric Eel
EEL = M("17606c", .24, .25, edge="4fb5b4", vary=.12, scale=14)
BELLY = M("8fc7b0", .4, 0, edge="d8f2dc", vary=.08)
VOLT = M("f7bd1c", .38, 0, edge="ffdf70", glow=.12)
FIN = M("2f9a94", .5, 0, edge="ffe27a", vary=.08)
RUBBER = M("22262b", .72, 0, edge="59626a")
PLUG = M("c8693c", .3, .55, edge="ffc79a")
GLOW_G = M("2fd873", .15, 0, glow=.45, wear=0, vary=.02)
DIAL = M("123c2c", .3, 0, wear=0)


def eel_ring():
    A = [(13, EEL), (42, EEL), (74, EEL), (106, EEL), (138, EEL), (167, VOLT), (193, BELLY), (228, BELLY), (270, BELLY), (312, BELLY), (347, VOLT)]
    return [(cos(math.radians(a)), sin(math.radians(a)), q) for a, q in A]


def eel_body(m, way, s0, s1, n, size, fin=.03, wave=.007, waves=9, tall=lambda t: 1.1):
    """Smooth cuffs that lap over each other round a copper core, a yellow line down each side, a fin that ripples along the back"""
    R = eel_ring()
    d = (s1 - s0) / n
    at = lambda s: (s - s0) / (s1 - s0)
    hide(m, way, [(s, size(s) * .8, size(s) * .8 * tall(at(s))) for s in (s0 + (s1 - s0) * i / (n * 2) for i in range(n * 2 + 1))], round_ring(PLUG, 7), caps=PLUG)
    for i in range(n):
        a = s0 + d * i
        hide(m, way, [(a + d * u, size(a + d * u) * k, size(a + d * u) * k * tall(at(a + d * u))) for u, k in ((.02, .8), (.12, .95), (.5, 1.), (.88, 1.05), (.96, 1.0), (.98, .8))], R, soft=60)
    if fin:
        N, rows = waves * 6, []
        for i in range(N + 1):
            t = i / N
            s = s0 + (s1 - s0) * (.015 + .97 * t)
            p, _, a, b = way.at(s)
            q = way.at(min(s1, s + .03))[1] - way.at(max(s0, s - .03))[1]
            h = fin * min(1, t * 6, (1 - t) * 4) ** .7 * (1 - max(0, min(1, q.dot(b) * 1.75)))
            k = sin(2 * PI * waves * t)
            r = size(s) * tall(at(s))
            e = r + h * (1 + .13 * cos(2 * PI * waves * t))
            rows.append([p + b * r * .93, p + b * (r + h * .5) + a * wave * .55 * k, p + b * (e - .0045) + a * wave * .95 * k, p + b * e + a * wave * k])
        vs = [tuple(q) for w in rows for q in w]
        for j, mat in ((0, FIN), (1, FIN), (2, VOLT)):
            m.faces(vs, [(i * 4 + j, i * 4 + j + 1, i * 4 + 5 + j, i * 4 + 4 + j) for i in range(N)], mat, double=True, soft=80)


def plug_end(m, r):
    """Two copper prongs on a rubber boot. Along +Z"""
    m.lathe(0, 0, 0, [(r * .8, -.012), (r * 1.15, -.008), (r * 1.2, 0), (r * 1.02, .005), (r * 1.25, .01), (r * 1.3, .024), (r * 1.05, .031), (0, .033)], RUBBER, n=12, axis="z")
    for s in (-1, 1):
        m.lathe(0, s * r * .66, .03, [(r * .42, -.004), (r * .42, .004), (r * .27, .007), (r * .27, .044), (r * .17, .056), (0, .06)], PLUG, n=8, axis="z")


@fused("arcrod+whip", muzzle=[0, 0, .24], junk=[[.034, .0, .12], [-.034, .0, .12], [0, -.036, .1]], mag=[.08, -.02, .16],
       flash=dict(kind="ring", col="#a8fff0", size=.4), fx=[dict(kind="arc", at=[0, .062, .085], to=[0, .02, .235], when="fire", col="#b8fff0", n=4), dict(kind="glow", at=[0, .085, .112], when="always", col="#7dffa8", n=3), dict(kind="spark", at=[0, 0, .24], when="fire", col="#ffe27a", n=5)])
def electric_eel(g):
    b = g.body
    # rubber sleeve: ribs under the fingers
    b.lathe(0, 0, 0, [(0, -.142), (.02, -.14)] + wound(.0245, -.132, .05, 9, .005, lambda t: .94 + .1 * sin(PI * t)) + [(.03, .056)], RUBBER, n=16, axis="z", soft=60)
    # copper butt with an eye for the cable
    b.lathe(0, 0, 0, [(0, -.166), (.012, -.165), (.024, -.156), (.0285, -.146), (.0285, -.138), (.024, -.132)], PLUG, n=18, axis="z")

    # the socket: a flared throat the lash comes out of
    def throat(t):
        t.lathe(0, 0, 0, [(0, .045), (.029, .048), (.037, .07), (.041, .1), (.038, .13), (.036, .15), (.042, .175), (.052, .2), (.054, .21), (0, .212)], EEL, n=24, axis="z")
        t.ball(0, .042, .1, .03, EEL, s=(1, .9, 1.15))
        for s in (-1, 1):
            t.ball(s * .034, -.004, .1, .02, EEL, s=(.6, .8, 2.0))
    cast(b, EEL, throat, voxel=.004, smooth=6, tris=1000)
    mouth = g.part("mouth", (0, 0, 0), dict(kind="slide", by=[0, 0, .013], back=.22))
    mouth.lathe(0, 0, 0, [(.05, .203), (.056, .205), (.0585, .211), (.056, .218), (.046, .2195), (.041, .213), (.036, .19), (0, .188)], PLUG, n=24, axis="z")
    # copper winding at its waist
    b.lathe(0, 0, 0, [(.034, .129)] + wound(.0405, .131, .167, 6, .0045) + [(.036, .169)], PLUG, n=22, axis="z", soft=60)
    # a yellow cable from the butt over the hand to the gauge
    b.tube(curve([(0, .012, -.156), (0, .04, -.158), (0, .068, -.12), (0, .076, -.05), (0, .07, .02), (0, .052, .072)], 5), .0055, VOLT, n=7)
    b.lathe(0, .024, -.157, [(.0095, -.01), (.0095, .012), (.0075, .016), (.0055, .017)], RUBBER, n=10)
    # the gauge: glass over a green light, tipped to the eyes
    with b.at(0, .06, .092, rx=-.5):
        b.lathe(0, 0, 0, [(.027, -.006), (.029, .004), (.029, .015), (.0255, .018), (.0235, .015)], PLUG, n=20)
        b.lathe(0, .013, 0, [(.0238, 0), (.021, .006), (.013, .0105), (0, .012)], GLOW_G, n=18)
        for i in range(5):
            a = -1.2 + i * .6
            b.box(.0185 * sin(a), .0165, .0185 * cos(a), .002, .003, .005, DIAL, bev=0, ry=a)
    q = -.5
    needle = g.part("needle", (0, .06 + .0262 * cos(q), .092 + .0262 * sin(q)), dict(kind="swing", axis=[0, round(cos(q), 3), round(sin(q), 3)], angle=1.5, time=.4))
    with needle.at(0, 0, 0, rx=q):
        with needle.at(0, 0, 0, ry=-.7):
            needle.box(0, -.0012, .005, .0028, .0022, .02, DIAL, bev=0)
            needle.cyl(0, -.0012, 0, .004, .003, PLUG, n=8)
    lash = g.part("lash", (0, 0, .2), dict(kind="lash"))
    W = Way([(0, 0, -.02), (0, 0, .04), (.014, -.028, .13), (.04, -.105, .165), (.045, -.175, .11), (.005, -.195, .0), (-.045, -.21, -.1), (-.05, -.275, -.165), (-.01, -.345, -.11), (.04, -.355, 0), (.045, -.335, .1), (.015, -.275, .17)], 8)
    size = lambda s: .0345 - .0205 * max(0, min(1, s / W.L)) ** 1.1
    eel_body(lash, W, .0, W.L - .01, 25, size, waves=11, tall=lambda t: 1.08 + .3 * t)
    with W.on(lash, W.L - .004):
        plug_end(lash, .02)
    k = g.loose("x_link")
    with k.at(0, 0, 0, rz=LEAN):
        w = Way([(0, 0, -.066), (0, 0, 0), (0, 0, .066)], 4)
        eel_body(k, w, -.0, w.L, 2, lambda s: .025, fin=.026, wave=.007, waves=2)
    h = g.loose("x_hook")
    with h.at(0, 0, 0, rz=LEAN):
        w = Way([(0, 0, -.06), (0, 0, -.02), (0, 0, .02)], 4)
        eel_body(h, w, 0, w.L, 1, lambda s: .024 - .06 * s, fin=0)
        plug_end(h, .026)


# ================================================================ Cat's Claws
COAL = M("535b69", .4, .15, edge="b4bfcc", vary=.06, scale=12)
SOOT = M("2c3037", .8, 0, edge="626b76")
PINK = M("f4745f", .5, 0, edge="ffc0ae", vary=.04)
CLAW = M("cfd8dc", .26, .5, edge="ffffff")
CUFF = M("b3bfc7", .3, .45, edge="ffffff")


def claw(m, L, r, mat=CLAW, n=6, k=6, bend=1.15, head=False):
    """A nail bent into a claw. Stands on 0,0,0, up along +Y, its point falling over to +Z"""
    P, a, p = [], 0., Vector((0, 0, 0))
    for i in range(k + 1):
        P.append(p.copy())
        p = p + Vector((0, cos(a), sin(a))) * (L / k)
        a += bend / k * (1 + .5 * i / k)
    w = lambda t: max(.0006, 2 * r * (1 - t ** 1.8))
    strap(m, P, w, lambda t: 1.15 * w(t), mat, k=n, sq=1, soft=70)
    if head:
        m.lathe(0, 0, 0, [(0, -r * .9), (r * 1.9, -r * .7), (r * 2.1, 0), (r * 1.7, r * .5), (r, r * .8)], mat, n=8)


def cuff(m, r, L, mat=CUFF, n=9):
    """A short steel sleeve with a lip at each end. Along +Z from 0"""
    m.lathe(0, 0, 0, [(r * .6, 0), (r * 1.05, L * .02), (r * .9, L * .3), (r * .9, L * .6), (r * 1.14, L * .95), (r * .6, L)], mat, n=n, axis="z")


@fused("nailer+whip", muzzle=[0, -.004, .16], junk=[[.022, .004, .075], [-.022, .004, .075], [0, .098, .165]], mag=[.08, -.02, .14],
       flash=dict(kind="spit", col="#ffd9cc", size=.34), fx=[dict(kind="spark", at=[0, .02, .27], when="fire", col="#ffe6d0", n=6)])
def cats_claws(g):
    b = g.body
    # one slim limb from the wrist to a tail that curls up behind the fist
    T = Way([(0, .0, .085), (0, 0, .03), (0, 0, -.04), (0, 0, -.1), (0, .012, -.152), (0, .046, -.19), (0, .09, -.196), (0, .122, -.168), (0, .12, -.132)], 6)
    f = keys((0, .0205), (.2, .0185), (.36, .021), (.5, .018), (.72, .0135), (.86, .0165), (.93, .0155), (.975, .0115), (1, .004))
    hide(b, T, [(T.L * (i / 24) ** .8, f((i / 24) ** .8), f((i / 24) ** .8)) for i in range(25)], round_ring(COAL, 10), soft=70, caps=COAL)
    # soot-gray leather under the fingers, a coral stitch along it
    b.lathe(0, 0, 0, [(.018, -.092)] + wound(.0252, -.09, .044, 7, .003, lambda t: .95 + .08 * sin(PI * t)) + [(.018, .046)], SOOT, n=12, axis="z", soft=60)
    for z in (-.094, .048):
        b.torus(0, 0, z, .0225, .0035, CUFF, n=15, k=5, axis="z")
    for s in (.68, .74):
        with T.on(b, T.L * s):
            b.torus(0, 0, 0, .0148, .0034, PINK, n=12, k=5, axis="z")

    # the paw, lifted to strike
    TOES = [(-.049, .058, .217, -.32), (-.0175, .072, .241, -.1), (.0175, .072, .241, .1), (.049, .058, .217, .32)]

    def paw(t):
        t.rod((0, .0, .06), (0, .05, .13), .022, COAL, 14, r2=.029)
        t.rod((0, .046, .125), (0, .076, .18), .029, COAL, 14, r2=.038)
        t.ball(0, .078, .188, .05, COAL, s=(1.2, .74, .95), sub=3)
        for x, y, z, r in TOES:
            with t.at(x, y, z, ry=r):
                t.ball(0, 0, 0, .0265, COAL, s=(.84, .92, 1.18), sub=3)
    cast(b, COAL, paw, voxel=.0036, smooth=3, tris=1420)
    # pads
    b.ball(0, .0475, .186, .031, PINK, s=(1.15, .5, .82), sub=2)
    for x, y, z, r in TOES:
        b.ball(x, y - .02, z + .003, .0155, PINK, s=(.95, .55, 1.15), sub=2)
    # a strip of nails up the back of the wrist, their heads in a row
    S = Way([(0, .031, .064), (0, .0625, .1), (0, .088, .13), (0, .1125, .163), (0, .1175, .19), (0, .113, .212)], 4)
    hide(b, S, [(S.L * i / 12, .0105 * min(1, .45 + (12 - i) * .28), .0035) for i in range(13)], [(-1, -1, PINK), (1, -1, PINK), (.8, 1, PINK), (-.8, 1, PINK)], soft=30, caps=PINK)
    for i in range(7):
        with S.on(b, S.L * (.06 + i * .137)):
            b.lathe(0, .002, 0, [(.0066, 0), (.0074, .0015), (.0052, .0036), (0, .0042)], CLAW, n=8)
    # where the lash is made fast
    b.lathe(0, -.004, 0, [(0, .07), (.0185, .076), (.0205, .084), (.0205, .1), (.016, .106), (.016, .124), (.021, .13), (.022, .14), (.018, .147), (.011, .149), (.01, .14), (0, .14)], CUFF, n=18, axis="z")
    b.torus(0, -.004, .115, .0165, .003, PINK, n=16, k=5, axis="z")
    # claws that shoot out of the toes
    c = g.part("claws", (0, .05, .245), dict(kind="slide", by=[0, -.01, .02], back=.2))
    for x, y, z, r in TOES:
        with c.at(x + sin(r) * .019, y - .053, z - .245 + cos(r) * .019, ry=r):
            with c.at(0, 0, 0, rx=PI / 2 - .35):
                claw(c, .056, .0085, n=7, k=6, bend=1.6)
    # the lash: a thorny ring that winds inward
    lash = g.part("lash", (0, -.004, .145), dict(kind="lash"))
    cz, cy, P = -.015, -.215, [(0, 0, -.008), (.004, -.004, .03)]
    for i in range(40):
        a, t = math.radians(62 - i * 14.5), i / 39
        R = .17 - .108 * t ** .9
        P.append((.01 + .055 * t, cy + R * sin(a), cz + R * cos(a)))
    W = Way(P, 3)
    lash.tube([tuple(W.spot(W.L * i / 60)) for i in range(61)], .0095, PINK, n=6)
    n = 25
    for i in range(n):
        s = .012 + (W.L - .03) * i / n
        with W.on(lash, s, roll=(.35 if i % 2 else -.35)):
            cuff(lash, .0175 - .0045 * i / n, .034 - .009 * i / n, n=8)
            with lash.at(0, .0125 - .003 * i / n, .02, rx=-.75):
                claw(lash, .05 - .014 * i / n, .0066, n=5, k=4, bend=1.0)
    with W.on(lash, W.L - .012):
        paw_end(lash, .7)
    k = g.loose("x_link")
    with k.at(0, 0, 0, rz=LEAN):
        k.cyl(0, 0, -.066, .0145, .132, PINK, n=8, axis="z")
        with k.at(0, 0, -.052):
            cuff(k, .025, .085, n=12)
        with k.at(0, .017, .012, rx=-.8):
            claw(k, .09, .0125, n=7, k=6, bend=1.1, head=True)
    h = g.loose("x_hook")
    with h.at(0, 0, 0, rz=LEAN):
        paw_end(h, 1.35)


def paw_end(m, s):
    """Three claws round a coral pad. Along +Z"""
    with m.at(0, 0, 0, s=s):
        m.lathe(0, 0, 0, [(.012, -.03), (.016, -.026), (.013, -.018), (.021, -.004), (.022, .006), (.015, .012)], CUFF, n=12, axis="z")
        m.ball(0, 0, .012, .0165, PINK, s=(1, 1, .8), sub=2)
        for i in range(3):
            with m.at(0, 0, 0, rz=i * 2 * PI / 3):
                with m.at(0, .016, .0, rx=.62):
                    claw(m, .075, .0095, n=6, k=5, bend=1.7)


# ================================================================ Cat o' Nine
BRONZE_R = M("b9783a", .32, .55, edge="ffd39a", vary=.06)
BRONZE_K = M("6d4322", .45, .5, edge="c98f55")
WINE = M("7e1f2b", .75, 0, edge="c5616a", vary=.12, scale=16)
SILV = M("c4ccd2", .24, .55, edge="ffffff", vary=.03)


def beads(m, P, r, pitch, mat, n0=0):
    """A ball chain along a line"""
    W = P if isinstance(P, Way) else Way(P, 6)
    n = int(W.L / pitch)
    m.tube([tuple(W.spot(W.L * i / 8)) for i in range(9)], r * .4, mat, n=3)
    for i in range(n0, n):
        m.ball(*W.spot((i + .5) * pitch), r, mat, sub=1)
    return W


def weight(m, r, n=9):
    """A round weight in a bronze cap. +Z leads away from the chain, its middle at 0,0,r"""
    m.ball(0, 0, r, r, SILV, sub=2)
    m.lathe(0, 0, 0, [(r * .3, -r * .1), (r * .74, r * .1), (r * .93, r * .42), (r * .7, r * .44)], BRONZE_R, n=n, axis="z")
    m.lathe(0, 0, 0, [(0, -r * .85), (r * .46, -r * .6), (r * .56, -r * .36), (r * .3, -r * .02)], WINE, n=n - 2, axis="z", soft=80)


@fused("scattergun+whip", muzzle=[0, -.045, .24], junk=[[.036, .012, .1], [-.036, .012, .1], [0, -.034, .07]], mag=[.09, -.02, .14],
       flash=dict(kind="fan", col="#ffe0b0", size=.5), fx=[dict(kind="spark", at=[0, -.03, .22], when="fire", col="#ffd9a0", n=7), dict(kind="smoke", at=[0, -.02, .2], when="fire", col="#cdbba8", n=3)])
def cat_o_nine(g):
    b = g.body
    # the grip: a great shell, brass head and all, wound with dark red cord
    b.lathe(0, 0, 0, [(0, -.158), (.0075, -.158), (.009, -.1605), (.0115, -.1605), (.013, -.157), (.0285, -.157), (.032, -.154), (.032, -.147), (.0265, -.143), (.0255, -.138), (.027, -.112), (.0275, -.098), (.024, -.095)], BRONZE_R, n=22, axis="z")
    b.lathe(0, 0, 0, [(0, -.1605), (.0068, -.16), (.0078, -.157)], SILV, n=14, axis="z")
    b.lathe(0, 0, 0, [(.021, -.097)] + wound(.0258, -.095, .05, 9, .003, lambda t: .96 + .06 * sin(PI * t)) + [(.021, .052)], WINE, n=14, axis="z", soft=60)
    # the bell, its mouth bent to the ground
    tilt = .62
    B = Way([(0, 0, .044), (0, 0, .075), (0, -.006, .11), (0, -.024, .148), (0, -.05, .186)], 6)
    prof = [(0, .023), (.05, .0285), (.13, .0285), (.2, .0245), (.34, .027), (.48, .034), (.6, .0435), (.7, .0475), (.8, .0515), (.89, .062), (.96, .077), (1., .087)]
    hide(b, B, [(B.L * t, r, r) for t, r in prof], round_ring(BRONZE_R, 24), soft=60)
    with B.on(b, B.L):
        b.lathe(0, 0, 0, [(.085, -.004), (.0915, -.002), (.0925, .004), (.087, .0085), (.0795, .004)], SILV, n=28, axis="z")
        b.lathe(0, 0, 0, [(.079, .005), (.07, -.004), (.062, -.0075), (.028, -.006), (0, -.004)], WINE, n=28, axis="z", soft=60)
    for t, r in ((.05, .029), (.2, .0262)):
        with B.on(b, B.L * t):
            b.torus(0, 0, 0, r, .0033, SILV, n=20, k=5, axis="z")
    # nine studs round the waist of the bell, one for each tail
    with B.on(b, B.L * .7):
        for i in range(9):
            a = 2 * PI * i / 9 + .17
            with aim(b, (.0465 * cos(a), .0465 * sin(a), 0), (.056 * cos(a), .056 * sin(a), -.004)):
                b.lathe(0, 0, 0, [(.0062, -.002), (.0062, .0015), (.004, .004), (0, .005)], SILV, n=9)
    # hammer and spur
    b.lathe(0, 0, 0, [(.027, .056), (.031, .059), (.031, .073), (.027, .076)], BRONZE_K, n=20, axis="z")
    mirror(lambda s: b.box(s * .0075, .024, .066, .005, .017, .02, BRONZE_K, bev=.002))
    h = g.part("hammer", (0, .036, .066), dict(kind="swing", axis="x", angle=.8, time=.13))
    sweep(h, curve([(0, -.004, 0), (0, .012, -.006), (0, .024, -.02), (0, .025, -.036)], 4), oval(1, 1, 8, 3), SILV, scale=lambda t: (.0045 + .003 * t, .0065 - .0038 * t))
    h.cyl(-.0125, 0, 0, .0045, .025, SILV, n=10, axis="x")
    # cord round the wrist, with a knot
    c = g.part("loop", (0, -.026, -.13), dict(kind="lag", axis="x", angle=.35))
    c.tube(curve([(.004, 0, .0), (.017, -.03, -.004), (.021, -.068, -.01), (.006, -.098, -.018), (-.014, -.088, -.018), (-.014, -.046, -.01), (-.004, 0, 0)], 5), .0038, WINE, n=6)
    c.ball(0, -.012, -.004, .0085, WINE, sub=2)
    c.torus(0, .006, .0, .008, .0025, SILV, n=12, k=5, axis="z")
    # nine tails
    lash = g.part("lash", (0, -.05, .186), dict(kind="lash"))
    p, t, a, up = B.at(B.L)
    O = Vector((0, -.05, .186))
    SPOT = [(((i + .3) / 8.3) ** .5 * cos(2.4 * i + .5), ((i + .3) / 8.3) ** .5 * sin(2.4 * i + .5)) for i in range(9)]
    LONG = [.265, .3, .235, .28, .21, .305, .25, .285, .225]
    for i, (u, v) in enumerate(SPOT):
        q = p - O + (a * u + up * v) * .05 - t * .008
        out = a * u + up * v
        L = LONG[i]
        d = Vector((u * .055, 0, .035 + v * .055))
        P = [q, q + t * .03 + out * .008, q + t * .05 + d * .6 + Vector((0, -.035, 0)), q + t * .055 + d * 1.0 + Vector((0, -L * .45, 0)), q + t * .045 + d * 1.15 + Vector((u * .012, -L * .75, .004)), q + t * .03 + d * 1.3 + Vector((u * .02, -L, .012 * sin(i * 2.2)))]
        lash.lathe(*(q + t * .002), [(.0105, -.004), (.0105, .002), (.0075, .004)], BRONZE_R, n=8, axis="z")
        W = beads(lash, [tuple(w) for w in P], .009, .0215, SILV)
        with W.on(lash, W.L):
            weight(lash, .0205)
    k = g.loose("x_link")
    with k.at(0, 0, 0, rz=LEAN):
        for i in range(3):
            e = i * 2 * PI / 3
            P = [(.031 * cos(e + q * .5), .031 * sin(e + q * .5), q * .066) for q in (-1, -.5, 0, .5, 1)]
            W = Way(P, 4)
            k.tube([tuple(W.spot(W.L * j / 4)) for j in range(5)], .0055, SILV if i else BRONZE_R, n=4)
            for j in range(4):
                with W.on(k, W.L * (j + .5) / 4):
                    r = .0135
                    k.lathe(0, 0, 0, [(0, -r), (r * .7, -r * .7), (r, 0), (r * .7, r * .7), (0, r)], SILV if i else BRONZE_R, n=7, axis="z", soft=80)
    h = g.loose("x_hook")
    with h.at(0, 0, 0, rz=LEAN):
        h.lathe(0, 0, 0, [(0, -.06), (.034, -.058), (.037, -.05), (.03, -.042), (.036, -.026), (.038, -.019), (0, -.016)], BRONZE_R, n=10, axis="z")
        for i in range(5):
            e = i * 2 * PI / 5
            r = .028 if i % 2 else .052
            q = (r * cos(e), r * sin(e), .035 if i % 2 else .012)
            h.rod((r * .3 * cos(e), r * .3 * sin(e), -.02), q, .0055, SILV, 4)
            with aim(h, (0, 0, 0), q) as L:
                with h.at(0, L, 0, rx=-PI / 2):
                    weight(h, .021, 7)


# ================================================================ Double Chain Whip
IVORY = M("f1e6cb", .35, 0, edge="fffaf0", vary=.04)
GOLD = M("e2ad48", .28, .55, edge="ffe9b0", vary=.04)
WHITEG = M("c7ced3", .26, .55, edge="ffffff", vary=.03)
LAPIS = M("26479c", .3, .1, edge="7fa0e6", vary=.12, scale=20)


def twist(m, W, s0, s1, size, mats=(WHITEG, GOLD), pitch=5.6, n=5, per=8, turn=0.):
    """Two strands laid round each other. size(s): how thick the rope is there"""
    A, s, k = [], s0, 0
    a = turn
    while s < s1:
        A.append((s, a))
        r = size(s)
        s += pitch * r / per
        a += 2 * PI / per
    A.append((s1, a - 2 * PI / per * (s - s1) / (pitch * size(s1) / per)))
    for j, mat in enumerate(mats):
        P, R = [], []
        for s, a in A:
            p, _, x, y = W.at(s)
            r = size(s)
            q = a + j * 2 * PI / len(mats)
            P.append(p + (x * cos(q) + y * sin(q)) * r * .5)
            R.append(r * .56)
        N = len(P) - 1
        strap(m, P, lambda t: 2 * R[round(t * N)], lambda t: 2 * R[round(t * N)], mat, k=n, sq=1, soft=80)


@fused("whip+whip", muzzle=[0, 0, .39], junk=[[.027, 0, .1], [-.027, 0, .1], [0, -.026, .13]], mag=[.09, -.01, .2],
       flash=dict(kind="ring", col="#ffe9b0", size=.42), fx=[dict(kind="spark", at=[0, 0, .4], when="fire", col="#ffe9b0", n=5), dict(kind="spark", at=[0, 0, -.2], when="fire", col="#e8f0ff", n=5)])
def double_chain_whip(g):
    b = g.body
    C = .095  # the middle of the staff

    def half(s):
        """One half of the staff, s = 1 the front"""
        z = lambda v: C + s * v

        def turn(prof, mat, n=20, m=b, at=0., soft=None):
            pr = [(r, z(v) - at) for r, v in prof]
            m.lathe(0, 0, 0, pr if s > 0 else pr[::-1], mat, n=n, axis="z", soft=soft)
        # grip of ivory rings with blue between
        turn([(.0185, .026), (.0185, .196)], LAPIS, 16)
        for i in range(9):
            v = .034 + i * .0185
            w = .0228 + .0014 * sin(PI * (i + .5) / 9)
            turn([(.0185, v), (w, v + .003), (w, v + .011), (.0185, v + .014)], IVORY, 14, soft=60)
        turn([(.0225, .016), (.0265, .019), (.0265, .025), (.0225, .03), (.019, .0305)], GOLD)
        # the end that turns with the chain: a gold flower cup on a blue knop
        e = g.part("front" if s > 0 else "rear", (0, 0, z(.2)), dict(kind="spin", axis="z", idle=0, fire=2.5 * s))
        a = z(.2)
        turn([(.0185, .197), (.027, .199), (.0285, .203), (.027, .208), (.021, .21)], GOLD, m=e, at=a)
        turn([(.02, .209), (.0275, .216), (.0305, .227), (.0275, .238), (.02, .245)], LAPIS, m=e, at=a, soft=70)
        for i in range(8):
            q = i * PI / 4
            P = [(r * cos(q), r * sin(q), z(v) - a) for r, v in ((.0215, .21), (.029, .2175), (.0322, .227), (.029, .2365), (.0215, .244))]
            e.tube(P, .0022, GOLD, n=4)
        turn([(.02, .244), (.0235, .247), (.0235, .252), (.02, .255), (.0225, .264), (.029, .274), (.0305, .279), (.0275, .281), (.0215, .27), (0, .268)], GOLD, m=e, at=a)
    half(1)
    half(-1)
    # the join in the middle: one ring for two whips
    b.lathe(0, 0, 0, [(.0225, C - .017), (.0275, C - .012), (.0305, C - .004), (.0305, C + .004), (.0275, C + .012), (.0225, C + .017)], WHITEG, n=24, axis="z", soft=60)
    for i in range(8):
        a = i * PI / 4
        with aim(b, (.0295 * cos(a), .0295 * sin(a), C), (.05 * cos(a), .05 * sin(a), C)):
            b.lathe(0, 0, 0, [(.0056, 0), (.0056, .0016), (.0038, .0036), (0, .0044)], LAPIS if i % 2 else GOLD, n=8)
    lash = g.part("lash", (0, 0, C), dict(kind="lash"))
    for s in (1, -1):
        # a ram's horn: over the end, down and in, and out to the side
        P = [(0, 0, s * .262), (0, .001, s * .28)]
        for i in range(34):
            t = i / 33
            a = math.radians(78 - t * 520)
            R = .125 - .088 * t ** .85
            P.append((s * (.004 + .085 * t ** 1.3), -.125 + R * sin(a), s * (.272 + R * cos(a))))
        W = Way(P, 3, side=(s, 0, 0))
        size = lambda q: (.0235 - .0115 * max(0, min(1, q / W.L))) * min(1, .74 + q * 6)
        twist(lash, W, 0, W.L, size)
        for i in range(1, 8):
            u = W.L * (i / 8) ** .92
            r = size(u)
            with W.on(lash, u):
                lash.lathe(0, 0, 0, [(r * .8, -r * .4), (r * 1.26, -r * .22), (r * 1.26, r * .22), (r * .8, r * .4)], IVORY, n=12, axis="z", soft=70)
        with W.on(lash, W.L):
            tip(lash, .62)
    k = g.loose("x_link")
    with k.at(0, 0, 0, rz=LEAN):
        W = Way([(0, 0, -.066), (0, 0, 0), (0, 0, .066)], 4)
        twist(k, W, .004, W.L - .004, lambda s: .0235, pitch=5.6, n=7, per=10)
        k.lathe(0, 0, -.066, [(.014, -.008), (.0265, -.006), (.0285, 0), (.0265, .006), (.014, .008)], IVORY, n=14, axis="z", soft=70)
    h = g.loose("x_hook")
    with h.at(0, 0, 0, rz=LEAN):
        tip(h, 1.15)


def tip(m, s):
    """A gold bud on an ivory ring. Along +Z"""
    with m.at(0, 0, 0, s=s):
        m.lathe(0, 0, 0, [(.016, -.014), (.026, -.011), (.029, -.003), (.026, .005), (.016, .008)], IVORY, n=16, axis="z", soft=70)
        m.lathe(0, 0, 0, [(.017, .006), (.024, .014), (.0285, .028), (.0265, .044), (.0175, .062), (.008, .074), (0, .078)], GOLD, n=16, axis="z", soft=70)
        for i in range(4):
            a = i * PI / 2
            m.tube([(r * cos(a), r * sin(a), z) for r, z in ((.018, .007), (.0275, .02), (.029, .032), (.0225, .054), (.0085, .075))], .0028, WHITEG, n=5)


# ================================================================ Hedge Trimmer
GREEN = M("3f8a3c", .34, .1, edge="b9e29a", vary=.05)
GREEN_D = M("24512a", .5, .1, edge="6fa568")
PAINT = M("f2e7c9", .36, 0, edge="fffaf0", vary=.04)
TOOTH = M("dfe5e8", .28, .3, edge="ffffff", vary=.03)
TOOTH_D = M("8d9aa3", .38, .4, edge="d4dee3")
GUM = M("2a2e2c", .75, 0, edge="606863")


def comb(L, w, h, n, off=0.):
    """The outline of a cutter bar along the first axis: n pointed teeth to a side, w half the width of the bar, h how far a tooth stands out"""
    p = L / n
    up = [(0, w)]
    for i in range(n + (1 if off else 0)):
        a = (i + off) * p - (p if off else 0)
        for u, v in ((.06, 0), (.5, h), (.94, 0)):
            q = a + u * p
            if 0 < q < L:
                up.append((q, w + v))
    up.append((L, w))
    return up[::-1] + [(a, -b) for a, b in up]


def bar(m, L, n, w=.012, h=.024, x=0., bev=.0012, spine=True):
    """A cutter bar from 0 to L along +Z, teeth up and down: a fixed comb under a sliding one, a cream rail along the middle"""
    m.prism(comb(L, w, h, n), .0044, TOOTH, x=x - .0023, axis="x", bev=bev)
    m.prism(comb(L, w, h * .92, n, .5), .004, TOOTH_D, x=x + .0021, axis="x", bev=0)
    if spine:
        for s in (-1, 1):
            m.box(x + s * .0062, -.0078, L / 2, .005, .0156, L * .84, PAINT, bev=.0015 if s < 0 else 0)
            for i in range(2):
                m.lathe(x + s * .0085, 0, L * (.26 + .48 * i), [(.0052, 0), (.0036, s * .0028), (0, s * .003)][::s], BRASS, n=7, axis="x")


def hinge(m, r=.017, w=.026):
    m.cyl(-w / 2, 0, 0, r, w, GREEN, n=14, axis="x", bev=.002)
    m.cyl(-w / 2 - .003, 0, 0, r * .55, w + .006, BRASS, n=10, axis="x")


@fused("sawcaster+whip", muzzle=[0, 0, .25], junk=[[.05, -.02, .09], [0, -.05, .16], [.03, .052, .15]], mag=[.09, 0, .16],
       flash=dict(kind="spit", col="#e8ffd0", size=.36), fx=[dict(kind="smoke", at=[.056, .032, .21], when="fire", col="#cfd4c4", n=5), dict(kind="spark", at=[0, 0, .25], when="fire", col="#fff2c0", n=5)])
def hedge_trimmer(g):
    b = g.body
    # rubber grip
    b.lathe(0, 0, 0, [(0, -.136), (.022, -.135), (.026, -.131), (.026, -.124), (.0215, -.12)] + wound(.0245, -.118, .046, 7, .0025, lambda t: .94 + .09 * sin(PI * t)) + [(.026, .052), (.026, .06)], GUM, n=14, axis="z", soft=60)
    # the guard: a flat green strap that turns into the housing
    G = Way([(0, .02, .088), (0, .066, .05), (0, .082, .0), (0, .082, -.07), (0, .068, -.12), (0, .03, -.142), (0, -.006, -.134)], 6)
    strap(b, [tuple(G.spot(G.L * i / 20)) for i in range(21)], lambda t: .034 - .014 * t, .009, GREEN, k=10)
    screw(b, (0, .0, -.139), (0, 0, -1), .008, BRASS, h=.004)

    def house(t):
        t.lathe(0, 0, 0, [(0, .05), (.03, .054), (.043, .072), (.05, .1), (.05, .15), (.042, .176), (.03, .19), (.028, .215), (0, .216)], GREEN, n=24, axis="z")
        t.cyl(.0, .008, .125, .046, .05, GREEN, n=24, axis="x")
        t.rod((0, .03, .1), (0, .052, .06), .014, GREEN, 12)
        t.box(0, -.052, .125, .05, .05, .07, GREEN, bev=.01)
    cast(b, GREEN, house, voxel=.004, smooth=5, tris=1000)
    # cooling fins on top
    for i in range(5):
        z = .098 + i * .0135
        q = .05 - .1 * abs(i - 1.6) ** 2 * .012
        b.lathe(0, 0, 0, [(.045, z), (q + .0065, z + .001), (q + .0065, z + .0045), (.045, z + .0055)], PAINT, n=24, axis="z")
    # gear head
    b.lathe(0, 0, 0, [(.028, .196), (.033, .199), (.033, .211), (.027, .215), (.024, .232), (0, .233)], BRASS, n=20, axis="z")
    # starter: a round cream cover with slots, the wheel seen turning behind it
    X0 = -.05
    b.lathe(X0, .008, .125, [(.031, .002), (.031, -.004), (.0325, -.0125), (.038, -.0125), (.043, -.008), (.043, 0), (.041, .004)], PAINT, n=26, axis="x")
    for i in range(3):
        a = i * 2 * PI / 3 + .5
        b.beam((X0 - .009, .008 + .009 * cos(a), .125 + .009 * sin(a)), (X0 - .009, .008 + .034 * cos(a), .125 + .034 * sin(a)), .005, .007, PAINT, bev=.0012)
    b.lathe(X0 - .004, .008, .125, [(0, -.0115), (.008, -.0105), (.011, -.0075), (.011, 0)], BRASS, n=16, axis="x")
    w = g.part("wheel", (X0, .008, .125), dict(kind="spin", axis="x", idle=.4, fire=7))
    w.cyl(-.002, 0, 0, .031, .003, GREEN_D, n=20, axis="x")
    for i in range(7):
        a = i * 2 * PI / 7
        w.beam((-.004, .012 * cos(a), .012 * sin(a)), (-.004, .029 * cos(a + .35), .029 * sin(a + .35)), .003, .005, TOOTH, bev=0)
    # pull cord with a cross handle
    p = g.part("cord", (X0 - .006, -.03, .1), dict(kind="slide", by=[-.05, -.05, -.06], back=.35))
    p.tube([(.05, .062, .064), (0, .012, .004), (-.003, -.004, -.004), (-.005, -.022, -.01)], .003, PAINT, n=6)  # the rest of the cord is wound up inside
    with aim(p, (0, -.024, -.034), (-.01, -.022, .012)) as L:
        p.lathe(0, 0, 0, [(0, 0), (.0065, .001), (.0085, .008), (.0065, L / 2), (.0085, L - .008), (.0065, L - .001), (0, L)], BRASS, n=10)
    # exhaust on the near side, tank cap under it
    b.lathe(.046, .006, .135, [(.021, 0), (.021, .012), (.017, .017), (0, .018)], TOOTH_D, n=18, axis="x")
    b.tube(curve([(.058, .006, .135), (.066, .014, .15), (.062, .026, .185), (.056, .032, .205)], 4), .0085, TOOTH_D, n=9)
    b.cyl(.056, .032, .2055, .006, .001, HOLE, n=8, axis="z")
    b.lathe(0, -.052, .125, [(.0, -.013), (.014, -.012), (.016, -.008), (.016, .0), (.013, .003)], BRASS, n=14)
    # throttle
    v = g.part("throttle", (0, -.024, .058), dict(kind="swing", axis="x", angle=.35, time=.16))
    sweep(v, curve([(0, .006, .0), (0, -.012, -.006), (0, -.018, -.03), (0, -.012, -.055)], 4), oval(1, 1, 6, 3), BRASS, scale=lambda t: (.0075, .0035))
    # the bar: jointed, folded to and fro like a rule
    lash = g.part("lash", (0, 0, .232), dict(kind="lash"))
    Z = [(0, 0), (.19, -.05), (-.07, -.135), (.19, -.215), (-.045, -.295), (.13, -.35)]
    N = [5, 7, 7, 6, 5]
    for i, ((z0, y0), (z1, y1)) in enumerate(zip(Z, Z[1:])):
        L = math.hypot(z1 - z0, y1 - y0)
        with lash.at(.0085 if i % 2 else -.0085, y0, z0, rx=-math.atan2(y1 - y0, z1 - z0)):
            lash.box(0, -.0085, L / 2, .0088, .017, L, TOOTH_D, bev=0)
            with lash.at(0, 0, .02):
                bar(lash, L - (.04 if i < 4 else .02), N[i])
            if i == 4:
                blunt(lash, L, 1.)
        if i:
            with lash.at(0, y0, z0):
                hinge(lash, w=.034)
    lash.cyl(-.018, 0, 0, .0145, .022, BRASS, n=14, axis="x", bev=.0015)
    k = g.loose("x_link")
    with k.at(0, 0, 0, rz=LEAN + PI / 2):
        with k.at(0, 0, -.058):
            bar(k, .116, 3, w=.014, h=.034, bev=0)
        with k.at(0, 0, -.066):
            hinge(k, .015, .024)
    h = g.loose("x_hook")
    with h.at(0, 0, 0, rz=LEAN + PI / 2):
        with h.at(0, 0, -.06):
            bar(h, .08, 2, w=.014, h=.034, bev=0)
        blunt(h, .03, 1.3)


def blunt(m, z, s):
    """The round nose of the bar"""
    m.lathe(-.007 * s, 0, z, [(0, 0), (.02 * s, 0), (.023 * s, .003 * s), (.023 * s, .011 * s), (.02 * s, .014 * s), (0, .014 * s)], GREEN, n=18, axis="x")
    m.lathe(-.0095 * s, 0, z, [(0, 0), (.009 * s, .001), (.009 * s, .018 * s), (0, .019 * s)], BRASS, n=12, axis="x")
