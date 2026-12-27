import math
from kit import model
from kit_mats import *
from meshlib import PI, Mat


def wheelset(m, x, r=.42, g=.72):
    for z in (-g, g):
        s = 1 if z > 0 else -1
        m.cyl(x, r, z - (.06 if s > 0 else .06), r, .12, STEEL_D, n=10, axis="z")
        m.cyl(x, r, z + (.06 if s > 0 else -.1), .12, .04, STEEL, n=8, axis="z")
    m.rod((x, r, -g), (x, r, g), .06, IRON, 6)


def bogie(m, x, full=True):
    for d in (-.75, .75):
        wheelset(m, x + d)
    if not full:  # skirts hide the rest
        for z in (-.86, .86):
            m.box(x, .34, z, 2.1, .3, .12, IRON, bev=0)
        return
    for z in (-.86, .86):
        m.box(x, .34, z, 2.1, .2, .12, IRON, bev=.03); m.box(x, .5, z, .5, .24, .16, IRON, bev=.03)
        for d in (-.75, .75):
            m.box(x + d, .3, z + .03 * (1 if z > 0 else -1), .28, .26, .16, STEEL_D, bev=.03)
        for k in (-.14, 0, .14):
            m.cyl(x + k, .38, z + .07 * (1 if z > 0 else -1), .05, .2, RUSTY, n=6)


def frame(m, L):
    m.box(0, .82, 0, L, .22, 2.3, IRON, bev=.03, cut=2.2)
    for s in (-1, 1):
        for z in (-.75, .75):
            m.cyl(s * L / 2 - (.02 if s > 0 else .28), .9, z, .06, .3, STEEL, n=7, axis="x"); m.cyl(s * (L / 2 + .27) - .02, .9, z, .2, .05, STEEL_D, n=10, axis="x", bev=.01)
        m.box(s * (L / 2 + .1), .8, 0, .3, .16, .14, STEEL_D, bev=.02)
        m.tube([(s * (L / 2), .8, .3), (s * (L / 2 + .16), .56, .3), (s * (L / 2 + .24), .66, .3)], .03, RUBBER, n=5)


@model(ao_dist=1.0, bevmin=.021)
def wagon(m):
    L = 11.3
    for x in (-3.9, 3.9):
        bogie(m, x)
    frame(m, L)
    B = Mat("9a5b43", .85, .05, vary=.14, scale=1.6, wear=.6, streak=.4, rust=.12)
    n = 16
    for z in (-1, 1):
        for i in range(n):
            x = -L / 2 + (i + .5) * L / n
            if abs(x) < 1.2:
                continue
            m.box(x, 1.02, z * 1.2, L / n - .02, 1.95, .07, B if (i * 7) % 3 else B.but(color="8b503b"), bev=0)
        for x in (-5.6, -3.4, -1.32, 1.32, 3.4, 5.6):
            m.box(x, 1.0, z * 1.27, .12, 2.0, .07, RUSTY.but(color="7d5b48"), bev=.015)
        for a, b in ((-5.5, -3.45), (3.45, 5.5)):
            m.beam((a, 1.08, z * 1.26), (b, 2.9, z * 1.26), .09, .05, RUSTY.but(color="7d5b48"))
        m.box(0, 2.98, z * 1.24, L, .14, .14, RUSTY, bev=.02, cut=2)
        # sliding door, half open on one side
        dx = .55 if z > 0 else 0
        m.box(dx, 1.05, z * 1.31, 2.3, 1.9, .07, TEAL.but(rust=.22, streak=.4), bev=.02, cut=.8)
        for k in (-.7, 0, .7):
            m.box(dx + k, 1.1, z * 1.36, .09, 1.8, .04, TEAL.but(rust=.22), bev=.01)
        m.beam((dx - 1.05, 1.15, z * 1.355), (dx + 1.05, 2.85, z * 1.355), .08, .035, TEAL)
        m.rod((-2.6, 2.96, z * 1.36), (2.9, 2.96, z * 1.36), .035, STEEL, 5)
        m.box(-4.5, 2.2, z * 1.245, 1.0, .1, .012, CREAM, bev=0); m.box(-4.7, 2.0, z * 1.245, .6, .1, .012, CREAM, bev=0)
        for k in range(5):
            m.box(5.45, 1.1 + k * .38, z * 1.36, .42, .035, .05, STEEL, bev=0)
    m.box(-.8, 1.05, 1.16, .8, 1.9, .04, HAZ_K, bev=0)
    for x in (-L / 2 + .04, L / 2 - .04):
        m.box(x, 1.02, 0, .07, 1.95, 2.36, B, bev=.02, cut=.6); m.box(x * 1.008, 1.8, 0, .06, .12, 2.36, RUSTY, bev=.01)
    # curved roof
    prof = [(1.32, 3.08), (1.0, 3.27), (.5, 3.38), (0, 3.42), (-.5, 3.38), (-1.0, 3.27), (-1.32, 3.08)]
    m.prism(prof + [(-1.25, 3.0), (1.25, 3.0)], L + .1, STEEL.but(color="83827c", rust=.35, metal=.25, rough=.75), axis="x", bev=.015, cut=1.4)
    for i in range(9):
        x = -L / 2 + .3 + i * (L - .6) / 8
        m.tube([(x, y + .02, z) for z, y in prof], .03, STEEL_D.but(rust=.3), n=4)
    m.box(0, 3.42, 0, L - .6, .05, .42, WOOD_G, bev=.01, cut=1.4)
    for x in (-3, 3):
        m.lathe(x, 3.36, .7, [(.12, 0), (.12, .14), (.2, .18), (.18, .24), (0, .27)], RUSTY, n=9)


@model(ao_dist=1.0, bevmin=.021)
def flatwagon(m):
    L = 11.3
    for x in (-3.9, 3.9):
        bogie(m, x)
    frame(m, L)
    n = 20
    for i in range(n):
        m.box(-L / 2 + (i + .5) * L / n, 1.03, 0, L / n - .03, .06, 2.45, WOOD_G if (i * 5) % 4 else WOOD_D, bev=0, cut=1.3)
    for x in (-5.2, -2.6, 0, 2.6, 5.2):
        for z in (-1.24, 1.24):
            m.box(x, .9, z, .1, .62, .07, RUSTY, bev=.012)
    # lashed pipes and a crate
    for i, (z, y) in enumerate(((-.7, 1.37), (0, 1.37), (.7, 1.37), (-.35, 1.93), (.35, 1.93))):
        m.cyl(-5.0, y, z, .33, 6.0, CONC if i % 2 else CONC_D, n=9, axis="x"); m.cyl(.995, y, z, .24, .02, HAZ_K.but(color="2f3032"), n=9, axis="x"); m.cyl(-5.015, y, z, .24, .02, HAZ_K.but(color="2f3032"), n=9, axis="x")
    for x in (-4, -1):
        m.tube([(x, 1.08, -1.2), (x, 1.5, -1.06), (x, 2.2, -.55), (x, 2.28, .5), (x, 1.5, 1.06), (x, 1.08, 1.2)], .03, HAZ_Y, n=4)
    m.box(3.4, 1.09, 0, 1.7, 1.1, 1.6, CANVAS, bev=.12, cut=.5, taper=(.86, .84))
    for d in (-.45, .45):
        m.tube([(3.4 + d, 1.1, -.86), (3.4 + d, 2.1, -.72), (3.4 + d, 2.22, 0), (3.4 + d, 2.1, .72), (3.4 + d, 1.1, .86)], .025, CLOTH, n=4)


@model(seed=7, ao_dist=.35, bevmin=.03)
def rail(m):
    r = m.rng
    G = Mat("8b857b", .97, vary=.18, scale=5, wear=0, dirt=0)
    prof = [(-1.2, 0), (1.2, 0), (.95, .1), (0, .13), (-.95, .1)]
    m.prism(prof, 4.0, G, axis="x", bev=0, cut=.8)
    for i in range(14):
        m.ball(-1.9 + 3.8 * r.random(), .07 + .03 * r.random(), (1.12 if i % 2 else -1.12) if i < 10 else (-.9 + 1.8 * r.random()), .06 + .04 * r.random(), G if i % 3 else G.but(color="a39c8f"), sub=1, bump=.6)
    for i in range(6):
        m.box(-1.67 + i * .667, .06, 0, .24, .12, 2.05, WOOD_D if i % 4 else WOOD_G, bev=0, ry=.02 * math.sin(i * 9))
    for z in (-.72, .72):
        m.box(0, .19, z, 4.0, .03, .13, RUSTY, bev=0); m.box(0, .2, z, 4.0, .1, .035, RUSTY, bev=0)
        m.box(0, .28, z, 4.0, .045, .075, Mat("c3c8ca", .25, .6, vary=.05, wear=.3, dirt=0), bev=0)


@model(ao_dist=.5)
def signal(m):
    m.box(0, 0, 0, .5, .16, .5, CONC_D, bev=.02); m.cyl(0, .14, 0, .055, 3.2, STEEL, n=7)
    for k in range(9):
        m.box(0, .5 + k * .28, -.13, .26, .025, .03, STEEL_D, bev=0)
    m.rod((-.12, .4, -.13), (-.12, 2.9, -.13), .014, STEEL_D, 4); m.rod((.12, .4, -.13), (.12, 2.9, -.13), .014, STEEL_D, 4)
    m.box(0, 2.55, .1, .36, .95, .16, HAZ_K, bev=.04); m.box(0, 2.48, .06, .52, 1.08, .03, HAZ_K, bev=.02); m.box(0, 2.47, .04, .56, 1.12, .02, WHITE, bev=.008)
    for y, c in ((3.25, LIT_R), (3.0, Mat("8a6a2a", .4)), (2.75, Mat("2f6a48", .4))):
        m.cyl(0, y, .17, .085, .025, c, n=10, axis="z")
        m.tube([(-.11, y - .02, .2), (-.09, y + .09, .24), (0, y + .13, .25), (.09, y + .09, .24), (.11, y - .02, .2)], .022, HAZ_K, n=4)
    m.box(.2, .16, .12, .28, .6, .24, STEEL_D, bev=.02)


@model()
def buffer(m):
    for z in (-.72, .72):
        m.beam((-.45, 0, z), (.2, 1.0, z), .14, .1, RUSTY); m.beam((.3, 0, z), (.3, 1.05, z), .14, .12, RUSTY)
        m.cyl(.36, .92, z, .07, .16, STEEL, n=7, axis="x"); m.cyl(.5, .92, z, .19, .05, STEEL_D, n=10, axis="x", bev=.01)
    m.box(.3, .74, 0, .2, .34, 2.3, RED, bev=.03, cut=.4)
    for k in range(5):
        with m.at(.405, .91, -.92 + k * .46, rx=.6):
            m.box(0, -.18, 0, .012, .36, .16, WHITE, bev=0)
    m.box(.28, 1.1, 0, .1, .18, .18, HAZ_K, bev=.02); m.cyl(.33, 1.19, 0, .07, .02, LIT_R, n=8, axis="x")
    m.ball(-.1, .08, 0, .4, SOIL.but(color="7c6a55"), sub=2, s=(1.1, .5, 2.2), bump=.3, flat=-.08)


@model(seed=2)
def sleepers(m):
    k = 0
    for row in range(3):
        for i in range(4 - row):
            k += 1
            if row == 0 or row == 2:
                m.box(.04 * (k % 3), row * .23, -.38 + .27 * i + .13 * row, 2.2, .2, .23, WOOD_D if k % 3 else WOOD_G, bev=.02, cut=.6, ry=.02 * ((k * 5) % 3 - 1))
            else:
                m.box(.03 * (k % 2), row * .23, -.38 + .27 * i + .13, 2.2, .2, .23, WOOD if k % 2 else WOOD_D, bev=.02, cut=.6, ry=.03 * ((k * 5) % 3 - 1))
    m.rod((-1.15, .03, .55), (1.0, .03, .62), .04, RUSTY, 5)


def tram_body(m, plow=False):
    L, W = 11.4, 2.36
    G = Mat("2f7a72", .5, .1, vary=.06, wear=.5, streak=.15, rust=.05, edge="8fc4b4")
    C = CREAM.but(streak=.25)
    for x in (-3.3, 3.3):
        bogie(m, x, False)
    m.box(0, .62, 0, L - .5, .3, W - .3, IRON, bev=.04, cut=2.5)
    # outline of the body seen from above: rounded noses
    def ring(o, inset=0.0):
        w, l = W / 2 - inset, L / 2 - inset
        return [(-l, -.55), (-l + .28, -w + .12), (-l + .9, -w), (l - .9, -w), (l - .28, -w + .12), (l, -.55), (l, .55), (l - .28, w - .12), (l - .9, w), (-l + .9, w), (-l + .28, w - .12), (-l, .55)][::-1]
    m.prism(ring(0), .82, G, axis="y", y=.72, bev=.03, cut=1.2)
    m.prism(ring(0, -.02), .09, BRONZE, axis="y", y=1.48, bev=.02, cut=2)
    m.prism(ring(0, -.015), .06, BRONZE, axis="y", y=.92, bev=.015, cut=2)
    m.prism(ring(0, .1), .92, GLASS_D, axis="y", y=1.55, bev=0)
    m.prism(ring(0, .02), .32, C, axis="y", y=2.42, bev=.03, cut=1.4)
    m.prism(ring(0, -.06), .08, BRONZE_D, axis="y", y=2.7, bev=.02, cut=2)
    m.prism(ring(0, .06), .16, STEEL.but(color="8d9490", rust=.2, metal=.3), axis="y", y=2.76, bev=.07, cut=1.2)
    m.prism(ring(0, .45), .2, C, axis="y", y=2.9, bev=.05, cut=1.4)
    # pillars and lit windows
    n = 9
    for z in (-1, 1):
        for i in range(n + 1):
            x = -4.7 + 9.4 * i / n
            m.box(x, 1.54, z * (W / 2 - .06), .13, .9, .1, C, bev=.015)
            if i < n:
                xc = x + 4.7 / n
                lit = (i * 3 + (z > 0)) % 4 != 0
                m.box(xc, 1.6, z * (W / 2 - .1), 9.4 / n - .18, .76, .03, LIT.but(color="f2bd74", glow=.75) if lit else GLASS, bev=0)
                m.box(xc, 2.2, z * (W / 2 - .075), 9.4 / n - .14, .03, .03, C, bev=0)
        # double doors in the middle
        for d in (-.36, .36):
            m.box(d, .84, z * (W / 2 + .015), .68, 1.6, .05, C, bev=.015); m.box(d, 1.3, z * (W / 2 + .045), .46, .95, .015, GLASS, bev=0); m.rod((d * .3, 1.0, z * (W / 2 + .07)), (d * .3, 1.5, z * (W / 2 + .07)), .018, BRONZE, 5)
        m.box(0, .5, z * (W / 2 + .1), 1.5, .06, .3, WOOD_D, bev=.015); m.box(0, .28, z * (W / 2 + .16), 1.3, .05, .24, WOOD_D, bev=.015)
        for x in (-3.3, 3.3):
            m.box(x, 1.08, z * (W / 2 + .012), 2.2, .26, .02, C, bev=.005)
            m.lathe(x, 1.07, z * (W / 2 + .02), [(.11, 0), (.095, .02), (.07, .05), (0, .06)] if z > 0 else [(0, -.06), (.07, -.05), (.095, -.02), (.11, 0)], BRONZE, n=8, axis="z")
        for k in range(5):
            m.box(-4 + k * 2, 3.0, z * .72, .4, .06, .14, STEEL_D, bev=0)
    # noses
    for s in (-1, 1):
        x = s * L / 2
        m.box(x * .995, 1.62, 0, .05, .78, .98, LIT.but(color="f2bd74", glow=.6) if s > 0 else GLASS, bev=0)
        m.box(x * 1.0, 1.55, 0, .07, .9, .06, C, bev=.01)
        m.box(x * .995, 2.46, 0, .08, .24, 1.1, HAZ_K, bev=.02); m.box(x * 1.003, 2.5, 0, .04, .15, .9, LIT.but(color="ffb84d"), bev=0)
        for z in (-.62, .62):
            m.cyl(x * .985 if s > 0 else x * .985 - .1, 1.2, z * .85, .17, .1, BRONZE, n=11, axis="x"); m.cyl(x * .985 + .1 if s > 0 else x * .985 - .115, 1.2, z * .85, .13, .02, LIT_W if s > 0 else LIT_R, n=11, axis="x")
        m.box(x * 1.01, .55, 0, .22, .24, 1.5, STEEL_D, bev=.04)
    # the front bell
    fx = L / 2 + .16
    m.tube([(L / 2 - .05, 2.36, 0), (fx + .05, 2.44, 0), (fx + .08, 2.36, 0)], .035, IRON, n=6)
    m.lathe(fx + .08, 1.88, 0, [(.3, 0), (.27, .05), (.2, .17), (.17, .33), (.1, .43), (.04, .47), (.04, .5), (0, .5)], BRONZE, n=12); m.ball(fx + .08, 1.88, 0, .06, IRON, sub=1)
    # pantograph and roof gear
    m.box(-2.2, 3.08, 0, 1.5, .12, .9, STEEL_D, bev=.03)
    for z in (-.35, .35):
        m.rod((-2.7, 3.15, z), (-1.7, 3.5, z), .03, RED, 5); m.rod((-1.7, 3.5, z), (-2.5, 3.86, z), .025, RED, 5)
    m.box(-2.5, 3.84, 0, .12, .05, 1.3, BRONZE_D, bev=.01)
    m.box(1.8, 3.08, 0, 1.7, .26, .8, STEEL, bev=.05)
    for k in range(6):
        m.box(1.15 + k * .26, 3.33, 0, .08, .03, .66, STEEL_D, bev=0)
    m.box(4.0, 3.08, .1, .8, .3, .6, WOOD, bev=.03); m.box(3.4, 3.08, -.25, .5, .22, .5, CANVAS, bev=.05)


@model(ao_dist=.9, bevmin=.021)
def tram(m):
    tram_body(m)


@model(ao_dist=.9, bevmin=.021)
def tram_plow(m):
    tram_body(m, True)
    x0 = 5.7
    for z in (-1, 1):  # wedge blades
        v = [(x0, .12, z * 1.42), (x0 + .95, .12, z * .02), (x0 + .7, 1.25, z * .02), (x0 - .1, 1.0, z * 1.42)]
        m.faces(v, [(0, 1, 2, 3)], RUSTY.but(color="93806c", metal=.35, rust=.35), double=True, soft=20)
        b = [(p[0] - .1, p[1], p[2]) for p in v]
        m.faces(b, [(0, 1, 2, 3)], RUSTY, double=True)
        m.beam(v[0], v[1], .1, .08, HAZ_Y); m.beam(v[3], v[2], .08, .08, STEEL)
        for t in (.25, .5, .75):
            a = [v[0][i] + (v[1][i] - v[0][i]) * t for i in range(3)]; c = [v[3][i] + (v[2][i] - v[3][i]) * t for i in range(3)]
            m.beam((a[0] + .03, a[1], a[2]), (c[0] + .03, c[1], c[2]), .09, .03, HAZ_K if t == .5 else HAZ_Y)
        m.beam((x0 - .3, .7, z * .7), (x0 + .4, .6, z * .4), .1, .1, IRON)
        for i in range(6):  # bars over the side windows
            m.rod((-4.6 + i * 1.84, 1.5, z * 1.24), (-4.6 + i * 1.84, 2.5, z * 1.24), .025, RUSTY, 5)
        m.box(0, 1.75, z * 1.27, 9.8, .06, .04, RUSTY, bev=.01, cut=3); m.box(0, 2.2, z * 1.27, 9.8, .06, .04, RUSTY, bev=.01, cut=3)
        for i in range(4):
            m.cyl(-4.2 + i * 2.8, .75, z * 1.2, .08, .34, STEEL, n=6, r2=.0, axis="z") if z > 0 else m.cyl(-4.2 + i * 2.8, .75, -1.54, .0, .34, STEEL, n=6, r2=.08, axis="z")
