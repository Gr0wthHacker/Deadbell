"""Fused guns: a door that is still being painted, a bag of licorice, swallows on two wires, a bird made of fire, an owl that is a bow."""
import random

from fuse_lib import *

# ================================================================ shared: tin birds
def skin(m, st, n, mat, soft=70, turn=0.):
    """A closed body through cross sections (z, y, half width, half height). mat(k, a): the paint of the strip after station k at angle a, 0 is up, PI is below"""
    rows = []
    for z, y, w, h in st:
        rows.append([(w * sin(2 * PI * i / n + turn), y + h * cos(2 * PI * i / n + turn), z) for i in range(n)] if w > 1e-5 else [(0, y, z)])
    panels(m, rows, mat, soft, turn)


def panels(m, rows, mat, soft=70, turn=0., ang=True):
    """Skin between rows of points that go round clockwise, seen from the front. mat(k, a) paints it, a is the angle from the top, or with ang=False the number of the strip"""
    n = max(len(r) for r in rows)
    by = {}
    for k in range(len(rows) - 1):
        A, B = rows[k], rows[k + 1]
        for i in range(n):
            j = (i + 1) % n
            a = abs((2 * PI * (i + .5) / n + turn + PI) % (2 * PI) - PI) if ang else i
            if len(A) == 1 and len(B) == 1:
                continue
            f = (A[0], B[i], B[j]) if len(A) == 1 else (A[i], B[0], A[j]) if len(B) == 1 else (A[i], B[i], B[j], A[j])
            by.setdefault(id(mat(k, a)), (mat(k, a), []))[1].append(f)
    for mt, fs in by.values():
        idx, vs, out = {}, [], []
        for f in fs:
            r = []
            for p in f:
                q = tuple(round(v, 6) for v in p)
                if q not in idx:
                    idx[q] = len(vs)
                    vs.append(q)
                r.append(idx[q])
            out.append(tuple(r))
        m.faces(vs, out, mt, soft=soft)


def feather(m, root, tip, w, mat, up=Y, th=.003, bow=0., shape=((0, .3), (.25, .85), (.6, 1), (.86, .72)), skew=0., soft=40):
    """A tin feather from root to tip, w wide, with a ridge down its middle. bow: how far it arches up. skew: the tip drawn to one side"""
    a, t = Vector(root), Vector(tip)
    d = t - a
    side = d.cross(Vector(up)).normalized()
    u = side.cross(d).normalized()
    vs, fs = [], []
    for q, k in shape:
        c = a + d * q + u * bow * 4 * q * (1 - q) + side * skew * w * q * q
        vs += [c + side * w / 2 * k, c + u * th, c - side * w / 2 * k, c - u * th * .6]
    n = len(shape)
    vs.append(t + side * skew * w)
    e = len(vs) - 1
    for i in range(n - 1):
        for j in range(4):
            r = (j + 1) % 4
            fs.append((i * 4 + j, i * 4 + r, i * 4 + 4 + r, i * 4 + 4 + j))
    for j in range(4):
        fs.append(((n - 1) * 4 + j, (n - 1) * 4 + (j + 1) % 4, e))
    fs.append((3, 2, 1, 0))
    solid(m, [tuple(v) for v in vs], fs, mat, soft)


def windkey(m, x, y, z, s, mat, ry=0.):
    """The key in a tin toy's back"""
    with m.at(x, y, z, ry=ry, s=s):
        m.cyl(0, -.01, 0, .0045, .034, mat, n=8)
        for k in (-1, 1):
            m.torus(0, .034, k * .0125, .0115, .0036, mat, n=9, k=4, axis="x")
        m.ball(0, .032, 0, .006, mat, sub=1)


# ================================================================ Wet Paint: a door between the legs of a ladder, half done
FRESH = Mat("ff6420", .1, .04, glow=.03, wear=0, dirt=0, rust=0, vary=.03, edge="ffb08a")
OLDP = M("8fa695", .72, 0, wear=.75, vary=.16, scale=9, edge="d3c5a3")
OLDD = M("758b7c", .78, 0, wear=.6, vary=.16, scale=9, edge="c3b592")
BEECH = M("e3bd84", .55, 0, vary=.12, scale=8, streak=.25, edge="fff0cc")
BEECHD = M("b98a52", .55, 0, vary=.12, scale=8, streak=.25, edge="e8c591")
TINM = M("c4ccd0", .3, .5, edge="ffffff")
TINL = M("f3ead2", .4, 0, edge="ffffff", vary=.03)
BRIST = M("3a2c26", .8, 0, vary=.25, scale=14, edge="7a604c")
HANDLE = M("1f8a8f", .22, 0, edge="8fe0dc")
KNOB = M("e2b050", .28, .5, edge="fff0b8")
CARD = M("fbf4de", .7, 0, edge="ffffff", vary=.03)
PRINT = M("2a2d38", .7, 0)
TWINE = M("cdb583", .9, 0, vary=.1)

WA, WX, WZ = -.38, .13, .185


def wall(x, y, z):
    """A place on the leaning door: across from its middle, up, ahead of it"""
    c, s = cos(WA), sin(WA)
    return (WX + x, y * c - z * s, WZ + y * s + z * c)


def wdir(v):
    return [round(q, 4) for q in Matrix.Rotation(WA, 3, "X") @ Vector(v)]


LET = {"W": [(0, 1, .22, 0), (.22, 0, .5, .8), (.5, .8, .78, 0), (.78, 0, 1, 1)], "E": [(.1, 0, .1, 1), (.1, 1, .9, 1), (.1, .5, .75, .5), (.1, 0, .9, 0)], "T": [(.5, 0, .5, 1), (0, 1, 1, 1)],
       "P": [(.1, 0, .1, 1), (.1, 1, .85, 1), (.85, 1, .85, .48), (.85, .48, .1, .48)], "A": [(0, 0, .5, 1), (.5, 1, 1, 0), (.2, .35, .8, .35)], "I": [(.5, 0, .5, 1)], "N": [(.1, 0, .1, 1), (.1, 1, .9, 0), (.9, 0, .9, 1)]}


def letters(m, word, x, y, z, h, mat, w=.62, gap=.24, pen=.17):
    """Painted capitals, x is their middle"""
    W, G, t = h * w, h * gap, h * pen
    X0 = x - (len(word) * W + (len(word) - 1) * G) / 2
    for i, c in enumerate(word):
        for a0, b0, a1, b1 in LET[c]:
            p, q = Vector((X0 + i * (W + G) + a0 * W, y + b0 * h)), Vector((X0 + i * (W + G) + a1 * W, y + b1 * h))
            d = (q - p).normalized()
            p, q = p - d * t * .4, q + d * t * .4
            o = Vector((-d.y, d.x)) * t / 2
            vs = [(*(p + o), z), (*(p - o), z), (*(q - o), z), (*(q + o), z)]
            m.faces(vs, [(0, 1, 2, 3)], mat)


@fused("tarpot+tramdoor", muzzle=list(wall(0, .05, .12)), junk=[list(wall(-.215, .08, .03)), list(wall(.215, .08, .03)), list(wall(-.27, -.24, .03)), list(wall(.0, -.34, .035))], line="#ff7a30",
       mag=[.46, .02, .14], off=[.45, -.12, .1], act=[.27, .12, .1],
       flash=dict(kind="spit", col="#ff6a26", size=.5), fx=[dict(kind="drip", at=list(wall(-.06, -.17, .04)), when="always", col="#f4581c", n=2), dict(kind="drip", at=list(wall(.05, .3, .06)), when="fire", col="#f4581c", n=8)])
def wet_paint(g):
    b = g.body
    S = dict(x=WX, y=0, z=WZ, rx=WA)
    hw, y0, y1 = .172, -.425, .415
    with b.at(**S):
        # the ladder: two legs that lean together, a shelf on top
        for s in (-1, 1):
            b.beam((s * .358, -.505, -.012), (s * .178, .445, -.012), .042, .03, BEECH, bev=.004, roll=0)
            b.box(s * .3585, -.525, -.012, .056, .035, .042, PRINT, bev=.006, rz=s * -.19)
        for y in (-.36, -.2, -.04, .12, .28):
            x = .178 + (.445 - y) * .1895
            b.cyl(-x, y, -.012, .0135, 2 * x, BEECH, n=10, axis="x")
            for s in (-1, 1):
                boss(b, s * (x + .02), y, -.012, [(.012, -.002), (.012, .003), (.008, .006), (0, .006)], KNOB, s, n=10)
        b.box(0, .437, -.006, .44, .026, .075, BEECH, bev=.006)
        # the leaf: frame and sunk panels, the upper part already done
        cutl = -.06
        for a, z0, mt, md in ((y0, cutl, OLDP, OLDD), (cutl, y1, FRESH, FRESH)):
            b.box(0, a, .012, 2 * hw - .02, z0 - a, .014, md, bev=0)
            for s in (-1, 1):
                b.box(s * (hw - .026), a, .018, .052, z0 - a, .034, mt, bev=.004)
            b.box(0, a, .018, .042, z0 - a, .03, mt, bev=.003)
        for y, h, mt in ((y0, .075, OLDP), (-.125, .065, OLDP), (-.062, .035, FRESH), (y1 - .055, .055, FRESH), (.2, .036, FRESH)):
            b.box(0, y, .018, 2 * hw - .02, h, .0315, mt, bev=.003)
        # raised fields in the panels
        for s in (-1, 1):
            x = s * .0705
            b.box(x, -.335, .019, .066, .195, .018, OLDP, bev=.006)
            b.box(x, -.012, .019, .066, .197, .018, FRESH, bev=.006)
            b.box(x, .25, .019, .066, .097, .018, FRESH, bev=.006)
        # where the old coat has come off: bare boards
        for x, y, r in ((-.146, -.3, .016), (.02, -.4, .018), (.148, -.21, .013), (-.01, -.27, .009)):
            b.lathe(x, y, .0325 if abs(x) < .1 else .0345, [(0, 0), (r, 0), (r * 1.15, .0018), (r * 1.3, .0005)], BEECHD, n=7, axis="z")
        # the edge of the fresh coat and the runs coming down from it
        def runs(t):
            t.box(0, -.075, .031, 2 * hw + .004, .05, .016, FRESH, bev=0)
            for x, l, r in ((-.158, .1, .012), (-.128, .2, .0155), (-.095, .075, .011), (-.06, .13, .0145), (-.022, .06, .011), (.018, .245, .0165), (.055, .1, .012), (.09, .16, .015), (.125, .065, .011), (.156, .12, .013)):
                t.rod((x, -.05, .031), (x, -.07 - l, .032), r * 1.15, FRESH, 10, r2=r * .72)
                t.ball(x, -.07 - l, .034, r * 1.12, FRESH, sub=2, s=(1, 1.35, .85))
        cast(b, FRESH, runs, voxel=.0042, smooth=4, tris=1150, soft=70)
        # hinges on one side, knob and keyhole on the other
        for y in (-.33, .3):
            b.box(-hw - .004, y, .02, .02, .07, .03, KNOB, bev=.003)
            b.cyl(-hw - .012, y - .006, .036, .0075, .082, KNOB, n=10, bev=.001)
        b.prism([(x * 1., y) for x, y in line([(-.013, -.045), (.013, -.045), (.015, .0), (.013, .05), (0, .06), (-.013, .05), (-.015, 0)], 1)], .006, KNOB, x=hw - .026, y=-.095, z=.037, axis="z", bev=.0015)
        # splashes on the legs
        for x, y, r in ((.247, .08, .012), (-.232, .155, .014), (.292, -.16, .01), (-.31, -.255, .011), (-.19, .4, .012)):
            b.ball(x, y, .012, r, FRESH, sub=1, s=(1, 1.5, .4))
        def spill(t):  # over the shelf
            for x, l in ((-.12, .03), (-.09, .06), (-.055, .022), (.06, .04), (.1, .016)):
                t.rod((x, .452, .029), (x, .44 - l, .033), .011, FRESH, 8, r2=.008)
                t.ball(x, .44 - l, .034, .0115, FRESH, sub=1, s=(1, 1.3, .8))
            t.box(-.01, .458, .012, .26, .01, .046, FRESH, bev=0)
        cast(b, FRESH, spill, voxel=.0045, smooth=3, tris=300, soft=70)
        # back: a brace, so that the bars have something to sit on
        b.box(0, .1, -.034, .4, .038, .014, BEECHD, bev=.003)
        b.box(0, -.155, -.034, .46, .038, .014, BEECHD, bev=.003)
    # the two bars it is carried by, cord round the grips
    for x, z in ((0, 0), (.27, .05)):
        top, low = wall(x - WX, .119, -.036), wall(x - WX, -.136, -.036)
        b.tube(curve([top, (x, .098, z + .02), (x, .07, z), (x, 0, z), (x, -.075, z), (x, -.104, z + .02), low], 3), .0135, BEECHD, n=10)
        for k in range(9):
            b.torus(x, -.045 + k * .0112, z, .0145, .0052, HANDLE if k in (0, 8) else TWINE, n=10, k=4)
        for p in (top, low):
            boss2 = Vector(p)
            with aim(b, boss2, boss2 + Vector(wdir((0, 0, -1)))):
                b.lathe(0, -.004, 0, [(.026, 0), (.026, .005), (.018, .01)], KNOB, n=14)
    # the knob
    k = g.part("knob", wall(hw - .026, -.075, .04), dict(kind="swing", axis=wdir((0, 0, 1)), angle=.9, time=.3))
    with k.at(rx=WA):
        k.lathe(0, 0, 0, [(.014, 0), (.014, .003), (.0075, .007), (.0075, .018), (.017, .024), (.0205, .032), (.017, .04), (0, .043)], KNOB, n=16, axis="z")
        k.box(0, -.0035, .0425, .026, .005, .002, KNOB, bev=0)
    # the notice on its string
    n = g.part("notice", wall(.0, -.075, .05), dict(kind="lag", axis=wdir((0, 0, 1)), angle=.22, also=dict(kind="swing", axis=wdir((1, 0, 0)), angle=-.4, time=.5)))
    with n.at(rx=WA):
        n.rod((0, .006, -.004), (-.058, -.062, .004), .0018, TWINE, 4)
        n.rod((0, .006, -.004), (.058, -.062, .004), .0018, TWINE, 4)
        n.cyl(0, .004, -.02, .004, .022, KNOB, n=8, axis="z")
        n.box(0, -.165, .004, .156, .11, .006, CARD, bev=.0015, rz=-.05)
        with n.at(0, -.11, .0078, rz=-.05):
            letters(n, "WET", 0, .007, 0, .036, PRINT)
            letters(n, "PAINT", 0, -.042, 0, .03, FRESH)
    # the brush, still in the paint, its handle in the air
    BA = -.62
    br = g.part("brush", wall(-.03, .33, .056), dict(kind="swing", axis=wdir((0, 0, 1)), angle=.75, time=.45))
    with br.at(rx=WA):
        with br.at(rz=BA):
            br.prism(line([(-.066, -.052), (-.03, -.06), (.03, -.056), (.066, -.05), (.064, .0), (.058, .056), (-.058, .056), (-.064, .0)], 1), .036, BRIST, axis="z", bev=.006)
            br.prism(line([(-.069, -.058), (-.03, -.067), (.02, -.062), (.07, -.056), (.067, -.02), (.04, -.004), (.02, -.016), (-.012, .004), (-.036, -.01), (-.066, .006)], 1), .043, FRESH, axis="z", bev=.008)
            br.box(0, .05, 0, .134, .052, .044, TINM, bev=.005)
            for y in (.058, .092):
                br.box(0, y, 0, .139, .006, .049, TINM, bev=.002)
            mirror(lambda s: br.lathe(s * .035, .078, .022, [(.006, 0), (.005, .003), (0, .004)], KNOB, n=8, axis="z"))
            prof = [(-.058, .098), (-.052, .118), (-.024, .14), (-.0145, .175), (-.019, .225), (-.022, .262), (-.014, .29), (0, .297)]
            P = line(prof, 3)
            br.prism(P + [(-x, y) for x, y in P[::-1][1:]], .026, HANDLE, axis="z", bev=.008)
            br.lathe(0, .272, -.0145, [(.0085, 0), (.0085, .029)], KNOB, n=10, axis="z")
            br.lathe(0, .272, -.0147, [(0, 0), (.0055, 0), (.0055, .0294), (0, .0294)], HOLE, n=10, axis="z")
    # the tin on its hook, from the end of a rung
    T = wall(.355, .16, -.004)
    t = g.part("tin", T, dict(kind="lag", axis="z", angle=.25, also=dict(kind="tick", axis="x", angle=.06, time=.9)))
    b.tube([wall(.215, .16, -.012), wall(.34, .168, -.008), wall(.368, .162, -.006), wall(.372, .178, -.006)], .0055, KNOB, n=6)
    t.tube(curve([(0, -.003, -.017), (0, .017, 0), (0, .002, .019), (0, -.022, .014), (0, -.034, .002), (0, -.04, -.012), (0, -.028, -.018)], 2), .0034, KNOB, n=5)
    t.tube(curve([(-.058, -.125, 0), (-.05, -.068, 0), (0, -.04, 0), (.05, -.068, 0), (.058, -.125, 0)], 4), .003, TINM, n=5)
    t.lathe(0, -.232, 0, [(0, .002), (.054, .002), (.058, 0), (.06, .005), (.057, .01), (.057, .1), (.061, .105), (.061, .112), (.054, .112), (.052, .106), (0, .106)], TINM, n=22)
    t.lathe(0, -.232, 0, [(.0575, .02), (.0582, .021), (.0582, .088), (.0575, .089)], TINL, n=22)
    t.lathe(0, -.127, 0, [(.0515, 0), (.03, .003), (0, .002)], FRESH, n=16)
    def lick(q):
        for a, l, r in ((1.2, .07, .011), (1.65, .035, .009), (.75, .045, .01), (-1.3, .06, .011), (2.9, .05, .01)):
            x, z = sin(a), cos(a)
            q.rod((x * .056, -.119, z * .056), (x * .059, -.125 - l, z * .059), r, FRESH, 8, r2=r * .7)
            q.ball(x * .06, -.125 - l, z * .06, r, FRESH, sub=1, s=(1, 1.3, 1))
        q.torus(0, -.121, 0, .058, .006, FRESH, n=24, k=6)
    cast(t, FRESH, lick, voxel=.004, smooth=3, tris=460, soft=70)
    mirror(lambda s: boss(t, s * .056, -.128, 0, [(.008, 0), (.007, .004), (0, .005)], KNOB, s, n=8))
    # what lands in the street: a splash of it
    x = g.loose("x_tar")
    def blob(q):
        q.ball(0, 0, 0, .14, FRESH, sub=3, s=(1, .85, 1.1))
        for p, r in (((.07, .06, .08), .07), ((-.08, .03, .05), .075), ((.02, .02, -.15), .08), ((.03, .05, -.22), .045), ((-.06, -.04, -.12), .06), ((.09, -.03, -.05), .06)):
            q.ball(*p, r, FRESH, sub=2)
    cast(x, FRESH, blob, voxel=.018, smooth=4, tris=620, soft=80)
    x.ball(.02, .07, -.3, .024, FRESH, sub=1)
    x.ball(-.05, .02, -.27, .03, FRESH, sub=1)


# ================================================================ Licorice: a twist of striped paper full of sweets, and one long string that comes out of it
MINT = M("6fcdaa", .55, 0, vary=.05, edge="d8fff0", wear=.15)
PAPER = M("fbf6ea", .55, 0, vary=.03, edge="ffffff", wear=.15)
LIQ = Mat("40303f", .2, .12, wear=.25, dirt=0, rust=0, vary=.04, edge="8a748c")
LIQD = Mat("1f1722", .3, .05, wear=.2, dirt=0, rust=0, vary=.04, edge="6d586f")
SPINK = M("ff7fb0", .5, 0, vary=.04, edge="ffd6e6")
SYEL = M("ffd23e", .5, 0, vary=.04, edge="fff2b0")
SBLUE = M("4aa8ee", .5, 0, vary=.04, edge="c8e8ff")
SWHITE = M("fff8ec", .5, 0, vary=.03, edge="ffffff")
SRED = Mat("e0202c", .08, .05, glow=.06, wear=.05, dirt=0, rust=0, vary=.04, edge="ff9a94")
SCOOP = M("dcae52", .28, .5, edge="fff0b8")


def rope(m, path, r, mat, lobes=5, twist=.3, taper=None, deep=.66):
    """A licorice string: ridges that wind round it"""
    P = [Vector(p) for p in path]
    N, k = len(P), lobes * 2
    u = None
    vs, fs = [], []
    for i, p in enumerate(P):
        t = (P[min(N - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        if u is None:
            u = t.cross(Y if abs(t.y) < .9 else X).normalized()
        u = (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        q = r * (taper(i / (N - 1)) if taper else 1)
        for j in range(k):
            a = 2 * PI * j / k + i * twist
            f = q * (1.08 if j % 2 == 0 else deep)
            vs.append(tuple(p + u * cos(a) * f + w * sin(a) * f))
    for i in range(N - 1):
        for j in range(k):
            h = (j + 1) % k
            fs.append((i * k + j, i * k + h, i * k + k + h, i * k + k + j))
    fs += [tuple(range(k)), tuple(range((N - 1) * k, N * k))]
    solid(m, vs, fs, mat, 32)


def even(path, step):
    """The same line with points at even steps"""
    P = [Vector(p) for p in path]
    out, left = [P[0]], step
    for a, b in zip(P, P[1:]):
        d = (b - a).length
        while left <= d:
            out.append(a.lerp(b, left / d))
            left += step
        left -= d
    return out + ([P[-1]] if (out[-1] - P[-1]).length > step * .4 else [])


def slices(m, w, h, th, cols, bev=.004):
    """An allsort: layers one behind the other along Z, its middle at 0"""
    L = th * len(cols)
    for i, c in enumerate(cols):
        k = .985 if c is LIQD else 1
        m.box(0, -h / 2 * k, -L / 2 + th * (i + .5), w * k, h * k, th * 1.02, c, bev=bev if c is not LIQD else .0015)


def bobble(m, x, y, z, r, mat, n=14):
    """A sweet rolled in beads"""
    m.ball(x, y, z, r * .92, mat, sub=2)
    for i in range(n):
        h = 1 - 2 * (i + .5) / n
        a = i * 2.4
        q = math.sqrt(1 - h * h)
        m.ball(x + r * .92 * q * cos(a), y + r * .92 * h, z + r * .92 * q * sin(a), r * .24, mat, sub=1)


@fused("tarpot+whip", muzzle=[0, 0, .34], line="#ff6fa8", junk=[[.05, .04, .15], [-.05, .04, .15], [0, -.02, .07]], mag=[.05, -.02, .34], off=[.14, -.1, .24], act=[.05, .02, .3],
       flash=dict(kind="spit", col="#ff8fc0", size=.42), fx=[dict(kind="drip", at=[.03, -.34, .36], when="always", col="#2a1f2b", n=1), dict(kind="drip", at=[0, 0, .3], when="fire", col="#2a1f2b", n=5)])
def licorice(g):
    b = g.body
    # the paper: a frill, a hard twist, a stem wound tight for the hand, and the full bag, its edge cut in points
    N = 24
    st = [(-0.202, 0.056, 0.3, 0), (-0.18, 0.04, 0.3, 0.1), (-0.156, 0.02, 0.22, 0.3), (-0.142, 0.0125, 0.1, 0.55), (-0.13, 0.0145, 0.06, 0.79), (-0.112, 0.0195, 0.05, 1.15), (-0.085, 0.021, 0.05, 1.69), (-0.055, 0.0215, 0.05, 2.29), (-0.025, 0.022, 0.05, 2.89), (0.005, 0.022, 0.05, 3.49), (0.032, 0.0215, 0.06, 4.03), (0.05, 0.024, 0.07, 4.39), (0.07, 0.034, 0.07, 4.454), (0.095, 0.05, 0.055, 4.534), (0.125, 0.0655, 0.04, 4.63), (0.16, 0.0745, 0.03, 4.742), (0.2, 0.0755, 0.03, 4.87), (0.235, 0.07, 0.04, 4.982), (0.258, 0.0685, 0.05, 5.056), (0.285, 0.08, 0.07, 5.142)]
    rows = []
    for k, (z, r, fl, tw) in enumerate(st):
        row = []
        for i in range(N):
            a = 2 * PI * i / N + tw * .9
            q = r * (1 + fl * (1 if i % 2 else -1) * (1 if k < 3 else .6))
            zz = z + ((.011 if i % 2 else -.007) if k == len(st) - 1 else (-.009 if i % 2 else .006) if k == 0 else 0)
            row.append((q * sin(a), q * cos(a), zz))
        rows.append(row)
    pick = lambda k, i: MINT if (i // 3) % 2 else PAPER
    panels(b, rows, pick, 45, ang=False)
    inner = [[(x * .93, y * .93, z) for x, y, z in rows[-1]], [(x * .93, y * .93, z) for x, y, z in rows[-2]], [(x * .9, y * .9, z) for x, y, z in rows[-3]]]
    for a, c in ((rows[-1], inner[0]), (inner[0], inner[1]), (inner[1], inner[2])):
        panels(b, [a, c], lambda k, i: PAPER, 45, ang=False)
    panels(b, [[(x * .3, y * .3, z + .03) for x, y, z in rows[0]], [(x * .93, y * .93, z) for x, y, z in rows[0]], rows[0]], lambda k, i: PAPER, 45, ang=False)
    b.lathe(0, 0, .22, [(.06, 0), (.05, .004), (0, .006)], LIQD, n=16, axis="z")
    # the string that shuts it, with a bow
    for z in (-.146, -.139):
        b.torus(0, 0, z, .0125, .0034, SRED, n=12, k=5, axis="z")
    for z in (.043, .05):
        b.torus(0, 0, z, .0245, .0032, SRED, n=16, k=5, axis="z")
    for s in (-1, 1):
        b.tube(curve([(0, .026, .046), (s * .014, .042, .052), (s * .034, .05, .05), (s * .038, .036, .044), (s * .018, .028, .044), (0, .026, .047)], 3), .0032, SRED, n=5)
        b.tube(curve([(0, .026, .046), (s * .016, .03, .034), (s * .034, .014, .026)], 3), .003, SRED, n=5)
    # the shop's round label
    for s in (-1, 1):
        with b.at(s * .0745, .012, .178, ry=s * PI / 2, rx=0):
            b.lathe(0, 0, -.002, [(.036, 0), (.036, .002), (.0335, .0032)], LIQD, n=24, axis="z")
            b.lathe(0, 0, -.002, [(.0335, .0032), (0, .0036)], PAPER, n=24, axis="z")
            with b.at(0, 0, .0018, rz=.35):  # an allsort, their sign
                for i, c in enumerate((SPINK, LIQD, SWHITE, LIQD, SYEL)):
                    b.box(0, -.021 + i * .0084, 0, .037, .0086, .004, c, bev=.0008)
    # the sweets that look over the edge, and jump when it cracks
    sw = g.part("sweets", (0, 0, .235), dict(kind="slide", by=[0, .004, .022], back=.4))
    def put(x, y, z, rx, ry, rz, fn):
        with sw.at(x, y, z, rx=rx, ry=ry, rz=rz):
            fn()
    put(-.043, .034, .036, .35, .5, .3, lambda: slices(sw, .056, .054, .0125, (SPINK, LIQD, SWHITE, LIQD, SPINK)))
    put(.044, .04, .03, -.5, 1.2, -.2, lambda: slices(sw, .054, .052, .0125, (SYEL, LIQD, SYEL)))
    put(.004, .054, .062, .6, .15, .8, lambda: (sw.cyl(0, 0, -.022, .028, .044, SPINK, n=14, axis="z", bev=.005), sw.cyl(0, 0, -.023, .012, .046, LIQD, n=10, axis="z")))
    put(-.05, -.024, .04, 0, 0, 0, lambda: bobble(sw, 0, 0, 0, .029, SBLUE))
    put(.05, -.014, .046, .2, .4, .9, lambda: slices(sw, .048, .05, .0125, (SBLUE, LIQD, SWHITE, LIQD, SYEL)))
    put(.004, -.052, .038, .3, .0, .2, lambda: (sw.cyl(0, 0, -.02, .025, .042, SYEL, n=14, axis="z", bev=.005), sw.cyl(0, 0, -.021, .011, .044, LIQD, n=10, axis="z")))
    put(.0, .004, .03, 0, 0, 0, lambda: sw.ball(0, 0, 0, .03, LIQD, sub=1))
    # a brass scoop left in the bag
    c = g.part("scoop", (-.03, .05, .245), dict(kind="swing", axis="x", angle=-.35, time=.35, also=dict(kind="lag", axis="z", angle=.06)))
    with c.at(rx=-.62, rz=.42):
        c.tube(curve([(0, -.02, .0), (0, .03, .0), (0, .062, .003), (0, .09, -.002)], 3), .0055, SCOOP, n=8)
        c.lathe(0, .062, .002, [(.006, 0), (.0098, .006), (.0108, .03), (.0085, .05), (0, .055)], LIQD, n=12)
        c.torus(0, .125, 0, .0095, .0026, SCOOP, n=12, k=5, axis="x")
    # the lash: rolled up like the wheels in the window
    l = g.part("lash", (0, .0, .27), dict(kind="lash", also=dict(kind="lag", axis="z", angle=.12)))
    n_ = Vector((.8, .6, 0)).normalized()
    up = Vector((-.6, .8, 0)).normalized()
    C = Vector((.035, -.225, .085))
    turns, R0, R1 = 3.05, .052, .158
    pts = []
    for i in range(121):
        t = i / 120
        a = PI * .62 - (1 - t) * turns * 2 * PI
        R = R0 + (R1 - R0) * t
        pts.append(tuple(C + up * sin(a) * R + Z * cos(a) * R))
    lead = curve([pts[-1], tuple(C + up * .185 + Z * .0), (.0, -.05, .1), (0, -.012, .07), (0, .0, .03), (0, 0, -.02)], 6)
    P = even(pts + lead[1:], .0125)
    rope(l, P, .0172, LIQ, twist=.3)
    with aim(l, C - n_ * .012, C + n_):
        l.lathe(0, 0, 0, [(0, -.006), (.034, -.006), (.045, .004), (.045, .024), (.036, .032), (0, .032)], SPINK, n=20)
        l.lathe(0, .03, 0, [(.028, 0), (.028, .004), (.022, .014), (.011, .02), (0, .0215)], SRED, n=18, soft=80)
        l.lathe(0, -.004, 0, [(0, -.016), (.012, -.014), (.022, -.008), (.028, 0)], SRED, n=14, soft=80)
    # in the street: a string of allsorts, and a wheel with a red sweet for its end
    k = g.loose("x_link")
    rope(k, even([(0, 0, -.075), (0, 0, .09)], .02), .017, LIQ, twist=.4)
    with k.at(0, 0, -.026):
        slices(k, .062, .058, .0125, (SPINK, LIQD, SWHITE, LIQD, SYEL), bev=.004)
    k.cyl(0, 0, .024, .031, .034, SBLUE, n=14, axis="z", bev=.006)
    h = g.loose("x_hook")
    q = []
    for i in range(61):
        t = i / 60
        a = -PI / 2 - (1 - t) * 1.9 * 2 * PI
        R = .055 + .065 * t
        q.append((R * cos(a), 0, .11 + R * sin(a)))
    rope(h, even(q, .0235), .0225, LIQ, lobes=4, twist=.4)
    rope(h, even([(0, 0, -.075), (0, 0, .0)], .02), .02, LIQ, twist=.35)
    h.lathe(0, -.018, .11, [(0, -.004), (.034, -.004), (.043, .004), (.043, .032), (.036, .038), (0, .038)], SPINK, n=14)
    h.lathe(0, .02, .11, [(.03, 0), (.022, .014), (.011, .02), (0, .022)], SRED, n=12, soft=80)


# ================================================================ Birds on a Wire: three swallows on two bare wires, one foot on each
DUSK = M("b79fe0", .3, .06, edge="efe4ff", vary=.04)
DUSKD = M("6d54a0", .34, .1, edge="b9a4e6", vary=.05)
VGLASS = Mat("8a3ff0", .08, .1, glow=.16, wear=.1, dirt=0, rust=0, vary=.1, scale=8, edge="d9b4ff")
VLIT = Mat("c79bff", .1, 0, glow=.8, wear=0, dirt=0, rust=0, vary=.1)
RAIL = M("3b3446", .4, .3, edge="9d92b4")
WIREC = M("e08a54", .3, .55, edge="ffd0ac")
SW_BK = Mat("1c2440", .16, .3, wear=.2, dirt=0, rust=0, vary=.05, edge="6f86c8")
SW_WG = Mat("3c55a4", .2, .3, wear=.25, dirt=0, rust=0, vary=.05, edge="8b9fd8")
SW_BE = M("fbeed4", .3, 0, edge="ffffff", vary=.03)
SW_TH = M("d8542c", .3, 0, edge="ffb08c", vary=.03)
BILL = M("e9b13e", .3, .2, edge="fff0b0")
KEYM = M("e3b34e", .28, .5, edge="fff2bc")
EYEW = M("ffffff", .2, 0, vary=0)


def swallow(m, s=1., n=12, folded=True, key=True, open_=.0):
    """A tin swallow that looks along Z, its middle at 0,0,0. About .3 long with its tail"""
    with m.at(s=s):
        st = [(-.078, .004, .0045, .004), (-.062, .003, .012, .0105), (-.035, 0, .0225, .021), (-.002, -.001, .029, .0275), (.028, .001, .0275, .0265), (.047, .006, .0215, .0215), (.06, .0115, .0205, .0205), (.076, .013, .0205, .0195), (.09, .0115, .0145, .013), (.098, .0095, .0065, .006)]
        def paint(k, a):
            if k >= 5 and a > 1.75 or k == 4 and a > 2.2:
                return SW_TH
            return SW_BE if a > 1.8 and k < 5 else SW_BK
        skin(m, st, n, paint)
        m.lathe(0, .0095, .096, [(.0068, 0), (.0045, .008), (0, .021)], BILL, n=8, axis="z")
        for k in (-1, 1):
            m.ball(k * .0172, .0195, .078, .0052, EYEW, sub=1)
            m.ball(k * .0205, .0198, .0795, .0033, SW_BK, sub=1)
        # the fork: two long streamers, two short ones between
        for k in (-1, 1):
            feather(m, (k * .004, .005, -.07), (k * .013, .003, -.132), .014, SW_WG, th=.0022)
            feather(m, (k * .006, .006, -.066), (k * .042, .008, -.2), .017, SW_BK, th=.0024, skew=k * -.0, shape=((0, .55), (.3, .95), (.55, .62), (.8, .3)))
        if folded:
            for k in (-1, 1):
                q = open_
                feather(m, (k * .024, .004, .028), (k * (.03 + q * .5), .006, -.075), .03, SW_WG, up=(k, .5, 0), th=.004, bow=.007)
                feather(m, (k * .0245, .011, .03), (k * (.021 + q * .8), .0135, -.1), .026, SW_BK, up=(k * .8, .8, 0), th=.004, bow=.009)
                feather(m, (k * .0205, .018, .034), (k * (.015 + q), .0195, -.122), .021, SW_WG, up=(k * .5, 1, 0), th=.004, bow=.008)
        if key:
            windkey(m, 0, .026, -.012, .85, KEYM)


def spread(m, k, s, lift=0.):
    """An open swallow wing, its shoulder at 0,0,0, k: which side"""
    for i, (dx, dz, wd, mt) in enumerate(((.33, -.13, .06, SW_BK), (.275, -.145, .06, SW_WG), (.21, -.15, .06, SW_BK), (.14, -.145, .06, SW_WG), (.08, -.13, .06, SW_BK))):
        feather(m, (0, -.002 * i * s, -.006 * i * s), (k * dx * s, (.01 - .003 * i + dx * lift) * s, dz * s), wd * s, mt, th=.007 * s, bow=.006, shape=((0, .6), (.3, 1), (.62, .85), (.86, .5)))
    feather(m, (-k * .01 * s, .008 * s, .004 * s), (k * .2 * s, (.012 + .2 * lift) * s, -.04 * s), .06 * s, SW_TH, th=.009 * s, bow=.006)


def insulator(m, a, d, s=1., n=9):
    with aim(m, a, Vector(a) + Vector(d)):
        with m.at(s=s):
            m.lathe(0, 0, 0, [(.004, -.006), (.011, .0), (.0145, .005), (.0095, .01), (.0125, .015), (.0085, .021), (.0105, .027), (0, .033)], VGLASS, n=n)


BZ = (-.032, .166, .342)


def sag(z, hi=True):
    """How high the wires hang"""
    t = (z + .112) / .554
    return .218 - 4 * t * (1 - t) * .062 + .022 * t


@fused("arcrod+flock", muzzle=[0, .24, .49], junk=[[.045, -.005, .235], [-.045, -.005, .235], [0, -.03, -.125]], L=dict(p=[.02, -.034, .13]), line="#c79bff", load=[-.04, -.3, .37, .35, .12, 0], mag=[.12, .06, .12], off=[.16, .0, .02], act=[.07, .05, .12],
       flash=dict(kind="spit", col="#d6b0ff", size=.45), fx=[dict(kind="arc", at=[.034, sag(BZ[0]) + .004, BZ[0]], to=[-.034, sag(BZ[0]) + .004, BZ[0] + .01], when="always", col="#d9b8ff", n=2), dict(kind="arc", at=[.034, sag(BZ[2]) + .004, BZ[2]], to=[-.034, sag(BZ[2]) + .004, BZ[2]], when="fire", col="#e6d0ff", n=5), dict(kind="spark", at=[0, sag(BZ[1]), BZ[1]], when="fire", col="#e6d0ff", n=6)])
def birds_on_a_wire(g):
    b = g.body
    # one piece from pole to pole, slung under the birds like a hammock
    A = (0, .22, -.118)
    B = (0, .243, .448)
    def frame(t):
        t.rod((0, .234, -.1195), (0, .1, -.103), .0125, DUSK, 14, r2=.0145)
        t.rod((0, .255, .4515), (0, .13, .4115), .0125, DUSK, 14, r2=.0135)
        loft(t, [(0, .11, -.1045, .0145, .0145), (0, .06, -.094, .017, .019), (0, .006, -.056, .024, .026), (0, -.012, .02, .032, .024), (0, -.014, .12, .037, .021), (0, -.008, .21, .03, .021), (0, .02, .305, .021, .02), (0, .085, .385, .0145, .0145), (0, .14, .4145, .0135, .0135)], DUSK, n=16, p=2.2, step=5)
        t.prism([(-.075, -.005), (-.02, -.005), (-.008, -.03), (-.06, -.03)], .034, DUSK, axis="x", bev=.006)
    cast(b, DUSK, frame, voxel=.0042, smooth=4, tris=1120)
    # grip: dark glaze with three pale rings
    loft(b, [(0, .0, -.034, .0165, .024), (0, -.04, -.043, .0175, .0235), (0, -.085, -.055, .0175, .024), (0, -.125, -.066, .019, .026)], DUSKD, n=14, p=2.6, step=4)
    for y, z in ((-.05, -.046), (-.0665, -.0505), (-.083, -.0545)):
        with b.at(0, y, z, rx=.26):
            b.prism(oval(.0195, .0262, 14, 2.6)[::-1], .0045, SW_BE, axis="y", bev=.0015)
    with b.at(0, -.129, -.067, rx=.26):
        b.prism(oval(.0215, .029, 16, 2.6)[::-1], .009, WIREC, axis="y", bev=.003)
    with b.at(0, 0, -.04):
        trigger(b, z=.05, mat=WIREC, guard=RAIL)
    # the glass battery that lies in its belly
    b.box(0, -.002, .105, .06, .012, .15, RAIL, bev=.004)
    with b.at(0, .044, .105):
        b.lathe(0, 0, 0, [(.026, -.066)] + [q for i in range(5) for q in ((.0385, -.056 + i * .0225), (.0385, -.043 + i * .0225), (.0345, -.0385 + i * .0225))] + [(.026, .066)], VGLASS, n=16, axis="z")
        for i in range(4):
            b.torus(0, 0, -.0395 + i * .0225, .0352, .0028, VLIT, n=16, k=3, axis="z")
        for k in (-1, 1):
            with b.at(0, 0, k * .052, ry=0 if k > 0 else PI):
                b.lathe(0, 0, 0, [(.0365, -.002), (.0415, .0), (.0415, .012), (.034, .021), (.012, .027), (.008, .036), (0, .037)], WIREC, n=16, axis="z")
                b.lathe(0, 0, 0, [(.0425, .003), (.0435, .006), (.0425, .009)], RAIL, n=16, axis="z")
            b.lathe(0, .036, k * .058, [(.009, 0), (.009, .003), (.0055, .004), (.0055, .012), (.0085, .014), (.0085, .02), (0, .022)], RAIL, n=10)
    for z in (.02, .19):
        b.box(0, -.0, z, .05, .024, .018, RAIL, bev=.004)
    # tops of the poles: a short arm each, violet glass at its ends, a cap against the rain
    for (x, y, z), t in ((A, -.12), (B, .3)):
        with b.at(0, y, z, rx=t):
            b.box(0, -.0065, 0, .092, .013, .016, RAIL, bev=.003)
            b.lathe(0, .0, 0, [(.015, .0), (.015, .006), (.0115, .018), (.004, .026), (.004, .03), (.0065, .035), (0, .041)], WIREC, n=14)
            for k in (-1, 1):
                insulator(b, (k * .034, .006, 0), (0, 1, 0), 1.12)
                b.beam((k * .033, -.006, 0), (0, -.04, 0), .005, .008, RAIL, bev=.001)
        # steps for the lineman
        for i in range(3):
            q = (.03 + i * .032)
            f = -1 if t < 0 else 1
            p = Vector((0, y - q, z - f * q * (.123 if f < 0 else .33)))
            k = 1 if i % 2 else -1
            b.tube([p, p + Vector((k * .02, 0, 0)), p + Vector((k * .021, .007, 0))], .0024, RAIL, n=4)
    # the wires
    for k in (-1, 1):
        W = [(k * .034, sag(-.112 + .554 * i / 10), -.116 + .562 * i / 10) for i in range(11)]
        b.tube(W, .0028, WIREC, n=4)
        for q in (0, -1):
            b.torus(W[q][0], W[q][1], W[q][2], .0125, .0026, WIREC, n=10, k=3)
    # leads from the battery up to them
    b.tube(curve([(0, .1, .047), (-.014, .108, .03), (-.03, .112, -.015), (-.036, .13, -.062), (-.036, .185, -.097), (-.034, sag(-.092), -.092)], 3), .0026, SW_TH, n=4)
    b.tube(curve([(0, .1, .163), (.014, .108, .18), (.032, .105, .235), (.036, .13, .335), (.036, .195, .41), (.034, sag(.41), .41)], 3), .0026, SW_TH, n=4)
    # a knife switch on the side, thrown open for a new battery
    for y, z in ((.028, .062), (.028, .15)):
        b.box(.044, y, z, .012, .016, .014, WIREC, bev=.002)
    b.box(.0405, .02, .106, .006, .031, .112, SW_BE, bev=.002)
    sw = g.part("switch", (.048, .036, .062), dict(kind="open", axis="y", angle=.95, when="reload"))
    sw.box(0, -.0045, .046, .0035, .009, .098, WIREC, bev=.001)
    sw.cyl(-.006, 0, 0, .0055, .012, WIREC, n=10, axis="x")
    sw.lathe(0, 0, .092, [(.004, 0), (.007, .004), (.0085, .016), (.006, .026), (0, .029)], SW_BK, n=12, axis="z")
    # the three of them: one sits, one has turned round to talk, the front one leans out to go
    for i, (z, ry, rx, op, mv) in enumerate(((BZ[0], .16, -.42, .0, dict(kind="slide", by=[0, .022, 0], back=.18)), (BZ[1], PI - .22, -.5, .006, dict(kind="swing", axis="y", angle=.5, time=.35)), (BZ[2], -.05, -.12, .03, dict(kind="slide", by=[0, .03, .03], back=.28)))):
        y = sag(z)
        w = g.part("bird%d" % i, (0, y, z), dict(mv, also=dict(kind="tick", axis="x" if i != 1 else "y", angle=(.07, .13, .1)[i], time=(1.3, .9, .7)[i])))
        for k in (-1, 1):
            w.tube([(k * .034, .0035, .0), (k * .029, .02, -.004), (k * .012, .034, .0)], .0028, BILL, n=4)
            for a in (-1, 0, 1):
                w.rod((k * .034, .0035, 0), (k * .034 + a * .006, .001, .012), .0021, BILL, 3)
            w.rod((k * .034, .0035, 0), (k * .034, .0, -.009), .0021, BILL, 3)
        with w.at(0, .046, 0, ry=ry, rx=rx):
            swallow(w, 1., n=10, open_=op, folded=i < 2)
    for k in (-1, 1):  # its wings
        v = g.part("wing%d" % (k > 0), (k * .02, sag(BZ[2]) + .058, BZ[2] + .012), dict(kind="swing", axis="z", angle=k * .8, time=.22, also=dict(kind="slide", by=[0, .03, .03], back=.28)))
        spread(v, k, .42, .28)
    # the one that flies
    x = g.loose("x_bird")
    swallow(x, 2.7, n=14, folded=False)
    w = g.loose("x_wing")
    with w.at(.07, .02, .07):
        spread(w, 1, 1.)


# ================================================================ Firebirds: a bird of red gold in a brazier, its tail a fan of glass flames
RGOLD = M("f58a2c", .24, .3, edge="ffe9b0", vary=.08, scale=30)
CRIM = M("c9202c", .2, .22, edge="ff9a70", vary=.05)
CRIMD = M("8e1526", .24, .22, edge="e8604c", vary=.05)
GOLDF = M("ffc548", .24, .4, edge="fff6c8", vary=.04)
IRONT = M("2f7d8a", .32, .3, edge="7fc4c8", vary=.06)
IRONK = M("26323a", .42, .35, edge="8fa4ac", vary=.06)
COALB = Mat("2a2224", .8, 0, wear=.2, dirt=0, rust=0, vary=.2, scale=20)
COALH = Mat("ff5a1a", .5, 0, glow=1, wear=0, dirt=0, rust=0, vary=.3, scale=20)
FL0 = Mat("2f78ff", .06, 0, glow=.45, wear=.1, dirt=0, rust=0, vary=.04, edge="a8d0ff")
FL1 = Mat("d81e3c", .06, 0, glow=.3, wear=.1, dirt=0, rust=0, vary=.04, edge="ff9a8a")
FL2 = Mat("ff5a1e", .06, 0, glow=.45, wear=.1, dirt=0, rust=0, vary=.04, edge="ffc090")
FL3 = Mat("ffa726", .06, 0, glow=.6, wear=.1, dirt=0, rust=0, vary=.04, edge="ffe6a0")
FL4 = Mat("ffe37a", .06, 0, glow=.8, wear=.1, dirt=0, rust=0, vary=.04, edge="ffffff")
AMBER = Mat("ffb422", .05, 0, glow=.7, wear=0, dirt=0, rust=0, vary=.05)


def tongue(m, path, w, th, side, bands, body=((0, .35), (.12, .7), (.35, 1), (.6, .82), (.82, .42), (1, 0)), n=6, step=10):
    """A flame of glass along a path: flat, thick in the middle, drawn to a point. bands: [(up to where, color)...]"""
    P = [Vector(p) for p in path]
    acc = [0]
    for a, b in zip(P, P[1:]):
        acc.append(acc[-1] + (b - a).length)
    f = keys(*body)
    rows = []
    side = Vector(side).normalized()
    for i in range(step + 1):
        t = i / step
        d = t * acc[-1]
        k = max(j for j in range(len(P) - 1) if acc[j] <= d + 1e-9)
        q = (d - acc[k]) / max(1e-9, acc[k + 1] - acc[k])
        p = P[k].lerp(P[k + 1], q)
        dr = (P[min(len(P) - 1, k + 2)] - P[max(0, k - (1 if q < .5 else 0))]).normalized()
        a = (side - dr * side.dot(dr)).normalized()
        u = dr.cross(a)
        r = f(t)
        rows.append([tuple(p + a * (sin(2 * PI * j / n) * w / 2 * r) + u * (cos(2 * PI * j / n) * th / 2 * (r * .8 + .2 * (t < 1)))) for j in range(n)] if t < 1 else [tuple(p)])
    col = lambda k, i: next(c for z, c in bands if (k + .5) / step <= z)
    # which way round the skin has to go
    c0 = sum((Vector(q) for q in rows[1]), Vector()) / n
    nrm = (Vector(rows[1][1]) - Vector(rows[1][0])).cross(Vector(rows[2][0]) - Vector(rows[1][0]))
    if nrm.dot(Vector(rows[1][0]) + Vector(rows[1][1]) - c0 * 2) > 0:
        rows = [[r[0]] + r[:0:-1] if len(r) > 1 else r for r in rows]
    panels(m, rows, lambda k, i: col(k, i), 55, ang=False)


HOT = [(.1, FL0), (.3, FL1), (.55, FL2), (.8, FL3), (1, FL4)]
QUILL = [(.62, CRIM), (.82, FL2), (1, FL4)]
QUILD = [(.62, CRIMD), (.82, FL1), (1, FL3)]


def firewing(m, k, s=1., lift=.12):
    """A wing with its shoulder at 0,0,0, half open"""
    fr = lambda x, y, z: (k * x * s, y * s, z * s)
    for i in range(6):
        t = i / 5
        a = -.3 - t * 1.1
        L = .235 - .1 * t
        x0, z0 = .075 - .055 * t, .012 - .028 * t
        x1, z1 = x0 + L * cos(a), z0 + L * sin(a)
        tongue(m, curve([fr(x0, x0 * lift + .004, z0), fr((x0 + x1) / 2, (x0 + x1) / 2 * lift + .016, (z0 + z1) / 2 + .012), fr(x1, x1 * lift * 1.25 + .012, z1)], 3), .05 * s, .008 * s, (0, 0, 1) if t < .5 else (1, 0, 0), QUILL if i % 2 == 0 else QUILD, n=4, step=7)
    for i in range(4):
        t = i / 3
        a = -.2 - t * 1.0
        feather(m, fr(.03, .02, .012 - .008 * t), fr(.03 + (.115 - .03 * t) * cos(a), .03 + .1 * lift, .012 + (.115 - .03 * t) * sin(a)), .042 * s, GOLDF if i % 2 else RGOLD, th=.006 * s, bow=.005)
    # the leading edge
    m.tube(curve([fr(-.01, .0, .012), fr(.05, .035, .022), fr(.11, .055, .012), fr(.15, .068, -.006)], 3), .0095 * s, RGOLD, n=8, r2=.003 * s)
    m.ball(*fr(-.004, .006, .008), .021 * s, RGOLD, sub=2, s=(.8, 1, 1))


def firehead(m, s=1.):
    """Crest, eyes and the upper half of the bill. The middle of the skull at 0,0,0, looking along Z"""
    with m.at(s=s):
        m.prism(line([(.014, -.002), (.018, .012), (.036, .009), (.054, -.003), (.0615, -.019), (.051, -.0125), (.034, -.007), (.016, -.008)], 2), .0165, GOLDF, axis="x", bev=.006)
        m.ball(0, .0035, -.003, .0255, CRIM, sub=2, s=(.95, .98, 1.02))
        for k in (-1, 1):
            m.lathe(k * .0225, .008, .009, [(0, -.004), (.0105, -.002), (.0095, .003), (0, .003)] if k > 0 else [(0, -.003), (.0095, -.003), (.0105, .002), (0, .004)], GOLDF, n=12, axis="x")
            m.ball(k * .0248, .008, .0095, .0065, AMBER, sub=1)
            m.ball(k * .03, .008, .0112, .003, IRONK, sub=1)
        for i, (L, a) in enumerate(((.085, .75), (.1, 1.12), (.08, 1.55))):
            tongue(m, curve([(0, .015, -.004 - .008 * (i == 0)), (0, .02 + L * .5 * sin(a), -.012 - L * .55 * cos(a)), (0, .022 + L * 1.05 * sin(a + .1), -.004 - L * cos(a) * .8)], 4), .02, .008, (0, .3, 1), [(.35, FL1), (.7, FL2), (1, FL4)], n=5, step=6)


@fused("burner+flock", muzzle=[0, .25, .42], junk=[[.058, -.02, .2], [-.058, -.02, .2], [0, -.03, -.1]], L=dict(p=[.02, -.048, .13]), line="#ff8a30", mag=[.1, .03, .14], off=[.17, -.03, .06], act=[.05, .14, .02], load=[-.04, -.33, .36, .35, .12, 0],
       flash=dict(kind="bloom", col="#ffa040", size=.6), fx=[dict(kind="flame", at=[0, .25, .37], when="fire", col="#ffb040", n=6), dict(kind="ember", at=[0, .1, .13], when="always", col="#ff8a30", n=3), dict(kind="glow", at=[0, .05, .13], when="always", col="#ff6a20", n=4), dict(kind="flame", at=[0, .3, -.03], when="hot", col="#ff9030", n=3)])
def firebirds(g):
    b = g.body
    CZ = .125
    # the brazier: a pierced bowl on a stout foot, gold on its lip
    b.lathe(0, -.036, CZ, [(0, 0), (.03, .0), (.035, .006), (.03, .013), (.046, .02), (.078, .036), (.098, .06), (.104, .084), (.112, .09), (.112, .098), (.104, .1), (.094, .086), (.0, .06)], IRONT, n=22, soft=45)
    for y, r in ((.0935, .1125), (.034, .0745)):
        b.torus(0, -.036 + y, CZ, r, .0044, GOLDF, n=22, k=4)
    for i in range(10):  # openings where the coals show
        a = 2 * PI * (i + .5) / 10
        d = Vector((sin(a), 0, cos(a)))
        p = Vector((0, .013, CZ)) + d * .0925
        o = (d * .75 - Y * .5).normalized()
        with aim(b, p - o * .004, p + o * .004):
            b.lathe(0, 0, 0, [(.0145, .0), (.0145, .0035), (.0105, .005)], GOLDF, n=9)
            b.lathe(0, 0, 0, [(.0112, .0042), (0, .0036)], COALH, n=9)
    rnd = random.Random(3)
    for i in range(12):
        a, r = i * 2.4, .086 * math.sqrt((i + .6) / 12)
        b.ball(r * sin(a), .036 + .01 * rnd.random(), CZ + r * cos(a), .016 + .007 * rnd.random(), COALH if i % 3 == 0 else COALB, sub=1, bump=.35)
    # from the foot of it back to the hand
    def frame(t):
        loft(t, [(0, -.03, .165, .022, .008), (0, -.031, .12, .032, .013), (0, -.026, .06, .026, .016), (0, -.02, .0, .019, .02), (0, -.012, -.05, .018, .022), (0, .004, -.095, .015, .017), (0, .03, -.118, .012, .013), (0, .052, -.105, .009, .009), (0, .05, -.085, .006, .006)], IRONT, n=14, p=2.2, step=4)
        t.prism([(-.07, -.01), (-.012, -.01), (-.012, -.036), (-.06, -.036)], .032, IRONT, axis="x", bev=.006)
    cast(b, IRONT, frame, voxel=.0042, smooth=5, tris=620)
    b.ball(0, .049, -.083, .0095, GOLDF, sub=1)
    # grip: black, wound with a gold thread
    G = [(0, -.012, -.036, .0165, .0215), (0, -.045, -.045, .0185, .023), (0, -.085, -.056, .0165, .022), (0, -.118, -.065, .0185, .0245)]
    loft(b, G, IRONK, n=14, p=2.3, step=4)
    for i in range(6):
        y = -.038 - i * .0125
        with b.at(0, y, -.0435 + (y + .045) * .27, rx=.45 if i % 1 == 0 else 0):
            b.tube([(x, 0, z) for x, z in oval(.0188, .0245, 10, 2.3)], .0021, GOLDF, n=3, closed=True)
    b.lathe(0, -.129, -.067, [(0, -.012), (.012, -.01), (.022, -.002), (.024, .006), (.02, .012), (0, .012)], GOLDF, n=16)
    with b.at(0, 0, -.04):
        trigger(b, z=.047, y=-.02, mat=GOLDF, guard=IRONK, z1=.1, low=-.072)
    # the bird: breast forward, neck in one long curve
    H = Vector((0, .262, .318))
    def bird(t):
        loft(t, [(0, .098, .0, .016, .014), (0, .102, .035, .036, .032), (0, .106, .085, .053, .05), (0, .112, .14, .057, .057), (0, .125, .19, .048, .05), (0, .152, .228, .034, .037), (0, .19, .252, .0235, .026), (0, .228, .272, .0185, .02), (0, .254, .3, .0195, .0205)], RGOLD, n=16, p=2, step=4)
        t.ball(*H, .0245, RGOLD, sub=2, s=(.93, 1, 1.12))
    cast(b, RGOLD, bird, voxel=.0045, smooth=3, tris=760, soft=80)
    # hammered scales down the breast and the neck
    ax = curve([(0, .112, .14), (0, .125, .19), (0, .15, .23), (0, .182, .265), (0, .204, .297)], 1)
    for j, (c, d, r, n, L, mt) in enumerate((((0, .11, .115), (0, .1, 1), .0575, 9, .048, CRIMD), ((0, .115, .15), (0, .2, 1), .0575, 9, .046, CRIM), ((0, .127, .183), (0, .4, 1), .051, 8, .044, GOLDF), ((0, .147, .217), (0, .85, 1), .042, 7, .042, CRIM), ((0, .172, .24), (0, 1.3, 1), .031, 6, .038, GOLDF), ((0, .2, .256), (0, 1.7, 1), .0235, 6, .036, CRIM), ((0, .226, .272), (0, 1.3, 1), .02, 5, .032, GOLDF))):
        c, d = Vector(c), Vector(d).normalized()
        u = X.cross(d).normalized()
        for i in range(n):
            a = PI * .5 + (i - (n - 1) / 2) * (4.6 / n)
            o = X * cos(a) + u * sin(a)
            root = c + o * (r - .003) + d * .012
            tip = c + o * (r + .0035) - d * (L - .012)
            feather(b, root, tip, r * .82, mt, up=o, th=.004, bow=.003, shape=((0, .6), (.4, 1), (.8, .75)))
    with b.at(*H, rx=.12):
        firehead(b)
    # lower half of the bill, and the pilot light in it
    jaw = g.part("bill", tuple(H + Vector((0, -.008, .016))), dict(kind="open", axis="x", angle=.42, when="fire"))
    jaw.prism(line([(-.004, .001), (.002, -.009), (.02, -.0105), (.035, -.0075), (.02, -.001)], 2), .013, GOLDF, axis="x", bev=.004)
    b.lathe(0, H.y - .006, H.z + .012, [(.0065, 0), (.0065, .022), (.0045, .026), (0, .026)], FL4, n=8, axis="z")
    # wings
    for k in (-1, 1):
        w = g.part("wing%d" % (k > 0), (k * .046, .137, .135), dict(kind="swing", axis="z", angle=k * .55, time=.26, also=dict(kind="tick", axis="z", angle=k * .06, time=1.1)))
        with w.at(rx=.12):
            firewing(w, k)
    # the tail: two rows of flame, opened like a fan
    t = g.part("tail", (0, .1, .03), dict(kind="swing", axis="x", angle=-.3, time=.4, also=dict(kind="beat", size=.05)))
    for row, (n, L, sp, tilt, w0) in enumerate(((11, .3, 1.3, .5, .058), (5, .165, .8, .8, .054))):
        for i in range(n):
            q = (i - (n - 1) / 2) / ((n - 1) / 2)
            a = q * sp
            l = L * (1 - .16 * abs(q) ** 1.5) * (1 if i % 2 == 0 or row else .84)
            # the plane of the fan leans back, its edges come forward like a cup
            e = Vector((sin(a), cos(a) * cos(tilt), -cos(a) * sin(tilt)))
            nrm = Vector((0, sin(tilt), cos(tilt)))
            sd = e.cross(nrm).normalized()
            sw = (.02 if i % 2 else -.02) + q * .018
            p0 = e * .012 + nrm * .006 * row
            pts = curve([p0, e * l * .35 + nrm * (.004 + .006 * row + .03 * abs(q)) + sd * sw * .8, e * l * .7 + nrm * (.012 + .05 * abs(q)) - sd * sw * .5, e * l + nrm * (.034 + .055 * abs(q)) + sd * sw * .9], 4)
            tongue(t, pts, w0, .012, sd, HOT if row == 0 else [(.22, FL0), (.62, CRIM), (.85, FL1), (1, FL2)], n=4, step=9)
    t.ball(0, .0, .0, .026, RGOLD, sub=2, s=(1, .8, 1.1))
    # small flames licking round it out of the coals
    f = g.part("nest", (0, .042, CZ), dict(kind="beat", size=.16))
    for i in range(8):
        a = 2 * PI * (i + .5) / 8
        d = Vector((sin(a), 0, cos(a)))
        s_ = Vector((cos(a), 0, -sin(a)))
        L = (.07, .05, .06)[i % 3]
        tongue(f, curve([d * .076, d * .09 + Y * L * .45 + s_ * .008, d * .078 + Y * L * .8 - s_ * .004, d * .084 + Y * L * 1.12 + s_ * .004], 3), .03, .012, s_, [(.18, FL0), (.42, FL2), (.75, FL3), (1, FL4)], n=4, step=6)
    # the key in its back
    ky = g.part("key", (0, .158, .1), dict(kind="spin", axis="y", idle=.12, fire=1.6))
    ky.lathe(0, -.006, 0, [(.012, 0), (.011, .006), (.005, .009), (.005, .026), (0, .027)], GOLDF, n=10)
    for k in (-1, 1):
        ky.torus(k * .0135, .031, 0, .0125, .004, GOLDF, n=9, k=4, axis="z")
    # the ones that fly
    x = g.loose("x_bird")
    loft(x, [(0, .0, -.2, .02, .02), (0, .0, -.1, .075, .068), (0, .0, .03, .09, .085), (0, .01, .13, .066, .066), (0, .03, .2, .046, .048), (0, .04, .245, .052, .052), (0, .038, .285, .02, .02)], RGOLD, n=9, p=2, step=2, soft=80)
    for i in range(3):
        a = (i - 1) * .75
        feather(x, (.07 * sin(a), -.085 * cos(a) + .012, .13), (.08 * sin(a), -.09 * cos(a) + .008, -.06), .07, CRIM if i % 2 else GOLDF, up=(sin(a), -cos(a), 0), th=.008)
    with x.at(0, .042, .24):
        firehead(x, 2.1)
    for i in range(5):
        q = (i - 2) / 2
        L = .36 - .06 * abs(q)
        tongue(x, curve([(q * .02, .0, -.17), (q * .12 + .02 * (1 if i % 2 else -1), .02, -.17 - L * .5), (q * .24, .05, -.17 - L)], 4), .085, .018, X, HOT, n=4, step=6)
    windkey(x, 0, .085, .0, 2.3, GOLDF)
    w = g.loose("x_wing")
    with w.at(.075, .02, .06):
        firewing(w, 1, 1.45, .12)


# ================================================================ Night Owl: its wings are the bow, the bolt looks out between its ears
OW_S = M("4a5a72", .5, .05, edge="a4b6ce", vary=.08, scale=12)
OW_D = M("2c384c", .5, .08, edge="74889f", vary=.06, scale=12)
OW_G = M("9aa6b4", .55, 0, edge="e2e9ef", vary=.08, scale=12)
OW_C = M("f3e8cf", .55, 0, edge="ffffff", vary=.05, scale=12)
OW_T = M("d8bd94", .55, 0, edge="fff0d4", vary=.06, scale=12)
OWLEY = Mat("ffab1a", .04, 0, glow=.75, wear=0, dirt=0, rust=0, vary=.06, scale=30)
OWLEZ = Mat("ff7a10", .04, 0, glow=.5, wear=0, dirt=0, rust=0, vary=.06)
PUPIL = Mat("0c0d12", .04, .1, wear=0, dirt=0, rust=0, vary=0)
HORN = M("e6a83c", .26, .35, edge="fff0ba", vary=.04)
SLATE = M("39465c", .34, .35, edge="a2b8d4", vary=.05)
SILV = M("cfd6dc", .26, .5, edge="ffffff", vary=.03)
YARN = M("fff6e0", .7, 0, vary=.03)

BAR_P = [(.2, OW_G), (.36, OW_S), (.5, OW_C), (.68, OW_S), (.82, OW_C), (1, OW_D)]
BAR_S = [(.35, OW_G), (.55, OW_S), (.75, OW_C), (1, OW_S)]


def owlwing(m, k, s=1., rise=.1, fine=True):
    """A soft broad wing with its shoulder at 0,0,0: a bowed limb in front, three rows of feathers behind it"""
    f = lambda x, y, z: (k * x * s, (y + x * rise) * s, z * s)
    L = [(-.012, .0, -.004), (.05, .01, .018), (.12, .016, .02), (.19, .014, .0), (.255, .006, -.045), (.292, .0, -.09)]
    P = curve(L, 3)
    at = lambda t: P[min(len(P) - 1, int(t * (len(P) - 1) + .5))]
    n1 = 8
    for i in range(n1):  # the long ones at the end of the wing
        t = i / (n1 - 1)
        p = Vector(at(1 - t * .62))
        a = -.32 - t * 1.3
        l = .142 + .048 * sin(PI * min(1, t * 1.1))
        e = p + Vector((cos(a) * l, -.012 - .003 * i, sin(a) * l))
        mid = (p + e) / 2 + Vector((0, .01, 0))
        tongue(m, curve([f(*p), f(*mid), f(*e)], 2), .052 * s, .006 * s, (k * -sin(a), 0, cos(a)), BAR_P, body=((0, .5), (.3, .9), (.75, 1), (.93, .75), (1, 0)), n=4, step=6)
    for i in range(5):
        t = i / 4
        p = Vector(at(.36 - t * .33))
        a = -1.42 - t * .22
        l = .182 - .022 * t
        e = p + Vector((cos(a) * l, -.02, sin(a) * l))
        tongue(m, curve([f(*p), f(*((p + e) / 2 + Vector((0, .01, 0)))), f(*e)], 2), .052 * s, .006 * s, (k * -sin(a), 0, cos(a)), BAR_S, body=((0, .5), (.3, .9), (.75, 1), (.93, .75), (1, 0)), n=4, step=4)
    if s:
        for row, (n, l, w, mt, up_) in enumerate(((8, .088, .052, OW_S, .007), (6, .05, .05, OW_G, .0115))[:2 if fine else 1]):
            for i in range(n):
                t = i / (n - 1)
                p = Vector(at(.96 - t * .92))
                a = -.55 - t * 1.05 - .1 * row
                e = p + Vector((cos(a) * l, up_ - .008, sin(a) * l))
                feather(m, f(p.x, p.y + up_ * .8, p.z), f(*e), w * s, mt, up=Y, th=.005 * s, bow=.004 * s, shape=((0, .6), (.45, 1), (.85, .75)))
    strap(m, [f(x, y + .003, z) for x, y, z in P], keys((0, .03 * s), (.4, .024 * s), (1, .0125 * s)), keys((0, .02 * s), (.5, .016 * s), (1, .011 * s)), SLATE if fine else OW_S, side=Y, k=8, sq=.8)


def owlface(m, s=1., eyes=True, n=14):
    """Two round dishes, a brow that runs up into the ears, a bill. The middle of the skull at 0,0,0, looking along Z"""
    with m.at(s=s):
        for k in (-1, 1):
            with m.at(k * .0345, .0, .043, ry=k * .3, rx=.02):
                m.lathe(0, 0, 0, [(.034, -.022), (.0465, -.006), (.0475, .001), (.044, .0045)], OW_D, n=n, axis="z")
                m.lathe(0, 0, 0, [(.0445, .0044), (.038, .001), (.03, -.001)], OW_C, n=n, axis="z")
                m.lathe(0, 0, 0, [(.0305, -.0008), (.0235, .0005)], OW_T, n=n, axis="z")
                m.lathe(0, 0, 0, [(.0245, -.004), (.0258, .004), (.0235, .0075), (.0208, .0065), (.0205, -.002)], HORN, n=n, axis="z")
                if eyes:
                    m.ball(0, 0, -.002, .0205, OWLEY, sub=2)
                    m.lathe(0, 0, .0165, [(.0115, -.001), (.0095, .0024), (0, .0032)], PUPIL, n=12, axis="z")
            # brow and ear
            tongue(m, curve([(k * .003, -.004, .063), (k * .018, .034, .061), (k * .05, .064, .04), (k * .083, .106, .006)], 4), .03, .015, (k * .6, -.5, .5), [(.35, OW_C), (.75, OW_G), (1, OW_D)], body=((0, .3), (.3, .75), (.6, 1), (.8, .7), (1, 0)), n=5 if eyes is False else 4, step=7)
            if eyes is False:
                tongue(m, curve([(k * .03, .036, .038), (k * .052, .066, .022), (k * .068, .088, -.004)], 3), .026, .012, (k * .6, -.5, .5), [(1, OW_C)], n=4, step=4)
        # bill
        side_loft(m, line([(.052, .008), (.066, .0), (.069, -.014), (.062, -.03)], 3), oval(.0095, .008, 8), HORN, size=lambda t: (.7 + .6 * t if t < .4 else max(.05, .94 - (t - .4) * 1.5), .8 if t < .5 else max(.12, 1.2 - t * 1.05)))


def talon(m, x, y, z, k):
    """A foot that holds something round, 0,0 is its middle line"""
    for a in (-.45, .15, .75):
        d = Vector((sin(a) * .3, 0, cos(a * .6)))
        z0 = z + (a - .15) * .03
        m.tube(curve([(x, y + .024, z0), (x + k * .02, y + .012, z0 + a * .004), (x + k * .024, y - .006, z0 + a * .008), (x + k * .013, y - .02, z0 + a * .01)], 1), .0062, HORN, n=6, r2=.0045)
        m.rod((x + k * .0145, y - .018, z0 + a * .0098), (x - k * .003, y - .0265, z0 + a * .011), .0046, PUPIL, 5, r2=.0008)


@fused("crossbow+flock", muzzle=[0, .066, .5], sight=[0, .112, .02], butt=[0, .0, -.335], junk=[[.05, .0, .02], [-.05, .0, .02], [0, -.05, .1]], L=dict(p=[0, -.052, .165]), line="#cfe0ff", mag=[.02, .1, .22], off=[.12, .1, -.05], act=[0, .085, .24], back=[0, .085, .05],
       flash=dict(kind="ring", col="#dfe9ff", size=.35), fx=[dict(kind="glow", at=[.036, .0, .43], when="always", col="#ffb030", n=3), dict(kind="glow", at=[-.036, .0, .43], when="always", col="#ffb030", n=3), dict(kind="frost", at=[0, .05, .2], when="fire", col="#e9eef6", n=3)])
def night_owl(g):
    b = g.body
    HD = Vector((0, -.007, .362))
    FS, RISE = 1.14, .17
    # one long bird: neck of the stock, back, breast
    def body(t):
        loft(t, [(0, .0, -.225, .018, .024), (0, -.002, -.16, .0175, .023), (0, .0, -.09, .02, .026), (0, .004, -.03, .024, .032), (0, .004, .04, .031, .038), (0, .0, .12, .046, .05), (0, -.003, .2, .061, .056), (0, -.004, .28, .062, .055), (0, -.003, .335, .058, .052)], OW_S, n=18, p=2.2, step=4)
        t.ball(HD.x, HD.y + .002, HD.z - .004, .067, OW_S, sub=3, s=(1.14, .93, .88))
        t.prism([(-.055, -.02), (.012, -.02), (.02, -.045), (-.045, -.045)], .034, OW_S, axis="x", bev=.006)
    cast(b, OW_S, body, voxel=.0046, smooth=5, tris=900, soft=80)
    # grip: gray suede between two horn rings
    loft(b, [(0, -.022, -.016, .0155, .021), (0, -.05, -.023, .0175, .0225), (0, -.085, -.034, .0165, .022), (0, -.118, -.046, .019, .025)], OW_D, n=14, p=2.3, step=3)
    for y, z, q in ((-.034, -.018, 1.08), (-.112, -.0435, 1.12)):
        with b.at(0, y, z, rx=.3):
            b.prism([(x * q, zz * q) for x, zz in oval(.0172, .0225, 12, 2.3)[::-1]], .006, HORN, axis="y", bev=.0012)
    for i in range(2):
        y = -.06 - i * .022
        with b.at(0, y, -.0235 + (y + .05) * .31, rx=.3):
            b.prism([(x * 1.045, zz * 1.045) for x, zz in oval(.0172, .0225, 12, 2.3)[::-1]], .0035, OW_G, axis="y", bev=0)
    b.lathe(0, -.128, -.049, [(0, -.004), (.012, -.003), (.0215, .003), (.0215, .009), (.017, .012), (0, .012)], HORN, n=14)
    with b.at(0, 0, -.02):
        trigger(b, z=.05, y=-.024, mat=HORN, guard=SLATE, z1=.105, low=-.078)
    # the tail is the butt: feathers laid over each other like slates on a ridge
    for row, (n, z0, L, w) in enumerate(((7, -.165, .172, .05), (6, -.135, .115, .044))):
        for i in range(n):
            q = (i - (n - 1) / 2) / ((n - 1) / 2)
            a = q * 1.75
            o = Vector((sin(a), cos(a), 0))
            r0, r1 = .02 + .002 * row, .05 + .012 * abs(q) - .004 * row
            p0 = Vector((o.x * r0, -.002 + o.y * r0, z0))
            p1 = Vector((o.x * r1 * .95, -.006 + o.y * r1 * 1.0 - .016 * abs(q), z0 - L + .012 * abs(q)))
            sd = Vector((cos(a), -sin(a), 0))
            if row == 0:
                tongue(b, [p0, (p0 + p1) / 2 + o * .006, p1], w, .007, sd, BAR_P, body=((0, .5), (.3, .9), (.8, 1), (.95, .75), (1, 0)), n=4, step=7)
            else:
                feather(b, p0, p1, w, (OW_G, OW_S)[(i + row) % 2] if row == 1 else (OW_D, OW_T)[i % 2], up=o, th=.005, bow=.004, shape=((0, .55), (.45, 1), (.85, .75)))
    b.lathe(0, -.002, -.33, [(0, 0), (.024, .001), (.03, .008), (.028, .03), (.02, .05)], SLATE, n=16, axis="z")
    # scales of the breast and flanks
    for j, (z, y, rx, ry, n) in enumerate(((.12, .0, .0475, .0515, 6), (.178, -.0025, .0595, .0565, 7), (.236, -.004, .063, .0565, 7), (.292, -.003, .0605, .053, 7))):
        for i in range(n):
            a = PI / 2 + (i - (n - 1) / 2) * (3.7 / n)
            o = Vector((cos(a), -sin(a), 0))
            p = Vector((o.x * rx, y + o.y * ry, z + .012))
            feather(b, p - o * .003, p + o * .0035 - Z * .056, .052, (OW_C, OW_T, OW_G)[(i + j) % 3 if abs(i - (n - 1) / 2) > 1 else 0 if j % 2 else 1], up=o, th=.005, bow=.003, shape=((0, .6), (.5, 1), (.85, .7)))
    # the track along its back and over its brow
    b.prism([(-.01, .03), (.31, .042), (.36, .05), (.4, .0525), (.405, .057), (.395, .0595), (-.01, .0595), (-.016, .05)], .02, SLATE, axis="x", bev=.003)
    for k in (-1, 1):
        b.box(k * .0085, .0585, .19, .004, .005, .41, SILV, bev=.001)
    # nut and its cover
    b.box(0, .05, .012, .03, .02, .045, SLATE, bev=.005)
    b.lathe(-.018, .064, .022, [(.0, 0), (.0085, .001), (.0095, .004), (.0095, .032), (.0085, .035), (0, .036)], HORN, n=12, axis="x")
    # shoulders
    for k in (-1, 1):
        boss(b, k * .048, .016, .275, [(.026, -.004), (.026, .006), (.02, .012), (.008, .013), (0, .012)], SLATE, k, n=16)
        with b.at(k * .0, 0, 0):
            screw(b, (k * .061, .016, .275), (k, 0, 0), .0075, HORN)
    # face
    with b.at(*HD):
        owlface(b, FS, eyes=False)
    for k in (-1, 1):
        E = Matrix.Rotation(k * .3, 3, "Y") @ Vector((0, 0, -.002 * FS)) + HD + Vector((k * .0345, 0, .043)) * FS
        e = g.part("eye%d" % (k > 0), tuple(E), dict(kind="tick", axis="y", angle=.28, time=1.0))
        with e.at(ry=k * .3, s=FS):
            e.ball(0, 0, 0, .0205, OWLEY, sub=2)
            for i in range(7):
                a = 2 * PI * i / 7
                e.rod((.009 * sin(a), .009 * cos(a), .0184), (.0155 * sin(a), .0155 * cos(a), .0137), .0011, OWLEZ, 3)
            e.lathe(0, 0, .0163, [(.0112, 0), (.0095, .003), (.004, .0045), (0, .0047)], PUPIL, n=14, axis="z")
            e.ball(.0045, .0055, .0196, .0024, SILV, sub=1)
        # lids of thin metal that blink on the shot
        l = g.part("lid%d" % (k > 0), tuple(E), dict(kind="swing", axis=[round(cos(k * .3), 4), 0, round(-sin(k * .3), 4)], angle=1.35, time=.34))
        with l.at(ry=k * .3, rx=-.5, s=FS):
            R, N = .0222, 6
            rows = []
            for i in range(5):
                q = -.05 + i * (PI / 2 + .1) / 4
                rows.append([(R * cos(PI * j / N), R * sin(PI * j / N) * sin(q), R * sin(PI * j / N) * cos(q)) for j in range(N + 1)])
            vs = [p for r in rows for p in r] + [tuple(Vector(p) * .94) for r in rows for p in r]
            K = (N + 1) * 5
            fs = []
            for i in range(4):
                for j in range(N):
                    a_ = i * (N + 1) + j
                    fs += [(a_, a_ + 1, a_ + N + 2, a_ + N + 1), (K + a_, K + a_ + N + 1, K + a_ + N + 2, K + a_ + 1)]
            for j in range(N):
                fs += [(j, K + j, K + j + 1, j + 1), (4 * (N + 1) + j, 4 * (N + 1) + j + 1, K + 4 * (N + 1) + j + 1, K + 4 * (N + 1) + j)]
            bm = bmesh.new()
            v_ = [bm.verts.new(p) for p in vs]
            for q in fs:
                bm.faces.new([v_[i] for i in q])
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            Model._bevel(bm, 0)
            l.add(bm, OW_G, None, 40)
    # wings: the two halves of the bow
    SH = (.052, .016, .275)
    tip = lambda k: Vector((k * (SH[0] + .292), SH[1] + .292 * RISE, SH[2] - .09))
    for k in (-1, 1):
        w = g.part("wing%d" % (k > 0), (k * SH[0], SH[1], SH[2]), dict(kind="swing", axis="y", angle=-k * .17, time=.36))
        owlwing(w, k, rise=RISE)
        q = tip(k) - Vector((k * SH[0], SH[1], SH[2]))
        w.ball(*q, .0105, HORN, sub=1)
        w.torus(q.x, q.y, q.z, .0095, .003, HORN, n=10, k=4)
    s = g.part("string", (0, .066, .03), dict(kind="slide", by=[0, 0, .05], back=.36))
    for k in (-1, 1):
        s.rod(tuple(tip(k) - Vector((0, .066, .03))), (0, 0, 0), .0026, YARN, 5)
    s.cyl(-.016, 0, 0, .0042, .032, HORN, n=8, axis="x")
    # the bolt: ash shaft, three owl feathers, a silver point
    a = g.part("bolt", (0, .066, .1), dict(kind="slide", by=[0, 0, .24], back=.42, also=dict(kind="drop", by=[0, .06, .1])))
    a.lathe(0, 0, 0, [(0, -.062), (.0045, -.061), (.0045, .3)], OW_T, n=8, axis="z")
    a.lathe(0, 0, 0, [(.0045, .296), (.0072, .3), (.0072, .312), (.0052, .316), (.0125, .334), (.0085, .356), (0, .384)], SILV, n=8, axis="z")
    fletch(a, -.055, .07, .017, .004, OW_C, turn=0)
    # what it carries in its feet: the next three
    for i, (x, y) in enumerate(((-.012, -.084), (.012, -.084), (0, -.0995))):
        b.lathe(x, y, 0, [(0, .17), (.0045, .171), (.0045, .375), (.0095, .388), (.006, .404), (0, .424)], (OW_T, OW_T, OW_C)[i], n=5, axis="z")
        b.lathe(x, y, 0, [(.0047, .374), (.0102, .388), (.0065, .405), (0, .426)], SILV, n=6, axis="z")
        for q in (1.05, -1.05):
            feather(b, (x + .003 * sin(q), y + .003 * cos(q), .218), (x + .013 * sin(q), y + .013 * cos(q), .168), .011, OW_S, up=(cos(q), -sin(q), 0), th=.0016, shape=((0, .6), (.6, 1)))
    for k in (-1, 1):
        loft(b, [(k * .026, -.04, .268, .017, .02), (k * .022, -.056, .276, .012, .014), (k * .014, -.07, .286, .008, .009)], OW_C, n=10, p=2, step=3)
        talon(b, k * .008, -.09, .286, k)
    # the key in its side
    ky = g.part("key", (.052, -.004, .085), dict(kind="step", axis="x", angle=1.57, time=.35))
    ky.lathe(-.012, 0, 0, [(.0135, 0), (.0135, .004), (.006, .007), (.006, .022), (0, .023)], HORN, n=12, axis="x")
    for k in (-1, 1):
        ky.torus(.021, k * .0145, 0, .0135, .0044, HORN, n=10, k=4, axis="z")
    # the owls that follow
    x = g.loose("x_bird")
    loft(x, [(0, .0, -.19, .045, .012), (0, .0, -.1, .07, .05), (0, .0, .02, .1, .085), (0, .01, .12, .092, .082), (0, .02, .2, .07, .065)], OW_S, n=9, p=2, step=2, soft=80)
    x.ball(0, .025, .2, .095, OW_S, sub=2, s=(1.1, .9, .8))
    with x.at(0, .022, .2):
        owlface(x, 1.62, n=8)
    for i in range(3):
        q = i - 1
        feather(x, (q * .04, .004, -.12), (q * .09, .0, -.32 + .02 * abs(q)), .09, OW_C if i % 2 else OW_G, th=.009)
    x.cyl(0, .08, .02, .012, .07, HORN, n=6)
    for k in (-1, 1):
        x.torus(0, .165, .02 + k * .029, .027, .0085, HORN, n=8, k=4, axis="x")
    w = g.loose("x_wing")
    with w.at(.09, .02, .1):
        owlwing(w, 1, 1.05, .05, fine=False)
