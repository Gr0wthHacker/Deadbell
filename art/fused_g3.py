"""Five guns that carry a tune: a cradle with a mobile, a barometer with its weather house, an organ of water, a sailor's concertina and a conductor's baton."""
from fuse_lib import *


def tub(m, st, mat, th=.006, k=9, soft=50, p=2.6):
    """An open trough along Z with a wall th thick. st = [(z, half width at the rim, at the bottom, y of the bottom, y of the rim)...]"""
    vs, fs = [], []
    for z, w, wb, y0, y1 in st:
        o = []
        for i in range(k):
            a = PI * i / (k - 1)
            c, s = cos(a), sin(a)
            u, v = math.copysign(abs(c) ** (2 / p), c), abs(s) ** (2 / p)
            o.append(((w + (wb - w) * v) * u, y1 + (y0 - y1) * v))
        q = [(x * (1 - th / w), max(y + th * (1 if abs(x) < w * .9 else 0), y0 + th)) for x, y in o]
        vs += [(x, y, z) for x, y in o + q[::-1]]
    n = 2 * k
    for i in range(len(st) - 1):
        fs += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    fs += [tuple(range(n)), tuple(range((len(st) - 1) * n, len(st) * n))]
    solid(m, vs, fs, mat, soft)


def petals(m, prof, n, amp, mat, k=4, inner=None, th=.0022, wave=.0):
    """A flower horn along +Z: prof = [(radius, z, share of the scallop)...], n petals, each k steps wide"""
    N = n * k
    f = lambda i: abs(cos(PI * i / k)) ** .8
    for sgn, mt in ((0, mat), (1, inner or mat)):
        vs, fs = [], []
        for r, z, w in prof:
            for i in range(N):
                a = 2 * PI * i / N
                rr = r * (1 - amp * w * (1 - f(i + k / 2))) - sgn * th
                vs.append((rr * sin(a), rr * cos(a), z - wave * w * (1 - f(i + k / 2)) + sgn * th * .3))
        for q in range(len(prof) - 1):
            for i in range(N):
                j = (i + 1) % N
                t = (q * N + i, (q + 1) * N + i, (q + 1) * N + j, q * N + j)
                fs.append(t[::-1] if sgn else t)
        m.faces(vs, fs, mt, soft=50)
        rim = [vs[(len(prof) - 1) * N + i] for i in range(N)]
    return rim


def star(m, c, r, th, mat, n=5, q=.45, axis="x", rot=0, bev=.25):
    """A small star standing upright"""
    P = [((r if i % 2 == 0 else r * q) * sin(PI * i / n + rot), (r if i % 2 == 0 else r * q) * cos(PI * i / n + rot)) for i in range(2 * n)]
    if axis == "x":
        P = [(a, b) for a, b in P]
    m.prism(P[::-1], th, mat, x=c[0], y=c[1], z=c[2], axis=axis, bev=th * bev)


# ================================================================ Lullaby: a cradle for a bolt, its rocker is the bow, a record turns the mobile
SKY = M("8fc3e2", .38, 0, edge="d8f0ff", vary=.03)
SKY_D = M("4f86b0", .42, 0, edge="a8d4f0", vary=.03)
MILK = M("f6ecd6", .42, 0, edge="ffffff", vary=.03)
BIRCH = M("dcb27a", .42, 0, vary=.12, scale=9, streak=.2, edge="f6dcae")
WOOL = M("fbf6ea", .9, 0, vary=.05, scale=30)
WOOL_B = M("a9d3ea", .9, 0, vary=.06, scale=30)
FACE = M("3b4050", .6, 0, edge="7a8296")
DISC = M("2f4c6e", .5, .0, wear=0, edge="7fa6c8", vary=.02)
GOLD = M("e0aa4c", .32, .55, edge="ffe6a8")


def sheep(m, s=1.):
    """Hangs from 0,0,0, looks to +X"""
    m.ball(0, -.017 * s, 0, .0165 * s, WOOL, sub=2, s=(1.3, 1, .95), bump=.35, bs=3.2)
    m.ball(.0225 * s, -.012 * s, 0, .0075 * s, FACE, sub=1, s=(1.15, 1.05, .85))
    m.ball(.0175 * s, -.0045 * s, 0, .0062 * s, WOOL, sub=1)
    for q in (-1, 1):
        m.box(.018 * s, -.0105 * s, q * .0095 * s, .004 * s, .003 * s, .009 * s, FACE, bev=0)
        for x in (-.011, .011):
            m.cyl(x * s, -.04 * s, q * .006 * s, .0026 * s, .012 * s, FACE, n=4)


def cloud(m, s=1., mat=None):
    for x, y, r in ((-.017, -.017, .010), (-.004, -.012, .0145), (.012, -.015, .0115), (.023, -.02, .0072)):
        m.ball(x * s, y * s, 0, r * s, mat or WOOL, sub=1, s=(1, 1, .7))
    m.ball(0, -.021 * s, 0, .008 * s, mat or WOOL, sub=1, s=(2.6, .7, .8))


def hull(z):
    """The cradle at z: half width at the rim, at the bottom, y of the bottom and of the rim"""
    t = max(0, min(1, z / .36))
    return (keys((0, .05), (.3, .07), (.75, .068), (1, .056))(t), keys((0, .036), (.4, .05), (1, .04))(t), keys((0, -.012), (.3, -.034), (.8, -.034), (1, -.022))(t), keys((0, .082), (.45, .046), (.7, .046), (1, .066))(t))


@fused("crossbow+gramophone", muzzle=[0, .078, .52], L=dict(p=[0, -.044, .19]), sight=[0, .122, .02], butt=[0, .0, -.335], mag=[0, .1, .24], off=[.1, .14, -.03], act=[0, .1, .26], back=[0, .1, .1],
       junk=[[.062, .0, .3], [-.062, .0, .3], [0, .035, -.11]], flash=dict(kind="ring", col="#cfeaff", size=.34),
       fx=[dict(kind="glow", at=[0, .078, .47], when="hot", col="#ffe6a0", n=3), dict(kind="glow", at=[.066, .012, .1], when="fire", col="#ffe6a0", n=2)])
def lullaby(g):
    b = g.body
    Zs = [i * .36 / 7 for i in range(8)]
    tub(b, [(z, *hull(z)) for z in Zs], SKY, th=.008, k=9)
    # the rail on top of the sides
    def rail(s):
        P = [(s * (hull(z)[0] - .004), hull(z)[3] + .003, z) for z in Zs]
        strap(b, curve(P, 1), .017, .0095, BIRCH, side=X, k=6)
    mirror(rail)
    # head end: a board with an arched top and a notch to look through
    def board(t):
        w, wb, y0, y1 = hull(0)
        o = [(-wb, y0 - .003), (wb, y0 - .003), (w + .004, y0 + .03), (w + .006, y1 - .002), (w * .8, y1 + .016), (w * .4, y1 + .026), (.012, y1 + .029), (0, y1 + .029), (-.012, y1 + .029), (-w * .4, y1 + .026), (-w * .8, y1 + .016), (-w - .006, y1 - .002), (-w - .004, y0 + .03)]
        t.prism(o, .015, BIRCH, z=.0, axis="z", bev=0)
    cut(b, BIRCH, board, lambda t: (t.cyl(0, .108, -.05, .0115, .1, BIRCH, n=16, axis="z"), t.box(0, .108, 0, .019, .05, .1, BIRCH, bev=0)), bev=.003)
    # mattress, and a quilt of squares over it
    b.box(0, .0, .18, .104, .03, .33, MILK, bev=.012)
    nx, nz = 5, 9
    H = lambda u, v: .041 + .0085 * abs(sin(PI * u * nx)) ** .5 * abs(sin(PI * v * nz)) ** .5 - .012 * (2 * u - 1) ** 2 - .006 * sin(PI * v)
    for c, mt in ((0, WOOL), (1, WOOL_B)):
        vs, fs = [], []
        for i in range(nx):
            for j in range(nz):
                if (i + j) % 2 != c:
                    continue
                k0 = len(vs)
                for a in range(3):
                    for e in range(3):
                        u, v = (i + a / 2) / nx, (j + e / 2) / nz
                        vs.append(((2 * u - 1) * .057, H(u, v), .062 + v * .29))
                fs += [(k0 + a * 3 + e, k0 + a * 3 + e + 1, k0 + a * 3 + e + 4, k0 + a * 3 + e + 3) for a in range(2) for e in range(2)]
        b.faces(vs, fs, mt, soft=80)
    loft(b, [(-.036, .052, .04, .012, .009), (-.02, .054, .038, .019, .014), (0, .052, .036, .021, .012), (.02, .054, .038, .019, .014), (.036, .052, .04, .012, .009)], MILK, n=8, step=1)
    # the horn at the foot end, a morning glory
    with b.at(0, .078, .352):
        rim = petals(b, [(.034, 0, 0), (.041, .046, .3), (.054, .082, .7), (.074, .108, 1), (.092, .12, 1.1)], 8, .15, SKY_D, k=3, inner=MILK, wave=.016)
        b.tube(rim, .003, GOLD, n=4, closed=True)
        b.lathe(0, 0, 0, [(.03, -.012), (.051, -.011), (.053, .002), (.045, .009), (.03, .01)], BIRCH, n=20, axis="z")
        for i in range(8):
            a = 2 * PI * (i + .5) / 8
            b.tube([(r * .97 * sin(a), r * .97 * cos(a), z) for r, z in ((.034, .012), (.044, .066), (.066, .102))], .0018, GOLD, n=3)
    cut(b, SKY, lambda t: t.prism([(-.04, -.024), (.04, -.024), (.056, .01), (.058, .066), (.046, .088), (-.046, .088), (-.058, .066), (-.056, .01)], .012, SKY, z=.352, bev=0), lambda t: t.cyl(0, .078, .3, .03, .1, SKY, n=20, axis="z"), bev=.003)
    # the rocker, turned up at the ends: it is the bow
    R = curve([(0, -.045, .352), (.09, -.042, .356), (.17, -.018, .346), (.235, .03, .318), (.272, .085, .286), (.288, .125, .262)], 3)
    full = [(-x, y, z) for x, y, z in R[:0:-1]] + R
    strap(b, full, lambda t: .03 - .017 * abs(2 * t - 1) ** 1.6, lambda t: .019 - .008 * abs(2 * t - 1), BIRCH, side=Z, k=6)
    def tip(s):
        q = []
        for i in range(8):
            a, r = -.5 + i * .72, .023 - .002 * i
            q.append((s * (.288 + .022 - r * cos(a) * 1.0), .125 + r * sin(a) + .008, .262))
        strap(b, q, lambda t: .0135 - .004 * t, .008, BIRCH, side=Z, k=6)
        b.ball(q[-1][0], q[-1][1], .262, .0075, GOLD, sub=1)
        # string with a woolen puff on it, so it makes no sound
        T, N = Vector((s * .283, .112, .266)), Vector((s * .006, .083, .078))
        b.rod(T, N, .0026, MILK, 6)
        ring(b, T, (s * .3, .8, -.5), .0095, .0028, MILK, n=8, k=4)
        for k, r in ((.34, .0125), (.42, .009)):
            c = T.lerp(N, k)
            b.ball(*c, r, WOOL_B if r > .01 else WOOL, sub=2 if r > .01 else 1, bump=.45, bs=3.5)
    mirror(tip)
    for z in (.352,):
        b.box(0, -.052, z, .062, .02, .04, SKY_D, bev=.006)
    # nut that lets the string go
    b.lathe(0, .062, .072, [(.011, 0), (.011, .012), (.008, .018), (0, .018)], GOLD, n=12)
    # stock: neck, then the end of a crib with turned bars
    loft(b, [(0, .022, .004, .024, .026), (0, .02, -.03, .0195, .021), (0, .016, -.08, .017, .019), (0, .012, -.135, .018, .021), (0, .01, -.165, .02, .026)], BIRCH, n=10, step=2)
    b.lathe(0, .016, -.092, [(.019, -.006), (.0225, -.003), (.0225, .003), (.019, .006)], GOLD, n=16, axis="z")
    def post(z, y0, y1, r):
        b.lathe(0, y0, z, [(0, -.004), (r * .9, .001), (r * .95, .02), (r * .95, y1 - y0 - .02), (r * .75, y1 - y0 - .014), (r * 1.1, y1 - y0 - .006), (r * .55, y1 - y0 + .003), (r * .95, y1 - y0 + .012), (r * .7, y1 - y0 + .021), (0, y1 - y0 + .025)], SKY, n=10)
    post(-.172, -.052, .056, .0125)
    post(-.322, -.098, .056, .0145)
    strap(b, curve([(0, .036, -.172), (0, .052, -.21), (0, .058, -.247), (0, .052, -.284), (0, .036, -.322)], 2), .017, .014, SKY, k=6)
    strap(b, curve([(0, -.03, -.172), (0, -.044, -.22), (0, -.06, -.27), (0, -.074, -.322)], 2), .017, .014, SKY, k=6)
    for i in range(3):
        z = -.21 - i * .037
        t = (-z - .172) / .15
        y0, y1 = -.034 - .042 * t, .054 - .035 * (2 * t - 1) ** 2 + .017
        h = y1 - y0
        b.lathe(0, y0, z, [(.0042, 0), (.0042, h * .2), (.0068, h * .26), (.0045, h * .31), (.0058, h * .5), (.0045, h * .69), (.0068, h * .74), (.0042, h * .8), (.0042, h)], MILK, n=7)
    # a padded bumper laced to the back post
    side_loft(b, [(-.342, -.088), (-.345, -.08), (-.3455, -.05), (-.344, -.018), (-.3425, .012), (-.341, .036), (-.338, .043)], oval(1, 1, 12, 2.3), WOOL_B, lambda t: (.019 - .009 * abs(2 * t - 1) ** 5, .0115 - .006 * abs(2 * t - 1) ** 5))
    for y in (-.055, .012):
        ring(b, (0, y, -.333), (0, 1, 0), .0185, .0022, MILK, n=10, k=4)
    # grip in a knitted sleeve
    GP = line([(-.012, .008), (-.019, -.03), (-.029, -.075), (-.039, -.112)], 4)
    K, N, vs = 15, 12, []
    for i in range(K):
        t = i / (K - 1)
        q = t * (len(GP) - 1)
        a, c = GP[int(q)], GP[min(len(GP) - 1, int(q) + 1)]
        z, y = a[0] + (c[0] - a[0]) * (q % 1), a[1] + (c[1] - a[1]) * (q % 1)
        r_ = 1.12 if i % 2 else .96
        for j in range(N):
            vs.append((.0205 * r_ * cos(2 * PI * j / N), y + (.0035 if j % 2 else -.0035), z + .026 * r_ * sin(2 * PI * j / N)))
    b.faces(vs, [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(K - 1) for j in range(N)], WOOL_B, soft=60)
    for y, z in ((-.024, -.0175), (-.112, -.039)):
        with b.at(0, y, z, s=1):
            b.tube([(.024 * cos(2 * PI * j / 12), 0, .0295 * sin(2 * PI * j / 12)) for j in range(12)], .0045, WOOL, n=4, closed=True)
    b.lathe(0, -.129, -.0415, [(0, -.006), (.012, -.004), (.018, .003), (.019, .01), (.015, .016)], BIRCH, n=14)
    # trigger and guard
    strap(b, curve([(0, -.012, .034), (0, -.03, .037), (0, -.045, .046)], 3), .008, .005, GOLD, k=6)
    strap(b, curve([(0, -.03, .098), (0, -.056, .092), (0, -.07, .06), (0, -.063, .022), (0, -.048, -.006)], 3), .009, .0045, GOLD, k=5)
    # music box in the left side: a brass drum with pins under a steel comb
    x0 = -.064
    b.box(x0 + .006, -.018, .1, .012, .058, .098, GOLD, bev=.003)
    b.box(x0 + .0005, -.013, .1, .004, .048, .088, FACE, bev=.0)
    for z in (.058, .142):
        b.box(x0 - .005, -.012, z, .014, .026, .006, GOLD, bev=.0015)
    for i in range(10):
        z = .065 + i * .0075
        b.beam((x0 - .004, .034, z), (x0 - .0145, .017, z), .0036, .0016, NICKEL, bev=0)
    b.box(x0 - .003, .029, .1, .006, .008, .082, NICKEL, bev=.0015)
    for z in (.068, .132):
        screw(b, (x0 - .006, .033, z), (-1, 0, 0), .004, GOLD)
    c = g.part("drum", (x0 - .006, .001, .1), dict(kind="spin", axis="z", idle=.12, fire=1.2))
    c.lathe(0, 0, 0, [(0, -.038), (.0125, -.038), (.0125, .038), (0, .038)], GOLD, n=16, axis="z")
    for i in range(9):
        a, z = i * 2.4, -.032 + (i * 5 % 9) * .008
        c.beam((.012 * cos(a), .012 * sin(a), z), (.0152 * cos(a), .0152 * sin(a), z), .0018, .0018, MILK, bev=0)
    # its key on the other side
    boss(b, .058, .006, .1, [(.017, -.004), (.017, .004), (.013, .007), (.006, .008), (.006, .022), (0, .022)], GOLD, 1, n=14)
    k = g.part("key", (.078, .006, .1), dict(kind="step", axis="x", angle=.8, time=.4))
    k.cyl(-.004, 0, 0, .0045, .008, GOLD, n=8, axis="x")
    for s in (-1, 1):
        k.torus(.002, s * .015, 0, .0105, .003, GOLD, n=10, k=4, axis="x")
    # clouds painted along the sides
    def paint(s):
        for z, y, q in ((.2, .006, 1.15), (.275, .018, .9), (.315, -.006, .62)):
            w, wb, y0, y1 = hull(z)
            for dz, dy, r in ((-.015, -.002, .009), (-.002, .004, .013), (.012, 0, .0095), (.021, -.004, .006)):
                Yy = y + dy * q
                v = max(0, min(1, (y1 - Yy) / (y1 - y0)))
                xx = (w + (wb - w) * v) * max(0, 1 - v ** 2.6) ** (1 / 2.6)
                o = Vector((s * (xx + .0012), Yy, z + dz * q))
                d = Vector((0, 1, 0)) + Vector((s * .35 * v, 0, 0))
                b.faces([tuple(o + d * (r * q * sin(2 * PI * k / 9)) + Z * (r * q * cos(2 * PI * k / 9))) for k in range(9)], [tuple(range(9))[::-s]], MILK)
    mirror(paint)
    # the bent wire that holds the mobile: it is a tone arm with its weight and its shell
    A = curve([(-.066, .03, .235), (-.071, .1, .226), (-.072, .19, .216), (-.06, .268, .24), (-.032, .312, .288), (0, .316, .33)], 4)
    b.tube(A, .0062, GOLD, n=6, r2=.0045)
    b.lathe(-.068, .044, .233, [(.0, 0), (.013, 0), (.013, .008), (.009, .012), (.009, .02), (.006, .023)], GOLD, n=12)
    b.lathe(0, .296, .334, [(0, .026), (.007, .025), (.0085, .02), (.0085, .012), (.004, .008), (.004, 0), (0, 0)][::-1], GOLD, n=12)
    m = g.part("mobile", (0, .288, .334), dict(kind="spin", axis="y", idle=.09, fire=.7))
    m.lathe(0, 0, 0, [(.03, -.004), (.09, -.004), (.093, 0), (.09, .004), (.03, .003)], DISC, n=26)
    m.lathe(0, 0, 0, [(.033, .0034), (.031, .0058), (.0, .0058)], MILK, n=20)
    m.lathe(0, 0, 0, [(.0, -.0062), (.031, -.0062), (.033, -.0036)], MILK, n=20)
    for r in (.062,):
        m.torus(0, .0036, 0, r, .0013, SKY, n=24, k=3)
    for i in range(6):
        a = i * PI / 3
        L_ = (.052, .078)[i % 2]
        with m.at(.081 * sin(a), 0, .081 * cos(a), ry=a):
            m.rod((0, -.002, 0), (0, -L_, 0), .0011, MILK, 4)
            with m.at(0, -L_, 0):
                sheep(m, 1.12) if i % 2 == 0 else cloud(m, 1.0)
            if i % 2 == 0:
                star(m, (0, -L_ * .45, 0), .0095, .003, GOLD, axis="z", bev=0)
    # the bolt asleep on the quilt
    a = g.part("bolt", (0, .078, .1), dict(kind="slide", by=[0, 0, .24], back=.42, also=dict(kind="drop", by=[0, .06, .1])))
    a.cyl(0, 0, -.02, .0065, .25, BIRCH, n=8, axis="z")
    a.lathe(0, 0, .225, [(.006, 0), (.0105, .002), (.0125, .012), (.0085, .026), (0, .044)], GOLD, n=10, axis="z")
    fletch(a, -.016, .07, .019, .005, MILK, turn=PI)
    for z in (.058, .064):
        a.torus(0, 0, z, .007, .0018, SKY_D, n=8, k=4, axis="z")


# ================================================================ Cold Front: a banjo barometer that blows its own weather out of a silver horn
OAK = M("d9983f", .4, 0, vary=.14, scale=8, streak=.25, edge="f3c878")
OAK_D = M("8f5a24", .45, 0, vary=.12, scale=8, streak=.2, edge="c78c4c")
SILV = M("c4ccd4", .3, .5, edge="ffffff", vary=.03)
FROSTY = M("f3faff", .55, 0, glow=.12, edge="ffffff", vary=.03, wear=.1, grad=(.8, 1.08))
ENAM = M("f7f2e4", .35, 0, edge="ffffff", vary=.02, wear=0)
STORM = M("2f4f86", .4, 0, edge="7f9fd4", vary=.03)
SUNY = M("f6b62c", .4, .1, edge="ffe28a", wear=.1)
ROBIN = M("d23a2e", .45, 0, edge="ff9a84", vary=.03)
THERM = M("8fd6f6", .2, 0, glow=.35, edge="ffffff", wear=0)
SNOWY = M("ffffff", .7, 0, edge="ffffff", vary=.02)


@fused("gramophone+icebox", muzzle=[0, .072, .47], L=dict(p=[0, .238, -.05]), mag=[.02, .205, .15], off=[.13, .1, .1], act=[0, .238, -.05], junk=[[.045, .03, .2], [-.045, .03, .2], [0, .07, -.135]],
       flash=dict(kind="bloom", col="#e4f6ff", size=.6), line="#bfeaff", fx=[dict(kind="frost", at=[0, .072, .44], when="fire", col="#ffffff", n=9), dict(kind="frost", at=[0, .2, .36], when="hot", col="#e8f8ff", n=6), dict(kind="frost", at=[0, .0, .4], when="always", col="#dff4ff", n=2)])
def cold_front(g):
    b = g.body
    C = Vector((0, .075, -.01))
    R0 = .118
    # the oak case: a round drum, a waist, a swelling for the thermometer
    top = line([(.06, .176), (.1, .132), (.135, .112), (.165, .112), (.2, .124), (.24, .124), (.275, .108), (.3, .104)], 4)
    low = [(z, 2 * .072 - y) for z, y in top]
    def case(t):
        t.lathe(C.x, C.y, C.z, [(0, -.046), (R0 - .008, -.046), (R0, -.036), (R0, .036), (R0 - .008, .046), (0, .046)], OAK, n=40, axis="x")
        t.prism(low[0:1] + low[1:] + top[::-1], .066, OAK, axis="x", bev=.006)
        t.box(0, -.052, -.07, .04, .05, .055, OAK, bev=.012)
    cast(b, OAK, case, voxel=.0042, smooth=5, tris=980)
    # dark line let into the case
    def inlay(s):
        P = [(s * .0335, y + (-.008 if y > .072 else .008), z) for z, y in top[5:-1:2]] + [(s * .0335, y + .008, z) for z, y in low[5:-1:2]][::-1]
        b.tube(P, .0018, OAK_D, n=3, closed=True)
    mirror(inlay)
    # a dial on each side
    needle = g.part("needle", tuple(C), dict(kind="swing", axis="x", angle=-2.5, time=1.1))
    def dial(s):
        boss(b, s * .043, C.y, C.z, [(.106, 0), (.107, .009), (.101, .0135), (.092, .007)], SILV, s, n=32)
        boss(b, s * .043, C.y, C.z, [(.093, .0062), (.0, .0062)], ENAM, s, n=32)
        x = s * .0498
        at = lambda a, r, dx=0.: (x + s * dx, C.y + r * cos(a), C.z + r * sin(a))
        # the storm half is blue
        F = [at(PI + PI * i / 14 if s > 0 else PI + PI * i / 14, .078, .0004) for i in range(15)]
        b.faces([at(0, 0, .0004)] + F, [((0, i + 1, i + 2) if s > 0 else (0, i + 2, i + 1)) for i in range(14)], STORM)
        for i in range(24):
            a = 2 * PI * i / 24
            q = .010 if i % 3 == 0 else .005
            b.faces([at(a - .012, .0905, .0006), at(a + .012, .0905, .0006), at(a + .014, .0905 - q, .0006), at(a - .014, .0905 - q, .0006)], [(0, 1, 2, 3)[::s]], ROBIN if i % 6 == 0 else STORM)
        # a sun on the fair side, a cloud with hail on the other
        c = at(PI / 2 - .1, .044, .0)
        boss(b, c[0], c[1], c[2], [(.0165, 0), (.0135, .0035), (0, .0045)], SUNY, s, n=14)
        for i in range(8):
            a = 2 * PI * i / 8
            p = lambda r, w: (c[0] + s * .0008, c[1] + r * cos(a + w), c[2] + r * sin(a + w))
            b.faces([p(.0195, -.17), p(.0195, .17), p(.0275, 0)], [(0, 1, 2)[::-s]], SUNY)
        c = at(-PI / 2 - .05, .044, .0)
        for dz, dy, r in ((-.013, -.002, .0085), (0, .006, .0125), (.013, -.001, .0095)):
            boss(b, c[0], c[1] + dy, c[2] + dz, [(r, 0), (r * .8, .0035), (0, .0045)], SNOWY, s, n=10)
        for k in range(3):
            b.box(c[0] + s * .001, c[1] - .022 - .004 * (k == 1), c[2] - .012 + .012 * k, .002, .007, .0026, SNOWY, bev=0)
        # the pointer
        w = needle
        X0 = s * (.0498 + .0065)
        w.cyl(X0 - .003, 0, 0, .0085, .006, SILV, n=12, axis="x")
        w.prism([(-.0035, 0), (-.0022, .045), (-.006, .05), (0, .073), (.006, .05), (.0022, .045), (.0035, 0), (.0025, -.024), (0, -.028), (-.0025, -.024)][::-1], .0022, ROBIN, x=X0, axis="x", bev=0)
        w.cyl(X0 - .0015, -.03, 0, .0065, .003, ROBIN, n=10, axis="x")
        # thermometer let into the neck
        b.box(s * .033, .058, .228, .006, .028, .076, ENAM, bev=.002)
        b.rod((s * .0375, .0695, .198), (s * .0375, .0695, .262), .0042, SILV, 6)
        b.rod((s * .0385, .0695, .198), (s * .0385, .0695, .24), .0046, ROBIN, 6)
        b.ball(s * .038, .0695, .197, .0075, ROBIN, sub=1)
        for k in range(7):
            b.box(s * .0364, .0785, .206 + k * .0085, .0012, .0055 if k % 2 else .003, .0014, STORM, bev=0)
    mirror(dial)
    # grip, fluted oak with silver rings
    GP = line([(-.052, -.03), (-.058, -.06), (-.068, -.1), (-.078, -.135)], 3)
    side_loft(b, GP, oval(1, 1, 14, 2.3), OAK, lambda k: (.0195 + .0025 * sin(k * 3), .0255 + .0025 * sin(k * 3)))
    for q in (.34, .48, .62, .76):
        i = q * (len(GP) - 1)
        a, c = GP[int(i)], GP[int(i) + 1]
        z, y = a[0] + (c[0] - a[0]) * (i % 1), a[1] + (c[1] - a[1]) * (i % 1)
        b.tube([(u, y, z + v) for u, v in oval(.0199 + .0025 * sin(q * 3), .0259 + .0025 * sin(q * 3), 12, 2.3)], .0021, OAK_D, n=3, closed=True)
    for (z, y), r in ((GP[1], 1.0), (GP[-1], 1.02)):
        b.tube([(.0225 * r * cos(2 * PI * j / 14), y + .006 * sin(2 * PI * j / 14) * .3, z + .0285 * r * sin(2 * PI * j / 14)) for j in range(14)], .0042, SILV, n=4, closed=True)
    b.lathe(0, -.153, -.0815, [(0, -.004), (.008, -.002), (.0105, .005), (.007, .011), (.016, .014), (.02, .021)], SILV, n=14)
    strap(b, curve([(0, -.03, -.004), (0, -.052, -.002), (0, -.066, .008)], 3), .008, .005, SILV, k=6)
    strap(b, curve([(0, -.032, .06), (0, -.066, .05), (0, -.085, .012), (0, -.078, -.035), (0, -.066, -.06)], 3), .009, .0045, SILV, k=6)
    # carrying handle: from the back of the case over to the gable
    strap(b, curve([(0, .15, -.112), (0, .19, -.132), (0, .228, -.122), (0, .238, -.096), (0, .238, -.0), (0, .228, .042), (0, .2, .06), (0, .166, .06)], 3), .014, .009, SILV, k=8)
    b.lathe(0, .238, -.1, [(.0105, 0), (.0145, .003), (.0165, .02), (.0175, .05), (.0165, .08), (.0145, .097), (.0105, .1)], OAK, n=12, axis="z")
    b.lathe(0, C.y + .092, .06, [(.013, -.003), (.013, .004), (.008, .009)], SILV, n=12)
    b.lathe(0, C.y + .076, -.112, [(.013, -.003), (.013, .004), (.008, .009)], SILV, n=12)
    # the weather house on the waist of the case
    hz, y0, y1 = .135, .108, .178
    b.box(0, y0 - .004, hz, .094, .009, .106, OAK_D, bev=.002)
    b.box(0, y0 - .02, hz, .05, .018, .06, OAK, bev=.004)
    W = [(hz - .044, y0), (hz + .044, y0), (hz + .044, y1), (hz, y1 + .042), (hz - .044, y1)]
    def door(t):
        for d in (-1, 1):
            t.box(0, y0 + .003, hz + d * .02, .2, .036, .026, OAK, bev=0)
            t.cyl(-.1, y0 + .039, hz + d * .02, .013, .2, OAK, n=12, axis="x")
    for s in (-1, 1):
        cut(b, ENAM, lambda t: t.prism(W, .006, ENAM, x=s * .027, axis="x", bev=0), door, bev=0)
        boss(b, s * .0285, y1 + .008, hz, [(.0085, 0), (.0085, .003), (.006, .004), (0, .004)], STORM, s, n=12)
        for d in (-1, 1):
            b.box(s * .031, y0 + .002, hz + d * .0405, .004, .066, .006, OAK_D, bev=0)
        b.box(s * .031, y1 - .012, hz, .004, .005, .086, OAK_D, bev=0)
        b.box(s * .031, y0 + .002, hz, .004, .056, .006, OAK_D, bev=0)
    for d in (-1, 1):
        b.box(0, y0, hz + d * .042, .05, y1 - y0, .005, ENAM, bev=0)
    roof = g.part("roof", (.0, y1 + .046, hz - .058), dict(kind="open", axis="x", angle=-1.15, when="reload"))
    # two slopes with snow lying on them, ridge along X
    for d in (-1, 1):
        n = Vector((0, .724, d * .69))
        t = Vector((0, -.69, d * .724))
        o = Vector((0, 0, .058))
        P = [o + t * -.002, o + t * .072]
        roof.beam(P[0] + n * .001, P[1] + n * .001, .084, .006, STORM, bev=0)
        for k in range(3):
            q = o + t * (.02 + .02 * k) + n * .005
            for i in range(6):
                roof.beam(q + X * (-.0345 + .0138 * i) - t * .011, q + X * (-.0345 + .0138 * i) + t * .0095 - n * .0005, .0125, .0036, SKY_D if (i + k) % 2 else STORM, bev=0)
    def snow(t):
        for x, r in ((-.034, .014), (-.014, .017), (.008, .0155), (.03, .0145)):
            t.ball(x, .003, .058, r, SNOWY, sub=2, s=(1.2, .75, 1.35))
        for x, d, q in ((-.026, -1, .022), (.018, -1, .026), (-.008, 1, .026), (.03, 1, .019)):
            t.ball(x, -.69 * q + .003, .058 + d * .724 * q, .012, SNOWY, sub=2, s=(1.3, .8, 1.2))
    cast(roof, SNOWY, snow, voxel=.004, smooth=5, tris=260)
    # the pair who live there, one out in fair weather, one in foul, on one beam
    f = g.part("pair", (0, y0 + .0055, hz), dict(kind="tick", axis="y", angle=.95, time=1.6))
    f.box(0, 0, 0, .009, .003, .044, OAK_D, bev=0)
    for d in (-1, 1):
        with f.at(0, .003, d * .02):
            c1, c2 = (ROBIN, STORM) if d > 0 else (SUNY, ROBIN)
            f.lathe(0, 0, 0, [(.0085, 0), (.0072, .008), (.004, .0165), (.0055, .021), (0, .023)], c1, n=8)
            f.ball(0, .0255, 0, .0045, MILK, sub=1)
            if d > 0:  # umbrella
                f.lathe(0, .0285, 0, [(.0125, 0), (.009, .0045), (0, .008)], c2, n=8)
            else:  # straw hat
                f.lathe(0, .028, 0, [(.0085, 0), (.0085, .001), (.0045, .0018), (.0038, .005), (0, .0055)], c2, n=8)
    # the horn: silver, eight leaves with a rib between them
    with b.at(0, .072, .285):
        b.lathe(0, 0, 0, [(.034, -.002), (.041, .002), (.041, .012), (.034, .016)], SILV, n=20, axis="z")
        rim = petals(b, [(.034, .012, 0), (.037, .035, .1), (.05, .06, .4), (.078, .082, .8), (.122, .098, 1)], 9, .12, SILV, k=3, inner=STORM, wave=.012)
        b.tube(rim, .0032, SILV, n=4, closed=True)
        for i in range(9):
            a = 2 * PI * (i + .5) / 9
            b.tube([(q * sin(a), q * cos(a), z) for q, z in ((.035, .014), (.037, .034), (.0485, .054), (.072, .072), (.106, .084))], .0022, OAK_D, n=3)
        b.lathe(0, 0, 0, [(0, .165), (.038, .165), (.041, .174), (.046, .178), (.048, .172), (.043, .13)], SILV, n=20, axis="z")
        b.lathe(0, 0, 0, [(.039, .1665), (0, .1665)], HOLE, n=20, axis="z")
    # weather pouring out of it: a wall of cloud with a tower that leans ahead
    def wall(t):
        for x, y, z, r in ((0, .175, .405, .05), (.045, .155, .41, .043), (-.048, .15, .405, .045), (.0, .215, .408, .043), (.088, .115, .41, .036), (-.09, .11, .408, .038), (.098, .06, .412, .036), (-.1, .055, .41, .037), (.078, .01, .415, .036), (-.08, .008, .413, .036),
                           (.038, -.022, .417, .036), (-.04, -.024, .418, .037), (.0, -.03, .42, .032), (.0, .142, .425, .031), (.055, .115, .43, .029), (-.055, .11, .432, .03), (.062, .055, .435, .026), (-.064, .05, .435, .026), (.036, .015, .437, .026), (-.034, .015, .437, .026), (.12, .085, .4, .024), (-.124, .08, .4, .025), (.028, .2, .43, .03), (-.03, .195, .432, .028)):
            t.ball(x, y, z, r, FROSTY, sub=3, s=(1, .97, .86))
    cast(b, FROSTY, wall, voxel=.005, smooth=1, tris=1330, soft=70)
    up = g.part("tower", (0, .212, .41), dict(kind="beat", size=.14))
    cast(up, FROSTY, lambda t: [t.ball(x, y, z, r, FROSTY, sub=3) for x, y, z, r in ((.036, .004, .002, .036), (-.036, .006, .0, .037), (.018, .024, .0, .036), (-.02, .03, .0, .03), (.004, .052, .012, .028), (.04, .06, .02, .023), (-.042, .058, .018, .024), (.002, .066, .034, .022), (.0, .062, -.03, .02), (.03, .06, -.018, .018), (-.03, .058, .044, .017), (.064, .058, .01, .015), (-.066, .056, .008, .015))], voxel=.0045, smooth=1, tris=420, soft=70)


# ================================================================ Water Organ: nine glass pipes over a white case, played from two rows of keys
LACQ = M("f5f1e6", .3, 0, edge="ffffff", vary=.02)
AQUA = M("18b3c4", .16, 0, glow=.12, edge="b8fbff", vary=.04, wear=.1)
AQUA_L = M("c2eef0", .14, 0, glow=.06, edge="ffffff", vary=.02, wear=.1)
TEAL = M("0f6f80", .35, 0, edge="7fdbe6", vary=.04)
FOAM = M("ffffff", .3, 0, glow=.15, edge="ffffff", vary=0, wear=0)
JET = M("6fe0ec", .15, 0, glow=.2, edge="ffffff", vary=.03, wear=.1)
ORGB = M("dca640", .32, .55, edge="ffe9ac")
EBONY = M("2a2c34", .35, 0, edge="757b8a")
IVOR = M("fffaf0", .28, 0, edge="ffffff", vary=.02, wear=0)


def organ_pipe(b, x, y, z, h, r, fill):
    """A glass pipe on a brass foot with a mouth to speak through, water in it up to a share of its height"""
    foot = .032
    b.lathe(x, y, z, [(.0055, 0), (r + .0012, foot - .008), (r + .0018, foot), (r, foot + .003)], ORGB, n=10)
    s = 1 if x >= 0 else -1
    lvl = foot + (h - foot) * fill
    b.lathe(x, y, z, [(r, foot), (r, lvl)], AQUA, n=10)
    b.lathe(x, y, z, [(r, lvl), (r, lvl + .003)], FOAM, n=10)
    b.lathe(x, y, z, [(r, lvl + .003), (r, h - .008)], AQUA_L, n=10)
    b.lathe(x, y, z, [(r, h - .01), (r + .003, h - .006), (r + .003, h), (0, h)], ORGB, n=10)
    # its mouth, on the outside
    b.prism([(z - r * .6, y + foot + .003), (z + r * .6, y + foot + .003), (z + r * .5, y + foot + .015), (z, y + foot + .024), (z - r * .5, y + foot + .015)], .005, ORGB, x=x + s * (r - .0008), axis="x", bev=0)
    b.box(x + s * (r + .0014), y + foot + .0045, z, .002, .005, r * .9, HOLE, bev=0)


@fused("gramophone+hose", muzzle=[0, .02, .52], L=dict(p=[0, -.082, .2]), mag=[.03, .05, -.09], off=[.12, -.1, -.14], act=[.075, .025, .12], junk=[[.045, -.018, .1], [-.045, -.018, .1], [0, .062, .3]],
       flash=dict(kind="fan", col="#bff6ff", size=.45), line="#8ff0ff", fx=[dict(kind="drip", at=[0, -.05, .5], when="always", col="#9ff0ff", n=2), dict(kind="steam", at=[0, .28, .18], when="hot", col="#e4fbff", n=4), dict(kind="drip", at=[0, .3, .17], when="fire", col="#d8fbff", n=8)])
def water_organ(g):
    b = g.body
    # the case: white lacquer, bowed out in the middle
    def case(t):
        side_loft(t, line([(-.085, .03), (-.05, .028), (.0, .024), (.1, .021), (.2, .02), (.262, .02)], 4), oval(1, 1, 24, 3.4), LACQ,
                  lambda k: (keys((0, .05), (.35, .056), (.7, .05), (1, .036))(k), keys((0, .026), (.35, .036), (.7, .038), (1, .034))(k)))
        t.box(0, -.04, .0, .04, .04, .056, LACQ, bev=.012)
        t.box(0, -.04, .2, .034, .04, .042, LACQ, bev=.012)
    cast(b, LACQ, case, voxel=.0042, smooth=5, tris=800)
    # keyboards: two rows of keys looking at the player, and knobs beside them
    b.prism([(-.112, .028), (-.02, .028), (-.02, .112), (-.034, .112), (-.045, .078), (-.07, .074), (-.072, .06), (-.112, .054)], .104, LACQ, axis="x", bev=.0025)
    for s in (-1, 1):
        b.prism([(-.118, .022), (-.018, .022), (-.012, .118), (-.036, .121), (-.052, .092), (-.082, .084), (-.092, .07), (-.118, .064)], .008, TEAL, x=s * .055, axis="x", bev=.002)
        for k in range(3):
            y, z = .034 + (k == 1) * .0 , -.104 + k * .022
            boss(b, s * .059, .043, z, [(.003, 0), (.0062, .006), (.0062, .01), (0, .012)], IVOR, s, n=8)
    kb = [g.part("keys" + str(k), (0, .0585 + .0215 * (k // 2), -.072 + .026 * (k // 2)), dict(kind="swing", axis="x", angle=(-.13, -.16)[k % 2], time=(.16, .28)[k % 2])) for k in range(4)]
    for m_ in (0, 1):
        for i in range(9):
            q = kb[m_ * 2 + (i in (1, 4, 6, 8))]
            q.box(-.0432 + i * .0108, -.002, -.0195, .0098, .0052, .037, IVOR, bev=0)
            if i in (0, 1, 3, 4, 5, 7):
                q.box(-.0378 + i * .0108, .0032, -.011, .0056, .0045, .021, EBONY, bev=0)
    # pipes, in two rows that stand between each other
    H = (.118, .142, .17, .2, .226, .246, .256, .238, .196)
    F = (.5, .72, .4, .62, .82, .5, .7, .44, .66)
    tops = []
    for i, h in enumerate(H):
        x, z, r = (.021 if i % 2 else -.021), .03 + i * .0245, .0112 + .0045 * h / .3
        organ_pipe(b, x, .05, z, h, r, F[i])
        tops.append((x, .05 + h, z))
    # white rack boards that hold them: one at the foot, one that climbs with them
    b.box(0, .054, .126, .084, .007, .232, ORGB, bev=.002)
    for s in (-1, 1):
        P = curve([(s * .043, .116, .01), (s * .043, .141, .053), (s * .043, .188, .108), (s * .043, .22, .163), (s * .043, .211, .213), (s * .043, .154, .24)], 3)
        strap(b, P, .0055, .017, LACQ, side=X, k=6)
        strap(b, [(p[0] + s * .0024, p[1], p[2]) for p in P], .0026, .0055, ORGB, side=X, k=4)
        # its two ends roll up into scrolls
        for (z0, y0), (dz, dy), q in (((.01, .116), (-1, -.3), 1), ((.24, .154), (.7, -1), -1)):
            S = []
            a0 = math.atan2(dy, dz)
            for k in range(7):
                r = .021 * (1 - k / 9)
                a = a0 + PI / 2 * -q + q * k * .8
                S.append((s * .043, y0 - .021 * sin(a0 - q * PI / 2) + r * sin(a), z0 - .021 * cos(a0 - q * PI / 2) + r * cos(a)))
            strap(b, S, .0055, lambda t: .015 - .008 * t, LACQ, side=X, k=5)
            b.cyl(s * .043 - .005, S[-1][1], S[-1][2], .0062, .01, ORGB, n=10, axis="x")
        # a panel in the side of the case
        boss(b, s * .0525, .02, .1, [(.021, -.004), (.021, .0025), (.0165, .004), (.016, .002)], ORGB, s, n=20)
        boss(b, s * .0525, .02, .1, [(.0165, .0024), (0, .0024)], AQUA, s, n=20)
    for y, z in ((.141, .053), (.22, .163)):
        b.rod((-.043, y, z), (.043, y, z), .0035, ORGB, 6)
    # jets: the water springs from every pipe and falls to the side
    for q, idx in ((0, (0, 3, 6)), (1, (1, 4, 7)), (2, (2, 5, 8))):
        c = tops[idx[1]]
        w = g.part("jets" + str(q), (0, c[1] - .004, c[2]), dict(kind="beat", size=(.1, .16, .13)[q]))
        for i in idx:
            x, y, z = (tops[i][0], tops[i][1] - c[1] + .004, tops[i][2] - c[2])
            s = 1 if x > 0 else -1
            k = .7 + .9 * H[i]
            J = curve([(x, y - .004, z), (x + s * .003, y + .03 * k, z + .003), (x + s * .017, y + .049 * k, z + .008), (x + s * .036, y + .039 * k, z + .013), (x + s * .049, y + .008 * k, z + .017)], 2)
            w.tube(J, .0072, JET, n=4, r2=.004)
            e = J[-1]
            w.ball(e[0] + s * .002, e[1] - .01, e[2], .0062, FOAM, sub=1, s=(.8, 1.3, .8))
    # the lowest pipe lies down and is the horn
    b.lathe(0, .02, .25, [(.034, 0), (.0385, .003), (.0385, .012), (.03, .017)], ORGB, n=20, axis="z")
    b.lathe(0, .02, .25, [(.0285, .012), (.0285, .062)], AQUA, n=20, axis="z", soft=60)
    for i in range(6):
        a = i * PI / 3 + .3
        b.rod((.0305 * cos(a), .02 + .0305 * sin(a), .262), (.0305 * cos(a), .02 + .0305 * sin(a), .315), .0024, ORGB, 5)
    bell = g.part("bell", (0, .02, .3), dict(kind="slide", by=[0, 0, .022], back=.4))
    bell.lathe(0, 0, 0, [(.0, .006), (.034, .008), (.034, .021), (.0298, .026), (.031, .08), (.0375, .122), (.05, .157), (.07, .182), (.095, .197), (.098, .203), (.094, .206), (.084, .199)], ORGB, n=26, axis="z", soft=60)
    bell.lathe(0, 0, 0, [(.085, .1985), (.06, .18), (.042, .15), (.032, .115), (0, .112)], TEAL, n=26, axis="z", soft=60)
    for z, r in ((.05, .0302), (.118, .0368)):
        bell.torus(0, 0, z, r + .0012, .0034, LACQ, n=20, k=3, axis="z")
    bell.lathe(0, 0, .1, [(0, .055), (.02, .05), (.024, .03), (.024, .012)][::-1], AQUA, n=14, axis="z")
    # stop tap at the side of the throat
    b.rod((0, .02, .288), (.052, .02, .288), .0075, ORGB, 8)
    t = g.part("tap", (.056, .02, .288), dict(kind="step", axis="x", angle=.785, time=.3))
    t.cyl(-.004, 0, 0, .0085, .009, ORGB, n=10, axis="x")
    for i in range(4):
        a = i * PI / 2 + .4
        t.rod((0, 0, 0), (0, .019 * cos(a), .019 * sin(a)), .0034, ORGB, 5)
        t.ball(0, .021 * cos(a), .021 * sin(a), .0056, IVOR, sub=1)
    # grips: white, with teal cord round the back one
    GP = line([(.0, -.034), (-.006, -.07), (-.018, -.112), (-.028, -.142)], 3)
    side_loft(b, GP, oval(1, 1, 14, 2.4), TEAL, lambda k: (.0185 + .002 * sin(k * PI), .0245 + .003 * sin(k * PI)))
    side_loft(b, [(-.0265, -.138), (-.029, -.145), (-.031, -.152), (-.0315, -.1535)], oval(1, 1, 14, 2.4), ORGB, lambda k: (.0205 - .004 * k * k, .0265 - .004 * k * k))
    for s in (-1, 1):
        b.prism([(-.02 + .009 * cos(2 * PI * i / 10), -.088 + .02 * sin(2 * PI * i / 10)) for i in range(10)], .004, IVOR, x=s * .0195, axis="x", bev=.001)
    b.lathe(0, -.136, .2, [(0, -.004), (.012, -.002), (.0165, .005), (.0125, .013), (.014, .017), (.0195, .04), (.0185, .062), (.0145, .078), (.0145, .084), (.0195, .09), (.02, .098), (.016, .104)], LACQ, n=12)
    b.torus(0, -.0525, .2, .0165, .003, ORGB, n=14, k=4)
    strap(b, curve([(0, -.022, .034), (0, -.045, .037), (0, -.06, .046)], 2), .008, .005, ORGB, k=6)
    strap(b, curve([(0, -.02, .096), (0, -.055, .092), (0, -.078, .06), (0, -.078, .025), (0, -.07, .008)], 3), .009, .0045, ORGB, k=5)
    # hose from the reel into the back of the case, white with a stripe
    P = curve([(0, .012, -.08), (.0, -.0, -.12), (.004, -.05, -.18), (.03, -.13, -.21), (.1, -.19, -.17), (.18, -.2, -.16), (.25, -.17, -.23), (.3, -.08, -.33), (.3, .02, -.42)], 3)
    b.tube(P, .021, LACQ, n=8)
    b.tube([(p[0], p[1] + .0145, p[2] + .0115) for p in P[1:]], .0085, TEAL, n=3)
    b.lathe(0, .012, -.108, [(.0, 0), (.028, .0), (.031, .003), (.031, .014), (.028, .017), (.034, .02), (.034, .028)], ORGB, n=14, axis="z")
    # worn on the back: a reel in white and brass with a glass of water for a hub
    r = g.loose("x_hosereel")
    for s in (-1, 1):
        x = s * .09
        r.lathe(x, 0, 0, [(.238, -.012), (.275, -.012), (.28, .0), (.275, .012), (.238, .012)], LACQ, n=22, axis="x")
        for i in range(5):
            a = i * PI / 2.5
            r.rod((x, .05 * cos(a), .05 * sin(a)), (x, .24 * cos(a), .24 * sin(a)), .013, ORGB, 5, r2=.009)
        boss(r, x, 0, 0, [(.075, -.012), (.078, .01), (.06, .02), (.055, .016)], ORGB, s, n=16)
        boss(r, x, 0, 0, [(.057, .014), (.03, .034), (0, .04)], AQUA, s, n=14)
    for i in range(3):
        r.torus(-.052 + i * .052, 0, 0, .2, .032, LACQ if i != 1 else TEAL, n=16, k=4, axis="x")
    r.box(0, -.1, .2, .16, .34, .05, TEAL, bev=.012)


# ================================================================ Sea Shanty: a concertina squeezed round the barrel, an anchor for a harpoon, a keg in the shoulder
ROSE = M("d43a5a", .5, 0, edge="ff9fb0", vary=.05)
ROSE_D = M("8e1f3b", .6, 0, edge="d86a80", vary=.05)
PAPER = M("ffe3d6", .6, 0, edge="ffffff", vary=.03, wear=.1)
NAVYB = M("24386e", .38, .05, edge="86a0de", vary=.04)
NICK = M("cbd2d6", .3, .5, edge="ffffff", vary=.03)
KEG = M("c98644", .5, 0, vary=.16, scale=10, streak=.25, edge="edbd80")
KEG_D = M("9a5d2b", .55, 0, vary=.14, scale=10, streak=.2, edge="cf945a")
ROPEY = M("e6d3a3", .85, 0, vary=.12, scale=30, edge="fff0c8")
LINEN = M("f8f2e4", .6, 0, edge="ffffff", vary=.03)
IRONN = M("6f819b", .36, .45, edge="d6e4f6", vary=.04)


def hexa(R, ch=.13):
    """A six-sided ring with its corners taken off, flat on top: [(x, y)...]"""
    o = []
    for i in range(6):
        a = i * PI / 3
        for d in (-ch, ch):
            o.append((R * cos(a + d), R * sin(a + d)))
    return o


def hexloft(m, prof, mat, y=0., z=0., cap=True, soft=30, ch=.13):
    """Six-sided skin along Z: prof = [(radius, z)...]"""
    vs, fs = [], []
    n = 12
    for R, q in prof:
        vs += [(x, y + v, z + q) for x, v in hexa(R, ch)]
    for i in range(len(prof) - 1):
        fs += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    if cap:
        fs += [tuple(range(n))[::-1], tuple(range((len(prof) - 1) * n, len(prof) * n))]
    m.faces(vs, fs, mat, soft=soft)


def fret(m, R, th, mat, y, z, hub, n=12):
    """A six-sided plate, sawn through in a pattern of leaves and pearls"""
    def away(t):
        for i in range(6):
            a = PI / 6 + i * PI / 3
            for d, q, k in ((0, .7, .115),):
                t.cyl(q * R * cos(a + d), y + q * R * sin(a + d), z - .02, k * R, .05, mat, n=10, axis="z")
            c = i * PI / 3
            u, w = Vector((cos(c), sin(c), 0)), Vector((-sin(c), cos(c), 0))
            o = Vector((0, y, z - .02))
            t.prism([tuple((o + u * R * a_ + w * R * b_))[:2] for a_, b_ in ((.46, 0), (.64, -.105), (.9, 0), (.64, .105))], .05, mat, z=z, axis="z", bev=0)
    o = [(x, y + v) for x, v in hexa(R)]
    cut(m, mat, lambda t: t.prism(o, th, mat, z=z, axis="z", bev=0), lambda t: (away(t), t.cyl(0, y, z - .02, hub, .05, mat, n=16, axis="z")), bev=0)


def anchor(m, L, w, wood, iron, rope, k=1.):
    """A harpoon out of a belaying pin and an anchor: the crown leads, the arms trail and hold. Its crown at z = L, shank back along -Z"""
    m.lathe(0, 0, 0, [(0, L), (.010 * k, L - .012 * k), (.0125 * k, L - .03 * k), (.0105 * k, L - .07 * k), (.0095 * k, L - .2 * k), (.012 * k, L - .215 * k)][::-1], iron, n=8, axis="z")
    # the crossbar, a knob at each end
    m.rod((-.05 * w, 0, L - .118 * k), (.05 * w, 0, L - .118 * k), .0062 * k, iron, 6)
    for s in (-1, 1):
        m.ball(s * .05 * w, 0, L - .118 * k, .0095 * k, iron, sub=1)
    P = curve([(0, .0, L - .016 * k), (0, .045 * w, L - .021 * k), (0, .08 * w, L - .05 * k), (0, .096 * w, L - .094 * k)], 3)
    for s in (-1, 1):
        strap(m, [(p[0], s * p[1], p[2]) for p in P], lambda t: (.024 - .009 * t) * k, lambda t: (.022 - .009 * t) * k, iron, side=X, k=6)
        e = P[-2]
        d = Vector((0, s * .2, -1)).normalized()
        c = Vector((0, s * e[1], e[2]))
        n = Vector((0, s, .2)).normalized()
        o = [c - d * .042 * k - n * .003, c + X * .031 * k + d * .012 * k, c + d * .04 * k + n * .006, c - X * .031 * k + d * .012 * k]
        solid(m, [tuple(q + n * .004 * k) for q in o] + [tuple(q - n * .004 * k) for q in o], [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], iron, 20)


@fused("gramophone+harpoon", muzzle=[0, .03, .52], line="#ffd9a0", L=dict(p=[0, -.098, .19]), sight=[0, .152, -.02], butt=[0, -.035, -.335], mag=[0, .06, .46], off=[.1, .1, .3], act=[.12, .03, .062], turn=.04, item=["x_harpoon", .8],
       junk=[[0, -.055, .33], [.05, -.1, .08], [-.05, -.1, .08]], flash=dict(kind="bloom", col="#ffe9c8", size=.5),
       fx=[dict(kind="steam", at=[.06, .03, .33], when="fire", col="#fff4e6", n=3), dict(kind="steam", at=[-.06, .03, .33], when="fire", col="#fff4e6", n=3), dict(kind="drip", at=[0, -.02, .56], when="always", col="#bfe6ff", n=1)])
def sea_shanty(g):
    b = g.body
    Yc, R = .03, .112
    # barrel through the middle
    b.cyl(0, Yc, .02, .021, .4, IRONN, n=14, axis="z")
    # the end the player looks at: navy box, nickel fretwork over rose felt, two hands of buttons
    hexloft(b, [(R * .9, .03), (R * 1.0, .034), (R * 1.03, .04), (R * 1.03, .066), (R * .98, .071)], NAVYB, Yc)
    hexloft(b, [(R * .93, .0285), (R * .93, .031)], ROSE_D, Yc)
    fret(b, R * .93, .004, NICK, Yc, .0265, .03)
    for i in range(6):
        a = PI / 6 + i * PI / 3
        for q in (-1, 1):
            c = Vector((R * .815 * cos(a) - q * .034 * sin(a), Yc + R * .815 * sin(a) + q * .034 * cos(a), .0245))
            b.lathe(*c, [(0, -.0035), (.0044, 0)], NICK, n=6, axis="z")
    bt = [g.part("buttons" + str(k), (0, Yc, .0245), dict(kind="slide", by=[0, 0, .007], back=(.1, .22)[k])) for k in range(2)]
    for s in (-1, 1):
        for i in range(5):
            for j in range(2):
                x, y = s * (.045 + .015 * j), (i - 2) * .0145 + .004 * j
                bt[(i + j) % 2].lathe(x, y, 0, [(0, -.0115), (.0048, -.0095), (.005, .004)], (PAPER, NICK)[(i == 2)], n=7, axis="z")
    # the bellows: every fold is loose and gives its share when it is squeezed
    N, z0, z1 = 7, .071, .275
    w = (z1 - z0) / N
    SQ = -.062
    for k in range(N):
        zc = z0 + w * (k + .5)
        f = g.part("fold" + str(k), (0, Yc, zc), dict(kind="slide", by=[0, 0, round(SQ * (k + .5) / N, 4)], back=.5))
        hexloft(f, [(R * .8, -w * .5), (R * .975, -w * .13)], ROSE, cap=False)
        hexloft(f, [(R * .975, -w * .13), (R * 1.0, -w * .06), (R * 1.0, w * .06), (R * .975, w * .13)], NICK if k in (0, N - 1) else ROSE_D, cap=False)
        hexloft(f, [(R * .975, w * .13), (R * .8, w * .5)], ROSE, cap=False)
        # nickel on the corners
        for i in range(6):
            c = i * PI / 3
            with f.at(R * .985 * cos(c), R * .985 * sin(c), 0, rz=c):
                f.box(0, -.0125, 0, .007, .025, w * .36, NICK, bev=0)
    # the far end, which goes in and out, opens into a horn of six leaves
    h = g.part("end", (0, Yc, z1), dict(kind="slide", by=[0, 0, SQ], back=.5))
    hexloft(h, [(R * .98, 0), (R * 1.03, .005), (R * 1.03, .028), (R * .96, .034)], NAVYB)
    fret(h, R * .9, .004, NICK, 0, .0355, .036)
    hexloft(h, [(R * .9, .0325), (R * .9, .0345)], ROSE_D)
    h.lathe(0, 0, .034, [(.024, 0), (.036, 0), (.038, .004), (.035, .01), (.033, .012)], NICK, n=18, axis="z")
    rim = petals(h, [(.032, .044, 0), (.037, .076, .15), (.05, .107, .45), (.078, .134, .8), (.12, .15, 1.0)], 6, .2, NICK, k=4, inner=ROSE, wave=.02)
    h.tube(rim, .0036, NICK, n=4, closed=True)
    for i in range(6):
        a = 2 * PI * (i + .5) / 6
        h.tube([(q * sin(a), q * cos(a), z) for q, z in ((.0345, .046), (.041, .082), (.063, .115), (.103, .13))], .0032, NAVYB, n=3)
    # keel under it all, the left hand's place
    kl = [(-.03, -.045), (.0, -.062), (.05, -.088), (.12, -.094), (.22, -.094), (.29, -.092), (.33, -.078), (.36, -.05), (.366, -.022)]
    side_loft(b, line(kl, 2), oval(1, 1, 10, 2.6), NAVYB, lambda t: (keys((0, .02), (.35, .021), (.75, .019), (1, .012))(t), keys((0, .02), (.35, .013), (.75, .012), (1, .009))(t)))
    b.lathe(0, Yc, .352, [(.021, 0), (.029, .002), (.029, .02), (.021, .022)], NICK, n=16, axis="z")
    b.box(0, -.03, .3635, .018, .035, .014, NICK, bev=.003)
    for z in (.105, .275):
        side_loft(b, [(z - .005, -.0942), (z + .005, -.0942)], oval(1, 1, 12, 2.6), NICK, lambda t: (.0222, .0148))
    # neck and wrist: navy, with the line wound round it
    st = [(0, .005, .034, .028, .036), (0, -.012, .0, .0235, .032), (0, -.02, -.05, .019, .024), (0, -.028, -.12, .018, .021), (0, -.034, -.19, .022, .027), (0, -.035, -.215, .034, .038)]
    loft(b, st, NAVYB, n=12, step=2)
    for i in range(7):
        z = -.075 - i * .0145
        ring(b, (0, -.0225 - .0085 * i / 6 - .002, z), (.0, .1, 1), .0245 + .0008 * abs(i - 3), .0076, ROPEY, n=11, k=4)
    # the keg: staves, four hoops, a bung
    Kz, Ky = -.27, -.035
    kr = lambda t: .046 + .0125 * (1 - (2 * t - 1) ** 2)
    n = 20
    vs = []
    for i in range(7):
        t = i / 6
        for j in range(2 * n // 2):
            a = 2 * PI * j / n
            vs.append((kr(t) * cos(a), Ky + kr(t) * sin(a), Kz - .065 + .13 * t))
    for c_, mt in ((0, KEG), (1, KEG_D)):
        b.faces(vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(6) for j in range(n) if (j // 2 % 2) == c_], mt, soft=60)
    for z, s in ((-.065, -1), (.065, 1)):
        b.lathe(0, Ky, Kz + z, [(.046, 0), (.0475, s * .003), (.041, s * .003), (.04, -s * .003), (0, -s * .003)][::s], KEG, n=16, axis="z")
    for t in (.07, .27, .73, .93):
        b.lathe(0, Ky, Kz - .065 + .13 * t, [(kr(t - .045) + .0004, -.0065), (kr(t) + .0026, -.004), (kr(t) + .0026, .004), (kr(t + .045) + .0004, .0065)], NICK, n=16, axis="z")
    b.lathe(0, Ky + .057, Kz, [(.0135, 0), (.0135, .003), (.009, .004), (.0085, .011), (0, .012)], KEG_D, n=10)
    # leather-soft pad on its end
    b.lathe(0, Ky, -.338, [(0, -.006), (.024, -.0045), (.033, .001), (.034, .008)], ROSE_D, n=16, axis="z")
    # grip in a sailor's stripes
    GP = line([(-.0, -.03), (-.006, -.062), (-.018, -.1), (-.028, -.132)], 3)
    m = len(GP) - 1
    for i in range(m):
        side_loft(b, GP[i:i + 2], oval(1, 1, 12, 2.4), NAVYB if i % 2 else LINEN, lambda k, i=i: (.0195 + .002 * sin((i + k) / m * PI), .0255 + .003 * sin((i + k) / m * PI)))
    side_loft(b, [(-.027, -.13), (-.0295, -.137), (-.031, -.142)], oval(1, 1, 14, 2.4), NICK, lambda k: (.0215 - .004 * k * k, .0275 - .004 * k * k))
    strap(b, curve([(0, -.02, .036), (0, -.043, .038), (0, -.056, .046)], 2), .008, .005, NICK, k=6)
    strap(b, curve([(0, -.075, .06), (0, -.09, .045), (0, -.088, .02), (0, -.072, -.003)], 3), .009, .0045, NICK, k=5)
    # crank on the side: winds the line in and plays the tune
    boss(b, .094, Yc, .052, [(.02, -.004), (.02, .006), (.013, .01), (.008, .011), (.008, .02), (0, .02)], NICK, 1, n=16)
    c = g.part("crank", (.114, Yc, .052), dict(kind="spin", axis="x", idle=0, fire=2.2))
    strap(c, [(0, 0, 0), (.004, .02, 0), (.006, .042, 0)], .0115, .006, NICK, side=Z, k=6)
    c.cyl(-.003, 0, 0, .009, .008, NICK, n=10, axis="x")
    c.lathe(.007, .042, 0, [(.004, 0), (.004, .004), (.0085, .006), (.0095, .016), (.0075, .026), (0, .028)], PAPER, n=10, axis="x")
    # the ribbon of a sailor's cap tied behind the keg's neck
    q = g.part("ribbon", (-.03, -.02, -.19), dict(kind="lag", axis="x", angle=.3))
    for i, (dz, L_) in enumerate(((-.012, .12), (.016, .1))):
        P = curve([(-.004, 0, 0), (-.012 - .004 * i, -.03, dz * .6), (-.008, -.07, dz * 1.6), (-.016, -L_, dz * 2.4)], 3)
        strap(q, P, .021, .0022, NAVYB, side=Z, k=4)
        strap(q, [(p[0] - .0013, p[1], p[2]) for p in P], .0035, .0022, LINEN, side=Z, k=4)
    for d in (-1, 1):
        strap(q, curve([(-.004, 0, 0), (-.013, .016, d * .02), (-.012, .008, d * .04), (-.008, -.008, d * .034), (-.004, 0, 0)], 3), .018, .0024, NAVYB, side=(1, .3, 0), k=4)
    q.ball(-.007, 0, 0, .0085, NAVYB, sub=1)
    # the anchor, loaded
    a = g.part("anchor", (0, Yc, .435), dict(kind="slide", by=[0, 0, .12], back=.7, also=dict(kind="drop", by=[0, .03, .12])))
    with a.at(0, 0, 0, rz=-.7):
        anchor(a, .165, 1.12, KEG, IRONN, ROPEY)
    a.lathe(0, 0, -.045, [(.0, 0), (.0165, .0), (.0185, .02), (.018, .06), (.0135, .075), (.016, .082), (.0135, .09), (.012, .1)], KEG, n=12, axis="z")
    for z in (.058, .069, .08):
        a.torus(0, 0, z, .0125, .0056, ROPEY, n=9, k=4, axis="z")
    b.tube(curve([(.012, .012, .5), (.026, -.01, .478), (.028, -.04, .43), (.017, -.066, .37), (.016, -.107, .3), (.014, -.109, .2), (.016, -.105, .1), (.022, -.07, .02), (.024, -.045, -.04), (.02, -.035, -.075)], 2), .0052, ROPEY, n=5)
    # what flies out
    k = g.loose("x_harpoon")
    k.lathe(0, 0, -.4, [(0, 0), (.024, .004), (.029, .03), (.027, .08), (.022, .1), (.026, .112), (.026, .122), (.019, .13), (.019, .46), (0, .462)], KEG, n=10, axis="z")
    anchor(k, .44, 2.0, KEG, IRONN, ROPEY, k=1.9)
    for z in range(4):
        k.torus(0, 0, -.13 + z * .026, .022, .013, ROPEY, n=9, k=4, axis="z")
    k.torus(0, 0, -.39, .032, .009, NICK, n=12, k=4, axis="x")


# ================================================================ Crescendo: a conductor's baton held through a treble clef; its lash is a line of music that swells into a cymbal
JET_B = M("23232b", .3, .05, edge="8a8a9a", vary=.03)
IVORY_W = M("faf6ea", .3, 0, edge="ffffff", vary=.02)
SHEET = M("fff9ea", .6, 0, glow=.06, edge="ffffff", vary=.02, wear=.1)
CLEF = M("f0b840", .32, .38, edge="fff0ba", vary=.03)
CYMB = M("f0c052", .32, .5, edge="fff2c0", vary=.05, scale=14)


def flat(m, polys, n, mat):
    """Thin flat shapes, each turned so that it faces along its n"""
    vs, fs = [], []
    for P, w in zip(polys, n):
        P = [Vector(p) for p in P]
        a = sum(((P[i] - P[0]).cross(P[i + 1] - P[0]) for i in range(1, len(P) - 1)), Vector((0, 0, 0)))
        if a.dot(w) < 0:
            P = P[::-1]
        fs.append(tuple(range(len(vs), len(vs) + len(P))))
        vs += [tuple(p) for p in P]
    m.faces(vs, fs, mat, soft=50)


def stave(m, P, W, side, note=(), w0=.058, th=.0016):
    """A ribbon of music along P: five lines on both faces. W(t): its width, side(i): the way it is wide. note = [(place along 0..1, line -2..2, size, tails)...]"""
    P = [Vector(p) for p in P]
    N = len(P)
    f = []
    for i, p in enumerate(P):
        t = (P[min(N - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        a = Vector(side(i))
        a = (a - t * a.dot(t)).normalized()
        f.append((p, t, a, t.cross(a), W(i / (N - 1)) / 2))
    vs, fs = [], []
    for p, t, a, n, w in f:
        vs += [p + a * w + n * th, p - a * w + n * th, p - a * w - n * th, p + a * w - n * th]
    for i in range(N - 1):
        fs += [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for j in range(4)]
    fs += [(0, 1, 2, 3), tuple(range(4 * N - 4, 4 * N))[::-1]]
    solid(m, [tuple(v) for v in vs], fs, SHEET, 60)
    for q in (1, -1):
        A, B = [], []
        for l in range(-2, 3):
            c = [p + a * (l * w * .32) + n * q * (th + .0011) for p, t, a, n, w in f]
            e = [a * (.016 * w + .0006) for p, t, a, n, w in f]
            for i in range(N - 1):
                A.append((c[i] + e[i], c[i] - e[i], c[i + 1] - e[i + 1], c[i + 1] + e[i + 1]))
                B.append(f[i][3] * q)
        flat(m, A, B, JET_B)
    for u, l, s, tails in note:
        i = min(N - 2, int(u * (N - 1)))
        r = u * (N - 1) - i
        p, t, a, n, w = f[i]
        p = p.lerp(f[i + 1][0], r)
        c = p + a * (l * w * .3)
        for q in (1, -1):
            o = n * q * (th + .0019)
            S = [[c + o + (t * cos(2 * PI * k / 9) * .0112 + a * (sin(2 * PI * k / 9) * .0078 + cos(2 * PI * k / 9) * .0034)) * s for k in range(9)]]
            x0 = c + o + t * .009 * s
            H = .035 * s
            S.append([x0 + t * .0016 * s, x0 + t * .0016 * s + a * H, x0 - t * .0018 * s + a * H, x0 - t * .0018 * s])
            for k in range(tails):
                y = x0 + a * (H - k * .01 * s)
                S.append([y, y - a * .0105 * s, y - a * .019 * s + t * .0125 * s, y - a * .0175 * s + t * .0165 * s, y - a * .009 * s + t * .0105 * s])
            flat(m, S, [n * q] * len(S), JET_B)


def cymbal(m, R, k=1., n=24):
    """Lies across Z, its bell ahead"""
    m.lathe(0, 0, 0, [(0, -.004 * k), (R * .2, -.003 * k), (R * .26, -.012 * k), (R, -.018 * k), (R * 1.01, -.0165 * k), (R * .62, -.0045 * k), (R * .3, .0015 * k), (R * .24, .012 * k), (R * .12, .017 * k), (0, .018 * k)], CYMB, n=n, axis="z", soft=40)


@fused("gramophone+whip", muzzle=[0, 0, .4], line="#ffe08a", junk=[[.018, .012, .29], [-.018, .012, .29], [0, .045, .055]], mag=[.08, -.05, .3], off=[.12, -.1, .16], act=[.08, -.06, .28],
       flash=dict(kind="ring", col="#ffe9a8", size=.5), fx=[dict(kind="glow", at=[0, 0, .4], when="hot", col="#ffe08a", n=4), dict(kind="spark", at=[0, 0, .4], when="fire", col="#fff0b8", n=5)])
def crescendo(g):
    b = g.body
    # the handle: ivory between two black swellings, a gold thread wound round it
    b.lathe(0, 0, 0, [(0, -.128), (.013, -.127), (.021, -.12), (.0265, -.108), (.0255, -.095), (.0205, -.078), (.0195, -.055), (.0215, -.03), (.022, -.008), (.0195, .018), (.0205, .035), (.0255, .046), (.026, .058), (.021, .068), (.0165, .078), (.0165, .13), (0, .13)], JET_B, n=18, axis="z", soft=60)
    prof = [(-.076, .0213), (-.055, .0207), (-.03, .0227), (-.008, .0232), (.018, .0207), (.031, .0212)]
    def rk(t):
        z = -.076 + .107 * t
        for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
            if z <= z1 + 1e-6:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return prof[-1][1]
    b.lathe(0, 0, 0, [(rk(i / 8) + .0004, -.076 + .107 * i / 8) for i in range(9)], IVORY_W, n=18, axis="z", soft=60)
    helix(b, 0, .0021, -.074, .03, 6, CLEF, per=11, n=4, rk=lambda t: rk(t) + .001)
    for z, r in ((-.0785, .0218), (.0325, .0216)):
        b.torus(0, 0, z, r, .0034, CLEF, n=18, k=5, axis="z")
    # the clef: one stroke of a broad pen, thick on the bows, thin where it turns
    K = [(0, .0, -.122), (.004, .05, -.108), (.006, .083, -.05), (.004, .082, .02), (0, .05, .083), (-.004, -.01, .108), (-.004, -.07, .08), (-.003, -.106, .01), (-.002, -.1, -.07), (0, -.055, -.128), (.0, .01, -.15), (.002, .075, -.135), (.006, .135, -.078), (.01, .183, -.008), (.011, .226, .04), (.009, .262, .053), (.004, .282, .036), (-.001, .272, .012), (-.005, .235, .004),
         (-.009, .16, .017), (-.01, .08, .033), (-.0095, .0, .049), (-.0085, -.08, .064), (-.007, -.135, .074), (-.004, -.168, .066), (0, -.182, .038), (.001, -.172, .012), (.001, -.155, .008)]
    P = curve(K, 4)
    pen = keys((0, .009), (.06, .017), (.13, .011), (.2, .02), (.28, .03), (.35, .021), (.42, .014), (.5, .022), (.56, .013), (.61, .009), (.66, .012), (.72, .019), (.8, .02), (.88, .012), (1, .01))
    strap(b, P, lambda t: .0085 + .3 * pen(t), pen, CLEF, side=X, k=8, sq=.7)
    b.ball(.001, -.15, .014, .0205, CLEF, sub=2, s=(.75, 1, 1))
    b.ball(0, .0, -.13, .0095, CLEF, sub=1)
    # the stave runs through it: a collar holds the clef to the handle
    b.lathe(0, 0, .036, [(.024, 0), (.0285, .003), (.0285, .019), (.024, .022)], CLEF, n=18, axis="z")
    # record on the end
    r = g.part("record", (0, 0, -.142), dict(kind="spin", axis="z", idle=.5, fire=2.5))
    r.lathe(0, 0, 0, [(0, -.0055), (.0055, -.0045), (.0055, -.003), (.016, -.003), (.0165, -.002)], CLEF, n=18, axis="z")
    r.lathe(0, 0, 0, [(.0155, -.002), (.021, -.0018), (.023, -.0026), (.028, -.0014), (.03, -.0026), (.035, -.0014), (.037, -.0026), (.043, -.0018), (.044, 0), (.043, .002), (0, .003)], JET_B.but(wear=.1), n=26, axis="z", soft=20)
    r.faces([(.0065, -.004, -.0034), (.0125, -.0035, -.0034), (.0125, .0035, -.0034), (.0065, .004, -.0034)], [(0, 1, 2, 3)[::-1]], IVORY_W)
    b.cyl(0, 0, -.14, .006, .014, CLEF, n=10, axis="z")
    # the horn, black with a gold lip, gold within
    h = g.part("horn", (0, 0, .125), dict(kind="slide", by=[0, 0, .03], back=.35))
    prf = [(.0205, 0, 0), (.022, .028, .05), (.027, .054, .3), (.038, .078, .7), (.064, .1, 1.)]
    rim = petals(h, prf, 10, .1, JET_B, k=3, inner=CLEF, wave=.008)
    h.tube(rim, .0032, CLEF, n=4, closed=True)
    h.lathe(0, 0, 0, [(.0165, -.007), (.0235, -.005), (.0245, .002), (.0205, .008)], CLEF, n=18, axis="z")
    for i in range(5):
        a = 2 * PI * (i * 2 + .5) / 10
        h.tube([(q * sin(a), q * cos(a), z) for q, z in ((.0212, .01), (.0238, .034), (.03, .058), (.044, .079), (.056, .087))], .0016, CLEF, n=3)
    # the stick
    b.lathe(0, 0, 0, [(.0105, .13), (.0108, .2), (.0098, .25), (.0075, .33), (.0058, .378), (0, .378)], IVORY_W, n=12, axis="z")
    b.lathe(0, 0, 0, [(.0072, .355), (.0085, .358), (.0085, .366), (.0065, .37), (.007, .384), (.0095, .392), (.007, .4), (0, .402)], CLEF, n=12, axis="z")
    for z in (.262, .272):
        b.torus(0, 0, z, .0092, .0016, CLEF, n=12, k=4, axis="z")
    # the lash, curled up under the tip like a gymnast's ribbon
    l = g.part("lash", (0, 0, .385), dict(kind="lash"))
    N, L_ = 54, []
    for i in range(N):
        t = i / (N - 1)
        a = PI * .5 - t * 2 * PI * 2.15
        R = .018 + .078 * min(1, t * 5) ** .8 + .03 * t
        L_.append((R * cos(a) * .95, -.012 - .05 * min(1, t * 8) - .215 * t, -.085 * min(1, t * 6) + R * sin(a)))
    out = lambda i: (lambda c: (c[0] * 3.2, .1, (c[2] + .085) * 3.2))(L_[i])
    notes = [(.17, -1, .62, 1), (.245, 0, .7, 0), (.315, -2, .78, 1), (.385, -1, .86, 2), (.46, 0, .92, 0), (.535, -2, 1.02, 1), (.615, -1, 1.1, 2), (.695, 0, 1.16, 1), (.78, -2, 1.28, 0), (.87, -1.5, 1.42, 2)]
    stave(l, L_, lambda t: .016 + .056 * min(1, t * 5) + .014 * t, out, notes)
    e, d = Vector(L_[-1]), (Vector(L_[-1]) - Vector(L_[-2])).normalized()
    with aim(l, e, e + d):
        l.lathe(0, 0, 0, [(0, -.006), (.012, -.005), (.012, .006), (.006, .01), (.006, .02), (0, .02)], CLEF, n=10)
        with l.at(0, .03, 0, rx=PI / 2):
            cymbal(l, .06)
    # what flies out: a bar of music, and the cymbal
    k = g.loose("x_link")
    Q = [(0, .005 * sin(PI * i / 3), -.073 + .146 * i / 6) for i in range(7)]
    with k.at(0, 0, 0, rz=-.8):  # links fly rolled one way and the other in turn: from this lean both show their face to the sky
        stave(k, Q, lambda t: .09, lambda i: (1, 0, 0), [(.24, -1.4, 1.75, 1), (.74, -.6, 1.75, 0)], th=.003)
    c = g.loose("x_hook")
    c.cyl(0, 0, -.07, .016, .055, CLEF, n=10, axis="z", bev=.004)
    with c.at(0, 0, .0, rx=-.75, rz=-.8):
        cymbal(c, .13, 1.7, n=28)
        c.lathe(0, 0, .024, [(.0, 0), (.024, 0), (.026, .008), (0, .014)], JET_B, n=12, axis="z")
