"""The Hushed that turn up further down the map: waxer, bellwether, tether, kettle, stilt, moth, halves (and the two it leaves), snuffer."""
from cast_hushed import *  # noqa
from cast_hushed import LO, GLOW, DARK, Dead, grime, folds, fit, settle, put, bump, pallor, onto, neckhead
from cast import person, skel, tone

FLAME = "#ffb03a"


# ------------------------------------------------------------------ shared tools
def flame(c, p, bind, s=1.0):
    """a candle flame: pale at the foot, orange at the tip"""
    p = V(p, float); col = lambda v: hexc("#fff0b0") * (1 - ss(0.0, 0.085 * s, v[:, 1] - p[1])[:, None]) + hexc("#ff7a1c") * ss(0.0, 0.085 * s, v[:, 1] - p[1])[:, None]
    c.tube([p, p + V([0, 0.03, 0]) * s, p + V([0, 0.068, 0]) * s, p + V([0.006, 0.11, 0]) * s], [0.006 * s, 0.021 * s, 0.013 * s, 0.001], col, bind, seg=5, emis=1.0, wash=0, lo=0, crease=80)
    c.low.append(lambda q: q.tube([p, p + V([0, 0.036, 0]) * s, p + V([0, 0.115, 0]) * s], [0.01 * s, 0.026 * s, 0.001], col, bind, seg=3, cap=(False, False), emis=1.0, wash=0, crease=80))


def candle(c, p, h, r, bind, lean=(0, 0), col="#f3e3b4", s=1.0):
    p = V(p, float); t = p + V([lean[0], h, lean[1]])
    c.tube([p - V([0, 0.02, 0]), p + (t - p) * 0.5, t, t - V([0, 0.006, 0])], [r * 1.25, r, r * 1.06, r * 0.4], tone(col, 0.16, 40), bind, seg=7, rough=0.35, wash=0, lo=0, emis=0.08)
    c.low.append(lambda q: q.tube([p, t], [r * 1.2, r * 1.05], col, bind, seg=4, cap=(False, True), wash=0, emis=0.08))
    flame(c, t, bind, s)


def clip_part(p, side, x0=0.0):
    """keeps what lies on one side of the middle, cut clean"""
    v, f = p["v"], p["f"]; d = (v[:, 0] - x0) * side; keep = [[v[i], p["c"][i], p["m"][i], p["W"][i], (p["n"] if p.get("n") is not None else v)[i]] for i in range(len(v))]; cut = {}; F = []

    def at(a, b):
        k = (min(a, b), max(a, b))
        if k not in cut: a, b = k; t = d[a] / (d[a] - d[b]); cut[k] = len(keep); keep.append([x + (y - x) * t for x, y in zip(keep[a], keep[b])])
        return cut[k]
    for t in f.tolist():
        q = []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            if d[a] >= 0: q.append(a)
            if (d[a] >= 0) != (d[b] >= 0): q.append(at(a, b))
        F += [(q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1)]
    if not F: return None
    F = np.array(F); X = np.array([k[0] for k in keep]); F = F[np.linalg.norm(np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]), axis=1) > 1e-8]
    if not len(F): return None
    u, inv = np.unique(F, return_inverse=True); K = [np.array([keep[i][j] for i in u]) for j in range(5)]; q = dict(p, v=K[0], f=inv.reshape(-1, 3), c=K[1], m=K[2], W=K[3]); q["n"] = K[4] if p.get("n") is not None else None; q.pop("_bvh", None)
    return q


def sided(c, side, fn):
    """what fn puts on the body, only on its left (1) or right (-1) half"""
    n, m = len(c.parts), len(c.low); fn(); c.parts[n:] = [q for q in (clip_part(p, side) for p in c.parts[n:]) if q]; L = c.low[m:]

    def few(q):
        k = len(q.parts)
        for g in L: g(q)
        q.parts[k:] = [y for y in (clip_part(p, side) for p in q.parts[k:]) if y]
    c.low[m:] = [few]


def fur(col, var=0.4, f=34, seed=0): return lambda v: hexc(col) * (1 - var / 2 + var * vnoise(v, f, seed))[:, None]


def copper(v, seed=0, a="#c06a34", patina=0.62):
    """beaten copper, green where rain has run down it"""
    c = hexc(a) * (0.90 + 0.18 * vnoise(v, 6, seed))[:, None]; t = (ss(patina, patina + 0.30, vnoise(v * V([1, 0.3, 1]), 9, 5 + seed)) * 0.75)[:, None]
    return c * (1 - t) + hexc("#6fa58c") * t


def curve3(p, n):
    from cast import curve
    return curve(p, n)


def held(c, side):
    """palm, the way the forearm points and the way the palm faces"""
    o = 7 if side > 0 else 10; w, e = c.J[o], c.J[o - 1]; d = (w - e) / np.linalg.norm(w - e); f = V([0, 0, 1.0]) - d * d[2]; f /= np.linalg.norm(f)
    return w + d * 0.085 + f * 0.012, d, f, o


# ------------------------------------------------------------------ the cast
@person
def waxer():
    """The chandler: tallow poured over head and shoulders and left to set, ears sealed, stubs still burning"""
    c = Dead("waxer", skel(1.72, sh=0.19)); J = c.J; SK = "#ecdfbd"; hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 1.2, gape=0.6, jaw=0.98, w=1.0, sad=1.3, nose=1.0, eyes=FLAME, eye=1.15, seed=21, spot="#d3b06c", nk=1.1, gaunt=0.5, pale=0.2, tris=800, lo=110, ears=0.0)
    def wax(v, sd=0):
        t = ss(0.1, 0.9, vnoise(v * V([1, 0.35, 1]), 9, 3 + sd))[:, None]; b = ss(0.55, 0.0, v[:, 1])[:, None]
        return (hexc("#e3a226") * (1 - t) + hexc("#fbe08a") * t) * (1 - 0.35 * b)
    W = dict(rough=0.24, emis=0.13, wash=0.55)
    # the hood it has become: thick over the ears, open at the face, strings of it across the brow
    hd = U(ell((0, 0.036, -0.012), (0.106, 0.112, 0.118)), mirror(ell((0.088, -0.02, -0.004), (0.036, 0.066, 0.052))), mirror(cone((0.09, -0.04, 0.03), (0.074, -0.16, 0.04), 0.024, 0.013)), mirror(cone((0.098, -0.03, -0.01), (0.1, -0.22, 0.0), 0.028, 0.018)), cone((0, 0.02, -0.1), (0, -0.2, -0.1), 0.06, 0.07), k=0.024)
    hd = sub(hd, ell((0, -0.028, 0.105), (0.069, 0.082, 0.07)), ell((0, -0.12, 0.09), (0.06, 0.07, 0.07)), k=0.012)
    hd = U(hd, cone((0.05, 0.075, 0.088), (0.056, 0.02, 0.099), 0.013, 0.0085), cone((-0.012, 0.085, 0.1), (-0.014, 0.036, 0.114), 0.013, 0.008), cone((-0.056, 0.07, 0.082), (-0.062, -0.052, 0.085), 0.013, 0.009), cone((0.0, 0.03, 0.112), (0.002, -0.036, 0.13), 0.004, 0.007), k=0.012)
    c.sculpt(put(hd, h, 1.2), 620, wax, lambda v: neckhead(c, v, h, 1.2, h[1] - 0.12), vox=0.0095, lo=110, **W); c.parts[-1]["keep"] = True
    # the mantle, poured from the shoulders and hung in runs of every length
    ms = [ell([0, sy + 0.022, -0.008], [0.225, 0.075, 0.125]), ell([0, sy - 0.05, 0.0], [0.225, 0.1, 0.15]), mirror(ell([J[5][0] + 0.015, sy - 0.005, 0], [0.085, 0.075, 0.095]))]; tips = []
    for i in range(19):
        a = i / 19 * 2 * math.pi + 0.1; L = (0.5, 0.24, 0.72, 0.34, 0.16, 0.44, 0.22, 0.6, 0.3, 0.52, 0.2, 0.64, 0.36, 0.18, 0.5, 0.26, 0.4, 0.66, 0.3)[i] * (0.62 if abs(math.sin(a)) > 0.8 else 1); r = 0.026 + 0.017 * ((i * 7) % 5) / 4
        p = V([math.sin(a) * 0.2, sy - 0.07, math.cos(a) * 0.135]); q = V([math.sin(a) * (0.182 + 0.05 * L), sy - 0.09 - L, math.cos(a) * (0.132 + 0.06 * L)]); m = (p + q) / 2 + V([math.sin(a) * 0.006, 0, math.cos(a) * 0.012])
        ms += [cone(p, m, r * 1.5, r), cone(m, q, r, r * 0.72), ell(q, (r * 1.05, r * 1.4, r * 1.05))]; tips.append((p, m, q, r))
    for i in range(11): a = -1.15 + i * 0.23 + 0.05 * math.sin(i * 5); y0, l = sy + 0.045, 0.20 + 0.10 * ((i * 5) % 4) / 3; ms.append(cone([math.sin(a) * 0.185, y0, 0.110 * math.cos(a) - 0.002], [math.sin(a) * 0.225, y0 - l, 0.158 * math.cos(a) + 0.002], 0.010, 0.017))
    c.sculpt(U(*ms, k=0.022), 1200, wax, "skirt0.35", vox=0.0165, lo=0, **W)
    def few(q):
        f = U(*ms[:3], k=0.04); v, t = nets(f, 0.045); v, t = thin(v, t, 90); q.add(v, t, wax, "torso", crease=80, **dict(W, wash=0))
        for p, m, e, r in tips[::1]:
            if (p[1] - e[1]) > 0.27: q.tube([p, m, e], [r * 1.7, r * 1.35, r * 0.9], wax, "skirt0.35", seg=3, cap=(False, True), crease=80, **dict(W, wash=0))
    c.low.append(few)
    # a sexton's brown gown under it
    gw = lambda v: hexc("#6a4530") * (0.90 + 0.16 * vnoise(v, 5, 4))[:, None] * (1 - 0.35 * ss(0.5, 0.1, v[:, 1]))[:, None]
    garment(c, [(sy - 0.02, 0.17, 0.1), (cy, 0.178, 0.124), (hy + 0.13, 0.165, 0.12), (hy - 0.02, 0.186, 0.146), (hy - 0.2, 0.218, 0.18), (hy - 0.4, 0.245, 0.21), (0.3, 0.256, 0.222)], gw, "skirt0.8", 24, 13, folds(7, 0.016, hy, 0.4, 0.003, 3), rag=0.1, ragn=3.5, kind="plain", lo=110, seed=7, holes=[(30, hy - 0.28, 0.05, 0.1)])
    c.loft([([0, hy + 0.09, 0], 0.172, 0.13), ([0, hy + 0.085, 0], 0.18, 0.138), ([0, hy + 0.05, 0], 0.182, 0.14), ([0, hy + 0.045, 0], 0.174, 0.132)], "#c9b98c", "torso", seg=16, cap=(False, False), kind="knit", lo=0, crease=50)
    for s in (1, -1):
        arm(c, s, (0.076, 0.066, 0.07), gw, 0.72, rag=0.06, flare=1.25, lo=34, tint=0, kind="plain", seed=s + 4, seg=9); limb(c, s, SK, (0.042, 0.032, 0.036, 0.024), 70, 0, to=0.85); paw(c, s, SK, 1.24, tris=230, claw=0.5, curl=0.5, seed=22 + s, nails="#d9a23a", lo=30)
        a, e, w = J[5 if s > 0 else 8], J[6 if s > 0 else 9], J[7 if s > 0 else 10]; F = w - e; g = [cone(e + F * 0.62, w + F * 0.1, 0.04, 0.036)]
        for i in range(5): t = 0.66 + 0.11 * i; q = e + F * t + V([0, -0.02, 0.02 * (i % 2)]); g.append(cone(q, q - V([0, 0.07 + 0.05 * (i * 3 % 4) / 3, 0]), 0.018, 0.009))
        c.sculpt(U(*g, k=0.02), 150, wax, "armL" if s > 0 else "armR", vox=0.0105, lo=20, **W); shank(c, s, SK, (0.06, 0.05, 0.048, 0.034), 70, 16, top=0.7, seed=22 + s, foot=False); shoe(c, s, "#4a3527", 1.08, tris=130, lo=24)
    # stubs stuck where the wax was soft
    for x, y, z, hh, r in ((-0.03, 0.142, -0.02, 0.085, 0.02), (0.048, 0.128, -0.0, 0.05, 0.022), (-0.075, 0.108, -0.055, 0.04, 0.019)): candle(c, P(x, y, z), hh, r, 4, (x * 0.12, -0.004))
    candle(c, [J[5][0] + 0.02, sy + 0.068, 0.0], 0.085, 0.025, "torso", (0.012, 0)); candle(c, [J[5][0] - 0.075, sy + 0.075, -0.035], 0.045, 0.022, "torso"); candle(c, [-J[5][0] - 0.03, sy + 0.064, -0.01], 0.055, 0.026, "torso", (-0.012, 0.0))
    return fit(c, 4860)


@person
def wether():
    """The bellwether: a drum major under an ox yoke, a cracked bell on its chest, red ribbons for the rest to follow"""
    c = Dead("wether", skel(2.02, sh=0.2, leg=0.51, neck=0.1)); J = c.J; SK = "#c8cfc6"; hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 1.2, gape=0.8, jaw=0.92, w=0.96, sad=-1.1, nose=1.3, seed=25, spot="#7d6678", nk=0.95, gaunt=1.2, tris=900, lo=110, ears=0, eye=1.25, eyes="#ff8a2a")
    RED = lambda v: hexc("#b3202a") * (0.90 + 0.16 * vnoise(v, 5, 3))[:, None] * (1 - 0.45 * ss(0.7, 0.2, v[:, 1]))[:, None]
    # fleece pulled up like a wig, and a pair of ram's horns
    fl = U(ell((0, 0.05, -0.03), (0.1, 0.095, 0.1)), mirror(ell((0.075, -0.02, -0.03), (0.045, 0.07, 0.06))), ell((0, -0.05, -0.085), (0.08, 0.09, 0.05)), k=0.03); fl = sub(fl, ell((0, -0.03, 0.1), (0.075, 0.115, 0.075)), k=0.01); fl = disp(fl, lambda q: 0.0075 * np.sin(q[:, 0] * 88) * np.sin(q[:, 1] * 88 + 1) * np.sin(q[:, 2] * 88 + 2))
    c.sculpt(put(fl, h, 1.2), 340, "#ddd0b0", 4, vox=0.010, kind="fur", lo=0, wash=0.8); fq = put(sub(U(ell((0, 0.05, -0.03), (0.102, 0.097, 0.102)), mirror(ell((0.075, -0.02, -0.03), (0.047, 0.07, 0.06))), ell((0, -0.05, -0.085), (0.08, 0.09, 0.05)), k=0.03), ell((0, -0.03, 0.1), (0.075, 0.115, 0.075)), k=0.01), h, 1.2)
    def fleece(q): v, f = nets(fq, 0.022); v, f = thin(v, f, 64); q.add(v, f, "#ddd0b0", 4, kind="fur", crease=100, wash=0, field=fq)
    c.low.append(fleece); c.parts[-1]["dense"] = lambda v: np.zeros(len(v))
    for s in (1, -1):
        pts, ra = [], []
        for i in range(12): t = i / 11; a = 1.9 - 4.7 * t; R_ = 0.115 * (1 - 0.42 * t); pts.append(P(s * (0.075 + 0.095 * t), 0.02 + math.sin(a) * R_, -0.055 + math.cos(a) * R_)); ra.append(0.036 * (1 - 0.82 * t) * 1.15)
        hc = lambda v: hexc("#cbb58a") * (0.62 + 0.5 * vnoise(v, 60, 5))[:, None]
        n_ = 27; X = path(pts, n_); u_ = np.linspace(0, 1, n_); r_ = np.interp(u_, np.linspace(0, 1, 12), ra); gx, gz, _ = path_frames(X, (s, 0, 0)); T = np.linspace(0, 2 * math.pi, 7, endpoint=False); rg = np.arange(n_) % 2 * 1.0; G = X[:, None] + (np.sin(T)[None] * (r_ * (0.90 + 0.13 * rg))[:, None])[..., None] * gx[:, None] + (np.cos(T)[None] * (r_ * (1.06 + 0.13 * rg))[:, None])[..., None] * gz[:, None]
        grid(c, G, (hexc("#cbb58a") * (0.52 + 0.50 * rg)[:, None] * np.linspace(0.82, 1.12, n_)[:, None])[:, None].repeat(7, 1).reshape(-1, 3), 4, closed=True, caps=(True, True), rough=0.45, crease=70, kind="plain"); c.parts[-1]["keep"] = True; c.parts[-1]["dense"] = lambda v: np.zeros(len(v))
        c.low.append(lambda q, pts=pts, ra=ra: q.tube([pts[i] for i in (0, 3, 6, 9, 11)], [ra[i] * 1.1 for i in (0, 3, 6, 9, 11)], hc, 4, seg=4, cap=(False, True), wash=0))
    # a parade coat with long tails, frogging down the front
    fr = RED; GOLD = "#d8a24a"
    garment(c, [(ny + 0.01, 0.074, 0.066), (sy + 0.05, 0.142, 0.09), (sy + 0.004, 0.196, 0.112), (sy - 0.09, 0.2, 0.138), (cy - 0.02, 0.19, 0.136), (hy + 0.12, 0.158, 0.118), (hy + 0.03, 0.18, 0.14), (hy - 0.12, 0.216, 0.176), (hy - 0.34, 0.26, 0.22), (hy - 0.52, 0.29, 0.25)], fr, "skirt0.8", 26, 16, folds(7, 0.02, hy + 0.04, hy - 0.45, 0.004, 3), rag=0.2, ragn=2.5, kind="plain", lo=170, seed=3, slit=(-2.6, 2.6, hy - 0.02), top=True, rough=0.8)
    B0 = settle(c, len(c.parts) - 1, 560)
    girdle(c, B0, hy + 0.08, -180, 180, 0.030, "#e8dcc0", 28, lift=0.008, kind="plain", lo=30); c.box(onto(c, B0, 0, hy + 0.08, 0.014), [0.070, 0.066, 0.010], GOLD, "torso", bevel=0.004, metal=0.4, rough=0.35, kind="metal", lo=0)
    stand(c, ny + 0.004, 0.072, 0.067, 0.052, "#a81e28", open_=0.14, flare=1.10, trim=GOLD, lean=0.004)
    for i in range(5):  # frogging: a gold cord from a button to a button, a knot between
        yy = sy - 0.005 - i * 0.052; hw = 0.112 - 0.010 * i
        if yy < cy + 0.06 and yy > cy - 0.10 and False: continue
        L = [onto(c, B0, x, yy + 0.010 * math.cos(x / hw * 3.1), 0.006) for x in np.linspace(-hw, hw, 6)]; Char.tube(c, L, [0.0062] * 6, GOLD, "torso", seg=4, metal=0.3, rough=0.4, kind="plain", wash=0, lo=0, crease=90)
        for g in (1, -1): bulb(c, onto(c, B0, g * hw, yy - 0.010, 0.004), 0.011, "#e0b050", "torso", (g * 0.5, 0, 1), emis=0.0, seg=7, lo=0, kind="metal", rough=0.3, metal=0.5)
    for s in (1, -1):  # epaulettes: a padded board, and a fringe that hangs all round it
        q = V([s * (J[5][0] + 0.012), sy + 0.040, 0]); M = rotm(0, 0, -15 * s); n_ = 20; T = np.linspace(0, 2 * math.pi, n_, endpoint=False); al = np.arange(n_) % 2; G = []; C = []
        for r_, y_, k_ in ((0.001, 0.026, 1.15), (0.060, 0.020, 1.15), (0.082, 0.000, 1.0), (0.079, -0.007, 0.55)): G.append(q + np.stack([np.sin(T) * r_, np.full(n_, y_), np.cos(T) * r_ * 1.02], 1) @ M.T); C.append(np.tile(hexc(GOLD) * k_, (n_, 1)))
        for r_, y_, k_ in ((0.082, -0.012, 0.9), (0.087, -0.066, 1.15)): G.append(q + np.stack([np.sin(T) * r_ * (1 - 0.06 * al), y_ - 0.010 * al * (y_ < -0.05), np.cos(T) * r_ * (1 - 0.06 * al)], 1) @ M.T); C.append(hexc(GOLD)[None] * (k_ * np.where(al, 0.55, 1.1))[:, None])
        grid(c, G, np.clip(np.concatenate(C), 0, 1), 5 if s > 0 else 8, closed=True, metal=0.3, rough=0.42, kind="plain", crease=45, lo=26, ref=q - V([0, 0.03, 0]))
    # the yoke: a bowed beam behind the neck, iron at its ends
    wood = lambda v: hexc("#a8733c") * (0.80 + 0.30 * vnoise(v * V([0.12, 1, 1]), 34, 6))[:, None]
    yk = [V([x, sy + 0.13 + 0.07 * abs(x) - 0.06 * math.cos(x * 5.2), -0.085 + 0.02 * abs(x)]) for x in np.linspace(-0.66, 0.66, 9)]
    c.tube(yk, [(0.035, 0.03), (0.047, 0.036), (0.05, 0.04), (0.057, 0.045), (0.06, 0.048), (0.057, 0.045), (0.05, 0.04), (0.047, 0.036), (0.035, 0.03)], wood, 2, seg=6, ref=(0, 1, 0), rough=0.7, lo=0); c.low.append(lambda q: q.tube([yk[i] for i in (0, 2, 4, 6, 8)], [0.05, 0.052, 0.058, 0.052, 0.05], wood, 2, seg=4, ref=(0, 1, 0), wash=0))
    for s in (1, -1):
        for x in (0.3, 0.6): c.tube([V([s * (x - 0.022), 0, 0]) + np.array([0, np.interp(x, [0, 0.66], [sy + 0.075, sy + 0.18]), -0.075]), V([s * (x + 0.022), 0, 0]) + np.array([0, np.interp(x, [0, 0.66], [sy + 0.08, sy + 0.185]), -0.072])], [0.056, 0.056], "#3a3a40", 2, seg=8, metal=0.6, rough=0.4, kind="metal", lo=0)
        c.tube([V([s * 0.1, sy + 0.075, -0.05]), V([s * 0.105, sy + 0.03, 0.06]), V([s * 0.085, sy - 0.05, 0.145]), V([s * 0.03, cy + 0.075, 0.17])], [0.011] * 4, "#5b5148", 2, seg=5, metal=0.6, rough=0.45, kind="metal", lo=12, wash=0)
        # ribbons, long, in two reds with a pale one among them
        for i, (x, l, k, tw) in enumerate(((0.63, 0.86, "#e0282c", 0.05), (0.56, 0.62, "#f2ead2", -0.06), (0.49, 0.74, "#c01c26", 0.04), (0.38, 0.5, "#e0282c", -0.03))):
            p = V([s * x, np.interp(x, [0, 0.66], [sy + 0.075, sy + 0.185]) - 0.02, -0.07]); L_ = [p, p + V([s * 0.02, -l * 0.3, 0.03 + tw]), p + V([-s * 0.012, -l * 0.62, -0.03 - tw]), p + V([s * 0.03, -l, 0.02 + tw])]
            band(c, L_, [0.030, 0.036, 0.037, 0.034, 0.030], k, (2, 5 if s > 0 else 8), (0.55 * s, 0, 1), twist=(70, -95, 110, -60)[i] * s, n=9, cols=2, curl=0.12, cut=0.035, kind="plain", rough=0.45)
            if i != 3: c.low.append(lambda q, L_=L_, k=k: q.tube([L_[0], L_[2], L_[3]], [(0.045, 0.006), (0.05, 0.006), (0.03, 0.005)], k, 2, seg=3, cap=(False, False), ref=(0.5 * s, 0, 1), wash=0, crease=40))
    # the bell itself, split from lip to shoulder and dead
    bz = cy - 0.045; R_ = 0.175; bp = V([0, bz - 0.09, 0.19 + 0.035])
    br = lambda v: np.where((np.abs(v[:, 0] - 0.05 - 0.02 * np.sin((v[:, 1] - bz) * 70)) < 0.009 + 0.05 * np.maximum(0, bz - 0.02 - v[:, 1]))[:, None] & (v[:, 2] > bp[2])[:, None], hexc("#120c08"), hexc("#d18a30") * (0.90 + 0.18 * vnoise(v, 7, 3))[:, None] * 1.0)
    c.lathe([(a * R_, b * R_) for a, b in ((0.001, 1.28), (0.18, 1.25), (0.22, 1.06), (0.5, 0.96), (0.64, 0.7), (0.7, 0.42), (0.76, 0.2), (1.0, -0.02), (1.0, -0.08), (0.88, -0.06), (0.6, 0.2), (0.001, 0.75))], br, 2, bp, (-7, 0, 0), 22, rough=0.3, metal=0.55, crease=60, kind="metal", emis=0.1, lo=0, wash=0.3)
    c.low.append(lambda q: q.lathe([(a * R_, b * R_) for a, b in ((0.05, 1.28), (0.5, 0.98), (0.7, 0.4), (1.02, -0.05), (0.5, 0.0))], br, 2, bp, (-7, 0, 0), 9, rough=0.35, metal=0.4, crease=60, kind="metal", emis=0.14, wash=0))
    c.box(bp + V([0, R_ * 1.3, 0]), [0.09, 0.05, 0.03], "#4a4038", 2, (0, 0, 0), 0.008, metal=0.5, rough=0.4, lo=0, kind="metal"); c.sculpt(ell(bp + V([0.01, -0.035, 0]), (0.034, 0.045, 0.034)), 40, "#4a3a2a", 2, vox=0.014, metal=0.6, rough=0.4, lo=0)
    for s in (1, -1):
        arm(c, s, (0.074, 0.062, 0.056), RED, 0.9, lo=34, tint=0, kind="plain", seed=s + 6, flare=1.12, fold=0.08); a, w = J[6 if s > 0 else 9], J[7 if s > 0 else 10]; c.tube([a + (w - a) * t for t in (0.7, 0.72, 0.93, 0.95)], [0.056, 0.066, 0.07, 0.06], "#d8a24a", 6 if s > 0 else 9, seg=10, kind="plain", metal=0.3, rough=0.5, lo=0, crease=50)
        paw(c, s, SK, 1.24, tris=230, claw=0.6, curl=0.6, seed=25 + s, glove="#e6dcc4", lo=30); trouser(c, s, (0.09, 0.068, 0.06), lambda v: np.where((np.abs(v[:, 2]) < 0.02)[:, None], hexc("#d8a24a"), hexc("#ddd2b8") * (0.7 + 0.4 * vnoise(v, 12, 2))[:, None]), 0.66, seed=s + 5, lo=36); shoe(c, s, "#241c1a", 1.14, top=0.3, tris=170, lo=30)
    return fit(c, 4980)


@person
def tether():
    """The lineman: a reel of tram cable on its back, arms pulled long by the work, a hook at the end of the line"""
    c = Dead("tether", skel(1.84, sh=0.195, up=0.37, fo=0.4, leg=0.49, ang=26)); J = c.J; SK = "#c2c8bd"; hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 1.18, gape=0.75, jaw=1.12, w=0.97, sad=-0.6, nose=1.3, eyes=None, seed=31, spot="#736a80", nk=0.95, gaunt=1.2, tris=760, lo=100, ears=0, stubble="#4a4038")
    # leather flying cap and two round lenses
    lt = lambda v: hexc("#7a4a2a") * (0.88 + 0.20 * vnoise(v, 7, 3))[:, None]
    cap = U(ell((0, 0.031, -0.012), (0.0965, 0.1035, 0.1105)), ell((0, 0.054, 0.030), (0.070, 0.058, 0.0655)), mirror(cone((0.09, 0.0, -0.005), (0.075, -0.11, 0.02), 0.018, 0.013)), k=0.02); cap = sub(cap, ell((0, -0.038, 0.105), (0.074, 0.088, 0.080)), k=0.006); c.sculpt(put(cap, h, 1.18), 340, lt, 4, vox=0.0095, kind="leather", lo=44, rough=0.5); c.parts[-1]["keep"] = True
    for x in (): c.tube([P(x * (1 - 0.25 * abs(t)), 0.030 + 0.104 * math.cos(t), -0.010 + 0.112 * math.sin(t)) for t in np.linspace(-1.5, 0.95, 9)], [(0.0028, 0.0022)] * 9, "#4a2c1a", 4, seg=4, lo=0, wash=0)
    for g in (1, -1):
        e = P(g * 0.036, 0.012, 0.088); c.lathe([(0.03, 0), (0.037, 0.004), (0.037, 0.022), (0.03, 0.026)], "#b98f45", 4, e, (90, 0, 0), 12, metal=0.6, rough=0.35, kind="metal", lo=0, wash=0); eyeball(c, e + V([0, 0, -0.004]), np.eye(3), 0.0315, GLOW, look=0.52, power=0.7)
        c.low.append(lambda q, e=e: q.tube([e, e + V([0, 0, 0.03])], [0.036, 0.029], GLOW, 4, seg=5, cap=(False, True), emis=0.85, wash=0))
    c.tube([P(0.1 * math.sin(a), 0.018, -0.008 + 0.114 * math.cos(a)) for a in np.linspace(0.45, 5.83, 10)], [(0.004, 0.014)] * 10, "#3a2a20", 4, seg=4, ref=(0, 1, 0), lo=0, wash=0)
    # blue work overalls with one strap gone, a pale undershirt
    ov = lambda v: (hexc("#2f5f8a") * (0.88 + 0.2 * vnoise(v, 5, 4))[:, None]) * (1 - 0.4 * ss(0.6, 0.1, v[:, 1]))[:, None]
    sh = grime("#d3cdb8", 12, y0=1.1, stains=[([0.08, cy, 0.12], 0.07, "#4a3a30")])
    garment(c, [(ny + 0.008, 0.074, 0.066), (sy + 0.048, 0.134, 0.086), (sy + 0.002, 0.19, 0.106), (sy - 0.09, 0.19, 0.13), (cy - 0.03, 0.17, 0.122), (hy + 0.12, 0.146, 0.112)], sh, "torso", 20, 9, folds(4, 0.007, cy, hy, 0.005, 2), lo=90, seed=5, tint=0.3)
    garment(c, [(cy + 0.03, 0.182, 0.136), (cy - 0.05, 0.176, 0.134), (hy + 0.12, 0.158, 0.124), (hy + 0.03, 0.168, 0.13), (hy - 0.08, 0.176, 0.136), (hy - 0.13, 0.14, 0.11)], ov, "torso", 20, 8, lambda t, y: 0.004 + folds(4, 0.007, cy, hy, 0.005, 2)(t, y), lo=80, kind="plain", top=True, seed=2); B0 = settle(c, len(c.parts) - 1, 260)
    # harness: two straps over the shoulders, a wide belt with rings
    for s in (1, -1): c.tube([V([s * 0.1, hy + 0.1, 0.128]), V([s * 0.115, cy + 0.02, 0.15]), V([s * 0.115, sy - 0.02, 0.128]), V([s * 0.115, sy + 0.062, 0.02]), V([s * 0.11, sy + 0.0, -0.11]), V([s * 0.09, cy, -0.145])], [(0.024, 0.007)] * 6, lt, "torso_noarm", seg=4, ref=(0, 0.3, 1), kind="leather", rough=0.5, lo=16, wash=0)
    c.loft([([0, hy + 0.075, 0], 0.172, 0.136), ([0, hy + 0.07, 0], 0.184, 0.148), ([0, hy + 0.005, 0], 0.19, 0.152), ([0, hy, 0], 0.178, 0.14)], lt, "torso", seg=16, cap=(False, False), kind="leather", lo=30, crease=50)
    for a in (-0.9, 0.0, 0.9): p = V([math.sin(a) * 0.195, hy + 0.035, math.cos(a) * 0.158]); c.tube([p + V([math.cos(t) * 0.028, math.sin(t) * 0.028, 0.004]) for t in np.linspace(0, 6.283, 8)], [0.006] * 8, "#b9bcb4", "torso", seg=4, cap=(False, False), metal=0.7, rough=0.3, kind="metal", lo=0, wash=0)
    # the reel: two plank discs on a bar, wound with orange cable
    CB = lambda v: hexc("#e06a1e") * (0.80 + 0.28 * vee(v[:, 0] * 165))[:, None]; ctr = V([0, cy + 0.03, -0.32])
    c.lathe([(0.206 + 0.006 * math.cos(i * math.pi), -0.19 + 0.38 * i / 20) for i in range(21)], CB, 2, ctr, (0, 0, 90), 14, rough=0.45, lo=0, crease=90, wash=0, kind="leather"); c.parts[-1]["keep"] = True; c.low.append(lambda q: q.lathe([(0.21, -0.18), (0.215, 0.0), (0.21, 0.18)], "#d8661e", 2, ctr, (0, 0, 90), 9, wash=0))
    pl = lambda v: hexc("#b08a54") * (0.80 + 0.28 * vnoise(v * V([1, 0.2, 1]), 26, 5))[:, None]
    for s in (1, -1):
        c.lathe([(0.001, -0.016), (0.285, -0.016), (0.293, -0.006), (0.293, 0.01), (0.285, 0.018), (0.001, 0.018)], pl, 2, ctr + V([s * 0.2, 0, 0]), (0, 0, 90), 18, rough=0.75, lo=0, crease=50, wash=0); c.low.append(lambda q, s=s: q.lathe([(0.001, -0.02), (0.29, -0.02), (0.29, 0.02), (0.001, 0.02)], pl, 2, ctr + V([s * 0.2, 0, 0]), (0, 0, 90), 9, crease=50, wash=0))
        c.lathe([(0.05, 0.0), (0.045, 0.02), (0.001, 0.024)], "#55585c", 2, ctr + V([s * 0.218, 0, 0]), (0, 0, -90 * s), 8, metal=0.6, rough=0.4, kind="metal", lo=0, wash=0)
        c.tube([V([s * 0.11, hy + 0.05, -0.13]), V([s * 0.13, cy - 0.12, -0.2]), ctr + V([s * 0.14, 0, 0.0])], [0.014, 0.014, 0.016], "#55585c", 2, seg=5, metal=0.5, rough=0.45, kind="metal", lo=0)
    # the line runs over the right shoulder to the hand; the slack hangs in loops
    q, d, f, o = held(c, -1); k = "#e8772a"
    c.tube([ctr + V([-0.1, 0.21, 0.02]), V([-0.13, sy + 0.12, -0.1]), V([J[8][0] + 0.05, sy + 0.07, 0.03])], [0.017] * 3, k, 2, seg=5, lo=8, wash=0); a, e, w = J[8], J[9], J[10]
    c.tube([a + V([0.05, 0.07, 0.03]), a + (e - a) * 0.4 + V([-0.03, 0.03, 0.06]), e + V([-0.03, 0.0, 0.055]), e + (w - e) * 0.5 + V([-0.03, 0, 0.055]), q], [0.016] * 5, k, "armR", seg=5, lo=12, wash=0)
    for i in range(3):  # a coil on the left arm
        R_ = 0.13 + 0.016 * i; m, dd, ff, oo = held(c, 1); cc_ = m + V([0.0 + 0.018 * (i - 1), -R_ + 0.01, 0.01 * i]); c.tube([cc_ + V([math.sin(t) * 0.02 * (i - 1), math.cos(t) * R_, math.sin(t) * R_ * 0.8]) for t in np.linspace(0, 6.283, 13)], [0.0155] * 13, k if i != 1 else "#c4581a", oo, seg=5, cap=(False, False), lo=0, wash=0)
    c.low.append(lambda q_: q_.tube([held(c, 1)[0] + V([0, -0.145 + math.cos(t) * 0.15, math.sin(t) * 0.13]) for t in np.linspace(0, 6.283, 8)], [(0.034, 0.02)] * 8, k, 7, seg=4, cap=(False, False), ref=(1, 0, 0), wash=0))
    st = "#aab4b8"; hk = [q + d * 0.02, q + d * 0.12, q + d * 0.2 + f * 0.05, q + d * 0.28 + f * 0.05, q + d * 0.33 - f * 0.03, q + d * 0.29 - f * 0.12, q + d * 0.2 - f * 0.135]
    c.tube(hk, [0.02, 0.02, 0.026, 0.03, 0.03, 0.024, 0.003], st, o, seg=7, metal=0.65, rough=0.3, kind="metal", lo=0, wash=0); c.low.append(lambda q_: q_.tube([hk[i] for i in (0, 2, 4, 6)], [0.024, 0.03, 0.036, 0.004], st, o, seg=4, metal=0.5, rough=0.35, kind="metal", wash=0)); c.sculpt(ell(q + d * 0.06, (0.034, 0.034, 0.034)), 50, "#55585c", o, vox=0.012, metal=0.6, rough=0.4, kind="metal", lo=0)
    for s in (1, -1):
        arm(c, s, (0.068, 0.055, 0.05), sh, -0.3, lo=20, tint=0.3, seed=s + 1, rag=0.04, flare=1.1); limb(c, s, SK, (0.048, 0.037, 0.045, 0.028), 240, 44, seed=31 + s, to=0.2); paw(c, s, SK, 1.36, tris=220, curl=1.3, claw=0.2, seed=30 + s, glove="#8a5a30", lo=30)
        a, w = J[6 if s > 0 else 9], J[7 if s > 0 else 10]; c.tube([a + (w - a) * t for t in (0.74, 0.76, 0.96, 1.0)], [0.04, 0.054, 0.05, 0.042], lt, 6 if s > 0 else 9, seg=9, kind="leather", lo=0, crease=60)
        trouser(c, s, (0.096, 0.076, 0.07), ov, 0.8, seed=s + 8, lo=40, fold=0.1); shoe(c, s, "#3a2c22", 1.14, top=0.22, tris=170, lo=30)
        k_, f_ = J[12 if s > 0 else 15], J[13 if s > 0 else 16]; c.tube([f_ + V([-s * 0.055, 0.2, 0.0]), f_ + V([-s * 0.066, 0.02, 0.0]), f_ + V([-s * 0.03, -0.062, 0.03])], [(0.012, 0.007), (0.012, 0.008), (0.003, 0.003)], st, 12 if s > 0 else 15, seg=4, metal=0.6, rough=0.35, kind="metal", lo=0, wash=0)
    return fit(c, 4980)


@person
def kettle():
    """The stoker: riveted into the boiler it fed, a goose-neck spout where the mouth was. The seams, the grate and the copper take the tint of its heat"""
    c = Dead("kettle", skel(1.62, sh=0.31, hip=0.13, leg=0.4, up=0.27, fo=0.25, ang=34, neck=0.05)); J = c.J; SK = "#d9bba9"; hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 1.12, gape=0, jaw=1.2, w=1.04, sad=-0.8, nose=1.2, seed=41, spot="#b07a68", pale=0.12, nk=1.4, gaunt=0.2, tris=640, lo=90, off=(0, -0.055, 0.045), ears=1.1, eye=1.3)
    cp = lambda v: copper(v, 2); dk = lambda v: copper(v, 6, "#8f4a26", 0.7); M = dict(rough=0.34, metal=0.35, kind="metal", tint=0.9)
    # the boiler
    by = hy - 0.02; prof = [(0.17, 0.0), (0.27, 0.03), (0.335, 0.1), (0.368, 0.22), (0.375, 0.36), (0.362, 0.5), (0.322, 0.6), (0.25, 0.675), (0.17, 0.705)]
    c.lathe([(0.001, 0.0)] + prof + [(0.12, 0.71), (0.11, 0.66)], cp, 2, [0, by, 0.0], (0, 0, 0), 26, lo=0, crease=60, wash=0.2, **M); G0 = len(c.parts) - 1; c.parts[-1]["keep"] = True
    c.low.append(lambda q: q.lathe([(0.17, 0.0), (0.335, 0.1), (0.38, 0.33), (0.33, 0.6), (0.17, 0.71)], cp, 2, [0, by, 0.0], (0, 0, 0), 12, crease=70, wash=0, **M))
    glow = dict(emis=0.95, tint=1.0, wash=0, rough=0.4); HOT = "#ff8a34"
    for y, r in ((0.13, 0.352), (0.545, 0.352)):  # iron bands with rivets, the seam between them lit from inside
        c.loft([([0, by + y - 0.032, 0], r - 0.004, r - 0.004), ([0, by + y - 0.026, 0], r + 0.013, r + 0.013), ([0, by + y + 0.026, 0], r + 0.013, r + 0.013), ([0, by + y + 0.032, 0], r - 0.004, r - 0.004)], dk, 2, seg=26, cap=(False, False), lo=0, crease=40, **M); c.parts[-1]["keep"] = True
        for i in range(20): a = i / 20 * 6.283 + 0.1; c.lathe([(0.013, 0), (0.01, 0.007), (0.001, 0.009)], "#e0a060", 2, [math.sin(a) * (r + 0.012), by + y, math.cos(a) * (r + 0.012)], (90, math.degrees(a), 0), 5, metal=0.5, rough=0.3, lo=0, wash=0, tint=0.8)
        yy = by + y + (0.043 if y < 0.3 else -0.043); rr = r + (0.012 if y < 0.3 else 0.011)
        c.loft([([0, yy - 0.0075, 0], rr, rr), ([0, yy + 0.0075, 0], rr, rr)], HOT, 2, seg=26, cap=(False, False), lo=0, **glow); c.parts[-1]["keep"] = True; c.low.append(lambda q, yy=yy, rr=rr: q.loft([([0, yy - 0.013, 0], rr + 0.012, rr + 0.012), ([0, yy + 0.013, 0], rr + 0.012, rr + 0.012)], HOT, 2, seg=10, cap=(False, False), **glow))
    # fire door: an arched frame, bars, embers behind them
    dz = 0.372; dr = [V([math.sin(a) * 0.115, by + 0.325 + math.cos(a) * 0.1, 0]) for a in np.linspace(-1.9, 1.9, 9)]; on_ = lambda p, o=0.0: V([p[0], p[1], math.sqrt(max(0, dz ** 2 - p[0] ** 2)) + o])
    c.tube([on_(p, 0.012) for p in dr] + [on_(dr[0], 0.012)], [(0.02, 0.018)] * 10, "#3a3432", 2, seg=5, cap=(False, False), metal=0.5, rough=0.45, kind="metal", lo=0)
    vs = [on_(V([0, by + 0.325, 0]), 0.004)] + [on_(p, 0.004) for p in dr]; c.add(vs, [(0, i + 1, i) if False else (0, i, i + 1) for i in range(1, 9)] + [(0, 9, 1)], HOT, 2, lo=9, **glow); p_ = c.parts[-1]
    if np.cross(p_["v"][p_["f"][0][1]] - p_["v"][p_["f"][0][0]], p_["v"][p_["f"][0][2]] - p_["v"][p_["f"][0][0]])[2] < 0: p_["f"] = p_["f"][:, ::-1]
    for i in range(4): x = -0.066 + i * 0.044; c.tube([on_(V([x, by + 0.265, 0]), 0.014), on_(V([x, by + 0.415 - 0.3 * abs(x), 0]), 0.014)], [0.0085] * 2, "#2e2a29", 2, seg=4, lo=6 if i % 3 == 0 else 0, wash=0, metal=0.4, rough=0.5)
    # gauge, tap, and a patch bolted over a split
    ga = V([0.215, by + 0.47, 0.3]); c.lathe([(0.052, 0), (0.054, 0.02), (0.045, 0.024)], "#d9a84c", 2, ga, (76, 36, 0), 14, metal=0.6, rough=0.3, kind="metal", lo=0, wash=0); c.lathe([(0.046, 0.017), (0.001, 0.018)], "#efe6cc", 2, ga, (76, 36, 0), 14, rough=0.4, lo=0, wash=0, emis=0.2); R_ = rotm(76, 36, 0); c.tube([ga + R_ @ V([0, 0.022, 0]), ga + R_ @ V([0.026, 0.022, -0.02])], [0.004, 0.0015], "#b3202a", 2, seg=3, lo=0, wash=0)
    c.box([-0.2, by + 0.22, 0.31], [0.13, 0.11, 0.012], dk, 2, (0, -33, 8), 0.004, lo=0, **M)
    # the hoop handle over its head, a wooden grip
    hd = [V([math.sin(a) * 0.36, by + 0.62 + (math.cos(a) + 0.02) * 0.44, -0.05]) for a in np.linspace(-1.62, 1.62, 13)]
    c.tube(hd, [0.0185] * 13, "#4a4240", 2, seg=6, metal=0.55, rough=0.4, kind="metal", lo=0); c.low.append(lambda q: q.tube([hd[i] for i in (0, 2, 4, 6, 8, 10, 12)], [0.026] * 7, "#544a46", 2, seg=3, cap=(False, False), metal=0.4, rough=0.45, wash=0)); c.tube([hd[i] for i in (4, 5, 6, 7, 8)], [0.022, 0.034, 0.036, 0.034, 0.022], tone("#a86a34", 0.25, 30), 2, seg=7, rough=0.6, lo=14, wash=0)
    for s in (1, -1): c.lathe([(0.045, 0), (0.04, 0.026), (0.001, 0.03)], "#d9a84c", 2, [s * 0.34, by + 0.6, -0.05], (0, 0, -80 * s), 8, metal=0.6, rough=0.35, kind="metal", lo=0, wash=0)
    # collar, muzzle and spout
    c.lathe([(0.15, 0.0), (0.168, 0.014), (0.170, 0.030), (0.160, 0.050), (0.140, 0.056), (0.125, 0.045)], dk, (2, 3), [0, by + 0.69, 0.02], (8, 0, 0), 16, lo=20, crease=70, **M); c.parts[-1]["keep"] = True
    mz = P(0, -0.062, 0.062); c.sculpt(U(ell(mz, (0.072, 0.056, 0.05)), k=0.01), 120, cp, 4, vox=0.013, lo=22, **M)
    sp = [mz + V([0, 0.0, 0.035]), mz + V([0, -0.012, 0.1]), mz + V([0, 0.012, 0.165]), mz + V([0, 0.075, 0.205]), mz + V([0, 0.14, 0.25]), mz + V([0, 0.15, 0.275])]
    c.tube(sp, [0.05, 0.042, 0.035, 0.03, 0.028, 0.036], cp, 4, seg=9, cap=(False, False), lo=0, **M); c.low.append(lambda q: q.tube([sp[0], sp[2], sp[3], sp[5]], [0.056, 0.044, 0.038, 0.044], cp, 4, seg=5, cap=(False, True), wash=0, **M)); bulb(c, sp[-1] - (sp[-1] - sp[-2]) * 0.55, 0.031, HOT, 4, sp[-1] - sp[-2], emis=0.95, tall=0.35, back=0, lo=0, tint=1.0)
    for i in range(8): a = i / 8 * 6.283; c.sculpt(ell(mz + V([math.sin(a) * 0.058, math.cos(a) * 0.044, 0.032]), 0.0085), 12, "#e0a060", 4, vox=0.006, metal=0.5, rough=0.3, lo=0, wash=0)
    # a stoker's cap, small on top
    c.lathe([(0.112, 0.0), (0.118, 0.012), (0.112, 0.04), (0.095, 0.052), (0.001, 0.056)], "#3b3f46", 4, P(0, 0.075, -0.012), (-8, 0, 5), 14, lo=22, crease=40, kind="plain", rough=0.8); a = np.linspace(-1.05, 1.05, 11); grid(c, [[P(0.112 / 1.12 * math.sin(b) * k_, 0.074 - dy * math.cos(b), -0.014 + 0.112 / 1.12 * math.cos(b) * k_ + dz * math.cos(b) ** 1.2) for b in a] for k_, dy, dz in ((0.96, 0.0, 0.0), (1.03, 0.010, 0.022), (1.05, 0.020, 0.040))], "#1c1e22", 4, closed=False, thick=0.005, back=(0, -1), ref=P(0, -0.3, 0), rough=0.25, kind="leather", crease=60)
    # whistle on the back of the shoulder
    w_ = V([-0.17, by + 0.655, -0.14]); c.lathe([(0.016, 0), (0.016, 0.05), (0.034, 0.06), (0.034, 0.12), (0.026, 0.128), (0.001, 0.13)], "#d9a84c", 2, w_, (-6, 0, 10), 9, metal=0.6, rough=0.3, kind="metal", lo=16, wash=0)
    tr = lambda v: hexc("#3f4452") * (0.7 + 0.5 * vnoise(v, 10, 4))[:, None]
    garment(c, [(hy + 0.06, 0.2, 0.18), (hy - 0.02, 0.21, 0.19), (hy - 0.1, 0.21, 0.17), (hy - 0.15, 0.16, 0.12)], tr, "torso", 16, 4, None, lo=24, tint=0, kind="plain", hemin=False)
    for s in (1, -1):
        c.lathe([(0.11, 0), (0.115, 0.012), (0.1, 0.03), (0.07, 0.034)], dk, 5 if s > 0 else 8, V(J[5 if s > 0 else 8]) - V([s * 0.012, 0, 0]), (0, 0, -90 * s), 14, lo=0, crease=50, **M)
        limb(c, s, SK, (0.078, 0.056, 0.066, 0.042), 220, 40, seed=43 + s, to=0.05); paw(c, s, SK, 1.42, tris=210, claw=0.1, curl=0.8, seed=41 + s, glove="#7a4a2a", spread=1.1, lo=32)
        a, w = J[6 if s > 0 else 9], J[7 if s > 0 else 10]; c.tube([a + (w - a) * t for t in (0.42, 0.45, 0.9, 1.0)], [0.058, 0.076, 0.064, 0.05], tone("#7a4a2a", 0.25, 12), 6 if s > 0 else 9, seg=10, kind="leather", lo=18, crease=60)
        trouser(c, s, (0.13, 0.092, 0.084), tr, 0.84, seed=s + 2, lo=40, seg=10); shoe(c, s, "#2a2321", 1.24, top=0.2, tris=170, lo=30, w=1.12)
    return fit(c, 4980)


@person
def stilt():
    """The billposter: strapped to poles taller than a wall and never let down, coat in strips, old posters still stuck to it"""
    J0 = skel(1.72, sh=0.16, up=0.33, fo=0.35, leg=0.5, hip=0.09); up = 0.98; J0[:, 1] += up  # a small body on long poles
    for o, s in ((11, 1), (14, -1)): J0[o + 1] = [s * 0.12, J0[o][1] - 0.4, 0.02]; J0[o + 2] = [s * 0.17, 0.085, -0.01]
    c = Dead("stilt", J0); J = c.J; SK = "#c4c9c0"; hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 0.94, gape=1.5, jaw=0.82, w=0.86, sad=1.0, nose=1.6, seed=51, spot="#7a6a80", nk=0.7, gaunt=1.5, tris=700, lo=100, ears=1.2, eye=1.5, scalp=("#3a3236", 0.02, [((0, -0.03, 0.08), (0.12, 0.12, 0.09))]))
    mane(c, P, 0.94, "#3a3236", [ell((0, 0.034, -0.016), (0.088, 0.094, 0.102))], 120, 24, carve=[ell((0, -0.03, 0.09), (0.11, 0.12, 0.085)), ell((0, -0.09, 0), (0.12, 0.08, 0.1))]); locks(c, P, 0.94, "#3a3236", [(0.08, 0.0, 0.0, 0.2, 1), (-0.08, 0, 0, 0.24, 1), (0.03, -0.02, -0.09, 0.26, 1), (-0.04, -0.02, -0.09, 0.2, 1)], r=0.0085)
    PL = "#7b5a86"; paper = [(25, cy + 0.06, 0.07, 0.09, 0), (-42, hy + 0.02, 0.075, 0.1, 1), (60, hy - 0.24, 0.075, 0.095, 2), (-150, cy + 0.02, 0.09, 0.12, 0), (150, hy - 0.12, 0.08, 0.1, 1), (-100, hy - 0.38, 0.08, 0.1, 2)]

    coat = lambda v: hexc(PL) * (0.88 + 0.20 * vnoise(v, 5, 3))[:, None] * (1 - 0.25 * ss(hy - 0.3, hy - 0.75, v[:, 1]))[:, None]
    garment(c, [(ny + 0.02, 0.066, 0.06), (sy + 0.045, 0.112, 0.074), (sy + 0.002, 0.154, 0.09), (sy - 0.08, 0.158, 0.11), (cy - 0.03, 0.15, 0.108), (hy + 0.1, 0.142, 0.108), (hy - 0.03, 0.17, 0.14), (hy - 0.2, 0.215, 0.18), (hy - 0.42, 0.262, 0.222), (hy - 0.62, 0.3, 0.255), (hy - 0.74, 0.32, 0.27)], coat, "skirt0.7", 32, 22, folds(6, 0.02, hy + 0.05, hy - 0.6, 0.004, 5), rag=0.42, ragn=2.5, kind="plain", lo=210, seed=4, top=True, slit=(-2.2, 2.2, hy + 0.02), holes=[(100, hy - 0.3, 0.05, 0.12), (-160, hy - 0.4, 0.06, 0.14)])
    B0 = settle(c, len(c.parts) - 1, 560)
    INK, PAP = ("#b3302a", "#1f3a5a", "#2a2624"), ("#e8dcb6", "#e6cf8e", "#d8e0d4")

    def bill(x, y, w, hh, q, back, turn):  # an old poster, still pasted down: a bar of ink over the head, a disc or two lines below
        t = math.radians(turn); at = lambda b: (x - b * hh * math.sin(t), y + b * hh * math.cos(t)); sewn(c, B0, x, y, w, hh, PAP[q], "skirt0.7", back, turn, n=5, lift=0.005, kind="plain", stitch=False, rough=0.8)
        for b, w_, h_ in ((0.50, 0.74, 0.24), (-0.12, 0.62, 0.07), (-0.42, 0.62, 0.07)): sewn(c, B0, *at(b), w * w_, hh * h_, INK[q], "skirt0.7", back, turn, n=3, lift=0.0095, kind="plain", stitch=False, rough=0.8)
        if w > 0.056: c.low.append(lambda k: k.box(onto(c, B0, x, y, 0.004, back), [w * 1.8, hh * 1.8, 0.012], PAP[q], "skirt0.7", (0, 0, turn), 0, kind="plain"))
    for x, y, w, hh, q, back, turn in ((-0.090, cy + 0.03, 0.046, 0.062, 0, False, 7), (0.105, hy - 0.13, 0.055, 0.075, 2, False, -9), (-0.135, hy - 0.26, 0.060, 0.080, 1, False, 6), (-0.05, cy + 0.00, 0.075, 0.100, 0, True, 6), (0.10, hy - 0.20, 0.080, 0.100, 1, True, -8), (-0.12, hy - 0.42, 0.075, 0.090, 2, True, 10)): bill(x, y, w, hh, q, back, turn)
    for i in range(7): a = -2.5 + i * 0.84; r = 0.3; p = V([math.sin(a) * r, hy - 0.4 - 0.1 * (i % 3), math.cos(a) * r * 0.85]); rip(c, p, 0.42 + 0.1 * (i % 2), 0.036, ("#6d4e78", "#8a6896", "#5a4064")[i % 3], (0, 11 if a > 0 and a < 3 else 14), (math.sin(a), 0, math.cos(a)), tint=0, kind="plain", lo=8, sway=0.06)
    # turned-up collar and a scarf end
    stand(c, ny - 0.005, 0.080, 0.074, 0.085, "#5a4064", open_=0.75, flare=1.42, lean=0.012, point=0.03, kind="plain", trim="#7b5a86")
    c.tube([V([math.sin(a) * 0.070, ny + 0.004 + 0.008 * math.cos(a), math.cos(a) * 0.064 + 0.008]) for a in np.linspace(0, 2 * math.pi, 13)], [(0.024, 0.017)] * 13, "#d9a03a", (2, 3), seg=7, cap=(False, False), ref=(0, 1, 0), kind="knit", lo=14, wash=0)
    c.tube([V([0.034, ny - 0.018, 0.078]), V([0.030, ny - 0.040, 0.098]), V([0.036, ny - 0.052, 0.090])], [0.020, 0.024, 0.014], "#c98f2c", (2, 3), seg=7, kind="knit", lo=0, wash=0)
    band(c, [onto(c, B0, x, y, 0.016) for x, y in ((0.034, ny - 0.055), (0.045, sy - 0.05), (0.058, cy + 0.02), (0.066, cy - 0.10), (0.072, hy + 0.04))] + [V([0.095, hy - 0.10, 0.215]), V([0.105, hy - 0.20, 0.225])], [0.020, 0.028, 0.032, 0.034, 0.035, 0.036], "#d9a03a", "torso", twist=14, n=12, cols=4, curl=0.10, wave=0.05, kind="knit", lo=10); band(c, [onto(c, B0, x, y, 0.010) for x, y in ((0.026, ny - 0.055), (0.012, sy - 0.05), (0.004, cy + 0.02), (0.002, cy - 0.06))], [0.018, 0.026, 0.028, 0.028], "#c98f2c", "torso", twist=-10, n=8, cols=4, curl=0.10, kind="knit", cut=0.02)
    wd = lambda v: (hexc("#d8b478") * (0.80 + 0.28 * vnoise(v * V([1, 0.08, 1]), 45, 5))[:, None]) * (1 - 0.35 * ss(0.4, 0.0, v[:, 1]))[:, None]
    for s in (1, -1):
        arm(c, s, (0.058, 0.05, 0.05), coat, 0.5, rag=0.12, flare=1.3, lo=32, tint=0, kind="plain", seed=s + 3, seg=9); limb(c, s, SK, (0.036, 0.029, 0.031, 0.02), 130, 26, to=0.9, seed=51 + s); paw(c, s, SK, 1.4, tris=240, claw=1.2, curl=0.6, seed=50 + s, lo=30)
        a, k, f = J[11 if s > 0 else 14], J[12 if s > 0 else 15], J[13 if s > 0 else 16]; S = f - k; ft = k + S * 0.32; b = 12 if s > 0 else 15; bn = b - 1
        trouser(c, s, (0.076, 0.054, 0.05), lambda v: hexc("#4a4654") * (0.7 + 0.4 * vnoise(v, 12, 3))[:, None], 0.24, seed=s, lo=24)
        c.sculpt(U(ell(ft + V([0, 0.02, 0.05]), (0.036, 0.03, 0.08)), cone(ft + V([0, 0.03, -0.01]), k + S * 0.14, 0.036, 0.042), k=0.02), 110, tone("#5a3a28", 0.3), b, vox=0.013, kind="leather", lo=16, rough=0.5)
        # a pole up to the knee, a step under the foot, rope round both
        o_ = V([s * 0.052, 0, -0.01]); c.tube([k + o_ + V([0, 0.02, 0]), k + S * 0.35 + o_, k + S * 0.7 + V([s * 0.02, 0, 0]), f + V([0, 0.0, 0]), f + V([0, -0.083, 0])], [0.03, 0.036, 0.034, 0.031, 0.03], wd, b, seg=7, rough=0.7, lo=0, fold=lambda t, u: 1 + 0.06 * math.sin(t * 3 + u * 5)); c.parts[-1]["keep"] = True; c.low.append(lambda q, k=k, S=S, o_=o_, f=f, b=b: q.tube([k + o_, k + S * 0.5 + o_ * 0.7, f + V([0, -0.083, 0])], [0.036, 0.04, 0.036], wd, b, seg=4, wash=0))
        c.box(ft + V([s * 0.012, -0.03, 0.03]), [0.12, 0.035, 0.16], wd, b, (0, 0, 0), 0.006, lo=8, wash=0); c.tube([ft + V([s * 0.02, -0.045, 0.06]), ft + S * 0.17 + o_ * 0.8], [0.018, 0.018], wd, b, seg=5, lo=0, wash=0)
        for t in (0.03, 0.2, 0.27): m = k + S * t + V([s * 0.02, 0, 0]); c.tube([m + V([math.sin(q) * 0.066, 0.012 * math.sin(q * 2.5), math.cos(q) * 0.056]) for q in np.linspace(0, 12.56, 13)], [0.0095] * 13, "#e0d2a4", b, seg=4, lo=0, wash=0, kind="knit")
        c.tube([f + V([0, 0.1, 0]), f + V([0, -0.085, 0])], [0.038, 0.042], "#4a4640", b, seg=8, metal=0.4, rough=0.5, lo=0, wash=0); m = k + S * 0.62; c.tube([m + V([math.sin(q) * 0.044 + s * 0.03, 0.02 * q / 6, math.cos(q) * 0.044]) for q in np.linspace(0, 12.56, 11)], [0.012] * 11, "#b3302a", b, seg=4, lo=0, wash=0)
        c.low.append(lambda q, m=k + S * 0.62, b=b, s=s: q.tube([m + V([s * 0.03, 0.05, 0]), m + V([s * 0.03, -0.03, 0])], [0.05, 0.05], "#b3302a", b, seg=5, cap=(False, False), wash=0))
    # paste bucket at the hip, brush in it
    bk = V([-0.24, hy - 0.06, 0.02]); c.lathe([(0.06, -0.08), (0.075, 0.06), (0.066, 0.055), (0.055, 0.03), (0.001, 0.03)], "#9aa39c", (0, 14), bk, (0, 0, 0), 12, metal=0.5, rough=0.4, kind="metal", lo=14, wash=0); c.tube([bk + V([0.02, 0.0, 0]), bk + V([-0.05, 0.24, 0.02])], [0.012, 0.01], "#c08a4a", (0, 14), seg=5, lo=0, wash=0)
    return fit(c, 4980)


@person
def moth():
    """One large dusty moth and two small ones that keep to it. Wings hinge on the arms, the small ones ride on the legs"""
    Y = 1.12; J = np.array([[0, Y, 0], [0, Y, 0.02], [0, Y, 0.05], [0, Y + 0.005, 0.11], [0, Y + 0.01, 0.14], [0.028, Y + 0.02, 0.05], [0.026, Y + 0.012, -0.03], [0.3, Y, -0.05], [-0.028, Y + 0.02, 0.05], [-0.026, Y + 0.012, -0.03], [-0.3, Y, -0.05],
                             [0, Y, 0], [0.42, Y + 0.2, -0.2], [0.55, Y + 0.2, -0.2], [0, Y, 0], [-0.38, Y - 0.16, -0.32], [-0.5, Y - 0.16, -0.32]], float)
    c = Dead("moth", J)

    def painted(q, out, bind, base, eye, er, seed=0, th=0.004):
        """a wing drawn in rings round its eye: black, gold, dark, then dusty scales with a band and a dark hem"""
        O = V(out, float); k = np.linspace(0, len(O), 14, endpoint=False); O = np.array([O[int(a) % len(O)] * (1 - a % 1) + O[(int(a) + 1) % len(O)] * (a % 1) for a in k]); m = V(eye, float); D = O - m; far = np.linalg.norm(D, axis=1)[:, None]; U_ = D / far; N_ = len(O)
        R_ = [(0.42, "#140a08"), (0.56, "#ffb838"), (0.96, "#ffc24a"), (1.14, "#2a1810"), (1.38, "#3a2418"), (None, base), (0.76, base), (1.0, "#3e2a1c")]; L, C = [m], [hexc("#140a08")]
        for r, c_ in R_:
            f = np.minimum(far * 0.9, er * r) if r and r > 1.01 or (r and c_ in ("#140a08", "#ffb838", "#ffc24a")) else far * (0.45 if r is None else r); f = np.maximum(f, 0); L += list(m + U_ * f); C += [hexc(c_) * (0.85 + 0.3 * x) for x in vnoise(m + U_ * f, 40, seed)]
        L = np.array(L); n = len(R_)
        for a in range(1, n):  # no ring may cross the one inside it
            p0, p1 = L[1 + (a - 1) * N_:1 + a * N_], L[1 + a * N_:1 + (a + 1) * N_]; d0, d1 = np.linalg.norm(p0 - m, axis=1), np.linalg.norm(p1 - m, axis=1); L[1 + a * N_:1 + (a + 1) * N_] = m + U_ * np.maximum(d1, d0 + 0.002)[:, None]
        fs = [(0, 1 + i, 1 + (i + 1) % N_) for i in range(N_)]
        for a in range(n - 1):
            for i in range(N_): x, y = 1 + a * N_ + i, 1 + a * N_ + (i + 1) % N_; fs += [(x, x + N_, y + N_), (x, y + N_, y)]
        if np.cross(L[fs[0][1]] - L[0], L[fs[0][2]] - L[0])[1] < 0: fs = [t[::-1] for t in fs]
        k = len(L); C = np.array(C); q.add(np.concatenate([L + V([0, th, 0]), L - V([0, th, 0])]), fs + [tuple(k + y for y in t[::-1]) for t in fs], lambda v: np.concatenate([C, C * 0.6]), bind, rough=0.95, emis=0.1, crease=80, wash=0, kind="plain", lo=0)

    def wing(q, out, bind, col, n, th=0.004, em=0.12, **kw):
        """a flat outline, filled from its own middle so an eye can sit there. n rings"""
        O = V(out, float); m = O.mean(0); L = [m]; vs = []; N = len(O)
        for k in range(1, n + 1): L += list(m + (O - m) * (k / n))
        L = np.array(L); L[:, 1] += 0.012 * np.sin(np.linalg.norm(L - m, axis=1) * 22); fs = [(0, 1 + i, 1 + (i + 1) % N) for i in range(N)]
        for k in range(n - 1):
            for i in range(N): a, b = 1 + k * N + i, 1 + k * N + (i + 1) % N; fs += [(a, a + N, b + N), (a, b + N, b)]
        k = len(L); f = fs + [tuple(k + y for y in t[::-1]) for t in fs]; up = np.cross(L[fs[0][1]] - L[0], L[fs[0][2]] - L[0])[1]
        if up < 0: f = [t[::-1] for t in f]
        q.add(np.concatenate([L + V([0, th, 0]), L - V([0, th, 0])]), f, col, bind, rough=0.95, emis=em, crease=80, wash=0, kind="plain", **kw)
    FW = [(0.02, 0.09), (0.16, 0.2), (0.34, 0.255), (0.46, 0.235), (0.42, 0.1), (0.35, -0.01), (0.2, -0.045), (0.03, 0.0)]; HW = [(0.02, 0.0), (0.16, -0.02), (0.3, -0.05), (0.31, -0.17), (0.22, -0.27), (0.1, -0.24), (0.03, -0.12)]
    for s in (1, -1):
        A = [(s * x, Y + 0.025, z) for x, z in FW]; B_ = [(s * x, Y + 0.012, z) for x, z in HW]
        painted(c, A, 5 if s > 0 else 8, "#a07a50", (s * 0.26, Y + 0.025, 0.105), 0.075, 2); painted(c, B_, 6 if s > 0 else 9, "#7d5a3c", (s * 0.18, Y + 0.012, -0.14), 0.056, 4)
        A, B_ = list(A), list(B_); c.low.append(lambda q, s=s, A=A, B_=B_: few_(q, s, A, B_))
        # the two small ones: one wing carries the body, the other hinges on it
        o = J[12 if s > 0 else 15]; t = [(0.004, 0.05), (0.09, 0.09), (0.15, 0.05), (0.13, -0.05), (0.05, -0.09), (0.004, -0.03)]
        for w, b in ((1, 11 if s > 0 else 14), (-1, 12 if s > 0 else 15)): wing(c, [(o[0] + w * x, o[1], o[2] + z) for x, z in t], b, tone("#a07c52" if s > 0 else "#7f5e3c", 0.3, 30), 1, lo=12, em=0.1)
        c.tube([o + V([0, 0.004, 0.06]), o + V([0, 0, 0.0]), o + V([0, 0, -0.07])], [0.012, 0.018, 0.006], "#6a5238", 11 if s > 0 else 14, seg=4, lo=0, wash=0)

    def few_(q, s, A, B_):
        for O, b, k, bl in ((A, 5 if s > 0 else 8, 6, "#a8845a"), (B_, 6 if s > 0 else 9, 5, "#7d5a3c")): wing(q, [O[i] for i in np.linspace(0, len(O) - 1, k).astype(int)], b, tone(bl, 0.15, 20), 1, em=0.14)
        m = V([s * 0.245, Y + 0.037, 0.093])
        for r, k, dy in ((0.1, "#2e1b12", 0.0), (0.075, "#ffb838", 0.004)):
            n = 6 if dy else 5; v = [m + V([math.sin(a) * r, dy, math.cos(a) * r]) for a in np.linspace(0, 6.2832, n, endpoint=False)]; q.add(v, [(0, i, i + 1) for i in range(1, n - 1)], k, 5 if s > 0 else 8, emis=0.2, wash=0)
    # body: a fat furred barrel, a ruff, feathered feelers, and a face that is nearly a face
    c.sculpt(U(ell((0, Y, 0.03), (0.045, 0.042, 0.07)), ell((0, Y - 0.004, -0.09), (0.034, 0.032, 0.1)), k=0.02), 110, lambda v: hexc("#a4865e") * np.where(np.sin(v[:, 2] * 150) * (v[:, 2] < -0.02) > 0.3, 0.6, 1)[:, None] * (0.8 + 0.4 * vnoise(v, 60, 2))[:, None], 2, vox=0.013, kind="fur", lo=12, emis=0.06)
    c.sculpt(ell((0, Y + 0.012, 0.1), (0.05, 0.045, 0.03)), 60, "#efe2c0", 2, vox=0.013, kind="fur", lo=8, emis=0.1); c.sculpt(ell((0, Y + 0.012, 0.142), (0.03, 0.032, 0.028)), 60, "#e6dcc6", 4, vox=0.01, kind="skin", lo=8, emis=0.08)
    for s in (1, -1):
        bulb(c, V([s * 0.0165, Y + 0.022, 0.160]), 0.0125, GLOW, 4, (s * 0.55, 0.15, 1), emis=0.9, lo=0, seg=9); c.low.append(lambda q, s=s: q.tube([V([s * 0.018, Y + 0.022, 0.158]), V([s * 0.021, Y + 0.024, 0.178])], [0.012, 0.004], GLOW, 4, seg=3, cap=(False, False), emis=0.95, wash=0)); c.tube([V([s * 0.012, Y + 0.04, 0.15]), V([s * 0.05, Y + 0.07, 0.21]), V([s * 0.095, Y + 0.075, 0.24])], [(0.004, 0.002), (0.014, 0.002), (0.003, 0.001)], "#d8c49a", 4, seg=4, ref=(0, 1, 0), lo=0, wash=0)
    return c


class Cut(Dead):
    """its crowd version is cut from the whole one's, by few"""
    def lighter(self, target, keep=()): o = self.few(); self.few = None; return o


def lean_half(c, name, side):
    """what one side of the pair is on its own: cut down the seam, dark and ribbed inside, the thread trailing"""
    h = c.J[4] + V([0, 0.12, 0.02]); hy, cy, sy, ny = c.J[0][1], c.J[2][1], c.J[5][1], c.J[3][1]
    core = U(ell(h + V([0, 0.0, 0]), (0.09, 0.125, 0.115)), cone([0, ny - 0.03, 0], [0, ny + 0.1, 0.01], 0.05, 0.05), ell([0, sy - 0.07, 0], [0.15, 0.15, 0.1]), ell([0, cy - 0.06, 0], [0.14, 0.16, 0.105]), ell([0, hy + 0.02, 0], [0.13, 0.12, 0.1]), k=0.04)
    slab_ = lambda p: np.maximum(core(p), np.abs(p[:, 0] - side * 0.004) - 0.011); slab_.box = (core.box[0] * V([0, 1, 1]) - V([0.03, 0, 0]), core.box[1] * V([0, 1, 1]) + V([0.03, 0, 0]))

    def meat(v):
        k = hexc("#8f2a30") * (0.65 + 0.6 * vnoise(v, 24, 3))[:, None]; r = (np.sin((v[:, 1] + v[:, 2] * 0.5) * 118) > 0.62) & (v[:, 1] > cy - 0.12) & (v[:, 1] < sy); k = np.where(r[:, None], hexc("#e2d4b0"), k); b = (np.abs(v[:, 2] + 0.045) < 0.017) & (v[:, 1] > hy) & (v[:, 1] < ny + 0.05)
        k = np.where(b[:, None], hexc("#d8c8a4"), k); q = np.linalg.norm((v - h) / V([1, 0.075, 0.075]), axis=1) < 1; return np.where((q & (v[:, 1] > h[1] - 0.05))[:, None], hexc("#c78a8e") * (0.7 + 0.5 * vnoise(v, 50, 8))[:, None], k)
    bd = lambda v: c.w_torso(v, 0)

    def few():
        o = c.lighter(860); o.parts = [q for q in (clip_part(p, side) for p in o.parts) if q]; v, f = nets(slab_, 0.024); v, f = thin(v, f, 60); o.add(v, f, meat, bd, rough=0.35, wash=0, crease=80); o.name = name + "_lo"; return move(o)
    n = Cut(name, c.J); n.few = few; n.parts = [q for q in (clip_part(p, side) for p in c.parts if not p.get("seam")) if q]
    v, f = nets(slab_, 0.0125); v, f = thin(v, f, 420); n.add(v, f, meat, bd, rough=0.3, wash=0.3, crease=80, kind="flesh")
    for i in range(6):  # loose ends of the thread
        y = (h[1] + 0.03, h[1] - 0.09, sy - 0.02, cy + 0.02, cy - 0.12, hy + 0.05)[i]; z = (0.115, 0.1, 0.1, 0.125, 0.12, 0.12)[i]; p = V([side * 0.03, y, z]); Char.tube(n, path([p, p + V([-side * 0.035, 0.012, 0.022]), p + V([-side * 0.066, -0.022, 0.032]), p + V([-side * 0.066, -0.075 - 0.02 * (i % 3), 0.030]), p + V([-side * (0.052 + 0.01 * (i % 2)), -0.135 - 0.03 * (i % 2), 0.026])], 10), [0.0085] * 7 + [0.008, 0.0065, 0.003], THREAD, 4 if i < 2 else "torso_noarm", seg=5, wash=0, lo=0, kind="knit", crease=90)

    def move(o):  # stands over its one leg
        d = V([-side * 0.075, 0, 0]); o.J = o.J + d
        for p in o.parts:
            p["v"] = p["v"] + d
            if p.get("field") is not None: p["field"] = (lambda q, f_=p["field"]: f_(q - d))
        return o
    return move(n)


THREAD = "#e2332c"


def pair():
    c = Dead("halves", skel(1.76, sh=0.182)); J = c.J; hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]; SA, SB = "#e0c0b4", "#8fa3ac"
    P, h = face(c, "#ffffff", 1.2, gape=1.0, jaw=0.98, w=1.0, sad=0.3, nose=1.0, seed=61, spot="#b0a8c0", nk=0.95, gaunt=1.0, tris=900, lo=130, eye=1.15, ears=0.9)
    fp = len(c.parts); F0 = next(i for i, p in enumerate(c.parts) if p.get("keep")); q = c.parts[F0]; q["c"] = q["c"] * np.where(q["v"][:, :1] > 0, hexc(SA), hexc(SB))
    # the bride: veil and curls. The groom: oiled black hair
    HA, HB = "#c98f4a", "#1f1c22"
    sided(c, 1, lambda: (mane(c, P, 1.2, HA, [ell((0, 0.036, -0.018), (0.098, 0.104, 0.112)), ell((0.085, -0.02, -0.02), (0.036, 0.08, 0.05)), ell((0.075, -0.1, -0.03), (0.034, 0.06, 0.045))], 260, 50, carve=[ell((0, -0.045, 0.1), (0.08, 0.122, 0.085))], comb=16, amp=0.006), [tress(c, [P(*q) for q in K], w, th, HA, (3, 4), n=11, seg=6, out=(1, 0, 0.3), seed=i) for i, (K, w, th) in enumerate((([(0.040, 0.112, 0.050), (0.076, 0.062, 0.070), (0.094, -0.01, 0.050), (0.090, -0.07, 0.056), (0.104, -0.13, 0.046), (0.090, -0.19, 0.056), (0.096, -0.25, 0.050)], 0.018, 0.010), ([(0.094, 0.02, 0.010), (0.108, -0.06, 0.006), (0.098, -0.13, 0.012), (0.112, -0.20, 0.000), (0.100, -0.28, 0.010)], 0.020, 0.011), ([(0.080, 0.00, -0.050), (0.092, -0.09, -0.056), (0.080, -0.18, -0.050), (0.092, -0.28, -0.056)], 0.021, 0.011)))]))
    sided(c, -1, lambda: mane(c, P, 1.2, HB, [ell((0, 0.036, -0.016), (0.0935, 0.1005, 0.1105)), ell((0, 0.056, 0.030), (0.0705, 0.057, 0.0655))], 180, 34, carve=[ell((0, -0.04, 0.1), (0.076, 0.112, 0.085)), ell((0, -0.1, 0.0), (0.12, 0.075, 0.09))], comb=30, amp=0.0025, rough=0.3))
    WH = lambda v: hexc("#ece7da") * (0.92 + 0.10 * vnoise(v, 5, 3))[:, None] * (1 - 0.35 * ss(0.5, 0.05, v[:, 1]))[:, None]; BK = lambda v: hexc("#2a2c38") * (0.88 + 0.2 * vnoise(v, 5, 5))[:, None]
    # veil: a sheet from the crown down the back
    vl = [(P(0.052, 0.128, -0.045), 0.036), (P(0.080, 0.080, -0.110), 0.070), (P(0.092, -0.06, -0.155), 0.090), (P(0.100, -0.26, -0.190), 0.105), (P(0.110, -0.50, -0.245), 0.122), (P(0.125, -0.76, -0.310), 0.138), (P(0.130, -0.90, -0.350), 0.140)]; n_ = 13; X = path([np.append(p, w) for p, w in vl], 11); q = np.linspace(-1, 1, n_); G = []
    for k, xx in enumerate(X): t = k / 10; f_ = 0.004 + 0.020 * t; G.append([xx[:3] + V([a * xx[3], (-0.05 * t * abs(math.sin(j * 1.3)) * (k == 10)) + 0.02 * a * a * (1 - t), -f_ * vee(a * 9 + 1.2 * t) + 0.050 * a * a * (1 - 0.4 * t)]) for j, a in enumerate(q)])
    G = np.array(G); k_ = 0.80 + 0.22 * vee(q[None] * 9 + 1.2 * np.linspace(0, 1, 11)[:, None]); k_[-1] *= 0.8; bv = lambda v: (lambda t, u: np.stack([t if i == 4 else (1 - t) * (1 - u) if i == 2 else u * (1 - t) if i == 0 else 0 * t for i in range(17)], 1))(ss(ny - 0.10, ny + 0.08, v[:, 1]), ss(cy + 0.06, hy - 0.05, v[:, 1])); grid(c, G, np.clip(hexc("#efeade") * k_[..., None], 0, 1).reshape(-1, 3), bv, closed=False, thick=0.004, back=(0, 5, -1), inner=0.8, ref=P(0.1, 0, 0.3), kind="cloth", emis=0.05, crease=80); c.low.append(lambda q_: grid(q_, G[[0, 1, 4, 7, 10]][:, [0, 4, 8, 12]], WH, bv, closed=False, thick=0.006, back=(0, 2, -1), inner=0.8, ref=P(0.1, 0, 0.3), kind="cloth", emis=0.05, crease=80))
    for i in range(6): a = 0.15 + i * 0.27; q_ = P(0.1 * math.sin(a), 0.1 + 0.035 * math.cos(a), 0.055 - 0.02 * i); bulb(c, q_, 0.022, "#efe9de" if i % 2 else "#cf6f7c", 4, (0.3, 0.5, 1), emis=0.0, seg=8, kind="cloth", rough=0.7, lo=6 if i % 2 == 0 else 0, core=0.45)
    rib_chest(c, SA, 0.14, 0.1, 80, 6)
    gown = [(sy + 0.02, 0.148, 0.09), (sy - 0.08, 0.166, 0.118), (cy - 0.02, 0.158, 0.118), (hy + 0.12, 0.128, 0.1), (hy + 0.04, 0.15, 0.124), (hy - 0.12, 0.22, 0.19), (hy - 0.34, 0.285, 0.25), (hy - 0.58, 0.34, 0.3), (0.16, 0.37, 0.325)]
    sided(c, 1, lambda: garment(c, gown, WH, "skirt0.75", 32, 17, folds(9, 0.022, hy + 0.06, 0.4, 0.003, 7), rag=0.12, ragn=3.5, kind="plain", lo=230, seed=3, top=True, holes=[(55, hy - 0.36, 0.06, 0.1)])); G1 = settle(c, len(c.parts) - 1, 620)
    jk = [(ny + 0.004, 0.076, 0.068), (sy + 0.048, 0.138, 0.088), (sy + 0.004, 0.184, 0.106), (sy - 0.09, 0.186, 0.13), (cy - 0.03, 0.172, 0.126), (hy + 0.12, 0.152, 0.116), (hy + 0.02, 0.166, 0.128), (hy - 0.14, 0.182, 0.144)]
    lap = BK; sided(c, -1, lambda: garment(c, jk, lap, "skirt0.5", 26, 13, folds(4, 0.008, cy, hy, 0.005, 3), kind="plain", lo=150, seed=5, top=True, rag=0.05, ragn=3)); G2 = settle(c, len(c.parts) - 1, 390)
    sided(c, -1, lambda: sash(c, G2, [(-0.030 + 0.026 * t, ny - 0.045 - (ny - cy + 0.01) * t) for t in np.linspace(0, 1, 9)], [0.034 - 0.030 * t for t in np.linspace(0, 1, 9)], "#e2ded2", lift=0.004, kind="cloth"))      # shirt front, then the satin lapel beside it
    band(c, [onto(c, G2, x, y, 0.011) for x, y in ((-0.066, ny - 0.022), (-0.086, sy - 0.02), (-0.078, sy - 0.09), (-0.050, cy + 0.02), (-0.018, cy - 0.055))], [0.012, 0.026, 0.026, 0.017, 0.004], "#3b3d4c", "torso", n=10, cols=3, thick=0.004, kind="plain", rough=0.3)
    c.tube([V([-0.01, ny - 0.02, 0.082]), V([-0.045, ny - 0.012, 0.085]), V([-0.075, ny - 0.02, 0.07])], [(0.012, 0.01), (0.026, 0.01), (0.034, 0.006)], "#15151c", (2, 3), seg=5, ref=(0, 0, 1), lo=8, kind="plain"); c.sculpt(ell([-0.115, sy - 0.08, 0.125], (0.026, 0.026, 0.016)), 40, "#d9404a", "torso", vox=0.012, lo=8, kind="plain", wash=0)
    # bare arm in a long glove; black sleeve
    limb(c, 1, SA, (0.043, 0.033, 0.037, 0.024), 170, 34, seed=61); paw(c, 1, SA, 1.16, tris=230, claw=0.6, curl=0.5, seed=61, glove="#efe9da", lo=30); e, w = J[6], J[7]; c.tube([e + (w - e) * t for t in (-0.1, -0.06, 0.3, 0.7, 1.0)], [0.036, 0.046, 0.043, 0.036, 0.031], WH, "armL", seg=9, kind="plain", lo=18)
    c.sculpt(ell(J[5] + V([0.015, 0.0, 0]), (0.082, 0.07, 0.076)), 110, WH, "armL", vox=0.02, kind="plain", lo=20); arm(c, -1, (0.07, 0.058, 0.052), BK, 0.92, lo=36, tint=0, kind="plain", seed=2); limb(c, -1, SB, tris=50, to=0.92, lo=0); paw(c, -1, SB, 1.2, tris=230, claw=0.6, curl=0.6, seed=62, lo=30); a, w = J[9], J[10]; c.tube([a + (w - a) * t for t in (0.88, 0.96)], [0.047, 0.045], "#e6e2d6", 9, seg=9, kind="plain", lo=0)
    shank(c, 1, SA, (0.062, 0.043, 0.047, 0.027), 120, 24, top=0.8, seed=61, foot=False); shoe(c, 1, "#ece5d4", 0.98, top=0.03, tris=120, lo=22, sole="#9a917c"); trouser(c, -1, (0.09, 0.068, 0.062), BK, 0.9, seed=2, lo=46); shoe(c, -1, "#141318", 1.08, tris=150, lo=28)
    sided(c, -1, lambda: garment(c, [(hy + 0.04, 0.152, 0.114), (hy - 0.09, 0.158, 0.12), (hy - 0.12, 0.13, 0.1)], BK, "torso", 14, 4, None, lo=0, tint=0, kind="plain", hemin=False))
    # the seam: thick red thread in crosses from crown to hem, puckered where it bites
    tr = [BVHTree.FromPolygons([tuple(x) for x in c.parts[i]["v"]], [tuple(int(y) for y in t) for t in c.parts[i]["f"]]) for i in range(len(c.parts))]

    def skin_at(x, y, back=False):
        d = Vector((0, 0, 1 if back else -1)); b = None
        for t in tr:
            r = t.ray_cast(Vector((x, y, -3 if back else 3)), d)
            if r[0] is not None and (b is None or (r[0].z < b if back else r[0].z > b)): b = r[0].z
        return b if b is not None else 0.06

    def st(y0, x=0.052, r=0.0115, bind="torso_noarm", back=False, dy=0.055):
        f = -1 if back else 1
        for g in (1, -1):
            pts = [V([g * x * k, y0 + dy * (k + 1) / 2, max(f * skin_at(g * x * k, y0 + dy * (k + 1) / 2, back), f * skin_at(g * x * k * 0.6, y0 + dy * (k + 1) / 2, back)) * f + f * (0.012 if abs(k) < 1 else -0.004)]) for k in (-1, -0.4, 0.4, 1)]
            Char.tube(c, pts, [r] * 4, THREAD, bind, seg=5, wash=0, lo=0, crease=80, emis=0.12, kind="knit"); c.parts[-1]["seam"] = True
    for y, x, r_ in ((h[1] + 0.092, 0.034, 0.0072), (h[1] + 0.046, 0.030, 0.0072), (h[1] + 0.003, 0.015, 0.0056)): st(y, x, r_, 4, dy=0.030)
    for i in range(8): st(ny - 0.075 - i * 0.082, 0.046, 0.0098, "torso_noarm" if i < 6 else "torso", dy=0.055)
    for i in range(6): st(ny - 0.06 - i * 0.1, 0.046, 0.0098, back=True)
    sm = [V([0.0, y, skin_at(0.004, y) + 0.004]) for y in np.linspace(h[1] + 0.12, hy - 0.05, 16)]; Char.tube(c, sm, [(0.007, 0.005)] * 16, "#4a1216", lambda v: c.w_torso(v), seg=4, wash=0, lo=0); c.parts[-1]["seam"] = True

    def few(q):
        for i in range(7): y = ny - 0.07 - i * 0.1; z = max(skin_at(x, y) for x in (-0.05, 0, 0.05)) + 0.012; g = 1 if i % 2 else -1; q.tube([V([-0.075, y - g * 0.035, z - 0.008]), V([0.075, y + g * 0.035, z - 0.008])], [(0.017, 0.012)] * 2, THREAD, "torso_noarm", seg=3, cap=(False, False), emis=0.15, wash=0, ref=(0, 0, 1))
        for i in range(2): y = h[1] + 0.07 - i * 0.045; q.tube([V([-0.045, y, skin_at(-0.03, y) + 0.006]), V([0.045, y + 0.02, skin_at(0.03, y) + 0.006])], [(0.012, 0.01)] * 2, THREAD, 4, seg=3, cap=(False, False), emis=0.15, wash=0)
    c.seamlow = few; return c


@person
def halves():
    """Bride and groom, cut down the middle and sewn to each other"""
    c = pair(); c.low.append(c.seamlow); del c.seamlow; return fit(c, 5200)


@person
def half_a():
    """What is left of the bride"""
    return lean_half(fit(pair(), 5200), "half_a", 1)


@person
def half_b():
    """What is left of the groom"""
    return lean_half(fit(pair(), 5200), "half_b", -1)


@person
def snuffer():
    """A lamplighter's dust sheet with nobody in it: a brass snuffer hangs where a head would be, on a bent stem, and each arm ends in another. No face at all"""
    c = Dead("snuffer", skel(2.06, sh=0.15, leg=0.52, up=0.32, fo=0.32, neck=0.11)); J = c.J; hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    def canvas(v, k=1.0):      # ash gray cloth, brown where it was folded, smoked black from the hem up
        a = hexc("#b0aca2") * (0.92 + 0.14 * vnoise(v, 5, 3))[:, None]; t = (ss(0.52, 0.8, vnoise(v * V([1, 0.45, 1]), 8, 8)) * 0.45 * k)[:, None]; a = a * (1 - t) + hexc("#7d6d58") * t
        s_ = (ss(0.78, 0.08, v[:, 1] + 0.42 * (vnoise(v * V([1, 0.4, 1]), 9, 5) - 0.5)) * 0.88)[:, None]; a = a * (1 - s_) + hexc("#33302d") * s_
        r = (np.exp(-((v[:, 1] - ny - 0.02) / 0.09) ** 2) * 0.6)[:, None]; return a * (1 - r) + hexc("#4a443d") * r
    brass = lambda v: hexc("#dba23e") * (0.88 + 0.18 * vnoise(v, 6, 4))[:, None] * V([1, 1, 1.05])
    # the sheet: narrow at the top, tied in at the waist and hips with cord, gone to rags and smoke below
    garment(c, [(ny + 0.045, 0.05, 0.048), (ny + 0.01, 0.078, 0.068), (sy + 0.035, 0.12, 0.086), (sy - 0.01, 0.158, 0.1), (sy - 0.12, 0.158, 0.112), (cy - 0.04, 0.14, 0.108), (hy + 0.13, 0.112, 0.092), (hy + 0.02, 0.138, 0.116), (hy - 0.16, 0.176, 0.152), (hy - 0.42, 0.212, 0.19), (hy - 0.68, 0.24, 0.215), (0.2, 0.236, 0.21), (0.05, 0.19, 0.17)], canvas, "skirt0.75", 30, 20, folds(7, 0.026, ny - 0.02, 0.5, 0.005, 2), rag=0.45, ragn=3.5, kind="cloth", rough=0.95, lo=250, seed=8, top=True); B0 = settle(c, len(c.parts) - 1, 900)
    for i in range(9): a = i / 9 * 6.283 + 0.2; r = 0.215; p = V([math.sin(a) * r, 0.56 - 0.05 * (i % 3), math.cos(a) * r * 0.88]); rip(c, p, 0.42 + 0.08 * (i % 2), 0.042, "#4b4742" if i % 2 else "#2c2a28", (0, 11 if a < 3.14 else 14), (math.sin(a), 0, math.cos(a)), tint=0, kind="cloth", lo=8 if i % 2 else 0, sway=0.09)
    girdle(c, B0, hy + 0.125, -180, 180, 0.011, "#5d4a33", 18, dy=lambda t: 0.012 * math.sin(t * 2)); girdle(c, B0, hy + 0.09, -180, 180, 0.011, "#6b563c", 18)
    for x, l in ((0.02, 0.3), (0.05, 0.22)): c.tube([V([x, hy + 0.11, 0.105]), V([x + 0.02, hy + 0.11 - l * 0.5, 0.145]), V([x + 0.012, hy + 0.11 - l, 0.175])], [0.007, 0.008, 0.013], "#6b563c", (0, 11), seg=4, wash=0, lo=0)
    # two patches sewn on, one scorched
    for x, y, w, col in ((-0.07, cy + 0.03, 0.036, "#7b7468"), (0.075, hy - 0.2, 0.045, "#5b5148")): sewn(c, B0, x, y, w, w * 1.2, col, "torso", False, 6, thread="#2c2722")
    # the brass collar, the stem that bends over, and the cone that hangs from it with its mouth to the ground
    c.lathe([(0.06, -0.012), (0.074, 0.0), (0.074, 0.022), (0.056, 0.034), (0.03, 0.04)], brass, 3, [0, ny + 0.035, 0], seg=14, metal=0.45, rough=0.3, kind="metal", wash=0, lo=0)
    S = curve3([[0, ny + 0.05, 0], [0, ny + 0.19, -0.05], [0, ny + 0.36, -0.055], [0, ny + 0.475, 0.02], [0, ny + 0.47, 0.115], [0, ny + 0.405, 0.165]], 11); bind = lambda v: (lambda t: np.stack([t if i == 3 else 1 - t if i == 4 else 0 * t for i in range(17)], 1))(ss(ny + 0.2, ny + 0.06, v[:, 1]))
    c.tube(S, [0.03, 0.024, 0.0205, 0.0195, 0.0195, 0.0195, 0.0195, 0.0195, 0.02, 0.022, 0.026], brass, bind, seg=8, metal=0.45, rough=0.3, kind="metal", lo=0, wash=0); c.low.append(lambda q_: q_.tube([S[0], S[3], S[6], S[8], S[10]], [0.032, 0.026, 0.026, 0.026, 0.03], brass, bind, seg=4, metal=0.35, rough=0.35, kind="metal", wash=0))
    for i in (3, 8): c.sculpt(ell(S[i], 0.031), 44, brass, 4, vox=0.011, metal=0.45, rough=0.3, kind="metal", lo=0, wash=0)

    def horn(q_, base, ax, o, k, seg, prof, lo=None, **kw):
        """an open cone from base along ax, black inside"""
        ax = ax / np.linalg.norm(ax); x_ = np.cross(ax, V([1, 0, 0.001])); x_ /= np.linalg.norm(x_); y_ = np.cross(ax, x_); n = len(prof); T = np.linspace(0, 6.2832, seg, endpoint=False)
        vs = np.concatenate([base + ax * y * k + (np.sin(T) * r * k)[:, None] * x_ + (np.cos(T) * r * k)[:, None] * y_ for r, y in prof]); F = [t for i in range(n - 1) for j in range(seg) for t in ((i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg), (i * seg + j, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j))]
        a, b, e = vs[F[seg * 2][0]], vs[F[seg * 2][1]], vs[F[seg * 2][2]]; c0 = base + ax * ((a + b + e) / 3 - base).dot(ax)
        if np.cross(b - a, e - a) @ ((a + b + e) / 3 - c0) < 0: F = [t[::-1] for t in F]
        row = np.repeat(np.arange(n), seg); inn, rim = (n - 2, n - 4) if n > 5 else (n - 1, 99); glow = lambda v: np.where(row == n - 1, 0.5, 0.0) + kw.get("shine", 0) * (row < inn)
        col = lambda v: np.where((row == n - 1)[:, None], hexc("#c4521a"), brass(v) * np.where(row >= inn, 0.12, np.where(row >= rim, 1.25, 1))[:, None])
        q_.add(vs, F, col, o, metal=0.4, rough=0.28, kind="metal", crease=50, wash=0, emis=glow, **({"lo": 0} if lo is None else {}))
        if lo is None: c.parts[-1]["keep"] = True
    FULL = [(0.014, -0.012), (0.034, 0.012), (0.052, 0.06), (0.077, 0.14), (0.108, 0.215), (0.136, 0.262), (0.146, 0.27), (0.138, 0.277), (0.12, 0.255), (0.03, 0.09)]; LOW = [(0.02, -0.01), (0.075, 0.14), (0.148, 0.275), (0.03, 0.09)]
    top, hang = S[10], V([0, -0.86, 0.5]); horn(c, top, hang, 4, 1.12, 26, FULL, shine=0.05); c.low.append(lambda q_: horn(q_, top, hang, 4, 1.15, 8, LOW, 1, shine=0.1))
    # smoke: one thread that gets out past the rim and climbs
    m0 = top + hang * 0.3 + V([0.1, 0, 0.06]); SM = [m0, m0 + V([0.035, 0.09, 0.03]), m0 + V([-0.005, 0.2, 0.02]), m0 + V([0.03, 0.32, -0.02]), m0 + V([-0.005, 0.44, -0.05]), m0 + V([0.02, 0.56, -0.09])]
    c.tube(curve3(SM, 13), [0.003, 0.007, 0.0095, 0.011, 0.011, 0.0105, 0.01, 0.009, 0.0078, 0.0065, 0.005, 0.0035, 0.001], "#a7a9ab", 4, seg=5, rough=1.0, emis=0.12, wash=0, lo=0); c.parts[-1]["keep"] = True
    # thin arms in the same cloth, bound at the wrist, a rod and a cone for each hand. The right one is the bigger: that is the one it lifts to a lamp
    for s in (1, -1):
        arm(c, s, (0.058, 0.040, 0.035), lambda v: canvas(v, 1.4), 0.9, lo=34, tint=0, kind="cloth", seed=3 + s, flare=1.15, rag=0.04)
        q, d, f, o = held(c, s); w = J[o]; k = 1.0 if s < 0 else 0.74; m = q + d * (0.27 if s < 0 else 0.17)
        for i in range(3): p = w - d * (0.075 - 0.022 * i); c.tube([p - d * 0.008, p, p + d * 0.008], [0.036, 0.041, 0.036], "#5d4a33", o - 1, seg=8, kind="cloth", wash=0, lo=0)
        c.tube([w - d * 0.05, w + d * 0.02, q + d * 0.02, q + (m - q) * 0.6, m, m + f * 0.05 * k + d * 0.02], [0.03, 0.026, 0.018, 0.0155, 0.0155, 0.02], brass, o, seg=7, metal=0.45, rough=0.3, kind="metal", lo=0, wash=0); c.low.append(lambda q_, w=w, m=m, o=o: q_.tube([w, m], [0.028, 0.022], brass, o, seg=4, metal=0.3, rough=0.35, wash=0))
        base, ax = m + f * 0.02, d * 0.35 + f * 0.94; horn(c, base, ax, o, 0.98 * k, 20, FULL, shine=0.05); c.low.append(lambda q_, base=base, ax=ax, o=o, k=k: horn(q_, base, ax, o, k, 8, LOW, 1, shine=0.1))
        trouser(c, s, (0.062, 0.046, 0.042), "#3a3733", 0.92, seed=s, lo=16); shoe(c, s, "#2b2826", 1.05, tris=90, lo=14)
    return fit(c, 4980)


LO.update(waxer=940, wether=950, tether=940, kettle=940, stilt=940, moth=120, halves=940, half_a=460, half_b=460, snuffer=900)
