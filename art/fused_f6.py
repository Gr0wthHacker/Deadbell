"""Five guns that sew: a harp of thread cones, a giant bobbin, a sailor's kit bag, a wash day and a beehive in a quilt."""
from fuse_lib import *


# ---------------------------------------------------------------- shapes used more than once here
def skin(m, f, nu, nv, mat, caps=(1, 1), soft=60, open_=False):
    """A surface f(u, v): u goes round (0 to 1), v goes along. caps: closed at the start, at the end. open_: does not close round, seen from both sides"""
    vs = [tuple(f(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + (1 if open_ else 0))]
    k = nu + (1 if open_ else 0)
    fs = []
    for j in range(nv):
        for i in range(nu):
            q = i + 1 if open_ else (i + 1) % nu
            fs.append((j * k + i, j * k + q, (j + 1) * k + q, (j + 1) * k + i))
    if open_:
        m.faces(vs, fs, mat, soft=soft, double=True)
        return
    if caps[0]:
        fs.append(tuple(range(k)))
    if caps[1]:
        fs.append(tuple(range(nv * k, nv * k + k)))
    if all(caps):
        solid(m, vs, fs, mat, soft)
    else:
        m.faces(vs, fs, mat, soft=soft)


def bands(m, st, mats, n=12, p=2.2, gap=.0):
    """A handle through stations (y, z, half width, half depth), every stretch in its own color, each a little rounded"""
    for i in range(len(st) - 1):
        a, b = st[i], st[i + 1]
        mt = mats[i % len(mats)]
        rows = [(0, .93), (.22, 1.03), (.78, 1.03), (1, .93)]
        O = oval(1, 1, n, p)
        vs, fs = [], []
        for t, k in rows:
            y, z, w, h = [a[q] + (b[q] - a[q]) * t for q in range(4)]
            vs += [(u * w * k, y, z + v * h * k) for u, v in O]
        for j in range(3):
            fs += [(j * n + i2, j * n + (i2 + 1) % n, (j + 1) * n + (i2 + 1) % n, (j + 1) * n + i2) for i2 in range(n)]
        fs += [tuple(range(n)), tuple(range(3 * n, 4 * n))]
        solid(m, vs, fs, mt, 50)


def wheel(m, R, r, mat, hub, spokes=5, n=20, k=6, axis="x", curved=0., sr=.005, hr=.016, hw=.02):
    """A hand wheel round 0,0,0"""
    m.torus(0, 0, 0, R, r, mat, n=n, k=k, axis=axis)
    P = (lambda a, q, o=0: (o, q * cos(a), q * sin(a))) if axis == "x" else (lambda a, q, o=0: (q * cos(a), q * sin(a), o))
    for i in range(spokes):
        a = 2 * PI * i / spokes
        m.tube([P(a, hr * .6), P(a + curved * .7, R * .5), P(a, R)] if curved else [P(a, hr * .6), P(a, R)], sr, mat, n=5)
    m.lathe(*((-hw / 2, 0, 0) if axis == "x" else (0, 0, -hw / 2)), [(hr * .7, 0), (hr, hw * .15), (hr, hw * .85), (hr * .6, hw), (0, hw * 1.08)], hub, n=12, axis=axis)


TAU = 2 * PI
SILV = M("d6dbdd", .24, .6, edge="ffffff")
JAP = M("2c2740", .3, .15, edge="8f86b8", vary=.03)
GILT = M("e6b64e", .36, .5, edge="ffe9a8")
MAPLE = M("d69a52", .42, 0, vary=.16, scale=10, streak=.12, edge="ffe6b8")
PEWT = M("8f9aa6", .34, .5, edge="dfe8ee")
TOMATO = M("d8402f", .7, 0, vary=.06, edge="ff8a70")
LEAFG = M("4f8a4a", .7, 0, edge="8fc27f")


# ================================================================ Loose Threads: a harp whose strings are thread, run off nine cones and through the eye of a needle
SPECT = ["d93a3a", "ee7a2e", "f2bd34", "a9c23c", "3f9e56", "2fa3a6", "2f74c4", "6452b8", "c0479a"]
SP = [M(c, .62, 0, vary=.05, wear=.2, edge=None) for c in SPECT]
EY, EZ = .055, .372


def cone(m, a, d, r, L, mat, n=12, foot=True):
    """A cone of thread: its foot at a, it narrows along d"""
    with aim(m, a, Vector(a) + Vector(d)):
        if foot:
            m.lathe(0, 0, 0, [(0, -.012), (r * .3, -.012), (r * .36, -.008), (r * .52, -.006), (r * .56, -.001)], CREAM, n=8)
        m.lathe(0, 0, 0, [(r * .5, -.003), (r * .9, -.004), (r * 1.05, .001), (r * 1.02, .008), (r * .97, .016), (r * .8, L * .44), (r * .84, L * .49), (r * .56, L * .86), (r * .46, L * .92)], mat, n=n, soft=50)
        m.lathe(0, L * .9, 0, [(r * .4, 0), (r * .34, L * .1), (r * .4, L * .15), (0, L * .18)], CREAM, n=7)


def fan(i, r, s=None):
    """A place on the harp: cone i of nine, r from the eye. s: how far to the side"""
    a = math.radians(178 - 11.2 * i)
    x = (.027 if i % 2 else -.027) if s is None else s
    return Vector((x, EY + r * sin(a), EZ + r * cos(a)))


@fused("treadle+wiregun", muzzle=[0, EY, .585], R=dict(p=[0, -.075, -.008]), L=dict(p=[.012, -.052, .15]), mag=[.03, .235, .12], off=[.1, .12, -.05], act=[.075, .02, .235], turn=.04,
       junk=[[.03, .02, .07], [-.032, .02, .06], [-.03, .0, .2]], line="#ff8ac0",
       flash=dict(kind="ring", col="#ffd9f0", size=.3), fx=[dict(kind="spark", at=[0, EY, .57], when="fire", col="#fff0ff", n=3)])
def loose_threads(g):
    b = g.body
    RB = .232
    # the bow of the harp: bent maple, broad on the back, that rolls over at the top
    A = [fan(q, RB, 0) for q in [-1.6 + .5 * i for i in range(21)]]
    t0 = A[-1]
    A += [t0 + Vector((0, y, z)) for y, z in ((.004, .024), (-.002, .045), (-.02, .056), (-.038, .048), (-.042, .031), (-.03, .02), (-.018, .026))]
    strap(b, A, keys((0, .06), (.15, .1), (.68, .092), (.8, .06), (1, .03)), keys((0, .03), (.2, .013), (.75, .012), (1, .009)), MAPLE, side=X, k=8)
    # the sound box: one long casting of silver, fat over the hand, slim where it carries the needle
    def box(t):
        loft(t, [(0, .02, -.03, .016, .012), (0, .012, .0, .026, .03), (0, .006, .06, .03, .026), (0, .0, .14, .026, .02), (0, .004, .22, .02, .017), (0, .016, .285, .016, .014), (0, .02, .305, .011, .009)], None, n=14, p=2.6)
        loft(t, [(0, .01, .0, .02, .028), (0, -.03, -.005, .0165, .022)], None, n=12, p=2.4)

    def prongs(t):
        t.lathe(0, .012, .262, [(.0195, 0), (.0215, .004), (.0215, .012), (.017, .02), (.01, .024)], None, n=16, axis="z")
        for s in (-1, 1):
            # two prongs that the needle runs between
            loft(t, [(s * .008, .015, .28, .009, .01), (s * .03, .036, .33, .0085, .0085), (s * .036, EY, .39, .008, .008), (s * .021, EY, .445, .0075, .0075), (s * .012, EY, .462, .0075, .0095)], None, n=10)
        t.lathe(0, EY, .45, [(.017, 0), (.02, .004), (.02, .014), (.015, .02)], None, n=16, axis="z")
    cast(b, JAP, box, voxel=.0038, smooth=5, tris=850)
    cast(b, SILV, prongs, voxel=.0033, smooth=3, tris=950)
    # gilt lines along the lacquer
    for s in (-1, 1):
        b.tube(curve([(s * .0255, .012, .018), (s * .0302, .012, .05), (s * .0275, .008, .11), (s * .0235, .007, .16), (s * .021, .01, .2), (s * .0185, .014, .245)], 3), .0014, GILT, n=4)
        b.tube([(s * (.0255 + .0035 * cos(TAU * i / 12) * 0) , .011 + .0125 * sin(TAU * i / 12), .001 + .0125 * cos(TAU * i / 12)) for i in range(12)], .0016, GILT, n=4, closed=True)
    # nine cones on pegs, their threads through eyelets in the bow and on to the eye
    for i in range(9):
        a, c = fan(i, .322), fan(i, .24)
        d = (c - a).normalized()
        if i != 4:
            cone(b, a, d, .0345, .082, SP[i])
        q = fan(i, RB - .008)
        with aim(b, q, q + d):
            b.lathe(0, 0, 0, [(.0035, -.004), (.0085, -.002), (.0095, .001), (.007, .004), (.0035, .003)], SILV, n=9)
        b.rod(q, (0, EY + .0006 * (i - 4), EZ + .012), .0021, SP[i].but(rough=.5), 4)
    # what is left over hangs down in loops
    # grip: a bobbin turned long, wound in one color after the other
    st = [(-.03, -.006, .018, .024), (-.038, -.007, .0205, .0265), (-.056, -.0095, .0175, .023), (-.074, -.013, .0172, .0225), (-.092, -.0165, .0175, .023), (-.11, -.021, .019, .025), (-.119, -.023, .0215, .0275)]
    bands(b, st, [MAPLE, SP[8], SP[7], SP[6], SP[5], MAPLE], n=12)
    trigger(b, z=.045, y=-.014, mat=SP[0].but(rough=.3), guard=SILV, z1=.1, low=-.064)
    # a tomato for the pins below it
    with b.at(0, -.139, -.029, rx=.25):
        n, R = 16, .034
        f = lambda u, v: (R * (1 - .1 * abs(cos(3 * PI * 2 * u / 2)) ** 6) * sin(PI * v) * cos(TAU * u), -.024 * cos(PI * v) + .006 * abs(cos(PI * v)) ** 9 * (1 if v < .5 else -1), R * (1 - .1 * abs(cos(3 * PI * 2 * u / 2)) ** 6) * sin(PI * v) * sin(TAU * u))
        skin(b, lambda u, v: f(u, .04 + .92 * v), n, 7, TOMATO, soft=70)
        for i in range(3):
            a = 1.1 + i * 1.5
            p = Vector((.03 * cos(a), -.012, .03 * sin(a)))
            nail(b, p * 1.45, -p, .014, .0009, SILV, head=False, n=4)
            b.ball(*(p * 1.45), .0042, SP[(2, 5, 7)[i]], sub=1)
    # scroll pin and a heart let into the bow
    for s in (-1, 1):
        c = t0 + Vector((0, -.02, .036))
        boss(b, s * .017, c.y, c.z, [(.011, -.004), (.011, .002), (.007, .005), (0, .006)], SILV, s=s, n=12)
    # the middle cone comes off when new thread goes on
    a, c = fan(4, .322), fan(4, .24)
    d = (c - a).normalized()
    m = g.part("cone", tuple(a), dict(kind="drop", by=[-.06, .09, -.07]))
    cone(m, (0, 0, 0), d, .0345, .082, SP[4])
    # the needle: a long slot for all nine threads, then nothing but point
    q = g.part("needle", (0, EY, EZ), dict(kind="slide", by=[0, 0, .055], back=.09))
    q.tube([(0, .0085 * cos(TAU * i / 18) * (1 + .35 * cos(TAU * i / 18) ** 2 * 0), .036 * sin(TAU * i / 18) + .012) for i in range(18)], .0048, SILV, n=7, closed=True)
    q.lathe(0, 0, .042, [(.0052, 0), (.0078, .014), (.0082, .05), (.007, .1), (.0045, .145), (0, .176)], SILV, n=12, axis="z")
    # hand wheel with a red rim that pulls the thread through
    w = g.part("wheel", (.052, .012, .235), dict(kind="spin", axis="x", idle=.12, fire=3.5))
    wheel(w, .046, .0062, SP[0].but(rough=.3), SILV, spokes=5, n=22, k=6, curved=.9, sr=.0034, hr=.013, hw=.018)
    w.lathe(.004, .033, 0, [(.0045, 0), (.0045, .008), (.0085, .012), (.0095, .02), (.007, .028), (0, .03)], MAPLE, n=10, axis="x")
    b.cyl(.012, .012, .235, .0075, .036, SILV, n=10, axis="x")
    # loose ends
    t = g.part("ends", (0, -.004, .3), dict(kind="lag", axis="x", angle=.4))
    for k, (pts, i) in enumerate(((((0, .012, 0), (.004, -.03, .012), (.008, -.085, .0), (.0, -.1, .02), (-.006, -.075, .034), (.004, -.05, .02), (.01, -.09, .046), (.014, -.118, .05)), 0), (((0, .012, .01), (-.006, -.03, .03), (-.01, -.066, .03), (-.002, -.082, .046), (.004, -.06, .056), (-.006, -.044, .044), (-.012, -.1, .02)), 2), (((0, .012, -.01), (.0, -.024, -.012), (-.006, -.07, -.022), (.004, -.09, -.008), (.01, -.066, .0), (-.002, -.052, -.012), (.0, -.13, -.02)), 5))):
        t.tube(curve(pts, 3), .0026, SP[i], n=4)
    t.torus(0, .004, 0, .0125, .003, SILV, n=12, k=5, axis="y")
    # in the street: a great spool on four small ones, and a harp of five cones that turns on it
    t = g.loose("x_treadle")
    t.lathe(0, .1, 0, [(.29, 0), (.31, .012), (.31, .04), (.27, .06), (.16, .085)], MAPLE, n=18)
    for i in range(5):
        t.lathe(0, .175 + i * .082, 0, [(.165, 0), (.185, .015), (.185, .067), (.165, .082)], SP[(0, 2, 4, 6, 8)[i]], n=14)
    t.lathe(0, .58, 0, [(.16, 0), (.25, .03), (.27, .045), (.27, .07), (.25, .08), (.1, .082), (.1, .125), (0, .125)], MAPLE, n=18)
    for i in range(4):
        a = PI / 4 + i * PI / 2
        with t.at(.27 * cos(a), .065, .27 * sin(a), ry=PI / 2 - a):
            t.lathe(0, 0, -.05, [(.065, 0), (.065, .018), (.03, .03), (.03, .07), (.065, .082), (.065, .1), (0, .1)], JAP, n=10, axis="z")
    h = g.loose("x_tread_head")
    ey, ez = .2, .2

    def hf(i, r, s=None):
        a = math.radians(172 - 21 * i)
        return Vector(((.035 if i % 2 else -.035) if s is None else s, ey + r * sin(a), ez + r * cos(a)))
    loft(h, [(0, .03, -.24, .05, .03), (0, .03, 0, .06, .032), (0, .06, .14, .035, .03), (0, .15, .235, .025, .03), (0, .19, .25, .03, .03)], JAP, n=10, step=2)
    h.cyl(0, -.06, 0, .07, .1, JAP, n=12)
    h.rod((0, .03, -.24), (0, .285, -.3), .022, JAP, 8)
    h.cyl(0, .285, -.325, .02, .06, SILV, n=8, axis="z")
    strap(h, [hf(q, .33, 0) for q in [-1 + .7 * i for i in range(9)]], .12, .02, MAPLE, k=6)
    for i in range(5):
        a, c = hf(i, .47), hf(i, .34)
        cone(h, a, c - a, .062, .14, SP[(0, 2, 4, 6, 8)[i]], n=8)
        h.rod(c, (0, ey, ez), .005, SP[(0, 2, 4, 6, 8)[i]], 3)
    h.torus(0, ey, ez, .03, .01, SILV, n=12, k=4, axis="x")
    w = g.loose("x_tread_wheel")
    wheel(w, .115, .018, SP[0].but(rough=.3), SILV, spokes=5, n=16, k=5, axis="z", sr=.01, hr=.03, hw=.05)
    w.cyl(.085, 0, -.07, .016, .06, MAPLE, n=7, axis="z")
    n = g.loose("x_tread_needle")
    n.lathe(0, -.16, 0, [(0, 0), (.007, .05), (.01, .14), (.014, .17), (.014, .2), (0, .21)], SILV, n=7)
    n.lathe(0, .04, 0, [(.018, 0), (.024, .01), (.024, .06), (0, .07)], GILT, n=8)
    q = g.loose("x_peg")
    q.lathe(0, 0, 0, [(0, 0), (.018, .06), (.022, .4), (.022, .44)], SILV, n=7)
    q.lathe(0, .4, 0, [(.03, 0), (.075, .01), (.075, .03), (.045, .045), (.045, .1), (.075, .115), (.075, .135), (0, .145)], MAPLE, n=10)
    q.lathe(0, .44, 0, [(.045, 0), (.062, .012), (.062, .048), (.045, .06)], SP[8], n=10)
    for i in range(3):
        a = i * TAU / 3
        q.rod((0, .16, 0), (.13 * cos(a), 0, .13 * sin(a)), .013, JAP, 4)


# ================================================================ Bobbin: a giant bobbin of peacock wool between two dartboards, and a bowling lane under it for what falls out
PEA = M("127a92", .78, 0, vary=.1, scale=30, edge=None, wear=0)
PEA_L = M("2aa3b0", .78, 0, vary=.1, scale=30, edge=None, wear=0)
CHERRY = M("c12f3a", .32, .05, edge="ff9d92", vary=.03)
LANEW = M("ecc083", .34, 0, vary=.14, scale=12, streak=.12, edge="fff0cc")
CHALK = M("f3ead6", .4, 0, edge="ffffff", vary=.03)
BOARD = M("262a30", .7, 0, edge="59616b", vary=.04)
DGREEN = M("2f7d4f", .6, 0, edge="86c79d")
MUST = M("eaa92c", .8, 0, vary=.1, scale=30, wear=0)
CORAL = M("ee5f4a", .8, 0, vary=.1, scale=30, wear=0)


def dartboard(m, x, s, R):
    """The face of a dartboard on the end of the bobbin, at x, seen from side s"""
    P = lambda r, a: (x, r * sin(a), r * cos(a))
    N = 20
    for lo, hi, one, two in ((.0, .13, CORAL, CORAL), (.13, .52, BOARD, CHALK), (.52, .62, CHERRY, DGREEN), (.62, .84, BOARD, CHALK), (.84, .94, CHERRY, DGREEN)):
        for k, mt in enumerate((one, two)):
            vs, fs = [], []
            for i in range(k, N, 2):
                a, b = TAU * (i - .5) / N, TAU * (i + .5) / N
                n = len(vs)
                if lo == 0:
                    vs += [P(0, 0), P(hi * R, a), P(hi * R, b)]
                    fs.append((n, n + 1, n + 2) if s < 0 else (n, n + 2, n + 1))
                else:
                    vs += [P(lo * R, a), P(hi * R, a), P(hi * R, b), P(lo * R, b)]
                    fs.append((n, n + 1, n + 2, n + 3) if s < 0 else (n, n + 3, n + 2, n + 1))
            m.faces(vs, fs, mt)


def yarn(m, c, r, mat, light, n=11, sub=2, k=3, strands=3, seed=0):
    """A ball of wool: bands of thread laid round it every which way"""
    c = Vector(c)
    m.ball(*c, r * .95, mat, sub=sub, soft=120)
    dirs = [(.2, 1, .1), (1, .25, .35), (.3, -.2, 1), (-.8, .7, .5), (.6, .6, -.7)]
    for i, d in enumerate(dirs[seed % 2:seed % 2 + 4]):
        d = Vector(d).normalized()
        for j in range(strands):
            o = (j - (strands - 1) / 2) * .17
            with aim(m, c + d * r * o, c + d * (r * o + 1)):
                m.torus(0, 0, 0, r * math.sqrt(1 - o * o) * .955, r * .075, light if j % 2 else mat, n=n, k=k)


def pin(m, y, h, r, mat, stripe, n=16):
    """A bowling pin standing on y"""
    k = h / .115
    m.lathe(0, y, 0, [(0, 0), (r * .62, 0), (r * .7, .004 * k), (r * .93, .028 * k), (r, .046 * k), (r * .88, .066 * k), (r * .6, .085 * k)], mat, n=n, soft=70)
    m.lathe(0, y, 0, [(r * .6, .085 * k), (r * .54, .0895 * k)], stripe, n=n, soft=70)
    m.lathe(0, y, 0, [(r * .54, .0895 * k), (r * .52, .093 * k)], mat, n=n, soft=70)
    m.lathe(0, y, 0, [(r * .52, .093 * k), (r * .54, .0975 * k)], stripe, n=n, soft=70)
    m.lathe(0, y, 0, [(r * .54, .0975 * k), (r * .62, .11 * k), (r * .6, .12 * k), (r * .4, .13 * k), (0, .133 * k)], mat, n=n, soft=70)


@fused("kegler+treadle", muzzle=[0, .045, .56], R=dict(p=[0, -.09, -.008]), L=dict(p=[.03, -.075, .19]), mag=[.04, .07, .36], off=[.12, -.05, .2], act=[.165, .142, .045], turn=.055,
       junk=[[.05, -.0, -.085], [-.05, .0, -.085], [.06, .02, .31]], line="#4fd0dc",
       flash=dict(kind="spit", col="#ffe6c0", size=.35), fx=[dict(kind="spark", at=[0, .05, .5], when="fire", col="#8fe8ee", n=3)])
def bobbin(g):
    b = g.body
    CY, CZ, RD, W = .142, .045, .142, .098
    # the frame: a red casting that rises behind the bobbin, bends over it and ends in an eye ahead
    arch = [(-.028, -.035), (-.03, -.085), (.02, -.142), (.115, -.165), (.215, -.135), (.29, -.065), (.32, .03), (.312, .125), (.275, .205), (.232, .262)]
    pts = curve([(0, y, z) for y, z in arch], 3)

    def frame(t):
        strap(t, pts, keys((0, .06), (.3, .05), (1, .022)), keys((0, .05), (.4, .026), (1, .015)), None, side=X, k=10, sq=.6)
        loft(t, [(0, -.02, -.05, .03, .02), (0, -.026, 0, .034, .024), (0, -.034, .07, .045, .016), (0, -.03, .13, .05, .012)], None, n=14, p=2.8)
        t.lathe(0, -.062, -.008, [(.021, 0), (.024, .006), (.02, .02), (.024, .04)], None, n=16)
        for s in (-1, 1):
            strap(t, curve([(s * .02, .0, -.105), (s * .075, .0, -.115), (s * .122, .05, -.085), (s * .13, .1, -.03), (s * .13, CY, CZ)], 4), .024, .013, None, side=(0, -.6, 1), k=8)
            t.cyl(s * .13 - .009, CY, CZ, .02, .018, None, n=16, axis="x")
    cast(b, CHERRY, frame, voxel=.0042, smooth=5, tris=1450)
    e = Vector(pts[-1])
    ring(b, e + Vector((0, -.012, .011)), (0, -1, .9), .015, .0045, BRASS, n=14, k=6)
    for s in (-1, 1):
        boss(b, s * .139, CY, CZ, [(.0145, -.002), (.0145, .003), (.009, .007), (0, .008)], BRASS, s=s, n=12)
    # cream line along the arch
    for s in (-1, 1):
        n = len(pts)
        w = keys((0, .06), (.3, .05), (1, .022))
        b.tube([(s * (w(i / (n - 1)) / 2 + .0004), p[1], p[2]) for i, p in enumerate(pts) if 5 <= i <= n - 3], .0022, CHALK, n=4)
    # the lane: a chute of maple with red gutters that dips and lifts at the end like a jump
    L = curve([(0, -.012, .1), (0, -.03, .16), (0, -.052, .24), (0, -.05, .32), (0, -.022, .4), (0, .0, .435)], 3)
    sweep(b, L, [(-.045, -.006), (.045, -.006), (.045, .003), (.026, -.001), (-.026, -.001), (-.045, .003)], LANEW, soft=30)
    sweep(b, L, oval(.02, .012, 10), CHERRY, scale=lambda t: (1, 1.1 - .7 * t))
    for s in (-1, 1):
        rail = [(s * .052, y + .012 + .012 * sin(PI * i / (len(L) - 1)), z) for i, (x, y, z) in enumerate(L)]
        strap(b, rail, .034, .012, CHERRY, side=Y, k=8, sq=.7)
        b.tube([(x, y + .019, z) for x, y, z in rail], .0036, CHALK, n=5)
        b.ball(s * .052, rail[-1][1], rail[-1][2] + .003, .0135, BRASS, sub=1, s=(.8, 1.3, .7), soft=120)
    for k in range(3):
        z = .285 + k * .032
        y = -.0505 + .022 * max(0, (z - .27) / .09) ** 2
        b.faces([(-.012, y, z), (.012, y, z), (0, y + .002, z + .02)], [(0, 2, 1)], CHERRY)
    # grip: a bowling pin
    with b.at(0, 0, -.01, rx=.1):
        b.stack.append(b.stack[-1] @ Matrix.Diagonal((.9, 1, 1.12, 1)))
        pin(b, -.168, .135, .028, CHALK, CHERRY, n=14)
        b.stack.pop()
        b.lathe(0, -.17, -.0, [(0, -.002), (.017, -.002), (.0195, 0), (.0195, .004)], CHERRY, n=16)
    trigger(b, z=.045, y=-.036, mat=BRASS, guard=CHERRY, z1=.105, low=-.09)
    # yarn from the bobbin over the eye and down to the ball
    b.tube(curve([(.02, CY + .102, CZ + .02), (.01, CY + .118, CZ + .1), (0, .239, .262), (0, .2, .3), (0, .12, .345), (0, .07, .358)], 3), .0042, PEA_L, n=5)
    # the bobbin
    w = g.part("bobbin", (0, CY, CZ), dict(kind="spin", axis="x", idle=.05, fire=1.6))
    prof = [(.03, -W)]
    n = 6
    for i in range(n):
        x0 = -W + 2 * W * i / n
        d = 2 * W / n
        r = .1 + .006 * sin(PI * (i + .5) / n)
        prof += [(r - .007, x0 + .001), (r, x0 + d * .3), (r, x0 + d * .7), (r - .007, x0 + d - .001)]
    w.lathe(0, 0, 0, prof + [(.03, W)], PEA, n=18, axis="x", soft=60)
    for q in range(5):
        a0 = q * 1.31
        w.tube([((-1) ** q * (W * .92) * (2 * i / 11 - 1), .108 * sin(a0 + 2.4 * i / 11), .108 * cos(a0 + 2.4 * i / 11)) for i in range(12)], .0052, PEA_L, n=4)
    for s in (-1, 1):
        x = s * (W + .001)
        w.lathe(x if s > 0 else x, 0, 0, [(.02, -.0), (RD * .97, 0), (RD, .004 * s), (RD, .014 * s), (RD * .975, .0175 * s), (RD * .95, .0175 * s), (RD * .94, .0155 * s), (.0, .0155 * s)][::s], LANEW, n=22, axis="x")
        dartboard(w, x + s * .0163, s, RD)
        w.lathe(x + s * .0155, 0, 0, [(.0225, 0), (.0225, .004 * s), (.018, .008 * s), (0, .009 * s)][::s], BRASS, n=14, axis="x")
    # the axle goes on through the yoke: a crank on the holder's side, on the other a dart, dead center
    w.cyl(W + .01, 0, 0, .006, .05, BRASS, n=8, axis="x")
    strap(w, [(W + .053, -.012, 0), (W + .055, .02, 0), (W + .053, .062, 0)], .017, .007, BRASS, side=Z, k=6)
    w.lathe(W + .054, .055, 0, [(.005, 0), (.005, .006), (.0095, .01), (.0115, .022), (.008, .034), (0, .037)], CHALK, n=10, axis="x")
    with aim(w, (-W - .03, 0, 0), (-W - 1, .1, 0)):
        w.lathe(0, 0, 0, [(.002, 0), (.002, .02), (.006, .024), (.0065, .044), (.003, .05), (.003, .078)], BRASS, n=7)
        for i in range(2):
            w.box(0, .06, 0, .032, .026, .0014, CORAL, bev=0, ry=i * PI / 2)
    # the ball at the end of the lane, two knitting needles through it
    q = g.part("ball", (0, .022, .368), dict(kind="slide", by=[0, .012, .06], back=.12, also=dict(kind="drop", by=[0, .08, .12])))
    yarn(q, (0, 0, 0), .052, PEA, PEA_L)
    for s in (-1, 1):
        a, c = Vector((s * .045, .055, -.075)), Vector((-s * .026, .005, .2))
        with aim(q, a, c) as l:
            q.lathe(0, 0, 0, [(0, -.012), (.0085, -.008), (.0095, 0), (.0085, .006), (.0042, .008)], CORAL if s > 0 else MUST, n=10)
            q.lathe(0, .006, 0, [(.0042, 0), (.0042, l - .04), (.0015, l - .012), (0, l - .008)], CHALK, n=8)
    # one more waits higher up the lane
    yarn(b, (0, -.008, .245), .04, CORAL, MUST, strands=2, n=10, sub=1, seed=1)
    # in the street: three pins carry a round of lane, the bobbin turns on it
    t = g.loose("x_treadle")
    for i in range(3):
        a = PI / 2 + i * TAU / 3
        with t.at(.17 * cos(a), 0, .17 * sin(a)):
            pin(t, 0, .535, .105, CHALK, CHERRY, n=10)
    t.lathe(0, .61, 0, [(0, 0), (.29, 0), (.31, .015), (.31, .05), (.29, .062)], CHERRY, n=18)
    t.lathe(0, .672, 0, [(.29, 0), (.285, .006), (.09, .006), (.09, .05), (0, .05)], LANEW, n=18)
    h = g.loose("x_tread_head")
    strap(h, curve([(0, .0, .22), (0, -.01, 0), (0, .03, -.2), (0, .2, -.28), (0, .4, -.19), (0, .46, .0), (0, .4, .17), (0, .3, .25)], 3), .09, .04, CHERRY, k=8)
    h.lathe(-.15, .21, 0, [(.13, 0), (.15, .02), (.15, .28), (.13, .3)], PEA, n=14, axis="x", soft=40)
    for q in range(3):
        h.tube([(.14 * (2 * i / 7 - 1) * (-1) ** q, .21 + .155 * sin(q * 2 + .5 * i), .155 * cos(q * 2 + .5 * i)) for i in range(8)], .011, PEA_L, n=3)
    for s in (-1, 1):
        h.cyl(s * .16 - .012, .21, 0, .2, .024, LANEW, n=18, axis="x")
        with h.at(0, .21, 0):
            dartboard(h, s * .174, s, .195)
        h.cyl(s * .18 - .012, .21, 0, .03, .024, BRASS, n=8, axis="x")
    h.torus(0, .285, .243, .04, .012, BRASS, n=10, k=4)
    h.cyl(0, -.06, 0, .075, .06, CHERRY, n=12)
    h.cyl(0, .285, -.32, .022, .08, BRASS, n=8, axis="z")
    w = g.loose("x_tread_wheel")
    w.lathe(0, 0, -.02, [(0, 0), (.022, .0), (.03, .008), (.105, .008), (.12, .013), (.12, .03), (.105, .035), (0, .035)], CHERRY, n=16, axis="z")
    w.cyl(.075, 0, -.06, .016, .05, CHALK, n=8, axis="z")
    for i in range(6):
        a = i * TAU / 6
        w.cyl(.06 * cos(a + .5), .06 * sin(a + .5), -.0135, .017, .031, CHALK, n=8, axis="z")
    n = g.loose("x_tread_needle")
    n.lathe(0, -.16, 0, [(0, 0), (.009, .06), (.012, .2), (.012, .26)], CHALK, n=7)
    n.ball(0, .11, 0, .03, CORAL, sub=1)
    q = g.loose("x_ball")
    yarn(q, (0, 0, 0), .295, PEA, PEA_L, n=16, k=3, strands=2)
    for x, y in ((-.075, .0), (.075, .0), (0, -.12)):
        d = Vector((x, .25, y)).normalized()
        with aim(q, d * .275, d):
            q.lathe(0, 0, 0, [(.048, 0), (.048, .035), (.036, .038), (.034, .03), (0, .03)], CHALK, n=9)
            q.cyl(0, .0305, 0, .034, .002, HOLE, n=9)


# ================================================================ Drawstring: a sailor's kit bag whose mouth is drawn shut by the rope of the harpoon in it
CANVAS = M("e9dcbc", .82, 0, vary=.07, scale=22, edge=None, wear=0)
NAVYC = M("2c4a78", .8, 0, vary=.07, scale=22, edge=None, wear=0)
DARK = Mat("1a1a20", .95, wear=0, dirt=0, vary=0)
MANILA = M("d9a650", .8, 0, vary=.1, scale=30, edge=None, wear=0)
LEATH = M("a5432f", .55, 0, vary=.08, scale=14, edge="e08a66")
TEAK = M("9a5a30", .45, 0, vary=.18, scale=10, streak=.2, edge="d99a62")
BRZ = M("e6b652", .4, .38, edge="ffe5a6")
REDT = M("dd3d33", .7, 0, vary=.03)


def rope(m, path, r, mat, twist=26., closed=False):
    """Rope with three strands that turn round each other"""
    P = [Vector(p) for p in path]
    k, N, L = 6, len(P), 0.
    rows, prev = [], None
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)] if not closed else P[i - 1], P[(i + 1) % N] if closed else P[min(N - 1, i + 1)]
        t = (b - a).normalized()
        if prev is None:
            ref = Y if abs(t.y) < .9 else X
            u = t.cross(ref).normalized()
        else:
            u = (prev - t * prev.dot(t)).normalized()
        prev = u
        w = t.cross(u)
        if i:
            L += (p - P[i - 1]).length
        q = L * twist
        rows.append([tuple(p + (u * cos(q + TAU * j / k) + w * sin(q + TAU * j / k)) * r * (1.14 if j % 2 else .8)) for j in range(k)])
    vs = [v for a in rows for v in a]
    fs = [(i * k + j, i * k + (j + 1) % k, (i + 1) % N * k + (j + 1) % k, (i + 1) % N * k + j) for i in range(N if closed else N - 1) for j in range(k)]
    if not closed:
        fs += [tuple(range(k)), tuple(range((N - 1) * k, N * k))]
    solid(m, vs, fs, mat, 30)


def even(path, step):
    """The same way, in steps of one length"""
    P = [Vector(p) for p in path]
    out, left = [P[0]], step
    for a, b in zip(P, P[1:]):
        d = (b - a).length
        while left <= d:
            out.append(a + (b - a) * left / d)
            left += step
        left -= d
    return out + [P[-1]]


def ship_wheel(m, R, rim, brass, n=8, s=1):
    """A ship's wheel round 0,0,0 on an axle that lies across"""
    m.lathe(-.006, 0, 0, [(R * .76, 0), (R, .0), (R, .012), (R * .76, .012), (R * .76, 0)], rim, n=18, axis="x")
    m.lathe(-.0075, 0, 0, [(R * .84, 0), (R * .9, 0), (R * .9, .015), (R * .84, .015), (R * .84, 0)], brass, n=18, axis="x")
    m.lathe(-.012, 0, 0, [(R * .2, 0), (R * .26, .003), (R * .26, .02), (R * .18, .024), (0, .026)], brass, n=12, axis="x")
    for i in range(n):
        a = TAU * i / n
        with aim(m, (0, 0, 0), (0, sin(a), cos(a))):
            m.lathe(0, 0, 0, [(R * .06, R * .2), (R * .06, R * .76), (R * .05, R * 1.02), (R * .09, R * 1.2), (R * .07, R * 1.38), (0, R * 1.42)], rim, n=5, soft=70)


@fused("harpoon+treadle", muzzle=[0, .082, .56], R=dict(p=[0, -.08, -.008]), L=dict(p=[.02, -.075, .18]), mag=[.03, .11, .3], off=[.1, .04, .3], act=[.15, .075, .045], turn=.065,
       junk=[[.07, .15, -.06], [-.085, .12, .03], [-.075, .13, -.11]], line="#ffd27a",
       flash=dict(kind="ring", col="#fff0cf", size=.4), fx=[dict(kind="smoke", at=[0, .085, .3], when="fire", col="#efe6cf", n=2)])
def drawstring(g):
    b = g.body
    BY = .1

    def rad(z):
        """How thick the bag is at z"""
        t = (z + .19) / .4
        return .108 * (1 - max(0, (abs(t - .42) - .3) / .62) ** 1.7) if t < .72 else .108 * (.965 - .67 * keys((0, 0), (1, 1))((t - .72) / .28))

    def bag(u, z):
        a = TAU * u
        t = max(0, (z - .06) / .15)
        r = rad(z) * (1 + .1 * t * cos(10 * a) + .02 * sin(3 * a + 30 * z) + .018 * sin(5 * a - 44 * z + 1))
        sag = -.008 * sin(PI * min(1, max(0, (z + .19) / .4)))
        return (r * cos(a), BY + sag + r * sin(a) * .97, z)
    for z0, z1, n, mt in ((-.19, -.13, 2, NAVYC), (-.13, -.045, 2, CANVAS), (-.045, -.02, 1, NAVYC), (-.02, .0, 1, CANVAS), (.0, .025, 1, NAVYC), (.025, .21, 6, CANVAS)):
        skin(b, lambda u, v: bag(u, z0 + (z1 - z0) * v), 40 if z0 > .02 else 22, n, mt, caps=(z0 < -.18, 0), soft=75)
    # the bottom of the bag: a round of leather, sewn on, with an iron ring for the rope
    b.lathe(0, BY, -.198, [(0, 0), (.066, 0), (.076, .004), (.079, .012), (.07, .016)], LEATH, n=24, axis="z")
    for i in range(16):
        a = TAU * (i + .5) / 16
        b.box(.066 * cos(a), BY + .066 * sin(a), -.1985, .009, .0025, .002, CANVAS, bev=0, rz=a)
    # the seam along the side, sewn in red; and a patch
    for s in (1, -1):
        for i in range(8):
            z = -.112 + i * .034
            if s > 0 and -.03 < z < .11:
                continue
            for v in (0, 1):
                p, q = Vector(bag((.1 if v else .055) if s > 0 else (.4 if v else .445), z)), Vector(bag((.055 if v else .1) if s > 0 else (.445 if v else .4), z + .018))
                n = Vector((p.x, p.y - BY, 0)).normalized() * .0018
                b.rod(p + n, q + n, .0027, REDT, 4)

    # the frame: a great brass cleat below the bag, its horns fore and aft, that the hands and the rope go round
    def frame(t):
        loft(t, [(0, -.026, -.17, .008, .007), (0, -.018, -.12, .02, .013), (0, -.026, -.04, .028, .018), (0, -.036, .02, .026, .018), (0, -.05, .1, .022, .014), (0, -.052, .2, .022, .013), (0, -.042, .29, .017, .011), (0, -.018, .36, .011, .009), (0, -.006, .385, .012, .011)], None, n=14, p=2.4)
        loft(t, [(0, -.03, -.01, .021, .026), (0, -.05, -.008, .017, .022), (0, -.066, -.01, .0155, .021)], None, n=12)
        for z, y in ((-.09, .03), (.12, .035)):
            loft(t, [(0, -.04, z, .02, .03), (0, y - .035, z, .024, .034), (0, y - .0, z, .04, .03)], None, n=12)
    cast(b, BRZ, frame, voxel=.0044, smooth=5, tris=840)
    # two leather straps round the bag
    for z in (-.09, .115):
        R0 = [Vector(bag(i / 26, z)) for i in range(26)]
        c = Vector((0, BY - .006, z))
        o = [c + (p - c) * 1.035 for p in R0]
        strap(b, [tuple(p) for p in o + [o[0]]], .019, .005, LEATH, side=Z, k=6)
        p = c + (Vector(bag(.2, z)) - c) * 1.05
        with aim(b, p, p + (p - c)):
            b.torus(0, 0, 0, .0125, .0025, BRZ, n=4 * 2, k=4)
            b.box(0, -.001, 0, .003, .003, .024, BRZ, bev=0)
    # grip: a sailmaker's palm rolled round a handle, laced up the front
    g_ = [(-.004, -.058, .0175, .0235), (-.008, -.085, .0195, .0255), (-.016, -.112, .0185, .0245), (-.024, -.14, .02, .027)]
    side_loft(b, line([(z, y) for z, y, _, _ in g_], 3), oval(1, 1, 12, 2.4), LEATH, size=lambda t: tuple(g_[min(3, round(t * 3))][2:]))
    for i in range(4):
        y = -.068 - i * .018
        z = .0215 - (i * .018) * .28
        for s in (-1, 1):
            b.rod((-s * .009, y, z - .002), (s * .009, y - .012, z - .005), .0021, MANILA, 4)
    b.lathe(0, -.149, -.0265, [(0, -.004), (.016, -.004), (.021, 0), (.022, .006), (.019, .012)], BRZ, n=14)
    trigger(b, z=.045, y=-.046, mat=BRZ, guard=None)
    side_loft(b, line([(.108, -.056), (.108, -.078), (.09, -.098), (.06, -.102), (.03, -.094), (.016, -.082)], 3), oval(.0062, .0034, 6), BRZ)
    # rope round the cleat, for the other hand
    for i in range(5):
        z = .15 + i * .017
        rope(b, [(.0275 * cos(a), -.0515 + (.021) * sin(a) + .0, z + .017 * a / TAU) for a in [TAU * j / 10 for j in range(11)]], .0092, MANILA, twist=30)
    # the drawstring: three turns round the neck, a strap over the back to the bottom of the bag, two ends with toggles
    NZ = .212
    for i, r in enumerate((.041, .043, .041)):
        rope(b, [(r * cos(TAU * j / 15), BY + r * sin(TAU * j / 15), NZ - .013 + i * .0135) for j in range(15)], .008, MANILA, twist=29, closed=True)
    top = curve([(0, BY + .038, NZ), (0, BY + .09, NZ - .002), (0, BY + .16, NZ - .07), (0, BY + .182, NZ - .19), (0, BY + .145, NZ - .32), (0, BY + .08, NZ - .405), (0, BY + .012, NZ - .425)], 8)
    rope(b, even(top, .015), .0098, MANILA, twist=38)
    b.torus(0, BY, -.206, .02, .0052, BRZ, n=14, k=6, axis="z")
    b.ball(0, BY + .012, -.214, .0165, MANILA, sub=1, s=(1, .9, .9))
    # the ship's wheel that draws the rope in
    b.cyl(.075, .075, .045, .013, .05, BRZ, n=12, axis="x")
    w = g.part("wheel", (.134, .075, .045), dict(kind="spin", axis="x", idle=0, fire=1.2))
    ship_wheel(w, .058, TEAK, BRZ)
    # the mouth: gathered canvas that opens like a flower and breathes
    m = g.part("mouth", (0, BY, NZ + .01), dict(kind="beat", size=.09))

    def petal(u, v, k=0.):
        a = TAU * u
        r = (.034 + .07 * v ** .8) * (1 + (.09 + .05 * v) * cos(9 * a)) - k
        return (r * cos(a), r * sin(a), .005 + .078 * v - .026 * v * v + .009 * v * cos(9 * a + PI))
    N = 45
    for v0, v1, n, mt in ((0, .72, 3, CANVAS), (.72, 1, 1, NAVYC)):
        skin(m, lambda u, v: petal(u, v0 + (v1 - v0) * v), N, n, mt, caps=(0, 0), soft=60)
    vs = [petal(i / N, j / 2, .0035) for j in range(3) for i in range(N)]
    m.faces(vs, [(j * N + i, (j + 1) * N + i, (j + 1) * N + (i + 1) % N, j * N + (i + 1) % N) for j in range(2) for i in range(N)], CANVAS.but(color="b9a988"), soft=60)
    m.faces([petal(i / N, 1.0, k) for k in (0, .0035) for i in range(N)], [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)], NAVYC)
    m.cyl(0, 0, .004, .034, .004, DARK, n=16, axis="z")
    for i in range(9):
        u = i / 9
        p, q = Vector(petal(u, .5)), Vector(petal(u, .6))
        d = (q - p).normalized()
        o = Vector((cos(TAU * u), sin(TAU * u), 0))
        nrm = (o - d * o.dot(d)).normalized()
        with aim(m, p + nrm * .0012, p + nrm):
            m.torus(0, 0, 0, .0072, .0024, BRZ, n=8, k=3)
            m.cyl(0, -.0005, 0, .006, .001, DARK, n=8)
    # the harpoon: a sail needle as long as an arm, with the barbs of a whaler
    q = g.part("harpoon", (0, BY - .008, .24), dict(kind="slide", by=[0, 0, .075], back=.16, also=dict(kind="drop", by=[0, 0, .2])))
    q.lathe(0, 0, -.03, [(.0085, 0), (.0095, .05), (.0088, .16), (.0075, .2)], STEEL, n=12, axis="z")
    q.prism([(.105, 0), (.112, .012), (.13, .016), (.15, .012), (.157, 0), (.15, -.012), (.13, -.016), (.112, -.012)], .012, STEEL, axis="x", bev=.003)
    q.cyl(-.0068, 0, .131, .0068, .0136, HOLE, n=10, axis="x")
    H = [(.33, .0), (.268, .021), (.21, .037), (.192, .049), (.196, .024), (.186, .008)]
    q.prism(H + [(z, -y) for z, y in H[::-1][:-1]], .011, NICKEL, axis="x", bev=.0042)
    q.lathe(0, 0, .158, [(.0085, 0), (.013, .004), (.013, .012), (.009, .016), (.008, .05), (.0, .13)], NICKEL, n=10, axis="z")
    # red thread through its eye, that trails back to the bag
    q.tube(curve([(.0, .0, .131), (.018, -.004, .128), (.034, -.026, .1), (.03, -.05, .06), (.012, -.04, .02), (.0, -.02, -.01)], 4), .0038, REDT, n=5)
    q.tube(curve([(.0, .0, .131), (-.016, .006, .13), (-.022, -.012, .124), (-.012, -.02, .134), (-.02, -.045, .14)], 3), .0038, REDT, n=5)
    # two ends of rope hang from the neck
    e = g.part("ends", (0, BY - .046, NZ), dict(kind="lag", axis="x", angle=.35))
    for s, l in ((-1, .085), (1, .06)):
        P = curve([(s * .008, .008, .0), (s * .03, -.012, .012), (s * .042, -.04, .012), (s * .045, -l - .005, .008)], 3)
        rope(e, P, .0068, MANILA, twist=30)
        e.lathe(s * .045, -l - .028, .008, [(0, 0), (.009, .002), (.012, .011), (.009, .022), (.005, .025)], TEAK, n=10)
    # in the street: a coil of rope for a foot, on it a bag with a wheel at its bottom
    t = g.loose("x_treadle")
    for i in range(5):
        r = .27 - .035 * abs(i - .6)
        rope(t, [(r * cos(TAU * j / 14), .05 + i * .092, r * sin(TAU * j / 14)) for j in range(14)], .056, MANILA, twist=4.2, closed=True)
    t.lathe(0, .44, 0, [(.21, 0), (.26, .05), (.27, .18), (.275, .235), (.255, .235)], TEAK, n=16)
    for y in (.5, .61):
        t.lathe(0, y, 0, [(.262, 0), (.28, .004), (.28, .034), (.262, .038)], BRZ, n=16)
    t.lathe(0, .66, 0, [(.262, .014), (.262, .02), (.1, .03), (.1, .07), (0, .07)], TEAK, n=16)
    h = g.loose("x_tread_head")
    S = Vector((0, .225, 0))
    prof = [(.0, -.29), (.12, -.29), (.165, -.27), (.175, -.2), (.18, -.1), (.175, .0), (.14, .08), (.06, .15)]
    for i0, i1, mt in ((0, 3, NAVYC), (3, 5, CANVAS), (5, 7, NAVYC), (6, 8, CANVAS)):
        h.lathe(0, S.y, 0, prof[i0:i1 + 1 if i1 < 7 else 8], mt, n=16, axis="z")
    rope(h, [(.068 * cos(TAU * j / 10), S.y + .068 * sin(TAU * j / 10), .152) for j in range(10)], .02, MANILA, twist=12, closed=True)
    skin(h, lambda u, v: ((.055 + .1 * v) * (1 + .14 * v * cos(8 * TAU * u)) * cos(TAU * u), S.y + (.055 + .1 * v) * (1 + .14 * v * cos(8 * TAU * u)) * sin(TAU * u), .16 + .075 * v), 32, 1, CANVAS, open_=True)
    rope(h, even(curve([(0, S.y + .05, .15), (0, S.y + .25, .08), (0, S.y + .27, -.12), (0, S.y + .1, -.3)], 5), .03), .02, MANILA, twist=24)
    loft(h, [(0, .05, -.24, .03, .02), (0, .02, -.1, .05, .03), (0, .0, .1, .045, .025), (0, .05, .26, .02, .02)], BRZ, n=8, step=2)
    h.cyl(0, -.06, 0, .06, .07, BRZ, n=10)
    h.cyl(0, .285, -.33, .02, .06, BRZ, n=8, axis="z")
    w = g.loose("x_tread_wheel")
    with w.at(ry=PI / 2):
        ship_wheel(w, .1, TEAK, BRZ, n=6)
    n = g.loose("x_tread_needle")
    n.prism([(0, -.17), (.03, -.1), (.012, -.105), (.01, .1), (-.01, .1), (-.012, -.105), (-.03, -.1)], .014, NICKEL, axis="z", bev=.003)
    n.torus(0, .1, 0, .022, .008, REDT, n=8, k=4, axis="z")
    x = g.loose("x_harpoon")
    x.cyl(0, 0, -.4, .02, .62, TEAK, n=8, axis="z", r2=.015)
    x.prism([(.5, 0), (.4, .035), (.3, .062), (.26, .085), (.265, .04), (.22, .014), (.22, -.014), (.265, -.04), (.26, -.085), (.3, -.062), (.4, -.035)], .018, NICKEL, axis="x", bev=.006)
    x.lathe(0, 0, .17, [(.018, 0), (.026, .008), (.026, .028), (.018, .04), (0, .16)], BRZ, n=8, axis="z")
    x.torus(0, 0, -.41, .03, .011, BRZ, n=10, k=4, axis="x")
    for k in range(3):
        x.torus(0, 0, -.3 + k * .026, .021, .013, REDT, n=8, k=3, axis="z")


# ================================================================ Laundry Day: a copper boiler that foams over, a mangle, and a sheet that comes flying out between the rollers
COPR = M("db8350", .36, .42, edge="ffd0ae", vary=.06)
COPR_D = M("a9572f", .42, .4, edge="efa27a")
ENAM = M("f0f1ea", .28, 0, edge="ffffff", vary=.03)
TICK = M("2f62ad", .72, 0, edge=None, wear=0, vary=.04)
LINEN = M("f6f2e6", .78, 0, edge=None, wear=0, vary=.03)
BEECH = M("dfb27a", .55, 0, vary=.14, scale=12, streak=.12, edge="ffe2b6")
SOAP = [Mat(c, .08, .0, glow=.12, wear=0, dirt=0, vary=.02, ao=.45) for c in ("d5effa", "f3e6fb", "e6fbf3")]


def cog(m, x, r, n, th, mat, hole=.3):
    o = []
    for i in range(n):
        for da, k in ((0, .84), (.18, 1), (.5, 1), (.68, .84)):
            a = TAU * (i + da) / n
            o.append((r * k * cos(a), r * k * sin(a)))
    m.prism(o, th, mat, x=x, axis="x", bev=0)


def foam(m, balls, n=10):
    for i, (x, y, z, r) in enumerate(balls):
        k = n if r > .017 else 7
        q = 3 if r > .017 else 2
        m.lathe(x, y, z, [(r * sin(PI * j / (2 * q)), -r * cos(PI * j / (2 * q))) for j in range(1 if q == 3 else 0, 2 * q + 1)], SOAP[i % 3], n=k, soft=120)


@fused("hose+treadle", muzzle=[0, -.012, .5], R=dict(p=[0, -.09, -.006]), L=dict(p=[.02, -.075, .15]), mag=[.03, .22, .02], off=[.12, .16, -.05], act=[.175, .068, .2], turn=.07,
       junk=[[-.09, .1, .03], [.03, .055, -.09], [-.03, .055, -.09]], line="#bfe9ff",
       flash=dict(kind="spit", col="#dff6ff", size=.5),
       fx=[dict(kind="steam", at=[.0, .2, -.02], when="always", col="#f2fbff", n=2), dict(kind="drip", at=[0, .03, .215], when="fire", col="#cfeeff", n=5), dict(kind="steam", at=[0, .1, .26], when="fire", col="#ffffff", n=3)])
def laundry_day(g):
    b = g.body
    PZ, RZ, Y1, Y2, RR = .0, .2, .056, .118, .0295
    # the boiler: beaten copper, a rolled rim, two hoops with rivets
    b.lathe(0, 0, PZ, [(.05, -.02), (.08, -.011), (.093, .006), (.0965, .025), (.0965, .051), (.0995, .052), (.0995, .06), (.0965, .061), (.096, .111), (.099, .112), (.099, .12), (.0955, .121), (.095, .145), (.1, .152), (.096, .16), (.09, .154), (.09, .14)], COPR, n=22)
    b.cyl(0, .14, PZ, .09, .002, SOAP[0], n=12)
    for i in range(10):
        a = TAU * (i + .5) / 10
        for y in (.056, .116):
            with aim(b, (.0982 * cos(a), y, PZ + .0982 * sin(a)), (cos(a) * 9, y, 9 * sin(a))):
                b.lathe(0, 0, 0, [(.0052, 0), (0, .0042)], COPR_D, n=7)
    for s in (-1, 1):
        # ears of enamel
        c = PZ - .062
        with b.at(s * .076, .1, c, ry=0):
            b.tube(curve([(0, .018, 0), (s * .028, .022, -.022), (s * .032, .0, -.027), (s * .028, -.022, -.022), (0, -.018, 0)], 3), .0062, ENAM, n=6)
            for y in (-.018, .018):
                b.ball(0, y, 0, .0105, COPR_D, sub=1)
    # a gauge on the back that says how hot it is
    with b.at(0, .088, PZ - .096):
        b.lathe(0, 0, .004, [(.024, 0), (.024, -.012), (.02, -.0145)], COPR_D, n=18, axis="z")
        b.cyl(0, 0, -.0085, .0205, .002, ENAM, n=18, axis="z")
        b.beam((0, 0, -.0095), (.011, .011, -.0095), .003, .0015, CHERRY, bev=0)

    # one casting of white enamel carries the boiler and the mangle
    def frame(t):
        loft(t, [(0, -.024, -.085, .02, .008), (0, -.028, -.04, .034, .014), (0, -.034, .02, .033, .018), (0, -.036, .08, .026, .017), (0, -.046, .15, .021, .018), (0, -.05, .2, .024, .016)], None, n=14)
        t.lathe(0, -.03, PZ, [(.045, 0), (.062, .012), (.066, .022)], None, n=20)
        loft(t, [(0, -.03, 0, .021, .027), (0, -.05, -.002, .017, .022), (0, -.062, -.004, .016, .02)], None, n=12)
        for s in (-1, 1):
            loft(t, [(s * .0, -.05, RZ, .02, .012), (s * .06, -.05, RZ, .02, .012), (s * .102, -.036, RZ, .013, .016)], None, n=10)
    cast(b, ENAM, frame, voxel=.0044, smooth=5, tris=700)
    # its cheeks: iron with a window in each, painted blue on the edge
    OUT = [(-.036, -.05), (.036, -.05), (.04, -.035), (.029, .0), (.034, .06), (.036, .12), (.031, .158), (.016, .178), (0, .183), (-.016, .178), (-.031, .158), (-.036, .12), (-.034, .06), (-.029, .0), (-.04, -.035)]
    for s in (-1, 1):
        cut(b, ENAM, lambda t: plate(t, [(RZ + z, y) for z, y in OUT], .013, ENAM, x=s * .1, bev=0, n=1),
            lambda t: [t.prism([(RZ + z, y) for z, y in ((-.018, -.03), (.018, -.03), (.013, .005), (.0, .014), (-.013, .005))], .05, ENAM, x=s * .1, axis="x", bev=0)], bev=.0025)
        for y in (Y1, Y2):
            boss(b, s * .106, y, RZ, [(.02, -.002), (.02, .004), (.013, .007), (0, .0075)], TICK, s=s, n=11)
        screw(b, (s * .1065, -.036, RZ + .027), (s, 0, 0), .005, STEEL)
    # leaf spring and pressing screw across the top
    strap(b, curve([(-.1, .168, RZ), (-.05, .177, RZ), (0, .181, RZ), (.05, .177, RZ), (.1, .168, RZ)], 3), .026, .007, STEEL, side=Z, k=6)
    b.cyl(0, .168, RZ, .0085, .035, STEEL, n=8)
    b.lathe(0, .2, RZ, [(.012, 0), (.018, .003), (.018, .009), (.01, .013)], TICK, n=12)
    for i in range(3):
        a = i * TAU / 3 + .5
        b.rod((0, .206, RZ), (.03 * cos(a), .206, RZ + .03 * sin(a)), .0036, STEEL, 6)
        b.ball(.031 * cos(a), .206, RZ + .031 * sin(a), .0068, TICK, sub=1)
    # tray that catches what is wrung out, and the nozzle it runs to
    TR = [(-.088, .02), (-.086, -.002), (-.06, -.02), (0, -.026), (.06, -.02), (.086, -.002), (.088, .02), (.083, .02), (.08, .001), (.056, -.014), (0, -.019), (-.056, -.014), (-.08, .001), (-.083, .02)]
    st = [(.158, 1, 0), (.24, 1, 0), (.27, .82, .0), (.3, .5, .002), (.325, .3, .006), (.345, .22, .009)]
    vs, fs = [], []
    K = len(TR)
    for z, k, dy in st:
        q = min(1, k * 1.25)
        vs += [(x * k, -.012 + (y + .012) * (q if y < 0 else q * .9) + dy * 0, z) for x, y in TR]
    for i in range(len(st) - 1):
        for j in range(K):
            fs.append((i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j))
    fs += [tuple(range(K)), tuple(range((len(st) - 1) * K, len(st) * K))]
    solid(b, vs, fs, COPR, 40)
    b.box(0, -.032, .159, .15, .045, .004, COPR, bev=.001)
    b.lathe(0, -.012, .315, [(.0, .0), (.024, .0), (.027, .006), (.027, .014), (.0215, .02), (.0195, .05), (.0155, .11), (.0135, .145), (.0175, .15), (.0185, .157), (.017, .166), (.012, .166), (.01, .15), (0, .15)], COPR, n=16, axis="z")
    for z, r in ((.337, .0235), (.42, .0185)):
        b.lathe(0, -.012, z - .004, [(r - .003, 0), (r + .003, .001), (r + .003, .007), (r - .003, .008)], COPR_D, n=16, axis="z")
    b.box(0, .005, .378, .007, .022, .012, COPR_D, bev=.002)
    b.beam((-.02, .029, .378), (.02, .029, .378), .009, .0055, TICK, bev=.002)
    # soap suds that lift the lid and run down the side
    FO = [(.05, .162, -.055, .027), (.078, .158, -.02, .024), (.06, .168, .03, .03), (.02, .165, .072, .026), (-.03, .166, .066, .029), (-.07, .16, .03, .025), (-.074, .16, -.025, .026), (-.04, .162, -.066, .027), (.005, .164, -.08, .024),
          (.09, .135, .03, .02), (.1, .112, .022, .0155), (.105, .09, .03, .0105), (-.055, .15, .09, .016)]
    foam(b, FO[9:])
    f = g.part("foam", (0, .14, PZ), dict(kind="beat", size=.05))
    foam(f, [(x, y - .14, z - PZ, r) for x, y, z, r in FO[:9]])
    # the lid rides on it
    d = g.part("lid", (-.05, .176, PZ - .08), dict(kind="swing", axis="-x", angle=.2, time=.25, also=dict(kind="drop", by=[-.08, .1, -.04])))
    with d.at(.05, .014, .08, rx=.13, rz=-.07):
        d.lathe(0, 0, 0, [(0, -.004), (.1, -.004), (.103, .002), (.1, .008), (.09, .01), (.07, .027), (.042, .039), (0, .044)], COPR, n=24, soft=60)
        d.torus(0, .0165, 0, .0835, .0022, COPR_D, n=20, k=3)
        d.lathe(0, .043, 0, [(.012, 0), (.007, .005), (.0065, .011), (.0145, .017), (.0175, .025), (.0145, .033), (0, .038)], ENAM, n=12, soft=70)
    # the rollers, turned against each other, with their cogs and the big wheel
    for nm, y, ax, k in (("low", Y1, "x", 1), ("high", Y2, "-x", 1)):
        w = g.part(nm, (0, y, RZ), dict(kind="spin", axis=ax, idle=0, fire=1.1))
        w.lathe(-.0935, 0, 0, [(.012, 0), (.012, .006), (RR - .002, .008), (RR, .011), (RR, .176), (RR - .002, .179), (.012, .181), (.012, .187)], BEECH, n=16, axis="x", soft=40)
        for x in (-.075, .075):
            w.cyl(x - .0035, 0, 0, RR + .0012, .007, STEEL, n=16, axis="x", cap=False)
        cog(w, -.1245, .0345, 12, .011, STEEL_D)
        w.cyl(-.134, 0, 0, .012, .03, STEEL, n=8, axis="x")
        w.torus(-.131, 0, 0, .021, .0024, TICK, n=12, k=3, axis="x")
        if nm == "low":
            w.cyl(.09, 0, 0, .009, .06, STEEL, n=8, axis="x")
            with w.at(.136, .0, 0):
                wheel(w, .082, .0085, TICK, COPR, spokes=5, n=22, k=5, curved=.75, sr=.0052, hr=.018, hw=.024)
                w.lathe(.004, .058, .058, [(.0055, 0), (.0055, .008), (.0095, .012), (.0125, .026), (.0095, .04), (0, .043)], BEECH, n=10, axis="x")
    # the sheet: blue ticking, out between the rollers and off on the wind
    s_ = g.part("sheet", (0, (Y1 + Y2) / 2, RZ), dict(kind="lag", axis="x", angle=.16, also=dict(kind="swing", axis="x", angle=-.22, time=.3)))
    PA = curve([(0, .002, -.055), (0, .0, 0), (0, .01, .045), (0, .05, .1), (0, .052, .155), (0, .02, .205), (0, .012, .25), (0, .045, .3)], 2)
    ns, wd = 9, .156
    for i in range(ns):
        mt = LINEN if i % 2 == 0 else TICK
        x0, x1 = -wd / 2 + wd * i / ns, -wd / 2 + wd * (i + 1) / ns

        def at(x, j):
            p = PA[j]
            t = max(0, (j - 4) / (len(PA) - 5))
            return (x * (1 + .1 * t), p[1] + t * .013 * sin(26 * x + 5 * t), p[2] + t * .012 * cos(17 * x))
        vs = [at(x, j) for j in range(len(PA)) for x in (x0, x1)]
        s_.faces(vs, [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(len(PA) - 1)], mt, soft=70, double=True)
    # where it was torn: a red patch, half sewn on, the needle still in it
    V = lambda x, j, up=.0016: Vector(at(x, j)) + Vector((0, up, 0))
    vs = [tuple(V(x, j)) for j in (7, 8, 9) for x in (-.04, -.01, .022)]
    s_.faces(vs, [(j * 3 + q_, j * 3 + q_ + 3, j * 3 + q_ + 4, j * 3 + q_ + 1)[::-1] for j in range(2) for q_ in (0, 1)], CHERRY.but(rough=.75), soft=70, double=True)
    for x in (-.035, .017):
        for j in (7, 8):
            s_.rod(V(x, j, .003).lerp(V(x, j + 1, .003), .15), V(x, j, .003).lerp(V(x, j + 1, .003), .45), .0016, LINEN, 3)
    a, c = V(.02, 9, .004) + Vector((-.02, .016, -.01)), V(.02, 9, .004) + Vector((.045, .001, .03))
    s_.tube([a, a.lerp(c, .1), a.lerp(c, .7), c], .0026, STEEL, n=5, r2=.0006)
    s_.tube(curve([a, a + Vector((-.014, .016, -.004)), V(-.035, 9, .012), V(-.037, 8, .002)], 3), .0014, LINEN, n=3)
    # two pegs still on its end
    for x in (-.055, .062):
        p = Vector(at(x, len(PA) - 1))
        with s_.at(p.x, p.y - .012, p.z - .016, rx=-.55):
            for k in (-1, 1):
                s_.box(0, k * .0045 - .003, .03, .0105, .006, .052, CHERRY, bev=.0015, rx=-k * .07)
            s_.cyl(-.0065, .0, .034, .0042, .013, STEEL, n=7, axis="x")
    # grip: a clothes peg as big as a hand; its front half is the trigger
    def half(m, pts, mat):
        m.prism([(z, y) for z, y in line(pts, 2)], .031, mat, axis="x", bev=.0045)
    half(b, [(-.001, -.045), (-.022, -.047), (-.027, -.075), (-.026, -.1), (-.037, -.142), (-.041, -.16), (-.028, -.163), (-.015, -.13), (-.006, -.1), (-.004, -.08), (-.001, -.066)], BEECH)
    q = g.part("peg", (0, -.075, .001), dict(kind="swing", axis="x", angle=.16, time=.12))
    half(q, [(.002, .028), (.019, .028), (.024, .0), (.021, -.03), (.021, -.055), (.017, -.083), (.003, -.085), (-.003, -.055), (-.002, -.025), (.0, -.006)], BEECH)
    for x in (-.0125, 0, .0125):
        b.torus(x, -.075, .0, .0098, .0042, STEEL, n=9, k=4, axis="x")
    for s in (-1, 1):
        b.tube([(s * .0165, -.075, .0095), (s * .0172, -.09, .012), (s * .0172, -.112, .02)], .0028, STEEL, n=5)
        b.tube([(s * .0165, -.075, -.0095), (s * .0172, -.09, -.018), (s * .0172, -.112, -.026)], .0028, STEEL, n=5)
    # in the street: a wash tub on trestles, a small mangle on its lid
    t = g.loose("x_treadle")
    for z in (-.17, .17):
        for s in (-1, 1):
            t.beam((s * .27, .0, z), (-s * .19, .4, z), .05, .035, BEECH, bev=0)
    t.rod((0, .2, -.2), (0, .2, .2), .018, STEEL_D, 6)
    t.lathe(0, .33, 0, [(0, 0), (.24, 0), (.3, .29), (.285, .3)], BEECH, n=18, soft=20)
    for y, r in ((.4, .262), (.55, .293)):
        t.lathe(0, y, 0, [(r - .01, 0), (r + .006, 0), (r + .013, .035), (r, .035)], TICK, n=18)
    t.lathe(0, .62, 0, [(.29, 0), (.29, .02), (.1, .04), (.1, .1), (0, .1)], COPR, n=18)
    for i in range(7):
        a = i * TAU / 7 + .3
        r = .055 + .02 * sin(i * 2.3)
        foam(t, [(.24 * cos(a), .65, .24 * sin(a), r)] * 1, n=8)
    h = g.loose("x_tread_head")
    h.cyl(0, -.06, 0, .06, .1, ENAM, n=10)
    h.box(0, .0, 0, .16, .035, .4, ENAM, bev=.01)
    for s in (-1, 1):
        plate(h, [(.04, .02), (.2, .02), (.18, .12), (.185, .32), (.12, .37), (.055, .32), (.06, .12)], .03, ENAM, x=s * .15, bev=.006)
        h.cyl(s * .175 - .015, .15, .12, .04, .03, TICK, n=10, axis="x")
        h.cyl(s * .175 - .015, .27, .12, .04, .03, TICK, n=10, axis="x")
    for y in (.15, .27):
        h.cyl(-.14, y, .12, .057, .28, BEECH, n=12, axis="x")
    h.lathe(0, .035, -.16, [(.1, 0), (.125, .03), (.125, .19), (.135, .2), (.12, .21)], COPR, n=14)
    foam(h, [(.13 * .7 * cos(a), .245, -.16 + .09 * sin(a), .045) for a in [i * TAU / 5 for i in range(5)]], n=8)
    h.lathe(0, .28, -.16, [(.13, 0), (.1, .03), (.03, .055), (.025, .08), (0, .09)], COPR, n=14)
    h.cyl(0, .285, -.33, .018, .08, STEEL, n=7, axis="z")
    P = curve([(0, .21, .12), (0, .24, .22), (0, .29, .32), (0, .25, .43), (0, .29, .52)], 2)
    for i in range(5):
        x0, x1 = -.125 + i * .05, -.075 + i * .05
        h.faces([(x, y, z) for _, y, z in P for x in (x0, x1)], [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(len(P) - 1)], TICK if i % 2 else LINEN, soft=70, double=True)
    w = g.loose("x_tread_wheel")
    wheel(w, .125, .015, TICK, COPR, spokes=5, n=16, k=5, axis="z", sr=.01, hr=.03, hw=.05)
    w.cyl(.09, 0, -.07, .017, .06, BEECH, n=7, axis="z")
    n = g.loose("x_tread_needle")
    n.lathe(0, -.16, 0, [(0, 0), (.007, .05), (.012, .18), (.012, .2)], STEEL, n=7)
    for s in (-1, 1):
        n.box(s * .012, .02, 0, .018, .12, .03, CHERRY, bev=.004, rz=-s * .08)


# ================================================================ Quilting Bee: a straw hive on a bundle of honeycomb barrels, a stock sewn of hexagons, and a sting that sews
STRAW = M("e8bf62", .75, 0, vary=.14, scale=26, edge=None, wear=0)
STRAW_D = M("a8762c", .8, 0, vary=.1, scale=26, edge=None, wear=0)
HONEYC = M("f2ab22", .34, .12, edge="ffe08c", vary=.05)
EBO = M("2a2528", .34, .08, edge="8b7a66", vary=.03)
BEEG = M("f0b83c", .3, .4, edge="fff0b0")
HONEY = Mat("f79a12", .1, .0, glow=.5, wear=0, dirt=0, vary=.04, ao=.5)
WINGM = Mat("eef6f4", .15, .1, glow=.15, wear=0, dirt=0, vary=0)
QUI = dict(h=M("f0a92a", .8, 0, vary=.05, edge=None, wear=0), c=M("f4e9cb", .8, 0, vary=.05, edge=None, wear=0), k=M("332c30", .8, 0, vary=.05, edge=None, wear=0), o=M("d9682a", .8, 0, vary=.05, edge=None, wear=0), y=M("f7d36b", .8, 0, vary=.05, edge=None, wear=0))


def bee(m, k=1.):
    """A bee that flies along +Z"""
    r = .0125 * k
    for (z0, r0), (z1, r1), (z2, r2), mt in (((-.024, .0), (-.018, .55), (-.013, .8), EBO), ((-.013, .8), (-.008, .97), (-.003, 1.), BEEG), ((-.003, 1.), (0, 1.), (.002, .96), EBO), ((.002, .96), (.007, .85), (.01, .62), BEEG)):
        m.lathe(0, 0, 0, [(r * r0, z0 * k), (r * r1, z1 * k), (r * r2, z2 * k)], mt, n=8, axis="z", soft=80)
    m.lathe(0, 0, .009 * k, [(r * .6, 0), (r * .82, .005 * k), (r * .7, .011 * k), (0, .014 * k)], EBO, n=8, axis="z", soft=80)
    for s in (-1, 1):
        W = [(0, .004), (.012, .009), (.024, .004), (.026, -.005), (.016, -.011), (.004, -.007)]
        vs = [(s * x * k, r * .85 + .35 * x * k, z * k) for x, z in W]
        m.faces(vs, [tuple(range(6))], WINGM, double=True)


@fused("scattergun+treadle", muzzle=[[0, .04, .5], [.03, .05, .48], [-.03, .05, .48]], L=dict(p=[0, -.035, .265]), mag=[.02, -.06, .155], off=[.12, -.14, .06], act=[.06, .03, .06], sight=[0, .225, .02],
       junk=[[.055, .04, .2], [-.055, .04, .2], [-.03, -.02, .02]], line="#ffc83a",
       flash=dict(kind="fan", col="#ffd257", size=.6), fx=[dict(kind="glow", at=[0, .1, .175], when="always", col="#ffb030", n=2), dict(kind="ember", at=[0, .12, .1], when="fire", col="#ffd860", n=6), dict(kind="drip", at=[0, -.015, .47], when="fire", col="#ffb020", n=2)])
def quilting_bee(g):
    b = g.body
    BZ, BY, HZ, HY = .165, .034, .085, .062
    # the lock: black, one casting from the neck of the stock to the socket of the barrels
    def lock(t):
        loft(t, [(0, -.018, -.115, .017, .026), (0, -.008, -.08, .0165, .021), (0, -.004, -.05, .0175, .0205), (0, .004, -.01, .021, .026), (0, .012, .03, .03, .034), (0, .022, .09, .036, .04), (0, .03, .14, .042, .042), (0, .034, .165, .046, .044)], None, n=16, p=2.7)
        t.lathe(0, HY - .022, HZ, [(0, -.012), (.036, -.012), (.05, .0), (.07, .01), (.088, .016), (.088, .02), (0, .02)], None, n=24)
    cast(b, EBO, lock, voxel=.0042, smooth=5, tris=900)
    # gilt rings where neck and barrels begin, as on an old machine
    with b.at(0, -.0065, -.066, rx=.1):
        sweep(b, [(.0182 * cos(TAU * i / 16), .0215 * sin(TAU * i / 16), 0) for i in range(17)], [(-.0014, -.005), (.0018, -.004), (.0018, .004), (-.0014, .005)], BEEG)
    for s in (-1, 1):
        b.tube(curve([(s * .0215, .0, .0), (s * .0315, .012, .04), (s * .0375, .012, .09), (s * .043, .018, .135)], 3), .0014, BEEG, n=4)
    trigger(b, z=.045, y=-.014, mat=BEEG, guard=BEEG, z1=.108, low=-.07)
    # the board the hive stands on
    b.lathe(0, HY - .006, HZ, [(.084, 0), (.098, 0), (.1, .004), (.098, .011), (.05, .011)], BEEG, n=24)
    # seven barrels like cells of a comb, striped as a bee is
    r = .0198
    d = r * math.sqrt(3)
    cells = [(0, 0, .315)] + [(d * cos(PI * i / 3), d * sin(PI * i / 3), (.322, .305, .312, .326, .336, .33)[i]) for i in range(6)]
    for i, (x, y, L) in enumerate(cells):
        z0 = -.01
        for z1, mt in () if i == 0 else ((.05, HONEYC), (.085, EBO), (.15, HONEYC), (.185, EBO), (.245, HONEYC), (.275, EBO)):
            b.lathe(x, BY + y, BZ, [(r * 1.0, z0), (r * 1.0, z1)], mt, n=6, axis="z", soft=20)
            z0 = z1
        b.lathe(x, BY + y, BZ, [(r, z0), (r, L - .004), (r * .95, L), (r * .8, L), (r * .76, L - .003), (r * .74, L - .03)], HONEYC, n=6, axis="z", soft=20)
        b.lathe(x, BY + y, BZ + L - .03, [(r * .76, .0), (0, .0)], HONEY if i in (2, 4, 5) else HOLE, n=6, axis="z")
    # honey runs over the lower lips
    for x, y, z, l in ((.008, -.0445, .488, .03), (-.014, -.039, .486, .017), (.03, -.028, .478, .013)):
        b.lathe(x, BY + y - l, z, [(0, -.004), (.004, -.001), (.0052, .004), (.0036, .011), (.0026, l * .7), (.0042, l + .006)], HONEY, n=8, soft=80)
    # the hive: coils of straw, bound with bramble, a loop on top
    RI = [(.083, .0), (.0865, .0), (.086, .0), (.083, .0), (.077, .0), (.067, .0), (.053, .0), (.034, .0)]
    y0, P = HY + .004, []
    h = .0205
    for i, (R, _) in enumerate(RI):
        nx = RI[i + 1][0] if i + 1 < len(RI) else .012
        hh = h * (1 if i < 4 else (.95, .85, .7, .55)[i - 4])
        P += [(R - .003, y0), (R + .0038, y0 + hh * .3), (R + .0032, y0 + hh * .72)]
        for j in range(10 if i < 5 else 7):
            a = TAU * (j + .5 * (i % 2)) / (10 if i < 5 else 7)
            if i < 3 and abs(cos(a)) > .9:
                continue
            c = Vector((cos(a), 0, sin(a)))
            q = Vector((-sin(a), 0, cos(a)))
            b.rod(Vector((0, y0 + hh * .08, HZ)) + c * (R + .0022) - q * .003, Vector((0, y0 + hh * .95, HZ)) + c * (R + .0016 - (.004 if i > 3 else 0)) + q * .003, .0021, STRAW_D, 3)
        y0 += hh
    b.lathe(0, 0, HZ, P + [(.03, y0), (0, y0)], STRAW, n=20, soft=60)
    TOP = y0
    # a door on either side, with light and honey in it, and a sill to land on
    for s in (-1, 1):
        with b.at(0, HY + .008, HZ, ry=s * PI / 2):
            arch = lambda r, y, n=7: [(r * cos(PI * i / n), r * sin(PI * i / n) + y) for i in range(n + 1)]
            b.prism(arch(.027, .018) + [(-.027, -.004), (.027, -.004)], .024, EBO, z=.079, bev=.003)
            b.prism(arch(.0185, .017) + [(-.0185, .002), (.0185, .002)], .002, HONEY, z=.0914, bev=0)
            b.box(0, -.0045, .096, .046, .005, .018, BEEG, bev=.0015)
            b.lathe(-.008, -.018, .1062, [(0, -.004), (.004, -.001), (.005, .003), (.003, .009), (.0024, .018)], HONEY, n=7, soft=80)
    # the stock: a quilt of hexagons, each a small cushion, sewn together
    A = .031
    C1, C2 = A * 1.5, A * math.sqrt(3)
    HX = [(0, 0, "y"), (1, .5, "h"), (1, -.5, "c"), (2, 0, "k"), (2, -1, "h"), (3, .5, "h"), (3, -.5, "y"), (3, -1.5, "c"), (4, 0, "c"), (4, -1, "o"), (4, -2, "h")]
    for c, q, k in HX:
        z, y = -.128 - c * C1, -.02 + q * C2 - .002 * c
        t = .0215 + .0012 * c
        b.lathe(0, y, z, [(0, -t), (A * .5, -t * .95), (A * .86, -t * .66), (A * .985, -t * .3), (A * .985, t * .3), (A * .86, t * .66), (A * .5, t * .95), (0, t)], QUI[k], n=6, axis="x", soft=75)
        for s in (-1, 1):
            b.lathe(s * t, y, z, [(.0046, -.0004 * s), (0, .0022 * s)][::s], BEEG if k in "kc" else EBO, n=7, axis="x")
    done = set()
    for c, q, _ in HX:
        for c2, q2, _ in HX:
            if (c2, q2) > (c, q) and (c2 - c, abs(q2 - q)) in ((0, 1), (1, .5)):
                p0 = Vector((0, -.02 + (q + q2) / 2 * C2 - .002 * c, -.128 - (c + c2) / 2 * C1))
                u = Vector((0, (q2 - q) * C2, -(c2 - c) * C1)).normalized()
                v = Vector((0, -u.z, u.y))
                for s in (-1, 1):
                    for o in (0,):
                        a = p0 + v * o + X * s * .0105
                        b.rod(a - u * .0075 + X * s * .002, a + u * .0075 + X * s * .002, .0017, LINEN, 3)
    # fore end: a honey dipper that slides back like a pump
    f = g.part("dipper", (0, BY - .076, .2), dict(kind="slide", by=[0, 0, -.034], back=.22))
    Q = [(.0, -.0), (.0085, .001), (.0095, .012), (.008, .03)]
    for i in range(7):
        k = sin(PI * (i + 1.1) / 8.2)
        R = .013 + .0135 * k
        Q += [(.0105, .034 + i * .0145), (R, .037 + i * .0145), (R, .044 + i * .0145)]
    f.lathe(0, 0, 0, Q + [(.0105, .1355), (.006, .14), (0, .142)], BEECH, n=12, axis="z", soft=40)
    f.lathe(0, 0, .003, [(.0105, 0), (.0125, .003), (.0125, .01), (.0105, .013)], BEEG, n=14, axis="z")
    b.rod((0, BY - .062, .165), (0, BY - .062, .36), .0055, BEEG, 8)
    b.lathe(0, BY - .076, .35, [(.0, 0), (.013, 0), (.0145, .004), (.0145, .01), (.01, .014), (0, .015)], EBO, n=12, axis="z")
    b.box(0, BY - .078, .356, .012, .034, .012, EBO, bev=.002)
    # jar of honey below, that the hive drips into
    j = g.part("jar", (0, BY - .046, .137), dict(kind="drop", by=[.02, -.14, .0]))
    j.lathe(0, -.012, 0, [(.019, 0), (.0225, .002), (.0225, .01), (.019, .012)], BEEG, n=16)
    j.lathe(0, -.074, 0, [(0, .0), (.019, .0), (.0245, .005), (.026, .018), (.0255, .042), (.02, .056), (.0185, .063)], HONEY, n=16, soft=60)
    j.box(0, -.056, .0245, .02, .02, .003, LINEN, bev=.001)
    # the hand wheel that pulls the thread
    b.cyl(.03, .02, .06, .008, .028, BEEG, n=10, axis="x")
    w = g.part("wheel", (.062, .02, .06), dict(kind="spin", axis="x", idle=.0, fire=2.2))
    wheel(w, .034, .0055, EBO, BEEG, spokes=6, n=16, k=4, sr=.0028, hr=.0095, hw=.014)
    w.lathe(.003, .024, 0, [(.0035, 0), (.0035, .006), (.0065, .009), (.0075, .016), (.005, .022), (0, .023)], BEECH, n=8, axis="x")
    # the sting: a long needle out of the middle cell, black thread in its eye
    n = g.part("sting", (0, BY, BZ + .29), dict(kind="slide", by=[0, 0, .07], back=.1))
    n.lathe(0, 0, -.02, [(.0045, 0), (.005, .03), (.0046, .07), (.003, .1), (0, .125)], NICKEL, n=9, axis="z")
    # four bees on wires go round the hive
    v = g.part("bees", (0, TOP, HZ), dict(kind="spin", axis="y", idle=.12, fire=1.4))
    v.lathe(0, -.006, 0, [(.016, 0), (.018, .004), (.013, .01), (.006, .013), (.006, .02), (.0085, .024), (.006, .031), (0, .033)], BEEG, n=14)
    for i, (R, y, k) in enumerate(((.135, -.045, 1.15), (.122, .012, 1.0), (.14, -.02, 1.1), (.118, -.06, .95), (.128, .03, 1.05))):
        a = TAU * i / 5 + .3
        c = Vector((sin(a), 0, cos(a)))
        v.tube(curve([(0, .008, 0), tuple(c * R * .45 + Y * .05), tuple(c * R * .9 + Y * (y + .035)), tuple(c * R + Y * (y + .01))], 2), .0016, BEEG, n=4)
        with v.at(c.x * R, y, c.z * R, ry=a + PI / 2, rz=.15):
            bee(v, k * 1.25)
