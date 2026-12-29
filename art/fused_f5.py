"""Five guns from a seamstress's street: pinking shears, a stuffed elephant that comes undone, a fitting booth, a pedal harp with two needles and a petticoat whose hem is loose."""
from fuse_lib import *

GOLD = M("e6b04a", .3, .55, edge="fff0b8")
IVORY = M("f3ead4", .36, 0, edge="ffffff", vary=.04)
SILVER = M("c3ccd2", .28, .55, edge="ffffff")
ROSE = M("e8508c", .24, .05, edge="ffb6d2", vary=.03)
ROSE_D = M("b52d66", .3, .05, edge="ff9cc4", vary=.03)


def grid(m, rows, mat, soft=60, wrap=False, double=False):
    """A sheet through rows of points. mat may be mat(i, j): the surface of each field"""
    k, f = len(rows[0]), {}
    vs = [tuple(p) for r in rows for p in r]
    for i in range(len(rows) - 1):
        for j in range(k if wrap else k - 1):
            q = (j + 1) % k
            f.setdefault(id(mat(i, j)) if callable(mat) else 0, (mat(i, j) if callable(mat) else mat, []))[1].append((i * k + j, i * k + q, i * k + k + q, i * k + k + j))
    for mt, fs in f.values():
        used = sorted({v for q in fs for v in q})
        no = {v: n for n, v in enumerate(used)}
        m.faces([vs[v] for v in used], [tuple(no[v] for v in q) for q in fs], mt, soft=soft, double=double)


def skin(m, rows, mat, soft=50):
    """Closed rings joined into one solid"""
    k, n = len(rows[0]), len(rows)
    fs = [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(n - 1) for j in range(k)]
    solid(m, [tuple(p) for r in rows for p in r], fs + [tuple(range(k)), tuple(range((n - 1) * k, n * k))], mat, soft)


def tack(m, z=.045, y=-.02, mat=GOLD, L=.036):
    """A slim curved trigger"""
    side_loft(m, line([(z + .001, y + .006), (z - .003, y - L * .3), (z - .002, y - L * .7), (z + .007, y - L)], 2), oval(.0048, .004, 6), mat)


def bezel(m, p, out, prof, mat, n=16):
    """Something round standing on p, facing out: prof = [(radius, how far out)...]"""
    p = Vector(p)
    with aim(m, p, p + Vector(out)):
        m.lathe(0, 0, 0, prof, mat, n=n)


# ================================================================ Pinking Shears: the blades are toothed, the screw they turn on is a saw, one finger loop is the grip
LEAN = -.5
PIV = (.17, .055)
OPEN = .2
LEAF = M("3f9a5c", .75, 0, edge="86d09c", vary=.08)
LEAF_D = M("1d4f45", .75, 0, vary=.06)
CLOTH = M("f4ecd6", .8, 0, vary=.04)
BLADE = M("c3d0d8", .26, .45, edge="ffffff", vary=.04)
BLADE_D = M("6f8290", .32, .5, edge="dfeaf0")


def tartan(i, j):
    a, b = i % 6 in (2, 3), j in (1, 2, 5)
    return LEAF_D if a and b else LEAF if a or b else ROSE_D if i % 6 == 5 else CLOTH


def pinked(m, path, side, w, mat, cols=7, tooth=.007):
    """A strip of cloth along a path, both its long edges and its end cut in zigzags. side(t): which way its width runs"""
    N, rows = len(path), []
    for i, p in enumerate(path):
        t = i / (N - 1)
        s, p = Vector(side(t)).normalized(), Vector(p)
        d = (Vector(path[min(N - 1, i + 1)]) - Vector(path[max(0, i - 1)])).normalized()
        e = tooth * (1 if i % 2 else 0)
        rows.append([p + s * ((j / cols - .5) * w + (e if j == cols else -e if j == 0 else 0)) + d * ((tooth * 1.6 if j % 2 else -tooth * .4) if i == N - 1 else 0) for j in range(cols + 1)])
    grid(m, rows, mat, soft=70, double=True)


def leaf_blade(m, s, x, up, L=.45, teeth=10):
    """One blade of the shears from the pivot at 0,0. s: 1 the back is above, -1 below. up: its angle"""
    c, n = cos(up), sin(up)
    at = lambda u, v: (u * c - s * v * n, u * n + s * v * c)
    back = line([(-.035, .03), (.02, .047), (.1, .06), (.2, .058), (.32, .042), (.41, .02), (L, .0)], 3)
    edge = []
    p = (L - .06) / teeth
    for k in range(teeth):
        u = L - .012 - k * p
        edge += [(u - p * .5, -.014), (u - p, .009)]
    m.prism([at(*q) for q in back + edge + [(.02, -.022), (-.035, -.022)]], .0085, BLADE, x=x, axis="x", bev=.0025)
    o = 1 if x > 0 else -1
    # the thick back, ground hollow toward the teeth, with a gilt line let into it
    rib = line([(.0, .040), (.05, .05), (.12, .0565), (.2, .0545), (.3, .042), (.39, .0235)], 3)
    low = line([(.39, .0195), (.3, .027), (.2, .0335), (.12, .035), (.05, .029), (.0, .02)], 3)
    m.prism([at(*q) for q in rib + low], .008, BLADE_D, x=x + o * .005, axis="x", bev=.002)
    g = line([(.075, .0445), (.12, .0465), (.2, .0445), (.3, .035), (.365, .025)], 2)
    m.tube([(x + o * .0092, v, u) for u, v in [at(*q) for q in g]], .0016, GOLD, n=4)
    # a hair line drawn along the face that shows between the jaws
    for v in (.018, .046):
        e = line([(.07, v), (.16, v + .002), (.27, v - .001 - v * .12), (.36, .006 + v * .3)], 2)
        m.tube([(x - o * .00415, q, u) for u, q in [at(*q) for q in e]], .0009, BLADE_D, n=3)


def bow_ring(t, c, a, b, r, n=26, tilt=0., mat=ROSE, x=0.):
    """A finger loop: thick where the hand presses, slim elsewhere. c = (z, y)"""
    P = []
    for i in range(n):
        g = 2 * PI * i / n
        u, v = a * cos(g), b * sin(g)
        P.append((x, c[1] + u * sin(tilt) + v * cos(tilt), c[0] + u * cos(tilt) - v * sin(tilt)))
    for i in range(n):
        g = 2 * PI * i / n
        t.rod(P[i], P[(i + 1) % n], r(g), mat, 12, r2=r(g + 2 * PI / n))
        t.ball(*P[i], r(g), mat, sub=2)


def thread_spool(m, r, h, wood, thread, n=16, turns=7):
    """A spool standing on 0,0,0"""
    f = h * .13
    m.lathe(0, 0, 0, [(0, 0), (r * .8, 0), (r, f * .3), (r, f * .7), (r * .7, f)], wood, n=n, soft=35)
    m.lathe(0, 0, 0, [(r * .7, h - f), (r, h - f * .7), (r, h - f * .3), (r * .8, h), (0, h)], wood, n=n, soft=35)
    p, q = [], (h - 2 * f) / turns
    for i in range(turns):
        y = f + i * q
        p += [(r * .72, y), (r * .84, y + q * .5)]
    m.lathe(0, 0, 0, p + [(r * .72, h - f)], thread, n=n, soft=60)


@fused("sawcaster+treadle", muzzle=[-.01, .06, .6], L=dict(p=[0, -.068, .175], n=[-.98, .06, -.1], d=[-.12, .05, 1]), mag=[.05, -.02, .33], off=[.14, -.08, .02], act=[.06, .1, .16],
       junk=[[-.03, .035, .06], [-.045, .12, .08], [.0, .1, .27]], flash=dict(kind="fan", col="#ffe0ee", size=.5), line="#8fe0a4",
       fx=[dict(kind="spark", at=[-.01, .06, .36], when="fire", col="#ffffff", n=6), dict(kind="glow", at=[-.01, .06, .52], when="fire", col="#ffb0d0", n=2)])
def pinking_shears(g):
    b = g.body
    ax = [round(cos(LEAN), 4), round(sin(LEAN), 4), 0]
    with b.at(0, PIV[1], PIV[0], rz=LEAN):
        leaf_blade(b, 1, -.0055, OPEN)
        b.cyl(.0095, 0, 0, .021, .016, GOLD, n=16, axis="x", bev=.003)
        b.cyl(.0255, 0, 0, .011, .006, BLADE_D, n=6, axis="x", bev=.001)

    # the lower bow stands upright: its back limb is the grip, its front limb guards the trigger
    def low(t):
        bow_ring(t, (.048, -.074), .05, .074, lambda q: .0088 + .0105 * max(0, -cos(q)) ** .7, tilt=-.06)
        loft(t, [(0, -.03, .012, .013, .018), (-.003, -.002, .035, .0145, .022), (-.012, .024, .08, .0145, .024), (-.013, .045, .125, .011, .028), (-.0085, PIV[1] + .004, PIV[0] - .005, .0075, .033)], ROSE, n=14)
        t.ball(.001, -.146, .012, .02, ROSE, s=(.95, .7, 1.15))
    cast(b, ROSE, low, voxel=.0038, smooth=5, tris=1500)
    tack(b, .04, -.024, GOLD, .038)
    for k in range(3):  # gilt bands set in the lacquer of the grip
        with aim(b, (0, -.058 - k * .02, -.001 + k * .0012), (0, -.158 - k * .02, .005)):
            b.torus(0, 0, 0, .0196 - .0004 * k, .0017, GOLD, n=16, k=4)
    # a spool of thread under the screw: the left hand holds it
    b.cyl(0, .008, .175, .012, .03, GOLD, n=12, bev=.003)
    with b.at(0, -.127, .175):
        thread_spool(b, .031, .138, IVORY, LEAF, n=16, turns=8)
    b.lathe(0, -.142, .175, [(0, 0), (.009, .001), (.012, .007), (.008, .013), (.02, .0155)], GOLD, n=12)

    top = g.part("blade", (0, PIV[1], PIV[0]), dict(kind="swing", axis=[-v for v in ax], angle=OPEN * 2 - .02, time=.24))
    with top.at(0, 0, 0, rz=LEAN):
        leaf_blade(top, -1, .0055, -OPEN)

        def up(t):
            bow_ring(t, (-.232, .158), .064, .052, lambda q: .0118 + .0042 * cos(q - .5), tilt=-.75)
            loft(t, [(.0085, .0, .01, .0075, .033), (.013, .025, -.045, .0115, .024), (.011, .055, -.095, .0135, .0185), (.004, .086, -.145, .0145, .018), (0, .112, -.182, .0135, .016)], ROSE, n=14)
        cast(top, ROSE, up, voxel=.0038, smooth=5, tris=1500)
        for z, y, d in ((-.047, .024, (0, .5, -1)), (-.17, .1035, (0, .62, -.9))):
            ring(top, (.0125 if z > -.1 else .002, y, z), d, .0185 if z > -.1 else .0168, .003, GOLD, n=16, k=5)
        # a little gilt star let into the shank
        for k in range(8):
            a = k * PI / 4
            top.rod((-.0032, .038, -.072), (-.0032, .038 + sin(a) * (.013 if k % 2 == 0 else .008), -.072 + cos(a) * (.013 if k % 2 == 0 else .008)), .0022, GOLD, 4, r2=.0004)

    # the screw head is a small saw with a painted plate
    w = g.part("wheel", (-ax[0] * .0225, PIV[1] - ax[1] * .0225, PIV[0]), dict(kind="spin", axis=ax, idle=.12, fire=3))
    with w.at(0, 0, 0, rz=LEAN):
        n, o = 16, []
        for i in range(n):
            a = 2 * PI * i / n
            o += [(.058 * cos(a), .058 * sin(a)), (.046 * cos(a + .1), .046 * sin(a + .1)), (.047 * cos(a + .28), .047 * sin(a + .28))]
        w.prism(o, .007, GOLD, axis="x", bev=.0014)
        boss(w, -.003, 0, 0, [(.037, 0), (.037, .004), (.034, .006), (.031, .0045), (.013, .0045)], LEAF_D, s=-1, n=20)
        boss(w, -.003, 0, 0, [(.0385, 0), (.0385, .005), (.0355, .0068), (.0335, .005)], GOLD, s=-1, n=20)
        boss(w, -.006, 0, 0, [(.014, 0), (.014, .006), (.011, .009), (0, .0095)], GOLD, s=-1, n=14)
        for k in range(8):  # petals
            a = k * PI / 4
            w.ball(-.0078, .0225 * cos(a), .0225 * sin(a), .0062, CLOTH if k % 2 else ROSE, sub=1, s=(.4, 1, 1))
        w.box(-.0145, -.0013, 0, .003, .0026, .021, INK, bev=0)

    # what is being cut: it lies in the jaws and streams down the side
    c = g.part("cloth", (.0, .07, .345), dict(kind="lag", axis="z", angle=.3))
    P = curve([(.064, -.018, .004), (.03, -.006, .002), (-.012, .002, 0), (-.05, -.02, -.004), (-.062, -.068, -.012), (-.044, -.118, -.026), (-.048, -.166, -.046), (-.074, -.208, -.07), (-.07, -.248, -.094)], 3)
    pinked(c, P, lambda t: (.0, .25 * sin(t * 6), 1), .078, tartan, cols=7)
    shears_machine(g)


def flat_shears(m, L, H, mats, lean, n=5, w=.05, x=.012, ring=.062):
    """A small pair of pinking shears that stands on its points at the height 0, its screw at the height H"""
    for s in (-1, 1):
        with m.at(0, H, s * x, rz=s * lean):
            o = [(-.0, .05), (-w * .5, .02), (-w * .62, -L * .3), (-w * .4, -L * .75), (.0, -L)]
            for k in range(n):
                y = -L * (1 - .1) + k * (L * .8) / n
                o += [(w * .52, y + .012), (w * .2, y + L * .8 / n)]
            o = [(-s * a, b) for a, b in o]
            m.prism(o if s < 0 else o[::-1], .016, mats[0], bev=0)
            m.tube(curve([(0, .03, 0), (s * .012, .085, 0), (s * .004, .14, 0)], 1), .019, mats[1], n=5, r2=.015)
            m.torus(-s * .012, .14 + ring, 0, ring, .0165, mats[1], n=10, k=4, axis="z")
    m.cyl(0, H, -x - .02, .03, x * 2 + .04, GOLD, n=8, axis="z")


def shears_machine(g):
    t = g.loose("x_treadle")
    for z in (-.3, .3):
        with t.at(0, 0, z):
            flat_shears(t, .455, .44, (BLADE, ROSE), .52)
    t.cyl(0, .44, -.3, .014, .6, GOLD, n=6, axis="z")
    # a round-ended board on the loops, a plaid runner over it
    o = [(.17 * copysign_pow(cos(a)), .42 * copysign_pow(sin(a))) for a in [2 * PI * k / 16 for k in range(12)]]
    t.prism(o[::-1], .035, ROSE_D, y=.665, axis="y", bev=0)
    t.prism([(a * .9, b * .93) for a, b in o][::-1], .012, GOLD, y=.698, axis="y", bev=0)
    rows = [[((j / 6 - .5) * .39, .716 if 0 < j < 6 else .60 + (.02 if i % 2 else 0), (i / 6 - .5) * .36) for j in range(7)] for i in range(7)]
    grid(t, rows, lambda i, j: tartan(i, j + 1), double=True)

    h = g.loose("x_tread_head")
    h.box(0, 0, -.01, .17, .03, .5, ROSE_D, bev=.01)
    h.box(0, .03, -.01, .13, .012, .45, GOLD, bev=.004)
    with h.at(0, .02, -.17):
        thread_spool(h, .075, .2, IVORY, LEAF, n=9, turns=3)
    # little shears that point ahead and carry the needle between their blades
    with h.at(0, .285, -.13, rx=-PI / 2, rz=0):
        with h.at(0, -.0, 0, ry=PI / 2):
            flat_shears(h, .40, 0, (BLADE, ROSE), .2, n=5, w=.075, x=.012, ring=.055)
    h.rod((0, .04, .03), (0, .27, .03), .016, GOLD, 8)
    w = g.loose("x_tread_wheel")
    o = []
    for i in range(12):
        a = 2 * PI * i / 12
        o += [(.125 * cos(a), .125 * sin(a)), (.098 * cos(a + .14), .098 * sin(a + .14))]
    w.prism(o, .018, GOLD, axis="z", bev=.004)
    w.lathe(0, 0, .012, [(.03, -.05), (.03, -.03), (.078, -.028), (.082, -.02), (.082, 0)], LEAF_D, n=14, axis="z")
    for k in range(6):
        a = k * PI / 3
        w.ball(.052 * cos(a), .052 * sin(a), -.018, .016, CLOTH if k % 2 else ROSE, sub=1, s=(1, 1, .5))
    big_needle(g, LEAF)


def copysign_pow(v, p=.75):
    return math.copysign(abs(v) ** p, v)


def big_needle(g, thread, bar=None):
    n = g.loose("x_tread_needle")
    n.cyl(0, -.03, 0, .017, .11, bar or GOLD, n=8, bev=.004)
    n.torus(0, -.018, 0, .019, .007, thread, n=10, k=5)
    n.lathe(0, -.15, 0, [(0, 0), (.006, .03), (.009, .07), (.009, .125)], NICKEL, n=8)
    return n


# ================================================================ Popped Seams: a stuffed elephant with a trunk for a barrel. It is held by its legs, laced up its back, and does not hold
CORAL = M("f0705a", .78, 0, edge="ffb09a", vary=.05)
MINT = M("8fd8bc", .78, 0, edge="d2f6e6", vary=.05)
MUST = M("e8ae38", .78, 0, edge="ffdc8c", vary=.05)
FELT = M("fbf0da", .85, 0, vary=.04)
FLUFF = M("fffaf0", .95, 0, edge="ffffff", vary=.03)
NAVY = M("27406e", .45, 0, edge="7f9fd6", vary=.04)
PIPE = M("2f8f86", .7, 0, edge="8fe0d2", vary=.04)
KINDS = [[CORAL, CORAL], [MINT, FELT], [MUST, MUST], [CORAL, FELT], [MINT, MINT], [MUST, CORAL]]


def button(m, r, mat, thread, n=18, holes=4, h=.009, deep=True):
    """A sewn button lying on 0,0,0, looking up"""
    m.lathe(0, 0, 0, [(r * .8, -h * .3), (r, h * .1), (r, h * .8), (r * .88, h), (r * .72, h * .5), (0, h * .4)], mat, n=n, soft=45)
    for k in range(holes):
        a = PI / 4 + k * 2 * PI / holes
        m.cyl(r * .27 * cos(a), h * .4, r * .27 * sin(a), r * .13, .0008, HOLE, n=5)
    if thread:
        for s in ((-1, 1) if holes == 4 else (1,)):
            m.rod((-.27 * r * .7 * s, h * .62, -.27 * r * .7), (.27 * r * .7 * s, h * .62, .27 * r * .7), r * .06, thread, 4)


BZ0, BZ1, BR, BY = -.1, .25, .11, .126
NU, NV = 20, 24


def belly(u, a, k=1.):
    """The skin of the body. u: 0 the rump, 1 the neck. a: round it, 0 is up"""
    z = BZ0 + (BZ1 - BZ0) * u
    e = max(0., 1 - abs(2 * u - 1) ** 2.5) ** .5
    puff = 1 + .035 * abs(sin(PI * u * 4)) ** .6 * min(1, e * 2) + .025 * abs(sin(a * 3)) ** .6 * min(1, e * 2)
    r = BR * e * puff * k * (1 + .06 * sin(PI * u))
    return Vector((r * sin(a) * .98, BY + r * cos(a) * (1.04 if cos(a) > 0 else .94), z))


def gape(u):
    """How far the back seam stands open, as an angle"""
    t = (u - .16) / .66
    return .62 * sin(PI * t) ** .7 if 0 < t < 1 else 0.


@fused("thumper+treadle", s=1.14, muzzle=[0, .12, .6], L=dict(p=[0, -.062, .185], n=[-.98, .06, -.1], d=[-.12, .05, 1]), mag=[.05, .27, .05], off=[.12, .14, .0], act=[.04, .13, -.13],
       junk=[[-.06, .22, -.09], [.0, .245, .25], [.085, .15, -.06]], flash=dict(kind="bloom", col="#fff2d8", size=.55), line="#ff9a80",
       fx=[dict(kind="smoke", at=[0, .27, .05], when="fire", col="#fffaf0", n=6), dict(kind="ember", at=[0, .28, .05], when="fire", col="#ffd070", n=3)])
def popped_seams(g):
    b = g.body
    us = [i / NU for i in range(NU + 1)]
    us[0], us[-1] = .004, .996
    rows = [[belly(u, gape(u) + (2 * PI - 2 * gape(u)) * j / NV) for j in range(NV + 1)] for u in us]

    def patch(i, j):
        p, q = i // 5, j // 4
        k = KINDS[(0, 2, 1, 5, 4, 3, 3, 1, 0, 2, 5, 4, 2, 4, 3, 0, 1, 5, 0, 5, 2, 4, 0, 1)[p * 6 + q]]
        return k[(i + j) % 2 if k is KINDS[3] else j % 2]
    grid(b, [r[::-1] for r in rows], patch, soft=60)
    # the lining that shows inside the open seam
    grid(b, [[belly(u, gape(u) * (1 - 2 * j / 4), .93) for j in range(5)] for u in us[3:17]], PIPE)
    # piping over the seams between the patches
    for u in (.25, .5, .75):
        b.tube([belly(u, gape(u) + (2 * PI - 2 * gape(u)) * j / 20, 1.0) for j in range(21)], .003, PIPE, n=3)
    # large white stitches along two of the other seams
    for j in (8, 16):
        for k in range(17):
            u = .1 + k * .8 / 16.5
            a = [gape(v) + (2 * PI - 2 * gape(v)) * j / 24 for v in (u, u + .026)]
            b.rod(belly(u, a[0], 1.008), belly(u + .026, a[1], 1.008), .0021, FLUFF, 3)
    lips = [[belly(u, s * gape(u), 1.01) for u in us[2:18]] for s in (-1, 1)]
    for p in lips:
        b.tube(p, .0062, MUST, n=5)
    # lacing: eyelets in the lips, a cord that has let go in the middle
    E = {}
    for s in (-1, 1):
        for k, u in enumerate((.24, .34, .66, .75)):
            p, q = belly(u, s * (gape(u) + .12), 1.015), belly(u, s * (gape(u) + .12), 1.3)
            ring(b, p, q - p, .0088, .003, GOLD, n=7, k=3)
            E[s, k] = p + (q - p).normalized() * .004
    for i, j in ((0, 1), (2, 3)):
        for s in (-1, 1):
            m0 = (E[s, i] + E[-s, j]) / 2 + Vector((0, .012 + .004 * s, 0))
            b.tube(curve([E[s, i], m0, E[-s, j]], 4), .0034, NAVY, n=5)
    for s, k, d in ((1, 1, 1), (-1, 2, -1)):
        p = E[s, k]
        b.tube(curve([p, p + Vector((s * .03, .03, d * .015)), p + Vector((s * .055, .012, d * .03)), p + Vector((s * .062, -.028, d * .022))], 4), .0034, NAVY, n=5)
        b.cyl(*(p + Vector((s * .062, -.046, d * .022))), .0045, .02, GOLD, n=6)

    # head and trunk in one skin: the trunk is ringed like a bellows
    H = [(.205, .15, .05), (.215, .158, .074), (.24, .168, .087), (.27, .172, .088), (.3, .166, .078), (.325, .154, .062), (.35, .138, .05), (.385, .12, .043), (.42, .108, .039), (.46, .102, .037), (.5, .104, .0365), (.535, .112, .037), (.556, .118, .0385)]
    c = [Vector((q[0] + .012, q[1], q[2])) for q in curve(H, 3)]
    N = len(c)
    R = []
    for i, q in enumerate(c):
        a, d = c[max(0, i - 1)], c[min(N - 1, i + 1)]
        t = Vector((0, d.y - a.y, d.x - a.x)).normalized()
        up = Vector((0, t.z, -t.y))
        r = q.z * (1 + (.07 * abs(sin(PI * (i - 15) / 3)) ** .7 if i >= 15 else 0))
        R.append([Vector((0, q.y, q.x)) + X * r * sin(2 * PI * k / 16) * (1.0 if i > 17 else .96) + up * r * cos(2 * PI * k / 16) for k in range(16)])
    grid(b, [r[::-1] for r in R], lambda i, j: CORAL if i < 15 else [MUST, CORAL, MINT, CORAL][(i - 15) // 3 % 4], wrap=True, soft=60)
    # a thimble for a muzzle
    with aim(b, (0, .1165, .562), (0, .1235, .602)):
        b.lathe(0, 0, 0, [(.034, 0), (.044, .001), (.044, .006), (.041, .009), (.0425, .026), (.047, .03), (.0485, .034), (.047, .038), (.04, .039), (.036, .03), (.034, -.03), (0, -.03)], GOLD, n=16, soft=40)
        for k in range(8):
            a = k * PI / 4
            b.ball(.0418 * cos(a), .0175, .0418 * sin(a), .0036, BRASS_D, sub=0)
        b.cyl(0, -.028, 0, .033, .001, HOLE, n=16)

    def eye(s):
        with aim(b, (s * .067, .19, .312), (s * .125, .2, .347)):
            b.cyl(0, 0, 0, .021, .004, FELT, n=14)
            with b.at(0, .004, 0):
                button(b, .0145, NAVY, FELT, n=11, h=.007)
    mirror(eye)
    b.tube(curve([(-.06, .118, .337), (-.035, .098, .357), (0, .092, .364), (.035, .098, .357), (.06, .118, .337)], 3), .0028, NAVY, n=4)

    # legs: the right hand holds the hind one, the left hand the fore one
    def leg(z, lean, top, r):
        L = .155
        with b.at(0, 0, z, rx=lean):
            prof = [(0, -.128), (r * .8, -.127), (r * 1.12, -.12), (r * 1.18, -.108), (r * 1.05, -.092), (r * .93, -.08), (r * .96, -.05), (r * 1.0, -.03), (r * .97, -.012), (r * 1.1, .01), (r * 1.4, top)]
            b.lathe(0, 0, 0, prof[2:], MINT if z > .1 else MUST, n=12, soft=75)
            b.lathe(0, 0, 0, prof[:3] + [(r * 1.15, -.1165)], FELT, n=12)
            b.torus(0, -.084, 0, r * .95, .0032, PIPE, n=12, k=3)
            for k in range(3):
                a = (k - 1) * .62
                b.ball(r * 1.1 * sin(a), -.112, r * 1.1 * cos(a), .0085, FELT, sub=1, s=(1, 1.1, .6))
    leg(0, .1, .03, .0225)
    leg(.185, -.06, .035, .023)
    tack(b, .042, -.006, GOLD, .038)
    side_loft(b, line([(.1, .03), (.098, -.012), (.078, -.05), (.05, -.058), (.028, -.052)], 2), oval(.006, .0036, 6), GOLD)

    # ears
    for s in (-1, 1):
        e = g.part("ear_l" if s > 0 else "ear_r", (s * .07, .2, .262), dict(kind="swing", axis=[0, s, 0], angle=-.6, time=.35, also=dict(kind="lag", axis="z", angle=.12)))
        o = curve([(.0, .045, 0), (-.05, .062, 0), (-.105, .03, 0), (-.118, -.03, 0), (-.085, -.09, 0), (-.03, -.1, 0), (.0, -.05, 0)], 3)
        def ear(u, v, k):
            q = Vector(o[v])
            z, y = q.x * u, q.y * u + (1 - u) * -.0
            return Vector((s * (.012 + .055 * sin(min(1, -z / .12) * 1.7) + .012 * sin(v * 1.1) * u * u + k), y, z * .92))
        n = len(o)
        for k, mt in ((0.004, MINT), (-.004, CORAL)):
            rw = [[ear(u, v, k * (1 - u ** 4)) for v in range(n)] for u in (.02, .35, .7, 1)]
            grid(e, rw if (k > 0) == (s > 0) else [r[::-1] for r in rw], (lambda i, j: MUST if i == 2 else FELT if (i + j) % 2 else MINT) if k > 0 else mt, soft=70)
        e.tube([ear(1, v, 0) for v in range(n)], .0055, PIPE, n=4)

    # what comes out: stuffing, and buttons on springs
    f = g.part("fluff", (0, .19, .07), dict(kind="beat", size=.09))

    def puff(t):
        for x, y, z, r in ((0, .018, -.065, .036), (.014, .045, -.03, .044), (-.02, .066, .012, .044), (.024, .078, .034, .04), (-.006, .036, .068, .042), (.0, .012, .095, .032), (-.036, .03, -.03, .034), (.046, .036, .008, .034), (-.046, .022, .045, .03), (.052, .012, .05, .026), (-.052, .004, .008, .024)):
            t.ball(x, y, z, r, FLUFF, sub=2, bump=.25, bs=2.6)
    cast(f, FLUFF, puff, voxel=.006, smooth=2, tris=500, soft=80)
    u = g.part("buttons", (0, .21, .07), dict(kind="slide", by=[0, .05, 0], back=.3))
    for p, d, r, mt in (((-.012, .022, -.065), (-.3, 1, -.75), .025, NAVY), ((-.02, .065, .015), (-.6, 1, .05), .032, MUST), ((.014, .045, .06), (.25, 1, .5), .023, CORAL)):
        d = Vector(d).normalized()
        with aim(u, p, Vector(p) + d):
            spring(u, .0105, .0026, .064, 3.6, NICKEL, seg=6, n=3)
            with u.at(0, .064, 0):
                button(u, r, mt, FELT, n=12)

    # the needle that was to close it all, still in the last stitch
    q = g.part("needle", (.012, .234, .182), dict(kind="slide", by=[.012, .03, -.004], back=.25))
    with aim(q, (0, 0, 0), (-.75, 1.0, .1)):
        q.lathe(0, 0, 0, [(0, -.055), (.004, -.02), (.0055, .03), (.0055, .085), (.007, .1), (.0055, .118), (0, .122)], NICKEL, n=8)
        q.torus(0, .1, 0, .0055, .0022, NAVY, n=6, k=3, axis="x")
    e = Vector((0, 0, 0)) + Vector((-.75, 1.0, .1)).normalized() * .1
    q.tube(curve([e, e + Vector((.03, .012, .02)), e + Vector((.052, -.03, .03)), e + Vector((.05, -.075, .02)), (.012, -.012, .008)], 3), .0032, NAVY, n=4)

    # the hand wheel is a button as well
    w = g.part("wheel", (0, BY + .002, BZ0 - .012), dict(kind="spin", axis="z", idle=.1, fire=2))
    with w.at(rx=-PI / 2):
        button(w, .06, NAVY, None, n=18, h=.014)
        for s in (-1, 1):
            w.rod((-.0135 * s, .009, -.0135), (.0135 * s, .009, .0135), .0042, CORAL, 6)
    w.cyl(.043, 0, -.036, .007, .028, FELT, n=10, axis="z", bev=.003)
    b.cyl(0, BY + .002, BZ0 - .008, .02, .03, GOLD, n=14, axis="z")
    seams_machine(g)


def pin(m, a, d, L, mat, r=.022):
    d = Vector(d).normalized()
    m.rod(a, Vector(a) + d * L, .006, NICKEL, 4)
    m.ball(*(Vector(a) + d * L), r, mat, sub=1)


def seams_machine(g):
    t = g.loose("x_treadle")
    # four stuffed legs under a round cushion
    for x in (-.17, .17):
        for z in (-.27, .27):
            t.lathe(x, 0, z, [(0, 0), (.085, .0), (.1, .04), (.08, .1), (.066, .2), (.075, .42), (.09, .5)], MINT if x * z > 0 else MUST, n=10, soft=70)
            t.torus(x, .105, z, .078, .012, PIPE, n=8, k=3)
    ringat = lambda r, y, k: [Vector((r * .62 * cos(2 * PI * j / 16), y, r * cos(2 * PI * j / 16 + PI / 2) * -1)) for j in range(16)]
    rows = [ringat(r, y, 0) for r, y in ((.3, .44), (.41, .48), (.46, .56), (.44, .64), (.36, .70), (.2, .735), (.02, .745))]
    grid(t, [q[::-1] for q in rows], lambda i, j: PIPE if i == 2 else [CORAL, MINT, MUST, CORAL][j // 2 % 4], wrap=True, soft=70)
    t.tube([p + Vector((0, 0, 0)) for p in ringat(.465, .56, 0)], .014, FELT, n=4, closed=True)

    h = g.loose("x_tread_head")
    # a fat pincushion that has burst, with a trunk to sew with
    prof = [(.1, 0), (.2, .02), (.25, .1), (.235, .19), (.16, .25), (.06, .262)]
    N = 24
    rows = [[Vector((r * (1 - .13 * (j % 3 == 0)) * .82 * cos(2 * PI * j / N), y, r * (1 - .13 * (j % 3 == 0)) * sin(2 * PI * j / N) - .07)) for j in range(N)] for r, y in prof]
    grid(h, [r_[::-1] for r_ in rows][::1], lambda i, j: [CORAL, MUST, CORAL, MINT][j // 3 % 4], wrap=True, soft=60)
    for x, y, z, r_ in ((0, .27, -.07, .075), (.05, .3, -.03, .06), (-.05, .29, -.1, .055)):
        h.ball(x, y, z, r_, FLUFF, sub=1, bump=.3)
    P = curve([(0, .15, .1), (0, .19, .18), (0, .22, .235), (0, .2, .245)], 2)
    h.tube(P, .06, CORAL, n=8, r2=.035)
    h.torus(0, .2, .243, .034, .012, GOLD, n=8, k=4)
    for a, d, mt in (((.12, .22, -.12), (1, 1, -.4), MUST), ((-.12, .22, -.02), (-1, 1, .2), NAVY), ((.1, .2, .04), (.8, 1, .6), CORAL), ((-.06, .24, -.2), (-.4, 1, -1), MINT)):
        pin(h, a, d, .13, mt, .028)
    h.cyl(0, .285, -.32, .02, .14, GOLD, n=6, axis="z")
    w = g.loose("x_tread_wheel")
    with w.at(rx=-PI / 2):
        button(w, .125, NAVY, None, n=18, h=.03)
        for s in (-1, 1):
            w.rod((-.025 * s, .018, -.025), (.025 * s, .018, .025), .009, CORAL, 5)
    n = big_needle(g, NAVY, CORAL)


# ================================================================ Fitting Room: three oval mirrors stand in front, a curtain runs round behind them, and the needle works inside
NIL = M("a9d6c0", .3, .05, edge="e6fff2", vary=.03)
NIL_D = M("5f9f8a", .36, .05, edge="b9ead4", vary=.03)
PLUM = M("6d2c63", .7, 0, edge="b36ba6", vary=.05)
STRIPE = M("f6ead8", .75, 0, edge="ffffff", vary=.03)
MIRROR = Mat("b9dbe8", .1, .35, glow=.06, rust=0, dirt=0, wear=0, vary=.02)
GLEAM = Mat("f4fdff", .1, .2, glow=.25, rust=0, dirt=0, wear=0, vary=0)
BULB = Mat("ffe2a0", .3, 0, glow=.8, rust=0, dirt=0, wear=0, vary=0)
RUG = M("7c2742", .95, 0, vary=.06)
TAPE = M("f2c53c", .5, 0, edge="fff0a8", vary=.03)


def ellipse(a, b, n):
    return [(a * sin(2 * PI * k / n), b * cos(2 * PI * k / n)) for k in range(n)]


def oval_mirror(m, a, b, n=26, frame=NIL, back=PLUM, r=.0125):
    """An oval glass in a molded frame, its middle at 0,0,0, looking ahead"""
    m.prism(ellipse(a, b, n)[::-1], .01, back, z=-.004, bev=0)
    m.prism(ellipse(a * .96, b * .97, n)[::-1], .004, MIRROR, z=.0045, bev=0)
    m.tube([(x, y, 0) for x, y in ellipse(a, b, n)], r, frame, n=6, closed=True)
    k = 1 - (r + .001) / a
    m.tube([(x, y, .0075) for x, y in ellipse(a * k, b * (1 - (r + .001) / b), n)], .0032, SILVER, n=4, closed=True)
    # slanting gleams on the glass
    for c, w in ((-.22, .16), (.12, .06)):
        o = []
        for side, d in ((1, c), (1, c + w), (-1, c + w), (-1, c)):
            # where a slanting line meets the oval
            lo, hi = 0, 1.2
            for _ in range(20):
                h = (lo + hi) / 2
                x, y = (d + side * h * .42) , side * h
                (lo, hi) = (h, hi) if (x / .82) ** 2 + (y / .86) ** 2 < 1 else (lo, h)
            o.append(((d + side * lo * .42) * a, side * lo * b, .0069))
        m.faces(o, [(0, 1, 2, 3)], GLEAM)
        m.faces(o[::-1], [(0, 1, 2, 3)], GLEAM)


def drape(m, R, h, a0, a1, s, folds=7, per=4, waist=.6, tie=.4, rows=6):
    """A gathered curtain on a round rail at the height 0, hanging h. Angles in degrees from ahead, s: which side"""
    N, am = folds * per, (a0 * .35 + a1 * .65)
    out = []
    for i in range(rows + 1):
        v = i / rows
        sp = keys((0, 1), (waist, tie), (1, .86))(v)
        fold = keys((0, .45), (waist, .55), (1, 1.15))(v)
        row = []
        for j in range(N + 1):
            t = j / N
            a = math.radians(am + (a0 + (a1 - a0) * t - am) * sp)
            r = R + .0125 * fold * cos(2 * PI * folds * t) + .085 * (v - waist) * (v > waist)
            row.append((s * r * sin(a), -h * v + (.008 * cos(2 * PI * folds * t) if i == rows else 0), r * cos(a)))
        out.append(row)
    grid(m, out if s > 0 else [r[::-1] for r in out], lambda i, j: PLUM if ((j if s > 0 else N - 1 - j) + 1) // 2 % 2 else STRIPE, soft=80, double=True)
    return math.radians(am)


@fused("tramdoor+treadle", muzzle=[0, .02, .37], L=dict(p=[.045, -.052, .16]), mag=[.03, .2, -.03], off=[.1, .1, -.08], act=[.14, .1, -.04],
       junk=[[-.13, .006, .03], [.13, .006, .03], [0, .02, .33]], flash=dict(kind="ring", col="#eafff6", size=.5), line="#d58fc8",
       fx=[dict(kind="glow", at=[0, .3, .3], when="always", col="#ffe0a0", n=2), dict(kind="spark", at=[0, .2, .34], when="fire", col="#ffffff", n=6)])
def fitting_room(g):
    b = g.body
    CZ, R, TOP = .12, .14, .325
    # the round step one stands on: it is also what both hands carry
    with b.at(0, 0, CZ):
        b.lathe(0, -.036, 0, [(0, 0), (.06, 0), (.085, .006), (.13, .02), (.158, .024), (.165, .029), (.165, .041), (.16, .046), (.148, .048), (0, .048)], NIL, n=26, soft=38)
        b.lathe(0, -.036, 0, [(.166, .031), (.1685, .033), (.1685, .037), (.166, .039)], SILVER, n=26)
        for q, mt in (((.142, .118), PLUM), ((.118, .108), STRIPE), ((.108, .0), RUG)):
            b.lathe(0, .0125, 0, [(q[0], 0), (q[0], .003), (q[1], .003)] if q[1] else [(q[0], .003), (0, .003)], mt, n=24)
        for k in range(10):
            a = 2 * PI * (k + .5) / 10
            b.ball(.1675 * sin(a), -.001, .1675 * cos(a), .0046, GOLD, sub=0)
    # grip: a turned curtain pole, wound with plum cord
    with b.at(0, 0, 0, rx=.1):
        b.lathe(0, 0, 0, [(0, -.158), (.012, -.156), (.018, -.148), (.012, -.14), (.013, -.137), (.0245, -.13), (.0255, -.124), (.0205, -.117), (.0225, -.07), (.021, -.03), (.0235, -.022), (.034, -.01)], NIL, n=14, soft=50)
        P = [(.0222 * cos(q * PI / 4), -.108 + .066 * q / 48, .0222 * sin(q * PI / 4)) for q in range(49)]
        b.tube(P, .0042, PLUM, n=3)
    tack(b, .052, -.03, SILVER, .036)
    side_loft(b, line([(.112, -.03), (.112, -.055), (.094, -.082), (.06, -.088), (.024, -.076)], 3), oval(.006, .0036, 6), SILVER)

    # the rail, on two slim posts
    b.torus(0, TOP, CZ, R, .0052, SILVER, n=26, k=5)
    for s in (-1, 1):
        x, z = s * R * sin(1.15), CZ + R * cos(1.15)
        b.lathe(x, .012, z, [(.011, 0), (.011, .006), (.006, .012), (.005, .15), (.008, .156), (.005, .162), (.005, TOP - .02), (.009, TOP - .013), (.004, TOP)], SILVER, n=6)
        b.ball(x, TOP + .01, z, .009, SILVER, sub=1)

    # the tall glass in front, a little back on its heels, with lamps round its head
    FZ = .292
    with b.at(0, .205, FZ, rx=-.07):
        oval_mirror(b, .118, .198, n=30, r=.0135)
        for k in range(5):
            a = (k - 2) * .47
            x, y = .118 * sin(a), .198 * cos(a)
            d = Vector((sin(a) * .8, cos(a), .25)).normalized()
            p = Vector((x, y, .0)) + d * .012
            with aim(b, p, p + d):
                b.cyl(0, -.004, 0, .0085, .01, SILVER, n=7)
                b.lathe(0, 0, 0, [(.0075, .004), (.0125, .012), (.0142, .019), (.0105, .029), (0, .0338)], BULB, n=9, soft=80)
        # brace of the back, with a handle to turn it by
        b.tube([(0, .17, -.012), (0, .1, -.02), (0, -.1, -.02), (0, -.17, -.012)], .006, SILVER, n=5)
        b.torus(0, 0, -.03, .02, .0045, SILVER, n=12, k=4, axis="z")
    # feet of the glass: a pair of scrolls that hold it to the step, and a plate as on a tram's door
    for s in (-1, 1):
        b.tube(curve([(s * .03, .008, .262), (s * .045, .03, .285), (s * .075, .06, .296), (s * .1, .1, .292)], 3), .0075, NIL_D, n=5, r2=.005)
    b.prism([(-.075, -.012), (.075, -.012), (.055, .022), (.0, .03), (-.055, .022)], .008, GOLD, z=.295, bev=.002)
    for s in (-1, 1):
        for x in (.022, .055):
            b.ball(s * x, .003, .2995, .0036, BRASS_D, sub=0)
    b.lathe(0, .004, .29, [(.0195, 0), (.0195, .03), (.013, .034), (.013, .064), (.017, .068), (.014, .073), (.009, .07), (.009, .03)], SILVER, n=12, axis="z")

    # the two wings on their hinges
    for s in (-1, 1):
        q = g.part("wing_l" if s > 0 else "wing_r", (s * .13, .19, FZ - .006), dict(kind="swing", axis="y", angle=-s * .55, time=.4))
        with q.at(ry=s * 1.02):
            with q.at(s * .092, 0, 0):
                oval_mirror(q, .08, .15, n=24, r=.011)
                q.ball(0, .168, 0, .0115, SILVER, sub=1, s=(1, 1.3, 1))
                q.cyl(0, .148, 0, .006, .012, SILVER, n=8)
        for y in (-.055, .055):
            q.cyl(0, y - .014, 0, .0068, .028, GOLD, n=8)
            q.box(s * .012, y - .008, -.004, .022, .016, .006, GOLD, bev=0, ry=s * 1.02)

    # the curtains: they run round the rail
    for s in (-1, 1):
        c = g.part("curtain_l" if s > 0 else "curtain_r", (0, TOP, CZ), dict(kind="swing", axis="y", angle=s * .75, time=.45))
        with c.at(0, -.012, 0):
            am = drape(c, R, .298, 82, 168, s)
        for k in range(5):
            a = math.radians(84 + k * 20.4)
            with aim(c, (s * R * sin(a), -.003, R * cos(a)), (s * R * (sin(a) + cos(a)), -.003, R * (cos(a) - sin(a)))):
                c.torus(0, 0, 0, .0092, .002, GOLD, n=6, k=3)
        # tieback with a tassel
        y = -.012 - .298 * .62
        T = [(s * (R + d) * sin(am + u), y, (R + d) * cos(am + u)) for u, d in ((-.36, 0), (-.3, .015), (0, .018), (.3, .015), (.36, 0), (.3, -.014), (0, -.018), (-.3, -.014))]
        c.tube(T, .0048, GOLD, n=5, closed=True)
        p = Vector((s * (R + .024) * sin(am), y, (R + .024) * cos(am)))
        c.lathe(p.x, y - .05, p.z, [(.0095, 0), (.0085, .022), (.0045, .032), (.0065, .037), (.005, .044), (0, .046)], GOLD, n=8)

    # what works inside: a needle bar on a column, a spool on top
    b.lathe(0, .014, .13, [(.028, 0), (.028, .006), (.015, .014), (.011, .05), (.013, .13), (.02, .15), (.02, .17), (.012, .176), (0, .176)], NIL_D, n=14)
    with b.at(0, .19, .13):
        thread_spool(b, .021, .055, GOLD, PLUM, n=12, turns=4)
    side_loft(b, line([(.14, .165), (.17, .185), (.2, .18), (.212, .155)], 3), oval(.0125, .0125, 8), NIL_D)
    n = g.part("needle", (0, .12, .211), dict(kind="tick", axis="x", angle=0., time=.5, also=dict(kind="slide", by=[0, -.03, 0], back=.12)))
    n.cyl(0, -.028, 0, .0055, .07, SILVER, n=8)
    n.lathe(0, -.09, 0, [(0, 0), (.0022, .012), (.003, .07)], NICKEL, n=6)
    n.box(0, -.032, 0, .02, .01, .012, GOLD, bev=.002)

    # a tape measure left hanging over the glass
    P = curve([(.05, .2, .312), (.052, .28, .312), (.055, .385, .3), (.057, .398, .284), (.058, .385, .266), (.06, .3, .27), (.062, .22, .272)], 4)
    N = len(P) - 1
    with b.at(-.0, 0, .0):
        grid(b, [[Vector(p) + X * (w * .0085 - .0) for w in (-1, .2, 1)] for p in P], lambda i, j: INK if j == 1 and i % 2 else TAPE, double=True)
    room_machine(g)


def room_machine(g):
    # a small folding screen of three mirrors that walks on its feet, a striped skirt behind it
    t = g.loose("x_treadle")
    t.lathe(0, .66, 0, [(0, 0), (.3, 0), (.38, .02), (.4, .035), (.4, .06), (.38, .075), (0, .075)], NIL, n=18, soft=38)
    N = 48
    rows = [[((r + d * cos(2 * PI * j / 4)) * sin(2 * PI * j / N), y, (r + d * cos(2 * PI * j / 4)) * cos(2 * PI * j / N)) for j in range(N)] for r, d, y in ((.36, .012, .665), (.36, .03, .3))]
    grid(t, rows, lambda i, j: PLUM if j // 2 % 2 else STRIPE, wrap=True, double=True, soft=80)
    for x in (-1, 1):
        for z in (-1, 1):
            t.lathe(x * .2, 0, z * .22, [(0, 0), (.03, 0), (.036, .03), (.018, .07), (.03, .3), (.03, .67)], SILVER, n=7)
    h = g.loose("x_tread_head")
    h.lathe(0, 0, -.02, [(0, 0), (.2, 0), (.2, .03), (.18, .04), (0, .04)], NIL_D, n=16, soft=38)
    for x, z, a, w, H in ((0, .1, 0, .13, .2), (-.18, -.02, -1.0, .1, .155), (.18, -.02, 1.0, .1, .155)):
        with h.at(x, .03 + H, z, ry=a):
            o = ellipse(w, H, 14)
            h.prism(o[::-1], .014, MIRROR, bev=0)
            h.tube([(p, q, 0) for p, q in o], .02, NIL if x else GOLD, n=5, closed=True)
            h.faces([(-.5 * w, -.45 * H, .009), (-.25 * w, -.6 * H, .009), (.45 * w, .5 * H, .009), (.2 * w, .65 * H, .009)], [(0, 1, 2, 3)], GLEAM)
    h.rod((0, .285, -.34), (0, .285, .24), .022, SILVER, 6)
    h.cyl(0, .285, .1, .04, .03, GOLD, n=8, axis="z")
    h.ball(0, .455, .1, .03, BULB, sub=1)
    w = g.loose("x_tread_wheel")
    w.torus(0, 0, 0, .115, .016, SILVER, n=16, k=5, axis="z")
    for k in range(5):
        a = k * 2 * PI / 5
        w.rod((0, 0, 0), (.115 * cos(a), .115 * sin(a), 0), .012, NIL, 4)
        w.ball(.115 * cos(a), .115 * sin(a), 0, .026, PLUM, sub=1)
    w.cyl(0, 0, -.025, .03, .04, GOLD, n=8, axis="z")
    big_needle(g, PLUM, SILVER)


# ================================================================ Double Treadle: a pedal harp on two flywheels. Its strings are the thread, its two needles go in turn
ENAMEL = M("232a3e", .2, .14, edge="7f90b8", vary=.03, wear=.15)
GILT = M("e2ab45", .28, .6, edge="fff0b4", vary=.04)
PEARL = M("e9e2f0", .16, .15, edge="ffffff", vary=.12, scale=26)
PEARL_B = M("bfe0dc", .16, .15, edge="ffffff", vary=.12, scale=26)
ROSELEAF = M("e78a9c", .4, 0, edge="ffd0d8", vary=.05)


def flank(m, path, leaves, x, s, mat=GILT, r=.0021, size=.0105):
    """A painted garland on a side of the gun: a vine along path [(z, y)...], leaves in pairs. x(z, y): where the surface is"""
    p = line(path, 3)
    m.tube([(s * x(z, y), y, z) for z, y in p], r, mat, n=3)
    n = len(p) - 1
    for k in range(leaves):
        i = 1 + int((k + .5) * (n - 1) / leaves)
        (z0, y0), (z1, y1) = p[i - 1], p[i + 1]
        d = Vector((0, y1 - y0, z1 - z0)).normalized()
        o = Vector((0, d.z, -d.y)) * (1 if k % 2 else -1)
        c = Vector((s * x(*p[i]), p[i][1], p[i][0]))
        t = (d * .75 + o).normalized() * size * 1.5
        w = Vector((0, t.z, -t.y)) * .34
        e = X * s * .0012
        v = [c + e, c + t * .5 + w + e, c + t + e * .3, c + t * .5 - w + e]
        q = [tuple(a) for a in v]
        m.faces(q, [(0, 1, 2, 3)], mat, double=True)


def flower(m, p, s, r, a=PEARL, b=GILT):
    for k in range(5):
        g = k * 2 * PI / 5 + .3
        m.ball(p[0], p[1] + r * .62 * sin(g), p[2] + r * .62 * cos(g), r * .46, a, sub=1, s=(.35, 1, 1))
    m.ball(p[0] + s * .001, p[1], p[2], r * .3, b, sub=1, s=(.6, 1, 1))


@fused("treadle+treadle", muzzle=[[.03, .062, .57], [-.03, .062, .57]], L=dict(p=[.01, -.034, .13]), mag=[.05, .16, .16], off=[.14, .1, .02], act=[.12, .04, .24],
       junk=[[0, .035, .03], [0, .31, -.035], [0, .1, .36]], flash=dict(kind="star", col="#ffe6a8", size=.45), line="#ffd98a",
       fx=[dict(kind="spark", at=[0, .06, .5], when="fire", col="#ffe6a0", n=8), dict(kind="glow", at=[0, .2, .2], when="fire", col="#fff0d0", n=2)])
def double_treadle(g):
    b = g.body
    AX = (.27, .035)
    # the soundbox leans back toward the holder, the bed runs from the hand to the axle: one casting in black enamel

    def box(t):
        loft(t, [(0, .31, -.085, .018, .016), (0, .285, -.06, .026, .022), (0, .235, -.012, .031, .026), (0, .17, .055, .037, .03), (0, .1, .135, .042, .033), (0, .045, .215, .043, .036), (0, .032, .27, .038, .036)], ENAMEL, n=14, p=2.6)
        loft(t, [(0, .012, -.05, .012, .012), (0, .002, -.02, .021, .021), (0, -.002, .04, .023, .021), (0, -.004, .12, .025, .02), (0, .01, .2, .032, .028), (0, .03, .27, .036, .036), (0, .045, .33, .034, .034), (0, .058, .375, .036, .03)], ENAMEL, n=14, p=2.6)
    cast(b, ENAMEL, box, voxel=.0042, smooth=5, tris=900)
    # the neck: a wave from the shoulder up to the head of the pillar
    neck = curve([(0, .3, -.078), (0, .322, -.03), (0, .312, .04), (0, .286, .115), (0, .29, .19), (0, .33, .262), (0, .372, .315), (0, .385, .345)], 3)
    strap(b, neck, keys((0, .03), (.4, .036), (1, .03)), keys((0, .024), (.25, .036), (.6, .03), (1, .024)), ENAMEL, side=X, k=8, sq=.7)
    for s in (-1, 1):
        b.tube([(s * .0165, y, z) for _, y, z in neck[2:-1]], .0032, GILT, n=4)
    # a small scroll closes it behind
    b.tube([(0, .318 + (.02 - .002 * q) * sin(-1.5 + q * .8), -.09 - (.02 - .002 * q) * cos(-1.5 + q * .8)) for q in range(8)], .0075, GILT, n=5, r2=.004)
    # pillar: a fluted gold column on the axle, its capital two scrolls with a pearl
    A, B = Vector((0, .055, .338)), Vector((0, .37, .345))
    with aim(b, A, B) as H:
        fl = [(1 if k % 2 else .84) for k in range(20)]
        rows = []
        for h, r in ((.05, .0125), (.1, .0145), (.2, .0135), (.27, .011)):
            rows.append([(r * f * cos(2 * PI * k / 20), h, r * f * sin(2 * PI * k / 20)) for k, f in enumerate(fl)])
        skin(b, rows, GILT, soft=30)
        b.lathe(0, -.01, 0, [(.026, 0), (.026, .012), (.018, .018), (.022, .026), (.0215, .034), (.014, .042), (.017, .05), (.015, .062)], GILT, n=12)
        b.lathe(0, .262, 0, [(.0115, 0), (.017, .006), (.0125, .013), (.012, .022), (.02, .036), (.027, .044), (.027, .05), (.018, .053)], GILT, n=12)
    for s in (-1, 1):  # capital: scrolls to the front and to the back
        b.tube([(0, .39 + (.026 - .0026 * q) * cos(q * .62), .35 + s * (.022 + (.026 - .0026 * q) * sin(q * .62))) for q in range(9)], .0085, GILT, n=5, r2=.0045)
    b.ball(0, .428, .35, .0155, PEARL, sub=2)
    b.lathe(0, .405, .35, [(.02, 0), (.014, .008), (.012, .014)], GILT, n=12)

    # soundboard: a strip of mother-of-pearl with a gold edge, and the strings
    S0, S1 = Vector((0, .262, -.012)), Vector((0, .083, .222))
    d = (S1 - S0).normalized()
    up = Vector((0, d.z, -d.y))
    for w, k, mt in ((.038, .0, GILT), (.03, .003, PEARL)):
        b.beam(S0 + up * (k + .0085), S1 + up * (k + .0085), w, .006, mt, bev=0)
    ns = 9
    for i in range(ns):
        t = (i + .5) / ns
        p = S0.lerp(S1, .03 + .94 * t) + up * .012
        j = 5 + t * (len(neck) - 9)
        k = int(j)
        q = Vector(neck[k]).lerp(Vector(neck[k + 1]), j - k) + Vector((0, -.012, .004))
        b.rod(p, q, .0013, [PEARL, PEARL, ROSELEAF, PEARL, PEARL_B][i % 5], 4)
        b.cyl(-.0225, q.y + .013, q.z - .003, .0036, .045, GILT, n=4, axis="x")

    # scrollwork between the box and the bed: a pair of tendrils and a rose
    for s in (-1, 1):
        x = s * .008
        b.tube(curve([(x, .02, -.03), (x, .055, -.035), (x, .1, -.012), (x, .12, .03), (x, .098, .062), (x, .064, .058), (x, .054, .03), (x, .072, .014), (x, .086, .028)], 2), .0062, GILT, n=5, r2=.0036)
        b.tube(curve([(x, .012, .06), (x, .035, .085), (x, .062, .098), (x, .08, .09)], 2), .0055, GILT, n=5, r2=.0036)

    # painted garlands
    def side(z, y):
        # the widest of the box or of the bed at this place
        q = Vector((0, y, z))
        t = max(0, min(1, (q - Vector((0, .285, -.06))).dot(Vector((0, .045, .215)) - Vector((0, .285, -.06))) / .1332))
        return .0275 + .0165 * t ** .8
    for s in (-1, 1):
        flank(b, [(-.045, .262), (-.02, .245), (.0, .2), (.045, .18), (.06, .135), (.105, .125), (.125, .08), (.175, .072), (.215, .045)], 14, side, s)
        flower(b, (s * (side(.028, .19) + .001), .192, .028), s, .0125)
        flower(b, (s * (side(.125, .1) + .001), .1, .128), s, .0155, ROSELEAF)
        flower(b, (s * (side(.21, .05) - .001), .055, .205), s, .0115)

    # grip: two plates of mother-of-pearl in a gold frame
    G = [(-.022, -.01), (.024, -.012), (.02, -.05), (.0145, -.088), (.018, -.118), (.012, -.132), (-.018, -.134), (-.034, -.122), (-.033, -.1), (-.025, -.055)]
    plate(b, G, .03, GILT, n=2, bev=.006)
    c = Vector((-.006, -.07, 0))
    for s in (-1, 1):
        plate(b, [(c.x + (z - c.x) * .74, c.y + (y - c.y) * .84) for z, y in G], .006, PEARL, x=s * .0165, n=2, bev=0)
        screw(b, (s * .0193, -.04, -.002), (s, 0, 0), .0045, GILT)
        screw(b, (s * .0193, -.108, -.01), (s, 0, 0), .0045, GILT)
        b.tube([(s * .0198, -.056 - .0035 * q, -.004 + .008 * sin(q * .9)) for q in range(10)], .0013, GILT, n=3)
    tack(b, .05, -.016, GILT, .036)
    side_loft(b, line([(.115, -.02), (.112, -.05), (.09, -.074), (.055, -.076), (.03, -.062), (.024, -.075)], 3), oval(.0065, .0034, 6), GILT)

    # the double head: two gold sleeves in one collar
    b.prism([(p * 1.0, q) for p, q in line([(-.05, .0), (-.036, .022), (.0, .012), (.036, .022), (.05, .0), (.036, -.022), (.0, -.014), (-.036, -.022), (-.05, .0)], 2)[:-1]][::-1], .034, ENAMEL, y=.062, z=.392, bev=.004)
    for s in (-1, 1):
        b.lathe(s * .03, .062, .376, [(.0195, 0), (.0195, .008), (.016, .012), (.016, .036), (.0195, .04), (.0195, .05), (.012, .058), (.0085, .058), (.0085, .03)], GILT, n=12, axis="z")
        n = g.part("needle_l" if s > 0 else "needle_r", (s * .03, .062, .44), dict(kind="slide", by=[0, 0, .05 * s if s > 0 else -.04], back=.16))
        n.lathe(0, 0, -.03, [(.0062, 0), (.0062, .036), (.0095, .038), (.0095, .046), (.0062, .049), (.0058, .058), (.0052, .1), (.0035, .14), (0, .162)], NICKEL, n=8, axis="z")
        n.torus(0, 0, .072, .0062, .0022, ROSELEAF if s > 0 else PEARL_B, n=10, k=4, axis="z")
        # thread from the pillar's head down to the needle
        b.tube(curve([(s * .012, .372, .36), (s * .03, .27, .383), (s * .034, .15, .392), (s * .03, .085, .398)], 3), .0017, ROSELEAF if s > 0 else PEARL_B, n=4)

    # axle and flywheels
    b.cyl(-.105, AX[1], AX[0], .0105, .21, GILT, n=10, axis="x")
    for s in (-1, 1):
        boss(b, s * .034, AX[1], AX[0], [(.03, 0), (.03, .006), (.022, .01), (.018, .034)], GILT, s=s, n=12)
    w = g.part("wheels", (0, AX[1], AX[0]), dict(kind="spin", axis="x", idle=.14, fire=1.6))
    RW = .112
    for s in (-1, 1):
        x = s * .086
        hoop(w, (0, 0), [(-.0065, RW - .012), (.0065, RW - .012), (.009, RW + .001), (-.009, RW + .001)], 0, 360, 28, ENAMEL, x=x, soft=60)
        for e in (s,):
            w.tube([(x + e * .0085, (RW - .004) * sin(2 * PI * k / 28), (RW - .004) * cos(2 * PI * k / 28)) for k in range(28)], .0026, GILT, n=3, closed=True)
        for k in range(5):  # spokes like the arms of a lyre
            a = 2 * PI * k / 5
            for e in (-1, 1):
                P = [(.018, .0), (.045, e * .33), (.078, e * .22), (RW - .012, e * .07)]
                w.tube([(x, r * sin(a + q), r * cos(a + q)) for r, q in line(P, 2)], .0046, GILT, n=3)
        boss(w, x - s * .012, 0, 0, [(.021, 0), (.021, .02), (.0145, .026)], GILT, s=s, n=12)
        boss(w, x + s * .013, 0, 0, [(.0145, 0), (.011, .006), (0, .008)], PEARL, s=s, n=12)

    # one pedal for both: a cast grid with a wreath in it, hung from two arms
    p = g.part("pedal", (0, .012, .27), dict(kind="swing", axis="x", angle=.38, time=.3))
    for s in (-1, 1):
        p.tube(curve([(s * .046, 0, 0), (s * .052, -.03, -.008), (s * .058, -.07, .01), (s * .056, -.098, .012)], 2), .0055, GILT, n=5)
        p.cyl(s * .046 - .007, 0, 0, .011, .014, GILT, n=10, axis="x")
    with p.at(0, -.1, .01, rx=.22):
        o = [(.062 * copysign_pow(cos(a), .55), .068 * copysign_pow(sin(a), .7)) for a in [2 * PI * (k + .5) / 24 for k in range(24)]]
        p.tube([(x, 0, z) for x, z in o], .0058, ENAMEL, n=5, closed=True)
        p.torus(0, 0, 0, .031, .0042, GILT, n=14, k=4)
        for k in range(8):
            a = k * PI / 4 + PI / 8
            e = .1 if k % 2 else 0
            r1 = .058 if abs(cos(a)) > .5 else .063
            p.tube(curve([(.031 * cos(a), 0, .031 * sin(a)), (.045 * cos(a + .14), 0, .045 * sin(a + .14)), (r1 * cos(a), 0, r1 * sin(a))], 1), .004, GILT, n=4)
        for k in range(5):
            a = k * 2 * PI / 5
            p.rod((0, .001, 0), (.029 * cos(a), .001, .029 * sin(a)), .004, GILT, 5, r2=.0025)
        p.ball(0, .003, 0, .0085, PEARL, sub=1, s=(1, .6, 1))
    twin_machine(g)


def twin_machine(g):
    # legs like two lyres back to back, a flywheel on either side, one wide pedal
    t = g.loose("x_treadle")
    t.box(0, .675, 0, .44, .045, .84, ENAMEL, bev=.012)
    t.box(0, .66, 0, .46, .02, .86, GILT, bev=0)
    for z in (-.33, .33):
        for s in (-1, 1):
            t.tube(curve([(s * .05, .66, z), (s * .19, .52, z), (s * .13, .34, z), (s * .1, .2, z), (s * .24, .03, z)], 2), .024, ENAMEL, n=5, r2=.02)
            t.ball(s * .245, .028, z, .032, GILT, sub=1)
        for k in (-.05, 0, .05):
            t.rod((k, .3, z), (k, .66, z), .007, GILT, 3)
        t.beam((-.14, .29, z), (.14, .29, z), .03, .025, GILT, bev=0)
    for s in (-1, 1):
        t.torus(s * .2, .33, 0, .2, .017, ENAMEL, n=14, k=4, axis="x")
        for k in range(5):
            a = k * 2 * PI / 5
            t.rod((s * .2, .33, 0), (s * .2, .33 + .2 * cos(a), .2 * sin(a)), .012, GILT, 4)
    t.rod((-.22, .33, 0), (.22, .33, 0), .018, GILT, 6)
    t.box(0, .1, 0, .26, .025, .34, GILT, bev=0)

    # a small harp that ends in two needles
    h = g.loose("x_tread_head")
    h.box(0, 0, -.02, .2, .035, .5, ENAMEL, bev=.01)
    h.box(0, .035, -.02, .15, .01, .43, PEARL, bev=0)
    side_loft(h, line([(-.27, .4), (-.2, .3), (-.08, .16), (.08, .05)], 3), oval(.045, .04, 8), ENAMEL)
    side_loft(h, line([(-.29, .4), (-.18, .43), (-.05, .36), (.06, .37), (.16, .44)], 3), oval(.03, .024, 8), GILT)
    h.lathe(0, .03, .16, [(.045, 0), (.028, .03), (.026, .34), (.045, .39), (.045, .42), (0, .43)], GILT, n=8)
    h.ball(0, .485, .16, .036, PEARL, sub=1)
    for k in range(5):
        z = -.13 + k * .05
        h.rod((0, .2 - k * .035, z), (0, .39 - .02 * (k in (1, 2, 3)), z + .03), .005, PEARL, 3)
    h.box(0, .22, .2, .15, .06, .1, ENAMEL, bev=.012)
    h.rod((0, .285, -.34), (0, .285, -.15), .018, GILT, 6)
    w = g.loose("x_tread_wheel")
    w.torus(0, 0, 0, .115, .016, ENAMEL, n=16, k=5, axis="z")
    w.torus(0, 0, -.013, .115, .006, GILT, n=16, k=3, axis="z")
    for k in range(5):
        a = k * 2 * PI / 5
        for e in (-1, 1):
            w.tube([(r * cos(a + q), r * sin(a + q), 0) for r, q in ((.02, 0), (.06, e * .36), (.112, e * .06))], .009, GILT, n=4)
    w.cyl(0, 0, -.03, .032, .045, GILT, n=8, axis="z")
    w.ball(0, 0, -.032, .022, PEARL, sub=1)
    n = g.loose("x_tread_needle")
    for s in (-1, 1):
        n.cyl(s * .045, -.03, 0, .017, .11, GILT, n=8, bev=.004)
        n.torus(s * .045, -.018, 0, .019, .007, ROSELEAF if s > 0 else PEARL_B, n=8, k=4)
        n.lathe(s * .045, -.15, 0, [(0, 0), (.006, .03), (.009, .07), (.009, .125)], NICKEL, n=8)


# ================================================================ Loose Hem: a petticoat for a mouth. Its hem has come undone and trails behind like a lash
LACE = M("fbf6f0", .8, 0, edge="ffffff", vary=.03)
CHERRY = M("d3203f", .4, 0, edge="ff8a94", vary=.05)
CHERRY_D = M("8f1230", .5, 0, edge="e0506a", vary=.05)
BONE = M("ecd9b0", .42, 0, edge="fff6dc", vary=.1, scale=14, streak=.15)
LAV = M("b59cde", .7, 0, edge="e0d2fa", vary=.04)


PALE = M("d9cbf0", .8, 0, edge="f4ecff", vary=.03)


def trim(i, j, rows, base=LACE):
    """The pattern of the lace from the gathers to the edge: plain, pierced, ribbon, scallops"""
    q = rows - 1 - i
    return base if q == 0 else CHERRY if q == 1 else (LAV if base is not LAV else LACE) if q == 2 and j % 2 else base


def ruffle(m, z0, r0, z1, r1, folds, amp, per=4, turn=0., y=0., base=LACE):
    """A gathered flounce round the barrel's axis, from a narrow band to a wide wavy edge"""
    N = folds * per
    V = (0, .5, .74, .82, .92, 1.03)
    rows = []
    for v in V:
        row = []
        for j in range(N):
            a = 2 * PI * j / N + turn
            c = cos(2 * PI * j / per)
            r = r0 + (r1 - r0) * v ** .75 + amp * v * c
            z = z0 + (z1 - z0) * v - amp * .5 * v * c * (r1 - r0) / max(.01, (z1 - z0)) * .5
            if v > 1:  # round scallops, one to a fold
                z += .013 * (.7 if abs(c) < .5 else (c + 1) / 2) - .005
            row.append((r * sin(a), y + r * cos(a), z))
        rows.append(row)
    f = lambda i, j: trim(i, N - 1 - j, len(V) - 1, base)
    n = 0 if y == 0 else 3  # the gathers of the inner flounces are never seen from inside
    rows = [q[::-1] for q in rows]
    if n:
        grid(m, rows[:n + 1], f, wrap=True, soft=75)
    grid(m, rows[n:], lambda i, j: f(i + n, j), wrap=True, double=True, soft=75)


def lace_band(m, path, side, w, wave=.012, waves=9):
    """A loose length of the same lace: side(t) is the way its width runs, the scallops are on that side"""
    N = len(path)
    V = (-.5, -.1, .08, .2, .36, .5)
    rows = []
    for i, p in enumerate(path):
        t = i / (N - 1)
        s = Vector(side(t)).normalized()
        d = (Vector(path[min(N - 1, i + 1)]) - Vector(path[max(0, i - 1)])).normalized()
        o = d.cross(s)
        rows.append([Vector(p) + s * (v * w + (.008 * (i % 3 > 0) if v == .5 else 0)) + o * wave * sin(2 * PI * waves * t) * (v + .5) for v in V])
    grid(m, rows, lambda i, j: trim(j, i, len(V) - 1), double=True, soft=75)


def bow(m, w, h, mat=CHERRY, dark=CHERRY_D, tails=True, n=9, back=.25):
    """A tied ribbon, seen along Z: loops to both sides, two tails"""
    for s in (-1, 1):
        P = curve([(s * .008, .0, 0), (s * w * .45, h * .62, .02), (s * w * .95, h * .75, .008), (s * w, h * .25, -.012), (s * w * .55, -h * .08, -.02), (s * .008, -.004, -.004)], 3)
        strap(m, P, keys((0, .016), (.3, h * .62), (.65, h * .62), (1, .016)), .0035, mat, side=(0, .15, 1), k=4, sq=.4, soft=70)
        if tails:
            T = curve([(s * .006, -.004, 0), (s * w * .3, -h * .3, -back * .1), (s * w * .38, -h * .85, -back * .25), (s * w * .62, -h * 1.35, -back * .3)], 3)
            strap(m, T, keys((0, .012), (1, h * .42)), .003, mat, side=(s * .5, .1, 1), k=4, sq=.4, soft=70)
    m.ball(0, .002, .002, .0165, dark, sub=2, s=(.95, 1.05, 1.1))


@fused("treadle+whip", muzzle=[0, .06, .53], L=dict(p=[.02, -.048, .16]), mag=[.05, .16, -.0], off=[.12, .12, .0], act=[.05, .07, -.1],
       junk=[[-.055, .07, .05], [.055, .07, .05], [0, .105, .07]], flash=dict(kind="bloom", col="#fff0f4", size=.5), line="#ff6a80",
       fx=[dict(kind="spark", at=[0, .06, .46], when="fire", col="#ffffff", n=6), dict(kind="glow", at=[0, .06, .35], when="fire", col="#d8b8ff", n=2)])
def loose_hem(g):
    b = g.body
    CY = .055
    # the waist: a turned bone body with a satin sash
    b.lathe(0, CY, -.085, [(0, 0), (.02, 0), (.026, .005), (.022, .012), (.03, .02), (.041, .032), (.043, .05), (.039, .075), (.036, .1), (.04, .125), (.046, .15), (.05, .19), (0, .19)], BONE, n=20, axis="z", soft=45)
    b.lathe(0, CY, .0, [(.037, 0), (.0405, .003), (.039, .014), (.041, .026), (.0395, .038), (.0425, .043), (.04, .046)], CHERRY, n=20, axis="z")
    b.torus(0, CY, -.043, .0425, .0024, CHERRY_D, n=18, k=4, axis="z")
    # three flounces, each wider than the one before
    ruffle(b, .055, .044, .15, .09, 12, .007, y=CY, base=LAV)
    ruffle(b, .125, .066, .24, .12, 14, .0085, turn=.1, y=CY, base=PALE)
    ruffle(b, .22, .09, .33, .146, 16, .01, turn=.05, y=CY)
    # lavender lining on whalebone hoops
    ln = [(.05, .1), (.078, .2), (.112, .31), (.138, .415)]
    grid(b, [[(r * sin(2 * PI * j / 24), CY + r * cos(2 * PI * j / 24), z) for j in range(24)] for r, z in ln], LAV, wrap=True, double=True, soft=70)
    for r, z in ((.108, .305), (.13, .4)):
        b.torus(0, CY, z, r, .0048, BONE, n=22, k=4, axis="z")
    for k in range(6):
        a = k * PI / 3 + .3
        b.tube([((r - .003) * sin(a), CY + (r - .003) * cos(a), z) for r, z in ln], .0035, BONE, n=4)
    # the last flounce swells when it fires
    f = g.part("flounce", (0, CY, .3), dict(kind="beat", size=.05))
    ruffle(f, .005, .112, .128, .19, 18, .0135, turn=.0)

    # inside it: a bobbin of cherry thread on the needle's bar, and a bodkin of bone for a needle
    q = g.part("bobbin", (0, CY, .2), dict(kind="spin", axis="z", idle=.1, fire=3))
    q.lathe(0, 0, -.02, [(0, 0), (.04, 0), (.046, .005), (.046, .011), (.03, .016), (.031, .035), (.029, .045), (.031, .055), (.029, .065), (.03, .076), (.046, .081), (.046, .087), (.04, .092), (0, .092)], CHERRY, n=16, axis="z", soft=40)
    for z in (-.0145, .0665):
        q.torus(0, 0, z, .0465, .003, GILT, n=16, k=3, axis="z")
    n = g.part("bodkin", (0, CY, .3), dict(kind="slide", by=[0, 0, .055], back=.2))
    n.cyl(0, 0, -.03, .009, .06, GILT, n=10, axis="z", bev=.002)
    for s in (-1, 1):  # its eye is long enough for a ribbon
        n.tube(curve([(0, 0, .03), (s * .0115, 0, .045), (s * .0125, 0, .075), (s * .006, 0, .098), (0, 0, .106)], 2), .0052, BONE, n=6)
    n.lathe(0, 0, .1, [(.0055, 0), (.0085, .012), (.0075, .05), (.004, .1), (0, .125)], BONE, n=10, axis="z")
    n.tube(curve([(0, .004, .07), (.004, -.03, .064), (-.004, -.06, .075), (.004, -.085, .066)], 2), .0045, CHERRY, n=4, r2=.007)

    # the hem that came loose: it leaves the edge, swings under and trails
    t = g.part("train", (.03, CY - .15, .405), dict(kind="lag", axis="z", angle=.16))
    P = curve([(.075, .012, .012), (.03, -.022, .016), (-.02, -.042, .0), (-.045, -.062, -.05), (-.02, -.074, -.11), (.022, -.088, -.17), (.03, -.108, -.235), (-.004, -.112, -.295), (-.028, -.09, -.345), (-.01, -.062, -.372), (.012, -.07, -.352)], 3)
    lace_band(t, P, lambda v: (.35 * cos(v * 7), -1, .2 * sin(v * 5) + .7 * max(0, .25 - v) * 4), .07, waves=8)

    # the bow of the sash
    k = g.part("bow", (0, CY + .042, .022), dict(kind="lag", axis="z", angle=.2))
    with k.at(0, .008, 0, rx=-.35):
        bow(k, .098, .075)

    # hand wheel of bone
    w = g.part("wheel", (0, CY, -.104), dict(kind="spin", axis="z", idle=.1, fire=2))
    w.torus(0, 0, 0, .05, .0085, BONE, n=20, k=6, axis="z")
    for i in range(5):
        a = i * 2 * PI / 5
        w.rod((0, 0, 0), (.046 * cos(a), .046 * sin(a), 0), .0062, BONE, 6, r2=.004)
        w.ball(.05 * cos(a), .05 * sin(a), -.001, .0105, CHERRY, sub=1, s=(1, 1, .9))
    w.lathe(0, 0, -.012, [(0, -.004), (.008, -.003), (.014, .004), (.0145, .026)], GILT, n=12, axis="z")

    # the grip is carved like the handle of a bodkin case, a ribbon wound round it
    def hold(t):
        loft(t, [(0, .035, .006, .017, .024), (0, .0, .0, .0175, .021), (0, -.04, -.005, .0185, .0205), (0, -.085, -.011, .0175, .019), (0, -.118, -.016, .016, .018), (0, -.132, -.018, .021, .024), (0, -.146, -.019, .017, .019)], BONE, n=12, p=2.2, step=3)
    hold(b)
    W = []
    for i in range(41):
        u = i / 40
        a = u * 5 * 2 * PI
        y = -.018 - .088 * u
        W.append((.0195 * cos(a), y, -.002 - .1 * u * .12 + .0222 * sin(a)))
    strap(b, W, .009, .003, CHERRY, side=Y, k=4, sq=.4, soft=70)
    tack(b, .05, -.0, GILT, .04)
    side_loft(b, line([(.112, -.012), (.108, -.045), (.085, -.066), (.05, -.066), (.026, -.054)], 3), oval(.0065, .0036, 6), BONE)
    hem_machine(g)


def hem_machine(g):
    # a bobbin in a petticoat, on four bone feet
    t = g.loose("x_treadle")
    N = 24
    for y0, y1, r0, r1, base in ((.7, .4, .2, .33, PALE), (.45, .12, .27, .42, LACE)):
        rows = []
        for v in (0, .72, .85, 1):
            rows.append([((r0 + (r1 - r0) * v + .02 * v * cos(PI * j / 2)) * .8 * sin(2 * PI * j / N), y0 + (y1 - y0) * v - (.02 * cos(PI * j / 2) if v == 1 else 0), (r0 + (r1 - r0) * v + .02 * v * cos(PI * j / 2)) * cos(2 * PI * j / N)) for j in range(N)])
        grid(t, [q[::-1] for q in rows], lambda i, j: CHERRY if i == 1 else base, wrap=True, double=True, soft=75)
    t.lathe(0, .68, 0, [(0, 0), (.2, 0), (.235, .02), (.235, .045), (.2, .06), (0, .06)], BONE, n=14, soft=40)
    for x in (-.17, .17):
        for z in (-.23, .23):
            t.lathe(x, 0, z, [(0, 0), (.035, .0), (.042, .03), (.022, .07), (.03, .25)], BONE, n=6)

    h = g.loose("x_tread_head")
    h.lathe(0, 0, -.04, [(0, 0), (.13, 0), (.13, .03), (.1, .045), (0, .045)], BONE, n=12, soft=40)
    h.box(0, .04, -.04, .08, .14, .1, BONE, bev=.012)
    h.lathe(0, .285, -.24, [(0, 0), (.14, 0), (.14, .04), (.085, .06), (.1, .17), (.085, .28), (.14, .3), (.14, .34), (0, .34)], CHERRY, n=14, axis="z", soft=40)
    h.torus(0, .285, -.22, .14, .012, GILT, n=14, k=3, axis="z")
    h.torus(0, .285, .08, .14, .012, GILT, n=14, k=3, axis="z")
    h.tube([(0, .285, .1), (0, .29, .19), (0, .25, .243)], .03, BONE, n=6, r2=.024)
    with h.at(0, .43, -.08):
        for s in (-1, 1):
            strap(h, [(s * .01, 0, 0), (s * .09, .075, .02), (s * .17, .08, 0), (s * .16, .01, -.02), (s * .01, -.005, 0)], keys((0, .03), (.4, .1), (.7, .1), (1, .03)), .008, LACE, side=(0, .15, 1), k=4, sq=.4, soft=70)
        h.ball(0, .005, 0, .032, CHERRY_D, sub=1)
    w = g.loose("x_tread_wheel")
    w.torus(0, 0, 0, .115, .019, BONE, n=16, k=5, axis="z")
    for k in range(5):
        a = k * 2 * PI / 5
        w.rod((0, 0, 0), (.115 * cos(a), .115 * sin(a), 0), .013, BONE, 4)
        w.ball(.115 * cos(a), .115 * sin(a), 0, .026, CHERRY, sub=1)
    w.cyl(0, 0, -.025, .032, .04, GILT, n=8, axis="z")
    big_needle(g, CHERRY, BONE)

    # what flies out: lace with a ribbon run through it, and a bow at the end
    k = g.loose("x_link")
    n = 8
    rows = []
    for i in range(n + 1):
        z = -.055 + .15 * i / n
        e = .052 if i % 2 else .041
        rows.append([(x, .012 * sin(PI * i / 4) * (1 if abs(x) > .02 else .5), z) for x in (-e, -.026, -.009, .009, .026, e)])
    grid(k, rows, lambda i, j: CHERRY if j == 2 else LAV if j in (1, 3) and i % 2 else LACE, double=True, soft=75)
    k.ball(0, .006, .0, .012, CHERRY_D, sub=1)
    k = g.loose("x_hook")
    with k.at(0, 0, .03, rx=PI / 2):
        bow(k, .15, .11, back=.1)
    k.lathe(0, 0, .06, [(.012, 0), (.014, .02), (.008, .09), (0, .13)], BONE, n=7, axis="z")
