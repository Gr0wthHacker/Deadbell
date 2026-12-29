"""Five guns that let tin birds fly: swallows round a street lamp, a pelican, ducks in a trough of water, penguins on an iceberg and geese in a V."""
from fuse_lib import *


def fluted(m, a, b, r0, r1, mat, flutes=8, deep=.1, bulge=0., steps=4):
    """A round handle with flutes from a down to b"""
    N = flutes * 3
    o = [((1 - deep * (.5 - .5 * cos(2 * PI * i / 3))) * cos(2 * PI * i / N), (1 - deep * (.5 - .5 * cos(2 * PI * i / 3))) * sin(2 * PI * i / N)) for i in range(N)]
    A, B = Vector(a), Vector(b)
    sweep(m, [A.lerp(B, i / steps) for i in range(steps + 1)], o, mat, scale=lambda t: r0 + (r1 - r0) * t + bulge * sin(PI * t), soft=60)


def flat(m, pts, th, mat, y=0, bev=.0):
    """A flat piece cut from sheet, seen from above: pts = [(x, z)...]"""
    m.prism(pts, th, mat, y=y - th / 2, axis="y", bev=bev)


def side(pts, k):
    """The same outline for the left (1) or the right (-1)"""
    return [(k * a, b) for a, b in pts][::k]


def eye(m, p, r, k, white=None, black=None):
    m.ball(p[0], p[1], p[2], r, white or PORCELAIN, sub=1, s=(.6, 1, 1))
    m.ball(p[0] + k * r * .35, p[1] + r * .08, p[2] + r * .16, r * .62, black or INK, sub=1, s=(.6, 1, 1))


def wind_key(m, R, r, L, mat, n=12, q=6):
    """A key that sticks out along -Z from 0,0,0"""
    m.cyl(0, 0, -L, r * 1.1, L, mat, n=8, axis="z")
    m.lathe(0, 0, -L * .55, [(r * 1.1, -.006), (r * 1.9, -.003), (r * 1.9, .003), (r * 1.1, .006)], mat, n=10, axis="z")
    for k in (-1, 1):
        m.torus(k * R * 1.02, 0, -L - R * .55, R, r * .85, mat, n=n, k=q, axis="z")
    m.ball(0, 0, -L - R * .3, r * 1.7, mat, sub=1)


# ================================================================ Double Tin Flock: eight swallows on two rings that turn against each other round a street lamp
NIGHT = M("27376e", .36, .15, edge="8fa6e0", vary=.03)
NIGHT_D = M("33467f", .42, .15, edge="5f76b4", vary=.03)
SILVER = M("cdd4dc", .3, .5, edge="ffffff", vary=.03)
GILT = M("e6b252", .32, .5, edge="ffe9ae", vary=.03)
LAMP = Mat("ffb440", .3, 0, glow=.62, wear=0, dirt=0, vary=0)
FLAME = Mat("fff2c8", .3, 0, glow=1, wear=0, dirt=0, vary=0)
SW_BACK = M("2f4db0", .28, .25, edge="a8c0ff", vary=.03)
SW_BELLY = M("f4ecd8", .4, 0, edge="ffffff", vary=.02)
SW_RED = M("d2553a", .4, 0, edge="ff9a78", vary=.02)

SW_WING = [(.006, .024), (.034, .034), (.062, .029), (.09, .008), (.126, -.04), (.088, -.013), (.06, -.002), (.032, -.004), (.006, -.016)]


def swallow(m, s=1., wings=True, fine=False, bank=.22):
    """Head to +Z, the middle of the body at 0,0,0"""
    with m.at(s=s):
        n, st = (10, 3) if fine else (6, 2)
        loft(m, [(0, .001, -.054, .004, .0025), (0, .001, -.03, .011, .009), (0, .002, .0, .0175, .015), (0, .004, .026, .0155, .0145), (0, .0065, .044, .0118, .0115), (0, .006, .056, .006, .0055)], SW_BACK, n=n, p=2, step=st)
        m.ball(0, -.0045, .004, .0148, SW_BELLY, sub=2 if fine else 1, s=(.98, .8, 2.1))
        m.ball(0, -.0005, .0445, .0098, SW_RED, sub=1, s=(1, .95, 1))
        m.cyl(0, .0055, .052, .0045, .017, INK, n=5, axis="z", r2=.0004)
        for k in (-1, 1):
            flat(m, side([(0, -.036), (.009, -.044), (.019, -.074), (.031, -.124), (.0135, -.084), (0, -.062)], k), .0026, SW_BACK, y=.001)
            if fine:
                eye(m, (k * .0098, .0095, .0475), .0033, k)
            if wings:
                with m.at(k * .009, .007, .004, rz=k * bank):
                    flat(m, side(SW_WING, k), .003, SW_BACK)
                    flat(m, side([(.01, .016), (.034, .024), (.058, .019), (.052, .006), (.03, .003), (.01, -.006)], k), .0038, SILVER)
        if fine:
            m.cyl(0, .013, -.004, .0024, .014, GILT, n=6)
            for k in (-1, 1):
                m.torus(0, .031, -.004 + k * .0062, .0058, .0019, GILT, n=8, k=4, axis="x")


@fused("flock+flock", muzzle=[0, .075, .49], L=dict(p=[.012, -.022, .15]), mag=[.03, .07, .4], off=[.12, .04, .04], act=[.02, .024, -.165], load=[-.04, -.35, .4, .22, .12, 0],
       junk=[[.036, .012, .215], [-.036, .012, .215], [0, .036, -.06]], flash=dict(kind="ring", col="#ffdf9a", size=.36),
       fx=[dict(kind="glow", at=[0, .17, .172], when="always", col="#ffce78", n=6), dict(kind="spark", at=[0, .085, .4], when="fire", col="#ffe6b0", n=4)])
def double_tin_flock(g):
    b = g.body
    zc = .172
    # the bracket: one long casting that swells under the lamp and sweeps up to a perch
    def bracket(t):
        loft(t, [(0, .022, -.105, .013, .015), (0, .02, -.07, .021, .021), (0, .014, -.02, .024, .024), (0, .01, .05, .026, .019), (0, .012, zc, .046, .02), (0, .01, .215, .026, .017), (0, .008, .29, .0165, .0145), (0, .013, .355, .0125, .012), (0, .029, .405, .0095, .0095)], NIGHT, n=14, p=2, step=4)
        t.lathe(0, .02, zc, [(.05, 0), (.048, .012), (.03, .024), (.026, .034), (0, .034)], NIGHT, n=20)
        loft(t, [(0, .02, -.02, .021, .03), (0, -.012, -.032, .018, .024)], NIGHT, n=12, p=2, step=1)
    cast(b, NIGHT, bracket, tris=1050, voxel=.004)
    fluted(b, (0, -.012, -.031), (0, -.112, -.056), .0185, .0215, NIGHT_D, flutes=9, deep=.16)
    with aim(b, (0, -.014, -.0315), (0, -.112, -.056)):
        b.lathe(0, -.002, 0, [(.017, 0), (.0225, .002), (.0225, .007), (.019, .01)], SILVER, n=18)
        b.lathe(0, .096, 0, [(.021, 0), (.026, .003), (.027, .009), (.022, .013), (.012, .017), (0, .018)], SILVER, n=18)
    trigger(b, z=.03, y=-.004, mat=SILVER, guard=NIGHT_D, z1=.088, low=-.058)
    # scroll under the front arm
    P = [(0, -.004, .19)]
    P += [(0, -.006 - .034 * t, .19 + .055 * t) for t in (.5, 1)]
    for i in range(15):
        a = -PI / 2 + i * .42
        r = .042 - .0022 * i
        P.append((0, -.004 + r * sin(a), .285 + r * cos(a)))
    strap(b, curve(P, 1), lambda t: .013 - .004 * t, lambda t: .0085 - .003 * t, SILVER, side=X, k=6)
    b.ball(*P[-1], .0085, GILT, sub=1)
    # rings round the casting
    for z, r, q in ((-.088, .0205, .0), (.262, .0215, 0)):
        b.lathe(0, .0215 if z < 0 else .0105, z, [(r - .003, -.006), (r, -.003), (r, .003), (r - .003, .006)], SILVER, n=16, axis="z")
    # the lamp: silver gallery, globe of light, hood with a small chimney
    b.lathe(0, .054, zc, [(.024, 0), (.018, .006), (.017, .02), (.024, .024), (.036, .033), (.046, .044), (.043, .047), (0, .044)], SILVER, n=20)
    b.lathe(0, .168, zc, [(.071 * cos(a), .071 * sin(a)) for a in [-.98 + i * (.98 + 1.02) / 9 for i in range(10)]], LAMP, n=20)
    for i in range(6):
        a = 2 * PI * (i + .5) / 6
        b.tube([(.0735 * cos(e) * sin(a), .168 + .0735 * sin(e), zc + .0735 * cos(e) * cos(a)) for e in [-.95 + j * 1.95 / 5 for j in range(6)]], .0019, SILVER, n=4)
    b.lathe(0, .216, zc, [(.053, 0), (.054, .005), (.044, .017), (.026, .026), (.0155, .031), (.0145, .062), (.02, .066), (.018, .073), (.008, .08), (.0045, .092), (.0065, .098), (0, .105)], NIGHT, n=20)
    b.torus(0, .2185, zc, .0535, .0032, GILT, n=20, k=6)

    def wheel(m, R, y, dz, n, mat, turn, tilt, hub):
        """Ring at height y, four birds on wires that lean out"""
        m.torus(0, y, 0, R, .0042, mat, n=28, k=5)
        for i in range(n):
            a = 2 * PI * i / n
            m.tube([(hub * sin(a), 0, hub * cos(a)), (R * .55 * sin(a), y * .35 + dz, R * .55 * cos(a)), (R * sin(a), y, R * cos(a))], .0028, SILVER, n=4)
            e = a + PI / n
            up = (.026 if i % 2 else -.006)
            m.tube([(R * sin(e), y, R * cos(e)), ((R + .018) * sin(e), y + up * .4, (R + .018) * cos(e)), ((R + .03) * sin(e), y + up, (R + .03) * cos(e))], .0019, SILVER, n=4)
            with m.at((R + .031) * sin(e), y + up + .008, (R + .031) * cos(e), ry=e + turn * PI / 2, rx=-.12, rz=-turn * tilt):
                swallow(m, .9)
        m.lathe(0, -.006, 0, [(hub - .003, 0), (hub + .003, .002), (hub + .003, .01), (hub - .003, .012)], mat, n=16)
    lo = g.part("low", (0, .07, zc), dict(kind="spin", axis="y", idle=.12, fire=1.1))
    wheel(lo, .15, .052, -.01, 4, GILT, 1, .3, .021)
    hi = g.part("high", (0, .257, zc), dict(kind="spin", axis="y", idle=-.17, fire=-1.5))
    wheel(hi, .105, -.008, .012, 4, SILVER, -1, .3, .0175)
    # the ninth sits on the perch, pulled back against a spring
    b.lathe(0, .029, .407, [(.0095, 0), (.013, .003), (.013, .008), (.008, .011)], SILVER, n=12)
    one = g.part("first", (0, .065, .415), dict(kind="pull", by=[0, .004, -.022]))
    one.rod((0, -.032, -.006), (0, -.008, 0), .003, GILT, 6)
    with one.at(rx=-.14):
        swallow(one, 1.12, fine=True)
    k = g.part("key", (0, .022, -.105), dict(kind="step", axis="z", angle=.8, time=.25))
    wind_key(k, .026, .0055, .036, SILVER)
    x = g.loose("x_bird")
    with x.at(0, 0, .02):
        swallow(x, 2.9, wings=False, fine=True)
    w = g.loose("x_wing")
    with w.at(.012, .02, .03, s=2.4):
        flat(w, SW_WING, .0034, SW_BACK, bev=0)
        flat(w, [(.01, .016), (.034, .024), (.058, .019), (.052, .006), (.03, .003), (.01, -.006)], .0052, SILVER)


def corded(m, a, b, r0, r1, mat, n=9, k=12):
    """A handle wound with cord from a down to b"""
    with aim(m, a, b) as L:
        prof = [(0, 0)]
        for i in range(n):
            r = r0 + (r1 - r0) * i / n + .0025 * sin(PI * i / n)
            h = L / n
            prof += [(r * .9, h * i + h * .04), (r, h * i + h * .35), (r, h * i + h * .7)]
        m.lathe(0, 0, 0, prof + [(r1 * .9, L), (0, L)], mat, n=k, soft=70)


def bag(m, st, mat, inner=None, th=.0035, k=9, sq=2.2):
    """A soft bag that hangs open at the top, along Z. st = [(z, half width, y of the rim, how deep)...]"""
    rows = []
    for e in (0, 1):
        vs = []
        for z, w, y, d in st:
            for i in range(k):
                a = PI * i / (k - 1)
                c, s = cos(a), sin(a)
                vs.append((max(.0005, w - e * th) * math.copysign(abs(c) ** (2 / sq), c), y - max(.0005, d - e * th) * abs(s) ** (2 / sq), z))
        rows.append(vs)
    N = len(st)
    for e, vs in enumerate(rows):
        fs = []
        for i in range(N - 1):
            for j in range(k - 1):
                f = (i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)
                fs.append(f if e else f[::-1])
        fs += [tuple(range(k)) if not e else tuple(range(k))[::-1], tuple(range((N - 1) * k, N * k))[::-1] if not e else tuple(range((N - 1) * k, N * k))]
        m.faces(vs, fs, (inner or mat) if e else mat, soft=60)


def webbed(m, L, W, mat, th=.006, toes=3):
    """A webbed foot that lies flat: heel at 0,0,0, toes to +Z"""
    o = []
    for i in range(toes):
        a = (i - (toes - 1) / 2) / ((toes - 1) / 2)
        o.append((a * W, L * (1 - .16 * a * a)))
        if i < toes - 1:
            o.append(((a + 1 / (toes - 1)) * W * .96, L * .8))
    flat(m, [(-W * .16, -.002)] + o + [(W * .16, -.002)], th * .6, mat, bev=.0012)
    for i in range(toes):
        a = (i - (toes - 1) / 2) / ((toes - 1) / 2)
        m.rod((a * W * .1, .001, 0), (a * W * .97, .0005, L * (.985 - .16 * a * a)), th * .62, mat, 6, r2=th * .4)


# ================================================================ Pelicans: one great pelican about to land, its pouch is the barrel and there is a fish in it
PLUME = M("f3efe6", .42, 0, edge="ffffff", vary=.03)
PLUME_S = M("d6dbe2", .45, 0, edge="ffffff", vary=.04)
QUILL = M("2c3d57", .42, .05, edge="8aa4c8", vary=.05)
BILL = M("f2b236", .34, 0, edge="ffe49a", vary=.03)
POUCH = M("ee8a34", .3, 0, edge="ffc98a", vary=.06, scale=14)
POUCH_IN = M("b8502e", .5, 0, edge="e8865a", vary=.05)
FEET = M("e8743a", .4, 0, edge="ffb48a", vary=.03)
FISH = M("5fb7b4", .26, .35, edge="d0fff6", vary=.05)
FISH_B = M("e6efe8", .3, .2, edge="ffffff", vary=.03)
ROPE = M("d9bd84", .85, 0, vary=.1, scale=20)
SEA = M("2f6f9e", .5, 0, edge="8ac4ea", vary=.04)
LIDS = M("6fb4d8", .4, 0, edge="c8ecff", vary=.02)


def bill_y(z):
    return .236 - .15 * z - .05 * z * z


@fused("flock+harpoon", muzzle=[0, .165, .66], L=dict(p=[.012, -.022, .12]), mag=[.03, .16, .42], off=[.12, .02, .06], act=[.02, .07, -.2],
       junk=[[.05, .035, .16], [-.05, .035, .16], [0, .17, -.02]], flash=dict(kind="spit", col="#cfeaff", size=.4), line="#ffd890",
       fx=[dict(kind="drip", at=[0, .06, .42], when="always", col="#8fd0ea", n=2), dict(kind="spark", at=[0, .16, .6], when="fire", col="#ffffff", n=4)])
def pelicans(g):
    b = g.body

    def bird(t):
        loft(t, [(0, .108, -.205, .012, .008), (0, .1, -.16, .034, .026), (0, .088, -.08, .062, .06), (0, .08, .02, .074, .074), (0, .082, .11, .066, .07), (0, .098, .175, .044, .05), (0, .118, .205, .026, .03)], PLUME, n=16, p=2, step=4)
        sweep(t, curve([(0, .09, .14), (0, .115, .2), (0, .15, .222), (0, .185, .2), (0, .213, .18), (0, .238, .195), (0, .243, .222)], 5), oval(1, 1, 12), PLUME, scale=keys((0, .046), (.35, .031), (.7, .025), (1, .029)))
        t.ball(0, .242, .218, .036, PLUME, sub=3, s=(.92, .92, 1.15))
        loft(t, [(0, .02, -.02, .02, .03), (0, -.012, -.032, .0175, .024)], PLUME, n=12, p=2, step=1)
    cast(b, PLUME, bird, tris=1900, voxel=.0042, smooth=5)
    # crest
    for i, (dx, L) in enumerate(((0, .05), (-.009, .04), (.009, .04))):
        b.tube(curve([(dx * .5, .262, .2), (dx, .272, .178), (dx * 1.8, .268 - .006 * abs(i - 1), .2 - L * 1.1)], 2), .0055, PLUME, n=5, r2=.0012)
    # face: a bare patch round the eye
    for k in (-1, 1):
        b.ball(k * .0255, .247, .233, .0155, BILL, sub=2, s=(.6, .85, 1.25))
        b.ball(k * .0325, .2495, .234, .0085, LIDS, sub=1, s=(.5, 1, 1))
        eye(b, (k * .0345, .25, .235), .0058, k)
    # the upper bill: long and flat with a ridge, and a steel barb for a tip
    Z0 = .245
    st = [(.0, .0225, .0165), (.04, .021, .0125), (.12, .0215, .0085), (.22, .025, .0068), (.31, .025, .0062), (.355, .017, .006)]
    loft(b, [(0, bill_y(z) + .004, Z0 + z, w, h) for z, w, h in st], BILL, n=12, p=2.2, step=2)
    strap(b, [(0, bill_y(z) + .004 + h * .92, Z0 + z) for z, w, h in st], .0085, .005, POUCH, k=6)
    zt = Z0 + .35
    yt = bill_y(.35) + .004
    b.lathe(0, yt, zt - .012, [(.013, 0), (.0155, .003), (.0155, .012), (.012, .016)], GILT, n=14, axis="z")
    solid(b, [(-.004, yt + .005, zt), (.004, yt + .005, zt), (.004, yt - .005, zt), (-.004, yt - .005, zt), (.0, yt + .001, zt + .064), (-.0, yt - .02, zt + .055)] if False else
          [(-.011, yt + .001, zt), (0, yt + .008, zt), (.011, yt + .001, zt), (0, yt - .007, zt), (-.008, yt - .002, zt + .03), (0, yt + .005, zt + .03), (.008, yt - .002, zt + .03), (0, yt - .008, zt + .03), (0, yt - .026, zt + .064)],
          [(0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8)], STEEL, soft=30, bev=.0008)
    for k in (-1, 1):
        solid(b, [(k * .006, yt + .003, zt + .036), (k * .008, yt - .004, zt + .02), (k * .026, yt + .004, zt - .012), (k * .006, yt - .004, zt + .036)], [(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)], STEEL, soft=20)
    # its line runs back over the bill through two rings and lies in turns round the neck
    for z in (.1, .24):
        ring(b, (0, bill_y(z) + .02, Z0 + z), (0, -.2, 1), .0065, .002, GILT, n=8, k=4)
    b.tube(curve([(0, yt + .012, zt - .004), (0, bill_y(.24) + .0195, Z0 + .24), (0, bill_y(.1) + .0195, Z0 + .1), (.02, .268, .245), (.036, .235, .19), (.036, .19, .17), (.046, .15, .185)], 3), .0034, ROPE, n=5)
    for i in range(3):
        y = .108 + i * .0125
        with b.at(0, y, .196 + i * .0045, rx=.5):
            b.torus(0, 0, 0, .047 - i * .0035, .0072, ROPE if i != 1 else SEA, n=18, k=6)
    # tail
    for i in range(5):
        a = (i - 2) * .2
        with b.at(0, .112 - .002 * abs(i - 2), -.175, ry=PI + a, rx=-.12):
            flat(b, [(-.0085, 0), (-.0125, .036), (-.007, .057), (0, .062), (.007, .057), (.0125, .036), (.0085, 0)][::-1], .0045, PLUME_S if i % 2 else PLUME, bev=.001)
    # the feet are out in front, toes up, to brake
    for k in (-1, 1):
        b.tube(curve([(k * .032, .03, .13), (k * .042, .006, .17), (k * .05, -.01, .215)], 3), .0075, FEET, n=8)
        b.ball(k * .032, .034, .13, .017, PLUME, sub=1, s=(1, 1, 1.2))
        with b.at(k * .05, -.012, .213, ry=k * .3, rx=-.72):
            webbed(b, .078, .038, FEET, th=.0075)
    corded(b, (0, -.008, -.03), (0, -.108, -.055), .0185, .02, SEA, n=8, k=12)
    with aim(b, (0, -.108, -.055), (0, -.13, -.0605)):
        b.lathe(0, -.002, 0, [(.019, 0), (.0225, .003), (.0225, .009), (.017, .014), (0, .017)], GILT, n=16)
    trigger(b, z=.03, y=-.008, mat=GILT, guard=GILT, z1=.085, low=-.058)

    # the pouch, hinged at the corner of the bill, with the fish across it
    j = g.part("pouch", (0, .23, .25), dict(kind="open", axis="x", angle=.3, when="fire", also=dict(kind="beat", size=.015)))
    Y = lambda z: bill_y(z) - .23 - .007 - .17 * z
    S = [(.004, .02, .02), (.03, .0235, .06), (.07, .028, .1), (.12, .032, .118), (.17, .033, .106), (.22, .031, .076), (.27, .0275, .044), (.31, .022, .02), (.338, .012, .008)]
    bag(j, [(z, w, Y(z), d) for z, w, d in S], POUCH, POUCH_IN, k=11)
    for k in (-1, 1):
        j.tube([(k * w, Y(z) + .001, z) for z, w, d in S] + [(0, Y(.345), .345)], .0052, BILL, n=6)
    for k in (-1, 1):  # folds in the skin
        for q in (.4, .7):
            j.tube([(k * (w * cos(q * PI / 2) ** .909 + .0002), Y(z) - d * sin(q * PI / 2) ** .909 - .0002, z) for z, w, d in S[1:-1]], .0019, BILL, n=4)
    with j.at(.004, Y(.2) + .009, .2, ry=.7, rz=.07, s=1.25):
        sweep(j, [(x, .008 * cos(x * 26), 0) for x in (-.066, -.052, -.03, 0, .03, .05, .066)], oval(1, 1, 10), FISH, scale=lambda t: tuple([(.002, .003), (.0085, .0135), (.0125, .021), (.013, .0215), (.0095, .015), (.0055, .008), (.0035, .006)][round(t * 6)]))
        for q in (-1, 1):
            j.prism([(.062, 0), (.084, q * .022), (.079, q * .003)][::q], .0045, FISH, y=-.001, axis="z", bev=0)
            j.ball(-.053, .0065, q * .0085, .0042, PORCELAIN, sub=1)
            j.ball(-.0535, .007, q * .0115, .0024, INK, sub=1)
        j.prism([(-.014, .018), (.024, .016), (.018, .031), (.002, .034)], .003, FISH_B, axis="z", bev=0)
    # folded wings
    def wing(name, k):
        w = g.part(name, (k * .046, .125, .1), dict(kind="swing", axis="z", angle=k * .5, time=.4))
        ox, oy, oz = k * .046, .125, .1
        HW = keys((0, .03), (.35, .06), (.75, .076), (1, .07))  # half width of the body from z -.17 to .1

        def cover(t):
            loft(t, [(k * .056 - ox, .1 - oy, .135 - oz, .011, .02), (k * .073 - ox, .102 - oy, .1 - oz, .014, .038), (k * .08 - ox, .104 - oy, .05 - oz, .014, .042), (k * .08 - ox, .108 - oy, .005 - oz, .0115, .034), (k * .074 - ox, .114 - oy, -.035 - oz, .006, .02)], PLUME, n=12, p=2, step=3)
        cover(w)

        def quill(y0, z0, y1, z1, wd, out, mat):
            P = []
            for i in range(5):
                t = i / 4
                z = z0 + (z1 - z0) * t
                P.append((k * (HW((z + .17) / .27) + out * (1 - .5 * t)) - ox, y0 + (y1 - y0) * t - oy - .006 * sin(PI * t), z - oz))
            strap(w, P, lambda t: wd * (1 if t < .7 else 1 - .62 * ((t - .7) / .3) ** 2), .0055, mat, side=(0, 1, .12), k=6)
        for i in range(5):
            quill(.066 + .009 * i, .02 - .012 * i, .088 + .0105 * i, -.15 - .017 * i, .02, .0045 + .0012 * i, QUILL)
        for i in range(4):
            quill(.066 + .0155 * i, .055 - .012 * i, .074 + .0165 * i, -.05 - .014 * i, .0215, .0105 + .001 * i, SEA if i % 2 else PLUME_S)
    wing("wingl", 1)
    wing("wingr", -1)
    q = g.part("key", (0, .072, -.155), dict(kind="step", axis="z", angle=.8, time=.25))
    wind_key(q, .024, .0055, .034, GILT)
    pel_piece(g)


def pel_piece(g):
    x = g.loose("x_bird")
    loft(x, [(0, .014, -.2, .006, .004), (0, .01, -.13, .036, .026), (0, .002, -.03, .058, .054), (0, .002, .06, .048, .048), (0, .02, .11, .026, .028)], PLUME, n=10, p=2, step=2)
    x.tube(curve([(0, .01, .08), (0, .035, .135), (0, .066, .125), (0, .088, .135)], 2), .028, PLUME, n=7, r2=.024)
    x.ball(0, .09, .142, .033, PLUME, sub=2, s=(.9, .9, 1.15))
    loft(x, [(0, .09, .165, .02, .014), (0, .08, .24, .02, .008), (0, .062, .33, .021, .006), (0, .05, .372, .008, .005)], BILL, n=8, p=2, step=1)
    loft(x, [(0, .072, .16, .016, .014), (0, .046, .2, .0215, .034), (0, .036, .25, .0225, .036), (0, .045, .3, .018, .02), (0, .048, .35, .008, .006)], POUCH, n=9, p=2, step=1)
    for k in (-1, 1):
        eye(x, (k * .029, .098, .158), .008, k)
        with x.at(k * .025, -.045, -.07, ry=PI - k * .2, rx=.1):
            webbed(x, .075, .028, FEET)
    x.cyl(0, .05, -.02, .0055, .03, GILT, n=6)
    for k in (-1, 1):
        x.torus(0, .092, -.02 + k * .015, .0135, .0042, GILT, n=8, k=4, axis="x")
    for i in (-1, 0, 1):
        with x.at(0, .013, -.17, ry=PI + i * .3):
            flat(x, [(-.01, 0), (-.013, .055), (0, .07), (.013, .055), (.01, 0)][::-1], .005, PLUME_S)
    w = g.loose("x_wing")
    flat(w, [(.02, .1), (.12, .125), (.2, .11), (.21, .03), (.12, .005), (.02, -.02)], .008, PLUME, y=.022)
    for i in range(5):
        with w.at(.175 + .012 * i, .021 + .0016 * i, .075 + .006 * i, ry=PI / 2 + .95 - i * .27):
            flat(w, [(-.013, 0), (-.0135, .08 + .01 * i), (0, .108 + .012 * i), (.0135, .08 + .01 * i), (.013, 0)][::-1], .0055, QUILL)
    for i in range(4):
        with w.at(.045 + .038 * i, .018, .045, ry=PI - .12 * (i - 1)):
            flat(w, [(-.02, 0), (-.02, .075), (0, .092), (.02, .075), (.02, 0)][::-1], .0055, QUILL if i > 1 else PLUME_S)


# ================================================================ Rubber Ducks: three ducks swim down a trough of bath water under a tall chrome tap
LILAC = M("a58ad6", .3, .05, edge="e2d2ff", vary=.03)
LILAC_D = M("7d62b4", .36, .05, edge="c0a8f0", vary=.03)
BATH = M("f4f2ec", .2, 0, edge="ffffff", vary=.02)
CHROME = M("e6eef2", .24, .36, edge="ffffff", vary=.03)
WATER = M("3fa9de", .1, .1, edge="bfeaff", vary=.05, scale=18)
WATER_L = M("a4e2fa", .12, 0, edge="ffffff", vary=.04)
FOAM = M("f2fbff", .3, 0, edge="ffffff", vary=.02)
DUCK = M("fbc92c", .28, 0, edge="fff0a0", vary=.03)
DUCK_D = M("f0a81c", .32, 0, edge="ffe07a", vary=.03)
BEAK = M("ee6a2c", .34, 0, edge="ffb088", vary=.03)
SPONGE = M("f08a72", .9, 0, vary=.16, scale=40, edge="ffc0ae")
RUBBER = M("33363e", .55, 0, edge="7a8090")
RED_E = M("d8453c", .3, .05, edge="ff9a8a")


def duck(m, s=1., key=True, wings=True, n=12, sub=2):
    """Sits on the water at 0,0,0, looks to +Z"""
    with m.at(s=s):
        loft(m, [(0, .064, -.066, .003, .003), (0, .053, -.054, .014, .012), (0, .03, -.034, .034, .03), (0, .023, .0, .043, .034), (0, .025, .03, .037, .033), (0, .034, .048, .022, .026), (0, .04, .056, .008, .012)], DUCK, n=n, p=2, step=2)
        m.ball(0, .083, .027, .0325, DUCK, sub=sub, s=(1, .97, 1.02))
        m.lathe(0, .044, .023, [(.03, 0), (.0225, .01), (.024, .02)], DUCK, n=n)
        loft(m, [(0, .08, .052, .013, .0085), (0, .0785, .064, .0165, .0065), (0, .0805, .076, .0155, .0045), (0, .0835, .083, .008, .002)], BEAK, n=8, p=2, step=2)
        loft(m, [(0, .073, .05, .01, .005), (0, .0695, .064, .0125, .0036), (0, .071, .072, .008, .002)], BEAK, n=6, p=2, step=1)
        m.tube(curve([(0, .113, .02), (0, .124, .008), (0, .122, -.006)], 2), .005, DUCK, n=5, r2=.001)
        for k in (-1, 1):
            eye(m, (k * .0225, .092, .0475), .0075, k)
            if wings:
                loft(m, [(k * .038, .034, .02, .004, .008), (k * .0435, .035, .004, .0065, .0165), (k * .0415, .041, -.02, .006, .014), (k * .033, .052, -.042, .003, .004)], DUCK_D, n=8, p=2, step=2)
        if key:
            m.cyl(0, .05, -.022, .003, .022, CHROME, n=6)
            for k in (-1, 1):
                m.torus(0, .078, -.022 + k * .009, .0082, .0027, CHROME, n=9, k=4, axis="x")


@fused("flock+hose", muzzle=[0, .1, .5], L=dict(p=[.012, -.03, .14]), mag=[.03, .12, .36], off=[.14, .06, .03], act=[.03, .2, -.125], load=[-.04, -.32, .36, .3, .12, 0],
       junk=[[.072, .04, .02], [-.072, .04, .02], [0, .012, .33]], flash=dict(kind="spit", col="#bfeaff", size=.42), line="#8fdcff",
       fx=[dict(kind="drip", at=[0, .03, .48], when="always", col="#8fdcf8", n=5), dict(kind="steam", at=[0, .1, .02], when="always", col="#f4fbff", n=2), dict(kind="drip", at=[0, .06, .46], when="fire", col="#d8f4ff", n=8)])
def rubber_ducks(g):
    b = g.body
    ST = [(-.142, .02, .158, .05), (-.136, .038, .157, .086), (-.118, .052, .15, .117), (-.085, .061, .13, .122), (-.04, .0655, .106, .104), (.02, .067, .09, .09), (.1, .067, .084, .086), (.2, .066, .082, .084), (.3, .063, .081, .08), (.37, .059, .08, .073), (.42, .055, .073, .059), (.455, .051, .058, .038), (.48, .048, .036, .018)]
    bag(b, ST, LILAC, BATH, th=.0065, k=11, sq=2.7)
    R = [(w - .001, y + .001, z) for z, w, y, d in ST]
    b.tube([(-x, y, z) for x, y, z in R[::-1]] + [(0, .159, -.1445)] + R, .0068, BATH, n=6)
    # water, with a slow swell, that runs over the lip
    zs = [-.088, -.07, -.03, .02, .07, .12, .17, .22, .27, .32, .37, .41, .438, .46, .478, .492, .499]
    xs = [-1, -.62, 0, .62, 1]
    vs = []
    for z in zs:
        w = [.046, .054, .058, .0605, .0605, .0605, .06, .0595, .058, .056, .0535, .0505, .048, .046, .0445, .043, .041][zs.index(z)]
        y = .064 + .0028 * sin(z * 52) if z < .4 else [.066, .062, .053, .036, .012, -.012][zs.index(z) - 11]
        vs += [(u * w, y - .002 * abs(u), z) for u in xs]
    top = len(vs)
    vs += [(x, y - (.007 if z < .47 else .004), z - (0 if z < .45 else .007)) for x, y, z in vs]
    fs = []
    k = len(xs)
    for i in range(len(zs) - 1):
        for j in range(k - 1):
            q = (i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)
            fs += [q, tuple(top + v for v in q[::-1])]
        fs += [(i * k, (i + 1) * k, top + (i + 1) * k, top + i * k), (i * k + k - 1, top + i * k + k - 1, top + (i + 1) * k + k - 1, (i + 1) * k + k - 1)]
    fs += [tuple(range(k)) + tuple(top + j for j in range(k))[::-1], tuple((len(zs) - 1) * k + j for j in range(k)) + tuple(top + (len(zs) - 1) * k + j for j in range(k))[::-1]]
    solid(b, vs, fs, WATER, soft=70)
    for x in (-.026, .004, .028):  # streaks where it falls
        strap(b, curve([(x, .064, .425), (x, .055, .461), (x, .034, .482), (x, .006 - abs(x) * .3, .4965)], 2), .0075, .003, WATER_L, k=4)
    for z, r in ((.075, .049), (.215, .043), (.338, .037)):  # rings round the ducks
        b.tube([(1.06 * r * sin(a), .0665, z + 1.32 * r * cos(a)) for a in [2 * PI * i / 18 for i in range(18)]], .0021, WATER_L, n=4, closed=True)
    # suds
    for x, y, z, r in ((.045, .072, -.045, .015), (.052, .076, -.02, .0105), (-.047, .071, -.03, .0135), (-.038, .071, -.055, .0165), (-.02, .07, -.07, .0125), (.05, .071, .145, .0105), (-.05, .071, .152, .012), (.048, .071, .283, .011), (.034, .067, .405, .011)):
        b.ball(x, y, z, r, FOAM, sub=2 if r > .0125 else 1, soft=90)
    # gutter brackets of chrome, screwed to the rail below
    def U(z, w, y, d, e):
        return [((w + e) * math.copysign(abs(cos(a)) ** .74, cos(a)), y - (d + e) * sin(a) ** .74, z) for a in [PI * i / 10 for i in range(11)]]
    for i in (4, 8):
        z, w, y, d = ST[i]
        strap(b, U(z, w, y, d, .0025), .016, .0055, CHROME, side=Z, k=6)
        for q in (-1, 1):
            b.ball(q * (w + .001), y + .005, z, .0085, CHROME, sub=1, s=(1, .8, 1.1))
    loft(b, [(0, .0, -.075, .014, .008), (0, -.004, -.04, .019, .014), (0, -.003, .02, .017, .011), (0, -.003, .12, .015, .0085), (0, -.002, .27, .013, .0075), (0, .002, .325, .006, .004)], CHROME, n=12, p=2.2, step=2)
    # a sponge for the left hand
    b.ball(0, -.012, .142, .036, SPONGE, sub=3, s=(.95, .5, 1.45), bump=.32, bs=5)
    # the handle of a pull chain: white, with two blue lines
    with aim(b, (0, -.008, -.03), (0, -.122, -.06)):
        b.lathe(0, -.004, 0, [(.017, 0), (.0215, .003), (.0215, .012), (.0165, .016)], CHROME, n=16)
        b.lathe(0, .01, 0, [(.0155, 0), (.018, .008), (.0215, .03), (.0225, .048), (.0205, .07), (.0185, .084)], BATH, n=18)
        b.lathe(0, .092, 0, [(.0185, 0), (.024, .004), (.0245, .011), (.018, .017), (.009, .021), (0, .022)], CHROME, n=16)
        for q, r in ((.028, .0217), (.076, .0204)):
            b.torus(0, q, 0, r, .0017, LILAC_D, n=16, k=4)
    trigger(b, z=.03, y=-.012, mat=RED_E, guard=CHROME, z1=.085, low=-.062)
    # the tap: a tall swan's neck
    T = (0, .148, -.128)
    b.lathe(0, .09, -.152, [(.0, 0), (.012, .001), (.016, .006), (.0155, .035), (.0125, .045), (.0125, .072), (.018, .077), (.019, .084), (.014, .09), (.0105, .1)], CHROME, n=16)
    b.tube(curve([(0, .175, -.152), (0, .22, -.15), (0, .262, -.118), (0, .262, -.074), (0, .232, -.05), (0, .206, -.046)], 3), .0098, CHROME, n=9)
    b.lathe(0, .196, -.0455, [(.007, 0), (.0135, 0), (.0135, .009), (.011, .014)], CHROME, n=14)
    b.lathe(0, .066, -.0455, [(.0085, 0), (.0062, .05), (.0052, .1), (.0062, .131)], WATER_L, n=8)
    b.torus(0, .0665, -.0455, .017, .0035, FOAM, n=12, k=5)
    for q, mt in ((-1, SEA), (1, RED_E)):
        with b.at(0, .175, -.152, rz=-q * PI / 2):
            b.lathe(0, .008, 0, [(.008, 0), (.008, .018), (.011, .022), (.011, .028), (.006, .031)], CHROME, n=12)
        h = g.part("cold" if q < 0 else "hot", (q * .044, .175, -.152), dict(kind="step", axis="x", angle=.8 * q, time=.25))
        with h.at(rz=-q * PI / 2):
            h.lathe(0, -.006, 0, [(.0085, 0), (.0095, .006), (.0085, .013), (.004, .016), (0, .0165)], mt, n=12)
            for i in range(4):
                a = i * PI / 2 + PI / 4
                h.rod((0, 0, 0), (.021 * cos(a), .001, .021 * sin(a)), .0042, CHROME, 6, r2=.0036)
                h.ball(.022 * cos(a), .001, .022 * sin(a), .0062, CHROME, sub=1)
    # bath chain with its plug over the side
    ring(b, (.0725, .092, .055), X, .006, .0018, CHROME, n=8, k=4)
    c = g.part("plug", (.0755, .088, .055), dict(kind="lag", axis="x", angle=.35))
    for i in range(9):
        c.ball(.0015 * sin(i), -.004 - i * .0092, .0012 * cos(i * 2), .0036, CHROME, sub=1)
    c.lathe(0, -.106, 0, [(0, 0), (.0115, .0005), (.0155, .015), (.0175, .016), (.0175, .02), (.006, .0215), (.004, .026), (0, .026)], RUBBER, n=14)
    for nm, z, s_, mv in (("third", .075, 1.12, dict(kind="tick", axis="x", angle=.055, time=.9)), ("second", .215, .98, dict(kind="tick", axis="x", angle=-.06, time=.75)), ("first", .338, .84, dict(kind="slide", by=[0, .004, .07], back=.35, also=dict(kind="tick", axis="x", angle=.06, time=.62)))):
        q = g.part(nm, (0, .062, z), mv)
        duck(q, s_, n=10)
    x = g.loose("x_bird")
    with x.at(0, -.09, .0):
        duck(x, 2.4, wings=False, n=12)
    w = g.loose("x_wing")
    with w.at(.055, .0, .02, rz=.12):
        wing_pts = [(0, .045), (.05, .06), (.1, .045), (.135, .008), (.14, -.022), (.118, -.02), (.112, -.045), (.088, -.038), (.078, -.062), (.05, -.048), (.02, -.052), (0, -.035)]
        flat(w, wing_pts, .016, DUCK, bev=.005)
        flat(w, [(.02, .026), (.055, .037), (.09, .025), (.11, 0), (.08, -.012), (.045, -.02), (.02, -.018)], .0225, DUCK_D, bev=.004)


# ================================================================ Penguins: an iceberg in a copper cradle with a slide down it, and three penguins in the queue
ICE = M("d3ecf6", .22, 0, edge="ffffff", vary=.07, scale=9)
ICE_B = M("6cbbe2", .16, .1, edge="d8f4ff", vary=.08, scale=9)
SLIDE = Mat("8fd8f4", .08, .1, glow=.12, wear=0, dirt=0, vary=.03, rust=0)
SNOW = M("fafdff", .6, 0, edge="ffffff", vary=.02)
COAT = M("2a3040", .34, .05, edge="7c8cb0", vary=.03)
SHIRT = M("f8f6ee", .4, 0, edge="ffffff", vary=.02)
WEB = M("f4932c", .38, 0, edge="ffcf8a", vary=.03)
SCARF = M("d23a3a", .8, 0, edge="ff8a80", vary=.08, scale=30)
SCARF_L = M("f6e4d4", .85, 0, vary=.06, scale=30)
CU = M("d08050", .3, .55, edge="ffcaa4", vary=.04)
LEATHER = M("3a4a68", .6, 0, edge="7e94bc", vary=.1)


def penguin(m, s=1., arms=.5, scarf=False, feet="stand", n=12, look=0., fine=False):
    """Stands on 0,0,0 and looks to +Z. arms: how far the flippers stand off"""
    with m.at(s=s):
        def egg(prof, mat, dz, k, w=1.):
            with m.at(0, 0, dz, s=(w, 1, k)):
                m.lathe(0, 0, 0, prof, mat, n=n)
        egg([(0, .004), (.02, .006), (.0315, .02), (.034, .038), (.0305, .058), (.023, .074), (.0195, .082), (.0225, .091), (.022, .101), (.014, .111), (0, .1145)], COAT, 0, .94)
        egg([(0, .009), (.016, .011), (.0262, .024), (.0282, .04), (.0245, .058), (.016, .0725), (0, .078)], SHIRT, .0075, .98)
        with m.at(0, .0955, 0, ry=look):
            for k in (-1, 1):
                m.ball(k * .0105, .0005, .0135, .0098, SHIRT, sub=2 if fine else 1, s=(.9, 1.05, .9))
                m.ball(k * .0115, .0025, .0212, .0032, INK, sub=1)
            m.lathe(0, -.002, .018, [(.0062, 0), (.0052, .007), (.0005, .0185)], WEB, n=7, axis="z")
        for k in (-1, 1):
            with m.at(k * .029, .0665, -.002, rz=k * (arms or 0)):
                loft(m, [(0, .004, 0, .004, .006), (k * .003, -.014, .001, .0042, .0115), (k * .004, -.034, 0, .0032, .009), (k * .0035, -.05, -.003, .0015, .003)][::-1], COAT, n=6, p=2, step=1) if arms is not None else None
            if feet == "stand":
                with m.at(k * .0145, .003, .008, ry=k * .3):
                    webbed(m, .03, .0125, WEB, th=.0062)
            else:
                with m.at(k * .015, .002, -.004, ry=k * .25, rx=1.35 if feet == "back" else -1.25):
                    webbed(m, .028, .0125, WEB, th=.0062)
        flat(m, [(-.009, -.028), (0, -.044), (.009, -.028)], .005, COAT, y=.012)
        if scarf:
            m.torus(0, .0805, .001, .0215, .0056, SCARF, n=12, k=6)
            strap(m, [(.012, .079, .021), (.017, .066, .0295), (.0165, .052, .034), (.02, .04, .036)], .0115, .0042, SCARF, k=5)
            strap(m, [(.0165, .0535, .0345), (.0182, .047, .0357)], .0122, .005, SCARF_L, k=5)


ICE_B2 = M("3d93c8", .16, .1, edge="b8e8ff", vary=.05, scale=9)
ICE_P = M("a4dcf2", .18, .05, edge="f0fcff", vary=.04, scale=9)
ICE_M = M("74c2e8", .16, .05, edge="dcf6ff", vary=.04, scale=9)


def facets(m, vs, fs, pick):
    """A closed shape of flat faces, each with the surface that pick(normal, center, number) gives it"""
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in vs]
    for f in fs:
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.normal_update()
    bm.verts.index_update()
    by = {}
    for i, f in enumerate(bm.faces):
        by.setdefault(id(q := pick(f.normal, f.calc_center_median(), i)), (q, []))[1].append(tuple(e.index for e in f.verts))
    bm.free()
    for mat, l in by.values():
        used = sorted({i for f in l for i in f})
        at = {i: n for n, i in enumerate(used)}
        m.faces([vs[i] for i in used], [tuple(at[i] for i in f) for f in l], mat, soft=8)


@fused("flock+icebox", muzzle=[0, .085, .52], L=dict(p=[.012, -.03, .14]), mag=[.03, .26, .09], off=[.12, .02, .1], act=[.02, .05, -.175], load=[-.05, -.4, .4, .2, .12, 0],
       junk=[[.078, .03, .02], [-.078, .03, .02], [.05, .02, .37]], flash=dict(kind="ring", col="#dff6ff", size=.36), line="#bfeaff",
       fx=[dict(kind="frost", at=[0, .07, .45], when="fire", col="#f0fbff", n=8), dict(kind="frost", at=[0, .16, .1], when="always", col="#dff4ff", n=2)])
def penguins(g):
    b = g.body
    # stations of the berg: z, half width, height in the middle, crest on the left, crest on the right
    B = [(-.142, .026, .085, .062, .07), (-.112, .056, .165, .118, .15), (-.068, .07, .232, .176, .215), (-.036, .077, .322, .2, .262), (-.004, .08, .232, .238, .275), (.03, .083, .196, .212, .236), (.082, .087, .194, .2, .222), (.124, .085, .165, .18, .186), (.172, .088, .124, .143, .158), (.226, .08, .089, .112, .134), (.28, .081, .066, .092, .122), (.336, .068, .054, .072, .084), (.392, .064, .05, .068, .088), (.44, .05, .056, .062, .066), (.468, .034, .05, .044, .048)]
    J = [.0, .006, -.007, .004, -.005, .008, -.006, .005, -.008, .006, -.003, .007, -.005, .003, 0]
    vs, fs = [], []
    for i, (z, w, m_, cl, cr) in enumerate(B):
        j, q = J[i], J[(i * 4 + 3) % 15]
        ch = .034 if z > .02 else w * .3
        ch = min(ch, w * .62)
        L0 = .018 + .004 * (i % 2)
        vs += [(ch, m_ - (0 if z > .02 else .03 * (i % 2)), z), (w * .66, cl, z + j), (w * (.97 if i % 2 else .8), L0 + (cl - L0) * (.62 if i % 2 else .42) + q, z - j), (w, L0 + .012, z + q), (w * .82, L0 - .012, z),
               (-w * .82, L0 - .012, z), (-w, L0 + .012, z - q), (-w * (.8 if i % 2 else .97), L0 + (cr - L0) * (.42 if i % 2 else .62) - q, z + j), (-w * .66, cr, z - j), (-ch, m_ - (0 if z > .02 else .035 * ((i + 1) % 2)), z)]
        if z <= .02:
            vs[-10] = (ch * .4, m_, z)
            vs[-1] = (-ch * .6, m_ - .012, z + j)
    k = 10
    for i in range(len(B) - 1):
        for j in range(k):
            a, c = i * k + j, i * k + (j + 1) % k
            d, e = a + k, c + k
            fs += [(a, c, d), (c, e, d)] if (i + j) % 2 else [(a, c, e), (a, e, d)]
    fs += [tuple(range(k)), tuple(range((len(B) - 1) * k, len(B) * k))]
    facets(b, vs, fs, lambda n, c, i: SNOW if n.y > .62 else (ICE, ICE_P, ICE, ICE_M, ICE_P)[(i * 7 + i // 3) % 5])
    # under water it is blue
    D = [(-.135, .02, .002), (-.09, .05, -.012), (-.04, .06, -.014), (.02, .062, -.012), (.08, .06, -.018), (.14, .058, -.02), (.19, .062, -.034), (.235, .06, -.03), (.28, .056, -.056), (.33, .05, -.03), (.38, .044, -.026), (.43, .03, -.002), (.455, .018, .008)]
    vs, fs = [], []
    k = 7
    for i, (z, w, y) in enumerate(D):
        q = J[i % 15]
        vs += [(w + .004, .026, z), (w * .98, .01, z + q), (w * .55, y * .7 + q * .5, z - q), (w * .1 * (-1) ** i, y, z), (-w * .55, y * .75 - q * .5, z + q), (-w * .98, .008, z), (-w - .004, .026, z)]
    for i in range(len(D) - 1):
        for j in range(k):
            a, c = i * k + j, i * k + (j + 1) % k
            fs += [(a, c, c + k), (a, c + k, a + k)] if (i + j) % 2 else [(a, c, a + k), (c, c + k, a + k)]
    fs += [tuple(range(k)), tuple(range((len(D) - 1) * k, len(D) * k))]
    facets(b, vs, fs, lambda n, c, i: (ICE_B, ICE_M, ICE_B2)[(i * 5 + i // 4) % 3])
    # the slide: a smooth channel worn blue
    C = curve([(0, .206, .03), (0, .204, .08), (0, .172, .13), (0, .13, .178), (0, .094, .228), (0, .072, .282), (0, .06, .336), (0, .0565, .392), (0, .064, .44), (0, .075, .482)], 2)
    ch = lambda e: [(u * .0365, .017 * abs(u) ** 2.4 - e) for u in (-1, -.8, -.5, 0, .5, .8, 1)]
    sweep(b, C, ch(0)[::-1] + ch(.006), SLIDE, soft=60)
    for s_ in (-1, 1):
        b.tube([(s_ * .038, y + .016, z) for _, y, z in C], .006, SNOW, n=6)
        b.ball(s_ * .038, C[-1][1] + .016, C[-1][2] + .001, .0085, SNOW, sub=1)
    # the copper cradle: a rim along the water line, ribs under the keel, a frozen coil on each side
    rim = [(w + .0035, .03, z) for z, w, *_ in B[1:]]
    path = curve([(-x, y, z) for x, y, z in rim[::-1]] + [(-.02, .03, -.146), (.02, .03, -.146)] + rim, 1)
    b.tube(path, .0062, CU, n=7, closed=True)
    for z, w, y in ((.03, .087, -.016), (.205, .086, -.038)):
        strap(b, curve([(w, .03, z), (w * .93, .006, z), (w * .6, y * .75 - .004, z), (0, y - .005, z), (-w * .6, y * .75 - .004, z), (-w * .93, .006, z), (-w, .03, z)], 2), .013, .0055, CU, side=Z, k=6)
        for q in (-1, 1):
            b.ball(q * (w + .003), .031, z, .0085, CU, sub=1)
    # a scarf round the keel, for the hand
    for i, z in enumerate((.108, .124, .14, .156, .172)):
        w = .063
        strap(b, curve([(w, .02, z), (w * .99, .002, z), (w * .6, -.02, z), (0, -.0275, z), (-w * .6, -.02, z), (-w * .99, .002, z), (-w, .02, z)], 1), .0168, .0105, SCARF if i % 2 == 0 else SCARF_L, side=Z, k=6)
    tail = g.part("scarf", (.069, .016, .16), dict(kind="lag", axis="x", angle=.4))
    for i in range(4):
        strap(tail, [(.002 + .001 * i, -.0165 * i + .002, 0), (.003 + .001 * i, -.0165 * (i + 1), .001)], .03, .008, SCARF if i % 2 == 0 else SCARF_L, side=Z, k=6)
    for i in range(4):
        tail.cyl(.006, -.08, -.0112 + i * .0075, .0026, .016, SCARF_L, n=5)
    # icicles under the lip
    for x, z, y, L in ((-.03, .43, .04, .036), (-.012, .458, .046, .05), (.009, .46, .046, .034), (.029, .436, .04, .045), (.045, .39, .02, .03), (-.046, .385, .02, .036)):
        b.cyl(x, y - L, z, .0006, L, ICE, n=5, r2=.0062)
    # grip: dark hide with a penguin's foot at the bottom
    cast(b, LEATHER, lambda t: loft(t, [(0, .004, -.022, .0185, .024), (0, -.022, -.034, .0165, .0205), (0, -.055, -.042, .0185, .0205), (0, -.092, -.05, .0195, .021), (0, -.112, -.056, .017, .018)], LEATHER, n=14, p=2.2, step=3), tris=500, voxel=.004)
    for y, z in ((-.03, -.0355), (-.093, -.051)):
        with aim(b, (0, y, z), (0, y - .1, z - .022)):
            b.torus(0, 0, 0, .0205, .0026, CU, n=16, k=5)
    with b.at(0, -.117, -.063, rx=.2):
        webbed(b, .066, .032, WEB, th=.011)
    trigger(b, z=.03, y=-.014, mat=WEB, guard=CU, z1=.084, low=-.064)
    # three penguins
    p = g.part("third", (0, .207, .06), dict(kind="tick", axis="z", angle=.13, time=.5))
    penguin(p, 1.08, arms=.22, look=.25, n=16, fine=True)
    q = g.part("second", (0, .134, .186), dict(kind="slide", by=[0, -.022, .03], back=.5))
    with q.at(0, .001, -.012, rx=-.28):
        penguin(q, 1.08, arms=1.5, feet="up", n=16, fine=True)
    o = g.part("first", (0, .066, .39), dict(kind="slide", by=[0, .012, .09], back=.4))
    with o.at(0, .0345, -.066, rx=PI / 2 - .1):
        penguin(o, 1.13, arms=1.0, scarf=True, feet="back", n=16, fine=True)
    kk = g.part("key", (0, .05, -.135), dict(kind="step", axis="z", angle=.8, time=.25))
    wind_key(kk, .025, .0055, .034, CU)
    x = g.loose("x_bird")
    with x.at(0, .002, -.14, rx=PI / 2 - .12):
        penguin(x, 3.1, arms=None, scarf=True, feet="back", fine=True)
    x.cyl(0, .085, -.02, .007, .055, CU, n=6)
    for k in (-1, 1):
        x.torus(0, .152, -.02 + k * .018, .0165, .0052, CU, n=8, k=4, axis="x")
    w = g.loose("x_wing")
    flat(w, [(.03, .06), (.1, .068), (.175, .04), (.23, -.01), (.245, -.05), (.215, -.045), (.15, -.022), (.09, -.012), (.03, -.02)], .014, COAT, y=.014, bev=.004)
    flat(w, [(.06, .045), (.11, .048), (.17, .025), (.2, -.005), (.14, .0), (.08, .004)], .0045, SHIRT, y=.0075)


# ================================================================ Wild Geese: five geese in a V on a brass frame, with a basket of eggs under it
GOOSE = M("8797ad", .42, .08, edge="d4e2f4", vary=.05)
GOOSE_D = M("4a5a74", .42, .08, edge="98acc8", vary=.05)
WING_D = M("6480a8", .42, .05, edge="b4c8e8", vary=.05)
DOWN = M("f1ece0", .45, 0, edge="ffffff", vary=.03)
ORANGE = M("f28a2c", .36, 0, edge="ffc890", vary=.03)
TURQ = M("22a79f", .32, .08, edge="a4fff2", vary=.03)
FRAME = M("dba645", .3, .5, edge="ffe9ae", vary=.04)
EGG = M("bfe4dc", .34, 0, edge="f4fffa", vary=.03)
SPECK = M("6b5a4c", .6, 0, vary=.1)
STRAW = M("e8c768", .85, 0, vary=.18, scale=30)

GW = [(.0, .03), (.034, .036), (.062, .028), (.086, .002), (.104, -.036), (.097, -.04), (.092, -.034), (.088, -.05), (.08, -.05), (.076, -.04), (.07, -.052), (.06, -.05), (.05, -.034), (.026, -.03), (.0, -.028)]
FT = [(-.0025, 0), (-.0115, .03), (-.0055, .028), (0, .035), (.0055, .028), (.0115, .03), (.0025, 0)]


def goose(m, s=1., up=.3, fine=False, egg=False, key=False, wings=True):
    """In flight, neck stretched out to +Z, the middle of the body at 0,0,0"""
    with m.at(s=s):
        n, st = (11, 2) if fine else (8, 2)
        loft(m, [(0, .008, -.074, .006, .003), (0, .005, -.055, .017, .0125), (0, .0, -.02, .0275, .0245), (0, .0005, .018, .025, .023), (0, .005, .045, .0145, .015), (0, .009, .066, .0095, .0105)], GOOSE, n=n, p=2, step=st)
        loft(m, [(0, .0085, .06, .0098, .0108), (0, .0125, .09, .0076, .0085), (0, .0155, .114, .0075, .0082), (0, .0185, .13, .0108, .0112), (0, .0185, .1435, .0095, .0095), (0, .0165, .1535, .0045, .005)], GOOSE_D, n=8 if fine else 6, p=2, step=2 if fine else 1)
        m.ball(0, -.0055, -.006, .0235, DOWN, sub=2, s=(.95, .86, 1.75))
        loft(m, [(0, .0165, .1475, .0062, .0066), (0, .0145, .161, .0052, .0042), (0, .012, .1735, .0042, .0018)], ORANGE, n=7, p=2, step=1)
        m.torus(0, .0085, .064, .0112, .0036, TURQ, n=8, k=4, axis="z")
        for k in (-1, 1):
            m.ball(k * .0095, .0215, .1365, .0028, INK, sub=1)
            if fine:
                m.ball(k * .0082, .0135, .137, .0052, DOWN, sub=1, s=(.8, 1, 1.2))
            if fine and not egg:
                with m.at(k * .011, -.014, -.045, ry=PI - k * .12, rx=.08):
                    flat(m, FT, .0055, ORANGE)
            if wings:
                with m.at(k * .0135, .012, .004, rz=k * up):
                    flat(m, side(GW, k), .0042, WING_D)
                    flat(m, side([(.0, .024), (.034, .03), (.06, .021), (.078, -.002), (.066, -.02), (.04, -.016), (.0, -.014)], k), .0066, GOOSE)
        for i in (-1, 0, 1):
            with m.at(i * .003, .0085, -.066, ry=PI + i * .32):
                flat(m, [(-.007, 0), (-.0085, .024), (0, .031), (.0085, .024), (.007, 0)][::-1], .0042, DOWN if i else GOOSE_D)
        if egg:
            for k in (-1, 1):
                m.tube([(k * .011, -.016, -.022), (k * .0165, -.034, -.014), (k * .0165, -.043, -.004)], .0042, ORANGE, n=6)
                with m.at(k * .0155, -.044, -.008, rz=k * .9, rx=.35):
                    flat(m, FT, .0055, ORANGE)
            with m.at(0, -.046, .0):
                egg_(m, .0205, n=10, dots=5, rows=7)
        if key:
            m.cyl(0, .021, -.016, .0032, .02, FRAME, n=6)
            for k in (-1, 1):
                m.torus(0, .049, -.016 + k * .0092, .0086, .0027, FRAME, n=9, k=4, axis="x")


def egg_(m, r, n=12, dots=6, seed=3, axis="z", rows=9, mat=None, dot=.12):
    """A speckled egg lying along the axis"""
    pr = lambda a: (r * sin(a) * (1 - .1 * cos(a)), -1.27 * r * cos(a))
    m.lathe(0, 0, 0, [pr(PI * i / rows) if 0 < i < rows else (0, pr(PI * i / rows)[1]) for i in range(rows + 1)], mat or EGG, n=n, axis=axis)
    for i in range(dots):
        a = math.acos(max(-1, min(1, 1 - 2 * (i + .5) / dots)))
        e = i * 2.4 + seed
        q, h = pr(a)
        p = (q * sin(e), q * cos(e), h) if axis == "z" else (h, q * cos(e), q * sin(e))
        k = r * dot * (1, .6, .8)[i % 3]
        m.ball(*[v * .955 for v in p], k, SPECK, sub=1)


@fused("flock+kegler", muzzle=[0, .11, .56], L=dict(p=[.012, -.024, .13]), mag=[.03, .1, .4], off=[.13, .03, .04], act=[.02, .028, -.165], load=[-.04, -.34, .38, .25, .12, 0],
       junk=[[.03, .04, .04], [-.03, .04, .04], [0, .046, .2]], flash=dict(kind="bloom", col="#ffe2b0", size=.34),
       fx=[dict(kind="smoke", at=[0, .1, .48], when="fire", col="#f0ece2", n=4), dict(kind="ember", at=[0, .12, .44], when="fire", col="#ffd890", n=3)])
def wild_geese(g):
    b = g.body
    hub = (0, .048, .385)
    A = [hub, (.052, .058, .322), (.105, .076, .235), (.15, .097, .15), (.186, .12, .07), (.2, .134, .03)]

    # drawn tubes, brazed together in lugs like a bicycle
    loft(b, [(0, .026, -.105, .013, .013), (0, .025, -.07, .0205, .0205), (0, .018, -.02, .0235, .0245), (0, .012, .05, .02, .0165), (0, .008, .13, .0185, .0135), (0, .014, .23, .0145, .0135), (0, .033, .325, .014, .014), (0, .048, .385, .018, .0155), (0, .054, .42, .008, .008)], FRAME, n=11, p=2, step=2)
    loft(b, [(0, .012, -.024, .02, .026), (0, -.012, -.032, .0175, .0215)], FRAME, n=12, p=2, step=1)
    for k in (-1, 1):
        loft(b, [(k * x, y, z, r, r * .95) for (x, y, z), r in zip(A, (.0135, .0125, .0115, .0105, .0095, .0075))], FRAME, n=7, p=2, step=2)
        loft(b, [(0, .012, .066, .011, .009), (k * .05, .02, .085, .0085, .007), (k * .1, .052, .115, .0072, .0065), (k * .14, .091, .162, .0075, .0065)], FRAME, n=8, p=2, step=2)
        b.ball(k * .1405, .092, .1635, .0145, FRAME, sub=2, s=(1.05, .95, 1.15))
    for k in (-1, 1):  # turned ends, and sockets for the springs
        b.lathe(k * .2, .128, .032, [(.0, -.008), (.008, -.006), (.0115, .001), (.0095, .008), (.0045, .012), (.0065, .018), (0, .023)], TURQ, n=12)
    for z, y, r in ((-.09, .026, .0215), (.185, .0095, .0185)):
        b.lathe(0, y, z, [(r - .003, -.007), (r, -.004), (r, .004), (r - .003, .007)], TURQ, n=16, axis="z")
    P = [(0, .095, .395), (.105, .132, .235), (-.105, .132, .235), (.186, .168, .075), (-.186, .168, .075)]
    for i, (x, y, z) in enumerate(P):
        y0 = [.06, .084, .084, .126, .126][i]
        b.lathe(x, y0 - .003, z, [(.0105, 0), (.0135, .003), (.0135, .007), (.009, .01)], TURQ, n=10)
        L = y - y0 - .024  # a stiff coil, so the bird trembles on it
        b.lathe(x, y0 + .006, z, [(.0055, 0)] + [((.0078, .005)[j % 2], L * (j + .5) / 7) for j in range(7)] + [(.0055, L)], FRAME, n=7, soft=70)
    # the grip: ribbed, with an egg for a pommel
    corded(b, (0, -.006, -.03), (0, -.1, -.053), .0185, .0195, TURQ, n=5, k=9)
    with aim(b, (0, -.1, -.053), (0, -.2, -.0775)):
        b.lathe(0, -.002, 0, [(.018, 0), (.0225, .003), (.0225, .009), (.016, .012)], FRAME, n=16)
        with b.at(0, .027, 0, rx=PI / 2):
            egg_(b, .0195, n=12, dots=6, seed=1, rows=7)
    trigger(b, z=.03, y=-.004, mat=ORANGE, guard=FRAME, z1=.085, low=-.058)
    # the basket hangs from the spine by two hooks
    q = g.part("basket", (0, .008, .275), dict(kind="lag", axis="x", angle=.16))
    def loop(y, w, l, n=20):
        return [(w * sin(2 * PI * i / n), y, l * cos(2 * PI * i / n)) for i in range(n)]
    LV = [(-.044, .068, .083), (-.066, .064, .078), (-.088, .052, .065), (-.104, .032, .043)]
    for i, (y, w, l) in enumerate(LV):
        q.tube(loop(y, w, l, 18 if i < 1 else 12), .0042 if i == 0 else .0026, FRAME, n=5 if i == 0 else 3, closed=True)
    for i in range(10):
        a = 2 * PI * i / 10
        q.tube([(w * sin(a), y, l * cos(a)) for y, w, l in LV] + [(0, -.108, 0)], .0022, FRAME, n=3)
    for dz in (-.05, .05):
        w = .068 * math.sqrt(1 - (dz / .083) ** 2)
        q.tube(curve([(-w, -.044, dz), (-w * .82, -.016, dz * .8), (-.02, .001, dz * .55), (0, .004, dz * .5), (.02, .001, dz * .55), (w * .82, -.016, dz * .8), (w, -.044, dz)], 1), .0036, FRAME, n=5)
    q.ball(0, -.066, 0, .052, STRAW, sub=2, s=(1.12, .62, 1.38), bump=.35, bs=5)
    for i, (x, y, z, a) in enumerate(((-.026, -.038, -.03, .5), (.027, -.04, -.012, -.3), (-.02, -.037, .031, 1.2), (.025, -.042, .042, .2))):
        with q.at(x, y, z, ry=a, rx=-.25):
            egg_(q, .0218, n=9, dots=4, seed=i * 1.7, rows=6)
    # the geese
    lead = g.part("lead", P[0], dict(kind="slide", by=[0, .012, .05], back=.35))
    with lead.at(0, .012, .01, rx=-.06):
        goose(lead, 1.12, up=.3, fine=True, egg=False, key=True)
    for i, (nm, up, an, tm) in enumerate((("left1", .5, .12, .55), ("right1", .5, -.12, .55), ("left2", -.05, -.13, .7), ("right2", -.05, .13, .7))):
        p = g.part(nm, P[i + 1], dict(kind="tick", axis="z", angle=an, time=tm))
        with p.at(rx=-.05):
            goose(p, 1.0, up=up)
    k = g.part("key", (0, .026, -.105), dict(kind="step", axis="z", angle=.8, time=.25))
    wind_key(k, .025, .0055, .036, FRAME, n=10, q=4)
    x = g.loose("x_bird")
    with x.at(0, -.01, -.03):
        goose(x, 2.3, fine=True, egg=True, key=True, wings=False)
    w = g.loose("x_wing")
    with w.at(.025, .018, .02, s=2.5):
        flat(w, GW, .0046, WING_D)
        flat(w, [(.0, .024), (.034, .03), (.06, .021), (.078, -.002), (.066, -.02), (.04, -.016), (.0, -.014)], .0072, GOOSE)
        for i in range(3):
            flat(w, [(.03 + i * .017, -.012 - i * .001), (.041 + i * .017, -.012 - i * .001), (.043 + i * .0185, -.034), (.034 + i * .0185, -.034)][::-1], .0062, DOWN)
    e = g.loose("x_ball")
    egg_(e, .285, n=20, dots=22, seed=2, axis="x", rows=12, dot=.1)
