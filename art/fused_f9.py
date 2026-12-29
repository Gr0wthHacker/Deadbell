"""Five guns that bowl: a fairground car on a saw, a sweet jar of marbles in a slingshot fork, a bead abacus, a harbor tug and a log flume."""
from fuse_lib import *
from mathutils import Matrix, Vector

CHROME = M("ccd4d8", .22, .55, edge="ffffff", vary=.03)
CHROME_D = M("8b969e", .3, .5, edge="e8f0f4", vary=.03)
RUBBER = M("25272c", .62, .05, edge="6d727a", vary=.04)
LAMP = Mat("ffb648", .3, glow=.55, wear=0, dirt=0, vary=.05)


# ---------------------------------------------------------------- shapes
def rings(m, rows, mat, soft=40, caps=True):
    """Closed rings of points joined into one skin"""
    k, n = len(rows[0]), len(rows)
    vs = [tuple(p) for r in rows for p in r]
    fs = [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(n - 1) for j in range(k)]
    if caps:
        fs += [tuple(range(k)), tuple(range((n - 1) * k, n * k))]
    solid(m, vs, fs, mat, soft)


def swirl(m, p, r, mats, n=12, k=6, twist=0., turn=(0, 0, 0), wide=1):
    """A ball painted in slices from pole to pole. mats: the paint of each slice, twist: how far a slice winds on its way down, wide: slices that share a paint"""
    with m.at(*p, rx=turn[0], ry=turn[1], rz=turn[2]):
        def at(i, j):
            a = PI * j / k
            b = 2 * PI * i / n + twist * j / k
            return (r * sin(a) * sin(b), r * cos(a), r * sin(a) * cos(b))
        by = {}
        for i in range(n):
            by.setdefault(id(mats[i // wide % len(mats)]), (mats[i // wide % len(mats)], []))[1].append(i)
        for mat, sl in by.values():
            vs, ix, fs = [], {}, []

            def v(i, j):
                q = (0 if j in (0, k) else i % n, j)
                if q not in ix:
                    ix[q] = len(vs)
                    vs.append(at(*q))
                return ix[q]
            for i in sl:
                for j in range(k):
                    f = [v(i, j), v(i, j + 1), v(i + 1, j + 1), v(i + 1, j)]
                    f = [q for a, q in enumerate(f) if q not in f[:a]]
                    fs.append(tuple(f))
            m.faces(vs, fs, mat, soft=80)


def inner(m, prof, mat, n=20, y=0, **k):
    """The inside of something turned: only its far wall is seen"""
    m.lathe(0, y, 0, prof[::-1], mat, n=n, **k)


def bead(m, p, r, mat, n=8, d=None, flat=.82):
    """A round bead with its hole along d"""
    with aim(m, p, Vector(p) + (Vector(d) if d is not None else Y)):
        m.lathe(0, 0, 0, [(r * .3, -r * flat), (r * .86, -r * flat * .5), (r, 0), (r * .86, r * flat * .5), (r * .3, r * flat)], mat, n=n, soft=70)


def pistol(m, mat, cap, ribs=None, w=.0175, d=.026, top=-.045, low=-.158, rake=.02, n=12, p=2.6, swell=.12):
    """An upright grip for the right hand"""
    st = []
    for i in range(6):
        t = i / 5
        k = 1 + swell * sin(PI * min(1, t * 1.15)) - .06 * t
        st.append((0, top + (low - top) * t, .006 - rake * t, w * k, d * k))
    loft(m, [(x, y, z, a, b) for x, y, z, a, b in st], mat, n=n, p=p, step=2)
    a = st[-1]
    loft(m, [(0, low + .003, a[2], w * 1.08, d * 1.08), (0, low - .003, a[2] - .0005, w * 1.16, d * 1.14), (0, low - .01, a[2] - .0015, w * 1.1, d * 1.08), (0, low - .014, a[2] - .002, w * .7, d * .75)], cap, n=n, p=p, step=1)
    return st


# ================================================================ Bumper Cars: a fairground car whose chassis is a saw
LIME = M("93cc1e", .2, .3, edge="d8f58a", vary=.1, scale=60)
TANG = M("f0702c", .42, 0, edge="ffc08a", vary=.04)
PIPING = M("f6eed8", .45, 0, edge="ffffff", vary=.03)


def dodgem_ball(m, r, n=16):
    """Chrome with a rubber tire round its middle and an orange button on each side"""
    m.lathe(-r, 0, 0, [(0, 0), (r * .3, r * .046), (r * .6, r * .2), (r * .8, r * .4), (r * .93, r * .66), (r * .93, r * 1.34), (r * .8, r * 1.6), (r * .6, r * 1.8), (r * .3, r * 1.954), (0, r * 2)], CHROME, n=n, axis="x", soft=60)
    m.lathe(-r * .34, 0, 0, [(r * .9, 0), (r * 1.02, r * .06), (r * 1.07, r * .2), (r * 1.07, r * .48), (r * 1.02, r * .62), (r * .9, r * .68)], RUBBER, n=n, axis="x", soft=50)
    for s in (1, -1):
        boss(m, s * r * .9, 0, 0, [(r * .36, 0), (r * .36, r * .1), (r * .26, r * .16), (0, r * .17)], TANG, s, n=max(8, n - 6))
        for i in range(3):
            a = i * 2 * PI / 3
            m.box(s * r * .72, r * .68 * sin(a) - r * .035, r * .68 * cos(a), r * .1, r * .07, r * .07, RUBBER, bev=0, rx=-a)


BLADE = M("8d9aa4", .38, .5, edge="ffffff")
CZ, SZ = .085, .15   # the middle of the car, and of the saw under it


def ringpath(w, z0, z1, y, n=36, p=2.5):
    c, h = (z0 + z1) / 2, (z1 - z0) / 2
    return [(u, y, c + v) for u, v in oval(w, h, n, p)]


@fused("kegler+sawcaster", load=[-.08, -.42, .34, .4, .16, 0], muzzle=[0, .04, .41], L=dict(p=[0, -.125, .2], n=[-.98, .06, -.1], d=[-.12, .05, 1]), mag=[.03, .15, .1], off=[.12, .08, .03], act=[.15, .125, .075], back=[.15, .105, -.005],
       junk=[[.075, .09, -.02], [-.075, .09, -.02], [.04, .1, .25], [0, -.09, .1]],
       flash=dict(kind="ring", col="#d8ff8a", size=.6), fx=[dict(kind="spark", at=[0, .33, -.065], when="always", col="#bfe4ff", n=2), dict(kind="arc", at=[0, .33, -.065], to=[.05, .375, -.105], when="fire", col="#cfeaff", n=4), dict(kind="spark", at=[0, .0, .39], when="fire", col="#ffe08a", n=6)])
def bumper_cars(g):
    b = g.body
    b.stack.append(Matrix.Translation((0, 0, .055)))   # the car rides a little ahead of the hands

    def part(name, at, move):
        return g.part(name, (at[0], at[1], at[2] + .055), move)
    # the tub: a round nose, a well for one passenger, a high back; a tunnel from the seat out through the mouth
    wide = keys((0, .05), (.07, .085), (.2, .113), (.45, .124), (.7, .122), (.86, .104), (.95, .083), (1, .07))
    high = keys((0, .06), (.05, .13), (.13, .192), (.22, .196), (.44, .118), (.6, .121), (.8, .128), (.93, .108), (1, .09))
    rows = []
    for i in range(20):
        t = i / 19
        z, w, h = -.135 + .468 * t, wide(t), high(t)
        rows.append([(u * w, -.034 + (v + 1) / 2 * (h + .034), z) for u, v in oval(1, 1, 22, 2.45)])

    def away(t):
        t.ball(0, .147, .045, .0835, LIME, s=(1, 1.25, 1.0), sub=3)
        t.cyl(0, .042, .06, .069, .4, LIME, n=24, axis="z")
    cut(b, LIME, lambda t: rings(t, rows, LIME), away, bev=.0, soft=48)
    # one broad stripe down the bonnet, piped on both edges
    crest = lambda z: high((z + .135) / .468)
    for mat, x0, w, up in ((TANG, 0, .036, .0012), (PIPING, .0215, .005, .0022), (PIPING, -.0215, .005, .0022)):
        strap(b, [(x0, crest(z) + up - .0016, z) for z in [.147 + .172 * i / 7 for i in range(8)]], w, .004, mat, side=X, k=4, sq=.5)
    b.lathe(0, .042, 0, [(.0685, .335), (.0685, .1)], INK, n=24, axis="z")
    b.lathe(0, .042, 0, [(.0685, .1), (0, .1)], HOLE, n=24, axis="z")
    # chrome lips
    b.torus(0, .042, .331, .0725, .0085, CHROME, n=26, k=7, axis="z")
    # bumper: a fat rubber ring on a chrome rail
    tire = ringpath(.13, -.142, .328, .0, 32)
    b.tube(tire, .0275, RUBBER, n=8, closed=True)
    b.tube(ringpath(.1545, -.1665, .3525, .0, 32), .0052, PIPING, n=5, closed=True)
    # the seat: orange leather, cream piping, the back buttoned
    with b.at(0, .128, .043):
        inner(b, [(0, -.0905), (.045, -.078), (.07, -.052), (.083, -.02), (.0845, .012)], TANG, n=22)
    b.tube([(.0845 * sin(a), .138 + .058 * max(0, -cos(a)) + .004 * cos(a), .043 + .083 * cos(a)) for a in [2 * PI * i / 26 for i in range(26)]], .0062, PIPING, n=6, closed=True)
    # headlamps like two eyes
    def lamp(s):
        with aim(b, (s * .083, .112, .2), (s * .088, .112, .3), 0):
            b.lathe(0, 0, 0, [(0, -.012), (.012, -.006), (.024, .012), (.0295, .034), (.03, .046), (.0275, .05), (.0245, .047)], CHROME, n=16)
            b.lathe(0, 0, 0, [(.0255, .046), (.019, .053), (.009, .0565), (0, .0575)], LAMP, n=14)
        # a chrome flash along the flank, wide ahead and drawn out to a point behind
        P = [(.115, .062, .255), (.129, .066, .19), (.1325, .064, .1), (.1325, .062, .02), (.122, .064, -.075)]
        strap(b, [(s * (x - .002), y, z) for x, y, z in curve(P, 4)], keys((0, .004), (.3, .022), (1, .003)), .006, CHROME, side=Y, k=6)
        with b.at(s * .13, .058, .035, rz=-s * PI / 2):
            b.lathe(0, 0, 0, [(.0275, -.004), (.0275, .006), (.0245, .008), (.0225, .0065)], CHROME, n=20)
            b.cyl(0, .0, 0, .0235, .0066, PIPING, n=20)
        Q = [(.012, .0145), (-.0125, .0145), (-.0125, .008), (.0035, .008), (-.007, -.0145), (.001, -.0145), (.012, .008)]
        b.prism([(.035 + s * -z, .058 + y) for z, y in (Q if s < 0 else Q[::1])], .003, INK, x=s * .1375, axis="x", bev=0)
    mirror(lamp)
    # a windshield bow and the steering wheel
    b.tube(curve([(.07, .125, .125), (.062, .168, .135), (.034, .188, .14), (0, .192, .141), (-.034, .188, .14), (-.062, .168, .135), (-.07, .125, .125)], 3), .0042, CHROME, n=6)
    w = part("wheel", (0, .152, .131), dict(kind="swing", axis=[0, .5, -.866], angle=1.1, time=.5))
    with aim(w, (0, 0, 0), (0, .5, -.866)):
        w.torus(0, .008, 0, .027, .0042, RUBBER, n=16, k=5)
        w.cyl(0, -.02, 0, .0045, .03, CHROME, n=6)
        w.cyl(0, .005, 0, .0085, .006, TANG, n=9)
        for i in range(3):
            w.rod((0, .008, 0), (.026 * sin(i * 2.094), .008, .026 * cos(i * 2.094)), .0024, CHROME, 4)
    # the passenger
    q = part("ball", (0, .127, .043), dict(kind="slide", by=[0, -.084, .2], back=.5, also=dict(kind="drop", by=[.06, .16, 0])))
    dodgem_ball(q, .064, 14)
    # the pole: a brass socket on the tail, a spring foot, a contact shoe that trails on the ceiling
    b.lathe(0, .205, -.092, [(.022, -.03), (.022, .0), (.018, .006), (.0125, .009), (.0125, .018), (.009, .02)], CHROME, n=14)
    p = part("pole", (0, .22, -.092), dict(kind="lag", axis="x", angle=.07))
    spring(p, .0095, .0026, .034, 5, CHROME_D, seg=9, n=4)
    p.rod((0, 0, 0), (0, .075, -.004), .0052, CHROME, 8, r2=.0042)
    for y in (.044, .06):
        p.lathe(0, y, -.003, [(.0052, -.004), (.0082, -.002), (.0082, .002), (.0052, .004)], TANG, n=8)
    p.lathe(0, .071, -.004, [(.006, 0), (.013, .004), (.013, .012), (.006, .016)], TANG, n=10)
    strap(p, curve([(0, .097, .042), (0, .0995, .02), (0, .092, -.004), (0, .0905, -.03), (0, .096, -.048), (0, .106, -.058)], 3), keys((0, .02), (.35, .036), (1, .026)), .0042, COPPER, side=X, k=6)
    p.tube(curve([(.0, .077, -.01), (.0, .065, -.022), (0, .04, -.024), (0, .01, -.026), (0, -.02, -.02)], 2), .0024, RUBBER, n=4)
    # the saw under the floor turns with the wheels it hasn't got
    d = part("saw", (0, -.0435, SZ), dict(kind="spin", axis="y", idle=.12, fire=4))
    with d.at(rz=PI / 2):
        sawdisc(d, 0, 0, 0, .2, 20, .0075, BLADE, bite=.17)
        d.cyl(-.006, 0, 0, .06, .012, CHROME_D, n=22, axis="x")
    b.stack.pop()
    # the pan that carries it all, a grip at each end of it
    def pan(t):
        t.cyl(0, -.0665, SZ + .055, .064, .015, INK, n=26, r2=.056)
        t.box(0, -.086, .098, .034, .03, .25, INK, bev=.008)
        t.ball(0, -.07, .0, .027, INK, s=(.85, .9, 1.1))
        t.ball(0, -.07, .2, .025, INK, s=(.9, .9, 1.1))
    cast(b, CHROME_D, pan, voxel=.004, smooth=5, tris=440)
    pistol(b, TANG, CHROME, top=-.065, low=-.16)
    for k in range(5):
        y = -.093 - k * .0135
        t = (y + .065) / -.095
        loft(b, [(0, y + .003, .006 - .02 * t, .0195, .0285), (0, y, .006 - .02 * t, .0212, .0302), (0, y - .003, .006 - .02 * t, .0195, .0285)], TANG, n=12, p=2.6, step=1)
    with b.at(0, 0, .2):
        b.lathe(0, -.178, 0, [(0, 0), (.012, .001), (.0195, .006), (.0195, .014), (.0165, .018)], CHROME, n=14)
        pr = [(.0165, -.16)]
        for k in range(5):
            y = -.153 + k * .0145
            pr += [(.0205, y), (.0205, y + .007), (.0178, y + .0105)]
        b.lathe(0, 0, 0, pr + [(.018, -.074)], TANG, n=14, soft=60)
    trigger(b, z=.043, y=-.082, mat=CHROME_D, guard=CHROME, z1=.1, low=-.138)
    # the lever at the driver's left hand
    v = part("lever", (.112, .078, -.02), dict(kind="open", axis="-x", angle=.75, when="reload"))
    v.cyl(-.006, 0, 0, .0125, .022, CHROME, n=12, axis="x", bev=.002)
    v.tube(curve([(.012, 0, 0), (.026, .014, .014), (.033, .036, .032)], 3), .0046, CHROME, n=6)
    v.ball(.035, .046, .04, .0135, TANG, sub=2)
    k = g.loose("x_ball")
    dodgem_ball(k, .3, 18)


# ================================================================ Loose Marbles: a sweet jar tipped over three gutters, in the fork of a slingshot
AQUA = Mat("8fd6d2", .2, 0, ao=.3, glow=.1, wear=0, dirt=0, rust=0, vary=.05, edge="e8fffb")
AQUA_L = M("c9f0ea", .14, .1, edge="ffffff", vary=.03)
SHINE = Mat("ffffff", .1, glow=.25, wear=0, dirt=0, vary=0)
TIN = M("ee6a9c", .32, .12, edge="ffd0e2", vary=.04)
GOLD = M("e3b23c", .3, .5, edge="fff0b0", vary=.05)
ASH = M("d9b683", .55, 0, vary=.14, scale=9, streak=.25, edge="f7e2ba")
BARK = M("6e5a48", .85, 0, vary=.25, scale=30, edge="a48b70")
BAND = M("a8234f", .6, 0, edge="f07aa0", vary=.04)
HIDE = M("8a5230", .7, 0, edge="c98d5c")


def glassy(c):
    return Mat(c, .16, 0, ao=.55, glow=.09, wear=0, dirt=0, rust=0, vary=.06)


EYES = [(glassy("1f56c8"), glassy("f4f2ea")), (glassy("f0a31c"), glassy("7a2a12")), (glassy("1fa05a"), glassy("ffe45c")), (glassy("d3202e"), glassy("ffffff")), (glassy("f3efe4"), glassy("2468d8")), (glassy("20b7c4"), glassy("ff7a2a")), (glassy("7b38b8"), glassy("ffc2e0")), (glassy("ffcf3a"), glassy("1c8f6a")), (glassy("f3efe4"), glassy("e0303a")), (glassy("ff7d2e"), glassy("fff0c0"))]


def marble(m, p, r, i, n=8, k=4, turn=None):
    a, c = EYES[i % len(EYES)]
    swirl(m, p, r, [a, a, c, a] if n == 8 else [a, a, a, c, c, a], n=n, k=k, twist=1.5, turn=turn or (i * 1.7, i * 2.3, i * .9))


def gutter(m, path, R, th, mat, rail, n=8):
    """A half pipe that lies open to the sky, with a round rail along each edge"""
    a = [(R + th) * 1.0 * cos(PI * (1 + i / n)) for i in range(n + 1)]
    u = [((R + th) * cos(PI * (1 + i / n)), (R + th) * sin(PI * (1 + i / n))) for i in range(n + 1)] + [(R * cos(PI * (2 - i / n)), R * sin(PI * (2 - i / n))) for i in range(n + 1)]
    del a
    sweep(m, path, u, mat, soft=40)
    P = [Vector(p) for p in path]
    for s in (1, -1):
        o = []
        for i, p in enumerate(P):
            t = (P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]).normalized()
            o.append(p + Y.cross(t).normalized() * s * (R + th / 2) + Y * .001)
        m.tube(o, th * .72, rail, n=6)


JY, JZ, JT = .012, .158, math.radians(-47)


def jar_at(u, v, w):
    """A place in the leaning jar: across, along from the spout to the lid, round toward the sky"""
    c, s = cos(JT), sin(JT)
    return (u, JY + v * c - w * s, JZ + v * s + w * c)


@fused("kegler+scattergun", load=[-.08, -.4, .32, .4, .16, 0], muzzle=[[0, .02, .46], [.12, .015, .43], [-.12, .015, .43]], L=dict(p=[0, -.125, .215], n=[-.98, .06, -.1], d=[-.12, .05, 1]), mag=[.03, .2, -.06], off=[.13, .12, -.06], act=[.02, .21, -.1], back=[.02, .2, -.13],
       junk=[[.055, -.04, .09], [-.055, -.04, .09], [0, -.05, .3], [0, -.07, .06]],
       flash=dict(kind="fan", col="#ffe2a0", size=.6), fx=[dict(kind="spark", at=[0, .04, .4], when="fire", col="#8fe6ff", n=4), dict(kind="spark", at=[.1, .03, .38], when="fire", col="#ff9a5a", n=3), dict(kind="spark", at=[-.1, .03, .38], when="fire", col="#a8ff9a", n=3)])
def loose_marbles(g):
    b = g.body
    prof = [(.052, .012), (.082, .024), (.1, .05), (.106, .085), (.106, .165), (.1, .195), (.084, .214), (.076, .224)]
    with b.at(0, JY, JZ, rx=JT):
        b.lathe(0, 0, 0, prof[::-1], AQUA, n=22)
        # rings pressed into the glass, and the light that lies along it
        for y, r in ((.07, .1045), (.196, .0995)):
            b.torus(0, y, 0, r, .0036, AQUA_L, n=20, k=4)
        for a, y0, y1, w in ((.95, .082, .18, .009), (-.95, .082, .18, .009)):
            o = Vector((sin(a), 0, cos(a)))
            strap(b, [o * .1065 + Y * (y0 + (y1 - y0) * i / 3) for i in range(4)], lambda t, w=w: w * (.35 + 1.3 * sin(PI * min(1, max(0, t)))) * .62, .0012, SHINE, side=Y.cross(o), k=4, sq=.5)
        b.cyl(0, .02, 0, .045, .1, M("2f6f78", .5), n=9)
    # the marbles
    k = 0
    for y, r, n, o in ((.075, .077, 9, .0), (.117, .079, 9, .35), (.158, .078, 9, .0), (.187, .067, 8, .3)):
        for i in range(n):
            a = 2 * PI * (i + o) / n + .1 * sin(k * 5.1)
            p = jar_at(r * sin(a), y + .005 * sin(k * 3.3), r * cos(a))
            k += 1
            if p[1] > .165 + .01 * sin(k * 2.1):
                continue
            marble(b, p, .0262, (k * 7 + k // 3) % 10)
    top = g.part("heap", jar_at(0, .13, 0), dict(kind="slide", by=[0, -.012, .012], back=.35, also=dict(kind="swing", axis="x", angle=.12, time=.3)))
    c = jar_at(0, .13, 0)
    for i, (x, z, y) in enumerate(((.029, .044, .156), (-.027, .05, .158), (.003, .094, .15), (0, .026, .15), (.054, .078, .143), (-.05, .09, .142))):
        marble(top, (x - c[0], y - c[1], z - c[2]), .026, i * 3 + 1)
    # the lid: red tin with a rolled gold edge, hinged at the back
    h = g.part("lid", jar_at(0, .226, -.08), dict(kind="open", axis="-x", angle=1.25, when="reload"))
    with h.at(rx=JT):
        h.lathe(0, 0, .08, [(.072, -.012), (.084, -.012), (.0865, -.009), (.0865, -.005), (.0835, -.002), (.0835, .013), (.08, .018), (.068, .022), (.05, .0255), (.02, .028), (0, .028)], TIN, n=22)
        h.lathe(0, 0, .08, [(0, -.0095), (.073, -.0095)], GOLD, n=22)
        h.torus(0, -.0085, .08, .0855, .0035, GOLD, n=22, k=5)
        h.torus(0, .0225, .08, .062, .0024, GOLD, n=20, k=4)
        h.lathe(0, .027, .08, [(.012, 0), (.007, .004), (.0075, .009), (.0135, .015), (.0145, .021), (.01, .027), (0, .029)], GOLD, n=12)
        h.cyl(-.02, 0, -.006, .0055, .04, GOLD, n=8, axis="x")
    # the gate under the spout: one way in, three ways out
    ways = [[(0, .012, .17), (0, .008, .27), (0, .004, .36), (0, .006, .44)]]
    for s in (1, -1):
        ways.append([(s * .03, .012, .17), (s * .052, .008, .25), (s * .09, .003, .335), (s * .125, .005, .405)])
    ways = [curve(w, 2) for w in ways]

    def gate(t):
        with t.at(0, JY, JZ, rx=JT):
            t.lathe(0, 0, 0, [(0, -.03), (.04, -.03), (.05, -.01), (.06, .008), (.088, .024), (.105, .046), (.105, .054), (.09, .056), (0, .056)], TIN, n=22)
        for w in ways:
            t.tube(w[:4], .044, TIN, n=14)
        t.box(0, -.05, .1, .062, .05, .15, TIN, bev=.012)
        t.box(0, -.052, .03, .04, .04, .11, TIN, bev=.012)

    def holes(t):
        with t.at(0, JY, JZ, rx=JT):
            t.lathe(0, 0, 0, [(0, .02), (.06, .02), (.1005, .048), (.1005, .09), (0, .09)], TIN, n=22)
        for w in ways:
            t.tube([w[2], w[3], tuple(Vector(w[3]) * 2 - Vector(w[2]))], .033, HOLE, n=12)
    cut(b, TIN, lambda t: cast(t, TIN, gate, voxel=.0045, smooth=7, tris=780), holes, bev=0, soft=45)
    with b.at(0, JY, JZ, rx=JT):
        b.torus(0, .053, 0, .1045, .0042, GOLD, n=22, k=5)
    # gutters of maple between red rails, a gold lip on each
    for i, w in enumerate(ways):
        gutter(b, w[2:], .0325, .006, ASH, TIN, n=6)
        a, e = Vector(w[-2]), Vector(w[-1])
        d = (e - a).normalized()
        sd = Y.cross(d).normalized()
        b.tube([e + sd * .0357 * cos(q) + Y * .0357 * sin(q) for q in [PI * (1 + j / 8) for j in range(9)]], .0052, GOLD, n=5)
        m = g.part(f"shot{i}", tuple(Vector(w[4]) + Y * .001), dict(kind="slide", by=[round(v * .17, 3) for v in d], back=.55 + .12 * i))
        marble(m, (0, 0, 0), .0315, (3, 0, 2)[i], n=12, k=7, turn=(.4, .3 + i, .8))
    # the fork of a slingshot: peeled ash with a little bark left on it, both arms round the jar
    F = .212
    loft(b, [(0, -.178, F, .015, .015), (0, -.13, F, .0165, .0165), (0, -.075, F, .0175, .018), (0, -.048, F, .024, .019)], ASH, n=10, p=2, step=2)
    b.lathe(0, -.186, F, [(0, 0), (.012, .001), (.0175, .005), (.0175, .011), (.0145, .014)], BARK, n=10)

    def arm(s):
        loft(b, [(s * .004, -.055, F, .017, .017), (s * .045, -.052, F, .0155, .0155), (s * .098, -.028, F - .005, .0145, .0145), (s * .126, .03, F - .016, .0135, .0135), (s * .13, .1, F - .03, .0125, .0125), (s * .137, .15, F - .036, .0135, .0135), (s * .139, .17, F - .038, .0125, .0125)], ASH, n=8, p=2, step=2)
        b.lathe(s * .1395, .17, F - .038, [(.0125, -.006), (.0148, 0), (.0135, .006), (.007, .01), (0, .0105)], BARK, n=9)
        loft(b, [(s * .1, -.0275, F - .006, .0155, .0155), (s * .122, .012, F - .0125, .0152, .0152), (s * .129, .044, F - .019, .0143, .0143)], BARK, n=8, p=2, step=1)
        for i in range(3):
            b.torus(s * .1345, .128 + i * .0065, F - .033, .0142, .0036, BAND, n=8, k=4)
    mirror(arm)
    # red rubber back to a leather pouch behind the jar: drawn while it is loaded
    q = g.part("sling", (0, .135, F - .032), dict(kind="pull", by=[0, -.004, .034]))

    def rubber(s):
        strap(q, curve([(s * .128, 0, .022), (s * .1235, .002, -.004), (s * .1245, .004, -.12), (s * .112, .0, -.235), (s * .055, -.006, -.292)], 3), .011, .0045, BAND, side=Y, k=6)
    mirror(rubber)
    strap(q, curve([(.06, -.006, -.29), (.03, -.006, -.303), (0, -.006, -.307), (-.03, -.006, -.303), (-.06, -.006, -.29)], 2), keys((0, .014), (.4, .04), (.6, .04), (1, .014)), .005, HIDE, side=Y, k=6)
    marble(q, (0, -.006, -.281), .023, 5)
    # right hand: ash with a winding of red rubber, a gold butt
    st = pistol(b, ASH, GOLD, w=.0175, d=.0245, top=-.05, low=-.162, rake=.026, n=10, p=2.2)
    for i in range(5):
        t = .16 + i * .066
        k = 1 + .12 * sin(PI * min(1, t * 1.15)) - .06 * t
        c = [(.0184 * k * cos(a), -.05 - .112 * t + .003 * sin(a), .006 - .026 * t + .0254 * k * sin(a)) for a in [2 * PI * j / 10 for j in range(10)]]
        b.tube(c, .0036, BAND, n=4, closed=True)
    trigger(b, z=.046, y=-.05, mat=GOLD, guard=GOLD, z1=.108, low=-.108)
    x = g.loose("x_ball")
    a, c = EYES[0]
    swirl(x, (0, 0, 0), .3, [a, a, a, EYES[0][1], EYES[2][1], a], n=18, k=12, twist=1.6, turn=(.5, .2, 1.1))


# ================================================================ Bead Curtain: an abacus bent into a roof, beads on wires, a curtain in front
ROSEW = M("6a2230", .58, 0, vary=.16, scale=10, streak=.2, edge="c56a62")
ROSE_D = M("43161f", .34, .05, vary=.12, scale=10, edge="9a4a48")
JADE = Mat("3fb98a", .18, 0, wear=.25, dirt=0, rust=0, vary=.16, scale=14, glow=.05, edge="c8ffe2")
JADE_L = Mat("a9e6c4", .2, 0, wear=.2, dirt=0, rust=0, vary=.12, scale=14, glow=.05, edge="ffffff")
AMBER = Mat("f39a1f", .14, 0, wear=.2, dirt=0, rust=0, vary=.14, scale=14, glow=.1, edge="ffe19a")
IVORY = M("f1e4c4", .32, 0, vary=.05, edge="ffffff")
WIRE = M("e0a94c", .32, .5, edge="ffe9b0")
SILK = M("f0a93a", .75, 0, vary=.12, scale=60, edge="ffd98a")


def disc(m, p, r, h, mat, d=X, n=7):
    """A bead worn smooth, on a wire that runs along d"""
    with aim(m, p, Vector(p) + Vector(d)):
        m.lathe(0, 0, 0, [(r * .3, -h), (r * .95, -h * .4), (r * .95, h * .4), (r * .3, h)], mat, n=n, soft=75)


def diamond(m, p, r, h, mat, n=5):
    m.lathe(*p, [(r * .25, -h), (r, 0), (r * .25, h)], mat, n=n, soft=20)


def facet(m, r, mat, n=10, k=7, cap=BRASS):
    """A big bead cut in flat faces, with a metal ring at each end of its hole. The hole runs across"""
    pr = [(r * sin(PI * (.1 + .8 * i / k)), -r * cos(PI * (.1 + .8 * i / k))) for i in range(k + 1)]
    m.lathe(0, 0, 0, pr, mat, n=n, axis="x", soft=5)
    for s in (1, -1):
        boss(m, s * r * .9, 0, 0, [(r * .36, 0), (r * .4, r * .06), (r * .34, r * .12), (r * .2, r * .13), (r * .17, r * .03), (0, r * .02)], cap, s, n=n)


ROOF = [(-.215, .0), (-.185, .07), (-.12, .15), (-.01, .212), (.11, .228), (.23, .2), (.34, .15), (.405, .133), (.45, .15)]


@fused("kegler+wiregun", load=[-.08, -.42, .32, .4, .14, 0], muzzle=[0, .05, .46], line="#ffd070", L=dict(p=[0, -.125, .235], n=[-.98, .06, -.1], d=[-.12, .05, 1]), mag=[.03, .1, .02], off=[.16, .08, .0], act=[.165, .085, -.055], back=[.165, .05, -.09],
       junk=[[.1, -.045, .12], [-.1, -.045, .12], [0, -.055, .33], [0, .0, -.19]],
       flash=dict(kind="ring", col="#a8ffd0", size=.55), fx=[dict(kind="spark", at=[0, .06, .43], when="fire", col="#ffd070", n=5), dict(kind="glow", at=[0, .06, .13], when="hot", col="#6effb4", n=2)])
def bead_curtain(g):
    b = g.body
    P = line(ROOF, 4)
    n = len(P) - 1

    def roof(t):
        i = min(n - 1, int(t * n))
        k = t * n - i
        return (P[i][0] + (P[i + 1][0] - P[i][0]) * k, P[i][1] + (P[i + 1][1] - P[i][1]) * k)
    half = keys((0, .034), (.1, .07), (.32, .134), (1, .134))
    # side rails: up from the stern, over, and out like the eave of a temple; between them the beam that parts the beads
    for s in (1, -1):
        strap(b, [(s * half(i / n), y, z) for i, (z, y) in enumerate(P)], .017, keys((0, .034), (.25, .028), (.85, .024), (1, .014)), ROSEW, side=X, k=6, sq=.6)
        b.ball(s * .134, P[-1][1] + .002, P[-1][0] + .002, .0125, WIRE, sub=1)
        # an ivory line let into the outer face
        strap(b, [(s * (half(i / n) + .0082), y, z) for i, (z, y) in enumerate(P) if .28 < i / n < .93], .0022, .0045, IVORY, side=X, k=4)
    rods = [.3 + .56 * i / 6 for i in range(7)]
    BX = .05
    strap(b, [(BX, y, z) for i, (z, y) in enumerate(P) if .27 < i / n < .9], .009, .017, ROSE_D, side=X, k=6, sq=.6)
    for i, t in enumerate(rods):
        z, y = roof(t)
        b.rod((-.146, y, z), (.146, y, z), .0032, WIRE, 5)
        for s in (1, -1):
            b.ball(s * .148, y, z, .0085, WIRE, sub=1)
        r = g.part(f"row{i}", (0, y, z), dict(kind="slide", by=[.022 if i % 2 else -.022, 0, 0], back=.18 + .07 * i))
        o = -.011 if i % 2 else .011
        pat = "JJAJJ JAAAJ AAIAA AIJIA AAIAA JAAAJ JJAJJ".split()[i]
        for j in range(5):
            disc(r, (-.0405 + (j - 2) * .0262 + o, 0, 0), .019, .0128, dict(J=JADE, A=AMBER, I=IVORY)[pat[j]])
        for j in range(2):
            disc(r, (.0915 + (j - .5) * .0262 + o * .55, 0, 0), .019, .0128, JADE if i % 2 else JADE_L)
    # the hull: a shallow boat of rosewood with a lane down the middle
    hw = keys((0, .03), (.12, .062), (.35, .1), (.75, .1), (1, .086))
    lo = keys((0, -.012), (.2, -.052), (.5, -.07), (.8, -.062), (1, -.036))
    hi = keys((0, .038), (.12, .024), (.3, .012), (.8, .008), (1, .008))
    rows = []
    for i in range(15):
        t = i / 14
        rows.append([(u * hw(t), (lo(t) + hi(t)) / 2 + v * (hi(t) - lo(t)) / 2, -.232 + .662 * t) for u, v in oval(1, 1, 16, 2.15)])
    cut(b, ROSEW, lambda t: rings(t, rows, ROSEW), lambda t: t.cyl(0, .058, .045, .083, .6, ROSEW, n=22, axis="z"), bev=.002, soft=45)
    arc = [(.0835 * cos(a), .0835 * sin(a)) for a in [math.radians(222 + 96 * i / 8) for i in range(9)]]
    sweep(b, [(0, .058, .05), (0, .058, .43)], arc + [(x * .965, y * .965) for x, y in arc[::-1]], IVORY, soft=40)
    for i in range(3):
        b.prism([(-.014, 0), (.014, 0), (0, .028)], .0016, JADE, y=-.0232, z=.255 + i * .05, axis="y", bev=0)
    with b.at(0, .013, -.224, rx=-PI / 2):
        b.lathe(0, 0, 0, [(.03, 0), (.034, .005), (.022, .011), (.0145, .018), (.0165, .026), (.0, .036)], WIRE, n=9)
    # posts at the bow, turned like a pair of chessmen, and the bar the curtain hangs from
    zc, yc = roof(.93)
    for s in (1, -1):
        z, y = roof(.8)
        b.lathe(s * .117, -.03, z, [(.0, -.012), (.012, -.008), (.017, .004), (.014, .014), (.0085, .02), (.0075, .05), (.0125, .066), (.0135, .074), (.0085, .086), (.0075, .15), (.012, y + .018)], WIRE, n=8)
        b.beam((s * .085, -.028, z), (s * .117, -.03, z), .02, .02, ROSE_D, bev=0)
    b.rod((-.134, yc, zc), (.134, yc, zc), .0062, WIRE, 8)
    c = g.part("curtain", (0, yc, zc), dict(kind="swing", axis="-x", angle=.95, time=.55, also=dict(kind="lag", axis="x", angle=.16)))
    for i in range(9):
        x = -.108 + i * .027
        k = 7 if i in (0, 8) else 5 if i in (1, 7) else 4 if i in (2, 6) else 3
        c.torus(x, 0, 0, .0085, .0022, WIRE, n=6, k=3, axis="x")
        L = .012 + k * .0232
        c.rod((x, -.006, 0), (x, -L - .006, 0), .0016, WIRE, 3)
        for j in range(k):
            diamond(c, (x, -.021 - j * .0232, 0), .0108 if (i + j) % 2 else .0092, .0108, (JADE, AMBER, JADE_L)[(j + abs(i - 4)) % 3])
        diamond(c, (x, -L - .012, 0), .0065, .013, WIRE, n=4)
    # the ball: one great bead of jade
    q = g.part("ball", (0, .0535, .135), dict(kind="slide", by=[0, 0, .2], back=.5, also=dict(kind="drop", by=[.14, .0, 0])))
    facet(q, .0765, JADE, n=11, k=7, cap=WIRE)
    # the reel all the wire comes from, across the stern under the roof
    d = g.part("reel", (0, .083, -.055), dict(kind="spin", axis="x", idle=0, fire=2.5))
    for s in (1, -1):
        d.lathe(s * .064 - .005, 0, 0, [(0, 0), (.046, 0), (.049, .003), (.049, .007), (.046, .01), (0, .01)], ROSE_D, n=13, axis="x")
        boss(d, s * .069, 0, 0, [(.019, 0), (.017, .004), (.0, .005)], IVORY, s, n=10)
    pr = [(.02, -.059)]
    for i in range(5):
        pr += [(.0375, -.057 + i * .023), (.0415, -.0455 + i * .023)]
    d.lathe(0, 0, 0, pr + [(.0375, .058), (.02, .059)], WIRE, n=14, axis="x", soft=70)
    d.rod((-.095, 0, 0), (.15, 0, 0), .0055, WIRE, 7)
    d.beam((.147, 0, 0), (.147, .036, -.012), .012, .007, WIRE, bev=.0015)
    d.lathe(.15, .036, -.012, [(.006, 0), (.0105, .006), (.0115, .015), (.0085, .024), (0, .026)], AMBER, n=9, axis="x")
    for s in (1, -1):
        plate(b, [(-.085, .01), (-.025, .01), (-.043, .09), (-.055, .096), (-.067, .09)], .009, ROSE_D, x=s * .087, bev=.002)
    # right hand: eight-sided rosewood with an ivory band and a foot of jade
    pistol(b, ROSE_D, JADE, w=.0178, d=.025, top=-.04, low=-.158, rake=.024, n=8, p=2.1, swell=.1)
    loft(b, [(0, -.072, .001, .0204, .0282), (0, -.077, -.0005, .0206, .0284)], IVORY, n=8, p=2.1, step=1)
    # left hand: a string of large beads, a silk tassel at the end
    y = -.062
    for r, h, mat in ((.017, .009, WIRE), (.0215, .021, JADE), (.0135, .004, WIRE), (.021, .021, ROSEW), (.0135, .004, WIRE), (.0205, .021, AMBER), (.0135, .004, WIRE), (.0165, .014, JADE_L)):
        b.lathe(0, y - h, .235, [(r * .45, 0), (r * .86, h * .16), (r, h * .5), (r * .86, h * .84), (r * .45, h)], mat, n=9, soft=70)
        y -= h
    a = g.part("tassel", (0, y, .235), dict(kind="lag", axis="x", angle=.35))
    a.lathe(0, -.05, 0, [(0, 0), (.0135, .0), (.0125, .02), (.0085, .036), (.0095, .041), (.006, .05), (0, .051)], SILK, n=10)
    a.torus(0, -.0135, 0, .0088, .0022, WIRE, n=9, k=4)
    trigger(b, z=.045, y=-.045, mat=WIRE, guard=WIRE, z1=.115, low=-.112)
    x = g.loose("x_ball")
    facet(x, .3, JADE, n=12, k=8, cap=WIRE)
    x.lathe(-.03, 0, 0, [(.29, 0), (.302, .01), (.302, .05), (.29, .06)], IVORY, n=12, axis="x", soft=5)
    # a post for the wire: beads on a stake, as if a string had been left standing
    w = g.loose("x_peg")
    for i in range(3):
        a = i * 2.094
        w.rod((0, .1, 0), (.13 * cos(a), 0, .13 * sin(a)), .016, WIRE, 4)
    w.rod((0, .04, 0), (0, .47, 0), .014, WIRE, 6)
    for y, r, mat in ((.13, .06, ROSEW), (.21, .052, JADE), (.285, .046, AMBER), (.355, .042, JADE)):
        w.lathe(0, y - .034, 0, [(r * .3, 0), (r * .9, .012), (r, .034), (r * .9, .056), (r * .3, .068)], mat, n=9, soft=70)
    w.torus(0, .43, 0, .045, .014, WIRE, n=10, k=4)
    w.ball(0, .5, 0, .042, AMBER, sub=1)


# ================================================================ Tugboat: a stout harbor tug with a buoy for a nose and a harpoon for a bowsprit
TAR = M("23262c", .36, .1, edge="7d858f", vary=.05)
LEAD = M("e0602a", .42, .05, edge="ffb48a", vary=.06)
BUFF = M("efcf8e", .45, 0, edge="fff0cc", vary=.04)
WHITE = M("f6f1e2", .35, 0, edge="ffffff", vary=.03)
DECK = M("b98350", .6, 0, vary=.2, scale=22, streak=.3, edge="e3b684")
ROPE = M("dcc493", .85, 0, vary=.14, scale=50, edge="fff0c8")
TYRE = M("4c525a", .75, 0, edge="99a1aa", vary=.05)
MAHOG = M("7a3a22", .38, 0, vary=.18, scale=12, streak=.2, edge="cf8a5c")
PANE = Mat("ffc45a", .25, glow=.6, wear=0, dirt=0, vary=.12, scale=30)
IRON = M("93a3ab", .36, .5, edge="eef6f8", vary=.06)


def hawser(m, p, R, r, mat, n=48, m3=12):
    """A ring of rope laid of three strands, facing ahead. m3: thirds of a turn the strands make on the way round"""
    k, vs = 6, []
    for i in range(n):
        a = 2 * PI * i / n
        for j in range(k):
            q = 2 * PI * j / k + a * m3 / 3
            rr = r * (1.13 if j % 2 else .7)
            u, v = R + rr * cos(q), rr * sin(q)
            vs.append((p[0] + u * cos(a), p[1] + u * sin(a), p[2] + v))
    fs = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
    c = (2 * m3) % k   # the last ring meets the first turned by this many corners
    fs += [((n - 1) * k + j, (n - 1) * k + (j + 1) % k, (j + 1 + c) % k, (j + c) % k) for j in range(k)]
    solid(m, vs, fs, mat, 75)


def buoy(m, r, n=16):
    """A steel mooring buoy: riveted belt, a ring at the nose"""
    m.lathe(0, 0, -r, [(0, 0), (r * .5, r * .134), (r * .87, r * .5), (r * .985, r * .84)], LEAD, n=n, axis="z", soft=60)
    m.lathe(0, 0, -r, [(r * .985, r * .84), (r * 1.045, r * .86), (r * 1.045, r * 1.14), (r * .985, r * 1.16)], IRON, n=n, axis="z", soft=40)
    m.lathe(0, 0, -r, [(r * .985, r * 1.16), (r * .87, r * 1.5), (r * .7, r * 1.714)], LEAD, n=n, axis="z", soft=60)
    m.lathe(0, 0, -r, [(r * .7, r * 1.714), (r * .42, r * 1.907), (r * .2, r * 1.98), (r * .16, r * 2.06), (0, r * 2.07)], WHITE, n=n, axis="z", soft=60)
    m.torus(0, -r * .1, r * 1.13, r * .2, r * .055, IRON, n=10, k=5, axis="z")
    for i in range(8):
        a = 2 * PI * (i + .5) / 8
        m.ball(r * 1.04 * cos(a), r * 1.04 * sin(a), 0, r * .06, WHITE, sub=1)


def tug_harpoon(m, L, s=1.):
    """Along Z, the tip at L"""
    m.cyl(0, 0, 0, .0085 * s, L - .075 * s, DECK, n=8, axis="z")
    m.lathe(0, 0, L - .11 * s, [(.0088 * s, 0), (.0125 * s, .004 * s), (.0125 * s, .03 * s), (.0075 * s, .04 * s)], BRASS, n=9, axis="z")
    m.cyl(0, 0, L - .075 * s, .0065 * s, .04 * s, IRON, n=7, axis="z")
    head = [(L, 0), (L - .03 * s, .011 * s), (L - .062 * s, .03 * s), (L - .055 * s, .012 * s), (L - .048 * s, .006 * s)]
    m.prism(head + [(z, -y) for z, y in head[:0:-1]], .0075 * s, IRON, axis="x", bev=.0018 * s)
    m.torus(0, 0, .008, .013 * s, .0034 * s, BRASS, n=9, k=5, axis="x")


@fused("harpoon+kegler", muzzle=[0, .035, .47], line="#ffdca0", L=dict(p=[0, -.13, .2], n=[-.98, .06, -.1], d=[-.12, .05, 1]), mag=[.03, .1, .36], off=[.14, .06, .32], act=[.12, .11, -.115], back=[.12, .05, -.13], load=[-.08, -.36, .36, .4, .16, 0],
       junk=[[.07, .07, .17], [-.07, .07, .17], [0, -.075, .1], [.0, .16, .02]],
       flash=dict(kind="spit", col="#dff4ff", size=.6), fx=[dict(kind="smoke", at=[0, .265, -.065], when="fire", col="#cfd6da", n=8), dict(kind="smoke", at=[0, .265, -.065], when="always", col="#aab2b8", n=1), dict(kind="drip", at=[0, -.09, .38], when="fire", col="#a8dcff", n=5), dict(kind="glow", at=[0, .1, .12], when="always", col="#ffc45a", n=1)])
def tugboat(g):
    b = g.body
    b.stack.append(Matrix.Translation((0, 0, .05)))   # the boat rides a little ahead of the hands

    def part(name, at, move):
        return g.part(name, (at[0], at[1], at[2] + .05), move)
    wd = keys((0, .036), (.05, .066), (.2, .1), (.6, .108), (.86, .102), (1, .088))
    lo = keys((0, .0), (.14, -.046), (.32, -.064), (.8, -.064), (1, -.052))
    hi = keys((0, .058), (.35, .043), (.6, .052), (1, .125))
    side = [(1, 0), (1.015, .26), (1.0, .55), (.985, .63), (.9, .86), (.58, .98), (0, 1)]
    ring_ = side + [(-x, y) for x, y in side[-2::-1]]
    skins = [TAR, TAR, WHITE, LEAD, LEAD, LEAD, LEAD, LEAD, LEAD, WHITE, TAR, TAR]
    Z0, ZL = -.205, .5
    vs, by, N = [], {}, 16
    for i in range(N + 1):
        t = i / N
        z, w, a, d = Z0 + ZL * t, wd(t), hi(t), hi(t) - lo(t)
        vs += [(x * w, a - y * d, z) for x, y in ring_] + [(-w * .9, a, z), (-w * .88, a - .021, z), (w * .88, a - .021, z), (w * .9, a, z)]
    k = len(ring_) + 4
    for i in range(N):
        for j, mat in enumerate(skins + [TAR, WHITE, DECK, WHITE, TAR]):
            q = (j + 1) % k
            by.setdefault(id(mat), (mat, []))[1].append((i * k + j, i * k + q, i * k + k + q, i * k + k + j))
    by[id(TAR)][1].extend([tuple(range(k))[::-1], tuple(range(N * k, N * k + k))])
    for mat, fs in by.values():
        used = sorted({v for f in fs for v in f})
        ix = {v: n for n, v in enumerate(used)}
        b.faces([vs[v] for v in used], [tuple(ix[v] for v in f[::-1]) for f in fs], mat, soft=42)
    # a rubbing strake of rope all along the edge
    edge = [(wd(t) * 1.015, hi(t) - .004, Z0 + ZL * t) for t in [i / 14 for i in range(15)]]
    b.tube([(x, y, z) for x, y, z in edge[::-1]] + [(0, edge[0][1], Z0 - .008)] + [(-x, y, z) for x, y, z in edge], .0078, ROPE, n=6)
    # the bow: a rope collar with the buoy in it, and a rope beard
    BZ, BY = .3, .035
    b.lathe(0, BY, BZ - .028, [(.1, .03), (.082, .024), (.075, .006), (.0, 0)], INK, n=22, axis="z")
    hawser(b, (0, BY, BZ + .006), .0965, .0245, ROPE)
    for i in range(9):
        a = math.radians(-90 + (i - 4) * 17)
        x, y = .108 * cos(a), BY + .108 * sin(a)
        L = .078 - .0085 * abs(i - 4) + (.008 if i % 2 else 0)
        loft(b, [(x * .96, y + .008, BZ + .012, .012, .009), (x * 1.0, y - L * .35, BZ + .022, .0145, .0115), (x * .93, y - L * .75, BZ + .02, .0095, .008), (x * .84, y - L, BZ + .008, .0025, .002)], ROPE, n=6, p=2, step=1 if i % 2 else 2)
    # tires over the side, on short ropes
    def fenders(s):
        for z in (-.075, .045, .16):
            t = (z - Z0) / ZL
            x = wd(t) * 1.015
            with b.at(s * (x + .008), hi(t) - .047, z, rz=-s * PI / 2):
                b.lathe(0, 0, 0, [(.017, -.007), (.03, -.008), (.034, .001), (.029, .01), (.018, .009), (.017, -.007)], TYRE, n=13, soft=60)
            b.tube([(s * (x + .0), hi(t) - .002, z), (s * (x + .013), hi(t) - .012, z), (s * (x + .019), hi(t) - .029, z)], .0032, ROPE, n=4)
    mirror(fenders)
    # wheelhouse: round in front, windows lit all round, a white roof with an eyebrow
    HZ = .035
    plan = [(.052, -.052), (.052, .012), (.046, .034), (.032, .05), (.0, .056), (-.032, .05), (-.046, .034), (-.052, .012), (-.052, -.052)]
    b.prism([(x, HZ + z) for x, z in plan][::-1], .102, BUFF, y=.034, axis="y", bev=.003)
    b.prism([(x * 1.035, HZ + z * 1.03) for x, z in plan][::-1], .012, DECK, y=.03, axis="y", bev=.002)
    roof = [(x * 1.2, HZ - .001 + z * 1.2) for x, z in plan][::-1]
    b.prism(roof, .0095, WHITE, y=.134, axis="y", bev=.003)
    b.prism([(x * .8, HZ + (z - HZ) * .8) for x, z in roof], .006, LEAD, y=.143, axis="y", bev=.003)

    def window(p, q, y0, y1):
        a, c = Vector((p[0], 0, p[1] + HZ)), Vector((q[0], 0, q[1] + HZ))
        d = (c - a).normalized()
        o = Vector((-d.z, 0, d.x))
        o = o if o.dot((a + c) / 2 - Vector((0, 0, HZ))) > 0 else -o
        L = (c - a).length
        def quad(i, u, mat):
            v = [a + d * i + Y * (y0 + i - .0) + o * u, c - d * i + Y * (y0 + i) + o * u, c - d * i + Y * (y1 - i) + o * u, a + d * i + Y * (y1 - i) + o * u]
            v += [w - o * (u + .001) for w in v]
            solid(b, [tuple(w) for w in v], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, 20)
        del L
        quad(.0, .0022, MAHOG)
        quad(.0042, .0034, PANE)
    e = lambda a, c, k: (a[0] + (c[0] - a[0]) * k, a[1] + (c[1] - a[1]) * k)
    for s in (1, -1):
        f = [(s * x, z) for x, z in plan[:5]]
        window(e(f[1], f[2], .08), e(f[1], f[2], .95), .083, .126)
        window(e(f[2], f[3], .06), e(f[2], f[3], .94), .083, .126)
        window(e(f[3], f[4], .06), e(f[3], f[4], .9), .083, .126)
        window((s * .052, .006), (s * .052, -.02), .083, .126)
        window((s * .052, -.026), (s * .052, -.047), .045, .126)
    # side lights, red to port and green to starboard, and a bell under the eyebrow
    for s, c in ((1, "ff5a3c"), (-1, "4dff9a")):
        b.lathe(s * .0605, .149, HZ + .012, [(.0085, -.002), (.0085, .003), (.0065, .004)], BRASS, n=8)
        b.lathe(s * .0605, .152, HZ + .012, [(.0068, 0), (.0068, .008), (.003, .013), (0, .0135)], Mat(c, .2, glow=.7, wear=0, dirt=0), n=8)
    # engine casing behind, a lifebelt on each side of it
    b.box(0, .03, -.09, .084, .046, .13, BUFF, bev=.008)
    b.box(0, .074, -.09, .092, .006, .138, WHITE, bev=.002)
    for s in (1, -1):
        for i in range(4):
            a = [2 * PI * (i + j / 3) / 4 + .4 for j in range(4)]
            b.tube([(s * .0475, .0535 + .0175 * sin(q), -.07 + .0175 * cos(q)) for q in a], .0062, WHITE if i % 2 else LEAD, n=5)
        b.cyl(s * .042, .053, -.13, .009, s * .004, BRASS, n=10, axis="x")
    # the funnel: raked, a white band with a black top; it hops when she fires
    f = part("funnel", (0, .078, -.092), dict(kind="slide", by=[0, .014, -.003], back=.35, also=dict(kind="swing", axis="-x", angle=.1, time=.4)))
    with f.at(rx=-.11):
        f.lathe(0, 0, 0, [(.044, -.004), (.044, .004), (.036, .01), (.035, .09)], LEAD, n=18, soft=50)
        f.lathe(0, 0, 0, [(.035, .09), (.0368, .0905), (.0364, .118), (.0346, .1185)], WHITE, n=18, soft=40)
        f.lathe(0, 0, 0, [(.0346, .1185), (.0344, .155), (.0395, .16), (.0395, .169), (.033, .171), (.028, .166), (.027, .12), (0, .118)], TAR, n=18, soft=40)
        f.torus(0, .045, 0, .0362, .0026, BRASS, n=18, k=4)
        f.tube([(0, .0, .046), (0, .1, .043), (0, .135, .044)], .0042, BRASS, n=6)
        f.lathe(0, .133, .044, [(.006, 0), (.0085, .004), (.0085, .017), (.004, .021), (.004, .026), (0, .027)], BRASS, n=9)
    # the harpoon on its swivel looks out over the nose; its line runs back to the winch
    HY = .176
    b.lathe(0, .08, .152, [(.02, -.03), (.02, .0), (.0125, .008), (.0105, .062), (.015, .068), (.015, .074), (.0, .076)], BRASS, n=12)
    for s in (1, -1):
        plate(b, [(.137, .148), (.167, .148), (.162, HY + .008), (.142, HY + .008)], .005, BRASS_D, x=s * .0165, bev=.0015)
    b.box(0, .146, .152, .038, .006, .03, BRASS_D, bev=.0015)
    b.cyl(-.022, HY, .152, .0055, .044, IRON, n=8, axis="x")
    h = part("harpoon", (0, HY, .085), dict(kind="slide", by=[0, 0, .065], back=.5))
    tug_harpoon(h, .335, 1.25)
    for i in range(4):
        h.torus(0, 0, .035 + i * .0072, .0122, .0042, ROPE, n=8, k=4, axis="z")
    b.tube(curve([(.004, HY - .012, .092), (.034, .162, .06), (.071, .128, .02), (.074, .095, -.06), (.058, .08, -.14), (.03, .098, -.171)], 4), .0052, ROPE, n=6)
    # towing winch on the stern
    w = part("winch", (0, .078, -.176), dict(kind="spin", axis="-x", idle=0, fire=2))
    pr = [(.012, -.036)]
    for i in range(5):
        pr += [(.0195, -.034 + i * .0145), (.0245, -.0268 + i * .0145)]
    w.lathe(0, 0, 0, pr + [(.0195, .0375), (.012, .038)], ROPE, n=13, axis="x", soft=70)
    for s in (1, -1):
        w.lathe(s * .04 - .003, 0, 0, [(0, 0), (.031, 0), (.033, .003), (.031, .006), (0, .006)], IRON, n=16, axis="x")
        plate(b, [(-.2, .035), (-.152, .035), (-.168, .083), (-.176, .088), (-.184, .083)], .007, TAR, x=s * .0505, bev=.0015)
    w.rod((-.06, 0, 0), (.108, 0, 0), .0052, BRASS, 7)
    w.beam((.105, 0, 0), (.105, .032, .01), .011, .007, BRASS, bev=.0015)
    w.lathe(.108, .032, .01, [(.006, 0), (.01, .005), (.011, .015), (.0085, .023), (0, .025)], MAHOG, n=9, axis="x")
    # the screw under the counter
    v = part("screw", (0, -.034, -.178), dict(kind="spin", axis="z", idle=.25, fire=5))
    v.lathe(0, 0, -.022, [(0, 0), (.007, .004), (.011, .014), (.011, .03), (.007, .036)], BRASS, n=10, axis="z")
    for i in range(4):
        with v.at(rz=i * PI / 2):
            strap(v, [(0, .006, .0), (0, .02, .002), (0, .034, .001), (0, .043, -.002)], keys((0, .012), (.5, .03), (1, .012)), .0035, BRASS, side=(1, 0, .75), k=6)
    b.rod((0, -.034, -.19), (0, -.034, -.1), .0065, IRON, 8)
    # the nose
    q = part("ball", (0, BY, BZ + .022), dict(kind="slide", by=[0, 0, .2], back=.5, also=dict(kind="drop", by=[.05, .02, .16])))
    buoy(q, .074, 18)
    b.stack.pop()
    # right hand: tarred cord wound on a brass-shod grip; left hand: a spoke of the ship's wheel
    pistol(b, WHITE, BRASS, w=.0165, d=.0245, top=-.05, low=-.162, rake=.024, n=10, p=2.3)
    for i in range(7):
        t = .1 + i * .13
        k = 1 + .12 * sin(PI * min(1, t * 1.15)) - .06 * t
        y, z = -.05 - .112 * t, .006 - .024 * t
        loft(b, [(0, y + .0065, z, .0165 * k, .0245 * k), (0, y, z, .0188 * k, .0268 * k), (0, y - .0065, z, .0165 * k, .0245 * k)], ROPE if i % 4 != 3 else LEAD, n=10, p=2.3, step=1)
    b.box(0, -.068, .11, .034, .018, .25, BRASS_D, bev=.005)
    b.lathe(0, -.182, .2, [(0, 0), (.009, .001), (.0135, .008), (.012, .017), (.0195, .035), (.021, .055), (.0165, .08), (.012, .09), (.0165, .096), (.0165, .104), (.0125, .11), (.0125, .13)], MAHOG, n=12, soft=60)
    trigger(b, z=.045, y=-.058, mat=BRASS, guard=BRASS, z1=.115, low=-.115)
    buoy(g.loose("x_ball"), .3, 18)
    x = g.loose("x_harpoon")
    with x.at(0, 0, -.4):
        tug_harpoon(x, .92, 2.9)
        for i in range(4):
            x.torus(0, 0, .12 + i * .024, .03, .013, ROPE, n=8, k=4, axis="z")


# ================================================================ Log Flume: a wooden chute from a water tower, one long drop, and a splash
LARCH = M("dda055", .55, 0, vary=.16, scale=14, streak=.25, edge="ffdc9c")
LARCH_D = M("b0713a", .6, 0, vary=.16, scale=14, streak=.2, edge="e8b070")
TREE = M("7a5640", .85, 0, vary=.3, scale=34, edge="b08a66")
RINGS = M("f3d29a", .6, 0, vary=.06, edge="fff0cc")
MOSS = M("6fa83a", .9, 0, vary=.25, scale=50, edge="c2e67a")
PINE = M("23694a", .32, .05, vary=.06, edge="8fd4a8")
WATER = Mat("2ea3e0", .12, 0, wear=0, dirt=0, rust=0, vary=.14, scale=18, glow=.08)
FOAM = Mat("f4fcff", .4, 0, wear=0, dirt=0, rust=0, vary=.03, glow=.1)
CANVAS = M("d63a2c", .75, 0, vary=.08, scale=40, edge="ff9a84")


def cutlog(m, z0, z1, r, n=14):
    """A trunk along Z with its bark on and both ends sawn: the year rings show"""
    pr = [(r * .9, z0)] + [(r * (1 + .05 * sin(i * 2.3)), z0 + (z1 - z0) * (.03 + .94 * i / 6)) for i in range(7)] + [(r * .9, z1)]
    m.lathe(0, 0, 0, pr, TREE, n=n, axis="z", soft=60)
    for z, s in ((z0, -1), (z1, 1)):
        ends = [(r * .9, RINGS), (r * .7, LARCH_D), (r * .62, RINGS), (r * .42, LARCH_D), (r * .34, RINGS), (r * .14, LARCH_D)]
        for i, (q, mat) in enumerate(ends):
            q2 = ends[i + 1][0] if i < len(ends) - 1 else 0
            m.lathe(0, 0, z, [(q, s * .0002), (q2, s * .0002)][::1 if s > 0 else -1] if q2 else [(q, s * .0002), (0, s * .0006)][::1 if s > 0 else -1], mat, n=n, axis="z")


def logball(m, r, n=16):
    """A ball turned from a trunk: bark round its middle, year rings on both cheeks"""
    at = lambda a: (r * sin(a), -r * cos(a))
    cuts = [0, .22, .4, .62, .8, 1.02, 1.16]
    mats = [LARCH_D, RINGS, LARCH_D, RINGS, LARCH_D, RINGS]
    for s in (1, -1):
        for i, mat in enumerate(mats):
            a, c = cuts[i], cuts[i + 1]
            pr = [at(a + (c - a) * j / 1) for j in range(2)]
            m.lathe(0, 0, 0, pr if s > 0 else [(q, -h) for q, h in pr[::-1]], mat, n=n, axis="x", soft=80)
    c = cuts[-1]
    pr = [at(c), (r * 1.0, -r * cos(c) * .98)] + [(r * (1.07 + (.025 if j % 2 else -.02)), r * (-.3 + .15 * j)) for j in range(5)] + [(r * 1.0, r * cos(c) * .98), (at(c)[0], -at(c)[1])]
    m.lathe(0, 0, 0, pr, TREE, n=n, axis="x", soft=50)
    m.ball(0, r * .92, r * .42, r * .3, MOSS, sub=1, s=(1.1, .5, 1.1), bump=.3)


WAY = [(-.034, .172, -.03), (-.018, .1695, .02), (.026, .1655, .075), (.024, .1615, .125), (.004, .157, .168), (0, .146, .205), (0, .109, .247), (0, .06, .288), (0, .032, .33), (0, .0265, .375), (0, .028, .425)]


@fused("hose+kegler", muzzle=[0, .04, .46], line="#8fd8ff", L=dict(p=[0, -.135, .2], n=[-.98, .06, -.1], d=[-.12, .05, 1]), mag=[.03, .23, .15], off=[.14, .14, .12], act=[.12, .0, -.06], turn=.04, load=[-.09, -.42, .34, .4, .14, 0],
       junk=[[.045, -.04, .1], [-.045, -.04, .1], [0, -.085, .1], [-.05, .1, .1]],
       flash=dict(kind="fan", col="#bfeaff", size=.7), fx=[dict(kind="drip", at=[0, .02, .43], when="always", col="#8fd8ff", n=3), dict(kind="drip", at=[0, .08, .42], when="fire", col="#d8f4ff", n=10), dict(kind="steam", at=[0, .07, .4], when="fire", col="#eafaff", n=4)])
def log_flume(g):
    b = g.body
    P = curve(WAY, 3)
    # the trunk everything stands on, moss along its back
    with b.at(0, -.043, 0):
        cutlog(b, -.135, .275, .036, 14)
    for x, z, r in ((.014, -.075, .021), (-.018, .04, .019), (.02, .115, .02), (-.01, .215, .022), (-.026, .16, .014)):
        b.ball(x, -.013 - abs(x) * .35, z, r, MOSS, sub=1, s=(1, .42, 1.35), bump=.35, bs=2.5)
    # the chute: larch boards, a rail on each edge, water with foam along the sides
    R = .046
    u = [(-R, .012), (-R * 1.0, -.012), (-R * .72, -.036), (R * .72, -.036), (R, -.012), (R, .012)]
    out = [(x * 1.13, y - (.004 if abs(y) > .02 else 0)) for x, y in u]
    sweep(b, P, out + u[::-1], LARCH, soft=30)
    V = [Vector(p) for p in P]
    tan = [(V[min(len(V) - 1, i + 1)] - V[max(0, i - 1)]).normalized() for i in range(len(V))]
    lat = [Y.cross(t).normalized() for t in tan]
    nor = [t.cross(a) for t, a in zip(tan, lat)]
    for s in (1, -1):
        strap(b, [v + a * s * R * 1.07 + c * .0125 for v, a, c in zip(V, lat, nor)], .0125, .0065, LARCH_D, side=X, k=4, sq=.55)
    sweep(b, P, [(-R * .93, -.02), (R * .93, -.02), (R * .93, -.0135), (R * .5, -.0165), (0, -.0145), (-R * .5, -.0165), (-R * .93, -.0135)], WATER, soft=70)
    for x, w, i0, i1 in ((.82, .0075, 1, 30), (-.82, .0075, 1, 30), (.32, .006, 16, 28), (-.3, .006, 17, 28)):
        q = range(i0, i1)
        strap(b, [V[i] + lat[i] * R * (x + .05 * sin(i * 1.9)) + nor[i] * -.0138 for i in q], lambda t, w=w: w * (.55 + .45 * sin(t * 22)), .003, FOAM, side=X, k=4, sq=.5)
    # trestles, each with its cap and its cross
    for i in (4, 10, 15, 19):
        v, a = V[i], lat[i]
        y = v.y - .046 - (.012 if i > 16 else 0)
        for s in (1, -1):
            b.beam((s * .026, -.03, v.z - .0), (v.x + s * .04, y, v.z), .0095, .0095, LARCH_D, bev=0)
            f = .28
            b.beam((s * (.026 + .014 * f) + v.x * f, -.03 + (y + .03) * f, v.z + s * .003), (v.x * .86 - s * .037, -.03 + (y + .03) * .86, v.z + s * .003), .0065, .005, LARCH, bev=0)
        b.beam((v.x - .056, y + .003, v.z), (v.x + .056, y + .003, v.z), .011, .013, LARCH_D, bev=0)
    # what holds the end of the chute: a forged bracket from the trunk
    b.tube(curve([(0, -.05, .262), (0, -.045, .305), (0, -.02, .345), (0, -.013, .4)], 4), .0085, BRASS_D, n=7)
    # the water tower: a cask on the back of the trunk
    TX, TZ = -.03, -.082
    b.lathe(TX, .0, TZ, [(.0, .098), (.052, .098), (.0545, .1), (.0585, .15), (.057, .2), (.054, .206), (.048, .204)], LARCH, n=18, soft=40)
    b.lathe(TX, 0, TZ, [(.049, .2035), (0, .2035)], WATER, n=12)
    for y, r in ((.112, .0572), (.152, .0598), (.192, .0588)):
        b.lathe(TX, y, TZ, [(r - .002, -.0042), (r + .0012, -.0038), (r + .0012, .0038), (r - .002, .0042)], BRASS, n=18, soft=30)
    for i in range(9):
        a = 2 * PI * i / 9
        b.beam((TX + .0585 * cos(a), .1, TZ + .0585 * sin(a)), (TX + .0605 * cos(a), .15, TZ + .0605 * sin(a)), .0022, .0022, LARCH_D, bev=0)
    for x, z in ((.034, .034), (-.034, .034), (.034, -.034), (-.034, -.034)):
        b.beam((x * .7, -.03, TZ + z * .9), (TX + x * 1.1, .1, TZ + z * 1.1), .0105, .0105, LARCH_D, bev=0)
    b.box(TX, .09, TZ, .1, .009, .1, LARCH_D, bev=.002)
    for s in (1, -1):
        b.beam((-s * .02, .0, TZ - .034), (TX + s * .034, .082, TZ - .036), .006, .005, LARCH, bev=0)
    r = g.part("roof", (TX, .206, TZ - .056), dict(kind="open", axis="-x", angle=.8, when="reload"))
    r.lathe(0, 0, .056, [(0, .0), (.068, -.002), (.07, .002), (.05, .022), (.054, .0215), (.034, .042), (.038, .0415), (.012, .066), (0, .068)], PINE, n=14, soft=25)
    r.lathe(0, .064, .056, [(.012, 0), (.012, .004), (.006, .008), (.0095, .015), (.006, .022), (0, .023)], BRASS, n=9)
    # the sluice: a board in a frame, up when she fires
    s0 = V[1]
    for s in (1, -1):
        b.beam(s0 + lat[1] * s * .053 + Y * -.03, s0 + lat[1] * s * .053 + Y * .056, .009, .009, LARCH_D, bev=0)
    b.beam(s0 + lat[1] * .06 + Y * .056, s0 - lat[1] * .06 + Y * .056, .011, .011, LARCH_D, bev=0)
    k = g.part("sluice", tuple(s0), dict(kind="slide", by=[0, .034, 0], back=.7))
    k.beam(lat[1] * .045, lat[1] * -.045, .034, .0055, PINE, bev=0)
    k.rod((0, .01, 0), (0, .083, 0), .0036, BRASS, 6)
    k.torus(0, .088, 0, .009, .0028, BRASS, n=9, k=4, axis="z")
    # red canvas hose from the coupling up into the bottom of the cask
    HP = curve([(.03, -.043, -.062), (.066, -.043, -.064), (.094, -.02, -.078), (.093, .035, -.108), (.055, .075, -.125), (.0, .086, -.108), (TX, .1, TZ)], 5)
    b.tube(HP, .0155, CANVAS, n=7)
    for i in (9, 14, 19):
        with aim(b, HP[i], HP[i + 1]):
            b.cyl(0, 0, 0, .0172, .006, WHITE, n=8)
    with b.at(.03, -.043, -.062, rz=-PI / 2):
        b.lathe(0, 0, 0, [(.022, .0), (.022, .01), (.0175, .013), (.0175, .021), (.0215, .023), (.0215, .034), (.0165, .036)], BRASS, n=12)
    v = g.part("valve", (.0615, -.012, -.062), dict(kind="spin", axis="y", idle=0, fire=1.2))
    v.cyl(0, -.016, 0, .0048, .036, BRASS, n=7)
    v.torus(0, .02, 0, .021, .0042, PINE, n=14, k=5)
    for i in range(2):
        v.rod((.02 * cos(i * PI / 2), .02, .02 * sin(i * PI / 2)), (-.02 * cos(i * PI / 2), .02, -.02 * sin(i * PI / 2)), .0028, PINE, 4)
    # the boat: a hollowed log with the ball aboard, nose over the edge
    q = g.part("log", (0, .16, .172), dict(kind="slide", by=[0, -.112, .185], back=.6))
    with q.at(rx=.2):
        for z, r1, r2 in ((-.052, .0385, .0385),):
            q.lathe(0, .006, 0, [(.0, -.06), (.033, -.06), (.0395, -.052), (.0405, -.02), (.0395, .02), (.0405, .045), (.036, .058), (.0, .058)], TREE, n=14, axis="z", soft=45)
        for s in (-1, 1):
            q.lathe(0, .006, s * .0602 - (.002 if s > 0 else 0), [(.032, 0), (0, s * .0006)][::s], RINGS, n=14, axis="z")
            q.torus(0, .006, s * .0602 - (.0015 if s > 0 else 0), .018, .0018, LARCH_D, n=12, k=4, axis="z")
        q.lathe(0, .042, -.002, [(.05, -.006), (.054, -.001), (.051, .004), (.047, .002)], RINGS, n=16)
        q.ball(-.024, .037, -.046, .014, MOSS, sub=1, s=(1.2, .6, 1), bump=.3)
    e = g.part("ball", (0, .216, .172), dict(kind="slide", by=[0, -.112, .185], back=.6, also=dict(kind="drop", by=[.1, .08, 0])))
    with e.at(ry=.5):
        logball(e, .05, 14)
    # the splash: two wings of water thrown up at the foot of the drop
    w = g.part("splash", (0, .012, .345), dict(kind="beat", size=.1))
    def sheet(s, reach, tall, z0, z1, lean, waves, n, crest):
        """One wing of water: it climbs, opens outward and breaks along a ragged edge"""
        k, top, front, back = 5, [], [], []
        for i in range(n + 1):
            t = i / n
            h = sin(PI * (.1 + .82 * t)) ** .7 * (1 + .17 * cos(2 * PI * waves * t))
            for j in range(k + 1):
                v = j / k
                x = .038 + reach * h * (.35 * v + .65 * v ** 2.1)
                y = -.012 + tall * h * (v - .16 * v ** 4) + .006 * sin(t * 17) * v
                z = z0 + (z1 - z0) * t + lean * v * v
                w = .0055 * (1 - v) + .0012
                front.append((s * (x - w), y + w * .5, z))
                back.append((s * (x + w), y - w * .5, z))
                if j == k:
                    top.append(((s * x, y, z), h))
        vs, m, o, fs = front + back, k + 1, len(front), []
        for i in range(n):
            for j in range(k):
                fs += [(i * m + j, i * m + j + 1, i * m + m + j + 1, i * m + m + j), (o + i * m + j, o + i * m + m + j, o + i * m + m + j + 1, o + i * m + j + 1)]
            fs += [(i * m + k, o + i * m + k, o + i * m + m + k, i * m + m + k), (i * m, i * m + m, o + i * m + m, o + i * m)]
        fs += [tuple(range(m)) + tuple(range(o + k, o - 1, -1)), tuple(range(n * m, n * m + m)) + tuple(range(o + n * m + k, o + n * m - 1, -1))]
        solid(w_, vs, fs, WATER, 75)
        for i, (p, h) in enumerate(top):   # foam along the edge, thick where it stands highest
            r = crest * (.55 + .55 * max(0, h - .75) * 3) * (1 + .2 * sin(i * 2.7))
            w_.ball(p[0], p[1], p[2], r, FOAM, sub=1, s=(1, .9, 1.15))
        for i in (3, 6, 9):   # and drops that got away
            p, h = top[i]
            w_.ball(p[0] + s * .012, p[1] + .016, p[2] + .006, crest * .42, FOAM, sub=1)
    w_ = w
    for s in (1, -1):
        sheet(s, .1, .132, -.06, .066, .036, 2.5, 12, .0135)
        w.ball(s * .044, -.002, .03, .021, WATER, sub=1, s=(.7, .7, 2.6))
        for j in range(5):
            w.ball(s * (.05 + .005 * sin(j * 2.2)), .006 + .004 * cos(j * 3), -.03 + j * .029, .0135 - .001 * j, FOAM, sub=1, s=(1, .75, 1.1))
    # right hand: green lacquer, brass-shod; left hand: a pine cone
    pistol(b, PINE, BRASS, w=.0175, d=.025, top=-.06, low=-.165, rake=.024, n=12, p=2.5)
    for y in (-.092, -.142):
        t = (y + .06) / -.105
        k = 1.02 + .12 * sin(PI * min(1, t * 1.15)) - .06 * t
        loft(b, [(0, y + .0014, .006 - .024 * t, .0178 * k, .0254 * k), (0, y - .0014, .006 - .024 * t, .0178 * k, .0254 * k)], BRASS, n=12, p=2.5, step=1)
    b.lathe(0, -.092, .2, [(.0125, -.004), (.0195, 0), (.0195, .014), (.014, .02)], BRASS, n=12)
    for i in range(8):
        y = -.1 - i * .0108
        c = .0135 + .011 * sin(PI * (i + 1.2) / 9.2)
        vs = []
        for j in range(16):
            a = 2 * PI * (j + (i % 2)) / 16
            c2 = c * (1.0 if j % 2 else .72)
            vs.append((c2 * sin(a), y - (.0085 if j % 2 else .001), .2 + c2 * cos(a)))
        vs += [(0, y + .008, .2), (0, y - .009, .2)]
        solid(b, vs, [(j, (j + 1) % 16, 16) for j in range(16)] + [((j + 1) % 16, j, 17) for j in range(16)], TREE if i % 2 else LARCH_D, 20)
    trigger(b, z=.046, y=-.07, mat=BRASS, guard=BRASS, z1=.115, low=-.128)
    logball(g.loose("x_ball"), .3, 18)
