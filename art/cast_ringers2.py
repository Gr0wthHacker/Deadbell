"""Six more Ringers: Juno, Bram, Tilda, Hollis, Vesper and Cass, and Button the tin dog."""
from cast import *  # noqa
from cast import BUILD, person  # noqa

TAU = 2 * math.pi
_boots, _arms, _belts, _legs = boots, arms, belts, legs_
def legs_(*a, **k): _legs(*a, **{"seg": 8, "rows": 6, **k})
def boots(*a, **k): _boots(*a, **{"seg": 8, **k})
def arms(*a, **k): return _arms(*a, **{"seg": 9, "rows": 9, **k})
def belts(*a, **k): _belts(*a, **{"seg": 16, **k})
GOLD = "#e0a850"


def lay(ch, G, T, y, bands, col, t0=-math.pi, t1=math.pi, n=20, bind="torso", closed=True, **kw):
    """a strip that lies on a shell at height y. bands: (dy, lift)"""
    A = np.linspace(t0, t1, n, endpoint=not closed); yy = y if callable(y) else (lambda a: y)
    R = [[on_grid(G, T, None, a, yy(a) + dy, o)[0] for a in A] for dy, o in bands]
    kw.setdefault("kind", "cloth"); return sheet(ch, R, col, bind, closed=closed, **kw)


def star(ch, p, n, r, col, bind, k=0.45, h=0.12, pts=5, turn=0.0, up=(0, 1, 0), **kw):
    """a flat star with a raised middle"""
    M = frame_to(n, up); p = V(p, float); vs = [p + M @ V([0, 0, h * r])]
    for i in range(pts * 2): a = turn + i * math.pi / pts; q = r * (k if i % 2 else 1); vs.append(p + M @ V([math.sin(a) * q, math.cos(a) * q, 0]))
    m = pts * 2; F = [(0, 1 + (i + 1) % m, 1 + i) for i in range(m)]
    kw.setdefault("crease", 10); return ch.add(vs, F, col, bind, **kw)


def cog(ch, p, n, r, t, bind, teeth=8, col=BRONZE, hole=0.32, up=(0, 1, 0), turn=0.0):
    """a toothed wheel, face along n"""
    M = frame_to(n, up); p = V(p, float); A = []
    for i in range(teeth): a = i / teeth * TAU + turn; w = TAU / teeth; A += [(a - 0.27 * w, 0.8), (a - 0.17 * w, 1.0), (a + 0.17 * w, 1.0), (a + 0.27 * w, 0.8)]
    ring = lambda k, z, flat=None: [p + M @ V([math.sin(a) * r * (q if flat is None else flat) * k, math.cos(a) * r * (q if flat is None else flat) * k, z]) for a, q in A]
    G = [ring(1, 0), ring(1, t), ring(1, t * 0.8, 0.62), ring(1, t * 1.1, hole)]; c = np.repeat(np.array([0.6, 1.2, 0.8, 1.2])[:, None] * hexc(col), len(A), 0)
    sheet(ch, G, np.clip(c, 0, 1), bind, closed=True, caps=(False, True), ref=p - M[:, 2] * 0.08, wear=0, kind="metal", rough=0.32, metal=0.75, crease=35)


def spring(ch, a, b, r, turns, bind, w=0.004, col="#aab2b6", seg=4, n=None):
    a, b = V(a, float), V(b, float); d = b - a; M = frame_to(d, (0, 1, 0) if abs(d[1]) < 0.9 * np.linalg.norm(d) else (1, 0, 0)); n = n or turns * 8 + 1; u = np.linspace(0, 1, n)
    P = a + d * u[:, None] + (M @ np.stack([np.cos(u * TAU * turns) * r, np.sin(u * TAU * turns) * r, 0 * u])).T
    pipe(ch, P, [w, w], col, bind, seg=seg, kind="metal", metal=0.75, rough=0.3, crease=80, caps=(True, True))


def tuck(ch, G, T, xs, y, col, bind, r=0.0045, lift=0.012, n=None, **kw):
    """a chain or cord slung between points on a shell. xs: angles, y: heights"""
    P = [on_grid(G, T, None, a, b, lift)[0] for a, b in zip(xs, y)]; n = n or len(P) * 3; a = hexc(col)
    pipe(ch, P, [r, r * 1.1], lambda v: np.clip(a * (0.72 + 0.4 * (np.arange(len(v)) // 4 % 2))[:, None], 0, 1), bind, seg=4, n=n, **{**dict(kind="metal", metal=0.8, rough=0.3), **kw})


def shifted(c, dy, fn):
    """runs fn as if the body stood dy lower, then lifts what it made"""
    k = len(c.parts); c.J[:, 1] -= dy; fn(); c.J[:, 1] += dy
    for p in c.parts[k:]: p["v"][:, 1] += dy


def around(c, f, k, y, r=1.0, n=18, z=-0.01, tilt=0.0, w=0.088, d=0.104):
    """a ring round the head in head units"""
    T = np.linspace(0, TAU, n, endpoint=False); return np.array([f.P(math.sin(t) * w * r, y + tilt * math.cos(t), math.cos(t) * d * r + z) for t in T])


def wrist(J, s, a=0.5):
    """a point on the forearm and the way it runs"""
    o = 6 if s > 0 else 9; d = J[o + 1] - J[o]; return J[o] + d * a, d / np.linalg.norm(d), o


@person
def juno():
    J = skel(1.6, sh=0.16, hip=0.095, neck=0.078); UP = 0.07; J[:, 1] += UP
    c = Figure("juno", J); PINK, YEL, k = "#e23f74", "#f4c33c", 1.18; pink, dark = cloth_tone(PINK, low=0.1, var=0.06), cloth_tone("#2b3550", low=0.3)
    ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]
    f = face(c, "#98674a", k, iris="#6a3f1a", lips="#89523f", hair="#20120e", brows="#1a0e0b", w=1.02, jaw=0.94, chin=0.94, nose=0.84, nlen=0.9, smile=0.45, smirk=0.7, full=1.0, cheek=1.18, lids=(0.0128, 0.0082), tilt=0.1, bshape=(0.0, 0.004, 0.002), bthick=1.1, fine=0.365, lift=1.0, blush=0.8, hairline=0.06, gaze=(-0.08, 0.05), proj=0.85, wing=1.12, bridge=0.95, tip=0.98, ew=1.14, uneven=0.0024, sunk=0.0, eye=0.0232, mw=0.0268)
    h, P = f.c, f.P; H = "#2a1712"
    # hair combed up from the brow and nape into two round puffs
    B = [P(s * 0.066, 0.112, -0.022) for s in (1, -1)]
    for i in range(17):
        a = (i + 0.5) / 17 * TAU; s = 1 if math.sin(a) > 0 else -1; e = P(s * 0.05, 0.108, -0.022); fr = math.cos(a)
        y0 = 0.062 + 0.012 * max(0, fr) if fr > 0.25 else 0.03 - 0.055 * max(0, -fr); p0 = P(math.sin(a) * 0.07, y0 - 0.004, math.cos(a) * 0.084 - 0.012); m = P(math.sin(a) * 0.083, y0 * 0.55 + 0.045, math.cos(a) * 0.095 - 0.012)
        lock(c, [p0, m, e], 0.02 * k, 0.01, H, "head", n=5, out=P(0, 0.03, -0.012), k=1.0 + 0.3 * (i % 2), root=0.2, tip=0.7)
    lock(c, [P(-0.002, 0.078, 0.086), P(-0.03, 0.05, 0.099), P(-0.05, 0.03, 0.086), P(-0.047, 0.012, 0.081)], 0.009, 0.006, H, "head", n=6, out=h, k=1.6, tip=0.1); lock(c, [P(0.006, 0.078, 0.086), P(0.035, 0.056, 0.096), P(0.056, 0.032, 0.08)], 0.008, 0.005, H, "head", n=5, out=h, k=1.5, tip=0.1)
    for s, b in zip((1, -1), B):
        o = b + V([s * 0.066, 0.05, -0.012]); fz = lambda p, o=o: 0.012 * np.sin(p[:, 0] * 105 + np.sin(p[:, 1] * 90) * 1.4) * np.sin(p[:, 1] * 100 + 1) * np.sin(p[:, 2] * 97 + 2) - 0.008 * vnoise(p, 46, 3)
        q = len(c.parts); c.blob(disp(ell(o, (0.083, 0.079, 0.081)), fz), 205, "#2a1712", (4,), vox=0.0115, smooth=0, kind="fur", rough=0.8, crease=110)
        p = c.parts[q]; r = np.linalg.norm(p["v"] - o, axis=1); p["c"] = np.clip(hexc("#3a2019") * (0.45 + 1.3 * ss(0.068, 0.086, r))[:, None] + hexc("#6a3b24") * (0.35 * ss(0.0, 0.08, p["v"][:, 1] - o[1]))[:, None], 0, 1)
        d = (o - b) / np.linalg.norm(o - b); pipe(c, [b + d * -0.012, b + d * 0.004, b + d * 0.02], [0.03, 0.037, 0.031], YEL, "head", seg=9, caps=(False, False), kind="cloth", crease=60)
        for q in (1, -1): ribbon(c, [b, b + V([s * 0.03 * (q > 0) - s * 0.004, -0.02, -0.034]), b + V([s * 0.02 + s * q * 0.012, -0.075, -0.045]), b + V([s * 0.026 + s * q * 0.022, -0.12, -0.052])], [0.006, 0.013, 0.013, 0.007], 0.003, YEL, (3, 4), n=6, ref=h, kind="cloth")
    # headset: band, two cups, a thin arm to the lips
    A = np.linspace(-1.5, 1.5, 10); ribbon(c, [P(math.sin(a) * 0.096, 0.008 + math.cos(a) * 0.122, 0.018) for a in A], 0.0095, 0.006, "#f3ead2", "head", ref=P(0, 0.0, 0.018), kind="plain", rough=0.35)
    for s in (1, -1):
        c.lathe([(0.001, 0.02), (0.015, 0.02), (0.018, 0.016), (0.028, 0.014), (0.031, 0.006), (0.029, -0.012)], lambda v: np.where((np.linalg.norm(v - P(s * 0.112, 0.002, 0.008), axis=1) < 0.021)[:, None], hexc("#5ed0c8"), hexc(YEL)), "head", P(s * 0.094, 0.002, 0.008), (0, 0, -90 * s), 9, rough=0.35, kind="plain", crease=40)
    pipe(c, [P(-0.1, -0.012, 0.02), P(-0.092, -0.052, 0.06), P(-0.05, -0.073, 0.099)], [0.0028, 0.0024], "#3a3a44", "head", seg=4, n=6, metal=0.4, rough=0.4); c.blob(ell(P(-0.046, -0.073, 0.102), (0.011, 0.0085, 0.0085)), 30, "#22222a", "head", vox=0.005, kind="knit", crease=120)
    # shirt with stripes, then a short jacket
    w, d = 0.168, 0.118
    prof = [(ny + 0.01, 0.066, 0.064, 0), (sy + 0.03, w * 0.66, d * 0.74, -0.008), (sy - 0.02, w * 0.94, d * 0.95, 0), (cy, w * 0.93, d * 1.04, 0.008), (my + 0.02, 0.134, d * 0.94, 0.004), (hy + 0.03, 0.142, d * 1.0, 0), (hy - 0.05, 0.158, d * 1.1, -0.004), (hy - 0.1, 0.12, d * 0.85, 0)]
    T = np.linspace(-math.pi, math.pi, 14, endpoint=False); ys = [ny - 0.01, sy - 0.03, my + 0.05, my + 0.02, my - 0.012, my - 0.045, hy + 0.035, hy - 0.0, hy - 0.05, hy - 0.1]; G = shell(None, prof, T, ys)
    C = cloth_tone("#f3ead2", low=0)(G.reshape(-1, 3)).reshape(G.shape); C[3] = C[5] = hexc("#2f8f94"); C[6:] = hexc("#1d6f78"); sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="cloth", crease=80); BG, BT = G, T
    T = ring_t(15, (0.0, 1.62, -1.62)); jh = my - 0.015
    fold = lambda t, y, u: 0.007 * np.sin(t * 9 + 1.5 * np.sin(y * 40)) * gauss(y, jh + 0.05, 0.045) + 0.005 * np.sin(np.abs(t) * 7 - (y - cy) * 46) * gauss(np.abs(t), 1.2, 0.5) * gauss(y, sy - 0.11, 0.09) + 0.02 * gauss(y, jh + 0.055, 0.035)
    G = shell(None, [(ny + 0.015, 0.074, 0.072, 0), (sy + 0.035, w * 0.72, d * 0.8, -0.008), (sy - 0.005, w * 1.03, d * 1.02, -0.004), (sy - 0.08, w * 1.08, d * 1.16, 0.006), (cy - 0.02, w * 1.08, d * 1.17, 0.006), (jh, 0.152, d * 1.1, 0.002), (jh - 0.05, 0.148, d * 1.06, 0)], T, [ny, sy + 0.04, sy + 0.01, sy - 0.036, sy - 0.041, sy - 0.1, jh + 0.075, jh + 0.045, jh + 0.018, jh + 0.012, jh - 0.022, jh - 0.028], disp_=fold); JG, JT = G, T
    C = gpaint(G, T, pink, (1.62, -1.62)); C[:4] = cloth_tone("#f7eed8", low=0)(G[:4].reshape(-1, 3)).reshape(G[:4].shape); C[3] *= 0.8; C[-3:] = hexc(YEL); C[-3] *= 0.6; C[-2] *= (0.85 + 0.25 * (np.arange(len(T)) % 2))[:, None]; C[:, np.abs(T) < 1e-6] = hexc("#8a1f45")
    sheet(c, G, np.clip(C, 0, 1), "torso", closed=True, thick=0.008, inner="#8a1f45", back=(-4, -1), kind="cloth", crease=78, rough=0.6)
    for i in range(6): q, N = on_grid(G, T, None, 0.0, sy - 0.02 - i * 0.043, 0.002); c.box(q, [0.017, 0.012, 0.006], GOLD, "torso_noarm", bevel=0, metal=0.7, rough=0.3, kind="metal")
    fold_collar(c, ((0.092, 0.0, 0), (0.1, 0.045, 0), (0.11, 0.052, 0.1), (0.132, 0.022, 0.7), (0.138, 0.0, 1)), cloth_tone(YEL, low=0), gap=0.36, drop=0.04, n=13, edge=1.1)
    # tram tickets sewn along the hem and cuffs
    TC = ["#f7eed8", "#5ed0c8", "#f7eed8", YEL]
    for i in range(14):
        a = -math.pi + (i + 0.5) * TAU / 14
        if abs(a) < 0.15: continue
        q, N = on_grid(G, T, None, a, jh - 0.012, 0.006); ry = math.degrees(math.atan2(N[0], N[2])); c.box(q + V([0, -0.024, 0]), [0.034, 0.058, 0.0035], TC[i % 4], "torso_noarm", (0, ry, 7 * (-1) ** i), 0, kind="plain", rough=0.9)
        if i % 4 != 3: c.box(q + V([N[0], 0, N[2]]) * 0.0024 + V([0, -0.03, 0]), [0.024, 0.009, 0.003], PINK, "torso_noarm", (0, ry, 7 * (-1) ** i), 0)
    # a winged letter on the back
    e = lambda x, y, o: on_grid(G, T, None, math.pi - x / 0.135 if x >= 0 else -math.pi - x / 0.135, cy + 0.045 + y, o)[0]
    R = [[e(x, y, 0.007) for x in np.linspace(-0.05, 0.05, 5)] for y in (0.033, 0.0, -0.033)]; sheet(c, R, "#fff6e0", "torso_noarm", thick=0.006, back=(0, -1), ref=[0, cy, 0], wear=0, kind="cloth", crease=50)
    for s in (1, -1): ribbon(c, [e(s * 0.05, 0.031, 0.009), e(s * 0.025, 0.008, 0.011), e(0, -0.004, 0.011)], 0.0035, 0.002, "#2b3550", "torso_noarm", ref=[0, cy, 0], kind="cloth")
    for s in (1, -1):
        for j in range(3): ribbon(c, [e(s * 0.052, 0.022 - j * 0.017, 0.006), e(s * (0.085 - j * 0.004), 0.034 - j * 0.02, 0.008), e(s * (0.118 - j * 0.014), 0.054 - j * 0.024, 0.006)], [0.008, 0.009, 0.003], 0.003, [YEL, "#ffdb70", YEL][j], "torso_noarm", ref=[0, cy, 0], kind="cloth")
    for s in (1, -1):
        cr = cloth_tone("#f7eed8", low=0); a_, e_ = J[5 if s > 0 else 8], J[6 if s > 0 else 9]; ax = e_ - a_
        arms(c, s, (0.073, 0.064, 0.053), pink, to=0.84, gather=0.006, rough=0.6)
        for t, w_, col in ((0.52, 0.062, '#f7eed8'), (0.74, 0.026, YEL)): pipe(c, [a_ + ax * t - ax / np.linalg.norm(ax) * w_ * 0.5, a_ + ax * t - ax / np.linalg.norm(ax) * (w_ * 0.5 - 0.003), a_ + ax * t + ax / np.linalg.norm(ax) * (w_ * 0.5 - 0.003), a_ + ax * t + ax / np.linalg.norm(ax) * w_ * 0.5], [0.066, 0.0725, 0.0715, 0.065], col, o_ := (5 if s > 0 else 8), seg=11, caps=(False, False), kind='cloth', crease=50)
        cuffs(c, s, 0.05, cloth_tone(YEL, low=0), l=0.045, to=0.92, flare=1.02); m, dd, o = wrist(J, s, 0.86); x, z, _ = path_frames(np.array([m, m + dd]))
        for i in range(5): q = -1.9 + i * 0.95; n = x[0] * math.sin(q) * s + z[0] * math.cos(q); M = frame_to(n, -dd); c.box(m + n * 0.06 + dd * 0.012, [0.024, 0.036, 0.003], lambda v, i=i: np.tile(hexc(TC[i % 4]), (len(v), 1)), o, (0, math.degrees(math.atan2(n[0], n[2])), s * 24), 0, kind="plain")
        Q = hands(c, s, "#98674a", 1.1, glove=False, nails="#d0a592"); pipe(c, [Q(-0.025, 0, 0), Q(0.0, 0, -0.002), Q(0.036, 0.001, -0.0125), Q(0.066, 0.0, -0.0225)], [(0.03, 0.034), (0.034, 0.038), (0.0225, 0.0495), (0.0215, 0.0525)], "#2b3550", o + 1, seg=9, caps=(False, False), kind="leather", crease=60)
        lg = 11 if s > 0 else 14; L = hexc("#2b3550"); ST = hexc(YEL)
        legs_(c, s, (0.088, 0.066, 0.05), dark, to=0.62, amp=0.7)
        a, kn, ft = J[lg], J[lg + 1], J[lg + 2]; sh_ = cloth_tone("#1d6f78", low=0)     # puffed shorts
        for y0, y1 in ((0.74, 0.6), (0.46, 0.34)): ax_ = lambda t: kn + ((a - kn) * (t - 0.53) / 0.47 if t > 0.53 else (ft - kn) * (0.53 - t) / 0.44); ribbon(c, [ax_(y) + V([s * (0.076 if y > 0.55 else 0.066), 0, 0.0]) for y in (y0, (y0 + y1) / 2, y1)], 0.017, 0.004, YEL, 'legL' if s > 0 else 'legR', ref=[[s, 0, 0]] * 3, kind='cloth')
        pipe(c, [a + V([-s * 0.03, 0.06, 0]), a + V([s * 0.004, 0.02, 0]), a + V([s * 0.012, -0.05, 0]), a + V([s * 0.012, -0.12, 0.003]), a + V([s * 0.01, -0.165, 0.004]), a + V([s * 0.01, -0.18, 0.004]), a + V([s * 0.01, -0.183, 0.004])], [(0.07, 0.09), (0.098, 0.116), (0.107, 0.12), (0.112, 0.121), (0.094, 0.101), (0.097, 0.104), (0.085, 0.092)], sh_, (0, lg, lg + 1), seg=11, n=7, kind="cloth", wear=0.8, crease=80, bump=lambda t, u: 0.045 * np.sin(t * 7 + u * 3) * (u > 0.2), caps=(True, False))
        # knee pad: a cup in a frame, two straps
        q = kn + V([0, 0.008, 0.045]); c.blob(U(ell(q + V([0, 0, 0.004]), (0.056, 0.068, 0.034)), ell(q + V([0, -0.012, 0.022]), (0.034, 0.03, 0.022)), k=0.012), 90, PINK, (lg, lg + 1), vox=0.013, kind="plain", rough=0.35, crease=70); star(c, q + V([0, 0.006, 0.046]), (0, 0, 1), 0.026, "#f7eed8", (lg, lg + 1), k=0.5, h=0.3, kind="plain")
        for y in (0.05, -0.05): pipe(c, [kn + V([0, y - 0.013, 0]), kn + V([0, y, 0]), kn + V([0, y + 0.013, 0])], [0.063, 0.071, 0.063], "#22222a", lg if y > 0 else lg + 1, seg=10, caps=(False, False), kind="leather", crease=40)
        # skates: boot, plate, four wheels and a stop
        shifted(c, UP, lambda: boots(c, s, "#f1e4c6", 1.02, top=0.235, laces=PINK, cuff=PINK, cap="#5ed0c8", sole="#c9a24a", straps=(0.17,), welt=YEL))
        x0, z0 = ft[0] + s * 0.004, ft[2]; c.box([x0, 0.066, z0 + 0.06], [0.055, 0.014, 0.2], "#9aa4a8", lg + 2, bevel=0.004, metal=0.7, rough=0.3, kind="metal")
        for dz in (-0.018, 0.13):
            c.box([x0, 0.045, z0 + dz], [0.028, 0.04, 0.03], "#7c868a", lg + 2, bevel=0, metal=0.7, rough=0.3, kind="metal")
            for q in (1, -1): c.lathe([(0.001, 0.019), (0.024, 0.018), (0.0365, 0.009), (0.0365, -0.009), (0.024, -0.017)], lambda v, y=0.036, z=z0 + dz: np.where((np.hypot(v[:, 1] - y, v[:, 2] - z) < 0.02)[:, None], hexc("#f7eed8"), hexc(YEL)), lg + 2, [x0 + q * 0.043, 0.0365, z0 + dz], (0, 0, -90 * q), 7, rough=0.35, kind="plain", crease=45)
        pipe(c, [[x0, 0.062, z0 + 0.165], [x0, 0.045, z0 + 0.19]], [0.02, 0.024], PINK, lg + 2, seg=8, kind="plain", rough=0.6, crease=40)
    belts(c, BG, BT, hy + 0.012, "#f7eed8", h=0.016, bw=0.044)
    # the bag: strap across, a big flap, letters that will not stay in
    Bc = V([0.235, hy - 0.07, -0.03]); TEAL = "#2aa39a"; bt = cloth_tone(TEAL, low=0, var=0.09); bd = (0, 11); M = rotm(0, 76, 0)
    c.blob(disp(rbox(Bc, [0.135, 0.105, 0.05], 0.03, (0, 76, 0)), lambda p: 0.004 * np.sin(p[:, 1] * 50) * np.sin(p[:, 2] * 30)), 150, bt, bd, vox=0.017, kind="cloth", crease=70)
    bq = lambda x, y, z: Bc + M @ V([x, y, z]); X = np.linspace(-1, 1, 7); R = []
    for y, z, q in ((0.09, -0.05, 1), (0.112, -0.02, 1), (0.116, 0.02, 1), (0.1, 0.056, 1.0), (0.05, 0.064, 1.02), (0.0, 0.066, 1.02), (-0.035, 0.064, 1.0)): R.append([bq(x * 0.146 * q, y + (0.022 * x * x if y < 0 else 0), z) for x in X])
    cc = np.tile(hexc("#1d827e"), (7, 7, 1)); cc[-1] = hexc(YEL); cc[:, 0] = cc[:, -1] = hexc(YEL); sheet(c, R, cc, bd, thick=0.007, back=(0, 3, -1), ref=Bc - M @ V([0, 0.05, 0.05]), wear=0.4, kind="cloth", crease=60)
    star(c, bq(0, 0.03, 0.0725), M @ V([0, 0, 1.0]), 0.034, YEL, bd, kind="plain")
    for i, (x, y, z, r, q) in enumerate(((-0.09, 0.135, 0.0, 9, 0), (-0.045, 0.158, -0.02, -7, 1), (0.01, 0.142, 0.01, 4, 0), (0.05, 0.165, -0.014, -12, 2), (0.095, 0.138, 0.004, 14, 0))):
        o = bq(x, y, z); c.box(o, [0.075, 0.062, 0.006], ["#fff6e0", "#ffd9c4", "#d6efe8"][q], bd, (0, 76, r), 0, kind="plain", rough=0.95)
        n = M @ V([0, 0, 1.0]); c.box(o + n * 0.0042 + V([0, 0.012, 0]) + M @ V([0.02, 0, 0]), [0.015, 0.018, 0.002], PINK, bd, (0, 76, r), 0)
    S = [(1.95, my - 0.0), (1.2, cy - 0.07), (0.62, cy + 0.01), (0.0, sy - 0.04), (-0.5, sy + 0.02)]; q = [on_grid(JG, JT, None, t, y, 0.006) for t, y in S]
    pts = [(bq(0.12, 0.09, 0.0), V([1, 0, 0.2]))] + q + [(V([-0.088, sy + 0.068, -0.01]), V([-0.3, 1, 0]))] + [on_grid(JG, JT, None, t, y, 0.006) for t, y in ((-2.55, sy + 0.0), (3.0, cy), (2.4, my + 0.03))] + [(bq(-0.12, 0.09, 0.0), V([1, 0, -0.4]))]
    ribbon(c, [a for a, _ in pts], 0.019, 0.006, "#f7eed8", "torso_noarm", n=19, ref=[b_ for _, b_ in pts], kind="cloth"); q, N = on_grid(JG, JT, None, 0.62, cy + 0.01, 0.012); buckle(c, q, N, 0.044, 0.034, "torso_noarm")
    return c


@person
def bram():
    J = skel(2.0, sh=0.285, hip=0.13, up=0.28, fo=0.255, neck=0.072)
    c = Figure("bram", J); k = 1.32; MOSS, BR = "#64744e", "#4a3526"; ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]
    hem = 0.34

    def coat(v):
        n = 0.65 * vnoise(v, 7, 1) + 0.35 * vnoise(v, 22, 3); q = hexc(MOSS) * (0.9 + 0.22 * n)[:, None]
        t = ss(0.62, 0.36, v[:, 1] + 0.22 * (vnoise(v, 9, 5) - 0.5) + 0.07 * (vnoise(v, 38, 6) - 0.5)) * 0.88; return q * (1 - t[:, None]) + hexc("#5a432c") * (0.8 + 0.45 * vnoise(v, 28, 8))[:, None] * t[:, None]
    f = face(c, "#d8a98c", k, iris="#4f7d8c", lips="#b47c6c", hair="#b98a4c", brows="#a87434", w=1.12, jaw=1.2, chin=1.1, cheek=1.22, nose=1.16, nlen=0.96, brow=1.05, smile=0.7, full=0.7, mw=0.026, lids=(0.0092, 0.0066), tilt=-0.16, bshape=(0.0075, 0.0035, -0.0055), bthick=1.75, blush=1.1, fine=0.33, age=0.35, lift=1.0, eye=0.0205, proj=0.8, wing=1.2, bridge=1.3, bend=-0.003, tip=1.1, square=1.0, uneven=0.002, scars=(((0.05, -0.012), (0.056, -0.024), (0.056, -0.036)),))
    h, P = f.c, f.P; H = "#c08a48"; mid = h + V([0, 0, -0.02])
    # hair to the collar
    for i in range(11):
        a = math.radians(84 + 192 * i / 10); q = lambda y, r: P(math.sin(a) * 0.096 * r, y, math.cos(a) * 0.106 * r - 0.012)
        lock(c, [q(0.07, 0.98), q(0.02, 1.1), q(-0.045, 1.13), q(-0.09 - 0.012 * (i % 3), 1.04), q(-0.118 - 0.014 * (i % 2), 1.16)], 0.036, 0.015, H, "head", n=5, out=mid, k=0.86 + 0.14 * (i % 3), root=0.9, tip=0.1)
    # a broad beard in three layers, two plaits down the middle
    for ly, n, ln, wd in ((0, 7, 0.085, 0.042), (1, 10, 0.088, 0.0255), (2, 8, 0.078, 0.02)):
        for i in range(n):
            u = (i / (n - 1)) * 2 - 1; a = u * (1.42 - 0.25 * ly); q = abs(u); y0 = [-0.016 - 0.055 * (1 - q ** 2.2), -0.034 - 0.047 * (1 - q ** 2), -0.056 - 0.026 * (1 - q ** 2)][ly]
            d = V([math.sin(a), 0, math.cos(a)]); p0 = (f.on(d[0], (y0 + 0.012) / 0.09, d[2], -0.002) - h) / k; L = ln * (0.72 + 0.7 * (1 - q)) * (1 + 0.14 * math.sin(i * 2.7 + ly)); ou = V([d[0] * 1.0, 0, 0.75 * d[2] + 0.2]); g = 0.009 + 0.009 * ly; w_ = 0.005 * math.sin(i * 1.9 + ly)
            lock(c, [P(*x) for x in (p0, p0 + ou * (g + 0.01) + V([w_, -L * 0.35, 0]), p0 + ou * (g + 0.012) + V([-p0[0] * 0.05 + w_, -L * 0.8, 0.002]), p0 + ou * g * 0.7 + V([-p0[0] * 0.3 - w_, -L * 1.18, 0.0]))], wd * k, 0.0125 * k, "#c8924c", (3, 4), n=5, out=h + V([0, -0.06, 0.0]), k=[0.72, 0.95, 1.12][ly] + 0.08 * (i % 2), root=0.75, tip=0.1)
    for s in (1, -1):
        for j in range(4): y = -0.118 - j * 0.026; c.blob(ell(P(s * 0.021 + 0.003 * (-1) ** j, y, 0.112 - j * 0.001), V([0.017 - j * 0.0012, 0.0165, 0.0135]) * k, (0, 0, 28 * (-1) ** j)), 34, hexc("#d6a055") * (1.0 + 0.1 * (j % 2)), (3, 4), vox=0.0105, kind="hair", crease=120)
        pipe(c, [P(s * 0.021, -0.208, 0.109), P(s * 0.021, -0.222, 0.109)], [0.013, 0.013], BRONZE, (3, 4), seg=7, kind="metal", metal=0.7, rough=0.3); lock(c, [P(s * 0.021, -0.22, 0.109), P(s * 0.022, -0.236, 0.111), P(s * 0.02, -0.256, 0.107)], 0.014, 0.011, "#d6a055", (3, 4), n=4, out=h)
        lock(c, [P(s * 0.001, -0.041, 0.106), P(s * 0.022, -0.044, 0.108), P(s * 0.043, -0.058, 0.098), P(s * 0.058, -0.085, 0.088)], 0.0155, 0.0135, "#d6a055", "head", n=7, out=h, k=1.12, root=0.7, tip=0.1); lock(c, [P(s * 0.001, -0.038, 0.109), P(s * 0.02, -0.04, 0.112), P(s * 0.036, -0.05, 0.105)], 0.009, 0.007, "#d6a055", "head", n=4, out=h, k=1.3, tip=0.1)
    # a wide felt hat, dented and drooping, with a daisy in the band
    T = np.linspace(0, TAU, 17, endpoint=False); tl = rotm(-6, 0, -3).T; t0 = P(0, 0.074, -0.01); G = []; C = []
    for y, r, m, w in ((-0.012, 0.98, 0.5, 0), (0.0, 1.03, 0.6, 0), (0.0, 1.5, 0.75, 0.6), (-0.004, 1.82, 0.9, 1), (0.005, 1.86, 1.35, 1), (0.012, 1.5, 0.95, 0.6), (0.014, 1.07, 0.7, 0), (0.05, 1.03, 0.95, 0), (0.09, 1.0, 1.0, 0), (0.118, 0.9, 1.15, 0.2), (0.122, 0.72, 1.1, 0.2), (0.106, 0.35, 0.8, 0)):
        wv = w * (0.014 * np.sin(T * 2 + 0.7) + 0.008 * np.sin(T * 3 + 2) - 0.012 * (r > 1.4) * (r - 1)); G.append(np.stack([np.sin(T) * 0.098 * r * k, (y + wv) * k - (0.012 * np.exp(-((np.cos(T) - 0.6) / 0.4) ** 2) * (y > 0.1)), np.cos(T) * 0.112 * r * k], 1) @ tl + t0); C.append(hexc("#4d3a2a") * m * (0.86 + 0.28 * vnoise(G[-1], 14, 1))[:, None])
    sheet(c, G, np.clip(C, 0, 1), "head", closed=True, caps=(False, True), kind="cloth", rough=0.9, crease=60, wear=0.4)
    hb = lambda a, y, o=0.0: V([math.sin(a) * (0.098 * 1.05 * k + o), y * k, math.cos(a) * (0.112 * 1.05 * k + o)]) @ tl + t0
    A = np.linspace(0, TAU, 18, endpoint=False); sheet(c, [[hb(a, y, o) for a in A] for y, o in ((0.014, 0), (0.017, 0.004), (0.04, 0.003), (0.043, -0.004))], np.repeat(np.array([0.6, 1.1, 1.0, 0.6])[:, None] * hexc("#a8552f"), 18, 0), "head", closed=True, wear=0, kind="cloth", crease=60)
    q = hb(0.62, 0.044, 0.012); n = V([math.sin(0.62), 0.45, math.cos(0.62)]); star(c, q, n, 0.03, "#fff8ea", "head", k=0.5, h=0.1, pts=9, kind="plain", rough=0.9); star(c, q - n * 0.002, n, 0.034, "#e6dcc4", "head", k=0.5, h=0.1, pts=9, turn=0.35, kind="plain", rough=0.9); button(c, q + n * 0.002, n, 0.011, "head", "#f4b93a", 7); pipe(c, [q - n * 0.004, q + V([-0.012, -0.035, -0.002]), q + V([-0.008, -0.06, -0.006])], [0.0028] * 2, "#5f8a3c", "head", seg=4)
    # shirt, waistcoat, belly
    prof = [(ny + 0.02, 0.1, 0.095, 0), (sy + 0.03, 0.19, 0.135, -0.008), (sy - 0.03, 0.262, 0.18, 0), (cy, 0.27, 0.2, 0.016), (my, 0.27, 0.218, 0.03), (hy + 0.04, 0.268, 0.21, 0.026), (hy - 0.06, 0.262, 0.2, 0.012), (hy - 0.12, 0.22, 0.16, 0)]
    T = np.linspace(-math.pi, math.pi, 16, endpoint=False); G = shell(None, prof, T, [ny + 0.0, sy - 0.03, my + 0.05, my - 0.03, hy + 0.045, hy + 0.04, hy - 0.04, hy - 0.12]); BG, BT = G, T
    C = cloth_tone("#d8cba8", low=0)(G.reshape(-1, 3)).reshape(G.shape); C[5:] = hexc("#54463a"); sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="cloth", crease=80)
    A = np.linspace(-1.1, 1.1, 11); ac = np.abs(A); top = np.interp(ac, [0, 0.12, 0.6, 1.1], [cy - 0.02, cy, sy, sy]); bot = hy + 0.0 - 0.05 * gauss(ac, 0.32, 0.25)
    R = np.array([[on_grid(BG, BT, None, a, tp + (bt - tp) * u, 0.017 + 0.004 * math.sin(a * 8 + u * 11) * u)[0] for a, tp, bt in zip(A, top, bot)] for u in np.linspace(0, 1, 8)]); C = cloth_tone("#8a4f34", low=0, var=0.12)(R.reshape(-1, 3)).reshape(R.shape); C[0] *= 0.7; C[-1] *= 0.7; C[:, 5] *= 0.6; sheet(c, R, C, "torso_noarm", thick=0.008, back=(0, -1), kind="cloth", crease=70)
    for i in range(4): q, N = on_grid(BG, BT, None, 0.075, cy - 0.05 - i * 0.075, 0.016); button(c, q, N, 0.0145, "torso_noarm", "#d8c294")
    # the greatcoat: open in front, wide skirts, mud to the knee
    rr = curve([(ny + 0.01, 0.12, 0.12, -0.01, 0.6), (sy + 0.036, 0.215, 0.155, -0.012, 0.56), (sy - 0.02, 0.3, 0.2, -0.004, 0.58), (sy - 0.12, 0.312, 0.222, 0.004, 0.64), (cy - 0.04, 0.312, 0.236, 0.01, 0.7), (my, 0.31, 0.246, 0.014, 0.66), (hy + 0.03, 0.312, 0.244, 0.01, 0.6), (hy - 0.16, 0.352, 0.28, 0.0, 0.62), (hy - 0.42, 0.4, 0.322, -0.008, 0.68), (hem, 0.43, 0.352, -0.014, 0.74)], 12); n = 21; V_ = np.linspace(0, 1, n); G = []
    for i, (y, rx, rz, zo, g) in enumerate(rr):
        a = g + (TAU - 2 * g) * V_; u = ss(hy + 0.05, hem, y); q = np.sin(a * 7 + 0.4 + 0.7 * np.sin(a * 2)); r_ = 1 + 0.055 * u * np.sign(q) * np.abs(q) ** 0.8 + 0.018 * np.sin(np.abs(a - math.pi) * 6 + y * 40) * gauss(y, sy - 0.15, 0.13) + 0.014 * np.sin(a * 13 + y * 30) * gauss(y, hy + 0.09, 0.07)
        p_ = 2 / 2.3; s_, c_ = np.sin(a), np.cos(a); G.append(np.stack([np.sign(s_) * np.abs(s_) ** p_ * rx * r_, y + (0.02 * np.sin(a * 5) + 0.012 * np.sin(a * 11)) * (i == 11), np.sign(c_) * np.abs(c_) ** p_ * rz * r_ + zo], 1))
    G = np.array(G); C = coat(G.reshape(-1, 3)).reshape(G.shape); C[:, 0] *= 1.25; C[:, -1] *= 1.25; C[:, 1] *= 0.75; C[:, -2] *= 0.75; C[-1] *= 1.15; sheet(c, G, C, "skirt0.7", thick=0.013, inner="#3b3a28", back=(0, 6, -1), kind="cloth", crease=75, rough=0.95); CG = G
    A_ = np.linspace(-math.pi, math.pi, 18, endpoint=False); wrap = lambda yy, o: [on_grid(BG, BT, None, a, yy, o)[0] for a in A_]     # belt over it all
    bo = [(0.035, 0.0), (0.032, 0.012), (0, 0.014), (-0.032, 0.012), (-0.035, 0.0)]; R = [[np.array([math.copysign(abs(math.sin(a)) ** p_, math.sin(a)) * (0.318 + o), hy + 0.05 + dy, (1 if math.cos(a) > 0 else -1) * abs(math.cos(a)) ** p_ * (0.25 + o) + 0.012]) for a in A_] for dy, o in bo]; sheet(c, R, np.repeat(np.array([0.5, 0.85, 1.1, 0.85, 0.5])[:, None] * hexc("#5a3820"), 18, 0), "torso", closed=True, wear=0, kind="leather", rough=0.5, crease=45); buckle(c, [0, hy + 0.05, 0.278], (0, 0, 1), 0.085, 0.08, "torso", t=0.007)
    # a cape over the shoulders with a stitched edge, a high collar
    T = np.linspace(0.42, TAU - 0.42, 19); ys = [ny + 0.02, ny - 0.03, ny - 0.075, ny - 0.14, ny - 0.21, ny - 0.272, ny - 0.279, ny - 0.3, ny - 0.305]
    G = shell(None, [(ny + 0.03, 0.125, 0.12, -0.01), (ny - 0.03, 0.25, 0.175, -0.01), (ny - 0.06, 0.375, 0.215, -0.006), (ny - 0.12, 0.45, 0.242, 0), (ny - 0.2, 0.478, 0.258, 0), (ny - 0.305, 0.485, 0.275, 0)], T, ys, power=2.1, disp_=lambda t, y, u: 0.03 * u * np.sin(7 * t + 0.6) + 0.004 * np.sin(t * 15 + y * 40))
    cp = cloth_tone("#4c5a3c", low=0, var=0.12); C = cp(G.reshape(-1, 3)).reshape(G.shape); C[-3:] = hexc("#7a5a38"); C[-3] *= 0.7; C[-4] *= 0.75; C[:, 0] *= 1.3; C[:, -1] *= 1.3; sheet(c, G, C, "torso", thick=0.012, inner="#2c3322", back=(0, 4, -1), kind="cloth", crease=78, rough=0.95); KG, KT = G, T
    fold_collar(c, ((0.142, -0.01, 0), (0.15, 0.055, 0), (0.158, 0.078, 0), (0.176, 0.076, 0.1), (0.2, 0.04, 0.6), (0.208, 0.0, 1), (0.208, -0.008, 1)), cloth_tone("#7a5a38", low=0), gap=0.5, drop=0.035, n=12, thick=0.011, edge=1.2)
    for s in (1, -1):
        cm = coat; arms(c, s, (0.112, 0.102, 0.082), cm, to=0.8, seg=10, amp=1.9); cf = cuffs(c, s, 0.082, cloth_tone("#7a5a38", low=0), l=0.1, to=0.9, flare=1.22, thick=0.01, seg=11); cuff_buttons(c, s, cf, n=2, step=0.035, r=0.013)
        hands(c, s, "#8a5a34", 1.5, trim="#5e3a20"); legs_(c, s, (0.13, 0.1, 0.082), cloth_tone("#54463a"), to=0.5); boots(c, s, "#4a3022", 1.42, top=0.42, laces=None, straps=(0.17, 0.25), cuff="#6a4830", welt="#7a5a38", sole="#1c1512")
        q = J[12 if s > 0 else 15]
    # rope: three loops from the right shoulder to the left hip
    def body_at(a, y, o): 
        yy = np.array([sy + 0.02, sy - 0.1, cy, my, hy, hy - 0.2])[::-1]; rx = np.interp(y, yy, np.array([0.42, 0.475, 0.41, 0.335, 0.33, 0.375])[::-1]); rz = np.interp(y, yy, np.array([0.215, 0.268, 0.29, 0.268, 0.27, 0.31])[::-1]); return V([math.sin(a) * (rx + o), y, math.cos(a) * (rz + o)])
    RP = hexc("#dcb87c")
    for j in range(3):
        o = 0.022 + 0.012 * (j == 1); d = (j - 1) * 0.052; pts = [V([-0.2 + d * 0.9, ny + 0.0 + 0.016 * (j == 1) - 0.35 * max(0, -(-0.2 + d) - 0.2), 0.0]), body_at(-0.55 + d * 2, sy - 0.03, o + 0.01), body_at(-0.12 + d * 2.1, cy - 0.01, o), body_at(0.5 + d * 1.9, my - 0.02, o), body_at(1.15 + d * 1.0, hy + 0.0 - d, o + 0.01), body_at(1.9 - d * 0.6, hy + 0.0 - d, o), body_at(2.6 - d * 1.6, my, o), body_at(3.3 - d * 2, cy + 0.02, o), body_at(3.85 - d * 2, sy - 0.02, o)]
        pipe(c, pts + [pts[0]], [0.0215] * 2, lambda v: np.clip(RP * (0.72 + 0.42 * (np.sin(np.arange(len(v)) * 1.05) > 0))[:, None], 0, 1), "torso_noarm", seg=5, n=18, kind="knit", rough=0.95, caps=(False, False), crease=80)
    q = body_at(0.52, my + 0.0, 0.05); pipe(c, [q + V([-0.075, 0.055, -0.03]), q + V([-0.02, 0.028, 0.016]), q + V([0.05, -0.03, 0.01]), q + V([0.07, -0.07, -0.02])][::-1], [0.024] * 2, RP * 0.9, "torso_noarm", seg=6, n=7, kind="knit"); pipe(c, [q + V([0.03, 0.05, 0.012]), q + V([0.0, 0.0, 0.03]), q + V([-0.02, -0.075, 0.02]), q + V([-0.012, -0.17, 0.016])], [0.017, 0.017, 0.017, 0.022], RP, "torso_noarm", seg=5, n=8, kind="knit")
    # the spade: grip by the left hip, blade over the right shoulder
    a0, a1 = V([0.24, hy - 0.2, -0.36]), V([-0.23, ny + 0.02, -0.325]); d = (a1 - a0) / np.linalg.norm(a1 - a0); sd = np.cross(d, V([0, 0, -1.0])); sd /= np.linalg.norm(sd); bk = np.cross(d, sd); bk = bk if bk[2] < 0 else -bk
    pipe(c, [a0, a0 * 0.5 + a1 * 0.5, a1], [0.0175, 0.019, 0.0175], lambda v: hexc("#b07c48") * (0.8 + 0.35 * vnoise(v * V([1, 0.2, 1]), 60, 2))[:, None], "torso_noarm", seg=7, n=4, kind="plain", rough=0.7)
    pipe(c, [a0 - d * 0.02 - sd * 0.075, a0 - d * 0.024, a0 - d * 0.02 + sd * 0.075], [0.019, 0.021, 0.019], "#8a5a30", "torso_noarm", seg=7, n=5, kind="plain", rough=0.6); pipe(c, [a1 - d * 0.1, a1 - d * 0.095, a1 + d * 0.03, a1 + d * 0.09], [0.021, 0.026, 0.026, 0.014], IRON, "torso_noarm", seg=8, kind="metal", metal=0.8, rough=0.4)
    R = []; X = np.linspace(-1, 1, 7)
    for u, w in ((0.0, 0.082), (0.012, 0.1), (0.1, 0.106), (0.2, 0.1), (0.255, 0.072), (0.29, 0.028)): R.append([a1 + d * (0.02 + u - (0.008 * x * x if u < 0.02 else 0)) + sd * x * w + bk * (0.018 * x * x - 0.012 * math.exp(-(x / 0.22) ** 2) * (1 - u * 3)) for x in X])
    cc = np.array([hexc("#a8b2b4") * m for m in (1.0, 0.7, 0.8, 0.95, 1.2, 1.45)])[:, None] * np.ones((6, 7, 1)); vn = vnoise(np.array(R).reshape(-1, 3), 24, 5).reshape(6, 7, 1); cc = cc * (0.8 + 0.4 * vn); cc[2:4] = cc[2:4] * (1 - 0.5 * ss(0.5, 0.7, vn[2:4])) + hexc("#5a432c") * 0.5 * ss(0.5, 0.7, vn[2:4])
    sheet(c, R, np.clip(cc, 0, 1), "torso_noarm", thick=0.007, inner=0.8, ref=a1 - bk, wear=0, kind="metal", metal=0.7, rough=0.35, crease=40)
    for t in (0.42, 0.72): q = a0 + (a1 - a0) * t; ribbon(c, [q + V([0.05, -0.02, 0.07]), q + V([0.028, 0.0, -0.022]), q + V([-0.028, 0.0, -0.022]), q + V([-0.06, 0.02, 0.07])], 0.016, 0.006, "#5a3820", "torso_noarm", n=6, ref=q + V([0, 0, 0.05]))
    # a lantern that swings at the right hip
    L = V([-0.27, hy - 0.215, 0.335]); bd = (0, 14)
    c.lathe([(0.001, -0.004), (0.054, 0), (0.058, 0.012), (0.05, 0.022)], IRON, bd, L, seg=8, kind="metal", metal=0.7, rough=0.4, crease=40); c.lathe([(0.036, 0.02), (0.047, 0.045), (0.047, 0.1), (0.036, 0.125)], "#ffc65c", bd, L, seg=8, emis=0.95, kind="glass", rough=0.1, crease=60); c.lathe([(0.05, 0.12), (0.06, 0.128), (0.058, 0.138), (0.03, 0.17), (0.022, 0.186), (0.001, 0.19)], IRON, bd, L, seg=8, kind="metal", metal=0.7, rough=0.4, crease=40)
    for i in range(4): a = i * 1.571 + 0.785; pipe(c, [L + V([math.sin(a) * 0.053, 0.012, math.cos(a) * 0.053]), L + V([math.sin(a) * 0.055, 0.13, math.cos(a) * 0.055])], [0.005, 0.005], IRON, bd, seg=4, kind="metal", metal=0.7)
    pipe(c, [L + V([math.sin(a) * 0.036, 0.186 + math.cos(a) * 0.034, 0]) for a in np.linspace(0, TAU, 9)], [0.0055] * 2, BRONZE, bd, seg=4, n=9, kind="metal", metal=0.8, rough=0.3, caps=(False, False)); ribbon(c, [L + V([0.0, 0.205, 0.0]), L + V([0.015, 0.25, -0.03]), L + V([0.02, 0.275, -0.08])], 0.014, 0.006, "#5a3820", bd, ref=[[-0.3, 0.5, 0.8]] * 3)
    jingle(c, [0.33, hy - 0.06, 0.13], 0.05, (0, 11), (0, 0, 8))
    return c


@person
def tilda():
    J = skel(1.4, sh=0.172, hip=0.112, leg=0.47, up=0.25, fo=0.225, neck=0.07)
    c = Figure("tilda", J); k = 1.2; PLUM, TEAL, CREAM, SIL = "#7c3a68", "#2c6f72", "#f0e4c8", "#d5d6dc"; ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]
    f = face(c, "#ebcab1", k, iris="#3f6a58", lips="#bd8578", hair="#c8c8cc", brows="#d8d6d6", w=1.06, jaw=0.9, chin=0.86, cheek=1.25, nose=0.94, nlen=0.86, smile=1.0, age=1.15, full=0.7, mw=0.0238, lids=(0.0116, 0.0074), tilt=-0.03, bshape=(0.004, 0.006, 0.001), bthick=1.1, blush=1.2, fine=0.335, hairline=0.07, lift=1.0, eye=0.0222, proj=0.75, wing=1.05, tip=1.1, tipup=0.0015, ew=1.05, uneven=0.0024, sunk=0.3)
    h, P = f.c, f.P
    # silver hair drawn up from a side part, a big coil on top
    top = P(0, 0.118, -0.045)
    for i in range(17):
        a = (i + 0.5) / 17 * TAU; fr = math.cos(a); y0 = 0.066 if fr > 0.2 else 0.02 - 0.075 * max(0, -fr); sw = 0.012 * math.sin(i * 1.7)
        lock(c, [P(math.sin(a) * 0.069, y0 - 0.002, math.cos(a) * 0.082 - 0.01), P(math.sin(a + 0.12) * 0.092, y0 + 0.018, math.cos(a + 0.12) * 0.106 - 0.012), P(math.sin(a + 0.25) * 0.076, 0.085 + sw * 0.4, math.cos(a + 0.25) * 0.078 - 0.022), top + V([math.sin(a + 0.4) * 0.03, 0.0, math.cos(a + 0.4) * 0.03])], 0.027, 0.0145, SIL, "head", n=5, out=P(0, 0.02, -0.015), k=0.82 + 0.13 * (i % 3), root=0.15, tip=0.6)
    for j, (r, y, n, w) in enumerate(((0.05, 0.012, 7, 0.023), (0.034, 0.045, 5, 0.022))):
        for i in range(n): a = i / n * TAU + j; q = lambda b, g: top + V([math.sin(b) * r * k * g, y + 0.012 * math.sin((b - a) * 2.2), math.cos(b) * r * k * g]); lock(c, [q(a, 0.7), q(a + 0.45, 1.08), q(a + 0.95, 1.1), q(a + 1.4, 0.72)], w, 0.018, SIL, "head", n=5, out=top + V([0, y - 0.012, 0]), k=0.86 + 0.15 * (i % 3), root=0.5, tip=0.4)
    lock(c, [top + V([0.012, 0.058, 0.01]), top + V([0.0, 0.074, 0.0]), top + V([-0.02, 0.066, -0.01])], 0.022, 0.02, SIL, "head", n=4, out=top, root=0.5, tip=0.4)
    for s in (1, -1):   # wisps
        lock(c, [P(s * 0.076, 0.05, 0.05), P(s * 0.092, 0.014, 0.052), P(s * 0.086, -0.028, 0.05), P(s * 0.094, -0.052, 0.045)], 0.008, 0.006, SIL, "head", n=6, out=h, k=1.05, tip=0.05)
    # clock hands through the coil: a long one and a short one with a heart
    for a0, a1, big in ((V([-0.135, 0.005, -0.012]), V([0.155, 0.11, 0.024]), 1), (V([0.115, 0.0, 0.02]), V([-0.105, 0.125, 0.0]), 0)):
        a, b = top + a0, top + a1; d = (b - a) / np.linalg.norm(b - a); x = np.cross(d, V([0, 0.2, 1.0])); x /= np.linalg.norm(x); pt = lambda u, w: a + (b - a) * u + x * w; pf = [(0, 0.004), (0.55, 0.0055), (0.68, 0.007), (0.78, 0.022 if big else 0.03), (0.86, 0.008), (1.0, 0.0015)] if big else [(0, 0.005), (0.5, 0.0065), (0.66, 0.009), (0.74, 0.034), (0.84, 0.028), (0.9, 0.008), (1.0, 0.0015)]
        n = np.cross(x, d); n = n if n[2] > 0 else -n; sheet(c, [[pt(u, -w), pt(u, -w * 0.4) + n * 0.003, pt(u, 0) + n * 0.005, pt(u, w * 0.4) + n * 0.003, pt(u, w)] for u, w in pf], "#e8b24e", "head", thick=0.005, inner=0.8, ref=(a + b) / 2 - n, wear=0, kind="metal", metal=0.7, rough=0.28, crease=40); jingle(c, a - d * 0.004, 0.012, "head", col="#e8b24e", seg=6)
    # spectacles: two round lenses, and three more on little arms
    def lens(p, n, r, col, t=0.005, em=0.05):
        M = frame_to(n); p = V(p, float); A = np.linspace(0, TAU, 11, endpoint=False); ring = lambda q, z: [p + M @ V([math.sin(a) * q, math.cos(a) * q, z]) for a in A]
        sheet(c, [ring(r, -t), ring(r * 1.16, -t * 0.5), ring(r * 1.16, t * 0.6), ring(r, t), ring(r * 0.94, t * 0.3), ring(r * 0.94, -t * 0.5)], "#d89a3e", "head", closed=True, ref=p - M[:, 2] * 0.05, wear=0, kind="metal", metal=0.7, rough=0.28, crease=45)
        return M
    for s in (1, -1):
        g = P(s * 0.0345, 0.003, 0.107); lens(g, (s * 0.16, -0.04, 1), 0.0262 * k, None); pipe(c, [P(s * 0.063, 0.007, 0.101), P(s * 0.087, 0.01, 0.06), P(s * 0.092, 0.006, 0.0)], [0.0028] * 2, "#d89a3e", "head", seg=4, n=5, kind="metal", metal=0.7, rough=0.3)
    pipe(c, [P(-0.009, 0.007, 0.112), P(0, 0.0115, 0.115), P(0.009, 0.007, 0.112)], [0.0032] * 2, "#d89a3e", "head", seg=4, n=4, kind="metal", metal=0.7, rough=0.3)
    for p, n, r, col, ho in (((0.064, 0.052, 0.107), (0.35, 0.5, 1), 0.0205, "#5ed8c8", (0.066, 0.012, 0.102)), ((0.098, 0.03, 0.08), (0.8, 0.2, 0.8), 0.0165, "#ffb03c", (0.07, 0.009, 0.098)), ((-0.062, 0.05, 0.105), (-0.3, 0.6, 1), 0.0175, "#e86a8a", (-0.065, 0.012, 0.101))):
        p = P(*p); M = lens(p, n, r * k, None); A = np.linspace(0, TAU, 12, endpoint=False); cc = [[np.clip(hexc(col) * (0.7 + 0.45 * max(0, math.cos(a - 0.7)) + 0.12 * i), 0, 1) for a in A] for i in range(3)]
        sheet(c, [[p + M @ V([math.sin(a) * q, math.cos(a) * q, z]) for a in A] for q, z in ((r * k * 0.97, 0.001), (r * k * 0.6, 0.006), (r * k * 0.2, 0.008))], np.array(cc), "head", closed=True, caps=(False, True), ref=p - M[:, 2] * 0.1, wear=0, kind="glass", rough=0.06, emis=0.2, crease=180); pipe(c, [P(*ho), p - M[:, 1] * r * k * 1.1], [0.003] * 2, "#b87a2c", "head", seg=4, kind="metal", metal=0.7)
    # blouse with a high frilled neck
    w, d = 0.15, 0.114
    prof = [(ny + 0.015, 0.062, 0.06, 0), (sy + 0.03, w * 0.7, d * 0.76, -0.006), (sy - 0.02, w * 0.98, d * 0.98, 0.002), (cy, w * 1.0, d * 1.12, 0.008), (my, 0.15, d * 1.14, 0.01), (hy + 0.03, 0.156, d * 1.18, 0.006), (hy - 0.04, 0.17, 0.142, 0), (hy - 0.08, 0.15, 0.12, 0)]
    T = np.linspace(-math.pi, math.pi, 16, endpoint=False); G = shell(None, prof, T, 8); BG, BT = np.concatenate([G, G[:, :1]], 1), np.append(T, math.pi); sheet(c, G * V([0.985, 1, 0.985]), cloth_tone(CREAM, low=0), "torso", closed=True, caps=(True, True), kind="cloth", crease=80)
    A = np.linspace(0, TAU, 28, endpoint=False); zg = np.where(np.arange(28) % 2, 1.0, -1.0); R = [[J[3] + V([math.sin(a) * r, y + 0.014 * z_ * g_, math.cos(a) * r * 0.96 + 0.008]) for a, g_ in zip(A, zg)] for r, y, z_ in ((0.058, -0.02, 0), (0.06, 0.018, 0.1), (0.082, 0.026, 0.8), (0.104, 0.024, 1.1))]; sheet(c, R, CREAM, (2, 3), closed=True, thick=0.004, inner=0.8, back=(1, -1), kind="cloth", crease=80, wear=0.8)
    cog(c, J[3] + V([0, -0.012, 0.083]), (0, 0.35, 1), 0.026, 0.008, 2, 9, "#e8b24e"); star(c, J[3] + V([0, -0.0095, 0.093]), (0, 0.35, 1), 0.012, "#5ed8c8", 2, k=0.8, h=0.4, pts=4, kind="glass", rough=0.1, emis=0.2)
    # pleated skirt, a petticoat below it
    hem = 0.235; T = np.linspace(-math.pi, math.pi, 32, endpoint=False); pl = np.where(np.arange(32) % 2, 1.0, -1.0)
    G = shell(None, [(hy + 0.07, 0.15, 0.132, 0.006), (hy + 0.01, 0.182, 0.155, 0), (hy - 0.12, 0.236, 0.2, -0.008), (hem, 0.3, 0.262, -0.014)], T, [hy + 0.07, hy + 0.03, hy - 0.04, hy - 0.2, hem + 0.056, hem + 0.05, hem + 0.024, hem + 0.018, hem], power=2.0, disp_=lambda t, y, u: 0.011 * pl[None] * ss(hy + 0.06, hy - 0.1, y) + 0.012 * np.sin(t * 5 + 1) * u)
    C = cloth_tone(TEAL, low=0.0, var=0.09)(G.reshape(-1, 3)).reshape(G.shape); C *= np.where(np.arange(32) % 2, 1.12, 0.74)[None, :, None]; C[5:7] = hexc("#e8b24e") * 0.95; sheet(c, G, np.clip(C, 0, 1), "skirt0.8", closed=True, thick=0.007, inner="#1a3f44", back=(-4, -1), kind="cloth", crease=48, wear=0)
    G2 = shell(None, [(hem + 0.05, 0.268, 0.23, -0.012), (hem - 0.035, 0.29, 0.25, -0.014)], T, 4, power=2.0, disp_=lambda t, y, u: 0.013 * np.sin(t * 18) * u); G2[-1, :, 1] += 0.008 * np.cos(T * 9); sheet(c, G2, CREAM, "skirt0.8", closed=True, thick=0.004, back=(0, -1), kind="cloth", crease=60, wear=0.6)
    # waistcoat of tools
    A = np.concatenate([[-math.pi], np.linspace(-2.75, 2.75, 19), [math.pi]]); ac = np.abs(A); tp = np.interp(ac, [0, 0.1, 0.65, 1.5, math.pi], [cy - 0.01, cy + 0.01, sy + 0.03, sy - 0.03, sy + 0.02]); bt = hy - 0.012 - 0.05 * gauss(ac, 0.3, 0.2) + 0.01 * ss(1, 2, ac)
    R = np.array([[on_grid(BG, BT, None, a, t_ + (b_ - t_) * u, 0.0155 + 0.003 * math.sin(a * 9 + u * 9) * u * (1 - u))[0] for a, t_, b_ in zip(A, tp, bt)] for u in (0, 0.03, 0.2, 0.4, 0.6, 0.8, 0.97, 1)]); C = cloth_tone(PLUM, low=0, var=0.1)(R.reshape(-1, 3)).reshape(R.shape) * (1 + 0.1 * (-1.0) ** np.arange(21))[None, :, None]; C[0] = C[-1] = hexc("#e8b24e") * 0.9; C[1] *= 0.7; C[-2] *= 0.7; C[:, 10] *= 0.6; sheet(c, R, np.clip(C, 0, 1), "torso_noarm", thick=0.007, back=(0, -1), kind="cloth", crease=70, rough=0.7)
    for i in range(4): q, N = on_grid(BG, BT, None, 0.09, cy - 0.035 - i * 0.045, 0.014); button(c, q, N, 0.0105, "torso_noarm", "#e8b24e")
    for s in (1, -1):   # loops of tools over each breast
        patch(c, BG, BT, *sorted((s * 0.34, s * 1.0)), cy - 0.062, cy - 0.022, "#5a2a4c", "torso_noarm", n=(3, 6), lift=0.016, thick=0.005, line=0.75)
        for i, (col, L, r, hd) in enumerate((("#d84a3a", 0.05, 0.0075, 0), ("#aab2b6", 0.062, 0.005, 1), ("#e8b24e", 0.045, 0.0065, 0), ("#3f8f7a", 0.056, 0.007, 2))):
            q, N = on_grid(BG, BT, None, s * (0.42 + i * 0.165), cy - 0.045, 0.02); u = V([N[0] * 0.2, 1, N[2] * 0.2]); pipe(c, [q, q + u * L * 0.7, q + u * L], [r, r * 1.1, r * 0.7], col, "torso_noarm", seg=5, kind="metal" if hd == 1 else "plain", metal=0.7 * (hd == 1), rough=0.35)
            if hd: pipe(c, [q + u * L * 0.95, q + u * (L + 0.026)], [r * 0.55, r * 0.3], "#c6ccd0", "torso_noarm", seg=4, kind="metal", metal=0.8, rough=0.3)
    # pocket watches on chains
    def watch(p, n, r, bd, hands_=(0.6, 2.4)):
        M = frame_to(n); p = V(p, float); A = np.linspace(0, TAU, 12, endpoint=False); G = [[p + M @ V([math.sin(a) * r * q, math.cos(a) * r * q, z * r]) for a in A] for q, z in ((0.6, -0.3), (1.0, -0.12), (1.06, 0.1), (0.94, 0.26), (0.82, 0.24), (0.8, 0.18))]; sheet(c, G, "#e8b24e", bd, closed=True, caps=(True, False), ref=p - M[:, 2] * r * 0.1, wear=0, kind="metal", metal=0.75, rough=0.26, crease=50)
        c.add(np.vstack([p + M[:, 2] * r * 0.2, [p + M @ V([math.sin(a) * r * 0.82, math.cos(a) * r * 0.82, 0.2 * r]) for a in A]]), [(0, 1 + (i + 1) % 12, 1 + i) for i in range(12)], "#fff6e0", bd, rough=0.3, emis=0.25, crease=180)
        for a, L in zip(hands_, (0.62, 0.42)): e = p + M @ V([math.sin(a) * r * L, math.cos(a) * r * L, 0.24 * r]); o = p + M @ V([0, 0, 0.24 * r]); x = M @ V([math.cos(a), -math.sin(a), 0]) * r * 0.07; c.add([o - x, o + x, e], [(0, 1, 2), (0, 2, 1)], "#2a2030", bd, crease=20)
        pipe(c, [p + M[:, 1] * r * 1.0, p + M[:, 1] * r * 1.35], [r * 0.16, r * 0.2], "#e8b24e", bd, seg=5, kind="metal", metal=0.7, rough=0.3)
    for s, a, y, r in ((1, 0.62, hy - 0.05, 0.036), (-1, 0.95, hy - 0.085, 0.029), (-1, 0.42, hy - 0.03, 0.024)):
        N = V([math.sin(s * a), -0.05, math.cos(a)]); q = V([math.sin(s * a) * 0.226, y, math.cos(a) * 0.193]); watch(q, N, r, "skirt0.6", (0.6 + s, 2.4 * a))
        e, _ = on_grid(BG, BT, None, 0.1 * s, my + 0.03 - 0.03 * (r < 0.03), 0.02); m = (q + e) / 2 + V([0, -0.035, 0.028]); pipe(c, [e, m, q + V([0, r * 1.4, 0])], [0.0035] * 2, lambda v: np.clip(hexc("#e8b24e") * (0.7 + 0.45 * (np.arange(len(v)) // 4 % 2))[:, None], 0, 1), "torso_noarm", seg=4, n=9, kind="metal", metal=0.8, rough=0.3)
    # the key in the back: a stem, a collar and a double loop
    o = V([0, cy + 0.005, -0.132]); pipe(c, [o, o + V([0, 0, -0.012]), o + V([0, 0, -0.014]), o + V([0, 0, -0.085])], [0.034, 0.034, 0.0125, 0.0125], "#e8b24e", "torso_noarm", seg=10, kind="metal", metal=0.75, rough=0.28, crease=40)
    for s in (1, -1): e = o + V([0, 0, -0.095]); lp = [e + V([s * (0.056 - 0.05 * math.cos(a)), 0.044 * math.sin(a) * (1 + 0.25 * math.cos(a) * -1), 0]) @ rotm(0, 0, 0).T for a in np.linspace(0, TAU, 12)]; lp = [e + rotm(0, 0, 90) @ ((q - e) * 1.55) for q in lp]; pipe(c, lp, [(0.0165, 0.015)] * 2, "#e8b24e", "torso_noarm", seg=5, n=12, kind="metal", metal=0.75, rough=0.28, caps=(False, False), crease=60)
    belts(c, BG * V([1.07, 1, 1.07]), BT, hy + 0.03, "#5e381e", h=0.014, bw=0.04)
    for s in (1, -1):
        arms(c, s, (0.068, 0.062, 0.046), cloth_tone(CREAM, low=0), to=0.66, amp=2.2, gather=0.01); m, dd, o = wrist(J, s, 0.7); a_ = J[o - 1]; ad = J[o] - a_
        pipe(c, [a_ + ad * 0.62, a_ + ad * 0.66, a_ + ad * 0.7], [0.068, 0.0765, 0.067], PLUM, o - 1, seg=9, caps=(False, False), kind="cloth", crease=50); pipe(c, [J[o] + dd * t for t in (0.1, 0.106, 0.17, 0.2)], [0.046, 0.055, 0.051, 0.042], PLUM, o, seg=9, caps=(False, False), kind="cloth", crease=50); button(c, J[o] + dd * 0.135 + V([s, 0, 0.4]) * 0.043, (s, 0, 0.4), 0.009, o, "#e8b24e")
        hands(c, s, "#e6c4aa", 1.02, glove=False, nails="#e8b8a8"); lg = 11 if s > 0 else 14
        st = lambda v: np.where((np.floor(v[:, 1] / 0.034) % 2 < 1)[:, None], hexc(PLUM), hexc(CREAM)); legs_(c, s, (0.075, 0.06, 0.05), "#4a2a48", seg=8, rows=5, to=0.7); boots(c, s, "#5a2f3c", 0.94, top=0.2, laces=None, straps=(0.12, 0.165), cuff="#e8b24e", cap="#7c4654")
    if s: watch(J[7] + (J[7] - J[6]) * -0.12 + V([0.042, 0, 0.012]), (1, 0.2, 0.35), 0.022, 6, (1.0, 3.0))
    return c


@person
def hollis():
    J = skel(1.98, sh=0.188, hip=0.092, leg=0.54, neck=0.08)
    c = Figure("hollis", J); k = 1.2; SEA, YEL, REF = "#1a4562", "#f0b62e", "#e9f3f0"; oil = cloth_tone(SEA, low=0.0, var=0.12, f=5); ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]
    f = face(c, "#bb8c6a", k, iris="#8fb8c0", lips="#a57262", hair="#2b2a2c", brows="#3a3638", w=0.94, jaw=1.02, chin=1.12, cheek=0.94, nose=1.06, nlen=1.2, hump=1.0, brow=1.2, narrow=1.0, smile=0.25, full=0.6, age=0.7, bags=0.5, lids=(0.008, 0.006), tilt=-0.09, bshape=(0.001, 0.0, -0.004), bthick=1.6, blush=0.8, fine=0.4, lift=1.0, gaze=(0.05, 0.02), proj=1.15, wing=1.0, bridge=1.2, bend=0.002, drop=0.006, uneven=0.0028, square=0.5, smirk=0.5)
    h, P = f.c, f.P; BK, WH = "#2f2d31", "#e4e0da"; mid = h + V([0, 0, -0.02])
    for i in range(9):   # hair below the cap
        a = math.radians(80 + 200 * i / 8); q = lambda y, r: P(math.sin(a) * 0.09 * r, y, math.cos(a) * 0.104 * r - 0.012); lock(c, [q(0.04, 0.98), q(-0.01, 1.08), q(-0.055, 1.05), q(-0.082 - 0.012 * (i % 2), 1.12)], 0.034, 0.012, BK, "head", n=5, out=mid, k=1.0 + 0.25 * (i % 2), root=0.9, tip=0.15)
    # a pointed beard, black at the cheeks with white running down the middle
    for ly, n, ln, wd in ((0, 8, 0.07, 0.032), (1, 11, 0.085, 0.019), (2, 6, 0.09, 0.016)):
        for i in range(n):
            u = (i / (n - 1)) * 2 - 1; a = u * (1.36 - 0.36 * ly); q = abs(u); y0 = [-0.018 - 0.056 * (1 - q ** 2.2), -0.034 - 0.047 * (1 - q ** 2), -0.056 - 0.026 * (1 - q ** 2)][ly]
            d = V([math.sin(a), 0, math.cos(a)]); p0 = (f.on(d[0], (y0 + 0.012) / 0.09, d[2], -0.002) - h) / k; L = ln * (0.5 + 1.0 * (1 - q) ** 1.3); ou = V([d[0] * 0.55, 0, 0.8 * d[2] + 0.12]); g = 0.006 + 0.007 * ly; w_ = 0.003 * math.sin(i * 1.9 + ly); W_ = (ly == 1 and q < 0.25) or (ly == 2 and q < 0.4)
            lock(c, [P(*x) for x in (p0, p0 + ou * (g + 0.007) + V([w_, -L * 0.35, 0]), p0 + ou * (g + 0.006) + V([-p0[0] * 0.3 + w_, -L * 0.8, 0.002]), p0 + ou * g * 0.5 + V([-p0[0] * 0.75, -L * 1.25, 0.004]))], wd * k, 0.0115 * k, WH if W_ else BK, (3, 4), n=5, out=h + V([0, -0.06, 0.0]), k=(0.95 if W_ else [0.8, 1.15, 1.5][ly]) + 0.08 * (i % 2), root=0.75, tip=0.06)
    for s in (1, -1): lock(c, [P(s * 0.001, -0.0425, 0.105), P(s * 0.02, -0.0435, 0.107), P(s * 0.038, -0.056, 0.098), P(s * 0.047, -0.078, 0.09)], 0.0125, 0.0105, BK, "head", n=6, out=h, k=1.5, root=0.7, tip=0.08); lock(c, [P(s * 0.002, -0.04, 0.109), P(s * 0.018, -0.041, 0.111), P(s * 0.033, -0.052, 0.103)], 0.006, 0.0055, WH, "head", n=4, out=h, root=0.7, tip=0.08)
    # a yellow knit cap with a deep turn-up, slouched back
    T = np.linspace(0, TAU, 20, endpoint=False); rb = 1 + 0.025 * np.cos(T * 10); G = []; C = []
    for y, r, m, z in ((0.03, 1.0, 0.5, 0), (0.028, 1.1, 0.9, 0), (0.05, 1.135, 1.05, 0), (0.074, 1.12, 1.1, 0), (0.08, 1.05, 0.55, 0), (0.088, 1.035, 0.9, -0.002), (0.118, 0.98, 1.0, -0.01), (0.146, 0.78, 1.05, -0.024), (0.158, 0.46, 1.1, -0.036), (0.16, 0.12, 1.0, -0.042)):
        G.append([P(math.sin(t) * 0.093 * r * b, y + 0.013 * math.cos(t) * (y < 0.1) + 0.006, math.cos(t) * 0.109 * r * b - 0.01 + z) for t, b in zip(T, rb)]); C.append(np.outer(m * (0.86 + 0.2 * (np.arange(20) % 2)), hexc(YEL)))
    sheet(c, G, np.clip(C, 0, 1), "head", closed=True, caps=(False, True), wear=0, kind="knit", rough=0.95, crease=80)
    c.box(P(0.03, 0.074, 0.122), [0.036, 0.03, 0.005], SEA, "head", (-10, 14, 0), 0, kind="leather"); star(c, P(0.03, 0.074, 0.125), (0.24, 0.17, 1), 0.012, REF, "head", k=0.4, pts=4, kind="plain")
    # thick sweater under the oilskin
    knit_scarf(c, 0.082, "#e8dcc0", 0.026, wraps=2, y=0.012, seg=12)
    prof = [(ny + 0.015, 0.078, 0.074, 0), (sy + 0.03, 0.135, 0.1, -0.006), (sy - 0.02, 0.18, 0.125, 0), (cy, 0.178, 0.138, 0.008), (my, 0.168, 0.13, 0.006), (hy + 0.03, 0.166, 0.13, 0.004), (hy - 0.05, 0.172, 0.138, 0), (hy - 0.09, 0.14, 0.11, 0)]
    T = np.linspace(-math.pi, math.pi, 16, endpoint=False); G = shell(None, prof, T, [ny, sy - 0.03, cy, my, hy + 0.05, hy + 0.045, hy - 0.04, hy - 0.09]); BG, BT = np.concatenate([G, G[:, :1]], 1), np.append(T, math.pi); C = cloth_tone("#e8dcc0", low=0)(G.reshape(-1, 3)).reshape(G.shape); C[5:] = hexc("#3d4a52"); sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="knit", crease=80)
    # long oilskin: open below the belt, two bright bands round the skirts
    T = ring_t(20, (-0.05,)); hem = 0.4; ys = [ny + 0.01, sy + 0.03, sy - 0.02, sy - 0.1, cy - 0.03, my, hy + 0.075, hy + 0.03, hy - 0.06, hy - 0.2, hem + 0.205, hem + 0.2, hem + 0.155, hem + 0.15, hem + 0.02, hem]
    fo = lambda t, y, u: 0.02 * np.sin(t * 6 + 0.5 + 0.5 * np.sin(t * 2)) * ss(hy + 0.02, hem, y) + 0.005 * np.sin(np.abs(t) * 7 - (y - cy) * 44) * gauss(np.abs(t), 1.3, 0.6) * gauss(y, sy - 0.14, 0.11) + 0.005 * np.sin(t * 11) * gauss(y, hy + 0.08, 0.06) - 0.05 * gauss(t, -0.05, 0.13) * ss(hy - 0.02, hem, y)
    G = shell(None, [(ny + 0.015, 0.09, 0.088, 0), (sy + 0.035, 0.148, 0.11, -0.008), (sy - 0.005, 0.198, 0.144, -0.004), (cy, 0.204, 0.158, 0.006), (my, 0.19, 0.15, 0.006), (hy + 0.05, 0.186, 0.148, 0.002), (hy - 0.05, 0.208, 0.164, 0), (hem, 0.3, 0.242, -0.012)], T, ys, disp_=fo); CG, CT = np.concatenate([G, G[:, :1]], 1), np.append(T, T[0] + TAU)
    C = gpaint(G, T, oil, (-0.05,)); C[11:13] = hexc(REF); C[-1] *= 1.3; C[-2] *= 0.8; ro = np.full(G.shape[:2], 0.42); sheet(c, G, C, "skirt0.75", closed=True, thick=0.009, inner="#7a5a2a", back=(-8, -1), kind="leather", rough=0.36, crease=76, wear=1.1)
    for i in range(6): q, N = on_grid(CG, CT, None, 0.05, cy + 0.03 - i * 0.072, 0.003); pipe(c, [q + V([-0.032, 0, 0]), q + V([0, 0, 0.006]), q + V([0.028, 0, 0])], [0.0045] * 2, "#d8c49a", "torso_noarm" if i < 4 else "skirt0.75", seg=4, kind="cloth"); c.blob(ell(q + V([0.026, 0, 0.007]), (0.007, 0.018, 0.007)), 26, "#c98f4a", "torso_noarm" if i < 4 else "skirt0.75", vox=0.0065, kind="plain", rough=0.4, crease=110)
    belts(c, G, T, hy + 0.055, "#4a2f1e", h=0.022, seg=20)
    # shoulder cape with a bright hem
    T = np.linspace(0.12, TAU - 0.12, 25); y1 = ny - 0.4; ys = [ny + 0.02, ny - 0.03, ny - 0.07, ny - 0.13, ny - 0.22, y1 + 0.075, y1 + 0.071, y1 + 0.028, y1 + 0.024, y1]
    G = shell(None, [(ny + 0.03, 0.105, 0.102, -0.006), (ny - 0.04, 0.2, 0.146, -0.008), (ny - 0.075, 0.298, 0.18, -0.006), (ny - 0.15, 0.338, 0.204, 0), (ny - 0.25, 0.35, 0.222, 0), (y1, 0.36, 0.25, -0.004)], T, ys, power=2.0, disp_=lambda t, y, u: 0.026 * u * np.sin(6 * t + 1.1) + 0.004 * np.sin(t * 13 + y * 30) - 0.05 * u * np.exp(-(np.minimum(t, TAU - t) / 0.2) ** 2)); KG, KT = G, T
    C = cloth_tone("#256a8e", low=0, var=0.13, f=5)(G.reshape(-1, 3)).reshape(G.shape); C[6:8] = hexc(REF); C[-1] *= 1.3; C[-2] *= 0.7; C[:, 0] *= 1.35; C[:, -1] *= 1.35; sheet(c, G, C, "torso", thick=0.009, inner="#7a5a2a", back=(0, 4, -1), kind="leather", crease=78, rough=0.34, wear=1.1)
    fold_collar(c, ((0.112, 0.0, 0), (0.118, 0.055, 0), (0.127, 0.08, 0), (0.143, 0.078, 0.1), (0.16, 0.045, 0.6), (0.166, 0.012, 1), (0.166, 0.005, 1)), cloth_tone("#7a5a2a", low=0), gap=0.44, drop=0.03, n=13, edge=1.3, thick=0.009)
    # harness and the lamp frame on the left shoulder
    lp = V([0.222, ny + 0.155, -0.03]); BZ = "#d79a40"
    kg = lambda t, y, o=0.007: on_grid(KG, KT, None, t % TAU, y, o); sd = ny - 0.055
    S = [kg(0.75, y1 + 0.09), kg(0.72, ny - 0.2), kg(0.78, ny - 0.1), (V([0.165, ny - 0.02, 0.06]), V([0.2, 1, 0.5])), (V([0.168, ny - 0.008, -0.03]), V([0.2, 1, 0])), (V([0.15, ny - 0.03, -0.115]), V([0.1, 0.8, -0.8])), kg(2.5, ny - 0.13), kg(2.6, y1 + 0.09)]; ribbon(c, [q for q, _ in S], 0.022, 0.008, "#4a2f1e", "torso_noarm", n=12, ref=[n_ for _, n_ in S])
    S = [kg(0.72, ny - 0.245, 0.012), kg(0.3, ny - 0.225, 0.012), (V([0.0, ny - 0.215, 0.205]), V([0, 0, 1])), kg(-0.35, ny - 0.215, 0.012), kg(-0.9, ny - 0.2), kg(-1.57, ny - 0.19), kg(-2.2, ny - 0.2), kg(-2.8, ny - 0.215), kg(2.95, ny - 0.225), kg(2.55, ny - 0.235, 0.012)]; ribbon(c, [q for q, _ in S], 0.02, 0.007, "#4a2f1e", "torso", n=17, ref=[n_ for _, n_ in S]); buckle(c, [0.0, ny - 0.215, 0.216], (0, 0, 1), 0.05, 0.05, "torso_noarm")
    for z in (0.075, -0.135): pipe(c, [[0.168, ny - 0.03, z * 1.1], [0.2, ny + 0.02, z * 0.9], [lp[0], lp[1] - 0.085, lp[2] + z * 0.35]], [0.0115] * 2, BZ, "torso_noarm", seg=6, n=6, kind="metal", metal=0.75, rough=0.3)
    pipe(c, [[0.15, ny - 0.26, -0.235], [0.165, ny - 0.1, -0.215], [0.2, ny + 0.01, -0.13], [lp[0], lp[1] - 0.09, lp[2]]], [0.013] * 2, BZ, "torso_noarm", seg=6, n=8, kind="metal", metal=0.75, rough=0.3)
    c.lathe([(0.001, -0.1), (0.05, -0.098), (0.056, -0.088), (0.056, -0.07), (0.044, -0.062)], BZ, "torso_noarm", lp, seg=10, kind="metal", metal=0.75, rough=0.3, crease=40)
    lz = [(0.044, -0.066), (0.06, -0.052), (0.054, -0.046), (0.068, -0.03), (0.061, -0.024), (0.074, -0.006), (0.074, 0.006), (0.061, 0.024), (0.068, 0.03), (0.054, 0.046), (0.06, 0.052), (0.044, 0.066)]     # stepped glass, as in a lighthouse
    c.lathe(lz, lambda v: np.clip(hexc("#ffcb62") * (0.78 + 0.35 * gauss(v[:, 1], lp[1], 0.035))[:, None], 0, 1), "torso_noarm", lp, seg=12, kind="glass", emis=0.92, rough=0.08, crease=25); c.parts[-1]["keep"] = True
    c.lathe([(0.05, 0.06), (0.066, 0.068), (0.064, 0.08), (0.03, 0.104), (0.026, 0.12), (0.012, 0.126), (0.012, 0.14), (0.001, 0.145)], BZ, "torso_noarm", lp, seg=10, kind="metal", metal=0.75, rough=0.3, crease=40)
    for i in range(3): a = i * TAU / 3 + 0.9; e = V([math.sin(a), 0, math.cos(a)]); pipe(c, [lp + e * 0.052 + V([0, -0.075, 0]), lp + e * 0.085, lp + e * 0.06 + V([0, 0.072, 0])], [0.006] * 2, BZ, "torso_noarm", seg=4, n=5, kind="metal", metal=0.75, rough=0.3)
    # coil of line and a brass horn at the belt
    o = V([0.225, hy - 0.05, 0.07])
    for j in range(3): pipe(c, [o + V([0.012 * j, 0.062 * math.cos(a) * (1 + 0.05 * j) - 0.035, 0.05 * math.sin(a)]) for a in np.linspace(0, TAU, 10)], [0.0095] * 2, hexc("#e8703a") * (0.9 + 0.1 * j), (0, 11), seg=4, n=12, kind="knit", caps=(False, False))
    o = V([-0.225, hy - 0.05, 0.075]); pipe(c, [o + V([0.01, 0.06, -0.01]), o + V([0, 0.0, 0]), o + V([-0.012, -0.055, 0.025]), o + V([-0.02, -0.1, 0.06]), o + V([-0.023, -0.118, 0.078])], [0.011, 0.012, 0.017, 0.031, 0.05], "#e0a850", (0, 14), seg=9, kind="metal", metal=0.75, rough=0.27, caps=(True, False), crease=60); jingle(c, o + V([0.02, 0.055, 0.03]), 0.03, (0, 14))
    for s in (1, -1):
        arms(c, s, (0.078, 0.07, 0.056), oil, to=0.84, kind="leather", rough=0.36); cf = cuffs(c, s, 0.057, cloth_tone("#7a5a2a", low=0), l=0.055, to=0.93, flare=1.16, seg=10); m, dd, o = wrist(J, s, 0.5); r_ = 0.066
        pipe(c, [m - dd * 0.028, m - dd * 0.025, m + dd * 0.025, m + dd * 0.028], [r_, r_ + 0.006, r_ + 0.003, r_ - 0.004], REF, o, seg=10, caps=(False, False), kind="plain", rough=0.35, crease=50)
        hands(c, s, "#5b3a28", 1.22, trim="#8a6a3a"); legs_(c, s, (0.095, 0.072, 0.06), cloth_tone("#3d4a52"), to=0.5); boots(c, s, "#d9a326", 1.2, top=0.4, laces=None, cuff="#f6ead0", cap="#c98f1c", sole="#3a3330", welt="#f6ead0")
    return c


@person
def vesper():
    J = skel(1.84, sh=0.172, hip=0.088, leg=0.545, neck=0.088)
    c = Figure("vesper", J); k = 1.16; NIGHT, VIO, GLD, IVO = "#2b3272", "#7a3fb0", "#f0c25a", "#f4eefc"; ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]
    nt = lambda v: hexc(NIGHT) * (0.88 + 0.24 * vnoise(v, 7, 1))[:, None]
    f = face(c, "#a87a62", k, iris="#8a4fd0", lips="#74405a", hair="#1c1638", brows="#241a4a", w=0.9, jaw=0.84, chin=0.8, cheek=1.3, nose=0.88, nlen=1.05, narrow=0.9, smile=0.1, smirk=0.95, full=1.02, lids=(0.0102, 0.0066), tilt=0.16, bshape=(-0.003, 0.006, 0.0085), bthick=0.95, blush=0.5, fine=0.43, lift=1.0, gaze=(-0.1, 0.03), ears=True, lash="#1a1034", proj=0.8, wing=1.02, bridge=1.0, drop=0.006, ew=1.12, uneven=0.0035, sunk=0.6, eye=0.0226, mw=0.0262)
    h, P = f.c, f.P; HR = "#2a2154"
    q = c.parts[0]; x, y = q["v"][:, 0] - h[0], q["v"][:, 1] - h[1]; 
    # one star over the right eye, painted on; a tear of gold under the other
    def paint(cx, cy_, r, col, pts=5, kk=0.42, turn=0.0, hole=0.0, em=0.0, up=0.0018):
        A = [turn + i * math.pi / pts for i in range(pts * 2)]; ro = [(math.sin(a) * r * (kk if i % 2 else 1), math.cos(a) * r * (kk if i % 2 else 1)) for i, a in enumerate(A)]; m = pts * 2; vs = []
        lv = (hole, (1 + hole) / 2, 1.0) if hole else (0.0, 0.5, 1.0)
        for l in lv:
            for x_, y_ in ro: xx, yy = cx + (x_ * l if not hole or l == 1 else math.sin(math.atan2(x_, y_)) * hole * r * (1 if l == hole else 0) + (x_ * 0.5 + math.sin(math.atan2(x_, y_)) * hole * r * 0.5) * (l != hole)), cy_ + (y_ * l if not hole or l == 1 else math.cos(math.atan2(x_, y_)) * hole * r * (1 if l == hole else 0) + (y_ * 0.5 + math.cos(math.atan2(x_, y_)) * hole * r * 0.5) * (l != hole)); vs.append(f.at(xx, yy, up * k))
        F = [t for i in range(2) for j in range(m) for t in ((i * m + j, (i + 1) * m + (j + 1) % m, (i + 1) * m + j), (i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m))]
        c.add(vs, F, col, "head", rough=0.45, emis=em, crease=180, kind="plain"); c.parts[-1]["keep"] = True
        p = c.parts[-1]; nn = np.cross(p["v"][p["f"][5][1]] - p["v"][p["f"][5][0]], p["v"][p["f"][5][2]] - p["v"][p["f"][5][0]])
        if nn[2] < 0: p["f"] = p["f"][:, ::-1]
    paint(-0.0335, 0.004, 0.047, "#3f55d8", hole=0.56, kk=0.62, up=0.0024); paint(0.034, -0.026, 0.009, GLD, pts=4, kk=0.35, em=0.2); paint(0.034, -0.042, 0.0045, GLD, pts=4, kk=0.35, em=0.2)
    # hair: a sharp bob, longer on one side, violet at the tips
    mid = h + V([0, 0, -0.03])
    for i in range(15):
        a = math.radians(62 + 236 * i / 14); s = 1 if math.sin(a) > 0 else -1; L = 0.1 + 0.055 * (s > 0) + 0.012 * (i % 2); q = lambda y, r: P(math.sin(a) * 0.086 * r, y, math.cos(a) * 0.104 * r - 0.01)
        lock(c, [q(0.088, 0.93), q(0.045, 1.13), q(-0.02, 1.24), q(-L * 0.65, 1.2), q(-L, 0.98 + 0.12 * (i % 2))], 0.034, 0.013, HR, "head", n=6, out=mid, k=1.0 + 0.35 * (i % 2), root=0.5, tip=0.22); p = c.parts[-1]; t = ss(-0.05, -0.13, (p["v"][:, 1] - h[1]) / k)[:, None]; p["c"] = p["c"] * (1 - t) + hexc("#a45ae0") * (0.75 + 0.3 * (i % 2)) * t
    for w, pts, kk in ((0.02, ((-0.02, 0.1, 0.07), (0.028, 0.078, 0.099), (0.066, 0.036, 0.084), (0.079, -0.024, 0.066), (0.066, -0.07, 0.07)), 1.5), (0.013, ((-0.01, 0.1, 0.074), (0.02, 0.074, 0.106), (0.052, 0.042, 0.098), (0.064, 0.008, 0.09)), 2.1), (0.014, ((0.01, 0.1, 0.074), (-0.035, 0.08, 0.096), (-0.068, 0.045, 0.078), (-0.079, 0.0, 0.062)), 1.6)): lock(c, [P(*q) for q in pts], w * k, 0.008 * k, HR, "head", n=8, out=mid, k=kk, root=0.4, tip=0.05)
    # the hat: tall, bent to one side near the top, a band of stars
    T = np.linspace(0, TAU, 20, endpoint=False); t0 = P(0.004, 0.088, -0.014); G = []; C = []; tl = rotm(-7, 0, -8).T; HT = "#262a63"
    def spine(y): u = ss(0.13, 0.4, V([y]))[0]; return V([0.1 * u + 0.012 * math.sin(y * 26) * (y > 0.02), y - 0.04 * u * u, -0.045 * u]), -26 * u + 9 * math.sin(y * 22) * (0.03 < y < 0.3)
    for y, r, m, br in ((-0.012, 1.0, 0.5, 0), (-0.004, 1.05, 0.6, 0), (0.0, 1.5, 0.8, 0.5), (0.0, 1.78, 0.95, 1), (0.008, 1.82, 1.8, 1), (0.012, 1.5, 1.0, 0.5), (0.014, 1.07, 0.7, 0), (0.07, 1.0, 1.0, 0), (0.13, 0.96, 1.05, 0), (0.175, 0.985, 0.95, 0), (0.22, 1.0, 1.1, 0), (0.275, 1.05, 1.05, 0), (0.33, 1.13, 1.1, 0), (0.352, 1.16, 1.5, 0), (0.36, 1.1, 1.1, 0), (0.352, 0.5, 0.75, 0)):
        o, tw = spine(y); R_ = rotm(0, 0, tw).T; cr = 0.006 * np.sin(T * 3 + y * 40) * (0.05 < y < 0.34); w = br * (0.034 * np.abs(np.sin(T)) ** 2 - 0.012 * np.cos(T) + 0.01 * np.sin(T))
        G.append((np.stack([np.sin(T) * (0.096 * r + cr), w, np.cos(T) * (0.11 * r + cr)], 1) @ R_ + o) * k @ tl + t0); C.append((hexc(GLD) * 0.85 if m >= 1.5 else hexc(HT) * m) * (0.88 + 0.26 * vnoise(G[-1], 14, 1) + (0.09 * np.cos(T * 2 + 1)))[:, None])
    sheet(c, G, np.clip(C, 0, 1), "head", closed=True, caps=(False, True), kind="cloth", rough=0.5, crease=58, wear=0.4)
    hb = lambda a, y, o=0.0: (lambda oo: (V([math.sin(a) * (0.0985 + o), 0, math.cos(a) * (0.1125 + o)]) @ rotm(0, 0, oo[1]).T + oo[0]) * k @ tl + t0)(spine(y)); A = np.linspace(0, TAU, 18, endpoint=False)
    sheet(c, [[hb(a, y, o) for a in A] for y, o in ((0.014, 0.004), (0.017, 0.0085), (0.052, 0.006), (0.055, 0.0))], np.repeat(np.array([0.6, 1.1, 1.0, 0.6])[:, None] * hexc(VIO), 18, 0), "head", closed=True, wear=0, kind="cloth", rough=0.35, crease=60)
    for i, a in enumerate((-0.95, -0.45, 0.05, 0.55, 1.05, 1.7, 2.5, 3.3, 4.1, 4.8)): star(c, hb(a, 0.035, 0.0105), V([math.sin(a), 0, math.cos(a)]) @ tl, 0.02 if i != 2 else 0.03, GLD, "head", turn=0.3 * i, kind="metal", metal=0.5, rough=0.3, emis=0.22)
    for i, (a, y, r) in enumerate(((0.3, 0.13, 0.013), (-0.5, 0.2, 0.017), (0.75, 0.25, 0.012), (-0.1, 0.3, 0.014), (2.6, 0.16, 0.015), (3.4, 0.25, 0.018), (4.3, 0.18, 0.012), (1.5, 0.19, 0.013), (-1.2, 0.29, 0.012))): star(c, hb(a, y, 0.009 + 0.012 * ss(0.22, 0.34, V([y]))[0]), V([math.sin(a), 0, math.cos(a)]) @ tl, r, "#cdbcff", "head", k=0.32, pts=4, turn=0.2 * i, emis=0.4, kind="plain")
    # waistcoat in ivory and violet stripes, a frilled front, a collar
    prof = [(ny + 0.015, 0.064, 0.062, 0), (sy + 0.03, 0.118, 0.088, -0.006), (sy - 0.02, 0.158, 0.108, 0), (cy, 0.152, 0.12, 0.008), (my + 0.03, 0.126, 0.106, 0.006), (hy + 0.05, 0.13, 0.108, 0.003), (hy - 0.03, 0.15, 0.122, 0), (hy - 0.08, 0.13, 0.105, 0)]
    T = np.linspace(-math.pi, math.pi, 28, endpoint=False); G = shell(None, prof, T, [ny + 0.01, sy, cy + 0.01, my + 0.03, hy + 0.045, hy + 0.0, hy - 0.004, hy - 0.08]); BG, BT = np.concatenate([G, G[:, :1]], 1), np.append(T, math.pi); C = np.tile(np.where((np.arange(28) % 2)[:, None], hexc("#8d5cc8"), hexc("#dccdf0"))[None], (8, 1, 1)) * (0.94 + 0.1 * vnoise(G.reshape(-1, 3), 20, 1)).reshape(8, 28, 1); C[6:] = hexc("#241f4a"); C[5] = hexc(GLD) * 0.9; sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="cloth", crease=80, rough=0.55)
    for i in range(3): R = [[V([x * w_ * (1 + 0.12 * (j % 2) * u), sy + 0.045 - i * 0.052 - u * 0.062 - 0.012 * abs(x), 0.118 + 0.022 * u + 0.012 * u * (1 if j % 2 else -1) - 0.03 * x * x + 0.006 * i]) for j, x in enumerate(np.linspace(-1, 1, 11))] for u, w_ in ((0, 0.034), (0.5, 0.055), (1.0, 0.066))]; sheet(c, R, IVO, "torso_noarm", thick=0.003, back=(0, -1), kind="cloth", crease=70, ref=[0, sy, 0], wear=0.8)
    pipe(c, [J[3] + V([math.sin(a) * 0.072, 0.02 - 0.008 * math.cos(a), math.cos(a) * 0.069 + 0.004]) for a in np.linspace(0, TAU, 12)], [(0.01, 0.03)] * 2, IVO, (2, 3), seg=6, ref=(0, 1, 0), caps=(False, False), kind="cloth"); star(c, J[3] + V([0, -0.012, 0.1]), (0, 0.15, 1), 0.034, GLD, 2, kind="metal", metal=0.6, rough=0.25, h=0.28); c.blob(ell(J[3] + V([0, -0.012, 0.11]), 0.011), 30, "#7be0ff", 2, vox=0.006, emis=0.5, kind="glass", rough=0.08, crease=120)
    for i in range(3): q, N = on_grid(BG, BT, None, 0.0, cy - 0.085 - i * 0.05, 0.002); button(c, q, N, 0.0105, "torso_noarm", GLD)
    # tailcoat. The left tail falls to the ankle, the right is cut at the hip
    rr = curve([(ny + 0.0, 0.092, 0.094, -0.008, 0.72), (sy + 0.034, 0.138, 0.108, -0.01, 0.68), (sy - 0.01, 0.182, 0.13, -0.006, 0.66), (sy - 0.09, 0.182, 0.145, 0, 0.7), (cy - 0.04, 0.172, 0.144, 0.0, 0.82), (my + 0.02, 0.15, 0.13, 0.002, 0.95), (hy + 0.05, 0.154, 0.134, 0.0, 1.0), (hy - 0.12, 0.196, 0.172, -0.012, 1.02), (hy - 0.38, 0.26, 0.23, -0.04, 1.05), (hy - 0.62, 0.3, 0.27, -0.06, 1.1), (hy - 0.82, 0.32, 0.292, -0.075, 1.2)], 16); V_ = np.sort(np.concatenate([np.linspace(0, 1, 23), [0.012, 0.988]])); n = 25; G = []
    for i, (y, rx, rz, zo, g) in enumerate(rr):
        a = g + (TAU - 2 * g) * V_; lng = 1 - ss(0.32, 0.66, V_) ; y_ = np.minimum(np.full(n, y) + 0 * a, 9); drop = (hy + 0.02) - y
        if drop > 0: y_ = (hy + 0.02) - drop * (0.3 + 0.7 * lng)
        u = np.clip((hy + 0.05 - y_) / 0.85, 0, 1); q = np.sin(a * 7 + 0.4); r_ = 1 + 0.085 * u * np.sign(q) * np.abs(q) ** 0.8 + 0.012 * np.sin(np.abs(a - math.pi) * 6 + y * 42) * gauss(y, sy - 0.12, 0.1)
        k_ = np.interp(y_, rr[::-1, 0], rr[::-1, 1]), np.interp(y_, rr[::-1, 0], rr[::-1, 2]), np.interp(y_, rr[::-1, 0], rr[::-1, 3]); s_, c_ = np.sin(a), np.cos(a); p_ = 2 / 2.1; G.append(np.stack([np.sign(s_) * np.abs(s_) ** p_ * k_[0] * r_, y_ - 0.07 * u * gauss(V_, 0.12, 0.1), np.sign(c_) * np.abs(c_) ** p_ * k_[1] * r_ + k_[2]], 1))
    G = np.array(G); G = np.concatenate([G[:-1], G[-2:-1] * 0.12 + G[-1:] * 0.88, G[-1:]]); C = nt(G.reshape(-1, 3)).reshape(G.shape); C[-2:] = hexc(GLD) * 0.9; C[:, 0] = C[:, -1] = hexc(GLD) * 0.9; C[-3] *= 0.8; C[:, 1] = C[:, -2] = hexc(GLD) * 0.9
    for e in (8, 16): C[:8, e] *= 0.7
    sheet(c, G, np.clip(C, 0, 1), "skirt0.62", thick=0.01, inner=VIO, back=tuple(range(0, 7, 3)) + (7, 9, 11, 13, 15, 16), kind="cloth", crease=75, rough=0.5, wear=0.8); CG = G; NN = gnormals(G, False); mm = G.mean(1, keepdims=True); NN = NN if (NN * (G - mm)).sum() > 0 else -NN
    for i, j, r in ((9, 2, 0.02), (11, 4, 0.026), (13, 2, 0.022), (14, 6, 0.03), (10, 7, 0.018), (12, 9, 0.026), (14, 11, 0.02), (11, 13, 0.018), (13, 13, 0.024), (9, 11, 0.018), (12, 1, 0.014), (10, 21, 0.018), (13, 22, 0.018), (12, 19, 0.018)):    # stars in the lining
        e = (G[i, j] + G[i - 1, j + 1]) / 2; nn = -NN[i, j]; star(c, e + nn * 0.0165, nn, r, "#ffdf7a", "skirt0.62", turn=i * 0.4, emis=0.55, kind="plain")
    for i, j, r in ((9, 5, 0.012), (12, 7, 0.016), (13, 4, 0.012), (14, 9, 0.014), (11, 10, 0.012), (10, 14, 0.012), (8, 16, 0.01), (13, 12, 0.012), (4, 12, 0.012), (3, 15, 0.01), (5, 14, 0.009)): star(c, G[i, j] + NN[i, j] * 0.004, NN[i, j], r, "#cdbcff", "skirt0.62", k=0.32, pts=4, turn=i, emis=0.4, kind="plain")
    for s in (1, -1):    # peaked lapels edged in gold
        j0 = 0 if s > 0 else n - 1; R = []
        for q in range(8):
            u = q / 7; i = u * 6.4 + 0.4; a = int(i); b = i - a; e = G[a, j0] * (1 - b) + G[a + 1, j0] * b; o = G[a, j0 + s * 3] * (1 - b) + G[a + 1, j0 + s * 3] * b; d = o - e; d[1] = 0; d /= np.linalg.norm(d); w = np.interp(u, [0, 0.16, 0.22, 0.34, 0.7, 1], [0.04, 0.05, 0.096, 0.07, 0.04, 0.004]); nn = V([-d[2], 0, d[0]]); nn = nn if nn[2] > 0 else -nn
            R.append([e - d * 0.012 + nn * 0.002, e - d * 0.006 + nn * 0.012, e + d * w * 0.5 + nn * 0.014, e + d * w * 0.9 + nn * 0.011 + V([0, 0.03 * (0.2 < u < 0.3), 0]), e + d * w + nn * 0.009 + V([0, 0.036 * (0.2 < u < 0.3), 0])])
        C = np.tile(hexc(VIO), (8, 5, 1)) * np.array([0.7, 1.3, 1.0, 0.8, 1])[None, :, None]; C[:, 4] = hexc(GLD); sheet(c, R, C, "torso_noarm", thick=0.006, back=(0, 3, -1), ref=[0, cy, -0.1], wear=0, kind="cloth", rough=0.3, crease=70)
        q = V(G[7, j0 + s * 1]) + NN[7, j0 + s] * 0.006; button(c, q, NN[7, j0 + s], 0.014, "torso_noarm", GLD, 7)
    pipe(c, [G[7, 1] + NN[7, 1] * 0.012, V([0.05, hy + 0.045, 0.142]), V([-0.03, hy + 0.05, 0.142]), G[7, -2] + NN[7, -2] * 0.012], [0.004] * 2, lambda v: np.clip(hexc(GLD) * (0.72 + 0.4 * (np.arange(len(v)) // 4 % 2))[:, None], 0, 1), "torso_noarm", seg=4, n=10, kind="metal", metal=0.7, rough=0.3)
    fold_collar(c, ((0.09, 0.0, 0), (0.098, 0.06, 0), (0.107, 0.1, 0), (0.115, 0.104, 0), (0.124, 0.09, 0.15), (0.131, 0.04, 0.6), (0.134, 0.0, 1)), nt, gap=0.72, drop=0.03, n=13, edge=1.1)
    for s in (1, -1):
        a = J[5 if s > 0 else 8]; arms(c, s, (0.068, 0.058, 0.046), nt, to=0.05, rough=0.5); o = 6 if s > 0 else 9; e, w_ = J[o], J[o + 1]; dd = w_ - e
        if s > 0:     # one stiff shoulder, stepped and edged
            for t, r_ in ((0.0, 0.098), (0.045, 0.09)): q = a + V([0.018 + t * 0.55, 0.045 - t, 0]); M = rotm(0, 0, -34); A = np.linspace(0, TAU, 14, endpoint=False); sheet(c, [[q + M @ V([math.sin(b) * r_ * m, y, math.cos(b) * r_ * m * 1.02]) for b in A] for m, y in ((1.0, 0.0), (1.05, 0.003), (1.04, 0.01), (0.7, 0.034), (0.2, 0.042))], np.repeat(np.array([hexc(GLD) * 0.8, hexc(GLD), hexc(GLD), hexc(NIGHT) * 1.15, hexc(NIGHT) * 1.3]), 14, 0), (2, 5), closed=True, caps=(False, True), ref=q - V([0, 0.06, 0]), wear=0, kind="cloth", rough=0.45, crease=50)
        # long gloves past the elbow, with a pointed top
        A = np.linspace(0, TAU, 12, endpoint=False); a0 = J[o - 1]; ad = e - a0; pp = np.array([a0 + ad * 0.7, a0 + ad * 0.71, a0 + ad * 0.86, e, e + dd * 0.18, e + dd * 0.5, e + dd * 0.8, e + dd * 1.02]); rad = np.array([0.07, 0.077, 0.069, 0.065, 0.058, 0.049, 0.0385, 0.0345]); x_, z_, _ = path_frames(pp); wr = 0.003 * np.sin(np.arange(8) * 2.2)[:, None]
        R = pp[:, None] + x_[:, None] * (np.sin(A)[None] * (rad[:, None] + wr))[..., None] + z_[:, None] * (np.cos(A)[None] * (rad[:, None] + wr))[..., None]; R[:2] -= (ad * 0.13)[None, None] * (0.5 + 0.5 * np.sin(A) * s)[None, :, None] ** 2; C = np.tile(hexc(IVO), (8, 12, 1)); C[:2] = hexc(GLD); sheet(c, R, C, "armL" if s > 0 else "armR", closed=True, thick=0.006, inner=0.6, back=(0, 2), kind="cloth", rough=0.45, crease=70, wear=0.8)
        for i in range(4): u_ = 0.36 + i * 0.14; q = e + dd * u_; ou = V([s, 0, 0.5]); ou -= dd * (ou @ dd) / (dd @ dd); ou /= np.linalg.norm(ou); button(c, q + ou * np.interp(u_, [0.18, 0.5, 0.8], [0.059, 0.05, 0.039]), ou, 0.0065, o, GLD, 6)
        hands(c, s, IVO, 1.04, trim=GLD)
        L = cloth_tone("#241f4a", low=0.0); legs_(c, s, (0.084, 0.06, 0.044), L, to=0.72, amp=0.7)
        lg = 11 if s > 0 else 14; a, kn, ft = J[lg], J[lg + 1], J[lg + 2]; ax_ = lambda t: kn + ((a - kn) * t if t > 0 else (kn - ft) * t); ribbon(c, [ax_(t) + V([s * r_, 0, 0.004]) for t, r_ in ((0.8, 0.084), (0.45, 0.076), (0.12, 0.066), (-0.2, 0.063), (-0.55, 0.055))], 0.01, 0.003, GLD, "legL" if s > 0 else "legR", ref=[[s, 0, 0]] * 5, kind="cloth")
        boots(c, s, "#1d1838", 1.04, top=0.27, w=0.9, laces=None, cuff=GLD, cap="#f4eefc", straps=(), sole="#0f0c1c", welt=GLD); star(c, ft + V([s * 0.053, 0.13, -0.0]), (s, 0, 0.12), 0.024, GLD, (lg + 1, lg + 2), kind="metal", metal=0.5, rough=0.3)
    # a fan of cards at the left cuff
    e, w_ = J[6], J[7]; dd = (w_ - e) / np.linalg.norm(w_ - e); ou = V([1, 0, -0.1]); ou -= dd * (ou @ dd); ou /= np.linalg.norm(ou); fw = np.cross(dd, ou); fw = fw if fw[2] > 0 else -fw; o = e + (w_ - e) * 0.83 + ou * 0.042
    pipe(c, [e + (w_ - e) * t for t in (0.74, 0.76, 0.88, 0.9)], [0.04, 0.047, 0.044, 0.036], GLD, 6, seg=11, caps=(False, False), kind="metal", metal=0.6, rough=0.3, crease=40)
    for i in range(5):
        b = -0.95 + i * 0.475; u = -dd * math.cos(b) + fw * math.sin(b); sd = np.cross(ou, u); z = ou * (0.004 + 0.005 * i); q = lambda x, y, l=0.0: o + z + sd * x + u * y + ou * l
        c.add([q(-0.029, 0.0), q(0.029, 0.0), q(0.029, 0.098), q(-0.029, 0.098)], [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], "#fffaf0", 6, crease=10, rough=0.6, emis=0.12)
        for sg in (1, -1): c.add([q(0, 0.072, sg * 0.0012), q(0.013, 0.053, sg * 0.0012), q(0, 0.034, sg * 0.0012), q(-0.013, 0.053, sg * 0.0012)], [(0, 1, 2), (0, 2, 3)] if sg * ((np.cross(sd, u)) @ ou) < 0 else [(2, 1, 0), (3, 2, 0)], ["#c22a55", "#3346b8", "#7a3fb0"][i % 3], 6, crease=10, rough=0.6)
    return c


@person
def cass():
    J = skel(1.68, sh=0.192, hip=0.108, neck=0.076)
    c = Figure("cass", J); k = 1.2; MINT, ORG, WHT, YEL = "#3fae95", "#f0762c", "#f4eedd", "#f6c63e"; mint, wht = cloth_tone(MINT, low=0.3, var=0.09), cloth_tone(WHT, low=0); ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]
    f = face(c, "#cd9f7b", k, iris="#7a5a22", lips="#a56c5a", hair="#2a1a14", brows="#22150f", w=1.06, jaw=1.0, chin=0.94, cheek=1.24, nose=0.98, nlen=0.84, smile=1.1, full=0.8, mw=0.029, lids=(0.0114, 0.0074), tilt=0.02, bshape=(0.004, 0.007, 0.001), bthick=1.35, blush=1.0, fine=0.36, lift=1.0, soot=0.2, hairline=0.055, eye=0.0228, proj=0.6, wing=1.15, tip=1.0, tipup=0.002, ew=1.08, uneven=0.0045, freckles=0.0, sunk=0.0)
    h, P = f.c, f.P
    # a lopsided grin with a gap in it
    xs = np.linspace(-1, 1, 13); ml = lambda x: -0.0625 + 1.1 * 0.006 * x * x + 0.0022 * x * np.abs(x) + 0.0008 * np.cos(x * 6.3); up_ = 0.0012 * (1 - np.abs(xs) ** 3); lo_ = -0.0088 * (1 - np.abs(xs) ** 2.4)
    R = [[f.at(x * 0.0265, ml(x) + (a + (b - a) * t), 0.0012 + 0.0008 * (0 < t < 1)) for x, a, b in zip(xs, up_, lo_)] for t in (0, 0.12, 0.62, 0.68, 1)]; C = np.tile(hexc("#fffaf0"), (5, 13, 1)); C[0] = hexc("#5a1f1c"); C[3:] = hexc("#5a1a1c"); C[:, 0] = C[:, -1] = hexc("#5a1f1c"); C[1:3, 7] = hexc("#e6dcc8")
    sheet(c, R, C, "head", wear=0, rough=0.3, crease=180, ref=h, kind="plain"); c.parts[-1]["keep"] = True
    for x in (-0.45, 0.0, 0.45): a, b = f.at(x * 0.0265, ml(x) + 0.002, 0.0028), f.at(x * 0.0265, ml(x) - 0.0058 * (1 - abs(x) ** 2.4), 0.0028); w = V([0.0005 if x else 0.0011, 0, 0]) * k; c.add([a - w, a + w, b + w, b - w], [(0, 2, 1), (0, 3, 2)], "#4a1a1a" if x == 0 else "#b8a894", "head", crease=20)
    lp = lambda t, y0: [f.at(x * 0.0272, ml(x) + (up_[i] if t else lo_[i]) + y0, 0.0012) for i, x in enumerate(xs)]; pipe(c, lp(1, 0.0018), [0.0008] + [0.0027] * 5 + [0.0008], "#a86f5d", "head", seg=4, n=11, kind="skin", rough=0.7); pipe(c, lp(0, -0.0022), [0.0008] + [0.0036] * 5 + [0.0008], "#9f6757", "head", seg=4, n=11, kind="skin", rough=0.7)
    # a mop of curls under a checkered band
    rng = np.random.RandomState(4); HR = "#33211a"
    for i in range(34):
        t = (i + 0.5) / 34; th = math.acos(1 - 1.12 * t); a = i * 2.39996; d = V([math.sin(th) * math.sin(a), math.cos(th), math.sin(th) * math.cos(a)])
        if d[1] < 0.35 and d[2] > 0.2: continue
        p0 = P(d[0] * 0.084, 0.028 + d[1] * 0.092, d[2] * 0.098 - 0.014); r = 0.017 + 0.006 * rng.rand(); u = np.cross(d, V([0.3, 1, 0.2])); u /= np.linalg.norm(u); w = np.cross(d, u); b = rng.rand() * 6; lf = 0.5 + 0.5 * d[1]; q = [p0 + d * (0.002 + 0.014 * j * (0.6 + lf * 0.6)) + (u * math.cos(b + j * 1.5) + w * math.sin(b + j * 1.5)) * r * (0.75 if j else 0.3) for j in range(4)]
        lock(c, q, 0.0235, 0.0165, HR, "head", n=4, out=P(0, 0.02, -0.014), k=1.0 + 0.35 * (i % 3), root=0.9, tip=0.55)
    A = np.linspace(0, TAU, 24, endpoint=False); G = np.array([[P(math.sin(a) * 0.0865 * r, y + 0.013 * math.cos(a), math.cos(a) * 0.105 * r - 0.008) for a in A] for y, r in ((0.034, 0.99), (0.036, 1.055), (0.05, 1.065), (0.0502, 1.065), (0.064, 1.05), (0.066, 0.97))]); C = np.zeros((6, 24, 3)); ck = np.arange(24) % 2
    for i in range(6): C[i] = np.where(((ck + (i > 2)) % 2)[:, None], hexc(WHT), hexc("#26262c"))
    v = [];  Fc = []; cc = []     # flat checks, so every square stays sharp
    for i in (1, 3):
        for j in range(24): b = len(v); q = (j + 1) % 24; v += [G[i, j], G[i, q], G[i + 1, q], G[i + 1, j]]; Fc += [(b, b + 1, b + 2), (b, b + 2, b + 3)]; cc += [hexc(WHT) if (j + i // 2) % 2 else hexc("#d8402c")] * 4
    v = np.array(v); nn = np.cross(v[1] - v[0], v[2] - v[0]); Fc = Fc if nn @ (v[0] - h) > 0 else [t[::-1] for t in Fc]; c.add(v, Fc, lambda _: np.array(cc), "head", kind="cloth", rough=0.8, crease=30)
    kb = P(0.05, 0.045, -0.095); [ribbon(c, [kb, kb + V([0.02, -0.02, -0.02]), kb + V([0.03 + 0.02 * q, -0.07, -0.028]), kb + V([0.04 + 0.03 * q, -0.115, -0.03])], [0.007, 0.017, 0.018, 0.012], 0.004, "#d8402c", (3, 4), ref=h, kind="cloth") for q in (0, 1)]
    pipe(c, [P(-0.094, 0.022, 0.066), P(-0.099, 0.03, 0.0), P(-0.096, 0.036, -0.05)], [0.0058] * 2, YEL, "head", seg=6, kind="plain", rough=0.4); pipe(c, [P(-0.094, 0.022, 0.066), P(-0.0925, 0.02, 0.083)], [0.0058, 0.001], "#e8c9a0", "head", seg=6, kind="plain")
    # racing overalls: white yoke, orange and white rings, a number on the chest
    w, d = 0.196, 0.13; prof = [(ny + 0.015, 0.078, 0.074, 0), (sy + 0.035, w * 0.7, d * 0.76, -0.008), (sy - 0.01, w * 0.97, d * 0.95, -0.002), (sy - 0.09, w, d * 1.08, 0.006), (cy - 0.03, w * 0.98, d * 1.1, 0.01), (hy + 0.05, 0.178, d * 1.08, 0.008), (hy - 0.03, 0.19, d * 1.12, 0.002), (hy - 0.1, 0.17, d * 0.96, 0)]
    T = ring_t(16, (0.0,)); fo = lambda t, y, u: 0.007 * np.sin(t * 10 + 1.6 * np.sin(y * 34)) * gauss(y, hy + 0.09, 0.06) + 0.005 * np.sin(np.abs(t) * 7 - (y - cy) * 46) * gauss(np.abs(t), 1.2, 0.5) * gauss(y, sy - 0.12, 0.1)
    ys = [ny + 0.005, sy + 0.03, sy - 0.02, sy - 0.06, sy - 0.064, sy - 0.085, sy - 0.089, cy - 0.01, my + 0.04, hy + 0.11, hy + 0.065, hy + 0.01, hy - 0.05, hy - 0.1]; G = shell(None, prof, T, ys, disp_=fo); BG, BT = np.concatenate([G, G[:, :1]], 1), np.append(T, T[0] + TAU)
    C = gpaint(G, T, mint, ()); C[:4] = wht(G[:4].reshape(-1, 3)).reshape(G[:4].shape); C[4:6] = hexc(ORG); C[:, np.abs(T) < 1e-6] = hexc("#1d5a50"); sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="cloth", crease=80)
    c.box(on_grid(BG, BT, None, 0, sy + 0.0, 0.007)[0], [0.012, 0.03, 0.006], GOLD, "torso_noarm", kind="metal", metal=0.7, rough=0.3, bevel=0)
    fold_collar(c, ((0.092, 0.0, 0), (0.1, 0.045, 0), (0.111, 0.05, 0.1), (0.136, 0.018, 0.75), (0.143, -0.006, 1)), cloth_tone(ORG, low=0), gap=0.3, drop=0.035, n=13, edge=1.1)
    wa = lambda t: t - TAU if t > BT[-1] else t
    def disc(t, y, r, col, lift, bd="torso_noarm", n=14):
        o, N = on_grid(BG, BT, None, t, y); q = [on_grid(BG, BT, None, wa(t + math.sin(a) * r / 0.17), y + math.cos(a) * r, lift)[0] for a in np.linspace(0, TAU, n, endpoint=False)]; v = np.vstack([o + N * (lift + 0.002), q]); Fc = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]; nn = np.cross(v[Fc[0][1]] - v[0], v[Fc[0][2]] - v[0]); c.add(v, Fc if nn @ N > 0 else [t_[::-1] for t_ in Fc], col, bd, kind="cloth", crease=60, rough=0.8); c.parts[-1]["keep"] = True
        return o, N
    # the number eight in the round patch, front and back
    for t, y, r in ((-0.52, cy - 0.055, 0.046), (math.pi - 1e-3, cy + 0.0, 0.082)):
        disc(t, y, r * 1.12, ORG, 0.006); disc(t, y, r, "#fffaf0", 0.009)
        for q, m in ((0.3, 0.27), (-0.28, 0.33)): pts = [on_grid(BG, BT, None, wa(t + math.sin(a) * r * m / 0.17), y + r * q + math.cos(a) * r * m, 0.013)[0] for a in np.linspace(0, TAU, 9)]; pipe(c, pts, [r * 0.085] * 2, "#26262c", "torso_noarm", seg=4, n=11, caps=(False, False), kind="cloth")
    patch(c, BG, BT, 0.5, 0.95, cy - 0.03, cy + 0.03, "#d8b23c", "torso_noarm", n=(3, 4), lift=0.008, line=0.7); star(c, on_grid(BG, BT, None, 0.72, cy, 0.014)[0], on_grid(BG, BT, None, 0.72, cy)[1], 0.022, "#26262c", "torso_noarm", kind="cloth")
    for t, y0, y1, col in ((-1.35, my - 0.0, my + 0.07, "#4a6fb0"), (2.2, my - 0.04, my + 0.04, ORG), (0.85, my - 0.03, my + 0.02, "#d8402c")):     # patches with big stitches
        patch(c, BG, BT, t - 0.22, t + 0.22, y0, y1, col, "torso_noarm", n=(3, 4), lift=0.007, line=0.8)
        for q in (-0.22, 0.22):
            for y in (0.25, 0.75): a, b = (on_grid(BG, BT, None, t + q + o, y0 + (y1 - y0) * y, 0.013)[0] for o in (-0.045, 0.045)); pipe(c, [a, b], [0.0024] * 2, "#fffaf0", "torso_noarm", seg=3, kind="cloth")
    # belt of springs and wheels
    belts(c, G, T, hy + 0.035, "#4a2f22", h=0.026, seg=20, bw=0.06)
    bx = lambda t, y, o: V([math.sin(t) * (0.19 + o), y, math.cos(t) * (0.142 + o) + 0.006])
    for i, (t, r, col, th) in enumerate(((0.5, 0.036, "#e0a850", 8), (0.92, 0.026, "#9aa4a8", 7), (-0.55, 0.03, "#b8622e", 7), (-1.0, 0.042, "#e0a850", 9), (-1.9, 0.034, "#9aa4a8", 7), (1.9, 0.034, "#b8622e", 7))): n_ = V([math.sin(t) / 0.19, 0, math.cos(t) / 0.142]); cog(c, bx(t, hy + 0.03 - 0.008 * (i % 2), 0.014), n_, r, 0.012, (0, 1) if abs(t) < 1.5 else 0, th, col, turn=i * 0.2)
    for t, L, r in ((0.7, 0.13, 0.013), (-0.78, 0.15, 0.014), (-1.45, 0.11, 0.012), (1.4, 0.12, 0.013)): a = bx(t, hy + 0.0, 0.026); spring(c, a, a + V([math.sin(t) * 0.03, -L, math.cos(t) * 0.02]), r, 4, (0, 11) if t > 0 else (0, 14), n=17, seg=3); c.blob(ell(a + V([math.sin(t) * 0.032, -L - 0.012, math.cos(t) * 0.022]), 0.014), 26, "#e0a850", (0, 11) if t > 0 else (0, 14), vox=0.008, kind="metal", metal=0.7, rough=0.3)
    # a wrench in a loop
    a = bx(2.35, hy + 0.06, 0.03); b = a + V([0.02, -0.21, -0.012]); pipe(c, [a, b], [(0.011, 0.007)] * 2, "#9aa4a8", 0, seg=6, kind="metal", metal=0.75, rough=0.3)
    for p_, sg in ((a, 1), (b, -1)):
        for q in (1, -1): pipe(c, [p_, p_ + V([q * 0.016, sg * 0.014, 0]), p_ + V([q * 0.012, sg * 0.038, 0])], [0.01, 0.01, 0.007], "#aab4b8", 0, seg=5, kind="metal", metal=0.75, rough=0.3)
    for s in (1, -1):
        o = 6 if s > 0 else 9; a0, e, w_ = J[o - 1], J[o], J[o + 1]; ad, dd = e - a0, w_ - e
        arms(c, s, (0.084, 0.074, 0.058), mint, to=0.88 if s < 0 else 0.5)
        for t0, t1, col in ((0.3, 0.46, WHT), (0.47, 0.54, ORG)): pipe(c, [a0 + ad * t0, a0 + ad * (t0 + 0.012), a0 + ad * (t1 - 0.012), a0 + ad * t1], [0.076, 0.0855, 0.083, 0.074], col, o - 1, seg=11, caps=(False, False), kind="cloth", crease=50)
        lg = 11 if s > 0 else 14; a, kn, ft = J[lg], J[lg + 1], J[lg + 2]
        legs_(c, s, (0.112, 0.088, 0.078), mint, to=0.62, amp=1.6, seg=10); q = kn + V([0, 0.012, 0.0])
        kp = [[q + V([math.sin(b) * 0.09, y, math.cos(b) * 0.094 + 0.006 * (abs(y) < 0.05)]) for b in np.linspace(-0.85, 0.85, 6)] for y in (0.068, 0.062, 0.0, -0.062, -0.068)]; sheet(c, kp, np.repeat(np.array([0.6, 1.1, 1.0, 0.95, 0.6])[:, None] * hexc(ORG if s > 0 else "#4a6fb0"), 6, 0), (lg, lg + 1), thick=0.005, back=(0, -1), ref=q, wear=0.3, kind="cloth", crease=60)
        for b in (-0.5, 0.0, 0.5): pipe(c, [q + V([math.sin(b) * 0.0945, 0.082, math.cos(b) * 0.098]), q + V([math.sin(b) * 0.096, 0.05, math.cos(b) * 0.102])], [0.0028] * 2, "#fffaf0", lg, seg=3, kind="cloth")
        ribbon(c, [kn + (a - kn) * t + V([s * r_, 0, 0.0]) for t, r_ in ((0.72, 0.121), (0.45, 0.112), (0.18, 0.1))], 0.02, 0.004, WHT, "legL" if s > 0 else "legR", ref=[[s, 0, 0]] * 3, kind="cloth")
        boots(c, s, "#7a3b28", 1.22, top=0.3, laces=YEL, cap="#c9ced0", cuff=ORG, welt=YEL, straps=(0.215,))
        if s < 0: cuffs(c, s, 0.057, cloth_tone(ORG, low=0), l=0.05, to=0.94, flare=1.14); hands(c, s, "#6a4630", 1.22, trim=YEL)
        else:     # the mechanical arm: plates, a dial, two pistons, brass fingers
            BZ, ST = "#e0a040", "#8f9aa0"; pipe(c, [e + dd * t for t in (0.12, 0.13, 0.2, 0.24, 0.5, 0.84, 0.9, 1.0)], [0.066, 0.086, 0.086, 0.076, 0.074, 0.064, 0.07, 0.05], lambda v: np.clip(hexc(BZ) * (0.86 + 0.26 * vnoise(v, 22, 3))[:, None], 0, 1), o, seg=12, caps=(False, False), kind="metal", metal=0.72, rough=0.32, crease=38); c.parts[-1]["keep"] = True
            for t in (0.36, 0.66): pipe(c, [e + dd * (t - 0.035), e + dd * (t - 0.03), e + dd * (t + 0.03), e + dd * (t + 0.035)], [0.07, 0.084, 0.081, 0.068], ST, o, seg=12, caps=(False, False), kind="metal", metal=0.75, rough=0.3, crease=38)
            x_, z_, dn = path_frames(np.array([e, w_])); u_ = dn[0]
            for q in (0.9, -0.9, 2.4): n_ = x_[0] * math.sin(q) + z_[0] * math.cos(q); pipe(c, [e + dd * 0.17 + n_ * 0.093, e + dd * 0.52 + n_ * 0.093, e + dd * 0.525 + n_ * 0.093, e + dd * 0.93 + n_ * 0.08], [0.0135, 0.0135, 0.007, 0.007], lambda v: np.where((((v - e) @ u_) / np.linalg.norm(dd) < 0.523)[:, None], hexc("#d8402c"), hexc("#dfe6e8")), o, seg=6, kind="metal", metal=0.6, rough=0.25, crease=45)
            n_ = x_[0] * 0.95 + z_[0] * 0.3; n_ /= np.linalg.norm(n_); q = e + dd * 0.5 + n_ * 0.078; cog(c, q, n_, 0.046, 0.013, o, 10, "#c9ced0", up=tuple(-u_)); c.lathe([(0.001, 0.012), (0.016, 0.011), (0.02, 0.0)], "#7be8b0", o, q + n_ * 0.01, (0, 0, -math.degrees(math.atan2(n_[0], n_[1]))), 9, emis=0.8, kind="glass", rough=0.1)
            k0 = len(c.parts); Q = hands(c, s, BZ, 1.36, trim=ST)
            for p in c.parts[k0:]: p["m"][:, 1] = 0.7; p["m"][:, 0] = 0.32; p["m"][:, 4] = KIND["metal"] / 255
            f_ = V([0, 0, 1.0]) - u_ * u_[2]; f_ /= np.linalg.norm(f_); inn = np.cross(u_, f_); inn = -inn if inn[0] > 0 else inn
            for i in range(4): q = Q(0.083, 0.0322 - i * 0.0214, -0.034); button(c, q, -inn, 0.0155, o + 1, ST, 6)
    # an oil can on the back of the belt and braces crossed behind
    return c


def tin_dog():
    """a wind-up tin dog: soldered plates, a big jaw, a key in its back"""
    J = np.array([[0, .3, -.15], [0, .315, -.03], [0, .315, .1], [0, .36, .17], [0, .43, .225], [.07, .25, .11], [.074, .15, .1], [.076, .04, .12], [-.07, .25, .11], [-.074, .15, .1], [-.076, .04, .12], [.068, .26, -.15], [.074, .15, -.13], [.076, .04, -.165], [-.068, .26, -.15], [-.074, .15, -.13], [-.076, .04, -.165]], float)
    c = Char("button", J); H = J[4]; RD, BZ, ST, CR = "#d8432e", "#e3a645", "#aeb8bc", "#fff3d6"; m = dict(kind="metal", metal=0.55, rough=0.3)
    # body: a barrel with bands and a pale belly plate
    Z = [(-.225, .0), (-.222, .05), (-.205, .082), (-.16, .092), (-.155, .097), (-.125, .097), (-.12, .092), (.05, .094), (.055, .099), (.085, .099), (.09, .094), (.14, .088), (.17, .066), (.178, .0)]; T = np.linspace(0, TAU, 12, endpoint=False)
    G = [[V([math.sin(t) * r * 0.92, .305 + .012 * ss(-.1, .15, V([z]))[0] + math.cos(t) * r, z]) for t in T] for z, r in Z]; C = np.array([[hexc(BZ) if i in (4, 5, 8, 9) else (hexc(CR) if math.cos(t) < -.55 else hexc(RD) * (1.12 if math.cos(t) > .5 else .95)) for t in T] for i in range(len(Z))]); sheet(c, G, np.clip(C, 0, 1), (0, 1, 2), closed=True, wear=0, crease=38, **m)
    # neck of rings
    pipe(c, [V([0, .335, .13]), V([0, .36, .162]), V([0, .385, .185]), V([0, .41, .205])], [.05, .056, .046, .05], ST, (2, 3, 4), seg=8, n=5, bump=lambda t, u: .1 * np.sin(u * 18), crease=60, **m)
    # head: a rounded box, snout, hinged jaw with teeth
    def tin(rings, col, b, seg=10, p=3.2, **kw):
        t = np.linspace(0, TAU, seg, endpoint=False); s_, c_ = np.sin(t), np.cos(t); s_ = np.sign(s_) * np.abs(s_) ** (2 / p); c_ = np.sign(c_) * np.abs(c_) ** (2 / p); G = [np.stack([s_ * rx, y + c_ * ry, np.full(seg, z)], 1) for z, y, rx, ry in rings]; sheet(c, G, col, b, closed=True, caps=(True, True), wear=0, crease=40, **{**m, **kw})
    tin([(.155, .445, .05, .045), (.17, .447, .075, .064), (.235, .45, .08, .068), (.285, .446, .07, .055), (.292, .444, .056, .046)], RD, 4); tin([(.28, .437, .045, .032), (.29, .436, .049, .035), (.365, .428, .044, .03), (.374, .427, .034, .022)], CR, 4)
    tin([(.24, .402, .04, .01), (.252, .4, .046, .015), (.345, .397, .041, .013), (.353, .397, .032, .009)], BZ, 4)
    for s in (1, -1):
        for i in range(4): z = .285 + i * .021; c.add([[s * .043, .412, z], [s * .043, .412, z + .016], [s * .043, .4, z + .008]], [(0, 1, 2), (0, 2, 1)], "#ffffff", 4, crease=10); 
        e = V([s * .043, .478, .284]); nn = V([s * .3, .22, 1.0]); nn /= np.linalg.norm(nn); rx = (90 - 12.5, s * 16.7, 0); ds = lambda v, e=e, nn=nn: np.linalg.norm(np.cross(v - e, nn), axis=1)
        c.lathe([(.001, .013), (.011, .012), (.0165, .009), (.0215, .008), (.027, .003), (.028, -.006)], lambda v, ds=ds: np.where((ds(v) < .0135)[:, None], hexc("#17141f"), np.where((ds(v) < .019)[:, None], hexc("#4fd596"), hexc(BZ))), 4, e, rx, 10, emis=lambda v, ds=ds: np.where((ds(v) > .0135) & (ds(v) < .019), .6, 0), kind="glass", rough=.12, crease=40)
        # ears: one up, one bent
        E = [(.0, .036), (.05, .034), (.085, .02), (.105, .003)] if s > 0 else [(.0, .036), (.045, .036), (.06, .034), (.04, .012)]; zz = (0, -.006, -.01, -.012) if s > 0 else (0, .0, .028, .05)
        sheet(c, [[V([s * (.05 + .1 * y) + q * w * .5, .505 + y, .2 + z + .01 * abs(q)]) for q in (-1, 0, 1)] for (y, w), z in zip(E, zz)], BZ, 4, thick=.006, inner=.85, ref=V([0, .5, 1.0]), wear=0, crease=40, **m)
        for o, z0 in ((5 if s > 0 else 8, 1), (11 if s > 0 else 14, 0)):     # legs: a disc at the joint, two rods, a rubber foot
            a, kn, ft = J[o], J[o + 1], J[o + 2]; c.lathe([(.001, .02), (.022, .019), (.04, .012), (.042, -.012)], BZ if z0 else ST, o, a + V([s * .018, 0, 0]), (0, 0, -90 * s), 10, crease=40, **m)
            pipe(c, [a + V([s * .012, 0, 0]), kn], [.024, .019], RD, o, seg=6, **m); pipe(c, [kn, ft + V([0, .0, 0])], [.016, .013], ST, (o + 1, o + 2), seg=6, **m); c.blob(ell(kn, .0215), 20, BZ, o + 1, vox=.013, crease=60, **m)
            tin([(ft[2] - .032, .022, .02, .018), (ft[2] - .024, .024, .028, .023), (ft[2] + .03, .02, .03, .019), (ft[2] + .042, .017, .022, .013)], "#2c2a30", o + 2, seg=8, kind="plain", metal=0, rough=.7); 
            for p in c.parts[-1:]: p["v"][:, 0] += ft[0]
    c.blob(ell([0, .444, .378], (.017, .013, .012)), 24, "#26242a", 4, vox=.009, kind="glass", rough=.12, crease=120)
    # tail: a spring with a bobble. The key turns the works
    spring(c, [0, .36, -.21], [0, .475, -.285], .013, 5, 0, w=.0045, col=ST, seg=3, n=22); c.blob(ell([0, .487, -.292], .021), 28, RD, 0, vox=.012, crease=90, **m)
    pipe(c, [V([0, .4, -.035]), V([0, .455, -.035])], [.01, .01], BZ, 1, seg=6, **m)
    for p in c.parts:
        if (p["W"][:, 4] > .9).all(): p["v"] = V([0, .405, .2]) + (p["v"] - V([0, .405, .2])) * 1.22      # big head, small dog
    for s in (1, -1): pipe(c, [V([s * (.036 - .032 * math.cos(a)), .485 + .03 * math.sin(a), -.035]) for a in np.linspace(0, TAU, 9)], [.0095] * 2, BZ, 1, seg=4, n=10, caps=(False, False), **m)
    pipe(c, [V([math.sin(a) * .06, .372 + math.cos(a) * .046, .158 - math.cos(a) * .03]) for a in np.linspace(0, TAU, 9)], [(.012, .008)] * 2, "#3a6fc0", (3,), seg=4, n=10, caps=(False, False), kind="leather"); jingle(c, [0, .3, .2], .024, 3, seg=7)
    return c


BUILD["button"] = tin_dog
