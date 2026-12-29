"""Three guns for people who stand their ground: a band saw, a garden fence held against all comers, and an opera box on its best night."""
from fuse_lib import *


# ---------------------------------------------------------------- shapes used more than once here
def skin(m, rows, mat, wrap=False, double=False, soft=60):
    """A surface through rows of points. mat may be a function of (row, column)"""
    k = len(rows[0])
    vs = [tuple(p) for r in rows for p in r]
    by = {}
    for j in range(len(rows) - 1):
        for i in range(k if wrap else k - 1):
            q = (i + 1) % k
            by.setdefault(mat(j, i) if callable(mat) else mat, []).append((j * k + i, j * k + q, (j + 1) * k + q, (j + 1) * k + i))
    for c, fs in by.items():
        use = sorted({i for f in fs for i in f})
        at = {v: n for n, v in enumerate(use)}
        m.faces([vs[i] for i in use], [tuple(at[i] for i in f) for f in fs], c, soft=soft, double=double)


# ================================================================ Band Saw
IVORY = M("f1e4c4", .36, .05, edge="fffaf0", vary=.04)
CHERRY = M("c4242e", .34, .1, edge="ff8f88", vary=.05)
CHERRY_D = M("7d141f", .42, .1, edge="c6525a")
BAND = M("b7c3cb", .32, .5, edge="f4f9fb")
BEECH = M("b26f3a", .46, 0, vary=.18, scale=10, streak=.3, edge="e0a870")
BARK = M("6b4630", .85, 0, vary=.25, scale=16, streak=.35, edge="a87c58")
BARK_D = M("37231a", .9, 0, vary=.1)
HEART = M("eec48a", .7, 0, vary=.08, edge="ffe6bc")
RINGS = M("b97d45", .7, 0, vary=.06)

# rear and front wheel: (z, y, r), their feet on one level so that the lower run is flat
W0, W1 = (-.062, .143, .09), (.462, .18, .127)
LEAN = math.degrees(math.atan2(W1[1] - W0[1], W1[0] - W0[0])) * 2 + 90  # where the upper run leaves the wheels


def at_wheel(w, deg, r):
    a = math.radians(deg)
    return (w[0] + r * cos(a), w[1] + r * sin(a))


def belt(off, n0=12, n1=16):
    """The way of the ribbon round both wheels, off outside their rims: rear top, round the back, along below, round the front, back on top"""
    p = [at_wheel(W0, LEAN + (270 - LEAN) * i / n0, W0[2] + off) for i in range(n0 + 1)]
    return p + [at_wheel(W1, -90 + (LEAN + 90) * i / n1, W1[2] + off) for i in range(n1 + 1)]


def tooth(m, p, d, h=.021, L=.028, w=.0085, mat=BAND):
    """A hooked tooth on p = (z, y) that leans along d"""
    d = Vector(d).normalized()
    n = Vector((d.y, -d.x))
    p = Vector(p)
    q = [p - d * L * .5, p + d * L * .42, p + d * L * .46 + n * h, p + d * L * .12 + n * h * .42]
    m.prism([tuple(v) for v in q], w * 2, mat, axis="x", bev=0)


def spokes(m, r, n, mat, hub, w=.017):
    """A wheel round 0,0,0 on an axle that lies across, with bowed spokes"""
    hoop(m, (0, 0), [(-w, r - .012), (-w, r - .001), (w, r - .001), (w, r - .012), (w * .4, r - .016), (-w * .4, r - .016)], 0, 360, 24, mat)
    for i in range(n):
        a = 2 * PI * i / n
        P = [(0, k * r * cos(a + b), k * r * sin(a + b)) for k, b in ((.14, -.3), (.4, -.02), (.66, .13), (.92, .12))]
        strap(m, curve(P, 2), keys((0, .017), (.6, .0105), (1, .016)), keys((0, .015), (.6, .009), (1, .012)), mat, side=X, k=5)
    m.lathe(-.024, 0, 0, [(0, 0), (.017, 0), (.02, .004), (.02, .044), (.017, .048), (0, .048)], hub, n=14, axis="x")


@fused("sawcaster+spiker", muzzle=[0, .178, .61], L=dict(p=[0, -.03, .185]), junk=[[-.075, .055, .09], [-.07, .06, .27], [.0, .245, .02]], mag=[.07, .2, .42], off=[.2, .08, .02], act=[.085, .143, -.062], back=[.085, .19, -.02], load=[-.05, -.3, .33, .35, .2, -.3],
       flash=dict(kind="spit", col="#ffe2a0", size=.5),
       fx=[dict(kind="spark", at=[0, .29, .27], when="fire", col="#ffd890", n=8), dict(kind="spark", at=[0, .178, .59], when="fire", col="#fff0c8", n=5), dict(kind="smoke", at=[0, .3, .2], when="fire", col="#e8c890", n=2)])
def band_saw(g):
    b = g.body
    # the frame: one swan-necked casting that runs below and rises on the right to both axles
    def frame(t):
        loft(t, [(0, .008, -.075, .012, .012), (0, -.002, -.03, .019, .021), (0, -.002, .02, .021, .022), (0, .0, .13, .018, .017), (0, .0, .25, .018, .017), (0, .008, .32, .016, .014), (0, .018, .362, .011, .008)], IVORY, n=12, step=4)
        loft(t, [(-.006, .0, .05, .018, .02), (-.034, .02, .012, .012, .024), (-.044, .07, -.018, .0105, .022), (-.044, W0[1], W0[0], .0105, .024)], IVORY, n=12, step=5)
        loft(t, [(-.006, .002, .24, .018, .018), (-.034, .02, .29, .012, .024), (-.044, .08, .36, .0105, .023), (-.044, W1[1], W1[0], .0105, .027)], IVORY, n=12, step=5)
        for w, r in ((W0, .029), (W1, .034)):
            t.cyl(-.055, w[1], w[0], r, .024, IVORY, n=20, axis="x")
    cast(b, IVORY, frame, voxel=.004, tris=1200)

    for q, o in ((W0, [(.028, .0), (-.008, .03), (-.03, .075), (W0[0] + .02, W0[1] - .028)]), (W1, [(.262, .0), (.305, .03), (.36, .08), (W1[0] - .022, W1[1] - .032)])):
        b.tube([(x, y, z) for (z, y), x in zip(line(o, 3), [-.024, -.036, -.044, -.049, -.0525, -.054, -.0545, -.0545, -.0545, -.0545])], .0024, CHERRY, n=4)
    # brass caps on the axles
    for w, r in ((W0, .017), (W1, .02)):
        boss(b, -.0545, w[1], w[0], [(r, 0), (r, .003), (r * .7, .007), (0, .008)], BRASS, s=-1, n=14)
        b.cyl(-.05, w[1], w[0], .0075, .085, STEEL_D, n=10, axis="x")

    # the ribbon, one loop without an end
    P = belt(.0015)
    n = len(P)
    solid(b, [(x, y, z) for (z, y), (z2, y2) in zip(P, belt(.0052)) for x, y, z in ((-.0095, y, z), (.0095, y, z), (.0095, y2, z2), (-.0095, y2, z2))],
          [(i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) % n * 4 + (j + 1) % 4, (i + 1) % n * 4 + j) for i in range(n) for j in range(4)], BAND, soft=30)
    # teeth: on the upper run they run back with it, on the front wheel they come up from below
    a, z = Vector(at_wheel(W1, LEAN, W1[2] + .005)), Vector(at_wheel(W0, LEAN, W0[2] + .005))
    d = (z - a).normalized()
    pitch = (z - a).length / 17
    up = g.part("run", (0, 0, 0), dict(kind="slide", by=[0, d.y * pitch * 1.5, d.x * pitch * 1.5], back=.3))
    for i in range(16):
        tooth(up, a + d * pitch * (i + .5), d, L=pitch * .92)
    fr = g.part("bite", (0, W1[1], W1[0]), dict(kind="swing", axis="-x", angle=pitch * 1.5 / (W1[2] + .005), time=.3))
    r = W1[2] + .004
    da = math.degrees(pitch / r)
    for i in range(int((LEAN + 62) / da)):
        t = math.radians(LEAN - da * (i + .5))
        tooth(fr, (r * cos(t), r * sin(t)), (-sin(t), cos(t)), L=pitch * .92)

    for name, w, k in (("wheel0", W0, 5), ("wheel1", W1, 6)):
        q = g.part(name, (0, w[1], w[0]), dict(kind="spin", axis="-x", idle=.12, fire=5))
        spokes(q, w[2], k, CHERRY, BRASS)

    # the guard keeps it off the hands and the coat: over the rear wheel, down behind it and along below
    G = [at_wheel(W0, LEAN - 4 + (274 - LEAN) * i / 12, W0[2] + .004) for i in range(13)] + [(W1[0] * .5, .047)] + [at_wheel(W1, -90 + 7 * i, W1[2] + .004) for i in range(5)]
    U = [(-.0215, .009), (-.0235, -.016), (-.018, -.0245), (.018, -.0245), (.0235, -.016), (.0215, .009), (.017, .009), (.018, -.016), (.0145, -.019), (-.0145, -.019), (-.018, -.016), (-.017, .009)]
    side_loft(b, G, U, CHERRY, soft=35)
    for s in (-1, 1):
        b.tube([(s * .0215, *p[::-1]) for p in [at_wheel(W0, LEAN - 4 + (274 - LEAN) * i / 10, W0[2] - .005) for i in range(11)] + [(W1[0] * .65, .056)] + [at_wheel(W1, -90 + 14 * i, W1[2] - .005) for i in range(3)]], .0032, BRASS, n=4)
        for t in (130, 180, 230):
            zz, yy = at_wheel(W0, t, W0[2] + .012)
            boss(b, s * .0225, yy, zz, [(.005, 0), (.0045, .0025), (0, .0035)], BRASS, s=s, n=7)

    # between the wheels the spring that keeps it tight, on its rod, with a nut to set it
    A, B = Vector((0, .1485, .048)), Vector((0, .168, .322))
    with aim(b, A, B) as L:
        b.cyl(0, -.006, 0, .0085, L + .012, STEEL, n=10)
        b.lathe(0, 0, 0, [(0, -.004), (.024, -.003), (.027, .001), (.027, .009), (.02, .013), (.016, .024), (0, .024)], IVORY, n=16)
        b.lathe(0, L - .024, 0, [(0, 0), (.016, 0), (.02, .011), (.027, .015), (.027, .023), (.024, .027), (0, .028)], IVORY, n=16)
        spring(b, .0225, .0062, L - .042, 7.5, COPPER, seg=11, n=5)
    for p, q, o in ((A, W0, .055), (B, W1, -.07)):
        loft(b, [(-.044, q[1], q[0] + o * .3, .009, .016), (-.042, q[1] + .002, q[0] + o * 1.3, .009, .014), (-.024, p.y, p.z + (.004 if o > 0 else -.004), .012, .012), (-.004, p.y, p.z + (.004 if o > 0 else -.004), .006, .012)], IVORY, n=10, step=3)

    # the key that winds it, on the rear axle
    k = g.part("key", (.034, W0[1], W0[0]), dict(kind="step", axis="-x", angle=PI / 2, time=.3))
    k.lathe(-.006, 0, 0, [(.013, 0), (.014, .004), (.011, .01), (.0115, .026), (.014, .031), (.009, .035), (0, .036)], BRASS, n=12, axis="x")
    for s in (-1, 1):
        k.torus(.022, s * .038, 0, .026, .0078, BRASS, n=14, k=5, axis="x")
        k.ball(.022, s * .069, 0, .0085, BRASS, sub=1)

    # the log it is halfway into, held by an arm with a screw
    zc = .185
    top = z.y + (a.y - z.y) * (zc - z.x) / (a.x - z.x)
    yc, R = top + .026, .044
    prof = [(0, -.061), (R - .006, -.061), (R - .005, -.0605), (R, -.056), (R * 1.03, -.02), (R * .985, .02), (R * 1.02, .055), (R - .005, .0605), (R - .006, .061), (0, .061)]
    b.lathe(.006, yc, zc, prof[2:-2], BARK, n=18, axis="x")
    for s in (-1, 1):
        boss(b, .006 + s * .0605, yc, zc, [(R - .005, 0), (R - .006, .0008), (0, .001)], HEART, s=s, n=18)
        for r in (.029, .015):
            b.lathe(.006 + s * .0616, yc, zc + .003, [(r + .0014, 0), (r, s * .0012), (r - .0014, 0)][::s], RINGS, n=14, axis="x")
    for i, (x, t, w) in enumerate(((.03, 40, .5), (-.01, 75, .7), (.045, 110, .45), (-.035, 130, .5), (.012, 150, .6), (-.03, 25, .5), (.04, 175, .5))):
        b.tube([(x, yc + R * 1.022 * sin(math.radians(t) + w * (j / 3 - .5)), zc + R * 1.022 * cos(math.radians(t) + w * (j / 3 - .5))) for j in range(4)], .0028, BARK_D, n=4)
    # a cut twig
    with aim(b, (.02, yc + .03, zc + .028), (.026, yc + .062, zc + .052)) as L:
        b.lathe(0, 0, 0, [(.012, 0), (.008, .014), (.0075, L), (0, L)], BARK, n=8)
        b.cyl(0, L - .001, 0, .0055, .0015, HEART, n=8)
    strap(b, curve([(-.03, .02, zc + .06), (-.052, .05, zc + .05), (-.07, .11, zc + .02), (-.077, .17, zc + .002), (-.076, yc - .022, zc), (-.076, yc, zc)], 3), keys((0, .03), (.4, .017), (.8, .015), (1, .026)), .0085, BRASS, side=Z, k=6)
    boss(b, -.088, yc, zc, [(0, 0), (.015, 0), (.018, .003), (.018, .014), (.012, .018), (.012, .034)], IVORY, s=1, n=12)
    b.cyl(-.102, yc, zc, .006, .02, BRASS, n=8, axis="x")
    plate(b, [(zc - .022, yc - .008), (zc + .022, yc - .008), (zc + .026, yc), (zc + .022, yc + .008), (zc - .022, yc + .008), (zc - .026, yc)], .006, BRASS, x=-.104, bev=.002)

    # the grip is the handle of a good handsaw: one board, horns above and below, closed in front of the fingers
    def hold(t):
        loft(t, [(0, .004, -.012, .013, .03), (0, -.03, -.003, .0145, .02), (0, -.07, -.006, .015, .0195), (0, -.105, -.014, .0145, .021), (0, -.128, -.02, .0135, .026)], BEECH, n=12, p=2.6, step=4)
        loft(t, [(0, .002, -.03, .012, .016), (0, -.006, -.055, .0115, .013), (0, .002, -.078, .01, .007)], BEECH, n=10, step=3)
        loft(t, [(0, -.126, -.03, .013, .013), (0, -.136, -.05, .0115, .01), (0, -.131, -.066, .01, .006)], BEECH, n=10, step=3)
        loft(t, [(0, -.128, -.01, .013, .013), (0, -.127, .03, .0115, .0095), (0, -.112, .066, .0115, .009), (0, -.075, .088, .0115, .009), (0, -.035, .092, .0115, .01), (0, .0, .086, .012, .016)], BEECH, n=10, step=4)
    cast(b, BEECH, hold, voxel=.0036, tris=640)
    for y, z_ in ((-.018, -.006), (-.118, -.012)):
        for s in (-1, 1):
            screw(b, (s * .0142, y, z_), (s, 0, 0), .008, BRASS)
    trigger(b, z=.04, y=-.016, mat=BRASS, guard=None)
    # where the left hand lies
    loft(b, [(0, -.012, .11, .014, .008), (0, -.02, .13, .021, .013), (0, -.024, .185, .0225, .014), (0, -.02, .24, .021, .013), (0, -.01, .262, .014, .007)], BEECH, n=10, step=2)

    # what it throws: a length of the ribbon, welded into a hoop
    x = g.loose("x_blade")
    n = 20
    x.lathe(0, 0, 0, [(.148, -.006), (.176, -.006), (.176, .006), (.148, .006), (.148, -.006)], BAND, n=30, soft=30)
    vs, fs = [], []
    for i in range(n):
        t0, t1, t2 = (2 * PI * (i + q) / n for q in (0, .92, .95))
        k0 = len(vs)
        for y in (-.006, .006):
            vs += [(.174 * sin(t0), y, .174 * cos(t0)), (.174 * sin(t1), y, .174 * cos(t1)), (.208 * sin(t2), y * .5, .208 * cos(t2))]
        fs += [(k0, k0 + 2, k0 + 1), (k0 + 3, k0 + 4, k0 + 5), (k0, k0 + 1, k0 + 4, k0 + 3), (k0 + 1, k0 + 2, k0 + 5, k0 + 4), (k0 + 2, k0, k0 + 3, k0 + 5)]
    x.faces(vs, fs, BAND.but(edge="ffffff"), soft=15)
    x.torus(0, 0, 0, .15, .0095, CHERRY, n=22, k=4)
    x.box(0, -.009, .163, .03, .018, .03, COPPER, bev=.003)


# ================================================================ Hold the Line
CHALK = M("f4efe2", .5, 0, edge="c9b48e", vary=.05, wear=.35)
CHALK_D = M("d8cfba", .6, 0, edge="f4efe2", vary=.05)
SACK = M("c2a06a", .92, 0, edge="e6cf9e", vary=.14, scale=22)
SACK_D = M("8a6b3e", .9, 0, vary=.1)
POPPY = M("e2321f", .5, 0, edge="ff8a5e", vary=.08)
POPPY_D = M("a81d17", .5, .05, edge="ef6a50", vary=.06)
LEAF = M("5f9146", .6, 0, edge="a6cf78", vary=.12)
SLATE = M("5b7286", .36, .45, edge="b8d0e0")
GREEN = M("3f8052", .38, .15, edge="9fd6a4", vary=.05)
GREEN_D = M("2b5a3c", .5, .05, edge="74b084", vary=.06)
OAK = M("a9713c", .55, 0, vary=.2, scale=12, streak=.3, edge="dba66c")


def sandbag(m, c, L, H, W, rx=0, tie=1, mat=SACK):
    """A filled sack lying along Z round c, its corners pulled out, sewn at one end and tied at the other"""
    with m.at(*c, rx=rx):
        nu, nv = 12, 8
        rows = []
        for j in range(nv + 1):
            v = -1 + 2 * j / nv
            e = (1 - abs(v) ** 3.4) ** .5 if abs(v) < 1 else 0
            row = []
            for i in range(nu):
                a = 2 * PI * i / nu
                ca, sa = cos(a), sin(a)
                x, y = math.copysign(abs(ca) ** .75, ca), math.copysign(abs(sa) ** .8, sa)
                flat = max(e * .97, .1)
                wide = max(e, .5)
                fold = 1 + .035 * sin(3 * a + v * 5)
                row.append((x * W / 2 * wide * fold, y * H / 2 * flat * fold - .004 * (1 - v * v), v * L / 2))
            rows.append(row)
        rows = [r[::-1] for r in rows]
        k = len(rows[0])
        solid(m, [p for r in rows for p in r], [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(nv) for i in range(k)] + [tuple(range(k)), tuple(range(nv * k, nv * k + k))], mat, 70)
        m.tube([(x * W * .5, .0, -L / 2 + .012 - .004 * abs(x)) for x in (-.62, -.3, 0, .3, .62)], .003, SACK_D, n=4)


def poppy(m, p, d, r, turn=0., stem=None):
    p, d = Vector(p), Vector(d).normalized()
    if stem:
        m.tube(curve([stem[0], *stem[1:], tuple(p)], 3), .0026, LEAF, n=4)
    with aim(m, p, p + d, roll=turn):
        for ring_, n, k, o in ((0, 3, 1., 0), (1, 2, .85, PI / 3)):
            for i in range(n):
                a = o + i * 2 * PI / n
                rows = []
                for s, h, w in ((.12, .0, .3), (.72, .16 + .12 * ring_, .8), (1.0, .56 + .1 * ring_, .66)):
                    rows.append([(k * r * (s * sin(a + q * w * 1.2)), r * (h + .1 * abs(q) + .02) * (1 if s > .2 else 0), k * r * (s * cos(a + q * w * 1.2))) for q in (-1, -.4, .4, 1)])
                skin(m, rows, POPPY, double=True, soft=70)
        m.lathe(0, 0, 0, [(0, -.12 * r), (.16 * r, -.04 * r), (.3 * r, .1 * r), (.26 * r, .26 * r), (0, .32 * r)], INK, n=8)


def leaf(m, a, b, w, up=(0, 1, 0)):
    a, b, up = Vector(a), Vector(b), Vector(up)
    d = b - a
    s = d.cross(up).normalized()
    q = lambda t, k: tuple(a + d * t + s * w * k + up * (.18 * d.length * sin(PI * t) - abs(k) * w * .25))
    skin(m, [[q(0, -.1), q(0, 0), q(0, .1)], [q(.35, -.5), q(.35, 0), q(.35, .5)], [q(.7, -.4), q(.7, 0), q(.7, .4)], [q(1, -.02), q(1, 0), q(1, .02)]], LEAF, double=True, soft=30)


def picket(m, x, z, y0, y1, w=.0285, th=.0085, mat=CHALK):
    h = w / 2
    m.prism([(z - h, y0), (z + h, y0), (z + h, y1 - w * .72), (z, y1), (z - h, y1 - w * .72)], th, mat, x=x, axis="x", bev=.0016)


@fused("scattergun+spiker", muzzle=[[0, .07, .6], [0, .012, .6]], sight=[0, .165, 0], butt=[0, -.05, -.34], L=dict(p=[0, -.078, .23]), junk=[[-.034, .03, .03], [0, -.055, -.02], [.0, -.03, .5]], mag=[.06, .03, .05], off=[.14, -.05, -.04], act=[.03, .1, -.03],
       flash=dict(kind="fan", col="#ffc87a", size=.75),
       fx=[dict(kind="smoke", at=[0, .04, .6], when="fire", col="#d8d2c4", n=4), dict(kind="spark", at=[0, .04, .62], when="fire", col="#ffd890", n=6)])
def hold_the_line(g):
    b = g.body
    # two rails of the fence are the barrels
    for y in (.07, .012):
        b.cyl(0, y, .06, .0145, .5, SLATE, n=14, axis="z")
        b.lathe(0, y, .54, [(.0145, 0), (.019, .004), (.019, .016), (.0165, .02), (.0175, .034), (.0225, .046), (.0215, .05), (.0135, .048), (.012, .02)], BRASS, n=14, axis="z", soft=40)
        b.cyl(0, y, .562, .0118, .001, HOLE, n=12, axis="z")
    # the lock: one casting between gate and stock
    def lock(t):
        loft(t, [(0, .042, .115, .02, .047), (0, .042, .07, .024, .05), (0, .036, .015, .024, .049), (0, .016, -.035, .02, .032), (0, -.002, -.075, .016, .021)], GREEN, n=14, p=3, step=4)
    cast(b, GREEN, lock, voxel=.004, tris=560)
    trigger(b, z=.0, y=-.018, mat=BRASS, guard=BRASS, z1=.06, low=-.066)
    # the neck, a turned fence post, cord where the hand goes
    loft(b, [(0, -.0, -.06, .0165, .02), (0, -.012, -.1, .0165, .019), (0, -.026, -.14, .018, .024), (0, -.05, -.24, .016, .05), (0, -.055, -.325, .016, .058)], OAK, n=10, p=3, step=2)
    # the stock: four sandbags laid like bricks and buckled to the post
    sandbag(b, (0, -.008, -.262), .15, .066, .088, rx=.08)
    sandbag(b, (0, -.026, -.155), .1, .06, .074, rx=.22)
    sandbag(b, (0, -.068, -.215), .14, .062, .084, rx=.16)
    sandbag(b, (0, -.114, -.285), .125, .062, .086, rx=.05)
    # the fence itself, one piece that jumps forward: rows of pickets left and right, tops in a long hanging line
    f = g.part("fence", (0, 0, 0), dict(kind="slide", by=[0, 0, .05], back=.35))
    n = 10
    for i in range(n):
        z = .135 + .0425 * i
        q = (i / (n - 1) - .5) * 2
        y1 = .088 + .062 * abs(q) ** 1.7
        for s in (-1, 1):
            picket(f, s * .0265, z + (0 if s > 0 else 0), -.034 - .004 * (i % 2), y1)
            for y in (.07, .012):
                boss(f, s * .0305, y, z, [(.0046, 0), (0, .0026)], BRASS, s=s, n=6)
    for s in (-1, 1):
        for y in (.07, .012):
            f.box(s * .0195, y - .008, .327, .006, .016, .43, CHALK_D, bev=0)
    # the stake that goes first
    k = g.part("stake", (0, .041, .5), dict(kind="slide", by=[0, 0, .085], back=.3))
    with k.at(0, 0, 0, rz=PI / 4):
        k.box(0, -.0095, -.12, .019, .019, .27, CHALK, bev=.002)
        k.lathe(0, 0, .0, [(.0145, .015), (.0155, .018), (.0155, .034), (.0135, .038), (.011, .09), (0, .135)], STEEL, n=4, axis="z", soft=20)

    # straps and buckles that hold the bags
    for z0, z1, y0, y1, w in ((-.262, -.29, .03, -.148, .096), (-.15, -.2, .012, -.102, .088)):
        P = []
        for i in range(13):
            a = 2 * PI * i / 12
            c, q = math.copysign(abs(cos(a)) ** .5, cos(a)), math.copysign(abs(sin(a)) ** .8, sin(a))
            P.append((c * w / 2, (y0 + y1) / 2 + q * (y0 - y1) / 2, (z0 + z1) / 2 + q * (z0 - z1) / 2))
        strap(b, P, .016, .004, GREEN_D, side=Z, k=4, sq=.4)
        for s in (-1, 1):
            b.box(s * (w / 2 + .0015), (y0 + y1) / 2 + .018, (z0 + z1) / 2, .005, .02, .024, BRASS, bev=0)
    # cord where the hand goes
    for i in range(7):
        t = i / 6
        b.tube([((.0185 + .001 * t) * cos(a), -.003 - .021 * t + (.0212 + .002 * t) * sin(a), -.062 - .056 * t - .25 * (.0212 * sin(a))) for a in (2 * PI * j / 12 for j in range(12))], .005, CORD, n=3, closed=True)

    # on the right a brass plate with the line on it that nobody crosses
    plate(b, line([(-.025, .012), (.02, .0), (.075, .004), (.084, .04), (.075, .072), (.03, .074), (-.012, .05), (-.025, .012)], 2)[:-1], .004, BRASS, x=-.0235, bev=.0012)
    for z in (.004, .066):
        boss(b, -.0252, .02 if z > .05 else .024, z, [(.0045, 0), (.004, .0018), (0, .0022)], STEEL, s=-1, n=8)
    b.box(-.0262, .0405, .036, .0012, .0035, .07, GREEN_D, bev=0)
    for i in range(4):
        plate(b, [(.012 + .016 * i - .0045, .047), (.012 + .016 * i + .0045, .047), (.012 + .016 * i + .0045, .057), (.012 + .016 * i, .064), (.012 + .016 * i - .0045, .057)], .0012, GREEN_D, x=-.0262, bev=0)

    # a garden gate in the left side of the lock: loads go in through it
    b.box(.0215, .006, .058, .006, .07, .066, INK, bev=.002)
    for y in (.056, .026):
        b.lathe(.0215, y, .055, [(.0125, 0), (.0125, .004), (.0095, .0045), (.0035, .0045), (0, .0055)], BRASS, n=12, axis="x")
    q = g.part("gate", (.0325, .04, .098), dict(kind="open", axis="-y", angle=1.9, when="reload"))
    for i, z in enumerate((-.014, -.041, -.068)):
        picket(q, 0, z, -.062, .034 + .007 * i, w=.0235, th=.006)
    for y in (.012, -.04):
        q.box(-.0045, y, -.041, .004, .012, .076, CHALK_D, bev=.001)
    q.beam((-.0045, -.032, -.072), (-.0045, .012, -.01), .004, .01, CHALK_D, bev=.001)
    for y in (.018, -.034):
        q.cyl(-.001, y - .009, .002, .0042, .018, INK, n=8)
        plate(q, [(.002, y - .004), (.002, y + .004), (-.03, y + .0022), (-.036, y), (-.03, y - .0022)], .0022, INK, x=.004, bev=0)
    ring(q, (.0045, .0, -.07), (1, 0, 0), .006, .0016, BRASS, n=10, k=4)

    # the hammer is the maul the stakes were driven with
    h = g.part("maul", (0, .058, -.022), dict(kind="swing", axis="x", angle=.95, time=.32))
    with h.at(0, 0, 0, rx=-.72):
        h.lathe(0, -.004, 0, [(.0065, 0), (.0055, .03), (.007, .066), (0, .066)], OAK, n=8)
        h.lathe(0, .058, -.03, [(0, 0), (.0165, 0), (.0185, .003), (.0205, .03), (.0185, .057), (.0165, .06), (0, .06)], OAK, n=12, axis="z")
        for z in (-.022, .016):
            h.lathe(0, .058, z, [(.0185, 0), (.0215, .0005), (.0215, .0075), (.0185, .008)], STEEL_D, n=12, axis="z")
    for s in (-1, 1):
        b.box(s * .0095, .045, -.022, .005, .022, .018, BRASS, bev=.002)
    b.cyl(-.013, .058, -.022, .0035, .026, BRASS, n=8, axis="x")

    # slung below: the bugle, its doubled tube is what the left hand holds
    U = curve([(0, -.062, .5), (0, -.062, .36), (0, -.062, .15), (0, -.074, .118), (0, -.094, .124), (0, -.1, .16), (0, -.1, .29), (0, -.094, .325), (0, -.082, .333)], 2)
    N = len(U) - 1
    with b.at(0, 0, 0):
        b.tube(U[2:], .0068, BRASS, n=7)
    b.lathe(0, -.062, .3, [(.0068, 0), (.0085, .06), (.0115, .12), (.0175, .165), (.03, .197), (.0465, .212), (.0465, .215), (.028, .198), (.014, .17), (0, .16)], BRASS, n=18, axis="z", soft=60)
    b.torus(0, -.062, .5135, .046, .003, BRASS_D, n=18, k=3, axis="z")
    b.lathe(0, -.082, .325, [(.0068, 0), (.0068, .018), (.011, .024), (.0115, .03), (.004, .026), (0, .02)], NICKEL, n=10, axis="z")
    for i in range(9):  # red cord round both tubes
        z = .175 + i * .0125
        b.tube([(.0112 * cos(a), -.081 + .0295 * sin(a), z + .004 * sin(a)) for a in (2 * PI * j / 10 for j in range(10))], .0066, GREEN_D, n=3, closed=True)
    for z in (.14, .4):
        strap(b, [(.0075, .012, z), (.0165, .0, z), (.0125, -.03, z), (.0105, -.062, z), (0, -.0745, z), (-.0105, -.062, z), (-.0125, -.03, z), (-.0165, .0, z), (-.0075, .012, z)], .011, .003, BRASS, side=Z, k=4, sq=.4)

    # colors: a red flag with one line across it, on a staff at the front left
    b.rod((.036, .0, .53), (.05, .285, .505), .0042, OAK, 7, r2=.0032)
    b.box(.026, .058, .5355, .03, .02, .012, BRASS, bev=.003)
    b.ball(.0503, .289, .5046, .0078, BRASS, sub=1)
    fl = g.part("flag", (.0492, .273, .506), dict(kind="tick", axis="y", angle=.22, time=.9))
    rows = []
    for j in range(8):
        t = j / 7
        rows.append([(.016 * sin(t * 7.5 + .5 * v) * t ** .6 - .005 * v, -.012 - .088 * v - .018 * t + (.012 * sin(t * 6) * .6), -.004 - (.165 - (.04 * (1 - abs(2 * v - 1)) if j == 7 else 0)) * t) for v in (0, .25, .5, .75, 1)])
    skin(fl, rows, lambda j, i: CHALK if (i < 2) == (j > 2) else POPPY, double=True, soft=80)

    # poppies come up between the pickets
    S = .031
    poppy(f, (.052, .012, .19), (1, .75, .1), S, .3, [(.034, -.03, .175), (.05, -.022, .18)])
    poppy(f, (.053, .062, .275), (1, 1.1, .2), S * 1.1, 1., [(.034, -.03, .25), (.052, .01, .262)])
    poppy(f, (-.052, .05, .2), (-1, 1, .1), S * 1.05, .6, [(-.034, -.03, .225), (-.05, .0, .21)])
    poppy(f, (-.052, .004, .42), (-1, .6, .2), S, 1.7, [(-.034, -.03, .4), (-.05, -.02, .41)])
    for a, c, w in (((.034, -.034, .17), (.055, .012, .135), .02), ((.034, -.034, .24), (.058, .02, .235), .02), ((-.034, -.034, .23), (-.056, .012, .26), .02), ((-.034, -.034, .4), (-.054, .01, .37), .02)):
        leaf(f, a, c, w, (1 if a[0] > 0 else -1, .6, 0))


# ================================================================ Standing Ovation
GILT = M("dda63c", .32, .5, edge="ffe9a8", vary=.05)
GILT_D = M("a4711f", .42, .45, edge="e8bd62")
VELVET = M("a3122f", .82, 0, edge="e2536a", vary=.1)
VELVET_D = M("5e0a1f", .85, 0, edge="a83048", vary=.08)
STUCCO = M("f6ecd4", .42, 0, edge="ffffff", vary=.03)
LIT_WALL = Mat("ff9a5a", .8, 0, glow=.35, wear=0, dirt=0, vary=.05)
ROSE = M("d81b3c", .62, 0, edge="ff8296", vary=.1)
ROSE_D = M("8e0f28", .7, 0, edge="d8405a", vary=.08)
BLUSH = M("f7b3bd", .6, 0, edge="fff0f0", vary=.08)
BLUSH_D = M("d9707f", .65, 0, edge="f7b3bd")
VINE = M("3f7a3c", .65, 0, edge="8ec474", vary=.14)
KID = M("fbf7ee", .55, 0, edge="ffffff", vary=.03)


def rose(m, p, d, r, turn=0., c=(ROSE, ROSE_D), n=6, fine=True):
    """An open rose on p that looks along d: cups of petals, each turned against the one before"""
    p = Vector(p)
    with aim(m, p, p + Vector(d), roll=turn):
        cups = [(1., .0, .5, c[0]), (.72, .12, .78, c[0]), (.42, .3, .95, c[1])] if fine else [(1., .0, .55, c[0]), (.6, .2, .9, c[1])]
        for q, (k, y0, y1, mat) in enumerate(cups):
            rows = []
            for s, h in ((.35, y0 - .25), (.92, y0 + (y1 - y0) * .55), (1., y1)):
                rows.append([(k * r * s * (1.06 if i % 2 else .94) * sin(PI * (i + q * .7) / n), r * (h + (.06 if i % 2 else -.06) * (s == 1.)), k * r * s * (1.06 if i % 2 else .94) * cos(PI * (i + q * .7) / n)) for i in range(2 * n)] if s == 1. and fine else [(k * r * s * sin(2 * PI * (i + q * .35) / n), r * h, k * r * s * cos(2 * PI * (i + q * .35) / n)) for i in range(n)])
            if fine:
                # the rim has two points for every petal below it
                a, b2, t = rows
                vs = a + b2 + t
                fs = []
                for i in range(n):
                    j = (i + 1) % n
                    fs += [(i, j, n + j, n + i), (n + i, 2 * n + 2 * i + 1, 2 * n + 2 * i), (n + i, n + j, 2 * n + 2 * i + 1), (n + j, 2 * n + (2 * i + 2) % (2 * n), 2 * n + 2 * i + 1)]
                m.faces(vs, fs, mat, soft=50)
                m.faces(t + [(0, r * (y1 - .22), 0)], [(i, (i + 1) % (2 * n), 2 * n) for i in range(2 * n)], c[1], soft=30)
            else:
                m.faces(rows[0] + rows[1] + rows[2] + [(0, r * (y1 - .2), 0)], [(o * n + i, o * n + (i + 1) % n, (o + 1) * n + (i + 1) % n, (o + 1) * n + i) for o in (0, 1) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)], mat, soft=50)


def petal_leaf(m, a, d, L, w, up, mat=VINE):
    a, d, up = Vector(a), Vector(d).normalized(), Vector(up).normalized()
    s = d.cross(up).normalized()
    c = a + d * L * .5
    m.faces([tuple(v) for v in (a, c + s * w + up * L * .08, a + d * L - up * L * .1, c - s * w + up * L * .08, c - up * L * .03)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], mat, soft=20, double=True)


def garland(m, path, step, r, loose=False):
    """Roses along a green rope"""
    P = [Vector(p) for p in path]
    acc = [0]
    for a, b in zip(P, P[1:]):
        acc.append(acc[-1] + (b - a).length)
    m.tube(P, .0065, VINE, n=4)
    k, q = int(acc[-1] / step), 0
    for i in range(k):
        t = (i + .5) * step
        while acc[q + 1] < t:
            q += 1
        a, b = P[q], P[q + 1]
        p = a + (b - a) * ((t - acc[q]) / (acc[q + 1] - acc[q]))
        d = (b - a).normalized()
        o = d.cross(Vector((0, 0, 1)) if abs(d.z) < .8 else Y).normalized()
        o = Matrix.Rotation(i * 2.25, 3, d) @ o
        pale = i % 4 == 2
        rose(m, p + o * .006, o + d * .15, r * (.88 if pale else 1.), i * 1.3, (BLUSH, BLUSH_D) if pale else (ROSE, ROSE_D), n=5)
        for s in (-1, 1):
            petal_leaf(m, p, (Matrix.Rotation(s * 1.75, 3, d) @ o) + d * s * .5, r * 1.5, r * .42, o)


def bouquet(m, k=1., spike=True):
    """Roses in paper round the shaft of a rail spike, its point ahead along Z"""
    for i in range(6):
        a = i * PI / 3
        rose(m, (.052 * k * sin(a), .052 * k * cos(a), .068 * k), (sin(a) * .75, cos(a) * .75, 1), .037 * k, a, (BLUSH, BLUSH_D) if i % 3 == 1 else (ROSE, ROSE_D), n=5)
        a += PI / 6
        petal_leaf(m, (.045 * k * sin(a), .045 * k * cos(a), .03 * k), (sin(a), cos(a), .7), .085 * k, .024 * k, (0, 0, 1))
    N = 12
    rows = [[(k * q * (1 + (.09 if j % 2 else -.09) * w) * sin(2 * PI * j / N), k * q * (1 + (.09 if j % 2 else -.09) * w) * cos(2 * PI * j / N), k * (z + (.012 if j % 2 else 0) * w)) for j in range(N)] for q, z, w in ((.045, -.125, 1), (.016, -.06, .3), (.05, -.005, .6), (.085, .05, 1))]
    skin(m, [r[::-1] for r in rows], lambda j, i: BLUSH if i % 4 < 2 and j != 1 else KID, wrap=True, double=True, soft=30)
    m.lathe(0, 0, -.075 * k, [(.021 * k, 0), (.0235 * k, .004 * k), (.0235 * k, .026 * k), (.021 * k, .03 * k)], GILT, n=10, axis="z")
    if spike:
        m.box(0, -.011 * k, .08 * k, .022 * k, .022 * k, .13 * k, STEEL, bev=.002)
        with m.at(0, 0, 0, rz=PI / 4):
            m.lathe(0, 0, .143 * k, [(.0155 * k, 0), (.013 * k, .03 * k), (0, .068 * k)], STEEL, n=4, axis="z", soft=20)


@fused("spiker+whip", muzzle=[0, -.02, .25], line="#ff8a9c", junk=[[.03, 0, .05], [-.03, 0, .05], [0, -.09, .06]], mag=[.07, -.12, .28], off=[.12, -.12, .16], act=[.08, -.08, .26],
       flash=dict(kind="bloom", col="#ffd9a0", size=.5),
       fx=[dict(kind="glow", at=[0, .07, .14], when="always", col="#ffb060", n=2), dict(kind="spark", at=[0, .12, .2], when="fire", col="#ff9ab0", n=9), dict(kind="spark", at=[0, .05, .24], when="fire", col="#fff0c0", n=5)])
def standing_ovation(g):
    b = g.body
    # the handle: the staff that knocks three times before the curtain, velvet held by rows of gilt nails
    b.lathe(0, 0, 0, [(.0195, -.108), (.022, -.09), (.0215, -.03), (.0225, .02), (.0205, .05)], VELVET, n=16, axis="z", soft=60)
    for i in range(3):
        for j in range(9):
            a = i * 2 * PI / 3 + j * .32
            z = -.088 + .0155 * j
            boss_at(b, a, .0218, z)
    b.lathe(0, 0, 0, [(.0195, -.124), (.0255, -.12), (.027, -.114), (.0245, -.106), (.0215, -.103)], GILT, n=16, axis="z", soft=50)
    b.lathe(0, 0, 0, [(.0205, .036), (.027, .04), (.027, .048), (.022, .054), (.03, .066), (.042, .078)], GILT, n=16, axis="z", soft=50)
    # behind it the iron it knocks with: the head of a rail spike on a spring
    k = g.part("knock", (0, 0, -.12), dict(kind="slide", by=[0, 0, -.045], back=.25))
    k.box(0, -.0085, -.03, .017, .017, .09, STEEL_D, bev=.002)
    k.lathe(0, .003, -.092, [(0, 0), (.02, .001), (.0265, .006), (.0255, .015), (.0125, .026)], STEEL_D, n=10, axis="z", soft=40)
    with b.at(0, 0, -.123, rx=-PI / 2):
        spring(b, .0135, .0028, .03, 3, GILT, seg=9, n=4)
    opera_box(g)


def boss_at(m, a, r, z):
    with aim(m, (r * sin(a), r * cos(a), z), (2 * r * sin(a), 2 * r * cos(a), z)):
        m.lathe(0, 0, 0, [(.0046, -.0005), (0, .0032)], GILT, n=6)


def opera_box(g):
    b = g.body
    C, R = .145, .086
    at = lambda f, r, y: (r * sin(f), y, C + r * cos(f))
    # below: a bracket of gilded leaves that runs out in a drop
    b.lathe(0, 0, C, [(0, -.148), (.008, -.143), (.0095, -.135), (.005, -.127), (.018, -.114), (.026, -.102), (.045, -.086), (.079, -.066), (R + .003, -.058), (R + .003, -.05), (R - .004, -.046)], GILT, n=20, soft=40)
    for i in range(8):
        f = PI / 8 + i * PI / 4
        strap(b, [at(f, .012, -.117), at(f, .03, -.103), at(f, .055, -.087), at(f, .08, -.07), at(f, .097, -.058), at(f, .1, -.048)], keys((0, .006), (.6, .03), (.9, .018), (1, .006)), .006, STUCCO if i % 2 else GILT, side=(cos(f), 0, -sin(f)), k=4, sq=.5)
    # the front of the box
    b.lathe(0, 0, C, [(R - .004, -.046), (R + .002, -.03), (R - .001, -.008), (R - .006, .006)], STUCCO, n=20, soft=60)
    b.lathe(0, 0, C, [(R - .006, .006), (R + .004, .009), (R + .004, .016), (R - .002, .018)], GILT, n=20, soft=40)
    b.torus(0, .0225, C, R - .003, .0088, VELVET, n=20, k=5)
    b.lathe(0, 0, C, [(R - .008, .018), (R - .012, -.03), (0, -.03)], VELVET_D, n=16)
    # swags and rosettes round it
    for i in range(7):
        f = (i - 3) * .62
        b.tube([at(f + .31 * q, R + .0035 + .002 * (1 - q * q), -.004 - .023 * (1 - q * q)) for q in (-1, -.5, 0, .5, 1)], .0042, GILT, n=3)
        p = at(f + .31, R + .001, -.003)
        if i < 6:
            with aim(b, p, at(f + .31, R + 1, -.003)):
                b.lathe(0, 0, 0, [(.009, -.001), (.008, .003), (0, .006)], GILT, n=7)
    # the wall behind, warm from the lamp, and two columns
    f0, f1, n = 1.75, 2 * PI - 1.75, 10
    F = [f0 + (f1 - f0) * i / n for i in range(n + 1)]
    skin(b, [[at(f, .071, y) for f in F] for y in (-.03, .125)][::-1], LIT_WALL, soft=70)
    skin(b, [[at(f, .078, y) for f in F] for y in (.01, .125)], STUCCO, soft=70)
    for i in range(1, n, 2):
        f = F[i]
        b.tube([at(f - .11, .0785, .035), at(f + .11, .0785, .035), at(f + .11, .0785, .1), at(f, .0785, .113), at(f - .11, .0785, .1)], .0022, GILT, n=3, closed=True)
    for f in (f0 - .06, f1 + .06):
        p = at(f, .077, 0)
        b.lathe(p[0], .022, p[2], [(.0115, 0), (.0115, .006), (.0078, .011), (.0072, .075), (.0085, .08), (.0125, .092), (.0125, .101)], GILT, n=10, soft=40)
    # curtains gathered to both sides, a tie with a tassel round each
    for s in (-1, 1):
        rows = []
        for y, w, r in ((.128, .62, .07), (.1, .56, .071), (.075, .36, .073), (.058, .2, .074), (.04, .3, .073), (.012, .38, .066)):
            rows.append([at(s * (1.66 - w * q / 7), r + (.0065 if q % 2 else -.0035), y) for q in range(8)][::s])
        skin(b, rows, VELVET, double=True, soft=70)
        p = at(s * 1.56, .078, .058)
        b.ball(*p, .0075, GILT, sub=1)
        b.lathe(p[0], p[1] - .034, p[2] + .002, [(.006, 0), (.0045, .016), (.0055, .02), (.002, .028)], GILT, n=6)
    # the roof jumps when the house comes down
    t = g.part("roof", (0, .128, C), dict(kind="slide", by=[0, .035, 0], back=.4))
    t.lathe(0, 0, 0, [(.0, -.002), (.076, -.002), (.088, .0), (.094, .006), (.094, .012), (.083, .019)], GILT, n=20, soft=35)
    t.lathe(0, 0, 0, [(.083, .02), (.08, .036), (.069, .054), (.05, .069), (.027, .079), (.012, .084)], VELVET, n=20, soft=70)
    for i in range(8):
        f = i * PI / 4
        t.tube([(r * sin(f), y, r * cos(f)) for r, y in ((.084, .02), (.081, .037), (.07, .055), (.051, .07), (.028, .08), (.01, .085))], .004, GILT, n=3)
    t.lathe(0, 0, 0, [(.013, .08), (.016, .085), (.011, .09), (.007, .096), (.014, .108), (.0095, .12), (.003, .125), (.0, .142)], GILT, n=10, soft=50)
    # its valance: scallops with a gold hem
    m = 24
    lo = lambda i: -.012 - .017 * abs(sin(PI * i / 4)) ** .8
    q = [-2.02 + 4.04 * i / m for i in range(m + 1)]
    skin(t, [[(.0905 * sin(f), .001, .0905 * cos(f)) for f in q], [(.0915 * sin(f), lo(i), .0915 * cos(f)) for i, f in enumerate(q)]][::-1], VELVET, double=True, soft=70)
    t.tube([(.092 * sin(f), lo(i), .092 * cos(f)) for i, f in enumerate(q)], .0026, GILT, n=3)
    # a pair of white gloves that will not stop
    for s in (-1, 1):
        h = g.part("hand" + ("l" if s > 0 else "r"), (s * .043, .004, C + .058), dict(kind="tick", axis="z" if s > 0 else "-z", angle=.26, time=.16))
        with h.at(0, 0, 0, rx=.42, s=1.32):
            glove(h, s)
    # opera glasses left on the cushion
    with b.at(*at(1.02, R - .004, .0385), ry=1.02, rx=.12):
        for s in (-1, 1):
            b.lathe(s * .0105, 0, -.017, [(0, .001), (.0065, 0), (.0072, .003), (.0066, .015), (.0085, .02), (.0095, .033), (.008, .034), (0, .031)], KID if 0 else GILT, n=10, axis="z")
        b.cyl(-.006, 0, -.002, .0032, .012, KID, n=6, axis="x")
    # the hook the garland hangs from
    b.tube(curve([(0, -.03, C + R - .002), (0, -.032, C + R + .02), (0, -.05, C + R + .03), (0, -.062, C + R + .018)], 2), .0052, GILT, n=5)
    l = g.part("lash", (0, -.055, C + R + .02), dict(kind="lash"))
    P = [(0, .0, 0), (.0, -.012, .02)]
    for i in range(11):
        a = PI * .42 - i * 2 * PI / 11
        r = .112 + .0015 * i
        y, z = r * sin(a), r * cos(a)
        P.append((-.045 + .0052 * i - .38 * y, -.125 + y, .035 + z))
    P += [(.045, -.012, .055), (.075, -.02, .12), (.08, -.045, .175)]
    P = curve(P, 2)
    garland(l, P, .053, .0355)
    e, d = Vector(P[-1]), (Vector(P[-1]) - Vector(P[-3])).normalized()
    q = Z.rotation_difference(d).to_euler("XYZ")
    l.stack.append(l.stack[-1] @ Matrix.Translation(e + d * .06) @ q.to_matrix().to_4x4())
    bouquet(l, .8)
    l.stack.pop()

    x = g.loose("x_link")
    x.tube([(0, 0, -.075), (0, .004, 0), (0, 0, .075)], .013, VINE, n=5)
    rose(x, (0, .012, -.02), (.2, 1, .1), .058, .4, n=6)
    rose(x, (.012, -.012, .035), (-.3, -1, .2), .046, 1.4, (BLUSH, BLUSH_D), n=5)
    for a, d in (((0, 0, .04), (1, .2, .5)), ((0, 0, .05), (-1, .3, .4)), ((0, 0, -.05), (1, .3, -.5)), ((0, 0, -.04), (-1, .1, -.5))):
        petal_leaf(x, a, d, .085, .024, (0, 1, 0))
    bouquet(g.loose("x_hook"), 1.5)


def glove(m, s):
    """A gloved hand that stands up from a gold cuff, its palm toward the middle"""
    def draw(t):
        loft(t, [(0, .02, 0, .0085, .012), (0, .034, 0, .0085, .0125), (0, .05, .001, .009, .0175), (0, .066, .001, .0085, .0185)], KID, n=10, step=3)
        for i, (z, L, a) in enumerate(((-.0145, .021, -.16), (-.005, .029, -.04), (.0055, .028, .07), (.0155, .021, .22))):
            loft(t, [(0, .062, z, .0052, .0052), (-s * .001, .066 + L * .5, z + a * L * .5, .0052, .005), (-s * .004, .066 + L, z + a * L, .004, .004)], KID, n=8, step=2)
        loft(t, [(0, .042, .012, .0055, .006), (-s * .003, .054, .026, .0052, .0056), (-s * .005, .068, .033, .0042, .0044)], KID, n=8, step=2)
    cast(m, KID, draw, voxel=.0026, smooth=3, tris=230)
    m.lathe(0, 0, 0, [(.009, -.02), (.0095, .01), (.0135, .014), (.0145, .022), (.0115, .026)], VELVET_D, n=10)
    m.torus(0, .023, 0, .0125, .0022, GILT, n=10, k=4)
