"""Fused guns that lob: a storm in a tin, a mail box that shoots parcels, a popcorn cart, a front door with its knocker, a rack of rockets on a crescent moon."""
import fused_loose as loose
from fuse_lib import *


def ringband(m, R, th, lo, hi, mat, n=40, y=0., soft=50, faces=(0, 1, 2)):
    """A sleeve round the barrel's axis at height y. lo(a), hi(a): where it begins and ends along Z at angle a (0 is the left side, a quarter turn is the top)"""
    vs, fs = [], []
    for i in range(n):
        a = 2 * PI * i / n
        c, s, l, h = cos(a), sin(a), lo(a), hi(a)
        vs += [(q * c, y + q * s, z) for q, z in ((R, l), (R + th, l), (R + th, h), (R, h))]
    for i in range(n):
        p, q = i * 4, (i + 1) % n * 4
        for j in faces:  # the side that lies on the body is left out
            fs.append((p + j, q + j, q + j + 1, p + j + 1))
    m.faces(vs, fs, mat, soft)


def onround(m, R, th, pts, mat, a0=0., y=0., s=1, bev=0., soft=30, flat=False):
    """A flat figure laid on a round body. pts: (along Z, up the side) round it, s: 1 for the left side, -1 for the right"""
    n = len(pts)
    if flat:  # printed on
        P = [(s * (R + th) * cos(a0 + u / R), y + (R + th) * sin(a0 + u / R), z) for z, u in pts]
        a, b, c = map(Vector, (P[0], P[n // 3], P[2 * n // 3]))
        out = (b - a).cross(c - a).dot(Vector((s * cos(a0), sin(a0), 0))) > 0
        m.faces(P, [tuple(range(n)) if out else tuple(range(n))[::-1]], mat, soft)
        return
    vs = []
    for q in (R + th, R - .002):
        for z, u in pts:
            a = a0 + u / R
            vs.append((s * q * cos(a), y + q * sin(a), z))
    fs = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    solid(m, vs, fs, mat, soft, bev)


def star(r, k=.42, n=5, a0=PI / 2, c=(0, 0)):
    return [(c[0] + (r if i % 2 == 0 else r * k) * cos(a0 + PI * i / n), c[1] + (r if i % 2 == 0 else r * k) * sin(a0 + PI * i / n)) for i in range(2 * n)]


# ================================================================ Storm in a Can: a preserves tin opened with its key, and there is weather in it
TIN = M("b7c0c4", .34, .5, edge="f2f7f8")
TIN_D = M("7d888f", .4, .5, edge="c4ced2")
NAVY = M("27406e", .34, .05, edge="8fa8d8")
LEMON = M("eccb45", .36, .05, edge="fff3b0")
FOAM = M("eef0e6", .45, 0, edge="ffffff")
LACQ = M("c99a3e", .36, .45, edge="ffe0a0")
SEA = M("4f7fb0", .4, .05, edge="b8d6f0")
STORM = Mat("234a94", .15, .1, glow=.22, wear=0, dirt=0, vary=.12, scale=14, ao=.3)
STORM_L = Mat("9fdcff", .4, glow=.9, wear=0, dirt=0, vary=.04)
STORM_W = Mat("e9fbff", .4, glow=1, wear=0, dirt=0, vary=0)
CAN = dict(R=.1, y=.052, z0=.068, z1=.288)


@fused("arcrod+thumper", muzzle=[0, .052, .4], sight=[0, .222, .02], L=dict(p=[0, -.107, .185]), butt=[0, -.012, -.3],
       mag=[.1, .06, .29], off=[.18, -.02, .14], act=[.115, .172, .235], turn=.03, junk=[[.098, .03, .1], [-.098, .05, .24], [-.07, -.02, .12], [.0, .035, -.1]],
       flash=dict(kind="bloom", col="#8fd4ff", size=.62), fx=[dict(kind="arc", at=[.08, .1, .36], to=[-.08, .0, .36], when="fire", col="#a8e2ff", n=7), dict(kind="arc", at=[.05, .11, .33], to=[-.03, .1, .35], when="always", col="#8fd0ff", n=1), dict(kind="smoke", at=[0, .06, .36], when="fire", col="#8fa3c4", n=5)])
def storm_in_a_can(g):
    b = g.body
    R, cy, z0, z1 = CAN["R"], CAN["y"], CAN["z0"], CAN["z1"]
    # the tin: pressed rings at both ends, gold lacquer inside
    P = [(0, z0 + .006), (.07, z0 + .006), (.074, z0 + .001), (.09, z0 + .003), (R, z0 + .0015), (R + .005, z0 + .005), (R + .0035, z0 + .01), (R - .001, z0 + .012)]
    for z in (z0 + .02, z1 - .024):
        P += [(R, z - .005), (R + .0035, z), (R, z + .005)]
    P += [(R, z1 - .008), (R + .0055, z1 - .002), (R + .003, z1 + .004), (R - .004, z1 + .003)]
    b.lathe(0, cy, 0, P, TIN, n=28, axis="z", soft=40)
    b.lathe(0, cy, 0, [(R - .004, z1 + .003), (R - .008, z1 - .004), (R - .008, z1 - .07), (0, z1 - .074)], LACQ, n=22, axis="z", soft=40)
    # the label: a sea that runs toward the lid
    K = 6
    def crest(a, A):
        t = (a * K / (2 * PI) + .25) % 1
        return A * ((t / .75) ** 2.2 if t < .75 else (.5 + .5 * cos(PI * (t - .75) / .25)))
    ringband(b, R - .001, .0022, lambda a: z0 + .034, lambda a: .172 + crest(a, .056), NAVY, n=60, y=cy, soft=30, faces=(1,))
    ringband(b, R - .001, .0036, lambda a: .168 + crest(a, .056), lambda a: .176 + crest(a, .058), FOAM, n=60, y=cy, soft=30)
    # every crest curls over
    for k in range(K):
        a = 2 * PI * (k + .5) / K
        pts = []
        for i in range(9):
            q, r = -.2 - .68 * i, .0165 - .0017 * i
            u, z = .008 + r * sin(q + 1.3), .2235 + r * cos(q + 1.3)
            pts.append(((R + .001) * cos(a + u / R), cy + (R + .001) * sin(a + u / R), z))
        b.tube(pts, .0042, FOAM, n=4, r2=.0024)
    ringband(b, R - .001, .0042, lambda a: z0 + .031, lambda a: z0 + .037, LEMON, n=28, y=cy)
    # a stroke of lightning on each side
    B = [(.108, .046), (.166, .012), (.15, .002), (.196, -.042), (.126, -.012), (.142, .0), (.108, .016)][::-1]
    mirror(lambda s: onround(b, R, .006, B, LEMON, .12, cy, s, bev=.0012))
    # neck and grip
    def neck(t):
        t.cyl(0, cy - .012, z0 - .012, .052, .018, NAVY, n=28, axis="z", bev=.004)
        t.rod((0, .034, z0 - .004), (0, .012, -.03), .038, NAVY, 18, r2=.021)
        strap(t, curve([(0, .02, .012), (0, -.03, -.008), (0, -.08, -.024), (0, -.12, -.037)]), keys((0, .034), (.6, .031), (1, .034)), keys((0, .058), (.45, .043), (.8, .039), (1, .045)), NAVY)
        t.rod((0, .012, -.02), (0, .006, -.066), .017, NAVY, 14, r2=.0125)
    cast(b, NAVY, neck, voxel=.0036, tris=720)
    for k in range(4):
        y = -.043 - .018 * k
        strap(b, [(0, y + .002, -.0125 - .0057 * k), (0, y - .002, -.0137 - .0057 * k)], .0352, .0462 - .001 * k, TIN, k=12)
    strap(b, [(0, -.118, -.0364), (0, -.127, -.0392)], keys((0, .038), (1, .034)), keys((0, .049), (1, .044)), LEMON, k=12)
    trigger(b, .028, -.006, LEMON, TIN_D, z1=.078, low=-.058)
    # its key is the stock: a slit shank, and the bow that lies in the shoulder
    b.lathe(0, .007, -.062, [(.0, 0), (.0165, 0), (.018, -.004), (.0165, -.012), (.012, -.014)][::-1], TIN, n=16, axis="z")
    cut(b, LEMON, lambda t: strap(t, [(0, .0065, -.066), (0, .003, -.12), (0, -.003, -.185)], keys((0, .017), (1, .02)), keys((0, .019), (1, .024)), LEMON, k=12), lambda t: t.box(0, -.004, -.108, .05, .009, .052, HOLE, bev=0, rx=-.05), bev=.0008)
    bow = curve([(0, .004, -.178), (0, .035, -.186), (0, .066, -.212), (0, .072, -.25), (0, .052, -.286), (0, -.012, -.303), (0, -.074, -.292), (0, -.1, -.258), (0, -.088, -.216), (0, -.048, -.188), (0, -.01, -.178)], 3)
    strap(b, bow, keys((0, .019), (.45, .03), (.6, .03), (1, .019)), keys((0, .018), (.5, .0145), (1, .018)), LEMON, k=10)
    # a shoulder pad laced on the bow
    strap(b, bow[11:20], .034, .021, NAVY, k=10)
    for i in (12, 18):
        q, d = Vector(bow[i]), (Vector(bow[i + 1]) - Vector(bow[i - 1])).normalized()
        strap(b, [q - d * .002, q + d * .002], .0365, .0235, TIN, k=10)
    # the front hand holds a rolled umbrella by its middle
    with b.at(0, 0, .185):
        b.lathe(0, 0, 0, [(0, -.17), (.004, -.169), (.004, -.156), (.011, -.154), (.0165, -.146), (.019, -.115), (.0178, -.085), (.0155, -.066)], NAVY, n=16)
        b.lathe(0, 0, 0, [(.0155, -.068), (.0205, -.066), (.0205, -.058), (.024, -.055), (.036, -.044), (.036, -.036)], TIN, n=18)
        for k in range(3):
            q = 2 * PI * k / 3
            b.tube([(.0185 * sin(q + t * 2.6), -.072 - .072 * t, .0185 * cos(q + t * 2.6)) for t in [i / 9 for i in range(10)]], .0022, SEA, n=4)
        b.torus(0, -.118, 0, .0192, .0022, LEMON, n=16, k=5)
    # the lid, rolled up on its key
    c = Vector((0, .174, .246))
    roll = [(z1 - .001, cy + R - .001), (z1 + .003, cy + R + .009)] + [(c.z + (.034 - .0062 * t) * cos(-.25 + 2 * PI * t), c.y + (.034 - .0062 * t) * sin(-.25 + 2 * PI * t)) for t in [i / 15 for i in range(1, 46)]]
    side_loft(b, roll, [(-.066, -.0016), (.066, -.0016), (.066, .0016), (-.066, .0016)], TIN, soft=30)
    # weather glass: a round face that leans out on the right
    n = Vector((-.62, .78, -.12)).normalized()
    p = Vector((0, cy, .15)) + n * R
    with aim(b, p, p + n):
        b.lathe(0, 0, 0, [(.028, -.012), (.028, .004), (.033, .006), (.034, .013), (.031, .017), (.0275, .016), (.026, .0135), (0, .0135)], LACQ, n=20)
        b.cyl(0, .0128, 0, .0262, .0012, FOAM, n=20)
        for k in range(7):
            q = -2.1 + .7 * k
            b.box(.0205 * sin(q), .0138, .0205 * cos(q), .0016 if k % 3 else .003, .0008, .006, NAVY, bev=0, ry=q)
    h = g.part("needle", tuple(p + n * .0155), dict(kind="tick", axis=[round(v, 3) for v in n], angle=.5, time=1.7))
    with aim(h, (0, 0, 0), n):
        h.prism([(-.0022, -.007), (.0022, -.007), (.0008, .019), (-.0008, .019)], .0012, LEMON, axis="y", bev=0)
        h.cyl(0, 0, 0, .004, .003, LACQ, n=10)
    # a weathercock on the left
    q = Vector((.62, .78, -.06)).normalized()
    p = Vector((0, cy, .15)) + q * R
    b.lathe(p.x, p.y - .008, p.z, [(.016, 0), (.0155, .01), (.008, .014), (.0042, .018), (.0034, .03), (.0062, .033), (.0034, .036), (.003, .05)], LACQ, n=12)
    for k in range(4):
        d = Vector((sin(k * PI / 2 + .785), 0, cos(k * PI / 2 + .785)))
        o = p + Vector((0, .0255, 0))
        b.rod(o, o + d * .02, .0015, LACQ, 5)
        b.ball(*(o + d * .021), .0034, LACQ, sub=1)
    w = g.part("cock", tuple(p + Vector((0, .044, 0))), dict(kind="spin", axis="y", idle=.13, fire=3))
    w.rod((0, .004, -.034), (0, .004, .034), .002, LACQ, 6)
    w.prism([(.033, -.004), (.05, .004), (.033, .012)], .003, LACQ, axis="x", bev=.0006)
    w.prism([(-.045, -.005), (-.03, -.001), (-.03, .009), (-.045, .013), (-.039, .004)], .003, LACQ, axis="x", bev=.0006)
    C = [(-.006, .003), (.004, .003), (.014, .013), (.0185, .025), (.017, .035), (.021, .042), (.031, .043), (.023, .049), (.02, .058), (.012, .056), (.007, .046), (.001, .036), (-.01, .032), (-.018, .045), (-.03, .058), (-.045, .054), (-.05, .036), (-.04, .042), (-.033, .037), (-.036, .024), (-.028, .028), (-.021, .014)]
    w.prism(C, .006, LEMON, axis="x", bev=.0014)
    # three copper fingers hold the weather
    for k in range(3):
        a = PI / 2 + PI / 3 + k * 2 * PI / 3
        F = curve([(.088, .235), (.09, .29), (.088, .325), (.072, .356), (.052, .372), (.04, .375)], 2)
        strap(b, [(r * cos(a), cy + r * sin(a), z) for r, z in F], keys((0, .02), (.6, .013), (1, .009)), keys((0, .007), (1, .006)), COPPER, side=(-sin(a), cos(a), 0), k=6)
        b.ball(.038 * cos(a), cy + .038 * sin(a), .376, .008, COPPER, sub=1)
    with b.at(0, cy, 0):
        helix(b, .088, .0042, z1 - .045, z1 - .006, 1, COPPER, per=20, n=4)
    # the weather itself
    s = g.part("storm", (0, cy, .285), dict(kind="slide", by=[0, 0, -.045], back=.45, also=dict(kind="spin", axis="z", idle=.22, fire=4)))
    s.lathe(0, 0, 0, [(.068 * sin(PI * i / 11), -.068 * cos(PI * i / 11)) for i in range(2, 12)], STORM, n=26, axis="z", soft=80)
    for k in range(3):
        T = [i / 12 for i in range(13)]
        for m_, ph, r, r2, len_ in ((STORM_L, 0, .0085, .001, 1.), (STORM_W, .7, .005, .001, .8)):
            pts = []
            for t in T:
                e = .12 + 1.32 * t * len_
                q = 2 * PI * k / 3 + ph + 2.7 * t * len_
                th = .0685 - .35 * (r + (r2 - r) * t)
                pts.append((th * sin(e) * cos(q), th * sin(e) * sin(q), th * cos(e)))
            s.tube(pts, r, m_, n=4, r2=r2)
    s.ball(0, 0, .066, .009, STORM_W, sub=1)
    # the small key in the roll, a quarter turn with every shot
    k = g.part("key", tuple(c), dict(kind="step", axis="x", angle=.8, time=.3))
    k.cyl(-.076, 0, 0, .0065, .17, LEMON, n=10, axis="x")
    k.tube(curve([(.09, 0, .0), (.1, 0, .012), (.106, 0, .026), (.122, 0, .03), (.134, 0, .018), (.137, 0, 0), (.134, 0, -.018), (.122, 0, -.03), (.106, 0, -.026), (.1, 0, -.012), (.09, 0, 0)], 2)[:-1], .0045, LEMON, n=6, closed=True)
    loose.storm(g.loose("x_bomb"), STORM, STORM_L, STORM_W)


# ================================================================ Postman: a pillar box on its side, with two post horns for a bow
MAIL = M("eeb42c", .3, .06, edge="ffe49a")
COACH = M("2c3038", .3, .15, edge="8d95a0")
HORN = M("d9a748", .3, .55, edge="fff0b8")
TAN = M("a8683a", .6, 0, vary=.12, scale=12, edge="dca873")
KRAFT = M("bd935c", .85, 0, vary=.08, scale=14, edge="d8b382")
TWINE = M("f4ead0", .85, 0, wear=0)
SEALING = M("c8342c", .5, 0, edge="f08a78")
AIR = M("5f93c4", .7, 0)
LETTER = M("f3ecd8", .8, 0, vary=.04)


@fused("crossbow+thumper", muzzle=[0, .072, .3], sight=[0, .152, .0], L=dict(p=[0, -.03, .135]), butt=[0, .045, -.375],
       act=[0, .125, .13], back=[0, .125, .03], mag=[0, .14, .09], off=[.12, .12, -.05], junk=[[.066, .05, -.13], [-.066, .05, -.2], [.07, .02, .15], [-.05, .1, -.05]],
       flash=dict(kind="bloom", col="#ffd98a", size=.42), fx=[dict(kind="smoke", at=[0, .07, .27], when="fire", col="#e6d6b4", n=5), dict(kind="spark", at=[0, .07, .27], when="fire", col="#ffcf70", n=4)])
def postman(g):
    b = g.body
    cy, R, q0 = .045, .066, .0425
    # the box, with the trench the parcel lies in open at both sides for the string
    P = [(0, -.29), (R + .002, -.29), (R + .004, -.284), (R + .002, -.276), (R, -.272), (R, -.074), (R + .0035, -.067), (R, -.06), (R, .168), (0, .168)]
    def away(t):
        t.box(0, .0275, .0925, 2 * q0, .12, .125, MAIL, bev=0)
        t.box(0, .0275, .19, 2 * q0, .087, .1, MAIL, bev=0)
        for s in (-1, 1):
            t.box(s * .07, .06, .0885, .07, .08, .125, MAIL, bev=0)
    cut(b, MAIL, lambda t: t.lathe(0, cy, 0, P, MAIL, n=28, axis="z"), away, bev=.0012, soft=40)
    # black cap with its overhang, open in front
    C = [(0, .16), (.074, .16), (.083, .164), (.086, .171), (.086, .184), (.082, .191), (.078, .204), (.069, .221), (.055, .231), (.03, .235), (0, .235)]
    cut(b, COACH, lambda t: t.lathe(0, cy, 0, C, COACH, n=28, axis="z"), lambda t: t.box(0, .0275, .2, 2 * q0, .087, .14, COACH, bev=0), bev=.0015, soft=40)
    b.torus(0, cy, .1605, .078, .004, HORN, n=24, k=4, axis="z")
    # the mouth: a square brass frame under a little hood
    cut(b, HORN, lambda t: t.box(0, .0205, .218, .1, .101, .046, HORN, bev=0), lambda t: t.box(0, .0275, .218, 2 * q0, .087, .08, HORN, bev=0), bev=.0014)
    b.prism([(.192, .1215), (.243, .1215), (.25, .1185), (.251, .1215), (.236, .131), (.192, .134)][::-1], .106, COACH, axis="x", bev=.0015)
    b.torus(0, cy, .191, .0815, .0022, HORN, n=24, k=4, axis="z")
    # the foot of the box goes into the shoulder
    b.lathe(0, cy, 0, [(0, -.342), (.05, -.342), (.07, -.34), (.076, -.335), (.078, -.328), (.078, -.303), (.074, -.297), (.0715, -.289), (.069, -.284)], COACH, n=24, axis="z", soft=40)
    b.torus(0, cy, -.2885, .0708, .0032, HORN, n=24, k=4, axis="z")
    b.lathe(0, cy, -.3405, [(0, -.0035), (.026, -.0035), (.028, -.005), (.032, -.004), (.033, 0)], HORN, n=20, axis="z")
    b.cyl(0, cy + .006, -.3452, .0055, .002, HOLE, n=10, axis="z")
    b.box(0, cy - .012, -.3442, .0042, .018, .002, HOLE, bev=0)
    # its door on the left and right: a raised panel, hinges, a slot with a hood, the hours
    def flank(s):
        D = [(-.262, -.022), (-.262, .004), (-.262, .03), (-.255, .037), (-.11, .037), (-.103, .03), (-.103, .004), (-.103, -.022), (-.11, -.029), (-.255, -.029)]
        for (z0, u0), (z1, u1) in zip(D, D[1:] + D[:1]):
            k = [(R + .0008) * cos(u / R) for u in (u0, u1)], [(R + .0008) * sin(u / R) for u in (u0, u1)]
            b.rod((s * k[0][0], cy + k[1][0], z0), (s * k[0][1], cy + k[1][1], z1), .0016, HORN, 4)
        onround(b, R, .0022, [(-.245, -.016), (-.195, -.016), (-.195, .024), (-.245, .024)][::-1], LETTER, 0, cy, s, bev=.0006)
        onround(b, R, .003, [(-.241, .015), (-.199, .015), (-.199, .02), (-.241, .02)][::-1], SEALING, 0, cy, s)
        for k in range(3):
            onround(b, R, .003, [(-.24, -.01 + .0075 * k), (-.205 - .006 * k, -.01 + .0075 * k), (-.205 - .006 * k, -.0075 + .0075 * k), (-.24, -.0075 + .0075 * k)][::-1], COACH, 0, cy, s)
        # a small post horn in brass
        z, u = -.147, .004
        pts = [(z + .03, u + .008), (z + .012, u + .013), (z - .008, u + .012), (z - .018, u + .001), (z - .01, u - .01), (z + .004, u - .01), (z + .011, u), (z + .004, u + .009), (z - .01, u + .011), (z - .024, u + .014)]
        b.tube([(s * (R + .0015) * cos(v / R), cy + (R + .0015) * sin(v / R), w) for w, v in line(pts, 2)], .0024, HORN, n=5, r2=.0016)
        onround(b, R, .0038, [(z + .024, u + .006), (z + .036, u + .0005), (z + .037, u + .015), (z + .024, u + .0105)][::-1], HORN, 0, cy, s)
    mirror(flank)
    # rails along the trench
    for s in (-1, 1):
        b.box(s * .0535, .0575, .0895, .021, .005, .127, HORN, bev=.0012)
    b.box(0, .0265, .1, .084, .002, .14, HORN, bev=0)
    # grip: harness leather, sewn at the back
    def grip(t):
        strap(t, curve([(0, .0, -.004), (0, -.04, -.018), (0, -.085, -.034), (0, -.122, -.046)]), keys((0, .037), (.5, .033), (1, .036)), keys((0, .058), (.4, .045), (.8, .04), (1, .047)), TAN)
    cast(b, TAN, grip, voxel=.0036, tris=420)
    for k in range(6):
        y = -.032 - .0145 * k
        b.rod((-.004, y, -.0382 - .0052 * k + .002 * (k < 1)), (.004, y - .005, -.0385 - .0052 * k + .002 * (k < 1)), .0014, TWINE, 4)
    strap(b, [(0, -.119, -.0448), (0, -.129, -.0484)], keys((0, .04), (1, .036)), keys((0, .051), (1, .046)), COACH, k=12)
    strap(b, [(0, -.012, -.007), (0, -.02, -.0095)], .041, .061, COACH, k=12)
    trigger(b, .032, -.014, HORN, COACH, z1=.082, low=-.066)
    # where the front hand lies: a leather saddle, buckled under the box
    loft(b, [(0, .003, .072, .054, .026), (0, .0, .082, .057, .03), (0, -.002, .115, .057, .032), (0, .0, .148, .057, .03), (0, .003, .157, .054, .026)], TAN, n=18, step=2)
    for z in (.086, .143):
        loft(b, [(0, -.001, z - .005, .0585, .0325), (0, -.001, z + .005, .0585, .0325)], COACH, n=18, step=1)
    # the last round of letters, strapped under the stock
    with b.at(0, -.024, -.2, rx=.0):
        for k, (m_, dx, a, L) in enumerate(((LETTER, 0, .02, .118), (AIR, .002, -.05, .104), (LETTER, -.002, .06, .112), (KRAFT, .001, -.02, .12), (LETTER, 0, .03, .1))):
            b.box(dx, -.0085 * k - .008, .002 * k, .068 - .003 * k, .0072, L, m_, bev=.0012, ry=a)
        b.box(.012, -.044, -.018, .016, .0012, .02, SEALING, bev=0, ry=.03)
        for z in (-.036, .036):
            strap(b, [(-.0395, .016, z), (-.04, -.008, z), (-.036, -.038, z), (-.03, -.0465, z), (.03, -.0465, z), (.036, -.038, z), (.04, -.008, z), (.0395, .016, z)], .013, .0036, TAN, side=Z, k=6)
        strap(b, [(-.013, -.049, .036), (.013, -.049, .036)], .018, .0032, HORN, side=Z, k=6)
    # sights
    b.box(0, .108, -.068, .012, .036, .006, HORN, bev=.0015)
    ring(b, (0, .152, -.068), Z, .009, .0022, HORN, n=14, k=5)
    b.rod((0, .126, .178), (0, .147, .178), .0026, HORN, 6)
    b.ball(0, .15, .178, .005, HORN, sub=1)
    # two post horns
    TIP = Vector((.262, .078 + .42 * .2, .098))
    def limb(s):
        A = [(.062, .058, .15), (.105, .06, .183), (.16, .062, .197), (.206, .062, .18), (.224, .064, .14), (.202, .067, .106), (.164, .071, .106), (.146, .076, .14), (.164, .08, .176), (.205, .081, .183), (.243, .08, .15), (.264, .078, .1), (.274, .077, .058)]
        A = [(s * x, y + .42 * (x - .062), z) for x, y, z in A]
        n = len(A) - 1
        b.tube(curve(A, 3), .0082, HORN, n=6, r2=.0105)
        e, d = Vector(A[-1]), (Vector(A[-1]) - Vector(A[-2])).normalized()
        with aim(b, e, e + d):
            b.lathe(0, -.004, 0, [(.0105, 0), (.0125, .012), (.0175, .026), (.028, .039), (.038, .046), (.0395, .049), (.036, .0485), (.024, .04), (.013, .026), (0, .018)], HORN, n=16)
            b.torus(0, .001, 0, .0118, .0026, COACH, n=12, k=4)
        # a cord bound round both turns, and the socket
        b.rod((s * .176, .104, .184), (s * .176, .134, .184), .0135, TAN, 8)
        a, c = Vector((s * .05, .053, .14)), Vector((s * .088, .069, .171))
        with aim(b, a, c):
            b.lathe(0, 0, 0, [(.019, 0), (.019, .012), (.0155, .02), (.0155, .036), (.0175, .038), (.0175, .044), (.009, .046)], COACH, n=12)
    mirror(limb)
    # the string
    nock = Vector((0, .0735, .0335))
    for s in (-1, 1):
        t = Vector((s * TIP.x, TIP.y, TIP.z))
        w = g.part("string_l" if s > 0 else "string_r", tuple(t), dict(kind="swing", axis="y", angle=s * .23, time=.24))
        v = nock - t
        w.rod((0, 0, 0), v, .0024, TWINE, 5)
        e = v.normalized()
        w.rod(e * -.002, e * .05, .0042, SEALING, 6)
        w.rod(v - e * .032, v, .004, SEALING, 6)
        with aim(w, (0, 0, 0), (s * .1, 0, -.42)):
            w.torus(0, 0, 0, .0125, .0028, TWINE, n=12, k=4)
    # the parcel
    q = g.part("parcel", (0, .0735, .082), dict(kind="slide", by=[0, 0, .11], back=.5))
    q.box(0, -.04, 0, .08, .08, .078, KRAFT, bev=.0035)
    q.box(0, .0385, 0, .0805, .0022, .003, TWINE, bev=0)
    for d in (0, 1):
        a = .0405
        if d:
            q.box(0, .0397, 0, .0036, .0024, .08, TWINE, bev=0)
            q.box(0, -.04, -.0395, .0036, .08, .0024, TWINE, bev=0)
            q.box(0, -.04, .0395, .0036, .08, .0024, TWINE, bev=0)
        else:
            q.box(0, .0397, 0, .081, .0024, .0036, TWINE, bev=0)
            for s in (-1, 1):
                q.box(s * .0402, -.04, 0, .0024, .08, .0036, TWINE, bev=0)
    for s in (-1, 1):
        q.tube(curve([(0, .042, 0), (s * .013, .047, .007), (s * .024, .0445, .004), (s * .018, .0425, -.005), (0, .042, 0)], 3)[:-1], .0019, TWINE, n=4, closed=True)
        q.rod((0, .043, 0), (s * .012, .0425, -.022), .0017, TWINE, 4)
    q.ball(0, .0425, 0, .0045, SEALING, sub=1, s=(1, .6, 1))
    q.box(.024, .0398, .023, .017, .0012, .02, SEALING, bev=0)
    q.box(.024, .0403, .023, .011, .0012, .014, LETTER, bev=0)
    q.box(-.02, .0398, .02, .026, .0012, .016, LETTER, bev=0)
    # the mail flap swings up as it leaves
    f = g.part("flap", (0, .1115, .2445), dict(kind="swing", axis="x", angle=-1.7, time=.4))
    f.cyl(-.043, 0, 0, .004, .086, HORN, n=8, axis="x")
    f.box(0, -.087, .0005, .083, .086, .005, MAIL, bev=.0015)
    f.box(0, -.0805, .0035, .07, .0735, .003, COACH, bev=.001)
    pts = [(.022, -.03), (.006, -.022), (-.012, -.025), (-.021, -.042), (-.012, -.057), (.004, -.057), (.013, -.044), (.005, -.031), (-.012, -.028), (-.024, -.022)]
    f.tube([(x, y - .001, .0072) for x, y in line(pts, 3)], .0032, HORN, n=5, r2=.0022)
    f.prism([(.016, -.031), (.028, -.041), (.031, -.02), (.017, -.026)][::1], .004, HORN, z=.0072, axis="z", bev=.0008)
    f.box(0, -.0765, .006, .03, .006, .008, HORN, bev=.0015)


# ================================================================ Popcorn: a fair cart that pops nails
CHERRY = M("cf3b34", .3, .04, edge="ff9c8c")
BUTTER = M("f3e6bd", .4, 0, edge="fffbe8")
GILT = M("dcab4e", .32, .55, edge="fff0b8")
CORN = M("fff3d0", .8, 0, vary=.05, wear=0, ao=.5, glow=.14)
CORN_Y = M("f6cf58", .7, 0, vary=.08, wear=0, ao=.5, glow=.1)
CLOTH_R = M("cc3a35", .75, 0, vary=.05, wear=0)
CLOTH_W = M("f6ecd2", .75, 0, vary=.04, wear=0)
BRIGHT = M("c3ccd2", .28, .6, edge="ffffff", wear=.2)
LAMP = Mat("ffc861", .5, glow=.75, wear=0, dirt=0, vary=.03)
PANE = Mat("ffe2a0", .3, .1, glow=.3, wear=0, dirt=0, vary=.03, ao=.35)


def popped(m, p, r, seed, mat=None):
    """One popped kernel: a few round lobes about a yellow heart"""
    p, a = Vector(p), seed * 2.4
    for k in range(3):
        q = a + k * 2.09
        d = Vector((cos(q), .35 * sin(seed * 1.7 + k * 2), sin(q))) * r * .52
        m.ball(*(p + d), r * (.68 - .07 * ((seed + k) % 3)), mat or CORN, sub=1)
    m.ball(p.x, p.y + r * .5, p.z, r * .55, CORN_Y if seed % 3 == 0 else CORN, sub=1)


@fused("nailer+thumper", muzzle=[0, .042, .33], sight=[-.052, .222, .0], L=dict(p=[0, -.062, .128]),
       mag=[0, -.1, .128], off=[.03, -.2, .05], act=[.065, .02, .02], junk=[[.067, .015, .02], [-.067, .015, .13], [0, .002, -.1], [-.03, .19, .13]],
       flash=dict(kind="spit", col="#ffe9b0", size=.36), fx=[dict(kind="spark", at=[0, .042, .33], when="fire", col="#ffd98a", n=4), dict(kind="ember", at=[0, .1, .05], when="fire", col="#fff0c8", n=4), dict(kind="steam", at=[0, .15, .05], when="reload", col="#fff4dc", n=5)])
def popcorn(g):
    b = g.body
    z0, z1, hx, yb, yt, zm = -.075, .185, .06, .04, .143, .055
    # the cabinet: red enamel with a cream panel let in
    def cab(t):
        t.box(0, -.004, zm, .112, .042, .252, CHERRY, bev=.008)
        t.box(0, -.014, zm + .012, .092, .02, .2, CHERRY, bev=.006)
        t.rod((0, .01, .0), (0, -.012, -.004), .024, CHERRY, 14)
    cast(b, CHERRY, cab, voxel=.004, smooth=4, tris=620)
    b.box(0, yb - .004, zm, .132, .009, .272, GILT, bev=.003)
    b.box(0, yb + .0046, zm, .118, .002, .256, CORN_Y, bev=0)
    def flank(s):
        E = [(zm + .098 * u, .0165 + .0135 * w) for u, w in oval(1, 1, 16, 3.2)]
        b.prism(E, .003, BUTTER, x=s * .0565, axis="x", bev=.0008)
        for z, r in ((zm, .0125), (zm - .045, .008), (zm + .045, .008)):
            b.prism([(z + u, .0165 + w) for u, w in star(r)], .003, CHERRY, x=s * .0585, axis="x", bev=0)
        # posts, with a pane shining between them
        for z in (z0 + .012, z1 - .012):
            b.lathe(s * hx, yb + .004, z, [(.0072, 0), (.0072, .006), (.0042, .009), (.0036, .046), (.0056, .05), (.0036, .054), (.0036, .092), (.007, .096), (.007, .101)], GILT, n=7)
        for z, w in ((-.035, .007), (-.02, .003), (.12, .006)):
            b.faces([(s * .0585, yb + .012, z), (s * .0585, yb + .012, z + w), (s * .0585, yt - .006, z + .032 + w), (s * .0585, yt - .006, z + .032)], [(0, 1, 2, 3)], BUTTER, double=True)
    mirror(flank)
    b.box(0, yt, zm, .134, .009, .27, GILT, bev=.003)
    # a lamp under the roof
    b.cyl(0, yt - .006, zm - .06, .014, .008, GILT, n=12)
    b.ball(0, yt - .012, zm - .06, .011, LAMP, sub=2)
    # the awning: a striped tent roof with a scalloped hem
    ex, ez, tx, tz = .092, .168, .02, .095
    prof = [(0, 0), (.4, .42), (.72, .72), (1, 1)]  # (how far out, how far down)
    Y1, dY = .2, .047
    def stripe(a, c, d, e, mat):  # a, c: at the ridge, d, e: at the hem below them
        a, c, d, e = map(Vector, (a, c, d, e))
        vs, fs = [], []
        for o, h in prof:
            for p, q in ((a, d), (c, e)):
                v = p.lerp(q, o)
                v.y = Y1 - dY * (h ** .8)
                vs.append(tuple(v))
        for i in range(len(prof) - 1):
            fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        k = len(vs)
        l, h = Vector(vs[-2]), Vector(vs[-1])
        n = (h - l).cross(Y).normalized() * .003
        rim = [l + Vector((0, -.008, 0)) + n * -1]
        for i in range(1, 5):
            t = i / 5
            rim.append(l.lerp(h, t) + Vector((0, -.008 - .0115 * sin(PI * t), 0)) + n * -1)
        rim.append(h + Vector((0, -.008, 0)) + n * -1)
        vs += [tuple(v) for v in rim]
        fs.append((k - 2, k - 1, *range(len(vs) - 1, k - 1, -1)))
        b.faces(vs, fs, mat, soft=30, double=True)
    N = 9
    for i in range(N):
        f0, f1 = 1 - 2 * i / N, 1 - 2 * (i + 1) / N
        m_ = CLOTH_R if i % 2 == 0 else CLOTH_W
        stripe((tx, 0, zm + f0 * tz), (tx, 0, zm + f1 * tz), (ex, 0, zm + f0 * ez), (ex, 0, zm + f1 * ez), m_)
        stripe((-tx, 0, zm - f0 * tz), (-tx, 0, zm - f1 * tz), (-ex, 0, zm - f0 * ez), (-ex, 0, zm - f1 * ez), m_)
    N = 5
    for i in range(N):
        f0, f1 = 1 - 2 * i / N, 1 - 2 * (i + 1) / N
        m_ = CLOTH_R if i % 2 == 0 else CLOTH_W
        stripe((-f0 * tx, 0, zm + tz), (-f1 * tx, 0, zm + tz), (-f0 * ex, 0, zm + ez), (-f1 * ex, 0, zm + ez), m_)
        stripe((f0 * tx, 0, zm - tz), (f1 * tx, 0, zm - tz), (f0 * ex, 0, zm - ez), (f1 * ex, 0, zm - ez), m_)
    b.box(0, Y1 - .003, zm, 2 * tx + .006, .007, 2 * tz + .006, GILT, bev=.002)
    # a big one for a sign
    b.lathe(0, Y1 + .003, zm, [(.016, 0), (.014, .005), (.006, .008), (.006, .014)], GILT, n=12)
    for (x, y, z, r, m_) in ((0, .02, 0, .017, CORN_Y), (.017, .026, .013, .0165, CORN), (-.019, .021, .012, .0145, CORN), (.004, .02, -.021, .0165, CORN), (-.012, .038, -.004, .0165, CORN), (.007, .042, .008, .0125, CORN), (.02, .036, -.009, .011, CORN), (-.006, .03, .023, .012, CORN), (.004, .034, .0205, .0065, CORN_Y), (-.022, .03, -.012, .0075, CORN_Y)):
        b.ball(x, Y1 + .006 + y, zm + z, r, m_, sub=2 if r > .016 else 1, bump=.12, bs=1.4)
    # the heap, with nails that have not gone yet
    def heap(t):
        for x, z, r in ((0, .1, .034), (.02, .14, .03), (-.02, .06, .034), (.02, .05, .03), (-.02, .13, .032), (0, .0, .028), (.025, -.01, .026), (-.025, -.02, .026), (.02, .095, .032)):
            t.ball(x, yb, z, r * 1.12, CORN, sub=2, flat=0, s=(1, 1.35, 1))
    cast(b, CORN_Y, heap, voxel=.0065, smooth=3, tris=240, soft=80)
    h = g.part("heap", (0, yb, .06), dict(kind="slide", by=[0, .017, 0], back=.28))
    for i, (x, y, z) in enumerate(((.036, .022, .085), (-.036, .022, .07), (.034, .028, .035), (-.034, .024, .0), (.02, .042, .098), (-.02, .042, .055), (.022, .04, .058), (-.034, .022, .125), (.034, .02, -.018), (-.008, .036, -.018), (.03, .024, .13))):
        popped(h, (x * 1.1, y + .008, z - .06), .0128, i)
    for i, (x, z, a, c) in enumerate(((.034, .06, .5, .3), (-.03, .03, -.5, .2), (.012, .088, .2, .6), (-.018, .1, -.3, .5), (.03, .005, .6, -.3), (-.028, -.012, -.6, -.3))):
        nail(h, (x, .028, z - .06), (a, 1, c), .034, .0022, BRIGHT, head=False)
    # the kettle hangs from the roof and tips
    k = g.part("kettle", (0, yt - .016, .052), dict(kind="swing", axis="x", angle=.85, time=.38))
    k.cyl(-.04, 0, 0, .0032, .08, BRIGHT, n=8, axis="x")
    mirror(lambda s: k.tube([(s * .036, .0, 0), (s * .036, -.012, 0), (s * .029, -.021, 0)], .0025, BRIGHT, n=6))
    k.lathe(0, -.046, 0, [(0, 0), (.016, .001), (.025, .007), (.0285, .017), (.0275, .027), (.031, .0295), (.031, .032), (.026, .032), (.024, .028), (0, .026)], COPPER, n=20)
    k.lathe(0, -.0145, 0, [(.0265, -.0005), (.0255, .003), (.013, .008), (.004, .0095), (.0045, .014), (0, .0155)], GILT, n=16)
    k.rod((0, -.018, .029), (0, -.012, .05), .0032, INK, 7)
    # the scoop is the muzzle
    n, vs, fs = 12, [], []
    S = [(.178, .03, .031, .0), (.2, .034, .032, .001), (.25, .04, .034, .0), (.3, .046, .036, -.004), (.335, .045, .031, -.004)]
    for q, up in ((0, 0), (.0022, 0)):
        for z, rx, ry, dy in S:
            for i in range(n + 1):
                a = PI + PI * i / n
                e = 1 + (.32 * abs(cos(a)) ** 4 if z < .3 else 0)
                vs.append(((rx + q) * cos(a), .041 + dy + (ry + q) * sin(a) + .012 * abs(cos(a)) ** 3 * (z < .33), z - (.012 * (1 - abs(sin(a))) if z > .33 else 0)))
    m_, L = n + 1, len(S)
    for i in range(L - 1):
        for j in range(n):
            u = i * m_ + j
            fs.append((u, u + 1, u + m_ + 1, u + m_))
            u += L * m_
            fs.append((u, u + m_, u + m_ + 1, u + 1))
    o = L * m_
    for j in range(n):
        u = (L - 1) * m_ + j
        fs.append((u, u + 1, u + 1 + o, u + o))
    for i in range(L - 1):
        for j in (0, n):
            u = i * m_ + j
            fs.append((u, u + m_, u + m_ + o, u + o))
    solid(b, vs, fs + [tuple(range(0, m_)), tuple(range(o, o + m_))][:0], GILT, 40)
    b.lathe(0, .041, .172, [(.044, 0), (.044, .008), (.036, .012), (0, .012)], CHERRY, n=20, axis="z")
    b.lathe(0, .043, .184, [(.0165, 0), (.0165, .1), (.0195, .104), (.0195, .124), (.0175, .127), (.0115, .127), (.0105, .1)], BRIGHT, n=16, axis="z")
    b.cyl(0, .043, .29, .0108, .002, HOLE, n=12, axis="z")
    for z in (.202, .218):
        b.torus(0, .043, z, .0172, .0022, CHERRY, n=16, k=4, axis="z")
    for i, p in enumerate(((.0265, .039, .226), (-.0235, .04, .25), (.027, .04, .286), (-.026, .037, .308))):
        popped(b, p, .0105, i + 20)
    nail(b, (.026, .034, .25), (.15, .5, 1), .036, .0021, BRIGHT)
    nail(b, (-.026, .034, .266), (-.1, .45, 1), .036, .0021, BRIGHT)
    # wheels
    zw, yw, rw = .238, -.022, .05
    mirror(lambda s: b.tube(curve([(s * .036, .0, .165), (s * .04, -.014, .2), (s * .04, yw, zw)], 3), .0052, GILT, n=7))
    mirror(lambda s: b.lathe(s * .034, yw, zw, [(.0095, 0), (.0095, .012)] if s > 0 else [(.0095, -.012), (.0095, 0)], GILT, n=10, axis="x"))
    w = g.part("wheels", (0, yw, zw), dict(kind="step", axis="x", angle=round(PI / 4, 4), time=.18))
    w.cyl(-.066, 0, 0, .004, .132, BRIGHT, n=8, axis="x")
    for s in (-1, 1):
        w.lathe(s * .062, 0, 0, [(rw - .008, -.005), (rw, -.0055), (rw, .0055), (rw - .008, .005), (rw - .008, -.005)], CHERRY, n=19, axis="x", soft=35)
        w.lathe(s * .062, 0, 0, [(0, -.009), (.005, -.009), (.0095, -.006), (.0095, .006), (.005, .009), (0, .009)], GILT, n=12, axis="x")
        for i in range(8):
            a = i * PI / 4
            w.rod((s * .062, .008 * cos(a), .008 * sin(a)), (s * .062, (rw - .005) * cos(a), (rw - .005) * sin(a)), .0026, BUTTER, 5, r2=.0032)
    # the handle it is pushed by
    H = curve([(.046, .012, -.066), (.048, .02, -.1), (.047, .046, -.128), (.044, .056, -.134)], 3)
    mirror(lambda s: b.tube([(s * x, y, z) for x, y, z in H], .0045, GILT, n=7))
    b.lathe(-.05, .056, -.134, [(0, 0), (.006, .001), (.0072, .006), (.0075, .02), (.0088, .05), (.0075, .08), (.0072, .094), (.006, .099), (0, .1)], CHERRY, n=12, axis="x")
    # grip: ribbed cream
    def grip(t):
        strap(t, curve([(0, .0, -.002), (0, -.04, -.012), (0, -.085, -.026), (0, -.124, -.036)]), keys((0, .036), (.5, .032), (1, .036)), keys((0, .058), (.4, .044), (.8, .04), (1, .048)), BUTTER)
    cast(b, BUTTER, grip, voxel=.0036, tris=380)
    for j in range(5):
        y = -.035 - .0165 * j
        strap(b, [(0, y + .002, -.0105 - .0049 * j), (0, y - .002, -.0117 - .0049 * j)], .0345 - .0008 * (j in (1, 2, 3)), .0465 - .0035 * (j in (1, 2, 3)), CHERRY, k=12)
    strap(b, [(0, -.12, -.0348), (0, -.129, -.0374)], keys((0, .04), (1, .036)), keys((0, .051), (1, .046)), GILT, k=12)
    trigger(b, .036, -.012, GILT, GILT, z1=.092, low=-.062)
    # a paper cone of nails is the front handle, and comes out empty
    b.lathe(0, -.028, .128, [(.029, 0), (.032, .002), (.032, .009), (.029, .013), (.026, .016)], GILT, n=20)
    c = g.part("cone", (0, -.02, .128), dict(kind="drop", by=[0, -.16, .0]))
    n, T = 16, [(.0262, .0), (.0215, -.05), (.016, -.1), (.0125, -.118)]
    for i in range(n):
        a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
        vs = [(r_ * sin(a), y, r_ * cos(a)) for r_, y in T for a in (a0, a1)]
        c.faces(vs, [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(len(T) - 1)], CLOTH_R if i % 2 else CLOTH_W, soft=80)
    c.lathe(0, 0, 0, [(0, -.127), (.008, -.125), (.0135, -.119), (.0135, -.114), (.0125, -.112)], GILT, n=16)
    popped(c, (0, .001, 0), .02, 41)
    for i in range(3):
        nail(c, (.008 * cos(i * 2.1 + 1), -.004, .008 * sin(i * 2.1 + 1)), (.2 * cos(i * 2.1 + 1), 1, .2 * sin(i * 2.1 + 1)), .026, .002, BRIGHT, head=False)


# ================================================================ Door Knocker: a front door for a stock, its lock for a breech, and the knocker round the muzzle
SAGE = M("86ab95", .3, .04, edge="d6ecd9")
SAGE_D = M("6a8f7c", .36, .04, edge="b9d6c2")
IRON_B = M("33373d", .38, .35, edge="99a3ab")
KNOCK = M("c48c42", .34, .5, edge="ffdf9c", vary=.08)
KNOCK_L = M("dcab54", .3, .55, edge="fff0bd")
ENAM = M("f4eedb", .28, 0, edge="ffffff")
NUM = M("2d4668", .4, 0)
GUNM = M("5a6670", .36, .5, edge="b8c6cf")
KY = .036


@fused("repeater+thumper", muzzle=[0, KY, .665], sight=[0, .163, .0], L=dict(p=[0, -.028, .27]), butt=[0, -.045, -.392],
       mag=[.045, .02, .1], off=[.14, -.06, .0], act=[0, -.05, -.02], junk=[[0, -.04, .16], [-.034, .01, .2], [.024, .035, -.1], [0, .06, .32]],
       flash=dict(kind="ring", col="#ffd28a", size=.55), fx=[dict(kind="smoke", at=[0, KY, .64], when="fire", col="#d9cdb8", n=6), dict(kind="spark", at=[0, -.05, .61], when="fire", col="#ffd070", n=5)])
def door_knocker(g):
    b = g.body
    # the door: a slab with two sunk panels and a rail between them
    with b.at(0, -.034, -.245, rx=-.16):
        W, H, th = .27, .168, .042
        def holes(t):
            for s in (-1, 1):
                for z in (-.083, .073):
                    t.box(s * (th / 2 + .0055), -.058, z + .005, .02, .116, .082 if z < 0 else .072, SAGE, bev=0)
        cut(b, SAGE, lambda t: t.box(0, -H / 2, 0, th, H, W, SAGE, bev=0), holes, bev=.0022)
        for s in (-1, 1):
            for z, w in ((-.078, .082), (.078, .072)):
                # a molding round the sunk field, and the field raised again
                q = [(z - w / 2 + .004, -.054), (z + w / 2 - .004, -.054), (z + w / 2 - .004, .054), (z - w / 2 + .004, .054)]
                for (a0, a1), (c0, c1) in zip(q, q[1:] + q[:1]):
                    b.rod((s * .018, a1, a0), (s * .018, c1, c0), .0042, SAGE_D, 4)
                b.box(s * .0142, -.041, z, .012, .082, w - .03, SAGE, bev=.004)
            # the number of the house
            with b.at(s * .0205, .0, .003, ry=s * PI / 2):
                b.prism([(.0245 * u, .0285 * v) for u, v in oval(1, 1, 20)], .003, NUM, z=.0005, bev=0)
                b.prism([(.0222 * u, .026 * v) for u, v in oval(1, 1, 20)], .0036, ENAM, z=.0014, bev=0)
                b.tube([(-.0135, .0075, .003), (-.0085, .0125, .003), (-.0085, -.012, .003)], .002, NUM, n=5)
                b.tube([(x, y, .003) for x, y in line([(-.0005, .008), (.005, .0125), (.0105, .0065), (.0045, .0005), (.0115, -.006), (.005, -.0125), (-.0015, -.0075)], 2)], .002, NUM, n=5)
        # kick plate at the shoulder
        b.box(0, -H / 2 - .003, -W / 2 + .004, th + .006, H + .006, .03, KNOCK, bev=.0035)
        b.box(0, -H / 2 - .002, -W / 2 - .0125, th + .002, H + .004, .006, IRON_B, bev=.002)
        for s in (-1, 1):
            for y in (-.06, .06):
                screw(b, (s * .0238, y, -W / 2 + .004), (s, 0, 0), .0042, KNOCK_L)
        # hinges on its edge
        for z in (-.075, .07):
            b.box(0, H / 2 - .002, z, .034, .004, .036, KNOCK, bev=.001)
            b.lathe(0, H / 2 + .0055, z - .024, [(0, -.004), (.004, -.002), (.0062, .002), (.0062, .015), (.005, .016), (.0062, .017), (.0062, .031), (.005, .032), (.0062, .033), (.0062, .046), (0, .05)], KNOCK_L, n=8, axis="z")
    # the neck grows out of the door
    def neck(t):
        strap(t, curve([(0, -.012, -.145), (0, -.01, -.115), (0, .002, -.07), (0, .012, -.03), (0, .016, .02)]), keys((0, .0415), (.35, .035), (1, .04)), keys((0, .132), (.28, .075), (.5, .05), (1, .06)), SAGE, k=14)
    cast(b, SAGE, neck, voxel=.0036, tris=330)
    for k in range(5):  # cord where the hand closes
        z = -.082 + .0085 * k
        t = (z + .115) / .1
        strap(b, [(0, .0005 + .0022 * k, z - .0036), (0, .0015 + .0022 * k, z + .0036)], .0385, .0545, CORD, k=12)
    # the lock is the breech
    b.box(0, -.024, .068, .056, .094, .15, IRON_B, bev=.006, seg=2)
    for z in (-.004, .14):
        b.box(0, -.026, z, .06, .098, .007, KNOCK, bev=.0022)
    mirror(lambda s: [screw(b, (s * .0278, y, z), (s, 0, 0), .0045, KNOCK_L) for y, z in ((-.013, .012), (.057, .124))])
    b.box(0, .069, .068, .03, .006, .12, KNOCK, bev=.002)
    boss(b, .0275, .03, .06, [(.026, 0), (.026, .002), (.0225, .0045), (.02, .003), (.0145, .003), (.0125, .0055), (.0, .0055)], KNOCK, 1, n=16)
    boss(b, -.0275, .03, .06, [(.026, 0), (.026, .002), (.0225, .0045), (.02, .003), (.0155, .003), (.0135, .008), (.0085, .011), (.0, .011)], KNOCK, -1, n=16)
    # the tower bolt that is the barrel, in its staples on a rail of the door
    b.lathe(0, KY, 0, [(.0, .135), (.026, .138), (.026, .15), (.0205, .156), (.0195, .3), (.0185, .56), (0, .56)], GUNM, n=18, axis="z")
    cut(b, SAGE, lambda t: strap(t, [(0, -.006, .14), (0, -.007, .2), (0, -.007, .36), (0, -.002, .425)], keys((0, .048), (1, .04)), keys((0, .052), (.7, .05), (1, .04)), SAGE, k=14, sq=.5), lambda t: [t.box(s * .027, -.02, .285, .012, .024, .2, SAGE, bev=0) for s in (-1, 1)], bev=.0016)
    mirror(lambda s: b.box(s * .0195, -.0145, .285, .006, .013, .186, SAGE_D, bev=.0022))
    b.box(0, -.0345, .285, .014, .005, .2, KNOCK, bev=.0015)
    for z in (.205, .3, .395):
        hx = .027
        b.tube([(hx, .008, z), (hx, KY, z)] + [(hx * cos(a), KY + .0245 * sin(a), z) for a in [PI * i / 6 for i in range(1, 6)]] + [(-hx, KY, z), (-hx, .008, z)], .0046, KNOCK, n=6)
        mirror(lambda s: b.ball(s * hx, .007, z, .0068, KNOCK_L, sub=1))
    # the rose: a cast flower that opens from the barrel
    b.lathe(0, KY, 0, [(.02, .438), (.0265, .452), (.025, .468), (.0265, .5), (.036, .53), (.05, .546)], KNOCK, n=20, axis="z")
    P = [(.54, .044), (.558, .07), (.57, .097), (.58, .103), (.588, .099), (.587, .082), (.592, .06), (.586, .046)]
    N, vs = 40, []
    for z, r_ in P:  # eight petals
        k = max(0, min(1, (r_ - .045) / .035))
        for i in range(N):
            a = 2 * PI * (i + .5) / N
            q = r_ * (1 - .13 * k * (1 - abs(sin(4 * a + PI / 2 * 0)) ** .55))
            vs.append((q * cos(a), KY + q * sin(a), z))
    fs = [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(len(P) - 1) for j in range(N)]
    solid(b, vs, fs + [tuple(range(N)), tuple(range((len(P) - 1) * N, len(P) * N))], KNOCK, 38)
    b.lathe(0, KY, 0, [(.047, .584), (.0445, .592), (.038, .596), (.032, .594), (.03, .59)], KNOCK_L, n=22, axis="z")
    b.lathe(0, KY, 0, [(.0265, .59), (.0265, .64), (.03, .644), (.0305, .656), (.027, .66), (.0185, .659), (.0165, .65), (.0165, .61)], GUNM, n=16, axis="z")
    b.torus(0, KY, .612, .0268, .0035, KNOCK_L, n=20, k=5, axis="z")
    b.cyl(0, KY, .628, .0172, .002, HOLE, n=14, axis="z")
    # the bracket it hangs from, and the stud it falls on
    py, pz = KY + .101, .606
    def ear(t):
        t.box(0, py - .022, .583, .034, .034, .02, KNOCK, bev=.006)
        for s in (-1, 1):
            t.cyl(s * .0155 - .005, py, pz, .0115, .01, KNOCK, n=16, axis="x")
            t.box(s * .0155, py - .018, .592, .01, .02, .022, KNOCK, bev=.003)
    cast(b, KNOCK, ear, voxel=.003, smooth=4, tris=210)
    b.cyl(-.024, py, pz, .0045, .048, KNOCK_L, n=10, axis="x")
    b.lathe(0, KY - .085, .582, [(.0135, 0), (.0135, .012), (.0105, .018), (.0, .0195)], KNOCK_L, n=14, axis="z")
    # the peephole is the rear sight
    F = [(.016, 0), (.016, .012), (.0115, .02), (.0095, .045), (.0115, .064), (.016, .073), (.017, .086), (.0125, .1), (.004, .107), (0, .113)]
    cut(b, KNOCK, lambda t: t.prism([(x, .0735 + y) for x, y in F] + [(-x, .0735 + y) for x, y in F[-2::-1]], .006, KNOCK, z=.012, bev=0), lambda t: t.cyl(0, .163, .0, .0085, .03, KNOCK, n=16, axis="z"), bev=.0012)
    ring(b, (0, .163, .012), Z, .0095, .0022, KNOCK_L, n=16, k=5)
    b.rod((-.009, .163, .012), (.009, .163, .012), .0009, IRON_B, 4)
    b.rod((0, .155, .012), (0, .171, .012), .0009, IRON_B, 4)
    b.rod((0, py + .006, .59), (0, py + .022, .59), .0026, KNOCK_L, 6)
    b.ball(0, py + .026, .59, .0044, KNOCK_L, sub=1)
    b.tube(curve([(0, -.02, .012), (0, -.045, .008), (0, -.062, .016)], 3), .0036, KNOCK_L, n=6)
    # the ring: thin at the top, heavy where it strikes. It stands off, and every shot throws it back on the stud
    k = g.part("knocker", (0, py, pz), dict(kind="swing", axis="x", angle=.7, time=.22))
    tilt, R = .78, .098
    with k.at(0, 0, 0, rx=-tilt):
        n, pts, rs = 26, [], []
        for i in range(n):
            a = 2 * PI * i / n
            pts.append((R * sin(a), -R + R * cos(a), 0))
            rs.append(.0084 + .0084 * (.5 - .5 * cos(a)) ** 1.6)
        m_ = 8
        vs = [(x + q * sin(2 * PI * i / n) * cos(2 * PI * j / m_), y + q * cos(2 * PI * i / n) * cos(2 * PI * j / m_), q * sin(2 * PI * j / m_)) for i, ((x, y, _), q) in enumerate(zip(pts, rs)) for j in range(m_)]
        solid(k, vs, [(i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) % n * m_ + (j + 1) % m_, (i + 1) % n * m_ + j) for i in range(n) for j in range(m_)], KNOCK_L, 60)
        k.cyl(-.0095, 0, 0, .0098, .019, KNOCK_L, n=14, axis="x", bev=.0015)
        k.ball(0, -2 * R, 0, .0238, KNOCK_L, sub=2, s=(1.15, .95, 1))
        for s in (-1, 1):
            for e in (.06,):
                a = PI + s * (.32 + e)
                with aim(k, (R * sin(a), -R + R * cos(a), 0), (R * sin(a) + s * cos(a), -R + R * cos(a) - s * sin(a), 0)):
                    k.torus(0, 0, 0, .0166, .0034, KNOCK, n=12, k=5)
    # key on the left
    q = g.part("key", (.033, .03, .06), dict(kind="swing", axis="x", angle=1.57, time=.45))
    q.lathe(0, 0, 0, [(.0042, -.002), (.0042, .03), (.007, .032), (.007, .036), (.0045, .038), (.0045, .044), (.007, .047), (.0045, .05)], KNOCK_L, n=10, axis="x")
    for a in (PI / 2, PI / 2 + 2.094, PI / 2 - 2.094):
        q.torus(.071 + .0155 * sin(a), .0155 * cos(a), 0, .0105, .0036, KNOCK_L, n=10, k=4, axis="z")
    # knob on the right
    h = g.part("knob", (-.0385, .03, .06), dict(kind="swing", axis="x", angle=-1.1, time=.45))
    with h.at(0, 0, 0, ry=PI):
        h.lathe(0, 0, 0, [(.0075, -.004), (.0075, .012), (.0125, .015), (.0215, .021), (.0245, .029), (.0225, .037), (.0145, .0415), (0, .0425)], ENAM, n=20, axis="x")
        h.torus(.0135, 0, 0, .0105, .0024, KNOCK_L, n=14, k=5, axis="x")
        h.cyl(.0415, 0, 0, .0055, .002, KNOCK_L, n=10, axis="x")
    # finger lever, bent like a door pull
    v = g.part("lever", (0, -.026, .045), dict(kind="swing", axis="x", angle=-.6, time=.35))
    strap(v, curve([(0, .006, .012), (0, -.026, .016), (0, -.052, .0), (0, -.066, -.04), (0, -.072, -.088), (0, -.062, -.124), (0, -.04, -.132), (0, -.026, -.116), (0, -.034, -.102)], 2), keys((0, .015), (.35, .011), (.7, .014), (1, .009)), keys((0, .012), (.3, .0075), (.7, .009), (1, .008)), KNOCK_L, k=8)
    v.ball(0, -.036, -.1, .0072, KNOCK_L, sub=1)
    # a door chain
    c = g.part("chain", (.034, .012, .165), dict(kind="lag", axis="x", angle=.0, also=dict(kind="lag", axis="z", angle=.25)))
    b.box(.0265, .004, .165, .008, .016, .022, KNOCK, bev=.002)
    b.box(.0265, .004, .355, .008, .016, .022, KNOCK, bev=.002)
    L, n = .19, 7
    path = [Vector((.001 + .004 * sin(PI * i / n), -.044 * sin(PI * i / n) ** .9 if 0 < i < n else 0, L * i / n)) for i in range(n + 1)]
    for i in range(n):
        a, d = path[i], path[i + 1] - path[i]
        u = Vector((1, 0, 0)) if i % 2 else d.normalized().cross(X)
        m0, e = a + d * .5, d.normalized()
        hl = d.length * .5 + .0035
        o = [m0 + e * hl * cos(w) * (1 if abs(cos(w)) > .9 else .9) + u.normalized() * .0062 * sin(w) for w in [2 * PI * j / 8 for j in range(8)]]
        c.tube(o, .0021, KNOCK_L, n=3, closed=True)


# ================================================================ Fireworks Night: eight paper rockets in a stair, and the moon for a stock
NIGHT = M("2f449c", .3, .06, edge="93a6f0")
ROSE = M("cf2f7e", .55, 0, edge="ff9cc8", vary=.03)
ULTRA = M("3a55c8", .55, 0, edge="a8b8ff", vary=.03)
PAPER_W = M("f6ecd4", .65, 0, edge="ffffff", vary=.03)
PAPER_G = M("eebb45", .5, .12, edge="fff0b0", vary=.03)
LEAF_G = M("f0c65a", .34, .3, edge="fff4c4", vary=.05)
FUSE_ = M("e9d3a4", .85, 0, wear=0)
SPARKW = M("8f999f", .34, .5, edge="e4ecf0")
RX, RY0, RP, RR = .0205, -.004, .0385, .0178
ROW = [(k, s, (RX * s, RY0 + RP * k, .515 - .082 * k - (.041 if s < 0 else 0))) for k in range(4) for s in (1, -1)]


def paper(m, r, z0, z1, mats, twist=0., n=12, seg=1, a0=0.):
    """A paper tube round the line 0,0 whose sides take the papers in turn; twist: how far they wind, in turns"""
    seg = max(seg, int(abs(twist) * 12) + 1)
    ring_ = lambda k: [(r * cos(a0 + 2 * PI * (i / n + twist * k / seg)), r * sin(a0 + 2 * PI * (i / n + twist * k / seg)), z0 + (z1 - z0) * k / seg) for i in range(n)]
    P = [p for k in range(seg + 1) for p in ring_(k)]
    for q, mt in enumerate(mats):
        F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(seg) for i in range(n) if i % len(mats) == q]
        used = sorted({v for f in F for v in f})
        at = {v: i for i, v in enumerate(used)}
        m.faces([P[v] for v in used], [tuple(at[v] for v in f) for f in F], mt, soft=60)


@fused("scattergun+thumper", muzzle=[[p[0], p[1], p[2] + .06] for k, _, p in ROW], sight=[0, .156, .0], L=dict(p=[0, -.052, .225]), butt=[0, -.045, -.3],
       mag=[.05, .04, .1], off=[.14, -.06, .0], act=[0, -.05, .21], junk=[[.045, .05, .05], [0, -.03, -.12], [.043, .03, .3], [.0, .135, .06]],
       flash=dict(kind="star", col="#ff8ccf", size=.6), fx=[dict(kind="spark", at=[-.048, .078, .05], when="fire", col="#ffd070", n=7), dict(kind="spark", at=[0, .05, .42], when="fire", col="#ff7ac0", n=6), dict(kind="ember", at=[0, .09, .36], when="fire", col="#8fa8ff", n=5), dict(kind="smoke", at=[0, .05, .44], when="fire", col="#cbbad6", n=5)])
def fireworks_night(g):
    b = g.body
    # the moon, with a nose, looking at whoever holds it
    O, I = (-.262, -.036), (-.318, -.036)
    a1 = math.radians(127)
    out = [(O[0] + .112 * cos(a), O[1] + .112 * sin(a)) for a in [-a1 + 2 * a1 * i / 26 for i in range(27)]]
    tip = Vector((out[-1][0] - I[0], out[-1][1] - I[1]))
    b1, ri = math.atan2(tip.y, tip.x), tip.length
    inn = [(I[0] + ri * cos(a), I[1] + ri * sin(a)) for a in [b1 - 2 * b1 * i / 18 for i in range(19)]]
    face = {7: 0, 8: -.006, 9: -.013, 10: -.001, 11: -.006, 12: .001}
    inn = [(z + face.get(i, 0), y) for i, (z, y) in enumerate(inn)]
    b.prism(out + inn[1:-1], .036, LEAF_G, axis="x", bev=.0065)
    for s in (-1, 1):
        x = s * .0182
        arc = lambda c, r, p, q, n=6: [(x, c[1] + r * sin(math.radians(p + (q - p) * i / n)), c[0] + r * cos(math.radians(p + (q - p) * i / n))) for i in range(n + 1)]
        b.tube(arc((-.197, -.014), .0135, 200, 340), .0018, NIGHT, n=5)
        for q in (225, 270, 315):  # lashes
            c, d = Vector((x, -.014, -.197)), Vector((0, sin(math.radians(q)), cos(math.radians(q))))
            b.rod(c + d * .013, c + d * .02, .0013, NIGHT, 4)
        b.tube(arc((-.197, -.004), .017, 40, 130), .0014, NIGHT, n=4)
        b.tube(arc((-.222, -.052), .02, 262, 345), .0016, NIGHT, n=5)
        b.prism([(-.18 + .009 * cos(2 * PI * i / 12), -.05 + .009 * sin(2 * PI * i / 12)) for i in range(12)], .002, ROSE, x=s * .0178, axis="x", bev=.0006)
        for (z, y, r_) in ((-.2, .042, .009), (-.243, .06, .006), (-.195, -.098, .0065), (-.232, -.124, .008)):
            b.prism([(z + u, y + w) for u, w in star(r_)], .003, NIGHT, x=s * .0175, axis="x", bev=0)
    # the night flows from the moon to the rockets
    loft(b, [(0, -.017, -.158, .0165, .03), (0, -.006, -.115, .0165, .0225), (0, .003, -.06, .0175, .022), (0, .014, -.012, .0225, .034), (0, .034, .035, .0325, .056), (0, .05, .075, .04, .074), (0, .0535, .1, .0425, .079)], NIGHT, n=18, p=2.9, step=2)
    loft(b, [(0, -.0195, -.166, .021, .037), (0, -.0165, -.154, .0195, .0325)], LEAF_G, n=20, step=1)
    loft(b, [(0, .0535, .094, .0445, .081), (0, .0535, .104, .0445, .081)], LEAF_G, n=20, p=3.4, step=1)
    # its stars, let in at both sides
    for s in (-1, 1):
        for z, y, r_, x in ((-.004, .02, .0085, .0245), (.05, .1, .0095, .0305), (.077, .004, .0065, .0365)):
            with b.at(s * x, y, z, ry=s * -.36):
                b.prism(star(r_, a0=.3 + z * 20), .006, LEAF_G, axis="x", bev=0)
    # eight papers
    DOT = [(.0062 * cos(2 * PI * i / 10), .0062 * sin(2 * PI * i / 10)) for i in range(10)]
    for i, (k, s, (x, y, z1)) in enumerate(ROW):
        with b.at(x, y, 0):
            z0 = .1
            L = z1 - z0
            if i == 0:
                paper(b, RR, z0, z1, (ROSE,))
                fig, m_ = star(.0105, .45), PAPER_W
            elif i == 1:
                paper(b, RR, z0, z1, (ULTRA, PAPER_W), twist=1.1, n=8)
            elif i == 2:
                paper(b, RR, z0, z1, (PAPER_G, PAPER_G, ROSE, ROSE), twist=-.9)
            elif i == 3:
                paper(b, RR, z0, z1, (PAPER_W,))
                fig, m_ = DOT, ROSE
            elif i == 4:
                paper(b, RR, z0, z1, (ULTRA,))
                fig, m_ = star(.0105, .45), PAPER_G
            elif i == 5:
                paper(b, RR, z0, z1, (ROSE, PAPER_W), n=12)
            elif i == 6:
                paper(b, RR, z0, z1, (PAPER_W, ULTRA, ULTRA, PAPER_W), twist=.7)
            else:
                paper(b, RR, z0, z1, (PAPER_G,))
                fig, m_ = DOT, ULTRA
            if i in (0, 3, 4, 7):
                step = .034 if i in (0, 4) else .021
                n = int((L - .02) / step)
                for j in range(n):
                    a = (0 if j % 2 else -.75) if i in (0, 4) else (-.95, 0, .95, -.45)[j % 4]
                    onround(b, RR, .0009, [(z0 + .022 + j * step + u, w) for u, w in (fig if s > 0 else fig)][::-1], m_, a + (.2 if k == 0 else 0), 0, s, flat=True)
            b.lathe(0, 0, 0, [(RR, z1 - .008), (RR + .0016, z1 - .007), (RR + .0014, z1 + .0005), (0, z1)], LEAF_G if i % 2 == 0 else NIGHT, n=12, axis="z")
    # gilt racks that hold them
    for z, k in ((.145, 4), (.232, 4), (.325, 2.5)):
        yc, hy = RY0 + RP * (k - 1) / 2, RP * (k - 1) / 2 + RR + .0045
        if k == 2.5:
            yc, hy = RY0 + RP * .5, RP * .5 + RR + .004
        loft(b, [(0, yc, z - .006, RX + RR + .0042, hy), (0, yc, z + .006, RX + RR + .0042, hy)], LEAF_G if z != .232 else NIGHT, n=24, p=5, step=1)
    # every fuse runs to one plait, and the plait to the wheel
    J = Vector((-.0435, .118, .088))
    for i, (k, s, (x, y, z1)) in enumerate(ROW):
        a = Vector((s * .0425 if k < 3 else x, y + .004 if k < 3 else y + RR - .002, .108))
        if s < 0:
            pts = [a, a + Vector((-.007, .006, -.006)), (a + J) / 2 + Vector((-.009, 0, .006)), J]
            b.tube(curve([tuple(p) for p in pts], 2), .0024, FUSE_ if k % 2 else ROSE, n=5)
    for j in range(3):
        W = curve([tuple(J), (-.05, .112, .066), (-.052, .098, .052)], 5)
        b.tube([(p[0] + .0034 * cos(t * 1.3 + j * 2.09), p[1] + .0034 * sin(t * 1.3 + j * 2.09), p[2]) for t, p in enumerate(W)], .0026, (ROSE, FUSE_, ULTRA)[j], n=5)
    b.torus(*J, .0055, .0024, LEAF_G, n=10, k=5, axis="z")
    # wheel lock on the right: plate, dog with its flint, and the wheel that throws the sparks
    with b.at(-.0335, .052, .035, ry=.24):
        b.prism([(u, v) for u, v in line([(-.036, .0), (-.024, .026), (.0, .032), (.024, .034), (.04, .016), (.03, -.02), (.0, -.03), (-.022, -.024)] + [(-.036, 0)], 3)[:-1]], .012, LEAF_G, axis="x", bev=.0018)
        boss(b, -.006, .021, -.022, [(.0068, 0), (.0068, .004), (.004, .006), (0, .006)], SPARKW, -1, n=12)
    d = g.part("dog", (-.049, .074, .008), dict(kind="swing", axis="x", angle=.55, time=.2))
    strap(d, curve([(0, 0, 0), (0, .024, -.004), (0, .038, .012), (0, .03, .03)], 4), keys((0, .008), (1, .0055)), keys((0, .011), (.5, .007), (1, .009)), SPARKW, k=8)
    d.cyl(-.005, 0, 0, .0072, .01, SPARKW, n=12, axis="x", bev=.001)
    d.box(0, .013, .032, .0095, .02, .009, HOLE.but(color=(.42, .4, .4)), bev=.002, rx=-.2)
    w = g.part("wheel", (-.05, .054, .038), dict(kind="spin", axis="x", idle=0, fire=5))
    T = [((.0215 if i % 2 else .0245) * cos(2 * PI * i / 40), (.0215 if i % 2 else .0245) * sin(2 * PI * i / 40)) for i in range(40)]
    w.prism(T, .009, SPARKW, axis="x", bev=0)
    for q in (-1, 1):
        w.lathe(0, 0, 0, [(.0195, .0045), (.0195, .0062), (.0165, .0068), (.015, .005), (.0075, .005), (.006, .0085), (0, .009)] if q > 0 else [(0, -.009), (.006, -.0085), (.0075, -.005), (.015, -.005), (.0165, -.0068), (.0195, -.0062), (.0195, -.0045)], LEAF_G, n=14, axis="x")
    for i in range(5):
        a = 2 * PI * i / 5
        w.cyl(-.0062, .0112 * cos(a), .0112 * sin(a), .0024, .002, NIGHT, n=7, axis="x")
    # trigger in a bow like a new moon
    trigger(b, .028, -.018, LEAF_G, None)
    G = curve([(0, -.014, -.012), (0, -.044, -.006), (0, -.064, .022), (0, -.062, .056), (0, -.034, .078)], 4)
    strap(b, G, .011, keys((0, .004), (.5, .0095), (1, .004)), LEAF_G, k=8)
    # sights: a crescent and a star
    b.box(0, .13, .066, .01, .012, .008, LEAF_G, bev=.0015)
    b.tube([(.011 * cos(a), .1555 + .011 * sin(a), .066) for a in [math.radians(150 + 240 * i / 12) for i in range(13)]], .0026, LEAF_G, n=6)
    b.rod((0, .128, .232), (0, .145, .232), .0024, LEAF_G, 6)
    with b.at(0, .1535, .232):
        b.prism(star(.0095), .005, LEAF_G, bev=.0008)
    # caps that jump off one step after another
    CAP = [(ROSE, PAPER_G), (PAPER_G, ULTRA), (ULTRA, PAPER_W), (ROSE, PAPER_G), (PAPER_G, ROSE), (ULTRA, PAPER_W), (ROSE, PAPER_W), (ULTRA, PAPER_G)]
    for k in range(4):
        q = g.part(f"caps{k}", (0, RY0 + RP * k, .5 - .082 * k), dict(kind="slide", by=[0, .012 * (k == 3), .06 + .012 * k], back=[.62, .48, .34, .2][k]))
        for i, (k2, s, (x, y, z1)) in enumerate(ROW):
            if k2 != k:
                continue
            m0, m1 = CAP[i]
            z = z1 - (.5 - .082 * k)
            with q.at(x, 0, z):
                q.lathe(0, 0, 0, [(0, .001), (.0225, -.001), (.0243, .002), (.0195, .0085)], m1, n=14, axis="z")
                q.lathe(0, 0, 0, [(.0197, .008), (.0138, .0275)], m0, n=14, axis="z", soft=60)
                q.lathe(0, 0, 0, [(.0142, .0275), (.0112, .0375)], m1, n=14, axis="z", soft=60)
                q.lathe(0, 0, 0, [(.0109, .0375), (.006, .053), (.0032, .06)], m0, n=14, axis="z", soft=60)
                q.ball(0, 0, .062, .0048, LEAF_G, sub=1)
    # pump: a painted cloud
    mirror(lambda s: b.rod((s * .013, -.03, .11), (s * .013, -.03, .34), .0045, SPARKW, 8))
    b.box(0, -.041, .335, .042, .022, .01, LEAF_G, bev=.0025)
    c = g.part("pump", (0, -.046, .225), dict(kind="slide", by=[0, 0, -.055], back=.35))
    def cloud(t):
        for z, r_, y in ((-.052, .017, .0), (-.03, .023, -.005), (-.003, .025, -.0065), (.024, .0235, -.005), (.048, .018, 0)):
            t.ball(0, y, z, r_, PAPER_W, sub=3, s=(1.28, 1, 1), flat=None)
    cast(c, PAPER_W, cloud, voxel=.0045, smooth=3, tris=460, soft=80)
    # a star on a thread from the lower horn
    e = out[0]
    h = g.part("star", (0, e[1] - .002, e[0] + .006), dict(kind="lag", axis="x", angle=.6))
    h.tube([(0, 0, 0), (0, -.026, 0)], .0011, FUSE_, n=4)
    with h.at(0, -.04, 0, ry=PI / 2):
        h.prism(star(.0155, .46), .007, LEAF_G, bev=.0016)
