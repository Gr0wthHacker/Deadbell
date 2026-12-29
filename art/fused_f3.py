"""Fused guns of the parlor and the bowling hall: an upholstered footstool, a telephone switchboard, a street hydrant, a bowling lane and a pair of bowling shoes."""
from itertools import cycle

from fuse_lib import *


def lerp(a, b, t):
    return a + (b - a) * t


def dash(m, pts, r, mat, n=6, ends=True):
    """A cord with round ends"""
    m.tube(pts, r, mat, n=n)
    if ends:
        m.ball(*pts[0], r * 1.02, mat, sub=1)
        m.ball(*pts[-1], r * 1.02, mat, sub=1)


def turned(m, a, b, prof, mat, n=16, bands=()):
    """Turned on a lathe from a to b. prof: [(radius, share of the way)...]; bands: [(from, to, how much prouder, surface)...], rings that lie on it"""
    with aim(m, a, b) as L:
        P = [(r, t * L) for r, t in prof]
        m.lathe(0, 0, 0, P, mat, n=n)
        def rad(t):
            for (r0, t0), (r1, t1) in zip(prof, prof[1:]):
                if t0 <= t <= t1:
                    return lerp(r0, r1, (t - t0) / max(1e-6, t1 - t0))
            return prof[-1][0]
        for t0, t1, o, mt in bands:
            r = max(rad(t0), rad(t1), rad((t0 + t1) / 2)) + o
            h = (t1 - t0) * L
            m.lathe(0, t0 * L, 0, [(r - o - .002, 0), (r - .0004, h * .16), (r - .0004, h * .84), (r - o - .002, h)], mt, n=n)


# ================================================================ Upholsterer: a tufted footstool that stands on its grips, its springs fed out as wire, a mallet for a hammer
VELVET = Mat("c23a63", .62, 0, wear=0, dirt=0, vary=.1, scale=7, ao=1.25)
VELVET_B = M("8e2145", .5, 0, edge="f08aa8")
CELADON = M("9dbda6", .34, .02, edge="e4f4e2", vary=.04)
GOLD = M("d9a545", .32, .5, edge="fff0b8")
GOLD_B = M("e9bd62", .4, .25, edge="fff0b8", ao=.4)
GOLD_D = M("a97a2c", .4, .45, edge="e9c06a")
SPRING = M("eba06c", .34, .3, edge="ffd9b4")
FRINGE = M("e8bb58", .6, .12, edge="fff0c0", vary=.12, scale=60)
JUTE = M("e6d5ac", .8, 0, vary=.1, scale=40)
WEB = M("b98d4e", .8, 0, vary=.1, scale=40)
BLACKOUT = M("5a4634", .8, 0)
HIDE = M("f0e2c2", .5, 0, edge="fffaf0", vary=.08)


def tufted(m, R, y0, h, mat, N=20, cells=4, side=.03, puff=.011, buttons=None, br=.0062):
    """A round cushion, buttoned in diamonds, with pleats that run over its rim. R: how wide, y0: its lower edge, side: how high the rim is, h: how much the top rises"""
    def disc(u, v):
        return u * math.sqrt(max(0, 1 - v * v / 2)), v * math.sqrt(max(0, 1 - u * u / 2))
    c45 = math.sqrt(.5)
    def crease(t):
        return abs(sin(PI * t * cells / 2))
    def at(u, v):
        x, z = disc(u, v)
        r = min(1, math.hypot(x, z))
        q = (crease(u) * crease(v)) ** .55
        edge = (1 - r ** 6)
        y = y0 + side + h * (1 - r ** 2.6) + puff * q * (.35 + .65 * edge) - .003 * (1 - q)
        x, z = x * R, z * R
        return (x * c45 - z * c45, y, x * c45 + z * c45)
    vs, fs = [], []
    for i in range(N + 1):
        for j in range(N + 1):
            vs.append(at(-1 + 2 * i / N, -1 + 2 * j / N))
    for i in range(N):
        for j in range(N):
            a = i * (N + 1) + j
            fs.append((a, a + 1, a + N + 2, a + N + 1))
    rim = [(i, 0) for i in range(N)] + [(N, j) for j in range(N)] + [(i, N) for i in range(N, 0, -1)] + [(0, j) for j in range(N, 0, -1)]
    base = [i * (N + 1) + j for i, j in rim]
    for t, k in ((.3, .055), (.62, .06), (.88, .03), (1, -.02)):
        row = []
        for (i, j), b0 in zip(rim, [r_[0] * (N + 1) + r_[1] for r_ in rim]):
            p = Vector(vs[b0])
            u, v = -1 + 2 * i / N, -1 + 2 * j / N
            q = (crease(u) if abs(v) == 1 else crease(v)) ** .5
            d = Vector((p.x, 0, p.z)).normalized()
            row.append(len(vs))
            vs.append(tuple(d * R * (1 + k * (.35 + .8 * q)) + Vector((0, lerp(p.y, y0, t), 0))))
        n = len(rim)
        for a in range(n):
            fs.append((base[a], base[(a + 1) % n], row[(a + 1) % n], row[a]))
        base = row
    fs.append(tuple(base))
    solid(m, vs, fs, mat, 75)
    for i in range(1, cells):
        for j in range(1, cells):
            x, y, z = at(-1 + 2 * i / cells, -1 + 2 * j / cells)
            m.ball(x, y + .001, z, br, buttons or mat, sub=0, s=(1, .62, 1))


@fused("nailer+wiregun", muzzle=[0, .07, .335], sight=[0, .215, -.02], L=dict(p=[0, -.062, .14]), mag=[.02, .01, .235], off=[.06, -.12, .2], act=[.04, .1, -.09],
       junk=[[.1, .03, .07], [-.1, .03, .1], [0, .075, .215], [-.05, .02, -.02]],
       flash=dict(kind="spit", col="#ffe0b0", size=.34), line="#e0a070",
       fx=[dict(kind="spark", at=[0, .07, .33], when="fire", col="#ffd890", n=4), dict(kind="smoke", at=[0, .15, .07], when="fire", col="#f0d8d8", n=1)])
def upholsterer(g):
    b = g.body
    zc, R = .07, .098
    # the frame: a round rail in pale green with a gilded cove, and a floor under the springs
    with b.at(0, 0, zc):
        b.lathe(0, 0, 0, [(0, .012), (.05, .012), (.074, .016), (.088, .0215), (.0935, .024)], CELADON, n=20)
        b.lathe(0, 0, 0, [(.0915, .0235), (.099, .026), (.1005, .03), (.099, .034), (.0915, .036)], GOLD, n=20)
        b.lathe(0, 0, 0, [(.0925, .0355), (.096, .0385), (.0955, .043), (.0885, .0455), (.083, .043)], CELADON, n=24)
        # the webbing under the springs, over and under
        b.cyl(0, .0385, 0, .084, .003, BLACKOUT, n=20)
        for i, x in enumerate((-.058, -.029, 0, .029, .058)):
            q = math.sqrt(.083 ** 2 - x * x)
            b.box(x, .0412, 0, .022, .0012, 2 * q, JUTE, bev=0)
            b.box(0, .0418, x, 2 * q, .0012, .022, WEB, bev=0)
        for i in range(12):  # a string of gilded beads
            a = 2 * PI * (i + .5) / 12
            b.ball(.0965 * sin(a), .0405, .0965 * cos(a), .005, GOLD, sub=0)
    # the belly that takes both legs
    def belly(t):
        t.box(0, -.012, .065, .03, .03, .15, CELADON, bev=.008)
        t.rod((0, .016, -.03), (0, .02, -.088), .0125, CELADON, 12)
        t.rod((0, .02, 0), (0, -.012, -.005), .021, CELADON, 14)
        t.rod((0, .02, .14), (0, -.008, .14), .02, CELADON, 14)
    cast(b, CELADON, belly, voxel=.004, smooth=5, tris=260)
    # back leg: the grip, turned fat for a palm
    turned(b, (0, -.004, -.003), (0, -.134, -.037), [(.0185, 0), (.0165, .06), (.02, .1), (.0215, .24), (.0225, .42), (.0205, .62), (.0165, .8), (.0145, .86), (.0205, .9), (.0215, .95), (.017, .995), (0, 1)], CELADON, n=14,
           bands=((.055, .095, .0035, GOLD), (.82, .87, .003, GOLD)))
    with aim(b, (0, -.004, -.003), (0, -.134, -.037)) as L:  # flutes picked out in gold
        for i in range(6):
            a = 2 * PI * i / 6
            b.tube([(r * sin(a), t * L, r * cos(a)) for r, t in ((.0203, .15), (.0222, .3), (.0226, .44), (.018, .74))], .0012, GOLD, n=3)
    # front leg with a castor
    turned(b, (0, -.002, .14), (0, -.115, .143), [(.02, 0), (.0165, .07), (.0205, .14), (.0215, .3), (.0195, .48), (.0145, .7), (.0115, .82), (.0155, .87), (.0155, .93), (.01, .97), (0, 1)], CELADON, n=14,
           bands=((.07, .125, .0035, GOLD), (.8, .86, .0035, GOLD)))
    with aim(b, (0, -.002, .14), (0, -.115, .143)) as L:
        for i in range(6):
            a = 2 * PI * i / 6
            b.tube([(r * sin(a), t * L, r * cos(a)) for r, t in ((.0207, .18), (.0218, .3), (.0198, .48), (.0158, .66))], .0012, GOLD, n=3)
    b.lathe(0, -.121, .143, [(.004, 0), (.008, .004), (.0135, .012), (.0125, .02), (.012, .022)], GOLD, n=12)
    mirror(lambda s: strap(b, curve([(s * .006, -.115, .143), (s * .0095, -.124, .139), (s * .0095, -.138, .132)], 2), .009, .0028, GOLD, side=Z, k=6))
    w = g.part("castor", (0, -.138, .132), dict(kind="step", axis="x", angle=.8, time=.2))
    w.lathe(-.0055, 0, 0, [(0, 0), (.01, 0), (.013, .0015), (.013, .0095), (.01, .011), (0, .011)], HIDE, n=16, axis="x")
    w.cyl(-.0125, 0, 0, .0036, .025, GOLD, n=8, axis="x")
    trigger(b, .04, -.006, GOLD, GOLD_D, z1=.112, low=-.05)
    # six waisted springs of coppered wire
    for i in range(6):
        a = 2 * PI * (i + .5) / 6
        x, z = .07 * sin(a), zc + .07 * cos(a)
        T, S = 3, 7
        N = int(T * S)
        y0, y1 = .043, .12
        b.tube([(x + (.0215 - .008 * sin(PI * k / N)) * cos(2 * PI * k / S + a), y0 + (y1 - y0) * k / N, z + (.0215 - .008 * sin(PI * k / N)) * sin(2 * PI * k / S + a)) for k in range(N + 1)], .003, SPRING, n=3)
    # the barrel goes straight through between them
    b.lathe(0, .07, -.05, [(0, 0), (.0135, 0), (.015, .003), (.015, .012), (.0115, .015), (.0115, .22)], GOLD_B, n=14, axis="z")
    turned(b, (0, .07, .172), (0, .07, .318), [(.0155, 0), (.017, .05), (.0145, .1), (.0185, .2), (.0215, .33), (.0185, .47), (.0145, .6), (.0135, .66), (.0135, 1)], CELADON, n=14, bands=((.03, .1, .003, GOLD), (.56, .63, .0035, GOLD)))
    with b.at(0, .07, 0):
        helix(b, .0158, .003, .274, .309, 5, SPRING, per=9, n=3)
    b.lathe(0, .07, .306, [(.0135, 0), (.019, .003), (.0205, .009), (.0235, .022), (.0235, .026), (.019, .0275), (.0095, .02), (0, .019)], GOLD, n=18, axis="z")
    b.cyl(0, .07, .3255, .0092, .0015, HOLE, n=12, axis="z")
    # the cushion sits on the springs and sinks at every shot
    c = g.part("cushion", (0, .117, zc), dict(kind="slide", by=[0, -.013, 0], back=.3))
    c.cyl(0, -.003, 0, .094, .008, CELADON, n=24)
    tufted(c, .1, .004, .032, VELVET, buttons=GOLD, side=.034)
    c.tube([((.1035 + .0016 * (i % 2)) * sin(2 * PI * i / 36), .0055, (.1035 + .0016 * (i % 2)) * cos(2 * PI * i / 36)) for i in range(36)], .0044, GOLD, n=4, closed=True)
    # the fringe
    f = g.part("fringe", (0, .123, zc), dict(kind="lag", axis="x", angle=.07, also=dict(kind="slide", by=[0, -.013, 0], back=.3)))
    vs, fs, n = [], [], 50
    for i in range(n):
        a, o = 2 * PI * i / n, i % 2
        for r, y in ((.1035 + .001 * o, -.002), (.1035 + .0032 * o, -.007), (.1045 + .0042 * o, -.0185 - .003 * o)):
            vs.append((r * sin(a), y, r * cos(a)))
    for i in range(n):
        j = (i + 1) % n
        for k in (0, 1):
            fs.append((3 * i + k, 3 * i + k + 1, 3 * j + k + 1, 3 * j + k))
    f.faces(vs, fs, FRINGE, soft=20, double=True)
    # two tassels
    def tassel(name, x, z, ax):
        t = g.part(name, (x, .121, z), dict(kind="lag", axis=ax, angle=.4, also=dict(kind="slide", by=[0, -.013, 0], back=.3)))
        t.ball(0, 0, 0, .0062, GOLD, sub=1)
        t.cyl(0, -.022, 0, .0016, .02, GOLD, n=5)
        t.ball(0, -.026, 0, .0078, VELVET_B, sub=1)
        t.lathe(0, -.036, 0, [(.0068, 0), (.0078, .003), (.006, .006)], GOLD, n=10)
        vs, fs, n = [], [], 16
        for i in range(n):
            a = 2 * PI * i / n
            for r, y in ((.0064, -.035), (.0098 - .002 * (i % 2), -.05), (.0118 - .0025 * (i % 2), -.069)):
                vs.append((r * sin(a), y, r * cos(a)))
        for i in range(n):
            j = (i + 1) % n
            for k in (0, 1):
                fs.append((3 * i + k, 3 * i + k + 1, 3 * j + k + 1, 3 * j + k))
        fs.append(tuple(3 * i + 2 for i in range(n)))
        t.faces(vs, fs, FRINGE, soft=25)
    tassel("tassel_l", .108, zc, "x")
    tassel("tassel_r", -.108, zc, "x")
    # a roll of webbing studded with tacks feeds the barrel from below
    r = g.part("roll", (0, .018, .236), dict(kind="drop", by=[.02, -.12, .03]))
    P = [((.012 + .022 * k / 30) * cos(PI / 2 - 2 * PI * k / 12), (.012 + .022 * k / 30) * sin(PI / 2 - 2 * PI * k / 12)) for k in range(31)]
    strap(r, [(0, y, z) for z, y in P], .03, .0052, JUTE, side=X, k=4)
    for s in (-1, 1):
        r.lathe(s * .0165 - (.003 if s > 0 else 0), 0, 0, [(0, 0), (.012, 0), (.012, .003), (0, .003)], CELADON, n=14, axis="x")
        r.ball(s * .0185, 0, 0, .0055, GOLD, sub=1)
    for k in range(9):
        a = -PI * .95 + k * PI * 1.55 / 9
        for s in ((-1,) if k % 2 else (1,)):
            d = Vector((0, sin(a), cos(a)))
            r.ball(s * .0075, .0345 * d.y, .0345 * d.z, .0044, GOLD, sub=0)
    mirror(lambda s: strap(b, curve([(s * .0215, .018, .236), (s * .0215, .034, .234), (s * .016, .054, .226), (s * .008, .06, .222)], 2), .009, .003, GOLD, side=Z, k=6))
    # the mallet: rawhide, swings on a pin at the back and hits the barrel's heel
    h = g.part("mallet", (0, .024, -.084), dict(kind="swing", axis="x", angle=.86, time=.16))
    with h.at(rx=-.9):
        turned(h, (0, 0, 0), (0, .046, 0), [(.0058, 0), (.0066, .4), (.0052, 1)], CELADON, n=10)
        h.lathe(0, .052, -.036, [(0, 0), (.018, .0005), (.0205, .003), (.0225, .012), (.0235, .033), (.0225, .054), (.0205, .063), (.018, .0655), (0, .066)], HIDE, n=16, axis="z")
        for z in (-.0265, .0145):
            h.lathe(0, .052, z, [(.021, 0), (.025, .0012), (.025, .0078), (.021, .009)], GOLD, n=16, axis="z")
        h.lathe(0, .073, -.003, [(.005, 0), (.0065, .003), (.004, .006), (0, .0065)], GOLD, n=10)
    h.cyl(-.0165, 0, 0, .0062, .033, GOLD, n=12, axis="x", bev=.001)
    mirror(lambda s: plate(b, [(-.096, .012), (-.072, .012), (-.07, .02), (-.076, .032), (-.084, .035), (-.092, .032), (-.097, .022)], .0035, GOLD_D, x=s * .0105, bev=0))


# ================================================================ Party Line: a telephone switchboard, every caller plugged in along the barrel, the operator's headset for a stock
BAKE = M("7c2230", .26, .02, edge="d9808a", vary=.06)
BAKE_D = M("571622", .3, .02, edge="b5626c")
OAK = M("d59a4e", .42, 0, edge="ffdf9f", vary=.16, scale=12, streak=.3)
OAK_D = M("96602a", .55, 0, edge="e9b872", vary=.16, scale=12, streak=.3)
PLUGB = M("e3b150", .3, .5, edge="fff2bf")
PLUGN = M("a9b2b9", .32, .55, edge="ffffff")
IVORY = M("f2e8cf", .32, 0, edge="ffffff")
EBON = M("23232a", .3, .05, edge="7a7a88")
CORDS = [M(c, .7, 0, vary=.12, scale=90) for c in ("e2452f", "f4b62c", "1fa08e", "3f6fd8", "f3ead6", "ee7d9c")]
LAMPS = [Mat(c, .3, glow=.95, wear=0, dirt=0, vary=0) for c in ("ffd06a", "ff7a4a", "8df0b0", "fff2c8")]


def jackplug(m, a, d, mat, L=.05, r=.0085, n=8):
    """A plug whose nose goes into something at a, its handle runs along d. Returns where the cord leaves it"""
    a, d = Vector(a), Vector(d).normalized()
    with aim(m, a, a + d):
        m.lathe(0, 0, 0, [(r * .55, -.004), (r * .55, .008), (r * 1.05, .0085), (r * 1.05, .0135)], PLUGB, n=n)
        m.lathe(0, 0, 0, [(r * .95, .0125), (r, .018), (r * .92, L * .75), (r * .5, L)], mat, n=n)
    return a + d * L


@fused("repeater+wiregun", muzzle=[0, .036, .655], sight=[-.05, .11, .04], butt=[0, -.03, -.365], L=dict(p=[0, -.024, .235]), mag=[.045, .09, .1], off=[.12, -.02, .0], act=[.05, .03, .02],
       junk=[[.034, .02, .15], [-.034, .02, .15], [0, -.012, .37], [0, -.055, .12]],
       flash=dict(kind="star", col="#ffd27a", size=.5), line="#f0b040",
       fx=[dict(kind="spark", at=[0, .036, .65], when="fire", col="#ffe0a0", n=5), dict(kind="glow", at=[.03, .175, .09], when="fire", col="#ffd070", n=3), dict(kind="glow", at=[-.03, .175, .09], when="fire", col="#ffd070", n=3)])
def party_line(g):
    b = g.body
    z0, z1, y0, y1 = .0, .175, .008, .17
    # the board: an oak case with a gabled arch, bakelite faces let into it
    arch = [(lerp(z1, z0, t), y1 + .024 * sin(PI * t) ** .8) for t in [i / 10 for i in range(11)]]
    def case(t):
        t.prism([(z0, y0), (z1, y0)] + arch, .05, OAK, axis="x", bev=0)
    inner = [(z0 + .013, y0 + .032), (z1 - .013, y0 + .032)] + [(lerp(z1 - .013, z0 + .013, t), y1 - .014 + .021 * sin(PI * t) ** .8) for t in [i / 8 for i in range(9)]]
    def gone(t):
        for s in (-1, 1):
            t.prism(inner, .012, OAK, x=s * .0275, axis="x", bev=0)
    cut(b, OAK, case, gone, bev=.0022)
    mirror(lambda s: b.prism(inner, .003, BAKE, x=s * .0208, axis="x", bev=0))
    top = [(z1 + .009, y1 - .001)] + [(z, y + .003) for z, y in arch] + [(z0 - .009, y1 - .001)]
    strap(b, [(0, y, z) for z, y in top], .066, .009, OAK_D, side=X, k=8)
    b.box(0, y0 - .006, (z0 + z1) / 2, .062, .012, z1 - z0 + .014, OAK_D, bev=.003)
    b.lathe(0, y1 + .028, (z0 + z1) / 2, [(.009, 0), (.0095, .004), (.005, .007), (.0085, .012), (.0095, .018), (.006, .024), (0, .026)], PLUGB, n=12)
    # jacks in rows, a lamp over every column, ivory strips between
    cols = [.032, .069, .106, .143]
    rows = [.062, .088, .114]
    def face(s):
        for i, z in enumerate(cols):
            for j, y in enumerate(rows):
                with aim(b, (s * .0222, y, z), (s * .0232, y, z)):
                    b.lathe(0, 0, 0, [(.008, 0), (.0074, .0028), (0, .0028)], PLUGB, n=9)
                    b.lathe(0, 0, 0, [(.0046, .0031), (0, .0031)], HOLE, n=8)
            y = .146 + (.008 if i in (1, 2) else 0)
            with aim(b, (s * .0222, y, z), (s * .0232, y, z)):
                b.lathe(0, 0, 0, [(.0092, 0), (.0092, .002), (.007, .0034)], PLUGB, n=10)
                b.ball(0, .003, 0, .0068, LAMPS[(i + (s > 0)) % 4], sub=1, s=(1, .8, 1))
        for y in (.075, .101, .1275):
            b.box(s * .0225, y - .0018, (z0 + z1) / 2, .0012, .0036, z1 - z0 - .034, IVORY, bev=0)
    mirror(face)
    # lever keys along the foot of the board
    k = g.part("keys", (0, y0 + .018, .0875), dict(kind="swing", axis="x", angle=.32, time=.14))
    for s in (-1, 1):
        for i, z in enumerate(cols):
            k.rod((s * .024, 0, z - .0875), (s * .034, .004, z - .0875), .0026, PLUGB, 4)
            k.ball(s * .0365, .0052, z - .0875, .006, IVORY if i % 2 else CORDS[0], sub=0)
    mirror(lambda s: b.box(s * .0255, y0 + .0105, .0875, .003, .015, z1 - z0 - .026, PLUGB, bev=.001))
    # the barrel is one long plug: sleeve, ring and tip with black between
    Y0 = .036
    b.lathe(0, Y0, .17, [(.019, 0), (.021, .004), (.021, .016), (.0155, .02), (.0155, .3), (.018, .304), (.018, .318), (.0145, .322)], PLUGN, n=16, axis="z")
    b.lathe(0, Y0, .49, [(.0142, 0), (.0142, .012)], EBON, n=16, axis="z")
    b.lathe(0, Y0, .5, [(.0145, 0), (.0158, .002), (.0158, .05), (.0145, .052)], PLUGN, n=16, axis="z")
    b.lathe(0, Y0, .55, [(.014, 0), (.014, .012)], EBON, n=16, axis="z")
    b.lathe(0, Y0, .56, [(.0145, 0), (.0165, .003), (.0165, .012), (.0112, .024), (.0108, .03), (.0155, .043), (.0208, .058), (.021, .067), (.017, .083), (.0105, .095), (.0075, .096), (.0068, .08)], PLUGN, n=18, axis="z")
    b.cyl(0, Y0, .643, .0072, .001, HOLE, n=10, axis="z")
    # an oak shelf under it for the hand, and the row the callers stand in
    loft(b, [(0, .0, .165, .021, .021), (0, -.003, .21, .022, .021), (0, -.002, .3, .02, .018), (0, .004, .39, .017, .014), (0, .014, .445, .012, .008)], BAKE, n=12, p=2.8, step=3)
    zs = [.232, .28, .328, .376, .424, .47]
    strap(b, [(0, Y0 + .02, .205), (0, Y0 + .0205, .35), (0, Y0 + .02, .492)], .024, .012, OAK_D, side=X, k=8)
    b.box(0, Y0 + .0245, .3485, .017, .003, .276, PLUGB, bev=.001)
    # six callers: each cord leaves a jack on one face and bows over to its place on the barrel
    JK = [(1, 3, 0), (-1, 3, 1), (1, 2, 1), (-1, 2, 2), (1, 1, 2), (-1, 0, 2)]
    for i in range(6):
        s, c, r_ = JK[i]
        a = jackplug(b, (s * .024, rows[r_], cols[c]), (s, .02, .55), CORDS[i], L=.044, r=.0082)
        e = jackplug(b, (0, Y0 + .028, zs[i]), (s * .12, 1, -.12), CORDS[i], L=.042, r=.0088)
        lift = .03 + .017 * i
        w = g.part(f"cord{i}", tuple(e), dict(kind="slide", by=[s * .004, .003, 0], back=.12 + .03 * i))
        P = curve([a, a + Vector((s * .016, .004, .016)), Vector((s * (.066 - .002 * i), max(a.y, e.y) + lift * .8, lerp(a.z, e.z, .42))), Vector((s * .026, e.y + lift * .95, lerp(a.z, e.z, .84))), e + Vector((s * .003, .012, -.001)), e], 4)
        w.tube([Vector(p) - e for p in P], .0066, CORDS[i], n=5)
    # neck and spine in oak, wearing the headset
    loft(b, [(0, .018, .012, .02, .024), (0, .004, -.035, .0165, .021), (0, -.007, -.085, .0165, .0205), (0, -.018, -.15, .018, .027), (0, -.026, -.215, .019, .036), (0, -.029, -.285, .017, .032), (0, -.03, -.345, .02, .04)], BAKE, n=12, p=2.5, step=3)
    ym, half = -.028, .08
    band = [(ym + half * cos(PI * t) * (1 + .1 * sin(PI * t)), -.205 - .16 * sin(PI * t) ** .72) for t in [i / 16 for i in range(17)]]
    for x in (-.0125, .0125):
        strap(b, [(x, y, z) for y, z in band], .009, .0052, NICKEL, side=X, k=5)
    strap(b, [(0, y, z) for y, z in band[5:12]], .044, .013, BAKE_D, side=X, k=10)
    for s, y in ((1, ym + half), (-1, ym - half)):
        # the receivers face each other and hold the spine between them
        b.cyl(-.017, y, -.205, .0062, .034, PLUGB, n=10, axis="x", bev=.001)
        q = -s
        with aim(b, (0, y + s * .004, -.205), (0, y + q * .1, -.205)):
            b.lathe(0, 0, 0, [(0, -.004), (.009, -.003), (.0105, .004), (.022, .0075), (.0335, .012), (.036, .017), (.036, .026), (.034, .029)], BAKE, n=20)
            b.lathe(0, 0, 0, [(.0335, .0285), (.0375, .031), (.0375, .037), (.031, .0435), (.02, .0455), (0, .0455)], IVORY, n=20)
            b.torus(0, .022, 0, .036, .002, PLUGB, n=18, k=3)
    # finger lever, and the trigger in it
    v = g.part("lever", (0, .0, .13), dict(kind="open", axis="-x", angle=.5, when="fire"))
    side_loft(v, line([(0, 0), (.002, -.026), (-.014, -.05), (-.045, -.058), (-.076, -.05), (-.088, -.03), (-.102, -.03), (-.13, -.04), (-.155, -.05), (-.16, -.06)], 4), oval(.0062, .0036, 6), PLUGB)
    v.cyl(-.011, 0, 0, .0065, .022, PLUGB, n=10, axis="x")
    trigger(b, .062, .0, PLUGB, None)
    # the ringer: a crank at the side that turns a little at every call
    b.lathe(.024, .021, .012, [(.0105, 0), (.0105, .012), (.007, .016), (0, .016)], PLUGB, n=12, axis="x")
    c = g.part("crank", (.04, .021, .012), dict(kind="step", axis="x", angle=2.0944, time=.22))
    c.cyl(-.002, 0, 0, .0045, .011, NICKEL, n=8, axis="x")
    strap(c, [(.007, 0, 0), (.0075, .014, -.01), (.009, .024, -.018)], .008, .003, NICKEL, side=Z, k=6)
    c.lathe(.008, .024, -.018, [(0, 0), (.0035, .0005), (.0062, .006), (.0065, .014), (.004, .021), (0, .022)], EBON, n=9, axis="x")
    peg(g.loose("x_peg"))


def peg(m):
    """A caller of its own in the street: a plug standing on its nose, its cord curled round its foot"""
    m.lathe(0, 0, 0, [(0, -.02), (.03, .02), (.036, .05), (.024, .075), (.024, .09)], PLUGB, n=10)
    m.cyl(0, .088, 0, .027, .02, EBON, n=10)
    m.lathe(0, .105, 0, [(.03, 0), (.03, .09), (.062, .1), (.062, .13)], PLUGB, n=12)
    m.lathe(0, .235, 0, [(.056, 0), (.066, .02), (.066, .05), (.058, .08), (.062, .16), (.05, .22), (.028, .25), (.024, .27)], CORDS[0], n=12)
    m.torus(0, .3, 0, .068, .008, PLUGB, n=12, k=4)
    P = curve([(0, .49, 0), (.01, .56, 0), (.07, .6, .02), (.13, .54, .05), (.14, .4, .08), (.17, .2, .1), (.2, .04, .06), (.16, .022, -.12), (0, .022, -.19), (-.16, .022, -.1), (-.18, .022, .08), (-.04, .022, .17)], 3)
    m.tube(P, .02, CORDS[0], n=6)


# ================================================================ Pressure Washer: a street hydrant no bigger than a boot, with a lance on it and a clip of nails
AQUA = M("2cc7c2", .28, .02, edge="a5f2ea", vary=.05)
AQUA_D = M("119a9e", .36, .04, edge="7fdcd6")
SUN = M("f7c325", .3, .03, edge="fff1a8", vary=.05)
CHROME = M("c4ced4", .24, .6, edge="ffffff", vary=.03)
CHROME_D = M("8794a0", .32, .55, edge="d8e2ea")
RUBBER = M("2a5f86", .6, 0, edge="5c8aa3", vary=.05)
RUBBER_D = M("1d4664", .6, 0, edge="5c8aa3")
CHROME_L = M("d5dde2", .3, .22, edge="ffffff", ao=.5)
DIALW = M("fbf8ec", .3, 0, vary=.02)
REDN = M("e2402c", .4, 0)


CLIPIN = M("0d4a5c", .7, 0)


def nut(m, a, d, r, h, mat, n=6, dome=True):
    """A nut that stands on a, along d"""
    a, d = Vector(a), Vector(d).normalized()
    with aim(m, a, a + d):
        m.cyl(0, 0, 0, r, h, mat, n=n, bev=min(.0012, r * .12))
        if dome:
            m.lathe(0, h - .0002, 0, [(r * .62, 0), (r * .5, h * .25), (0, h * .36)], mat, n=6)


def chainlet(m, pts, r, mat, k=1.0):
    """A little chain along points: every other link stands on its edge"""
    P = [Vector(p) for p in pts]
    for i, (a, c) in enumerate(zip(P, P[1:])):
        d = (c - a)
        with aim(m, a, c, roll=(PI / 2 if i % 2 else 0)) as L:
            e = L * .5 + r * .9
            m.tube([(cos(t) * r * 2.3, L / 2 + sin(t) * e, 0) for t in [2 * PI * j / 6 for j in range(6)]], r, mat, n=3, closed=True)


@fused("hose+nailer", muzzle=[0, .082, .43], sight=[0, .232, .0], L=dict(p=[0, -.035, .168]), mag=[0, -.1, .185], off=[.02, -.22, .1], act=[.06, .09, .03], turn=.03,
       junk=[[.045, .04, .07], [-.045, .04, .07], [0, .06, -.022], [0, .1, .2]],
       flash=dict(kind="spit", col="#c8f4ff", size=.42), line="#a8ecff",
       fx=[dict(kind="steam", at=[0, .082, .43], when="fire", col="#dff8ff", n=4), dict(kind="drip", at=[0, .078, .42], when="always", col="#9fe4f4", n=1), dict(kind="drip", at=[.1, .06, .03], when="reload", col="#9fe4f4", n=4)])
def pressure_washer(g):
    b = g.body
    zc, ya = .03, .082
    # the hydrant: barrel, two flanges, three outlets out of one casting
    def hyd(t):
        t.lathe(0, 0, zc, [(0, .004), (.05, .004), (.05, .018), (.048, .026), (.0465, .06), (.0465, .1), (.049, .118), (.05, .126), (0, .126)], AQUA, n=28)
        for s in (-1, 1):
            t.cyl(0, ya + .004, zc, .0235, .072 * s, AQUA, n=18, axis="x") if s > 0 else t.cyl(-.072, ya + .004, zc, .0235, .072, AQUA, n=18, axis="x")
        t.cyl(0, ya, zc, .029, .062, AQUA, n=20, axis="z")
        t.rod((0, ya, zc), (0, ya + .02, zc - .055), .026, AQUA, 18)
    cast(b, AQUA, hyd, voxel=.0038, smooth=6, tris=1500)
    with b.at(0, 0, zc):
        b.lathe(0, 0, 0, [(0, -.006), (.058, -.006), (.061, -.003), (.061, .006), (.058, .009), (.046, .009)], AQUA_D, n=28)
        b.lathe(0, 0, 0, [(.046, .118), (.059, .118), (.0615, .1205), (.0615, .1265)], AQUA_D, n=28)
        b.lathe(0, 0, 0, [(.0615, .1262), (.0615, .131), (.0585, .134), (.052, .1345)], SUN, n=28)
        for i in range(8):
            a = PI * (i + .5) / 4
            nut(b, (.0545 * sin(a), .1335, .0545 * cos(a)), (0, 1, 0), .0052, .005, CHROME)
            if i not in (3, 4):
                nut(b, (.0535 * sin(a), .008, .0535 * cos(a)), (0, 1, 0), .005, .0045, CHROME)
    # the bonnet: a ribbed dome in yellow under a great square nut, which turns as the water runs
    prof = [(.0505, .134), (.0505, .141), (.0485, .152), (.0435, .163), (.035, .1725), (.0235, .179), (.0165, .181)]
    b.lathe(0, 0, zc, prof + [(.0165, .184), (0, .184)], SUN, n=28)
    for i in range(8):
        a = PI * i / 4
        b.tube([((r + .0006) * sin(a), y, zc + (r + .0006) * cos(a)) for r, y in prof[1:]], .0036, SUN, n=4, r2=.0022)
    t = g.part("nut", (0, .183, zc), dict(kind="step", axis="y", angle=round(PI / 2, 4), time=.16))
    t.lathe(0, 0, 0, [(.0155, 0), (.0165, .002), (.0165, .005), (.0135, .007)], CHROME, n=18)
    t.box(0, .005, 0, .0215, .019, .0215, CHROME, bev=.0022, taper=(.84, .84))
    t.lathe(0, .0236, 0, [(.0075, 0), (.0062, .003), (0, .0042)], CHROME, n=10)
    # an outlet on each side under a yellow cap, on its chain
    def outlet(s):
        with aim(b, (s * .066, ya + .004, zc), (s * .1, ya + .004, zc)):
            b.lathe(0, 0, 0, [(.0235, 0), (.028, .001), (.028, .007), (.0235, .0085)], CHROME, n=20)
            b.lathe(0, .008, 0, [(.0265, 0), (.0305, .0015), (.0305, .012), (.0275, .016), (.018, .0185), (.012, .019)], SUN, n=20)
            for i in range(6):
                a = PI * i / 3 + PI / 6
                b.rod((.0296 * sin(a), .0095, .0296 * cos(a)), (.0296 * sin(a), .0205, .0296 * cos(a)), .0042, SUN, 6)
            b.box(0, .0265, 0, .017, .013, .017, CHROME, bev=.0018, taper=(.86, .86))
        c = g.part("chain_l" if s > 0 else "chain_r", (s * .092, ya - .024, zc - .006), dict(kind="lag", axis="z", angle=.22))
        P = curve([(0, 0, 0), (-s * .002, -.017, -.002), (-s * .014, -.034, -.006), (-s * .03, -.036, -.01), (-s * .042, -.026, -.012)], 2)
        chainlet(c, P, .0015, CHROME)
        c.ball(0, .002, 0, .0042, CHROME, sub=1)
    mirror(outlet)
    # the gauge looks up at whoever holds it
    G0, GD = Vector((0, ya + .022, zc - .054)), Vector((0, .52, -.85)).normalized()
    with aim(b, G0, G0 + GD):
        b.lathe(0, -.004, 0, [(.02, 0), (.024, .004), (.0365, .009), (.039, .014), (.039, .022), (.036, .0245), (.0325, .0225)], CHROME, n=24)
        b.lathe(0, 0, 0, [(.033, .0165), (0, .0165)], DIALW, n=24)
        for i in range(11):
            a = PI * (1.25 - 1.5 * i / 10)
            L = .006 if i % 5 == 0 else .0038
            q = Vector((cos(a), 0, -sin(a)))
            m_ = REDN if i > 7 else INK
            u = Vector((-q.z, 0, q.x)) * (.0012 if i % 5 == 0 else .0008)
            b.faces([tuple(q * .0295 + u + Y * .0169), tuple(q * .0295 - u + Y * .0169), tuple(q * (.0295 - L) - u + Y * .0169), tuple(q * (.0295 - L) + u + Y * .0169)], [(0, 1, 2, 3)], m_, double=True)
    dg = g.part("needle", tuple(G0 + GD * .0176), dict(kind="swing", axis=[round(v, 4) for v in GD], angle=-1.5, time=.3))
    with aim(dg, (0, 0, 0), tuple(GD)):
        dg.prism([(.0016, -.007), (.0006, .0245), (-.0006, .0245), (-.0016, -.007)], .0012, REDN, axis="y", bev=0)
        dg.lathe(0, 0, 0, [(.004, 0), (.004, .002), (0, .003)], CHROME, n=10)
    # the lance: a chrome union, a yellow sleeve, a thin tube with a heat of coil round it, a slotted tip
    b.lathe(0, ya, zc + .058, [(.029, 0), (.0335, .001), (.0335, .009), (.03, .0105)], CHROME, n=22, axis="z")
    with b.at(0, ya, zc + .068):
        b.cyl(0, 0, 0, .0275, .016, SUN, n=8, axis="z", bev=.002)
    l = g.part("lance", (0, ya, .112), dict(kind="slide", by=[0, 0, -.02], back=.16))
    l.lathe(0, 0, -.004, [(.013, 0), (.0195, .003), (.0195, .008), (.0175, .01), (.0165, .05), (.0175, .088), (.0195, .09), (.0195, .096), (.0145, .1), (.0085, .104)], AQUA, n=18, axis="z")
    for i in range(6):
        l.torus(0, 0, .018 + .011 * i, .0171, .0024, SUN, n=14, k=3, axis="z")
    l.cyl(0, 0, .09, .0088, .2, CHROME_L, n=12, axis="z")
    helix(l, .0105, .0021, .1, .158, 7, SUN, per=9, n=3)
    l.lathe(0, 0, .2, [(.0082, 0), (.0125, .002), (.0125, .008), (.0082, .01)], CHROME, n=12, axis="z")
    l.lathe(0, 0, .268, [(.0082, 0), (.0135, .003), (.0155, .008), (.0155, .024), (.0135, .027)], SUN, n=16, axis="z")
    l.cyl(0, 0, .294, .0125, .012, CHROME, n=6, axis="z", bev=.001)
    l.lathe(0, 0, .305, [(.0095, 0), (.0095, .009), (.0065, .013), (0, .013)], CHROME, n=12, axis="z")
    l.box(0, -.0016, .3172, .015, .0032, .0024, HOLE, bev=0)
    # a clip of nails for the front hand
    with b.at(0, .057, .168):
        b.box(0, -.018, 0, .034, .026, .058, AQUA_D, bev=.004)
    n_ = g.part("clip", (0, .042, .168), dict(kind="drop", by=[0, -.17, .03]))
    with n_.at(rx=.2):
        side_loft(n_, [(0, .0), (0, -.02), (.0, -.07), (.0, -.122), (0, -.13)], oval(1, 1, 14, 3.2), SUN, size=keys_pair((0, (.0145, .024)), (.5, (.0152, .0225)), (.9, (.0165, .025)), (1, (.014, .022))))
        for s in (-1, 1):
            n_.box(s * .0148, -.108, 0, .003, .088, .021, CLIPIN, bev=0)
            for i in range(7):
                y = -.1 + i * .0128
                n_.rod((s * .0166, y, -.009), (s * .0166, y, .0085), .0026, CHROME_L, 4)
                n_.cyl(s * .0166, y, -.0098, .0052, .0022, CHROME_L, n=6, axis="z")
        n_.box(0, -.136, 0, .037, .01, .056, AQUA_D, bev=.003)
    # the grip: ribbed rubber
    def grip(t):
        strap(t, curve([(0, .0, .006), (0, -.03, -.008), (0, -.08, -.022), (0, -.126, -.033)], 6), keys((0, .04), (.45, .035), (1, .038)), keys((0, .062), (.3, .048), (.75, .043), (1, .05)), RUBBER)
    cast(b, RUBBER, grip, voxel=.0036, tris=420)
    for j in range(6):
        y = -.036 - .0125 * j
        strap(b, [(0, y + .0018, -.0095 - .0034 * j), (0, y - .0018, -.0105 - .0034 * j)], .0375, .0475 - .0008 * j, RUBBER_D, k=8)
    strap(b, [(0, -.12, -.0315), (0, -.131, -.0345)], keys((0, .042), (1, .038)), keys((0, .054), (1, .049)), SUN, k=12)
    trigger(b, .048, -.012, CHROME, CHROME_D, z1=.112, low=-.066)


def keys_pair(*kv):
    """Two sizes at once along the way"""
    a, c = keys(*[(t, v[0]) for t, v in kv]), keys(*[(t, v[1]) for t, v in kv])
    return lambda t: (a(t), c(t))


class Painted(Mat):
    """A surface that has a color of its own at every corner of every face, given in the order the faces are made"""

    def __init__(self, colors, like):
        self.__dict__.update({k: v for k, v in like.__dict__.items() if k != "color"})
        self.each = cycle(colors)

    @property
    def color(self):
        return next(self.each)


def swirl(m, c, r, mats, n=24, rows=10, twist=1.5, wave=.3, tilt=(0, 0), holes=None, hr=.13, phase=0.):
    """A marbled ball: ribbons of color that wind from pole to pole and melt into each other. mats: the color of every line from pole to pole, in turn"""
    with m.at(*c, rx=tilt[0], rz=tilt[1]):
        vs, tone = [(0, r, 0)], [mats[0].color]
        for j in range(1, rows):
            p = PI * j / rows
            for i in range(n):
                a = 2 * PI * i / n + twist * (p - PI / 2) + wave * sin(2.6 * p + phase) + .1 * sin(5 * p + i * 2.1)
                vs.append((r * sin(p) * cos(a), r * cos(p), r * sin(p) * sin(a)))
                tone.append(mats[i % len(mats)].color)
        vs.append((0, -r, 0))
        tone.append(mats[0].color)
        def v(i, j):
            return 0 if j == 0 else len(vs) - 1 if j == rows else 1 + (j - 1) * n + i % n
        fs = []
        for i in range(n):
            fs += [(0, v(i + 1, 1), v(i, 1)), (len(vs) - 1, v(i, rows - 1), v(i + 1, rows - 1))]
            for j in range(1, rows - 1):
                fs += [(v(i, j), v(i + 1, j), v(i + 1, j + 1)), (v(i, j), v(i + 1, j + 1), v(i, j + 1))]
        m.faces(vs, fs, Painted([tone[q] for f in fs for q in f], mats[0]), soft=120)
        if holes:
            for a, b_ in ((-.24, .16), (.24, .16), (0, -.3)):
                d = Vector((a, 1, b_)).normalized()
                with aim(m, d * r * .985, d * r * 1.2):
                    m.lathe(0, 0, 0, [(r * hr * 1.12, 0), (r * hr, r * .022), (0, r * .02)], holes, n=10)


# ================================================================ Tenth Frame: a bowling lane laid along a rifle, a ball return for a breech, a pin for a stock
MAPLE = M("c98d3e", .6, 0, edge="ffe9b8", vary=.1, scale=14, streak=.35)
MAPLE_D = M("aa7029", .6, 0, edge="ffdf9f", vary=.1, scale=14, streak=.35)
ROSEW = M("6a2c1e", .3, 0, vary=.1)
TEALB = M("16939f", .26, .05, edge="86e0e2", vary=.04)
TEALD = M("0c6975", .32, .05, edge="5fc2c8")
PINW = M("f6f1e4", .2, 0, edge="ffffff", vary=.02)
PINR = M("d8342c", .26, 0, edge="ff9a8a", vary=.03)
CHR = M("bcc6cc", .28, .5, edge="ffffff", vary=.03)
GUTT = M("3a3f48", .45, .1, edge="7a838e")
LIT10 = Mat("ffd870", .3, glow=1, wear=0, dirt=0, vary=0)
DIM10 = M("8a5a2a", .3, .1)
CB = [M(c, .12, 0, vary=.04, edge="ffffff") for c in ("1f4fc0", "8ec6f4")]
RB = [M(c, .12, 0, vary=.04, edge="ffffff") for c in ("c8242f", "f49a86")]
AB = [M(c, .12, 0, vary=.04, edge="ffffff") for c in ("e89a1c", "fbe39a")]


def pin(m, a, b, R, n=16, lite=False):
    """A bowling pin from its foot a to its crown b, R at the belly"""
    prof = [(.0, 0), (.5, 0), (.62, .012), (.78, .08), (.95, .2), (1, .31), (.93, .43), (.7, .57), (.5, .67), (.435, .74), (.45, .8), (.535, .885), (.51, .945), (.34, .985), (0, 1)]
    if lite:
        prof = [(.5, 0), (.8, .08), (1, .3), (.7, .57), (.435, .74), (.54, .89), (.36, .98), (0, 1)]
    with aim(m, a, b) as L:
        def seg(t0, t1, mt):
            P = [(r * R, t * L) for r, t in prof if t0 <= t <= t1]
            m.lathe(0, 0, 0, P, mt, n=n)
        def rad(t):
            for (r0, u0), (r1, u1) in zip(prof, prof[1:]):
                if u0 <= t <= u1:
                    return lerp(r0, r1, (t - u0) / max(1e-6, u1 - u0)) * R
        m.lathe(0, 0, 0, [(r * R, t * L) for r, t in prof], PINW, n=n)
        if lite:
            for t0, t1 in ((.64, .69), (.76, .8)):
                m.lathe(0, 0, 0, [(rad(t0) + R * .03, t0 * L), (rad(t1) + R * .03, t1 * L)], PINR, n=n)
            return
        for t0, t1 in ((.655, .7), (.745, .79)):
            m.lathe(0, 0, 0, [(rad(t0) * .98, t0 * L), (rad(t0) + R * .018, (t0 + .004) * L), (rad((t0 + t1) / 2) + R * .018, (t0 + t1) / 2 * L), (rad(t1) + R * .018, (t1 - .004) * L), (rad(t1) * .98, t1 * L)], PINR, n=n)


@fused("kegler+repeater", muzzle=[0, .02, .67], sight=[-.062, .125, .04], butt=[0, -.045, -.365], L=dict(p=[0, -.03, .235]), mag=[.0, .12, .16], off=[.1, .16, .1], act=[.03, .0, .06], item=["x_ball", .1],
       junk=[[.066, .03, .28], [-.066, .03, .28], [.05, .1, .03], [-.05, .1, .03]],
       flash=dict(kind="star", col="#ffe0a0", size=.5), line="#ffd890",
       fx=[dict(kind="spark", at=[0, .02, .66], when="fire", col="#ffe6b0", n=5), dict(kind="smoke", at=[0, .1, .13], when="fire", col="#e8f4f4", n=1), dict(kind="glow", at=[0, .1, .1], when="fire", col="#ffd870", n=2)])
def tenth_frame(g):
    b = g.body
    yl, z0, z1 = .056, .085, .652
    zm, Lz = (z0 + z1) / 2, z1 - z0
    # the lane, strip by strip
    n = 7
    w = .0108
    for i in range(n):
        b.box((i - 3) * w, yl - .012, zm, w, .012, Lz, MAPLE if i % 2 == 0 else MAPLE_D, bev=0)
    # inlays: the foul line, seven dots, seven arrows
    b.box(0, yl - .002, .268, .0745, .0024, .004, INK, bev=0)
    for i in range(7):
        x, z = (i - 3) * w, .392 - abs(i - 3) * .016
        b.faces([(x - .0032, yl + .0006, z), (x, yl + .0006, z + .026), (x + .0032, yl + .0006, z), (x, yl + .0006, z + .006)], [(0, 1, 2, 3)], ROSEW, double=True)
        if i != 3:
            b.lathe(x, yl + .0002, .308, [(.0022, 0), (0, .0004)], ROSEW, n=6)
    # gutters and rails: one section run along the lane
    def side(s):
        S = [(.0375, yl - .001), (.0395, yl - .009), (.0455, yl - .0125), (.0515, yl - .009), (.0535, yl + .001), (.0535, yl + .009)]
        O = [(.061, yl + .009), (.0625, yl + .004), (.0625, yl - .012), (.057, yl - .022), (.0375, yl - .022)]
        b.prism([(s * x, y) for x, y in S + O][::s], Lz, TEALB, z=zm, axis="z", bev=0)
        vs = [(s * (x if 0 < q < 4 else x), y + .0005, z) for z in (z0, z1) for q, (x, y) in enumerate(S[:-1])]
        k = len(S) - 1
        b.faces(vs, [(q, q + 1, q + 1 + k, q + k) for q in range(k - 1)], GUTT, soft=50, double=True)
        for z in (z0, z1):
            ring_ = S + O
            b.prism([(s * x, y) for x, y in ring_][::s], .004, CHR, z=z + (.001 if z == z1 else -.001), axis="z", bev=0)
        b.rod((s * .0575, yl + .0095, z0), (s * .0575, yl + .0095, z1), .0036, CHR, 6)
        b.ball(s * .0575, yl + .0095, z1 + .002, .0062, CHR, sub=1)
        for i in range(10):  # ten frames, the last one lit
            z = .2 + i * .046
            with aim(b, (s * .062, yl - .004, z), (s * .07, yl - .004, z)):
                b.lathe(0, 0, 0, [(.0072, 0), (.0066, .0022), (.0045, .0026)], CHR, n=9)
                b.lathe(0, .0018, 0, [(.0048, 0), (.0034, .002), (0, .0028)], LIT10 if i == 9 else DIM10, n=8)
    mirror(side)
    b.box(0, yl - .0225, zm, .078, .011, Lz, TEALD, bev=.002)
    # keel for the hand, and the rifle barrel that runs under the boards
    loft(b, [(0, .006, .09, .026, .032), (0, -.002, .16, .0245, .028), (0, -.004, .25, .024, .025), (0, .004, .36, .021, .022), (0, .016, .44, .0165, .016), (0, .02, .47, .0145, .0145)], TEALB, n=14, p=2.5, step=3)
    b.lathe(0, .02, .46, [(.0165, 0), (.0165, .008), (.0112, .012), (.0112, .155), (.0145, .158), (.0145, .17), (.0165, .174), (.0165, .2), (.0145, .206), (.008, .206), (.0075, .19)], CHR, n=16, axis="z")
    b.cyl(0, .02, .652, .0078, .001, HOLE, n=10, axis="z")
    for z in (.52, .59):
        strap(b, [(0, .036, z), (0, .008, z)], .02, .01, TEALD, side=X, k=8)
        b.torus(0, .02, z, .0125, .0035, TEALD, n=12, k=4, axis="z")
    # the ball return: a streamlined hood with an open mouth
    st = [(0, .022, -.052, .021, .022), (0, .036, -.03, .034, .036), (0, .052, .005, .0475, .052), (0, .06, .05, .056, .062), (0, .061, .112, .058, .063)]
    def hood(t):
        loft(t, st, TEALB, n=20, p=2.5, step=3)
    def mouth(t):
        loft(t, [(0, .084, .03, .03, .028), (0, .083, .06, .042, .0315), (0, .083, .13, .0455, .032)], TEALB, n=16, p=2.3, step=2)
        t.box(0, yl - .0135, .1, .091, .04, .07, TEALB, bev=0)
    cut(b, TEALB, hood, mouth, bev=.0015, soft=50)
    loft(b, [(0, .083, .034, .031, .028), (0, .083, .045, .036, .0295)], GUTT, n=16, p=2.3, step=1)
    def band(z, k, wd, mt):  # a bright line over the hood
        for (a, c) in zip(st, st[1:]):
            if a[2] <= z <= c[2]:
                t = (z - a[2]) / (c[2] - a[2])
                y, hw, hh = (lerp(a[q], c[q], t) for q in (1, 3, 4))
        P = []
        for i in range(14):
            a_ = -.35 + (PI + .7) * i / 13
            co, si = cos(a_), sin(a_)
            P.append(((hw + k) * math.copysign(abs(co) ** .8, co), y + (hh + k) * math.copysign(abs(si) ** .8, si), z))
        strap(b, P, wd, .003, mt, side=Z, k=4)
    band(.111, .0004, .009, CHR)
    for z in (.034, .046, .058):
        band(z, .0006, .0042, CHR)
    # three balls come home; the first of them goes down the lane at every shot
    for q, z, mt, ph in ((1, .122, RB, .6), (2, .178, AB, 2.)):
        h = g.part(f"ball{q}", (0, yl + .027, z), dict(kind="drop", by=[0, .1, .03]))
        swirl(h, (0, 0, 0), .0265, [mt[0], mt[0], mt[1], mt[0], mt[0], mt[0], mt[1], mt[1]], n=16, rows=8, tilt=(.7, .5 * q), holes=INK, hr=.15, phase=ph)
    h = g.part("ball3", (0, yl + .027, .234), dict(kind="slide", by=[0, 0, .29], back=.42))
    swirl(h, (0, 0, 0), .0265, [CB[0], CB[0], CB[1], CB[0], CB[0], CB[0], CB[1], CB[1]], n=16, rows=8, tilt=(.5, -.5), holes=INK, hr=.15)
    # the pins at the far end go down and are set up again
    rows_ = [(.572, (0,)), (.6, (-.014, .014)), (.628, (-.027, 0, .027))]
    for i, (z, xs) in enumerate(rows_):
        p_ = g.part(f"pins{i}", (0, yl + .001, z), dict(kind="swing", axis="x", angle=1.25 - .1 * i, time=.5 + .08 * i))
        for x in xs:
            pin(p_, (x, 0, 0), (x, .062, 0), .0112, n=12, lite=True)
    # stock: the same pin, as large as an arm
    pin(b, (0, -.05, -.372), (0, .024, -.006), .053, n=22)
    with aim(b, (0, -.05, -.372), (0, .024, -.006)):
        b.lathe(0, -.006, 0, [(0, 0), (.022, .0005), (.0275, .003), (.0275, .008)], TEALD, n=20)
    # lever and trigger
    v = g.part("lever", (0, .004, .1), dict(kind="open", axis="-x", angle=.5, when="fire"))
    side_loft(v, line([(0, 0), (.004, -.028), (-.01, -.052), (-.04, -.06), (-.07, -.05), (-.082, -.034), (-.1, -.036), (-.13, -.05), (-.155, -.066), (-.17, -.064)], 4), oval(.0066, .0036, 6), CHR)
    v.cyl(-.024, 0, 0, .0075, .048, CHR, n=12, axis="x", bev=.001)
    trigger(b, .045, -.004, CHR, None)
    x = g.loose("x_ball")
    swirl(x, (0, 0, 0), .3, [CB[0], CB[0], CB[1], CB[0], CB[0], CB[0], CB[1], CB[1]], n=24, rows=12, tilt=(.3, .2), holes=INK)


# ================================================================ Double Kegler: a pair of two-tone bowling shoes, a pearl ball in each, laced to one another
CALF_W = M("f4efe2", .3, 0, edge="ffffff", vary=.03)
CALF_K = M("1d1d24", .24, .03, edge="7d7d90", vary=.04)
SOLE_R = M("b3202f", .34, 0, edge="ff9a94", vary=.05)
WELT = M("e3bd7c", .5, 0, edge="fff0c8", vary=.08)
LINING = M("c93445", .6, 0, vary=.05)
LACE = M("f7f2e4", .75, 0, vary=.05)
PEARL_R = [Mat(c, .1, .06, wear=0, dirt=0, vary=.05) for c in ("a80f26", "d8324a", "f6c9c4", "7c0a1e")]
PEARL_I = [Mat(c, .1, .06, wear=0, dirt=0, vary=.05) for c in ("f7ecd8", "e9d3b4", "c2223a", "fffaf0")]
MAPLE2 = M("dba452", .4, 0, edge="ffe9b8", vary=.12, scale=14, streak=.35)

YB = -.028
SHOE = [(-.166, .0, .02), (-.163, .02, .07), (-.153, .034, .088), (-.13, .043, .094), (-.08, .0475, .09), (-.01, .0475, .088), (.05, .047, .086), (.1, .0475, .075), (.15, .05, .06), (.2, .0535, .051), (.25, .058, .0465), (.3, .0605, .0445), (.34, .058, .039), (.37, .0505, .029), (.388, .0395, .0165), (.399, .025, .0035), (.404, .0, -.009)]


def last(z):
    """How wide and how high the shoe is at z: a smooth line through SHOE"""
    P = SHOE
    for i in range(len(P) - 1):
        if P[i][0] <= z <= P[i + 1][0]:
            t = (z - P[i][0]) / (P[i + 1][0] - P[i][0])
            return lerp(P[i][1], P[i + 1][1], t), lerp(P[i][2], P[i + 1][2], t)
    return P[-1][1:] if z > 0 else P[0][1:]


def hide(z, a, out=0.):
    """A point of the upper at z, a: 0 the outside, a quarter turn the top"""
    w, top = last(z)
    ym = YB + .36 * (top - YB)
    c, s = cos(a), sin(a)
    x = (w + out) * math.copysign(abs(c) ** (.86 if s >= 0 else .5), c)
    y = ym + ((top - ym + out) * abs(s) ** .92 if s >= 0 else -(ym - YB) * abs(s) ** .5)
    return x, y, (y - YB) / max(1e-6, .09 - YB)


def skinned(m, x0, side, z0, z1, k0, k1, n, mat, J=16, out=0., double=False, o=(0, 0, 0), top_only=False):
    """A piece of the upper from seam to seam. k0, k1: how much each seam leans forward at the top"""
    vs, fs = [], []
    lo, hi = (-.12 * PI, 1.12 * PI) if top_only else (0, 2 * PI)
    for i in range(n + 1):
        t = sin(PI / 2 * i / n) if top_only else i / n  # closer together toward the tip
        for j in range(J + (1 if top_only else 0)):
            a = lo + (hi - lo) * j / J
            z = lerp(z0, z1, t)
            for _ in range(2):
                x, y, h = hide(z, a, out)
                z = lerp(z0, z1, t) + lerp(k0, k1, t) * max(0, h)
            x, y, h = hide(z, a, out)
            vs.append((x0 + side * x - o[0], y - o[1], z - o[2]))
    R_ = J + 1 if top_only else J
    for i in range(n):
        for j in range(J):
            q = j + 1 if top_only else (j + 1) % J
            f = (i * R_ + j, (i + 1) * R_ + j, (i + 1) * R_ + q, i * R_ + q)
            fs.append(f if side < 0 else f[::-1])
    m.faces(vs, fs, mat, soft=60, double=double)


def seam(m, x0, side, z, k, r, mat, out=.0006, n=12, o=(0, 0, 0), a0=-.05, a1=1.05, N=3):
    P = []
    for i in range(n + 1):
        a = PI * lerp(a0, a1, i / n)
        zz = z
        for _ in range(2):
            x, y, h = hide(zz, a, out)
            zz = z + k * max(0, h)
        x, y, h = hide(zz, a, out)
        P.append((x0 + side * x - o[0], y - o[1], zz - o[2]))
    m.tube(P, r, mat, n=N)


@fused("kegler+kegler", muzzle=[[.066, .005, .4], [-.066, .005, .4]], L=dict(p=[.0, -.062, .2]), mag=[.066, .16, -.03], off=[.16, .2, -.1], act=[.066, .035, -.24], back=[.066, .035, -.3], item=["x_ball", .19],
       junk=[[.03, -.052, .3], [-.03, -.052, .3], [0, -.05, -.06], [0, .03, .03]],
       flash=dict(kind="bloom", col="#ffd8c8", size=.55), line="#ff9a90",
       fx=[dict(kind="smoke", at=[.066, .01, .38], when="fire", col="#f4ece0", n=3), dict(kind="smoke", at=[-.066, .01, .38], when="fire", col="#f4ece0", n=3), dict(kind="glow", at=[0, .1, -.03], when="fire", col="#ff8090", n=1)])
def double_kegler(g):
    b = g.body
    xs = .066
    def shoe(s):
        x0, sd = s * xs, s
        # white vamp, black saddle, white quarter, black heel
        skinned(b, x0, sd, -.166, -.105, 0, .0, 3, CALF_K)
        skinned(b, x0, sd, -.105, .045, .0, -.03, 3, CALF_W)
        skinned(b, x0, sd, .045, .175, -.03, .02, 4, CALF_K)
        skinned(b, x0, sd, .175, .285, .02, 0, 3, CALF_W)
        for z, k in ((-.105, 0), (.045, -.03), (.175, .02)):
            seam(b, x0, sd, z, k, .0017, WELT)
        seam(b, x0, sd, .168, .02, .0011, LACE)
        seam(b, x0, sd, .052, -.03, .0011, LACE)
        # soles: a pale welt, a red sole, a stacked heel
        def plan(o, za, zb, n=12):
            P = []
            zz = [lerp(za, zb, .5 - .5 * cos(PI * i / n)) for i in range(n + 1)]
            for z in zz:
                P.append((x0 + max(.004, last(z)[0] + o), z + (o if z > .39 else -o if z < -.15 else 0)))
            return P + [(2 * x0 - x, z) for x, z in reversed(P)]
        b.prism(plan(.0055, -.166, .404), .0065, WELT, y=YB - .0045, axis="y", bev=0)
        b.prism(plan(.0035, -.166, .404), .0085, SOLE_R, y=YB - .0127, axis="y", bev=0)
        H = [(x, z) for x, z in plan(.002, -.166, -.055, 6)]
        b.prism(H, .011, CALF_K, y=YB - .0235, axis="y", bev=0)
        b.prism(H, .011, SOLE_R, y=YB - .0345, axis="y", bev=0)
        # the mouth behind the toe cap
        zt = .286
        w, top = last(zt)
        ym = YB + (top - YB) * .5
        with b.at(x0, ym + .001, zt, s=(1.45, 1, 1)):
            b.lathe(0, 0, -.006, [(.031, 0), (.0318, .012), (.029, .015), (.0265, .012), (.0265, .001), (0, .001)], BRASS, n=16, axis="z")
            b.cyl(0, 0, -.004, .0262, .001, HOLE, n=14, axis="z")
        # toe cap: a visor on a hinge
        o = (x0, top - .002, zt)
        c = g.part("toe_l" if s > 0 else "toe_r", o, dict(kind="open", axis="-x", angle=.62, when="fire"))
        with c.at(rx=-.2):
            skinned(c, x0, sd, zt, .404, 0, 0, 7, CALF_K, o=o, top_only=True)
            skinned(c, x0, sd, zt + .0005, .38, 0, 0, 3, LINING, o=o, top_only=True, out=-.003, double=True, J=10)
            seam(c, x0, sd, zt + .001, 0, .0022, WELT, o=o)
            seam(c, x0, sd, zt + .011, 0, .001, LACE, o=o)
            for i in range(7):  # punched holes
                a = PI * (.12 + .76 * i / 6)
                q = Vector(hide(zt + .021, a)[:2])
                q2 = Vector(hide(zt + .021, a, .001)[:2])
                d = Vector((sd * (q2.x - q.x), q2.y - q.y, .0004)).normalized()
                p = Vector((x0 + sd * q.x - o[0], q.y - o[1], zt + .021 - o[2]))
                with aim(c, p - d * .0006, p + d):
                    c.lathe(0, 0, 0, [(.0034 if i % 2 else .0022, 0), (.0034 if i % 2 else .0022, .0009), (0, .0011)], CALF_W, n=6)
        c.cyl(-.017, .0015, 0, .0036, .034, BRASS, n=8, axis="x")
        # laces over the instep
        rows_ = [.082, .106, .13, .154]
        for i, z in enumerate(rows_):
            P = []
            for j in range(7):
                t = j / 6
                a = PI * lerp(.3, .7, t)
                zz = z + (.024 * (t if i % 2 else 1 - t) if i < 3 else 0) - .012 * (i < 3)
                x, y, _ = hide(zz, a, .003)
                P.append((x0 + sd * x, y, zz))
            b.tube(P, .0036, LACE, n=4)
            for a in (.29, .71):
                x, y, _ = hide(z, PI * a)
                x2, y2, _ = hide(z, PI * a, .004)
                p, q = Vector((x0 + sd * x, y, z)), Vector((x0 + sd * x2, y2, z))
                with aim(b, p, q):
                    b.lathe(0, 0, 0, [(.0062, 0), (0, .0032)], BRASS, n=9)
        # a padded collar, and the ball where an ankle would be
        P = [(x0 + .0455 * cos(2 * PI * i / 18), .0885 + .006 * cos(4 * PI * i / 20 + PI) * 0 + (.005 if sin(2 * PI * i / 18) < -.5 else 0), -.052 + .062 * sin(2 * PI * i / 18)) for i in range(18)]
        b.tube(P, .0085, SOLE_R, n=5, closed=True)
        b.faces([(x0 + .043 * cos(2 * PI * i / 14), .0925, -.052 + .058 * sin(2 * PI * i / 14)) for i in range(14)][::-1], [tuple(range(14))], HOLE)
        f = g.part("ball_l" if s > 0 else "ball_r", (x0, .121, -.052), dict(kind="drop", by=[s * .03, .15, -.02]))
        A, B, C_, D_ = PEARL_R if s > 0 else PEARL_I
        swirl(f, (0, 0, 0), .0605, [A, B, A, D_, A, C_, B, A, A, D_, B, C_], n=24, rows=11, twist=1.5, wave=.3, tilt=(-.3, -.55 * s), holes=CALF_K, hr=.13, phase=s)
        # the tree in the shoe: a knob on a sprung rod that kicks the ball out
        b.lathe(x0, .032, -.1735, [(.0, 0), (.017, 0), (.0205, .003), (.0205, .01), (.018, .014)], BRASS, n=14, axis="z")
        k = g.part("tree_l" if s > 0 else "tree_r", (x0, .032, -.174), dict(kind="slide", by=[0, 0, .042], back=.4))
        k.cyl(0, 0, -.085, .0055, .1, NICKEL, n=8, axis="z")
        k.lathe(0, 0, -.118, [(0, 0), (.013, .0015), (.0215, .008), (.024, .017), (.021, .027), (.011, .035), (.0145, .04), (.0145, .046)], SOLE_R, n=14, axis="z")
        with b.at(x0, .032, 0):
            helix(b, .0125, .0026, -.244, -.174, 5, NICKEL, per=9, n=3)
    mirror(shoe)
    # a plank off the lane holds the two together
    for i in range(5):
        b.box((i - 2) * .021, YB - .0285, .105, .021, .0155, .33, MAPLE2 if i % 2 else WELT, bev=0)
    b.box(0, YB - .0325, .105, .109, .0045, .336, CALF_K, bev=.0015)
    b.box(0, YB - .029, .271, .111, .017, .006, BRASS, bev=.0015)
    b.box(0, YB - .029, -.061, .111, .017, .006, BRASS, bev=.0015)
    b.box(0, YB - .014, .1, .026, .012, .27, CALF_K, bev=.003)
    # the laces of both are tied in one bow
    t = g.part("bow", (0, .062, .118), dict(kind="lag", axis="x", angle=.16))
    t.ball(0, .001, 0, .0082, LACE, sub=1, s=(1.2, .9, 1))
    for s in (-1, 1):
        t.tube(curve([(s * .004, .002, 0), (s * .02, .02, .006), (s * .042, .021, .024), (s * .046, .004, .034), (s * .026, -.002, .018), (s * .004, 0, .002)], 3), .0036, LACE, n=4)
        t.tube(curve([(s * .003, 0, .002), (s * .012, .003, .024), (s * .016, -.012, .05), (s * .021, -.034, .062)], 3), .0032, LACE, n=5)
        t.rod((s * .0207, -.032, .0612), (s * .0225, -.045, .0655), .0036, BRASS, 6)
        b.tube(curve([(s * (xs - .021), hide(.106, PI * .7, .003)[1], .108), (s * .025, .07, .112), (0, .062, .118)], 4), .0034, LACE, n=5)
    # the grip: black calf, laced up like a boot
    G = curve([(0, -.054, .004), (0, -.085, -.006), (0, -.13, -.02), (0, -.17, -.032)], 5)
    def grip(q):
        strap(q, G, keys((0, .044), (.4, .037), (1, .039)), keys((0, .066), (.35, .05), (.75, .045), (1, .052)), CALF_K)
    cast(b, CALF_K, grip, voxel=.004, tris=330)
    for i in range(5):
        y = -.078 - .0165 * i
        z = -.0035 - (-.06 - y) * .31
        for s in (-1, 1):
            b.rod((s * .0193, y, z + .012), (s * .0193, y - .0145, z - .0165), .0021, LACE, 4)
            b.rod((s * .0193, y, z - .012), (s * .0193, y - .0145, z + .0085), .0021, LACE, 4)
    strap(b, [(0, -.165, -.0305), (0, -.176, -.0335)], keys((0, .043), (1, .039)), keys((0, .056), (1, .051)), SOLE_R, k=12)
    trigger(b, .046, -.066, BRASS, BRASS_D, z1=.11, low=-.118)
    swirl(g.loose("x_ball"), (0, 0, 0), .3, [PEARL_R[0], PEARL_R[1], PEARL_R[0], PEARL_I[0], PEARL_I[3], PEARL_R[0], PEARL_R[1], PEARL_I[0]], n=24, rows=12, twist=1.5, wave=.3, tilt=(.3, .2), holes=CALF_K)
