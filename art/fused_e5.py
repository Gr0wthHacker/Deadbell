"""Fused guns that crack: three whips and two that keep a lash for company."""
from fuse_lib import *


def on(path, step, first=0.0, last=0.0):
    """Places at even steps along a path: (place, the way ahead, how far along from 0 to 1)"""
    P = [Vector(p) for p in path]
    acc = [0.0]
    for a, b in zip(P, P[1:]):
        acc.append(acc[-1] + (b - a).length)
    L = acc[-1] - first - last
    n = max(1, round(L / step))
    out, k = [], 0
    for i in range(n):
        t = first + L * (i + .5) / n
        while k < len(P) - 2 and acc[k + 1] < t:
            k += 1
        d = P[k + 1] - P[k]
        out.append((P[k] + d * ((t - acc[k]) / max(1e-6, d.length)), d.normalized(), i / max(1, n - 1)))
    return out


def round_and_round(c, R, a0, a1, x0, x1, n=18, sy=1.0, grow=0.0):
    """Loops that hang in the plane of the barrel: c = (y, z), from angle a0 to a1 in degrees, 90 is up"""
    N = int(abs(a1 - a0) / 360 * n)
    o = []
    for i in range(N + 1):
        t = i / N
        a = math.radians(a0 + (a1 - a0) * t)
        r = R + grow * t
        o.append((x0 + (x1 - x0) * t, c[0] + r * sin(a) * sy, c[1] + r * cos(a)))
    return o


def turned(m, prof, mat, n=20, soft=40):
    """Something turned on the lathe, lying along the barrel: prof = [(z, radius)...]"""
    if prof[0][0] > prof[-1][0]:
        prof = prof[::-1]
    m.lathe(0, 0, 0, [(r, z) for z, r in prof], mat, n=n, axis="z", soft=soft)


# ================================================================ Thunderclap: a hand mortar that spits a string of firecrackers
STORM = M("64748c", .34, .35, edge="c3d2e4")
STORM_D = M("3f4a5e", .42, .3, edge="8fa0b8")
PAPER = M("d23a2c", .62, 0, vary=.1, edge="f0907a")
PAPER_D = M("a22a24", .7, 0)
HORN = M("ead9b4", .34, 0, vary=.12, scale=14, streak=.2, edge="fff6df")
HORN_D = M("3b2c26", .34, 0, edge="8a7058")
FELT = M("efe7d6", .95, 0, vary=.06)
GILT = M("f0c768", .5, .2)
FUSE = M("f2e6c2", .9, 0)


def cracker(m, r=.0215, h=.052, n=8):
    """A round firecracker standing on 0,0,0 with its middle there"""
    m.lathe(0, 0, 0, [(r, -h * .36), (r, h * .36)], PAPER, n=n)
    m.lathe(0, 0, 0, [(r * 1.045, -h * .07), (r * 1.045, h * .07)], GILT, n=n)
    for s in (-1, 1):
        with m.at(0, 0, 0, rx=0 if s > 0 else PI):
            m.lathe(0, 0, 0, [(r * 1.13, h * .29), (r * 1.1, h * .44), (0, h * .5)], BRASS, n=n)


def starcap(m, R=.07, big=1.0, n=8, sides=(1, -1)):
    """The last and loudest: a red dome in a brass star, lying flat with its face up"""
    def star(a, b, y, h, mat, ph=0.0):
        m.prism([((a if i % 2 == 0 else b) * cos(PI * i / n + ph), (a if i % 2 == 0 else b) * sin(PI * i / n + ph)) for i in range(2 * n)][::-1], h, mat, y=y, axis="y", bev=.0025)
    star(R, R * .56, -.006 * big, .012 * big, BRASS)
    for s in sides:
        with m.at(0, 0, 0, rx=0 if s > 0 else PI):
            m.lathe(0, 0, 0, [(R * .5, .005 * big), (R * .5, .012 * big), (R * .44, .016 * big), (R * .42, .014 * big)], BRASS, n=12)
            m.lathe(0, 0, 0, [(R * .42, .012 * big), (R * .36, .026 * big), (R * .2, .036 * big), (0, .039 * big)], PAPER, n=12)
            m.lathe(0, 0, 0, [(R * .1, .036 * big), (R * .1, .042 * big), (0, .044 * big)], BRASS, n=8)


@fused("thumper+whip", muzzle=[0, .075, .33], junk=[[-.062, .04, .19], [.0, -.045, .17], [0, .1, .2]], mag=[.03, -.07, .22], off=[.05, -.1, .05], act=[.05, .0, .1],
       flash=dict(kind="bloom", col="#ffcf80", size=.42), fx=[dict(kind="smoke", at=[0, .08, .33], when="fire", col="#c9ccd4", n=6), dict(kind="spark", at=[0, .075, .32], when="fire", col="#ffb050", n=7), dict(kind="ember", at=[0, .07, .31], when="hot", col="#ff8a40", n=2)])
def thunderclap(g):
    b = g.body
    # the grip: cord wound on dark horn, a drummer's mallet for a pommel
    turned(b, [(-.115, .0165), (-.09, .0195), (-.03, .0215), (.03, .0195), (.062, .0195)], HORN_D, 12)
    helix(b, .0205, .0042, -.09, .042, 11, FUSE, per=9, n=3, rk=lambda t: .0193 + .0024 * sin(PI * t))
    turned(b, [(-.128, .012), (-.126, .0205), (-.118, .0225), (-.107, .0225), (-.1, .0195)], BRASS, 14)
    b.lathe(0, 0, -.196, [(0, 0), (.018, .002), (.031, .012), (.037, .028), (.036, .044), (.028, .058), (.013, .068), (.012, .072)], FELT, n=16, axis="z")
    turned(b, [(-.132, .021), (-.13, .0235), (-.126, .0215)], PAPER_D, 14)
    # the mortar leans back on its collar
    with b.at(0, 0, .07, rx=-.3):
        turned(b, [(-.012, .021), (-.008, .03), (.004, .032), (.012, .028), (.02, .03)], BRASS, 20)
        turned(b, [(.012, .028), (.022, .04), (.038, .054), (.06, .063), (.082, .0635), (.105, .057), (.125, .049), (.142, .0455), (.158, .0455), (.178, .05), (.197, .061), (.214, .078), (.23, .098), (.231, .092), (.216, .068), (.196, .05), (.165, .04)], STORM, 24)
        for z, R, r in ((.0705, .0625, .0042), (.142, .046, .005), (.151, .0455, .0035)):
            b.torus(0, 0, z, R, r, BRASS, n=24, k=4, axis="z")
        b.torus(0, 0, .2285, .0965, .0062, BRASS, n=28, k=6, axis="z")
        b.cyl(0, 0, .17, .038, .004, HOLE, n=16, axis="z")
        belly = [(.022, .04), (.038, .054), (.06, .063), (.082, .0635), (.105, .057), (.125, .049)]

        def keep(z):
            for (a, u), (c, v) in zip(belly, belly[1:]):
                if z <= c:
                    return u + (v - u) * (z - a) / (c - a)

        for s in (-1, 1):  # two gusts of wind let into the belly
            for a0, u, z0 in ((.12, 1, .062),):
                P = []
                for i in range(21):
                    t = i / 20
                    q = 2 * PI * 1.35 * t
                    rr = .026 * (1 - .78 * t)
                    a = a0 + (rr * sin(q)) / .064
                    z = z0 + rr * cos(q)
                    R = .0004 + keep(z)
                    P.append((s * R * cos(a), R * sin(a), z))
                b.tube(P, .0026, GILT, n=4)

    # the powder horn sweeps back over the fist
    H = curve([(0, .098, .142), (0, .122, .095), (0, .128, .035), (0, .118, -.03), (0, .09, -.095), (0, .046, -.142)], 4)
    k = len(H) - 1
    sweep(b, H, oval(1, 1, 12), HORN, scale=lambda t: .0085 + .0275 * t ** 1.25)
    sweep(b, H[:5], oval(1, 1, 10), HORN_D, scale=lambda t: .0092 + .0052 * t)
    for i, u in ((5, .0148), (13, .0265)):
        q, d = Vector(H[i]), (Vector(H[i + 1]) - Vector(H[i - 1])).normalized()
        ring(b, q, d, u - .001, .0035, BRASS, n=16, k=4)
    d = (Vector(H[k]) - Vector(H[k - 1])).normalized()
    with aim(b, H[k], Vector(H[k]) + d):
        b.lathe(0, 0, 0, [(.0375, -.012), (.039, -.008), (.039, .002), (.034, .006), (.018, .009), (.0, .009)], BRASS, n=18)
    # the brass hook the coil hangs from
    b.tube(curve([(0, -.03, .085), (0, -.05, .092), (0, -.075, .1), (.0, -.094, .114), (0, -.096, .134), (0, -.082, .143)], 4), .0055, BRASS, n=6, r2=.004)
    # a side hammer and the cap it falls on
    boss(b, -.026, .004, .076, [(.019, 0), (.019, .006), (.016, .009), (0, .009)], STORM_D, s=-1, n=16)
    with b.at(0, 0, .07, rx=-.3):
        b.rod((-.044, .036, .05), (-.054, .054, .036), .0075, BRASS, 8, r2=.006)
    h = g.part("hammer", (-.037, .004, .076), dict(kind="swing", axis="x", angle=.28, time=.3))
    boss(h, 0, 0, 0, [(.0125, -.001), (.0125, .006), (.009, .009), (0, .009)], BRASS, s=-1, n=12)
    screw(h, (-.009, 0, 0), (-1, 0, 0), .0055, STEEL)
    strap(h, curve([(-.003, 0, 0), (-.005, .022, -.012), (-.01, .043, -.012), (-.014, .056, .001), (-.016, .061, .014)], 4), keys((0, .009), (1, .012)), keys((0, .017), (.5, .0095), (1, .013)), BRASS, k=6)
    strap(h, curve([(-.01, .043, -.012), (-.0115, .053, -.021), (-.0115, .057, -.034)], 3), .009, keys((0, .009), (1, .005)), BRASS, k=6)
    # the string of crackers: out of the mouth and round into a catherine wheel with the star at its heart
    w = g.part("lash", (0, 0, 0), dict(kind="lash"))
    C, R0, R1, N = (-.262, .15), .168, .076, 44
    coil = []
    for i in range(N + 1):
        t = i / N
        a = math.radians(38 - 760 * t)
        r = R0 + (R1 - R0) * t
        coil.append((0, C[0] + r * sin(a), C[1] + r * cos(a)))
    path = curve([(0, .062, .27), (0, .072, .322), (0, .045, .374), (0, -.03, .386), (0, -.1, .345)], 6)[:-1] + coil
    w.tube(path[:24:2] + path[24::1], .0042, FUSE, n=3)
    for p, d, t in on(path, .068, .02, .0):
        with aim(w, p, p + d):
            q = 1.08 - .3 * t
            cracker(w, .0226 * q, .0595 * (1.04 - .12 * t))
    for k in range(4):
        q = Vector((.022, C[0], C[1]))
        e = Vector((.022, C[0] + .176 * sin(PI / 2 * k), C[1] + .176 * cos(PI / 2 * k)))
        w.rod(q, e, .0045, BRASS, 6, r2=.0032)
        w.ball(*e, .0078, BRASS, sub=0)
    w.tube(curve([(.022, C[0] + .176, C[1]), (.018, C[0] + .19, C[1] - .003), (.004, C[0] + .187, C[1] - .01), (0, C[0] + .168, C[1] - .014)], 3), .0036, BRASS, n=5)
    w.cyl(.004, C[0], C[1], .013, .024, BRASS, n=10, axis="x")
    with w.at(-.004, C[0], C[1], rz=PI / 2):
        starcap(w, .062, .8, sides=(1,))
    # what flies: one fat cracker to a link, and the star
    k = g.loose("x_link")
    with aim(k, (0, 0, 0), Z):
        k.lathe(0, 0, 0, [(.0275, -.036), (.0275, -.027), (.0275, 0), (.0275, .027), (.0275, .036)], PAPER, n=12)
        k.lathe(0, 0, 0, [(.0275, -.012), (.0292, -.009), (.0292, .009), (.0275, .012)], GILT, n=12)
        for s in (0, PI):
            with k.at(rx=s):
                k.lathe(0, 0, 0, [(.0275, .03), (.0315, .032), (.0305, .044), (.022, .05), (.008, .048), (.0065, .066)], BRASS, n=12)
    k = g.loose("x_hook")
    k.lathe(0, 0, -.06, [(.008, 0), (.03, .006), (.033, .03), (.024, .05), (.012, .07)], BRASS, n=10, axis="z")
    with k.at(0, 0, .065):
        starcap(k, .085, 1.1)


# ================================================================ Fire Dancer: a round furnace blown by a concertina, and the chain that comes out of it red
IRON = M("5d6270", .44, .3, edge="8d949c", vary=.1)
IRON_L = M("5a6069", .42, .45, edge="b4bcc4")
TURQ = M("2fa9a4", .6, 0, vary=.08, edge="9be4dc")
TURQ_D = M("1c7378", .7, 0)
FIRE = M("ff9a24", .5, 0, glow=.9)
FIRE_O = M("ff6a14", .5, 0, glow=.75)
FLAME = M("ffb92e", .5, 0, glow=.9)
WICK = M("e8d3a4", .95, 0, vary=.15)
HEAT = [M(c, .5, .1, glow=q) for c, q in (("ff9a20", .9), ("ff8216", .8), ("ff6612", .7), ("f04c12", .6), ("cc3818", .5), ("9c3324", .35))] + [M("6a3a38", .48, .35, edge="c08070"), M("555059", .46, .4, edge="a09aa0"), IRON_L, IRON_L]


def oval_link(m, L, W, r, mat, n=5, soft=60):
    """An open link lying along Y in the XY plane"""
    a, c = W / 2 - r, L / 2 - W / 2
    pts = [(a * cos(q), c + a * sin(q), 0) for q in (0, PI / 3, 2 * PI / 3, PI)] + [(a * cos(q), -c + a * sin(q), 0) for q in (PI, 4 * PI / 3, 5 * PI / 3, 2 * PI)]
    m.tube(pts, r, mat, n=n, closed=True)


def tongue(m, p, h, r, lean, mat, n=6):
    """One lick of flame"""
    x, y, z = p
    P = curve([(x, y, z), (x + lean[0] * .3, y + h * .3, z + lean[1] * .3), (x + lean[0] * .9, y + h * .65, z + lean[1] * .9), (x + lean[0] * .6, y + h, z + lean[1] * .5)], 3)
    f = keys((0, r * 1.1), (.28, r * 1.9), (.62, r * 1.1), (1, r * .04))
    strap(m, P, f, f, mat, k=n, sq=1)


def firebasket(m, R=.042, h=.09, wires=6, licks=5, fine=2):
    """A wire basket with a burning wick, hanging from 0,0,0"""
    m.lathe(0, 0, 0, [(0, 0), (.011, -.002), (.015, -.012), (.011, -.02), (.0, -.022)][::-1], IRON_L, n=8)
    for i in range(wires):
        a = i * 2 * PI / wires
        m.tube(curve([(.006 * cos(a), -.016, .006 * sin(a)), (R * .85 * cos(a), -.016 - h * .22, R * .85 * sin(a)), (R * cos(a), -.016 - h * .55, R * sin(a)), (R * .5 * cos(a), -.016 - h * .95, R * .5 * sin(a)), (0, -.016 - h, 0)], fine), .0034, IRON_L, n=4)
    m.torus(0, -.016 - h * .52, 0, R, .0045, IRON_L, n=12, k=4)
    m.lathe(0, -.022 - h, 0, [(0, 0), (.009, .004), (.009, .01), (0, .014)], TURQ, n=8)
    m.lathe(0, -.016 - h * .92, 0, [(0, 0), (R * .55, .006), (R * .72, h * .3), (R * .6, h * .5), (0, h * .56)], WICK, n=8)
    for i in range(licks):
        a = i * 2 * PI / licks + .5
        tongue(m, (R * .5 * cos(a), -.016 - h * .62, R * .5 * sin(a)), h * (.86 + .3 * (i % 2)), R * .46, (cos(a) * R * .62, sin(a) * R * .62), FIRE_O if i % 2 else FIRE)
    tongue(m, (0, -.016 - h * .55, 0), h * 1.42, R * .5, (.006, -.016), FLAME)


@fused("burner+whip", muzzle=[0, -.012, .275], junk=[[-.0, .078, .165], [.078, .0, .165]], flash=dict(kind="spit", col="#ff9a3c", size=.4), mag=[.03, -.05, .2], off=[.06, -.1, .05], act=[.06, 0, .1],
       fx=[dict(kind="glow", at=[0, 0, .165], when="always", col="#ff7a28", n=5), dict(kind="flame", at=[0, -.02, .28], when="fire", col="#ffa040", n=6), dict(kind="ember", at=[0, .07, .165], when="always", col="#ff9040", n=1)])
def fire_dancer(g):
    b = g.body
    # grip: a blow pipe wound with turquoise tape
    turned(b, [(-.112, .017), (.085, .019)], IRON, 12)
    turned(b, [(-.1, .0195), (-.09, .0215), (-.03, .0225), (.03, .0215), (.06, .0195)], INK, 14)
    helix(b, .022, .0036, -.094, .056, 7, TURQ, per=12, n=4, rk=lambda t: .0195 + .003 * sin(PI * t))
    turned(b, [(.064, .02), (.066, .027), (.074, .029), (.082, .025), (.09, .03), (.1, .038)], IRON_L, 18)
    # the furnace: staves with fire behind them, like a paper lantern
    O, R = (0, 0, .165), .078
    b.ball(*O, R * .8, FIRE_O, sub=2)
    S = 9
    for i in range(S):
        a = 2 * PI * (i + .5) / S
        P = []
        for k in range(9):
            e = math.radians(-72 + 144 * k / 8)
            P.append((R * cos(e) * cos(a), R * cos(e) * sin(a), O[2] + R * sin(e)))
        wide = 2 * PI * R / S
        strap(b, P, lambda t: wide * (.2 + .5 * sin(PI * t) ** .8) * (1 + .0 * t), .009, IRON, side=(-sin(a), cos(a), 0), k=8)
    b.torus(*O, R * 1.015, .0062, IRON_L, n=27, k=6, axis="z")
    for i in range(S):
        a = 2 * PI * (i + .5) / S
        b.ball(R * 1.09 * cos(a), R * 1.09 * sin(a), O[2], .0058, BRASS, sub=1)
    # its mouth
    turned(b, [(.228, .03), (.232, .038), (.242, .039), (.252, .034), (.268, .036), (.285, .047), (.29, .047), (.29, .041), (.268, .029), (.25, .026)], IRON_L, 20)
    b.lathe(0, 0, .25, [(.028, 0), (.0, .003)], FIRE, n=14, axis="z")
    # the concertina breathes through the grip
    e = g.part("bellows", (0, 0, -.115), dict(kind="slide", by=[0, 0, .03], back=.35, also=dict(kind="beat", size=.05)))
    F = 5
    turned(e, [(.012, .0205), (.004, .024), (.001, .034), (-.008, .035), (-.0085, .02)], IRON_L, 16)
    for i in range(F):
        z = -.008 - i * .0145
        turned(e, [(z - .0145, .027), (z - .0072, .043), (z, .027)], TURQ if i % 2 == 0 else TURQ_D, 12, soft=25)
    z = -.008 - F * .0145
    turned(e, [(z - .018, 0), (z - .016, .012), (z - .01, .034), (z - .004, .0375), (z, .036), (z + .001, .02)], IRON_L, 16)
    ring(e, (0, 0, z - .036), X, .02, .0052, BRASS, n=16, k=6)
    # a round door in its side, blown open by every crack
    with b.at(-R * .99, 0, O[2]):
        b.lathe(0, 0, 0, [(.0375, -.012), (.0375, .001), (.033, .004), (.031, -.004)], IRON_L, n=20, axis="x")
        b.cyl(-.004, 0, 0, .031, .003, FIRE, n=16, axis="x")
        for y in (-.012, .012):
            b.cyl(-.004, y - .006, -.041, .0048, .012, BRASS, n=8)
    v = g.part("door", (-R * .99 - .004, 0, O[2] - .041), dict(kind="swing", axis="y", angle=-1.5, time=.5))
    with v.at(0, 0, .041):
        v.lathe(-.0, 0, 0, [(.034, 0), (.034, -.004), (.029, -.007), (.026, -.007), (.02, -.010), (0, -.0125)][::-1], TURQ, n=20, axis="x")
        for i in range(6):
            q = i * PI / 3
            v.box(-.0092, .0175 * sin(q) - .0036, .0175 * cos(q), .005, .0072, .013, FIRE, bev=0, rx=-q)
        v.ball(-.013, 0, 0, .006, BRASS, sub=1)
        v.box(-.005, -.005, .036, .006, .01, .012, BRASS, bev=.0015)
    for y in (-.012, .012):
        v.cyl(0, y - .0045, 0, .0038, .009, IRON_L, n=8)
        v.box(-.003, y - .004, .011, .004, .008, .02, BRASS, bev=.001)
    # the chain: glowing at the mouth, black by the time it has gone round
    ring(b, (0, -.092, O[2]), X, .011, .0042, BRASS, n=12, k=5)
    w = g.part("lash", (0, 0, 0), dict(kind="lash"))
    path = curve([(0, 0, .262), (0, -.012, .31), (0, -.07, .342), (0, -.19, .33), (0, -.31, .24), (0, -.352, .1), (0, -.3, -.05), (0, -.17, -.16), (0, -.045, -.212), (.0, -.012, -.226), (.012, -.045, -.2), (.018, -.12, -.13), (.018, -.175, -.03), (.014, -.175, .06), (.004, -.13, .13), (0, -.103, O[2] - .003)], 6)
    L = on(path, .0485, .0, .0)
    for i, (p, d, t) in enumerate(L):
        with aim(w, p, p + d, roll=PI / 2 * (i % 2) + .35):
            oval_link(w, .067, .041, .0068, HEAT[min(9, int(t * 13))])
    with aim(w, (0, -.115, O[2]), (0, -.18, O[2]), roll=.3):
        oval_link(w, .05, .032, .0055, IRON_L)
    with w.at(0, -.155, O[2]):
        firebasket(w)
    # what flies: links hot all along, and the basket at the end of them
    k = g.loose("x_link")
    for z, q, c in ((-.031, .3, HEAT[1]), (.031, .3 + PI / 2, HEAT[3])):
        with aim(k, (0, 0, z), (0, 0, z + 1), roll=q):
            oval_link(k, .086, .054, .0092, c, n=7)
    k = g.loose("x_hook")
    with aim(k, (0, 0, -.06), (0, 0, -.061)):
        k.lathe(0, 0, 0, [(0, -.03), (.014, -.026), (.014, .0), (0, .004)], IRON_L, n=8)
        firebasket(k, .052, .1, wires=5, licks=3, fine=1)


# ================================================================ Frostbite: a frosted flask in a knitted sleeve, and a string of icicles that broke as it froze
SILVER = M("c4dbe8", .38, .35, edge="ffffff", vary=.06)
SILVER_D = M("8fa2ae", .4, .45, edge="dbe8ee")
FLAKE = M("dcebf4", .34, .2, edge="ffffff", vary=.03)
COBALT = M("2f6fc4", .3, .1, edge="a9cdf4")
WOOL = M("c8322f", .95, 0, vary=.12)
WOOL_L = M("f3eadb", .95, 0, vary=.08)
ICE = M("74c0ee", .14, .05, glow=.14, vary=.16, scale=30, edge="f4fdff", wear=.5)
ICE_L = M("b9e6fa", .14, 0, glow=.16, vary=.08, edge="ffffff")
RIME = M("eef8fc", .8, 0, vary=.06, scale=20, glow=.08)
LIQ = M("ff4a3c", .3, 0, glow=.4)


def crystal(m, L, r, mat=ICE, n=6, fat=.42, roll=0.):
    """A clear icicle from 0,0,0 up along Y: six flat sides, a long point and a short one"""
    with m.at(0, 0, 0, ry=roll):
        m.lathe(0, 0, 0, [(0, 0), (r * .66, L * .1), (r, L * fat), (r * .7, L * .74), (0, L)], mat, n=n, soft=8)


def snowflake(m, R, th, mat, mid, bev=.0012):
    """Six arms with two pairs of twigs each, upright in the YZ plane"""
    for i in range(6):
        with m.at(0, 0, 0, rx=i * PI / 3):
            m.prism([(-.0065, 0), (.0065, 0), (.0058, R * .88), (0, R), (-.0058, R * .88)], th, mat, axis="x", bev=bev)
            for h, l in ((.36, .3), (.62, .27)):
                for s in (-1, 1):
                    with m.at(0, R * h, 0, rx=s * PI / 3):
                        m.prism([(-.0048, 0), (.0048, 0), (.004, R * l * .85), (0, R * l), (-.004, R * l * .85)], th * .86, mat, axis="x", bev=0)
    m.prism([(R * .19 * cos(i * PI / 3), R * .19 * sin(i * PI / 3)) for i in range(6)], th * 1.5, mat, axis="x", bev=bev)
    for s in (-1, 1):
        boss(m, 0, 0, 0, [(R * .13, th * .7), (R * .11, th * 1.25), (0, th * 1.6)], mid, s=s, n=6)


@fused("icebox+whip", muzzle=[0, 0, .34], junk=[[.0, .056, .12], [.052, -.01, .2], [.0, .05, .24]], flash=dict(kind="ring", col="#bfeaff", size=.42), mag=[.02, -.06, -.14], off=[.05, -.06, -.12], act=[.05, .02, .1],
       fx=[dict(kind="frost", at=[0, -.02, .33], when="always", col="#d8f4ff", n=2), dict(kind="frost", at=[0, 0, .34], when="fire", col="#ffffff", n=8), dict(kind="steam", at=[0, 0, -.13], when="reload", col="#e8f8ff", n=4)])
def frostbite(g):
    b = g.body
    # the sleeve, knitted in ribs, cream at both ends
    rib = [((.0215 + (.0028 if i % 2 else 0)) * cos(2 * PI * i / 24), (.0215 + (.0028 if i % 2 else 0)) * sin(2 * PI * i / 24)) for i in range(24)]
    for z0, z1, c in ((-.1, -.082, WOOL_L), (-.082, .03, WOOL), (.03, .056, WOOL_L)):
        q = 1.13 if c is WOOL_L else 1.
        sweep(b, [(0, 0, z0), (0, 0, z0 + .003), (0, 0, z1 - .003), (0, 0, z1)], rib, c, scale=lambda t: q * (1 if .1 < t < .9 else .93), soft=50)
    # the flask
    turned(b, [(-.112, .017), (-.1, .02), (.05, .02), (.056, .03), (.062, .04), (.07, .0455), (.082, .0475), (.215, .0475), (.236, .044), (.252, .034), (.262, .028)], SILVER, 24)
    for z in (.086, .2):
        b.torus(0, 0, z, .0475, .0036, SILVER_D, n=24, k=5, axis="z")
    turned(b, [(.2035, .047), (.204, .0492), (.2135, .049), (.214, .047)], COBALT, 24, soft=30)
    # blue collar with fins
    turned(b, [(.254, .031), (.256, .041), (.262, .043), (.266, .035), (.272, .035), (.274, .043), (.28, .045), (.284, .036), (.29, .036), (.292, .045), (.298, .047), (.304, .038)], COBALT, 24, soft=30)
    # the mouth, grown over with rime
    def rime(t):
        t.torus(0, 0, .31, .031, .014, RIME, n=16, k=6, axis="z")
        for i in range(8):
            a = i * 2 * PI / 8 + .2
            t.ball(.034 * cos(a), .034 * sin(a), .306 + .008 * (i % 3), .013 + .004 * (i % 2), RIME, sub=1)
        t.ball(0, -.03, .328, .017, RIME, sub=1)
        t.ball(.0, .0, .312, .024, RIME, sub=2)
        for a, z in ((1.57, .235), (.75, .262), (2.35, .25), (3.2, .228), (-.05, .232), (-1.57, .262), (3.75, .262), (-.7, .265)):
            P = [(.0445 * cos(a + k * .05), .0445 * sin(a + k * .05), .305 + (z - .305) * k / 4) for k in range(5)]
            t.tube(P, .0135, RIME, n=8, r2=.0075)
            t.ball(*P[-1], .0095, RIME, sub=1)
    cast(b, RIME, rime, voxel=.0045, smooth=3, tris=900)
    for i, (a, l) in enumerate(((-1.0, .07), (-1.75, .1), (-2.35, .062), (.1, .04), (3.1, .045))):
        p = Vector((.036 * cos(a), .036 * sin(a), .312))
        with aim(b, p, p + Vector((cos(a) * .3, -1, .1 * (i % 2)))):
            crystal(b, l, .0115, ICE if i % 2 else ICE_L, fat=.2)
    # thermometer
    for s in (-1,):
        with b.at(s * .0475, .006, 0):
            b.box(s * .002, -.0125, .143, .006, .025, .1, WOOL_L, bev=.002)
            b.cyl(s * .006, 0, .112, .0034, .072, LIQ, n=8, axis="z")
            b.ball(s * .006, 0, .106, .0065, LIQ, sub=1)
            for k in range(6):
                b.box(s * .0052, .0062, .124 + k * .0115, .0015, .0045, .0018, INK, bev=0)
            for z in (.0985, .1875):
                screw(b, (s * .005, 0, z), (s, 0, 0), .0032, SILVER_D, h=.0015)
    # a valve on top lets the cold out
    v = g.part("valve", (0, .0475, .144), dict(kind="step", axis="y", angle=PI / 3, time=.3))
    b.lathe(0, .044, .144, [(.016, 0), (.016, .005), (.011, .008), (.009, .016)], SILVER_D, n=14)
    v.lathe(0, .01, 0, [(.007, 0), (.007, .012), (.0, .012)], BRASS, n=10)
    v.torus(0, .02, 0, .026, .0048, COBALT, n=18, k=6)
    for i in range(3):
        v.rod((.026 * cos(i * PI / 3), .02, .026 * sin(i * PI / 3)), (-.026 * cos(i * PI / 3), .02, -.026 * sin(i * PI / 3)), .003, COBALT, 6)
    v.lathe(0, .016, 0, [(.009, 0), (.009, .008), (.005, .012), (0, .013)], BRASS, n=10)
    # the cup screwed on behind
    c = g.part("cup", (0, 0, -.108), dict(kind="drop", by=[0, -.02, -.12]))
    turned(c, [(.012, .021), (.004, .034), (.0, .0365), (-.01, .0365), (-.012, .0345), (-.05, .031), (-.056, .027), (-.057, .0)], SILVER, 22)
    turned(c, [(-.018, .0345), (-.0185, .0362), (-.027, .0357), (-.0275, .033)], COBALT, 22)
    c.tube(curve([(0, .033, -.012), (0, .058, -.014), (0, .066, -.03), (0, .054, -.046), (0, .03, -.045)], 3), .0046, SILVER_D, n=6)
    # wrist strap
    w = g.part("strap", (0, -.02, -.09), dict(kind="lag", axis="x", angle=.35))
    P = curve([(0, .003, 0), (.004, -.03, -.018), (.012, -.085, -.03), (.012, -.125, -.012), (0, -.137, .008), (-.012, -.118, .018), (-.012, -.075, .008), (-.004, -.028, -.004), (0, .003, .004)], 4)
    strap(w, P, .015, .0065, WOOL, k=6)
    w.ball(0, -.148, .01, .017, WOOL_L, sub=2, bump=.25, bs=4)
    strap(w, [(0, -.026, -.02), (0, -.026, .004)], .022, .012, SILVER_D, k=8)
    # the lash: stiff, in a broken zigzag
    w = g.part("lash", (0, 0, 0), dict(kind="lash"))
    Q = [Vector(p) for p in ((0, -.008, .33), (0, -.125, .465), (.006, -.165, .215), (0, -.285, .425), (-.006, -.3, .2), (0, -.405, .325))]
    fat = (.027, .031, .029, .025, .0215)
    for i, (a, e) in enumerate(zip(Q, Q[1:])):
        d = (e - a).normalized()
        L = (e - a).length
        o = d.cross(X).normalized()
        p0, p1 = a + d * .009, e - d * .009
        with aim(w, p0, p1, roll=i * .8):
            crystal(w, (p1 - p0).length, fat[i], ICE if i % 2 == 0 else ICE_L, fat=.4 if i % 2 else .55)
        for k, (u, v, l) in enumerate(((.2, .7, .62), (.52, -.6, .4))):  # younger ones grown onto its side
            q = p0 + d * L * u + o * fat[i] * v + X * fat[i] * (.35 - .8 * k)
            with aim(w, q, q + d + o * v * .12):
                crystal(w, L * l, fat[i] * .42, ICE_L if i % 2 == 0 else ICE, n=5, fat=.35)
        ring(w, e, X, .0145, .0052, SILVER, n=14, k=6)
        # splinters where it broke
        for q, l in ((.8, .075), (-.5, .055)):
            t = (Vector((q * .5, -.75, q * .3)) - d * .3).normalized()
            with aim(w, e + t * .004, e + t):
                crystal(w, l, .0095, ICE_L if q > 0 else ICE, n=5, fat=.25)
    with w.at(0, Q[-1].y - .03, Q[-1].z + .084, rx=.35):
        snowflake(w, .092, .012, FLAKE, COBALT)
    # what flies
    k = g.loose("x_link")
    for s in (0, PI):
        with k.at(rx=s, rz=s / 6):
            with aim(k, (0, 0, .004), Z):
                crystal(k, .064, .029, ICE if s else ICE_L, fat=.35)
    ring(k, (0, 0, 0), Z, .0165, .006, SILVER, n=12, k=6)
    for i in range(5):
        a = i * 2 * PI / 5
        with aim(k, (.012 * cos(a), .012 * sin(a), 0), (.05 * cos(a), .05 * sin(a), .03 * (-1) ** i)):
            crystal(k, .044, .011, ICE_L, n=5)
    k = g.loose("x_hook")
    k.lathe(0, 0, -.06, [(0, 0), (.02, .008), (.024, .03), (.012, .056), (.01, .062)], COBALT, n=10, axis="z")
    with k.at(0, 0, .085, rz=PI / 2):
        snowflake(k, .088, .016, FLAKE, COBALT)


# ================================================================ Whipstock: a saddle maker's hand bow. Two riding crops for limbs, a plaited lash for a string
SADDLE = M("c5824a", .5, 0, vary=.16, scale=10, edge="efc08a")
SADDLE_D = M("6a3a26", .55, 0, vary=.14, scale=12, edge="b9794a")
PLAIT = M("33262a", .5, 0, vary=.15, edge="7c6a66")
PLAIT_L = M("e0b478", .6, 0, vary=.1)
INDIGO = M("33499c", .8, 0, vary=.1, edge="8fa3de")
STITCH = M("f6ead0", .8, 0)
ASHWD = M("dcb67c", .5, 0, vary=.1)


def wound(m, path, rk, r, turns, mat, per=8, n=3, ph=0.0):
    """Cord wound round a limb that bends"""
    P = [Vector(p) for p in path]
    N = int(abs(turns) * per)
    o = []
    for i in range(N + 1):
        t = i / N
        q = t * (len(P) - 1)
        k = min(len(P) - 2, int(q))
        d = (P[k + 1] - P[k]).normalized()
        u = Y.cross(d).normalized()
        v = d.cross(u)
        a = 2 * PI * turns * t + ph
        o.append(P[k].lerp(P[k + 1], q - k) + (u * cos(a) + v * sin(a)) * rk(t))
    m.tube(o, r, mat, n=n)


def plaited(m, path, r, mat, mat2=None, pitch=.03, n=4, per=5):
    """A round lash: a core with two strands crossing over it"""
    P = [Vector(p) for p in path]
    L = sum((b - a).length for a, b in zip(P, P[1:]))
    m.tube(P, r, mat, n=n)
    for s in (1, -1):
        wound(m, P, lambda t: r * .82, r * .42, s * L / pitch, mat2 or mat, per=per, n=3, ph=0 if s > 0 else PI)


def stitches(m, path, step, out, mat=STITCH, w=.0022, L=.007):
    """Saddle stitches along a line, lifted along out"""
    for p, d, t in on(path, step):
        m.rod(p - d * L / 2 + Vector(out), p + d * L / 2 + Vector(out), w * .7, mat, 3)


@fused("crossbow+whip", muzzle=[0, .064, .43], sight=[0, .118, .04], junk=[[-.03, .02, .27], [.03, .02, .27], [.03, .03, .02]], flash=dict(kind="none"), act=[0, .072, .27], back=[0, .072, .05],
       fx=[dict(kind="smoke", at=[0, .06, .4], when="fire", col="#d8b890", n=1)])
def whipstock(g):
    b = g.body
    # the tree of the saddle, and the grip under it
    def tree(t):
        strap(t, curve([(0, -.012, -.322), (0, -.014, -.25), (0, -.006, -.17), (0, .004, -.09), (0, .012, -.02), (0, .02, .06)]), keys((0, .04), (1, .04)), keys((0, .11), (.35, .066), (.7, .056), (1, .05)), SADDLE_D)
        strap(t, curve([(0, .0, -.012), (0, -.04, -.02), (0, -.085, -.036), (0, -.122, -.046)]), keys((0, .032), (.5, .032), (1, .035)), keys((0, .054), (.4, .042), (.8, .039), (1, .045)), SADDLE_D)
    cast(b, SADDLE_D, tree, voxel=.004, tris=620)
    G = curve([(0, -.03, -.0195), (0, -.06, -.027), (0, -.09, -.0375), (0, -.112, -.0445)], 4)
    for i in range(8):
        p = Vector(G[1 + int(i * 1.45)])
        strap(b, [p + Vector((0, .003, .0005)), p + Vector((0, -.003, -.0005))], .0375, .0475 - .004 * sin(PI * i / 7), SADDLE if i % 2 else PLAIT, k=10)
    strap(b, [(0, -.116, -.0445), (0, -.122, -.0465), (0, -.13, -.049)], keys((0, .04), (.5, .041), (1, .03)), keys((0, .05), (.5, .051), (1, .038)), BRASS, k=12)
    # blanket and skirts on both sides
    S = [(-.318, .026), (-.326, -.025), (-.3, -.062), (-.245, -.082), (-.19, -.078), (-.145, -.052), (-.118, -.02), (-.104, .012)]
    c0 = Vector((-.21, -.01))
    for s in (-1, 1):
        for q, x, th, mat in ((1.13, .0235, .006, INDIGO), (1.0, .0295, .007, SADDLE)):
            o = line([((z - c0.x) * q + c0.x, min(.013 + max(0, -.25 - z) * .24, (y - c0.y) * q + c0.y)) for z, y in S], 2)
            with b.at(s * x, .03, 0, rz=s * .13):
                b.prism([(z, y - .03) for z, y in o], th, mat, axis="x", bev=.002)
        with b.at(s * .0295, .03, 0, rz=s * .13):
            o = [(s * .0042, (y - c0.y) * .84 + c0.y - .03, (z - c0.x) * .86 + c0.x) for z, y in line(S, 2)]
            stitches(b, o, .0165, (0, 0, 0), L=.0095)
            # a rosette with two thongs
            boss(b, s * .0035, -.055, -.213, [(.019, 0), (.0185, .0025), (.0165, .004), (.014, .0025), (.011, .004), (.004, .008), (0, .008)], BRASS, s=s, n=14)
            for z in (-.006, .006):
                strap(b, curve([(s * .006, -.063, -.213 + z * .5), (s * .0095, -.09, -.213 + z * 1.4), (s * .008, -.122 - z, -.215 + z * 2)], 2), .0065, .0022, SADDLE_D, side=Z, k=4)
    # the seat: cantle behind, a long dip, and the horn
    E = curve([(0, .098, -.336), (0, .07, -.326), (0, .04, -.298), (0, .024, -.25), (0, .021, -.2), (0, .03, -.15), (0, .05, -.112), (0, .068, -.092)], 3)
    strap(b, E, keys((0, .05), (.05, .08), (.14, .096), (.32, .088), (.6, .066), (1, .03)), keys((0, .011), (.2, .017), (.7, .018), (1, .024)), SADDLE, k=12)
    strap(b, [Vector(p) + Vector((0, -.0045, -.004 if i < 5 else 0)) for i, p in enumerate(E[:16])], keys((0, .056), (.06, .087), (.16, .102), (.36, .094), (1, .072)), .013, SADDLE_D, k=8)
    for s in (-1, 1):
        stitches(b, [Vector(p) + Vector((s * (keys((0, .072), (.14, .096), (.32, .088), (.6, .066), (1, .03))(i / (len(E) - 1)) / 2 - .009), .0088, .001)) for i, p in enumerate(E)][3:18], .018, (0, 0, 0), L=.0095)
    with b.at(0, .05, -.094, rx=.12):
        b.lathe(0, 0, 0, [(.026, 0), (.019, .012), (.0145, .026), (.015, .034), (.024, .039), (.027, .044), (.026, .05), (.02, .053), (0, .054)], SADDLE, n=14)
        b.lathe(0, .0525, 0, [(.013, 0), (.0125, .0025), (.009, .0035), (0, .0045)], BRASS, n=12)
    # the fore-end: leather sewn over ash, brass lips for the bolt
    strap(b, curve([(0, .02, .045), (0, .02, .12), (0, .024, .24), (0, .03, .375)], 2), keys((0, .042), (.3, .041), (1, .034)), keys((0, .052), (.4, .046), (1, .042)), SADDLE, k=12)
    for z, w, h in ((.052, .0455, .055), (.232, .0405, .0475)):
        strap(b, [(0, .021, z - .007), (0, .021, z + .007)], w, h, BRASS, k=12)
    mirror(lambda s: b.box(s * .0065, .047, .225, .004, .009, .32, BRASS, bev=.001))
    for s in (-1, 1):
        stitches(b, [(s * .0198, .012, .07), (s * .0198, .012, .13), (s * .0186, .016, .215)], .017, (0, 0, 0), L=.0095)
        screw(b, (s * .0225, .022, .052), (s, 0, 0), .0055, BRASS_D)
    b.box(0, .046, .03, .024, .02, .034, BRASS_D, bev=.004)
    side_loft(b, line([(.036, 0), (.031, -.018), (.033, -.03), (.041, -.041)], 2), oval(.0046, .0038, 6), BRASS)
    side_loft(b, line([(.09, 0), (.093, -.026), (.076, -.05), (.05, -.056), (.022, -.048), (.01, -.034)], 2), oval(.0065, .003, 6), BRASS)
    # the yoke that holds both crops
    def yoke(t):
        strap(t, curve([(-.062, .034, .386), (-.03, .032, .378), (0, .03, .374), (.03, .032, .378), (.062, .034, .386)]), keys((0, .026), (.5, .042), (1, .026)), keys((0, .026), (.5, .034), (1, .026)), BRASS, side=Y)
        strap(t, [(0, .028, .34), (0, .03, .395), (0, .026, .412)], .03, .03, BRASS)
    cast(b, BRASS, yoke, voxel=.0036, tris=480)
    b.box(0, .06, .377, .004, .052, .009, BRASS, bev=.001)
    b.ball(0, .115, .377, .0052, STITCH, sub=1)
    # limbs
    tips = {}
    for s in (-1, 1):
        P = curve([(s * .05, .034, .384), (s * .115, .038, .392), (s * .185, .044, .37), (s * .245, .05, .318), (s * .283, .056, .246), (s * .296, .06, .2)], 4)
        f = lambda t: .0125 - .0072 * t
        sweep(b, P, oval(1, 1, 8), PLAIT, scale=f)
        wound(b, P[:17], lambda t: .0127 - .0058 * t, .003, 10 * s, PLAIT_L, per=6, n=3)
        for i, q in ((5, .0128), (12, .0102), (17, .0082)):
            d = (Vector(P[i + 1]) - Vector(P[i])).normalized()
            strap(b, [Vector(P[i]) - d * .007, Vector(P[i]) + d * .007], q * 2, q * 2, BRASS, side=Y, k=10)
        # the leather keeper at the tip
        e = Vector(P[-1])
        strap(b, curve([e + Vector((0, 0, .012)), e + Vector((s * .004, .001, -.014)), e + Vector((s * .014, .002, -.05)), e + Vector((s * .03, .002, -.085))], 3), keys((0, .011), (.35, .024), (.8, .03), (1, .022)), keys((0, .011), (.4, .0045), (1, .004)), SADDLE, side=Y, k=6)
        tips[s] = Vector(P[18])
    # a stirrup to put a foot in
    st = curve([(.0, .024, .402), (.022, .022, .412), (.041, .02, .44), (.047, .018, .478), (.046, .017, .497)], 2)
    for s in (-1, 1):
        strap(b, [(s * x, y, z) for x, y, z in st], keys((0, .02), (.5, .013), (1, .016)), .0085, BRASS, side=Y, k=8)
        b.ball(s * .046, .017, .5, .009, BRASS, sub=1)
    strap(b, [(-.044, .017, .5), (0, .017, .505), (.044, .017, .5)], .03, .0075, SADDLE_D, side=Y, k=8)
    # the string: a plaited loop crossed at the nut, so it lies like an eight
    n = Vector((0, .062, .05))
    for s, name in ((1, "left"), (-1, "right")):
        w = g.part(name, tips[s], dict(kind="swing", axis="y", angle=s * .62, time=.24))
        e = n - tips[s]
        o = Vector((-e.z, 0, e.x)).normalized() * .017
        for k in (-1, 1):
            w.tube(curve([(0, 0, 0), e * .3 + o * k, e * .7 + o * k * .9, e], 3), .0036, PLAIT_L, n=5)
        w.torus(0, 0, 0, .0095, .0036, PLAIT_L, n=10, k=5)
        strap(w, [e * .93, e * 1.0], .013, .01, PLAIT, side=Y, k=6)
    # the bolt
    q = g.part("bolt", (0, .0625, .056), dict(kind="slide", by=[0, 0, -.1], back=.4))
    q.cyl(0, 0, 0, .0048, .335, ASHWD, n=7, axis="z")
    q.lathe(0, 0, .33, [(.0055, 0), (.0085, .004), (.0085, .012), (.004, .03), (0, .046)], BRASS, n=8, axis="z")
    fletch(q, .012, .07, .015, .0045, INDIGO, turn=0)
    # the end of the lash: a turn round the horn, then a long tail
    w = g.part("tail", (0, .082, -.092), dict(kind="lag", axis="x", angle=.3))
    turn = [(.0185 * cos(a), -.004 - .0025 * k, .0185 * sin(a)) for k, a in enumerate([PI / 2 - i * PI / 5 for i in range(12)])]
    P = turn + curve([turn[-1], (-.033, -.05, .012), (-.05, -.12, -.015), (-.052, -.2, -.05), (-.05, -.27, -.03), (-.05, -.31, .025), (-.05, -.29, .075)], 4)[1:]
    plaited(w, P, .0062, PLAIT_L, SADDLE_D, pitch=.05)
    e, d = Vector(P[-1]), (Vector(P[-1]) - Vector(P[-2])).normalized()
    with aim(w, e, e + d):
        w.lathe(0, 0, 0, [(0, -.004), (.0105, 0), (.0105, .014), (.007, .018)], BRASS, n=10)
        for i in range(5):
            a = i * 2 * PI / 5
            w.rod((.004 * cos(a), .015, .004 * sin(a)), (.013 * cos(a), .06, .013 * sin(a)), .0035, INDIGO, 4, r2=.0015)
    # fringe under the fore-end
    w = g.part("fringe", (0, -.002, .3), dict(kind="lag", axis="x", angle=.25))
    for i in range(9):
        z = -.05 + i * .0125
        w.box(0, -.052 - .018 * sin(PI * i / 8), z, .003, .056 + .018 * sin(PI * i / 8), .0085, SADDLE if i % 2 else SADDLE_D, bev=0, taper=None)
    strap(w, [(0, .004, -.06), (0, .007, .0), (0, .01, .06)], .008, .01, SADDLE_D, k=6)
    # the lash when it flies
    k = g.loose("x_link")
    plaited(k, [(0, 0, -.066), (0, .003, -.022), (0, -.003, .022), (0, 0, .066)], .0145, PLAIT_L, SADDLE_D, pitch=.066, n=9, per=10)
    k = g.loose("x_hook")
    k.lathe(0, 0, -.06, [(.012, 0), (.021, .004), (.021, .026), (.013, .034)], BRASS, n=10, axis="z")
    for i in range(7):
        a = i * 2 * PI / 7
        strap(k, curve([(.006 * cos(a), .006 * sin(a), -.03), (.018 * cos(a), .018 * sin(a), .03), (.036 * cos(a), .036 * sin(a), .1)], 2), .013, .0045, INDIGO if i % 2 else SADDLE, side=(-sin(a), cos(a), 0), k=4)


# ================================================================ Ringmaster: the big top on a rifle. The barrel is its pole, a circus drum turns under the canvas, the stock is the chair for the lions
RED = M("cf2f2b", .5, .05, vary=.06, edge="f08a78")
CANVAS_W = M("f6ecd6", .6, 0, vary=.05, edge="ffffff")
STARBLUE = M("2a4f9e", .32, .15, edge="9cc0f0")
STARBLUE_D = M("1c3266", .5, .1)
GOLD = M("e6b250", .32, .5, edge="fff0b8")
VELVET = M("a81f30", .85, 0, vary=.1)
BULB = M("ffb545", .3, 0, glow=.8)
WHIPB = M("57383a", .42, 0, vary=.12, edge="8a7c78")
AX = .036


def star5(m, R, th, mat, k=.42, bev=0):
    """A five pointed star lying on XZ, face up"""
    m.prism([((R if i % 2 == 0 else R * k) * sin(PI * i / 5), (R if i % 2 == 0 else R * k) * cos(PI * i / 5)) for i in range(10)], th, mat, axis="y", bev=bev)


def barber(m, z0, z1, r0, r1, y, n=12, rows=14, twist=PI / 6):
    """A tapering pole painted in a red and white spiral"""
    for c, mat in ((0, RED), (1, CANVAS_W)):
        vs, fs = [], []
        for k in range(rows + 1):
            t = k / rows
            r = r0 + (r1 - r0) * t
            vs += [(r * cos(2 * PI * i / n + twist * k), y + r * sin(2 * PI * i / n + twist * k), z0 + (z1 - z0) * t) for i in range(n)]
        for k in range(rows):
            for i in range(n):
                if i // 3 % 2 == c:
                    j = (i + 1) % n
                    fs.append((k * n + i, k * n + j, k * n + n + j, k * n + n + i))
        m.faces(vs, fs, mat, soft=60)


def bigtop(m, prof, n=12, drop=.024, puff=.05):
    """The canvas: prof = [(z, radius)...] from the rim to the peak, in red and white gores with a scalloped edge"""
    for g in range(n):
        vs, fs = [], []
        for z, r in prof:
            for j in range(5):
                a = 2 * PI * (g + j / 4 - .5) / n + PI / 2
                q = r * (1 + puff * sin(PI * j / 4))
                vs.append((q * cos(a), AX + q * sin(a), z))
        for k in range(len(prof) - 1):
            for j in range(4):
                fs.append((k * 5 + j, k * 5 + j + 1, k * 5 + 6 + j, k * 5 + 5 + j))
        b = len(vs)  # the scallop
        z, r = prof[0]
        for j in range(5):
            a = 2 * PI * (g + j / 4 - .5) / n + PI / 2
            u = sin(PI * j / 4)
            q = r * (1.012 + puff * u)
            vs.append((q * cos(a), AX + q * sin(a), z - .006 - drop * u ** .7))
        for j in range(4):
            fs.append((b + j, b + j + 1, j + 1, j))
        m.faces(vs, fs, RED if g % 2 else CANVAS_W, soft=45, double=True)


@fused("repeater+whip", muzzle=[0, .036, .612], sight=[0, .15, -.01], butt=[0, -.03, -.385], L=dict(p=[0, .012, .3]), junk=[[-.03, .036, .4], [.03, .036, .4], [0, .0, .45]], mag=[.075, .03, .06], off=[.14, -.08, .0], act=[.02, -.04, .05],
       flash=dict(kind="star", col="#ffd884", size=.46), fx=[dict(kind="spark", at=[0, .036, .61], when="fire", col="#ffe08a", n=8), dict(kind="glow", at=[0, .06, .13], when="always", col="#ffc860", n=2)])
def ringmaster(g):
    b = g.body
    # the stock: the bent back of a circus chair
    def chair(t):
        strap(t, curve([(0, .03, -.015), (0, .018, -.055), (0, .012, -.1), (0, .014, -.14)]), keys((0, .034), (1, .026)), keys((0, .056), (.4, .042), (1, .05)), STARBLUE)
        out = curve([(0, .018, -.1), (0, .045, -.15), (0, .056, -.23), (0, .056, -.31), (0, .036, -.362), (0, -.03, -.376), (0, -.096, -.362), (0, -.118, -.31), (0, -.108, -.235), (0, -.068, -.165), (0, .0, -.1)], 5)
        t.tube(out, .0125, STARBLUE, n=10)
        t.tube(hoop2, .0078, STARBLUE, n=8, closed=True)
        for y, z, y1, z1 in ((.012, -.125, .008, -.165), (.028, -.27, .052, -.27), (-.083, -.28, -.112, -.28)):
            t.rod((0, y, z), (0, y1, z1), .0085, STARBLUE, 8)
    hoop2 = [p for p in curve([(0, .006, -.16), (0, .022, -.205), (0, .03, -.265), (0, .018, -.322), (0, -.03, -.343), (0, -.076, -.325), (0, -.084, -.27), (0, -.06, -.205), (0, -.02, -.165), (0, .006, -.16)], 4)][:-1]
    cast(b, STARBLUE, chair, voxel=.0036, tris=1180)
    # a velvet panel with a gold star, like the back of the good chair
    ctr = Vector((0, -.027, -.256))
    for s in (-1, 1):
        rim = [Vector(p) for p in hoop2[::2]]
        n, vs = len(rim), []
        for q, x in ((.97, .003), (.86, .0095), (.55, .0135)):
            vs += [ctr + (p - ctr) * q + X * s * x for p in rim]
        vs.append(ctr + X * s * .0145)
        fs = [(k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i) for k in range(2) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
        b.faces(vs, [f[::-1] for f in fs] if s > 0 else fs, VELVET, soft=70)
        with b.at(s * .0125, ctr.y, ctr.z, rz=-s * PI / 2):
            star5(b, .026, .0045, GOLD, bev=.0008)
    for s in (-1, 1):
        for y, z in ((.026, -.128), (-.024, -.133)):
            screw(b, (s * .0125, y, z), (s, 0, 0), .0052, GOLD)
    # its cushion, buttoned in gold
    strap(b, curve([(0, .046, -.365), (0, .02, -.383), (0, -.03, -.391), (0, -.08, -.383), (0, -.106, -.365)], 3), keys((0, .024), (.3, .042), (.7, .042), (1, .024)), keys((0, .012), (.3, .022), (.7, .022), (1, .012)), VELVET, k=10)
    for y in (-.06, -.03, 0):
        b.ball(0, y, -.4035 + abs(y + .03) * .08, .0052, GOLD, sub=0, soft=180)
    turnedy = [(-.02, .036), (-.018, .05), (-.012, .0685), (-.004, .071), (.002, .066), (.004, .05)]
    with b.at(0, AX, 0):
        turned(b, turnedy, GOLD, 28)
        for i in range(10):  # rays on the plate behind the drum
            a = 2 * PI * i / 10
            b.rod((.04 * cos(a), .04 * sin(a), -.0195), (.063 * cos(a), .063 * sin(a), -.0135), .0032, STARBLUE, 4, r2=.0018)
        b.cyl(0, 0, 0, .009, .13, STEEL, n=8, axis="z")
        turned(b, [(.108, .03), (.109, .062), (.125, .078), (.13, .03)], STARBLUE_D, 24)
    # the keel under the drum
    strap(b, curve([(0, .012, -.03), (0, -.024, -.012), (0, -.041, .02), (0, -.041, .075), (0, -.03, .115), (0, -.0, .13)], 4), .022, .011, GOLD, k=10)
    for s in (-1, 1):
        screw(b, (s * .011, -.04, .05), (s, 0, 0), .007, STARBLUE_D)
    side_loft(b, line([(.018, -.043), (.013, -.055), (.015, -.066), (.022, -.075)], 3), oval(.0045, .0038, 6), GOLD)
    # the canvas and its lamps
    prof = [(.124, .09), (.138, .082), (.158, .068), (.186, .051), (.215, .038), (.26, .0275), (.31, .0205), (.34, .018)]
    bigtop(b, prof)
    for i in range(12):
        a = 2 * PI * (i - .5) / 12 + PI / 2
        b.ball(.092 * cos(a), AX + .092 * sin(a), .121, .0066, BULB, sub=1 if i < 0 else 0, soft=180)
    with b.at(0, AX, 0):
        b.torus(0, 0, .1245, .09, .0026, GOLD, n=24, k=4, axis="z")
        turned(b, [(.33, .0165), (.332, .022), (.34, .024), (.35, .0215), (.356, .015)], GOLD, 16)
    # the pole
    barber(b, .35, .56, .0145, .012, AX, rows=12)
    with b.at(0, AX, 0):
        turned(b, [(z - .055, q) for z, q in ((.6, .0115), (.602, .0165), (.61, .0175), (.614, .0135), (.62, .0125), (.624, .019), (.632, .0265), (.643, .0295), (.654, .0275), (.662, .021), (.665, .016), (.6652, .0095), (.63, .0085))], GOLD, 18)
        b.cyl(0, 0, .59, .0088, .004, HOLE, n=10, axis="z")
    # sights: a star with a hole, and the flagpole's foot
    b.rod((0, AX + .066, -.006), (0, .14, -.006), .0042, GOLD, 8, r2=.003)
    ring(b, (0, .15, -.006), Z, .0095, .0022, GOLD, n=14, k=5)
    b.rod((0, AX + .024, .588), (0, .212, .588), .0026, GOLD, 6)
    b.ball(0, .1495, .588, .0048, CANVAS_W, sub=1)
    b.ball(0, .214, .588, .0062, GOLD, sub=1)
    # the drum
    d = g.part("drum", (0, AX, .055), dict(kind="step", axis="z", angle=PI / 3, time=.32))
    turned(d, [(-.044, .03), (-.0445, .057), (-.04, .06)], CANVAS_W, 24)
    turned(d, [(-.04, .0575), (.04, .0575)], STARBLUE, 24)
    turned(d, [(.04, .06), (.0445, .057), (.044, .03)], CANVAS_W, 24)
    for z in (-.037, .037):
        turned(d, [(z - .006, .0575), (z - .005, .0635), (z + .005, .0635), (z + .006, .0575)], GOLD, 24)
    Z6 = [(.0605 * cos(PI * i / 6), .0605 * sin(PI * i / 6), .031 * (-1) ** i) for i in range(12)]
    for p, q in zip(Z6, Z6[1:] + Z6[:1]):
        mid = (Vector(p) + Vector(q)) / 2
        mid = Vector((mid.x * 1.03, mid.y * 1.03, mid.z))
        d.tube([p, mid, q], .0028, CANVAS_W, n=3)
    for i in range(6):
        a = PI * (2 * i + 1) / 6
        with aim(d, (.0565 * cos(a), .0565 * sin(a), .012), (.07 * cos(a), .07 * sin(a), .012)):
            star5(d, .0125, .003, GOLD)
    # the lever: a hoop to jump through
    v = g.part("hoop", (0, -.041, .062), dict(kind="swing", axis="x", angle=-.34, time=.42))
    v.torus(0, -.052, -.03, .047, .0056, GOLD, n=22, k=5, axis="x")
    strap(v, [(0, .004, .0), (0, -.012, -.001), (0, -.026, -.0015)], .016, .015, GOLD, k=8)
    boss(v, -.0085, 0, 0, [(.0085, 0), (.0075, .003), (0, .003)], STARBLUE, s=-1, n=10)
    boss(v, .0085, 0, 0, [(.0085, 0), (.0075, .003), (0, .003)], STARBLUE, s=1, n=10)
    for i in range(9):
        a = math.radians(-160 + i * 32.5) - .35
        v.ball(0, -.052 + .0535 * sin(a), -.03 + .0535 * cos(a), .0042, RED, sub=0, soft=180)
    # the pennant
    q = g.part("pennant", (0, .188, .588), dict(kind="lag", axis="y", angle=.5))
    def flag(x):
        return (.007 * sin(x * 48), .004 * sin(x * 30))
    N = 7
    for c, (k0, k1), mat in ((0, (-1, 1), RED), (1, (-.36, .36), CANVAS_W)):
        vs, fs = [], []
        for i in range(N + 1):
            t = i / N
            x, y = flag(t * .12)
            h = .021 * (1 - .82 * t)
            for k in (k0, k1):
                vs += [(x + (.0008 + .0006 * c), y + h * k, -.125 * t), (x - (.0008 + .0006 * c), y + h * k, -.125 * t)]
        for i in range(N):
            a, e = i * 4, i * 4 + 4
            fs += [(a, a + 2, e + 2, e), (a + 1, e + 1, e + 3, a + 3)] + ([(a, e, e + 1, a + 1), (a + 2, a + 3, e + 3, e + 2)] if c == 0 else [])
        fs += [(0, 1, 3, 2)]
        solid(q, vs, fs + [(N * 4, N * 4 + 2, N * 4 + 3, N * 4 + 1)] + ([(i * 4, i * 4 + 4, i * 4 + 5, i * 4 + 1) for i in range(N)] + [(i * 4 + 2, i * 4 + 3, i * 4 + 7, i * 4 + 6) for i in range(N)] if c else []), mat, soft=60)
    # the lash, coiled and hung on the keel
    strap(b, [(0, -.031, .162), (0, -.024, .181)], .02, .006, GOLD, k=8)
    ring(b, (0, -.036, .172), X, .0095, .003, GOLD, n=12, k=5)
    w = g.part("lash", (0, -.043, .173), dict(kind="lag", axis="x", angle=.22))
    P = round_and_round((-.073, .004), .066, 95, -880, -.014, .014, n=16, sy=1.08, grow=.006)
    P += curve([P[-1], (.016, -.165, .01), (.014, -.195, .05), (.01, -.185, .095)], 4)[1:]
    w.tube(P, .0062, WHIPB, n=6, r2=.004)
    strap(w, [(0, .006, .0), (0, -.017, .001)], .046, .026, RED, k=8)
    for i in (12, 24, 36):
        e = Vector(P[i])
        t = (Vector(P[i + 1]) - Vector(P[i - 1])).normalized()
        with aim(w, e - t * .006, e + t):
            w.cyl(0, 0, 0, .0083, .012, GOLD, n=8)
    e = Vector(P[-1])
    t = (e - Vector(P[-2])).normalized()
    with aim(w, e, e + t):
        w.lathe(0, 0, 0, [(.005, -.012), (.0085, -.006), (.0085, .004), (.0125, .012), (.0085, .022), (.004, .034), (0, .044)], GOLD, n=10)
    # the lash when it flies
    k = g.loose("x_link")
    k.tube([(0, 0, -.066), (0, .003, -.02), (0, -.003, .02), (0, 0, .066)], .0115, WHIPB, n=8)
    wound(k, [(0, 0, -.06), (0, 0, .06)], lambda t: .0112, .0032, 2.5, RED, per=8, n=4)
    for z in (-.05, .042):
        k.lathe(0, 0, z, [(.0115, 0), (.0165, .001), (.0165, .009), (.0115, .01)], GOLD, n=12, axis="z")
    k = g.loose("x_hook")
    k.lathe(0, 0, -.06, [(.011, 0), (.02, .006), (.02, .024), (.03, .044), (.022, .075), (.01, .11), (0, .14)], GOLD, n=12, axis="z")
    for i in range(6):
        a = i * PI / 3
        strap(k, curve([(.018 * cos(a), .018 * sin(a), -.045), (.045 * cos(a), .045 * sin(a), -.005), (.055 * cos(a), .055 * sin(a), .055)], 2), .014, .004, RED if i % 2 else CANVAS_W, side=(-sin(a), cos(a), 0), k=4)
