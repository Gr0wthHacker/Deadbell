"""Bosses, the marked one and the dog."""
from cast import *  # noqa
from cast import BUILD, person  # noqa


@person
def sexton():
    J = skel(2.75, sh=0.21, hip=0.105, up=0.29, fo=0.28)
    k = 2.75 / 1.75
    c = Char("sexton", J)
    CO = "#4b5560"
    h = head(c, "#a3b0aa", 1.7, gaunt=1.4, eyes=SICK, mouth=1.0, tris=320, jaw=1.1, nose=1.3)
    P = lambda x, y, z: h + V([x, y, z]) * 1.7
    strands(c, h, 1.7, "#c9ccc0", 11, 0.42, r=0.026)
    # gravekeeper's hat
    t = P(0, 0.07, -0.01)
    c.loft([(t + V([0, 0.0, 0]), 0.17, 0.19, -6), (t + V([0, -0.03, 0.0]), 0.4, 0.42, -6), (t + V([0, -0.012, 0.0]), 0.41, 0.43, -6), (t + V([0, 0.035, 0]), 0.185, 0.205, -7), (t + V([0, 0.09, -0.004]), 0.178, 0.198, -7), (t + V([0, 0.2, -0.02]), 0.165, 0.18, -9), (t + V([0.0, 0.26, -0.03]), 0.12, 0.125, -14)],
           lambda v: np.where(((v[:, 1] > t[1] + 0.03) & (v[:, 1] < t[1] + 0.1) & (np.hypot(v[:, 0], v[:, 2] - t[2]) < 0.22))[:, None], hexc("#7a6a48"), hexc("#363c42") * (0.8 + 0.5 * vnoise(v, 6, 1))[:, None]), 4, seg=18, crease=45,
           fold=lambda a, u: 1 + (0.05 * math.sin(3 * a + 1) if .1 < u < .4 else 0))
    hem = 0.42
    torso(c, 0.33, 0.22, tone(CO, 0.22, 4, 3, base="#6a5c44"), hem=hem, flare=1.7, waist=0.88, fold=0.12, folds=6, seg=26, skirt=0.75, ragged=0.22, neck=0.12, slit=0.25, chestd=1.05, hemd=0.14)
    # caped shoulders
    ny = J[3][1]
    c.loft([([0, ny + 0.06, -0.015], 0.15, 0.15), ([0, ny - 0.05, -0.01], 0.27, 0.2), ([0, ny - 0.14, 0], 0.39, 0.26), ([0, ny - 0.34, 0], 0.46, 0.31), ([0, ny - 0.5, -0.01], 0.49, 0.34)], tone("#3a424b", 0.25, 5, 7, base=None), "torso", seg=22, hem=0.1, cap=(False, False), fold=lambda a, u: 1 + 0.08 * u * math.sin(6 * a) - (0.16 * u if min(a, 6.283 - a) < 0.3 else 0) - (0.08 * abs(math.sin(5.5 * a)) if u > .95 else 0))
    for s in (1, -1):
        sleeve(c, s, (0.115, 0.1, 0.1), tone(CO, 0.2, 5), seg=10, to=0.85); hand(c, s, tone("#a3b0aa"), 1.95, tris=150, claw=1.0)
        leg(c, s, (0.14, 0.11, 0.095), tone("#3d3f44"), seg=8); big_boot(c, s, 1.75)
    belt(c, 0.3, 0.215, J[0][1] + 0.08, "#5c4630", 0.045, IRON)
    # ring of keys, soil on the chest
    c.bell([0.0, J[2][1] - 0.03, 0.27], 0.06, "torso_noarm", "#7d8f7a", (10, 0, 0), 8)
    # spade in the right hand, held along the forearm line
    w, e = J[10], J[9]
    a = V([w[0] - 0.05, w[1] - 0.12, w[2] + 0.02])
    ax = V([-0.08, -0.55, 0.62]); ax /= np.linalg.norm(ax)
    p0, p1 = a - ax * 0.75, a + ax * 0.85
    c.tube([p0, (p0 + p1) / 2, p1], [0.026, 0.026, 0.028], tone("#7d6444", 0.2, 16), 10, seg=7)
    c.tube([p0 + V([0.11, 0, 0]), p0, p0 - V([0.11, 0, 0])], [0.024] * 3, tone("#7d6444"), 10, seg=6)
    up = np.cross(ax, V([1, 0, 0])); up /= np.linalg.norm(up)
    vs, fs = [], []
    prof = [(-0.02, 0.04, 0.0), (0.03, 0.15, 0.0), (0.25, 0.165, 0.015), (0.4, 0.13, 0.03), (0.5, 0.02, 0.045)]
    for th in (0.014, -0.014):
        for l, ww, b in prof:
            for x, dz in ((-1, 0.035), (0, 0), (1, 0.035)): vs.append(p1 + ax * l + V([x * ww, 0, 0]) + up * (b + dz + th))
    n = len(prof)
    for i in range(n - 1):
        for j in range(2):
            q, r_, d, e_ = i * 3 + j, i * 3 + j + 1, i * 3 + j + 3, i * 3 + j + 4; o = n * 3
            fs += [(q, r_, e_), (q, e_, d), (o + q, o + e_, o + r_), (o + q, o + d, o + e_)]
        for j in (0, 2):
            q, d, o = i * 3 + j, i * 3 + j + 3, n * 3
            fs += [(q, d, o + d), (q, o + d, o + q)] if j == 0 else [(q, o + d, d), (q, o + q, o + d)]
    v_ = np.array(vs); nn = np.cross(v_[fs[0][1]] - v_[fs[0][0]], v_[fs[0][2]] - v_[fs[0][0]])
    if nn @ up < 0: fs = [f[::-1] for f in fs]
    c.add(vs, fs, lambda v: hexc("#8e979a") * (0.65 + 0.55 * vnoise(v, 9, 2))[:, None] * np.where((vnoise(v, 12, 9) > 0.62)[:, None], V([0.9, 0.6, 0.42]), 1), 10, rough=0.35, metal=0.65, crease=35)
    # cracked bell hanging from the left fist on a chain
    w = J[7]
    top = w + V([0.05, -0.16, 0.05])
    for i in range(3): c.tube([top + V([0, -0.055 * i, 0]) + V([math.cos(t) * (0.022 if i % 2 else 0.004), math.sin(t) * 0.036, math.cos(t) * (0.004 if i % 2 else 0.022)]) for t in np.linspace(0, 6.283, 7)], [0.008] * 7, IRON, 7, seg=4, metal=0.7, rough=0.4)
    bc = top + V([0, -0.62, 0]); R = 0.33
    prof = [(0.02, 0.44), (0.09, 0.43), (0.19, 0.37), (0.23, 0.25), (0.26, 0.1), (0.35, -0.02), (0.32, -0.02), (0.22, 0.1), (0.18, 0.28), (0.02, 0.36)]
    m0 = len(c.parts)
    c.lathe(prof, lambda v: hexc("#8a7a4e") * (0.6 + 0.6 * vnoise(v, 7, 3))[:, None] * np.where((vnoise(v, 9, 5) > 0.58)[:, None], V([0.62, 1.05, 0.95]), 1), 7, bc, (4, 20, 6), 18, rough=0.4, metal=0.6, crease=50)
    pt = c.parts[m0]; q = pt["v"][pt["f"]].mean(1) - bc  # bite out a wedge and a crack
    an = np.arctan2(q[:, 0], q[:, 2]); keep = ~((np.abs(an - 0.5) < 0.32) & (q[:, 1] < 0.2)) & ~((np.abs(an - 0.5) < 0.16) & (q[:, 1] < 0.32))
    pt["f"] = pt["f"][keep]
    c.blob(ell(bc + V([0, 0.03, 0]), [0.06, 0.08, 0.06]), 40, SICK, 7, vox=0.03, emis=0.6)
    return c


@person
def haulback():
    J = skel(2.45, sh=0.31, hip=0.16, up=0.33, fo=0.32, leg=0.42, neck=0.06, lean=0.08, ang=34)
    c = Char("haulback", J)
    SK = "#8b9d96"
    hy, cy, ny = J[0][1], J[2][1], J[3][1]
    h = head(c, SK, 1.45, gaunt=0.6, eyes=SICK, mouth=0.9, tris=260, jaw=1.45, off=(0, -0.06, 0.12))
    # mountain of back
    bd = U(ell([0, cy + 0.06, -0.06], [0.5, 0.4, 0.36]), ell([0, ny + 0.02, -0.16], [0.4, 0.26, 0.3]), ell([0, hy + 0.1, 0.02], [0.33, 0.28, 0.27]), ell(J[5] + V([0.02, 0.0, 0]), 0.21), ell(J[8] + V([-0.02, 0.0, 0]), 0.21), ell([0.13, cy + 0.12, 0.2], [0.19, 0.14, 0.13]), ell([-0.13, cy + 0.12, 0.2], [0.19, 0.14, 0.13]), k=0.09)
    bd = disp(bd, lambda p: 0.012 * np.sin(p[:, 1] * 24 + np.sin(p[:, 0] * 14) * 2))
    c.blob(bd, 700, lambda v: hexc(SK) * (0.75 + 0.4 * vnoise(v, 6, 3))[:, None] * np.where((np.abs(vnoise(v, 7, 9) - 0.5) < 0.03)[:, None], 0.7, 1), "torso", vox=0.036, rough=0.6)
    # torn conductor's overalls
    c.loft([([0, cy - 0.1, 0.0], 0.42, 0.33), ([0, hy + 0.16, 0.02], 0.36, 0.3), ([0, hy, 0.01], 0.35, 0.29), ([0, hy - 0.2, 0], 0.37, 0.3)], tone("#50606c", 0.22, 6, base="#6a5c44"), "skirt0.7", seg=16, hem=0.06, cap=(False, False), fold=lambda t, u: 1 + 0.05 * math.sin(6 * t) - (0.12 * abs(math.sin(4 * t)) if u in (0, 1) else 0))
    for s in (1, -1):
        o = 5 if s > 0 else 8
        a, e, w = J[o], J[o + 1], J[o + 2]
        c.blob(U(cone(a, e, 0.17, 0.12), ell(a + (e - a) * 0.5 + V([0, 0, 0.05]), 0.14), cone(e, e + (w - e) * 0.4, 0.12, 0.135), cone(e + (w - e) * 0.4, w, 0.135, 0.09), k=0.05), 200, tone(SK, 0.16, 8), "armL" if s > 0 else "armR", vox=0.034)
        hand(c, s, tone(SK), 2.4, tris=150, claw=0.4)
        leg(c, s, (0.2, 0.14, 0.12), tone("#50606c", 0.22, 6, base="#6a5c44"), seg=9); big_boot(c, s, 1.8, top=0.2)
        c.tube([[s * 0.24, cy + 0.0, 0.34], [s * 0.3, ny + 0.02, 0.2], [s * 0.26, ny + 0.25, -0.12], [s * 0.2, cy + 0.2, -0.42]], [(0.045, 0.016)] * 4, tone("#5a4630"), "torso_noarm", seg=5)
        # chains over the shoulders, trailing behind
        pts = [V([s * 0.36, ny + 0.0, 0.16]), V([s * 0.34, ny + 0.24, -0.06]), V([s * 0.33, cy + 0.2, -0.42]), V([s * 0.3, hy + 0.1, -0.42]), V([s * 0.33, 0.5, -0.5]), V([s * 0.36, 0.07, -0.72]), V([s * 0.42, 0.04, -1.02])]
        L = np.cumsum([0] + [np.linalg.norm(pts[i + 1] - pts[i]) for i in range(len(pts) - 1)])
        nl = 17
        for i in range(nl):
            t = L[-1] * i / nl; j = min(len(pts) - 2, int(np.searchsorted(L, t, side="right") - 1)); d = pts[j + 1] - pts[j]; d_ = d / np.linalg.norm(d)
            p = pts[j] + d_ * (t - L[j]); sd = np.cross(d_, V([1, 0, 0]) if i % 2 else V([0, 0.5, 1])); sd /= np.linalg.norm(sd)
            b = "torso_noarm" if j < 3 else (0,)
            c.tube([p + d_ * math.sin(q) * 0.09 + sd * math.cos(q) * 0.045 for q in np.linspace(0, 6.283, 6)], [0.02] * 6, tone("#77706a", 0.25, 20), b, seg=4, metal=0.65, rough=0.45, cap=(False, False))
    # tram bumper: striped beam, coupling, lamps
    by, bz = cy - 0.02, 0.5
    def stripes(v):
        k = ((v[:, 0] * 1.0 + v[:, 1] * 1.0) * 5.2) % 1 < 0.5
        return np.where(k[:, None], hexc("#d9b03a"), hexc("#33302e")) * (0.7 + 0.45 * vnoise(v, 8, 5))[:, None]
    n = 17
    xs = np.linspace(-0.78, 0.78, n); vs, fs = [], []
    for i, x in enumerate(xs):
        zb = bz - 0.2 * (abs(x) / 0.78) ** 2.2
        for yy, zz in ((0.13, -0.05), (0.13, 0.03), (0.07, 0.06), (-0.07, 0.06), (-0.13, 0.03), (-0.13, -0.05)): vs.append([x, by + yy, zb + zz])
    for i in range(n - 1):
        for j in range(6):
            a, b = i * 6 + j, i * 6 + (j + 1) % 6; fs += [(a, b, b + 6), (a, b + 6, a + 6)]
    for i, r in ((0, 1), (n - 1, 0)):
        q = [i * 6 + j for j in range(6)]; t = [(q[0], q[j + 1], q[j]) for j in range(1, 5)]; fs += t if r == 0 else [x[::-1] for x in t]
    v_ = np.array(vs); f_ = np.array(fs); nn = np.cross(v_[f_[4, 1]] - v_[f_[4, 0]], v_[f_[4, 2]] - v_[f_[4, 0]])
    if ((v_[f_[:, :]].mean(1) - np.stack([v_[f_].mean(1)[:, 0], np.full(len(f_), by), np.full(len(f_), bz - 0.05)], 1)) * np.cross(v_[f_[:, 1]] - v_[f_[:, 0]], v_[f_[:, 2]] - v_[f_[:, 0]])).sum() < 0: fs = [x[::-1] for x in fs]
    c.add(vs, fs, stripes, "torso_noarm", crease=30, rough=0.45, metal=0.4)
    c.box([0, by - 0.02, bz + 0.13], [0.16, 0.14, 0.16], tone("#4c4a48", 0.2, 14), "torso_noarm", bevel=0.02, metal=0.6, rough=0.5)
    c.lathe([(0.05, 0.0), (0.11, 0.02), (0.12, 0.06), (0.001, 0.065)], tone("#6d6862", 0.2, 14), "torso_noarm", [0, by - 0.02, bz + 0.2], (90, 0, 0), 12, metal=0.6, rough=0.45, crease=35)
    for s in (1, -1):
        c.lathe([(0.001, 0.05), (0.07, 0.04), (0.085, 0.05), (0.095, 0.0), (0.06, -0.08)], lambda v, s=s: np.where((np.hypot(v[:, 0] - s * 0.42, v[:, 1] - by - 0.21) < 0.075)[:, None], hexc(SICK if s > 0 else "#2f3432"), hexc("#a59a80")), "torso_noarm", [s * 0.42, by + 0.21, bz - 0.06], (86, 0, 0), 12, rough=0.35, metal=0.4, crease=40,
                emis=(lambda v: np.where((np.hypot(v[:, 0] - 0.42, v[:, 1] - by - 0.21) < 0.075), 0.9, 0)) if s > 0 else 0.0)
        c.box([s * 0.5, by, bz - 0.24], [0.07, 0.07, 0.34], tone("#4c4a48"), "torso_noarm", (0, 0, 0), 0.01, metal=0.6, rough=0.5)
    wound(c, [0.1, ny + 0.1, -0.42], 0.1, "torso_noarm", n=(0, 0.4, -1)); wound(c, [-0.16, cy + 0.1, -0.42], 0.08, "torso_noarm", n=(0, 0, -1))
    strands(c, h, 1.45, "#4d534a", 6, 0.14, r=0.014)
    return c


@person
def choir():
    k = 1.25
    J = skel(2.1, sh=0.2, neck=0.09, leg=0.46)
    hy, cy = J[0][1], J[2][1]
    for s, o in ((1, 5), (-1, 8)):  # the arm chain is a second torso, neck and head
        J[o] = [s * 0.17, hy + 0.22, 0.03]; J[o + 1] = [s * 0.36, hy + 0.55, 0.06]; J[o + 2] = [s * 0.45, hy + 0.72, 0.08]
    c = Char("choir", J)
    ROBE, WHITE = "#4a5a72", "#dcdccc"
    def robe(v): return hexc(ROBE) * (0.75 + 0.45 * vnoise(v, 5, 2))[:, None] * (1 - 0.25 * ss(0.6, 0.1, v[:, 1]))[:, None] + hexc("#6a5c44") * (0.35 * ss(0.4, 0.05, v[:, 1]))[:, None]
    # one great skirt
    c.loft([([0, hy + 0.3, 0.0], 0.3, 0.2), ([0, hy + 0.1, 0.0], 0.38, 0.26), ([0, hy - 0.2, 0.0], 0.47, 0.35), ([0, hy - 0.55, 0], 0.58, 0.46), ([0, 0.16, 0], 0.68, 0.56), ([0, 0.05, 0], 0.7, 0.58)], robe, "skirt0.5", seg=30, hem=0.12, fold=lambda t, u: 1 + 0.09 * u * math.sin(10 * t) + 0.04 * u * math.sin(3 * t + 1))
    faces = [(4, V([0, 0, 0]), J[4] + V([0, 0.11, 0.03]), 1.25), (7, V([0, 0, 0]), J[7] + V([0.04, 0.13, 0.03]), 1.15), (10, V([0, 0, 0]), J[10] + V([-0.04, 0.13, 0.03]), 1.15)]
    torso(c, 0.2, 0.14, robe, hem=hy - 0.02, flare=1.2, waist=1.0, fold=0.06, folds=6, seg=16, neck=0.08, skirt=0.1)
    for s, o in ((1, 5), (-1, 8)):
        a, e, w = J[o], J[o + 1], J[o + 2]
        d = (e - a) / np.linalg.norm(e - a)
        c.tube([a - d * 0.1, a + (e - a) * 0.25, a + (e - a) * 0.6, e - d * 0.05, e + d * 0.02, w], [(0.17, 0.13), (0.185, 0.14), (0.19, 0.135), (0.175, 0.115), (0.12, 0.09), (0.065, 0.065)], robe, "armL" if s > 0 else "armR", seg=12, fold=lambda t, u: 1 + 0.05 * math.sin(5 * t))
    for b, _, hc, sc in faces:
        s = 0 if b == 4 else (1 if b == 7 else -1)
        # white singer's collar
        base = J[3] if b == 4 else J[b - 1] * 0.45 + J[b] * 0.55
        tl = -s * 24
        c.loft([(base + V([0, 0.05, 0]), 0.09, 0.09, 0, tl), (base + V([0, -0.02, 0.0]), 0.17, 0.14, 0, tl), (base + V([-s * 0.03, -0.12, 0.0]), 0.23, 0.18, 0, tl), (base + V([-s * 0.05, -0.18, 0.0]), 0.245, 0.195, 0, tl)], tone(WHITE, 0.16, 12), (2, 3) if b == 4 else b - 1, seg=16, hem=0.03, cap=(False, False), fold=lambda t, u: 1 + 0.07 * u * math.sin(8 * t))
        P = lambda x, y, z, hc=hc, sc=sc: hc + rotm(0, s * 24, tl * 0.5) @ (V([x, y, z]) * sc)
        off = (hc - J[b] - V([0, 0.105 * sc, 0.022 * sc]))
        ch_head(c, hc, sc, b, s, tl)
    # joined hands, held out
    for s in (1, -1):
        c.tube([[s * 0.2, cy + 0.06, 0.1], [s * 0.24, cy - 0.14, 0.26], [s * 0.07, cy - 0.16, 0.36]], [0.085, 0.09, 0.1], robe, 2, seg=9, hem=0.05)
        c.blob(U(ell([s * 0.02, cy - 0.12, 0.4], [0.022, 0.06, 0.05]), *[cone([s * 0.02, cy - 0.08 + i * 0.0, 0.38 + i * 0.022], [s * 0.012, cy - 0.0, 0.39 + i * 0.02], 0.012, 0.008) for i in range(4)], k=0.01), 90, tone("#a9b6b0"), 2, vox=0.012)
    c.box([0, cy - 0.2, 0.36], [0.24, 0.02, 0.17], tone("#8a4038"), 2, (24, 0, 0), 0.006)
    c.box([0, cy - 0.185, 0.365], [0.22, 0.018, 0.155], tone("#e6dfc4"), 2, (24, 0, 0), 0.004)
    return c


def ch_head(c, hc, sc, b, s, tl):
    """hooded singer's face with a wide open mouth"""
    M = rotm(0, s * 24, tl * 0.5)
    P = lambda x, y, z: hc + M @ (V([x, y, z]) * sc)
    r = (0, s * 24, tl * 0.5)
    f = U(ell(P(0, 0.02, -0.01), V([0.082, 0.1, 0.095]) * sc, r), ell(P(0, -0.075, 0.03), V([0.055, 0.075, 0.058]) * sc, r), cone(P(0, 0.015, 0.08), P(0, -0.02, 0.1), 0.011 * sc, 0.014 * sc), k=0.04 * sc)
    f = sub(f, ell(P(0, -0.085, 0.085), V([0.032, 0.05, 0.05]) * sc, r), *[ell(P(g * 0.034, 0.014, 0.09), V([0.021, 0.015, 0.02]) * sc, r) for g in (1, -1)], k=0.012 * sc)
    c.blob(f, 300, tone("#b9c4bc", 0.12, 24), b, vox=0.0115 * sc)
    c.blob(ell(P(0, -0.085, 0.052), V([0.03, 0.046, 0.022]) * sc, r), 40, SICK, b, vox=0.013 * sc, emis=0.8)
    for g in (1, -1): c.blob(ell(P(g * 0.034, 0.013, 0.078), 0.013 * sc), 20, SICK, b, vox=0.008 * sc, emis=1.0)
    hd = sub(U(ell(P(0, 0.025, -0.02), V([0.112, 0.128, 0.12]) * sc, r), cone(P(0, -0.07, -0.03), P(0, -0.13, -0.02), 0.09 * sc, 0.1 * sc), k=0.04), ell(P(0, -0.015, 0.09), V([0.076, 0.122, 0.13]) * sc, r), ell(P(0, 0.0, 0), V([0.09, 0.108, 0.1]) * sc, r), k=0.01)
    c.blob(disp(hd, lambda p: 0.004 * np.sin(p[:, 1] * 60)), 260, tone("#3b475c", 0.25, 8), b, vox=0.0155 * sc)


@person
def lamplighter():
    J = skel(2.85, sh=0.15, hip=0.07, up=0.31, fo=0.31, leg=0.55, neck=0.1, ang=22)
    c = Char("lamplighter", J)
    CO = "#5b5548"
    h = head(c, "#aab6ae", 1.45, gaunt=1.5, eyes=SICK, mouth=0.8, tris=300, nose=1.8, jaw=0.85)
    P = lambda x, y, z: h + V([x, y, z]) * 1.45
    strands(c, h, 1.45, "#3f423b", 9, 0.24, r=0.016)
    t = P(0, 0.07, -0.01)
    c.loft([(t, 0.13, 0.15, -5), (t + V([0, -0.004, 0]), 0.23, 0.25, -5), (t + V([0, 0.01, 0]), 0.235, 0.255, -5), (t + V([0, 0.025, 0]), 0.14, 0.158, -5), (t + V([0, 0.08, 0]), 0.138, 0.155, -5), (t + V([0.0, 0.22, -0.01]), 0.128, 0.142, -8), (t + V([0.03, 0.3, -0.025]), 0.15, 0.162, -13), (t + V([0.045, 0.4, -0.045]), 0.16, 0.17, -20), (t + V([0.05, 0.41, -0.05]), 0.1, 0.11, -24)],
           lambda v: np.where(((v[:, 1] > t[1] + 0.02) & (v[:, 1] < t[1] + 0.09) & (np.hypot(v[:, 0], v[:, 2] - t[2]) < 0.17))[:, None], hexc("#8a6a3a"), hexc("#3a3833") * (0.75 + 0.6 * vnoise(v, 7, 1))[:, None]), 4, seg=16, crease=45)
    torso(c, 0.21, 0.15, tone(CO, 0.22, 5, 3, base="#6e604a"), hem=0.75, flare=1.6, waist=0.76, fold=0.13, folds=6, seg=22, skirt=0.8, ragged=0.3, neck=0.1, slit=0.35, hemd=0.12)
    collar(c, 0.115, 0.13, tone("#4a463c"), out=1.6, seg=14)
    for s in (1, -1):
        sleeve(c, s, (0.075, 0.062, 0.06), tone(CO, 0.2, 6), seg=9, cuff=tone("#8a6a3a"), to=0.9); hand(c, s, tone("#aab6ae"), 1.75, tris=140, claw=1.3)
        leg(c, s, (0.095, 0.07, 0.062), tone("#45443f"), seg=8); big_boot(c, s, 1.45, "#3a332d", top=0.34, tris=130)
    belt(c, 0.165, 0.128, J[0][1] + 0.05, "#5c4630", 0.035, BRONZE)

    def lamp(p, r, bind, tilt=(0, 0, 0), lit=False):
        M = rotm(*tilt); q = lambda x, y, z: V(p) + M @ (V([x, y, z]) * r)
        fr = tone("#6d5f45", 0.25, 20)
        c.lathe([(0.5 * r, 0.0), (0.56 * r, 0.08 * r), (0.001, 0.09 * r)], fr, bind, q(0, 0, 0), tilt, 6, rough=0.5, metal=0.6, crease=25)
        c.lathe([(a * r, b * r) for a, b in [(0.42, 0.09), (0.55, 0.95), (0.001, 0.96)]], "#9dff4a" if lit else "#46534f", bind, V(p), tilt, 6, rough=0.12, metal=0.1, crease=25, emis=0.55 if lit else 0.02)
        c.lathe([(a * r, b * r) for a, b in [(0.72, 0.95), (0.7, 1.02), (0.3, 1.3), (0.14, 1.34), (0.14, 1.45), (0.001, 1.46)]], fr, bind, V(p), tilt, 6, rough=0.5, metal=0.6, crease=25)
        for i in range(6):
            a = i * math.pi / 3
            c.tube([q(math.sin(a) * 0.45, 0.06, math.cos(a) * 0.45), q(math.sin(a) * 0.58, 0.97, math.cos(a) * 0.58)], [0.035 * r, 0.035 * r], "#54492f", bind, seg=3)
    # dead lamps: a rack on the back, two at the belt
    y = J[2][1]
    c.tube([[-0.3, y + 0.24, -0.22], [0.3, y + 0.24, -0.22]], [0.018, 0.018], tone("#6b5436"), "torso_noarm", seg=5)
    for s in (1, -1): c.tube([[s * 0.1, y + 0.24, -0.22], [s * 0.1, J[5][1] + 0.09, 0], [s * 0.1, y - 0.0, 0.165]], [(0.02, 0.01)] * 3, "#54422c", "torso_noarm", seg=4)
    for i, (x, dy) in enumerate([(-0.27, -0.28), (0.0, -0.34), (0.27, -0.26)]):
        c.tube([[x, y + 0.24, -0.23], [x, y + dy + 0.27, -0.25]], [0.006, 0.006], IRON, "torso_noarm", seg=3); lamp([x, y + dy, -0.26], 0.18, "torso_noarm", (8, 0, (i - 1) * 8))
    lamp([0.2, J[0][1] - 0.28, 0.05], 0.13, (0, 11), (0, 0, 8)); lamp([-0.19, J[0][1] - 0.22, 0.08], 0.11, (0, 14), (0, 0, -8))
    # hooked pole in the right hand
    w = J[10]
    a = V([w[0] - 0.03, w[1] - 0.12, w[2] + 0.03]); ax = V([-0.03, 0.42, 0.9]); ax /= np.linalg.norm(ax)
    p0, p1 = a - ax * 1.15, a + ax * 1.75
    c.tube([p0, a, p1], [0.022, 0.024, 0.02], tone("#6b5436", 0.25, 12), 10, seg=6)
    up = V([0, 1, 0]) - ax * ax[1]; up /= np.linalg.norm(up)
    c.tube([p1 - ax * 0.05, p1 + ax * 0.16, p1 + ax * 0.3 - up * 0.05, p1 + ax * 0.33 - up * 0.2, p1 + ax * 0.2 - up * 0.3, p1 + ax * 0.06 - up * 0.24], [0.026, 0.026, 0.026, 0.024, 0.018, 0.004], "#8d8a80", 10, seg=6, metal=0.7, rough=0.35)
    c.tube([p1 + ax * 0.02, p1 + ax * 0.06 + up * 0.16], [0.024, 0.006], "#8d8a80", 10, seg=5, metal=0.7, rough=0.35)
    c.tube([p1 - ax * 0.12, p1 - ax * 0.0], [0.034, 0.034], BRONZE, 10, seg=8, metal=0.7, rough=0.4)
    return c


@person
def marked():
    J = skel(2.2, sh=0.26, hip=0.13, leg=0.47, up=0.3, fo=0.31)
    J[8] = J[8] + V([-0.05, 0.02, 0]); J[9] = J[9] + V([-0.12, -0.06, 0]); J[10] = J[10] + V([-0.16, -0.18, 0.02])
    c = Char("marked", J)
    SK = "#9a8f92"
    h = head(c, SK, 1.4, gaunt=1.1, eyes=SICK, mouth=1.8, tris=300, jaw=1.3, teeth=True)
    hy, cy, ny = J[0][1], J[2][1], J[3][1]
    bd = U(ell([0, cy + 0.03, -0.01], [0.33, 0.27, 0.2]), ell([-0.12, J[5][1] + 0.03, -0.05], [0.26, 0.16, 0.17]), ell([0.12, cy + 0.1, 0.12], [0.15, 0.1, 0.09]), ell([-0.12, cy + 0.1, 0.12], [0.16, 0.1, 0.1]), cone([0, cy - 0.12, 0.0], [0, hy, 0], 0.2, 0.18), ell(J[5], 0.13), ell(J[8], 0.21), k=0.06)
    bd = disp(bd, lambda p: 0.007 * np.sin((p[:, 1] - np.abs(p[:, 0]) * 0.4) * 60) * ss(cy + 0.03, cy - 0.06, p[:, 1]))
    mc = V([0.02, cy + 0.06, 0.0])

    c.blob(bd, 760, lambda v: hexc(SK) * (0.78 + 0.35 * vnoise(v, 8, 3))[:, None], "torso", vox=0.026, rough=0.6)

    def bellshape(x, y):
        x -= mc[0]; y -= mc[1]
        return (abs(x) < 0.05 + 0.06 * min(1, max(0, (0.05 - y) / 0.16)) and -0.09 < y < 0.09) or (abs(x) < 0.15 and abs(y + 0.105) < 0.018) or math.hypot(x, y + 0.145) < 0.026 or (abs(x) < 0.018 and 0 < y < 0.12)
    decal(c, len(c.parts) - 1, bellshape, (-0.16, mc[1] - 0.19, 0.2, mc[1] + 0.14), tone("#efe6cf", 0.2, 26), 0.018, bind="torso", rough=0.9)
    leg_c = tone("#5d5046", 0.2, 7, base="#4e463c")
    c.loft([([0, hy + 0.1, 0], 0.2, 0.18), ([0, hy, 0], 0.23, 0.2), ([0, hy - 0.16, 0], 0.27, 0.23)], leg_c, "skirt0.8", seg=14, hem=0.05, cap=(False, False), fold=lambda t, u: 1 + 0.05 * math.sin(6 * t))
    belt(c, 0.205, 0.185, hy + 0.09, "#54422c", 0.035, IRON, seg=14)
    for s in (1, -1):
        leg(c, s, (0.14, 0.1, 0.085), leg_c, seg=9, to=0.6); bare_leg(c, s, SK, (0.06, 0.07, 0.078, 0.052), 120, fs=1.55)
    a, e, w = J[5], J[6], J[7]
    c.blob(U(cone(a, e, 0.11, 0.08), ell(a + (e - a) * 0.5, 0.1), cone(e, w, 0.085, 0.055), k=0.03), 150, tone(SK, 0.14, 9), "armL", vox=0.026); hand(c, 1, tone(SK), 1.7, tris=120, claw=1.0)
    a, e, w = J[8], J[9], J[10]  # the overgrown arm
    c.blob(disp(U(cone(a, e, 0.17, 0.14), ell(a + (e - a) * 0.45, 0.18), cone(e, e + (w - e) * 0.5, 0.15, 0.17), cone(e + (w - e) * 0.5, w, 0.17, 0.12), k=0.05), lambda p: 0.01 * np.sin(p[:, 1] * 40 + p[:, 2] * 30)), 320, tone(SK, 0.2, 8), "armR", vox=0.032)
    hand(c, -1, tone("#8a6f74"), 2.7, tris=200, claw=1.5)
    for i, (t, q) in enumerate([(0.1, 0), (0.45, 0), (0.85, 0), (0.25, 1), (0.6, 1)]):
        b = (a + (e - a) * t) if q == 0 else (e + (w - e) * t)
        d = V([-0.8, 0.45, -0.35 + 0.2 * (i % 2)]); d /= np.linalg.norm(d)
        c.tube([b + d * 0.12, b + d * 0.24, b + d * 0.4 + V([0, 0.04, 0])], [0.045, 0.03, 0.004], lambda v: hexc("#e0d8bc") * (0.8 + 0.3 * vnoise(v, 20, 1))[:, None], 8 if q == 0 else 9, seg=6)
    for i in range(6):  # glowing spine
        y = hy + 0.12 + i * 0.13; z = -0.17 - 0.05 * math.sin(i * 0.62)
        c.tube([[0, y, z], [0, y + 0.05, z - 0.1], [0, y + 0.14, z - 0.19]], [0.045, 0.03, 0.004], "#e0d8bc", "torso_noarm", seg=6)
        c.blob(ell([0.0, y - 0.04, z - 0.03], [0.045, 0.04, 0.03]), 24, SICK, "torso_noarm", vox=0.02, emis=0.8)
    strands(c, h, 1.4, "#403a3a", 7, 0.2, r=0.016)
    return c


@person
def dog():
    J = np.array([[0, .5, -.27], [0, .53, -.08], [0, .52, .16], [0, .58, .3], [0, .74, .4], [.09, .44, .2], [.09, .25, .16], [.09, .05, .2], [-.09, .44, .2], [-.09, .25, .16], [-.09, .05, .2], [.085, .46, -.28], [.09, .26, -.24], [.09, .06, -.32], [-.085, .46, -.28], [-.09, .26, -.24], [-.09, .06, -.32]], float)
    c = Char("dog", J)
    TAN, DK, CR = "#c98a4a", "#4a2e1e", "#efdcb4"

    def fur(v):
        n = vnoise(v * V([2, 1, 0.6]), 34, 2)
        k = hexc(TAN) * (0.75 + 0.5 * n)[:, None]
        sad = ss(0.5, 0.6, v[:, 1] + n * 0.05) * ss(0.38, 0.2, v[:, 2])
        k = k * (1 - sad[:, None]) + hexc(DK) * (0.8 + 0.5 * n)[:, None] * sad[:, None]
        be = ss(0.42, 0.36, v[:, 1]) * (np.abs(v[:, 0]) < 0.09) * (v[:, 1] > 0.3)
        ch_ = ss(0.24, 0.3, v[:, 2]) * ss(0.6, 0.5, v[:, 1])
        be = np.maximum(be, ch_)[:, None]
        return k * (1 - be) + hexc(CR) * be
    bd = U(ell([0, .5, .13], [.115, .145, .18]), ell([0, .52, -.08], [.095, .115, .2]), ell([0, .5, -.26], [.1, .12, .13]), cone([0, .55, .22], [0, .7, .36], .1, .07), k=.06)
    c.blob(disp(bd, lambda p: 0.004 * np.sin(p[:, 2] * 90 + np.sin(p[:, 1] * 60))), 460, fur, (0, 1, 2, 3), vox=0.0185)
    H = J[4]
    hd = U(ell(H + V([0, .02, .03]), [.075, .07, .085]), cone(H + V([0, -.005, .08]), H + V([0, -.025, .19]), .042, .029), ell(H + V([0, -.045, .13]), [.028, .018, .06]), k=.03)
    hd = sub(hd, *[ell(H + V([g * .036, .032, .096]), .013) for g in (1, -1)], k=.008)

    def hc(v):
        q = v - H; k = fur(v) * 0 + hexc(TAN) * (0.8 + 0.4 * vnoise(v, 30, 1))[:, None]
        mz = ss(.1, .14, q[:, 2])[:, None]; k = k * (1 - mz) + hexc(DK) * mz
        ck = (ss(.0, -.03, q[:, 1]) * ss(.12, .06, q[:, 2]))[:, None]
        return k * (1 - ck) + hexc(CR) * ck
    c.blob(hd, 300, hc, 4, vox=0.0125)
    c.blob(ell(H + V([0, -.014, .218]), [.016, .013, .012]), 24, "#17110f", 4, vox=0.008, rough=0.2)
    for g in (1, -1):
        c.blob(ell(H + V([g * .036, .031, .1]), .0125), 24, "#2a170d", 4, vox=0.007, rough=0.1)
        c.tube([H + V([g * .045, .06, .0]), H + V([g * .056, .105, -.005]), H + V([g * .06, .155, .0])], [(.034, .014), (.028, .011), (.004, .003)], lambda v: hexc(DK) * (0.9 + 0.5 * vnoise(v, 30, 1))[:, None], 4, seg=6)
        for o, r in ((5 if g > 0 else 8, (.052, .032, .026, .021)), (11 if g > 0 else 14, (.075, .04, .03, .021))):
            a, k, f = J[o], J[o + 1], J[o + 2]
            c.blob(U(cone(a, k, r[0], r[1]), cone(k, f, r[2], r[3]), ell(f + V([0, -.025, .025]), [.026, .024, .042]), k=.02), 120, lambda v: (lambda t: hexc(TAN) * (1 - t) + hexc(CR) * t)(ss(.2, .08, v[:, 1])[:, None]) * (0.85 + 0.3 * vnoise(v, 24, 3))[:, None], (o, o + 1, o + 2), vox=0.0145)
    c.tube([[0, .56, -.36], [0, .62, -.47], [0, .74, -.54], [0, .85, -.52]], [(.026, .026), (.038, .038), (.042, .042), (.006, .006)], lambda v: hexc(DK) * (0.8 + 0.6 * vnoise(v, 30, 1))[:, None], 0, seg=7)
    c.tube([[math.sin(t) * .088, .645 - math.cos(t) * .045, .3 + math.cos(t) * .08] for t in np.linspace(0, 6.283, 11)], [(.016, .012)] * 11, "#a8392a", (3,), seg=5, cap=(False, False))
    c.bell([0, .545, .395], .035, 3, BRONZE, (0, 0, 0), 8)
    return c
