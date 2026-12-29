"""Fused guns that want steady feet: a ship's anchor, a street main, an ice block in its tongs, a trophy with a pearl in it, a railway signal box."""
from fuse_lib import *


def globe(m, c, r, mat, n=24, k=12, inside=False, a0=-90, a1=90, soft=80):
    """A round ball made of rings. inside: only its far wall is seen"""
    P = [(max(0, r * cos(math.radians(a0 + (a1 - a0) * i / k))), r * sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]
    P = [(0 if q < 1e-4 else q, y) for q, y in P]
    m.lathe(*c, P[::-1] if inside else P, mat, n=n, soft=soft)


def ngrip(m, st, mat, n=12, p=2.3):
    """A handle that hangs down through stations (y, z, half width, half depth)"""
    vs, fs = [], []
    ring_ = oval(1, 1, n, p)
    for y, z, a, d in st:
        vs += [(u * a, y, z + w * d) for u, w in ring_]
    for i in range(len(st) - 1):
        for j in range(n):
            q = (j + 1) % n
            fs.append((i * n + j, i * n + q, i * n + n + q, i * n + n + j))
    fs += [tuple(range(n)), tuple(range((len(st) - 1) * n, len(st) * n))]
    solid(m, vs, fs, mat)


# ================================================================ Anchor: the whole gun is one, crown first, and the ring goes to the shoulder
AIRON = M("3a4c6e", .4, .3, edge="9db4d6", vary=.08, scale=7)
AIRON_D = M("1d2636", .5, .3, edge="60738f")
AWHITE = M("ece8dc", .5, 0, edge="ffffff", vary=.06, scale=9)
AROPE = M("e9dfc6", .85, 0, vary=.1, scale=20)
CORAL = M("e8674c", .42, .05, edge="ffb59c")
ASTEEL = M("b8c4cc", .32, .5, edge="f2f8fa")
ABAR = M("f1ece0", .7, 0, vary=.05)
ASTAR = M("f6a04a", .6, 0, edge="ffd79a")


def clink(m, p, d, up, L, w, r, mat, stud=True, n=3, seg=10):
    """One stud link of a ship's chain, lying along d, flat side facing up"""
    p, d = Vector(p), Vector(d).normalized()
    s = d.cross(Vector(up)).normalized()
    pts = []
    for i in range(seg):
        a = 2 * PI * i / seg
        c, q = cos(a), sin(a)
        pts.append(p + d * (math.copysign(abs(c) ** .8, c) * L / 2) + s * (math.copysign(abs(q) ** .8, q) * w / 2))
    m.tube(pts, r, mat, n=n, closed=True)
    if stud:
        m.rod(p - s * w * .5, p + s * w * .5, r * .75, mat, 4)


def barnacle(m, p, d, r, h=.6):
    with aim(m, p, Vector(p) + Vector(d)):
        m.lathe(0, -.002, 0, [(r, 0), (r * .8, r * h * .6), (r * .5, r * h * 1.2), (r * .34, r * h * 1.15), (0, r * h * .5)], ABAR, n=7)


CANT = -.72


@fused("harpoon+spiker", muzzle=[0, .035, .6], L=dict(p=[0, -.118, .2]), mag=[0, .035, .5], off=[.06, .05, .16], act=[.085, -.05, .16],
       junk=[[-.03, .03, -.1], [.0, .066, .13], [-.03, .05, .225], [.03, .045, .4]],
       flash=dict(kind="spit", col="#dff2f6", size=.5), fx=[dict(kind="spark", at=[0, .0, .2], when="fire", col="#ffd9a0", n=6), dict(kind="steam", at=[0, .04, .5], when="fire", col="#e6f6fa", n=5), dict(kind="drip", at=[-.12, -.1, .24], when="always", col="#bfe4ee", n=1)])
def anchor(g):
    """An admiralty anchor held by its ring: the crown is the muzzle, the arms sweep back past the hands, the timber stock lies across, a windlass under the shank pays out the chain."""
    b = g.body
    Yc = .035
    R, zc = .232, .235
    def arc(a, k=1.):
        return Vector((0, R * k * sin(a), zc + R * k * cos(a) * 1.02))
    def iron(t):
        with t.at(0, Yc, 0, rz=CANT):
            for s in (-1, 1):
                P = [arc(s * PI * .57 * i / 14) for i in range(15)]
                sweep(t, P, oval(1, 1, 12, 2.6), AIRON, scale=lambda q: (.0285 - .013 * q, .031 - .015 * q))
            t.ball(0, 0, .455, .044, AIRON, sub=3, s=(.95, 1.25, .9))
            # shoulders between shank and arms
            for s in (-1, 1):
                t.rod((0, 0, .36), (0, s * .09, .435), .02, AIRON, 10, r2=.022)
        with t.at(0, Yc, 0):
            sweep(t, [(0, 0, -.2 + .66 * i / 8) for i in range(9)], oval(1, 1, 12, 3.2), AIRON, scale=lambda q: (.0195 + .010 * q, .0215 + .0125 * q))
            t.ball(0, 0, -.198, .032, AIRON, sub=3, s=(.8, 1, 1.1))
            t.box(0, -.032, .058, .062, .064, .074, AIRON, bev=.012)
            t.cyl(0, 0, .44, .034, .075, AIRON, n=16, axis="z", r2=.03)
        # the neck of the grip and the cheeks of the windlass
        t.box(0, -.022, -.002, .036, .05, .062, AIRON, bev=.01)
        for s in (-1, 1):
            strap(t, [(s * .022, .03, .2), (s * .046, .008, .2), (s * .052, -.04, .2), (s * .046, -.09, .2)], keys((0, .075), (.6, .05), (1, .034)), .013, AIRON, side=Z)
    cast(b, AIRON, iron, voxel=.0042, tris=2050)
    # muzzle
    b.lathe(0, Yc, .508, [(.03, -.004), (.034, .002), (.034, .011), (.029, .015), (.019, .015), (.017, -.03), (0, -.03)], ASTEEL, n=18, axis="z")
    # flukes: broad palms in red lead with a white rim, each ending in a bill
    with b.at(0, Yc, 0, rz=CANT):
        for s in (-1, 1):
            a = s * PI * .47
            c = arc(a, .955)
            nrm = (Vector((0, 0, zc)) - c).normalized()
            tan = Vector((0, cos(a), -sin(a))) * s
            pal = [(-.062, .0), (-.056, .024), (-.034, .048), (-.006, .06), (.022, .058), (.048, .04), (.074, .014), (.088, 0)]
            out = [(w, u) for u, w in pal] + [(-w, u) for u, w in pal[1:-1][::-1]]
            for k, th, mt, lift in ((1, .005, AWHITE, .003), (.84, .011, CORAL, 0)):
                vs = []
                for q in (0, 1):
                    vs += [c + nrm * (lift + th * q - .10 * (w * w) * -6) + Vector((w * k, 0, 0)) + tan * ((u - .008) * k + .008) for w, u in out]
                n = len(out)
                solid(b, vs, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mt, 40)
            e, f = arc(s * PI * .555), arc(s * PI * .62)
            b.rod(e, f, .0165, AIRON, 10, r2=.004)
            for q in (.03, -.025):
                screw(b, c + nrm * .014 + tan * q, nrm, .0065, ASTEEL, .003)
        # the stock: two baulks of white timber bound with iron hoops
        def half(q):
            return .0245 - .0095 * abs(2 * q - 1) ** 1.3
        N = 7
        sweep(b, [(-.185 + .37 * i / (N - 1), 0, .058) for i in range(N)], oval(1, 1, 8, 6), AWHITE, scale=lambda q: (half(q), half(q)))
        for x in (-.15, -.088, .088, .15):
            h = half((x + .185) / .37) + .0022
            sweep(b, [(x - .007, 0, .058), (x + .007, 0, .058)], oval(1, 1, 8, 6), AIRON_D, scale=lambda q: (h, h))
        for x in (-.118, .118):
            screw(b, (x, half((x + .185) / .37), .058), (0, 1, 0), .0055, ASTEEL, .003)
    # the ring, wrapped in rope where it meets the shoulder
    rc = Vector((0, -.022, -.243))
    RR = .072
    b.torus(*rc, RR, .0105, AIRON_D, n=26, k=8, axis="x")
    for i in range(17):
        a = math.radians(118 + i * 11.5)
        p = rc + Vector((0, RR * sin(a), RR * cos(a)))
        with aim(b, p - Vector((0, cos(a), -sin(a))) * .0078, p + Vector((0, cos(a), -sin(a))) * .0078):
            b.lathe(0, 0, 0, [(.012, 0), (.0168, .004), (.0168, .0115), (.012, .0155)], AROPE, n=9)
    b.cyl(-.032, Yc, -.2, .0105, .064, ASTEEL, n=12, axis="x", bev=.002)
    # grip: a belaying pin
    with b.at(0, -.03, .0, rx=.16):
        b.lathe(0, 0, 0, [(0, -.128), (.012, -.126), (.021, -.118), (.0235, -.105), (.0225, -.085), (.0195, -.055), (.0185, -.03), (.021, -.014), (.0265, -.008), (.0265, .0), (.02, .004)], WALNUT.but(color="a4653a"), n=14)
        for y in (-.097, -.0925):
            b.torus(0, y, 0, .0235, .0022, AROPE, n=12, k=4)
    trigger(b, .04, -.018, CORAL, AIRON_D, z1=.1, low=-.075)
    # barnacles in two colonies and a starfish on the shank
    for p, d, r in (((-.026, .05, .39), (-.8, .6, 0), .011), ((-.033, .034, .375), (-1, .1, 0), .0085), ((-.031, .044, .408), (-1, .3, 0), .007)):
        barnacle(b, p, d, r)
    with b.at(0, Yc, 0, rz=CANT):
        for a, x, r in ((.62, .026, .011), (.72, .02, .009), (.55, .025, .0075), (-.8, -.022, .011), (-.9, -.021, .008)):
            p = arc(a)
            barnacle(b, p + Vector((x, 0, 0)), (math.copysign(1, x), .15, 0), r)
        p = arc(.34, 1.0)
        with aim(b, p + Vector((.024, 0, 0)), p + Vector((1, .0, 0)), roll=.5):
            st = [((.030 if i % 2 == 0 else .0105) * cos(PI * i / 5), (.030 if i % 2 == 0 else .0105) * sin(PI * i / 5)) for i in range(10)]
            vs = [(x, 0, z) for x, z in st] + [(x * .82, .005, z * .82) for x, z in st] + [(0, .010, 0)]
            solid(b, vs, [tuple(range(10))] + [(i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10)] + [(10 + i, 10 + (i + 1) % 10, 20) for i in range(10)], ASTAR, 20)
    # the bow of the cradle that the left hand holds
    sweep(b, [(-.056, -.098, .2), (-.03, -.112, .2), (0, -.115, .2), (.03, -.112, .2), (.056, -.098, .2)], oval(1, 1, 10, 2.6), AROPE, scale=lambda q: (.015, .032))
    # the driving spring round the shank, and white draft marks
    b.tube([((.0345 + .003 * i / 60) * cos(2 * PI * i / 12), Yc + (.0375 + .003 * i / 60) * sin(2 * PI * i / 12), .262 + .088 * i / 60) for i in range(61)], .0052, COPPER, n=5)
    for z in (.255, .357):
        b.lathe(0, Yc, z, [(.028, -.006), (.045, -.0045), (.045, .0045), (.028, .006)], ASTEEL, n=16, axis="z")
    for i in range(6):
        for s in (-1, 1):
            b.box(s * .0218, Yc - .009, -.155 + i * .024, .0022, .018 if i % 3 == 0 else .010, .0045, AWHITE, bev=0)
    # chain from the windlass to the muzzle
    zs = [.262 + .0262 * i for i in range(7)]
    for i, z in enumerate(zs):
        y = -.012 - .012 * sin(PI * i / 6)
        clink(b, (0, y, z), (0, 0, 1), (1, 0, 0) if i % 2 else (0, 1, 0), .038, .024, .004, ASTEEL, seg=8)
    # windlass
    w = g.part("windlass", (0, -.04, .2), dict(kind="step", axis="x", angle=1.05, time=.35))
    w.cyl(-.04, 0, 0, .031, .08, AIRON_D, n=16, axis="x")
    for s in (-1, 1):
        w.lathe(s * .034 - .004, 0, 0, [(.03, 0), (.056, 0), (.058, .002), (.058, .006), (.056, .008), (.03, .008)], CORAL, n=22, axis="x")
    for k, x in enumerate((-.013, .013)):
        for i in range(8):
            a = 2 * PI * (i + .5 * (k % 2)) / 8
            clink(w, (x, .038 * sin(a), .038 * cos(a)), (0, cos(a), -sin(a)), (0, sin(a), cos(a)) if (i % 2) else (1, 0, 0), .038, .019, .0045, ASTEEL, stud=False, seg=8)
    w.cyl(-.066, 0, 0, .009, .132, ASTEEL, n=10, axis="x", bev=.002)
    # brake lever on the left cheek
    l = g.part("brake", (.066, -.04, .2), dict(kind="swing", axis="x", angle=-.5, time=.4))
    boss(l, -.003, 0, 0, [(.02, 0), (.02, .008), (.014, .012), (0, .012)], AIRON_D, 1, 14)
    strap(l, [(.004, .0, .0), (.005, .035, -.028), (.007, .07, -.065), (.008, .088, -.098)], keys((0, .02), (1, .012)), .007, AIRON_D, side=(0, .7, .7))
    l.ball(.0085, .094, -.108, .0155, CORAL, sub=2)
    # the iron in the crown
    h = g.part("iron", (0, Yc, .5), dict(kind="drop", by=[0, 0, .16]), )
    h.cyl(0, 0, -.02, .0145, .055, ASTEEL, n=12, axis="z")
    h.torus(0, 0, .03, .0155, .005, CORAL, n=14, k=5, axis="z")
    for s in (-1, 1):
        with h.at(0, 0, 0, rz=CANT):
            solid(h, [(.004, 0, .115), (-.004, 0, .115), (.005, s * .03, .052), (-.005, s * .03, .052), (.008, s * .008, .07), (-.008, s * .008, .07), (.009, 0, .035), (-.009, 0, .035)], [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (0, 2, 4, 6), (1, 7, 5, 3), (0, 6, 7, 1)], ASTEEL, 20)
    # the thrown one: a light anchor of its own
    x = g.loose("x_harpoon")
    x.cyl(0, 0, -.36, .02, .62, AIRON, n=8, axis="z", r2=.026)
    for s in (-1, 1):
        P = [Vector((0, s * .165 * sin(PI * .56 * i / 8), .13 + .17 * cos(PI * .56 * i / 8))) for i in range(9)]
        sweep(x, P, oval(1, 1, 8, 2.4), AIRON, scale=lambda q: (.026 - .01 * q, .026 - .01 * q))
        solid(x, [(-.05, s * .152, .15), (.05, s * .152, .15), (.058, s * .15, .105), (0, s * .19, .02), (-.058, s * .15, .105), (0, s * .125, .12)], [(0, 1, 2, 3, 4), (0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5)], CORAL, 20)
    x.lathe(0, 0, .28, [(.03, -.02), (.034, 0), (.03, .02), (.036, .035), (.018, .1), (0, .19)], ASTEEL, n=8, axis="z")
    x.cyl(-.15, 0, -.27, .017, .3, AWHITE, n=8, axis="x")
    x.torus(0, 0, -.4, .05, .013, ASTEEL, n=14, k=5, axis="x")


# ================================================================ Water Main: dug up with its valve, its elbow and the cover from the street
WIRON = M("8d9ca8", .42, .3, edge="d6e4ee", vary=.09, scale=8)
WIRON_D = M("414e5b", .5, .3, edge="8b9dad", vary=.1, scale=12)
WBLUE = M("1f56c8", .34, .12, edge="8fb6ff")
WBRASS = M("dba84a", .32, .5, edge="ffe5a6")
WLEAD = M("c3c8cc", .5, .3, edge="ffffff")
WRUB = M("22304a", .75, 0, edge="5f759c", vary=.05)
WPLATE = M("f3f2ea", .3, 0, edge="ffffff", vary=.02)
WATER = Mat("57d2e6", .1, glow=.35, wear=0, dirt=0, vary=.1, scale=14)
WCANV = M("e6e1d2", .8, 0, vary=.08, scale=22)


def flange(m, p, d, R, r, th, mat, n=8, bolt=WBRASS, nr=.0085, back=True, seg=22, phase=.0):
    """A pipe's collar with a raised face and square-headed bolts through it, d: along the pipe"""
    p, d = Vector(p), Vector(d).normalized()
    with aim(m, p, p + d):
        m.lathe(0, 0, 0, [(r, -th * .5), (R, -th * .5), (R, th * .5 - .003), (R - .003, th * .5), (r, th * .5)], mat, n=seg)
        for i in range(n):
            a = 2 * PI * (i + phase) / n
            q = (R + r) * .5 + .002
            with m.at(q * sin(a), 0, q * cos(a), ry=a):
                m.box(0, th * .5 - .001, 0, nr * 2, nr * 1.05, nr * 2, bolt, bev=0, taper=(.82, .82))
                if back:
                    m.cyl(0, -th * .5 - nr * .9, 0, nr * .8, nr, bolt, n=4)


@fused("hose+spiker", muzzle=[0, 0, .47], L=dict(p=[0, -.115, .2]), mag=[0, .12, -.074], off=[.14, .06, .0], act=[.1, .2, .16],
       junk=[[-.05, .02, .02], [.05, .02, .02], [-.045, .035, .3], [.045, .035, .3]],
       flash=dict(kind="ring", col="#c8f2ff", size=.6), fx=[dict(kind="steam", at=[.07, .02, .3], when="fire", col="#d6f6ff", n=8), dict(kind="drip", at=[0, -.07, .3], when="always", col="#8fe0f2", n=2), dict(kind="steam", at=[-.08, .11, -.07], when="fire", col="#d6f6ff", n=5)])
def water_main(g):
    """A street main in cast iron: the elbow stands up behind the hand under its round cover, the sluice valve sits in the middle under a great blue wheel, the last length rides on a spring."""
    b = g.body
    r = .047
    # elbow and barrel of the valve: one casting
    el = [(0, .092 - .092 * cos(PI / 2 * i / 10), .012 - .086 * sin(PI / 2 * i / 10)) for i in range(11)]
    def iron(t):
        sweep(t, [(0, 0, .09), (0, 0, .045)] + el + [(0, .106, -.074)], oval(1, 1, 20), WIRON, scale=lambda q: r)
        t.cyl(0, 0, .02, r, .3, WIRON, n=20, axis="z")
        # the belly of the valve: the gate slides down into it
        t.ball(0, .0, .2, .06, WIRON, sub=3, s=(1.02, 1.25, .95))
        t.cyl(0, .02, .2, .05, .068, WIRON, n=20, r2=.052)
        t.cyl(0, -.098, .2, .024, .06, WIRON, n=14)
        # ribs down the sides
        for s in (-1, 1):
            t.box(s * .056, -.05, .2, .016, .12, .016, WIRON, bev=.004)
        # root of the grip
        t.box(0, -.072, .002, .042, .05, .062, WIRON, bev=.012)
        t.box(0, -.052, .05, .03, .03, .06, WIRON, bev=.008)
    cast(b, WIRON, iron, voxel=.0042, tris=1150)
    # the coupling for the hose, on the side away from the arm
    with aim(b, (.036, .03, -.044), (.06, .03, -.05)):
        b.lathe(0, 0, 0, [(.032, 0), (.032, .010), (.036, .014), (.036, .026), (.029, .030), (.0245, .030)], WBRASS, n=14)
        for i in range(4):
            a = PI / 4 + PI / 2 * i
            b.box(.038 * sin(a), .014, .038 * cos(a), .014, .012, .014, WBRASS, bev=.003, ry=a)
    hp = curve([(.062, .03, -.05), (.1, .022, -.056), (.15, -.012, -.072), (.18, -.06, -.1)], 3)
    b.tube(hp, .0235, WCANV, n=9)
    with aim(b, hp[-1], Vector(hp[-1]) * 2 - Vector(hp[-2])):
        b.lathe(0, 0, 0, [(.024, -.02), (.029, -.018), (.029, 0), (.022, .004), (0, .004)], WBRASS, n=12)
    # flanges
    flange(b, (0, 0, .066), (0, 0, -1), .079, r, .017, WIRON, n=8, back=False)
    b.lathe(0, 0, .0785, [(r, -.003), (.074, -.003), (.074, .003), (r, .003)], WLEAD, n=18, axis="z")
    flange(b, (0, 0, .091), (0, 0, -1), .079, r, .017, WIRON, n=0)
    flange(b, (0, .099, -.074), (0, 1, 0), .079, r, .016, WIRON, n=0)
    flange(b, (0, 0, .292), (0, 0, -1), .079, r, .017, WIRON, n=8, phase=.5)
    # bonnet of the valve
    b.lathe(0, .078, .2, [(.05, -.006), (.073, -.006), (.075, -.003), (.075, .012), (.072, .015), (.045, .016), (.036, .024), (.024, .04), (.022, .052), (.0, .052)], WIRON, n=22)
    for i in range(6):
        a = PI / 6 + PI / 3 * i
        with b.at(.0615 * sin(a), .092, .2 + .0615 * cos(a), ry=a):
            b.box(0, 0, 0, .0165, .010, .0165, WBRASS, bev=0, taper=(.82, .82))
    # yoke
    for s in (-1, 1):
        sweep(b, curve([(0, .092, .2 + s * .037), (0, .115, .2 + s * .044), (0, .15, .2 + s * .038), (0, .172, .2 + s * .014)], 4), oval(1, 1, 8, 3), WIRON, scale=lambda q: (.0105, .0065))
    b.lathe(0, .166, .2, [(.0, 0), (.02, 0), (.022, .003), (.022, .013), (.018, .017), (0, .017)], WBRASS, n=6)
    spring(b.at(0, .131, .2), .0155, .0036, .034, 3.5, COPPER, seg=8, n=4)
    b.stack.pop()
    # white enamel plate: what runs below
    for s in (-1, 1):
        with b.at(s * .0655, -.004, .2, ry=s * PI / 2):
            b.prism([(-.022, -.026), (.022, -.026), (.022, .026), (-.022, .026)], .008, WPLATE, bev=.0025)
            for k in (-1, 0, 1):
                strap(b, [(-.015 + .03 * i / 6, k * .0125 + .0032 * sin(i / 6 * 3 * PI), .0045) for i in range(7)], .0042, .002, WBLUE, side=Y, k=4, sq=1)
    # grip: rubber sleeves on a square key
    ngrip(b, [(-.06, .001, .0165, .023), (-.09, -.004, .0165, .0215), (-.165, -.016, .0165, .0215)], WIRON_D, n=8, p=4)
    for i in range(5):
        y = -.076 - i * .0168
        z = -.001 - (i * .0168 + .016) * .16
        ngrip(b, [(y, z, .0175, .0245), (y - .003, z - .0005, .0205, .027), (y - .012, z - .002, .0205, .027), (y - .015, z - .0024, .0175, .0245)], WRUB, n=8, p=2.8)
    ngrip(b, [(-.16, -.0145, .021, .027), (-.172, -.0165, .021, .027), (-.176, -.017, .017, .023)], WBRASS, n=10, p=3)
    trigger(b, .046, -.066, WBLUE, WIRON_D, z1=.108, low=-.12)
    # left hand: a capped tapping under the valve
    b.lathe(0, -.16, .2, [(0, 0), (.013, 0), (.016, .003), (.016, .012), (.026, .014), (.028, .018), (.028, .03), (.0235, .034)], WBRASS, n=14)
    b.lathe(0, -.13, .2, [(.0215, 0), (.0225, .01), (.0215, .038)], WRUB, n=14)
    for k in range(3):
        b.torus(0, -.12 + k * .011, .2, .022, .0028, WRUB, n=12, k=3)
    # the ways on which the nozzle slides
    b.cyl(0, 0, .3, .0385, .082, WBRASS, n=20, axis="z")
    b.tube([(.0465 * cos(2 * PI * i / 12), .0465 * sin(2 * PI * i / 12), .306 + .05 * i / 50) for i in range(51)], .0062, COPPER.but(color="e08a58"), n=5)
    # the last length: bell mouth, driven forward by the water
    n = g.part("mouth", (0, 0, .4), dict(kind="slide", by=[0, 0, -.034], back=.3))
    n.lathe(0, 0, 0, [(.039, -.04), (.058, -.04), (.06, -.037), (.06, -.028), (.054, -.024), (.052, .01), (.056, .022), (.056, .03)], WIRON, n=24, axis="z")
    flange(n, (0, 0, .042), (0, 0, -1), .088, .044, .02, WIRON, n=8, nr=.0095, back=False)
    n.lathe(0, 0, .052, [(.066, 0), (.066, .006), (.062, .009), (.05, .009), (.046, .004), (.042, -.04)], WLEAD, n=18, axis="z")
    n.lathe(0, 0, .036, [(.045, 0), (.034, .003), (.018, .012), (0, .015)], WATER, n=18, axis="z")
    n.torus(0, 0, -.004, .0525, .0045, WBLUE, n=20, k=4, axis="z")
    # wheel
    w = g.part("wheel", (0, .196, .2), dict(kind="step", axis="y", angle=1.05, time=.4))
    N = 34
    w.tube([(.128 * sin(2 * PI * i / N), 0, .128 * cos(2 * PI * i / N)) for i in range(N)], .0122, WBLUE, n=7, closed=True)
    for i in range(6):
        a = PI / 3 * i
        P = [(q * sin(a + s), y, q * cos(a + s)) for q, s, y in ((.018, 0, -.004), (.045, .16, -.007), (.08, .13, -.007), (.108, .02, -.003), (.126, -.03, 0))]
        strap(w, P, keys((0, .021), (.6, .013), (1, .018)), .012, WBLUE, side=Vector((cos(a), 0, -sin(a))), k=5, sq=.8)
    w.lathe(0, -.02, 0, [(.0, 0), (.024, 0), (.03, .006), (.031, .02), (.025, .028), (.012, .031)], WBLUE, n=14)
    w.cyl(0, .008, 0, .0145, .012, WBRASS, n=6, bev=.002)
    w.cyl(0, .02, 0, .008, .012, WBRASS, n=10, bev=.002)
    w.cyl(0, -.06, 0, .0088, .05, WLEAD, n=10)
    # the cover from the street
    c = g.part("cover", (0, .107, -.074), dict(kind="slide", by=[0, .016, 0], back=.3), )
    c.lathe(0, 0, 0, [(0, 0), (.074, 0), (.076, .002), (.076, .010), (.073, .013), (.066, .013), (.064, .010), (0, .010)], WIRON_D, n=28)
    for k in range(5):
        x = -.044 + k * .022
        h = math.sqrt(.060 ** 2 - x * x)
        P = [(x + .0045 * sin(i / 8 * PI * 2 * h / .032), .0105, -h + 2 * h * i / 8) for i in range(9)]
        strap(c, P, .0085, .006, WIRON, side=X, k=4, sq=1)
    for s in (-1, 1):
        c.torus(0, .015, s * .069, .009, .0026, WBRASS, n=10, k=4)
    # the reel that is worn: a spare wheel and the hose
    l = g.loose("x_hosereel")
    for s in (-1, 1):
        l.torus(s * .09, 0, 0, .27, .021, WBLUE, n=20, k=5, axis="x")
        for i in range(6):
            a = PI / 3 * i
            l.rod((s * .09, 0, 0), (s * .09, .26 * cos(a), .26 * sin(a)), .015, WBLUE, 4)
        l.cyl(s * .1 - .012, 0, 0, .055, .024, WBRASS, n=6, axis="x")
    for i in range(3):
        l.torus(-.05 + .05 * i, 0, 0, .195, .032, WCANV if i != 1 else WBLUE.but(color="7fb0ee"), n=18, k=5, axis="x")
    l.box(0, -.1, .2, .17, .34, .05, WIRON_D, bev=.012)


# ================================================================ Cold Storage: the iceman's tongs with a whole block in them, and somebody's lamp still burning inside
TIRON = M("414857", .38, .35, edge="a9b6ca", vary=.08, scale=9)
TSTEEL = M("aab6bf", .3, .5, edge="f4fafc")
TLEA = M("c8682e", .62, 0, vary=.14, scale=16, edge="f0a868")
TBRASS = M("dcab50", .32, .5, edge="ffe7ab")
TDIAL = M("f6f1e2", .3, 0, vary=.02, edge="ffffff")
TRED = M("d5402f", .4, 0, edge="ff9a88")
SNOW = Mat("f4fbff", .85, glow=.12, wear=0, dirt=0, vary=.05, scale=20)
I_FAR = Mat("5fb4dc", .15, glow=.3, wear=0, dirt=0, vary=.28, scale=11)
I_DEEP = Mat("3f94c6", .2, glow=.3, wear=0, dirt=0, vary=.1, scale=11)
I_EDGE = Mat("e9fbff", .12, glow=.42, wear=0, dirt=0, vary=.04, scale=11)
I_RIM = Mat("9edcf3", .15, glow=.38, wear=0, dirt=0, vary=.22, scale=16)
I_FLOOR = Mat("a9e2f6", .15, glow=.34, wear=0, dirt=0, vary=.2, scale=11)
I_VEIN = Mat("c8f0ff", .3, glow=.55, wear=0, dirt=0, vary=.1)
I_LAMP = Mat("ffc35a", .3, glow=1, wear=0, dirt=0, vary=0)
I_HALO = Mat("bfe0c0", .3, glow=.5, wear=0, dirt=0, vary=0)


def clear_block(m, w, h, d, c, seed=3):
    """Clear ice, sawn square and knocked about: one sees its far walls, its hewn arrises and what is frozen into it. w, h, d: half sizes; c: how much is off the edges"""
    import random
    R = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * (w + R.uniform(-.004, .003)), v.co.y * (h + R.uniform(-.004, .003)), v.co.z * (d + R.uniform(-.004, .003))))
    # corners that broke off
    for n, k in (((-.8, 1, -.9), .80), ((-1, -.9, .7), .84), ((1, .8, .8), .86), ((.9, -1, -.7), .82)):
        n = Vector(n)
        q = k * (abs(n.x) * w + abs(n.y) * h + abs(n.z) * d)
        n_ = n.normalized()
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n_ * (q / n.length), plane_no=n_, clear_outer=True)
        bmesh.ops.edgeloop_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=c, segments=1, profile=.5, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        P = [v.co.copy() for v in f.verts]
        nn = f.normal
        big = f.calc_area() > .0021
        far = I_FAR if abs(nn.y) < .5 else (I_FLOOR if nn.y < 0 else I_DEEP)
        o = f.calc_center_median()
        if big:
            # a fan, so that the color can change across it
            m.faces([o] + P[::-1], [(0, 1 + i, 1 + (i + 1) % len(P)) for i in range(len(P))], far, 20)
        else:
            m.faces(P, [tuple(range(len(P)))], I_EDGE if nn.y > .45 or nn.x * nn.z < -.3 else I_RIM, 10)
            m.faces([p - nn * .0015 for p in P[::-1]], [tuple(range(len(P)))], I_DEEP, 10)
    bm.free()
    # rime that creeps up the near faces from below
    for s in (-1, 1):
        x = s * (w + .0004)
        Z_ = [-d + .02 + (2 * d - .045) * i / 11 for i in range(12)]
        T_ = [.010, .026, .014, .034, .019, .028, .012, .022, .010, .03, .040, .022]
        for i in range(11):
            q = [Vector((x, -h + .009, Z_[i])), Vector((x, -h + .009, Z_[i + 1])), Vector((x, -h + .006 + T_[i + 1], Z_[i + 1])), Vector((x, -h + .006 + T_[i], Z_[i]))]
            m.faces(q if s < 0 else q[::-1], [(0, 1, 2, 3)], I_RIM, 10)
    # light that slants across the near faces
    for s in (-1, 1):
        for y0, z0, L, t in ((.045, -.062, .055, .0085), (.05, -.043, .04, .004), (-.035, .035, .045, .006)):
            a, e = Vector((s * (w + .0005), y0 - L / 2, z0 - L * .32)), Vector((s * (w + .0005), y0 + L / 2 - .02, z0 + L * .32))
            q = Vector((0, 0, t))
            m.faces([a, e, e + q, a + q] if s < 0 else [a + q, e + q, e, a], [(0, 1, 2, 3)], I_EDGE, 10, double=True)


@fused("icebox+spiker", muzzle=[0, .075, .44], L=dict(p=[0, .238, -.095]), mag=[0, .2, .2], off=[.1, .1, .1], act=[.03, .24, -.08], item=["x_ice", .1],
       junk=[[.0, .115, -.02], [.02, .262, .2], [-.02, .262, .2], [0, -.075, .13]],
       flash=dict(kind="bloom", col="#d8f6ff", size=.5), fx=[dict(kind="frost", at=[0, .075, .4], when="fire", col="#e4faff", n=8), dict(kind="frost", at=[0, -.03, .24], when="always", col="#d8f4ff", n=3), dict(kind="glow", at=[0, .07, .24], when="always", col="#ffb85a", n=2), dict(kind="drip", at=[.05, -.05, .3], when="always", col="#bfeaff", n=1)])
def cold_storage(g):
    """Ice tongs as big as they come. One leg ends in the grip for the right hand, the other in the bar for the left; their spiked points hold a sawn block with a lamp frozen into it."""
    b = g.body
    py, pz = .085, .035
    def leg(t, P, mat):
        """a leg of the tongs: forged bar, heavy at the bow and slim at the ends"""
        sweep(t, curve([(0, y, z) for y, z in P], 5), oval(1, 1, 10, 3.2), mat, scale=lambda q: (.0145 + .0035 * sin(PI * q), .0115 + .0075 * sin(PI * min(1, q * 1.05))))
    # still leg: grip, pivot, upper jaw
    up = [(.085, .03), (.132, .062), (.196, .102), (.247, .165), (.262, .24), (.236, .302), (.196, .318)]
    leg(b, [(py, pz)] + up[1:], TIRON)
    with b.at(0, .186, .3165, rx=.12):
        b.lathe(0, 0, 0, [(0, -.045), (.0055, -.03), (.0095, -.006), (.0145, .0), (.0175, .008), (.0175, .022), (.012, .026)], TSTEEL, n=8)
    def grp(t):
        sweep(t, curve([(0, py, pz), (0, .05, .0), (0, .012, -.03), (0, -.05, -.052), (0, -.12, -.066)], 4), oval(1, 1, 12, 3), TIRON, scale=lambda q: (.0155 + .002 * q, .017 + .006 * q))
        t.cyl(-.021, py, pz, .031, .042, TIRON, n=20, axis="x")
        t.box(0, -.008, .004, .026, .024, .062, TIRON, bev=.007)
    cast(b, TIRON, grp, voxel=.0036, tris=700)
    ngrip(b, [(-.02, -.045, .020, .024), (-.03, -.0485, .0225, .0275), (-.06, -.0565, .0225, .0285), (-.09, -.0635, .0215, .0265), (-.115, -.0695, .0235, .0295), (-.124, -.0715, .0215, .0275)], TLEA, n=14, p=2.5)
    for y in (-.033, -.112):
        ngrip(b, [(y, -.049 + (y + .033) * .26, .0238, .0298), (y - .006, -.0505 + (y + .033) * .26, .0238, .0298)], TBRASS, n=14, p=2.5)
    ngrip(b, [(-.12, -.0705, .016, .021), (-.133, -.0735, .0205, .026), (-.142, -.0755, .0195, .025), (-.146, -.0765, .012, .017)], TIRON, n=12, p=2.5)
    trigger(b, -.012, -.006, TBRASS, TIRON, z1=.036, low=-.062)
    # the pivot is the dial of a scale: how much cold is left
    for s in (-1, 1):
        boss(b, s * .02, py, pz, [(.039, 0), (.0415, .002), (.0415, .010), (.038, .013), (.0345, .013), (.0335, .0095), (0, .0095)], TBRASS, s, 24)
        boss(b, s * .0285, py, pz, [(.0335, 0), (.0335, .0018), (0, .0018)], TDIAL, s, 24)
        for i in range(9):
            a = math.radians(-30 + 240 * i / 8)
            q = Vector((s * .0307, py + .0265 * sin(a), pz + .0265 * cos(a)))
            b.beam(q, q + Vector((0, .005 * sin(a), .005 * cos(a))), .0026 if i % 2 else .0044, .0012, TIRON if i < 6 else TRED, bev=0)
    ne = g.part("needle", (0, py, pz), dict(kind="swing", axis="x", angle=1.5, time=.5))
    for s in (-1, 1):
        ne.beam((s * .0325, -.010, -.004), (s * .0325, .026, .0105), .0042, .0016, TRED, bev=0)
        boss(ne, s * .029, 0, 0, [(.0075, 0), (.0075, .005), (.0045, .0075), (0, .0075)], TBRASS, s, 10)
    # moving leg: the bar above, the lower jaw
    t = g.part("leg", (0, py, pz), dict(kind="open", axis="x", angle=.16, when="reload"))
    leg(t, [(0, 0)] + [(2 * py - y - py - .02 * k / 6, z - pz) for k, (y, z) in enumerate(up) if k], TIRON)
    with t.at(0, -.121, .2815, rx=PI - .12):
        t.lathe(0, 0, 0, [(0, -.045), (.0055, -.03), (.0095, -.006), (.0145, .0), (.0175, .008), (.0175, .022), (.012, .026)], TSTEEL, n=8)
    bar_ = curve([(0, 0, 0), (0, .048, -.034), (0, .108, -.056), (0, .147, -.09), (0, .153, -.14), (0, .146, -.18)], 4)
    sweep(t, bar_, oval(1, 1, 10, 3), TIRON, scale=lambda q: (.0145, .0165 - .003 * q))
    # leather on the bar
    hp = [Vector((0, .1515, -.106)), Vector((0, .1535, -.13)), Vector((0, .152, -.155))]
    sweep(t, curve([(0, .1385, -.082), *hp, (0, .1465, -.177)], 2), oval(1, 1, 12, 2.4), TLEA, scale=lambda q: (.0215, .0205))
    for p, q in (((0, .1375, -.08), (0, .142, -.088)), ((0, .1465, -.176), (0, .145, -.183))):
        sweep(t, [p, q], oval(1, 1, 12, 2.4), TBRASS, scale=lambda q: (.0232, .022))
    with aim(t, (0, .1445, -.184), (0, .14, -.21)):
        t.lathe(0, 0, 0, [(.012, 0), (.014, .004), (.021, .008), (.0225, .016), (.018, .026), (.008, .03), (0, .03)], TIRON, n=12)
    # spring between the legs, behind the pivot
    with aim(b, (0, .035, -.022), (0, .135, -.022)):
        spring(b, .0165, .0042, .098, 6, COPPER.but(color="e08a58"), seg=9, n=4)
    # the block
    k = g.part("block", (0, .075, .235), dict(kind="drop", by=[0, .02, .24]))
    W, H, D = .088, .092, .1
    clear_block(k, W, H, D, .0105)
    # lamp frozen into the middle
    k.lathe(0, -.05, 0, [(0, 0), (.024, 0), (.026, .004), (.02, .016), (.013, .02), (.013, .024)], TBRASS, n=14)
    k.lathe(0, -.026, 0, [(.011, 0), (.021, .014), (.0225, .026), (.016, .044), (.011, .056), (0, .058)], I_LAMP, n=14)
    k.lathe(0, .032, 0, [(.013, -.004), (.018, 0), (.016, .008), (.006, .015), (0, .016)], TBRASS, n=14)
    k.torus(0, .056, 0, .011, .0026, TBRASS, n=10, k=4, axis="x")
    for i in range(4):
        a = PI / 4 + PI / 2 * i
        k.tube([(q * cos(a), y, q * sin(a)) for q, y in ((.02, -.034), (.0275, -.01), (.025, .012), (.014, .032))], .0018, TBRASS, n=4)
    # cracks and a string of bubbles
    import random
    Q = random.Random(4)
    for p0, p1, w in (((-.07, .085, -.08), (-.02, .03, -.055), .02), ((.075, -.08, .085), (.045, -.01, .06), .026), ((.07, .085, -.05), (.05, .03, -.075), .022), ((-.075, -.085, .06), (-.05, -.03, .075), .02)):
        a, e = Vector(p0), Vector(p1)
        s_ = (e - a).cross(Vector((.3, .5, 1))).normalized()
        m_ = a.lerp(e, .5) + s_ * w * .5
        k.faces([a, a.lerp(m_, .6) + s_ * w * .3, m_, e, a.lerp(e, .55) - s_ * w * .4], [(0, 1, 2, 3, 4)], I_VEIN, double=True)
    for i in range(9):
        k.ball(-.05 + Q.uniform(-.012, .012), -.06 + .015 * i, .045 + Q.uniform(-.012, .012), .002 + .0022 * Q.random(), I_EDGE, sub=0)
    # sawdust and snow that stick to it
    for x, z, r in ((-.055, -.07, .02), (-.03, -.082, .014), (.06, .06, .019), (.034, .075, .013)):
        k.ball(x, H - .001, z, r, SNOW, sub=1, s=(1.3, .42, 1), bump=.5)
    for i, (x, z, L) in enumerate(((-.075, .07, .05), (-.045, .088, .034), (.03, .09, .042), (.066, .082, .06), (.082, -.02, .036), (-.082, -.045, .044), (-.082, .015, .026))):
        k.lathe(x, -H - L, z, [(0, 0), (.0035, L * .4), (.008, L * .85), (.013, L + .004)], I_EDGE, n=6)
    # mouth: an enamel horn let into the ice
    k.lathe(0, 0, D - .012, [(.03, -.03), (.03, .012), (.047, .013), (.05, .016), (.05, .024), (.045, .027), (.038, .028), (.04, .045), (.05, .07), (.06, .082), (.063, .085), (.058, .087), (.046, .07), (.034, .045), (.0, .02)], TDIAL, n=22, axis="z")
    k.torus(0, 0, D + .008, .0495, .0046, TRED, n=22, k=5, axis="z")
    k.lathe(0, 0, D + .015, [(.034, 0), (.02, .006), (0, .008)], I_VEIN, n=16, axis="z")
    for i in range(11):
        a = 2 * PI * i / 11 + .2
        k.ball(.0605 * cos(a), .0605 * sin(a), D + .073, .0085 + .004 * (i % 3) * .5, SNOW, sub=1, s=(1.2, 1.2, .9), bump=.4)


# ================================================================ Perfect Game: the cup itself. It bows, and the pearl rolls down the lane between the laurels
PGOLD = M("f8b433", .32, .3, edge="fff4c4", vary=.06, scale=7)
PGOLD_D = M("cf8a2f", .38, .36, edge="ffd98a")
PMARB = M("26242e", .2, .05, edge="7d7a90", vary=.12, scale=12, wear=.12)
PVEIN = M("d9b36a", .4, .2, wear=0)
PVELV = M("b01f3c", .85, 0, edge="f0657f", vary=.12, scale=26)
PLANE = M("b8763a", .95, 0, edge="f0c78c", vary=.12, scale=16, streak=.2)
PLANE_D = M("8a4a2a", .3, 0, vary=.05)
PEARL = [M(c, .12, .05, wear=0, vary=.05, scale=6, glow=.06) for c in ("f7c9d6", "fdeede", "f4f0dc", "c6e6dc", "bcd4ee", "d9c6ee")]


def pearl(m, c, r, n=22, k=12):
    """Mother-of-pearl: its color drifts in bands from rose through cream to a cool green"""
    P = [(r * cos(-PI / 2 + PI * i / k), r * sin(-PI / 2 + PI * i / k)) for i in range(k + 1)]
    P = [(0 if q < 1e-5 else q, y) for q, y in P]
    with aim(m, c, Vector(c) + Vector((.5, .8, .35))):
        for i in range(k):
            m.lathe(0, 0, 0, [P[i], P[i + 1]], PEARL[i * 6 // k], n=n, soft=179)


def gadroon(m, prof, lobes, amp, mat, n=48):
    """A turned vessel whose belly is raised in lobes. prof = [(radius, height, how much of the lobes)...]"""
    vs, fs = [], []
    for r, y, q in prof:
        for i in range(n):
            a = 2 * PI * i / n
            k = r * (1 + amp * q * (abs(cos(lobes * a / 2)) - .6))
            vs.append((k * sin(a), y, k * cos(a)))
    for i in range(len(prof) - 1):
        for j in range(n):
            q = (j + 1) % n
            fs.append((i * n + j, i * n + q, i * n + n + q, i * n + n + j))
    m.faces(vs, fs, mat, 60)


def leaf(m, p, d, up, L, w, mat):
    """A laurel leaf with a keel, its stalk at p"""
    p, d = Vector(p), Vector(d).normalized()
    s = d.cross(Vector(up)).normalized()
    u = s.cross(d)
    mid = [p, p + d * L * .4 + u * L * .10, p + d * L]
    a, b_ = p + d * L * .36 + s * w * .5 + u * L * .015, p + d * L * .36 - s * w * .5 + u * L * .015
    a2, b2 = p + d * L * .72 + s * w * .31 + u * L * .04, p + d * L * .72 - s * w * .31 + u * L * .04
    dn = [q - u * .0025 for q in (a, a2, b2, b_)]
    vs = [mid[0], a, a2, mid[2], b2, b_, mid[1]]
    m.faces(vs, [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)], mat, 30, double=True)


@fused("kegler+spiker", muzzle=[0, .02, .49], load=[-.08, -.44, .35, .32, .22, 0], L=dict(p=[.03, -.07, .27]), mag=[0, .24, .06], off=[.14, .06, .04], act=[.05, .03, -.13], back=[.06, .03, -.19],
       junk=[[.06, -.055, .17], [-.06, -.055, .17], [0, -.06, .42], [0, -.045, -.07]],
       flash=dict(kind="star", col="#fff0c0", size=.6), fx=[dict(kind="spark", at=[0, .1, .16], when="fire", col="#ffe9a8", n=9), dict(kind="glow", at=[0, .26, .06], when="always", col="#fff2dc", n=1)])
def perfect_game(g):
    """A two-handled cup on a black marble plinth with one pearl ball in it. The plinth is the breech, the lane runs out of it between two branches of laurel, a wound spring stands behind."""
    b = g.body
    cz = .062
    # plinth
    b.lathe(0, -.062, cz, [(0, 0), (.088, 0), (.092, .004), (.092, .022), (.088, .026), (.079, .027), (.079, .066), (.075, .070), (.066, .071), (.066, .086), (.063, .089), (0, .089)], PMARB, n=24, soft=35)
    for y, r in ((-.0355, .0835), (.0085, .070)):
        b.lathe(0, y - .004, cz, [(r - .006, 0), (r - .001, .0005), (r + .001, .004), (r - .001, .0075), (r - .006, .008)], PGOLD, n=28)
    # veins of gold in the marble
    import random
    Q = random.Random(11)
    for i in range(7):
        a0, y0 = Q.uniform(0, 6.3), Q.uniform(-.03, -.02)
        P = []
        for k in range(5):
            a = a0 + .085 * k + Q.uniform(-.03, .03)
            P.append((.0795 * sin(a), y0 + .0065 * k + Q.uniform(-.003, .003), cz + .0795 * cos(a)))
        b.tube(P, .0011, PVEIN, n=3)
    # engraved plates
    for s in (-1, 1):
        pts = [(.0815, a) for a in (-.42, -.21, 0, .21, .42)]
        vs = []
        for r, a in pts:
            vs += [(s * (r + .0012) * cos(a), -.028, cz + r * sin(a)), (s * (r + .0012) * cos(a), -.004, cz + r * sin(a))]
        fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)]
        b.faces(vs, fs, PGOLD, 60, double=True)
        for y, h in ((-.0105, .30), (-.0165, .22), (-.0215, .26)):
            b.tube([(s * .0832 * cos(a), y, cz + .0826 * sin(a)) for a in (-h, -h / 2, 0, h / 2, h)], .0011, PMARB, n=3)
    # lane
    b.box(0, -.052, .245, .112, .017, .43, PLANE_D, bev=.004)
    for i in range(7):
        x = -.0462 + i * .0154
        b.box(x, -.0365 + 3.4 * x * x, .246, .0162, .0045, .418, PLANE if i % 2 else PLANE.but(color="cf9150"), bev=0, rz=6.8 * x)
    for k in range(3):
        for x in (0,) if k == 1 else (-.031, .031):
            z = .32 + .03 * (k == 1)
            b.faces([(x - .008, -.0308 + 3.4 * x * x, z), (x + .008, -.0308 + 3.4 * x * x, z), (x, -.0308 + 3.4 * x * x, z + .03)], [(0, 2, 1)], PLANE_D, double=True)
    b.box(0, -.057, .46, .13, .03, .014, PGOLD, bev=.004)
    for z in (.13, .385):
        b.box(0, -.060, z, .122, .012, .02, PGOLD_D, bev=.004)
    # laurels: two branches that spring from the plinth and lean in at the ends
    for s in (-1, 1):
        P = curve([(s * .058, -.03, .1), (s * .068, -.034, .15), (s * .076, -.031, .22), (s * .076, -.02, .31), (s * .068, .0, .4), (s * .05, .03, .475)], 4)
        b.tube(P, .0085, PGOLD_D, n=6, r2=.004)
        n = len(P)
        for i in range(1, 9):
            t = i / 8.5
            j = min(n - 2, int(t * (n - 1)))
            p = Vector(P[j])
            d = (Vector(P[j + 1]) - p).normalized()
            L = .088 * (1 - .32 * t)
            out = Vector((s, 0, 0))
            leaf(b, p, d * .8 + out * .55 + Vector((0, .22, 0)), Vector((-s * .3, 1, 0)), L, .042 * (1 - .25 * t), PGOLD)
            leaf(b, p + d * .008, d * .85 + Vector((s * .04, .6, 0)), Vector((s, .35, 0)), L * .95, .042 * (1 - .25 * t), PGOLD)
            if i in (2, 4, 6):
                b.ball(*(p + out * .008 + Vector((0, .009, 0)) + d * .012), .0085, PVELV, sub=0)
        leaf(b, P[-2], Vector(P[-1]) - Vector(P[-2]), (s, .4, 0), .07, .032, PGOLD)
    # behind: the spring that throws, in a golden cage
    b.cyl(0, -.012, -.16, .0085, .16, STEEL, n=10, axis="z")
    with aim(b, (0, -.012, -.03), (0, -.012, -.12)):
        spring(b, .021, .0056, .085, 4.5, COPPER.but(color="e08a58"), seg=9, n=4)
    b.lathe(0, -.012, -.125, [(.0, -.01), (.024, -.01), (.029, -.006), (.029, .005), (.024, .009), (.0, .009)], PGOLD, n=18, axis="z")
    for a in (PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4):
        b.rod((.0265 * cos(a), -.012 + .0265 * sin(a), -.125), (.0265 * cos(a), -.012 + .0265 * sin(a), -.012), .0034, PGOLD, 6)
    # grip: velvet bound with gold cord
    b.lathe(0, -.012, -.028, [(.0, -.006), (.031, -.006), (.034, -.002), (.034, .014), (.03, .03)], PGOLD, n=18, axis="z")
    b.box(0, -.064, .012, .046, .022, .078, PGOLD_D, bev=.006)
    st = [(-.055, -.002, .024, .032), (-.068, -.004, .0195, .026), (-.095, -.008, .0195, .026), (-.125, -.0135, .0205, .027), (-.15, -.018, .0215, .0275)]
    ngrip(b, st, PVELV, n=14, p=2.4)
    P = []
    for i in range(29):
        t = i / 28
        y = -.068 - .08 * t
        a = 2 * PI * 4 * t
        P.append((.0208 * cos(a), y, -.004 - (y + .068) * -.17 + .0272 * sin(a)))
    b.tube(P, .0021, PGOLD, n=4)
    ngrip(b, [(-.145, -.0175, .022, .0285), (-.149, -.018, .0245, .031), (-.160, -.020, .0245, .031), (-.166, -.021, .019, .025), (-.168, -.0212, .01, .014)], PGOLD, n=14, p=2.4)
    trigger(b, .045, -.056, PGOLD, PGOLD_D, z1=.1, low=-.108)
    # tassel
    ts = g.part("tassel", (0, -.168, -.0212), dict(kind="lag", axis="x", angle=.5))
    ts.tube([(0, .002, 0), (.002, -.012, -.002), (0, -.02, 0)], .0024, PGOLD, n=5)
    ts.lathe(0, -.07, 0, [(0, .002), (.0125, 0), (.0115, .02), (.0085, .038), (.0065, .042), (.009, .046), (.0085, .053), (0, .056)], PVELV, n=10)
    ts.torus(0, -.029, 0, .0078, .0024, PGOLD, n=10, k=4)
    # cup
    top = .027
    c = g.part("cup", (0, top, cz), dict(kind="swing", axis="x", angle=.62, time=.55))
    c.lathe(0, 0, 0, [(0, 0), (.052, 0), (.054, .003), (.053, .008), (.042, .013), (.024, .020), (.0145, .030), (.0125, .038), (.019, .043), (.0215, .049), (.019, .055), (.0125, .059), (.012, .066), (.018, .073), (.026, .078)], PGOLD, n=20)
    prof = [(.02, .074, 0), (.036, .083, .8), (.052, .098, 1), (.0625, .118, 1), (.0665, .136, .7)]
    gadroon(c, prof, 12, .075, PGOLD, n=36)
    c.lathe(0, 0, 0, [(.064, .134), (.0695, .137), (.0695, .143), (.0665, .146), (.0672, .165), (.072, .183), (.0785, .192), (.0795, .197), (.0755, .199), (.070, .192), (.064, .176)], PGOLD, n=26)
    # a band of bead and an enamel ribbon with stars
    c.lathe(0, 0, 0, [(.0673, .150), (.0688, .1505), (.0695, .1605), (.0675, .162)], PVELV.but(rough=.3), n=30)
    for i in range(10):
        a = 2 * PI * (i + .5) / 10
        with c.at(.0697 * sin(a), .1555, .0697 * cos(a), ry=a):
            c.prism([((.0056 if j % 2 == 0 else .0024) * cos(PI / 2 + PI * j / 5), (.0056 if j % 2 == 0 else .0024) * sin(PI / 2 + PI * j / 5)) for j in range(10)], .002, PGOLD, bev=0)
    # velvet that the pearl lies on
    c.lathe(0, 0, 0, [(.0715, .1925), (.071, .199), (.064, .2035), (.056, .199), (.05, .185), (.032, .175), (0, .172)], PVELV, n=20)
    # two handles, in the line of fire so that all see them from the side
    for s in (-1, 1):
        H = curve([(0, .176, s * .069), (0, .196, s * .092), (0, .200, s * .122), (0, .172, s * .142), (0, .132, s * .130), (0, .104, s * .098), (0, .098, s * .066), (0, .108, s * .052)], 3)
        sweep(c, H, oval(1, 1, 8, 2.4), PGOLD, scale=lambda q: (.0068 + .0035 * sin(PI * q), .0066 + .0025 * sin(PI * q)))
        # scrolls
        c.tube(curve([(0, .198, s * .118), (0, .216, s * .128), (0, .222, s * .114), (0, .213, s * .108)], 3), .0055, PGOLD, n=6, r2=.004)
        c.tube(curve([(0, .110, s * .108), (0, .090, s * .118), (0, .080, s * .104), (0, .089, s * .096)], 3), .0055, PGOLD, n=6, r2=.004)
        leaf(c, (0, .176, s * .139), (0, -1, s * .1), (0, .1, s), .04, .02, PGOLD_D)
    # the pearl
    q = g.part("pearl", (0, top, cz), dict(kind="drop", by=[0, .14, .02], also=dict(kind="swing", axis="x", angle=.62, time=.55)))
    pearl(q, (0, .236, 0), .062, n=18, k=18)
    for a, e in ((.0, .92), (.5, 1.2), (-.5, 1.2)):
        d = Vector((sin(a) * cos(e) - .3, sin(e), cos(a) * cos(e) * .6)).normalized()
        p = Vector((0, .236, 0)) + d * .0615
        with aim(q, p, p + d):
            q.lathe(0, -.001, 0, [(.0092, 0), (.0086, .0022), (.0066, .0022), (.006, .0005), (0, .0005)], PGOLD, n=10)
    # the key, wound on a little with every shot
    k = g.part("key", (0, -.012, -.165), dict(kind="step", axis="z", angle=PI, time=.45))
    k.cyl(0, 0, -.012, .0115, .02, PGOLD, n=12, axis="z")
    for s in (-1, 1):
        k.torus(0, s * .031, -.012, .0235, .0062, PGOLD, n=15, k=6, axis="x")
        k.ball(0, s * .031, -.012, .008, PVELV, sub=0)
        k.rod((0, s * .0085, -.012), (0, s * .024, -.012), .0035, PGOLD, 6)
    # and in the street
    x = g.loose("x_ball")
    pearl(x, (0, 0, 0), .3, n=24, k=14)
    for a in (0, 2.1, 4.2):
        d = Vector((.38 * cos(a), .88, .38 * sin(a))).normalized()
        with aim(x, d * .297, d * .4):
            x.lathe(0, 0, 0, [(.05, 0), (.046, .012), (.034, .012), (.03, .003), (0, .003)], PGOLD, n=10)
    x.lathe(0, 0, 0, [(.298, -.016), (.307, -.012), (.307, .012), (.298, .016)], PGOLD, n=26)


# ================================================================ Signal Box: the box itself goes to the shoulder, six levers stand on the breech, and at the shot the arm drops
SGRN = M("1f5a4e", .4, .2, edge="7fc4b2", vary=.08, scale=9)
SGRN_D = M("15332f", .5, .2, edge="58897e")
SCRE = M("f3e8cc", .5, 0, edge="fffdf2", vary=.05, scale=14)
SBRK = M("c8593a", .75, 0, edge="f0a184", vary=.22, scale=26)
SMOR = M("e8cdb4", .8, 0, vary=.05)
SSLA = M("596f86", .5, .05, edge="a9c0d6", vary=.2, scale=22)
SRED = M("df3527", .34, 0, edge="ff9584")
SWHI = M("fbf7ec", .4, 0, edge="ffffff", vary=.02)
SMAH = M("8a3f26", .4, 0, vary=.2, scale=9, streak=.25, edge="d58860")
SBRA = M("dea94a", .32, .45, edge="ffe7a8")
SSTE = M("b4bfc6", .3, .45, edge="f6fafc")
SLIT = Mat("ffc861", .4, glow=.75, wear=0, dirt=0, vary=.12, scale=16)
SFIG = Mat("5a3318", .8, glow=.05, wear=0, dirt=0, vary=0)
L_RED = Mat("f0281c", .1, glow=.45, wear=0, dirt=0, vary=0)
L_GRN = Mat("1fc878", .1, glow=.5, wear=0, dirt=0, vary=0)
LEV = [M(c, .32, 0, edge="ffffff", vary=.02) for c in ("e23b2b", "f5c22f", "2f6fd0", "fbf7ec", "2d2f38", "35a05a")]


@fused("repeater+spiker", muzzle=[0, .035, .65], L=dict(p=[0, -.018, .235]), mag=[.03, -.01, .1], act=[.02, -.04, .07],
       junk=[[-.03, .02, .11], [.0, .052, .34], [-.024, .03, .56], [0, -.055, -.1]],
       flash=dict(kind="star", col="#ffd68a", size=.5), fx=[dict(kind="spark", at=[.03, .06, .09], when="fire", col="#ffd070", n=6), dict(kind="glow", at=[-.05, -.03, -.25], when="always", col="#ffc060", n=2), dict(kind="glow", at=[.05, .215, .435], when="always", col="#60ffa8", n=1), dict(kind="steam", at=[0, .035, .62], when="fire", col="#f0efe6", n=4)])
def signal_box(g):
    """A signal cabin for a stock, brick below, glass above, a lamp lit inside; a frame of six levers on the breech, a rod along the barrel, and a semaphore where the front sight would be."""
    b = g.body
    # breech and neck: one casting
    def iron(t):
        loft(t, [(0, -.052, -.155, .026, .042), (0, -.036, -.125, .0225, .032), (0, -.014, -.075, .0185, .0225), (0, .002, -.03, .0195, .0245), (0, .012, .02, .0255, .037), (0, .012, .1, .027, .039), (0, .016, .155, .0245, .031), (0, .024, .185, .02, .022)], SGRN, n=16, p=3)
        # the bed of the lever frame, on the left shoulder of the breech
        t.box(.026, .026, .092, .03, .026, .158, SGRN, bev=.008, rz=-.2)
        t.cyl(0, .035, .15, .021, .05, SGRN, n=16, axis="z")
    cast(b, SGRN, iron, voxel=.0038, tris=1250)
    # the cabin
    with b.at(0, -.055, -.257, rx=-.11):
        w, d = .039, .112
        # brick below, in courses
        for i in range(4):
            k = .001 if i % 2 else 0
            b.box(0, -.078 + i * .0125, 0, 2 * w + .006 - k, .0118, 2 * d + .006 - k, SBRK, bev=.0012)
        b.box(0, -.0775, 0, 2 * w + .002, .049, 2 * d + .002, SMOR, bev=0)
        for i in range(4):
            for j in range(6):
                z = -d + .02 + (j + .5 * (i % 2)) * .037
                if z < d - .004:
                    b.box(0, -.078 + i * .0125, z, 2 * w + .0074, .0118, .0016, SMOR, bev=0)
        b.box(0, -.088, 0, 2 * w + .014, .011, 2 * d + .014, SGRN_D, bev=.003)
        # boards and the lit room
        b.box(0, -.0285, 0, 2 * w + .010, .007, 2 * d + .010, SGRN, bev=.002)
        b.box(0, -.022, 0, 2 * w - .004, .062, 2 * d - .004, SLIT, bev=0)
        for sx in (-1, 1):
            for sz in (-1, 1):
                b.box(sx * (w - .003), -.022, sz * (d - .003), .009, .062, .009, SCRE, bev=.0012)
        for s in (-1, 1):
            x = s * (w - .001)
            b.box(x, .0305, 0, .006, .0075, 2 * d, SCRE, bev=0)
            b.box(x, -.022, 0, .006, .006, 2 * d, SCRE, bev=0)
            b.box(x, .0065, 0, .004, .0035, 2 * d, SCRE, bev=0)
            for j in range(9):
                z = -d + 2 * d * (j + 1) / 10
                big = j % 3 == 2 or False
                b.box(x, -.018, z, .0062 if j in (3, 6) else .004, .05, .0062 if j in (3, 6) else .0026, SCRE, bev=0)
            # the signalman, watching
            fz = .026
            with b.at(s * (w - .0012), -.018, fz, ry=s * PI / 2):
                b.prism([(-.012, 0), (.012, 0), (.011, .016), (.005, .0205), (.0055, .024), (.0072, .029), (.0085, .0322), (.004, .0362), (-.005, .0362), (-.0055, .027), (-.0045, .0205), (-.0105, .016)], .0012, SFIG, bev=0)
        # both gables: a small window behind, boards in front
        b.box(0, -.022, -d + .001, 2 * w - .012, .056, .004, SCRE, bev=0)
        b.box(0, -.010, -d - .001, .034, .034, .002, SLIT, bev=0)
        b.box(0, -.010, -d - .0022, .0026, .034, .002, SCRE, bev=0)
        b.box(0, .005, -d - .0022, .034, .0026, .002, SCRE, bev=0)
        b.box(0, -.022, d - .001, 2 * w - .012, .056, .004, SCRE, bev=0)
        # roof: three courses of slate, white eaves, a ridge with two finials
        y = .037
        b.box(0, y - .004, 0, 2 * w + .030, .006, 2 * d + .030, SCRE, bev=.0015)
        W0, D0 = w + .018, d + .018
        for i in range(4):
            a0, a1 = 1 - .235 * i, 1 - .235 * (i + 1) + .03
            ww, dd = W0 * a0, D0 - W0 * (1 - a0)
            b.box(0, y + .0022 + i * .0085, 0, 2 * ww, .0098, 2 * dd, SSLA, bev=0, taper=(a1 / a0, (D0 - W0 * (1 - a1)) / dd))
        b.beam((0, y + .0355, -D0 + W0 * .93), (0, y + .0355, D0 - W0 * .93), .0075, .006, SRED, bev=.001)
        for s in (-1, 1):
            b.lathe(0, y + .034, s * (D0 - W0 * .94), [(.006, 0), (.006, .004), (.003, .007), (.0052, .0115), (.003, .016), (0, .019)], SRED, n=8)
        # butt: a brass kicking plate
        b.box(0, -.082, -d - .009, .066, .050, .008, SBRA, bev=.003)
        for yy in (-.072, -.042):
            screw(b, (.022, yy, -d - .013), (0, 0, -1), .0045, SSTE, .002)
            screw(b, (-.022, yy, -d - .013), (0, 0, -1), .0045, SSTE, .002)
    # leather where the hand closes
    P = [(0, -.027, -.105), (0, -.017, -.082), (0, -.008, -.058), (0, -.001, -.036)]
    for i in range(8):
        t = i / 7 * .92 + .04
        k = min(2, int(t * 3)); f = t * 3 - k
        p, q = Vector(P[k]), Vector(P[k + 1])
        c = p.lerp(q, f)
        u = (q - p).normalized()
        sweep(b, [c - u * .005, c + u * .005], oval(1, 1, 10, 2.8), SMAH, scale=lambda q_: (.0205, .0252))
    # barrel, rail under it, fore-end
    b.lathe(0, .035, .195, [(.019, 0), (.019, .012), (.0145, .018), (.0125, .40), (.0125, .42)], SSTE, n=16, axis="z")
    rail = [(-.0125, -.009), (-.0085, -.0125), (.0085, -.0125), (.0125, -.009), (.0125, -.005), (.0035, -.001), (.0035, .007), (.0105, .010), (.0105, .014), (-.0105, .014), (-.0105, .010), (-.0035, .007), (-.0035, -.001), (-.0125, -.005)]
    b.prism(rail, .30, SSTE.but(color="8c979f"), y=.001, z=.445, axis="z", bev=0)
    def wood(t):
        loft(t, [(0, .010, .165, .023, .024), (0, .004, .2, .0245, .026), (0, .002, .25, .024, .0245), (0, .006, .3, .0215, .02), (0, .008, .318, .017, .016)], SMAH, n=14, p=2.7)
    cast(b, SMAH, wood, voxel=.004, tris=420)
    for z in (.32, .575):
        b.box(0, -.016, z, .034, .042, .018, SGRN, bev=.005)
        b.lathe(0, .035, z, [(.013, -.010), (.0205, -.009), (.0205, .009), (.013, .010)], SGRN, n=14, axis="z")
        for s in (-1, 1):
            screw(b, (s * .017, .001, z), (s, 0, 0), .005, SBRA, .003)
    # the driving spring
    b.tube([(.0195 * cos(2 * PI * i / 10), .035 + .0195 * sin(2 * PI * i / 10), .345 + .085 * i / 65) for i in range(66)], .0045, SRED.but(metal=.2), n=4)
    b.lathe(0, .035, .437, [(.013, -.005), (.024, -.004), (.024, .004), (.013, .005)], SBRA, n=16, axis="z")
    # mouth
    b.lathe(0, .035, .612, [(.013, -.012), (.0195, -.008), (.0195, .0), (.016, .006), (.018, .02), (.0255, .035), (.0275, .037), (.0255, .039), (.017, .024), (.009, .01), (0, .01)], SBRA, n=18, axis="z")
    b.torus(0, .035, .606, .0195, .0034, SRED, n=16, k=5, axis="z")
    # lever frame: slotted plate, six numbered plates
    with b.at(.031, .0475, .092, rz=-.2):
        b.box(0, 0, 0, .031, .006, .156, SBRA, bev=.002)
        for i in range(6):
            b.box(0, .0055, -.0625 + i * .025, .024, .0012, .0075, HOLE, bev=0)
    # levers. The first three are thrown by the shot, the others wait for the reload
    lx, ly, lz = .030, .036, .092
    A = g.part("levers", (lx, ly, lz), dict(kind="swing", axis="x", angle=-.42, time=.4))
    B = g.part("locks", (lx, ly, lz), dict(kind="open", axis="x", angle=.38, when="reload"))
    for i in range(6):
        m = A if i < 3 else B
        z = -.0625 + i * .025
        tilt = -.20 + .08 * i
        with m.at(0, 0, z, rz=-.30, ry=0):
            with m.at(0, 0, 0, rx=tilt):
                strap(m, [(0, .004, 0), (0, .05, 0), (0, .118, 0)], keys((0, .010), (1, .0072)), .0066, LEV[i], side=Z, k=8, sq=.6)
                m.lathe(0, .116, 0, [(.0048, 0), (.0066, .003), (.0052, .009), (.0068, .024), (.0062, .036), (.0035, .041), (0, .042)], SSTE, n=10)
                # the catch in front of the handle
                m.tube([(0, .062, .0055), (0, .108, .0085), (0, .128, .0135), (0, .143, .0125)], .0019, SSTE, n=4)
                m.box(0, .052, .0055, .007, .012, .005, SBRA, bev=0)
                m.box(-.0042, .078, 0, .0012, .011, .009, SWHI if i != 3 else SRED, bev=0)
    # rod from the frame to the post, over two rollers
    mx, mz = .044, .47
    b.tube([(.041, .034, .17), (.041, .030, .2), (.038, .028, .3), (.038, .028, .446)], .0022, SSTE, n=5)
    for z in (.235, .4):
        b.tube([(.012, .03, z), (.03, .018, z), (.038, .0235, z)], .0032, SGRN_D, n=5)
        b.cyl(.0335, .0235, z, .0055, .009, SBRA, n=10, axis="x")
    # bracket and lattice post
    b.box(.024, .024, mz, .05, .012, .03, SGRN, bev=.003)
    b.box(mx, .012, mz, .030, .026, .034, SGRN, bev=.004)
    yb, yt = .036, .262
    for s in (-1, 1):
        b.beam((mx, yb, mz + s * .0145), (mx, yt, mz + s * .0065), .0075, .0036, SWHI, bev=0)
    n = 7
    for i in range(n):
        y0, y1 = yb + (yt - .03 - yb) * i / n, yb + (yt - .03 - yb) * (i + 1) / n
        h0, h1 = .0145 - .008 * (y0 - yb) / (yt - yb), .0145 - .008 * (y1 - yb) / (yt - yb)
        for s in (-1, 1):
            b.rod((mx + s * .0022, y0, mz - s * h0), (mx + s * .0022, y1, mz + s * h1), .0016, SWHI, 3)
    b.lathe(mx, yt - .004, mz, [(.0095, 0), (.0115, .003), (.0115, .008), (.006, .012), (.0045, .018), (.0088, .025), (.0075, .032), (.0025, .040), (0, .056)], SRED, n=10)
    b.lathe(mx, yb - .002, mz, [(.019, 0), (.019, .004), (.013, .008), (0, .008)], SGRN_D, n=12)
    # lamp behind the lenses
    with b.at(mx + .017, .206, mz - .034):
        b.box(0, 0, 0, .018, .028, .02, SGRN_D, bev=.003)
        b.lathe(0, .027, 0, [(.0085, 0), (.0095, .003), (.005, .008), (.0065, .011), (0, .014)], SBRA, n=8)
        b.box(-.0095, .006, 0, .002, .014, .012, SLIT, bev=0)
    b.rod((mx, .21, mz - .006), (mx + .017, .21, mz - .034), .0032, SGRN_D, 5)
    b.rod((mx, .042, mz + .024), (mx, .216, mz + .012), .0016, SSTE, 4)
    # the arm
    a = g.part("arm", (mx, .226, mz), dict(kind="swing", axis="x", angle=.85, time=.7))
    x = -.0095
    arm = [(-z, y) for z, y in [(-.2, -.0185), (-.183, 0), (-.2, .0185), (-.02, .0135), (.006, .012), (.006, -.012), (-.02, -.0135)]][::-1]
    a.prism(arm, .005, SRED, x=x, axis="x", bev=.0012)
    for s in (-1, 1):
        a.prism([(-z, y) for z, y in [(-.175, -.0174), (-.158, 0), (-.175, .0174), (-.154, .0168), (-.137, 0), (-.154, -.0168)]][::-1], .0012, SWHI, x=x + s * .0028, axis="x", bev=0)
    boss(a, x - .003, 0, 0, [(.0105, 0), (.0105, .003), (.006, .006), (0, .006)], SBRA, -1, 12)
    a.cyl(-.012, 0, 0, .0042, .02, SSTE, n=8, axis="x")
    # spectacle plate with a red and a green glass
    for (z, y), c in (((-.032, .012), L_RED), ((-.0365, -.021), L_GRN)):
        a.torus(x, y, z, .0145, .0032, SGRN_D, n=16, k=5, axis="x")
        a.lathe(x - .002, y, z, [(.0, -.002), (.009, 0), (.0135, .002), (.009, .004), (0, .006)][::1], c, n=14, axis="x")
    a.beam((x, .004, -.004), (x, .010, -.019), .012, .004, SGRN_D, bev=0)
    a.beam((x, -.004, -.002), (x, -.016, -.023), .010, .004, SGRN_D, bev=0)
    # the loop of the lever action: a point lever with its weight
    l = g.part("loop", (0, -.022, .085), dict(kind="open", axis="x", angle=-.62, when="fire"))
    sweep(l, curve([(0, .004, .01), (0, -.022, .018), (0, -.052, .004), (0, -.062, -.036), (0, -.055, -.082), (0, -.034, -.104), (0, -.018, -.09)], 3), oval(1, 1, 8, 2.6), SBRA, scale=lambda q: (.0062, .004))
    l.lathe(-.010, -.0615, -.045, [(0, 0), (.013, 0), (.0145, .002), (.0145, .018), (.013, .02), (0, .02)], SWHI, n=16, axis="x")
    for s in (-1, 1):
        l.box(s * .0105, -.076, -.0378, .0012, .029, .0145, INK, bev=0)
    side_loft(b, line([(.03, -.02), (.026, -.032), (.027, -.044), (.034, -.054)], 3), oval(.004, .0036, 6), SRED)
