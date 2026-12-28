"""The four Ringers and the people they bring home."""
from cast import *  # noqa
import looks
from cast import BUILD, person  # noqa

TAU_ = 2 * math.pi
shade_ = looks.shade


@person
def mara():
    J = skel(1.72, sh=0.18)
    c = Figure("mara", J)
    OC, TR = "#d8983a", "#6e3a20"; coat, trim = cloth_tone(OC, low=0.5), cloth_tone(TR, var=0.1)
    ny, sy, hy, cy = J[3][1], J[5][1], J[0][1], J[2][1]
    f = looks.mara(c); h, P = f.c, f.P
    # the bodice: cut close, double breasted, with a waist
    w, d, sx = 0.166, 0.118, J[5][0]; ov = -0.40; wy = hy + 0.095
    prof = trunk(ny, sy, sx, w, d) + [(cy - 0.03, w * 0.93, d * 1.04, 0.008), (wy + 0.05, 0.134, d * 0.92, 0.006), (wy, 0.128, d * 0.88, 0.004), (wy - 0.05, 0.142, d * 0.98, 0.002), (hy - 0.02, 0.160, d * 1.08, 0)]
    T = ring_t(17, (ov, 2.55, -2.55))
    def fold(t, y, u):
        r = 0.0028 * np.sin(t * 11 + 1.5 * np.sin(y * 30)) * gauss(y, wy + 0.028, 0.028)
        r = r + 0.0060 * (ss(ov - 0.012, ov + 0.004, t) * (1 - ss(0.5, 1.2, t))) * ss(ny - 0.05, ny - 0.1, y)
        return r + 0.0055 * gauss(np.abs(t), 0.55, 0.42) * gauss(y, cy + 0.045, 0.06)
    G = shell(None, prof, T, 15, disp_=fold)
    C = gpaint(G, T, coat, (2.55, -2.55), seam=0.66); C[:, np.abs(T - ov) < 1e-6] = hexc(TR)
    C[(np.abs(T)[None] < 0.27) & (G[..., 1] > cy + 0.0)] = hexc("#ecdcb8")      # the shirt in the opening
    sheet(c, G, C, "torso", closed=True, caps=(True, False), kind="cloth", crease=80, wear=0.5)
    BG, BT = G, T
    # skirts: one long sweep from the waist, open in front, a crisp dark hem
    hem = 0.5
    def skirt(y0, hem, r0, z0, r1, z1, g0, g1, n, rows, amp, k, band, sd):
        ty = lambda U_: (lambda g: g + (2 * math.pi - 2 * g) * np.linspace(0, 1, n)[None])((g0 + (g1 - g0) * U_ ** 0.9)[:, None])
        def fo(t, y, u):
            q = np.cos((t - math.pi) * k); return amp * (u ** 1.1) * (np.sign(q) * np.abs(q) ** 0.8) - 0.03 * gauss(t, math.pi, 0.05) * u ** 0.6
        ys = list(np.linspace(y0, hem + band + 0.004, rows)) + [hem + band - 0.001, hem + 0.004, hem]
        P = [(y0, r0, z0, 0), (y0 - 0.06, r0 + (r1 - r0) * 0.36, z0 + (z1 - z0) * 0.36, 0), (y0 + (hem - y0) * 0.55, r0 + (r1 - r0) * 0.74, z0 + (z1 - z0) * 0.74, 0), (hem, r1, z1, 0)]
        G = shell(None, P, ty, ys, disp_=fo); m = len(ys)
        G[-3:-1] += (gnormals(G, False) * (ss(0, 2, np.minimum(np.arange(n), n - 1 - np.arange(n))))[None, :, None] * (0.0030 if gnormals(G, False)[m // 2, n // 2] @ (G[m // 2, n // 2] * V([1, 0, 1])) > 0 else -0.0030))[-3:-1]
        v = G.reshape(-1, 3); C = coat(v).reshape(G.shape); tr = trim(v).reshape(G.shape); C[-3:] = tr[-3:]; C[-4] *= 0.85
        C[:, 0] = tr[:, 0]; C[:, -1] = tr[:, -1]
        sheet(c, G, C, "skirt0.75", thick=0.009, back=(0, (len(ys) - 4) // 2, -1), inner="#4a2a1a", kind="cloth", crease=75, ref=V([0, (y0 + hem) / 2, 0]), wear=0.7); return G, ty(np.linspace(0, 1, 3))[0]
    SG, ST = skirt(wy - 0.002, hem, 0.131, 0.106, 0.232, 0.176, 0.05, 0.24, 25, 6, 0.0085, 6, 0.024, 0.4)
    for s in (1, -1): patch(c, SG, ST, *sorted((s * 0.95, s * 1.62)), wy - 0.105, wy - 0.070, TR, "skirt0.75", n=(3, 7), round_=0.012, lift=0.008, thick=0.005)
    # broad lapels, dark, with a gold cord; a collar with points
    for s in (1, -1):
        laid(c, BG, BT, [(ny - 0.012, s * 0.30, s * 0.86, 0.0), (sy - 0.02, s * 0.20, s * 0.98, -0.006), (sy - 0.045, s * 0.17, s * 1.06, -0.020), (cy + 0.075, s * 0.12, s * 0.74, 0.0), (cy - 0.01, s * 0.03, s * 0.44, 0.0), (wy + 0.075, -0.02 + s * 0.02, s * 0.10, 0.0)], TR, "torso_noarm", lift=0.008 + 0.003 * (s > 0), thick=0.006, n=6, edge="#d8a04a", er=0.0024, roll=0.004, m=11, rough=0.6)
    T = np.linspace(0.34, 2 * math.pi - 0.34, 13); K = []
    fr = np.exp(-(np.minimum(T, 2 * math.pi - T) / 0.55) ** 2); p = J[3]
    for r, y, q in ((0.090, 0.006, 0), (0.096, 0.030, 0), (0.105, 0.028, 0.15), (0.120, 0.004, 0.6), (0.129, -0.018, 1), (0.130, -0.023, 1)): K.append(np.stack([np.sin(T) * r, p[1] + y - 0.046 * fr * q, np.cos(T) * r * 0.95 + 0.004 * q + 0.016 * fr * q], 1))
    cc = trim(np.array(K).reshape(-1, 3)).reshape(6, 13, 3); cc[4] *= 1.2; cc[5] *= 0.8
    sheet(c, K, cc, (2, 3), thick=0.007, back=(0, -1), wear=0.3, kind="cloth", crease=70, ref=p + V([0, 0.03, 0]))
    knit_scarf(c, 0.080, "#f0e0b8", 0.024, wraps=2, y=0.040, stripe="#c4532c", tails=[([p + V([0.030, 0.036, 0.088]), p + V([0.040, -0.030, 0.122]), p + V([0.046, -0.100, 0.144]), p + V([0.050, -0.165, 0.152])], 0.030, (1, 2))])
    c.blob(ell(p + V([0.028, 0.034, 0.094]), (0.024, 0.022, 0.016)), 50, "#f0e0b8", (2, 3), vox=0.009, kind="knit", crease=90)
    for i in range(3):   # two rows of brass buttons that close in on the waist
        for t in (-1, 1): q, N = on_grid(BG, BT, None, t * (0.50 - 0.10 * i), wy + 0.125 - i * 0.043); button(c, q + N * 0.001, N, 0.0135, "torso_noarm", "#dca24a", 10)
    for s in (1, -1):
        A_ = arms(c, s, (0.074, 0.062, 0.05), coat, to=0.80)
        cf = cuffs(c, s, 0.05, trim, l=0.075, flare=1.26, line="#d8a04a", seg=12)
        cuff_buttons(c, s, cf)   # shoulder tab
        ribbon(c, [[s * 0.088, sy + 0.064, -0.006], [s * 0.130, sy + 0.054, -0.004], [s * 0.178, sy + 0.051, -0.002], [s * 0.216, sy + 0.030, 0.0]], [0.016, 0.019, 0.021, 0.018], 0.006, TR, (2, 5 if s > 0 else 8), n=5, ref=[[s * 0.2, 1, 0], [s * 0.2, 1, 0], [s * 0.35, 1, 0], [s * 0.9, 1, 0]], kind="cloth", edge=1.2)
        button(c, [s * 0.106, sy + 0.068, -0.005], (s * 0.2, 1, 0.01), 0.009, "torso", seg=8)
        hands(c, s, "#6b442a", 1.15, trim="#8a5a34")
        legs_(c, s, (0.090, 0.068, 0.054), cloth_tone("#5a4c3c"), to=0.36)
        boots(c, s, "#8a4524", 1.10, top=0.40, straps=(0.30,), cuff="#6a3018", w=0.96)
    belts(c, SG * V([1.0, 1, 1.0]) if False else BG * V([1.06, 1, 1.06]), BT, wy - 0.004, LEATHER, h=0.019, bw=0.050)
    # satchel strap, pack and the tram bell
    for s in (1, -1): q = [on_grid(BG, BT, None, s * t, y, 0.004) for t, y in ((0.62, sy - 0.03), (0.74, sy + 0.012))]; ribbon(c, [a for a, _ in q] + [[s * 0.100, sy + 0.064, 0.012], [s * 0.098, sy + 0.064, -0.040], [s * 0.088, sy + 0.028, -0.112], [s * 0.074, cy + 0.17, -0.150]], 0.0135, 0.005, "#5e381e", "torso_noarm", n=12, ref=[b_ for _, b_ in q] + [[0, 1, 0.3], [0, 1, -0.3], [0, 0.6, -1], [0, 0, -1]])
    y = cy
    c.box([0, y + 0.03, -0.157], [0.2, 0.27, 0.06], cloth_tone(LEATHER, var=0.12), "torso_noarm", bevel=0.02, kind="leather", rough=0.55, crease=50)
    X = np.linspace(-1, 1, 7); R = [[V([x * 0.106 * k, y + yy - 0.02 * (yy < 0.05) * (1 - x * x), z]) for x in X] for yy, z, k in ((0.165, -0.13, 1), (0.176, -0.16, 1), (0.16, -0.193, 1), (0.1, -0.197, 1.0), (0.045, -0.194, 0.97))]
    cc = np.tile(hexc("#7a4c2a"), (5, 7, 1)); cc[-1] *= 0.7; cc[:, 0] *= 0.7; cc[:, -1] *= 0.7
    sheet(c, R, cc, "torso_noarm", thick=0.007, back=(-1,), ref=V([0, y, -0.12]), wear=0, kind="leather", rough=0.5, crease=60)
    for s in (1, -1): ribbon(c, [[s * 0.055, y + 0.17, -0.18], [s * 0.055, y + 0.1, -0.204], [s * 0.055, y - 0.02, -0.196]], 0.011, 0.005, "#4a2a16", "torso_noarm", n=3, ref=[[0, 1, -1], [0, 0, -1], [0, 0, -1]]); button(c, [s * 0.055, y + 0.03, -0.203], (0, 0, -1), 0.009, "torso_noarm")
    c.bell([0, y - 0.10, -0.245], 0.125, "torso_noarm", BRONZE, (-8, 0, 0), 16)
    ribbon(c, [[0, y + 0.06, -0.2], [0.012, y + 0.085, -0.235], [0, y + 0.062, -0.262], [-0.012, y + 0.085, -0.235], [0, y + 0.06, -0.2]], 0.01, 0.005, LEATHER, "torso_noarm", n=8, ref=[0, y + 0.06, -0.235])
    return c


@person
def wren():
    J = skel(1.64, sh=0.165, hip=0.09)
    c = Figure("wren", J)
    RED, CREAM, k = "#b8432a", "#e6d6b0", 1.18; red, cream = cloth_tone(RED, var=0.09, f=7), cloth_tone(CREAM, low=0.55)
    ny, sy, hy, cy = J[3][1], J[5][1], J[0][1], J[2][1]
    f = looks.wren(c); h, P = f.c, f.P
    # neckerchief pulled down under the chin
    T = np.linspace(0, 2 * math.pi, 18, endpoint=False); fr = np.exp(-(np.minimum(T, 2 * math.pi - T) / 0.8) ** 2); K = []
    for y, r, q in ((-0.108, 0.055, 0), (-0.111, 0.062, 0.2), (-0.119, 0.068, 0.35), (-0.128, 0.066, 0.45), (-0.138, 0.07, 0.6), (-0.165, 0.066, 0.7)): K.append([P(math.sin(t) * r, y - 0.006 * e * q + 0.004 * math.sin(t * 5 + y * 130) - 0.012 * (1 - e) * (q == 0), math.cos(t) * r * 0.95 + 0.004 + 0.018 * e) for t, e in zip(T, fr)])
    sheet(c, K, cloth_tone(CREAM), (3, 4), closed=True, kind="cloth", crease=80, wear=1.2)
    # hood: rings from the rolled rim back to a soft point
    T = np.linspace(0, 2 * math.pi, 24, endpoint=False); s_, c_ = np.sin(T), np.cos(T); G = []
    rows = [(0.032, 0.087, 0.104, 0.132, 0.0), (0.043, 0.091, 0.110, 0.136, 0.0), (0.050, 0.098, 0.121, 0.139, 0.0), (0.045, 0.105, 0.129, 0.146, 0.0), (0.039, 0.106, 0.130, 0.147, 0.0), (0.012, 0.111, 0.137, 0.151, 0.4), (-0.025, 0.114, 0.139, 0.153, 0.8), (-0.075, 0.107, 0.126, 0.152, 1.0), (-0.115, 0.082, 0.097, 0.135, 1.0), (-0.145, 0.05, 0.066, 0.075, 1.0), (-0.178, 0.022, 0.034, 0.02, 0.6)]
    for i, (z, rx, rt, rb, q) in enumerate(rows):
        fo = 1 + q * (0.03 * np.sin(T * 7 + z * 40) + 0.02 * np.sin(T * 4 + 1)); yy = np.where(c_ > 0, rt, rb) * c_ * fo + (0.008 * np.exp(-(np.minimum(T, 2 * math.pi - T) / 0.35) ** 2) if i < 5 else 0)
        G.append(np.stack([s_ * rx * (1 + 0.1 * np.maximum(0, -c_)) * fo, yy, z + 0 * c_ + (0.012 * c_ - 0.03 * np.maximum(0, -c_) if i < 6 else 0)], 1))
    G = np.array(G); v = f.W(G.reshape(-1, 3)); C = red(v).reshape(G.shape); C[:2] = hexc("#4a1d16"); C[2] *= 1.2; C[3] *= 0.95; C[4] *= 0.55; C[:, 0, :][5:] *= 0.72
    sheet(c, v.reshape(G.shape), C, (3, 4), closed=True, thick=0.009, back=(0, 5, 7, 8, -1), inner="#3e1712", caps=(False, True), kind="cloth", crease=75, rough=0.9, ref=h, wear=1.0)
    c.parts[-1]["keep"] = True
    # cowl at the neck
    T = np.linspace(0, 2 * math.pi, 22, endpoint=False)
    def cw(t, y, u): return 0.007 * np.sin(u * 19 + 0.8 * np.sin(t * 2 + 0.5)) * (0.7 + 0.3 * np.sin(t * 3 + 1))
    G = shell(None, [(ny + 0.1, 0.098, 0.105, 0.012), (ny + 0.05, 0.121, 0.123, 0.01), (ny + 0.012, 0.14, 0.13, 0.004), (ny - 0.025, 0.158, 0.135, 0.0)], T, 9, power=2.05, disp_=cw); G[..., 1] -= 0.045 * np.cos(T)[None] * np.linspace(1, 0.4, 9)[:, None]
    sheet(c, G, red, (2, 3), closed=True, kind="cloth", crease=80, rough=0.9, wear=1.1)
    # shoulder cape with neat points
    T = np.sort(np.concatenate([np.linspace(0.02, 2 * math.pi - 0.02, 33)]))
    prof = [(ny + 0.03, 0.1, 0.1, -0.01), (ny - 0.035, 0.165, 0.125, -0.008), (ny - 0.085, 0.225, 0.155, -0.005), (ny - 0.2, 0.262, 0.185, 0), (ny - 0.3, 0.285, 0.21, -0.005), (ny - 0.335, 0.29, 0.216, -0.01)]
    ys = [ny + 0.0, ny - 0.035, ny - 0.08, ny - 0.14, ny - 0.21, ny - 0.27, ny - 0.311, ny - 0.316, ny - 0.335]
    def cf(t, y, u):
        a = np.clip((ny + 0.03 - y) / 0.365, 0, 1); q = np.sin(7 * t + 0.6); return (0.085 * a * q - 0.1 * a * np.exp(-(np.minimum(t, 2 * math.pi - t) / 0.12) ** 2)) * 0.235
    G = shell(None, prof, T, ys, power=2.0, disp_=cf); dag = 0.075 * (0.5 - 0.5 * np.cos(T)) ** 2 - 0.022 + 0.030 * np.exp(-(np.minimum(T, 2 * math.pi - T) / 0.5) ** 2) - 0.075 * np.exp(-((np.minimum(T, 2 * math.pi - T) - 1.62) / 0.52) ** 2); G[-4:, :, 1] -= dag[None] * np.array([0.6, 1, 1, 1])[:, None]
    C = red(G.reshape(-1, 3)).reshape(G.shape); C[-1] *= 0.8; C[-2] *= 1.15; C[-3] *= 0.5; C[:, 0] *= 0.6; C[:, -1] *= 0.6
    C[-3:] = hexc("#8c5a30"); C[-3] *= 0.8
    sheet(c, G, C, lambda v: c.w_torso(v), thick=0.008, inner="#4a1d16", back=(0, 4, -1), kind="cloth", crease=75, rough=0.9, wear=0.9); CG, CT = G, T
    q = V([0, ny - 0.052, 0.139]); c.lathe([(0.001, 0.014), (0.012, 0.012), (0.015, 0.007), (0.025, 0.006), (0.028, 0.0)], BRONZE, 2, q, (64, 0, 0), 10, rough=0.3, metal=0.75, kind="metal", crease=40)
    for s in (1, -1): ribbon(c, [q + V([s * 0.02, 0.0, 0.0]), q + V([s * 0.052, 0.012, -0.004]), q + V([s * 0.08, 0.02, -0.018])], 0.009, 0.005, LEATHER, 2, ref=[0, q[1] - 0.05, 0])
    # tunic, belted, slit at the sides
    w, d, hem = 0.15, 0.105, hy - 0.17
    prof = [(sy - 0.06, w * 1.0, d * 1.0, 0.004), (cy - 0.02, w * 0.97, d * 1.03, 0.008), ((cy + hy) / 2 + 0.03, 0.128, d * 0.97, 0.006), (hy + 0.055, 0.121, d * 0.93, 0), (hy - 0.02, 0.153, d * 1.14, 0), (hy - 0.08, 0.172, d * 1.26, 0), (hem, 0.186, 0.144, 0)]
    T = ring_t(18, (0.0,))
    def fo(t, y, u): return 0.005 * np.sin(t * 12 + 2 * np.sin(y * 30)) * gauss(y, hy + 0.05, 0.05) + 0.006 * np.sin(t * 6 + 0.8) * ss(hy, hem, y) + 0.003 * np.sin(np.abs(t) * 6 - (y - cy) * 50) * gauss(y, cy, 0.09)
    ys = [sy - 0.09, cy - 0.02, cy - 0.07, hy + 0.11, hy + 0.075, hy + 0.045, hy + 0.015, hy - 0.035, hy - 0.09, hem + 0.032, hem + 0.028, hem + 0.003, hem]
    G = shell(None, prof, T, ys, disp_=fo); G[-3:-1, :, [0, 2]] *= 1.018; sl = np.exp(-((np.abs(T) - 1.45) / 0.22) ** 2); G[-4:, :, 1] += (sl * 0.075)[None] * np.array([0.5, 0.95, 1, 1])[:, None]
    C = gpaint(G, T, cream, (0.0,)); C[-3:] = hexc("#8c5a30") * 1.0; C[-3] *= 0.7; C[-4] *= 0.8
    sheet(c, G, C, "skirt0.8", closed=True, thick=0.007, inner="#6a5638", back=(-4, -1), kind="cloth", crease=78); BG, BT = G, T
    for i in range(4):   # laced front
        a, N = on_grid(BG, BT, None, -0.12, hy + 0.092 + i * 0.026, 0.003); b, _ = on_grid(BG, BT, None, 0.12, hy + 0.108 + i * 0.026, 0.003)
        for x, y in ((a, b), (a * V([-1, 1, 1]), b * V([-1, 1, 1]))): pipe(c, [x, y], [0.0024, 0.0024], "#6e3b22", "torso", seg=3, caps=(False, False), kind="leather")
    belts(c, BG, BT, hy + 0.052, LEATHER, h=0.024, seg=20, bw=0.054)
    belts(c, BG, BT, hy + 0.0, "#5e381e", h=0.012, t=0.005, bind="skirt0.8", buck=False, sag=0.02, seg=20)
    for s in (1, -1):
        a_, e_ = J[5 if s > 0 else 8], J[6 if s > 0 else 9]; ln, up = cloth_tone("#a8926a", low=0.0), e_ - a_   # the upper arm is red, as the cape falls over it when it is raised
        arms(c, s, (0.058, 0.05, 0.04), lambda v, a_=a_, up=up: np.where((((v - a_) @ up) / (up @ up) < 0.56)[:, None], red(v), ln(v)), seg=9, rows=11, to=0.6, drop=True)
        o = 6 if s > 0 else 9; e, wr = J[o], J[o + 1]; dd = wr - e; L = "#7a4a28"
        pipe(c, [e + dd * 0.22, e + dd * 0.235, e + dd * 0.6, e + dd * 0.97, e + dd * 1.0], [0.045, 0.0515, 0.0475, 0.0415, 0.036], lambda v: hexc(L) * (0.88 + 0.2 * vnoise(v, 30, 2))[:, None], o, seg=10, caps=(False, False), kind="leather", rough=0.55, crease=50)
        for t in (0.32, 0.52, 0.72, 0.9): pipe(c, [e + dd * (t - 0.035), e + dd * t, e + dd * (t + 0.035)], [0.0505 - t * 0.011, 0.056 - t * 0.011, 0.0495 - t * 0.011], hexc(L) * 0.62, o, seg=9, caps=(False, False), kind="leather", rough=0.5, crease=50)
        hands(c, s, L, 1.02, trim="#5a3018")
        legs_(c, s, (0.082, 0.060, 0.049), cloth_tone("#6b5a48"), to=0.30)
        boots(c, s, "#6e3b22", 1.0, top=0.405, w=0.92, cuff="#8a5230", straps=(0.15, 0.33), laces=None)
    # quiver on a cross strap
    y = cy; a0, a1 = V([0.1, y - 0.24, -0.185]), V([-0.09, y + 0.15, -0.225])
    qv = lambda v: hexc("#8a5228") * (0.85 + 0.25 * vnoise(v, 26, 2))[:, None]
    pipe(c, [a0 - (a1 - a0) * 0.02, a0, a0 * 0.5 + a1 * 0.5 + V([-0.012, 0, -0.008]), a1], [(0.034, 0.026), (0.047, 0.036), (0.056, 0.043), (0.061, 0.048)], qv, "torso_noarm", seg=10, n=5, caps=(True, False), kind="leather", rough=0.55, crease=60)
    for t in (0.12, 0.62, 0.97): b = a0 + (a1 - a0) * t; dq = (a1 - a0) * 0.028; r0 = 0.049 + 0.0125 * t; pipe(c, [b - dq, b - dq * 0.7, b + dq * 0.7, b + dq], [(r0, r0 * 0.78), (r0 + 0.006, r0 * 0.78 + 0.006), (r0 + 0.006, r0 * 0.78 + 0.006), (r0 - 0.004, r0 * 0.78 - 0.004)], "#5e381e", "torso_noarm", seg=10, caps=(False, False), kind="leather", crease=50)
    pipe(c, [a1 - (a1 - a0) * 0.03, a1 - (a1 - a0) * 0.025], [(0.058, 0.045), (0.001, 0.001)], "#1c100a", "torso_noarm", seg=8, caps=(False, False))
    dq = (a1 - a0) / np.linalg.norm(a1 - a0)
    for i, (dx, dz) in enumerate([(0, 0), (0.03, 0.012), (-0.026, 0.018), (0.01, -0.024), (-0.026, -0.016)]):
        a = a1 + V([dx, 0, dz]) - dq * 0.03; b = a + dq * (0.17 + 0.022 * (i % 3)) + V([dx * 0.5, 0, dz * 0.6]); pipe(c, [a, b], [0.0042, 0.0042], "#cbb38a", "torso_noarm", seg=4, caps=(False, True))
        for r in (0, 90):
            M = frame_to(dq); x = M[:, 0] * math.cos(math.radians(r + i * 35)) + M[:, 1] * math.sin(math.radians(r + i * 35)); col = [CREAM, "#c4532c", BRONZE][i % 3]
            vs = [b - dq * 0.012, b - dq * 0.02 + x * 0.021, b - dq * 0.058 + x * 0.021, b - dq * 0.076, b - dq * 0.058 - x * 0.021, b - dq * 0.02 - x * 0.021]; F = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]
            c.add(vs, F + [t[::-1] for t in F], col, "torso_noarm", crease=20, rough=0.9)
    q, N = on_grid(BG, BT, None, 0.8, hy - 0.005); pouch(c, q + N * 0.022, (N[0], 0, N[2]), (0.072, 0.08, 0.036), "#96602a", (0, 11))
    return c


@person
def odell():
    J = skel(1.86, sh=0.225, hip=0.115)
    c = Figure("odell", J)
    WINE, CREAM, k = "#8e3430", "#ecdfc0", 1.24; wine, cream = cloth_tone(WINE, low=0.55, var=0.05), cloth_tone(CREAM, low=0.0, var=0.04)
    ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]
    f = looks.odell(c); h, P = f.c, f.P
    # shirt and body
    sx = J[5][0]; wy = hy + 0.085
    prof = trunk(ny, sy, sx * 0.94, 0.200, 0.142, neck=0.074) + [(cy - 0.04, 0.198, 0.156, 0.010), (wy + 0.06, 0.182, 0.150, 0.012), (wy, 0.176, 0.146, 0.010), *pelvis(c, 0.112, 0.134)]
    T = np.linspace(-math.pi, math.pi, 22, endpoint=False); BG = shell(None, prof, T, 17); BT = T
    U_ = BG * V([0.98, 1, 0.975]); C = cream(U_.reshape(-1, 3)).reshape(U_.shape); C[U_[..., 1] < wy + 0.01] = hexc("#4a4342")
    sheet(c, U_, C, "torso", closed=True, caps=(True, True), kind="cloth", crease=80)
    # waistcoat with a deep neck and two points
    A = np.linspace(-1.2, 1.2, 13); R = []; ac = np.abs(A)
    top = np.interp(ac, [0, 0.1, 0.62, 1.2], [cy - 0.045, cy - 0.03, sy - 0.0, sy - 0.02]); bot = wy - 0.030 - 0.060 * gauss(ac, 0.27, 0.20)
    for u in np.linspace(0, 1, 8): R.append([on_grid(BG, BT, None, a, tp + (bt - tp) * u, 0.008 + 0.0035 * (0 <= a < 0.5) + 0.0025 * math.sin(a * 7 + u * 9) * u * (1 - u) * 3)[0] for a, tp, bt in zip(A, top, bot)])
    R = np.array(R); C = hexc("#a8772e") * (0.92 + 0.12 * vnoise(R.reshape(-1, 3), 30, 1))[:, None]; C = C.reshape(R.shape); C = C * (1 + 0.13 * np.sign(np.sin(np.arange(13) * math.pi + 0.5)))[None, :, None]; C[0] *= 0.7; C[-1] *= 0.68; C[:, 6] *= 0.6
    sheet(c, R, C, "torso_noarm", thick=0.007, back=(0, -1), kind="cloth", rough=0.6, crease=70, wear=1.0)
    for i in range(5): q, N = on_grid(BG, BT, None, 0.0, cy - 0.060 - i * 0.050, 0.013); button(c, q, N, 0.0120, seg=10, col="#e0a850")
    for q_ in (0, -1): pipe(c, R[q_] + 0, [0.0028] * 2, "#e0b45a", "torso_noarm", seg=5, n=26, crease=120, kind="metal", metal=0.4, rough=0.4)
    ch_ = [on_grid(BG, BT, None, a, y, 0.02)[0] for a, y in ((0.1, my + 0.02), (0.3, my - 0.03), (0.55, my - 0.045), (0.8, my - 0.005))]
    pipe(c, ch_, [0.005, 0.006], lambda v: hexc("#e0a850") * (0.75 + 0.35 * (np.arange(len(v)) // 4 % 2))[:, None], "torso_noarm", seg=4, n=9, kind="metal", metal=0.8, rough=0.3)
    patch(c, BG, BT, 0.68, 0.98, my - 0.04, my - 0.004, "#8a5f22", "torso_noarm", n=(2, 4), lift=0.014, line=0.7)
    # cravat
    pipe(c, [J[3] + V([math.sin(a) * 0.088, 0.028 - 0.012 * math.cos(a) + 0.004 * math.sin(a * 3), math.cos(a) * 0.084 + 0.004]) for a in np.linspace(0, 2 * math.pi, 13)], [(0.013, 0.026)], cream, (2, 3), seg=6, ref=(0, 1, 0), caps=(False, False), kind="cloth", bump=lambda t, u: 0.12 * np.sin(u * 60))
    y0 = ny + 0.01; X = np.linspace(-1, 1, 9); R = []
    for u, w in ((0, 0.028), (0.16, 0.05), (0.4, 0.066), (0.7, 0.07), (0.95, 0.052), (1, 0.05)):
        y = y0 - 0.2 * u; R.append([V([x * w, y - 0.012 * abs(x) * u, np.interp(y, [cy - 0.02, sy - 0.02, ny], [0.182, 0.158, 0.098]) + (0.03 * math.sin(min(1, u * 1.25) * math.pi) + 0.012) * (1 - x * x) + 0.006 * math.cos(x * 11) * (0.4 + u)]) for x in X])
    sheet(c, R, CREAM, "torso_noarm", kind="cloth", crease=85, wear=1.2, ref=[0, y0 - 0.1, 0]); c.parts[-1]["keep"] = True
    c.lathe([(0.001, 0.011), (0.008, 0.009), (0.0105, 0.004), (0.015, 0.0)], lambda v: np.where((np.arange(len(v)) < 16)[:, None], hexc("#b8322a"), hexc("#d9a048")), "torso_noarm", [0, y0 - 0.045, 0.166], (70, 0, 0), 8, rough=0.2, metal=0.3, kind="metal")
    # tailcoat: one sheet from edge to edge with a lining
    rr = curve([(ny + 0.004, 0.094, 0.092, -0.008, 0.66), (sy + 0.050, sx * 0.72, 0.096, -0.012, 0.60), (sy + 0.028, sx * 0.90, 0.122, -0.010, 0.58), (sy - 0.014, sx * 0.99, 0.148, -0.005, 0.60), (sy - 0.09, 0.232, 0.170, 0.002, 0.64), (cy - 0.04, 0.222, 0.174, 0.004, 0.74), (wy + 0.05, 0.202, 0.166, 0.006, 0.88), (wy - 0.005, 0.196, 0.162, 0.004, 1.06), (hy - 0.03, 0.210, 0.174, -0.004, 1.50), (hy - 0.16, 0.226, 0.196, -0.020, 1.84), (hy - 0.34, 0.236, 0.216, -0.040, 2.00), (hy - 0.54, 0.236, 0.232, -0.058, 2.10)], 17)
    rr = np.vstack([rr[:-1], rr[-2:-1] * 0.36 + rr[-1:] * 0.64, rr[-1:]]); n = 25; G = []; V_ = np.linspace(0, 1, n)
    for i, (y, rx, rz, zo, g) in enumerate(rr):
        a = g + (2 * math.pi - 2 * g) * V_; u = ss(hy + 0.05, hy - 0.45, y)
        r_ = 1 + 0.045 * u * np.cos((a - math.pi) * 6) - 0.30 * u ** 0.6 * gauss(a, math.pi, 0.05)
        p_ = 2 / 2.2; s_, c_ = np.sin(a), np.cos(a); G.append(np.stack([np.sign(s_) * np.abs(s_) ** p_ * rx * r_, np.full(n, y) - 0.05 * u * u * np.cos(a - math.pi) ** 2 * (i == len(rr) - 1), np.sign(c_) * np.abs(c_) ** p_ * rz * r_ + zo], 1))
    G = np.array(G); C = wine(G.reshape(-1, 3)).reshape(G.shape); C[:, 0] *= 1.3; C[:, -1] *= 1.3; C[:, 1] *= 0.75; C[:, -2] *= 0.75; C[-1] *= 1.2; C[-2] *= 0.85; C[:, 12] *= np.interp(rr[:, 0], [hy - 0.1, hy + 0.05], [0.6, 0.75])[:, None]
    for e in (7, 17): C[:9, e] *= 0.72
    for e in (0, -1): C[:, e] = hexc("#e0b45a") * 0.95
    C[-1] = hexc("#e0b45a") * 0.95
    sheet(c, G, C, "skirt0.65", thick=0.0105, inner="#4a1f1d", back=(0, 5, 10, -1), kind="cloth", crease=75, rough=0.75, wear=0.6)
    for e, s_ in ((0, 1), (-1, -1)): pipe(c, G[2:, e] + 0, [0.0034] * 2, "#e0b45a", "skirt0.65", seg=5, n=30, crease=120, kind="metal", metal=0.4, rough=0.4); CT = V_
    cg = lambda i, j: G[i, j]
    fold_collar(c, ((0.099, 0.0, 0), (0.106, 0.03, 0), (0.115, 0.028, 0.1), (0.135, -0.004, 0.7), (0.139, -0.014, 1)), "#4f1d1b", gap=0.62, drop=0.045, n=13)
    for s in (1, -1):   # lapels: broad, notched, rolling out from the edge
        j0, j1 = (0, 1) if s > 0 else (n - 1, n - 2); R = []; m = 8
        for q in range(m):
            u = q / (m - 1); i = u * 7.6 + 0.9; a = int(i); b = i - a; e = cg(a, j0) * (1 - b) + cg(a + 1, j0) * b; o = cg(a, j0 + s * 3) * (1 - b) + cg(a + 1, j0 + s * 3) * b; d = o - e; d[1] = 0; d /= np.linalg.norm(d)
            w = np.interp(u, [0, 0.2, 0.26, 0.36, 0.7, 1], [0.050, 0.070, 0.056, 0.092, 0.056, 0.006]); nn = V([d[2] * -1, 0, d[0]]); nn = nn if nn[2] > 0 else -nn
            R.append([e - d * 0.012 + nn * 0.002, e - d * 0.006 + nn * 0.013, e + d * w * 0.5 + nn * 0.014, e + d * w + nn * 0.010 + V([0, 0.01 * (0.2 < u < 0.5), 0])])
        R = np.array(R); C = np.tile(hexc("#4f1d1b"), (m, 4, 1)) * np.array([0.7, 1.35, 1.0, 1.3])[None, :, None]
        sheet(c, R, C, "torso_noarm", thick=0.006, back=(0, 4, -1), ref=[0, cy, -0.1], wear=0, kind="cloth", rough=0.4, crease=70)
        pipe(c, R[:, -1] + V([0, 0, 0.003]), [0.0026] * 2, "#e0b45a", "torso_noarm", seg=5, n=18, crease=120, kind="metal", metal=0.4, rough=0.4)
        for i_ in (8, 10): q, N = cg(i_, j0 + s * 2), V([s * 0.75, 0, 0.65]); button(c, q + N * 0.003, N, 0.0135, "torso_noarm", seg=10, col="#e0a850")
        # epaulettes with a fringe
        a = J[5 if s > 0 else 8]; bd = lambda v, b=5 if s > 0 else 8: np.tile(np.eye(17)[2] * 0.55 + np.eye(17)[b] * 0.45, (len(v), 1)); o = a + V([s * 0.002, 0.050, 0]); M = rotm(0, 0, -s * 26)      # it tips half as far as the arm does
        TT = np.linspace(0, 2 * math.pi, 14, endpoint=False); pl = lambda f_, y: [o + M @ V([math.sin(q) * 0.066 * f_ + s * 0.008 - s * 0.03 * (1 if s * math.sin(q) < 0 else 0) * f_, y, math.cos(q) * 0.061 * f_ * (1 if s * math.sin(q) > 0 else 0.8)]) for q in TT]
        E = [pl(1.0, -0.012), pl(1.08, -0.004), pl(1.06, 0.006), pl(0.8, 0.018), pl(0.72, 0.017)]; cc = np.repeat(np.array([0.6, 0.95, 1.25, 1.1, 0.7])[:, None] * hexc("#d9a048"), 14, 0)
        sheet(c, E, np.clip(cc, 0, 1), bd, closed=True, caps=(False, True), ref=o - V([0, 0.05, 0]), wear=0, kind="metal", rough=0.35, metal=0.6, crease=50)
        for i in range(17):
            q = -0.35 + i * (math.pi + 0.7) / 16; b = o + M @ V([s * (math.sin(q) * 0.067 + 0.008), -0.004, math.cos(q) * 0.062]); d = V([s * math.sin(q) * 0.01, -0.038, math.cos(q) * 0.006])
            pipe(c, [b, b + d], [0.0052, 0.0058], hexc("#d9a048") * (0.85 + 0.2 * (i % 2)), bd, seg=3, caps=(False, True), kind="metal", metal=0.45, rough=0.4)
        arms(c, s, (0.088, 0.074, 0.058), wine, to=0.76)
        cf = cuffs(c, s, 0.06, cloth_tone("#d6a24a", low=0.0), l=0.095, flare=1.28, line="#efc673", seg=12); cuff_buttons(c, s, cf, n=2, step=0.028, r=0.0095)
        o_ = 6 if s > 0 else 9; e, w = J[o_], J[o_ + 1]; d = w - e; pipe(c, [e + d * 0.86, e + d * 0.96, e + d * 1.02, e + d * 1.03], [0.042, 0.049, 0.047, 0.038], cream, o_, seg=10, caps=(False, False), kind="cloth", bump=lambda t, u: 0.1 * np.sin(t * 5))
        hands(c, s, CREAM, 1.28, trim="#d8c9a4")
        legs_(c, s, (0.112, 0.080, 0.062), cloth_tone("#4a4342"), to=0.40, top=0.02, press=0.004)
        lg = 11 if s > 0 else 14; a, kn, ft = J[lg], J[lg + 1], J[lg + 2]; ribbon(c, [a + (kn - a) * t + V([s * r_, 0, 0.0]) for t, r_ in ((0.06, 0.096), (0.35, 0.0955), (0.65, 0.083), (0.88, 0.0715), (1.0, 0.0705), (1.12, 0.071))], 0.010, 0.003, "#d6a24a", "legL" if s > 0 else "legR", n=9, ref=[[s, 0, 0]] * 6, kind="cloth")
        boots(c, s, "#33241f", 1.20, top=0.45, laces=None, cuff="#4a352c", sole="#1c1512", welt="#6a5038", w=0.98)
    b = V([0.262, hy - 0.13, 0.05]); c.bell(b, 0.075, (0, 11), BRONZE, (0, 0, 6), 8, broken=True)
    pipe(c, [b + V([0, 0.09, 0]), b + V([-0.004, 0.14, 0.004]), b + V([-0.03, 0.19, 0.0])], [0.008, 0.008], LEATHER, (0, 11), seg=5, kind="leather")
    return c


@person
def ash():
    J = skel(1.74, sh=0.19)
    c = Figure("ash", J)
    COAT, APR, k = "#d9c9a4", "#7a4424", 1.18; coat, TR = cloth_tone(COAT, low=0.6, var=0.09), cloth_tone("#5a4634")
    ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]
    f = looks.ash(c); h, P = f.c, f.P
    # coat
    w, d, hem = 0.190, 0.130, 0.655; sx = J[5][0]; wy = hy + 0.095
    prof = trunk(ny, sy, sx, w, d) + [(cy - 0.02, w * 0.97, d * 1.05, 0.008), (wy + 0.06, 0.164, d * 0.98, 0.006), (wy, 0.156, d * 0.94, 0.004), (wy - 0.05, 0.170, d * 1.02, 0.002), (hy - 0.06, 0.202, d * 1.22, 0), (hem, 0.236, 0.176, -0.004)]
    T = ring_t(18, (2.5, -2.5))
    def fold(t, y, u):
        r = 0.0028 * np.sin(t * 11 + 1.5 * np.sin(y * 30)) * gauss(y, wy + 0.028, 0.028)
        q = np.cos((t - math.pi) * 6); return r + 0.009 * ss(hy - 0.0, hem, y) * np.sign(q) * np.abs(q) ** 0.8
    ys = [ny + 0.014, ny - 0.004, sy + 0.05, sy + 0.03, sy + 0.005, sy - 0.03, sy - 0.08, cy + 0.02, cy - 0.04, wy + 0.06, wy + 0.025, wy, wy - 0.03, hy - 0.03, hy - 0.12, hem + 0.031, hem + 0.027, hem + 0.004, hem]
    G = shell(None, prof, T, ys, disp_=fold); G[-3:-1][..., [0, 2]] *= 1.014; BG, BT = G, T
    C = gpaint(G, T, coat, (2.5, -2.5)); C[-3:] = TR(G[-3:].reshape(-1, 3)).reshape(3, len(T), 3); C[-3] *= 0.75; C[-4] *= 0.8
    sheet(c, G, C, "skirt0.75", closed=True, thick=0.009, inner="#5a4a34", back=(-4, -1), kind="cloth", crease=78)
    # stand up collar, buckled
    fold_collar(c, ((0.094, -0.022, 0), (0.092, 0.03, 0), (0.097, 0.050, 0), (0.107, 0.053, 0.1), (0.119, 0.034, 0.5), (0.130, 0.004, 1), (0.131, -0.002, 1)), cloth_tone("#b8a47c", low=0), gap=0.38, drop=0.042, n=15, edge=1.15, thick=0.007)
    pipe(c, [J[3] + V([math.sin(a) * 0.074, 0.030 - 0.014 * math.cos(a), math.cos(a) * 0.071 + 0.004]) for a in np.linspace(0, 2 * math.pi, 12)], [(0.011, 0.024)], cloth_tone("#8f5a34", low=0), (2, 3), seg=6, ref=(0, 1, 0), caps=(False, False), kind="cloth", bump=lambda t, u: 0.12 * np.sin(u * 50))
    # leather apron: bib, waist, a long split skirt, rivets and scorched edge
    ap = [(sy - 0.050, 0.186, 0.140, 0.014), (cy + 0.02, 0.192, 0.148, 0.016), (wy + 0.05, 0.171, 0.137, 0.014), (wy, 0.166, 0.133, 0.012), (hy + 0.02, 0.186, 0.148, 0.012), (hy - 0.10, 0.220, 0.180, 0.010), (hy - 0.24, 0.236, 0.200, 0.012), (hy - 0.365, 0.242, 0.212, 0.016)]
    HW = [0.50, 0.54, 0.92, 1.10, 1.02]; half = lambda U_: np.interp(U_, [0, 0.10, 0.34, 0.46, 1.0], HW)[:, None] * np.linspace(-1, 1, 17)[None]
    G = shell(None, ap, half, 12, power=2.1, disp_=lambda t, y, u: 0.006 * np.cos(t * 5) * ss(hy, hy - 0.4, y))
    v = G.reshape(-1, 3); C = (hexc(APR) * (0.8 + 0.36 * vnoise(v, 9, 6) + 0.12 * vnoise(v, 34, 2))[:, None] * (1 - 0.30 * ss(hy - 0.24, hy - 0.37, v[:, 1]))[:, None]).reshape(G.shape)
    C[:, 0] *= 1.35; C[:, -1] *= 1.35; C[:, 1] *= 0.7; C[:, -2] *= 0.7; C[0] *= 1.3; C[1] *= 0.8; G[-1, :, 1] -= 0.0
    low = lambda v: c.w_torso(np.column_stack([v[:, 0], np.minimum(v[:, 1], sy - 0.13), v[:, 2]]), 0.75)     # the bib stays with the chest, not the neck
    sheet(c, G, C, low, thick=0.008, inner="#3a2214", back=(0, 6, -1), kind="leather", rough=0.55, crease=72, wear=0.9); AG = G
    for q_ in (G[:, 0], G[:, -1], G[0], G[-1]): pipe(c, q_ + 0, [0.0034] * 2, "#4f2c18", low, seg=5, n=26, kind="leather", rough=0.45, crease=120)      # bound edges
    def on_ap(x, i, lift=0.009):
        j = (x + 1) / 2 * 16; j0 = min(int(j), 15); b = j - j0; i0 = min(int(i), 10); a = i - i0
        p = (AG[i0, j0] * (1 - b) + AG[i0, j0 + 1] * b) * (1 - a) + (AG[i0 + 1, j0] * (1 - b) + AG[i0 + 1, j0 + 1] * b) * a; n = np.cross(AG[i0, j0 + 1] - AG[i0, j0], AG[i0 + 1, j0] - AG[i0, j0]); n /= np.linalg.norm(n); n = n if n[2] > 0 else -n; return p + n * lift, n
    for s in (1, -1):
        for x, i in ((0.80, 0.45), (0.90, 3.4), (0.92, 6.2), (0.92, 7.6), (0.92, 9.0), (0.92, 10.4)): q, N = on_ap(s * x, i, 0.0005); button(c, q, N, 0.0085, "skirt0.75", "#dca24a", 10)
    def ap_patch(x0, x1, i0, i1, col, nr=4, nc=5, lift=0.007, line=0.65, flap=0.0):
        R = np.array([[on_ap(x, i, lift + 0.005 * math.sin(math.pi * a) * (1 - q * q))[0] for x, q in zip(np.linspace(x0, x1, nc), np.linspace(-1, 1, nc))] for i, a in zip(np.linspace(i0, i1, nr), np.linspace(0.0, 1, nr))]); C = np.tile(hexc(col), (nr, nc, 1)) * (0.9 + 0.2 * vnoise(R.reshape(-1, 3), 30, 1)).reshape(nr, nc, 1); C[-1] *= line; C[:, 0] *= line; C[:, -1] *= line; C[0] *= 1.25
        sheet(c, R, np.clip(C, 0, 1), "skirt0.75", thick=0.007, back=(-1,), wear=0, kind="leather", rough=0.5, crease=50)
    ap_patch(-0.46, 0.46, 1.5, 2.7, "#8f5630"); ap_patch(-0.48, 0.48, 1.35, 1.8, "#7a4424", nr=2, lift=0.013); q, N = on_ap(0, 1.7, 0.014); button(c, q, N, 0.0095, "torso_noarm", "#dca24a", 10)
    ap_patch(-0.70, -0.16, 6.3, 8.2, "#8f5630"); ap_patch(0.16, 0.70, 6.3, 8.2, "#8f5630")
    for x, L, col, m in ((-0.56, 0.085, "#8a949a", 0.7), (-0.42, 0.065, "#b5622e", 0.0)):   # tools in the pocket
        q, N = on_ap(x, 6.6, 0.009); pipe(c, [q, q + V([0.0, L * 0.7, 0.002]), q + V([0, L, 0.002])], [0.0075, 0.008, 0.011 if m else 0.006], col, "skirt0.75", seg=5, kind="metal" if m else "plain", metal=m, rough=0.4)
    belts(c, BG * V([1.115, 1, 1.06]) + V([0, 0, 0.0]) + np.stack([0 * BG[..., 0], 0 * BG[..., 0], 0.038 * ss(-0.02, 0.09, BG[..., 2])], 2), BT, wy + 0.004, "#4f2c18", h=0.021, seg=22, bw=0.052)
    for s in (1, -1):
        q0, _ = on_ap(s * 0.80, 0.2, 0.004); q1, q2 = (on_grid(BG, BT, None, s * t, y, 0.005)[0] for t, y in ((0.60, sy + 0.012), (0.95, sy + 0.047))); ribbon(c, [q0, q1, q2, [s * 0.108, sy + 0.060, -0.02], [s * 0.1, sy + 0.02, -0.112], [s * 0.095, cy + 0.06, -0.146]], 0.016, 0.007, "#4f2c18", "torso_noarm", n=9, ref=[[0, 0, 1], [0, 0.4, 1], [0, 1, 0.5], [0, 1, 0], [0, 0.4, -1], [0, 0, -1]])
        buckle(c, V(q0) + V([s * 0.004, 0.04, 0.0065]), (0, 0.2, 1), 0.04, 0.03, "torso_noarm")
        A_ = arms(c, s, (0.080, 0.070, 0.058), coat, to=0.46)
        o = 6 if s > 0 else 9; e, w_ = J[o], J[o + 1]; dd = w_ - e
        ringed(c, s, A_, 0.50, 0.57, 0.004, "#c4562a")      # a band sewn round the sleeve
        # gauntlets with a flared top
        GL = hexc("#a35a26"); pp = np.array([e + dd * t for t in (0.3, 0.31, 0.5, 0.78, 1.0)]); rr = np.array([0.0675, 0.0725, 0.0625, 0.0480, 0.0410]); x_, z_, _ = path_frames(pp); Q = np.linspace(0, 2 * math.pi, 10, endpoint=False)
        R = pp[:, None] + x_[:, None] * (np.sin(Q)[None] * rr[:, None])[..., None] + z_[:, None] * (np.cos(Q)[None] * rr[:, None])[..., None]; C = np.repeat(np.array([0.8, 1.2, 1.0, 0.92, 0.95])[:, None] * GL, 10, 0)
        sheet(c, R, np.clip(C, 0, 1), o, closed=True, thick=0.007, inner=0.4, back=(0, 3), wear=0.3, kind="leather", rough=0.6, crease=55); c.parts[-1]["keep"] = True
        pipe(c, [e + dd * 0.74, e + dd * 0.8, e + dd * 0.86], [0.048, 0.0545, 0.046], "#5e3216", o, seg=11, caps=(False, False), kind="leather", crease=50); q = e + dd * 0.8; ou = V([s, 0, 0.5]); ou -= dd * (ou @ dd) / (dd @ dd); ou /= np.linalg.norm(ou); buckle(c, q + ou * 0.0545, ou, 0.026, 0.028, o)
        hands(c, s, "#a35a26", 1.26, trim="#7a4220")
        legs_(c, s, (0.098, 0.074, 0.06), cloth_tone("#5b4a3a"), to=0.45)
        boots(c, s, "#4b3226", 1.16, top=0.35, laces=None, straps=(0.155, 0.225), cap="#8a8680", cuff="#6a4632")
        # fuel tanks
        tc = "#c4562a" if s > 0 else BRONZE; y = cy; bs = [s * 0.076, y - 0.24, -0.225]
        c.lathe([(0.001, 0.0), (0.05, 0.01), (0.068, 0.045), (0.068, 0.135), (0.0705, 0.137), (0.0705, 0.163), (0.068, 0.165), (0.068, 0.285), (0.05, 0.33), (0.024, 0.35), (0.029, 0.388), (0.001, 0.392)],
                lambda v: np.where((np.abs(v[:, 1] - y + 0.09) < 0.0135)[:, None], hexc("#efe0b8"), np.where((v[:, 1] > y + 0.12)[:, None], hexc("#8a7a5a"), hexc(tc) * (0.86 + 0.2 * vnoise(v, 20, 4))[:, None])), "torso_noarm", bs, (0, 0, 0), 10, rough=0.35, metal=0.45, crease=45, kind="metal")
    y = cy
    c.box([0, y - 0.05, -0.165], [0.2, 0.26, 0.05], cloth_tone("#4a3a30"), "torso_noarm", bevel=0.016, kind="leather", crease=50)
    for yy in (y - 0.02, y - 0.17): ribbon(c, [[-0.152, yy, -0.21], [-0.13, yy, -0.274], [-0.076, yy, -0.303], [0, yy, -0.29], [0.076, yy, -0.303], [0.13, yy, -0.274], [0.152, yy, -0.21]], 0.01, 0.004, "#3a2a22", "torso_noarm", ref=[0, yy, -0.2], kind="metal", metal=0.5)
    pipe(c, [[0.076, y + 0.145, -0.225], [0.05, y + 0.185, -0.23], [-0.05, y + 0.185, -0.23], [-0.076, y + 0.145, -0.225]], [0.011] * 2, IRON, "torso_noarm", seg=6, n=7, metal=0.7, rough=0.4, kind="metal", caps=(False, False))
    c.lathe([(0.001, 0.012), (0.024, 0.011), (0.027, 0.0)], lambda v: np.where((np.linalg.norm(v - V([0, y + 0.19, -0.255]), axis=1) < 0.02)[:, None], hexc("#f0e6cc"), hexc("#c98a3a")), "torso_noarm", [0, y + 0.19, -0.246], (-90, 0, 0), 9, rough=0.3, metal=0.5, kind="metal", crease=40)
    pipe(c, [[-0.076, y + 0.14, -0.225], [-0.16, y + 0.12, -0.225], [-0.235, y + 0.0, -0.16], [-0.27, y - 0.14, -0.06], [-0.232, hy + 0.01, 0.06]], [0.013] * 2, lambda v: hexc("#3a2a22") * (0.8 + 0.5 * (np.arange(len(v)) // 5 % 2))[:, None], "torso_noarm", seg=5, n=9, kind="leather")
    jingle(c, [0.205, hy + 0.01, 0.07], 0.040, (0, 11), (0, 0, 8))
    return c


def easy(c, n):
    """townspeople are seen from the street and are never fetched fine: the hidden faces go, and the rest is thinned"""
    c.unseen(); sm = [p for p in c.parts if p.get("n") is not None]; o = c.lighter(n); o.name = c.name; o.__class__ = Figure
    for q in o.parts:      # a thinned face keeps the light of the full one
        if q.get("n") is not None or abs(q["m"][0, 4] * 255 - KIND["skin"]) > 0.5: continue
        for p in sm:
            d = ((q["v"][:, None] - p["v"][None]) ** 2).sum(2)
            if len(p["v"]) >= len(q["v"]) and np.sqrt(d.min(1)).max() < 0.012: q["n"] = np.asarray(p["n"], float)[d.argmin(1)]; q["fine"] = True; break
    return o


@person
def survivor_a():
    J = skel(1.68, sh=0.175)
    c = Figure("survivor_a", J); c.slim = 0.9
    Y, OCH, H = "#d9b23c", "#a07c20", "#3a2418"; coat = cloth_tone(Y, low=0.0, var=0.05); ny, sy, hy, cy = J[3][1], J[5][1], J[0][1], J[2][1]; sx, wy = J[5][0], hy + 0.09
    line = lambda a: 0.046 - 0.034 * ss(0.8, 1.3, np.abs(a)) - 0.062 * ss(1.5, 2.3, np.abs(a))
    F = looks.visage(c, "#d6a582", 1.15, iris="#5f7a4a", lips="#b06a60", brows="#3a2418", w=0.95, jaw=0.92, chin=0.90, nose=0.90, wing=1.02, smile=0.55, smirk=0.2, full=1.0, tilt=0.08, bshape=(0.0006, 0.0016, 0.0), lashw=0.9, cheek=1.2, freckles=0.6, blush=1.1, neck=0.93, ears=False)
    W = F.W; looks.scalp(c, F, line, lambda a, u: 0.006 + 0.004 * ss(1.4, 2.2, np.abs(a)), H, n=28, m=6, dark=0.75)
    looks.fall(c, F, H, [1.24 + (TAU_ - 2.48) * i / 8 for i in range(9)], lambda a, i: (0.036, -0.004, -0.050, -0.088 - 0.010 * (i % 2)), lambda a, i: (0.92, 1.08, 1.14, 0.98), 0.036, 0.0115, tip=0.35, n=7, seg=6)
    for s in (1, -1): looks.strand(c, [W(V([s * x, y, z])) for x, y, z in ((0.050, 0.056, 0.066), (0.071, 0.030, 0.052), (0.077, -0.012, 0.040), (0.071, -0.050, 0.042))], 0.0100 * F.s, 0.0060 * F.s, H, "head", out=W(V([0, 0, -0.012])), n=8, seg=6, tip=0.12)
    # a ribbed watch cap with a bobble
    TE, TE2 = "#2f6c6c", "#3f8c8a"; n = 48; rb = lambda T, i, y: np.stack([np.sin(T), 0 * T, np.cos(T)], 1) * (0.0016 * np.cos(T * 12) * (0 < i < 9))[:, None] + np.stack([0 * T, 0.007 * np.cos(T) * (y < 0.09), 0 * T], 1)
    looks.turned(c, F, [(0.0360, 0.0810, 0.1000, -0.010, shade_(TE, 0.6)), (0.0370, 0.0900, 0.1100, -0.011, TE), (0.0590, 0.0920, 0.1125, -0.012, shade_(TE, 1.12)), (0.0760, 0.0890, 0.1085, -0.012, TE), (0.0780, 0.0840, 0.1010, -0.011, shade_(TE, 0.6)), (0.0900, 0.0850, 0.1015, -0.012, TE2), (0.1120, 0.0760, 0.0910, -0.016, shade_(TE2, 1.08)), (0.1290, 0.0540, 0.0650, -0.020, TE2), (0.1360, 0.0200, 0.0240, -0.022, TE2)], n=n, wob=rb, kind="knit", rough=0.95, crease=80)
    o = W(V([0, 0.152, -0.024])); c.blob(disp(ell(o, 0.034), lambda p: 0.003 * np.sin(p[:, 0] * 230) * np.sin(p[:, 1] * 230) * np.sin(p[:, 2] * 230)), 220, "#e8d9b4", "head", vox=0.0075, kind="fur", crease=100)
    # the raincoat: a clean A line from the shoulder, a corded placket, two flap pockets, a hood laid back
    w, d, hem = 0.170, 0.120, 0.655
    prof = trunk(ny, sy, sx, w, d) + [(cy - 0.02, 0.168, 0.128, 0.008), (wy + 0.04, 0.158, 0.124, 0.006), (hy - 0.02, 0.180, 0.142, 0.002), (hem, 0.216, 0.168, -0.004)]
    T = ring_t(16, (0.0,)); fo = lambda t, y, u: 0.007 * np.cos((t - math.pi) * 5) * ss(hy + 0.05, hem, y)
    G = shell(None, prof, T, [ny + 0.012, sy + 0.05, sy + 0.028, sy - 0.012, sy - 0.07, cy, wy + 0.04, hy - 0.02, hy - 0.12, hem + 0.030, hem + 0.026, hem], disp_=fo)
    C = gpaint(G, T, coat); C[-2:] = hexc(OCH); sheet(c, G, C, "skirt0.75", closed=True, thick=0.008, inner="#7a5e1c", back=(-3, -1), kind="cloth", crease=78, rough=0.45, wear=0.5)
    laid(c, G, T, [(ny - 0.03, -0.17, 0.17), (cy, -0.15, 0.15), (wy, -0.15, 0.15), (hy - 0.06, -0.13, 0.13), (hem + 0.036, -0.12, 0.12)], shade_(Y, 1.06), "skirt0.75", lift=0.006, thick=0.005, n=3)
    for i in range(5): q, N = on_grid(G, T, None, 0.0, sy - 0.055 - i * 0.082, 0.010); button(c, q, N, 0.0162, "torso" if i < 4 else "skirt0.75", "#4a3a26", 8)
    for s in (1, -1): patch(c, G, T, *sorted((s * 0.62, s * 1.22)), hy - 0.075, hy - 0.020, OCH, "skirt0.75", n=(3, 5), round_=0.012, lift=0.007)
    fold_collar(c, ((0.090, 0.0, 0), (0.094, 0.040, 0), (0.103, 0.044, 0.1), (0.124, 0.010, 0.8), (0.130, -0.006, 1)), cloth_tone("#b8922a", low=0), gap=0.42, drop=0.036, n=13)
    A = np.linspace(1.35, TAU_ - 1.35, 11); hd_ = [[J[3] + V([math.sin(a) * r, y - 0.018 * k * (1 + math.cos(a)), math.cos(a) * r * 1.05 - 0.01]) for a in A] for r, y, k in ((0.098, 0.018, 0), (0.122, 0.030, 0), (0.146, 0.012, 1), (0.150, -0.030, 1.4), (0.132, -0.062, 1.6))]; sheet(c, hd_, coat, (2, 3), kind="cloth", rough=0.45, crease=80, ref=J[3])
    for s in (1, -1):
        arms(c, s, (0.074, 0.063, 0.052), coat, seg=9, to=0.82, rough=0.45); cuffs(c, s, 0.053, cloth_tone(OCH, low=0), l=0.052, to=0.92, flare=1.16, seg=10)
        hands(c, s, "#cc9a76", 1.08, glove=False, nails="#e0b09c")
        legs_(c, s, (0.088, 0.067, 0.056), cloth_tone("#4d5a6b", low=0), seg=9, to=0.45); boots(c, s, "#8c3b2a", 1.06, top=0.34, laces=None, cuff="#e0c88a", sole="#e0c88a", welt="#e0c88a")
        q1, q2, q3 = (on_grid(G, T, None, s * t, y, 0.005)[0] for t, y in ((0.98, cy - 0.10), (0.80, cy + 0.06), (0.66, sy + 0.012))); ribbon(c, [q1, q2, q3, [s * 0.112, sy + 0.061, -0.005], [s * 0.1, sy + 0.02, -0.112], [s * 0.09, cy, -0.135]], 0.017, 0.007, "#5a4a34", "torso_noarm", n=9, ref=[[s * 0.6, 0, 1], [s * 0.4, 0, 1], [0, 0.4, 1], [0, 1, 0], [0, 0.4, -1], [0, 0, -1]], kind="cloth")
    # a neat pack with a bed roll
    y = cy; pk = cloth_tone("#6f7f4a", low=0, var=0.05)
    c.blob(U(rbox([0, y - 0.04, -0.195], [0.128, 0.165, 0.070], 0.040), rbox([0, y - 0.085, -0.268], [0.092, 0.080, 0.028], 0.022), k=0.012), 420, pk, "torso_noarm", vox=0.012, kind="cloth", crease=70)
    X = np.linspace(-1, 1, 6); sheet(c, [[V([x * 0.130 * k, y + yy, z]) for x in X] for yy, z, k in ((0.118, -0.140, 0.96), (0.132, -0.190, 1.0), (0.112, -0.258, 1.0), (0.030, -0.272, 0.98))], shade_("#6f7f4a", 0.85), "torso_noarm", thick=0.006, back=(-1,), ref=[0, y, -0.15], kind="cloth", crease=60)
    pipe(c, [[-0.165, y + 0.172, -0.2], [-0.160, y + 0.172, -0.2], [0.160, y + 0.172, -0.2], [0.165, y + 0.172, -0.2]], [0.040, 0.050, 0.050, 0.040], cloth_tone("#b2654a", low=0), "torso_noarm", seg=14, kind="cloth", crease=60)
    for s in (1, -1): pipe(c, [[s * 0.080, y + 0.172, -0.2], [s * 0.081, y + 0.172, -0.2], [s * 0.100, y + 0.172, -0.2], [s * 0.101, y + 0.172, -0.2]], [0.050, 0.0535, 0.0535, 0.050], "#4a3424", "torso_noarm", seg=14, kind="leather", crease=50); ribbon(c, [[s * 0.055, y + 0.110, -0.262], [s * 0.055, y + 0.02, -0.281], [s * 0.055, y - 0.05, -0.300]], 0.0095, 0.004, "#4a3424", "torso_noarm", ref=[[0, 0.3, -1], [0, 0, -1], [0, 0, -1]])
    return easy(c, 5200)


@person
def survivor_b():
    J = skel(1.6, sh=0.165)
    c = Figure("survivor_b", J); c.slim = 0.9
    PL, CR, OR, S_ = "#93637a", "#e2d2a6", "#d8804a", "#c9c4bc"; ny, sy, hy, cy = J[3][1], J[5][1], J[0][1], J[2][1]; sx, wy = J[5][0], hy + 0.09
    line = lambda a: 0.0665 - 0.0045 * np.exp(-(a / 0.16) ** 2) + 0.0035 * np.exp(-((np.abs(a) - 0.50) / 0.2) ** 2) - 0.050 * ss(0.62, 1.24, np.abs(a)) - 0.062 * ss(1.55, 2.3, np.abs(a))
    F = looks.visage(c, "#a5775b", 1.15, iris="#5a3a22", lips="#945a4c", brows="#a9a39c", w=0.97, jaw=0.96, chin=0.90, nose=1.0, wing=1.1, proj=0.95, smile=0.8, smirk=0.2, age=0.9, full=0.85, lids=(0.0084, 0.0055), bshape=(0.0016, 0.0024, -0.0012), bw=0.9, lashw=0.6, cheek=1.2, blush=0.9, neck=0.93)
    W = F.W; o = W(V([0, 0.02, -0.02])); top = V([0, 0.060, -0.112])
    looks.scalp(c, F, line, lambda a, u: 0.0075 + 0.008 * np.sin(np.clip(u, 0, 1) * math.pi), S_, n=48, m=9, part=(0.0, 0.6), top=(0, 0.85, -0.6), dark=0.84, skin="#a5775b", fade=0.10)
    for i in range(3): t = np.linspace(0, 1, 9); looks.strand(c, [W(top + V([math.sin(TAU_ * x + i * 2.1) * (0.030 + 0.003 * math.cos(x * 19 + i * 2.1)), math.cos(TAU_ * x + i * 2.1) * (0.030 + 0.003 * math.cos(x * 19 + i * 2.1)), -0.012 - 0.010 * x])) for x in t], 0.0170 * F.s, 0.0170 * F.s, S_, "head", out=W(top), n=12, seg=6, tip=0.6, root_=0.6, k=0.94 + 0.08 * i)
    looks.strand(c, [W(top + V([-0.014, 0, -0.026])), W(top + V([0, 0.004, -0.036])), W(top + V([0.014, 0, -0.026]))], 0.018 * F.s, 0.014 * F.s, S_, "head", out=W(top), n=7, seg=6, tip=0.5, root_=0.5)
    pipe(c, [W(top + V([-0.062, 0.034, -0.020])), W(top + V([0.062, -0.014, -0.028]))], [0.0036, 0.0030], "#dca24a", "head", seg=6, metal=0.7, rough=0.3, kind="metal"); c.blob(ell(W(top + V([-0.066, 0.036, -0.020])), 0.0085), 60, "#4fb0a4", "head", vox=0.004, kind="glass", rough=0.1, crease=120)
    # the dress: a close bodice and a skirt that falls in soft pleats to the boot
    hem = 0.235; prof = trunk(ny, sy, sx * 0.97, 0.150, 0.110, neck=0.062) + [(cy, 0.150, 0.122, 0.010), (wy + 0.04, 0.134, 0.112, 0.006), (wy, 0.126, 0.107, 0.004), (wy - 0.05, 0.148, 0.128, 0), (hy - 0.10, 0.190, 0.164, -0.004), (hem, 0.250, 0.216, -0.012)]
    T = np.linspace(-math.pi, math.pi, 28, endpoint=False); fo = lambda t, y, u: 0.0075 * np.where(np.round((t + math.pi) / (TAU_ / 28)).astype(int) % 2, 1.0, -1.0) * ss(wy + 0.01, hy - 0.10, y)
    G = shell(None, prof, T, [ny + 0.012, sy + 0.04, sy - 0.02, cy, wy + 0.04, wy, wy - 0.04, hy - 0.05, hy - 0.22, hem + 0.050, hem + 0.046, hem + 0.022, hem + 0.018, hem], disp_=fo)
    C = gpaint(G, T, cloth_tone(PL, low=0, var=0.05)); C[10:12] = hexc("#d8c08c"); sheet(c, G, C, "skirt0.8", closed=True, thick=0.007, inner="#4a3040", back=(-5, -1), kind="cloth", crease=60, wear=0.4)
    belts(c, G * V([1.045, 1, 1.045]), T, wy, "#5e3a2a", h=0.017, seg=16, bw=0.044)
    pipe(c, [J[3] + V([math.sin(a) * 0.066, 0.018 - 0.010 * math.cos(a), math.cos(a) * 0.064 + 0.004]) for a in np.linspace(0, TAU_, 13)], [(0.008, 0.024)] * 2, "#d8c08c", (2, 3), seg=7, n=16, ref=(0, 1, 0), caps=(False, False), kind="cloth")
    # a striped shawl over the shoulders, pinned in front
    G, T, MA = mantle(c, None, [(-0.022, 0.086, 0.084, -0.006), (0.004, 0.142, 0.106, -0.010), (0.024, 0.188, 0.124, -0.008), (0.055, 0.226, 0.146, -0.003), (0.100, 0.250, 0.166, 0.002), (0.180, 0.290, 0.180, 0.006), (0.280, 0.330, 0.190, 0.004)], lambda t: 0.190 + 0.085 * abs(math.cos(t)) ** 1.5, CR, OR, gap=0.004, n=25, rows=8, inner="#8a7a58", thick=0.007, fold=0.006, band=0.028, kind="knit", rough=0.95, wear=0.4)
    q = V([0, ny - 0.060, 0.143]); c.lathe([(0.001, 0.012), (0.012, 0.010), (0.016, 0.005), (0.023, 0.0)], "#dca24a", 2, q, (66, 0, 0), 14, rough=0.3, metal=0.75, kind="metal", crease=45); c.blob(ell(q + V([0, 0.004, 0.011]), 0.0085), 40, "#4fb0a4", 2, vox=0.005, kind="glass", rough=0.1, crease=120)
    for s in (1, -1):
        arms(c, s, (0.064, 0.056, 0.047), cloth_tone("#a8788e", low=0), seg=9, to=0.84); cuffs(c, s, 0.046, "#d8c08c", l=0.030, to=0.90, flare=1.10, seg=10); hands(c, s, "#986c52", 1.02, glove=False, nails="#c79a86")
        legs_(c, s, (0.076, 0.058, 0.050), cloth_tone("#4d4048", low=0), seg=7, to=0.60); boots(c, s, "#5e3a2a", 0.98, top=0.22, laces="#d8c08c", cuff="#7a5038")
    # a knitting bag with two needles in it
    o = V([-0.262, hy - 0.115, 0.05]); c.blob(rbox(o, [0.062, 0.082, 0.040], 0.030), 160, cloth_tone("#9b6b3a", low=0, var=0.06), 10, vox=0.012, kind="knit", crease=90)
    pipe(c, [o + V([-0.045, 0.070, 0]), o + V([-0.032, 0.150, 0]), o + V([0.032, 0.150, 0]), o + V([0.045, 0.070, 0])], [0.0065] * 2, "#5e3a2a", 10, n=9, seg=6, kind="leather"); c.blob(ell(o + V([0.012, 0.080, 0.0]), 0.032), 110, OR, 10, vox=0.009, kind="knit", crease=100)
    for x in (-0.014, 0.012): pipe(c, [o + V([x, 0.080, 0.012]), o + V([x * 2.8, 0.180, 0.022])], [0.0042, 0.0042], "#dca24a", 10, seg=5, kind="metal", metal=0.6, rough=0.3)
    return easy(c, 5200)
