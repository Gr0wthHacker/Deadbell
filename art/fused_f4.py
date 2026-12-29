"""Fused guns, sheet f4: five machines that sew. Each one is held like a crank machine, and sends out a small one of its own kind that works by itself.

mains_lead: a giant three-pin plug with an electricity meter on its back
hot_iron: a charcoal iron with hearts in its sides, on a trivet
cold_shoulder: a tailor's dummy in a fur collar, blowing ice from one raised sleeve
night_shift: an alarm clock in the lap of a crescent moon, fed from a time card
long_stitch: a boxwood rule, a tape case and a great safety pin

The small machine stands on x_treadle, its head turns on that at height .79. The wheel sits at 0, .285, -.3225 of the head and turns about Z, the needle at 0, .1725, .243."""
from fuse_lib import *

WHEEL, NEEDLE = (0, .285, -.3225), (0, .1725, .243)


def lz(m, z, prof, mat, x=0, y=0, n=20, soft=None):
    """Turned on a lathe with its axle along the barrel: prof = [(radius, how far ahead of z)...]"""
    m.lathe(x, y, z, prof, mat, n=n, axis="z", soft=soft)


def lobes(n, k, d, per=4):
    """A round section with n soft ribs, d deep"""
    N = n * per
    return [((1 - d * (.5 + .5 * cos(n * 2 * PI * i / N)) ** k) * cos(2 * PI * i / N), (1 - d * (.5 + .5 * cos(n * 2 * PI * i / N)) ** k) * sin(2 * PI * i / N)) for i in range(N)]


def ribbed(m, st, n, mat, x=0, y=0, per=4, k=1.5):
    """A turned body along the barrel whose sides rise into n soft ribs and sink back: st = [(z, radius, depth of the ribs)...]"""
    N = n * per
    vs = [(x + r * q[0], y + r * q[1], z) for z, r, d in st for q in lobes(n, k, d, per)]
    fs = [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(len(st) - 1) for j in range(N)]
    solid(m, vs, fs + [tuple(range(N)), tuple(range((len(st) - 1) * N, len(st) * N))], mat, 60)


def flex(m, pts, R, r, mats, turns, n=5, per=7):
    """Twisted cable: two cores laid round each other along a smooth line"""
    P = [Vector(p) for p in pts]
    N = len(P)
    for q, mt in enumerate(mats):
        out, u = [], None
        for i, p in enumerate(P):
            t = (P[min(N - 1, i + 1)] - P[max(0, i - 1)]).normalized()
            if u is None:
                u = t.cross(Vector((1, 0, .01)) if abs(t.x) < .9 else Vector((0, 1, 0))).normalized()
            u = (u - t * u.dot(t)).normalized()
            w, a = t.cross(u), 2 * PI * (turns * i / (N - 1) + q / len(mats))
            out.append(p + (u * cos(a) + w * sin(a)) * R)
        m.tube(out, r, mt, n=n)


# ---------------------------------------------------------------- Mains Lead
BAKE = M("7b3a1f", .26, .05, edge="c87a48", vary=.12, scale=7)
BAKE_D = M("4a2316", .34, .05, edge="8f5433")
IVORY = M("f1e2ba", .3, 0, edge="fff8e0", vary=.03)
PIN = M("dba648", .28, .55, edge="fff0b4")
ALU = M("d3d9dc", .3, .5, edge="ffffff")
LAMP = Mat("58f08c", .2, 0, glow=.9, wear=0, dirt=0)
LAMP_D = M("1f8a55", .3, 0, edge="8ff0bc")
REDM = M("d0392b", .4, 0)
AXM = .078


def meter_disc(m, R, t, axis="y", n=24):
    """The aluminum disk of a power meter: holes round it, a red mark on the rim"""
    m.lathe(0, 0, 0, [(R * .16, -t * 2), (R * .16, -t), (R - t, -t), (R, 0), (R - t, t), (R * .3, t), (R * .22, t * 3), (0, t * 3.4)], ALU, n=n, axis=axis)
    for i in range(6):
        a = i * PI / 3 + .3
        u, v = R * .62 * cos(a), R * .62 * sin(a)
        (m.cyl(u, t * .5, v, R * .15, t * .8, HOLE, n=8) if axis == "y" else m.cyl(u, v, -t * 1.3, R * .15, t * 2.6, HOLE, n=8, axis="z"))
    if axis == "y":
        m.box(R * .84, -t * .2, 0, R * .3, t * 1.5, R * .2, REDM, bev=0)
    else:
        m.box(R * .84, -R * .1, 0, R * .3, R * .2, t * 2.8, REDM, bev=0)


@fused("arcrod+treadle", muzzle=[0, AXM, .4], L=dict(p=[.045, -.048, .112]), mag=[.05, .222, .105], off=[.13, .06, .02], act=[.115, .075, -.02], turn=.0, back=[.16, .075, -.07],
       junk=[[.055, .12, -.09], [-.075, .09, .0], [-.055, .12, -.09], [-.09, .04, .05]], flash=dict(kind="star", col="#b8ffd0", size=.5), line="#8dffb4",
       fx=[dict(kind="arc", at=[0, AXM + .062, .36], to=[.056, AXM - .045, .34], when="always", col="#a8ffd0", n=2), dict(kind="arc", at=[-.056, AXM - .045, .34], to=[0, AXM + .062, .36], when="fire", col="#d8fff0", n=5),
           dict(kind="glow", at=[0, .315, -.01], when="always", col="#58f08c", n=3), dict(kind="spark", at=[.09, AXM, -.03], when="reload", col="#ffe9a0", n=5)])
def mains_lead(g):
    b = g.body
    # the plug: a bell of polished bakelite, fluted where fingers would pull it
    ribbed(b, [(-.155, .036, 0), (-.15, .043, 0), (-.138, .045, 0), (-.13, .041, 0), (-.118, .041, 0), (-.11, .05, 0), (-.07, .0545, 0), (-.03, .0585, .01), (.0, .064, .05), (.025, .0735, .1), (.05, .087, .125), (.075, .103, .12), (.097, .117, .08), (.115, .1245, .03), (.128, .1265, 0)], 14, BAKE, y=AXM, per=3)
    lz(b, 0, [(.12, .126), (.133, .128), (.137, .134), (.137, .158), (.133, .165), (.122, .167)], BAKE, y=AXM, n=36)
    # the cream face the pins stand in
    lz(b, 0, [(.127, .16), (.127, .176), (.122, .183), (.09, .187), (.05, .188), (.046, .185), (.03, .185), (0, .185)], IVORY, y=AXM, n=36)
    PINS = [(0, .064, .0185, .155), (.056, -.045, .0155, .128), (-.056, -.045, .0155, .128)]
    for x, y, r, L in PINS:
        lz(b, .18, [(r * 1.75, 0), (r * 1.75, .008), (r * 1.4, .012), (r, .012)], PIN, x=x, y=AXM + y, n=16)
        cut(b, PIN, lambda t: lz(t, .18, [(0, .01), (r, .01), (r, L - .012), (r * .86, L - .003), (r * .5, L), (0, L)], PIN, x=x, y=AXM + y, n=14), lambda t: t.box(x, AXM + y - .04, .18 + L * .8, .0045, .08, L * .5, PIN, bev=0), bev=0)
    for a in (-90, 32, 148):
        a = math.radians(a)
        screw(b, (.098 * cos(a), AXM + .098 * sin(a), .1855), (0, 0, 1), .0075, PIN)
    # the grip: cream porcelain in rings on a bakelite neck
    loft(b, [(0, .03, .008, .03, .04), (0, .0, .004, .024, .032), (0, -.028, -.002, .021, .027)], BAKE, n=16, step=4)
    P = [(.022, .0), (.0245, .004)]
    for k in range(6):
        y = .006 + k * .0216
        P += [(.0205, y), (.025, y + .006), (.025, y + .0135), (.0205, y + .0195)]
    with b.at(0, -.16, -.03, rx=.2):
        b.stack.append(b.stack[-1] @ Matrix.Diagonal((.92, 1, 1.2, 1)))
        b.lathe(0, 0, 0, P[2:], IVORY, n=16, soft=60)
        b.lathe(0, 0, 0, [(0, -.017), (.02, -.017), (.0265, -.012), (.0275, -.004), (.0255, .006), (.0, .006)], BAKE, n=16)
        b.stack.pop()
    trigger(b, z=.043, y=-.012, mat=PIN, guard=BAKE_D, z1=.1, low=-.07)
    # the meter on its back: a green enamel drum with a register, and a cage of brass over the disk
    lz_ = b.lathe
    lz_(0, .118, -.005, [(.05, 0), (.056, .022), (.074, .032), (.076, .038), (.076, .068), (.072, .074), (.066, .076), (0, .076)], LAMP_D, n=28)
    b.torus(0, .1935, -.005, .0725, .0042, PIN, n=24, k=5)
    for i in range(3):
        a = i * PI / 3 + PI / 6
        b.tube([(.0725 * cos(t) * cos(a), .1935 + .078 * sin(t), -.005 + .0725 * cos(t) * sin(a)) for t in [PI * k / 10 for k in range(11)]], .0032, PIN, n=5)
    b.lathe(0, .27, -.005, [(.012, 0), (.014, .003), (.014, .009), (.009, .012), (.009, .016)], PIN, n=12)
    b.lathe(0, .285, -.005, [(.009, 0), (.0145, .006), (.0165, .014), (.014, .023), (.008, .029), (0, .031)], LAMP, n=14)
    b.rod((0, .19, -.005), (0, .272, -.005), .003, PIN, 6)

    def register(s):
        # four little dials in a window on either side
        with b.at(s * .0745, .173, -.005, rz=-s * PI / 2):
            b.box(0, -.002, 0, .026, .0045, .074, PIN, bev=.0015)
            for k in range(3):
                b.cyl(0, .001, -.0235 + k * .0235, .0095, .0024, IVORY, n=12)
                a = 1.1 + 2.1 * k
                b.beam((0, .0036, -.0235 + k * .0235), (.0075 * cos(a), .0036, -.0235 + k * .0235 + .0075 * sin(a)), .0018, .0012, INK, bev=0)
    mirror(register)
    d = g.part("disk", (0, .222, -.005), dict(kind="spin", axis="y", idle=.35, fire=5))
    meter_disc(d, .064, .0022, n=26)
    d.cyl(0, -.026, 0, .006, .052, PIN, n=8)
    # the lead leaves the neck, throws a loop and goes into the back of the meter
    flex(b, curve([(0, AXM, -.15), (0, AXM - .004, -.19), (0, AXM + .02, -.232), (0, AXM + .072, -.236), (0, AXM + .1, -.19), (0, .164, -.13), (0, .158, -.07)], 6), .0085, .0095, (BAKE_D, IVORY), 6.2)
    lz(b, -.095, [(.0195, 0), (.0195, .012), (.016, .016), (.016, .028)], PIN, y=.16, n=14)
    # a knife switch on the holder's side: slate, two jaws, a copper blade
    with b.at(.054, AXM - .002, -.05):
        b.box(.006, -.024, 0, .016, .048, .105, IVORY, bev=.003)
        for z in (-.038, .034):
            b.box(.02, -.014, z, .02, .006, .013, PIN, bev=.001)
            b.box(.02, .008, z, .02, .006, .013, PIN, bev=.001)
        for z in (-.047, .047):
            screw(b, (.014, .017 if z > 0 else -.017, z), (1, 0, 0), .004, PIN)
    k = g.part("knife", (.076, AXM - .002, -.088), dict(kind="open", axis="y", angle=.95, when="reload"))
    for y in (-.0045, .013):
        k.box(0, y - .004 - .0015, .042, .012, .003, .1, COPPER, bev=.0008)
    k.cyl(0, -.017, 0, .0052, .034, PIN, n=8)
    k.box(0, -.013, .092, .014, .026, .01, COPPER, bev=.002)
    with k.at(.001, 0, .094, ry=.5):
        lz(k, 0, [(.007, 0), (.009, .004), (.0075, .012), (.011, .026), (.0125, .036), (.009, .045), (0, .047)], BAKE_D, n=12)
    # the fuse across the shoulder of the plug, in two clips
    for x in (-.03, .03):
        b.box(x, .182, .105, .012, .026, .02, PIN, bev=.002)
        for s in (-1, 1):
            b.box(x, .205, .105 + s * .0155, .011, .026, .003, PIN, bev=.001, rx=-s * .12)
    f = g.part("fuse", (0, .222, .105), dict(kind="drop", by=[.13, .06, .02]))
    with f.at(-.052, 0, 0, rz=-PI / 2):
        f.lathe(0, 0, 0, [(0, 0), (.012, 0), (.0145, .003), (.0145, .026), (.012, .027), (.012, .034), (.0165, .042), (.0165, .062), (.012, .07), (.012, .077), (.0145, .078), (.0145, .101), (.012, .104), (0, .104)], [PIN, IVORY][1], n=14)
        for h in (.0, .08):
            f.lathe(0, h, 0, [(.0126, -.001), (.0156, .002), (.0156, .022), (.0126, .025)], PIN, n=14)
    # the needle between the pins, on its bar
    lz(b, .18, [(.021, 0), (.021, .012), (.016, .018), (.0115, .018)], PIN, y=AXM, n=14)
    q = g.part("needle", (0, AXM, .2), dict(kind="slide", by=[0, 0, .05], back=.09))
    lz(q, -.02, [(.0095, 0), (.0095, .07), (.007, .075), (.0045, .077), (.0045, .125), (.0, .15)], NICKEL, n=10)
    q.box(0, -.006, .034, .026, .012, .012, PIN, bev=.002)

    # in the street: a ceiling rose with sockets on four legs of cable, each ending in a rubber foot
    t = g.loose("x_treadle")
    t.lathe(0, .58, 0, [(.1, 0), (.19, .012), (.225, .04), (.225, .07), (.2, .1), (.15, .115), (.12, .118), (0, .118)], IVORY, n=11)
    t.lathe(0, .69, 0, [(.125, 0), (.125, .035), (.1, .045), (.055, .055), (.045, .075), (.05, .1), (0, .102)], BAKE, n=9)
    for i in range(4):
        a = PI / 4 + i * PI / 2
        c, s = cos(a), sin(a)
        with t.at(.222 * cos(i * PI / 2), .635, .222 * sin(i * PI / 2), ry=PI / 2 - i * PI / 2):
            lz(t, -.02, [(.036, 0), (.036, .026), (.026, .03), (0, .024)], BAKE, n=7)
            for x in (-.011, .011):
                t.box(x, -.006, .008, .011, .011, .004, HOLE, bev=0)
        t.tube(curve([(c * .1, .6, s * .1), (c * .2, .5, s * .2), (c * .19, .3, s * .19), (c * .27, .1, s * .27), (c * .33, .045, s * .33)], 2)[::2] + [(c * .33, .045, s * .33)], .021, BAKE_D, n=4)
        t.lathe(c * .19, .285, s * .19, [(.02, 0), (.034, .008), (.034, .022), (.02, .03)], IVORY, n=6)
        t.lathe(c * .33, 0, s * .33, [(.05, 0), (.055, .015), (.045, .045), (.024, .07)], BAKE, n=6)
    h = g.loose("x_tread_head")
    AY = .19
    lz(h, 0, [(0, -.27), (.05, -.27), (.06, -.25), (.055, -.2), (.075, -.13), (.105, -.05), (.14, .03), (.155, .06), (.16, .075), (.16, .105), (.15, .112)], BAKE, y=AY, n=14)
    lz(h, 0, [(.148, .108), (.148, .128), (.138, .136), (0, .138)], IVORY, y=AY, n=14)
    for x, y, r, L in ((0, .082, .026, .2), (.075, -.055, .022, .17), (-.075, -.055, .022, .17)):
        lz(h, .13, [(r * 1.6, 0), (r * 1.6, .012), (r, .014), (r, L - .015), (r * .6, L), (0, L)], PIN, x=x, y=AY + y, n=7)
    lz(h, 0, [(.0, -.305), (.135, -.305), (.142, -.295), (.142, -.225), (.125, -.21), (0, -.21)], LAMP_D, y=WHEEL[1], n=14)
    h.torus(0, WHEEL[1], -.3, .14, .009, PIN, n=16, k=3, axis="z")
    h.lathe(0, .42, -.255, [(.024, 0), (.024, .02), (.03, .035), (.032, .05), (.02, .07), (0, .076)], LAMP, n=7)
    h.lathe(0, 0, 0, [(.06, 0), (.055, .03), (.04, .06)], BAKE_D, n=12)
    lz(h, .13, [(.03, 0), (.03, .02), (.016, .03), (.016, .1), (0, .1)], PIN, y=NEEDLE[1] + .03, n=8)
    w = g.loose("x_tread_wheel")
    meter_disc(w, .125, .006, axis="z", n=18)
    lz(w, -.05, [(0, 0), (.014, 0), (.014, .045)], BAKE_D, x=.08, n=7)
    e = g.loose("x_tread_needle")
    e.cyl(0, -.02, 0, .013, .09, NICKEL, n=8)
    e.box(0, -.03, 0, .045, .03, .03, PIN, bev=.004)
    e.cyl(0, -.12, 0, .002, .092, Mat("d8ffe8", .15, .4, glow=.5, wear=0, dirt=0), n=6, r2=.009)


# ---------------------------------------------------------------- Hot Iron
TOMATO = M("d8361f", .3, .1, edge="ff8a5c", vary=.06)
TOMATO_D = M("8f1f14", .4, .1, edge="d8553a")
MIRROR = M("cdd6da", .22, .5, edge="ffffff", vary=.03)
BEECH = M("e8bd84", .45, 0, edge="fbe0b4", vary=.16, scale=10, streak=.25)
EMBER = Mat("ff8a24", .5, 0, glow=1., wear=0, dirt=0, vary=.3, scale=30)
THREAD = M("fff3dc", .8, 0)


def prow(z0, z1, w, k=13):
    """Outline of a flat iron seen from above, from the tip round by the left: [(x, z)...]. Broad behind, pointed ahead"""
    side = []
    for i in range(1, k):
        u = 1 - i / (k - 1) + .1 * sin(2 * PI * i / (k - 1))
        f = (1 - max(0, u) ** 2.1) ** .86 * (1 - (1 - min(1, u / .14)) ** 3) ** .4 if u > 0 else .6
        side.append((w * f, z0 + (z1 - z0) * u))
    return [(0, z1)] + side + [(-x, z) for x, z in side[::-1]]


def boat(m, layers, mat, k=13, soft=40):
    """Outlines of an iron stacked on each other: layers = [(height, half width, back, tip, how much lower it lies per meter ahead)...]"""
    R = [[(x, y - (q[0] if q else 0) * (z - z0), z) for x, z in prow(z0, z1, w, k)] for y, w, z0, z1, *q in layers]
    N = len(R[0])
    fs = [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(len(R) - 1) for j in range(N)]
    solid(m, [p for r in R for p in r], fs + [tuple(range(N)), tuple(range((len(R) - 1) * N, len(R) * N))], mat, soft)


def heart(s, n=14):
    return [(s * sin(t) ** 3, s * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 16) for t in [-2 * PI * i / n for i in range(n)]]


def on_side(z, layer, k=60):
    """Where the side of an outline is at z, and which way it faces: x, turn about Y"""
    y, w, z0, z1 = layer[:4]
    P = prow(z0, z1, w, k)[1:k]
    i = min(range(1, len(P) - 1), key=lambda i: abs(P[i][1] - z))
    dx, dz = P[i + 1][0] - P[i - 1][0], P[i + 1][1] - P[i - 1][1]
    return P[i][0], math.atan2(-dz, dx)


def handwheel(m, R, r, mat, hub, n=18, spokes=5, ax="z"):
    """The wheel at the end of a sewing machine, its axle along the barrel"""
    m.torus(0, 0, 0, R, r, mat, n=n, k=6, axis=ax)
    for i in range(spokes):
        a, c = i * 2 * PI / spokes, (i + .55) * 2 * PI / spokes
        m.tube(curve([(R * .15 * cos(a), R * .15 * sin(a), 0), (R * .6 * cos(a + .12), R * .6 * sin(a + .12), 0), (R * cos(c - .3), R * sin(c - .3), 0)], 2), r * .62, mat, n=5)
    lz(m, 0, [(0, -r * 1.8), (R * .2, -r * 1.8), (R * .26, -r), (R * .26, r), (R * .18, r * 1.8), (0, r * 1.8)], hub, n=12)


SOLE = [(-.198, .097, -.125, .375), (-.194, .105, -.132, .392), (-.169, .105, -.132, .392), (-.163, .1, -.127, .38)]
HULL = [(-.166, .088, -.118, .345), (-.158, .09, -.12, .35), (-.112, .084, -.114, .33, .06), (-.09, .074, -.105, .3, .12), (-.076, .055, -.088, .26, .15), (-.07, .03, -.06, .2, .16)]
LINE = [(-.1125, .0835, -.1135, .329, .06), (-.111, .0862, -.116, .333, .06), (-.107, .0852, -.115, .331, .065), (-.1055, .08, -.111, .32, .065)]


@fused("burner+treadle", muzzle=[0, -.145, .47], R=dict(p=[0, .002, -.005], n=[.9, -.2, .1], d=[0, -.62, .78]), L=dict(p=[.13, -.228, .108], n=[-.18, .98, .05], d=[-.74, -.1, .66]), mag=[.03, -.07, .235], off=[.08, .14, .03], act=[.055, -.115, -.15],
       junk=[[-.094, -.13, .06], [-.094, -.13, -.06], [.094, -.13, -.06]], flash=dict(kind="bloom", col="#ff9a3c", size=.55), line="#ff8a3a",
       fx=[dict(kind="steam", at=[0, -.145, .46], when="always", col="#fff4e8", n=2), dict(kind="steam", at=[0, -.145, .46], when="fire", col="#ffffff", n=6), dict(kind="ember", at=[.09, -.14, .12], when="fire", col="#ffb060", n=4),
           dict(kind="glow", at=[0, -.13, .12], when="always", col="#ff7a2a", n=3), dict(kind="flame", at=[0, -.09, .235], when="reload", col="#ffa040", n=3)])
def hot_iron(g):
    b = g.body
    boat(b, SOLE, MIRROR, 14)
    boat(b, HULL, TOMATO, 14)
    boat(b, LINE, CREAM, 14)
    # hearts cut in the hull, the coals behind them
    def hearts(s):
        for z, r in ((-.055, .0205), (.022, .0205), (.099, .02), (.172, .0185), (.238, .016)):
            x, a = on_side(z, HULL[1])
            with b.at(s * (x - .0025), -.139, z, ry=s * a, rx=-.1):
                b.prism(heart(r * 1.2), .006, MIRROR, bev=.0015)
                b.prism(heart(r * .9, 12), .0085, EMBER, bev=0)
    mirror(hearts)
    # the handle: one bow of nickel, a beech roll on it
    P = curve([(0, -.1, .158), (0, -.06, .176), (0, -.016, .16), (0, .0, .108), (0, .002, .0), (0, -.001, -.07), (0, -.022, -.112), (0, -.058, -.112), (0, -.088, -.09)], 4)
    strap(b, P, lambda t: .036 - .02 * math.sin(PI * t) ** .5, lambda t: .013, MIRROR, k=8)
    lz(b, 0, [(.0, -.078), (.013, -.078), (.0165, -.072), (.0165, -.066), (.0145, -.062), (.019, -.045), (.0215, -.015), (.0205, .015), (.0215, .04), (.0185, .068), (.015, .082), (.0175, .087), (.0175, .093), (.013, .098), (0, .098)], BEECH, y=.001, n=16)
    # the reel of thread on top of the bow, its thread runs down to the needle
    with aim(b, (0, -.004, .148), (0, .06, .166)):
        b.lathe(0, 0, 0, [(.009, .0), (.009, .006), (.019, .007), (.019, .012), (.012, .016), (.012, .018)], BEECH, n=12)
        b.lathe(0, 0, 0, [(.0165, .014), (.0175, .02), (.0175, .038), (.0165, .044)], TOMATO_D, n=12)
        b.lathe(0, 0, 0, [(.012, .042), (.019, .046), (.019, .051), (.006, .053), (.006, .06), (0, .062)], BEECH, n=12)
    b.tube([(.0, .02, .172), (0, -.02, .23), (0, -.06, .3), (0, -.088, .335)], .0016, TOMATO_D, n=4)
    # the needle bar stands in the prow
    b.lathe(0, -.17, .345, [(.022, 0), (.022, .035), (.018, .044), (.0145, .05), (.0145, .078), (.0175, .082), (.0175, .09), (.012, .094), (0, .094)], MIRROR, n=14)
    q = g.part("needle", (0, -.075, .345), dict(kind="slide", by=[0, -.03, 0], back=.07))
    q.lathe(0, 0, 0, [(.0075, -.03), (.0075, .024), (.011, .026), (.011, .036), (.006, .04), (0, .04)], BRASS, n=10)
    q.lathe(0, -.145, 0, [(0, 0), (.0035, .02), (.004, .06)], STEEL, n=6)
    # steam leaves by the tip
    lz(b, .36, [(.019, 0), (.0205, .012), (.0205, .024), (.015, .03), (.013, .055), (.0165, .068), (.0205, .084), (.0205, .09), (.0165, .091), (.0115, .07)], BRASS, y=-.145, n=14)
    lz(b, .428, [(.0125, 0), (0, .001)], EMBER, y=-.145, n=10)
    # the hatch over the coals, hinged at its front end
    for x in (-.012, .012):
        b.cyl(x - .006, -.1265, .288, .007, .012, MIRROR, n=8, axis="x")
    h = g.part("hatch", (0, -.1235, .288), dict(kind="open", axis="x", angle=1.35, when="reload"))
    with h.at(0, 0, 0, rx=.155):
        boat(h, [(-.004, .036, -.105, .004), (.004, .038, -.107, .006), (.009, .034, -.103, .002), (.012, .022, -.09, -.012)], MIRROR, 8)
        h.lathe(0, .011, -.066, [(.007, 0), (.0065, .006), (.0115, .012), (.013, .019), (.009, .026), (0, .028)], BEECH, n=12)
    c = g.part("coal", (0, -.136, .235), dict(kind="drop", by=[.05, .15, .02]))
    c.box(0, -.016, 0, .042, .024, .064, EMBER, bev=.006)
    c.tube(curve([(0, .006, -.022), (0, .018, -.018), (0, .021, 0), (0, .018, .018), (0, .006, .022)], 2), .003, STEEL_D, n=5)
    boat(b, [(-.12, .031, .186, .288, .155), (-.111, .031, .186, .288, .155)], HOLE, 8)
    # the wheel at the back, as on a sewing machine
    lz(b, -.105, [(.03, .0), (.034, -.012), (.03, -.02), (.014, -.022), (.014, -.03)], MIRROR, y=-.118, n=16)
    w = g.part("wheel", (0, -.118, -.146), dict(kind="spin", axis="z", idle=.25, fire=4))
    handwheel(w, .062, .008, TOMATO_D, BRASS, n=20)
    lz(w, -.034, [(0, 0), (.0075, .002), (.0085, .012), (.005, .02), (.005, .03)], BEECH, x=.044, n=8)
    # the trivet it rests on: hearts again, three curled feet, and a wooden handle at the side for the other hand
    t = g.part("trivet", (0, -.209, -.128), dict(kind="open", axis="x", angle=.3, when="reload"))
    cut(t, BRASS, lambda t: boat(t, [(-.004, .1, .0, .505), (.004, .1, .0, .505)], BRASS, 14),
        lambda t: [t.prism([(x + X0, z + Z0) for x, z in heart(r, 14)], .03, BRASS, y=-.015, axis="y", bev=0) for X0, Z0, r in ((-.046, .075, .038), (.046, .075, .038), (-.045, .17, .036), (.045, .17, .036), (0, .245, .031), (0, .33, .036), (0, .41, .024))] + [t.cyl(0, -.015, .473, .0105, .03, BRASS, n=10)], bev=.0015)
    for x, z in ((-.082, .035), (.082, .035), (0, .49)):
        s = 1 if x > 0 else -1 if x < 0 else 0
        t.tube(curve([(x, -.002, z), (x + s * .008, -.02, z + (0 if s else .008)), (x + s * .022, -.03, z + (0 if s else .022)), (x + s * .03, -.022, z + (0 if s else .03)), (x + s * .024, -.015, z + (0 if s else .024))], 2), .0055, BRASS, n=6)
    t.cyl(-.03, .0, .0, .008, .06, BRASS, n=8, axis="x")
    with aim(t, (.085, -.004, .19), (.175, -.03, .275)):
        t.lathe(0, 0, 0, [(.009, -.006), (.009, .006), (.013, .008), (.013, .014), (.0125, .018), (.0185, .034), (.0205, .058), (.018, .084), (.0205, .1), (.016, .112), (0, .116)], BEECH, n=14)

    # in the street: an ironing board on crossed legs, and an iron that slides about on it by itself
    t = g.loose("x_treadle")
    boat(t, [(.69, .17, -.42, .46), (.7, .2, -.45, .5), (.735, .205, -.455, .505), (.755, .19, -.44, .485), (.762, .15, -.4, .43)], CREAM, 10)
    boat(t, [(.708, .206, -.458, .51), (.722, .208, -.46, .512)], TOMATO, 10)
    for s in (-1, 1):
        t.tube([(s * .1, .7, .26), (s * .16, .02, -.32)], .021, BEECH, n=6)
        t.tube([(s * .075, .7, -.28), (s * .13, .02, .36)], .021, BEECH, n=6)
        for z, x in ((-.325, .16), (.365, .13)):
            t.ball(s * x, .024, z, .032, TOMATO_D, sub=1)
    t.rod((-.13, .36, .02), (.13, .36, .02), .013, BRASS, 6)
    t.rod((-.15, .12, -.23), (.15, .12, -.23), .016, BEECH, 6)
    t.rod((-.13, .12, .27), (.13, .12, .27), .016, BEECH, 6)
    h = g.loose("x_tread_head")
    boat(h, [(-.012, .125, -.24, .33), (.0, .135, -.25, .345), (.035, .135, -.25, .345), (.042, .125, -.24, .33)], MIRROR, 7)
    boat(h, [(.04, .112, -.23, .29), (.1, .106, -.225, .27, .06), (.142, .08, -.2, .22, .1), (.155, .04, -.14, .12, .1)], TOMATO, 7)
    def side(s):
        for z, r in ((-.14, .032), (-.02, .032), (.1, .029)):
            x, a = on_side(z, (0, .11, -.228, .283))
            with h.at(s * (x - .004), .07, z, ry=s * a, rx=-.06):
                h.prism(heart(r * 1.15, 8), .008, MIRROR, bev=0)
                h.prism(heart(r * .85, 8), .012, EMBER, bev=0)
    mirror(side)
    strap(h, curve([(0, .12, .12), (0, .22, .15), (0, .285, .08), (0, .29, -.08), (0, .26, -.19), (0, .13, -.17)], 3), .03, .018, MIRROR, k=4)
    lz(h, 0, [(0, -.11), (.025, -.11), (.032, -.06), (.034, .02), (.025, .075), (0, .075)], BEECH, y=.29, n=8)
    h.lathe(0, .03, .243, [(.036, 0), (.03, .05), (.022, .07), (.022, .115), (.027, .12), (.02, .13), (0, .13)], MIRROR, n=7)
    lz(h, .27, [(.028, 0), (.02, .05), (.03, .11), (.022, .11), (0, .06)], BRASS, y=.065, n=8)
    h.box(0, .1, -.25, .05, .19, .03, MIRROR, bev=0)
    lz(h, -.31, [(0, 0), (.016, 0), (.016, .09)], BRASS, y=WHEEL[1], n=8)
    w = g.loose("x_tread_wheel")
    handwheel(w, .115, .015, TOMATO_D, BRASS, n=16)
    lz(w, -.06, [(0, 0), (.015, .004), (.012, .05)], BEECH, x=.08, n=6)
    e = g.loose("x_tread_needle")
    e.lathe(0, 0, 0, [(.014, -.08), (.014, .02), (.022, .024), (.022, .044), (0, .05)], BRASS, n=8)
    e.lathe(0, -.2, 0, [(0, 0), (.006, .04), (.007, .13)], STEEL, n=6)


# ---------------------------------------------------------------- Cold Shoulder
SATIN = M("6fb4d8", .42, .08, edge="d2f0ff", vary=.06)
SATIN_D = M("2f6f96", .5, .05, edge="8cc4e2")
FUR = M("f7f6f2", .9, 0, vary=.08, scale=40, edge="ffffff")
BERRY = M("b3244f", .42, .05, edge="f07a9a", vary=.08)
SILVER = M("cbd5da", .27, .55, edge="ffffff", vary=.03)
EBON = M("23262e", .3, .1, edge="7d8794")
ICE = Mat("bfeaff", .12, .1, glow=.28, wear=0, dirt=0, vary=.08)
# the figure from the hips to the neck: height, half width along the barrel, half depth, how far the front stands out, how much the shoulders lean
FORM = [(-.004, .083, .06, 0, 0), (.02, .092, .069, 0, 0), (.055, .09, .068, 0, 0), (.09, .073, .056, 0, 0), (.118, .06, .046, .001, 0), (.145, .064, .048, .004, .04), (.172, .078, .056, .009, .1), (.198, .091, .06, .01, .17), (.222, .102, .055, .006, .24), (.24, .104, .046, 0, .28), (.254, .094, .038, -.002, .28), (.264, .07, .033, -.003, .22), (.273, .045, .029, -.003, .1), (.286, .034, .027, -.002, 0), (.318, .031, .025, 0, 0)]
FZ = .1


def form_at(t, a, out=1.0, st=FORM):
    """A place on the figure: t its height from 0 to 1 through the stations, a the angle round it, 0 is its front"""
    q = max(0, min(len(st) - 1.0001, t))
    i, f = int(q), q - int(q)
    y, w, d, cx, sh = [u + (v - u) * f for u, v in zip(st[i], st[i + 1])]
    c, s = cos(a), sin(a)
    p = 2 / 2.25
    z = w * out * math.copysign(abs(s) ** p, s)
    return (cx + d * out * math.copysign(abs(c) ** p, c), y + sh * z, FZ + z)


def skin(m, mat, rows, n=24, out=1.0, soft=60, st=FORM):
    """A closed skin over the figure between heights: rows = [(t, how far out)...]"""
    vs = [form_at(t, 2 * PI * j / n, o * out, st) for t, o in rows for j in range(n)]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)]
    solid(m, vs, fs + [tuple(range(n)), tuple(range((len(rows) - 1) * n, len(rows) * n))], mat, soft)


def fur(m, pts, r, n, seed=3, tris=2000, voxel=.005):
    """A roll of fur along a line"""
    P = curve(pts, 12)
    import random
    R = random.Random(seed)

    def draw(t):
        for i in range(n):
            p = Vector(P[round(i / (n - 1) * (len(P) - 1))])
            k = r if not callable(r) else r(i / (n - 1))
            t.ball(*p, k, FUR, sub=2)
            for _ in range(5):
                d = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))).normalized()
                q = p + d * k * .82
                with aim(t, q, q + d + Vector((0, -.55, 0))):
                    t.cyl(0, -k * .2, 0, k * .42, k * .85, FUR, n=6, r2=k * .08)
    cast(m, FUR, draw, voxel=voxel, smooth=1, tris=tris, soft=70)


@fused("icebox+treadle", muzzle=[0, .262, .5], R=dict(p=[0, -.062, -.004]), L=dict(p=[.02, -.034, .13]), mag=[.0, .36, .1], off=[.06, .16, .0], act=[.05, .23, -.03],
       junk=[[-.074, .03, .05], [-.074, .03, .15], [-.056, .175, .1], [.072, .03, .15]], flash=dict(kind="ring", col="#c8f2ff", size=.5), line="#a8e6ff",
       fx=[dict(kind="frost", at=[0, .262, .48], when="always", col="#d8f6ff", n=3), dict(kind="frost", at=[0, .262, .5], when="fire", col="#ffffff", n=8), dict(kind="frost", at=[0, .36, .1], when="reload", col="#d8f6ff", n=6)])
def cold_shoulder(g):
    b = g.body
    skin(b, SATIN, [(t, 1) for t in (0, .6, 1.2, 2, 2.6, 3.2, 4, 4.7, 5.4, 6, 6.7, 7.4, 8, 8.6, 9.2, 10, 10.6, 11.2, 12, 13, 14)], 22)
    SY = .262
    lz(b, .16, [(.0, 0), (.036, .0), (.047, .02), (.052, .045), (.049, .075), (.039, .11), (.031, .145), (.027, .175), (.026, .19), (0, .19)], SATIN, y=SY, n=22)
    lz(b, .345, [(.028, 0), (.031, .006), (.031, .014), (.026, .02), (.024, .06), (.03, .1), (.043, .128), (.046, .132), (.043, .136), (.034, .12), (.02, .09), (0, .09)], SILVER, y=SY, n=22)
    # its seams, drawn in white thread, and the tape round the hips
    for a0, a1 in ((.62, .5), (-.62, -.5), (PI - .55, PI - .45), (PI + .55, PI + .45)):
        b.tube([form_at(.4 + 9.2 * i / 11, a0 + (a1 - a0) * i / 11 + .16 * sin(PI * i / 11) * (1 if cos(a0) * sin(a0) > 0 else -1), 1.006) for i in range(12)], .0019, SILVER, n=3)
    skin(b, SILVER, [(.62, 1.0), (.68, 1.03), (.86, 1.03), (.92, 1.0)], 22)
    for z, q in ((.245, .0465), (.282, .0385)):
        lz(b, z, [(.02, 0), (q, .0005), (q - .0002, .0045), (.02, .005)], SATIN_D, y=SY, n=18)
    # velvet sash tied in a bow behind
    skin(b, BERRY, [(3.05, 1.0), (3.15, 1.07), (3.7, 1.075), (4.2, 1.08), (4.75, 1.075), (4.85, 1.0)], 22)
    for u in (3.95,):
        b.tube([form_at(u, 2 * PI * i / 22, 1.085) for i in range(22)], .0014, SILVER, n=3, closed=True)
    # stand and grip
    b.lathe(0, -.03, FZ, [(0, 0), (.03, .0), (.05, .008), (.088, .016), (.092, .022), (.092, .028), (.08, .034)], EBON, n=26)
    b.torus(0, -.0025, FZ, .0885, .003, SILVER, n=26, k=5)
    loft(b, [(0, -.018, .085, .034, .012), (0, -.02, .045, .03, .013), (0, -.02, .01, .024, .016), (0, -.026, -.012, .019, .012)], EBON, n=12, step=3)
    with b.at(0, -.162, -.034, rx=.2):
        b.lathe(0, 0, 0, [(0, -.016), (.009, -.014), (.012, -.006), (.02, -.002), (.026, .006), (.026, .013), (.018, .02), (.0205, .04), (.0235, .07), (.0225, .095), (.0185, .118), (.021, .13), (.024, .142), (0, .148)], EBON, n=16)
        for h, r in ((.0095, .0255), (.12, .0185)):
            b.torus(0, h, 0, r, .0028, SILVER, n=16, k=5)
    trigger(b, z=.036, y=-.03, mat=SILVER, guard=SILVER, z1=.088, low=-.082)
    # the fur: round the neck, over both shoulders, its ends down the front
    fur(b, [(.084, .118, .148), (.09, .15, .142), (.092, .19, .15), (.074, .232, .168), (.03, .283, .176), (-.03, .29, .162), (-.062, .268, .115), (-.056, .245, .055), (-.02, .243, .016), (.034, .23, .02), (.074, .2, .044), (.09, .172, .066), (.092, .142, .072), (.088, .108, .068)], lambda t: .027 - .012 * abs(2 * t - 1) ** 3, 34, tris=1650)
    # a brooch where it meets
    with b.at(.112, .176, .108, rz=-PI / 2):
        b.lathe(0, -.01, 0, [(0, -.03), (.012, -.03), (.012, .0), (.019, .002), (.019, .006), (.014, .008), (.012, .014), (0, .017)], SILVER, n=14)
        b.lathe(0, .003, 0, [(.0125, 0), (.0105, .008), (.0, .011)], BERRY, n=8)
    b.tube(curve([(.1, .185, .14), (.112, .178, .125), (.112, .178, .092), (.1, .185, .07)], 3), .003, SILVER, n=5)
    # icicles at the cuff
    for i, L in enumerate((.03, .05, .036, .058, .034, .044, .026)):
        a = PI * (1.12 + i * .76 / 6)
        x, y = .042 * cos(a), SY + .042 * sin(a)
        b.cyl(x, y - L, .472 - .006 * (i % 2), .0, L + .006, ICE, n=6, r2=.0085)
    # a hand wheel where the other arm would be
    lz(b, .02, [(.03, .0), (.03, -.012), (.024, -.02), (.012, -.022), (.012, -.03)], EBON, y=.215, n=16)
    w = g.part("wheel", (0, .215, -.021), dict(kind="spin", axis="z", idle=.2, fire=4))
    handwheel(w, .06, .0075, SILVER, EBON, n=20)
    lz(w, -.032, [(0, 0), (.0075, .002), (.0085, .012), (.005, .02), (.005, .03)], BERRY, x=.043, n=8)
    # the neck is a lid, a block of ice goes in under it
    n = g.part("lid", (-.026, .319, FZ), dict(kind="open", axis="z", angle=1.5, when="reload"))
    n.stack.append(n.stack[-1] @ Matrix.Translation((.026, 0, 0)))
    skin_ = [(0, 0), (.031, 0), (.034, .004), (.034, .01), (.026, .015), (.014, .019), (.009, .026), (.012, .034), (.014, .043), (.009, .052), (0, .055)]
    n.lathe(0, 0, 0, skin_, EBON, n=16)
    n.torus(0, .005, 0, .0335, .003, SILVER, n=16, k=5)
    n.stack.pop()
    b.cyl(-.032, .316, FZ - .012, .006, .024, SILVER, n=8, axis="z")
    c = g.part("ice", (0, .285, FZ), dict(kind="drop", by=[.05, .16, -.03]))
    c.box(0, -.03, 0, .036, .056, .036, ICE, bev=.005)
    # the needle slides in the cuff
    q = g.part("needle", (0, SY, .43), dict(kind="slide", by=[0, 0, .05], back=.09))
    lz(q, 0, [(0, -.01), (.008, -.01), (.008, .03), (.0045, .034), (.004, .06), (0, .1)], ICE, n=8)
    # pins of ice in a cushion on the hip in front
    with b.at(.073, .05, FZ - .03, rz=-PI / 2):
        b.lathe(0, -.012, 0, [(.02, 0), (.034, .01), (.037, .022), (.028, .034), (0, .038)], BERRY, n=16)
        b.torus(0, .002, 0, .034, .003, SILVER, n=16, k=4)
        for i in range(6):
            a = i * 2 * PI / 5
            d = Vector((sin(a) * .5, 1, cos(a) * .5)) if i < 5 else Vector((0, 1, 0))
            q0 = Vector((sin(a) * .017, .02, cos(a) * .017)) if i < 5 else Vector((0, .02, 0))
            with aim(b, q0, q0 + d):
                b.lathe(0, 0, 0, [(.0018, 0), (.0024, .034), (.006, .037), (.0075, .043), (.004, .049), (0, .05)], ICE, n=6)
    # the ends of the sash hang loose
    r = g.part("sash", (-.052, .109, .1), dict(kind="lag", axis="x", angle=.35))
    r.stack.append(r.stack[-1] @ Matrix.Rotation(PI, 4, 'Y') @ Matrix.Scale(1.25, 4))
    for s, L in ((-1, .058), (1, .07)):
        strap(r, curve([(.002, 0, 0), (.016, -.024, s * .011), (.022, -.046, s * .017), (.034, -L, s * .019)], 2), lambda t: .02 + .014 * t, .0035, BERRY, side=Z, k=6)
    for s in (-1, 1):
        r.tube(curve([(.004, 0, 0), (.014, .016, s * .024), (.012, .006, s * .043), (.012, -.012, s * .03), (.004, 0, 0)], 3), .0068, BERRY, n=6)
    r.ball(.01, .0, 0, .0105, BERRY, sub=1)
    r.stack.pop()

    # in the street: a small figure on a round foot with three wheels, its back to whoever looks
    t = g.loose("x_treadle")
    t.lathe(0, .05, 0, [(0, 0), (.24, .0), (.26, .02), (.25, .045), (.12, .075), (.05, .12), (.034, .2), (.03, .4), (.034, .5), (.055, .52), (.055, .54), (.03, .55), (.03, .63), (.12, .65), (.16, .68), (.16, .735), (0, .74)], EBON, n=16)
    for h_ in (.095, .56):
        t.torus(0, h_, 0, .23 if h_ < .2 else .057, .012, SILVER, n=16, k=4)
    for i in range(3):
        a = i * 2 * PI / 3
        with t.at(.23 * sin(a), .05, .23 * cos(a), ry=a):
            t.cyl(-.02, 0, 0, .05, .04, SILVER, n=10, axis="x", bev=.006)
    h = g.loose("x_tread_head")
    k = 1.28
    h.stack.append(h.stack[-1] @ Matrix.Translation((0, 0, -FZ * k - .06)) @ Matrix.Scale(k, 4))
    skin(h, SATIN, [(t_, 1) for t_ in (0, 1, 2.5, 4, 5.5, 7, 8, 9, 10, 11, 12, 14)], 11)
    skin(h, BERRY, [(3.05, 1.0), (3.15, 1.09), (4.75, 1.09), (4.85, 1.0)], 11)
    lz(h, .16, [(.0, 0), (.036, .0), (.05, .035), (.047, .075), (.031, .125), (.03, .14), (.045, .19), (.03, .185), (0, .15)], SATIN, y=.24, n=9)
    lz(h, .295, [(.031, 0), (.032, .01), (.034, .03), (.048, .058), (.042, .058), (0, .03)], SILVER, y=.24, n=9)
    fur(h, [(.084, .12, .14), (.09, .17, .145), (.06, .26, .172), (-.03, .29, .162), (-.062, .268, .115), (-.056, .245, .055), (.034, .23, .02), (.09, .172, .066), (.088, .11, .068)], .026, 24, tris=130, voxel=.009)
    h.lathe(0, .318, FZ, [(.034, 0), (.034, .012), (.01, .022), (.015, .042), (0, .055)], EBON, n=7)
    for s in (-1, 1):
        h.tube(curve([(-.052, .11, FZ), (-.066, .13, FZ + s * .035), (-.064, .108, FZ + s * .05), (-.052, .11, FZ)], 2), .01, BERRY, n=4)
        strap(h, [(-.054, .1, FZ), (-.075, .05, FZ + s * .014), (-.085, .0, FZ + s * .022)], .03, .006, BERRY, side=Z, k=4)
    h.stack.pop()
    lz(h, -.315, [(0, 0), (.018, 0), (.018, .16)], EBON, y=WHEEL[1], n=8)
    w = g.loose("x_tread_wheel")
    handwheel(w, .11, .015, SILVER, EBON, n=14)
    lz(w, -.06, [(0, 0), (.015, .004), (.012, .05)], BERRY, x=.078, n=6)
    e = g.loose("x_tread_needle")
    e.lathe(0, .0, 0, [(.02, .0), (.02, .06), (0, .065)], SILVER, n=8)
    e.lathe(0, -.17, 0, [(0, 0), (.012, .06), (.012, .17)], ICE, n=6)


# ---------------------------------------------------------------- Night Shift
MOON = M("f7d982", .36, .1, edge="fffbe0", vary=.05)
NIGHT = M("2a3a86", .3, .12, edge="7f93ea", vary=.08)
NIGHT_D = M("1a2350", .45, .1, edge="5566b4")
GOLD = M("e0a43a", .32, .5, edge="ffe9a6")
DIAL = M("fbf4de", .4, 0, edge="ffffff", vary=.03)
STARLIT = Mat("ffd75e", .4, 0, glow=1., wear=0, dirt=0)
MO, MR, MI, MD, MA = (.13, .13), .178, .166, .078, 68


def moon(m, O, R, Ri, d, ang, half, mat, N=26, k=12, tip=.004, x=0):
    """A crescent that lies in the middle plane, open toward ang in degrees (0 ahead, 90 up). O = (z, y). half: half its width"""
    phi = math.degrees(math.acos((R * R + d * d - Ri * Ri) / (2 * R * d))) + 1.5
    path, size = [], []
    for i in range(N + 1):
        t = i / N
        t = t - .06 * sin(4 * PI * t) / 2
        a = math.radians(ang + phi + (360 - 2 * phi) * t)
        q = a - math.radians(ang)
        inner = d * cos(q) + math.sqrt(max(0, Ri * Ri - (d * sin(q)) ** 2))
        c, h = (R + inner) / 2, max(tip, (R - inner) / 2)
        path.append((O[0] + c * cos(a), O[1] + c * sin(a)))
        size.append((x + half * min(1, (h / ((R - Ri + d) / 2)) ** .55), h))
    side_loft(m, path, oval(1, 1, k, 2.3), mat, size=lambda t: size[round(t * N)], soft=60)
    return path, size


def star(r, n=5, q=.46):
    return [((r if i % 2 == 0 else r * q) * sin(i * PI / n), (r if i % 2 == 0 else r * q) * cos(i * PI / n)) for i in range(2 * n)][::-1]


def side(m, s, x, y, z):
    """Draw on the side s: Z points out of it, Y up, X to the front on the holder's right"""
    return m.at(s * x, y, z, ry=s * PI / 2)


CORAL = M("ef5b46", .45, 0, edge="ffb09a")


def keyed(m, k):
    """A winding key with two wings, turning about the line of the barrel"""
    lz(m, 0, [(0, -.016 * k), (.008 * k, -.015 * k), (.0095 * k, -.004 * k), (.007 * k, .006 * k)], GOLD, n=10)
    for s in (-1, 1):
        m.tube([(s * k * (.03 + .024 * cos(a)), k * .021 * sin(a), -.007 * k) for a in [2 * PI * i / 12 for i in range(12)]], .0046 * k, GOLD, n=5, closed=True)


@fused("nailer+treadle", muzzle=[0, .012, .5], R=dict(p=[0, -.052, 0]), L=dict(p=[.01, -.05, .15]), mag=[.0, -.075, .372], off=[.05, -.17, .02], act=[.0, .15, -.075], turn=.03,
       junk=[[-.05, .0, .06], [.05, .0, .06], [-.045, -.012, .19]], flash=dict(kind="star", col="#ffe07a", size=.42), line="#ffd75e",
       fx=[dict(kind="glow", at=[0, .078, .335], when="always", col="#ffd75e", n=3), dict(kind="spark", at=[0, .012, .47], when="fire", col="#ffe9a0", n=4), dict(kind="spark", at=[0, .29, .14], when="fire", col="#fff0c0", n=2)])
def night_shift(g):
    b = g.body
    P, S = moon(b, MO, MR, MI, MD, MA, .042, MOON)
    CZ, CY, CR = .134, .1405, .102
    # the clock: a drum of blue enamel with a dial on either side
    with b.at(0, CY, CZ, rz=-PI / 2):
        b.lathe(0, 0, 0, [(0, -.046), (.088, -.046), (.092, -.05), (CR - .004, -.05), (CR, -.045), (CR, -.038), (.098, -.034), (.098, .034), (CR, .038), (CR, .045), (CR - .004, .05), (.092, .05), (.088, .046), (0, .046)], NIGHT, n=30)
    for x in (-1, 1):
        with b.at(x * .05, CY, CZ, rz=-x * PI / 2):
            b.torus(0, 0, 0, .0935, .0048, GOLD, n=30, k=5)

    def dial(s):
        with side(b, s, .0465, CY, CZ):
            b.cyl(0, 0, -.002, .09, .0035, DIAL, n=30, axis="z")
            # the lower half of the day is night, with stars in it
            b.prism([(.0885 * cos(PI + PI * i / 14), .0885 * sin(PI + PI * i / 14)) for i in range(15)], .0025, NIGHT_D, z=.002, bev=0)
            for q in range(12):
                a = q * PI / 6
                L = .017 if q % 3 == 0 else .012
                nail(b, (.081 * sin(a), .081 * cos(a), .005), (-sin(a), -cos(a), 0), L, .0022, GOLD if 3 < q < 9 else NIGHT_D, n=5)
            for u, v, k in ((-.034, -.022, .009), (.03, -.034, .007), (-.004, -.045, .0055)):
                b.prism(star(k), .0035, STARLIT, x=u, y=v, z=.004, bev=0)
    mirror(dial)
    h = g.part("hands", (0, CY, CZ), dict(kind="step", axis="x", angle=.5236, time=.1))

    def hands(s):
        with side(h, s, .0535, 0, 0):
            for a, L, w_ in ((-.85 * s, .048, .009), (.7 * s, .066, .0065)):
                u, v = sin(a), cos(a)
                h.prism([(-u * .014 + v * w_ * .3, -v * .014 - u * w_ * .3), (u * L * .62 + v * w_ * .62, v * L * .62 - u * w_ * .62), (u * L, v * L), (u * L * .62 - v * w_ * .62, v * L * .62 + u * w_ * .62), (-u * .014 - v * w_ * .3, -v * .014 + u * w_ * .3)], .0022, CORAL, z=.0 if L < .05 else .0022, bev=0)
            h.lathe(0, 0, -.004, [(.006, 0), (.007, .006), (.005, .0095), (0, .0105)], GOLD, n=10, axis="z")
    mirror(hands)
    # two bells and the hammer between them
    for z in (.083, .185):
        with aim(b, (0, .2225, z), (0, .3225, z + (z - .134) * .7)):
            b.lathe(0, 0, 0, [(.005, -.004), (.005, .02)], GOLD, n=8)
            b.lathe(0, 0, 0, [(0, .024), (.031, .013), (.0345, .009), (.0375, .0115), (.0365, .024), (.03, .037), (.018, .046), (.0085, .049), (.0085, .053), (.0105, .057), (.008, .063), (0, .064)], GOLD, n=20)
    b.box(0, .2385, CZ, .018, .012, .022, GOLD, bev=.003)
    k = g.part("hammer", (0, .2475, CZ), dict(kind="swing", axis="x", angle=.42, time=.06))
    k.rod((0, 0, 0), (0, .043, 0), .0032, STEEL, 6)
    lz(k, -.016, [(0, 0), (.009, .001), (.0105, .006), (.0105, .026), (.009, .031), (0, .032)], CORAL, y=.047, n=10)
    # a leather sleeve on the belly of the moon for the left hand, stars let into its flank
    n0, n1 = 13, 17
    for q in range(n0, n1):
        side_loft(b, [P[q], P[q + 1]], oval(1, 1, 14, 2.3), NIGHT, size=lambda t, q=q: tuple(v * 1.045 + .0012 for v in S[q + round(t)]), soft=60)
    for q in (n0, n1):
        A, B = Vector((0, P[q][1], P[q][0])), Vector((0, P[q + 1][1], P[q + 1][0]))
        side_loft(b, [(A.z, A.y), (A.z + (B.z - A.z) * .16, A.y + (B.y - A.y) * .16)], oval(1, 1, 14, 2.3), GOLD, size=lambda t, q=q: tuple(v * 1.07 + .002 for v in S[q]), soft=60)

    def flank(s):
        for q, k in ((6, .010), (8, .013), (10.6, .015)):
            i, f = int(q), q - int(q)
            z, y = [P[i][j] * (1 - f) + P[i + 1][j] * f for j in (0, 1)]
            with side(b, s, S[i][0] - .0008, y, z):
                b.stack.append(b.stack[-1] @ Matrix.Rotation(.3 * q, 4, "Z"))
                b.prism(star(k), .004, GOLD, bev=0)
                b.stack.pop()
    mirror(flank)
    # the barrel leaves the belly in a collar and is a bobbin first, a gun after
    loft(b, [(0, .008, .205, .018, .016), (0, .011, .24, .031, .031), (0, .012, .262, .031, .031), (0, .012, .28, .023, .023)], GOLD, n=16, step=3)
    lz(b, .278, [(.014, 0), (.031, .0), (.032, .003), (.031, .006), (.02, .007)], GOLD, y=.012, n=20)
    lz(b, .284, [(.016, 0), (.026, .002), (.0275, .008), (.026, .013), (.0278, .018), (.026, .024), (.0275, .03), (.016, .034)], CORAL, y=.012, n=16)
    lz(b, .316, [(.02, 0), (.031, .001), (.032, .004), (.031, .007), (.0175, .008), (.0155, .012), (.0155, .108), (.0195, .112), (.0195, .122), (.0165, .126), (.018, .14), (.023, .16), (.0245, .168), (.0225, .172), (.014, .166), (.0095, .12)], GOLD, y=.012, n=18)
    b.box(0, .026, .388, .009, .006, .062, NIGHT, bev=.0015)
    b.box(0, .03, .449, .006, .02, .006, GOLD, bev=.0015)
    # the time card in its clip, with the nails for the night stuck through it
    cut(b, NIGHT, lambda t: t.box(0, -.032, .372, .026, .038, .096, NIGHT, bev=.004), lambda t: t.box(0, -.06, .372, .0085, .05, .084, NIGHT, bev=0), bev=.002)
    for x in (-1, 1):
        for z in (.334, .41):
            screw(b, (x * .013, -.014, z), (x, 0, 0), .0052, GOLD)
    c = g.part("card", (0, -.02, .372), dict(kind="drop", by=[.05, -.13, .0]))
    c.prism([(-.038, .02), (-.038, -.098), (-.03, -.106), (.03, -.106), (.038, -.098), (.038, .02)][::-1], .0032, DIAL, axis="x", bev=0)
    for i in range(5):
        nail(c, (0, -.026 - i * .0135, -.03), (0, 0, 1), .058, .0031, STEEL, n=6)
    c.box(0, -.0975, 0, .0044, .0065, .058, CORAL, bev=0)
    # the needle that comes out in front, thread in its eye
    q = g.part("needle", (0, .012, .44), dict(kind="slide", by=[0, 0, .045], back=.07))
    lz(q, 0, [(0, -.02), (.005, -.02), (.005, .036), (.0036, .05), (0, .095)], STEEL, n=8)
    # a star hangs from the tip of the moon to work by
    with b.at(0, P[-1][1] - .004, P[-1][0] + .003):
        b.torus(0, 0, .004, .0065, .0018, GOLD, n=10, k=4, axis="x")
    t = g.part("star", (0, P[-1][1] - .012, P[-1][0] + .007), dict(kind="lag", axis="x", angle=.3))
    t.rod((0, 0, 0), (0, -.012, 0), .0016, GOLD, 5)
    O = star(.031, q=.5)
    solid(t, [(0, v - .04, u) for u, v in O] + [(.012, -.04, 0), (-.012, -.04, 0)], [(i, (i + 1) % 10, 10 + j) for i in range(10) for j in (0, 1)], STARLIT, soft=10)
    t.tube([(0, v * 1.03 - .04, u * 1.03) for u, v in O], .0024, GOLD, n=4, closed=True)
    # the key that winds it all up
    lz(b, -.056, [(.0, 0), (.011, 0), (.014, .006), (.02, .012), (.02, .024), (0, .024)], GOLD, y=CY, n=14)
    w = g.part("key", (0, CY, -.058), dict(kind="spin", axis="z", idle=.12, fire=2.5))
    keyed(w, 1)
    # the grip: quilted like an eiderdown
    with b.at(0, -.135, -.032, rx=.2):
        loft(b, [(0, .0, .0, .019, .026), (0, .03, .003, .0215, .028), (0, .07, .001, .0195, .0255), (0, .11, .004, .021, .027), (0, .15, .012, .026, .036), (0, .175, .02, .026, .042)], NIGHT, n=16, step=3)
        b.lathe(0, 0, 0, [(0, -.012), (.018, -.012), (.0245, -.007), (.0255, .0), (.0225, .006), (0, .006)], GOLD, n=16)
        for s in (-1, 1):
            for j in range(4):
                b.tube([(s * .0205, .018 + j * .022, -.017), (s * .0228, .032 + j * .022, .001), (s * .0205, .046 + j * .022, .019)], .0014, GOLD, n=3)
                b.tube([(s * .0205, .046 + j * .022, -.017), (s * .0228, .032 + j * .022, .001), (s * .0205, .018 + j * .022, .019)], .0014, GOLD, n=3)
    trigger(b, z=.045, y=-.018, mat=CORAL, guard=GOLD, z1=.098, low=-.074)

    # in the street: a bedside table with the clock on it, still at work
    t = g.loose("x_treadle")
    t.box(0, .735, 0, .46, .035, .46, MOON, bev=.012)
    t.box(0, .54, 0, .4, .195, .4, NIGHT, bev=.012)
    for s in (-1, 1):
        t.box(0, .575, s * .2, .3, .125, .018, NIGHT_D, bev=.006)
        t.ball(0, .637, s * .222, .022, GOLD, sub=1)
        t.prism(star(.06), .014, GOLD, x=s * .2, y=.637, axis="x", bev=0)
        for z in (-1, 1):
            t.lathe(s * .16, 0, z * .16, [(.018, 0), (.026, .02), (.016, .06), (.022, .25), (.034, .42), (.026, .46), (.036, .5), (.036, .55)], NIGHT, n=7)
    t.box(0, .2, 0, .33, .022, .33, MOON, bev=.006)
    t.lathe(0, .765, 0, [(.12, 0), (.12, .012), (.06, .024), (0, .025)], GOLD, n=14)
    h = g.loose("x_tread_head")
    moon(h, (0, .2), .2, .19, .082, 66, .06, MOON, N=14, k=7, tip=.006)
    with h.at(0, .215, .006, rz=-PI / 2):
        h.lathe(0, 0, 0, [(0, -.055), (.1, -.055), (.112, -.06), (.112, .06), (.1, .055), (0, .055)], NIGHT, n=15)
    for s in (-1, 1):
        with side(h, s, .057, .215, .006):
            h.cyl(0, 0, -.002, .098, .006, DIAL, n=15, axis="z")
            h.prism([(.096 * cos(PI + PI * i / 9), .096 * sin(PI + PI * i / 9)) for i in range(10)], .004, NIGHT_D, z=.005, bev=0)
            for a, L in ((-.85 * s, .055), (.7 * s, .078)):
                h.beam((0, 0, .008), (L * sin(a), L * cos(a), .008), .013, .004, CORAL, bev=0)
    for z in (-.052, .064):
        with aim(h, (0, .31, z), (0, .41, z * 1.7)):
            h.lathe(0, 0, 0, [(.008, 0), (.008, .012), (.044, .014), (.042, .034), (.026, .052), (.01, .056), (0, .07)], GOLD, n=8)
    h.lathe(0, .1, .243, [(.022, .0), (.026, .02), (.018, .03), (.018, .09), (.026, .1), (.02, .115), (0, .12)], GOLD, n=7)
    h.beam((0, .15, .19), (0, .16, .243), .02, .02, GOLD, bev=0)
    lz(h, -.33, [(0, 0), (.016, 0), (.016, .14), (.03, .15), (.03, .2)], GOLD, y=WHEEL[1], n=8)
    w = g.loose("x_tread_wheel")
    keyed(w, 2.1)
    e = g.loose("x_tread_needle")
    e.lathe(0, 0, 0, [(.013, -.08), (.013, .05), (.02, .054), (.02, .07), (0, .075)], STEEL, n=8)
    e.lathe(0, -.19, 0, [(0, 0), (.006, .04), (.007, .12)], STEEL, n=6)


# ---------------------------------------------------------------- Long Stitch
CANARY = M("f7c516", .3, .1, edge="fff0a0", vary=.05)
CANARY_D = M("c98a10", .4, .1, edge="f6cf60")
BOXWOOD = M("dfae6c", .45, 0, vary=.16, scale=9, streak=.25, edge="f8dcae")
PINWIRE = M("d3d9dc", .24, .55, edge="ffffff", vary=.02)
TAPE = M("fbf8ec", .35, .1, edge="ffffff", vary=.02)
INKY = M("20242c", .5, .1, edge="5a636e")
LINEN = M("f3e6bd", .6, 0, edge="fff8e0", vary=.05)
TEAL = M("159a92", .6, 0, edge="7fe0d6", vary=.12, scale=14)
RB = M("d9a441", .32, .55, edge="ffe7a4")
RY, CC, CASE = .044, (.137, .016), .083


@fused("repeater+treadle", s=1.2, muzzle=[0, RY, .7], R=dict(p=[0, -.056, -.004]), L=dict(p=[0, .006, .3]), sight=[0, .112, .0], butt=[0, .0, -.31], mag=[.045, .02, .132], off=[.17, -.03, .0], act=[.075, .02, .132], turn=.05,
       junk=[[-.034, .03, .235], [.0, .018, .47], [.028, .05, .235]], flash=dict(kind="spit", col="#ffe98a", size=.5), line="#ffd21e",
       fx=[dict(kind="spark", at=[0, RY, .68], when="fire", col="#fff0a8", n=4), dict(kind="glow", at=[0, RY, .7], when="hot", col="#ffd060", n=3)])
def long_stitch(g):
    b = g.body
    # the stock is one great safety pin: a cap, two wires and the coil that springs them
    CO, R = (-.283, .0), .031
    low = [(-.0095, -.012, -.015), (-.0095, -.019, -.1), (-.0095, -.027, -.2)]
    turn = [(-.0095 + .019 * i / 28, CO[1] - R * cos(2 * PI * i / 14 * 1.0), CO[0] - R * sin(2 * PI * i / 14)) for i in range(29)]
    b.tube(curve(low, 3)[:-1] + [(-.0095, -.031, -.24)] + turn[:22], .0088, PINWIRE, n=7)
    b.tube(turn[14:22] + turn[22:26] + curve([(.007, .034, -.262), (.003, .05, -.18), (0, .054, -.09), (0, .05, -.01)], 4), .0088, PINWIRE, n=7, r2=.0058)
    # the cap of the pin is the lock of the gun: pressed sheet with a rolled rim and a rib
    CAP = line([(-.054, .022), (-.05, .056), (-.03, .072), (.0, .074), (.034, .066), (.05, .04), (.05, -.01), (.034, -.03), (.0, -.034), (-.03, -.031), (-.05, -.01), (-.054, .022)], 3)[:-1]
    cast(b, PINWIRE, lambda t: t.prism(CAP, .03, PINWIRE, axis="x", bev=.006), voxel=.0042, smooth=5, tris=440)

    def rim(s):
        b.tube([(s * .0155, y, z) for z, y in line([(.03, .062), (.0, .0665), (-.028, .063), (-.042, .046), (-.045, .02), (-.042, -.008), (-.026, -.023), (.0, -.0265), (.03, -.021)], 2)], .0034, PINWIRE, n=4)
        with side(b, s, .015, .021, -.006):
            b.prism([(.017 * cos(q * PI / 8), .017 * sin(q * PI / 8)) for q in range(16)], .004, CANARY, z=.001, bev=.001)
            for q in range(4):
                b.cyl(.0065 * cos(q * PI / 2 + PI / 4), .0065 * sin(q * PI / 2 + PI / 4), .002, .0026, .0022, HOLE, n=6, axis="z")
    mirror(rim)
    # a strap of blue-green leather on the coil, against the shoulder
    hoop(b, CO, [(-.016, R + .006), (.016, R + .006), (.018, R + .0125), (.013, R + .0165), (-.013, R + .0165), (-.018, R + .0125)], 115, 245, 12, TEAL)
    # the yoke that carries the case, open to the left so that the case can come out
    hoop(b, CC, [(-.017, CASE + .002), (.017, CASE + .002), (.02, CASE + .007), (.017, CASE + .012), (-.017, CASE + .012), (-.02, CASE + .007)], 178, 374, 16, PINWIRE)
    loft(b, [(0, .036, .214, .015, .02), (0, RY - .002, .226, .021, .027), (0, RY - .001, .25, .022, .0275), (0, RY, .262, .019, .025)], PINWIRE, n=14, step=3)
    for z in (.231, .248):
        for x in (-1, 1):
            screw(b, (x * .0215, RY - .004, z), (x, 0, 0), .0052, RB)
    c = g.part("case", (0, CC[1], CC[0]), dict(kind="drop", by=[.17, -.03, .0]))
    with c.at(0, 0, 0, rz=-PI / 2):
        c.lathe(0, 0, 0, [(0, -.022), (.03, -.022), (.034, -.026), (.05, -.0275), (.068, -.0295), (CASE - .004, -.027), (CASE, -.021), (CASE, .021), (CASE - .004, .027), (.068, .0295), (.05, .0275), (.034, .026), (.03, .022), (0, .022)], CANARY, n=28)
        for x in (-1, 1):
            c.torus(0, x * .0282, 0, .0665, .0026, INKY, n=26, k=4)
            c.torus(0, x * .0262, 0, .0335, .003, RB, n=16, k=4)
    # inches engraved round the case

    def inches(s):
        with side(c, s, .0287, 0, 0):
            for q in range(12):
                a_ = q * PI / 6
                L = .010 if q % 3 == 0 else .0055
                c.beam((.0605 * sin(a_), .0605 * cos(a_), .0004), ((.0605 - L) * sin(a_), (.0605 - L) * cos(a_), .0004), .0022, .0014, INKY, bev=0)
    mirror(inches)
    c.box(0, CASE * .72, CASE * .66, .03, .022, .024, INKY, bev=.003)
    # crank on the holder's left, wheel on the right, one axle through both
    k = g.part("crank", (0, CC[1], CC[0]), dict(kind="spin", axis="x", idle=0, fire=3, also=dict(kind="drop", by=[.17, -.03, .0])))
    with k.at(-.034, 0, 0, ry=PI / 2):
        handwheel(k, .027, .0036, INKY, RB, n=15, spokes=4)
    boss(k, .024, 0, 0, [(.011, 0), (.011, .01), (.0075, .013), (.0075, .017), (0, .018)], RB, 1, 12)
    k.beam((.037, 0, 0), (.037, .046, 0), .005, .011, PINWIRE, bev=.001)
    boss(k, .036, .044, 0, [(.0065, 0), (.0065, .004), (.0045, .006), (.0075, .012), (.0095, .024), (.008, .034), (0, .037)], TEAL, 1, 10)
    # the boxwood rule: four lengths of it, black marks, brass at the joints
    st = [(0, RY, .24, .017, .0225), (0, RY, .44, .0158, .0205), (0, RY, .655, .0145, .0182)]
    sweep(b, [q[:3] for q in st], oval(1, 1, 12, 5), BOXWOOD, scale=lambda t: st[round(t * 2)][3:])

    def marks(s):
        for i in range(20):
            z = .268 + i * .0189
            if .34 - .01 < z < .405 + .008 or abs(z - .505) < .02:
                continue
            f = (z - .24) / .415
            L = .017 if i % 4 == 0 else .0085
            b.box(s * (.0167 - .0025 * f), RY + .0185 - .0035 * f - L, z, .0012, L, .0022, INKY, bev=0)
        # the joint where it folds
        with side(b, s, .0148, RY, .505):
            b.prism([(q[0] * .0165, q[1] * .0165) for q in oval(1, 1, 16)], .0036, RB, z=.0008, bev=.0008)
            for u in (-.019, .019):
                b.box(u * .9, -.0075, .0008, .02, .015, .0032, RB, bev=.0008)
                b.cyl(u * 1.15, 0, .0018, .003, .0022, PINWIRE, n=6, axis="z")
            b.cyl(0, 0, .0022, .0055, .003, PINWIRE, n=10, axis="z")
    mirror(marks)
    # thread wound on where the left hand goes
    vs, fs, N = [], [], 12
    rows = [(.338, .9)] + [(.341 + i * .0115 + d, r_) for i in range(6) for d, r_ in ((0, 1.09), (.0065, 1.17))] + [(.412, .9)]
    for z, r_ in rows:
        vs += [(u * .0164 * r_, RY + v * .0214 * r_, z) for u, v in oval(1, 1, N, 4)]
    solid(b, vs, [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(len(rows) - 1) for j in range(N)] + [tuple(range(N)), tuple(range((len(rows) - 1) * N, len(rows) * N))], TEAL, 60)
    # a thimble for a muzzle
    lz(b, .638, [(.016, 0), (.0245, .0), (.0255, .003), (.0245, .006), (.0225, .008), (.024, .03), (.027, .048), (.0295, .05), (.0305, .053), (.0295, .056), (.026, .056), (.02, .03), (0, .03)], PINWIRE, y=RY, n=20)
    for r_ in range(2):
        for q in range(9):
            a_ = (q + .5 * r_) * PI / 4.5
            with aim(b, (.0232 * cos(a_), RY + .0232 * sin(a_), .655 + r_ * .012), (.05 * cos(a_), RY + .05 * sin(a_), .655 + r_ * .012 - .002)):
                b.cyl(0, 0, 0, .0036, .0008 + .001 * r_, INKY, n=4)
    # foresight: a small pin bow on the thimble, rear sight on the cap
    b.tube(curve([(-.006, RY + .023, .649), (-.0085, .088, .649), (0, .104, .649), (.0085, .088, .649), (.006, RY + .023, .649)], 3), .0021, RB, n=5)
    b.ball(0, .106, .649, .0038, RB, sub=1)
    b.box(0, .07, -.012, .02, .012, .012, RB, bev=.002)
    for x in (-1, 1):
        b.box(x * .007, .08, -.012, .005, .018, .006, RB, bev=.001)
    # the tape runs out of the case along the rule, over its end, and carries the needle
    t = g.part("tape", (0, RY, .66), dict(kind="slide", by=[0, 0, .075], back=.1))
    strap(t, [(0, .0325 + .0004 * i, z) for i, z in enumerate((-.47, -.3, -.13, .0, .055))], .018, .0024, TAPE, k=4)
    for i in range(15):
        z = -.36 + i * .025
        t.box(.0035 if i % 5 else 0, .0338 + .0009 * (i / 24), z, .008 if i % 5 else .016, .0012, .0022, INKY if i % 5 else M("d3372b", .5), bev=0)
    strap(t, curve([(0, .034, .05), (0, .034, .068), (0, .026, .074), (0, .008, .074), (0, -.012, .074)], 2), .021, .0036, RB, k=6)
    lz(t, .03, [(0, 0), (.0055, .0), (.0055, .04), (.0085, .042), (.0085, .05), (.005, .053), (.0042, .07), (0, .125)], PINWIRE, n=8)
    # grip: a tailor's tape wound round it
    G_ = [(0, -.004, .0, .0185, .025), (0, .03, .002, .0205, .0265), (0, .07, .001, .0195, .0255), (0, .11, .004, .0185, .0255), (0, .145, .012, .016, .027)]
    with b.at(0, -.14, -.032, rx=.2):
        loft(b, G_, INKY, n=12, step=2)
        b.lathe(0, 0, 0, [(0, -.016), (.016, -.016), (.0235, -.01), (.0245, -.002), (.021, .003), (0, .003)], RB, n=12)
        for j in range(5):
            y = .012 + j * .0232
            pts = [(1.06 * (.0196 + .001 * sin(y * 40)) * sin(q), y + .0085 * q / PI, .003 + 1.06 * .0262 * cos(q)) for q in [2 * PI * i / 10 for i in range(11)]]
            strap(b, pts, .0192, .0022, LINEN, side=Y, k=4)
            for q in (2, 3, 7, 8):
                x_, y_, z_ = pts[q]
                b.beam((x_ * 1.02, y_ - .009, .003 + (z_ - .003) * 1.02), (x_ * 1.02, y_ + .001, .003 + (z_ - .003) * 1.02), .0022, .0022, INKY, bev=0)
    trigger(b, z=.034, y=-.026, mat=RB, guard=None)
    side_loft(b, line([(.071, -.062), (.062, -.079), (.04, -.083), (.018, -.076), (.006, -.056)], 3), oval(.0058, .0032, 6), PINWIRE)

    # in the street: the case walks on three legs of folding rule and feeds its tape down past the needle
    t = g.loose("x_treadle")
    t.lathe(0, .67, 0, [(0, 0), (.06, 0), (.1, .03), (.1, .06), (.13, .065), (.13, .09), (.05, .1), (.05, .12), (0, .12)], PINWIRE, n=12)
    for i in range(3):
        a_ = i * 2 * PI / 3
        with t.at(0, 0, 0, ry=a_):
            A, B, C_ = (0, .7, .1), (0, .4, .3), (0, .03, .27)
            t.beam(A, B, .05, .028, BOXWOOD, bev=0)
            t.beam((0, B[1] + .02, B[2] + .0), C_, .044, .028, BOXWOOD, bev=0)
            for q, r_ in ((A, .034), (B, .036)):
                t.cyl(-.036, q[1], q[2], r_, .072, RB, n=9, axis="x")
            for j in range(1, 4):
                f = j / 4
                t.box(0, B[1] + (C_[1] - B[1]) * f, B[2] + (C_[2] - B[2]) * f + .0145, .044, .008, .003, INKY, bev=0)
                t.box(0, A[1] + (B[1] - A[1]) * f + .012, A[2] + (B[2] - A[2]) * f + .009, .044, .008, .006, INKY, bev=0)
            t.lathe(0, 0, .265, [(.034, 0), (.036, .02), (.024, .05), (0, .055)], TEAL, n=8)
    h = g.loose("x_tread_head")
    h.box(0, 0, 0, .07, .05, .16, PINWIRE, bev=.008)
    with h.at(0, .2, -.02, rz=-PI / 2):
        h.lathe(0, 0, 0, [(0, -.05), (.065, -.05), (.07, -.056), (.16, -.056), (.17, -.046), (.17, .046), (.16, .056), (.07, .056), (.065, .05), (0, .05)], CANARY, n=16)
        for x in (-1, 1):
            h.torus(0, x * .056, 0, .143, .007, INKY, n=14, k=3)
            h.lathe(0, x * .05 - (.012 if x < 0 else 0), 0, [(0, 0), (.04, 0), (.04, .012), (0, .012)], RB, n=9)
    strap(h, curve([(0, .355, .04), (0, .352, .14), (0, .345, .215), (0, .32, .243), (0, .27, .247)], 3), .05, .008, TAPE, k=4)
    for i in range(6):
        h.box(0 if i % 3 == 0 else .01, .3575 - .0012 * i, .05 + i * .028, .048 if i % 3 == 0 else .026, .003, .007, INKY, bev=0)
    h.lathe(0, .19, .243, [(.02, 0), (.026, .01), (.026, .075), (.02, .085), (0, .085)], RB, n=7)
    h.beam((0, .22, .13), (0, .22, .243), .03, .03, PINWIRE, bev=.005)
    lz(h, -.33, [(0, 0), (.016, 0), (.016, .1), (.034, .11), (.034, .16)], RB, y=WHEEL[1], n=8)
    w = g.loose("x_tread_wheel")
    handwheel(w, .105, .014, INKY, RB, n=16, spokes=4)
    lz(w, -.065, [(0, 0), (.017, .004), (.013, .055)], TEAL, x=.075, n=6)
    e = g.loose("x_tread_needle")
    e.lathe(0, 0, 0, [(.013, -.08), (.013, .06), (0, .066)], PINWIRE, n=8)
    e.lathe(0, -.19, 0, [(0, 0), (.006, .04), (.007, .12)], STEEL, n=6)
