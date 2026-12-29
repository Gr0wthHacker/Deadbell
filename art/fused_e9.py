"""Six guns of fire and cold: a lighthouse on a boat, a firework wheel, a pot-bellied stove, a flaming dessert, a double ice-cream churn and a snow globe."""
import fused_loose as loose
from fuse_lib import *

NAVY = M("2f7390", .34, .08, edge="8fc0d2")
WHITE = M("f2eee4", .32, .02, edge="ffffff", vary=.03)
CORAL = M("cf3a2a", .32, .05, edge="ff9a7c", vary=.04)
MAHOG = M("a4532b", .3, 0, vary=.18, scale=10, streak=.3, edge="e09a5e")
GILT = M("e2ae4e", .3, .55, edge="ffe9ac")
IRONB = M("39424c", .4, .4, edge="8d9aa6")
WARM = Mat("ffb044", .4, glow=1, wear=0, dirt=0, vary=.12, scale=20)
WARM_H = Mat("ffe9b0", .4, glow=1, wear=0, dirt=0, vary=.05)
WARM_S = Mat("e88a2c", .3, glow=.45, wear=0, dirt=0, vary=.1)


def trigger(m, z=.045, y=-.008, mat=GILT, guard=None, z1=.105, low=-.062):
    """A slim trigger and its guard"""
    side_loft(m, line([(z + .002, y + .004), (z - .002, y - .012), (z - .001, y - .026), (z + .0075, y - .038)], 2), oval(.0048, .004, 6), mat)
    if guard:
        side_loft(m, line([(z1, y + .006), (z1 + .002, y - .02), (z1 - .016, low + .004), (z1 - .042, low), (.022, low + .006), (.012, low + .02)], 2), oval(.0066, .0034, 5), guard)


def skinned(m, rows, mat, soft=40, caps=True):
    """Closed rings joined into one skin"""
    k, n = len(rows[0]), len(rows)
    vs = [tuple(p) for r in rows for p in r]
    fs = [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(n - 1) for j in range(k)]
    if caps:
        fs += [tuple(range(k)), tuple(range((n - 1) * k, n * k))]
    solid(m, vs, fs, mat, soft)


def pick(st, z):
    """Values between stations [(z, a, b, ...)...], eased"""
    P = sorted(st)
    q = [(a[0], a[1:]) for a in P]
    if z <= q[0][0]:
        return q[0][1]
    for i in range(len(q) - 1):
        (a, u), (b, v) = q[i], q[i + 1]
        if z <= b:
            t = (z - a) / (b - a)
            p0, p3 = q[max(0, i - 1)], q[min(len(q) - 1, i + 2)]
            o = []
            for j in range(len(u)):
                m0 = (v[j] - p0[1][j]) / max(1e-6, b - p0[0]) * (b - a)
                m1 = (p3[1][j] - u[j]) / max(1e-6, p3[0] - a) * (b - a)
                o.append((2 * t ** 3 - 3 * t * t + 1) * u[j] + (t ** 3 - 2 * t * t + t) * m0 + (-2 * t ** 3 + 3 * t * t) * v[j] + (t ** 3 - t * t) * m1)
            return tuple(o)
    return q[-1][1]


# ================================================================ Flarelock: a lighthouse lies in the bow of a boat
BY = .045
TOWER = [(.085, .0475), (.13, .0425), (.2, .037), (.3, .0325), (.4, .0295), (.475, .028)]
# place, sheer, keel, half width at the sheer
HULL = [(-.372, .052, -.118, .0265), (-.32, .042, -.122, .0305), (-.24, .031, -.103, .0315), (-.16, .025, -.066, .0275), (-.1, .024, -.036, .021), (-.05, .03, -.024, .0195), (.0, .042, -.024, .023), (.045, .052, -.026, .03)]


def tower_r(z):
    return pick(TOWER, z)[0]


def hull_pt(z, u, s, off=0.):
    """On the planking: u 0 at the sheer, 1 at the keel"""
    top, low, w = pick(HULL, z)
    f = (1 - u ** 2.6) ** (1 / 1.7)
    return (s * (w * f * (1 + .1 * sin(u * PI)) + off * (1 - u * .5)), top - (top - low) * u - off * u, z)


@fused("burner+repeater", muzzle=[0, BY, .69], sight=[0, .128, .02], butt=[0, -.035, -.376], L=dict(p=[0, -.018, .2]), mag=[.06, .045, .11], off=[.14, -.08, .0], act=[.0, -.05, .03],
       junk=[[.034, .0, .03], [-.04, .03, .06], [0, -.012, .3], [.0, .032, -.2]],
       flash=dict(kind="star", col="#ffc25a", size=.75), fx=[dict(kind="glow", at=[0, BY, .56], when="always", col="#ffb850", n=3), dict(kind="flame", at=[0, BY, .67], when="fire", col="#ff9a3a", n=4), dict(kind="spark", at=[0, BY, .68], when="fire", col="#ffd27a", n=6), dict(kind="smoke", at=[0, BY + .01, .64], when="fire", col="#d8cdb8", n=3)])
def flarelock(g):
    b = g.body
    # clinker hull: four strakes a side, each laid over the one below it
    zs = [-.372, -.345, -.31, -.27, -.23, -.19, -.15, -.115, -.08, -.045, -.01, .02, .045]
    U = [0, .2, .42, .66, 1]

    def ring_at(z, lo, hi):
        top = [hull_pt(z, U[lo], 1, -.004)]
        o = []
        for k in range(lo, hi):
            o += [hull_pt(z, U[k] + (.0 if k == lo else .004), 1, .0), hull_pt(z, min(.998, U[k + 1]), 1, .0052)]
        return o + [(-x, y, q) for x, y, q in o[::-1]]
    skinned(b, [ring_at(z, 1, 4) for z in zs], NAVY, 28)
    # the top strake runs round an open boat: gunwale, inner planking, bottom boards, two thwarts
    def well(z):
        t, _, w = pick(HULL, z)
        k = max(0, min(1, (z + .358) / .014, (-.115 - z) / .05))
        return t, w * .84, .003 + .022 * k
    out = []
    for z in zs:
        o = [hull_pt(z, .0, 1), hull_pt(z, .2, 1, .0045)]
        t, w, d = well(z)
        i_ = [(w * .9, t - d, z), (w, t, z)]
        out.append(o + [(-x, y, q) for x, y, q in o[::-1]] + [(-x, y, q) for x, y, q in i_[::-1]] + i_)
    skinned(b, out, WHITE, 28)
    # a gilt rubbing strake, a keel strip that ends in a scroll at the toe
    rows = []
    for z in (-.36, -.3, -.24, -.18, -.14, -.105):
        t, w, d = well(z)
        rows.append([(w * .97, t - d + .003, z), (-w * .97, t - d + .003, z), (-w * .8, t - d - .003, z), (w * .8, t - d - .003, z)])
    skinned(b, rows, MAHOG, 30)
    for z in (-.3, -.215):
        t, w, d = well(z)
        b.box(0, t - .014, z, w * 1.9, .007, .024, MAHOG, bev=.0015)
        b.box(0, t - .024, z, .008, .012, .014, MAHOG, bev=.001)
    for s in (1, -1):
        # oars lie along the thwarts
        b.rod((s * .012, well(-.33)[0] - .003, -.335), (s * .009, well(-.15)[0] - .003, -.155), .0032, WHITE, 6)
    for s in (1, -1):
        b.tube([hull_pt(z, .2, s, .0042) for z in zs[::2]], .0028, GILT, n=4)
        b.tube([hull_pt(z, .0, s, .0) for z in zs[:-2:2]], .0036, MAHOG, n=4)
    side_loft(b, [(z, pick(HULL, z)[1] - .0015) for z in zs] , oval(.005, .0035, 6), GILT)
    # transom: white, framed in gilt
    tr = [hull_pt(-.374, u, 1, .0062) for u in (0, .1, .25, .45, .65, .82, .93, .995)]
    tr = tr + [(-x, y, z) for x, y, z in tr[::-1]]
    skinned(b, [[(x * .97, y, -.366) for x, y, z in tr], [(x * 1.03, y, -.372) for x, y, z in tr], [(x * 1.03, y, -.3785) for x, y, z in tr], [(x * .93, y * .97 - .001, -.382) for x, y, z in tr]], GILT, 30)
    skinned(b, [[(x * .8, (y + .033) * .84 - .033, -.3815) for x, y, z in tr], [(x * .78, (y + .033) * .82 - .033, -.3845) for x, y, z in tr]], WHITE, 30)
    # an anchor in gilt on each side
    for s in (1, -1):
        def on(z, u):
            return hull_pt(z, u, s, .0042)
        b.tube([on(-.215, .5), on(-.245, .5), on(-.283, .5)], .0024, GILT, n=5)
        b.tube([on(z, u) for z, u in ((-.268, .27), (-.281, .34), (-.287, .5), (-.281, .66), (-.268, .73))], .0025, GILT, n=5)
        b.tube([on(-.226, .4), on(-.226, .5), on(-.226, .6)], .0021, GILT, n=5)
        b.tube([on(-.21 + .006 * cos(a), .5 + .045 * sin(a)) for a in [i * PI / 4 for i in range(8)]], .0018, GILT, n=4, closed=True)

    # the bow opens into a cradle that the tower's foot stands in
    def bow(t):
        loft(t, [(0, .012, .0, .021, .033), (0, .014, .04, .029, .038), (0, .017, .08, .037, .042), (0, .014, .115, .034, .038), (0, .006, .16, .026, .025), (0, .003, .19, .02, .018)], NAVY, n=16)
        t.lathe(0, BY, 0, [(0, -.012), (.018, -.008), (.032, .008), (.0435, .032), (.05, .056), (.0515, .07), (.0515, .089), (0, .089)], NAVY, n=28, axis="z")
    cast(b, NAVY, bow, voxel=.0036, smooth=6, tris=800)
    b.lathe(0, BY, .083, [(.051, 0), (.0535, .002), (.0535, .009), (.047, .012)], GILT, n=28, axis="z")
    # forend: a varnished saddle under the tower
    rows = []
    for z in (.108, .118, .14, .175, .215, .25, .275, .29, .297):
        w = {.108: .6, .118: .82, .297: .2, .29: .62, .275: .88}.get(z, 1)
        r = tower_r(z)
        o = [((r + .0165 * w * sin(a) ** .6 + .001) * cos(-a), BY + (r + .0165 * w * sin(a) ** .6 + .001) * sin(-a), z) for a in [PI * (.06 + .88 * i / 12) for i in range(13)]]
        i_ = [((r - .003) * cos(-a), BY + (r - .003) * sin(-a), z) for a in [PI * (.94 - .88 * i / 4) for i in range(5)]]
        rows.append(o + i_)
    skinned(b, rows, MAHOG, 40)
    for z in (.178, .194, .21, .226, .242):
        r = tower_r(z) + .0172
        b.tube([(r * cos(-a), BY + r * sin(-a), z) for a in [PI * (.3 + .4 * i / 4) for i in range(5)]], .0014, GILT, n=3)
    # tower: rings of white and red, drawn in as it climbs
    B = [.094, .165, .235, .3, .36, .418, .47]
    for i in range(6):
        z0, z1 = B[i], B[i + 1]
        c = CORAL if i % 2 else WHITE
        st = [(tower_r(z0 + (z1 - z0) * q), z0 + (z1 - z0) * q) for q in ((0, .5, 1) if i < 2 else (0, 1))]
        st = [(st[0][0] - .001, st[0][1] - .0012), (st[0][0] + .0014 * (i > 0), st[0][1] - .001)] + st[1:]
        b.lathe(0, BY, 0, st, c, n=24 if i < 3 else 20, axis="z", soft=50)
    # windows climb round it, lit from within
    for i, (z, a) in enumerate(((.212, .75), (.275, 1.35), (.335, .35), (.395, .95), (.262, PI - .1), (.335, 2.2))):
        r = tower_r(z)
        with b.at(r * cos(a), BY + r * sin(a), z, rz=a - PI / 2):
            sh = [(-.0048, -.0085), (.0048, -.0085), (.0048, .004), (.003, .0082), (0, .0098), (-.003, .0082), (-.0048, .004)]
            b.prism([(x * 1.45, y * 1.25) for x, y in sh][::-1], .003, GILT, y=-.0014, axis="y", bev=0)
            b.prism(sh[::-1], .001, WARM, y=.0014, axis="y", bev=0)
    with b.at(0, BY, 0, s=(1.16, 1.16, 1)):
        # corbels, gallery, rail
        b.lathe(0, 0, .462, [(.0275, 0), (.03, .004), (.034, .016), (.044, .026), (.064, .031), (.0675, .034), (.0675, .0395), (.064, .042), (.02, .042)], IRONB, n=24, axis="z", soft=35)
        for i in range(8):
            a = (i + .5) * PI / 4
            with b.at(0, 0, 0, rz=a):
                b.prism([(.47, .028), (.49, .03), (.494, .06), (.488, .055), (.476, .036)], .004, WHITE, axis="x", bev=0)
        for i in range(10):
            a = i * PI / 5
            b.rod((.064 * cos(a), .064 * sin(a), .503), (.066 * cos(a), .066 * sin(a), .534), .0023, GILT, 4)
        b.torus(0, 0, .534, .066, .003, GILT, n=20, k=4, axis="z")
        b.torus(0, 0, .519, .065, .0018, GILT, n=20, k=3, axis="z")
        # lantern room: sill, bars, eaves
        b.lathe(0, 0, .503, [(.044, 0), (.044, .008), (.041, .01), (.03, .01)], WHITE, n=24, axis="z", soft=35)
        for i in range(8):
            a = (i + .5) * PI / 4
            b.rod((.0405 * cos(a), .0405 * sin(a), .511), (.0405 * cos(a), .0405 * sin(a), .583), .0026, IRONB, 4)
        b.torus(0, 0, .547, .0405, .002, IRONB, n=16, k=3, axis="z")
        # red roof, its vent the mouth
        b.lathe(0, 0, .578, [(.03, .004), (.041, .002), (.049, 0), (.0515, .003), (.043, .02), (.034, .033), (.0245, .043), (.0205, .054)], CORAL, n=24, axis="z", soft=45)
        for i in range(8):
            a = i * PI / 4
            P = [(.0505, .584), (.0445, .5985), (.0355, .6115), (.026, .6215)]
            b.tube([(r * cos(a), r * sin(a), z) for r, z in P], .002, GILT, n=3)
        b.lathe(0, 0, .628, [(.0215, 0), (.0245, .002), (.0245, .007), (.021, .01), (.0215, .024), (.027, .04), (.036, .051), (.0355, .055), (.031, .0545), (.0205, .038), (.0155, .012)], GILT, n=24, axis="z")
        b.lathe(0, 0, .635, [(.0157, .0), (.0, .0005)][::-1], WARM_S, n=12, axis="z")
    # spyglass on two pillars: three brass draws, the first in red leather
    sy = .128
    b.lathe(0, sy, -.055, [(.0, .001), (.0075, .0), (.0105, -.003), (.0115, .0), (.0115, .006), (.0085, .009), (.0085, .05), (.0098, .051), (.0098, .057)], GILT, n=12, axis="z")
    b.lathe(0, sy, .0, [(.0098, 0), (.0112, .001), (.0112, .006), (.0104, .007), (.0104, .05), (.0128, .052), (.0128, .058)], GILT, n=12, axis="z")
    b.lathe(0, sy, .056, [(.0128, 0), (.0128, .066)], CORAL, n=12, axis="z")
    b.lathe(0, sy, .12, [(.0128, 0), (.0148, .002), (.0148, .016), (.0135, .018), (.0125, .018), (.0118, .011), (.0, .0105)], GILT, n=12, axis="z")
    b.cyl(0, sy, .131, .0112, .0008, M("9fd0d8", .12, .1, glow=.15), n=12, axis="z")
    for z in (.062, .112):
        b.torus(0, sy, z, .0145, .0026, GILT, n=12, k=4, axis="z")
        b.lathe(0, .088, z, [(.007, 0), (.0045, .006), (.0035, .013), (.0045, .0265)], GILT, n=8)
    # lamp oil: a pipe along the right side with its cock
    P = curve([(-.034, .012, .07), (-.046, .02, .1), (-.0445, .028, .16), (-.0385, .032, .28), (-.034, .035, .42), (-.036, .036, .462), (-.045, .038, .487)], 3)
    b.tube(P, .0038, GILT, n=6)
    for z, x, y in ((.33, -.0365, .0335), (.43, -.0335, .035)):
        b.box(x + .003, y - .006, z, .009, .012, .007, IRONB, bev=.0015)
    with b.at(-.047, .021, .105, rz=PI / 2):
        b.lathe(0, 0, 0, [(.006, -.004), (.006, .006), (.003, .008), (.003, .013)], GILT, n=8)
        b.box(0, .012, 0, .005, .003, .024, CORAL, bev=.001)
    trigger(b, z=.02, y=-.012, mat=GILT, guard=None)
    # the lens turns
    w = g.part("lens", (0, BY, .547), dict(kind="spin", axis="z", idle=.16, fire=1.6))
    pr = [(0, -.034)]
    for k in range(6):
        z = -.029 + k * .0105
        r = .036 * math.sqrt(max(.1, 1 - (z / .042) ** 2))
        pr += [(r - .0045, z - .003), (r, z), (r - .001, z + .0032)]
    pr += [(0, .034)]
    w.lathe(0, 0, 0, pr, WARM, n=12, axis="z", soft=20)
    for a in (0, PI / 2, PI, PI * 1.5):
        with w.at(0, 0, 0, rz=a):
            w.lathe(.031, 0, 0, [(.015, 0), (.015, .0035), (.0095, .0035), (0, .0075)], WARM_H, n=12, axis="x", soft=30)
    # finger lever: a life buoy
    v = g.part("lever", (0, -.012, .062), dict(kind="swing", axis="x", angle=-.6, time=.3))
    R0, c = .0335, (-.038, -.04)
    for i in range(8):
        a0, a1 = i * PI / 4 + PI / 8 - (.1 if i % 2 else -.1), (i + 1) * PI / 4 + PI / 8 + (.1 if i % 2 else -.1)
        o = oval(.0092, .0082, 7)
        hoop(v, c, [(x, R0 + y) if not i % 2 else (x * 1.06, R0 + y * 1.06) for x, y in o], math.degrees(a0), math.degrees(a1), 3, CORAL if i % 2 else WHITE)
    v.prism([(-.012, -.008), (-.006, .0), (.004, .004), (.007, -.002), (-.001, -.014), (-.008, -.02)][::-1], .012, GILT, axis="x", bev=.002)
    v.cyl(-.021, 0, 0, .006, .042, GILT, n=10, axis="x", bev=.0012)
    # the keeper's door is the loading gate
    d = g.part("door", (.0475, BY - .0155, .12), dict(kind="open", axis="z", angle=-1.7, when="reload"))
    D_ = [(-.019, .001), (.008, .001), (.0165, .006), (.0205, .0155), (.0165, .025), (.008, .03), (-.019, .03)]
    b.prism([(z * 1.18, (y - .0155) * 1.22) for z, y in D_], .009, GILT, x=.0425, y=BY, z=.12, axis="x", bev=.0012)
    b.prism([(z * .98, (y - .0155) * .98) for z, y in D_], .001, HOLE, x=.0468, y=BY, z=.12, axis="x", bev=0)
    d.prism([(z * .96, (y - .0155) * .96 + .0155) for z, y in D_], .004, MAHOG, x=.002, axis="x", bev=.0008)
    for z in (-.012, .006):
        d.box(.0042, .002, z, .0014, .021, .0032, GILT, bev=0)
    d.ball(.0055, .025, -.003, .0028, GILT, sub=1)


# ================================================================ Catherine Wheel: a firework wheel on a stem, like a sunflower
VIOLET = M("6a3fc0", .38, .05, edge="b79cf2", vary=.05)
VIO_P = M("7b45c9", .7, 0, edge="c2a4f4", vary=.06)
GOLD_P = M("efb93c", .45, .25, edge="ffe79a", vary=.05)
CREAM_P = M("f6e9cb", .75, 0, edge="ffffff", vary=.04)
LIME = M("dcb277", .5, 0, vary=.15, scale=12, streak=.25, edge="f6d9a6")
GOLD = M("dda53e", .3, .55, edge="ffe9a8")
FLAME = Mat("ff7a1c", .5, glow=1, wear=0, dirt=0, vary=.1, scale=20)
FLAME_Y = Mat("ffd04a", .5, glow=1, wear=0, dirt=0, vary=.05)
CORDM = M("e6d3a4", .9, 0, vary=.1, scale=30)
CT = math.radians(-40)
CN = Vector((sin(CT), cos(CT), 0))
CC = Vector((0, .09, .38))


@fused("burner+sawcaster", muzzle=[0, .09, .57], L=dict(p=[0, -.004, .125]), item=["g_smoke", .45], mag=[.02, .07, .2], off=[.16, .04, .0], act=[.075, .05, -.1], turn=.03,
       junk=[[-.03, .02, .02], [.0, .012, .07], [.012, -.018, .24]],
       flash=dict(kind="ring", col="#ffb04a", size=.8), fx=[dict(kind="flame", at=[-.13, -.02, .45], when="fire", col="#ff9430", n=5), dict(kind="flame", at=[.13, .2, .3], when="fire", col="#ff9430", n=5), dict(kind="spark", at=[0, .09, .55], when="fire", col="#ffd76a", n=10), dict(kind="spark", at=[.02, .1, .37], when="always", col="#ffcf60", n=2), dict(kind="ember", at=[0, .11, .15], when="always", col="#ff8a3c", n=1)])
def catherine_wheel(g):
    b = g.body
    hub = CC - CN * .046
    # the stem: one violet limb from the clockwork over the fist and out in a swan's neck to the hub
    def stem(t):
        loft(t, [(0, .045, -.13, .02, .025), (0, .04, -.09, .026, .034), (0, .022, -.04, .021, .029), (0, .012, .01, .02, .028), (0, .004, .06, .0195, .022), (0, -.003, .125, .015, .0155), (.004, -.008, .19, .0135, .0135), (.013, .0, .26, .0125, .013), (.024, .024, .328, .013, .0135), (hub.x, hub.y - .006, hub.z - .006, .016, .015)], VIOLET, n=16, p=2.2)
        t.cyl(-.036, .05, -.1, .047, .072, VIOLET, n=30, axis="x", bev=.004)
        with aim(t, hub - CN * .022, hub):
            t.lathe(0, 0, 0, [(0, -.004), (.014, 0), (.024, .01), (.027, .022), (0, .022)], VIOLET, n=20)
        t.ball(0, .0, .004, .02, VIOLET, s=(1, 1, 1.3))
    cast(b, VIOLET, stem, voxel=.0036, smooth=6, tris=880)
    # clockwork drum: gilt rims, a cream face with a star of rays
    for s in (1, -1):
        with b.at(0, .05, -.1, rz=-s * PI / 2):
            b.lathe(0, .036, 0, [(.0465, -.003), (.0495, .0), (.0495, .005), (.044, .008), (.041, .005)], GOLD, n=24)
            b.lathe(0, .036, 0, [(.0415, .0035), (0, .0065)], CREAM_P, n=20)
            for i in range(10):
                a = i * PI / 5
                b.prism([(.013 * cos(a - .28), .013 * sin(a - .28)), (.037 * cos(a), .037 * sin(a)), (.013 * cos(a + .28), .013 * sin(a + .28))][::-1], .0016, VIO_P if i % 2 else GOLD_P, y=.0405, axis="y", bev=0)
    b.lathe(-.043, .05, -.1, [(.009, -.006), (.009, .0), (.0, .0015)][::1], GOLD, n=12, axis="x")
    # grip: turned lime wood with a paper streamer wound round it
    G = [(0, .002, .002, .018, .024), (0, -.02, -.002, .0165, .021), (0, -.05, -.009, .0185, .0235), (0, -.082, -.016, .0175, .022), (0, -.104, -.021, .019, .024), (0, -.114, -.023, .021, .026)]
    loft(b, G, LIME, n=14, p=2.1, step=3)
    for t0 in (0, .5):
        P = []
        for i in range(21):
            t = i / 20
            y = -.018 - .084 * t
            k = pick([(-q[1], q[2], q[3], q[4]) for q in G], -y)
            a = 2 * PI * (t * 1.5 + t0)
            P.append((k[1] * 1.01 * sin(a), y, k[0] + k[2] * 1.01 * cos(a)))
        strap(b, P, .0085, .0022, VIO_P if t0 else GOLD_P, side=Y, k=4)
    with aim(b, (0, -.112, -.0225), (0, -.16, -.034)):
        b.lathe(0, 0, 0, [(.021, -.004), (.0245, .0), (.0245, .006), (.02, .01), (.011, .013), (.008, .018), (.0105, .023), (.008, .029), (0, .031)], GOLD, n=16)
    trigger(b, z=.045, y=-.012, mat=GOLD, guard=GOLD, low=-.066)
    # slow match: cord wound on the stem where the left hand goes, its end led up to the cock
    N = 9 * 8
    P = []
    for i in range(N + 1):
        t = i / N
        z = .092 + .066 * t
        y = pick([(.06, .004), (.125, -.003), (.19, -.008)], z)[0]
        rr = pick([(.06, .0225), (.125, .0178), (.19, .0155)], z)[0]
        a = 2 * PI * i / 8
        P.append((rr * cos(a), y + rr * sin(a), z))
    b.tube(P, .0044, CORDM, n=4)
    for z, rr in ((.088, .0215), (.163, .0175)):
        b.lathe(0, pick([(.06, .004), (.125, -.003), (.19, -.008)], z)[0], z - .003, [(rr - .003, 0), (rr + .004, .001), (rr + .004, .005), (rr - .003, .006)], GOLD, n=16, axis="z")
    # drive shaft on top of the stem, from the drum to a pinion under the wheel
    A = [Vector((-.012, .062, -.05)), Vector((.012, .034, .19)), Vector((.042, .076, .32))]
    b.lathe(*A[0], [(.007, -.012), (.009, -.004), (.009, .004), (.005, .008)], GOLD, n=10, axis="z")
    b.rod(A[0], A[1], .0034, GOLD, 7)
    b.ball(*A[1], .0068, GOLD, sub=1)
    b.rod(A[1], A[2], .0034, GOLD, 7)
    b.box(A[1].x, -.004, .19, .008, .034, .01, VIOLET, bev=.002)
    with aim(b, A[2] - CN * .006, A[2] + CN * .006):
        b.prism([((.0105 if i % 2 else .0075) * cos(i * PI / 8), (.0105 if i % 2 else .0075) * sin(i * PI / 8)) for i in range(16)][::-1], .01, GOLD, axis="y", bev=0)
    with aim(b, hub - CN * .002, hub + CN * .02):
        b.lathe(0, 0, 0, [(.0275, 0), (.0275, .005), (.016, .008), (.011, .02)], GOLD, n=20)

    # ------------------------------------------------ the wheel
    w = g.part("wheel", tuple(CC), dict(kind="spin", axis=[round(v, 4) for v in CN], idle=.12, fire=3.2))
    with w.at(0, 0, 0, rz=-CT):
        # underside: gear, five slats, gilt rim
        w.prism([(q * cos(a), q * sin(a)) for i in range(18) for a, q in ((2 * PI * i / 18, .043), (2 * PI * (i + .35) / 18, .05), (2 * PI * (i + .65) / 18, .05))][::-1], .007, GOLD, y=-.031, axis="y", bev=0)
        w.lathe(0, -.025, 0, [(.03, 0), (.036, .004), (.036, .014)], LIME, n=16)
        for i in range(5):
            a = i * 2 * PI / 5
            with w.at(0, 0, 0, ry=a):
                w.box(0, -.0215, .083, .015, .007, .125, LIME, bev=.0015)
        w.lathe(0, -.016, 0, [(.139, 0), (.147, .001), (.149, .006), (.147, .011), (.139, .012), (.139, 0)], GOLD, n=30, soft=30)
        # paper tube, wound flat from the hub to the rim
        T, K, r0, r1, tr = 3.4, 85, .036, .1275, .0137
        pt = lambda i: ((r0 + (r1 - r0) * i / K) * sin(2 * PI * T * i / K), .0, (r0 + (r1 - r0) * i / K) * cos(2 * PI * T * i / K))
        i, k = 0, 0
        while i < K:
            L, c = [(4, VIO_P), (1, CREAM_P), (4, VIO_P), (2, GOLD_P)][k % 4]
            j = min(K, i + L)
            w.tube([pt(q) for q in range(i, j + 1)], tr, c, n=6)
            i, k = j, k + 1
        # hub: a gilt sun
        w.lathe(0, .0, 0, [(.03, -.01), (.031, .008), (.026, .0135), (.018, .017), (.0165, .021), (.012, .026), (0, .028)], GOLD, n=20)
        for i in range(10):
            a = i * PI / 5
            with w.at(0, 0, 0, ry=a):
                w.prism([(-.0055, .024), (.0055, .024), (0, .045)][::-1], .004, GOLD_P, y=.0095, axis="y", bev=0)
        # ten rockets on the rim, tipped the same way, each with its flame
        for i in range(10):
            a = i * PI / 5
            with w.at(.151 * sin(a), .002, .151 * cos(a), ry=a + math.radians(52)):
                w.cyl(0, 0, -.026, .0125, .044, VIO_P if i % 2 else GOLD_P, n=8, axis="z")
                w.cyl(0, 0, -.014, .0134, .008, GOLD_P if i % 2 else VIO_P, n=8, axis="z", cap=False)
                w.lathe(0, 0, .018, [(.0128, 0), (.0138, .007), (.0085, .010), (.0, .013)], CREAM_P, n=8, axis="z")
                w.lathe(0, 0, -.026, [(0, -.007), (.0125, 0)], CREAM_P, n=8, axis="z")
                loft(w, [(0, 0, .03, .005, .005), (0, 0, .04, .012, .0095), (-.003, 0, .055, .0115, .009), (-.009, 0, .072, .006, .005), (-.018, 0, .088, .0006, .0006)], FLAME, n=5, step=1, soft=80)
                loft(w, [(0, .003, .031, .003, .004), (0, .004, .042, .007, .0085), (-.003, .003, .055, .006, .008), (-.008, .001, .067, .0006, .003)], FLAME_Y, n=4, step=1, soft=80)
    # the cock that holds the lit end
    h = g.part("cock", (0, .012, .118), dict(kind="swing", axis="x", angle=-.75, time=.35))
    h.cyl(-.02, 0, 0, .0085, .04, GOLD, n=12, axis="x", bev=.0015)
    strap(h, curve([(.022, 0, 0), (.022, .025, -.012), (.018, .05, -.004), (.008, .07, .012), (0, .084, .012), (0, .092, .002)], 4), keys((0, .011), (.5, .008), (1, .005)), keys((0, .006), (1, .005)), GOLD, side=Z, k=7)
    h.cyl(0, .072, .004, .0055, .016, CORDM, n=7, axis="z")
    h.ball(0, .072, .022, .0062, FLAME, sub=1, s=(1, 1, 1.3))
    h.tube(curve([(0, .072, .004), (-.004, .06, -.012), (-.014, .03, -.014), (-.019, .008, -.012)], 3), .0035, CORDM, n=5)
    # winding key
    q = g.part("key", (.044, .05, -.1), dict(kind="step", axis="x", angle=round(PI / 5, 4), time=.2))
    q.lathe(0, 0, 0, [(.009, -.002), (.009, .004), (.0055, .006), (.0055, .022), (.0075, .024), (.0075, .03), (0, .032)], GOLD, n=12, axis="x")
    for s in (1, -1):
        q.torus(.026, s * .0185, 0, .0125, .0036, GOLD, n=12, k=5, axis="x")
    loose.catherine_wheel(g.loose("x_blade"), VIO_P, GOLD_P, CREAM_P, FLAME)


# ================================================================ Stove: a pot-bellied stove on the shoulder, its own bent pipe the barrel, its scuttle the stock
ENAM = M("8c4427", .28, .08, edge="e8a272", vary=.06)
MICA = Mat("ff9c30", .3, glow=.85, wear=0, dirt=0, vary=.12, scale=25)
NIK = M("cfd2cf", .28, .55, edge="ffffff")
JAPAN = M("3b3d42", .38, .3, edge="8f979c")
ASH = M("c99a62", .5, 0, vary=.15, scale=12, streak=.25, edge="efce9a")
COAL = Mat("34343a", .5, .1, rust=0, dirt=0, wear=.5, edge="7b7f88")
EMBER = Mat("ff6a1e", .6, glow=1, wear=0, dirt=0, vary=.35, scale=30)
EMBER_Y = Mat("ffb642", .6, glow=1, wear=0, dirt=0, vary=.2, scale=30)
SC = Vector((0, 0, .168))
BELLY = [(-.092, .0665), (-.08, .073), (-.062, .0865), (-.035, .0985), (-.005, .103), (.022, .0985), (.045, .0845), (.062, .0655), (.072, .052)]
PY = .135


def belly(a, y, off=0.):
    """On the stove's skin: a turns round it, 0 is the holder's right, a quarter is ahead"""
    r = pick(BELLY, y)[0] + off
    return Vector((-r * cos(a), y, SC.z + r * sin(a)))


def slab(m, f, us, vs, lo, hi, mat, soft=40):
    """A curved piece laid on a skin f(u, v, off), from lo to hi above it"""
    A, B = len(us), len(vs)
    P = [tuple(f(u, v, h)) for h in (lo, hi) for u in us for v in vs]
    q = lambda h, i, j: h * A * B + i * B + j
    F = [(q(h, i, j), q(h, i + 1, j), q(h, i + 1, j + 1), q(h, i, j + 1)) for h in (0, 1) for i in range(A - 1) for j in range(B - 1)]
    rim = [(i, 0) for i in range(A)] + [(A - 1, j) for j in range(1, B)] + [(i, B - 1) for i in range(A - 2, -1, -1)] + [(0, j) for j in range(B - 2, 0, -1)]
    F += [(q(0, *rim[i]), q(0, *rim[(i + 1) % len(rim)]), q(1, *rim[(i + 1) % len(rim)]), q(1, *rim[i])) for i in range(len(rim))]
    solid(m, P, F, mat, soft)


@fused("burner+thumper", muzzle=[0, PY, .475], sight=[0, .19, .12], butt=[0, -.02, -.335], L=dict(p=[0, -.045, .318]), item=["g_firebomb", .5], mag=[.115, .0, .168], off=[.14, -.08, .0], act=[.11, .0, .2],
       junk=[[-.05, .062, .21], [.0, .035, -.1], [.045, .07, .15]],
       flash=dict(kind="bloom", col="#ff9a4a", size=.8), fx=[dict(kind="smoke", at=[0, PY + .03, .47], when="fire", col="#6d6a68", n=8), dict(kind="ember", at=[0, PY, .46], when="fire", col="#ff8a3a", n=8), dict(kind="glow", at=[-.1, -.0, .17], when="always", col="#ff8a30", n=2), dict(kind="smoke", at=[0, PY + .02, .47], when="hot", col="#8a8784", n=3)])
def stove(g):
    b = g.body
    # the belly: smooth enamel above, fluted below the waist like a melon
    ys = [-.092, -.076, -.056, -.032, -.009]
    N = 48
    rows = []
    for i, y in enumerate(ys):
        k = .12 * sin(PI * min(1, (y + .092) / .083)) ** 1.2
        r = pick(BELLY, y)[0]
        rows.append([(r * (1 + k * (abs(cos(6 * PI * 2 * j / N)) - .7)) * cos(2 * PI * j / N), y, SC.z + r * (1 + k * (abs(cos(6 * PI * 2 * j / N)) - .7)) * sin(2 * PI * j / N)) for j in range(N)])
    skinned(b, rows, ENAM, 60)
    b.lathe(0, 0, SC.z, [(pick(BELLY, y)[0], y) for y in (.004, .018, .033, .048, .061, .072)], ENAM, n=32, soft=60)
    b.lathe(0, 0, SC.z, [(.099, -.011), (.1075, -.008), (.1075, .002), (.099, .005)], NIK, n=32)
    # base ring, top plate, collar of the pipe
    b.lathe(0, 0, SC.z, [(0, -.112), (.066, -.112), (.079, -.108), (.081, -.1), (.077, -.093), (.066, -.089)], NIK, n=30, soft=35)
    b.lathe(0, 0, SC.z, [(.05, .066), (.063, .068), (.066, .072), (.063, .077), (.044, .081), (.044, .087), (.038, .09)], NIK, n=24, soft=35)
    # three curled feet
    for a in (.72, PI - .72, -PI / 2):
        d = Vector((-cos(a), 0, sin(a)))
        P = curve([d * r + Vector((0, y, SC.z)) for r, y in ((.056, -.096), (.078, -.112), (.083, -.136), (.074, -.155), (.082, -.171), (.1, -.169), (.103, -.157))], 2)
        strap(b, P, keys((0, .03), (.45, .015), (1, .014)), keys((0, .02), (.5, .013), (1, .009)), NIK, side=Vector((0, 1, 0)).cross(d), k=6)
    # the pipe: an elbow of four gores, then straight ahead, with crimped joints
    ring_ = [(cos(2 * PI * i / 20), sin(2 * PI * i / 20)) for i in range(20)]
    R = .0345
    pc, br = Vector((0, .088, SC.z)), .047
    J = []
    for i in range(5):
        t = PI / 2 * i / 4
        J.append((Vector((0, .088 + br * sin(t), SC.z + .004 + br * (1 - cos(t)))), t))
    J = [(Vector((0, .078, SC.z + .004)), 0.)] + J + [(Vector((0, PY, .44)), PI / 2)]
    rr = []
    for c, t in J:
        u = Vector((0, sin(t), -cos(t)))
        k = 1 / cos(PI / 16) if 0 < t < PI / 2 else 1
        rr.append([tuple(c + Vector((R * a, 0, 0)) - u * (R * k * q)) for a, q in ring_])
    skinned(b, rr, JAPAN, 22)
    for c, t in J[1:6]:
        with aim(b, c, c + Vector((0, cos(t), sin(t)))):
            b.lathe(0, 0, 0, [(R - .001, -.0035), (R + .0026, 0), (R - .001, .0035)], JAPAN, n=20)
    for z in (.262, .372):
        b.lathe(0, PY, z, [(R - .001, 0), (R + .0035, .001), (R + .0035, .011), (R - .001, .012)], NIK, n=20, axis="z", soft=30)
    # mouth: rolled rim, black inside, a glow far down
    b.lathe(0, PY, .425, [(R - .001, 0), (R + .003, .002), (R + .003, .02), (R + .0075, .036), (R + .005, .041), (R - .001, .042), (R - .006, .034), (R - .006, .01)], NIK, n=20, axis="z")
    b.cyl(0, PY, .436, R - .0065, .001, EMBER, n=16, axis="z")
    # sights: a slotted lug on the elbow, a bead by the mouth
    cut(b, NIK, lambda t: t.box(0, PY + R - .003, .225, .02, .022, .009, NIK, bev=0), lambda t: t.box(0, PY + R + .012, .225, .006, .02, .03, NIK, bev=0), bev=.0015)
    b.rod((0, PY + R, .455), (0, PY + R + .017, .455), .0026, NIK, 6)
    b.ball(0, PY + R + .0185, .455, .0045, EMBER_Y, sub=1)
    # fire door on the right: nickel frame, six panes of mica with the fire behind them
    A0, A1, Y0, Y1 = -.46, .52, -.066, .046
    mid, hw = (A0 + A1) / 2, (A1 - A0) / 2
    arch = lambda a, y, o: belly(a, Y0 + (y - Y0) * (1.05 - .22 * ((a - mid) / hw) ** 2), o)
    us = [A0 + (A1 - A0) * i / 6 for i in range(7)]
    vs = [Y0 + (Y1 - Y0) * i / 6 for i in range(7)]
    slab(b, arch, us, vs, -.002, .0055, NIK)
    d_us = [A0 + .13 + (A1 - A0 - .26) * i / 6 for i in range(7)]
    d_vs = [Y0 + .016 + (Y1 - Y0 - .034) * i / 6 for i in range(7)]
    slab(b, arch, d_us, d_vs, .004, .0066, MICA)
    licks = [(-.3, .035, .02), (-.2, .05, .045), (-.06, .055, .025), (.06, .06, .06), (.2, .05, .035), (.32, .04, .05)]
    for a, w, h in licks:
        y0 = Y0 + .017
        q = [(a - w * 1.6, y0), (a + w * 1.6, y0), (a + w * .8, y0 + h * .55), (a + w * .2, y0 + h), (a - w * .5, y0 + h * .6)]
        b.faces([tuple(belly(max(d_us[0], min(d_us[-1], u)), v, .0082)) for u, v in q] , [(0, 1, 2), (0, 2, 4), (4, 2, 3)], EMBER)
    for i in range(1, 3):
        u = d_us[0] + (d_us[-1] - d_us[0]) * i / 3
        b.tube([arch(u, v, .009) for v in d_vs[::2]], .0026, NIK, n=4)
    b.tube([arch(u, (d_vs[0] + d_vs[-1]) / 2, .009) for u in d_us[::2]], .0026, NIK, n=4)
    fr = [arch(u, d_vs[0], .007) for u in d_us] + [arch(d_us[-1], v, .007) for v in d_vs[1:]] + [arch(u, d_vs[-1], .007) for u in d_us[-2::-1]] + [arch(d_us[0], v, .007) for v in d_vs[-2:0:-1]]
    b.tube(fr[::1], .0036, NIK, n=4, closed=True)
    for y in (Y0 + .02, Y1 - .02):
        b.tube([belly(A0 - .01, y - .009, .006), belly(A0 - .01, y + .009, .006)], .0055, NIK, n=8)
    # stock: enamel limb from the back of the stove over the fist to the scuttle
    def limb(t):
        loft(t, [(0, .0, .095, .03, .048), (0, .006, .06, .0215, .034), (0, .012, .02, .019, .026), (0, .012, -.03, .0185, .0225), (0, .004, -.08, .0165, .0195), (0, -.012, -.135, .017, .022), (0, -.022, -.18, .023, .03), (0, -.03, -.205, .031, .044), (0, -.032, -.216, .034, .05)], ENAM, n=16)
        t.ball(0, .002, -.018, .019, ENAM, s=(1, 1, 1.4))
    cast(b, ENAM, limb, voxel=.0036, smooth=6, tris=640)
    # grip: turned ash like the handle of a coal shovel
    G = [(0, -.006, -.018, .0165, .022), (0, -.03, -.022, .0165, .0215), (0, -.062, -.029, .019, .024), (0, -.096, -.036, .0175, .022)]
    loft(b, G, ASH, n=12, p=2.1, step=3)
    with aim(b, (0, -.093, -.0355), (0, -.15, -.048)):
        b.lathe(0, 0, 0, [(.018, -.004), (.0225, .0), (.0235, .006), (.021, .012), (.012, .015), (.0085, .018)], NIK, n=16)
        b.torus(0, .028, 0, .0105, .003, NIK, n=12, k=5, axis="x")
    b.lathe(0, -.016, -.0195, [(.0215, 0), (.024, .002), (.024, .007), (.0215, .009)], NIK, n=16)
    trigger(b, z=.026, y=-.012, mat=NIK, guard=None)
    b.tube(curve([(0, -.02, .078), (0, -.05, .072), (0, -.066, .05), (0, -.063, .024), (0, -.05, .006)], 3), .0045, NIK, n=6)
    # the scuttle: black japan, a high lip at the back that sits in the shoulder, heaped with coal
    F, C = Vector((0, -.125, -.262)), 20
    def scut(t, a, o=0.):
        r = .036 + .02 * t + .006 * t * t - .006 * sin(t * PI) + o
        back = .5 - .5 * cos(a)  # 1 toward the shoulder
        y = -.112 + t * (.1 + .062 * back ** 1.5)
        return (r * sin(a) * (.86 + .1 * t), y, F.z - .004 * t + r * cos(a) * (1 + .18 * back * t))
    an = [2 * PI * i / C for i in range(C)]
    skinned(b, [[scut(t, a) for a in an] for t in (0, .25, .5, .75, 1)] + [[scut(t, a, -.003) for a in an] for t in (1, .8, .62)], JAPAN, 45)
    sa = [-.75 + 1.5 * i / 8 for i in range(9)]
    slab(b, lambda a, t, o: Vector(scut(t, a, o)), sa, [.18, .4, .65, .86], -.001, .005, NIK)
    b.tube([scut(1, a, .0005) for a in an], .0042, NIK, n=6, closed=True)
    b.tube([scut(.52, a, .001) for a in an], .0024, NIK, n=4, closed=True)
    b.lathe(0, -.128, F.z, [(0, .003), (.03, .002), (.0375, .0), (.0395, .004), (.034, .01), (.036, .017)], NIK, n=20)
    for i, (x, y, z, r) in enumerate(((0, -.03, .012, .024), (-.026, -.022, -.01, .021), (.024, -.024, -.012, .022), (.0, -.008, -.022, .022), (-.018, -.004, -.044, .017), (.02, -.002, -.043, .018), (.022, -.032, .02, .016), (-.022, -.034, .021, .016), (0, .008, -.055, .014))):
        b.ball(x * .75, y, F.z + z * .75 - .002, r * .92, EMBER if i in (3, 7) else COAL, sub=1, bump=.5, bs=1.6, soft=20)
    # its bail lies forward over the coal
    q = g.part("bail", (0, -.03, F.z + .004), dict(kind="lag", axis="x", angle=.5))
    P = curve([(-.058, 0, 0), (-.057, .028, .016), (-.035, .062, .034), (0, .074, .04), (.035, .062, .034), (.057, .028, .016), (.058, 0, 0)], 3)
    q.tube(P, .003, NIK, n=6)
    q.tube(P[7:12], .0065, ASH, n=8)
    for s in (1, -1):
        b.cyl(s * .0555 - .006, -.03, F.z + .004, .008, .012, NIK, n=10, axis="x", bev=.0015)
    # front handle: a nickel bail from the pipe to the base, a cool coil of wire where the hand goes
    P = curve([(0, .104, .268), (0, .096, .3), (0, .07, .317), (0, .0, .318), (0, -.09, .318), (0, -.117, .3), (0, -.115, .262), (0, -.104, .235)], 3)
    b.tube(P[0:3:2] + P[3:7] + P[8:11:2] + P[12:], .0052, NIK, n=6)
    spring_y = lambda i: (.0135 * cos(2 * PI * i / 7), -.093 + .098 * i / 56, .318 + .0135 * sin(2 * PI * i / 7))
    b.tube([spring_y(i) for i in range(57)], .0052, NIK, n=4)
    for y in (-.098, .006):
        b.lathe(0, y - .004, .318, [(.006, 0), (.0165, .001), (.0165, .006), (.006, .008)], ENAM, n=14)
    b.lathe(0, PY - R - .006, .268, [(.009, -.002), (.009, .008)], NIK, n=10)
    # the cap over the mouth, on a pin above it, with a counterweight
    c = g.part("cap", (0, PY + R + .011, .462), dict(kind="open", axis="x", angle=-1.35, when="fire"))
    with c.at(0, 0, .004, rx=-.42):
        c.lathe(0, -(R + .008), .0, [(0, .013), (.016, .011), (.03, .006), (.0425, -.001), (.038, -.003), (0, .004)][::-1], ENAM, n=20, axis="z")
        c.lathe(0, -(R + .008), .012, [(.008, 0), (.006, .003), (0, .0055)], NIK, n=10, axis="z")
        c.box(0, -.022, .003, .012, .026, .006, NIK, bev=.0015)
    c.cyl(-.013, 0, 0, .0048, .026, NIK, n=8, axis="x")
    c.rod((0, 0, 0), (0, .02, -.02), .0032, NIK, 6)
    c.ball(0, .024, -.024, .0085, NIK, sub=1)
    for s in (1, -1):
        b.box(s * .0105, PY + R, .462, .0045, .016, .012, NIK, bev=.001)
    # draft wheel on the left, five holes that show the fire
    w = g.part("draft", tuple(belly(PI, -.012, .004)), dict(kind="step", axis="x", angle=round(PI / 5, 4), time=.3))
    cx = belly(PI, -.012).x
    b.cyl(cx - .014, -.012, SC.z, .04, .0165, NIK, n=24, axis="x", bev=.002)
    b.cyl(cx + .002, -.012, SC.z, .034, .0015, EMBER, n=16, axis="x")
    cut(w, ENAM, lambda t: t.cyl(0, 0, 0, .036, .004, ENAM, n=20, axis="x"), lambda t: [t.cyl(-.01, .0215 * sin(i * PI * .4), .0215 * cos(i * PI * .4), .0085, .03, ENAM, n=8, axis="x") for i in range(5)], bev=0)
    w.lathe(.004, 0, 0, [(.011, 0), (.0095, .003), (.005, .005), (.005, .01), (.0085, .013), (.0085, .017), (0, .02)], NIK, n=12, axis="x")
    loose.stove(g.loose("x_bomb"), COAL, EMBER, EMBER_Y)


# ================================================================ Baked Alaska: a flaming dessert on its silver stand
MERI = M("fbf4e4", .3, 0, edge="ffffff", vary=.03, ao=.75)
TOAST = M("bd7428", .38, 0, edge="dc9a4a", vary=.12, scale=18)
TOAST_L = M("f0cd90", .34, 0, edge="f8e0b0", vary=.08, scale=18)
SILV = M("c4ccd2", .26, .55, edge="ffffff")
SILV_D = M("8d979f", .34, .5, edge="dfe7ea")
STRAWB = M("ee7f97", .45, 0, vary=.08, scale=20, edge="ffc2cc")
CHOC = M("5f3524", .4, 0, vary=.1, scale=20, edge="9a6246")
SPONGE = M("ecc06a", .85, 0, vary=.15, scale=30, edge="ffe4a4")
CHERRY = M("c4122c", .15, .05, edge="ff8a8a")
BLUEF = Mat("1c54f0", .4, glow=1, wear=0, dirt=0, vary=.1)
AMBERF = Mat("ff9a2a", .4, glow=1, wear=0, dirt=0, vary=.08)
ENWHITE = M("e9ecec", .32, .08, edge="ffffff", vary=.03)
PINKE = M("f08fa6", .28, .05, edge="ffd0da", vary=.04)
KC = Vector((0, .036, .035))
KR = .126


def cast_in(m, draw, field, bands, soft=70, **kw):
    """A casting with more than one color. field(point) is a number; bands = [(up to, surface)...]. The colors meet on clean lines"""
    t = Model("cast", ground=False)
    cast(t, bands[0][1], draw, **kw)
    bm, _, mt, _ = t.parts[0]
    bm.transform(mt)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    V = {v: field(v.co) for v in bm.verts}
    lo = -1e9
    for hi, mat in bands:
        at, vs, fs = {}, [], []
        for f in bm.faces:
            poly = [(v.co.copy(), V[v]) for v in f.verts]
            for lim, sign in ((lo, 1), (hi, -1)):
                o = []
                for i in range(len(poly)):
                    (p, a), (r, c) = poly[i], poly[(i + 1) % len(poly)]
                    ina, inc = (a - lim) * sign >= 0, (c - lim) * sign >= 0
                    if ina:
                        o.append((p, a))
                    if ina != inc:
                        o.append((p.lerp(r, (lim - a) / (c - a)), lim))
                poly = o
            k = []
            for p, _ in poly:
                h = tuple(round(c, 5) for c in p)
                if h not in at:
                    at[h] = len(vs)
                    vs.append(tuple(p))
                if at[h] not in k:
                    k.append(at[h])
            if len(k) > 2:
                fs.append(tuple(k))
        seen, keep = set(), []
        for f in fs:
            h = tuple(sorted(f))
            if h not in seen:
                seen.add(h)
                keep.append(f)
        if keep:
            m.faces(vs, keep, mat, soft=soft)
        lo = hi
    bm.free()


def dome(a, e, k=1.):
    """On the meringue: a turns round from the right to ahead, e from the plate (0) to the top (1)"""
    q = e * PI / 2
    r = KR * k * cos(q) ** .82
    return Vector((-r * cos(a), KC.y + .148 * k * sin(q), KC.z + r * sin(a)))


@fused("burner+icebox", muzzle=[0, .072, .365], L=dict(p=[0, .262, -.02]), mag=[.03, .215, .06], off=[.12, .08, .02], act=[0, .262, .02],
       junk=[[-.1, .02, -.09], [.1, .02, -.09], [.02, -.028, .1]],
       flash=dict(kind="spit", col="#9fd8ff", size=.55), fx=[dict(kind="flame", at=[-.148, .05, .08], when="always", col="#4f9dff", n=1), dict(kind="flame", at=[.148, .05, .0], when="always", col="#4f9dff", n=1), dict(kind="frost", at=[0, .07, .36], when="fire", col="#e8f8ff", n=7), dict(kind="flame", at=[0, .07, .34], when="fire", col="#6fb4ff", n=4), dict(kind="steam", at=[0, .2, .03], when="hot", col="#fff4e0", n=2)])
def baked_alaska(g):
    b = g.body
    W0, W1 = .12, .98  # the slice that is cut out, on the right toward the front
    # cake stand: a silver plate with a beaded, scalloped edge on a turned foot that is the grip
    b.lathe(0, 0, KC.z, [(.09, .006), (.138, .016), (.16, .0275)], ENWHITE, n=36)
    b.lathe(0, 0, KC.z, [(.158, .0265), (.1665, .0325), (.1635, .0365), (.157, .0355), (.138, .0265), (.0, .024)], SILV, n=40, soft=35)
    b.lathe(0, 0, KC.z, [(.0, -.012), (.05, -.012), (.056, -.006), (.075, .001), (.09, .006)], ENWHITE, n=28)
    # grip: a silver baluster, fluted where the fist goes
    G = [(.012, -.02, .027), (-.004, -.052, .0225), (-.012, -.056, .0195), (-.03, -.06, .0205), (-.055, -.066, .0225), (-.08, -.072, .0215), (-.1, -.077, .018), (-.107, -.079, .02), (-.114, -.081, .026), (-.122, -.083, .03), (-.13, -.085, .03)]
    n = 24
    rr = []
    for i, (y, z, r) in enumerate(G):
        f = .12 if 3 <= i <= 6 else 0
        rr.append([(r * .88 * (1 + f * (abs(cos(4 * 2 * PI * j / n)) - .6)) * cos(2 * PI * j / n), y - .22 * r * sin(2 * PI * j / n) * (i > 0), z + r * 1.05 * (1 + f * (abs(cos(4 * 2 * PI * j / n)) - .6)) * sin(2 * PI * j / n)) for j in range(n)])
    skinned(b, rr[:3], SILV, 50)
    skinned(b, rr[2:8], PINKE, 50)
    skinned(b, rr[7:], SILV, 50)
    trigger(b, z=-.012, y=-.012, mat=SILV_D, guard=SILV, z1=.052, low=-.06)
    # sponge, then ice cream in layers, seen where the slice is gone
    an = [W1 + (2 * PI - W1 + W0) * i / 30 for i in range(31)]
    H = [(0, .11, SPONGE), (.11, .36, STRAWB), (.36, .5, CHOC), (.5, .74, M("fff0d2", .45, 0, edge="ffffff", vary=.04)), (.74, .88, STRAWB), (.88, 1.04, CHOC)]
    # the two faces of the cut
    for w, sgn in ((W0, 1), (W1, -1)):
        d = Vector((-cos(w), 0, sin(w)))
        t = Vector((sin(w), 0, cos(w))) * sgn
        for lo, hi, c in H:
            q0, q1 = lo * .134, hi * .134
            f = lambda y: KR * .93 * max(.0, 1 - (y / .140) ** 2) ** .41
            P = []
            for y in (q0, (q0 + q1) / 2, q1):
                P.append((f(y), y))
            pts = [(0., q0)] + P + [(0., q1)]
            v = [d * x + Vector((0, KC.y - .008 + y, KC.z)) + t * o for o in (.0, -.012) for x, y in pts]
            m_ = len(pts)
            fs = [tuple(range(m_)), tuple(range(m_, 2 * m_))] + [(i, (i + 1) % m_, m_ + (i + 1) % m_, m_ + i) for i in range(m_)]
            solid(b, [tuple(p) for p in v], fs, c, 30)
    # meringue: a shell pulled up into curling peaks, toasted at the tips
    P = []
    ROW = [(.12, 10, .034), (.42, 8, .042), (.7, 5, .042), (.9, 2, .036)]
    for k, (e, n_, h) in enumerate(ROW):
        for i in range(n_):
            a = W1 + .16 + (2 * PI - W1 + W0 - .32) * (i + (.0 if k % 2 else .35)) / (n_ - .3)
            if a > 2 * PI + W0 - .1 or (abs(a - PI / 2) < .5 and e < .5) or (abs(a - PI / 2) < .45 and e > .6):
                continue
            P.append((a + .1 * sin(i * 4.1 + k), e + .05 * sin(i * 2.9 + 2 * k), h * (1 + .2 * sin(i * 2.3 + k))))

    def peak(a, e, h):
        p = dome(a, e, .95)
        o = (p - Vector((0, KC.y - .06, KC.z))).normalized()
        s = Vector((sin(a), 0, cos(a)))
        up = Vector((0, 1, 0))
        return [p - o * .006 - s * h * .2, p + o * h * .35 + up * h * .05 - s * h * .12, p + o * h * .72 + up * h * .28 + s * h * .08, p + o * h * .92 + up * h * .62 + s * h * .42, p + o * h * .86 + up * h * .84 + s * h * .8]

    def shell(t):
        rows = []
        for e in (0, .1, .25, .42, .6, .78, .92):
            rows.append([dome(a, e) for a in an] + [dome(a, e, .86) for a in an[::-1]])
        skinned(t, rows, MERI)
        t.ball(0, KC.y + .137, KC.z, .024, MERI, s=(1.5, .7, 1.5))
        for a, e, h in P:
            q = peak(a, e, h)
            K = curve(q, 2)
            rr = (.031, .0325, .031, .026, .0195, .0135, .009, .0062, .0045)
            sweep(t, K, [(cos(2 * PI * i / 10), sin(2 * PI * i / 10)) for i in range(10)], MERI, scale=lambda u: rr[round(u * 8)])
        for w in (W0, W1):  # the lips of the cut roll over
            t.tube([dome(w + (.05 if w == W1 else -.05), e, .95) for e in (0, .15, .3, .45, .6, .75, .9)], .0095, MERI, n=8)
    tips = [peak(*q) for q in P]

    def brown(c):
        return min(min((c - q[4]).length / .012, (c - q[3]).length / .008) for q in tips)
    cast_in(b, shell, brown, [(1, TOAST), (2., TOAST_L), (1e9, MERI)], voxel=.0044, smooth=3, tris=1900)
    # silver bail over the top with a cool horn sleeve, a cherry on the crown
    BL = curve([(0, .034, -.13), (0, .1, -.155), (0, .2, -.135), (0, .255, -.075), (0, .262, -.02), (0, .259, .03), (0, .24, .085)], 4)
    strap(b, BL, keys((0, .03), (.35, .015), (.8, .013), (1, .017)), keys((0, .009), (1, .009)), SILV, k=8)
    b.tube(curve([BL[13], BL[15], BL[18], BL[20]], 3), .0128, CHERRY, n=12)
    for i in (13, 20):
        with aim(b, BL[i], Vector(BL[i]) + (Vector(BL[i + 1]) - Vector(BL[i - 1]))):
            b.lathe(0, 0, 0, [(.012, -.004), (.0155, -.002), (.0155, .002), (.012, .004)], SILV, n=14)
    # its front end is a scroll that dips to the crown of the cake
    b.tube(curve([(0, .24, .085), (0, .222, .1), (0, .203, .092), (0, .203, .075), (0, .217, .072)], 3), .0078, SILV, n=8, r2=.0045)
    b.rod((0, .206, .084), (0, KC.y + .108, .072), .0055, SILV, 8)
    # piping tip: the cold comes out of the ice cream through a star
    ty = .074
    with b.at(0, ty, 0, s=(.88, .88, 1)):
        b.lathe(0, 0, .148, [(.044, 0), (.0505, .002), (.0525, .009), (.0505, .016), (.045, .019)], SILV_D, n=26, axis="z")
        for i in range(12):
            a = i * PI / 6
            b.box(.0525 * cos(a), .0525 * sin(a) - .004, .157, .005, .008, .011, SILV_D, bev=0) if i % 2 else None
        b.lathe(0, 0, .165, [(.044, 0), (.0435, .004), (.0335, .075), (.026, .128), (.0245, .134)], SILV, n=28, axis="z", soft=50)
        b.lathe(0, 0, .206, [(.0385, 0), (.0402, .0015), (.0398, .0045), (.0372, .006)], SILV_D, n=26, axis="z")
        for i in range(7):  # the teeth of the star, folded in
            a = 2 * PI * i / 7 + PI / 2
            with b.at(0, 0, 0, rz=a - PI / 2):
                w = .0106
                v = [(-w, .0225, .298), (0, .0258, .298), (w, .0225, .298), (w * .72, .0205, .324), (0, .0235, .33), (-w * .72, .0205, .324), (0, .0125, .362)]
                q = [(x, y - .0032, z - (.002 if k == 6 else 0)) for k, (x, y, z) in enumerate(v)]
                F = [(0, 1, 4, 5), (1, 2, 3, 4), (5, 4, 6), (4, 3, 6)]
                solid(b, v + q, F + [tuple(7 + j for j in f[::-1]) for f in F] + [(0, 5, 12, 7), (5, 6, 13, 12), (6, 3, 10, 13), (3, 2, 9, 10), (2, 1, 8, 9), (1, 0, 7, 8)], SILV, 30)
        b.lathe(0, 0, .297, [(.0195, 0), (.014, .028), (.006, .046), (0, .052)], STRAWB, n=12, axis="z")
    cast(b, STRAWB, lambda t: [t.ball(0, .066, .125, .05, STRAWB), t.lathe(0, .072, .144, [(0, -.02), (.05, -.012), (.056, .0), (.049, .01), (0, .012)], STRAWB, n=24, axis="z")] + [t.ball(.05 * cos(i), .072 + .05 * sin(i), .152, .009, STRAWB, sub=1) for i in range(1, 7)], voxel=.0045, smooth=4, tris=360)
    # spirit burner: a ring of pipe under the edge with a row of jets
    J = [i for i in range(14)]
    b.torus(0, .0405, KC.z, .1475, .0035, SILV_D, n=36, k=5)
    f = g.part("flames", (0, .044, KC.z), dict(kind="beat", size=.09))
    for i in J:
        a = (i + .5) * PI / 7
        c, s = cos(a), sin(a)
        h = .028 * (1 + .28 * sin(i * 2.1))
        with f.at(.1475 * c, 0, .1475 * s, ry=-a):
            f.lathe(0, 0, 0, [(.0035, -.002), (.0082, h * .2), (.0078, h * .42), (.003, h * .62)], BLUEF, n=7, soft=80)
            loft(f, [(0, h * .4, 0, .0066, .006), (-.001, h * .68, .001, .006, .0052), (.001, h * 1.05, .004, .0032, .0028), (.005, h * 1.5, .006, .0003, .0003)], AMBERF, n=6, step=1, soft=80)
    # the valve of the burner, a silver leaf that turns
    v = g.part("valve", (-.112, -.012, -.05), dict(kind="step", axis="y", angle=round(PI / 3, 4), time=.25))
    v.lathe(0, -.016, 0, [(0, 0), (.0115, .0005), (.013, .003), (.0115, .0055), (.005, .007), (.005, .018)], CHERRY, n=10)
    b.lathe(-.112, -.006, -.05, [(0, -.004), (.0085, -.002), (.0085, .008), (.006, .02)], SILV_D, n=10)
    b.tube(curve([(-.112, .002, -.05), (-.13, .004, -.045), (-.151, .014, -.036), (-.148, .036, -.012), (-.1465, .0405, .02)], 3), .0036, SILV_D, n=5)
    # the cherry
    c = g.part("cherry", (0, KC.y + .152, KC.z - .008), dict(kind="lag", axis="x", angle=.22))
    c.ball(0, .012, 0, .0185, CHERRY, sub=2)
    c.tube(curve([(0, .029, 0), (.003, .044, -.004), (.013, .058, -.012)], 3), .0018, M("5f7a2e", .6, 0), n=5)


# ================================================================ Double Icebox: an ice-cream maker with two churns that turn against each other, standing on a skate
POLAR = M("eef3f5", .24, .04, edge="ffffff", vary=.025)
SILVER = M("b9c6cf", .26, .55, edge="ffffff")
DEEP = M("1d4f9c", .26, .15, edge="7fb4f0", vary=.05)
HIDE = M("23427a", .55, 0, vary=.12, scale=20, edge="6f97d6")
SNOWM = Mat("f4fbff", .7, glow=.12, wear=0, dirt=0, vary=.03, ao=.5)
FROSTG = Mat("8fc4e4", .18, .05, glow=.16, wear=0, dirt=0, vary=.06, ao=.3)
SHEEN = Mat("ffffff", .2, glow=.55, wear=0, dirt=0, vary=0, ao=0)
SCREWM = Mat("cfdde8", .3, .25, glow=.14, wear=.2, dirt=0, rust=0, vary=.03, ao=.5)
RIME = Mat("dcf4ff", .5, glow=.18, wear=0, dirt=0, vary=.06, ao=.6)
CX, CY = .067, .088


@fused("icebox+icebox", muzzle=[0, .066, .47], L=dict(p=[0, .238, -.02]), mag=[0, .19, .115], off=[.1, .12, .04], act=[.02, .23, .03],
       junk=[[-.03, .0, .13], [.03, .0, .13], [0, .155, .03]],
       flash=dict(kind="bloom", col="#dff6ff", size=.95), fx=[dict(kind="frost", at=[0, .066, .46], when="fire", col="#eafaff", n=10), dict(kind="steam", at=[0, .03, .45], when="always", col="#dff4ff", n=2), dict(kind="frost", at=[CX, CY, .05], when="fire", col="#ffffff", n=3), dict(kind="drip", at=[0, -.03, .46], when="always", col="#bfe8ff", n=1)])
def double_icebox(g):
    b = g.body

    def frame(t):
        for z in (-.114, .152):
            for s in (1, -1):
                t.cyl(s * CX, CY, z, .0645, .022, POLAR, n=32, axis="z")
            t.box(0, CY - .046, z + .011, .09, .092, .022, POLAR, bev=.004)
        loft(t, [(0, .04, -.114, .034, .03), (0, .016, -.075, .024, .03), (0, .006, -.02, .027, .024), (0, .008, .06, .032, .024), (0, .03, .165, .044, .034)], POLAR, n=16)
        loft(t, [(0, .142, -.105, .017, .019), (0, .147, -.02, .0155, .013), (0, .147, .06, .0165, .013), (0, .142, .165, .02, .02)], POLAR, n=14)
        t.cyl(0, .13, .115, .029, .045, POLAR, n=24)
        # posts of the handle, the stanchion of the skate
        loft(t, [(0, .15, -.1, .0165, .018), (0, .185, -.108, .011, .011), (0, .22, -.098, .011, .011), (0, .238, -.075, .0115, .0115)], POLAR, n=12)
        loft(t, [(0, .15, .052, .0165, .018), (0, .185, .06, .011, .011), (0, .22, .052, .011, .011), (0, .238, .032, .0115, .0115)], POLAR, n=12)
        loft(t, [(0, .01, .105, .02, .03), (0, -.04, .108, .0115, .014), (0, -.09, .112, .009, .011), (0, -.135, .115, .011, .022), (0, -.158, .116, .009, .036)], POLAR, n=12)
        t.ball(0, .0, -.06, .0225, POLAR, s=(1, 1, 1.25))
    cast(b, POLAR, frame, voxel=.0042, smooth=5, tris=1600)
    # churns: frosted glass, of which the far wall is drawn, held by silver hoops
    for s in (1, -1):
        b.lathe(s * CX, CY, -.094, [(.056, 0), (.0565, .123), (.056, .247)][::-1], FROSTG, n=24, axis="z")
        for z in (-.095, .144):
            b.lathe(s * CX, CY, z, [(.055, 0), (.0605, .001), (.0605, .007), (.055, .008)][:3] + [(.055, .0075)], DEEP, n=22, axis="z")
        b.lathe(s * CX, CY, .0225, [(.0563, 0), (.059, .003), (.0563, .006), (.0563, 0)], SILVER, n=22, axis="z")
        for a, z0, z1, r in ((.95, -.07, -.005, .0019), (.95, .045, .12, .0019), (1.2, .06, .1, .0012)):
            b.rod((s * (CX + .0565 * cos(a)), CY + .0565 * sin(a), z0), (s * (CX + .0565 * cos(a)), CY + .0565 * sin(a), z1), r, SHEEN, 4)
        # what turns inside: snow on a silver screw, driven by its gear at the back
        w = g.part("churn" + "ab"[s < 0], (s * CX, CY, .03), dict(kind="spin", axis="z", idle=.14 * s, fire=1.8 * s))
        rw = [(0, -.122)] + [(.0335 + .0045 * sin(i * 2.4 + s) + .002 * cos(i * 5.1), -.12 + .24 * i / 9) for i in range(10)] + [(0, .121)]
        w.lathe(0, 0, 0, rw, SNOWM, n=10, axis="z")
        hz = lambda i: (.0445 * cos(s * 2 * PI * i / 9), .0445 * sin(s * 2 * PI * i / 9), -.118 + .236 * i / 32)
        w.tube([hz(i) for i in range(33)], .0062, SCREWM, n=4)
        N = 14
        o = []
        for i in range(N):
            a = 2 * PI * (i + (0 if s > 0 else .5)) / N
            for da, r in ((-.27, .0605), (-.13, .0715), (.13, .0715), (.27, .0605)):
                o.append(((r) * cos(a + da * 2 * PI / N), r * sin(a + da * 2 * PI / N)))
        gm = DEEP if s > 0 else SILVER
        cut(w, gm, lambda t: t.prism(o, .009, gm, z=-.155, bev=0), lambda t: [t.cyl(.036 * cos(i * PI * .4 + .3), .036 * sin(i * PI * .4 + .3), -.18, .0128, .05, gm, n=8, axis="z") for i in range(5)], bev=0)
        w.lathe(0, 0, -.176, [(0, -.001), (.0095, .001), (.0105, .01), (.018, .014), (.018, .018)], SILVER if s > 0 else DEEP, n=14, axis="z")
        w.cyl(0, 0, -.152, .009, .03, SILVER, n=8, axis="z")
        if s > 0:  # the knob to turn it by hand
            q = (.05 * cos(.93), .05 * sin(.93))
            w.lathe(*q, -.207, [(0, 0), (.007, .001), (.0095, .008), (.0085, .02), (.0055, .034), (.0055, .05)], POLAR, n=10, axis="z")
    # horn: two streams run together in one silver swan's neck
    ST = [(.172, .088, .122, .058, .3), (.19, .089, .117, .058, .3), (.225, .094, .088, .053, .22), (.262, .1, .063, .0475, .08), (.3, .103, .05, .044, 0), (.34, .1, .0445, .0425, 0), (.38, .09, .0485, .0475, 0), (.41, .081, .0585, .0585, 0), (.437, .0725, .075, .075, 0), (.455, .067, .097, .097, 0), (.462, .0655, .107, .107, 0)]
    n = 28

    def horn_row(z, y, a, h, p, tilt, k=1.):
        o = []
        for i in range(n):
            u = 2 * PI * i / n
            c, q = cos(u), sin(u)
            yy = h * k * q * (1 - p * math.exp(-(c / .28) ** 2))
            o.append((a * k * c, y + yy * cos(tilt), z - yy * sin(tilt)))
        return o
    tl = [0, 0, .12, .1, 0, -.12, -.22, -.24, -.24, -.24, -.24]
    rows = [horn_row(*q, t) for q, t in zip(ST, tl)]
    skinned(b, rows + [horn_row(.468, .064, .106, .106, 0, -.24), horn_row(.466, .0645, .0985, .0985, 0, -.24)], SILVER, 45, caps=False)
    skinned(b, [horn_row(.467, .0645, .0985, .0985, 0, -.24), horn_row(.45, .068, .083, .083, 0, -.24), horn_row(.425, .076, .06, .06, 0, -.24), horn_row(.395, .086, .043, .043, 0, -.22), horn_row(.36, .096, .034, .034, 0, -.15)], DEEP, 45, caps=False)
    b.lathe(0, .097, .352, [(.036, .004), (.0, .0)], HOLE, n=12, axis="z")
    skinned(b, [horn_row(z, y, a, h, p, 0) for z, y, a, h, p in ((.168, .088, .127, .062, .28), (.1755, .088, .129, .064, .28), (.183, .088, .127, .062, .28), (.185, .088, .118, .055, .28))], DEEP, 30)
    skinned(b, [horn_row(.318, .1025, r, r - .002, 0, -.04) for r in (.046,)] + [horn_row(.32, .1025, .0515, .0495, 0, -.04), horn_row(.327, .1015, .0515, .0495, 0, -.05), horn_row(.329, .1015, .046, .044, 0, -.05)], DEEP, 30)
    # rime on the lip, thicker below, with a few icicles
    def rime(t):
        for i in range(26):
            u = 2 * PI * i / 26 + .1
            low = max(0, -sin(u))
            p = Vector((.103 * cos(u), .0645 + .103 * sin(u) * cos(.24), .466 + .103 * sin(u) * sin(.24)))
            t.ball(*p, .0085 + .0065 * low + .0025 * sin(i * 2.7), RIME, sub=1)
        for u, L in ((-2.1, .028), (-1.75, .05), (-1.45, .036), (-1.1, .046), (-.8, .022)):
            p = Vector((.103 * cos(u), .0645 + .103 * sin(u), .466 - .024 * abs(sin(u))))
            t.rod(p, p + Vector((0, -L, 0)), .0095, RIME, 8, r2=.0032)
    cast(b, RIME, rime, voxel=.0052, smooth=2, tris=500)
    # handle, bound in blue hide
    P = curve([(0, .238, -.078), (0, .2415, -.05), (0, .2415, .008), (0, .238, .034)], 6)
    sweep(b, P[::2], oval(1, 1, 10), HIDE, scale=lambda t: .0135 + .002 * sin(PI * t) + .0009 * (round(t * 9) % 2))
    for z in (-.079, .035):
        b.lathe(0, .238, z - .0035, [(.012, 0), (.0165, .001), (.0165, .006), (.012, .007)], SILVER, n=16, axis="z")
    # grip: blue hide in turns, a silver cap that the skate is bolted to
    G = [(0, .0, -.058, .0185, .0255), (0, -.03, -.065, .0175, .0225), (0, -.065, -.074, .0195, .0255), (0, -.1, -.084, .0185, .0245)]
    rows = []
    for i in range(17):
        t = i / 16
        q = pick([(-a[1], a[2], a[3], a[4]) for a in G], .1 * t)
        k = 1 + (.045 if i % 2 else -.01)
        rows.append([(q[1] * k * cos(2 * PI * j / 12), -.1 * t - .004 * cos(2 * PI * j / 12), q[0] + q[2] * k * sin(2 * PI * j / 12)) for j in range(12)])
    skinned(b, rows, HIDE, 60)
    with aim(b, (0, -.098, -.0835), (0, -.158, -.097)):
        b.lathe(0, 0, 0, [(.02, -.003), (.025, .001), (.024, .008), (.0145, .018), (.0125, .035), (.019, .062)], SILVER, n=14)
    trigger(b, z=-.008, y=-.016, mat=DEEP, guard=SILVER, z1=.052, low=-.064)
    # the skate: a hollow-ground blade whose toe curls back on itself
    K = curve([(0, -.15, -.2), (0, -.166, -.165), (0, -.172, -.1), (0, -.172, .05), (0, -.172, .22), (0, -.166, .3), (0, -.142, .366), (0, -.098, .4), (0, -.055, .392), (0, -.034, .36), (0, -.046, .33), (0, -.068, .336)], 2)
    m_ = len(K) - 1
    strap(b, K, keys((0, .005), (.1, .0075), (.75, .0085), (1, .007)), keys((0, .006), (.12, .024), (.6, .024), (.8, .015), (1, .007)), SILVER, side=X, k=8, sq=.5)
    b.tube([(p[0], p[1] + .0145, p[2]) for p in K[3:12]], .006, DEEP, n=7)
    b.ball(0, -.068, .337, .0095, DEEP, sub=2)
    # hopper for the salt and ice: a lid on a hinge
    b.lathe(0, .173, .115, [(.026, 0), (.031, .001), (.031, .005), (.026, .006)], DEEP, n=22)
    h = g.part("lid", (0, .181, .086), dict(kind="open", axis="x", angle=-1.4, when="reload"))
    h.lathe(0, -.002, .029, [(0, 0), (.0305, 0), (.0305, .003), (.025, .011), (.013, .0165), (.0045, .019), (.0085, .027), (0, .035)], SILVER, n=18)
    h.cyl(-.011, .001, 0, .0042, .022, DEEP, n=8, axis="x")
    # frost gauge between the gears, facing the one who holds it
    b.lathe(0, .148, -.112, [(.021, 0), (.021, -.018), (.018, -.021), (.0165, -.0185), (0, -.0185)][::-1], SILVER, n=20, axis="z")
    b.cyl(0, .148, -.1318, .0165, .001, POLAR, n=16, axis="z")
    for i in range(7):
        a = PI * (-.15 + 1.3 * i / 6)
        with b.at(0, .148, -.1322, rz=a):
            b.box(.0128, -.0008, 0, .0045, .0016, .0008, DEEP if i > 1 else CHERRY, bev=0)
    q = g.part("needle", (0, .148, -.1335), dict(kind="swing", axis="z", angle=1.4, time=.6))
    q.prism([(-.0018, -.004), (.0018, -.004), (.0006, .0125), (-.0006, .0125)], .001, CHERRY, bev=0)
    q.cyl(0, 0, -.001, .0028, .002, SILVER, n=8, axis="z")


# ================================================================ Snow Globe: a night street in a ball of glass, with a stock and a barrel
MIDN = M("2f4c98", .28, .08, edge="7d97dd", vary=.06)
AUR = M("e6b450", .28, .55, edge="ffedb4")
SNOWC = M("f7fafd", .6, 0, edge="ffffff", vary=.02, ao=.8)
SKY_T = Mat("22418f", .15, glow=.3, wear=0, dirt=0, vary=.04, ao=.2)
SKY_L = Mat("5c86cc", .15, glow=.32, wear=0, dirt=0, vary=.04, ao=.2)
GSNOW = Mat("eef5ff", .7, glow=.42, wear=0, dirt=0, vary=.02, ao=.35)
FLAKE = Mat("ffffff", .6, glow=.75, wear=0, dirt=0, vary=0, ao=0)
WIN = Mat("ffc65a", .5, glow=1, wear=0, dirt=0, vary=.05, ao=0)
GC, GR = Vector((0, .056, .175)), .122
HZ = .084  # the hoops stand this far before and behind the middle


def tint(c):
    return Mat(c, .6, glow=.3, wear=0, dirt=0, vary=.05, ao=.45)


@fused("icebox+thumper", muzzle=[0, GC.y, .455], sight=[0, .193, .095], butt=[0, -.02, -.31], L=dict(p=[0, -.045, .345]), item=["x_ball", .16], mag=[.03, .075, .45], off=[.12, -.02, .08], act=[.115, -.08, .175], turn=.03,
       junk=[[.055, .03, .285], [-.055, .03, .285], [0, .05, -.05]],
       flash=dict(kind="bloom", col="#eaf6ff", size=.85), fx=[dict(kind="frost", at=[0, GC.y, .45], when="fire", col="#ffffff", n=10), dict(kind="steam", at=[0, GC.y, .45], when="fire", col="#dcefff", n=5), dict(kind="glow", at=[0, -.135, .345], when="always", col="#ffc060", n=1)])
def snow_globe(g):
    b = g.body
    # glass: only the far wall is drawn, so the street shows from every side; dark above, pale at the horizon
    def shell(a0, a1, k, mat):
        P = [(GR * cos(a0 + (a1 - a0) * i / k), GR * sin(a0 + (a1 - a0) * i / k)) for i in range(k + 1)]
        b.lathe(*GC, [(max(0, r) if r > 1e-4 else 0, y) for r, y in P][::-1], mat, n=28, soft=80)
    shell(.32, PI / 2, 5, SKY_T)
    shell(-.95, .32, 4, SKY_L)
    # light on the glass
    on = lambda a, e, k=1.004: GC + Vector((-cos(e) * cos(a), sin(e), cos(e) * sin(a))) * GR * k
    for s in (0, PI):
        f = lambda a: a if s == 0 else PI - a
        b.tube([on(f(1.05 - .9 * i / 9), .86 - .12 * sin(PI * i / 9)) for i in range(10)], .0024, SHEEN, n=4)
        b.tube([on(f(1.9 - .5 * i / 5), -.42) for i in range(6)], .0018, SHEEN, n=4)
    # claws of the setting: gilt hoops before and behind, a carved foot below
    zc = GC.z
    b.lathe(0, GC.y, zc, [(.0885, HZ - .006), (.0935, HZ - .004), (.0955, HZ + .002), (.092, HZ + .008), (.086, HZ + .009)], AUR, n=30, axis="z", soft=40)
    b.lathe(0, GC.y, zc, [(.087, HZ + .008), (.079, HZ + .014), (.066, HZ + .021), (.056, HZ + .03), (.05, HZ + .043)], MIDN, n=28, axis="z", soft=50)
    b.lathe(0, GC.y, zc, [(.0885, -HZ + .006), (.0935, -HZ + .004), (.0955, -HZ - .002), (.092, -HZ - .008), (.082, -HZ - .01)][::-1], AUR, n=30, axis="z", soft=40)
    b.lathe(0, 0, zc, [(.0, -.122), (.096, -.122), (.0995, -.117), (.0995, -.111), (.09, -.1), (.0805, -.086), (.079, -.072), (.088, -.056), (.088, -.045), (.083, -.037), (.075, -.037)], MIDN, n=26, soft=40)
    for y, r in ((-.114, .1), (-.05, .0885)):
        b.torus(0, y, zc, r, .0036, AUR, n=26, k=4)
    b.lathe(0, 0, zc, [(0, -.1255), (.07, -.1255), (.076, -.121)], AUR, n=22)
    # the plate a name would go on
    foot = lambda a, y, o: Vector((-(pick([(-.112, .099), (-.1, .09), (-.086, .0805), (-.072, .079)], y)[0] + o) * cos(a), y, zc + (pick([(-.112, .099), (-.1, .09), (-.086, .0805), (-.072, .079)], y)[0] + o) * sin(a)))
    slab(b, foot, [-.42 + .84 * i / 6 for i in range(7)], [-.104, -.092, -.075], -.002, .0045, AUR)
    for y, w in ((-.083, .28), (-.091, .2)):
        b.tube([foot(-w + 2 * w * i / 4, y, .0048) for i in range(5)], .0011, MIDN, n=3)
    for a in (-.37, .37):
        b.ball(*foot(a, -.089, .005), .0026, MIDN, sub=1)

    # barrel: a midnight tube with gilt bands and a rolled mouth; snow lies on it
    b.lathe(0, GC.y, zc, [(.05, .125), (.0465, .14), (.0465, .245)], MIDN, n=26, axis="z")
    for z, r in ((.13, .0505), (.225, .049)):
        b.lathe(0, GC.y, zc + z, [(r - .003, 0), (r + .002, .0015), (r + .002, .0065), (r - .003, .008)], AUR, n=22, axis="z")
    b.lathe(0, GC.y, zc, [(.0465, .238), (.0555, .243), (.0545, .262), (.0605, .28), (.058, .29), (.047, .29), (.0405, .278), (.038, .2)], AUR, n=22, axis="z", soft=45)
    b.lathe(0, GC.y, zc + .2, [(.0395, .0), (.0, .001)][::-1], HOLE, n=16, axis="z")
    b.lathe(0, GC.y, zc + .212, [(.0385, 0), (.034, .012), (.018, .022), (0, .025)], SNOWC, n=16, axis="z")

    # stock: midnight wood with the back of a sleigh
    ST = [(0, .0557, .047, .0445, .0445), (0, .053, .034, .037, .0385), (0, .044, .012, .026, .032), (0, .022, -.018, .0195, .026), (0, .012, -.07, .018, .023), (0, .001, -.13, .02, .032), (0, -.012, -.19, .0235, .049), (0, -.02, -.245, .025, .062), (0, -.022, -.288, .025, .068)]

    def stock(t):
        loft(t, ST, MIDN, n=18, step=5)
        t.ball(0, .01, -.02, .0205, MIDN, s=(1, 1, 1.3))
    cast(b, MIDN, stock, voxel=.0038, smooth=3, tris=700)
    # the cup the ball rests in from behind
    b.lathe(0, GC.y, zc, [(.087, -HZ - .008), (.08, -HZ - .018), (.067, -HZ - .029), (.053, -HZ - .037), (.0415, -HZ - .046)][::-1], MIDN, n=22, axis="z", soft=60)
    # its end: a gilt runner that curls over at the comb and under at the toe
    R_ = curve([(0, .012, -.246), (0, .03, -.233), (0, .05, -.24), (0, .06, -.262), (0, .05, -.286), (0, .02, -.298), (0, -.03, -.301), (0, -.075, -.298), (0, -.1, -.281), (0, -.1, -.255), (0, -.082, -.243), (0, -.068, -.254)], 2)
    strap(b, R_, keys((0, .012), (.35, .046), (.6, .05), (1, .012)), keys((0, .007), (.4, .01), (1, .007)), AUR, side=X, k=6)
    b.ball(0, .013, -.247, .0095, AUR, sub=1, s=(1.4, 1, 1))
    b.ball(0, -.069, -.254, .0095, AUR, sub=1, s=(1.4, 1, 1))
    # a snow crystal let into each side
    for s in (1, -1):
        c = Vector((s * .0247, -.018, -.205))
        for i in range(6):
            a = i * PI / 3 + PI / 6
            d = Vector((0, sin(a), cos(a)))
            b.tube([c, c + d * .03], .0021, AUR, n=3)
            for q in (.62,):
                for e in (1, -1):
                    d2 = Vector((0, sin(a + e * .9), cos(a + e * .9)))
                    b.tube([c + d * .03 * q, c + d * .03 * q + d2 * .0105], .0015, AUR, n=3)
    # snow has settled on the comb, the barrel and the foot
    def drift(t):
        for z, y, w, h in ((-.115, .034, .0125, .007), (-.14, .036, .0155, .0095), (-.165, .037, .0175, .011), (-.19, .038, .019, .0115), (-.212, .0395, .018, .009)):
            t.ball(0, y, z, .02, SNOWC, s=(w / .02, h / .02, 1.05))
        for x, z, y in ((.016, -.17, .029), (-.017, -.185, .026), (-.014, -.145, .029)):
            t.ball(x, y, z, .0075, SNOWC, s=(.6, 1.5, 1))
        for i in range(9):
            z = .312 + .0105 * i
            t.ball(.004 * sin(i * 2.2), GC.y + .047 + .0035 * sin(i * 1.4), z, .0155, SNOWC, s=(1.75 + .3 * sin(i * 1.9), .72, 1))
        for x, z, y in ((.027, .325, .036), (-.03, .345, .033), (.029, .368, .034), (-.026, .385, .037)):
            t.ball(x, GC.y + y, z, .0085, SNOWC, s=(.8, 1.4, 1))
    cast(b, SNOWC, drift, voxel=.0042, smooth=5, tris=500)
    # grip: midnight, shaped like a turned table leg, gilt at both ends
    G = [(0, .004, -.018, .0145, .0185), (0, -.012, -.02, .0165, .0215), (0, -.03, -.023, .0165, .021), (0, -.062, -.03, .0195, .0245), (0, -.098, -.038, .017, .0215)]
    loft(b, G, M("33508f", .5, 0, vary=.1, scale=16, edge="8fabea"), n=12, p=2.1, step=3)
    for i in range(3):
        y = -.046 - .014 * i
        q = pick([(-a[1], a[2], a[3], a[4]) for a in G], -y)
        b.tube([(q[1] * 1.0 * cos(a), y, q[0] + q[2] * 1.0 * sin(a)) for a in [2 * PI * j / 14 for j in range(14)]], .0018, AUR, n=3, closed=True)
    with aim(b, (0, -.096, -.0375), (0, -.15, -.05)):
        b.lathe(0, 0, 0, [(.018, -.003), (.0225, .002), (.018, .009), (.021, .015), (.019, .024), (.011, .031), (0, .034)], AUR, n=14)
    trigger(b, z=.026, y=-.008, mat=AUR, guard=AUR, z1=.066, low=-.058)
    # front hand: a street lamp hung upside down from the barrel
    lx = .345
    b.lathe(0, 0, lx, [(.012, .03), (.02, .02), (.0135, .01), (.0115, .003), (.0135, -.01), (.0155, -.045), (.0135, -.078), (.0115, -.09), (.0165, -.0975), (.009, -.105), (0, -.105)][::-1], MIDN, n=14)
    for y, r in ((.019, .0205), (.0035, .0125), (-.0975, .017)):
        b.torus(0, y, lx, r, .0024, AUR, n=12, k=3)
    l = g.part("lamp", (0, -.105, lx), dict(kind="lag", axis="x", angle=.3))
    l.lathe(0, 0, 0, [(0, -.066), (.0045, -.063), (.006, -.057), (.0125, -.053), (.0125, -.05), (0, -.05)], AUR, n=8)
    l.lathe(0, 0, 0, [(0, -.05), (.0105, -.05), (.0165, -.02), (0, -.02)], WIN, n=6)
    l.lathe(0, 0, 0, [(0, -.021), (.021, -.021), (.0215, -.017), (.011, -.007), (.006, -.003), (.004, .004), (0, .004)], AUR, n=12)
    for i in range(6):
        a = i * PI / 3
        l.rod((.0108 * sin(a), -.051, .0108 * cos(a)), (.0168 * sin(a), -.02, .0168 * cos(a)), .0014, MIDN, 4)
    # sights: a bead on the muzzle ring, a notch on the rear hoop
    b.rod((0, GC.y + .09, zc + HZ), (0, .19, zc + HZ), .003, AUR, 6)
    b.ball(0, .193, zc + HZ, .0048, SHEEN, sub=1)
    cut(b, AUR, lambda t: t.prism([(-.009, GC.y + .09), (.009, GC.y + .09), (.0065, .199), (-.0065, .199)], .006, AUR, z=zc - HZ, bev=0), lambda t: t.box(0, .19, zc - HZ, .005, .02, .03, AUR, bev=0), bev=.001)

    # ------------------------------------------------ the street
    w = g.part("street", tuple(GC), dict(kind="swing", axis="z", angle=.16, time=.5, also=dict(kind="lag", axis="x", angle=.1)))
    y0 = -.056
    w.lathe(0, 0, 0, [(GR * .975 * cos(e), GR * .975 * sin(e)) for e in (-1.05, -.8, -.62, -.49)] + [(.1, y0 + .001), (.05, y0 + .004), (0, y0 + .005)], GSNOW, n=22)
    w.stack.append(w.stack[-1] @ Matrix.Translation((0, y0 + .003, 0)) @ Matrix.Scale(1.17, 4) @ Matrix.Translation((0, -y0, 0)))

    def house(x, z, a, W, D, H, wall, roof=.55, chim=True):
        with w.at(x, y0 + .001, z, ry=a):
            w.prism([(-W / 2, 0), (W / 2, 0), (W / 2, H), (0, H + W * roof), (-W / 2, H)], D, tint(wall), bev=0)
            for s in (1, -1):
                p, q = Vector((s * (W / 2 + .003), H - .0025, 0)), Vector((0, H + W * roof + .0008, 0))
                nn = Vector((s * W * roof, W / 2, 0)).normalized() * .0045
                solid(w, [tuple(v + Vector((0, 0, e * (D / 2 + .002)))) for e in (1, -1) for v in (p, q, q + nn, p + nn)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], GSNOW, 20)
            for e in (1, -1):
                for i in range(2):
                    for j in range(2 if H > .035 else 1):
                        w.box((i - .5) * W * .5, .009 + j * .0165, e * D / 2, W * .2, .0085, .0012, WIN, bev=0)
                w.box(e * W / 2, H * .45, 0, .0012, .009, D * .3, WIN, bev=0)
            if chim:
                w.box(W * .27, H + W * .12, D * .2, .006, .016, .006, tint("7a3b30"), bev=0)
    house(.034, .032, -PI / 2 + .25, .03, .028, .034, "c8553d")
    house(.043, -.006, -PI / 2, .032, .03, .043, "e0a94e")
    house(.03, -.042, -PI / 2 - .3, .028, .028, .032, "4f8f8a")
    # a clock tower behind them
    with w.at(.006, y0, -.022, ry=PI / 2):
        w.box(0, 0, 0, .02, .072, .02, tint("8b6fb0"), bev=0)
        w.box(0, .069, 0, .0245, .0035, .0245, GSNOW, bev=0)
        w.lathe(0, .072, 0, [(.0145, 0), (.007, .016), (.0, .036)], GSNOW, n=4)
        for a in range(4):
            with w.at(0, .056, 0, ry=a * PI / 2):
                w.cyl(0, 0, .0095, .0066, .0016, WIN, n=10, axis="z")
                w.box(0, -.0005, .0112, .001, .005, .0006, HOLE, bev=0)
    # the night tram on its rails, on the near side
    for q in (-.0075, .0075):
        w.box(-.045 + q, y0 + .001, 0, .0014, .0022, .115, tint("6f7f9a"), bev=0)
    with w.at(-.045, y0 + .004, -.004):
        w.box(0, .002, 0, .021, .0125, .054, tint("d23a2e"), bev=.002)
        w.box(0, .0145, 0, .02, .0115, .052, WIN, bev=0)
        for i in range(5):
            w.box(0, .0145, -.026 + i * .013, .0212, .0115, .0022, tint("f3e6c4"), bev=0)
        w.box(0, .0258, 0, .0225, .004, .057, tint("f3e6c4"), bev=.0012)
        w.box(0, .0295, 0, .013, .004, .036, GSNOW, bev=.0012)
        w.rod((0, .033, -.002), (0, .046, -.017), .0009, tint("6f7f9a"), 4)
        for z in (-.016, .016):
            for s in (1, -1):
                w.cyl(s * .009 - .001, .001, z, .0042, .002, tint("39424f"), n=6, axis="x")
    # firs and a lamp
    for x, z, h in ((-.012, .05, .042), (.004, .062, .03), (-.02, -.058, .036)):
        for k in range(3):
            w.cyl(x, y0 + .003 + h * .24 * k, z, .0135 * (1 - .25 * k) * h / .04, h * .42, tint("3f7f5a") if k < 2 else GSNOW, n=7, r2=.0005)
    w.rod((-.024, y0, .018), (-.024, y0 + .036, .018), .0012, tint("39424f"), 5)
    w.ball(-.024, y0 + .038, .018, .0042, WIN, sub=1)
    w.stack.pop()
    # flakes
    f = g.part("flakes", tuple(GC), dict(kind="spin", axis="y", idle=.05, fire=1.4))
    for i in range(22):
        a, e = i * 2.4, -.4 + 1.6 * ((i * .618) % 1)
        r = GR * (.62 + .3 * ((i * .37) % 1))
        p = Vector((r * cos(e) * cos(a), max(-.03, r * sin(e)), r * cos(e) * sin(a)))
        q = .0021 + .0009 * (i % 3)
        f.faces([(p.x + q, p.y, p.z), (p.x, p.y, p.z + q), (p.x - q, p.y, p.z), (p.x, p.y, p.z - q), (p.x, p.y + q, p.z), (p.x, p.y - q, p.z)], [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0), (1, 5, 0), (2, 5, 1), (3, 5, 2), (0, 5, 3)], FLAKE)
    # winding key of the music box in the foot
    kx = .0805
    b.lathe(kx - .008, -.084, zc, [(.011, 0), (.011, .009), (.007, .012)], AUR, n=12, axis="x")
    k = g.part("key", (kx + .004, -.084, zc), dict(kind="step", axis="x", angle=round(PI / 4, 4), time=.3))
    k.cyl(0, 0, 0, .0042, .022, AUR, n=8, axis="x")
    for s in (1, -1):
        k.torus(.026, s * .011, 0, .0105, .0032, AUR, n=10, k=4, axis="x")
    loose.snow_globe(g.loose("x_bomb"), SKY_L, GSNOW, MIDN, AUR, tint("c8553d"), WIN, tint("3f7f5a"))
