import math
from kit import model
from kit_mats import *
from kit_street import crate_at
from meshlib import PI, Mat


@model()
def breaker(m):
    G = Mat("6f8f86", .5, .2, vary=.08, wear=.65, rust=.16, streak=.25)
    m.box(0, 0, 0, .96, .1, .58, CONC_D, bev=.02); m.box(0, .1, 0, .9, 1.62, .48, G, bev=.03, cut=.5); m.box(0, 1.72, 0, 1.0, .07, .6, G, bev=.025, rx=.04)
    m.box(-.24, .2, .245, .38, 1.4, .025, G.but(color="7d9d93"), bev=.012); m.box(.22, .2, .245, .42, 1.4, .02, STEEL_D, bev=.008)
    m.prism([(-.12, -.1), (.12, -.1), (0, .13)], .012, HAZ_Y, x=-.24, y=1.2, z=.262, bev=0); m.prism([(-.03, -.07), (.02, -.0), (-.01, .0), (.025, .08), (-.025, .01), (.005, .01)], .012, HAZ_K, x=-.24, y=1.2, z=.27, bev=0)
    for k in range(4):
        m.box(-.24, .3 + k * .06, .262, .26, .025, .01, HAZ_K, bev=0)
    # big throw lever
    m.box(.22, .85, .27, .2, .46, .05, HAZ_K, bev=.015); m.beam((.22, 1.0, .3), (.22, 1.32, .5), .05, .05, STEEL); m.cyl(.13, 1.33, .5, .04, .18, RED, n=7, axis="x", bev=.01)
    for i in range(3):
        m.cyl(.09 + i * .13, 1.5, .25, .035, .02, [LIT_R, LIT.but(color="ffb030"), Mat("3a6a4a", .4)][i], n=8, axis="z")
    for i in range(4):
        m.box(.08 + .094 * i, .4, .262, .06, .26, .03, HAZ_K if i != 2 else RED, bev=.006); m.box(.08 + .094 * i, .55 if i != 2 else .43, .285, .035, .05, .03, CREAM, bev=0)
    for x in (-.3, 0, .3):
        m.lathe(x, 1.78, -.05, [(.06, 0), (.09, .03), (.055, .07), (.085, .11), (.05, .15), (.03, .2), (0, .2)], TEAL.but(rough=.2), n=8)
        m.tube([(x, 1.96, -.05), (x * 1.1, 2.06, -.16), (x * 1.2, 1.5, -.3), (x * 1.2, .1, -.3)], .018, RUBBER, n=4)


@model(ao_dist=.6)
def vault(m):
    S = Mat("7f8c94", .4, .45, vary=.08, wear=.75, rust=.06)
    for x in (-.86, .86):
        m.box(x, 0, -.1, .28, 2.0, .7, CONC, bev=.03, cut=.5)
    m.box(0, 1.76, -.1, 2.0, .26, .7, CONC, bev=.03, cut=.5); m.box(0, 0, -.1, 1.5, .1, .7, CONC_D, bev=.02); m.box(0, .1, -.3, 1.46, 1.68, .3, S, bev=.02)
    m.cyl(0, .93, -.16, .74, .16, STEEL_D, n=20, axis="z", bev=.03); m.cyl(0, .93, -.02, .64, .12, S, n=20, axis="z", bev=.035); m.cyl(0, .93, .09, .45, .04, S.but(color="93a0a6"), n=18, axis="z", bev=.015)
    for i in range(10):
        a = i * PI / 5
        m.cyl(.55 * math.cos(a), .93 + .55 * math.sin(a), .1, .04, .035, BRONZE, n=6, axis="z"); m.cyl(.7 * math.cos(a), .93 + .7 * math.sin(a), 0, .035, .05, STEEL, n=6, axis="z")
    with m.at(-.18, .98, .2):
        m.torus(0, 0, 0, .2, .022, BRONZE, n=14, k=5, axis="z")
        for k in range(3):
            a = k * PI / 3 + .3
            m.rod((.27 * math.cos(a), .27 * math.sin(a), 0), (-.27 * math.cos(a), -.27 * math.sin(a), 0), .018, BRONZE, 5)
        m.cyl(0, 0, -.1, .05, .14, STEEL, n=8, axis="z")
    m.cyl(-.2, 1.28, .12, .07, .03, WHITE, n=12, axis="z")
    for y in (.4, 1.4):
        m.box(.62, y, .02, .2, .14, .12, STEEL_D, bev=.02)
    # drill rig clamped on
    with m.at(.24, .72, .13):
        m.cyl(0, 0, 0, .025, .3, STEEL, n=6, axis="z", r2=.03); m.cyl(0, 0, .22, .09, .34, ORANGE, n=10, axis="z", bev=.02); m.box(0, -.3, .4, .12, .3, .12, HAZ_K, bev=.02); m.box(0, .08, .4, .14, .1, .22, ORANGE, bev=.02)
        m.beam((-.16, -.72, .62), (0, -.05, .45), .045, .045, STEEL); m.beam((.16, -.72, .62), (0, -.05, .45), .045, .045, STEEL); m.beam((0, -.72, .1), (0, -.1, .35), .045, .045, STEEL)
        m.cyl(0, .19, .42, .03, .03, LIT_R, n=6); m.cyl(0, 0, -.02, .055, .012, LIT.but(color="ff8a2a"), n=8, axis="z")
        m.tube([(0, -.3, .42), (.12, -.62, .5), (.4, -.7, .5), (.5, -.7, .2)], .02, RUBBER, n=4)


@model()
def cell(m):
    m.box(0, 0, 0, .5, .1, .38, STEEL_D, bev=.02); m.box(0, .5, 0, .5, .1, .38, STEEL_D, bev=.02)
    m.cyl(0, .1, 0, .15, .4, LIT_C.but(color="1fb6ea", glow=1), n=10, cut=.2); m.cyl(0, .22, 0, .16, .025, BRONZE, n=10); m.cyl(0, .36, 0, .16, .025, BRONZE, n=10)
    for x in (-.2, .2):
        for z in (-.14, .14):
            m.box(x, .1, z, .05, .4, .05, HAZ_Y, bev=.01)
        m.tube([(x * 1.2, .16, -.1), (x * 1.6, .2, -.1), (x * 1.6, .2, .1), (x * 1.2, .16, .1)], .02, RUBBER, n=5)
    m.tube([(-.16, .6, 0), (-.13, .72, 0), (.13, .72, 0), (.16, .6, 0)], .024, BRONZE, n=6)
    m.box(0, .02, .195, .3, .06, .01, HAZ_Y, bev=0)
    for x in (-.1, 0, .1):
        m.box(x, .02, .202, .04, .06, .006, HAZ_K, bev=0, rz=.4)
    m.cyl(.16, .6, .1, .025, .04, LIT_G, n=6); m.cyl(-.16, .6, .1, .035, .06, RED, n=7)


@model(seed=9, ao_dist=.5)
def nest(m):
    F = Mat("8c5a63", .5, vary=.25, scale=3, wear=0, dirt=0); F2 = F.but(color="a8766f"); D = F.but(color="5f4553")
    GL = Mat("7be02c", .4, glow=.95, vary=.2, wear=0, dirt=0)
    m.ball(0, .22, 0, .75, D, sub=2, s=(1.05, .42, 1.05), bump=.6, bs=2.2, flat=-.21)
    for i, (x, z, r, h) in enumerate(((0, 0, .46, .62), (.42, .18, .28, .4), (-.36, .3, .3, .42), (-.28, -.36, .3, .46), (.3, -.38, .26, .4))):
        m.ball(x, h * .62, z, r, F if i % 2 == 0 else F2, sub=2, s=(.92, h / r * .95, .92), bump=.35, bs=2.5, soft=60)
        # mouth of each pod glows
        y = h * 1.42
        m.lathe(x, y - .06, z, [(r * .74, -.05), (r * .66, .06), (r * .54, .1), (r * .46, .03)], F2, n=9); m.lathe(x, y - .05, z, [(r * .5, 0), (r * .36, .07), (0, .1)], GL, n=8)
        for q in range(4):  # glowing splits down the side
            a = q * 1.57 + i
            m.tube([(x + r * .62 * math.cos(a), y - .02, z + r * .62 * math.sin(a)), (x + r * .93 * math.cos(a + .1), y - h * .4, z + r * .93 * math.sin(a + .1)), (x + r * .98 * math.cos(a + .05), y - h * .85, z + r * .98 * math.sin(a + .05))], .024, GL, n=4, r2=.008)
    for i in range(10):
        a = i * .628 + .2
        L = .72 + .16 * (i % 3)
        m.tube([(.3 * math.cos(a), .3, .3 * math.sin(a)), (.6 * L * math.cos(a), .2, .6 * L * math.sin(a)), (.85 * L * math.cos(a + .15), .07, .85 * L * math.sin(a + .15)), (1.12 * L * math.cos(a + .05), .02, 1.12 * L * math.sin(a + .05))], .075, D if i % 2 else F, n=5, r2=.012)
    for i in range(11):
        a = i * 2.4
        d = .35 + .32 * ((i * 3) % 5) / 5
        d += .22
        m.ball(d * math.cos(a), .3 - .28 * (d - .5), d * math.sin(a), .07 + .025 * (i % 3), GL if i % 3 else F2, sub=1)
    for i in range(4):
        a = i * 1.57 + .5
        m.tube([(.15 * math.cos(a), .9, .15 * math.sin(a)), (.26 * math.cos(a), 1.12, .26 * math.sin(a)), (.16 * math.cos(a), 1.3, .16 * math.sin(a))], .028, F2, n=5, r2=.006)


@model(ao_dist=.8)
def bigbell(m):
    T = WOOD_D.but(color="8a6647")
    m.box(0, 0, 0, 2.6, .16, 1.9, STONE, bev=.03, cut=.8)
    for x in (-1.12, 1.12):
        for z in (-.72, .72):
            m.beam((x, .14, z), (x, 3.0, z * .28), .17, .17, T, bev=.025)
        m.box(x, .9, 0, .13, .13, 1.15, T, bev=.02); m.beam((x, .2, -.62), (x, .95, .42), .1, .08, T)
    m.box(0, 2.86, 0, 2.7, .24, .3, T, bev=.03, cut=.7); m.box(0, 3.1, 0, 2.86, .07, .62, TEAL.but(rust=.2), bev=.015)
    for s in (-1, 1):
        with m.at(0, 3.16, s * .2, rx=s * .55):
            m.box(0, 0, 0, 2.86, .05, .52, TEAL.but(rust=.2, streak=.3), bev=.01, cut=.7)
    m.lathe(0, .72, 0, [(.78, 0), (.82, .05), (.79, .12), (.66, .38), (.55, .8), (.52, 1.25), (.46, 1.5), (.28, 1.66), (.1, 1.72), (0, 1.73)], BRONZE, n=20, soft=40)
    m.lathe(0, .72, 0, [(0, 1.5), (.36, 1.42), (.46, 1.0), (.58, .4), (.74, .02), (.78, 0)], BRONZE_D, n=20, soft=60)
    for y, r in ((.93, .77), (1.02, .73), (1.92, .53), (1.99, .53)):
        m.torus(0, y, 0, r, .022, BRONZE, n=20, k=4)
    for i in range(6):
        a = i * PI / 3
        m.box(.6 * math.sin(a), 1.3, .6 * math.cos(a), .16, .3, .03, BRONZE_D, ry=a, bev=.01)
    for z in (-.14, .14):
        m.tube([(-.14, 2.4, z), (-.1, 2.66, z), (.1, 2.66, z), (.14, 2.4, z)], .04, BRONZE, n=5)
    m.box(0, 2.6, 0, .7, .26, .34, IRON, bev=.03); m.rod((0, 1.6, 0), (0, .72, .1), .04, IRON, 6); m.ball(0, .66, .11, .13, IRON, sub=2)
    m.tube([(1.0, 2.75, .3), (1.05, 1.6, .5), (1.02, .7, .6)], .022, CLOTH, n=5); m.ball(1.02, .66, .6, .06, RED, sub=1)


@model(ao_dist=.5)
def tram_post(m):
    m.cyl(0, 0, 0, .38, .1, STONE, n=12, bev=.02); m.cyl(0, .1, 0, .28, .08, STONE, n=12, bev=.02)
    m.lathe(0, .18, 0, [(.13, 0), (.1, .1), (.06, .16), (.055, 2.0), (.08, 2.04), (.08, 2.1), (0, 2.16)], TEAL, n=8)
    for y in (.75, 1.3):
        m.cyl(0, y, 0, .075, .04, BRONZE, n=9)
    m.tube([(0, 2.0, 0), (.14, 2.22, 0), (.36, 2.26, 0), (.44, 2.16, 0)], .028, BRONZE_D, n=6); m.tube([(0, 1.72, 0), (.2, 1.86, 0), (.3, 2.2, 0)], .018, BRONZE_D, n=5)
    m.lathe(.44, 1.76, 0, [(.2, 0), (.18, .04), (.13, .14), (.11, .26), (.05, .34), (.03, .4), (0, .4)], BRONZE, n=12); m.ball(.44, 1.75, 0, .045, IRON, sub=1); m.rod((.44, 1.72, 0), (.44, 1.25, .02), .012, CLOTH, 4); m.ball(.44, 1.22, .02, .035, RED, sub=1)
    m.cyl(-.0, 2.28, -.02, .2, .05, RED, n=16, axis="z", bev=.008); m.cyl(0, 2.28, .03, .14, .008, CREAM, n=14, axis="z"); m.box(0, 2.24, .042, .16, .06, .006, TEAL, bev=0)
    m.box(-.02, 1.02, .08, .3, .42, .04, WOOD_D, bev=.01); m.box(-.02, 1.05, .103, .24, .36, .008, PAPER, bev=0)
    for k in range(4):
        m.box(-.03, 1.12 + k * .06, .109, .17, .015, .003, HAZ_K, bev=0)
    m.lathe(-.24, 1.7, 0, [(.06, 0), (.08, .03), (.08, .2), (.05, .26), (0, .28)], LIT, n=7); m.lathe(-.24, 1.96, 0, [(.1, 0), (.03, .07), (0, .1)], BRONZE_D, n=7); m.rod((0, 2.02, 0), (-.24, 2.02, 0), .015, BRONZE_D, 4)


@model()
def cache_meds(m):
    W = WHITE.but(rough=.45, rust=.05)
    m.box(0, 0, 0, .68, .26, .44, W, bev=.04, cut=.3)
    with m.at(0, .26, -.22, rx=-.95):
        m.box(0, 0, .22, .68, .13, .44, W, bev=.035, cut=.3); m.box(0, .125, .22, .1, .014, .28, RED, bev=0); m.box(0, .125, .22, .28, .014, .1, RED, bev=0)
    m.box(0, .06, .222, .07, .16, .012, RED, bev=0); m.box(0, .105, .222, .17, .07, .012, RED, bev=0)
    m.box(0, .2, 0, .6, .07, .36, BLUE.but(metal=0), bev=0)
    for x, z, c in ((-.2, .05, ORANGE), (-.1, -.06, ORANGE), (.2, .08, GREEN)):
        m.cyl(x, .24, z, .04, .13, c.but(rough=.3), n=8); m.cyl(x, .37, z, .043, .035, WHITE, n=8)
    m.cyl(.04, .3, .04, .07, .12, CREAM, n=10, axis="z"); m.box(.2, .26, -.08, .14, .08, .12, CREAM, bev=.01)
    for x in (-.2, .2):
        m.box(x, .2, .225, .06, .08, .02, STEEL, bev=.004)
    m.cyl(.3, .27, .16, .03, .02, LIT_G, n=6)


@model(seed=3)
def cache_scrap(m):
    m.box(0, 0, 0, .78, .05, .54, WOOD_D, bev=.01)
    for s in (-1, 1):
        m.box(0, .03, s * .26, .8, .32, .04, WOOD, bev=.01, cut=.4); m.box(s * .39, .03, 0, .04, .32, .5, WOOD, bev=.01)
        m.box(s * .24, .02, .285, .06, .34, .02, STEEL_D, bev=.005)
    def gear(x, y, z, r, c, rx, rz):
        with m.at(x, y, z, rx=rx, rz=rz):
            m.cyl(0, 0, 0, r, .06, c, n=12, bev=.01); m.cyl(0, -.01, 0, r * .4, .08, HAZ_K, n=7)
            for i in range(8):
                a = i * PI / 4
                m.box(r * 1.08 * math.cos(a), 0, r * 1.08 * math.sin(a), .07, .06, .05, c, ry=-a, bev=0)
    gear(-.16, .32, .02, .17, BRONZE, .5, .3); gear(.2, .36, -.08, .13, STEEL, -.4, .5)
    m.tube([(.05, .2, .14), (.3, .36, .16), (.42, .56, .1)], .035, RUSTY, n=6); m.box(-.02, .24, -.14, .4, .12, .2, RUSTY, bev=.02, rz=.3); m.box(.12, .28, .13, .24, .1, .1, BLUE, bev=.02, ry=.5, rz=-.2)
    m.rod((-.3, .2, -.12), (-.42, .62, -.06), .02, STEEL, 5); m.box(-.43, .6, -.055, .1, .08, .03, STEEL, bev=.008, rz=.3)
    m.torus(-.26, .36, .16, .09, .018, BRONZE, n=10, k=4)
    for i in range(6):
        m.box(-.25 + .1 * i, .27 + .03 * (i % 2), .02 * i - .05, .09, .06, .09, [RUSTY, STEEL, BRONZE][i % 3], ry=i, rx=i * .3, bev=.01)


@model()
def cache_find(m):
    # bronze-bound chest, lid up, warm light inside
    m.box(0, 0, 0, .74, .34, .46, WOOD_D, bev=.02, cut=.35); m.box(0, .3, 0, .62, .05, .34, LIT, bev=0)
    for x in (-.31, 0, .31):
        m.box(x, 0, 0, .08, .35, .49, BRONZE, bev=.01)
    for s in (-1, 1):
        m.box(0, .3, s * .23, .76, .06, .035, BRONZE, bev=.008); m.box(s * .37, .3, 0, .035, .06, .46, BRONZE, bev=.008)
    with m.at(0, .35, -.23, rx=-1.05):
        arc = [(0, 0)] + [(.23 - .23 * math.cos(PI * i / 6), .17 * math.sin(PI * i / 6)) for i in range(1, 6)] + [(.46, 0)]
        m.prism(arc[::-1], .74, WOOD_D, axis="x", bev=.01)
        for x in (-.31, 0, .31):
            m.prism([(a * 1.03 - .007, b * 1.08 + .004) for a, b in arc][::-1], .08, BRONZE, x=x, axis="x", bev=.006)
        m.box(0, -.012, .23, .64, .012, .4, LIT.but(color="e8a94e", glow=.6), bev=0)
    m.box(0, .17, .25, .13, .15, .03, BRONZE, bev=.01); m.cyl(0, .25, .262, .02, .01, HAZ_K, n=6, axis="z")
    m.lathe(.12, .34, .03, [(.09, 0), (.07, .04), (.05, .13), (0, .17)], BRONZE, n=9); m.ball(-.14, .38, 0, .08, LIT_C, sub=1); m.rod((-.02, .32, -.05), (-.05, .52, .02), .02, STEEL, 5)


@model(ao_dist=.6)
def supply_drop(m):
    crate_at(m, 0, 0, 0, 1.15, .2)
    with m.at(ry=.2):
        for a in (0, PI / 2):
            with m.at(ry=a):
                m.box(0, 0, 0, .12, 1.0, .98, ORANGE.but(metal=0, rough=.9), bev=.01)
        m.cyl(0, .98, 0, .1, .06, STEEL, n=8); m.cyl(.3, .99, .3, .05, .1, LIT_R, n=7)
        m.box(0, .3, .5, .4, .3, .015, WHITE, bev=0); m.box(0, .33, .51, .08, .24, .01, RED, bev=0); m.box(0, .41, .51, .24, .08, .01, RED, bev=0)
    # chute collapsed over and behind it
    n, rings = 12, [(0, .0), (.35, -.02), (.75, -.2), (1.0, -.5)]
    vs, fs = [(-.25, 1.75, -.5)], []
    for r, y in rings[1:]:
        for i in range(n):
            a = 2 * PI * i / n
            pu = 1 + .12 * (i % 2)
            vs.append((-.25 + r * pu * math.cos(a) * 1.0, 1.75 + y * (1 + .25 * (i % 2)) - .3 * max(0, -math.sin(a)) * r, -.5 + r * pu * math.sin(a) * .85))
    for i in range(n):
        j = (i + 1) % n
        fs.append((0, 1 + j, 1 + i))
        for k in range(2):
            b = 1 + k * n
            fs.append((b + i, b + j, b + n + j, b + n + i))
    for c, want in ((ORANGE.but(metal=0, rough=.95), 0), (CREAM, 1)):
        m.faces(vs, [f for q, f in enumerate(fs) if (q // 3) % 2 == want], c, double=True, soft=60)
    for i in range(0, n, 2):
        p = vs[1 + 2 * n + i]
        m.rod(p, (0, 1.02, 0), .008, CREAM, 3)


@model()
def radio_set(m):
    m.box(0, 0, 0, .9, .04, .56, WOOD, bev=.01); m.box(0, .04, 0, .86, .58, .5, WOOD_D, bev=.015, cut=.4)
    G = CANVAS.but(color="6f7d5a", rough=.6, metal=.1)
    m.box(-.1, .62, 0, .6, .4, .36, G, bev=.03); m.box(-.1, .65, .182, .54, .34, .015, STEEL_D, bev=.005)
    m.box(-.2, .84, .19, .28, .1, .012, LIT.but(color="ffbf66"), bev=0); m.box(-.24, .85, .198, .01, .08, .004, RED, bev=0)
    for i in range(3):
        m.cyl(-.3 + i * .12, .73, .19, .035, .035, BRONZE if i == 1 else HAZ_K, n=8, axis="z")
    m.cyl(.1, .82, .188, .09, .012, HAZ_K, n=12, axis="z")
    for k in range(3):
        m.box(.1, .77 + k * .045, .202, .13, .012, .004, STEEL, bev=0)
    m.box(-.1, 1.02, 0, .3, .03, .04, HAZ_K, bev=.008); m.rod((-.34, 1.0, -.1), (-.42, 1.62, -.14), .01, STEEL, 4); m.ball(-.42, 1.63, -.14, .02, RED, sub=1)
    m.box(.33, .62, .05, .16, .14, .26, STEEL_D, bev=.02); m.tube([(.33, .78, -.06), (.27, .82, .02), (.33, .84, .1), (.4, .8, .16)], .03, HAZ_K, n=6)
    m.tube([(.3, .8, .16), (.4, .7, .3), (.3, .5, .32), (.15, .7, .22)], .012, RUBBER, n=4); m.cyl(.36, .77, -.04, .02, .02, LIT_G, n=6)


@model()
def stash(m):
    m.box(0, 0, 0, .86, .4, .56, CANVAS.but(color="6b7a55", rough=.6), bev=.03, cut=.4); m.box(0, .4, 0, .9, .13, .6, CANVAS.but(color="78885f", rough=.6), bev=.035, cut=.4)
    for x in (-.3, .3):
        m.box(x, .26, .29, .09, .2, .03, STEEL, bev=.008); m.box(x, 0, 0, .05, .54, .62, STEEL_D, bev=.008)
    m.box(0, .3, .3, .15, .18, .05, BRONZE, bev=.015); m.torus(0, .49, .32, .05, .014, STEEL, n=10, k=4, axis="z"); m.cyl(0, .37, .325, .02, .01, HAZ_K, n=6, axis="z")
    for s in (-1, 1):
        m.tube([(s * .43, .28, -.12), (s * .5, .24, -.12), (s * .5, .24, .12), (s * .43, .28, .12)], .018, STEEL, n=5)
    m.box(-.16, .53, .05, .26, .012, .2, HAZ_Y, bev=0, ry=.2); m.box(.2, .53, -.08, .3, .06, .2, CLOTH, bev=.02)


@model(ao_dist=.6)
def trader_cart(m):
    m.box(0, .5, 0, 1.8, .1, 1.1, WOOD_D, bev=.02, cut=.6)
    for s in (-1, 1):
        m.box(0, .58, s * .54, 1.8, .34, .05, WOOD, bev=.012, cut=.6); m.box(s * .9, .58, 0, .05, .34, 1.08, WOOD, bev=.012)
        with m.at(-.35, .44, s * .66):
            m.torus(0, 0, 0, .42, .035, IRON, n=16, k=5, axis="z"); m.cyl(0, 0, -.05, .06, .1, BRONZE, n=8, axis="z")
            for k in range(4):
                a = k * PI / 4
                m.beam((-.4 * math.cos(a), -.4 * math.sin(a), 0), (.4 * math.cos(a), .4 * math.sin(a), 0), .03, .04, WOOD_L, bev=0)
        m.beam((.75, .5, s * .4), (.75, 0, s * .42), .06, .06, WOOD_D)
        for x in (-.84, .84):
            m.box(x, .9, s * .5, .05, 1.0, .05, WOOD_D, bev=.01)
    C = Mat("7a4f86", .95, vary=.1, wear=.3)
    n = 8
    prof = [(-.72, 1.78), (-.4, 2.02), (0, 2.1), (.4, 2.02), (.72, 1.78), (.76, 1.6)]
    for i in range(n):
        x0, x1 = -1.0 + 2.0 * i / n, -1.0 + 2.0 * (i + 1) / n
        vs = [(x, y - .04 * math.sin((x + 1) / 2 * PI), z) for x in (x0, x1) for z, y in prof]
        k = len(prof)
        m.faces(vs, [(j, j + 1, k + j + 1, k + j) for j in range(k - 1)], C if i % 2 else HAZ_Y.but(metal=0, rough=.95), double=True, soft=60)
    m.rod((-.84, 1.72, .55), (.84, 1.72, .55), .012, WOOD, 4)
    for i, x in enumerate((-.6, -.2, .25, .62)):
        if i % 2 == 0:
            m.lathe(x, 1.42, .56, [(.06, 0), (.08, .04), (.08, .16), (.04, .22), (0, .28)], LIT.but(color=("ffcf83" if i else "ff9d5c")), n=7)
        else:
            m.lathe(x, 1.5, .56, [(.08, 0), (.06, .05), (.045, .13), (0, .18)], BRONZE, n=8)
    m.box(0, .94, .1, 1.7, .04, .9, WOOD_L, bev=.01, cut=.6)
    m.box(-.6, .98, .2, .3, .24, .3, RED, bev=.02, ry=.2); m.lathe(-.25, .98, .3, [(.08, 0), (.1, .12), (.04, .22), (.045, .28), (0, .28)], GREEN.but(rough=.2), n=8); m.lathe(-.05, .98, .15, [(.07, 0), (.08, .1), (.03, .2), (0, .24)], BLUE.but(rough=.2), n=8)
    m.box(.3, .98, .25, .34, .1, .26, WOOD_D, bev=.015); m.ball(.3, 1.12, .25, .08, BRONZE, sub=1); m.box(.68, .98, .1, .24, .34, .3, CANVAS, bev=.05); m.ball(-.5, 1.06, -.2, .15, CLOTH, sub=1, s=(1.2, .8, 1), bump=.3); m.box(.2, .98, -.18, .5, .14, .2, PAPER, bev=.02, ry=-.2)
    for z in (-.35, .35):
        m.beam((.9, .55, z), (1.0, .62, z), .06, .06, WOOD_D)
