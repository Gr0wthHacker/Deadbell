"""Five guns of water, snow and heavy things: a snowball that has rolled down a shovel, an ice resurfacer, a wrecking crane, a canal lock and a fire hose that rears like a snake."""
from fuse_lib import *
from mathutils.bvhtree import BVHTree

SNOW = M("eef3f7", .75, 0, vary=.035, scale=9, edge="ffffff", ao=.8)
VOID = Mat("141a22", .9, wear=0, dirt=0, vary=0)


def skinned(m, rows, mat, soft=50, caps=True, closed=True):
    """Rings of points joined into one skin"""
    k, n = len(rows[0]), len(rows)
    vs = [tuple(p) for r in rows for p in r]
    fs = [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(n - 1) for j in range(k)]
    if caps:
        fs += [tuple(range(k)), tuple(range((n - 1) * k, n * k))]
    solid(m, vs, fs, mat, soft)


def sheet(m, f, us, vs, th, mat, soft=40, back=None):
    """Pressed metal or cloth: f(u, v) is one face of it, th how thick it is, toward the back. back: another surface for that side"""
    P = [[Vector(f(u, v)) for v in vs] for u in us]
    nu, nv = len(us), len(vs)

    def nrm(i, j):
        a = P[min(nu - 1, i + 1)][j] - P[max(0, i - 1)][j]
        b = P[i][min(nv - 1, j + 1)] - P[i][max(0, j - 1)]
        return a.cross(b).normalized()
    Q = [[P[i][j] - nrm(i, j) * th for j in range(nv)] for i in range(nu)]
    A = [tuple(p) for r in P for p in r]
    B = [tuple(p) for r in Q for p in r]
    g = [(i * nv + j, i * nv + j + 1, i * nv + nv + j + 1, i * nv + nv + j) for i in range(nu - 1) for j in range(nv - 1)]
    rim = [(0, j) for j in range(nv)] + [(i, nv - 1) for i in range(1, nu)] + [(nu - 1, j) for j in range(nv - 2, -1, -1)] + [(i, 0) for i in range(nu - 2, 0, -1)]
    rim = [i * nv + j for i, j in rim]
    N = len(A)
    e = [(rim[i], rim[(i + 1) % len(rim)], N + rim[(i + 1) % len(rim)], N + rim[i]) for i in range(len(rim))]
    if back is None:
        solid(m, A + B, g + [tuple(N + q for q in f_[::-1]) for f_ in g] + e, mat, soft)
        return
    m.faces(A, g, mat, soft=soft)
    m.faces(A + B, [f_[::-1] for f_ in e], back, soft=soft)
    m.faces(B, [f_[::-1] for f_ in g], back, soft=soft)


def decal(m, skin, ray, us, vs, mat, up=.0011):
    """Paint: a grid of rays (from, way) laid onto a shape"""
    P, N = [], []
    for u in us:
        for v in vs:
            o, d = ray(u, v)
            h = skin.ray_cast(Vector(o), Vector(d).normalized())
            P.append(h[0] + h[1] * up)
    k = len(vs)
    fs = [(i * k + j, i * k + j + 1, i * k + k + j + 1, i * k + k + j) for i in range(len(us) - 1) for j in range(k - 1)]
    a, b, c = (P[i] for i in fs[0][:3])
    if (b - a).cross(c - a).dot(Vector(d)) > 0:
        fs = [f[::-1] for f in fs]
    m.faces([tuple(p) for p in P], fs, mat)


def lin(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


# ================================================================ Snowball: it rolled down the handle of a snow shovel, and grew
PINE = M("2c6148", .36, .1, edge="86c4a0", vary=.05)
PINE_D = M("1f4636", .45, .1, edge="5f9a7c")
ASH = M("d9b57c", .5, 0, vary=.13, scale=11, streak=.22, edge="f4dcae")
CEDAR = M("c23a35", .75, 0, vary=.08, scale=30, edge="ee8a7c")
CEDAR_D = M("8f2529", .8, 0, vary=.08)
WOOLW = M("f3ead8", .85, 0, vary=.05)
SNOWS = M("d6e4f0", .8, 0, vary=.03, edge="ffffff", ao=.8)
SNOWB = M("b9d2e6", .8, 0, vary=.03, edge="ffffff", ao=.6)
STEELS = M("b4c0c8", .34, .5, edge="ffffff")
TWIG = M("5b4030", .8, 0, vary=.15, scale=20, edge="8a6a4c")
SB, SR = Vector((0, .073, .352)), .137


def pole(z):
    """Height of the middle of the shovel's pole"""
    return .034 - .30 * (z - .0)


def rolled(t, r, mat, sub=3, band=True, seed=0.):
    """A ball of snow that has been rolled: patted flat here and there, with the last turn of snow standing proud round its middle"""
    from mathutils import noise
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    o = Vector((seed, 2.3 + seed, -seed))
    for v in bm.verts:
        d = v.co.normalized()
        k = 1 + .05 * noise.noise(d * 1.7 + o) + .05 * noise.noise(d * 3.6 + o) + .022 * noise.noise(d * 8 + o)
        if band:
            w = .40 + .07 * noise.noise(Vector((0, d.y, d.z)) * 3 + o)
            a = (math.atan2(d.y, d.z) + 2.2) % (2 * PI) / (2 * PI)
            k += (.03 + .06 * a) * max(0, min(1, (w - abs(d.x)) / .10 + .5))
        v.co = d * r * k
    Model._bevel(bm, 0)
    t.add(bm, mat, None, 75)


def mitten(m, s=1.):
    """Stands on its cuff at 0,0,0, palm to the front"""
    with m.at(s=s):
        def hand(t):
            loft(t, [(0, .012, 0, .0205, .0135), (0, .03, 0, .025, .016), (0, .052, .001, .027, .016), (0, .072, .004, .023, .014), (0, .086, .007, .012, .008)], X, n=14, step=3)
            loft(t, [(.014, .022, .002, .010, .010), (.032, .038, .006, .0105, .010), (.041, .054, .010, .0085, .008), (.043, .061, .012, .004, .004)], X, n=10, step=3)
        cast(m, CEDAR, hand, voxel=.0036, smooth=4, tris=300, soft=70)
        for i in range(12):  # ribbed cuff
            a = 2 * PI * i / 12
            m.rod((.0205 * cos(a), -.018, .0145 * sin(a)), (.0215 * cos(a), .014, .0150 * sin(a)), .0062, WOOLW, 5)
        for q in (-.0115, 0, .0115):  # three stitches on the back of it
            m.tube([(q - .004, .046, -.0150), (q, .054, -.0162), (q + .004, .046, -.0150)], .0017, WOOLW, n=3)


@fused("icebox+kegler", muzzle=[0, .06, .53], L=dict(p=[0, -.012, .135]), mag=[.03, .1, .02], off=[.12, .06, -.02], act=[0, .06, .12], item=["x_ball", .16],
       junk=[[0, .02, -.215], [.03, -.03, .2], [-.03, -.03, .2]],
       flash=dict(kind="bloom", col="#f2faff", size=.85), fx=[dict(kind="frost", at=[0, .02, .5], when="fire", col="#ffffff", n=9), dict(kind="frost", at=[0, .16, .3], when="fire", col="#f4fbff", n=5), dict(kind="drip", at=[0, -.085, .5], when="always", col="#cfeaf8", n=1)])
def snowball(g):
    b = g.body
    n = Vector((0, 1, .30)).normalized()  # up from the pole
    P = lambda z, up=0., x=0.: (x, pole(z) + n.y * up, z + n.z * up)
    # the pole, thicker where it is held, and the steel D it is carried by
    loft(b, [(*P(-.29), .0135, .0135), (*P(-.2), .0145, .015), (*P(-.06), .0175, .018), (*P(.06), .0165, .017), (*P(.14), .0165, .017), (*P(.225), .0145, .015)], ASH, n=10, step=3)
    d = Vector(P(-.29)) - Vector(P(-.2))
    d.normalize()
    q = n
    H = Vector(P(-.285))
    D = [H - d * .012, H + d * .02, H + d * .045 + q * .03, H + d * .075 + q * .052, H + d * .105 + q * .053]
    for s in (1, -1):
        L_ = [H + d * (p - H).dot(d) + q * (p - H).dot(q) * s for p in D]
        strap(b, curve(L_, 3), keys((0, .034), (.3, .026), (1, .022)), keys((0, .012), (.3, .011), (1, .009)), PINE, k=6)
        with aim(b, H + d * .1 + q * s * .05, H + d * .1 + q * s * .07):
            b.lathe(0, 0, 0, [(.0145, 0), (.0145, .005), (.009, .009), (0, .0095)], STEELS, n=12)
    a0, a1 = H + d * .1 - q * .05, H + d * .1 + q * .05
    with aim(b, a0, a1) as l:
        b.lathe(0, 0, 0, [(.011, 0), (.0145, l * .2), (.0155, l * .5), (.0145, l * .8), (.011, l)], ASH, n=12)
    with aim(b, H - d * .02, H + d * .02):
        b.lathe(0, 0, 0, [(.0155, -.045), (.0175, -.042), (.0185, -.002), (.0205, .012), (.016, .026)], PINE, n=16)
    screw(b, H - d * .035 + X * -.0185, (-1, 0, 0), .0045, STEELS)
    screw(b, H - d * .035 + X * .0185, (1, 0, 0), .0045, STEELS)
    # the run: two bent rails on brackets over the pole, like the gutter of a lane
    for s in (1, -1):
        R = [P(-.235, .044, s * .012), P(-.2, .027, s * .019), P(-.1, .027, s * .024), P(.0, .027, s * .03), P(.1, .027, s * .036), P(.17, .027, s * .042), P(.215, .03, s * .046)]
        b.tube(curve(R, 2), .0046, PINE, n=6)
    for z, w in ((-.195, .0195), (-.02, .029), (.165, .0415)):
        b.tube(curve([P(z, .027, w), P(z, .012, w * .9), P(z, .0, w * .62), P(z, .0, -w * .62), P(z, .012, -w * .9), P(z, .027, -w)], 2), .0048, PINE_D, n=6)
        with aim(b, P(z - .008), P(z + .008)) as l:
            b.lathe(0, 0, 0, [(.0165, 0), (.02, .002), (.02, l - .002), (.0165, l)], PINE, n=14)
    # snow left on the way: a trodden strip that widens
    def strip(t):
        for i in range(17):
            k = i / 16
            z = -.2 + .4 * k
            t.ball(*P(z, .016 + .003 * sin(i * 2.4), .003 * sin(i * 3.7)), .008 + .016 * k + .002 * sin(i * 5.1), SNOW, sub=1, s=(1, .55, 1.2))
    cast(b, SNOW, strip, voxel=.0045, smooth=3, tris=220, soft=70)
    # the grip: turned ash with a red leather sleeve laced up the back
    G = [(-.018, .032), (-.03, .0), (-.045, -.035), (-.058, -.075), (-.068, -.112)]
    side_loft(b, line(G, 3), oval(1, 1, 10, 2.3), CEDAR_D, lambda t: (keys((0, .0165), (.3, .016), (.6, .0185), (1, .016))(t), keys((0, .024), (.3, .0195), (.65, .0225), (1, .019))(t)))
    e0, e1 = Vector((0, -.106, -.0665)), Vector((0, -.135, -.0735))
    with aim(b, e0, e1):
        with b.at(s=(.86, 1, 1)):
            b.lathe(0, 0, 0, [(.0195, -.002), (.023, .002), (.0235, .010), (.021, .0125), (.0245, .02), (.02, .029), (0, .032)], ASH, n=16)
    for i in range(6):
        k = .22 + .11 * i
        y, z = .032 - .15 * k, -.018 - .054 * k
        for s in (1, -1):
            b.tube([(s * .0075, y, z - .0212), (0, y - .006, z - .0238), (-s * .0075, y - .012, z - .0236)], .0017, WOOLW, n=3) if s > 0 or i < 5 else None
    # trigger and the bow round it
    side_loft(b, line([(.012, .012), (.008, -.006), (.009, -.02), (.017, -.032)], 3), oval(.0048, .004, 6), STEELS)
    side_loft(b, line([(.072, -.0), (.074, -.02), (.058, -.046), (.026, -.056), (-.012, -.05), (-.034, -.042)], 3), oval(.0068, .0034, 6), PINE)
    # left hand: a knitted sleeve on the pole
    N = 16
    rows = []
    for i in range(N + 1):
        z = .083 + .1 * i / N
        r = .0225 + .0018 * cos(PI * i) + .002 * (i in (0, 1, N - 1, N))
        c = Vector(P(z))
        rows.append([c + X * r * cos(a) + n * r * sin(a) for a in lin(0, 2 * PI * .9, 10)])
    skinned(b, rows[:4], WOOLW)
    skinned(b, rows[3:-3], CEDAR)
    skinned(b, rows[-4:], WOOLW)
    # the blade: pressed steel, curled up behind the ball and flat under it, with a worn edge
    pro = curve([(0, SB.y + .078, SB.z - .152), (0, SB.y + .02, SB.z - .166), (0, SB.y - .055, SB.z - .15), (0, SB.y - .118, SB.z - .1), (0, SB.y - .152, SB.z - .02), (0, SB.y - .158, SB.z + .075), (0, SB.y - .150, SB.z + .152), (0, SB.y - .136, SB.z + .196)], 3)
    K = len(pro) - 1

    def blade(u, v):
        i = min(K - 1, int(u * K))
        f = u * K - i
        p = Vector(pro[i]).lerp(Vector(pro[i + 1]), f)
        t = (Vector(pro[i + 1]) - Vector(pro[i])).normalized()
        up = X.cross(t) * -1
        w = keys((0, .098), (.35, .132), (1, .168))(u)
        x = v * w
        side = max(0, (abs(v) - .72) / .28)
        lift = .034 * side ** 1.7 * keys((0, .5), (.3, 1), (.8, 1), (1, .35))(u)
        rib = -.0042 * sum(math.exp(-((x - c) / .011) ** 2) for c in (-.047, .047)) * keys((0, 0), (.18, 0), (.3, 1), (.72, 1), (.84, 0), (1, 0))(u)
        return p + X * x + up * (lift + rib) + Vector((0, 0, (.02 * (1 - abs(v) ** 1.5)) * keys((0, 0), (.8, 0), (1, 1))(u)))
    vv = [-1, -.94, -.84, -.7, -.46, -.36, -.26, 0, .26, .36, .46, .7, .84, .94, 1]
    sheet(b, blade, [.905 * i / 10 for i in range(11)], vv, -.0055, PINE)
    sheet(b, lambda u, v: blade(.875 + .125 * u, v) + Vector((0, .0012, 0)), [0, .5, 1], vv[::2], -.0085, STEELS)
    for i in range(7):
        v = -.84 + .28 * i
        p = blade(.905, v)
        b.lathe(p.x, p.y - .001, p.z, [(.0052, 0), (.0048, .0035), (.0025, .005), (0, .0052)], STEELS, n=8)
    # the socket that holds blade and pole together
    def socket(t):
        with aim(t, P(.165), P(.222)) as l:
            t.lathe(0, 0, 0, [(0, 0), (.0215, .0), (.0215, l * .6), (.026, l), (0, l)], X, n=16)
        t.ball(*P(.215), .034, X, s=(1.5, 1, .45))
        for s in (1, -1):
            loft(t, [(s * .01, pole(.18), .185, .01, .012), (s * .035, .0, .2, .008, .009), (s * .066, .03, .197, .006, .007), (s * .08, .06, .19, .004, .005)], X, n=8)
        loft(t, [(0, pole(.18), .18, .014, .014), (0, -.045, .225, .011, .009), (0, -.074, .28, .008, .006), (0, -.0845, .33, .004, .004)], X, n=10)
    cast(b, PINE_D, socket, voxel=.004, smooth=4, tris=340)
    # what it pushes in front of it
    def heap(t):
        import random
        R = random.Random(4)
        for i in range(34):
            a = -1.25 + 2.5 * i / 33
            r = .118 + .02 * R.random()
            t.ball(1.02 * r * sin(a) , SB.y - .124 + .012 * R.random(), SB.z + r * cos(a) * .94, .015 + .009 * R.random(), X, sub=1, s=(1.1, .9, 1))
        t.ball(0, SB.y - .13, SB.z + .03, .1, X, s=(1, .16, 1))
    cast(b, SNOW, heap, voxel=.0055, smooth=3, tris=250, soft=70)
    # ---- the ball itself
    B = g.part("ball", SB, dict(kind="swing", axis="x", angle=.55, time=.6, also=dict(kind="beat", size=.02)))
    rolled(B, SR, SNOW, 4)
    skin = BVHTree.FromBMesh(B.parts[0][0])

    def on(v, up=0.):
        v = Vector(v).normalized()
        return skin.ray_cast(v, -v)[0] + v * up, v
    # three finger holes
    for v in ((-.90, .40, -.16), (-.90, .36, .12), (-.97, .13, -.06)):
        p, d_ = on(v, .002)
        with aim(B, p, p + d_):
            B.lathe(0, 0, 0, [(.0185, -.006), (.0165, .0045), (.0125, .0035)], SNOWS, n=12, soft=80)
            B.lathe(0, 0, 0, [(.0128, .003), (0, .0025)], VOID, n=12)
    p, d_ = on((-.12, .95, .18), -.006)
    with aim(B, p, p + d_ + Vector((-.1, .1, .35)), roll=2.2):
        mitten(B, 1.12)
    # a pin it has knocked down, lying in front of it
    p = Vector((-.125, SB.y - .112, SB.z + .06))
    with aim(b, p, p + Vector((.62, .10, .80))):
        for lo, hi, c in ((0, .058, WOOLW), (.058, .067, CEDAR), (.067, .072, WOOLW), (.072, .081, CEDAR), (.081, .13, WOOLW)):
            ys = lin(lo, hi, 5 if hi > .1 or lo == 0 else 2)
            b.lathe(0, 0, 0, ([(0, 0)] if lo == 0 else []) + [(pin(y), y) for y in ys] + ([(0, .1305)] if hi > .1 else []), c, n=12, soft=80)
    # the edge of the snow it has wound up, like the end of a carpet
    for s in (1, -1):
        L_ = []
        for i in range(31):
            a, w = -.5 + s * i * .40, (.42 if s < 0 else .12) + (.52 if s < 0 else .80) * i / 30
            v = Vector((s * math.sqrt(max(.02, 1 - w * w)), w * cos(a), w * sin(a))).normalized()
            L_.append(skin.ray_cast(v, -v)[0] - v * .001)
        B.tube(L_, .0045, SNOWB, n=3, r2=.0095)
    # twigs and a sprig of pine
    for v, w, L_ in (((.75, .55, .35), (.8, .5, .1), .085), ((.72, .2, -.5), (.6, .5, -.5), .07)):
        p, d_ = on(v, -.01)
        w = Vector(w).normalized()
        e = p + w * L_
        k = w.cross(Y).normalized()
        B.tube(curve([p, p + w * L_ * .5 + k * .006, e], 3), .0042, TWIG, n=5, r2=.0022)
        B.tube([p + w * L_ * .5 + k * .006, p + w * L_ * .72 + k * .022 + Y * .008, p + w * L_ * .8 + k * .036 + Y * .02], .0027, TWIG, n=4, r2=.0015)
    p, d_ = on((.45, .75, .55), -.006)
    w = (d_ + Vector((.4, .2, .3))).normalized()
    k = w.cross(Y).normalized()
    B.rod(p, p + w * .075, .003, TWIG, 5)
    for i in range(8):
        o = p + w * (.012 + .0082 * i)
        for s in (1, -1):
            B.rod(o, o + w * .02 + k * s * (.03 - .0024 * i) + Y * .004 * (-1) ** i, .0019, PINE, 3, r2=.0007)
    # the ones that come after, each smaller than the last
    for i, (z, r) in enumerate(((-.17, .0245), (-.075, .035), (.055, .0525))):
        s = .019 + (z + .2) * .052
        up = .027 + math.sqrt(max(0, (r + .004) ** 2 - s * s))
        k = g.part(f"next{i}", P(z, up), dict(kind="slide", by=[0, -.30 * .022, .022], back=.4, also=dict(kind="swing", axis="x", angle=.6, time=.4)))
        rolled(k, r, SNOW, 2 + (i > 0), i > 0, seed=3.3 * i)
    # ---- what comes rolling: the same ball, a little worse for it
    k = g.loose("x_ball")
    rolled(k, .285, SNOW)
    for v in ((-.90, .40, -.16), (-.90, .36, .12), (-.97, .13, -.06)):
        p = Vector(v).normalized() * .285
        with aim(k, p, p * 2):
            k.lathe(0, 0, 0, [(.044, -.012), (.042, .008), (.034, .014), (.026, .007)], SNOWS, n=9, soft=80)
            k.lathe(0, 0, 0, [(.0262, .006), (0, .005)], VOID, n=9)


def pin(y):
    """How thick a skittle is at a height, for one that is .13 tall"""
    T = [(0, .0225), (.03, .0245), (.055, .017), (.075, .0118), (.09, .0122), (.105, .0158), (.118, .0145), (.127, .008), (.1305, .001)]
    for (a, u), (c, v) in zip(T, T[1:]):
        if y <= c:
            t = (y - a) / (c - a)
            return u + (v - u) * t
    return .001


# ================================================================ Ice Rink: the machine that mends the ice between two dances, small enough to carry
FLAME = M("e23a14", .42, .05, edge="ffb08c", vary=.03)
FLAME_D = M("a92c14", .42, .12, edge="ec7a54")
MILK = M("f2f0e6", .3, .05, edge="ffffff", vary=.03)
RUBBER = M("30343c", .75, 0, edge="6d7480", vary=.06)
CANVASB = M("3f78b8", .8, 0, vary=.08, scale=40, edge="93bfe8")
ICE_ = M("b4e2f4", .06, .12, vary=.05, scale=14, edge="ffffff", wear=.1, glow=.10, ao=.5)
KICK = M("f2c23c", .4, 0, edge="fff0b0")
BLUEP = M("2f6fc0", .35, 0, edge="a4cdf6")
LAMP = M("ffe7a6", .3, 0, glow=.8, wear=0)
CHROME = M("c4ccd2", .28, .5, edge="ffffff")
SEATL = M("5a2f22", .55, 0, vary=.1, edge="a86a50")


def tyre(m, r, w, s):
    """A fat tire with its wheel, round X, s: the side it shows"""
    with m.at(rz=-s * PI / 2):
        m.lathe(0, 0, 0, [(0, -w * .3), (r * .60, -w * .42), (r * .84, -w * .5), (r * .985, -w * .28), (r * .985, w * .28), (r * .84, w * .5), (r * .60, w * .42)], RUBBER, n=16, soft=60)
        m.lathe(0, 0, 0, [(r * .63, w * .34), (r * .60, w * .45), (r * .46, w * .30), (r * .24, w * .36), (r * .20, w * .54), (0, w * .62)], FLAME, n=12)
        for i in range(5):
            a = 2 * PI * i / 5
            m.lathe(r * .35 * cos(a), w * .33, r * .35 * sin(a), [(r * .055, 0), (0, w * .1)], CHROME, n=5)


@fused("hose+icebox", muzzle=[0, -.075, .5], L=dict(p=[0, .232, -.13]), mag=[.03, .22, .12], off=[.14, .1, .08], act=[.05, .14, .0], item=["tank", .16],
       junk=[[.09, .02, -.2], [-.09, .02, -.2], [0, .0, -.265]],
       flash=dict(kind="fan", col="#d4f2ff", size=.8), line="#a8e0f8",
       fx=[dict(kind="drip", at=[.12, -.09, .42], when="always", col="#bfe8fa", n=1), dict(kind="frost", at=[0, -.09, .5], when="fire", col="#e4f7ff", n=9), dict(kind="steam", at=[0, -.05, .38], when="fire", col="#f2fbff", n=5)])
def ice_rink(g):
    b = g.body
    ZR, ZF, WY = -.185, .215, -.066
    # the hull: one pressed shell, low at the back, with a mudguard over every wheel
    def hull(t):
        loft(t, [(0, -.012, -.262, .05, .018), (0, -.006, -.235, .078, .034), (0, .0, -.15, .086, .044), (0, .0, .0, .086, .044), (0, -.003, .2, .084, .042), (0, -.016, .29, .076, .03), (0, -.028, .325, .062, .014)], X, n=16, p=4, step=4)
        for z in (ZR, ZF):
            for s in (1, -1):
                hoop(t, (z, WY), [(-.031, .074), (-.02, .084), (.02, .084), (.031, .074), (.029, .070), (-.029, .070)], 8 if z > 0 else 0, 178 if z > 0 else 172, 14, X, x=s * .112)
                t.box(s * .092, -.012, z, .04, .024, .1, X, bev=.008)
    cast(b, FLAME, hull, voxel=.0045, smooth=4, tris=860)
    # the boards round the rink, between the wheels: white, with a yellow kick plate, a cap rail and flags
    for s in (1, -1):
        b.box(s * .0935, -.037, .015, .008, .062, .222, MILK, bev=.002)
        b.box(s * .0945, -.039, .015, .010, .015, .224, KICK, bev=.002)
        b.box(s * .095, .024, .015, .014, .007, .23, BLUEP, bev=.002)
        for i in range(8):
            z = -.083 + .028 * i
            c = (FLAME, BLUEP, KICK)[i % 3]
            solid(b, [(s * .0985, .021, z - .012), (s * .0985, .021, z + .012), (s * .0995, -.006, z), (s * .0970, .021, z - .012), (s * .0970, .021, z + .012), (s * .0970, -.006, z)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], c)
    # underneath: two axles and the pan
    for z in (ZR, ZF):
        b.rod((-.1, WY, z), (.1, WY, z), .010, STEEL_D, 8)
        for s in (1, -1):
            b.beam((s * .05, WY - .004, z), (s * .05, -.02, z), .016, .03, STEEL_D, bev=.003)
    # the grip: turned, blue canvas wound between two rubber rings
    G = [(-.052, -.03), (-.056, -.06), (-.066, -.1), (-.074, -.135)]
    side_loft(b, line(G, 5), oval(1, 1, 8, 2.6), CANVASB, lambda t: (keys((0, .018), (.35, .0165), (.7, .0185), (1, .017))(t) + .0007 * (-1) ** round(t * 15), keys((0, .025), (.35, .021), (.7, .023), (1, .021))(t) + .0007 * (-1) ** round(t * 15)))
    with aim(b, (0, -.131, -.073), (0, -.155, -.079)), b.at(s=(.86, 1, 1)):
        b.lathe(0, 0, 0, [(.021, -.002), (.0255, .002), (.0255, .010), (.022, .015), (.012, .019), (0, .02)], RUBBER, n=16)
    with aim(b, (0, -.03, -.05), (0, -.05, -.054)), b.at(s=(.84, 1, 1)):
        b.lathe(0, 0, 0, [(.032, -.002), (.031, .006), (.026, .012)], CHROME, n=16)
    side_loft(b, line([(-.006, -.035), (-.011, -.053), (-.009, -.068), (-.001, -.08)], 3), oval(.005, .004, 6), CHROME)
    side_loft(b, line([(.05, -.036), (.052, -.062), (.034, -.094), (.004, -.102), (-.03, -.094), (-.05, -.088)], 3), oval(.007, .0034, 6), FLAME_D)
    # where the driver sits: a sprung pan seat, a wheel on its column, and the rail to lift it all by
    with b.at(0, .044, -.15):
        spring(b, .014, .003, .034, 3, CHROME, seg=7, n=3)
    def pan(u, v):
        x, z = .047 * v * (1 - .16 * u * u * (u < 0)), .043 * u
        return (x, .082 + .020 * abs(v) ** 2.4 + (.030 * max(0, -u) ** 2.2) + .004 * (u > .5) * (1 - 3 * abs(abs(v) - .4)), -.15 + z)
    k = [-1, -.7, -.3, .15, .6, 1]
    sheet(b, lambda u, v: pan(u * math.sqrt(1 - .42 * v * v), v * math.sqrt(1 - .30 * u * u)), k, [-1, -.6, 0, .6, 1], .006, SEATL)
    for s in (1, -1):
        b.tube(curve([(s * .068, .02, -.235), (s * .07, .1, -.222), (s * .068, .19, -.17), (s * .056, .228, -.138), (s * .036, .232, -.13)], 3), .0068, CHROME, n=6)
        b.lathe(s * .068, .022, -.2345, [(.013, 0), (.012, .008), (.008, .012)], CHROME, n=10)
    with aim(b, (-.05, .232, -.13), (.05, .232, -.13)) as l:
        b.lathe(0, 0, 0, [(.0095, 0), (.014, .002), (.0145, .008)] + [(.0128 + .0014 * (i % 2), .014 + .012 * i) for i in range(7)] + [(.0145, l - .008), (.014, l - .002), (.0095, l)], FLAME, n=10)
    b.rod((0, .03, -.075), (0, .108, -.108), .006, CHROME, 8)
    w = g.part("wheel", (0, .110, -.109), dict(kind="swing", axis="y", angle=.7, time=.5))
    with w.at(rx=-.40):
        w.torus(0, 0, 0, .034, .0044, MILK, n=16, k=5)
        w.lathe(0, 0, 0, [(.010, -.004), (.010, .003), (.005, .006), (0, .0065)], KICK, n=10)
        for i in range(3):
            a = 2 * PI * i / 3 + .5
            w.rod((0, 0, 0), (.033 * cos(a), 0, .033 * sin(a)), .0028, CHROME, 5)
    # the fat hoses that bring the hot water down to the bar, one on each side
    for s in (1, -1):
        P = curve([(s * .066, .085, .04), (s * .125, .105, .055), (s * .150, .085, .13), (s * .150, .045, .24), (s * .147, -.005, .335), (s * .138, -.045, .388)], 3)
        n = len(P)
        b.tube(P, .0168, CANVASB, n=8)
        for i in (2, n - 3):
            with aim(b, P[i], P[i + 1]):
                b.lathe(0, 0, 0, [(.0165, -.010), (.0215, -.008), (.0215, -.002), (.0195, .001), (.0225, .004), (.0225, .011), (.017, .013)], BRASS, n=12)
                for q in range(3):
                    a = PI / 4 + q * 2 * PI / 3
                    b.rod((.02 * cos(a), .008, .02 * sin(a)), (.027 * cos(a), .008, .027 * sin(a)), .0036, BRASS, 5)
    b.box(0, .03, .135, .104, .034, .25, FLAME_D, bev=.006)
    for s in (1, -1):
        b.cyl(s * .045 - .006, .050, .272, .013, .012, CHROME, n=10, axis='x')
    # ---- the snow tank: it tips up to be emptied
    T = g.part("tank", (0, .046, .285), dict(kind="open", axis="x", angle=.55, when="reload"))
    def tub(t):
        loft(t, [(0, .034, -.300, .066, .030), (0, .049, -.292, .078, .047), (0, .058, -.24, .083, .058), (0, .069, -.13, .085, .070), (0, .074, -.03, .083, .074), (0, .058, .03, .076, .055), (0, .042, .05, .062, .036)], X, n=16, p=4.4, step=3)
    cut(T, MILK, tub, lambda t: loft(t, [(0, .15, -.27, .063, .05), (0, .16, -.14, .068, .052), (0, .175, .02, .062, .052)], X, n=12, p=4, step=1), bev=.0)
    def snow(t):
        for i in range(24):
            a = i * 2.39996
            r = math.sqrt((i + .5) / 24)
            z = -.13 + .140 * r * sin(a)
            t.ball(.058 * r * cos(a), .112 + .036 * (1 - r * r) + .06 * (z + .13), z, .027 + .004 * sin(i * 3.1), X, sub=1)
    cast(T, SNOWS, snow, voxel=.006, smooth=2, tris=260, soft=70)
    skin = BVHTree.FromBMesh(T.parts[0][0])
    for s in (1, -1):  # stripes along the tank
        for h0, h1, c in ((.040, .056, FLAME), (.061, .066, BLUEP)):
            decal(T, skin, lambda u, v: ((s * .2, h0 + (h1 - h0) * v, -.285 + .30 * u), (-s, 0, 0)), lin(0, 1, 9), [0, 1], c)
    # latch and bail at the front, a rung to climb up by
    T.tube([(-.03, .046, .052), (-.03, .040, .066), (.03, .040, .066), (.03, .046, .052)], .004, CHROME, n=6)
    # lamps on the nose
    for s in (1, -1):
        with aim(b, (s * .046, -.008, .305), (s * .050, -.006, .40)):
            b.lathe(0, 0, 0, [(.010, 0), (.0195, .010), (.0215, .024), (.0235, .026), (.0235, .031), (.0195, .032)], CHROME, n=12)
            b.lathe(0, 0, 0, [(.0195, .031), (.012, .0345), (0, .036)], LAMP, n=12)
    # ---- the bar that wets, wipes and leaves the ice behind: it rides on two arms
    B = g.part("bar", (0, -.05, .30), dict(kind="swing", axis="x", angle=-.10, time=.35))
    for s in (1, -1):
        B.beam((s * .062, .006, -.01), (s * .062, -.006, .068), .014, .012, CHROME, bev=.003)
        B.cyl(s * .062 - .010, .006, -.008, .010, .020, STEEL_D, n=10, axis="x")
        plate(B, [(.042, -.062), (.036, -.03), (.052, .004), (.085, .014), (.118, .004), (.138, -.026), (.140, -.062)], .010, MILK, x=s * .211, bev=.0025, n=2)
        with B.at(s * .2155, -.026, .09, rz=-s * PI / 2):
            B.lathe(0, 0, 0, [(.014, 0), (.014, .003), (.006, .005), (0, .0055)], FLAME, n=12)
    B.prism([(.048 + z, -.026 + y) for z, y in ((0, -.022), (-.002, .004), (.008, .024), (.030, .035), (.054, .030), (.070, .014), (.076, -.008), (.076, -.022))], .414, FLAME, axis='x', bev=.003)
    for x in (-.069, .069):
        B.box(x, -.049, .088, .006, .06, .078, CHROME, bev=.002)
    B.box(0, -.066, .066, .404, .022, .010, RUBBER, bev=.002)
    B.box(0, -.062, .104, .404, .016, .020, CANVASB, bev=.005)
    B.rod((-.205, -.018, .132), (.205, -.018, .132), .0075, BRASS, 10)
    for i in range(7):  # nozzles
        x = -.171 + .057 * i
        with aim(B, (x, -.021, .134), (x, -.05, .152)):
            B.lathe(0, 0, 0, [(.0076, 0), (.0054, .009), (.007, .021), (0, .020)], BRASS, n=6)
    # ---- a new strip of ice comes out from under it, lines and all
    I = g.part("ice", (0, -.117, .36), dict(kind="slide", by=[0, 0, .055], back=.5))
    def strip(u, v):
        e = .150 + .016 * sin(v * 7 + 1) + .010 * sin(v * 17) - .03 * abs(v) ** 3
        return (v * .196, .004 - .010 * u ** 3 , e * u)
    U, V = [0, .5, .8, 1], [-1, -.93, -.8, -.7, -.61, -.51, -.4, -.27, -.16, -.055, .055, .16, .27, .4, .51, .61, .7, .8, .93, 1]
    sheet(I, strip, U, V, .007, ICE_, 30)
    for v, w_, c in ((0, .055, FLAME), (-.56, .05, BLUEP), (.56, .05, BLUEP)):
        I.faces([tuple(Vector(strip(u, v + w_ * q)) + Y * .0009) for u in (0, .5, .8, .95) for q in (-1, 1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(3)], c)
    # ---- wheels, a pair to an axle
    for n_, z in (("rear", ZR), ("front", ZF)):
        W = g.part(n_, (0, WY, z), dict(kind="spin", axis="x", idle=.0, fire=1.6))
        for s in (1, -1):
            with W.at(s * .117, 0, 0):
                tyre(W, .0625, .050, s)


# ================================================================ Wrecking Ball: a crane you hold by its engine room, and what hangs from it
CRANE = M("f07a1c", .42, .1, edge="ffc48a", vary=.04)
CRANE_D = M("b04d10", .45, .1, edge="f0995c")
CABC = M("f1e7cd", .4, 0, edge="fffdf2")
IRON = M("56616f", .30, .5, edge="b6c2cf", vary=.05)
IRON_D = M("23272e", .5, .35, edge="78828e")
WASH = [M("9a5a30", .6, 0, vary=.1, edge="d39a66"), M("7a4324", .62, 0, vary=.1, edge="b87a4c")]
PANE = M("ffc765", .2, 0, glow=.55, wear=.1)


def lattice(m, a, b, wa, wb, n, mat, belly=1.3, r=.0062):
    """A boom: four rails and the lacing between them. wa, wb: how wide it is at either end"""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    up = X.cross(d) * -1
    def at(i, sx, sy):
        t = i / n
        w = (wa + (wb - wa) * t) * (1 + (belly - 1) * sin(PI * t) ** 1.2) / 2
        return a.lerp(b, t) + X * sx * w + up * sy * w
    C = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for c in C:
        m.tube([at(i, *c) for i in range(n + 1)], r, mat, n=6)
    for k in range(4):
        p, q = C[k], C[(k + 1) % 4]
        for i in range(n):
            m.rod(at(i, *(p if (i + k) % 2 else q)), at(i + 1, *(q if (i + k) % 2 else p)), r * .62, mat, 4)
        for i in (0, n):
            m.rod(at(i, *p), at(i, *q), r * .8, mat, 5)
    return at


def oval_link(m, p, d, L, w, r, mat, turn, n=5, seg=10):
    """One link of a chain with its middle at p, along d"""
    with aim(m, p, Vector(p) + Vector(d), roll=turn):
        P = []
        for i in range(seg):
            a = 2 * PI * (i + .5) / seg
            P.append((w * cos(a), (L - w) * (1 if sin(a) > 0 else -1) * .5 + w * .9 * sin(a), 0))
        m.tube(P, r, mat, n=n, closed=True)


def wrecker(m, R, n=26, holes=True, eye=True):
    """The ball: a pear of polished iron that hangs down from 0,0,0 along -Y, with a warning band and three holes for a hand nobody has"""
    c = -1.42 * R
    prof = [(R * sin(a), c - R * cos(a)) for a in lin(0, PI * .40, 6)]
    prof += [(R * 1.0, c - R * .22)]
    m.lathe(0, 0, 0, prof, IRON, n=n, soft=70)
    m.lathe(0, 0, 0, [(R * 1.0, c - R * .22), (R * 1.035, c - R * .20), (R * 1.035, c - R * .14), (R * 1.01, c - R * .12)], CRANE, n=n)
    m.lathe(0, 0, 0, [(R * .99, c + R * .24), (R * 1.01, c + R * .26), (R * 1.005, c + R * .32), (R * .955, c + R * .33)], CRANE, n=n)
    for i in range(n):  # slanted bars between two rims
        a0, a1, sh = 2 * PI * i / n, 2 * PI * (i + 1) / n, 2 * PI / n * 1.1
        V = [(R * 1.012, a0, -.12), (R * 1.012, a1, -.12), (R * 1.0, a1 + sh, .25), (R * 1.0, a0 + sh, .25)]
        m.faces([(r * sin(a), c + R * h, r * cos(a)) for r, a, h in V], [(0, 1, 2, 3)], CABC if i % 2 else IRON_D, soft=70)
    m.lathe(0, 0, 0, [(R * .955, c + R * .32), (R * .84, c + R * .56), (R * .63, c + R * .80), (R * .42, c + R * .98), (R * .30, c + R * 1.13), (R * .25, c + R * 1.24)], IRON, n=n, soft=70)
    m.lathe(0, 0, 0, [(R * .25, c + R * 1.22), (R * .31, c + R * 1.23), (R * .31, c + R * 1.32), (R * .2, c + R * 1.36), (0, c + R * 1.36)], CRANE, n=16)
    if eye:
        m.torus(0, c + R * 1.40, 0, R * .13, R * .055, IRON, n=12, k=6, axis="z")
    if holes:
        skin = BVHTree.FromPolygons([(r * sin(a), h, r * cos(a)) for r, h in ((R * .955, c + R * .32), (R * .84, c + R * .56), (R * .63, c + R * .80), (R * .42, c + R * .98)) for a in lin(0, 2 * PI, 25)], [(i * 25 + j, i * 25 + j + 1, i * 25 + 26 + j, i * 25 + 25 + j) for i in range(3) for j in range(24)])
        for az, h in ((-1.12, .62), (-1.86, .62), (-1.49, .36)):
            o = Vector((sin(az) * R * 2, c + R * (h + .55), cos(az) * R * 2))
            p, q, _, _ = skin.ray_cast(o, (Vector((0, c + R * h * .55, 0)) - o).normalized())
            q = q if q.dot(o - p) > 0 else -q
            with aim(m, p, p + q):
                m.lathe(0, 0, 0, [(R * .185, -R * .04), (R * .175, R * .026), (R * .13, R * .014)], CRANE, n=12)
                m.lathe(0, 0, 0, [(R * .132, R * .015), (0, R * .010)], VOID, n=12)


@fused("kegler+whip", muzzle=[0, .19, .5], junk=[[0, -.05, .1], [.0, .06, .235], [0, -.03, -.155]], mag=[.05, -.16, .47], off=[.1, -.1, .2], act=[.05, .0, .17],
       item=["x_ball", .2], line="#ffb468", flash=dict(kind="ring", col="#ffd2a0", size=.34),
       fx=[dict(kind="smoke", at=[.024, .125, .078], when="fire", col="#cfc8bd", n=4), dict(kind="spark", at=[0, .2, .45], when="fire", col="#ffc070", n=5), dict(kind="glow", at=[0, .035, .1], when="always", col="#ffcf80", n=1)])
def wrecking_ball(g):
    b = g.body
    # the handle: washers of thick leather threaded on a steel bar, as on an old hammer
    prof = keys((0, .0195), (.25, .0205), (.6, .0185), (1, .0215))
    b.cyl(0, 0, -.122, .013, .19, STEEL_D, n=10, axis="z")
    for i in range(12):
        z, r = -.112 + .0136 * i, prof(i / 11)
        with b.at(0, 0, z, s=(.92, 1.06, 1)):
            b.lathe(0, 0, 0, [(r * .6, 0), (r - .001, .0006), (r, .003), (r, .0098), (r - .001, .0124), (r * .6, .013)], CABC if i in (2, 9) else WASH[i % 2], n=12, axis="z")
    # counterweight: three iron slabs bolted together
    for i, (w, h) in enumerate(((.060, .064), (.074, .080), (.060, .064))):
        b.box(0, -h / 2, -.127 - .0195 * i, w, h, .018, IRON if i != 1 else CRANE, bev=.005, seg=1)
    for x in (-1, 1):
        for y in (-1, 1):
            b.lathe(x * .020, y * .021, -.175, [(.0068, 0), (.006, -.006), (0, -.0065)][::-1], CABC, n=6, axis="z")
    b.torus(0, 0, -.182, .012, .0038, STEEL, n=12, k=5, axis="x")
    # the deck and the cab on it: rounded roof, three lit windows
    b.box(0, -.043, .112, .092, .016, .118, IRON_D, bev=.004)
    b.box(0, -.029, .112, .084, .008, .112, CRANE, bev=.003)
    def shell(t):
        t.box(0, -.022, .104, .076, .098, .078, X, bev=.012, seg=2)
    def panes(t):
        t.box(0, .016, .112, .2, .042, .046, X, bev=.007)
        t.box(0, .016, .140, .054, .042, .05, X, bev=.007)
        t.box(0, .022, .066, .044, .030, .03, X, bev=.006)
    cut(b, CABC, shell, panes, bev=.0016)
    b.box(0, -.018, .104, .062, .088, .064, PANE, bev=.003)
    for s in (1, -1):
        b.rod((s * .0365, .012, .112), (s * .0365, .062, .112), .0022, CRANE, 4)
        b.box(s * .038, -.010, .104, .0036, .012, .078, CRANE, bev=.001)
        b.rod((s * .0425, .0, .076), (s * .0425, .05, .076), .0024, STEEL, 6)
    b.rod((0, .012, .1405), (0, .062, .1405), .0022, CRANE, 4)
    sheet(b, lambda u, v: (u * .046, .0835 - .013 * abs(u) ** 2.4 - .003 * v * v, .102 + v * .050), lin(-1, 1, 9), lin(-1, 1, 4), .0055, CRANE)
    b.lathe(.024, .078, .078, [(.0075, 0), (.0068, .030), (.0092, .032), (.0092, .038), (.005, .038), (.005, .03)], IRON, n=10)
    # the A-frame over the hand, its stays back to the weight and out to the tip
    TOP, TIP, FOOT = Vector((0, .168, .030)), Vector((0, .195, .437)), Vector((0, -.004, .158))
    for s in (1, -1):
        b.tube(curve([(s * .034, .074, .070), (s * .024, .126, .049), (s * .010, .166, .031)], 3), .0055, CRANE, n=7)
        b.rod((s * .010, .166, .031), (s * .026, .022, -.147), .0030, STEEL, 5)
        b.rod((s * .010, .170, .030), (s * .012, TIP.y + .016, TIP.z - .008), .0022, STEEL, 5)
        with aim(b, (s * .026, .012, -.147), (s * .0245, .030, -.142)):
            b.lathe(0, 0, 0, [(.0062, 0), (.0062, .012), (.004, .017)], CRANE, n=8)
    b.rod((-.022, .128, .0475), (.022, .128, .0475), .0038, CRANE, 6)
    b.cyl(-.016, TOP.y, TOP.z, .011, .032, IRON, n=12, axis="x", bev=.002)
    # the boom, and its foot on two pins
    lattice(b, FOOT, TIP - (TIP - FOOT).normalized() * .012, .056, .027, 8, CRANE)
    for s in (1, -1):
        plate(b, [(.146, -.032), (.172, -.032), (.178, -.004), (.168, .016), (.148, .012)], .007, IRON_D, x=s * .036, bev=.0018, n=2)
        boss(b, s * .039, -.006, .162, [(.009, 0), (.009, .004), (.005, .007), (0, .0075)], STEEL, s=s, n=10)
        # cheeks at the tip
        c = TIP
        plate(b, [(c.z - .036, c.y - .026), (c.z - .006, c.y - .018), (c.z + .012, c.y - .012), (c.z + .012, c.y + .010), (c.z - .004, c.y + .020), (c.z - .034, c.y + .002)], .0055, IRON_D, x=s * .0165, bev=.0015, n=3)
        boss(b, s * .019, c.y, c.z, [(.0095, 0), (.0095, .003), (.006, .006), (0, .0065)], CRANE, s=s, n=10)
    # the wheel at the tip and the winch
    w = g.part("sheave", TIP, dict(kind="spin", axis="x", idle=0, fire=2.2))
    w.lathe(-.012, 0, 0, [(0, 0), (.030, .0), (.034, .0015), (.034, .004), (.0265, .0095), (.0265, .0145), (.034, .020), (.034, .0225), (.030, .024), (0, .024)], CABC, n=22, axis="x")
    for s in (1, -1):
        for i in range(5):
            a = 2 * PI * i / 5
            w.lathe(s * .0121, .0185 * cos(a), .0185 * sin(a), [(.0052, 0), (0, s * .0004)], IRON_D, n=8, axis="x")
    d = g.part("winch", (0, .004, .196), dict(kind="step", axis="x", angle=-1.3, time=.4))
    d.cyl(-.017, 0, 0, .014, .034, IRON_D, n=12, axis="x")
    for s in (1, -1):
        d.lathe(s * .0205 - .002, 0, 0, [(0, 0), (.0235, 0), (.0235, .004), (0, .004)], CABC, n=16, axis="x")
    # ---- what hangs from it
    L = g.part("lash", (0, 0, 0), dict(kind="lash"))
    R = .104
    hz = TIP.z + .031
    top = TIP.y - .004
    end = TIP.y - .15
    k = 6
    st = (top - end) / k
    for i in range(k + 1):
        oval_link(L, (0, top - i * st, hz), (0, 1, 0), st * 1.62, .0118, .0046, IRON, PI / 2 * (i % 2) + .5, n=5)
    for i in range(3):  # over the wheel
        a = .45 + i * .75
        oval_link(L, (0, TIP.y + .031 * sin(a), TIP.z + .031 * cos(a)), (0, cos(a), -sin(a)), st * 1.5, .0105, .0042, IRON, PI / 2 * ((i + 1) % 2), n=5, seg=8)
    p0, p1 = Vector((0, TIP.y + .012, TIP.z - .032)), Vector((0, .024, .206))
    for i in range(9):
        oval_link(L, p0.lerp(p1, (i + .5) / 9), p1 - p0, (p1 - p0).length / 9 * 1.5, .0088, .0036, IRON, PI / 2 * (i % 2), n=4, seg=8)
    with L.at(0, end - .012, hz):
        wrecker(L, R)
    # ---- in the street
    k = g.loose("x_link")
    oval_link(k, (0, 0, -.012), (0, 0, 1), .078, .027, .0115, IRON, 0, n=5)
    oval_link(k, (0, 0, .048), (0, 0, 1), .078, .027, .0115, CRANE, PI / 2, n=5)
    k = g.loose("x_hook")
    with k.at(0, 0, -.05, rx=-PI / 2):
        wrecker(k, .125, n=18, holes=False)
    k = g.loose("x_ball")
    with k.at(0, 1.42 * .27, 0):
        wrecker(k, .27, n=18, eye=False)


# ================================================================ Lock Gate: a length of canal with its two gates, and everything the water would like to do
CANVASL = M("d9cba6", .8, 0, vary=.08, scale=40, edge="f6ecd2")
OAKW = M("a8743f", .6, 0, vary=.16, scale=10, streak=.28, edge="dcae74")
PLANK = M("c58e50", .62, 0, vary=.16, scale=10, streak=.3, edge="e8c08a", ao=.6)
OAKD = M("7a4f2b", .65, 0, vary=.16, scale=10, streak=.28, edge="b58550")
SLATE = M("5c80a6", .40, .15, edge="a9c4de", vary=.05)
SLATE_D = M("3c5672", .45, .2, edge="7d9ab6")
TARB = M("24272c", .5, .15, edge="7a818a")
WHIT = M("f3f1ea", .42, 0, edge="ffffff", vary=.03)
WATER = M("4fb0cf", .08, .1, vary=.10, scale=22, edge="d8f6ff", wear=.15, glow=.10, ao=.5)
FOAM = M("e9f8fc", .6, 0, vary=.04, glow=.05)
ROPE = M("dcc79a", .85, 0, vary=.12, scale=60)
BOATR = M("b8322b", .4, 0, edge="f09a84")
BOATG = M("1f6a4c", .4, 0, edge="80c8a4")
HEEL, MITRE, LEN = Vector((.132, 0, .285)), Vector((0, 0, .392)), .170


def leaf(m):
    """One gate, drawn from its hinge at 0,0,0 along +Z to where it meets the other; +X faces out"""
    lo, hi, L = -.108, .118, LEN
    m.lathe(0, 0, 0, [(0, lo - .012), (.010, lo - .010), (.0165, lo), (.0165, hi + .012), (.012, hi + .016), (0, hi + .016)], OAKD, n=10)
    m.box(.0, lo, L - .010, .026, hi - lo, .020, OAKD, bev=.003)
    n = 5
    w = (L - .034) / n
    for i in range(n):
        m.box(-.001, lo + .006, .015 + w * (i + .5), .013 + .0014 * (i % 2), hi - lo - .010, w - .0022, PLANK, bev=0)
    m.box(-.004, lo + .008, .076, .006, hi - lo - .014, L - .036, OAKD, bev=0)
    for y, h in ((lo, .024), (-.004, .020), (hi - .024, .024)):
        m.box(.0, y, .076, .025, h, .132, OAKD, bev=.003)
    m.beam((.010, lo + .024, .018), (.010, -.006, L - .022), .008, .016, OAKD, bev=.002)
    for y in (lo + .012, .006, hi - .012):  # iron straps with their bolts
        m.box(.0145, y - .006, .045, .004, .012, .115, TARB, bev=.0012)
        for z in (.022, .088):
            m.lathe(.016, y, z, [(.0046, 0), (0, .003)], WHIT, n=6, axis="x")
        m.torus(0, y, 0, .0172, .0034, TARB, n=9, k=4)
    # the balance beam: a squared trunk that swings the gate, thick at the far end and painted white
    y0 = hi + .031
    def bar(z0, z1, mat, e=0.):
        q = lambda z: .0145 + .0085 * max(0, -z / .25)
        P = [(z, q(z) + e) for z in lin(z0, z1, 3)]
        vs = [(sx * k, y0 + sy * k * .95, z) for z, k in P for sx, sy in ((1, .55), (.55, 1), (-.55, 1), (-1, .55), (-1, -.55), (-.55, -1), (.55, -1), (1, -.55))]
        solid(m, vs, [(i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j) for i in range(2) for j in range(8)] + [tuple(range(8)), tuple(range(16, 24))], mat, 30)
    bar(-.178, L + .004, OAKW)
    bar(-.196, -.176, TARB, .0012)
    bar(-.262, -.194, WHIT)
    bar(-.268, -.260, TARB, .0012)
    for z in (.0, L - .03):
        bar(z - .006, z + .006, TARB, .0014)
    m.tube([(0, y0 + .018, -.235), (0, y0 + .050, -.232), (0, y0 + .052, -.205), (0, y0 + .017, -.200)], .0036, TARB, n=5)
    # the frame of the sluice gear, a brass pinion on it with its square
    m.box(.018, y0 - .014, .086, .018, .036, .042, TARB, bev=.004)
    m.lathe(.018, y0 + .012, .096, [(.0125, 0), (.0125, .005), (.006, .006), (.0055, .014), (0, .0145)], BRASS, n=12, axis="x")
    # water that gets through all the same
    m.box(.0125, lo + .022, .086, .006, .044, .056, TARB, bev=.0015)
    P = curve([(.012, lo + .034, .086), (.034, lo + .032, .086), (.054, lo + .008, .087), (.063, lo - .032, .088)], 2)
    strap(m, P, lambda t: .036 + .012 * t, lambda t: .010 - .004 * t, WATER, side=Z, k=6)
    for z, y in ((.072, -.022), (.087, -.040), (.103, -.028)):
        m.lathe(.0635, lo + y - .016, z, [(0, 0), (.0062, .007), (.0045, .018), (0, .026)], FOAM, n=5)


@fused("hose+tramdoor", muzzle=[0, -.01, .43], L=dict(p=[0, -.115, .19]), s=1.2, junk=[[.045, .02, -.1], [-.045, .02, -.1], [0, .055, -.03]], mag=[.0, .1, .1], off=[.13, .06, -.04], act=[.03, .08, -.09],
       line="#9fdcf2", flash=dict(kind="fan", col="#c8f2ff", size=.85),
       fx=[dict(kind="drip", at=[.05, -.1, .37], when="always", col="#a8e4f6", n=2), dict(kind="drip", at=[-.05, -.1, .37], when="always", col="#a8e4f6", n=2), dict(kind="drip", at=[0, -.06, .41], when="fire", col="#e2f9ff", n=9), dict(kind="steam", at=[0, 0, .42], when="fire", col="#eefbff", n=4)])
def lock_gate(g):
    b = g.body
    # the lock itself: an iron trough that opens out from the pipe to the gates
    HW = keys((0, .046), (.18, .050), (.75, .112), (1, .121))
    def trough(t, e=0., top=.058):
        Z_ = lin(-.035, .285, 9)
        vs, k = [], 10
        for z in Z_:
            w = HW((z + .035) / .32) - e
            lo = -.060 - .044 * ((z + .035) / .32) + e
            vs += [(x * w, y, z) for x, y in ((1, top), (1, (top + lo) / 2), (1, lo + .03), (.86, lo + .008), (.6, lo), (-.6, lo), (-.86, lo + .008), (-1, lo + .03), (-1, (top + lo) / 2), (-1, top))]
        solid(t, vs, [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(len(Z_) - 1) for j in range(k)] + [tuple(range(k)), tuple(range(len(vs) - k, len(vs)))], X)
    cut(b, SLATE, trough, lambda t: (trough(t, .012, .08), t.prism([(-.10, .274), (.10, .274), (.09, .31), (-.09, .31)], .3, X, y=-.075, axis="y", bev=0)), bev=.002)
    # stone copings on its walls, laid in blocks, and the water between them
    for s in (1, -1):
        for i in range(5):
            z0, z1 = -.030 + .0594 * i, -.030 + .0594 * (i + 1) - .002
            V = []
            for z in (z0, z1):
                w = HW((z + .035) / .32)
                V += [(s * (w - .016), .055, z), (s * (w + .010), .055, z), (s * (w + .010), .069, z), (s * (w - .016), .069, z)]
            solid(b, V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 1, 2, 3), (4, 5, 6, 7)], WHIT, 30, bev=.0025)
        # ribs down the walls
        for z in (.045, .125, .205):
            w = HW((z + .035) / .32)
            b.beam((s * (w - .001), .052, z), (s * (w - .001), -.050 - .12 * z, z), .010, .012, SLATE_D, bev=.002)
        # the iron yoke that carries the hinges
        for y in (.066, -.098):
            loft(b, [(s * .100, y, .235, .008, .008), (s * .124, y, .262, .010, .009), (s * HEEL.x, y, HEEL.z, .012, .009)], SLATE_D, n=8, step=2)
            b.lathe(s * HEEL.x, y - .009, HEEL.z, [(.020, 0), (.023, .003), (.023, .015), (.020, .018)], SLATE_D, n=14)
    def pond(u, v):
        z = -.018 + .398 * u
        w = (HW(min(1, (z + .035) / .32)) - .009) if z < .285 else .110 * (1 - (z - .285) / .108)
        return (v * w, .034 + .0024 * sin(z * 95 + v * 2) + .0016 * sin(v * 9 + z * 30), z)
    sheet(b, pond, lin(0, 1, 10), lin(-1, 1, 4), .006, WATER, 80)
    # where it wells up out of the pipe
    def froth(t):
        for i in range(14):
            a = i * 2.4
            r = math.sqrt(i / 14)
            t.ball(.028 * r * cos(a), .034, .008 + .024 * r * sin(a), .0085 + .003 * sin(i * 2.2), X, sub=1)
    cast(b, FOAM, froth, voxel=.0035, smooth=2, tris=170, soft=70)
    # the pipe behind: two flanges with their bolts, a bend down to the hose
    b.lathe(0, .0, -.150, [(.030, 0), (.044, .004), (.044, .014), (.034, .018), (.0345, .060), (.037, .085), (.052, .090), (.052, .103), (.056, .104), (.056, .118), (.040, .120)], SLATE, n=18, axis="z")
    for i in range(8):
        a = 2 * PI * (i + .5) / 8
        b.lathe(.047 * cos(a), .047 * sin(a), -.0635, [(0, 0), (.0052, .0004), (.0052, .004)], WHIT, n=6, axis="z")
        if i % 2:
            b.lathe(.0385 * cos(a), .0385 * sin(a), -.153, [(0, 0), (.005, .0004), (.005, .004)], WHIT, n=6, axis="z")
    H = curve([(0, 0, -.140), (0, -.006, -.195), (.012, -.050, -.235), (.055, -.105, -.225), (.13, -.13, -.190), (.215, -.12, -.215), (.28, -.06, -.31), (.30, .02, -.42)], 3)
    b.tube(H[1:], .031, CANVASL, n=9)
    for i in (2, 10):
        with aim(b, H[i], H[i + 1]):
            b.lathe(0, 0, 0, [(.0315, -.012), (.0375, -.010), (.0375, .0), (.034, .002), (.034, .006), (.0385, .008), (.0385, .018), (.0315, .02)], BRASS, n=14)
    # a gauge board on the wall, black feet on white
    for s in (1, -1):
        b.box(s * .0640, -.050, .083, .005, .098, .016, WHIT, bev=.001, ry=s * .42)
        for i in range(5):
            b.box(s * .0668, -.043 + .019 * i, .0845, .004, .009, .010, TARB, bev=0, ry=s * .42)
    # right hand: a mooring line wound round an iron post
    with aim(b, (0, -.046, .004), (0, -.142, -.024)) as l:
        with b.at(s=(.84, 1, 1.05)):
            b.lathe(0, 0, 0, [(.030, -.012), (.026, .004), (.0185, .012), (.0185, l - .010), (.024, l - .006), (.026, l + .004), (.018, l + .012), (0, l + .013)], TARB, n=14)
            b.tube([(.0195 * cos(2 * PI * i / 8), .014 + .0076 * i / 8, .0195 * sin(2 * PI * i / 8)) for i in range(73)], .0046, ROPE, n=3)
    side_loft(b, line([(.036, -.058), (.031, -.074), (.034, -.090), (.042, -.102)], 3), oval(.005, .004, 6), BRASS)
    side_loft(b, line([(.098, -.070), (.098, -.092), (.080, -.118), (.048, -.126), (.012, -.122), (-.010, -.116)], 3), oval(.0068, .0034, 6), SLATE_D)
    # left hand: a bollard, upside down, black with a white head
    b.lathe(0, -.172, .19, [(0, 0), (.020, .001), (.028, .006), (.029, .014), (.022, .022)], WHIT, n=16)
    b.lathe(0, -.150, .19, [(.022, 0), (.0175, .008), (.0185, .03), (.0205, .056), (.026, .064), (.026, .072)], TARB, n=16)
    # the stop valve on top of the pipe
    b.lathe(0, .030, -.098, [(.016, 0), (.015, .012), (.020, .014), (.020, .020), (.010, .023), (.007, .038)], SLATE_D, n=14)
    v = g.part("valve", (0, .070, -.098), dict(kind="open", axis="y", angle=2.4, when="reload"))
    v.torus(0, 0, 0, .033, .0052, WHIT, n=16, k=5)
    v.lathe(0, 0, 0, [(.010, -.005), (.010, .004), (.006, .007), (0, .0075)], BRASS, n=10)
    for i in range(4):
        a = PI / 2 * i + .4
        v.rod((.006 * cos(a), 0, .006 * sin(a)), (.031 * cos(a), 0, .031 * sin(a)), .0036, WHIT, 6)
    # ---- the gates
    ry = math.atan2(MITRE.x - HEEL.x, MITRE.z - HEEL.z)
    for s, n_ in ((1, "gateL"), (-1, "gateR")):
        p = g.part(n_, (s * HEEL.x, 0, HEEL.z), dict(kind="swing", axis="y", angle=s * .42, time=.45))
        with p.at(s=(s, 1, 1)), p.at(ry=ry):
            leaf(p)
        # rack and paddle: wound up out of the way when it fires
        k = g.part("rack" + n_[-1], (s * HEEL.x, 0, HEEL.z), dict(kind="slide", by=[0, .036, 0], back=.45, also=dict(kind="swing", axis="y", angle=s * .42, time=.45)))
        with k.at(s=(s, 1, 1)), k.at(ry=ry):
            k.box(.0215, .02, .076, .007, .215, .010, STEEL, bev=.001)
            for i in range(9):
                k.box(.0215, .140 + .0095 * i, .0825, .007, .0046, .005, STEEL, bev=0)
            k.box(.0215, .232, .077, .013, .010, .020, BOATR, bev=.003)
    # ---- a boat in the lock, waiting
    B = g.part("boat", (0, .040, .175), dict(kind="beat", size=.02, also=dict(kind="tick", axis="z", angle=.05, time=1.1)))
    skinned(B, [[(x * w, y, z + dz * y * 8) for x, y in ((1, .010), (.9, -.006), (-.9, -.006), (-1, .010))] for z, w, dz in ((-.078, .009, -.4), (-.066, .0165, 0), (.050, .0165, 0), (.070, .009, .3), (.079, .002, .8))], TARB, 40)
    B.box(0, .010, -.006, .029, .0035, .140, BOATR, bev=.001)
    B.box(0, .012, -.014, .026, .017, .092, BOATG, bev=.002, taper=(.88, .98))
    B.box(0, .029, -.014, .026, .003, .096, BOATR, bev=.001)
    for s in (1, -1):
        for i in range(4):
            B.lathe(s * .0118, .0205, -.047 + .022 * i, [(.0042, 0), (.0042, s * .0014), (0, s * .0014)], LAMP, n=6, axis="x")
    B.lathe(.004, .030, .012, [(.0036, 0), (.0034, .012), (.0048, .0125), (.0048, .015), (0, .015)], TARB, n=7)
    B.tube([(0, .013, -.072), (0, .024, -.080), (0, .025, -.094)], .0016, WHIT, n=4)
    # ---- worn on the back: the hose on a lock-keeper's oak wheel
    k = g.loose("x_hosereel")
    for s in (1, -1):
        x = s * .088
        k.torus(x, 0, 0, .262, .020, OAKW, n=20, k=5, axis="x")
        for i in range(4):
            a = i * PI / 4 + .2
            k.beam((x, -.26 * cos(a), -.26 * sin(a)), (x, .26 * cos(a), .26 * sin(a)), .018, .030, WHIT if i % 2 else OAKD, bev=0)
        k.cyl(x - .012, 0, 0, .055, .024, BRASS, n=12, axis="x", bev=.005)
    for i in range(3):
        k.torus(-.052 + i * .052, 0, 0, .2, .032, CANVASL if i != 1 else CORD, n=16, k=5, axis="x")
    k.cyl(-.13, 0, 0, .02, .26, TARB, n=7, axis="x")
    k.box(0, -.1, .2, .16, .34, .05, SLATE, bev=.012)


# ================================================================ Water Snake: a fire hose under pressure, up on its coil and about to strike
JADE = M("2f9f7c", .62, 0, vary=.07, scale=50, edge="9adfc4")
DEEP = M("14564e", .66, 0, vary=.07, scale=50, edge="4f9a8c")
STRAW = M("f0e4be", .7, 0, vary=.05, scale=50, edge="fffaf0")
GILT = M("d9a441", .30, .5, edge="ffe6aa")
GILT_D = M("9a6c2a", .40, .5, edge="e4b968")
BRAID = [M("2a2524", .55, 0, edge="6e625c"), M("4b3a32", .55, 0, edge="8f7868")]


def snakeskin(m, path, size, k=10, step=.0135, carry=False, side=X, tone=0):
    """A woven hose: a tube whose skin is laid in diamonds. size(t): (half width, half height). The lowest rows are its belly"""
    P = [Vector(p) for p in path]
    acc = [0.]
    for a, b in zip(P, P[1:]):
        acc.append(acc[-1] + (b - a).length)
    n = max(4, round(acc[-1] / step / 2) * 2)
    rows = []
    for i in range(n + 1):
        d = acc[-1] * i / n
        j = next(q for q in range(1, len(acc)) if d <= acc[q] + 1e-9)
        t = (d - acc[j - 1]) / (acc[j] - acc[j - 1])
        c = P[j - 1].lerp(P[j], t)
        T = (P[min(len(P) - 1, j + 1)] - P[max(0, j - 2)]).normalized()
        a = (side - T * side.dot(T)).normalized()
        if carry:
            side = a
        u = T.cross(a)
        w, h = size(i / n)
        rows.append([c + a * w * cos(g) + u * h * sin(g) for g in (2 * PI * (q + .5 * (i % 2)) / k + PI / 2 for q in range(k))])
    F = {0: [], 1: [], 2: []}
    N = n + 1
    ix = lambda i, j: i * k + j % k
    def tint(i, j):
        g = (j + .5 * (i % 2)) / k + .25   # where round the hose: .25 is the back of it, .75 its belly
        if abs((g % 1) - .75) < .14:
            return 2
        return (2, 0, 1, 0)[(i + tone) % 4]
    for i in range(-1, N - 1):
        for j in range(k):
            r_ = (i % 2)
            # corners: near one, two at its sides, far one
            l, r = (j - 1 + r_, j + r_)
            v = [q for q in ((i, j), (i + 1, r), (i + 2, j), (i + 1, l)) if 0 <= q[0] <= n]
            if len(v) >= 3:
                F[tint(i, j)].append([ix(*q) for q in v])
    vs = [tuple(p) for r in rows for p in r]
    f0 = F[tint(1, 0)][0]
    A, B_, C_ = (Vector(vs[q]) for q in f0[:3])
    mid = sum((Vector(vs[f0[0] // k * k + q]) for q in range(k)), Vector()) / k
    flip = (B_ - A).cross(C_ - A).dot(A - mid) < 0
    for c, mat in ((0, JADE), (1, DEEP), (2, STRAW)):
        if F[c]:
            m.faces(vs, [f[::-1] for f in F[c]] if flip else F[c], mat, soft=75)
    return rows


def coupling(m, p, d, r, L=.030, n=16, w=1., lugs=3):
    """Two brass rings screwed together, with lugs for the wrench. w: wider than high"""
    p, d = Vector(p), Vector(d).normalized()
    with aim(m, p - d * L / 2, p + d * L / 2), m.at(s=(w, 1, 1)):
        m.lathe(0, 0, 0, [(r * .9, 0), (r * 1.13, L * .06), (r * 1.13, L * .36), (r * 1.03, L * .42), (r * 1.03, L * .52), (r * 1.18, L * .58), (r * 1.18, L * .92), (r * .9, L)], GILT, n=n)
        for i in range(lugs):
            a = 2 * PI * i / lugs + .3
            m.rod((r * 1.1 * cos(a), L * .75, r * 1.1 * sin(a)), (r * 1.42 * cos(a), L * .75, r * 1.42 * sin(a)), r * .13, GILT_D, 6)


def strike(m, s=1.):
    """The nozzle, from 0,0,0 along +Z: round where it screws on, a flat smiling slit where it lets go"""
    S = [(0, .030, .030), (.018, .031, .029), (.040, .036, .024), (.070, .046, .017), (.092, .052, .0135)]
    rows = [[(x * s, y * s, (z - .012 * (abs(x) / a) ** 2 * (z > .05)) * s) for x, y in oval(a, b, 18, 2.6)] for z, a, b in S]
    inn = [[(x * s, y * s, (z - .012 * (abs(x) / a) ** 2) * s) for x, y in oval(a, b, 18, 2.6)] for z, a, b in ((.092, .046, .0085), (.060, .036, .006))]
    skinned(m, rows + inn[:1], GILT, caps=False)
    skinned(m, [inn[0], inn[1]], VOID, caps=False)
    m.faces(inn[1], [tuple(range(18))], VOID)
    # a rolled lip round the slit, and two lines cut round the throat
    m.tube([Vector(rows[-1][i]) for i in range(18)], .0036 * s, GILT, n=5, closed=True)
    for q in (1, 2):
        m.tube([Vector(p) * 1.008 for p in rows[q]], .0016 * s, GILT_D, n=4, closed=True)
    for x in (-.022, 0, .022):  # vanes in the slit
        m.box(x * s, -.008 * s, .076 * s, .0024 * s, .016 * s, .018 * s, GILT_D, bev=0)


@fused("hose+whip", muzzle=[0, .168, .475], L=dict(p=[0, -.085, .185]), junk=[[.044, -.005, -.10], [-.044, -.005, -.10], [0, -.05, .1]], mag=[.03, .02, -.03], off=[.13, -.08, -.1], act=[.05, .03, .05],
       line="#a6ecdc", flash=dict(kind="fan", col="#c9fff0", size=.72),
       fx=[dict(kind="drip", at=[0, .155, .465], when="always", col="#b4efe4", n=1), dict(kind="drip", at=[0, .165, .47], when="fire", col="#d8fff6", n=9), dict(kind="steam", at=[0, .11, .24], when="fire", col="#effffb", n=3)])
def water_snake(g):
    b = g.body
    yz = lambda pts, n=6: curve([(x, y, z) for z, y, x in pts], n)
    # the lower turn: along the hands, round at the front and back over itself
    low = yz([(-.205, -.014, 0), (-.12, .0, 0), (.0, .004, 0), (.12, .004, 0), (.205, .012, 0), (.250, .050, 0), (.232, .098, 0), (.185, .118, 0)], 5)
    snakeskin(b, low, lambda t: (keys((0, .034), (.5, .038), (1, .036))(t), keys((0, .032), (.5, .034), (1, .031))(t)), k=12)
    # what comes from the reel: one loose loop
    back = curve([(0, -.016, -.215), (-.012, -.040, -.268), (-.03, -.105, -.285), (.0, -.165, -.255), (.075, -.180, -.215), (.165, -.145, -.225), (.26, -.06, -.32), (.30, .02, -.42)], 5)
    snakeskin(b, back, lambda t: (.031, .029), k=8, step=.0175, carry=True)
    coupling(b, back[-2], Vector(back[-1]) - Vector(back[-3]), .034, .036, lugs=0)
    b.ball(*back[-2], .030, GILT_D, sub=1)
    coupling(b, low[1], (0, .1, 1), .037, .034, lugs=0)
    # rings, each smaller than the last, that rattle when the pressure comes on
    R = g.part("rattle", (0, -.0125, -.196), dict(kind="tick", axis="z", angle=.35, time=.16))
    with R.at(rx=PI / 2 + .12 + PI):
        y = 0
        for i in range(5):
            r = .0445 - .0032 * i
            R.lathe(0, y, 0, [(r * .75, 0), (r * .96, .001), (r, .004), (r * .96, .008), (r * .75, .009)], GILT if i % 2 == 0 else STRAW, n=16)
            y += .0098
    # the frame that keeps hold of it: two clamps on a rail, grown together with the grips
    def frame(t):
        for z in (-.045, .165):
            for i in range(20):
                a = 2 * PI * i / 20
                t.ball(.0395 * cos(a), .004 + .0365 * sin(a), z, .0075, X, sub=1, s=(1, 1, 1.5))
        loft(t, [(0, -.034, -.062, .012, .008), (0, -.043, -.03, .015, .012), (0, -.047, .04, .010, .0085), (0, -.047, .11, .010, .0085), (0, -.042, .165, .014, .011), (0, -.032, .192, .011, .007)], X, n=10)
        loft(t, [(0, -.035, .002, .016, .021), (0, -.054, -.004, .0165, .021), (0, -.066, -.008, .016, .020)], X, n=10)
        loft(t, [(0, -.035, .183, .014, .014), (0, -.050, .185, .015, .015), (0, -.058, .185, .016, .016)], X, n=10)
    cast(b, GILT, frame, voxel=.0036, smooth=4, tris=980)
    for z in (-.045, .165):
        for s in (1, -1):
            screw(b, (s * .0465, .004, z), (s, 0, 0), .0058, GILT_D)
    # right hand: the braided handle of a whip, with its knob and wrist loop
    G = [Vector((0, -.060, -.006)), Vector((0, -.085, -.012)), Vector((0, -.112, -.021)), Vector((0, -.142, -.032))]
    k, N = 10, 12
    Pg = curve(G, 4)
    rows = []
    for i in range(N + 1):
        c, d = Vector(Pg[i]), (G[-1] - G[0]).normalized()
        f = d.cross(X)
        w = keys((0, 1), (.35, .92), (.7, 1.06), (1, .94))(i / N)
        rows.append([c + X * .0178 * w * cos(a) + f * .0222 * w * sin(a) for a in (2 * PI * (q + .5 * (i % 2)) / k for q in range(k))])
    vs = [tuple(p) for r in rows for p in r]
    F = [[], []]
    for i in range(-1, N):
        for j in range(k):
            o = i % 2
            v = [q for q in ((i, j), (i + 1, j + o), (i + 2, j), (i + 1, j - 1 + o)) if 0 <= q[0] <= N]
            if len(v) >= 3:
                F[(i + (j if i % 2 else j + 1)) % 2].append([a * k + c_ % k for a, c_ in v])
    A, B_, C_ = (Vector(vs[q]) for q in F[0][12][:3])
    fl = (B_ - A).cross(C_ - A).dot(A - (G[0] + G[-1]) / 2) < 0
    for q in (0, 1):
        b.faces(vs, [f[::-1] for f in F[q]] if fl else F[q], BRAID[q], soft=75)
    d = (G[-1] - G[0]).normalized()
    with aim(b, G[-1], G[-1] + d), b.at(s=(.9, 1, 1.1)):
        b.lathe(0, 0, 0, [(.0185, -.003), (.0215, .001), (.0215, .006), (.0165, .009), (.021, .017), (.0195, .026), (.010, .032), (0, .033)], GILT, n=16)
    b.tube(curve([(0, -.166, -.052), (.004, -.196, -.062), (.010, -.222, -.044), (.004, -.206, -.020), (0, -.174, -.030)], 4), .0032, BRAID[1], n=5)
    side_loft(b, line([(.040, -.050), (.035, -.066), (.038, -.082), (.047, -.094)], 3), oval(.005, .004, 6), STRAW)
    side_loft(b, line([(.108, -.052), (.106, -.076), (.086, -.104), (.050, -.112), (.012, -.108), (-.006, -.102)], 3), oval(.0068, .0034, 6), GILT_D)
    # left hand: straw-colored horn with turned rings
    b.lathe(0, -.152, .185, [(0, 0), (.012, .001), (.0185, .006), (.0195, .013), (.0165, .020), (.0175, .034), (.0195, .055), (.0185, .076), (.0165, .090), (.0165, .096)], STRAW, n=14)
    for y, r in ((-.134, .0185), (-.066, .0185)):
        b.lathe(0, y, .185, [(r * .85, 0), (r, .0014), (r, .0042), (r * .85, .0056)], GILT_D, n=14)
    # a gauge on the rear clamp
    with b.at(-.046, .022, -.045, rz=PI / 2 - .5):
        b.lathe(0, 0, 0, [(.008, -.004), (.008, .006), (.0195, .007), (.0205, .010), (.0205, .017), (.0175, .0185), (.0170, .0165)], GILT, n=18)
        b.lathe(0, 0, 0, [(.0172, .0166), (0, .0168)], STRAW, n=18)
        for i in range(7):
            a = -2.2 + 4.4 * i / 6
            b.box(.0135 * sin(a), .0166, .0135 * cos(a), .0016, .0008, .0038, BRAID[0] if i < 5 else CEDAR, bev=0, ry=a)
        b.box(.004, .0170, .003, .0020, .0008, .017, CEDAR, bev=0, ry=.9)
    # the lever that opens it, on the upper side
    v = g.part("lever", (0, .040, .045), dict(kind="swing", axis="x", angle=.45, time=.3))
    v.cyl(-.014, 0, 0, .0085, .028, GILT_D, n=12, axis="x")
    for s in (1, -1):
        v.tube([(s * .0115, 0, 0), (s * .010, .012, -.018), (s * .004, .020, -.045)], .0036, GILT, n=5)
    v.lathe(0, .0195, -.075, [(0, -.004), (.0075, -.002), (.0095, .006), (.0065, .018), (.005, .032)], STRAW, n=10, axis="z")
    b.box(0, .032, .045, .012, .012, .022, GILT_D, bev=.002)
    # ---- neck, hood and head: this is what strikes
    O = Vector((0, .118, .185))
    H = g.part("head", O, dict(kind="swing", axis="x", angle=.13, time=.35, also=dict(kind="tick", axis="y", angle=.07, time=1.3)))
    up = [Vector(p) - O for p in yz([(.190, .1175, 0), (.150, .134, 0), (.118, .170, 0), (.128, .212, 0), (.172, .238, 0), (.232, .243, 0), (.292, .231, 0), (.345, .209, 0), (.378, .194, 0)], 5)]
    wide = keys((0, .035), (.20, .037), (.50, .126), (.64, .120), (.90, .037), (1, .031))
    thick = keys((0, .031), (.22, .031), (.50, .0165), (.68, .0175), (.90, .028), (1, .029))
    rows = snakeskin(H, up, lambda t: (wide(t), thick(t)), k=16, step=.0125, tone=2)
    # brass ribs that spread the hood, under it, and a cord sewn along its rim
    n = len(rows) - 1
    for s in (1, -1):
        rim = []
        for i in range(round(n * .26), round(n * .86)):
            rim.append(max(rows[i], key=lambda p: s * p.x) + X * s * .001)
        rim = [(p + q) / 2 for p, q in zip(rim, rim[1:])]
        H.tube(rim, .0046, GILT, n=6)
        for f_ in (.35, .72):
            L_ = []
            for i in range(round(n * .30), round(n * .84), 2):
                c = sum(rows[i], Vector()) / len(rows[i])
                q = c + X * s * f_ * wide(i / n)
                T = (sum(rows[i + 1], Vector()) - sum(rows[i - 1], Vector())).normalized()
                L_.append(q - T.cross(X) * -1 * -(thick(i / n) * math.sqrt(1 - f_ * f_) + .0005))
            H.tube(L_, .0030, GILT_D, n=5)
    coupling(H, up[0], (0, .4, -1), .038, .032, lugs=3)
    e = Vector(up[-1])
    dd = (Vector(up[-1]) - Vector(up[-3])).normalized()
    coupling(H, e, dd, .0325, .026, lugs=3)
    with aim(H, e + dd * .008, e + dd), H.at(rx=-PI / 2), H.at(rz=PI):
        strike(H)
    # ---- on the back: the rest of it, coiled on a brass reel
    k = g.loose("x_hosereel")
    for s in (1, -1):
        k.torus(s * .09, 0, 0, .255, .017, GILT, n=20, k=5, axis="x")
        for i in range(5):
            a = i * 2 * PI / 5
            k.rod((s * .09, 0, 0), (s * .09, .25 * cos(a), .25 * sin(a)), .012, GILT_D, 4)
        k.cyl(s * .09 - .012, 0, 0, .05, .024, STRAW, n=12, axis="x", bev=0)
    for i in range(3):
        k.torus(-.054 + i * .054, 0, 0, .2, .034, (JADE, STRAW, DEEP)[i], n=16, k=6, axis="x")
    k.cyl(-.13, 0, 0, .02, .26, GILT_D, n=7, axis="x")
    k.box(0, -.1, .2, .16, .34, .05, DEEP, bev=.012)
    # a length of it, and its head, for when it gets away
    k = g.loose("x_link")
    snakeskin(k, [(0, 0, -.05), (0, 0, 0), (0, 0, .09)], lambda t: (.032, .028), k=8, step=.018)
    k.lathe(0, 0, -.056, [(.026, 0), (.039, .002), (.039, .018), (.026, .020)], GILT, n=10, axis="z")
    k = g.loose("x_hook")
    snakeskin(k, [(0, 0, -.07), (0, 0, -.02), (0, 0, .03), (0, 0, .08)], lambda t: (keys((0, .03), (.5, .10), (1, .034))(t), keys((0, .028), (.5, .02), (1, .03))(t)), k=10, step=.018)
    with k.at(0, 0, .075):
        strike(k, 1.15)
