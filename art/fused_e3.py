"""Five things with a door in them: a castle loophole with a bow for shoulders, a window with its shutters, a ticket kiosk, a door that knocks for itself and a pantry somebody left open."""
from fuse_lib import *

K = dict(rust=0, dirt=0)


def bowed(m, since, fn, step=.05, axis=0):
    """Bends everything drawn since then: fn(point) = where it goes. Flat pieces are sliced across first so that they curve"""
    no = [0, 0, 0]
    no[axis] = 1
    for q in range(since, len(m.parts)):
        bm, mat, mm, soft = m.parts[q]
        bmesh.ops.transform(bm, matrix=mm, verts=bm.verts[:])
        xs = [v.co[axis] for v in bm.verts]
        a, b = min(xs), max(xs)
        k = int((b - a) / step)
        for i in range(1, k + 1):
            co = [0, 0, 0]
            co[axis] = a + (b - a) * i / (k + 1)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, dist=1e-6)
        for v in bm.verts:
            v.co = Vector(fn(v.co))
        bm.normal_update()
        m.parts[q] = (bm, mat, Matrix.Identity(4), soft)


def placed(m, since, base):
    """Moves everything drawn since then"""
    for q in range(since, len(m.parts)):
        bm, mat, mm, soft = m.parts[q]
        m.parts[q] = (bm, mat, base @ mm, soft)


def disc(r, n=20, x=0., y=0.):
    return [(x + r * cos(2 * PI * i / n), y + r * sin(2 * PI * i / n)) for i in range(n)]


def rrect(w, y0, y1, r, n=4):
    """A rectangle 2w wide with round corners"""
    o = []
    for cx, cy, a0 in ((w - r, y1 - r, 0), (-w + r, y1 - r, 90), (-w + r, y0 + r, 180), (w - r, y0 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            o.append((cx + r * cos(a), cy + r * sin(a)))
    return o


# ================================================================ Arrow Slit: a loophole of a small castle, with a bow for its shoulders
A_STL = Mat("66809b", .38, .4, vary=.07, wear=.45, edge="cfe0ee", **K)
A_STD = Mat("43566b", .42, .4, vary=.06, edge="a3b9cc", **K)
A_OAK = Mat("c08848", .5, vary=.14, scale=6, streak=.25, edge="ecc68e", **K)
A_BRS = Mat("dcae55", .34, .5, vary=.05, edge="ffe9b0", **K)
A_RED = Mat("b3372f", .38, .08, vary=.05, edge="ea9384", **K)
A_STR = Mat("f0e6cc", .8, vary=.05, **K)
A_OAK2 = Mat("ad7638", .5, vary=.14, scale=6, streak=.25, edge="dfb87e", **K)
A_ASH = Mat("ead9b0", .55, vary=.08, **K)
A_BRD, A_BRD2 = A_OAK.but(ao=.25), A_OAK2.but(ao=.25)
A_LEA = Mat("7c2f2a", .7, vary=.1, edge="b5695c", **K)
SZ = .335  # where the shield stands
AY = .075  # the bolt's line
WY = -.106  # the wheel on the shield


def heater():
    """The shield's outline: three merlons, straight sides, and a point like a plow's"""
    R = [(.036, .238), (.036, .194), (.07, .194), (.07, .225), (.129, .225), (.134, .15), (.136, .06), (.131, -.02), (.112, -.085), (.07, -.145), (0, -.196)]
    return [(-x, y) for x, y in R] + [(x, y) for x, y in R[-2::-1]]


def loophole(k=0., r=.0185, w=.0115, up=.152, down=-.026, side=.074):
    """The cross of the slit with a round hole at each end, k wider all round"""
    r, w, o = r + k, w + k, []
    a0 = math.asin(w / r)
    for (dx, dy), L in (((1, 0), side), ((0, 1), up - AY), ((-1, 0), side), ((0, -1), AY - down)):
        ax, ay = dy, -dx  # to the right of the arm, seen going out
        o.append((ax * w + dx * w, AY + ay * w + dy * w))
        for i in range(8):
            a = -PI + a0 + (2 * PI - 2 * a0) * i / 7
            u, v = L + r * cos(a), r * sin(a)
            o.append((dx * u - ax * v, AY + dy * u - ay * v))
    return o


def lancet(z0, z1, y0, y1, n=5):
    """A pointed arch lying in the side view, its foot at y0"""
    c, h = (z0 + z1) / 2, (z1 - z0) / 2
    s = y1 - 1.55 * h
    o = [(z0, y0), (z1, y0)]
    R = h * (1 + 1.55 ** 2) / 2
    for i in range(n + 1):
        a = math.asin(1.55 * h / R) * i / n
        o.append((z1 - R + R * cos(a), s + R * sin(a)))
    for i in range(n - 1, -1, -1):
        a = math.asin(1.55 * h / R) * i / n
        o.append((z0 + R - R * cos(a), s + R * sin(a)))
    return o


@fused("crossbow+tramdoor", muzzle=[0, AY, .56], L=dict(p=[0, -.0, .2]), sight=[0, .112, .0], butt=[0, 0, -.335], act=[0, AY, .28], back=[0, AY, .05], mag=[0, .085, .16], off=[.12, .1, -.04],
       junk=[[.03, .02, .1], [-.03, .02, .04], [.024, .01, -.26], [-.1, -.03, .285]], flash=dict(kind="ring", col="#dfe9f2", size=.26),
       fx=[dict(kind="smoke", at=[0, AY, .42], when="fire", col="#e6e2d4", n=2)])
def arrow_slit(g):
    b = g.body
    bz = lambda x: SZ - 2.6 * x * x
    bow = lambda p: (p[0], p[1], p[2] + bz(p[0]))
    n0 = len(b.parts)
    H = heater()
    hole = lambda t: t.prism(loophole(), .3, A_STL, bev=0)
    for i in range(5):  # oak boards with a shadow between them
        x0, x1 = -.122 + i * .0488, -.122 + (i + 1) * .0488 - .0016
        top = .2
        lo = lambda x: -.02 - .15 * (1 - min(1, abs(x) / .124) ** 1.7)
        cut(b, A_BRD if i % 2 else A_BRD2, lambda t: t.prism([(x0, lo(x0)), ((x0 + x1) / 2, lo((x0 + x1) / 2)), (x1, lo(x1)), (x1, top), (x0, top)], .018, A_OAK, bev=0), hole, bev=0)
    def rim(t):
        t.prism([(-.107, .172), (-.11, .06), (-.106, -.012), (-.089, -.07), (-.055, -.12), (0, -.163), (.055, -.12), (.089, -.07), (.106, -.012), (.11, .06), (.107, .172)], .3, A_STL, bev=0)
    cut(b, A_STL, lambda t: t.prism(H, .034, A_STL, bev=0), rim, bev=.0035)
    cut(b, A_STL, lambda t: t.prism(loophole(.014), .038, A_STL, bev=0), hole, bev=.003)
    b.box(0, .176, 0, .252, .012, .044, A_BRS, bev=.003)  # string course under the battlements
    bowed(b, n0, bow)
    for s in (-1, 1):  # rivets along the rim
        for x, y in ((.123, .118), (.124, .03), (.118, -.036), (.092, -.092), (.047, -.14), (.1, .202)):
            with aim(b, (s * x, y, bz(x) + .016), (s * x + s * .3 * x * 5.2, y, bz(x) + .3)):
                b.lathe(0, 0, 0, [(.0062, 0), (.0052, .003), (0, .0046)], A_BRS, n=6)
    b.lathe(0, .216, SZ + .016, [(.007, 0), (.006, .003), (0, .005)], A_BRS, n=8, axis="z")
    # limbs: they spring from the shoulders and end in loops for the string
    for s in (-1, 1):
        P = curve([(s * .05, .15, SZ - .028), (s * .118, .158, SZ - .034), (s * .19, .16, SZ - .055), (s * .258, .14, SZ - .115), (s * .29, .122, SZ - .165), (s * .318, .122, SZ - .17)], 4)
        strap(b, P, keys((0, .044), (.3, .042), (1, .014)), keys((0, .02), (.4, .016), (1, .009)), A_STD, side=Y, k=8)
        e = Vector(P[-1])
        b.ball(*e, .0095, A_BRS, sub=1)
        for i in (9, 12):
            strap(b, P[i:i + 2], .043 - .0012 * i, .019, A_BRS, side=Y, k=8)
        strap(b, P[3:7], .0455, .0225, A_RED, side=Y, k=8)  # a red cloth where the limb leaves the wall
    # tiller: an oak beam. Behind the hand it stands on two pointed arches
    n1 = len(b.parts)
    beam = [(-.322, .058), (-.27, .07), (-.2, .072), (-.13, .062), (-.08, .056), (.0, .06), (.3, .058), (.325, .05), (.325, .012), (.28, .004), (.12, -.004), (.03, -.006), (-.045, -.006), (-.075, -.012), (-.15, -.045), (-.2, -.052), (-.245, -.075), (-.3, -.09), (-.318, -.088), (-.326, -.06), (-.33, -.01), (-.328, .03)]
    cut(b, A_OAK, lambda t: t.prism(beam[::-1], .042, A_OAK, axis="x", bev=0), lambda t: (t.prism(lancet(-.298, -.226, -.058, .046), .2, A_OAK, axis="x", bev=0), t.prism(lancet(-.206, -.146, -.03, .04), .2, A_OAK, axis="x", bev=0), t.box(0, .054, .13, .013, .05, .42, A_OAK, bev=0)), bev=.0045)
    for s in (-1, 1):
        for z0, z1, y0, y1 in ((-.298, -.226, -.058, .046), (-.206, -.146, -.03, .04)):  # stone moldings round the arches
            L = lancet(z0 - .001, z1 + .001, y0 - .001, y1 + .001)
            b.tube([(s * .0205, y, z) for z, y in L], .003, A_STL, n=4, closed=True)
    bowed(b, n1, lambda p: (p[0] * keys((0, 1.12), (.33, .8), (.55, 1), (1, .95))((p[2] + .33) / .66), p[1], p[2]), step=.12, axis=2)
    strap(b, curve([(0, .062, -.3), (0, .06, -.324), (0, .03, -.333), (0, -.012, -.335), (0, -.056, -.331), (0, -.09, -.323), (0, -.094, -.3)], 3), keys((0, .034), (.2, .05), (.8, .05), (1, .034)), keys((0, .004), (.25, .012), (.75, .012), (1, .004)), A_BRS, k=12)
    for s in (-1, 1):
        strap(b, curve([(s * .0215, .03, -.115), (s * .0222, .028, -.06), (s * .0222, .026, .03), (s * .0215, .03, .11)], 4), .003, keys((0, .008), (.3, .04), (.7, .04), (1, .008)), A_STD, k=8)
        for z in (-.05, .025):
            screw(b, (s * .0235, .027, z), (s, 0, 0), .006, A_BRS)
    # brass track
    for s in (-1, 1):
        b.box(s * .0088, .056, .17, .005, .0105, .28, A_BRS, bev=.0015)
    # grip like a sword's: red leather, cord, a round pommel
    G = curve([(0, .0, -.018), (0, -.05, -.025), (0, -.1, -.04)], 5)
    strap(b, G, keys((0, .032), (.5, .034), (1, .028)), keys((0, .05), (.5, .041), (1, .037)), A_LEA, k=12)
    for i in range(2, 9):
        p = Vector(G[i])
        b.tube([(p.x + .0172 * cos(a), p.y - .004 * sin(a), p.z + .0215 * sin(a) * (1 - .015 * i)) for a in [2 * PI * j / 8 for j in range(8)]], .0013, A_BRS, n=4, closed=True)
    b.ball(0, -.117, -.0455, .023, A_BRS, sub=2, s=(.86, .82, 1.05))
    strap(b, [(0, -.097, -.039), (0, -.103, -.041)], .034, .043, A_BRS, k=12)
    trigger(b, z=.035, y=-.006, mat=A_BRS, guard=A_STD, z1=.1, low=-.058)
    # a quarter arch that carries the shield's foot, steel, with the windlass in its corner
    strap(b, curve([(0, .004, .225), (0, -.018, .262), (0, -.06, .292), (0, -.125, SZ - .02)], 5), .026, keys((0, .012), (.5, .014), (1, .018)), A_STD, k=8)
    b.cyl(0, WY, SZ - .055, .007, .08, A_BRS, n=8, axis="z")
    b.box(0, .0, SZ - .03, .06, .055, .022, A_STD, bev=.005)
    # back: straps across the boards, the grooves the grate runs in
    for y in (.145, -.05):
        strap(b, [(x, y, bz(x) - .0135) for x in (-.115, -.06, 0, .06, .115)] if y < .1 else [(x, y, bz(x) - .0135) for x in (.115, .08, .045)], .02, .007, A_STD, side=Y, k=6)
    strap(b, [(x, .145, bz(x) - .0135) for x in (-.115, -.08, -.045)], .02, .007, A_STD, side=Y, k=6)
    for s in (-1, 1):
        b.box(s * .052, .0, SZ - .036, .009, .185, .02, A_STD, bev=.002)
    # ---- moving parts
    w = g.part("wheel", (0, WY, SZ + .018), dict(kind="step", axis="z", angle=2 * PI / 5, time=.5))  # the tram's wheel for a coat of arms: it winds the string
    w.lathe(0, 0, 0, [(.0, .0), (.032, 0), (.032, .003), (0, .003)], A_RED, n=20, axis="z")
    w.lathe(0, 0, 0, [(.031, 0), (.041, .001), (.041, .005), (.036, .006), (.036, .013), (.0295, .013), (.0285, .004)], A_BRS, n=22, axis="z")
    for i in range(5):
        a = i * 2 * PI / 5 + PI / 2
        w.beam((.006 * cos(a), .006 * sin(a), .0065), (.031 * cos(a), .031 * sin(a), .0065), .0085, .006, A_BRS, bev=.001)
    w.lathe(0, 0, .002, [(.011, 0), (.011, .009), (.007, .012), (.0, .013)], A_BRS, n=12, axis="z")
    d = g.part("windlass", (0, WY, SZ - .05), dict(kind="step", axis="z", angle=2 * PI / 5, time=.5))
    d.lathe(0, 0, -.018, [(.0, 0), (.021, 0), (.021, .005), (.013, .007), (.013, .021), (.021, .023), (.021, .028), (0, .028)], A_STL, n=14, axis="z")
    d.torus(0, 0, -.009, .0135, .003, A_STR, n=12, k=4, axis="z")
    d.torus(0, 0, -.0035, .0135, .003, A_STR, n=12, k=4, axis="z")
    p = g.part("grate", (0, .152, SZ - .036), dict(kind="drop", by=[0, -.142, 0]))  # the portcullis: down while it is loaded again
    for x in (-.043, -.0215, .0215, .043):
        p.box(x, .018, 0, .007, .105, .007, A_STD, bev=.0015)
        p.lathe(x, -.004, 0, [(0, 0), (.0055, .024)], A_STL, n=4)
    for y in (.04, .074, .108):
        p.box(0, y, 0, .1, .007, .009, A_STD, bev=.0015)
    p.torus(0, .13, 0, .011, .003, A_BRS, n=12, k=5, axis="z")
    for s in (-1, 1):
        o = Vector((s * .302, .122, SZ - .168))
        n = g.part("string" + "lr"[s < 0], o, dict(kind="swing", axis="y", angle=s * -.3, time=.2))
        e = Vector((s * .003, AY + .002, .052)) - o
        n.rod((0, 0, 0), e, .0026, A_STR, 5)
        n.rod((0, 0, 0), e * .16, .0044, A_RED, 6)
        n.rod(e * .9, e, .004, A_RED, 6)
    q = g.part("bolt", (0, AY, .05), dict(kind="slide", by=[0, 0, -.12], back=.4))
    q.cyl(0, 0, 0, .0062, .385, A_ASH, n=8, axis="z")
    q.lathe(0, 0, .375, [(.007, 0), (.0095, .006), (.0095, .016), (.0065, .022), (.0065, .03)], A_BRS, n=8, axis="z")
    for r in (0, PI / 2):  # a broad head, four edges
        with q.at(0, 0, .4, rz=r + PI / 4):
            q.prism([(0, .066), (-.017, .008), (-.006, .0), (.006, .0), (.017, .008)][::-1], .003, A_STL, y=-.0015, axis="y", bev=.0007)
    fletch(q, .018, .08, .019, .005, A_RED, turn=0)
    q.box(0, -.014, -.008, .02, .024, .022, A_STD, bev=.003)


# ================================================================ Shutters: a window with its shutters open, a box of nails in flower, and a pistol behind it
S_GRN = Mat("5fb39c", .42, .05, vary=.05, wear=.4, edge="c6efe0", **K)
S_GRD = Mat("3d8574", .46, .05, vary=.06, edge="9ad6c4", **K)
S_CRM = Mat("f1e4c8", .42, .04, vary=.04, edge="fffaf0", **K)
S_TER = Mat("cf6f45", .6, 0, vary=.08, edge="f0ab86", **K)
S_BRS = Mat("d9ab52", .34, .5, vary=.05, edge="ffe9b0", **K)
S_RED = Mat("e0413a", .4, .05, vary=.04, edge="ffa79a", **K)
S_YEL = Mat("f3bd3c", .4, .05, vary=.04, edge="fff0b8", **K)
S_LEF = Mat("4c8f3e", .6, vary=.12, edge="9fce84", **K)
S_STL = Mat("b9c8cd", .34, .4, vary=.05, ao=.4, edge="eef6f8", **K)
S_LAC = Mat("fbf3e2", .85, vary=.05, ao=.6, edge="ffffff", **K)
S_SOI = Mat("5a4334", .9, vary=.2, scale=20, wear=0, **K)
S_DRK = Mat("2c4a47", .5, .15, vary=.05, edge="7fa59f", **K)
FZ, BYY = .2, .055  # the window's place, the barrel's height


@fused("nailer+tramdoor", muzzle=[0, BYY, .35], L=dict(p=[0, -.085, .165]), sight=[0, .128, -.02], mag=[0, -.05, .235], off=[.05, -.16, .08],
       junk=[[.04, .03, .02], [-.04, .03, .04], [0, .1, -.06]], flash=dict(kind="spit", col="#fff0c0", size=.3),
       fx=[dict(kind="spark", at=[0, BYY, .33], when="fire", col="#ffd890", n=4), dict(kind="smoke", at=[0, BYY, .33], when="fire", col="#efeadd", n=1)])
def shutters(g):
    b = g.body
    def win(w, y0, y1, n=14):
        return [(-w, y0), (w, y0)] + [(w * cos(PI * i / n), y1 + w * .7 * sin(PI * i / n)) for i in range(n + 1)]
    # the casement: a deep frame, a molding round the arch, a keystone, a sill
    n0 = len(b.parts)
    cut(b, S_CRM, lambda t: t.prism(win(.083, -.03, .122), .046, S_CRM, bev=0), lambda t: t.prism(win(.063, -.008, .122), .2, S_CRM, bev=0), bev=.004)
    A = [(.086 * cos(PI * i / 14), .122 + .064 * sin(PI * i / 14), .008) for i in range(15)]
    b.tube([(.086, .1, .008)] + A + [(-.086, .1, .008)], .0085, S_CRM, n=8)
    for s in (-1, 1):
        b.lathe(s * .086, .083, .008, [(0, 0), (.007, .003), (.013, .012), (.013, .018), (0, .018)], S_CRM, n=10)
    b.prism([(-.008, .168), (.008, .168), (.0125, .2), (-.0125, .2)], .05, S_TER, z=.002, bev=.003)
    b.box(0, -.043, .006, .2, .016, .068, S_CRM, bev=.004)
    placed(b, n0, Matrix.Translation((0, 0, FZ)))
    for s in (-1, 1):  # curtains, tied back
        vs, fs, N, R = [], [], 9, 7
        for j in range(R):
            v = j / (R - 1)
            y = .165 - .165 * v
            w = keys((0, .058), (.55, .017), (1, .03))(v)
            for i in range(N):
                u = i / (N - 1)
                x = .069 - w * u
                yy = min(y, .122 + .05 * math.sqrt(max(0, 1 - (x / .07) ** 2)))
                vs.append((s * x, yy, FZ - .013 + .0045 * math.sin(i * PI) + (.0055 if i % 2 else -.0035) * (1 - .5 * v)))
        for j in range(R - 1):
            for i in range(N - 1):
                a = j * N + i
                fs.append((a, a + 1, a + N + 1, a + N) if s < 0 else (a, a + N, a + N + 1, a + 1))
        b.faces(vs, fs, S_LAC, double=True, soft=70)
        b.box(s * .06, .068, FZ - .013, .022, .008, .02, S_RED, bev=.002)
    # the pistol: plaster-white casting that opens into the window
    def body(t):
        strap(t, curve([(0, .055, -.07), (0, .056, .0), (0, .054, .07), (0, .053, .14), (0, .052, .19)]), keys((0, .05), (.5, .058), (1, .05)), keys((0, .078), (.4, .084), (1, .066)), S_CRM)
        strap(t, curve([(0, .034, .1), (0, .01, .15), (0, -.018, .19)]), keys((0, .04), (1, .13)), keys((0, .05), (1, .034)), S_CRM)
        strap(t, curve([(0, .03, .004), (0, -.0, .0), (0, -.028, -.004)]), .036, keys((0, .075), (1, .05)), S_CRM)
    cast(b, S_CRM, body, voxel=.0038, tris=1150)
    # its motor sits in a flower pot
    p = g.part("pot", (0, .055, -.07), dict(kind="slide", by=[0, 0, .022], back=.18))
    p.lathe(0, 0, -.1, [(0, .003), (.012, .003), (.013, 0), (.031, 0), (.033, .003), (.0415, .066), (.049, .066), (.0505, .069), (.0505, .092), (.048, .095), (.0, .095)], S_TER, n=24, axis="z", soft=35)
    p.lathe(0, 0, .0, [(.03, -.01), (.03, .02)], S_BRS, n=16, axis="z")
    p.torus(0, 0, -.081, .0365, .0022, S_CRM, n=22, k=4, axis="z")
    # ridge tiles down its back
    for i in range(6):
        z = .002 + i * .027
        q = Vector((0, .0905 - .0009 * i, z))
        hoops = [(.0215 * cos(PI * k / 8), .0125 * sin(PI * k / 8)) for k in range(9)]
        vs = [(x * k, q.y + y * k + (0 if e else .0), z + (.03 if e else 0)) for e, k in ((0, 1.12), (1, .93)) for x, y in hoops]
        solid(b, vs, [tuple(range(9)), tuple(range(9, 18)), (0, 8, 17, 9)] + [(k, k + 1, k + 10, k + 9) for k in range(8)], S_TER, 50)
    # louvers in its flanks, brass seams
    for s in (-1, 1):
        for i in range(4):
            with b.at(s * .0285, .058, .022 + i * .02, rx=.5):
                b.box(0, -.018, 0, .004, .036, .0085, S_DRK, bev=.001)
                b.box(s * .002, -.019, .005, .006, .038, .0035, S_GRN, bev=.001)
        screw(b, (s * .0275, .058, .125), (s, 0, .06), .0062, S_BRS)
        screw(b, (s * .0265, .052, -.03), (s, 0, -.05), .0062, S_BRS)
    # a grip of slats like a blind pulled up
    G = curve([(0, -.012, -.002), (0, -.06, -.008), (0, -.118, -.024)], 8)
    strap(b, G, keys((0, .027), (1, .029)), keys((0, .043), (.5, .036), (1, .038)), S_GRD, k=10)
    for i in range(1, 15, 2):
        q = Vector(G[i])
        d = (Vector(G[i + 1]) - q).normalized()
        strap(b, [q - d * .0052, q + d * .001, q + d * .004], keys((0, .032), (.6, .038), (1, .03)), keys((0, .044), (.6, .05), (1, .042)), S_GRN, k=10)
    strap(b, [Vector(G[-1]) - Vector((0, .0, 0)), Vector(G[-1]) + Vector((0, -.011, -.003))], .038, .05, S_BRS, k=12)
    trigger(b, z=.045, y=-.004, mat=S_RED, guard=S_BRS, z1=.112, low=-.056)
    # barrel: a brass tap of a thing with a stepped nose
    b.lathe(0, BYY, .19, [(.03, 0), (.03, .012), (.02, .02), (.018, .07), (.018, .105), (.024, .11), (.026, .118), (.026, .138), (.022, .146), (.0125, .146), (.0115, .11)], S_BRS, n=20, axis="z")
    b.cyl(0, BYY, .3, .012, .006, HOLE, n=12, axis="z")
    b.tube([(0, BYY + .024, .318), (0, .118, .318)], .0018, S_BRS, n=5)
    b.ball(0, .121, .318, .0045, S_RED, sub=1)
    mirror(lambda s: b.box(s * .0095, .09, -.022, .004, .043, .006, S_BRS, bev=.001))
    # a baluster under the sill for the left hand
    b.box(0, -.047, .166, .046, .014, .046, S_CRM, bev=.003)
    b.lathe(0, -.143, .166, [(0, 0), (.019, 0), (.0205, .004), (.0205, .009), (.014, .013), (.0125, .017), (.0195, .032), (.0215, .043), (.018, .06), (.0125, .078), (.0115, .083), (.0175, .087), (.0175, .098)], S_GRN, n=16)
    b.ball(0, -.147, .166, .009, S_BRS, sub=1)
    # ---- the box of nails in flower: it comes off when it is empty
    x = g.part("box", (0, -.05, FZ + .056), dict(kind="drop", by=[0, -.11, .05]))
    cut(x, S_TER, lambda t: t.box(0, -.034, 0, .184, .05, .054, S_TER, bev=0, taper=(1.09, 1.2)), lambda t: t.box(0, .006, 0, .188, .03, .052, S_TER, bev=0), bev=.0035)
    x.box(0, .001, 0, .19, .006, .054, S_SOI, bev=0)
    for s in (-1, 1):
        x.box(s * .062, -.012, .0315, .034, .016, .004, S_CRM, bev=.002)
        x.tube(curve([(s * .05, -.03, -.03), (s * .05, -.05, -.012), (s * .05, -.052, .014), (s * .05, -.03, .031), (s * .05, .004, .036)], 3), .0036, S_BRS, n=6)
    x.prism([(0, -.022), (.012, -.008), (.011, -.001), (.005, .0015), (0, -.003), (-.005, .0015), (-.011, -.001), (-.012, -.008)], .005, S_RED, z=.0315, bev=.001)
    H = [(-.086, .066, .006, 0), (-.064, .045, -.012, 1), (-.045, .072, .008, 0), (-.026, .03, -.009, 0), (0, .02, .012, 1), (.026, .032, -.008, 0), (.045, .07, .009, 1), (.064, .048, -.012, 0), (.086, .062, .006, 0)]
    for k, (u, h, w, c) in enumerate(H):
        t = Vector((u * .06, 0, w * .4 + .002))
        a, e = Vector((u, 0, w)), Vector((u + t.x, h, w + t.z))
        x.rod(a, e, .0022, S_STL, 5)
        with aim(x, e, e + Vector((u * .5, .1, .03)), roll=k):
            x.prism([((.0098 if i % 2 else .0062) * cos(PI * i / 5), (.0098 if i % 2 else .0062) * sin(PI * i / 5)) for i in range(10)][::-1], .0032, S_YEL if c else S_RED, y=0, axis="y", bev=0)
            x.lathe(0, .003, 0, [(.004, 0), (.003, .002), (0, .003)], S_RED if c else S_YEL, n=6)
        for j in (0, 1):
            r = k * 2.3 + j * 2.6
            m = a.lerp(e, .3 + .22 * j)
            L = .017
            d, o = Vector((cos(r), .55, sin(r))) * L, Vector((-sin(r), 0, cos(r))) * L * .33
            x.faces([m, m + d * .5 + o, m + d, m + d * .5 - o], [(0, 1, 2, 3)], S_LEF, double=True)
    # ---- the two leaves, higher at the free side, a heart cut in each
    for s in (-1, 1):
        q = g.part("leaf" + "lr"[s < 0], (s * .092, 0, FZ + .02), dict(kind="swing", axis="y", angle=s * .5, time=.28))
        for y in (-.012, .1):
            q.cyl(0, y, 0, .0055, .026, S_BRS, n=8)
        with q.at(0, 0, 0, ry=-s * math.radians(30)):
            top = [(.112, .192), (.09, .189), (.066, .181), (.043, .168), (.023, .151), (.006, .128)]
            O = [(.006, -.036), (.112, -.036)] + top
            heart = [(0, -.014), (.0135, .001), (.0125, .009), (.006, .0115), (0, .006), (-.006, .0115), (-.0125, .009), (-.0135, .001)]
            f = lambda P: [(s * u, v) for u, v in P]
            cut(q, S_GRN, lambda t: t.prism(f(O), .015, S_GRN, bev=0), lambda t: (t.prism(f([(.021, -.02), (.097, -.02), (.097, .108), (.021, .108)]), .1, S_GRN, bev=0), t.prism([(s * .074 + u, .143 + v) for u, v in heart], .1, S_GRN, bev=0)), bev=.0025)
            for i in range(8):
                with q.at(s * .059, -.0125 + i * .0162, 0, rx=.72):
                    q.box(0, -.008, 0, .078, .0165, .0035, S_GRN, bev=0)
            q.box(s * .059, -.012, .0095, .005, .112, .004, S_CRM, bev=.001)
            for y in (-.0, .112):
                q.box(s * .028, y - .005, .0085, .05, .01, .003, S_BRS, bev=.001)
            q.lathe(s * .105, .044, .007, [(.004, 0), (.003, .006), (.0055, .009), (.0045, .013), (0, .014)], S_BRS, n=8, axis="z")


# ================================================================ Ticket Window: a kiosk threaded on a rifle, with its lamp, its counter and its roll of tickets
T_MAH = Mat("8a3b26", .36, .05, vary=.14, scale=6, streak=.2, edge="d58a63", **K)
T_MAD = Mat("5f2619", .4, .05, vary=.12, scale=6, edge="a5614a", **K)
T_BRS = Mat("dcae54", .33, .5, vary=.05, edge="ffe9b0", **K)
T_GRN = Mat("1f8f63", .16, .05, vary=.04, edge="9fe6c4", **K)
T_CRM = Mat("f3e6c4", .6, 0, vary=.04, edge="fffaf0", **K)
T_SAL = Mat("e8876a", .6, 0, vary=.04, edge="ffc9b4", **K)
T_SIL = Mat("d3dadd", .28, .5, edge="ffffff", **K)
T_LIT = Mat("ffdf9a", .4, glow=.9, wear=0, dirt=0, vary=.05)
T_WIN = Mat("ffb351", .5, glow=.32, wear=0, dirt=0, vary=.1)
T_STL = Mat("6d7c86", .36, .5, vary=.06, edge="c8d6de", **K)
KZ, TY = .37, .04


@fused("repeater+tramdoor", muzzle=[0, TY, .62], L=dict(p=[0, -.02, .2]), sight=[0, .098, .0], butt=[0, -.03, -.37], mag=[-.06, .02, .1], off=[-.16, -.04, .0],
       junk=[[.03, .0, .06], [.03, .03, .2], [.024, -.05, -.28]], flash=dict(kind="star", col="#ffe2a0", size=.36),
       fx=[dict(kind="glow", at=[0, .2, .44], when="always", col="#ffdc90", n=3), dict(kind="smoke", at=[0, TY, .6], when="fire", col="#efe6d2", n=2)])
def ticket_window(g):
    b = g.body
    at = lambda a, r, y: (r * sin(a), y, KZ + r * cos(a))  # round the kiosk, 0 is its front
    def shell(m, a0, a1, y0, y1, r, th, mat, n=8, soft=50):
        """A piece of round wall from angle a0 to a1"""
        vs = [at(a0 + (a1 - a0) * i / n, rr, y) for i in range(n + 1) for rr, y in ((r, y0), (r, y1), (r - th, y1), (r - th, y0))]
        fs = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(n) for j in range(4)]
        solid(m, vs, fs + [(0, 1, 2, 3), tuple(4 * n + j for j in range(4))], mat, soft)
    # the lower half: a paneled tub that narrows like a pulpit to a brass drop
    b.lathe(0, 0, KZ, [(0, -.128), (.02, -.126), (.034, -.114), (.044, -.096), (.066, -.082), (.071, -.074), (.071, -.068), (.076, -.066), (.076, -.008), (.08, -.004), (.08, .002), (0, .002)], T_MAH, n=22, soft=35)
    b.lathe(0, 0, KZ, [(0, -.156), (.007, -.152), (.0095, -.144), (.006, -.136), (.012, -.13), (.016, -.124), (0, -.12)], T_BRS, n=12)
    for i in range(9):
        a = 2 * PI * (i + .5) / 9
        if abs(a - PI) > .35:
            shell(b, a - .25, a + .25, -.058, -.016, .0782, .004, T_MAD, 3)
    b.torus(0, -.0745, KZ, .0735, .0036, T_BRS, n=22, k=4)
    # counter: a half moon of brass-edged wood before the window
    C = [at(-1.45 + 2.9 * i / 16, .104, 0) for i in range(17)]
    b.prism([(x, z) for x, y, z in C] + [(.05, KZ - .02), (-.05, KZ - .02)], .009, T_MAH, y=.001, axis="y", bev=.002)
    b.tube([(x * 1.012, .0055, KZ + (z - KZ) * 1.012) for x, y, z in C], .0052, T_BRS, n=6)
    for a in (-.75, .75):  # brackets under it
        with b.at(*at(a, .08, 0), ry=a):
            b.prism([(-.004, 0), (.021, 0), (.018, -.008), (.006, -.014), (.002, -.03), (-.004, -.034)], .008, T_BRS, axis="x", bev=.0015)
    # the grille: bars all round the front with a round-headed hole to speak through
    for i in range(-7, 8):
        a = i * .205
        x = .0735 * sin(a)
        y0 = .008 if abs(i) > 2 else .086 + (.036 * math.sqrt(max(0, 1 - (x / .0335) ** 2)))
        b.rod(at(a, .0735, y0), at(a, .0735, .15), .0026, T_BRS, 5)
    b.tube([at(math.asin(u / .0735), .0745, v) for u, v in [(.0335, .008), (.0335, .05)] + [(.0335 * cos(PI * k / 12), .086 + .036 * sin(PI * k / 12)) for k in range(13)] + [(-.0335, .05), (-.0335, .008)]], .0042, T_BRS, n=6)
    for s in (-1, 1):
        b.tube([at(s * (.5 + .97 * k / 5), .0742, .1) for k in range(6)], .0024, T_BRS, n=5)
        # lit panes behind, with a gap between them for the eye
        shell(b, s * 1.55, s * 2.86, .004, .15, .073, .004, T_WIN, 7)
        for a in (1.52, 2.18, 2.88):
            with b.at(*at(s * a, .073, 0), ry=s * a):
                b.box(0, .0, 0, .009, .152, .012, T_MAH, bev=0)
        b.tube([at(s * (1.55 + 1.31 * k / 6), .0745, .1) for k in range(7)], .0026, T_MAH, n=5)
    # cornice, sign band, a low roof in standing seams
    b.lathe(0, 0, KZ, [(0, .144), (.077, .144), (.08, .148), (.08, .168), (.086, .171), (.093, .178), (.0935, .184), (.082, .189), (.07, .199), (.048, .212), (.02, .219), (0, .22)], T_MAH, n=22, soft=35)
    b.lathe(0, 0, KZ, [(.0935, .1775), (.096, .18), (.096, .1845), (.0925, .187)], T_BRS, n=22)
    b.torus(0, .1475, KZ, .08, .0024, T_BRS, n=22, k=4)
    b.lathe(0, 0, KZ, [(.016, .216), (.017, .223), (.008, .227), (.0125, .236), (.008, .245), (0, .248)], T_BRS, n=12)
    b.cyl(0, .1425, KZ, .06, .002, T_LIT, n=16)
    with b.at(0, .1605, KZ + .0785, rx=0):  # window number 1, on enamel
        b.lathe(0, 0, 0, [(.0175, 0), (.0175, .004), (.0145, .006)], T_BRS, n=16, axis="z")
        b.cyl(0, 0, 0, .0148, .0052, T_CRM, n=16, axis="z")
        b.box(.0008, -.0085, .0055, .0036, .017, .0012, T_GRN, bev=0)
        b.box(-.0022, .0043, .0055, .0055, .003, .0012, T_GRN, bev=0, rz=.7)
        b.box(.0008, -.0095, .0055, .0105, .0027, .0012, T_GRN, bev=0)
    # barrel, with a sleeve where it leaves the window
    b.lathe(0, TY, .1, [(.02, 0), (.02, .035), (.0145, .045), (.0145, .4), (.0125, .44), (.0125, .478), (.0175, .488), (.019, .5), (.0165, .503), (.0095, .5), (.009, .47)], T_STL, n=18, axis="z")
    b.cyl(0, TY, .585, .0092, .004, HOLE, n=12, axis="z")
    for z in (.15, .456):
        b.lathe(0, TY, z, [(.0145, 0), (.019, .002), (.019, .012), (.0145, .014)], T_BRS, n=18, axis="z")
    b.box(0, .054, .57, .0035, .042, .008, T_BRS, bev=.001)
    b.ball(0, .098, .57, .0038, T_CRM, sub=1)
    # stock: straight at the wrist, ending in a banister's scroll
    def stock(t):
        strap(t, curve([(0, .01, -.345), (0, .012, -.26), (0, .006, -.17), (0, .002, -.07), (0, .012, .02), (0, .008, .1)]), keys((0, .036), (.4, .038), (.7, .032), (1, .04)), keys((0, .05), (.5, .045), (.75, .042), (1, .062)), T_MAH)
        strap(t, curve([(0, -.056, -.318), (0, -.045, -.25), (0, -.012, -.16), (0, .0, -.09)]), .034, keys((0, .055), (.5, .05), (1, .03)), T_MAH)
        strap(t, curve([(0, .012, -.352), (0, -.02, -.352), (0, -.066, -.345)]), .036, .03, T_MAH)
        t.cyl(-.022, -.083, -.322, .036, .044, T_MAH, n=20, axis="x")
        strap(t, curve([(0, .004, .1), (0, -.004, .16), (0, -.01, .23), (0, -.03, .3)]), keys((0, .042), (1, .036)), keys((0, .05), (.6, .038), (1, .044)), T_MAH)
    cast(b, T_MAH, stock, voxel=.0038, tris=1050)
    strap(b, curve([(0, .036, -.336), (0, .026, -.3585), (0, -.012, -.363), (0, -.052, -.359)], 4), keys((0, .03), (.3, .04), (.8, .04), (1, .03)), keys((0, .006), (.3, .016), (.8, .016), (1, .006)), T_BRS, k=8)
    for s in (-1, 1):
        S = [(s * .0222, -.083 + r * sin(a), -.322 + r * cos(a)) for r, a in [(.008 + .0205 * k / 16, 1.2 + k * .62) for k in range(17)]]
        b.tube(S, .0026, T_BRS, n=4)
        b.lathe(s * .021, -.083, -.322, [(.008, 0), (.007, .004), (0, .006)], T_BRS, n=10, axis="x") if s > 0 else boss(b, -.021, -.083, -.322, [(.008, 0), (.007, .004), (0, .006)], T_BRS, s=-1, n=10)
    # brass lock with a window of its own
    cut(b, T_BRS, lambda t: t.prism([(-.035, .034), (-.02, .047), (.09, .056), (.118, .056), (.13, .046), (.13, -.012), (.118, -.02), (.0, -.024), (-.02, -.016), (-.035, .0)][::-1], .05, T_BRS, axis="x", bev=0), lambda t: (t.box(.026, .012, .05, .012, .024, .075, T_BRS, bev=0), t.box(0, .054, .02, .012, .04, .05, T_BRS, bev=0)), bev=.004)
    for z in (-.018, .115):
        screw(b, (.025, .02, z), (1, 0, 0), .0055, T_STL)
        screw(b, (-.025, .02, z), (-1, 0, 0), .0055, T_STL)
    for i in range(5):  # rounds seen in the lock
        b.cyl(.018, .024, .02 + i * .0145, .0052, .011, T_CRM if i % 2 else T_GRN, n=8, axis="z")
    mirror(lambda s: b.box(s * .008, .048, .0, .004, .055, .006, T_BRS, bev=.001))
    trigger(b, z=.03, y=-.018, mat=T_STL, guard=None)
    # a swan's neck from the back of the cornice, over the roof
    N = curve([(0, .165, KZ - .076), (0, .2, KZ - .104), (0, .262, KZ - .082), (0, .294, KZ + .0), (0, .29, KZ + .078), (0, .262, KZ + .108)], 5)
    b.tube(N, .0052, T_BRS, n=6)
    b.ball(*N[0], .011, T_BRS, sub=1)
    # ---- moving parts
    q = g.part("lamp", N[-1], dict(kind="lag", axis="x", angle=.35))
    with q.at(0, 0, 0, s=(1.42, 1, .92)):
        q.lathe(0, 0, 0, [(.052, -.064), (.051, -.05), (.043, -.033), (.028, -.02), (.012, -.014), (0, -.013)], T_GRN, n=20, soft=60)
        q.lathe(0, 0, 0, [(0, -.02), (.026, -.026), (.04, -.038), (.0485, -.053), (.0495, -.063)], T_CRM, n=16, soft=60)
        q.torus(0, -.064, 0, .0512, .0026, T_BRS, n=20, k=4)
    q.lathe(0, 0, 0, [(.012, -.016), (.012, -.008), (.006, -.003), (.006, .004), (0, .006)], T_BRS, n=10)
    q.ball(0, -.043, 0, .0165, T_LIT, sub=1, s=(1.7, 1, 1))
    q.tube([(.045, -.05, .0), (.045, -.088, .0)], .0012, T_BRS, n=4)
    q.ball(.045, -.09, 0, .0045, T_BRS, sub=1)
    R, rz, ry = .047, .085, .004
    w = g.part("roll", (-.047, ry, rz), dict(kind="step", axis="x", angle=.9, time=.3))
    w.cyl(-.015, 0, 0, R, .03, T_CRM, n=24, axis="x", bev=.002)
    for r in (.039, .029):
        w.torus(-.0152, 0, 0, r, .0011, T_SAL, n=20, k=4, axis="x")
    w.cyl(-.02, 0, 0, .0165, .012, T_BRS, n=16, axis="x", bev=.002)
    for i in range(3):
        a = i * 2 * PI / 3
        w.rod((-.0195, .005 * cos(a), .005 * sin(a)), (-.0195, .0435 * cos(a), .0435 * sin(a)), .003, T_BRS, 4, r2=.002)
    b.cyl(-.066, ry, rz, .005, .05, T_STL, n=8, axis="x")
    e = g.part("strip", (0, 0, 0), dict(kind="slide", by=[0, -.0, .02], back=.3))
    P = [(ry + R * cos(a), rz + R * sin(a)) for a in (-.3, 0)] + [(.0495, .16), (.044, .25)]
    path = curve([(-.047, y, z) for y, z in P] + [(-.047, .03, .31), (-.047, .0165, .37), (-.047, .0155, .44), (-.047, .0135, .468), (-.047, -.0, .487), (-.047, -.022, .492), (-.047, -.046, .488), (-.047, -.066, .498), (-.047, -.078, .515)], 3)
    for k in range(0, len(path) - 1, 3):
        strap(e, path[k:k + 4], .027, .0017, T_SAL if (k // 3) % 2 else T_CRM, k=4, sq=.3)
    v = g.part("lever", (0, -.014, .062), dict(kind="swing", axis="x", angle=-.7, time=.45))  # shaped like the handle of a conductor's punch
    strap(v, curve([(0, .004, .006), (0, -.03, .012), (0, -.066, .0), (0, -.086, -.04), (0, -.082, -.09), (0, -.06, -.125), (0, -.05, -.15)], 3), keys((0, .018), (.3, .013), (1, .017)), keys((0, .016), (.3, .009), (1, .007)), T_STL, k=8)
    strap(v, curve([(0, -.012, -.016), (0, -.04, -.03), (0, -.05, -.07), (0, -.04, -.1), (0, -.044, -.13)], 3), .012, .007, T_STL, k=8)
    v.ball(0, -.0535, -.152, .0085, T_BRS, sub=1)
    c = g.part("bell", (.056, .01, KZ + .073), dict(kind="slide", by=[0, -.006, 0], back=.15))
    b.lathe(.056, .01, KZ + .073, [(.019, 0), (.019, .003), (.0165, .005), (.015, .012), (.009, .018), (0, .02)], T_SIL, n=16)
    c.lathe(0, 0, 0, [(.0028, .018), (.0028, .026), (.0055, .027), (.005, .031), (0, .032)], T_BRS, n=8)


# ================================================================ Knock Knock: a cellar door that brings its own battering ram, and does not wait
D_BLU = Mat("3d6093", .42, .08, vary=.1, scale=5, streak=.25, wear=.4, edge="8fb0e2", ao=.55, **K)
D_BL2 = Mat("34548a", .44, .08, vary=.1, scale=5, streak=.25, wear=.4, edge="7f9fd2", ao=.55, **K)
D_IRN = Mat("59616b", .42, .45, vary=.08, edge="b9c3cc", **K)
D_BRZ = Mat("c98c48", .33, .5, vary=.08, wear=.4, edge="ffd99a", **K)
D_BRD = Mat("93602f", .4, .5, vary=.1, edge="dba564", **K)
D_HRN = Mat("ecd6a6", .4, .05, vary=.08, scale=9, edge="fffaf0", **K)
D_SHL = Mat("c9402f", .45, .05, vary=.05, edge="f59a86", **K)
D_STE = Mat("c4ced4", .3, .5, edge="ffffff", **K)
D_AMB = Mat("ffc163", .5, glow=.7, wear=0, dirt=0, vary=.05)
D_LEA = Mat("d8a04a", .7, vary=.1, edge="f4d08c", **K)
DX, DZ, RY = .13, .165, .015  # the middle of the door, how far ahead of the fists, the ram's height


@fused("thumper+tramdoor", muzzle=[DX, RY, .5], L=dict(p=[.26, 0, 0], d=[.4, .1, .9]), junk=[[DX + .2, .3, .13], [DX - .21, .3, .13], [DX, -.33, .27]], mag=[.32, .02, .02], off=[.1, 0, -.1], act=[DX, .27, .1],
       flash=dict(kind="ring", col="#ffd9a0", size=.7), fx=[dict(kind="smoke", at=[DX, RY + .16, .24], when="fire", col="#d8d2c4", n=4), dict(kind="smoke", at=[DX, RY - .16, .26], when="fire", col="#d8d2c4", n=4), dict(kind="spark", at=[DX, RY, .5], when="fire", col="#ffcf80", n=6)])
def knock_knock(g):
    b = g.body
    W, B, T = .298, -.4, .235
    topy = lambda x: T + .15 * max(0, 1 - (abs(x) / W) ** 2.3) ** .5
    base = Matrix.Translation((DX, 0, DZ)) @ Matrix.Rotation(-.22, 4, "X")
    n0 = len(b.parts)
    for i in range(6):  # heavy boards, worn along the edges
        x0, x1 = -W + i * W / 3 + .0008, -W + (i + 1) * W / 3 - .0008
        b.prism([(x0, B), (x1, B)] + [(x1 + (x0 - x1) * k / 5, topy(x1 + (x0 - x1) * k / 5)) for k in range(6)], .044, D_BL2 if i % 2 else D_BLU, bev=.006)
    # iron band round the leaf
    E = [(-W, B + .02), (-W, -.1), (-W, .1), (-W, T - .02)] + [(-W * cos(PI * k / 16), topy(W * cos(PI * k / 16))) for k in range(1, 16)] + [(W, T - .02), (W, .1), (W, -.1), (W, B + .02)]
    strap(b, [(x * 1.01, y + (.004 if y > T else 0), 0) for x, y in E], .058, .013, D_IRN, side=Z, k=6)
    # a bronze shoe along the foot
    cut(b, D_BRZ, lambda t: t.box(0, B - .012, 0, 2 * W + .026, .072, .062, D_BRZ, bev=0), lambda t: t.box(0, B, 0, 2 * W, .2, .044, D_BRZ, bev=0), bev=.004)
    for i in range(6):
        b.lathe(-W + (i + .5) * W / 3, B + .025, .03, [(.0095, 0), (.008, .004), (0, .0065)], D_IRN, n=8, axis="z")
    # strap hinges: forged leaves that split in two and curl
    for y in (.205, -.235):
        for s in (-1, 1):
            x = lambda u: s * (W - u)
            L = [(x(-.004), y, .026), (x(.05), y, .0265), (x(.11), y, .0265), (x(.175), y, .0265)]
            strap(b, L, keys((0, .046), (.7, .034), (1, .026)), .0085, D_IRN, side=Y, k=6)
            for e in (-1, 1):
                C = curve([(x(.075), y + e * .012, .0265), (x(.115), y + e * .028, .0265), (x(.135), y + e * .05, .0265), (x(.118), y + e * .066, .0265), (x(.1), y + e * .055, .0265)], 2)
                b.tube(C, .0065, D_IRN, n=5, r2=.004)
                b.ball(*C[-1], .0085, D_IRN, sub=1)
            b.prism([(x(.17), y - .02), (x(.215), y), (x(.17), y + .02), (x(.18), y)][::(-1 if s > 0 else 1)], .009, D_IRN, z=.0265, bev=.002)
            for u in (.022, .07, .15):
                b.lathe(x(u), y, .029, [(.0085, 0), (.007, .004), (0, .006)], D_BRZ, n=8, axis="z")
    # knuckles of the hinges on one side, a ring latch on the other
    for y in (.205, -.235):
        b.cyl(-W - .016, y - .034, .012, .013, .068, D_IRN, n=12, bev=.002)
        for e in (-.043, .034):
            b.lathe(-W - .016, y + e, .012, [(0, 0), (.0095, 0), (.0095, .005), (.005, .009), (0, .009)], D_BRZ, n=8)
    # the peephole
    b.lathe(0, .285, .021, [(.036, 0), (.036, .005), (.03, .01), (.022, .011), (.02, .004)], D_BRZ, n=18, axis="z")
    b.cyl(0, .285, .02, .021, .004, D_AMB, n=14, axis="z")
    b.cyl(0, .285, -.026, .021, .004, D_AMB, n=14, axis="z")
    b.lathe(0, .285, -.022, [(.02, -.004), (.022, -.01), (.03, -.009), (.034, 0)], D_BRZ, n=16, axis="z") 
    # behind: two battens and a brace
    for y in (.185, -.265):
        b.box(0, y - .034, -.034, 2 * W - .05, .068, .024, D_BL2, bev=.005)
        for x in (-.22, -.1, .1, .22):
            b.lathe(x, y, -.0455, [(0, -.0055), (.0065, -.004), (.0085, 0)], D_BRZ, n=8, axis="z")
    b.beam((-.2, -.235, -.033), (.2, .155, -.033), .058, .02, D_BLU, bev=.005)
    placed(b, n0, base)
    zb = lambda y: DZ + y * math.tan(-.22) * -1
    # collar: the housing of a six-shot drum let into the boards
    b.lathe(DX, RY, DZ - .052, [(.062, 0), (.115, 0), (.125, .01), (.14, .03)], D_IRN, n=24, axis="z")
    b.lathe(DX, RY, DZ - .01, [(.196, 0), (.196, .035), (.188, .046), (.18, .05), (.17, .05), (.17, .03)], D_BRZ, n=26, axis="z", soft=35)
    d = g.part("drum", (DX, RY, DZ + .02), dict(kind="step", axis="z", angle=PI / 3, time=.5))
    d.lathe(0, 0, 0, [(.168, 0), (.168, .026), (.162, .032), (.104, .032), (.098, .026), (.074, .026), (.068, .03), (.057, .03), (.055, 0)], D_IRN, n=24, axis="z", soft=35)
    for i in range(6):
        a = i * PI / 3 + PI / 6
        x, y = .134 * cos(a), .134 * sin(a)
        d.lathe(x, y, .032, [(.0225, 0), (.0215, .010), (.0165, .0145), (0, .016)], D_SHL, n=10, axis="z")
        d.lathe(x, y, .03, [(.0305, 0), (.0305, .005), (.0265, .0065)], D_BRZ, n=10, axis="z")
        a += PI / 6
        d.lathe(.134 * cos(a), .134 * sin(a), .03, [(.007, 0), (.006, .004), (0, .006)], D_BRZ, n=8, axis="z")
    # ---- the ram: an iron bolt, a bronze forehead, two horns
    q = g.part("ram", (DX, RY, .325), dict(kind="slide", by=[0, 0, .17], back=.45))
    q.lathe(0, 0, -.375, [(0, 0), (.036, 0), (.047, .008), (.047, .03), (.04, .036), (.04, .05), (.047, .056), (.05, .06), (.05, .375)], D_BRD, n=18, axis="z")
    for a in (0, PI / 2, PI, 1.5 * PI):  # keys that run in the collar
        q.beam((.05 * cos(a), .05 * sin(a), -.24), (.05 * cos(a), .05 * sin(a), -.01), .012, .012, D_BRZ, bev=.002)
    q.lathe(0, 0, 0, [(.045, -.03), (.09, -.022), (.107, -.006), (.107, .014), (.099, .02), (.099, .026), (.112, .034), (.116, .05), (.113, .075), (.1, .103), (.078, .126), (.05, .142), (.02, .149), (0, .15)], D_BRZ, n=22, axis="z", soft=40)
    for i in range(10):
        a = 2 * PI * (i + .5) / 10
        with aim(q, (.1055 * cos(a), .1055 * sin(a), .004), (.2 * cos(a), .2 * sin(a), .004)):
            q.lathe(0, 0, 0, [(.0065, 0), (.0055, .0035), (0, .005)], D_IRN, n=6)
    # a raised brow that runs up between the horns
    strap(q, [(0, .116 * sin(t), .034 + .119 * cos(t)) for t in [1.62 - .15 * k for k in range(9)]], keys((0, .052), (.6, .03), (1, .012)), keys((0, .014), (1, .006)), D_BRD, side=X, k=8)
    for s in (-1, 1):
        N, k = 27, 9
        P = []
        for i in range(N + 1):  # out of the brow, over the back, down, forward and round again
            u = i / N
            a = math.radians(50 + 505 * u)
            r = .070 + .036 * min(1, u / .16) - (.092 * ((u - .16) / .84) ** .85 if u > .16 else 0)
            P.append(Vector((s * (.034 + .125 * u ** .8), .02 + r * sin(a), .062 + r * cos(a))))
        vs, fs, pv = [], [], None
        for i, p in enumerate(P):
            t = (P[min(N, i + 1)] - P[max(0, i - 1)]).normalized()
            m = Vector((s, 0, 0)) if pv is None else pv
            m = (m - t * m.dot(t)).normalized()
            pv = m
            w = t.cross(m)
            R = keys((0, .03), (.14, .041), (1, .008))(i / N) * (1.05 if i % 2 else .96)
            vs += [p + (m * cos(2 * PI * j / k) + w * sin(2 * PI * j / k)) * R for j in range(k)]
        for i in range(N):
            for j in range(k):
                c = (j + 1) % k
                fs.append((i * k + j, i * k + c, i * k + k + c, i * k + k + j))
        solid(q, vs, fs + [tuple(range(k)), tuple(range(N * k, N * k + k))], D_HRN, 80)
    # the ring to knock with
    q.lathe(0, .02, .138, [(.021, 0), (.021, .008), (.013, .013), (.011, .021), (.014, .026), (0, .03)], D_IRN, n=14, axis="z")
    n = g.part("knocker", (DX, RY + .02, .325 + .155), dict(kind="swing", axis="x", angle=-1.0, time=.4, also=dict(kind="slide", by=[0, 0, .17], back=.45)))
    n.torus(0, -.05, .0, .05, .0072, D_IRN, n=20, k=5, axis="z")
    n.ball(0, -.1, 0, .0145, D_IRN, sub=1, s=(1.3, 1, 1))
    # behind the door: the spring that throws it, a bridge, two bars in tan leather
    b.lathe(DX, RY, DZ - .16, [(.056, 0), (.064, .003), (.064, .015), (.056, .018)], D_BRZ, n=20, axis="z")
    for s in (-1, 1):
        b.rod((DX + s * .06, RY, DZ - .152), (DX + s * .06, RY, DZ - .04), .0055, D_IRN, 8)
    b.tube([(DX + .056 * cos(2 * PI * i / 9), RY + .056 * sin(2 * PI * i / 9), DZ - .145 + .095 * i / 36) for i in range(37)], .0044, D_STE, n=4)
    for hx in (0, .26):
        for y in (.082, -.082):
            z1 = zb(y) - .04
            b.tube(curve([(hx, y * .72, 0), (hx, y * .93, .006), (hx, y, .03), (hx, y, z1)], 2), .009, D_IRN, n=7)
            b.lathe(hx, y, z1 - .002, [(.009, -.006), (.02, -.002), (.02, .012)], D_BRZ, n=12, axis="z")
        b.lathe(hx, -.062, 0, [(.0125, 0), (.0155, .012), (.0175, .04), (.0175, .084), (.0155, .112), (.0125, .124)], D_LEA, n=11)
        for y in (-.066, .055):
            b.lathe(hx, y, 0, [(.0165, 0), (.018, .003), (.018, .008), (.0165, .011)], D_BRZ, n=9)


# ================================================================ Pantry Door: a refrigerator round as a pillow, and somebody left it open
P_MNT = Mat("86cdb4", .26, .05, vary=.03, wear=.25, edge="dcfaee", ao=.7, **K)
P_CHR = Mat("cfd8dc", .26, .55, vary=.03, edge="ffffff", **K)
P_LIN = Mat("fff0cc", .5, glow=.4, wear=0, dirt=0, vary=.03)
P_WAL = Mat("ffe7b4", .5, glow=.34, wear=0, dirt=0, vary=.04)
P_LIT = Mat("ffe6a8", .4, glow=1, wear=0, dirt=0, vary=.02)
P_CRM = Mat("f6ead0", .45, 0, vary=.03, edge="ffffff", **K)
P_PNK = Mat("f08ea6", .45, 0, vary=.05, edge="ffd3dd", **K)
P_CHO = Mat("6b3c28", .5, 0, vary=.08, edge="a06a4c", **K)
P_RED = Mat("d8352f", .3, 0, vary=.03, edge="ff9a8c", **K)
P_GLS = Mat("5fae7c", .15, .05, glow=.08, vary=.03, wear=.2, edge="d8ffe4", **K)
P_ICE = Mat("c9efff", .25, .02, glow=.1, vary=.06, wear=.2, edge="ffffff", **K)
P_FRO = Mat("eaf8ff", .7, 0, glow=.06, vary=.05, wear=0, **K)
P_BLU = Mat("2f6fb2", .3, .05, vary=.04, edge="a4cdf4", **K)
P_RUB = Mat("474c4e", .8, vary=.04, edge="7d8486", **K)
PZ, PT = .165, -.3  # how far ahead of the fists, how far it leans back


def pillow(m, w, y0, y1, r, st, mat, n=5, x=0., soft=60):
    """A cushion: rectangles with round corners from back to front, st = [(z, how far in)...]"""
    R = [[(x + a, b, z) for a, b in rrect(w - e, y0 + e, y1 - e, max(.004, r - e), n)] for z, e in st]
    k = len(R[0])
    vs = [p for q in R for p in q]
    fs = [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(len(R) - 1) for j in range(k)]
    solid(m, vs, fs + [tuple(range(k))[::-1], tuple(range((len(R) - 1) * k, len(R) * k))], mat, soft)


def bottle(m, x, y, z, h, r, mat, cap, label=None):
    m.lathe(x, y, z, [(r * .9, 0), (r, .003), (r, h * .55), (r * .82, h * .66), (r * .42, h * .8), (r * .4, h * .93)], mat, n=9)
    m.lathe(x, y + h * .92, z, [(r * .5, 0), (r * .5, h * .07), (0, h * .08)], cap, n=8)
    if label:
        m.lathe(x, y + h * .16, z, [(r * 1.02, 0), (r * 1.02, h * .24)], label, n=9)


@fused("icebox+tramdoor", muzzle=[.13, -.05, .4], L=dict(p=[.26, 0, 0], d=[.4, .1, .9]), junk=[[.38, .33, .1], [-.13, -.05, .25], [.36, -.33, .24]], mag=[.2, .25, .0], off=[.12, .05, -.12], act=[.13, .3, .02],
       flash=dict(kind="bloom", col="#cdf3ff", size=.8), fx=[dict(kind="frost", at=[.13, -.42, .33], when="always", col="#e2f6ff", n=3), dict(kind="frost", at=[.05, -.28, .36], when="fire", col="#d5f2ff", n=9), dict(kind="frost", at=[.1, .2, .28], when="fire", col="#e8f8ff", n=6), dict(kind="glow", at=[.08, .2, .2], when="always", col="#ffe9b4", n=4)])
def pantry_door(g):
    b = g.body
    W = .285
    base = Matrix.Translation((.13, .035, PZ)) @ Matrix.Rotation(PT, 4, "X")
    n0 = len(b.parts)
    cut(b, P_MNT, lambda t: pillow(t, W, -.43, .43, .125, [(-.062, .03), (-.055, .012), (-.04, .002), (-.02, 0), (.016, 0), (.034, .005), (.047, .017), (.054, .034)], P_MNT, n=6),
        lambda t: (t.prism(rrect(.222, .07, .37, .06), .4, P_MNT, bev=0), t.prism(rrect(.206, -.36, -.125, .045), .1, P_MNT, z=.03, bev=0)), bev=0, soft=50)
    # chrome round the open compartment, its lining, lit
    cut(b, P_LIN, lambda t: t.prism(rrect(.223, .069, .371, .06), .108, P_LIN, bev=0), lambda t: t.prism(rrect(.214, .078, .362, .052), .4, P_LIN, bev=0), bev=0)
    for z in (.0545, -.0605):
        b.tube([(x, y, z) for x, y in rrect(.222, .07, .37, .06, 4)], .0052, P_CHR, n=4, closed=True)
    b.faces([(x, y, -.052) for x, y in rrect(.218, .074, .366, .056)], [tuple(range(20))], P_WAL)  # a lit wall, seen only from the street
    # wire shelf, lamp under the roof of it
    for z in (-.044, -.022, 0, .022, .044):
        b.rod((-.215, .222, z), (.215, .222, z), .0026 if abs(z) < .04 else .0042, P_CHR, 5)
    for x in (-.13, .0, .13):
        b.rod((x, .2195, -.044), (x, .2195, .044), .0024, P_CHR, 5)
    b.lathe(0, .3635, 0, [(0, -.017), (.018, -.015), (.026, -.007), (.028, 0)], P_LIT, n=14)
    # what is in it: a cake with a slice gone, milk, something green, two scoops with a cherry
    y0 = .078
    b.lathe(.055, y0, .004, [(.05, 0), (.053, .004), (.053, .0065), (.014, .009)], P_CHR, n=18)
    n1 = len(b.parts)
    a0, a1, n = math.radians(-35), math.radians(268), 14  # 0 is the front
    for (r0, h0, h1, mt) in ((.041, .009, .024, P_CHO), (.0412, .024, .03, P_CRM), (.041, .03, .045, P_CHO), (.0445, .045, .058, P_PNK)):
        q = [(.055, .004)] + [(.055 + r0 * sin(a0 + PI + (a1 - a0) * i / n - 1.4), .004 + r0 * cos(a0 + PI + (a1 - a0) * i / n - 1.4)) for i in range(n + 1)]
        b.prism(q, h1 - h0, mt, y=y0 + h0, axis="y", bev=.0015 if mt is P_PNK else 0)
    for i in range(n):
        a = a0 + PI + (a1 - a0) * (i + .5) / n - 1.4
        b.lathe(.055 + .0425 * sin(a), y0 + (.034 if i % 2 else .039), .004 + .0425 * cos(a), [(0, 0), (.0056, .008), (.004, .013)], P_PNK, n=4)
        if i % 3 == 1:
            b.lathe(.055 + .033 * sin(a), y0 + .057, .004 + .033 * cos(a), [(.0065, 0), (.005, .005), (0, .009)], P_CRM, n=7)
            b.lathe(.055 + .033 * sin(a), y0 + .064, .004 + .033 * cos(a), [(0, 0), (.0056, .004), (.005, .008), (0, .011)], P_RED, n=6)
    bottle(b, -.055, y0, .008, .128, .024, P_CRM, P_RED)
    bottle(b, -.108, y0, .0, .118, .021, P_GLS, P_CHR, P_CRM)
    bottle(b, -.158, y0, .01, .124, .024, P_CRM, P_BLU)
    b.box(.155, y0, .0, .07, .05, .07, P_CRM, bev=.006)
    b.box(.155, y0 + .018, .0, .0715, .014, .0715, P_BLU, bev=.002)
    y1 = .226
    b.lathe(-.09, y1, .0, [(.024, 0), (.025, .003), (.006, .008), (.006, .016), (.03, .028), (.041, .04), (.043, .046), (.036, .046)], P_ICE, n=13)
    b.lathe(-.107, y1 + .053, .008, [(.0225, -.012), (.0245, -.004), (.023, .008), (.0155, .019), (0, .0245)], P_PNK, n=12, soft=80)
    b.lathe(-.072, y1 + .053, .004, [(.0225, -.012), (.0245, -.004), (.023, .008), (.0155, .019), (0, .0245)], P_CHO, n=12, soft=80)
    b.lathe(-.09, y1 + .078, .0, [(.015, -.017), (.0255, -.011), (.0245, -.002), (.0225, .008), (.015, .019), (0, .0245)], P_CRM, n=12, soft=80)
    b.ball(-.09, y1 + .106, .0, .0085, P_RED, sub=1)
    b.tube(curve([(-.09, y1 + .112, 0), (-.086, y1 + .121, .002), (-.078, y1 + .126, .003)], 2), .0014, P_GLS, n=4)
    bottle(b, .02, y1, .004, .104, .021, P_RED, P_CRM, P_CRM)
    for k, (x, c) in enumerate(((.078, P_GLS), (.13, P_PNK))):  # jars
        b.lathe(x, y1, .0, [(.0215, 0), (.0235, .004), (.0235, .044), (.018, .05)], c, n=14)
        b.lathe(x, y1 + .049, .0, [(.0215, 0), (.0215, .01), (.019, .012), (0, .012)], P_CHR, n=12)
    b.lathe(.178, y1, .0, [(.016, 0), (.0165, .004), (.012, .06), (.0, .066)], P_CHR, n=10)
    # belt between the doors: three chrome lines and a snow crystal on blue enamel
    for i, w in ((0, .245), (1, .225), (2, .205)):
        for s in (-1, 1):
            b.box(s * (w + .062) / 2, .012 - i * .02, .054, w - .062, .0068, .008, P_CHR, bev=0)
    b.lathe(0, -.005, .05, [(.05, 0), (.05, .008), (.046, .013), (.041, .0135), (.04, .01)], P_CHR, n=20, axis="z")
    b.cyl(0, -.005, .05, .0405, .0108, P_BLU, n=22, axis="z")
    for i in range(6):
        a = i * PI / 3 + PI / 6
        c, s_ = cos(a), sin(a)
        b.beam((0, -.005, .0615), (.032 * c, -.005 + .032 * s_, .0615), .0042, .003, P_CRM, bev=0)
        for e in (-1, 1):
            a2 = a + e * .9
            b.beam((.018 * c, -.005 + .018 * s_, .0615), (.018 * c + .011 * cos(a2), -.005 + .018 * s_ + .011 * sin(a2), .0615), .0034, .003, P_CRM, bev=0)
    # frost and icicles along the foot
    for i in range(11):
        x = -.2 + i * .04
        k = (i * 7) % 5
        b.ball(x, -.412 + .02 * (abs(x) / .2) ** 4, .028 + .004 * (k % 2), .027 + .003 * k, P_FRO, sub=1, s=(1.15, .62, 1), bump=.35)
        if i % 2 or i == 4:
            b.lathe(x + .008, -.424 - .012 * k, .034, [(0, -.03), (.0045, -.008), (.009, .012 + .012 * k)], P_ICE, n=6)
    # its back: a pressed panel, the cooling coil, rubber feet
    pillow(b, .235, -.385, .045, .06, [(-.074, .016), (-.069, .002), (-.06, 0)], P_CRM, n=4)
    Z = []
    for i in range(6):
        y = -.13 - i * .04
        q = [(-.17, y), (.17, y)] if i % 2 == 0 else [(.17, y), (-.17, y)]
        Z += [(q[0][0], q[0][1], -.082), (0, y, -.082), (q[1][0], q[1][1], -.082)]
        if i < 5:
            Z.append((q[1][0] * 1.1, y - .02, -.082))
    b.tube(Z, .0062, P_CHR, n=5)
    for x in (-.1, .1):
        b.box(x, -.35, -.081, .012, .235, .008, P_CHR, bev=.002)
    for s in (-1, 1):
        b.lathe(s * .19, -.418, -.01, [(0, -.03), (.02, -.03), (.022, -.026), (.018, -.012), (.018, .01)], P_RUB, n=12)
    for y in (.13, .33):  # hinges
        b.lathe(.276, y - .024, .062, [(0, 0), (.0125, .001), (.0125, .047), (0, .048)], P_CHR, n=10)
        b.box(.262, y - .016, .048, .034, .032, .012, P_CHR, bev=.003)
    placed(b, n0, base)
    # bars for the hands
    zb = lambda y: PZ - .074 + (y - .035) * .309
    for hx in (0, .26):
        for y in (.078, -.078):
            z1 = zb(y)
            b.tube(curve([(hx, y * .72, 0), (hx, y * .93, .006), (hx, y, .026), (hx, y, z1 + .004)], 2), .009, P_CHR, n=7)
            b.lathe(hx, y, z1 - .008, [(.009, -.004), (.018, .0), (.019, .01)], P_CHR, n=10, axis="z")
        b.lathe(hx, -.06, 0, [(.013, 0)] + [(R_, .005 + k * .0295 + e) for k in range(4) for R_, e in ((.0178, 0), (.0178, .021), (.0152, .0255))][:-1] + [(.013, .12)], P_RED, n=10, soft=30)
    # ---- the door somebody left open
    ax = [0, cos(PT), sin(PT)]
    d = g.part("door", base @ Vector((.276, 0, .062)), dict(kind="open", axis=ax, angle=.7, when="fire"))
    with d.at(0, 0, 0, rx=PT):
        with d.at(0, 0, 0, ry=.62):
            x0 = -.27
            pillow(d, .262, .028, .422, .12, [(.004, .01), (.012, .001), (.028, 0), (.043, .006), (.054, .021), (.061, .045), (.065, .085)], P_MNT, n=6, x=x0)
            pillow(d, .238, .052, .398, .1, [(-.008, .004), (-.004, 0), (.005, 0)], P_RUB, n=5, x=x0)
            pillow(d, .222, .068, .382, .085, [(-.016, .01), (-.011, 0), (-.007, 0)], P_CRM, n=5, x=x0)
            for y, w in ((.12, .15), (.24, .17)):  # racks inside it, eggs in the upper one
                d.box(x0, y, -.034, 2 * w, .008, .04, P_CHR, bev=.002)
                d.rod((x0 - w, y + .028, -.05), (x0 + w, y + .028, -.05), .0035, P_CHR, 6)
                for s in (-1, 1):
                    d.rod((x0 + s * w, y + .004, -.05), (x0 + s * w, y + .028, -.05), .0035, P_CHR, 5)
            for i in range(5):
                d.lathe(x0 - .12 + i * .06, .247, -.032, [(.011, 0), (.0145, .01), (.0105, .023), (0, .032)], P_CRM, n=6, soft=80)
            bottle(d, x0 - .08, .128, -.031, .086, .016, P_CRM, P_BLU)
            bottle(d, x0 + .0, .128, -.031, .078, .016, P_RED, P_CRM)
            bottle(d, x0 + .07, .128, -.031, .086, .016, P_GLS, P_CHR)
            # the big lever
            hx = x0 - .185
            for y in (.155, .3):
                d.lathe(hx, y, .046, [(.017, 0), (.017, .008), (.0105, .013), (.0095, .03)], P_CHR, n=12, axis="z")
            strap(d, curve([(hx, .112, .068), (hx, .135, .08), (hx, .18, .083), (hx, .26, .083), (hx, .318, .078), (hx, .345, .066)], 2), keys((0, .014), (.35, .026), (1, .018)), keys((0, .008), (.35, .013), (1, .009)), P_CHR, k=10)
            d.lathe(hx, .096, .066, [(0, 0), (.009, .003), (.0135, .012), (.0105, .021), (.006, .024)], P_RED, n=12, soft=80)
            for i in range(3):  # chrome lines that run on from the lever
                d.box(x0 + .03, .2 + i * .024, .0655, .25 - i * .045, .0065, .005, P_CHR, bev=.0018)
    # the ice drawer
    e = g.part("drawer", base @ Vector((0, -.2425, .04)), dict(kind="slide", by=[0, .309 * -.07, .07], back=.5))
    with e.at(0, 0, 0, rx=PT):
        pillow(e, .203, -.115, .115, .045, [(-.012, .004), (.0, 0), (.012, 0), (.022, .006), (.028, .018), (.031, .04)], P_MNT, n=5)
        e.box(0, -.1, -.026, .36, .012, .044, P_CHR, bev=0)
        for s in (-1, 1):
            e.box(s * .176, -.1, -.026, .008, .15, .044, P_CHR, bev=0)
        for i in range(6):  # ice
            with e.at(-.135 + i * .054, .01 + .006 * (i % 2), -.028, ry=i * 1.1, rx=.3 * (i % 3), rz=.25 * i):
                e.box(0, -.018, 0, .036, .036, .034, P_ICE, bev=0)
        for x in (-.075, .075):
            e.lathe(x, .035, .028, [(.0135, 0), (.0125, .006), (.008, .01), (.007, .022)], P_CHR, n=10, axis="z")
        strap(e, curve([(-.105, .03, .044), (-.075, .035, .053), (0, .037, .056), (.075, .035, .053), (.105, .03, .044)], 3), keys((0, .012), (.5, .02), (1, .012)), keys((0, .006), (.5, .011), (1, .006)), P_CHR, side=Y, k=8)
        for i in range(4):
            e.box(0, -.075 + i * .02, .0295, .24 - .03 * i, .0062, .006, P_CHR, bev=0)
