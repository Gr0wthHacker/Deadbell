"""Three hoses and a lamp post: a steam fire engine, a stage sea, a washing line and a street light that went out."""
from fuse_lib import *
from mathutils import Matrix

GOLD = M("e0ae4e", .3, .5, edge="fff0b8", vary=.03)
IRON = M("34363f", .4, .3, edge="8b93a2", vary=.03)


def wheel(m, x, r, n, rim, tyre, hub, w=.02, seg=24, d=.012):
    """A carriage wheel on an axle that lies across: tyre, painted rim, turned spokes, a capped hub"""
    s = 1 if x > 0 else -1
    m.lathe(x - w / 2, 0, 0, [(r - .005, 0), (r, .002), (r, w - .002), (r - .005, w)], tyre, n=seg, axis="x")
    m.lathe(x - w * .4, 0, 0, [(r - .003, 0), (r - d, w * .06), (r - d, w * .74), (r - .003, w * .8)], rim, n=seg, axis="x")
    for i in range(n):
        a = 2 * PI * i / n
        c, q = cos(a), sin(a)
        with aim(m, (x, r * .16 * q, r * .16 * c), (x, (r - d) * q, (r - d) * c)) as L:
            m.lathe(0, 0, 0, [(.0034, 0), (.0062, L * .4), (.0036, L)], rim, n=5)
    boss(m, x - s * w * .6, 0, 0, [(r * .2, 0), (r * .2, w * .8), (r * .12, w), (r * .1, w * 1.5), (0, w * 1.65)], hub, s=s, n=10)


# ================================================================ Fire Engine: polished for the parade, and it still reaches the top floor
VERM = M("d8301c", .27, .06, edge="ff9a7c", vary=.03)
NICK = M("ccd6db", .24, .44, edge="ffffff", vary=.02)
ASH = M("ecc98c", .45, 0, vary=.1, scale=8, edge="fff0cc")
CANV = M("f0e6cc", .8, 0, vary=.07, scale=20)
COPR = M("d9804c", .26, .5, edge="ffd0a8", vary=.03)
EMB = Mat("ff9a3a", .6, glow=.8, wear=0, dirt=0)
LAMP = Mat("ffe6a0", .3, glow=.6, wear=0, dirt=0, vary=0)


def ladder(m, z0, z1, x, y, h, step, r, rail, rung, stile=.0042):
    """A trussed ladder that lies along the barrel: rungs seen from above, uprights seen from the side"""
    n = round((z1 - z0) / step)
    for s in (-1, 1):
        m.box(s * x, y - r, (z0 + z1) / 2, r * 1.5, r * 2.1, z1 - z0, rail, bev=.0016)
        if h:
            strap(m, curve([(s * x, y, z0 + step * .2), (s * x, y + h * .8, z0 + step * .8), (s * x, y + h, z0 + step * 2), (s * x, y + h, z1 - step * 2), (s * x, y + h * .8, z1 - step * .8), (s * x, y, z1 - step * .2)], 1), r * 1.3, r * 1.3, rail, k=5)
    for i in range(n + 1):
        z = z0 + .006 + (z1 - z0 - .012) * i / n
        m.rod((-x, y, z), (x, y, z), stile, rung, 5)
        if h and 1 < i < n - 1:
            for s in (-1, 1):
                m.rod((s * x, y, z), (s * x, y + h, z), stile * .75, rung, 4)


@fused("hose+repeater", muzzle=[0, .172, .7], L=dict(p=[0, -.09, .19]), mag=[.06, .19, -.02], off=[.15, .05, -.06], act=[.08, .11, .09],
       junk=[[.036, .085, .24], [-.036, .085, .24], [.045, .175, .06]], line="#bfe8ff",
       flash=dict(kind="fan", col="#e6f6ff", size=.3),
       fx=[dict(kind="smoke", at=[0, .268, -.03], when="always", col="#dfe4e6", n=2), dict(kind="steam", at=[0, .268, -.03], when="fire", col="#ffffff", n=5), dict(kind="ember", at=[0, .268, -.03], when="fire", col="#ff9a40", n=2), dict(kind="steam", at=[.06, .1, .12], when="reload", n=6)])
def fire_engine(g):
    b = g.body
    zb = -.03
    # the red frame: a platform that sweeps up over the front wheels into a scroll, as on a sleigh
    def frame(t):
        strap(t, curve([(0, .026, -.125), (0, .02, -.08), (0, .018, 0), (0, .02, .1), (0, .036, .19), (0, .074, .26), (0, .086, .33), (0, .072, .372)]), keys((0, .1), (.3, .112), (.55, .08), (1, .062)), keys((0, .022), (.4, .034), (.7, .026), (1, .016)), VERM)
        t.cyl(-.031, .065, .37, .0165, .062, VERM, n=16, axis="x")
        strap(t, curve([(0, .02, -.02), (0, -.012, -.002), (0, -.04, -.008)]), .034, .046, VERM)
        strap(t, curve([(0, .03, .15), (0, -.0, .185), (0, -.03, .19)]), .032, keys((0, .06), (1, .034)), VERM)
    cast(b, VERM, frame, voxel=.0045, tris=720)
    for s in (-1, 1):  # gold leaf along both edges and a rosette in the scroll
        P = curve([(0, .031, -.12), (0, .023, -.08), (0, .021, 0), (0, .023, .1), (0, .039, .19), (0, .076, .26), (0, .087, .33)], 3)
        W = keys((0, .1), (.33, .113), (.6, .081), (1, .064))
        b.tube([(s * (W(i / (len(P) - 1)) / 2 + .0005), p[1], p[2]) for i, p in enumerate(P)], .0028, GOLD, n=4)
        boss(b, s * .03, .065, .37, [(.0125, 0), (.0125, .004), (.005, .006), (0, .01)], GOLD, s=s, n=10)
    # boiler: firebox, polished drum with brass bands, dome, chimney with a crown
    b.lathe(0, .034, zb, [(.058, 0), (.066, .006), (.066, .022), (.06, .028)], IRON, n=22)
    b.lathe(0, .06, zb, [(.06, 0), (.0615, .05), (.06, .105)], NICK, n=24)
    for y in (.068, .16):
        b.lathe(0, y, zb, [(.059, -.006), (.0645, -.004), (.0645, .004), (.059, .006)], GOLD, n=24)
    b.lathe(0, .163, zb, [(.06, 0), (.064, .003), (.061, .01), (.052, .026), (.037, .038), (.027, .043), (.026, .05)], GOLD, n=24)
    b.lathe(0, .211, zb, [(.029, 0), (.029, .006), (.021, .01), (.0195, .022), (.025, .027), (.028, .034), (.037, .047), (.037, .053), (.031, .053), (.021, .034), (0, .033)], NICK, n=18)
    # fire door at the back, a glow behind its bars, and the pressure gauge over it
    with b.at(0, .095, zb - .058):
        b.box(0, -.026, -.002, .052, .046, .01, IRON, bev=.004)
        b.box(0, -.019, -.007, .034, .03, .003, EMB, bev=0)
        for x in (-.009, .009):
            b.box(x, -.02, -.0095, .0035, .032, .003, IRON, bev=0)
    with aim(b, (0, .14, zb - .055), (0, .14, zb - .07)):
        b.lathe(0, 0, 0, [(.015, 0), (.017, .004), (.017, .011), (.0135, .012), (.0135, .0095), (0, .0095)], GOLD, n=14)
        b.cyl(0, .009, 0, .0132, .0012, CREAM, n=12)
        b.box(.003, .0102, .002, .0016, .0012, .017, VERM, bev=0, ry=.7)
    # two steam cylinders and the copper air vessel that evens out the jet
    for s in (-1, 1):
        b.lathe(s * .024, .034, .068, [(.017, 0), (.0135, .005), (.0135, .044), (.017, .047), (.017, .052), (.006, .055), (.006, .06)], NICK, n=12)
        b.rod((s * .024, .09, .068), (s * .024, .135, .068), .0042, NICK, 5)
    b.lathe(0, .036, .15, [(.02, 0), (.019, .006), (.013, .012), (.025, .03), (.033, .05), (.0335, .062), (.026, .08), (.012, .094), (.0075, .1), (.008, .106), (0, .11)], COPR, n=16)
    b.torus(0, .087, .15, .0345, .0026, GOLD, n=16, k=4)
    # the bed of the ladder: a bracket from the boiler and gold trestles
    strap(b, curve([(0, .155, zb + .05), (0, .157, .03), (0, .1555, .055)], 3), .07, .01, GOLD)
    for s in (-1, 1):
        b.tube(curve([(s * .028, .062, .238), (s * .044, .09, .222), (s * .036, .125, .224), (s * .046, .164, .235)], 3), .0052, GOLD, n=5)
        b.tube(curve([(s * .045, .03, .1), (s * .051, .075, .1), (s * .038, .115, .1), (s * .046, .164, .1)], 3), .0052, GOLD, n=5)
    ladder(b, .025, .485, .046, .168, .03, .046, .0068, ASH, NICK)
    for s in (-1, 1):
        for z in (.022, .485):
            b.box(s * .046, .159, z, .013, .018, .012, GOLD, bev=.002)
    # the grip is bound in canvas hose, its coupling is the end
    with aim(b, (0, -.03, -.004), (0, -.142, -.026)) as L:
        b.lathe(0, 0, 0, [(.0195, 0), (.0195, .006), (.0165, .01)] + [(.0165 + .0042 * (i % 2), .013 + i * .0098) for i in range(9)] + [(.0165, L - .014)], CANV, n=10)
        b.lathe(0, L - .012, 0, [(.018, 0), (.0235, .003), (.0235, .016), (.018, .02), (0, .021)], GOLD, n=14)
        b.lathe(0, .0, 0, [(.019, -.004), (.022, 0), (.022, .008), (.018, .011)], GOLD, n=14)
    # the pole they slide down, turned, for the left hand
    with aim(b, (0, -.028, .19), (0, -.148, .186)) as L:
        b.lathe(0, 0, 0, [(.017, 0), (.022, .003), (.022, .01), (.016, .014), (.0165, .03), (.02, .05), (.02, .075), (.0165, .096), (.0235, .104), (.024, .114), (.014, .122), (0, .124)], GOLD, n=14)
        N = 22
        b.tube([(.0205 * sin(i * .8), .022 + .072 * i / N, .0205 * cos(i * .8)) for i in range(N + 1)], .0028, VERM, n=4)
    side_loft(b, line([(.105, .012), (.107, -.02), (.09, -.052), (.055, -.06), (.03, -.05), (.018, -.03)], 2), oval(.006, .0034, 5), GOLD)
    for z, y, w in ((zb, .064, .175), (.275, .04, .14)):
        b.cyl(-w / 2, y, z, .0062, w, IRON, n=8, axis="x")
    b.rod((0, .036, .275), (0, .075, .275), .012, VERM, 8)

    # the fly: runs out on each shot, a hose along it and the branch at its tip
    f = g.part("fly", (0, .181, .2), dict(kind="slide", by=[0, 0, .15], back=.45))
    ladder(f, 0, .41, .031, 0, 0, .0455, .0056, VERM, NICK, stile=.0036)
    f.tube([(0, .0085, 0), (0, .0085, .39)], .0085, CANV, n=8)
    f.lathe(0, .0, .385, [(.012, 0), (.018, .004), (.018, .018), (.012, .026), (.0095, .1), (.0145, .105), (.0145, .118), (.0085, .118), (.0075, .1), (0, .098)], GOLD, n=14, axis="z")
    f.box(0, -.008, .405, .07, .016, .012, GOLD, bev=.002)
    for s in (-1, 1):
        f.torus(s * .034, 0, .42, .009, .0028, GOLD, n=10, k=4, axis="x")

    for nm, z, y, r, x, n in (("rear", zb, .064, .096, .088, 12), ("front", .275, .04, .062, .07, 9)):
        w = g.part(nm, (0, y, z), dict(kind="spin", axis="x", idle=0, fire=.7))
        for s in (-1, 1):
            wheel(w, s * x, r, n, VERM, GOLD, GOLD, w=.016, seg=24 if r > .08 else 18, d=.012 if r > .08 else .01)
    # the rocking beam over the two cylinders
    k = g.part("beam", (0, .136, .068), dict(kind="tick", axis="z", angle=.16, time=.42))
    k.box(0, -.005, 0, .072, .009, .012, GOLD, bev=.002)
    k.cyl(0, 0, -.009, .0065, .018, IRON, n=8, axis="z")
    # the bell on its swan neck, out ahead
    bl = g.part("bell", (0, .1, .424), dict(kind="lag", axis="x", angle=.28))
    b.tube(curve([(0, .066, .38), (0, .092, .383), (0, .112, .404), (0, .103, .424)], 4), .0044, GOLD, n=6)
    bl.lathe(0, -.044, 0, [(0, .012), (.021, .003), (.025, 0), (.0225, .007), (.0165, .018), (.0135, .032), (.008, .039), (.004, .044), (0, .046)], NICK, n=14)
    bl.ball(0, -.045, 0, .0065, GOLD, sub=1)

    # on the back: one length of hose rolled up flat on a red board, the brass helmet over it, an axe through its straps
    r = g.loose("x_hosereel")
    r.prism(oval(.2, .29, 12, 3.2), .04, VERM, x=0, y=.01, z=.14, axis="z", bev=.01)
    with aim(r, (0, -.05, .13), (0, -.05, -.1)):
        prof = [(.232, 0), (.24, .02), (.238, .15)]
        for k in range(4):
            q = .232 - k * .046
            prof += [(q - .023, .172), (q - .046, .15)]
        r.lathe(0, 0, 0, prof[:-1] + [(.04, .145)], CANV, n=18)
        r.lathe(0, .12, 0, [(.05, 0), (.05, .07), (.036, .078), (.036, .1), (.022, .1), (0, .08)], GOLD, n=10)
        r.lathe(0, .06, 0, [(.238, 0), (.246, .008), (.246, .034), (.238, .042)], VERM, n=18)
    r.box(.215, .03, .03, .06, .2, .1, CANV, bev=.02)
    r.lathe(.215, .22, .03, [(.044, 0), (.044, .05), (.032, .056), (.03, .1), (0, .1)], GOLD, n=8)
    with r.at(0, .245, .05, rx=-.28):
        r.lathe(0, 0, 0, [(.0, .01), (.168, -.012), (.17, 0), (.118, .022), (.11, .065), (.075, .122), (0, .144)], GOLD, n=14)
        r.prism([(-.125, .03), (.1, .03), (.085, .11), (.03, .175), (-.05, .175), (-.105, .12)], .024, VERM, x=0, y=0, z=0, axis="x", bev=.006)
    with r.at(-.02, -.05, .1, rz=.62):
        r.cyl(0, -.36, 0, .014, .72, ASH, n=6)
        r.prism([(-.03, .27), (.03, .27), (.06, .245), (.115, .235), (.115, .345), (.06, .33), (.03, .325), (-.03, .325), (-.085, .29)], .03, NICK, axis="z", bev=.005)


# ================================================================ Wave Machine: the sea as the theater builds it, cut-out waves on cranks in a gilded box
GILT = M("e3b04a", .32, .42, edge="fff3c0", vary=.04)
SEA = [M("0f6f86", .35, .05, edge="7fd2dc", vary=.05), M("1f97a6", .35, .05, edge="a5ece8", vary=.05), M("4fc3c0", .35, .05, edge="d2fbf0", vary=.05)]
FOAM = M("fbf4e0", .5, 0, vary=.02, edge="ffffff")
NAVY = M("173a5e", .3, .08, edge="6d9ac4", vary=.05)
PAPER = M("fdf9ee", .7, 0, vary=.02, edge="ffffff")
CORAL = M("ee5a42", .4, 0, vary=.03, edge="ffb09c")


CREST = [(0, 0), (.3, .07), (.55, .3), (.76, .7), (.93, .97), (1.07, .99), (1.18, .84), (1.19, .66), (1.09, .7), (.99, .58), (.94, .3)]


def waves(z0, z1, n, h0, h1, amp=.036):
    """The top of a row of waves that break ahead, as (z, y) points from behind to the front"""
    o = []
    for i in range(n):
        for u, v in CREST:
            t = (i + u) / n
            o.append((z0 + (z1 - z0) * t, h0 + (h1 - h0) * t + amp * (1 + .3 * i / n) * v))
    return o + [(z1, h1)]


def outward(P, w):
    """The same line moved out to its left, w(t) wide"""
    o, N = [], len(P)
    for j, (z, y) in enumerate(P):
        a, c = P[max(0, j - 1)], P[min(N - 1, j + 1)]
        d = Vector((c[0] - a[0], c[1] - a[1])).normalized()
        o.append((z - d.y * w(j / (N - 1)), y + d.x * w(j / (N - 1))))
    return o


def cutout(m, top, base, w, x, mat, foam=.0055, fw=.006):
    """A painted wave board: a thin cream one behind it stands out over the edge as foam"""
    a, b = top[0][0], top[-1][0]
    m.prism(([(a, base)] + top + [(b, base)])[::-1], w, mat, x=x, axis="x", bev=0)
    f = outward(top, lambda t: foam)
    m.prism(([(a - .001, base)] + f + [(b + .001, base)])[::-1], fw, FOAM, x=x, axis="x", bev=0)


def wavesaw(m, r, n, w, mat, x=0., foam=.88):
    """A saw whose teeth are breaking waves: cream crests, a painted disc in front of them"""
    def edge(k):
        o = []
        for i in range(n):
            for u, v in ((0, 0), (.5, .22), (.84, .86), (1.08, 1), (1.2, .76), (1.04, .5)):
                a, q = 2 * PI * (i + u) / n, r * k * (.72 + .28 * v)
                o.append((q * cos(a), q * sin(a)))
        return o
    m.prism(edge(1), w * .6, FOAM, x=x, axis="x", bev=0)
    m.prism(edge(foam), w, mat, x=x, axis="x", bev=0)


@fused("hose+sawcaster", muzzle=[0, .032, .5], mag=[.05, .1, -.07], off=[.15, .03, -.08], act=[.09, .03, .06],
       junk=[[.088, .02, .16], [-.088, .02, .16], [.088, .02, -.06]], line="#7fe6e0",
       flash=dict(kind="fan", col="#d8fff6", size=.42),
       fx=[dict(kind="steam", at=[0, .17, .4], when="fire", col="#e8fffb", n=5), dict(kind="drip", at=[0, .16, .42], when="always", col="#bff2ee", n=2), dict(kind="drip", at=[0, .0, .1], when="reload", col="#9fe0e4", n=5)])
def wave_machine(g):
    b = g.body
    # the box: a navy trough in a carved gilt frame that runs out ahead in two arms
    rim = [(-.105, .062), (.1, .062), (.105, .05)]
    b.prism([(-.12, .058), (-.112, .014), (-.08, -.012), (.0, -.018), (.24, -.018), (.29, .0), (.31, .03), (.312, .058)][::-1], .15, NAVY, axis="x", bev=.006)
    for s in (-1, 1):
        side_loft(b, line([(-.135, .075), (-.118, .062), (-.06, .058), (.1, .055), (.24, .056), (.31, .06), (.365, .07), (.4, .062), (.405, .044), (.39, .038)], 3), [(u + s * .079, v) for u, v in oval(.0085, .0085, 8, 2.6)], GILT, size=lambda t: (1, .9 + .35 * sin(PI * t)))
        side_loft(b, line([(-.115, .02), (-.08, -.012), (0, -.017), (.24, -.017), (.29, .0), (.312, .03), (.318, .055)], 2), [(u + s * .075, v) for u, v in oval(.006, .006, 6)], GILT)
        # a shell on each side, and beads
        for i in range(5):
            a = PI * (.14 + .18 * i)
            b.rod((s * .076, -.004, .09), (s * .0795, -.004 + .042 * sin(a), .09 + .046 * cos(a)), .0045, GILT, 6, r2=.0085)
        boss(b, s * .075, -.002, .09, [(.011, 0), (.011, .006), (.005, .01), (0, .011)], GILT, s=s, n=10)
        for z in (-.07, -.035, .19, .225):
            boss(b, s * .075, .021, z, [(.0075, 0), (.0065, .004), (0, .006)], CORAL if abs(z - .08) < .12 else GILT, s=s, n=7)
    # cross rails, and the great shell at the back that stands for the prompter's box
    b.rod((-.08, .068, -.126), (.08, .068, -.126), .0085, GILT, 8)

    def shell(t):
        for i in range(7):
            a = PI / 2 + (i - 3) * .43
            L = .104 - .009 * abs(i - 3)
            z = .014 * (3 - abs(i - 3)) / 3
            t.rod((0, 0, 0), (L * cos(a), L * sin(a), z), .007, GILT, 8, r2=.018)
            t.ball(L * cos(a), L * sin(a), z, .018, GILT, sub=2, s=(1, 1, .8))
        t.ball(0, 0, 0, .021, GILT, sub=2)
    with b.at(0, .04, -.118, rx=-.35):
        cast(b, GILT, shell, voxel=.004, tris=620, smooth=1)
        for s in (-1, 1):  # rolled leaves at its foot
            b.tube([((.03 + .024 * cos(a) * (1 - k / 14)) * s, .0 + .024 * sin(a) * (1 - k / 14), -.004) for k in range(12) for a in [PI + k * .55]], .008, GILT, n=6, r2=.004)
    # the breaker: five boards, the middle one tallest, curling over the wheel
    for i, x in enumerate((-.06, -.03, 0, .03, .06)):
        k = 1 - .11 * abs(i - 2)
        dz = -.012 * abs(i - 2)
        P = [(.2, .03), (.235, .1), (.262, .165), (.312, .222), (.372, .235), (.424, .206), (.446, .16), (.44, .128)]
        Q = [(.44, .128), (.424, .152), (.398, .172), (.362, .172), (.33, .145), (.314, .1), (.312, .03)]
        f = lambda q: (.31 + (q[0] - .31) * (.6 + .4 * k) + dz, .03 + (q[1] - .03) * k)
        out, inn = line([f(q) for q in P], 4), line([f(q) for q in Q], 3)
        b.prism((out + inn[1:])[::-1], .017, SEA[abs(i - 2)], x=x, axis="x", bev=0)
        fo, N = [], len(out)
        for j, (z, y) in enumerate(out):
            a, c = out[max(0, j - 1)], out[min(N - 1, j + 1)]
            d = Vector((c[0] - a[0], c[1] - a[1])).normalized()
            t = j / (N - 1)
            w = .003 + .017 * min(1, t * 1.5) * (.4 + .6 * abs(sin(t * PI * 7)))
            fo.append((z - d.y * w, y + d.x * w))
        tip = fo[-1]
        inn2 = [(z + .001, y - .006 - .008 * (j % 2)) if j < 9 else (z, y) for j, (z, y) in enumerate(inn)]
        b.prism((fo + [(tip[0] - .002, tip[1] - .012)] + inn2[1:])[::-1], .009, FOAM, x=x, axis="x", bev=0)
    # the branch below: brass, with a wide flat lip like a shell
    b.cyl(0, .026, .3, .021, .05, GILT, n=14, axis="z", bev=.002)
    sweep(b, [(0, .026, .34), (0, .027, .4), (0, .03, .45), (0, .033, .492), (0, .033, .493), (0, .032, .46)], oval(1, 1, 16), GILT, scale=lambda t: [(.017, .017), (.017, .015), (.03, .013), (.052, .013), (.046, .008), (.02, .006)][round(t * 5)])
    b.torus(0, .026, .352, .021, .0045, CORAL, n=14, k=5, axis="z")
    for s in (-1, 1):  # the axle of the wheel in the arms
        boss(b, s * .072, .085, .372, [(.013, 0), (.013, .012), (.007, .015), (0, .018)], GILT, s=s, n=12)
        b.beam((s * .079, .058, .372), (s * .079, .094, .372), .01, .016, GILT, bev=.003)
    b.box(0, .0575, .095, .146, .003, .42, SEA[1], bev=0)  # the painted deep between the boards

    # grip: midnight velvet, gold braid, a tassel
    def hand(t):
        loft(t, [(0, .0, .002, .02, .026), (0, -.04, -.004, .0165, .021), (0, -.085, -.014, .0185, .023), (0, -.13, -.024, .019, .023)], NAVY, n=12)
    hand(b)
    for k in range(4):
        y = -.028 - .026 * k
        with aim(b, (0, y, -.002 - .2 * (-.028 - y)), (0, y - .1, -.024 - .2 * (-.028 - y))):
            b.torus(0, 0, 0, .0205, .0026, GILT, n=12, k=4)
    with aim(b, (0, -.126, -.0225), (0, -.2, -.04)):
        b.lathe(0, 0, 0, [(.018, 0), (.023, .003), (.023, .012), (.012, .018), (.0075, .022), (.011, .028), (.0075, .034), (.013, .06), (0, .06)], GILT, n=12)
    side_loft(b, line([(.1, -.014), (.103, -.036), (.088, -.062), (.055, -.066), (.03, -.05), (.018, -.03)], 2), oval(.006, .0034, 6), GILT)
    # front hand: a twisted white column
    N, K = 17, 12
    vs, fs = [], []
    for i in range(N + 1):
        t = i / N
        for j in range(K):
            a = 2 * PI * j / K
            q = .0182 + .0045 * cos(3 * a + t * 7.5)
            vs.append((q * sin(a), -.032 - .098 * t, .2 + q * cos(a)))
    for i in range(N):
        for j in range(K):
            c = (j + 1) % K
            fs.append((i * K + j, i * K + c, i * K + K + c, i * K + K + j))
    fs += [tuple(range(K)), tuple(range(N * K, N * K + K))]
    solid(b, vs, fs, FOAM)
    b.lathe(0, -.04, .2, [(.02, 0), (.024, .005), (.022, .012), (.027, .02), (.027, .026)], GILT, n=14)
    b.lathe(0, -.148, .2, [(0, 0), (.012, .003), (.023, .01), (.025, .018), (.02, .024)], GILT, n=14)

    # the sea: rows of boards that rock against each other
    for nm, xs, ph, sg in (("sea", (-.06, 0, .06), 0, 1), ("swell", (-.03, .03), .5, -1)):
        w = g.part(nm, (0, -.2, .08), dict(kind="tick", axis="x", angle=.045 * sg, time=.9))
        for x in xs:
            i = 0 if x == 0 else 1 if abs(x) == .03 else 2
            z0 = -.095 if ph == 0 else -.1
            if ph:
                top = [(z, y) for z, y in waves(z0 - .046, z0 + .322, 4, .076, .09) if z0 <= z <= z0 + .29]
            else:
                top = waves(z0, z0 + .285, 3, .084 - .007 * i, .1 - .009 * i)
            cutout(w, [(z - .08, y + .2) for z, y in top], .235, .015, x, SEA[i], fw=.008)
    # the wheel under the breaker
    w = g.part("wheel", (0, .085, .372), dict(kind="spin", axis="x", idle=.12, fire=2.2))
    wavesaw(w, .064, 8, .016, NAVY)
    boss(w, .006, 0, 0, [(.024, 0), (.024, .005), (.014, .008), (.01, .012), (0, .013)], GILT, s=1, n=14)
    boss(w, -.006, 0, 0, [(.024, 0), (.024, .005), (.014, .008), (.01, .012), (0, .013)], GILT, s=-1, n=14)
    w.cyl(-.07, 0, 0, .006, .14, GILT, n=8, axis="x")
    # the boat, folded from a playbill
    t = g.part("boat", (0, .128, .07), dict(kind="tick", axis="x", angle=.13, time=.9, also=dict(kind="slide", by=[0, .02, 0], back=.5)))
    solid(t, [(0, .036, -.068), (0, .036, .068), (.026, .026, 0), (-.026, .026, 0), (0, -.006, -.034), (0, -.006, .034), (0, .02, -.045), (0, .02, .045)], [(0, 2, 5, 4), (2, 1, 5), (1, 3, 5), (3, 0, 4), (3, 4, 5), (0, 6, 2), (2, 7, 1), (1, 7, 3), (3, 6, 0), (6, 3, 7, 2)][:0] or [(0, 4, 2), (2, 4, 5), (2, 5, 1), (0, 3, 4), (3, 5, 4), (3, 1, 5), (0, 2, 3), (1, 3, 2)], PAPER, soft=10)
    solid(t, [(0, .082, 0), (.013, .026, -.034), (.013, .026, .034), (-.013, .026, .034), (-.013, .026, -.034)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (1, 4, 3, 2)], PAPER, soft=10)
    t.rod((0, .076, 0), (0, .104, 0), .0018, GILT, 5)
    t.prism([(0, .088), (-.03, .094), (0, .104)], .003, CORAL, axis="x", bev=0)

    # on the back: a drum of pale blue hose between two suns of breaking waves
    r = g.loose("x_hosereel")
    for s in (-1, 1):
        wavesaw(r, .275, 8, .024, SEA[0 if s > 0 else 1], x=s * .085, foam=.91)
        boss(r, s * .095, 0, 0, [(.13, 0), (.122, .009), (.05, .006), (.045, .018), (0, .026)], GILT, s=s, n=12)
    for i in range(3):
        r.lathe(-.0705 + i * .047, 0, 0, [(.17, 0), (.2, .013), (.2, .034), (.17, .047)], FOAM if i != 1 else SEA[2], n=16, axis="x")
    r.box(0, -.12, .2, .16, .34, .04, NAVY, bev=.012)


# ================================================================ Clothesline: a rotary dryer in full wind on a washing prop, everything still dripping
SKY = M("5fb4e6", .27, .06, edge="d2f0ff", vary=.03)
BEECH = M("e7bf83", .5, 0, vary=.16, scale=10, streak=.15, edge="fff0cf")
LINE = M("f7f4ea", .7, 0, vary=.02)
HOSEY = M("f6c630", .4, 0, edge="fff0a0", vary=.04)
WICK = M("c98f4e", .7, 0, vary=.2, scale=16, edge="f0c88a")
WICK2 = M("a86f36", .7, 0, vary=.2, scale=16, edge="e0b070")
CW, CR, CB, CY, CP, CG = [M(c, .85, 0, vary=.03, scale=12) for c in ("fbf8f0", "e2412f", "6fb7e8", "f8cf4c", "f39ab0", "57b487")]


def panel(m, rows, mats, cols=3, th=.0035, wave=.006, k=26., ph=0.):
    """A piece of washing: rows [(y, from x, to x)...] from the line down, a color for each stretch, with soft folds that grow toward the hem"""
    y0, H = rows[0][0], max(1e-6, rows[0][0] - rows[-1][0])
    for a, b, mat in zip(rows, rows[1:], mats):
        vs, fs = [], []
        for s in (1, -1):
            for y, u, v in (a, b):
                for i in range(cols + 1):
                    x = u + (v - u) * i / cols
                    q = (y0 - y) / H
                    vs.append((x, y, s * th / 2 + wave * (.25 + q) * sin(k * x + ph + 3 * q)))
        n = cols + 1
        for i in range(cols):
            fs += [(i, i + n, i + n + 1, i + 1), (i + 2 * n, i + 1 + 2 * n, i + 1 + 3 * n, i + 3 * n), (i, i + 1, i + 1 + 2 * n, i + 2 * n), (i + n, i + 3 * n, i + 1 + 3 * n, i + 1 + n)]
        fs += [(0, 2 * n, 3 * n, n), (n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1)]
        solid(m, vs, fs, mat, 60)


def washing(m, what):
    """One thing on the line, hanging from 0,0"""
    if what == "sock":
        panel(m, [(.004, -.014, .014), (-.012, -.014, .014), (-.024, -.0135, .0135), (-.036, -.013, .013), (-.048, -.013, .013), (-.06, -.014, .015)], [CR, CW, CR, CW, CR], cols=2, wave=.003)
        panel(m, [(-.058, -.014, .022), (-.07, -.013, .04), (-.082, -.004, .042), (-.087, .004, .034)], [CW, CR, CR], cols=2, wave=.003)
    elif what == "shirt":
        panel(m, [(.003, -.03, .03), (-.03, -.033, .033), (-.092, -.037, .037)], [CG, CG])
        for s in (-1, 1):
            with m.at(s * .03, -.004, 0, rz=s * .62):
                panel(m, [(.004, -.013, .013), (-.055, -.0115, .0115), (-.063, -.0125, .0125)], [CG, CW], cols=2)
        m.prism([(-.014, 0), (0, -.014), (.014, 0), (.008, .005), (-.008, .005)], .012, CW, z=.0, axis="z", bev=0)
        for i in range(3):
            m.box(0, -.03 - .02 * i, .006, .005, .005, .004, CW, bev=0)
    elif what == "towel":
        panel(m, [(.004, -.038, .038), (-.014, -.038, .038), (-.024, -.038, .038), (-.064, -.039, .039), (-.074, -.039, .039), (-.092, -.04, .04)], [CB, CW, CB, CW, CB])
    elif what == "johns":
        panel(m, [(.004, -.024, .024), (-.034, -.028, .028)], [CR])
        for s in (-1, 1):
            with m.at(s * .015, -.03, 0, rz=s * .12):
                panel(m, [(.0, -.014, .014), (-.066, -.0105, .0105), (-.076, -.0115, .0115)], [CR, CW], cols=2)
    elif what == "cloth":
        for i in range(3):
            panel(m, [(.004 - .026 * j, -.033 + .022 * i, -.011 + .022 * i) for j in range(4)], [CY if (i + j) % 2 else CW for j in range(3)], cols=1, wave=.004)
    elif what == "drawers":
        panel(m, [(.004, -.025, .025), (-.034, -.034, .034)], [CP])
        for s in (-1, 1):
            panel(m, [(-.033, s * .018 - .016, s * .018 + .016), (-.056, s * .021 - .018, s * .021 + .018), (-.064, s * .021 - .021, s * .021 + .021)], [CP, CW], cols=2)


def peg(m, L, w, mat, spread=.0, sp=NICKEL, legs=1.):
    """A clothes peg that stands on its two legs: jaws up, the spring round its waist. L tall, w wide"""
    for s in (-1, 1):
        P = [(s * L * (.105 + spread), 0), (s * L * .078, L * .42), (s * L * .052, L * .62), (s * L * .06, L * .8), (s * L * .008, L * .86), (s * L * .008, L), (s * L * .05, L * 1.0), (s * L * .125, L * .9), (s * L * .135, L * .62), (s * L * (.175 + spread), 0)]
        m.prism(P if s < 0 else P[::-1], w, mat, axis="z", bev=L * .008)
    for k in range(3):
        m.torus(0, L * .62, (k - 1) * L * .035, L * .062, L * .017, sp, n=10, k=4, axis="z")


@fused("hose+wiregun", muzzle=[0, .016, .54], mag=[.05, .1, -.07], off=[.16, .06, -.05], act=[.075, .012, .1],
       junk=[[-.034, .01, .08], [.03, .03, .3], [-.03, .03, .34]], line="#eaf6ff",
       flash=dict(kind="spit", col="#dff2ff", size=.34),
       fx=[dict(kind="drip", at=[.12, .08, .3], when="always", col="#cfeaff", n=2), dict(kind="drip", at=[-.1, .08, .12], when="always", col="#cfeaff", n=2), dict(kind="drip", at=[0, .1, .22], when="fire", col="#dff2ff", n=8)])
def clothesline(g):
    b = g.body
    # the washing prop is the barrel: a beech pole with a fork at its end
    sweep(b, [(0, .014, z) for z in (-.1, -.08, .2, .42, .44)], oval(1, 1, 10), BEECH, scale=lambda t: (.0145, .0145))
    def fork(t):
        t.cyl(0, .014, .41, .0165, .04, BEECH, n=10, axis="z")
        for s in (-1, 1):
            strap(t, curve([(0, .014, .43), (s * .022, .014, .462), (s * .034, .014, .5), (s * .036, .014, .54)]), .017, keys((0, .024), (1, .014)), BEECH)
    cast(b, BEECH, fork, voxel=.0035, tris=420)
    for z in (.405, .418):
        b.torus(0, .014, z, .0158, .003, BRASS, n=12, k=4, axis="z")
    # the tap: one sky-blue casting that holds the pole, the mast and the peg
    def tap(t):
        loft(t, [(0, .012, -.03, .021, .022), (0, .012, .03, .027, .028), (0, .012, .09, .032, .032), (0, .008, .15, .0245, .0265), (0, .01, .205, .03, .03), (0, .014, .26, .0215, .0215)], SKY, n=16)
        t.lathe(0, .01, .215, [(0, 0), (.029, .001), (.027, .036), (.0195, .056), (.021, .066), (.021, .074), (0, .075)], SKY, n=16)
        t.cyl(0, .012, .09, .0175, .046, SKY, n=14, axis="x")
        t.tube(curve([(0, .0, .06), (0, -.035, .065), (0, -.055, .085)]), .014, SKY, n=10)
    cast(b, SKY, tap, voxel=.004, tris=1100)
    for z, q in ((-.03, .0235), (.262, .0235)):
        b.lathe(0, .013, z - .006, [(q - .004, 0), (q, .002), (q, .01), (q - .004, .012)], BRASS, n=16, axis="z")
    b.lathe(0, .082, .215, [(.0235, 0), (.0255, .003), (.0255, .012), (.018, .016), (.013, .018), (.0115, .03)], BRASS, n=16)
    b.cyl(.044, .012, .09, .02, .006, BRASS, n=14, axis="x", bev=.0015)
    # hose from the tap: yellow, in three loose loops on the side, back into the pole
    with aim(b, (0, -.048, .078), (0, -.066, .096)):
        b.cyl(0, 0, 0, .0165, .014, BRASS, n=10, bev=.0015)
    H = [(0, -.062, .092), (.0, -.09, .105)] + [(-.012 + .024 * k / 30, -.079 + .044 * sin(PI * 1.35 + k * PI / 5), .125 + .044 * cos(PI * 1.35 + k * PI / 5)) for k in range(31)] + [(.012, -.045, .19), (.004, -.018, .235)]
    b.tube(curve(H, 2), .0078, HOSEY, n=7)
    b.torus(.0, -.012, .238, .0088, .003, BRASS, n=10, k=4)
    # the basket behind: wicker, with folded linen in it
    with b.at(0, .03, -.068):
        ring_ = oval(1, 1, 16, 3)
        for i in range(5):
            y, q = i * .011, .045 + .0042 * i
            b.prism([(a * (q + .012 + .0022 * (i % 2)), c * (q + .0022 * (i % 2))) for a, c in ring_][::-1], .0105, WICK if i % 2 else WICK2, y=y, axis="y", bev=0)
        n = 20
        b.tube([((.0645 + .012) * cos(2 * PI * i / n), .057, .0645 * sin(2 * PI * i / n)) for i in range(n)], .0065, WICK, n=5, closed=True)
        for s in (-1, 1):
            b.tube(curve([(s * .077, .056, -.022), (s * .087, .078, -.012), (s * .087, .078, .012), (s * .077, .056, .022)], 3), .0045, WICK2, n=5)
        for i, (c, w) in enumerate(((CW, .106), (CP, .098), (CB, .102))):
            b.box(.003 * (i - 1), .05 + .0115 * i, 0, w, .012, .088 - .004 * i, c, bev=.0045, ry=.05 * (i - 1))
    b.box(0, .018, -.068, .05, .016, .06, BRASS, bev=.004)
    # the grip is a big clothes peg that bites the pole: the back half stands still
    def half(m, s, z0=0., y0=0.):
        P = [(s * .004, .012), (s * .023, .012), (s * .029, -.004), (s * .024, -.034), (s * .02, -.062), (s * .024, -.095), (s * .033, -.138), (s * .017, -.142), (s * .008, -.095), (s * .004, -.05), (s * .008, -.032), (s * .004, -.018)]
        P = line(P + [P[0]], 2)[:-1]
        P = [(z - .004 - .13 * -y - z0, y - y0) for z, y in P]
        m.prism(P if s < 0 else P[::-1], .031, BEECH, axis="x", bev=.0035)
    half(b, -1)
    for k in range(5):
        b.torus((k - 2) * .0072, -.026, -.0075, .0105, .0033, NICKEL, n=10, k=4, axis="x")

    q = g.part("squeeze", (0, -.026, -.0075), dict(kind="swing", axis="x", angle=.13, time=.25))
    half(q, 1, -.0075, -.026)
    # the cross handle of the tap
    t = g.part("tap", (.05, .012, .09), dict(kind="step", axis="x", angle=.7854, time=.2))
    t.cyl(0, 0, 0, .0075, .022, BRASS, n=10, axis="x")
    for i in range(4):
        a = i * PI / 2 + .4
        t.rod((.018, 0, 0), (.018, .03 * cos(a), .03 * sin(a)), .0052, BRASS, 6, r2=.0042)
        t.ball(.018, .032 * cos(a), .032 * sin(a), .0085, CR, sub=1)
    t.lathe(.015, 0, 0, [(.011, 0), (.011, .009), (.0065, .012), (0, .013)], PORCELAIN, n=12, axis="x")

    # the dryer: four arms like a dish, three squares of line, and the wash flung out by the turning
    w = g.part("dryer", (0, .112, .215), dict(kind="spin", axis="y", idle=.09, fire=1.6))
    w.lathe(0, -.014, 0, [(.0115, 0), (.021, .003), (.021, .018), (.014, .022), (.0085, .028), (.0085, .05), (.012, .054), (.009, .062), (0, .066)], BRASS, n=14)
    R, U = .178, .068
    for i in range(4):
        a = PI / 4 + i * PI / 2
        d = Vector((sin(a), 0, cos(a)))
        w.rod(d * .012, d * (R + .012) + Y * (U + .004), .006, NICKEL, 7, r2=.0045)
        w.ball(*(d * (R + .013) + Y * (U + .005)), .0085, CR, sub=1)
        w.rod(d * .008 + Y * .034, d * R * .5 + Y * U * .5, .0032, NICKEL, 5)
    for k in (.62, .96):
        for i in range(4):
            a, c = PI / 4 + i * PI / 2, PI / 4 + (i + 1) * PI / 2
            A, B = [Vector((sin(v) * R * k, U * k + .005, cos(v) * R * k)) for v in (a, c)]
            w.tube([A, (A + B) / 2 - Y * .003, B], .0021, LINE, n=4)
    hung = [("shirt", "sock"), ("towel", "drawers"), ("johns", "cloth"), ("sock", "shirt")]
    f = R * .96 * cos(PI / 4)
    for i, pair in enumerate(hung):
        for what, x in zip(pair, {"shirt": (-.035, .082), "towel": (-.052, .062), "johns": (-.06, .045), "sock": (-.088, .036)}[pair[0]]):
            with w.at(0, U * .96 + .002, 0, ry=i * PI / 2):
                with w.at(x, 0, f, rx=-.68 - .12 * sin(i * 2.1 + x * 40), s=1.22):
                    washing(w, what)
                    for s in ((-1, 1) if what != "sock" else (0,)):
                        w.box(s * .02, -.012, 0, .0075, .022, .012, BEECH, bev=0)
    # the next peg, waiting in the fork
    p = g.part("peg", (0, .014, .44), dict(kind="drop", by=[0, .02, .09], also=dict(kind="pull", by=[0, 0, -.03])))
    with p.at(0, 0, -.005, rx=PI / 2):
        peg(p, .11, .02, M("d9432f", .4, 0, edge="ffb09c"))

    # what stands in the street: a tall peg on its two legs with the line in its jaws and a wet sock beside it
    r = g.loose("x_peg")
    peg(r, .56, .085, BEECH, spread=.06)
    r.cyl(-.02, .5, 0, .014, .04, CR, n=6, axis="x")
    with r.at(.1, .47, .055, ry=.25, s=3.4):
        washing(r, "sock")
    r.box(.1, .43, .055, .028, .075, .05, BEECH, bev=.004)
    r.lathe(0, 0, 0, [(.19, 0), (.17, .006), (.02, .008), (0, .008)], M("a8dcf5", .1, 0, vary=.03), n=14)


# ================================================================ Power Cut: a street lamp somebody filled with tar, and the light that will not quite go out
CAST = M("76709f", .26, .15, edge="d9d4f6", vary=.04)
TARB = M("1a1426", .13, .1, edge="7a5aa6", vary=.0)
VEL = M("4a2350", .5, 0, vary=.08, edge="9a68a0")
SHARD = M("cdbdf0", .08, .1, glow=.12, edge="ffffff", vary=0)
FIL = Mat("efe2ff", .3, glow=1, wear=0, dirt=0, vary=0)
BULB = Mat("9a62ff", .15, glow=.42, wear=0, dirt=0, vary=0)


def flutes(n, d, k=2):
    """A ring with n rounded hollows, for a fluted post"""
    return [((1 - d * (i % 2)) * cos(PI * i / n), (1 - d * (i % 2)) * sin(PI * i / n)) for i in range(2 * n)]


def drop(m, x, y, z, L, r, mat, n=8):
    """A drop on its thread, hanging from x, y, z"""
    m.lathe(x, y - L, z, [(0, 0), (r * .62, r * .22), (r, r * .85), (r * .82, r * 1.6), (r * .38, r * 2.6), (r * .22, L * .7), (r * .5, L), (0, L + .002)], mat, n=n)


@fused("arcrod+tarpot", muzzle=[0, .05, .64], mag=[0, .06, .02], off=[.12, .05, .02], act=[.02, .05, .03],
       junk=[[.02, -.012, .27], [-.02, .012, .235], [0, -.03, -.2]], line="#b48cff",
       flash=dict(kind="spit", col="#c9a4ff", size=.42),
       fx=[dict(kind="arc", at=[-.02, .055, .565], to=[.025, .1, .59], when="always", col="#d9c2ff", n=3), dict(kind="arc", at=[.0, .06, .0], to=[.0, .06, .045], when="fire", col="#e6d8ff", n=5), dict(kind="drip", at=[.012, -.09, .575], when="always", col="#1a1222", n=3), dict(kind="spark", at=[0, .06, .01], when="reload", col="#d9c2ff", n=6), dict(kind="glow", at=[0, .075, .575], when="always", col="#a77dff", n=3)])
def power_cut(g):
    b = g.body
    # the post, foot and all: a fluted shaft that swells into a cast base with a brass shoe
    path = [(0, 0, z) for z in (-.265, -.225, -.19, -.17, .0, .2, .3)]
    rad = [.043, .037, .024, .0185, .0175, .0165, .0155]
    sweep(b, path, flutes(9, .13), CAST, scale=lambda t: rad[round(t * 6)], soft=35)
    b.lathe(0, 0, -.3, [(0, 0), (.032, .0), (.046, .006), (.048, .016), (.046, .024), (.0405, .03), (.045, .036), (.043, .042)], CAST, n=20, axis="z")
    b.lathe(0, 0, -.312, [(0, 0), (.02, .001), (.04, .006), (.042, .014)], BRASS, n=20, axis="z")
    for z, q in ((-.232, .041), (-.183, .0245), (-.066, .022), (.082, .0215), (.178, .021), (.3, .0195)):
        b.lathe(0, 0, z - .005, [(q - .005, 0), (q, .0025), (q, .0075), (q - .005, .01)], BRASS, n=16, axis="z")
    for z0, z1 in ((-.176, -.07), (.09, .172)):  # plum leather where the hands go, laid on in a spiral
        n = round((z1 - z0) / .0118)
        b.lathe(0, 0, z0, [(.0175, 0)] + [v for i in range(n) for v in ((.018, (z1 - z0) * (i + .04) / n), (.0212, (z1 - z0) * (i + .5) / n))] + [(.0175, z1 - z0)], VEL, n=12, axis="z")
    # the bar the lamplighter leans a ladder on
    b.rod((-.066, 0, .232), (.066, 0, .232), .0065, CAST, 8)
    b.lathe(0, 0, .217, [(.0165, 0), (.024, .005), (.0255, .015), (.024, .025), (.0165, .03)], CAST, n=16, axis="z")
    for s in (-1, 1):
        b.ball(s * .07, 0, .232, .0115, BRASS, sub=2)
    # the crook, and the scrolls in the bend of it
    C = curve([(0, 0, .29), (0, .004, .345), (0, .034, .402), (0, .09, .432), (0, .15, .456), (0, .194, .5), (0, .204, .55), (0, .178, .58), (0, .158, .575)], 4)
    sweep(b, C, oval(1, 1, 10), CAST, scale=lambda t: (.0155 - .0065 * t, .0155 - .0065 * t))

    def curl(c, R, a0, turns, sg, n=20):
        return [(0, c[1] + R * (1 - .8 * i / n) * sin(a0 + sg * 2 * PI * turns * i / n), c[0] + R * (1 - .8 * i / n) * cos(a0 + sg * 2 * PI * turns * i / n)) for i in range(n + 1)]
    for P, w in ((curl((.488, .13), .043, PI * .82, 1.35, -1), .011), (curl((.375, .068), .036, -.25, 1.3, 1), .01), (curl((.404, .158), .03, -.9, 1.3, 1, 16), .009)):
        strap(b, P, w, keys((0, .007), (1, .0045)), CAST, k=6)
        b.ball(0, P[-1][1], P[-1][2], .0075, BRASS, sub=1)
    for i, z in ((13, 0), (23, 0)):
        with aim(b, C[i], C[i + 1]):
            b.lathe(0, -.004, 0, [(.012, 0), (.0165, .002), (.0165, .007), (.012, .009)], BRASS, n=12)
    # the fuse board: white porcelain on the post, its lid thrown open, one fuse out
    b.box(0, .012, .008, .05, .012, .105, CAST, bev=.003)
    b.box(0, .022, .008, .072, .013, .116, PORCELAIN, bev=.004)
    for z in (-.026, .045):
        for x in (-.028, .028):
            screw(b, (x, .035, z), (0, 1, 0), .0038, BRASS)
    for i, x in enumerate((-.021, 0, .021)):
        for z in (-.018, .035):
            b.box(x, .034, z, .011, .009, .009, BRASS, bev=.0015)
        if i != 1:
            b.lathe(x, .0415, -.019, [(0, 0), (.0068, .001), (.0068, .01), (.0052, .013), (.0052, .041), (.0068, .044), (.0068, .053), (0, .054)], CREAM, n=10, axis="z")
            b.box(x, .0465, .008, .003, .0012, .02, VEL, bev=0)
    with b.at(0, .034, .069, rx=.42):  # the lid, thrown open to the front
        b.box(0, .0, .002, .07, .05, .006, CAST, bev=.002)
        b.box(0, .006, -.0015, .058, .038, .003, PORCELAIN, bev=.001)
        for x in (-.022, .022):
            b.cyl(x - .008, -.001, 0, .0048, .016, BRASS, n=8, axis="x")
        b.prism([(-.006, .0), (.004, .009), (.0, .0095), (.007, .022), (-.005, .012), (.0, .0115), (-.007, .0)], .003, VEL, x=0, y=.013, z=-.0042, axis="z", bev=0)

    # the pulled fuse: snatched out on the shot, pushed home again
    f = g.part("fuse", (0, .0585, .008), dict(kind="slide", by=[0, .022, 0], back=.5, also=dict(kind="drop", by=[.05, .05, 0])))
    with f.at(0, 0, 0, rx=.26):
        f.lathe(0, 0, -.027, [(0, 0), (.0078, .001), (.0078, .012), (.0058, .015), (.0058, .039), (.0078, .042), (.0078, .053), (0, .054)], PORCELAIN, n=12, axis="z")
        for z in (-.021, .021):
            f.torus(0, 0, z, .0079, .0014, BRASS, n=12, k=4, axis="z")
            f.box(0, -.017, z, .0045, .012, .006, BRASS, bev=.001)
        f.tube(curve([(0, .006, -.012), (0, .021, -.01), (0, .021, .01), (0, .006, .012)], 3), .0032, BRASS, n=6)
    # its cord
    b.tube(curve([(.03, .03, .055), (.05, .035, .06), (.052, .0, .085), (.03, -.026, .15), (.02, -.02, .2), (.012, -.012, .25), (.0, -.0145, .3)], 4), .0036, VEL, n=6)

    # the lantern: six sides, wider at the top, hung by a ring. The panes above the tar are broken
    l = g.part("lamp", (0, .158, .575), dict(kind="lag", axis="x", angle=.22))
    l.stack.append(l.stack[-1] @ Matrix.Scale(1.12, 4))
    l.torus(0, -.004, 0, .011, .0032, BRASS, n=12, k=5, axis="x")
    l.lathe(0, -.062, 0, [(.0835, -.004), (.088, .0), (.0865, .006), (.062, .017), (.048, .03), (.044, .034), (.044, .04), (.047, .042), (.034, .05), (.013, .054), (.009, .058), (.0, .06)], CAST, n=6)
    l.lathe(0, -.064, 0, [(0, .002), (.078, .001), (.083, -.003), (.078, -.0055), (0, -.005)], BRASS, n=6)
    top, bot, yt, yb = .076, .048, -.068, -.21
    pt = lambda i, t, k=1.: Vector((((bot + (top - bot) * t) * k) * sin(i * PI / 3), yb + (yt - yb) * t, ((bot + (top - bot) * t) * k) * cos(i * PI / 3)))
    for i in range(6):
        l.beam(pt(i, 0), pt(i, 1), .0075, .0075, CAST, bev=.0015, roll=i * PI / 3)
        A, B = pt(i, .44), pt(i + 1, .44)
        l.rod(A, B, .0026, BRASS, 5)
        # what is left of the pane
        h = [(0, .0), (.0, .14 + .1 * (i % 3)), (.22, .06), (.42, .22 - .06 * (i % 2)), (.6, .05), (.8, .14 + .07 * (i % 2)), (1, .06), (1, 0)]
        q = [pt(i, 1 - v, .97) * (1 - u) + pt(i + 1, 1 - v, .97) * u for u, v in h]
        d = ((q[0] + q[-1]) / 2).normalized() * .0016
        solid(l, [tuple(v + d) for v in q] + [tuple(v - d) for v in q], [tuple(range(8)), tuple(range(8, 16))] + [(j, (j + 1) % 8, 8 + (j + 1) % 8, 8 + j) for j in range(8)], SHARD, 10)
    l.lathe(0, yb - .03, 0, [(0, -.012), (.007, -.01), (.0095, -.003), (.006, .003), (.012, .007), (.034, .016), (.052, .026), (.0545, .032), (.05, .036), (0, .036)], CAST, n=6)

    # tar: level with half the glass, humped round the bulb, over the edge on three sides
    def tar(t):
        t.lathe(0, yb + .002, 0, [(0, 0), (.044, 0), (.054, .048), (.048, .058), (.03, .063), (0, .064)], TARB, n=6)
        for a, L, w in ((.35, .1, .0125), (1.55, .125, .015), (2.7, .075, .011), (4.1, .115, .0135), (5.35, .088, .0115)):
            d = Vector((sin(a), 0, cos(a)))
            y = yb + .052
            loft(t, [(*(d * .036 + Y * (y + .004)), w * 1.25, .009), (*(d * .054 + Y * y), w * 1.1, .0095), (*(d * .0605 + Y * (y - .02)), w, .009), (*(d * (.061 - .13 * L) + Y * (y - L * .6)), w * .7, .0075), (*(d * (.063 - .2 * L) + Y * (y - L)), w * .85, .009)], TARB, n=8, step=3)
            t.ball(*(d * (.063 - .2 * L) + Y * (y - L)), w * .95, TARB, sub=2, s=(1, 1.3, 1))
    cast(l, TARB, tar, voxel=.004, tris=1100, soft=80)

    def poured(t):  # and some that was tipped over the roof
        t.lathe(0, -.0215, 0, [(0, -.016), (.058, -.018), (.06, -.011), (.053, -.002), (.05, .008), (.042, .015), (.018, .019), (0, .019)], TARB, n=12)
        for a, L, w in ((.75, .03, .0145), (2.0, 0, .02), (3.0, 0, .015), (4.15, .02, .0165), (5.4, 0, .021)):
            d = Vector((sin(a), 0, cos(a)))
            if not L:
                loft(t, [(*(d * .03 + Y * -.026), w * 1.5, .009), (*(d * .06 + Y * -.0405), w * 1.1, .008), (*(d * .077 + Y * -.049), w * .85, .0085)], TARB, n=8, step=3)
                continue
            loft(t, [(*(d * .03 + Y * -.014), w * 1.6, .009), (*(d * .062 + Y * -.036), w * 1.1, .008), (*(d * .086 + Y * -.054), w, .0075), (*(d * .0885 + Y * (-.06 - L * .5)), w * .7, .0065), (*(d * .0885 + Y * (-.06 - L)), w * .8, .008)], TARB, n=8, step=3)
    cast(l, TARB, poured, voxel=.0042, tris=560, soft=80)
    # the bulb, sunk to its shoulders, still trying
    l.lathe(0, yb + .05, .004, [(.014, 0), (.024, .016), (.0305, .037), (.027, .055), (.015, .067), (0, .071)], BULB, n=14)
    l.tube([(.0315 * cos(k * 1.3), yb + .075 + .006 * k, .004 + .0315 * sin(k * 1.3)) for k in range(6)], .0028, FIL, n=4)
    # a drop that lets go with the shot
    d = g.part("drop", (0, .158, .575), dict(kind="lag", axis="x", angle=.22, also=dict(kind="slide", by=[0, -.05, 0], back=.7)))
    drop(d, .012, -.258, .0, .05, .0125, TARB, n=10)
    drop(d, -.02, -.252, .012, .034, .008, TARB)

    # what they fling: a gob of tar with a lamp in it that has not gone out
    r = g.loose("x_tar")

    def gob(t):
        for x, y, z, q in ((0, 0, 0, .125), (.055, .03, .04, .08), (-.06, -.02, .03, .078), (.02, -.05, -.05, .078), (-.02, .04, -.09, .066), (.012, .0, -.17, .046), (-.02, .01, -.24, .027)):
            t.ball(x, y, z, q, TARB, sub=2)
        t.lathe(0, .0, .0, [(0, 0), (.06, .01), (.062, .118), (.05, .13), (0, .131)], TARB, n=12)
    cast(r, TARB, gob, voxel=.013, tris=700, smooth=5, soft=80)
    with r.at(.0, .135, -.035, rx=1.12):
        r.lathe(0, 0, 0, [(.03, 0), (.034, .02), (.056, .055), (.062, .085), (.05, .12), (.025, .138), (0, .142)], BULB, n=14)
        r.lathe(0, -.062, 0, [(0, -.012), (.012, -.01), (.014, 0), (.03, .006), (.033, .014), (.029, .022), (.033, .03), (.029, .038), (.033, .046), (.033, .066)], BRASS, n=12)
        r.tube([((.02 + .045 * sin(PI * k / 6)) * cos(k * 1.5), .015 + .019 * k, (.02 + .045 * sin(PI * k / 6)) * sin(k * 1.5)) for k in range(7)], .005, FIL, n=4)
    solid(r, [(-.09, .05, .05), (-.15, .12, .09), (-.1, .13, .03), (-.094, .05, .045), (-.154, .12, .085), (-.104, .13, .025)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], SHARD, 10)
