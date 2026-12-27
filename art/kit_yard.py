import math
from kit import model
from kit_mats import *
from meshlib import PI, Mat


def clump(m, x, y, z, r, mat, sub=2, bump=.55, s=(1, .85, 1), bs=2.4):
    m.ball(x, y, z, r, mat, sub=sub, bump=bump, s=s, bs=bs, soft=40)


@model(bevmin=.011)
def fence(m):
    for x in (-.5, .5):
        m.box(x, 0, -.02, .07, 1.12, .07, WHITE.but(streak=.4), bev=.012)
    for y in (.28, .8):
        m.box(0, y, -.01, 1.0, .09, .035, WHITE.but(streak=.4), bev=0)
    for i in range(6):
        x = -.39 + i * .155
        h = .98 + .03 * ((i * 5) % 3 - 1)
        with m.at(x, .04, .03, rz=[0, .02, -.015, 0, .05, 0][i]):
            m.prism([(-.055, 0), (.055, 0), (.055, h), (0, h + .08), (-.055, h)], .028, WHITE.but(streak=.45, dirt=.8), bev=.008, cut=.8)


@model(seed=2)
def hedge(m):
    m.box(0, 0, 0, .8, .9, .78, LEAF_D.but(color="38562e"), bev=.1)
    r = m.rng
    for i in range(20):
        a = i * 2.4
        x, z = .4 * math.cos(a), .38 * math.sin(a)
        clump(m, x, .16 + .7 * ((i * 7) % 9) / 9, z, .19, [LEAF, LEAF_D, LEAF][i % 3], sub=1, bump=.8, bs=3)
    for i in range(9):
        clump(m, -.3 + .3 * (i % 3), .93, -.28 + .28 * (i // 3), .22, LEAF_Y if i % 4 == 0 else LEAF, sub=1, bump=.8, bs=3)


@model()
def mailbox(m):
    m.box(0, 0, 0, .09, .85, .09, WOOD, bev=.012, cut=.4)
    p = [(-.13, 0), (.13, 0), (.13, .14)] + [(.13 * math.cos(a * PI / 6), .14 + .13 * math.sin(a * PI / 6)) for a in range(1, 6)] + [(-.13, .14)]
    m.prism(p, .46, BLUE, y=.85, bev=.012)
    m.prism([(a * .96, b * .96) for a, b in p], .02, STEEL, y=.855, z=.235, bev=.005)
    m.box(.145, .98, .08, .015, .2, .03, RED, bev=.004); m.box(.148, 1.14, .05, .015, .07, .1, RED, bev=.004)
    m.box(0, .9, .26, .18, .1, .02, PAPER, bev=.003, rx=.4)


@model(ao_dist=.5)
def swing(m):
    F = RED.but(rust=.25)
    for x in (-1.4, 1.4):
        for z in (-.62, .62):
            m.rod((x, 0, z), (x * .96, 2.15, 0), .04, F, 7)
        m.rod((x, .9, -.37), (x, .9, .37), .025, F, 5)
    m.rod((-1.45, 2.15, 0), (1.45, 2.15, 0), .045, F, 7)
    for x, sw in ((-.6, .18), (.55, -.1)):
        for d in (-.2, .2):
            m.rod((x + d, 2.12, 0), (x + d, .5, sw), .012, STEEL, 4)
        m.box(x, .46, sw, .5, .04, .22, WOOD, bev=.012, rx=-sw)


@model()
def grill(m):
    for x in (-.28, .28):
        for z in (-.2, .2):
            m.beam((x * 1.15, 0, z * 1.15), (x, .72, z), .035, .035, IRON)
    m.box(0, .3, 0, .62, .03, .44, STEEL, bev=.008)
    m.lathe(0, .68, 0, [(.12, 0), (.27, .09), (.33, .22), (.33, .25), (0, .25)], IRON, n=12)
    m.cyl(0, .93, 0, .3, .012, STEEL, n=12)
    for i in range(3):
        m.ball(-.1 + .12 * i, .95, .05 - .1 * (i % 2), .06, [Mat("8c4a34", .7), Mat("6d3a2a", .7), Mat("a8623f", .7)][i], sub=1, s=(1.2, .5, 1))
    with m.at(0, .95, -.31, rx=-1.35):  # lid hinged open at the back
        m.lathe(0, 0, .32, [(.33, 0), (.31, .1), (.2, .2), (0, .24)], RED, n=12, soft=60)
        m.lathe(0, 0, .32, [(0, .2), (.18, .17), (.29, .08), (.31, 0)], IRON, n=12, soft=60)
        m.torus(0, 0, .32, .325, .015, STEEL, n=12, k=4)
        m.box(0, .23, .32, .16, .05, .03, WOOD, bev=.01)
    m.box(-.46, .72, 0, .3, .03, .4, WOOD, bev=.008); m.lathe(-.46, .75, .05, [(.035, 0), (.035, .12), (.015, .16), (0, .18)], RED, n=7)


@model(seed=3)
def woodpile(m):
    for x in (-.5, .5):
        m.box(x, 0, 0, .06, .85, .5, WOOD_D, bev=.012)
    k = 0
    for row in range(5):
        for i in range(6 - row % 2):
            k += 1
            x, y = -.39 + .155 * i + .078 * (row % 2), .085 + row * .14
            r = .076 + .008 * ((k * 5) % 3 - 1)
            z = .02 * ((k * 7) % 5 - 2)
            m.cyl(x, y, z - .34, r, .68, BARK, n=6, axis="z", cap=False, rot=k)
            for zz, s in ((z + .335, 1), (z - .345, 1)):
                m.cyl(x, y, zz, r * .98, .012, WOOD_L if k % 3 else WOOD, n=6, axis="z", rot=k)
    m.prism([(-.42, .86), (.42, .78), (.42, .82), (-.42, .9)], 1.14, TEAL.but(rough=.8, metal=.1), axis="x", bev=.008)


@model()
def kennel(m):
    m.box(0, 0, 0, .86, .06, .98, WOOD_D, bev=.01)
    for x in (-.4, .4):
        for k in range(4):
            m.box(x, .06 + k * .135, 0, .03, .125, .92, WOOD, bev=.008)
    m.prism([(-.4, .06), (-.19, .06), (-.19, .36), (-.12, .47), (0, .52), (0, .9), (-.4, .6)], .03, WOOD, z=.45, bev=.006)
    m.prism([(.4, .06), (.4, .6), (0, .9), (0, .52), (.12, .47), (.19, .36), (.19, .06)], .03, WOOD, z=.45, bev=.006)
    m.prism([(-.4, .06), (.4, .06), (.4, .6), (0, .9), (-.4, .6)], .03, WOOD, z=-.45, bev=.006)
    m.box(0, .07, .05, .7, .1, .7, CLOTH, bev=.04)
    a = math.atan2(.3, .4)
    for s in (-1, 1):
        for k in range(3):
            with m.at(s * (.44 - k * .155), .575 + k * .12, 0, rz=-s * a):
                m.box(0, 0, 0, .2, .035, 1.1, RED.but(rough=.85, metal=0), bev=.01)
    m.box(0, .92, 0, .09, .04, 1.12, WOOD_D, bev=.01)
    m.lathe(.52, 0, .5, [(.1, 0), (.13, .02), (.11, .08), (.08, .08), (.07, .03), (0, .03)], BLUE, n=9)
    m.torus(-.05, .02, .62, .09, .012, STEEL, n=10, k=4)


@model(seed=5, ao_dist=1.0)
def tree_oak(m):
    m.lathe(0, 0, 0, [(.46, 0), (.3, .18), (.23, .5), (.2, 1.2), (.21, 1.9), (.14, 2.6)], BARK, n=8)
    for i in range(5):
        a = i * 1.256 + .4
        m.tube([(.05 * math.cos(a), 1.7 + .12 * i, .05 * math.sin(a)), (.6 * math.cos(a), 2.4 + .1 * i, .6 * math.sin(a)), (1.25 * math.cos(a), 2.9 + .16 * i, 1.25 * math.sin(a))], .1, BARK, n=5, r2=.04)
        m.tube([(.3 * math.cos(a + .5), .0, .3 * math.sin(a + .5)), (.55 * math.cos(a + .5), -.02, .55 * math.sin(a + .5))], .09, BARK, n=5, r2=.02)
    A = LEAF.but(grad=(.55, 1.25)); B = LEAF_D.but(grad=(.6, 1.35)); C = LEAF_Y.but(grad=(.55, 1.12))
    spots = [(0, 4.3, 0, 1.35, A), (1.2, 3.6, .3, 1.05, B), (-1.15, 3.7, .4, 1.1, A), (.2, 3.5, 1.25, 1.05, A), (.1, 3.6, -1.25, 1.1, B), (.75, 4.5, -.6, .85, C), (-.7, 4.6, -.5, .9, A), (.65, 4.4, .75, .85, A), (-.6, 4.35, .8, .8, C), (1.5, 3.2, -.7, .7, A), (-1.55, 3.2, -.55, .7, B)]
    for x, y, z, r, c in spots:
        clump(m, x, y, z, r, c, sub=2, bump=.75, bs=2.6, s=(1, .8, 1))
    for i in range(22):  # loose leaf tufts break the outline
        a, e = i * 2.4, .1 + .9 * ((i * 5) % 11) / 11
        r = 2.05 * math.cos(e * 1.2)
        clump(m, r * math.cos(a), 3.4 + 1.75 * math.sin(e * 1.4), r * math.sin(a), .33, C if i % 4 == 0 else A, sub=1, bump=.9, bs=3)
