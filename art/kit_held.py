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


# ------------------------------------------------ the odd ones: depot junk turned into weapons. Colors far apart, outlines readable from above
LANE = Mat("d9a968", .35, vary=.1, scale=2.4, wear=.4, streak=.35, dirt=0); IRONB = Mat("3d4248", .2, .7, vary=.08, wear=.5, edge="9aa6ac", dirt=0); JAPAN = Mat("3a3d4a", .22, .35, vary=.05, wear=.5, edge="8c8f98", dirt=0); GILT = Mat("f0bf4e", .3, .6, glow=.12, wear=.2, dirt=0)
WAFFLE = Mat("d69a4a", .8, vary=.12, scale=6, wear=.3, edge="f0c884", dirt=0); MINT = Mat("a9dccb", .42, .05, vary=.05, wear=.5, edge="f4fff8", dirt=.08); PINK = Mat("f09aa6", .42, .05, vary=.05, wear=.4, dirt=0); FROST = Mat("e6fbff", .3, 0, glow=.35, wear=0, dirt=0, vary=.08); ICE = Mat("a4e4fa", .1, 0, glow=.4, wear=0, dirt=0, vary=.12)
COPPER = Mat("d9794a", .3, .65, vary=.1, wear=.5, edge="ffc09a", dirt=0); POT = Mat("5b646c", .42, .4, vary=.1, wear=.7, edge="c0cace", dirt=0); ROPE = Mat("d8bd84", .92, vary=.14, scale=9, wear=.2, dirt=0); NAVY = BLUE.but(color="335a86", dirt=0); WALNUT = Mat("8a4a2c", .4, vary=.16, scale=3, wear=.5, edge="cf8d58", streak=.4, dirt=0); BRASS = Mat("e0a848", .24, .7, vary=.06, wear=.6, edge="ffe2a0", dirt=0)
HOSEC = Mat("d0402c", .85, vary=.12, scale=8, wear=.3, edge="e8b090", dirt=0); TAR = Mat("1d1a20", .06, .25, vary=.04, wear=0, dirt=0, ao=.5); EMBER = LIT.but(color="ff7a24", glow=1); CREAMC = CREAM.but(dirt=0); REDC = RED.but(dirt=0); LILAC = Mat("8d4a78", .5, .1, vary=.06, wear=.4, dirt=0)


def odd(fn):
    return model(bevmin=.0075, thin=125, **H)(fn)


def link(m, p, d, big, up, mat, s=1.0):
    """One chain link at p along d: a tram link is a ring, a bicycle link two plates and a roller."""
    x, y, z = p; h = math.atan2(d[0], d[2]); e = -math.asin(max(-1, min(1, d[1] / (math.sqrt(sum(v * v for v in d)) or 1))))
    with m.at(x, y, z, ry=h, rx=e, rz=(PI / 2 if up else 0), s=s):
        if big:
            m.tube([(-.013, 0, -.017), (-.008, 0, -.029), (.008, 0, -.029), (.013, 0, -.017), (.013, 0, .017), (.008, 0, .029), (-.008, 0, .029), (-.013, 0, .017)], .0072, mat, n=4, closed=True)
        else:
            m.box(0, -.007, 0, .017, .014, .036, mat, bev=0)
            m.cyl(-.012, 0, -.019, .008, .024, BRASS, n=5, axis="x")


def chain(m, path, mats=(GUNL, STEEL), step=.04, big=lambda i: i % 2 == 0, s=1.0):
    """Links laid along a path of points."""
    import bisect
    acc = [0]
    for a, b in zip(path, path[1:]):
        acc.append(acc[-1] + math.dist(a, b))
    n = int(acc[-1] / step)
    for i in range(n):
        t = (i + .5) * step; k = min(len(path) - 2, bisect.bisect(acc, t) - 1); f = (t - acc[k]) / max(1e-6, acc[k + 1] - acc[k]); a, b = path[k], path[k + 1]
        link(m, tuple(a[j] + (b[j] - a[j]) * f for j in range(3)), tuple(b[j] - a[j] for j in range(3)), big(i), i % 4 == 0, mats[i % len(mats)], s)


def hilt(m):
    m.ball(0, 0, -.145, .034, BRASS, sub=1); m.cyl(0, 0, -.12, .021, .2, REDC.but(color="7c3a2c", rough=.8), n=8, axis="z")
    for k in range(5):
        m.torus(0, 0, -.1 + k * .038, .0225, .0055, BLK, n=8, k=3, axis="z")
    m.cyl(0, 0, .08, .034, .025, BRASS, n=10, axis="z", bev=.006); m.lathe(0, 0, .105, [(.026, 0), (.03, .02), (.02, .06), (.024, .085), (.012, .1)], BRASS, n=8, axis="z")
    m.tube([(0, .03, .09), (0, .075, .04), (0, .075, -.06), (0, .03, -.12)], .0075, BRASS, n=5)


@odd
def whip(m):
    hilt(m); path = [(0, 0, .2)]
    # three hanging loops, each a little wider, then the loose end with the coupling hook
    for i in range(25):
        a = PI * .5 - i * 2 * PI / 12; R = .15 + i * .0022; path.append((-.07 + i * .006, -.15 + R * math.sin(a) * 1.02, .1 + R * math.cos(a)))
    path += [(.11, -.06, .4), (.1, -.1, .5)]
    chain(m, path, (STEEL.but(dirt=0, color="b4bcc0"), BRASS), step=.076, s=1.95)
    m.tube([(.1, -.1, .48), (.1, -.13, .56), (.1, -.2, .58), (.1, -.24, .53), (.1, -.22, .47), (.1, -.18, .48)], .02, BRASS, n=5, r2=.008)


@odd
def x_hilt(m):
    hilt(m)


@odd
def x_link(m):
    for k in (-1, 1):
        m.box(k * .02, -.014, 0, .01, .028, .1, GUNL, bev=.003)
    m.cyl(-.024, 0, -.032, .016, .048, BRASS, n=6, axis="x"); m.tube([(-.024, 0, .03), (-.014, 0, .02), (.014, 0, .02), (.024, 0, .03), (.024, 0, .075), (.014, 0, .088), (-.014, 0, .088), (-.024, 0, .075)], .01, STEEL.but(dirt=0), n=4, closed=True)


@odd
def x_hook(m):
    m.cyl(0, 0, -.06, .035, .06, BRASS, n=7, axis="z", bev=.008); m.tube([(0, 0, 0), (0, .0, .07), (.05, 0, .13), (.12, 0, .12), (.15, 0, .05), (.11, 0, .0), (.075, 0, .02)], .03, BRASS, n=6, r2=.012)


@odd
def tramdoor(m):
    W, Y0, H, Z, cx = .31, -.5, .98, .17, .13  # half width, foot, height, how far ahead of the fist, middle
    with m.at(cx, 0, Z + .03, rx=-.44, ry=-.3):
        # rubber lip, then the painted leaf with a round-shouldered top
        out = lambda w, y0, y1, r: [(-w, y0), (w, y0), (w, y1 - r), (w - r * .3, y1 - r * .3), (w - r, y1), (-w + r, y1), (-w + r * .3, y1 - r * .3), (-w, y1 - r)]
        m.prism(out(W + .014, Y0 - .01, Y0 + H + .012, .1), .026, BLK, z=0, bev=.006); m.prism(out(W, Y0, Y0 + .44, .001), .042, REDC, z=.003, bev=.01, cut=.12); m.prism(out(W, Y0 + .44, Y0 + H, .09), .04, CREAMC, z=.003, bev=.008)
        m.box(0, Y0 + .425, .012, W * 2 + .012, .03, .04, BRASS, bev=.005); m.box(0, Y0, .014, W * 2 + .008, .075, .042, BRASS, bev=.006)
        for x in (-.26, -.13, 0, .13, .26):
            m.cyl(x, Y0 + .037, .034, .008, .008, GUN, n=5, axis="z")
        # window: rounded frame, two panes, one cracked, wire guard
        m.prism(out(W - .055, Y0 + .53, Y0 + H - .055, .06), .052, BRASS, z=.004, bev=.006); m.prism(out(W - .078, Y0 + .553, Y0 + H - .078, .05), .058, GLASS.but(color="8fd0de", glow=.16), z=.004, bev=0)
        m.box(0, Y0 + .54, .006, .02, .37, .062, BRASS, bev=.004)
        for a, b in (((-.2, Y0 + .58), (-.12, Y0 + .7)), ((-.12, Y0 + .7), (-.04, Y0 + .66)), ((-.12, Y0 + .7), (-.17, Y0 + .86)), ((-.12, Y0 + .7), (-.05, Y0 + .82))):
            m.rod((*a, .036), (*b, .036), .0035, WHITE, 3)
        for y in (.62, .72, .82):
            m.rod((-W + .06, Y0 + y, .044), (W - .06, Y0 + y, .044), .0055, GUNL, 4)
        # number plate, pressed panel, lamp, dents and scrapes
        m.cyl(0, Y0 + .25, .022, .1, .014, CREAMC, n=16, axis="z", bev=.004); m.torus(0, Y0 + .25, .036, .1, .008, BRASS, n=16, k=4, axis="z"); m.box(.005, Y0 + .285, .038, .085, .022, .006, BLK, bev=0); m.box(.012, Y0 + .185, .038, .022, .12, .006, BLK, bev=0, rz=-.28)
        for x in (-.21, .21):
            m.box(x, Y0 + .12, .024, .1, .27, .01, REDC.but(color="a83826"), bev=.004); m.ball(x + .02, Y0 + .2, .03, .034, REDC.but(color="7e2a1e"), sub=1, s=(1, 1.2, .25))
        for x, y, l, r in ((-.18, .16, .16, .5), (.2, .34, .13, -.7), (.09, .09, .14, .2), (-.23, .48, .1, 1.1)):
            m.box(x, Y0 + y, .032, l, .008, .003, STEEL, bev=0, rz=r)
        m.cyl(W - .03, Y0 + .47, .02, .03, .03, LIT_R, n=9, axis="z"); m.torus(W - .03, Y0 + .47, .04, .03, .007, BRASS, n=9, k=3, axis="z")
        for y in (.12, .84):
            m.cyl(-W - .02, Y0 + y, -.005, .02, .1, GUN, n=7)
    # behind it: the bar it is carried by and the strap for the forearm
    m.tube([(0, .1, Z - .02), (0, .1, .0), (0, -.1, .0), (0, -.1, Z + .04)], .017, BRASS, n=6); m.tube([(.27, .04, Z - .02), (.27, .04, .05), (.27, -.08, .05), (.27, -.08, Z - .03)], .017, GRIP, n=5)


@odd
def icebox(m):
    grip(m, -.06)
    # the vendor's box: rounded lid, two hatches like scoops, a striped skirt
    m.box(0, -.06, .04, .19, .13, .3, MINT, bev=.03, seg=2); m.cyl(0, .07, -.11, .096, .3, CREAMC, n=14, axis="z", bev=.014)
    for i in range(6):
        for s in (-1, 1):
            m.box(s * .097, .035, -.082 + i * .049, .012, .045, .046, PINK if i % 2 else WHITE.but(dirt=0), bev=0)
    for z, c in ((-.035, PINK), (.105, Mat("7a4a34", .4, wear=0, dirt=0))):
        m.torus(0, .155, z, .054, .01, BRASS, n=12, k=4); m.ball(0, .157, z, .054, c, sub=2, s=(1, .95, 1), bump=.16, bs=3, soft=179); m.ball(0, .213, z, .013, REDC, sub=1)
    for s in (-1, 1):
        for z in (-.105, .185):
            m.box(s * .085, -.066, z, .035, .035, .035, BRASS, bev=.008)
        for k in range(4):
            m.box(s * .096, -.045 + k * .02, .05, .008, .008, .16, FROST, bev=0)
    # waffle cone for a barrel, crusted with frost, icicles under it
    m.lathe(0, .03, .18, [(.034, 0), (.05, .06), (.074, .17), (.1, .27), (.105, .275), (.09, .262), (.02, .12)], WAFFLE, n=12, axis="z")
    for k in range(5):
        a = k * PI / 2.5
        m.rod((.036 * math.cos(a), .03 + .036 * math.sin(a), .185), (.1 * math.cos(a + .7), .03 + .1 * math.sin(a + .7), .445), .005, WAFFLE.but(color="a96c2c"), 3); m.rod((.036 * math.cos(a), .03 + .036 * math.sin(a), .185), (.1 * math.cos(a - .7), .03 + .1 * math.sin(a - .7), .445), .005, WAFFLE.but(color="a96c2c"), 3)
    for k in range(9):
        a = k * 2 * PI / 9
        m.ball(.1 * math.cos(a), .03 + .1 * math.sin(a), .447, .02 + .006 * (k % 3), FROST.but(color="d4f4fd", glow=.15), sub=1, s=(1.25, 1.1, .8), bump=.5)
    m.torus(0, .03, .449, .1, .016, FROST.but(color="d4f4fd", glow=.15), n=14, k=4, axis="z")
    for x, l in ((-.05, .07), (-.015, .1), (.03, .08), (.062, .05)):
        m.cyl(x, -.05 - l, .44, .001, l, ICE, n=4, r2=.011)
    m.ball(0, .03, .33, .03, ICE, sub=1); m.tube([(-.05, .0, -.12), (-.05, -.05, -.17), (-.03, -.12, -.12), (0, -.11, -.06)], .012, BLK, n=5)
    m.tube([(-.07, .15, -.1), (-.07, .22, -.09), (.07, .22, -.09), (.07, .15, -.1)], .01, BRASS, n=5)


def drumwire(m, x0, w, R, y, z, flange=REDC):
    """a cable drum lying across: wound wire between two flanges with holes"""
    for s in (0, 1):
        m.cyl(x0 + s * w - .008, y, z, R, .016, flange, n=16, axis="x", bev=.005)
        for i in range(5):
            a = i * 2 * PI / 5
            m.cyl(x0 + (w + .0085 if s else -.0115), y + R * .62 * math.cos(a), z + R * .62 * math.sin(a), R * .17, .003, BLK, n=7, axis="x")
        m.torus(x0 + s * w, y, z, R, .007, BRASS, n=16, k=3, axis="x")
    n = 6
    for i in range(n):
        m.torus(x0 + w * (i + .5) / n, y, z, R * .72, w / n * .58, COPPER, n=12, k=3, axis="x")


@odd
def wiregun(m):
    grip(m); m.box(0, -.015, .06, .05, .06, .24, TEAL.but(dirt=0), bev=.012); m.box(0, .04, .12, .03, .05, .06, GUN, bev=.006)
    drumwire(m, -.085, .17, .125, .135, .06)
    m.cyl(-.13, .135, .06, .016, .26, BRASS, n=7, axis="x"); m.beam((.13, .135, .06), (.13, .22, .0), .016, .02, GUNL); m.cyl(.12, .22, .0, .016, .07, GRIP, n=7, axis="x", bev=.004)
    # twin prongs with a peg between them and the wire run up to it
    for s in (-1, 1):
        m.tube([(s * .02, .01, .16), (s * .055, .01, .24), (s * .055, .01, .37), (s * .03, .01, .44)], .013, GUNL, n=5, r2=.009); m.ball(s * .055, .01, .3, .02, BRASS, sub=1)
    m.cyl(0, .01, .17, .024, .06, BRASS, n=8, axis="z"); m.cyl(0, .01, .23, .012, .22, STEEL.but(dirt=0), n=6, axis="z"); m.cyl(0, .01, .45, .02, .07, REDC, n=6, axis="z", r2=.002); m.torus(0, .01, .28, .03, .007, COPPER, n=9, k=3, axis="z")
    m.tube([(0, .22, .1), (0, .16, .2), (0, .06, .27), (0, .035, .28)], .005, COPPER, n=3); m.torus(0, .1, .215, .014, .005, BRASS, n=7, k=3, axis="x")


def machine(m, s=1.0, moving=True):
    """The head of an old sewing machine. The needle end points ahead, the hand wheel is at the back."""
    with m.at(s=s):
        m.box(0, 0, .0, .15, .028, .4, WALNUT, bev=.008); m.box(0, .028, .0, .12, .012, .36, JAPAN, bev=.004)
        # pillar, arm that swells and narrows, head
        m.prism([(-.17, .04), (-.06, .04), (-.075, .09), (-.085, .14), (-.08, .175), (-.03, .19), (.06, .186), (.115, .19), (.14, .175), (.145, .1), (.175, .1), (.18, .2), (.165, .235), (.12, .25), (.04, .242), (-.08, .255), (-.14, .25), (-.17, .22), (-.165, .13)], .062, JAPAN, axis="x", bev=.014, seg=1)
        for x in (-.0325, .0325):  # gilt scrolls down the arm
            for z, y, r in ((-.115, .1, .018), (-.12, .15, .022), (-.05, .222, .014), (.0, .216, .017), (.05, .216, .014)):
                m.torus(x, y, z, r, .0032, GILT, n=8, k=3, axis="x")
            m.rod((x, .206, -.07), (x, .204, .11), .003, GILT, 3); m.rod((x, .236, -.07), (x, .23, .11), .003, GILT, 3); m.cyl(x * .98 - .002, .175, .162, .02, .004, GILT, n=8, axis="x")
        m.cyl(0, .245, -.07, .008, .05, STEEL.but(dirt=0), n=5); m.cyl(0, .262, -.07, .024, .045, REDC, n=9, bev=.003); m.cyl(0, .26, -.07, .03, .006, WOOD_L, n=9); m.cyl(0, .305, -.07, .03, .006, WOOD_L, n=9)
        m.tube([(.0, .3, -.045), (0, .3, .04), (.0, .27, .12), (.02, .22, .185), (.0, .16, .185)], .0028, REDC, n=3)
        m.cyl(0, .19, -.2, .02, .04, STEEL.but(dirt=0), n=7, axis="z"); m.cyl(0, .235, .16, .02, .022, STEEL.but(dirt=0), n=8, bev=.004)
        m.box(0, .04, .16, .05, .006, .07, STEEL.but(dirt=0), bev=0)
        if moving:
            wheelz(m, 0, .19, -.215); needle(m, 0, .0, .162)


def wheelz(m, x, y, z, R=.075):
    m.torus(x, y, z, R, .013, JAPAN, n=14, k=5, axis="z"); m.torus(x, y, z - .011, R, .005, GILT, n=14, k=3, axis="z"); m.cyl(x, y, z - .02, .024, .035, BRASS, n=8, axis="z", bev=.004)
    for i in range(5):
        a = i * 2 * PI / 5
        m.rod((x, y, z), (x + R * math.cos(a), y + R * math.sin(a), z), .0075, JAPAN, 4)
    m.cyl(x + R * .7, y, z - .05, .012, .04, CREAMC, n=6, axis="z")


def needle(m, x, y, z):
    m.cyl(x, y + .115, z, .011, .06, STEEL.but(dirt=0), n=6); m.cyl(x, y + .055, z, .0015, .062, Mat("eef4f6", .15, .7, glow=.3, wear=0, dirt=0), n=5, r2=.0065); m.box(x, y + .108, z, .03, .014, .02, BRASS, bev=.003)


@odd
def treadle(m):
    with m.at(0, -.035, .1):
        machine(m)
    m.prism([(-.03, -.14), (.03, -.15), (.04, .0), (-.03, .0)], .038, GRIP, x=0, y=-.03, z=.0, axis="x", bev=.008)


@model(ao_dist=.3, bevmin=.0075, thin=125)
def x_treadle(m):
    # table on cast iron legs, the pedal between them. Runs along Z
    m.box(0, .66, 0, .46, .045, .86, WALNUT, bev=.012); m.box(0, .6, 0, .36, .06, .7, WALNUT.but(color="6f3a24"), bev=.01); m.box(.17, .605, .12, .12, .055, .26, WALNUT, bev=.006); m.cyl(.23, .632, .12, .013, .02, BRASS, n=6, axis="x")
    IR = JAPAN.but(color="3f4a52", edge="aab6ba")
    for z in (-.33, .33):
        for s in (-1, 1):
            m.tube([(s * .19, .6, z), (s * .13, .45, z), (s * .16, .28, z), (s * .25, .02, z)], .022, IR, n=5); m.ball(s * .25, .025, z, .032, IR, sub=1); m.torus(s * .075, .42, z, .055, .011, IR, n=8, k=3, axis="z")
        m.beam((-.16, .3, z), (.16, .3, z), .03, .02, IR); m.beam((-.21, .12, z), (.21, .12, z), .03, .02, IR); m.torus(0, .5, z, .05, .012, GILT, n=9, k=3, axis="z"); m.cyl(0, .35, z - .008, .035, .016, GILT, n=6, axis="z")
    m.beam((0, .12, -.33), (0, .12, .33), .03, .03, IR)
    for k in range(5):
        m.box(-.13 + k * .065, .14, .02, .04, .02, .3, IR, bev=.004, rx=.18)
    m.box(0, .13, -.12, .33, .025, .03, IR, bev=.004, rx=.18); m.box(0, .17, .16, .33, .025, .03, IR, bev=.004, rx=.18)
    # drive wheel on the side with its belt
    m.torus(-.2, .32, -.16, .17, .016, IR, n=16, k=4, axis="x"); m.cyl(-.215, .32, -.16, .03, .03, BRASS, n=8, axis="x")
    for i in range(5):
        a = i * 2 * PI / 5
        m.rod((-.2, .32, -.16), (-.2, .32 + .16 * math.cos(a), -.16 + .16 * math.sin(a)), .009, IR, 4)
    m.cyl(0, .7, 0, .1, .035, BRASS, n=12, bev=.008)


@model(ground=False, bevmin=.0075, thin=125, ao_dist=.15)
def x_tread_head(m):
    machine(m, 1.5, False)


@model(ground=False, bevmin=.0075, thin=125, ao_dist=.1)
def x_tread_wheel(m):
    wheelz(m, 0, 0, 0, .115)


@model(ground=False, bevmin=.0075, thin=125, ao_dist=.05)
def x_tread_needle(m):
    with m.at(0, -.19, 0, s=1.5):
        needle(m, 0, 0, 0)


def irons(m, z, s=1.0, L=.3):
    """a barbed whaling head on its shaft, tip at z + L"""
    BL = Mat("d5dadb", .22, .55, wear=.3, dirt=0, edge="ffffff")
    m.cyl(0, 0, z - .02, .013 * s, L * .72, GUNL, n=6, axis="z"); m.prism([(z + L, 0), (z + L - .1 * s, .034 * s), (z + L - .155 * s, .012 * s), (z + L - .155 * s, -.012 * s), (z + L - .1 * s, -.034 * s)], .016 * s, BL, axis="x", bev=.004)
    for k in (-1, 1):
        m.faces([(0, .009 * s, z + L - .02), (k * .078 * s, 0, z + L - .19 * s), (k * .05 * s, 0, z + L - .13 * s), (k * .012 * s, .012 * s, z + L - .12 * s), (k * .012 * s, -.012 * s, z + L - .12 * s), (0, -.009 * s, z + L - .02)], [(0, 1, 2) if k > 0 else (0, 2, 1), (0, 2, 3) if k > 0 else (0, 3, 2), (5, 2, 1) if k > 0 else (5, 1, 2), (5, 4, 2) if k > 0 else (5, 2, 4)], BL, soft=10)
    m.torus(0, 0, z + .02, .018 * s, .008 * s, BRASS, n=8, k=3, axis="z")


@odd
def harpoon(m):
    m.prism([(-.3, -.11), (-.24, -.11), (-.07, -.03), (.3, -.025), (.32, .02), (-.08, .025), (-.3, .0)], .048, NAVY, axis="x", bev=.012); m.box(0, -.13, .0, .034, .11, .045, GRIP, bev=.008, rx=-.2); m.torus(0, -.045, .05, .03, .006, BRASS, n=8, k=3, axis="x")
    for z in (.02, .17, .29):
        m.torus(0, .035, z, .031, .009, BRASS, n=9, k=4, axis="z")
    with m.at(0, .035, 0):
        m.cyl(0, 0, -.1, .019, .5, GUN, n=8, axis="z"); irons(m, .36, 1.5, .4)
    # line tub slung under the barrel, the coil shows from above on both sides
    m.lathe(0, -.12, .2, [(.105, 0), (.13, .07), (.138, .1), (.122, .1), (.1, .08), (0, .08)], WOOD_L.but(dirt=0), n=14)
    for y, r in ((-.06, .131),):
        m.torus(0, y, .2, r, .007, GUN, n=14, k=3)
    for i, (r, y) in enumerate(((.12, -.012), (.098, .002), (.075, -.006), (.112, .012), (.088, .02))):
        m.torus(.003 * (i % 3), y, .2 + .004 * (i % 2), r, .0135, ROPE, n=12, k=3)
    m.tube([(.09, .012, .27), (.07, .03, .36), (.03, .02, .4), (.0, .035, .43)], .011, ROPE, n=4); m.cyl(.0, .08, -.08, .03, .03, BRASS, n=9, axis="z", bev=.006); m.cyl(-.055, .035, .06, .011, .11, BRASS, n=6, axis="x")


@odd
def x_harpoon(m):
    m.cyl(0, 0, -.4, .018, .5, WOOD_L.but(dirt=0), n=6, axis="z"); irons(m, .02, 2.0, .46); m.torus(0, 0, -.38, .03, .012, BRASS, n=8, k=3, axis="x")
    for k in range(3):
        m.torus(0, 0, -.3 + k * .03, .022, .012, ROPE, n=7, k=3, axis="z")


def smooth(p, k=3):
    """A soft curve through a few points."""
    out = []; q = [p[0], *p, p[-1]]
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for j in range(k):
            t = j / k; out.append(tuple(.5 * (2 * b[n] + (c[n] - a[n]) * t + (2 * a[n] - 5 * b[n] + 4 * c[n] - d[n]) * t * t + (3 * b[n] - a[n] - 3 * c[n] + d[n]) * t ** 3) for n in range(3)))
    return out + [p[-1]]


@odd
def hose(m):
    # the branch: tapering brass with a lever, two grips and a wide bell mouth
    m.lathe(0, 0, .02, [(.045, 0), (.05, .03), (.044, .08), (.036, .2), (.026, .34), (.024, .4), (.034, .415), (.052, .45), (.06, .49), (.052, .492), (.03, .45), (0, .44)], BRASS, n=12, axis="z")
    for z, r in ((.03, .058), (.1, .05), (.36, .034)):
        m.torus(0, 0, z, r, .009, GUN if z == .1 else REDC, n=12, k=4, axis="z")
    m.tube([(0, .045, .12), (0, .1, .1), (0, .11, .02)], .011, REDC, n=5); m.ball(0, .112, .01, .02, REDC, sub=1)
    m.prism([(-.03, -.12), (.025, -.13), (.035, -.03), (-.02, -.03)], .036, GRIP, axis="x", bev=.008); m.box(0, -.13, .2, .034, .1, .036, GRIP, bev=.008)
    for i in range(5):
        a = i * 2 * PI / 5
        m.box(.062 * math.cos(a), -.012 + .062 * math.sin(a), .045, .022, .024, .024, BRASS, bev=.004)
    # canvas hose sweeping back and round to the reel
    pts = [(0, 0, .03), (0, -.01, -.06), (-.0, -.05, -.16), (.0, -.12, -.22), (.06, -.2, -.2), (.15, -.22, -.14), (.24, -.2, -.2), (.3, -.1, -.32), (.3, .02, -.42)]
    m.tube(smooth(pts), .037, HOSEC, n=7)
    for p in ((-.0, -.03, -.11), (.1, -.215, -.165), (.29, -.15, -.27)):
        m.ball(*p, .041, CREAMC, sub=1, s=(1, 1, .5))


@model(ground=False, bevmin=.0075, thin=125, ao_dist=.2)
def x_hosereel(m):
    # worn on the back: a red reel wound with canvas hose
    for s in (-1, 1):
        x = s * .09
        m.torus(x, 0, 0, .27, .02, REDC, n=18, k=5, axis="x"); m.cyl(x - .012, 0, 0, .055, .024, BRASS, n=10, axis="x", bev=.006)
        for i in range(6):
            a = i * PI / 3
            m.rod((x, 0, 0), (x, .26 * math.cos(a), .26 * math.sin(a)), .013, REDC, 4)
    for i in range(3):
        m.torus(-.052 + i * .052, 0, 0, .2, .032, HOSEC if i != 1 else CREAMC.but(color="e8a888"), n=16, k=5, axis="x")
    m.cyl(-.13, 0, 0, .02, .26, GUN, n=7, axis="x"); m.box(0, -.1, .2, .16, .34, .05, GRIP, bev=.012)


def horn(m, L, R, n=16, mat=BRASS, inner=LILAC, lobes=8):
    """a flared horn along +Z, scalloped like a flower"""
    prof = [(.028, 0), (.034, L * .25), (.05, L * .5), (.085, L * .72), (.15 * R / .24, L * .88), (R * .88, L * .97), (R, L)]
    vs, fs, vi = [], [], []
    for k, (r, z) in enumerate(prof):
        w = max(0, k - 2) / (len(prof) - 3)
        for i in range(n):
            a = 2 * PI * i / n; rr = r * (1 + (.09 if i % 2 else -.05) * w); zz = z - (.0 if i % 2 else .02) * w; vs.append((rr * math.cos(a), rr * math.sin(a), zz)); vi.append((rr * .97 * math.cos(a), rr * .97 * math.sin(a), zz + .004))
    for k in range(len(prof) - 1):
        for i in range(n):
            j = (i + 1) % n; fs.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    m.faces(vs, fs, mat, soft=40); m.faces(vi, [tuple(reversed(f)) for f in fs], inner, soft=40); m.tube([vs[(len(prof) - 1) * n + i] for i in range(n)], .0085, GILT, n=4, closed=True)
    for i in range(0, n, 2):  # ribs
        m.tube([vs[k * n + i] for k in range(2, len(prof))], .0045, GILT, n=3)


@odd
def gramophone(m):
    # the case rides on the forearm, the horn looks over the fist
    m.box(.1, -.13, .02, .27, .025, .27, WALNUT, bev=.008); m.box(.1, -.105, .02, .24, .095, .24, WALNUT, bev=.012); m.box(.1, -.012, .02, .265, .02, .265, WALNUT.but(color="a85f38"), bev=.007); m.box(.1, -.085, .142, .13, .055, .006, GILT, bev=0); m.box(.1, -.077, .146, .11, .04, .004, WALNUT.but(color="4a2618"), bev=0)
    for s in (-1, 1):
        for z in (-.105, .145):
            m.cyl(.1 + s * .118, -.105, z, .014, .1, GILT, n=6)
    m.cyl(.1, .008, .02, .112, .012, BRASS, n=18); m.cyl(.1, .02, .02, .118, .008, Mat("26242c", .18, .1, wear=0, dirt=0, vary=.03), n=20); m.cyl(.1, .0285, .02, .04, .002, REDC, n=12); m.cyl(.1, .028, .02, .006, .02, BRASS, n=5)
    for r in (.06, .08, .1):
        m.torus(.1, .0285, .02, r, .0016, Mat("5c5866", .2, .2, wear=0, dirt=0), n=18, k=3)
    m.tube([(-.02, .02, .02), (-.05, .03, .02), (-.05, -.05, .02), (-.09, -.05, .02)], .009, BRASS, n=4); m.cyl(-.12, -.05, .02, .014, .04, CREAMC, n=6, axis="x")
    # tone arm up from the back, elbow, then the horn
    m.tube([(.1, -.01, -.13), (.1, .1, -.15), (.1, .2, -.12), (.1, .235, -.04)], .024, BRASS, n=7); m.tube([(.1, .15, -.15), (.13, .11, -.08), (.15, .06, .0), (.15, .035, .04)], .009, BRASS, n=4); m.cyl(.15, .03, .045, .018, .022, GILT, n=7)
    with m.at(.1, .235, -.05, rx=-.12):
        horn(m, .42, .22)
    m.box(0, -.1, .0, .03, .1, .04, GRIP, bev=.006)


def ironball(m, x, y, z, r, sub=3):
    m.ball(x, y, z, r, IRONB, sub=sub, soft=120)
    for a, b in ((.0, 1.0), (.34, .82), (-.34, .82)):
        d = (math.sin(a) * .5, b, .35 if a == 0 else -.1); l = math.sqrt(sum(v * v for v in d)); d = tuple(v / l for v in d)
        m.ball(x + d[0] * r * .97, y + d[1] * r * .97, z + d[2] * r * .97, r * .15, BLK.but(color="16181c"), sub=1, s=(1, .5, 1))
    m.torus(x, y, z, r * 1.0, r * .055, REDC, n=20, k=4, axis="z")


@odd
def kegler(m):
    # a slice of bowling lane for a barrel, the ball in a claw on its swinging arm, a spring to throw it
    m.box(0, -.05, .24, .15, .03, .62, LANE, bev=.006, cut=.2)
    for s in (-1, 1):
        m.box(s * .088, -.055, .24, .026, .062, .62, REDC, bev=.008); m.box(s * .088, .006, .24, .012, .008, .6, BRASS, bev=0)
    for k in range(3):
        m.faces([(-.022, -.0185, .38 + k * .055), (.022, -.0185, .38 + k * .055), (0, -.0185, .425 + k * .055)], [(0, 2, 1)], REDC.but(color="8a2a1c"), double=True)
    m.box(0, -.062, .55, .2, .02, .03, GUN, bev=.004); ironball(m, 0, .072, .12, .092, 2)
    # arm and claw over the ball
    m.cyl(-.13, .1, -.1, .034, .26, BRASS, n=9, axis="x", bev=.006); m.beam((-.12, .1, -.1), (-.12, .11, .12), .024, .036, HAZ_Y.but(dirt=0)); m.beam((.12, .1, -.1), (.12, .11, .12), .024, .036, HAZ_Y.but(dirt=0)); m.tube([(-.12, .11, .12), (-.11, .17, .12), (0, .195, .12), (.11, .17, .12), (.12, .11, .12)], .014, HAZ_Y.but(dirt=0), n=5)
    for i in range(6):
        m.torus(0, .06, -.08 - i * .026, .035, .0075, STEEL.but(dirt=0), n=9, k=3, axis="z")
    m.cyl(0, .06, -.25, .018, .23, GUNL, n=7, axis="z"); m.ball(0, .06, -.27, .034, REDC, sub=1); m.box(0, -.06, -.12, .09, .09, .14, GUN, bev=.014)
    # a little painted pin on each side
    for s in (-1, 1):
        m.lathe(s * .118, -.07, .36, [(.018, 0), (.028, .035), (.016, .075), (.02, .095), (0, .115)], WHITE.but(dirt=0), n=8); m.torus(s * .118, .003, .36, .0175, .004, REDC, n=8, k=3)
    m.prism([(-.03, -.15), (.03, -.16), (.04, -.05), (-.03, -.05)], .038, GRIP, axis="x", bev=.008)


@model(ground=False, bevmin=.0075, thin=125, ao_dist=.1)
def x_ball(m):
    ironball(m, 0, 0, 0, .3)


@odd
def tarpot(m):
    # a three-legged road mender's pot over its own coals, with a pouring lip and a ladle thrown like a catapult
    m.lathe(0, -.12, .12, [(.05, 0), (.105, .02), (.138, .075), (.142, .13), (.122, .185), (.13, .2), (.142, .205), (.14, .215), (.118, .213), (.112, .19), (0, .19)], POT, n=14); m.torus(0, -.028, .12, .143, .013, ORANGE.but(dirt=0), n=16, k=4); m.torus(0, .09, .12, .132, .01, BRASS, n=16, k=4)
    m.ball(0, .068, .12, .115, TAR, sub=2, s=(1, .3, 1), bump=.35, bs=2.4)
    for x, z, r in ((.04, .09, .024), (-.045, .15, .018), (.01, .17, .014)):
        m.ball(x, .092, z, r, TAR, sub=1)
    m.prism([(-.045, 0), (.045, 0), (.028, .15), (-.028, .15)], .016, POT, x=0, y=.052, z=.225, axis="y", bev=.004)
    for s in (-1, 1):
        m.beam((s * .045, .075, .225), (s * .028, .08, .375), .012, .035, POT)
    m.box(0, .066, .3, .045, .012, .15, TAR, bev=.004)
    for x, z, l in ((0, .378, .15), (-.018, .372, .08), (.02, .37, .06)):
        m.cyl(x, .07 - l, z, .012, l, TAR, n=5, r2=.007); m.ball(x, .07 - l, z, .014, TAR, sub=1, s=(1, 1.35, 1))
    for a, l in ((2.2, .1), (3.4, .07), (.9, .06), (4.4, .09)):  # runs down the side
        x, z = .143 * math.sin(a), .12 + .143 * math.cos(a); m.tube([(x * .9, .092, .12 + (z - .12) * .9), (x * 1.02, .06, z), (x * 1.03, .06 - l, z)], .011, TAR, n=5)
    # coal pan under it
    m.lathe(0, -.2, .12, [(.06, 0), (.1, .02), (.112, .05), (.1, .05), (0, .035)], GUN, n=12)
    for i in range(9):
        a = i * 2.4; d = .02 + .008 * i
        m.ball(d * math.cos(a), -.152, .12 + d * math.sin(a), .02 + .005 * (i % 3), EMBER if i % 3 else IRONB, sub=1, bump=.3)
    for i in range(3):
        a = i * 2.094 + .5
        m.beam((.11 * math.cos(a), -.06, .12 + .11 * math.sin(a)), (.1 * math.cos(a), -.17, .12 + .1 * math.sin(a)), .018, .018, GUN)
    # bail, ladle and the side grip
    m.tube([(-.145, .08, .12), (-.13, .2, .1), (0, .25, .08), (.13, .2, .1), (.145, .08, .12)], .009, GUNL, n=5); m.cyl(-.045, .25, .08, .017, .09, WOOD_L.but(dirt=0), n=7, axis="x")
    m.tube([(.06, .08, .1), (.1, .16, .0), (.12, .22, -.12)], .011, GUNL, n=5); m.ball(.05, .07, .12, .035, GUN, sub=1); m.cyl(-.0, -.02, -.12, .021, .14, WOOD_L.but(dirt=0), n=8, axis="z", bev=.005); m.torus(0, -.02, -.0, .028, .008, BRASS, n=8, k=3, axis="z")


@model(ground=False, bevmin=.0075, thin=125, ao_dist=.1)
def x_tar(m):
    m.ball(0, 0, 0, .15, TAR, sub=2, bump=.5, bs=1.6, s=(1, .9, 1.15)); m.ball(.05, .03, -.17, .07, TAR, sub=1, bump=.4); m.ball(-.04, .0, -.27, .035, TAR, sub=1)


TINB = [(TEAL.but(dirt=0, color="39a7a0"), HAZ_Y.but(dirt=0)), (HAZ_Y.but(dirt=0, color="f2b93a"), REDC), (REDC, CREAMC)]


def tinbird(m, body, belly, s=1.0, wings=True, far=False):
    with m.at(s=s):
        m.lathe(0, 0, -.09, [(.004, 0), (.02, .02), (.04, .06), (.047, .1), (.04, .14), (.026, .165), (.03, .18), (.034, .2), (.026, .222), (.008, .232), (0, .233)], body, n=6 if far else 9, axis="z"); m.ball(0, -.012, .015, .037, belly, sub=1, s=(.9, .85, 1.4))
        m.cyl(0, .004, .14, .0125, .035, ORANGE.but(dirt=0), n=5, axis="z", r2=.001)
        for k in () if far else (-1, 1):
            m.ball(k * .026, .012, .118, .0095, WHITE.but(dirt=0), sub=1); m.ball(k * .033, .013, .12, .005, BLK, sub=1)
        for k in (-1, 0, 1):
            m.box(k * .018, -.002, -.115, .022, .006, .075, belly if k else body, bev=.002, ry=k * .22)
        m.cyl(0, .036, .0, .005, .032, BRASS, n=5)  # the key
        for k in () if far else (-1, 1):
            m.torus(0, .078, k * .013, .0125, .0045, BRASS, n=7, k=3, axis="x")
        if wings:
            for k in (-1, 1):
                wing(m, body, belly, k)


def wing(m, a, b, k, fold=.5):
    with m.at(k * .034, .012, .02, rz=k * fold):
        m.prism([(0, .03), (k * .06, .035), (k * .115, .0), (k * .1, -.02), (k * .085, -.012), (k * .07, -.04), (k * .05, -.025), (k * .035, -.05), (0, -.035)][::(1 if k > 0 else -1)], .006, a, axis="y", bev=0); m.prism([(k * .01, .018), (k * .055, .022), (k * .075, .0), (k * .01, -.012)][::(1 if k > 0 else -1)], .008, b, y=-.0005, axis="y", bev=0)


@odd
def flock(m):
    grip(m, -.04); m.box(0, -.02, .05, .06, .04, .26, WALNUT, bev=.01); C = BRASS; zc, R, y0 = .11, .13, .02
    # birdcage with a domed top, a bird on each perch, the door sprung open at the front
    m.cyl(0, y0, zc, R + .012, .022, TEAL.but(dirt=0), n=16, bev=.005); m.torus(0, y0 + .025, zc, R, .008, C, n=16, k=4); m.torus(0, y0 + .15, zc, R, .007, C, n=16, k=4)
    n = 10
    for i in range(n):
        a = 2 * PI * i / n; c, s = math.cos(a), math.sin(a)
        if s > .85:
            continue
        m.tube([(R * c, y0 + .02, zc + R * s), (R * c, y0 + .15, zc + R * s), (R * .74 * c, y0 + .225, zc + R * .74 * s), (0, y0 + .268, zc)], .0056, C, n=3)
    m.ball(0, y0 + .275, zc, .02, C, sub=1); m.torus(0, y0 + .315, zc, .024, .006, C, n=9, k=3, axis="x")
    for (x, y, z, r), (a, b) in zip(((-.045, .075, .06, .35), (.05, .08, .13, -.3), (0, .15, .1, .1)), TINB):
        with m.at(x, y, z, ry=r):
            tinbird(m, a, b, .78, far=True)
    m.rod((-.12, y0 + .04, .06), (.12, y0 + .04, .06), .005, WOOD_L, 4)
    for k in range(4):  # little door, swung to the side
        m.rod((.05 + k * .014, y0 + .03, zc + R + .01 + k * .022), (.05 + k * .014, y0 + .145, zc + R + .01 + k * .022), .004, C, 3)
    for y in (.03, .145):
        m.rod((.05, y0 + y, zc + R + .01), (.092, y0 + y, zc + R + .076), .005, C, 3)
    m.cyl(0, y0 - .005, zc + R, .012, .12, C, n=6, axis="z"); m.ball(0, y0 - .005, zc + R + .125, .018, REDC, sub=1)
    with m.at(0, y0 + .01, zc + R + .085):
        tinbird(m, *TINB[1], .95)
    m.cyl(0, .0, -.16, .01, .08, C, n=6, axis="z")  # winding key at the back
    for k in (-1, 1):
        m.torus(k * .034, 0, -.18, .032, .009, C, n=9, k=4, axis="z")


@model(ground=False, bevmin=.0075, thin=125, ao_dist=.1)
def x_bird(m):
    tinbird(m, *TINB[1], 2.0, False)


@model(ground=False, bevmin=.0075, thin=125, ao_dist=.05)
def x_wing(m):
    with m.at(s=2.0):
        wing(m, TINB[0][0], TINB[2][1], 1, 0)


def spike(m, z, L, s=1.0, mat=None):
    I = mat or Mat("8f979b", .35, .6, wear=.8, edge="e8eef0", dirt=0, rust=.06)
    m.box(0, -.022 * s, z + L * .42, .044 * s, .044 * s, L * .84, I, bev=.006); m.prism([(z + L * .84, -.022 * s), (z + L, -.004 * s), (z + L, .004 * s), (z + L * .84, .022 * s)], .044 * s, I, axis="x", bev=.004); m.ball(0, .006 * s, z, .042 * s, I, sub=1, s=(1, .85, .6))


@odd
def spiker(m):
    Y = HAZ_Y.but(dirt=0)
    # two rails with a hammer block between them, a big spring, a clock key to wind it, the spike out in front
    for s in (-1, 1):
        m.beam((s * .07, .03, -.3), (s * .07, .03, .5), .034, .05, GUNL); m.box(s * .06, .0, .5, .05, .07, .07, Y, bev=.01)
    m.box(0, -.035, .49, .12, .13, .055, Y, bev=.014); m.box(0, -.02, -.3, .15, .1, .05, Y, bev=.012); m.cyl(0, .03, .54, .036, .05, GUN, n=9, axis="z", bev=.006)
    for k in range(3):
        m.box(-.04 + k * .04, -.036, .52, .016, .132, .008, BLK, bev=0, rz=.5)
    m.box(0, -.04, .04, .16, .15, .15, RED.but(dirt=0), bev=.022); m.box(0, -.022, .128, .06, .1, .02, STEEL.but(dirt=0), bev=.006); m.torus(0, .03, .19, .042, .01, EMBER, n=10, k=4, axis="z"); m.torus(0, .03, .46, .042, .009, EMBER, n=10, k=4, axis="z")
    for i in range(9):
        m.torus(0, .03, -.265 + i * .032, .046, .011, COPPER, n=9, k=3, axis="z")
    m.cyl(0, .03, -.28, .016, .4, STEEL.but(dirt=0), n=7, axis="z")
    with m.at(0, .03, 0):
        spike(m, .26, .62, 1.45, Mat("d4dce0", .22, .6, glow=.06, wear=.8, edge="ffffff", dirt=0))
    # the key
    m.cyl(0, .06, -.2, .018, .1, BRASS, n=7)
    for s in (-1, 1):
        m.torus(s * .07, .17, -.2, .06, .019, BRASS, n=11, k=4, axis="z")
    m.prism([(-.03, -.17), (.03, -.18), (.04, -.03), (-.03, -.03)], .04, GRIP, axis="x", bev=.008); m.box(0, -.13, .34, .036, .12, .04, GRIP, bev=.008)
    m.box(0, -.035, -.07, .06, .06, .16, GUN, bev=.01)


@odd
def x_spike(m):
    spike(m, -.3, .62, 1.6, Mat("c8d0d4", .25, .6, glow=.1, wear=.8, edge="ffffff", dirt=0))


@odd
def x_peg(m):
    m.cyl(0, 0, 0, .022, .5, STEEL.but(dirt=0), n=5, r2=.03); m.cyl(0, .5, 0, .06, .045, REDC, n=8); m.torus(0, .43, 0, .05, .018, COPPER, n=8, k=3)
    for i in range(3):
        a = i * 2.094
        m.rod((0, .18, 0), (.14 * math.cos(a), 0, .14 * math.sin(a)), .016, STEEL.but(dirt=0), 3)


@model(ao_dist=.3, bevmin=.0075, thin=125)
def x_ice(m):
    # the crust round a frozen body: splinters standing round its feet and up its sides
    r = m.rng; I = Mat("bfeeff", .12, 0, glow=.2, wear=0, dirt=0, vary=.1, ao=.4)
    for i in range(13):
        a = i * 2.4; d = .34 - .012 * i; h = (.55 + .5 * r.random()) if i % 3 else 1.15 + .3 * r.random(); w = .1 + .05 * r.random(); t = .32 - .1 * (h > 1); b = (d * math.cos(a), 0, d * math.sin(a)); u = (b[0] + math.cos(a) * h * t * (.5 if h < 1 else -.1), h, b[2] + math.sin(a) * h * t * (.5 if h < 1 else -.1)); k = tuple(b[j] + (u[j] - b[j]) * .66 for j in range(3))
        m.rod(b, k, w * .8, I, 5, r2=w); m.rod(k, u, w, I, 5, r2=.004)
