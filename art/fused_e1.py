"""Five guns that are the best of their own kind: a nail pistol with a see-saw between its barrels, a rifle laid out like a tram track, a butterfly of two bows, a tuning fork full of green light, and a planet with teeth for a ring."""
import fused_loose as loose
from fuse_lib import *


def rot(p, a):
    return (p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a))


def disc(m, x, y, z, r, w, mat, n=20, bev=.0015):
    """A round plate that stands upright, w thick, its middle at x"""
    m.cyl(x - w / 2, y, z, r, w, mat, n=n, axis="x", bev=bev)


def sector(m, r0, r1, a0, a1, y, h, mat, n=1, bev=0):
    """A piece of a flat ring round 0,0: angle 0 points to +X, 90 ahead"""
    A = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    m.prism([(r1 * cos(a), r1 * sin(a)) for a in A] + [(r0 * cos(a), r0 * sin(a)) for a in A[::-1]], h, mat, y=y, axis="y", bev=bev)


# ================================================================ Double Nailer: two barrels on one see-saw, two fans of nails for a bow tie
LEMON = M("f2cf2e", .34, .06, edge="fff3a6", vary=.03)
BLU = M("3f6489", .34, .4, edge="a8cdec")
INKY = M("22262c", .45, .05, edge="565d66")
IVO = M("f6f0df", .35, 0, edge="ffffff", vary=.02)
NAIL = M("cdd5da", .32, .5, edge="ffffff")
NT, NL, NP = .112, .01, Vector((0, .061, .2))  # upper barrel, lower barrel, the pin of the beam
NR = .036  # how far each barrel is from the middle of its way


def checks(m, r, z, w, n, rows, x=0, y=0, h=.0016):
    """A band of black and white squares round a barrel that lies along Z"""
    for j in range(rows):
        for i in range(n):
            a, c = 2 * PI * i / n, 2 * PI * (i + 1) / n
            z0, z1 = z + w * j / rows, z + w * (j + 1) / rows
            q = [(x + r * cos(e), y + r * sin(e), k) for e, k in ((a, z0), (c, z0), (c, z1), (a, z1))]
            m.faces(q, [(0, 1, 2, 3)], (IVO, INKY)[(i + j) % 2])
    m.lathe(x, y, z, [(r - .003, -h), (r + .0008, -h), (r + .0008, 0), (r - .001, 0)], NAIL, n=n, axis="z")
    m.lathe(x, y, z + w, [(r - .001, 0), (r + .0008, 0), (r + .0008, h), (r - .003, h)], NAIL, n=n, axis="z")


@fused("nailer+nailer", muzzle=[[0, NT, .35], [0, NL, .28]], L=dict(p=[0, -.075, .15]), sight=[0, .178, -.02], mag=[.12, .13, .03], off=[.2, .06, .04], act=[.0, .062, -.09],
       junk=[[.024, .02, .1], [-.024, .02, .1], [0, .148, .1], [0, -.022, .1]], flash=dict(kind="star", col="#ffe27a", size=.46),
       fx=[dict(kind="spark", at=[0, NT, .35], when="fire", col="#ffdc70", n=5), dict(kind="smoke", at=[0, NL, .29], when="fire", col="#e8ecee", n=2)])
def double_nailer(g):
    """Two short barrels hang on the ends of one see-saw: when one goes back the other comes forward. The nails wait in two fans that stand over the back like a bow tie."""
    b = g.body
    GR = curve([(0, .035, .0), (0, .0, -.002), (0, -.04, -.013), (0, -.08, -.027), (0, -.116, -.04)], 4)
    PO = curve([(0, .005, .126), (0, -.03, .14), (0, -.07, .15), (0, -.112, .157)], 4)

    def shape(t):
        # a round back that opens into two arms for the barrels and a tongue for the beam
        loft(t, [(0, .061, -.086, .012, .012), (0, .061, -.083, .026, .028), (0, .061, -.07, .036, .041), (0, .062, -.045, .0405, .05), (0, .062, -.015, .0385, .054), (0, .061, .02, .0325, .052), (0, .061, .045, .024, .036)], X, n=24, step=3)
        for s, y in ((1, NT), (-1, NL)):
            loft(t, [(0, .061 + s * .024, -.03, .031, .028), (0, .061 + s * .036, .01, .0305, .029), (0, y - s * .003, .055, .0275, .0275), (0, y, .1, .0255, .0255), (0, y, .128, .0255, .0255)], X, n=18, step=4)
        loft(t, [(0, .061, .0, .026, .034), (0, .061, .06, .019, .018), (0, .061, .12, .013, .011), (0, .061, .2, .013, .013)], X, n=12, step=3)
        t.cyl(-.021, NP.y, NP.z, .021, .042, X, n=18, axis="x")
        strap(t, GR, keys((0, .042), (.35, .034), (.7, .036), (1, .04)), keys((0, .07), (.3, .05), (.6, .049), (1, .056)), X)
        strap(t, PO, keys((0, .036), (.4, .03), (1, .036)), keys((0, .05), (.35, .031), (.7, .034), (1, .042)), X)
        loft(t, [(0, .1, -.035, .02, .012), (0, .118, -.012, .021, .018), (0, .124, .028, .019, .017), (0, .118, .075, .02, .018)], X, n=14, step=3)
    cast(b, LEMON, shape, voxel=.0032, smooth=10, tris=1900)
    for P, w, h in ((GR, .042, .058), (PO, .0385, .044)):
        q, d = Vector(P[-1]), (Vector(P[-1]) - Vector(P[-2])).normalized()
        strap(b, [q - d * .002, q + d * .004, q + d * .009], keys((0, w), (.5, w), (1, w - .008)), keys((0, h), (.5, h), (1, h - .008)), BLU, k=14)
    # black and white let into the grip and the post
    for P, w, h, u0, u1, nr, nc in ((GR, .0365, .036, .4, .9, 6, 3), (PO, .034, .0225, .42, .9, 5, 2)):
        K = len(P) - 1
        for s in (-1, 1):
            at = lambda u, v, o=0.: (lambda p, d: (s * (w / 2 + .0012 + o), p[1] + v * h * d.z, p[2] - v * h * d.y))(Vector(P[int(u * K)]).lerp(Vector(P[min(K, int(u * K) + 1)]), u * K % 1), (Vector(P[min(K, int(u * K) + 1)]) - Vector(P[max(0, int(u * K) - 1)])).normalized())
            rim = [(u0, -.5), (.65, -.5), (u1, -.5), (u1, .5), (.65, .5), (u0, .5)]
            b.tube([at(u, v, -.0004) for u, v in rim], .0022, BLU, n=5, closed=True)
            for i in range(nr):
                for j in range(nc):
                    A, B = u0 + (u1 - u0) * i / nr, u0 + (u1 - u0) * (i + 1) / nr
                    q = [at(A, j / nc - .5), at(B, j / nc - .5), at(B, (j + 1) / nc - .5), at(A, (j + 1) / nc - .5)]
                    b.faces(q, [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], (IVO, INKY)[(i + j) % 2])
    # collars where the barrels come out
    for y in (NT, NL):
        checks(b, .0268, .108, .016, 16, 2, y=y)
        b.lathe(0, y, .1255, [(.0268, 0), (.0268, .0045), (.018, .0055)], BLU, n=18, axis="z")
    trigger(b, z=.036, y=-.012, mat=NAIL, guard=None)
    side_loft(b, line([(.118, -.012), (.117, -.034), (.1, -.062), (.07, -.0695), (.035, -.067), (.014, -.06), (-.002, -.05)], 3), oval(.0066, .0034, 7), BLU)
    # the knot of the bow tie: a blue barrel nut with a pearl of glass
    b.lathe(0, .1405, -.012, [(0, 0), (.0085, .001), (.0135, .008), (.0145, .02), (.0145, .06), (.0135, .072), (.0085, .079), (0, .08)], BLU, n=14, axis="z")
    for s in (-1, 1):  # two screws where the halves of the casting meet
        for z, y, x in ((-.045, .061, .0402), (.012, .061, .0335)):
            screw(b, (s * x, y, z), (s, 0, 0), .0062, NAIL)
    # the beam
    a = math.atan2(NR, .051)
    L = math.hypot(NR, .051)
    k = g.part("beam", tuple(NP), dict(kind="swing", axis="x", angle=-2 * a, time=.26))
    R = .0225
    for s in (-1, 1):
        O = line([(-R, L), (-.0125, L * .6), (-.012, L * .45), (-.0245, 0), (-.012, -L * .45), (-.0125, -L * .6), (-R, -L)], 3)
        O = O + [(R * cos(q), -L + R * sin(q)) for q in [PI + PI * i / 8 for i in range(1, 8)]] + [(-z, y) for z, y in O[::-1]] + [(R * cos(q), L + R * sin(q)) for q in [PI * i / 8 for i in range(1, 8)]]
        k.prism([rot(p, -a) for p in O][::-1], .008, BLU, x=s * .037, axis="x", bev=.0018)
        for q, r in ((0, .0165), (L, .0135), (-L, .0135)):
            z, y = rot((0, q), -a)
            boss(k, s * .04, y, z, [(r, 0), (r, .003), (r - .002, .0045), (r * .55, .0045), (r * .45, .0075), (0, .0082)], NAIL if q else LEMON, s, n=16)
    # barrels
    for n, y, z in (("over", NT, NR), ("under", NL, -NR)):
        q = g.part(n, (0, y, NP.z + z), dict(kind="slide", by=[0, 0, -2 * z], back=.26))
        q.lathe(0, 0, -.125, [(0, 0), (.0165, 0), (.0165, .185), (.0175, .19), (.0175, .195)], BLU, n=18, axis="z")
        q.lathe(0, 0, .068, [(.017, 0), (.0225, .002), (.026, .012), (.0265, .03), (.0245, .038), (.0195, .041), (.0125, .041), (.0095, .03)], INKY, n=20, axis="z")
        q.torus(0, 0, .083, .0258, .0018, NAIL, n=20, k=5, axis="z")
        q.cyl(0, 0, .098, .0098, .003, HOLE, n=12, axis="z")
        q.cyl(-.036, 0, 0, .008, .072, NAIL, n=12, axis="x")
    # striker knob
    q = g.part("striker", (0, .061, -.08), dict(kind="slide", by=[0, 0, -.022], back=.16))
    q.lathe(0, 0, .01, [(0, -.034), (.009, -.034), (.0125, -.031), (.0125, -.024), (.0085, -.021), (.007, -.012), (.007, .0)], NAIL, n=14, axis="z")
    # bow tie
    for s in (-1, 1):
        f = g.part("fan" + "lr"[s < 0], (s * .006, .132, .028), dict(kind="drop", by=[s * .09, .05, 0]))
        with f.at(rz=s * math.radians(26)):
            A = 0 if s > 0 else 180
            sector(f, .024, .134, A - 35, A + 35, -.007, .004, BLU, n=8, bev=0)
            for r in (.052, .09):
                sector(f, r, r + .012, A - 35, A + 35, -.009, .003, LEMON, n=6)
            for i in range(9):
                r = math.radians(A - 30 + 7.5 * i)
                d = Vector((cos(r), 0, sin(r)))
                nail(f, d * .146 + Y * .0025, -d, .11, .0042, NAIL, n=5)
            for i in range(9):
                for j in range(2):
                    a0 = A - 34 + 68 / 9 * i
                    sector(f, .096 + .0125 * j, .1085 + .0125 * j, a0, a0 + 68 / 9, .006, .003, (IVO, INKY)[(i + j) % 2])
            for e in (-1, 1):
                sector(f, .018, .14, A + e * 37.5 - 2.2, A + e * 37.5 + 2.2, -.009, .02, LEMON, bev=.002)
            sector(f, .02, .05, A - 38, A + 38, .0065, .0045, LEMON, n=6, bev=.0012)


# ================================================================ Double Repeater: two rails with sleepers between, a fern for a stock, and one big ring that works both
IVR = M("f1e8d2", .33, 0, edge="fffdf4", vary=.03)
SKY = M("58aede", .3, .05, edge="c4ebff", vary=.04)
SKY_D = M("2f7fb4", .36, .1, edge="9fd6f6")
NIK = M("bcc6cc", .3, .55, edge="ffffff")
NIK_D = M("7f8b94", .38, .5, edge="dbe4ea")
RND = M("e0a848", .3, .5, edge="ffe6a8")
GLAS = Mat("e6f7ff", .12, glow=.25, rust=0, dirt=0, wear=0, vary=0)
BX, BY = .034, .047  # half the gauge of the track, and how high the barrels lie


@fused("repeater+repeater", muzzle=[[BX, BY, .68], [-BX, BY, .68]], L=dict(p=[0, -.024, .2]), sight=[0, .087, .0], butt=[0, -.035, -.375], mag=[.03, .0, -.2], off=[.12, -.08, -.16], act=[0, -.08, -.02],
       junk=[[.036, .01, .09], [-.036, .01, .09], [0, .03, .47], [0, -.03, .13]], flash=dict(kind="star", col="#fff0c0", size=.5),
       fx=[dict(kind="smoke", at=[BX, BY, .66], when="fire", col="#e8f2f8", n=2), dict(kind="smoke", at=[-BX, BY, .66], when="fire", col="#e8f2f8", n=2), dict(kind="spark", at=[0, .06, .08], when="fire", col="#ffd890", n=3)])
def double_repeater(g):
    """Two slim barrels lie side by side like the rails of a tram line, and run together behind into one trigger. The stock is a fern leaf cut from one ivory plate, with the rounds in two glass tubes down its middle."""
    b = g.body
    top = lambda z: .036 - .02 * math.sin(min(1, max(0, (-z - .02) / .2)) * PI) * .8 + .024 * max(0, (-z - .2) / .17)
    bot = lambda z: -.024 - .016 * max(0, min(1, (-z - .04) / .1)) - .108 * max(0, (-z - .1) / .27) ** 1.3
    mid = lambda z: .008 + .12 * (z + .02) * .75 if z < -.02 else .008
    hol = lambda y: -.372 + .016 * (1 - ((y + .045) / .1) ** 2)
    # the leaf
    zs = [-.036, -.06, -.1, -.14, -.18, -.22, -.26, -.3, -.335]
    O = [(z, top(z)) for z in zs] + [(hol(y), y) for y in (.06, .035, 0, -.045, -.085, -.12, -.145)] + [(z, bot(z)) for z in zs[::-1][1:]]

    def leaf(B, T, w, bend):
        d = Vector((T[0] - B[0], T[1] - B[1]))
        n = Vector((-d.y, d.x)).normalized()
        f = lambda t, s: (B[0] + d.x * t + n.x * (bend * sin(PI * t) + s * w * sin(PI * t ** .8)), B[1] + d.y * t + n.y * (bend * sin(PI * t) + s * w * sin(PI * t ** .8)))
        return [f(k / 5, 1) for k in range(6)] + [f(k / 5, -1) for k in range(4, 0, -1)]

    def holes(t):
        for i in range(4):
            z = -.128 - .052 * i
            for s in (-1, 1):
                e = z - (.052 if s < 0 else .05) - .004 * i
                e = max(e, -.348)
                y1 = (top(e) - .0135) if s > 0 else (bot(e) + .0105)
                y0 = mid(z) + s * .0175
                if i or s < 0:
                    t.prism(leaf((z, y0), (e, y1), .0098 + .0014 * i, .004 if s < 0 else .0025), .1, X, axis="x", bev=0)
        a, c = -.105, -.335
        t.prism([(a, mid(a) - .0108), (a, mid(a) + .0108), (c, mid(c) + .0108), (c, mid(c) - .0108)], .1, X, axis="x", bev=0)
    cut(b, IVR, lambda t: t.prism(line(O + [O[0]], 2)[:-1], .037, IVR, axis="x", bev=0), holes, bev=.0028)
    # butt plate
    strap(b, [(0, y, hol(y) - .003) for y in (.061, .043, .01, -.03, -.07, -.105, -.132, -.147)], keys((0, .03), (.2, .04), (.8, .04), (1, .03)), .009, NIK, k=12)

    # sky blue receiver: one neck behind, two shoulders in front
    def rec(t):
        loft(t, [(0, .006, -.036, .0195, .03), (0, .008, -.01, .021, .0325), (0, .012, .03, .026, .037), (0, .014, .075, .035, .034), (0, .014, .12, .038, .031), (0, .013, .14, .037, .03)], X, n=20, p=3, step=4)
        for s in (-1, 1):
            loft(t, [(0, .026, -.02, .014, .017), (s * .009, .034, .02, .0155, .0185), (s * .024, .044, .058, .0175, .0195), (s * BX, BY, .092, .0185, .0195), (s * BX, BY, .14, .0185, .0195)], X, n=14, step=4)
    cast(b, SKY, rec, voxel=.0032, smooth=8, tris=1250)
    loft(b, [(0, .004, -.05, .0195, .0305), (0, .0045, -.046, .0225, .0335), (0, .006, -.03, .0235, .035), (0, .006, -.027, .021, .032)], NIK, n=20, p=5, step=1)
    # the two rails run together on its back and go on as one along the comb
    for s in (-1, 1):
        P = curve([(0, .0445, -.022), (s * .0035, .0465, -.004), (s * .012, .0555, .024), (s * .026, .0635, .054), (s * BX, .0665, .088), (s * BX, .067, .135)], 3)
        strap(b, P, .0065, .004, NIK, k=6)
    strap(b, [(0, top(z) + .0006, z) for z in (-.036, -.07, -.105, -.14, -.18, -.22, -.26, -.3, -.335, -.365)], .009, .0045, NIK, k=6)
    # fore-end: a slim boat with leaves cut through it
    F = [(0, .008, .138, .035, .03), (0, .0, .2, .031, .032), (0, .004, .28, .029, .03), (0, .014, .38, .027, .0215), (0, .025, .48, .0255, .012), (0, .0305, .55, .024, .006)]
    cut(b, SKY, lambda t: loft(t, F, X, n=16, p=2.8, step=3), lambda t: [t.prism(leaf((z, .0225), (z + .062, y), w, .003), .1, X, axis="x", bev=0) for z, y, w in ((.262, -.0125, .0125), (.33, .0015, .0105), (.396, .0125, .0075))], bev=.0012)
    loft(b, [(0, .008, .134, .0385, .033), (0, .008, .146, .0385, .033)], NIK, n=20, p=3, step=1)
    # track
    for s in (-1, 1):
        b.cyl(s * BX, BY, .1, .0112, .55, NIK, n=16, axis="z")
        b.lathe(s * BX, BY, .138, [(.0195, 0), (.021, .0015), (.021, .008), (.0165, .0115), (.0145, .03), (.0112, .034)], NIK, n=16, axis="z")
        b.lathe(s * BX, BY, .64, [(.0112, 0), (.0135, .003), (.0135, .014), (.0155, .022), (.0165, .038), (.0145, .041), (.0085, .041), (.007, .03)], NIK, n=16, axis="z")
        b.cyl(s * BX, BY, .672, .0072, .002, HOLE, n=12, axis="z")
    for i in range(7):
        z, w = .215 + .062 * i, .118 - .0035 * i
        b.box(0, BY - .0185, z, w, .013, .021, IVR, bev=.003)
        for s in (-1, 1):
            b.box(s * BX, BY - .006, z, .031, .009, .011, NIK_D, bev=0)
    b.box(0, BY - .009, .651, .07, .018, .013, SKY, bev=.003)
    b.rod((0, BY, .651), (0, .08, .651), .0028, NIK, 6)
    b.ball(0, .083, .651, .0052, RND, sub=1)
    # peep sight on a stalk between the rails
    b.cyl(0, .05, .012, .0075, .008, NIK, n=12, bev=.0015)
    b.rod((0, .055, .012), (0, .078, .012), .003, NIK, 6)
    ring(b, (0, .087, .012), Z, .0095, .0026, NIK, n=16, k=5)
    # trigger, and a blue screw on either side
    trigger(b, z=.03, y=-.018, mat=RND, guard=None)
    for s in (-1, 1):
        boss(b, s * .025, .012, .03, [(.0135, 0), (.0135, .002), (.0115, .0032), (0, .0032)], NIK, s, n=16)
        boss(b, s * .0275, .012, .03, [(.008, 0), (.007, .0016), (0, .0022)], RND, s, n=12)
        for z in (-.1, -.338):  # caps of the glass tubes
            b.cyl(s * .0088, mid(z) , z - .004, .0088, .008, NIK, n=12, axis="z")
        b.rod((s * .0172, mid(-.102) + .003, -.104), (s * .0172, mid(-.334) + .003, -.334), .0011, GLAS, 4)
    # rounds in the two tubes, all pushed on by one place
    q = g.part("rounds", (0, mid(-.22), -.22), dict(kind="slide", by=[0, 0, .031], back=.2))
    tilt = math.atan(.09)
    with q.at(rx=-tilt):
        for s in (-1, 1):
            for i in range(6):
                q.lathe(s * .0088, 0, -.103 + .0305 * i, [(0, 0), (.0074, 0), (.0074, .0165), (.0052, .0235), (0, .027)], RND, n=7, axis="z")
            spring(q.at(s * .0088, 0, -.1045, rx=-PI / 2), .006, .0011, .012, 2, NIK, seg=8, n=4)
            q.stack.pop()
    # two bolts with ball handles
    q = g.part("bolts", (0, BY, .07), dict(kind="slide", by=[0, .004, -.045], back=.22))
    for s in (-1, 1):
        q.lathe(s * BX, .004, -.028, [(0, 0), (.006, .001), (.0095, .006), (.0095, .058), (0, .058)], NIK_D, n=12, axis="z")
        q.rod((s * BX, .008, -.018), (s * (BX + .025), .014, -.018), .0032, NIK, 6)
        q.ball(s * (BX + .028), .0148, -.018, .0072, RND, sub=2)
    # the lever: a bar under the neck that ends in a ring as big as a tram strap
    v = g.part("lever", (0, -.018, .078), dict(kind="open", axis="x", angle=-.62, when="fire"))
    strap(v, curve([(0, .006, .004), (0, -.016, .0), (0, -.032, -.016), (0, -.036, -.042), (0, -.043, -.081)], 4), keys((0, .017), (1, .012)), keys((0, .013), (.4, .008), (1, .008)), NIK, k=10)
    v.cyl(-.0125, 0, .002, .0068, .025, RND, n=12, axis="x", bev=.001)
    C0 = (-.074, -.112)
    P = [(0, C0[0] + .046 * sin(2 * PI * i / 24), C0[1] + .046 * cos(2 * PI * i / 24)) for i in range(24)]
    v.tube(P, .0062, NIK, n=7, closed=True)
    P = [(0, C0[0] + .046 * sin(a), C0[1] + .046 * cos(a)) for a in [math.radians(200 + 14 * i) for i in range(11)]]
    v.tube(P, .0084, IVR, n=8)
    for a in (200, 340):
        a = math.radians(a)
        v.tube([(0, C0[0] + .046 * sin(a + e), C0[1] + .046 * cos(a + e)) for e in (-.13, -.09, .09, .13)], .0096, SKY_D, n=8)


# ================================================================ Double Crossbow: two bows that are the four wings of a butterfly
SAF = M("ee8a1e", .34, .04, edge="ffd896", vary=.05)
SAF_L = M("f79a22", .3, .02, edge="ffcf80", vary=.05)
WAL_K = M("5c3324", .4, 0, vary=.16, scale=7, streak=.3, edge="a8745a")
FELT_K = M("b4571a", .95, 0, wear=0)
SILV = M("cfd2d6", .28, .5, edge="ffffff")
SILV_D = M("8b8f98", .38, .45, edge="e2e6ec")
EYE = Mat("ffb030", .12, .1, glow=.35, rust=0, dirt=0, wear=0, vary=0)
IVB = M("f4ead2", .4, 0, edge="ffffff", vary=.02)
BOW_C = M("f7efdc", .7, 0, vary=.02)
UP_, LO_ = .09, .046  # how high the two bolts lie
WINGS = (  # name, root, front edge, rear edge, where the string is caught
    ("upper", (.016, .074, .335), [(.05, .092, .392), (.11, .126, .452), (.19, .17, .492), (.262, .206, .496), (.312, .228, .458)], [(.055, .092, .345), (.12, .126, .362), (.185, .16, .39), (.24, .188, .416), (.288, .213, .43)], (0, UP_, .085)),
    ("lower", (.016, .026, .3), [(.045, .006, .335), (.09, -.028, .35), (.145, -.07, .34), (.195, -.106, .312), (.236, -.134, .262)], [(.045, .006, .285), (.085, -.024, .258), (.13, -.058, .238), (.175, -.09, .232), (.216, -.119, .243)], (0, LO_, .075)),
)


def wing(m, s, root, lead, trail, nut, big):
    """One wing: a bow limb in front, a thin rib behind, silk lacquer between them with silver veins, and a dark edge with pale spots. Drawn from its root"""
    o = Vector((s * root[0], root[1], root[2]))
    P = lambda q: Vector((s * q[0], q[1], q[2])) - o
    A = [Vector(p) for p in curve([(0, 0, .008)] + [tuple(P(q)) for q in lead], 2)]
    B = [Vector(p) for p in curve([(0, 0, -.008)] + [tuple(P(q)) for q in trail], 2)]
    N = len(A) - 1
    up = (A[-1] - A[0]).cross(B[-1] - A[0]).normalized()
    if up.y < 0:
        up = -up
    at = lambda i, v: A[i].lerp(B[i], v) + up * (.012 * sin(PI * v) * sin(PI * min(1, i / N * 1.1))) + (A[i] - A[max(0, i - 1)]).normalized() * (.016 * sin(PI * v) if i == N else 0)
    V = (0, .28, .52, .76, 1)
    edge = N - 3
    for lo, hi, mat in ((0, edge, SAF_L), (edge, N, WAL_K)):
        vs, fs = [], []
        for side in (1, -1):
            for i in range(lo, hi + 1):
                vs += [tuple(at(i, v) + up * side * .0016) for v in V]
        n, k = hi - lo + 1, len(V)
        for q in range(2):
            for i in range(n - 1):
                for j in range(k - 1):
                    c = q * n * k + i * k + j
                    f = (c, c + 1, c + k + 1, c + k)
                    p = [Vector(vs[e]) for e in f]
                    fs.append(f if (p[2] - p[0]).cross(p[3] - p[1]).dot(up) * (1 - 2 * q) > 0 else f[::-1])
        m.faces(vs, fs, mat, soft=60)
    m.tube([tuple(at(N, v)) for v in V], .0024, SILV_D, n=5)
    for v in V[1:-1]:
        m.tube([tuple(at(i, v) + up * .0014) for i in range(1, edge + 1)], .0021, SILV, n=3, r2=.0013)
    m.tube([tuple(at(edge, v) + up * .0014) for v in V], .0019, SILV, n=5)
    for i, v, r in ((N - 2, .24, .0065), (N - 2, .5, .0078), (N - 2, .76, .0065), (N - 1, .33, .0048), (N - 1, .68, .0048)):
        c = at(i, v)
        with aim(m, c - up * .0028, c + up):
            m.cyl(0, 0, 0, r, .0056, IVB, n=6 if r < .005 else 7)
    k = 1 if big else .85
    strap(m, A, keys((0, .021 * k), (1, .011 * k)), keys((0, .018 * k), (.5, .013 * k), (1, .008)), WAL_K, side=up, k=6)
    m.tube([tuple(p + up * .0098 * k * (1 - .4 * i / N)) for i, p in enumerate(A)], .0022, SILV, n=4)
    m.tube([tuple(p) for p in B], .004 * k, SILV_D, n=5, r2=.0024)
    # silver at root and tip
    strap(m, A[1:4], .0235 * k, .0205 * k, SILV, side=up, k=8)
    d = (A[-1] - A[-2]).normalized()
    strap(m, [A[-1] - d * .02, A[-1] - d * .004, A[-1] + d * .012], .0135, .011, SILV, side=up, k=8)
    m.ball(*(A[-1] + d * .014), .0068, SILV, sub=1)
    q, t = Vector(nut) - o, A[-1] + d * .004
    e = (q - t).normalized()
    m.rod(t, q, .0021, BOW_C, 4)
    m.rod(t - e * .004, t + e * .035, .0036, SAF, 6)
    m.rod(q - e * .03, q, .0036, SAF, 6)


@fused("crossbow+crossbow", muzzle=[[0, UP_, .56], [0, LO_, .5]], L=dict(p=[0, -.034, .15]), sight=[0, .142, -.02], butt=[0, -.01, -.335], mag=[0, .1, .2], off=[.1, .14, -.05], act=[0, .1, .1], back=[0, .1, .02],
       junk=[[.026, .01, .2], [-.026, .01, .2], [.024, .0, -.17], [-.024, .0, -.17]], flash=dict(kind="ring", col="#ffdc9a", size=.26),
       fx=[dict(kind="smoke", at=[0, UP_, .5], when="fire", col="#ffeccc", n=2)])
def double_crossbow(g):
    """Two bows cross in an X, one reaching up and forward, one down and back, and from above they are a butterfly. Its body is the stock, its feelers are the sight."""
    b = g.body

    ST = [(0, -.012, -.33, .017, .052), (0, -.008, -.27, .0215, .049), (0, .002, -.2, .0215, .038), (0, .014, -.12, .0185, .027), (0, .022, -.05, .0185, .027), (0, .026, .02, .0195, .034), (0, .026, .1, .0205, .034), (0, .028, .19, .022, .035), (0, .036, .26, .029, .042), (0, .044, .31, .0335, .048), (0, .044, .35, .029, .041), (0, .044, .375, .02, .027)]

    def at(z):
        """Middle, half width and half height of the body at z"""
        for i, (p, q) in enumerate(zip(ST, ST[1:])):
            if z <= q[2]:
                k, o, e = (z - p[2]) / (q[2] - p[2]), ST[max(0, i - 1)], ST[min(len(ST) - 1, i + 2)]
                return tuple(.5 * (2 * p[j] + (q[j] - o[j]) * k + (2 * o[j] - 5 * p[j] + 4 * q[j] - e[j]) * k * k + (3 * p[j] - o[j] - 3 * q[j] + e[j]) * k ** 3) for j in (1, 3, 4))
    GR = curve([(0, .02, -.02), (0, -.02, -.024), (0, -.06, -.036), (0, -.1, -.05), (0, -.124, -.058)], 4)

    def body(t):
        loft(t, ST, X, n=20, p=2.5, step=4)
        strap(t, GR, keys((0, .036), (.45, .031), (.8, .034), (1, .037)), keys((0, .06), (.4, .044), (.75, .043), (1, .05)), X)

    def slots(t):
        t.box(0, .0265, .148, .1, .0285, .166, X, bev=0)  # a window for the lower bolt and its string
        t.box(0, LO_ - .0065, .3, .013, .013, .3, X, bev=0)
        t.box(0, UP_ - .0075, .32, .016, .05, .24, X, bev=0)
    cut(b, WAL_K, lambda t: cast(t, X, body, voxel=.0036, smooth=8, tris=960), slots, bev=0, soft=45)
    b.box(0, .0262, .148, .0375, .002, .163, FELT_K, bev=0)
    # silver rings, closer together toward the end
    for z, h in ((-.105, .003), (-.15, .0035), (-.198, .004), (-.25, .0045), (.232, .004)):
        y, w, q = at(z)
        h += .0012
        loft(b, [(0, y, z - h, w - .003, q - .003), (0, y, z - h * .55, w + .0034, q + .0036), (0, y, z + h * .55, w + .0034, q + .0036), (0, y, z + h, w - .003, q - .003)], SILV, n=14, p=2.5, step=1)
    # shoulder pad: a hollow of saffron leather in a silver rim
    loft(b, [(0, -.0115, -.322, .0195, .053), (0, -.012, -.33, .0205, .0545), (0, -.012, -.336, .0195, .0535)], SILV, n=18, p=2.5, step=1)
    loft(b, [(0, -.012, -.334, .0185, .0525), (0, -.012, -.343, .0175, .051), (0, -.012, -.347, .013, .046)], SAF, n=18, p=2.5, step=1)
    # silk cord round the grip, a silver foot below
    for i in range(5):
        u = .38 + .112 * i
        k = u * (len(GR) - 1)
        p, d = Vector(GR[int(k)]).lerp(Vector(GR[int(k) + 1]), k % 1), (Vector(GR[int(k) + 1]) - Vector(GR[int(k)])).normalized()
        w, h = keys((0, .036), (.45, .031), (.8, .034), (1, .037))(u) / 2 + .0008, keys((0, .06), (.4, .044), (.75, .043), (1, .05))(u) / 2 + .0008
        f = Vector((0, -d.z, d.y))
        b.tube([tuple(p + X * w * x + f * h * y) for x, y in oval(1, 1, 10, 2.3)], .0068, SAF, n=5, closed=True)
    q, d = Vector(GR[-1]), (Vector(GR[-1]) - Vector(GR[-2])).normalized()
    strap(b, [q - d * .004, q + d * .005, q + d * .011], keys((0, .039), (.5, .04), (1, .03)), keys((0, .053), (.5, .054), (1, .042)), SILV, k=14)
    trigger(b, z=.028, y=-.008, mat=SAF, guard=SILV, z1=.098, low=-.06)
    # the rail: a little arcade that carries the upper bolt over the lower
    cut(b, SILV, lambda t: t.prism([(.034, .056), (.27, .056), (.27, .0845), (.052, .0845), (.04, .08), (.034, .07)], .0135, X, axis="x", bev=0), lambda t: [t.prism([(z - .011, .05), (z + .011, .05), (z + .011, .066), (z + .006, .0748), (z - .006, .0748), (z - .011, .066)], .1, X, axis="x", bev=0) for z in (.056, .092, .128, .164, .2)] + [t.cyl(0, UP_ + .001, 0, .0062, .4, X, n=8, axis="z")], bev=.0008)
    # head: silver, with two amber eyes and a mouth for the lower bolt
    b.lathe(0, .044, .366, [(.0, 0), (.0225, .0), (.0265, .005), (.0255, .017), (.0195, .03), (.012, .038), (.0085, .039), (.0075, .03), (0, .03)], SILV, n=16, axis="z")
    b.cyl(0, .044, .397, .0076, .002, HOLE, n=10, axis="z")
    for s in (-1, 1):
        with aim(b, (s * .012, .0503, .3822), (s * .012 + s * .9, .0503 + .42, .4822)):
            b.lathe(0, .009, 0, [(.0108, 0), (.0095, .004), (.0055, .0072), (0, .0082)], EYE, n=11)
        ring(b, (s * .0195, .0533, .3825), (s * .9, .42, .1), .0112, .0019, SILV_D, n=14, k=4)
        # feelers: they are the sight
        P = curve([(s * .008, .066, .374), (s * .013, .1, .392), (s * .022, .136, .43), (s * .036, .158, .482), (s * .054, .158, .512), (s * .06, .144, .506), (s * .053, .138, .494)], 2)
        b.tube(P, .0038, SILV, n=5, r2=.0022)
        b.ball(*P[-1], .0066, SAF, sub=1)
    # windlass: a spool over the wrist, two cranks, a toothed wheel
    for s in (-1, 1):
        strap(b, [(s * .0165, .022, -.075), (s * .0185, .044, -.072), (s * .0185, .068, -.068)], .005, keys((0, .026), (1, .013)), SILV, k=8)
    w = g.part("windlass", (0, .066, -.068), dict(kind="step", axis="x", angle=2.1, time=.4))
    w.cyl(-.03, 0, 0, .0045, .06, SILV_D, n=8, axis="x")
    w.lathe(-.0155, 0, 0, [(0, 0), (.0125, 0), (.0125, .003), (.0085, .005), (.0085, .026), (.0125, .028), (.0125, .031), (0, .031)], WAL_K, n=11, axis="x")
    for i in range(5):
        w.torus(-.0085 + .0042 * i, 0, 0, .0092, .0021, BOW_C, n=8, k=3, axis="x")
    sawdisc(w, -.0245, 0, 0, .0165, 10, .003, SAF, bite=.2)
    for s in (-1, 1):
        k = s
        strap(w, [(s * .0315, 0, 0), (s * .0315, k * .017, 0), (s * .0315, k * .034, 0)], .004, keys((0, .011), (1, .0075)), SILV, side=X, k=8)
        w.cyl(s * .0315 if s > 0 else -.0535, k * .034, 0, .0058, .022, SAF, n=10, axis="x", bev=.0015)
    # two bolts, loosed together, and the claws that hold the strings
    q = g.part("bolts", (0, UP_, .085), dict(kind="slide", by=[0, 0, -.075], back=.4))
    for y, L in ((0, .44), (LO_ - UP_, .37)):
        q.cyl(0, y, 0, .0044, L, IVB, n=7, axis="z")
        q.lathe(0, y, L - .004, [(.0044, 0), (.0068, .003), (.0068, .012), (.0085, .018), (.0055, .034), (0, .056)], SILV, n=8, axis="z")
    with q.at(0, 0, 0):
        fletch(q, .012, .07, .015, .0042, SAF, turn=0, n=3)
    q.box(0, -.012, -.006, .013, .017, .016, SILV_D, bev=.003)
    q.box(0, LO_ - UP_ - .006, -.006, .012, .013, .014, SILV_D, bev=.003)
    for s in (-1, 1):
        for nm, root, lead, trail, nut in WINGS:
            big = nm == "upper"
            w = g.part(nm + "lr"[s < 0], (s * root[0], root[1], root[2]), dict(kind="swing", axis="z", angle=s * (-.16 if big else .22), time=.32))
            wing(w, s, root, lead, trail, nut, big)


# ================================================================ Double Arc Rod: a tuning fork as long as a leg, full of green light
GRNS = [Mat(c, .08, .05, glow=q, rust=0, dirt=0, wear=.15, vary=.03, edge="d6ffec") for c, q in (("08714a", .05), ("0a8255", .08), ("0d9763", .12), ("12b377", .18), ("22cf8c", .28))]
SILKG = M("1f7d58", .55, .05, edge="8fe0bd", vary=.08)
COP = M("dc7f48", .27, .5, edge="ffc8a0", vary=.05)
COP_D = M("8e4c2e", .4, .45, edge="e09a6c", vary=.06)
LEA = M("26302f", .62, 0, edge="6f8581", vary=.08)
PORC = M("f2f1ea", .22, 0, edge="ffffff", vary=.02)
FELT = M("b8283a", .9, 0, edge="e07078", vary=.06)
TILT = -.62  # the fork leans over, so that it is seen from the side and from above
PRONG = [(.0, .012, .205), (.0, .042, .228), (.0, .076, .272), (.0, .1, .335), (.0, .108, .41), (.0, .1, .49), (.0, .081, .57), (.0, .061, .64), (.0, .05, .69)]


def lean(p):
    """From the fork's own upright place to where it stands on the gun"""
    x, y, z = p
    return (x * cos(TILT) - y * sin(TILT), x * sin(TILT) + y * cos(TILT), z)


@fused("arcrod+arcrod", muzzle=[0, 0, .74], L=dict(p=[0, -.024, .1]), junk=[[.03, .02, .17], [-.03, -.02, .17], [0, .032, -.02]], mag=[0, -.01, -.2], off=[.1, -.1, -.14], act=[.05, .05, .19],
       flash=dict(kind="star", col="#8dffcf", size=.62),
       fx=[dict(kind="arc", at=list(lean((0, .074, .335))), to=list(lean((0, .02, .4))), when="fire", col="#a8ffdc", n=4), dict(kind="arc", at=list(lean((0, .078, .47))), to=list(lean((0, -.078, .47))), when="always", col="#6dffc0", n=2),
           dict(kind="arc", at=list(lean((0, .055, .58))), to=list(lean((0, -.055, .58))), when="fire", col="#c6ffe8", n=6), dict(kind="arc", at=list(lean((0, .03, .722))), to=list(lean((0, -.03, .722))), when="always", col="#d8fff0", n=3)])
def double_arc_rod(g):
    """A tuning fork: a felt hammer strikes it, the two green prongs sing, and the note climbs between them as sparks until it jumps off the copper balls."""
    b = g.body
    # handle: leather with a swell for each hand, a strip of it laid on in a spiral
    H = [(.0205, 0), (.0215, .02), (.024, .05), (.0245, .075), (.022, .105), (.0185, .135), (.0175, .165), (.0185, .195), (.0215, .235), (.0225, .27), (.021, .305), (.0195, .33)]

    def hr(z):
        for (r0, a), (r1, c) in zip(H, H[1:]):
            if z <= c:
                return r0 + (r1 - r0) * (z - a) / (c - a)
        return H[-1][0]
    b.lathe(0, 0, -.185, [(0, 0)] + H + [(0, .33)], LEA, n=16, axis="z")
    for z0, z1, n in ((.008, .15, 6), (.205, .315, 5)):
        helix(b, 0, .0021, -.185 + z0, -.185 + z1, n, LEA, per=8, n=3, rk=lambda t: hr(z0 + (z1 - z0) * t) + .0006)
    for z in (-.034, .014):
        b.lathe(0, 0, z, [(.017, -.006), (.0215, -.005), (.0232, 0), (.0215, .005), (.017, .006)], COP, n=18, axis="z")
    for i in range(5):
        b.torus(0, 0, -.0245 + .0073 * i, .0182, .0036, SILKG, n=12, k=4, axis="z")
    # foot: a socket for the jar
    b.lathe(0, 0, -.2, [(0, 0), (.021, 0), (.0265, .003), (.0275, .01), (.0255, .017), (.0225, .02), (.0225, .024), (.0205, .026)], COP, n=20, axis="z")
    q = g.part("jar", (0, 0, -.2), dict(kind="drop", by=[0, -.03, -.12]))
    q.lathe(0, 0, -.062, [(0, 0), (.012, .001), (.0205, .007), (.0235, .017), (.0235, .05), (.02, .06), (0, .06)], GRNS[2], n=16, axis="z")
    q.lathe(0, 0, -.074, [(0, 0), (.006, .001), (.0085, .006), (.008, .011), (.014, .015), (.0195, .019), (.0165, .022)], COP, n=14, axis="z")
    for i in range(4):
        a = PI / 4 + i * PI / 2
        q.tube([(cos(a) * r, sin(a) * r, z) for r, z in ((.015, -.058), (.0225, -.052), (.0252, -.042), (.0252, -.012), (.023, .0))], .0021, COP, n=4)
    # copper socket that opens into the fork
    def fork(t):
        t.lathe(0, 0, .15, [(0, 0), (.0225, 0), (.0245, .03), (.0265, .05), (.0265, .068), (.021, .08), (0, .084)], X, n=22, axis="z")
        for s in (-1, 1):
            P = curve([(0, s * y, z) for _, y, z in PRONG[:4]], 4)
            strap(t, P, keys((0, .045), (.5, .04), (1, .036)), keys((0, .05), (.5, .04), (1, .036)), X, k=12, sq=1)
    # turned rings where it takes the handle, one of porcelain
    b.lathe(0, 0, .128, [(.018, 0), (.0255, .001), (.0275, .005), (.0255, .009), (.0235, .0105)], COP, n=20, axis="z")
    b.lathe(0, 0, .137, [(.022, 0), (.0285, .001), (.0305, .006), (.0285, .011), (.022, .012)], PORC, n=20, axis="z")
    b.lathe(0, 0, .147, [(.022, 0), (.0285, .001), (.031, .005), (.031, .012), (.028, .017), (.0255, .018)], COP, n=20, axis="z")
    with b.at(rz=TILT):
        cast(b, COP, fork, voxel=.0032, smooth=10, tris=930)
        # a doorbell's two coils in the crotch
        for s in (-1, 1):
            b.lathe(s * .0135, 0, .232, [(0, 0), (.0112, 0), (.0112, .003), (.009, .0035), (.009, .031), (.0112, .0315), (.0112, .035), (0, .037)], SILKG, n=11, axis="z")
            b.cyl(s * .0135, 0, .264, .0118, .003, COP, n=12, axis="z")
    # the prongs: five glass beads each, brighter toward the end
    for s in (-1, 1):
        P = [Vector((0, s * y, z)) for _, y, z in curve(PRONG[3:], 6)]
        N = len(P) - 1
        o = P[0]
        m = g.part("prong" + "ab"[s < 0], lean(o), dict(kind="swing", axis=list(lean((1, 0, 0))), angle=-s * .06, time=.3))
        m.at(rz=TILT)
        rad = lambda t: .0152 - .005 * t
        d = lambda i: (P[min(N, i + 1)] - P[max(0, i - 1)]).normalized()
        S = N // 5
        for j in range(5):
            i0, i1 = j * S, (j + 1) * S
            sweep(m, [tuple(p - o) for p in P[i0:i1 + 1]], oval(1, 1, 12, 2), GRNS[j], scale=lambda t: rad((j + t) / 5) * (.82 + .42 * sin(PI * t) ** .7))
        for j in range(6):
            i = j * S
            e, R_ = d(i), rad(j / 5)
            with aim(m, P[i] - o - e * .006, P[i] - o + e):
                m.lathe(0, 0, 0, [(R_ * .8, .0005), (R_ * 1.3, .003), (R_ * 1.3, .009), (R_ * .8, .0115)], COP, n=14)
            if j < 5:  # beads that face each other: the rungs the sparks climb
                n = Vector((0, -s, 0))
                n = (n - e * n.dot(e)).normalized()
                p = P[i] - o
                m.rod(p + n * R_ * 1.1, p + n * (R_ + .012), .0042, COP_D, 5)
                with aim(m, p + n * (R_ + .0085), p + n * 2):
                    r = .0088 - .0006 * j
                    m.lathe(0, 0, 0, [(0, 0), (r * .75, r * .35), (r, r), (r * .75, r * 1.65), (0, r * 2)], COP, n=8)
        q, e = P[-1] - o, d(N)
        with aim(m, q + e * .005, q + e):
            m.lathe(0, 0, 0, [(.0105, 0), (.0178, .002), (.0178, .007), (.0125, .0095), (.0165, .012), (.0165, .017), (.0115, .0195), (.0115, .024)], PORC, n=11)
            m.lathe(0, .02, 0, [(.0, 0)] + [(.0275 * sin(a), .0275 - .0275 * cos(a)) for a in [PI * i / 9 for i in range(1, 9)]] + [(0, .055)], COP, n=16)
            m.torus(0, .0475, 0, .0276, .0018, COP_D, n=16, k=3)
        m.stack.pop()
    # the hammer: a leaf spring with a felt head, between the prongs like the clapper of a doorbell
    h = g.part("hammer", (0, 0, .262), dict(kind="swing", axis=list(lean((1, 0, 0))), angle=-.4, time=.13))
    with h.at(rz=TILT):
        strap(h, [(0, 0, -.012), (0, 0, .04), (0, 0, .125)], keys((0, .024), (.5, .015), (1, .013)), .0046, STEEL, side=X, k=6)
        h.box(0, -.0045, .012, .03, .009, .012, COP, bev=.002)
        h.lathe(0, -.0145, .143, [(0, 0), (.0155, 0), (.018, .0035), (.018, .0255), (.0155, .029), (0, .029)], COP, n=14)
        for s in (-1, 1):
            with h.at(0, s * .0145, .143, rx=0 if s > 0 else PI):
                h.lathe(0, 0, 0, [(.0165, 0), (.0205, .0035), (.0205, .01), (.015, .0175), (0, .0205)], FELT, n=12)


# ================================================================ Double Sawcaster: a planet with teeth for a ring
JET = M("23272f", .24, .08, edge="7d8796", vary=.03)
RUB = M("191b20", .7, 0, edge="4c525c", vary=.04)
ORA = M("f2641c", .3, .04, edge="ffc08a", vary=.03)
NIKB = M("c3cbd1", .34, .5, edge="ffffff", vary=.07, streak=.15)
NIKD = M("7c868f", .4, .5, edge="d5dde4")
SAWW = M("d5dbdf", .27, .5, edge="ffffff", vary=.04)
SAWB = M("a3b1bd", .3, .5, edge="ffffff", vary=.05)
GC = Vector((0, .085, .3))  # the middle of the globe
ROLL = math.radians(17)  # its axis leans, as the axis of a globe does


def roll(p):
    x, y, z = p
    return (x * cos(ROLL) - y * sin(ROLL), x * sin(ROLL) + y * cos(ROLL), z)


def on(p):
    """A place in the globe's own leaning frame, as a place on the gun"""
    return tuple(GC + Vector(roll(p)))


@fused("sawcaster+sawcaster", muzzle=[0, .085, .46], L=dict(p=[.004, -.022, .115]), junk=[[.036, .1, .0], [-.05, .05, -.05], [0, .112, .07], [-.02, -.03, .06]], mag=[.13, .13, .34], off=[.24, .08, .1], act=[.085, .07, -.06], back=[.085, .1, -.09],
       flash=dict(kind="spit", col="#ffd9a0", size=.42),
       fx=[dict(kind="spark", at=list(on((.047, 0, -.15))), when="fire", col="#ffb45a", n=8), dict(kind="spark", at=list(on((0, 0, .15))), when="fire", col="#fff0d0", n=6), dict(kind="glow", at=list(on((0, 0, 0))), when="hot", col="#ff8030", n=3)])
def double_sawcaster(g):
    """A globe that cuts: a wide toothed ring lies round it like the ring of a planet, an upright blade spins inside, and a nickel meridian open in front holds both."""
    b = g.body
    lm = math.radians(214)
    LM = on((0, .18 * sin(lm), .18 * cos(lm)))  # where the lower arm holds the meridian

    def shape(t):
        # a fan motor, a neck above and an arm below that meet the meridian
        t.lathe(0, .062, -.115, [(0, 0), (.036, .0), (.05, .01), (.0575, .032), (.0575, .06), (.05, .095), (.036, .12), (.0, .13)], X, n=26, axis="z")
        loft(t, [(0, .064, -.03, .034, .036), (0, .07, .03, .025, .026), (0, .08, .075, .0165, .0185), (0, .085, .118, .015, .018)], X, n=16, step=4)
        loft(t, [(0, .03, -.03, .03, .03), (0, .005, .02, .0225, .021), (0, -.018, .07, .017, .016), (.004, -.025, .115, .0165, .0155), (LM[0] - .008, LM[1] - .002, LM[2] - .022, .0155, .0155), (LM[0], LM[1], LM[2], .0145, .0155)], X, n=16, step=4)
        strap(t, GR, keys((0, .042), (.4, .033), (1, .036)), keys((0, .07), (.4, .046), (1, .05)), X)
    GR = curve([(0, .02, -.005), (0, -.02, -.008), (0, -.06, -.019), (0, -.1, -.032), (0, -.122, -.039)], 4)
    cast(b, JET, shape, voxel=.0036, smooth=8, tris=1700)
    # grip: black rubber ribs, a nickel foot
    for i in range(6):
        u = .36 + .098 * i
        k = u * (len(GR) - 1)
        p, d = Vector(GR[int(k)]).lerp(Vector(GR[int(k) + 1]), k % 1), (Vector(GR[int(k) + 1]) - Vector(GR[int(k)])).normalized()
        strap(b, [p - d * .0052, p, p + d * .0052], keys((0, .034), (.5, .0405), (1, .034)), keys((0, .046), (.5, .0535), (1, .046)), RUB, k=12)
    q, d = Vector(GR[-1]), (Vector(GR[-1]) - Vector(GR[-2])).normalized()
    strap(b, [q - d * .002, q + d * .005, q + d * .01], keys((0, .038), (.5, .039), (1, .03)), keys((0, .052), (.5, .053), (1, .043)), NIKB, k=14)
    trigger(b, z=.036, y=-.006, mat=ORA, guard=None)
    side_loft(b, line([(.088, -.028), (.09, -.046), (.076, -.064), (.052, -.069), (.028, -.064), (.011, -.05)], 3), oval(.0065, .0033, 7), NIKB)
    # back of the motor: a nickel cover with slots, an orange lamp of enamel in the middle
    b.lathe(0, .062, -.128, [(0, 0), (.03, .001), (.043, .006), (.0505, .016), (.053, .026), (.0585, .0275), (.0585, .034)], NIKB, n=24, axis="z")
    for i in range(10):
        a = 2 * PI * i / 10
        with b.at(.0335 * cos(a), .062 + .0335 * sin(a), -.1262, rz=a):
            b.box(0, -.0026, 0, .017, .0052, .005, HOLE, bev=0, ry=-.45)
    b.lathe(0, .062, -.134, [(0, 0), (.009, .001), (.0135, .004), (.015, .009)], ORA, n=16, axis="z")
    for z, r in ((-.028, .0535),):
        b.lathe(0, .062, z, [(r - .003, -.004), (r + .0016, -.003), (r + .0016, .003), (r - .003, .004)], ORA, n=26, axis="z")
    # the meridian and all that leans with it
    with b.at(*GC, rz=ROLL):
        sec = [(-.0085, .1725), (.0085, .1725), (.0085, .185), (.0055, .188), (-.0055, .188), (-.0085, .185)]
        hoop(b, (0, 0), sec, 58, 302, 44, NIKB)
        for i in range(25):  # degrees, as on a globe
            a = math.radians(62 + 236 * i / 24)
            for s in (-1, 1):
                L = .0085 if i % 3 == 0 else .005
                c = [(s * .0088, sin(a) * r + cos(a) * w, cos(a) * r - sin(a) * w) for r, w in ((.1835, .001), (.1835, -.001), (.1835 - L, -.001), (.1835 - L, .001))]
                b.faces(c, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], INKY)
        for a in (58, 302):
            a = math.radians(a)
            with b.at(0, .18 * sin(a), .18 * cos(a)):
                b.ball(0, 0, 0, .0135, ORA, sub=2)
        for a in (180, 214):  # clasps where the body takes hold of it
            a = math.radians(a)
            with b.at(0, .18 * sin(a), .18 * cos(a), rx=-a):
                b.box(0, -.013, 0, .0255, .026, .025, ORA, bev=.004)
        for s in (-1, 1):  # poles
            with b.at(0, 0, 0, rx=0 if s > 0 else PI):
                b.lathe(0, .1, 0, [(.0085, 0), (.0085, .014), (.0055, .018), (.0055, .07), (.012, .072), (.012, .093), (.0085, .098), (.0085, .104), (0, .106)], NIKD, n=12)
        # an upright ring across that carries the axle of the inner blade, with a roller at each side for the toothed one
        b.torus(0, 0, 0, .102, .0052, NIKB, n=32, k=8, axis="z")
        for s in (-1, 1):
            b.lathe(s * .1075, -.009, 0, [(0, 0), (.0085, 0), (.0095, .003), (.0055, .0065), (.0055, .0115), (.0095, .015), (.0085, .018), (0, .018)], NIKD, n=12)
            b.cyl(s * .1025 - .009, 0, 0, .0095, .018, JET, n=12, axis="x", bev=.002)
        # what holds the driving wheel
        q = Vector((.0506, 0, -.1696))
        b.rod(q + Vector((0, -.03, 0)), q + Vector((0, .014, 0)), .0048, NIKD, 8)
    p = Vector(on((.0506, -.027, -.1696)))
    strap(b, curve([(.012, .066, .07), (.032, .064, .098), tuple(p)], 4), keys((0, .02), (1, .017)), keys((0, .014), (1, .009)), JET, side=Vector((-.6, 0, .8)), k=8)
    # the ring
    w = g.part("ring", tuple(GC), dict(kind="spin", axis=list(roll((0, 1, 0))), idle=.22, fire=4))
    n, vs, fs = 22, [], []
    O = []
    for i in range(n):
        for da, r in ((0, .16), (.18, .139), (.5, .1375), (.82, .1465)):
            a = 2 * PI * (i + da) / n
            O.append((r * sin(a), r * cos(a)))
    N = len(O)
    for y in (.0036, -.0036):
        vs += [(x, y * (.35 if math.hypot(x, z) > .15 else 1), z) for x, z in O]
        vs += [(x * .113 / math.hypot(x, z), y, z * .113 / math.hypot(x, z)) for x, z in O]
    for i in range(N):
        j = (i + 1) % N
        fs += [(i, j, N + j, N + i), (2 * N + i, 2 * N + j, 3 * N + j, 3 * N + i), (i, j, 2 * N + j, 2 * N + i), (N + i, N + j, 3 * N + j, 3 * N + i)]
    with w.at(rz=ROLL):
        solid(w, vs, fs, SAWW, soft=30)
        for y in (.0036, -.0056):
            w.lathe(0, y, 0, [(.1155, 0), (.1275, 0), (.1275, .002), (.1155, .002), (.1155, 0)], ORA, n=36)
    # the blade inside
    w = g.part("blade", tuple(GC), dict(kind="spin", axis=list(roll((1, 0, 0))), idle=-.35, fire=-7))
    with w.at(rz=ROLL):
        cut(w, SAWB, lambda t: sawdisc(t, 0, 0, 0, .093, 16, .0052, X, bite=.14), lambda t: [t.cyl(-.02, .056 * sin(a), .056 * cos(a), .0115, .04, X, n=12, axis="x") for a in [2 * PI * k / 5 for k in range(5)]], bev=0)
        w.lathe(-.0125, 0, 0, [(0, 0), (.012, 0), (.018, .003), (.034, .0088), (.036, .0099), (.036, .0151), (.034, .0162), (.018, .022), (.012, .025), (0, .025)], ORA, n=20, axis="x")
        w.cyl(-.096, 0, 0, .0052, .192, NIKD, n=10, axis="x")
        for s in (-1, 1):
            w.cyl(s * .017 - .006, 0, 0, .0095, .012, NIKB, n=12, axis="x", bev=.0015)
    # the wheel that drives the ring: tooth into tooth
    w = g.part("pinion", on((.0506, 0, -.1696)), dict(kind="spin", axis=list(roll((0, 1, 0))), idle=-1.6, fire=-24))
    with w.at(rz=ROLL):
        O = []
        for i in range(9):
            for da, r in ((-.2, .0145), (-.1, .0215), (.1, .0215), (.2, .0145)):
                a = 2 * PI * (i + da) / 9
                O.append((r * cos(a), r * sin(a)))
        w.prism(O, .011, ORA, y=-.0055, axis="y", bev=0)
        w.lathe(0, .005, 0, [(.0095, 0), (.0095, .005), (.006, .009), (0, .01)], NIKB, n=12)
    # the crank on the motor
    w = g.part("crank", (.058, .062, -.06), dict(kind="step", axis="x", angle=2.1, time=.4))
    w.lathe(-.004, 0, 0, [(.0195, 0), (.0195, .006), (.016, .0085), (.009, .01), (.009, .016), (0, .016)], NIKB, n=16, axis="x")
    strap(w, [(.0095, 0, 0), (.0105, .02, -.01), (.0125, .042, -.021)], .006, keys((0, .015), (1, .0095)), NIKB, side=X, k=8)
    w.lathe(.0125, .042, -.021, [(0, 0), (.006, 0), (.0055, .006), (.0095, .013), (.0105, .022), (.0065, .029), (0, .031)], RUB, n=12, axis="x")
    loose.double_sawcaster(g.loose("x_blade"), SAWW, SAWB, ORA)
