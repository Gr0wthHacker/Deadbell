"""Six more bosses: Postmaster, Carousel (and its horses), Diver, Understudy, Signalman, Hush.
A part with tint=T(k) breaks off when the boss reaches stage k. A part with tint=AT(k) is only there at stage k. 0.95 and up is still cloth that takes a color from play."""
from cast_bosses import *  # noqa
from cast_bosses import person  # noqa
from cast import BUILD  # noqa
from hair import scalp

T = lambda k: k * .1
AT = lambda k: .5 + k * .1
PALE, GRN = "#b9c6b4", "#7dff2a"


def xf(c, n0, M, t=(0, 0, 0)):
    """turns and moves every part made since n0"""
    M = np.asarray(M)
    for p in c.parts[n0:]:
        p["v"] = p["v"] @ M.T + V(t, float)
        if p.get("n") is not None: p["n"] = p["n"] @ M.T


def noisy(col, f=9, a=.3, seed=1):
    k = hexc(col); a = a * .3; return lambda v: k * (1 - a / 2 + a * vnoise(v, f, seed))[:, None]


def parcel(c, p, s, rot, bind, col="#a77d4e", cord="#e8dcb8", label="#efe6c8", seal="#b0302a", cross=(0, 0), **kw):
    """a box in brown paper: folded ends, cord both ways with a knot, a label and a stamp"""
    n0 = len(c.parts); x, y, z = s; e = .004
    paper = lambda v: hexc(col) * (0.886 + 0.168 * vnoise(v, 6 / max(s), 2) + .1 * vnoise(v, 30, 4))[:, None]
    c.box([0, 0, 0], [x, y, z], paper, bind, bevel=.012, kind="cloth", crease=40, **kw)
    w = .012 + .02 * min(s); cx, cz = cross[0] * x, cross[1] * z
    q = lambda P: c.tube(P, [(w * .5, w * .32)] * len(P), cord, bind, seg=4, cap=(False, False), kind="cloth", crease=60, **kw)
    X, Y, Z = x / 2 + e, y / 2 + e, z / 2 + e
    q([[cx, -Y, -Z], [cx, Y, -Z], [cx, Y, Z], [cx, -Y, Z], [cx, -Y, -Z]]); q([[-X, -Y, cz], [-X, Y, cz], [X, Y, cz], [X, -Y, cz], [-X, -Y, cz]])
    for g in (1, -1): c.tube([[cx, Y, cz], [cx + g * w * 2.4, Y + w * 1.5, cz + w], [cx + g * w * 3.2, Y + .2 * w, cz + w * 2]], [(w * .5, w * .4), (w * .7, w * .5), (w * .2, w * .2)], cord, bind, seg=4, cap=(False, False), kind="cloth", **kw)
    lx = x * .26; c.box([cx + (x / 2 - cx) * .52, -y * .12, Z], [min(lx, x * .36), y * .4, .006], label, bind, bevel=0, kind="cloth", **kw)
    c.box([cx + (-x / 2 - cx) * .55, y * .22, Z], [x * .16, y * .22, .008], seal, bind, bevel=0, kind="cloth", **kw)
    xf(c, n0, rotm(*rot), p); return n0


def letter(c, p, s, rot, bind, col="#f2ead2", seal="#b0302a", bend=0.0, **kw):
    """an envelope: flap line and wax"""
    n0 = len(c.parts); x, y = s
    P = [[[x * u, y * v, bend * x * (u * u * 4 - .3)] for v in (-.5, .5)] for u in (-.5, 0, .5)]
    sheet(c, P, noisy(col, 12, .2), bind, .008, True, out=[0, 0, -5], **kw)
    for g in (1, -1): c.tube([[g * x * .48, y * .46, .006 + bend * x * .7], [0, -y * .04, .008 - bend * x * .3]], [(.005, .003)] * 2, "#a89a78", bind, seg=3, cap=(False, False), **kw)
    c.lathe([(y * .13, 0), (y * .13, .008), (.001, .014)], seal, bind, [0, -y * .04, .008 - bend * x * .3], (90, 0, 0), 6, rough=.3, kind="glass", **kw)
    xf(c, n0, rotm(*rot), p); return n0


def sack(c, p, r, h, rot, bind, col="#c9b382", band="#3f5f86", seed=1, seg=16, tied=True, squash=1.0, **kw):
    """a full mail sack: sits heavy, bulges, two woven bands, a tied neck"""
    n0 = len(c.parts); rs = np.random.RandomState(seed); ph = rs.rand(4) * 6
    prof = [(.0, .5), (.03, .82), (.2, 1.04), (.42, 1.05), (.62, .92), (.76, .66), (.84, .34), (.88, .26), (.92, .34), (1.0, .52)] if tied else [(.0, .5), (.03, .82), (.2, 1.04), (.42, 1.05), (.62, .97), (.82, .9), (.96, .86), (1.0, .9)]
    def fo(a, u):
        k = 1 + .07 * math.sin(3 * a + ph[0] + u * 3) + .05 * math.sin(5 * a + ph[1] - u * 5)
        return k + ((.16 * math.sin(6 * a + ph[2])) * ss(.6, .85, u) if tied else 0)
    ca, cb = hexc(col), hexc(band)
    def g(v):
        t = v[:, 1] / h; n = vnoise(v, 7, seed); k = ca * (.72 + .5 * n)[:, None]
        on = ((np.abs(t - .3) < .035) | (np.abs(t - .42) < .035)); k = np.where(on[:, None], cb * (.7 + .5 * n)[:, None], k)
        return mix_(k, "#6a5436", .55 * ss(.2, .0, t) + .3 * ss(.6, .8, vnoise(v, 5, seed + 9)))
    P = []
    for t, q in prof[:2] + [(.2, 1.04), (.262, 1.055), (.268, 1.055), (.334, 1.06), (.34, 1.06), (.382, 1.055), (.388, 1.055), (.454, 1.045), (.46, 1.045)] + prof[4:]: P.append(([0, t * h, 0], r * q, r * q * squash))
    m = len(P)
    c.loft(P, g, bind, seg=seg, fold=lambda a, u: fo(a, P[int(round(u * (m - 1)))][0][1] / h), kind="cloth", crease=70, **kw)
    if tied: rope(c, [[math.sin(a) * r * .3, h * .872, math.cos(a) * r * .3 * squash] for a in np.linspace(0, TAU, 9)], r * .055, "#8a6a3c", bind, 4, cap=(False, False), **kw)
    xf(c, n0, rotm(*rot), p); return n0


# ====================================================================== the Postmaster
@person
def postmaster():
    J = skel(2.7, sh=.25, hip=.125, up=.34, fo=.37, leg=.5, neck=.1, lean=.06, ang=26)
    c = Char("postmaster", J)
    RED, DARK, BRASS, CANV, MUD = "#a8362b", "#33262a", "#d8a440", "#cdb789", "#66543a"
    hy, cy, ny = J[0][1], J[2][1], J[3][1]
    s = 1.62; hc = J[4] + V([0, .09, .05]) * s
    P, F = dead(c, hc, s, "#c2c8b4", neck=J[3] + V([0, -.03, .02]), nr=1.1, long=.02, jaw=.95, chin=1.0, cheek=1.9, hollow=2.0, brow=2.2, age=1.4, proj=1.15, nose=1.05, mw=.026, smile=-.6, lids=(.0066, .0052), tilt=.16, shade="#3b4036", ears=False, brows="#e0dac6", bw=2.0, bshape=(-.004, .003, .001), emis=.04)
    # a letter held between the teeth, sealed there
    letter(c, P(0, -.083, .104), (.092 * s, .054 * s), (10, 0, 4), 4, bend=.16)
    for g in (1, -1): # white side whiskers, long enough to blow about
        for i, (y, l) in enumerate(((.0, .16), (-.02, .19), (-.04, .2), (-.058, .17))): tress(c, [P(g * (.07 - .003 * i), y + .01, .006 + .012 * i), P(g * (.081 - .004 * i), y - .02, .01 + .012 * i), P(g * (.09 - .006 * i), y - l * .5, .018 + .01 * i), P(g * (.084 - .008 * i), y - l * .85, .026 + .008 * i), P(g * (.09 - .008 * i), y - l, .034 + .006 * i)], .0165 * s, "#e4dfcc", 4, n=11, th=.5, out=P(0, -.06, 0), k=.92 + .05 * i, seed=i)
    # the cap: tall band, wide top that sags to one side, cracked peak, a badge with a piece gone
    t = P(0, .066, -.01); M = rotm(-9, 0, -5); q_ = lambda x, y, z: t + M @ V([x, y, z])
    felt = noisy("#7f2820", 9, .4)
    c.loft([(q_(0, y, z), a, b, -9 - k, -5 + k) for y, z, a, b, k in ((-.02, 0, .14, .16, 0), (.075, .004, .15, .172, 0), (.1, .006, .235, .25, 4), (.128, 0, .24, .255, 7), (.15, -.01, .19, .2, 9), (.155, -.02, .1, .1, 9))], felt, 4, seg=18, crease=48, kind="cloth", fold=lambda a, u: 1 + (.05 * math.sin(3 * a + 1) if u > .5 else 0))
    c.loft([(q_(0, y, .002), a, b, -9, -5) for y, a, b in ((-.018, .142, .162), (-.014, .15, .171), (.04, .153, .174), (.044, .146, .166))], noisy(DARK, 12, .3), 4, seg=18, cap=(False, False), crease=50, kind="leather")
    for y in (-.008, .036): c.tube([q_(math.sin(a) * .154, y, math.cos(a) * .175) for a in np.linspace(0, TAU, 17)], [.006] * 17, BRASS, 4, seg=4, cap=(False, False), metal=.7, rough=.3, kind="metal")
    peak(c, lambda x, y, z: q_(x, y - .014, z), "#1b1a1c", 4, (.15, .171), .1, .06, notch=lambda u: .3 * math.exp(-((u - .3) / .07) ** 2))
    bz = q_(0, .066, .19); R = M @ rotm(8, 0, 0)
    n0 = len(c.parts); c.lathe([(.001, .03), (.028, .028), (.034, .018), (.05, .016), (.058, .02), (.066, .012), (.068, 0)], noisy("#e8b64e", 30, .3), 4, (0, 0, 0), (90, 0, 0), 22, metal=.75, rough=.25, kind="metal", crease=45); c.lathe([(.001, .034), (.02, .031), (.027, .024)], "#a3201c", 4, (0, 0, 0), (90, 0, 0), 16, kind="glass", rough=.12, crease=120)
    for g in (1, -1): # a winged badge
        for i in range(3): c.tube([[g * .05, .012 - .016 * i, .008], [g * (.085 - .006 * i), .02 - .02 * i, .002], [g * (.125 - .016 * i), .03 - .026 * i, -.022 - .004 * i]], [(.01, .006), (.0105, .006), (.002, .002)], "#e8b64e", 4, seg=6, metal=.75, rough=.25, kind="metal", crease=90)
    xf(c, n0, R, bz - R @ V([0, 0, .006]))
    # ribs, open to the air, packed with post
    cav = V([0, cy + .02, .07])
    c.blob(U(ell(cav, [.24, .3, .13]), ell(cav + V([0, -.2, 0]), [.2, .2, .12]), k=.06), 150, lambda v: hexc("#2a1512") * (0.8 + 0.24 * vnoise(v, 12, 1))[:, None], "torso_noarm", vox=.035, kind="flesh", crease=120)
    for g in (1, -1):
        for i in range(5):
            y = cy + .2 - i * .095; w = .215 - .012 * i * (i > 2); dr = .05 + .012 * i
            c.tube([[g * w * 1.02, y + .02, .0], [g * w * .98, y + .015, .13], [g * w * .7, y - dr * .5, .225], [g * w * .34, y - dr, .262], [g * .05, y - dr * .9 + .01, .262 + .004 * i]], [(.021, .016), (.024, .017), (.023, .015), (.02, .014), (.015, .012)], noisy("#d9d3b4", 16, .35), "torso_noarm", seg=5, kind="glass", rough=.45, crease=100, cap=(False, True))
    c.tube([[0, cy + .24, .24], [0, cy + .05, .275], [0, cy - .12, .275], [0, cy - .2, .255]], [(.04, .018), (.034, .02), (.03, .02), (.012, .01)], noisy("#d9d3b4", 16, .35), "torso_noarm", seg=6, kind="glass", rough=.45, crease=80)
    rs = np.random.RandomState(4)
    for i, (x, y, z, r) in enumerate(((-.12, .14, .25, 24), (.1, .1, .27, -30), (-.05, .02, .3, 70), (.13, -.05, .27, 14), (-.14, -.06, .27, -16), (.03, -.13, .29, -62), (-.08, -.2, .26, 38), (.11, -.21, .25, -20), (.0, .22, .25, 8))):
        letter(c, [x, cy + y, z], (.17, .105), (rs.uniform(-30, 20), x * 160, r), "torso_noarm", col=["#f2ead2", "#e6d9b4", "#dfe4d8"][i % 3], seal=["#b0302a", "#2f5f86"][i % 2], bend=rs.uniform(-.3, .3))
    # greatcoat, torn open in front
    b = "skirt0.7"; wool = cloth(RED, MUD, .5, 1.25, .85, var=.2, streak=.16)
    def fold(a, u):
        k = ss(.4, 1, u); d = min(a, TAU - a); q = 1 + (.03 + .1 * k) * pleat(a + .1 * math.sin(3 * a), 9) * (.3 + .7 * k)
        return q * (1 - (.12 * abs(math.sin(5.5 * a + 1)) * (1 + .6 * math.sin(3 * a)) if u > .99 else 0))
    prof = [(ny + .03, .14, .13, .01), (ny - .04, .28, .2, 0), (ny - .13, .37, .25, 0), (cy + .02, .36, .27, .0), (cy - .22, .32, .25, 0), (hy + .1, .33, .255, 0), (hy - .12, .39, .31, 0), (hy - .42, .46, .39, 0), (hy - .75, .52, .45, 0), (hy - .845, .5324, .4624, 0), (hy - .848, .5328, .4628, 0), (hy - .885, .5376, .4676, 0), (hy - .888, .538, .468, 0), (hy - .98, .55, .48, 0)]
    A = np.concatenate([np.linspace(.62, TAU - .62, 27)]); yt = [q[0] for q in prof]; G = np.zeros((len(A), len(prof), 3))
    for i, a in enumerate(A):
        for j, (y, rx, rz, z) in enumerate(prof):
            u = (prof[0][0] - y) / (prof[0][0] - prof[-1][0]); o = a if (hy + .05 < y < ny - .02) else math.pi + (a - math.pi) * (1.0 + (.2 * (y <= hy + .05) + .17 * (y >= ny - .02)))
            f = fold(o, u); si, co = math.sin(o), math.cos(o); p_ = 2 / 2.2
            G[i, j] = [np.sign(si) * abs(si) ** p_ * rx * f, y + (.05 * math.sin(i * 2.3) if j == len(prof) - 1 else 0), z + np.sign(co) * abs(co) ** p_ * rz * f]
    n0 = len(c.parts); sheet(c, G, wool, b, .03, True, out=[0, 1.4, 0], crease=80); S = Surf(c.parts[-1])
    q = c.parts[n0]; e_ = np.tile(np.repeat(np.minimum(np.arange(27), 26 - np.arange(27)), len(prof)), 2); jj_ = np.tile(np.arange(len(prof)), 27 * 2); q["c"] = np.where(((jj_ == len(prof) - 4) | (jj_ == len(prof) - 3))[:, None], hexc(BRASS) * .92, q["c"]); q["c"] = mix_(q["c"], "#4a1a16", .7 * (e_ == 0)); q["c"][len(e_) // 2:] *= .5
    c.tube([S.at(math.pi, y, .004)[0] for y in np.linspace(hy + .0, hy - .82, 9)], [(.008, .006)] * 9, "#5c1d18", b, seg=5, kind="cloth", crease=100); studs(c, [S.at(math.pi + g * .17, hy - .06 - .16 * i, .02) for g in (1, -1) for i in (0, 1)], .028, BRASS, b, 7)
    # turned back lapels with piping, brass buttons
    for g in (1, -1):
        c.tube([G[0 if g > 0 else -1, j] + V([0, 0, .012]) for j in range(1, len(prof))], [(.022, .014)] * (len(prof) - 1), noisy(BRASS, 20, .4), b, seg=5, kind="cloth", crease=70)
        studs(c, [S.at(g * .86, y, .012) for y in (cy + .1, cy - .06, cy - .22)], .03, BRASS, "torso", 7)
        # trousers and split boots
        o = 11 if g > 0 else 14; c.tube([J[o] + V([0, .05, 0]), lerp(J[o], J[o + 1], .5), J[o + 1], lerp(J[o + 1], J[o + 2], .5), lerp(J[o + 1], J[o + 2], .8)], [.14, .135, .115, .11, .1], cloth("#3c3f4c", MUD, .1, .8), "legL" if g > 0 else "legR", seg=9, kind="cloth", crease=80, fold=lambda t, u: 1 + .06 * math.sin(3 * t + u * 11))
        bboot(c, g, "#4a3128", 1.95, .26, tris=210, cap="#2c2220", strap="#6b4326", metal=BRASS)
        c.tube([[J[o + 2][0], .3 + .0 * g, .0], [J[o + 2][0], .52, .02]], [.12, .125], cloth("#d9cda6", MUD, .2, .6), o + 1, seg=9, kind="cloth", crease=60, cap=(False, False), fold=lambda t, u: 1 + .05 * math.sin(4 * t))
        bsleeve(c, g, (.15, .125, .11), wool, 10, .9, cuff=noisy("#7f2820", 9, .3), trim=BRASS, bell=1.08, puff=1.05)
        bhand(c, g, "#a9b09a", 2.35, 260, .85 if g < 0 else .55, .35, nail="#3a3226", thick=.95, tips="#2f2b34", thumb=.4)
        # shoulder boards
        sheet(c, [[[g * (.2 + .05 * v + .19 * u), ny + .035 - .05 * u - .1 * u * u + .015 * (1 - (2 * v - 1) ** 2), -.12 + .24 * v] for v in (0, .5, 1)] for u in (0, .5, 1)], noisy(DARK, 9, .3), (2, 5 if g > 0 else 8), .03, True, out=[0, 0, 0], crease=50)
    # mail pouches worn as armor: three layers, each buckled over the next
    lea = lambda col: (lambda v: hexc(col) * (0.86 + 0.24 * vnoise(v, 8, 3))[:, None])
    def pouch(p, s_, rot, bind, col, tg):
        n0 = len(c.parts); w, h, d = s_
        c.box([0, 0, 0], [w, h, d], lea(col), bind, bevel=.03, kind="leather", rough=.5, tint=tg)
        sheet(c, [[[x * w * .54, h * .52 - v * h * .62 - .06 * h * (1 - (2 * abs(x)) ** 2) * (v > .9), d * .5 + .03 + .02 * math.sin(v * 3)] for v in (0, .3, 1)] for x in (-1, -.4, .4, 1)], lambda v: lea(col)(v) * 1.22, bind, .02, True, out=[0, 0, -4], kind="leather", crease=50, tint=tg)
        c.box([0, -h * .16, d * .5 + .055], [w * .16, h * .34, .02], DARK, bind, bevel=0, kind="leather", tint=tg); c.box([0, -h * .2, d * .5 + .07], [w * .24, h * .16, .02], BRASS, bind, bevel=.006, kind="metal", metal=.8, rough=.28, tint=tg)
        for x in (-.4, .4): studs(c, [([x * w, h * .4, d * .5 + .04], (0, 0, 1))], .018, BRASS, bind, 5, tint=tg)
        xf(c, n0, rotm(*rot), p)
    pouch([0, cy - .1, .37], (.5, .34, .13), (4, 0, 0), "torso_noarm", "#7a4c2a", T(2))
    pouch([.25, cy + .14, .33], (.36, .32, .13), (-6, 24, -8), "torso_noarm", "#94602f", T(2)); pouch([-.26, cy + .12, .33], (.36, .34, .13), (-6, -24, 7), "torso_noarm", "#8a5529", T(1))
    for g, k in ((1, 1), (-1, 2)):
        n0 = len(c.parts); A_ = J[5 if g > 0 else 8]; bd = 5 if g > 0 else 8
        sheet(c, [[[g * (.02 + .24 * math.sin(v * 1.5)), .14 * math.cos(v * 1.5) - .02 + .035 * math.cos(u * 1.4), .2 * math.sin(u * 1.35)] for v in (0, .35, .7, 1.05)] for u in (-1, -.5, 0, .5, 1)], lea("#6d4526"), bd, .04, True, out=[0, -.4, 0], kind="leather", crease=60, tint=T(k))
        for v in (.35, .8): c.tube([[g * (.04 + .25 * math.sin(v * 1.5)), .15 * math.cos(v * 1.5) + .035 * math.cos(u * 1.4), .21 * math.sin(u * 1.35)] for u in np.linspace(-1, 1, 7)], [(.02, .012)] * 7, BRASS, bd, seg=4, metal=.7, rough=.3, kind="metal", tint=T(k), ref=(0, 1, 0))
        xf(c, n0, np.eye(3), A_ + V([g * .02, .04, 0]))
    # belt, and the post horn on its cord
    c.loft([([0, y, 0], a, d) for y, a, d in ((hy + .13, .335, .265), (hy + .125, .355, .285), (hy + .03, .36, .29), (hy + .025, .34, .27))], lea("#5a3a24"), "torso", seg=20, cap=(False, False), power=2.2, crease=45, kind="leather")
    c.box([0, hy + .08, .295], [.15, .13, .03], BRASS, "torso", bevel=.01, metal=.8, rough=.3, kind="metal"); c.box([0, hy + .08, .31], [.085, .07, .02], DARK, "torso", bevel=0)
    w = J[7]; hb = w + V([.05, -.17, .1]); hr = .2; brass = lambda v: mix_(hexc(BRASS) * (0.87 + 0.2 * vnoise(v, 9, 3))[:, None], "#4f7a5c", .25 * ss(.5, .75, vnoise(v, 6, 7)))
    Hm = rotm(0, 62, 8); hp = lambda a, r, z: hb + Hm @ V([math.sin(a) * r, math.cos(a) * r - .02, z])
    pts = [hp(a, hr - .012 * i / 22, -.05 + .1 * i / 22) for i, a in enumerate(np.linspace(-.8, TAU + 2.0, 23))]
    c.tube([hp(-1.05, hr + .1, -.05)] + pts, [.03] + [.015 + .017 * i / 22 for i in range(23)], brass, 7, seg=6, metal=.7, rough=.28, kind="metal", crease=100)
    d = pts[-1] - pts[-2]; d /= np.linalg.norm(d); c.tube([pts[-1], pts[-1] + d * .16, pts[-1] + d * .27, pts[-1] + d * .34, pts[-1] + d * .36, pts[-1] + d * .3, pts[-1] + d * .16], [.032, .055, .1, .175, .18, .11, .04], brass, 7, seg=14, metal=.75, rough=.25, kind="metal", crease=60, cap=(False, True))
    c.tube([hp(a, hr + .008, 0) for a in (.4, .7, 1.0)], [(.05, .06)] * 3, noisy("#b0302a", 9, .3), 7, seg=6, kind="cloth")
    # the canceling stamp: a post maul with a date ring on its face
    w = J[10]; ax = V([-.1, -.72, .5]); ax /= np.linalg.norm(ax); a = w + V([-.03, -.13, .03]); p0, p1 = a - ax * .62, a + ax * .78
    c.tube([p0, lerp(p0, p1, .4), p1], [.03, .036, .038], wood("#a3764a", 4, 1), 10, seg=7, kind="plain"); c.lathe([(.001, .05), (.05, .035), (.055, 0), (.03, -.04)], noisy("#7a2a22", 9, .3), 10, p0, (30, 0, 0), 8, crease=60)
    n0 = len(c.parts); iron = steel("#6f6c68", "#7a4526", .7)
    c.lathe([(.001, -.24), (.12, -.24), (.13, -.225), (.13, -.12), (.1, -.1), (.1, .1), (.15, .13), (.165, .15), (.165, .22), (.15, .235), (.13, .235), (.128, .215), (.001, .215)], iron, 10, seg=14, metal=.65, rough=.4, kind="metal", crease=40)
    for r_ in (.115, .06): c.tube([[math.sin(q) * r_, .225, math.cos(q) * r_] for q in np.linspace(0, TAU, 13)], [.01] * 13, "#c23a2c", 10, seg=4, cap=(False, False), emis=.35)
    for i in range(3): c.box([0, .225, (i - 1) * .03], [.07, .014, .013], "#c23a2c", 10, bevel=0, emis=.35)
    for y in (-.17, .175): c.tube([[math.sin(q) * (.135 if y < 0 else .17), y, math.cos(q) * (.135 if y < 0 else .17)] for q in np.linspace(0, TAU, 13)], [.012] * 13, BRASS, 10, seg=4, cap=(False, False), metal=.7, rough=.3, kind="metal")
    z = np.cross(ax, V([1, 0, 0])); z /= np.linalg.norm(z); z = -z if z[2] < 0 else z; x = np.cross(z, ax); xf(c, n0, np.stack([x, z, np.cross(x, z)], 1), p1)
    # the mountain on its back: frame, sacks, parcels, a birdcage's worth of cord
    bk = 2; B0 = V([0, ny - .1, -.42])
    for g in (1, -1): c.tube([[g * .27, hy + .15, -.26], [g * .3, cy, -.36], [g * .33, ny + .1, -.52], [g * .34, ny + .62, -.72]], [.028] * 4, wood("#8a623c", 3), bk, seg=6)
    for y, z in ((cy - .1, -.34), (ny + .02, -.5), (ny + .5, -.68)): c.tube([[-.37, y, z], [.37, y, z]], [.024, .024], wood("#8a623c", 3, 0), bk, seg=6)
    sk = lambda x, y, z, r, h, rot, sd, **k: sack(c, B0 + V([x, y, z]), r, h, rot, bk, seed=sd, **k)
    sk(.0, -.62, -.24, .36, .66, (-12, 20, 4), 1, col="#c7ae78"); sk(-.36, -.22, -.18, .29, .62, (-14, 0, 24), 2, col="#b99f6c", band="#a8362b"); sk(.38, -.26, -.2, .3, .6, (-14, 40, -22), 3, col="#d3c092")
    sk(.05, .02, -.38, .37, .66, (-26, 80, -6), 4, col="#bfa671", band="#a8362b"); sk(-.3, .36, -.38, .25, .5, (-20, 0, 34), 5, col="#d3c092"); sk(.3, .42, -.42, .26, .5, (-30, 50, -30), 6, col="#c7ae78")
    parcel(c, B0 + V([-.02, .56, -.42]), (.62, .3, .42), (-14, 12, -6), bk, "#b98a55"); parcel(c, B0 + V([.12, .82, -.46]), (.42, .24, .34), (-10, -24, 7), bk, "#97704a", cord="#c23a2c"); parcel(c, B0 + V([-.12, 1.02, -.5]), (.26, .2, .24), (-20, 30, 12), bk, "#c79c62")
    parcel(c, B0 + V([.6, .08, -.22]), (.26, .36, .28), (6, 26, -20), bk, "#a77d4e", cord="#3f5f86"); parcel(c, B0 + V([-.62, .12, -.2]), (.28, .24, .3), (0, -20, 22), bk, "#b98a55", cord="#c23a2c")
    for a_, b_ in (((-.4, -.35, -.02), (.42, .3, .0)), ((.4, -.35, -.02), (-.42, .32, .0))): # cords over the load
        m = lerp(V(a_), V(b_), .5); rope(c, [B0 + V(a_), B0 + V(a_) * V([1.35, 1, 1]) + V([0, 0, -.25]), B0 + m + V([0, .02, -.79]), B0 + V(b_) * V([1.4, 1, 1]) + V([0, .1, -.42]), B0 + V(b_)], .022, "#7a5a34", bk, 5)
    for x, y, z, r in ((.2, .74, -.24, 20), (-.34, .74, -.22, -28), (.5, .36, -.05, 40), (-.2, .3, -.0, 16)): letter(c, B0 + V([x, y, z]), (.2, .125), (-24, x * 50, r), bk, bend=.2)
    for g in (1, -1): c.tube([[g * .2, ny + .06, -.3], [g * .24, ny + .07, .02], [g * .27, ny - .06, .24], [g * .29, cy + .02, .3], [g * .31, hy + .32, .22], [g * .3, hy + .24, -.2]], [(.045, .016)] * 6, lea("#5a3a24"), "torso_noarm", seg=5, ref=(1, 0, 0), kind="leather", crease=50)
    edges(c)
    for g in (1, -1): spill(c, P(g * .035, .0, .125), .16, GRN, .8)
    return c


# ====================================================================== the Diver
@person
def diver():
    J = skel(2.45, sh=.33, hip=.17, up=.33, fo=.34, leg=.42, neck=.1, lean=.06, ang=32)
    c = Char("diver", J)
    CAN, BRASS, VERD, FL, RUB, MUD = "#c08a3e", "#d49a3c", "#4f9a80", "#cfd6cc", "#7a3b2c", "#3d4a3a"
    hy, cy, ny = J[0][1], J[2][1], J[3][1]
    brass = lambda v: mix_(hexc(BRASS) * (0.81 + 0.2 * vnoise(v, 8, 3))[:, None], VERD, .42 * ss(.5, .78, vnoise(v, 4, 5)))
    canvas = cloth(CAN, MUD, .1, 1.1, .8, var=.2, streak=.2)
    def flesh(v):
        k = hexc(FL) * (0.846 + 0.168 * vnoise(v, 6, 3))[:, None]; k = mix_(k, "#8ba3ac", .25 * ss(.06, 0, np.abs(vnoise(v, 6, 9) - .5))); return mix_(k, "#a08298", .4 * ss(.4, .8, vnoise(v, 3, 31)))
    # the suit: a great sagging barrel of canvas, laced down the front and burst there
    f = U(ell([0, cy + .02, .0], [.5, .42, .38]), ell([0, hy + .16, .05], [.46, .36, .4]), ell([0, hy - .12, .0], [.38, .24, .32]), *[ell(J[o] + V([0, -.02, 0]), [.2, .19, .2]) for o in (5, 8)], k=.09)
    f = disp(f, lambda p: .018 * np.sin(p[:, 1] * 24 + 2.4 * np.sin(p[:, 0] * 5 + 1) + p[:, 2] * 5) * ss(-.2, .1, p[:, 1] - hy + .1) + .012 * (vnoise(p, 8, 4) - .5))
    rip = lambda v: (np.abs(v[:, 0] - .05 - .03 * np.sin(v[:, 1] * 17)) < (.2 * np.sin(np.clip((v[:, 1] - hy + .12) / (cy - hy + .3), 0, 1) * math.pi) ** .7 + .012 * np.sin(v[:, 1] * 60))) & (v[:, 2] > .1)
    rblob(c, f, 1150, canvas, "torso", vox=.032, rough=.8, kind="cloth", crease=110, keep=lambda v: ss(.0, .2, v[:, 2]) * .7, drop=rip)
    BS = Surf(c.parts[-1])
    # what is inside, pushing out: pale folds, gill slits that glow
    g_ = U(ell([.05, (hy + cy) / 2 + .02, .22], [.2, .33, .22]), *[ell([.05 + .07 * math.sin(i * 2.4), hy + .02 + i * .14, .37 + .02 * math.sin(i * 1.7)], [.17 - .012 * i, .1, .12]) for i in range(5)], k=.03)
    rblob(c, disp(g_, lambda p: .01 * (vnoise(p, 14, 3) - .5)), 460, flesh, "torso_noarm", vox=.024, rough=.3, kind="flesh", crease=120)
    GS = Surf(c.parts[-1], ctr=(.05, .1))
    for i in range(4):
        y = hy + .1 + i * .14; c.tube([GS.ray((.05 + x, y + .03 * math.cos(x * 20) , 3), (0, 0, -1), .004)[0] for x in np.linspace(-.1, .1, 6)], [(.003, .008), (.016, .01), (.022, .01), (.022, .01), (.016, .01), (.003, .008)], "#8de848", "torso_noarm", seg=5, emis=.95, ref=(0, 0, 1)); raw(c)
    # laces still tied across it, eyelets, curled canvas lips
    for g in (1, -1):
        ed = []
        for y in np.linspace(hy - .08, cy + .14, 9):
            w = .2 * math.sin(np.clip((y - hy + .12) / (cy - hy + .3), 0, 1) * math.pi) ** .7; ed.append(BS.ray((.05 + .03 * math.sin(y * 17) + g * (w + .03), y, 3), (0, 0, -1), .012)[0])
        c.tube(ed, [(.03, .022)] * 9, lambda v: canvas(v) * 1.25, "torso_noarm", seg=6, kind="cloth", crease=90)
        studs(c, [(p + V([g * .035, 0, .012]), (0, 0, 1)) for p in ed[1:8]], .019, "#8d8f88", "torso_noarm", 6)
        if g > 0: e1 = ed
    for i in (1, 3, 6): c.tube([e1[i] + V([.03, 0, .03]), V([.05, e1[i][1] + .03, .5]), ed[min(8, i + 1)] + V([-.03, 0, .03])], [.012] * 3, "#d9cda6", "torso_noarm", seg=5, kind="cloth", cap=(False, False))
    # corselet: brass breastplate with wing bolts. It goes first
    n0 = len(c.parts)
    prof = [(.2, .2, .0, .1), (.27, .25, .0, .06), (.37, .31, .01, .02), (.455, .36, .02, -.07), (.475, .385, .025, -.17), (.46, .37, .025, -.185)]
    c.loft([([0, ny + y, z + .02], a, b) for a, b, z, y in prof], brass, "torso_noarm", seg=26, cap=(False, False), power=2.5, metal=.7, rough=.32, kind="metal", crease=50, tint=T(1))
    C_ = Surf(c.parts[-1]); studs(c, [C_.at(a, ny - .1, .006) for a in np.arange(12) * TAU / 12 + .26], .034, "#e0b458", "torso_noarm", 6, tint=T(1))
    c.lathe([(.23, 0), (.25, .015), (.25, .05), (.225, .07)], brass, "torso_noarm", [0, ny + .06, .02], seg=20, metal=.7, rough=.3, kind="metal", crease=45, tint=T(1))
    c.blob(U(ell([0, ny - .02, .02], [.4, .16, .3]), ell([.2, ny + .06, .1], [.17, .13, .16]), ell([-.22, ny + .04, .04], [.16, .13, .18]), k=.05), 260, flesh, "torso_noarm", vox=.035, rough=.3, kind="flesh", crease=120)
    # helmet: one great lit port, two small dark ones, the crown split and something swelling out of it
    H = V([0, ny + .32, .07]); hb = (3, 4); R = .33
    M = rotm(0, 0, -4); q_ = lambda x, y, z: H + M @ V([x, y, z])
    split = lambda v: (lambda q: (np.abs(np.arctan2(q[:, 0] + .02 * np.sin(q[:, 1] * 50), -q[:, 2]) - .55) < .34 * ss(-.05, .25, q[:, 1]) + .02 * np.sin(q[:, 1] * 70)) & (q[:, 1] > -.04))((v - H) @ M)
    T_ = np.linspace(.12, 2.62, 11); n1 = len(c.parts)
    c.lathe([(R * math.sin(t) * (1 if t > .5 else 1), R * 1.06 * math.cos(t)) for t in T_[::-1]], brass, 4, H, (0, 0, -4), 24, metal=.75, rough=.28, kind="metal", crease=60)
    q = c.parts[-1]; q["f"] = q["f"][~split(q["v"][q["f"]].mean(1))]
    c.blob(ell(H, [.29, .3, .29]), 180, lambda v: hexc("#10201e") * (0.9 + 0.24 * vnoise(v, 9, 1))[:, None], 4, vox=.05, crease=120, rough=.2)
    c.blob(U(ell(q_(.12, .22, -.2), [.13, .13, .13]), ell(q_(.18, .1, -.22), [.1, .12, .11]), ell(q_(.06, .33, -.14), [.075, .08, .075]), ell(q_(.22, .3, -.2), [.06, .09, .06]), k=.03), 210, flesh, 4, vox=.024, rough=.28, kind="flesh", crease=120)
    c.lathe([(.05, 0), (.075, .01), (.07, .035), (.03, .06), (.03, .1), (.001, .11)], brass, 4, q_(0, .345, 0), (0, 0, -4), 10, metal=.7, rough=.3, kind="metal", crease=45)
    def port(d, r, lit):
        d = V(d, float); d /= np.linalg.norm(d); yaw = math.degrees(math.atan2(d[0], d[2])); pit = -math.degrees(math.asin(d[1])); L = M @ rotm(0, yaw, 0) @ rotm(pit, 0, 0); n0 = len(c.parts); o = R * 1.0 - r * r * 1.1
        c.lathe([(r * .98, -.05), (r * 1.22, -.03), (r * 1.26, .03), (r * 1.18, .06), (r * 1.0, .065), (r * .94, .03)], brass, 4, seg=16, metal=.75, rough=.26, kind="metal", crease=42)
        for p in c.parts[n0:]: p["v"] = p["v"] @ rotm(90, 0, 0).T
        if lit: # the eye: a wet lens with a slit
            def eye(v): k = np.linalg.norm(v[:, :2], axis=1) / r; return lerp(hexc("#f0ffb0"), hexc("#55bf18"), ss(.2, 1, k)[:, None]) * (1 - .25 * (np.sin(np.arctan2(v[:, 1], v[:, 0]) * 20) > 0) * ss(.3, .5, k) * ss(1, .8, k))[:, None]
            m_ = [(.0, .055)] + [(r * k, .055 - .045 * k * k) for k in (.14, .28, .42, .56, .7, .85, .98)]; vs = [[0, 0, .055]]; ns = 40
            for k, z in m_[1:]: vs += [[math.sin(a) * k, math.cos(a) * k, z] for a in np.arange(ns) * TAU / ns]
            F = [(0, 1 + (j + 1) % ns, 1 + j) for j in range(ns)]
            for i in range(6):
                for j in range(ns): a, b = 1 + i * ns + j, 1 + i * ns + (j + 1) % ns; F += [(a, b, b + ns), (a, b + ns, a + ns)]
            vs = np.array(vs); F = np.array(F); no = np.cross(vs[F[:, 1]] - vs[F[:, 0]], vs[F[:, 2]] - vs[F[:, 0]]); F = np.where((no[:, 2] < 0)[:, None], F[:, ::-1], F)
            c.add(vs, F, eye, 4, crease=120, rough=.08, emis=1.0, kind="glass"); raw(c)
            c.tube([[0, y_ * r * .84, .0635 - .032 * y_ * y_] for y_ in np.linspace(-1, 1, 11)], [(max(.0015, r * .19 * (1 - y_ * y_) ** .8), .003 + .004 * (1 - y_ * y_)) for y_ in np.linspace(-1, 1, 11)], "#07120a", 4, seg=10, rough=.1, kind="glass", crease=100); raw(c)
        else: c.lathe([(r * .98, .01), (r * .5, .035), (.001, .042)], "#16302c", 4, seg=12, rough=.08, kind="glass", crease=100); c.parts[-1]["v"] = c.parts[-1]["v"] @ rotm(90, 0, 0).T
        for i in range(4 if not lit else 0): x = (i - 1.5) * r * .5; h = math.sqrt(max(0, r * r - x * x)); c.tube([[x, -h, .05], [x, 0, .075], [x, h, .05]], [.008] * 3, brass, 4, seg=4, metal=.7, rough=.3, kind="metal", cap=(False, False))
        studs(c, [([math.sin(a) * r * 1.13, math.cos(a) * r * 1.13, .058], (0, 0, 1)) for a in np.arange(8 if lit else 5) * TAU / (8 if lit else 5) + .3], .014, "#efc86a", 4, 5)
        xf(c, n0, L, H + L @ V([0, 0, o]))
    port((0, -.06, 1), .17, True); port((1, .06, .22), .095, False); port((-1, .06, .22), .095, False); port((0, .8, .75), .07, False)
    # feelers down over the collar where a beard would be
    for i, a in enumerate((-.95, -.6, -.28, .05, .36, .68, 1.0)):
        p = q_(math.sin(a) * .27, -.24, math.cos(a) * .25); l = .34 + .12 * math.sin(i * 2.1)
        c.tube([p + V([0, .06, -.03]), p + V([math.sin(a) * .06, -.05, .07]), p + V([math.sin(a) * .09, -l * .5, .12 + .02 * math.sin(i)]), p + V([math.sin(a) * .06 + .03 * math.sin(i * 3), -l, .1]), p + V([math.sin(a) * .1 + .06 * math.sin(i * 3), -l * 1.15, .15])], [.036, .034, .026, .015, .005], flesh, (3, 4, 2), seg=6, rough=.25, kind="flesh", crease=120)
    # air hoses out of the back of the helmet, dragged behind with their ends torn
    for i, (x, col) in enumerate(((.17, RUB), (-.15, "#37423f"), (.02, RUB))):
        st = q_(x, .02 + .1 * (i == 2), -.3); en = [(.75, -1.2), (-.7, -1.35), (.1, -1.6)][i]
        P_ = curve([st, st + V([x * .5, .1, -.16]), V([x * 2.6, cy + .1, -.58 - .05 * i]), V([x * 3.2, hy - .1, -.62]), V([x * 3.4 + .1 * i, .34, -.7]), V([lerp(x * 3, en[0], .45), .06, -.92]), V([en[0] * .9, .05, en[1] * .92]), V([en[0], .06, en[1] - .12])], 26)
        def wb(v, y1=hy + .5, y0=.5):
            W = np.zeros((len(v), 17)); a = ss(ny - .1, ny + .15, v[:, 1]); b_ = ss(hy - .2, cy, v[:, 1]) * (1 - a); W[:, 4] = a; W[:, 2] = b_; W[:, 0] = 1 - a - b_; return W
        c.tube(P_, [.042 if k % 2 else .034 for k in range(26)], noisy(col, 12, .4), wb, seg=7, kind="leather", rough=.4, crease=70)
        c.lathe([(.05, 0), (.06, .02), (.06, .05), (.045, .06)], brass, 4, st + V([0, 0, .04]), (-90, 0, 0), 9, metal=.7, rough=.3, kind="metal", crease=45)
        for k in range(3): d = P_[-1] - P_[-2]; d = d / np.linalg.norm(d); a = k * 2.1; c.tube([P_[-1], P_[-1] + d * .07 + V([math.sin(a) * .04, .02 + .03 * math.cos(a), 0])], [(.022, .008), (.004, .004)], noisy(col, 12, .4), (0,), seg=4)
    # air drum on its back
    n0 = len(c.parts)
    for g in (1, -1):
        c.lathe([(.001, -.33), (.08, -.32), (.13, -.27), (.14, -.2), (.14, .2), (.13, .27), (.08, .32), (.035, .33), (.035, .39), (.001, .39)], steel("#5d7a70", "#8a4a26", .8, 9), 2, [g * .15, 0, 0], seg=11, metal=.5, rough=.4, kind="metal", crease=50)
        for y in (-.16, .16): c.lathe([(.139, -.02), (.15, -.015), (.15, .015), (.139, .02)], brass, 2, [g * .15, y, 0], seg=11, metal=.7, rough=.3, kind="metal", crease=40)
    xf(c, n0, rotm(-6, 0, 0), V([0, cy - .06, -.45]))
    # belt of lead
    c.loft([([0, y, .03], a, d) for y, a, d in ((hy + .02, .44, .4), (hy + .01, .465, .425), (hy - .1, .455, .41), (hy - .11, .43, .385))], noisy("#4a3426", 9, .5), "torso", seg=22, cap=(False, False), power=2.2, kind="leather", crease=45)
    for a in (.62, 1.1, 1.6, -.62, -1.1, -1.6, 2.4, -2.4): c.box([math.sin(a) * .47, hy - .05, .03 + math.cos(a) * .43], [.15, .17, .08], steel("#5b6466", "#7f8a88", .5), "torso", (0, math.degrees(a), 0), .02, metal=.4, rough=.55, kind="metal")
    # kelp hung over a shoulder and from the belt
    for i, (x, y, z, l) in enumerate(((-.36, ny - .06, .2, .75), (-.28, ny - .02, .3, .5), (-.42, ny - .02, .02, .9), (.32, hy - .06, .34, .6), (.42, hy - .05, .1, .75), (-.38, hy - .06, .26, .55), (-.1, hy - .06, -.4, .8), (.3, ny, -.18, .8))):
        c.tube([V([x, y + .04, z]), V([x * 1.06, y - l * .3, z * 1.12]), V([x * 1.08 + .03 * math.sin(i * 3), y - l * .65, z * 1.14]), V([x * 1.04, y - l, z * 1.1 + .02])], [(.03, .01), (.05, .012), (.042, .01), (.005, .004)], noisy(["#4f7a36", "#6f8a3a", "#3a5f38"][i % 3], 14, .5), "torso_noarm" if y > hy + .2 else "skirt0.8", seg=5, ref=(0, 0, 1) if abs(z) > .15 else (1, 0, 0), kind="glass", rough=.3, crease=60)
    # legs of the suit, lead boots with brass toes
    for g in (1, -1):
        o = 11 if g > 0 else 14; a, k, ft = J[o], J[o + 1], J[o + 2]; lb = "legL" if g > 0 else "legR"
        pts = [a + V([0, .08, 0]), a + V([g * .02, -.08, 0]), lerp(a, k, .55), lerp(a, k, .9), lerp(k, ft, .15), lerp(k, ft, .45), lerp(k, ft, .75)]
        c.tube(pts, [.2, .225, .2, .18, .19, .185, .155], canvas, lb, seg=12, kind="cloth", crease=90, cap=(False, True), fold=lambda t, u, g=g: 1 + [0, .03, .05, .1, .1, .08, .05][int(round(u * 6))] * (math.sin(2 * t + u * 14 + g) + .5 * math.sin(4 * t - u * 9)))
        for y in (.3, .6): m = lerp(k, ft, y); c.tube([m + V([math.sin(t) * .195, .01 * math.sin(3 * t), math.cos(t) * .195]) for t in np.linspace(0, TAU, 11)], [(.012, .022)] * 11, "#5a3a24", o + 1, seg=4, ref=(0, 1, 0), cap=(False, False), kind="leather")
        x, z0 = ft[0], ft[2]; lead = steel("#6a6f70", "#8d8a70", .5)
        c.loft([([x, .2, z0 + .0], .15, .17), ([x, .15, z0 + .06], .16, .24), ([x, .1, z0 + .08], .165, .27), ([x, .085, z0 + .08], .19, .3), ([x, .0, z0 + .08], .19, .3)], lead, o + 2, seg=14, power=2.8, metal=.45, rough=.5, kind="metal", crease=45)
        c.blob(ell([x, .1, z0 + .28], [.15, .1, .13]), 90, brass, o + 2, vox=.03, metal=.7, rough=.3, kind="metal", crease=80)
        for q in (.06, -.06): c.tube([[x - .17, .1, z0 + q + .02], [x - .13, .22, z0 + q + .02], [x, .26, z0 + q + .04], [x + .13, .22, z0 + q + .02], [x + .17, .1, z0 + q + .02]], [(.012, .03)] * 5, "#5a3a24", o + 2, seg=4, ref=(0, 0, 1), kind="leather")
    # its left arm still fits the suit: a sleeve, a brass cuff, a rubber mitt round a boat hook's chain
    a, e, w = J[5], J[6], J[7]
    c.tube([a + V([-.1, .02, 0]), a, lerp(a, e, .4), lerp(a, e, .85), lerp(e, w, .15), lerp(e, w, .6), lerp(e, w, .9)], [.17, .2, .185, .165, .17, .155, .12], canvas, "armL", seg=12, kind="cloth", crease=90, fold=lambda t, u: 1 + (.02 + .07 * u) * (math.sin(2 * t + u * 17) + .5 * math.sin(5 * t - u * 8)))
    d = (w - e) / np.linalg.norm(w - e); c.tube([w - d * .08, w - d * .075, w - d * .0, w + d * .005], [.11, .145, .145, .11], brass, 6, seg=12, metal=.7, rough=.3, kind="metal", crease=42)
    bhand(c, 1, RUB, 2.5, 260, .75, 0, nail=RUB, thick=1.35, tips="#5a2a20", kind="leather")
    pt = w + d * .22 + V([0, 0, .03]); chainrun(c, [pt + V([0, .1, 0]), pt + V([.02, -.2, .02]), pt + V([.03, -.42, .02])], 5, .017, .042, 7, "#8a857c", 3, 6)
    # and a small anchor to swing
    n0 = len(c.parts); ir = steel("#6a6460", "#94522c", .85); c.tube([[0, .3, 0], [0, -.3, 0]], [.026, .034], ir, 7, seg=7, metal=.6, rough=.45, kind="metal"); c.tube([[-.17, .2, 0], [.17, .2, 0]], [.02, .02], ir, 7, seg=6, metal=.6, rough=.45, kind="metal")
    c.tube([[math.sin(q) * .26, -.04 - math.cos(q) * .27, 0] for q in np.linspace(-1.35, 1.35, 9)], [.012, .024, .03, .034, .04, .034, .03, .024, .012], ir, 7, seg=6, metal=.6, rough=.45, kind="metal")
    for g in (1, -1): c.tube([[g * .2, -.12, 0], [g * .29, -.03, 0], [g * .3, .07, 0]], [(.05, .016), (.045, .016), (.004, .004)], ir, 7, seg=5, metal=.6, rough=.45, kind="metal")
    c.tube([[math.sin(q) * .05, .34 + math.cos(q) * .05, 0] for q in np.linspace(0, TAU, 9)], [.014] * 9, ir, 7, seg=4, cap=(False, False), metal=.6, rough=.45, kind="metal"); xf(c, n0, rotm(0, 50, 0), pt + V([.03, -.78, .02]))
    # the right arm grew: it tore the sleeve to the shoulder and hangs to the shin, knotted, with a webbed claw
    a, e, w = J[8], J[9], J[10]; J[9] = e = a + V([-.24, -.46, .04]); J[10] = w = e + V([-.12, -.52, .14]); c.J = J
    f = U(ell(a, [.24, .23, .23]), cone(a, e, .19, .15), ell(lerp(a, e, .45) + V([-.04, 0, .06]), [.15, .2, .15]), cone(e, lerp(e, w, .45), .155, .19), cone(lerp(e, w, .45), w, .19, .115), ell(lerp(e, w, .35) + V([-.06, 0, .02]), [.13, .2, .14]), ell(e + V([-.05, .0, -.08]), .1), k=.05)
    rblob(c, disp(f, lambda p: .012 * (vnoise(p, 11, 4) - .5) + .006 * np.sin(p[:, 1] * 40 + 3 * np.sin(p[:, 0] * 9))), 420, flesh, "armR", vox=.03, rough=.32, kind="flesh", crease=120); AS = Surf(c.parts[-1])
    bhand(c, -1, "#b9c4bc", 3.7, 420, .55, .55, nail="#2c3a30", thick=1.15, spread=1.7, tips="#6a4a5e", kind="flesh", thumb=.2)
    rs = np.random.RandomState(7) # barnacles
    for i in range(15):
        t = rs.rand(); m = lerp(a, e, t * 2) if t < .5 else lerp(e, w, t * 2 - 1.1); an = rs.uniform(1.6, 5.2); d_ = V([math.sin(an), rs.uniform(-.2, .5), math.cos(an)]); p, n = AS.ray(m + d_ * 2, -d_); r = rs.uniform(.026, .052)
        x = np.cross(n, [0, 1, .1]); x /= np.linalg.norm(x); y = np.cross(n, x); B_ = np.stack([x, n, -y], 1); n0 = len(c.parts)
        c.lathe([(r, -.01), (r * .62, r * .9), (r * .36, r * .95), (r * .3, r * .5), (.001, r * .4)], lambda v, r=r: mix_(np.tile(hexc("#d9d5c2"), (len(v), 1)), "#2a2a26", (np.hypot(v[:, 0], v[:, 2]) < r * .32) * .9), "armR", seg=6, crease=40, rough=.7); xf(c, n0, B_, p)
        c.parts[-1]["W"] = c.weights(c.parts[-1]["v"], "armR")
    for i in range(9): # torn canvas round that shoulder
        an = i * TAU / 9; p = a + V([-.03, math.cos(an) * .2 + .0, math.sin(an) * .2]); c.tube([p + V([.1, 0, 0]), p + V([-.05, math.cos(an) * .05, math.sin(an) * .05]), p + V([-.14 - .05 * math.sin(i * 2.7), math.cos(an) * .02 - .05, math.sin(an) * .04])], [(.09, .014), (.085, .014), (.006, .006)], lambda v: canvas(v) * 1.1, (2, 8), seg=5, ref=(0, math.cos(an), math.sin(an)), kind="cloth", crease=60)
    edges(c)
    spill(c, q_(0, -.03, .5), .6, GRN, .8); spill(c, V([.05, (hy + cy) / 2, .62]), .45, GRN, .55)
    return c


# ====================================================================== the Understudy
@person
def understudy():
    J = skel(2.5, sh=.17, hip=.085, up=.31, fo=.31, leg=.54, neck=.13, ang=20)
    c = Char("understudy", J)
    WHITE, INK, GOLD, CURT, WOOD_ = "#f3efe4", "#26232b", "#d8a63c", "#9c2434", "#b88a58"
    CLO = .97  # this cloth takes the color of whoever it is playing
    hy, cy, ny = J[0][1], J[2][1], J[3][1]
    wd = wood(WOOD_, 5, 1); wire = lambda v: hexc("#8d8b84") * (0.94 + 0.16 * vnoise(v, 20, 1))[:, None]
    s = 1.55; hc = J[4] + V([0, .115, .03]) * s; P = lambda x, y, z: hc + V([x, y, z]) * s
    # no face behind it: a hank of torn curtain and a stage-hand's hood
    c.blob(U(ell(P(0, .0, -.03), V([.075, .105, .08]) * s), cone(J[3] + V([0, -.02, 0]), P(0, -.06, -.02), .055, .05 * s), k=.04), 160, noisy(INK, 12, .5), (3, 4), vox=.03, kind="cloth", crease=120)
    locks(c, hc, s, "#8d2636", 15, .52, r=.02, a0=.38, a1=1.62, wave=.03, tip="#d8a63c")
    # the mask: bigger than a head, papier-mache over wire, tied on. Four of them, one for each act
    sm = s * 1.28; Pm = lambda x, y, z: hc + V([x, y - .012, z + .01]) * sm
    def mask(k, eye, mouth, brow, tear=False, crack=False):
        rx, ry = .106, .155; gs = lambda q, m_, w: np.exp(-((q - m_) / w) ** 2)
        def m(x, y): # porcelain over wire: a tall brow, a straight nose, cheeks that catch the light
            x, y = np.asarray(x, float), np.asarray(y, float); ax = np.abs(x); z = .1 - .072 * np.minimum(1.05, np.hypot(x / rx, y / ry)) ** 2.3
            z = z + .026 * np.exp(-(ax / (.0068 + .0058 * ss(.012, -.022, y))) ** 2) * ss(.056, -.018, y) * ss(-.040, -.026, y) + .008 * gs(ax, .0125, .006) * gs(y, -.0245, .0085)
            z = z + .0075 * gs(ax, .042, .03) * gs(y, .058, .011) - .013 * gs(ax, .045, .023) * gs(y, .027, .017) + .008 * gs(ax, .056, .02) * gs(y, -.018, .017) - .005 * gs(ax, .06, .017) * gs(y, -.075, .025)
            return z + .006 * gs(ax, 0, .036) * gs(y, -.086, .024) + .007 * gs(ax, 0, .02) * gs(y, -.132, .014)
        kw = dict(tint=AT(k), crease=150, rough=.3, kind="glass"); nr, na = 12, 15; rr = np.linspace(0, 1, nr) ** .9
        for half, tone_ in ((1, "#f2ebda"), (-1, "#ecbf62")): # one half of it gilded, one bare
            a_ = np.linspace(0, math.pi, na); X = half * np.sin(a_)[None] * rx * rr[:, None]; Y = np.cos(a_)[None] * ry * rr[:, None]; X = X * (1 - .24 * np.maximum(0, -Y / ry)); pt = np.stack([X, Y, m(X, Y)], 2)
            e = 6e-4; N_ = np.stack([-(m(X + e, Y) - m(X - e, Y)) / (2 * e), -(m(X, Y + e) - m(X, Y - e)) / (2 * e), np.ones_like(X)], 2); N_ /= np.linalg.norm(N_, axis=2, keepdims=True)
            F = np.array([t for i in range(nr - 1) for j in range(na - 1) for q in [i * na + j] for t in ((q, q + na, q + na + 1), (q, q + na + 1, q + 1))]); vs = pt.reshape(-1, 3); no = np.cross(vs[F[:, 1]] - vs[F[:, 0]], vs[F[:, 2]] - vs[F[:, 0]])[:, 2].sum(); F = F[:, ::-1] if no < 0 else F
            sh_ = np.clip(1 - .3 * gs(np.abs(X), .045, .024) * gs(Y, .03, .018) - .22 * gs(np.abs(X), .017, .008) * gs(Y, -.02, .02) - .18 * ss(.8, 1, rr)[:, None], 0, 1).reshape(-1, 1)
            c.add(np.array([Pm(*x) for x in vs]), F, lambda v: hexc(tone_) * sh_, 4, emis=.1, metal=.35 if half < 0 else 0, **kw); c.parts[-1]["n"] = N_.reshape(-1, 3); c.parts[-1]["still"] = True
        for half in (1, -1): # raw paper on the inside
            a_ = np.linspace(0, math.pi, 9); r_ = V([0, .3, .6, .85, .985]); X = half * np.sin(a_)[None] * rx * r_[:, None]; Y = np.cos(a_)[None] * ry * r_[:, None]; X = X * (1 - .24 * np.maximum(0, -Y / ry)); vs = np.stack([X, Y, .088 - .072 * np.hypot(X / rx, Y / ry) ** 2.3], 2).reshape(-1, 3); F = np.array([t for i in range(4) for j in range(8) for q in [i * 9 + j] for t in ((q, q + 9, q + 10), (q, q + 10, q + 1))]); no = np.cross(vs[F[:, 1]] - vs[F[:, 0]], vs[F[:, 2]] - vs[F[:, 0]])[:, 2].sum(); F = F[:, ::-1] if no > 0 else F
            c.add(np.array([Pm(*x) for x in vs]), F, "#5a4c3c", 4, tint=AT(k), rough=.9, crease=150, kind="plain"); c.parts[-1]["still"] = True
        ed = [(math.sin(a) * rx * (1 - .24 * max(0, -math.cos(a))), math.cos(a) * ry) for a in np.linspace(0, TAU, 33)]; c.tube([Pm(x, y, float(m(x, y)) - .004) for x, y in ed], [.0042 * sm] * 33, GOLD, 4, seg=5, cap=(False, False), tint=AT(k), metal=.6, rough=.3, kind="metal", crease=100)
        kb = dict(tint=AT(k), crease=60); Q = lambda x, y, l=.004: Pm(x, y, m(x, y) + l)
        def smooth_(pts, n_=28): p_ = [pts[-1]] + list(pts) + [pts[0], pts[1]]; q = curve(p_, (len(p_) - 1) * 8 + 1)[8:-8]; i = np.linspace(0, len(q) - 1, n_, endpoint=False); return np.stack([np.interp(i, np.arange(len(q)), q[:, 0]), np.interp(i, np.arange(len(q)), q[:, 1])], 1)
        def shape(pts, col, l=.0034, n_=28, **q): # a cut or painted shape that lies on the form
            p_ = smooth_(pts, n_); ce = p_.mean(0); v = np.array([Q(*ce, l)] + [Q(*(ce + (x - ce) * r), l) for r in (.55, 1) for x in p_]); f = np.array([(0, 1 + i, 1 + (i + 1) % n_) for i in range(n_)] + [t for i in range(n_) for x, y in [(1 + i, 1 + (i + 1) % n_)] for t in ((x, x + n_, y + n_), (x, y + n_, y))]); nn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]).sum(0); c.add(v, f if nn[2] > 0 else f[:, ::-1], col, 4, **{**kb, **q}); c.parts[-1]["still"] = True
        for g in (1, -1):
            pts = [(g * (.044 + x * .029), .028 + y * .027) for x, y in eye]; shape(pts, "#0a090d"); gx, gy = np.mean(pts, 0); disc = lambda r: [(gx + r * math.sin(a), gy - .001 + r * math.cos(a)) for a in np.arange(8) * TAU / 8]
            shape(disc(.0094), "#3f9a14", .0044, 16, emis=.9); raw(c); shape(disc(.0058), "#d8ff8a", .0052, 14, emis=1.0); raw(c)
            K_ = curve([(g * x, y) for x, y in brow], 11); c.tube([Q(x, y, .0022) for x, y in K_], [(.0056 * sm * max(.12, math.sin(math.pi * (.12 + .8 * i / 10)) ** .8), .0022 * sm) for i in range(11)], "#1d1a22", 4, seg=6, ref=(0, 0, 1), **{**kb, "crease": 110})
            if tear: c.tube([Q(g * .046, .008, .002), Q(g * .05, -.01, .002), Q(g * .048, -.03, .002), Q(g * .046, -.05, .002), Q(g * .044, -.07, .002), Q(g * .046, -.09, .002), Q(g * .046, -.105, .002)], [(.002 * sm, .003), (.0035 * sm, .0035), (.0045 * sm, .004), (.0045 * sm, .004), (.006 * sm, .005), (.005 * sm, .004), (.001 * sm, .002)], "#232a66", 4, seg=5, **kb)
        shape(mouth, "#3a0a14" if not crack else (lambda v: lerp(hexc("#e2ff9a"), hexc("#4fae18"), ss(.0, .062 * sm, np.linalg.norm((v - Pm(0, -.082, .1)) * V([1, 1.5, 0]), axis=1))[:, None])), .0036, **(dict(emis=1.0) if crack else {}))
        mo = smooth_(mouth, 30); c.tube([Q(*p_, .003) for p_ in mo] + [Q(*mo[0], .003), Q(*mo[1], .003)], [.0026 * sm] * 32, GOLD, 4, seg=5, cap=(False, False), **{**kb, 'crease': 110}, metal=.6, rough=.3, kind="metal")
        if crack: # split from brow to jaw, light coming through
            c.tube([Q(-.03, .145, .003), Q(-.012, .1, .004), Q(-.03, .066, .004), Q(-.004, .036, .006), Q(-.022, -.006, .012), Q(-.012, -.05, .004)], [.002, .0065, .005, .0075, .005, .0015], "#a8ff5a", 4, seg=6, emis=1.0, tint=AT(k)); raw(c)
            c.tube([Q(-.03, .066, .004), Q(-.066, .07, .004), Q(-.09, .05, .004)], [.005, .004, .001], "#a8ff5a", 4, seg=6, emis=1.0, tint=AT(k)); raw(c)
    mask(0, [(-.95, .3), (0, .36), (.95, .3), (.72, -.4), (0, -.72), (-.72, -.4)], [(-.046, -.078), (0, -.075), (.046, -.078), (.042, -.091), (0, -.094), (-.042, -.091)], [(.014, .062), (.046, .068), (.078, .06)])
    mask(1, [(-1, -.35), (-.7, .25), (0, .6), (.7, .25), (1, -.35), (.5, -.1), (0, .05), (-.5, -.1)], [(-.062, -.056), (-.03, -.076), (0, -.082), (.03, -.076), (.062, -.056), (.045, -.1), (0, -.122), (-.045, -.1)], [(.02, .072), (.05, .095), (.082, .07)])
    mask(2, [(-1, .5), (-.2, .5), (.9, -.5), (.4, -.75), (-.5, -.5)], [(-.05, -.115), (-.03, -.085), (0, -.072), (.03, -.085), (.05, -.115), (.03, -.105), (0, -.096), (-.03, -.105)], [(.02, .095), (.05, .075), (.082, .045)], tear=True)
    mask(3, [(-1, .1), (-.4, .1), (1, .9), (.7, -.4), (-.3, -.6)], [(-.056, -.05), (-.02, -.062), (.02, -.062), (.056, -.05), (.05, -.105), (.02, -.128), (-.02, -.128), (-.05, -.105)], [(.012, .04), (.05, .07), (.09, .1)], crack=True)
    for g in (1, -1): c.tube([P(g * .1, .02, .035), P(g * .1, .025, -.03), P(g * .05, .02, -.118)], [(.004 * s, .012 * s)] * 3, CURT, 4, seg=4, ref=(0, 1, 0), kind="cloth")
    c.tube([P(.02, .02, -.12), P(.07, -.06, -.16), P(.05, -.18, -.17), P(.09, -.3, -.2)], [(.01 * s, .004 * s), (.02 * s, .004 * s), (.018 * s, .004 * s), (.022 * s, .003 * s)], CURT, (3, 4), seg=4, kind="cloth")
    # a ruff as wide as a plate
    n = 13; ns = n * 6; B0 = J[3] + V([0, .075, .015]); P_ = np.zeros((ns + 1, 3, 3))
    for i in range(ns + 1):
        a = i / ns * TAU; z = math.sin(i * math.pi / 3)
        for j, r_ in enumerate((.09, .19, .285)): P_[i, j] = B0 + V([math.sin(a) * r_, z * (.006 + .026 * j) - .02 * j + .02 * j * -math.cos(a) * .6, math.cos(a) * r_])
    for up in (1, -1): sheet(c, P_ + V([0, .004 * up, 0]), lambda v, up=up: hexc("#f7f2e6") * (.5 + .5 * ss(.07, .24, np.linalg.norm(v - B0, axis=1)))[:, None] * (1 if up > 0 else .6), 3, .004, "none", out=B0 - V([0, 3 * up, 0]), crease=100, kind="cloth")
    # its right side is only the maker's dummy: a turned wooden form in hoops of wire
    f = U(ell([0, cy + .06, 0], [.19, .2, .135]), ell([0, (hy + cy) / 2, 0], [.125, .2, .1]), ell([0, hy - .02, 0], [.165, .13, .125]), k=.06)
    rblob(c, f, 340, lambda v: mix_(hexc("#cbb68e") * (0.91 + 0.12 * vnoise(v, 7, 2))[:, None], "#5a4a34", .75 * (np.abs(v[:, 0] + .07) < .006) + .75 * (np.abs(v[:, 1] - cy + .02) < .007)), "torso_noarm", vox=.026, kind="cloth", crease=120); D = Surf(c.parts[-1])
    for y, r in ((hy - .1, 1.0), (hy - .3, 1.28), (hy - .52, 1.55), (hy - .76, 1.8)):
        c.tube([[-abs(math.sin(a)) * .24 * r if True else 0, y + .02 * math.sin(a * 3), math.cos(a) * .19 * r] for a in np.linspace(.0, math.pi, 12)], [.012] * 12, wire, "skirt0.85", seg=5, metal=.6, rough=.4, kind="metal")
    for a in (.35, 1.0, 1.57, 2.15, 2.8): c.tube([[-math.sin(a) * .24 * r, y, math.cos(a) * .19 * r] for y, r in ((hy + .02, .8), (hy - .1, 1), (hy - .3, 1.28), (hy - .52, 1.55), (hy - .76, 1.8))], [.008] * 5, "#cdbf98", "skirt0.85", seg=4, kind="cloth")
    # the left half is a coat, cut like the one you are wearing
    b = "skirt0.75"; cl = lambda k: (lambda v: hexc("#d8d4cc") * (k * (0.868 + 0.144 * vnoise(v, 7, 2) + .1 * vnoise(v * V([1, .2, 1]), 20, 5)))[:, None])
    prof = [(ny + .02, .1, .095, 0), (ny - .05, .19, .13, 0), (cy + .1, .235, .17, .005), (cy - .1, .22, .165, .005), ((hy + cy) / 2 - .04, .19, .15, 0), (hy + .02, .215, .17, 0), (hy - .2, .29, .24, 0), (hy - .5, .37, .32, 0), (hy - .8, .44, .39, 0), (hy - .98, .47, .42, 0)]
    A = np.linspace(-.12, math.pi + .12, 17); G = np.zeros((17, len(prof), 3))
    for i, a in enumerate(A):
        for j, (y, rx, rz, z) in enumerate(prof):
            u = max(0, (hy + .1 - y) / 1.1); fo = 1 + (.02 + .13 * u) * pleat(a, 11) + .04 * u; G[i, j] = [math.sin(a) * rx * fo, y + (.06 * math.sin(i * 1.9) if j == 9 else 0), z + math.cos(a) * rz * fo]
    n0 = len(c.parts); sheet(c, G, cl(1), b, .024, True, out=[0, 1.4, 0], crease=80, tint=CLO); S = Surf(c.parts[-1]); h_ = len(c.parts[n0]["v"]) // 2; c.parts[n0]["c"][h_:] = hexc("#7a2a3a") * .7; c.parts[n0]["m"][h_:, 3] = 0
    for e in (0, 16): # raw cut edge with big tacking stitches
        L = [G[e, j] + V([.012, 0, .012 * (1 if e == 0 else -1)]) for j in range(len(prof))]; pts = []
        for i in range(len(L) - 1): pts += [L[i], lerp(L[i], L[i + 1], .5)]
        stitches(c, pts, "#fff6dc", b, .009, .55, 4)
    for y in (cy + .1, cy - .04, cy - .18, cy - .32): studs(c, [S.at(.2, y, .014)], .024, GOLD, "torso_noarm", 7)
    c.tube([S.at(a, ny - .03 - .1 * (1 - math.cos(a)) * .3, .02)[0] + V([0, .03, 0]) for a in np.linspace(.1, 2.9, 8)], [(.03, .05)] * 8, cl(.7), (2, 3), seg=6, ref=(0, 1, 0), kind="cloth", crease=70, tint=CLO)
    bsleeve(c, 1, (.105, .09, .085), cl(1), 10, .88, cuff=cl(.65), trim=GOLD, bell=1.25, puff=1.5); [p["m"].__setitem__((slice(None), 3), CLO) for p in c.parts[-3:-1]]
    c.tube([J[7] + V([.0, .05, 0]), J[7] + V([.01, -.03, .01])], [.06, .11], lambda v: hexc("#f7f2e6") * (0.88 + 0.08 * vnoise(v, 20, 1))[:, None], 6, seg=16, fold=lambda t, u: 1 + .22 * u * math.sin(6 * t), kind="cloth", crease=90, cap=(False, True))
    # epaulette, sash of office
    c.blob(ell(J[5] + V([.03, .09, 0]), [.13, .035, .1], (0, 0, -18)), 60, noisy(GOLD, 20, .4), (2, 5), vox=.025, kind="metal", metal=.5, rough=.35)
    for i in range(9): a = -1.2 + i * .4; p = J[5] + V([.05 + .11 * math.cos(a), .06, .1 * math.sin(a)]); c.tube([p, p + V([.02, -.05, 0]), p + V([.02, -.12, 0])], [.014, .017, .014], noisy(GOLD, 20, .4), 5, seg=5, kind="metal", metal=.5, rough=.35)
    # bare right arm: turned wood, pegs at the joints
    for a, e, bo in ((J[8], J[9], 8), (J[9], J[10], 9)):
        c.tube([lerp(a, e, t) for t in (.04, .12, .2, .5, .8, .88, .96)], [.03, .052, .042, .06, .038, .05, .028], wd, bo, seg=8, crease=80, rough=.5); c.blob(ell(a, .058), 60, wd, bo, vox=.03, crease=120, rough=.45); c.tube([a - V([0, 0, .07]), a + V([0, 0, .07])], [.018, .018], GOLD, bo, seg=6, metal=.7, rough=.3, kind="metal")
    bhand(c, -1, WOOD_, 1.75, 260, .8, .05, nail="#8a6236", tips="#8a6236", vein=WOOD_, thick=.95); bhand(c, 1, "#f1ece0", 1.75, 260, .8, .05, nail="#f1ece0", tips="#d8d2c4", vein="#f1ece0", thick=1.05, kind="cloth")
    # script pages pinned all over the bare side
    rs = np.random.RandomState(3)
    def page(p, n, w, h, r, bd, curl=.04):
        n = V(n, float); n /= np.linalg.norm(n); x = np.cross([0, 1, 0], n); x /= np.linalg.norm(x); y = np.cross(n, x); B_ = np.stack([x, y, n], 1) @ rotm(0, 0, r); n0 = len(c.parts)
        sheet(c, [[[w * u, h * (v - .5), curl * (1 - v) ** 2 * (1 + u) + .006] for v in (0, .35, 1)] for u in (-.5, .5)], lambda v: hexc("#f4edd6") * (0.928 + 0.064 * vnoise(v, 9, 1))[:, None], bd, .004, True, out=[0, 0, -3], kind="cloth")
        for i in range(4): yy = h * (.36 - .19 * i); c.box([-w * .03 * (i % 2), yy, .0085 + curl * (.5 - yy / h) ** 2], [w * (.76 - .2 * (i % 3 == 2)), h * .045, .003], "#3a3340" if i else "#b3202f", bd, bevel=0)
        c.lathe([(.014, 0), (.014, .01), (.001, .02)], "#c23a2c", bd, [0, h * .45, .006], (90, 0, 0), 5, rough=.3, kind="glass"); xf(c, n0, B_, p); [q.__setitem__("W", c.weights(q["v"], bd)) for q in c.parts[n0:]]
    for a, y, r, w, h in ((-.5, cy + .08, 8, .15, .19), (-1.3, cy + .0, -12, .15, .19), (-2.3, cy + .06, 6, .16, .2), (-.7, cy - .22, -9, .14, .18), (-1.7, cy - .26, 14, .15, .19), (-.35, hy + .02, 5, .14, .18)): p, n_ = D.at(a, y, .012); page(p, n_, w, h, r, "torso_noarm")
    for a, y, r_ in ((-.5, hy - .3, 1.28), (-1.1, hy - .42, 1.44), (-1.7, hy - .3, 1.28), (-2.4, hy - .45, 1.48), (-.8, hy - .66, 1.72), (-1.9, hy - .68, 1.74)): page([math.sin(a) * .25 * r_, y, math.cos(a) * .2 * r_], (math.sin(a), .1, math.cos(a)), .17, .22, 10 * math.sin(a * 9), "skirt0.85", .06)
    # a length of the house curtain for a cape, gold fringe trailing on the boards
    A = np.linspace(1.75, TAU - 1.0, 19); rows = [(ny + .03, .13, .13), (ny - .1, .26, .22), (cy, .33, .3), (hy, .4, .42), (hy - .5, .5, .58), (.225, .579, .738), (.22, .58, .74), (.05, .62, .9)]; G = np.zeros((19, 8, 3))
    for i, a in enumerate(A):
        for j, (y, rx, rz) in enumerate(rows): u = j / 7; fo = 1 + (.05 + .1 * u) * pleat(a, 17); G[i, j] = [math.sin(a) * rx * fo, y, math.cos(a) * rz * fo - .02]
    n0 = len(c.parts); sheet(c, G, lambda v: hexc(CURT) * (0.805 + 0.22 * vnoise(v * V([1, .25, 1]), 9, 3))[:, None], "skirt0.55", .022, True, out=[0, 1.4, 0], crease=80); q = c.parts[n0]; jj = np.tile(np.arange(8), 38); q["c"] = np.where((jj[:, None] >= 6), hexc(GOLD) * (0.84 + 0.16 * vnoise(q["v"], 25, 2))[:, None], q["c"]); q["c"][len(jj) // 2:] *= .5
    c.tube([G[0, 0] + V([0, .02, 0]), G[0, 0] * V([.8, 1, 0]) + V([0, .0, .15]), G[-1, 0] * V([.6, 1, 0]) + V([-.02, -.02, .16]), G[-1, 0] + V([0, .02, 0])], [.018] * 4, GOLD, (2, 3), seg=5, kind="metal", metal=.5, rough=.4)
    # one stockinged leg and a buckled shoe, one wooden leg
    o = 11; c.tube([J[o] + V([0, .04, 0]), lerp(J[o], J[o + 1], .5), J[o + 1] + V([0, .1, 0]), J[o + 1] + V([0, .06, 0])], [.1, .12, .1, .07], cl(.55), "legL", seg=9, kind="cloth", crease=80, tint=CLO); c.tube([J[o + 1] + V([0, .1, 0]), lerp(J[o + 1], J[o + 2], .3), lerp(J[o + 1], J[o + 2], .95)], [.07, .075, .045], noisy("#f1ece0", 9, .15), "legL", seg=8, kind="cloth", crease=90)
    boot(c, 1, noisy("#26232b", 9, .3), 1.55, top=.12, tris=170, sole="#a02232"); c.box(J[13] + V([0, .02, .1]), [.09, .07, .03], GOLD, 13, (-30, 0, 0), .006, metal=.8, rough=.25, kind="metal")
    o = 14; c.tube([lerp(J[o], J[o + 1], t) for t in (-.05, .1, .3, .6, .85, .95)], [.05, .075, .06, .08, .05, .03], wd, 14, seg=9, crease=80, rough=.5); c.blob(ell(J[15], .065), 60, wd, 15, vox=.03, crease=120); c.tube([lerp(J[15], J[16], t) for t in (.05, .15, .4, .75, 1.0)], [.03, .055, .07, .045, .035], wd, 15, seg=9, crease=80, rough=.5)
    c.blob(U(ell(V([J[16][0], .05, .08]), [.06, .05, .13]), ell(J[16], .055), k=.03), 110, wd, 16, vox=.028, crease=90, rough=.5)
    edges(c)
    for g in (1, -1): spill(c, P(g * .044, .028, .17), .16, GRN, .35)
    return c


# ====================================================================== the Signalman
@person
def signalman():
    """bones 11 to 16 are two limbs growing from the back: 11 the arm, 12 the blade at its end, 13 the blade halfway along it (14, 15, 16 on the other side)"""
    J = skel(2.6, sh=.2, hip=.1, up=.33, fo=.33, leg=.52, neck=.12, ang=24, lean=.03)
    hy, cy, ny = J[0][1], J[2][1], J[3][1]
    for g, o in ((1, 11), (-1, 14)): J[o] = [g * .14, ny - .12, -.2]; J[o + 1] = [g * .98, ny + .98, -.34]; J[o + 2] = [g * .56, ny + .42, -.3]
    c = Char("signalman", J)
    COAT, PIPE, BRASS, REDP, WHT, MUD = "#2c3a58", "#e8a02c", "#d4a448", "#d2362a", "#f2ecdc", "#5a5042"
    s = 1.5; hc = J[4] + V([0, .1, .03]) * s
    P, F = dead(c, hc, s, "#bfc8bb", neck=J[3] + V([0, -.03, .02]), nr=1.0, long=.006, jaw=1.08, square=1.0, chin=1.15, cheek=1.9, hollow=1.8, brow=2.0, age=1.1, proj=1.05, shade="#34403f", brows="#77776c", bw=1.5, bshape=(-.004, .001, 0), smile=-.4)
    # two lenses for eyes, one stop, one go
    for g, col, hot in ((1, "#ff3a20", "#ffd0a0"), (-1, "#38e06a", "#e0ffd0")):
        e = P(g * .037, .009, .082); c.lathe([(.022 * s, -.012 * s), (.027 * s, -.006 * s), (.027 * s, .008 * s), (.021 * s, .01 * s)], noisy("#3a3432", 20, .3), 4, e, (90, 0, 0), 22, metal=.6, rough=.35, kind="metal", crease=42)
        c.lathe([(.021 * s, .006 * s), (.012 * s, .013 * s), (.0002, .015 * s)], lambda v, e=e, col=col, hot=hot: lerp(hexc(hot), hexc(col), ss(.0, .022, np.linalg.norm(v - e - V([0, 0, .015 * s]), axis=1))[:, None]), 4, e, (90, 0, 0), 22, emis=1.0, kind="glass", crease=110); raw(c)
    for g in (1, -1): # a stationmaster's mustache, waxed
        for i, (w_, dy, k) in enumerate(((.011, 0, 1), (.0095, -.006, .9))): tress(c, [P(g * .002, -.049 + dy, .099), P(g * .018, -.051 + dy, .1), P(g * .04, -.057 + dy * .6, .09), P(g * .06, -.05 + dy * .2, .074), P(g * .072, -.034, .07), P(g * .068, -.026, .074)], w_ * s * .8, "#74746a", 4, n=13, th=.7, out=P(0, -.06, 0), k=k, tip=.04, seed=3 + i)
    # pillbox cap over cropped gray hair, a lamp clipped to the front
    t = P(0, .068, -.012); navy = noisy("#26314a", 9, .4)
    c.loft([(t + V([0, y, z]), a, b, -8) for y, z, a, b in ((-.03, 0, .137, .157), (.03, .002, .14, .16), (.12, -.008, .146, .166), (.14, -.012, .13, .148), (.142, -.012, .06, .06))], navy, 4, seg=18, crease=48, kind="cloth")
    c.loft([(t + V([0, y, 0]), a, b, -8) for y, a, b in ((-.026, .139, .159), (-.022, .147, .167), (.03, .149, .169), (.034, .141, .161))], noisy(REDP, 14, .25), 4, seg=18, cap=(False, False), crease=50, kind="cloth")
    peak(c, lambda x, y, z: t + rotm(-8, 0, 0) @ V([x, y - .02, z]), "#16161a", 4, (.147, .167), .085, .05)
    c.lathe([(.046, 0), (.051, .007), (.046, .014), (.037, .013), (.034, .023), (.02, .032), (.001, .035)], BRASS, 4, t + V([0, .075, .165]), (80, 0, 0), 20, metal=.8, rough=.25, kind="metal", crease=45)
    scalp(c, F, lambda a: .05 - .075 * ss(1.05, 1.3, np.abs(a)) - .04 * ss(1.4, 2.2, np.abs(a)), lambda a, u: .005 + .003 * ss(1.2, 2.4, np.abs(a)), "#85836f", n=44, m=8)
    # the coat: to the ground, double breasted, wide skirts, the edges piped in amber
    b = "skirt0"
    def body(v):
        W = np.zeros((len(v), 17)); y = v[:, 1]; h1 = ss(hy - .1, hy + .25, y); h2 = ss(hy + .3, cy, y); W[:, 0] = 1 - h1; W[:, 1] = h1 * (1 - h2); W[:, 2] = h1 * h2; return W
    wool = cloth(COAT, MUD, .02, .8, .8, var=.2, streak=.16)
    def fold(a, u): k = ss(.45, 1, u); q = 1 + (.02 + .12 * k) * pleat(a + .12 * math.sin(3 * a), 13) * (.3 + .7 * k); return q * (1 - .22 * k * max(0, 1 - (min(a, TAU - a) / .22) ** 2)) * (1 - (.06 * abs(math.sin(6.5 * a)) if u > .99 else 0))
    prof = [(ny + .02, .12, .115, .01), (ny - .05, .22, .16, 0), (ny - .13, .3, .2, 0), (cy + .02, .305, .22, .01), ((cy + hy) / 2, .255, .195, .005), (hy + .08, .27, .21, 0), (hy - .12, .34, .28, 0), (hy - .45, .44, .38, 0), (hy - .85, .56, .5, 0), (hy - 1.12, .64, .58, 0), (.08, .7, .64, 0)]
    S = coat(c, prof, wool, body, seg=42, fold=fold, hemd=.12, cap=(True, False))
    # a stiff stand collar, piped, open a finger's width at the throat
    CG = np.array([[[math.sin(a) * r, y + .012 * math.cos(a), .012 + z_ + math.cos(a) * r * .95] for y, r, z_ in ((ny - .02, .128, 0), (ny + .03, .118, .004), (ny + .085, .116, .01), (ny + .115, .121, .012))] for a in np.linspace(.16, TAU - .16, 22)])
    sheet(c, CG, lambda v: wool(v) * 1.25, (2, 3), .012, True, out=[0, ny, 0], crease=90); c.tube([p_ + V([0, .003, 0]) for p_ in CG[:, 3]], [(.0085, .0075)] * 22, lambda v: hexc(PIPE) * np.ones((len(v), 1)), (2, 3), seg=5, ref=(0, 1, 0), kind="cloth", crease=100)
    def piped(v): return hexc(PIPE) * (0.84 + 0.16 * vnoise(v, 20, 2))[:, None]
    ring = [S.at(a, .17, .006)[0] for a in np.linspace(.12, TAU - .12, 46)]; c.tube(ring, [(.016, .012)] * 46, piped, body, seg=4, ref=(0, 1, 0), kind="cloth", crease=70)
    patch(c, S, -.55, .42, ny - .1, hy + .1, lambda v: wool(v) * 1.22, body, 7, 6, .012, .03, shape=lambda u, v: ((.12 * v if u == 0 else -.1 * v if u == 1 else 0), 0))
    for g in (1, -1):
        studs(c, [S.at(g * (.42 - .1 * i / 4), lerp(ny - .2, hy + .2, i / 4), .04) for i in range(5)], .027, BRASS, body, 7)
        c.tube([S.at(g * .13, y, .012)[0] for y in np.linspace(hy + .02, .17, 10)], [(.014, .012)] * 10, piped, body, seg=4, kind="cloth", crease=70)
        patch(c, S, g * .62, g * 1.15, hy - .1, hy - .24, lambda v: wool(v) * 1.3, body, 5, 3, .02, .03); c.tube([S.at(g * q, hy - .245, .03)[0] for q in np.linspace(.62, 1.15, 5)], [.009] * 5, piped, body, seg=4)
        # shoulder cape boards with a brass number plate
        sheet(c, [[[g * (.1 + .27 * u), ny + .03 - .06 * u - .13 * u * u, .02 + (.17 + .03 * u) * math.sin(w_)] for u in (0, .4, .8, 1)] for w_ in np.linspace(-1.4, 1.4, 7)], lambda v: wool(v) * 1.3, (2, 5 if g > 0 else 8), .024, True, out=[0, ny - .5, 0], crease=60)
        c.tube([[g * .372, ny - .16, .02 + .2 * math.sin(w_)] for w_ in np.linspace(-1.4, 1.4, 7)], [.012] * 7, piped, (2, 5 if g > 0 else 8), seg=4)
        bsleeve(c, g, (.115, .095, .09), wool, 10, .9, cuff=lambda v: wool(v) * 1.35, trim=PIPE, bell=1.1, puff=1.05)
        bhand(c, g, "#e9e3d2", 1.95, 260, .85, .1, nail="#c9c2ae", tips="#b9b2a0", vein="#c9c2ae", thick=1.05, kind="leather", thumb=.4)
    c.loft([([0, y, .0], a, d) for y, a, d in ((hy + .17, .262, .2), (hy + .165, .282, .222), (hy + .07, .286, .226), (hy + .065, .265, .205))], noisy("#4a3022", 10, .5), 1, seg=20, cap=(False, False), power=2.2, crease=45, kind="leather")
    c.box([0, hy + .12, .23], [.11, .1, .025], BRASS, 1, bevel=.008, metal=.8, rough=.3, kind="metal")
    # he never leaves the rails: flanged wheels under the hem
    ir = steel("#6a6560", "#8a4a26", .8)
    for x in (.36, -.36):
        for z in (.34, -.34): c.lathe([(.001, -.05), (.14, -.05), (.14, .0), (.17, .005), (.17, .03), (.001, .03)][::1], ir, 0, [x, .15, z], (0, 0, 90 if x < 0 else -90), 14, metal=.65, rough=.4, kind="metal", crease=40)
    for z in (.34, -.34): c.tube([[-.42, .15, z], [.42, .15, z]], [.035, .035], ir, 0, seg=6, metal=.6, rough=.45, kind="metal")
    # the points lever he leans on
    w = J[10]; ax = V([-.05, -.96, .2]); ax /= np.linalg.norm(ax); a = w + V([-.05, -.12, .05]); p0, p1 = a - ax * 1.05, a + ax * .92
    c.tube([p0, lerp(p0, p1, .15), lerp(p0, p1, .6), p1], [.026, .03, .036, .045], noisy(REDP, 9, .35), 10, seg=8, metal=.2, rough=.4, kind="metal"); c.tube([p0 + ax * .22, p0 - ax * .04], [.036, .036], steel("#c9c6bc", "#8a7a60", .4), 10, seg=8, metal=.8, rough=.2, kind="metal")
    z_ = V([0, -ax[2], ax[1]]); z_ = -z_ if z_[2] < 0 else z_
    c.tube([p0 + ax * .3 + z_ * .05, p0 + ax * .1 + z_ * .085, p0 - ax * .02 + z_ * .06], [.012] * 3, BRASS, 10, seg=5, metal=.7, rough=.3, kind="metal"); c.tube([p0 + ax * .34 + z_ * .045, p0 + ax * 1.3 + z_ * .055], [.009] * 2, "#8a857c", 10, seg=4, metal=.6, rough=.4, kind="metal")
    n0 = len(c.parts); c.lathe([(.001, .1), (.09, .08), (.16, .02), (.17, -.03), (.001, -.03)], ir, 10, seg=14, metal=.6, rough=.45, kind="metal", crease=40); studs(c, [([math.sin(q) * .12, .055, math.cos(q) * .12], (math.sin(q) * .4, 1, math.cos(q) * .4)) for q in np.arange(5) * TAU / 5], .02, "#b9aa88", 10, 5); xf(c, n0, np.eye(3), p1 + V([0, .03, 0]))
    c.box(lerp(p0, p1, .3) + V([0, 0, .05]), [.2, .13, .02], WHT, 10, (12, 0, 0), .006, metal=.2, rough=.4, kind="metal"); c.box(lerp(p0, p1, .3) + V([0, 0, .062]), [.14, .025, .01], "#23202a", 10, (12, 0, 0), 0)
    # hand lamp: red one way, green the other
    w = J[7]; L = w + V([.05, -.52, .06]); n0 = len(c.parts); tin = steel("#3a4048", "#8a4a26", .5)
    c.box([0, 0, 0], [.22, .3, .22], tin, 7, bevel=.02, metal=.6, rough=.4, kind="metal"); c.lathe([(.16, .15), (.165, .17), (.1, .23), (.1, .26), (.06, .29), (.001, .3)], tin, 7, seg=10, metal=.6, rough=.4, kind="metal", crease=45); c.lathe([(.13, -.19), (.135, -.15), (.11, -.15)], tin, 7, seg=10, metal=.6, rough=.4, kind="metal", crease=45)
    c.tube([[-.1, .16, 0], [-.11, .34, 0], [-.05, .42, 0], [.05, .42, 0], [.11, .34, 0], [.1, .16, 0]], [.011] * 6, BRASS, 7, seg=5, metal=.7, rough=.3, kind="metal")
    for an, col, hot in ((0, "#ff3018", "#ffd8a0"), (180, "#2fe060", "#dcffd8"), (90, "#ff3018", "#ffd8a0"), (270, "#2fe060", "#dcffd8")):
        R = rotm(0, an, 0); k0 = len(c.parts); c.lathe([(.084, .0), (.09, .025), (.074, .03)], BRASS, 7, [0, 0, 0], (90, 0, 0), 12, metal=.75, rough=.28, kind="metal", crease=42)
        c.lathe([(.076, .018), (.05, .045), (.001, .055)], lambda v, col=col, hot=hot: lerp(hexc(hot), hexc(col), ss(.0, .07, np.hypot(v[:, 0], v[:, 1]))[:, None]), 7, [0, 0, 0], (90, 0, 0), 12, emis=1.0, kind="glass", crease=110); raw(c); xf(c, k0, R, R @ V([0, 0, .11]))
    xf(c, n0, rotm(0, 20, 0), L)
    # out of the back: two iron limbs, and four signal blades with their colored glass
    c.blob(U(ell([0, ny - .1, -.17], [.2, .17, .09]), *[ell([g * .14, ny - .12, -.21], .085) for g in (1, -1)], k=.05), 160, lambda v: mix_(hexc("#2b2024") * (0.9 + 0.24 * vnoise(v, 12, 2))[:, None], "#7a3038", .6 * ss(.5, .7, vnoise(v, 10, 5))), "torso_noarm", vox=.03, rough=.3, kind="flesh", crease=120)
    for g, o in ((1, 11), (-1, 14)):
        A, M_, E = J[o], J[o + 2], J[o + 1]; d = (E - A) / np.linalg.norm(E - A); sd = np.cross(d, V([0, 0, 1.0])); sd /= np.linalg.norm(sd)
        for q in (1, -1): c.tube([A + sd * .05 * q, lerp(A, M_, .5) + sd * .062 * q + V([0, 0, -.05]), M_ + sd * .055 * q, lerp(M_, E, .5) + sd * .045 * q + V([0, 0, -.02]), E + sd * .03 * q], [.03, .027, .026, .022, .02], ir, o, seg=6, metal=.6, rough=.42, kind="metal")
        for i in range(8): t0, t1 = i / 8, (i + 1) / 8; q = 1 if i % 2 else -1; c.tube([lerp(A, E, t0) + sd * .05 * q, lerp(A, E, t1) - sd * .045 * q], [.012, .012], ir, o, seg=4, metal=.6, rough=.42, kind="metal", cap=(False, False))
        for j_, ln, fish, bo in ((E, .98, False, o + 1), (M_, .74, True, o + 2)):
            c.lathe([(.001, -.07), (.075, -.065), (.085, -.03), (.085, .03), (.075, .065), (.001, .07)], ir, bo, j_, (90, 0, 0), 11, metal=.6, rough=.4, kind="metal", crease=42); studs(c, [(j_ + V([0, 0, .07]), (0, 0, 1))], .034, BRASS, bo, 7)
            n0 = len(c.parts); w0, w1 = .095, .135; nx = 7
            ed = [(0.02 + ln * i / nx) for i in range(nx + 1)]
            for i in range(nx): # painted plank by plank: red with a white bar, a notch in the lower ones
                x0, x1 = ed[i], ed[i + 1]; col = WHT if i == nx - 2 else (REDP if not fish else PIPE); a0, a1 = lerp(w0, w1, i / nx), lerp(w0, w1, (i + 1) / nx)
                pts = [[x0, -a0], [x1, -a1], [x1, a1], [x0, a0]]
                if i == nx - 1 and fish: pts = [[x0, -a0], [x1, -a1], [x1 - .1, 0], [x1, a1], [x0, a0]]
                n = len(pts); v = np.array([[x, y, z] for z in (.016, -.016) for x, y in pts]); F = ([(0, i_, i_ + 1) for i_ in range(1, n - 1)] if n == 4 else [(0, 1, 2), (0, 2, 4), (4, 2, 3)]); F = F + [tuple(x + n for x in f_[::-1]) for f_ in F] + [q for i_ in range(n) for q in ((i_, i_ + n, (i_ + 1) % n + n), (i_, (i_ + 1) % n + n, (i_ + 1) % n))]
                v[:n, 2] += 0; back = lambda v, col=col: hexc(col) * (0.89 + 0.12 * vnoise(v, 9, 6))[:, None]
                c.add(v, F, lambda v, bk=back: mix_(bk(v), "#6a3a22", .12 * ss(.55, .8, vnoise(v, 7, 8))), bo, crease=30, rough=.4, kind="metal", metal=.15)
            c.tube([[.0, 0, -.03], [ln * .97, 0, -.026]], [.018, .012], ir, bo, seg=5, metal=.6, rough=.45, kind="metal")
            for q, (col, hot) in enumerate((("#ff3018", "#ffd0a0"), ("#2fe060", "#e0ffd8"))): # the glass on the short side of the pivot
                pc = V([-.17 - .0 * q, .11 - .22 * q, 0]); c.tube([pc + V([math.sin(k) * .088, math.cos(k) * .088, 0]) for k in np.linspace(0, TAU, 12)], [.017] * 12, ir, bo, seg=5, metal=.6, rough=.4, kind="metal", cap=(False, False))
                for z in (1, -1): c.lathe([(.08, 0), (.05, .02), (.001, .028)], lambda v, pc=pc, col=col, hot=hot: lerp(hexc(hot), hexc(col), ss(.0, .06, np.hypot(v[:, 0] - pc[0], v[:, 1] - pc[1]))[:, None]), bo, pc, (90 * z, 0, 0), 11, emis=1.0, kind="glass", crease=110); raw(c)
            c.tube([[-.02, .06, 0], [-.1, .12, 0]], [.02, .02], ir, bo, seg=5, kind="metal", metal=.6); c.tube([[-.02, -.06, 0], [-.1, -.12, 0]], [.02, .02], ir, bo, seg=5, kind="metal", metal=.6)
            r_ = -8 if bo % 3 == 0 or bo == 12 else -14; xf(c, n0, (np.diag([g, 1, 1]) if g > 0 else rotm(0, 180, 0)) @ rotm(0, 0, r_), j_ + V([0, 0, .03]))
        c.tube([A + V([0, 0, .05]), lerp(A, E, .5) + V([g * .04, 0, .06]), E + V([0, 0, .05])], [.008] * 3, "#b9aa88", o, seg=4, metal=.6, rough=.4, kind="metal")
    edges(c)
    spill(c, L + V([0, 0, .3]), .55, "#ff4a28", .8); spill(c, P(.037, .009, .16), .13, "#ff5030", .6); spill(c, P(-.037, .009, .16), .13, "#50ff80", .6)
    return c


# ====================================================================== the Hush
@person
def hush():
    """a dust sheet with nothing standing under it. kind 10 is cloth that can be seen through; bones 11 to 16 move the hem"""
    J = skel(3.0, sh=.2, hip=.2, up=.38, fo=.36, leg=.5, neck=.12, ang=34)
    for g, o in ((1, 11), (-1, 14)): J[o] = [g * .26, 1.42, .0]; J[o + 1] = [g * .36, .8, .02]; J[o + 2] = [g * .42, .25, .04]
    c = Char("hush", J); hy, cy, ny = J[0][1], J[2][1], J[3][1]
    def W_(v):
        W = np.zeros((len(v), 17)); y = v[:, 1]; ys = [hy - .35, hy + .1, cy - .12, ny - .1, ny + .16]; lv = []
        up = [ss(ys[i], ys[i + 1], y) for i in range(4)]
        W[:, 0] = 1 - up[0]; W[:, 1] = up[0] * (1 - up[1]); W[:, 2] = up[0] * up[1] * (1 - up[2]); W[:, 3] = up[0] * up[1] * up[2] * (1 - up[3]); W[:, 4] = up[0] * up[1] * up[2] * up[3]
        l = ss(-.22, .22, v[:, 0]); a = W[:, 0].copy(); d1, d2, d3 = ss(1.5, 1.0, y), ss(.95, .55, y), ss(.5, .15, y); W[:, 0] = a * (1 - d1)
        for g, o in ((l, 11), (1 - l, 14)): W[:, o] = a * d1 * (1 - d2) * g; W[:, o + 1] = a * d2 * (1 - d3) * g; W[:, o + 2] = a * d3 * g
        return W
    def arm_w(o):
        def f(v): W = c.w_near(v, (o, o + 1, o + 2), 4); k = ss(.12, .34, np.abs(v[:, 0])); return W * k[:, None] + W_(v) * (1 - k)[:, None]
        return f
    # the sheet: held up from inside, like a tent, by hands. Each prop is a point it is stretched over
    tops = [(-.36, 3.0, -.03), (.34, 2.84, -.1), (.05, 2.72, .17)]; Q = lambda dy: .13 + .22 * (1 - np.exp(-np.maximum(dy, 0) / .1)) + .1 * np.maximum(dy, 0); DY = np.linspace(0, 6, 1500); QY = Q(DY)
    props = [(.44, 2.2, .02), (-.46, 2.02, .06), (.24, 1.82, .3), (-.26, 1.56, .34), (.64, 1.5, -.08), (-.7, 1.26, -.02), (.02, 2.0, -.36), (.36, 1.06, .5), (-.38, .9, .5), (-.34, 1.44, -.5), (.44, .95, -.56), (.9, .8, .1), (-.94, .7, .12)]
    N = 72; YB = 2.34; Y = np.concatenate([np.linspace(YB, 1.76, 27), np.linspace(1.7, .7, 13), np.linspace(.6, .1, 6), [.03, .008]]); A = np.arange(N) * TAU / N; A = A - .62 * np.sin(A - .1); sa, ca = np.sin(A), np.cos(A)
    def wall(y):
        r = np.full(N, .1)
        for k_, (x, py, z) in enumerate(tops + props):
            if y > py: continue
            q = Q(py - y) if k_ < 3 else .03 + .14 * (py - y) ** .8; along = x * sa + z * ca; off = x * ca - z * sa; h = q * q - off * off; far = np.where(h > 0, along + np.sqrt(np.maximum(h, 0)), along - 3 * (np.abs(off) - q)); k = .05; r = np.maximum(r, far) + k * .25 * np.maximum(0, 1 - np.abs(r - far) / k) ** 2
        return r
    Rb = wall(YB); G = []
    for t in (.02, .14, .27, .4, .52, .63, .73, .82, .9, .96): # the roof of it sags between the hands that hold it
        X, Z = sa * Rb * t, ca * Rb * t; H = np.max([py - np.interp(np.hypot(X - x, Z - z), QY, DY) for x, py, z in tops], 0); G.append(np.stack([X, np.maximum(H, YB + .02), Z], 1))
    for i, y in enumerate(Y):
        u = ss(2.2, .1, y); fo = 1 + (.0 + .11 * u) * np.array([pleat(a + .2 * math.sin(2 * a + 1), 12, .7) for a in A]) + .04 * u * np.sin(3 * A + 1.7 + y); r = wall(y) * fo; G.append(np.stack([sa * r, np.full(N, y) + (.05 * np.sin(4 * A) if i == len(Y) - 1 else 0), ca * r], 1))
    G = np.array(G)
    # the face: only dents, too low for a head and set askew. two hollows, and a mouth pulled in as if by breath, longer than a mouth is
    FX, EY, MY = .03, 2.2, 1.95; eye = lambda x, y: np.hypot((np.abs(x - FX) - .07) / .04, (y - EY + .3 * (np.abs(x - FX) - .07)) / (.036 + .012 * (y < EY))); mou = lambda x, y: np.hypot((x - FX) / (.05 + .12 * np.clip(MY - y, -.1, .1)), (y - MY) / .115)
    f_ = (G[..., 2] > .06) & (G[..., 1] > 1.6); gx, gy = G[..., 0] - FX, G[..., 1]; bump = lambda x, y, a, b: np.exp(-((np.abs(gx) - x) / a) ** 2 - ((gy - y) / b) ** 2); G[..., 2] -= f_ * (.06 * np.exp(-eye(G[..., 0], gy) ** 3) + .09 * np.exp(-mou(G[..., 0], gy) ** 3) - .034 * bump(0, 2.135, .02, .05) - .022 * bump(.06, 2.262, .05, .02) - .024 * bump(.095, 2.105, .036, .032) - .016 * bump(0, 1.8, .05, .03) + .014 * bump(.1, 1.98, .03, .06))
    LACE = "#a49fca"
    def paint(v):
        n = vnoise(v, 6, 3); k = hexc(LACE) * (.66 + .38 * n)[:, None]; k = mix_(k, "#4f6488", .7 * ss(1.8, .1, v[:, 1])); k = mix_(k, "#a89a78", .08 * ss(.6, .8, vnoise(v, 4, 8)))
        on = (v[:, 2] > .06) & (v[:, 1] > 1.6); d = np.minimum(eye(v[:, 0], v[:, 1]), mou(v[:, 0], v[:, 1])); k = mix_(k, "#2b3550", on * .8 * ss(1.55, 1.02, d)); k = mix_(k, "#070b12", on * .98 * ss(1.08, .9, d)); k = mix_(k, "#cfcbe8", on * .5 * ss(1.0, .3, np.hypot((v[:, 0] - FX) / .16, (v[:, 1] - 2.08) / .27)) * ss(1.3, 1.9, d))
        return mix_(k, "#3f3f3c", .8 * ss(.22, .0, v[:, 1] + .1 * (n - .5)))
    shell(c, G, paint, W_, kind="veil", rough=.8, crease=110); vp = c.parts[-1]; S = Surf(vp)
    # wings of more sheet, hung from raised nothing, torn along the bottom
    for g, o in ((1, 5), (-1, 8)):
        a, e, w = J[o], J[o + 1], J[o + 2]; end = w + (w - e) * .7; line = curve([V([g * .2, 2.36 if g > 0 else 2.2, -.04]), a + V([g * .12, .0, 0]), lerp(a, e, .6), e, lerp(e, w, .5), w, end], 11); GG = np.zeros((11, 7, 3))
        for i, p in enumerate(line):
            t = i / 10; ln = (.5 + 1.0 * math.sin(t * math.pi * .8 + .3)) * (.8 + .2 * math.sin(i * 2.4)) * (1 - .25 * t)
            for j in range(7): u = j / 6; GG[i, j] = p + V([-g * .2 * u * t, -ln * u, -.02 - .12 * u + .1 * u * math.sin(i * 1.5)])
        sheet(c, GG, paint, arm_w(o), .012, True, out=[0, 1.5, .6], kind="veil", rough=.8, crease=110)
        c.tube(line, [.05, .055, .05, .045, .04, .036, .034, .032, .03, .028, .02], paint, arm_w(o), seg=7, kind="veil", crease=120)
        for k, (x, y) in enumerate(((0, .02), (-.05, -.12), (-.1, -.27))): stillhand(c, end + V([g * (.03 + x), y, .02 + .02 * k]), rotm(8, 14 * g, -g * (112 + 14 * k)), 1.0, o + 2)
    # and the rest of them, under the cloth and holding its hem
    rs = np.random.RandomState(5)
    for x, y, z in props:
        d = V([x, 0, z]); d = d / np.linalg.norm(d); p, n_ = S.at(math.atan2(d[0], d[2]), y - .06, .006); x_ = np.cross([0, 1, 0], n_); x_ /= np.linalg.norm(x_); stillhand(c, p, np.stack([x_, np.cross(n_, x_), n_], 1) @ rotm(-10, 0, rs.uniform(-25, 25)), 1.12, W_)
    for (x, y, z), r in zip(tops, (12, -16, 4)): stillhand(c, V([x, y + .015, z]), rotm(-8, 10 * r, r), 1.25, W_, "#d6dfe2")
    for a, y, r in ((.0, 1.28, 8), (.55, 1.55, -30), (-.62, 1.2, 24), (.2, .78, -12), (-1.5, 1.78, 16), (1.4, 1.1, -26), (2.4, 1.6, 6), (-2.3, .9, -14), (3.1, 1.3, 0)):
        p, n_ = S.at(a, y, .004); x_ = np.cross([0, 1, 0], n_); x_ /= np.linalg.norm(x_); stillhand(c, p, np.stack([x_, np.cross(n_, x_), n_], 1) @ rotm(0, 0, r), 1.0, W_)
    for i in range(9): a = i * TAU / 9 + .3; p, n_ = S.at(a, .13, -.0); x_ = np.cross([0, 1, 0], n_); x_ /= np.linalg.norm(x_); stillhand(c, p + V([0, -.05, 0]) + n_ * .02, np.stack([x_, np.cross(n_, x_), n_], 1) @ rotm(16, 0, 180 + rs.uniform(-20, 20)), .95, W_)
    # breath in the mouth
    def glow(ce, rx, ry, hot, cold, n=22): # light far back in a hollow, brightest in the middle
        A_ = np.arange(n) * TAU / n; rr = np.repeat([0, .35, .7, 1], [1, n, n, n]); v = np.vstack([[0, 0, 0]] + [[rx * r * math.sin(a), ry * r * math.cos(a), -.02 * r * r] for r in (.35, .7, 1) for a in A_]) + ce; F = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [t for k in range(2) for i in range(n) for x, y in [(1 + k * n + i, 1 + k * n + (i + 1) % n)] for t in ((x, y + n, x + n), (x, y, y + n))]
        c.add(v, F, lambda _: lerp(hexc(hot), hexc(cold), ss(.05, 1, rr)[:, None]), W_, emis=lambda _: 1 - .35 * ss(.5, 1, rr), crease=150, kind="flesh"); q = c.parts[-1]; q["n"] = np.tile([0, 0, 1.0], (len(v), 1)); q["raw"] = q["still"] = True
    m_ = S.ray((FX, MY - .01, 3), (0, 0, -1), .022)[0]; glow(m_, .03, .08, "#c9f1ff", "#1f5f8a")
    for g in (1, -1): glow(S.ray((FX + g * .07, EY - .002, 3), (0, 0, -1), .02)[0], .017, .016, "#f2fdff", "#57b4e0", 14)
    edges(c, .4, .3)
    return c


def stillhand(c, p, M, s, bind, col="#c9d2d4"):
    """a small flat hand, fingers up along M's y, palm along its z"""
    n0 = len(c.parts); s *= 1.35; f = [ell([0, 0, 0], [.03, .036, .012])]
    for i in range(4): x = -.024 + i * .016; f.append(cone([x, .026, 0], [x * 1.5, .026 + [.045, .056, .054, .042][i], .003], .0082, .006))
    f += [cone([-.024, -.008, .002], [-.052, .026, .008], .009, .006), cone([0, -.02, 0], [0, -.075, -.008], .019, .017)]
    c.blob(U(*f, k=.004), 112, noisy(col, 22, .3), 0, vox=.0062, kind="skin", rough=.5, crease=110)
    q = c.parts[-1]; q["v"] = q["v"] * s; xf(c, n0, M, p); q["W"] = c.weights(q["v"], bind)


# ====================================================================== the Carousel
@person
def carousel():
    """the ride itself. It turns as a whole. bone 0 the deck and pole, 1 the drum with four faces, 2 the canopy, 5 to 16 four strings of bulbs from its rim"""
    J = [[0, .3, 0], [0, 1.2, 0], [0, 2.5, 0], [0, 3.3, 0], [0, 3.7, 0]]; R0 = 1.5
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; x, z = math.sin(a), math.cos(a); J += [[x * R0, 2.5, z * R0], [x * R0 * 1.02, 2.0, z * R0 * 1.02], [x * R0 * 1.03, 1.5, z * R0 * 1.03]]
    c = Char("carousel", J); c.near, c.budget = ([0, 1.9, 0], .9), 21900; RED, CREAM, GOLD, TEAL, INK = "#c02c38", "#f5e8c6", "#e2a93a", "#23808a", "#2a1c22"
    gold = lambda v: mix_(hexc(GOLD) * (0.79 + 0.2 * vnoise(v, 10, 3))[:, None], "#6a4a20", .22 * ss(.5, .8, vnoise(v, 7, 7)))
    warm = lambda v: lerp(hexc("#fff0b8"), hexc("#ffb648"), .5 * np.ones(len(v)))[:, None] if False else np.tile(hexc("#ffd070"), (len(v), 1))
    def bulb(p, r, bd, lit=True): (c.lathe([(.001, -r), (r * .9, -r * .42), (r * .9, r * .42), (.001, r)], "#ffdf96" if lit else "#4a4438", bd, p, (0, 0, 0), 6 if r < .045 else 7, emis=1.0 if lit else 0, crease=150, rough=.15, kind="glass"), c.parts[-1].__setitem__("still", True)); (raw(c) if lit else None)
    pol = lambda a, r, y: V([math.sin(a) * r, y, math.cos(a) * r])
    # deck: boards in rings, a skirting of painted panels, wheels like clock parts underneath
    c.lathe([(.001, .42), (.5, .42), (.5, .425), (1.22, .42), (1.26, .4), (1.27, .36)], lambda v: hexc("#8d5a3a") * (0.77 + 0.2 * vnoise(v * V([1, 1, 1]), 5, 2) + .25 * (np.sin(np.hypot(v[:, 0], v[:, 2]) * 60) > .4))[:, None], 0, seg=32, crease=40, rough=.6)
    n = 32; Rg = []
    for y, r in ((.38, 1.275), (.35, 1.31), (.33, 1.3), (.18, 1.24), (.16, 1.26), (.13, 1.25), (.12, 1.1)): Rg.append([pol(i * TAU / n, r, y) for i in range(n)])
    def skirt(v):
        a = np.arctan2(v[:, 0], v[:, 2]); k = np.where((np.floor((a + math.pi + .01) / TAU * 16).astype(int) % 2)[:, None], hexc(TEAL), hexc(RED)); k = k * (0.84 + 0.16 * vnoise(v, 8, 3))[:, None]; on = (v[:, 1] > .325) | (v[:, 1] < .17); return np.where(on[:, None], gold(v), k)
    shell(c, Rg, skirt, 0, crease=40, rough=.4, kind="metal", metal=.1)
    for i in range(16):
        a = (i + .5) * TAU / 16; p = pol(a, 1.285, .255); c.tube([pol(a - .11, 1.285, .255), pol(a, 1.3, .31), pol(a + .11, 1.285, .255), pol(a, 1.28, .2), pol(a - .11, 1.285, .255)], [.012] * 5, gold, 0, seg=4, cap=(False, False), metal=.6, rough=.35, kind="metal")
        c.lathe([(.045, 0), (.03, .012), (.001, .014)], "#a8d4d8", 0, pol(a, 1.275, .255), (90, math.degrees(a), 0), 6, rough=.1, kind="glass", metal=.3); q = c.parts[-1]; q["v"] = (q["v"] - pol(a, 1.275, .255)) @ np.eye(3) + pol(a, 1.275, .255)
        bulb(pol(i * TAU / 16, 1.31, .345), .036, 0, i % 5 != 3)
    ir = steel("#5a5552", "#8a4a26", .8)
    for i in range(8):
        a = i * TAU / 8 + .2; Rm = rotm(0, math.degrees(a), 0); n0 = len(c.parts); c.lathe([(.001, -.04), (.12, -.04), (.13, 0), (.12, .04), (.001, .04)], ir, 0, seg=12, metal=.6, rough=.45, kind="metal", crease=40); xf(c, n0, Rm @ rotm(0, 0, 90), pol(a, 1.02, .13))
    # the pole: turned brass, a barber's twist
    c.lathe([(.16, .42), (.2, .46), (.2, .5), (.13, .56), (.1, .64), (.1, .8), (.13, .84), (.1, .88), (.1, 3.0)], gold, 0, seg=14, metal=.65, rough=.3, kind="metal", crease=50)
    for k in range(3): c.tube([pol(k * TAU / 3 + t * 5.2, .105, .9 + t * .35) for t in np.linspace(0, 1, 12)], [.03] * 12, noisy(RED, 9, .3), 0, seg=5, kind="glass", rough=.25)
    # the drum: four plaster faces round a barrel organ, pipes for teeth
    c.lathe([(.12, 1.18), (.5, 1.24), (.56, 1.3), (.56, 1.36), (.46, 1.42), (.44, 2.2), (.52, 2.26), (.58, 2.3), (.58, 2.38), (.4, 2.44), (.12, 2.5)], lambda v: np.where(((v[:, 1] < 1.4) | (v[:, 1] > 2.22))[:, None], gold(v), hexc("#5a1a28") * (0.87 + 0.2 * vnoise(v, 8, 1))[:, None]), 1, seg=24, crease=40, rough=.4, metal=.2, kind="metal")
    PL = "#f0e2cc"; plaster = lambda v: mix_(hexc(PL) * (0.87 + 0.12 * vnoise(v, 7, 2))[:, None], "#7a5a4a", .8 * (np.abs(vnoise(v, 7, 11) - .5) < .012))
    for k in range(4): # each has its own mood
        an = k * 90; Rm = rotm(0, an, 0); n0 = len(c.parts); up = (1, -.5, .6, -1)[k]
        # porcelain, gilt on the lip and brow, a crack mended with gold. Pipes stand in the open mouth
        fs = 3.05; hc = V([0, 1.885, .335]); look = [dict(smile=.9, brow=1.0, tilt=.05), dict(smile=-.9, brow=2.4, tilt=.2), dict(smile=.2, brow=.8, tilt=-.1), dict(smile=-.5, brow=1.8, tilt=.1)][k]; gm = [(.027, .024), (.026, .021), (.0205, .029), (.029, .018)][k]
        k0 = len(c.parts); Pf = singer(c, hc, fs, "#f3e9d8", 1, None, mouth=gm, jaw_=.45, drop=lambda q: q[:, 2] < .0, ears=False, dens=.5, thin=1250, throat=False, lips="#d9a23c", shade="#8b7a72", inner="#1c0d10", eyes="#7fe028", age=.2, hollow=.7, cheek=1.3, full=.95, chin=1.0, w=1.03, sink=.4, **look)
        for q in c.parts[k0:]:
            if abs(q["m"][0, 4] * 255 - KIND["skin"]) < .5: q["m"] = q["m"].copy(); q["m"][:, 4] = KIND["glass"] / 255; q["m"][:, 0] = .28
        face_ = Surf(*[q for q in c.parts[k0:] if len(q["v"]) > 500][:1]); on_ = lambda x, y, l=.004: face_.ray((hc[0] + x * fs, hc[1] + y * fs, 3), (0, 0, -1), l)[0]
        ib, ob = ((.0, .003), (-.006, .006), (.006, -.005), (-.004, .003))[k]
        for g in (1, -1):
            pts = curve([(g * .012, .0255 + ib), (g * .028, .032), (g * .042, .032 + ob * .5), (g * .056, .024 + ob)], 9); c.tube([on_(x, y, .003) for x, y in pts], [(.0044 * fs * max(.15, math.sin(math.pi * (.15 + .8 * i / 8))), .0016 * fs) for i in range(9)], gold, 1, seg=6, ref=(0, 0, 1), metal=.6, rough=.28, kind="metal", crease=110)
        cr_ = [[(.02, .085), (.027, .066), (.022, .054), (.034, .043)], [(-.05, .06), (-.036, .05), (-.04, .036)], [(.058, -.01), (.05, -.026), (.054, -.042), (.046, -.056)], [(-.012, .09), (-.018, .07), (-.01, .058), (-.016, .046)]][k]
        c.tube([on_(x, y, .001) for x, y in curve(cr_, 7)], [.004, .0065, .005, .0065, .005, .004, .0015], gold, 1, seg=5, metal=.6, rough=.28, kind="metal", crease=110)
        for i in range(-3, 4):
            u = i / 3.6; x = u * Pf.mw; h = Pf.mh * math.sqrt(1 - u * u) * .97; z = Pf.mz - .012 - 6 * x * x; pp = lambda dy: hc + V([x, Pf.my + dy, z]) * fs; r = Pf.mw * fs / 3.6 * .46
            c.tube([pp(-h), pp(h * (.1 + .25 * abs(u))), pp(h * (.2 + .25 * abs(u))), pp(h)], [r, r, r * .7, r * 1.02], lambda v: gold(v) * 1.1, 1, seg=5, cap=(False, False), metal=.7, rough=.25, kind="metal", crease=80)
        spill(c, hc + V([0, Pf.my - .01, .08]) * fs, .22, GRN, .35, a=k0)
        # a turned colonnette in each corner between them
        c.lathe([(.05, 1.42), (.052, 1.47), (.03, 1.5), (.024, 1.56), (.036, 1.66), (.026, 1.8), (.022, 2.02), (.036, 2.07), (.03, 2.1), (.052, 2.14), (.055, 2.22)], gold, 1, [.33, 0, .33], (0, 0, 0), 9, metal=.65, rough=.3, kind="metal", crease=60)
        bulb([0, 2.27, .54], .045, 1, k != 2)
        xf(c, n0, Rm); [q.__setitem__("W", c.weights(q["v"], 1)) for q in c.parts[n0:]]
    # canopy: sixteen gores that sag between ribs, a scalloped valance, boards with mirrors and bulbs all round
    n = 64; T_ = [(3.42, .06), (3.3, .2), (3.1, .52), (2.93, .92), (2.8, 1.3), (2.72, 1.62)]; Rg = [[pol(i * TAU / n, r * (1 - .05 * u * (1 - abs(math.sin(8 * (i * TAU / n))))), y - .07 * u * (1 - u) * 4 * abs(math.sin(8 * (i * TAU / n)))) for i in range(n)] for (y, r), u in zip(T_, np.linspace(0, 1, 6))]
    def stripe(v): a = np.arctan2(v[:, 0], v[:, 2]) + math.pi; k = np.floor(a / TAU * 16 + 1e-6).astype(int) % 2; c_ = np.where(k[:, None], hexc(RED), hexc(CREAM)); return mix_(c_ * (0.86 + 0.16 * vnoise(v, 6, 2))[:, None], "#5a4636", .6 * ss(.55, .8, vnoise(v, 4, 9)))
    v = np.array(Rg); F, P_, C_ = [], [], [] # each gore with its own corners, so that stripes stay sharp
    hole = {(5, 3), (5, 4), (11, 2), (11, 3), (2, 4)}
    for i in range(16):
        b0 = len(P_)
        for r_ in range(6):
            for j in range(5): P_.append(v[r_, (i * 4 + j) % n]); C_.append(i)
        for r_ in range(5):
            if (i, r_) in hole: continue
            for j in range(4): a = b0 + r_ * 5 + j; F += [(a, a + 5, a + 6), (a, a + 6, a + 1)]
    P_, F, C_ = np.array(P_), np.array(F), np.array(C_); ccol = np.where((C_ % 2)[:, None], hexc(RED), hexc(CREAM)); no = np.cross(P_[F[:, 1]] - P_[F[:, 0]], P_[F[:, 2]] - P_[F[:, 0]]); F = np.where((no[:, 1] < 0)[:, None], F[:, ::-1], F)
    dirty = lambda k: (lambda v: mix_(ccol * (0.88 + 0.16 * vnoise(v, 6, 2))[:, None], "#5a4636", .65 * ss(.52, .8, vnoise(v, 4, 9))) * k)
    c.add(P_, F, dirty(1), 2, crease=60, kind="cloth"); c.add(P_ - V([0, .02, 0]), F[:, ::-1], dirty(.4), 2, crease=60, kind="cloth")
    for i in range(16): a = i * TAU / 16; c.tube([pol(a, r * 1.0, y + .015) for y, r in T_], [.02, .02, .022, .022, .022, .02], gold, 2, seg=4, metal=.5, rough=.35, kind="metal", cap=(False, True))
    for i in range(16): # rounding boards
        a0, a1 = i * TAU / 16, (i + 1) * TAU / 16; am = (a0 + a1) / 2; R = rotm(0, math.degrees(am), 0); w = 1.64 * 2 * math.sin(TAU / 32); n0 = len(c.parts); z = 1.64 * math.cos(TAU / 32); tl = {4: 9, 9: -14}.get(i, 0)
        X = np.linspace(-.5, .5, 5); sheet(c, [[[x * w, y, z + .02] for y in (.13, -.1, -.13 - .075 * abs(math.cos(x * math.pi)))] for x in X], lambda v, i=i: np.where(((v[:, 1] < -.09))[:, None], hexc(RED if i % 2 == 0 else TEAL) * 1.05, hexc(TEAL if i % 2 == 0 else "#8a2030")) * (0.86 + 0.16 * vnoise(v + i, 8, 4))[:, None], 2, .035, True, out=[0, 0, -2], kind="metal", metal=.1, rough=.4)
        c.tube([[-.5 * w, .13, z + .03], [.5 * w, .13, z + .03]], [.024, .024], gold, 2, seg=5, metal=.6, rough=.35, kind="metal"); c.tube([[-.5 * w, -.09, z + .03], [.5 * w, -.09, z + .03]], [.014, .014], gold, 2, seg=4, metal=.6, rough=.35, kind="metal")
        c.lathe([(.095, 0), (.09, .018), (.072, .02), (.07, .012)], gold, 2, [0, .02, z + .035], (90, 0, 0), 8, metal=.6, rough=.3, kind="metal", crease=45); c.lathe([(.072, .012), (.001, .016)], "#cfe9ee", 2, [0, .02, z + .035], (90, 0, 0), 8, metal=.55, rough=.08, kind="glass")
        xf(c, n0, R @ rotm(0, 0, tl), V([0, 2.68 - abs(tl) * .004, 0])); bulb(pol(a0, 1.685, 2.82), .05, 2, i not in (3, 8, 13)); bulb(pol(am, 1.69, 2.83), .04, 2, i % 6 != 4)
    c.tube([pol(a, 1.6, 2.66) for a in np.linspace(0, TAU, 33)], [.03] * 33, ir, 2, seg=5, cap=(False, False))
    for i in range(8): a = i * TAU / 8 + TAU / 16; c.tube([pol(a, .1, 2.55), pol(a, 1.6, 2.66)], [.024, .02], ir, 2, seg=5)
    # crown: gilded onion, a tin pennant
    c.lathe([(.07, 3.36), (.17, 3.42), (.19, 3.46), (.1, 3.5), (.13, 3.56), (.17, 3.64), (.13, 3.74), (.05, 3.82), (.025, 3.9), (.02, 4.12), (.001, 4.13)], gold, 3, seg=14, metal=.65, rough=.28, kind="metal", crease=50)
    sheet(c, [[[.02 + x, 4.1 - y - .05 * x, .035 * math.sin(x * 14)] for y in (0, .16 - .2 * x * (x < .5))] for x in np.linspace(0, .5, 7)], noisy(RED, 9, .3), 3, .012, True, kind="metal")
    # strings of bulbs that hang and swing out
    for k in range(4):
        o = 5 + 3 * k; a = math.pi / 4 + k * math.pi / 2; pts = curve([pol(a, R0 * 1.06, 2.62), J[o + 1], J[o + 2], np.array(J[o + 2]) + V([0, -.55, 0])], 15); wb = lambda v, o=o: c.w_near(v, (o, o + 1, o + 2), 5)
        c.tube(pts, [.011] * 15, INK, wb, seg=4)
        for i in range(1, 15, 2): bulb(pts[i] + V([0, -.02, 0]), .042, o + min(2, i // 5), (i + k) % 7 != 3)
    edges(c)
    for i in range(8): spill(c, pol(i * TAU / 8, 1.8, 2.8), .6, "#ffb648", .5)
    for k in range(4): spill(c, pol(k * math.pi / 2, .9, 1.85), .5, GRN, .5)
    return c


@person
def ridehorse():
    """a carved horse on its brass pole with its rider grown into it. bone 0 the body, 1 the rider, 2 to 4 neck and head, 5 to 16 the legs"""
    J = [[0, 1.02, 0], [0, 1.28, -.08], [0, 1.18, .4], [0, 1.5, .62], [0, 1.72, .74], [.13, .92, .4], [.14, .6, .5], [.14, .3, .4], [-.13, .92, .4], [-.14, .6, .5], [-.14, .3, .4], [.15, .95, -.46], [.16, .62, -.4], [.16, .32, -.6], [-.15, .95, -.46], [-.16, .62, -.4], [-.16, .32, -.6]]
    c = Char("ridehorse", J); c.dens, c.budget, c.near = .72, 8800, ([0, 1.75, .6], .5); IVO, GOLD, RED, TEAL, MANE = "#efe3c8", "#e2a93a", "#c02c38", "#23808a", "#3a2430"; V3 = lambda k: V(J[k], float)
    gold = noisy(GOLD, 12, .45)
    def paint(v): # chipped paint over carved wood
        g = hexc("#8a5a34") * (0.8 + 0.24 * vnoise(v * V([20, 20, 3]), 1, 4))[:, None]; k = hexc(IVO) * (0.862 + 0.136 * vnoise(v, 6, 2))[:, None]; k = mix_(k, "#b9a68a", .5 * ss(.8, .3, v[:, 1])); return np.where((vnoise(v, 9, 7) * .7 + vnoise(v, 27, 8) * .3 > .64)[:, None], g, k)
    body = U(ell([0, 1.04, .02], [.21, .235, .5]), ell([0, 1.1, .36], [.19, .25, .2]), ell([0, 1.08, -.42], [.2, .24, .22]), cone([0, 1.2, .42], [0, 1.52, .64], .16, .105), k=.07)
    rblob(c, body, 520, paint, lambda v: c.w_near(v, (0, 2, 3), 4) * 1.0, vox=.03, rough=.35, kind="glass", crease=120)
    hd = U(ell([0, 1.7, .7], [.085, .115, .12]), cone([0, 1.68, .76], [0, 1.5, 1.0], .085, .055), ell([0, 1.485, 1.01], [.06, .055, .06]), *[cone([g * .05, 1.78, .66], [g * .075, 1.91, .63], .03, .008) for g in (1, -1)], k=.03)
    hd = sub(hd, cone([-.07, 1.485, 1.08], [.07, 1.485, 1.08], .02, .02), cone([0, 1.49, 1.1], [0, 1.53, .93], .018, .014), k=.012)
    rblob(c, hd, 380, paint, (3, 4), vox=.019, rough=.35, kind="glass", crease=115, keep=lambda v: ss(.8, 1.0, v[:, 2]))
    for i in range(6): c.box([(i - 2.5) * .016, 1.512 - .012 * abs(i - 2.5) * .3, 1.055 - .004 * abs(i - 2.5)], [.013, .024, .014], "#e9d9a4", 4, (20, 0, 0), 0); c.box([(i - 2.5) * .016, 1.47, 1.05 - .004 * abs(i - 2.5)], [.013, .022, .014], "#e9d9a4", 4, (-10, 0, 0), 0)
    for g in (1, -1):
        c.blob(ell([g * .078, 1.725, .76], [.022, .027, .027]), 40, "#ff5a30", 4, vox=.013, emis=1.0, crease=130); raw(c); c.tube([[g * .07, 1.76, .71], [g * .09, 1.765, .76], [g * .072, 1.735, .81]], [.01, .016, .008], paint, 4, seg=5)
        # carved legs, knees high, gilt hooves
        for o, up in ((5, 1), (11, 0)):
            q = o if g > 0 else o + 3; a, k, f_ = V3(q), V3(q + 1), V3(q + 2); hoof = f_ + V([0, -.13, .03 if up else .06])
            rblob(c, U(ell(a, [.095, .15, .12]), cone(a, k, .09, .055), ell(k, .058), cone(k, f_, .05, .034), ell(f_, .042), cone(f_, hoof, .034, .045), k=.025), 190, paint, lambda v, q=q: np.where((v[:, 1] > V3(q)[1] + .06)[:, None], c.w_near(v, (0, q), 3), c.w_near(v, (q, q + 1, q + 2), 5)), vox=.022, rough=.35, kind="glass", crease=115)
            c.tube([hoof + V([0, .035, -.004]), hoof + V([0, -.02, .01]), hoof + V([0, -.055, .016])], [.046, .06, .07], gold, q + 2, seg=8, metal=.6, rough=.3, kind="metal", crease=50)
        # bridle, breast strap with bells
        c.tube([[g * .09, 1.64, .82], [g * .095, 1.74, .68], [0, 1.84, .66]], [(.012, .02)] * 3, RED, 4, seg=4, kind="leather"); c.tube([[g * .075, 1.56, .93], [g * .16, 1.5, .62], [g * .16, 1.42, .3]], [(.009, .02)] * 3, RED, (4, 2), seg=4, kind="leather")
    for i in range(9): # mane: carved flames, leaning back
        t = i / 8; p = lerp(V([0, 1.86, .66]), V([0, 1.3, .3]), t) + V([0, .02 * math.sin(i * 2), -.03 * math.sin(t * 3.1)]); c.tube([p + V([0, 0, .06]), p + V([.03 * math.sin(i * 2.4), .05, -.04]), p + V([.06 * math.sin(i * 2.4), .02, -.14]), p + V([.07 * math.sin(i * 2.4), .06, -.24])], [(.05, .05), (.055, .045), (.035, .03), (.003, .003)], noisy(MANE, 14, .6), (3, 4, 2), seg=6, kind="hair", crease=100)
    for i in range(5): x = (i - 2) * .035; c.tube([[x * .4, 1.2, -.6], [x, 1.24, -.76], [x * 1.6, 1.0, -.9], [x * 2.2, .68 + .06 * (i % 2), -.84 - .05 * i % 2]], [.04, .05, .04, .004], noisy(MANE, 14, .6), 0, seg=5, kind="hair", crease=100)
    c.tube([[math.sin(q) * .205, 1.1 + math.cos(q) * .24, .42 - .08 * math.cos(q)] for q in np.linspace(0, TAU, 17)], [(.035, .014)] * 17, RED, (0, 2), seg=5, ref=(0, 0, 1), cap=(False, False), kind="leather")
    for q in (-.9, -.45, 0, .45, .9): minibell(c, [math.sin(math.pi + q) * .22, 1.07 + math.cos(math.pi + q) * .25, .54 + .02 * math.cos(q)], .035, (0, 2), GOLD, (0, 0, 0), 6)
    # saddle and cloth, scalloped and jeweled
    sheet(c, [[[math.sin(q) * (.235 + .02 * abs(q)), 1.06 + math.cos(q) * .235 - .05 * (1 if abs(q) > 1.8 else 0) * abs(math.cos(z * 14)), z] for q in np.linspace(-1.95, 1.95, 13)] for z in np.linspace(-.3, .2, 6)], lambda v: np.where(((np.abs(v[:, 0]) > .2) & (v[:, 1] < 1.03) | (v[:, 2] < -.26) | (v[:, 2] > .16))[:, None], hexc(GOLD), hexc(TEAL)) * (0.84 + 0.16 * vnoise(v, 9, 2))[:, None], 0, .02, True, out=[0, 1.06, -.05], kind="cloth", crease=60)
    c.blob(U(ell([0, 1.3, -.06], [.15, .05, .2]), ell([0, 1.37, -.27], [.13, .08, .04]), ell([0, 1.36, .13], [.06, .07, .04]), k=.05), 150, noisy("#6a2a24", 9, .5), 0, vox=.03, kind="leather", rough=.4, crease=110)
    # the brass pole it runs on
    c.tube([[0, .12, .16], [0, 1.0, .16], [0, 2.0, .16], [0, 2.75, .16]], [.026] * 4, gold, 0, seg=8, metal=.7, rough=.25, kind="metal")
    c.tube([[.026 * math.sin(q * 1.05), .15 + .0425 * q, .16 + .026 * math.cos(q * 1.05)] for q in range(61)], [.0095] * 61, "#f0c45a", 0, seg=4, metal=.7, rough=.25, kind="metal", cap=(False, False), crease=100)
    # the rider: legs gone into the wood, hands gone into the brass, paint creeping up to the ribs
    CL = "#c9862e"; hy = 1.3
    def rcol(v): k = hexc(CL) * (0.83 + 0.2 * vnoise(v, 8, 3))[:, None]; k = np.where((np.floor(v[:, 0] * 22) % 2 == 0)[:, None], k * .72, k); return np.where((v[:, 1] < 1.44 + .1 * vnoise(v, 9, 5))[:, None], paint(v), k)
    rblob(c, U(ell([0, 1.42, -.1], [.15, .16, .12]), ell([0, 1.68, -.06], [.165, .18, .12]), *[cone([g * .1, 1.36, -.06], [g * .24, 1.16, .1], .085, .075) for g in (1, -1)], *[cone([g * .24, 1.16, .1], [g * .25, .92, .02], .07, .045) for g in (1, -1)], k=.06), 420, rcol, lambda v: (lambda t: np.stack([1 - t, t] + [t * 0] * 15, 1))(ss(1.28, 1.42, v[:, 1])), vox=.026, kind="cloth", crease=115)
    for g in (1, -1):
        s_ = V([g * .17, 1.78, -.05]); e_ = V([g * .24, 1.56, .08]); h_ = V([g * .02, 1.62 + .05 * g, .16]); c.tube([s_ + V([-g * .06, .02, 0]), s_, lerp(s_, e_, .5), e_, lerp(e_, h_, .5), h_], [.05, .066, .06, .055, .048, .034], rcol if False else noisy(CL, 9, .5), 1, seg=8, kind="cloth", crease=90)
        c.blob(U(ell(h_, [.045, .05, .05]), k=.01), 50, lambda v: mix_(hexc(PALE) * np.ones((len(v), 1)), GOLD, .7 * np.ones(len(v))), 1, vox=.025, metal=.3, kind="metal", crease=120)
    s = 1.12; hc = V([0, 2.02, .04]); MR = rotm(-14, 0, 8); P = singer(c, hc, s, "#cfd6c2", 1, MR, mouth=(.022, .026), tris=1300, neck=(V([0, 1.8, -.04]), .055), drop=lambda q: q[:, 1] > .085, cheek=1.8, hollow=1.8, jaw=.9, brow=1.4, tilt=.14, emis=.04, ears=False, dens=.5, thin=1100); fangs(c, P, MR, s, 1, 5, 4, .009)
    hat = curve([(0, .055, -.02), (0, .1, -.026), (.004, .16, -.036), (.012, .24, -.054), (.03, .33, -.082), (.05, .415, -.118)], 12); a_ = np.arange(18) * TAU / 18; hr_ = np.interp(np.linspace(0, 1, 12), [0, .12, .5, 1], [.137, .125, .07, .012])
    for h_, col_ in ((0, RED), (1, "#efe3c8")): # a jester's cone, wound in two colors
        G = np.array([[hc + hat[i] + V([math.sin(q) * hr_[i], 0, math.cos(q) * hr_[i]]) for q in (h_ * math.pi + i * .33 + np.linspace(0, math.pi, 8))] for i in range(12)]); sheet(c, G.transpose(1, 0, 2), col_, 1, .004, "none", out=hc + V([0, .15, -.04]), crease=120)
    c.loft([(hc + V([0, y, -.022]), a, b) for y, a, b in ((.03, .139, .144), (.033, .147, .152), (.066, .144, .149), (.069, .134, .139))], gold, 1, seg=20, cap=(False, False), metal=.6, rough=.3, kind="metal", crease=50); minibell(c, hc + V([.056, .372, -.128]), .042, 1, GOLD, (0, 0, 12), 9)
    nr_ = 60; B0 = hc + V([0, -.155, -.03]); PR = np.array([[B0 + V([math.sin(q) * r_, .016 * math.sin(q * 10) * j - .012 * j, math.cos(q) * r_ * .95]) for j, r_ in ((0, .055), (1, .15))] for q in np.linspace(0, TAU, nr_ + 1)])
    for up in (1, -1): sheet(c, PR + V([0, .003 * up, 0]), "#f3ead0" if up > 0 else "#b8ad95", 1, .004, "none", out=B0 - V([0, 3 * up, 0]), crease=110)
    edges(c)
    for g in (1, -1): spill(c, V([g * .13, 1.725, .8]), .2, "#ff6a30", .7)
    return c
