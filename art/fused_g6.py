"""Five guns that stick: a road mender's cone and barrier, a porch full of flypaper, a steamroller, a treacle tart on its server and a barrel that has burst open."""
from fuse_lib import *

TAR = Mat("221d2b", .16, .3, edge="6a6286", rust=0, dirt=0, wear=.15, vary=.03)
GOLD = M("e2ab48", .3, .55, edge="ffeeb0")
SILVER = M("c6ced4", .26, .55, edge="ffffff")
STEEL_L = M("b4bec4", .32, .5, edge="f4f8fa")
WHITE = M("f4efe2", .42, 0, edge="ffffff", vary=.03)
RUBBER = M("2c3038", .75, 0, edge="59616c", vary=.04)


def sheet(m, rows, mat, mid, wrap=False, soft=60, double=False):
    """A skin through rows of points that looks away from mid (a point, or a line of points, one for each row). mat may be mat(i, j)"""
    k, by = len(rows[0]), {}
    vs = [Vector(p) for r in rows for p in r]
    mids = [Vector(q) for q in mid] if hasattr(mid[0], "__len__") else [Vector(mid)] * len(rows)
    s = 0
    fs = []
    for i in range(len(rows) - 1):
        for j in range(k if wrap else k - 1):
            q = (j + 1) % k
            f = (i * k + j, i * k + q, i * k + k + q, i * k + k + j)
            fs.append((i, j, f))
            n = (vs[f[2]] - vs[f[0]]).cross(vs[f[3]] - vs[f[1]])
            s += n.dot((vs[f[0]] + vs[f[2]]) / 2 - (mids[i] + mids[i + 1]) / 2)
    for i, j, f in fs:
        mt = mat(i, j) if callable(mat) else mat
        by.setdefault(id(mt), (mt, []))[1].append(f if s > 0 else f[::-1])
    for mt, F in by.values():
        used = sorted({v for q in F for v in q})
        no = {v: n for n, v in enumerate(used)}
        m.faces([tuple(vs[v]) for v in used], [tuple(no[v] for v in q) for q in F], mt, soft=soft, double=double)


def drip(m, x, y, z, L, r, mat=TAR, n=8):
    """One thick drop on its thread, hanging down from x, y, z"""
    m.lathe(x, y, z, [(0, -L), (r * .75, -L + r * .35), (r * 1.05, -L + r * 1.15), (r * .8, -L + r * 2.1), (r * .42, -L + r * 3.4), (r * .36, -L * .45), (r * .6, -L * .18), (r * 1.5, 0), (0, r * .5)], mat, n=n, soft=80)


def tack(m, z=.045, y=-.02, mat=GOLD, L=.036):
    """A slim curved trigger"""
    side_loft(m, line([(z + .001, y + .006), (z - .003, y - L * .3), (z - .002, y - L * .7), (z + .007, y - L)], 2), oval(.0048, .004, 6), mat)


def rounded(w, h, r, n=4):
    """Outline of a board with round corners"""
    o = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            q = math.radians(a + 90 * i / n)
            o.append((cx + r * cos(q), cy + r * sin(q)))
    return o


# ================================================================ Roadworks: a traffic cone lies on a trestle with its tip dipped in tar, a barrier with two lamps stands across it, a rock drill works inside
ORANGE = M("f2641e", .42, 0, edge="ffb27a", vary=.04)
ORANGE_D = M("c9480f", .5, 0, edge="ff9a5a", vary=.04)
SLATE = M("3f6f8c", .36, .25, edge="a8d6ea", vary=.03)
RED = M("d2342c", .38, 0, edge="ff8f80", vary=.03)
AMBER = Mat("ff9d1c", .2, 0, glow=.5, rust=0, dirt=0, wear=0, vary=0)
AMBER_D = Mat("e86a08", .2, 0, glow=.3, rust=0, dirt=0, wear=0, vary=0)
AY = .07  # height of the cone's axis


def cone_r(z):
    return .122 + (.036 - .122) * (z - .04) / .45


@fused("spiker+tarpot", muzzle=[0, AY, .65], L=dict(p=[0, .262, .06]), mag=[.05, .19, .02], off=[.14, .1, .02], act=[.03, .2, .04],
       junk=[[-.06, .02, -.15], [.1, .02, .16], [-.09, .11, .13]], flash=dict(kind="spit", col="#ffb84a", size=.45),
       fx=[dict(kind="glow", at=[.165, .335, .256], when="always", col="#ffa020", n=3), dict(kind="glow", at=[-.165, .335, .256], when="always", col="#ffa020", n=3), dict(kind="drip", at=[0, .0, .47], when="always", col="#17141c", n=2), dict(kind="smoke", at=[0, AY, .52], when="fire", col="#cfc6ba", n=4)])
def roadworks(g):
    b = g.body
    # the cone: rubber foot, orange skin, two white bands that stand a little proud
    b.prism(rounded(.262, .262, .036, 4), .024, ORANGE_D, y=AY, z=.022, axis="z", bev=.006)
    with b.at(0, AY, 0):
        for z0, z1, mt, up in ((.034, .15, ORANGE, 0), (.15, .235, WHITE, .0025), (.235, .3, ORANGE, 0), (.3, .35, WHITE, .0025), (.35, .5, ORANGE, 0)):
            p = [(cone_r(z0) + up, z0), (cone_r(z1) + up, z1)]
            if z0 < .04:
                p = [(.136, .033), (.131, .04), (.124, .05)] + p[1:]
            if up:
                p = [(cone_r(z0), z0)] + p + [(cone_r(z1), z1)]
            if z1 == .5:
                p += [(.03, .503), (.026, .49)]
            b.lathe(0, 0, 0, p, mt, n=26, axis="z", soft=40)
        # the tip has been dipped: thick tar with runs that hang lower underneath
        N = 26
        edge = [.415 - .02 * (.5 + .5 * sin(3 * a + .6)) - .045 * max(0, sin(2 * a + 2.2)) ** 2 - .03 * max(0, -cos(a)) for a in (2 * PI * j / N for j in range(N))]
        rows = []
        for t, up in ((0, -.001), (.03, .006), (.12, .0085), (.45, .007), (.8, .009), (1, .0085)):
            rows.append([(lambda a, z: Vector((sin(a), cos(a), 0)) * (cone_r(z) + up) + Z * z)(2 * PI * j / N, edge[j] + (.5 - edge[j]) * t) for j in range(N)])
        rows.append([Vector((sin(2 * PI * j / N) * .024, cos(2 * PI * j / N) * .024, .512)) for j in range(N)])
        sheet(b, rows, TAR, [(0, 0, .44 + .01 * i) for i in range(len(rows))], wrap=True, soft=80)
        drip(b, 0, -.036, .478, .115, .0125)
        drip(b, .012, -.04, .445, .052, .008)

    b.lathe(0, AY, .002, [(.05, 0), (.084, .0), (.088, .003), (.088, .009)], STEEL_L, n=22, axis="z", soft=30)
    for i in range(6):
        a = i * PI / 3 + PI / 6
        b.cyl(.071 * cos(a), AY + .071 * sin(a), -.004, .0075, .008, GOLD, n=6, axis="z")
    # the drill behind it: a finned cylinder that flows up into the handle and back into the grip
    def frame(t):
        t.cyl(0, AY, -.06, .056, .08, SLATE, n=20, axis="z")
        t.lathe(0, AY, -.175, [(0, 0), (.022, 0), (.04, .004), (.05, .02), (.05, .06), (.047, .11), (.05, .14), (0, .14)], SLATE, n=20, axis="z")
        for s in (-1, 1):
            loft(t, [(s * .03, AY + .03, -.05, .016, .016), (s * .06, .16, -.03, .0125, .015), (s * .062, .22, .02, .011, .013), (s * .05, .262, .06, .012, .012)], SLATE, n=10)
        t.rod((-.085, .262, .06), (.085, .262, .06), .0115, SLATE, 12)
        for z in (-.14, -.012):
            loft(t, [(0, AY - .035, z * .9, .017, .016), (0, .005, z, .012, .013), (0, -.02, z, .0135, .0135)], SLATE, n=10)
        t.rod((0, -.02, -.155), (0, -.02, .004), .0115, SLATE, 12)
    cast(b, SLATE, frame, voxel=.004, smooth=4, tris=1800)
    for i in range(4):
        b.lathe(0, AY, -.132 + i * .021, [(.036, 0), (.054, .0005), (.0565, .003), (.0565, .0065), (.054, .009), (.036, .0095)], SILVER, n=20, axis="z", soft=30)
    b.lathe(0, AY, -.19, [(0, 0), (.018, .001), (.024, .006), (.024, .018)], GOLD, n=12, axis="z")
    # rubber sleeves where the hands go
    for s in (-1, 1):
        with aim(b, (s * .014, .262, .06), (s * .11, .262, .06)):
            b.lathe(0, 0, 0, [(.0145, -.014), (.0175, -.006), (.0165, .02), (.0175, .045), (.0165, .07), (.0205, .088), (.018, .098), (0, .1)], RUBBER, n=12)
    with aim(b, (0, -.02, -.122), (0, -.02, -.03)):
        b.lathe(0, 0, 0, [(.013, 0), (.0185, .004), (.017, .02), (.0185, .036), (.017, .052), (.0185, .068), (.017, .084), (.0155, .096)], RUBBER, n=12)
    # air hose: from the back of the drill round below to the foot of the cone
    H = curve([(.0, AY, -.188), (.012, AY - .012, -.235), (.03, -.02, -.25), (.05, -.095, -.17), (.064, -.105, -.07), (.066, -.05, -.01), (.066, .0, .008)], 6)
    b.tube(H, .0095, RED, n=8)
    for q, d in ((H[2], Vector(H[3]) - Vector(H[1])), (H[-2], Y)):
        with aim(b, Vector(q) - d.normalized() * .012, Vector(q) + d.normalized() * .012):
            b.cyl(0, 0, 0, .0135, .024, GOLD, n=6, bev=.002)

    # the trestle: four splayed legs, iron straps, a plank across
    for s in (-1, 1):
        x = s * .122
        for z0, z1 in ((.222, .115), (.248, .355)):
            q = -.0075 if z1 < .2 else .0075
            b.beam((s * .118, .222, .236 + q), (s * .142, -.105, z1), .02, .0145, WHITE, bev=.003)
            b.beam((s * .1405, -.075, z1 + (.0085 if z1 < .2 else -.0085)), (s * .1425, -.112, z1), .0215, .0155, RED, bev=.003)
        b.cyl(s * .118 - .0145, .206, .236, .017, .029, GOLD, n=12, axis="x", bev=.002)
        b.box(s * .118, .205, .236, .016, .05, .036, SLATE, bev=.003)
        b.beam((s * .135, .0, .158), (s * .135, .0, .312), .008, .012, STEEL_D, bev=.002)
        b.rod((s * .08, AY - .012, .236), (s * .137, .0, .236), .006, STEEL_D, 8)
    p = g.part("plank", (0, .24, .236), dict(kind="swing", axis="x", angle=-.2, time=.3))
    with p.at(0, .022, .008, rx=-.36):
        W, Hh = .47, .082
        n = 7
        # stripes lean: the board is cut into slanted fields that share their edges
        k = .036
        xs = [-W / 2 + W * i / n for i in range(n + 1)]
        for i in range(n):
            a, c = xs[i], xs[i + 1]
            lo = (a - (k / 2 if i else 0), c - (k / 2 if i < n - 1 else 0))
            hi = (a + (k / 2 if i else 0), c + (k / 2 if i < n - 1 else 0))
            p.prism([(lo[0], -Hh / 2), (lo[1], -Hh / 2), (hi[1], Hh / 2), (hi[0], Hh / 2)], .014, RED if i % 2 == 0 else WHITE, axis="z", bev=0)
        for s in (-1, 1):
            p.box(s * (W / 2 + .001), -Hh / 2 - .002, 0, .012, Hh + .004, .019, GOLD, bev=.003)
            for y in (-.024, .024):
                for d in (-1, 1):
                    p.cyl(s * .118, y, d * .0065 if d > 0 else -.0105, .0065, .004, GOLD, n=8, axis="z")
    for s in (-1, 1):
        with p.at(s * .172, .095, .02):
            # bull's-eye lamp: a drum with a lens on both faces and a wire loop on top
            p.lathe(0, 0, -.026, [(.032, -.004), (.043, .0), (.045, .005), (.041, .009), (.041, .043), (.045, .047), (.043, .052), (.032, .056)], SLATE, n=20, axis="z", soft=40)
            for d in (1, -1):
                with p.at(0, 0, d * .026, ry=0 if d > 0 else PI):
                    p.lathe(0, 0, 0, [(.034, 0), (.032, .008), (.022, .0155), (.01, .019), (0, .0195)], AMBER, n=16, axis="z", soft=80)
                    for q in (.012, .023):
                        p.torus(0, 0, .0135 if q > .02 else .0175, q, .0016, AMBER_D, n=14, k=3, axis="z")
            p.cyl(0, -.052, 0, .012, .016, GOLD, n=10)
            p.tube(curve([(-.022, .034, 0), (-.018, .058, 0), (.0, .066, 0), (.018, .058, 0), (.022, .034, 0)], 3), .0034, SLATE, n=5)

    # the drill steel
    c = g.part("steel", (0, AY, .5), dict(kind="slide", by=[0, 0, .075], back=.12))
    c.cyl(0, 0, -.09, .0165, .15, STEEL_L, n=6, axis="z", bev=.002)
    c.torus(0, 0, .03, .0195, .0055, GOLD, n=12, k=5, axis="z")
    q = [(.0165, .0145, .055), (.024, .017, .075), (.026, .0115, .12), (.027, .0015, .165)]
    solid(c, [(u * w, v * h, z) for w, h, z in q for u, v in ((-1, 1), (1, 1), (1, -1), (-1, -1))], [(0, 1, 2, 3), (12, 13, 14, 15)] + [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(3) for j in range(4)], SILVER, 30, .0015)
    # the throttle under the handle and a little air gauge on the drill
    v = g.part("throttle", (0, .245, .078), dict(kind="swing", axis="x", angle=.35, time=.2))
    v.prism(rounded(.15, .014, .006, 2), .006, GOLD, axis="z", bev=.0015)
    boss(b, .054, AY + .005, -.028, [(.021, -.01), (.021, .006), (.0235, .008), (.0235, .011), (.019, .012)], GOLD)
    boss(b, .054, AY + .005, -.028, [(.019, .0105), (0, .011)], WHITE)
    b.beam((.0655, AY - .001, -.032), (.0655, AY + .017, -.018), .001, .003, RED, bev=0)

    t = g.loose("x_tar")
    # a lump of tar with somebody's small cone still standing in it
    t.ball(0, 0, 0, .15, TAR, sub=2, bump=.45, bs=1.6, s=(1, .85, 1.12))
    t.ball(.05, .02, -.17, .065, TAR, sub=1, bump=.4)
    t.ball(-.03, -.02, -.26, .034, TAR, sub=1)
    with t.at(.01, .09, .03, rx=.35, rz=-.2):
        for z0, z1, mt in ((0, .07, ORANGE), (.07, .12, WHITE), (.12, .19, ORANGE)):
            f = lambda q: .068 - .05 * q / .19
            t.lathe(0, 0, 0, [(f(z0), z0), (f(z1), z1)] + ([(0, z1)] if z1 > .18 else []), mt, n=12)
        t.box(0, -.008, 0, .17, .02, .17, ORANGE_D, bev=.006)


# ================================================================ Flypaper: a sticky ribbon winds out of its tin round the barrel, behind it a little screen door on a sprung hinge
BOTTLE = M("1f6b4a", .3, .1, edge="86d8ae", vary=.03)
BOTTLE_D = M("154a36", .4, .1, edge="5fae88", vary=.03)
PAINT = M("f3f1e6", .4, 0, edge="ffffff", vary=.03)
PAINT_D = M("cdd3c6", .5, 0, edge="ffffff", vary=.03)
HONEY = Mat("e07f0c", .12, 0, glow=.13, rust=0, dirt=0, wear=0, vary=.05, scale=9)
HONEY_L = Mat("f7a01e", .1, 0, glow=.2, rust=0, dirt=0, wear=0, vary=.05, scale=9)
HONEY_D = Mat("8a4308", .2, 0, glow=.05, rust=0, dirt=0, wear=0, vary=.05)
MESH = M("5f8f7c", .5, .2, edge="b9e2d2", vary=.02)
FLY = M("20323a", .25, .35, edge="7fd6d0", vary=.1)
WING = Mat("dcefF0", .15, 0, glow=.12, rust=0, dirt=0, wear=0, vary=0)
THREADR = M("d8362f", .7, 0, edge="ff9a8a")


def paper(m, path, sides, w, th=.0032):
    """A sticky ribbon along a path; sides: which way its width runs at each point. Lighter in the middle, where the lamp shines through"""
    P, S, N = [Vector(p) for p in path], [Vector(s).normalized() for s in sides], len(path)
    w = _fnw(w)
    top, bot, a, b = [], [], [], []
    for i, p in enumerate(P):
        t = (P[min(N - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        s = (S[i] - t * S[i].dot(t)).normalized()
        n = t.cross(s) * th / 2
        W = w(i / (N - 1)) / 2
        r = [p + s * W * u for u in (-1, -.55, .55, 1)]
        top.append([q + n for q in r])
        bot.append([q - n for q in r])
    pick = lambda i, j: HONEY_L if j == 1 else HONEY
    for rows, o in ((top, bot), (bot, top)):
        sheet(m, rows, pick, [r[1] for r in o], soft=60)
    for k in (0, 3):
        rows = [[u[k], v[k]] for u, v in zip(top, bot)]
        sheet(m, rows, HONEY_D, [(u[1] + u[2]) / 2 for u in top], soft=60)
    for k in (0, N - 1):
        m.faces([tuple(q) for q in top[k]] + [tuple(q) for q in bot[k]], [(0, 1, 2, 3, 7, 6, 5, 4)], HONEY_D, double=True)


def sqrt_(v):
    return max(0., v) ** .5


def _fnw(v):
    return v if callable(v) else (lambda t: v)


def coil(R, z0, z1, turns, per=16, a0=0.):
    """Points of a spiral round Z and which way the ribbon's width runs there"""
    N = int(turns * per)
    return [(R(i / N) * cos(a0 + 2 * PI * i / per), R(i / N) * sin(a0 + 2 * PI * i / per), z0 + (z1 - z0) * i / N) for i in range(N + 1)]


def fly(m, p, out, turn=0., s=1.):
    """A fly that will not be leaving. out: the way its back looks"""
    with aim(m, p, Vector(p) + Vector(out), roll=turn):
        with m.at(0, 0, 0, s=s):
            m.ball(0, .006, -.006, .0085, FLY, sub=1, s=(.85, .8, 1.35))
            m.ball(0, .0075, .0065, .006, FLY, sub=1)
            for q in (-1, 1):
                m.ball(q * .0034, .009, .0105, .0032, THREADR, sub=0)
                v = [(q * .002, .013, .001), (q * .013, .016, -.01), (q * .012, .016, -.021), (q * .004, .0145, -.019)]
                m.faces(v, [(0, 1, 2, 3)], WING, double=True)
                for k in (-1, 0, 1):
                    m.rod((q * .004, .005, k * .005), (q * .013, .0005, k * .009), .0011, FLY, 3)


TY = .066  # height of the barrel's axis


@fused("tarpot+wiregun", muzzle=[0, TY, .56], L=dict(p=[0, -.012, .16]), mag=[.05, TY + .02, .15], off=[.17, .06, .06], act=[.03, .13, -.06], turn=.02, item=["spool", .16],
       junk=[[.0, .0, -.12], [-.062, .07, .13], [0, .012, .06]], flash=dict(kind="ring", col="#ffc860", size=.4), line="#ffb83c",
       fx=[dict(kind="drip", at=[0, -.04, .5], when="always", col="#ffb030", n=1), dict(kind="glow", at=[0, TY, .4], when="fire", col="#ffc860", n=5)])
def flypaper(g):
    b = g.body
    # white porch timber: a sill, a fretwork bracket down to the grip, a post for the hinge
    def fret(t):
        t.prism(line([(-.125, .02), (-.128, .045), (.0, .044), (.2, .044), (.205, .02), (.16, .012), (.1, .014), (.07, .0), (.04, -.012), (.0, -.014), (-.045, -.004), (-.08, .014), (-.125, .02)], 4)[:-1], .026, PAINT, axis="x", bev=.004)
    def holes(t):
        t.cyl(-.03, .023, .038, .0095, .06, PAINT, n=14, axis="x")
        t.cyl(-.03, .021, .066, .006, .06, PAINT, n=12, axis="x")
        t.cyl(-.03, .025, -.06, .0075, .06, PAINT, n=12, axis="x")
    cut(b, PAINT, fret, holes, bev=.002)
    b.lathe(0, .03, .092, [(.013, 0), (.0155, .012), (.0155, .03), (.011, .036), (.0095, .05), (.0125, .09), (.0095, .14), (.0145, .152), (.0145, .186), (.017, .19), (.017, .196), (.007, .2), (.006, .206), (.0135, .216), (.0145, .224), (.009, .233), (0, .235)], PAINT, n=14)
    b.torus(0, .222, .092, .0152, .0028, GOLD, n=14, k=5)
    # grip: a turned porch post in green with a china knob
    with aim(b, (0, .004, .002), (0, -.12, -.026)):
        b.lathe(0, 0, 0, [(.016, -.012), (.018, .0), (.0165, .01), (.0145, .016), (.0195, .026), (.0215, .046), (.0205, .068), (.0165, .088), (.0145, .094), (.0195, .1), (.0195, .107), (.012, .11)], BOTTLE, n=16)
        for h, r in ((.013, .0163), (.0915, .0163)):
            b.torus(0, h, 0, r, .003, GOLD, n=14, k=5)
        b.ball(0, .118, 0, .0165, PORCELAIN, sub=2, s=(1, .75, 1))
    # trigger: the hook of a screen door latch in its eye
    b.tube(curve([(0, .008, .04), (0, -.012, .042), (0, -.028, .038), (0, -.038, .046), (0, -.034, .054)], 4), .0036, GOLD, n=6)
    b.tube(curve([(0, .012, .1), (0, -.02, .102), (0, -.05, .085), (0, -.058, .055), (0, -.05, .028), (0, -.04, .018)], 4), .0042, PAINT, n=6)

    # the tin
    with b.at(0, TY, 0):
        b.lathe(0, 0, .108, [(0, 0), (.046, 0), (.05, .003), (.05, .012), (.0535, .014), (.0535, .018), (.051, .02)], BOTTLE_D, n=26, axis="z", soft=35)
        b.lathe(0, 0, .128, [(.051, 0), (.051, .05)], BOTTLE, n=26, axis="z")
        b.lathe(0, 0, .178, [(.051, 0), (.0545, .002), (.0545, .007), (.0515, .01), (.042, .0105), (.04, .002), (.036, -.012), (.0, -.013)], GOLD, n=26, axis="z", soft=35)
        for z in (.1335, .173):
            b.torus(0, 0, z, .0512, .0016, GOLD, n=26, k=4, axis="z")
        # label: a cream oval with a fly on it, on both sides
        for s in (-1, 1):
            o = [(.019 * cos(a), .026 * sin(a)) for a in (2 * PI * i / 18 for i in range(18))]
            rows = [[Vector((s * sqrt_(.0522 ** 2 - (k * y) ** 2), k * y, .153 + k * z)) for z, y in o] for k in (.02, .5, 1)]
            sheet(b, rows, CREAM, (0, 0, .153), wrap=True)
            fly(b, (s * .0505, .003, .153), (s, 0, 0), turn=0, s=1.0)
    # the spindle it is pulled out along
    b.cyl(0, TY, .165, .0085, .375, PAINT, n=12, axis="z")
    b.lathe(0, TY, .52, [(.009, 0), (.0165, .004), (.019, .012), (.0165, .02), (.0125, .026), (.0185, .036), (.0175, .044), (.0115, .045), (.011, .03), (0, .03)], GOLD, n=16, axis="z")

    # the ribbon turns as it pays out
    r = g.part("ribbon", (0, TY, 0), dict(kind="spin", axis="z", idle=.05, fire=1.6))
    R = lambda t: .03 + .078 * t ** .8
    c = coil(R, .185, .50, 4.0, 15, PI / 2)
    paper(r, c, [Z + Vector((cos(PI / 2 + 2 * PI * i / 15), sin(PI / 2 + 2 * PI * i / 15), 0)) * .35 for i in range(len(c))], keys((0, .03), (.2, .046), (.86, .05), (1, .012)))
    for i, q in ((29, .4), (40, 2.2), (52, 1.2)):
        p = Vector(c[i])
        o = Vector((p.x, p.y, 0)).normalized()
        fly(r, p + o * .003, o - Z * .3, q, 1.15)

    # a loose end hangs in curls, the lid of the tin still on it by its red thread
    def tail(m, turns, L, R0, w, a0=0., lid=False):
        N = int(turns * 13)
        path = [(0, 0, 0)] + [(R0 * (1 - .35 * i / N) * sin(2 * PI * i / 13 + a0) - R0 * sin(a0), -L * (i + 1) / N, R0 * (1 - .35 * i / N) * cos(2 * PI * i / 13 + a0) - R0 * cos(a0)) for i in range(N)]
        paper(m, path, [Y] * len(path), w)
        return Vector(path[-1])
    t = g.part("tail", (0, TY - .015, .533), dict(kind="lag", axis="x", angle=.35))
    e = tail(t, 2.6, .185, .034, .04)
    fly(t, e + Vector((.004, .01, .012)), (.2, .1, 1), .5, 1.)
    t.tube(curve([e, e + Vector((.004, -.02, .004)), e + Vector((0, -.034, 0))], 3), .0018, THREADR, n=4)
    with t.at(e.x, e.y - .062, e.z, rz=.25):
        t.lathe(0, 0, -.006, [(0, 0), (.027, 0), (.03, .003), (.03, .011), (.027, .012), (.025, .004), (0, .004)], BOTTLE, n=18, axis="z", soft=35)
        t.torus(0, .031, 0, .005, .0016, GOLD, n=8, k=4, axis="z")

    # the door: frame, middle rail, corner fretwork and wire gauze
    d = g.part("door", (0, .05, .073), dict(kind="swing", axis="y", angle=.5, time=.45, also=dict(kind="open", axis="y", angle=.5, when="reload")))
    W, H = .185, .165
    def panel(q):
        q.prism(line([(-W, 0), (0, 0)], 1) + [(0, H - .01)] + [(-W / 2 + W / 2 * cos(a), H - .01 + .034 * sin(a)) for a in (PI * i / 14 for i in range(1, 14))] + [(-W, H - .01)], .016, PAINT, axis="x", bev=.002)
    def gaps(q):
        i, k = .02, .07
        q.prism([(-W + i, i), (-i, i), (-i, k - .008), (-W + i, k - .008)], .05, PAINT, axis="x", bev=0)
        q.prism([(-W + i, k + .008), (-i, k + .008), (-i, H - .014)] + [(-W / 2 + (W / 2 - i) * cos(a), H - .014 + .03 * sin(a)) for a in (PI * j / 12 for j in range(1, 12))] + [(-W + i, H - .014)], .05, PAINT, axis="x", bev=0)
    cut(d, PAINT, panel, gaps, bev=.0018)
    top = lambda z: H - .012 + .03 * max(0, 1 - ((z + W / 2) / (W / 2 - .018)) ** 2) ** .5
    for k in range(9):
        z = -W + .03 + k * (W - .06) / 8
        for x, y0, y1 in ((0, .018, .064), (0, .076, top(z) + .003)):
            d.rod((x, y0, z), (x, y1, z), .0012, MESH, 3)
    for k in range(9):
        y = .031 + k * .0165
        if abs(y - .07) > .009:
            d.rod((0, y, -W + .016), (0, y, -.016), .0012, MESH, 3)
    for s, z in ((1, -W + .02), (-1, -.02)):  # quarter-round brackets with a spoke
        a = [Vector((0, .062 - .034 * (1 - cos(q)), z + s * .034 * (1 - sin(q)))) for q in (PI / 2 * i / 6 for i in range(7))]
        d.tube([p + Vector((0, 0, 0)) for p in a], .0032, PAINT, n=5)
    # push plate, knob, and a fly that has got as far as the gauze
    d.box(0, .055, -W + .01, .0185, .032, .013, GOLD, bev=.002)
    for s in (-1, 1):
        boss(d, s * .009, .071, -W + .01, [(.004, 0), (.004, .007), (.0085, .011), (.009, .015), (.006, .0195), (0, .02)], PORCELAIN, s, n=12)
        fly(d, (s * .002, .125, -.075), (s, 0, 0), 1.2 + s, 1.25)
    for y in (.02, H - .025):
        d.cyl(0, y, .004, .0062, .026, GOLD, n=8)
    # the long spring that slams it
    with aim(d, (.0135, .038, -W + .034), (.0135, .102, -.004)) as L:
        spring(d, .0052, .0014, L, 11, SILVER, seg=6, n=3)

    q = g.loose("x_peg")
    # a curl of the paper on a tack
    q.lathe(0, 0, 0, [(0, 0), (.012, .05), (.016, .12)], SILVER, n=6)
    q.lathe(0, .12, 0, [(.045, 0), (.05, .012), (.03, .022), (.024, .05), (.038, .062), (.036, .074), (0, .078)], BOTTLE, n=10)
    N = 40
    path = [((.03 + .085 * sin(PI * min(1, i / N * 1.1)) ** .8) * cos(2 * PI * i / 13), .17 + .4 * i / N, (.03 + .085 * sin(PI * min(1, i / N * 1.1)) ** .8) * sin(2 * PI * i / 13)) for i in range(N + 1)]
    paper(q, path, [Y] * len(path), .085, .008)
    fly(q, Vector(path[17]) + Vector((path[17][0], 0, path[17][2])).normalized() * .006, (path[17][0], 0, path[17][2]), .4, 3.2)


# ================================================================ Steamroller: a huge smooth drum in a fork before a maroon boiler, a fringed canopy with a steel ball for a driver
MAROON = M("8c1f3a", .3, .1, edge="ec7f96", vary=.03)
MAROON_D = M("5c1428", .4, .1, edge="b9546c", vary=.03)
PETROL = M("17706e", .5, 0, edge="7fd6cc", vary=.03)
CANVASC = M("f3e6c4", .6, 0, edge="ffffff", vary=.03)
IRON = M("34383f", .45, .35, edge="8b949c", vary=.03)
DRUM = M("aeb9bf", .28, .5, edge="f4fafc", vary=.04)


def round_ball(m, r, mat, n=18, k=10):
    m.lathe(0, 0, 0, [(r * sin(PI * i / k), -r * cos(PI * i / k)) for i in range(k + 1)], mat, n=n, soft=80)


def tar_band(m, r, tilt, w, seed=0., n=22):
    """A streak of tar rolled right round a ball"""
    with m.at(0, 0, 0, rx=tilt[0], rz=tilt[1]):
        rows = []
        for i in range(n):
            a = 2 * PI * i / n
            u = w * (.62 + .38 * sin(2 * a + seed)) * (.8 + .3 * sin(5 * a + seed * 2))
            o = .12 * sin(a + seed)
            rows.append([Vector((cos(h) * sin(a), sin(h), cos(h) * cos(a))) * r * k for h, k in ((o - u, .998), (o - u * .6, 1.03), (o + u * .6, 1.03), (o + u, .998))])
        rows.append(rows[0])
        sheet(m, rows, TAR, (0, 0, 0), soft=70)


def roller_ball(m, r, n=18, k=10, w=22):
    round_ball(m, r, DRUM, n, k)
    tar_band(m, r, (.35, .5), .24, .4, w)
    tar_band(m, r, (1.5, -.3), .15, 2.1, w)


DY, DZ, DR, DW = .012, .415, .122, .25  # the drum: height, place ahead, radius, width
BY3 = .098


@fused("kegler+tarpot", muzzle=[0, .13, .52], R=dict(p=[0, -.1, 0]), L=dict(p=[0, -.055, .2]), mag=[.075, .17, -.03], off=[.17, .08, .0], act=[.115, .16, .13], back=[.115, .13, .06], item=["x_ball", .19],
       junk=[[-.075, .12, .16], [-.062, .03, .06], [.0, .075, -.135]], flash=dict(kind="ring", col="#e8e2d8", size=.6),
       fx=[dict(kind="smoke", at=[0, .34, .285], when="always", col="#d8d2c8", n=2), dict(kind="steam", at=[0, .34, .285], when="fire", col="#ffffff", n=7), dict(kind="drip", at=[0, -.06, .275], when="always", col="#17141c", n=2)])
def steamroller(g):
    b = g.body
    # boiler with its bands, smokebox and door
    b.lathe(0, BY3, 0, [(.06, .03), (.066, .034), (.066, .245)], MAROON, n=24, axis="z")
    b.lathe(0, BY3, 0, [(.066, .243), (.0705, .245), (.0705, .315), (.066, .322), (.05, .325), (0, .325)], IRON, n=24, axis="z", soft=40)
    for z in (.075, .157, .236):
        b.lathe(0, BY3, z, [(.065, 0), (.069, .002), (.069, .009), (.065, .011)], GOLD, n=22, axis="z", soft=40)
    b.lathe(0, BY3, .3245, [(.046, 0), (.046, .003), (.036, .009), (.012, .013), (0, .013)], MAROON, n=20, axis="z", soft=60)
    b.torus(0, BY3, .327, .046, .003, GOLD, n=20, k=4, axis="z")
    b.rod((-.014, BY3 - .012, .342), (.014, BY3 + .012, .342), .003, GOLD, 6)
    # chimney with a crown
    b.lathe(0, 0, .285, [(.034, BY3 + .055), (.032, BY3 + .072), (.024, BY3 + .082), (.0205, .2), (.0215, .292)], IRON, n=18, soft=50)
    b.lathe(0, 0, .285, [(.0215, .286), (.0265, .291), (.0255, .302), (.028, .318), (.038, .334), (.036, .338), (.024, .32), (.018, .3), (0, .3)], GOLD, n=18, soft=40)
    b.lathe(0, 0, .285, [(.0325, .172), (.0345, .175), (.0325, .179)], GOLD, n=18)
    # chassis: one casting from the driver's box to the grip, the tank below
    def chassis(t):
        t.prism(rounded(.2, .1, .02, 3), .125, MAROON, x=0, y=.052, z=-.035, axis="x", bev=.004)
        t.prism(line([(-.13, .09), (-.13, .02), (-.05, -.012), (-.028, -.035), (.03, -.038), (.052, -.012), (.12, .0), (.27, .03), (.27, .06), (.05, .07)], 3), .062, MAROON, axis="x", bev=.004)
    cast(b, MAROON, chassis, voxel=.0045, smooth=4, tris=620, soft=40)
    for s in (-1, 1):  # gold line on the driver's box
        o = [(z - .035, y + .056) for z, y in rounded(.165, .066, .012, 1)]
        b.tube([(s * .0615, y, z) for z, y in o], .0016, GOLD, n=3, closed=True)
    # tar tank under the boiler, lagged in wood where the left hand goes
    b.lathe(0, -.012, .115, [(0, 0), (.026, .001), (.032, .008), (.034, .02), (.034, .025)], IRON, n=16, axis="z")
    b.lathe(0, -.012, .14, [(.034, 0), (.0385, .002), (.0385, .108), (.034, .11)], WALNUT, n=14, axis="z", soft=20)
    b.lathe(0, -.012, .248, [(.034, 0), (.034, .012), (.027, .02), (0, .022)], IRON, n=16, axis="z")
    for z in (.143, .24):
        b.torus(0, -.012, z + .002, .0385, .003, GOLD, n=14, k=3, axis="z")
    b.cyl(-.1, -.03, .278, .0095, .2, GOLD, n=10, axis="x", bev=.002)
    for x, L, r in ((-.08, .05, .0085), (.0, .07, .0095), (.08, .04, .0085)):
        b.cyl(x, -.045, .278, .0072, .012, GOLD, n=6)
        drip(b, x, -.043, .278, L, r, n=6)
    b.tube(curve([(0, -.012, .262), (0, -.018, .274), (0, -.03, .278)], 3), .008, GOLD, n=6)
    # grip: petrol leather between brass ferrules
    with aim(b, (0, -.028, .003), (0, -.166, -.024)):
        b.lathe(0, 0, 0, [(.021, .0), (.024, .004), (.024, .012), (.019, .015)], GOLD, n=16, soft=40)
        b.lathe(0, 0, 0, [(.0185, .014)] + [(.0202 + (.0022 if i % 2 else 0) + .002 * sin(PI * i / 8), .019 + i * .0118) for i in range(9)] + [(.018, .118)], PETROL, n=14, soft=60)
        b.lathe(0, 0, 0, [(.0185, .116), (.0245, .12), (.0265, .13), (.022, .138), (0, .14)], GOLD, n=16, soft=40)
    tack(b, .046, -.034, GOLD, .042)
    side_loft(b, line([(.1, -.02), (.102, -.05), (.084, -.09), (.05, -.098), (.024, -.09)], 3), oval(.006, .0036, 6), IRON)

    # the fork: a head over the drum and two arms down to the axle
    def fork(t):
        loft(t, [(0, BY3 + .05, .315, .036, .02), (0, .158, .345, .04, .017), (0, .163, .385, .05, .015), (0, .16, .415, .055, .0135)], IRON, n=12)
        for s in (-1, 1):
            loft(t, [(s * .03, .16, .415, .014, .024), (s * .1, .158, .415, .014, .022), (s * .143, .135, .415, .012, .02), (s * .15, .08, .415, .0085, .017), (s * .15, .012, .415, .009, .02)], IRON, n=10)
            t.cyl(s * .15 - .009, DY, DZ, .026, .018, IRON, n=16, axis="x")
    cast(b, IRON, fork, voxel=.0045, smooth=4, tris=680)
    b.lathe(0, .165, .385, [(.022, 0), (.024, .006), (.018, .012), (.008, .016), (.007, .022), (0, .026)], GOLD, n=14)
    mirror(lambda s: boss(b, s * .158, DY, DZ, [(.017, 0), (.017, .005), (.011, .009), (0, .0105)], GOLD, s, n=14))

    d = g.part("drum", (0, DY, DZ), dict(kind="spin", axis="x", idle=.06, fire=1.4))
    n = 26
    for s in (-1, 1):
        d.lathe(s * .0025 if s > 0 else -DW / 2, 0, 0, ([(DR - .006, 0), (DR, .003), (DR, DW / 2 - .008), (DR - .006, DW / 2 - .003)] if s > 0 else [(DR - .006, 0), (DR, .005), (DR, DW / 2 - .0055), (DR - .006, DW / 2 - .0025)]), DRUM, n=n, axis="x", soft=30)
        boss(d, s * (DW / 2 - .02), 0, 0, [(DR - .002, .0175), (DR - .018, .017), (DR - .022, .0)], GOLD, s, n=n)
        boss(d, s * (DW / 2 - .02), 0, 0, [(DR - .012, .0), (0, .002)], MAROON, s, n=20)
        for i in range(8):
            a = i * PI / 4
            c, q = cos(a), sin(a)
            x = s * (DW / 2 - .0135)
            d.beam((x, q * .02, c * .02), (x, q * (DR - .018), c * (DR - .018)), .009, .015, CANVASC, bev=0)
        boss(d, s * (DW / 2 - .02), 0, 0, [(.03, 0), (.03, .012), (.024, .018), (0, .018)], GOLD, s, n=14)
    d.cyl(-.004, 0, 0, DR - .005, .008, IRON, n=n, cap=False, axis="x")
    # tar it has picked up: one long streak round each half
    for x0, w, sd in ((.062, .03, .3), (-.07, .021, 2.4)):
        rows = []
        for i in range(21):
            a = sd + 4.4 * i / 20
            u = w * sin(PI * i / 20) ** .45 * (.75 + .25 * sin(i * 1.7 + sd)) + .0005
            c = x0 + .012 * sin(i * .8 + sd)
            rows.append([Vector((c + k * u, (DR + h) * sin(a), (DR + h) * cos(a))) for k, h in ((-1, .0004), (-.7, .0035), (.7, .0035), (1, .0004))])
        sheet(d, rows, TAR, (0, 0, 0), soft=70)

    # rear wheels
    w = g.part("wheels", (0, .032, -.045), dict(kind="spin", axis="x", idle=.05, fire=1.2))
    for s in (-1, 1):
        x = s * .102
        w.lathe(x - .017, 0, 0, [(.09, 0), (.095, .003), (.095, .031), (.09, .034)], DRUM, n=22, axis="x", soft=30)
        w.lathe(x - .013, 0, 0, [(.0905, .03), (.077, .024), (.077, .002), (.0905, -.004)], MAROON, n=22, axis="x")
        for i in range(10):
            a = 2 * PI * i / 10
            w.rod((x, .016 * sin(a), .016 * cos(a)), (x, .079 * sin(a), .079 * cos(a)), .005, GOLD, 4)
        w.lathe(x - .02, 0, 0, [(0, 0), (.018, .001), (.021, .02), (.018, .039), (0, .04)], MAROON, n=12, axis="x", soft=40)
        boss(w, x + s * .018, 0, 0, [(.0095, 0), (.0095, .005), (0, .007)], GOLD, s, n=10)
    w.cyl(-.1, 0, 0, .011, .2, IRON, n=8, axis="x")

    # flywheel on the left with its rod, crank box on the boiler
    b.prism(rounded(.07, .03, .008, 2), .04, MAROON, x=.0, y=BY3 + .072, z=.13, axis="x", bev=.003)
    b.lathe(-.045, BY3 + .072, .13, [(0, 0), (.0075, 0), (.0075, .13), (0, .13)], STEEL_L, n=10, axis="x")
    f = g.part("flywheel", (.09, BY3 + .072, .13), dict(kind="spin", axis="x", idle=.5, fire=5))
    f.lathe(-.009, 0, 0, [(.045, 0), (.055, .001), (.0565, .009), (.055, .017), (.045, .018), (.045, 0)], GOLD, n=20, axis="x", soft=30)
    for i in range(5):
        a = 2 * PI * i / 5
        P = [(0, r * sin(a + .5 * (r / .046) ** 2), r * cos(a + .5 * (r / .046) ** 2)) for r in (.008, .02, .034, .047)]
        f.tube(P, .0042, MAROON, n=5)
    f.cyl(-.012, 0, 0, .013, .024, MAROON, n=10, axis="x")
    b.cyl(-.06, BY3 + .05, .2, .017, .036, IRON, n=14, axis="z", cap=False)
    b.cyl(-.06, BY3 + .05, .196, .0185, .007, GOLD, n=14, axis="z", bev=.002)
    b.cyl(-.06, BY3 + .05, .233, .0185, .007, GOLD, n=14, axis="z", bev=.002)
    k = g.part("piston", (-.06, BY3 + .05, .2), dict(kind="slide", by=[0, 0, -.022], back=.12))
    k.rod((0, 0, 0), (0, 0, -.045), .0045, STEEL_L, 8)
    k.ball(0, 0, -.045, .0075, GOLD, sub=1)

    # canopy on four posts: arched canvas with a scalloped fringe
    Z0, Z1, HW, top = -.115, .105, .118, .262
    for s in (-1, 1):
        for z in (Z0 + .02, Z1 - .012):
            b.lathe(s * .056 if z < 0 else s * .056, .085 if z < 0 else BY3 + .03, z, [(.008, 0), (.0045, .006), (.0045, top - .02 - (.085 if z < 0 else BY3 + .03)), (.007, top - .014 - (.085 if z < 0 else BY3 + .03))], GOLD, n=6)
    arch = lambda x: top - .02 + .026 * (1 - (x / HW) ** 2)
    xs = [HW * (-1 + 2 * j / 12) for j in range(13)]
    zz = [Z0 + (Z1 - Z0) * i / 4 for i in range(5)]
    stripe = lambda i, j: CANVASC if (j // 2) % 2 == 0 else PETROL
    sheet(b, [[(x, arch(x) + .004, z) for x in xs] for z in zz], stripe, [(0, 0, z) for z in zz], soft=60)
    sheet(b, [[(x, arch(x) - .004, z) for x in xs] for z in zz[::2]], CANVASC, [(0, 1, z) for z in zz[::2]], soft=60)
    rim = [(x, arch(x), Z0) for x in xs] + [(HW, arch(HW), z) for z in zz[1:-1]] + [(x, arch(x), Z1) for x in xs[::-1]] + [(-HW, arch(HW), z) for z in zz[1:-1][::-1]]
    b.tube(rim, .0066, GOLD, n=4, closed=True)
    # fringe: scallops round the edge, by turns cream and petrol
    def scal(a, c, mt, out):
        a, c = Vector(a), Vector(c)
        P = [a + (c - a) * (1 - cos(PI * q / 6)) / 2 - Y * (.028 * sin(PI * q / 6) ** .7) for q in range(7)]
        P = [a] + P[1:-1] + [c]
        for e in (1, -1):
            v = [tuple(p + Vector(out) * .0012 * e) for p in P]
            b.faces(v, [tuple(range(7))], mt, double=True) if e > 0 else None
    for i in range(12):
        for z, o in ((Z0, (0, 0, -1)), (Z1, (0, 0, 1))):
            if i % 2 == 0:
                scal((xs[i], arch(xs[i]), z), (xs[i + 2], arch(xs[i + 2]), z), CANVASC if i % 4 == 0 else PETROL, o)
    for s in (-1, 1):
        for i in range(5):
            u = (Z1 - Z0) / 5
            scal((s * HW, arch(HW), Z0 + i * u), (s * HW, arch(HW), Z0 + i * u + u), PETROL if i % 2 == 0 else CANVASC, (s, 0, 0))

    # the driver: the ball in its brass seat
    q = g.part("ball", (0, .163, -.03), dict(kind="drop", by=[.16, .025, .0], also=dict(kind="beat", size=.02)))
    roller_ball(q, .056, 16, 8, 15)
    b.lathe(0, .1, -.03, [(.05, 0), (.043, .018), (.051, .03), (.052, .035), (.04, .024)], GOLD, n=16, soft=40)

    roller_ball(g.loose("x_ball"), .3, 22, 12)
    t = g.loose("x_tar")
    # a flattened pat of tar with a chip of the road in it
    t.ball(0, 0, 0, .15, TAR, sub=2, bump=.4, bs=1.8, s=(1.05, .8, 1.15))
    t.ball(-.05, .02, -.17, .06, TAR, sub=1, bump=.4)
    for x, y, z, r in ((.05, .09, .05, .05), (-.06, .08, .02, .038), (.0, .1, -.06, .04), (.1, .03, -.03, .035)):
        t.ball(x, y, z, r, DRUM, sub=1, bump=.5, bs=3)


# ================================================================ Treacle Tart: a lattice tart with a sharp crust turns on its stand, a silver server lifts the first slice out in front
CRUST = M("d98f33", .6, 0, edge="ffcf7c", vary=.12, scale=14)
CRUST_D = M("ac6420", .66, 0, edge="f0b458", vary=.12, scale=14)
CRUMB = M("f4d596", .8, 0, edge="fff0c4", vary=.08, scale=14)
TREACLE = Mat("4c1a0a", .1, .25, edge="b4561f", rust=0, dirt=0, wear=.2, vary=.06)
RASP = M("c22f5e", .28, .1, edge="ff9dbc", vary=.03)
RASP_D = M("8a1d42", .36, .1, edge="e0708f", vary=.03)
CHECK = [M("fbf3ee", .85, 0, edge="ffffff", vary=.03), M("f0a3b8", .85, 0, edge="ffd6e0", vary=.03), M("dd5f86", .85, 0, edge="ff9db8", vary=.03)]
MAPLE = M("e3b878", .5, 0, vary=.14, scale=9, streak=.2, edge="fff0cc")


def tart(m, r, a0, a1, teeth, lattice=4, h=1., k=5, step=3):
    """A tart round the middle of m, or the part of it from a0 to a1 (0 is ahead). The rim is pinched into teeth that lean one way"""
    full = a1 - a0 > 6.28
    n = teeth * 2
    A = [a0 + (a1 - a0) * (i - (.6 if i % 2 else 0) * (0 < i < n)) / n for i in range(n + 1)]
    P = [(.74, -.13, 0), (.9, .06, .02), (1.0, .11, .15), (.965, .19, .1), (.85, .165, .02), (.815, .07, 0)]
    pt = lambda i, q: Vector((sin(A[i]) * r * q[0] * (1 - (q[2] if i % 2 else 0)), r * q[1] * h - (.02 * r if i % 2 and q[2] > .05 else 0), cos(A[i]) * r * q[0] * (1 - (q[2] if i % 2 else 0))))
    rows = [[pt(i, q) for i in range(n + 1)] for q in P]
    mid = [(0, r * y * h, 0) for y in (0, -.1, .02, .0, -.2, .4)]
    core = [[Vector((sin(a), 0, cos(a))) * r * .9 + Y * r * .06 * h for a in A]] * len(rows)
    pick = lambda i, j: CRUST_D if i in (0, 2) else CRUST
    # outside and rim look away from the middle of the crust itself
    for i in range(len(rows) - 1):
        f, vs = [], [tuple(p) for p in rows[i]] + [tuple(p) for p in rows[i + 1]]
        for j in range(n):
            f.append((j, j + 1, n + 1 + j + 1, n + 1 + j))
        m.faces(vs, f, pick(i, 0), soft=38)
    # base and filling: glossy and a little domed
    c = 14 if full else max(4, int(14 * (a1 - a0) / 6.28))
    aa = [a0 + (a1 - a0) * i / c for i in range(c + 1)]
    m.faces([(0, r * P[0][1] * h, 0)] + [tuple(pt(i, P[0])) for i in range(n + 1)], [(0, i + 2, i + 1) for i in range(n)], CRUST_D)
    top = lambda q: r * (.075 + .035 * (1 - (q / .82) ** 2)) * h
    sheet(m, [[Vector((sin(a) * r * q, top(q), cos(a) * r * q)) for a in aa] for q in (.83, .55, .28, .001)], TREACLE, [(0, -1, 0)] * 4, soft=80)
    if not full:
        for a, s in ((a0, 1), (a1, -1)):
            d = Vector((sin(a), 0, cos(a)))
            V = lambda q: tuple(d * r * q[0] + Y * r * q[1] * h)
            m.faces([V(q) for q in P] + [V((.78, -.02)), V((.0, -.06)), V((0, -.13))], [(0, 1, 2, 3, 4, 5, 6, 7, 8)], CRUMB, double=True)
            m.faces([V((.815, .075)), V((.79, -.02)), V((0, -.06)), V((0, top(0) / r / h)), V((.4, top(.4) / r / h))], [(0, 1, 2, 3, 4)], TREACLE, double=True)
    # lattice, woven over and under
    for w in (0, 1):
        for g_ in range(lattice):
            o = (g_ - (lattice - 1) / 2) * 1.5 / lattice
            L = max(.0, .84 ** 2 - o * o) ** .5
            pts, run = [], []
            N = 26
            for i in range(N + 1):
                u = -L + 2 * L * i / N
                x, z = ((u - o) * .7071, (u + o) * .7071) if w == 0 else ((u + o) * .7071, (o - u) * .7071)
                a = math.atan2(x, z)
                a = a if a >= a0 - 1e-6 else a + 2 * PI
                q = (x * x + z * z) ** .5
                ok = full or (a0 + .05 / max(.05, q) * .3 < a < a1 - .05 / max(.05, q) * .3)
                if ok:
                    wv = .022 * cos(PI * lattice / 1.5 * u + PI * (lattice - 1) / 2 + PI * g_ + PI * w)
                    run.append(Vector((x * r, top(min(q, .82)) + r * (.03 + wv * (q < .7)) * h, z * r)))
                if (not ok or i == N) and run:
                    pts.append(run)
                    run = []
            for run in pts:
                if len(run) > 3:
                    q = run[::step] + ([run[-1]] if (len(run) - 1) % step else [])
                    strap(m, q, r * .115, r * .055 * h, CRUST, side=Y.cross(run[-1] - run[0]), k=k, sq=.8, soft=50)


TC, TT = Vector((0, .088, .30)), .27  # middle of the tart and how far it leans forward
GAP = .46


@fused("sawcaster+tarpot", muzzle=[0, .12, .6], L=dict(p=[0, -.02, .1]), mag=[.05, .13, .24], off=[.2, .08, .0], act=[.075, .075, -.035], back=[.075, .03, .0],
       junk=[[-.055, .04, -.06], [0, .068, .055], [-.05, .0, .2]], flash=dict(kind="bloom", col="#ffdca0", size=.45),
       fx=[dict(kind="drip", at=[.03, .02, .46], when="always", col="#3d1409", n=2), dict(kind="ember", at=[0, .13, .42], when="fire", col="#ffdc98", n=5)])
def treacle_tart(g):
    b = g.body
    # raspberry enamel: a yoke for the rolling pin, a neck, a foot under the tart
    def frame(t):
        loft(t, [(0, .036, -.07, .03, .026), (0, .03, -.02, .024, .03), (0, .022, .05, .021, .025), (0, .012, .12, .02, .017), (0, .012, .2, .024, .014), (0, .026, .3, .03, .016)], RASP, n=14)
        for s in (-1, 1):
            loft(t, [(s * .012, .036, -.05, .016, .02), (s * .06, .042, -.075, .013, .016), (s * .096, .052, -.105, .0095, .015), (s * .098, .058, -.135, .009, .016)], RASP, n=10)
            t.cyl(s * .098 - .009, .058, -.135, .021, .018, RASP, n=16, axis="x")
        loft(t, [(0, .02, .004, .019, .026), (0, -.01, .0, .0175, .021), (0, -.03, -.003, .016, .019)], RASP, n=12)
        t.cyl(0, .02, .3, .05, .02, RASP, n=20)
    cast(b, RASP, frame, voxel=.0045, smooth=5, tris=1500)
    mirror(lambda s: boss(b, s * .106, .058, -.135, [(.0165, 0), (.0165, .003), (.012, .006), (.012, .004)], GOLD, s, n=16))
    # the grip is bound in a checked cloth, knotted at the back
    with aim(b, (0, -.012, -.001), (0, -.125, -.027)):
        R = [(.0, .0215), (.01, .0205), (.025, .0195), (.04, .0205), (.055, .022), (.07, .0225), (.085, .0215), (.098, .022), (.108, .0245), (.113, .02), (.113, .0001)]
        n = 16
        rows = [[Vector((r * .92 * (1 + .035 * (j % 2)) * sin(2 * PI * j / n), h, r * 1.1 * (1 + .035 * (j % 2)) * cos(2 * PI * j / n))) for j in range(n)] for h, r in R]
        sheet(b, rows, lambda i, j: CHECK[(i % 2) + (j // 1 % 2)], [(0, h, 0) for h, r in R], wrap=True, soft=60)
        b.torus(0, .001, 0, .0215, .0042, CHECK[2], n=14, k=5)
    b.ball(0, -.006, -.03, .0125, CHECK[1], sub=1, s=(1.1, .9, .9))
    for s, dy in ((-1, .012), (1, -.02)):
        a = Vector((s * .004, -.006, -.034))
        rows = []
        for u in (0, .33, .66, 1):
            c = a + Vector((s * .03 * u, dy * u + .02 * u * (1 - u), -.05 * u))
            w = .005 + .034 * u ** .8
            rows.append([c + Vector((s * .009 * sin(k * 2.4) * u, (k - 1.5) / 1.5 * w * .6, -.004 * (k % 2) * u)) for k in range(4)])
        sheet(b, rows, lambda i, j: CHECK[(i % 2) + (j % 2)], [r[0] - X for r in rows], soft=60, double=True)
    tack(b, .046, -.004, SILVER, .036)
    side_loft(b, line([(.1, .006), (.1, -.024), (.084, -.055), (.054, -.062), (.03, -.05), (.018, -.036)], 3), oval(.0058, .0036, 6), RASP_D)
    # a line of gold along the neck
    for s in (-1, 1):
        b.tube(curve([(s * .0235, .036, -.035), (s * .0235, .034, .0), (s * .0212, .024, .05), (s * .0195, .013, .1)], 4), .0014, GOLD, n=3)

    # rolling pin
    p = g.part("pin", (0, .058, -.135), dict(kind="spin", axis="x", idle=0, fire=2.2))
    p.lathe(-.08, 0, 0, [(0, 0), (.022, .001), (.0295, .008), (.031, .03), (.031, .13), (.0295, .152), (.022, .159), (0, .16)], MAPLE, n=18, axis="x", soft=60)
    for q in (.03, .13):
        p.torus(q - .08, 0, 0, .031, .0016, RASP, n=18, k=3, axis="x")
    for s in (-1, 1):
        with p.at(0, 0, 0, rz=-s * PI / 2):
            p.lathe(0, 0, 0, [(.0075, .078), (.0075, .11), (.0115, .114), (.0135, .126), (.0125, .144), (.009, .154), (0, .157)], MAPLE, n=12, soft=60)

    # stand: a fluted silver plate
    tilt = Matrix.Rotation(TT, 4, "X")
    with b.at(*TC, rx=TT):
        N = 32
        ring_ = lambda r, y, w=0.: [Vector((sin(2 * PI * j / N) * r * (1 + w * (j % 2)), y, cos(2 * PI * j / N) * r * (1 + w * (j % 2)))) for j in range(N)]
        rows = [ring_(.03, -.046), ring_(.034, -.034), ring_(.115, -.032), ring_(.139, -.02, .035), ring_(.139, -.0165, .035), ring_(.118, -.0235), ring_(.05, -.024)]
        sheet(b, rows, SILVER, [(0, -.029, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, -.04, 0), (0, -.04, 0), (0, -.04, 0)], wrap=True, soft=40)
        b.cyl(0, -.024, 0, .012, .008, GOLD, n=12)
    ax = tilt @ Vector((0, 1, 0))
    t = g.part("tart", TC, dict(kind="swing", axis=[0, round(ax.y, 4), round(ax.z, 4)], angle=-1.9, time=.6, also=dict(kind="drop", by=[.13, .09, -.02])))
    with t.at(rx=TT):
        tart(t, .178, GAP, 2 * PI - GAP, 22, 4, h=1.3)
        t.lathe(0, .022, 0, [(.022, 0), (.026, .01), (.02, .016), (0, .017)], CRUST, n=10, soft=50)
        # it runs over the edge and out of the cut
        for a, L in ((2.2, .05), (-2.0, .035), (1.32, .04)):
            d = Vector((sin(a), 0, cos(a)))
            t.tube([d * .145 + Y * .026, d * .165 + Y * .046, d * .181 + Y * .034, d * .172 + Y * .0, d * .168 - Y * L * .6], .0085, TREACLE, n=6, r2=.007)
            t.ball(*(d * .168 - Y * L * .75), .0105, TREACLE, sub=1, s=(1, 1.35, 1))

    # the server with the slice
    v = g.part("server", (0, .03, .31), dict(kind="swing", axis="x", angle=-.32, time=.42))
    S = Vector((0, .148, .128))
    with v.at(*S, rx=-.14):
        tart(v, .185, -GAP + .02, GAP - .02, 4, 6, h=1.3)
        # silver blade below it: pierced, one edge toothed, its point ahead of everything
        L0, L1 = -.0, .275
        half = lambda u: .062 * sin(PI * min(1, .16 + u * .84)) ** .7 * (1 - u ** 6) + .0008
        rt, lt = [], []
        for i in range(17):
            u = i / 16
            z = L0 + (L1 - L0) * u
            rt.append((half(u), z))
            lt.append((-half(u) * (1 - (.09 if i % 2 else 0)), z))
        v.prism(rt + lt[::-1], .0055, SILVER, y=-.036, axis="y", bev=.0012)
        for z, r in ((.215, .008), (.238, .006), (.256, .004)):
            v.cyl(0, -.0308, z, r, .0008, INK, n=10)
    e = S + Matrix.Rotation(-.14, 3, "X") @ Vector((0, -.036, .02))
    loft(v, [(0, -.006, .0, .013, .007), (0, .003, .035, .01, .006), (0, .035, .066, .009, .0055), (0, (e.y + .02) / 2, .07, .009, .0055), (0, e.y - .02, e.z - .03, .012, .0055), (0, e.y - .003, e.z + .02, .02, .003), (0, e.y + .005, e.z + .055, .012, .0025)], SILVER, n=10)
    # strings of treacle between the slice and the cut
    for s, z0, y0, k in ((1, .085, .028, .02), (-1, .11, .02, .03), (1, .13, .012, .036), (-1, .07, .034, .012)):
        a = Vector((s * z0 * .5, .056 + y0 * .3, z0 * .85 - .01))
        c = S + Matrix.Rotation(-.14, 3, "X") @ Vector((s * z0 * .40, -.018, z0 * .95))
        v.tube(curve([a, (a + c) / 2 - Y * k * .5, c], 5), .0042, TREACLE, n=6, r2=.0058)
    q = S + Matrix.Rotation(-.14, 3, "X") @ Vector((.03, -.02, .1))
    drip(v, q.x, q.y, q.z, .085, .0095)
    v.parts[-1] = (v.parts[-1][0], TREACLE, *v.parts[-1][2:])

    # a pastry wheel for a crank
    w = g.part("wheel", (.052, .064, -.035), dict(kind="spin", axis="x", idle=0, fire=1.5))
    o = []
    for i in range(32):
        a = 2 * PI * i / 32
        o.append((.036 * (1 if i % 2 else .87) * cos(a), .036 * (1 if i % 2 else .87) * sin(a)))
    w.prism(o, .007, GOLD, axis="x", bev=.0014)
    w.cyl(-.022, 0, 0, .0085, .034, GOLD, n=12, axis="x", bev=.001)
    w.cyl(.003, -.02, .0, .004, .008, GOLD, n=8, axis="x")
    with w.at(.01, -.02, 0, rz=-PI / 2):
        w.lathe(0, 0, 0, [(.0065, 0), (.0095, .006), (.0085, .016), (.0105, .026), (.0075, .034), (0, .035)], RASP, n=10, soft=60)

    z = g.loose("x_blade")
    tart(z, .2, 0, 2 * PI, 11, 3, h=.95, k=4, step=5)


# ================================================================ Tar Barrel: an oak barrel laid over the shoulder whose staves have burst open like petals round the tar
OAK = [M(c, .55, 0, edge=e, vary=.16, scale=10, streak=.3) for c, e in (("c98a42", "f6d296"), ("b07030", "ecbf7e"), ("d8a05a", "ffe0aa"), ("bc7d3a", "f0c88a"))]
OAK_IN = M("b0763c", .6, 0, edge="c08a50", vary=.2, scale=10)
SPLIT = M("f0cd92", .75, 0, edge="fff0cc", vary=.1, scale=14)
HOOP = M("3a424d", .4, .5, edge="a3b2c0", vary=.04)
WEB = M("f7c21c", .7, 0, edge="fff08a", vary=.03)
WEB_D = M("c98f0c", .75, 0, edge="ffd95a", vary=.03)
KY = .02  # height of the barrel's axis
NS = 12


def keg_r(z, z0=.03, z1=.34, end=.07, belly=.092):
    t = (z - (z0 + z1) / 2) / ((z1 - z0) / 2)
    return end + (belly - end) * (1 - t * t)


def staves(m, rf, zs, n=NS, axis=None, deep=.0028):
    """Round wall of a barrel: every stave its own shade, a groove between two"""
    rows = []
    for z in zs:
        r = rf(z)
        row = []
        for i in range(n):
            for u, k in ((0, r - deep), (.12, r), (.5, r * 1.004), (.88, r)):
                a = 2 * PI * (i - .5 + u) / n
                row.append(Vector((sin(a) * k, cos(a) * k, z)) if axis is None else Vector((sin(a) * k, z, cos(a) * k)))
        rows.append(row)
    sheet(m, rows, lambda i, j: OAK[(j // 4 * 7 + j // 4 // 3) % 4], [(0, 0, z) if axis is None else (0, z, 0) for z in zs], wrap=True, soft=30)


def band(m, rf, z, w, mat=HOOP, n=22, up=.004):
    m.lathe(0, 0, z, [(rf(z) - .001, 0), (rf(z) + up, .0015), (rf(z + w) + up, w - .0015), (rf(z + w) - .001, w)], mat, n=n, axis="z", soft=40)


def petal(m, a, L, o, sh, twist=0.):
    """One stave that has sprung open. a: where it stands on the round. o: where the part's pivot is"""
    out, side = Vector((sin(a), cos(a), 0)), Vector((cos(a), -sin(a), 0))
    f = (.0, .55, .12, .8, .3, .6, .0, .7, .2, .45, .05, .6)[sh]  # some have sprung wide open, some less
    C = curve([(.0725, .30), (.0745, .34), (.086 - .004 * f, .38 + .004 * f), (.115 - .014 * f, .43 + .01 * f), (.155 - .024 * f, .465 + .026 * f), (.2 - .034 * f, .478 + .058 * f)], 2)
    K = len(C) - 1
    k = max(4, round(K * L))
    secs = []
    for i in range(k + 1):
        r, z = C[i][0], C[i][1]
        p, q = C[max(0, i - 1)], C[min(K, i + 1)]
        t = (out * (q[0] - p[0]) + Z * (q[1] - p[1])).normalized()
        nn = side.cross(t).normalized()
        nn = nn if nn.dot(out - Z * .6) > 0 else -nn
        w = .0185 + .0065 * sin(PI * min(1, i / k * .9))
        c = Vector((0, KY, 0)) + out * r + Z * z + side * twist * (i / k) ** 2 - Vector(o)
        secs.append((c, t, nn, w))
    tip = [(-1, .010), (-.4, .040), (.2, .012), (1, .036)] if twist >= 0 else [(-1, .034), (-.3, .01), (.4, .044), (1, .014)]
    us = [q[0] for q in tip]
    top, low = [], []
    for i, (c, t, nn, w) in enumerate(secs):
        for h, rows in ((.0055, top), (-.0055, low)):
            rows.append([c + side * w * u + nn * (h + .0018 * (1 - u * u) * (1 if h > 0 else -1)) + (t * tip[j][1] if i == k else Vector((0, 0, 0))) for j, u in enumerate(us)])
    mids = [(x[2] + y[2]) / 2 for x, y in zip(top, low)]
    sheet(m, top, OAK[sh % 4], [y[2] for y in low], soft=40)
    # tar has run out along the inside and stops short of the tip
    e = k - 1 - (sh % 2)
    sheet(m, low, lambda i, j: TAR if i < e - (j != 1) else OAK_IN, [x[2] for x in top], soft=60)
    for j in (0, 1, 2):
        p, q = (low[e - (j != 1)][j] + low[e - (j != 1)][j + 1]) / 2, secs[e - (j != 1)]
        f, w1 = p - q[2] * .0012, q[3] * (.4 if j == 1 else .34)
        m.faces([tuple(f - q[1] * .012)] + [tuple(f + side * w1 * cos(h) + q[1] * w1 * 1.5 * sin(h)) for h in (PI * h_ / 6 for h_ in range(7))], [tuple(range(8)), tuple(range(8))[::-1]][:1], TAR, double=True)
    for j in (0, 3):
        sheet(m, [[x[j], y[j]] for x, y in zip(top, low)], SPLIT, mids, soft=40)
    m.faces([tuple(v) for v in top[-1]] + [tuple(v) for v in low[-1]], [(j, j + 1, 5 + j, 4 + j) for j in range(3)], SPLIT, double=True)
    # a run of tar down the middle
    if sh % 3 == 0:
        c, t, nn, w = secs[min(k, e)]
        m.ball(*(c - nn * .0125 - t * .004), .011, TAR, sub=1, s=(1, 1, 1))


def keg(m, r0, r1, L, n=12, seg=4, rings=16):
    """A little keg that stands along Y round the middle of m"""
    rf = lambda y: r0 + (r1 - r0) * (1 - (y / (L / 2)) ** 2)
    ys = [-L / 2 + L * i / seg for i in range(seg + 1)]
    staves(m, rf, ys, n=n, axis="y", deep=r1 * .035)
    for y in (-.36, .24):
        a, c = L * y, L * (y + .12)
        m.lathe(0, 0, 0, [(rf(a) - .001, a), (rf(a) + r1 * .05, a + L * .012), (rf(c) + r1 * .05, c - L * .012), (rf(c) - .001, c)], HOOP, n=rings, soft=40)
    m.cyl(0, -L / 2 - .0002, 0, r0 * .97, L * .02, OAK_IN, n=rings)
    return rf


@fused("tarpot+thumper", muzzle=[0, KY, .46], L=dict(p=[0, -.125, .185], n=[-.98, .06, -.1], d=[-.12, .05, 1]), mag=[.115, KY + .01, .15], off=[.2, .04, .02], act=[.045, -.105, .185], turn=.03,
       junk=[[-.088, .05, .16], [-.05, .06, -.0], [.07, -.03, .235]], flash=dict(kind="bloom", col="#ffb054", size=.6),
       fx=[dict(kind="drip", at=[.02, -.1, .43], when="always", col="#221d2b", n=2), dict(kind="smoke", at=[0, KY, .42], when="fire", col="#4a4450", n=6), dict(kind="ember", at=[0, KY, .42], when="fire", col="#ffa040", n=4)])
def tar_barrel(g):
    b = g.body
    with b.at(0, KY, 0):
        staves(b, keg_r, (.03, .075, .125, .185, .245, .295, .325))
        for z, w in ((.034, .02), (.088, .016), (.222, .016), (.27, .022)):
            band(b, keg_r, z, w)
        for z in (.044, .096, .23, .281):
            for d in (-.05, .05):
                r = keg_r(z) + .004
                a = 1.05 + d * 1.6
                boss_at = Vector((sin(a), cos(a), 0))
                with aim(b, boss_at * r + Z * z, boss_at * (r + .01) + Z * z):
                    b.cyl(0, -.001, 0, .0042, .003, HOOP, n=7, r2=.003)
        # the back head: boards set in, a brass maker's plate
        b.lathe(0, 0, .03, [(.07, .0), (.066, -.001), (.0635, .0), (.0635, .009), (0, .009)][::-1], OAK_IN, n=24, axis="z", soft=30)
        for x in (-.036, -.012, .012, .036):
            h = (.0625 ** 2 - (abs(x) + .012) ** 2) ** .5
            b.box(x, -h, .038, .0232, h * 2, .006, OAK[int(x * 100) % 4], bev=.0015)

    # iron: a cradle strap from the back hoop to grip and stock
    def iron(t):
        loft(t, [(0, -.056, .07, .02, .008), (0, -.05, .035, .019, .011), (0, -.03, .0, .017, .022), (0, -.018, -.045, .0155, .022), (0, -.016, -.08, .014, .018)], HOOP, n=12)
        loft(t, [(0, -.03, -.012, .0155, .022), (0, -.055, -.018, .0145, .0185), (0, -.075, -.023, .0145, .0185), (0, -.1, -.03, .015, .019), (0, -.118, -.035, .018, .022)], HOOP, n=12)
        t.tube([(-.05, .02 - .05, .03), (-.03, -.045, .022), (0, -.048, .018), (.03, -.045, .022), (.05, -.03, .03)], .007, HOOP, n=8)
    cast(b, HOOP, iron, voxel=.004, smooth=5, tris=620)
    # the grip is wrapped in the same yellow webbing as the shoulder strap
    with aim(b, (0, -.038, -.013), (0, -.112, -.033)):
        rows = [[Vector((.0172 * cos(2 * PI * j / 14) * (1 + .1 * (i % 2)), h, .0212 * sin(2 * PI * j / 14) * (1 + .1 * (i % 2)))) + Y * .006 * sin(2 * PI * j / 14) for j in range(14)] for i, h in enumerate(sum(([q * .0145, q * .0145 + .0125] for q in range(5)), []))]
        sheet(b, rows, lambda i, j: WEB if i % 2 == 0 else WEB_D, [r[0] - X * .0172 for r in rows], wrap=True, soft=40)
    tack(b, .034, -.04, WEB, .036)
    side_loft(b, line([(.082, -.05), (.082, -.075), (.066, -.1), (.034, -.102), (.006, -.09), (-.006, -.078)], 3), oval(.0058, .0034, 6), HOOP)
    # stock: one bent stave comes round like the back of a chair
    P = curve([(0, -.022, -.05), (0, -.03, -.12), (0, -.062, -.2), (0, -.088, -.262), (0, -.062, -.296), (0, -.006, -.292), (0, .03, -.262), (0, .045, -.18), (0, .054, -.08), (0, .062, .0), (0, .068, .036)], 4)
    strap(b, P[::2], keys((0, .032), (.45, .044), (1, .034)), .0145, OAK[0], k=8, sq=.45)
    for z0, y0 in ((-.075, -.0335), (.0, .0705)):
        b.cyl(0, y0 - (.003 if y0 > 0 else 0), z0, .0062, .003, WEB, n=8)
    # webbing laced over the butt and a pad for the shoulder
    pad = P[13:27]
    rows = []
    for i, q in enumerate(pad):
        for e in ((-1, 1) if i % 2 == 0 else ()):
            d = (Vector(P[14 + i]) - Vector(P[12 + i])).normalized()
            nn, c, h = X.cross(d), Vector(q) + d * e * .0098, .0128 - .0022 * (e < 0)
            rows.append([c + X * (.0235 + .001 * e) * cos(a) ** 1 * k_ + nn * h * v for a, k_, v in ((0, 1, .45), (0, .82, 1), (PI, .82, 1), (PI, 1, .45), (PI, 1, -.45), (PI, .82, -1), (0, .82, -1), (0, 1, -.45))])
    sheet(b, rows, lambda i, j: WEB if i % 2 == 0 else WEB_D, [sum(r_, Vector()) / 8 for r_ in rows], wrap=True, soft=40)
    for r_ in (rows[0], rows[-1]):
        b.faces([tuple(v) for v in r_], [tuple(range(8))], WEB_D, double=True)

    # wooden tap below: a post for the left hand, with a key and a spout
    with b.at(0, 0, .185):
        b.lathe(0, 0, 0, [(0, -.192), (.012, -.191), (.0175, -.184), (.018, -.176), (.013, -.168), (.0165, -.155), (.0195, -.132), (.018, -.108), (.014, -.094), (.02, -.086), (.0215, -.078), (.0215, -.064)], OAK[2], n=16, soft=60)
        b.torus(0, -.0895, 0, .0165, .0036, HOOP, n=14, k=4)
        b.torus(0, -.168, 0, .0142, .003, WEB, n=14, k=4)
        b.lathe(0, -.08, .014, [(.0085, 0), (.0085, .022), (.0115, .025), (.0115, .034), (.007, .0345), (.006, .02), (0, .02)], OAK[2], n=12, axis="z", soft=40)
        drip(b, 0, -.086, .044, .062, .0085)
    k = g.part("tap", (.021, -.08, .185), dict(kind="swing", axis="x", angle=1.3, time=.5, also=dict(kind="open", axis="x", angle=1.5, when="reload")))
    with k.at(0, 0, 0, rz=-PI / 2):
        k.lathe(0, 0, 0, [(.009, -.004), (.009, .006), (.006, .009), (.006, .016)], HOOP, n=10)
        k.prism([(-.026, -.0065), (.026, -.0065), (.03, 0), (.026, .0065), (-.026, .0065), (-.03, 0)], .008, WEB, y=.014, axis="y", bev=.002)

    # bung in the side: out it comes when the barrel is filled
    r = keg_r(.155)
    b.torus(r - .001, KY, .155, .0175, .0038, HOOP, n=14, k=5, axis="x")
    u = g.part("bung", (r - .004, KY, .155), dict(kind="drop", by=[.07, .02, 0]))
    boss(u, 0, 0, 0, [(.0155, 0), (.017, .014), (.0145, .0185), (0, .02)], OAK[2], 1, n=14)
    u.torus(.022, 0, 0, .006, .0018, HOOP, n=8, k=4, axis="x")

    # the burst: eleven staves, the twelfth has snapped short and leaves the way free to aim
    lens = {1: 1., 2: .82, 3: 1., 4: .9, 5: .8, 6: 1., 7: .88, 8: .8, 9: 1., 10: .86, 11: 1.}
    groups = (("left", (.07, KY, .3), "y", .2, (1, 2, 3, 4)), ("right", (-.07, KY, .3), "-y", .2, (8, 9, 10, 11)), ("below", (0, KY - .07, .3), "x", .18, (5, 6, 7)))
    for nm, at, ax, an, who in groups:
        m = g.part("staves_" + nm, at, dict(kind="swing", axis=ax, angle=an, time=.4))
        for i in who:
            petal(m, 2 * PI * i / NS, lens[i], at, i, (.012 if i % 2 else -.012))
    petal(b, 0, .3, (0, 0, 0), 0)
    # a hoop that let go: it hangs open round the neck with its end sprung away
    H = []
    for i in range(27):
        t = i / 26
        a = .62 + t * 5.4
        q = .092 + .06 * max(0, t - .72) ** 1.3 * 6
        H.append((sin(a) * q, KY + cos(a) * q, .352 + .05 * max(0, t - .7) * 3 + .006 * sin(a)))
    strap(b, H, .016, .0035, HOOP, side=Z, k=4, sq=.9)
    for i in (1, 2):
        b.ball(H[i][0] * 1.02, KY + (H[i][1] - KY) * 1.02, H[i][2], .004, WEB, sub=0)

    # tar in the middle, swelling, with threads to the staves
    c = g.part("tar", (0, KY, .33), dict(kind="beat", size=.07))
    def lump(t):
        t.ball(0, 0, .0, .078, TAR, sub=3, s=(1, 1, .55))
        t.ball(0, 0, .035, .05, TAR, sub=2)
        for a, q, r_ in ((.5, .045, .024), (1.9, .05, .02), (3.0, .046, .027), (4.3, .05, .022), (5.4, .046, .02)):
            t.ball(sin(a) * q, cos(a) * q, .038, r_, TAR, sub=2)
        for i in (1, 3, 4, 6, 8, 9, 11):
            a = 2 * PI * i / NS + .06
            v = Vector((sin(a), cos(a), 0))
            t.tube(curve([v * .03 + Z * .03, v * .062 + Z * .052, v * .08 + Z * (.078 if i % 2 else .07)], 4), .012, TAR, n=8, r2=.0075)
    cast(c, TAR, lump, voxel=.004, smooth=4, tris=640, soft=80)
    drip(c, .012, -.058, .05, .075, .0105)
    drip(c, -.03, -.055, .045, .045, .008)
    # the keg that goes next sits in it to the hoop
    q = g.part("keg", (0, KY, .385), dict(kind="slide", by=[0, 0, -.05], back=.5))
    with q.at(0, 0, .0, rx=PI / 2, rz=.0):
        keg(q, .03, .037, .078, n=9, seg=3, rings=14)
        q.cyl(0, .0375, 0, .0285, .003, SPLIT, n=14)
        q.cyl(0, .039, 0, .0075, .006, WEB, n=8)

    # the shoulder strap swings below
    s = g.part("strap", (0, -.07, -.215), dict(kind="lag", axis="x", angle=.1))
    S = curve([(0, -.004, 0), (.004, -.05, .012), (.01, -.09, .07), (.012, -.098, .15), (.008, -.07, .22), (.0, -.012, .262)], 4)
    strap(s, S, .027, .0036, WEB, k=6, sq=.4)
    for i in (5, 14):
        d = (Vector(S[i + 1]) - Vector(S[i - 1])).normalized()
        nn = X.cross(d)
        p = Vector(S[i])
        for a_, b_ in ((-1, 1),):
            o = [p + X * .018 - d * .01, p + X * .018 + d * .01, p - X * .018 + d * .01, p - X * .018 - d * .01]
            s.tube([v + nn * .001 for v in o], .003, HOOP, n=4, closed=True)

    x = g.loose("x_bomb")
    rf = keg(x, .085, .108, .24, n=10, seg=3, rings=12)
    # tar over the head with runs down the staves, a fuse in the bung
    N = 20
    rows = [[Vector((sin(2 * PI * j / N) * (rf(y) + up), y, cos(2 * PI * j / N) * (rf(y) + up))) for j in range(N) for y in (.118 - k_ * (.05 + .07 * max(0, sin(j * 1.9 + .5)) ** 1.5),)] for k_, up in ((1, -.001), (.85, .008), (.2, .009), (0, .006))]
    rows.append([Vector((sin(2 * PI * j / N) * .045, .137, cos(2 * PI * j / N) * .045)) for j in range(N)])
    rows.append([Vector((0, .142, 0))] * N)
    sheet(x, rows, TAR, [(0, .06, 0)] * 4 + [(0, 0, 0)] * 2, wrap=True, soft=80)
    x.cyl(0, .135, 0, .02, .02, WEB, n=8)
    x.tube([(0, .15, 0), (.012, .17, .004), (.004, .188, .012)], .007, CORD, n=5)
    x.ball(.003, .192, .013, .012, Mat("ffb040", .5, 0, glow=1., rust=0, dirt=0, wear=0, vary=0), sub=0)

    t = g.loose("x_tar")
    t.ball(0, 0, 0, .15, TAR, sub=2, bump=.45, bs=1.7, s=(1, .9, 1.15))
    t.ball(.03, .04, -.18, .065, TAR, sub=1, bump=.4)
    for p, d, i in (((.02, .06, .02), (.5, 1, -.3), 0), ((-.05, .03, -.03), (-1, .7, .3), 2)):
        with aim(t, p, Vector(p) + Vector(d)):
            t.prism([(-.026, 0), (.026, 0), (.03, .12), (.014, .17), (.006, .14), (-.01, .19), (-.026, .13)], .018, OAK[i], bev=.003)
