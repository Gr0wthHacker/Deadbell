"""Fused guns that bowl: a claw foot holding a ball of lightning, a comet, a deck chair on a lawn, a spiral marble tower, a ship's gun with its shot."""
from fuse_lib import *
from mathutils import noise


def globe(m, c, r, mat, n=24, k=12, inside=False, a0=-90, a1=90, soft=80):
    """A round ball made of rings. inside: only its far wall is seen. a0, a1: from which height to which, in degrees"""
    P = [(max(0, r * cos(math.radians(a0 + (a1 - a0) * i / k))), r * sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]
    P = [(0 if q < 1e-4 else q, y) for q, y in P]
    m.lathe(*c, P[::-1] if inside else P, mat, n=n, soft=soft)


def on(c, r, a, e):
    """A point on a ball: a round the upright axis from ahead to the left, e up, in radians"""
    return Vector(c) + Vector((cos(e) * sin(a), sin(e), cos(e) * cos(a))) * r


def star(r, k=.42, n=5, a0=PI / 2):
    return [((r if i % 2 == 0 else r * k) * cos(a0 + PI * i / n), (r if i % 2 == 0 else r * k) * sin(a0 + PI * i / n)) for i in range(2 * n)]


# ================================================================ Ball Lightning: a claw-and-ball foot from some grand parlor, and the ball is alive
INKV = M("33305c", .3, .08, edge="8f8ad0")
LEATH = M("4b3a63", .72, 0, vary=.1, scale=14, edge="8872ab")
CLAWC = M("d2794a", .33, .5, edge="ffc7a0")
CLAWD = M("9a4f30", .42, .45, edge="e09a70")
TALON = M("23222e", .25, .2, edge="9a98b8")
RIBS = M("efece6", .22, 0, edge="ffffff", vary=.03)
G_FAR = Mat("4a2ea6", .2, glow=.34, wear=0, dirt=0, vary=.3, scale=9)
G_CORE = Mat("f6ecff", .4, glow=1, wear=0, dirt=0, vary=0)
G_H1 = Mat("5636b8", .4, glow=.42, wear=0, dirt=0, vary=.1, scale=20)
G_H2 = Mat("7f55dc", .4, glow=.55, wear=0, dirt=0, vary=.1, scale=20)
G_HALO = Mat("b98aff", .4, glow=.8, wear=0, dirt=0, vary=.05)
G_BOLT = Mat("dcc8ff", .4, glow=1, wear=0, dirt=0, vary=0)
G_SHEEN = Mat("e6dcff", .3, glow=.45, wear=0, dirt=0, vary=0)


def lightning_ball(m, r, seed=3, n=24, bolts=8):
    """Clear glass: its far wall, a burning seed in the middle, and forks that reach for the glass"""
    import random
    R = random.Random(seed)
    globe(m, (0, 0, 0), r, G_FAR, n=n, k=10 if n > 20 else 7, inside=True)
    # the glow round the seed: thin shells of which only the far side shows
    for q, mt in ((.6, G_H1), (.44, G_H2), (.31, G_HALO)):
        globe(m, (0, 0, 0), r * q, mt, n=20 if n > 20 else 10, k=8 if n > 20 else 4, inside=True)
    m.ball(0, 0, 0, r * .19, G_CORE, sub=2 if n > 20 else 1)
    for i in range(bolts):
        y = 1 - 2 * (i + .5) / bolts
        a = i * 2.4 + .6
        d = Vector((math.sqrt(1 - y * y) * cos(a), y, math.sqrt(1 - y * y) * sin(a)))
        side = d.cross(Vector((.3, .9, .2))).normalized()
        up = d.cross(side)
        P = [d * r * .12]
        for k in range(1, 6):
            t = k / 5
            w = r * .13 * (1 if k % 2 else -1) * (0 if k == 5 else 1)
            P.append(d * r * (.2 + .775 * t) + side * w * R.uniform(.6, 1.2) + up * w * R.uniform(-.7, .7))
        m.tube(P, r * .046, G_BOLT, n=4 if n > 20 else 3, r2=r * .014)
        q = P[3]
        if n < 20 and i % 2:
            continue
        e = (d + side * R.choice((-.6, .6)) + up * R.uniform(-.4, .4)).normalized() * r * .97
        m.tube([q, q.lerp(e, .5) + up * r * .05, e], r * .02, G_BOLT, n=3, r2=r * .009)
        # where it licks the glass it spreads into a small star
        with aim(m, d * r * .955, d * r * 2):
            m.prism(star(r * .12, .38, 5, i), r * .012, G_HALO, axis="y", bev=0)
    # light that lies on the glass
    for a, e0, s in ((.7, .75, 1), (.7 + PI, .75, 1)):
        m.tube([on((0, 0, 0), r * 1.004, a + (i / 8 - .5) * 1.1, e0 - .16 * sin(PI * i / 8)) for i in range(9)], r * .026, G_SHEEN, n=4)
        m.tube([on((0, 0, 0), r * 1.003, a + .3 + (i / 4 - .5) * .5, e0 - .42) for i in range(5)], r * .015, G_SHEEN, n=4)


BLC, BLR = Vector((0, .028, .372)), .108


@fused("arcrod+kegler", muzzle=[0, .028, .5], L=dict(p=[0, -.028, .2]), mag=[.03, .1, .33], off=[.16, .02, .12], act=[.075, .075, .02], back=[.075, .06, -.05],
       junk=[[.05, .06, -.05], [-.052, .05, .02], [.0, .125, .02], [-.03, .05, -.13]],
       flash=dict(kind="ring", col="#b48cff", size=.6), fx=[dict(kind="arc", at=[.05, .1, .36], to=[-.06, -.03, .43], when="always", col="#c9a8ff", n=2), dict(kind="arc", at=[.1, .1, .4], to=[-.1, -.05, .4], when="fire", col="#e6d8ff", n=7), dict(kind="glow", at=[0, .028, .37], when="always", col="#9a6cff", n=4)])
def ball_lightning(g):
    """A cabriole leg, laid along the arm: a scroll behind the hand, a proud knee, a slim ankle in porcelain, and a bird's foot that closes on its ball."""
    b = g.body
    # the leg
    S = [(0, .028, -.215, .013, .014), (0, .05, -.18, .02, .02), (0, .062, -.12, .027, .027), (0, .06, -.05, .034, .036), (0, .052, .01, .039, .05), (0, .036, .06, .034, .042), (0, .016, .11, .025, .027), (0, .0, .17, .019, .02), (0, .002, .24, .02, .021)]
    def leg(t):
        loft(t, S, INKV, n=16, p=2.2)
        t.tube(curve([(0, .028, -.21), (0, .0, -.225), (0, -.022, -.205), (0, -.018, -.178), (0, .002, -.176), (0, .008, -.192)], 4), .0125, INKV, n=8, r2=.009)
        strap(t, curve([(0, .03, .015), (0, -.03, .004), (0, -.09, -.012), (0, -.152, -.026)]), keys((0, .036), (.5, .032), (1, .036)), keys((0, .07), (.35, .042), (.8, .039), (1, .046)), INKV)
    cast(b, INKV, leg, voxel=.0036, tris=1400)
    # leather where the fist closes, with a copper shoe
    for k in range(6):
        y = -.05 - .0155 * k
        z = .0 - .0032 * k
        strap(b, [(0, y + .0062, z + .0012), (0, y - .0062, z - .0014)], .0375, .046, LEATH, k=10)
    strap(b, [(0, -.146, -.0245), (0, -.159, -.028)], keys((0, .041), (1, .036)), keys((0, .052), (1, .045)), CLAWC, k=12)
    trigger(b, .034, -.012, CLAWC, CLAWD, z1=.09, low=-.07)
    # the porcelain collar
    for i, (z, R) in enumerate(((.082, .05), (.106, .044), (.129, .039))):
        y = .029 - (z - .082) * .42
        with b.at(0, y, z, rx=.38):
            b.lathe(0, 0, 0, [(.02, -.011), (.034, -.0095), (R - .003, -.004), (R, .001), (R - .004, .0052), (.036, .0075), (.02, .009)], RIBS, n=22, axis="z")
    # the shank: overlapping plates like a bird's leg
    for i in range(6):
        z = .15 + .018 * i
        y = .0055 - .004 * min(1, i / 2) + .0003 * i * i
        r = .0225 + .0007 * i
        b.lathe(0, y, z, [(r - .003, -.002), (r + .003, .001), (r + .0022, .012), (r - .001, .019)], CLAWC, n=14, axis="z")
    # the palm of the foot
    def palm(t):
        t.ball(0, .013, .234, .036, CLAWC, sub=3, s=(1, 1, .72))
        for k in range(4):
            a = PI / 4 + k * PI / 2
            t.rod((.012 * cos(a), .014 + .012 * sin(a), .236), (.049 * cos(a), .027 + .049 * sin(a), .257), .0165, CLAWC, 10, r2=.0105)
    cast(b, CLAWC.but(ao=.6), palm, voxel=.0034, tris=560)
    # the socket the ball sits in, lit where it touches the glass
    b.lathe(0, .028, .24, [(.03, .0), (.047, .02), (.0525, .029), (.048, .0295), (.03, .024), (.012, .0215)], CLAWC.but(ao=.35), n=20, axis="z")
    c = [(BLR * .99 * sin(.62 * k / 4), BLC.z - BLR * .99 * cos(.62 * k / 4)) for k in range(5)]
    b.lathe(0, .028, 0, [(0, c[0][1])] + c[1:], G_H1, n=20, axis="z")
    # a carved leaf on each side of the knee
    def leaf(s):
        for (z0, y0), (z1, y1), w in (((.052, .05), (-.05, .064), .03), ((.05, .066), (-.012, .1), .022), ((.05, .034), (-.02, .026), .022)):
            P = []
            for i in range(8):
                t = i / 7
                z, y = z0 + (z1 - z0) * t, y0 + (y1 - y0) * t + .008 * sin(PI * t)
                # lie on the leg
                yy = .052 + (z - .01) * -.2 if z > .01 else .056
                h = .05 if z > .0 else .043
                x = .041 * math.sqrt(max(.02, 1 - min(.98, ((y - yy) / h) ** 2)))
                P.append((s * (x - .001 + .008 * max(0, t - .75) * 4 * .4), y, z))
            strap(b, P, keys((0, .006), (.4, w), (.8, w * .5), (1, .003)), keys((0, .007), (.5, .0095), (1, .004)), CLAWC, side=Y, k=6, sq=1)
        screw(b, (s * .0365, .05, .056), (s, 0, 0), .0085, CLAWD, h=.006)
    mirror(leaf)
    # the eye of the scroll
    mirror(lambda s: boss(b, s * .006, -.0, -.2, [(.012, 0), (.012, .006), (.009, .009), (0, .0105)], CLAWC, s, n=14))
    # what holds the ball: four toes
    for k in range(4):
        a = PI / 4 + k * PI / 2
        u = Vector((cos(a), sin(a), 0))
        base = BLC + u * .05 + Vector((0, 0, -.1))
        toe = g.part("toe%d" % k, tuple(base), dict(kind="open", axis=[round(sin(a), 3), round(-cos(a), 3), 0], angle=-.42, when="fire"))
        f = lambda e, r: BLC + u * r * sin(e) - Z * r * cos(e) - base
        E = [(.48, .13, .015), (.72, .1262, .0125), (.98, .127, .0165), (1.22, .1225, .0118), (1.48, .1245, .0155), (1.72, .1195, .0112), (1.93, .1205, .0135)]
        loft(toe, [(*f(e, r), w, w * .95) for e, r, w in E], CLAWC, n=8, p=2, step=2)
        loft(toe, [(*f(e, r), w, w) for e, r, w in ((1.86, .1235, .0115), (2.02, .1255, .0118), (2.24, .1205, .0085), (2.5, .1105, .0012))], TALON, n=8, p=2, step=2)
        for e in (.98, 1.48):
            q = f(e, .1395)
            with aim(toe, q, q + (q + base - BLC)):
                toe.lathe(0, 0, 0, [(.0085, -.003), (.007, .0015), (0, .003)], CLAWD, n=8)
    w = g.part("ball", tuple(BLC), dict(kind="spin", axis=[.3, .9, .2], idle=.12, fire=3, also=dict(kind="slide", by=[0, 0, .07], back=.5)))
    lightning_ball(w, BLR)
    # a knife switch on the left: thrown at every shot
    boss(b, .03, .062, -.055, [(.017, 0), (.017, .008), (.013, .012), (0, .013)], RIBS, 1, n=16)
    h = g.part("switch", (.048, .062, -.055), dict(kind="swing", axis="x", angle=1.1, time=.5))
    strap(h, [(.0, 0, 0), (.004, .02, .018), (.006, .043, .037)], .005, .011, CLAWC, side=X, k=8)
    h.cyl(-.004, 0, 0, .0085, .009, CLAWD, n=12, axis="x")
    globe(h, (.0065, .053, .046), .012, RIBS, n=12, k=6)
    x = g.loose("x_ball")
    lightning_ball(x, .3, n=15, bolts=7)


# ================================================================ Meteor: a falling star with its tail streaming back along the arm
NIGHT = M("1f3a78", .3, .15, edge="86a8e6")
FIRE_C = M("d06f3a", .33, .5, edge="ffbe92")
FIRE_L = M("f2a03c", .4, .15, edge="ffdf9a")
EMBER = Mat("ff7a22", .5, glow=.8, wear=0, dirt=0, vary=.15, scale=30)
EMB_H = Mat("ffc45a", .5, glow=1, wear=0, dirt=0, vary=.1, scale=30)
ROCK = M("5b5560", .7, .25, vary=.16, scale=14, edge="a79fa8")
ROCKD = M("38333c", .8, .15, vary=.12, scale=14, edge="6b6370")
GILT = M("ecbf5c", .33, .5, edge="fff0ba")
RUSSET = M("93402a", .7, 0, vary=.1, scale=16, edge="cf7d5c")


def meteor(m, r, fine=True, seed=11, cracks=11):
    """An iron ball that has come a long way: craters with raised lips, and fire in the cracks"""
    import random
    R = random.Random(seed)
    C = []
    for i in range(400):
        d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()
        w = .5 if len(C) < 2 else .37 if len(C) < 6 else .25
        if all(d.angle(e) > (w + v) * 1.22 for e, v in C):
            C.append((d, w))
        if len(C) > (9 if fine else 4):
            break
    globe(m, (0, 0, 0), r, ROCK, n=22 if fine else 16, k=11 if fine else 8, soft=70)
    for i, (d, w) in enumerate(C):
        n = 13 if w > .3 else 9
        n = n if fine else 9
        f = lambda *tq: [(r * q * sin(t * w), r * q * cos(t * w)) for t, q in tq]
        hot = i % 3 == 0
        with aim(m, (0, 0, 0), d):
            m.lathe(0, 0, 0, f((1.28, .985), (1.1, 1.035), (.96, 1.05), (.84, 1.032)), ROCK, n=n, soft=70)
            m.lathe(0, 0, 0, f((.84, 1.032), (.6, 1.006), *([(.42, 1.006)] if hot else [])) + ([] if hot else [(0, r * 1.004)]), ROCKD, n=n, soft=70)
            if hot:
                m.lathe(0, 0, 0, f((.44, 1.008)) + [(0, r * 1.012)], EMBER, n=n, soft=70)
    # fire between the craters
    for i in range(cracks):
        d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()
        P = []
        s = d.cross(Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1)))).normalized()
        for k in range(7):
            s = (s + d.cross(s) * R.uniform(-.8, .8)).normalized()
            d = (d + s * .19).normalized()
            s = (s - d * s.dot(d)).normalized()
            for e, w in C:  # round a crater, never through it
                if d.angle(e) < w * 1.2:
                    d = (e * cos(w * 1.2) + (d - e * d.dot(e)).normalized() * sin(w * 1.2)).normalized()
            P.append(d * r * 1.004)
        mt = EMB_H if i % 3 == 0 else EMBER
        m.tube(P[:4], r * .012, mt, n=3, r2=r * .042)
        m.tube(P[3:], r * .042, mt, n=3, r2=r * .008)


def flame(m, pts, w, fork=None, side=Y):
    """A lick of fire in sheet copper: a leaf that swells and runs out to a point, with enamel down its middle and embers at its root"""
    P = curve([(x, y, z * .86) for x, y, z in pts], 4)
    n = len(P)
    a = keys((0, w * .6), (.3, w), (.62, w * .66), (.86, w * .26), (1, .002))
    strap(m, P, a, keys((0, .014), (.6, .011), (1, .003)), FIRE_C, side=side, k=8, sq=1)
    strap(m, P[2:-3], keys((0, w * .5), (.3, w * .5), (.7, w * .24), (1, .002)), keys((0, .017), (.4, .0195), (1, .005)), FIRE_L, side=side, k=6, sq=1)
    strap(m, P[:n // 2], keys((0, w * .3), (.4, w * .26), (1, .001)), keys((0, .022), (.6, .025), (1, .012)), EMBER, side=side, k=4, sq=1)
    if fork:
        Q = curve([(x, y, z * .86) for x, y, z in fork], 4)
        strap(m, Q, keys((0, w * .5), (.35, w * .52), (.75, w * .24), (1, .002)), keys((0, .011), (1, .003)), FIRE_C, side=side, k=6, sq=1)


MEC, MER = Vector((0, .035, .372)), .1


@fused("burner+kegler", muzzle=[0, .035, .5], L=dict(p=[0, -.03, .19]), mag=[.03, .11, .33], off=[.17, .03, .12], act=[.08, .07, .1], back=[.08, .07, .0],
       junk=[[.05, .02, .02], [-.05, .02, .02], [-.045, .02, .13], [.045, .0, .12]],
       flash=dict(kind="bloom", col="#ff8a30", size=.6), line="#ff8a30",
       fx=[dict(kind="ember", at=[0, .12, .3], when="always", col="#ff8a30", n=2), dict(kind="glow", at=[0, .035, .33], when="always", col="#ff6a1c", n=3), dict(kind="flame", at=[0, .14, .24], when="fire", col="#ff8a30", n=5), dict(kind="smoke", at=[0, .1, .2], when="hot", col="#8a7c78", n=3)])
def meteor_gun(g):
    """The night sky is a blue bowl with gilt stars; the ball burns in it, and its fire runs back in five copper flames."""
    b = g.body
    def sky(t):
        loft(t, [(0, .058, -.095, .008, .01), (0, .054, -.06, .024, .028), (0, .036, .005, .034, .043), (0, .024, .08, .031, .036), (0, .024, .16, .029, .03), (0, .031, .24, .036, .037)], NIGHT, n=16)
        t.lathe(0, .035, 0, [(.0, .2), (.034, .215), (.052, .243), (.078, .272), (.1, .3), (.112, .335), (.112, .345), (.103, .345), (.1, .33), (.06, .286), (0, .27)], NIGHT, n=32, axis="z")
        strap(t, curve([(0, .03, .012), (0, -.03, .002), (0, -.09, -.014), (0, -.15, -.03)]), keys((0, .036), (.5, .034), (1, .038)), keys((0, .075), (.35, .046), (.8, .042), (1, .05)), NIGHT)
    cast(b, NIGHT, sky, voxel=.0042, tris=1240)
    # russet cord where the fist closes, a gilt shoe with a star under it
    for k in range(7):
        y, z = -.047 - .0135 * k, -.0015 - .0031 * k
        strap(b, [(0, y + .0055, z + .001), (0, y - .0055, z - .0012)], .041, .0495 - .0004 * k, RUSSET, k=10)
    strap(b, [(0, -.142, -.0275), (0, -.154, -.031)], keys((0, .044), (1, .039)), keys((0, .055), (1, .049)), GILT, k=12)
    # the guard is a new moon, the trigger its star's ray
    trigger(b, .037, -.012, GILT, None)
    o = [(.068 + .042 * cos(t), -.03 + .042 * sin(t)) for t in [math.radians(200 + 210 * i / 16) for i in range(17)]]
    o += [(.064 + .036 * cos(t), -.02 + .037 * sin(t)) for t in [math.radians(395 - 200 * i / 14) for i in range(1, 14)]]
    plate(b, o, .011, GILT, bev=.002)
    # gilt lip, and the glow between the bowl and what burns in it
    b.lathe(0, .035, 0, [(.111, .322), (.1155, .326), (.1165, .343), (.114, .35), (.105, .35), (.102, .343)], GILT, n=32, axis="z")
    b.lathe(0, .035, 0, [(.103, .347), (.098, .33), (.085, .31)], EMBER, n=24, axis="z")
    # stars let into the bowl: small ones, large ones, and lines between them as on a chart
    def pt(a, z):
        R = [(.215, .034), (.243, .052), (.272, .078), (.3, .1), (.335, .1125)]
        for (z0, r0), (z1, r1) in zip(R, R[1:]):
            if z <= z1:
                q = r0 + (r1 - r0) * (z - z0) / (z1 - z0)
                n = Vector(((z1 - z0) * cos(a), (z1 - z0) * sin(a), -(r1 - r0))).normalized()
                return Vector((q * cos(a), .035 + q * sin(a), z)), n
    def sky_star(a, z, r, k=.4, n=5):
        p, d = pt(a, z)
        with aim(b, p - d * .001, p + d):
            b.prism(star(r, k, n, a), .0032, GILT, axis="y", bev=0)
        return p + d * .001
    for s in (0, PI):
        q = [sky_star(s + a * (1 if s == 0 else -1), z, r) for a, z, r in ((-1.15, .312, .009), (-.72, .285, .0065), (-.42, .312, .012), (.0, .29, .0065), (-.2, .262, .0055))]
        b.tube(q[:4], .0011, GILT, n=3)
        b.tube([q[2], q[4]], .0011, GILT, n=3)
    # what burns
    w = g.part("rock", tuple(MEC), dict(kind="spin", axis=[.8, .5, .2], idle=.08, fire=2.5, also=dict(kind="slide", by=[0, 0, .08], back=.5)))
    meteor(w, MER)
    # five flames, each on its own root, never still
    F = [((0, .137, .3), [(0, 0, 0), (0, .02, -.09), (0, -.012, -.23), (0, -.04, -.37), (0, -.012, -.51), (0, -.018, -.71)], .074, [(0, -.022, -.3), (0, -.062, -.39), (0, -.062, -.47), (0, -.085, -.55)], (0, 1, 0), .034, .55)]
    for s in (1, -1):
        k = 0 if s > 0 else .05
        F.append(((s * .068, .118, .3), [(0, 0, 0), (s * .014, .032, -.09), (s * .01, .06 + k * .4, -.21), (-s * .008, .056 + k * .5, -.33 + k), (0, .09 + k * .6, -.44 + k * 1.4), (-s * .01, .1 + k, -.58 + k * 1.6)], .06, None, (-s * .75, 1, 0), .05, .42 + k))
        F.append(((s * .1, .058, .3), [(0, 0, 0), (s * .022, .012, -.09), (s * .012, -.004, -.19), (s * -.006, .008, -.28), (s * .004, .036, -.37), (-s * .012, .034, -.47 + k)], .056, None, (s * .9, 1, 0), .05, .36 + k))
    for i, (at, P, w, f, side, an, tm) in enumerate(F):
        q = g.part("fire%d" % i, at, dict(kind="tick", axis="y" if i % 2 else "x", angle=an * (1 if i % 2 else .7), time=round(tm, 2), also=dict(kind="swing", axis="x", angle=.16, time=.5)))
        flame(q, P, w, f, Vector(side))
        with aim(b, Vector(at) + Vector((0, 0, -.012)), Vector(at) + Vector((0, 0, 1))):
            b.lathe(0, 0, 0, [(.009, 0), (.0135, .003), (.0135, .014), (.009, .02)], GILT, n=10)
    # a small world on a curved arm, that goes round the fire
    w = g.part("moon", (0, .035, .331), dict(kind="spin", axis="z", idle=.14, fire=1.6))
    w.lathe(0, 0, 0, [(.112, -.012), (.121, -.01), (.122, .004), (.114, .006)], FIRE_C, n=32, axis="z")
    a = .5
    f = lambda R, z: (R * cos(a), R * sin(a), z)
    strap(w, curve([f(.118, -.004), f(.137, .008), f(.144, .034), f(.142, .066)]), keys((0, .018), (.4, .009), (1, .007)), .006, GILT, side=(-sin(a), cos(a), 0), k=8)
    w.ball(*f(.142, .082), .02, CREAM, sub=2)
    ring(w, f(.142, .082), (.5, .8, .4), .03, .0028, GILT, n=20, k=4)
    x = g.loose("x_ball")
    meteor(x, .3, fine=False, cracks=8)


# ================================================================ Lawn Bowls: a deck chair, and the bowl sits in it
WHITEP = M("f3f0e6", .38, 0, edge="ffffff", vary=.03)
LEMON = M("f2c832", .6, 0, edge="ffec9a", vary=.05)
CANV = M("f7f2df", .8, 0, edge="ffffff", vary=.05)
LAWN = M("3f9a3c", .9, 0, vary=.22, scale=60, edge="7cc860")
LAWN_L = M("6cbb48", .9, 0, vary=.2, scale=60, edge="a6e07c")
GREENP = M("1f6b46", .3, .1, edge="7cc79c")
GREEND = M("154a32", .4, .1, edge="5a9c78")
LIGNUM = M("26201f", .16, .05, vary=.25, scale=7, edge="8c7468")
IVORY = M("f5ead0", .35, 0, edge="fffaf0", vary=.03)
REDP = M("c8382e", .35, 0, edge="ff9a88")
BRASS_L = M("dcae52", .3, .55, edge="ffeab0")


def bowl(m, r, fine=True):
    """A bowl of dark hardwood, a little flat on its two sides, with an ivory disk let into each and a turned ring round it"""
    n = 26 if fine else 16
    k = 6 if fine else 4
    a = [math.radians(-66 + 132 * i / (2 * k)) for i in range(2 * k + 1)]
    P = [(r * cos(t), r * .95 * sin(t)) for t in a]
    e = P[-1]
    m.lathe(0, 0, 0, P, LIGNUM, n=n, axis="x", soft=80)
    for s in (1, -1):
        with m.at(0, 0, 0, rz=0 if s > 0 else PI):
            m.lathe(0, 0, 0, [e, (e[0] * .96, e[1] + r * .012), (e[0] * .9, e[1] - r * .005)], BRASS_L, n=n, axis="x")
            m.lathe(0, 0, 0, [(e[0] * .9, e[1] - r * .004), (r * .2, e[1] + r * .05), (0, e[1] + r * .055)], IVORY, n=n, axis="x")
            with m.at(e[1] + r * .035, 0, 0, ry=PI / 2):
                m.prism(star(r * .25, .5, 6), r * .05, GREENP if s > 0 else REDP, bev=0)
        q = .36
        m.torus(s * r * .95 * sin(q), 0, 0, r * cos(q) * 1.001, r * .016, IVORY, n=n, k=3, axis="x")


LBC, LBR = Vector((0, .108, .085)), .092


@fused("crossbow+kegler", muzzle=[0, .09, .5], L=dict(p=[0, -.052, .2]), mag=[.03, .2, .1], off=[.17, .06, .05], act=[.12, .1, .02], back=[.12, .1, -.08],
       junk=[[.105, .03, -.05], [-.105, .03, -.05], [.105, .03, .22], [-.105, .03, .22]],
       flash=dict(kind="ring", col="#dff0b0", size=.4), line="#e8f4c0", fx=[dict(kind="spark", at=[0, .03, .4], when="fire", col="#7cc850", n=5)])
def lawn_bowls(g):
    b = g.body
    # the lawn: a shallow green boat between the rails
    def boat(t):
        loft(t, [(0, .006, -.12, .02, .012), (0, -.002, -.06, .036, .022), (0, -.01, .02, .05, .03), (0, -.012, .12, .066, .03), (0, -.01, .24, .076, .028), (0, -.004, .36, .078, .024), (0, .0, .455, .07, .016)], GREENP, n=20, p=3)
        strap(t, curve([(0, .0, .012), (0, -.04, .002), (0, -.07, -.007)]), .036, keys((0, .075), (.6, .042), (1, .04)), GREENP)
    cast(b, GREENP, boat, voxel=.0045, tris=860)
    # mown in stripes, long at the edges
    for k in range(5):
        z0 = .262 + .038 * k
        w = .07 - .0012 * k * k * .4
        b.box(0, .013, z0 + .019, 2 * w, .008, .038, LAWN if k % 2 else LAWN_L, bev=0)
    import random
    R = random.Random(4)
    def edge(s):
        vs, fs = [], []
        for k in range(13):
            z = .262 + .0147 * k
            x = s * (.071 + R.uniform(-.002, .003))
            q = len(vs)
            vs += [(x, .012, z - .006), (x, .012, z + .007), (x + s * R.uniform(.0, .008), .026 + R.uniform(0, .012), z + R.uniform(-.004, .006)), (x - s * .007, .013, z)]
            fs += [(q, q + 1, q + 2), (q + 1, q + 3, q + 2), (q + 3, q, q + 2)]
        b.faces(vs, fs, LAWN_L, soft=20, double=True)
    mirror(edge)
    # the chair: two long rails, a back that leans, two struts in their notches
    def chair(s):
        x = s * .108
        strap(b, [(x, .012, z) for z in (-.222, -.214, .0, .22, .437, .445)], lambda t: .02 if .01 < t < .99 else .012, lambda t: .034 if .01 < t < .99 else .022, WHITEP, k=10, sq=.6)
        y = s * .086
        strap(b, curve([(y, .028, .2), (y, .093, .03), (y, .166, -.11), (y, .254, -.25)], 3), .018, .03, WHITEP, k=10, sq=.6)
        strap(b, [(s * .066, .138, -.055), (s * .066, .082, -.095), (s * .066, .03, -.14)], .014, .022, WHITEP, k=8, sq=.6)
        for z in (-.19, -.165, -.14, -.115):  # notches
            b.box(s * .108, .0265, z, .0215, .004, .009, GREEND, bev=0)
        for p, q in (((x + s * .0095, .02, .185), .011), ((x + s * .0095, .012, -.198), .008), ((x + s * .0095, .012, .42), .008)):
            screw(b, p, (s, 0, 0), q, BRASS_L, h=.004)
        screw(b, (y + s * .0085, .138, -.056), (s, 0, 0), .009, BRASS_L, h=.004)
    mirror(chair)
    b.cyl(-.104, .015, .185, .007, .208, BRASS_L, n=8, axis="x")
    b.cyl(-.1, .245, -.236, .0125, .2, GREENP, n=12, axis="x", bev=.003)
    b.cyl(-.102, .066, .25, .0125, .204, GREENP, n=12, axis="x", bev=.003)
    b.cyl(-.112, .032, -.142, .008, .224, WHITEP, n=8, axis="x")
    # the canvas, hemmed round its two bars
    path = curve([(0, .256, -.246), (0, .249, -.222), (0, .17, -.135), (0, .08, -.035), (0, .021, .04), (0, .0105, .09), (0, .024, .15), (0, .073, .238), (0, .08, .256)], 2)
    def sheet(x0, x1, mat, lift=0.):
        P = [Vector(p) for p in path]
        vs = []
        for i, p in enumerate(P):
            t = (P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]).normalized()
            n = Vector((0, t.z, -t.y))
            n = n if n.y > 0 else -n
            vs += [(x0, *(p + n * (.0025 + lift)).yz), (x1, *(p + n * (.0025 + lift)).yz), (x1, *(p - n * (.0025 + lift)).yz), (x0, *(p - n * (.0025 + lift)).yz)]
        fs = [(i * 4 + a, i * 4 + (a + 1) % 4, i * 4 + 4 + (a + 1) % 4, i * 4 + 4 + a) for i in range(len(P) - 1) for a in range(4)] + [(0, 1, 2, 3), tuple(len(vs) - 4 + a for a in range(4))]
        solid(b, vs, fs, mat, 50)
    W = [.026, .013, .026, .005, .012, .005, .026, .013, .026]
    c = [LEMON, CANV, LEMON, CANV, GREENP, CANV, LEMON, CANV, LEMON]
    x = -sum(W) / 2
    for w, mt in zip(W, c):
        sheet(x, x + w, mt)
        x += w
    # the bowl
    w = g.part("bowl", tuple(LBC), dict(kind="slide", by=[0, .02, .3], back=.6, also=dict(kind="spin", axis="x", idle=0, fire=2)))
    bowl(w, LBR)
    # the bow, and the cord that lies behind the bowl
    def limb(s):
        loft(b, [(s * .1, .012, .35, .014, .019), (s * .17, .02, .36, .012, .017), (s * .25, .034, .335, .009, .013), (s * .31, .047, .265, .0065, .009), (s * .335, .052, .232, .006, .008)], WHITEP, n=10, step=4)
        for a, c, q in (((.128, .0148, .3545), (.158, .018, .3592), .0205), ((.262, .0365, .325), (.279, .0402, .307), .0135)):
            b.rod((s * a[0], a[1], a[2]), (s * c[0], c[1], c[2]), q, LEMON if q > .02 else GREENP, 12, r2=q * .93)
        ring(b, (s * .335, .052, .232), (0, 1, 0), .01, .004, BRASS_L, n=12, k=5)
        t = Vector((s * .335, .06, .232))
        h = g.part("cord%d" % (s > 0), tuple(t), dict(kind="swing", axis="y", angle=s * .5, time=.3))
        h.cyl(0, -.012, 0, .0055, .016, BRASS_L, n=8)
        q = Vector((s * .05, .126, -.0145)) - t
        h.tube([(0, 0, 0), q * .5 + Vector((0, -.004, 0)), q, Vector((s * .0005, .126, -.0145)) - t], .0036, CORD, n=6)
        k = Vector((s * .0245, .126, -.0145)) - t
        h.rod(k - Vector((s * .024, 0, 0)), k + Vector((s * .02, 0, 0)), .0068, GREENP, 8)
    mirror(limb)
    # the hoop at the end of the lawn: white, with a red crown, and a pennant on it
    A = [(.095, .0, .4), (.095, .1, .4), (.093, .185, .4), (.072, .213, .4), (.0, .221, .4)]
    H = curve(A + [(-x, y, z) for x, y, z in A[-2::-1]], 3)
    b.tube(H, .0085, WHITEP, n=8)
    b.tube([Vector(p) for p in H[8:17]], .0098, REDP, n=8)
    mirror(lambda s: b.lathe(s * .095, .008, .4, [(.017, 0), (.017, .006), (.012, .012), (.009, .02)], BRASS_L, n=12))
    b.cyl(0, .225, .4, .0035, .105, WHITEP, n=6)
    b.ball(0, .334, .4, .0085, BRASS_L, sub=1)
    f = g.part("pennant", (0, .305, .4), dict(kind="tick", axis="y", angle=.3, time=.7, also=dict(kind="lag", axis="y", angle=.4)))
    P = [(0, .003 * sin(k * 1.7), -.012 - .0165 * k) for k in range(8)]
    for lo, hi, mt in ((-1, -.34, LEMON), (-.34, .34, CANV), (.34, 1, LEMON)):
        vs = []
        for k, p in enumerate(P):
            h = .024 * (1 - k / 7.4)
            for sx, q in ((1, lo), (1, hi), (-1, hi), (-1, lo)):
                vs.append((.007 * sin(k * 1.5) * min(1, k / 2) + sx * .0008, h * q, .012 + p[2]))
        solid(f, vs, [(k * 4 + a, k * 4 + (a + 1) % 4, k * 4 + 4 + (a + 1) % 4, k * 4 + 4 + a) for k in range(7) for a in range(4)] + [(0, 1, 2, 3), (28, 29, 30, 31)], mt, 40)
    # the jack, which hops when the bowl goes by
    k = g.part("jack", (.043, .037, .438), dict(kind="slide", by=[.02, .045, .02], back=.4))
    globe(k, (0, 0, 0), .0185, IVORY, n=14, k=7)
    # a mallet under it all, for the other hand
    b.lathe(0, -.054, .075, [(.0, 0), (.012, .002), (.0155, .012), (.0145, .09), (.0165, .13), (.0135, .2), (.013, .25)], M("d9b27a", .45, 0, vary=.15, scale=9, streak=.2, edge="f2d8aa"), n=12, axis="z")
    for q in range(5):
        b.lathe(0, -.054, .105 + q * .0142, [(.0148, 0), (.0178, .003), (.0178, .010), (.0148, .013)], GREENP, n=10, axis="z")
    b.lathe(0, -.12, .335, [(0, 0), (.027, .0), (.031, .006), (.031, .02), (.029, .026), (.029, .078), (.031, .084), (.031, .096), (.026, .104)], M("8a4f2c", .35, 0, vary=.15, scale=9, edge="cf9464"), n=18)
    for y in (-.111, -.032):
        b.lathe(0, y, .335, [(.03, 0), (.0325, .002), (.0325, .009), (.03, .011)], BRASS_L, n=18)
    b.lathe(0, -.074, .335, [(.0285, 0), (.0305, .002), (.0305, .02), (.0285, .022)], REDP, n=18)
    # the handle is a mallet's too: eight sides of pale ash, bound in white tape, with a red foot
    ash = M("d9b27a", .45, 0, vary=.15, scale=9, streak=.2, edge="f2d8aa")
    strap(b, [(0, -.045, .0), (0, -.1, -.0145), (0, -.15, -.0285)], .036, .043, ash, k=8, sq=.72)
    for q in range(5):
        y, z = -.062 - .0135 * q, -.0043 - .0036 * q
        strap(b, [(0, y + .0058, z + .0015), (0, y - .0058, z - .0015)], .0405, .0475, CANV, k=8, sq=.72)
    strap(b, [(0, -.143, -.0262), (0, -.157, -.0302)], .042, .05, REDP, k=8, sq=.72)
    trigger(b, .04, -.026, BRASS_L, None)
    b.tube(curve([(0, -.03, .088), (0, -.058, .088), (0, -.07, .08), (0, -.072, .055), (0, -.072, .018)], 3), .0042, WHITEP, n=6)
    x = g.loose("x_ball")
    bowl(x, .3, False)


# ================================================================ Marble Run: a spiral tower of birch that turns, and marbles all the way down it
BIRCH = M("e9cd96", .5, 0, vary=.12, scale=10, streak=.12, edge="fff0cc")
BIRCHD = M("c99c5c", .55, 0, vary=.15, scale=10, streak=.15, edge="f0d3a0")
TOYB = M("2467b8", .32, 0, edge="8fc0f4", vary=.04)
TOYR = M("d8402f", .32, 0, edge="ff9d8c", vary=.04)
TOYY = M("f4bd2a", .34, 0, edge="ffe89a", vary=.04)
TOYG = M("2f9a5a", .32, 0, edge="8fe0ac", vary=.04)
GL = [Mat("e8412f", .12, glow=.14, wear=0, dirt=0, vary=.05), Mat("2f86e0", .12, glow=.14, wear=0, dirt=0, vary=.05), Mat("ffc42e", .12, glow=.14, wear=0, dirt=0, vary=.05), Mat("35b268", .12, glow=.14, wear=0, dirt=0, vary=.05), Mat("f2eee6", .12, glow=.1, wear=0, dirt=0, vary=.05)]
G_RED = Mat("e23a2a", .3, glow=.34, wear=0, dirt=0, vary=.12, scale=20)
G_BLU = Mat("2a6fdc", .3, glow=.34, wear=0, dirt=0, vary=.12, scale=20)
G_YEL = Mat("ffc22c", .3, glow=.38, wear=0, dirt=0, vary=.08, scale=20)
G_AQUA = Mat("9fdcdc", .2, glow=.32, wear=0, dirt=0, vary=.1, scale=8)
G_GLINT = Mat("f4ffff", .2, glow=.5, wear=0, dirt=0, vary=0)


def cats_eye(m, r, n=22, fine=True):
    """A clear marble: its far wall, three twisted leaves of color inside, and light on the glass"""
    globe(m, (0, 0, 0), r, G_AQUA, n=n, k=9 if fine else 7, inside=True)
    N = 10 if fine else 7
    for i, mt in enumerate((G_RED, G_BLU, G_YEL)):
        vs, fs = [], []
        for k in range(N + 1):
            t = k / N
            z = -.9 + 1.8 * t
            w = .8 * max(.02, sin(PI * t)) ** .7
            a = i * 2 * PI / 3 + 2.9 * t
            for q, da in ((.03, -.6), (w * .55, -.2), (w, 0), (w * .55, .2), (.03, .6)):
                vs.append((r * q * cos(a + da), r * q * sin(a + da), r * z))
        for k in range(N):
            for j in range(5):
                fs.append((k * 5 + j, k * 5 + (j + 1) % 5, k * 5 + 5 + (j + 1) % 5, k * 5 + 5 + j))
        fs += [(0, 1, 2, 3, 4), tuple(N * 5 + j for j in range(5))]
        solid(m, vs, fs, mt, 60)
    for a in (.8, .8 + PI):
        m.tube([on((0, 0, 0), r * 1.004, a + (i / 6 - .5) * 1., .8 - .14 * sin(PI * i / 6)) for i in range(7)], r * .035, G_GLINT, n=4)
        m.tube([on((0, 0, 0), r * 1.003, a + .3 + (i / 3 - .5) * .4, .42) for i in range(4)], r * .02, G_GLINT, n=4)


MRC = Vector((0, .062, .1))


@fused("kegler+nailer", muzzle=[0, .05, .5], L=dict(p=[0, -.035, .27]), mag=[.03, .15, .37], off=[.18, .08, .26], act=[.12, .02, .0], back=[.12, .02, -.1],
       junk=[[.05, .02, -.12], [-.05, .02, -.12], [.06, .0, .3], [-.06, .0, .3]],
       flash=dict(kind="star", col="#ffd34a", size=.4), fx=[dict(kind="spark", at=[0, .07, .45], when="fire", col="#8fe0ff", n=5)])
def marble_run(g):
    b = g.body
    # a block out of the toy box: thick, round at every corner, with round holes that get smaller toward the front
    O = line([(-.13, .04), (.0, .042), (.12, .04), (.2, .034), (.34, .03), (.462, .021), (.474, .012), (.466, -.016), (.38, -.026), (.29, -.036), (.2, -.052), (.14, -.062), (.095, -.052), (.06, -.03), (.0, -.03), (-.07, -.024), (-.125, -.012), (-.15, .012), (-.147, .03)], 3)
    H = [(.15, -.012, .031), (.221, -.0135, .0235), (.281, -.0105, .0175), (.33, -.008, .0135), (.371, -.0075, .0105)]
    cut(b, TOYB, lambda t: t.prism(O, .064, TOYB, axis="x", bev=0), lambda t: [t.cyl(-.1, y, z, q, .2, TOYB, n=20 if q > .02 else 14, axis="x") for z, y, q in H], bev=.0055)
    for z, y, q in H[:3]:
        mirror(lambda d: boss(b, d * .0305, y, z, [(q + .0075, 0), (q + .0065, .0042), (q, .0042), (q - .002, .001)], TOYY, d, n=18))
    # the handle: a peg with painted rings on it, smaller toward the top
    ax = lambda q: Vector((0, -.022 - .135 * q, .004 - .034 * q))
    for q, mt in enumerate((TOYG, TOYY, BIRCH, TOYB, TOYR)):
        A, B = ax(q / 5 + .004), ax((q + 1) / 5)
        P = [A.lerp(B, t / 4) for t in range(5)]
        k = .92 + .035 * q
        strap(b, P, lambda t: k * (.03 + .0085 * sin(PI * min(1, max(0, t))) ** .5), lambda t: k * (.038 + .0085 * sin(PI * min(1, max(0, t))) ** .5), mt, k=10)
    globe(b, tuple(ax(1) + Vector((0, -.002, -.001))), .0155, BIRCH, n=12, k=6)
    trigger(b, .04, -.03, TOYR, None)
    # what is behind: a red knob on a spring, as on a pinball table
    k = g.part("knob", (0, .013, -.148), dict(kind="slide", by=[0, 0, .03], back=.35))
    k.lathe(0, 0, 0, [(.0, -.078), (.018, -.075), (.0255, -.062), (.0255, -.052), (.017, -.043), (.0075, -.038), (.0065, .0)], TOYR, n=18, axis="z")
    with b.at(0, .013, 0):
        helix(b, .0125, .0021, -.187, -.144, 5, STEEL, per=10, n=4)
    # the round tray the tower turns in
    b.lathe(0, .036, .1, [(.05, 0), (.118, .002), (.134, .009), (.1375, .018), (.1375, .029), (.134, .033), (.13, .029), (.128, .012), (.05, .009)], BIRCH, n=32)
    b.lathe(0, .036, .1, [(.1365, .0145), (.139, .0165), (.139, .0225), (.1365, .0245)], TOYR, n=32)
    # the last slope: a birch floor between red walls, with nails along them
    floor = [(0, .058, .19), (0, .05, .28), (0, .036, .38), (0, .027, .47), (0, .028, .505)]
    strap(b, curve(floor, 3), .1, .009, BIRCH, k=8, sq=.35)
    for s in (1, -1):
        W = [Vector((s * .053, y + .011, z)) for _, y, z in curve(floor, 3)]
        strap(b, W, .011, lambda t: .046 if .02 < t < .98 else .03, TOYR, k=8, sq=.55)
        for q in range(4):
            p = W[1 + 3 * q]
            nail(b, p + Vector((0, .034, 0)), (0, -1, 0), .02, .0036, STEEL, n=7)
    # a shop bell on a strip of spring steel, over the way out
    strap(b, curve([(.06, .045, .445), (.068, .1, .45), (.066, .16, .455), (.04, .198, .46), (.006, .193, .465), (.0, .178, .467)], 4), .012, .0032, STEEL, side=Z, k=6)
    screw(b, (.0625, .052, .4465), (1, 0, 0), .006, BRASS_L)
    h = g.part("bell", (0, .18, .467), dict(kind="swing", axis="x", angle=.7, time=.3, also=dict(kind="lag", axis="z", angle=.4)))
    h.lathe(0, 0, 0, [(.0, -.036), (.021, -.041), (.0265, -.043), (.0265, -.0395), (.02, -.03), (.0165, -.016), (.0105, -.006), (.004, -.002), (.0, .003)], BRASS_L, n=18)
    h.ball(0, -.043, 0, .007, TOYR, sub=1)
    # a flap that keeps the big one in
    f = g.part("flap", (0, .032, .478), dict(kind="open", axis="x", angle=1.35, when="fire"))
    f.cyl(-.046, 0, 0, .005, .092, STEEL, n=8, axis="x")
    f.prism([(-.036, .0), (.036, .0), (.036, .022), (.028, .034), (-.028, .034), (-.036, .022)], .006, TOYY, bev=.0015)
    w = g.part("ball", (0, .0985, .405), dict(kind="slide", by=[0, -.01, .12], back=.5, also=dict(kind="spin", axis="x", idle=0, fire=2)))
    cats_eye(w, .058)
    # the tower
    t = g.part("tower", tuple(MRC), dict(kind="spin", axis="y", idle=.12, fire=1))
    T, H = 3.1, .19
    R = lambda q: .105 - .058 * q
    N = 47
    vs, fs = [], []
    ringp = [(-.021, -.003), (.019, -.003), (.0235, .0015), (.0235, .015), (.019, .015), (.0175, .0035), (-.0165, .0035), (-.018, .008), (-.021, .008)]
    pt = lambda q, u, w: ((R(q) + u) * cos(q * T * 2 * PI), .005 + H * q + w, (R(q) + u) * sin(q * T * 2 * PI))
    k = len(ringp)
    for i in range(N + 1):
        vs += [pt(i / N, u, w) for u, w in ringp]
    for i in range(N):
        fs += [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for j in range(k)]
    fs += [tuple(range(k)), tuple(N * k + j for j in range(k))]
    solid(t, vs, fs, BIRCH, 35)
    M_ = 14
    for i in range(M_):
        q = (i + .5) / M_
        p = pt(q, -.001, .0035 + .0155)
        globe(t, p, .0155, GL[(i * 3) % 5], n=9, k=5)
    # a turned post in the middle, painted in rings, with a cup for the next one
    for mt, pr in ((TOYR, [(.03, -.012), (.03, .012), (.022, .02), (.015, .026)]), (BIRCH, [(.013, .026), (.0115, .06)]), (TOYY, [(.013, .058), (.0175, .063), (.0175, .072), (.013, .077)]), (BIRCH, [(.0115, .076), (.0105, .115)]), (TOYB, [(.012, .113), (.016, .118), (.016, .127), (.012, .132)]), (BIRCH, [(.0105, .131), (.0095, .182)]), (TOYR, [(.0095, .18), (.016, .19), (.031, .206), (.034, .216), (.03, .218), (.0, .204)])):
        t.lathe(0, 0, 0, pr, mt, n=12 if mt is not TOYR else 16)
    globe(t, (0, .2305, 0), .024, GL[2], n=16, k=8)
    # three long nails hold the coils
    for i in range(3):
        a = i * 2 * PI / 3 + .5
        u = lambda R, y: Vector((R * cos(a), y, R * sin(a)))
        nail(t, u(.0665, .222), u(.128, -.004) - u(.0665, .222), .234, .0036, STEEL, n=8)
    x = g.loose("x_ball")
    cats_eye(x, .3, n=16, fine=False)


# ================================================================ Cannonball: a short fat ship's gun on its little wheels, and shot with lit fuses
BRZ = M("c8923c", .32, .55, edge="ffe0a0", vary=.08)
BRZD = M("8f6228", .42, .5, edge="d8ae66", vary=.08)
SEA = M("1f8c84", .34, .08, edge="86dcd2", vary=.06)
SEAD = M("14625f", .42, .08, edge="58aea6")
FOAM = M("d9f1ea", .35, 0, edge="ffffff", vary=.03)
IRONB = M("26282d", .34, .35, edge="7c848e", vary=.1, scale=9)
OXR = M("a8392c", .5, .05, edge="e88a76", vary=.08)
HEMP = M("d9b878", .85, 0, edge="f4e0b0", vary=.12, scale=30)
MAHOG = M("7a3b22", .35, 0, edge="c07a50", vary=.18, scale=10, streak=.2)
SPK = Mat("ffd069", .5, glow=1, wear=0, dirt=0, vary=0)


def rope(m, pts, r, mat, turn=60, k=9):
    """Three strands laid round each other"""
    P = [Vector(p) for p in pts]
    vs, fs, d, u = [], [], 0, None
    for i, p in enumerate(P):
        t = (P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        u = (t.cross(Y if abs(t.y) < .9 else X) if u is None else u - t * u.dot(t)).normalized()
        w = t.cross(u)
        d += (p - P[i - 1]).length if i else 0
        for j in range(k):
            a = 2 * PI * j / k + d * turn
            q = r * (1.08 if j % 3 else .78)
            vs.append(tuple(p + u * q * cos(a) + w * q * sin(a)))
    for i in range(len(P) - 1):
        fs += [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for j in range(k)]
    fs += [tuple(range(k)), tuple((len(P) - 1) * k + j for j in range(k))]
    solid(m, vs, fs, mat, 45)


def shot(m, c, r, n=18, up=(0, 1, 0), lean=(.5, 0, .3), glow=True):
    """An iron ball with a brass collar, a cord fuse in it and a spark on the fuse"""
    c, up, l = Vector(c), Vector(up).normalized(), Vector(lean)
    globe(m, tuple(c), r, IRONB, n=n, k=round(n * .46))
    with aim(m, c + up * r * .93, c + up * r * 2):
        m.lathe(0, 0, 0, [(r * .36, 0), (r * .36, r * .05), (r * .25, r * .13), (r * .2, r * .25), (0, r * .26)], BRZ, n=max(8, n // 2))
    P = curve([c + up * r * 1.1, c + up * r * 1.42, c + up * r * 1.66 + l * r * .28, c + up * r * 1.74 + l * r * .7], 3 if n > 18 else 1)
    m.tube(P, r * .075, HEMP, n=5 if n > 18 else 4)
    if glow:
        m.ball(*P[-1], r * .13, SPK, sub=1)


CBY, CBZ = .072, .18


@fused("kegler+thumper", muzzle=[0, .072, .5], L=dict(p=[0, -.045, .235]), mag=[.03, .2, .16], off=[.19, .06, .1], act=[.1, .12, .02], back=[.1, .12, -.08],
       junk=[[.115, .0, .27], [-.115, .0, .27], [.115, -.01, .0], [-.115, -.01, .0]],
       flash=dict(kind="bloom", col="#ffb04a", size=.75), fx=[dict(kind="spark", at=[0, .24, .15], when="always", col="#ffd070", n=2), dict(kind="smoke", at=[0, .08, .45], when="fire", col="#d8d8d0", n=8), dict(kind="spark", at=[0, .17, .0], when="fire", col="#ffc060", n=5)])
def cannonball(g):
    b = g.body
    # the carriage: cheeks that fall away behind in three waves, and a bed between them
    def cove(z0, y0, z1, y1, n=4):  # a hollow quarter from high to low, the lip hangs over a little
        return [(z0 + .006 * sin(PI * t / n) + (z1 - z0) * (1 - cos(PI / 2 * t / n)), y1 + (y0 - y1) * (1 - sin(PI / 2 * t / n))) for t in range(n + 1)]
    C = [(.345, -.034), (.356, -.02), (.357, .04), (.349, .054), (.335, .06), (.2, .063), (.066, .064)] + cove(.056, .06, .02, .03) + [(-.018, .032)] + cove(-.028, .029, -.06, .004) + [(-.096, .004), (-.104, -.004), (-.106, -.028), (-.096, -.04), (-.02, -.042), (.05, -.04), (.13, -.024), (.23, -.024), (.28, -.04), (.33, -.042)]
    def cheek(s):
        b.prism(C, .022, SEA, x=s * .1, axis="x", bev=.004)
        x = s * .1122
        # a wave let into the side, in brass
        b.tube([(x, .02 + .0055 * math.sin((z - .05) * 62) + (-.004 if z < .06 else 0), z) for z in [.047 + .0172 * k for k in range(17)]], .0026, BRZ, n=3)
        for z, y in ((.334, -.018), (.334, .04), (-.084, -.012)):
            boss(b, x - s * .001, y, z, [(.0078, 0), (.0072, .003), (0, .005)], BRZ, s, n=7)
        # the cap over the pin the gun lies on
        strap(b, curve([(s * .1, .058, .222), (s * .1, .066, .206), (s * .1, .09, .196), (s * .1, .099, .18), (s * .1, .09, .164), (s * .1, .066, .154), (s * .1, .058, .138)], 1), .02, .006, BRZD, k=6)
        boss(b, s * .085, .072, .18, [(.02, .004), (.02, .0285), (.0165, .032), (0, .03)], BRZ, s, n=14)
        # an eye for the rope
        ring(b, (s * .12, .022, .022), (0, .5, 1), .0135, .0042, BRZD, n=10, k=4)
    mirror(cheek)
    b.box(0, -.03, .125, .184, .022, .42, SEAD, bev=.004)
    b.box(0, -.034, .345, .19, .06, .016, SEAD, bev=.004)
    # a wedge under the breech, pulled out to raise the gun
    q = g.part("wedge", (0, -.008, -.03), dict(kind="drop", by=[0, 0, -.05]))
    q.prism([(-.05, 0), (.06, 0), (.06, .012), (-.05, .03)], .07, MAHOG, axis="x", bev=.003)
    q.lathe(0, .015, 0, [(0, -.092), (.013, -.089), (.016, -.08), (.012, -.07), (.006, -.064), (.006, -.05)], BRZ, n=12, axis="z")
    # wheels of oxblood wood in brass tires
    for i, z in enumerate((.3, -.05)):
        b.cyl(-.142, -.05, z, .011, .284, BRZD, n=7, axis="x")
        for s in (1, -1):
            w = g.part("wheel%d%d" % (i, s > 0), (s * .129, -.05, z), dict(kind="spin", axis="x", idle=0, fire=-2))
            R = .05 if i == 0 else .042
            with w.at(0, 0, 0, rz=-s * PI / 2):
                w.lathe(0, 0, 0, [(.0, -.013), (R - .007, -.013), (R - .001, -.013), (R, -.011), (R, .009), (R - .001, .011), (R - .008, .011), (R - .009, .006)], BRZD, n=18)
                w.lathe(0, 0, 0, [(R - .008, .008), (R * .5, .004), (.017, .008), (.0165, .018), (0, .021)], OXR, n=18)
    # the handle is a belaying pin
    d = Vector((0, -.133, -.034)).normalized()
    with aim(b, (0, -.026, .003), Vector((0, -.026, .003)) + d):
        with b.at(0, 0, 0, s=(.9, 1, 1.12)):
            b.lathe(0, 0, 0, [(.025, 0), (.0225, .02), (.0195, .045), (.0215, .09), (.018, .124)], MAHOG, n=12)
            b.lathe(0, 0, 0, [(.0185, .12), (.0225, .1225), (.0225, .1265), (.0195, .129), (.0205, .138), (.014, .151), (0, .1545)], BRZ, n=12)
            b.tube([(.0222 * cos(a), .032 + .0056 * a / (2 * PI), .0222 * sin(a)) for a in [2 * PI * k / 9 for k in range(37)]], .0034, HEMP, n=4)
    trigger(b, .042, -.034, BRZ, None)
    strap(b, curve([(0, -.034, .1), (0, -.06, .1), (0, -.077, .082), (0, -.078, .055), (0, -.064, .028), (0, -.07, .012)], 2), .011, .0045, BRZ, k=6)
    # the gun, which runs back on its bed
    t = g.part("gun", (0, CBY, CBZ), dict(kind="slide", by=[0, 0, -.045], back=.6))
    z = -CBZ
    B = [(.0, z - .1), (.018, z - .096), (.025, z - .083), (.019, z - .066), (.015, z - .052), (.044, z - .044), (.074, z - .028), (.092, z - .008), (.0965, z + .006), (.0965, z + .02), (.0915, z + .024), (.0915, z + .078), (.096, z + .082), (.096, z + .095), (.087, z + .1), (.0775, z + .199), (.083, z + .204), (.083, z + .214), (.076, z + .218), (.0735, z + .262), (.0785, z + .3), (.091, z + .331), (.1, z + .345), (.108, z + .348), (.11, z + .356), (.108, z + .366), (.098, z + .37), (.0885, z + .368), (.086, z + .33), (0, z + .29)]
    t.lathe(0, 0, 0, B, BRZ, n=24, axis="z", soft=36)
    # a sea round its waist: green enamel, and crests that chase each other
    rad = lambda q: .0913 + (.0815 - .0913) * (q - .098) / .102
    t.lathe(0, 0, 0, [(.088, z + .1), (rad(.104) + .0008, z + .104), (rad(.196) + .0008, z + .196), (.0775, z + .1985)], SEA, n=24, axis="z")
    for k in range(7):
        a0 = PI * (-.12 + 1.24 * k / 7)
        P = []
        for u, v in ((-.1, .0), (.35, .06), (.66, .34), (.8, .74), (1.08, 1.), (1.3, .84), (1.22, .6), (1.04, .64)):
            a = a0 + u * PI * 1.24 / 7
            v = .11 + .068 * v
            q = rad(v) + .0024
            P.append((q * cos(a), q * sin(a), z + v))
        t.tube(curve(P, 2), .0062, FOAM, n=3, r2=.003)
    # shot on a brass garland, ready to hand
    top = .0905
    for c in ((.036, .0), (-.036, .0), (0, .0615)):
        ring(t, (c[0], top + .007, z + .118 + c[1]), (0, 1, 0), .0255, .0045, BRZD, n=12, k=4)
    for i, c in enumerate(((.036, .118, .118), (-.036, .118, .118), (0, .118, .1795), (0, .1735, .1385))):
        shot(t, (c[0], c[1], z + c[2]), .0355, n=13, lean=((.6, 0, -.4), (-.6, 0, -.4), (0, 0, .8), (.35, 0, .4))[i], glow=i == 3)
    # rope: twice round the neck, and one thick bight behind that holds the gun to its carriage
    for q in (.227, .2405, .254):
        t.torus(0, 0, z + q, .0775 - (q - .227) * .06, .0066, HEMP, n=20, k=4, axis="z")
    R = curve([(.12, .022, .02), (.126, .012, -.02), (.12, .02, -.08), (.09, .05, -.115), (.045, .07, -.1), (.0, .076, -.082)], 3)
    R += [(-x, y, q) for x, y, q in R[-2::-1]]
    rope(b, R, .0088, HEMP, turn=70, k=9)
    # the lock: a brass cock with a burning match, that drops on the touch hole
    t.box(.0, .09, z + .012, .03, .014, .03, BRZD, bev=.003)
    t.cyl(0, .1, z + .034, .0065, .006, BRZD, n=6)
    k = g.part("cock", (0, CBY + .101, .0), dict(kind="swing", axis="x", angle=.5, time=.25, also=dict(kind="slide", by=[0, 0, -.045], back=.6)))
    k.cyl(-.019, 0, 0, .008, .038, BRZ, n=8, axis="x")
    strap(k, curve([(0, 0, 0), (0, .02, -.012), (0, .042, -.012), (0, .056, .003), (0, .054, .018)], 2), .009, keys((0, .012), (1, .007)), BRZ, k=8)
    k.tube([(0, .064, .012), (0, .054, .02), (0, .045, .027)], .0042, HEMP, n=6)
    k.ball(0, .043, .0285, .0058, SPK, sub=1)
    w = g.part("ball", (0, CBY, .375), dict(kind="slide", by=[0, 0, .14], back=.7))
    shot(w, (0, 0, 0), .083, n=22, up=(0, .8, .6), lean=(.5, .1, .5))
    x = g.loose("x_ball")
    shot(x, (0, 0, 0), .3, n=20)
