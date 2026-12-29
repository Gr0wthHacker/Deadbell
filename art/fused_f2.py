"""Five wire guns: Tripwire, Turnstile, Cat's Cradle, Double Wire Gun, Puppet Strings"""
from fuse_lib import *

GOLD = M("dba63f", .32, .5, edge="ffe9ae", wear=.35)
STL = M("aeb8bd", .34, .5, edge="f1f6f7")
DARKM = M("3b3f47", .45, .35, edge="8b939b")
WIRE = M("e08a50", .5, .25, edge="ffc7a0", vary=.1, scale=30)


def dowel(m, a, b, prof, mat, n=14):
    """Something turned on a lathe between a and b. prof: [(radius, share of the way)...]"""
    with aim(m, a, b) as L:
        m.lathe(0, 0, 0, [(r, h * L) for r, h in prof], mat, n=n)


def disc(m, p, out, prof, mat, n=20):
    """Round and flat, out: the way it faces. prof: [(radius, how far out)...]"""
    with aim(m, p, Vector(p) + Vector(out)):
        m.lathe(0, 0, 0, prof, mat, n=n)


def wingkey(m, p, out, s, mat, roll=0.0):
    """A winding key: a stem and a bow like two leaves"""
    with aim(m, p, Vector(p) + Vector(out), roll=roll):
        m.lathe(0, 0, 0, [(.0055 * s, 0), (.0048 * s, .022 * s), (0, .024 * s)], mat, n=6)
        for k in (-1, 1):
            m.tube([(k * (.013 + .012 * cos(a)) * s, (.031 + .0125 * sin(a) + .004 * cos(a)) * s, 0) for a in [i * PI / 4.5 for i in range(9)]], .0045 * s, mat, n=4, closed=True)


# ---------------------------------------------------------------- Tripwire
T_MUS = M("e2a422", .38, .08, edge="ffdf8c", vary=.04)
T_RED = M("b93a26", .28, .05, edge="f08a6c", vary=.04)
T_CRE = M("f2e6c8", .42, 0, edge="fffaf0", vary=.03)
T_BLK = M("2d2a30", .35, .1, edge="7d7680")
T_BRS = M("d9a548", .3, .55, edge="ffe7a8")


def t_bomb(m, p, out, r, s=1.0, key=True):
    """A round red bomb that is also an alarm clock: dial on the side that looks out, key on top"""
    p, out = Vector(p), Vector(out).normalized()
    m.lathe(*(p - Y * r), [(0, 0)] + [(r * sin(PI * i / 8), r - r * cos(PI * i / 8)) for i in range(1, 8)] + [(0, 2 * r)], T_RED, n=12)
    q = p + out * (r * .8)
    disc(m, q, out, [(r * .7, 0), (r * .66, r * .22), (r * .54, r * .19)], T_BRS, n=12)
    disc(m, q, out, [(r * .56, r * .16), (0, r * .19)], T_CRE, n=12)
    with aim(m, q + out * r * .19, q + out * r * .5):
        up = m.stack[-1].to_3x3().inverted() @ Y
        a0 = math.atan2(up.x, up.z)
        for a, L in ((0, .4), (1.9, .28)):
            m.rod((0, 0, 0), (L * r * sin(a0 + a), 0, L * r * cos(a0 + a)), r * .05, T_BLK, 4)
    if key:
        disc(m, p + Y * r * .93, Y, [(r * .36, 0), (r * .2, r * .2)], T_BRS, n=9)
        wingkey(m, p + Y * r * 1.05, Y, r / .043 * s, T_BRS, roll=math.atan2(out.x, out.z))


@fused("thumper+wiregun", muzzle=[0, .062, .5], L=dict(p=[0, .0, .335]), mag=[.17, .12, .05], off=[.2, .02, -.04], act=[.15, .09, .11], turn=.05,
       junk=[[.052, .055, .27], [-.052, .055, .27], [0, .03, -.125]], flash=dict(kind="ring", col="#ffd884", size=.42), line="#ffb060",
       fx=[dict(kind="smoke", at=[0, .062, .5], when="fire", col="#e8dcc0", n=4), dict(kind="spark", at=[0, .27, -.13], when="fire", col="#ffdf90", n=3)])
def tripwire(g):
    m = g.body
    zc = .055
    # one casting: a cradle under the drum, the collar the barrel slides in, and the neck of the grip
    def bed(t):
        loft(t, [(0, .042, -.135, .022, .018), (0, .02, -.09, .036, .022), (0, .008, 0, .038, .024), (0, .008, .12, .036, .022), (0, .03, .2, .044, .036), (0, .058, .245, .056, .054), (0, .062, .275, .056, .056)], T_MUS, n=16)
        t.cyl(0, .01, zc, .075, .024, T_MUS, n=24)
        t.tube(curve([(0, .035, -.12), (0, .07, -.15), (0, .13, -.148)], 5), .015, T_MUS, n=10, r2=.011)
        loft(t, [(0, .01, -.002, .022, .034), (0, -.02, -.004, .018, .022)], T_MUS, n=12)
        t.torus(0, .062, .265, .053, .009, T_MUS, n=24, k=8, axis="z")
    cast(m, T_MUS, bed, voxel=.004, tris=1000)
    # the handle of a hand bell, upside down
    dowel(m, (0, -.012, -.003), (0, -.128, -.026), [(.017, 0), (.021, .03), (.021, .09), (.0165, .12), (.0165, .2), (.0195, .42), (.0205, .6), (.017, .78), (.0145, .84), (.02, .9), (.0205, .95), (.012, 1), (0, 1.01)], T_BLK, n=16)
    dowel(m, (0, -.01, -.0025), (0, -.03, -.0065), [(.0175, 0), (.0235, .1), (.0235, .6), (.0205, 1)], T_BRS, n=16)
    trigger(m, z=.04, y=-.008, mat=T_RED, guard=T_BRS, z1=.105, low=-.06)
    # barrel: a short mortar that slides back into its collar
    b = g.part("barrel", (0, .062, .27), dict(kind="slide", by=[0, 0, -.045], back=.35))
    b.lathe(0, 0, -.01, [(.044, 0), (.044, .075), (.047, .08), (.047, .155), (.056, .19), (.068, .222), (.069, .232), (.062, .235), (.046, .2), (.04, .15), (.04, .03), (0, .03)], T_CRE, n=22, axis="z")
    b.lathe(0, 0, 0, [(.064, .2145), (.0715, .217), (.074, .223), (.0715, .2295), (.066, .231), (.0605, .228), (.0595, .2235)], T_RED, n=22, axis="z")
    b.lathe(0, 0, .1, [(.047, 0), (.0515, .003), (.0515, .017), (.047, .02)], T_RED, n=24, axis="z")
    b.lathe(0, 0, .04, [(.044, 0), (.048, .003), (.048, .009), (.044, .012)], T_BRS, n=24, axis="z")
    b.lathe(0, 0, .055, [(0, 0), (.0395, 0)], HOLE, n=14, axis="z")
    # hand rest under the barrel: a strip of cream ribs
    for s in (-1, 1):
        m.tube(curve([(s * .046, .035, .275), (s * .05, .014, .3), (s * .046, .002, .34), (s * .03, .002, .385), (s * .0, .004, .4)], 4), .0055, T_BRS, n=6)
    loft(m, [(0, -.003, .285, .028, .008), (0, -.004, .33, .034, .012), (0, 0, .39, .024, .008)], T_RED.but(rough=.9, metal=0), n=12, p=2)
    # the drum: wire below, bombs on its upper flange. A turn of a sixth brings the next one over the barrel
    w = g.part("drum", (0, .034, zc), dict(kind="step", axis="y", angle=PI / 3, time=.3))
    w.lathe(0, 0, 0, [(.0, 0), (.108, 0), (.113, .003), (.113, .007), (.108, .01), (.08, .01)], T_RED.but(rough=.85), n=28)
    rows = []
    for j in range(6):
        rows += [(.09, .0108 + j * .0062), (.0945, .0139 + j * .0062)]
    w.lathe(0, 0, 0, rows + [(.09, .048)], WIRE, n=22, soft=34)
    # flange with a scalloped rim, a cup for every bomb
    def rim(a):
        return .122 + .017 * abs(cos(3 * a)) ** .8
    pts = [(rim(2 * PI * i / 48) * sin(2 * PI * i / 48), rim(2 * PI * i / 48) * cos(2 * PI * i / 48)) for i in range(48)]
    w.prism(pts[::-1], .01, T_MUS.but(rough=.88, metal=0, color="e6a01c"), y=.047, axis="y", bev=.0025)
    for i in range(6):
        a = i * PI / 3
        o = Vector((sin(a), 0, cos(a)))
        w.lathe(*(o * .089 + Y * .056), [(.034, 0), (.0355, .004), (.029, .012)], T_BRS, n=12)
        t_bomb(w, o * .089 + Y * .1025, o, .041)
    # hub: a bell push in the middle
    w.lathe(0, .056, 0, [(.033, 0), (.033, .008), (.022, .014), (.018, .04), (.024, .046), (.024, .052), (.014, .06), (0, .062)], T_BRS, n=16)
    # the trip wire: from a sprung shop bell at the back to a post over the mouth, with pennants
    m.rod((0, .062, .275), (0, .13, .285), .006, T_MUS, 8, r2=.005)
    top = Vector((0, .232, .305))
    dowel(m, (0, .11, .28), top, [(.0085, 0), (.0085, .08), (.0045, .12), (.004, .9), (.008, .93), (.009, .97), (.006, 1.03), (0, 1.05)], T_BRS, n=8)
    m.tube(curve([(0, .125, -.148), (0, .17, -.152), (0, .222, -.135), (0, .245, -.1), (0, .232, -.072), (0, .214, -.082), (0, .216, -.1)], 5), .0062, T_BRS, n=7, r2=.004)
    a, c = Vector((0, .243, -.1)), top + Vector((0, .002, 0))
    f = g.part("wire", tuple(a), dict(kind="swing", axis="y", angle=.05, time=.35))
    d = c - a
    f.tube([d * t - Y * .02 * 4 * t * (1 - t) for t in [i / 8 for i in range(9)]], .0026, STL, n=4)
    for i in range(5):
        t = .2 + i * .15
        p = d * t - Y * (.02 * 4 * t * (1 - t) - .001)
        u = d.normalized()
        for s in (0,):
            vs = [p - u * .024, p + u * .024, p - Y * .052]
            solid(f, [tuple(v + X * k) for k in (-.0011, .0011) for v in vs], [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], T_RED if i % 2 else T_CRE)
    q = g.part("bell", (0, .166, -.158), dict(kind="lag", axis="x", angle=.6, also=dict(kind="swing", axis="x", angle=.8, time=.5)))
    ring(q, (0, -.004, 0), (1, 0, 0), .006, .002, T_BRS, n=8, k=4)
    q.lathe(0, -.058, 0, [(0, .008), (.026, .004), (.032, 0), (.032, .004), (.024, .014), (.02, .034), (.012, .046), (.005, .049), (.004, .054)], T_BRS, n=16)
    q.ball(0, -.06, 0, .0075, T_RED, sub=1)
    # screws, and a plate with a bell on it
    for s in (-1, 1):
        screw(m, (s * .037, .012, -.05), (s, -.1, 0), .006, T_BRS); screw(m, (s * .0365, .01, .15), (s, -.1, 0), .006, T_BRS)
    x = g.loose("x_peg")
    x.lathe(0, 0, 0, [(.004, 0), (.02, .05), (.022, .27), (.05, .285), (.05, .3), (.03, .31)], T_MUS, n=8)
    t_bomb(x, (0, .385, 0), (0, 0, 1), .085, key=False)
    x.lathe(0, .46, 0, [(.034, 0), (.034, .012), (.014, .02), (.014, .034)], T_BRS, n=8)
    x.torus(0, .52, 0, .034, .009, T_BRS, n=12, k=5, axis="x")
    x.torus(0, .385, 0, .088, .008, WIRE, n=16, k=4)


# ---------------------------------------------------------------- Turnstile
S_BUR = M("8a1f3d", .34, .08, edge="e07a94", vary=.04)
S_BUD = M("5b1429", .5, .05, edge="b0566e")
S_STL = M("ccd6db", .3, .4, edge="ffffff", vary=.03)
S_IRN = M("565d66", .42, .45, edge="aab4bb")
S_BRS = M("d8a64a", .32, .55, edge="ffe8ae")
S_ENA = M("f5edd8", .35, 0, edge="ffffff", vary=.02)
S_LEA = M("c99a62", .75, 0, edge="ecc794", vary=.12, scale=14)


@fused("tramdoor+wiregun", muzzle=[0, .165, .335], L=dict(p=[0, -.012, .15]), mag=[.1, .12, -.06], off=[.2, -.02, -.06], act=[.075, .24, .04], turn=.02,
       junk=[[.045, .06, .12], [-.045, .06, .12], [0, .225, .11]], flash=dict(kind="spit", col="#fff0c0", size=.36), line="#ffd890",
       fx=[dict(kind="spark", at=[0, .165, .33], when="fire", col="#fff2c8", n=5), dict(kind="glow", at=[0, .245, .02], when="fire", col="#ffd070", n=2)])
def turnstile(g):
    m = g.body
    cy, cz = .118, -.045
    # the gatepost: a cast iron cabinet with an arched top that runs forward into the neck of the hub
    side = [(-.06, .012), (.12, .012), (.158, .03), (.172, .06), (.195, .092), (.2, .15), (.178, .178), (.135, .178), (.112, .19), (.09, .218), (.045, .238), (-.01, .23), (-.05, .2)]
    def post(t):
        t.prism(line(side + [side[0]], 4)[:-1], .076, S_BUR, axis="x", bev=.01)
        loft(t, [(0, .13, .15, .036, .046), (0, .14, .19, .042, .046), (0, .147, .218, .05, .052)], S_BUR, n=20, p=2)
        loft(t, [(0, .02, -.0, .024, .035), (0, -.012, -.001, .019, .026)], S_BUR, n=14)
        t.box(0, 0, .035, .082, .026, .2, S_BUR, bev=.008)
    cast(m, S_BUR, post, voxel=.004, tris=1250, smooth=4)
    # a steel tread below, with ribs across, where the left hand carries it
    m.box(0, -.008, .052, .084, .011, .226, S_BRS.but(rough=.6, metal=.3), bev=.003)
    for i in range(5):
        m.box(0, -.0145, .097 + i * .0148, .074, .0075, .007, S_BUD, bev=.002)
    # cream line inside the edge, screws
    ln = [(z, y) for z, y in line([(.058, .055), (.13, .052), (.156, .085), (.158, .135), (.13, .152), (.098, .165), (.07, .198), (.044, .206), (.052, .17), (.064, .118), (.058, .055)], 3)]
    for s in (-1, 1):
        m.tube([(s * .0378, y, z) for z, y in ln[:-1]], .0021, S_ENA, n=3, closed=True)
        screw(m, (s * .038, .03, .125), (s, 0, 0), .0055, S_BRS); screw(m, (s * .038, .222, .03), (s, 0, 0), .0055, S_BRS)
        # hatch with louvres
        for i in range(4):
            m.box(s * .038, .082 + i * .016, .115, .006, .006, .056 - i * .002, S_BUD, bev=.002, rz=s * .5)
    # drum: the wire winds between two big steel rims, half of it outside the cabinet
    w = g.part("drum", (0, cy, cz), dict(kind="spin", axis="x", idle=.05, fire=1.6))
    rows = []
    for j in range(6):
        rows += [(.066, -.034 + j * .0113), (.071, -.0283 + j * .0113)]
    w.lathe(0, 0, 0, [(0, -.0375), (.066, -.0372)] + rows + [(.066, .034), (0, .0375)], WIRE, n=20, axis="x", soft=34)
    for s in (-1, 1):
        hoop(w, (0, 0), [(s * .0385, .056), (s * .0385, .088), (s * .043, .0915), (s * .049, .087), (s * .046, .08), (s * .046, .058)], 0, 360, 24, S_STL)
        for i in range(9):
            a = i * PI / 4.5
            boss(w, s * .0455, .0685 * sin(a), .0685 * cos(a), [(.0068, .0008), (0, .0014)], S_BUD, s=s, n=6)
    for s in (-1, 1):
        # the fare: a round enamel plate that stands still on the drum's pin
        boss(m, s * .037, cy, cz, [(.058, 0), (.0585, .013), (.054, .0165), (.05, .0135)], S_BRS, s=s, n=24)
        boss(m, s * .037, cy, cz, [(.0515, .0136), (0, .0165)], S_ENA, s=s, n=24)
        x = s * .0528
        one = [(-.0155, -.029), (.0155, -.029), (.0155, -.0215), (.0062, -.0205), (.0062, .031), (-.001, .031), (-.0145, .0215), (-.0145, .013), (-.0055, .0165), (-.0055, -.0205), (-.0155, -.0215)]
        m.prism([(cz - s * a, cy + b) for a, b in one], .0035, S_BUR, x=x, axis="x", bev=.0006)
        ring(m, (s * .0512, cy, cz), (1, 0, 0), .0435, .0014, S_BUR, n=20, k=3)
    # coin slot on the top: a brass brow, and the coin that is swallowed with every shot
    m.lathe(0, .222, .04, [(.036, 0), (.037, .012), (.033, .02), (.02, .025), (.0175, .026)], S_BRS, n=20)
    m.box(0, .246, .04, .0085, .0035, .032, HOLE, bev=0)
    c = g.part("coin", (0, .262, .04), dict(kind="slide", by=[0, -.034, 0], back=.55))
    c.lathe(-.0022, 0, 0, [(0, .0004), (.0185, 0), (.0205, .0008), (.0205, .0036), (.0185, .0044), (0, .004)], S_BRS, n=18, axis="x")
    # a counter for the one who holds it: three cream figures in a black window, and the cup for change
    m.box(0, .2, -.053, .05, .024, .016, S_BRS, bev=.004, rx=-.55)
    m.box(0, .204, -.0605, .042, .0165, .004, S_BUD, bev=0, rx=-.55)
    for i in (-1, 0, 1):
        m.box(i * .0132, .2055, -.0622, .0108, .0135, .0035, S_ENA, bev=.001, rx=-.55); m.box(i * .0132, .2085, -.0652, .0024 if i else .005, .008, .001, HOLE, bev=0, rx=-.55)
    # neck collar and the three arms on their slanted hub, a third of a turn for each who pays
    tilt = .22
    ax = Vector((0, sin(tilt), cos(tilt)))
    h0 = Vector((0, .148, .222))
    with aim(m, h0 - ax * .012, h0):
        m.lathe(0, 0, 0, [(.05, 0), (.058, .004), (.058, .012), (.052, .016), (.03, .017)], S_BRS, n=28)
        for i in range(8):
            a = i * PI / 4
            m.cyl(.0545 * cos(a), .0125, .0545 * sin(a), .0036, .005, S_IRN, n=6)
    p = g.part("arms", tuple(h0 + ax * .004), dict(kind="step", axis=[0, round(sin(tilt), 4), round(cos(tilt), 4)], angle=2 * PI / 3, time=.34))
    with aim(p, (0, 0, 0), ax):
        p.lathe(0, 0, 0, [(.0, 0), (.05, .002), (.053, .008), (.053, .02), (.05, .026), (.043, .038), (.034, .056), (.027, .066), (.0265, .08), (.03, .086), (.0305, .094), (.026, .1), (.016, .1), (.0145, .07)], S_BUR, n=20)
        p.lathe(0, 0, 0, [(.0535, .009), (.056, .011), (.056, .017), (.0535, .019)], S_BRS, n=24)
        p.lathe(0, 0, 0, [(.0268, .068), (.0295, .07), (.0295, .076), (.0268, .078)], S_BRS, n=18)
        p.cyl(0, .072, 0, .015, .002, HOLE, n=10)
    q = Y.rotation_difference(ax)
    for i in range(3):
        a = PI + i * 2 * PI / 3
        r = q @ Vector((sin(a), 0, cos(a)))
        d = (ax * cos(.9) + r * sin(.9)).normalized()
        o = ax * .022 + r * .03
        dowel(p, o, o + d * .262, [(.0215, 0), (.0215, .085), (.0155, .11), (.0145, .895), (.0185, .905), (.0205, .935), (.0185, .97), (.011, .993), (0, 1)], S_STL, n=14)
        dowel(p, o + d * .02, o + d * .034, [(.0222, 0), (.0242, .2), (.0242, .8), (.0222, 1)], S_BRS, n=12)
        dowel(p, o + d * .208, o + d * .232, [(.0142, 0), (.0172, .15), (.0172, .85), (.0142, 1)], S_BUR, n=12)
    # a conductor's punch for a grip: a wrapped shank behind, a sprung steel lever ahead that is squeezed
    loft(m, [(0, -.002, -.004, .017, .025), (0, -.03, -.008, .0165, .0225), (0, -.065, -.014, .018, .024), (0, -.1, -.022, .0165, .0225), (0, -.115, -.026, .017, .024)], S_LEA, n=14)
    for y in (-.022, -.108):
        with aim(m, (0, y, -.0065 + (y + .022) * .2), (0, y - .1, -.0265 + (y + .022) * .2)):
            m.lathe(0, 0, 0, [(.02, 0), (.0225, .002), (.0225, .008), (.02, .01)], S_STL, n=16)
    ring(m, (0, -.134, -.029), (1, 0, 0), .0125, .004, S_STL, n=12, k=5)
    m.box(0, -.027, .05, .03, .021, .024, S_IRN, bev=.004)
    t = g.part("lever", (0, -.004, .05), dict(kind="swing", axis="x", angle=.2, time=.25))
    side_loft(t, line([(0, -.004), (.004, -.02), (-.002, -.045), (-.008, -.075), (-.004, -.1), (.008, -.112)], 4), oval(.0085, .0042, 10, 3), S_STL)
    for s in (-1, 1):
        boss(m, s * .013, -.0165, .05, [(.0075, 0), (.0075, .004), (0, .0055)], S_BRS, s=s, n=12)
    x = g.loose("x_peg")
    x.lathe(0, 0, 0, [(.075, 0), (.078, .02), (.055, .04), (.034, .05), (.034, .4), (.05, .41), (.05, .43)], S_BUR, n=12)
    x.lathe(0, 0, 0, [(.05, .43), (.058, .44), (.056, .47), (.04, .5), (0, .515)], S_BRS, n=12)
    for y in (.16, .3):
        x.lathe(0, y, 0, [(.034, 0), (.04, .005), (.04, .035), (.034, .04)], S_ENA, n=12)
    x.torus(0, .385, 0, .042, .01, WIRE, n=12, k=5)


# ---------------------------------------------------------------- Cat's Cradle
C_MAP = M("e9c48c", .45, 0, edge="fff0cc", vary=.12, scale=11, streak=.15)
C_MAD = M("c08f54", .5, 0, edge="f0cf9c", vary=.1)
C_NAV = M("26408a", .28, .1, edge="8fa8e8", vary=.04)
C_NAD = M("182a5e", .4, .1, edge="6f86c4")
C_RED = M("d02a34", .85, 0, vary=.1, scale=30, wear=0)
C_BRS = M("dcae58", .32, .5, edge="ffecb8")


def yarn(m, r, mat, core, n=5, seg=13):
    """A ball of wool: strands wound over it in a few directions"""
    m.ball(0, 0, 0, r * .955, core, sub=2)
    for ax, u in (((1, .15, .1), 0), ((.1, .9, .5), 1), ((-.2, -.45, .95), 2)):
        ax = Vector(ax).normalized()
        e = ax.orthogonal().normalized()
        f = ax.cross(e)
        for i in range(n):
            h = (i - (n - 1) / 2) * r * .185
            R = math.sqrt(r * r - h * h) * (1 + .012 * u)
            m.tube([ax * h + e * R * cos(2 * PI * j / seg) + f * R * sin(2 * PI * j / seg) for j in range(seg)], r * .088, mat, n=4, closed=True)


def cc_hand(p, base, s, strings):
    """A hand of maple with its palm to the middle. base: the wrist, from the pivot. The strings are looped over its fingers"""
    base = Vector(base)
    lean = .12
    U, V, W = Vector((0, -sin(lean), cos(lean))), Vector((s * .1, cos(lean), sin(lean))).normalized(), Vector((-s, .0, 0))
    q = lambda u, v, w=0: base + U * u + V * v + W * w
    def palm(t):
        with_st = [(0, -.012, 0, .0165, .014), (0, .008, 0, .016, .013), (.001, .032, .001, .03, .0145), (.002, .06, .001, .037, .0145), (.003, .083, .003, .037, .0125), (.004, .092, .004, .034, .009)]
        P = [q(a, b, c) for a, b, c, _, _ in with_st]
        N = len(P)
        for i in range(N - 1):
            for k in range(4):
                f = k / 4
                a, b = with_st[i], with_st[i + 1]
                c = P[i].lerp(P[i + 1], f)
                hw, ht = a[3] + (b[3] - a[3]) * f, a[4] + (b[4] - a[4]) * f
                for o in (-1, -.5, 0, .5, 1):
                    t.ball(*(c + U * o * (hw - ht)), ht, C_MAP, sub=1)
        t.tube([q(-.018, .024, .002), q(-.034, .042, .006), q(-.046, .056, .01)], .0145, C_MAP, n=8, r2=.011)
    cast(p, C_MAP, palm, voxel=.004, tris=340, smooth=5)
    tips = []
    for i, (u, a, L) in enumerate(((-.0275, -.24, .082), (-.009, -.06, .096), (.0105, .1, .092), (.029, .29, .074))):
        r = .0118
        d = U * sin(a) + V * cos(a)
        a0 = q(u, .088, .003)
        a1 = a0 + d * L * .42 + W * .003
        a2 = a1 + d * L * .32 + W * .009
        a3 = a2 + d * L * .3 + W * .017
        for b, c, r0, r1 in ((a0, a1, r, r * .93), (a1, a2, r * .93, r * .86), (a2, a3, r * .86, r * .7)):
            dowel(p, b, c, [(r0 * .8, 0), (r0, .16), (r1, .84), (r1 * .82, 1)] if c is not a3 else [(r0 * .8, 0), (r0, .16), (r1 * 1.12, .72), (r1 * .8, .95), (0, 1.05)], C_MAP, n=8)
        tips.append(a2 + (a3 - a2) * .15)
    t0, t1, t2 = q(-.047, .058, .011), q(-.063, .082, .018), q(-.069, .103, .029)
    for b, c, r0, r1 in ((t0, t1, .013, .0115), (t1, t2, .0115, .0098)):
        dowel(p, b, c, [(r0 * .8, 0), (r0, .16), (r1, .84), (r1 * .82, 1)] if c is not t2 else [(r0 * .8, 0), (r0, .16), (r1 * 1.1, .72), (r1 * .8, .95), (0, 1.05)], C_MAP, n=8)
    # half of the figure: every finger holds two loops that meet the other hand's in the middle
    zz = (-.075, -.03, .02, .075)
    for i, T in enumerate(tips):
        for j in strings[i]:
            p.rod(T, (0, 0, zz[j]), .0034, C_RED, 4)
        ring(p, T, d, .0112, .004, C_RED, n=8, k=4)
    # its cuff and the shoe that rides on the bow below
    dowel(p, q(0, -.03), q(0, .004), [(.013, 0), (.021, .1), (.021, .42), (.0185, .52), (.0205, .8), (.017, 1)], C_NAV, n=12)
    return q(0, -.03)


@fused("whip+wiregun", muzzle=[0, .1, .47], L=dict(p=[0, .004, .16]), mag=[.115, .13, -.03], off=[.18, .02, -.06], act=[.12, .13, -.03], turn=.03,
       junk=[[.04, .06, .1], [-.04, .06, .1], [0, .03, -.13]], flash=dict(kind="ring", col="#ff9a9a", size=.4), line="#ff5a5a",
       fx=[dict(kind="spark", at=[0, .1, .46], when="fire", col="#ffc0b0", n=4), dict(kind="glow", at=[0, .25, .29], when="fire", col="#ff7a70", n=2)])
def cats_cradle(g):
    m = g.body
    yc, zh, R = .262, .285, .186
    # one navy casting: the wool bowl's foot, the arm that runs forward and the saddle under the barrel
    def arm(t):
        loft(t, [(0, .035, -.07, .03, .02), (0, .024, -.02, .036, .024), (0, .022, .05, .032, .024), (0, .028, .13, .025, .023), (0, .042, .2, .021, .023), (0, .062, .27, .024, .022), (0, .074, .31, .018, .016)], C_NAV, n=16, p=2.2)
        t.lathe(0, .02, -.03, [(.03, 0), (.062, .008), (.066, .02), (.05, .03)], C_NAV, n=24)
        loft(t, [(0, .015, -.0, .022, .034), (0, -.018, -.002, .018, .025)], C_NAV, n=12)
        t.tube([(0, .05, .1), (0, .1, .085)], .014, C_NAV, n=12)
        t.tube([(0, .05, .255), (0, .095, .26)], .012, C_NAV, n=12)
    cast(m, C_NAV, arm, voxel=.004, tris=850)
    # the bowl: turned maple outside in, glazed, with the curled notch the thread leaves by
    m.lathe(0, .034, -.03, [(.05, 0), (.072, .006), (.092, .024), (.1015, .05), (.1025, .074), (.0985, .078), (.0945, .074), (.092, .05), (.075, .02), (0, .014)], C_NAV, n=24)
    m.lathe(0, .034, -.03, [(.1027, .06), (.1065, .064), (.1068, .076), (.1025, .083), (.096, .082), (.094, .074)], C_MAP, n=24)
    for k, (y0, rr) in enumerate(((.047, .1012),)):
        m.torus(0, .034 + y0, -.03, rr, .0026, C_MAP, n=24, k=3)
    # knitting needles hold the ball: one through it as an axle
    b = g.part("wool", (0, .137, -.03), dict(kind="spin", axis="x", idle=.04, fire=2.2))
    yarn(b, .079, C_RED, C_RED.but(color="9c1c28"))
    for s in (-1, 1):
        m.tube([(s * .102, .108, -.03), (s * .108, .124, -.03), (s * .108, .137, -.03)], .006, C_BRS, n=6)
        m.rod((s * .07, .137, -.03), (s * .118, .137, -.03), .0042, C_MAP, 8)
        m.lathe(s * .116, .137, -.03, [(0, -.004 + 0), (.0095, 0), (.0095, .008), (0, .012)] , C_NAV, n=10, axis='x')
    # barrel: a slim maple flute with navy rings, its mouth an eye of brass that the thread runs through
    m.lathe(0, .1, .07, [(0, 0), (.015, .002), (.0175, .012), (.017, .03), (.0145, .036), (.0145, .2), (.0122, .33), (.0125, .36), (.0175, .368), (.0135, .38), (.019, .398), (.0125, .404)], C_MAP, n=14, axis="z")
    for z, r in ((.107, .0165), (.255, .0165)):
        m.lathe(0, .1, z, [(.012, 0), (r, .002), (r, .008), (.012, .01)], C_NAV, n=14, axis="z")
    m.torus(0, .1, .472, .0165, .0042, C_BRS, n=16, k=6, axis="z")
    m.cyl(0, .1, .462, .011, .004, HOLE, n=10, axis="z")
    # thread from the ball over a brass eye into the barrel
    m.tube(curve([(0, .19, .02), (0, .172, .046), (0, .14, .07), (0, .118, .085)], 4), .0032, C_RED, n=5)
    ring(m, (0, .137, .072), (0, -.6, .6), .0075, .0026, C_BRS, n=10, k=5); m.rod((0, .114, .082), (0, .13, .075), .003, C_BRS, 6)
    # the bow both hands ride on: a sixth of a ring round the middle of the figure, engraved in degrees
    for w, h, y, mt in ((.026, .009, 0, C_NAD), (.0135, .0025, .0052, C_BRS)):
        strap(m, [(-(R - y) * sin(a), yc - (R - y) * cos(a), zh) for a in [math.radians(-66 + 132 * i / 12) for i in range(13)]], w, h, mt, side=Z, k=8, sq=.5)
    for i in range(-2, 3):
        a = math.radians(i * 9)
        with m.at(-(R - .0068) * sin(a), yc - (R - .0068) * cos(a), zh, rz=-a):
            m.box(0, -.0006, 0, .0016, .0012, .009 if i % 2 else .012, C_NAD, bev=0)
    for s in (-1, 1):
        a = math.radians(66)
        m.lathe(s * R * sin(a), yc - R * cos(a) - .009, zh, [(0, 0), (.0085, .003), (.0085, .013), (0, .018)], C_BRS, n=9)
    links = [(0, 1), (0, 2), (1, 3), (2, 3)]
    for s in (-1, 1):
        h = g.part("left" if s > 0 else "right", (0, yc, zh), dict(kind="swing", axis="z", angle=-s * .26, time=.4))
        a = math.radians(46)
        w = Vector((s * R * sin(a), -R * cos(a), 0))
        k = cc_hand(h, w * .93 + Vector((0, .03, 0)), s, links)
        h.rod(w * 1.03, k, .0145, C_BRS, 12, r2=.012)
        with h.at(*w, rz=s * a):
            h.box(0, -.0085, 0, .034, .017, .036, C_BRS, bev=.004)
    # grip: a darning handle of maple with a navy band, and wool wound where the fingers go
    dowel(m, (0, -.012, -.002), (0, -.128, -.027), [(.0165, 0), (.0215, .04), (.0215, .1), (.017, .14), (.0185, .4), (.0195, .62), (.0165, .8), (.0215, .9), (.0225, .95), (.016, 1), (0, 1.01)], C_MAP, n=14)
    with aim(m, (0, -.012, -.002), (0, -.128, -.027)):
        m.lathe(0, 0, 0, [(.0165, .03)] + [(.019 + .0028 * (j % 2), .031 + .0064 * j) for j in range(9)] + [(.017, .09)], C_RED, n=12, soft=30)
    trigger(m, z=.045, y=-.004, mat=C_BRS, guard=C_NAD, z1=.11, low=-.058)
    x = g.loose("x_peg")
    dowel(x, (0, 0, 0), (0, .33, 0), [(.02, 0), (.032, .15), (.034, .8), (.026, 1)], C_MAP, n=8)
    dowel(x, (0, .335, 0), (0, .44, .012), [(.024, 0), (.032, .15), (.029, .85), (.02, 1)], C_MAP, n=8)
    dowel(x, (0, .445, .012), (0, .52, .04), [(.021, 0), (.028, .2), (.022, .75), (0, 1)], C_MAP, n=8)
    x.ball(0, .333, 0, .026, C_MAD, sub=1); x.ball(0, .443, .012, .023, C_MAD, sub=1)
    for y in (.37, .392):
        x.torus(0, y, .005, .033, .012, C_RED, n=10, k=5)
    x.lathe(0, .05, 0, [(.026, 0), (.045, .005), (.045, .05), (.03, .06)], C_NAV, n=10)
    # what flies out: a rope of wool in loops, each through the next, and a small maple hand at its end
    k = g.loose("x_link")
    k.tube([((.03 + .006 * cos(2 * a)) * cos(a), .009 * sin(2 * a), .02 + .068 * sin(a)) for a in [2 * PI * i / 12 for i in range(12)]], .0135, C_RED, n=5, closed=True)
    k.lathe(0, 0, -.026, [(.017, 0), (.023, .004), (.023, .018), (.017, .022)], C_MAP, n=8, axis="z")
    h = g.loose("x_hook")
    h.lathe(0, 0, -.06, [(0, 0), (.03, .002), (.036, .01), (.036, .034), (.028, .04), (.03, .06)], C_NAV, n=9, axis="z")
    loft(h, [(0, 0, -.005, .028, .022), (0, 0, .03, .044, .024), (0, 0, .062, .046, .02)], C_MAP, n=8, step=2)
    for i, x0 in enumerate((-.036, -.012, .012, .036)):
        h.tube(curve([(x0, 0, .058), (x0 * 1.25, -.002, .1), (x0 * 1.4, -.022, .134), (x0 * 1.35, -.052, .142)], 2), .0135, C_MAP, n=6, r2=.009)
        h.torus(x0 * 1.25, -.002, .1, .015, .0055, C_RED, n=7, k=3, axis="z")
    h.tube(curve([(.036, -.002, .02), (.068, -.01, .042), (.08, -.034, .066)], 2), .0145, C_MAP, n=6, r2=.01)


# ---------------------------------------------------------------- Double Wire Gun
L_WHI = M("f6f1e6", .22, 0, edge="ffffff", vary=.02)
L_GLD = M("e3b04a", .3, .5, edge="fff0b8", vary=.03)
L_COR = M("f0654e", .38, .05, edge="ffb8a4", vary=.05)
L_COD = M("b8402f", .6, 0, edge="f09a84", vary=.06)
L_VIA = M("bfe88a", .12, 0, glow=.35, vary=0, wear=0)


@fused("wiregun+wiregun", muzzle=[[0, .157, .475], [0, .093, .475]], L=dict(p=[0, -.024, .165]), mag=[.085, .2, .08], off=[.2, .06, -.02], act=[.06, .208, .078], turn=.03,
       junk=[[.036, .125, -.1], [-.036, .125, -.1], [.036, .06, -.05]], flash=dict(kind="spit", col="#ffe6a8", size=.4), line="#ffd070",
       fx=[dict(kind="glow", at=[0, .125, .25], when="fire", col="#ffdc8c", n=3), dict(kind="spark", at=[0, .125, .45], when="fire", col="#fff0c0", n=5)])
def double_wire(g):
    m = g.body
    cy, zb = .125, -.058
    sp = (.083, .078)  # the spools: how far above and below the middle, how far ahead
    # a lyre that lies on its side. White: the round sound box, the shoulders both arms grow from, the neck of the grip
    def shell(t):
        t.lathe(-.034, cy, zb, [(0, 0), (.03, .001), (.062, .008), (.078, .022), (.083, .034), (.078, .046), (.062, .06), (.03, .067), (0, .068)], L_WHI, n=32, axis="x")
        for s in (-1, 1):
            loft(t, [(0, cy + s * .045, -.06, .026, .03), (0, cy + s * .078, -.035, .022, .024), (0, cy + s * .108, -.004, .0175, .0185), (0, cy + s * .131, .03, .0145, .0155)], L_WHI, n=14, p=2)
        loft(t, [(0, .024, -.014, .02, .03), (0, .0, -.004, .019, .027), (0, -.022, -.003, .0168, .0235)], L_WHI, n=14)
        loft(t, [(0, cy, -.12, .016, .02), (0, cy, -.142, .011, .013), (0, cy, -.152, .012, .014)], L_WHI, n=12, p=2)
    cast(m, L_WHI, shell, voxel=.004, tris=960, smooth=4)
    for k in (-1, 1):  # a coral soundboard on each side, gold binding, a rosette
        boss(m, k * .024, cy, zb, [(.062, 0), (.0645, .006), (.062, .0095), (.058, .0085)], L_GLD, s=k, n=24)
        boss(m, k * .024, cy, zb, [(.059, .007), (.045, .0105), (.026, .0125)], L_COR, s=k, n=24)
        boss(m, k * .024, cy, zb, [(.028, .0105), (.0275, .0155), (.0235, .0155), (.021, .0115), (0, .0105)], L_GLD, s=k, n=20)
        for i in range(8):
            a = i * PI / 4
            m.rod((k * .036, cy + .004 * sin(a), zb + .004 * cos(a)), (k * .0375, cy + .0225 * sin(a), zb + .0225 * cos(a)), .002, L_WHI, 4)
        boss(m, k * .034, cy, zb, [(.0075, 0), (.0065, .005), (0, .007)], L_WHI, s=k, n=10)
        for s in (-1, 1):  # what carries each spool
            strap(m, curve([(k * .026, cy + s * .058, -.012), (k * .036, cy + s * .068, .022), (k * .0375, cy + s * .078, .05), (k * .0375, cy + s * sp[0], sp[1])], 2), lambda q: .017 - .004 * q, .0055, L_WHI, side=Z.cross(X), k=6, sq=.6)
            boss(m, k * .0345, cy + s * sp[0], sp[1], [(.014, 0), (.014, .005), (.0095, .0075), (.0075, .012), (0, .014)], L_GLD, s=k, n=14)
    # arms: gilded swan curves, one above and one below, that end in scrolls
    for s in (-1, 1):
        Q = curve([(0, cy + s * .124, .018), (0, cy + s * .145, .062), (0, cy + s * .153, .12), (0, cy + s * .146, .185), (0, cy + s * .122, .255), (0, cy + s * .099, .315), (0, cy + s * .092, .37)], 3)
        c, r0 = (.092 + .034, .374), .034
        Q += [(.0, cy + s * (c[0] - rr * cos(a)), c[1] + rr * sin(a)) for a, rr in [(math.radians(k * 23), r0 * (1 - .74 * (k / 20) ** 1.15)) for k in range(1, 21)]]
        K = len(Q) - 1
        R = keys((0, .0155), (.25, .0145), (.45, .011), (.6, .0092), (1, .005))
        sweep(m, Q, oval(1, 1, 7), L_GLD, scale=lambda t: (R(t) * 1.12, R(t)), soft=75)
        m.lathe(-.0125, cy + s * c[0], c[1], [(0, 0), (.0085, .002), (.0105, .0125), (.0085, .023), (0, .025)], L_COR, n=12, axis="x")
        for q, w in ((1, .009), (13, .012)):
            a, b = Vector(Q[q]), Vector(Q[q + 1])
            dowel(m, a, a + (b - a).normalized() * w, [(R(q / K), 0), (R(q / K) * 1.35, .2), (R(q / K) * 1.35, .8), (R(q / K), 1)], L_COR if q == 1 else L_WHI, n=12)
    # white lacquer sleeve on the lower arm, where the left hand lies
    P = curve([(0, cy - .1535, .11), (0, cy - .1525, .15), (0, cy - .144, .19), (0, cy - .131, .228)], 3)
    sweep(m, P, oval(1, 1, 10), L_WHI, scale=lambda t: tuple([.0165 + .0045 * sin(PI * t) ** .7] * 2))
    # yoke between the arms, turned like the leg of a good chair, eight pegs through it from both sides
    m.lathe(0, cy - .108, .352, [(0, 0), (.0085, .001), (.0115, .006), (.0085, .016), (.011, .045), (.0125, .108), (.011, .171), (.0085, .2), (.0115, .21), (.0085, .215), (0, .216)], L_WHI, n=14)
    ys = [cy + (i - 3.5) * .021 for i in range(8)]
    for i, y in enumerate(ys):
        k = 1 if i % 2 else -1
        if i not in (0, 7):
            boss(m, k * .0095, y, .352, [(.004, 0), (.004, .01), (.008, .015), (.006, .0235), (0, .025)], L_GLD if i in (2, 3, 4, 5) else L_COR, s=k, n=7)
    # strings: four from each spool, tight as wire can be
    for i, y in enumerate(ys):
        s = 1 if y > cy else -1
        j = i - 4 if s > 0 else 3 - i
        a = Vector(((-.018 + .012 * j) * 1., cy + s * (sp[0] - .043 + .0235 * j), sp[1] + math.sqrt(max(0, .043 ** 2 - (-.043 + .0235 * j) ** 2)) - .002))
        m.rod(a, ((.011 if i % 2 else -.011), y, .352), .0023, L_COR if j % 2 else L_GLD, 4)
    # a spirit level on the upper arm, for lines that hang true
    m.box(0, cy + .1605, .11, .017, .009, .056, L_GLD, bev=.003)
    m.cyl(0, cy + .171, .09, .0062, .04, L_VIA, n=9, axis="z")
    # tail: a gold palmette
    for i in range(5):
        a = (i - 2) * .55
        m.tube(curve([(0, cy + .004 * sin(a), -.146), (0, cy + .026 * sin(a), -.15 - .018 * cos(a)), (0, cy + .042 * sin(a * 1.1), -.152 - .031 * cos(a))], 2), .0045, L_GLD, n=5, r2=.0075)
    # sockets for the two pegs
    for s in (-1, 1):
        m.lathe(0, cy + s * .032, .357, [(.012, 0), (.0135, .008), (.0135, .022), (.0115, .027), (.0085, .027), (.007, .01)], L_GLD, n=14, axis="z")
    # spools: coral wire on gold wheels, turning against each other
    for s in (-1, 1):
        w = g.part("spoolL" if s > 0 else "spoolR", (0, cy + s * sp[0], sp[1]), dict(kind="spin", axis="x", idle=.06 * s, fire=1.8 * s))
        rows = []
        for j in range(5):
            rows += [(.0385, -.0225 + j * .009), (.043, -.018 + j * .009)]
        w.lathe(0, 0, 0, rows + [(.0385, .0225)], L_COR, n=18, axis="x", soft=34)
        for k in (-1, 1):
            boss(w, k * .022, 0, 0, [(.0485, 0), (.051, .003), (.0475, .0085), (.042, .007), (.013, .008)], L_GLD, s=k, n=20)
            for i in range(6):
                a = i * PI / 3
                boss(w, k * .029, .03 * sin(a), .03 * cos(a), [(.007, .0006), (0, .0012)], L_WHI, s=k, n=8)
    # the loaded pegs, and the two big tuning pegs that turn as the wire is drawn tight
    for s in (-1, 1):
        p = g.part("pegL" if s > 0 else "pegR", (0, cy + s * .032, .385), dict(kind="slide", by=[0, 0, -.03], back=.4))
        p.lathe(0, 0, -.012, [(0, 0), (.0072, 0), (.0072, .03), (.0105, .034), (.0105, .042), (.0062, .046), (.0068, .07), (0, .1)], L_GLD, n=10, axis="z")
        p.lathe(0, 0, .022, [(.0107, .001), (.0122, .003), (.0122, .005), (.0107, .007)], L_COR, n=10, axis="z")
        k = g.part("keyL" if s > 0 else "keyR", (s * .0095, ys[7 if s > 0 else 0], .352), dict(kind="step", axis="x", angle=PI / 2, time=.3))
        boss(k, 0, 0, 0, [(.0055, 0), (.0048, .016), (.008, .018), (.008, .022)], L_GLD, s=s, n=9)
        k.lathe(s * .034, 0, -.0045, [(0, 0), (.012, .001), (.0145, .0045), (.012, .008), (0, .009)], L_WHI, n=14, axis="z")
    # grip: coral leather between gold ferrules, a scroll for the little finger
    loft(m, [(0, -.018, -.003, .0165, .0225), (0, -.045, -.008, .019, .0255), (0, -.075, -.015, .0175, .0235), (0, -.1, -.021, .0165, .0215)], L_COD, n=12, step=3)
    for i in range(3):
        y = -.036 - i * .026
        with aim(m, (0, y, -.0055 + (y + .03) * .22), (0, y - .1, -.0275 + (y + .03) * .22)):
            m.at(s=(1, 1, 1.33)); m.torus(0, 0, 0, (.0192, .0195, .0184)[i], .0018, L_GLD, n=12, k=3); m.stack.pop()
    side_loft(m, line([(-.02, -.095), (-.023, -.112), (-.02, -.13), (-.004, -.138), (.01, -.13), (.012, -.117), (.004, -.112)], 3), oval(1, 1, 8), L_WHI, size=lambda t: (.0175 - .006 * t, .0225 - .0165 * min(1, t * 1.7)))
    trigger(m, z=.045, y=-.0, mat=L_COR, guard=L_GLD, z1=.108, low=-.056)
    x = g.loose("x_peg")
    x.lathe(0, 0, 0, [(.004, 0), (.022, .06), (.026, .3), (.04, .32), (.04, .345), (.024, .36), (.02, .4)], L_GLD, n=10)
    x.lathe(0, .455, -.016, [(0, 0), (.055, .003), (.064, .016), (.055, .029), (0, .032)], L_WHI, n=14, axis="z")
    x.torus(0, .455, 0, .065, .008, L_GLD, n=14, k=4, axis="z")
    for y in (.2, .222, .244):
        x.torus(0, y, 0, .027, .01, L_COR, n=10, k=4)


# ---------------------------------------------------------------- Puppet Strings
P_RED = M("c4242f", .34, .05, edge="ff9a94", vary=.04)
P_VEL = M("a3121f", .9, 0, edge="e25560", vary=.12, scale=20)
P_GLD = M("e0ac48", .32, .5, edge="ffeeb4", vary=.03)
P_BEE = M("e2b27a", .48, 0, edge="ffe2b4", vary=.14, scale=12, streak=.2)
P_STL = M("c4ced4", .3, .45, edge="ffffff")
P_COR = M("f6efdc", .8, 0, vary=.05)
P_LAM = M("ffd27a", .3, 0, glow=1, vary=0, wear=0)
P_SKN = M("bfe0a4", .6, 0, vary=.05, glow=.25)
P_HAT = M("4a3b52", .6, 0, edge="a08cac", glow=.1)
P_COA = [M(c, .7, 0, glow=.2, vary=.05) for c in ("f0b53c", "4fb3b8", "f2ead6")]
P_SHO = M("f4ead0", .6, 0)


def drape(m, x, z0, z1, y0, y1, tie, s, mat, n=8):
    """A curtain drawn to one side: hangs from z0..z1 at y1, is gathered at the tie and falls to y0. z0 is the edge that stays"""
    W = z1 - z0
    prof = [(1, 1), (.86, .9), (.62, .66), (tie, .43), (tie * 1.35, .22), (tie * 1.5, 0)]
    vs = []
    for w, h in prof:
        for i in range(n):
            u = i / (n - 1)
            vs.append((x + s * (.0035 * sin(u * PI * 5 + .6) * (.6 + .4 * w) + .002), y0 + (y1 - y0) * h, z0 + W * w * u))
    fs = [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i) for r in range(len(prof) - 1) for i in range(n - 1)]
    m.faces(vs, fs, mat, soft=70, double=True)


def dancer(m, z, y, k, arm, coat):
    """One of the troupe, hanging by three strings. y: the hook in its hat. k: which way it kicks"""
    m.lathe(0, y - .021, z, [(0, 0), (.0095, .003), (.0115, .009), (.0095, .016), (0, .0175)], P_SKN, n=8)
    m.lathe(0, y - .0095, z, [(.0145, 0), (.0145, .002), (.0092, .0025), (.0088, .012), (0, .0125)], P_HAT, n=8)
    m.lathe(0, y - .0555, z, [(.0125, 0), (.0135, .006), (.0095, .02), (.0125, .031), (.005, .034), (.004, .037)], coat, n=8)
    for s in (-1, 1):
        sh = Vector((0, y - .0265, z + s * .0115))
        el = sh + Vector((s * .004, -.009 + .006 * arm, s * .012))
        ha = el + Vector((.0, .015 if s * k > 0 else -.013, s * .006))
        m.rod(sh, el, .0042, coat, 5); m.rod(el, ha, .0036, coat, 5, r2=.003)
        m.box(ha.x, ha.y - .003, ha.z, .007, .0065, .0065, P_SKN, bev=0)
        m.rod(ha, (0, y + .035, z + s * .012), .0009, P_COR, 3)
        hp = Vector((0, y - .053, z + s * .006))
        kn = hp + Vector((0, -.013, s * .004 + (.011 * k if s == k else 0)))
        ft = kn + Vector((0, -.016 if s != k else -.012, .009 * k if s == k else 0))
        m.rod(hp, kn, .0045, coat, 5); m.rod(kn, ft, .004, coat, 5)
        m.box(ft.x, ft.y - .004, ft.z + .002 * k, .0085, .0055, .014, P_SHO, bev=0)
    m.rod((0, y, z), (0, y + .035, z), .0009, P_COR, 3)


def barbs(m, z, L, s=1.0):
    """The head of the harpoon: a leaf of steel and two hooks that open backwards, like the hook a puppet hangs from"""
    m.lathe(0, 0, z, [(.0085 * s, 0), (.012 * s, .006 * s), (.0085 * s, .014 * s), (.0085 * s, .03 * s)], P_GLD, n=12, axis="z")
    solid(m, [(0, 0, z + L)] + [(a * s, b * s, z + L * .45) for a, b in ((.0, .021), (.0065, 0), (0, -.021), (-.0065, 0))] + [(a * s, b * s, z + .026 * s) for a, b in ((.0, .0075), (.0065, 0), (0, -.0075), (-.0065, 0))],
          [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)] + [(1 + i, 1 + (i + 1) % 4, 5 + (i + 1) % 4, 5 + i) for i in range(4)] + [(5, 6, 7, 8)], P_STL, soft=15)
    for k in (-1, 1):
        m.tube(curve([(0, k * .006 * s, z + .05 * s), (0, k * .022 * s, z + .046 * s), (0, k * .042 * s, z + .026 * s), (0, k * .044 * s, z + .002 * s), (0, k * .033 * s, z - .006 * s), (0, k * .028 * s, z + .004 * s)], 3), .0055 * s, P_STL, n=6, r2=.003 * s)


@fused("harpoon+wiregun", muzzle=[0, .098, .48], L=dict(p=[0, -.004, .19]), mag=[.1, .1, -.1], off=[.2, .0, -.1], act=[.085, .1, -.1], turn=.04,
       junk=[[.046, .034, .2], [-.046, .034, .2], [0, .13, .2]], flash=dict(kind="spit", col="#ffe2a0", size=.42), line="#ffe9c0",
       fx=[dict(kind="glow", at=[0, .09, .06], when="fire", col="#ffc866", n=4), dict(kind="spark", at=[0, .098, .4], when="fire", col="#fff0c8", n=3)])
def puppet_strings(g):
    m = g.body
    z0, z1, zm = -.05, .17, .06
    # the theatre: a little house of red lacquer, open on both sides, with a curved gable
    gable = line([(z0, .165), (z0 + .03, .172), (z0 + .058, .19), (zm - .026, .207), (zm, .212), (zm + .026, .207), (z1 - .058, .19), (z1 - .03, .172), (z1, .165)], 2)[::-1]
    out = [(z0, .012), (z1, .012)] + gable
    arch = [(z0 + .022, .05), (z1 - .022, .05), (z1 - .022, .128)] + [(zm + .088 * cos(a), .128 + .044 * sin(a)) for a in [PI * i / 10 for i in range(1, 10)]] + [(z0 + .022, .128)]
    cut(m, P_RED, lambda t: t.prism(out, .094, P_RED, axis="x", bev=0), lambda t: t.prism(arch, .3, P_RED, axis="x", bev=0), bev=.003)
    # below it one casting: the bed, the bow that runs ahead to the barrel, the bracket of the winch, the neck of the grip
    def bed(t):
        loft(t, [(0, .034, -.13, .018, .018), (0, .022, -.09, .028, .02), (0, .014, -.03, .042, .018), (0, .008, .06, .046, .017), (0, .012, .15, .044, .02), (0, .03, .2, .037, .03), (0, .066, .235, .03, .04), (0, .092, .262, .026, .03), (0, .098, .29, .0225, .0235)], P_RED, n=16, p=2.6)
        loft(t, [(0, .098, .15, .032, .042), (0, .098, .2, .03, .038), (0, .098, .25, .026, .028)], P_RED, n=14)
        loft(t, [(0, .055, .15, .036, .045), (0, .06, .2, .033, .042), (0, .075, .235, .029, .034)], P_RED, n=14)
        loft(t, [(0, .014, -.004, .022, .034), (0, -.018, -.003, .0175, .025)], P_RED, n=12)
        for s in (-1, 1):
            t.tube(curve([(s * .02, .03, -.1), (s * .044, .055, -.1), (s * .046, .1, -.1)], 4), .0085, P_RED, n=8)
            t.cyl(s * .0465 - .005, .1, -.1, .0165, .01, P_RED, n=12, axis="x")
    cast(m, P_RED, bed, voxel=.004, tris=920)
    for s in (-1, 1):
        # gold round the stage, drapes, a swag above, footlights, a fan in the gable
        E = [(s * .0475, y, z) for z, y in arch]
        m.tube(E, .0042, P_GLD, n=5, closed=True)
        G = [(s * .0475, y + .001, z) for z, y in gable]
        m.tube(G, .0036, P_GLD, n=4)
        x = s * .037
        drape(m, x, z0 + .021, zm - .012, .05, .165, .3, s, P_VEL)
        drape(m, x, z1 - .021, zm + .012, .05, .165, .3, s, P_VEL)
        for q in (-1, 1):
            m.tube([(x + s * .006, .099, zm + q * .089), (x + s * .0075, .097, zm + q * .076), (x + s * .003, .101, zm + q * .064)], .0028, P_GLD, n=5)
        vs, fs, n = [], [], 16
        for i in range(n):
            u = i / (n - 1)
            z = zm + (u - .5) * .17
            top = .128 + .043 * math.sqrt(max(0, 1 - ((z - zm) / .089) ** 2))
            low = top - .008 - .012 * abs(sin(u * PI * 3)) ** .7
            vs += [(s * .041, top, z), (s * (.044 + .002 * sin(u * PI * 12)), (top + low) / 2, z), (s * .042, low, z), (s * .0425, low - .005, z)]
        for i in range(n - 1):
            fs += [(i * 4 + j, i * 4 + 4 + j, i * 4 + 5 + j, i * 4 + 1 + j) for j in range(2)]
        m.faces(vs, fs, P_VEL.but(color="d3232f"), soft=70, double=True)
        m.faces(vs, [(i * 4 + 2, i * 4 + 6, i * 4 + 7, i * 4 + 3) for i in range(n - 1)], P_GLD, soft=70, double=True)
        for i in range(5):
            z = zm + (i - 2) * .031
            boss(m, s * .0465, .037, z, [(.0095, -.002), (.0095, .003), (.0075, .005)], P_GLD, s=s, n=9)
            boss(m, s * .0465, .0375, z, [(.0068, .002), (.0066, .007), (.004, .0105), (0, .0115)], P_LAM, s=s, n=8)
        for i in range(5):
            a = (i - 2) * .48
            m.tube([(s * .0478, .183, zm), (s * .0485, .183 + .019 * cos(a), zm + .026 * sin(a))], .0028, P_GLD, n=5, r2=.0042)
        for z in (z0 + .012, z1 - .012):  # urns on the corners
            m.lathe(s * .034, .167, z, [(.0085, 0), (.0085, .004), (.004, .008), (.0095, .017), (.0075, .025), (0, .033)], P_GLD, n=8)
    # boards of the stage
    m.box(0, .046, zm, .088, .0065, .174, P_BEE.but(rough=.9), bev=0)
    # the troupe, all on one line: when one is pulled the rest come along
    for i, (nm, z, k, a) in enumerate((("first", .108, 1, .5), ("second", .06, -1, .38), ("third", .012, 1, .3))):
        d = g.part(nm, (0, .172, z), dict(kind="swing", axis="x", angle=-a, time=.5, also=dict(kind="lag", axis="x", angle=.16)))
        dancer(d, 0, -.0355, k, .5 + .5 * k, P_COA[i])
    # winch at the back: a beech drum with white cord, a crank on its left
    w = g.part("winch", (0, .1, -.1), dict(kind="spin", axis="x", idle=.04, fire=1.8))
    w.lathe(0, 0, 0, [(.034, -.029)] + [(.037 + .0035 * (j % 2), -.028 + .0056 * j) for j in range(11)] + [(.034, .029)], P_COR, n=16, axis="x", soft=34)
    for s in (-1, 1):
        boss(w, s * .028, 0, 0, [(.048, 0), (.051, .003), (.047, .0095), (.012, .0095)], P_BEE, s=s, n=18)
        for i in range(6):
            a = i * PI / 3
            boss(w, s * .0375, .0345 * sin(a), .0345 * cos(a), [(.0072, .0003), (0, .0008)], P_RED, s=s, n=7)
    boss(w, .046, 0, 0, [(.011, 0), (.011, .012), (.006, .016), (0, .016)], P_GLD, n=12)
    w.beam((.058, 0, 0), (.058, .038, 0), .011, .005, P_GLD, bev=.0015)
    boss(w, .059, .037, 0, [(.0045, 0), (.0045, .004), (.0085, .008), (.0095, .02), (.007, .028), (0, .03)], P_BEE, n=10)
    # barrel of brass, the harpoon in it, and its cord
    m.lathe(0, .098, .275, [(.0235, 0), (.0275, .003), (.0275, .012), (.0225, .016), (.021, .05), (.024, .056), (.0265, .064), (.0265, .07), (.02, .07), (.016, .03)], P_GLD, n=20, axis="z")
    h = g.part("harpoon", (0, .098, .33), dict(kind="slide", by=[0, 0, -.05], back=.6))
    h.lathe(0, 0, -.045, [(.0085, 0), (.0085, .085)], P_BEE, n=10, axis="z")
    barbs(h, .035, .115, 1.12)
    m.tube(curve([(.02, .16, .165), (.03, .145, .2), (.031, .116, .25), (.0265, .1, .31), (.018, .1, .345)], 4), .0032, P_COR, n=5)
    # the crossed paddle that leads them all, on a gold ball over the gable
    m.lathe(0, .208, zm, [(.013, 0), (.0135, .004), (.006, .009), (.005, .022), (.009, .027)], P_GLD, n=12)
    p = g.part("paddle", (0, .246, zm), dict(kind="swing", axis="x", angle=.2, time=.45, also=dict(kind="lag", axis="z", angle=.12)))
    p.ball(0, -.004, 0, .0125, P_GLD, sub=2)
    tips = []
    for q in (-1, 1):
        d = Vector((q * .62, 0, .8)).normalized()
        P = [d * t + Y * (.004 + .006 * (q > 0) + .016 * (abs(t) / .165) ** 2) for t in [-.165 + .33 * i / 10 for i in range(11)]]
        strap(p, P, lambda t: .0195 + .011 * abs(2 * t - 1) ** 3 - .01 * max(0, abs(2 * t - 1) - .9) / .1, .0095, P_BEE, side=d.cross(Y), k=8, sq=.6)
        for t in (-1, 1):
            e = d * t * .15 + Y * (.004 + .006 * (q > 0) + .0133)
            boss_at = e + Y * .003
            p.lathe(*boss_at, [(.0075, 0), (.0075, .004), (.004, .006), (0, .006)], P_GLD, n=9)
            f = Vector((.034 * (1 if e.x > 0 else -1), -.056, (.092 if e.z > 0 else -.092)))
            p.rod(e, f, .0017, P_COR, 4)
            tips.append(e)
        for t in (-.62, .62):
            c = d * t * .165 + Y * (.004 + .006 * (q > 0) + .016 * t * t)
            strap(p, [c + d * (.006 * u) + Y * .0008 for u in (-1, 1)], .0225, .0105, P_RED, side=d.cross(Y), k=8, sq=.6)
    p.lathe(0, .012, 0, [(.015, 0), (.015, .004), (.008, .008), (.009, .013), (.006, .018), (0, .019)], P_GLD, n=12)
    # grip: a plain beech paddle, thinner than it is deep, with a cord and a tassel through its end
    cut(m, P_BEE, lambda t: loft(t, [(0, -.01, -.002, .0165, .024), (0, -.04, -.007, .0165, .0245), (0, -.075, -.014, .0155, .024), (0, -.108, -.022, .0165, .028), (0, -.128, -.027, .013, .022), (0, -.133, -.028, .006, .012)], P_BEE, n=12, p=2.8, step=3), lambda t: t.cyl(-.05, -.113, -.023, .0065, .1, P_BEE, n=9, axis="x"), bev=0, soft=60)
    with aim(m, (0, -.012, -.002), (0, -.12, -.024)):
        m.lathe(0, 0, 0, [(.0225, 0), (.0245, .003), (.0245, .009), (.0225, .012)], P_GLD, n=14)
    for s in (-1, 1):
        m.tube(curve([(s * .021, -.113, -.023), (s * .017, -.13, -.029), (0, -.146, -.031)], 3), .0026, P_VEL, n=5)
    m.lathe(0, -.19, -.031, [(.0095, 0), (.0085, .02), (.0055, .034), (.0075, .038), (.006, .044), (0, .046)], P_VEL, n=9)
    m.lathe(0, -.158, -.031, [(.0062, 0), (.0078, .002), (.0062, .004)], P_GLD, n=9)
    trigger(m, z=.045, y=-.006, mat=P_GLD, guard=P_GLD, z1=.108, low=-.06)
    x = g.loose("x_peg")
    dowel(x, (0, 0, 0), (0, .4, 0), [(.004, 0), (.022, .15), (.024, .9), (.03, .93), (.03, .98), (.02, 1)], P_BEE, n=8)
    strap(x, [(-.12 + .24 * i / 6, .43 + .03 * ((i - 3) / 3) ** 2, 0) for i in range(7)], .05, .022, P_BEE, side=Z, k=8, sq=.6)
    x.lathe(0, .425, 0, [(.028, 0), (.03, .02), (.018, .035), (0, .04)], P_GLD, n=10)
    for s in (-1, 1):
        x.tube(curve([(s * .1, .455, 0), (s * .1, .36, .01), (s * .05, .28, .012), (0, .26, .01)], 3), .0075, P_COR, n=4)
        x.torus(s * .1, .452, 0, .02, .008, P_RED, n=8, k=3, axis="x")
    h = g.loose("x_harpoon")
    h.lathe(0, 0, -.4, [(0, 0), (.02, .004), (.02, .05), (.016, .06), (.018, .43)], P_BEE, n=8, axis="z")
    for z in (-.3, -.06):
        h.lathe(0, 0, z, [(.018, 0), (.026, .006), (.026, .028), (.018, .034)], P_RED, n=8, axis="z")
    barbs(h, .02, .42, 3.4)
    h.torus(0, 0, -.41, .028, .009, P_GLD, n=10, k=4, axis="x")
    for k in range(3):
        h.torus(0, 0, -.2 + k * .026, .021, .011, P_COR, n=8, k=4, axis="z")
