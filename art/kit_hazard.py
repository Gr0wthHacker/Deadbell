import math
from kit import model
from kit_mats import *
from meshlib import PI, Mat

PAINT = TINT.but(rough=.38, metal=.12, streak=.12, rust=.14, dirt=.75, vary=.05)
CHROME = Mat("c2c6c6", .28, .55, vary=.05, wear=.4, rust=.05)
BLACK = Mat("3e4145", .7, vary=.05, wear=.3)


@model()
def drum(m):
    R = Mat("cf4427", .5, .15, vary=.1, wear=.7, rust=.16, edge="efa27e")
    m.lathe(0, 0, 0, [(.3, 0), (.32, .02), (.32, .06), (.295, .08), (.295, .28), (.318, .3), (.318, .33), (.295, .35), (.295, .56), (.318, .58), (.318, .61), (.295, .63), (.295, .82), (.32, .84), (.32, .89), (.29, .89), (.285, .86), (0, .86)], R, n=14, soft=30)
    # slanted hazard band between the ribs
    n = 28
    for i in range(n):
        vs = []
        for t in (0, .5, 1):
            for k in (0, 1):
                a = 2 * PI * (i + k + t * 2.5) / n
                vs.append((.304 * math.sin(a), .36 + .19 * t, .304 * math.cos(a)))
        m.faces(vs, [(0, 1, 3, 2), (2, 3, 5, 4)], HAZ_Y if i // 2 % 2 else HAZ_K, soft=30)
    m.cyl(0, .855, 0, .27, .012, HAZ_Y, n=14); m.prism([(-.12, -.1), (.12, -.1), (0, .13)], .012, HAZ_K, axis="y", y=.868, z=.02, bev=0)
    m.cyl(.16, .86, .1, .035, .035, STEEL, n=6); m.cyl(-.15, .86, -.12, .025, .03, STEEL, n=6)
    m.lathe(0, .6, .295, [(.075, 0), (.0, .012)], HAZ_Y, n=4, axis="z")


def wheel(m, x, z, r=.34, w=.22):
    s = 1 if z > 0 else -1
    m.cyl(x, r, z - w / 2, r, w, RUBBER, n=13, axis="z", bev=.035)
    m.cyl(x, r, z + (w / 2 - .005 if s > 0 else -w / 2 - .015), r * .6, .02, CHROME, n=10, axis="z", bev=.008); m.cyl(x, r, z + (w / 2 + .01 if s > 0 else -w / 2 - .025), r * .2, .015, BLACK, n=6, axis="z")
    for k in range(5):
        a = k * 1.256
        m.box(x + r * .38 * math.cos(a), r + r * .38 * math.sin(a) - .025, z + s * (w / 2 + .014), .07, .05, .008, BLACK, bev=0)


def shell(m, prof, w, tuck=.06, belt=None):
    """Car body: a side outline swept across, pulled in at the sills and nose so it reads as pressed metal."""
    import bmesh
    import bpy  # noqa: F401
    from mathutils import Vector, Matrix
    xs = [-w / 2, -w / 2 + .09, 0, w / 2 - .09, w / 2]
    bm = bmesh.new()
    L = max(p[0] for p in prof) - min(p[0] for p in prof)
    rows = []
    for k, z in enumerate(xs):
        edge = 1 if k in (0, 4) else 0
        row = []
        for (x, y) in prof:
            fx = x * (1 - .035 * edge) if abs(x) > L * .42 else x
            fz = z * (1 - (tuck * 1.2 if y < .35 else 0) - (.05 if abs(x) > L * .42 else 0))
            row.append(bm.verts.new((fx, y - (.045 if edge and y > .6 else 0), fz)))
        rows.append(row)
    n = len(prof)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    m._cut(bm, .55)
    m._bevel(bm, 0)
    m.add(bm, PAINT, None, 42)


def cabin(m, x0, x1, y0, y1, w, fr, rr, glassf=.9):
    """Glass house with painted roof and pillars. fr / rr = how far the windscreen and rear glass lean."""
    wt = w * .84
    a, b, c, d = (x0, y0), (x1, y0), (x1 - fr, y1), (x0 + rr, y1)
    def P(p, z):
        return (p[0], p[1], z)
    vs = [P(a, -w / 2), P(b, -w / 2), P(c, -wt / 2), P(d, -wt / 2), P(a, w / 2), P(b, w / 2), P(c, wt / 2), P(d, wt / 2)]
    m.faces(vs, [(0, 3, 2, 1), (4, 5, 6, 7), (1, 2, 6, 5), (0, 4, 7, 3)], GLASS.but(color="4f7382", rough=.1), soft=10)
    m.box((c[0] + d[0]) / 2, y1 - .02, 0, c[0] - d[0] + .1, .07, wt + .06, PAINT, bev=.03, cut=.6)
    for s in (-1, 1):
        for p, q in ((a, d), (b, c)):
            m.beam((p[0], p[1] - .02, s * w / 2), (q[0], q[1], s * wt / 2), .075, .075, PAINT, bev=.015)
        mx = (c[0] + d[0]) / 2 - .05
        m.beam((mx, y0, s * w / 2), (mx, y1, s * wt / 2), .07, .05, BLACK, bev=0)
    m.beam((b[0] + .01, y0 + .03, -.1), (b[0] - fr * .72, y0 + (y1 - y0) * .72, -.5), .02, .02, BLACK, bev=0)


def lamps(m, xf, xr, y, z, w=.34, h=.15):
    for s in (-1, 1):
        m.box(xf, y, s * z, .06, h, w, LIT_W.but(glow=.85), bev=.015); m.box(xf - .01, y - .025, s * z, .06, h + .05, w + .05, CHROME, bev=.012)
        m.box(xr, y + .02, s * (z + .02), .05, h, w * .8, LIT_R.but(glow=.65), bev=.012)


def car_common(m, L, w, xf, xr, r=.34):
    for x in (xf, xr):
        for s in (-1, 1):
            # dark arch, then the tire set into it
            m.cyl(x, r + .02, s * (w / 2 - .02) - .012, r + .1, .024, BLACK.but(color="2c2e31"), n=14, axis="z")
            m.tube([(x + (r + .11) * math.cos(a * PI / 8), r + .02 + (r + .11) * math.sin(a * PI / 8), s * (w / 2 + .005)) for a in range(0, 9)], .028, PAINT, n=4)
            wheel(m, x, s * (w / 2 - .09), r)
    m.box((xf + xr) / 2, .16, 0, L * .9, .16, w * .86, BLACK, bev=0)


@model(ao_dist=.7, seed=2)
def car_a(m):
    w = 1.78
    prof = [(-2.1, .3), (-2.17, .5), (-2.12, .82), (-1.95, .93), (-1.3, .98), (.65, .96), (1.4, .88), (1.95, .78), (2.14, .66), (2.17, .45), (2.08, .28)]
    shell(m, prof[::-1], w); car_common(m, 4.3, w, 1.35, -1.32)
    cabin(m, -1.45, .85, .93, 1.42, w * .93, .62, .45)
    lamps(m, 2.11, -2.12, .62, .6)
    m.box(2.13, .5, 0, .05, .16, .75, BLACK, bev=.01)
    for k in range(3):
        m.box(2.16, .53 + k * .05, 0, .02, .015, .7, CHROME, bev=0)
    for x in (2.13, -2.15):
        m.box(x, .34, 0, .16, .12, w * .94, CHROME, bev=.035, cut=.6); m.box(x * 1.035, .36, 0, .02, .1, .4, HAZ_Y if x < 0 else WHITE, bev=0)
    for s in (-1, 1):
        for x in (-.32, .62, -1.2):
            m.box(x, .4, s * (w / 2 + .001), .018, .5, .012, BLACK, bev=0)
        for x in (.2, -.72):
            m.box(x, .78, s * (w / 2 + .012), .14, .03, .02, CHROME, bev=0)
        m.box(0, .6, s * (w / 2 + .006), 3.4, .035, .014, CHROME, bev=0); m.box(.72, .99, s * (w / 2 + .06), .12, .12, .18, PAINT, bev=.03)
    m.beam((.72, .955, -.68), (2.0, .775, -.6), .02, .012, BLACK, bev=0); m.beam((.72, .955, .68), (2.0, .775, .6), .02, .012, BLACK, bev=0)
    m.rod((-1.75, .95, .6), (-1.9, 1.5, .6), .01, CHROME, 4)
    for x, z, s in ((1.2, .3, .1), (.9, -.4, .08), (-.3, .2, .11), (-1.8, -.2, .1)):
        m.ball(x, .93 if x > 0 else 1.47 if x > -1 else .97, z, s, LEAF_Y.but(color="8c7a3d"), sub=1, s=(1.3, .25, 1), bump=.4)


@model(ao_dist=.7, seed=3)
def car_b(m):
    w = 1.86
    prof = [(-2.28, .3), (-2.3, 1.1), (-2.24, 1.92), (-2.1, 2.02), (.75, 2.02), (1.0, 1.95), (1.62, 1.16), (2.18, 1.02), (2.3, .8), (2.3, .45), (2.2, .3)]
    shell(m, prof[::-1], w, .05); car_common(m, 4.5, w, 1.5, -1.45, .36)
    # windscreen and side glass laid on the body
    G = GLASS.but(color="4f7382", rough=.1)
    m.faces([(1.66, 1.17, -.76), (1.06, 1.93, -.7), (1.06, 1.93, .7), (1.66, 1.17, .76)], [(0, 1, 2, 3)], G)
    for s in (-1, 1):
        q = [(1.45, 1.2, s * (w / 2 + .004)), (.95, 1.8, s * (w / 2 - .035)), (.35, 1.8, s * (w / 2 - .035)), (.35, 1.2, s * (w / 2 + .004))]
        m.faces(q, [(0, 1, 2, 3)] if s < 0 else [(3, 2, 1, 0)], G)
        m.box(-.2, .42, s * (w / 2 + .002), .02, 1.5, .012, BLACK, bev=0); m.box(1.52, .42, s * (w / 2 + .002), .02, .7, .012, BLACK, bev=0); m.box(.24, .42, s * (w / 2 + .002), .02, 1.5, .012, BLACK, bev=0)
        m.box(-1.0, 1.55, s * (w / 2 + .006), 2.3, .03, .014, BLACK, bev=0)
        m.box(.38, 1.02, s * (w / 2 + .012), .14, .035, .02, CHROME, bev=0); m.box(1.5, 1.25, s * (w / 2 + .1), .1, .24, .16, BLACK, bev=.03)
        # painted bell-shaped delivery mark, no words
        m.prism([(-.3, 0), (.3, 0), (.24, .12), (.19, .36), (.1, .46), (-.1, .46), (-.19, .36), (-.24, .12)][:: 1], .012, CREAM, x=-1.0, y=.92, z=s * (w / 2 + .004), bev=0); m.box(-1.0, .78, s * (w / 2 + .004), 1.5, .06, .012, CREAM, bev=0)
    lamps(m, 2.26, -2.28, .72, .66, .28, .2)
    m.box(2.29, .56, 0, .04, .26, .9, BLACK, bev=.01)
    for x in (2.28, -2.29):
        m.box(x, .3, 0, .16, .15, w * .95, BLACK, bev=.035); m.box(x * 1.036, .33, 0, .02, .1, .42, WHITE, bev=0)
    m.box(-2.3, .5, 0, .02, 1.4, .02, BLACK, bev=0)
    for s in (-1, 1):
        m.box(-2.285, 1.3, s * .42, .02, .4, .6, G, bev=0); m.box(-2.32, 1.02, s * .1, .03, .12, .05, CHROME, bev=0)
    for z in (-.66, .66):
        m.rod((-2.0, 2.1, z), (.6, 2.1, z), .025, STEEL, 5)
    for x in (-1.7, -.6, .4):
        m.rod((x, 2.1, -.68), (x, 2.1, .68), .02, STEEL, 5)
    m.box(-1.2, 2.12, .1, 1.1, .05, .22, WOOD, bev=.01, ry=.08); m.box(-1.0, 2.12, -.35, .7, .26, .4, CANVAS, bev=.07)


@model(ao_dist=.7, seed=4)
def car_c(m):
    w = 1.88
    prof = [(-2.3, .42), (-2.36, .6), (-2.34, .98), (.2, 1.02), (1.1, 1.06), (2.05, .99), (2.26, .84), (2.28, .5), (2.15, .4)]
    # bed: build as walls, so the load space is open
    front = [(-.35, .42), (-.35, 1.04), (.2, 1.05), (1.1, 1.07), (2.05, 1.0), (2.27, .84), (2.28, .52), (2.15, .4)]
    shell(m, front[::-1], w, .04); car_common(m, 4.6, w, 1.45, -1.4, .4)
    m.box(-1.35, .5, 0, 2.0, .16, w - .1, PAINT, bev=.02)
    for s in (-1, 1):
        m.box(-1.36, .46, s * (w / 2 - .05), 2.02, .58, .1, PAINT, bev=.025, cut=.6); m.box(-1.36, 1.03, s * (w / 2 - .05), 2.04, .05, .14, BLACK, bev=.015)
    m.box(-2.34, .5, 0, .08, .54, w - .08, PAINT, bev=.02, cut=.6); m.box(-2.39, .66, 0, .02, .26, 1.0, PAINT.but(color="b5b3ad"), bev=.01); m.box(-.36, .66, 0, .08, .42, w - .12, PAINT, bev=.015)
    for k in range(5):
        m.box(-1.36, .665, -.6 + k * .3, 1.95, .02, .08, BLACK, bev=0)
    cabin(m, -.38, 1.12, 1.03, 1.6, w * .92, .55, .12)
    lamps(m, 2.25, -2.39, .66, .7, .3, .2)
    m.box(2.28, .62, 0, .05, .28, .95, BLACK, bev=.01)
    for k in range(4):
        m.box(2.31, .65 + k * .07, 0, .02, .02, .9, CHROME, bev=0)
    for x in (2.28, -2.42):
        m.box(x, .4, 0, .17, .16, w * .96, CHROME, bev=.035)
    m.tube([(2.36, .42, -.5), (2.42, .95, -.5), (2.42, .95, .5), (2.36, .42, .5)], .035, BLACK, n=6)
    for s in (-1, 1):
        m.box(.4, .45, s * (w / 2 + .002), .02, .58, .012, BLACK, bev=0); m.box(-.3, .45, s * (w / 2 + .002), .02, .58, .012, BLACK, bev=0); m.box(.0, .86, s * (w / 2 + .012), .15, .035, .02, CHROME, bev=0); m.box(.98, 1.1, s * (w / 2 + .07), .12, .17, .18, BLACK, bev=.03)
    # what somebody was carrying
    m.box(-.85, .69, .3, .6, .45, .55, WOOD, bev=.02, ry=.1); m.cyl(-1.7, .69, -.35, .24, .5, BLUE, n=9, bev=.02); m.box(-1.7, .69, .45, .7, .22, .4, CANVAS, bev=.07, ry=-.2); m.cyl(-1.0, .7, -.45, .3, .16, RUBBER, n=11, bev=.04)
    for x in (-.02, .3, .62):
        m.box(.3 - x * .0 + (x - .3) * .8, 1.66, 0, .1, .06, .12, LIT.but(color="ffb84d", glow=.5), bev=.01) if x == .3 else None


@model(ao_dist=.5, seed=6)
def cable_pole(m):
    # standing stub with a splintered top, the upper half hanging by its wire
    m.lathe(0, 0, 0, [(.17, 0), (.15, .3), (.13, 1.9)], WOOD_D.but(color="8d6e52"), n=8)
    for i in range(7):
        a = i * .9
        m.rod((.08 * math.cos(a), 1.85, .08 * math.sin(a)), (.11 * math.cos(a) + .06, 2.12 + .2 * ((i * 5) % 4) / 3, .11 * math.sin(a)), .045, WOOD_L, 4, r2=.004)
    m.beam((.12, 2.05, 0), (1.75, .28, .25), .22, .22, WOOD_D.but(color="8d6e52"), bev=.05); m.beam((1.05, 1.32, -.65), (1.25, .72, 1.0), .11, .11, WOOD, bev=.02)
    for z, y, x in ((-.55, 1.32, 1.08), (.35, .98, 1.18), (.85, .8, 1.25)):
        m.lathe(x + .06, y, z, [(.05, 0), (.07, .04), (.04, .07), (.065, .11), (.03, .15), (0, .16)], TEAL.but(rough=.2), n=7)
    m.box(0, 1.2, .17, .32, .5, .2, STEEL, bev=.03); m.box(0, 1.3, .275, .2, .16, .01, HAZ_Y, bev=0); m.prism([(-.05, -.06), (.02, -.01), (-.02, .0), (.05, .07), (-.01, .02), (.03, .015)], .01, HAZ_K, y=1.38, z=.285, bev=0)
    K = RUBBER.but(color="54575c")
    m.tube([(1.15, .95, .4), (1.0, .5, .6), (.55, .12, .75), (.0, .04, .8), (-.5, .05, .55), (-.7, .1, .15)], .03, K, n=5)
    m.tube([(0, 1.45, .2), (-.35, 1.5, .1), (-.75, 1.0, -.1), (-.85, .4, -.25), (-.7, .22, -.32)], .03, K, n=5)
    for x, y, z in ((-.7, .12, .13), (-.68, .2, -.33)):
        m.rod((x, y, z), (x - .1, y + .05, z + .03), .018, BRONZE, 4)
        for i in range(7):  # sparks
            a = i * .9
            m.rod((x - .1, y + .05, z + .02), (x - .1 + .24 * math.cos(a), y + .1 + .2 * abs(math.sin(a * 1.7)), z + .24 * math.sin(a)), .012, LIT_C.but(color="bff4ff", glow=1), 3, r2=.001)
    m.rod((0, 1.8, -.1), (-.0, 0, -1.0), .014, STEEL, 4)


@model(seed=2)
def gas_valve(m):
    Y = HAZ_Y.but(rust=.14)
    m.box(0, 0, -.02, .95, .08, .5, CONC_D, bev=.02)
    m.tube([(-.38, .05, 0), (-.38, .42, 0), (-.34, .5, 0), (-.26, .54, 0), (.26, .54, 0), (.34, .5, 0), (.38, .42, 0), (.38, .05, 0)], .085, Y, n=9)
    for x in (-.38, .38):
        m.cyl(x, .08, 0, .15, .045, Y, n=10, bev=.008); m.cyl(x, .13, 0, .15, .045, Y, n=10, bev=.008)
        for i in range(5):
            m.cyl(x + .115 * math.cos(i * 1.256), .17, .115 * math.sin(i * 1.256), .02, .03, STEEL, n=5)
    for x in (-.2, .15):
        m.cyl(x, .54, 0, .125, .045, Y, n=10, axis="x", bev=.006)
    m.ball(0, .54, 0, .16, Y, sub=2, s=(1.1, 1, 1)); m.cyl(0, .66, 0, .035, .2, STEEL, n=6)
    m.torus(0, .87, 0, .2, .026, RED, n=14, k=5)
    for k in range(3):
        a = k * PI / 3
        m.rod((.2 * math.cos(a), .87, .2 * math.sin(a)), (-.2 * math.cos(a), .87, -.2 * math.sin(a)), .016, RED, 5)
    m.cyl(-.13, .66, .1, .03, .06, BRONZE, n=6, axis="z"); m.cyl(-.13, .68, .17, .085, .035, BRONZE, n=11, axis="z"); m.cyl(-.13, .68, .206, .07, .004, WHITE, n=11, axis="z"); m.box(-.12, .68, .212, .012, .055, .004, RED, bev=0, rz=-.5)
    for i in range(4):
        m.cyl(-.44 + .0 * i, .2 + i * .055, 0, .09, .027, HAZ_K if i % 2 == 0 else Y, n=9)
