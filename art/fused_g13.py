"""Fused guns that ask you to stand still: a gatehouse, a button punch, a rope bridge, a very long bow and a scarecrow."""
from fuse_lib import *
import random


def pole(p1, p2, u1, u2):
    """The one point in the (z, y) plane about which a bar turns when its end goes from p1 to p2 and its way of pointing from u1 to u2. Returns it and the angle about X"""
    a = math.atan2(u2[0], u2[1]) - math.atan2(u1[0], u1[1])  # from up toward ahead
    c, s = cos(a), sin(a)

    def R(v):  # (z, y)
        return (v[1] * s + v[0] * c, v[1] * c - v[0] * s)
    q = R(p1)
    dz, dy = p2[0] - q[0], p2[1] - q[1]
    # (I - R) C = d
    A = ((1 - c, -s), (s, 1 - c))
    det = A[0][0] * A[1][1] - A[0][1] * A[1][0]
    return ((dz * A[1][1] - dy * A[0][1]) / det, (A[0][0] * dy - A[1][0] * dz) / det), a


def crag(m, st, mat, n=11, seed=3, rough=.16):
    """Broken rock through stations (z, y, half width, half height), flat facets"""
    rnd = random.Random(seed)
    vs, fs = [], []
    for k, (z, y, w, h) in enumerate(st):
        for i in range(n):
            a = 2 * PI * (i + .5 * (k % 2)) / n
            q = 1 + rnd.uniform(-rough, rough) * (1 if sin(a) < .3 else .15)
            vs.append((w * cos(a) * q, y + h * sin(a) * q * (1.25 if sin(a) < 0 else .9), z + rnd.uniform(-.012, .012)))
    K = len(st)
    for k in range(K - 1):
        for i in range(n):
            a, b, c, d = k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i
            fs += [(a, b, d), (b, c, d)] if k % 2 == 0 else [(a, b, c), (a, c, d)]
    fs += [tuple(range(n)), tuple(range((K - 1) * n, K * n))]
    solid(m, vs, fs, mat, 12)


def links(m, a, b, mat, n, r=.0032, w=.0085, k=4):
    """A chain of n oval links from a to b"""
    a, b = Vector(a), Vector(b)
    with aim(m, a, b) as L:
        p = L / n
        for i in range(n):
            m.stack.append(m.stack[-1] @ Matrix.Translation((0, p * (i + .5), 0)) @ Matrix.Rotation(PI / 2 * (i % 2), 4, "Y"))
            h = p * .5 + r * .9
            m.tube([(w * .62 * cos(t) * 1.0, h * sin(t), 0) for t in (.5, PI / 2, PI - .5, PI + .5, 1.5 * PI, 2 * PI - .5)], r, mat, n=k, closed=True)
            m.stack.pop()


def pennant(m, L, h, mat, mat2=None, wave=.012, fork=True, th=.0022):
    """A flag that flies back (-Z) from its pole at 0,0,0, hung by its front edge"""
    N = 6
    vs, fs = [], []
    for i in range(N + 1):
        t = i / N
        z, x, q = -L * t, wave * sin(t * 5.2) * (0.3 + t), h * (1 - .45 * t) / 2
        zf = z + (L * .24 if i == N and fork else 0)
        for s in (-1, 1):
            vs += [(x + s * th / 2, q, z), (x + s * th / 2, 0, zf), (x + s * th / 2, -q, z)]
    for i in range(N):
        a, b = i * 6, i * 6 + 6
        fs += [(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1), (a + 3, b + 3, b + 4, a + 4), (a + 4, b + 4, b + 5, a + 5), (a, b, b + 3, a + 3), (a + 2, a + 5, b + 5, b + 2)]
    fs += [(0, 3, 4, 1), (1, 4, 5, 2), (N * 6, N * 6 + 1, N * 6 + 4, N * 6 + 3), (N * 6 + 1, N * 6 + 2, N * 6 + 5, N * 6 + 4)]
    solid(m, vs, fs, mat, 60)


GOLD = M("e6b44a", .34, .5, edge="fff0b8")
RED = M("d2322c", .5, 0, edge="ff8f78", vary=.04)

# ================================================================ Drawbridge: a gatehouse round the great spring, whose bridge falls when it shoots
SAND = M("ecd3a2", .75, 0, edge="fff2d2", vary=.07, scale=9)
SAND_D = M("d6b67e", .8, 0, edge="f3dcae", vary=.08, scale=9)
ROCK = M("a39182", .85, 0, edge="d8c8b4", vary=.12, scale=7)
SAND_L = M("f7e6c4", .72, 0, edge="fffaf0", vary=.05)
SKY = M("3d9be0", .28, .05, edge="aee0ff", vary=.06)
SKY_D = M("2673b8", .32, .05, edge="8cc8f5", vary=.05)
OAK = M("a9713c", .6, 0, vary=.16, scale=11, streak=.2, edge="d9a468")
IRONB = M("4a5560", .42, .5, edge="aebbc4")
DARK = M("3a2f2b", .8, 0, wear=0)
LAMP = Mat("ffc860", .5, glow=.8, wear=0, dirt=0, vary=.03)

DB_H, DB_A, DB_L, DB_UP = (.225, -.035), (.150, .118), .335, math.radians(43)  # hinge, chain hole, length of the bridge, how far it stands up


@fused("spiker+tramdoor", muzzle=[0, .04, .56], load=[-.1, -.45, .31, .42, .05, 0], R=dict(p=[0, -.13, -.008]), L=dict(p=[0, -.13, .2]), mag=[0, .06, .1], off=[.16, .06, .02], act=[.135, .05, -.165], turn=.06,
       junk=[[.092, -.03, -.09], [-.092, -.03, -.09], [0, -.09, .1]], flash=dict(kind="star", col="#ffe0a0", size=.55), line="#ffd890",
       fx=[dict(kind="smoke", at=[0, .03, .26], when="fire", col="#e6d6b4", n=4), dict(kind="spark", at=[0, .04, .3], when="fire", col="#ffd070", n=5)])
def drawbridge(g):
    b = g.body
    TX, TZ, TR = .098, .15, .056
    # rock the castle stands on, drawn in under it toward the hands
    crag(b, [(-.24, -.046, .034, .014), (-.195, -.056, .076, .03), (-.12, -.06, .09, .034), (-.045, -.05, .078, .024), (.03, -.048, .078, .022), (.1, -.058, .11, .034), (.165, -.062, .126, .038), (.222, -.054, .09, .03), (.245, -.044, .05, .018)], ROCK)
    # moat: a band of blue glaze with a gold lip
    def yard(o, n=9):
        """Outline of the yard, o wider: straight sides, round at the back"""
        w, zb = .078 + o, -.13
        return [(w, .12)] + [(w * cos(a), zb - (w + .012) * sin(a)) for a in [PI * i / n for i in range(n + 1)]] + [(-w, .12)]
    b.prism(yard(.011), .016, SKY, y=-.044, axis="y", bev=.004)
    b.prism(yard(.006), .007, GOLD, y=-.029, axis="y", bev=.002)
    # curtain wall, hollow, with its walk and merlons
    out, inn = yard(0), yard(-.017)
    b.prism(yard(-.004), .02, SAND_D, y=-.034, axis="y", bev=0)
    n = len(out)
    vs = [(x, y, z) for y, P in ((-.023, out), (.058, out), (.058, inn), (-.016, inn)) for x, z in P]
    fs = [(r * n + i, r * n + i + 1, ((r + 1) % 4) * n + i + 1, ((r + 1) % 4) * n + i) for r in range(4) for i in range(n - 1)] + [(0, n, 2 * n, 3 * n), (n - 1, 2 * n - 1, 3 * n - 1, 4 * n - 1)]
    solid(b, vs, fs, SAND, 30)
    cop = [(x, z) for x, z in yard(.004)]
    vs = [(x, y, z) for y, P in ((.056, cop), (.063, cop), (.063, inn), (.056, inn)) for x, z in P]
    solid(b, vs, fs, SAND_L, 30)
    P = [Vector((x, 0, z)) for x, z in yard(-.0065, 24)]
    run = [0]
    for p, q in zip(P, P[1:]):
        run.append(run[-1] + (q - p).length)

    def on(s):
        for i in range(len(P) - 1):
            if s <= run[i + 1] + 1e-6:
                t = (s - run[i]) / (run[i + 1] - run[i])
                return P[i].lerp(P[i + 1], t), (P[i + 1] - P[i]).normalized()
    N = 13
    for i in range(N):
        s = .062 + (run[-1] - .124) * i / (N - 1)
        p, d = on(s)
        r = math.atan2(d.x, d.z)
        if abs(p.x) > .05 and -.185 < p.z < -.145:
            continue  # the shaft of the windlass lies here
        b.box(p.x, .062, p.z, .0215, .022, .023, SAND, bev=0, ry=r)
        b.box(p.x, .083, p.z, .0255, .006, .027, SAND_L, bev=0, ry=r)
    # slits in the wall, and a few stones that stand proud
    for s in (-1, 1):
        for z in (-.095, .0):
            b.box(s * .0775, .0, z, .004, .034, .007, DARK, bev=0)
            b.box(s * .0785, .034, z, .005, .005, .017, SAND_L, bev=0)
        for z, y, w in ((-.05, .038, .03), (-.065, .008, .024), (-.03, -.012, .028), (.045, .02, .03), (.035, -.014, .022), (-.125, .024, .024), (-.12, -.012, .026)):
            b.box(s * .0775, y, z, .005, .0135, w, SAND_L if y > .02 else SAND_D, bev=0)
    # the two towers
    for s in (-1, 1):
        x = s * TX
        pr, R = [(TR * .6, -.083), (TR * .92, -.066), (TR + .006, -.048), (TR + .006, -.036)], TR
        b.lathe(x, 0, TZ, pr + [(R, -.032)], SAND_D, n=16)
        c = [(R, -.032)]
        for k in range(3):
            y0 = -.032 + k * .049
            c += [(R, y0 + .0465), (R - .0028, y0 + .0477), (R, y0 + .049)]
        b.lathe(x, 0, TZ, c, SAND, n=16, soft=25)
        b.lathe(x, 0, TZ, [(R - .002, .115), (R + .0115, .13), (R + .0115, .145)], SAND_L, n=18, soft=30)
        for k in range(9):  # corbels under the walk
            a = 2 * PI * k / 9 + .3
            if sin(a) * s < -.5:
                continue
            b.box(x + (R + .003) * sin(a), .112, TZ + (R + .003) * cos(a), .014, .018, .014, SAND_L, bev=0, ry=a)
        for k in range(9):  # stones of a lighter bed
            a, y = k * 2.4 + s, -.0315 + (k % 3) * .049
            if sin(a) * s < -.55 or (abs(cos(a) - 1) < .1 and y > .06):
                continue
            b.box(x + (R - .0008) * sin(a), y, TZ + (R - .0008) * cos(a), .027, .046, .006, SAND_L if k % 3 else SAND_D, bev=0, ry=a)
        # roof of glazed tiles in four rows, ball and staff
        roof = []
        for (r0, y0), (r1, y1) in zip([(R + .021, .142), (.0545, .179), (.031, .223)], [(.0495, .182), (.0265, .226), (.0045, .285)]):
            roof += [(r0, y0), (r1, y1)]
        b.lathe(x, 0, TZ, [(0, .146), (R + .016, .141)] + roof[:2], SKY, n=18, soft=20)
        b.lathe(x, 0, TZ, [(.047, .18)] + roof[2:4], SKY_D, n=18, soft=20)
        b.lathe(x, 0, TZ, [(.024, .224)] + roof[4:], SKY, n=18, soft=20)
        b.lathe(x, 0, TZ, [(R + .012, .1395), (R + .0235, .1415), (R + .0225, .1455)], GOLD, n=18)
        b.lathe(x, 0, TZ, [(.004, .28), (.009, .289), (.0028, .299), (.0022, .336), (.0045, .338), (0, .344)], GOLD, n=6)
        f = g.part("flag%d" % (s > 0), (x, .317, TZ), dict(kind="lag", axis="y", angle=.5))
        pennant(f, .085, .034, RED)
        # a lit window in the side and slits ahead
        a = s * 1.45
        for rr, w, h, mt in ((R + .0005, .024, .038, GOLD), (R + .002, .017, .031, LAMP)):
            with b.at(x + rr * sin(a), .055, TZ + rr * cos(a), ry=a):
                b.prism([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h * .22), (w * .3, h * .42), (0, h / 2), (-w * .3, h * .42), (-w / 2, h * .22)], .004, mt, bev=0)
        with b.at(x + (R + .0045) * sin(a), .055, TZ + (R + .0045) * cos(a), ry=a):
            b.box(0, -.0155, 0, .0022, .031, .0018, GOLD, bev=0)
            b.box(0, -.002, 0, .017, .0022, .0018, GOLD, bev=0)
        # where the chain goes in
        ring(b, (x, DB_A[1], TZ + R + .001), (0, 0, 1), .011, .0035, IRONB, n=10, k=4)
        b.cyl(x, DB_A[1], TZ + R - .003, .010, .0045, HOLE, n=8, axis="z")
    # gate between them: an arch, a gallery with merlons, a shield
    def gate(t):
        t.box(0, -.04, .155, .1, .155, .07, SAND, bev=0)

    def way(t):
        t.prism([(-.034, -.05), (.034, -.05), (.034, .04)] + [(.034 * cos(a), .04 + .036 * sin(a)) for a in [PI * i / 8 for i in range(1, 8)]] + [(-.034, .04)], .2, SAND, z=.155, bev=0)
    cut(b, SAND, gate, way, bev=.002)
    b.box(0, .104, .163, .098, .012, .092, SAND_L, bev=.003)
    for x in (-.03, 0, .03):
        for z in (.125, .2):
            b.box(x, .115, z, .018, .017, .015, SAND, bev=0)
            b.box(x, .131, z, .021, .005, .018, SAND_L, bev=0)
    b.prism([(-.017, .034), (.017, .034), (.017, .012), (.011, .0), (0, -.008), (-.011, .0), (-.017, .012)], .006, RED, y=.079, z=.1925, bev=.0018)
    b.box(0, .083, .196, .004, .026, .002, GOLD, bev=0), b.box(0, .097, .196, .022, .004, .002, GOLD, bev=0)
    # the grating, drawn up into the gallery
    pc = g.part("grating", (0, .03, .181), dict(kind="slide", by=[0, .036, 0], back=.7))
    for x in (-.024, -.008, .008, .024):
        pc.lathe(x, 0, 0, [(0, -.034), (.0034, -.024), (.0034, .034)], IRONB, n=5)
    for y in (-.014, .006, .026):
        pc.box(0, y, .003, .062, .005, .004, IRONB, bev=0)
    # the great spring and the ram on its rod
    b.cyl(0, .022, -.205, .0095, .3, STEEL, n=8, axis="z")
    for z in (-.196, .118):
        b.lathe(0, .022, z, [(.0, -.006), (.033, -.004), (.033, .006), (.0, .007)], GOLD, n=12, axis="z")
    ram = g.part("ram", (0, .022, .05), dict(kind="pull", by=[0, 0, -.085]))
    ram.lathe(0, 0, 0, [(.0, -.022), (.031, -.019), (.031, .015), (.0, .019)], RED, n=14, axis="z")
    ram.lathe(0, 0, 0, [(.0305, -.008), (.0336, -.0025), (.0305, .003)], GOLD, n=14, axis="z")
    sp = g.part("spring", (0, .022, -.112), dict(kind="slide", by=[0, 0, .03], back=.35))
    helix(sp, .026, .0052, -.078, .045, 6, COPPER, per=10, n=4)
    # the spike in the gateway
    s_ = g.part("spike", (0, .022, .12), dict(kind="slide", by=[0, 0, .12], back=.5, also=dict(kind="drop", by=[0, .02, .3])))
    castle_spike(s_, .012, .125, .55)
    # the bridge
    H = DB_H
    b.cyl(-.062, H[1], H[0], .0075, .124, IRONB, n=10, axis="x")
    for s in (-1, 1):
        b.lathe(s * .06, H[1], H[0], [(0, -.006), (.012, -.006), (.012, .006), (0, .006)], GOLD, n=10, axis="x")
    d = g.part("bridge", (0, H[1], H[0]), dict(kind="open", axis="x", angle=DB_UP, when="fire"))
    W = .125
    with d.at(rx=-DB_UP):
        for i in range(8):
            z = .02 + i * (DB_L - .03) / 7.6
            d.box(0, .003, z + .017, W * (1 - .012 * (i % 3)), .013, .0375, OAK if i % 2 else OAK.but(color="bd8549"), bev=.003)
        for s in (-1, 1):
            d.box(s * .046, -.0085, DB_L * .5 + .006, .017, .0125, DB_L - .004, SKY_D, bev=0)
            d.box(s * (W / 2 - .004), .014, DB_L * .52 + .006, .012, .009, DB_L - .03, SKY, bev=.0028)
            d.box(s * .046, .0145, .066, .013, .004, .12, IRONB, bev=0)
            d.lathe(s * .046, 0, 0, [(0, -.009), (.0115, -.009), (.0115, .009), (0, .009)], IRONB, n=10, axis="x")
            for z in (.035, .075, .115):
                d.lathe(s * .046, .018, z, [(.0045, 0), (.003, .003), (0, .004)], GOLD, n=6)
            # the eye the chain is made fast to
            d.box(s * TX * .9, .0, DB_L - .028, .05, .014, .02, IRONB, bev=0)
            ring(d, (s * TX, .016, DB_L - .028), (1, 0, 0), .0085, .0032, GOLD, n=8, k=4)
        d.box(0, .001, DB_L + .004, W + .012, .02, .018, IRONB, bev=.004)
        # what is painted on the outside: a red shield with a gold key
        with d.at(0, -.0165, DB_L * .55, rx=PI / 2):
            sh = [(-.043, .06), (.043, .06), (.043, .0), (.033, -.036), (0, -.064), (-.033, -.036), (-.043, .0)]
            d.prism([(x * 1.12, y * 1.1) for x, y in sh], .008, GOLD, z=0, bev=.0025)
            d.prism(sh, .008, RED, z=.0035, bev=.002)
            d.torus(0, .028, .0085, .0125, .0042, GOLD, n=12, k=5, axis="z")
            d.box(0, -.038, .0085, .0075, .055, .005, GOLD, bev=.0015)
            for y, w in ((-.037, .02), (-.024, .015)):
                d.box(w / 2, y, .0085, w, .0065, .005, GOLD, bev=0)
    # chains: they come out of the towers as the bridge falls
    e = DB_L - .028
    def eye(a):
        return (H[0] + e * cos(a) - .016 * sin(a), H[1] + e * sin(a) + .016 * cos(a))
    hole = (TZ + TR, DB_A[1])
    E1, E2 = eye(DB_UP), eye(0)

    def way_(E):
        v = (E[0] - hole[0], E[1] - hole[1])
        L = math.hypot(*v)
        return (v[0] / L, v[1] / L), L
    (u1, L1), (u2, L2) = way_(E1), way_(E2)
    C, ang = pole(E1, E2, u1, u2)
    for s in (-1, 1):
        ch = g.part("chain%d" % (s > 0), (s * TX, C[1], C[0]), dict(kind="open", axis="x", angle=round(ang, 4), when="fire"))
        a0 = (E1[0] - u1[0] * L2, E1[1] - u1[1] * L2)
        links(ch, (0, a0[1] - C[1], a0[0] - C[0]), (0, E1[1] - C[1], E1[0] - C[0]), GOLD, 10, r=.0032, w=.012, k=3)
    # windlass
    w = g.part("windlass", (0, .05, -.165), dict(kind="step", axis="x", angle=1.257, time=.5))
    w.cyl(-.118, 0, 0, .0085, .236, STEEL_D, n=10, axis="x")
    for s in (-1, 1):
        w.lathe(s * .108, 0, 0, [(0, -.012), (.019, -.012), (.019, .012), (0, .012)], GOLD, n=10, axis="x")
        w.torus(s * .108, 0, 0, .046, .0065, SKY, n=15, k=4, axis="x")
        for i in range(5):
            a = 2 * PI * i / 5
            c_, s_a = cos(a), sin(a)
            w.rod((s * .108, .015 * c_, .015 * s_a), (s * .108, .058 * c_, .058 * s_a), .0044, OAK, 6)
            w.ball(s * .108, .064 * c_, .064 * s_a, .009, RED, sub=1)
    for s in (-1, 1):
        b.lathe(s * .078, .05, -.165, [(.013, -.011), (.0175, 0), (.013, .013)], GOLD, n=10, axis="x")
    # right hand: a red leather grip with a gold cap; left hand: a round oak post
    loft(b, [(0, -.07, .004, .024, .034), (0, -.1, -.004, .0175, .026), (0, -.13, -.012, .0165, .0245), (0, -.168, -.022, .018, .0265), (0, -.19, -.028, .02, .029)], RED_L, n=12, p=2.6, step=2)
    for i in range(4):
        side_y = -.104 - .019 * i
        sweep(b, [(0, side_y - .0035, -.004 - .0047 * i), (0, side_y + .0035, -.0025 - .0047 * i)], oval(.0195, .0275, 12, 2.6), GOLD)
    sweep(b, [(0, -.204, -.032), (0, -.188, -.0275)], oval(.0225, .0315, 12, 2.6), GOLD)
    trigger(b, z=.055, y=-.098, mat=GOLD, guard=IRONB, z1=.112, low=-.15)
    b.lathe(0, 0, .2, [(0, -.206), (.012, -.204), (.018, -.197), (.0185, -.191), (.0135, -.184), (.0165, -.174), (.0205, -.15), (.0205, -.128), (.018, -.108), (.024, -.099), (.034, -.084)], OAK, n=12)
    for y, r in ((-.1865, .0165), (-.1015, .022)):
        b.lathe(0, y, .2, [(r - .002, -.005), (r + .004, 0), (r - .002, .005)], GOLD, n=12)
    x = g.loose("x_spike")
    castle_spike(x, -.3, .62, 1.75, 1)


RED_L = M("b3282a", .62, 0, edge="ee7c66", vary=.1, scale=16)


def castle_spike(m, z, L, s, fine=0):
    """A spike like a castle bolt: square steel shank, stepped gold head with four merlons"""
    m.lathe(0, 0, z + L * .1, [(.012 * s, 0), (.018 * s, .012 * s), (.0165 * s, L * .3), (.0135 * s, L * .72), (.021 * s, L * .74), (0, L * .9)], STEEL, n=4 if not fine else 8, axis="z", soft=20)
    m.lathe(0, 0, z, [(0, 0), (.032 * s, 0), (.032 * s, .018 * s), (.024 * s, .026 * s), (.024 * s, .04 * s), (.013 * s, .05 * s)], GOLD, n=12, axis="z", soft=30)
    if fine:
        for i in range(6):
            a = 2 * PI * i / 6
            m.box(.024 * s * sin(a), .024 * s * cos(a) - .006 * s, z - .008 * s, .013 * s, .012 * s, .02 * s, GOLD, bev=.003, rz=-a)
        m.lathe(0, 0, z + L * .3, [(.0165 * s, 0), (.023 * s, .006 * s), (.023 * s, .02 * s), (.016 * s, .026 * s)], SKY, n=8, axis="z", soft=30)
        for k in (0, 1):
            with m.at(0, 0, z + .055 * s, rz=k * PI / 2 + .3):
                pennant_small(m, .15 * s, .03 * s, RED)


def pennant_small(m, L, r, mat):
    """Two cloth tails that fly from a spike"""
    for q in (1, -1):
        v = [(0, q * .012, 0), (0, q * r * 1.5, -L * .2), (0, q * r * 1.1, -L), (0, q * r * .6, -L * .75), (0, q * .01, -L * .3)]
        vs = [(.003 + a, b, c + .02) for a, b, c in v] + [(-.003 + a, b, c + .02) for a, b, c in v]
        solid(m, vs, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)], mat, 30)


# ================================================================ Buttonhole: revolving punch pliers with a coat front in their jaws
NICK = M("d9dee0", .26, .4, edge="ffffff")
BUTT = M("f0b63a", .38, .15, edge="fff0b0")
NICK_D = M("7f8a92", .38, .5, edge="d5dde0")
BOTTLE = M("1c7a58", .8, 0, edge="4fae8a", vary=.07, scale=14)
SATIN = M("f3e4c4", .38, 0, edge="fffaf0", vary=.04)
OXB = M("a8242c", .5, 0, edge="ea6a5c", vary=.1, scale=16)
CARN = M("f03a34", .7, 0, edge="ff9a88", vary=.12, scale=30)
LEAFG = M("5fae4a", .6, 0, vary=.1)
BIRCH = M("dcae72", .5, 0, vary=.14, scale=10, streak=.2, edge="f6d9a8")
THREAD_R = M("e8343a", .6, 0, glow=.08)


def limb(m, st, mat, n=12, p=2.6, step=3, soft=50):
    """A handle in the middle plane through stations (z, y, half width, half depth), true round every bend"""
    pts = [(z, y) for z, y, _, _ in st]
    path = line(pts, step)
    sz = curve([(a, c, 0) for _, _, a, c in st], step)
    K = len(path) - 1
    side_loft(m, path, oval(1, 1, n, p), mat, size=lambda t: (sz[round(t * K)][0], sz[round(t * K)][1]), soft=soft)


def button(m, p, out, r, mat, n=12, hole=INK, roll=.5):
    """A coat button: a rolled rim, a dished middle, four holes"""
    p = Vector(p)
    with aim(m, p, p + Vector(out), roll=roll):
        m.lathe(0, 0, 0, [(r * .8, 0), (r, r * .16), (r * .94, r * .34), (r * .74, r * .3), (0, r * .2)], mat, n=n, soft=40)
        for i in range(4):
            a = PI / 4 + i * PI / 2
            m.box(r * .26 * cos(a), r * .2, r * .26 * sin(a), r * .17, r * .05, r * .17, hole, bev=0)


def sheet(m, rows, prof, th, mat, y0=0, soft=60):
    """Cloth: rows of (z, y, half width), prof(u, i) lifts or drops it at u from -1 to 1"""
    K = 7
    us = [-1, -.72, -.36, 0, .36, .72, 1]
    vs, fs = [], []
    n = len(rows)
    for s in (0, 1):
        for i, (z, y, w) in enumerate(rows):
            a, c = rows[max(0, i - 1)], rows[min(n - 1, i + 1)]
            d = Vector((0, c[1] - a[1], c[0] - a[0])).normalized()
            nrm = Vector((0, d.z, -d.y))
            for u in us:
                q = Vector((u * w, y, z)) + nrm * (prof(u, i) + y0 - th * s)
                vs.append(tuple(q))
    T = n * K
    for i in range(n - 1):
        for j in range(K - 1):
            a, b, c, d = i * K + j, i * K + j + 1, (i + 1) * K + j + 1, (i + 1) * K + j
            fs += [(a, b, c, d), (T + a, T + d, T + c, T + b)]
        fs += [(i * K, (i + 1) * K, T + (i + 1) * K, T + i * K), (i * K + K - 1, T + i * K + K - 1, T + (i + 1) * K + K - 1, (i + 1) * K + K - 1)]
    for j in range(K - 1):
        fs += [(j, T + j, T + j + 1, j + 1), ((n - 1) * K + j, (n - 1) * K + j + 1, T + (n - 1) * K + j + 1, T + (n - 1) * K + j)]
    solid(m, vs, fs, mat, soft)


def carnation(m, p, out, r, mat):
    """Three ruffs of toothed petals, the inner ones standing up"""
    p = Vector(p)
    with aim(m, p, p + Vector(out)):
        m.lathe(0, -r * .5, 0, [(0, 0), (r * .22, .1 * r), (r * .3, r * .5)], LEAFG, n=6)
        for k, (R, h, n) in enumerate(((1., .18, 9), (.78, .42, 8), (.5, .6, 6))):
            vs = [(0, 0, 0)]
            for i in range(n * 2):
                a = 2 * PI * i / (n * 2) + k
                q = R * r * (1 if i % 2 else .8)
                vs.append((q * cos(a), h * r + (.12 if i % 2 else -.02) * r * (1 if i % 4 == 1 else .5), q * sin(a)))
            N = n * 2
            vs.append((0, r * (.02 + h * .5), 0))
            solid(m, vs, [(0, 1 + (i + 1) % N, 1 + i) for i in range(N)] + [(N + 1, 1 + i, 1 + (i + 1) % N) for i in range(N)], mat, 15)


@fused("spiker+treadle", muzzle=[0, .062, .62], R=dict(p=[0, -.11, -.006]), L=dict(p=[0, -.085, .33]), mag=[0, .075, .34], off=[.12, .12, .16], act=[.03, .1, -.16], turn=.03, load=[-.1, -.36, .22, .5, .2, 0],
       junk=[[.036, -.012, .02], [-.036, -.012, .02], [0, -.02, .24]], flash=dict(kind="spit", col="#fff2d0", size=.4), line="#ff6a5a",
       fx=[dict(kind="spark", at=[0, .035, .15], when="fire", col="#fff0c0", n=4), dict(kind="ember", at=[0, .07, .45], when="fire", col="#e8b84a", n=4)])
def buttonhole(g):
    b = g.body
    PZ, PY = .03, .03  # the rivet of the pliers
    WZ, WY, WR = .15, .148, .106  # the wheel of punches
    # lower half: the grip, the joint and the long tongue the cloth lies on
    def low(t):
        loft(t, [(0, -.05, -.004, .013, .017), (0, -.02, .006, .015, .02), (0, .01, .02, .017, .026), (0, .022, .05, .017, .022), (0, .008, .085, .018, .012), (0, .003, .14, .022, .009), (0, .003, .24, .022, .008)], NICK, n=12)
        t.cyl(-.018, PY, PZ, .03, .036, NICK, n=24, axis="x")
        loft(t, [(0, .012, .01, .011, .012), (0, .004, -.05, .010, .009), (0, .004, -.095, .014, .008)], NICK, n=10, step=3)
    cast(b, NICK, low, voxel=.004, smooth=4, tris=850)
    loft(b, [(0, .003, .23, .022, .0085), (0, .004, .34, .021, .0075), (0, .004, .45, .02, .0065), (0, -.002, .485, .017, .006)], NICK, n=10, step=2)
    limb(b, [(-.002, -.042, .0185, .0215), (-.003, -.085, .0175, .0215), (-.011, -.125, .018, .0225), (-.034, -.166, .018, .022), (-.072, -.196, .0185, .021), (-.104, -.208, .017, .0185), (-.116, -.21, .011, .012)], OXB)
    trigger(b, z=.043, y=-.012, mat=GOLD, guard=NICK_D, z1=.098, low=-.075)
    for s in (-1, 1):
        boss(b, s * .0325, PY, PZ, [(.021, -.006), (.021, .002), (.0165, .006), (.0, .0065)], GOLD, s, n=16)
        b.box(s * .0385, PY - .0015, PZ, .0016, .003, .024, INK, bev=0, rx=.6)
    # stitches down the grip
    for s in (-1, 1):
        for y, z in ((-.055, -.0215), (-.075, -.0225), (-.095, -.0245), (-.115, -.0275), (-.135, -.0365), (-.155, -.0485)):
            b.box(s * .0125, y, z + .004, .003, .011, .003, CREAM, bev=0, rx=.2)
    # the cloth: a coat front with two rows of buttons, its lapels turned back at the muzzle end
    path = line([(.075, .012), (.14, .018), (.22, .02), (.32, .021), (.42, .022), (.475, .013), (.502, -.02), (.508, -.075)], 2)
    hw = keys((0, .05), (.3, .062), (.72, .066), (1, .064))
    N = len(path) - 1
    rows = [(z, y, hw(i / N)) for i, (z, y) in enumerate(path)]

    def fall(u, i):
        return -.036 * abs(u) ** 2.6 * (.72 + .42 * sin(i * .85 + (1 if u > 0 else 2.6))) * (1 if i < 10 else .3) + .0005
    sheet(b, rows, fall, .0035, BOTTLE)
    sheet(b, rows, fall, .003, SATIN, y0=-.0034)
    for s in (-1, 1):  # piping on the edges
        pts = []
        for i, (z, y, w) in enumerate(rows):
            pts.append((s * w, y + fall(s, i) - .002, z))
        b.tube(pts, .0036, SATIN, n=4)
    for z in (.205, .262, .319):
        for s in (-1, 1):
            button(b, (s * .037, .0195, z), (s * .12, 1, 0), .0165, BUTT, n=10)
    for z in (.2335, .2905):  # worked buttonholes between them
        for s in (-1, 1):
            b.box(s * .037, .0168, z, .025, .003, .0072, SATIN, bev=0, rz=-s * .1)
            b.box(s * .037, .0192, z, .019, .0014, .0022, INK, bev=0, rz=-s * .1)
    # lapels
    for s in (-1, 1):
        P = [(.008, .35), (.03, .36), (.066, .405), (.086, .428), (.062, .442), (.092, .462), (.066, .49), (.024, .484)]
        for o, th, y, mt in ((0, .0045, .0235, SATIN),):
            v = [(s * x, y + .010 * (x / .09) + .006 * (1 if k in (2, 3, 5) else 0), z) for k, (x, z) in enumerate(P)]
            n = len(v)
            vs = v + [(x, yy - th, z) for x, yy, z in v]
            solid(b, vs, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mt, 20, bev=.0012)
        b.tube([(v[k][0], v[k][1] + .0004, v[k][2]) for k in range(n)], .0018, BOTTLE, n=4, closed=True)
    b.box(-.05, .0325, .409, .017, .0018, .0036, BOTTLE, bev=0, ry=.6)
    b.tube([(-.05, .036, .409), (-.043, .034, .39), (-.036, .032, .372)], .0022, LEAFG, n=4)
    carnation(b, (-.056, .046, .406), (-.6, 1, .1), .035, CARN)
    # a darning mushroom under the tongue for the left hand
    b.lathe(0, 0, .33, [(0, -.15), (.013, -.148), (.0195, -.139), (.019, -.128), (.0145, -.115), (.0155, -.095), (.0165, -.075), (.0145, -.055), (.017, -.043), (.034, -.032), (.044, -.02), (.044, -.012), (.03, -.004)], BIRCH, n=16)
    for y, r in ((-.048, .0165), (-.121, .0168)):
        b.lathe(0, y, .33, [(r - .003, -.004), (r + .002, 0), (r - .003, .004)], OXB, n=14)
    # rests for the needle
    for z in (.225, .36):
        for s in (-1, 1):
            b.tube([(s * .010, .012, z), (s * .0145, .04, z), (s * .0125, .062, z)], .0032, NICK, n=5)
        b.box(0, .043, z, .026, .005, .008, NICK, bev=.0015)
    nd = g.part("needle", (0, .06, .19), dict(kind="slide", by=[0, 0, .1], back=.5, also=dict(kind="drop", by=[.0, .05, .2])))
    needle_spike(nd, 0, .42, .0115)
    # upper half: the sprung handle and the fork that carries the wheel
    U = g.part("jaw", (0, PY, PZ), dict(kind="swing", axis="x", angle=.17, time=.42))

    def up(t):
        for s in (-1, 1):
            loft(t, [(s * .024, 0, 0, .006, .026), (s * .027, .034, .018, .006, .02), (s * .030, .078, .055, .0055, .016), (s * .030, WY - PY - .008, WZ - PZ - .02, .0055, .019), (s * .030, WY - PY, WZ - PZ + .004, .0055, .015)], NICK, n=10, step=4)
        loft(t, [(0, .015, .012, .025, .016), (0, .03, -.02, .022, .016), (0, .044, -.06, .016, .013), (0, .05, -.1, .014, .012)], NICK, n=12, step=4)
        t.cyl(-.03, 0, 0, .027, .06, NICK, n=20, axis="x")
    cast(U, NICK, up, voxel=.004, smooth=4, tris=950)
    loft(U, [(0, .049, -.085, .0185, .0155), (0, .053, -.13, .0185, .0165), (0, .05, -.2, .019, .017), (0, .036, -.27, .018, .0165), (0, .012, -.325, .0165, .015), (0, .0, -.345, .011, .010)], OXB, n=12, p=2.6, step=3)
    for s in (-1, 1):
        for i in range(7):
            z = -.105 - i * .03
            y = .052 - .6 * max(0, -z - .15) ** 1.6
            U.box(s * .013, y + .0125, z, .003, .003, .016, CREAM, bev=0, rx=.35 * max(0, (-z - .17) * 6))
        boss(U, s * .0355, WY - PY, WZ - PZ, [(.017, -.004), (.017, .003), (.012, .007), (0, .008)], GOLD, s, n=14)
    # reel of thread on the handle
    U.cyl(0, .06, -.045, .0045, .045, NICK_D, n=8)
    U.lathe(0, .062, -.045, [(.0, 0), (.0175, .0), (.0175, .004), (.011, .009), (.011, .011)], BIRCH, n=12)
    U.lathe(0, .062, -.045, [(.011, .01), (.0155, .012), (.0155, .027), (.011, .029)], THREAD_R, n=12)
    U.lathe(0, .062, -.045, [(.011, .028), (.0175, .035), (.0175, .039), (0, .039)], BIRCH, n=12)
    # the wheel
    w = g.part("wheel", (0, WY, WZ), dict(kind="step", axis="x", angle=round(PI / 3, 4), time=.35, also=dict(kind="slide", by=[0, -.018, .016], back=.3)))
    w.lathe(-.0225, 0, 0, [(0, 0), (.03, .0), (.05, .004), (.055, .010), (.055, .035), (.05, .041), (.03, .045), (0, .045)], GOLD, n=24, axis="x", soft=30)
    for s in (-1, 1):
        w.lathe(s * .0215, 0, 0, [(.036, -.001), (.040, .0018), (.044, -.001)] if s > 0 else [(.044, .001), (.040, -.0018), (.036, .001)], OXB, n=24, axis="x")
    for i in range(6):
        a = PI / 3 * i + PI
        d = Vector((0, cos(a), sin(a)))
        r = (.0115, .0165, .0155, .0145, .0135, .0125)[i]
        with aim(w, d * .048, d * .2):
            w.lathe(0, 0, 0, [(r + .006, 0), (r + .006, .012), (r, .019), (r * .96, WR - .05), (r * .72, WR - .048), (r * .7, WR - .062), (0, WR - .062)], NICK, n=11, soft=30)
        for s in (-1, 1):
            w.lathe(s * .0205, .046 * cos(a + PI / 6) * .62, .046 * sin(a + PI / 6) * .62, [(0, 0), (.004, 0), (.003, .003), (0, .0034)] if s > 0 else [(0, -.0034), (.003, -.003), (.004, 0), (0, 0)], NICK, n=6, axis="x")
    # the spring that throws the halves apart
    with b.at(0, .008, -.08):
        spring(b, .0115, .0028, .058, 5, COPPER, seg=8, n=3, R2=.009)
    b.tube(curve([(0, .13, -.012), (0, .15, .02), (.034, .1, .13), (.03, .068, .195), (.004, .064, .207)], 4), .0014, THREAD_R, n=3)
    x = g.loose("x_spike")
    needle_spike(x, -.3, .66, .024)
    with x.at(0, 0, -.06):
        with aim(x, (0, 0, 0), (0, 0, 1)):
            x.lathe(0, 0, 0, [(.02, -.012), (.085, -.012), (.1, .0), (.095, .016), (.075, .012), (.02, .006)], GOLD, n=16)
    x.tube(curve([(0, 0, -.27), (.03, .05, -.36), (-.03, .02, -.46), (.02, -.03, -.55)], 3), .008, THREAD_R, n=4)


def needle_spike(m, z, L, r):
    """A great sewing needle with a long eye, a groove of shadow on each side of it"""
    e = r * 4.2
    m.tube([(0, 1.05 * r * sin(a), z + e * .5 + e * .5 * -cos(a)) for a in [2 * PI * i / 10 for i in range(10)]], r * .55, NICK, n=5, closed=True)
    m.lathe(0, 0, z + e * .9, [(r * .7, 0), (r, r), (r, (L - e) * .62), (r * .8, (L - e) * .8), (0, L - e * .9)], NICK, n=10, axis="z")
    m.lathe(0, 0, z + e * 1.3, [(r * .9, 0), (r * 1.35, r * .3), (r * 1.35, r * 1.1), (r * .9, r * 1.4)], GOLD, n=10, axis="z")


# ================================================================ Rope Bridge: a hanging bridge of bamboo over its own barrel, its cables wound on the reel behind
BAM = M("8db13e", .42, 0, edge="dbe68a", vary=.1, scale=6, streak=.15)
BAM_N = M("dfe2a4", .55, 0, edge="fbfad8", vary=.05)
HONEY = M("e0ae58", .5, 0, edge="ffe3a0", vary=.12, scale=9, streak=.2)
HONEY_D = M("bd8238", .55, 0, edge="ecc07a", vary=.14, scale=9, streak=.2)
HEMP = M("f3e6c2", .85, 0, vary=.08, scale=30, edge="fffbe8")
HEMP_D = M("cdb27c", .9, 0, vary=.1, scale=30)
LACQ = M("f2692a", .28, 0, edge="ffb488", vary=.04)
FLAG_W = M("fff3da", .7, 0, vary=.03)


def bamboo(m, a, b, r, mat=None, nodes=4, n=10, r2=None, cap=True, node=None, first=.5):
    """A culm with its nodes: a pale ring above a small swelling"""
    r2 = r if r2 is None else r2
    with aim(m, a, b) as L:
        P = [(r * (.8 if cap else 1), 0), (r, r * .25)] if cap else [(r, 0)]
        N = []
        for i in range(nodes):
            t = (i + first) / nodes
            q, h = r + (r2 - r) * t, L * t
            N.append((q, h))
        P += [(r2, L - r * .25), (r2 * .8, L)] if cap else [(r2, L)]
        m.lathe(0, 0, 0, [(0, 0)] + P + [(0, L)], mat or BAM, n=n, soft=60)
        for q, h in N:
            m.lathe(0, h - r * .12, 0, [(q * .97, -r * .3), (q * 1.17, r * .1), (q * .97, r * .4)], node or BAM_N, n=n)


def lash(m, p, d, r, w, mat=None, n=8, turns=3):
    """Turns of cord round a pole at p that runs along d"""
    d = Vector(d).normalized()
    with aim(m, Vector(p) - d * w / 2, Vector(p) + d * w / 2):
        k = w / turns
        P = [(r, 0)]
        for i in range(turns):
            P += [(r * 1.22, k * (i + .5)), (r * 1.05, k * (i + 1))]
        m.lathe(0, 0, 0, P, mat or HEMP, n=n, soft=70)


@fused("spiker+wiregun", muzzle=[0, .012, .66], R=dict(p=[0, -.115, -.006]), L=dict(p=[0, -.1, .33]), mag=[0, .012, .56], off=[.1, .05, .1], act=[.105, .035, -.235], turn=.045, load=[-.1, -.4, .24, .45, .12, 0],
       junk=[[.04, .0, .25], [-.04, .0, .25], [.04, -.01, .42]], flash=dict(kind="star", col="#ffd890", size=.45), line="#fff0c8",
       fx=[dict(kind="smoke", at=[0, .012, .62], when="fire", col="#efe2be", n=4), dict(kind="ember", at=[0, .07, .25], when="fire", col="#e0ae58", n=3)])
def rope_bridge(g):
    b = g.body
    BY = .012
    T0, T1, TOP = .045, .455, .262
    # the barrel: one thick green culm
    bamboo(b, (0, BY, -.17), (0, BY, .6), .0275, nodes=5, n=16, cap=False)
    b.lathe(0, BY, .588, [(.0275, 0), (.034, .003), (.035, .018), (.03, .03), (.021, .031), (.0195, .015), (0, .012)], LACQ, n=16, axis="z", soft=40)
    lash(b, (0, BY, .572), Z, .0275, .026, n=12)
    lash(b, (0, BY, -.158), Z, .0275, .03, n=12)
    # deck: a board for every step, lower in the middle
    def deck(z):
        if z < T0:
            return .078 - .036 * ((T0 - z) / .2) ** 1.0
        if z > T1:
            return .078 - .032 * ((z - T1) / .13) ** 1.0
        t = (z - T0) / (T1 - T0)
        return .078 - .105 * t * (1 - t)

    def cable(z):
        if z < T0:
            t = (T0 - z) / .25
            return TOP - .235 * t + .06 * t * (1 - t) * -1.4
        if z > T1:
            t = (z - T1) / .16
            return TOP - .235 * t - .05 * t * (1 - t)
        t = (z - T0) / (T1 - T0)
        return TOP - .66 * t * (1 - t)
    PIV = TOP - .006
    mid = g.part("deck", (0, PIV, (T0 + T1) / 2), dict(kind="lag", axis="z", angle=.13, also=dict(kind="swing", axis="x", angle=-.035, time=.3)))

    def boards(m, zs, oy, oz, bev=.0018):
        for i, z in enumerate(zs):
            s = math.atan2(deck(z + .004) - deck(z - .004), .008)
            m.box(.002 * ((i * 7) % 3 - 1), deck(z) - .0045 - oy, z - oz, .124 + .008 * ((i * 5) % 3 - 1), .008, .0185, HONEY if i % 3 else HONEY_D, bev=bev, rx=-s)
    cz = (T0 + T1) / 2
    n = 16
    boards(mid, [T0 + .025 + (T1 - T0 - .05) * i / (n - 1) for i in range(n)], PIV, cz)
    boards(b, [-.142 + i * .0235 for i in range(7)], 0, 0, 0)
    boards(b, [T1 + .022 + i * .0235 for i in range(5)], 0, 0, 0)
    X0 = .066
    for s in (-1, 1):
        # main span
        zs = [T0 + (T1 - T0) * i / 14 for i in range(15)]
        mid.tube([(s * X0, cable(z) - PIV, z - cz) for z in zs], .0058, HEMP, n=5)
        mid.tube([(s * (X0 - .008), deck(z) - .0105 - PIV, z - cz) for z in zs[::2]], .0042, HEMP_D, n=4)
        for i in range(11):
            z = T0 + (T1 - T0) * (i + 1) / 12
            mid.rod((s * X0, cable(z) - PIV, z - cz), (s * (X0 - .004), deck(z) - .010 - PIV, z - cz), .0021, HEMP, 4)
        # side spans
        zs = [T0 - .25 * i / 6 for i in range(7)]
        b.tube([(s * (X0 - .02 * i / 6), cable(z), z) for i, z in enumerate(zs)], .0058, HEMP, n=5)
        zs = [T1 + .16 * i / 5 for i in range(6)]
        b.tube([(s * (X0 - (X0 - .030) * i / 5), cable(z), z) for i, z in enumerate(zs)], .0058, HEMP, n=5)
        for z in (-.09, -.045, 0, .495, .535):
            k = (T0 - z) / .25 if z < T0 else 0
            x = s * (X0 - .02 * k) if z < T0 else s * (X0 - (X0 - .03) * (z - T1) / .16)
            b.rod((x, cable(z), z), (s * (X0 - .006), deck(z) - .006, z), .0021, HEMP, 4)
        for q in ((-.15, T0), (T1, T1 + .125)):
            b.tube([(s * (X0 - .008), deck(z) - .0105, z) for z in (q[0], (q[0] + q[1]) / 2, q[1])], .0042, HEMP_D, n=4)
    # towers: two culms leaning together, lashed bars, a lacquered cap whose ends turn up
    for z in (T0, T1):
        for s in (-1, 1):
            bamboo(b, (s * .083, -.045, z), (s * .062, TOP + .012, z), .0115, nodes=4, n=8, r2=.0095)
        for y, r in ((-.012, .0095), (.163, .007)):
            w = .1 - .02 * (y > 0)
            bamboo(b, (-w, y, z), (w, y, z), r, HONEY, nodes=2, n=6, node=HONEY_D)
            for s in (-1, 1):
                x = s * (.083 - .021 * (y + .045) / .32)
                lash(b, (x, y, z), (0, 1, 0), .0145, .024, n=8, turns=3)
        # crossed stays under the cap
        for s in (-1, 1):
            b.rod((s * .069, .172, z), (-s * .066, TOP - .016, z), .0034, HONEY_D, 5)
        strap(b, curve([(-.112, TOP + .034, z), (-.075, TOP + .012, z), (0, TOP + .006, z), (.075, TOP + .012, z), (.112, TOP + .034, z)], 3), .026, .015, LACQ, side=Z, k=6)
        for s in (-1, 1):
            b.lathe(s * .064, TOP + .014, z, [(.012, 0), (.012, .006), (.006, .010), (.0075, .017), (0, .023)], GOLD, n=8)
        # the barrel hangs in a sling between the feet
        lash(b, (0, BY, z), Z, .0285, .024, n=12)
    # strings of flags from cap to cap and down the stays
    def flags(m, A, B, sag, n, o=(0, 0, 0), first=0):
        A, B = Vector(A), Vector(B)
        P = [A.lerp(B, t / 8) - Vector((0, sag * 4 * (t / 8) * (1 - t / 8), 0)) - Vector(o) for t in range(9)]
        m.tube(P, .0014, HEMP, n=3)
        for i in range(n):
            t = (i + .5) / n * 8
            k = min(7, int(t))
            p, d = P[k].lerp(P[k + 1], t - k), (P[k + 1] - P[k]).normalized()
            w, h = .0135, .036
            v = [p - d * w, p + d * w, p + d * w * .1 - Y * h + X * .004 * (-1) ** i]
            e = X * .0009
            vs = [tuple(q + e) for q in v] + [tuple(q - e) for q in v]
            solid(m, vs, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], LACQ if (i + first) % 2 else FLAG_W, 10)
    fl = g.part("flags", (0, TOP + .012, cz), dict(kind="lag", axis="z", angle=.4))
    flags(fl, (0, TOP + .012, T0), (0, TOP + .012, T1), .045, 9, (0, TOP + .012, cz))
    # frame behind for the reel
    RZ, RY = -.235, .03
    for s in (-1, 1):
        strap(b, curve([(s * .036, -.004, -.1), (s * .05, .0, -.15), (s * .062, .02, -.2), (s * .062, RY, RZ - .012)], 3), .012, .022, LACQ, side=X, k=6)
        b.lathe(s * .062, RY, RZ, [(0, -.009), (.016, -.009), (.018, 0), (.016, .009), (0, .009)], GOLD, n=12, axis="x")
    b.lathe(0, BY, -.19, [(0, -.004), (.02, 0), (.031, .008), (.031, .022)], LACQ, n=14, axis="z")
    reel = g.part("reel", (0, RY, RZ), dict(kind="step", axis="-x", angle=1.0472, time=.6))
    for s in (-1, 1):
        reel.lathe(s * .046, 0, 0, [(.0, -.004), (.062, -.004), (.066, 0), (.062, .004), (0, .004)], HONEY, n=20, axis="x", soft=30)
        for i in range(6):
            a = 2 * PI * i / 6
            reel.lathe(s * .0505 - .001, .042 * cos(a), .042 * sin(a), [(.0095, 0), (.0088, .0022), (0, .0022)] if s > 0 else [(0, -.0002), (.0088, -.0002), (.0095, .002)], LACQ, n=8, axis="x")
    prof = [(.05, -.042)]
    for i in range(5):
        x = -.042 + .0168 * i
        prof += [(.0548, x + .0084), (.0505, x + .0168)]
    reel.lathe(0, 0, 0, prof, HEMP, n=16, axis="x", soft=70)
    reel.cyl(-.066, 0, 0, .0085, .165, HONEY_D, n=8, axis="x")
    reel.box(.092, -.012, 0, .009, .068, .017, LACQ, bev=.003)
    reel.lathe(.0955, .044, 0, [(0, 0), (.0075, 0), (.0115, .012), (.0115, .027), (.007, .036), (0, .037)], HONEY, n=10, axis="x")
    # stake in the muzzle
    sp = g.part("stake", (0, BY, .5), dict(kind="slide", by=[0, 0, .1], back=.6, also=dict(kind="drop", by=[0, .0, .2])))
    stake(sp, 0, .235, .0165)
    # right hand: a bamboo root, knuckle over knuckle. left hand: a lashed post
    st = []
    for i in range(7):
        t = i / 6
        y, z = -.022 - .158 * t, .006 - .034 * t * t - .004
        w, h = .0165 + .002 * (t > .8), .0205 + .003 * (t > .8)
        st += [(z, y, w, h)]
        if i < 6:
            st += [(z - .003, y - .0125, w * .9, h * .9)]
    limb(b, st, HONEY, n=11, p=2.1, step=1)
    for i in range(1, 6):
        z, y, w, h = st[i * 2]
        limb(b, [(z + .0006, y + .003, w * .98, h * .98), (z, y, w * 1.1, h * 1.08), (z - .0006, y - .003, w * .98, h * .98)], BAM_N, n=11, p=2.1, step=1)
    limb(b, [(-.029, -.176, .0195, .0245), (-.032, -.186, .0215, .0265), (-.035, -.197, .017, .021)], LACQ, n=11, p=2.2, step=1)
    trigger(b, z=.045, y=-.014, mat=LACQ, guard=HONEY_D, z1=.1, low=-.072)
    bamboo(b, (0, -.01, .33), (0, -.178, .33), .0175, nodes=2, n=12, first=.75)
    lash(b, (0, -.098, .33), Y, .0175, .055, n=12, turns=5)
    lash(b, (0, BY, .33), Z, .0285, .03, n=12)
    x = g.loose("x_spike")
    stake(x, -.3, .62, .034, 1)
    p = g.loose("x_peg")
    bamboo(p, (0, 0, 0), (0, .53, 0), .034, nodes=3, n=9, r2=.03)
    lash(p, (0, .43, 0), Y, .032, .075, n=9, turns=4)
    p.torus(0, .33, 0, .05, .012, HEMP, n=9, k=4)
    p.lathe(0, .5, 0, [(.034, 0), (.05, .012), (.046, .03), (0, .05)], LACQ, n=9)
    for i in range(3):
        a = i * 2.094
        p.rod((0, .2, 0), (.15 * cos(a), 0, .15 * sin(a)), .014, HONEY, 5)
    pennant_small_at(p, (.0, .4, -.03), .2, .05, LACQ)


def pennant_small_at(m, p, L, h, mat):
    with m.at(*p):
        v = [(0, h, 0), (.02, h * .5, -L * .5), (0, 0, -L), (-.012, -h * .3, -L * .5), (0, -h, 0)]
        vs = [(a + .003, b, c) for a, b, c in v] + [(a - .003, b, c) for a, b, c in v]
        solid(m, vs, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)], mat, 20)


def stake(m, z, L, r, fine=0):
    """A sharpened culm with an iron shoe and a loop of rope"""
    bamboo(m, (0, 0, z), (0, 0, z + L * .72), r, nodes=3 if fine else 2, n=9 if fine else 10)
    m.lathe(0, 0, z + L * .69, [(r * 1.0, 0), (r * 1.2, r * .2), (r * 1.15, r * 1.1), (r * .75, L * .16), (0, L * .31)], STEEL, n=9, axis="z", soft=30)
    if fine:
        lash(m, (0, 0, z + L * .12), Z, r, .07, n=9, turns=4)
        m.tube(curve([(0, r, z + .05), (.03, .09, z - .06), (-.03, .02, z - .17), (.02, -.04, z - .28)], 3), .011, HEMP, n=5)
        for q in (1, -1):
            pennant_small_at(m, (0, q * .05, z + L * .3), .17, .03, LACQ)


# ================================================================ Patience: a long uneven bow of black lacquer. An hourglass turns over in the ring behind it with every shot
LAC = M("24202b", .16, .1, edge="8a7f92", vary=.03)
VERM = M("e23a22", .32, 0, edge="ff9a7c", vary=.04)
SILK = M("d8281f", .6, 0, edge="ff8468", vary=.1, scale=40)
SANDG = Mat("ffc64a", .7, 0, glow=.16, wear=0, dirt=0, vary=.08, scale=40)
GLASS_P = Mat("cfe6ee", .08, .1, glow=.05, wear=0, dirt=0, vary=.02, ao=.4)
PETAL = M("fff6f2", .6, 0, glow=.08, vary=.03, wear=0)
TWIG = M("6b4636", .8, 0, vary=.2, scale=20, edge="a87a5c")
BOWLB = M("e0aa3e", .26, .5, edge="fff2b8")

PT_CANT = math.radians(27)


def tuft(m, y, r, L, mat, n=8):
    """A tassel that hangs from y down"""
    m.lathe(0, y - L, 0, [(0, 0), (r * 1.15, .001), (r * .95, L * .55), (r * .62, L * .74), (r * .8, L * .84), (r * .5, L * .96), (0, L)], mat, n=n, soft=60)
    m.lathe(0, y - L, 0, [(r * .6, L * .71), (r * .84, L * .74), (r * .6, L * .77)], GOLD, n=n)


def blossom(m, p, out, r, roll=0., open_=1.):
    p = Vector(p)
    with aim(m, p, p + Vector(out), roll=roll):
        for i in range(5):
            a = 2 * PI * i / 5
            d, s = Vector((cos(a), 0, sin(a))), Vector((-sin(a), 0, cos(a)))
            up = r * (.34 + .5 * (1 - open_))
            v = [d * r * .1, d * r * .55 + s * r * .42 + Y * up * .7, d * r * 1.02 + s * r * .24 + Y * up, d * r * 1.02 - s * r * .24 + Y * up, d * r * .55 - s * r * .42 + Y * up * .7]
            c = d * r * .6 - Y * r * .02
            m.faces([tuple(q) for q in v] + [tuple(c)], [(0, 5, 1), (1, 5, 2), (2, 5, 3), (3, 5, 4), (4, 5, 0)], PETAL, soft=50, double=True)
        m.lathe(0, 0, 0, [(0, -r * .3), (r * .2, -r * .16), (r * .16, r * .06)], SILK, n=5)
        m.lathe(0, 0, 0, [(r * .15, r * .03), (r * .2, r * .24), (0, r * .3)], SANDG, n=6)


@fused("crossbow+spiker", muzzle=[0, .066, .56], sight=[0, .1, .0], butt=[0, -.035, -.335], L=dict(p=[0, -.012, .17]), mag=[0, .09, .22], off=[.1, .14, .0], act=[0, .075, .24], back=[0, .075, .06],
       junk=[[.024, .028, -.06], [-.024, .028, .1], [.026, .025, .3]], flash=dict(kind="ring", col="#ffe6b0", size=.45), line="#ffd98a",
       fx=[dict(kind="glow", at=[-.075, .06, .275], when="fire", col="#ffd890", n=4), dict(kind="ember", at=[0, -.068, -.215], when="fire", col="#ffc64a", n=3), dict(kind="ember", at=[.1, .16, .4], when="fire", col="#fff0f0", n=3)])
def patience(g):
    b = g.body
    BY = .066
    # the rail: one long low line, square shouldered, thin toward the bow
    limb(b, [(-.15, .032, .0125, .0125), (-.11, .031, .0155, .0165), (-.05, .0295, .0168, .0205), (.06, .03, .017, .0215), (.2, .032, .017, .02), (.33, .036, .0165, .017), (.42, .04, .016, .015), (.452, .041, .013, .012)], LAC, n=16, p=4.2, step=2)
    b.box(0, .0495, .15, .011, .003, .5, VERM, bev=0)
    for s in (-1, 1):
        b.box(s * .0072, .0498, .15, .0022, .0045, .5, GOLD, bev=0)
    limb(b, [(.44, .041, .0145, .0135), (.452, .041, .018, .017), (.468, .042, .018, .017), (.482, .043, .010, .010)], GOLD, n=14, p=3, step=1)
    # silk where the left hand goes
    st = []
    for i in range(8):
        z = .118 + i * .014
        st += [(z, .0315, .0186, .0215), (z + .007, .0315, .0212, .024)]
    limb(b, st + [(.2305, .0315, .0186, .0215)], SILK, n=12, p=3.4, step=1, soft=60)
    # the ring: one stroke of a brush, thick where it sets down, gone where it lifts
    CZ, CY, R = -.215, -.068, .1
    N = 25
    A = [math.radians(90 + 298 * i / N) for i in range(N + 1)]
    path = [(-.12, .0315), (-.165, .0325)] + [(CZ + R * cos(a), CY + R * sin(a)) for a in A]
    N += 2
    th = keys((0, .0115), (.1, .0125), (.45, .0185), (.7, .0165), (1, .002))
    side_loft(b, path, oval(1, 1, 12, 2.6), LAC, size=lambda t: (th(t) * 1.05, th(t)))
    th2 = keys((0, .3), (.1, 1), (.9, .8), (1, .2))
    for s in (-1, 1):  # a gold line in each face
        b.tube([(s * th(i / N) * 1.045, y, z) for i, (z, y) in enumerate(path) if 1 < i < N - 2], .0013, GOLD, n=3)
    # shoulder pad
    aa = [math.radians(d) for d in (150, 162, 174, 186, 198, 210)]
    side_loft(b, [(CZ + (R + .007) * cos(a), CY + (R + .007) * sin(a)) for a in aa], oval(.0215, .0155, 12, 2.8), SILK, size=lambda t: (1, 1) if .05 < t < .95 else (.86, .8))
    # hourglass on its pins
    for s in (-1, 1):
        z = CZ + s * R
        b.lathe(0, CY, z - .004, [(0, -.018 if s > 0 else 0)] + ([(.005, -.018), (.0075, -.012), (.0095, .0)] if s > 0 else [(.0095, .008), (.0075, .02), (.005, .026), (0, .026)]), GOLD, n=10, axis="z")
    h = g.part("hourglass", (0, CY, CZ), dict(kind="step", axis="z", angle=round(2 * PI, 4), time=.9))
    h.cyl(0, 0, -.081, .0035, .162, GOLD, n=6, axis="z")
    G, S = [(.03, -.058), (.0335, -.045), (.030, -.030), (.016, -.012), (.0055, -.002)], .058
    h.lathe(0, 0, 0, [(.0, -.0582), (.0305, -.058), (.0338, -.046), (.0325, -.037), (.018, -.031), (0, -.022)], SANDG, n=16, soft=60)  # the heap below
    h.lathe(0, 0, 0, [(.0325, -.0371), (.0295, -.028), (.016, -.012), (.0058, -.002), (.0058, .002), (.0095, .0062)], GLASS_P, n=16, soft=60)
    h.lathe(0, 0, 0, [(.0056, .002), (.016, .012), (.0265, .0235), (.012, .021), (0, .017)], SANDG, n=16, soft=60)
    h.lathe(0, 0, 0, [(.0262, .0234), (.0308, .031), (.0338, .046), (.0305, .058)], GLASS_P, n=16, soft=60)
    h.rod((0, -.032, 0), (0, .004, 0), .0016, SANDG, 4)
    for s in (-1, 1):
        y = s * .0615
        h.lathe(0, y, 0, [(0, -.0055), (.035, -.0055), (.038, -.003), (.038, .003), (.035, .0055), (0, .0055)], LAC, n=16, soft=35)
        h.lathe(0, y, 0, [(.0375, -.0022), (.0398, 0), (.0375, .0022)], GOLD, n=16)
    for i in range(4):
        a = PI / 4 + i * PI / 2
        h.lathe(.034 * cos(a), 0, .034 * sin(a), [(.0024, -.057), (.0024, -.02), (.0042, 0), (.0024, .02), (.0024, .057)], VERM, n=5)
    # grip: silk crossed over pale skin
    gp = [(-.012, .012, .0145, .022), (-.02, -.02, .0145, .0205), (-.028, -.06, .0155, .021), (-.036, -.1, .0155, .0215), (-.041, -.122, .0165, .0225)]
    limb(b, gp, CREAM, n=12, p=2.6, step=2)
    limb(b, [(-.0408, -.117, .0172, .0235), (-.043, -.127, .0195, .026), (-.0455, -.14, .0185, .0245), (-.047, -.146, .012, .017)], GOLD, n=12, p=2.6, step=1)

    def skin(t, a):
        """A place on the grip: t down from the top, a round it"""
        k = t * 4
        i = min(3, int(k))
        z, y, w, d = [gp[i][q] + (gp[i + 1][q] - gp[i][q]) * (k - i) for q in range(4)]
        c, s = cos(a), sin(a)
        return (w * 1.05 * math.copysign(abs(c) ** .77, c), y, z + d * 1.04 * math.copysign(abs(s) ** .77, s))
    for q in (1, -1):
        for f in (0, PI):
            b.tube([skin(.16 + .8 * i / 22, f + q * i * PI / 5.5) for i in range(23)], .0036, SILK, n=3)
    trigger(b, z=.03, y=.008, mat=GOLD, guard=LAC, z1=.082, low=-.048)
    # the bow, tilted, one arm longer than the other
    Q = Matrix.Rotation(PT_CANT, 4, "Z")
    L1 = [(0, .405), (.07, .413), (.17, .402), (.28, .358), (.38, .285), (.445, .226), (.482, .2), (.515, .212), (.535, .24)]
    L2 = [(0, .405), (.06, .411), (.14, .395), (.22, .345), (.285, .27), (.325, .222), (.35, .205), (.376, .217), (.39, .24)]
    tips = {}
    for s, P in ((1, L1), (-1, L2)):
        C = line(P, 2)
        n = len(C) - 1
        nr = []
        for i in range(n + 1):
            a, c = C[max(0, i - 1)], C[min(n, i + 1)]
            d = Vector((c[0] - a[0], c[1] - a[1])).normalized()
            nr.append((d.y, -d.x))  # toward the string
        nr = [(x, z) if z < 0 or i > n * .7 else (x, z) for i, (x, z) in enumerate(nr)]
        w, t_ = keys((0, .026), (.5, .021), (.86, .012), (1, .009)), keys((0, .0105), (.6, .0085), (1, .006))
        for off, mt, k in ((-.0026, LAC, 1), (.0042, VERM, .62)):
            pts = [Q @ Vector((s * (u + off * nr[i][0]), 0, z + off * nr[i][1])) + Y * BY * .75 for i, (u, z) in enumerate(C)]
            strap(b, pts, lambda t: w(t) * (1 if k == 1 else .93), lambda t, k=k: t_(t) * k, mt, side=Q @ Y, k=8, sq=.6)
        # bindings in ones and threes
        for t, m_ in ((.17, 3), (.33, 1), (.47, 3), (.62, 1), (.76, 2)):
            i = int(t * n)
            for j in range(m_):
                u, z = Vector(C[i]).lerp(Vector(C[i + 1]), .25 + .45 * j)
                d = Vector((C[i + 1][0] - C[i][0], C[i + 1][1] - C[i][1])).normalized()
                o = Q @ Vector((s * u, 0, z)) + Y * BY * .75
                D = (Q @ Vector((s * d.x, 0, d.y))) * .0042
                strap(b, [o - D, o - D * .6, o + D * .6, o + D], lambda q, t=t: (w(t) + .004) * (1 if .2 < q < .8 else .85), lambda q, t=t: (t_(t) * 1.62 + .003) * (1 if .2 < q < .8 else .7), GOLD if m_ == 1 else SILK, side=Q @ Y, k=6, sq=.6)
        k = [i for i, c in enumerate(C) if abs(c[0] - P[6][0]) < 1e-6][0]
        T = Q @ Vector((s * (C[k][0] - .004), 0, C[k][1] - .004)) + Y * BY * .75
        tips[s] = T
        ring(b, T + Z * .003, Q @ X, .0072, .0024, GOLD, n=8, k=4)
    # riser bound to the rail
    with b.at(0, BY * .75, .405, rz=PT_CANT):
        for x in (-.034, .034):
            strap(b, [(x - .013, 0, 0), (x - .009, 0, 0), (x + .009, 0, 0), (x + .013, 0, 0)], lambda q: .032 if .2 < q < .8 else .027, lambda q: .023 if .2 < q < .8 else .018, SILK, side=Y, k=10)
    b.prism(line([(.38, .03), (.4, .058), (.425, .058), (.44, .03)], 2), .037, GOLD, axis="x", bev=.002)
    # the two halves of the string
    NK = Vector((0, BY, .055))
    for s in (-1, 1):
        T = tips[s]
        v0, v1 = (NK - T), (tips[-s] - T).normalized()
        ax = v0.normalized().cross(v1)
        an = math.asin(min(1, ax.length))
        ax.normalize()
        p = g.part("string" + "lr"[s < 0], tuple(T), dict(kind="swing", axis=[round(q, 4) for q in ax], angle=round(an, 4), time=.5))
        p.rod((0, 0, 0), v0, .0019, HEMP, 5)
        p.rod(v0 * .9, v0, .0032, SILK, 6)
    # the bolt
    bt = g.part("bolt", (0, BY, .06), dict(kind="slide", by=[0, 0, .3], back=.7, also=dict(kind="drop", by=[.0, .08, .06])))
    long_bolt(bt, 0, .45, .0062)
    b.box(0, .051, .045, .017, .012, .024, GOLD, bev=.003)
    ring(b, (0, .092, -.045), (0, 0, 1), .0085, .0019, GOLD, n=12, k=4)
    b.cyl(0, .047, -.045, .0028, .037, GOLD, n=6)
    # singing bowl on its cushion, on a little arm, and the stick that strikes it
    X1, Z1 = -.082, .275
    b.tube(curve([(-.012, .03, .235), (-.04, .018, .25), (X1, .012, Z1)], 4), .0055, GOLD, n=6)
    b.lathe(X1, .01, Z1, [(0, 0), (.022, .001), (.031, .008), (.0305, .014), (.018, .02), (0, .02)], SILK, n=12, soft=70)
    b.lathe(X1, .03, Z1, [(0, 0), (.018, .0), (.033, .012), (.0385, .028), (.0395, .04), (.0375, .0415), (.035, .038), (.03, .016), (.016, .007), (0, .006)], BOWLB, n=20, soft=50)
    b.lathe(X1, .03, Z1, [(.0375, .024), (.0398, .0275), (.0395, .031)], LAC, n=20)
    b.lathe(-.045, .02, .185, [(.007, 0), (.009, .004), (.005, .012), (.005, .034), (0, .036)], GOLD, n=8)
    b.tube([(-.014, .028, .185), (-.03, .025, .185), (-.045, .026, .185)], .0045, GOLD, n=5)
    k = g.part("striker", (-.045, .06, .185), dict(kind="swing", axis="y", angle=.2, time=.3))
    d = Vector((-.012, .0, .066))
    k.rod(-d * .3, d * .8, .0035, HONEY, 6)
    with aim(k, d * .62, d * 1.02):
        k.lathe(0, 0, 0, [(.0035, 0), (.0085, .003), (.0085, .02), (.004, .024), (0, .024)], SILK, n=8)
    # a twig of plum along the long arm
    def lim(u, z, y=0.):
        return Q @ Vector((u, y, z)) + Y * BY * .75
    tw = [tuple(lim(*q)) for q in ((.03, .425, .008), (.09, .438, .02), (.16, .43, .035), (.22, .425, .062), (.29, .4, .078))]
    b.tube(curve(tw, 3), .0052, TWIG, n=5, r2=.0018)
    t2 = [tuple(lim(*q)) for q in ((.12, .436, .026), (.15, .45, .055), (.165, .455, .088))]
    b.tube(curve(t2, 2), .0034, TWIG, n=4, r2=.0014)
    for q, o, r in (((.1, .445, .03), (.1, .6, 1), .019), ((.166, .456, .094), (-.2, 1, .5), .023), ((.205, .437, .062), (.2, .5, 1), .021), ((.262, .418, .086), (.2, 1, .5), .024)):
        blossom(b, lim(*q), Q @ Vector(o), r, roll=q[0] * 9)
    for q in ((.292, .4, .081), (.15, .447, .062), (.235, .42, .06)):
        b.ball(*lim(*q), .0062, PETAL, sub=1)
    # a tassel below the nose
    tl = g.part("tassel", (0, .03, .462), dict(kind="lag", axis="x", angle=.5))
    tl.rod((0, 0, 0), (0, -.03, 0), .0018, SILK, 4)
    tl.ball(0, -.03, 0, .0065, GOLD, sub=1)
    tuft(tl, -.034, .0105, .06, SILK, n=8)
    x = g.loose("x_spike")
    long_bolt(x, -.31, .64, .02, 1)


def long_bolt(m, z, L, r, fine=0):
    """A slim black spike with a gold point, white feathers and a red thread"""
    m.lathe(0, 0, z, [(0, 0), (r * 1.2, 0), (r * 1.2, r * 1.6), (r, r * 2), (r, L * .8)], LAC, n=8, axis="z")
    m.lathe(0, 0, z + L * .78, [(r * 1.0, 0), (r * 1.7, r * .5), (r * 1.7, r * 1.8), (r * 1.05, r * 2.4), (r * 1.5, L * .1), (0, L * .22)], GOLD, n=6 if fine else 8, axis="z", soft=25)
    fletch(m, z + r * 2.5, L * .2, r * (2.6 if fine else 2.2), r * .8, PETAL, turn=PI)
    for q in (.25, .29):
        m.lathe(0, 0, z + L * q, [(r, 0), (r * 1.4, r * .4), (r * 1.4, r * 1.), (r, r * 1.4)], SILK, n=8, axis="z")


# ================================================================ Scarecrow: it stands on its patch of field and points. The rooks go where it points
STRAW = M("f0c95a", .75, 0, edge="fff0b0", vary=.14, scale=22)
STRAW_D = M("cf9a38", .8, 0, edge="f3cf7c", vary=.14, scale=22)
COAT = M("94406b", .85, 0, edge="cf85aa", vary=.08, scale=12)
COAT_D = M("6c2b50", .85, 0, edge="a8638a", vary=.08, scale=12)
MUST = M("eaa92e", .8, 0, edge="ffd98a", vary=.06, scale=14)
TEALC = M("2f9a94", .8, 0, edge="8ad8cf", vary=.06, scale=14)
ROOKC = M("343c78", .3, .22, edge="8f9cf0", vary=.1, scale=14)
ROOK_D = M("20254f", .34, .22, edge="6a76c8", vary=.08, scale=14)
BONE = M("f1e6cf", .4, 0, edge="ffffff", vary=.03)
EARTH = M("7b5136", .95, 0, edge="a97a55", vary=.16, scale=18)
SPROUT = M("7cc04a", .6, 0, vary=.12, scale=20, edge="c4ec8c")
POST = M("a98a66", .8, 0, vary=.16, scale=14, streak=.3, edge="dcc09a")
PUMP = M("f2852a", .45, 0, edge="ffc07a", vary=.06)


def straws(m, p, d, n, L, spread, r=.0024, seed=1, ring_=.0, mats=None):
    """A handful of straw that stands out of p along d"""
    rnd = random.Random(seed)
    d = Vector(d).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    for i in range(n):
        a = i * 2.4
        k = math.sqrt((i + .5) / n)
        o = (u * cos(a) + v * sin(a))
        q = Vector(p) + o * ring_ * k
        e = q + d * L * rnd.uniform(.65, 1.05) + o * spread * k * rnd.uniform(.6, 1.2)
        m.rod(q, e, r, (mats or (STRAW, STRAW_D))[i % 2], 3, r2=r * .5)


def rook(m, s=1., wings="fold", key=True, n=9, beak=0.):
    """A tin rook: glossy blue-black, a bare bone-white bill, a key on its back. It looks along Z, feet at -.03"""
    with m.at(s=s):
        loft(m, [(0, .004, -.085, .012, .006), (0, .004, -.06, .02, .014), (0, .002, -.02, .033, .029), (0, .004, .025, .034, .032), (0, .018, .062, .024, .025), (0, .034, .085, .0215, .0215), (0, .037, .107, .012, .013)], ROOKC, n=n, p=2.1, step=2)
        with m.at(0, .034, .1, rx=.12 - beak):
            m.lathe(0, 0, 0, [(.0145, -.004), (.013, .008), (.0085, .026), (.0, .054)], BONE, n=6, axis="z")
        for k in (-1, 1):
            m.lathe(k * .0185, .041, .091, [(0, -.004), (.005, -.002), (.005, .002), (0, .0035)] if k > 0 else [(0, -.0035), (.005, -.002), (.005, .002), (0, .004)], BONE, n=7, axis="x")
            m.lathe(k * .0215, .041, .092, [(0, -.002), (.0026, 0), (0, .002)], INK, n=5, axis="x")
        for k in (-1, 0, 1):  # tail
            m.box(k * .0125, .002 - abs(k) * .003, -.105, .0165, .0045, .07, ROOK_D if k else ROOKC, bev=0, ry=k * .16)
        if key:
            m.cyl(0, .03, .0, .003, .02, GOLD, n=5)
            for k in (-1, 1):
                m.torus(0, .057, k * .0095, .0088, .003, GOLD, n=8, k=3, axis="x")
        if wings == "fold":
            for k in (-1, 1):
                v = [(k * .03, .024, .035), (k * .037, .006, .03), (k * .037, -.012, -.01), (k * .024, -.004, -.07), (k * .012, .008, -.112), (k * .018, .022, -.05)]
                vs = [(x + k * .003, y, z) for x, y, z in v] + [(x - k * .008, y - .002, z) for x, y, z in v]
                solid(m, vs, [tuple(range(6)), tuple(range(6, 12))] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], ROOK_D, 25)
        elif wings == "spread":
            for k in (-1, 1):
                with m.at(k * .026, .02, .016, rz=k * .62, ry=k * .12):
                    rook_wing(m, k, 1.)
            for k in (-1, 1):
                m.rod((k * .011, -.022, 0), (k * .012, -.034, .004), .002, BONE, 4)


def rook_wing(m, k, s=1.):
    """A wing with five fingers, two tones"""
    P = [(0, .036), (.05, .05), (.1, .038), (.158, .008), (.148, -.004), (.152, -.026), (.128, -.02), (.124, -.05), (.1, -.036), (.09, -.066), (.068, -.045), (.05, -.062), (.03, -.04), (0, -.04)]
    m.prism([(k * a * s, c * s) for a, c in P][::k], .005 * s, ROOK_D, axis="y", bev=0)
    P = [(0, .03), (.05, .043), (.092, .03), (.1, .008), (.07, -.012), (.03, -.018), (0, -.022)]
    m.prism([(k * a * s, c * s) for a, c in P][::k], .0085 * s, ROOKC, y=-.0015 * s, axis="y", bev=0)


@fused("flock+spiker", muzzle=[0, .176, .44], R=dict(p=[0, -.078, -.044]), L=dict(p=[.03, -.043, .125]), load=[-.04, -.43, .37, .28, .04, 0], mag=[.03, .19, .22], off=[.13, .12, .1], act=[.02, -.012, -.15], turn=.035,
       junk=[[.066, .012, .03], [-.066, .012, .19], [-.03, .15, .11]], flash=dict(kind="fan", col="#ffe09a", size=.4), line="#ffd060",
       fx=[dict(kind="ember", at=[0, .176, .37], when="fire", col="#f0c95a", n=6), dict(kind="ember", at=[0, .27, .11], when="fire", col="#f0c95a", n=3)])
def scarecrow(g):
    b = g.body
    PZ, AY = .11, .176  # the post, and how high the arms are
    # the field it stands in: furrows of earth in an oval tray with a gold band
    el = lambda a, w, l: (w * cos(a), PZ - .002 + l * sin(a))
    N = 28
    AA = [2 * PI * i / N for i in range(N)]
    vs = [(el(a, w, l)[0], y, el(a, w, l)[1]) for w, l, y in ((.05, .11, -.038), (.072, .142, -.031), (.081, .152, -.018), (.081, .152, -.006), (.075, .146, -.006)) for a in AA]
    fs = [(r * N + i, r * N + (i + 1) % N, (r + 1) * N + (i + 1) % N, (r + 1) * N + i) for r in range(4) for i in range(N)] + [tuple(range(N)), tuple(range(4 * N, 5 * N))]
    solid(b, vs, fs, TEALC_L, 40)
    vs = [(el(a, w, l)[0], y, el(a, w, l)[1]) for w, l, y in ((.0805, .1515, -.0205), (.084, .155, -.017), (.084, .155, -.012), (.0805, .1515, -.0085)) for a in AA]
    fs = [(r * N + i, r * N + (i + 1) % N, ((r + 1) % 4) * N + (i + 1) % N, ((r + 1) % 4) * N + i) for r in range(4) for i in range(N)]
    solid(b, vs, fs, GOLD, 40)
    b.prism([(.0765 * cos(a), PZ - .002 + .1475 * sin(a)) for a in AA], .003, EARTH, y=-.007, axis="y", bev=0)
    for i in range(7):  # furrows run across
        z = PZ + (i - 3) * .0405
        w = .074 * math.sqrt(max(0, 1 - ((z - PZ) / .152) ** 2)) + .001
        P = [(-w * .98, -.006, z), (-w * .8, .0005, z), (0, .003, z), (w * .8, .0005, z), (w * .98, -.006, z)]
        strap(b, P, .042, lambda t: .012 if .1 < t < .9 else .004, EARTH, side=Z, k=6, sq=1)
    rnd = random.Random(4)
    for i, (x, z) in enumerate(((.05, .03), (-.05, .03), (.028, -.01), (-.03, -.01), (.056, .15), (-.056, .15), (.035, .232), (-.02, .232), (-.052, .07), (.055, .07))):
        for k in range(3):
            a = k * 2.1 + i
            p = Vector((x, .004, z))
            e = p + Vector((.013 * cos(a), .02 + .004 * (k == 0), .013 * sin(a)))
            mm = (p + e) / 2 + Vector((0, .006, 0))
            s = Vector((-sin(a), 0, cos(a))) * .0045
            b.faces([tuple(p), tuple(mm + s), tuple(e), tuple(mm - s)], [(0, 1, 2), (0, 2, 3)], SPROUT, double=True)
    # one good pumpkin
    with b.at(-.045, .003, .195):
        ribs = 8
        for i in range(ribs):
            a = 2 * PI * i / ribs
            b.ball(.0105 * cos(a), .0165, .0105 * sin(a), .0145, PUMP, sub=1, s=(1, 1.1, 1))
        b.tube([(0, .028, 0), (.002, .038, .001), (.007, .043, .003)], .0032, SPROUT, n=5)
    # post and arms, nailed with a rail spike
    b.lathe(0, 0, PZ, [(.022, .0), (.016, .008), (.0125, .014)], EARTH, n=9)
    b.cyl(0, .0, PZ, .0105, .24, POST, n=8, r2=.0095)
    b.cyl(0, AY, -.15, .0095, .53, POST, n=8, axis="z")
    for z, s in ((-.15, -1), (.38, 1)):
        b.cyl(0, AY, z - .0005, .0088, .001, STRAW_D, n=8, axis="z")
    # coat: an empty body that hangs from the arms
    lev = [(.198, .03, .024), (.186, .058, .033), (.16, .068, .04), (.125, .062, .04), (.098, .055, .036), (.08, .067, .043), (.06, .082, .052)]

    def surf(y, a, o=0.):
        """A place on the coat: height, round it (0 is ahead, 90 to the left), o off it"""
        y = max(lev[-1][0], min(lev[0][0], y))
        for (y0, z0, x0), (y1, z1, x1) in zip(lev, lev[1:]):
            if y >= y1 - 1e-9:
                t = (y0 - y) / (y0 - y1)
                rz, rx = z0 + (z1 - z0) * t, x0 + (x1 - x0) * t
                break
        f = max(0, (.1 - y) / .04)
        k = 1 + .1 * f * sin(a * 7 + .6)
        c, s = cos(a), sin(a)
        return Vector(((rx * k + o) * math.copysign(abs(s) ** .85, s), y, PZ + (rz * k + o) * math.copysign(abs(c) ** .85, c)))
    n = 28
    rows = []
    rnd = random.Random(8)
    for j, (y, _, _) in enumerate(lev):
        rows.append([surf(y, 2 * PI * i / n) for i in range(n)])
    rows[-1] = [p + Vector((0, (-.014 if i % 2 else .006) * rnd.uniform(.6, 1.2), 0)) for i, p in enumerate(rows[-1])]
    inner = [[Vector((p.x * .93, p.y + .0005, PZ + (p.z - PZ) * .94)) for p in rows[-1]], [Vector((p.x * .8, p.y + .03, PZ + (p.z - PZ) * .8)) for p in [surf(.08, 2 * PI * i / n) for i in range(n)]]]
    allr = rows + inner
    vs = [tuple(p) for q in allr for p in q]
    fs = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(len(allr) - 1) for i in range(n)] + [tuple(range(n)), tuple(range((len(allr) - 1) * n, len(allr) * n))]
    solid(b, vs, fs, COAT, 55)

    def patch(y0, y1, a0, a1, mat, o=.0016, st=CREAM, k=3):
        g_ = [[surf(y0 + (y1 - y0) * j / 2, a0 + (a1 - a0) * i / k, o) for i in range(k + 1)] for j in range(3)]
        v = [tuple(p) for r_ in g_ for p in r_]
        W = k + 1
        b.faces(v, [(j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i) for j in range(2) for i in range(k)], mat, 60, double=True)
        if st:
            for i in range(5):
                t = (i + .5) / 5
                for p, q in ((surf(y0, a0 + (a1 - a0) * t, .002), surf(y0 + (y1 - y0) * .16, a0 + (a1 - a0) * t, .002)), (surf(y1, a0 + (a1 - a0) * t, .002), surf(y1 - (y1 - y0) * .16, a0 + (a1 - a0) * t, .002))):
                    b.rod(p, q, .0011, st, 3)
    for s in (1, -1):
        c = s * PI / 2
        patch(.092, .062, c + s * -.62, c - s * .22, MUST if s > 0 else TEALC)
        patch(.15, .118, c + .3, c + .75, TEALC if s > 0 else MUST)
    # front, on the right: a shirt of sacking, lapels, odd buttons
    c = -PI / 2
    b.faces([tuple(surf(.193, c - .5, .0018)), tuple(surf(.193, c + .5, .0018)), tuple(surf(.165, c + .3, .0018)), tuple(surf(.13, c, .0018)), tuple(surf(.165, c - .3, .0018))], [(0, 1, 2, 3, 4)], CREAM, double=True)
    for s in (-1, 1):
        L = [surf(.194, c + s * .5, .003), surf(.196, c + s * .95, .004), surf(.172, c + s * .82, .006), surf(.168, c + s * .62, .006), surf(.163, c + s * .72, .006), surf(.128, c + s * .02, .004)]
        b.faces([tuple(p) for p in L], [(0, 1, 2, 3), (0, 3, 4, 5)], COAT_D, 10, double=True)
    b.tube([surf(y, c, .001) for y in (.128, .1, .08, .062)], .0016, COAT_D, n=3)
    for y, mt, r in ((.118, GOLD, .0085), (.085, BONE, .0075)):
        button(b, surf(y, c - .13, .001), surf(y, c - .13, .01) - surf(y, c - .13), r, mt, n=9)
    # a rope for a belt, with a bow on the right
    b.tube([surf(.099, 2 * PI * i / 18, .003) for i in range(18)], .0042, HEMP, n=5, closed=True)
    k0 = surf(.099, c + .45, .006)
    for s in (-1, 1):
        b.tube(curve([k0, k0 + Vector((-.008, .012, s * .018)), k0 + Vector((-.008, -.002, s * .026)), k0], 2), .0028, HEMP, n=4)
        b.tube(curve([k0, k0 + Vector((-.012, -.016, s * .008)), k0 + Vector((-.012, -.036, s * .013))], 2), .0028, HEMP, n=4)
    # sleeves, slack under the pole, with wide torn cuffs
    for s, L in ((1, .205), (-1, .175)):
        z0 = PZ + s * .03
        f = [(0, .003, .036, .027), (.18, -.001, .029, .029), (.36, -.006, .025, .031), (.52, -.004, .0265, .029), (.7, -.012, .027, .036), (.86, -.013, .031, .041), (1, -.012, .036, .046)]
        limb(b, [(z0 + s * L * t, AY + y, w, h) for t, y, w, h in f], COAT, n=12, p=2.2, step=2)
        e = z0 + s * L
        # turned-back cuff, straw where a hand would be
        limb(b, [(e - s * .032, AY - .012, .034, .0435), (e - s * .03, AY - .012, .0375, .047), (e + s * .002, AY - .0125, .0405, .0505), (e + s * .003, AY - .0125, .03, .04)], MUST if s > 0 else TEALC, n=12, p=2.2, step=1)
        straws(b, (0, AY - .008, e - s * .01), (0, -.12, s), 20 if s > 0 else 15, .07, .042, r=.003, seed=5 + s, ring_=.028)
    for i in range(4):  # a mend in the sleeve
        z = .2 + i * .009
        b.rod((.0275, AY - .016 + (i % 2) * .012, z), (.0275, AY - .004 - (i % 2) * .012, z + .008), .0014, CREAM, 3)
    # the spike it holds
    sp = g.part("spike", (0, AY - .02, .31), dict(kind="slide", by=[0, 0, .13], back=.4))
    rail_spike(sp, 0, .135, .0105)
    # neck: a sheaf tied under the hat, and a long scarf
    straws(b, (0, .2, PZ), (0, -.0, 1), 12, .062, .045, r=.003, seed=3, ring_=.03)
    straws(b, (0, .232, PZ), (1, -.55, .2), 11, .064, .042, r=.003, seed=4, ring_=.02)
    straws(b, (0, .232, PZ), (-1, -.55, -.2), 11, .064, .042, r=.003, seed=6, ring_=.02)
    b.lathe(0, .2, PZ, [(.018, 0), (.026, .008), (.024, .03), (.033, .055), (.02, .06)], STRAW, n=10, soft=70)
    b.lathe(0, .195, PZ, [(.022, 0), (.033, .005), (.0345, .013), (.03, .0205), (.022, .022)], TEALC, n=12, soft=70)
    sc = g.part("scarf", (-.02, .206, PZ - .024), dict(kind="lag", axis="y", angle=.45))
    path = curve([(0, 0, 0), (-.012, -.004, -.04), (.004, -.016, -.085), (-.01, -.022, -.125)], 3)
    strap(sc, path, .032, .0045, TEALC, side=Y, k=6)
    for i, t in enumerate((3, 5, 7)):
        a, q = Vector(path[t]), Vector(path[t + 1])
        strap(sc, [a, a.lerp(q, .45)], .0335, .006, MUST, side=Y, k=6)
    for i in range(4):
        p = Vector(path[-1]) + Vector((0, -.012 + i * .008, .002))
        sc.rod(p, p + Vector((0, -.003, -.016)), .002, TEALC, 3)
    # hat: straw, dented, its brim nibbled
    h = g.part("hat", (0, .254, PZ), dict(kind="slide", by=[0, .03, 0], back=.35, also=dict(kind="lag", axis="x", angle=.1)))
    with h.at(rx=-.1, rz=.08):
        n = 26
        rnd = random.Random(2)
        R = [.099 * (1 + .035 * sin(i * 1.9)) * (.8 if i in (5, 19) else 1) for i in range(n)]
        wv = lambda i, r: .010 * sin(2 * 2 * PI * i / n + .6) * (r / .1) ** 2 - .012 * (r / .1) ** 2
        rings = [(None, .045, 0), (None, .072, 0), ("R", 1, 0), ("R", .985, -.0045), (None, .07, -.0045), (None, .04, -.004)]
        vs = []
        for kind, r, y in rings:
            for i in range(n):
                q = R[i] * r if kind else r
                a = 2 * PI * i / n
                vs.append((q * cos(a), y + wv(i, q), q * sin(a)))
        fs = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(5) for i in range(n)] + [tuple(range(n)), tuple(range(5 * n, 6 * n))]
        solid(h, vs, fs, STRAW, 40)
        for r in (.058, .078):
            h.tube([(r * cos(2 * PI * i / 20), .0005 + wv(i * n / 20, r), r * sin(2 * PI * i / 20)) for i in range(20)], .0018, STRAW_D, n=3, closed=True)
        h.lathe(0, 0, 0, [(.049, -.004), (.047, .012), (.0445, .034), (.039, .05), (.026, .057), (.012, .051), (0, .049)], STRAW, n=18, soft=50)
        h.lathe(0, 0, 0, [(.0485, .001), (.0505, .003), (.049, .016), (.0465, .017)], COAT, n=18, soft=40)
        straws(h, (.03, .052, .012), (.6, 1, .3), 5, .022, .012, r=.002, seed=9, ring_=.006)
    # rooks: one on the hat, one leaving the arm
    r1 = g.part("rook1", (0, .311, PZ - .004), dict(kind="slide", by=[0, .03, 0], back=.35, also=dict(kind="tick", axis="y", angle=.35, time=1.3)))
    with r1.at(0, .028, 0, ry=.5):
        rook(r1, .74)
    r2 = g.part("rook2", (0, AY + .028, .272), dict(kind="swing", axis="x", angle=-.5, time=.35, also=dict(kind="tick", axis="z", angle=.07, time=.6)))
    with r2.at(0, .026, 0, ry=-.12, rx=-.22):
        rook(r2, .84, "spread")
    # key in the end of the tray
    b.lathe(0, -.018, -.048, [(.012, 0), (.0145, -.004), (.0145, -.014), (.006, -.017)][::-1], GOLD, n=12, axis="z")
    k = g.part("key", (0, -.018, -.06), dict(kind="step", axis="z", angle=1.5708, time=.4))
    k.cyl(0, 0, -.055, .0048, .055, GOLD, n=7, axis="z")
    for s in (-1, 1):
        k.torus(s * .0195, 0, -.072, .0165, .0052, GOLD, n=14, k=5, axis="z")
    # right hand: a hoe handle worn pale, bound with sacking. left hand: a pad of sacking under the tray
    limb(b, [(-.014, -.026, .017, .024), (-.026, -.05, .0155, .0215), (-.038, -.085, .0165, .022), (-.05, -.12, .0165, .0215), (-.058, -.144, .019, .0245), (-.062, -.156, .015, .019)], POST, n=12, p=2.3, step=2)
    for i in range(5):
        y, z = -.056 - i * .0145, -.0288 - i * .005
        limb(b, [(z + .002, y + .0068, .0165, .0218), (z, y, .0193, .025), (z - .002, y - .0068, .0165, .0218)], HEMP if i % 2 else HEMP_D, n=11, p=2.3, step=1)
    trigger(b, z=.018, y=-.032, mat=GOLD, guard=STEEL_D, z1=.066, low=-.082)
    loft(b, [(.0, -.034, .06, .03, .006), (.0, -.041, .09, .04, .008), (.0, -.042, .16, .04, .008), (.0, -.035, .19, .03, .006)], HEMP_D, n=12, step=2)
    x = g.loose("x_bird")
    rook(x, 2.35, None, n=10)
    w = g.loose("x_wing")
    with w.at(.062, .045, .03):
        rook_wing(w, 1, 1.75)
    x = g.loose("x_spike")
    rail_spike(x, -.3, .62, .034)
    straws(x, (0, 0, -.2), (0, 0, -1), 14, .2, .1, r=.008, seed=2, ring_=.04)
    x.lathe(0, 0, -.21, [(.04, 0), (.052, .012), (.052, .03), (.04, .042)], COAT, n=9, axis="z")


TEALC_L = M("2b8a86", .35, .05, edge="8fdcd2", vary=.05)


def rail_spike(m, z, L, r):
    """A square railway spike with its hooked head"""
    with m.at(0, 0, z):
        m.box(0, -r, L * .4, r * 2, r * 2, L * .8, STEEL, bev=r * .25)
        m.prism([(L * .79, -r), (L, -r * .15), (L, r * .15), (L * .79, r)], r * 2, STEEL, axis="x", bev=r * .15)
        m.box(0, -r * 1.2, r * .3, r * 3.1, r * 3, r * 1.3, STEEL_D, bev=r * .3)
