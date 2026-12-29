"""Fused guns that make music: a marching drum, a bandstand, a radio that sews, a horn in its own spotlight and the last dance."""
from fuse_lib import *


def disc(m, p, out, prof, mat, n=28, soft=40):
    """Something round on the line that starts at p and looks along out: prof = [(radius, how far along)...]"""
    with aim(m, p, Vector(p) + Vector(out)):
        m.lathe(0, 0, 0, prof, mat, n=n, soft=soft)


def relief_star(m, p, out, R, r, h, light, dark, n=5, roll=0.):
    """A star of folded facets, one half of every ray lighter than the other"""
    with aim(m, p, Vector(p) + Vector(out), roll=roll):
        for i in range(n):
            a, b, c = 2 * PI * i / n, 2 * PI * (i + .5) / n, 2 * PI * (i - .5) / n
            t = (R * sin(a), 0, R * cos(a))
            m.faces([(0, h, 0), t, (r * sin(b), 0, r * cos(b))], [(0, 1, 2)], light, soft=1)
            m.faces([(0, h, 0), (r * sin(c), 0, r * cos(c)), t], [(0, 1, 2)], dark, soft=1)


def ribbon(m, path, w, h, mat, side=X, soft=50):
    """A flat band with four edges along a path"""
    strap(m, path, w, h, mat, side=side, k=4, sq=.55, soft=soft)


GOLD = M("e8b548", .36, .45, edge="fff0b8")
GOLD_D = M("a8762a", .42, .45, edge="edc26c")

# ================================================================ Big Drum: a marching drum with a mortar for a voice, beaten by the felt end of a tone arm
SCARLET = M("cf2f2a", .3, .05, edge="ff9c86", vary=.04)
COBALT = M("2a4fb0", .3, .05, edge="8fb0f5", vary=.04)
SKIN = M("f1e4c4", .55, 0, vary=.05, scale=9, edge="fff8e6")
ROPE = M("f4efe2", .8, 0, vary=.06)
TAN = M("b5743c", .6, 0, vary=.12, scale=12, edge="e0a870")
FELT_W = M("f6f0e4", .95, 0, vary=.05)
STAR_L = M("ffc93c", .4, .1, edge="fff0b0")
STAR_D = M("e08a20", .4, .1, edge="ffd070")


@fused("gramophone+thumper", muzzle=[.075, .055, .5], R=dict(p=[-.115, -.05, .02]), L=dict(p=[.12, -.125, .06]), mag=[.075, .25, .3], off=[.2, .2, .3], act=[-.115, -.05, .02],
       junk=[[.19, .14, .18], [.075, -.16, .2], [.075, .06, -.075]], flash=dict(kind="bloom", col="#ffd27a", size=.5), line="#ffd27a",
       fx=[dict(kind="smoke", at=[.075, .055, .48], when="fire", col="#e8dcc8", n=4), dict(kind="spark", at=[.075, .055, .48], when="fire", col="#ffd060", n=5)])
def big_drum(g):
    b = g.body
    cz, cy, cx, R, W = .14, .055, .075, .2, .098
    c = (cz, cy)

    def on(a, r, x):
        a = math.radians(a)
        return (x, cy + r * sin(a), cz + r * cos(a))
    # shell, a little fuller in the middle, with a gold line near each hoop
    hoop(b, c, [(-W, R - .02), (-W, R - .006), (-W * .5, R), (W * .5, R), (W, R - .006), (W, R - .02)], 0, 360, 32, SCARLET, soft=60, x=cx)
    for s in (-1, 1):
        x0 = cx + s * W
        # wooden counter hoop with rounded edges, a gold bead inside it and cream dogtooth round its face
        hoop(b, c, [(x0 - s * .016, R + .001), (x0 - s * .013, R + .017), (x0 + s * .010, R + .019), (x0 + s * .017, R + .014), (x0 + s * .017, R - .012), (x0 - s * .014, R - .012)], 0, 360, 32, COBALT, soft=35)
        hoop(b, c, [(x0 + s * .010, R - .010), (x0 + s * .0205, R - .012), (x0 + s * .0205, R - .017), (x0 + s * .010, R - .020)], 0, 360, 32, GOLD, soft=60)
        for i in range(20):
            for t0, r1, t1, r2, h1, h2 in ((0, .0185, 0, .0185, -.010, .008), (0, .0125, 0, -.009, .0176, .0176)):
                q = [on(18 * i + d, R + r, x0 + s * e) for d, r, e in ((-6.5, r1, h1), (6.5, r1, h1), (0, r2, h2))]
                b.faces(q, [(0, 1, 2)], ROPE, soft=1, double=True)
        # the skin
        h = x0 + s * .010
        disc(b, (h, cy, cz), (s, 0, 0), [(R - .012, -.006), (R - .014, 0), (R * .86, .0008), (R * .72, .001), (R * .6, .0015), (0, .0025)], SKIN, n=32)
        disc(b, (h, cy, cz), (s, 0, 0), [(R * .73, .0005), (R * .73, .0025), (R * .69, .0028), (R * .69, .001)], COBALT, n=32)
        disc(b, (h, cy, cz), (s, 0, 0), [(R * .60, .0012), (R * .60, .0034), (0, .0042)], COBALT, n=28)
        relief_star(b, (h + s * .0036, cy, cz), (s, 0, 0), R * .57, R * .235, .009, STAR_L, STAR_D)
        disc(b, (h + s * .008, cy, cz), (s, 0, 0), [(.021, -.004), (.021, .004), (.016, .007), (0, .008)], SCARLET, n=14)
    # rope up and down between the hoops, with a leather ear on every pair
    for i in range(11):
        a = 360 / 11 * i + 8
        if abs((a + 180) % 360 - 180) < 24:
            continue
        p, q, r = on(a - 13, R + .005, cx - W + .014), on(a, R + .006, cx + W - .014), on(a + 13, R + .005, cx - W + .014)
        b.rod(p, q, .0054, ROPE, 5)
        b.rod(q, r, .0054, ROPE, 5)
        u, v = on(a - 6.4, R + .0065, cx), on(a + 6.4, R + .0065, cx)
        o = on(a, R + .010, cx + .012)
        ribbon(b, [u, o, v], .026, .006, TAN)
    # the mortar that the drum speaks through
    with b.at(cx, cy, cz):
        b.lathe(0, 0, 0, [(.0, R - .01), (.082, R - .02), (.084, R - .004), (.066, R + .008), (.058, R + .02), (.055, R + .07), (.060, R + .10), (.074, R + .122), (.088, R + .134), (.091, R + .139), (.086, R + .143), (.07, R + .132), (.052, R + .108), (.046, R + .08), (.0, R + .076)], GOLD, n=24, axis="z", soft=45)
        b.lathe(0, 0, 0, [(.0745, R + .134), (.053, R + .1095), (.047, R + .084), (0, R + .08)][::-1], M("7a1c1c", .5, 0), n=20, axis="z")
        for k in (.03, .062):
            b.torus(0, 0, R + k, .058, .005, SCARLET if k > .05 else GOLD_D, n=20, k=6, axis="z")
        for i in range(8):
            a = PI / 8 + i * PI / 4
            b.ball(.075 * cos(a), .075 * sin(a), R + .001, .0055, GOLD_D, sub=1)
    # the carrying bar for the right hand
    P = curve([(cx - W - .005, cy - .19, cz - .075), (-.094, -.118, .036), (-.115, -.075, .021), (-.115, -.025, .019), (-.1, .02, .0), (cx - W - .005, cy + .05, cz - .196)], 5)
    b.tube(P, .009, GOLD, n=8)
    sweep(b, curve([(-.108, -.094, .026), (-.115, -.075, .021), (-.115, -.025, .019), (-.108, .002, .009)], 4), oval(.0155, .0155, 10), COBALT, scale=lambda t: .8 + .35 * sin(PI * t))
    # a peg where the drum stands
    for s in (-1, 1):
        b.rod(on(-118, R - .01, cx + s * .06), on(-122, R + .045, cx + s * .085), .006, GOLD_D, 6)
        b.ball(*on(-122, R + .045, cx + s * .085), .011, FELT_W, sub=1)
    # white shoulder belt
    st = curve([on(128, R + .008, cx), (cx, .21, -.075), (cx, .08, -.125), (cx, -.07, -.118), (cx, -.185, -.045), (cx, -.2, .05), on(-106, R + .008, cx)], 5)
    ribbon(b, st, .036, .009, ROPE)
    b.box(cx, .0, -.1335, .046, .036, .008, GOLD, bev=.003)
    b.box(cx, .008, -.139, .026, .02, .004, TAN, bev=.001)
    # the stand of the cymbals, and the cup that holds the next round
    b.cyl(cx, cy + R - .004, .1, .02, .014, GOLD_D, n=12, bev=.003)
    b.cyl(cx, cy + R, .1, .006, .11, STEEL, n=8)
    b.lathe(cx, cy + R + .034, .1, [(.0, 0), (.02, .001), (.03, .009), (.095, .017), (.093, .0195), (.028, .013), (0, .014)], GOLD, n=26)
    t = g.part("cymbal", (cx, cy + R + .076, .1), dict(kind="slide", by=[0, -.02, 0], back=.16, also=dict(kind="lag", axis="x", angle=.09)))
    t.lathe(0, 0, 0, [(.0, -.002), (.026, -.002), (.094, -.012), (.096, -.0095), (.034, .002), (.028, .011), (.014, .016), (0, .017)], GOLD, n=26)
    t.lathe(0, .016, 0, [(.012, 0), (.012, .006), (.007, .009), (0, .010)], SCARLET, n=10)
    # a fat round standing ready
    def shell_(m, y):
        m.lathe(0, y, 0, [(.028, -.004), (.028, .028)], COBALT, n=16)
        m.lathe(0, y + .028, 0, [(.0295, 0), (.0295, .008), (.028, .009)], GOLD, n=16)
        m.lathe(0, y + .037, 0, [(.028, 0), (.026, .016), (.017, .028), (.0, .033)], SKIN, n=16)
    for q in (52, -52):
        with b.at(*on(q, R - .008, cx), rx=math.radians(90 - q)):
            b.lathe(0, 0, 0, [(.04, -.004), (.04, .01), (.034, .014), (.034, .03), (.037, .034), (.031, .034), (.031, .02)], GOLD_D, n=16)
            if q < 0:
                shell_(b, .02)
    sh = g.part("round", on(52, R + .012, cx), dict(kind="drop", by=[0, .16, .1]))
    with sh.at(rx=math.radians(38)):
        shell_(sh, 0)
    # the beater: a tone arm with felt where the needle was
    hz = .05
    b.lathe(*on(114, R + .014, cx - W + .0), [(.017, -.01), (.017, .012), (.012, .018), (.012, .028), (0, .03)], GOLD, n=12)
    pv = on(114, R + .036, cx - W - .012)
    arm = g.part("beater", pv, dict(kind="swing", axis="-z", angle=.36, time=.14))
    d = Vector((-.082, cy + .012, cz - .005)) - Vector(pv)
    n = Vector((0, d.y, d.z)).normalized()
    arm.rod((.024, 0, 0), (-.012, 0, 0), .008, GOLD_D, 8)
    A = curve([(-.014, .012, -.03), (-.018, .0, 0), d * .45 + Vector((-.028, 0, 0)), d * .95], 5)
    sweep(arm, A, oval(.0075, .0075, 8), GOLD, scale=lambda t: 1.25 - .55 * t)
    arm.ball(-.014, .016, -.036, .017, SCARLET, sub=2)
    arm.ball(d.x, d.y, d.z, .038, FELT_W, sub=2, s=(.85, 1, 1))
    disc(arm, (d.x, d.y + .03, d.z), (0, 1, .1), [(.015, 0), (.015, .012), (.008, .016)], SCARLET, n=10)

    x = g.loose("x_bomb")
    x.lathe(0, 0, 0, [(.105, -.085), (.106, -.045), (.107, 0), (.106, .045), (.105, .085)], SCARLET, n=16)
    for s in (-1, 1):
        x.lathe(0, s * .085 - .016, 0, [(.105, 0), (.118, .003), (.118, .029), (.105, .032)], COBALT, n=16)
        disc(x, (0, s * .1, 0), (0, s, 0), [(.105, -.004), (.1, .003), (0, .005)], SKIN, n=16)
        relief_star(x, (0, s * .1055, 0), (0, s, 0), .082, .035, .008, STAR_L, STAR_D)
    for i in range(8):
        a = i * PI / 4
        x.rod((.109 * sin(a), -.07, .109 * cos(a)), (.109 * sin(a + PI / 8), .07, .109 * cos(a + PI / 8)), .006, ROPE, 4)
        x.rod((.109 * sin(a + PI / 8), .07, .109 * cos(a + PI / 8)), (.109 * sin(a + PI / 4), -.07, .109 * cos(a + PI / 4)), .006, ROPE, 4)
    x.tube(curve([(0, .1, 0), (0, .135, .0), (.02, .155, .01)], 3), .008, ROPE, n=5)
    x.ball(.02, .157, .01, .013, M("ffd070", .5, 0, glow=1), sub=1)


# ================================================================ Bandstand: a park pavilion on a turning record, glazed like a tram, with the horn under its floor
MINT = M("dff0e2", .4, 0, edge="ffffff", vary=.03)
MINT_D = M("8fc4a6", .42, 0, edge="d8f2e0")
CANDY = M("169a5c", .3, .05, edge="8ff0b8", vary=.04)
MILK = M("fbf6ea", .35, 0, edge="ffffff", vary=.02)
CORAL = M("f0553f", .45, 0, edge="ffb09a")
VINYL = M("241a2e", .2, .15, edge="6a5a80", vary=.02)
GROOVE = M("5b4a72", .25, .2)
LAMP = M("ffdf9a", .5, 0, glow=1)
PANE = M("bfe8e4", .12, .1, glow=.12, edge="ffffff")


def octa(m, prof, mat, soft=30):
    m.lathe(0, 0, 0, prof, mat, n=8, soft=soft)


@fused("gramophone+tramdoor", muzzle=[.1, -.085, .33], R=dict(p=[-.115, -.05, .02]), L=dict(p=[.13, -.142, .05]), mag=[.24, -.05, .15], off=[.29, .05, .2], act=[-.115, -.05, .02],
       junk=[[.24, -.09, .06], [.1, -.09, -.12], [.215, .13, -.03]], flash=dict(kind="bloom", col="#ffe6a0", size=.42), line="#b8ffd0",
       fx=[dict(kind="glow", at=[.1, .08, .06], when="always", col="#ffd890", n=3), dict(kind="spark", at=[.1, -.085, .33], when="fire", col="#ffe9a0", n=4)])
def bandstand(g):
    b = g.body
    ox, oz = .1, .06
    E8 = PI / 4
    T = PI / 8

    def at8(i, r, y, off=0.):
        """A place on the line to corner i, half numbers are the middle of a side"""
        a = T + i * E8
        k = r * (cos(T) if i % 1 else 1)
        return (k * sin(a) + off * cos(a), y, k * cos(a) - off * sin(a))
    with b.at(ox, 0, oz):
        with b.at(ry=T):
            # stone floor, a skirt of louvers and a turned foot
            octa(b, [(0, -.15), (.03, -.148), (.045, -.138), (.075, -.13), (.115, -.122), (.142, -.108), (.146, -.1)], MINT_D, soft=50)
            octa(b, [(.02, -.1515), (.036, -.151), (.036, -.144), (.05, -.137)], GOLD)
            octa(b, [(.146, -.103), (.158, -.1), (.158, -.092), (.146, -.088)], MILK)
            octa(b, [(.143, -.09), (.143, -.052)], MINT_D)
            octa(b, [(.146, -.056), (.165, -.052), (.167, -.044), (.163, -.036), (.12, -.036), (.12, -.05)], MILK)
            octa(b, [(.12, -.05), (0, -.05)], GOLD_D)
            # ceiling and the lip of the roof
            octa(b, [(0, .128), (.15, .122), (.178, .112), (.191, .112), (.196, .12), (.190, .128), (.17, .132)], MILK)
        for i in range(8):  # louvers, two gold slats a side
            if i == 7:
                continue
            for y in (-.081, -.066):
                p, q = at8(i, .148, y, 0), at8(i + 1, .148, y, 0)
                p, q = Vector(p), Vector(q)
                d = (q - p) * .13
                b.beam(p + d, q - d, .004, .010, GOLD, bev=0)
        # the striped roof: an ogee in eight sides
        prof = [(.192, .128), (.165, .137), (.132, .151), (.098, .173), (.069, .203), (.046, .233), (.034, .252)]
        for k in range(16):
            i0, i1 = k / 2, (k + 1) / 2
            vs = [at8(i0 % 8, r, y) for r, y in prof] + [at8(i1 % 8, r, y) for r, y in prof]
            n = len(prof)
            b.faces(vs, [(j, n + j, n + j + 1, j + 1) for j in range(n - 1)], CANDY if k % 2 else MILK, soft=40)
        for i in range(8):
            strap(b, [at8(i, r + .001, y + .001) for r, y in prof], .006, .006, GOLD, side=(cos(T + i * E8), 0, -sin(T + i * E8)), k=4)
            # a curl and a small lamp at every corner
            u = at8(i, 1, 0)
            b.tube([(u[0] * r, y, u[2] * r) for r, y in ((.19, .124), (.206, .124), (.214, .133), (.209, .142))], .0038, GOLD, n=5)
            b.ball(u[0] * .2065, .1105, u[2] * .2065, .0095, LAMP, sub=1)
        # lantern on top, then the onion
        with b.at(ry=T):
            octa(b, [(.034, .25), (.044, .254), (.044, .26), (.03, .264)], GOLD)
            octa(b, [(.028, .262), (.028, .288)], LAMP)
            octa(b, [(.03, .286), (.044, .289), (.044, .294), (.028, .3)], GOLD)
        for i in range(8):
            b.rod(at8(i, .031, .262), at8(i, .031, .288), .003, MILK, 4)
        b.lathe(0, 0, 0, [(.02, .297), (.024, .302), (.034, .314), (.037, .326), (.032, .339), (.02, .351), (.009, .361), (.006, .37), (0, .372)], CANDY, n=16, soft=60)
        for i in range(8):
            a = i * E8
            b.tube([(r * sin(a), y, r * cos(a)) for r, y in ((.025, .302), (.0355, .315), (.0385, .326), (.0335, .339), (.021, .3515))], .0022, GOLD, n=3)
        # columns with lace between their heads
        for i in range(8):
            x, _, z = at8(i, .142, 0)
            b.lathe(x, 0, z, [(.0125, -.037), (.0125, -.028), (.0078, -.022), (.006, .078), (.0065, .114)], MILK, n=8)
            b.lathe(x, 0, z, [(.006, .078), (.0105, .083), (.0105, .09), (.0065, .094)], GOLD, n=8)
        L = .142 * 2 * sin(T) / 2
        half = [(L, .113), (L, .068), (L - .007, .066), (L - .012, .079), (L - .020, .086), (L - .023, .081), (L - .030, .092), (L - .039, .099), (L - .046, .095)]
        lace = [(-a, q) for a, q in half] + [(0, .102)] + [(a, q) for a, q in half[::-1]]
        for i in range(8):
            with b.at(ry=(i + 1) * E8):
                b.prism(lace, .004, MILK, z=.142 * cos(T), axis="z", bev=0)
                if i in (7,):  # the way in, over the horn
                    continue
                zz = .142 * cos(T)
                if i in (1, 2, 3):  # glazed like the door of a tram: enamel below, a pane above
                    b.box(0, -.036, zz, L * 2 - .012, .052, .007, CANDY, bev=.002)
                    b.box(0, .014, zz, L * 2 - .012, .006, .010, GOLD, bev=.001)
                    b.box(0, .020, zz, L * 2 - .014, .052, .003, PANE, bev=0)
                    b.box(0, .020, zz, .004, .054, .007, MILK, bev=0)
                    b.box(0, .046, zz, L * 2 - .012, .004, .007, MILK, bev=0)
                    b.cyl(0, -.011, zz + .003, .014, .003, MILK, n=14, axis="z")
                    b.torus(0, -.011, zz + .005, .014, .002, GOLD, n=14, k=4, axis="z")
                else:  # railing
                    b.box(0, .004, zz, L * 2 - .01, .006, .009, GOLD, bev=.001)
                    for k in range(5):
                        b.rod(((k - 2) * .016, -.036, zz), ((k - 2) * .016, .005, zz), .0026, MILK, 4)
        # the hanging lamp
        b.rod((0, .125, 0), (0, .1, 0), .003, GOLD, 5)
        b.lathe(0, 0, 0, [(.008, .1), (.034, .088), (.036, .083)], GOLD, n=14)
        b.lathe(0, 0, 0, [(.0, .066), (.016, .070), (.024, .083), (.02, .09)], LAMP, n=12)
    # the horn comes out below the floor: a wide mouth under a rolled brim
    st = [(0, -.074, .13), (0, -.075, .17), (0, -.077, .21), (0, -.081, .25), (0, -.085, .272)]
    wd = [(.044, .020), (.046, .021), (.054, .026), (.074, .040), (.096, .055)]
    with b.at(ox, 0, oz):
        N = len(st)
        ring_ = oval(1, 1, 20, 2.5)
        vs = [(u * a, y + v * q, z) for (_, y, z), (a, q) in zip(st, wd) for u, v in ring_]
        fs = [(j * 20 + k, j * 20 + (k + 1) % 20, j * 20 + 20 + (k + 1) % 20, j * 20 + 20 + k) for j in range(N - 1) for k in range(20)]
        b.faces(vs, fs, GOLD, soft=60)
        vi = [(u * (a - .004), y + v * (q - .004), z) for (_, y, z), (a, q) in zip(st, wd) for u, v in ring_]
        b.faces(vi, [f[::-1] for f in fs], CORAL, soft=60)
        b.tube([(u * .096, -.085 + v * .055, .272) for u, v in ring_], .0058, GOLD, n=6, closed=True)
        b.faces([(u * .044, -.074 + v * .02, .15) for u, v in ring_], [tuple(range(20))], HOLE)
        for k in (-1, 0, 1):  # flutes
            b.tube([(k * a * .55, y + q * (.93 if k else 1), z) for (_, y, z), (a, q) in zip(st, wd)], .003, GOLD_D, n=4)
    # the brass pole of a tram, wound with cord, for the right hand
    P = curve([(-.045, -.104, .045), (-.085, -.112, .03), (-.112, -.094, .021), (-.115, -.05, .02), (-.112, .0, .021), (-.092, .022, .03), (-.03, .0, .045)], 5)
    b.tube(P, .0085, GOLD, n=8)
    for k in range(6):
        b.torus(-.115 + (.0016 if k in (0, 5) else 0), -.082 + k * .0125, .02, .0108, .0068, CANDY if k % 2 else MILK, n=8, k=5)

    # the stage is a record, with four music stands that ride round on it
    t = g.part("stage", (ox, -.046, oz), dict(kind="spin", axis="y", idle=.06, fire=.5))
    t.lathe(0, 0, 0, [(.117, 0), (.119, .003), (.117, .006), (.045, .006)], VINYL, n=28)
    t.lathe(0, 0, 0, [(.045, .0062), (.043, .0075), (0, .0078)], CORAL, n=20)
    for r in (.062, .082, .102):
        t.torus(0, .006, 0, r, .0013, GROOVE, n=22, k=3)
    t.lathe(0, .007, 0, [(.009, 0), (.007, .008), (0, .012)], GOLD, n=10)
    for i in range(4):
        with t.at(ry=i * PI / 2 + .5):
            t.rod((0, .006, .074), (0, .056, .074), .003, GOLD, 5)
            t.lathe(0, .006, .074, [(.012, 0), (.004, .005)], GOLD, n=6)
            with t.at(0, .056, .074, rx=.5, s=1.35):
                for s in (-1, 1):
                    t.box(s * .0125, -.006, .001, .025, .03, .0022, MILK, bev=0, ry=-s * .3)
                    t.box(s * .008, .008, -.0018, .010, .003, .001, INK, bev=0, ry=-s * .3)
            t.lathe(0, .006, .1, [(.009, 0), (.009, .012), (.011, .014), (.0, .017)], CANDY, n=8)
    # the tone arm that reads it
    a = g.part("arm", (ox + .075, -.036, oz - .088), dict(kind="tick", axis="y", angle=.07, time=1.3))
    a.lathe(0, 0, 0, [(.012, -.001), (.012, .012), (.008, .018), (0, .02)], GOLD, n=10)
    a.tube(curve([(.01, .016, -.018), (0, .018, 0), (-.012, .019, .03), (-.028, .014, .055), (-.036, .008, .062)], 3), .0042, GOLD, n=6)
    a.ball(.012, .016, -.022, .0085, CORAL, sub=1)
    # a lyre that turns in the wind above everything
    v = g.part("vane", (ox, .37, oz), dict(kind="spin", axis="y", idle=.07, fire=.3))
    v.rod((0, 0, 0), (0, .022, 0), .0028, GOLD, 6)
    for s in (-1, 1):
        v.tube(curve([(0, .02, 0), (0, .024, s * .013), (0, .038, s * .017), (0, .05, s * .011), (0, .06, s * .014), (0, .064, s * .021)], 3), .0032, GOLD, n=5)
        v.rod((0, .021, s * .004), (0, .052, s * .004), .0012, MILK, 3)
    v.rod((0, .052, -.013), (0, .052, .013), .0026, GOLD, 5)
    # bunting
    f = g.part("bunting", (ox, .108, oz), dict(kind="lag", axis="z", angle=.12))
    for i in (4, 5, 6, 7, 0):
        p, q = Vector(at8(i - 1 if i else 7, .176, 0)), Vector(at8(i, .176, 0))
        for k in range(5):
            u, w = p.lerp(q, k / 5), p.lerp(q, (k + 1) / 5)
            du, dw = (-.012 * (1 - (2 * x / 5 - 1) ** 2) for x in (k, k + 1))
            c = (u + w) / 2
            f.faces([(u.x, du, u.z), (w.x, dw, w.z), (c.x * 1.01, (du + dw) / 2 - .026, c.z * 1.01)], [(0, 1, 2)], (CORAL, GOLD, MILK)[(k + i) % 3], double=True)
            f.rod((u.x, du, u.z), (w.x, dw, w.z), .0014, MILK, 3)


# ================================================================ Factory Radio: an amber wireless whose tuning needle sews what it plays into a strip of linen
AMBER = M("e8982a", .2, .05, edge="ffe2a0", vary=.34, scale=9, streak=.3)
OXBLOOD = M("7c1f2b", .28, .05, edge="d0707a", vary=.06)
IVORY = M("f6ead0", .3, 0, edge="ffffff", vary=.04)
WEAVE = M("d9a765", .9, 0, vary=.3, scale=60, glow=.16)
DIAL = M("c8f7b0", .4, 0, glow=.55)
EYE = M("4dff9a", .4, 0, glow=1)
LINEN = M("f7f3e8", .85, 0, vary=.05)
THREAD = M("d8263a", .7, 0)
VALVE = M("ffb04a", .4, 0, glow=.9)


def arch(hw, y0, ys, yt, n=9):
    """A round-headed outline from the left foot over the top to the right foot"""
    return [(hw, y0)] + [(hw * cos(PI * i / (2 * n)), ys + (yt - ys) * sin(PI * i / (2 * n)) ** .94) for i in range(2 * n + 1)] + [(-hw, y0)]


def cabinet(m, cx, hw, y0, ys, yt, zf, zb, sweep_, mat, n=9, st=((.012, 0), (.003, .05), (0, .14), (0, .45), (.004, .75), (.016, .93), (.034, 1.))):
    """A cabinet with an arched face. The back leans forward the higher it gets: sweep_ is how far at the top"""
    O = arch(hw, y0, ys, yt, n)
    cy_ = (y0 + ys) / 2
    K = len(O)
    vs, fs = [], []
    for inset, d in st:
        for x, y in O:
            q = max(0, (y - ys * .6 - y0 * .4) / (yt - ys * .6 - y0 * .4))
            back = zb + sweep_ * q ** 1.7
            fx = 1 - inset / hw
            yy = y if y <= y0 + 1e-6 else cy_ + (y - cy_) * (1 - inset / (yt - cy_))
            vs.append((cx + x * fx, yy, zf + (back - zf) * d))
    for i in range(len(st) - 1):
        for j in range(K):
            q = (j + 1) % K
            fs.append((i * K + j, i * K + q, i * K + K + q, i * K + K + j))
    fs += [tuple(range(K)), tuple(range((len(st) - 1) * K, len(st) * K))]
    solid(m, vs, fs, mat, 45)


def sunburst(m, cx, cy, z, r0, hw, y0, ys, yt, n, mat, w=.007, h=.010):
    """Slats from the dial to the arched rim"""
    for i in range(n):
        a = PI * (i + .5) / n
        dx, dy = cos(a), sin(a)
        t = r0
        while True:
            x, y = dx * t, cy + dy * t
            if abs(x) > hw or (y > ys and (x / hw) ** 2 + ((y - ys) / (yt - ys)) ** 2 > 1):
                break
            t += .002
        k = 1.9
        p, q, nx, ny = (dx * r0, cy + dy * r0), (dx * t, cy + dy * t), -dy, dx
        o = [(p[0] - nx * w / 2, p[1] - ny * w / 2), (q[0] - nx * w * k / 2, q[1] - ny * w * k / 2), (q[0] + nx * w * k / 2, q[1] + ny * w * k / 2), (p[0] + nx * w / 2, p[1] + ny * w / 2)]
        m.prism([(cx + u, v) for u, v in o], h, mat, z=z + h / 2 - .002, axis="z", bev=.0015)


def reel(m, y0, R, h, mat, wood=IVORY, n=14):
    """A cotton reel that stands on y0"""
    m.lathe(0, y0, 0, [(R, 0), (R, h * .10), (R * .72, h * .2)], wood, n=n)
    m.lathe(0, y0, 0, [(R * .74, h * .16), (R * .86, h * .3), (R * .9, h * .5), (R * .86, h * .7), (R * .74, h * .84)], mat, n=n)
    m.lathe(0, y0, 0, [(R * .72, h * .8), (R, h * .9), (R, h), (R * .3, h)], wood, n=n)
    m.lathe(0, y0, 0, [(R * .3, h), (0, h - .002)], HOLE, n=8)


@fused("gramophone+treadle", muzzle=[.1, -.02, .3], R=dict(p=[-.115, -.05, .02]), L=dict(p=[.13, -.145, .06]), mag=[.17, .24, .02], off=[.25, .28, .04], act=[-.115, -.05, .02],
       junk=[[.225, .06, .0], [.235, -.09, -.03], [.1, .1, -.1]], flash=dict(kind="spit", col="#ffe9a0", size=.34), line="#ff5a6a",
       fx=[dict(kind="glow", at=[.1, -.01, .18], when="always", col="#c8ff9a", n=2), dict(kind="spark", at=[.1, -.09, .22], when="fire", col="#ffe9b0", n=3)])
def factory_radio(g):
    b = g.body
    cx, zf = .1, .105
    # plinth in two steps, reaching forward as the bed the cloth runs over
    for hw, y0, h, z0, z1, mt in ((.140, -.135, .016, -.115, .125, OXBLOOD), (.131, -.119, .014, -.107, .117, IVORY)):
        o = [(cx + u * 1., z) for u, z in ((-hw + .02, z0), (hw - .02, z0), (hw, z0 + .02), (hw, z1), (-hw, z1), (-hw, z0 + .02))]
        b.prism(o, h, mt, y=y0, axis="y", bev=.004)
    cabinet(b, cx, .122, -.106, .07, .235, zf, -.095, .105, AMBER)
    # a rolled edge round the face, and speed lines round the foot
    strap(b, [(cx + x, y, zf - .014) for x, y in arch(.1225, -.106, .07, .2355, 9)], .013, .009, OXBLOOD, side=Z, k=6)
    for k in range(3):
        y = -.088 + k * .015
        b.tube([(cx + s_ * u, y, z) for s_, u, z in [(-1, .1225, zf - .02), (-1, .1235, .0), (-1, .1205, -.07), (-1, .108, -.0935), (1, .108, -.0935), (1, .1205, -.07), (1, .1235, .0), (1, .1225, zf - .02)]], .0036, IVORY, n=4)
    # rim, cloth and slats
    rim = arch(.106, -.01, .068, .217, 9)
    strap(b, [(cx + x, y, zf + .003) for x, y in rim], .012, .012, IVORY, side=Z, k=6)
    b.prism([(cx + x, y) for x, y in arch(.104, -.012, .068, .214, 8)], .004, WEAVE, z=zf + .0005, axis="z", bev=0)
    sunburst(b, cx, -.004, zf + .003, .05, .101, -.01, .068, .211, 7, OXBLOOD)
    b.box(cx, -.022, zf + .004, .236, .012, .014, IVORY, bev=.003)
    # ribs that run over the back like the lines of a fast train
    for k in (-1, 0, 1):
        pts, cy_, yt = [], (-.106 + .07) / 2, .235
        for i in range(8):
            y = .0 + yt * sin(PI / 2 * i / 7)
            q = max(0, (y - .07 * .6 + .106 * .4) / (yt - .07 * .6 + .106 * .4))
            pts.append((cx + k * .034 * (1 - .35 * q), cy_ + (y - cy_) * (1 - .034 / (yt - cy_)) - abs(k) * .004 * q, -.0965 + .105 * q ** 1.7))
        pts += [(cx + k * .022, yt - u - abs(k) * .004, zf - .095 * d) for u, d in ((.015, .93), (.003, .75), (-.001, .45), (-.001, .2))]
        strap(b, [(cx + k * .034, -.1, -.0965)] + pts, .009, .007, OXBLOOD, k=6)
    # dial
    with b.at(cx, -.004, zf + .004, rx=PI / 2):
        b.lathe(0, 0, 0, [(.056, 0), (.056, .010), (.051, .015), (.045, .012)], GOLD, n=26)
        b.lathe(0, 0, 0, [(.046, .009), (0, .010)], DIAL, n=24)
    for i in range(13):
        a = math.radians(-120 + 20 * i)
        q = .0305 if i % 3 == 0 else .034
        b.beam((cx + q * sin(a), -.004 + q * cos(a), zf + .0145), (cx + .0405 * sin(a), -.004 + .0405 * cos(a), zf + .0145), .0028 if i % 3 == 0 else .0016, .001, INK, bev=0)
    nd = g.part("pointer", (cx, -.004, zf + .0165), dict(kind="tick", axis="z", angle=.75, time=1.7, also=dict(kind="swing", axis="z", angle=.5, time=.1)))
    nd.prism([(-.003, -.012), (.003, -.012), (.0008, .037), (-.0008, .037)], .0016, THREAD, axis="z", bev=0)
    nd.lathe(0, 0, -.001, [(.008, 0), (.007, .004), (0, .005)], GOLD, n=12, axis="z")
    # tuning eye and knobs
    with b.at(cx, .083, zf + .012, rx=PI / 2):
        b.lathe(0, 0, 0, [(.017, -.006), (.017, .004), (.012, .007), (.011, .005)], GOLD, n=14)
        b.lathe(0, 0, 0, [(.0115, .004), (0, .007)], EYE, n=12)
    for s in (-1, 1):
        with b.at(cx + s * .084, -.064, zf, rx=PI / 2):
            b.lathe(0, 0, 0, [(.030, -.002), (.030, .003)], GOLD, n=16)
            b.lathe(0, 0, 0, [(.026, .002), (.024, .020), (.020, .024), (.011, .022), (0, .021)], OXBLOOD if s < 0 else IVORY, n=16)
            b.box(0, .0215, .012, .003, .002, .012, IVORY if s < 0 else OXBLOOD, bev=0)
    # the nose that carries the needle, and the bed under it
    zn = .185
    cast(b, GOLD, lambda t: (t.rod((cx, -.052, zf - .004), (cx, -.046, zn), .015, GOLD, 12, r2=.013), t.cyl(cx, -.066, zn, .0155, .04, GOLD, n=14), t.ball(cx, -.028, zn, .0155, GOLD, sub=2), t.cyl(cx, -.058, zf - .005, .026, .012, GOLD, n=16, axis="z")), voxel=.0035, tris=560)
    b.rod((cx + .012, -.046, zn), (cx + .024, -.046, zn), .006, IVORY, 8)
    b.prism(line([(cx - .07, .11), (cx - .066, .19), (cx - .045, .238), (cx, .25), (cx + .045, .238), (cx + .066, .19), (cx + .07, .11)], 2), .012, OXBLOOD, y=-.132, axis="y", bev=.003)
    b.box(cx, -.121, zn, .034, .002, .034, STEEL, bev=0)
    # linen with the tune stitched on it, out over the edge
    path = curve([(cx, -.112, zf - .01), (cx, -.1165, .15), (cx, -.1165, .215), (cx, -.121, .254), (cx, -.15, .276), (cx, -.185, .27), (cx, -.205, .284)], 4)
    ribbon(b, path, .078, .003, LINEN)
    wave = []
    for i in range(35):
        t = i / 34 * (len(path) - 1)
        k = min(len(path) - 2, int(t))
        p, q = Vector(path[k]), Vector(path[k + 1])
        d = (q - p).normalized()
        up = Vector((0, d.z, -d.y))
        wave.append(tuple(p.lerp(q, t - k) + up * .0026 + X * (.026 * sin(i * 1.55) * (.35 + .65 * abs(sin(i * .37))))))
    b.tube(wave, .0021, THREAD, n=3)
    for s in (-1, 1):
        b.tube([tuple(Vector(p) + X * s * .034 + Vector((0, .001, .001))) for p in path], .0014, AMBER, n=3)
    n2 = g.part("needle", (cx, -.066, zn), dict(kind="slide", by=[0, -.022, 0], back=.05, also=dict(kind="beat", size=.02)))
    n2.cyl(0, -.016, 0, .0075, .024, STEEL, n=10)
    n2.cyl(0, -.034, 0, .0014, .02, STEEL, n=6, r2=.003)
    n2.box(.009, -.014, 0, .012, .006, .006, GOLD, bev=.001)
    for s in (-1, 1):  # presser foot
        b.tube(curve([(cx + .014, -.066, zn - .006), (cx + s * .008 + .003, -.098, zn), (cx + s * .008, -.112, zn + .002), (cx + s * .008, -.112, zn + .024)], 3), .003, STEEL, n=5)
    # the thread, from its reel over the front to the needle
    rl = (cx + .052, .188, .045)
    b.tube(curve([(rl[0] - .012, rl[1] + .04, rl[2] + .008), (cx + .02, .238, .09), (cx + .006, .19, .13), (cx + .004, .05, .134), (cx + .003, -.02, .16), (cx + .002, -.03, zn + .018), (cx + .001, -.075, zn + .011), (cx, -.105, zn + .002)], 4), .0016, THREAD, n=4)
    b.torus(cx + .016, .2355, .092, .006, .0018, GOLD, n=8, k=4, axis="z")
    b.cyl(rl[0], rl[1] - .022, rl[2], .022, .02, GOLD_D, n=14, bev=.002)
    rr = g.part("reel", rl, dict(kind="spin", axis="y", idle=.1, fire=2.2))
    reel(rr, 0, .025, .056, THREAD)
    rr.cyl(0, .05, 0, .004, .014, GOLD, n=8)
    # wire loop aerial on a swivel
    b.lathe(cx - .012, .222, .035, [(.018, 0), (.016, .012), (.009, .018), (0, .02)], GOLD, n=14)
    ae = g.part("aerial", (cx - .012, .24, .035), dict(kind="tick", axis="y", angle=.22, time=2.6))
    ae.cyl(0, -.004, 0, .005, .018, GOLD, n=8)
    ae.torus(0, .066, 0, .056, .0055, OXBLOOD, n=24, k=6, axis="x")
    for k in (-1, 1):
        ae.torus(k * .007, .066, 0, .0495, .0022, COPPER, n=22, k=4, axis="x")
    ae.rod((0, .012, 0), (0, .12, 0), .003, IVORY, 6)
    ae.rod((0, .066, -.053), (0, .066, .053), .003, IVORY, 6)
    ae.ball(0, .128, 0, .008, GOLD, sub=1)
    # the hand wheel tunes it
    wx = cx - .122
    disc(b, (wx + .004, .062, -.012), (-1, 0, 0), [(.03, 0), (.028, .008), (.014, .012), (.012, .022)], GOLD, n=16)
    w = g.part("wheel", (wx - .02, .062, -.012), dict(kind="spin", axis="x", idle=.12, fire=1.6))
    w.torus(0, 0, 0, .056, .0088, IVORY, n=24, k=7, axis="x")
    w.torus(-.007, 0, 0, .056, .003, GOLD, n=24, k=4, axis="x")
    disc(w, (.004, 0, 0), (-1, 0, 0), [(.015, 0), (.015, .009), (.009, .014), (0, .015)], GOLD, n=12)
    for i in range(5):
        a = i * 2 * PI / 5
        w.tube(curve([(0, .012 * cos(a), .012 * sin(a)), (0, .034 * cos(a + .22), .034 * sin(a + .22)), (0, .052 * cos(a), .052 * sin(a))], 2), .0042, IVORY, n=5)
    disc(w, (-.006, .040, .040), (-1, 0, 0), [(.006, 0), (.0085, .010), (.007, .02), (0, .022)], OXBLOOD, n=8)
    # the right hand holds a big reel on a brass bow
    b.tube(curve([(wx + .004, -.09, .02), (-.09, -.119, .02), (-.115, -.112, .02), (-.115, -.1, .02)], 4), .007, GOLD, n=8)
    b.tube(curve([(-.115, -.0, .02), (-.114, .012, .02), (-.085, .013, .02), (wx + .004, -.005, .02)], 4), .007, GOLD, n=8)
    with b.at(-.115, -.103, .02):
        reel(b, 0, .023, .106, OXBLOOD, n=14)
        for k in range(5):
            b.torus(0, .034 + k * .0095, 0, .0202, .0018, THREAD, n=12, k=3)
    # back: a pierced panel with the valves alight behind it
    b.box(cx, -.09, -.099, .15, .062, .008, OXBLOOD, bev=.003)
    for i in range(5):
        b.box(cx - .052 + i * .026, -.08, -.1035, .012, .042, .002, VALVE if i % 2 == 0 else HOLE, bev=0)
    for sx in (-1, 1):
        for sy in (-.084, -.034):
            screw(b, (cx + sx * .07, sy, -.103), (0, 0, -1), .0045)
    b.lathe(cx, -.146, .02, [(0, 0), (.05, 0), (.075, .006), (.08, .012)], GOLD_D, n=16)

    # ---- the set that is left standing in the street: a smaller wireless on iron legs
    IR = M("4a3036", .5, .3, edge="c98a90")
    t = g.loose("x_treadle")
    t.prism(line([(-.2, -.40), (.2, -.40), (.235, -.36), (.235, .36), (.2, .43), (-.2, .43), (-.235, .36), (-.235, -.36)], 1), .05, OXBLOOD, y=.655, axis="y", bev=.012)
    t.box(0, .60, 0, .37, .06, .70, AMBER, bev=0)
    t.box(0, .612, .352, .30, .036, .012, IVORY, bev=0)
    for z in (-.3, .3):
        for q in (-1, 1):
            t.tube(curve([(q * .16, .61, z), (q * .21, .48, z), (q * .12, .34, z), (q * .15, .18, z), (q * .25, .03, z * 1.1)], 2), .02, IR, n=5)
            t.ball(q * .25, .03, z * 1.1, .034, GOLD, sub=1)
            t.torus(q * .06, .43, z, .058, .012, IR, n=9, k=3, axis="z")
        t.rod((-.14, .28, z), (.14, .28, z), .014, IR, 4)
    t.rod((0, .28, -.3), (0, .28, .3), .014, IR, 4)
    with t.at(0, .13, .03, rx=.2):
        t.box(0, 0, 0, .30, .022, .26, GOLD, bev=.006)
        for k in range(4):
            t.box(-.09 + k * .06, .02, 0, .022, .008, .22, OXBLOOD, bev=0)
    t.rod((0, .14, -.12), (0, .28, -.12), .012, IR, 6)
    t.torus(-.19, .34, -.13, .155, .017, IVORY, n=16, k=4, axis="x")
    disc(t, (-.17, .34, -.13), (-1, 0, 0), [(.035, 0), (.035, .03), (0, .036)], GOLD, n=10)
    for i in range(5):
        a = i * 2 * PI / 5
        t.rod((-.19, .34, -.13), (-.19, .34 + .15 * cos(a), -.13 + .15 * sin(a)), .010, IVORY, 4)
    ribbon(t, curve([(0, .708, .30), (0, .71, .40), (0, .68, .455), (0, .56, .46), (0, .44, .49), (0, .37, .47)], 2), .13, .006, LINEN)
    t.tube([(.045 * (1 if i % 2 else -1), y, z) for i, (y, z) in enumerate(((.70, .447), (.67, .467), (.63, .468), (.59, .468), (.55, .470), (.51, .478), (.47, .490), (.43, .495), (.39, .483)))], .005, THREAD, n=3)
    t.lathe(0, .70, 0, [(.12, 0), (.12, .02), (.1, .032), (0, .034)], GOLD, n=10)

    h = g.loose("x_tread_head")
    h.prism([(-.15, -.27), (.15, -.27), (.165, -.24), (.165, .17), (.1, .30), (-.1, .30), (-.165, .17), (-.165, -.24)], .035, OXBLOOD, y=0, axis="y", bev=.008)
    cabinet(h, 0, .14, .035, .20, .40, .14, -.25, .12, AMBER, n=7, st=((.014, 0), (0, .06), (0, .45), (.008, .8), (.04, 1.)))
    strap(h, [(x, y, .145) for x, y in arch(.122, .13, .20, .378, 7)], .018, .016, IVORY, side=Z, k=5)
    h.prism(arch(.118, .13, .20, .372, 6), .006, WEAVE, z=.142, axis="z", bev=0)
    sunburst(h, 0, .15, .146, .05, .112, .13, .20, .366, 5, OXBLOOD, w=.012, h=.012)
    with h.at(0, .15, .146, rx=PI / 2):
        h.lathe(0, 0, 0, [(.066, 0), (.066, .014), (.056, .018)], GOLD, n=18)
        h.lathe(0, 0, 0, [(.057, .014), (0, .016)], DIAL, n=16)
        h.box(0, .016, -.018, .008, .003, .046, THREAD, bev=0)
    for q in (-1, 1):
        with h.at(q * .1, .075, .14, rx=PI / 2):
            h.lathe(0, 0, 0, [(.028, 0), (.024, .026), (0, .028)], IVORY if q > 0 else OXBLOOD, n=10)
    h.rod((0, .10, .14), (0, .105, .243), .022, GOLD, 8)
    h.lathe(0, .068, .243, [(.024, 0), (.024, .06), (.012, .072), (0, .074)], GOLD, n=10)
    with h.at(.055, .372, .06):
        h.cyl(0, 0, 0, .033, .02, GOLD_D, n=10)
        reel(h, .02, .036, .075, THREAD, n=9)
    h.torus(-.03, .50, .03, .085, .010, OXBLOOD, n=18, k=5, axis="x")
    h.torus(-.03, .50, .03, .070, .005, COPPER, n=16, k=3, axis="x")
    h.rod((-.03, .37, .03), (-.03, .58, .03), .008, GOLD, 6)
    h.rod((0, .285, -.16), (0, .285, -.315), .02, GOLD, 8)
    disc(h, (0, .285, -.20), (0, 0, -1), [(.05, 0), (.045, .03), (.02, .04)], GOLD, n=12)

    w = g.loose("x_tread_wheel")
    w.torus(0, 0, 0, .112, .017, IVORY, n=22, k=6, axis="z")
    w.torus(0, 0, -.015, .112, .006, GOLD, n=22, k=3, axis="z")
    w.lathe(0, 0, -.03, [(0, 0), (.028, .004), (.03, .05), (0, .05)], GOLD, n=10, axis="z")
    for i in range(5):
        a = i * 2 * PI / 5
        w.rod((0, 0, 0), (.105 * cos(a), .105 * sin(a), 0), .009, IVORY, 5)
    w.lathe(.08, 0, -.075, [(0, 0), (.016, .005), (.013, .06), (0, .06)], OXBLOOD, n=8, axis="z")

    q = g.loose("x_tread_needle")
    with q.at(0, -.19, 0, s=1.5):
        q.cyl(0, .115, 0, .011, .06, STEEL, n=8)
        q.cyl(0, .055, 0, .0018, .062, STEEL.but(glow=.3), n=5, r2=.0065)
        q.box(.004, .108, 0, .03, .014, .02, GOLD, bev=.003)
        q.tube([(.012, .15, .012), (.006, .10, .012), (0, .06, .003)], .0025, THREAD, n=3)


# ================================================================ Long Solo: a bass clarinet as long as a mountain horn, a follow spot on its back
EBONY = M("2c2a3c", .26, .08, edge="8a86b0", vary=.06)
SILVER = M("cdd3da", .28, .5, edge="ffffff", vary=.03)
SILVER_D = M("8b93a2", .36, .5, edge="d5dbe6")
ROSE = M("e0407c", .34, .05, edge="ffb0cc")
ROSE_D = M("8e1d4c", .5, 0, edge="e07aa4")
WARM = M("ffd98a", .4, 0, glow=1)
WARM_2 = M("fff2c8", .4, 0, glow=1)
HOT = M("ff7a3c", .45, .2, glow=.35)
LITLEAF = M("ffe0a4", .4, .2, glow=.28)
REED = M("ecd29a", .5, 0)


def bore(m, path, rad, mat, n=16, inside=False, x=0., soft=60, cap0=False, cap1=False):
    """A round tube in the middle plane along [(z, y)...], open at both ends. rad: a number for every point. inside: seen from within"""
    N = len(path)
    vs, fs = [], []
    for i, (z, y) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(N - 1, i + 1)]
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        q = rad[i] if isinstance(rad, list) else rad(i / (N - 1))
        for k in range(n):
            u, w = q * cos(2 * PI * k / n), q * sin(2 * PI * k / n)
            vs.append((x + u, y + d.x * w, z - d.y * w))
    for i in range(N - 1):
        for k in range(n):
            j = (k + 1) % n
            f = (i * n + k, i * n + j, i * n + n + j, i * n + n + k)
            fs.append(f[::-1] if inside else f)
    if cap0:
        fs.append(tuple(range(n))[::-1])
    if cap1:
        fs.append(tuple(range((N - 1) * n, N * n)))
    m.faces(vs, fs, mat, soft=soft)


@fused("gramophone+spiker", muzzle=[.06, .1, .74], R=dict(p=[.056, .024, .0], n=[.9, -.2, .1], d=[0, -.62, .78]), L=dict(p=[.06, -.052, .235]), mag=[.1, .2, .2], off=[.2, .16, .16], act=[.06, .155, .075], turn=.03,
       junk=[[.095, -.012, .13], [.06, -.12, .5], [.105, -.06, .33]], flash=dict(kind="ring", col="#ffd98a", size=.5), line="#ffd98a",
       fx=[dict(kind="glow", at=[.06, .15, .31], when="always", col="#ffe0a0", n=3), dict(kind="spark", at=[.06, .1, .74], when="fire", col="#ffe0a0", n=5), dict(kind="steam", at=[.06, .23, .17], when="hot", col="#e8e0f0", n=2)])
def long_solo(g):
    b = g.body
    ox = .06
    p0, p1 = Vector((-.10, .062)), Vector((.47, -.108))
    ax = (p1 - p0).normalized()
    nx = Vector((-ax.y, ax.x))  # up from the tube

    def on(s, up=0., x=0.):
        """A place s meters along the tube, up above its middle"""
        q = p0 + ax * s + nx * up
        return (ox + x, q.y, q.x)
    LEN = (p1 - p0).length
    wide = keys((0, .0185), (.5, .022), (1, .030))
    # ebony tube
    pts = [tuple(p0 + ax * LEN * i / 4) for i in range(5)]
    bore(b, pts, wide, EBONY, n=16, x=ox)
    # the bow and the wide bell
    bow = line([(p1.x - .01, p1.y + .003), (.55, -.122), (.615, -.095), (.645, -.03), (.664, .03), (.70, .09), (.735, .125)], 3)
    N = len(bow) - 1
    flare = keys((0, .031), (.45, .036), (.68, .046), (.85, .068), (1, .112))
    R_ = [flare(i / N) for i in range(N + 1)]
    bore(b, bow, R_, EBONY, n=22, x=ox)
    k0 = int(N * .62)
    bore(b, bow[k0:], [q - .004 for q in R_[k0:]], ROSE, n=22, x=ox, inside=True)
    d = (Vector(bow[-1]) - Vector(bow[-2])).normalized()
    with aim(b, (ox, bow[-1][1], bow[-1][0]), (ox, bow[-1][1] + d.y, bow[-1][0] + d.x)):
        b.torus(0, 0, 0, .1115, .0062, SILVER, n=24, k=5)
    with aim(b, (ox, bow[k0][1], bow[k0][0]), (ox, bow[k0 + 1][1], bow[k0 + 1][0])):
        b.cyl(0, .0, 0, R_[k0] - .005, .002, HOLE, n=18)
    for i in range(6):  # silver leaves up the outside of the bell
        a = 2 * PI * (i + .5) / 6
        L_ = []
        for j in range(int(N * .55), N):
            z, y = bow[j]
            q, w = bow[max(0, j - 1)], bow[min(N, j + 1)]
            e = Vector((w[0] - q[0], w[1] - q[1])).normalized()
            u, v = (R_[j] + .001) * cos(a), (R_[j] + .001) * sin(a)
            L_.append((ox + u, y + e.x * v, z - e.y * v))
        n_ = len(L_)
        b.tube(L_, .0036, SILVER, n=4, r2=.0018)

    def ferrule(s, r, w=.022, rings=2):
        with aim(b, on(s - w / 2), on(s + w / 2)):
            b.lathe(0, 0, 0, [(r - .004, 0), (r + .003, .001), (r + .003, w - .001), (r - .004, w)], SILVER, n=16)
            for t in ([0, w] if rings == 2 else [w / 2]):
                b.torus(0, t, 0, r + .002, .0034, SILVER, n=14, k=4)
    ferrule(.006, .0195, .018)
    ferrule(.20, wide(.33), .02)
    ferrule(LEN - .004, .031, .028)
    # silver crook, cork and mouthpiece
    cr = line([(p0.x + .008, p0.y - .002), (-.118, .072), (-.137, .105), (-.128, .143), (-.105, .163), (-.112, .19)][:5], 4)
    bore(b, cr, lambda t: .0155 - .0045 * t, SILVER, n=12, x=ox)
    e0, e1 = Vector(cr[-1]), Vector((-.094, .172))
    dd = (e1 - e0).normalized()
    with aim(b, (ox, e0.y, e0.x), (ox, e0.y + dd.y, e0.x + dd.x)):
        b.lathe(0, 0, 0, [(.0145, -.004), (.0145, .006), (.0125, .008), (.0125, .018), (0, .018)], REED, n=12)
    # keywork: two rods on little posts and cups over the holes
    for x, up, s0, s1 in ((-.012, .026, .23, .50), (-.022, .017, .05, .29), (.018, .023, .06, .48)):
        b.rod(on(s0, up + wide(s0 / LEN) - .0185, x), on(s1, up + wide(s1 / LEN) - .0185, x * 1.12), .0032, SILVER, 6)
        for k in range(3):
            s_ = s0 + (s1 - s0) * k / 2
            h = up + wide(s_ / LEN) - .0185
            b.rod(on(s_, h - .012, x * .8), on(s_, h + .001, x), .0036, SILVER_D, 5)
            b.ball(*on(s_, h, x), .0052, SILVER, sub=1)

    def cup(m, s, a, r=.012, base=(0, 0, 0), arm=0):
        """A padded cup over a hole, a: how far round from the top toward the right side"""
        w = wide(min(1, s / LEN))
        o = Vector((-sin(a), nx.y * cos(a), nx.x * cos(a)))
        c = Vector(on(s)) + o * (w + .004) - Vector(base)
        with aim(m, c, c + o):
            m.lathe(0, 0, 0, [(r * .8, -.003), (r, 0), (r, .003), (r * .7, .0055), (0, .006)], SILVER, n=10)
            m.ball(0, .0065, 0, r * .33, EBONY, sub=1)
        if arm:
            q = Vector(on(s + arm)) + o * (w + .009) - Vector(base)
            m.rod(c + o * .003, q, .0026, SILVER, 5)
    for s, a in ((.25, .55), (.32, .55), (.435, .5)):
        cup(b, s, a, .013, arm=.026)
    for s in (.09, .125, .16):
        cup(b, s, 1.25, .0095, arm=.016)
    kp = g.part("keys", on(.40, .03, -.012), dict(kind="swing", axis="x", angle=-.07, time=.1))
    for s, r_ in ((.355, .0145), (.395, .0145), (.468, .017)):
        cup(kp, s, .55, r_, base=on(.40, .03, -.012), arm=-.024 if s < .46 else -.03)
    # a glowing spring drives the hammer ring
    s0 = .515
    with aim(b, on(s0), on(LEN)):
        spring(b, .0385, .0048, .058, 4.5, HOT, seg=11, n=4)
    hm = g.part("hammer", on(s0 - .012), dict(kind="slide", by=[0, ax.y * .04, ax.x * .04], back=.22))
    dv = Vector((0, ax.y, ax.x))
    with aim(hm, -dv * .008, dv * .008):
        hm.lathe(0, 0, 0, [(.029, 0), (.041, .001), (.043, .004), (.043, .013), (.041, .016), (.029, .017)], SILVER, n=20)
        for k in range(4):
            a = k * PI / 2 + PI / 4
            hm.ball(.043 * cos(a), .0085, .043 * sin(a), .006, ROSE, sub=1)
    # the follow spot on its fork
    lc = Vector((ox, .155, .175))
    b.lathe(lc.x, .012, lc.z, [(.018, -.012), (.018, .006), (.012, .012), (.009, .03)], SILVER, n=12)
    strap(b, curve([(ox - .066, .158, lc.z), (ox - .067, .1, lc.z), (ox - .04, .058, lc.z), (ox, .046, lc.z), (ox + .04, .058, lc.z), (ox + .067, .1, lc.z), (ox + .066, .158, lc.z)], 4), .017, .0055, SILVER, side=Z, k=6)
    for q in (-1, 1):
        disc(b, (ox + q * .056, .155, lc.z), (q, 0, 0), [(.012, 0), (.012, .014), (.015, .015), (.015, .021), (.006, .024), (0, .024)], ROSE, n=12)
    lm = g.part("lamp", tuple(lc), dict(kind="swing", axis="x", angle=-.09, time=.3, also=dict(kind="tick", axis="y", angle=.05, time=2.2)))
    with lm.at(rx=.10):
        # housing: a deep round pan, a stepped rear dome and a cooling hat
        lm.lathe(0, 0, 0, [(0, -.088), (.022, -.086), (.036, -.074), (.041, -.062), (.050, -.060), (.0545, -.052), (.0555, .05), (.060, .053), (.060, .066), (.054, .068), (.052, .060), (.051, .045), (0, .045)], EBONY, n=20, axis="z", soft=40)
        for z in (-.046, .040):
            lm.torus(0, 0, z, .0555, .0036, SILVER, n=20, k=4, axis="z")
        lm.torus(0, 0, .0655, .0575, .0042, SILVER, n=20, k=4, axis="z")
        for rr, z, mt in ((.0515, .047, WARM), (.040, .051, WARM_2), (.028, .055, WARM), (.016, .060, WARM_2)):  # stepped lens
            lm.lathe(0, 0, 0, [(rr, z - .006), (rr, z), (rr - .010, z + .002), (0, z + .002)], mt, n=16, axis="z", soft=30)
        for k in range(4):  # cooling slots
            for q in (-1, 1):
                with lm.at(rz=q * .62):
                    lm.box(0, .054, -.034 + k * .017, .030, .004, .008, SILVER_D, bev=.001)
        lm.cyl(0, .05, -.006, .022, .016, EBONY, n=14)
        lm.lathe(0, .064, -.006, [(.022, 0), (.031, .002), (.031, .006), (.014, .016), (0, .018)], SILVER, n=14)
        # barn doors
        for i, (w0, w1, h, op) in enumerate(((.086, .118, .052, .85), (.074, .096, .044, .80), (.086, .118, .052, .55), (.074, .096, .044, .80))):
            with lm.at(rz=i * PI / 2):
                with lm.at(0, .060, .068, rx=PI / 2 - op):
                    lm.prism([(-w0 / 2, 0), (w0 / 2, 0), (w1 / 2, h), (-w1 / 2, h)], .003, EBONY, axis="z", bev=.001)
                    lm.prism([(-w0 / 2 + .007, .006), (w0 / 2 - .007, .006), (w1 / 2 - .009, h - .007), (-w1 / 2 + .009, h - .007)], .0014, LITLEAF, z=-.0021, axis="z", bev=0)
                    lm.prism([(-w0 / 2 + .007, .006), (w0 / 2 - .007, .006), (w1 / 2 - .009, h - .007), (-w1 / 2 + .009, h - .007)], .0014, SILVER_D, z=.0021, axis="z", bev=0)
                lm.cyl(-w0 / 2, .060, .068, .0042, w0, SILVER, n=6, axis="x")
    # the big key that winds it
    ky = g.part("key", (ox, .155 + .0085, .175 - .083), dict(kind="spin", axis="z", idle=0, fire=.7))
    ky.cyl(0, 0, -.032, .0062, .034, SILVER, n=8, axis="z")
    for q in (-1, 1):
        ky.torus(q * .0215, 0, -.036, .0165, .0052, ROSE, n=12, k=5, axis="z")
    ky.ball(0, 0, -.036, .0085, SILVER, sub=1)
    # cloth cable from the lamp down to the tube
    b.tube(curve([(ox + .02, .105, .10), (ox + .036, .07, .075), (ox + .034, .04, .06), (ox + .012, .03, .075)], 5), .0045, ROSE_D, n=6)
    # two legs that end in rail spikes
    lg = g.part("legs", on(LEN - .055, -.03), dict(kind="swing", axis="x", angle=.16, time=.35))
    lg.cyl(-.024, 0, 0, .009, .048, SILVER, n=10, axis="x")
    for q in (-1, 1):
        a, c = Vector((q * .02, -.004, 0)), Vector((q * .085, -.175, .035))
        with aim(lg, a, c) as l:
            lg.lathe(0, 0, 0, [(.007, 0), (.0095, .01), (.0075, .02), (.0105, .055), (.0068, .108)], EBONY, n=8)
            lg.lathe(0, .106, 0, [(.0095, 0), (.0115, .003), (.0115, .010), (.0085, .013)], SILVER, n=10)
            lg.box(0, .118, 0, .012, l - .118 - .014, .012, SILVER, bev=.002)
            lg.cyl(0, l - .015, 0, .0078, .03, SILVER, n=4, r2=.0008, rot=PI / 4)

    q = g.loose("x_spike")
    q.box(0, -.032, -.04, .064, .064, .42, SILVER, bev=.008)
    q.cyl(0, 0, .17, .0445, .16, SILVER, n=4, r2=.001, axis="z", rot=PI / 4)
    q.lathe(0, 0, -.30, [(0, -.012), (.03, -.01), (.046, .004), (.05, .02), (.04, .034), (.034, .05)], SILVER, n=14, axis="z")
    q.lathe(0, 0, -.25, [(.034, 0), (.042, .04), (.046, .12), (.05, .20)], EBONY, n=14, axis="z")
    for z in (-.245, -.055):
        q.torus(0, 0, z, .044 if z < -.1 else .05, .010, ROSE, n=14, k=5, axis="z")
    for z in (-.20, -.15, -.10):
        disc(q, (-.044, 0, z), (-1, 0, 0), [(.014, -.006), (.014, .006), (0, .008)], SILVER, n=8)
    q.box(0, -.026, .03, .067, .052, .012, WARM, bev=0)
    q.box(0, -.026, .09, .067, .052, .012, WARM, bev=0)


# ================================================================ Slow Dance: a mirror ball on a swan-necked tone arm over a record that melts like tar
LILAC_L = M("a98be0", .26, .05, edge="e6d8ff", vary=.04)
LILAC_D = M("5f449c", .32, .05, edge="b49bea")
SHELLAC = M("1f1b26", .16, .12, edge="7a6a94", vary=.03)
SHEEN = M("6b5a86", .2, .2)
MIRROR = [M("dfe8f0", .12, .45, edge="ffffff"), M("a9c4e6", .14, .45), M("f3d6ec", .14, .4), M("fff0c4", .2, .1, glow=.75), M("8fa3bd", .14, .5)]
COAL = M("ff8a3c", .5, 0, glow=1)
GOWN = M("f0567c", .4, 0, edge="ffc0cf")
CHINA = M("fbf1e6", .28, 0, edge="ffffff")
TAILS = M("35508c", .35, 0, edge="a0b8ee")


def melt(a, t, R0=.128, front=1.):
    """The softened record. a: the way it faces, 0 is ahead. t: 0 at the label, 1 at the hanging edge. Gives (out, up)"""
    w = math.exp(-(((a + PI) % (2 * PI) - PI) / .46) ** 2) * front
    lob = .5 + .5 * sin(a * 5 + 1.1) * (1 - w)
    flat = R0 + .112 * w
    fall = .022 + .043 * lob ** 1.6 * (1 - w) + .022 * w
    bend = .024
    r0 = .045
    L = (flat - r0) + bend * PI / 2 + fall
    q = r0 + t * L
    sag = -.010 * w * max(0, (q - .10) / .14) ** 2
    if q < flat:
        return q, sag
    u = (q - flat) / bend
    if u < PI / 2:
        return flat + bend * sin(u), sag - bend * (1 - cos(u))
    e = q - flat - bend * PI / 2
    return flat + bend - .10 * e * (1 - w), sag - bend - e


def melted(m, c, mat, n=36, k=9, th=.0065, front=1., R0=.128):
    vs, fs = [], []
    T_ = [0, .3, .5, .62, .71, .79, .86, .93, 1.][:k]
    for side in (0, 1):
        for t in T_:
            for i in range(n):
                a = 2 * PI * i / n
                p = melt(a, t, R0, front)
                if side:
                    q0, q1 = melt(a, max(0, t - .03), R0, front), melt(a, min(1, t + .03), R0, front)
                    d = Vector((q1[0] - q0[0], q1[1] - q0[1])).normalized()
                    p = (p[0] + d.y * th, p[1] - d.x * th)
                vs.append((c[0] + p[0] * sin(a), c[1] + p[1], c[2] + p[0] * cos(a)))
    K = len(T_)
    for side in (0, 1):
        for j in range(K - 1):
            if side and j < 2:
                continue
            for i in range(n):
                q = (i + 1) % n
                f = (side * K * n + j * n + i, side * K * n + j * n + q, side * K * n + j * n + n + q, side * K * n + j * n + n + i)
                fs.append(f[::-1] if not side else f)
    for i in range(n):
        q = (i + 1) % n
        fs.append(((K - 1) * n + i, (2 * K - 1) * n + i, (2 * K - 1) * n + q, (K - 1) * n + q))
    m.faces(vs, fs, mat, soft=60)


def groove(m, c, t, mat, n=36, front=1., r=.0014, k=3, R0=.128):
    m.tube([(c[0] + p[0] * sin(a), c[1] + p[1] + .0004, c[2] + p[0] * cos(a)) for a in (2 * PI * i / n for i in range(n)) for p in (melt(a, t, R0, front),)], r, mat, n=k, closed=True)


def tear(m, x, y, z, L, r, mat, n=8):
    """A drop on its thread, hanging down from y"""
    m.lathe(x, y - L, z, [(0, -r * 1.1), (r * .72, -r * .7), (r, 0), (r * .8, r * .8), (r * .36, r * 2.2), (r * .3, L * .7), (r * .9, L)], mat, n=n)


@fused("gramophone+tarpot", muzzle=[.1, -.03, .31], R=dict(p=[-.115, -.05, .02]), L=dict(p=[.13, -.152, .04]), mag=[.17, .21, .06], off=[.25, .2, .1], act=[-.115, -.05, .02],
       junk=[[.225, -.1, -.03], [.1, -.1, -.125], [.13, .02, -.115]], flash=dict(kind="spit", col="#8a6ab8", size=.34), line="#c8a0ff",
       fx=[dict(kind="drip", at=[.1, -.09, .265], when="always", col="#241c30", n=2), dict(kind="glow", at=[.1, .18, .07], when="always", col="#e8dcff", n=2), dict(kind="ember", at=[.1, -.1, .15], when="fire", col="#ff9a4c", n=4)])
def slow_dance(g):
    b = g.body
    ox, oz = .1, .03
    top = -.034
    # the case: a round deco pedestal, stepped, with coals behind its slots
    b.lathe(ox, 0, oz, [(0, -.158), (.05, -.157), (.07, -.150), (.075, -.142), (.130, -.146), (.146, -.142), (.151, -.134), (.148, -.127), (.128, -.121)], LILAC_L, n=30, soft=40)
    b.torus(ox, -.121, oz, .130, .0045, GOLD, n=28, k=5)
    b.lathe(ox, 0, oz, [(.112, -.120), (.112, -.070)], LILAC_D, n=28)
    b.lathe(ox, 0, oz, [(.112, -.072), (.123, -.070), (.126, -.062), (.126, -.050), (.118, -.043), (.05, -.043)], LILAC_L, n=28, soft=40)
    b.torus(ox, -.0705, oz, .1215, .0036, GOLD, n=28, k=4)
    for i in range(12):
        with b.at(ox, 0, oz, ry=2 * PI * (i + .5) / 12):
            b.box(0, -.113, .1125, .026, .036, .003, COAL if i % 3 != 1 else HOT, bev=0)
            for q in (-1, 0, 1):
                b.box(q * .0135, -.116, .1145, .0045 if q else .003, .044, .006, GOLD, bev=0)
    # platter and what is left of the record
    b.lathe(ox, 0, oz, [(.118, -.044), (.122, -.042), (.122, top - .006), (.04, top - .006)], GOLD, n=24)
    c = (ox, top, oz)
    melted(b, c, SHELLAC)
    for q in (.066, .084, .102):
        b.torus(ox, top + .0004, oz, q, .0013, SHEEN, n=30, k=3)
    groove(b, c, .66, SHEEN, n=32)
    # drops that hang from its edge
    for a, L, q in ((1.02, .030, .0085), (2.27, .040, .0095), (3.52, .026, .008), (4.78, .036, .009), (5.72, .012, .006), (1.4, .012, .006)):
        p = melt(a, 1)
        tear(b, ox + (p[0] - .003) * sin(a), top + p[1] + .006, oz + (p[0] - .003) * cos(a), L, q, SHELLAC)
    p = melt(0, 1)
    tear(b, ox - .022, top + p[1] + .006, oz + p[0] - .012, .022, .007, SHELLAC)
    tear(b, ox + .024, top + p[1] + .006, oz + p[0] - .013, .030, .0075, SHELLAC)
    dr = g.part("drop", (ox, top + p[1] + .008, oz + p[0] - .003), dict(kind="slide", by=[0, -.035, .01], back=.5, also=dict(kind="beat", size=.09)))
    tear(dr, 0, 0, 0, .058, .0135, SHELLAC, n=10)
    # the arm: a swan's neck in gold from the back of the case
    b.lathe(ox, 0, oz - .118, [(.026, -.075), (.026, -.030), (.021, -.022), (.019, .0), (.0145, .006)], GOLD, n=16, soft=40)
    b.torus(ox, -.026, oz - .118, .0235, .004, LILAC_D, n=16, k=5)
    neck = curve([(ox, .0, oz - .118), (ox, .055, oz - .124), (ox, .130, oz - .142), (ox, .215, oz - .140), (ox, .280, oz - .098), (ox, .302, oz - .03), (ox, .290, oz + .03), (ox, .274, oz + .058)], 4)
    nn = len(neck) - 1
    bore(b, [(z, y) for _, y, z in neck], [.0145 - .0062 * i / nn for i in range(nn + 1)], GOLD, n=10, x=ox, cap1=True)
    b.tube(curve([(ox, .274, oz + .058), (ox, .264, oz + .083), (ox, .274, oz + .104), (ox, .292, oz + .102), (ox, .296, oz + .086), (ox, .286, oz + .082)], 3), .0078, GOLD, n=7, r2=.004)
    for i in (5, 9):
        with aim(b, neck[i], neck[i + 1]):
            b.torus(0, 0, 0, .0145 - .0062 * i / nn + .002, .0034, LILAC_L, n=12, k=5)
    # a counterweight like a pearl, and a stay that braces the neck
    b.rod((ox, .075, oz - .128), (ox, .067, oz - .163), .005, GOLD, 6)
    b.ball(ox, .066, oz - .17, .0155, CHINA, sub=2)
    # mirror ball
    by = .172
    m = g.part("ball", (ox, .268, oz + .062), dict(kind="spin", axis="y", idle=.16, fire=.7, also=dict(kind="lag", axis="x", angle=.2)))
    m.rod((0, .012, 0), (0, by - .254 + .07, 0), .0022, GOLD, 5)
    m.lathe(0, by - .254 + .062, 0, [(.017, -.004), (.015, .006), (.006, .010), (.005, .018), (0, .019)], GOLD, n=12)
    RB, nr, ns = .067, 9, 16
    for j in range(nr):
        for i in range(ns):
            a0, a1 = 2 * PI * (i + .04) / ns, 2 * PI * (i + .96) / ns
            e0, e1 = PI * (j + .05) / nr - PI / 2, PI * (j + .95) / nr - PI / 2
            P = [(RB * cos(e) * sin(a), by - .254 + RB * sin(e), RB * cos(e) * cos(a)) for a, e in ((a0, e0), (a1, e0), (a1, e1), (a0, e1))]
            m.faces(P, [(0, 1, 2, 3)], MIRROR[(i * 7 + j * 5 + i * j) % 11 % 5 if (i * 3 + j * 7) % 13 else 3], soft=1)
    m.ball(0, by - .254, 0, RB * .955, SILVER_D, sub=2)
    # the label turns, and two people dance on it with their shoes stuck fast
    d = g.part("dancers", (ox, top + .001, oz), dict(kind="spin", axis="y", idle=.09, fire=.5))
    d.lathe(0, 0, 0, [(.050, 0), (.050, .003), (.047, .005), (.030, .0055), (0, .006)], GOLD, n=24)
    d.lathe(0, 0, 0, [(.040, .0056), (.039, .0072), (0, .0078)], LILAC_L, n=20)
    d.ball(0, .004, .001, .022, SHELLAC, sub=2, s=(1.25, .34, .95), bump=.3)
    y0 = .008
    # she: a gown that swings out, one arm up
    with d.at(.0145, y0, 0, rz=.07, s=1.2):
        d.lathe(0, 0, 0, [(.020, 0), (.0225, .004), (.017, .018), (.0095, .034), (.0062, .043), (.0085, .055), (.007, .062), (.0028, .066), (.0028, .070)], GOWN, n=12)
        d.ball(0, .0765, 0, .0074, CHINA, sub=2)
        d.ball(.0035, .080, -.002, .0068, M("5a2e1c", .5, 0), sub=1)
        d.tube(curve([(.006, .061, .003), (.002, .058, .017), (-.012, .066, .027)], 3), .0026, CHINA, n=5)
        d.tube(curve([(.004, .061, -.005), (-.008, .062, -.010), (-.020, .064, -.006)], 3), .0026, CHINA, n=5)
    # he: tails and a white shirt front
    with d.at(-.0158, y0, 0, rz=-.05, s=1.2):
        for q in (-1, 1):
            d.rod((0, 0, q * .005), (.001, .036, q * .0036), .0042, TAILS, 6)
        d.lathe(0, .032, 0, [(.0075, 0), (.0075, .008), (.0098, .024), (.0085, .031), (.0034, .035), (.0032, .039)], TAILS, n=10)
        d.prism([(-.0105, .056), (-.004, .036), (.0, .018), (.004, .036)][::-1], .002, TAILS, x=-.0065, axis="x", bev=0)
        d.box(.0078, .046, 0, .003, .016, .007, CHINA, bev=0)
        d.ball(0, .0795, 0, .0078, CHINA, sub=2)
        d.ball(-.002, .083, 0, .0075, INK, sub=1)
        d.tube(curve([(.002, .063, .008), (.004, .060, .019), (.013, .066, .027)], 3), .003, TAILS, n=5)
        d.tube(curve([(.002, .062, -.008), (.013, .053, -.012), (.022, .050, -.006)], 3), .003, TAILS, n=5)
    # the right hand's grip: black, fluted, held between two gold curls
    P = curve([(ox - .138, -.136, .03), (-.05, -.135, .022), (-.095, -.124, .02), (-.115, -.098, .02), (-.115, -.05, .02), (-.115, -.004, .02), (-.098, .018, .02), (-.075, .010, .02), (-.078, -.006, .02)], 4)
    b.tube(P, .0075, GOLD, n=8)
    b.lathe(-.115, -.102, .02, [(.009, 0), (.0165, .003), (.0165, .008), (.013, .012), (.0155, .036), (.0165, .056), (.0135, .086), (.0165, .090), (.0165, .095), (.009, .098)], SHELLAC, n=12)
    for k in range(6):
        a = 2 * PI * k / 6
        b.rod((-.115 + .0148 * sin(a), -.085, .02 + .0148 * cos(a)), (-.115 + .0156 * sin(a), -.022, .02 + .0156 * cos(a)), .0022, LILAC_L, 4)
    b.torus(-.115, -.096, .02, .0165, .003, GOLD, n=12, k=4)
    b.torus(-.115, -.0095, .02, .0165, .003, GOLD, n=12, k=4)

    x = g.loose("x_tar")
    melted(x, (0, .05, -.02), SHELLAC, n=22, th=.012, front=.55, R0=.10)
    for t in (.25, .5):
        groove(x, (0, .05, -.02), t, SHEEN, n=20, front=.55, r=.003, R0=.10)
    x.lathe(0, .05, -.02, [(.058, 0), (.056, .006), (0, .008)], GOLD, n=14)
    x.lathe(0, .05, -.02, [(.030, .008), (0, .010)], LILAC_L, n=10)
    x.ball(0, .01, -.02, .085, SHELLAC, sub=2, s=(1, .45, 1), bump=.3)
    x.ball(.05, .0, -.19, .045, SHELLAC, sub=1, bump=.3)
    x.ball(-.03, .02, -.26, .026, SHELLAC, sub=1)
