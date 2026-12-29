"""Five spike drivers that share their body with something else: a live rail, a branding iron, a handcar on a roll of track, a watchmaker's finest and a blasting box"""
from fuse_lib import *


def arcpts3(r, x, y, z, n=7):
    """A half ring that stands across, for a handle"""
    return [(x + r * cos(PI * i / n), y + r * 1.4 * sin(PI * i / n), z) for i in range(n + 1)]


# ------------------------------------------------------------------ Third Rail
RAIL = M("a7b4c0", .4, .45, edge="f2f7fa")
RAILTOP = M("cfdae2", .5, .5, edge="ffffff")
CHINA = M("f3f1ea", .2, 0, edge="ffffff", vary=.02)
VOLT = M("2a72d8", .3, .08, edge="a8d0ff", wear=.22)
VOLT_D = M("173f86", .4, .1, edge="6b9ee0")
WARN = M("f5b81e", .8, 0, edge="fff0b0", vary=.06)
WRED = M("cf2a1b", .8, 0, edge="ff9a80")
EBON = M("23262b", .6, .05, edge="7c858d")
TBR = M("e0ad50", .3, .55, edge="ffe9b4")
SPARKB = Mat("5cbcff", .3, glow=.9, wear=0, dirt=0)


def fuse_spike(m, z, s=1.):
    """A porcelain cartridge with a copper point: it carries the current"""
    m.lathe(0, 0, z, [(0, 0), (.017 * s, .001), (.0185 * s, .006), (.0185 * s, .035 * s), (.015 * s, .037 * s)], COPPER, n=10, axis="z")
    m.lathe(0, 0, z + .036 * s, [(.0145 * s, 0), (.0165 * s, .01 * s), (.0165 * s, .1 * s), (.0145 * s, .11 * s)], CHINA, n=10, axis="z")
    m.lathe(0, 0, z + .145 * s, [(.015 * s, 0), (.0195 * s, .003 * s), (.0195 * s, .03 * s), (.012 * s, .036 * s), (.0105 * s, .06 * s), (.0145 * s, .064 * s), (0, .125 * s)], COPPER, n=10, axis="z")


@fused("arcrod+spiker", muzzle=[0, .098, .7], junk=[[.05, .0, .23], [-.05, -.01, .46], [.0, .0, -.15], [.045, .0, .6]],
       mag=[.03, .1, .4], off=[.16, .06, .04], act=[.03, .23, .0], turn=.06, line="#7fd0ff",
       flash=dict(kind="star", col="#8fd4ff", size=.62),
       fx=[dict(kind="arc", at=[0, .1, .66], to=[0, .02, .67], when="always", col="#9fdcff", n=3), dict(kind="arc", at=[.03, .085, .2], to=[.03, .085, .62], when="fire", col="#cfeeff", n=9), dict(kind="spark", at=[0, .085, .5], when="fire", col="#d8f2ff", n=8), dict(kind="glow", at=[0, .07, .66], when="always", col="#3f9cff", n=3)])
def third_rail(g):
    b = g.body
    # the rail: head, web and foot, with a clean sawn end
    P = [(-.04, -.03), (.04, -.03), (.041, -.022), (.012, -.012), (.0085, -.004), (.0085, .034), (.012, .042), (.0215, .047), (.023, .064), (.019, .071), (-.019, .071), (-.023, .064), (-.0215, .047), (-.012, .042), (-.0085, .034), (-.0085, -.004), (-.012, -.012), (-.041, -.022)]
    b.prism([(x, y) for x, y in P], .68, RAIL, z=.31, axis="z", bev=.002)
    b.box(0, .0705, .315, .026, .0016, .67, RAILTOP, bev=0)
    b.prism([(x * .93, y * .93 + .0015) for x, y in P], .004, RAILTOP, z=.651, axis="z", bev=.001)
    # the fish plate, with four bolts, on both sides
    for s in (-1, 1):
        plate(b, [(.395, -.002), (.395, .033), (.48, .033), (.48, -.002)], .007, STEEL_D, x=s * .0115, bev=.0015)
        for z in (.41, .4365, .463):
            with aim(b, (s * .013, .0155, z), (s * .02, .0155, z)):
                b.cyl(0, 0, 0, .0075, .008, STEEL, n=6)
    # it stands on porcelain bells, each in an iron shoe that grips the foot
    def chair(z, long=False):
        for s in (-1, 1):
            strap(b, [(s * .02, -.035, z), (s * .046, -.034, z), (s * .049, -.022, z), (s * .034, -.014, z)], .034, .008, STEEL_D, side=Z, k=8)
        b.lathe(0, -.05, z, [(.024, 0), (.032, .012), (.03, .016), (0, .016)], STEEL_D, n=14)
        if long:
            prof = [(0, -.128), (.029, -.126), (.03, -.119), (.0205, -.106), (.019, -.088), (.0205, -.05), (.022, -.025), (.05, -.012), (.054, -.004), (.026, .009), (.024, .016)]
        else:
            prof = [(0, -.074), (.019, -.072), (.019, -.056), (.041, -.047), (.044, -.04), (.023, -.028), (.022, -.02), (.05, -.009), (.054, -.001), (.026, .011), (.024, .016)]
        b.lathe(0, -.062, z, prof, CHINA, n=17)
    chair(.165)
    chair(.34, True)
    chair(.555)
    b.lathe(0, -.2, .34, [(0, 0), (.012, .001), (.02, .008), (.02, .012), (0, .014)], TBR, n=12)
    for z in (.165, .555):
        b.lathe(0, -.146, z, [(0, 0), (.009, .002), (.013, .008), (.013, .013), (0, .014)], TBR, n=8)
    # the guard board stands over it on iron goosenecks from the far side
    A = [(-.055, .143), (-.052, .1555), (-.03, .163), (0, .1655), (.03, .163), (.052, .1555), (.055, .143)]
    b.prism(A + [(.05, .143), (.047, .151), (0, .158), (-.047, .151), (-.05, .143)], .51, WARN, z=.36, axis="z", bev=.0012)
    for i in range(7):  # warning stripes that run over it
        z = .108 + i * .073
        t = [(-.0556, .1445), (-.0526, .1562), (-.0302, .164), (0, .1665), (.0302, .164), (.0526, .1562), (.0556, .1445)]
        zs = [z + (x + .0556) * .36 for x, _ in t]
        b.faces([(x, y, q) for (x, y), q in zip(t, zs)] + [(x, y, q + .034) for (x, y), q in zip(t, zs)], [(k, k + 7, k + 8, k + 1) for k in range(6)], WRED, soft=60)
    for z in (.165, .355, .555):
        strap(b, curve([(.036, -.022, z), (.062, -.012, z), (.072, .05, z), (.069, .115, z), (.05, .146, z), (.02, .1545, z), (-.03, .1535, z)], 3), .024, .008, VOLT_D, side=Z, k=6)
        for x in (-.028, .028):
            b.lathe(x, .1625, z, [(.006, 0), (.006, .003), (0, .0045)], TBR, n=8)
        b.lathe(.075, .05, z, [(.009, 0), (.009, .003), (0, .006)], TBR, n=8, axis="x")
    # the driver's controller: a round-backed cabinet in blue enamel
    b.stack.append(b.stack[-1] @ Matrix.Translation((0, 0, .062)))
    D = [(-.057, 0), (-.063, -.02), (-.0655, -.075)] + [(-.0655 * cos(math.radians(a)), -.09 - .09 * sin(math.radians(a))) for a in range(0, 181, 20)] + [(.0655, -.075), (.063, -.02), (.057, 0)]
    def cab(y, h, k, mat, bev=.002, dz=0):
        b.prism([(x * k, (z + .09) * k - .09 + dz) for x, z in D][::-1], h, mat, y=y, axis="y", bev=bev)
    cab(-.052, .018, 1.09, TBR, .004)
    cab(-.035, .22, 1.0, VOLT, .003)
    cab(.182, .012, 1.09, TBR, .004)
    cab(.193, .009, .98, EBON, .003)
    cab(.05, .006, 1.02, TBR, .0015)
    # cream lining round the panels
    for s in (-1, 1):
        for y0, y1 in ((.066, .172), (-.024, .04)):
            q = [(s * .0662, y, z) for y, z in [(y0, -.018), (y0, -.108), (y1, -.108), (y1, -.018)]]
            b.tube(q, .0014, CREAM, n=4, closed=True)
        # the plate that says what happens
        boss(b, s * .064, .119, -.063, [(.0, .0), (.036, 0), (.037, .003), (.034, .0045), (0, .0045)][1:], TBR, s, n=20)
        boss(b, s * .066, .119, -.063, [(.032, 0), (.032, .0034), (0, .0034)], CHINA, s, n=20)
        plate(b, [(-.053, .147), (-.077, .114), (-.0655, .114), (-.0745, .091), (-.0485, .123), (-.06, .123)][::1], .0022, WRED, x=s * .0702, bev=.0004)
        for k in range(3):  # fuses that glow behind their glass
            boss(b, s * .064, .008, -.034 - k * .029, [(.0115, 0), (.0115, .004), (.0085, .005)], TBR, s, n=12)
            boss(b, s * .064, .008, -.034 - k * .029, [(.009, 0), (.009, .004), (0, .006)], SPARKB, s, n=10)
    # the notches the handle clicks through
    for i in range(5):
        a = math.radians(-90 + i * 45)
        b.box(.05 * sin(a), .2015, -.09 + .05 * cos(a), .004, .003, .012, CREAM if i else WRED, bev=0, ry=a)
    b.stack.pop()
    # a cast bracket with a rib joins cabinet and rail
    plate(b, [(.04, -.04), (.04, .09), (.066, .086), (.085, .062), (.125, .044), (.125, -.012), (.1, -.03), (.08, -.04)], .034, VOLT_D, bev=.004, n=0)
    b.box(0, -.036, .09, .074, .012, .07, VOLT_D, bev=.004)
    # copper horns at the end: the spark climbs between them
    for q in (curve([(0, .154, .6), (0, .158, .63), (0, .172, .665), (0, .2, .69), (0, .236, .7)], 4), curve([(0, .012, .63), (0, .012, .665), (0, .001, .7), (0, -.03, .727), (0, -.07, .738)], 4)):
        strap(b, q, keys((0, .026), (1, .012)), keys((0, .012), (1, .007)), COPPER, k=6)
        b.ball(*q[-1], .0115, COPPER, sub=1)
    b.lathe(0, .012, .652, [(.024, 0), (.024, .006), (.016, .01), (0, .011)], CHINA, n=14, axis="z")
    # the handle that has to be held down: ebonite with a sprung brass lever in front
    side_loft(b, line([(0, -.045), (-.004, -.08), (-.01, -.13), (-.018, -.178)], 4), oval(.0185, .0235, 12, 2.4), EBON, size=keys((0, 1.12), (.3, .95), (.7, 1.02), (1, 1.1)))
    for k in range(5):
        side_loft(b, [(-.0035 - k * .0022, -.082 - k * .019), (-.0042 - k * .0022, -.087 - k * .019)], oval(.0198, .0248, 12, 2.4), TBR, size=lambda t: 1.0)
    side_loft(b, line([(-.0175, -.174), (-.0205, -.19)], 2), oval(.022, .027, 14, 2.4), TBR)
    trigger(b, .043, -.05, TBR, EBON, z1=.1, low=-.115)
    # the feed: a red cable from the cabinet into the first bell
    b.tube(curve([(.036, -.046, -.05), (.04, -.082, -.035), (.042, -.1, .03), (.034, -.108, .1), (.012, -.107, .15)], 5), .0068, WRED, n=8)
    b.lathe(.036, -.06, -.05, [(.012, 0), (.012, .01)], TBR, n=10)
    ring(b, (.0405, -.104, .055), (-.05, -.14, 1), .008, .0025, TBR, n=10, k=5)
    # crank on top
    h = g.part("handle", (0, .203, -.028), dict(kind="swing", axis="y", angle=-2.1, time=.45))
    h.lathe(0, 0, 0, [(.022, 0), (.022, .006), (.015, .01), (.013, .022), (.016, .025), (.012, .031), (0, .033)], TBR, n=16)
    strap(h, curve([(0, .016, .008), (.02, .02, -.02), (.05, .024, -.04), (.082, .024, -.045)], 5), keys((0, .026), (.5, .015), (1, .024)), keys((0, .014), (1, .011)), TBR, side=Y.cross(X), k=6)
    h.lathe(.082, .028, -.045, [(.0, 0), (.011, 0), (.0095, .008), (.016, .02), (.019, .032), (.015, .043), (0, .047)], WRED, n=14)
    # the pick-up shoe rides on the rail and throws what lies before it
    c = g.part("shoe", (0, .071, .155), dict(kind="slide", by=[0, 0, .27], back=.45))
    cast(c, TBR, lambda t: (strap(t, curve([(0, .004, -.04), (0, .012, .0), (0, .014, .05), (0, .007, .085)]), keys((0, .032), (.5, .05), (1, .04)), keys((0, .008), (.5, .022), (1, .012)), TBR), t.cyl(0, .012, .0, .021, .032, TBR, n=14)), voxel=.0035, tris=340)
    for s in (-1, 1):
        strap(c, curve([(s * .02, .012, .02), (s * .034, .008, .02), (s * .035, -.012, .02), (s * .026, -.018, .02)], 3), .05, .005, COPPER, side=Z, k=6)
        c.tube(curve([(s * .018, .034, -.004), (s * .032, .042, -.03), (s * .03, .024, -.055), (s * .012, .012, -.05)], 4), .0042, COPPER, n=6)
    with c.at(0, .027, .05):
        c.box(0, -.014, .03, .03, .022, .03, STEEL_D, bev=.003)
        fuse_spike(c, .02, 1.)
    # held pieces that burn blue under the shoe
    c.box(.0, -.0005, .09, .026, .003, .012, SPARKB, bev=0)
    # what flies out
    q = g.loose("x_spike")
    fuse_spike(q, -.3, 2.2)
    for k in range(3):
        q.torus(0, 0, -.18 + k * .06, .037, .006, VOLT, n=12, k=5, axis="z")
    q.ball(0, 0, .27, .02, SPARKB, sub=1)


# ------------------------------------------------------------------ Branding Iron
IRON = M("3a3d44", .5, .35, edge="9aa3ad", wear=.4)
STONE = M("8d98a3", .85, 0, edge="c6d0d8", vary=.22, scale=14)
STONE2 = M("727d8a", .85, 0, edge="b4bec8", vary=.22, scale=14)
HIDE = M("f2e9da", .85, 0, edge="fffaf0", vary=.05)
PATCH = M("5a3220", .85, 0, edge="8a5a3c", vary=.12)
OX = M("9c4527", .65, 0, edge="d98a5c", vary=.12)
OX_D = M("6b2a1a", .7, 0, edge="a85a3c")
RAW = M("e2c493", .75, 0, edge="fbe8c4", vary=.12)
ASHW = M("c98b4c", .5, 0, vary=.16, scale=10, edge="efc48a")
HORN = M("ecdcb8", .35, 0, edge="fff6dc", vary=.08)
HORN_T = M("3d3029", .3, 0, edge="8a7564")
BRN = M("e0a94a", .34, .55, edge="ffe7a8")
HOT = Mat("ff6e14", .5, glow=.85, wear=0, dirt=0)
HOT2 = Mat("e23a10", .5, glow=.6, wear=0, dirt=0)
WARM = Mat("8e2a16", .55, .2, glow=.32, wear=0, dirt=0)
COAL = M("2a2624", .9, 0, edge="6b625c")


def bell_mark(m, s=1., t=.011):
    """The mark: a bell in a ring, drawn flat in the X and Y plane, facing ahead"""
    m.torus(0, 0, 0, .1 * s, t * s * 1.1, HOT, n=24, k=6, axis="z")
    q = [(-.062, -.036), (-.05, -.028), (-.041, -.008), (-.037, .022), (-.022, .046), (0, .054), (.022, .046), (.037, .022), (.041, -.008), (.05, -.028), (.062, -.036)]
    strap(m, curve([(x * s, y * s, 0) for x, y in q], 2), t * 1.7 * s, t * 1.7 * s, HOT, side=Z, k=6)
    strap(m, [(-.068 * s, -.037 * s, 0), (.068 * s, -.037 * s, 0)], t * 1.7 * s, t * 1.5 * s, HOT, side=Z, k=6)
    m.ball(0, -.062 * s, 0, .0145 * s, HOT, sub=2, s=(1, 1, .8))
    strap(m, [(0, .05 * s, 0), (0, .098 * s, 0)], t * 1.5 * s, t * 1.3 * s, HOT, side=Z, k=6)


def twisted(m, a, b, r, turns, mat, n=30, y=0.):
    """A square bar with a twist in it, along Z"""
    vs, fs = [], []
    for i in range(n + 1):
        q = i / n * turns * 2 * PI
        for k in range(4):
            for d in (-.16, .16):
                g = q + k * PI / 2 + d
                vs.append((r * cos(g), y + r * sin(g), a + (b - a) * i / n))
    for i in range(n):
        for j in range(8):
            fs.append((i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j))
    fs += [tuple(range(8)), tuple(range(n * 8, n * 8 + 8))]
    solid(m, vs, fs, mat, 30)


# the outline of the bellows from above, from the nose back and round: (half width, how far back)
BEL = [(.018, .0), (.03, .03), (.058, .085), (.084, .145), (.093, .195), (.085, .238), (.058, .266), (.024, .278)]
NOSE = (0, .028, .087)


def bel(k=1., back=0.):
    p = line([(x * k, -(z + back)) for x, z in BEL], 2)
    return [(-x, z) for x, z in p[::-1]] + p


def fold(m, d, mat):
    """One fold of leather: sharp outside, narrow where it meets the next"""
    o, i = bel(1.0), bel(.86)
    n = len(o)
    vs = [(x, z * math.tan(-d), z * .985) for x, z in i] + [(x, 0, z * 1.0) for x, z in o] + [(x, z * math.tan(d), z * .985) for x, z in i]
    fs = [(r * n + j, r * n + (j + 1) % n, r * n + n + (j + 1) % n, r * n + n + j) for r in (0, 1) for j in range(n)]
    solid(m, vs, fs + [tuple(range(n)), tuple(range(2 * n, 3 * n))], mat, 25)


@fused("burner+spiker", muzzle=[0, .062, .78], junk=[[.088, .0, .2], [-.03, .045, .4], [.0, -.004, -.12], [-.088, .0, .17]],
       mag=[.03, .1, .42], off=[.16, .06, .04], act=[.05, .17, -.16], turn=.05, line="#ff8a3a",
       flash=dict(kind="bloom", col="#ff9a3c", size=.6),
       fx=[dict(kind="glow", at=[0, .062, .74], when="always", col="#ff7a20", n=5), dict(kind="ember", at=[0, .09, .197], when="always", col="#ffa040", n=2), dict(kind="ember", at=[0, .1, .7], when="fire", col="#ffc060", n=9), dict(kind="flame", at=[0, .1, .197], when="fire", col="#ff8a2a", n=7), dict(kind="smoke", at=[0, .12, .7], when="hot", col="#c8b8a8", n=3)])
def branding_iron(g):
    b = g.body
    # hearth: two courses of dressed stone in an iron band
    HZ, HR = .197, .082
    for c in range(2):
        for i in range(8):
            a0, a1 = (i + c * .5) * PI / 4 + .02, (i + 1 + c * .5) * PI / 4 - .02
            y0 = -.03 + c * .05
            o = [(HR * (1 + .05 * c) * sin(a), HR * (1 + .05 * c) * cos(a)) for a in (a0, (a0 + a1) / 2, a1)]
            q = [(.052 * sin(a), .052 * cos(a)) for a in (a1, a0)]
            b.prism([(x, z + HZ) for x, z in (o + q)][::-1], .048, STONE if (i + c) % 3 else STONE2, y=y0, axis="y", bev=.0045)
    b.cyl(0, -.034, HZ, .07, .09, COAL, n=16)
    b.lathe(0, .014, HZ, [(.087, 0), (.0905, .002), (.0905, .013), (.087, .015)], IRON, n=20)
    b.lathe(0, -.046, HZ, [(.05, 0), (.08, .006), (.086, .013), (.086, .018), (.05, .018)], IRON, n=20)
    for s in (-1, 1):  # the band's brass buckle
        with b.at(s * .0895, .021, HZ + .01, ry=s * PI / 2):
            b.tube([(-.014, -.0115, .003), (.014, -.0115, .003), (.014, .0115, .003), (-.014, .0115, .003)], .003, BRN, n=6, closed=True)
            b.rod((0, 0, .005), (-.015, 0, .006), .0018, BRN, 5)
    # the saddle that carries everything, one forging from the bellows to the front of the hearth
    cast(b, IRON, lambda t: (strap(t, curve([(0, .002, -.1), (0, -.008, -.05), (0, -.02, .0), (0, -.034, .06), (0, -.046, .13), (0, -.046, .24), (0, -.02, .288), (0, .034, .3)]), keys((0, .03), (.4, .045), (.8, .045), (1, .038)), keys((0, .012), (.3, .026), (1, .018)), IRON),
                             t.cyl(0, .045, .27, .03, .042, IRON, n=16, axis="z"), t.cyl(0, -.07, -.002, .021, .05, IRON, n=14)), voxel=.004, tris=520)
    b.lathe(0, .045, .31, [(.031, 0), (.033, .004), (.03, .009), (.021, .011)], BRN, n=18, axis="z")
    # nose of the bellows: a brass pipe into the fire
    b.lathe(0, .03, .068, [(.027, 0), (.029, .006), (.022, .014), (.0165, .03), (.0165, .05), (.022, .054), (.022, .06)], BRN, n=16, axis="z")
    # shaft: a twisted black bar with plain collars
    twisted(b, .365, .585, .0195, 2.3, IRON, 27, .045)
    b.lathe(0, .045, .322, [(.016, 0), (.026, .003), (.027, .012), (.027, .033), (.026, .042), (.016, .046)], IRON, n=16, axis="z")
    # front handle: bone-colored rawhide wound over ash
    b.lathe(0, -.142, .344, [(0, 0), (.018, .002), (.023, .01), (.0215, .022), (.017, .03), (.0165, .1), (.02, .112), (.024, .12), (.024, .165)], ASHW, n=14)
    for i in range(8):
        ring(b, (0, -.108 + i * .0088, .344), (0, 1, .12 if i % 2 else -.12), .0172, .0048, RAW, n=9, k=4)
    b.lathe(0, -.026, .344, [(.025, 0), (.026, .003), (.026, .012), (.024, .015)], BRN, n=14)
    # a cow's horn to hold it by
    st = [(0, -.05, 0, .021, .025), (0, -.085, -.001, .019, .023), (0, -.125, -.009, .0165, .02), (0, -.165, -.024, .0125, .015)]
    loft(b, st, HORN, n=12, p=2.1, step=4)
    loft(b, [(0, -.16, -.0218, .0133, .016), (0, -.18, -.033, .0095, .0115), (0, -.197, -.05, .0045, .005), (0, -.203, -.064, .001, .001)], HORN_T, n=12, p=2.1, step=3)
    ring(b, (0, -.16, -.0215), (0, -1, -.45), .0145, .0028, BRN, n=14, k=5)
    b.lathe(0, -.061, 0, [(.026, 0), (.0275, .004), (.0275, .011), (.024, .014)], BRN, n=14)
    trigger(b, .04, -.052, BRN, IRON, z1=.098, low=-.112)
    # lower board of the bellows, with its handle
    def board(m, y, th, hide):
        m.prism(bel(1.05, -.002)[::-1], th, ASHW, y=y, axis="y", bev=.003)
        strap(m, curve([(0, y + th / 2, -.262), (0, y + th / 2, -.3), (0, y + th / 2 + (.004 if hide > 0 else -.004), -.335), (0, y + th / 2 + (.012 if hide > 0 else -.012), -.37)], 4), keys((0, .06), (.35, .026), (.75, .03), (1, .02)), keys((0, th), (.5, .017), (1, .013)), ASHW, k=10)
    LOW = -math.radians(1)
    with b.at(*NOSE, rx=-LOW):
        board(b, -.016, .013, -1)
    # it breathes: every fold turns about the nose, the top board the furthest
    N, FULL = 4, math.radians(27)
    d = FULL / N
    for i in range(N):
        w = g.part(f"fold{i}", NOSE, dict(kind="swing", axis="x", angle=-FULL * .74 * (i + .5) / N, time=.55))
        with w.at(0, 0, 0, rx=d * (i + .5)):
            fold(w, d * .5, OX if i % 2 == 0 else OX_D)
    w = g.part("lid", NOSE, dict(kind="swing", axis="x", angle=-FULL * .74, time=.55))
    with w.at(0, 0, 0, rx=FULL):
        board(w, .001, .012, 1)
        w.prism(bel(.96, .002)[::-1], .004, HIDE, y=.012, axis="y", bev=0)
        def spot(pts):
            w.prism(line(pts + [pts[0]], 3)[:-1], .0016, PATCH, y=.0155, axis="y", bev=0)
        spot([(.02, -.05), (.034, -.075), (.046, -.112), (.018, -.13), (-.008, -.105), (.0, -.07)])
        spot([(-.03, -.12), (-.012, -.15), (-.026, -.192), (-.058, -.205), (-.077, -.17), (-.062, -.128)])
        spot([(.03, -.17), (.066, -.16), (.078, -.198), (.055, -.235), (.022, -.24), (.012, -.205)])
        spot([(-.026, -.222), (-.004, -.232), (-.012, -.256), (-.036, -.254)])
        P = bel(1.0, .0)
        for x, z in P[1:-1:2]:
            w.lathe(x, .0125, z, [(.0055, 0), (.0052, .0025), (0, .0055)], BRN, n=6)
        w.lathe(0, .0125, -.302, [(.01, 0), (.0095, .003), (0, .006)], BRN, n=10)
    # fire
    c = g.part("fire", (0, .055, HZ), dict(kind="beat", size=.07))
    R = c.rng
    for i in range(17):
        a, r = i * 2.4, .0145 * math.sqrt(i) * .93
        c.ball(r * sin(a), .012 - r * .16 + .004 * sin(i * 5), r * cos(a), .0165, (HOT, HOT2, COAL, HOT, WARM)[i % 5], sub=1, s=(1, .75, 1.1), bump=.5, soft=20)
    c.cyl(0, -.012, 0, .056, .014, HOT2, n=12)
    # the brand on three hot prongs, which punches ahead
    h = g.part("brand", (0, .045, .585), dict(kind="slide", by=[0, 0, .07], back=.5))
    h.cyl(0, 0, -.1, .0115, .11, IRON, n=8, axis="z")
    h.lathe(0, 0, .0, [(.02, 0), (.026, .004), (.026, .018), (.019, .024), (0, .026)], IRON, n=14, axis="z")
    T, C = math.radians(24), Vector((0, .017, .15))
    U, F = Vector((0, cos(T), -sin(T))), Vector((0, sin(T), cos(T)))
    for i in range(3):
        a = PI + i * 2 * PI / 3
        e = C + (X * sin(a) + U * cos(a)) * .1 - F * .003
        q = curve([(.012 * sin(a), .012 * cos(a), .012), (.05 * sin(a), .055 * cos(a), .045), tuple(e - F * .05), tuple(e)], 4)
        strap(h, q[:7], .015, .013, IRON, side=F.cross(e - C), k=6)
        strap(h, q[6:10], .0145, .0125, WARM, side=F.cross(e - C), k=6)
        strap(h, q[9:], .014, .012, HOT2, side=F.cross(e - C), k=6)
    with h.at(*C, rx=-T):
        bell_mark(h)
    q = g.loose("x_spike")
    twisted(q, -.3, .1, .022, 2, IRON, 22)
    twisted(q, .1, .24, .021, .7, HOT2, 7)
    with q.at(0, 0, .25):
        bell_mark(q, 1.15, .013)


# ------------------------------------------------------------------ Track Layer
SIG = M("1d8f52", .42, .05, edge="8fe0ae", wear=.3)
SIG_D = M("10593a", .5, .05, edge="57b083")
TIE = M("b07a48", .7, 0, vary=.28, scale=16, edge="e0ae78")
TIE_D = M("8a5a34", .7, 0, vary=.28, scale=16, edge="bb8654")
DECK = M("dba967", .6, 0, vary=.2, scale=14, edge="f8d8a0")
CARR = M("d63b2c", .4, .05, edge="ff9c86")
TRK = M("b6c1c9", .38, .5, edge="f4f8fa")
SPK = M("5c6873", .42, .5, edge="c4d0d8")
BRT = M("dda544", .34, .55, edge="ffe5a6")
LAMP = Mat("ffc45a", .4, glow=1.0, wear=0, dirt=0)


def rail_spike(m, z, s=1., mat=SPK, fine=True):
    """A square track spike with its hooked head, pointing ahead"""
    m.box(0, -.008 * s, z + .05 * s, .016 * s, .016 * s, .1 * s, mat, bev=.0015 * s if fine else 0)
    m.prism([(z + .1 * s, -.008 * s), (z + .145 * s, -.0055 * s), (z + .145 * s, -.003 * s), (z + .1 * s, .008 * s)], .016 * s, mat, axis="x", bev=0)
    m.prism([(z - .012 * s, -.012 * s), (z + .004 * s, -.012 * s), (z + .004 * s, .02 * s), (z - .006 * s, .02 * s), (z - .012 * s, .006 * s)], .026 * s, mat, axis="x", bev=.002 * s if fine else 0)


def track_wheel(m, x, s, r, mat):
    """A small flanged wheel with six holes, on the axle that lies across"""
    boss(m, x, 0, 0, [(.0, -.011), (r * 1.22, -.011), (r * 1.22, -.0065), (r * 1.0, -.004), (r * .97, .008), (r * .8, .008), (r * .74, .004), (r * .34, .004), (r * .3, .011), (0, .012)], mat, s, n=14)
    for i in range(5):
        a = i * PI / 2.5
        with m.at(x + s * .0046, r * .55 * cos(a), r * .55 * sin(a), rz=-s * PI / 2):
            m.lathe(0, 0, 0, [(r * .14, -.001), (r * .13, 0), (0, 0)], INK, n=5)


@fused("nailer+spiker", muzzle=[0, .04, .74], junk=[[.05, .035, .16], [-.052, -.012, .56], [.06, .02, .5], [-.02, -.025, -.04]],
       mag=[.02, -.09, .2], off=[.12, -.16, .05], act=[.04, .16, .19], turn=.05, line="#ffd27a",
       flash=dict(kind="star", col="#ffd27a", size=.58),
       fx=[dict(kind="spark", at=[0, .03, .6], when="fire", col="#ffd890", n=8), dict(kind="glow", at=[0, .1, .41], when="always", col="#ffb040", n=2), dict(kind="smoke", at=[0, .04, .66], when="fire", col="#d8dcd8", n=3), dict(kind="spark", at=[.05, .03, .3], when="fire", col="#fff0c0", n=4)])
def track_layer(g):
    b = g.body
    GA, RT, SL = .046, .031, .0425  # half gauge, top of the rail, one sleeper to the next
    sec = [(-.0075, -.016), (.0075, -.016), (.003, -.011), (.003, -.005), (.0052, -.003), (.0052, .0), (-.0052, .0), (-.0052, -.003), (-.003, -.005), (-.003, -.011)]
    CY, CZ, R0 = RT + .108, .004, .108
    # the straight: rails on sleepers
    for s in (-1, 1):
        b.prism([(x + s * GA, y + RT) for x, y in sec], .636, TRK, z=.318, axis="z", bev=0)
    z = .012
    k = 0
    while z < .63:
        b.box(0, RT - .034, z, .134 + .006 * (k % 2), .018, .02, TIE if k % 3 else TIE_D, bev=.003)
        for s in (-1, 1):
            b.lathe(s * (GA + .0085), RT - .0165, z, [(.0058, 0), (.0045, .0045), (0, .0045)], SPK, n=4)
        z += SL
        k += 1
    # a green girder under it, with round holes, that swells where the grip is
    cut(b, SIG, lambda t: plate(t, [(-.045, RT - .034), (.63, RT - .034), (.63, -.016), (.52, -.024), (.39, -.04), (.36, -.044), (.32, -.044), (.29, -.03), (.2, -.026), (.09, -.034), (.03, -.05), (-.02, -.05), (-.045, -.034), (-.053, -.015)], .03, SIG, bev=0),
        lambda t: [t.cyl(-.03, -.0165, .43 + i * .045, .0085 - i * .0008, .06, SIG, n=8, axis="x") for i in range(4)], bev=.0022)
    # the nose: a cast shoe that clamps both rail ends and guides the spike
    cast(b, SIG, lambda t: (t.box(0, -.014, .635, .128, .03, .034, SIG), t.box(0, .0, .64, .05, .036, .05, SIG), strap(t, [(0, .0, .56), (0, -.006, .62), (0, .006, .66)], .05, .022, SIG)), voxel=.004, tris=260)
    b.lathe(0, .03, .636, [(.013, .0), (.021, .001), (.0225, .008), (.0225, .03), (.018, .036), (.0125, .036), (.011, .02)], BRT, n=14, axis="z")
    b.cyl(0, .03, .64, .0118, .012, HOLE, n=10, axis="z")
    mirror(lambda s: screw(b, (s * .05, .016, .637), Y, .0065, BRT))
    # two arms carry the axle of the roll
    for s in (-1, 1):
        strap(b, curve([(s * .012, -.024, .118), (s * .05, -.027, .118), (s * .077, -.012, .115), (s * .081, .03, .1), (s * .0805, .085, .055), (s * .079, CY, CZ)], 3), keys((0, .034), (.45, .026), (1, .024)), .011, SIG, side=Z, k=6)
        boss(b, s * .072, CY, CZ, [(.018, 0), (.021, .003), (.021, .013), (.017, .016), (.011, .017), (.009, .021), (0, .022)], BRT, s, n=16)
    b.cyl(-.072, CY, CZ, .0095, .144, STEEL_D, n=10, axis="x")
    # the hand grips a turned pump handle
    b.lathe(0, -.182, -.004, [(0, 0), (.02, .001), (.0235, .005), (.0235, .014), (.02, .018)], SPK, n=12)
    b.lathe(0, -.168, -.004, [(.019, 0), (.0215, .012), (.0185, .036), (.0205, .062), (.0195, .085), (.0225, .102), (.021, .11)], DECK, n=12)
    b.lathe(0, -.066, -.004, [(.022, 0), (.025, .003), (.025, .012), (.02, .02)], BRT, n=12)
    for y in (-.128, -.106):
        ring(b, (0, y, -.004), Y, .0198, .0016, TIE_D, n=12, k=4)
    trigger(b, .04, -.046, BRT, SIG_D, z1=.09, low=-.106)
    # and a second one under the bogie
    b.lathe(0, -.148, .34, [(0, 0), (.02, .001), (.0235, .005), (.0235, .014), (.02, .018)], SPK, n=12)
    b.lathe(0, -.132, .34, [(.018, 0), (.0205, .012), (.0175, .034), (.0195, .056), (.0215, .072), (.02, .08)], DECK, n=12)
    b.lathe(0, -.056, .34, [(.022, 0), (.026, .003), (.026, .014), (.022, .026)], BRT, n=12)
    # the roll: more of the same track, wound up like a carpet
    w = g.part("roll", (0, CY, CZ), dict(kind="swing", axis="x", angle=-.3, time=.5))
    turns, pitch = 1.72, .046
    def at(q, off=0.):
        a = q * 2 * PI
        r = R0 - pitch * q * (.55 + .45 * min(1, q)) + off
        return (-r * cos(a), -r * sin(a))  # up, ahead: from the foot of the roll backward and up
    n = 36
    for s in (-1, 1):
        rows = []
        for i in range(n + 1):
            q = turns * i / n
            rows.append([(s * GA + x * (1 if s > 0 else 1), *at(q, -y)) for x, y in ((-.0075, -.016), (.0075, -.016), (.0055, 0), (-.0055, 0))])
        vs = [p for r in rows for p in r]
        solid(w, vs, [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(n) for j in range(4)] + [(0, 1, 2, 3), tuple(range(n * 4, n * 4 + 4))], TRK, 40)
    q, k = .035, 0
    while q < turns:
        r = -at(q)[0] / cos(q * 2 * PI) if abs(cos(q * 2 * PI)) > .3 else abs(at(q)[1])
        y, z = at(q, .025)
        with w.at(0, y, z, rx=q * 2 * PI):
            w.box(0, -.009, 0, .134 + .006 * (k % 2), .018, .02, TIE if k % 3 else TIE_D, bev=.003 if .06 < q < .66 else 0)
        q += SL / (2 * PI * (r + .012))
        k += 1
    # core: a small red reel
    for s in (-1, 1):
        boss(w, s * .05, 0, 0, [(.034, -.006), (.037, 0), (.034, .006), (.022, .008), (0, .008)], CARR, s, n=16)
    w.cyl(-.05, 0, 0, .026, .1, CARR, n=14, axis="x")
    # the handcar
    ROLL = [0, 0, .1]
    WY, WR = RT + .0215, .0215
    c = g.part("car", (0, WY, .31), dict(kind="slide", by=ROLL, back=.5))
    for i in range(5):
        c.box(-.048 + i * .024, .0195, 0, .0225, .009, .236, DECK if i % 2 else TIE, bev=.002)
    mirror(lambda s: c.box(s * .041, .001, 0, .014, .0185, .22, CARR, bev=.003))
    for zz in (-.111, .111):
        c.box(0, .003, zz, .12, .021, .012, CARR, bev=.003)
    for zz in (-.072, .072):
        mirror(lambda s: boss(c, s * .05, .0, zz, [(.0095, -.004), (.0095, .004), (.005, .007)], BRT, s, n=10))
    # A-frames that carry the beam
    for s in (-1, 1):
        for e in (-1, 1):
            strap(c, [(s * .036, .024, e * .05), (s * .03, .062, e * .022), (s * .026, .104, e * .004)], .011, .009, SIG, side=X, k=6)
        c.beam((s * .0335, .05, -.031), (s * .0335, .05, .031), .007, .007, SIG, bev=.001)
        boss(c, s * .022, .108, 0, [(.013, 0), (.013, .008), (.008, .011), (0, .012)], BRT, s, n=12)
    c.cyl(-.024, .108, 0, .006, .048, STEEL, n=8, axis="x")
    # crank gear and the ram
    c.cyl(-.014, .03, .0, .017, .028, SPK, n=12, axis="x", bev=.002)
    c.box(0, -.008, .128, .03, .026, .028, SPK, bev=.004)
    with c.at(0, -.0175, .148):
        rail_spike(c, 0, 1.15, STEEL)
    # lamp in front, a bucket behind
    c.lathe(0, .029, .098, [(0, 0), (.015, .001), (.0165, .006), (.013, .009)], BRT, n=12)
    c.cyl(0, .037, .098, .0115, .022, LAMP, n=10)
    c.lathe(0, .058, .098, [(.0145, 0), (.0165, .003), (.009, .013), (.006, .02), (0, .021)], BRT, n=12)
    c.tube(arcpts3(.013, 0, .066, .098), .0014, BRT, n=4)
    for a in range(3):
        c.rod((.0145 * sin(a * 2.09), .036, .098 + .0145 * cos(a * 2.09)), (.0145 * sin(a * 2.09), .06, .098 + .0145 * cos(a * 2.09)), .0014, BRT, 4)
    for zz, nm in ((-.072, "hind"), (.072, "front")):
        x = g.part(nm, (0, WY, .31 + zz), dict(kind="spin", axis="x", idle=0, fire=3, also=dict(kind="slide", by=ROLL, back=.5)))
        x.cyl(-.046, 0, 0, .006, .092, STEEL_D, n=8, axis="x")
        mirror(lambda s: track_wheel(x, s * GA, s, WR, CARR))
    # the pump beam: down in front, up behind
    p = g.part("beam", (0, WY + .108, .31), dict(kind="swing", axis="x", angle=-.62, time=.5, also=dict(kind="slide", by=ROLL, back=.5)))
    with p.at(rx=.31):
        cast(p, CARR, lambda t: (strap(t, curve([(0, .012, -.125), (0, .008, -.06), (0, .0, 0), (0, .008, .06), (0, .012, .125)]), .013, keys((0, .012), (.5, .034), (1, .012)), CARR), t.cyl(-.016, 0, 0, .017, .032, CARR, n=14, axis="x")), voxel=.0035, tris=300)
        for e in (-1, 1):
            p.cyl(-.062, .012, e * .13, .0085, .124, DECK, n=8, axis="x")
            p.cyl(-.01, .012, e * .13, .0125, .02, BRT, n=8, axis="x")
            mirror(lambda s: boss(p, s * .06, .012, e * .13, [(.0105, 0), (.0105, .006), (0, .009)], SPK, s, n=8))
    # a comb of spikes waits under the girder
    d = g.part("comb", (0, -.045, .2), dict(kind="drop", by=[0, -.2, .03]))
    d.box(0, .006, -.0, .02, .017, .17, SPK, bev=.003)
    d.box(0, -.052, -.0, .026, .007, .168, SIG_D, bev=.002)
    for i in range(7):
        with d.at(0, .01, -.0705 + i * .0235, rx=PI / 2):
            rail_spike(d, 0, .66, STEEL, False)
    q = g.loose("x_spike")
    rail_spike(q, -.28, 4.0, M("b9c6cf", .35, .5, edge="ffffff"))
    for k in range(2):
        q.box(0, -.041, -.12 + k * .13, .084, .082, .03, CARR, bev=.004)


# ------------------------------------------------------------------ Double Spike Driver
HEAT = M("2f63e6", .3, .35, edge="a9c8ff", wear=.4)
SPRING = M("3f78ff", .3, .3, edge="cfe0ff", wear=.4, ao=.45)
HEAT_D = M("1c3f9c", .34, .4, edge="7ea6f0")
NIGHT = M("16254f", .3, .05, edge="7088c8", wear=.2)
GILT = M("e6b14e", .34, .5, edge="fff0bc", wear=.4)
GILT_S = M("d9a444", .62, .3, edge="ffe9ac", vary=.1, scale=30)
IVORY = M("f6eedb", .45, 0, edge="ffffff", vary=.02)
RUBY = M("d0142f", .16, .05, edge="ff8a94", wear=.2)
RUBY_L = Mat("ff2a48", .15, .0, glow=.28, wear=0, dirt=0)


def jewel(m, x, y, z, r, up=Y):
    """A ruby in a gold cup"""
    with aim(m, (x, y, z), Vector((x, y, z)) + Vector(up)):
        m.lathe(0, 0, 0, [(r * 1.55, 0), (r * 1.6, r * .35), (r * 1.1, r * .6)], GILT, n=10)
        m.lathe(0, 0, 0, [(r * 1.12, r * .5), (r * .8, r * .85), (0, r * 1.05)], RUBY_L, n=8)


def gearwheel(m, r, n, th, mat, y=0., tooth=.007, hole=0.):
    """Fine square teeth all round, lying flat"""
    o = []
    for i in range(n):
        for d, k in ((-.27, 0), (-.16, 1), (.16, 1), (.27, 0)):
            a = 2 * PI * (i + d) / n
            o.append(((r + k * tooth) * cos(a), (r + k * tooth) * sin(a)))
    m.prism(o[::-1], th, mat, y=y, axis="y", bev=0)


def coil(m, r0, r1, turns, y0, y1, th, mat, seg=20):
    """A clock spring: a flat ribbon wound up, open to the front"""
    n = int(turns * seg)
    vs, fs = [], []
    for i in range(n + 1):
        a, r = 2 * PI * i / seg, r0 + (r1 - r0) * i / n
        for q, y in ((r + th / 2, y0), (r + th / 2, y1 - .001), (r - th / 2, y1), (r - th / 2, y0)):
            vs.append((q * cos(a), y, q * sin(a)))
    for i in range(n):
        fs += [(i * 4 + 1 + j, i * 4 + 5 + j, i * 4 + 4 + j, i * 4 + j) for j in range(3)]
    m.faces(vs, fs, mat, soft=35)


def fluted(m, z0, z1, r0, r1, turns, mat, flutes=9, n=30, y=0., deep=.2):
    """A round bar with flutes that wind round it"""
    vs, fs, k = [], [], flutes * 2
    for i in range(n + 1):
        t = i / n
        r = r0 + (r1 - r0) * t
        for j in range(k):
            a = 2 * PI * (j / k + turns * t)
            q = r * (1 if j % 2 else 1 - deep)
            vs.append((q * cos(a), y + q * sin(a), z0 + (z1 - z0) * t))
    fs = [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(n) for j in range(k)]
    solid(m, vs, fs + [tuple(range(k)), tuple(range(n * k, n * k + k))], mat, 28)


DRUM, TILT = Vector((.088, .068, .125)), math.radians(34)


@fused("spiker+spiker", muzzle=[0, .045, .89], junk=[[0, -.03, .27], [.03, -.02, -.06], [-.034, .0, .4], [0, .012, .55]],
       mag=[.02, .08, .42], off=[.14, .06, .04], act=[.0, .19, -.1], turn=.06, line="#9fc4ff",
       flash=dict(kind="ring", col="#ffd98a", size=.62),
       fx=[dict(kind="spark", at=[0, .05, .8], when="fire", col="#ffe0a0", n=10), dict(kind="glow", at=[0, .1, .13], when="fire", col="#6fa0ff", n=6), dict(kind="spark", at=[0, .15, .125], when="fire", col="#bcd4ff", n=5), dict(kind="smoke", at=[0, .05, .82], when="fire", col="#dfe6f0", n=3)])
def double_spike_driver(g):
    b = g.body
    AY = .045
    # the frame: one gilt plate, pierced and drawn like a watch bridge
    F = line([(-.155, .012), (-.12, .04), (-.06, .046), (.0, .052), (.08, .072), (.17, .076), (.25, .07), (.33, .064), (.352, .03), (.33, .004), (.26, -.012), (.2, -.034), (.13, -.024), (.075, -.03), (.03, -.052), (-.02, -.054), (-.06, -.03), (-.12, -.014), (-.155, .012)], 2)[:-1]
    cut(b, GILT_S, lambda t: plate(t, F, .05, GILT_S, bev=0), lambda t: [t.cyl(-.05, .014, -.085, .0145, .1, GILT, n=11, axis="x"), t.cyl(-.05, .018, .285, .0165, .1, GILT, n=11, axis="x")], bev=.003)
    for s in (-1, 1):  # a blue inlay and screws of blued steel
        b.tube([(s * .0252, y, z) for z, y in line([(-.05, .03), (0, .034), (.05, .042)], 3)], .0022, HEAT, n=5)
        for z, y in ((-.055, .0), (.0, -.03), (.225, .052), (.225, -.004)):
            boss(b, s * .0245, y, z, [(.0068, 0), (.0062, .0032), (0, .0036)], HEAT, s, n=8)
    # barrel: blued steel with flutes that wind twice round it
    b.lathe(0, AY, .33, [(.02, 0), (.046, .001), (.05, .006), (.05, .02), (.044, .026), (.042, .034), (.046, .038), (.046, .046), (.036, .05)], GILT, n=16, axis="z")
    fluted(b, .375, .735, .04, .031, .75, HEAT, 8, 18, AY)
    b.lathe(0, AY, .535, [(.033, 0), (.041, .002), (.043, .007), (.041, .012), (.033, .014)], GILT, n=16, axis="z")
    # crown at the muzzle, with rubies
    b.lathe(0, AY, .722, [(.03, 0), (.041, .003), (.041, .012), (.035, .017), (.035, .026), (.047, .042), (.05, .058), (.045, .063), (.036, .058), (.024, .035), (0, .034)], GILT, n=16, axis="z")
    for i in range(6):
        a = (i + .5) * PI / 3
        b.ball(.0395 * sin(a), AY + .0395 * cos(a), .753, .0068, RUBY_L, sub=1)
    # the spike waits inside
    b.lathe(0, AY, .75, [(.014, 0), (.014, .05), (.018, .053), (.018, .06), (.0125, .066), (0, .135)], NICKEL, n=8, axis="z")
    # two spring drums, leaning on the frame like the halves of a roof
    for s in (-1, 1):
        n = Vector((s * cos(TILT), sin(TILT), 0))
        c = Vector((s * DRUM.x, DRUM.y, DRUM.z))
        with aim(b, c, c + n):
            b.lathe(0, 0, 0, [(.034, -.055), (.05, -.036), (.095, -.03), (.108, -.02)], NIGHT, n=20)
            gearwheel(b, .1105, 26, .008, GILT, -.021)
            b.lathe(0, 0, 0, [(.108, -.013), (.1125, -.009), (.1125, .01)], NIGHT, n=20)
            b.lathe(0, 0, 0, [(.112, .009), (.1135, .015), (.108, .0225), (.1015, .018), (.1, .012)], GILT, n=20)
            b.lathe(0, 0, 0, [(.1005, .014), (.0885, .009), (.0865, -.006)], IVORY, n=20)
            b.lathe(0, 0, 0, [(.0875, -.003), (0, -.004)], GILT_S, n=18)
            for i in range(12):
                a = i * PI / 6
                q = .0011 if i % 3 else .0024
                b.faces([(rr * sin(a) + e * q * cos(a), yy, rr * cos(a) - e * q * sin(a)) for rr, yy in ((.0905, .0105), (.0985, .0137)) for e in (-1, 1)], [(0, 1, 3, 2)], HEAT_D, double=True)
            # a three-armed bridge holds the arbor
            for i in range(3):
                a = i * 2 * PI / 3 + (.0 if s > 0 else PI)
                strap(b, [(q * sin(a), y, q * cos(a)) for q, y in ((.012, .024), (.035, .0235), (.07, .021), (.104, .0205))], keys((0, .02), (.45, .0085), (.8, .008), (1, .016)), .005, GILT, side=(cos(a), 0, -sin(a)), k=6)
                with b.at(.1035 * sin(a), .0222, .1035 * cos(a)):
                    b.lathe(0, 0, 0, [(.0052, 0), (.0052, .002), (0, .0028)], HEAT, n=8)
            b.lathe(0, 0, 0, [(.0, .02), (.0195, .02), (.0205, .0245), (.017, .0285), (.013, .029)], GILT, n=12)
            b.lathe(0, 0, 0, [(.0135, .0275), (.0105, .033), (.005, .0358), (0, .0365)], RUBY_L, n=14)
        w = g.part("spring" + "LR"[s < 0], c, dict(kind="step", axis=[round(q, 4) for q in n], angle=s * 2 * PI / 3, time=.55))
        with aim(w, (0, 0, 0), n):
            coil(w, .0815, .024, 4, -.006, .013, .0082, SPRING, 18)
            w.lathe(0, 0, 0, [(.021, -.006), (.021, .014), (.012, .018), (0, .018)], NICKEL, n=14)
    # ridge between the drums, with the pinion both turn
    b.box(0, .07, .125, .016, .078, .05, GILT_S, bev=.003)
    p = g.part("pinion", (0, .153, .125), dict(kind="step", axis="z", angle=-2 * PI / 3, time=.55))
    with p.at(rx=PI / 2):
        gearwheel(p, .0175, 10, .05, HEAT, -.025, .006)
        for q in (-.0275, .0245):
            p.lathe(0, q, 0, [(0, 0), (.0135, 0), (.0135, .003), (0, .003)], GILT, n=12)
    for z in (.092, .158):
        plate(b, [(z - .003, .13), (z + .003, .13), (z + .003, .168), (z - .003, .168)], .016, GILT, bev=.0015)
        jewel(b, 0, .1665, z, .0045)
    # balance behind it, ticking under its cock
    b.lathe(0, .046, -.035, [(.026, 0), (.026, .004), (.0, .006)], NIGHT, n=16)
    t = g.part("balance", (0, .062, -.035), dict(kind="tick", axis="y", angle=1.1, time=.25))
    t.torus(0, 0, 0, .034, .0038, GILT, n=20, k=5)
    for a in (0, PI / 2):
        t.box(0, -.0018, 0, .066, .0036, .0046, GILT, bev=0, ry=a)
    for i in range(6):
        a = (i + .5) * PI / 3
        t.cyl(.0365 * sin(a), 0, .0365 * cos(a), .003, .0065, HEAT, n=6, axis="y")
    t.tube([((.021 - .016 * i / 22) * cos(i * .8), .006, (.021 - .016 * i / 22) * sin(i * .8)) for i in range(23)], .0008, HEAT, n=3)
    t.cyl(0, -.014, 0, .003, .026, NICKEL, n=6)
    # the key that winds both at once: two open leaves
    b.lathe(0, .034, -.105, [(.02, 0), (.022, .006), (.017, .014), (.012, .018)], GILT, n=12)
    k = g.part("key", (0, .05, -.105), dict(kind="step", axis="y", angle=PI, time=.6))
    k.lathe(0, 0, 0, [(.0075, 0), (.0075, .018), (.0115, .022), (.0115, .028), (.007, .034), (.008, .052), (0, .056)], GILT, n=12)
    for s in (-1, 1):
        q = [(0, .046), (.018, .04), (.045, .034), (.068, .048), (.072, .075), (.052, .096), (.026, .09), (.008, .066)]
        k.tube([(0, y, s * z) for z, y in line(q + [q[0]], 2)[:-1]], .0058, GILT, n=5, closed=True)
        k.ball(0, .066, s * .046, .0125, RUBY_L, sub=1, s=(.6, 1, 1))
        k.rod((0, .066, s * .008), (0, .066, s * .034), .0032, GILT, 6)
    k.lathe(0, .068, 0, [(.004, 0), (.0105, .006), (.0105, .013), (0, .023)], GILT, n=8)
    # tail: the ring of a pocket watch
    b.lathe(0, .013, -.148, [(.02, .01), (.02, .0), (.015, -.006), (.015, -.014), (.02, -.02), (.018, -.028), (0, -.03)][::-1], GILT, n=16, axis="z")
    # both hands hold ruby enamel over engine turning
    def handle(z, y0, L, lean):
        with b.at(0, y0, z, rx=lean):
            b.lathe(0, -L, 0, [(0, -.012), (.013, -.01), (.0235, -.001), (.0245, .006), (.021, .012)], GILT, n=12)
            k = 16
            H = [(.0205, .01), (.022, .03), (.0185, .056), (.0205, .082), (.0195, L - .006)]
            vs = [(r * (1 if j % 2 else .935) * cos(2 * PI * j / k), -L + h, r * (1 if j % 2 else .935) * 1.12 * sin(2 * PI * j / k)) for r, h in H for j in range(k)]
            solid(b, vs, [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(4) for j in range(k)] + [tuple(range(k)), tuple(range(4 * k, 5 * k))], RUBY, 24)
            b.lathe(0, -.012, 0, [(.021, 0), (.0255, .003), (.0255, .012), (.021, .018)], GILT, n=12)
            jewel(b, 0, -L - .009, 0, .008, -Y)
    handle(-.004, -.045, .125, .1)
    handle(.34, -.018, .125, 0)
    b.lathe(0, -.024, .34, [(.022, 0), (.03, .01), (.03, .03)], GILT, n=12)
    trigger(b, .045, -.046, HEAT, GILT, z1=.105, low=-.108)
    q = g.loose("x_spike")
    fluted(q, -.26, .16, .036, .03, .9, HEAT, 7, 12)
    q.lathe(0, 0, .15, [(.034, 0), (.04, .008), (.034, .018), (.026, .03), (0, .17)], GILT, n=12, axis="z")
    q.lathe(0, 0, -.31, [(0, 0), (.03, .006), (.05, .02), (.05, .036), (.036, .056)], GILT, n=14, axis="z")
    q.ball(0, 0, -.31, .024, RUBY_L, sub=1)


# ------------------------------------------------------------------ Demolition
PINE = M("e3b467", .75, 0, vary=.2, scale=9, streak=.2, edge="f8dca4")
PINE_D = M("b57f3d", .8, 0, vary=.15, scale=9, edge="d6a666")
MINT = M("35b39c", .42, .1, edge="c4f3e6", wear=.45)
BARE = M("aeb9bf", .36, .55, edge="f2f7fa")
KRAFT = M("d5281e", .7, 0, edge="ff8b78", vary=.08)
KRAFT_D = M("9c1a16", .75, 0, edge="d85a4a")
LABEL = M("f7ecd0", .75, 0, edge="fffaf0")
STENC = M("26221f", .8, 0, edge="5a524c")
IRONB = M("363b42", .55, .3, edge="98a3ad", wear=.45)
BRQ = M("dba346", .34, .55, edge="ffe5a6")
FUSE = M("f0e2bd", .85, 0, edge="fffaf0", vary=.12)
TAPE = M("2b2c31", .8, 0, edge="6b6f78")
WIREY = M("ffd23c", .6, 0, edge="fff0b0")
SPARKO = Mat("ffd070", .4, glow=1.0, wear=0, dirt=0)


def charges(m, z0, z1, r, small=False):
    """Three paper charges round a steel stake, in two straps, with a fuse wound about them. Its middle is the line 0,0"""
    d = r * 1.1547
    N = 10 if small else 15
    for i in range(3):
        a = PI / 6 + i * 2 * PI / 3  # two below, one on top
        x, y = d * cos(a), -d * sin(a)
        m.lathe(x, y, z0, [(0, .004), (r * .62, .0), (r * .97, .004), (r, .012), (r, z1 - z0 - .012), (r * .97, z1 - z0 - .004), (r * .62, z1 - z0), (0, z1 - z0 - .004)], KRAFT, n=N, axis="z")
        m.lathe(x, y, z1 - .0015, [(r * .6, .0), (r * .56, .003), (0, .0035)], LABEL, n=N, axis="z")
        m.lathe(x, y, z0 + .0015, [(0, -.0035), (r * .56, -.003), (r * .6, 0)], LABEL, n=N, axis="z")
        if not small:
            zz = (z0 + z1) / 2
            m.lathe(x, y, zz - .032, [(r, 0), (r + .001, .0005), (r + .001, .0635), (r, .064)], LABEL, n=N, axis="z")
            for e in (-1, 1):
                m.lathe(x, y, zz + e * .025 - .002, [(r + .001, 0), (r + .0016, .0004), (r + .0016, .0036), (r + .001, .004)], STENC, n=N, axis="z")
    for z in ((z0 + .035, z1 - .035) if not small else (z0 + .06, z1 - .06)):  # a strap that lies snug round all three
        q = []
        for i in range(3):
            a = PI / 6 + i * 2 * PI / 3
            for e in (-1.02, -.5, 0, .5, 1.02):
                q.append((d * cos(a) + (r + .002) * cos(a + e), -d * sin(a) - (r + .002) * sin(a + e), z))
        q = q[::-1]
        n = len(q)
        c = Vector((0, 0, z))
        w = .0085
        vs = []
        for p in q:
            o = (Vector(p) - c).normalized() * .0032
            vs += [(p[0], p[1], z - w), (p[0] + o.x, p[1] + o.y, z - w), (p[0] + o.x, p[1] + o.y, z + w), (p[0], p[1], z + w)]
        solid(m, vs, [(i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) % n * 4 + (j + 1) % 4, (i + 1) % n * 4 + j) for i in range(n) for j in range(4)], IRONB, 40)


@fused("spiker+thumper", muzzle=[0, .098, .71], junk=[[.064, .0, .0], [.03, .015, .55], [-.064, -.01, -.06], [-.022, -.008, .24]],
       mag=[.02, .11, .4], off=[.16, .08, .04], act=[.0, .22, -.02], turn=.02, line="#ffb04a",
       flash=dict(kind="bloom", col="#ffb04a", size=.72),
       fx=[dict(kind="spark", at=[-.088, .17, .235], when="always", col="#ffd070", n=2), dict(kind="glow", at=[-.088, .17, .235], when="always", col="#ff9a30", n=2), dict(kind="smoke", at=[0, .1, .66], when="fire", col="#d8d0c4", n=8), dict(kind="spark", at=[0, .1, .6], when="fire", col="#ffd070", n=9)])
def demolition(g):
    b = g.body
    CYB = .098
    # the wrecking bar runs through everything: a chisel behind, a claw in front
    hexa = [(.0185 * cos(i * PI / 3), .0185 * sin(i * PI / 3)) for i in range(6)]
    def bar(path, mat, sc=None):
        side_loft(b, path, hexa, mat, sc, soft=30)
    G = line([(.58, .015), (.635, .015), (.69, .004), (.727, -.034), (.732, -.084), (.7, -.126), (.65, -.142)], 4)
    bar([(-.135, .015), (.08, .015), (.58, .015)], MINT)
    bar(G[:17], MINT, keys((0, 1), (1, 1.02)))
    # the claw: two tines that spread
    e = [(0, y, z) for z, y in G[15:]]
    for s in (-1, 1):
        q = [(s * x, p[1] + dy, p[2]) for p, x, dy in zip(e, (.006, .0062, .0068, .0082, .0105, .0135, .0165, .019, .021, .022), [0] * 10)]
        q.append((s * .0235, -.1405, .616))
        q.append((s * .024, -.134, .588))
        strap(b, q, keys((0, .016), (.4, .021), (1, .017)), keys((0, .032), (.45, .02), (1, .0035)), BARE, k=8, sq=.5)
    side_loft(b, [(G[14][0], G[14][1]), (G[15][0], G[15][1]), (G[16][0], G[16][1])], hexa, BARE, keys((0, 1.08), (1, 1.06)), soft=30)
    # its chisel end behind the box
    strap(b, [(0, .015, -.128), (0, .015, -.15), (0, .013, -.19), (0, .008, -.232), (0, .005, -.248)], keys((0, .032), (.3, .034), (1, .062)), keys((0, .033), (.4, .024), (1, .003)), BARE, k=8, sq=.5)
    strap(b, [(0, .015, -.127), (0, .015, -.146)], .0375, .0375, MINT, k=6, sq=1)
    # the blasting box: pine boards with finger joints and iron corners
    X0, Y0, Y1, Z0, Z1 = .058, -.046, .098, -.122, .112
    b.box(0, Y0 + .004, (Z0 + Z1) / 2, X0 * 2 - .006, Y1 - Y0 - .006, Z1 - Z0 - .006, PINE, bev=.002)
    for s in (-1, 1):
        for i in range(3):
            y = Y0 + .01 + i * .0425
            b.box(s * (X0 - .0035), y, (Z0 + Z1) / 2, .007, .041, Z1 - Z0 - .002, PINE, bev=.0016)
        for z in (Z0 + .0028, Z1 - .0028):
            for i in range(6):
                if i % 2:
                    b.box(s * (X0 - .003), Y0 + .012 + i * .0208, z, .0082, .0195, .0076, PINE_D, bev=0)
        for z, e2 in ((Z0, 1), (Z1, -1)):  # corner irons
            for y, h in ((Y0, .024), (Y1 - .026, .03)):
                b.box(s * (X0 - .0115), y, z + e2 * .0115, .03, h, .03, IRONB, bev=.0035)
                b.lathe(s * (X0 + .003), y + h / 2, z + e2 * .013, [(.0042, 0), (.0035, .002), (0, .0028)] if s > 0 else [(0, -.0028), (.0035, -.002), (.0042, 0)], BRQ, n=7, axis="x")
    b.box(0, Y0 - .004, (Z0 + Z1) / 2, .11, .01, .222, PINE_D, bev=.002)
    # lid
    b.box(0, Y1 - .002, (Z0 + Z1) / 2, X0 * 2 + .012, .011, Z1 - Z0 + .012, PINE_D, bev=.003)
    # a burst painted on the side, round a window on the magneto wheel
    for s in (-1, 1):
        o = []
        for i in range(20):
            a, rr = i * PI / 10, (.056, .036, .046, .036)[i % 4]
            o.append((-.005 + rr * 1.15 * cos(a), .026 + rr * sin(a)))
        b.prism(o, .0022, STENC, x=s * (X0 + .0002), axis="x", bev=0)
        boss(b, s * X0, .026, -.005, [(.0305, 0), (.031, .005), (.027, .0075), (.0235, .006), (.0225, .002)], BRQ, s, n=20)
        boss(b, s * X0, .026, -.005, [(.024, 0), (.024, .0018), (0, .0018)], STENC, s, n=16)
    m = g.part("magneto", (0, .026, -.005), dict(kind="spin", axis="x", idle=.12, fire=5))
    for s in (-1, 1):
        o = []
        for i in range(8):
            for da, rr in ((-.3, .0165), (-.16, .0215), (.16, .0215), (.3, .0165)):
                a = (i + da) * PI / 4
                o.append((rr * cos(a), rr * sin(a)))
        m.prism(o, .003, BRQ, x=s * (X0 + .0032), axis="x", bev=0)
        for i in range(3):
            a = i * 2 * PI / 3
            boss(m, s * (X0 + .004), .0105 * sin(a), .0105 * cos(a), [(.0036, 0), (.0036, .0012), (0, .0012)], STENC, s, n=7)
        boss(m, s * (X0 + .004), 0, 0, [(.0045, 0), (.004, .003), (0, .0038)], KRAFT, s, n=8)
    # gland of the plunger
    LY = Y1 + .009
    b.lathe(0, LY, -.02, [(.03, 0), (.031, .004), (.022, .008), (.0185, .024), (.0205, .028), (.0185, .033), (.0105, .033)], BRQ, n=18)
    for i in range(4):
        a = PI / 4 + i * PI / 2
        b.lathe(.0255 * sin(a), LY + .0045, -.02 + .0255 * cos(a), [(.0042, 0), (.0042, .004), (0, .005)], IRONB, n=6)
    # the plunger: a rack with a long wooden T
    p = g.part("plunger", (0, .24, -.02), dict(kind="slide", by=[0, -.082, 0], back=.75))
    p.cyl(0, -.15, 0, .0088, .148, BARE, n=10)
    for i in range(7):
        p.box(0, -.0925 + i * .0098, .0085, .0095, .0048, .006, BARE, bev=0)
    p.lathe(0, -.02, 0, [(.0095, -.008), (.015, -.004), (.0165, .008), (.02, .014), (.0205, .034), (.014, .042), (0, .043)], BRQ, n=14)
    L = [(-.107, .0), (-.105, .0115), (-.095, .0165), (-.07, .0175), (-.035, .0145), (0, .0165), (.035, .0145), (.07, .0175), (.095, .0165), (.105, .0115), (.107, 0)]
    p.lathe(0, 0, 0, [(r, z) for z, r in L], KRAFT, n=12, axis="z")
    for s in (-1, 1):
        p.lathe(0, 0, s * .084 - .004, [(.0175, 0), (.0187, .0015), (.0187, .0065), (.0175, .008)], BRQ, n=12, axis="z")
    # two binding posts with wing nuts, and the wires that go to the charges
    for s in (-1, 1):
        x, z = s * .034, .078
        b.lathe(x, LY, z, [(.013, 0), (.013, .004), (.0065, .006), (.0065, .017), (.0095, .018), (.0095, .025), (0, .031)], BRQ, n=10)
        b.box(x, LY + .017, z, .03, .009, .0035, BRQ, bev=.001, ry=.5)
        b.tube(curve([(x, LY + .01, z + .008), (x + s * .008, LY + .03, z + .04), (x + s * .004, LY + .03, .15), (s * .012, CYB + .042, .171)], 4), .0032, WIREY if s > 0 else TAPE, n=5)
        b.lathe(s * .012, CYB + .042, .162, [(.0036, 0), (.0052, .001), (.0052, .009), (0, .01)], BRQ, n=7, axis="z")
    # saddles that hold the bundle
    for z in (.185, .45):
        cut(b, MINT, lambda t: t.prism([(-.022, -.0), (.022, 0), (.052, .044), (.069, .062), (.066, .072), (-.066, .072), (-.069, .062), (-.052, .044)], .024, MINT, z=z, axis="z", bev=0), lambda t: [t.cyl(sx * .0345, CYB - .02, z - .03, .0355, .06, MINT, n=16, axis="z") for sx in (-1, 1)] + [t.box(0, .068, z, .07, .03, .06, MINT, bev=0)], bev=.002)
        b.lathe(0, .015, z - .016, [(.0195, 0), (.024, .003), (.024, .029), (.0195, .032)], IRONB, n=14, axis="z")
    # the charges, their stake and the fuse
    c = g.part("charges", (0, CYB, 0), dict(kind="slide", by=[0, 0, .14], back=.7, also=dict(kind="drop", by=[0, .09, .1])))
    charges(c, .172, .468, .0335)
    c.lathe(0, 0, .46, [(.0115, 0), (.0115, .07), (.0185, .076), (.02, .084), (.0165, .094), (0, .2)], BARE, n=8, axis="z")
    # fuse: twice round, and a tail that hisses
    q = []
    for i in range(43):
        a = PI / 2 + i / 42 * 4 * PI
        w = .0335 * 1.1547 * cos(((a - PI / 2 + PI / 3) % (2 * PI / 3)) - PI / 3)
        rr = w + math.sqrt(max(0, .0335 ** 2 - (.0335 * 1.1547) ** 2 + w * w)) + .0062
        q.append((-rr * cos(a), rr * sin(a), .27 - i * .00081))
    c.tube(q, .0052, FUSE, n=4)
    c.tube(curve([(0, .0782, .236), (-.022, .081, .236), (-.05, .089, .232), (-.071, .081, .232), (-.087, .074, .236)], 4), .005, FUSE, n=6)
    c.ball(-.089, .073, .236, .0085, SPARKO, sub=1)
    # hands: black tape on the front pin, black slabs on the grip
    b.lathe(0, -.145, .34, [(0, -.004), (.014, -.003), (.0215, .003), (.0215, .012), (.017, .017)], MINT, n=14)
    b.lathe(0, -.13, .34, [(.0185, .0), (.0205, .006)] + [(.0205 - .0022 * (i % 2), .012 + i * .0085) for i in range(10)] + [(.0185, .1)], TAPE, n=14)
    b.lathe(0, -.032, .34, [(.0185, 0), (.025, .004), (.027, .02), (.027, .058), (.0195, .064)], MINT, n=14)
    P = line([(-.024, -.05), (.024, -.05), (.0215, -.085), (.015, -.12), (.016, -.165), (.008, -.178), (-.024, -.17), (-.033, -.158), (-.028, -.12), (-.025, -.085)], 2)
    plate(b, P, .017, BARE, bev=.002)
    for s in (-1, 1):
        plate(b, [(z * .9 - .0006, -.114 + (y + .114) * .93) for z, y in P], .0105, TAPE, x=s * .0135, bev=.004)
        for y, z in ((-.072, -.001), (-.112, -.007), (-.15, -.011)):
            boss(b, s * .018, y, z, [(.0045, 0), (.004, .0014), (0, .002)], BRQ, s, n=8)
    trigger(b, .046, -.046, KRAFT, IRONB, z1=.106, low=-.108)
    x = g.loose("x_spike")
    charges(x, -.27, .06, .05, True)
    x.lathe(0, 0, .05, [(.018, 0), (.018, .07), (.032, .08), (.032, .095), (0, .27)], BARE, n=8, axis="z")
    x.ball(0, .05, -.29, .026, SPARKO, sub=1)
