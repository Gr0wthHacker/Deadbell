"""Five doors to stand behind: an electric doorbell, a platform gate, a folding tram door, a club door and a revolving door.

Each is drawn upright round its own middle and then leaned back, so that lamps from above fall on its face."""
from contextlib import contextmanager

from fuse_lib import *
from mathutils import Matrix, Vector

CX = .13  # the middle, halfway between the two hands


@contextmanager
def lean(m, a, z, x=CX, y=0.):
    """Draw in the door's own space: across, up, and out of its face"""
    m.at(x, y, z, rx=a)
    try:
        yield m
    finally:
        m.stack.pop()


def put(a, z0, x, y, z, cx=CX):
    """From the door's own space to the gun's"""
    return (cx + x, y * cos(a) - z * sin(a), z0 + y * sin(a) + z * cos(a))


def way(a, v):
    """A direction of the leaned door, for the axis of a part"""
    return [round(q, 4) for q in Matrix.Rotation(a, 3, "X") @ Vector(v)]


def inset(poly, d):
    """The same outline, d further in"""
    n, o = len(poly), []
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    k = 1 if area > 0 else -1
    for i in range(n):
        p, q, r = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        u, v = (q - p).normalized(), (r - q).normalized()
        a, b = Vector((-u.y, u.x)) * k, Vector((-v.y, v.x)) * k
        h = (a + b).normalized()
        o.append(tuple(q + h * d / max(.35, h.dot(a))))
    return o


def slab(m, mat, poly, th, z=0., holes=(), bev=.004, soft=43):
    if holes:
        cut(m, mat, lambda t: t.prism(poly, th, mat, z=z, bev=0), lambda t: [t.prism(h, .5, mat, bev=0) for h in holes], bev=bev, soft=soft)
    else:
        m.prism(poly, th, mat, z=z, bev=bev)


def frame(m, mat, poly, w, th, z=0., bev=.004):
    slab(m, mat, poly, th, z, [inset(poly, w)], bev)


def rect(x, y, w, h, r=.0, n=3):
    """Middle, width, height, round corners"""
    if r <= 0:
        return [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
    o = []
    for cx, cy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            o.append((x + cx * (w / 2 - r) + r * cos(a), y + cy * (h / 2 - r) + r * sin(a)))
    return o


def bail(m, x, z0, z1, mat, r=.009, y=.095, foot=.019):
    """A bent bar from the door to the hand and back"""
    m.tube(curve([(x, -y, z0 + .004), (x, -y, .03), (x, -y + .008, .008), (x, -y + .034, 0)], 2) + curve([(x, y - .034, 0), (x, y - .008, .008), (x, y, .03), (x, y, z1 + .004)], 2), r, mat, n=7)
    for yy, z in ((-y, z0), (y, z1)):
        m.cyl(x, yy, z - .008, foot, .012, mat, n=12, axis="z", bev=.003)


# ---------------------------------------------------------------- Doorbell
D_TEAL = M("0a8f8b", .2, .05, edge="8ff0e4", vary=.04, ao=.42)
D_DARK = M("0b6a6b", .35, .05, edge="4fb8b2", ao=.5)
D_FLD = D_TEAL.but(ao=.1)
D_BAK = M("e9dcba", .45, 0, edge="fff8e4", ao=.55)
D_BRS = M("f0b448", .25, .42, edge="fff3c4", vary=.03, ao=.8)
D_BRD = M("bd8636", .34, .45, edge="f0c878")
D_LIT = Mat("ffb95a", .3, glow=.4, wear=0, dirt=0, vary=.1, scale=9)
D_AMB = Mat("ff7a10", .15, glow=.62, wear=0, dirt=0, vary=.03)
D_JAR = Mat("a9d8c4", .12, .1, glow=.12, wear=0, dirt=0, vary=.04)
D_NIK = M("d3d8da", .24, .55, edge="ffffff")
D_COP = M("d8753f", .32, .5, edge="ffc79a", vary=.12, scale=60)


def keyhole(R, cy, x1, y1, n=26, xn=None, c=.022):
    """A round head on a skirt that widens to the foot"""
    a0 = math.degrees(math.acos((xn or R * .53) / R)) * -1
    o = [(R * cos(math.radians(a0 + (180 - 2 * a0) * i / n)), cy + R * sin(math.radians(a0 + (180 - 2 * a0) * i / n))) for i in range(n + 1)]
    xn, yn = o[0]
    side = [(xn + (x1 - xn) * (t ** 1.7), yn + (y1 - yn) * t) for t in (.95, .84, .7, .56, .42, .28, .13)]
    foot = [(x1 - c, y1), (x1 - c * .3, y1 + c * .3)]
    return [(-x, y) for x, y in side[::-1]] + [(-x, y) for x, y in foot[::-1]] + foot + side + o


@fused("arcrod+tramdoor", muzzle=list(put(-.36, .185, 0, .245, .16)), L=dict(p=[.26, 0, 0], d=[.4, .1, .9]), s=1.2, junk=[[.35, -.36, .33], [-.09, -.36, .33], [.13, .5, .03]], mag=[.2, .2, -.02], off=[.02, .1, -.12],
       flash=dict(kind="ring", col="#bfefff", size=.8),
       fx=[dict(kind="arc", at=put(-.36, .185, -.17, .27, .06), to=put(-.36, .185, -.42, .34, .2), when="fire", col="#9fe8ff", n=3), dict(kind="arc", at=put(-.36, .185, .1, .4, .06), to=put(-.36, .185, .3, .56, .2), when="fire", col="#9fe8ff", n=3),
           dict(kind="arc", at=put(-.36, .185, .17, .13, .06), to=put(-.36, .185, .05, -.05, .05), when="always", col="#9fe8ff", n=2), dict(kind="glow", at=put(-.36, .185, 0, -.235, .06), when="always", col="#ff9a2c", n=3), dict(kind="spark", at=put(-.36, .185, .16, .13, .06), when="fire", col="#d8f6ff", n=6)])
def doorbell(g):
    a, z0, by = -.36, .185, .245
    m = g.body
    P = keyhole(.292, by, .262, -.5)
    with lean(m, a, z0):
        slab(m, D_FLD, P, .036, 0, [rect(0, -.078, .196, .112, .012)], bev=0)
        slab(m, D_TEAL, P, .064, 0, [keyhole(.266, by, .234, -.474, xn=.129)], bev=.007)
        # fan light all round the bell: lit panes between brass bars
        m.cyl(0, by, .012, .264, .009, D_LIT, n=28, axis="z")
        ring(m, (0, by, .025), (0, 0, 1), .262, .0065, D_BRS, n=28, k=6)
        for i in range(12):
            t = 2 * PI * (i + .5) / 12
            m.beam((.18 * cos(t), by + .18 * sin(t), .023), (.262 * cos(t), by + .262 * sin(t), .023), .009, .01, D_BRS, bev=0)
        m.lathe(0, by, .019, [(.2, 0), (.199, .01), (.19, .015), (.15, .013)], D_TEAL, n=28, axis="z")
        # the gong on its pillar, two lines turned into it, held by a nut
        m.cyl(0, by, .02, .04, .03, D_BRD, n=12, axis="z")
        m.lathe(0, by, .042, [(.15, .006), (.176, 0), (.183, .004), (.182, .013), (.174, .024), (.168, .028), (.163, .036), (.146, .058), (.121, .0765), (.117, .0755), (.113, .0815), (.08, .095), (.04, .1035), (0, .105)], D_BRS, n=32, axis="z", soft=32)
        m.lathe(0, by, .146, [(.034, 0), (.034, .005), (.028, .009), (.02, .011), (.018, .021), (.011, .029), (0, .031)], D_NIK, n=14, axis="z")
        # the works in the neck: a dark well, a brass sill, two coils on a yoke
        m.box(0, -.142, -.012, .21, .128, .008, D_DARK, bev=0)
        slab(m, D_BRS, rect(0, -.078, .216, .132, .02), .012, .021, [rect(0, -.078, .186, .102, .012)], bev=.003)
        m.box(0, -.128, .014, .15, .012, .036, D_NIK, bev=.003)
        for x in (-.04, .04):
            m.cyl(x, -.117, .016, .032, .006, PORCELAIN, n=16)
            m.cyl(x, -.051, .016, .032, .006, PORCELAIN, n=16)
            m.lathe(x, -.111, .016, [(.027, 0)] + [(.027 + (.0025 if i % 2 else 0), .06 * i / 8) for i in range(9)], D_COP, n=14, soft=20)
            m.cyl(x, -.046, .016, .011, .012, D_NIK, n=10)
        m.tube(curve([(-.04, -.108, .046), (-.075, -.118, .046), (-.083, -.09, .036), (-.083, -.05, .03)], 4), .0032, D_COP, n=5)
        # the button: an amber dome in a turned rosette
        m.lathe(0, -.25, .017, [(.084, 0), (.086, .006), (.08, .012), (.068, .013), (.062, .02), (.054, .021), (.05, .012)], D_BRS, n=28, axis="z", soft=30)
        for i in range(8):
            t = 2 * PI * (i + .5) / 8
            m.ball(.0745 * cos(t), -.25 + .0745 * sin(t), .029, .0065, D_BRS, sub=1)
        # a plate for letters
        slab(m, D_BRS, rect(0, -.378, .25, .068, .02), .014, .023, [rect(0, -.378, .2, .034, .006)], bev=.003)
        m.box(0, -.4, .008, .21, .044, .014, HOLE, bev=0)
        for s in (-1, 1):
            screw(m, (s * .112, -.378, .03), (0, 0, 1), .0065, D_BRD)
        # kick plate, following the foot
        K = keyhole(.262, by, .23, -.47, xn=.125)
        w = lambda y: .125 + (.23 - .125) * ((y - .015) / (-.47 - .015)) ** 1.7 - .006
        m.prism([(-w(-.46) + .004, -.462), (w(-.46) - .004, -.462), (w(-.43), -.43), (-w(-.43), -.43)], .008, D_BRS, z=.02, bev=.002)
        # behind it: a shelf of walnut with the two wet cells that feed the bell, and their wires
        m.lathe(0, by, -.018, [(.23, 0), (.225, -.012), (.2, -.014), (0, -.014)][::-1], D_BAK, n=28, axis="z")
        m.box(0, .165, -.074, .26, .018, .094, WALNUT, bev=.005)
        for x in (-.1, .1):
            m.box(x, .13, -.05, .014, .036, .05, D_BRS, bev=.003)
        for x in (-.062, .062):
            m.lathe(x, .183, -.078, [(.041, 0), (.045, .006), (.045, .074), (.041, .086), (.034, .092)], D_JAR, n=18)
            m.lathe(x, .274, -.078, [(.036, 0), (.037, .012), (.03, .016), (0, .017)], INK, n=16)
            m.cyl(x - .014, .288, -.078, .0055, .024, D_COP, n=8)
            m.cyl(x + .014, .288, -.078, .0055, .018, D_NIK, n=8)
            m.lathe(x, .2, -.078, [(.0458, 0), (.0458, .012)], D_COP, n=18)
        m.tube([(-.13, .235, -.036), (-.13, .235, -.118), (.13, .235, -.118), (.13, .235, -.036)], .006, D_BRS, n=6)
        m.tube(curve([(-.048, .3, -.078), (-.02, .33, -.08), (.02, .33, -.08), (.048, .308, -.078)], 3), .004, CORD, n=5)
        m.tube(curve([(.076, .3, -.078), (.13, .31, -.07), (.165, .24, -.034), (.13, .1, -.03), (.06, .01, -.024), (.05, -.06, -.02)], 3), .004, CORD, n=5)
        m.tube(curve([(-.076, .3, -.078), (-.13, .31, -.07), (-.165, .24, -.034), (-.13, .1, -.03), (-.06, .01, -.024), (-.05, -.06, -.02)], 3), .004, M("b8402e", .8), n=5)
        slab(m, D_BRD, rect(0, -.078, .15, .09, .012), .01, -.02, bev=.003)
        slab(m, D_BAK, [(-.13, -.44), (.13, -.44), (.105, -.17), (-.105, -.17)], .012, -.022, bev=.004)
    bk = lambda y: put(a, z0, 0, y / cos(a), -.018)[2]
    for x in (0, .26):  # two china door pulls
        bail(m, x, bk(-.095), bk(.095), D_BRS)
        m.lathe(x, -.066, 0, [(.012, 0), (.0175, .006), (.0165, .02), (.0185, .05), (.0195, .066), (.0185, .082), (.0165, .112), (.0175, .126), (.012, .132)], PORCELAIN, n=14)
        for y in (-.071, .062):
            m.cyl(x, y, 0, .0185, .009, D_BRS, n=14, bev=.002)
        for y in (-.022, .016):
            m.lathe(x, y, 0, [(.0196, 0), (.0196, .005)], D_TEAL, n=14)
    # the hammer
    px, py, pz = .075, -.036, .042
    h = g.part("hammer", put(a, z0, px, py, pz), dict(kind="swing", axis=way(a, (0, 0, 1)), angle=.09, time=.12, also=dict(kind="tick", axis=way(a, (0, 0, 1)), angle=.02, time=.14)))
    with h.at(rx=a):
        h.cyl(0, 0, -.022, .009, .034, D_NIK, n=10, axis="z", bev=.002)
        h.beam((.008, 0, .0), (-.135, .0, -.012), .013, .012, D_NIK, bev=.002)
        q = curve([(0, 0, .002), (.07, .012, .008), (.122, .06, .012), (.121, .125, .014), (.117, .158, .014)], 5)
        h.tube(q, .007, D_NIK, n=8, r2=.0055)
        with aim(h, (.114, .1705 - .03, .014), (.114, .1705 + .03, .014)):
            h.lathe(0, 0, 0, [(.008, .0), (.022, .008), (.03, .02), (.0315, .031), (.028, .044), (.018, .055), (.007, .06)], D_NIK, n=16)
    # the button gives a little, the flap of the letter plate lifts
    b = g.part("button", put(a, z0, 0, -.25, .026), dict(kind="slide", by=[round(v, 4) for v in Vector(way(a, (0, 0, -1))) * .012], back=.25))
    with b.at(rx=a):
        b.lathe(0, 0, 0, [(.0485, 0), (.0485, .008), (.045, .02), (.036, .031), (.022, .038), (0, .041)], D_AMB, n=22, axis="z")
    f = g.part("flap", put(a, z0, 0, -.362, .024), dict(kind="open", axis="x", angle=-.95, when="fire"))
    with f.at(rx=a):
        f.prism(rect(0, -.0155, .196, .033, .006), .007, D_BRD, z=.002, bev=.002)
        f.cyl(-.098, .001, .003, .0045, .196, D_BRS, n=8, axis="x")
        f.cyl(0, -.017, .006, .009, .005, D_BRS, n=10, axis="z", bev=.002)


# ---------------------------------------------------------------- Rush Hour
R_YEL = M("ffc01c", .32, .05, edge="ffe69a", vary=.04, ao=.45)
R_BLK = M("26292e", .34, .15, edge="7a828a", vary=.04, ao=.45)
R_RED = M("cf2f22", .28, .1, edge="ff9a86", vary=.04, ao=.6)
R_NIK = M("ccd2d5", .26, .5, edge="ffffff", ao=.8)
R_RUB = M("1d1f23", .8, 0, edge="55595f", wear=.2)
R_FAC = Mat("fff3d4", .3, glow=.32, wear=0, dirt=0, vary=.02)
R_TIK = M("ef8f76", .8, 0, edge="ffc9b0", ao=.5)


def clip(poly, n, d):
    """What is left of an outline where n . p <= d"""
    o = []
    for i in range(len(poly)):
        p, q = poly[i - 1], poly[i]
        a, b = n[0] * p[0] + n[1] * p[1] - d, n[0] * q[0] + n[1] * q[1] - d
        if (a <= 0) != (b <= 0):
            t = a / (a - b)
            o.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        if b <= 0:
            o.append(q)
    return o


def skin(m, cells, at, th, mat, soft=40):
    """A bent sheet: flat cells [(x, y)...] laid on the surface at(x, y) = z, th thick, closed all round"""
    vs, ix, fs, ed = [], {}, [], {}

    def v(p, k):
        q = (round(p[0], 4), round(p[1], 4), k)
        if q not in ix:
            ix[q] = len(vs)
            vs.append((p[0], p[1], at(*p) - (th if k else 0)))
        return ix[q]
    for c in cells:
        for k in (0, 1):
            f = []
            for p in c:
                i = v(p, k)
                if i not in f:
                    f.append(i)
            if len(f) < 3:
                continue
            fs.append(tuple(f if k == 0 else f[::-1]))
            if k == 0:
                for a, b in zip(f, f[1:] + f[:1]):
                    if (b, a) in ed:
                        del ed[(b, a)]
                    else:
                        ed[(a, b)] = 1
    low = {i: ix.get((q[0], q[1], 1)) for q, i in ix.items() if q[2] == 0}
    fs += [(a, low[a], low[b], b) for a, b in ed]
    m.faces(vs, fs, mat, soft)


@fused("scattergun+tramdoor", muzzle=[[.13 + x, -.045, .33 - .27 * abs(x)] for x in (-.1, .1, -.235, .235, -.37, .37)], L=dict(p=[.26, 0, 0], d=[.4, .1, .9]), s=1.15, junk=[[.5, .2, .06], [-.24, .2, .06], [.13, -.27, .32]], mag=[.13, .13, .03], off=[.02, .12, -.12],
       flash=dict(kind="fan", col="#ffd070", size=.8), fx=[dict(kind="smoke", at=[.13, -.03, .34], when="fire", col="#d8d0c0", n=6), dict(kind="spark", at=[.36, -.04, .3], when="fire", col="#ffc850", n=5), dict(kind="spark", at=[-.1, -.04, .3], when="fire", col="#ffc850", n=5), dict(kind="glow", at=[.13, .28, .15], when="always", col="#ffe9b0", n=2)])
def rush_hour(g):
    m = g.body
    zz = lambda x, y: .205 - .2 * (abs(x) / .5) ** 1.35 + (.62 * (y + .02) ** 2 if y < -.02 else .5 * (y + .02) ** 2)
    leaf = [(.012, -.385), (.2, -.345), (.39, -.28), (.46, -.235), (.488, -.18), (.5, -.05), (.502, .1), (.49, .22), (.462, .288), (.41, .32), (.35, .322), (.29, .28), (.235, .205), (.18, .145), (.12, .118), (.012, .11)]
    m.at(CX, 0, 0)
    for s in (1, -1):
        n, w = (cos(math.radians(24)), sin(math.radians(24))), .078  # the slats lean outward from the bow
        for k in range(-3, 8):
            band = clip(clip(leaf, n, (k + 1) * w - .03), (-n[0], -n[1]), -(k * w - .03))
            if len(band) < 3:
                continue
            cells = []
            for j in range(-5, 5):
                c = clip(clip(band, (0, 1), (j + 1) * .08), (0, -1), -j * .08)
                if len(c) >= 3:
                    cells.append([(x * s, y) for x, y in (c if s > 0 else c[::-1])])
            skin(m, cells, zz, .02, R_YEL if k % 2 else R_BLK)
        m.tube([(x * s, y, zz(x, y) - .01) for x, y in line(leaf, 2)], .0125, R_NIK, n=6)
        # the bumper: a bent beam, its rubber buffer at the end
        q = [(x * s, -.045, zz(x, -.045) + .022) for x in (.0, .08, .17, .26, .35, .44, .485)]
        strap(m, q, .072, .034, R_RED, side=Y, k=8, sq=.5)
        for x in (.17, .3):
            z = zz(x, -.045) + .04
            screw(m, (x * s, -.045, z - .001), (.45 * x * s * 2.2, 0, 1), .0085, R_NIK)
        # behind: a flat stay across the paddle, and one up its long side
        strap(m, [(x * s, -.045, zz(x, -.045) - .026) for x in (.02, .1, .2, .3, .4, .47)], .034, .014, R_NIK, side=Y, k=6)
        strap(m, [(x * s, y, zz(x, y) - .026) for x, y in ((.33, -.25), (.345, -.12), (.36, .0), (.375, .12), (.385, .25))], .026, .012, R_NIK, side=X, k=6)
        screw(m, (.354 * s, -.045, zz(.354, -.045) - .032), (0, 0, -1), .014, R_RED, h=.006)
    # the post between the paddles, a shoe at its foot
    m.tube(curve([(0, -.375, .292), (0, -.2, .238), (0, -.03, .222), (0, .145, .19)], 3), .02, R_NIK, n=12)
    m.ball(0, -.383, .294, .03, R_RED, sub=2, s=(1, .8, 1))
    m.lathe(0, -.083, .236, [(.026, 0), (.031, .004), (.031, .072), (.026, .076)], R_RED, n=16)
    m.lathe(0, .112, .19, [(.024, 0), (.034, .004), (.03, .014), (.02, .024)], R_RED, n=16)
    # the station clock, lit, with a face on both sides
    cy, cz, tl = .272, .19, -.12
    with m.at(0, cy, cz, rx=tl):
        m.lathe(0, 0, -.036, [(.112, .012), (.116, 0), (.126, 0), (.135, .01), (.135, .062), (.126, .072), (.116, .072), (.112, .06)], R_BLK, n=30, axis="z", soft=32)
        m.cyl(0, 0, -.026, .114, .052, R_FAC, n=28, axis="z")
        ring(m, (0, 0, .0365), (0, 0, 1), .1205, .0035, R_NIK, n=28, k=4)
        for f in (1, -1):
            for i in range(12):
                a = 2 * PI * i / 12
                b = i % 3 == 0
                with m.at(.088 * sin(a), .088 * cos(a), f * .0265, rz=-a):
                    m.box(0, -.013 if b else -.006, 0, .013 if b else .007, .026 if b else .014, .003, R_BLK, bev=0)
        # the hands at the back stand at five to five
        for a, l, w in ((-2.5, .05, .014), (.52, .08, .01)):
            with m.at(0, 0, -.029, rz=a):
                m.box(0, -.014, 0, w, l + .014, .003, R_BLK, bev=0)
        m.cyl(0, 0, -.034, .011, .008, R_RED, n=12, axis="z")
        m.lathe(0, .132, 0, [(.03, 0), (.026, .008), (.012, .012), (.008, .022), (.011, .03), (.006, .038), (0, .04)], R_NIK, n=14)
    # six short barrels in the bumper, like the stops of an organ
    b = g.part("stops", (CX, -.045, .22), dict(kind="slide", by=[0, 0, -.045], back=.22))
    for x in (-.37, -.235, -.1, .1, .235, .37):
        z = zz(x, -.045) + .02 - .22
        a = x * 1.35
        r = .031 - .012 * abs(x)
        L = .125 - .05 * abs(x)
        with m.at(x + .036 * sin(a), -.045, zz(x, -.045) + .036, ry=a):
            m.lathe(0, 0, -.012, [(r + .016, 0), (r + .016, .012), (r + .01, .018)], R_BLK, n=16, axis="z", soft=30)
        with b.at(x, 0, z, ry=a):
            b.lathe(0, 0, -.02, [(r, .02), (r, L * .7), (r * 1.14, L * .87), (r * 1.54, L), (r * 1.54, L + .007), (r * 1.38, L + .005), (r * .92, L * .84), (r * .72, L * .55), (r * .7, L * .3)], R_NIK, n=15, axis="z", soft=36)
            b.cyl(0, 0, L * .3 + .014, r * .72, .002, HOLE, n=9, axis="z")
    # rubber buffers on red plungers at the two ends
    f = g.part("buffers", (CX, -.045, .1), dict(kind="slide", by=[0, 0, -.03], back=.3))
    for s in (1, -1):
        z = zz(.462, -.045) + .03 - .1
        with m.at(s * .462, -.045, zz(.462, -.045) + .02, ry=s * .3):
            m.lathe(0, 0, 0, [(.036, 0), (.036, .024), (.03, .03)], R_NIK, n=16, axis="z")
        with f.at(s * .462, 0, z - .01, ry=s * .3):
            f.cyl(0, 0, 0, .021, .055, R_NIK, n=12, axis="z")
            f.lathe(0, 0, .05, [(.03, 0), (.055, .004), (.06, .012), (.059, .022), (.046, .036), (0, .044)], R_RUB, n=18, axis="z")
            f.lathe(0, 0, .046, [(.028, 0), (.057, .003), (.058, .008)], R_RED, n=20, axis="z")
    # the hands of the clock jump on with every shove
    h = g.part("minute", (CX, cy + .031 * sin(-tl), cz + .031 * cos(tl)), dict(kind="step", axis=way(tl, (0, 0, -1)), angle=PI / 6, time=.18))
    with h.at(rx=tl):
        h.prism([(-.006, -.022), (.006, -.022), (.0045, .092), (-.0045, .092)], .004, R_BLK, bev=0)
        h.cyl(0, 0, -.002, .0115, .008, R_RED, n=14, axis="z", bev=.002)
    with m.at(0, cy, cz, rx=tl):
        with m.at(0, 0, .0285, rz=-.95):
            m.prism([(-.008, -.018), (.008, -.018), (.0055, .06), (-.0055, .06)], .003, R_BLK, bev=0)
    # what the arms push: two rubber grips on nickel bails, and between them the roll of tickets
    m.stack.pop()
    for x in (0, .26):
        bail(m, x, zz(.13, -.095) - .02, zz(.13, .06) - .02, R_NIK, y=.095)
        m.lathe(x, -.062, 0, [(.013, 0), (.019, .003)] + [(.0185 - .003 * (i % 2), .013 + i * .016) for i in range(7)] + [(.019, .119), (.013, .122)], R_RUB, n=11, soft=30)
    ty, tz = -.17, .15
    for x in (.075, .185):
        m.prism([(-.016, -.014), (.03, -.022), (.04, .0), (.03, .022), (-.016, .014)], .007, R_RED, x=x, y=ty, z=tz, axis="x", bev=.002)
    m.cyl(.068, ty, tz, .008, .124, R_NIK, n=10, axis="x")
    t = g.part("tickets", (.13, ty, tz), dict(kind="step", axis="x", angle=.9, time=.3))
    t.lathe(-.034, 0, 0, [(.02, 0), (.047, 0), (.047, .068), (.02, .068)], R_TIK, n=16, axis="x", soft=30)
    for s in (1, -1):
        with t.at(s * .034, 0, 0, rz=-s * PI / 2):
            t.lathe(0, 0, 0, [(.056, 0), (.056, .004), (.05, .006), (0, .008)], R_RED, n=14, soft=30)
            for i in range(3):
                t.cyl(.034 * cos(i * 2.094), .0055, .034 * sin(i * 2.094), .009, .0015, R_NIK, n=6)
    # a strip of them torn off across the holes
    q = curve([(CX, ty - .01, tz - .0465), (CX, ty - .05, tz - .05), (CX, ty - .09, tz - .042), (CX, ty - .125, tz - .052)], 3)
    strap(m, q, .062, .0025, R_TIK, side=X, k=4, sq=1)
    for i in (2, 5, 8):
        for x in (-.0165, -.0055, .0055, .0165):
            m.box(CX + x, q[i][1], q[i][2] - .0014, .0055, .005, .002, R_BLK, bev=0)


# ---------------------------------------------------------------- Double Tram Door
T_CRM = M("f3e6c4", .28, 0, edge="fffaf0", vary=.03, ao=.55)
T_GRN = M("23694a", .22, .05, edge="86cfa6", vary=.05, ao=.4)
T_BRS = M("ecb04a", .27, .45, edge="fff0bc", ao=.8)
T_RUB = M("202226", .85, 0, edge="585c60", wear=.2)
T_GLS = Mat("8fc4cf", .08, .15, glow=.12, wear=0, dirt=0, vary=.05, scale=4)
T_GLW = Mat("d8f0ee", .08, .1, glow=.25, wear=0, dirt=0, vary=.02)
T_STL = M("b9c2c6", .3, .5, edge="ffffff")
T_LAM = Mat("ff3a1c", .2, glow=.6, wear=0, dirt=0, vary=.02)
T_LTH = M("6a3524", .7, 0, vary=.12)


def leafed(x0, x1, y0, y1, n=9, foot=.03):
    """One tall leaf: straight sides, a full round top, soft corners at the foot"""
    r, c = (x1 - x0) / 2, (x0 + x1) / 2
    o = [(x0 + foot * .3, y0 + foot * .3), (x0 + foot, y0), (x1 - foot, y0), (x1 - foot * .3, y0 + foot * .3), (x1, y0 + foot)]
    return o + [(c + r * cos(PI * i / n), y1 - r + r * sin(PI * i / n)) for i in range(n + 1)] + [(x0, y0 + foot)]


@fused("tramdoor+tramdoor", muzzle=[.13, .05, .4], L=dict(p=[.26, 0, 0], d=[.4, .1, .9]), s=1.2, junk=[[.13, .52, -.05], [-.13, -.3, .27], [.39, -.3, .27]], mag=[.2, .25, -.02], off=[.1, .1, -.12],
       flash=dict(kind="ring", col="#fff0c0", size=.7), fx=[dict(kind="steam", at=[.13, -.12, .1], when="fire", col="#e8f0f0", n=7), dict(kind="glow", at=[.13, .4, .12], when="always", col="#ff5a30", n=2), dict(kind="spark", at=[.13, .1, .42], when="fire", col="#ffe6a0", n=4)])
def double_door(g):
    a, z0, open_ = -.34, .2, .32
    m = g.body
    Y0, T = -.5, .53
    with lean(m, a, z0):
        # the post both leaves hang on, with a lamp on its head
        m.cyl(0, Y0 + .02, 0, .02, T - Y0 - .13, T_BRS, n=14)
        for y in (-.44, -.2, .06, .3):
            m.lathe(0, y, 0, [(.02, 0), (.027, .003), (.027, .05), (.02, .053)], T_BRS, n=14, soft=30)
        m.lathe(0, .405, 0, [(.02, 0), (.03, .008), (.046, .02), (.05, .03), (.046, .038)], T_BRS, n=18)
        m.lathe(0, .442, 0, [(.042, 0), (.044, .02), (.036, .046), (.02, .062), (0, .068)], T_LAM, n=16)
        for k in range(3):
            t = k * 2.094
            m.tube([(.048 * sin(t), .438, .048 * cos(t)), (.05 * sin(t), .47, .05 * cos(t)), (.03 * sin(t), .508, .03 * cos(t)), (0, .522, 0)], .0042, T_BRS, n=5)
        m.ball(0, .523, 0, .009, T_BRS, sub=1)
        # the step: half a round of ribbed plate in a brass nosing
        R = .235
        half = [(R * cos(t), R * .82 * sin(t)) for t in [PI * i / 14 for i in range(15)]]
        m.prism([(x, z - .035) for x, z in half], .02, T_GRN, y=Y0 - .012, axis="y", bev=.003)
        strap(m, [(x, Y0 - .002, z - .035) for x, z in half], .034, .012, T_BRS, side=Y, k=6)
        for i in range(5):
            z = .012 + i * .03
            w = R * math.sqrt(max(0, 1 - ((z + .035) / (R * .82)) ** 2)) - .022
            m.box(0, Y0 + .0075, z, 2 * w, .005, .012, T_STL, bev=.0015)
        m.box(0, Y0 - .012, -.05, .43, .045, .02, T_BRS, bev=.004)
        # the frame behind that the arms push
        for y in (-.1, .1):
            strap(m, [(-.165, y, -.075), (-.13, y, -.078), (-.05, y, -.04), (0, y, -.026), (.05, y, -.04), (.13, y, -.078), (.165, y, -.075)], .036, .012, T_BRS, side=Y, k=6)
        # the engine that works the leaves: a brass air cylinder on the back of the post
        m.lathe(0, .17, -.062, [(.0, 0), (.026, 0), (.036, .006), (.036, .02), (.031, .024), (.031, .13), (.036, .134), (.036, .148), (.026, .156), (.012, .16), (0, .168)], T_STL, n=18, soft=34)
        for y in (.2, .29):
            m.box(0, y, -.03, .03, .024, .04, T_BRS, bev=.003)
        m.tube(curve([(.03, .315, -.062), (.06, .325, -.062), (.07, .29, -.06), (.066, .2, -.055), (.05, .12, -.05)], 3), .0055, M("cf7044", .35, .5, edge="ffc09a"), n=6)
        m.cyl(0, .335, -.075, .006, .03, T_BRS, n=8)
        with m.at(0, .255, -.093):
            m.cyl(0, 0, -.008, .02, .012, T_BRS, n=16, axis="z", bev=.002)
            m.cyl(0, 0, -.0095, .0165, .002, T_CRM, n=14, axis="z")
            m.box(.003, -.002, -.0105, .017, .003, .0015, T_LAM, bev=0, rz=.7)
    bk = lambda y: put(a, z0, 0, y, -.082)[2]
    for x in (0, .26):
        bail(m, x, bk(-.095), bk(.095), T_BRS)
        m.lathe(x, -.064, 0, [(.012, 0), (.018, .002), (.018, .01), (.0165, .012), (.0165, .114), (.018, .116), (.018, .124), (.012, .126)], T_LTH, n=12, soft=30)
        m.tube([(x + .0172 * cos(i * .9), -.05 + i * .0036, .0172 * sin(i * .9)) for i in range(28)], .002, T_CRM, n=4)
    # crosshead under the cylinder
    c = g.part("piston", put(a, z0, 0, .17, -.062), dict(kind="slide", by=[round(v * -.045, 4) for v in way(a, (0, 1, 0))], back=.4))
    with c.at(rx=a):
        c.cyl(0, -.05, 0, .009, .06, T_STL, n=10)
        c.prism([(-.045, -.062), (.045, -.062), (.03, -.04), (-.03, -.04)], .018, T_BRS, bev=.003)
        for s in (1, -1):
            c.cyl(s * .036, -.055, -.014, .006, .028, T_STL, n=8, axis="z")
    # the two leaves, each with half of the number
    ax = way(a, (0, 1, 0))
    for s in (1, -1):
        d = g.part("left" if s > 0 else "right", put(a, z0, 0, 0, 0), dict(kind="swing", axis=[-s * q for q in ax], angle=1.02, time=.45))
        fl = (lambda P: P) if s > 0 else (lambda P: [(-x, y) for x, y in P[::-1]])
        lx = lambda x, y: x0 + (x - x0) * (.93 + .3 * y)  # wider at the shoulder than at the foot
        way_ = lambda P: fl([(lx(x, y), y) for x, y in P])
        x0, x1 = .031, .335
        cx = (x0 + x1) / 2
        dip = lambda x: -.035 + .15 * max(0, (x - x0) / (x1 - x0)) ** 1.5
        with d.at(rx=a):
            with d.at(ry=-s * open_):
                slab(d, T_GRN.but(ao=.15), way_(leafed(x0, x1, Y0 + .03, T, n=14)), .03, bev=.004)
                # cream above, its lower edge dipping to the middle
                rim = leafed(x0 + .012, x1 - .012, Y0, T - .012, n=14)
                up = [(x, y) for x, y in rim if y > .2]
                low = [(x0 + .012 + (x1 - x0 - .024) * i / 7, dip(x0 + .012 + (x1 - x0 - .024) * i / 7)) for i in range(8)]
                slab(d, T_CRM, way_(low + up), .04, bev=.003)
                strap(d, [(s * lx(x, y), y - .004, 0) for x, y in low], .046, .015, T_BRS, side=Z, k=6)
                # the window in its brass frame, light sliding down the glass
                W = leafed(x0 + .05, x1 - .05, .135, T - .05, n=12, foot=.02)
                slab(d, T_BRS, way_(W), .052, 0, [way_(leafed(x0 + .068, x1 - .068, .153, T - .068, n=12, foot=.012))], bev=.003)
                slab(d, T_GLS, way_(leafed(x0 + .062, x1 - .062, .147, T - .062, n=12, foot=.012)), .043, bev=0)
                for q in ((.115, .165, .17, .33), (.185, .165, .2, .33)):
                    d.prism(way_([(q[0], q[1]), (q[2] - .02, q[1]), (q[2] + .055, q[3] + .03), (q[0] + .075, q[3] + .03)]), .0442, T_GLW, bev=0)
                d.box(s * lx(cx, .34), .335, 0, x1 - x0 - .125, .012, .05, T_BRS, bev=.002)
                # half a number plate
                r, py = .118, -.2
                D = [(x0, py - r)] + [(x0 + .001 + r * cos(t), py + r * sin(t)) for t in [-PI / 2 + PI * i / 14 for i in range(1, 14)]] + [(x0, py + r)]
                slab(d, T_BRS, fl(D), .042, bev=.003)
                D = [(x0 + .004, py - r + .014)] + [(x0 + .001 + (r - .013) * cos(t), py + (r - .013) * sin(t)) for t in [-PI / 2 + PI * i / 12 for i in range(1, 12)]] + [(x0 + .004, py + r - .014)]
                slab(d, T_CRM.but(ao=.2), fl(D), .047, bev=0)
                for f in (1, -1):  # 1 and 2, read from the front and from behind
                    with d.at(s * (x0 + .041), py, f * .0235, ry=0 if f > 0 else PI):
                        if s * f < 0:
                            d.prism([(-.006, -.058), (.012, -.058), (.012, .058), (-.004, .058), (-.026, .036), (-.026, .02), (-.006, .034)], .004, T_RUB, bev=0)
                        else:
                            q = [(-.026, .024), (-.022, .044), (-.004, .053), (.015, .046), (.021, .028), (.014, .006), (-.006, -.018), (-.025, -.046)]
                            band(d, line(q, 2), .0165, .004, T_RUB)
                            d.box(0, -.058, 0, .056, .0165, .004, T_RUB, bev=0)
                # kick plate, and the rubber lip along the far edge
                slab(d, T_BRS, way_([(x0 + .012, Y0 + .042), (x1 - .02, Y0 + .042), (x1 - .02, Y0 + .115), (x0 + .012, Y0 + .115)]), .038, bev=.003)
                for x in (x0 + .03, x1 - .038):
                    for f in (1, -1):
                        screw(d, (s * lx(x, Y0 + .078), Y0 + .078, f * .0195), (0, 0, f), .007, T_STL)
                r = (x1 - x0) / 2
                lip = [(x1 + .004, y) for y in (Y0 + .05, -.3, -.1, .1, .25, T - r)] + [(cx + (r + .004) * cos(math.radians(t)), T - r + (r + .004) * sin(math.radians(t))) for t in (14, 28, 42, 56, 68, 78)]
                strap(d, [(s * lx(x, y), y, 0) for x, y in lip], lambda t: .034, lambda t: .03 if t < .8 else .03 - .02 * (t - .8) / .2, T_RUB, side=Z, k=8)
                # a grab rail behind
                d.tube(curve([(s * .262, -.31, -.015), (s * .262, -.31, -.045), (s * .263, -.285, -.055), (s * .278, -.09, -.055), (s * .28, -.065, -.045), (s * .28, -.065, -.015)], 2), .008, T_BRS, n=7)


def band(m, P, w, th, mat):
    """A flat stroke of even width along points in the face"""
    P = [Vector(p) for p in P]
    L, R = [], []
    for i, p in enumerate(P):
        t = (P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        n = Vector((-t.y, t.x)) * w / 2
        L.append(tuple(p + n))
        R.append(tuple(p - n))
    for i in range(len(P) - 1):
        m.prism([R[i], R[i + 1], L[i + 1], L[i]], th, mat, bev=0)


# ---------------------------------------------------------------- Bouncer
B_LTH = M("7a1a30", .4, 0, edge="d0566a", vary=.07, scale=8, ao=1.)
B_DRK = M("3a0d18", .5, 0, edge="7a3040", ao=.5)
B_BRS = M("f0b64c", .25, .45, edge="fff2c2", vary=.03, ao=.8)
B_VEL = M("0c6b4f", .75, 0, edge="3fbf94", vary=.1, scale=40, ao=.7)
B_SAT = M("191a20", .28, .1, edge="5a5e6c", ao=.6)
B_LIN = M("cfa35c", .7, 0, vary=.05, edge="ecd09a", ao=.4)
B_GLS = Mat("ff7e34", .12, glow=.36, wear=0, dirt=0, vary=.12, scale=7)
B_GLH = Mat("ffd090", .12, glow=.6, wear=0, dirt=0, vary=.02)


def torso(d=0.):
    """Broad shoulders, a waist and a foot: half of the outline from the middle of the foot up to the neck, d further in"""
    return [(.0, -.5 + d), (.165 - d, -.5 + d), (.185 - d, -.48 + d), (.186 - d, -.4), (.19 - d, -.28), (.212 - d, -.14), (.25 - d, .0), (.284 - d, .12), (.303 - d, .22), (.3 - d, .285 - d * .3), (.27 - d * .8, .335 - d * .8), (.21 - d * .3, .366 - d), (.13, .388 - d), (.06, .402 - d), (0, .402 - d)]


def tufted(m, half, mat, z, puff, px, py, y0, nx=6, ny=6, eye=(0, 9, 0)):
    """Buttoned leather laid over an outline: a cushion in every diamond, a pleat between them. half: its right half as (x, y) going up"""
    P = line(half, 4)

    def w(y):
        for a, b in zip(P, P[1:]):
            if a[1] <= y <= b[1] and b[1] > a[1]:
                return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
        return 0
    lo, hi = half[0][1], half[-1][1]
    rows = [lo] + [y0 + py / ny * i for i in range(-90, 91) if lo + .008 < y0 + py / ny * i < hi - .008] + [hi]
    wide = max(p[0] for p in half)
    cols = [px / nx * i for i in range(-int(wide / px * nx) - 1, int(wide / px * nx) + 2)]
    near = lambda x, y: min(max(0, math.hypot(x - eye[0], y - eye[1]) - eye[2]), min(math.hypot(abs(x) - q[0], y - q[1]) for q in P), abs(w(y) - abs(x)) if w(y) else 1)
    vs, fs = [], []
    for y in rows:
        ww = max(w(y), max((p[0] for p in P if abs(p[1] - y) < 1e-3), default=0))
        for x in cols:
            q = max(-ww, min(ww, x))
            a, b = q / px + (y - y0) / py, q / px - (y - y0) / py
            u, v = abs(sin(PI * a)), abs(sin(PI * b))
            h = min(1, (u * v) ** .42) * .78 + .22 * min(1, (u * u + v * v))
            e = min(1, near(q, y) / .05)
            e = 0 if abs(abs(q) - ww) < 1e-6 or y in (lo, hi) else math.sqrt(max(0, 1 - (1 - e) ** 2))
            vs.append((q, y, z + puff * (.18 + .82 * h) * e))
    n = len(cols)
    for i in range(len(rows) - 1):
        for j in range(n - 1):
            a = i * n + j
            A, B, C, D = a, a + 1, a + n + 1, a + n
            t = [(A, B, C), (A, C, D)] if (vs[A][2] + vs[C][2]) < (vs[B][2] + vs[D][2]) else [(A, B, D), (B, C, D)]
            for f in t:
                p, q, r = (Vector(vs[k][:2]) for k in f)
                if abs((q - p).cross(r - p)) > 1e-6:
                    fs.append(f)
    m.faces(vs, fs, mat, soft=75)
    return w, near


@fused("tramdoor+whip", muzzle=[.13, .02, .4], L=dict(p=[.26, 0, 0], d=[.4, .1, .9]), s=1.18, junk=[[.13, -.33, .34], [-.04, .28, .1], [.3, .28, .1]], mag=[.13, .22, .0], off=[.05, .05, -.12],
       flash=dict(kind="ring", col="#ffd9a0", size=.6), fx=[dict(kind="glow", at=[.13, .36, .12], when="always", col="#ffb060", n=3), dict(kind="spark", at=[.44, .1, .26], when="fire", col="#ffe0a0", n=3), dict(kind="spark", at=[-.18, .1, .26], when="fire", col="#ffe0a0", n=3)])
def bouncer(g):
    a, z0 = -.32, .175
    m = g.body
    H = torso()
    full = line(H, 2)
    full = full + [(-x, y) for x, y in full[::-1][1:-1]]
    hy = .36
    px, py, y0 = .15, .172, -.065
    with lean(m, a, z0):
        slab(m, B_DRK, full, .042, 0, bev=.007)
        w, near = tufted(m, [(0, -.445), (.163, -.445)] + torso(.024)[4:], B_LTH, .019, .052, px, py, y0, eye=(0, hy, .134))
        # brass buttons where the pleats cross
        for i in range(-6, 7):
            for j in range(-6, 7):
                x, y = px * (i + j) / 2, y0 + py * (i - j) / 2
                if -.47 < y < .33 and abs(x) < w(y) - .03 and math.hypot(x, y - hy) > .16 and not (abs(x) < .11 and .13 < y < .25):
                    m.ball(x, y, .029, .0115, B_BRS, sub=1, s=(1, 1, .8))
        # a row of nails round the edge
        E = [Vector(p) for p in line([(x, y) for x, y in torso(.0125)], 5)]
        d, last = 0, E[0]
        for p, q in zip(E, E[1:]):
            d += (q - p).length
            if d > .036 and math.hypot(q.x, q.y - hy) > .15:
                d = 0
                for s in (1, -1):
                    with m.at(s * q.x, q.y, .02):
                        m.lathe(0, 0, 0, [(.0092, 0), (0, .0075)], B_BRS, n=6, axis="z", soft=85)
        # the porthole: a turned ring with eight nuts, lamp light behind the glass
        m.lathe(0, hy, -.032, [(.1, 0), (.128, 0), (.137, .008), (.137, .066), (.131, .076), (.108, .082), (.1, .078), (.097, .062)], B_BRS, n=30, axis="z", soft=34)
        m.cyl(0, hy, -.022, .1, .05, B_GLS, n=26, axis="z")
        for i in range(8):
            t = 2 * PI * (i + .5) / 8
            m.cyl(.119 * cos(t), hy + .119 * sin(t), .044, .0085, .011, B_DRK, n=6, axis="z", bev=.0015)
        m.prism([(-.052, hy - .076), (-.026, hy - .084), (.034, hy - .008), (.004, hy - .008)], .002, B_GLH, z=.029, bev=0)
        # a bow tie of black satin under it
        for s in (1, -1):
            loft(m, [(s * .012, .195, .082, .014, .018), (s * .05, .2, .088, .019, .036), (s * .092, .206, .082, .019, .052), (s * .118, .208, .076, .008, .05)], B_SAT, n=10, p=2.6, step=2)
            for k in (-.012, .012):
                m.tube(curve([(s * .022, .196 + k * .4, .104), (s * .055, .2 + k, .109), (s * .09, .204 + k * 1.6, .1)], 3), .0022, B_DRK, n=4)
        m.lathe(0, .172, .086, [(.012, 0), (.02, .008), (.022, .024), (.02, .04), (.012, .048)], B_SAT, n=12)
        # brass at the foot
        slab(m, B_BRS, [(-.18, -.497), (.18, -.497), (.181, -.425), (-.181, -.425)], .062, .004, bev=.005)
        for x in (-.15, -.05, .05, .15):
            screw(m, (x, -.461, .0355), (0, 0, 1), .008, B_DRK)
        # behind: a satin lining held by nails, a bar across the shoulders for the posts and one at the foot
        L = [(x * .84, y * .84 - .02) for x, y in torso(.02)]
        L = L + [(-x, y) for x, y in L[::-1][1:-1]]
        slab(m, B_LIN, L, .01, -.024, bev=.003)
        for y, k in ((.135, .345), (-.445, .345)):
            strap(m, [(x, y, -.034) for x in (-k, -.17, 0, .17, k)], .034, .014, B_BRS, side=Y, k=6)
        for s in (1, -1):
            for y in (.135, -.445):
                m.lathe(s * .345, y - .026, -.012, [(.02, 0), (.027, .004), (.027, .048), (.02, .052)], B_BRS, n=14, soft=30)
        with m.at(0, -.02, -.03, ry=PI):  # the tag from the cloakroom
            m.prism([(-.026, -.05), (.026, -.05), (.026, .02), (.012, .036), (-.012, .036), (-.026, .02)], .004, B_BRS, bev=.001)
            m.cyl(0, .022, -.0035, .006, .008, B_DRK, n=8, axis="z")
            band(m, [(-.012, -.006), (.012, -.006), (-.004, -.038)], .007, .0055, B_DRK)
    bk = lambda y: put(a, z0, 0, y, -.02)[2]
    for x in (0, .26):  # bars wound with green cord
        bail(m, x, bk(-.095), bk(.095), B_BRS)
        m.lathe(x, -.062, 0, [(.0155, 0), (.0165, .06), (.0155, .124)], B_VEL, n=10)
        m.tube([(x + .0165 * cos(i * .82), -.056 + i * .0040, .0165 * sin(i * .82)) for i in range(29)], .0042, B_VEL, n=4)
        for y in (-.07, .06):
            m.lathe(x, y, 0, [(.014, 0), (.021, .003), (.021, .008), (.014, .011)], B_BRS, n=12)
    # a lid like a tired eye: it opens when the shove goes out
    e = g.part("lid", put(a, z0, 0, hy, .033), dict(kind="open", axis=way(a, (0, 0, 1)), angle=1.5, when="fire"))
    with e.at(rx=a):
        r = .0965
        P = [(r * cos(t), r * sin(t)) for t in [math.radians(12 + 156 * i / 14) for i in range(15)]]
        e.prism(P, .008, B_BRS, z=.0, bev=.002)
        for k in (.5, .75):
            Q = [(r * k * cos(t), .012 + r * k * sin(t) * .98) for t in [math.radians(20 + 140 * i / 8) for i in range(9)]]
            e.tube([(x, y, .0045) for x, y in Q], .0026, B_DRK, n=4)
        e.beam((-.092, .0195, .003), (.092, .0195, .003), .012, .012, B_BRS, bev=.003)
        e.ball(-.02, .036, .01, .009, B_BRS, sub=1)
    # the two posts jab forward with the shove
    p = g.part("posts", put(a, z0, 0, 0, -.012), dict(kind="slide", by=[round(v * .05, 4) for v in way(a, (0, 0, 1))], back=.3))
    with p.at(rx=a):
        for s in (1, -1):
            p.lathe(s * .345, -.515, 0, [(0, 0), (.062, 0), (.066, .006), (.063, .014), (.045, .026), (.026, .034), (.018, .046), (.0165, .06)], B_BRS, n=18)
            p.cyl(s * .345, -.46, 0, .0155, .64, B_BRS, n=14)
            p.lathe(s * .345, .165, 0, [(.0155, 0), (.026, .006), (.026, .014), (.017, .02), (.017, .03), (.026, .036), (.02, .042)], B_BRS, n=12)
            p.ball(s * .345, .235, 0, .036, B_BRS, sub=2)
            ring(p, (s * .345, .178, .034), (1, 0, 0), .0125, .0035, B_BRS, n=8, k=4)
    # the velvet rope slung between them, bolsters on a chain
    y1, z1 = .16, .05
    r = g.part("rope", put(a, z0, 0, y1, .03), dict(kind="lag", axis="x", angle=.12, also=dict(kind="slide", by=[round(v * .05, 4) for v in way(a, (0, 0, 1))], back=.3)))
    with r.at(rx=a):
        def sag(t):
            x = -.335 + .67 * t
            return Vector((x, -.29 * (1 - (2 * t - 1) ** 2), .0 + .085 * sin(PI * t) ** .5))
        n = 5
        for i in range(n):
            t0, t1 = .07 + .86 * i / n, .07 + .86 * (i + 1) / n
            c = [sag(t0 + (t1 - t0) * q) for q in (.12, .22, .36, .5, .64, .78, .88)]
            wd = (.017, .025, .029, .0305, .029, .025, .017)
            sweep(r, [tuple(q) for q in c], oval(1, 1, 10), B_VEL, scale=lambda t: (wd[round(t * 6)],) * 2, soft=70)
            for q, k in ((.115, 1), (.885, -1)):
                b = sag(t0 + (t1 - t0) * q)
                b2 = sag(t0 + (t1 - t0) * (q + .05 * k))
                with aim(r, b - (b2 - b) * .6, b2):
                    r.lathe(0, 0, 0, [(.012, 0), (.021, .003), (.02, .017)], B_BRS, n=9)
            if i < n - 1:
                b = sag(t1)
                ring(r, b, (0, 0, 1) if i % 2 else (0, 1, .4), .0135, .0045, B_BRS, n=8, k=4)
        for t, s in ((.045, -1), (.955, 1)):
            b = sag(t)
            h = curve([(b.x - s * .02, b.y - .018, b.z), (b.x, b.y - .004, b.z), (s * .333, .012, .008), (s * .346, .022, .006), (s * .352, .008, .006), (s * .345, -.004, .006)], 2)
            r.tube(h, .006, B_BRS, n=6, r2=.004)
    # what flies out: a bolster of rope with its link, and the snap hook
    k = g.loose("x_link")
    k.lathe(0, 0, -.052, [(.018, 0), (.029, .016), (.032, .045), (.029, .074), (.018, .09)], B_VEL, n=10, axis="z")
    for z in (-.062, .03):
        k.lathe(0, 0, z, [(.014, 0), (.0235, .003), (.0235, .017), (.014, .02)], B_BRS, n=10, axis="z", soft=30)
    k.tube([(-.02, 0, .056), (-.013, 0, .046), (.013, 0, .046), (.02, 0, .056), (.02, 0, .076), (.013, 0, .088), (-.013, 0, .088), (-.02, 0, .076)], .0085, B_BRS, n=5, closed=True)
    k = g.loose("x_hook")
    k.lathe(0, 0, -.1, [(.018, 0), (.032, .012), (.034, .03), (.02, .046)], B_VEL, n=10, axis="z")
    k.lathe(0, 0, -.058, [(.02, 0), (.036, .004), (.04, .018), (.036, .034), (.024, .042), (.02, .06), (.026, .064), (.018, .072)], B_BRS, n=12, axis="z")
    k.tube(curve([(0, 0, .0), (-.004, 0, .05), (.012, 0, .105), (.065, 0, .138), (.12, 0, .115), (.14, 0, .06), (.118, 0, .012), (.085, 0, .002)], 2), .023, B_BRS, n=7, r2=.012)
    k.rod((.012, 0, .02), (.088, 0, .008), .009, B_VEL, 6)


# ---------------------------------------------------------------- Revolving Door
V_BRZ = M("93704a", .27, .55, edge="ffd9a0", vary=.05, ao=.6)
V_GLD = M("e8b45c", .26, .45, edge="fff0c0", vary=.03, ao=.8)
V_GLS = Mat("a6e0c0", .08, .1, glow=.16, wear=0, dirt=0, vary=.05, scale=5)
V_GLH = Mat("e6fbf0", .08, .1, glow=.35, wear=0, dirt=0, vary=.02)
V_STL = M("c3ccd0", .24, .5, edge="ffffff", vary=.04, ao=.5)
V_DRK = M("3b2a22", .5, .2, edge="8a6a50")
V_RED = M("d2452a", .3, .05, edge="ff9c80")


def arc(m, sec, a0, a1, n, mat, soft=35):
    """A cross section [(r, y)...] carried round the upright post from a0 to a1 degrees. 0 is ahead, 90 to the holder's left. A full turn closes"""
    full = abs(a1 - a0) >= 359.9
    k, N = len(sec), n if full else n + 1
    vs, fs = [], []
    for i in range(N):
        t = math.radians(a0 + (a1 - a0) * i / n)
        vs += [(r * sin(t), y, r * cos(t)) for r, y in sec]
    for i in range(n):
        for j in range(k):
            a, b, q = i * k, (i + 1) % N * k, (j + 1) % k
            fs.append((a + j, a + q, b + q, b + j))
    if not full:
        fs += [tuple(range(k)), tuple(range((N - 1) * k, N * k))]
    solid(m, vs, fs, mat, soft)


def bar(r0, r1, y0, y1, b=0.):
    """A cross section for arc: from r0 to r1 and y0 to y1, corners cut by b on the outside"""
    return [(r0, y0), (r1 - b, y0), (r1, y0 + b), (r1, y1 - b), (r1 - b, y1), (r0, y1)] if b else [(r0, y0), (r1, y0), (r1, y1), (r0, y1)]


@fused("sawcaster+tramdoor", muzzle=[.13, .0, .58], L=dict(p=[.26, 0, 0], d=[.4, .1, .9]), s=1.18, junk=[[.4, -.2, .36], [-.14, -.2, .36], [.13, .16, .02]], mag=[.13, .3, .06], off=[.1, .1, -.1],
       flash=dict(kind="spit", col="#ffd890", size=.6), fx=[dict(kind="spark", at=[.13, -.02, .55], when="fire", col="#ffd070", n=9), dict(kind="spark", at=[.13, .1, .5], when="hot", col="#ffd070", n=3), dict(kind="glow", at=[.13, .1, .45], when="always", col="#a8f0cc", n=1)])
def revolving_door(g):
    a, z0, R = -.24, .315, .235
    m = g.body
    Y0, Y1 = -.41, .3
    with lean(m, a, z0):
        # a stepped plinth, the round floor, a mat at the way in
        arc(m, [(R - .01, Y0 - .04), (R + .044, Y0 - .04), (R + .05, Y0 - .034), (R + .05, Y0 - .014), (R + .03, Y0 - .01), (R + .03, Y0 + .012), (R + .012, Y0 + .016), (R + .012, Y0 + .036), (R - .01, Y0 + .036)], 0, 360, 30, V_BRZ)
        arc(m, [(.0, Y0 - .034), (R - .006, Y0 - .034), (R - .006, Y0 + .004), (0, Y0 + .004)], 0, 360, 24, V_DRK)
        arc(m, bar(R + .0495, R + .0535, Y0 - .03, Y0 - .018), 0, 360, 30, V_GLD)
        m.prism([(R * .93 * sin(math.radians(t)), R * .93 * cos(math.radians(t))) for t in range(30, -31, -10)] + [(-.1, .02), (.1, .02)], .008, V_RED, y=Y0 + .002, axis="y", bev=0)
        for x in (-.05, 0, .05):  # which way to go
            m.prism([(x - .012, .07), (x, .085), (x + .012, .07), (x + .012, .1), (x, .115), (x - .012, .1)], .002, V_GLD, y=Y0 + .01, axis="y", bev=0)
        # the ring at the top with a gold line round it
        arc(m, bar(R - .014, R + .018, Y1 - .004, Y1 + .034, .006), 0, 360, 30, V_BRZ)
        arc(m, bar(R + .016, R + .021, Y1 + .008, Y1 + .02), 0, 360, 30, V_GLD)
        # curved glass on both sides of the way in, ribs that end in stepped heads
        for s in (1, -1):
            arc(m, bar(R - .005, R + .001, Y0 + .02, Y1), s * 35, s * 106, 8, V_GLS)
            for t in (46, 69, 94):
                arc(m, bar(R - .002, R + .0025, Y0 + .1, Y1 - .13), s * t - 2.2, s * t + 1.2, 1, V_GLH)
            for t in (35, 58.6, 82.3, 106):
                w = 3.1 if t in (35, 106) else 2.1
                arc(m, bar(R - .014, R + .016, Y0 + .02, Y1, .004), s * t - w, s * t + w, 1, V_BRZ)
                arc(m, bar(R + .012, R + .024, Y1 - .085, Y1 - .004, .003), s * t - w * .8, s * t + w * .8, 1, V_GLD)
                arc(m, bar(R + .012, R + .02, Y1 - .125, Y1 - .085, .003), s * t - w * .45, s * t + w * .45, 1, V_GLD)
            for y in (Y0 + .15, Y1 - .15):
                arc(m, bar(R - .01, R + .01, y, y + .013, .002), s * 35, s * 106, 8, V_GLD)
        # rising sun over the way in
        arc(m, bar(R - .008, R + .006, Y1 - .125, Y1 - .11, .003), -33, 33, 7, V_GLD)
        arc(m, bar(R - .005, R, Y1 - .115, Y1), -33, 33, 7, V_GLS)
        for k in range(7):
            t = PI * (k + .5) / 7
            x0, y0, x1, y1 = .03 * cos(t), Y1 - .112 + .02 * sin(t), .128 * cos(t), Y1 - .112 + min(.112, .15 * sin(t))
            f = lambda x: math.sqrt(R * R - x * x) + .003
            m.beam((x0, y0, f(x0)), (x1, y1, f(x1)), .008, .008, V_GLD, bev=0)
        m.lathe(0, Y1 - .112, R - .004, [(.034, 0), (.034, .012), (.026, .018), (0, .02)], V_GLD, n=16, axis="z")
        # the open back: hoops and rods between the wings and the arms
        for y in (.165, -.075, -.25):
            arc(m, bar(R + .0, R + .016, y - .013, y + .013, .004), 106, 254, 12, V_BRZ)
        for k in range(7):
            t = math.radians(126 + 18 * k)
            m.rod(((R + .008) * sin(t), -.075, (R + .008) * cos(t)), ((R + .008) * sin(t), .165, (R + .008) * cos(t)), .0055, V_GLD, 6)
        # a counter for everyone who went in, on the upper hoop
        m.prism(rect(0, .118, .104, .06, .014), .05, V_BRZ, z=-R - .036, bev=.003)
        slab(m, V_GLD, rect(0, .118, .088, .044, .01), .006, -R - .063, [rect(0, .118, .068, .026)], bev=.0015)
    zb = -math.sqrt((R + .012) ** 2 - .13 ** 2)
    lo, hi = put(a, z0, 0, -.075, zb), put(a, z0, 0, .165, zb)
    for x in (0, .26):  # turned handles, bronze and green
        m.tube(curve([(x, lo[1], lo[2]), (x, lo[1] + .003, .03), (x, -.092, .006), (x, -.06, 0)], 3), .0095, V_BRZ, n=7)
        m.tube(curve([(x, .06, 0), (x, .092, .006), (x, hi[1] - .003, .03), (x, hi[1], hi[2])], 3), .0095, V_BRZ, n=7)
        m.lathe(x, -.066, 0, [(.012, 0), (.0195, .003), (.0195, .012), (.015, .017), (.0185, .066), (.015, .115), (.0195, .12), (.0195, .129), (.012, .132)], M("2f6b57", .3, 0, edge="8fd0b8"), n=11)
    # what turns: a saw as wide as the roof, three wings that hang from its arms, all on one post
    r = g.part("rotor", put(a, z0, 0, 0, 0), dict(kind="spin", axis=way(a, (0, 1, 0)), idle=.2, fire=3.5))
    with r.at(rx=a):
        r.cyl(0, Y0 + .004, 0, .02, Y1 - Y0 + .04, V_GLD, n=12)
        r.lathe(0, Y0 + .004, 0, [(.04, 0), (.04, .012), (.028, .018), (.028, .03), (.02, .034)], V_BRZ, n=14)
        ys, T, vs, fs = Y1 + .051, 40, [], []
        r0, r1, r2 = R - .026, R + .05, R + .08
        for k in range(T):  # hooked teeth
            t0, t1, t2 = (2 * PI * (k + q) / T for q in (0, .62, .8))
            for y in (ys + .004, ys - .004):
                vs += [(r0 * sin(t0), y, r0 * cos(t0)), (r1 * sin(t0), y, r1 * cos(t0)), (r2 * sin(t1), y, r2 * cos(t1)), (r1 * 1.01 * sin(t2), y, r1 * 1.01 * cos(t2))]
        for k in range(T):
            i, j = k * 8, (k + 1) % T * 8
            fs += [(i, i + 1, i + 2, i + 3, j + 1, j), (i + 4, j + 4, j + 5, i + 7, i + 6, i + 5), (i + 1, i + 5, i + 6, i + 2), (i + 2, i + 6, i + 7, i + 3), (i + 3, i + 7, j + 5, j + 1), (i, j, j + 4, i + 4)]
        solid(r, vs, fs, V_STL, 25)
        arc(r, bar(r0 - .004, r0 + .014, ys - .009, ys + .009, .003), 0, 360, 28, V_RED)
        # the stepped cap in the middle
        r.lathe(0, ys - .014, 0, [(.06, 0), (.118, .004), (.118, .03), (.09, .035), (.09, .066), (.062, .071), (.062, .104), (.038, .109), (.038, .142), (.014, .147), (.012, .154), (.021, .163), (.023, .174), (.017, .186), (0, .192)], V_GLD, n=20, soft=30)
        for i in range(3):
            with r.at(ry=2 * PI * i / 3 + .5):
                loft(r, [(0, ys, .1, .02, .009), (0, ys, .155, .012, .008), (0, ys, r0 + .004, .019, .008)], V_BRZ, n=8, p=3, step=3)
                n, y0, q = 11, Y0 + .05, []
                p = (Y1 - .03 - y0) / n
                for k in range(n):
                    y = y0 + p * k
                    q += [(.186, y), (.215, y + p * .7), (.197, y + p * .86)]
                blade = [(.015, y0)] + q + [(.186, Y1 - .03), (.162, Y1 - .012), (.162, Y1 + .045), (.03, Y1 + .045), (.015, Y1 - .012)]
                win = [(.048, .03), (.152, .03), (.152, .2), (.134, .218), (.066, .218), (.048, .2)]
                cut(r, V_STL, lambda t: t.prism(blade, .008, V_STL, axis="x", bev=0), lambda t: t.prism(win, .1, V_STL, axis="x", bev=0), bev=0, soft=30)
                cut(r, V_GLD, lambda t: t.prism(inset(win, -.012), .014, V_GLD, axis="x", bev=0), lambda t: t.prism(win, .1, V_GLD, axis="x", bev=0), bev=.002)
                # a push bar on it, as on every such door
                for f in (1, -1):
                    r.tube(curve([(f * .004, -.02, .05), (f * .026, -.02, .058), (f * .03, -.02, .08), (f * .03, -.02, .15), (f * .026, -.02, .172), (f * .004, -.02, .18)], 1), .0066, V_RED, n=6)
                r.box(0, y0 + .002, .1, .013, .05, .15, V_BRZ, bev=.002)
    # a guard over the half of the saw that runs past the holder. It lifts to change the blade
    zg = R * cos(math.radians(112))
    u = g.part("guard", put(a, z0, 0, Y1 + .034, zg), dict(kind="open", axis="x", angle=.6, when="reload"))
    with u.at(rx=a):
        with u.at(0, -Y1 - .034, -zg):
            arc(u, [(R - .012, Y1 + .03), (R + .09, Y1 + .03), (R + .096, Y1 + .036), (R + .096, Y1 + .062), (R + .084, Y1 + .072), (R - .012, Y1 + .072), (R - .012, Y1 + .066), (R + .082, Y1 + .066), (R + .089, Y1 + .06), (R + .089, Y1 + .04), (R - .012, Y1 + .037)], 112, 248, 12, V_BRZ)
            arc(u, bar(R + .03, R + .042, Y1 + .071, Y1 + .0745), 118, 242, 10, V_GLD)
            u.tube(curve([(-.03, Y1 + .07, -R - .055), (-.028, Y1 + .092, -R - .06), (.028, Y1 + .092, -R - .06), (.03, Y1 + .07, -R - .055)], 2), .006, V_GLD, n=6)
    # the counter's wheels, one tooth on with every shove
    n = g.part("counter", put(a, z0, 0, .118, -R - .05), dict(kind="step", axis="x", angle=PI / 5, time=.25))
    for k in (-1, 0, 1):
        n.cyl(k * .0215 - .0098, 0, 0, 0.0195, .0196, CREAM, n=10, axis="x")
        for q in range(4):
            t = PI * q / 2 + k * .4
            with n.at(k * .0215, 0, 0, rx=t):
                n.box(0, -.005, .0188, .004 if (q + k) % 2 else .009, .01, .0012, V_DRK, bev=0)
