"""Fused guns, sheet g7: five that leave something black behind.

quill: a bow of two barred feathers on a rolled deed, a steel-nibbed pen for a bolt, cobalt ink below
oil_slick: a pump jack nodding on a black pipeline that shines in all colors
roofer: a tiled roof with a chimney and dormers, a tar brush round its muzzle
road_crew: a shovel that rolls out a road, dashes and all
oil_can: a copper can with a long spout, geared and threaded like a sewing machine, and a small one on three wheels
"""
from fuse_lib import *


def lz(m, z, prof, mat, x=0, y=0, n=20, soft=None):
    """Turned with its axle along the barrel: prof = [(radius, how far ahead of z)...]"""
    m.lathe(x, y, z, prof, mat, n=n, axis="z", soft=soft)


def grid(m, rows, mat, soft=60, double=False, loop=False):
    """A skin through rows of points"""
    k = len(rows[0])
    fs = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rows) - 1) for j in range(k if loop else k - 1)]
    m.faces([p for r in rows for p in r], fs, mat, soft=soft, double=double)


def sheet(m, rows, t, mat, soft=50):
    """A leaf with a thickness: rows of points, t along the way its face looks"""
    n, k = len(rows), len(rows[0])
    R = [[Vector(p) for p in r] for r in rows]
    def nor(i, j):
        a = R[min(n - 1, i + 1)][j] - R[max(0, i - 1)][j]
        b = R[i][min(k - 1, j + 1)] - R[i][max(0, j - 1)]
        return a.cross(b).normalized() * t / 2
    up = [[R[i][j] + nor(i, j) for j in range(k)] for i in range(n)]
    dn = [[R[i][j] - nor(i, j) for j in range(k)] for i in range(n)]
    vs = [tuple(p) for r in up for p in r] + [tuple(p) for r in dn for p in r]
    o = n * k
    fs = []
    for i in range(n - 1):
        for j in range(k - 1):
            a, b, c, d = i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j
            fs += [(a, b, c, d), (o + d, o + c, o + b, o + a)]
    for i in range(n - 1):
        for j in (0, k - 1):
            fs.append((i * k + j, (i + 1) * k + j, o + (i + 1) * k + j, o + i * k + j))
    for j in range(k - 1):
        for i in (0, n - 1):
            fs.append((i * k + j, i * k + j + 1, o + i * k + j + 1, o + i * k + j))
    solid(m, vs, fs, mat, soft)


TAR = M("17141c", .12, .15, edge="5a5468", vary=.02)
GOLD = M("e2b050", .3, .55, edge="ffeab0")
GOLD_D = M("a06f2a", .4, .5, edge="e8bc68")

# ================================================================ Quill
VEL = M("ecd9ac", .7, 0, vary=.12, scale=9, edge="fff4d6")
VEL_D = M("cbab74", .75, 0, vary=.15, scale=9, edge="ecd9ac")
HAWK = M("6b3f22", .7, 0, vary=.15, scale=14, edge="a87848")
HAWK_L = M("ead4a8", .7, 0, vary=.08, edge="fff2d8")
HAWK_B = M("2c62b8", .5, .05, vary=.08, edge="86b4f0")
SHAFT = M("f6ecd2", .35, 0, edge="ffffff", vary=.04)
LACQ = M("1c2c5c", .25, .12, edge="6d8ad0", vary=.04)
GLASS = M("1f4fd0", .1, .15, edge="9cc4ff", vary=.06)
GLASS_L = M("5a94f2", .1, .1, edge="d0e6ff", vary=.06)
WAX = M("c4261e", .3, 0, edge="ff7a62", vary=.05)
WAX_D = M("8a1614", .35, 0, edge="d84a3a")
NIB = M("c8d2d8", .22, .55, edge="ffffff", vary=.03)
WRIT = M("3a3040", .7, 0, wear=0)
PY = .076


def plume(m, P, N, wa, wb, bands, mats, s=1):
    """A feather along P with its face to N: barbs in bands that sweep to the tip. wa, wb: how wide it is on either side, by how far along"""
    P = [Vector(p) for p in P]
    K = len(P) - 1
    N = Vector(N)
    def at(t):
        t = max(0, min(1, t)) * K
        i = min(K - 1, int(t))
        return P[i].lerp(P[i + 1], t - i), (P[min(K, i + 2)] - P[max(0, i - 1)]).normalized()
    A, B, E = mats
    for side, wf in ((1, wa), (-1, wb)):
        for i in range(bands):
            t0, t1 = .13 + .87 * i / bands, .13 + .87 * (i + 1) / bands
            w = wf((t0 + t1) / 2)
            split = i in (bands // 3 + (side > 0) * 2, bands * 2 // 3 + (side > 0))
            rows = []
            for q, h in ((0, .004), (.45, .0085), (.84, .004), (1, -.002)):
                row = []
                for t in (t0, t1):
                    p, d = at(t)
                    u = d.cross(N).normalized() * side
                    n = u.cross(d) * side
                    late = q * (.95 + .35 * q)
                    row.append(p + u * w * q * (1 - (.02 if t is t0 else 0) * q - (.1 if split and t is t1 else 0) * q) + d * w * late * (.82 if split else 1) + n * h * (.6 if t is t0 else 1))
                rows.append(row)
            c = B if i % 4 == 2 else A
            for o in (.0009, -.0009):
                Q = [[p + N.normalized() * o for p in (r if (o > 0) != (side > 0) else r[::-1])] for r in rows]
                f = c if o > 0 else c.but(color="fff0cc", glow=.12) if c is B else c.but(color="b98a5a", glow=.12)
                grid(m, Q[:3], f, soft=70)
                grid(m, Q[2:], E if i > 1 else f, soft=70)
    m.tube([p + N.normalized() * .003 for p in P[::2]], .0085, SHAFT, n=6, r2=.0018)


def dip_pen(p):
    """A lacquered holder with a broad steel nib, wet to the eye, the ferrule at 0,0,.08"""
    lz(p, 0, [(0, -.158), (.0045, -.157), (.006, -.15), (.0085, -.08), (.0105, .0), (.0115, .05), (.011, .07)], WAX, n=14)
    for z in (-.13, .052):
        lz(p, z, [(.007 if z < 0 else .011, 0), (.0085 if z < 0 else .0132, .002), (.0085 if z < 0 else .0132, .008), (.007 if z < 0 else .011, .01)], GOLD, n=14)
    lz(p, .068, [(.011, 0), (.0135, .002), (.0135, .02), (.012, .024), (0, .024)], GOLD, n=16)
    rows = []
    for t, w in ((0, .0125), (.18, .0165), (.36, .0185), (.5, .0165), (.68, .0095), (.85, .0045), (1, .0012)):
        z = .088 + .108 * t
        rows.append([(w * sin(a), w * .72 * cos(a) - .003 * t - .003, z) for a in [(-1.25 + 2.5 * j / 8) for j in range(9)]])
    k = 5
    sheet(p, rows[:k], .0022, NIB, soft=60)
    sheet(p, rows[k - 1:], .003, TAR, soft=60)
    p.cyl(0, .009, .127, .0042, .004, HOLE, n=10)
    p.box(0, .0072, .148, .0014, .0035, .038, HOLE, bev=0, rx=.12)
    lz(p, .19, [(0, -.03), (.005, -.02), (.0045, -.005), (.007, .006), (.0062, .013), (0, .02)], TAR, y=-.007, n=10)


@fused("crossbow+tarpot", muzzle=[0, PY, .5], L=dict(p=[0, -.004, .165]), sight=[0, .128, .0], butt=[0, .0, -.35], mag=[0, .1, .22], off=[.1, .14, .02], act=[0, .1, .2], back=[0, .1, .06],
       junk=[[.034, .02, .06], [-.034, .02, .06], [0, .062, -.16]], line="#3a2c58", flash=dict(kind="spit", col="#3b3354", size=.34),
       fx=[dict(kind="drip", at=[0, PY - .008, .49], when="always", col="#17141c", n=3), dict(kind="drip", at=[0, PY - .01, .49], when="fire", col="#17141c", n=8)])
def quill(g):
    b = g.body
    # the tiller, one lacquered casting that parts into two arms at the front
    def tiller(t):
        loft(t, [(0, .03, -.075, .024, .03), (0, .034, -.02, .024, .031), (0, .036, .05, .021, .027), (0, .036, .13, .0195, .025), (0, .036, .22, .021, .025), (0, .038, .3, .026, .026), (0, .042, .36, .026, .024), (0, .046, .385, .017, .017)], LACQ)
        loft(t, [(0, .03, -.02, .018, .03), (0, .005, -.026, .0165, .024), (0, -.012, -.03, .016, .021)], LACQ)
        def arm(s):
            loft(t, [(0, .04, .325, .02, .02), (s * .03, .04, .345, .017, .019), (s * .06, .044, .368, .0145, .0155), (s * .083, .049, .381, .0135, .0135)], LACQ)
        mirror(arm)
        t.cyl(0, .0, .285, .021, .04, LACQ, n=16)
    cast(b, LACQ, tiller, voxel=.0042, tris=870)
    # a gilt tray for the pen, and a gilt line down each flank
    strap(b, [(0, .0655, z) for z in (-.01, .1, .2, .3, .372)], .02, .008, GOLD, k=8)
    for s in (-1, 1):
        b.tube(curve([(s * .0245, .045, -.05), (s * .0225, .044, .05), (s * .021, .043, .14), (s * .0225, .043, .22), (s * .0265, .044, .285), (s * .034, .05, .322)], 2), .0022, GOLD, n=4)
        for z in (.12, .335):
            b.rod((s * .008, .066, z), (s * .014, PY + .003, z), .0035, GOLD, 6)
            b.ball(s * .0142, PY + .005, z, .005, GOLD, sub=1)
        screw(b, (s * .0235, .024, -.02), (s, 0, 0), .0065, GOLD)
        # ferrules for the feathers
        d = Vector((s * .07, .012, .024)).normalized()
        with aim(b, Vector((s * .078, .048, .379)), Vector((s * .078, .048, .379)) + d):
            b.lathe(0, 0, 0, [(.0145, 0), (.0175, .003), (.0175, .008), (.0145, .011), (.0145, .026), (.017, .029), (.017, .034), (.009, .037)], GOLD, n=12)
    # the nut and the rear sight, a letter rack in small
    b.box(0, .062, .022, .026, .02, .03, GOLD_D, bev=.004)
    b.box(0, .062, -.03, .03, .012, .02, GOLD, bev=.003)
    for s in (-1, 1):
        b.tube(curve([(s * .012, .07, -.03), (s * .02, .092, -.03), (s * .017, .116, -.03), (s * .0085, .12, -.03), (s * .008, .109, -.03)], 3), .003, GOLD, n=5)
    # grip: the cap of a fountain pen, with its clip
    with aim(b, (0, -.006, -.0285), (0, -.13, -.055)):
        with b.at(s=(.86, 1, 1.14)):
            b.lathe(0, 0, 0, [(.0195, 0), (.0225, .002), (.0225, .009), (.02, .011)], GOLD, n=18)
            b.lathe(0, 0, 0, [(.0195, .01), (.0215, .03), (.0218, .06), (.0205, .095), (.0185, .112), (.0, .112)], WAX, n=18)
            b.lathe(0, .11, 0, [(.0185, 0), (.0205, .002), (.0205, .006), (.0175, .008), (.014, .015), (.0, .019)], GOLD, n=18)
        b.tube(curve([(.012, .112, .0), (.021, .108, 0), (.0235, .09, 0), (.022, .06, 0), (.0195, .045, 0)], 3), .0028, GOLD, n=6)
        b.ball(.0205, .043, 0, .0052, GOLD, sub=1)
    trigger(b, z=.03, y=-.004, mat=GOLD, guard=LACQ, z1=.088, low=-.058)
    # the deed: a fat roll for a stock, its last page hanging open over a second roll
    RA, RB = Vector((0, .024, -.35)), Vector((0, .034, -.062))
    with aim(b, RA, RB) as L:
        b.lathe(0, 0, 0, [(.0, .002), (.029, 0), (.031, .003), (.031, L - .003), (.029, L), (0, L - .002)], VEL, n=22)
        spi = [((.004 + .0245 * i / 34) * cos(i * .62), -.0008, (.004 + .0245 * i / 34) * sin(i * .62)) for i in range(35)]
        b.tube(spi, .0017, VEL_D, n=3)
        b.lathe(0, -.018, 0, [(0, -.012), (.009, -.0105), (.013, -.004), (.0115, .003), (.006, .007), (.006, .02)], LACQ, n=12)
        b.lathe(0, -.001, 0, [(.007, -.004), (.0105, -.003), (.0105, .002), (0, .002)], GOLD, n=12)
        # ribbon round it
        for h in (.055, .2):
            b.lathe(0, h, 0, [(.031, 0), (.0325, .001), (.0325, .017), (.031, .018)], WAX, n=22)
        b.lathe(0, L - .012, 0, [(.031, 0), (.034, .002), (.034, .012), (.028, .016)], GOLD, n=22)
    z0, z1 = -.338, -.128
    T0, T1 = (lambda z: .024 + (z + .35) * .035), (lambda z: -.108 + (z + .338) * .19)
    rows = []
    for i in range(8):
        z = z0 + (z1 - z0) * i / 7
        row = []
        for j in range(8):
            v = j / 7
            zz = z + (.006 * sin(v * 9) + .003 * sin(v * 23) if i == 7 else 0) - .012 * v * (1 - v) * (i - 3.5) / 3.5
            y = (T0(z)) * (1 - v) + T1(z) * v
            row.append((.029 * (1 - v) ** 1.5 * (1 - .4 * v) + -.013 * sin(v * PI) * .8 + .012 * v ** 3, y, zz))
        rows.append(row)
    sheet(b, rows, .0032, VEL)
    with aim(b, (0, T1(z0 - .004), z0 - .004), (0, T1(z1 + .01), z1 + .01)) as L:
        b.lathe(0, 0, 0, [(0, .001), (.0155, 0), (.017, .002), (.017, L - .002), (.0155, L), (0, L - .001)], VEL, n=16)
        b.tube([((.003 + .012 * i / 20) * cos(i * .68), -.0006, (.003 + .012 * i / 20) * sin(i * .68)) for i in range(21)], .0014, VEL_D, n=3)
        for h, k in ((0, -1), (L, 1)):
            b.lathe(0, h, 0, [(.0055, -.002 * k), (.0055, .007 * k), (.0095, .012 * k), (.0095, .016 * k), (.005, .022 * k), (0, .023 * k)], LACQ, n=10)
    # what is written on it, on both sides
    def at(u, v, o):
        i, j = min(6, int(u * 7)), min(6, int(v * 7))
        a, c = u * 7 - i, v * 7 - j
        p = [Vector(rows[i + di][j + dj]) for di, dj in ((0, 0), (1, 0), (0, 1), (1, 1))]
        q = p[0] * (1 - a) * (1 - c) + p[1] * a * (1 - c) + p[2] * (1 - a) * c + p[3] * a * c
        return q + Vector((o, 0, 0))
    for s in (-1, 1):
        for k in range(5):
            v = .3 + k * .105
            u0, u1 = (.1, (.9, .84, .9, .87, .55)[k])
            if s > 0:
                u0, u1 = 1 - u1, .92
                if k < 2:
                    u1 = .72
            elif k < 2:
                u0 = .3
            n = 7
            pts = [at(u0 + (u1 - u0) * i / n, v + .014 * (i % 2) - .007, s * .0026) for i in range(n + 1)]
            b.faces([tuple(q + Vector((0, h, 0))) for q in pts for h in (-.0017, .0017)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], WRIT, double=True)
        a = at(.82 if s > 0 else .19, .35, s * .003)
        ring(b, a, (1, 0, 0), .0095, .0026, HAWK_B, n=9, k=3)
        b.rod(a + Vector((0, .013, 0)), a - Vector((0, .013, 0)), .0022, HAWK_B, 4)
    # ink: a cobalt bottle hung by its neck, eight-sided, with a label
    with b.at(0, -.076, .285):
        for prof, mt in (([(0, 0), (.036, 0), (.043, .005), (.0445, .012), (.0445, .032)], GLASS), ([(.0445, .032), (.0445, .044), (.04, .053), (.026, .061), (.0205, .064), (.0205, .07)], GLASS_L)):
            b.lathe(0, 0, 0, prof, mt, n=8, soft=30)
        b.lathe(0, .066, 0, [(.02, 0), (.0265, .002), (.0275, .006), (.0275, .013), (.0225, .017), (.02, .017)], GOLD, n=18)
        for s in (-1, 1):
            with b.at(s * .0412, .022, 0, rz=-s * PI / 2):
                b.lathe(0, 0, 0, [(0, -.004), (.0145, -.004), (.0145, .0012), (.013, .002), (0, .002)], VEL, n=16)
                b.prism([(0, -.009), (.0045, -.002), (.0055, .003), (.004, .007), (0, .0085), (-.004, .007), (-.0055, .003), (-.0045, -.002)], .001, WRIT, y=.002, axis="y", bev=0)
    # ink that ran over the front and down the glass
    b.ball(0, .055, .386, .017, TAR, sub=2, s=(1.25, .75, .8), bump=.2)
    for x, l, r in ((0, .062, .0075), (.017, .035, .006), (-.018, .046, .0065)):
        b.tube(curve([(x, .056, .388), (x * 1.1, .04, .394), (x * 1.1, .03 - l * .5, .392), (x * 1.1, .03 - l, .39)], 2), r, TAR, n=5, r2=r * .6)
        b.ball(x * 1.1, .027 - l, .39, r * 1.15, TAR, sub=1, s=(1, 1.4, 1))
    # the feathers
    for s in (-1, 1):
        o = Vector((s * .1, .052, .387))
        f = g.part("feather_" + "lr"[s < 0], o, dict(kind="swing", axis="y", angle=s * -.07, time=.2))
        P = [Vector(p) - o for p in curve([(s * .1, .052, .387), (s * .172, .066, .41), (s * .255, .094, .4), (s * .33, .132, .35), (s * .385, .178, .27), (s * .405, .222, .18)], 6)]
        wa = lambda t: keys((0, .016), (.2, .032), (.6, .043), (.85, .034), (1, .014))(t)
        wb = lambda t: keys((0, .024), (.18, .056), (.5, .09), (.8, .07), (1, .02))(t)
        plume(f, P, (s * .5, .75, .3), *((wb, wa) if s > 0 else (wa, wb)), 24, (HAWK, HAWK_L, HAWK_B), s)
        # the string turns about the tip
        T = Vector((s * .392, .19, .245))
        w = g.part("string_" + "lr"[s < 0], T, dict(kind="swing", axis="y", angle=s * .36, time=.18))
        d = Vector((0, PY, .044)) - T
        w.tube([(0, 0, 0), d * .5, d], .0026, CORD, n=5)
        ring(w, (0, 0, 0), (s * .4, 1, -.6), .0065, .0028, WAX, n=8, k=4)
    # the pen
    p = g.part("pen", (0, PY + .004, .2), dict(kind="pull", by=[0, 0, -.1], also=dict(kind="drop", by=[.05, .1, -.04])))
    with p.at(0, 0, .1):
        dip_pen(p)
    q = g.loose("x_spike")
    with q.at(0, 0, -.03, s=1.75):
        dip_pen(q)
    # the seal swings from its ribbon
    r = g.part("seal", (0, T1(-.2) - .012, -.2), dict(kind="lag", axis="z", angle=.35))
    for s, l in ((1, .068), (-1, .056)):
        strap(r, curve([(0, .006, 0), (0, -.02, s * .008), (0, -l, s * .021)], 3), .003, .013, WAX_D if s < 0 else WAX, side=X, k=6)
    with r.at(.0, -.018, 0, rz=PI / 2):
        n = 18
        r.prism([(.0195 * (1 + .07 * sin(i * 2.4)) * cos(2 * PI * i / n), .0195 * (1 + .07 * sin(i * 2.4)) * sin(2 * PI * i / n)) for i in range(n)], .012, WAX, y=-.006, axis="y", bev=.003)
        for q in (-1, 1):
            r.torus(0, q * .006, 0, .012, .0018, WAX_D, n=12, k=3)
            for i in range(3):
                a = i * PI / 3
                r.box(0, q * .006 - .0012, 0, .018, .0024, .0028, WAX_D, bev=0, ry=a)


# ================================================================ Oil Slick
OIL = M("0f0d14", .1, .2, edge="4a4560", vary=.02, wear=0)
O_VIO = M("5a2f9c", .14, .3, wear=0, vary=.1)
O_BLU = M("2760c4", .14, .3, wear=0, vary=.1)
O_TEAL = M("1fae9e", .14, .3, wear=0, vary=.1)
O_GOLD = M("e8b04e", .14, .3, wear=0, vary=.1)
O_PINK = M("ee8f86", .14, .3, wear=0, vary=.1)
DERR = M("ecdfbd", .38, .08, edge="ffffff", vary=.05)
DERR_D = M("bdb49a", .45, .08, edge="f0ead8", vary=.06)
VALVE = M("d92f22", .3, .1, edge="ff8f78")
IRON = M("4b5560", .4, .4, edge="a6b4c0")
RUBB = M("22232a", .75, 0, edge="5a5c68")
SLICK = [OIL, OIL, OIL, O_VIO, O_BLU, O_TEAL, O_GOLD, O_PINK, O_VIO, OIL, OIL, OIL, O_BLU, O_TEAL, O_GOLD, O_VIO]
WIDE = [2.1, 2.1, 2.1, .8, .55, .75, .5, .45, .6, 2.1, 2.1, 2.1, .5, .5, .35, .5]


def slick(m, P, size, turn, k0=0., wob=.35, mats=SLICK, wide=WIDE, caps=True):
    """A black pipe with the colors of oil on water running along it: every color is one strip that winds, swells and narrows on its way. size(t) = (across, up)"""
    P = [Vector(p) for p in P]
    N, n = len(P), len(mats)
    rows = []
    for i, p in enumerate(P):
        t = i / (N - 1)
        d = (P[min(N - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        x = Vector((0, 1, 0)).cross(d) if abs(d.y) < .93 else Vector((1, 0, 0))
        x.normalize()
        y = d.cross(x)
        w = [max(.12, q * (1 + (.55 if q < 1 else -.1) * sin(7 * t * turn + j * .8 + k0))) for j, q in enumerate(wide)]
        T, a, row = sum(w), k0 + turn * 2 * PI * t + wob * sin(11 * t + k0), []
        sx, sy = size(t)
        for q in w:
            row.append(p + x * sx * cos(a) + y * sy * sin(a))
            a += q / T * 2 * PI
        rows.append(row)
    for mt in {id(q): q for q in mats}.values():
        vs, fs = [], []
        for j in range(n):
            if mats[j] is mt:
                o = len(vs)
                for r in rows:
                    vs += [r[j], r[(j + 1) % n]]
                fs += [(o + 2 * i, o + 2 * i + 1, o + 2 * i + 3, o + 2 * i + 2) for i in range(N - 1)]
        m.faces(vs, fs, mt, soft=80)
    if caps:
        m.faces(rows[0], [tuple(range(n))[::-1]], mats[0])
        m.faces(rows[-1], [tuple(range(n))], mats[0])
    return rows


def flange(m, a, d, R, t, mat, bolts=6, n=16, bolt=None, hole=0):
    """A bolted joint in a pipe"""
    with aim(m, Vector(a), Vector(a) + Vector(d)):
        m.lathe(0, 0, 0, [(hole or R * .7, 0), (R - .002, 0), (R, .002), (R, t - .002), (R - .002, t), (hole or R * .7, t)], mat, n=n)
        for i in range(bolts):
            c, s = R * .86 * cos(2 * PI * (i + .5) / bolts), R * .86 * sin(2 * PI * (i + .5) / bolts)
            m.cyl(c, -.004, s, R * .085, t + .008, bolt or IRON, n=6)


@fused("hose+tarpot", muzzle=[0, -.012, .56], L=dict(p=[0, -.094, .2]), mag=[.075, .04, .02], off=[.16, .0, -.06], act=[.09, .02, .3], line="#1a1620",
       junk=[[.05, .01, -.09], [-.05, .02, .02], [-.05, .0, .24]], flash=dict(kind="spit", col="#2a2436", size=.4),
       fx=[dict(kind="drip", at=[0, -.03, .55], when="always", col="#14111a", n=4), dict(kind="drip", at=[0, -.02, .55], when="fire", col="#3a2a6a", n=8), dict(kind="smoke", at=[0, .1, -.12], when="hot", col="#4a4654", n=2)])
def oil_slick(g):
    b = g.body
    # the pipeline: out of an elbow behind, straight on, and flat and wide at the mouth
    P = curve([(0, -.105, -.215), (0, -.05, -.208), (0, -.008, -.17), (0, .0, -.11), (0, .0, .0), (0, .0, .1), (0, .0, .2), (0, .0, .3), (0, -.002, .38), (0, -.008, .46), (0, -.012, .53)], 2)
    fl = keys((0, .036), (.2, .041), (.72, .041), (.86, .062), (1, .1))
    fh = keys((0, .036), (.2, .041), (.72, .041), (.88, .03), (1, .021))
    slick(b, P, lambda t: (fl(t), fh(t)), 1.35, k0=.6)
    # the lips of the mouth, and the oil that leaves it
    ov = lambda a, c, z, y=-.012: [(a * math.copysign(abs(cos(q)) ** .8, cos(q)), y + c * math.copysign(abs(sin(q)) ** .8, sin(q)), z) for q in [2 * PI * i / 26 for i in range(26)]]
    grid(b, [ov(.098, .019, .518), ov(.106, .027, .52), ov(.109, .03, .53), ov(.107, .028, .545), ov(.098, .019, .547), ov(.092, .013, .53)], DERR, loop=True, soft=40)
    b.faces(ov(.094, .0155, .537), [tuple(range(26))], OIL)
    for s in (-1, 1):
        for x in (.03, .075):
            b.rod((s * x, .006 if x < .05 else .002, .5325), (s * x, .022 if x < .05 else .016, .5325), .0042, IRON, 6)
    cols = [OIL, O_VIO, O_BLU, O_TEAL, O_GOLD, O_PINK, O_VIO, OIL]
    for j, mt in enumerate(cols):
        x0, x1 = -.05 + j * .0125, -.05 + (j + 1) * .0125
        rows = []
        for i in range(6):
            t = i / 5
            k = 1 - .45 * t
            e = lambda x: Vector((x * k + .008 * sin(5 * t), -.022 - .078 * t ** 1.6 - (.02 * (1 - (x / .05) ** 2)) * t, .546 + .028 * sin(t * PI * .62)))
            rows.append([e(x1), e(x0)])
        grid(b, rows, mt, double=True, soft=80)
    loft(b, [(0, -.018, .532, .05, .006), (0, -.032, .553, .046, .008), (.003, -.062, .558, .035, .0095), (.002, -.095, .557, .026, .011), (.004, -.118, .558, .013, .009), (.004, -.128, .559, .003, .003)], OIL, n=10, step=2)
    # joints
    for z, R in ((-.128, .062), (.045, .06), (.262, .06)):
        lz(b, z, [(.04, 0), (R - .002, 0), (R, .002), (R, .009), (R - .005, .01), (R - .005, .012), (R, .013), (R, .02), (R - .002, .022), (.04, .022)], DERR, n=16)
        for i in range(6):
            q = PI / 6 + i * PI / 3
            b.cyl(R * .86 * cos(q), R * .86 * sin(q), z - .004, .0048, .03, IRON, n=6, axis="z")
    # rubber hose that goes on to the drum
    with aim(b, (0, -.095, -.214), (0, -.13, -.217)):
        b.lathe(0, 0, 0, [(.035, 0), (.046, .002), (.046, .012), (.041, .015), (.041, .024), (.046, .027), (.046, .037), (.03, .04)], VALVE, n=16)
    pts = curve([(0, -.13, -.217), (.012, -.175, -.21), (.07, -.215, -.18), (.15, -.215, -.17), (.235, -.175, -.215), (.29, -.09, -.31), (.3, .0, -.41)], 3)
    b.tube(pts, .027, RUBB, n=8)
    for i in range(3, len(pts) - 1, 4):
        ring(b, pts[i], Vector(pts[i + 1]) - Vector(pts[i - 1]), .0275, .005, IRON, n=10, k=3)
    # grips: cream castings with ribs of black rubber let in
    def hold(t):
        loft(t, [(0, -.03, .01, .02, .034), (0, -.05, .003, .017, .026), (0, -.085, -.008, .0175, .0225), (0, -.12, -.02, .0175, .022), (0, -.142, -.027, .0205, .026), (0, -.15, -.029, .015, .02)], DERR, n=14)
        loft(t, [(0, -.03, .195, .022, .026), (0, -.05, .198, .0165, .018), (0, -.09, .2, .0165, .0175), (0, -.13, .202, .0165, .0175), (0, -.15, .203, .02, .021), (0, -.158, .203, .014, .015)], DERR, n=14)
    cast(b, DERR, hold, voxel=.004, tris=540)
    for k in range(5):
        y = -.062 - k * .0155
        with b.at(0, y, -.001 - k * .0051, rx=.27):
            b.stack.append(b.stack[-1] @ Matrix.Diagonal((.92, 1, 1.22, 1)))
            b.torus(0, 0, 0, .0185, .0042, RUBB, n=12, k=3)
            b.stack.pop()
        b.torus(0, y - .004, .199 + .0006 * k, .0168, .0042, RUBB, n=12, k=3)
    trigger(b, z=.04, y=-.04, mat=VALVE, guard=IRON, z1=.098, low=-.098)
    # skid: two rails on saddles, with the walking beam's tower on it
    for s in (-1, 1):
        strap(b, [(s * .026, .058, -.15), (s * .026, .058, .02), (s * .026, .058, .205)], .009, .016, DERR, side=X, k=8)
        for z in (-.1, .03, .185):
            strap(b, curve([(s * .026, .056, z), (s * .037, .04, z), (s * .043, .015, z)], 1), .018, .006, IRON, side=Z, k=6)
    PV = Vector((0, .222, .075))
    for s in (-1, 1):
        for z in (.0, .15):
            b.beam((s * .028, .062, z), (s * .0165, PV.y - .004, PV.z + (z - PV.z) * .16), .0085, .0085, DERR, bev=.0012)
        zs = lambda z, t: PV.z + (z - PV.z) * (1 - .84 * t)
        xs = lambda t: s * (.028 - .0115 * t)
        ts = (.05, .36, .62, .84)
        for i, (t0, t1) in enumerate(zip(ts, ts[1:])):
            y0, y1 = .062 + .156 * t0, .062 + .156 * t1
            b.rod((xs(t0), y0, zs(.0, t0)), (xs(t1), y1, zs(.15, t1)), .0034, DERR, 4)
            b.rod((xs(t0), y0, zs(.15, t0)), (xs(t1), y1, zs(.0, t1)), .003, DERR, 4)
            b.rod((xs(t1), y1, zs(.0, t1)), (xs(t1), y1, zs(.15, t1)), .003, DERR, 4)
    b.box(0, PV.y - .016, PV.z, .044, .011, .036, DERR_D, bev=.002)
    for s in (-1, 1):
        b.box(s * .0155, PV.y - .006, PV.z, .008, .02, .022, IRON, bev=.002)
        boss(b, s * .019, PV.y, PV.z, [(.0095, 0), (.0095, .003), (.006, .005), (0, .005)], VALVE, s=s, n=12)
    # gear case for the crank
    def case(t):
        t.box(0, .058, -.098, .04, .05, .075, DERR, bev=.01)
        t.cyl(-.022, .112, -.098, .024, .044, DERR, n=18, axis="x")
    cast(b, DERR, case, voxel=.004, tris=230)
    CR = (0, .112, -.098)
    # the walking beam with the horse's head
    a0 = .2
    t = g.part("beam", PV, dict(kind="tick", axis="x", angle=a0, time=1.1, also=dict(kind="swing", axis="x", angle=-.1, time=.3)))
    with t.at(rx=-a0 / 2):
        t.prism([(-.2, -.011), (-.03, -.019), (.03, -.019), (.225, -.012), (.225, .012), (.03, .019), (-.03, .019), (-.2, .011)], .009, DERR, axis="x", bev=.001)
        for q in (-1, 1):
            strap(t, [(0, q * .012, -.203), (0, q * .02, -.03), (0, q * .02, .03), (0, q * .013, .215)], .027, .006, DERR, side=X, k=8)
        for z in (-.13, -.075, .08, .14):
            t.cyl(-.0056, 0, z, .0075, .0112, HOLE, n=10, axis="x")
        R = .272
        arc = [(R * cos(math.radians(q)), R * sin(math.radians(q))) for q in range(-29, 34, 6)]
        head = arc + [(R * cos(.6) - .016, R * sin(.6) + .012), (.203, .15), (.196, .118), (.2, .06), (.186, .03), (.184, -.022), (.194, -.05), (.203, -.08), (.2, -.112), (.204, -.134), (.218, -.142)]
        t.prism(head, .024, VALVE, axis="x", bev=.004)
        inn = [(z * .86 + .0325, y * .82) for z, y in head]
        for s in (-1, 1):
            t.prism(inn, .003, DERR, x=s * .0122, axis="x", bev=0)
            boss(t, s * .0135, .085, .232, [(.0115, 0), (.0115, .0025), (.009, .004), (0, .004)], IRON, s=s, n=12)
            boss(t, s * .017, .085, .232, [(.0055, 0), (.004, .002), (0, .0025)], VALVE, s=s, n=8)
            boss(t, s * .004, 0, 0, [(.019, 0), (.019, .008), (.012, .011), (0, .011)], IRON, s=s, n=14)
            # the arms that go down to the crank, and the weight they carry over
            strap(t, [(s * .017, .002, -.192), (s * .025, -.05, -.186), (s * .0255, -.112, -.176)], .011, .006, IRON, side=Z, k=6)
        t.rod((-.02, 0, -.192), (.02, 0, -.192), .006, VALVE, 8)
        t.prism([(.0, -.02), (.0, .02), (-.02, .022), (-.026, .0), (-.02, -.022)][::-1], .034, VALVE, z=-.2, axis="x", bev=.004)
    # the bridle and the polished rod: it goes up and down with the head
    FR = 2.
    w = g.part("rod", (0, .1, PV.z + .272 - FR), dict(kind="tick", axis="x", angle=a0 * .272 / FR, time=1.1, also=dict(kind="swing", axis="x", angle=-.1 * .272 / FR, time=.3)))
    with w.at(0, .272 * a0 / 2, FR):
        for s in (-1, 1):
            w.rod((s * .008, .115, .0025), (s * .012, .035, .0025), .0022, IRON, 5)
        w.box(0, .026, .002, .036, .01, .014, VALVE, bev=.002)
        w.rod((0, -.085, .0), (0, .042, .0), .0052, NICKEL, 10)
    # stuffing box where the rod goes into the pipe
    WZ = PV.z + .272
    b.lathe(0, .02, WZ, [(.024, 0), (.024, .016), (.03, .018), (.03, .026), (.018, .029), (.018, .042), (.023, .044), (.023, .05), (.012, .055), (.007, .055)], DERR, n=12)
    for i in range(4):
        a = PI / 4 + i * PI / 2
        b.cyl(.0255 * cos(a), .034, WZ + .0255 * sin(a), .003, .015, IRON, n=6)
    # crank and its half-moon weights
    c = g.part("crank", CR, dict(kind="spin", axis="x", idle=.45, fire=2.2))
    for s in (-1, 1):
        o = [(.058 * cos(q), .058 * sin(q)) for q in [math.radians(k) for k in range(-160, -19, 20)]] + [(.018, .012), (.0, .02), (-.018, .012)]
        c.prism(o, .013, IRON, x=s * .036, axis="x", bev=.003)
        boss(c, s * .042, 0, 0, [(.013, 0), (.013, .004), (.007, .007), (0, .007)], VALVE, s=s, n=12)
        for q in (-.8, -1.57, -2.34):
            boss(c, s * .042, .04 * sin(q), .04 * cos(q), [(.006, 0), (.006, .002), (0, .003)], NICKEL, s=s, n=8)
    c.rod((-.036, 0, 0), (.036, 0, 0), .008, NICKEL, 8)
    # the valve on the left
    b.lathe(.036, .004, .302, [(.021, 0), (.021, .008), (.013, .012), (.013, .02)], DERR, n=14, axis="x")
    b.rod((.05, .004, .302), (.078, .004, .302), .0045, NICKEL, 8)
    v = g.part("valve", (.079, .004, .302), dict(kind="spin", axis="x", idle=0, fire=1.4))
    v.torus(0, 0, 0, .041, .0068, VALVE, n=18, k=5, axis="x")
    for i in range(5):
        a = i * 2 * PI / 5
        v.tube([(-.006, 0, 0), (-.004, .022 * cos(a), .022 * sin(a)), (0, .04 * cos(a), .04 * sin(a))], .0046, VALVE, n=5)
    v.lathe(-.012, 0, 0, [(.012, 0), (.012, .008), (.007, .012), (.007, .017), (0, .018)], IRON, n=10, axis="x")
    # a gauge on the right
    b.rod((-.036, .012, .155), (-.055, .02, .155), .006, IRON, 8)
    with b.at(-.053, .022, .155, rz=PI / 2 - .12):
        b.lathe(0, 0, 0, [(.0, 0), (.021, 0), (.025, .003), (.025, .013), (.021, .015), (.02, .012), (0, .012)], VALVE, n=20)
        b.lathe(0, .0122, 0, [(.02, 0), (0, .0006)], CREAM, n=16)
        b.beam((0, .0135, .004), (.009, .0135, -.013), .0024, .001, INK, bev=0)

    # on the back: an oil drum on a frame, brimful, with colors running down its side
    r = g.loose("x_hosereel")
    with r.at(0, -.27, 0):
        r.lathe(0, 0, 0, [(0, 0), (.165, 0), (.172, .008), (.166, .02), (.166, .165), (.176, .172), (.176, .19), (.166, .197), (.166, .33), (.176, .337), (.176, .355), (.166, .362), (.166, .49), (.174, .5), (.172, .515), (.156, .513), (.154, .498)], DERR, n=18)
        r.lathe(0, 0, 0, [(.1665, .215), (.1685, .217), (.1685, .31), (.1665, .312)], VALVE, n=18)
        r.lathe(0, 0, 0, [(.156, .5), (.12, .514), (0, .518)], OIL, n=18)
        for a, l, w in ((2.15, .3, .5), (3.2, .2, .36), (4.2, .36, .46)):
            for j, mt in enumerate((OIL, O_VIO, O_TEAL, O_GOLD, O_PINK, OIL)):
                rows = []
                for y, R, k in ((.514, .15, 1.2), (.522, .166, 1.1), (.508, .179, 1), (.44, .1785, .75), (.35, .182, .6), (.5 - l, .1785, .5), (.47 - l, .1755, .2)):
                    q = [a + (i / 6 - .5) * w * k for i in (j, j + 1)]
                    rows.append([(R * sin(u), max(y, .47 - l), R * cos(u)) for u in q])
                grid(r, [q[::-1] for q in rows], mt, soft=80)
        r.lathe(.08, .51, .06, [(.03, 0), (.03, .022), (.02, .026), (.02, .05), (0, .052)], IRON, n=10)
        r.torus(.08, .57, .06, .042, .0085, VALVE, n=12, k=4)
        for i in range(2):
            r.beam((.08 - .04 * (1 - i), .57, .06 - .04 * i), (.08 + .04 * (1 - i), .57, .06 + .04 * i), .01, .008, VALVE, bev=0)
        r.box(0, .06, .185, .2, .38, .03, IRON, bev=.008)
        r.tube([(-.165, .08, -.02), (-.23, .08, -.03), (-.25, .12, -.03), (-.25, .22, -.03)], .024, RUBB, n=6)
        r.lathe(-.165, .08, -.02, [(.034, -.02), (.034, .02)], VALVE, n=8, axis="x")


# ================================================================ Roofer
T1, T2, T3 = M("cf5f3c", .6, 0, vary=.12, edge="f0a07a"), M("b54c30", .6, 0, vary=.12, edge="e08a66"), M("e07f55", .6, 0, vary=.12, edge="ffc09a")
SLT = M("3f5a7c", .45, .05, vary=.1, edge="94b0cc")
SLT_L = M("6484a6", .45, .05, vary=.1, edge="b4cce0")
VERD = M("58ad96", .5, .15, vary=.12, scale=9, edge="f0a878")
COPB = M("d77c48", .32, .5, edge="ffc79a")
STUC = M("f3e6c8", .7, 0, vary=.06, edge="fffaf0")
BRICK = M("a8412c", .7, 0, vary=.2, scale=22, edge="d88468")
PANE = Mat("ffbe55", .3, 0, glow=.75, wear=0, dirt=0)
ASH = M("dcb882", .5, 0, vary=.16, scale=10, streak=.2, edge="f8e0b4")
HIDE = M("7a4426", .7, 0, vary=.12, edge="bb7c50")
BRIS = M("6b472c", .7, 0, edge="a87a50", vary=.15)


def roof_at(u, v, o=0.):
    """The roof: u from the gable behind (0) to the barrel (1), v from the gutter (0) to the ridge (1). o: how far off its skin"""
    z = -.15 + .36 * u
    W = keys((0, .064), (.3, .062), (1, .036))(u)
    e = keys((0, .024), (.6, .03), (1, .036))(u)
    top = .148 - .072 * (1 - (1 - u) ** 2.1) + .012 * max(0, u - .8) / .2

    x = W * (1 - v) ** .72 * (1 - .16 * sin(v * PI))
    y = e + (top - e) * (v ** .92 if v > 0 else v * 1.3)
    n = Vector((1, .35 + v, 0)).normalized()
    return Vector((x, y, z)) + n * o


def tiles(m, s, rows, cols, pick):
    """Beaver-tail tiles in courses, each course lying on the one below it"""
    for i in range(rows):
        v0, v1 = i / rows - .012, min(1, (i + 1.35) / rows)
        by = {}
        for j in range(cols + i % 2):
            u0, u1 = (j - .5 * (i % 2)) / cols, (j + 1 - .5 * (i % 2)) / cols
            u0, u1 = max(0, u0) + .004, min(1, u1) - .004
            if u1 - u0 < .02:
                continue
            um = (u0 + u1) / 2
            dv = .62 / rows
            low = [(u0, v0 + dv), (u0 + (u1 - u0) * .17, v0 + dv * .3), (um, v0), (u1 - (u1 - u0) * .17, v0 + dv * .3), (u1, v0 + dv)]
            f = [roof_at(u, v, .0062) for u, v in low] + [roof_at(u1, v1, .0022), roof_at(u0, v1, .0022)]
            k = [roof_at(u, v, .0008) for u, v in low]
            by.setdefault(pick(i, j), []).append((f, k))
        for mt, L in by.items():
            vs, fs = [], []
            for f, k in L:
                o = len(vs)
                vs += [(s * q.x, q.y, q.z) for q in f + k]
                q = [tuple(range(7))] + [(e + 1, e, 7 + e, 8 + e) for e in range(4)]
                fs += [tuple(o + e for e in (c if s < 0 else c[::-1])) for c in q]
            m.faces(vs, fs, mt, soft=25)


@fused("nailer+tarpot", muzzle=[0, .056, .4], L=dict(p=[0, -.078, .152]), sight=[0, .19, .0], mag=[.07, -.01, .05], off=[.14, -.1, .03], act=[.03, .06, .28],
       junk=[[.0, .075, .17], [-.05, .02, .12], [.052, .0, .16]], flash=dict(kind="star", col="#ffb45a", size=.36),
       fx=[dict(kind="drip", at=[0, .02, .37], when="always", col="#17141c", n=2), dict(kind="drip", at=[0, .02, .38], when="fire", col="#17141c", n=5), dict(kind="smoke", at=[-.03, .215, -.075], when="hot", col="#a8a4a0", n=3), dict(kind="smoke", at=[-.03, .215, -.075], when="fire", col="#8a8684", n=1)])
def roofer(g):
    b = g.body
    BY = .056
    # floor beam and neck, one casting of weathered copper
    def keel(t):
        loft(t, [(0, .02, -.145, .05, .014), (0, .016, -.09, .046, .018), (0, .014, .0, .04, .022), (0, .018, .09, .034, .022), (0, .03, .17, .03, .024), (0, .05, .215, .029, .028)], VERD, n=16)
        loft(t, [(0, .01, -.005, .021, .036), (0, -.012, -.003, .018, .026), (0, -.03, -.006, .0165, .0215)], VERD)
        t.cyl(0, -.028, .152, .0205, .04, VERD, n=16)
    cast(b, VERD, keel, voxel=.0042, tris=700)
    # the roof
    def pick(i, j):
        x = (j - .5 * (i % 2)) - 7.5
        if .9 < abs(x) + abs(i - 2) < 2.1 or i == 5:
            return SLT if (i + j) % 2 else SLT_L
        return (T1, T2, T1, T3)[(i * 5 + j * 3) % 4]
    for s in (-1, 1):
        tiles(b, s, 6, 10, pick)
        grid(b, [[(s * q.x, q.y, q.z) for q in [roof_at(u / 8, v / 5) for v in (range(6) if s > 0 else range(5, -1, -1))]] for u in range(9)], T2)
    # ridge caps
    for i in range(9):
        u0, u1 = i / 9 - .012, (i + 1) / 9
        rows = []
        for u, r in ((u0, .0125), (u0 + .02, .0135), (u1, .0105)):
            q = roof_at(max(0, u), 1)
            rows.append([(-r * sin(a), q.y - .003 + r * cos(a) * .9, q.z - (.004 if u is u0 else 0)) for a in [math.radians(k) for k in (-105, -60, -20, 20, 60, 105)]])
        grid(b, rows, SLT if i % 2 else SLT_L, soft=50)
    # the gable: stucco, a round window with a light on, a barge board
    ed = [roof_at(0, v / 8) for v in range(9)]
    o = [(q.x * .93, q.y - .002) for q in ed] + [(-q.x * .93, q.y - .002) for q in ed[-2::-1]]
    b.prism([(-x, y) for x, y in o][::-1], .012, STUC, z=-.146, axis="z", bev=0)
    for s in (-1, 1):
        strap(b, [(s * (q.x + .004), q.y + .001, -.156) for q in ed], .016, .008, VERD, side=Z, k=4)
    b.ball(0, ed[-1].y + .002, -.157, .0125, COPB, sub=2)
    with b.at(0, .072, -.152):
        lz(b, 0, [(0, -.0015), (.0195, -.0015), (.0195, .003)], PANE, n=18)
        b.torus(0, 0, -.002, .0205, .0042, COPB, n=16, k=4, axis="z")
        for a in (0, PI / 2):
            b.beam((-.02 * cos(a), -.02 * sin(a), -.003), (.02 * cos(a), .02 * sin(a), -.003), .003, .003, COPB, bev=0)
    # gutters on brackets, and the pipe they drain into for the left hand
    for s in (-1, 1):
        us = [i / 8 for i in range(9)]
        rows = []
        for u in us:
            q = roof_at(u, 0)
            cx, cy = q.x + .0085, q.y - .001
            rows.append([(s * (cx + r * cos(a)), cy + r * sin(a), q.z + (-.012 if u == 0 else 0)) for r, a in [(.0115, 0), (.0115, -.7), (.0115, -1.57), (.0115, -2.44), (.0115, -PI), (.009, -PI), (.009, -2.2), (.009, -.94), (.009, 0)]])
        grid(b, rows if s > 0 else [r[::-1] for r in rows], VERD, loop=True, soft=50)
        for r in (rows[0], rows[-1]):
            b.faces(r[:5], [(0, 1, 2, 3, 4)], COPB, double=True)
        for u in (.12, .5, .9):
            q = roof_at(u, 0)
            strap(b, [(s * (q.x + .0085 + .0125 * cos(a)), q.y - .001 + .0125 * sin(a), q.z) for a in (.1, -.95, -2.1, -3.1)], .009, .003, COPB, side=Z, k=4)
    with aim(b, (0, -.03, .152), (0, -.13, .153)) as L:
        b.lathe(0, 0, 0, [(.0175, 0), (.0165, .02), (.0165, L)], VERD, n=14)
        for h in (.002, .034, .068, L - .006):
            b.lathe(0, h, 0, [(.0165, -.001), (.0198, .001), (.0198, .008), (.0165, .01)], COPB, n=14)
    loft(b, [(0, -.128, .153, .0165, .0165), (0, -.145, .158, .0165, .0165), (0, -.155, .172, .017, .0165), (0, -.158, .19, .0195, .018)], VERD, n=12, p=2, step=2)
    lz(b, .188, [(.0195, 0), (.0225, .002), (.0225, .006), (.017, .006), (.0, .001)], COPB, y=-.158, n=14)
    # grip: an ash hammer handle, its end dipped in tar
    loft(b, [(0, -.026, -.005, .0175, .023), (0, -.045, -.009, .0165, .0205), (0, -.075, -.017, .018, .022), (0, -.105, -.026, .0175, .0215), (0, -.128, -.033, .02, .0255), (0, -.137, -.036, .017, .022)], ASH, n=12, step=2)
    loft(b, [(0, -.112, -.0282, .0183, .0228), (0, -.128, -.033, .0212, .0268), (0, -.139, -.0365, .0175, .0225), (0, -.1415, -.037, .008, .01)], TAR, n=12, step=2)
    for x, y, l in ((.017, -.108, .014), (.004, -.11, .022), (-.0165, -.108, .017)):
        b.ball(x * .98, y + .001, -.0275 + .021 * (1 - abs(x) / .02), .0052, TAR, sub=1, s=(1, l / .0052 * .7, 1))
    strap(b, [(.0185, -.03, -.004), (.013, -.03, .017), (0, -.03, .0215), (-.013, -.03, .017), (-.0185, -.03, -.004), (-.013, -.03, -.026), (0, -.03, -.03), (.013, -.03, -.026), (.0185, -.03, -.004)], .011, .003, COPB, side=Y, k=6)
    trigger(b, z=.043, y=-.012, mat=COPB, guard=VERD, z1=.1, low=-.066)
    # dormers with a light on
    for s in (-1, 1):
        q = roof_at(.44, .42)
        with b.at(s * q.x, q.y, q.z):
            b.prism([(-.0185, -.014), (.0185, -.014), (.0185, .013), (0, .029), (-.0185, .013)], .034, STUC, x=0, axis="x", bev=.001)
            b.prism([(-.0125, -.008), (.0125, -.008), (.0125, .0095), (0, .0195), (-.0125, .0095)], .003, PANE, x=s * .017, axis="x", bev=0)
            for a, c in (((0, -.008), (0, .019)), ((-.0125, .003), (.0125, .003))):
                b.beam((s * .0188, a[1], a[0]), (s * .0188, c[1], c[0]), .0026, .0026, STUC, bev=0)
            for k in (-1, 1):
                strap(b, [(s * .0, .0335, 0), (s * .0, .0125, k * .0255)], .05, .0055, SLT, side=X, k=6)
            b.rod((s * -.02, .034, 0), (s * .0255, .034, 0), .0042, COPB, 6)
            b.box(s * .019, -.0165, 0, .008, .005, .042, COPB, bev=.001)
    # chimney on the right of the ridge
    CX, CZ = -.031, -.075
    b.box(CX, .085, CZ, .03, .074, .04, BRICK, bev=.0015)
    for k in range(5):
        b.box(CX, .1 + k * .0115, CZ, .0308, .0016, .0408, STUC, bev=0)
    b.box(CX, .159, CZ, .038, .007, .048, STUC, bev=.0015)
    b.lathe(CX, .165, CZ, [(.0125, 0), (.0135, .004), (.0115, .008), (.0105, .026), (.0125, .029), (.0125, .033), (.009, .034), (.009, .02), (0, .02)], T3, n=14)
    w = g.part("cowl", (CX, .199, CZ), dict(kind="spin", axis="y", idle=.5, fire=5))
    w.rod((0, -.012, 0), (0, .014, 0), .0022, COPB, 6)
    for i in range(6):
        a = i * PI / 3
        pts = [((.0125 + .003 * sin(h * PI)) * cos(a + h * .9), .022 * h, (.0125 + .003 * sin(h * PI)) * sin(a + h * .9)) for h in (0, .5, 1)]
        strap(w, pts, .0085, .002, COPB, side=(-sin(a), 0, cos(a)), k=6)
    w.lathe(0, .02, 0, [(.0165, 0), (.0165, .003), (.009, .011), (.0025, .014), (.0025, .019), (0, .021)], VERD, n=14)
    # the barrel: a tar pipe, warm copper
    lz(b, .195, [(.034, 0), (.0365, .004), (.0365, .013), (.031, .018), (.022, .024), (.02, .03), (.02, .15), (.0, .15)], COPB, y=BY, n=18)
    lz(b, .245, [(.02, 0), (.0235, .002), (.0235, .008), (.02, .01)], VERD, y=BY, n=18)
    b.cyl(0, BY, .344, .0135, .003, HOLE, n=14, axis="z")
    # the brush round it: ferrule, bristles, tar
    q = g.part("brush", (0, BY, .285), dict(kind="slide", by=[0, 0, -.026], back=.12))
    lz(q, 0, [(.021, 0), (.028, 0), (.034, .006), (.0355, .014), (.0355, .034), (.033, .038)], VERD, n=20)
    for z in (.013, .029):
        q.torus(0, 0, z, .0355, .003, COPB, n=18, k=3, axis="z")
    n = 34
    for r0, r1, r2, z1, ph in ((.031, .038, .05, .099, 0), (.022, .027, .036, .108, 1)):
        rows = []
        for z, R, d in ((.03, r0, .0012), (.066, r1, .002), (z1 - .014, r2 - .002, .003)):
            rows.append([((R + d * (-1) ** i) * cos(2 * PI * i / n), (R + d * (-1) ** i) * sin(2 * PI * i / n), z) for i in range(n)])
        tip = []
        for i in range(n):
            a, R = 2 * PI * i / n, r2 + .001 * (-1) ** i
            tip.append((R * cos(a), R * sin(a), z1 + (.005 if (i + ph) % 2 else -.003) + .0035 * sin(i * 2.3 + ph)))
        inn = [((r2 - .013) * cos(2 * PI * i / n), (r2 - .013) * sin(2 * PI * i / n), z1 - .016) for i in range(n)]
        grid(q, rows, BRIS, loop=True, soft=25)
        grid(q, [rows[-1], tip, inn], TAR, loop=True, soft=25)
        q.lathe(0, 0, 0, [(r2 - .0125, z1 - .0165), (.0205, z1 - .034)], TAR, n=12, axis="z")
    for a, l in ((-1.75, .03), (-1.2, .02), (-2.4, .016)):
        x, y = .045 * cos(a), .045 * sin(a)
        q.tube([(x, y, .098), (x * 1.03, y - l * .5, .099), (x, y - l, .097)], .0045, TAR, n=5, r2=.003)
        q.ball(x, y - l, .097, .0055, TAR, sub=1, s=(1, 1.4, 1))
    # nails held between two lips of leather along the left side
    N = g.part("nails", (.0545, .002, .02), dict(kind="drop", by=[.08, -.09, 0]))
    strap(N, [(0, 0, -.083), (.002, .001, -.03), (.002, .002, .04), (-.002, .004, .095)], .006, .023, HIDE, side=X, k=8)
    for z in [-.074 + .0205 * k for k in range(9)]:
        x = .0055 - .004 * abs(z) / .09
        N.cyl(x, -.036, z, 0, .02, STEEL, n=5, r2=.003, cap=False)
        N.cyl(x, -.016, z, .003, .031, STEEL, n=5, cap=False)
        N.lathe(x, .0145, z, [(.003, 0), (.0078, .001), (.0072, .0036), (0, .0055)], COPB, n=8)
        strap(N, [(x + .0008, -.0095, z - .0075), (x + .0042, -.004, z - .003), (x + .0042, .004, z + .003), (x + .0008, .0095, z + .0075)], .0022, .0024, STUC, side=X, k=4)
    # a slater's hammer in a loop on the right
    b.rod((-.03, .0, -.04), (-.062, .0, -.04), .0045, COPB, 8)
    ring(b, (-.062, -.008, -.04), (1, 0, .0), .0085, .0028, HIDE, n=12, k=4)
    h = g.part("hammer", (-.064, .0, -.04), dict(kind="lag", axis="x", angle=.3))
    h.lathe(0, -.1, 0, [(0, 0), (.0065, .001), (.0075, .012), (.0055, .04), (.005, .095)], ASH, n=8)
    h.prism([(-.036, .001), (-.03, -.002), (-.008, -.0015), (.01, -.0055), (.024, -.0055), (.024, .0075), (.01, .0075), (-.008, .0065), (-.026, .0055)], .012, STEEL_D, x=0, y=-.004, axis="x", bev=.0015)


# ================================================================ Road Crew
ROAD = M("40434b", .8, 0, vary=.34, scale=42, wear=.15, edge="6e727c")
ROAD_D = M("23252b", .75, 0, vary=.3, scale=42, wear=.1, edge="50545e")
LINE = M("fbf7ea", .55, 0, vary=.06, wear=0)
ORNG = M("f27a1a", .32, .1, edge="ffc27a", vary=.05)
ORNG_D = M("b04e10", .4, .1, edge="f0904a")
SILV = M("ccd5da", .28, .5, edge="ffffff")
SPADE = M("7c8b98", .34, .5, edge="d6e2ea")
SHFT = M("e3bd82", .5, 0, vary=.18, scale=9, streak=.25, edge="fbe2b4")
CANVS = M("e9dfc4", .85, 0, vary=.1, scale=20, edge="fffaf0")
STOPR = M("d4261c", .35, 0, edge="ff8a78")
GOGRN = M("1f8f4e", .35, 0, edge="86e0a4")


@fused("repeater+tarpot", muzzle=[0, .006, .68], R=dict(p=[0, .0, -.065]), L=dict(p=[0, -.026, .215]), sight=[0, .168, .02], butt=[0, -.045, -.375], mag=[.07, .07, .1], off=[.16, .02, .06], act=[.02, -.03, .05],
       junk=[[0, .024, -.005], [-.03, .04, .3], [0, .03, .585]], flash=dict(kind="star", col="#ffc070", size=.42),
       fx=[dict(kind="steam", at=[0, .07, .5], when="always", col="#b8b4b0", n=2), dict(kind="drip", at=[0, .03, .5], when="always", col="#1a171f", n=3), dict(kind="drip", at=[0, .03, .52], when="fire", col="#1a171f", n=7)])
def road_crew(g):
    b = g.body
    RZ, RY, RR, W = .1, .078, .072, .04
    T0, T1, FZ = RY + RR - .058, .034, .468  # the upper run, the lower run, the roller in front
    top, low = .1, .038
    FR = (top - low) / 2
    # the shovel: ash shaft, steel socket, a D to put the shoulder in
    A, B = Vector((0, -.043, -.315)), Vector((0, .02, .04))
    loft(b, [(*A, .0155, .0155), (*(A.lerp(B, .35)), .0165, .0168), (0, .0, -.06, .0175, .019), (*B, .0175, .02)], SHFT, n=14, p=2, step=3)
    def dee(t):
        loft(t, [(*(A + Vector((0, .003, .022))), .0175, .0175), (*A, .0185, .0195), (0, -.0475, -.337, .016, .026), (0, -.051, -.352, .012, .024)], SPADE, n=12, p=2.2)
        for k in (-1, 1):
            strap(t, curve([(0, -.047, -.335), (0, -.05 + k * .03, -.35), (0, -.052 + k * .052, -.378), (0, -.0535 + k * .0565, -.41), (0, -.0545 + k * .0565, -.424)], 4), .022, .011, SPADE)
    cast(b, SPADE, dee, voxel=.004, tris=760)
    loft(b, [(0, -.107, -.414, .0125, .0125), (0, -.09, -.415, .0155, .0155), (0, -.054, -.417, .0175, .0175), (0, -.018, -.415, .0155, .0155), (0, -.001, -.414, .0125, .0125)], ORNG, n=12, p=2, step=2)
    for k in (-1, 1):
        b.lathe(0, -.054 + k * .064 - .004, -.414, [(0, 0), (.0085, .001), (.0085, .007), (0, .008)], SILV, n=10)
        screw(b, (.0175, -.044, -.313 + k * .009), (1, 0, 0), .0045, SILV)
    # the frame that carries the rolls: two cheeks and a socket, one orange casting
    def frame(t):
        loft(t, [(0, .008, -.025, .021, .025), (0, .016, .0, .025, .031), (0, .024, .03, .028, .034), (0, .02, .07, .024, .024)], ORNG)
        for s in (-1, 1):
            x = s * .052
            t.prism(line([(-.0, .012), (.03, -.004), (.09, -.018), (.16, -.022), (.2, .0), (.2, .06), (.16, .066), (.142, .09), (.1, .106), (.058, .092), (.03, .055), (.005, .04), (-.0, .012)], 3)[:-1], .013, ORNG, x=x, axis="x", bev=0)
            loft(t, [(s * .02, .018, -.004, .012, .022), (s * .04, .019, .012, .012, .02), (s * .05, .02, .03, .009, .02)], ORNG)
        t.box(0, -.022, .168, .1, .03, .05, ORNG, bev=.004)
    cast(b, ORNG, frame, voxel=.0042, tris=1300)
    for s in (-1, 1):
        boss(b, s * .0585, RY, RZ, [(.017, 0), (.017, .004), (.012, .008), (.0, .008)], SILV, s=s, n=16)
        for z, y in ((.028, .02), (.178, .0), (.182, .044)):
            screw(b, (s * .0585, y, z), (s, 0, 0), .006, SILV)
        # long side rails with round holes, the rollers turn between them
        def rail(t):
            t.prism([(.15, .046), (.47, .052), (.488, .06), (.493, .07), (.488, .08), (.47, .088), (.15, .096)], .008, ORNG, x=s * .0475, axis="x", bev=0)
        def holes(t):
            for z in (.235, .29, .345, .4):
                t.cyl(s * .0475 - .01, .07, z, .0135, .02, ORNG, n=12, axis="x")
        cut(b, ORNG, rail, holes, bev=.0012)
        boss(b, s * .0515, .069, .468, [(.0125, 0), (.0125, .003), (.007, .006), (0, .006)], SILV, s=s, n=12)
    # rollers in the holes
    for i, z in enumerate((.235, .29, .345, .4)):
        b.cyl(-.044, .07, z, .0105, .088, SILV, n=8, axis="x")
    # the road: out of the roll, along the top, over the roller in front, back below
    cx = lambda z, y, w=W: [(w, y, z), (-w, y, z)]
    path = [(.115, .147), (.145, .128), (.175, .112), (.21, .1035), (.26, .1015), (.36, .1015), (.468, .1015)]
    arc = [(.468 + .0325 * sin(a), .069 + .0325 * cos(a)) for a in [PI * k / 8 for k in range(1, 9)]]
    back = [(.36, .0365), (.21, .0365), (.17, .03)]
    P = path + arc + back
    n = []
    for i, (z, y) in enumerate(P):
        a, c = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        d = Vector((c[0] - a[0], c[1] - a[1])).normalized()
        n.append(Vector((-d.y, d.x)))
    th = .0095
    ring_ = lambda i, w, h: [(w, P[i][1] + n[i].y * h, P[i][0] + n[i].x * h), (-w, P[i][1] + n[i].y * h, P[i][0] + n[i].x * h)]
    rows = [[ring_(i, W, 0)[0], ring_(i, W, 0)[1], ring_(i, W, -th)[1], ring_(i, W, -th)[0]] for i in range(len(P))]
    grid(b, rows, ROAD, loop=True, soft=35)
    for s in (-1, 1):  # a white line along either edge
        L = [[(s * x, P[i][1] + n[i].y * .0009, P[i][0] + n[i].x * .0009) for x in ((.0365, .032) if s > 0 else (.032, .0365))] for i in range(len(P) - 3)]
        grid(b, L, LINE, soft=60)
    pt = .058
    d = g.part("dashes", (0, 0, 0), dict(kind="slide", by=[0, 0, pt], back=.03))
    for k in range(4):
        d.box(0, .1012, .232 + k * pt, .0095, .0016, .034, LINE, bev=0)
    # raw tar where the road is still being made
    b.ball(0, .066, .497, .02, TAR, sub=2, s=(1.75, .8, .75), bump=.35)
    for x, l, r in ((-.028, .05, .0075), (-.009, .03, .006), (.012, .062, .008), (.03, .036, .0065)):
        b.tube([(x, .062, .505), (x, .062 - l * .5, .506), (x, .062 - l, .502)], r, TAR, n=5, r2=r * .55)
        b.ball(x, .06 - l, .502, r * 1.05, TAR, sub=1, s=(1, 1.35, 1))
    # the barrel below, with a canvas sleeve for the left hand
    lz(b, .15, [(.02, 0), (.02, .02), (.0155, .024), (.0145, .44), (.018, .444), (.02, .452), (.02, .468), (.0185, .474), (.0185, .5), (.0215, .506), (.0225, .518), (.0215, .53), (.012, .53)], SPADE, y=.006, n=16)
    b.cyl(0, .006, .666, .0125, .0155, HOLE, n=12, axis="z")
    loft(b, [(0, .002, .148, .021, .021), (0, .001, .16, .024, .0245), (0, .0, .215, .0255, .0265), (0, .001, .27, .024, .0245), (0, .002, .282, .0205, .021)], CANVS, n=16, p=2.1, step=3)
    for z in (.166, .262):
        lz(b, z - .0055, [(.0245, 0), (.0265, .001), (.0265, .01), (.0245, .011)], SILV, y=.001, n=16)
    lz(b, .206, [(.0258, 0), (.0275, .001), (.0275, .017), (.0258, .018)], ORNG, y=.0, n=16)
    for z in (.4,):
        strap(b, [(0, .006 - .018, z), (.016, .006 - .008, z), (.0195, .012, z), (.012, .034, z), (-.012, .034, z), (-.0195, .012, z), (-.016, .006 - .008, z), (0, .006 - .018, z)], .014, .004, SILV, side=Z, k=4)
    b.prism([(.6, .024), (.622, .024), (.617, .05), (.609, .054), (.604, .05)], .005, ORNG, axis="x", bev=.001)
    b.box(0, .02, .611, .016, .007, .03, SPADE, bev=.0015)
    # the big roll of road: it turns by a dash with every shot
    q = g.part("roll", (0, RY, RZ), dict(kind="step", axis="x", angle=2 * PI / 6, time=.14, also=dict(kind="drop", by=[.13, .02, .02])))
    N = 36
    q.lathe(-W, 0, 0, [(.03, 0), (RR, 0), (RR, 2 * W), (.03, 2 * W)], ROAD, n=N, axis="x", soft=35)
    for s in (-1, 1):
        x = s * (W + .0006)
        for k in range(4):  # the edges of the layers
            r0 = .034 + k * .0098
            R = [[(x, h * sin(2 * PI * i / 24), h * cos(2 * PI * i / 24)) for i in range(24)] for h in ((r0, r0 + .0036) if s < 0 else (r0 + .0036, r0))]
            grid(q, R, LINE.but(color="8d9098") if k % 2 else ROAD_D, loop=True)
        hoop(q, (0, 0), [(s * .0322, RR + .0011), (s * .0367, RR + .0011), (s * .0367, RR - .002), (s * .0322, RR - .002)], 0, 360, 24, LINE)
        boss(q, x - s * .001, 0, 0, [(.031, 0), (.031, .003), (.026, .006), (.018, .004), (.0, .004)], ORNG_D, s=s, n=18)
    for i in range(6):
        a = 60 * i
        hoop(q, (0, 0), [(-.0048, RR - .002), (-.0048, RR + .0014), (.0048, RR + .0014), (.0048, RR - .002)], a - 15, a + 15, 3, LINE)
    # a paddle for the traffic: it turns about with every shot
    st = g.part("paddle", (-.036, .112, .036), dict(kind="step", axis="y", angle=PI, time=.16))
    b.lathe(-.036, .07, .036, [(.0085, 0), (.0085, .03), (.0065, .034), (.0065, .042)], SILV, n=10)
    st.rod((0, -.01, 0), (0, .05, 0), .0036, SHFT, 7)
    with st.at(0, .083, 0, ry=-.5):
        for k, mt in ((1, STOPR), (-1, GOGRN)):
            st.cyl(0, 0, 0 if k > 0 else -.0035, .038, .0035, mt, n=20, axis="z")
            with st.at(0, 0, k * .0036, ry=0 if k > 0 else PI):
                st.lathe(0, 0, 0, [(.0365, 0), (.0365, .0007), (.0325, .0007), (.0325, 0)], LINE, n=20, axis="z")
                if k > 0:
                    st.box(0, -.007, .0003, .046, .014, .0012, LINE, bev=0)
                else:
                    st.prism([(-.006, -.02), (.006, -.02), (.006, .0), (.018, .0), (0, .021), (-.018, .0), (-.006, .0)], .0014, LINE, z=.0004, axis="z", bev=0)
    # rear sight on the cheeks
    b.box(0, .036, .0, .012, .012, .016, SILV, bev=.002)
    # lever and trigger
    v = g.part("lever", (0, -.012, .07), dict(kind="swing", axis="x", angle=-.5, time=.16))
    side_loft(v, line([(.012, .006), (.014, -.022), (.0, -.05), (-.03, -.062), (-.052, -.05), (-.055, -.034), (-.072, -.03), (-.1, -.052), (-.13, -.066), (-.152, -.056), (-.15, -.036)], 3), oval(.0068, .0042, 8), SILV)
    side_loft(b, line([(.04, .0), (.036, -.014), (.038, -.028), (.046, -.038)], 3), oval(.0046, .0038, 6), ORNG_D)


# ================================================================ Oil Can
CUP = M("d9793f", .26, .5, edge="ffcfa4", vary=.09, scale=7)
CUP_D = M("a04f26", .34, .5, edge="e8a070", vary=.09)
JAP = M("22252e", .24, .15, edge="6f7a92", vary=.03)
GLT = M("e9b851", .3, .5, edge="fff0b8")
REDE = M("c9291f", .25, .1, edge="ff8a74", vary=.04)
MILKY = M("f6ecd2", .35, 0, edge="ffffff", vary=.04)
NEED = M("dfe6ea", .18, .55, edge="ffffff")
DROP = M("5a3410", .08, .1, edge="e0a040", vary=.04, wear=0)


def gear(m, R, n, t, mat, x=0., spokes=5, hub=None, bite=.13, cut_=True):
    """A spur gear with its axle across: square teeth, curved spokes"""
    o = []
    for i in range(n):
        for da, k in ((.0, 1 - bite), (.2, 1), (.52, 1), (.72, 1 - bite)):
            a = 2 * PI * (i + da) / n
            o.append((R * k * cos(a), R * k * sin(a)))
    r1 = R * (1 - bite) * .78
    N = len(o)
    vs = [(x + s * t / 2, y, z) for s in (1, -1) for z, y in o] + [(x + s * t / 2, r1 * sin(2 * PI * i / N), r1 * cos(2 * PI * i / N)) for s in (1, -1) for i in range(N)]
    fs = []
    for i in range(N):
        j = (i + 1) % N
        fs += [(i, j, N + j, N + i), (2 * N + i, 3 * N + i, 3 * N + j, 2 * N + j), (i, 2 * N + i, 2 * N + j, j), (N + i, N + j, 3 * N + j, 3 * N + i)]
    solid(m, vs, fs, mat, 25)
    for i in range(spokes):
        a, c = 2 * PI * i / spokes, 2 * PI * (i + .16) / spokes
        m.tube([(x, 0, 0), (x, r1 * .55 * sin(a), r1 * .55 * cos(a)), (x, r1 * 1.05 * sin(c), r1 * 1.05 * cos(c))], t * .42, mat, n=4)
    m.lathe(x - t * .9, 0, 0, [(0, 0), (R * .2, 0), (R * .24, t * .3), (R * .24, t * 1.5), (R * .2, t * 1.8), (0, t * 1.8)], hub or mat, n=10, axis="x")


SPOUT = [(0, .222, -.03), (0, .256, -.022), (0, .286, .012), (0, .287, .07), (0, .26, .14), (0, .219, .22), (0, .176, .31), (0, .142, .4), (0, .122, .49), (0, .115, .585)]


@fused("tarpot+treadle", muzzle=[0, .114, .63], R=dict(p=[0, -.1, .0]), L=dict(p=[.03, -.052, .165]), mag=[.06, .15, .06], off=[.14, .1, .05], act=[.05, .2, -.02],
       junk=[[-.075, .03, .03], [.0, .012, .14], [-.05, .15, -.03]], line="#e0483a", flash=dict(kind="spit", col="#c8842a", size=.3),
       fx=[dict(kind="drip", at=[0, .105, .59], when="always", col="#4a2a10", n=3), dict(kind="drip", at=[0, .105, .6], when="fire", col="#4a2a10", n=6), dict(kind="drip", at=[0, -.045, -.05], when="always", col="#4a2a10", n=1), dict(kind="spark", at=[.055, -.01, .03], when="fire", col="#ffd890", n=2)])
def oil_can(g):
    b = g.body
    CZ = -.03
    # the can: a red foot, a copper drum and a long copper cone, rolled seams between
    b.lathe(0, .018, CZ, [(0, -.004), (.07, -.004), (.085, .0), (.0885, .006), (.0885, .012), (.085, .016)], REDE, n=28)
    b.lathe(0, .018, CZ, [(.085, .015), (.085, .054)], CUP, n=28)
    b.lathe(0, .018, CZ, [(.085, .053), (.089, .056), (.089, .063), (.084, .067)], REDE, n=28)
    b.lathe(0, .018, CZ, [(.083, .066), (.074, .082), (.058, .108), (.0425, .138), (.03, .168), (.0225, .19), (.021, .197)], CUP, n=28)
    b.lathe(0, .018, CZ, [(.054, .1155), (.0565, .1175), (.0545, .1215), (.0515, .1205)], CUP_D, n=24)
    b.lathe(0, .212, CZ, [(.02, 0), (.026, .002), (.026, .007), (.0215, .009)], GLT, n=20)
    b.cyl(0, .219, CZ, .0225, .012, GLT, n=6, bev=.0015)
    # a label in enamel: a white field with a drop on it, right and left
    for s in (-1, 1):
        ps = lambda R, y: [(s * R * cos(a), y, CZ + R * sin(a)) for a in [-.62 + 1.24 * i / 8 for i in range(9)]]
        for R, y0, y1, mt in ((.0862, .036, .07, GLT), (.0868, .0385, .0675, MILKY)):
            grid(b, [ps(R, y0), ps(R, y1)] if s < 0 else [ps(R, y1), ps(R, y0)], mt, soft=80)
        o = [(0, .0125), (.0045, .003), (.0068, -.004), (.0052, -.0095), (0, -.012), (-.0052, -.0095), (-.0068, -.004), (-.0045, .003)]
        with b.at(s * .0868, .053, CZ):
            b.prism(o, .0016, REDE, axis="x", bev=0)
            for k in (-1, 1):
                b.box(0, -.0015, k * .021, .0016, .0032, .014, JAP, bev=0)
                b.box(0, -.0085, k * .019, .0016, .0024, .01, JAP, bev=0)
    # the spout: long, thin, bent over like the arm of a sewing machine
    SP = curve(SPOUT, 3)
    b.tube(SP, .0178, CUP, n=11, r2=.0072)
    at = lambda i: Vector(SP[i])
    for i, R in ((10, .0165), (16, .0145), (21, .012)):
        d = (at(i + 1) - at(i - 1)).normalized()
        with aim(b, at(i) - d * .005, at(i) + d):
            b.lathe(0, 0, 0, [(R * .8, 0), (R, .002), (R, .009), (R * .8, .011)], REDE, n=14)
        ring(b, at(i) + Vector((0, R + .0045, 0)), d, .005, .0019, GLT, n=9, k=3)
    lz(b, .568, [(.0075, 0), (.0115, .002), (.0125, .008), (.0105, .016), (.0085, .027), (.0065, .033), (.0035, .033)], GLT, y=.1155, n=14)
    # a stay between the cone and the spout, with a curl in it
    strap(b, curve([(0, .108, .035), (0, .125, .075), (0, .16, .115), (0, .197, .155), (0, .2265, .192)], 3), .009, .007, JAP, side=X, k=6)
    b.tube([(0, .1515 + (.004 + .0165 * t) * sin(5.2 * t - 2.6), .131 + (.004 + .0165 * t) * cos(5.2 * t - 2.6)) for t in [i / 13 for i in range(14)]], .0036, GLT, n=5)
    # handle behind, for a finger or two
    strap(b, curve([(0, .165, CZ - .036), (0, .178, CZ - .07), (0, .155, CZ - .112), (0, .1, CZ - .124), (0, .05, CZ - .112), (0, .034, CZ - .084)], 4), .017, .0085, JAP, side=X, k=6)
    strap(b, curve([(0, .1815, CZ - .068), (0, .161, CZ - .1125), (0, .1, CZ - .1295), (0, .055, CZ - .119)], 5), .005, .003, GLT, side=X, k=4)
    # the works under it: a japanned bed with an open side
    def bed(t):
        t.lathe(0, -.002, CZ, [(0, 0), (.062, 0), (.072, .006), (.074, .02), (0, .02)], JAP, n=24)
        loft(t, [(0, -.018, -.085, .02, .016), (0, -.02, -.05, .026, .026), (0, -.022, .0, .027, .028), (0, -.02, .06, .024, .024), (.004, -.02, .11, .027, .02), (.008, -.021, .16, .032, .0185), (.006, -.018, .21, .027, .0165), (0, -.01, .24, .015, .013)], JAP, n=16)
        loft(t, [(0, -.03, -.002, .02, .034), (0, -.055, -.004, .0175, .026), (0, -.07, -.007, .0165, .022)], JAP)
    cast(b, JAP, bed, voxel=.0042, tris=1000)
    # gilt lines on the bed
    for s in (-1, 1):
        b.tube(curve([(s * .0245 + .003, -.012, .085), (s * .0285 + .005, -.012, .12), (s * .032 + .008, -.0125, .16), (s * .0275 + .006, -.011, .205), (s * .015, -.006, .236)], 3), .0017, GLT, n=4)
    # a foot plate of openwork iron below, warm to the palm: the pedal of the machine
    for k in range(6):
        z = .108 + k * .022
        w = .034 - .0012 * abs(k - 2.5) ** 2
        strap(b, curve([(.008 - w, -.026, z), (.008 - w * .7, -.039, z), (.008, -.0425, z), (.008 + w * .7, -.039, z), (.008 + w, -.026, z)], 1), .0105, .005, REDE, side=Z, k=6)
    # grip: an old glass-hard wooden spool, tall, wound with red thread
    with aim(b, (0, -.064, -.0055), (0, -.16, -.0265)):
        with b.at(s=(.88, 1, 1.12)):
            b.lathe(0, 0, 0, [(.0185, 0), (.0235, .002), (.0235, .008), (.019, .0125)], SHFT, n=18)
            pr = [(.019, .012)]
            for k in range(8):
                pr += [(.0207, .0155 + k * .0087), (.0186, .02 + k * .0087)]
            b.lathe(0, 0, 0, pr, REDE.but(rough=.6), n=12, soft=60)
            b.lathe(0, 0, 0, [(.019, .083), (.0245, .088), (.0245, .096), (.0225, .0985), (.008, .0985), (.0, .097)], SHFT, n=18)
            b.lathe(0, .097, 0, [(.0145, 0), (.0145, .0022), (0, .0024)], MILKY, n=14)
    trigger(b, z=.042, y=-.038, mat=GLT, guard=JAP, z1=.098, low=-.094)
    # the gears turn each other in the open
    y0, x0 = -.016, .043
    RA, RB, RC = .042, .0245, .0315
    za, zb = -.055, -.055 + RA * .935 + RB * .94
    zc = zb + RB * .94 + RC * .935
    for z, y, L in ((za, y0, 1), (zb, y0, 1), (zc, y0 + .004, 1)):
        b.rod((.015, y, z), (x0 + .012, y, z), .0055, NICKEL, 8)
    for n, z, y, R, T, sg, mt, ph in (("gear_a", za, y0, RA, 17, 1, GLT, 0), ("gear_b", zb, y0, RB, 10, -1, NICKEL, .5), ("gear_c", zc, y0 + .004, RC, 13, 1, CUP, 0)):
        w = g.part(n, (x0, y, z), dict(kind="spin", axis="x" if sg > 0 else "-x", idle=.25 * RA / R, fire=2.2 * RA / R))
        with w.at(rx=-ph * 2 * PI / T):
            gear(w, R, T, .0095, mt, spokes=5 if R > .03 else 3, hub=REDE)
    # a spool of red thread on the bed, the thread up through the eyes to the tip
    b.cyl(0, -.006, .165, .0042, .06, NICKEL, n=8)
    b.ball(0, .056, .165, .0062, GLT, sub=1)
    q = g.part("spool", (0, .004, .165), dict(kind="spin", axis="y", idle=.1, fire=3.))
    q.lathe(0, 0, 0, [(.0, 0), (.0215, 0), (.0225, .003), (.0215, .006), (.0125, .0095)], SHFT, n=16)
    q.lathe(0, 0, 0, [(.013, .009), (.0195, .011), (.0205, .0225), (.0195, .034), (.013, .036)], REDE.but(rough=.65), n=16)
    q.lathe(0, 0, 0, [(.0125, .0355), (.0215, .039), (.0225, .042), (.0215, .045), (.0, .045)], SHFT, n=16)
    for k in range(4):
        a = k * PI / 2
        q.box(.013 * cos(a), .0447, .013 * sin(a), .0045, .0008, .0045, INK, bev=0)
    TH = [Vector((.0195, .026, .165)), at(16) + Vector((0, .019, 0)), at(21) + Vector((0, .0165, 0)), Vector((0, .1295, .565)), Vector((0, .1265, .585))]
    b.tube(TH, .0013, REDE, n=4)
    # the needle in the tip of the spout
    n = g.part("needle", (0, .1155, .59), dict(kind="slide", by=[0, 0, .05], back=.1))
    lz(n, 0, [(.0034, -.045), (.0034, .012), (.0026, .016), (.0022, .038), (.0, .05)], NEED, n=8)
    n.box(0, -.0024, .024, .0012, .0048, .008, HOLE, bev=0)
    # what hangs from the spout, and what has run down the can
    d = g.part("drop", (0, .107, .592), dict(kind="beat", size=.3))
    d.lathe(0, -.026, 0, [(0, 0), (.006, .002), (.0082, .0075), (.0065, .014), (.0028, .021), (.0018, .028)], DROP, n=10)
    for a, l in ((.5, .035), (2.3, .05), (3.9, .028), (5.2, .042)):
        c, k = cos(a), sin(a)
        b.tube([(.0225 * c, .207, CZ + .0225 * k), (.033 * c, .182, CZ + .033 * k), (.0425 * c, .16, CZ + .0425 * k)][: 3 if l > .03 else 2], .0042, DROP, n=5, r2=.0028)
        e = (.0425, .158) if l > .03 else (.033, .181)
        b.ball(e[0] * c, e[1], CZ + e[0] * k, .0052, DROP, sub=1, s=(1, 1.35, 1))
    # filler cap on the shoulder, on a hinge
    f0 = Vector((.047, .148, CZ + .046))
    nn = Vector((.55, .62, .55)).normalized()
    with aim(b, f0 - nn * .014, f0 + nn):
        b.lathe(0, 0, 0, [(.016, -.004), (.016, .012), (.018, .0135), (.018, .0155), (.012, .0155), (.012, .006), (0, .006)], CUP_D, n=16)
    c = g.part("cap", tuple(f0 + Vector((-.012, .012, -.012))), dict(kind="open", axis="y", angle=1.5, when="reload"))
    with aim(c, Vector((.0125, -.0105, .0125)), Vector((.0125, -.0105, .0125)) + nn):
        c.lathe(0, 0, 0, [(0, 0), (.019, 0), (.02, .002), (.02, .0055), (.0175, .008), (.006, .0095), (.006, .0125), (.008, .0145), (.007, .018), (0, .0195)], REDE, n=16)

    # in the street: the same can, small, on three wheels
    t = g.loose("x_treadle")
    t.lathe(0, .62, 0, [(0, 0), (.15, .005), (.2, .02), (.235, .06), (.25, .065), (.25, .08), (.225, .08), (.19, .045), (0, .04)], REDE, n=16)
    t.lathe(0, .655, 0, [(.185, 0), (.12, .012), (0, .014)], DROP, n=12)
    t.lathe(0, .65, 0, [(.1, 0), (.1, .1), (.08, .12), (.07, .135), (0, .135)], JAP, n=14)
    for i in range(3):
        a = PI / 2 + i * 2 * PI / 3
        c, k = cos(a), sin(a)
        pts = curve([(c * .13, .64, k * .13), (c * .2, .5, k * .2), (c * .12, .33, k * .12), (c * .2, .18, k * .2), (c * .3, .13, k * .3)], 2)
        strap(t, pts, .05, .03, JAP, side=(-k, 0, c), k=5)
        with t.at(c * .31, .12, k * .31, ry=-a + PI / 2):
            t.torus(0, 0, 0, .1, .02, REDE, n=12, k=3, axis="x")
            for q in range(4):
                e = q * PI / 4
                t.beam((0, -.095 * sin(e), -.095 * cos(e)), (0, .095 * sin(e), .095 * cos(e)), .014, .014, GLT, bev=0)
            t.cyl(-.035, 0, 0, .022, .07, GLT, n=7, axis="x")
    t.torus(0, .33, 0, .125, .014, GLT, n=14, k=4)
    t.lathe(0, .3, 0, [(0, 0), (.05, .01), (.06, .05), (.035, .09), (.02, .12), (.02, .33)], CUP, n=10)
    h = g.loose("x_tread_head")
    h.lathe(0, .0, 0, [(0, 0), (.14, 0), (.152, .012), (.152, .03), (.146, .036)], REDE, n=20)
    h.lathe(0, .0, 0, [(.146, .034), (.146, .1)], CUP, n=20)
    h.lathe(0, .0, 0, [(.146, .098), (.153, .105), (.153, .118), (.143, .126)], REDE, n=20)
    h.lathe(0, .0, 0, [(.143, .125), (.12, .165), (.085, .235), (.055, .31), (.038, .38), (.036, .4)], CUP, n=20)
    h.lathe(0, .395, 0, [(.036, 0), (.046, .004), (.046, .022), (.032, .03)], GLT, n=8)
    P = curve([(0, .41, 0), (0, .48, .01), (0, .525, .06), (0, .515, .13), (0, .45, .195), (0, .36, .23), (0, .27, .243)], 3)
    h.tube(P, .032, CUP, n=9, r2=.018)
    h.lathe(0, .235, .243, [(.017, 0), (.026, .006), (.026, .026), (.018, .036)], GLT, n=10)
    strap(h, curve([(0, .19, .115), (0, .25, .17), (0, .34, .2), (0, .375, .218)], 3), .016, .012, JAP, side=X, k=5)
    strap(h, curve([(0, .33, -.045), (0, .37, -.13), (0, .31, -.235), (0, .2, -.245), (0, .09, -.2), (0, .07, -.14)], 3), .034, .018, JAP, side=X, k=6)
    lz(h, -.33, [(0, 0), (.018, 0), (.018, .07), (.03, .075), (.03, .11), (0, .11)], NICKEL, y=.285, n=9)
    for s in (-1, 1):
        o = [(0, .026), (.012, .004), (.014, -.01), (.008, -.022), (-.008, -.022), (-.014, -.01), (-.012, .004)]
        h.lathe(s * .1455, .067, 0, [(0, .0), (.031, .0), (.029, .004), (0, .004)] if s > 0 else [(0, -.004), (.029, -.004), (.031, 0), (0, 0)], MILKY, n=12, axis="x")
        h.prism(o, .004, REDE, x=s * .151, y=.067, axis="x", bev=0)
    w = g.loose("x_tread_wheel")
    with w.at(ry=PI / 2):
        gear(w, .125, 16, .026, GLT, spokes=5, hub=REDE)
    e = g.loose("x_tread_needle")
    e.lathe(0, -.12, 0, [(0, 0), (.004, .03), (.007, .06), (.0085, .13), (.0085, .2), (0, .2)], NEED, n=7)
    e.lathe(0, -.075, 0, [(0, -.03), (.013, -.022), (.018, -.008), (.013, .008), (.008, .024)], DROP, n=8)
    r = g.loose("x_tar")
    r.ball(0, 0, 0, .15, DROP, sub=2, bump=.3, bs=1.6, s=(1, .9, 1.15))
    r.ball(.04, .03, -.18, .065, DROP, sub=1, bump=.3)
    r.ball(-.03, .0, -.28, .034, DROP, sub=1)
