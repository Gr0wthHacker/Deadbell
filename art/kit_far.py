"""What stands behind home: the boundary wall, telegraph poles and the signal gantry. Trees are grown in src/render/stage_far.ts."""
from kit import model
from kit_mats import BRONZE, CONC_D, IRON, LIT_G, LIT_R, STEEL_D, STONE_D, WOOD_D, WOOD_G
from meshlib import Mat

BRICK = Mat("8a5a48", .93, vary=.24, scale=2.6, wear=.45, dirt=.5, streak=.4)
COPE = STONE_D.but(color="8d877c", streak=.5)


@model(ao_dist=.7, bevmin=.03)
def far_wall(m):
    """Four meters of boundary: a pier, brick courses, coping and iron railings. Its other pier is the next piece's."""
    m.box(-2, 0, 0, .5, 2.35, .46, BRICK, bev=.03, cut=.9)
    m.box(-2, 0, 0, .6, .3, .56, COPE, bev=.03)
    m.box(-2, 2.3, 0, .62, .12, .58, COPE, bev=.03)
    m.box(-2, 2.42, 0, .5, .16, .46, COPE, bev=0, taper=(.3, .3))
    m.box(0, 0, 0, 3.55, .22, .36, COPE, bev=.03, cut=1.6)
    m.box(0, .2, 0, 3.55, 1.02, .26, BRICK, bev=0, cut=.62)
    m.box(0, 1.2, 0, 3.6, .1, .38, COPE, bev=.03, cut=1.2)
    for x, y, w in ((-1.3, .62, .5), (.2, .42, .46), (.9, .86, .4), (-.5, .98, .36), (1.4, .5, .3)):  # bricks that stand proud or were replaced
        m.box(x, y, .13, w, .09, .03, BRICK.but(color="a4705a" if w > .42 else "6d4a40"), bev=0)
    for y in (1.42, 2.0):
        m.box(0, y, 0, 3.55, .04, .035, IRON, bev=0)
    for i in range(16):
        x = -1.6 + i * .213
        if i == 11:
            continue
        m.box(x, 1.3, 0, .026, .92 if i % 2 else .86, .026, IRON, bev=0, rz=.16 if i == 10 else 0)
        m.box(x + (-.14 if i == 10 else 0), 2.2 if i % 2 else 2.14, 0, .055, .13, .05, IRON, bev=0, taper=(.05, .05))


@model(ao_dist=.7, bevmin=.02)
def far_pole(m):
    """Telegraph pole, arms along Z, wires run along X at (y 6.62, 7.06) and z -.62, .62, .3."""
    m.tube([(0, 0, 0), (.02, 3.4, .01), (.06, 7.5, .03)], .13, WOOD_G, n=7, r2=.085)
    m.box(.06, 7.46, .03, .2, .05, .2, IRON, bev=0)
    for y in (6.5, 6.94):
        m.box(.13, y, 0, .09, .1, 1.5, WOOD_G, bev=.02)
        for z in (-.62, -.3, .3, .62):
            m.lathe(.13, y + .1, z, [(.035, 0), (.06, .03), (.045, .07), (.055, .1), (0, .14)], Mat("8fb0a6", .3, .1, vary=.05, wear=.1), n=6)
        m.beam((.1, y - .42, .02), (.12, y + .02, .42), .03, .03, IRON); m.beam((.1, y - .42, -.02), (.12, y + .02, -.42), .03, .03, IRON)
    for k in range(7):
        m.rod((-.17 if k % 2 else .1, 1.6 + k * .5, .0), (-.02 if k % 2 else .28, 1.6 + k * .5, 0), .014, IRON, 3)
    m.box(-.02, 2.1, .13, .2, .28, .02, Mat("d8cfae", .7, vary=.05), bev=0)


@model(ao_dist=.8, bevmin=.02)
def far_gantry(m):
    """Signal gantry across both tracks: legs at z = +-3.3, bridge at 5.2, lamps toward +X and -X."""
    P = STEEL_D.but(color="59676a", rust=.35, dirt=.4)
    for z in (-3.3, 3.3):
        m.box(0, 0, z, .7, .3, .7, CONC_D, bev=.04)
        for x in (-.18, .18):
            m.box(x, .28, z, .07, 5.6, .09, P, bev=0)
        for k in range(6):
            y = .4 + k * .88
            m.beam((-.18, y, z), (.18, y + .88, z), .035, .03, P); m.beam((.18, y, z), (-.18, y + .88, z), .035, .03, P)
    for y in (5.1, 5.75):
        for x in (-.2, .2):
            m.box(x, y, 0, .07, .08, 6.9, P, bev=0)
    for k in range(8):
        z = -3.3 + k * .825
        for x in (-.2, .2):
            m.beam((x, 5.14, z), (x, 5.79, z + (.825 if k % 2 else -.825) * (1 if 0 < k < 8 else 0)), .03, .035, P)
    m.box(0, 5.82, 0, .56, .04, 6.6, WOOD_G, bev=0, cut=2)
    for z in range(8):
        m.box(.3, 5.84, -3.3 + z * .943, .03, .8, .03, P, bev=0)
    m.box(.3, 6.62, 0, .035, .035, 6.64, P, bev=0); m.box(.3, 6.25, 0, .025, .025, 6.64, P, bev=0)
    for z, lit in ((-1.75, LIT_R), (1.45, LIT_G)):  # one signal over each track
        for s in (1, -1):
            m.box(s * .34, 4.35, z, .12, 1.25, .5, Mat("34393b", .7, .1, vary=.05), bev=.04)
            for k, c in enumerate((LIT_R, LIT_G)):
                y = 5.2 - k * .52
                on = c is lit
                m.cyl(s * .4 if s > 0 else -.43, y, z, .13, .03, c if on else c.but(glow=0, color="3a2522" if k == 0 else "20332a"), n=10, axis="x")
                m.box(s * .5, y + .12, z, .24, .025, .3, IRON, bev=0)
        m.box(0, 4.6, z, .5, .06, .06, P, bev=0)
    for k in range(13):  # ladder
        m.rod((-.24, .5 + k * .4, 3.62), (.24, .5 + k * .4, 3.62), .014, IRON, 3)
    for x in (-.24, .24):
        m.box(x, .3, 3.62, .04, 6.3, .04, IRON, bev=0)
    m.lathe(0, 5.86, -2.9, [(.1, 0), (.12, .06), (.09, .2), (.03, .26), (0, .3)], BRONZE, n=8)
