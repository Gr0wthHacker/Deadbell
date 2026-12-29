"""Six guns of winter: a staff with the northern lights in its antlers, a telephone that shoots an icicle, a snowed-in roof with a comb of ice under its eaves,
a rifle on a ski with a thermometer for a barrel rib, an ice skate, and a cage of hail behind an umbrella the wind has turned."""
import fused_loose as loose
from fuse_lib import *

SNOW = M("f4f8fa", .72, 0, vary=.03, edge="ffffff", ao=.75)
ICE = M("a9dcf2", .16, .05, glow=.12, vary=.08, scale=14, edge="f2fcff", ao=.6)
ICE_L = M("dcf4fc", .16, .05, glow=.16, vary=.05, scale=14, edge="ffffff", ao=.6)
SILVER = M("c3ced6", .32, .5, edge="ffffff")
SILVER_D = M("7d8b98", .4, .45, edge="d0dce4")
VOID = Mat("0e1118", .9, wear=0, dirt=0, vary=0)


def icicle(m, x, y, z, L, r, n=7):
    """Hangs from x, y, z: thick at the root, waisted where the drip froze"""
    with m.at(x, y, z, rx=PI):
        m.lathe(0, 0, 0, [(r * 1.2, -.002), (r * .78, L * .2), (r * .84, L * .28), (r * .56, L * .48), (r * .6, L * .54)], ICE, n=n, soft=70)
        m.lathe(0, 0, 0, [(r * .6, L * .54), (r * .32, L * .78), (0, L)], ICE_L, n=n, soft=70)


def arc_band(m, R, z0, z1, a0, a1, mat, n=6, h=.0008, y=0.):
    """A patch that lies on a round shaft along Z"""
    vs, fs = [], []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        for q, z in ((R + h, z0), (R + h, z1), (R - .002, z1), (R - .002, z0)):
            vs.append((q * cos(a), y + q * sin(a), z))
    for i in range(n):
        for j in range(4):
            fs.append((i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j))
    fs += [(0, 1, 2, 3), tuple(range(n * 4, n * 4 + 4))]
    solid(m, vs, fs, mat)


# ================================================================ Northern Lights
BIRCH = M("eeeae0", .6, 0, vary=.06, scale=12, edge="ffffff")
BARK = M("3d3a3c", .8, 0, wear=0)
FELT = M("8d8f96", .95, 0, vary=.14, scale=22, wear=.1)
WEAVE_R = M("c8374a", .8, 0, vary=.1, scale=30, wear=0)
WEAVE_B = M("2c4f9e", .8, 0, vary=.1, scale=30, wear=0)
WEAVE_Y = M("f0c24c", .8, 0, wear=0)
COPPER_N = M("d27c4c", .34, .5, edge="ffcfa8")


def glowing(c, k=.75):
    return Mat(c, .3, 0, glow=k, wear=0, dirt=0, vary=0)


AURORA = [(.0, (.86, 1., .90)), (.15, (.42, .95, .62)), (.36, (.14, .80, .60)), (.56, (.16, .56, .80)), (.76, (.42, .38, .88)), (1., (.74, .32, .84))]


class Ramp:
    """A color that changes with height, for Mat.grad: the surface has (11, 12, 13) for a color, and each number is asked for its own channel"""

    def __init__(self, lo, hi, k, t=0.):
        self.lo, self.hi, self.k, self.t = lo, hi, k, t

    def __sub__(self, o):
        return self

    def __add__(self, o):
        return o

    def __mul__(self, t):
        return Ramp(self.lo, self.hi, self.k, t)

    def __rmul__(self, v):
        if v not in (11, 12, 13):
            return self
        t = max(0, min(1, (self.t - self.lo) / (self.hi - self.lo)))
        for (a, p), (b, q) in zip(AURORA, AURORA[1:]):
            if t <= b:
                return (p[int(v) - 11] + (q[int(v) - 11] - p[int(v) - 11]) * (t - a) / (b - a)) * self.k
        return AURORA[-1][1][int(v) - 11] * self.k


def curtain(m, L, H, amp, waves, ph, N=30, roll=0., first=.35):
    """A sheet of light that stands on its lower edge and runs ahead from 0,0,0 in folds: green at the hem, violet at the top"""
    hs = [t for t, _ in AURORA]
    P = []
    for i in range(N + 1):
        t = i / N
        env = min(1, t * 3.5) ** .7
        x = amp * env * sin(waves * 2 * PI * t + ph) + amp * .22 * sin(waves * 5 * PI * t)
        rise = first + (1 - first) * sin(PI * min(1, t * .72 + .06)) ** 1.2
        ray = 1 + .085 * sin(i * 1.25 + ph * 3) + .05 * sin(i * 2.6)
        h = H * rise * ray * (1 - .8 * max(0, (t - .74) / .26) ** 1.7)
        hem = .012 * sin(waves * 2 * PI * t + ph + 1) + .03 * t * t
        row = [(x * (1 + .5 * k), hem + k * h, L * t + .3 * h * k * (1 - .5 * t)) for k in hs]
        P.append([(a * cos(roll) - b * sin(roll), a * sin(roll) + b * cos(roll), c) for a, b, c in row])
    ys = [p[1] for r in P for p in r]
    y0, y1 = min(ys), max(ys)
    for i in range(N):
        lo, hi = ((P[i][q][1] + P[i + 1][q][1]) / 2 for q in (0, -1))
        r = Ramp((lo - y0) / (y1 - y0), (hi - y0) / (y1 - y0), 1 if i % 2 else .9)
        mat = Mat((11, 12, 13), .3, 0, glow=.5, wear=0, dirt=0, vary=0, grad=(r, r))
        vs = P[i] + P[i + 1]
        k = len(hs)
        m.faces(vs, [(j, k + j, k + j + 1, j + 1) for j in range(k - 1)], mat, double=True)


@fused("arcrod+icebox", muzzle=[0, .06, .69], L=dict(p=[0, -.02, .12]), mag=[0, -.01, -.33], off=[.02, -.12, -.16], act=[.02, 0, .2], junk=[[0, .034, .015], [.034, 0, .01], [-.034, 0, .01], [0, -.034, .2]],
       flash=dict(kind="bloom", col="#8affc0", size=.42), fx=[dict(kind="arc", at=[.1, .16, .5], to=[-.1, .16, .5], when="fire", col="#7dffb8", n=3), dict(kind="glow", at=[0, .14, .46], when="always", col="#5cf0a8", n=5), dict(kind="frost", at=[0, .02, .5], when="fire", col="#d8f6ff", n=4), dict(kind="ember", at=[0, .24, .48], when="always", col="#b58cff", n=1)])
def northern_lights(g):
    """A birch staff that ends in a pair of silver antlers, and in the antlers, three curtains of light."""
    b = g.body
    sweep(b, [(0, 0, z) for z in (-.3, -.292, -.21, -.2, -.04, -.036, .044, .048, .2)], oval(1, 1, 16), BIRCH, scale=lambda t: (.0185, .0205, .0198, .0198, .0188, .0188, .019, .019, .021)[round(t * 8)])
    for i, (z, a, w) in enumerate([(-.275, .4, .9), (-.262, 2.9, .7), (-.246, 1.6, .6), (-.236, 4.5, 1.), (-.22, .2, .5), (-.03, 1.2, .9), (-.017, 3.6, .8), (-.006, .3, .6), (.004, 2.2, .7), (.016, 5., .9), (.03, 1.5, .5), (.04, 3.1, .8)]):
        arc_band(b, .0193, z, z + .0035, a, a + w, BARK, n=4)
    # felt where the hands go, a woven band at each end of it
    for z0, z1 in ((-.19, -.055), (.062, .178)):
        n = 6
        pr = [(.0195, z0)]
        for k in range(n):
            a = z0 + (z1 - z0) * k / n
            pr += [(.0232, a + .001), (.0252, a + (z1 - z0) / n * .5), (.0232, a + (z1 - z0) / n - .001)]
        b.lathe(0, 0, 0, pr + [(.0195, z1)], FELT, n=14, axis="z")
    for z in (-.196, -.049, .056, .184):
        b.lathe(0, 0, 0, [(.019, z - .0095), (.0255, z - .009), (.0258, z + .009), (.019, z + .0095)], WEAVE_R, n=14, axis="z")
        for q in (-.0072, .0072):
            b.lathe(0, 0, 0, [(.0256, z + q - .0018), (.0266, z + q), (.0256, z + q + .0018)], WEAVE_B, n=14, axis="z")
        for k in range(9):
            a = 2 * PI * k / 9
            b.tube([(.0264 * cos(a + u), .0264 * sin(a + u), z + v) for u, v in ((0, -.0045), (.35, .0045), (.7, -.0045))], .0011, WEAVE_Y, n=3)
    # the neck: porcelain and a copper coil under a silver crown
    b.lathe(0, 0, .19, [(.02, 0), (.031, .003), (.033, .008), (.026, .013), (.026, .05), (.034, .055), (.036, .062), (.03, .068)], PORCELAIN, n=20, axis="z")
    helix(b, .0285, .0033, .206, .238, 4, COPPER_N, per=16, n=6)

    def crown(t):
        t.lathe(0, 0, .25, [(.0, 0), (.03, .002), (.036, .012), (.034, .03), (.028, .045), (.02, .05), (0, .05)], X, n=22, axis="z")
        mirror(lambda s: loft(t, [(s * .012, .0, .27, .015, .015), (s * .045, .008, .305, .0125, .0125), (s * .088, .03, .355, .0105, .0105), (s * .122, .075, .42, .0092, .0092), (s * .136, .135, .492, .0078, .0078), (s * .122, .2, .555, .0058, .0058), (s * .1, .242, .59, .0022, .0022)], X, n=10, p=2, step=4))

        def tines(s):
            for p in ([(.048, .008, .31), (.058, -.012, .36), (.052, -.022, .415), (.036, -.016, .46)], [(.1, .043, .372), (.098, .032, .43), (.082, .034, .49), (.06, .046, .54)], [(.13, .1, .45), (.124, .1, .51), (.104, .106, .565), (.08, .118, .605)], [(.134, .15, .505), (.142, .182, .51), (.146, .222, .5), (.142, .25, .485)], [(.118, .07, .413), (.14, .098, .40), (.152, .135, .385), (.152, .165, .368)]):
                q = curve([(s * x, y, z) for x, y, z in p], 4)
                sweep(t, q, oval(1, 1, 8), X, scale=lambda k: .0082 - .006 * k)
        mirror(tines)
    cast(b, M("d3dde4", .36, .35, edge="ffffff"), crown, voxel=.0034, smooth=4, tris=2300)
    # where the light comes from
    b.lathe(0, 0, .292, [(.021, 0), (.0215, .008), (.017, .02), (.012, .034), (.0055, .05), (0, .062)], Mat("d6fff0", .2, glow=.7, wear=0, dirt=0, vary=0), n=12, axis="z", soft=70)
    b.torus(0, 0, .298, .0232, .003, COPPER_N, n=18, k=6, axis="z")
    # frost on the ends of the tines
    for s in (1, -1):
        for x, y, z in ((.1, .242, .59), (.036, -.016, .46), (.06, .046, .54), (.08, .118, .605), (.142, .25, .485), (.152, .165, .368)):
            b.ball(s * x, y, z, .0062, ICE_L, sub=1)
    # the curtains
    for n, (x, roll, L, H, amp, w, ph, ang, size) in dict(middle=(0, 0, .34, .235, .024, 1.35, .3, .07, .03), left=(.026, -.62, .28, .16, .019, 1.2, 2.2, .1, .045), right=(-.026, .62, .28, .16, .019, 1.2, 4.4, -.1, .045)).items():
        c = g.part("curtain_" + n, (x, .022, .292), dict(kind="lag", axis="z", angle=ang, also=dict(kind="beat", size=size)))
        curtain(c, L, H, amp, w, ph, N=28 if n == "middle" else 22, roll=roll)
    # a splinter of old ice in the heel: what it burns
    b.lathe(0, 0, -.318, [(.0, 0), (.021, .001), (.0235, .006), (.0215, .02), (.019, .024)], SILVER, n=18, axis="z")
    h = g.part("heart", (0, 0, -.318), dict(kind="drop", by=[0, 0, -.12]))
    h.lathe(0, 0, 0, [(.013, .004), (.0165, -.012), (.0185, -.03), (.0165, -.052), (0, -.078)][::-1], ICE, n=6, axis="z", soft=10)
    for i in range(3):
        a = i * 2 * PI / 3 + .5
        q = Vector((cos(a), sin(a), 0))
        with aim(h, q * .010 + Vector((0, 0, -.004)), q * .034 + Vector((0, 0, -.05 - .006 * i))) as d:
            h.lathe(0, 0, 0, [(.0065, 0), (.0072, d * .6), (0, d)], ICE_L, n=5, soft=10)


# ================================================================ Cold Caller
IVORY = M("eee2c4", .28, .02, vary=.03, edge="fffaf0")
EBON = M("3a4049", .24, .12, vary=.04, edge="9aa6b4")
CORD_I = M("6fc3e6", .5, 0, vary=.05, edge="c8f0ff")
DIALC = M("9fdcf2", .35, 0, edge="ffffff")


def cup(m, p, d, r, face=IVORY):
    """The end of a telephone receiver: a turned cup with holes in its face, looking along d"""
    with aim(m, p, Vector(p) + Vector(d)):
        m.lathe(0, 0, 0, [(0, -.03), (r * .5, -.028), (r * .72, -.018), (r * .98, .002), (r * 1.04, .01), (r * 1.0, .015), (r * .9, .017)], EBON, n=14)
        m.lathe(0, 0, 0, [(r * 1.045, -.001), (r * 1.1, .003), (r * 1.045, .007)], NICKEL, n=14)
        m.lathe(0, 0, 0, [(r * .9, .017), (r * .84, .0195), (r * .7, .016), (0, .0135)], face, n=14)
        for k in range(7):
            a = k * PI / 3
            q = 0 if k == 6 else r * .42
            m.cyl(q * cos(a), .0138, q * sin(a), r * .1, .002 if k == 6 else .0024, VOID, n=5)


NUT = (0, .078, .098)


@fused("crossbow+icebox", muzzle=[0, .08, .5], L=dict(p=[0, -.03, .2]), sight=[0, .16, -.02], butt=[0, .0, -.35], mag=[0, .085, .27], off=[.06, .16, -.02], act=[0, .085, .25], back=[0, .085, .12], junk=[[.036, .015, .15], [-.036, .015, .15], [0, -.03, -.2], [0, .05, -.24]],
       flash=dict(kind="ring", col="#bfeaff", size=.26), fx=[dict(kind="frost", at=[0, .08, .42], when="fire", col="#dff6ff", n=3), dict(kind="frost", at=[0, .08, .3], when="always", col="#c8efff", n=1)])
def cold_caller(g):
    """A desk telephone with its receiver for a bow and its cord for a string. It dials with every shot."""
    b = g.body

    def base(t):
        side_loft(t, line([(-.115, .05), (-.07, .046), (-.02, .045), (.04, .035), (.1, .026), (.2, .022), (.3, .022), (.36, .03)], 5), oval(1, 1, 20, 2.8), X,
                  lambda k: (keys((0, .022), (.25, .056), (.5, .052), (.72, .03), (1, .022))(k), keys((0, .02), (.25, .05), (.5, .044), (.72, .026), (1, .018))(k)))
        # the desk of the dial leans back toward whoever holds it
        with aim(t, (0, .05, -.03), (0, .15, -.075)):
            t.lathe(0, 0, 0, [(.06, -.02), (.062, .02), (.06, .038), (.05, .043), (0, .043)], X, n=26)
        loft(t, [(0, .04, -.08, .024, .03), (0, .031, -.125, .02, .025), (0, .029, -.135, .019, .024)], X, n=16, step=3)
        # what the grip grows out of
        t.box(0, -.02, -.02, .036, .05, .055, X, bev=.01)
    cast(b, IVORY, base, voxel=.004, smooth=6, tris=1160)
    # the neck of the stock: black, with an ivory wire let into it
    NECK = [(0, .03, -.128, .0205, .0255), (0, .022, -.16, .016, .0205), (0, .013, -.2, .0148, .0195), (0, .005, -.26, .0165, .0245), (0, .0, -.325, .021, .035)]
    loft(b, NECK, EBON, n=12, step=3)
    loft(b, [(0, .0305, -.124, .0215, .0265), (0, .0295, -.128, .024, .029), (0, .0285, -.134, .0215, .0265)], NICKEL, n=16, step=1)
    # grip: black, with finger grooves
    side_loft(b, line([(-.012, -.0), (-.018, -.03), (-.026, -.07), (-.036, -.115), (-.038, -.122)], 3), oval(1, 1, 12, 2.5), EBON, lambda k: (.0185 + .0015 * sin(k * 20), .0245 + .002 * sin(k * 22) + .004 * k), soft=60)
    side_loft(b, [(-.0365, -.119), (-.0385, -.127), (-.039, -.129)], oval(1, 1, 14, 2.5), NICKEL, lambda k: (.021 - .004 * k, .0305 - .005 * k))
    # an ear-piece for a butt plate
    with b.at(0, 0, -.318):
        cup(b, (0, 0, 0), (0, 0, -1), .044)
    b.lathe(0, .0, -.32, [(.034, .034), (.0365, .038), (.034, .042)], NICKEL, n=20, axis="z")
    trigger(b, z=.03, y=-.002, mat=NICKEL, guard=EBON, z1=.088, low=-.06)
    # rail: a nickel gutter for the bolt
    side_loft(b, [(.105, .058), (.36, .058), (.4, .06)], [(-.013, -.012), (.013, -.012), (.015, .009), (.006, .002), (-.006, .002), (-.015, .009)], NICKEL, soft=30)
    # nose with a bell mouth like a speaking tube
    b.lathe(0, .042, .345, [(.018, 0), (.026, .004), (.026, .012), (.02, .02), (.019, .05), (.026, .064), (.024, .067), (.012, .05), (0, .048)], EBON, n=20, axis="z")
    b.torus(0, .042, .366, .0208, .003, NICKEL, n=20, k=6, axis="z")
    # two forks that hold the receiver
    def fork(s):
        strap(b, curve([(s * .02, .03, .262), (s * .05, .034, .272), (s * .066, .055, .283), (s * .068, .083, .29), (s * .075, .098, .292)], 2), .011, .007, NICKEL, side=Z, k=6)
        b.ball(s * .076, .1, .292, .0072, NICKEL, sub=1)
        strap(b, curve([(s * .052, .033, .272), (s * .06, .04, .3), (s * .062, .066, .318), (s * .062, .084, .322)], 2), .009, .006, NICKEL, side=X, k=6)
        b.ball(s * .062, .087, .322, .006, NICKEL, sub=1)
    mirror(fork)
    # the receiver
    loft(b, [(-.262, .124, .222, .0165, .0165), (-.225, .11, .262, .0145, .015), (-.15, .077, .292, .0125, .0145), (-.06, .048, .303, .0135, .016), (0, .046, .305, .0145, .017), (.06, .048, .303, .0135, .016), (.15, .077, .292, .0125, .0145), (.225, .11, .262, .0145, .015), (.262, .124, .222, .0165, .0165)], EBON, n=11, p=2.3, step=3)
    mirror(lambda s: cup(b, (s * .268, .126, .212), (s * -.42, -.1, -.9), .044))
    mirror(lambda s: ring(b, (s * .1, .0575, .2995), (1, .4 * s, -.09 * s), .0146, .0022, NICKEL, n=14, k=5))
    # the bells, one on each side
    def bell(s):
        boss(b, s * .05, .034, -.03, [(.012, -.004), (.03, .002), (.029, .008), (.022, .016), (.01, .021), (.006, .0215), (.0055, .0255), (0, .027)], NICKEL, s, n=16)
        for k in range(3):
            b.box(s * .031, .034 + (k - 1) * .011 - .0015, .095, .003, .003, .036 - .006 * abs(k - 1), VOID, bev=0)
    mirror(bell)
    # the dial
    n = Vector((0, .1, -.045)).normalized()
    c = Vector((0, .05, -.03)) + n * .043
    with aim(b, c, c + n):
        b.lathe(0, 0, 0, [(.053, -.002), (.0535, .003), (.049, .005), (.0475, .001), (0, .001)], NICKEL, n=28)
        for k in range(10):
            a = math.radians(70 + 29 * k)
            b.cyl(.036 * cos(a), .0008, .036 * sin(a), .0072, .0012, IVORY, n=7)
        strap(b, [(.052 * cos(.55), .0035, .052 * sin(.55)), (.047 * cos(.55), .008, .047 * sin(.55)), (.031 * cos(.5), .0098, .031 * sin(.5))], .005, .002, NICKEL, side=(-sin(.55), 0, cos(.55)), k=6)
    d = g.part("dial", tuple(c + n * .0035), dict(kind="swing", axis=[round(v, 4) for v in n], angle=-2.6, time=.75))
    with aim(d, (0, 0, 0), n):
        def plate_(t):
            t.lathe(0, 0, 0, [(0, 0), (.046, 0), (.0465, .0025), (.0445, .0042), (0, .0042)], X, n=24)

        def holes(t):
            for k in range(10):
                a = math.radians(70 + 29 * k)
                t.cyl(.036 * cos(a), -.01, .036 * sin(a), .0068, .03, X, n=7)
        cut(d, EBON, plate_, holes, bev=0)
        d.lathe(0, .004, 0, [(.0215, -.001), (.0215, .0015), (.0195, .0028), (.0185, .0016), (0, .0016)], NICKEL, n=22)
        d.lathe(0, .0055, 0, [(.0185, 0), (0, .0008)], DIALC, n=20)
        for k in range(3):  # a flake of snow where the number would be
            a = k * PI / 3
            u = Vector((cos(a), 0, sin(a)))
            d.beam(-u * .014 + Y * .0068, u * .014 + Y * .0068, .0016, .0008, SNOW, bev=0)
            for q in (-1, 1):
                for w in (-.9, .9):
                    v = Vector((cos(a + w), 0, sin(a + w))) * q
                    d.beam(u * q * .008 + Y * .0068, u * q * .008 + v * .005 + Y * .0068, .0013, .0008, SNOW, bev=0)
    # the cord, a half to each side
    for s, nm in ((1, "left"), (-1, "right")):
        st = g.part("cord_" + nm, (s * .2625, .1245, .2), dict(kind="swing", axis="y", angle=s * .36, time=.18))
        a, e = Vector((0, 0, 0)), Vector((-s * .2605, -.0465, NUT[2] - .2))
        with aim(st, a, e) as LN:
            N = 15
            st.tube([(0, 0, 0), (0, .012, 0)] + [(.0072 * cos(i * PI / 3), .014 + (LN - .028) * i / (N * 6), .0072 * sin(i * PI / 3)) for i in range(N * 6 + 1)] + [(0, LN - .01, 0), (0, LN, 0)], .0027, CORD_I, n=4)
        st.ball(0, 0, 0, .0062, NICKEL, sub=1)
    b.box(0, .06, .092, .024, .026, .018, NICKEL, bev=.004)
    # the bolt: one long icicle
    q = g.part("bolt", (0, .079, .108), dict(kind="slide", by=[0, 0, .2], back=.34, also=dict(kind="drop", by=[0, .06, .14])))
    q.lathe(0, 0, 0, [(0, 0), (.0085, .002), (.0125, .02), (.0105, .06), (.0118, .085), (.0088, .14), (.0095, .16), (.006, .23), (.0062, .245), (0, .345)], ICE, n=9, axis="z", soft=70)
    for i in range(3):
        a = PI / 2 + i * 2 * PI / 3
        with aim(q, (.008 * cos(a), .008 * sin(a), .035), (.024 * cos(a), .024 * sin(a), -.002)) as LN:
            q.lathe(0, 0, 0, [(.004, 0), (.0045, LN * .4), (0, LN)], ICE_L, n=5, soft=20)


# ================================================================ Icicles
PLUM = M("5b2c55", .3, .08, vary=.06, edge="c08ab8")
PLUM_D = M("3f2140", .55, .05, vary=.1, edge="8f6288")
ZINC = M("8fa0ab", .42, .45, edge="d6e4ea")
WARM = Mat("ffc061", .4, 0, glow=.75, wear=0, dirt=0, vary=0)
FERN = M("dfeef6", .5, .05, vary=.03, wear=0)


TILE = [M("7d3f74", .34, .06, vary=.12, scale=20, edge="d9a0d0"), M("6a3264", .34, .06, vary=.12, scale=20, edge="d9a0d0")]
Z0, Z1 = -.125, .425


def roof(s, z, q, up=0.):
    """A place on the roof: s the side, z along the ridge, q from the ridge (0) to the eave (1). It sags in the middle, flares and rises toward the front like a church in the snow"""
    t = max(0, min(1, (z - Z0) / (Z1 - Z0)))
    top = .134 + .02 * (1 - t) ** 3 + .072 * t ** 2.6
    low = .083 + .012 * t ** 3 + .006 * (1 - t) ** 3
    w = .05 + .034 * t ** 1.6 + .006 * (1 - t) ** 4
    return Vector((s * w * q, low + (top - low) * max(0, 1 - q) ** 1.45 + up, z))


def tiles(b, rows=3, cols=13):
    for s in (1, -1):
        for r in range(rows):
            q0, dq = .16 + .28 * r, .315
            for c in range(cols + r % 2):
                w = (Z1 - Z0 - .012) / cols
                z = Z0 + .006 + w * (c + (.5 if r % 2 == 0 else 0))
                zz = lambda k: max(Z0 + .004, min(Z1 - .004, z + k * w * .48))
                P = [(zz(-1), q0, .001), (zz(1), q0, .001), (zz(1), q0 + dq * .62, .005), (zz(.62), q0 + dq * .9, .0062), (zz(0), q0 + dq, .0066), (zz(-.62), q0 + dq * .9, .0062), (zz(-1), q0 + dq * .62, .005)]
                top = [roof(s, a, min(1.02, k), u) for a, k, u in P]
                low = [roof(s, a, min(1.02, k), u - .0055) for a, k, u in P[2:]]
                fs = [tuple(range(7))] + [(2 + k, 3 + k, 8 + k, 7 + k) for k in range(4)]
                vs = top + low
                b.faces(vs, fs if s > 0 else [f[::-1] for f in fs], TILE[(c * 5 + r * 3 + (s > 0)) % 7 % 2], soft=20)


def fern(m, s, x, y, z, L, a, bend=.7, mat=FERN):
    """A frost flower drawn on a wall"""
    p = Vector((z, y))
    P = []
    for i in range(5):
        P.append((p.copy(), a + i / 4 * bend))
        p = p + Vector((cos(P[-1][1]), sin(P[-1][1]))) * L / 4
    at = lambda q: (s * x(q.x, q.y), q.y, q.x)
    m.tube([at(q) for q, _ in P], .0017, mat, n=3, r2=.0009)
    for i in range(4):
        for w in (-.85, .85):
            q, d = P[i]
            q = q + Vector((cos(d), sin(d))) * L * .06
            v = Vector((cos(d + w), sin(d + w))) * L * (.36 - .06 * i)
            m.tube([at(q), at(q + v)], .0013, mat, n=3, r2=.0007)


@fused("icebox+nailer", s=1.14, muzzle=[0, .082, .45], L=dict(p=[0, -.065, .135]), sight=[0, .235, -.04], mag=[.075, -.06, .3], off=[.03, -.2, .03], act=[.03, .09, -.05], junk=[[.03, .118, .0], [-.03, .118, .0], [.045, .03, -.03], [-.045, .03, -.03]],
       flash=dict(kind="spit", col="#cdf2ff", size=.34), fx=[dict(kind="frost", at=[0, .02, .34], when="fire", col="#dff6ff", n=4), dict(kind="drip", at=[.075, -.1, .38], when="always", col="#bfeaff", n=1), dict(kind="smoke", at=[0, .215, -.055], when="always", col="#cfd8e0", n=1), dict(kind="glow", at=[.05, .05, .2], when="always", col="#ffb050", n=2)])
def icicles(g):
    """A little snowed-in house with a pistol grip. What hangs from its gutters is what it shoots."""
    b = g.body
    # the house under the roof: it widens toward the gable
    wide = lambda z: .031 + .017 * max(0, min(1, (z + .1) / .5)) ** 1.4
    ST = [(-.105, .062, .026, .03), (-.085, .058, .031, .042), (.0, .052, .034, .05), (.1, .05, .036, .052), (.2, .052, .039, .052), (.3, .058, .043, .05), (.38, .065, .047, .05), (.415, .068, .049, .05)]

    def house(t):
        side_loft(t, [(z, y) for z, y, _, _ in ST], oval(1, 1, 24, 3.6), X, lambda k: ST[round(k * 7)][2:])
        t.box(0, -.022, .0, .034, .05, .056, X, bev=.012)
        t.box(0, -.02, .137, .03, .04, .04, X, bev=.012)
    cast(b, PLUM, house, voxel=.004, smooth=6, tris=850)
    # boards of the roof, then slates, then snow
    N = 9
    vs, fs = [], []
    ring_ = [(-1, 1.03, -.004), (-1, .75, -.002), (-1, .5, -.002), (-1, .25, -.002), (0, 0, 0), (1, .25, -.002), (1, .5, -.002), (1, .75, -.002), (1, 1.03, -.004), (1, 1.03, -.011), (0, 0, -.02), (-1, 1.03, -.011)]
    for i in range(N + 1):
        z = Z0 + (Z1 - Z0) * i / N
        vs += [roof(s, z, q, u) for s, q, u in ring_]
    k = len(ring_)
    for i in range(N):
        fs += [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for j in range(k)]
    fs += [tuple(range(k)), tuple(range(N * k, N * k + k))]
    solid(b, vs, fs, PLUM_D, soft=30)
    tiles(b)

    def snow(t):
        n = 30
        P = [roof(1, Z0 - .008 + (Z1 - Z0 + .02) * i / n, 0, .001 + .003 * sin(i * 1.3)) for i in range(n + 1)]
        side_loft(t, [(p.z, p.y) for p in P], oval(1, 1, 14, 2), X, lambda k: tuple(v * (1 - .75 * max(0, abs(k - .5) * 2 - .93) / .07) for v in (.019 + .004 * sin(k * 21) + .007 * k ** 3, .0135 + .0025 * sin(k * 13) + .006 * k ** 3)))
        # drifts that slid down from it: wide at the top, a tongue below
        for s, z, L, w in ((1, -.075, .42, .03), (1, .03, .62, .04), (1, .165, .36, .034), (1, .285, .7, .046), (1, .4, .56, .036), (-1, -.09, .56, .034), (-1, .06, .4, .04), (-1, .205, .68, .046), (-1, .325, .42, .036), (-1, .405, .66, .032)):
            for q in (.1, .22, .34, .46, .58, .7):
                if q > L:
                    break
                f = q / L
                p = roof(s, min(Z1 - .012, z + .012 * sin(q * 9 + z * 40)), q, .0015)
                r = w * (1 - .62 * f ** 1.5)
                t.ball(p.x, p.y, p.z, r, X, sub=2, s=(.62, .34 * w / r * .8, 1))
    cast(b, SNOW, snow, voxel=.004, smooth=5, tris=1250, soft=80)
    # gutters, with a lip of snow left in them
    for s in (1, -1):
        path = [roof(s, Z0 + (Z1 - Z0) * i / 9, 1.07, -.006) for i in range(10)]
        sec = [(.0095 * cos(a), .0085 * sin(a)) for a in [PI + PI * j / 5 for j in range(6)]] + [(.0075, .001), (-.0075, .001)]
        sweep(b, path, sec, ZINC, soft=60)
        sweep(b, [p + Vector((0, .0005, 0)) for p in path[1:-1]], oval(.0072, .0045, 8), SNOW, scale=lambda t: .75 + .35 * abs(sin(t * 9 + s)), soft=80)
        b.ball(*path[-1], .0095, BRASS, sub=1)
        b.ball(*path[0], .009, BRASS, sub=1)
    # the gable: a round window in a carved front
    b.lathe(0, .082, .404, [(.036, 0), (.041, .008), (.041, .022), (.037, .027), (.0275, .025), (.025, .008), (0, .006)], BRASS, n=26, axis="z")
    b.lathe(0, .082, .4175, [(.0262, 0), (0, .001)], VOID, n=18, axis="z")
    for k in range(8):
        a = PI / 8 + k * PI / 4
        b.ball(.0325 * cos(a), .082 + .0325 * sin(a), .431, .0028, BRASS_D, sub=1)
    for s in (1, -1):
        bb = [roof(s, .424, q, -.006) for q in (0, .15, .3, .5, .7, .88, 1.02, 1.14)]
        bb[-1].y += .009
        strap(b, bb, .013, .013, TILE[0], side=Z, k=8)
    # gable boards between window and barge
    b.prism([(-.062, .083), (-.036, .06), (.036, .06), (.062, .083), (.036, .106), (.012, .158), (0, .182), (-.012, .158), (-.036, .106)], .012, PLUM, z=.408, bev=.002)
    b.ball(0, .147, .4145, .0062, WARM, sub=1, s=(1, 1.5, .6))

    # lit windows on snowy sills
    def side_(s):
        for z in (.19, .238):
            x = wide(z) + .0055
            b.box(s * x, .034, z, .007, .036, .029, TILE[0], bev=.002)
            b.box(s * (x + .0022), .038, z, .004, .028, .021, WARM, bev=0)
            b.box(s * (x + .004), .038, z, .002, .028, .0024, TILE[1], bev=0)
            b.box(s * (x + .004), .0515, z, .002, .0024, .021, TILE[1], bev=0)
            b.ball(s * (x + .003), .034, z, .0068, SNOW, sub=1, s=(1, .6, 2.2))
        wall = lambda z, y: wide(z) + .0032 - .004 * max(0, (.03 - y) / .03) ** 2
        fern(b, s, wall, .012, .278, .1, .2, .55)
        fern(b, s, wall, .012, .155, .1, PI - .15, -.75)
    mirror(side_)
    # grip: leather, wound
    side_loft(b, line([(.0, -.005), (-.003, -.035), (-.01, -.075), (-.018, -.115)], 4), oval(1, 1, 12, 2.4), PLUM_D, lambda k: (.017 + .002 * k, .0235 + .003 * k))
    for i in range(6):
        t = i / 5
        with b.at(0, -.022 - .083 * t, -.002 - .0135 * t, rx=.2, s=(.78, 1, 1.02)):
            b.torus(0, 0, 0, .0235 + .003 * t, .0028, M("c08bb8", .8), n=11, k=4)
    side_loft(b, [(-.0175, -.112), (-.0195, -.122), (-.02, -.1255)], oval(1, 1, 12, 2.4), ZINC, lambda k: (.021 - .005 * k, .0285 - .006 * k))
    # front grip: a turned post, as under a porch
    b.lathe(0, -.122, .137, [(0, 0), (.0135, .001), (.018, .008), (.0165, .016), (.0135, .024), (.0165, .045), (.0175, .062), (.0145, .084), (.017, .096), (.018, .11)], TILE[1], n=14)
    b.torus(0, -.099, .137, .0142, .0025, ZINC, n=14, k=5)
    # chimney, with a hat
    b.box(0, .136, -.055, .028, .056, .03, M("b5604e", .8, 0, vary=.2, scale=30), bev=.002)
    b.box(0, .186, -.055, .036, .008, .038, ZINC, bev=.002)
    b.ball(0, .194, -.055, .015, SNOW, sub=2, s=(1.15, .5, 1.2))
    # back door
    b.lathe(0, .064, -.103, [(0, -.0085), (.017, -.007), (.024, -.001), (.028, .008)], BRASS, n=18, axis="z")
    # the ice, in four bunches that fall and grow back at their own pace
    T = [g.part("ice" + str(k), (0, .08, 0), dict(kind="slide", by=[0, -.06 - .015 * k, 0], back=.12 + .09 * k, also=dict(kind="drop", by=[0, -.17, 0]))) for k in range(4)]
    for i in range(10):
        for s in (1, -1):
            z = .045 + .0405 * i + (.006 if s > 0 else -.004)
            q = roof(s, z, 1.07, -.012)
            L = .05 + .135 * (i / 9) ** 1.35 + (.02 if (i + (s > 0)) % 2 else -.006)
            icicle(T[(i * 3 + (s > 0)) % 4], q.x, q.y - .08, z, L, .0082 + .005 * i / 9, n=7)
    tr = g.part("trigger", (0, -.004, .047), dict(kind="swing", axis="x", angle=.3, time=.14))
    side_loft(tr, line([(0, .006), (-.003, -.012), (-.002, -.026), (.007, -.038)], 3), oval(.0046, .0038, 6), BRASS)
    side_loft(b, line([(.115, -.012), (.112, -.034), (.095, -.052), (.06, -.058), (.022, -.05), (.008, -.036)], 3), oval(.0055, .003, 6), ZINC)


# ================================================================ Cold Snap
ASH = M("dcb983", .48, 0, vary=.12, scale=10, streak=.2, edge="f6e2b8")
ASH_D = M("8f5f38", .5, 0, vary=.16, scale=10, streak=.25, edge="cf9c68")
POWDER = M("7fb4cf", .3, .1, vary=.04, edge="dff2fb")
CHERRY = M("b5303a", .55, 0, vary=.1, scale=16, edge="e88a86")
GUT = M("e9d9b4", .7, 0, vary=.06, wear=0)
MERC = Mat("0c4fd8", .2, 0, glow=.32, wear=0, dirt=0, vary=0)
SCALE_I = M("f2ead2", .35, 0, edge="ffffff", vary=.02)


@fused("icebox+repeater", muzzle=[0, .045, .765], L=dict(p=[0, -.028, .25]), sight=[0, .108, -.01], butt=[0, -.03, -.4], mag=[.03, .02, .06], off=[.12, -.06, -.04], act=[0, -.05, .0], junk=[[.034, .02, .03], [-.034, .02, .03], [.034, .01, .4], [-.034, .01, .4]],
       flash=dict(kind="star", col="#bfe9ff", size=.5), fx=[dict(kind="frost", at=[0, .045, .74], when="fire", col="#e2f7ff", n=6), dict(kind="frost", at=[0, .02, .5], to=[0, .02, .2], when="hot", col="#cfeeff", n=2), dict(kind="glow", at=[0, .075, .12], when="always", col="#3f8cff", n=1)])
def cold_snap(g):
    """A long gun laced to a ski, snowshoe for a stock, with a thermometer down the whole of its barrel that falls when it fires."""
    b = g.body
    # the ski: one long line from the neck to the tip
    pth = curve([(0, -.026, -.05), (0, -.029, .0), (0, -.024, .1), (0, -.014, .25), (0, -.012, .38), (0, -.02, .5), (0, -.012, .58), (0, .018, .65), (0, .072, .706), (0, .14, .738), (0, .198, .738), (0, .228, .72)], 4)
    strap(b, pth, keys((0, .014), (.05, .034), (.1, .044), (.3, .056), (.55, .058), (.7, .078), (.82, .074), (.94, .044), (1, .012)), keys((0, .014), (.1, .024), (.4, .026), (.6, .018), (1, .011)), ASH, k=10, sq=.6)
    # the fore end between ski and barrel, one piece of darker wood
    loft(b, [(0, .02, .128, .017, .02), (0, .016, .16, .0205, .0235), (0, .014, .3, .021, .023), (0, .014, .42, .0195, .0215), (0, .02, .49, .0145, .0155), (0, .027, .515, .008, .009)], ASH_D, n=14, p=2.6, step=3)
    # painted stripes near the tip and a groove along the back
    for i, c in ((-8, CHERRY), (-6, POWDER)):
        q = pth[i - 1:i + 2]
        strap(b, q, keys((0, .0785), (1, .0705)) if i == -8 else keys((0, .066), (1, .0555)), .0142, c, k=10, sq=.6)
    b.ball(0, .231, .717, .0085, BRASS, sub=2)
    # receiver
    def frame(t):
        side_loft(t, line([(-.05, .018), (-.02, .022), (.03, .026), (.09, .03), (.125, .036), (.15, .04)], 4), oval(1, 1, 18, 3), X, lambda k: (.018 + .006 * sin(PI * k), .024 + .017 * sin(PI * k * .9)))
        t.cyl(0, .045, .12, .021, .05, X, n=20, axis="z")
        t.ball(0, .066, .115, .023, X, sub=3, s=(1, .8, 1.2))
    cast(b, POWDER, frame, voxel=.0036, smooth=5, tris=900)
    for s in (1, -1):
        boss(b, s * .0215, .024, .05, [(.018, -.003), (.018, .002), (.0155, .0035), (.013, .002), (0, .003)], BRASS, s, n=20)
        for k in range(3):
            a = k * PI / 3
            b.beam((s * .0248, .024 - .0095 * sin(a), .05 - .0095 * cos(a)), (s * .0248, .024 + .0095 * sin(a), .05 + .0095 * cos(a)), .0018, .001, SNOW, bev=0)
        screw(b, (s * .0215, .03, .1), (s, 0, 0), .004)
        screw(b, (s * .019, .018, -.005), (s, 0, 0), .004)
    # barrel, through an eye in the tip of the ski
    b.lathe(0, .045, .15, [(.016, 0), (.016, .02), (.0135, .03), (.0125, .3), (.0118, .56), (.0165, .565), (.0178, .575), (.0168, .598), (.0138, .6), (.0085, .59), (0, .586)], BLUED, n=16, axis="z")
    b.lathe(0, .045, .7385, [(.0088, 0), (0, .001)], VOID, n=10, axis="z")
    with aim(b, (0, .045, .681), (0, .045 - .038, .681 + .045)):
        b.lathe(0, -.013, 0, [(.0135, 0), (.024, .002), (.0255, .006), (.0215, .009), (.0215, .018), (.0255, .021), (.024, .025), (.0135, .027)], BRASS, n=20)
    # thermometer: an ivory scale, a glass tube, a blue bulb
    b.box(0, .0575, .375, .044, .006, .42, SCALE_I, bev=.0022)
    for s in (1, -1):
        b.box(s * .023, .0572, .375, .003, .009, .426, BRASS, bev=.001)
    b.box(0, .0572, .586, .049, .013, .007, BRASS, bev=.0015)
    for i in range(25):
        z = .185 + .0157 * i
        big = i % 4 == 0
        for s in (1, -1):
            b.box(s * (.0148 - (0 if big else -.0022)), .0634, z, .0108 if big else .0058, .0008, .0022, INK if z > .33 else MERC.but(glow=0), bev=0)
    b.tube([(0, .0665, .15), (0, .0665, .566)], .0066, M("cfe6ee", .1, .1, wear=0), n=8)
    b.ball(0, .0665, .567, .007, M("cfe6ee", .1, .1, wear=0), sub=1)
    b.ball(0, .075, .134, .0235, MERC, sub=3, s=(1, .85, 1.1))
    b.ball(-.007, .0885, .129, .0045, Mat("e8f6ff", .2, glow=.5, wear=0, dirt=0, vary=0), sub=1, s=(1, .5, 1.4))
    b.torus(0, .068, .134, .0245, .003, BRASS, n=22, k=6)
    c = g.part("mercury", (0, .0695, .134), dict(kind="beat", size=-.32))
    c.tube([(0, 0, .01), (0, 0, .345)], .0054, MERC, n=6)
    c.ball(0, 0, .345, .0054, MERC, sub=1)
    # bindings: leather round ski and barrel, a buckle on the side
    def binding(z, w, y0, y1):
        o = oval(1, 1, 20, 3.2)
        P = [(x * .0315, (y0 + y1) / 2 + y * (y1 - y0) / 2, z) for x, y in o]
        strap(b, P + [P[0]], w, .0042, CHERRY, side=Z, k=8)
        for s in (1, -1):
            b.box(s * .034, (y0 + y1) / 2 - .012, z, .003, .003, w * 1.3, BRASS, bev=.0008)
            b.box(s * .034, (y0 + y1) / 2 + .009, z, .003, .003, w * 1.3, BRASS, bev=.0008)
            for q in (-1, 1):
                b.box(s * .034, (y0 + y1) / 2 - .012, z + q * w * .62, .003, .024, .003, BRASS, bev=.0008)
            b.beam((s * .0345, (y0 + y1) / 2 - .002, z), (s * .0345, (y0 + y1) / 2 + .011, z), .003, .002, BRASS, bev=0)
    binding(.2, .022, -.03, .0555)
    binding(.44, .022, -.026, .0555)
    # the neck and the snowshoe
    loft(b, [(0, .02, -.035, .0185, .023), (0, .006, -.07, .0165, .0195), (0, -.004, -.11, .0165, .019), (0, -.01, -.15, .013, .022), (0, -.012, -.175, .009, .012)], ASH_D, n=14, step=4)
    F = curve([(0, -.012, -.105), (0, .018, -.165), (0, .05, -.24), (0, .053, -.32), (0, .028, -.385), (0, -.03, -.413), (0, -.094, -.398), (0, -.124, -.34), (0, -.108, -.26), (0, -.061, -.175), (0, -.018, -.105)], 3)
    strap(b, F, .027, .0145, ASH, k=10, sq=.65)
    strap(b, [(0, .045, -.226), (0, -.02, -.232), (0, -.09, -.234)], .021, .011, ASH_D, k=8)
    strap(b, [(0, .045, -.35), (0, -.03, -.355), (0, -.116, -.355)], .021, .011, ASH_D, k=8)

    def inside(z):
        ys = []
        for p, q in zip(F, F[1:]):
            if (p[2] - z) * (q[2] - z) <= 0 and p[2] != q[2]:
                ys.append(p[1] + (q[1] - p[1]) * (z - p[2]) / (q[2] - p[2]))
        return (min(ys), max(ys)) if len(ys) > 1 else None

    def lace(slope, x):
        for i in range(-9, 16):
            seg = []
            for k in range(140):
                z = -.41 + .003 * k
                y = -.132 + slope * (z + .41) + .021 * i
                r = inside(z) if z < -.12 else None
                if r and r[0] < y < r[1]:
                    seg.append((x, y, z))
            if len(seg) > 3:
                b.tube([seg[0], seg[-1]], .0017, GUT, n=4)
    lace(.95, .002)
    lace(-.95, -.002)
    # a leather pad for the shoulder
    strap(b, F[10:20], .031, .0185, CHERRY, k=10, sq=.65)
    # lever: the clamp of a ski binding
    v = g.part("lever", (0, -.012, .07), dict(kind="swing", axis="x", angle=-.6, time=.3))
    side_loft(v, line([(0, .004), (.002, -.03), (-.012, -.056), (-.04, -.066), (-.075, -.064), (-.1, -.05), (-.122, -.045), (-.135, -.05)], 3), oval(1, 1, 10, 2.6), STEEL, lambda k: (.0085, .0044))
    v.cyl(-.019, 0, 0, .0075, .038, BRASS, n=12, axis="x", bev=.0015)
    v.ball(0, -.0515, -.138, .0085, CHERRY, sub=2)
    b.tube([(0, .0, .02), (0, -.018, .015), (0, -.034, .02)], .0032, BRASS, n=6)
    h = g.part("hammer", (0, .046, -.03), dict(kind="swing", axis="x", angle=.6, time=.12))
    side_loft(h, line([(0, 0), (-.006, .02), (-.02, .034), (-.034, .037)], 3), oval(1, 1, 8, 3), STEEL_D, lambda k: (.005 + .003 * k, .0065 - .003 * k))


# ================================================================ Figure Skater
KID = M("f3f0ec", .42, 0, vary=.03, scale=9, edge="ffffff")
ROSE = M("e59aa8", .5, 0, vary=.06, edge="ffd8de")
ROSE_D = M("b9566c", .55, 0, vary=.08, edge="eca0ae")
FUR = M("fbe9ec", .95, 0, vary=.08, scale=30, wear=0)
BLADE = M("dbe6ec", .28, .38, edge="ffffff", vary=.03)
LACE = M("e98ba0", .7, 0, vary=.04, wear=0)
DX = (0, .047, .315)


def split(m, co, no, keep, mat):
    """Another leather for a piece of the last casting: cut along a plane, everything on the far side of it that keep(p) agrees to"""
    bm, old, mm, soft = m.parts[-1]
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, dist=1e-5)
    two = bm.copy()
    ask = lambda f: (f.calc_center_median() - Vector(co)).dot(Vector(no)) > 0 and keep(f.calc_center_median())
    bmesh.ops.delete(two, geom=[f for f in two.faces if not ask(f)], context="FACES")
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if ask(f)], context="FACES")
    m.parts.insert(-1, (two, mat, mm.copy(), soft))


@fused("icebox+sawcaster", s=1.18, muzzle=[0, .047, .47], L=dict(p=[0, -.055, .19], n=[-.98, .06, -.1], d=[-.12, .05, 1]), mag=[.06, .055, .32], off=[.18, .06, 0], act=[.06, .128, -.03], back=[.06, .1, -.05], junk=[[0, .1, -.125], [.045, .06, -.06], [-.045, .06, -.06], [0, .02, .33]],
       flash=dict(kind="ring", col="#ffe0ea", size=.3), fx=[dict(kind="frost", at=[0, .047, .42], when="fire", col="#ffffff", n=6), dict(kind="spark", at=[0, .05, .44], when="fire", col="#d8f2ff", n=4)])
def figure_skater(g):
    """A white skate on a long runner. The two posts of the runner are where the hands go, and a snowflake spins in its toe."""
    b = g.body

    def boot(t):
        side_loft(t, line([(-.112, .058), (-.095, .058), (-.04, .058), (.03, .057), (.11, .053), (.19, .05), (.26, .047), (.305, .046), (.325, .045)], 4), oval(1, 1, 22, 2.5), X,
                  lambda k: (keys((0, .012), (.1, .032), (.3, .034), (.52, .036), (.75, .046), (.92, .04), (1, .02))(k), keys((0, .02), (.1, .038), (.35, .04), (.6, .04), (.8, .036), (.93, .029), (1, .015))(k)))
        side_loft(t, line([(-.04, .05), (-.036, .09), (-.036, .12), (-.034, .15), (-.034, .185), (-.036, .215), (-.037, .24)], 4), oval(1, 1, 22, 2.2), X, lambda k: (keys((0, .036), (.45, .032), (1, .044))(k), keys((0, .07), (.35, .062), (.55, .055), (1, .064))(k)))
        # instep
        loft(t, [(0, .15, .0, .03, .03), (0, .125, .05, .031, .034), (0, .1, .1, .033, .032), (0, .075, .17, .036, .028), (0, .062, .23, .036, .02)], X, n=16, step=4)
    cast(b, KID, boot, voxel=.0045, smooth=8, tris=1440, soft=70)
    from mathutils.bvhtree import BVHTree
    skin = BVHTree.FromBMesh(b.parts[-1][0])

    def on(x, k, up=.0):
        """A place on the front of the boot: k from the toe (0) to the top of the shin (1), x to the side"""
        a = PI / 2 - .12 - 1.25 * k ** 1.3
        c = Vector((x, .05 + .152 * max(0, (k - .35) / .65) ** 1.1, .2 - .24 * min(1, k * 1.5)))
        d = Vector((0, sin(a), cos(a)))
        h = skin.ray_cast(c + d * .4, -d)
        return h[0] + d * up
    # heel counter and toe cap in rose, a line of stitching beside each
    split(b, (0, .108, -.13), Vector((0, -.66, -.75)), lambda p: p.z < .03, ROSE)
    split(b, (0, .05, .222), Vector((0, .12, 1)), lambda p: True, ROSE)

    def stitch(co, no, off, box):
        """Runs a thread round the boot, off from a plane"""
        n = Vector(no).normalized()
        c = Vector(co) - n * off
        P = []
        e1 = X
        e2 = n.cross(e1).normalized()
        for i in range(25):
            a = 2 * PI * i / 24
            d = e1 * cos(a) + e2 * sin(a)
            h = skin.ray_cast(box + (c - box).dot(n) * n + d * .3, -d)
            if h[0]:
                P.append(h[0] + d * .0008)
        return P
    P = stitch((0, .05, .222), (0, .12, 1), .006, Vector((0, .055, .22)))
    b.tube([p for p in P if p.y > .028], .0014, ROSE_D, n=4)
    # sole and stacked heel plate
    sole = line([(-.108, 0), (-.095, .028), (-.04, .036), (.05, .034), (.13, .04), (.21, .05), (.28, .044), (.318, .02), (.326, 0)], 3)
    sole = [(x, z) for z, x in sole] + [(-x, z) for z, x in sole[1:-1][::-1]]
    b.prism(sole, .009, ROSE_D, y=.007, axis="y", bev=.0025)
    b.prism([(x * 1.03, .003 + z * 1.012) for x, z in sole], .0035, SNOW, y=.0155, axis="y", bev=0)
    # the runner: heel to toe, then up and round in a curl
    R = line([(-.125, -.142), (-.1, -.144), (.0, -.146), (.12, -.146), (.24, -.143), (.315, -.13), (.362, -.103), (.385, -.066), (.378, -.03), (.35, -.012), (.32, -.02), (.31, -.045), (.325, -.062), (.341, -.056)], 4)
    side_loft(b, R, [(-.0038, -.0118), (-.001, -.0155), (.001, -.0155), (.0038, -.0118), (.0038, .0125), (-.0038, .0125)], BLADE, lambda k: (1, 1 - .62 * max(0, (k - .5) / .5) ** 1.2), soft=30)
    b.ball(0, -.0555, .341, .0085, BLADE, sub=2)
    strap(b, [(0, p[1] + .0135 * (1 - .62 * max(0, (i / (len(R) - 1) - .5) / .5) ** 1.2), p[0]) for i, p in enumerate(R)][1:30:2], .0095, .005, SILVER_D, k=6)
    # rear post is the grip, front post the other hand's: rose leather, silver collars
    def post(z, top, w, d, lean):
        path = line([(z, top), (z - .002 * lean, -.03), (z - .006 * lean, -.07), (z - .012 * lean, -.112)], 3)
        side_loft(b, path, oval(1, 1, 12, 2.4), ROSE, lambda k: (w * (1 - .1 * sin(PI * k)), d * (1 + .12 * k + .05 * sin(PI * k * 2))), soft=60)
        for i in range(5):  # a white cord wound round it
            k = .14 + .175 * i
            y = top + (-.112 - top) * k
            with b.at(0, y, z - .012 * lean * k ** 1.5, rx=.12 * lean, s=(w * (1 - .1 * sin(PI * k)) / d, 1, 1.02 + .1 * k + .05 * sin(PI * k * 2))):
                b.torus(0, 0, 0, d * 1.05, .0026, KID, n=12, k=3)
        # the foot of the post spreads out on the runner
        side_loft(b, line([(z - .012 * lean, -.106), (z - .012 * lean, -.113), (z - .012 * lean, -.121), (z - .012 * lean, -.132)], 2), oval(1, 1, 12, 2.6), SILVER, lambda k: (w * (1.12 - .78 * k), d * (1.18 + .75 * k * k)))
        side_loft(b, [(z, top - .012), (z, top - .006), (z, top + .001)], oval(1, 1, 12, 2.6), SILVER, lambda k: (w * (1.08 + .35 * k), d * (1.08 + .5 * k)))
    post(-.004, .008, .0175, .0235, 1.)
    post(.19, .008, .015, .019, -.3)
    side_loft(b, line([(.118, .008), (.12, -.018), (.102, -.046), (.066, -.056), (.028, -.052), (.018, -.044)], 3), oval(1, 1, 8, 2.4), SILVER, lambda k: (.0055, .003))
    tr = g.part("trigger", (0, .002, .052), dict(kind="swing", axis="x", angle=.3, time=.16))
    side_loft(tr, line([(0, .006), (-.003, -.012), (-.002, -.026), (.007, -.038)], 3), oval(.0046, .0038, 6), ROSE_D)
    # laces up the front, silver eyelets
    ks = [.2, .32, .44, .56, .68, .79, .9]
    for k0, k1 in zip(ks, ks[1:]):
        for s in (1, -1):
            b.tube([on(s * .021, k0, .001), on(s * .009, (k0 * .7 + k1 * .3), .0035), on(-s * .009, (k0 * .3 + k1 * .7), .0035 + (.003 if s > 0 else 0)), on(-s * .021, k1, .001)], .0031, LACE, n=4)
    for k in ks:
        for s in (1, -1):
            q = on(s * .0225, k)
            b.ball(*q, .0048, SILVER, sub=1)
    y, z = on(0, .95, .004).yz
    # fur round the top, one soft roll
    def fur(t):
        for i in range(13):
            a = 2 * PI * i / 13
            t.ball(.045 * sin(a), .238 + .004 * (i % 2), -.036 + .064 * cos(a), .0195, X, sub=2, s=(1, .95 + .15 * (i % 3) / 2, 1))
    cast(b, FUR, fur, voxel=.0045, smooth=2, tris=640, soft=60)
    with b.at(0, .234, -.036, s=(.72, 1, 1)):
        b.lathe(0, 0, 0, [(.062, -.004), (.056, .008), (.04, .002), (0, -.004)], ROSE_D, n=14)
    # bow and pompoms
    for s in (1, -1):
        b.tube(curve([(0, y + .008, z + .009), (s * .022, y + .022, z + .016), (s * .038, y + .012, z + .018), (s * .024, y - .001, z + .014), (0, y + .006, z + .01)], 3), .003, LACE, n=4)
        p = g.part("pompom_" + ("left" if s > 0 else "right"), (s * .004, y + .006, z + .011), dict(kind="lag", axis="z" if s > 0 else "-z", angle=.5))
        p.tube(curve([(0, 0, 0), (s * .02, -.014, .014), (s * .034, -.038, .02)], 3), .0026, LACE, n=4)
        p.ball(s * .036, -.052, .02, .0185, FUR.but(color=(.93, .62, .69)), sub=2, bump=.25, bs=3., soft=70)
    b.ball(0, y + .007, z + .011, .0065, LACE, sub=1)
    # the key that winds it, on the ankle
    k = g.part("key", (.034, .128, -.03), dict(kind="step", axis="x", angle=round(PI, 4), time=.4))
    k.cyl(-.004, 0, 0, .0045, .026, SILVER, n=10, axis="x")
    for s in (1, -1):
        ring(k, (.021, 0, s * .0135), (1, 0, 0), .0105, .0032, SILVER, n=12, k=5)
    boss(b, .03, .128, -.03, [(.013, -.002), (.013, .004), (.0105, .006), (0, .006)], SILVER, 1, n=16)
    boss(b, -.03, .128, -.03, [(.013, -.002), (.013, .004), (.0105, .006), (0, .0065)], SILVER, -1, n=16)
    # jaws in the toe, and what they hold: a flake of steel
    b.lathe(DX[0], DX[1] + .008, DX[2], [(.03, 0), (.028, .012), (.018, .018), (.016, .024), (.009, .028), (0, .029)], SILVER, n=16)
    b.lathe(DX[0], DX[1] - .034, DX[2], [(0, 0), (.016, .002), (.026, .012), (.03, .026)], SILVER, n=16)
    d = g.part("flake", DX, dict(kind="spin", axis="y", idle=.12, fire=5, also=dict(kind="drop", by=[0, 0, .2])))
    flake(d, .128)
    loose.figure_skater(g.loose("x_blade"), BLADE, SILVER, ROSE)


def flake(d, r):
    """A blade cut like a snowflake: a toothed rim, six arms, each with its feathers"""
    n = 36
    o = []
    for i in range(n):
        a = 2 * PI * i / n
        big = 1.0 if i % 6 else 1.09
        o += [(r * .93 * cos(a - .05), r * .93 * sin(a - .05)), (r * big * cos(a + .03), r * big * sin(a + .03))]
    inn = [(r * .8 * cos(2 * PI * (i + .5) / 72 - .05), r * .8 * sin(2 * PI * (i + .5) / 72 - .05)) for i in range(72)]
    vs, fs = [], []
    for y, k in ((.0008, 0), (-.0008, 1)):
        vs += [(x, y, z) for x, z in o]
    vs += [(x, .0032, z) for x, z in inn] + [(x, -.0032, z) for x, z in inn]
    N = 72
    for i in range(N):
        j = (i + 1) % N
        fs += [(i, j, 2 * N + j, 2 * N + i), (N + j, N + i, 3 * N + i, 3 * N + j), (i, N + i, N + j, j), (2 * N + i, 2 * N + j, 3 * N + j, 3 * N + i)]
    solid(d, vs, fs, BLADE, soft=25)
    d.lathe(0, -.0055, 0, [(0, 0), (.026, 0), (.028, .0025), (.028, .0085), (.026, .011), (0, .011)], ROSE, n=18)
    for i in range(6):
        a = i * PI / 3
        u, v = Vector((cos(a), 0, sin(a))), Vector((-sin(a), 0, cos(a)))
        d.beam(u * .02, u * r * .84, .0085, .0056, SILVER, bev=0)
        for q, L in ((.36, .024), (.54, .031), (.7, .02)):
            for s in (1, -1):
                d.beam(u * r * q, u * (r * q + L * .72) + v * s * L * .72, .0055, .0044, SILVER, bev=0)


# ================================================================ Hailstorm
NAVY = M("223a74", .62, .02, vary=.08, scale=12, edge="7f9fd8")
NAVY_L = M("3560ae", .62, .02, vary=.08, scale=12, edge="a8c6f0")
BAMBOO = M("d9b46a", .42, 0, vary=.12, scale=8, edge="f8e2a8")
BAMBOO_D = M("a67d3c", .5, 0, vary=.1, edge="e0bf7c")
HAIL = M("eef6fa", .3, 0, vary=.05, glow=.06, edge="ffffff", ao=.9)


@fused("icebox+scattergun", muzzle=[0, .03, .58], L=dict(p=[0, -.004, .272]), sight=[0, .14, .0], butt=[0, -.02, -.36], mag=[.05, .05, .1], off=[.14, .0, .0], act=[0, .05, .24], junk=[[0, .06, .335], [.03, .03, .335], [-.03, .03, .335], [0, .03, -.09]],
       flash=dict(kind="fan", col="#e4f5ff", size=.6), fx=[dict(kind="frost", at=[0, .03, .5], when="fire", col="#e8f8ff", n=8), dict(kind="spark", at=[0, .03, .52], when="fire", col="#ffffff", n=6), dict(kind="drip", at=[0, -.12, .5], when="always", col="#bfe4ff", n=1)])
def hailstorm(g):
    """An umbrella the wind has turned inside out. Its handle is the stock, and in the cage in the middle there is enough hail for a bad afternoon."""
    b = g.body
    A = .03
    # the crook: bamboo, bent back and under into the shoulder
    P = line([(.02, .024), (-.05, .013), (-.12, .006), (-.2, .004), (-.265, .002), (-.325, -.012), (-.36, -.05), (-.35, -.096), (-.308, -.122), (-.262, -.114)], 3)
    side_loft(b, P, oval(1, 1, 12), BAMBOO, lambda t: .0168 + .0018 * cos(t * 9) + .0024 * min(1, t * 1.6), soft=60)
    P = [Vector((0, y, z)) for z, y in P]
    for i in (4, 8, 12, 16, 20, 24):
        d = (P[i + 1] - P[i - 1]).normalized()
        with aim(b, P[i], P[i] + d):
            b.lathe(0, 0, 0, [(.0165, -.0055), (.0213, -.0015), (.0213, .0015), (.0165, .0055)], BAMBOO_D, n=14)
    e = (P[-1] - P[-2]).normalized()
    with aim(b, P[-1], P[-1] + e):
        b.lathe(0, -.012, 0, [(.019, 0), (.0225, .002), (.0225, .012), (.02, .02), (.0105, .026), (0, .027)], NICKEL, n=16)
    # collars before and behind the cage
    RC, ZC = .091, .1
    for z, f in ((ZC - .0905, 1), (ZC + .0905, -1)):
        with b.at(0, A, z, ry=0 if f > 0 else PI):
            b.lathe(0, 0, 0, [(.0185, -.028), (.0225, -.024), (.0225, -.01), (.03, -.003), (.05, .01), (.058, .015), (.06, .02), (.056, .0245), (.02, .02)], NICKEL, n=24, axis="z")
            for k in range(8):
                a = 2 * PI * k / 8
                b.ball(.0425 * cos(a), .0425 * sin(a), .0045, .0028, BAMBOO_D, sub=1)
    # the cage
    C = (0, A, ZC)
    for i in range(10):
        a = 2 * PI * i / 10 + PI / 10
        b.tube([(RC * sin(t) * cos(a), A + RC * sin(t) * sin(a), ZC - RC * cos(t)) for t in [math.radians(38 + 104 * k / 7) for k in range(8)]], .0028, NICKEL, n=5)
    b.torus(0, A, ZC, RC + .0005, .0036, NICKEL, n=32, k=6, axis="z")
    # the hail in it
    w = g.part("hail", C, dict(kind="step", axis="z", angle=.7854, time=.22))
    w.ball(0, 0, 0, .066, M("6d98c4", .6, 0, wear=0), sub=2)
    N = 46
    for i in range(N):
        y = 1 - 2 * (i + .5) / N
        a = i * 2.39996
        q = math.sqrt(1 - y * y)
        if abs(y) > .84:
            continue
        r = .0155 + .003 * ((i * 7) % 5) / 4
        u = Vector((q * cos(a), q * sin(a), y))
        stone(w, u * .0675, u, r)
    # barrel: bamboo shaft inside a nickel tube, then the runner of the umbrella
    b.lathe(0, A, .208, [(.02, 0), (.0225, .004), (.0225, .27), (.0275, .276), (.0285, .285), (.0265, .292), (.021, .29), (.018, .27), (0, .268)], NICKEL, n=20, axis="z")
    # fore end
    f = g.part("pump", (0, A, .272), dict(kind="slide", by=[0, 0, -.022], back=.3))
    pr = [(.0232, -.044), (.03, -.042)]
    for k in range(5):
        z = -.034 + .017 * k
        pr += [(.0335, z - .004), (.0345, z + .001), (.0302, z + .007)]
    f.lathe(0, 0, 0, pr + [(.03, .044), (.0232, .046)], BAMBOO, n=18, axis="z", soft=60)
    # canopy
    canopy(g)
    # trigger
    trigger(b, z=-.006, y=.004, mat=NICKEL, guard=None)
    side_loft(b, line([(.034, -.022), (.034, -.045), (.018, -.06), (-.008, -.056), (-.024, -.034), (-.034, .0)], 3), oval(1, 1, 8, 2.4), NICKEL, lambda k: (.006, .0032))
    # the strap that never stays done up
    t = g.part("strap", (0, .009, .348), dict(kind="lag", axis="x", angle=.4))
    strap(t, curve([(0, .0, 0), (0, -.03, .004), (0, -.06, -.004), (0, -.085, .004)], 4), .012, .0024, NAVY, k=6)
    t.lathe(0, -.079, .0045, [(.0065, 0), (.0065, .002), (0, .003)], NICKEL, n=10, axis="z")


def stone(m, p, d, r):
    """A hailstone, the half of it that shows"""
    with aim(m, p, Vector(p) + Vector(d)):
        m.lathe(0, 0, 0, [(r * .95, -r * .3), (r, 0), (r * .72, r * .68), (0, r)], HAIL, n=8, soft=179)


def canopy(g):
    """Eight ribs and the cloth between them, blown forward"""
    A = .03
    c = g.part("canopy", (0, A, .378), dict(kind="slide", by=[0, 0, .035], back=.32, also=dict(kind="beat", size=.02)))
    prof = [(.024, 0), (.05, .012), (.088, .04), (.13, .072), (.168, .108), (.196, .15)]
    n, K = 8, 5
    c.lathe(0, 0, -.012, [(.0265, 0), (.031, .003), (.031, .02), (.0265, .024)], NICKEL, n=20, axis="z")

    def pt(i, k, j):
        """i: rib, k: across the gore 0 to K, j: out along the profile"""
        r, z = prof[j]
        a = 2 * PI * (i + k / K) / n + PI / 8
        sag = sin(PI * k / K)
        q = j / (len(prof) - 1)
        r2 = r * (1 - (.10 * q + .045) * sag)
        return (r2 * cos(a), r2 * sin(a), z - .03 * q * q * sag + .012 * q * sag)
    for i in range(n):
        for side_, off in ((0, 0), (1, .003)):
            vs, fs = [], []
            for j in range(len(prof)):
                for k in range(K + 1):
                    x, y, z = pt(i, k, j)
                    vs.append((x, y, z + off))
            for j in range(len(prof) - 1):
                for k in range(K):
                    a = j * (K + 1) + k
                    q = (a, a + 1, a + K + 2, a + K + 1)
                    fs.append(q if side_ else q[::-1])
            c.faces(vs, fs, (NAVY_L if i % 2 else SNOW) if side_ else (NAVY if i % 2 else NAVY_L), soft=70)
        # rib and its stretcher
        a = 2 * PI * i / n + PI / 8
        u = Vector((cos(a), sin(a), 0))
        c.tube([u * (r + .001) + Z * (z - .003) for r, z in prof] + [u * .214 + Z * .176], .0032, BAMBOO, n=6, r2=.0022)
        c.ball(*(u * .216 + Z * .179), .0066, NICKEL, sub=1)
        c.tube([u * .03 + Z * .055, u * .124 + Z * .071], .0022, NICKEL, n=5)
    # a drift of hail that has collected in the bottom of it
    for a, r, z, q in ((-1.57, .098, .062, .0115), (-1.35, .112, .072, .0095), (-1.8, .115, .076, .0105), (-1.6, .135, .09, .009), (-1.28, .135, .093, .008), (-1.98, .1, .066, .0085)):
        stone(c, (r * cos(a), r * sin(a), z), (0, .9, .45), q)
    c.lathe(0, 0, .046, [(.0235, 0), (.033, .002), (.033, .012), (.0235, .014)], NICKEL, n=20, axis="z")
