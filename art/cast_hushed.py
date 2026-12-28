"""The Hushed, from drifter to mender. LO is the triangle target of each light crowd version."""
from cast import *  # noqa
from cast import BUILD, person  # noqa


@person
def drifter_a():
    c, h = base_dead("drifter_a", sleeves=(0.93, 0.3), bare=(False, True))
    J = c.J
    hair_shell(c, h, 1.18, "#4b4f49", tris=110, puff=1.04)
    wound(c, [-0.07, J[2][1] - 0.02, 0.122], 0.05, "torso")
    c.tube([[0.0, J[3][1] - 0.02, 0.09], [0.015, J[3][1] - 0.09, 0.128], [0.03, J[2][1] - 0.02, 0.14], [0.045, J[2][1] - 0.14, 0.135]], [(0.022, 0.012), (0.018, 0.008), (0.034, 0.008), (0.012, 0.006)], "#8a4742", "torso", seg=5)
    collar(c, 0.08, 0.035, shirt_tone("#dedbd2"), out=1.4, seg=8, tint=0.6)
    return c


@person
def drifter_b():
    J = skel(1.64, sh=0.165)
    c = Char("drifter_b", J)
    h = head(c, "#9aada8", 1.18, gaunt=1.0, eyes=SICK, mouth=1.1, tris=230, lips="#4a3038")
    hair_shell(c, h, 1.18, "#5c4a3c", tris=110, puff=1.05)
    strands(c, h, 1.18, "#5c4a3c", 9, 0.27)
    torso(c, 0.155, 0.11, shirt_tone(TINT), hem=0.5, flare=1.5, waist=0.8, fold=0.12, folds=5, seg=16, tint=0.95, ragged=0.35, skirt=0.8)
    for s in (1, -1):
        bare_arm(c, s, "#9aada8", (0.042, 0.031, 0.035, 0.023), 100, cap=shirt_tone(TINT)); hand(c, s, tone("#9aada8"), 1.1, tris=80, claw=0.8)
        bare_leg(c, s, "#9aada8", (0.07, 0.046, 0.046, 0.03), 110)
    c.loft([([0, J[0][1] + 0.05, 0], 0.13, 0.108), ([0, J[0][1] + 0.0, 0], 0.137, 0.115)], "#6d4a44", "torso", seg=14, cap=(False, False))
    wound(c, [0.06, J[2][1] + 0.03, 0.115], 0.045, "torso")
    wound(c, V(J[12]) + V([0, 0.1, 0.045]), 0.032, 11, glow=False)
    return c


@person
def drifter_c():
    J = skel(1.76, sh=0.2)
    c, h = base_dead("drifter_c", sk=J, shirt="#7d8184", pants="#5a5148", w=0.2, d=0.135, sleeves=(0.93, 0.93), bare=(False, False), shoes="#6b5233", hem=-0.06, torn=0.1, mouth=0.9)
    y = J[2][1]
    # work vest, tinted, with worn reflective bands
    def vest(v):
        k = hexc("#8f7d4a") * (0.78 + 0.4 * vnoise(v, 9, 3))[:, None]
        b = (np.abs(v[:, 1] - (y - 0.1)) < 0.0242) | ((np.abs(np.abs(v[:, 0]) - 0.12) < 0.02) & (v[:, 1] > y - 0.08))
        return np.where(b[:, None], hexc("#c9d0b4"), k)
    ys = [J[5][1] + 0.052, J[5][1] - 0.01, y - 0.0, y - 0.074, y - 0.078, y - 0.122, y - 0.126, J[0][1] + 0.02]
    rx = [0.15, 0.218, 0.23, 0.228, 0.228, 0.224, 0.224, 0.212]; rz = [0.118, 0.158, 0.172, 0.17, 0.17, 0.167, 0.167, 0.158]
    c.loft([([0, a, 0.0], b, d) for a, b, d in zip(ys, rx, rz)], vest, "torso", seg=18, cap=(False, False), hem=0.03, arc=None, fold=lambda t, u: 1 - (0.13 if min(t, 6.283 - t) < 0.18 else 0))
    # hard hat, knocked sideways
    P = lambda x, yy, z: h + V([x, yy, z]) * 1.18
    M = (10, 0, -14)
    c.lathe([(0.15, 0.0), (0.152, 0.012), (0.122, 0.018), (0.118, 0.055), (0.085, 0.1), (0.03, 0.12), (0.001, 0.122)], tone("#a99c62", 0.25, 14), 4, P(-0.012, 0.045, -0.006), M, 14, rough=0.5, crease=45)
    c.tube([P(-0.012, 0.075, 0.1), P(-0.014, 0.148, 0.03), P(-0.02, 0.15, -0.05), P(-0.02, 0.09, -0.12)], [0.014] * 4, tone("#8f8350"), 4, seg=5)
    wound(c, [0.12, J[1][1], 0.12], 0.05, "torso")
    c.tube([[-0.12, y + 0.02, 0.15], [-0.2, y - 0.2, 0.2], [-0.16, y - 0.36, 0.17]], [0.009] * 3, "#2f2f33", "torso", seg=5)
    c.box([-0.12, y + 0.02, 0.16], [0.05, 0.1, 0.03], "#2f3134", "torso", bevel=0.008)
    return c


@person
def skitter():
    J = skel(1.6, sh=0.15, up=0.33, fo=0.34, leg=0.54, hip=0.085)
    c = Char("skitter", J)
    SK = "#a9b7b0"
    h = head(c, SK, 1.2, gaunt=1.4, eyes=SICK, mouth=2.0, tris=300, lips="#5a2f35", jaw=0.95, nose=0.6, nk=0.62, teeth=True)
    strands(c, h, 1.14, "#c8ccbe", 5, 0.16, r=0.009)
    hy, cy, ny = J[0][1], J[2][1], J[3][1]
    # starved body: ribs, sunk belly, spine ridge
    bd = U(ell([0, cy + 0.02, 0.0], [0.128, 0.15, 0.095]), ell([0, J[5][1], -0.006], [0.15, 0.045, 0.06]), cone([0, cy - 0.08, -0.02], [0, hy, 0.0], 0.062, 0.072), ell([0, hy - 0.01, 0], [0.105, 0.07, 0.075]), k=0.045)
    bd = disp(bd, lambda p: 0.007 * np.sin((p[:, 1] - np.abs(p[:, 0]) * 0.5) * 130) * ss(cy - 0.12, cy - 0.06, p[:, 1]) * ss(cy + 0.14, cy + 0.08, p[:, 1]))
    c.blob(bd, 420, tone(SK, 0.14, 14, base="#7f8a84"), "torso", vox=0.0145, smooth=0)
    for i in range(6):
        y = hy + 0.06 + i * 0.085
        c.blob(cone([0, y, -0.07 - 0.02 * math.sin(i * 0.7)], [0, y + 0.03, -0.115 - 0.025 * math.sin(i * 0.7)], 0.02, 0.006), 18, "#c9cfc0", "torso", vox=0.012)
    torso_r = [([0, hy + 0.05, 0], 0.1, 0.085), ([0, hy - 0.02, 0], 0.118, 0.098), ([0, hy - 0.12, 0], 0.15, 0.125), ([0, hy - 0.2, 0], 0.16, 0.135)]
    c.loft(torso_r, shirt_tone(TINT), "skirt0.8", seg=12, tint=1.0, hem=0.05, fold=lambda t, u: 1 + 0.12 * u * math.sin(5 * t) - (0.2 * abs(math.sin(3.5 * t)) if u > .9 else 0))
    for s in (1, -1):
        bare_arm(c, s, SK, (0.037, 0.026, 0.031, 0.021), 120); hand(c, s, tone(SK), 1.35, tris=140, claw=1.6, curl=0.8)
        bare_leg(c, s, SK, (0.058, 0.038, 0.042, 0.026), 130, fs=1.1)
    wound(c, [0.0, hy + 0.13, 0.055], 0.04, "torso")
    return c


@person
def listener():
    J = skel(1.84, sh=0.17, neck=0.17, leg=0.51)
    c = Char("listener", J)
    SK = "#a4b2b0"
    h = head(c, SK, 1.16, gaunt=1.1, blind=True, mouth=0.8, tris=260, nose=0.7, nk=0.7)
    P = lambda x, y, z: h + V([x, y, z]) * 1.16
    # cloth wound over the eyes
    for i in range(3):
        c.loft([(P(0, 0.034 - i * 0.017, 0.0), 0.098 - i * .002, 0.118, 8 - 9 * i), (P(0, 0.018 - i * 0.017, 0.0), 0.104, 0.124, 8 - 9 * i), (P(0, 0.002 - i * 0.017, 0.0), 0.098, 0.118, 8 - 9 * i)], tone("#d8cfb4", 0.2, 26, i), 4, seg=12, cap=(False, False), crease=70)
    c.tube([P(0.0, 0.01, -0.11), P(0.03, -0.08, -0.15), P(0.02, -0.19, -0.15)], [(0.018, 0.006), (0.024, 0.006), (0.01, 0.005)], tone("#d8cfb4"), 4, seg=4)
    # ears: great ribbed fans
    for s in (1, -1):
        nr, na = 5, 9
        o = P(s * 0.078, -0.01, -0.01)
        vs = []
        for side in (1, -1):
            for i in range(nr):
                for j in range(na):
                    a = math.radians(-38 + 146 * j / (na - 1))
                    R = (0.46 + 0.06 * math.sin(j * math.pi / (na - 1)) - (0.05 if j % 2 else 0)) * (i / (nr - 1)) ** 0.8 + 0.02
                    cup = 0.16 * (i / (nr - 1)) ** 1.6
                    q = V([s * math.cos(a) * R, math.sin(a) * R, cup - 0.06 * R + (0.018 if j % 2 else -0.012) * (i / (nr - 1))])
                    vs.append(o + q + V([0, 0, side * 0.006]))
        k = nr * na; fs = []
        for i in range(nr - 1):
            for j in range(na - 1):
                a, b, d, e = i * na + j, i * na + j + 1, (i + 1) * na + j, (i + 1) * na + j + 1
                t = [(a, d, e), (a, e, b)]
                if s > 0: t = [x[::-1] for x in t]
                fs += t + [tuple(k + y for y in x[::-1]) for x in t]
        vs = np.array(vs)

        def ec(v, o=o):
            r = np.linalg.norm((v - o)[:, :2], axis=1) / 0.5
            c_ = hexc("#b99a92") * (1 - r[:, None] * 0.55) + hexc("#8fa3a0") * r[:, None] * 0.75
            return c_ * (0.8 + 0.4 * vnoise(v, 24, 3))[:, None]
        c.add(vs, fs, ec, 4, rough=0.7, crease=80, emis=0.06)
        for j in range(0, na, 2):
            a = math.radians(-38 + 146 * j / (na - 1)); R = 0.49 + 0.06 * math.sin(j * math.pi / (na - 1))
            pt = lambda t: o + V([s * math.cos(a) * R * t, math.sin(a) * R * t, 0.16 * t ** 2 - 0.06 * R * t])
            c.tube([pt(0.05), pt(0.5), pt(1.03)], [0.017, 0.011, 0.005], tone("#93a29c"), 4, seg=5)
        c.blob(ell(o + V([s * 0.03, 0.02, 0.03]), 0.024), 24, SICK, 4, vox=0.012, emis=0.8)
    torso(c, 0.155, 0.105, shirt_tone(TINT), hem=0.36, flare=1.45, waist=0.86, fold=0.12, folds=5, seg=16, tint=0.95, ragged=0.25, skirt=0.8, neck=0.06)
    for s in (1, -1):
        sleeve(c, s, (0.058, 0.055, 0.062), shirt_tone(TINT), seg=8, tint=0.95, to=0.8); hand(c, s, tone(SK), 1.25, tris=110, claw=1.0)
        bare_leg(c, s, SK, (0.055, 0.04, 0.042, 0.028), 90)
    return c


@person
def blister():
    J = skel(1.62, sh=0.24, hip=0.13, leg=0.42, ang=42)
    c = Char("blister", J)
    SK = "#93a68e"
    h = head(c, SK, 1.1, gaunt=0.2, eyes=SICK, mouth=0.8, tris=220, jaw=1.3, off=(0, -0.04, 0.05))
    hy, cy = J[0][1], J[2][1]
    pus = [([0.17, cy + 0.02, 0.27], 0.085), ([-0.2, cy - 0.12, 0.25], 0.1), ([0.02, cy - 0.3, 0.36], 0.09), ([-0.12, cy + 0.16, 0.18], 0.07), ([0.3, cy - 0.16, 0.05], 0.09), ([-0.33, cy + 0.03, -0.02], 0.08), ([0.12, cy + 0.12, -0.24], 0.1), ([-0.13, cy - 0.05, -0.31], 0.11), ([0.2, cy - 0.2, -0.24], 0.08), ([0.24, cy + 0.2, 0.02], 0.08), ([-0.22, cy + 0.2, -0.1], 0.075)]
    bd = U(ell([0, cy - 0.12, 0.05], [0.33, 0.33, 0.31]), ell([0, cy + 0.12, -0.02], [0.27, 0.18, 0.22]), ell([0, hy - 0.02, 0.0], [0.23, 0.16, 0.2]), *[ell(p, r * 0.95) for p, r in pus], k=0.05)

    def bc(v):
        g = np.zeros(len(v))
        for p, r in pus: g = np.maximum(g, np.exp(-(((np.linalg.norm(v - (V(p) + V(p) * V([.25, 0, .25])), axis=1)) / (r * 0.8)) ** 2)))
        a = hexc(SK) * (0.8 + 0.35 * vnoise(v, 9, 3))[:, None]
        vein = np.abs(vnoise(v, 11, 9) - 0.5) < 0.035
        a = np.where(vein[:, None], hexc("#5f6f6e"), a)
        return a * (1 - g[:, None]) + hexc("#a4d63a") * g[:, None]

    def be(v):
        g = np.zeros(len(v))
        for p, r in pus: g = np.maximum(g, np.exp(-(((np.linalg.norm(v - (V(p) + V(p) * V([.25, 0, .25])), axis=1)) / (r * 0.7)) ** 2)))
        return 0.55 * g
    c.blob(bd, 760, bc, "torso", vox=0.026, emis=be, rough=0.38)
    # what is left of a shirt
    c.loft([([0, cy + 0.27, -0.03], 0.2, 0.17), ([0, cy + 0.16, -0.025], 0.3, 0.25), ([0, cy + 0.03, 0.0], 0.335, 0.29), ([0, cy - 0.04, 0.01], 0.345, 0.3)], shirt_tone(TINT), "torso", seg=16, tint=1.0, cap=(False, False), hem=0.03, fold=lambda t, u: 1 + 0.03 * math.sin(5 * t) - (0.0 if u < .9 else 0.12 * abs(math.sin(4 * t))) - (0.2 if min(t, 6.283 - t) < 0.45 else 0))
    for s in (1, -1):
        bare_arm(c, s, SK, (0.066, 0.045, 0.05, 0.034), 110, cap=shirt_tone(TINT)); hand(c, s, tone(SK), 1.2, tris=80)
        leg(c, s, (0.13, 0.085, 0.07), tone("#575a5e", 0.16, base="#4e463c"), seg=8); boot(c, s, tone("#4a3d38"), 1.15, top=0.09, tris=80)
    return c


@person
def slab():
    J = skel(2.0, sh=0.27, hip=0.15, up=0.27, fo=0.25, leg=0.47)
    c = Char("slab", J)
    SK = "#879a98"
    h = head(c, SK, 1.2, gaunt=0.6, eyes=SICK, mouth=0.5, tris=200, jaw=1.3)
    P = lambda x, y, z: h + V([x, y, z]) * 1.2
    # riot helmet with cracked visor
    c.lathe([(0.125, 0.0), (0.132, 0.03), (0.13, 0.08), (0.1, 0.13), (0.05, 0.155), (0.001, 0.16)], tone("#4c5a63", 0.2, 14), 4, P(0, 0.012, -0.012), (-6, 0, 0), 14, rough=0.45, metal=0.3, crease=50)
    c.tube([P(-0.1, 0.03, 0.05), P(-0.06, 0.026, 0.115), P(0, 0.024, 0.132), P(0.06, 0.026, 0.115), P(0.1, 0.03, 0.05)], [(0.02, 0.008)] * 5, "#39444b", 4, seg=5, ref=(0, 0.2, 1))
    hy, cy = J[0][1], J[2][1]
    torso(c, 0.27, 0.19, shirt_tone("#8b8d8a"), hem=hy - 0.12, flare=1.05, waist=0.88, fold=0.06, folds=5, seg=16, tint=0.9, belly=0.4, sh=0.27, ragged=0.1)
    # weak back: torn open and glowing
    c.blob(ell([0.0, cy - 0.02, -0.185], [0.15, 0.21, 0.05]), 110, tone(WOUND, 0.3, 24), "torso_noarm", vox=0.03, rough=0.35)
    for i, (x, y, r) in enumerate([(0, 0.06, 0.055), (0.05, -0.06, 0.045), (-0.06, -0.03, 0.04), (0.01, -0.15, 0.035)]):
        c.blob(ell([x, cy + y, -0.225], [r, r * 1.2, r * 0.6]), 28, SICK, "torso_noarm", vox=0.018, emis=0.85)
    for s in (1, -1):
        sleeve(c, s, (0.105, 0.092, 0.08), shirt_tone("#8b8d8a"), seg=9, tint=0.9); hand(c, s, tone(SK), 1.6, tris=90)
        leg(c, s, (0.13, 0.095, 0.085), tone("#54585c", 0.16, base="#4e463c"), seg=8); boot(c, s, tone("#3f3835"), 1.4, top=0.18, tris=90)
        a = J[5 if s > 0 else 8]
        # tire shoulder guards
        c.tube([a + V([s * 0.02 + math.cos(t) * 0.0, 0.02 + math.sin(t) * 0.12, math.cos(t) * 0.12]) for t in np.linspace(-0.6, 3.75, 8)], [(0.055, 0.036)] * 8, tone("#2f3335", 0.25, 30), (2, 5 if s > 0 else 8), seg=6, ref=(1, 0, 0), rough=0.9, crease=40)
    # road sign breastplate
    oc = [(math.sin(math.pi / 8 + i * math.pi / 4), math.cos(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
    R = 0.25; zc = 0.235
    vs = [[0, cy + 0.02, zc + 0.035]] + [[x * R * 0.86, cy + 0.02 + y * R * 0.86, zc + 0.02] for x, y in oc] + [[x * R, cy + 0.02 + y * R, zc] for x, y in oc] + [[x * R, cy + 0.02 + y * R, zc - 0.02] for x, y in oc]
    fs = []
    for i in range(8):
        j = (i + 1) % 8; fs += [(0, 1 + j, 1 + i), (1 + i, 1 + j, 9 + j), (1 + i, 9 + j, 9 + i), (9 + i, 9 + j, 17 + j), (9 + i, 17 + j, 17 + i)]
    fs = [f[::-1] for f in fs]
    n_ = np.cross(V(vs[fs[0][1]]) - V(vs[fs[0][0]]), V(vs[fs[0][2]]) - V(vs[fs[0][0]]))
    if n_[2] < 0: fs = [f[::-1] for f in fs]
    c.add(vs, fs, lambda v: np.where(((np.arange(len(v)) < 9))[:, None], hexc("#a5382e") * (0.8 + 0.4 * vnoise(v, 12, 1))[:, None], hexc("#d9d6c8")), "torso_noarm", crease=20, rough=0.5, metal=0.35)
    c.box([0, cy + 0.03, zc + 0.034], [0.26, 0.05, 0.008], tone("#d9d6c8", 0.2, 20), "torso_noarm", bevel=0)
    # car door strapped to the left forearm, manhole cover on the right. Both are placed for the raised guard
    def guard(o, pitch, off):
        a_ = math.radians(pitch); R = rotm(pitch, 0, 0)
        return J[o] + R @ V(off, float), (pitch, 0, 0), R
    m, rt, R = guard(6, 109, [0.03, -0.12, 0.36])
    at = lambda x, y, z: m + R @ V([x, y, z])
    dc = lambda v: hexc("#5b8a94") * (0.8 + 0.4 * vnoise(v, 6, 4))[:, None] * np.where((vnoise(v, 13, 8) > 0.7)[:, None], V([1.0, 0.62, 0.45]), 1)
    c.blob(sub(U(rbox(at(0, -0.1, 0), [0.29, 0.25, 0.036], 0.03, rt), rbox(at(-0.02, 0.14, 0), [0.25, 0.2, 0.03], 0.03, rt), k=0.02), rbox(at(-0.02, 0.2, 0), [0.19, 0.105, 0.1], 0.03, rt), k=0.01), 280, dc, 6, vox=0.024, rough=0.4, metal=0.4, crease=40)
    c.box(at(0.17, 0.05, 0.045), [0.1, 0.028, 0.02], "#d5dadb", 6, rt, bevel=0.006, metal=0.7, rough=0.3)
    c.box(at(0, -0.12, 0.042), [0.52, 0.035, 0.014], "#2f3a41", 6, rt, bevel=0.004)
    c.box(at(0, -0.3, 0.034), [0.5, 0.05, 0.012], tone("#9a6a48", 0.3, 20), 6, rt, bevel=0.004)
    m, rt, R = guard(9, 77, [-0.02, -0.04, 0.33])
    c.lathe([(0.001, 0.02), (0.1, 0.02), (0.105, 0.034), (0.15, 0.034), (0.155, 0.02), (0.2, 0.02), (0.21, 0.0), (0.2, -0.02), (0.001, -0.02)], lambda v: hexc("#8a7f70") * (0.65 + 0.5 * vnoise(v, 22, 2))[:, None], 9, m, (77 + 90, 0, 0), 14, rough=0.55, metal=0.45, crease=30)
    return c


@person
def gob():
    J = skel(1.7, sh=0.19, neck=0.14, lean=0.03)
    c, h = base_dead("gob", sk=J, sleeves=(0.3, 0.3), bare=(True, False), hem=-0.02, w=0.185, d=0.13, mouth=0.1, skin="#8ba294", headkw=dict(jaw=1.35, gaunt=0.7), torn=0.25)
    P = lambda x, y, z: h + V([x, y, z]) * 1.18
    ny, cy = J[3][1], J[2][1]
    # gaping lower jaw resting on a hanging sac
    c.blob(sub(U(ell(P(0, -0.105, 0.075), V([0.075, 0.04, 0.085]) * 1.18), k=0.02), ell(P(0, -0.085, 0.085), V([0.058, 0.034, 0.075]) * 1.18), k=0.01), 130, lambda v: np.where((np.linalg.norm((v - P(0, -0.085, 0.085)) / (V([0.058, 0.034, 0.075]) * 1.18), axis=1) < 1.12)[:, None], hexc("#6b2f38"), hexc("#8ba294")), 4, vox=0.0125)
    for i in range(5): c.blob(cone(P(-0.05 + i * 0.025, -0.075, 0.145 - 0.012 * abs(i - 2)), P(-0.05 + i * 0.025, -0.05, 0.15 - 0.012 * abs(i - 2)), 0.008, 0.003), 12, "#d8d2b0", 4, vox=0.006)
    sac = U(ell([0, ny - 0.03, 0.12], [0.1, 0.09, 0.09]), ell([0, ny - 0.16, 0.2], [0.165, 0.155, 0.135]), ell([0.02, ny - 0.27, 0.215], [0.13, 0.11, 0.11]), k=0.06)
    sac = disp(sac, lambda p: 0.006 * np.sin(p[:, 1] * 55 + np.sin(p[:, 0] * 30)))
    sg = lambda v: ss(ny - 0.05, ny - 0.26, v[:, 1])

    def sc(v):
        t = sg(v)[:, None]
        vein = (np.abs(vnoise(v, 16, 4) - 0.5) < 0.045)[:, None]
        k = hexc("#93a88c") * (1 - t) + hexc("#8fd42c") * t
        return np.where(vein, k * 0.5, k)
    c.blob(sac, 420, sc, lambda v: (lambda a: c.w_near(v, (2, 3, 4)) * (1 - a) + c.weights(v, 2) * a)(ss(ny, ny - 0.2, v[:, 1])[:, None]), vox=0.0185, rough=0.2, emis=lambda v: 0.5 * sg(v))
    strands(c, h, 1.18, "#59604f", 6, 0.12, r=0.01)
    return c


@person
def crier():
    J = skel(1.92, sh=0.165, neck=0.13, leg=0.53, hip=0.085)
    c = Char("crier", J)
    SK = "#b3beb8"
    h = head(c, SK, 1.16, gaunt=1.3, eyes=SICK, mouth=0.0, tris=260, nose=0.6, jaw=0.8, nk=0.75)
    P = lambda x, y, z: h + V([x, y, z]) * 1.16
    # jaw torn down to the breastbone
    jw = U(cone(P(0.05, -0.04, 0.03), P(0.04, -0.25, 0.085), 0.022, 0.02), cone(P(-0.05, -0.04, 0.03), P(-0.04, -0.25, 0.085), 0.022, 0.02), cone(P(-0.04, -0.25, 0.085), P(0.04, -0.25, 0.085), 0.024, 0.024), ell(P(0, -0.27, 0.09), V([0.042, 0.03, 0.03]) * 1.16), k=0.02)
    c.blob(jw, 190, tone(SK, 0.1, 20), (3, 4), vox=0.0125)
    c.blob(ell(P(0, -0.13, 0.045), V([0.045, 0.125, 0.035]) * 1.16), 110, lambda v: hexc("#5a1f2a") * (0.7 + 0.5 * vnoise(v, 20, 1))[:, None], (3, 4), vox=0.014, rough=0.3)
    c.blob(ell(P(0, -0.12, 0.072), V([0.022, 0.075, 0.018]) * 1.16), 50, SICK, (3, 4), vox=0.011, emis=0.9)
    for s in (1, -1):
        for i in range(3):
            c.tube([P(s * 0.047, -0.075 - i * 0.05, 0.052 + i * 0.012), P(s * 0.024, -0.085 - i * 0.05, 0.075 + i * 0.012), P(0, -0.08 - i * 0.05, 0.08 + i * 0.012)], [0.005, 0.003, 0.004], "#8c5a56", (3, 4), seg=3)
    hair_shell(c, h, 1.16, "#dcdccc", tris=120, puff=1.04)
    strands(c, h, 1.16, "#dcdccc", 11, 0.5, r=0.018)
    torso(c, 0.145, 0.1, shirt_tone("#d8dcd8"), hem=0.42, flare=1.7, waist=0.84, fold=0.13, folds=5, seg=18, tint=0.8, ragged=0.3, skirt=0.8, neck=0.065)
    for s in (1, -1):
        bare_arm(c, s, SK, (0.036, 0.027, 0.03, 0.021), 100, cap=shirt_tone("#d8dcd8")); hand(c, s, tone(SK), 1.25, tris=100, claw=1.2)
        bare_leg(c, s, SK, (0.055, 0.038, 0.04, 0.027), 100)
    c.tube([[-0.1, J[2][1], 0.105], [-0.02, J[2][1] - 0.02, 0.122], [0.07, J[2][1] - 0.05, 0.112]], [(0.022, 0.006)] * 3, "#8ea9b3", "torso", seg=4)
    return c


@person
def low():
    J = skel(1.6, sh=0.2, leg=0.5, up=0.29, fo=0.29, ang=36)
    c = Char("low", J)
    SK = "#7f9484"
    h = head(c, SK, 1.25, gaunt=1.2, eyes=SICK, mouth=1.7, tris=270, jaw=1.1, nk=0.8, teeth=True)
    hy, cy = J[0][1], J[2][1]
    bd = U(ell([0, cy + 0.03, 0], [0.185, 0.16, 0.115]), ell([0, J[5][1], -0.01], [0.2, 0.06, 0.08]), cone([0, cy - 0.08, 0], [0, hy, 0], 0.1, 0.1), k=0.05)
    c.blob(disp(bd, lambda p: 0.006 * np.sin((p[:, 1] - np.abs(p[:, 0]) * 0.5) * 110) * ss(cy - 0.14, cy - 0.06, p[:, 1])), 300, tone(SK, 0.18, 12), "torso", vox=0.02, smooth=0)
    c.loft([([0, cy + 0.1, 0], 0.17, 0.12), ([0, cy - 0.05, 0], 0.185, 0.128), ([0, hy + 0.05, 0], 0.135, 0.12), ([0, hy - 0.1, 0], 0.16, 0.13), ([0, hy - 0.3, 0], 0.17, 0.13)], shirt_tone(TINT, "#8a8472"), "skirt0.6", seg=12, tint=0.9, hem=0.05, cap=(False, False), fold=lambda t, u: 1 + 0.07 * math.sin(5 * t) - (0.35 * abs(math.sin(3 * t)) if u > .9 else 0))
    # one leg gone at the knee, the other trailing
    bare_leg(c, 1, SK, (0.065, 0.043, 0.045, 0.03), 110)
    a, k = J[14], J[15]
    c.blob(cone(a, a + (k - a) * 0.75, 0.07, 0.05), 50, tone(SK), 14, vox=0.02)
    wound(c, a + (k - a) * 0.86, 0.055, 14, n=(0, -1, 0.3))
    for s in (1, -1):
        bare_arm(c, s, SK, (0.052, 0.038, 0.046, 0.03), 120, cap=shirt_tone(TINT)); hand(c, s, tone(SK), 1.5, tris=130, claw=1.3)
    # grass and litter grown into its back
    rng = np.random.default_rng(3)
    for i in range(16):
        y = hy + 0.02 + rng.random() * (J[5][1] - hy); x = (rng.random() - 0.5) * 0.28
        b = V([x, y, -0.09]); d = V([(rng.random() - 0.5) * 0.12, 0.1 + rng.random() * 0.1, -0.1 - rng.random() * 0.12])
        c.tube([b, b + d * 0.55, b + d * V([1.2, 0.7, 1.1])], [(0.018, 0.005), (0.015, 0.004), (0.003, 0.002)], ["#6f8038", "#8f8a45", "#57692f", "#a08a4a"][i % 4], "torso_noarm", seg=4)
    c.blob(disp(ell([0, cy, -0.09], [0.15, 0.2, 0.05]), lambda p: 0.02 * np.sin(p[:, 0] * 60) * np.sin(p[:, 1] * 50)), 110, tone("#5b6630", 0.35, 14), "torso_noarm", vox=0.026)
    return c


@person
def echo():
    c, h = base_dead("echo", h=1.74, sleeves=(0.93, 0.3), bare=(False, False), mouth=1.2, w=0.18, skin="#93a49f", shirt="#b9b4a6", hem=-0.14)
    J = c.J; cy, ny = J[2][1], J[3][1]
    P = lambda x, y, z: h + V([x, y, z]) * 1.18
    # gramophone horns on a back frame
    for s, tilt, r, y in ((1, 24, 0.23, 0.2), (-1, -34, 0.18, 0.28)):
        base = V([s * 0.09, cy + 0.02, -0.17])
        pr = [(0.02, 0.0), (0.024, 0.1), (0.04, 0.2), (0.085, 0.3), (r * 0.8, 0.38), (r, 0.41), (r * 0.96, 0.405), (0.075, 0.3), (0.02, 0.2)]
        col = lambda v, s=s: hexc("#b98a45" if s > 0 else "#8a5a4a") * (0.7 + 0.5 * vnoise(v, 10, 4))[:, None]
        c.lathe(pr, col, "torso_noarm", base, (28, s * 26, -tilt), 12, rough=0.4, metal=0.55, crease=50)
        ct = base + rotm(28, s * 26, -tilt) @ V([0, 0.3, 0])
        c.blob(ell(ct, 0.05), 30, SICK, "torso_noarm", vox=0.022, emis=0.7)
    c.box([0, cy - 0.06, -0.165], [0.24, 0.28, 0.09], tone("#6d5136", 0.2, 14), "torso_noarm", bevel=0.012)
    # radio on the chest
    c.box([0.0, cy - 0.06, 0.155], [0.24, 0.15, 0.075], tone("#7f8c86", 0.15, 14), "torso_noarm", (-4, 0, 0), 0.014, rough=0.5)
    c.lathe([(0.001, 0.004), (0.045, 0.008), (0.052, 0.014), (0.056, 0.0)], "#2c3131", "torso_noarm", [-0.055, cy - 0.06, 0.19], (86, 0, 0), 12)
    c.box([0.06, cy - 0.035, 0.195], [0.085, 0.032, 0.01], SICK, "torso_noarm", (-4, 0, 0), 0.0, emis=0.6)
    c.lathe([(0.001, 0.018), (0.013, 0.016), (0.015, 0)], "#c9b67a", "torso_noarm", [0.045, cy - 0.085, 0.19], (86, 0, 0), 7)
    c.lathe([(0.001, 0.018), (0.013, 0.016), (0.015, 0)], "#c9b67a", "torso_noarm", [0.082, cy - 0.085, 0.19], (86, 0, 0), 7)
    for s in (1, -1): c.tube([[s * 0.1, cy, 0.14], [s * 0.11, J[5][1] + 0.01, 0.11], [s * 0.1, J[5][1] + 0.062, 0], [s * 0.09, cy, -0.12]], [(0.016, 0.008)] * 4, "#51402e", "torso_noarm", seg=4)
    # tin cans on a cord round the waist and one arm
    for i in range(6):
        a = -1.9 + i * 0.76
        p = V([math.sin(a) * 0.2, J[0][1] - 0.1 - 0.035 * (i % 2), math.cos(a) * 0.155])
        c.tube([p + V([0, 0.09, 0]) * 1.0, p + V([0, 0.035, 0])], [0.004, 0.004], "#8a7a58", (0, 11 if p[0] > 0 else 14), seg=3)
        c.lathe([(0.026, 0.0), (0.03, 0.004), (0.03, 0.07), (0.026, 0.074), (0.001, 0.066)], ["#b9bcb4", "#a8503c", "#b9bcb4", "#6f8f86", "#c2a24c", "#b9bcb4"][i], (0, 11 if p[0] > 0 else 14), p - V([0, 0.035, 0]), (0, 0, 12 * (-1) ** i), 8, rough=0.35, metal=0.6, crease=40)
    # earphones
    c.tube([P(-0.1, 0.0, 0), P(-0.085, 0.09, 0), P(0, 0.135, -0.004), P(0.085, 0.09, 0), P(0.1, 0.0, 0)], [(0.014, 0.007)] * 5, "#33393b", 4, seg=4, ref=(0, 0, 1))
    for s in (1, -1): c.lathe([(0.001, 0.02), (0.032, 0.018), (0.04, 0.0)], "#454c4e", 4, P(s * 0.092, 0.0, 0), (0, 0, -s * 90), 9)
    return c


@person
def mender():
    J = skel(1.7, sh=0.185, lean=0.02)
    c = Char("mender", J)
    SK, SACK = "#93a5a4", "#b3a078"
    h = J[4] + V([0, 0.12, 0.03])
    P = lambda x, y, z: h + V([x, y, z])
    # stitched sackcloth hood
    hd = disp(U(ell(P(0, 0.0, 0), [0.115, 0.135, 0.125]), cone(P(0, 0.1, -0.03), P(0.02, 0.2, -0.1), 0.06, 0.02), cone(P(0, -0.08, -0.01), P(0, -0.17, -0.02), 0.09, 0.1), k=0.05), lambda p: 0.006 * np.sin(p[:, 1] * 70 + np.sin(p[:, 0] * 40)))
    c.blob(hd, 330, tone(SACK, 0.22, 14), (3, 4), vox=0.0155, rough=0.95)
    for s in (1, -1):
        c.blob(ell(P(s * 0.045, 0.018, 0.104), [0.025, 0.021, 0.022]), 30, "#1f1a17", 4, vox=0.011)
        c.blob(ell(P(s * 0.045, 0.018, 0.117), 0.0135), 24, SICK, 4, vox=0.007, emis=1.0)
    for i in range(6):
        x = -0.06 + i * 0.024; y = -0.055 - 0.01 * math.sin(i)
        c.tube([P(x, y + 0.017, 0.117 - x * x * 5), P(x + 0.006, y - 0.017, 0.12 - x * x * 5)], [0.004, 0.004], "#3b2420", 4, seg=3)
    c.tube([P(-0.068, -0.055, 0.1), P(0, -0.062, 0.122), P(0.068, -0.055, 0.1)], [0.005] * 3, "#3b2420", 4, seg=3)
    torso(c, 0.185, 0.135, shirt_tone(TINT), hem=0.42, flare=1.45, waist=0.92, fold=0.11, folds=5, seg=18, tint=0.95, ragged=0.2, skirt=0.8)
    y = J[2][1]
    # stained apron
    c.loft([([0, y + 0.02, 0.02], 0.15, 0.135), ([0, J[1][1], 0.02], 0.19, 0.142), ([0, J[0][1], 0.02], 0.2, 0.15), ([0, J[0][1] - 0.2, 0.03], 0.24, 0.19), ([0, J[0][1] - 0.38, 0.035], 0.27, 0.215)],
           lambda v: np.where((vnoise(v, 8, 6) > 0.66)[:, None], hexc("#7a3b38"), hexc("#d5ccb4") * (0.8 + 0.3 * vnoise(v, 12, 2))[:, None]), "skirt0.75", seg=9, arc=(-0.8, 0.8), cap=(False, False), crease=60)
    # the sack: a lumpy load with limbs pressing out
    sk = U(ell([0.0, y + 0.02, -0.27], [0.23, 0.24, 0.19]), ell([0.08, y + 0.2, -0.24], [0.13, 0.12, 0.12]), ell([-0.12, y - 0.13, -0.28], [0.15, 0.13, 0.14]), cone([0.0, y + 0.22, -0.2], [0.02, y + 0.33, -0.17], 0.07, 0.05), k=0.06)
    sk = disp(sk, lambda p: 0.009 * np.sin(p[:, 0] * 34 + p[:, 1] * 20) + 0.007 * np.sin(p[:, 1] * 50))
    c.blob(sk, 420, tone(SACK, 0.25, 9), "torso_noarm", vox=0.026, rough=0.95)
    c.tube([[0.02, y + 0.31, -0.17], [0.05, y + 0.25, -0.02], [0.08, y + 0.1, 0.13], [0.02, y - 0.05, 0.155]], [0.014] * 4, "#6d5136", "torso_noarm", seg=5)
    c.blob(U(cone([-0.12, y + 0.06, -0.4], [-0.2, y + 0.2, -0.47], 0.035, 0.024), ell([-0.215, y + 0.235, -0.48], [0.03, 0.045, 0.022]), k=0.02), 80, tone(SK), "torso_noarm", vox=0.016)
    wound(c, [0.1, y - 0.05, -0.44], 0.055, "torso_noarm", n=(0.3, 0, -1))
    for i in range(4):
        c.tube([[0.02 + i * 0.03, y - 0.0 + i * 0.045, -0.462 + i * 0.012], [0.07 + i * 0.03, y - 0.02 + i * 0.045, -0.452 + i * 0.012]], [0.006, 0.006], "#3b2420", "torso_noarm", seg=3)
    for s in (1, -1):
        sleeve(c, s, (0.068, 0.056, 0.05), shirt_tone(TINT), seg=8, tint=0.95, to=0.72); hand(c, s, tone(SK), 1.15, tris=90, claw=0.6)
        bare_leg(c, s, SK, (0.055, 0.042, 0.044, 0.03), 90)
        o = 7 if s > 0 else 10
        w, e = J[o], J[o - 1]; d = (w - e) / np.linalg.norm(w - e)
        for i in range(3):  # long needles
            a = w + d * 0.1 + V([0, 0, 0.03 - i * 0.03])
            c.tube([a, a + d * (0.27 - 0.03 * i) + V([s * 0.02 * (i - 1), 0, 0.05 * (1 - i)])], [0.008, 0.002], "#dfe6e2", o, seg=4, metal=0.8, rough=0.25, emis=0.08)
        if s > 0: c.tube([w + d * 0.36, w + d * 0.25 + V([0.05, -0.05, 0.09]), w + V([0.0, -0.1, 0.12]), [0.1, J[0][1] - 0.05, 0.19]], [0.004] * 4, "#a83a3a", (7, 0), seg=3)
    return c


LO = dict(drifter_a=640, drifter_b=640, drifter_c=700, skitter=640, listener=760, blister=760, slab=900, gob=760, crier=760, low=640, echo=900, mender=820)
