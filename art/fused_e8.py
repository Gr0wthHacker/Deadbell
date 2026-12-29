"""Five that burn and boom: a club chair with two columns, a toaster, a pair of swans on gas, a procession torch and a snail with a forge."""
import fused_loose as loose
from fuse_lib import *

DARK = M("23262b", .55, .25, edge="6c747c")


# ---------------------------------------------------------------- small shapes used by these five
def fire(m, p, d, L, r, mat, bend=(0, 0, 0), n=7, k=6, fat=.3):
    """One tongue of flame: full near its foot, leaning over toward its tip"""
    p, d, q = Vector(p), Vector(d).normalized() * L, Vector(bend)
    P = [p + d * t + q * t * t for t in [i / k for i in range(k + 1)]]

    def w(t):
        return max(.04, (.62 + .38 * sin(min(1, t / fat) * PI / 2)) if t < fat else cos((t - fat) / (1 - fat) * PI / 2) ** .8)
    sweep(m, P, oval(r, r, n), mat, scale=w, soft=80)


def tack(m, p, out, r, mat, n=5):
    with aim(m, p, Vector(p) + Vector(out)):
        m.lathe(0, 0, 0, [(r, -.001), (r * .8, r * .42), (0, r * .72)], mat, n=n, soft=75)


def rim(b, r0, r1, z0, z1, mat, n=20, bev=.0015):
    """A short tube round the barrel's axis, open in the middle"""
    b.lathe(0, 0, 0, [(r0, z1), (r0, z0), (r1 - bev, z0), (r1, z0 + bev), (r1, z1 - bev), (r1 - bev, z1), (r0, z1)], mat, n=n, axis="z")


def bow(b, mat, a, z1, low, end, w=.0105, h=.0055):
    """A trigger guard from a = (z, y) at the front, round z1 and down to low, into the grip at end = (z, y)"""
    strap(b, curve([(0, a[1], a[0]), (0, (a[1] + low) / 2, z1), (0, low + .005, z1 - .012), (0, low, (z1 + end[0]) / 2), (0, low + .006, end[0] + .012), (0, end[1], end[0])], 3), w, h, mat, k=6)


def band(b, r, z0, z1, mat, n=16):
    b.lathe(0, 0, 0, [(r, z0), (r, z1)], mat, n=n, axis="z")


# ================================================================ Double Thumper: an armchair behind two columns
BRZ = M("b57f45", .36, .5, edge="ffd59a")
POT = M("27518f", .3, .12, vary=.05, edge="8fb2e4")
BRZ_D = M("77502c", .44, .45, edge="d9a566")
OXF = M("33599a", .36, 0, vary=.08, scale=9, edge="7ea0d2")
OXF_D = M("1d355e", .5, 0, edge="5f82b8")
IVORY = M("efe2c2", .36, 0, vary=.05, edge="fffaf0")
MAHOG = M("6b2f22", .38, 0, vary=.2, streak=.2, scale=8, edge="b06a4c")


def quilt(m, zs, sec, mat, pitch=.06, deep=.011, off=(0, 0), n=10):
    """Buttoned leather. zs: places along z. sec(z) = (middle height, half width, half height). off: where one button sits. Returns the places of all the others on the left side"""
    def puff(z, y):
        u, v = (z - off[0]) / pitch, (y - off[1]) / pitch
        return deep * ((abs(sin(PI * (u + v))) * abs(sin(PI * (u - v)))) ** .55 - .6)

    def side(z, q):
        y, w, h = sec(z)
        e = (1 - abs(q) ** 3.4) ** .4
        return Vector((w * e + puff(z, y + q * h) * min(1, e * 1.2), y + q * h, z))
    vs = []
    for z in zs:
        L = [side(z, -.985 + 1.97 * i / n) for i in range(n + 1)]
        vs += [tuple(p) for p in L] + [(-p.x, p.y, p.z) for p in L[::-1]]
    N = 2 * n + 2
    fs = [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(len(zs) - 1) for j in range(N)]
    solid(m, vs, fs + [tuple(range(N)), tuple(range((len(zs) - 1) * N, len(zs) * N))], mat, 75)
    out = []
    for i in range(-9, 10):
        for j in range(-9, 10):
            z, y = off[0] + i * pitch / 2, off[1] + j * pitch / 2
            if (i + j) % 2 == 0 and zs[0] + .008 < z < zs[-1] - .008:
                yy, w, h = sec(z)
                if abs(y - yy) < h * .82:
                    out.append(side(z, (y - yy) / h))
    return out


def column(b, z0, z1, r, mat, flutes=14, swell=.0016):
    """A fluted shaft along z"""
    o = []
    for i in range(flutes):
        for da, k in ((0, 1), (.22, 1), (.45, .885), (.77, .885)):
            a = 2 * PI * (i + da) / flutes
            o.append((r * k * cos(a), r * k * sin(a)))
    sweep(b, [(0, 0, z0 + (z1 - z0) * t) for t in (0, .5, 1)], o, mat, scale=lambda t: 1.05 - .1 * t * t, soft=32)


@fused("thumper+thumper", muzzle=[[0, .126, .47], [0, .01, .47]], L=dict(p=[0, -.096, .29]), sight=[0, .186, .05], butt=[0, -.025, -.3],
       mag=[.1, .066, .16], off=[.2, .02, .0], act=[.1, .066, .14],
       junk=[[.05, .0, .245], [-.05, .13, .25], [-.03, .02, .02], [.0, -.06, .17]],
       flash=dict(kind="bloom", col="#ffc271", size=.7),
       fx=[dict(kind="smoke", at=[0, .126, .47], when="fire", col="#e9dfca", n=4), dict(kind="smoke", at=[0, .01, .47], when="fire", col="#e9dfca", n=4), dict(kind="ember", at=[0, .066, .24], when="fire", col="#ffb050", n=3)])
def double_thumper(g):
    b = g.body
    C, R, D = .07, .061, .168

    # the frame: a shield behind the drum, a keel under it and a yoke for both columns
    def frame(t):
        t.lathe(0, C, .072, [(0, -.03), (.03, -.028), (.05, -.012), (.082, 0), (.0925, .007), (.0925, .02), (.086, .024), (0, .024)], BRZ, n=28, axis="z")
        strap(t, curve([(0, .036, -.075), (0, .03, -.03), (0, .035, .02), (0, .05, .07)]), keys((0, .036), (.5, .046), (1, .06)), keys((0, .06), (.5, .078), (1, .11)), BRZ)
        strap(t, curve([(0, .0, .03), (0, -.03, .065), (0, -.049, .11), (0, -.052, .18), (0, -.046, .235), (0, -.02, .262)]), keys((0, .034), (.4, .03), (1, .04)), keys((0, .05), (.35, .024), (.8, .022), (1, .04)), BRZ)
        for y in (C - R, C + R):
            t.cyl(0, y, .24, .05, .032, BRZ, n=24, axis="z")
        t.box(0, C - .05, .256, .052, .1, .032, BRZ, bev=.006)
        t.cyl(0, .02, -.028, .021, .001, BRZ, n=8)
    cast(b, BRZ, frame, voxel=.0036, tris=1000)
    b.cyl(0, C, .06, .011, .2, STEEL, n=10, axis="z")
    for y in (C - R, C + R):
        with b.at(0, y, 0):
            b.lathe(0, 0, .2715, [(.05, 0), (.05, .003), (.036, .005)], BRZ_D, n=20, axis="z")
    for s in (-1, 1):  # rosettes on the yoke
        boss(b, s * .0255, C, .256, [(.0155, 0), (.0155, .003), (.008, .004), (.006, .008), (0, .009)], BRZ_D, s, n=10)

    # leather armchair of a stock
    zs = [-.29 + i * .0125 for i in range(18)]

    def sec(z):
        t = (z + .292) / .23
        return (-.026 + .055 * keys((0, 0), (1, 1))(t), .0275 - .004 * t, .077 - .045 * keys((0, 0), (.95, 1))(t))
    for p in quilt(b, zs, sec, OXF, off=(-.252, -.034)):
        mirror(lambda s: tack(b, (s * (p.x + .0002), p.y, p.z), (s, 0, 0), .0056, BRZ, 6))
    # the roll of the arm: over the top and down the back, piped with tacks
    P = curve([(0, .034, -.078), (0, .052, -.13), (0, .057, -.2), (0, .054, -.262), (0, .037, -.297), (0, -.0, -.304), (0, -.05, -.303), (0, -.092, -.297), (0, -.107, -.278)], 3)
    strap(b, P, keys((0, .03), (.2, .05), (.9, .058), (1, .048)), keys((0, .014), (.25, .03), (.9, .03), (1, .018)), OXF, k=8)
    for i in range(3, len(P) - 2, 2):
        p, d = Vector(P[i]), (Vector(P[i + 1]) - Vector(P[i - 1])).normalized()
        up = Vector((0, d.z, -d.y))
        n = up if up.y > 0 or up.z < 0 else -up
        for s in (-1, 1):
            tack(b, p + X * s * .0238 * keys((0, .8), (.25, 1), (1, 1.1))(i / len(P)) - n * .0085, (s, 0, 0), .0046, BRZ, 5)
    # where the leather is let into the bronze
    strap(b, [(0, .034, -.085), (0, .035, -.066)], .05, .074, BRZ_D, k=14)
    mirror(lambda s: tack(b, (s * .0245, .035, -.076), (s, 0, 0), .007, BRZ, 10))

    # grip in the same leather with a piped seam
    G = curve([(0, .012, -.02), (0, -.04, -.023), (0, -.09, -.037), (0, -.124, -.046)], 4)
    strap(b, G, keys((0, .036), (.5, .035), (1, .039)), keys((0, .06), (.45, .045), (.8, .042), (1, .05)), OXF_D, k=10)
    strap(b, [Vector(p) + Vector((0, 0, .0225)) for p in G[1:]][::2], .012, .006, IVORY, k=5)
    for i in range(2, len(G), 2):
        tack(b, Vector(G[i]) + Vector((0, .0, .0268)), (0, 0, 1), .0036, BRZ)
    strap(b, [(0, -.121, -.045), (0, -.13, -.0475), (0, -.136, -.049)], keys((0, .044), (1, .036)), keys((0, .055), (1, .044)), BRZ, k=14)
    trigger(b, z=.036, y=-.004, mat=IVORY, guard=None)
    bow(b, BRZ, (.074, -.028), .078, -.066, (-.004, -.05))

    # the leg of the chair for the left hand
    with b.at(0, 0, .29):
        b.lathe(0, -.158, 0, [(.013, .018), (.0095, .025), (.0125, .031), (.0165, .044), (.0205, .062), (.0195, .078), (.0135, .096), (.02, .102), (.02, .108), (.015, .112)], MAHOG, n=11)
        b.lathe(0, -.16, 0, [(0, 0), (.012, 0), (.0178, .008), (.0172, .017), (.0125, .021)], BRZ, n=12)
        b.lathe(0, -.053, 0, [(.017, 0), (.0215, .004), (.023, .012), (.02, .02), (.022, .03)], BRZ, n=12)
    strap(b, [(0, -.03, .262), (0, -.034, .29), (0, -.034, .31)], .034, keys((0, .028), (1, .014)), BRZ, k=8)

    # the drum: six wide pots round a flower
    d = g.part("drum", (0, C, D), dict(kind="step", axis="z", angle=PI / 3, time=.45))
    d.lathe(0, 0, -.064, [(0, 0), (.056, 0), (.056, .01), (.03, .02), (.03, .1), (.036, .112), (.03, .1225), (.0115, .1225)], BRZ_D, n=14, axis="z")
    for i in range(6):
        a = PI / 2 + i * PI / 3
        with d.at(R * cos(a), R * sin(a), 0):
            d.lathe(0, 0, -.064, [(.03, 0), (.043, .008), (.0452, .025), (.0425, .1)], POT, n=14, axis="z")
            d.lathe(0, 0, .034, [(.0425, 0), (.0472, .004), (.0472, .0185), (.039, .0215), (.036, .006)], BRZ, n=14, axis="z")
            band(d, .0455, -.022, -.013, IVORY, n=14)
            # a shell looks out of each: ivory nose, bronze button
            d.lathe(0, 0, .03, [(.0358, .008), (.031, .02), (.02, .0258), (.009, .0265)], IVORY, n=12, axis="z")
            d.lathe(0, 0, .055, [(.0105, 0), (.009, .005), (0, .006)], BRZ, n=7, axis="z")

    # two columns that slide back into the yoke
    v = g.part("columns", (0, C, .27), dict(kind="slide", by=[0, 0, -.016], back=.3))
    for y in (-R, R):
        with v.at(0, y, 0):
            v.cyl(0, 0, -.018, .034, .04, STEEL_D, n=16, axis="z")
            v.lathe(0, 0, .02, [(.03, 0), (.046, 0), (.0485, .0045), (.046, .009), (.0415, .0105), (.0425, .0155), (.036, .019)], BRZ, n=15, axis="z")
            column(v, .036, .148, .0385, IVORY, flutes=10)
            # the capital is the muzzle
            v.lathe(0, 0, .142, [(.031, 0), (.0392, .001), (.0392, .006), (.036, .008), (.0385, .015), (.047, .025), (.055, .031), (.055, .043), (.052, .046), (.0405, .046), (.037, .038)], BRZ, n=18, axis="z")
            v.lathe(0, 0, .15, [(0, 0), (.0365, 0), (.0372, .031)][::-1], HOLE, n=18, axis="z")
    v.box(0, -.024, .045, .012, .048, .07, BRZ_D, bev=.003)
    v.lathe(0, 0, .036, [(.0, -.002), (.018, 0), (.02, .004), (.02, .062), (.015, .07), (.008, .073), (0, .081)], BRZ, n=16, axis="z")
    # sight: a bead between two leaves
    v.box(0, R + .053, .182, .004, .012, .006, IVORY, bev=.001)
    b.box(0, C + .086, .078, .024, .012, .01, BRZ_D, bev=0)
    mirror(lambda s: b.box(s * .008, C + .096, .078, .006, .012, .006, BRZ_D, bev=0))

    # two hammers on one trigger
    for s, tm in ((1, .28), (-1, .34)):
        h = g.part("hammer" + "lr"[s < 0], (s * .017, .066, .012), dict(kind="swing", axis="x", angle=.75, time=tm))
        strap(h, curve([(0, -.012, 0), (0, .012, -.002), (0, .034, -.008), (0, .046, -.024), (0, .043, -.041)], 3), .0085, keys((0, .02), (.4, .012), (.75, .009), (1, .0055)), STEEL, k=5)
        h.box(0, .022, .008, .0085, .012, .016, STEEL, bev=.002)
        boss(h, s * .004, 0, 0, [(.0085, 0), (.0085, .002), (.005, .0035), (0, .004)], IVORY, s, n=8)
    loose.double_round(g.loose("x_bomb"), POT, IVORY, BRZ)


# ================================================================ Toaster: a streamlined breakfast that bites
CHR = M("dbe4e8", .2, .45, vary=.03, edge="ffffff")
CHR_D = M("7f888d", .34, .5, edge="d4dadd")
BAKE = M("242126", .4, .05, vary=.04, edge="6d666b")
CRUST = M("a9622c", .75, 0, vary=.18, scale=14, edge="d69a58")
CRUMB = M("eebf74", .85, 0, vary=.16, scale=22, edge="ffe0a4")
HOT = Mat("ff5a14", .5, glow=1., wear=0, dirt=0, vary=0)
HOT_Y = Mat("ffc04a", .5, glow=1., wear=0, dirt=0, vary=0)
EMBER = Mat("c8380f", .6, glow=.75, wear=0, dirt=0, vary=0)
CLOTH = M("b8402f", .9, 0, vary=.05, edge="d9705c")
CLOTH_W = M("ece2cf", .9, 0, vary=.05)


def cloth_cord(m, P, r=.0062, k=6, phase=0):
    """A cord in woven cloth: red with a cream thread that winds round it"""
    P = [Vector(p) for p in P]
    vs, N, prev = [], len(P), None
    for i, p in enumerate(P):
        d = (P[min(N - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        u = d.cross(X) if prev is None else prev - d * prev.dot(d)
        u.normalize()
        prev = u
        w = d.cross(u)
        vs += [tuple(p + (u * cos(2 * PI * j / k) + w * sin(2 * PI * j / k)) * r) for j in range(k)]
    F = [[], []]
    for i in range(N - 1):
        for j in range(k):
            q = (j + 1) % k
            F[(i + j + phase) % 3 == 0].append((i * k + j, i * k + q, i * k + k + q, i * k + k + j))
    n0 = Vector(vs[1]) - Vector(vs[0])
    flip = n0.cross(Vector(vs[k]) - Vector(vs[0])).dot(Vector(vs[0]) - P[0]) < 0
    for f, mat in zip(F, (CLOTH, CLOTH_W)):
        m.faces(vs, [q[::-1] if flip else q for q in f], mat, soft=80)


def bread(k=1., o=0.):
    """The outline of a slice, (z, y), standing on 0. k: size, o: how far in"""
    p = [(.054, 0), (.0565, .012), (.0565, .062), (.0625, .074), (.0655, .09), (.059, .107), (.043, .1155), (.022, .1185), (0, .1175)]
    p = line(p, 2)
    p = p + [(-z, y) for z, y in p[::-1][1:]]
    return [(z * k * (1 - o / .06), (y - .058) * k * (1 - o / .06) + .058 * k) for z, y in p]


@fused("arcrod+burner", muzzle=[0, .072, .4], L=dict(p=[0, -.034, .212]), mag=[.0, .2, .11], off=[.1, .24, .04], act=[.0, .12, -.07],
       junk=[[.07, .03, .245], [-.07, .03, -.02], [-.045, .115, .24]],
       flash=dict(kind="fan", col="#ff9a3c", size=.5),
       fx=[dict(kind="flame", at=[0, .072, .37], when="fire", col="#ff8a30", n=4), dict(kind="arc", at=[.0, -.15, .115], to=[0, -.05, .14], when="fire", col="#9fdcff", n=2),
           dict(kind="glow", at=[0, .15, .11], when="hot", col="#ff7a22", n=3), dict(kind="smoke", at=[0, .2, .11], when="hot", col="#cfc6bb", n=2)])
def toaster(g):
    b = g.body
    Z0, L, H, W = .112, .172, .165, .066

    # the loaf: one arch of chrome, seen from the side and from the end
    def arch(z, k=1.):
        u = min(1, abs((z - Z0) / (L * k)))
        return H * k * (1 - u ** 2.5) ** (1 / 2.3), W * (1 - u ** 7) ** (1 / 5)

    def shell(t):
        vs, n = [], 22
        zs = [Z0 - L * cos(PI * i / 22) * .9995 for i in range(23)]
        for z in zs:
            h, w = arch(z)
            h, w = max(h, .004), max(w, .02)
            for j in range(n):
                a = PI * j / (n - 1)
                c, q = cos(a), sin(a)
                vs.append((w * math.copysign(abs(c) ** .62, c), h * q ** .62, z))
        fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(zs) - 1) for j in range(n)]
        solid(t, vs, fs + [tuple(range(n)), tuple(range((len(zs) - 1) * n, len(zs) * n))], CHR, 50)

    def holes(t):
        for s in (-1, 1):
            t.box(s * .029, .05, Z0, .03, .2, .152, CHR, bev=.009)
    cut(b, CHR, shell, holes, bev=.0014, soft=48)
    b.box(0, .026, Z0, .1075, .068, .19, HOT, bev=0)
    for s in (-1, 1):  # glowing wire along the walls of each slot
        for x in (.0165, .0415):
            for y, h in ((.118, .0035), (.133, .0035)):
                b.box(s * x, y, Z0, .002, h, .142, HOT, bev=0)
    b.box(0, .148, Z0, .006, .008, .14, CHR_D, bev=.002)
    # each side: a black half-moon let into the chrome, a bright line round it, and slits where the wires glow
    def skin(z, y, o=0.):
        h, w = arch(z)
        q = min(.999, y / h)
        c = (1 - q ** (2 / .62)) ** .31
        return w * c + o

    def moon(k, i, n, o):
        a = PI * (.02 + .96 * i / n)
        z = Z0 - L * k * .97 * cos(a)
        y = max(.0105, arch(Z0 + (z - Z0) / k)[0] * k * .92)
        return z, y
    for s in (-1, 1):
        vs, fs, n, r = [], [], 16, 4
        for i in range(n + 1):
            z, y = moon(.8, i, n, 0)
            for j in range(r + 1):
                v = .009 + (y - .009) * j / r
                vs.append((s * skin(z, v, .0012), v, z))
        for i in range(n):
            for j in range(r):
                f = (i * (r + 1) + j, i * (r + 1) + j + 1, (i + 1) * (r + 1) + j + 1, (i + 1) * (r + 1) + j)
                fs.append(f[::-1] if s < 0 else f)
        b.faces(vs, fs, BAKE, soft=60)
        for k, w, m in ((.8, .0055, CHR_D), (.92, .0034, BAKE)):
            pts = [(s * skin(z, y, .001), y, z) for z, y in (moon(k, i, 14, 0) for i in range(15))]
            strap(b, pts, w, .005, m, side=Y, k=5)
        for i in range(7):
            z = Z0 - .09 + i * .03
            y0, y1 = .022, .052 + .046 * sin(PI * (i + .5) / 7)
            P = [(s * skin(z + .012 * t, y0 + (y1 - y0) * t, .0014), y0 + (y1 - y0) * t, z - .004 + .012 * t) for t in (0, .5, 1)]
            strap(b, P, .0088, .003, HOT, side=Z, k=6)
            strap(b, [Vector(p) + Vector((s * .0022, 0, .0062)) for p in P], .0045, .006, CHR, side=Z, k=6)

    # bakelite sole with feet
    plan = oval(1, 1, 28, 5)
    b.prism([(x * .069, Z0 + z * .176) for x, z in plan][::-1], .018, BAKE, y=-.018, axis="y", bev=.005)
    b.prism([(x * .074, Z0 + z * .182) for x, z in plan][::-1], .007, CHR, y=-.0005, axis="y", bev=.0022)
    for z in (-.03, .285):
        for s in (-1, 1):
            b.lathe(s * .052, -.032, z, [(0, 0), (.012, 0), (.0145, .004), (.012, .012), (.014, .018)], BAKE, n=10)
    b.box(0, -.024, Z0 + .1, .085, .01, .11, BAKE, bev=.004)

    # nose: a round lamp of a grille
    b.lathe(0, .072, .245, [(.056, 0), (.056, .02), (.053, .036), (.053, .05), (.058, .058), (.06, .066), (.058, .076), (.052, .081), (.047, .078), (.0455, .066)], CHR, n=28, axis="z")
    b.torus(0, .072, .303, .059, .0055, BAKE, n=26, k=5, axis="z")
    b.lathe(0, .072, .306, [(0, .001), (.02, .001), (.047, -.002)][::-1], HOT, n=20, axis="z")
    b.lathe(0, .072, .3075, [(0, .002), (.024, .0)][::-1], HOT_Y, n=14, axis="z")
    for i in range(-3, 4):
        y = i * .0125
        w = math.sqrt(max(0, .0475 ** 2 - y * y))
        strap(b, curve([(-w, .072 + y, .318), (0, .072 + y, .318 + .021 * (w / .0475)), (w, .072 + y, .318)], 3), .0052, .004, CHR, side=Y, k=5)
    strap(b, curve([(0, .072 - .047, .32), (0, .072, .345), (0, .072 + .047, .32)], 4), .009, .005, BAKE, k=6)

    # grip in ribbed bakelite, stepped like a radio
    G = curve([(0, -.004, -.004), (0, -.045, -.004), (0, -.09, -.014), (0, -.122, -.022)], 4)
    strap(b, G, keys((0, .038), (.5, .034), (1, .037)), keys((0, .056), (.45, .044), (1, .046)), BAKE, k=12)
    for i in range(6):
        p = Vector(G[2 + i]) if 2 + i < len(G) else Vector(G[-1])
        strap(b, [p + Y * .003, p - Y * .003], .0395, .0475 + .006 * (i == 0), CHR_D if i == 5 else BAKE, k=12)
    strap(b, [(0, -.12, -.0215), (0, -.128, -.0235), (0, -.133, -.025)], keys((0, .041), (1, .034)), keys((0, .05), (1, .042)), CHR, k=12)
    trigger(b, z=.043, y=-.014, mat=CHR, guard=None)
    bow(b, CHR_D, (.088, -.014), .094, -.066, (.014, -.05))

    # the lever at the back rides in a slot and jumps when the toast does
    def back(y):
        return Z0 - L * (1 - (y / H) ** 2.3) ** (1 / 2.5)
    strap(b, [(0, y, back(y) - .0012) for y in (.04, .055, .07, .085, .1, .114)], .017, .005, CHR_D, k=6)
    strap(b, [(0, y, back(y) - .0028) for y in (.044, .055, .07, .085, .1, .11)], .008, .0045, HOLE, k=6)
    v = g.part("lever", (0, .098, back(.098)), dict(kind="slide", by=[0, -.044, back(.054) - back(.098)], back=.4))
    v.box(0, -.004, -.006, .0055, .008, .03, CHR, bev=.001)
    with v.at(0, 0, -.026):
        v.lathe(-.027, 0, 0, [(0, 0), (.008, .001), (.0115, .006), (.0105, .02), (.0095, .027), (.0105, .034), (.0115, .048), (.008, .053), (0, .054)], BAKE, n=12, axis="x")

    # two slices, a bolt burned into each
    for s, tm in ((1, .42), (-1, .55)):
        t = g.part("toast" + "lr"[s < 0], (s * .029, .096, Z0 + s * .004), dict(kind="slide", by=[0, .06 + .012 * s, 0], back=tm))
        t.prism(bread(1.08), .0145, CRUST, axis="x", bev=.003)
        t.prism(bread(1.08, .006), .0165, CRUMB, axis="x", bev=.0012)
        t.prism([(.013, .115), (-.012, .076), (-.001, .076), (-.013, .04), (.014, .083), (.003, .083)][::-1], .0172, CRUST, axis="x", bev=0)

    # the cord comes out behind, goes under the grip and ends in a plug that was pulled from its wall
    P = curve([(0, .012, -.055), (0, .006, -.085), (0, -.03, -.112), (0, -.085, -.106), (0, -.135, -.072), (0, -.155, -.02), (0, -.145, .03), (0, -.128, .058)], 7)
    b.lathe(0, .012, -.062, [(.0125, .014), (.0125, .004), (.0105, 0), (.0085, -.012), (.0062, -.013)][::-1], BAKE, n=10, axis="z")
    cloth_cord(b, P, k=5)
    ring(b, (0, -.14, -.025), (0, .1, 1), .0095, .003, CHR, n=12, k=5)
    b.rod((0, -.131, -.0245), (0, -.138, -.0245), .004, CHR, 6)
    p = g.part("plug", (0, -.128, .058), dict(kind="lag", axis="x", angle=.5))
    cloth_cord(p, curve([(0, 0, 0), (0, .006, .018), (0, .002, .034), (0, -.008, .044)], 3), phase=1)
    with aim(p, (0, -.006, .042), (0, -.03, .062)):
        p.lathe(0, 0, 0, [(.0065, 0), (.0085, .002), (.0085, .008), (.013, .014), (.0175, .022), (.0175, .034), (.0155, .037), (0, .037)], BAKE, n=14)
        mirror(lambda s: p.box(s * .0075, .036, 0, .0022, .021, .0075, BRASS, bev=.0006))


# ================================================================ Double Burner: a pair of swans that drink from one ball of gas
BRSS = M("dfab48", .26, .5, vary=.04, edge="fff0bd")
BRSS_D = M("a0742f", .38, .5, edge="eac271")
ENAM = M("f3f1ea", .2, 0, vary=.03, edge="ffffff")
COBALT = M("2f62b5", .26, .05, vary=.05, edge="93b8f0")
GAS = Mat("0a78ff", .5, glow=1., wear=0, dirt=0, vary=0)
GAS_L = Mat("a8e6ff", .5, glow=1., wear=0, dirt=0, vary=0)


@fused("burner+burner", muzzle=[[.062, .15, .47], [-.062, .15, .47]], L=dict(p=[0, -.03, .25]), mag=[.07, .07, .1], off=[.18, .02, .02], act=[.045, .0, .2],
       junk=[[0, .168, .1], [.05, .005, .06], [-.05, .02, .15]],
       flash=dict(kind="fan", col="#5aa8ff", size=.45),
       fx=[dict(kind="flame", at=[.062, .15, .47], when="fire", col="#6ab6ff", n=3), dict(kind="flame", at=[-.062, .15, .47], when="fire", col="#6ab6ff", n=3),
           dict(kind="glow", at=[0, .15, .47], when="always", col="#3f8dff", n=3)])
def double_burner(g):
    b = g.body
    O = Vector((0, .078, .088))
    # the ball: spun brass in two halves with a beaded seam
    b.lathe(*(O - Z * .083), [(.083 * sin(PI * i / 10), .083 - .083 * cos(PI * i / 10)) for i in range(11)], BRSS, n=24, axis="z")
    b.torus(*O, .083, .0042, BRSS_D, n=24, k=4, axis="z")

    # wings of white enamel, half open, that keep the heat off the hand
    def wing(s):
        rows, n = [], 14
        for i in range(n + 1):
            u = i / n
            e = 118 * u + 16 * u * u          # how far round toward the back, from the breast
            top = .36 + .42 * sin(PI * min(1, u * .8)) - .16 * u ** 3
            low = -.64 * sin(PI * min(.5, .12 + u * .9)) ** .8
            if u > .5:  # sweeps up to one long tip
                v = (u - .5) / .5
                low += (top - low) * v ** 1.25 * .985
            R = .0885 + .01 * u + .11 * max(0, u - .45) ** 1.5 * 2
            row = []
            for j in range(6):
                f = low + (top - low) * j / 5
                a = math.radians(e - 48)
                c = cos(f)
                row.append(Vector((s * R * c * cos(a), R * sin(f) + .034 * u ** 3, -R * c * sin(a))) + O)
            rows.append(row)
        vs, fs, m = [], [], 6
        for row in rows:
            vs += [tuple(p) for p in row]
        N = len(vs)
        for row in rows:
            for p in row:
                d = (p - O).normalized()
                vs.append(tuple(p - d * .0045))
        for i in range(n):
            for j in range(m - 1):
                q = [i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j]
                fs += [q, [k + N for k in q]]
        edge = [i * m for i in range(n + 1)] + [n * m + j for j in range(1, m)] + [i * m + m - 1 for i in range(n - 1, -1, -1)] + [j for j in range(m - 2, 0, -1)]
        for i in range(len(edge)):
            p, q = edge[i], edge[(i + 1) % len(edge)]
            fs.append([p, q, q + N, p + N])
        solid(b, vs, fs, ENAM, 50)
        # brass along the upper edge, and two feather lines
        strap(b, [rows[i][-1] + (rows[i][-1] - O).normalized() * -.002 for i in range(n + 1)], .0085, .0065, BRSS, side=X, k=5)
        for j, k in ((2, 5), (4, 3)):
            strap(b, [rows[i][j] + (rows[i][j] - O).normalized() * .002 for i in range(k, n - 1)], keys((0, .001), (.4, .0036), (1, .0012)), .0022, COBALT, side=Y, k=5)
        for i, j in ((2, 1), (2, 4)):
            q = rows[i][j]
            tack(b, q, (q - O).normalized(), .0062, BRSS, 8)
    mirror(wing)

    # two necks in enamel, each to its ring of gas
    HEAD = .148
    for s in (-1, 1):
        N = curve([(s * .034, .108, .142), (s * .047, .125, .188), (s * .059, .155, .212), (s * .067, .194, .208), (s * .069, .232, .218), (s * .068, .254, .253), (s * .065, .248, .297), (s * .063, .217, .328), (s * .062, .179, .346), (s * .062, .154, .369), (s * .062, HEAD, .402)], 3)
        strap(b, N, keys((0, .046), (.35, .034), (1, .026)), keys((0, .046), (.35, .034), (1, .026)), ENAM, k=10, sq=1)
        d = (Vector(N[1]) - Vector(N[0])).normalized()
        with aim(b, Vector(N[0]) - d * .012, Vector(N[0]) + d):
            b.lathe(0, 0, 0, [(.034, 0), (.034, .006), (.0275, .011), (.0275, .02), (.03, .023), (.024, .028)], BRSS, n=14)
        for i in (16,):  # a brass ring where the neck turns
            t = (Vector(N[i + 1]) - Vector(N[i - 1])).normalized()
            ring(b, N[i], t, .0165, .0036, BRSS, n=11, k=4)
        with b.at(s * .062, HEAD, 0):
            b.lathe(0, 0, .392, [(.0125, 0), (.0165, .003), (.0165, .01), (.0135, .014), (.022, .026), (.0465, .034), (.0505, .039), (.0505, .049), (.046, .053), (.03, .054), (.028, .049), (.017, .049)], BRSS, n=17, axis="z")
            b.lathe(0, 0, .441, [(.021, .003), (.0195, .011), (.012, .015), (0, .0165)], ENAM, n=12, axis="z")
            b.lathe(0, 0, .38, [(.0135, -.001), (.0155, .003), (.0145, .011)], INK, n=12, axis="z")

    # the feed pipe under it all, with a sleeve for the hand, that braces both heads
    P = curve([(0, -.004, .07), (0, -.022, .13), (0, -.031, .2), (0, -.03, .28), (0, -.008, .345), (0, .05, .385), (0, .105, .398)], 3)
    strap(b, P, keys((0, .034), (.3, .024), (1, .017)), keys((0, .034), (.3, .024), (1, .017)), BRSS, k=9, sq=1)
    strap(b, curve([(-.05, HEAD - .012, .398), (-.02, .112, .4), (0, .104, .4), (.02, .112, .4), (.05, HEAD - .012, .398)], 3), .014, .012, BRSS, side=Z, k=8)
    b.ball(0, .104, .4, .0125, BRSS, sub=1)
    with aim(b, (0, -.0268, .172), (0, -.0322, .29)):
        b.lathe(0, 0, 0, [(.012, 0), (.018, .002)] + [(q, .005 + .018 * i + o) for i in range(6) for q, o in ((.0205, .003), (.0205, .011), (.0178, .0145))] + [(.012, .116)], COBALT, n=11)

    # saddle and grip
    def saddle(t):
        strap(t, curve([(0, .012, -.012), (0, .008, .02), (0, -.003, .06), (0, -.012, .1)]), keys((0, .036), (1, .036)), keys((0, .05), (.5, .036), (1, .03)), BRSS)
        strap(t, [(0, .015, -.004), (0, -.02, -.003)], .036, .054, BRSS)
        strap(t, curve([(0, .02, -.01), (0, .045, -.006), (0, .07, .0)]), keys((0, .034), (1, .05)), .02, BRSS)
    cast(b, BRSS, saddle, voxel=.0038, tris=380)
    G = curve([(0, -.012, -.003), (0, -.05, -.004), (0, -.09, -.014), (0, -.12, -.026)], 4)
    strap(b, G, keys((0, .034), (.5, .037), (1, .033)), keys((0, .046), (.45, .047), (1, .042)), COBALT, k=9)
    strap(b, [(0, -.016, -.003), (0, -.023, -.003)], .039, .052, BRSS, k=12)
    strap(b, [(0, -.116, -.0245), (0, -.124, -.028), (0, -.131, -.0305), (0, -.137, -.033)], keys((0, .037), (.4, .041), (1, .018)), keys((0, .046), (.4, .049), (1, .02)), BRSS, k=12)
    mirror(lambda s: boss(b, s * .0172, -.066, -.008, [(.0125, 0), (.0115, .002), (0, .0026)], ENAM, s, n=14))
    trigger(b, z=.041, y=-.012, mat=ENAM, guard=None)
    bow(b, BRSS, (.09, -.012), .096, -.07, (.013, -.052))

    # gauge on the back of the ball
    with aim(b, O + Vector((0, .055, -.058)), O + Vector((0, .055 + .72, -.058 - .69))):
        b.lathe(0, 0, 0, [(.012, 0), (.012, .01), (.0245, .014), (.0265, .018), (.0265, .028), (.0215, .0275)], BRSS, n=16)
        b.cyl(0, .026, 0, .0218, .0012, ENAM, n=16)
        for i in range(7):
            a = math.radians(-120 + 40 * i)
            b.box(.0165 * sin(a), .0272, .0165 * cos(a), .0016, .0006, .005, INK if i < 5 else CLOTH, bev=0, ry=a)
    q = O + Vector((0, .055, -.058)) + Vector((0, .72, -.69)) * .0286
    nd = g.part("needle", q, dict(kind="swing", axis=[0, .72, -.69], angle=1.3, time=.5))
    with aim(nd, (0, 0, 0), (0, .72, -.69), roll=-.6):
        nd.prism([(-.0016, -.005), (.0016, -.005), (.0005, .0165), (-.0005, .0165)][::-1], .001, INK, axis="y", bev=0)
        nd.cyl(0, 0, 0, .003, .002, BRSS, n=8)

    # porcelain taps on the necks
    for s in (-1, 1):
        q = (s * .083, .152, .2085)
        b.rod((s * .056, .15, .2085), (s * .078, .152, .2085), .0075, BRSS, 10)
        t = g.part("tap" + "lr"[s < 0], q, dict(kind="swing", axis="x", angle=1.2 * s, time=.5))
        boss(t, -s * .006, 0, 0, [(.0095, 0), (.0095, .004), (.007, .006), (.007, .012), (.0085, .014), (.0085, .017), (0, .02)], BRSS, s, n=12)
        for i in range(4):
            a = i * PI / 2 + .5
            d = Vector((0, sin(a), cos(a)))
            with aim(t, Vector((s * .004, 0, 0)) + d * .005, Vector((s * .004, 0, 0)) + d):
                t.lathe(0, 0, 0, [(.0038, 0), (.0068, .013), (.006, .018), (0, .0205)], ENAM, n=6)

    # two flowers of blue flame
    for s in (-1, 1):
        f = g.part("fire" + "lr"[s < 0], (s * .062, HEAD, .444), dict(kind="beat", size=.14))
        for i in range(7):
            a = 2 * PI * i / 7 + .2
            r = Vector((cos(a), sin(a), 0))
            fire(f, r * .038, r * .85 + Z, .062, .0135, GAS, bend=r * -.02 + Z * .014, n=5, k=5)
            fire(f, r * .0365 + Z * .004, r * .45 + Z, .036, .0075, GAS_L, bend=r * -.004 + Z * .006, n=4, k=3)


# ================================================================ Torchbolt: a torch carried at the head of a procession, with a bow of flames
EBONY = M("2a2228", .34, 0, vary=.25, streak=.3, scale=9, edge="6b5a62")
GOLD = M("e2b24c", .3, .5, vary=.06, edge="fff0b8")
HAMM = M("dc8450", .32, .35, vary=.14, scale=26, edge="ffc79c")
HAMM_D = M("8e4326", .4, .45, vary=.12, scale=20, edge="d98a5c")
IRON = M("3b3d42", .55, .35, vary=.08, edge="8f969c")
LINEN = M("cbb78e", .9, 0, vary=.12, edge="efe0ba")
PITCH = M("18130f", .4, 0, vary=.03)
FEATH = M("b5341f", .8, 0, vary=.1)
FL_R = Mat("ff3a08", .5, glow=1., wear=0, dirt=0, vary=0)
FL_O = Mat("ff7a10", .5, glow=1., wear=0, dirt=0, vary=0)
FL_Y = Mat("ffd25a", .5, glow=1., wear=0, dirt=0, vary=0)


def leaf(m, P, w, mat, side, thick=.006, dents=0., rib=None, n=6, seed=0):
    """A flame beaten out of sheet: runs along P, w(t) wide along side, a little hollow, thin at the edges"""
    P = [Vector(p) for p in P]
    N = len(P)
    side = Vector(side)
    A, B = [], []
    for i, p in enumerate(P):
        t = (P[min(N - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        a = (side - t * side.dot(t)).normalized()
        c = t.cross(a)
        ww = w(i / (N - 1)) / 2
        for j in range(n + 1):
            u = -1 + 2 * j / n
            d = dents * sin(i * 2.3 + j * 3.7 + seed) * (1 - u * u) if 0 < i < N - 1 else 0
            h = thick * (1 - u * u) ** .5 * min(1, ww / .012) + .0006
            q = p + a * ww * u + c * (ww * .28 * u * u)
            A.append(tuple(q + c * (h * .5 + d)))
            B.append(tuple(q - c * (h * .5 - d)))
    K = n + 1
    L = len(A)
    fs = []
    for i in range(N - 1):
        for j in range(n):
            q = [i * K + j, i * K + j + 1, (i + 1) * K + j + 1, (i + 1) * K + j]
            fs += [q, [k + L for k in q]]
        fs += [[i * K, (i + 1) * K, (i + 1) * K + L, i * K + L], [i * K + n, (i + 1) * K + n, (i + 1) * K + n + L, i * K + n + L]]
    fs += [list(range(K)) + [k + L for k in range(K)][::-1], [(N - 1) * K + k for k in range(K)] + [(N - 1) * K + k + L for k in range(K)][::-1]]
    solid(m, A + B, fs, mat, 60)
    if rib:
        strap(m, [Vector(A[i * K + n // 2]) for i in range(0, N - 1)], lambda t: .005 * (1 - .7 * t), .003, rib, side=side, k=5)


@fused("burner+crossbow", muzzle=[0, .072, .62], L=dict(p=[0, -.03, .165]), sight=[0, .15, .0], butt=[0, -.005, -.335],
       act=[0, .072, .27], back=[0, .072, .07], mag=[.0, .085, .24], off=[.12, .14, -.02],
       junk=[[.027, .012, .02], [-.027, .012, .24], [.0, -.035, -.17]],
       flash=dict(kind="bloom", col="#ff8a30", size=.5),
       fx=[dict(kind="flame", at=[0, .08, .53], when="always", col="#ff8a2a", n=2), dict(kind="glow", at=[0, .08, .53], when="always", col="#ff7a22", n=4),
           dict(kind="ember", at=[0, .08, .53], when="fire", col="#ffb050", n=6), dict(kind="drip", at=[0, -.09, .33], when="fire", col="#2a1c12", n=2)])
def torchbolt(g):
    b = g.body
    # one piece of ebony from the butt to the breast
    def wood(t):
        strap(t, curve([(0, -.012, -.318), (0, .002, -.262), (0, .014, -.19), (0, .02, -.1), (0, .022, 0), (0, .022, .12), (0, .022, .26), (0, .024, .4)]), keys((0, .036), (.3, .028), (.5, .04), (.8, .042), (1, .036)), keys((0, .125), (.2, .07), (.35, .04), (.55, .052), (1, .044)), EBONY)
        strap(t, curve([(0, .052, -.285), (0, .064, -.31), (0, .072, -.335)]), .03, keys((0, .03), (1, .012)), EBONY)
        strap(t, curve([(0, -.07, -.285), (0, -.088, -.305), (0, -.098, -.33)]), .03, keys((0, .03), (1, .012)), EBONY)
        strap(t, curve([(0, .015, -.02), (0, -.04, -.022), (0, -.09, -.036), (0, -.128, -.044)]), keys((0, .034), (.5, .031), (1, .035)), keys((0, .066), (.4, .043), (.8, .038), (1, .044)), EBONY)
    cast(b, EBONY, wood, voxel=.0036, tris=950)
    # crescent of gold round the butt, gold lines let into the wood
    strap(b, curve([(0, .078, -.337), (0, .05, -.326), (0, .0, -.319), (0, -.055, -.3235), (0, -.104, -.332)], 4), keys((0, .014), (.2, .032), (.8, .032), (1, .014)), keys((0, .005), (.5, .009), (1, .005)), GOLD, k=8)
    for s in (-1, 1):
        for P in ([(-.285, .034), (-.24, .024), (-.18, .024), (-.1, .034), (-.03, .036), (.05, .037)], [(-.285, -.054), (-.25, -.03), (-.2, -.006), (-.12, .003), (-.045, .0)]):
            Q = [(z, y) for z, y in line(P, 2)]
            strap(b, [(s * (.0145 + .0065 * keys((0, 0), (.45, 0), (.75, 1), (1, 1))(i / (len(Q) - 1)) - .001 * (P[0][1] < 0)), y, z) for i, (z, y) in enumerate(Q)], .0028, .0026, GOLD, side=Y, k=4)
        # a small flame in gold leaf on the grip
        b.prism(line([(-.034, -.1), (-.047, -.088), (-.043, -.072), (-.031, -.052), (-.032, -.068), (-.025, -.078), (-.023, -.09), (-.034, -.1)], 3)[:-1], .001, GOLD, x=s * .0162, axis="x", bev=0)
    strap(b, [(0, -.121, -.0425), (0, -.131, -.045), (0, -.137, -.0465)], keys((0, .039), (1, .028)), keys((0, .049), (1, .036)), GOLD, k=12)
    trigger(b, z=.035, y=-.004, mat=GOLD, guard=None)
    bow(b, GOLD, (.08, .0), .086, -.062, (-.004, -.048))
    # rail of gold for the bolt
    mirror(lambda s: b.box(s * .009, .044, .185, .005, .012, .44, GOLD, bev=.0015))
    b.box(0, .043, .185, .013, .004, .43, INK, bev=0)
    b.box(0, .045, .036, .026, .024, .036, HAMM_D, bev=.004)
    mirror(lambda s: b.box(s * .0095, .066, .036, .006, .018, .03, HAMM_D, bev=.002))
    mirror(lambda s: boss(b, s * .0135, .057, .036, [(.007, 0), (.007, .003), (.004, .005), (0, .0055)], GOLD, s, n=10))
    # two thin leaves to look between
    mirror(lambda s: b.box(s * .008, .084, .03, .0028, .075, .005, GOLD, bev=.0008))
    b.box(0, .13, .03, .018, .004, .005, GOLD, bev=.001)

    # the breast: beaten copper that opens to both sides
    for s in (-1, 1):
        limb = curve([(s * .004, .03, .372), (s * .06, .031, .395), (s * .13, .036, .393), (s * .2, .044, .358), (s * .255, .052, .305), (s * .288, .058, .245)], 3)
        strap(b, limb, keys((0, .05), (.3, .034), (1, .012)), keys((0, .03), (.3, .02), (1, .01)), EBONY, side=Y, k=6)
        strap(b, [Vector(p) + Vector((0, .0, 0)) for p in limb[2:-1]], keys((0, .014), (1, .004)), keys((0, .032), (.3, .023), (1, .012)), GOLD, side=Y, k=5)
        tip = Vector(limb[-1])
        d = (tip - Vector(limb[-3])).normalized()
        strap(b, [tip - d * .014, tip, tip + d * .012], keys((0, .018), (1, .012)), keys((0, .015), (1, .009)), GOLD, side=Y, k=8)
        # tongues of flame along the limb, the longest near the fire
        for i, (k, L, a, w) in enumerate(((.1, .2, 12, .058), (.27, .205, 27, .062), (.45, .185, 43, .058), (.63, .155, 60, .05), (.8, .12, 78, .04))):
            r = Vector(limb[round(k * (len(limb) - 1))])
            a = math.radians(a)
            f, q = Vector((s * sin(a), 0, cos(a))), Vector((s * cos(a), 0, -sin(a)))
            up = .86 - .07 * i + .12 * (i % 2)
            sw = .034 if i % 2 else .028
            P = [r + f * (L * t - .004) + q * (sw * sin(2 * PI * (t * .8 + .02)) * (.55 + .5 * t)) + Y * (up * L * t * t + .006 - .02 * (i % 2) * (1 - t)) for t in [j / 8 for j in range(9)]]

            def wide(t, w=w):
                return w * (.36 + .64 * sin(min(1, t / .34) * PI / 2)) * (1 if t < .34 else max(0, 1 - ((t - .34) / .66) ** 1.35)) + .0015
            leaf(b, P, wide, HAMM, q, thick=.007, dents=.0012, n=4, seed=i * 1.7)
            C = [p + Vector((0, .0052, 0)) for p in P[1:7]]
            leaf(b, C, lambda t, w=w: w * .5 * (.5 + .5 * sin(min(1, t / .3) * PI / 2)) * (1 if t < .3 else max(0, 1 - ((t - .3) / .7) ** 1.2)) + .001, GOLD, q, thick=.004, n=2)
        # half the string turns about the tip
        o = tip + Vector((s * .002, .008, -.002))
        st = g.part("string" + "lr"[s < 0], o, dict(kind="swing", axis="y", angle=s * .42, time=.25))
        st.rod((0, 0, 0), Vector((s * .004, .072, .066)) - o, .0022, CORD, 5)
        st.rod((0, 0, 0), (Vector((s * .004, .072, .066)) - o) * .14, .0036, HAMM_D, 6)
        ring(st, (0, 0, 0), Vector((s * .004, .072, .066)) - o, .004, .002, GOLD, n=8, k=4)

    # an iron basket for the fire
    for i in range(6):
        a = 2 * PI * i / 6 + PI / 6
        R = [(.012, .392), (.03, .405), (.043, .44), (.045, .485), (.05, .525), (.063, .552)]
        strap(b, curve([(r * cos(a), .072 + r * sin(a), z) for r, z in R], 2), keys((0, .01), (1, .007)), .005, IRON, side=(-sin(a), cos(a), 0), k=4)
        q = Vector((.0645 * cos(a), .072 + .0645 * sin(a), .554))
        b.lathe(q.x, q.y, q.z - .003, [(.003, -.003), (.0068, .003), (.005, .009), (0, .0115)], GOLD, n=7, axis="z")
    for r, z in ((.044, .445), (.0475, .502)):
        b.torus(0, .072, z, r, .0036, IRON, n=16, k=4, axis="z")
    with b.at(0, .072, 0):
        rim(b, .011, .021, .38, .396, IRON, n=14)
    strap(b, curve([(0, .03, .375), (0, .038, .385), (0, .05, .39)], 3), .03, .02, IRON, k=8)

    # the bolt: an ash shaft with a head of pitch and linen that never goes out
    t = g.part("bolt", (0, .072, .066), dict(kind="slide", by=[0, 0, .1], back=.42))
    t.cyl(0, 0, 0, .0062, .4, M("d8b780", .6, 0, vary=.12), n=8, axis="z")
    t.cyl(0, 0, -.004, .0085, .014, GOLD, n=8, axis="z")
    fletch(t, .02, .07, .021, .005, FEATH, turn=.52)
    t.lathe(0, 0, .35, [(.0068, 0), (.016, .008), (.024, .024), (.028, .05), (.027, .08), (.018, .096), (0, .1)], LINEN, n=14, axis="z")
    helix(t, .024, .0035, .366, .432, 3.6, PITCH, per=9, n=3, rk=lambda u: .0205 + .0085 * sin(PI * min(1, .1 + u * .75)))
    # the fire itself, laid back by the wind it goes into
    f = g.part("fire", (0, .072, .5), dict(kind="beat", size=.12, also=dict(kind="slide", by=[0, 0, .1], back=.42)))
    for i in range(7):
        a = 2 * PI * i / 7
        r = Vector((cos(a), sin(a), 0))
        fire(f, r * .024 - Z * .035, Z + r * .28 + Y * .05, .135 + .03 * sin(i * 2.6), .018, FL_R, bend=r * -.022 + Y * .012, n=5, k=4)
    for i in range(5):
        a = 2 * PI * i / 5 + .6
        r = Vector((cos(a), sin(a), 0))
        fire(f, r * .014 + Z * .01, Z + r * .18, .115 + .02 * sin(i * 3.1), .0125, FL_O, bend=r * -.012 + Y * .01, n=5, k=4)
    fire(f, (0, 0, .02), Z, .125, .013, FL_Y, bend=Y * .008, n=6, k=5)

    # a pot of pitch swings below
    b.box(0, -.008, .33, .022, .014, .034, IRON, bev=.003)
    ring(b, (0, -.014, .33), X, .0085, .0026, IRON, n=12, k=5)
    p = g.part("pot", (0, -.021, .33), dict(kind="lag", axis="x", angle=.35))
    p.tube(curve([(-.034, -.046, 0), (-.03, -.022, 0), (-.012, -.004, 0), (0, -.001, 0), (.012, -.004, 0), (.03, -.022, 0), (.034, -.046, 0)], 2), .0025, IRON, n=4)
    p.lathe(0, -.098, 0, [(0, 0), (.018, .001), (.032, .012), (.038, .028), (.034, .043), (.0285, .05), (.034, .058), (.029, .061), (.027, .053)], IRON, n=14)
    p.cyl(0, -.0445, 0, .0275, .002, PITCH.but(rough=.75, color="0e0b09"), n=12)
    p.torus(0, -.069, 0, .0385, .0022, GOLD, n=14, k=4)
    for a, L in ((.9, .03), (1.5, .016), (4.2, .022)):
        q = Vector((.0345 * cos(a), 0, .0345 * sin(a)))
        p.tube([q * .8 + Y * -.036, q + Y * -.0365, q * 1.1 + Y * (-.045), q * 1.1 + Y * (-.045 - L)], .0042, PITCH, n=5, r2=.0052)
    mirror(lambda s: tack(p, (s * .034, -.0455, 0), (s, 0, 0), .006, GOLD, 7))


# ================================================================ Hot Rivets: a snail that carries its own forge
SKY = M("78b7dc", .3, .08, vary=.05, edge="d4eefb")
SKY_D = M("3f7ea8", .36, .1, edge="94c8e6")
SOOT = M("33343a", .46, .3, vary=.08, edge="7f858b")
SOOT_L = M("62666e", .42, .4, vary=.06, edge="a9afb5")
ASHW = M("c99b62", .55, 0, vary=.2, streak=.3, scale=8, edge="edc992")
COAL = M("1c1a1b", .85, 0, vary=.1)
WHITE_HOT = Mat("ffbe4a", .5, glow=1., wear=0, dirt=0, vary=0)


def hot_rivet(m, p, d, L, r, mat):
    with aim(m, p, Vector(p) + Vector(d)):
        m.lathe(0, 0, 0, [(0, 0), (r * .92, 0), (r, L), (r * 1.95, L), (r * 1.85, L + r * .75), (r * 1.1, L + r * 1.4), (0, L + r * 1.6)], mat, n=8)


@fused("burner+nailer", muzzle=[0, .062, .5], L=dict(p=[0, -.068, .188]), sight=[0, .196, -.03], mag=[.05, .14, .19], off=[.16, .14, .1],
       junk=[[.032, .03, .265], [-.032, .03, .1], [0, -.012, .27]],
       flash=dict(kind="spit", col="#ffb050", size=.36),
       fx=[dict(kind="ember", at=[0, .12, .19], when="fire", col="#ffb050", n=4), dict(kind="glow", at=[0, .125, .19], when="always", col="#ff6a1c", n=3),
           dict(kind="spark", at=[0, .062, .48], when="fire", col="#ffd070", n=5), dict(kind="smoke", at=[0, .14, .19], when="hot", col="#b9b2a8", n=2)])
def hot_rivets(g):
    b = g.body
    C = (.0, .104)                      # (z, y): the axle of the blower
    # the shell: the housing of a blower, wider with every turn, till its mouth runs into the neck
    n = 38

    def at(t):
        a = math.radians(-90 - 585 * (1 - t))
        r = .010 + .078 * t ** 1.3
        return Vector((0, C[1] + r * sin(a), C[0] + r * cos(a))), Vector((0, sin(a), cos(a))), .0125 + .0225 * t
    ts = [i / n for i in range(n + 1)]
    side_loft(b, [(at(t)[0].z, at(t)[0].y) for t in ts], oval(1, 1, 14, 2.2), SKY, size=lambda t: (at(t)[2] * 1.12, at(t)[2]), soft=60)
    # its two halves are bolted along a crest
    E = [at(t) for t in ts if .3 < t < .985]
    strap(b, [p + d * (s_ + .001) for p, d, s_ in E], .0075, .0085, SKY_D, k=6)
    for i in range(1, len(E) - 1, 3):
        p, d, s_ = E[i]
        mirror(lambda s: tack(b, p + d * (s_ + .0015) + X * s * .0035, (s, 0, 0), .0042, SOOT_L, 6))

    # a brass collar where shell and iron meet
    with b.at(0, at(1)[0].y, at(1)[0].z + .002, rx=-.1, s=(1.12, 1, 1)):
        b.lathe(0, 0, 0, [(.034, -.007), (.0385, -.006), (.0395, 0), (.0385, .006), (.03, .008)], BRASS, n=22, axis="z")

    # iron: a foot with a tail, a neck and a head
    def iron(t):
        strap(t, curve([(0, .034, -.092), (0, .014, -.062), (0, .004, -.02), (0, .006, .03), (0, .017, .09), (0, .03, .15), (0, .041, .21), (0, .052, .262), (0, .061, .305)]), keys((0, .012), (.25, .044), (.4, .062), (.75, .05), (1, .044)), keys((0, .01), (.25, .03), (.45, .046), (.75, .044), (1, .034)), SOOT)
        t.lathe(0, .034, .19, [(0, 0), (.026, 0), (.034, .012), (.05, .03), (.06, .046), (.06, .05), (0, .05)], SOOT, n=24)
        strap(t, [(0, .02, -.004), (0, -.022, -.004)], .038, .056, SOOT)
        t.cyl(0, .034, .305, .024, .05, SOOT, n=16)
        for s in (-1, 1):
            strap(t, curve([(s * .012, .07, .29), (s * .017, .09, .286), (s * .0185, .11, .281)]), keys((0, .016), (1, .009)), keys((0, .02), (1, .009)), SOOT)
    cast(b, SOOT, iron, voxel=.0036, tris=1700)
    # its horns are the sight: look between the two balls
    for s in (-1, 1):
        H = curve([(s * .0185, .105, .282), (s * .021, .14, .276), (s * .024, .17, .28), (s * .0255, .186, .288)], 3)
        b.tube(H, .0042, SOOT_L, n=6, r2=.003)
        b.ball(s * .0258, .1905, .2905, .0082, BRASS, sub=1)
    # rim of the pan, riveted
    with b.at(0, .08, .19):
        b.lathe(0, 0, 0, [(.0595, -.004), (.0645, -.001), (.0665, .007), (.0645, .0125), (.058, .0135), (.055, .008), (.055, .003)], SKY_D, n=26)
        for i in range(10):
            a = 2 * PI * i / 10 + .3
            tack(b, (.0655 * sin(a), .0055, .0655 * cos(a)), (sin(a), 0, cos(a)), .0046, BRASS, 6)
        b.cyl(0, .001, 0, .056, .002, HOT, n=20)
    # slits in the neck where the draft shows its glow
    for s in (-1, 1):
        for i in range(3):
            strap(b, [(s * .0272, .008 + .011 * i, .106 + .004 * i), (s * .0275, .0115 + .011 * i, .13 + .004 * i)], .0045, .003, HOT, side=Y, k=6)
        screw(b, (s * .0265, .034, .24), (s, 0, 0), .0062, BRASS)

    # blower: an inlet on the right, the axle box on both sides
    for s in (-1, 1):
        boss(b, s * .02, C[1], C[0], [(.033, 0), (.033, .015), (.0305, .019), (.026, .019), (.0245, .014)], SOOT_L, s, n=20)
        boss(b, s * .02, C[1], C[0], [(.026, .0142), (0, .0143)], HOLE if s < 0 else SOOT, s, n=16)
    mirror(lambda s: [tack(b, (s * .0385, C[1] + .0285 * sin(a), C[0] + .0285 * cos(a)), (s, 0, 0), .0032, BRASS, 5) for a in [i * PI / 3 for i in range(6)]])
    w = g.part("blower", (0, C[1], C[0]), dict(kind="spin", axis="-x", idle=.12, fire=2.4))
    w.cyl(-.04, 0, 0, .0065, .096, STEEL, n=8, axis="x")
    for i in range(6):  # vanes seen through the inlet
        with w.at(-.037, 0, 0, rx=i * PI / 3):
            w.box(0, .006, 0, .004, .0175, .008, BRASS, bev=0, ry=.6)
    # crank with a handle of ash
    boss(w, .046, 0, 0, [(.013, 0), (.013, .008), (.0095, .011), (0, .012)], BRASS, 1, n=12)
    strap(w, curve([(.051, .004, .002), (.053, .02, .012), (.056, .032, .032), (.056, .034, .054)], 3), keys((0, .015), (1, .011)), .006, STEEL_D, side=(0, 1, -.6), k=6)
    with w.at(.057, .034, .054):
        w.lathe(0, 0, 0, [(.0045, 0), (.0085, .003), (.0105, .014), (.0095, .026), (.0065, .032), (.0085, .037), (.006, .043), (0, .0445)], ASHW, n=10, axis="x")

    # ash grips shaped by the hands that used them
    G = curve([(0, -.014, -.004), (0, -.05, -.006), (0, -.09, -.015), (0, -.13, -.028)], 4)
    strap(b, G, keys((0, .034), (.45, .039), (.8, .033), (1, .041)), keys((0, .048), (.45, .05), (.8, .041), (1, .05)), ASHW, k=12)
    strap(b, [(0, -.127, -.0272), (0, -.135, -.03), (0, -.141, -.032)], keys((0, .044), (1, .034)), keys((0, .053), (1, .042)), SOOT_L, k=12)
    strap(b, [(0, -.018, -.0045), (0, -.027, -.005)], .041, .055, SOOT_L, k=12)
    for y, z in ((-.045, -.006), (-.108, -.021)):
        mirror(lambda s: tack(b, (s * (.0192 if y > -.08 else .0168), y, z), (s, 0, 0), .0058, BRASS, 9))
    trigger(b, z=.043, y=-.01, mat=STEEL, guard=None)
    bow(b, SOOT_L, (.092, .0), .098, -.064, (.012, -.05))
    with aim(b, (0, .026, .19), (0, -.14, .186)):
        b.lathe(0, 0, 0, [(.014, -.008), (.0165, .02), (.0195, .028), (.0195, .046), (.0175, .049)], SOOT_L, n=14)
        b.lathe(0, 0, 0, [(.0155, .046), (.0185, .06), (.0205, .085), (.0185, .112), (.0155, .13), (.018, .146), (.0195, .154)], ASHW, n=14)
        b.lathe(0, 0, 0, [(.0195, .153), (.021, .156), (.0205, .166), (.014, .1715), (0, .173)], SOOT_L, n=14)
        for h in (.0935, .099):
            b.lathe(0, 0, 0, [(.0203, h - .0014), (.0212, h), (.0203, h + .0014)], SOOT, n=14)

    # the pan turns a rivet further with every shot
    p = g.part("pan", (0, .082, .19), dict(kind="step", axis="y", angle=PI / 4, time=.14))
    rng = p.rng
    p.lathe(0, 0, 0, [(.053, .001), (.05, .006), (.03, .009), (0, .01)], EMBER, n=16)
    for i in range(17):  # coals, some black and some alight
        r = .0 if i == 0 else (.021 if i < 7 else .044)
        a = i * 1.047 if i < 7 else i * .628 + .3
        p.ball(r * sin(a), .0085 + (.006 if i < 7 else 0), r * cos(a), .0098 + .003 * rng.random(), (COAL, COAL, HOT, COAL, EMBER)[i % 5], sub=0, s=(1, .8, 1.15), bump=.3, soft=20)
    for i in range(8):
        a = 2 * PI * i / 8
        d = Vector((sin(a), .55, cos(a)))
        hot_rivet(p, d * .026 + Y * .003, d, .02, .0052, HOT if i % 2 else WHITE_HOT)

    # tongs: two jaws on one bolt, and the rivet they hold out
    b.cyl(0, .046, .3, .0125, .034, SOOT_L, n=12, bev=.002)
    b.cyl(0, .0795, .3, .0085, .005, BRASS, n=6, bev=.001)
    for s in (-1, 1):
        j = g.part("jaw" + "lr"[s < 0], (0, .062 + s * .0045, .3), dict(kind="swing", axis="y", angle=s * .2, time=.2))
        strap(j, curve([(s * -.004, 0, -.004), (s * .016, 0, .022), (s * .033, -s * .003, .062), (s * .035, -s * .0045, .105), (s * .021, -s * .0045, .148), (s * .0125, -s * .0045, .17), (s * .0118, -s * .0045, .194)], 3), keys((0, .017), (.3, .015), (.75, .012), (1, .021)), keys((0, .012), (.4, .009), (1, .0065)), SOOT_L, side=Y, k=8)
        j.cyl(0, -.0042, 0, .0165, .0084, SOOT_L, n=14, bev=.0015)
    r = g.part("rivet", (0, .062, .452), dict(kind="slide", by=[0, 0, -.05], back=.22))
    hot_rivet(r, (0, 0, 0), Z, .046, .0085, HOT)
    r.lathe(0, 0, -.001, [(0, 0), (.0089, .0), (.0092, .034), (.008, .036)], WHITE_HOT, n=8, axis="z")
