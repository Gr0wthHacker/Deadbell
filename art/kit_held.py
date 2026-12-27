import math
from kit import add, model
from kit_mats import *
from meshlib import PI, Mat

H = dict(ground=False, ao_dist=.12)
GRIP = WOOD_D.but(dirt=0); GUN = STEEL_D.but(dirt=0, rust=.05); GUNL = STEEL.but(dirt=0, rust=.03); BR = BRONZE.but(dirt=0); BLK = HAZ_K.but(dirt=0)


def held(fn):
    return model(**H)(fn)


def grip(m, z=0.0, c=GRIP):
    m.prism([(-.03, -.12), (.025, -.13), (.035, .01), (-.02, .01)], .036, c, x=0, y=0, z=z, axis="x", bev=.008)
    m.tube([(0, -.01, z + .035), (0, -.05, z + .06), (0, -.035, z + .1), (0, 0, z + .1)], .007, GUN, n=4)


@held
def nailer(m):
    grip(m)
    m.box(0, .0, .06, .07, .1, .24, HAZ_Y.but(dirt=0), bev=.015); m.box(0, .1, .04, .05, .03, .16, GUN, bev=.008); m.cyl(0, .055, .18, .026, .12, GUNL, n=8, axis="z"); m.cyl(0, .055, .29, .034, .03, BLK, n=8, axis="z")
    m.cyl(0, .05, -.1, .045, .1, RED.but(dirt=0), n=9, axis="z", bev=.01)
    m.box(0, -.12, .14, .034, .13, .06, GUN, bev=.006, rx=.35)
    for k in range(4):
        m.box(0, -.1 + k * .027, .155 + k * .01, .04, .008, .05, BR, bev=0)
    m.box(.037, .03, .08, .004, .035, .12, BLK, bev=0); m.box(-.037, .03, .08, .004, .035, .12, BLK, bev=0)


@held
def crossbow(m):
    grip(m, -.02)
    m.box(0, 0, .1, .05, .055, .56, WOOD.but(dirt=0), bev=.01, cut=.2); m.prism([(-.34, -.06), (-.16, 0), (-.16, .055), (-.34, .05)], .045, WOOD.but(dirt=0), axis="x", bev=.01)
    for s in (-1, 1):
        m.tube([(0, .03, .37), (s * .12, .035, .38), (s * .22, .04, .33), (s * .3, .045, .24)], .018, GUNL, n=5, r2=.01); m.rod((s * .3, .045, .24), (0, .06, .04), .0045, CREAM, 3); m.cyl(s * .3, .025, .235, .018, .04, BR, n=6)
    m.box(0, .02, .36, .08, .05, .05, BR, bev=.01); m.rod((0, .066, .04), (0, .066, .46), .007, WOOD_L, 4); m.cyl(0, .066, .45, .014, .05, GUNL, n=4, axis="z", r2=.001)
    for a in (0, 2.1, 4.2):
        m.box(.012 * math.sin(a), .066 + .012 * math.cos(a) - .008, .07, .02, .016, .05, RED.but(dirt=0), bev=0, rz=-a) if a else m.box(0, .072, .07, .003, .02, .05, RED.but(dirt=0), bev=0)
    m.box(0, .055, .02, .03, .03, .05, GUN, bev=.005)
    for k in range(3):
        m.rod((-.02 + .02 * k, -.02, .16), (-.02 + .02 * k, -.02, .34), .006, WOOD_L, 3)


@held
def repeater(m):
    m.prism([(-.4, -.1), (-.36, -.1), (-.1, -.03), (.0, -.02), (.0, .05), (-.12, .045), (-.4, .03)], .042, GRIP, axis="x", bev=.01)
    m.box(0, -.01, .07, .044, .075, .17, BR, bev=.008); m.torus(0, -.05, .06, .035, .006, GUN, n=8, k=3, axis="x")
    m.tube([(0, -.02, .09), (0, -.07, .06), (0, -.08, .0), (0, -.045, -.02)], .008, BR, n=4)
    m.cyl(0, .04, .15, .014, .5, GUNL, n=8, axis="z"); m.cyl(0, .01, .15, .012, .42, GUN, n=7, axis="z"); m.box(0, -.012, .27, .042, .04, .22, GRIP, bev=.01)
    for z in (.4, .55):
        m.box(0, .0, z, .034, .058, .02, BR, bev=.004)
    m.box(0, .054, .63, .005, .022, .02, GUN, bev=0); m.cyl(0, .085, .02, .014, .15, GUN, n=8, axis="z"); m.cyl(0, .085, .165, .018, .02, BR, n=8, axis="z"); m.cyl(0, .085, .012, .012, .01, LIT_C.but(glow=.5), n=7, axis="z")


@held
def scattergun(m):
    m.prism([(-.34, -.12), (-.29, -.12), (-.08, -.035), (.0, -.03), (.02, .05), (-.1, .05), (-.34, .02)], .046, GRIP, axis="x", bev=.012)
    m.box(0, -.015, .06, .06, .08, .14, GUNL, bev=.012)
    for x in (-.021, .021):
        m.cyl(x, .03, .12, .021, .4, GUN, n=9, axis="z"); m.cyl(x, .03, .5, .0235, .02, BR, n=9, axis="z"); m.cyl(x, .03, .519, .014, .003, BLK, n=7, axis="z")
        m.box(x * .8, .06, .0, .012, .04, .02, BR, bev=0, rx=-.4)
    m.box(0, -.022, .26, .056, .045, .2, GRIP, bev=.012)
    for z in (.18, .25, .32):
        m.box(0, -.024, z, .06, .046, .012, BR, bev=0)
    m.torus(0, -.045, .05, .032, .006, GUN, n=8, k=3, axis="x")
    for k in range(4):
        m.cyl(.034, -.075 + .03 * k, -.12 - .035 * (k % 1) - .03 * (3 - k) * .6, .009, .03, RED.but(dirt=0), n=6, axis="x")


@held
def burner(m):
    grip(m)
    m.box(0, 0, .06, .055, .06, .2, GUN, bev=.01); m.cyl(0, .03, .15, .02, .34, GUNL, n=8, axis="z")
    m.cyl(0, .03, .3, .042, .16, GUN, n=9, axis="z", bev=.008)
    for k in range(4):
        m.cyl(0, .03, .315 + k * .035, .046, .01, BR, n=9, axis="z")
    m.cyl(0, .03, .46, .036, .04, BLK, n=9, axis="z", r2=.05); m.cyl(0, .03, .497, .034, .004, LIT.but(color="ff7a1e"), n=9, axis="z")
    m.rod((0, -.03, .2), (0, -.02, .49), .007, BR, 4); m.lathe(0, -.015, .5, [(.008, 0), (.013, .015), (0, .05)], LIT_C, n=5)
    m.cyl(0, -.16, .13, .055, .2, RED.but(dirt=0), n=10, axis="z", bev=.018); m.box(0, -.12, .23, .1, .02, .03, STEEL.but(dirt=0), bev=0); m.box(0, -.12, .16, .1, .02, .02, STEEL.but(dirt=0), bev=0)
    m.tube([(0, -.16, .33), (.0, -.16, .39), (0, -.1, .4), (0, -.03, .36)], .012, BLK, n=5); m.box(.0, -.175, .22, .112, .03, .07, HAZ_Y.but(dirt=0), bev=0)


@held
def arcrod(m):
    m.cyl(0, .0, -.18, .02, .36, BLK, n=8, axis="z"); m.cyl(0, 0, -.22, .034, .07, BR, n=9, axis="z", bev=.01)
    for k in range(4):
        m.torus(0, 0, -.06 + k * .035, .022, .005, GRIP, n=8, k=3, axis="z")
    m.cyl(0, 0, .16, .045, .16, GUN, n=9, axis="z", bev=.012); m.cyl(0, 0, .2, .048, .03, HAZ_Y.but(dirt=0), n=9, axis="z")
    for k in range(5):
        m.torus(0, 0, .35 + k * .035, .036 - .003 * k, .009, BR, n=10, k=4, axis="z")
    m.cyl(0, 0, .3, .016, .26, CREAM.but(dirt=0), n=7, axis="z"); m.ball(0, 0, .6, .04, LIT_C, sub=2)
    for i in range(3):
        a = i * 2.094
        m.tube([(.03 * math.cos(a), .03 * math.sin(a), .5), (.075 * math.cos(a), .075 * math.sin(a), .58), (.05 * math.cos(a), .05 * math.sin(a), .69)], .009, GUNL, n=4, r2=.003)
    m.tube([(0, -.045, .2), (0, -.1, .1), (0, -.09, -.08), (0, -.03, -.16)], .009, RED.but(dirt=0), n=4)


def saw(m, r=.18, y=0.0, z=0.0, n=14):
    m.cyl(0, y - .006, z, r * .86, .012, GUNL, n=n); m.cyl(0, y - .009, z, r * .4, .018, RED.but(dirt=0), n=10); m.cyl(0, y - .012, z, r * .14, .024, BR, n=7)
    vs, fs = [], []
    for i in range(n):
        a, b = 2 * PI * i / n, 2 * PI * (i + 1) / n
        k = len(vs)
        vs += [(r * .85 * math.sin(a), y + .005, z + r * .85 * math.cos(a)), (r * .85 * math.sin(b), y + .005, z + r * .85 * math.cos(b)), (r * 1.08 * math.sin(b), y, z + r * 1.08 * math.cos(b)), (r * .85 * math.sin(a), y - .005, z + r * .85 * math.cos(a)), (r * .85 * math.sin(b), y - .005, z + r * .85 * math.cos(b))]
        fs += [(k, k + 1, k + 2), (k + 4, k + 3, k + 2), (k, k + 2, k + 3)]
    m.faces(vs, fs, Mat("d5dadb", .25, .5, wear=0, dirt=0), soft=10)


@held
def sawblade(m):
    saw(m, .2)


@held
def sawcaster(m):
    grip(m)
    m.box(0, .0, .06, .07, .06, .26, HAZ_Y.but(dirt=0), bev=.014); m.box(0, .01, -.12, .09, .07, .14, GUN, bev=.02); m.cyl(-.06, .045, -.12, .03, .12, GUNL, n=8, axis="x")
    for s in (-1, 1):
        m.beam((s * .045, .03, .14), (s * .06, .03, .5), .025, .03, GUN); m.box(s * .06, .015, .49, .03, .04, .04, BR, bev=.006)
    m.box(0, .015, .2, .11, .03, .05, GUN, bev=.006); saw(m, .165, .045, .34, 12)
    m.rod((0, .06, .08), (.06, .12, -.02), .008, GUNL, 4); m.ball(.06, .12, -.02, .018, RED.but(dirt=0), sub=1)


@held
def thumper(m):
    grip(m, -.02)
    m.prism([(-.3, -.09), (-.25, -.09), (-.08, -.02), (0, -.02), (0, .05), (-.3, .03)], .045, GRIP, axis="x", bev=.012)
    m.box(0, -.02, .05, .06, .08, .12, GUN, bev=.012)
    m.cyl(0, .03, .08, .085, .13, CANVAS.but(dirt=0, color="6f7f56"), n=10, axis="z", bev=.012)
    for i in range(6):
        a = i * PI / 3
        m.cyl(.055 * math.cos(a), .03 + .055 * math.sin(a), .205, .02, .012, BR, n=6, axis="z")
    m.cyl(0, .055, .2, .045, .22, GUN, n=10, axis="z"); m.cyl(0, .055, .4, .053, .04, HAZ_Y.but(dirt=0), n=10, axis="z"); m.cyl(0, .055, .438, .036, .004, BLK, n=9, axis="z")
    m.box(0, -.05, .3, .035, .1, .04, GRIP, bev=.01); m.box(0, .1, .3, .012, .05, .015, GUNL, bev=0)


# ------------------------------------------------ thrown items, resting on the ground
T = dict(ao_dist=.15)


def bell_shape(m, r, h, y, mat=BRONZE, n=12):
    m.lathe(0, y, 0, [(r, 0), (r * 1.04, h * .05), (r * .9, h * .16), (r * .66, h * .5), (r * .58, h * .8), (r * .34, h * .96), (0, h)], mat, n=n)
    m.torus(0, y + h * .2, 0, r * .88, r * .05, BRONZE_D, n=n, k=4); m.lathe(0, y - .001, 0, [(0, h * .6), (r * .6, h * .4), (r * .95, .0), (r, 0)], BRONZE_D, n=n)


@model(**T)
def bell_hand(m):
    bell_shape(m, .125, .19, .0); m.cyl(0, .18, 0, .02, .02, BRONZE, n=7); m.lathe(0, .2, 0, [(.018, 0), (.03, .05), (.022, .11), (.034, .15), (.02, .18), (0, .19)], WOOD_D, n=8); m.ball(.03, .02, .02, .03, IRON, sub=1)


@model(**T)
def bell_tin(m):
    # wind-up alarm clock with twin bells
    m.cyl(0, .13, -.045, .11, .09, RED, n=14, axis="z", bev=.012); m.cyl(0, .13, .046, .092, .004, CREAM, n=14, axis="z"); m.torus(0, .13, .045, .098, .01, BRONZE, n=14, k=4, axis="z")
    m.box(0, .13, .052, .01, .065, .004, HAZ_K, bev=0); m.box(.022, .127, .052, .045, .01, .004, HAZ_K, bev=0)
    for i in range(12):
        a = i * PI / 6
        m.box(.075 * math.sin(a), .125 + .075 * math.cos(a), .051, .008, .012, .003, HAZ_K, bev=0)
    for s in (-1, 1):
        with m.at(s * .065, .235, 0, rz=-s * .5):
            m.lathe(0, 0, 0, [(.05, 0), (.046, .02), (.025, .042), (0, .048)], BRONZE, n=9); m.cyl(0, .045, 0, .008, .015, STEEL, n=5)
        m.beam((s * .06, .04, 0), (s * .09, 0, .0), .02, .02, STEEL)
    m.tube([(-.05, .27, -.02), (-.03, .32, -.02), (.03, .32, -.02), (.05, .27, -.02)], .008, STEEL, n=4); m.box(0, .24, 0, .012, .05, .02, STEEL, bev=0); m.box(0, .11, -.09, .05, .03, .012, BRONZE, bev=.003)


@model(**T)
def bell_musicbox(m):
    m.box(0, 0, 0, .28, .13, .2, Mat("7b4a63", .5, vary=.1, wear=.6, edge="d8a35c"), bev=.014); m.box(0, .115, 0, .255, .02, .175, CREAM, bev=0)
    with m.at(0, .13, -.1, rx=-1.1):
        m.box(0, 0, .1, .28, .025, .2, Mat("7b4a63", .5, vary=.1, wear=.6, edge="d8a35c"), bev=.008); m.box(0, -.004, .1, .23, .006, .15, LIT.but(glow=.5, color="e8a35c"), bev=0)
    for s in (-1, 1):
        for z in (-1, 1):
            m.box(s * .125, 0, z * .087, .035, .05, .032, BRONZE, bev=.004)
    # little dancing bell figure
    m.cyl(0, .13, .01, .05, .012, BRONZE, n=9); m.lathe(0, .142, .01, [(.045, 0), (.04, .02), (.012, .065), (.018, .09), (.01, .105)], WHITE, n=8); m.ball(0, .262, .01, .018, CREAM, sub=1); m.rod((0, .23, .01), (.045, .275, .01), .005, CREAM, 3); m.rod((0, .23, .01), (-.045, .275, .01), .005, CREAM, 3)
    m.tube([(.14, .07, 0), (.17, .07, 0), (.17, .12, 0), (.19, .12, 0)], .007, BRONZE, n=4); m.ball(.195, .12, 0, .013, RED, sub=1)
    m.prism([(-.03, 0), (.03, 0), (.024, .015), (.016, .045), (-.016, .045), (-.024, .015)], .006, BRONZE, y=.045, z=.103, bev=0)


@model(**T)
def bell_siren(m):
    m.cyl(0, 0, 0, .14, .035, STEEL_D, n=10, bev=.008); m.box(0, .035, 0, .13, .14, .13, RED, bev=.015); m.box(0, .06, .068, .08, .08, .006, HAZ_K, bev=0); m.cyl(0, .1, .07, .015, .012, LIT_G, n=6, axis="z")
    for s in (-1, 1):
        prof = [(.025, 0), (.03, .03), (.05, .065), (.1, .1)]
        m.lathe(s * .04, .24, 0, [(r, h) for r, h in prof] if s > 0 else [(r, -h) for r, h in prof][::-1], HAZ_Y, n=10, axis="x"); m.cyl(s * .135 if s > 0 else -.137, .24, 0, .085, .002, HAZ_K, n=10, axis="x")
    m.cyl(-.045, .24, 0, .032, .09, STEEL, n=8, axis="x"); m.rod((0, .17, 0), (0, .24, 0), .02, STEEL, 6); m.cyl(0, .27, 0, .032, .02, STEEL_D, n=8); m.lathe(0, .29, 0, [(.028, 0), (.028, .045), (.018, .065), (0, .07)], LIT_R, n=8)


@model(**T)
def bell_flare(m):
    bell_shape(m, .115, .17, .0, BRONZE_D)
    for i in range(3):
        a = i * 2.094
        m.cyl(.03 * math.cos(a), .16, .03 * math.sin(a), .022, .15, RED, n=7); m.cyl(.03 * math.cos(a), .3, .03 * math.sin(a), .023, .025, CREAM, n=7); m.lathe(.03 * math.cos(a), .32, .03 * math.sin(a), [(.008, 0), (.016, .02), (0, .06)], LIT.but(color="ff6a1e"), n=5)
    m.torus(0, .22, 0, .056, .009, HAZ_K, n=9, k=4); m.torus(0, .035, 0, .117, .01, LIT.but(color="ff7a24"), n=12, k=4)


@model(**T)
def g_caltrops(m):
    r = m.rng
    for i in range(7):
        a, d = i * 2.4, .15 * (i > 0) + .02 * (i % 3)
        with m.at(d * math.cos(a), .035, d * math.sin(a), ry=i * 1.3, s=1.0):
            pts = [(0, .075, 0), (.06, -.033, .03), (-.055, -.033, .035), (0, -.033, -.065)]
            for p in pts:
                m.rod((0, 0, 0), p, .01, STEEL if i % 2 else RUSTY, 4, r2=.001)


@model(**T)
def g_firebomb(m):
    G = Mat("7fb06a", .12, .1, vary=.05, wear=0, dirt=0)
    m.lathe(0, 0, 0, [(.06, 0), (.07, .02), (.07, .15), (.05, .2), (.026, .23), (.026, .29), (.034, .295), (.034, .31), (0, .31)], G, n=10); m.cyl(0, .02, 0, .072, .09, Mat("d9882e", .2, wear=0, dirt=0), n=10, cap=False); m.cyl(0, .06, 0, .0735, .05, CREAM, n=10, cap=False)
    m.tube([(0, .29, 0), (.0, .34, 0), (.03, .37, .01), (.05, .35, .02)], .018, CLOTH, n=5); m.lathe(.02, .35, .01, [(.012, 0), (.03, .03), (.016, .07), (0, .11)], FIRE_Y, n=6)


@model(**T)
def g_smoke(m):
    m.lathe(0, 0, 0, [(.08, 0), (.09, .02), (.09, .18), (.07, .21), (.07, .22), (0, .22)], Mat("8fb3b8", .15, .1, wear=0, dirt=0), n=10); m.cyl(0, .02, 0, .092, .14, Mat("c9ced0", .9, vary=.2, scale=14, wear=0, dirt=0), n=10, cap=False)
    m.cyl(0, .21, 0, .078, .035, BRONZE, n=10, bev=.006); m.tube([(0, .24, 0), (.02, .29, 0), (.05, .3, .01)], .007, CLOTH, n=4); m.torus(0, .1, 0, .093, .008, CLOTH, n=10, k=4); m.torus(0, .13, 0, .093, .008, CLOTH, n=10, k=4)


@model(ao_dist=.4)
def g_barricade(m):
    for x in (-.8, .8):
        m.beam((x, 0, -.24), (x, 1.05, .02), .08, .08, WOOD_D); m.beam((x, 0, .24), (x, 1.05, -.02), .08, .08, WOOD_D); m.box(x, .3, 0, .06, .08, .36, WOOD_D, bev=.01)
    for y, r, c in ((.86, .015, WOOD), (.55, -.03, WOOD_L), (.24, .02, WOOD)):
        m.box(0, y, .1 if y < .8 else .04, 2.0, .2, .045, c, bev=.01, rz=r, cut=.5)
    for k in range(4):
        m.box(-.72 + k * .48, .9, .07, .16, .14, .012, RED if k % 2 else WHITE, bev=0, rz=.015)
    for x in (-.55, 0, .55):  # spikes toward the crowd
        m.beam((x, .1, -.05), (x * 1.05, .72, .42), .06, .06, WOOD_D); m.rod((x * 1.05, .7, .4), (x * 1.08, .86, .53), .04, WOOD_L, 4, r2=.004)
    m.tube([(-.95, .8, .14), (-.5, .7, .16), (0, .8, .16), (.5, .7, .16), (.95, .8, .14)], .012, RUSTY, n=4)
    for i in range(9):
        x = -.88 + i * .22
        m.rod((x - .04, .7 + .08 * (i % 2), .13), (x + .04, .8 + .06 * (i % 2), .2), .006, RUSTY, 3)


@model(**T)
def g_mine(m):
    m.cyl(0, 0, 0, .19, .05, CANVAS, n=12, bev=.012); m.cyl(0, .05, 0, .12, .025, STEEL_D, n=10, bev=.008); m.cyl(0, .075, 0, .05, .02, RED, n=8, bev=.004); m.cyl(0, .094, 0, .02, .012, LIT_R, n=6)
    for i in range(6):
        a = i * PI / 3
        m.box(.15 * math.cos(a), .045, .15 * math.sin(a), .05, .016, .028, HAZ_Y if i % 2 else HAZ_K, bev=0, ry=-a)
    for i in range(3):
        a = i * 2.094
        m.beam((.17 * math.cos(a), .02, .17 * math.sin(a)), (.25 * math.cos(a), .0, .25 * math.sin(a)), .03, .015, STEEL)


@model(**T)
def g_medkit(m):
    m.box(0, 0, 0, .36, .24, .15, RED.but(metal=0, rough=.9), bev=.035); m.box(0, .06, .077, .12, .12, .008, WHITE, bev=0); m.box(0, .078, .083, .028, .085, .006, RED, bev=0); m.box(0, .107, .083, .085, .028, .006, RED, bev=0)
    m.tube([(-.08, .23, 0), (-.06, .29, 0), (.06, .29, 0), (.08, .23, 0)], .013, HAZ_K, n=5); m.box(0, .17, .076, .3, .012, .008, CREAM, bev=0); m.box(.12, .16, .08, .02, .035, .012, BRONZE, bev=0)
    for s in (-1, 1):
        m.box(s * .185, .05, 0, .03, .13, .1, RED.but(metal=0, rough=.9, color="a83a28"), bev=.012)
