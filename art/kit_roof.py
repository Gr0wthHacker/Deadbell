import math
from kit import model
from kit_mats import *
from meshlib import PI, Mat

R = dict(ao_dist=.4)


@model(**R)
def ac(m):
    for x in (-.42, .42):
        m.box(x, 0, 0, .1, .1, .9, STEEL_D, bev=.01)
    m.box(0, .1, 0, 1.06, .62, .9, STEEL.but(color="b0b4b0", rust=.14), bev=.03, cut=.45)
    m.cyl(0, .72, 0, .36, .05, STEEL_D, n=14, bev=.01); m.cyl(0, .755, 0, .31, .02, HAZ_K, n=14)
    for k in range(4):
        with m.at(0, .785, 0, ry=k * PI / 2):
            m.box(.15, 0, 0, .28, .015, .11, STEEL, bev=0, rx=.35)
    m.cyl(0, .78, 0, .06, .04, STEEL_D, n=8)
    for a in range(3):
        m.rod((.35 * math.cos(a * 1.047), .81, .35 * math.sin(a * 1.047)), (-.35 * math.cos(a * 1.047), .81, -.35 * math.sin(a * 1.047)), .008, STEEL, 3)
    for k in range(6):
        m.box(0, .2 + k * .075, .455, .84, .03, .02, STEEL_D, bev=0, rx=.4); m.box(.535, .2 + k * .075, 0, .02, .03, .7, STEEL_D, bev=0)
    m.tube([(-.5, .3, .2), (-.66, .3, .2), (-.66, .05, .2), (-.66, .05, -.4)], .035, BRONZE_D, n=6)


@model(**R)
def chimney(m):
    r = [BRICK, BRICK.but(color="93533f"), BRICK.but(color="b26d55")]
    for k in range(7):
        m.box(0, k * .15, 0, .58, .14, .58, r[k % 3], bev=.012, cut=.3); m.box(0, k * .15 + .13, 0, .55, .03, .55, STONE_D, bev=0)
    m.box(0, 1.05, 0, .7, .09, .7, STONE, bev=.02)
    for x in (-.15, .15):
        m.lathe(x, 1.13, 0, [(.11, 0), (.09, .05), (.09, .2), (.115, .22), (.115, .27), (.08, .27), (.07, .1), (0, .1)], ORANGE.but(color="b5653c", metal=0), n=9)


@model(**R)
def skylight(m):
    m.box(0, 0, 0, 1.4, .2, 1.2, STEEL_D, bev=.02)
    a = math.atan2(.32, .56)
    G = LIT.but(color="e8a552", glow=.5)
    for s in (-1, 1):
        vs = [(-.64, .2, s * .54), (.64, .2, s * .54), (.64, .52, 0), (-.64, .52, 0)]
        m.faces(vs, [(0, 1, 2, 3)] if s > 0 else [(3, 2, 1, 0)], G)
        for x in (-.64, -.21, .21, .64):
            m.beam((x, .2, s * .55), (x, .53, 0), .045, .035, STEEL, bev=0)
        m.faces([(s * .64, .2, .54), (s * .64, .2, -.54), (s * .64, .52, 0)], [(0, 1, 2)] if s > 0 else [(2, 1, 0)], G)
    m.box(0, .51, 0, 1.36, .05, .07, STEEL, bev=.01)


@model(**R)
def roofvent(m):
    m.box(0, 0, 0, .5, .08, .5, STEEL_D, bev=.015); m.cyl(0, .08, 0, .17, .34, STEEL, n=10); m.cyl(0, .4, 0, .19, .05, STEEL_D, n=10)
    for i in range(12):  # turbine blades
        a = i * PI / 6
        m.faces([(.2 * math.cos(a), .44, .2 * math.sin(a)), (.27 * math.cos(a + .3), .58, .27 * math.sin(a + .3)), (.2 * math.cos(a + .5), .72, .2 * math.sin(a + .5)), (.14 * math.cos(a + .4), .58, .14 * math.sin(a + .4))], [(0, 1, 2, 3)], STEEL.but(color="c0c5c4"), double=True)
    m.lathe(0, .7, 0, [(.21, 0), (.17, .05), (0, .1)], STEEL, n=10); m.cyl(0, .44, 0, .13, .27, HAZ_K, n=8)


@model(**R)
def tank(m):
    for i in range(4):
        a = i * PI / 2 + PI / 4
        m.beam((.72 * math.cos(a), 0, .72 * math.sin(a)), (.6 * math.cos(a), .72, .6 * math.sin(a)), .09, .09, STEEL_D)
        b = a + PI / 2
        m.beam((.7 * math.cos(a), .12, .7 * math.sin(a)), (.62 * math.cos(b), .62, .62 * math.sin(b)), .035, .035, STEEL, bev=0)
    m.cyl(0, .7, 0, .78, .07, WOOD_D, n=14, bev=.012)
    n = 18
    for i in range(n):
        a = 2 * PI * i / n
        m.box(.68 * math.sin(a), .77, .68 * math.cos(a), .235, 1.05, .05, WOOD if i % 3 else WOOD_D, ry=a, bev=0)
    for y in (.88, 1.25, 1.62):
        m.cyl(0, y, 0, .715, .04, IRON, n=18, cap=False)
    m.lathe(0, 1.8, 0, [(.8, 0), (.4, .26), (.06, .44), (0, .5)], TEAL.but(rust=.25), n=14); m.ball(0, 2.3, 0, .05, BRONZE, sub=1)
    for k in range(6):
        m.box(.745, .8 + k * .17, 0, .03, .02, .24, STEEL, bev=0)
    for z in (-.12, .12):
        m.rod((.76, .1, z), (.76, 1.9, z), .014, STEEL, 4)
    m.tube([(0, .7, 0), (0, .3, 0), (.2, .1, .3), (.2, .03, .7)], .045, STEEL_D, n=6)


@model(**R)
def antenna(m):
    m.box(0, 0, 0, .4, .06, .4, CONC_D, bev=.015); m.cyl(0, .05, 0, .025, 2.3, STEEL, n=6)
    for i in range(3):
        a = i * 2.094
        m.rod((0, 1.4, 0), (.5 * math.cos(a), 0, .5 * math.sin(a)), .007, STEEL, 3)
    m.rod((-.5, 2.05, 0), (.5, 2.05, 0), .014, STEEL, 5)
    for i in range(7):
        w = .16 + .035 * i
        m.rod((-.45 + i * .15, 2.05, -w), (-.45 + i * .15, 2.05, w), .009, STEEL, 4)
    m.rod((0, 1.7, -.3), (0, 1.7, .3), .01, STEEL, 4); m.ball(0, 2.37, 0, .045, LIT_R, sub=1); m.box(.06, .5, 0, .12, .2, .1, STEEL_D, bev=.012)


@model(**R)
def dish(m):
    for i in range(3):
        a = i * 2.094
        m.rod((.32 * math.cos(a), 0, .32 * math.sin(a)), (0, .5, 0), .022, STEEL_D, 5)
    m.cyl(0, .4, 0, .035, .22, STEEL, n=7)
    with m.at(0, .68, 0, rx=.95, ry=.0):
        m.lathe(0, 0, 0, [(0, -.03), (.2, .0), (.38, .08), (.48, .16), (.5, .15), (.39, .05), (.2, -.03), (0, -.06)][::-1], WHITE.but(rust=.12), n=16, soft=60)
        for i in range(3):
            a = i * 2.094
            m.rod((.42 * math.cos(a), .12, .42 * math.sin(a)), (0, .42, 0), .01, STEEL, 4)
        m.cyl(0, .38, 0, .035, .1, RED, n=7)
