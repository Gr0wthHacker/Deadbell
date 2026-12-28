"""Six more Ringers: Juno, Bram, Tilda, Hollis, Vesper and Cass, and Button the tin dog."""
from cast import *  # noqa
import looks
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
    f = looks.juno(c); h, P = f.c, f.P
    # shirt with stripes, then a short jacket
    w, d, sx = 0.160, 0.114, J[5][0]
    prof = trunk(ny, sy, sx * 0.93, 0.140, 0.104, neck=0.060) + [(cy - 0.02, 0.138, 0.112, 0.008), (my, 0.122, 0.102, 0.005), (hy + 0.05, 0.126, 0.108, 0.002), *pelvis(c, 0.088, 0.106)]
    T = np.linspace(-math.pi, math.pi, 13, endpoint=False); ys = [ny - 0.005, sy - 0.03, my + 0.05, my + 0.02, my - 0.012, my - 0.045, hy + 0.055, hy + 0.015, hy - 0.035, hy - 0.058, hy - 0.080, hy - 0.098, hy - 0.108]; G = shell(None, prof, T, ys)
    C = cloth_tone("#f3ead2", low=0)(G.reshape(-1, 3)).reshape(G.shape); C[3] = C[5] = hexc("#2f8f94"); C[6:] = hexc("#1d6f78"); sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="cloth", crease=80); BG, BT = G, T
    T = ring_t(12, (0.0, 1.62, -1.62)); jh = my - 0.015
    fold = lambda t, y, u: 0.007 * np.sin(t * 9 + 1.5 * np.sin(y * 40)) * gauss(y, jh + 0.05, 0.045) + 0.005 * np.sin(np.abs(t) * 7 - (y - cy) * 46) * gauss(np.abs(t), 1.2, 0.5) * gauss(y, sy - 0.11, 0.09) * 0.4 + 0.009 * gauss(y, jh + 0.050, 0.030)
    G = shell(None, trunk(ny, sy, sx, w, d * 1.02, neck=0.072) + [(cy - 0.02, w * 0.985, d * 1.10, 0.007), (jh + 0.05, 0.146, d * 1.04, 0.005), (jh, 0.137, d * 0.98, 0.003), (jh - 0.05, 0.134, d * 0.97, 0.002)], T, [ny + 0.012, ny - 0.004, sy + 0.050, sy + 0.030, sy + 0.004, sy - 0.036, sy - 0.0395, sy - 0.050, sy - 0.0535, sy - 0.1, jh + 0.075, jh + 0.045, jh + 0.018, jh + 0.012, jh - 0.022, jh - 0.028], disp_=fold); JG, JT = G, T
    C = gpaint(G, T, pink, (1.62, -1.62), seam=0.7); C[:6] = cloth_tone("#f7eed8", low=0)(G[:6].reshape(-1, 3)).reshape(G[:6].shape); C[6:8] = hexc(YEL); C[-3:] = hexc(YEL); C[-3] *= 0.6; C[-2] *= (0.85 + 0.25 * (np.arange(len(T)) % 2))[:, None]; C[:, np.abs(T) < 1e-6] = hexc("#8a1f45")
    sheet(c, G, np.clip(C, 0, 1), "torso", closed=True, thick=0.008, inner="#8a1f45", back=(-4, -1), kind="cloth", crease=78, rough=0.6)
    piped(c, G, T, [(0, sy + 0.02), (0, sy - 0.04), (0, sy - 0.12), (0, jh - 0.02)], 0.0038, GOLD, "torso_noarm", kind="metal", metal=0.6, rough=0.35, n=9)      # the zip
    for i in (1,): q, N = on_grid(G, T, None, 0.0, sy - 0.02 - i * 0.043, 0.006); c.box(q, [0.012, 0.028, 0.005], GOLD, "torso_noarm", bevel=0, metal=0.7, rough=0.3, kind="metal")
    fold_collar(c, ((0.080, 0.0, 0), (0.084, 0.038, 0), (0.092, 0.044, 0.1), (0.110, 0.018, 0.7), (0.116, -0.002, 1)), cloth_tone(YEL, low=0), gap=0.36, drop=0.04, n=13, edge=1.1)
    for s in (1, -1):
        cr = cloth_tone("#f7eed8", low=0); a_, e_ = J[5 if s > 0 else 8], J[6 if s > 0 else 9]; ax = e_ - a_
        A_ = arms(c, s, (0.072, 0.062, 0.050), pink, to=0.86, rough=0.6); ringed(c, s, A_, 0.40, 0.60, 0.0035, '#f7eed8'); ringed(c, s, A_, 0.63, 0.70, 0.0035, YEL)
        cuffs(c, s, 0.048, cloth_tone(YEL, low=0), l=0.045, to=0.93, flare=1.02, seg=12); m, dd, o = wrist(J, s, 0.86); x, z, _ = path_frames(np.array([m, m + dd]))
        Q = hands(c, s, "#98674a", 1.1, glove=False, nails="#d0a592"); pipe(c, [Q(-0.025, 0, 0), Q(0.0, 0, -0.002), Q(0.036, 0.001, -0.0125), Q(0.066, 0.0, -0.0225)], [(0.03, 0.034), (0.034, 0.038), (0.0225, 0.0495), (0.0215, 0.0525)], "#2b3550", o + 1, seg=9, caps=(False, False), kind="leather", crease=60)
        lg = 11 if s > 0 else 14; L = hexc("#2b3550"); ST = hexc(YEL)
        legs_(c, s, (0.084, 0.064, 0.05), dark, to=0.62, amp=0.7)
        a, kn, ft = J[lg], J[lg + 1], J[lg + 2]; sh_ = cloth_tone("#1d6f78", low=0)     # puffed shorts
        sp = [a + V([-s * 0.018, 0.045, 0]), a + V([-s * 0.004, 0.005, 0]), a + (kn - a) * 0.16, a + (kn - a) * 0.34, a + (kn - a) * 0.46, a + (kn - a) * 0.475, a + (kn - a) * 0.53, a + (kn - a) * 0.54]; sr = [(0.060, 0.082), (0.076, 0.094), (0.081, 0.093), (0.083, 0.090), (0.083, 0.088), (0.085, 0.090), (0.085, 0.090), (0.076, 0.082)]     # neat shorts with a turned hem and a stripe down the side
        x_, z_, _ = path_frames(np.array(sp)); Q_ = np.linspace(0, TAU, 14, endpoint=False); SG_ = np.array(sp)[:, None] + x_[:, None] * (np.sin(Q_)[None] * np.array(sr)[:, :1])[..., None] + z_[:, None] * (np.cos(Q_)[None] * np.array(sr)[:, 1:])[..., None]; SC = sh_(SG_.reshape(-1, 3)).reshape(SG_.shape); SC[5:] = hexc(YEL); sheet(c, SG_, SC, (0, lg, lg + 1), closed=True, caps=(True, False), thick=0.004, back=(-2, -1), kind="cloth", wear=0.5, crease=70)
        ribbon(c, [q + V([s * (r_[0] + 0.001), 0, 0]) for q, r_ in zip(sp[1:5], sr[1:5])], 0.012, 0.0025, "#f7eed8", (0, lg, lg + 1), n=7, ref=[[s, 0, 0]] * 4, kind="cloth")
        # knee pad: a cup in a frame, two straps
        q = kn + V([0, 0.006, 0.038]); c.blob(U(ell(q + V([0, 0, 0.002]), (0.047, 0.060, 0.030)), ell(q + V([0, -0.004, 0.018]), (0.032, 0.036, 0.022)), k=0.012), 260 if HD[0] > 1 else 90, PINK, (lg, lg + 1), vox=0.008 if HD[0] > 1 else 0.013, kind="plain", rough=0.35, crease=70); star(c, q + V([0, 0.002, 0.0405]), (0, 0, 1), 0.021, "#f7eed8", (lg, lg + 1), k=0.5, h=0.3, kind="plain")
        for y in (0.05, -0.05): pipe(c, [kn + V([0, y - 0.013, 0]), kn + V([0, y, 0]), kn + V([0, y + 0.013, 0])], [0.056, 0.0625, 0.056], "#22222a", lg if y > 0 else lg + 1, seg=10, caps=(False, False), kind="leather", crease=40)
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
        t = ss(0.62, 0.36, v[:, 1] + 0.22 * (vnoise(v, 9, 5) - 0.5) + 0.07 * (vnoise(v, 38, 6) - 0.5)) * 0.10; return q * (1 - t[:, None]) + hexc("#5a432c") * (0.8 + 0.45 * vnoise(v, 28, 8))[:, None] * t[:, None]
    f = looks.bram(c); h, P = f.c, f.P
    # shirt, waistcoat, belly
    sx, wy = J[5][0], hy + 0.115
    prof = trunk(ny, sy, sx * 0.92, 0.262, 0.182, neck=0.095, slope=1.3) + [(cy, 0.258, 0.198, 0.014), (my, 0.250, 0.206, 0.022), (wy, 0.244, 0.200, 0.020), *pelvis(c, 0.125, 0.180)]
    T = np.linspace(-math.pi, math.pi, 18, endpoint=False); G = shell(None, prof, T, [ny + 0.01, sy + 0.05, sy - 0.03, cy, my, wy + 0.0, wy - 0.005, hy - 0.035, hy - 0.058, hy - 0.080, hy - 0.098, hy - 0.108]); BG, BT = G, T
    C = cloth_tone("#d8cba8", low=0)(G.reshape(-1, 3)).reshape(G.shape); C[6:] = hexc("#54463a"); sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="cloth", crease=80)
    A = np.linspace(-1.1, 1.1, 11); ac = np.abs(A); top = np.interp(ac, [0, 0.12, 0.6, 1.1], [cy - 0.02, cy, sy, sy]); bot = hy + 0.055 - 0.06 * gauss(ac, 0.27, 0.22)
    R = np.array([[on_grid(BG, BT, None, a, tp + (bt - tp) * u, 0.028 + 0.003 * math.sin(a * 8 + u * 11) * u)[0] for a, tp, bt in zip(A, top, bot)] for u in np.linspace(0, 1, 8)]); C = cloth_tone("#8a4f34", low=0, var=0.12)(R.reshape(-1, 3)).reshape(R.shape); C[0] *= 0.7; C[-1] *= 0.7; C[:, 5] *= 0.6; sheet(c, R, C, "torso_noarm", thick=0.008, back=(0, -1), kind="cloth", crease=70); c.parts[-1]["keep"] = True
    for i in range(4): q, N = on_grid(BG, BT, None, 0.0, cy - 0.045 - i * 0.062, 0.031); button(c, q, N, 0.0150, "torso_noarm", "#dcb063", 10)
    # the greatcoat: open in front, wide skirts, mud to the knee
    TAN = "#7a5a38"; rr = curve([(ny + 0.006, 0.114, 0.112, -0.010, 0.62), (sy + 0.066, sx * 0.72, 0.112, -0.014, 0.54), (sy + 0.038, sx * 0.89, 0.150, -0.012, 0.52), (sy - 0.02, sx * 0.99, 0.190, -0.004, 0.52), (sy - 0.12, 0.318, 0.214, 0.004, 0.54), (cy - 0.04, 0.306, 0.226, 0.010, 0.56), (wy + 0.04, 0.284, 0.222, 0.014, 0.52), (wy - 0.02, 0.280, 0.220, 0.012, 0.50), (hy - 0.10, 0.316, 0.254, 0.004, 0.58), (hy - 0.42, 0.352, 0.292, -0.008, 0.76), (hem, 0.372, 0.316, -0.014, 0.88)], 16); rr = np.vstack([rr[:-1], rr[-2:-1] * 0.4 + rr[-1:] * 0.6, rr[-1:]]); n = 21; V_ = np.linspace(0, 1, n); G = []
    for i, (y, rx, rz, zo, g) in enumerate(rr):
        a = g + (TAU - 2 * g) * V_; u = ss(hy + 0.05, hem, y); q = np.cos((a - math.pi) * 6); r_ = 1 + 0.035 * u * np.sign(q) * np.abs(q) ** 0.8 - 0.22 * u ** 0.7 * gauss(a, math.pi, 0.06)
        p_ = 2 / 2.3; s_, c_ = np.sin(a), np.cos(a); G.append(np.stack([np.sign(s_) * np.abs(s_) ** p_ * rx * r_, np.full(n, y), np.sign(c_) * np.abs(c_) ** p_ * rz * r_ + zo], 1))
    G = np.array(G); C = coat(G.reshape(-1, 3)).reshape(G.shape); C[:, 0] *= 1.25; C[:, -1] *= 1.25; C[:, 1] *= 0.75; C[:, -2] *= 0.75; C[-1] = C[:, 0] = C[:, -1] = hexc(TAN); sheet(c, G, C, "skirt0.7", thick=0.013, inner="#3b3a28", back=(0, 8, -1), kind="cloth", crease=75, rough=0.95, wear=0.6); CG = G
    for s in (1, -1): revers(c, G, s, (2.2, 9.2), ((0, 0.070, 0), (0.22, 0.105, 0.0), (0.34, 0.118, 0.034), (0.36, 0.100, 0.0), (0.7, 0.066, 0), (1, 0.010, 0)), TAN, edge="#b98d55", m=13, er=0.0034)
    A_ = np.linspace(-math.pi, math.pi, 18, endpoint=False); wrap = lambda yy, o: [on_grid(BG, BT, None, a, yy, o)[0] for a in A_]     # belt over it all
    bo = [(0.035, 0.0), (0.032, 0.012), (0, 0.014), (-0.032, 0.012), (-0.035, 0.0)]; R = [[np.array([math.copysign(abs(math.sin(a)) ** p_, math.sin(a)) * (0.288 + o), wy + dy, (1 if math.cos(a) > 0 else -1) * abs(math.cos(a)) ** p_ * (0.232 + o) + 0.012]) for a in A_] for dy, o in bo]; sheet(c, R, np.repeat(np.array([0.5, 0.85, 1.1, 0.85, 0.5])[:, None] * hexc("#5a3820"), 18, 0), "torso", closed=True, wear=0, kind="leather", rough=0.5, crease=45); buckle(c, [0, wy, 0.260], (0, 0, 1), 0.082, 0.078, "torso", t=0.007)
    # a cape over the shoulders with a stitched edge, a high collar
    mantle(c, None, [(-0.022, 0.118, 0.116, -0.012), (0.002, 0.226, 0.132, -0.014), (0.016, 0.318, 0.148, -0.012), (0.042, 0.392, 0.172, -0.008), (0.090, 0.426, 0.208, -0.002), (0.160, 0.470, 0.236, 0.002), (0.250, 0.525, 0.250, 0.004), (0.330, 0.565, 0.258, 0.002)], lambda t: 0.170 + 0.095 * abs(math.cos(t)) ** 1.6 + 0.02 * (math.cos(t) < 0) * abs(math.cos(t)) ** 2, cloth_tone("#4c5a3c", low=0, var=0.08), TAN, gap=0.62, n=24, rows=7, piping="#b98d55", thick=0.010, fold=0.008, band=0.022)
    fold_collar(c, ((0.124, -0.008, 0), (0.128, 0.050, 0), (0.135, 0.070, 0), (0.150, 0.069, 0.1), (0.170, 0.038, 0.6), (0.182, 0.0, 1), (0.183, -0.008, 1)), cloth_tone(TAN, low=0), gap=0.56, drop=0.045, n=13, thick=0.010, edge=1.15)
    for s in (1, -1):
        cm = coat; arms(c, s, (0.106, 0.096, 0.078), cm, to=0.8, seg=11, amp=1.8); cf = cuffs(c, s, 0.082, cloth_tone(TAN, low=0), l=0.115, to=0.9, flare=1.24, thick=0.01, seg=13, line="#b98d55"); cuff_buttons(c, s, cf, n=2, step=0.035, r=0.013)
        hands(c, s, "#8a5a34", 1.5, trim="#5e3a20"); legs_(c, s, (0.125, 0.094, 0.076), cloth_tone("#54463a"), to=0.38); boots(c, s, "#4a3022", 1.36, top=0.50, laces=None, straps=(0.155, 0.31), cuff="#6a4830", welt="#7a5a38", sole="#1c1512")
        q = J[12 if s > 0 else 15]
    # rope: three loops from the right shoulder to the left hip
    def body_at(a, y, o): 
        yy = np.array([sy + 0.02, sy - 0.1, cy, my, hy, hy - 0.2])[::-1]; rx = np.interp(y, yy, np.array([0.36, 0.450, 0.365, 0.300, 0.305, 0.335])[::-1]); rz = np.interp(y, yy, np.array([0.185, 0.256, 0.262, 0.246, 0.250, 0.280])[::-1]); return V([math.sin(a) * (rx + o), y, math.cos(a) * (rz + o)])
    RP = hexc("#dcb87c")
    for j in (0, 2):
        o = 0.022; d = (j - 1) * 0.024; pts = [V([-0.2 + d * 0.9, ny + 0.0 + 0.016 * (j == 1) - 0.35 * max(0, -(-0.2 + d) - 0.2), 0.0]), body_at(-0.55 + d * 2, sy - 0.03, o + 0.01), body_at(-0.12 + d * 2.1, cy - 0.01, o), body_at(0.5 + d * 1.9, my - 0.02, o), body_at(1.15 + d * 1.0, hy + 0.0 - d, o + 0.01), body_at(1.9 - d * 0.6, hy + 0.0 - d, o), body_at(2.6 - d * 1.6, my, o), body_at(3.3 - d * 2, cy + 0.02, o), body_at(3.85 - d * 2, sy - 0.02, o)]
        pipe(c, pts + [pts[0]], [0.0215] * 2, lambda v: np.clip(RP * (0.72 + 0.42 * (np.sin(np.arange(len(v)) * 1.05) > 0))[:, None], 0, 1), "torso_noarm", seg=6, n=24, kind="knit", rough=0.95, caps=(False, False), crease=80)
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
    L = V([-0.255, hy - 0.175, 0.300]); bd = (0, 14)
    c.lathe([(0.001, -0.004), (0.054, 0), (0.058, 0.012), (0.05, 0.022)], IRON, bd, L, seg=8, kind="metal", metal=0.7, rough=0.4, crease=40); c.lathe([(0.036, 0.02), (0.047, 0.045), (0.047, 0.1), (0.036, 0.125)], "#ffc65c", bd, L, seg=8, emis=0.95, kind="glass", rough=0.1, crease=60); c.lathe([(0.05, 0.12), (0.06, 0.128), (0.058, 0.138), (0.03, 0.17), (0.022, 0.186), (0.001, 0.19)], IRON, bd, L, seg=8, kind="metal", metal=0.7, rough=0.4, crease=40)
    for i in range(4): a = i * 1.571 + 0.785; pipe(c, [L + V([math.sin(a) * 0.053, 0.012, math.cos(a) * 0.053]), L + V([math.sin(a) * 0.055, 0.13, math.cos(a) * 0.055])], [0.005, 0.005], IRON, bd, seg=4, kind="metal", metal=0.7)
    pipe(c, [L + V([math.sin(a) * 0.036, 0.186 + math.cos(a) * 0.034, 0]) for a in np.linspace(0, TAU, 9)], [0.0055] * 2, BRONZE, bd, seg=4, n=9, kind="metal", metal=0.8, rough=0.3, caps=(False, False)); ribbon(c, [L + V([0.0, 0.205, 0.0]), L + V([0.015, 0.25, -0.03]), L + V([0.02, 0.275, -0.08])], 0.014, 0.006, "#5a3820", bd, ref=[[-0.3, 0.5, 0.8]] * 3)
    jingle(c, [0.305, hy - 0.02, 0.13], 0.05, (0, 11), (0, 0, 8))
    return c


@person
def tilda():
    J = skel(1.4, sh=0.172, hip=0.112, leg=0.47, up=0.25, fo=0.225, neck=0.07)
    c = Figure("tilda", J); k = 1.2; PLUM, TEAL, CREAM, SIL = "#7c3a68", "#2c6f72", "#f0e4c8", "#d5d6dc"; ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]
    f = looks.tilda(c); h, P = f.c, f.P
    # blouse with a high frilled neck
    sx, wy = J[5][0], hy + 0.080
    prof = trunk(ny, sy, sx * 0.97, 0.136, 0.106, neck=0.058) + [(cy - 0.01, 0.136, 0.122, 0.010), (wy + 0.04, 0.116, 0.104, 0.007), (wy, 0.107, 0.096, 0.005), (wy - 0.04, 0.122, 0.108, 0.002), (hy - 0.04, 0.142, 0.124, 0), (hy - 0.08, 0.13, 0.11, 0)]
    T = np.linspace(-math.pi, math.pi, 18, endpoint=False); G = shell(None, prof, T, 14); BG, BT = np.concatenate([G, G[:, :1]], 1), np.append(T, math.pi); sheet(c, G * V([0.985, 1, 0.985]), cloth_tone(CREAM, low=0), "torso", closed=True, caps=(True, True), kind="cloth", crease=80)
    A = np.linspace(0, TAU, 60, endpoint=False); R = [[J[3] + V([math.sin(a) * r, y + 0.0075 * z_ * math.sin(a * 15), math.cos(a) * r * 0.96 + 0.008]) for a in A] for r, y, z_ in ((0.058, -0.02, 0), (0.0595, 0.016, 0.1), (0.066, 0.026, 0.4), (0.080, 0.030, 0.8), (0.093, 0.027, 1.0))]; sheet(c, R, CREAM, (2, 3), closed=True, thick=0.003, inner=0.85, back=(1, -1), kind="cloth", crease=80, wear=0.8, hd=1)
    cog(c, J[3] + V([0, -0.012, 0.083]), (0, 0.35, 1), 0.026, 0.008, 2, 9, "#e8b24e"); star(c, J[3] + V([0, -0.0095, 0.093]), (0, 0.35, 1), 0.012, "#5ed8c8", 2, k=0.8, h=0.4, pts=4, kind="glass", rough=0.1, emis=0.2)
    # pleated skirt, a petticoat below it
    hem = 0.262; GLD_ = "#e8b24e"; T = np.linspace(-math.pi, math.pi, 32, endpoint=False); pl = np.where(np.arange(32) % 2, 1.0, -1.0)
    G = shell(None, [(wy, 0.114, 0.102, 0.005), (wy - 0.05, 0.150, 0.138, 0), (hy - 0.10, 0.205, 0.180, -0.006), (hem, 0.264, 0.236, -0.012)], T, [wy, wy - 0.03, hy - 0.02, hy - 0.17, hem + 0.046, hem + 0.042, hem + 0.024, hem + 0.020, hem], power=2.0, disp_=lambda t, y, u: 0.0085 * pl[None] * ss(wy + 0.02, hy - 0.08, y))
    C = cloth_tone(TEAL, low=0.0, var=0.09)(G.reshape(-1, 3)).reshape(G.shape); C *= np.where(np.arange(32) % 2, 1.12, 0.74)[None, :, None]; C[5:7] = hexc("#e8b24e") * 0.95; sheet(c, G, np.clip(C, 0, 1), "skirt0.8", closed=True, thick=0.007, inner="#1a3f44", back=(-4, -1), kind="cloth", crease=48, wear=0)
    G2 = shell(None, [(hem + 0.05, 0.240, 0.212, -0.010), (hem - 0.030, 0.256, 0.228, -0.012)], T, 4, power=2.0, disp_=lambda t, y, u: 0.013 * np.sin(t * 18) * u); G2[-1, :, 1] += 0.008 * np.cos(T * 9); sheet(c, G2, CREAM, "skirt0.8", closed=True, thick=0.004, back=(0, -1), kind="cloth", crease=60, wear=0.6)
    # waistcoat of tools
    A = np.concatenate([[-math.pi], np.linspace(-2.75, 2.75, 19), [math.pi]]); ac = np.abs(A); tp = np.interp(ac, [0, 0.1, 0.65, 1.5, math.pi], [cy - 0.01, cy + 0.01, sy + 0.03, sy - 0.03, sy + 0.02]); bt = wy - 0.006 - 0.062 * np.maximum(0, 1 - ac / 0.62) ** 1.2
    R = np.array([[on_grid(BG, BT, None, a, t_ + (b_ - t_) * u, 0.0105 + 0.002 * math.sin(a * 9 + u * 9) * u * (1 - u))[0] for a, t_, b_ in zip(A, tp, bt)] for u in (0, 0.03, 0.2, 0.4, 0.6, 0.8, 0.97, 1)]); C = cloth_tone(PLUM, low=0, var=0.1)(R.reshape(-1, 3)).reshape(R.shape) * (1 + 0.1 * (-1.0) ** np.arange(21))[None, :, None]; C[0] = C[-1] = hexc("#e8b24e") * 0.9; C[1] *= 0.7; C[-2] *= 0.7; C[:, 10] *= 0.6; sheet(c, R, np.clip(C, 0, 1), "torso_noarm", thick=0.007, back=(0, -1), kind="cloth", crease=70, rough=0.55, wear=0.5)
    for q_ in (0, -1): pipe(c, R[q_] + 0, [0.0030] * 2, "#e8b24e", "torso_noarm", seg=5, n=42, crease=120, kind="metal", metal=0.4, rough=0.4)
    for s in (1, -1): piped(c, BG, BT, [(s * 0.62, sy - 0.02), (s * 0.60, cy - 0.02), (s * 0.44, wy + 0.04), (s * 0.24, wy - 0.02)], 0.0022, "#e8b24e", "torso_noarm", lift=0.0130, n=14); piped(c, BG, BT, [(3.12, sy + 0.015), (3.12, cy), (3.12, wy)], 0.0035, "#e8b24e", "torso_noarm", lift=0.012, n=8)      # seams of the bodice, corded
    for i in range(5): q, N = on_grid(BG, BT, None, 0.0, cy - 0.020 - i * 0.034, 0.0115); button(c, q, N, 0.0095, "torso_noarm", "#e8b24e", 10)
    # pocket watches on chains
    def watch(p, n, r, bd, hands_=(0.6, 2.4)):
        M = frame_to(n); p = V(p, float); A = np.linspace(0, TAU, 12, endpoint=False); G = [[p + M @ V([math.sin(a) * r * q, math.cos(a) * r * q, z * r]) for a in A] for q, z in ((0.6, -0.3), (1.0, -0.12), (1.06, 0.1), (0.94, 0.26), (0.82, 0.24), (0.8, 0.18))]; sheet(c, G, "#e8b24e", bd, closed=True, caps=(True, False), ref=p - M[:, 2] * r * 0.1, wear=0, kind="metal", metal=0.75, rough=0.26, crease=50)
        c.add(np.vstack([p + M[:, 2] * r * 0.2, [p + M @ V([math.sin(a) * r * 0.82, math.cos(a) * r * 0.82, 0.2 * r]) for a in A]]), [(0, 1 + (i + 1) % 12, 1 + i) for i in range(12)], "#fff6e0", bd, rough=0.3, emis=0.25, crease=180)
        for a, L in zip(hands_, (0.62, 0.42)): e = p + M @ V([math.sin(a) * r * L, math.cos(a) * r * L, 0.24 * r]); o = p + M @ V([0, 0, 0.24 * r]); x = M @ V([math.cos(a), -math.sin(a), 0]) * r * 0.07; c.add([o - x, o + x, e], [(0, 1, 2), (0, 2, 1)], "#2a2030", bd, crease=20)
        pipe(c, [p + M[:, 1] * r * 1.0, p + M[:, 1] * r * 1.35], [r * 0.16, r * 0.2], "#e8b24e", bd, seg=5, kind="metal", metal=0.7, rough=0.3)
    for s, a, y, r in ((1, 0.62, hy - 0.05, 0.034),):
        N = V([math.sin(s * a), -0.05, math.cos(a)]); q = V([math.sin(s * a) * 0.196, y, math.cos(a) * 0.174]); watch(q, N, r, "skirt0.6", (0.6 + s, 2.4 * a))
        e, _ = on_grid(BG, BT, None, 0.0, cy - 0.020 - 3 * 0.034, 0.024); m = (q + e) / 2 + V([0, -0.030, 0.012]); pipe(c, [e, m, q + V([0, r * 1.4, 0])], [0.0035] * 2, lambda v: np.clip(hexc("#e8b24e") * (0.7 + 0.45 * (np.arange(len(v)) // 4 % 2))[:, None], 0, 1), "torso_noarm", seg=4, n=9, kind="metal", metal=0.8, rough=0.3)
    # the key in the back: a stem, a collar and a double loop
    o = V([0, cy + 0.005, -0.132]); pipe(c, [o, o + V([0, 0, -0.012]), o + V([0, 0, -0.014]), o + V([0, 0, -0.085])], [0.034, 0.034, 0.0125, 0.0125], "#e8b24e", "torso_noarm", seg=10, kind="metal", metal=0.75, rough=0.28, crease=40)
    for s in (1, -1): e = o + V([0, 0, -0.095]); lp = [e + V([s * (0.056 - 0.05 * math.cos(a)), 0.044 * math.sin(a) * (1 + 0.25 * math.cos(a) * -1), 0]) @ rotm(0, 0, 0).T for a in np.linspace(0, TAU, 12)]; lp = [e + rotm(0, 0, 90) @ ((q - e) * 1.55) for q in lp]; pipe(c, lp, [(0.0165, 0.015)] * 2, "#e8b24e", "torso_noarm", seg=5, n=12, kind="metal", metal=0.75, rough=0.28, caps=(False, False), crease=60)
    for s in (1, -1):
        A_ = arms(c, s, (0.066, 0.060, 0.050), cloth_tone(CREAM, low=0), to=0.66, amp=1.5, gather=0.004); m, dd, o = wrist(J, s, 0.7); a_ = J[o - 1]; ad = J[o] - a_
        ringed(c, s, A_, 0.56, 0.66, 0.0035, PLUM); pipe(c, [J[o] + dd * t for t in (0.1, 0.104, 0.165, 0.169)], [0.041, 0.0475, 0.0425, 0.035], PLUM, o, seg=12, caps=(False, False), kind="cloth", crease=50); button(c, J[o] + dd * 0.135 + V([s, 0, 0.4]) * 0.0405, (s, 0, 0.4), 0.009, o, "#e8b24e")
        hands(c, s, "#e6c4aa", 1.02, glove=False, nails="#e8b8a8"); lg = 11 if s > 0 else 14
        st = lambda v: np.where((np.floor(v[:, 1] / 0.034) % 2 < 1)[:, None], hexc(PLUM), hexc(CREAM)); legs_(c, s, (0.075, 0.06, 0.05), "#4a2a48", seg=8, rows=5, to=0.7); boots(c, s, "#5a2f3c", 0.94, top=0.26, laces="#e8b24e", cuff="#e8b24e", cap="#7c4654")
    if s: watch(J[7] + (J[7] - J[6]) * -0.12 + V([0.042, 0, 0.012]), (1, 0.2, 0.35), 0.022, 6, (1.0, 3.0))
    return c


@person
def hollis():
    J = skel(1.98, sh=0.188, hip=0.092, leg=0.54, neck=0.08)
    c = Figure("hollis", J); k = 1.2; SEA, YEL, REF = "#1a4562", "#f0b62e", "#e9f3f0"; oil = cloth_tone(SEA, low=0.0, var=0.12, f=5); ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]
    f = looks.hollis(c); h, P = f.c, f.P
    # thick sweater under the oilskin
    knit_scarf(c, 0.082, "#e8dcc0", 0.026, wraps=2, y=0.012, seg=12)
    sx, wy = J[5][0], hy + 0.105
    prof = trunk(ny, sy, sx * 0.9, 0.165, 0.120, neck=0.074) + [(cy, 0.168, 0.134, 0.008), (my, 0.156, 0.126, 0.006), (wy - 0.02, 0.150, 0.122, 0.004), *pelvis(c, 0.095, 0.132)]
    T = np.linspace(-math.pi, math.pi, 16, endpoint=False); G = shell(None, prof, T, [ny + 0.01, sy - 0.03, cy, my, hy + 0.05, hy + 0.045, hy - 0.04, hy - 0.080, hy - 0.108]); BG, BT = np.concatenate([G, G[:, :1]], 1), np.append(T, math.pi); C = cloth_tone("#e8dcc0", low=0)(G.reshape(-1, 3)).reshape(G.shape); C[5:] = hexc("#3d4a52"); sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="knit", crease=80)
    # long oilskin: open below the belt, two bright bands round the skirts
    T = ring_t(20, (-0.05,)); hem = 0.4; ys = [ny + 0.012, sy + 0.048, sy + 0.02, sy - 0.03, sy - 0.1, cy - 0.03, wy + 0.05, wy + 0.01, wy - 0.03, hy - 0.04, hy - 0.2, hem + 0.165, hem + 0.161, hem + 0.119, hem + 0.115, hem + 0.004, hem]
    fo = lambda t, y, u: 0.010 * np.cos((t - math.pi) * 6) * ss(hy + 0.02, hem, y) + 0.0028 * np.sin(t * 11) * gauss(y, wy + 0.028, 0.03) - 0.05 * gauss(t, -0.05, 0.13) * ss(hy - 0.02, hem, y)
    G = shell(None, trunk(ny, sy, sx, 0.196, 0.142, neck=0.086) + [(cy, 0.194, 0.154, 0.006), (wy + 0.06, 0.172, 0.142, 0.006), (wy, 0.164, 0.136, 0.004), (wy - 0.06, 0.184, 0.152, 0.002), (hy - 0.12, 0.218, 0.180, 0), (hem, 0.262, 0.216, -0.010)], T, ys, disp_=fo); CG, CT = np.concatenate([G, G[:, :1]], 1), np.append(T, T[0] + TAU)
    C = gpaint(G, T, oil, (-0.05,)); C[12:14] = hexc(REF); ro = np.full(G.shape[:2], 0.42); sheet(c, G, C, "skirt0.75", closed=True, thick=0.009, inner="#7a5a2a", back=(-8, -1), kind="leather", rough=0.36, crease=76, wear=1.1)
    for i in range(4): q, N = on_grid(CG, CT, None, 0.05, cy - 0.055 - i * 0.056, 0.003); pipe(c, [q + V([-0.032, 0, 0]), q + V([0, 0, 0.006]), q + V([0.028, 0, 0])], [0.0045] * 2, "#d8c49a", "torso_noarm", seg=4, kind="cloth"); c.blob(ell(q + V([0.026, 0, 0.007]), (0.007, 0.018, 0.007)), 26, "#c98f4a", "torso_noarm" if i < 4 else "skirt0.75", vox=0.0065, kind="plain", rough=0.4, crease=110)
    belts(c, G, T, wy, "#4a2f1e", h=0.021, seg=20)
    # shoulder cape with a bright hem
    _, _, MA = mantle(c, None, [(-0.020, 0.104, 0.100, -0.008), (0.004, 0.166, 0.112, -0.012), (0.018, 0.216, 0.126, -0.010), (0.038, 0.264, 0.146, -0.007), (0.080, 0.292, 0.174, -0.001), (0.150, 0.332, 0.196, 0.003), (0.240, 0.382, 0.206, 0.004), (0.340, 0.420, 0.214, 0.002)], lambda t: 0.185 + 0.105 * abs(math.cos(t)) ** 1.6, cloth_tone("#256a8e", low=0, var=0.10, f=5), REF, gap=0.10, inner="#7a5a2a", thick=0.009, fold=0.007, band=0.036, kind="leather", rough=0.34, n=27, rows=7)
    fold_collar(c, ((0.102, -0.004, 0), (0.106, 0.048, 0), (0.113, 0.069, 0), (0.127, 0.068, 0.1), (0.143, 0.038, 0.6), (0.151, 0.008, 1), (0.152, 0.001, 1)), cloth_tone("#7a5a2a", low=0), gap=0.44, drop=0.03, n=13, edge=1.3, thick=0.009)
    # harness and the lamp frame on the left shoulder
    lp = V([0.222, ny + 0.155, -0.03]); BZ = "#d79a40"
    S = [MA(0.62, 0.275, 0.004), MA(0.68, 0.18, 0.006), MA(0.86, 0.075, 0.007), (V([0.158, ny - 0.002, 0.045]), V([0.1, 1, 0.5])), (V([0.160, ny + 0.004, -0.03]), V([0.1, 1, 0])), (V([0.148, ny - 0.012, -0.105]), V([0.1, 0.8, -0.8])), MA(2.5, 0.11, 0.007), MA(2.6, 0.27, 0.004)]; ribbon(c, [q for q, _ in S], 0.019, 0.007, "#4a2f1e", "torso_noarm", n=13, ref=[n_ for _, n_ in S]); q, N = MA(0.68, 0.18, 0.015); buckle(c, q, N, 0.050, 0.044, "torso_noarm")
    for z in (0.075, -0.135): pipe(c, [[0.168, ny - 0.03, z * 1.1], [0.2, ny + 0.02, z * 0.9], [lp[0], lp[1] - 0.085, lp[2] + z * 0.35]], [0.0115] * 2, BZ, "torso_noarm", seg=6, n=6, kind="metal", metal=0.75, rough=0.3)
    pipe(c, [[0.15, ny - 0.26, -0.235], [0.165, ny - 0.1, -0.215], [0.2, ny + 0.01, -0.13], [lp[0], lp[1] - 0.09, lp[2]]], [0.013] * 2, BZ, "torso_noarm", seg=6, n=8, kind="metal", metal=0.75, rough=0.3)
    c.lathe([(0.001, -0.1), (0.05, -0.098), (0.056, -0.088), (0.056, -0.07), (0.044, -0.062)], BZ, "torso_noarm", lp, seg=10, kind="metal", metal=0.75, rough=0.3, crease=40)
    lz = [(0.044, -0.066), (0.06, -0.052), (0.054, -0.046), (0.068, -0.03), (0.061, -0.024), (0.074, -0.006), (0.074, 0.006), (0.061, 0.024), (0.068, 0.03), (0.054, 0.046), (0.06, 0.052), (0.044, 0.066)]     # stepped glass, as in a lighthouse
    c.lathe(lz, lambda v: np.clip(hexc("#ffcb62") * (0.78 + 0.35 * gauss(v[:, 1], lp[1], 0.035))[:, None], 0, 1), "torso_noarm", lp, seg=12, kind="glass", emis=0.92, rough=0.08, crease=25); c.parts[-1]["keep"] = True
    c.lathe([(0.05, 0.06), (0.066, 0.068), (0.064, 0.08), (0.03, 0.104), (0.026, 0.12), (0.012, 0.126), (0.012, 0.14), (0.001, 0.145)], BZ, "torso_noarm", lp, seg=10, kind="metal", metal=0.75, rough=0.3, crease=40)
    for i in range(3): a = i * TAU / 3 + 0.9; e = V([math.sin(a), 0, math.cos(a)]); pipe(c, [lp + e * 0.052 + V([0, -0.075, 0]), lp + e * 0.085, lp + e * 0.06 + V([0, 0.072, 0])], [0.006] * 2, BZ, "torso_noarm", seg=4, n=5, kind="metal", metal=0.75, rough=0.3)
    # coil of line and a brass horn at the belt
    o = V([-0.198, hy + 0.01, 0.075]); pipe(c, [o + V([0.01, 0.06, -0.01]), o + V([0, 0.0, 0]), o + V([-0.012, -0.055, 0.025]), o + V([-0.02, -0.1, 0.06]), o + V([-0.023, -0.118, 0.078])], [0.011, 0.012, 0.017, 0.031, 0.05], "#e0a850", (0, 14), seg=9, kind="metal", metal=0.75, rough=0.27, caps=(True, False), crease=60); jingle(c, o + V([0.02, 0.055, 0.03]), 0.03, (0, 14))
    for s in (1, -1):
        A_ = arms(c, s, (0.078, 0.069, 0.055), oil, to=0.84, kind="leather", rough=0.36); cf = cuffs(c, s, 0.056, cloth_tone("#7a5a2a", low=0), l=0.060, to=0.93, flare=1.18, seg=12); ringed(c, s, A_, 1.40, 1.55, 0.0035, REF, kind="plain", rough=0.35)
        hands(c, s, "#5b3a28", 1.22, trim="#8a6a3a"); legs_(c, s, (0.095, 0.072, 0.06), cloth_tone("#3d4a52"), to=0.4); boots(c, s, "#d9a326", 1.18, top=0.47, laces=None, cuff="#f6ead0", cap="#c98f1c", sole="#3a3330", welt="#f6ead0")
    return c


@person
def vesper():
    J = skel(1.84, sh=0.172, hip=0.088, leg=0.545, neck=0.088)
    c = Figure("vesper", J); k = 1.16; NIGHT, VIO, GLD, IVO = "#2b3272", "#7a3fb0", "#f0c25a", "#f4eefc"; ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]
    nt = lambda v: hexc(NIGHT) * (0.88 + 0.24 * vnoise(v, 7, 1))[:, None]
    f = looks.vesper(c); h, P = f.c, f.P
    # waistcoat in ivory and violet stripes, a frilled front, a collar
    sx, wy = J[5][0], hy + 0.105
    prof = trunk(ny, sy, sx * 0.9, 0.146, 0.106, neck=0.060) + [(cy, 0.146, 0.118, 0.008), (wy + 0.07, 0.122, 0.104, 0.007), (wy, 0.113, 0.097, 0.005), (wy - 0.04, 0.124, 0.106, 0.003), *pelvis(c, 0.084, 0.104, top=-0.005)]
    T = np.linspace(-math.pi, math.pi, 28, endpoint=False); G = shell(None, prof, T, [ny + 0.01, sy, cy + 0.01, wy + 0.06, wy, wy - 0.020, wy - 0.024, hy - 0.035, hy - 0.058, hy - 0.080, hy - 0.098, hy - 0.108]); BG, BT = np.concatenate([G, G[:, :1]], 1), np.append(T, math.pi); C = np.tile(np.where((np.arange(28) % 2)[:, None], hexc("#8d5cc8"), hexc("#dccdf0"))[None], (12, 1, 1)) * (0.94 + 0.1 * vnoise(G.reshape(-1, 3), 20, 1)).reshape(12, 28, 1); C[6:] = hexc("#241f4a"); C[5] = hexc(GLD) * 0.9; sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="cloth", crease=80, rough=0.55)
    for i in range(3): R = [[V([x * w_ * (1 + 0.12 * (j % 2) * u), sy + 0.045 - i * 0.052 - u * 0.062 - 0.012 * abs(x), 0.118 + 0.022 * u + 0.012 * u * (1 if j % 2 else -1) - 0.03 * x * x + 0.006 * i]) for j, x in enumerate(np.linspace(-1, 1, 11))] for u, w_ in ((0, 0.034), (0.5, 0.055), (1.0, 0.066))]; sheet(c, R, IVO, "torso_noarm", thick=0.003, back=(0, -1), kind="cloth", crease=70, ref=[0, sy, 0], wear=0.8)
    pipe(c, [J[3] + V([math.sin(a) * 0.072, 0.02 - 0.008 * math.cos(a), math.cos(a) * 0.069 + 0.004]) for a in np.linspace(0, TAU, 12)], [(0.01, 0.03)] * 2, IVO, (2, 3), seg=6, ref=(0, 1, 0), caps=(False, False), kind="cloth"); star(c, J[3] + V([0, -0.012, 0.1]), (0, 0.15, 1), 0.034, GLD, 2, kind="metal", metal=0.6, rough=0.25, h=0.28); c.blob(ell(J[3] + V([0, -0.012, 0.11]), 0.011), 30, "#7be0ff", 2, vox=0.006, emis=0.5, kind="glass", rough=0.08, crease=120)
    for i in range(3): q, N = on_grid(BG, BT, None, 0.0, cy - 0.080 - i * 0.045, 0.002); button(c, q, N, 0.0105, "torso_noarm", GLD)
    # tailcoat. The left tail falls to the ankle, the right is cut at the hip
    rr = curve([(ny + 0.002, 0.086, 0.088, -0.008, 0.74), (sy + 0.052, sx * 0.72, 0.082, -0.012, 0.66), (sy + 0.030, sx * 0.90, 0.106, -0.010, 0.62), (sy - 0.012, sx * 0.99, 0.128, -0.005, 0.64), (sy - 0.09, 0.176, 0.142, 0, 0.70), (cy - 0.04, 0.164, 0.140, 0.0, 0.84), (wy + 0.04, 0.140, 0.122, 0.002, 0.98), (wy - 0.02, 0.138, 0.121, 0.0, 1.04), (hy - 0.12, 0.196, 0.172, -0.012, 1.02), (hy - 0.38, 0.26, 0.23, -0.04, 1.05), (hy - 0.62, 0.3, 0.27, -0.06, 1.1), (hy - 0.82, 0.32, 0.292, -0.075, 1.2)], 20); V_ = np.sort(np.concatenate([np.linspace(0, 1, 23), [0.012, 0.988]])); n = 25; G = []
    for i, (y, rx, rz, zo, g) in enumerate(rr):
        a = g + (TAU - 2 * g) * V_; lng = 1 - ss(0.32, 0.66, V_) ; y_ = np.minimum(np.full(n, y) + 0 * a, 9); drop = (hy + 0.02) - y
        if drop > 0: y_ = (hy + 0.02) - drop * (0.3 + 0.7 * lng)
        u = np.clip((hy + 0.05 - y_) / 0.85, 0, 1); q = np.sin(a * 7 + 0.4); r_ = 1 + 0.085 * u * np.sign(q) * np.abs(q) ** 0.8 + 0.012 * np.sin(np.abs(a - math.pi) * 6 + y * 42) * gauss(y, sy - 0.12, 0.1)
        k_ = np.interp(y_, rr[::-1, 0], rr[::-1, 1]), np.interp(y_, rr[::-1, 0], rr[::-1, 2]), np.interp(y_, rr[::-1, 0], rr[::-1, 3]); s_, c_ = np.sin(a), np.cos(a); p_ = 2 / 2.1; G.append(np.stack([np.sign(s_) * np.abs(s_) ** p_ * k_[0] * r_, y_ - 0.07 * u * gauss(V_, 0.12, 0.1), np.sign(c_) * np.abs(c_) ** p_ * k_[1] * r_ + k_[2]], 1))
    G = np.array(G); G = np.concatenate([G[:-2], G[-2:-1] * 0.14 + G[-1:] * 0.86, G[-2:-1] * 0.10 + G[-1:] * 0.90, G[-1:]]); C = nt(G.reshape(-1, 3)).reshape(G.shape); C[-2:] = hexc(GLD) * 0.9; C[:, 0] = C[:, -1] = hexc(GLD) * 0.9; C[-3] *= 0.8; C[:, 1] *= 0.9; C[:, -2] *= 0.9
    for e in (8, 16): C[:11, e] *= 0.75
    sheet(c, G, np.clip(C, 0, 1), "skirt0.62", thick=0.01, inner=VIO, back=(0, 6, 11, 14, 17, 19, 20), kind="cloth", crease=75, rough=0.5, wear=0.8); CG = G; NN = gnormals(G, False); mm = G.mean(1, keepdims=True); NN = NN if (NN * (G - mm)).sum() > 0 else -NN
    for i, j, r in ((i_ + 4, j_, r_) for i_, j_, r_ in ((9, 2, 0.02), (11, 4, 0.026), (13, 2, 0.022), (14, 6, 0.03), (10, 7, 0.018), (12, 9, 0.026), (14, 11, 0.02), (11, 13, 0.018), (13, 13, 0.024), (9, 11, 0.018), (12, 1, 0.014), (10, 21, 0.018), (13, 22, 0.018), (12, 19, 0.018))):    # stars in the lining
        e = (G[i, j] + G[i - 1, j + 1]) / 2; nn = -NN[i, j]; star(c, e + nn * 0.0165, nn, r, "#ffdf7a", "skirt0.62", turn=i * 0.4, emis=0.55, kind="plain")
    for i, j, r in ((i_ + (4 if i_ > 7 else 1), j_, r_) for i_, j_, r_ in ((9, 5, 0.012), (12, 7, 0.016), (13, 4, 0.012), (14, 9, 0.014), (11, 10, 0.012), (10, 14, 0.012), (8, 16, 0.01), (13, 12, 0.012), (4, 12, 0.012), (3, 15, 0.01), (5, 14, 0.009))): star(c, G[i, j] + NN[i, j] * 0.004, NN[i, j], r, "#cdbcff", "skirt0.62", k=0.32, pts=4, turn=i, emis=0.4, kind="plain")
    for s in (1, -1):    # peaked lapels edged in gold
        j0 = 0 if s > 0 else n - 1; R = []
        for q in range(8):
            u = q / 7; i = u * 9.0 + 0.9; a = int(i); b = i - a; e = G[a, j0] * (1 - b) + G[a + 1, j0] * b; o = G[a, j0 + s * 3] * (1 - b) + G[a + 1, j0 + s * 3] * b; d = o - e; d[1] = 0; d /= np.linalg.norm(d); w = np.interp(u, [0, 0.16, 0.22, 0.34, 0.7, 1], [0.04, 0.05, 0.096, 0.07, 0.04, 0.004]); nn = V([-d[2], 0, d[0]]); nn = nn if nn[2] > 0 else -nn
            R.append([e - d * 0.012 + nn * 0.002, e - d * 0.006 + nn * 0.012, e + d * w * 0.5 + nn * 0.014, e + d * w * 0.9 + nn * 0.011 + V([0, 0.03 * (0.2 < u < 0.3), 0]), e + d * w + nn * 0.009 + V([0, 0.036 * (0.2 < u < 0.3), 0])])
        C = np.tile(hexc(VIO), (8, 5, 1)) * np.array([0.7, 1.3, 1.0, 0.8, 1])[None, :, None]; C[:, 4] = hexc(GLD); sheet(c, R, C, "torso_noarm", thick=0.006, back=(0, 3, -1), ref=[0, cy, -0.1], wear=0, kind="cloth", rough=0.3, crease=70)
        q = V(G[10, j0 + s * 1]) + NN[10, j0 + s] * 0.006; button(c, q, NN[10, j0 + s], 0.014, "torso_noarm", GLD, 7)
    pipe(c, [G[10, 1] + NN[10, 1] * 0.012, V([0.05, wy - 0.022, 0.122]), V([-0.03, wy - 0.018, 0.122]), G[10, -2] + NN[10, -2] * 0.012], [0.004] * 2, lambda v: np.clip(hexc(GLD) * (0.72 + 0.4 * (np.arange(len(v)) // 4 % 2))[:, None], 0, 1), "torso_noarm", seg=4, n=10, kind="metal", metal=0.7, rough=0.3)
    fold_collar(c, ((0.09, 0.0, 0), (0.098, 0.06, 0), (0.107, 0.1, 0), (0.115, 0.104, 0), (0.124, 0.09, 0.15), (0.131, 0.04, 0.6), (0.134, 0.0, 1)), nt, gap=0.72, drop=0.03, n=13, edge=1.1)
    for s in (1, -1):
        a = J[5 if s > 0 else 8]; arms(c, s, (0.068, 0.057, 0.046), nt, to=0.05, rough=0.5); o = 6 if s > 0 else 9; e, w_ = J[o], J[o + 1]; dd = w_ - e
        if s > 0:     # one stiff shoulder, stepped and edged
            for t, r_ in ((0.0, 0.080), (0.038, 0.076)): q = a + V([0.012 + t * 0.60, 0.032 - t, 0]); M = rotm(0, 0, -34); A = np.linspace(0, TAU, 14, endpoint=False); sheet(c, [[q + M @ V([math.sin(b) * r_ * m, y, math.cos(b) * r_ * m * 1.02]) for b in A] for m, y in ((1.0, 0.0), (1.05, 0.003), (1.04, 0.01), (0.7, 0.034), (0.2, 0.042))], np.repeat(np.array([hexc(GLD) * 0.8, hexc(GLD), hexc(GLD), hexc(NIGHT) * 1.15, hexc(NIGHT) * 1.3]), 14, 0), (2, 5), closed=True, caps=(False, True), ref=q - V([0, 0.06, 0]), wear=0, kind="cloth", rough=0.45, crease=50)
        # long gloves past the elbow, with a pointed top
        A = np.linspace(0, TAU, 12, endpoint=False); a0 = J[o - 1]; ad = e - a0; pp = np.array([a0 + ad * 0.7, a0 + ad * 0.71, a0 + ad * 0.86, e, e + dd * 0.18, e + dd * 0.5, e + dd * 0.8, e + dd * 1.02]); rad = np.array([0.0545, 0.0620, 0.0565, 0.0525, 0.0470, 0.0420, 0.0350, 0.0335]); x_, z_, _ = path_frames(pp); wr = 0.003 * np.sin(np.arange(8) * 2.2)[:, None]
        R = pp[:, None] + x_[:, None] * (np.sin(A)[None] * (rad[:, None] + wr))[..., None] + z_[:, None] * (np.cos(A)[None] * (rad[:, None] + wr))[..., None]; R[:2] -= (ad * 0.13)[None, None] * (0.5 + 0.5 * np.sin(A) * s)[None, :, None] ** 2; C = np.tile(hexc(IVO), (8, 12, 1)); C[:2] = hexc(GLD); sheet(c, R, C, "armL" if s > 0 else "armR", closed=True, thick=0.006, inner=0.6, back=(0, 2), kind="cloth", rough=0.45, crease=70, wear=0.8)
        for i in range(4): u_ = 0.36 + i * 0.14; q = e + dd * u_; ou = V([s, 0, 0.5]); ou -= dd * (ou @ dd) / (dd @ dd); ou /= np.linalg.norm(ou); button(c, q + ou * np.interp(u_, [0.18, 0.5, 0.8], [0.048, 0.043, 0.036]), ou, 0.0065, o, GLD, 6)
        hands(c, s, IVO, 1.04, trim=GLD)
        L = cloth_tone("#241f4a", low=0.0); legs_(c, s, (0.084, 0.062, 0.050), L, to=0.60, amp=0.8, press=0.003)
        lg = 11 if s > 0 else 14; a, kn, ft = J[lg], J[lg + 1], J[lg + 2]; ax_ = lambda t: kn + ((a - kn) * t if t > 0 else (kn - ft) * t); ribbon(c, [ax_(t) + V([s * r_, 0, 0.004]) for t, r_ in ((0.85, 0.0725), (0.45, 0.0665), (0.12, 0.0555), (-0.2, 0.0525), (-0.42, 0.0495))], 0.01, 0.003, GLD, "legL" if s > 0 else "legR", ref=[[s, 0, 0]] * 5, kind="cloth")
        boots(c, s, "#1d1838", 1.04, top=0.33, w=0.9, laces=None, cuff=GLD, cap="#f4eefc", straps=(), sole="#0f0c1c", welt=GLD); star(c, ft + V([s * 0.044, 0.13, -0.0]), (s, 0, 0.12), 0.024, GLD, (lg + 1, lg + 2), kind="metal", metal=0.5, rough=0.3)
    # a fan of cards at the left cuff
    e, w_ = J[6], J[7]; dd = (w_ - e) / np.linalg.norm(w_ - e); ou = V([1, 0, -0.1]); ou -= dd * (ou @ dd); ou /= np.linalg.norm(ou); fw = np.cross(dd, ou); fw = fw if fw[2] > 0 else -fw; o = e + (w_ - e) * 0.83 + ou * 0.040
    pipe(c, [e + (w_ - e) * t for t in (0.74, 0.76, 0.88, 0.9)], [0.038, 0.044, 0.041, 0.034], GLD, 6, seg=11, caps=(False, False), kind="metal", metal=0.6, rough=0.3, crease=40)
    for i in range(5):
        b = -0.95 + i * 0.475; u = -dd * math.cos(b) + fw * math.sin(b); sd = np.cross(ou, u); z = ou * (0.004 + 0.005 * i); q = lambda x, y, l=0.0: o + z + sd * x + u * y + ou * l
        c.add([q(-0.029, 0.0), q(0.029, 0.0), q(0.029, 0.098), q(-0.029, 0.098)], [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], "#fffaf0", 6, crease=10, rough=0.6, emis=0.12)
        for sg in (1, -1): c.add([q(0, 0.072, sg * 0.0012), q(0.013, 0.053, sg * 0.0012), q(0, 0.034, sg * 0.0012), q(-0.013, 0.053, sg * 0.0012)], [(0, 1, 2), (0, 2, 3)] if sg * ((np.cross(sd, u)) @ ou) < 0 else [(2, 1, 0), (3, 2, 0)], ["#c22a55", "#3346b8", "#7a3fb0"][i % 3], 6, crease=10, rough=0.6)
    return c


@person
def cass():
    J = skel(1.68, sh=0.192, hip=0.108, neck=0.076)
    c = Figure("cass", J); k = 1.2; MINT, ORG, WHT, YEL = "#3fae95", "#f0762c", "#f4eedd", "#f6c63e"; mint, wht = cloth_tone(MINT, low=0.3, var=0.09), cloth_tone(WHT, low=0); ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]
    f = looks.cass(c); h, P = f.c, f.P
    # racing overalls: white yoke, orange and white rings, a number on the chest
    w, d = 0.184, 0.124; sx, wy = J[5][0], hy + 0.090; prof = trunk(ny, sy, sx, w, d, neck=0.072) + [(cy - 0.03, 0.178, 0.132, 0.010), (wy + 0.05, 0.158, 0.123, 0.007), (wy, 0.149, 0.117, 0.005), (wy - 0.04, 0.162, 0.126, 0.004), *pelvis(c, 0.098, 0.116, top=0.0)]
    T = ring_t(13, (0.0,)); fo = lambda t, y, u: 0.0035 * np.sin(t * 10 + 1.6 * np.sin(y * 34)) * gauss(y, wy + 0.035, 0.03)
    ys = [ny + 0.012, ny - 0.004, sy + 0.05, sy + 0.028, sy - 0.01, sy - 0.05, sy - 0.074, sy - 0.078, sy - 0.099, sy - 0.103, cy - 0.02, wy + 0.08, wy + 0.045, wy + 0.015, wy - 0.02, hy + 0.005, hy - 0.035, hy - 0.058, hy - 0.080, hy - 0.098, hy - 0.108]; G = shell(None, prof, T, ys, disp_=fo); BG, BT = np.concatenate([G, G[:, :1]], 1), np.append(T, T[0] + TAU)
    C = gpaint(G, T, mint, ()); C[:7] = wht(G[:7].reshape(-1, 3)).reshape(G[:7].shape); C[7:9] = hexc(ORG); sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="cloth", crease=80)
    piped(c, BG, BT, [(0, sy + 0.03), (0, sy - 0.06), (0, cy - 0.05), (0, wy + 0.03)], 0.0036, "#d8dde0", "torso_noarm", kind="metal", metal=0.6, rough=0.3, n=12)      # the zip
    for s in (1, -1):      # stripes from the arm to the hip
        laid(c, BG, BT, [(sy - 0.125, s * 1.36, s * 1.76), (cy - 0.03, s * 1.38, s * 1.76), (wy + 0.03, s * 1.38, s * 1.78)], WHT, "torso_noarm", lift=0.0035, thick=0.003, n=4, m=6)
    c.box(on_grid(BG, BT, None, 0, sy - 0.012, 0.008)[0], [0.012, 0.03, 0.006], GOLD, "torso_noarm", kind="metal", metal=0.7, rough=0.3, bevel=0)
    fold_collar(c, ((0.083, 0.0, 0), (0.088, 0.040, 0), (0.097, 0.045, 0.1), (0.117, 0.016, 0.75), (0.123, -0.005, 1)), cloth_tone(ORG, low=0), gap=0.36, drop=0.042, n=13, edge=1.1)
    wa = lambda t: t - TAU if t > BT[-1] else t
    def disc(t, y, r, col, lift, bd="torso_noarm", n=14):
        o, N = on_grid(BG, BT, None, t, y); q = [on_grid(BG, BT, None, wa(t + math.sin(a) * r / 0.17), y + math.cos(a) * r, lift)[0] for a in np.linspace(0, TAU, n, endpoint=False)]; v = np.vstack([o + N * (lift + 0.002), q]); Fc = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]; nn = np.cross(v[Fc[0][1]] - v[0], v[Fc[0][2]] - v[0]); c.add(v, Fc if nn @ N > 0 else [t_[::-1] for t_ in Fc], col, bd, kind="cloth", crease=60, rough=0.8); c.parts[-1]["keep"] = True
        return o, N
    # the number eight in the round patch, front and back
    for t, y, r in ((-0.52, cy - 0.055, 0.046), (math.pi - 1e-3, cy + 0.0, 0.082)):
        disc(t, y, r * 1.12, ORG, 0.006); disc(t, y, r, "#fffaf0", 0.009)
        for q, m in ((0.3, 0.27), (-0.28, 0.33)): pts = [on_grid(BG, BT, None, wa(t + math.sin(a) * r * m / 0.17), y + r * q + math.cos(a) * r * m, 0.013)[0] for a in np.linspace(0, TAU, 9)]; pipe(c, pts, [r * 0.085] * 2, "#26262c", "torso_noarm", seg=4, n=11, caps=(False, False), kind="cloth")
    # belt of springs and wheels
    belts(c, G, T, wy, "#4a2f22", h=0.021, seg=20, bw=0.052)
    bx = lambda t, y, o: V([math.sin(t) * (0.162 + o), y, math.cos(t) * (0.128 + o) + 0.006])
    # a wrench in a loop
    a = bx(2.35, wy + 0.02, 0.03); b = a + V([0.02, -0.21, -0.012]); pipe(c, [a, b], [(0.011, 0.007)] * 2, "#9aa4a8", 0, seg=6, kind="metal", metal=0.75, rough=0.3)
    for p_, sg in ((a, 1), (b, -1)):
        for q in (1, -1): pipe(c, [p_, p_ + V([q * 0.016, sg * 0.014, 0]), p_ + V([q * 0.012, sg * 0.038, 0])], [0.01, 0.01, 0.007], "#aab4b8", 0, seg=5, kind="metal", metal=0.75, rough=0.3)
    for s in (1, -1):
        o = 6 if s > 0 else 9; a0, e, w_ = J[o - 1], J[o], J[o + 1]; ad, dd = e - a0, w_ - e
        A_ = arms(c, s, (0.080, 0.070, 0.056), mint, to=0.88 if s < 0 else 0.5)
        for t0, t1, col in ((0.34, 0.52, WHT), (0.55, 0.62, ORG)): ringed(c, s, A_, t0, t1, 0.0032, col)
        lg = 11 if s > 0 else 14; a, kn, ft = J[lg], J[lg + 1], J[lg + 2]
        legs_(c, s, (0.098, 0.074, 0.064), mint, to=0.42, amp=1.0, seg=9)
        for wd_, col, z_ in ((0.0165, WHT, 0.0), (0.0050, ORG, 0.026)): ribbon(c, [q + V([s * r_, 0, z_]) for q, r_ in ((a + V([0, -0.035, 0]), 0.0835), (a + (kn - a) * 0.3, 0.0835), (a + (kn - a) * 0.62, 0.0738), (a + (kn - a) * 0.9, 0.0655), (kn + (ft - kn) * 0.15, 0.0625), (kn + (ft - kn) * 0.40, 0.0600))], wd_, 0.0028, col, "legL" if s > 0 else "legR", n=8, ref=[[s, 0, z_ * 14]] * 6, kind="cloth", edge=0.95)
        boots(c, s, "#7a3b28", 1.18, top=0.345, laces=YEL, cap="#c9ced0", cuff=ORG, welt=YEL, straps=(0.225,), shaft=1.09)
        if s < 0: cuffs(c, s, 0.054, cloth_tone(ORG, low=0), l=0.05, to=0.94, flare=1.10, seg=12); hands(c, s, "#6a4630", 1.22, trim=YEL)
        else:     # the mechanical arm: plates, a dial, two pistons, brass fingers
            BZ, ST = "#e0a040", "#8f9aa0"; pipe(c, [e + dd * t for t in (0.12, 0.13, 0.2, 0.24, 0.5, 0.84, 0.9, 1.0)], [0.058, 0.074, 0.074, 0.065, 0.064, 0.056, 0.061, 0.046], lambda v: np.clip(hexc(BZ) * (0.86 + 0.26 * vnoise(v, 22, 3))[:, None], 0, 1), o, seg=12, caps=(False, False), kind="metal", metal=0.72, rough=0.32, crease=38); c.parts[-1]["keep"] = True
            for t in (0.36, 0.66): pipe(c, [e + dd * (t - 0.035), e + dd * (t - 0.03), e + dd * (t + 0.03), e + dd * (t + 0.035)], [0.060, 0.072, 0.070, 0.059], ST, o, seg=12, caps=(False, False), kind="metal", metal=0.75, rough=0.3, crease=38)
            x_, z_, dn = path_frames(np.array([e, w_])); u_ = dn[0]
            for q in (0.9, -0.9, 2.4): n_ = x_[0] * math.sin(q) + z_[0] * math.cos(q); pipe(c, [e + dd * 0.17 + n_ * 0.080, e + dd * 0.52 + n_ * 0.080, e + dd * 0.525 + n_ * 0.080, e + dd * 0.93 + n_ * 0.069], [0.0115, 0.0115, 0.006, 0.006], lambda v: np.where((((v - e) @ u_) / np.linalg.norm(dd) < 0.523)[:, None], hexc("#d8402c"), hexc("#dfe6e8")), o, seg=6, kind="metal", metal=0.6, rough=0.25, crease=45)
            n_ = x_[0] * 0.95 + z_[0] * 0.3; n_ /= np.linalg.norm(n_); q = e + dd * 0.5 + n_ * 0.067; cog(c, q, n_, 0.042, 0.013, o, 10, "#c9ced0", up=tuple(-u_)); c.lathe([(0.001, 0.012), (0.016, 0.011), (0.02, 0.0)], "#7be8b0", o, q + n_ * 0.01, (0, 0, -math.degrees(math.atan2(n_[0], n_[1]))), 9, emis=0.8, kind="glass", rough=0.1)
            k0 = len(c.parts); Q = hands(c, s, BZ, 1.36, trim=ST)
            for p in c.parts[k0:]: p["m"][:, 1] = 0.7; p["m"][:, 0] = 0.32; p["m"][:, 4] = KIND["metal"] / 255
            f_ = V([0, 0, 1.0]) - u_ * u_[2]; f_ /= np.linalg.norm(f_); inn = np.cross(u_, f_); inn = -inn if inn[0] > 0 else inn
            for i in range(4): q = Q(0.083, 0.0322 - i * 0.0214, -0.034); button(c, q, -inn, 0.0155, o + 1, ST, 6)
    # an oil can on the back of the belt and braces crossed behind
    return c


def tin_dog():
    """a wind-up tin dog: smooth pressed panels with rolled seams, round lens eyes, a key in its back"""
    J = np.array([[0, .3, -.15], [0, .315, -.03], [0, .315, .1], [0, .36, .17], [0, .43, .225], [.07, .25, .11], [.074, .15, .1], [.076, .04, .12], [-.07, .25, .11], [-.074, .15, .1], [-.076, .04, .12], [.068, .26, -.15], [.074, .15, -.13], [.076, .04, -.165], [-.068, .26, -.15], [-.074, .15, -.13], [-.076, .04, -.165]], float)
    c = Char("button", J); RD, BZ, ST, CR = "#d8432e", "#e3a645", "#aeb8bc", "#fff3d6"; m = dict(kind="metal", metal=0.5, rough=0.26)

    def tin(rings, col, b, seg=20, p=2.5, rows=12, crease=75, caps=(True, True), arc=None, grow=0.0, **kw):
        """a pressed shell along z through (z, y, half width, half height) sections"""
        R = curve(rings, rows); t = np.linspace(0, TAU, seg, endpoint=False) if arc is None else np.linspace(arc[0], arc[1], seg); s_, c_ = np.sin(t), np.cos(t); s_ = np.sign(s_) * np.abs(s_) ** (2 / p); c_ = np.sign(c_) * np.abs(c_) ** (2 / p)
        G = np.array([np.stack([s_ * max(rx, 0.001) * (1 + grow / 0.09), y + c_ * max(ry, 0.001) * (1 + grow / 0.09), np.full(seg, z)], 1) for z, y, rx, ry in R]); sheet(c, G, col, b, closed=arc is None, caps=caps if arc is None else (False, False), wear=0, crease=crease, hd=1, ref=None if arc is None else [0, float(R[:, 1].mean()), float(R[:, 0].mean())], **{**m, **kw}); return G
    def band(rings, z, w, h, col, b, seg=20, p=2.5):     # a rolled strip round a shell
        R = curve(rings, 60); q = [np.interp(z, R[:, 0], R[:, i]) for i in (1, 2, 3)]; tin([(z - w, q[0], q[1], q[2]), (z, q[0], q[1] + h, q[2] + h), (z + w, q[0], q[1], q[2])], col, b, seg=seg, p=p, rows=3, crease=60, caps=(False, False))
    # body: one smooth barrel, a pale belly plate, two brass bands
    BD = [(-.226, .300, .020, .022), (-.215, .301, .058, .062), (-.185, .302, .080, .086), (-.120, .303, .087, .093), (-.030, .305, .086, .091), (.060, .310, .089, .095), (.120, .315, .085, .091), (.158, .319, .064, .070), (.174, .321, .026, .030)]
    tin(BD, RD, (0, 1, 2), seg=16, rows=11, p=2.15); tin(BD[2:-2], CR, (0, 1, 2), seg=6, rows=5, p=2.15, arc=(math.pi - 0.82, math.pi + 0.82), grow=0.0024)
    for z in (-.150, .078): band(BD, z, .011, .0045, BZ, (0, 1, 2), seg=16, p=2.15)
    for z in (-.150, .078):
        for a in (-0.9, 0.9): R = curve(BD, 60); rx, ry = (np.interp(z, R[:, 0], R[:, i]) for i in (2, 3)); y = np.interp(z, R[:, 0], R[:, 1]); button(c, [math.sin(a) * (rx + .0035), y + math.cos(a) * (ry + .0035), z], (math.sin(a), math.cos(a), 0), .0060, (0, 1, 2), ST, 8)
    # neck of rings
    for i in range(3): u = i / 2; q = V([0, .338 + .066 * u, .136 + .066 * u]); d = V([0, .045, .045]) * .20; pipe(c, [q - d, q - d * .6, q + d * .6, q + d], [.043, .0515 - .003 * i, .0515 - .003 * i, .043], ST, (2, 3, 4), seg=10, caps=(False, False), crease=60, **m)
    # head: a round box that narrows to the brow, a long soft muzzle, a jaw on a hinge
    HD_ = [(.150, .447, .030, .026), (.158, .448, .056, .048), (.180, .450, .073, .063), (.215, .452, .078, .067), (.250, .451, .074, .063), (.280, .447, .062, .052), (.298, .443, .044, .036)]; MZ = [(.262, .431, .040, .030), (.290, .432, .0475, .0345), (.325, .429, .0465, .0325), (.352, .427, .042, .030), (.370, .427, .031, .023), (.377, .427, .014, .011)]
    tin(HD_, RD, 4, rows=9, p=2.6, seg=16); tin(MZ, CR, 4, seg=16, rows=8, p=2.4)
    tin([(.225, .404, .030, .008), (.245, .401, .042, .012), (.300, .398, .042, .0125), (.335, .397, .037, .0115), (.352, .397, .024, .008)], BZ, 4, seg=12, rows=6, p=2.6)
    c.blob(ell([0, .4455, .3735], (.0155, .0115, .0105)), 40, "#26242a", 4, vox=.0042, kind="glass", rough=.12, crease=120)
    pipe(c, [V([x, .4135 - .004 * math.cos(x * 60), .372 - 9 * x * x]) for x in np.linspace(-.024, .024, 7)], [.0014] * 2, "#7a5a3a", 4, seg=3, n=5, crease=100)
    for s in (1, -1):
        button(c, [s * .0765, .410, .238], (s, 0, .1), .0085, 4, ST, 10)       # the hinge
        # eyes: a brass rim, a bright iris, a deep pupil and a spark of light
        e = V([s * .0400, .4745, .2835]); nn = V([s * .34, .20, 1.0]); nn /= np.linalg.norm(nn); M = frame_to(nn); A = np.linspace(0, TAU, 16, endpoint=False); ring = lambda r, h: [e + M @ V([math.sin(a) * r, math.cos(a) * r, h]) for a in A]
        sheet(c, [ring(.0250, -.012), ring(.0265, .002), ring(.0238, .0068), ring(.0212, .0050)], BZ, 4, closed=True, wear=0, crease=60, ref=e - nn * .02, hd=1, **m)
        dome = lambda r, h=0: .0045 + .0068 * (1 - (r / .0215) ** 2) + h; lens = dict(closed=True, wear=0, crease=120, ref=e - nn * .03, hd=1, kind="glass", rough=.10, emis=.30)      # each color is a piece of its own, so that its edge stays clean when the dog is thinned for the street
        sheet(c, [ring(r, dome(r)) for r in (.0214, .0178)], "#1d3a30", 4, **lens); g_ = hexc("#4fd596"); C = np.array([[np.clip(g_ * k_ * (1 - .12 * math.cos(a)), 0, 1) for a in A] for k_ in (.98, 1.12)]); sheet(c, [ring(r, dome(r, .0005)) for r in (.0194, .0100)], C, 4, **lens); sheet(c, [ring(r, dome(r, .0010)) for r in (.0110, .0050)], "#121018", 4, caps=(False, True), **lens)
        for x, y, r in ((-.0058, .0066, .0032), (.0050, -.0058, .0016)): o = e + M @ V([x, y, dome(math.hypot(x, y)) + .0006]); vs = np.vstack([o + nn * .0004, [o + M @ V([math.sin(a) * r, math.cos(a) * r, 0]) for a in A[::2]]]); k = len(vs) - 1; F_ = [(0, 1 + (i + 1) % k, 1 + i) for i in range(k)]; q = np.cross(vs[F_[0][1]] - vs[0], vs[F_[0][2]] - vs[0]); c.add(vs, F_ if q @ nn > 0 else [t[::-1] for t in F_], "#fffaf0", 4, emis=.95, crease=180, rough=.2)
        # ears: pressed leaves with a rolled edge, one up and one folded
        L = [(.000, .026, 0), (.022, .031, -.003), (.048, .029, -.007), (.074, .021, -.012), (.089, .015, -.014), (.096, .010, -.016)] if s > 0 else [(.000, .026, 0), (.022, .031, -.002), (.043, .031, .004), (.054, .029, .020), (.048, .024, .040), (.032, .015, .052), (.024, .007, .057)]
        K = curve(L, 9); U_ = np.linspace(-1, 1, 4); E = np.array([[V([s * (.044 + .16 * min(y, .06)) + q * w * .62, .503 + y - .004 * q * q, .205 + z - .008 * (1 - q * q) + q * s * -.004]) for q in U_] for y, w, z in K]); sheet(c, E, BZ, 4, thick=.0040, inner=.95, back=(0, 2, 4, 6, -1), ref=V([0, .52, .5]), wear=0, crease=75, hd=1, **m)
        for o, z0 in ((5 if s > 0 else 8, 1), (11 if s > 0 else 14, 0)):     # legs: a domed disc at the hip, two tapered tubes, a rubber paw
            a, kn, ft = J[o], J[o + 1], J[o + 2]; c.lathe([(.001, .0225), (.020, .0200), (.033, .0125), (.038, .000), (.036, -.012)], RD, o, a + V([s * .020, .004, 0]), (0, 0, -90 * s), 12, crease=75, **m); c.lathe([(.001, .0065), (.0115, .000)], BZ, o, a + V([s * .0415, .004, 0]), (0, 0, -90 * s), 8, crease=50, **m)
            pipe(c, [a + V([s * .010, -.006, 0]), a * .5 + kn * .5 + V([s * .004, 0, 0]), kn], [.024, .021, .0165], RD, o, seg=8, n=3, crease=80, **m); pipe(c, [kn, kn * .5 + ft * .5, ft + V([0, .004, 0])], [.0150, .0125, .0135], ST, (o + 1, o + 2), seg=8, n=3, crease=80, **m); c.blob(ell(kn, .0200), 24, BZ, o + 1, vox=.0090, crease=100, **m)
            k0 = len(c.parts); tin([(ft[2] - .034, .017, .010, .010), (ft[2] - .026, .021, .022, .018), (ft[2] - .004, .024, .0265, .0225), (ft[2] + .022, .021, .0285, .0195), (ft[2] + .040, .017, .024, .0150), (ft[2] + .048, .015, .011, .0085)], "#34323a", o + 2, seg=9, rows=5, p=2.4, kind="plain", metal=0, rough=.55)
            for p_ in c.parts[k0:]: p_["v"][:, 0] += ft[0]; p_["v"][:, 1] = np.maximum(p_["v"][:, 1], .0005)
    # tail: a spring with a bobble. The key turns the works
    spring(c, [0, .352, -.205], [0, .478, -.285], .013, 6, 0, w=.0036, col=ST, seg=3, n=31); c.blob(ell([0, .489, -.292], .0215), 60, RD, 0, vox=.0068, crease=110, **m)
    pipe(c, [V([0, .394, -.035]), V([0, .404, -.035]), V([0, .405, -.035]), V([0, .455, -.035])], [.021, .018, .0085, .0085], BZ, 1, seg=9, crease=50, **m)
    for p in c.parts:
        if (p["W"][:, 4] > .9).all(): p["v"] = V([0, .405, .2]) + (p["v"] - V([0, .405, .2])) * 1.22      # big head, small dog
    for s in (1, -1): pipe(c, [V([s * (.036 - .032 * math.cos(a)), .485 + .031 * math.sin(a), -.035]) for a in np.linspace(0, TAU, 14)], [(.0080, .0065)] * 2, BZ, 1, seg=5, n=13, caps=(False, False), crease=100, **m)
    pipe(c, [V([math.sin(a) * .061, .372 + math.cos(a) * .047, .158 - math.cos(a) * .03]) for a in np.linspace(0, TAU, 21)], [(.0125, .0065)] * 2, "#3a6fc0", (3,), seg=5, n=17, caps=(False, False), kind="leather", rough=.5, crease=70); jingle(c, [0, .296, .206], .026, 3, seg=9)
    return c


def shade_dog(col, k=1.0): return np.clip(hexc(col) * k, 0, 1)


BUILD["button"] = tin_dog
