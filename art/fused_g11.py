"""Five guns that let birds out: a cuckoo clock, a cage for a shield, a nest sewn from two leaves, a falconer's gauntlet and a bough hung with woven nests."""
from fuse_lib import *

VOID = Mat("15161c", .9, wear=0, dirt=0, vary=0)


def lin(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def smoothed(st, k):
    """Stations of any length with k steps between each two, on a smooth line"""
    out, n = [], len(st[0])
    for i in range(len(st) - 1):
        a, b, c, d = st[max(0, i - 1)], st[i], st[i + 1], st[min(len(st) - 1, i + 2)]
        for j in range(k):
            t = j / k
            out.append([.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in range(n)])
    return out + [list(st[-1])]


def painted(m, rows, pick, soft=60, caps=True):
    """Rings of points joined into one skin. pick(i, j): the surface of the patch between ring i and i + 1, at place j of the ring"""
    k, n = len(rows[0]), len(rows)
    vs = [tuple(p) for r in rows for p in r]
    by = {}
    for i in range(n - 1):
        for j in range(k):
            by.setdefault(id(pick(i, j)), (pick(i, j), []))[1].append((i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j))
    if caps:
        for i, f in ((0, tuple(range(k))[::-1]), (n - 2, tuple(range((n - 1) * k, n * k)))):
            by[id(pick(i, 0))][1].append(f)
    # which way is out
    vol = sum(Vector(vs[f[0]]).dot(Vector(vs[f[a]]).cross(Vector(vs[f[a + 1]]))) for _, fs in by.values() for f in fs for a in range(1, len(f) - 1))
    for mat, fs in by.values():
        used = sorted({q for f in fs for q in f})
        at = {q: i for i, q in enumerate(used)}
        m.faces([vs[q] for q in used], [tuple(at[q] for q in (f if vol > 0 else f[::-1])) for f in fs], mat, soft=soft)


def birdrows(st, n=10, k=2):
    """st: (z, y, half width, up, down) from tail to beak. Place 0 of a ring is its left side, then up"""
    rows = []
    for z, y, w, u, d in smoothed(st, k):
        rows.append([(w * cos(2 * PI * (j + .5) / n), y + (u if sin(2 * PI * (j + .5) / n) > 0 else d) * sin(2 * PI * (j + .5) / n), z) for j in range(n)])
    return rows


def slab(m, pts, th, mat, bow=0, soft=30):
    """A thin feather, leaf or blade: outline [(x, z)...] lying flat, th thick, bowed up by bow at its middle"""
    n = len(pts)
    cx, cz = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    A = [(x, 0, z) for x, z in pts] + [(cx, bow + th / 2, cz)]
    B = [(x, 0, z) for x, z in pts] + [(cx, bow - th / 2, cz)]
    vs = [(x, y + th / 2 * (i < n), z) for i, (x, y, z) in enumerate(A)] + [(x, y - th / 2 * (i < n), z) for i, (x, y, z) in enumerate(B)]
    N = n + 1
    fs = [(i, (i + 1) % n, n) for i in range(n)] + [(N + i, N + (i + 1) % n, N + n) for i in range(n)] + [(i, (i + 1) % n, N + (i + 1) % n, N + i) for i in range(n)]
    solid(m, vs, fs, mat, soft)


def facing(p, along, out):
    """A frame at p: Z runs along, Y looks out"""
    a = Vector(along).normalized()
    o = Vector(out)
    o = (o - a * o.dot(a)).normalized()
    x = o.cross(a)
    return Matrix.Translation(p) @ Matrix((x, o, a)).transposed().to_4x4()


@contextmanager
def standing(m, p, along, out):
    m.stack.append(m.stack[-1] @ facing(p, along, out))
    try:
        yield
    finally:
        m.stack.pop()


def eye(m, x, y, z, r, iris, s=1, n=9):
    """A glass eye that looks out to one side"""
    boss(m, x, y, z, [(r, -r * .5), (r, 0), (r * .72, r * .32), (0, r * .42)], iris, s=s, n=n)
    boss(m, x + s * r * .2, y, z, [(r * .62, 0), (r * .5, r * .3), (0, r * .42)], EYEK, s=s, n=n - 1)


EYEK = Mat("14141a", .15, wear=0, dirt=0, vary=0)

# ================================================================ Cuckoo Clock: the bird jumps out on the hour, and the hand moves on one hour with every shot
SPRUCE = M("8a5a38", .55, 0, vary=.2, scale=10, streak=.25, edge="c8945e")
SPRUCED = M("50342a", .6, 0, vary=.18, scale=10, streak=.2, edge="7d5a42")
MOSSC = M("7da03a", .5, 0, vary=.14, scale=14, edge="cfe08a")
MOSSD = M("4f7a34", .55, 0, vary=.14, scale=14, edge="a4c870")
IVORYC = M("f3e8cd", .4, 0, vary=.04, edge="fffdf2")
SHING = M("a8543a", .6, 0, vary=.28, scale=16, edge="d08c68")
SHINGD = M("8c4030", .6, 0, vary=.28, scale=16, edge="c87e60")
HORNC = M("e2cda4", .45, 0, vary=.2, scale=14, streak=.3, edge="fff2d4")
HORND = M("8a6846", .6, 0, vary=.2, scale=14, edge="c4a27a")
CONEC = M("8c5a34", .6, 0, vary=.2, scale=20, edge="dca268")
CHAINB = M("e0b050", .34, .55, edge="ffe9ac")
BERRY = M("d8352c", .3, 0, edge="ff9a86")
SLATEB = M("5d7f9c", .42, .1, vary=.05, edge="b6d2e6")
SLATEN = M("35506c", .45, .1, vary=.05, edge="86a6c2")
BARW = M("f4efe2", .45, 0, vary=.03, edge="ffffff")
BEAKY = M("f2b02e", .35, .1, edge="ffe49a")
GAPE = M("e0453a", .5, 0)

VINE = [(0, -.06), (.17, -.1), (.42, .02), (.3, .17), (.55, .36), (.33, .47), (.36, .72), (.14, .7), (0, 1)]


def vine(m, p, along, out, L, mat, w=1., h=.17, t=.006):
    """A carved leaf with five points and a raised rib"""
    half = VINE
    o = [(x * w, z) for x, z in half] + [(-x * w, z) for x, z in half[::-1][1:-1]]
    n = len(o)
    vs = [(x * L, (.0 if i % 2 else .03 * L), z * L) for i, (x, z) in enumerate(o)] + [(0, h * L, .2 * L), (0, h * L * .9, .58 * L)]
    vs += [(0, -t - .02 * L, .36 * L)]
    A, B = n, n + 1
    N = n + 2
    f = []
    for i in range(n):
        j = (i + 1) % n
        za = (o[i][1] + o[j][1]) / 2
        f.append((i, j, A if za < .42 else B))
        f.append((i, j, N))
    # the two ribs' ends meet on the leaf's side
    q = [i for i in range(n) if (o[i][1] + o[(i + 1) % n][1]) / 2 < .42]
    r = [i for i in range(n) if i not in q]
    f += [(r[0], A, B), ((r[-1] + 1) % n, A, B)]
    with standing(m, p, along, out):
        solid(m, vs, f, mat, 24)


def pinecone(m, L, r, mat, rows=7, n=7, core=None):
    """Hangs from 0,0,0, its tip down"""
    prof = lambda t: r * math.sin(PI * min(1, .16 + t * .80)) ** .7 * (1 - .12 * t)
    m.lathe(0, 0, 0, [(0, -L)] + [(prof(1 - i / 6) * .74, -L * (1 - i / 6)) for i in range(1, 6)] + [(r * .3, 0)], core or SPRUCED, n=8)
    for i in range(rows):
        t = .06 + .84 * i / (rows - 1)
        R, y, h = prof(t), -L * t, L / rows * 1.55
        for j in range(n):
            a = 2 * PI * (j + .5 * (i % 2)) / n
            d, s = Vector((sin(a), 0, cos(a))), Vector((cos(a), 0, -sin(a)))
            w = R * 2 * PI / n * .56
            p = d * R * .66 + Y * y
            q = d * R * 1.06 + Y * (y - h * .72)
            v = [p + s * w * .7, p - s * w * .7, q - s * w * .8, q + s * w * .8, d * R * .98 + Y * (y - h), d * R * .6 + Y * (y - h * .8)]
            m.faces([tuple(e) for e in v], [(0, 3, 2, 1), (3, 4, 2), (3, 5, 4), (4, 5, 2), (0, 5, 3), (1, 2, 5)], mat, soft=20)


def chainlet(m, a, b, n, r, mat, w=.0062):
    """Fine chain from a to b"""
    a, b = Vector(a), Vector(b)
    L = (b - a).length / n
    for i in range(n):
        with aim(m, a + (b - a) * (i + .5) / n, b + (b - a), roll=PI / 2 * (i % 2)):
            m.tube([(w * .6 * cos(q), L * .66 * sin(q), 0) for q in lin(0, 2 * PI, 7)[:-1]], r, mat, n=3, closed=True)


CKZ, CKY = .16, .108


def cuckoo(m, s=1., n=10):
    """Slate blue above, barred below, its beak open in the middle of the word"""
    with m.at(s=s):
        R = birdrows([(-.075, .010, .010, .006, .006), (-.045, .006, .021, .017, .016), (-.010, .0, .029, .025, .027), (.022, .006, .026, .024, .026), (.045, .020, .0205, .019, .021), (.062, .024, .021, .0185, .019), (.078, .022, .014, .012, .013), (.085, .021, .006, .005, .005)], n)
        hb = n // 2
        painted(m, R, lambda i, j: SLATEB if j < hb - 1 or i > 9 else (BARW if i % 2 else SLATEN))
        for y0, a, mt in ((.024, -.30, BEAKY), (.017, .34, BEAKY)):
            with m.at(0, y0, .078, rx=a):
                m.lathe(0, 0, 0, [(.0085, 0), (.006, .012), (0, .03)], mt, n=6, axis="z")
        m.ball(0, .0205, .082, .0062, GAPE, sub=1)
        for k in (1, -1):
            eye(m, k * .0185, .031, .064, .0058, BEAKY, s=k)
            # folded wing with two long feathers
            with m.at(k * .0245, .016, -.006, rz=-k * 1.0, ry=k * .1):
                slab(m, [(-.014, .03), (.012, .032), (.018, .01), (.012, -.03), (.004, -.062), (-.004, -.075), (-.012, -.04), (-.018, .005)], .004, SLATEN, bow=.005)
        for k in (-1, 0, 1):
            with m.at(0, .012, -.07, ry=PI + k * .2, rx=-.12 - .05 * (k == 0)):
                slab(m, [(-.007, 0), (.007, 0), (.0095, .045), (.006, .058), (-.006, .058), (-.0095, .045)], .003, SLATEN if k else SLATEB, bow=.001)
                m.box(0, -.0005, .052, .012, .0035, .006, BARW, bev=0)


@fused("flock+thumper", muzzle=[0, .085, .52], L=dict(p=[0, -.1, .235], n=[-.98, .06, -.1], d=[-.12, .05, 1]), mag=[.05, .07, .3], off=[.14, .05, .1], act=[.03, .01, -.15], junk=[[.045, .0, .03], [-.045, .0, .03], [0, .03, -.04]],
       flash=dict(kind="ring", col="#fff0c0", size=.6), fx=[dict(kind="smoke", at=[0, .09, .31], when="fire", col="#e8dcc4", n=3), dict(kind="spark", at=[0, .1, .42], when="fire", col="#ffe08a", n=5), dict(kind="glow", at=[0, .09, .27], when="hot", col="#ffb050", n=4)])
def cuckoo_clock(g):
    b = g.body
    z0, z1, W, top, apex = CKZ - .1, CKZ + .1, .058, .15, .238
    gable = [(z0, .014), (z1, .014), (z1, top), (CKZ, apex), (z0, top)]
    cut(b, SPRUCE, lambda t: t.prism(gable, W * 2, SPRUCE, axis="x", bev=0), lambda t: t.prism(line([(-.036, .036), (.036, .036), (.036, .105), (.0, .134), (-.036, .105)], 1), .09, SPRUCE, z=z1, axis="z", bev=0), bev=.003)
    b.box(0, .032, z1 - .046, .08, .106, .004, VOID, bev=0)
    # sill and a turned molding round the foot
    side = [(-.008, .0), (.008, .0), (.012, .007), (.006, .018), (-.006, .018), (-.012, .007)]
    b.box(0, .000, CKZ, W * 2 + .024, .012, .226, SPRUCED, bev=.004)
    b.box(0, .012, CKZ, W * 2 + .010, .008, .212, MOSSD, bev=.003)
    for s in (1, -1):
        for z in (z0 + .009, z1 - .009):  # corner posts like twisted twigs
            b.tube([(s * (W + .002) + .003 * cos(q * 1.3), .02 + .128 * i / 8, z + .003 * sin(q * 1.3)) for i, q in enumerate(lin(0, 12, 9))], .0075, SPRUCED, n=6)
    # the roof: four rows of shingles on each slope, a moss-green ridge
    run, rise = .150, .150
    sl = math.atan2(rise, run)
    LR = math.hypot(run, rise)
    for s in (1, -1):
        with standing(b, (0, apex + .014, CKZ), (0, -sin(sl), s * cos(sl)), (0, cos(sl), s * sin(sl))):
            b.box(0, -.010, LR / 2 - .004, .172, .009, LR + .002, SPRUCED, bev=.002)
            for i in range(4):
                n = 7 if i % 2 else 8
                w = .176 / n
                a, c = LR * i / 4 - .004, LR * (i + 1) / 4 + .012
                o = [(-.088, a), (.088, a)]
                for j in range(n):
                    x = .088 - w * j
                    o += [(x - .001, c - .012), (x - w * .22, c - .002), (x - w * .5, c), (x - w * .78, c - .002)]
                o += [(-.088, c - .012)]
                with b.at(0, .0005, a, rx=-.13):
                    b.prism([(x, z - a) for x, z in o], .005, SHING if i % 2 else SHINGD, axis="y", bev=0)
    b.tube([(x, apex + .021, CKZ) for x in (-.092, 0, .092)], .009, MOSSD, n=8)
    # leaves up both gables, berries between them, a spray at the peak
    for s in (1, -1):
        for e in (1, -1):
            for i, (t, L, a) in enumerate(((1.0, .062, .5), (.70, .066, .62), (.40, .07, .75))):
                p = (s * .093, apex + .014 - rise * t * .98, CKZ + e * run * t * .98)
                d = Vector((0, -sin(sl), e * cos(sl)))
                u = Vector((0, cos(sl), e * sin(sl)))
                vine(b, Vector(p) - d * .012 - u * .004, d * cos(a) + u * sin(a), (s, 0, 0), L, MOSSC if i % 2 == 0 else MOSSD, h=.15)
                if i == 1:
                    vine(b, Vector(p) - d * .008 - u * .006 - X * s * .003, d * .75 - u * .55, (s, 0, 0), L * .72, MOSSD if i % 2 == 0 else MOSSC, h=.12)
                if i < 2:
                    for q in (0, 1):
                        b.ball(p[0] + s * .003, p[1] + .022 + .010 * q, p[2] - e * (.022 + .008 * q), .0072, BERRY, sub=1)
        vine(b, (s * .088, apex + .004, CKZ), (0, 1, 0), (s, 0, 0), .098, MOSSC, w=1.05, h=.15)
        for e in (1, -1):
            vine(b, (s * .086, apex + .004, CKZ + e * .006), (0, .62, e * .8), (s, 0, 0), .078, MOSSD, h=.13)
            b.ball(s * .096, apex + .008, CKZ + e * .012, .0085, BERRY, sub=1)
        b.ball(s * .098, apex - .006, CKZ, .0085, BERRY, sub=1)
        # the dial
        boss(b, s * W, CKY, CKZ, [(.071, -.002), (.0735, .004), (.070, .009), (.0635, .0105), (.0615, .006)], MOSSD, s=s, n=26)
        boss(b, s * W, CKY, CKZ, [(.063, .004), (.034, .0068), (0, .0078)], IVORYC, s=s, n=24)
        for k in range(12):
            a = 2 * PI * k / 12
            big = k % 3 == 0
            with b.at(s * (W + .0064), CKY, CKZ, rx=a):
                for q in ((-1, 1) if big else (0,)):
                    b.box(0, .0405, q * .0036, .0022, .0165 if big else .0095, .0036 if big else .0042, SPRUCED, bev=0)
        with b.at(s * (W + .0105), CKY, CKZ):  # the long hand never leaves the twelve
            b.prism([(-.0028, -.008), (.0028, -.008), (.0024, .025), (.0075, .036), (0, .054), (-.0075, .036), (-.0024, .025)], .002, SPRUCED, axis="x", bev=0)
        h = g.part("hour%d" % (s > 0), (s * (W + .0135), CKY, CKZ), dict(kind="step", axis="x", angle=round(2 * PI / 12, 4), time=.25))
        with h.at(rx=2 * PI * 4 / 12):
            h.prism([(-.0032, -.007), (.0032, -.007), (.0028, .015), (.0095, .024), (0, .039), (-.0095, .024), (-.0028, .015)], .0022, BERRY, axis="x", bev=0)
            boss(h, 0, 0, 0, [(.0065, -.001), (.006, .003), (0, .0045)], CHAINB, s=s, n=10)
    # doors, always ajar; the shot throws them wide
    for s in (1, -1):
        d = g.part("door%d" % (s > 0), (s * .037, .036, z1 + .002), dict(kind="swing", axis="y", angle=s * .75, time=.4))
        with d.at(ry=s * 1.25):
            o = [(0, 0), (-s * .036, 0), (-s * .036, .098), (0, .069)]
            d.prism(o if s < 0 else o[::-1], .006, MOSSC, z=.003, bev=.0015)
            o = [(-s * .006, .008), (-s * .030, .008), (-s * .030, .082), (-s * .006, .064)]
            d.prism(o if s < 0 else o[::-1], .008, IVORYC, z=.003, bev=0)
            d.ball(-s * .032, .04, .009, .004, CHAINB, sub=1)
            for y in (.012, .055):
                d.cyl(0, y, .003, .005, .010, CHAINB, n=7)
    # the lazy tongs and the bird on the end
    c = g.part("cuckoo", (0, .082, .30), dict(kind="slide", by=[0, .008, .075], back=.32))
    n, sz, sh = 5, .036, .022
    Z0 = -.07
    for i in range(n):
        a, e = Z0 + i * sz, Z0 + (i + 1) * sz
        for k in (1, -1):
            c.beam((k * .0035, -k * sh, a), (k * .0035, k * sh, e), .0035, .0075, CHAINB, bev=.001)
        c.cyl(-.008, 0, (a + e) / 2, .0045, .016, BERRY, n=8, axis="x")
        for y in (-sh, sh):
            c.cyl(-.0065, y, e, .0038, .013, SPRUCED, n=7, axis="x")
    c.box(0, -.029, .105, .022, .010, .064, SPRUCE, bev=.003)
    c.cyl(0, -.021, .124, .004, .010, CHAINB, n=6)
    with c.at(0, .012, .137):
        cuckoo(c, 1.1)
    # a pendulum in the middle: an ivory leaf
    p = g.part("pendulum", (0, .006, CKZ), dict(kind="tick", axis="x", angle=.26, time=.5))
    p.cyl(0, -.125, 0, .0026, .13, CHAINB, n=6)
    for s in (1, -1):
        vine(p, (s * .001, -.078, 0), (0, -1, 0), (s, 0, 0), .075, IVORYC, w=.95, h=.12, t=.001)
    p.ball(0, -.080, 0, .009, BERRY, sub=2, s=(1.1, 1, 1))
    # one weight hangs on its chain
    w = g.part("weight", (0, .002, .083), dict(kind="lag", axis="x", angle=.22, also=dict(kind="drop", by=[0, -.05, 0])))
    chainlet(w, (0, 0, 0), (0, -.105, 0), 7, .0017, CHAINB)
    w.lathe(0, -.113, 0, [(.009, 0), (.011, .004), (.005, .010)], CHAINB, n=10)
    with w.at(0, -.110, 0):
        pinecone(w, .088, .028, CONEC)
    # the other is what the left hand holds
    b.lathe(0, -.052, .235, [(.013, 0), (.016, .006), (.011, .014), (.010, .040), (.017, .046), (.017, .054)], MOSSD, n=14)
    with b.at(0, -.046, .235):
        pinecone(b, .122, .0265, CONEC, rows=8)
    # the bough behind: from the wall, over the fist, to the key
    cast(b, SPRUCED, lambda t: (loft(t, [(0, .030, .075, .034, .030), (0, .020, .02, .025, .026), (0, .012, -.04, .021, .023), (0, .018, -.09, .0185, .0185), (0, .022, -.118, .021, .021)], SPRUCED, n=12, step=3), t.ball(.018, .028, -.02, .014, SPRUCED, sub=2), t.ball(-.016, .036, .02, .015, SPRUCED, sub=2)), voxel=.005, smooth=3, tris=420)
    vine(b, (.012, .040, -.03), (.25, .5, -.8), (.5, .8, .3), .062, MOSSC)
    vine(b, (-.012, .038, -.01), (-.35, .5, -.6), (-.5, .8, .3), .054, MOSSD)
    # the grip: a stag's horn, its burr at the foot
    loft(b, [(0, .008, -.036, .017, .021), (0, -.030, -.041, .0165, .0205), (0, -.075, -.050, .016, .0195), (0, -.115, -.060, .0165, .020), (0, -.130, -.064, .018, .022)], HORNC, n=12, p=2, step=3)
    for i in range(5):
        a = i * 1.26 + .3
        b.tube([(.0165 * cos(a + .25 * t), -.022 - .1 * t, -.0405 - .021 * t + .0205 * sin(a + .25 * t)) for t in (0, .25, .5, .75, 1)], .0022, HORND, n=3)
    with aim(b, (0, -.126, -.063), (0, -.16, -.071)):
        b.lathe(0, 0, 0, [(.018, 0), (.0265, .005), (.027, .010), (.020, .014)], HORND, n=11, soft=20)
        b.lathe(0, .013, 0, [(.0195, 0), (.014, .004), (0, .006)], HORNC, n=11)
    trigger(b, z=.006, y=-.004, mat=BERRY, guard=CHAINB, z1=.06, low=-.056)
    # winding key
    k = g.part("key", (0, .022, -.115), dict(kind="spin", axis="z", idle=0, fire=.6, also=dict(kind="open", axis="z", angle=3.1, when="reload")))
    k.lathe(0, 0, -.034, [(0, 0), (.0065, 0), (.0065, .024), (.012, .027), (.012, .036)], CHAINB, n=10, axis="z")
    for s in (1, -1):
        k.torus(s * .0245, 0, -.036, .0195, .0052, CHAINB, n=12, k=4, axis="z")
    # in the street
    x = g.loose("x_bird")
    with x.at(0, -.006, .06):
        cuckoo(x, 2.6, n=10)
    x.cyl(0, .06, .03, .009, .06, CHAINB, n=6)
    for k in (1, -1):
        x.torus(0, .145, .03 + k * .024, .023, .008, CHAINB, n=9, k=4, axis="x")
    fan(g.loose("x_wing"), SLATEB, SLATEN, BARW)


def fan(m, A, B, C, n=6, L=.24, sweepback=.5, w=.05):
    """An open wing, the left one: a rounded arm with long feathers fanned behind it, tips in another color"""
    x0, y0, z0 = .066, .024, .045
    for i in range(n):
        t = i / (n - 1)
        a = -PI / 2 + (PI / 2 - sweepback * .2) * t - .12
        l = L * (.55 + .45 * t)
        with m.at(x0 + .05 * t, y0 - .002 * i, z0 - .005, ry=-(a + PI / 2) + PI):
            q = w * .5
            slab(m, [(-q * .6, 0), (q * .6, 0), (q, l * .55), (q * .7, l * .72), (-q * .7, l * .72), (-q, l * .55)], .009, B if i % 2 else A, bow=.004)
            slab(m, [(-q * .72, l * .71), (q * .72, l * .71), (q * .55, l * .93), (0, l), (-q * .55, l * .93)], .008, C, bow=.002)
    with m.at(x0, y0 + .008, z0):
        slab(m, [(-.01, -.05), (-.01, .035), (.06, .048), (.13, .03), (.155, .004), (.10, -.045), (.05, -.06)], .014, A, bow=.012)


def tweet(m, s, C, crest=0, beak=(.030, .0095), tail=(.075, .3), n=8, wings=True, key=None, k_=1):
    """A round little tin bird, .12 long before its tail. C: back, belly, wing, cap, cheek, beak, tail"""
    with m.at(s=s):
        R = birdrows([(-.058, .004, .009, .007, .007), (-.034, .001, .024, .019, .021), (.0, -.002, .034, .029, .031), (.030, .004, .031, .030, .029), (.048, .016, .0265, .025, .024), (.066, .020, .023, .020, .020), (.080, .018, .010, .009, .009)], n, k_)
        hb = n // 2
        painted(m, R, lambda i, j: (C["cap"] if i >= 3 * k_ else C["back"]) if j < hb - 1 else ((C["cheek"] if i >= 3 * k_ else C["belly"]) if j != hb - 1 and j != n - 1 else (C["cheek"] if i >= 3 * k_ else C["back"])))
        L, r = beak
        m.lathe(0, .018, .076, [(r, 0), (r * .8, L * .4), (0, L)], C["beak"], n=6, axis="z")
        for k in (1, -1):
            eye(m, k * .0215, .026, .062, .0062, WHITEB, s=k, n=8)
            if wings:
                with m.at(k * .031, .008, .004, rz=-k * .95, ry=k * .12):
                    slab(m, [(-.016, .030), (.012, .032), (.019, .008), (.013, -.032), (.004, -.066), (-.006, -.076), (-.013, -.040), (-.019, .004)], .005, C["wing"], bow=.006)
        for q in (-1, 0, 1):
            with m.at(0, .005 + .002 * (q == 0), -.052, ry=PI + q * tail[1], rx=-.08):
                w = .0085
                slab(m, [(-w * .7, 0), (w * .7, 0), (w, tail[0] * .8), (0, tail[0]), (-w, tail[0] * .8)], .004, C["tail"], bow=.0015)
        for q in range(crest):
            with m.at(0, .036, .056 - .013 * q, rx=-.75 - .35 * q):
                m.lathe(0, 0, 0, [(.0065, -.004), (.0075, .008), (0, .034 - .004 * q)], C["cap"], n=5)
        if key:
            m.cyl(0, .024, .0, .0045, .022, key, n=6)
            for k in (1, -1):
                m.torus(0, .056, k * .0105, .0095, .0036, key, n=8, k=3, axis="x")


WHITEB = M("fbf6e6", .3, 0, wear=0)

# ================================================================ Aviary: a shield that is half a bell-shaped cage before a painted sky
GILT = M("e6b04a", .42, .5, edge="fff0b8")
GILTD = M("b07c30", .42, .5, edge="f0c874")
SKYP = M("9fd3ea", .45, 0, vary=.05, scale=3, edge="dff4fc")
SKYD = M("5fa6cc", .45, 0, vary=.05, edge="b4def0")
CLOUD = M("fbfaf4", .5, 0, vary=.03, edge="ffffff")
HILL = M("7fb45c", .55, 0, vary=.12, scale=12, edge="c4e09a")
HILLD = M("4f8f58", .55, 0, vary=.12, scale=12, edge="9accA0")
PETAL = M("ee5f92", .45, 0, vary=.08, edge="ffc4d8")
PETALD = M("c9356e", .5, 0, vary=.08, edge="f58ab0")
SEED = M("f6cf4a", .5, 0, vary=.2, scale=40, edge="fff0a8")
CANE = M("d8b36a", .5, 0, vary=.15, scale=14, streak=.25, edge="f8e0a8")
CANED = M("9a7038", .5, 0, vary=.1, edge="d8ac68")
YELB = M("ffd23c", .4, .05, edge="fff2a4")
YELD = M("eaa424", .45, .05, edge="ffdc88")
REDB = M("dd3a30", .4, .05, edge="ff9a88")
REDD = M("a52428", .45, .05, edge="ec7468")
GRNB = M("4fbf5a", .4, .05, edge="b4f0a8")
GRND = M("27864e", .45, .05, edge="7cd090")
BLUB = M("3f7fdc", .4, .05, edge="a4ccff")
BLUD = M("2a4fa4", .45, .05, edge="7ca0ea")
VIOB = M("9a5cc8", .4, .05, edge="d8b0f4")
ORAB = M("f58a34", .4, .05, edge="ffcc94")
CARVE = M("33302e", .4, .1, edge="807868")

BIRD5 = dict(
    canary=dict(back=YELB, belly=M("fff0a0", .4, 0), wing=YELD, cap=YELB, cheek=YELB, beak=ORAB, tail=YELD),
    red=dict(back=REDB, belly=REDB, wing=REDD, cap=REDB, cheek=CARVE, beak=ORAB, tail=REDD),
    parrot=dict(back=GRNB, belly=YELB, wing=GRND, cap=REDB, cheek=REDB, beak=CARVE, tail=GRND),
    blue=dict(back=BLUB, belly=ORAB, wing=BLUD, cap=BLUB, cheek=WHITEB, beak=CARVE, tail=BLUD),
    violet=dict(back=VIOB, belly=WHITEB, wing=BLUD, cap=VIOB, cheek=ORAB, beak=REDB, tail=VIOB))

AA, AZ, AX = -.34, .17, .13


def on_cage(x, y, z):
    c, s = cos(AA), sin(AA)
    return [round(q, 4) for q in (AX + x, y * c - z * s, AZ + y * s + z * c)]


def cage_way(v):
    return [round(q, 4) for q in Matrix.Rotation(AA, 3, "X") @ Vector(v)]


CPROF = line([(-.43, .264), (-.30, .280), (-.14, .284), (.00, .262), (.09, .205), (.155, .135), (.215, .087), (.275, .060), (.335, .040)], 3)  # height, half width


def cw(y):
    for (a, u), (b, v) in zip(CPROF, CPROF[1:]):
        if y <= b:
            return u + (v - u) * max(0, (y - a) / (b - a))
    return CPROF[-1][1]


CK = .62  # how deep the half cage is


@fused("flock+tramdoor", muzzle=on_cage(0, -.33, .3), L=dict(p=[.26, 0, 0], d=[.4, .1, .9]), s=1.17, junk=[on_cage(-.24, -.46, .1), on_cage(.24, -.46, .1), on_cage(0, -.46, .2)],
       mag=on_cage(.1, .06, -.03), off=[.05, .05, -.12], act=[.26, .1, .05],
       flash=dict(kind="ring", col="#fff0b0", size=.6), fx=[dict(kind="spark", at=on_cage(0, -.3, .22), when="fire", col="#ffe27a", n=8), dict(kind="glow", at=on_cage(0, -.1, .08), when="hot", col="#ffe0a0", n=4)])
def aviary(g):
    b = g.body
    arc = lambda y, a, e=0.: ((cw(y) + e) * cos(a), y, (cw(y) + e) * CK * sin(a) + .008)
    with b.at(AX, 0, AZ, rx=AA):
        # the back: a painted sky in a gilt frame
        half = [(r - .004, y) for y, r in CPROF]
        P = [(-.268, -.445), (.268, -.445)] + half + [(-x, y) for x, y in half[::-1]]
        b.prism(P, .016, SKYP, bev=0)
        b.tube([(x * 1.0, y, 0) for x, y in P], .0115, GILT, n=6, closed=True)
        # hills and clouds, cut from tin and laid on
        def flat(pts, z, mat, t=.004, both=False):
            b.prism(pts, t, mat, z=z, bev=0)
        hill = lambda y0, A, f, q: [(-.262, -.44), (.262, -.44)] + [(x, y0 + A * sin(x * f + q)) for x in lin(.268, -.268, 14)]
        flat(hill(-.27, .035, 11, .6), .010, HILLD)
        flat(hill(-.335, .026, 14, 2.4), .013, HILL)
        flat(hill(-.30, .030, 12, 1.6), -.010, HILLD)
        def cloud(cx, cy, s, z):
            o = [(-.075, 0), (.075, 0), (.092, .012), (.084, .030), (.062, .034), (.052, .055), (.026, .066), (.0, .056), (-.012, .044), (-.034, .052), (-.056, .040), (-.064, .026), (-.086, .022), (-.090, .008)]
            flat([(cx + x * s, cy + y * abs(s)) for x, y in (o if s > 0 else o[::-1])], z, CLOUD)
        cloud(-.13, -.03, .95, .010)
        cloud(.14, -.16, -.85, .010)
        cloud(.03, .10, .7, .010)
        cloud(.02, -.12, 1.3, -.010)
        cloud(-.06, .07, -.8, -.010)
        # the tray: a half-round floor with a rolled edge, and seed on it
        D = lambda w, k=CK, n=18: [(w * cos(a), w * k * sin(a)) for a in lin(0, PI, n)]
        for y0, h, w, mt in ((-.500, .012, .300, GILT), (-.490, .040, .291, CLOUD), (-.452, .012, .302, GILT)):
            b.prism([(x, z - .012) for x, z in D(w)], h, mt, y=y0, axis="y", bev=.0035)
        b.prism(D(.262), .003, SEED, y=-.4405, axis="y", bev=0)
        for i in range(11):  # blue lozenges round it
            a = PI * (i + .5) / 11
            p = Vector((.2915 * cos(a), -.471, .2915 * CK * sin(a) - .0125))
            o = Vector((cos(a) * CK, 0, sin(a))).normalized()
            with standing(b, p, (0, 1, 0), o):
                slab(b, [(0, -.0155), (.021, 0), (0, .0155), (-.021, 0)], .003, SKYD if i % 2 else PETAL, bow=.002)
        # the bars
        A_ = lin(math.radians(9), math.radians(171), 11)
        ys = [-.446] + [y for y, _ in CPROF[1::2]] + [.345]
        for i, a in enumerate(A_):
            if i == 5:
                b.tube([arc(y, a) for y in [-.205] + [y for y in ys if y > -.2]], .0054, GILT, n=4)
            else:
                b.tube([arc(y, a) for y in ys], .0054, GILT, n=4)
        for y, r in ((-.17, .0062), (.02, .0062), (.155, .0062)):
            b.tube([arc(y, a, .003) for a in lin(0, PI, 18)], r, GILT, n=5)
        # the arch of the door
        dz = cw(-.3) * CK + .008
        ax = .0765
        arch = [(-ax, -.44), (-ax, -.27)] + [(ax * cos(q), -.27 + .068 * sin(q)) for q in lin(PI, 0, 9)[1:-1]] + [(ax, -.27), (ax, -.44)]
        b.tube([(x, y, dz - .012 * (abs(x) / ax) ** 2 + .004) for x, y in arch], .008, GILTD, n=6)
        # perches
        b.cyl(-.226, -.2, .088, .0075, .452, CANE, n=7, axis="x")
        # a cup of water hooked to the bars, a cuttlebone
        q = arc(-.33, A_[2], .012)
        b.lathe(q[0], q[1], q[2], [(0, -.018), (.022, -.016), (.027, .012), (.029, .014), (.025, .016), (0, .010)], SKYD, n=12)
        q = arc(-.33, A_[8], .012)
        b.lathe(q[0], q[1], q[2], [(0, -.018), (.022, -.016), (.027, .012), (.029, .014), (.025, .016), (.0, .019)], SEED, n=12)
        # the crown
        b.lathe(0, .320, .012, [(.044, 0), (.050, .006), (.050, .014), (.034, .022), (.018, .034), (.014, .046), (.022, .054), (.016, .064)], GILT, n=16)
        # behind: brackets for the two hands
        for y in (-.125, .125):
            b.box(.0, y - .014, -.017, .40, .028, .014, GILTD, bev=.003)
            for x in (-.18, .18):
                screw(b, (x, y, -.024), (0, 0, -1), .007, GILT)
    bz = lambda y: on_cage(0, y / cos(AA), -.018)[2]
    for x in (0, .26):
        y = .115
        b.tube(curve([(x, -y, bz(-y)), (x, -y, .030), (x, -y + .009, .008), (x, -y + .034, 0)], 2) + curve([(x, y - .034, 0), (x, y - .009, .008), (x, y, .026), (x, y, bz(y))], 2), .0085, GILTD, n=7)
        b.lathe(x, -.080, 0, [(.012, 0), (.0175, .003), (.0175, .044), (.0205, .050), (.0175, .056), (.0175, .104), (.0205, .110), (.0175, .116), (.0175, .157), (.012, .160)], CANE, n=12, soft=40)
        for yy in (-.030, .030):
            b.lathe(x, yy - .0025, 0, [(.0195, 0), (.0215, .0025), (.0195, .005)], CANED, n=12)
    # the little door, always on the latch
    dz_ = dz + .010
    d = g.part("door", on_cage(.071, -.355, dz_ - .010), dict(kind="swing", axis=cage_way((0, 1, 0)), angle=1.5, time=.55))
    with d.at(rx=AA):
        with d.at(ry=.42):
            w = .136
            o = [(0, -.078), (-w, -.078), (-w, .083)] + [(-w / 2 + w / 2 * cos(q), .083 + .060 * sin(q)) for q in lin(PI, 0, 8)[1:-1]] + [(0, .083)]
            d.tube([(x, y, 0) for x, y in o], .0062, GILT, n=5, closed=True)
            for x in (-.034, -.068, -.102):
                d.tube([(x, -.078, 0), (x, .083 + .060 * math.sqrt(max(0, 1 - ((x + w / 2) / (w / 2)) ** 2)), 0)], .0042, GILT, n=4)
            d.box(-w / 2, -.008, 0, w, .009, .006, GILT, bev=.001)
            with d.at(-w / 2, -.004, .005):
                heart = [(0, -.022), (.018, -.002), (.019, .010), (.010, .016), (0, .009), (-.010, .016), (-.019, .010), (-.018, -.002)]
                d.prism(heart, .005, PETAL, bev=.001)
            d.ball(-w - .002, .0, .008, .008, GILTD, sub=1)
            for y in (-.05, .06):
                d.cyl(0, y, 0, .0095, .02, GILTD, n=8)
    # the canary that is on its way out
    c = g.part("canary", on_cage(-.012, -.388, .135), dict(kind="slide", by=cage_way((0, .05, .20)), back=.5))
    with c.at(0, 0, 0, rx=AA):
        with c.at(0, .012, 0, rx=-.30, ry=.12):
            tweet(c, 1.12, BIRD5["canary"], key=GILTD)
        legs(c, -.022, .0, 1.1)
    # the swing and the parrot
    w = g.part("swing", on_cage(0, .19, .066), dict(kind="lag", axis="x", angle=.16, also=dict(kind="swing", axis="x", angle=.28, time=.8)))
    with w.at(rx=AA * .5):
        for s in (1, -1):
            w.rod((s * .012, .02, 0), (s * .062, -.17, 0), .0034, GILTD, 4)
            w.ball(s * .064, -.17, 0, .009, PETAL, sub=1)
        w.cyl(-.064, -.17, 0, .006, .128, CANE, n=7, axis="x")
        with w.at(.0, -.112, .006, rx=-.95, ry=1.25):
            tweet(w, 1.25, BIRD5["parrot"], crest=2, beak=(.024, .013), tail=(.085, .14))
    # two on the perch
    for k, (x, ry, nm, cr) in enumerate(((-.150, .85, "blue", 0), (.140, 1.15, "violet", 3))):
        t = g.part(nm, on_cage(x, -.193, .088), dict(kind="tick", axis="y", angle=.2 if k else -.24, time=.9 + .35 * k, also=dict(kind="swing", axis="x", angle=-.35, time=.3 + .1 * k)))
        with t.at(rx=AA):
            with t.at(0, .044, 0, ry=ry, rx=-.70):
                tweet(t, 1.22, BIRD5[nm], crest=cr)
    # and one already out, on the shoulder of the cage
    x, y, z = arc(.045, A_[1], .0)
    t = g.part("red", on_cage(x, y + .004, z), dict(kind="tick", axis="y", angle=.3, time=1.3, also=dict(kind="swing", axis="x", angle=-.4, time=.35)))
    with t.at(rx=AA * .3):
        with t.at(.004, .046, 0, ry=1.0, rx=-.55):
            tweet(t, 1.25, BIRD5["red"], crest=3, key=GILTD)
        legs(t, .012, .0, 1.2)
    # a flower on top
    f = g.part("flower", on_cage(0, .385, .012), dict(kind="beat", size=.05, also=dict(kind="lag", axis="x", angle=.08)))
    with f.at(rx=-.12):
        dahlia(f)
    x = g.loose("x_bird")
    with x.at(0, -.006, .02):
        tweet(x, 2.7, BIRD5["canary"], n=10, wings=False, key=GILTD, tail=(.075, .34), crest=0)
    fan(g.loose("x_wing"), YELB, YELD, WHITEB)


def legs(m, y, z, s=1.):
    for k in (1, -1):
        m.rod((k * .012 * s, y + .010, z), (k * .012 * s, y - .014, z + .004), .0024 * s, CARVE, 4)
        m.ball(k * .012 * s, y - .014, z + .008, .0052 * s, CARVE, sub=1, s=(.8, .4, 1.6))


def dahlia(m, s=1.):
    for n, r, tilt, w, mt, y in ((8, .078, .22, .046, PETALD, 0), (7, .062, .66, .040, PETAL, .006), (5, .042, 1.05, .032, PETAL, .010)):
        for i in range(n):
            with m.at(0, y, 0, ry=2 * PI * (i + .5 * (n == 7)) / n, rx=-tilt):
                slab(m, [(-w * .3, .006), (w * .3, .006), (w * .55, r * .66), (w * .34, r * .92), (0, r), (-w * .34, r * .92), (-w * .55, r * .66)], .004, mt, bow=-.004)
    m.ball(0, .024, 0, .016, SEED, sub=2, s=(1, .8, 1))
    for i in range(3):
        with m.at(0, -.006, 0, ry=2.1 * i + .5, rx=.18):
            slab(m, [(-.008, .01), (.008, .01), (.02, .055), (0, .1), (-.02, .055)], .004, HILLD if i else HILL, bow=.006)


def sheet(m, f, us, vs, th, mat, back=None, soft=40):
    """Leaf, cloth or pressed tin: f(u, v) is its outer face, th how thick it is. back: the surface of the other side"""
    P = [[Vector(f(u, v)) for v in vs] for u in us]
    nu, nv = len(us), len(vs)

    def nrm(i, j):
        a = P[min(nu - 1, i + 1)][j] - P[max(0, i - 1)][j]
        b = P[i][min(nv - 1, j + 1)] - P[i][max(0, j - 1)]
        c = a.cross(b)
        return c.normalized() if c.length > 1e-12 else Vector((0, 0, 0))
    A = [p for r in P for p in r]
    B = [P[i][j] - nrm(i, j) * th for i in range(nu) for j in range(nv)]
    g = [(i * nv + j, i * nv + j + 1, i * nv + nv + j + 1, i * nv + nv + j) for i in range(nu - 1) for j in range(nv - 1)]
    rim = [(0, j) for j in range(nv)] + [(i, nv - 1) for i in range(1, nu)] + [(nu - 1, j) for j in range(nv - 2, -1, -1)] + [(i, 0) for i in range(nu - 2, 0, -1)]
    rim = [i * nv + j for i, j in rim]
    N, k = len(A), len(rim)
    e = [(rim[i], N + rim[i], N + rim[(i + 1) % k], rim[(i + 1) % k]) for i in range(k)]
    A, B = [tuple(p) for p in A], [tuple(p) for p in B]
    up = lambda F: [t for q in F for t in ((q[0], q[2], q[1]), (q[0], q[3], q[2]))]
    m.faces(A, up(g), mat, soft=soft)
    m.faces(A + B, [t[::-1] for t in e], back or mat, soft=soft)
    m.faces(B, [t[::-1] for t in up(g)], back or mat, soft=soft)


# ================================================================ Tailor Birds: two big leaves sewn into a purse with red thread, and the birds that sew it
LEAFA = M("3fa04c", .42, 0, vary=.1, scale=7, edge="b8f09a")
LEAFB = M("94cf4a", .42, 0, vary=.1, scale=7, edge="dcf8a0")
LEAFU = M("b4dc80", .55, 0, vary=.08, scale=7, edge="ecfcc0")
VEIN = M("d6f09c", .5, 0, edge="f8ffd8")
THREADR = M("e0283c", .6, 0, vary=.1, scale=40, edge="ff8f8c")
THREADD = M("a81a34", .7, 0, vary=.1)
FLUFF = M("fdf8ec", .85, 0, vary=.05, scale=20, edge="ffffff")
STEM = M("6f8f3c", .55, 0, vary=.18, scale=14, edge="bcd884")
STEMD = M("4f6a30", .6, 0, vary=.18, scale=14, edge="92b466")
NEEDLE = M("d3dce2", .24, .6, edge="ffffff")
RUSTC = M("e07a34", .42, .05, vary=.05, edge="ffbe88")
OLIVB = M("b09a3e", .42, .05, vary=.05, edge="ecd888")
OLIVD = M("7a6a2e", .45, .05, edge="c8b468")
CREMB = M("fbeccb", .45, 0, vary=.03, edge="ffffff")
SPOOLW = M("e8c080", .5, 0, vary=.12, scale=14, streak=.2, edge="fff0c4")
TAILOR = dict(back=OLIVB, belly=CREMB, wing=OLIVD, cap=RUSTC, cheek=CREMB, beak=NEEDLE, tail=OLIVD)


def along(kv):
    """A smooth line through (place 0 to 1, value...) rows"""
    S = smoothed([list(r) for r in kv], 8)

    def f(t):
        for a, b in zip(S, S[1:]):
            if t <= b[0]:
                q = (t - a[0]) / max(1e-9, b[0] - a[0])
                return [u + (v - u) * q for u, v in zip(a[1:], b[1:])]
        return S[-1][1:]
    return f


# place: z, height of the seam, half width, how high the back stands, how far round it reaches (degrees)
UPPER = along([(0, -.030, .034, .012, .008, 90), (.10, .015, .040, .052, .052, 97), (.28, .090, .046, .092, .100, 98), (.5, .190, .050, .100, .128, 97), (.66, .270, .054, .092, .122, 84), (.80, .345, .064, .072, .098, 62), (.92, .405, .088, .046, .074, 38), (1, .447, .128, .012, .062, 6)])
LOWER = along([(0, -.030, .034, .012, .008, 90), (.10, .015, .040, .050, .040, 97), (.28, .090, .044, .089, .074, 100), (.5, .190, .046, .097, .092, 98), (.66, .262, .044, .088, .086, 80), (.80, .325, .032, .068, .070, 58), (.92, .378, .006, .044, .056, 36), (1, .412, -.040, .012, .044, 6)])


def leafskin(K, up, rib=.0035):
    def f(u, v):
        z, y, a, h, q = K(u)
        t = PI / 2 + math.radians(q) * v
        r = rib * max(0, cos((u * 7.5 + abs(v) * 1.1) * 2 * PI)) * min(1, u * 6) * (1 - u) ** .3
        r += .010 * max(0, 1 - abs(v) * 9) * (1 - u)
        return ((a + r) * cos(t), y + up * (h + r) * sin(t), z + .035 * abs(v) ** 2 * (1 if u < .9 else 0) * -min(1, u * 3) * .6)
    return f


def seambird(m, s=1., needle=.15, wings=True, n=10, thread=True, tail=True):
    """A bird with a sewing needle for a beak, the thread through its eye"""
    C = TAILOR
    with m.at(s=s):
        tweet(m, 1, C, beak=(.012, .0085), n=n, tail=(.004, .01) if not tail else (.075, .12), wings=wings, k_=2)
        L = needle
        m.lathe(0, .018, .078, [(.0036, 0), (.0040, L * .3), (.0034, L * .72), (.0042, L * .76), (.0040, L * .84), (0, L)], NEEDLE, n=7, axis="z")
        m.box(0, .0165, .078 + L * .80, .0095, .003, L * .055, VOID, bev=0)
        if thread:
            e = (0, .018, .078 + L * .80)
            m.tube(curve([(.012, .006, e[2] - .012), e, (-.012, .004, e[2] - .010), (-.016, -.020, e[2] - .032), (-.004, -.034, e[2] - .062), (.010, -.022, e[2] - .092), (.006, .004, .082)], 3), .0021, THREADR, n=4)


def shears(m, L, mat, spread=.2):
    """Two long tail feathers that cross like the blades of scissors, from 0,0,0 back along -Z"""
    for k in (1, -1):
        with m.at(0, k * .0016, 0, ry=PI + k * spread):
            slab(m, [(-.006, -.012), (.006, -.012), (.0095, L * .55), (k * .004 + .002, L), (k * .004 - .004, L), (-.0095, L * .55)], .0036, mat, bow=.001)


@fused("flock+treadle", muzzle=[0, .075, .60], L=dict(p=[.02, -.055, .16], n=[-.18, .98, .05], d=[-.74, -.1, .66]), mag=[.07, .06, .28], off=[.14, .05, .12], act=[.03, .03, -.135], junk=[[.045, .015, -.045], [-.045, .015, -.045], [0, .055, -.07]],
       flash=dict(kind="spit", col="#ffd8d0", size=.45), fx=[dict(kind="spark", at=[0, .08, .56], when="fire", col="#ffffff", n=5), dict(kind="glow", at=[0, .06, .34], when="hot", col="#ffe0a8", n=3)])
def tailor_birds(g):
    b = g.body
    US = [0, .05, .11, .18, .25, .32, .39, .46, .53, .60, .67, .73, .79, .85, .90, .95, 1]
    VS = [-1, -.8, -.58, -.36, -.14, 0, .14, .36, .58, .8, 1]
    fu, fl = leafskin(UPPER, 1), leafskin(LOWER, -1)
    sheet(b, lambda u, v: fl(u, v), US, VS, .004, LEAFB, LEAFU, 55)
    sheet(b, lambda u, v: tuple(Vector(fu(u, -v)) + Vector((math.copysign(.0035, v) if abs(v) > .3 else 0, 0, 0))), US, VS, .004, LEAFA, LEAFU, 55)
    # ribs
    for f, s in ((fu, 1), (fl, -1)):
        b.tube([tuple(Vector(f(u, 0)) + Y * s * .001) for u in US[1:]], .0058, VEIN, n=5, r2=.0012)
        for i in range(7):
            u0 = .10 + .115 * i
            for k in (1, -1):
                P = []
                for q in (0, .33, .66, .95):
                    p = Vector(f(min(1, u0 + .085 * q), k * q * .9))
                    c = Vector((0, .055, p.z))
                    o = (p - c)
                    o.z = 0
                    P.append(p + o.normalized() * .0012 + (X * -math.copysign(.0035, k) * (1 if q > .3 else 0) if s > 0 else Vector()))
                b.tube(P, .0026, VEIN, n=3, r2=.0010)
    # the seam: big red cross stitches with a hole pricked for each
    for s in (1, -1):
        for i in range(7):
            z = .020 + .040 * i
            u = min((abs(UPPER(t / 100)[0] - z), t / 100) for t in range(0, 80))[1]
            z_, y, a, h, q = UPPER(u)
            x = s * (a + .0065)
            w, hh = .0125, .0165
            for k in (1, -1):
                b.tube([(x - s * .008, y - hh * 1.05 - .004, z - k * w), (x + s * .003, y - hh * .5, z - k * w * .5), (x + s * (.005 + .0015 * k), y - .002, z), (x + s * .003, y + hh * .5, z + k * w * .5), (x - s * .009, y + hh * 1.05, z + k * w)], .0029, THREADR, n=4)
    # cotton down stuffed into it, spilling at the mouth
    def down(t):
        for i in range(15):
            a = 2 * PI * i / 15
            r = 1 if i % 2 else .86
            t.ball(.070 * r * cos(a), .052 + .078 * r * sin(a) * (1 if sin(a) > 0 else .82), .268 + .014 * (i % 3), .0235 + .004 * (i % 2), FLUFF, sub=1)
        t.ball(0, .045, .235, .07, FLUFF, sub=2, s=(1, 1.1, .5))
    cast(b, FLUFF, down, voxel=.0065, smooth=2, tris=520, soft=80)
    # the bird in the mouth of it
    c = g.part("sewer", (0, .055, .315), dict(kind="slide", by=[0, .004, .085], back=.22))
    with c.at(0, 0, 0, rx=-.03):
        seambird(c, 1.32, .150, tail=False)
    # the reel on its pin, and the thread from it through a wire eye
    r = g.part("reel", (0, .098, .008), dict(kind="spin", axis=[0, .94, -.34], idle=0, fire=2.2, also=dict(kind="drop", by=[.10, .10, -.06])))
    with aim(r, (0, 0, 0), (0, .94, -.34)):
        r.lathe(0, 0, 0, [(0, 0), (.034, 0), (.036, .004), (.034, .009), (.020, .014)], SPOOLW, n=18)
        r.lathe(0, .009, 0, [(.022, 0), (.031, .008), (.0325, .024), (.031, .040), (.022, .048)], THREADR, n=18, soft=70)
        for i in range(4):
            r.torus(0, .0165 + .0085 * i, 0, .0318 + .0006 * (i in (1, 2)), .0013, THREADD, n=16, k=3)
        r.lathe(0, .048, 0, [(.020, 0), (.034, .005), (.036, .010), (.034, .014), (.012, .014), (.010, .010), (0, .010)], SPOOLW, n=18)
    with aim(b, (0, .078, .014), (0, .098, .007)):
        b.lathe(0, 0, 0, [(.018, -.010), (.014, .012), (.006, .016), (.006, .105), (.0085, .108), (0, .116)], STEMD, n=10)
    # a second bird on top draws the stitches tight; its tail opens and shuts like scissors
    T = (0, .186, .175)
    t = g.part("tailor", T, dict(kind="swing", axis="x", angle=.36, time=.22, also=dict(kind="tick", axis="y", angle=.16, time=1.1)))
    with t.at(0, .046, .0, rx=.12):
        seambird(t, 1.22, .085, tail=False, n=8, thread=False)
    legs(t, .010, .004, 1.25)
    with t.at(0, .058, -.060, rx=.95):
        shears(t, .115, OLIVD, .26)
        t.ball(0, 0, .004, .0125, OLIVB, sub=1)
    b.tube(curve([(.020, .150, -.012), (.030, .185, .05), (.022, .200, .12), (.006, .212, .20), (0, .205, .285), (0, .197, .305)], 3), .0021, THREADR, n=4)
    b.torus(0, .197, .305, .0085, .0026, NEEDLE, n=10, k=4, axis="z")
    b.rod((0, .189, .305), (0, .168, .300), .0032, NEEDLE, 5)
    # the stalk: over the fist and down as the grip, bound with the same thread
    cast(b, STEM, lambda t: (loft(t, [(0, .044, .035, .024, .026), (0, .034, -.01, .021, .023), (0, .026, -.055, .018, .020), (0, .026, -.088, .014, .015)], STEM, n=12, step=3), loft(t, [(0, .03, -.030, .017, .022), (0, -.02, -.039, .0165, .0205), (0, -.075, -.050, .0160, .0195), (0, -.128, -.063, .0175, .0215)], STEM, n=12, step=3)), voxel=.005, smooth=3, tris=560)
    with aim(b, (0, -.012, -.0375), (0, -.135, -.0645)) as l:
        with b.at(s=(.86, 1, 1.05)):
            N = 11
            b.lathe(0, .010, 0, [(.0195, 0)] + [(.0232 if i % 2 else .0212, .0042 * (i + .5)) for i in range(18)] + [(.0195, .0042 * 19)], THREADR, n=12, soft=60)
            b.lathe(0, l - .010, 0, [(.0225, 0), (.0245, .006), (.0225, .012), (0, .013)], SPOOLW, n=12)
    trigger(b, z=.006, y=.004, mat=THREADR, guard=STEMD, z1=.058, low=-.054)
    # a flower on the stalk's end is the hand wheel
    k = g.part("wheel", (0, .026, -.096), dict(kind="spin", axis="z", idle=0, fire=.7, also=dict(kind="open", axis="z", angle=3.1, when="reload")))
    for i in range(9):
        a = 2 * PI * i / 9
        with k.at(0, 0, -.006, rz=a):
            with k.at(rx=-PI / 2 - .30):
                slab(k, [(-.005, .008), (.005, .008), (.0125, .034), (.007, .047), (-.007, .047), (-.0125, .034)], .0038, FLUFF, bow=.003)
    k.lathe(0, 0, -.020, [(0, 0), (.010, .002), (.014, .008), (.014, .012), (.006, .020)], SEED, n=12, axis="z")
    # two small leaves where stalk and grip part
    for s in (1, -1):
        with standing(b, (s * .012, .040, -.058), (s * .75, .35, -.55), (s * .25, .9, .3)):
            slab(b, [(-.004, 0), (.004, 0), (.017, .030), (.013, .055), (0, .082), (-.013, .055), (-.017, .030)], .004, LEAFB if s > 0 else LEAFA, bow=.006)
    x = g.loose("x_bird")
    with x.at(0, -.014, .0):
        with x.at(s=2.35):
            tweet(x, 1, dict(TAILOR, cap=RUSTC, back=LEAFA, wing=LEAFA, tail=LEAFA), beak=(.012, .0085), n=8, tail=(.03, .3), wings=False, key=GILTD)
            x.lathe(0, .018, .078, [(.0042, 0), (.0046, .03), (.0040, .065), (0, .095)], NEEDLE, n=6, axis="z")
            x.tube(curve([(0, .006, -.07), (.012, .012, -.105), (-.012, .004, -.14), (.010, .010, -.18), (-.004, .004, -.215)], 3), .0036, THREADR, n=4)
    fan(g.loose("x_wing"), LEAFA, LEAFB, CREMB, n=5, L=.21)


# ================================================================ Falconer: a glove that points, a hooded falcon on the back of it, the lure on a chain round its finger
OCHRE = M("dd9a3e", .62, 0, vary=.12, scale=10, edge="ffd48c")
OCHRED = M("a8682a", .68, 0, vary=.12, scale=10, edge="dca060")
CRIMS = M("b8243c", .55, 0, vary=.08, scale=10, edge="f0788a")
CRIMSD = M("7c1a30", .62, 0, vary=.08, scale=10, edge="b84c62")
TEALE = M("2f8f8a", .5, 0, edge="8edcd0")
TEALEL = M("6fd0b8", .5, 0)
THREADC = M("fbf0d2", .6, 0, wear=0)
FSLATE = M("6f8bab", .45, .05, vary=.08, scale=9, edge="c0d4ea")
FSLATED = M("44597a", .48, .05, vary=.08, scale=9, edge="8ca4c4")
FCREAM = M("f8ecd2", .5, 0, vary=.05, edge="ffffff")
FBAR = M("4a4652", .5, 0, vary=.05, edge="8c8896")
FYEL = M("f6be34", .4, 0, edge="ffe9a0")
CHAING = M("c6ced4", .32, .55, edge="ffffff")


def linkpath(m, pts, step, r, w, mat, n=3):
    """A chain along a line: oval links, every second one turned a quarter"""
    P = [Vector(p) for p in pts]
    S = [0]
    for a, b in zip(P, P[1:]):
        S.append(S[-1] + (b - a).length)
    N = max(2, round(S[-1] / step))

    def at(s):
        for i in range(len(P) - 1):
            if s <= S[i + 1] or i == len(P) - 2:
                return P[i] + (P[i + 1] - P[i]) * ((s - S[i]) / (S[i + 1] - S[i]))
    for i in range(N):
        a, b = at(S[-1] * i / N), at(S[-1] * (i + 1) / N)
        with aim(m, (a + b) / 2, (a + b) / 2 + (b - a), roll=PI / 2 * (i % 2) + .4):
            L = (b - a).length * .70
            m.tube([(w * cos(q), L * sin(q), 0) for q in (.52, 1.57, 2.62, 3.66, 5.76)], r, mat, n=n, closed=True)


def blossom(m, r, A, B, n=5):
    """A sewn flower that lies on what Y stands on"""
    for i in range(n):
        with m.at(0, 0, 0, ry=2 * PI * i / n):
            slab(m, [(-r * .16, r * .2), (r * .16, r * .2), (r * .44, r * .72), (0, r), (-r * .44, r * .72)] if r > .02 else [(0, r * .1), (r * .42, r * .7), (0, r), (-r * .42, r * .7)], .0028, A, bow=.0012)
    m.lathe(0, 0, 0, [(r * .3, 0), (r * .24, .0028), (0, .0036)] if r > .02 else [(r * .34, .0008), (0, .0036)], B, n=8 if r > .02 else 6)


def thin_trigger(m, z, y, mat, guard, z1, low):
    """A trigger and its guard, in few faces"""
    side_loft(m, line([(z + .002, y + .004), (z - .002, y - .016), (z + .0065, y - .040)], 2), oval(.0046, .0038, 5), mat)
    side_loft(m, line([(z1, y + .008), (z1 - .008, low + .010), (z1 - .036, low), (.012, low + .018)], 2), oval(.0062, .0034, 5), guard)


def falcon(m):
    """It stands on 0,0,0 and looks along Z. No hood, no wings"""
    st = [(.018, -.024, .012, .012, .012), (.036, -.016, .033, .028, .026), (.072, -.004, .046, .040, .034), (.108, .004, .051, .043, .038), (.142, .009, .045, .037, .034), (.166, .015, .032, .029, .028), (.186, .021, .031, .031, .029), (.206, .023, .027, .027, .027), (.222, .020, .013, .014, .014)]
    S = along([((q[0] - .018) / .204, *q[1:]) for q in st])
    bars = [.074, .090, .106, .122, .138]
    ys = [.018, .030, .046, .060] + [y for q in bars for y in (q, q + .0052)] + [.156, .170, .186, .206, .222]
    n, rows = 10, []
    for y in ys:
        z, w, f, k = S((y - .018) / .204)
        rows.append([(w * cos(2 * PI * (j + .5) / n), y, z + (f if sin(2 * PI * (j + .5) / n) > 0 else k) * sin(2 * PI * (j + .5) / n)) for j in range(n)])

    def pick(i, j):
        if 1 <= j <= 2 or (j in (0, 3) and i < 14) or (j == 4 or j == 9) and i < 10:
            return FBAR if 4 <= i < 14 and i % 2 == 0 else FCREAM
        return FSLATED if i > 15 else FSLATE
    m.stack.append(m.stack[-1] @ LEAN)
    painted(m, rows, pick)
    for s in (1, -1):
        eye(m, s * .0265, .194, .034, .0072, FYEL, s=s, n=7)
        m.tube([(s * .029, .182, .039), (s * .032, .172, .032), (s * .030, .164, .026)], .0055, FBAR, n=5, r2=.002)  # the dark stripe under the eye
        with m.at(s * .024, .040, .004, rx=-.2):
            m.lathe(0, 0, 0, [(.009, -.030), (.017, -.018), (.0215, 0), (.018, .020), (.006, .030)], FCREAM, n=9)
    with m.at(0, .190, .046, rx=.15):  # a hooked beak
        side_loft(m, line([(-.004, .002), (.010, .001), (.020, -.006), (.022, -.018)], 2), oval(.0085, .0085, 6), FYEL, size=lambda t: 1 - .45 * t)
        side_loft(m, line([(.014, -.001), (.0215, -.008), (.0225, -.019), (.019, -.026)], 2), oval(.0068, .0062, 5), FBAR, size=lambda t: 1.05 - .95 * t)
    # a long barred tail
    for i in range(5):
        k = (i - 2)
        with standing(m, (k * .0055, .034, -.026 - .0015 * (2 - abs(k))), (k * .10, -.24, -1), (0, 1, 0)):
            L = .140 - .006 * abs(k)
            slab(m, [(-.007, 0), (.007, 0), (.0105, L * .8), (.007, L), (-.007, L), (-.0105, L * .8)], .0035, FSLATE if i % 2 else FSLATED, bow=.001)
            for q in (.74,):
                m.box(0, -.0022, L * q, .0185, .0044, .010, FBAR, bev=0)
            m.box(0, -.0022, L * .965, .0150, .0044, .008, FCREAM, bev=0)
    m.stack.pop()
    for s in (1, -1):  # yellow feet, straps and a bell
        m.cyl(s * .024, .0, .010, .0065, .030, FYEL, n=8)
        for a, L in ((-.45, .034), (.05, .038), (.5, .034), (PI, .020)):
            q = Vector((sin(a), 0, cos(a)))
            p = Vector((s * .024, .004, .010))
            m.tube([p, p + q * L * .55 + Y * .003, p + q * L * .85 - Y * .001], .0058, FYEL, n=4, r2=.0044)
            m.rod(p + q * L * .82, p + q * (L + .006) - Y * .010, .0036, FBAR, 3, r2=.0006)
        m.lathe(s * .024, .008, .010, [(.0075, 0), (.0095, .002), (.0095, .007), (.0075, .009)], CRIMS, n=9)
        m.lathe(s * .037, .010, .012, [(0, -.0082), (.0065, -.005), (.0082, 0), (.0065, .005), (0, .0082)], GILT, n=8)
        m.box(s * .037, .0025, .012, .0125, .0018, .0035, VOID, bev=0)


LEAN = Matrix.Translation((0, .03, .0)) @ Matrix.Rotation(.24, 4, "X") @ Matrix.Translation((0, -.03, .0))
STAND = Matrix.Translation((0, .107, .118)) @ LEAN


def fwing(m, s):
    """The folded wing, from the shoulder at 0,0,0 down and back"""
    for i, (L, dx, a, w) in enumerate(((.185, .0, .00, .013), (.170, .004, .08, .0145), (.150, .008, .17, .016), (.130, .011, .27, .017))):
        with standing(m, (s * (.002 - .002 * i), -.012, -.010 + .006 * i), (-s * (.15 - .03 * i), -1, -.58 + a), (s, .1, -.35)):
            slab(m, [(-w * .7, 0), (w * .7, 0), (w, L * .55), (w * .55, L * .85), (0, L), (-w * .65, L * .82), (-w, L * .5)], .0042, FSLATED if i < 2 else FSLATE, bow=.004)
    with standing(m, (s * .003, .014, .006), (-s * .05, -1, -.30), (s, .15, -.1)):
        slab(m, [(-.013, 0), (.0, -.008), (.014, .002), (.0235, .035), (.021, .070), (.009, .098), (-.006, .092), (-.020, .060), (-.0225, .028)], .007, FSLATE, bow=.007)
        for k in range(3):
            for q in (-.008, .008):
                with m.at(q, .0085 - .0012 * k, .030 + .022 * k):
                    m.box(0, 0, 0, .011, .0022, .0045, FCREAM, bev=0)


CUFFC = .062  # height of the arm's middle


def cuffat(u, t):
    """The flared cuff: u from the wrist (0) to its points (1), t round it, 0 is up"""
    e = .5 + .5 * cos(6 * t)
    z = .046 - .150 * u - .030 * u ** 3 * e
    r = .036 + .010 * u + .036 * u ** 2.4 + .0035 * sin(min(1, u * 2) * PI) * 0
    return (r * .95 * sin(t), CUFFC + r * cos(t), z)


@fused("flock+whip", muzzle=[0, .088, .39], L=dict(p=[0, -.026, .115]), mag=[.05, .04, .26], off=[.12, -.02, .1], act=[.03, .06, -.12], junk=[[.055, .06, .0], [-.055, .06, .0], [.036, .03, .1], [-.036, .03, .09]],
       flash=dict(kind="fan", col="#ffe6b0", size=.5), fx=[dict(kind="spark", at=[0, .22, .14], when="fire", col="#ffe08a", n=5), dict(kind="spark", at=[0, -.06, .28], when="fire", col="#e8f2ff", n=4), dict(kind="glow", at=[0, .09, .33], when="hot", col="#ffc870", n=3)])
def falconer(g):
    b = g.body
    # the glove: a palm on edge, one finger that points, three that fold, a thumb laid along the top
    def hand(t):
        loft(t, [(0, .062, .030, .034, .037), (0, .056, .075, .031, .044), (0, .042, .120, .029, .056), (0, .034, .165, .026, .062)], OCHRE, n=14, p=2.3, step=3)
        loft(t, [(.006, .078, .140, .021, .021), (.004, .086, .190, .0205, .0205), (0, .088, .245, .0185, .0190), (0, .088, .300, .0172, .0178), (0, .087, .345, .0155, .0160), (0, .086, .362, .009, .010)], OCHRE, n=12, p=2, step=3)
        for y, z, r in ((.048, .236, .0195), (.012, .230, .0190), (-.021, .216, .0170)):
            t.tube(curve([(.012, y, .130), (.016, y, z - .040), (.006, y - .001, z - .004), (-.020, y - .003, z - .004), (-.033, y - .004, z - .034), (-.026, y - .004, z - .068)], 3), r, OCHRE, n=10)
        loft(t, [(-.012, .070, .070, .018, .018), (-.027, .086, .115, .0175, .018), (-.030, .096, .160, .0165, .0165), (-.025, .100, .205, .0155, .0155), (-.021, .101, .222, .008, .009)], OCHRE, n=10, p=2, step=3)
    cast(b, OCHRE, hand, voxel=.004, smooth=3, tris=960, soft=70)
    # the cuff with its red lining, and a welt where it meets the wrist
    sheet(b, lambda u, v: cuffat(u, -v), [0, .22, .46, .68, .86, 1], lin(-PI, PI, 31), .005, CRIMS, OCHRE, 60)
    b.tube([tuple(Vector(cuffat(1, t)) + Vector((0, 0, .002))) for t in lin(-PI, PI, 31)[:-1]], .0046, GILT, n=3, closed=True)
    b.tube([Vector(cuffat(.02, t)) for t in lin(-PI, PI, 17)[:-1]], .0054, GILT, n=5, closed=True)
    out = lambda u, t, k=.002: Vector(cuffat(u, t)) + Vector((sin(t), cos(t), .35)).normalized() * k
    for u in (.86,):
        for i in range(26):  # a row of stitches
            t = 2 * PI * (i + .5) / 26
            b.rod(out(u, t, .0012), out(u, t + .11, .0012), .0016, THREADC, 3)
    # sewn flowers on both sides of it
    for s in (1, -1):
        t0 = s * 1.35
        for u, dt, r, A, B in ((.47, .0, .026, THREADC, FYEL), (.66, .52, .016, FYEL, THREADC), (.66, -.52, .016, FYEL, THREADC)):
            p = out(u, t0 + s * dt, .0010)
            nrm = (sin(t0 + s * dt), cos(t0 + s * dt), .45)
            with standing(b, p, (0, 1, 0), nrm):
                blossom(b, r, A, B)
        for d in (1, -1):
            b.tube([out(u, t0 + s * dt * d, .0010) for u, dt in ((.30, .12), (.24, .38), (.32, .62), (.46, .66), (.54, .52), (.50, .38), (.42, .42))],   .0022, TEALEL, n=3)
            for u, dt, a in ((.245, .46, .9), (.38, .70, .2)):
                q = out(u, t0 + s * dt * d, .0012)
                with standing(b, q, (0, d * s * .5 * (1 if s > 0 else -1) + .0001, -.8 + a), (sin(t0 + s * dt * d), cos(t0 + s * dt * d), .3)):
                    slab(b, [(0, 0), (.0055, .008), (0, .019), (-.0055, .008)], .0026, TEALEL, bow=.001)
    # three darts sewn down the back of the hand, a guard over the knuckles, a ring with a stone
    for y, y1 in ((.066, .060), (.044, .030), (.020, .000)):
        b.tube([(.0300, .062 + (y - .044) * .3, .062), (.0325, y, .100), (.0315, y1, .150)], .0026, CRIMS, n=4)
    with aim(b, (0, .0882, .252), (0, .0880, .268)):
        b.lathe(0, 0, 0, [(.0180, 0), (.0206, .002), (.0206, .010), (.0180, .012)], GILT, n=16)
    boss(b, .0195, .0885, .258, [(.0095, 0), (.0095, .003), (.006, .006), (0, .007)], TEALE, n=8)
    b.lathe(0, .0868, .3325, [(.0168, 0), (.0190, .001), (.0184, .008), (.0160, .009)], CRIMS, n=14, axis="z")
    # the perch: a red pad on the hand, a swivel for the straps
    b.lathe(0, .0855, .118, [(.030, 0), (.046, .008), (.047, .014), (.043, .018), (0, .020)], CRIMSD, n=20)
    b.torus(0, .1015, .118, .0455, .0032, GILT, n=18, k=4)
    with b.at(0, .107, .118):
        falcon(b)
    for s in (1, -1):  # the jesses run back to the cuff
        strap(b, curve([(s * .026, .112, .110), (s * .036, .098, .080), (s * .046, .098, .040), (s * .050, .106, .008), (s * .046, .112, -.012)], 2), .0075, .0024, CRIMS, side=(0, .4, 1), k=5)
        b.ball(s * .046, .112, -.013, .006, GILT, sub=1)
    # wings that fly up at a shot
    for s in (1, -1):
        w = g.part("wing%d" % (s > 0), tuple(round(q, 4) for q in STAND @ Vector((s * .044, .142, .002))), dict(kind="swing", axis="z", angle=s * 1.15, time=.4, also=dict(kind="beat", size=.015)))
        with w.at(rx=.24):
            fwing(w, s)
    # the hood goes back to let it look
    H = STAND @ Vector((0, .176, -.006))
    h = g.part("hood", tuple(H), dict(kind="swing", axis="x", angle=-1.0, time=.5))
    HF = Matrix.Rotation(.24, 4, "X") @ Matrix.Translation((0, .016, .028))
    h.stack.append(h.stack[-1] @ HF)
    if True:
        h.lathe(0, 0, 0, [(.0320, -.022), (.0355, -.010), (.0358, .002), (.0325, .016), (.0245, .027), (.012, .0335), (0, .0355)], CRIMS, n=18, soft=80)
        h.tube([(.0325 * cos(q), -.0205, .033 * sin(q)) for q in lin(0, 2 * PI, 17)[:-1]], .0036, GILT, n=5, closed=True)
        for s in (1, -1):
            with standing(h, (s * .0305, .002, .012), (0, 0, 1), (s, .1, .35)):
                h.lathe(0, 0, 0, [(.0165, -.004), (.0165, .003), (.0135, .006), (0, .0085)], TEALE, n=14)
                h.torus(0, .0026, 0, .0165, .0024, GILT, n=12, k=3)
                h.ball(0, .0085, 0, .0034, GILT, sub=1)
        h.tube([(0, .0355 * sin(q), .0365 * cos(q)) for q in lin(.35, PI + .3, 11)], .0024, GILT, n=4)
        h.lathe(0, .032, -.002, [(.0085, 0), (.0095, .003), (.006, .007), (.0072, .011), (.004, .014)], GILT, n=10)
        for i, (a, L, mt) in enumerate(((-1.05, .078, TEALE), (-.72, .070, THREADC), (-.36, .058, TEALE), (.0, .044, CRIMS))):
            with standing(h, (0, .043, -.003), (0, cos(a), sin(a)), (0, -sin(a), cos(a)) if a else (0, 0, 1)):
                slab(h, [(-.003, 0), (.003, 0), (.0085, L * .55), (.006, L * .85), (0, L), (-.006, L * .85), (-.0085, L * .55)], .0034, mt, bow=.002)
    h.stack.pop()
    # the lure: a coil of chain hung on the finger, two wings tied to a red pad
    P = Vector((0, .088, .304))
    l = g.part("lure", tuple(P), dict(kind="lag", axis="x", angle=.22, also=dict(kind="swing", axis="x", angle=-.7, time=.6)))
    for x, W, Hh in ((.007, .036, .148), (-.007, .044, .172)):
        o = [(x * (1 if q else 1) + .002 * sin(q * 2), .0205 - Hh / 2 + (Hh / 2) * cos(q), W * sin(q)) for q in lin(0, 2 * PI, 25)]
        linkpath(l, o, .0275, .0023, .0066, CHAING)
    y0 = -.151
    linkpath(l, [(0, y0, 0), (0, y0 - .030, .004)], .015, .0023, .0060, CHAING)
    with l.at(0, y0 - .034, .004):
        l.lathe(0, -.052, 0, [(0, 0), (.012, .002), (.0165, .018), (.0145, .038), (.007, .050), (.0045, .054)], CRIMS, n=12)
        for yy in (-.016, -.034):
            l.lathe(0, yy, 0, [(.0155, 0), (.0178, .002), (.0155, .004)], GILT, n=12)
        for s in (1, -1):
            for i, (a, L) in enumerate(((.30, .090), (.58, .074), (.88, .056))):
                with standing(l, (0, -.012, s * .008), (0, -cos(a), s * sin(a)), (1, 0, 0)):
                    slab(l, [(-.004, 0), (.004, 0), (.0105, L * .55), (.0065, L * .9), (0, L), (-.0065, L * .9), (-.0105, L * .55)], .0042, (FCREAM, FSLATE, FSLATED)[i], bow=.002)
    # the grip is the handle of a whip, plaited in two colors
    a0, a1 = Vector((0, .012, -.036)), Vector((0, -.122, -.064))
    with aim(b, a0, a1) as L:
        with b.at(s=(.86, 1, 1.12)):
            b.lathe(0, 0, 0, [(.024, -.020), (.0195, .002), (.0165, .014), (.0165, L - .012), (.019, L)], CRIMSD, n=12)
            for k in range(2):
                for d, mt in ((1, OCHRE), (-1, THREADC)):
                    b.tube([((.0180 + .0009 * cos(i * PI * .72 + (0 if d > 0 else PI))) * cos(d * (i * .75) + k * PI), .014 + (L - .030) * i / 14, (.0180 + .0009 * cos(i * PI * .72 + (0 if d > 0 else PI))) * sin(d * (i * .75) + k * PI)) for i in range(15)], .0042, mt, n=3)
            b.lathe(0, L - .014, 0, [(.0175, 0), (.0225, .003), (.0225, .010), (.016, .013), (.0235, .024), (.0215, .034), (.010, .041), (0, .042)], GILT, n=14)
            b.lathe(0, -.002, 0, [(.021, 0), (.0245, .003), (.0245, .009), (.019, .012)], GILT, n=14)
    thin_trigger(b, .006, .012, GILT, GILTD, .058, -.050)
    leash(g.loose("x_link"), g.loose("x_hook"))
    # in the street it stoops
    x = g.loose("x_bird")
    stoop(x)
    y = g.loose("x_wing")
    for i in range(6):
        t = i / 5
        with y.at(.075 + .100 * t, .024 - .002 * i, .055 - .03 * t, ry=PI - .20 - .85 * t):
            L = .15 + .10 * t
            slab(y, [(-.015, 0), (.015, 0), (.022, L * .55), (0, L), (-.020, L * .6)], .009, FSLATED if i % 2 else FSLATE, bow=.004)
            y.box(0, -.0052, L * .5, .036, .0104, .015, FCREAM, bev=0)
    with y.at(.062, .032, .05):
        slab(y, [(0, -.055), (0, .05), (.07, .070), (.14, .035), (.165, -.010), (.11, -.040), (.05, -.05)], .015, FSLATE, bow=.012)


def leash(x, h):
    """What cracks when the lure is thrown: steel links with a red strap between, and the lure itself on the end"""
    for s in (1, -1):
        x.box(s * .017, -.012, -.006, .007, .024, .088, CRIMS, bev=.002)
    x.cyl(-.024, 0, -.034, .0145, .048, GILT, n=7, axis="x")
    x.tube([(-.022, 0, .03), (-.013, 0, .018), (.013, 0, .018), (.022, 0, .03), (.022, 0, .075), (.013, 0, .088), (-.013, 0, .088), (-.022, 0, .075)], .0088, CHAING, n=4, closed=True)
    h.lathe(0, 0, -.06, [(0, -.004), (.014, 0), (.016, .02), (.024, .035), (.034, .070), (.030, .105), (.014, .130), (0, .136)], CRIMS, n=10, axis="z")
    for z in (.012, .040):
        h.lathe(0, 0, z - .004, [(.030, 0), (.0375, .004), (.030, .008)], GILT, n=10, axis="z")
    for i in range(8):
        a = 2 * PI * i / 8
        with standing(h, (.018 * cos(a), .018 * sin(a), .030), (cos(a) * .55, sin(a) * .55, 1), (cos(a), sin(a), -.4)):
            L = .175 if i % 2 else .150
            slab(h, [(-.007, 0), (.007, 0), (.020, L * .55), (.012, L * .9), (0, L), (-.012, L * .9), (-.020, L * .55)], .007, FCREAM if i % 2 else FSLATE, bow=.004)


def stoop(m):
    """A falcon on its way down: a drop with its head first, hood off, bells behind"""
    st = [(-.150, .008, .016, .012, .012), (-.09, .004, .048, .036, .040), (-.01, .0, .066, .052, .060), (.07, .004, .067, .056, .060), (.125, .010, .050, .046, .044), (.165, .014, .048, .046, .042), (.205, .012, .038, .036, .034), (.232, .008, .016, .016, .016)]
    n = 10
    R = birdrows(st, n, 2)
    painted(m, R, lambda i, j: (FSLATED if i > 7 else FSLATE) if j in (0, 1, 2, 3) or (j in (4, 9) and i < 8) else (FBAR if i % 2 and i < 8 else FCREAM))
    for s in (1, -1):
        eye(m, s * .042, .026, .188, .0115, FYEL, s=s, n=8)
        m.tube([(s * .045, .012, .196), (s * .048, -.004, .182), (s * .044, -.016, .170)], .0085, FBAR, n=5, r2=.003)
        m.cyl(s * .024, -.040, -.075, .011, .070, FYEL, n=6, axis="z", tilt=(PI, 0))
        m.ball(s * .024, -.044, -.150, .017, GILT, sub=1)
        m.box(s * .030, -.040, -.205, .010, .004, .090, CRIMS, bev=0, ry=-s * .12)
    side_loft(m, line([(.222, .010), (.244, .006), (.256, -.006), (.254, -.022)], 3), oval(.0125, .012, 7), FYEL, size=lambda t: 1 - .8 * t)
    for i in range(5):
        k = i - 2
        with m.at(k * .010, .008 + .002 * (2 - abs(k)), -.125, ry=PI + k * .075):
            slab(m, [(-.012, 0), (.012, 0), (.018, .13), (.010, .165), (-.010, .165), (-.018, .13)], .007, FSLATE if i % 2 else FSLATED, bow=.002)
            m.box(0, -.0043, .145, .031, .0086, .014, FCREAM, bev=0)
            m.box(0, -.0043, .100, .033, .0086, .014, FBAR, bev=0)


# ================================================================ Weaver Birds: a bough that bends under four woven nests, and a drum of gold wire to weave with
STRAW = M("e8c468", .7, 0, vary=.16, scale=30, edge="fff0b0")
STRAWD = M("cfa24a", .75, 0, vary=.16, scale=30, edge="e8c070")
STRAWG = M("bcc060", .7, 0, vary=.16, scale=30, edge="e0ec98")
AUBER = M("6b3f64", .42, .05, vary=.14, scale=12, edge="b888ae")
AUBERD = M("472a48", .5, .05, vary=.14, scale=12, edge="8c6088")
WIREG = M("f2c04c", .3, .6, edge="fff2bc")
RIMR = M("cf3b30", .4, .1, edge="ff9c88")
MASK = M("201e24", .35, 0, edge="5c5864")
WEAV = dict(back=M("c8b430", .42, .05, vary=.08, edge="f4ec90"), belly=YELB, wing=M("6a6a2c", .45, .05, vary=.08, edge="d8d468"), cap=YELB, cheek=MASK, beak=MASK, tail=M("8c8a34", .45, .05, edge="dcd870"))
ACAC = M("4fa88a", .5, 0, vary=.1, edge="b0ecd0")


def nest(m, path, rad, A, B, n=16, k=3, mouth=True):
    """A woven gourd: a skin of two straws, over one and under one. path: from where it hangs to its mouth; rad: how wide it is at those places"""
    S = smoothed([(*p, r) for p, r in zip(path, rad)], k)
    N = len(S)
    rows = []
    prev = Vector((1, 0, 0))
    for i, q in enumerate(S):
        a, b = Vector(S[max(0, i - 1)][:3]), Vector(S[min(N - 1, i + 1)][:3])
        t = (b - a).normalized()
        u = (prev - t * prev.dot(t)).normalized()
        prev, w = u, t.cross(u)
        row = []
        for j in range(n):
            g_ = 2 * PI * j / n
            r = q[3] * (1 + (.014 if (i + j) % 2 else -.010))
            row.append(Vector(q[:3]) + u * r * cos(g_) + w * r * sin(g_))
        rows.append(row)
    painted(m, rows, lambda i, j: A if (i + j) % 2 else B, soft=75)
    e, d = Vector(S[-1][:3]), (Vector(S[-1][:3]) - Vector(S[-2][:3])).normalized()
    if mouth:
        r = S[-1][3]
        ring(m, e, d, r * .98, r * .17, A, n=n - 2, k=4)
        with aim(m, e - d * .001, e + d):
            m.lathe(0, 0, 0, [(r * .92, 0), (0, .0024)], VOID, n=n - 2)
    return S, e, d


def wisps(m, S, n, seed, mat, L=.034):
    """Loose ends of straw that stand out of a nest"""
    import random
    rnd = random.Random(seed)
    for i in range(n):
        q = S[rnd.randrange(2, len(S) - 2)]
        a = rnd.uniform(0, 2 * PI)
        o = Vector((cos(a), rnd.uniform(-.5, .1), sin(a))).normalized()
        p = Vector(q[:3]) + o * q[3] * .93
        t = (o * .55 + Vector((-sin(a), -.7, cos(a)))).normalized()
        m.tube([p, p + t * L * .6 + o * .003, p + t * L + Vector((0, -L * .3, 0))], .0017, mat, n=3, r2=.0006)


def knot(m, p, r, mat, w=.0032):
    """Straw wound three times round a twig that runs along Z"""
    for z in (-w * 1.5, 0, w * 1.5):
        m.torus(p[0], p[1], p[2] + z, r, w * 1.1, mat, n=9, k=3, axis="z")


BOW = curve([(0, -.010, -.040), (0, .060, -.072), (0, .160, -.080), (0, .245, -.030), (0, .292, .055), (0, .305, .150), (0, .292, .245), (0, .258, .330), (0, .212, .395), (.004, .180, .440)], 3)


def on_bow(z):
    q = [p for p in BOW if p[1] > .17]
    for a, b in zip(q, q[1:]):
        if a[2] <= z <= b[2]:
            return Vector(a) + (Vector(b) - Vector(a)) * ((z - a[2]) / (b[2] - a[2]))
    return Vector(q[-1])


@fused("flock+wiregun", muzzle=[0, .055, .50], L=dict(p=[0, -.030, .13], n=[-.18, .98, .05], d=[-.74, -.1, .66]), mag=[.06, .02, .24], off=[.14, .02, .12], act=[.02, .035, -.135], junk=[[.032, .0, .055], [-.032, .0, .055], [0, .20, -.075]],
       line="#ffd060", flash=dict(kind="spit", col="#ffe89a", size=.5), fx=[dict(kind="spark", at=[0, .06, .48], when="fire", col="#ffe070", n=7), dict(kind="glow", at=[0, .01, .25], when="hot", col="#ffc850", n=4)])
def weaver_birds(g):
    b = g.body
    # the bough, bent like a crook, and the lower limb that carries the drum
    def wood(t):
        N = len(BOW)
        t.tube(BOW, .0215, AUBER, n=12, r2=.0062)
        loft(t, [(0, .010, -.045, .019, .022), (0, .002, .010, .0175, .019), (0, -.006, .070, .0165, .017), (0, -.008, .140, .0165, .0165), (0, -.002, .190, .016, .016), (0, .008, .216, .013, .014)], AUBER, n=12, p=2, step=3)
        loft(t, [(0, .02, -.036, .0175, .023), (0, -.03, -.041, .0165, .0205), (0, -.085, -.052, .0160, .0195), (0, -.122, -.061, .0195, .0235), (0, -.137, -.065, .013, .016)], AUBER, n=12, p=2, step=3)
        t.tube(curve([(0, .16, -.082), (-.008, .200, -.110), (-.018, .240, -.112)], 3), .0125, AUBER, n=8, r2=.0045)
        t.tube(curve([(0, .295, .20), (.018, .315, .235), (.040, .322, .262)], 3), .0095, AUBER, n=8, r2=.0035)
        for p, r in (((.012, .118, -.080), .015), ((-.010, .285, .045), .0145), ((.008, .012, .045), .013)):
            t.ball(*p, r, AUBER, sub=2)
    cast(b, AUBER, wood, voxel=.0045, smooth=3, tris=1080, soft=60)
    # gold thorns, and gold bands where it was mended
    for i, (z, a) in enumerate(((-.02, .5), (.075, -.7), (.115, .8), (.20, -.5), (.285, .6), (.355, -.5))):
        p = on_bow(z)
        o = Vector((sin(a), cos(a), .1))
        b.rod(p + o * .006, p + o * (.034 - .002 * i), .0046, WIREG, 6, r2=.0005)
    for y in (.085, .150):
        q = min(BOW, key=lambda p: abs(p[1] - y) + (9 if p[2] > 0 else 0))
        with aim(b, q, Vector(q) + Vector((0, 1, -.15 if y > .1 else -.35))):
            b.lathe(0, 0, 0, [(.019, -.006), (.0232, -.004), (.0232, .004), (.019, .006)], WIREG, n=14)
    b.lathe(.0040, .180, .436, [(.0075, 0), (.0085, .003), (.005, .012), (0, .020)], WIREG, n=9, axis="z")
    # sprays of small leaves
    for p, d, L in (((-.018, .240, -.112), (-.35, 1, .0), .070), ((.040, .322, .262), (.5, .25, .85), .080), ((.003, .183, .43), (.1, -.35, .9), .070), ((-.004, .306, .13), (-.75, .5, .4), .07)):
        p, d = Vector(p), Vector(d).normalized()
        w = d.cross(Y).normalized()
        b.rod(p, p + d * L, .0022, AUBERD, 3, r2=.001)
        for i in range(4):
            for s in (1, -1):
                q = p + d * L * (.18 + .24 * i)
                with standing(b, q, d * .55 + w * s, Y + d * .1):
                    l = .027 - .003 * i
                    slab(b, [(0, 0), (.0062, l * .45), (0, l), (-.0062, l * .45)], .0024, ACAC, bow=.0015)
    # four nests. Three hang and swing, the one in front looks where it shoots
    def hung(name, z, x, drop, s, A, B, ang, also=None):
        t = on_bow(z)
        m = g.part(name, tuple(t), dict(kind="lag", axis="z" if name == "nest2" else "x", angle=ang, **({"also": also} if also else {})))
        m.tube(curve([(0, -.004, 0), (x * .6, -.014, 0), (x, -drop, 0)], 2), .0036, B, n=5)
        knot(m, (0, 0, 0), .0155 if z < .2 else .0135, A)
        P = [(x, -drop + .004, 0), (x, -drop - .020 * s, 0), (x, -drop - .052 * s, 0), (x, -drop - .084 * s, .002), (x, -drop - .108 * s, .008), (x, -drop - .134 * s, .012), (x, -drop - .162 * s, .012)]
        S, e, d = nest(m, P, [.006, .030 * s, .049 * s, .046 * s, .027 * s, .0195 * s, .0225 * s], A, B, n=12, k=2)
        wisps(m, S, 7, sum(map(ord, name)), A)
        return m, e
    n1, e1 = hung("nest1", .010, .010, .022, .92, STRAW, STRAWD, .13)
    n2, e2 = hung("nest2", .105, .042, .040, 1.08, STRAW, STRAWG, .15)
    n3, e3 = hung("nest3", .205, -.034, .030, 1.12, STRAW, STRAWD, .15)
    # a bird upside down at the second one's door
    with n2.at(e2.x + .030, e2.y + .020, e2.z + .014, ry=-1.0):
        with n2.at(0, 0, 0, rx=-1.15):
            tweet(n2, .92, WEAV, tail=(.045, .22), n=8)
    # the front nest: a retort on its side, tied up twice
    F = [(0, .176, .305), (0, .165, .318), (0, .140, .336), (0, .108, .356), (0, .084, .386), (0, .070, .420), (0, .058, .452)]
    S, e, d = nest(b, F, [.010, .036, .060, .062, .040, .0275, .0315], STRAW, STRAWD, n=18, k=2)
    wisps(b, S, 12, 5, STRAW, .040)
    wisps(b, S, 5, 8, STRAWG, .040)
    for z, q in ((.315, .02), (.345, -.014)):
        p = on_bow(z)
        knot(b, tuple(p), .0125, STRAW)
        b.tube([p, p + Vector((q * .4, -.03, 0)), Vector((q, .165, z - .002))], .0036, STRAWD, n=4)
    # the bird that comes out of it
    c = g.part("weaver", (0, e.y + .004, e.z - .012), dict(kind="slide", by=[0, -.012, .07], back=.25))
    with c.at(0, -.012, .018, rx=.22):
        tweet(c, 1.0, WEAV, tail=(.02, .1), wings=False, n=10, k_=2)
        c.tube(curve([(.034, .000, .098), (.014, .016, .100), (-.010, .014, .100), (-.034, -.008, .094), (-.040, -.036, .084)], 2), .0021, STRAWG, n=4)
    # one on top that keeps watch
    p = on_bow(.165)
    t = g.part("watch", (p.x, p.y + .010, p.z), dict(kind="swing", axis="x", angle=.5, time=.3, also=dict(kind="tick", axis="y", angle=.28, time=1.2)))
    with t.at(0, .034, 0, rx=-.42, ry=.5):
        tweet(t, 1.02, WEAV, tail=(.06, .2), n=8)
    legs(t, .006, .006, 1.)
    # the drum of wire
    D = Vector((0, .004, .252))
    for s in (1, -1):
        strap(b, curve([(s * .010, .006, .196), (s * .036, .006, .206), (s * .044, .005, .228), (s * .044, .004, .256)], 3), .013, .0055, WIREG, side=Y, k=6)
        boss(b, s * .043, .004, .252, [(.0105, 0), (.0105, .005), (.007, .009), (0, .010)], WIREG, s=s, n=10)
    r = g.part("drum", tuple(D), dict(kind="spin", axis="x", idle=0, fire=1.6, also=dict(kind="drop", by=[.12, -.02, .06])))
    prof = [(.018, -.0345), (.044, -.0345), (.046, -.0325), (.044, -.0300), (.033, -.0290)]
    r.lathe(0, 0, 0, prof, RIMR, n=22, axis="x")
    r.lathe(0, 0, 0, [(a, -h) for a, h in prof[::-1]], RIMR, n=22, axis="x")
    w = [(.0335, -.0292)]
    for i in range(7):
        x = -.0292 + .0584 * i / 7
        w += [(.0392, x + .0042), (.0350, x + .0083)]
    r.lathe(0, 0, 0, w, WIREG, n=18, axis="x", soft=50)
    for s in (1, -1):
        for i in range(5):
            a = 2 * PI * i / 5
            boss(r, s * .0340, .030 * cos(a), .030 * sin(a), [(.0068, 0), (0, .0018)], STRAW, s=s, n=6)
    b.tube(curve([(.004, .030, .278), (.006, .038, .312), (.012, .050, .345), (.012, .062, .372)], 3), .0020, WIREG, n=4)
    # the grip in a plait of green grass
    with aim(b, (0, .004, -.0385), (0, -.112, -.0585)) as L:
        with b.at(s=(.86, 1, 1.08)):
            for k in range(2):
                for d_, mt in ((1, STRAW), (-1, STRAWG)):
                    b.tube([(.0200 * cos(d_ * i * .92 + k * PI), .012 + (L - .022) * i / 14, .0200 * sin(d_ * i * .92 + k * PI)) for i in range(15)], .0042, mt, n=3)
            for y in (.008, L - .006):
                b.lathe(0, y - .004, 0, [(.0195, 0), (.0238, .002), (.0238, .007), (.0195, .009)], WIREG, n=14)
    thin_trigger(b, .006, -.006, WIREG, AUBERD, .056, -.058)
    # the key: two leaves of gold
    k = g.part("key", (0, .035, -.088), dict(kind="spin", axis="z", idle=0, fire=.5, also=dict(kind="open", axis="z", angle=3.1, when="reload")))
    k.lathe(0, 0, -.036, [(0, 0), (.0062, 0), (.0062, .026), (.011, .028), (.011, .036)], WIREG, n=10, axis="z")
    for s in (1, -1):
        k.tube([(s * (.004 + .040 * sin(q / 2) ** 2), .016 * sin(q) * (1 - .3 * sin(q / 2) ** 2), -.036) for q in lin(0, 2 * PI, 13)[:-1]], .0046, WIREG, n=4, closed=True)
    # in the street
    x = g.loose("x_bird")
    with x.at(0, -.010, .02):
        tweet(x, 2.6, WEAV, n=10, wings=False, key=GILTD, tail=(.055, .3), k_=2)
        x.tube(curve([(.085, -.03, .235), (.035, .040, .262), (-.030, .040, .262), (-.085, -.02, .215), (-.10, -.05, .10)], 2), .0052, STRAWG, n=4)
    fan(g.loose("x_wing"), WEAV["wing"], WEAV["back"], YELB, n=5, L=.205)
    y = g.loose("x_peg")
    y.tube(curve([(0, 0, 0), (.012, .14, .006), (-.006, .30, .0), (.004, .43, .0), (.016, .56, .010)], 3), .030, AUBER, n=7, r2=.013)
    y.tube(curve([(-.002, .33, 0), (-.05, .42, .02), (-.075, .52, .03)], 2), .017, AUBER, n=6, r2=.007)
    for q, h, mt in ((0, .395, STRAW), (1, .425, STRAWG), (2, .455, STRAW)):
        y.torus(.004, h, 0, .034 - .002 * q, .0145, mt, n=9, k=4)
    for i in range(7):
        a = i * 2.4
        o = Vector((cos(a), 0, sin(a)))
        y.tube([Vector((0, .43, 0)) + o * .03, Vector((0, .46, 0)) + o * .085, Vector((0, .41 - .02 * (i % 3), 0)) + o * .125], .0065, STRAW if i % 2 else STRAWG, n=3, r2=.002)
    for i in range(3):
        a = i * 2.094 + .4
        y.rod((0, .12, 0), (.13 * cos(a), 0, .13 * sin(a)), .015, AUBERD, 4, r2=.009)
    for h, a in ((.22, .5), (.30, 2.6), (.52, 4.2)):
        y.rod((.004, h, 0), (.004 + .07 * cos(a), h + .035, .07 * sin(a)), .010, WIREG, 5, r2=.001)
