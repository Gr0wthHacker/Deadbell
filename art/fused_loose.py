"""What the fused guns throw: the blade of a sawcaster (x_blade) and the round of a thumper (x_bomb), one function each.

A blade lies flat, spins about Y and is about .2 from its middle to its teeth. A bomb tumbles about its own middle and is about .3 long.
Both are seen from high above and in motion, so they are one clear outline in two or three colors of their gun. The surfaces come from the gun that calls."""
from fuse_lib import *

TAU = 2 * PI


def hooked(r, n, bite=.16):
    """The outline of a saw blade with n hooked teeth, seen from above"""
    return [(r * k * sin(TAU * (i + da) / n), r * k * cos(TAU * (i + da) / n)) for i in range(n) for da, k in ((0, 1), (.22, 1 - bite), (.72, 1 - bite * .7))]


def flat_ring(m, O, ri, th, mat, thin=.35):
    """A flat ring: any outline outside, a circle inside. thin: how sharp its outer edge is"""
    N, vs, fs = len(O), [], []
    for y in (th / 2, -th / 2):
        vs += [(x, y * thin, z) for x, z in O]
        vs += [(x * ri / math.hypot(x, z), y, z * ri / math.hypot(x, z)) for x, z in O]
    for i in range(N):
        j = (i + 1) % N
        fs += [(i, j, N + j, N + i), (2 * N + i, 2 * N + j, 3 * N + j, 3 * N + i), (i, j, 2 * N + j, 2 * N + i), (N + i, N + j, 3 * N + j, 3 * N + i)]
    solid(m, vs, fs, mat, soft=25)


def band(m, r0, r1, h, mat, n=20):
    """A flat hoop round the middle, proud of the blade on both sides"""
    m.lathe(0, 0, 0, [(r0, -h), (r1, -h), (r1, h), (r0, h), (r0, -h)], mat, n=n, soft=30)


def spokes(m, n, r0, r1, w, h, mat, turn=0.):
    for i in range(n):
        a = TAU * i / n + turn
        m.beam((r0 * sin(a), 0, r0 * cos(a)), (r1 * sin(a), 0, r1 * cos(a)), h, w, mat, bev=0)


# ---------------------------------------------------------------- blades
def saw_gun(m, steel, red, cream):
    """The flywheel of the gun in small: a cream face with a red line round it"""
    m.prism(hooked(.205, 14), .012, steel, y=-.006, axis="y", bev=0)
    m.lathe(0, 0, 0, [(0, -.015), (.1, -.013), (.12, -.006), (.12, .006), (.1, .013), (0, .015)], cream, n=18)
    band(m, .1, .121, .0142, red, 18)
    m.lathe(0, 0, 0, [(0, -.024), (.03, -.021), (.034, -.012), (.034, .012), (.03, .021), (0, .024)], red, n=10)


def millwheel(m, oak, slate, brass):
    """A mill wheel that has come off: eight paddles on a slate rim"""
    band(m, .128, .154, .018, slate, 24)
    spokes(m, 4, .02, .135, .018, .016, oak, PI / 8)
    for i in range(8):
        with m.at(0, 0, 0, ry=TAU * i / 8):
            m.box(0, -.03, .172, .062, .012, .075, oak, bev=0, rz=.5)
    m.lathe(0, 0, 0, [(0, -.03), (.03, -.026), (.036, -.01), (.036, .01), (.03, .026), (0, .03)], brass, n=12)


def cleaver(m, steel, bright, red):
    """The kitchen drawer throws its cleaver, end over end"""
    m.prism([(-.045, .0), (-.05, .19), (-.032, .205), (.062, .195), (.07, .02), (.045, .0), (.0, -.012)][::-1], .012, steel, y=-.006, axis="y", bev=.002)
    for y in (.0062, -.0082):
        m.prism([(.05, .012), (.047, .188), (.063, .194), (.071, .02)], .002, bright, y=y, axis="y", bev=0)
        m.cyl(-.024, y, .172, .012, .002, HOLE, n=9)
    m.lathe(0, 0, -.185, [(0, 0), (.02, .004), (.026, .02), (.019, .06), (.024, .11), (.02, .165), (.014, .175)], red, n=10, axis="z")
    m.cyl(0, 0, -.02, .023, .02, bright, n=10, axis="z")


def double_sawcaster(m, steel, blue, orange):
    """A wide toothed ring with an upright blade in it, like a planet and its ring"""
    flat_ring(m, hooked(.215, 12, .18), .145, .012, steel)
    band(m, .142, .164, .0085, orange, 18)
    sawdisc(m, 0, 0, 0, .118, 10, .01, blue, bite=.16)
    m.cyl(-.146, 0, 0, .009, .292, steel, n=6, axis="x")
    m.ball(0, 0, 0, .05, orange, sub=2)


def buzzbolt(m, star, white, edge, green, brass):
    """The white blade with three bent arms: it turns about its hub"""
    m.prism(star(.232, .044, False, 6), .008, edge, y=-.008, axis="y", bev=0)
    m.prism(star(.222, .034, False, 6), .012, white, y=-.001, axis="y", bev=0)
    m.lathe(0, 0, 0, [(0, -.018), (.04, -.014), (.048, -.004), (.048, .012), (.036, .019), (.0, .022)], green, n=16)
    m.lathe(0, .0185, 0, [(.02, 0), (.02, .006), (0, .007)], brass, n=10)


def catherine_wheel(m, violet, gold, cream, flame):
    """A pinwheel: gold wound into violet, six rockets that burn at the rim"""
    m.lathe(0, 0, 0, [(0, -.012), (.13, -.012), (.142, 0), (.13, .012), (0, .012)], violet, n=18)
    T, K = 2.2, 24
    m.tube([((.035 + .088 * i / K) * sin(TAU * T * i / K), .012, (.035 + .088 * i / K) * cos(TAU * T * i / K)) for i in range(K + 1)], .0095, gold, n=4)
    m.lathe(0, 0, 0, [(0, -.02), (.03, -.012), (.03, .016), (.018, .024), (0, .027)], gold, n=10)
    for i in range(6):
        a = i * TAU / 6
        with m.at(.142 * sin(a), 0, .142 * cos(a), ry=a + 1.05):
            m.cyl(0, 0, -.035, .02, .06, cream if i % 2 else gold, n=6, axis="z")
            loft(m, [(0, 0, .024, .012, .012), (0, 0, .045, .02, .017), (-.012, 0, .075, .014, .012), (-.034, 0, .108, .001, .001)], flame, n=5, step=1, soft=80)


def dynamo(m, steel, blue, red, gold, spark):
    """The blade between the poles: open in the middle, blue one way round and red the other"""
    flat_ring(m, hooked(.21, 12, .17), .138, .012, steel)
    for s, c in ((0, blue), (PI, red)):
        P = [(.146 * sin(s + PI * i / 8), 0, .146 * cos(s + PI * i / 8)) for i in range(9)]
        strap(m, P, .026, .021, c, side=Y, k=4, sq=1)
    spokes(m, 6, .03, .136, .016, .011, steel)
    m.lathe(0, 0, 0, [(0, -.022), (.034, -.018), (.05, -.008), (.05, .008), (.034, .018), (.016, .021), (0, .026)], gold, n=14)
    for i in range(3):
        a = TAU * (i + .5) / 3
        m.ball(.146 * sin(a), .011, .146 * cos(a), .012, spark, sub=1)


def lawn_care(m, sharp, red, green, cream):
    """Five curved mower blades fanned out from the axle"""
    for i in range(5):
        vs, N = [], 6
        for k in range(N + 1):
            t = k / N
            r, a, w = .035 + .185 * t, TAU * i / 5 + .95 * t ** 1.3, .03 + .012 * sin(PI * t) - .014 * t * t
            d, n = Vector((sin(a), 0, cos(a))), Vector((cos(a), 0, -sin(a)))
            # the leading side is lower, like the vane of a fan
            vs += [tuple(d * r + n * w + Y * -.016), tuple(d * r + n * w * .9 + Y * -.008), tuple(d * r - n * w + Y * .016), tuple(d * r - n * w + Y * .007)]
        fs = [(k * 4 + j, k * 4 + (j + 1) % 4, k * 4 + 4 + (j + 1) % 4, k * 4 + 4 + j) for k in range(N) for j in range(4)] + [(0, 1, 2, 3), tuple(N * 4 + j for j in range(4))]
        solid(m, vs, fs, sharp, soft=30)
    band(m, .098, .114, .019, red, 20)
    m.lathe(0, 0, 0, [(0, -.028), (.04, -.024), (.052, -.01), (.052, .012), (.04, .025), (.022, .028)], green, n=14)
    m.lathe(0, .026, 0, [(.024, 0), (.02, .008), (0, .01)], cream, n=10)


def figure_skater(m, steel, silver, rose):
    """The snowflake: a toothed rim and six feathered arms that reach out past it"""
    flat_ring(m, [((.178 if i % 2 else .166) * sin(TAU * i / 24), (.178 if i % 2 else .166) * cos(TAU * i / 24)) for i in range(24)], .142, .011, steel)
    for i in range(6):
        a = i * PI / 3
        u, v = Vector((sin(a), 0, cos(a))), Vector((cos(a), 0, -sin(a)))
        m.beam(u * .03, u * .222, .017, .02, silver, bev=0)
        for q, L in ((.082, .036), (.17, .04)):
            for s in (1, -1):
                m.beam(u * q, u * (q + L * .7) + v * s * L * .8, .014, .013, silver, bev=0)
    m.lathe(0, 0, 0, [(0, -.018), (.036, -.014), (.042, 0), (.036, .014), (0, .018)], rose, n=12)


# ---------------------------------------------------------------- bombs
def stove(m, coal, ember, ember_y):
    """A ball of coals, alight inside: it glows between the lumps"""
    m.ball(0, 0, 0, .112, ember, sub=2)
    for i in range(13):
        y = 1 - 2 * (i + .5) / 13
        a, q = i * 2.4, math.sqrt(1 - y * y)
        m.ball(.092 * q * cos(a), .092 * y, .092 * q * sin(a), .054 - .004 * (i % 3), coal, sub=1, bump=.35, bs=9, soft=20)
    for i in range(3):
        a = i * TAU / 3 + .4
        m.ball(.128 * cos(a), .03 * (i - 1), .128 * sin(a), .02, ember_y, sub=1)


def storm(m, cloud, light, white):
    """The weather let out of the can: a dark blue ball with lightning wound round it"""
    R = .145
    m.lathe(0, 0, 0, [(R * sin(PI * i / 9), -R * cos(PI * i / 9)) for i in range(10)], cloud, n=16, soft=80)
    for k in range(3):
        pts = []
        for i in range(10):
            e, q = .15 + 2.75 * i / 9, TAU * k / 3 + 2.6 * i / 9 + (.2 if i % 2 else -.2)
            pts.append((R * 1.01 * sin(e) * cos(q), R * 1.01 * cos(e), R * 1.01 * sin(e) * sin(q)))
        m.tube(pts, .0125, light if k else white, n=4, r2=.005)
    m.ball(0, R, 0, .025, white, sub=1)
    m.ball(0, -R, 0, .025, white, sub=1)


def double_round(m, blue, ivory, bronze):
    """Two shells back to back, one blue pot each, an ivory nose at both ends"""
    for s in (0, PI):
        with m.at(0, 0, 0, ry=s):
            m.lathe(0, 0, .012, [(.074, 0), (.08, .02), (.08, .075), (.074, .09)], blue, n=14, axis="z")
            m.lathe(0, 0, .098, [(.077, -.012), (.086, -.008), (.086, .01), (.077, .014), (.066, .014)], bronze, n=14, axis="z")
            m.lathe(0, 0, .108, [(.068, 0), (.064, .024), (.044, .046), (.018, .055)], ivory, n=14, axis="z")
            m.lathe(0, 0, .158, [(.02, 0), (.017, .012), (0, .014)], bronze, n=8, axis="z")
    m.lathe(0, 0, 0, [(.074, -.016), (.088, -.012), (.088, .012), (.074, .016)], bronze, n=14, axis="z")


def snow_globe(m, sky, snow, foot, gold, wall, window, fir):
    """A globe to fit the palm: only the far wall of the glass is drawn, so the house in it shows from any side"""
    R, n, rows, vs, fs = .128, 14, 8, [], []
    for i in range(rows + 1):
        e = -.95 + (PI / 2 + .95 - .02) * i / rows
        vs += [(R * cos(e) * cos(TAU * k / n), .03 + R * sin(e), R * cos(e) * sin(TAU * k / n)) for k in range(n)]
    for i in range(rows):
        fs += [(i * n + k, i * n + (k + 1) % n, i * n + n + (k + 1) % n, i * n + n + k) for k in range(n)]
    m.faces(vs, fs, sky, soft=80)
    m.lathe(0, -.03, 0, [(.112, -.002), (.07, .008), (0, .014)], snow, n=14)
    m.box(-.012, -.022, 0, .07, .062, .058, wall, bev=0)
    m.prism([(-.055, .036), (.031, .036), (-.012, .082)], .07, snow, axis="z", bev=0)
    for s in (1, -1):
        m.box(-.012, .0, s * .0295, .024, .024, .002, window, bev=0)
    m.cyl(.058, -.024, .012, .034, .09, fir, n=7, r2=.001)
    m.lathe(0, -.128, 0, [(0, 0), (.102, 0), (.108, .012), (.092, .034), (.084, .05)], foot, n=16)
    m.lathe(0, -.082, 0, [(.08, -.006), (.093, -.002), (.093, .01), (.08, .014)], gold, n=16)
