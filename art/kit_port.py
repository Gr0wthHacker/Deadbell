import math
from kit import model
from kit_mats import *
from meshlib import PI, Mat


def box_container(m, open_=False, y0=0.0):
    L, H, W = 6.0, 2.62, 2.5
    F = TINT.but(color="b9b6ae", wear=.8)
    B = TINT.but(streak=.3, rust=.2, dirt=.5)
    with m.at(0, y0, 0):
        for x in (-1, 1):
            for z in (-1, 1):
                m.box(x * (L / 2 - .08), 0, z * (W / 2 - .08), .16, H, .16, F, bev=.02)
                for y in (0, H - .14):
                    m.box(x * (L / 2 - .09), y, z * (W / 2 - .07), .2, .14, .16, STEEL_D, bev=.015)
        for z in (-1, 1):
            m.box(0, 0, z * (W / 2 - .07), L - .3, .16, .12, F, bev=.015, cut=1.2); m.box(0, H - .12, z * (W / 2 - .05), L - .3, .1, .08, F, bev=.012, cut=1.2)
        for ry in (0, PI):
            with m.at(ry=ry):
                m.corrugated(0, .14, W / 2 - .13, L - .3, H - .26, .08, .38, B, rows=3)
        # roof: shallow ribs across
        with m.at(0, H - .05, 0, rx=-PI / 2):
            m.corrugated(0, -W / 2 + .06, -.02, L - .3, W - .12, .05, .57, B.but(rust=.4, dirt=0, streak=0), rows=4)
        # far end wall
        with m.at(ry=-PI / 2):
            m.corrugated(0, .14, L / 2 - .13, W - .3, H - .26, .08, .38, B, rows=3)
        # white line of markings, no words
        for z in (-1, 1):
            for k, w in enumerate((.5, .3, .62)):
                m.box(1.55 + k * .2, 1.85 - k * .22, z * (W / 2 - .045), w, .1, .012, WHITE, bev=0)
            m.prism([(-.32, 0), (0, -.32), (.32, 0), (0, .32)], .012, WHITE, x=-1.6, y=1.5, z=z * (W / 2 - .045), bev=0)
        # doors
        def leaf(sx):
            m.box(0, .14, 0, W / 2 - .17, H - .28, .06, B, bev=0, cut=.7)
            for y in (.45, 1.25, 2.0):
                m.box(0, y, .035, W / 2 - .3, .3, .03, B, bev=.012)
            for x in (-.25, .22):
                m.rod((x, .16, .075), (x, H - .16, .075), .022, STEEL, 4)
                m.box(x, 1.05, .085, .14, .06, .05, STEEL, bev=.01)
                for y in (.3, H - .45):
                    m.box(x, y, .07, .1, .08, .05, STEEL_D, bev=0)
        if open_:
            with m.at(L / 2 - .06, 0, W / 2 - .1, ry=.18):
                with m.at(W / 4, 0, 0):
                    leaf(1)
            with m.at(L / 2 - .06, 0, -W / 2 + .1, ry=-.35 + PI):
                with m.at(-W / 4, 0, 0):
                    leaf(1)
            m.box(0, .12, 0, L - .3, .05, W - .3, WOOD_D, bev=0, cut=1.5)
            for x, z, s, r in ((-1.9, -.5, 1, .1), (-1.8, .55, .9, .3), (-.7, -.55, .85, 0)):
                m.box(x, .17, z, .9 * s, .85 * s, .9 * s, WOOD, ry=r, bev=.03); m.box(x, .17 + .36 * s, z, .93 * s, .1, .93 * s, WOOD_D, ry=r, bev=.01)
        else:
            for z in (-1, 1):
                with m.at(L / 2 - .05, 0, z * (W / 4 - .03), ry=PI / 2):
                    leaf(z)


@model(ao_dist=.9)
def container(m):
    box_container(m)


@model(ao_dist=.9)
def container_open(m):
    box_container(m, True)


@model(bevmin=.01)
def pallet(m):
    for z in (-.4, 0, .4):
        m.box(0, 0, z, 1.05, .025, .1, WOOD_L, bev=.004)
        for x in (-.46, 0, .46):
            m.box(x, .025, z, .13, .08, .1, WOOD_D, bev=.008)
    for i in range(6):
        m.box(-.46 + i * .184, .105, 0, .14, .025, .9, WOOD_L if i % 3 else WOOD, bev=.006, ry=.01 * (i % 2))


@model(seed=3, bevmin=.01)
def pallet_goods(m):
    pallet_(m)
    C = Mat("bd9566", .93, vary=.1, wear=.4)
    for lay in range(3):
        for i in range(3):
            for j in range(2):
                if lay == 2 and (i, j) in ((2, 1), (0, 0)):
                    continue
                m.box(-.34 + .34 * i, .14 + lay * .36, -.21 + .42 * j, .33, .35, .41, C if (i + j + lay) % 3 else C.but(color="ab8355"), bev=.012)
                m.box(-.34 + .34 * i, .145 + lay * .36, -.21 + .42 * j, .06, .352, .415, CREAM, bev=0)
    m.box(-.17, .5, .425, .2, .14, .01, WHITE, bev=0); m.box(-.17, .52, .432, .12, .04, .006, RED, bev=0)
    for x in (-.17, .17):
        m.box(x, .13, 0, .03, 1.1, .87, BLUE, bev=.005)
    m.box(.25, 1.22, -.1, .3, .24, .3, WOOD, ry=.4, bev=.02)


def pallet_(m):
    BUILD["pallet"][0](m)


from kit import BUILD  # noqa: E402


@model(ao_dist=.6)
def forklift(m):
    Y = HAZ_Y
    m.box(-.25, .28, 0, 1.25, .42, .86, Y, bev=.06, cut=.6)
    m.box(-.78, .3, 0, .34, .72, .88, IRON, bev=.08)  # counterweight
    m.box(-.35, .7, 0, .5, .26, .7, Y, bev=.05)
    m.box(-.3, .95, 0, .42, .1, .5, RUBBER, bev=.03); m.box(-.52, 1.0, 0, .1, .42, .48, RUBBER, bev=.03, rz=.12)
    for x in (.3, -.62):
        for z in (-.38, .38):
            m.beam((x + (.06 if x > 0 else 0), .68, z), (x - .06, 1.98, z), .05, .05, IRON)
    m.box(-.2, 1.96, 0, 1.05, .05, .86, IRON, bev=.015)
    for k in range(4):
        m.box(-.55 + .24 * k, 1.99, 0, .05, .05, .86, Y, bev=.01)
    m.cyl(-.55, 2.02, 0, .07, .1, LIT.but(color="ff9a2a"), n=8)
    for x, r in ((.32, .27), (-.62, .22)):
        for z in (-.46, .34):
            m.cyl(x, r, z, r, .13, RUBBER, n=12, axis="z", bev=.02); m.cyl(x, r, z + (-.012 if z < 0 else .012), r * .5, .13, WHITE, n=8, axis="z", bev=.01)
    m.rod((.22, .7, 0), (.02, 1.18, 0), .02, IRON, 5); m.torus(.0, 1.2, 0, .13, .016, IRON, n=10, k=4)
    for z in (-.26, .26):
        m.box(.62, .06, z, .08, 1.9, .09, IRON, bev=.012)
        m.box(1.06, .1, z * .9, .86, .04, .12, STEEL, bev=.012)
        m.box(.67, .1, z * .9, .05, .55, .12, STEEL, bev=.012)
    for y in (.25, .6, 1.2, 1.85):
        m.box(.65, y, 0, .05, .08, .6, IRON, bev=.01)
    m.cyl(.6, .15, 0, .04, 1.4, STEEL, n=6)
    for z in (-.3, .3):
        m.cyl(.37, .5, z - .0, .06, .02, LIT_W, n=8, axis="x")
    for k in range(4):
        m.box(-.955, .38 + k * .14, 0, .012, .07, .7, HAZ_K if k % 2 else Y, bev=0)


@model()
def spool(m):
    for z in (-.36, .3):
        m.cyl(0, .5, z, .5, .07, WOOD, n=14, axis="z", bev=.012)
        for a in (0, PI / 2):
            m.beam((-.42 * math.cos(a), .5 - .42 * math.sin(a), z + (-.012 if z < 0 else .082)), (.42 * math.cos(a), .5 + .42 * math.sin(a), z + (-.012 if z < 0 else .082)), .1, .03, WOOD_D)
        m.cyl(0, .5, z - .03 if z < 0 else z + .07, .07, .03, STEEL, n=8, axis="z")
    prof = []
    for i in range(6):
        h = i * .1
        prof += [(.32, h), (.35, h + .05)]
    m.lathe(0, .5, -.29, prof + [(.32, .6)], Mat("5a5f66", .6, vary=.1, wear=0, dirt=0), n=14, axis="z")
    m.tube([(.3, .3, .1), (.42, .1, .14), (.3, .02, .3), (.05, .02, .42), (-.2, .02, .36)], .028, Mat("5a5f66", .6), n=5)


@model()
def quay_bollard(m):
    m.cyl(0, 0, 0, .32, .06, IRON, n=10, bev=.01)
    for i in range(5):
        a = i * 1.256
        m.cyl(.25 * math.cos(a), .06, .25 * math.sin(a), .03, .03, STEEL, n=6)
    m.lathe(0, .05, 0, [(.24, 0), (.17, .12), (.16, .34), (.28, .44), (.3, .54), (.22, .62), (0, .65)], HAZ_Y.but(rust=.3), n=11)
    for i in range(3):
        m.torus(.01, .2 + i * .07, .01, .2, .035, CLOTH, n=12, k=5)
    m.tube([(.2, .2, .1), (.34, .05, .22), (.2, .03, .36), (-.05, .03, .4)], .035, CLOTH, n=5)


@model(ao_dist=.7)
def crane(m):
    Y = HAZ_Y.but(rust=.15); R = RED.but(rust=.1)
    for x in (-7, 7):
        for z in (-1.7, 1.7):
            m.beam((x, .55, z), (x * .985, 7.7, z * .45), .32, .3, Y, bev=.03)
            m.box(x, .1, z, 1.0, .5, .5, IRON, bev=.05)
            for d in (-.28, .28):
                m.cyl(x + d, .2, z - .12, .2, .24, STEEL_D, n=10, axis="z")
            for k in range(3):
                m.box(x, .7 + k * .5, z * (1 - .04 * k) + .17, .33, .22, .02, HAZ_K, bev=0, rz=.5)
        m.beam((x, .75, -1.7), (x, .75, 1.7), .2, .2, Y); m.beam((x, 2.2, -1.5), (x, 5.0, 1.12), .12, .12, Y); m.beam((x, 2.2, 1.5), (x, 5.0, -1.12), .12, .12, Y)
        m.beam((x, 5.1, -1.12), (x, 5.1, 1.12), .16, .16, Y)
    for z in (-.75, .75):
        m.box(0, 7.6, z, 14.7, .16, .22, Y, bev=.02, cut=2); m.box(0, 8.35, z, 14.4, .12, .14, Y, bev=.02, cut=2)
        n = 12
        for i in range(n):
            x0, x1 = -7.2 + 14.4 * i / n, -7.2 + 14.4 * (i + 1) / n
            m.beam((x0, 7.7 if i % 2 else 8.4, z), (x1, 8.4 if i % 2 else 7.7, z), .07, .07, Y, bev=0)
    for i in range(7):
        m.box(-7 + 14 * i / 6, 8.36, 0, .1, .1, 1.5, Y, bev=.01)
    m.box(.4, 8.42, 0, 1.6, .5, 1.3, R, bev=.06); m.cyl(-.1, 8.75, -.4, .2, .8, STEEL_D, n=9, axis="z"); m.box(.9, 8.9, 0, .4, .3, .5, STEEL_D, bev=.03)
    # cab with lit window
    m.box(4.6, 6.4, .9, 1.2, 1.15, 1.0, R, bev=.05); m.box(4.6, 6.62, 1.41, 1.0, .6, .03, LIT, bev=0); m.box(3.99, 6.62, .9, .03, .6, .8, GLASS, bev=0); m.box(5.21, 6.62, .9, .03, .6, .8, GLASS, bev=0)
    for z in (-.12, .12):
        m.rod((.4, 8.4, z), (.4, 6.7, z), .025, IRON, 4)
    m.box(.4, 6.35, 0, .32, .4, .36, HAZ_Y, bev=.05); m.tube([(.4, 6.36, 0), (.4, 6.1, 0), (.55, 5.96, 0), (.42, 5.82, 0), (.26, 5.92, 0)], .05, STEEL, n=6)
    for x in (-6.9, 6.9):
        m.cyl(x, 8.45, 0, .1, .16, LIT_R, n=8)
    for k in range(9):
        m.box(7.0, 1.0 + k * .7, 1.62 - k * .083, .3, .04, .05, STEEL, bev=0)


@model(ground=False, ao_dist=.9)
def crane_load(m):
    box_container(m)
    m.box(0, 2.75, 0, 5.4, .16, .24, HAZ_Y, bev=.03, cut=1.5)
    for x in (-2.6, 2.6):
        m.box(x, 2.72, 0, .22, .16, 2.4, HAZ_Y, bev=.03)
        for z in (-1.1, 1.1):
            m.rod((x, 2.86, z * .2), (0, 4.6, 0), .028, IRON, 5); m.box(x, 2.6, z, .16, .16, .12, STEEL, bev=.02)
    m.box(0, 4.5, 0, .36, .4, .3, HAZ_Y, bev=.05); m.torus(0, 4.98, 0, .12, .035, STEEL, n=10, k=5, axis="z"); m.rod((0, 5.05, 0), (0, 6.0, 0), .03, IRON, 5)
    m.box(0, 4.62, .16, .2, .16, .02, HAZ_K, bev=0)
