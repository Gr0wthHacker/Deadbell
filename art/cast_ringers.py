"""The four Ringers and the people they bring home."""
from cast import *  # noqa
from cast import BUILD, person  # noqa


@person
def mara():
    J = skel(1.72, sh=0.18)
    c = Figure("mara", J)
    OC, TR = "#d8983a", "#6e3a20"; coat, trim = cloth_tone(OC, low=0.5), cloth_tone(TR, var=0.1)
    ny, sy, hy, cy = J[3][1], J[5][1], J[0][1], J[2][1]
    f = face(c, "#b78663", 1.2, iris="#7a5128", lips="#aa6c5a", hair="#2a1911", brows="#21130d", w=0.97, jaw=0.9, chin=0.95, nose=0.9, smile=0.35, smirk=0.35, full=1.02, bshape=(-0.001, 0.001, 0.0005), lids=(0.0116, 0.0078), ears=False, fine=0.555, lift=1.0, proj=0.75, wing=1.05, bridge=1.05, blush=0.9, ew=1.1, uneven=0.0022, square=0.35, sunk=0.2, eye=0.0226, mw=0.0258)
    h = f.c; hc = h + V([0, 0.09, -0.008]); tl = rotm(-3, 0, 0).T
    # a bob in two layers, tucked under the cap
    H = "#2a1911"; mid = h + V([0, -0.02, -0.02])
    def on(a, y, r=1.0): return h + V([math.sin(a) * 0.104 * r, y, math.cos(a) * 0.121 * r - 0.014])
    for i in range(11):
        a = math.radians(70 + 220 * i / 10); L = 0.018 * math.sin(i * 2.3)
        lock(c, [on(a, 0.085, 0.98), on(a + 0.05, 0.03, 1.08), on(a + 0.03, -0.045, 1.13), on(a - 0.06 * np.sign(i - 5), -0.108 + L, 1.0 + 0.05 * (i % 2)), on(a - 0.16 * np.sign(i - 5), -0.142 + L, 0.84)], 0.04 if 0 < i < 10 else 0.027, 0.015, H, (3, 4), n=6, out=mid, k=1.0 + 0.16 * (i % 3), root=0.9)
    for i in range(6):
        a = math.radians(74 + 212 * i / 5); lock(c, [on(a, 0.08, 1.05), on(a + 0.04, 0.02, 1.16), on(a, -0.04, 1.2), on(a - 0.08, -0.09 - 0.02 * (i % 2), 1.13)], 0.021, 0.0095, H, (3, 4), n=5, out=mid, k=1.35 + 0.2 * (i % 2), root=0.8, tip=0.08)
    for s in (1, -1):   # loose locks before the ears, a fringe under the peak
        lock(c, [h + V([s * 0.082, 0.075, 0.062]), h + V([s * 0.101, 0.03, 0.057]), h + V([s * 0.1, -0.03, 0.05]), h + V([s * 0.086, -0.082, 0.056]), h + V([s * 0.092, -0.112, 0.05])], 0.0145, 0.009, H, "head", n=6, out=mid, k=1.4, tip=0.05)
        lock(c, [h + V([s * 0.03, 0.09, 0.098]), h + V([s * 0.062, 0.068, 0.096]), h + V([s * 0.088, 0.03, 0.074])], 0.013, 0.007, H, "head", n=4, out=mid, k=1.25, tip=0.05)
    lock(c, [h + V([-0.012, 0.094, 0.102]), h + V([0.012, 0.074, 0.114]), h + V([0.044, 0.058, 0.108])], 0.012, 0.007, H, "head", n=4, out=mid, k=1.5, tip=0.05)
    # cap: band, soft crown with piping, a shaped peak, strap and badge
    T = np.linspace(0, 2 * math.pi, 18, endpoint=False)
    rows = [(-0.027, 0.1165, 0.1325, 0, 0), (0.021, 0.119, 0.135, 0, 0), (0.0215, 0.124, 0.140, 0, 2), (0.027, 0.124, 0.140, 0, 2), (0.028, 0.121, 0.137, 0, 1), (0.047, 0.155, 0.165, -0.002, 1), (0.068, 0.161, 0.171, -0.005, 1), (0.086, 0.147, 0.155, -0.009, 1), (0.099, 0.108, 0.114, -0.012, 1), (0.1, 0.05, 0.053, -0.013, 1)]
    G = []; C = []
    for y, rx, rz, z, k in rows:
        sag = 0.006 * np.sin(T * 5 + 1) * (k == 1) * (y > 0.05); q = np.stack([np.sin(T) * (rx + sag * 0.4), y + sag * 0.35 + (0.012 * np.cos(T) if y > 0.04 else 0), np.cos(T) * (rz + sag * 0.4)], 1); G.append(q @ tl + hc + V([0, 0, z]))
        C.append(hexc(["#4a2a1c", "#c4532c", "#e0a24a"][k]) * (0.92 + 0.1 * vnoise(G[-1], 20, 3) + 0.05 * np.sin(T * 5))[:, None] * (0.8 if k == 0 and y < 0 else 1))
    sheet(c, G, np.array(C), "head", closed=True, caps=(False, True), kind="cloth", crease=58, wear=0.5)
    A = np.linspace(-1.02, 1.02, 9); R = []
    for u, o, y in ((0, 0.0, 0.0), (0.45, 0.024, -0.007), (0.85, 0.044, -0.0165), (1, 0.05, -0.021)):
        R.append([hc + V([math.sin(a) * (0.1145 + o * 0.7), -0.022 + y * (0.5 + 0.6 * math.cos(a)), math.cos(a) * (0.13 + o * (0.35 + 0.65 * math.cos(a) ** 0.6))]) @ tl for a in A])
    R = np.array(R); cc = np.tile(hexc("#2c1d17"), (4, 9, 1)); cc[3] = hexc("#c98a3a"); cc[1] *= 1.35
    sheet(c, R, cc, "head", thick=0.006, inner=0.6, back=(0, -1), ref=hc + V([0, -0.3, 0]), wear=0, kind="leather", rough=0.28, crease=50)
    ribbon(c, [hc + V([math.sin(a) * 0.1205, -0.014, math.cos(a) * 0.1365]) @ tl for a in np.linspace(-1.12, 1.12, 9)], 0.0055, 0.004, "#8a5a2a", "head", ref=hc - V([0, 0, 0.0]), kind="leather")
    for s in (1, -1): button(c, hc + V([s * 0.112, -0.014, 0.062]), (s * 0.9, 0, 0.45), 0.009, "head", seg=7)
    b = hc + V([0, 0.036, 0.15])   # badge: a small winged bell
    c.lathe([(0.001, 0.012), (0.012, 0.011), (0.0135, 0.006), (0.02, 0.005), (0.0215, 0.0)], BRONZE, "head", b, (80, 0, 0), 10, rough=0.3, metal=0.75, kind="metal", crease=40)
    for s in (1, -1):
        for i in range(1): lock(c, [b + V([s * 0.014, 0.004 - i * 0.006, 0.004]), b + V([s * (0.034 - i * 0.004), 0.009 - i * 0.008, 0.0]), b + V([s * (0.05 - i * 0.009), 0.014 - i * 0.009, -0.007])], 0.0048, 0.003, "#dca04a", "head", n=3, seg=4, k=1.0); c.parts[-1]["m"][:, 1] = 0.75; c.parts[-1]["m"][:, 0] = 0.3; c.parts[-1]["m"][:, 4] = KIND["metal"] / 255
    # the bodice: double breasted, seamed
    w, d = 0.185, 0.125; ov = -0.46
    prof = [(ny + 0.015, 0.07, 0.066, 0), (sy + 0.035, w * 0.68, d * 0.72, -0.008), (sy - 0.005, w * 0.97, d * 0.92, -0.004), (sy - 0.08, w, d * 1.05, 0.006), (cy - 0.02, w * 0.965, d * 1.03, 0.008), ((cy + hy) / 2 + 0.03, 0.151, d * 0.95, 0.006), (hy + 0.04, 0.149, d * 0.96, 0.0), (hy - 0.02, 0.166, d * 1.05, 0)]
    T = ring_t(18, (ov, 2.55, -2.55))
    def fold(t, y, u):
        r = 0.0045 * np.sin(t * 13 + 2 * np.sin(y * 30)) * gauss(y, hy + 0.075, 0.05)                      # gathered at the belt
        r = r + 0.0045 * np.sin(np.abs(t) * 7 - (y - cy) * 46) * gauss(np.abs(t), 1.2, 0.5) * gauss(y, sy - 0.12, 0.09)   # pulled from the arms
        r = r + 0.006 * (ss(ov - 0.012, ov + 0.004, t) * (1 - ss(0.5, 1.2, t))) * ss(ny - 0.05, ny - 0.1, y)
        return r + 0.004 * gauss(np.abs(t), 0.55, 0.42) * gauss(y, cy + 0.045, 0.06)
    G = shell(None, prof, T, 11, disp_=fold)
    C = gpaint(G, T, coat, (2.55, -2.55)); C[:, np.abs(T - ov) < 1e-6] = hexc(TR); C[:, np.abs(T - ov + 0.024) < 1e-6] *= 0.6
    sheet(c, G, C, "torso", closed=True, caps=(True, False), kind="cloth", crease=80)
    BG, BT = G, T
    # skirts: a long layer open in front, a short one over the hips
    hem = 0.5
    def skirt(y0, hem, r0, z0, r1, z1, g0, g1, n, rows, amp, k, band, sd):
        ty = lambda U_: (lambda g: g + (2 * math.pi - 2 * g) * np.linspace(0, 1, n)[None])((g0 + (g1 - g0) * U_ ** 0.9)[:, None])
        def fo(t, y, u):
            q = np.sin(t * k + sd + 0.6 * np.sin(t * 2)); return amp * (u ** 1.1) * (np.sign(q) * np.abs(q) ** 0.8) + 0.0035 * np.sin(t * 17) * (1 - u) ** 3
        ys = list(np.linspace(y0, hem + band + 0.004, rows)) + [hem + band - 0.001, hem + 0.005, hem]
        t = lambda y: (y0 - y) / (y0 - hem)
        P = [(y0, r0, z0, 0), (y0 - 0.06, r0 + (r1 - r0) * 0.3, z0 + (z1 - z0) * 0.3, 0), (y0 + (hem - y0) * 0.55, r0 + (r1 - r0) * 0.68, z0 + (z1 - z0) * 0.68, 0), (hem, r1, z1, 0)]
        G = shell(None, P, ty, ys, disp_=fo); m = len(ys)
        G[-3:-1] += (gnormals(G, False) * (0.0035 if gnormals(G, False)[m // 2, n // 2] @ (G[m // 2, n // 2] * V([1, 0, 1])) > 0 else -0.0035))[-3:-1]
        v = G.reshape(-1, 3); C = coat(v).reshape(G.shape); tr = trim(v).reshape(G.shape); C[-3:] = tr[-3:]; C[-3] *= 0.75; C[-4] *= 0.8
        C[:, 0] = tr[:, 0]; C[:, -1] = tr[:, -1]
        sheet(c, G, C, "skirt0.75", thick=0.009, back=(0, (len(ys) - 4) // 2, -1), inner="#4a2a1a", kind="cloth", crease=75, ref=V([0, (y0 + hem) / 2, 0])); return G, ty(np.linspace(0, 1, 3))[0]
    skirt(hy + 0.035, hem, 0.15, 0.121, 0.283, 0.208, 0.03, 0.3, 24, 5, 0.017, 7, 0.05, 0.4)
    SG, ST = skirt(hy + 0.04, hy - 0.125, 0.161, 0.133, 0.24, 0.194, 0.16, 0.42, 18, 3, 0.006, 6, 0.018, 1.1)
    # collar with points
    T = np.linspace(0.34, 2 * math.pi - 0.34, 13); K = []
    fr = np.exp(-(np.minimum(T, 2 * math.pi - T) / 0.55) ** 2); p = J[3]
    for r, y, q in ((0.098, 0.01, 0), (0.105, 0.032, 0), (0.116, 0.028, 0.15), (0.134, 0.002, 0.6), (0.143, -0.02, 1), (0.144, -0.025, 1)): K.append(np.stack([np.sin(T) * r, p[1] + y - 0.052 * fr * q, np.cos(T) * r * 0.95 + 0.004 * q + 0.02 * fr * q], 1))
    cc = trim(np.array(K).reshape(-1, 3)).reshape(6, 13, 3); cc[1] *= 1.25; cc[4] *= 1.5; cc[5] *= 0.8
    sheet(c, K, cc, (2, 3), thick=0.007, back=(0, -1), wear=0.3, kind="cloth", crease=70, ref=p + V([0, 0.03, 0]))
    knit_scarf(c, 0.09, "#f0e0b8", 0.027, wraps=2, y=0.05, stripe="#c4532c", tails=[([p + V([0.045, 0.045, 0.098]), p + V([0.062, -0.03, 0.142]), p + V([0.07, -0.13, 0.156]), p + V([0.074, -0.25, 0.158])], 0.036, (1, 2)), ([p + V([0.03, 0.04, 0.1]), p + V([0.024, -0.03, 0.14]), p + V([0.012, -0.115, 0.156]), p + V([0.006, -0.17, 0.158])], 0.032, (1, 2))])
    c.blob(ell(p + V([0.042, 0.04, 0.108]), (0.03, 0.026, 0.02)), 50, "#f0e0b8", (2, 3), vox=0.009, kind="knit", crease=90)
    for i in range(4):   # two rows of buttons
        for t in (-0.27, 0.3):
            if t > 0 and i < 2: continue
            q, N = on_grid(BG, BT, None, t - 0.02 * i * np.sign(t), cy + 0.09 - i * 0.068); button(c, q + N * 0.001, N, 0.0125)
    patch(c, BG, BT, -0.98, -0.52, cy + 0.03, cy + 0.075, cloth_tone(OC, var=0.05), "torso_noarm", n=(3, 5), round_=0.014, line=0.62, lift=0.005)
    for s in (1, -1):
        for g_, k in ((s * 0.84, 1),):   # hip pockets
            t = g_ % (2 * math.pi); patch(c, SG, ST, t - 0.3, t + 0.3, hy - 0.08, hy - 0.035, coat, "skirt0.75", n=(3, 5), round_=0.012, line=0.6, lift=0.009)
        P, R_, D = arms(c, s, (0.074, 0.062, 0.05), coat, to=0.78)
        cf = cuffs(c, s, 0.05, trim, l=0.07, flare=1.3, line="#a8642c")
        cuff_buttons(c, s, cf)
        a = J[5 if s > 0 else 8]   # shoulder tab
        ribbon(c, [[s * 0.098, sy + 0.068, -0.004], [s * 0.15, sy + 0.079, 0.0], [s * 0.205, sy + 0.066, 0.0], [s * 0.232, sy + 0.035, 0.0]], [0.018, 0.023, 0.026, 0.022], 0.007, TR, (2, 5 if s > 0 else 8), n=4, ref=[[0.0, 1, 0], [s * 0.05, 1, 0], [s * 0.5, 1, 0], [s * 1.2, 1, 0]], kind="cloth", edge=1.35)
        button(c, [s * 0.115, sy + 0.079, 0], (0, 1, 0.01), 0.009, "torso", seg=6)
        hands(c, s, "#6b442a", 1.15, trim="#8a5a34")
        legs_(c, s, (0.095, 0.07, 0.056), cloth_tone("#5a4c3c"), to=0.5)
        boots(c, s, "#8a4524", 1.12, top=0.32, straps=(0.215,), cuff="#6a3018")
    belts(c, BG, BT, hy + 0.05, LEATHER, h=0.023)
    for s in (1, -1):
        q, N = on_grid(BG, BT, None, s * 0.95, hy + 0.012); pouch(c, q + N * 0.03, (N[0], 0, N[2]), (0.078, 0.078, 0.038), "#96602a", (0, 11 if s > 0 else 14))
    # satchel strap, pack and the tram bell
    S = [(-0.75, ny - 0.012), (-0.62, sy - 0.03), (-0.42, cy + 0.06), (-0.05, cy - 0.03), (0.5, cy - 0.11), (1.2, J[1][1] + 0.03), (1.9, J[1][1] + 0.03)]
    q = [on_grid(BG, BT, None, t, y, 0.004) for t, y in S]; q = [([-0.085, ny + 0.0, -0.07], V([-0.2, 1, -0.6]))] + q + [([0.09, cy - 0.08, -0.145], V([0, 0, -1.0]))]
    ribbon(c, [a for a, _ in q], 0.02, 0.007, "#5e381e", "torso_noarm", n=11, ref=[b_ for _, b_ in q])
    q, N = on_grid(BG, BT, None, -0.24, cy + 0.015, 0.01); buckle(c, q, N, 0.044, 0.036, "torso_noarm")
    y = cy
    c.box([0, y + 0.03, -0.157], [0.2, 0.27, 0.06], cloth_tone(LEATHER, var=0.12), "torso_noarm", bevel=0.02, kind="leather", rough=0.55, crease=50)
    X = np.linspace(-1, 1, 7); R = [[V([x * 0.106 * k, y + yy - 0.02 * (yy < 0.05) * (1 - x * x), z]) for x in X] for yy, z, k in ((0.165, -0.13, 1), (0.176, -0.16, 1), (0.16, -0.193, 1), (0.1, -0.197, 1.0), (0.045, -0.194, 0.97))]
    cc = np.tile(hexc("#7a4c2a"), (5, 7, 1)); cc[-1] *= 0.7; cc[:, 0] *= 0.7; cc[:, -1] *= 0.7
    sheet(c, R, cc, "torso_noarm", thick=0.007, back=(-1,), ref=V([0, y, -0.12]), wear=0, kind="leather", rough=0.5, crease=60)
    for s in (1, -1): ribbon(c, [[s * 0.055, y + 0.17, -0.18], [s * 0.055, y + 0.1, -0.204], [s * 0.055, y - 0.02, -0.196]], 0.011, 0.005, "#4a2a16", "torso_noarm", n=3, ref=[[0, 1, -1], [0, 0, -1], [0, 0, -1]]); button(c, [s * 0.055, y + 0.03, -0.203], (0, 0, -1), 0.009, "torso_noarm")
    c.bell([0, y - 0.13, -0.25], 0.16, "torso_noarm", BRONZE, (-8, 0, 0), 11, broken=True)
    ribbon(c, [[0, y + 0.06, -0.2], [0.012, y + 0.085, -0.235], [0, y + 0.062, -0.262], [-0.012, y + 0.085, -0.235], [0, y + 0.06, -0.2]], 0.01, 0.005, LEATHER, "torso_noarm", n=8, ref=[0, y + 0.06, -0.235])
    jingle(c, [0.215, hy - 0.05, 0.02], 0.042, (0, 11), (0, 0, 8))
    return c


@person
def wren():
    J = skel(1.64, sh=0.165, hip=0.09)
    c = Figure("wren", J)
    RED, CREAM, k = "#b8432a", "#e6d6b0", 1.18; red, cream = cloth_tone(RED, var=0.09, f=7), cloth_tone(CREAM, low=0.55)
    ny, sy, hy, cy = J[3][1], J[5][1], J[0][1], J[2][1]
    f = face(c, "#e8bf9f", k, iris="#5f8a5a", lips="#bb7a6a", hair="#5a2d1a", brows="#4a2413", lids=(0.0098, 0.0066), tilt=0.13, smile=0.1, smirk=0.8, w=0.91, jaw=0.76, chin=0.72, narrow=0.5, nose=0.8, bshape=(-0.004, 0.001, 0.005), full=0.95, mw=0.0236, blush=1.3, gaze=(0.1, 0.0), ears=False, fine=0.7, proj=0.95, wing=0.92, tip=0.9, tipup=0.002, ew=1.1, uneven=0.003, cheek=1.15, freckles=0.0, sunk=0.3, eye=0.0222)
    h = f.c; P = f.P
    # freckles over the nose
    for x, y in ((0.012, -0.012), (0.021, -0.017), (0.029, -0.012), (0.024, -0.024), (0.034, -0.021), (-0.013, -0.014), (-0.022, -0.012), (-0.03, -0.018), (-0.023, -0.024), (0.004, -0.008)):
        a = f.at(x, y); X = f.at(x + 0.0012, y) - a; Y = f.at(x, y + 0.0014) - a; n = np.cross(X, Y); n /= np.linalg.norm(n)
        c.add([a + n * 0.0006 + X * q[0] + Y * q[1] for q in ((-1, 0), (0, -1), (1, 0), (0, 1))], [(0, 1, 2), (0, 2, 3)], "#b87a55", "head", rough=0.7, kind="skin", crease=180)
    # auburn hair that falls out of the hood
    H = "#5a2d1a"; mid = h + V([0, 0, -0.03])
    for a, b, w, kk in (((0.02, 0.108, 0.052), [(-0.008, 0.079, 0.096), (-0.042, 0.052, 0.092), (-0.064, 0.012, 0.078)], 0.017, 1.5), ((0.02, 0.108, 0.052), [(0.012, 0.083, 0.096), (-0.018, 0.058, 0.102), (-0.03, 0.036, 0.098)], 0.013, 1.9), ((0.02, 0.108, 0.052), [(0.042, 0.078, 0.092), (0.063, 0.04, 0.081), (0.071, 0.0, 0.066)], 0.017, 1.6), ((0.02, 0.108, 0.052), [(0.034, 0.082, 0.09), (0.046, 0.058, 0.094), (0.05, 0.043, 0.09)], 0.01, 2.0),
                        ((-0.06, 0.06, 0.06), [(-0.077, 0.02, 0.064), (-0.075, -0.035, 0.066), (-0.062, -0.085, 0.074), (-0.066, -0.118, 0.082)], 0.013, 1.6), ((0.06, 0.06, 0.06), [(0.077, 0.02, 0.062), (0.075, -0.03, 0.062), (0.064, -0.075, 0.07), (0.07, -0.1, 0.078)], 0.012, 1.7), ((-0.055, 0.07, 0.05), [(-0.08, 0.02, 0.05), (-0.079, -0.05, 0.052), (-0.07, -0.1, 0.06)], 0.015, 1.1), ((0.055, 0.07, 0.05), [(0.08, 0.02, 0.05), (0.079, -0.05, 0.052), (0.07, -0.1, 0.06)], 0.015, 1.1)):
        lock(c, [P(*a)] + [P(*q) for q in b], w, 0.007, H, "head", n=6, out=mid, k=kk, tip=0.06)
    # neckerchief pulled down under the chin
    T = np.linspace(0, 2 * math.pi, 18, endpoint=False); fr = np.exp(-(np.minimum(T, 2 * math.pi - T) / 0.8) ** 2); K = []
    for y, r, q in ((-0.108, 0.055, 0), (-0.111, 0.062, 0.2), (-0.119, 0.068, 0.35), (-0.128, 0.066, 0.45), (-0.138, 0.07, 0.6), (-0.165, 0.066, 0.7)): K.append([P(math.sin(t) * r, y - 0.006 * e * q + 0.004 * math.sin(t * 5 + y * 130) - 0.012 * (1 - e) * (q == 0), math.cos(t) * r * 0.95 + 0.004 + 0.018 * e) for t, e in zip(T, fr)])
    sheet(c, K, cloth_tone(CREAM), (3, 4), closed=True, kind="cloth", crease=80, wear=1.2)
    # hood: rings from the rolled rim back to a soft point
    T = np.linspace(0, 2 * math.pi, 24, endpoint=False); s_, c_ = np.sin(T), np.cos(T); G = []
    rows = [(0.056, 0.080, 0.1, 0.132, 0.0), (0.071, 0.083, 0.105, 0.136, 0.0), (0.079, 0.090, 0.117, 0.139, 0.0), (0.073, 0.098, 0.126, 0.146, 0.0), (0.066, 0.099, 0.127, 0.147, 0.0), (0.03, 0.109, 0.137, 0.151, 0.4), (-0.025, 0.114, 0.139, 0.153, 0.8), (-0.075, 0.107, 0.126, 0.152, 1.0), (-0.115, 0.082, 0.097, 0.135, 1.0), (-0.145, 0.05, 0.066, 0.075, 1.0), (-0.178, 0.022, 0.034, 0.02, 0.6)]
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
    G = shell(None, prof, T, ys, power=2.0, disp_=cf); dag = 0.021 * (1 - np.abs(np.sin(7 * T / 2 + 0.3 + math.pi / 4))) ; G[-3:, :, 1] -= dag[None] - 0.008
    C = red(G.reshape(-1, 3)).reshape(G.shape); C[-1] *= 0.8; C[-2] *= 1.15; C[-3] *= 0.5; C[:, 0] *= 0.6; C[:, -1] *= 0.6
    sheet(c, G, C, lambda v: c.w_torso(v), thick=0.008, inner="#4a1d16", back=(0, 4, -1), kind="cloth", crease=75, rough=0.9, wear=0.9); CG, CT = G, T
    q = V([0, ny - 0.052, 0.139]); c.lathe([(0.001, 0.014), (0.012, 0.012), (0.015, 0.007), (0.025, 0.006), (0.028, 0.0)], BRONZE, 2, q, (64, 0, 0), 10, rough=0.3, metal=0.75, kind="metal", crease=40)
    for s in (1, -1): ribbon(c, [q + V([s * 0.02, 0.0, 0.0]), q + V([s * 0.052, 0.012, -0.004]), q + V([s * 0.08, 0.02, -0.018])], 0.009, 0.005, LEATHER, 2, ref=[0, q[1] - 0.05, 0])
    # a sewn on patch
    p0, p1 = 5.35, 5.78; patch(c, CG, CT, p0, p1, ny - 0.27, ny - 0.19, "#8e5a34", lambda v: c.w_torso(v), n=(4, 4), lift=0.007, thick=0.005)
    for a, y in ((p0, -0.2), (p0, -0.23), (p0, -0.26), (p1, -0.2), (p1, -0.23), (p1, -0.26)):
        e = on_grid(CG, CT, None, a - 0.035, ny + y, 0.009)[0]; g = on_grid(CG, CT, None, a + 0.035, ny + y - 0.004, 0.0105)[0]; pipe(c, [e, g], [0.0022, 0.0022], CREAM, 2, seg=3, caps=(False, False))
    # tunic, belted, slit at the sides
    w, d, hem = 0.15, 0.105, hy - 0.17
    prof = [(sy - 0.06, w * 1.0, d * 1.0, 0.004), (cy - 0.02, w * 0.97, d * 1.03, 0.008), ((cy + hy) / 2 + 0.03, 0.128, d * 0.97, 0.006), (hy + 0.045, 0.1255, d * 0.97, 0), (hy - 0.02, 0.146, d * 1.12, 0), (hem, 0.196, 0.147, 0)]
    T = ring_t(18, (0.0,))
    def fo(t, y, u): return 0.005 * np.sin(t * 12 + 2 * np.sin(y * 30)) * gauss(y, hy + 0.05, 0.05) + 0.011 * np.sin(t * 6 + 0.8) * ss(hy, hem, y) + 0.003 * np.sin(np.abs(t) * 6 - (y - cy) * 50) * gauss(y, cy, 0.09)
    ys = [sy - 0.09, cy - 0.02, cy - 0.07, hy + 0.11, hy + 0.075, hy + 0.045, hy + 0.015, hy - 0.035, hy - 0.09, hem + 0.032, hem + 0.028, hem + 0.003, hem]
    G = shell(None, prof, T, ys, disp_=fo); G[-3:-1, :, [0, 2]] *= 1.018; sl = np.exp(-((np.abs(T) - 1.57) / 0.12) ** 2); G[-4:, :, 1] += (sl * 0.045)[None] * np.array([0.3, 0.9, 1, 1])[:, None]
    C = gpaint(G, T, cream, (0.0,)); C[-3:] = hexc("#8c5a30") * 1.0; C[-3] *= 0.7; C[-4] *= 0.8
    sheet(c, G, C, "skirt0.8", closed=True, thick=0.007, inner="#6a5638", back=(-4, -1), kind="cloth", crease=78); BG, BT = G, T
    for i in range(4):   # laced front
        a, N = on_grid(BG, BT, None, -0.12, hy + 0.092 + i * 0.026, 0.003); b, _ = on_grid(BG, BT, None, 0.12, hy + 0.108 + i * 0.026, 0.003)
        for x, y in ((a, b), (a * V([-1, 1, 1]), b * V([-1, 1, 1]))): pipe(c, [x, y], [0.0024, 0.0024], "#6e3b22", "torso", seg=3, caps=(False, False), kind="leather")
    belts(c, BG, BT, hy + 0.045, LEATHER, h=0.02, seg=20, bw=0.05)
    belts(c, BG, BT, hy + 0.0, "#5e381e", h=0.012, t=0.005, bind="skirt0.8", buck=False, sag=0.02, seg=20)
    for s in (1, -1):
        a_, e_ = J[5 if s > 0 else 8], J[6 if s > 0 else 9]; ln, up = cloth_tone("#a8926a", low=0.0), e_ - a_   # the upper arm is red, as the cape falls over it when it is raised
        arms(c, s, (0.058, 0.05, 0.04), lambda v, a_=a_, up=up: np.where((((v - a_) @ up) / (up @ up) < 0.56)[:, None], red(v), ln(v)), seg=9, rows=11, to=0.6, drop=True)
        o = 6 if s > 0 else 9; e, wr = J[o], J[o + 1]; dd = wr - e; L = "#7a4a28"
        pipe(c, [e + dd * 0.22, e + dd * 0.235, e + dd * 0.6, e + dd * 0.97, e + dd * 1.0], [0.045, 0.0515, 0.0475, 0.0415, 0.036], lambda v: hexc(L) * (0.88 + 0.2 * vnoise(v, 30, 2))[:, None], o, seg=10, caps=(False, False), kind="leather", rough=0.55, crease=50)
        for t in (0.32, 0.52, 0.72, 0.9): pipe(c, [e + dd * (t - 0.035), e + dd * t, e + dd * (t + 0.035)], [0.0505 - t * 0.011, 0.056 - t * 0.011, 0.0495 - t * 0.011], hexc(L) * 0.62, o, seg=9, caps=(False, False), kind="leather", rough=0.5, crease=50)
        hands(c, s, L, 1.02, trim="#5a3018")
        legs_(c, s, (0.08, 0.06, 0.049), cloth_tone("#6b5a48"), to=0.42)
        boots(c, s, "#6e3b22", 1.0, top=0.36, w=0.92, cuff="#8a5230", straps=(0.14, 0.27), laces=None)
        kn = J[12 if s > 0 else 15]; p = kn + V([0, 0.01, 0.052])   # knee patch
        c.blob(ell(p, (0.034, 0.042, 0.016)), 44, "#7a4a28", (11, 12) if s > 0 else (14, 15), vox=0.012, kind="leather", crease=80)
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
    jingle(c, [-0.165, hy - 0.07, 0.05], 0.04, (0, 14), (0, 0, -8))
    q, N = on_grid(BG, BT, None, 0.8, hy - 0.005); pouch(c, q + N * 0.022, (N[0], 0, N[2]), (0.072, 0.08, 0.036), "#96602a", (0, 11))
    return c


@person
def odell():
    J = skel(1.86, sh=0.225, hip=0.115)
    c = Figure("odell", J)
    WINE, CREAM, k = "#8e3430", "#ecdfc0", 1.24; wine, cream = cloth_tone(WINE, low=0.55, var=0.05), cloth_tone(CREAM, low=0.0, var=0.04)
    ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]
    f = face(c, "#8b6450", k, iris="#5a3a1c", lips="#7c5645", hair="#b9b2a4", brows="#e2dccf", lids=(0.0094, 0.0058), tilt=-0.03, smile=0.7, age=1.0, w=1.04, jaw=1.1, chin=1.1, cheek=1.14, nose=1.05, bshape=(0.001, 0.006, -0.002), bthick=1.55, blush=0.7, fine=0.53, hairline=0.078, lift=1.02, proj=0.6, wing=1.32, bridge=1.3, tip=1.05, uneven=0.0025, square=0.8, brow=1.2, sunk=0.6)
    h = f.c; P = f.P; WH = "#cfc8ba"
    # hair round the back, short and combed
    mid = h + V([0, 0, -0.02])
    for i in range(12):
        a = math.radians(98 + 164 * i / 11); q = lambda y, r: P(math.sin(a) * 0.089 * r, y, math.cos(a) * 0.105 * r - 0.012)
        lock(c, [q(0.075, 1.0), q(0.035, 1.07), q(-0.012, 1.09), q(-0.04 - 0.009 * (i % 2), 0.95)], 0.023, 0.011, "#b9b2a4", "head", n=5, out=mid, k=1.0 + 0.12 * (i % 3), root=0.9, tip=0.2)
    # beard: a full under layer, then locks from ear to ear, longest at the chin
    for lay, n, ln, wd in ((0, 8, 0.06, 0.028), (1, 11, 0.052, 0.018), (2, 9, 0.05, 0.015)):
        for i in range(n):
            u = (i / (n - 1)) * 2 - 1; a = u * (1.38 - 0.28 * lay); sg = np.sign(u) if abs(u) > 0.01 else 0; q = abs(u)
            y0 = [-0.02 - 0.055 * (1 - q ** 2.2), -0.034 - 0.047 * (1 - q ** 2), -0.052 - 0.03 * (1 - q ** 2)][lay]
            d = V([math.sin(a), 0, math.cos(a)]); p0 = (f.on(d[0], (y0 + 0.012) / 0.09, d[2], -0.002) - h) / k; L = ln * (0.65 + 1.0 * (1 - q) ** 1.1) * (1 + 0.12 * math.sin(i * 2.7 + lay))
            ou = V([d[0] * 0.55, 0, 0.8 * d[2] + 0.15]); g = 0.006 + 0.007 * lay; w_ = 0.004 * math.sin(i * 1.9 + lay)
            pts = [p0, p0 + ou * (g + 0.007) + V([w_, -L * 0.35, 0]), p0 + ou * (g + 0.006) + V([-p0[0] * 0.25 + w_, -L * 0.75, 0.002]), p0 + ou * g * 0.4 + V([-p0[0] * 0.62 - w_, -L * 1.2, -0.002 + 0.004 * lay])]
            lock(c, [P(*x) for x in pts], wd * k * (0.6 + 0.4 * (1 - q ** 1.5)), 0.0115 * k, WH, "head", n=5 if lay else 4, out=h + V([0, -0.06, 0.0]), k=[0.82, 1.03, 1.16][lay] + 0.06 * (i % 2), root=0.75, tip=0.08)
    # a mustache with curled ends
    for s in (1, -1):
        for w, th, dy, kk in ((0.0105, 0.0085, 0.0, 1.12), (0.0065, 0.005, 0.005, 1.24)):
            K = [(0.001, -0.0425, 0.1015), (0.014, -0.0425, 0.1035), (0.03, -0.0505, 0.098), (0.046, -0.0525, 0.088), (0.06, -0.044, 0.0795), (0.0655, -0.031, 0.077), (0.058, -0.0245, 0.0795), (0.0525, -0.031, 0.082)]
            K = K if not dy else K[:5]; q = [P(s * x, y + dy * (1 - i / 7), z + 0.0035 * (dy > 0)) for i, (x, y, z) in enumerate(K)]; n = 10 if not dy else 4
            X = curve(q, n); u = np.linspace(0, 1, n); pr = np.interp(u, [0, 0.2, 0.45, 0.75, 1], [0.7, 1.0, 0.85, 0.42, 0.2]) if not dy else np.interp(u, [0, 0.4, 1], [0.6, 1, 0.15])
            pipe(c, X, [(a * w * k, a * th * k) for a in pr], lambda v, kk=kk: np.clip(hexc("#ddd6c8") * kk * (0.8 + 0.25 * np.sin((v[:, 1] - h[1]) * 900 + np.abs(v[:, 0]) * 260)[:, None] * 0.6 + 0.1), 0, 1), "head", seg=5, n=n, kind="hair", rough=0.6, crease=80)
    lock(c, [P(0, -0.0755, 0.092), P(0, -0.085, 0.096), P(0, -0.095, 0.092)], 0.012 * k, 0.007 * k, WH, "head", n=4, out=h, k=1.15)
    # top hat: rolled brim, waist, silk band with a stub of a tram ticket
    t = h + V([0, 0.086, -0.012]); T = np.linspace(0, 2 * math.pi, 21, endpoint=False); tl = rotm(-5, 0, 3).T; HT = "#4a2b2c"; G = []; C = []
    for y, rx, rz, up, m in ((-0.012, 0.112, 0.128, 0, 0.6), (-0.004, 0.118, 0.134, 0, 0.6), (0.0, 0.17, 0.186, 0.004, 0.75), (0.006, 0.204, 0.222, 0.02, 0.9), (0.014, 0.21, 0.229, 0.027, 1.4), (0.012, 0.16, 0.176, 0.006, 0.9), (0.016, 0.124, 0.14, 0, 0.7), (0.07, 0.1205, 0.1355, 0, 1.0), (0.158, 0.1335, 0.148, 0, 1.12), (0.17, 0.133, 0.1475, 0, 1.35), (0.175, 0.127, 0.141, 0, 1.0), (0.172, 0.06, 0.066, 0, 0.8)):
        G.append(np.stack([np.sin(T) * rx, y + up * np.abs(np.sin(T)) ** 2.2 - 0.3 * up * np.abs(np.cos(T)) + (0.003 * np.sin(T * 3) if y > 0.15 else 0), np.cos(T) * rz], 1) @ tl + t); C.append(hexc(HT) * m * (0.9 + 0.2 * vnoise(G[-1], 16, 1) + (0.1 * np.cos(T * 2 + 1) if y > 0.02 else 0))[:, None])
    sheet(c, G, np.clip(np.array(C), 0, 1), "head", closed=True, caps=(False, True), kind="cloth", rough=0.5, crease=55, wear=0)
    b_ = lambda a, y, o=0.0: V([math.sin(a) * (0.1245 + o), y, math.cos(a) * (0.1395 + o)]) @ tl + t
    A = np.linspace(0, 2 * math.pi, 18, endpoint=False); G = [[b_(a, y, o) for a in A] for y, o in ((0.014, 0.0), (0.018, 0.0045), (0.054, 0.0045), (0.058, -0.001))]
    sheet(c, G, np.repeat(np.array([0.6, 1.0, 1.1, 0.6])[:, None] * hexc("#d99a3e"), 18, 0).clip(0, 1), "head", closed=True, wear=0, kind="cloth", rough=0.35, metal=0.35, crease=60)
    q = b_(0.75, 0.036, 0.004); nq = V([math.sin(0.75), 0, math.cos(0.75)]); buckle(c, q, nq, 0.036, 0.04, "head")
    c.box(b_(-0.7, 0.062, 0.006), [0.03, 0.056, 0.003], "#efe3c4", "head", (0, -40, 9), 0, kind="plain"); c.box(b_(-0.7, 0.075, 0.0085), [0.022, 0.006, 0.002], "#a8453a", "head", (0, -40, 9), 0)
    # shirt and body
    prof = [(ny + 0.015, 0.075, 0.072, 0), (sy + 0.03, 0.15, 0.108, -0.008), (sy - 0.02, 0.2, 0.14, -0.002), (sy - 0.09, 0.212, 0.156, 0.006), (cy - 0.04, 0.214, 0.166, 0.012), (my, 0.216, 0.176, 0.022), (hy + 0.03, 0.214, 0.166, 0.016), (hy - 0.03, 0.208, 0.156, 0.008), (hy - 0.075, 0.18, 0.125, 0.0)]
    T = np.linspace(-math.pi, math.pi, 22, endpoint=False); BG = shell(None, prof, T, 11); BT = T
    U_ = BG * V([0.98, 1, 0.975]); C = cream(U_.reshape(-1, 3)).reshape(U_.shape); C[U_[..., 1] < hy + 0.025] = hexc("#4a4342")
    sheet(c, U_, C, "torso", closed=True, caps=(True, True), kind="cloth", crease=80)
    # waistcoat with a deep neck and two points
    A = np.linspace(-1.2, 1.2, 13); R = []; ac = np.abs(A)
    top = np.interp(ac, [0, 0.1, 0.62, 1.2], [cy - 0.045, cy - 0.03, sy - 0.0, sy - 0.02]); bot = hy - 0.012 - 0.045 * gauss(ac, 0.3, 0.22)
    for u in np.linspace(0, 1, 8): R.append([on_grid(BG, BT, None, a, tp + (bt - tp) * u, 0.008 + 0.0035 * (0 <= a < 0.5) + 0.0025 * math.sin(a * 7 + u * 9) * u * (1 - u) * 3)[0] for a, tp, bt in zip(A, top, bot)])
    R = np.array(R); C = hexc("#a8772e") * (0.92 + 0.12 * vnoise(R.reshape(-1, 3), 30, 1))[:, None]; C = C.reshape(R.shape); C = C * (1 + 0.13 * np.sign(np.sin(np.arange(13) * math.pi + 0.5)))[None, :, None]; C[0] *= 0.7; C[-1] *= 0.68; C[:, 6] *= 0.6
    sheet(c, R, C, "torso_noarm", thick=0.007, back=(0, -1), kind="cloth", rough=0.6, crease=70, wear=1.0)
    for i in range(5): q, N = on_grid(BG, BT, None, 0.085, cy - 0.065 - i * 0.056, 0.013); button(c, q, N, 0.0115)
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
    rr = curve([(ny + 0.0, 0.1, 0.1, -0.008, 0.66), (sy + 0.034, 0.168, 0.128, -0.01, 0.62), (sy - 0.01, 0.227, 0.154, -0.006, 0.62), (sy - 0.1, 0.24, 0.174, 0, 0.66), (cy - 0.04, 0.24, 0.182, 0.0, 0.78), (my, 0.24, 0.187, 0.005, 0.9), (hy + 0.02, 0.243, 0.187, 0.0, 1.05), (hy - 0.14, 0.268, 0.212, -0.02, 1.32), (hy - 0.32, 0.28, 0.23, -0.045, 1.47), (hy - 0.5, 0.276, 0.242, -0.06, 1.62)], 13)
    n = 25; G = []; V_ = np.linspace(0, 1, n)
    for i, (y, rx, rz, zo, g) in enumerate(rr):
        a = g + (2 * math.pi - 2 * g) * V_; u = ss(hy + 0.05, hy - 0.45, y); wv = gauss(y, hy + 0.06, 0.06)
        r_ = 1 + 0.075 * u * np.sin(a * 7 + 0.4) + 0.012 * np.sin(a * 13 + y * 30) * wv + 0.014 * np.sin(np.abs(a - math.pi) * 6 + y * 42) * gauss(y, sy - 0.13, 0.1) - 0.11 * u * gauss(a, math.pi, 0.09)
        p_ = 2 / 2.2; s_, c_ = np.sin(a), np.cos(a); G.append(np.stack([np.sign(s_) * np.abs(s_) ** p_ * rx * r_, np.full(n, y) - 0.05 * u * u * np.cos(a - math.pi) ** 2 * (i == len(rr) - 1), np.sign(c_) * np.abs(c_) ** p_ * rz * r_ + zo], 1))
    G = np.array(G); C = wine(G.reshape(-1, 3)).reshape(G.shape); C[:, 0] *= 1.3; C[:, -1] *= 1.3; C[:, 1] *= 0.75; C[:, -2] *= 0.75; C[-1] *= 1.2; C[-2] *= 0.85; C[:, 12] *= np.interp(rr[:, 0], [hy - 0.1, hy + 0.05], [0.6, 0.75])[:, None]
    for e in (7, 17): C[:8, e] *= 0.66
    sheet(c, G, C, "skirt0.65", thick=0.0105, inner="#4a1f1d", back=(0, 4, 8, -1), kind="cloth", crease=75, rough=0.75, wear=0.9); CT = V_
    cg = lambda i, j: G[i, j]
    fold_collar(c, ((0.099, 0.0, 0), (0.106, 0.03, 0), (0.115, 0.028, 0.1), (0.135, -0.004, 0.7), (0.139, -0.014, 1)), "#4f1d1b", gap=0.62, drop=0.045, n=13)
    for s in (1, -1):   # lapels: broad, notched, rolling out from the edge
        j0, j1 = (0, 1) if s > 0 else (n - 1, n - 2); R = []; m = 8
        for q in range(m):
            u = q / (m - 1); i = u * 5.2 + 0.5; a = int(i); b = i - a; e = cg(a, j0) * (1 - b) + cg(a + 1, j0) * b; o = cg(a, j0 + s * 3) * (1 - b) + cg(a + 1, j0 + s * 3) * b; d = o - e; d[1] = 0; d /= np.linalg.norm(d)
            w = np.interp(u, [0, 0.2, 0.26, 0.36, 0.7, 1], [0.055, 0.066, 0.05, 0.082, 0.05, 0.006]); nn = V([d[2] * -1, 0, d[0]]); nn = nn if nn[2] > 0 else -nn
            R.append([e - d * 0.012 + nn * 0.002, e - d * 0.006 + nn * 0.013, e + d * w * 0.5 + nn * 0.014, e + d * w + nn * 0.010 + V([0, 0.01 * (0.2 < u < 0.5), 0])])
        R = np.array(R); C = np.tile(hexc("#4f1d1b"), (m, 4, 1)) * np.array([0.7, 1.35, 1.0, 1.3])[None, :, None]
        sheet(c, R, C, "torso_noarm", thick=0.006, back=(0, 4, -1), ref=[0, cy, -0.1], wear=0, kind="cloth", rough=0.4, crease=70)
        q, N = cg(7, j0 + s * 2), V([s * 0.75, 0, 0.65]); button(c, q + N * 0.002, N, 0.0135, "torso_noarm")
        q, N = cg(8, j0 + s * 2), V([s * 0.85, 0, 0.5]); button(c, q + N * 0.002, N, 0.0135, "torso_noarm")
        # epaulettes with a fringe
        a = J[5 if s > 0 else 8]; bd = lambda v, b=5 if s > 0 else 8: np.tile(np.eye(17)[2] * 0.55 + np.eye(17)[b] * 0.45, (len(v), 1)); o = a + V([s * 0.012, 0.085, 0]); M = rotm(0, 0, -s * 27)      # it tips half as far as the arm does
        TT = np.linspace(0, 2 * math.pi, 14, endpoint=False); pl = lambda f_, y: [o + M @ V([math.sin(q) * 0.073 * f_ + s * 0.008 - s * 0.03 * (1 if s * math.sin(q) < 0 else 0) * f_, y, math.cos(q) * 0.068 * f_ * (1 if s * math.sin(q) > 0 else 0.8)]) for q in TT]
        E = [pl(1.0, -0.012), pl(1.08, -0.004), pl(1.06, 0.006), pl(0.8, 0.018), pl(0.72, 0.017)]; cc = np.repeat(np.array([0.6, 0.95, 1.25, 1.1, 0.7])[:, None] * hexc("#d9a048"), 14, 0)
        sheet(c, E, np.clip(cc, 0, 1), bd, closed=True, caps=(False, True), ref=o - V([0, 0.05, 0]), wear=0, kind="metal", rough=0.35, metal=0.6, crease=50)
        for i in range(9):
            q = -0.35 + i * (math.pi + 0.7) / 8; b = o + M @ V([s * (math.sin(q) * 0.074 + 0.008), -0.004, math.cos(q) * 0.069]); d = V([s * math.sin(q) * 0.01, -0.038, math.cos(q) * 0.006])
            pipe(c, [b, b + d], [0.0105, 0.0115], hexc("#d9a048") * (0.85 + 0.2 * (i % 2)), bd, seg=3, caps=(False, True), kind="metal", metal=0.45, rough=0.4)
        arms(c, s, (0.088, 0.075, 0.06), wine, to=0.76)
        cf = cuffs(c, s, 0.06, cloth_tone("#d6a24a", low=0.0), l=0.085, flare=1.3, line="#efc673"); cuff_buttons(c, s, cf, n=2, step=0.028, r=0.0095)
        o_ = 6 if s > 0 else 9; e, w = J[o_], J[o_ + 1]; d = w - e; pipe(c, [e + d * 0.86, e + d * 0.96, e + d * 1.02, e + d * 1.03], [0.05, 0.056, 0.052, 0.042], cream, o_, seg=10, caps=(False, False), kind="cloth", bump=lambda t, u: 0.1 * np.sin(t * 5))
        hands(c, s, CREAM, 1.28, trim="#d8c9a4")
        legs_(c, s, (0.112, 0.08, 0.057), cloth_tone("#4a4342"), to=0.84, top=0.02)
        boots(c, s, "#33241f", 1.22, top=0.2, laces="#8a7a62", cuff="#4a352c", sole="#1c1512", welt="#6a5038")
    b = V([0.262, hy - 0.13, 0.05]); c.bell(b, 0.075, (0, 11), BRONZE, (0, 0, 6), 8, broken=True)
    pipe(c, [b + V([0, 0.09, 0]), b + V([-0.004, 0.14, 0.004]), b + V([-0.03, 0.19, 0.0])], [0.008, 0.008], LEATHER, (0, 11), seg=5, kind="leather")
    return c


@person
def ash():
    J = skel(1.74, sh=0.19)
    c = Figure("ash", J)
    COAT, APR, k = "#d9c9a4", "#7a4424", 1.18; coat, TR = cloth_tone(COAT, low=0.6, var=0.09), cloth_tone("#5a4634")
    ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]
    f = face(c, "#d8ab8b", k, iris="#5d86a4", lips="#b98070", hair="#8a3c1c", brows="#8a3c1c", lids=(0.0088, 0.0066), tilt=-0.03, smile=-0.35, smirk=0.6, tired=0.45, bags=0.5, w=0.99, jaw=1.12, chin=1.2, hump=0.8, brow=1.15, nose=1.0, bshape=(-0.0045, -0.002, -0.001), bthick=1.3, soot=0.55, stubble="#7a3a20", full=0.56, hairline=0.058, lift=1.0, fine=0.55, proj=0.9, wing=1.12, bridge=1.25, bend=0.0045, square=1.0, uneven=0.0026, scars=(((0.03, -0.075), (0.034, -0.083), (0.033, -0.09)),), eye=0.0218, mw=0.029)
    h = f.c; P = f.P; HR = "#b04e20"; mid = h
    # a scar through the left brow
    a = [f.at(0.043, 0.0385, 0.0002), f.at(0.0465, 0.0305, 0.003), f.at(0.049, 0.024, 0.0002)]; pipe(c, a, [0.0008, 0.0018, 0.0006], "#e0a88c", "head", seg=3, n=3, caps=(False, False), kind="skin")
    # hair swept up, back and to his left out of the bandana, as if by a hot wind
    for row, (n, x0, z0, ln, wd) in enumerate(((5, 0.056, 0.074, 0.072, 0.0195), (5, 0.063, 0.04, 0.084, 0.0215), (5, 0.066, 0.0, 0.078, 0.022), (5, 0.06, -0.044, 0.07, 0.022))):
        for i in range(n):
            u = i / (n - 1) * 2 - 1; j = math.sin(i * 2.9 + row * 1.7); x = u * x0; y = 0.09 + 0.018 * (1 - u * u) - 0.02 * (row == 3) - 0.004 * (row == 0); z = z0 - 0.012 * u * u
            L = ln * (1 - 0.26 * u * u + 0.14 * j); p0 = V([x, y - 0.012, z])
            L *= 1.12; pts = [p0, p0 + V([u * 0.012 + 0.004, L * 0.42, 0.02 - 0.01 * row]), p0 + V([u * 0.018 + 0.024, L * 0.8, 0.006 - 0.022 * row]), p0 + V([u * 0.018 + 0.056 + 0.014 * j, L * 0.93, -0.03 - 0.03 * row])]
            lock(c, [P(*q) for q in pts], wd * k * 0.8, 0.0115 * k, HR, "head", n=5, out=P(0, 0.06, -0.03 + 0.01 * row) if row else P(0, 0.09, -0.05), k=0.86 + 0.18 * ((i + row) % 3), tip=0.02, root=1.0)
    # cropped sides
    for i in range(13):
        a = math.radians(74 + 17.7 * i); q = lambda y, r: P(math.sin(a) * 0.086 * r, y, math.cos(a) * 0.102 * r - 0.012); m = 1 - abs(i - 6) / 6; lock(c, [q(0.042, 0.98), q(0.008 - 0.02 * m, 1.05), q(-0.018 - 0.04 * m + 0.006 * (i % 2), 0.93 - 0.05 * m)], 0.02, 0.007, HR, "head", n=3, out=mid, k=0.74 + 0.12 * (i % 3), tip=0.2)
    # bandana with folds, knot and tails
    T = np.linspace(0, 2 * math.pi, 18, endpoint=False); tl = rotm(5, 0, 0).T; bo = P(0, 0.063, -0.004); G = []; C = []
    for y, r, m in ((0.026, 0.002, 0.9), (0.01, 0.0075, 1.0), (0.002, 0.0045, 0.62), (-0.006, 0.008, 1.1), (-0.018, 0.0065, 1.0), (-0.021, 0.0, 0.55)):
        w = 0.002 * np.sin(T * 6 + y * 130); G.append(np.stack([np.sin(T) * (0.0885 * k + r), y + w, np.cos(T) * (0.1035 * k + r) - 0.004], 1) @ tl + bo); C.append(hexc("#e07a28") * (m * (0.95 + 0.08 * np.sin(T * 6 + y * 130 + 1)))[:, None])
    sheet(c, G, np.clip(C, 0, 1), "head", closed=True, kind="cloth", crease=75, wear=0)
    kb = P(0.004, 0.052, -0.122); c.blob(ell(kb, (0.02, 0.015, 0.014)), 44, "#e07a28", "head", vox=0.0085, kind="cloth", crease=90)
    for s, L in ((1, 0.11), (-1, 0.085)): ribbon(c, [kb, kb + V([s * 0.022, -0.02, -0.014]), kb + V([s * 0.034, -L * 0.6, -0.012]), kb + V([s * 0.05, -L, -0.022])], [0.007, 0.019, 0.022, 0.012], 0.004, "#e07a28", (3, 4), ref=h, kind="cloth", rough=0.9)
    # goggles pushed up on the brow
    for s in (1, -1):
        g = P(s * 0.036, 0.076, 0.0985); M = frame_to((s * 0.24, 0.42, 1)); Q = np.linspace(0, 2 * math.pi, 11, endpoint=False)
        R = [[g + M @ V([math.sin(q) * r, math.cos(q) * r * 0.92, z]) for q in Q] for r, z in ((0.0375, -0.012), (0.0375, 0.006), (0.034, 0.02), (0.031, 0.0235), (0.0265, 0.021), (0.026, 0.016))]
        cc = np.repeat(np.array([hexc("#3a2418"), hexc("#54381f"), hexc("#a8742e"), hexc("#dca04a"), hexc("#a8742e"), hexc("#5a3a1c")]), 11, 0); sheet(c, R, cc, "head", closed=True, ref=g - M[:, 2] * 0.1, wear=0, kind="metal", rough=0.32, metal=0.6, crease=42)
        R = [[g + M @ V([math.sin(q) * r, math.cos(q) * r * 0.92, z]) for q in Q] for r, z in ((0.0262, 0.0165), (0.016, 0.0205), (0.006, 0.022))]
        cc = np.array([[hexc("#ffb347") * (0.62 + 0.4 * max(0, math.cos(q + 0.7)) + 0.1 * i) for q in Q] for i in range(3)]); sheet(c, R, np.clip(cc, 0, 1), "head", closed=True, ref=g - M[:, 2] * 0.1, caps=(False, True), wear=0, kind="glass", rough=0.08, emis=0.12, crease=180)
    pipe(c, [P(-0.008, 0.078, 0.108), P(0, 0.081, 0.111), P(0.008, 0.078, 0.108)], [0.0045, 0.0055, 0.0045], "#a8742e", "head", seg=5, caps=(False, False), kind="metal", metal=0.6, rough=0.35)
    ribbon(c, [V([math.sin(a) * (0.0885 * k + 0.0085), 0.006, math.cos(a) * (0.1035 * k + 0.0085) - 0.004]) @ tl + bo for a in np.linspace(0.62, 2 * math.pi - 0.62, 13)], 0.0085, 0.004, "#4a2c18", "head", ref=h)
    # coat
    w, d, hem = 0.2, 0.135, 0.62
    prof = [(ny + 0.015, 0.075, 0.07, 0), (sy + 0.035, w * 0.68, d * 0.74, -0.008), (sy - 0.005, w * 0.97, d * 0.93, -0.004), (sy - 0.08, w, d * 1.05, 0.006), (cy - 0.02, w * 0.97, d * 1.04, 0.008), (my, w * 0.93, d * 1.0, 0.006), (hy + 0.045, 0.178, d * 0.97, 0.004), (hy - 0.03, 0.2, d * 1.08, 0), (hy - 0.15, 0.243, 0.176, 0), (hem, 0.288, 0.21, 0)]
    T = ring_t(18, (2.5, -2.5))
    def fold(t, y, u):
        r = 0.005 * np.sin(t * 13 + 2 * np.sin(y * 30)) * gauss(y, hy + 0.075, 0.05) + 0.0055 * np.sin(np.abs(t) * 7 - (y - cy) * 44) * gauss(np.abs(t), 1.3, 0.6) * gauss(y, sy - 0.13, 0.1)
        q = np.sin(t * 7 + 0.5 + 0.5 * np.sin(t * 2)); return r + 0.017 * ss(hy - 0.0, hem, y) * np.sign(q) * np.abs(q) ** 0.8
    ys = [ny + 0.01, sy + 0.035, sy - 0.0, sy - 0.05, sy - 0.1, cy - 0.01, my + 0.05, hy + 0.09, hy + 0.055, hy + 0.02, hy - 0.05, hy - 0.13, hem + 0.06, hem + 0.055, hem + 0.004, hem]
    G = shell(None, prof, T, ys, disp_=fold); G[-3:-1][..., [0, 2]] *= 1.014; BG, BT = G, T
    C = gpaint(G, T, coat, (2.5, -2.5)); C[-3:] = TR(G[-3:].reshape(-1, 3)).reshape(3, len(T), 3); C[-3] *= 0.75; C[-4] *= 0.8
    sheet(c, G, C, "skirt0.75", closed=True, thick=0.009, inner="#5a4a34", back=(-4, -1), kind="cloth", crease=78)
    # stand up collar, buckled
    fold_collar(c, ((0.112, -0.03, 0), (0.108, 0.04, 0), (0.115, 0.066, 0), (0.127, 0.07, 0.1), (0.143, 0.046, 0.5), (0.152, 0.01, 1), (0.152, 0.004, 1)), cloth_tone("#b8a47c", low=0), gap=0.3, drop=0.03, n=15, edge=1.25, thick=0.009)
    pipe(c, [J[3] + V([math.sin(a) * 0.088, 0.035 - 0.01 * math.cos(a) + 0.006 * math.sin(a * 3), math.cos(a) * 0.084 + 0.004]) for a in np.linspace(0, 2 * math.pi, 12)], [(0.016, 0.03)], cloth_tone("#8f5a34", low=0), (2, 3), seg=6, ref=(0, 1, 0), caps=(False, False), kind="cloth", bump=lambda t, u: 0.12 * np.sin(u * 50))
    ribbon(c, [J[3] + V([-0.052, 0.012, 0.132]), J[3] + V([0, 0.006, 0.142]), J[3] + V([0.056, 0.012, 0.132])], 0.011, 0.005, "#4f2c18", (2, 3), ref=J[3]); buckle(c, J[3] + V([0.0, 0.006, 0.149]), (0, 0.1, 1), 0.03, 0.03, (2, 3))
    # leather apron: bib, waist, a long split skirt, rivets and scorched edge
    ap = [(sy - 0.055, 0.17, 0.135, 0.022), (cy + 0.02, 0.196, 0.155, 0.018), (my, 0.204, 0.153, 0.016), (hy + 0.05, 0.197, 0.149, 0.016), (hy - 0.05, 0.226, 0.17, 0.02), (hy - 0.2, 0.279, 0.215, 0.03), (hy - 0.34, 0.312, 0.24, 0.038), (hy - 0.42, 0.324, 0.25, 0.042)]
    half = lambda U_: np.interp(U_, [0, 0.12, 0.3, 0.42, 1.0], [0.6, 0.66, 0.98, 1.06, 0.98])[:, None] * np.linspace(-1, 1, 17)[None]
    G = shell(None, ap, half, 12, power=2.1, disp_=lambda t, y, u: 0.013 * np.sin(t * 7) * ss(hy, hy - 0.4, y) + 0.004 * np.sin(t * 10 + y * 40) * gauss(y, hy + 0.0, 0.06) + 0.003 * np.sin(y * 50 + t * 3) * gauss(y, cy - 0.06, 0.06))
    v = G.reshape(-1, 3); C = (hexc(APR) * (0.8 + 0.36 * vnoise(v, 9, 6) + 0.12 * vnoise(v, 34, 2))[:, None] * (1 - 0.5 * ss(hy - 0.24, hy - 0.42, v[:, 1] + 0.05 * (vnoise(v, 14, 3) - 0.5)))[:, None]).reshape(G.shape)
    C[:, 0] *= 1.35; C[:, -1] *= 1.35; C[:, 1] *= 0.7; C[:, -2] *= 0.7; C[0] *= 1.3; C[1] *= 0.8; G[-1, :, 1] += 0.006 * np.sin(np.arange(17) * 2.1)
    low = lambda v: c.w_torso(np.column_stack([v[:, 0], np.minimum(v[:, 1], sy - 0.13), v[:, 2]]), 0.75)     # the bib stays with the chest, not the neck
    sheet(c, G, C, low, thick=0.008, inner="#3a2214", back=(0, 6, -1), kind="leather", rough=0.55, crease=72, wear=0.9); AG = G
    AT = lambda i: np.interp(i / 11, [0, 0.12, 0.3, 0.42, 1.0], [0.6, 0.66, 0.98, 1.06, 0.98])
    def on_ap(x, i, lift=0.009):
        j = (x + 1) / 2 * 16; j0 = min(int(j), 15); b = j - j0; i0 = min(int(i), 10); a = i - i0
        p = (AG[i0, j0] * (1 - b) + AG[i0, j0 + 1] * b) * (1 - a) + (AG[i0 + 1, j0] * (1 - b) + AG[i0 + 1, j0 + 1] * b) * a; n = np.cross(AG[i0, j0 + 1] - AG[i0, j0], AG[i0 + 1, j0] - AG[i0, j0]); n /= np.linalg.norm(n); n = n if n[2] > 0 else -n; return p + n * lift, n
    for s in (1, -1):
        for x, i in ((0.84, 0.35), (0.9, 3.6), (0.9, 5.2)): q, N = on_ap(s * x, i, 0.0005); button(c, q, N, 0.008, "skirt0.75", BRONZE, 6)
    def ap_patch(x0, x1, i0, i1, col, nr=4, nc=5, lift=0.007, line=0.65, flap=0.0):
        R = np.array([[on_ap(x, i, lift + 0.005 * math.sin(math.pi * a) * (1 - q * q))[0] for x, q in zip(np.linspace(x0, x1, nc), np.linspace(-1, 1, nc))] for i, a in zip(np.linspace(i0, i1, nr), np.linspace(0.0, 1, nr))]); C = np.tile(hexc(col), (nr, nc, 1)) * (0.9 + 0.2 * vnoise(R.reshape(-1, 3), 30, 1)).reshape(nr, nc, 1); C[-1] *= line; C[:, 0] *= line; C[:, -1] *= line; C[0] *= 1.25
        sheet(c, R, np.clip(C, 0, 1), "skirt0.75", thick=0.007, back=(-1,), wear=0, kind="leather", rough=0.5, crease=50)
    ap_patch(-0.5, 0.5, 1.7, 3.0, "#8f5630"); ap_patch(-0.52, 0.52, 1.55, 2.05, "#7a4424", nr=2, lift=0.013); q, N = on_ap(0, 1.95, 0.014); button(c, q, N, 0.0085, "torso_noarm", BRONZE, 6)
    ap_patch(-0.72, -0.2, 6.6, 8.6, "#8f5630"); ap_patch(0.2, 0.72, 6.6, 8.6, "#8f5630")
    for x, L, col, m in ((-0.56, 0.085, "#8a949a", 0.7), (-0.42, 0.065, "#b5622e", 0.0)):   # tools in the pocket
        q, N = on_ap(x, 6.9, 0.009); pipe(c, [q, q + V([0.0, L * 0.7, 0.002]), q + V([0, L, 0.002])], [0.0075, 0.008, 0.011 if m else 0.006], col, "skirt0.75", seg=5, kind="metal" if m else "plain", metal=m, rough=0.4)
    belts(c, BG * V([1.115, 1, 1.06]) + V([0, 0, 0.0]) + np.stack([0 * BG[..., 0], 0 * BG[..., 0], 0.038 * ss(-0.02, 0.09, BG[..., 2])], 2), BT, hy + 0.05, "#4f2c18", h=0.024, seg=22)
    for s in (1, -1):
        q0, _ = on_ap(s * 0.78, 0.2, 0.004); ribbon(c, [q0, [s * 0.112, sy + 0.012, 0.128], [s * 0.112, sy + 0.066, 0.055], [s * 0.106, sy + 0.076, -0.01], [s * 0.1, sy + 0.02, -0.115], [s * 0.095, cy + 0.06, -0.152]], 0.017, 0.007, "#4f2c18", "torso_noarm", n=9, ref=[[0, 0, 1], [0, 0.4, 1], [0, 1, 0.5], [0, 1, 0], [0, 0.4, -1], [0, 0, -1]])
        buckle(c, V(q0) + V([s * 0.004, 0.04, 0.0065]), (0, 0.2, 1), 0.04, 0.03, "torso_noarm")
        arms(c, s, (0.08, 0.07, 0.056), coat, to=0.46)
        o = 6 if s > 0 else 9; e, w_ = J[o], J[o + 1]; dd = w_ - e
        a0, e0 = J[o - 1], J[o]; ad = e0 - a0   # pale bands sewn round the sleeve
        pipe(c, [a0 + ad * 0.6, a0 + ad * 0.645, a0 + ad * 0.69], [0.077, 0.0835, 0.075], lambda v: np.tile(hexc("#c4562a"), (len(v), 1)), o - 1, seg=9, caps=(False, False), kind="cloth", crease=50)
        # gauntlets with a flared top
        GL = hexc("#a35a26"); pp = np.array([e + dd * t for t in (0.3, 0.31, 0.5, 0.78, 1.0)]); rr = np.array([0.076, 0.0825, 0.072, 0.0555, 0.047]); x_, z_, _ = path_frames(pp); Q = np.linspace(0, 2 * math.pi, 10, endpoint=False)
        R = pp[:, None] + x_[:, None] * (np.sin(Q)[None] * rr[:, None])[..., None] + z_[:, None] * (np.cos(Q)[None] * rr[:, None])[..., None]; C = np.repeat(np.array([0.8, 1.2, 1.0, 0.92, 0.95])[:, None] * GL, 10, 0)
        sheet(c, R, np.clip(C, 0, 1), o, closed=True, thick=0.007, inner=0.4, back=(0, 3), wear=0.3, kind="leather", rough=0.6, crease=55); c.parts[-1]["keep"] = True
        pipe(c, [e + dd * 0.74, e + dd * 0.8, e + dd * 0.86], [0.056, 0.0625, 0.053], "#5e3216", o, seg=11, caps=(False, False), kind="leather", crease=50); q = e + dd * 0.8; ou = V([s, 0, 0.5]); ou -= dd * (ou @ dd) / (dd @ dd); ou /= np.linalg.norm(ou); buckle(c, q + ou * 0.0625, ou, 0.026, 0.028, o)
        hands(c, s, "#a35a26", 1.26, trim="#7a4220")
        legs_(c, s, (0.1, 0.075, 0.06), cloth_tone("#5b4a3a"), to=0.56)
        boots(c, s, "#4b3226", 1.18, top=0.28, laces=None, straps=(0.17,), cap="#6a6560", cuff="#6a4632")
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
    jingle(c, [0.235, hy - 0.05, 0.06], 0.042, (0, 11), (0, 0, 8))
    return c


@person
def survivor_a():
    J = skel(1.68, sh=0.175)
    c = Figure("survivor_a", J)
    Y, k = "#d9b23c", 1.16; coat = cloth_tone(Y, low=0.6)
    ny, sy, hy, cy = J[3][1], J[5][1], J[0][1], J[2][1]
    f = face(c, "#cc9a76", k, iris="#5a4a2c", lips="#a87060", hair="#3a2418", brows="#3a2418", w=0.99, jaw=0.96, nose=1.0, smile=0.5, full=0.85, bshape=(0.003, 0.003, -0.002), lids=(0.0112, 0.0074), fine=0.37, ears=False, hairline=0.05, sunk=0.4, proj=0.8, wing=1.08, eye=0.0222, lift=1.0, uneven=0.002)
    h = f.c; P = f.P
    # hair that shows under the cap
    for i in range(7):
        a = math.radians(66 + 228 * i / 6); q = lambda y, r: P(math.sin(a) * 0.0865 * r, y, math.cos(a) * 0.103 * r - 0.012); lock(c, [q(0.046, 0.98), q(-0.01, 1.08), q(-0.05 - 0.01 * (i % 2), 0.98)], 0.038, 0.01, "#3a2418", "head", n=4, out=h, k=1.0 + 0.15 * (i % 3), root=1.0, tip=0.25)
    # ribbed knit cap with a turn up and a bobble
    T = np.linspace(0, 2 * math.pi, 18, endpoint=False); rb = 1 + 0.02 * np.cos(T * 9); G = []; C = []
    for y, r, m in ((0.022, 1.0, 0.6), (0.024, 1.09, 1.0), (0.05, 1.11, 1.1), (0.058, 1.06, 0.6), (0.062, 1.03, 0.9), (0.095, 0.95, 1.0), (0.122, 0.72, 1.05), (0.135, 0.4, 1.1), (0.139, 0.1, 1.0)):
        G.append([P(math.sin(t) * 0.093 * r * b, y + 0.013 + 0.008 * math.cos(t), math.cos(t) * 0.109 * r * b - 0.01) for t, b in zip(T, rb)]); C.append(np.outer(m * (0.86 + 0.18 * (np.arange(18) % 2)), hexc("#2f6c6c" if y < 0.06 else "#3f8c8a")))
    sheet(c, G, np.clip(C, 0, 1), "head", closed=True, caps=(False, True), wear=0, kind="knit", rough=0.95, crease=80)
    c.blob(disp(ell(P(0, 0.17, -0.012), 0.032), lambda p: 0.0035 * np.sin(p[:, 0] * 240) * np.sin(p[:, 1] * 240)), 80, "#e8d9b4", "head", vox=0.0095, kind="fur", crease=100)
    # raincoat
    w, d, hem = 0.18, 0.125, 0.64
    prof = [(ny + 0.015, 0.075, 0.07, 0), (sy + 0.035, w * 0.68, d * 0.74, -0.008), (sy - 0.005, w * 0.97, d * 0.93, -0.004), (sy - 0.08, w, d * 1.05, 0.006), (cy - 0.02, w, d * 1.06, 0.008), (hy + 0.045, 0.172, d * 1.02, 0.0), (hem, 0.25, 0.178, 0)]
    T = ring_t(16, (-0.12,)); fo = lambda t, y, u: 0.013 * np.sin(t * 6 + 0.5) * ss(hy + 0.08, hem, y) + 0.005 * np.sin(np.abs(t) * 7 - (y - cy) * 44) * gauss(np.abs(t), 1.3, 0.6) * gauss(y, sy - 0.13, 0.1) + 0.006 * (ss(-0.13, -0.11, t) - ss(0.3, 1.0, t)) * ss(ny - 0.03, ny - 0.08, y)
    G = shell(None, prof, T, [ny + 0.01, sy + 0.03, sy - 0.01, sy - 0.08, cy, hy + 0.12, hy + 0.04, hy - 0.05, hy - 0.14, hem + 0.032, hem + 0.028, hem], disp_=fo)
    C = gpaint(G, T, coat, (-0.12,)); C[-2:] = hexc("#a07c20"); C[-3] *= 0.75; sheet(c, G, C, "skirt0.75", closed=True, thick=0.008, inner="#7a5e1c", back=(-3, -1), kind="cloth", crease=78, rough=0.6)
    for i in range(4): q, N = on_grid(G, T, None, 0.06, cy + 0.06 - i * 0.085, 0.001); button(c, q, N, 0.0135, "torso" if i < 3 else "skirt0.75", "#4a3a26")
    for s in (1, -1): patch(c, G, T, s * 0.75 - 0.3, s * 0.75 + 0.3, hy - 0.06, hy - 0.015, coat, "skirt0.75", n=(3, 5), round_=0.01, line=0.6, lift=0.008)
    fold_collar(c, ((0.098, 0.0, 0), (0.104, 0.045, 0), (0.114, 0.044, 0.1), (0.14, 0.004, 0.8), (0.144, -0.008, 1)), cloth_tone("#b8922a"), gap=0.42, drop=0.03, n=11)
    for s in (1, -1):
        arms(c, s, (0.074, 0.064, 0.055), coat, seg=9, rows=9)
        hands(c, s, "#cc9a76", 1.08, glove=False, nails="#e0b09c")
        legs_(c, s, (0.09, 0.068, 0.056), cloth_tone("#4d5a6b"), seg=8, rows=7, to=0.56); boots(c, s, "#8c3b2a", 1.08, top=0.26, laces=None, cuff="#e0c88a")
        ribbon(c, [on_grid(G, T, None, s * 0.72, cy - 0.12, 0.004)[0], on_grid(G, T, None, s * 0.72, cy + 0.06, 0.005)[0], [s * 0.122, sy + 0.02, 0.116], [s * 0.126, sy + 0.068, 0.02], [s * 0.1, sy + 0.02, -0.115], [s * 0.09, cy, -0.14]], 0.02, 0.008, "#5a4a34", "torso_noarm", n=6, ref=[[0, 0, 1], [0, 0, 1], [0, 0.5, 1], [0, 1, 0], [0, 0.4, -1], [0, 0, -1]], kind="cloth")
    # pack with a bed roll
    y = cy
    c.blob(disp(U(rbox([0, y - 0.04, -0.21], [0.14, 0.19, 0.085], 0.05), rbox([0, y - 0.1, -0.3], [0.1, 0.09, 0.03], 0.025), k=0.02), lambda p: 0.004 * np.sin(p[:, 1] * 60)), 140, tone("#6f7f4a", 0.16, 12), "torso_noarm", vox=0.017, kind="cloth", crease=80)
    pipe(c, [[-0.17, y + 0.17, -0.2], [-0.165, y + 0.17, -0.2], [0, y + 0.172, -0.2], [0.165, y + 0.17, -0.2], [0.17, y + 0.17, -0.2]], [0.045, 0.056, 0.053, 0.056, 0.045], cloth_tone("#b2654a", low=0), "torso_noarm", seg=8, kind="cloth", crease=60)
    for s in (1, -1): pipe(c, [[s * 0.09, y + 0.17, -0.2], [s * 0.11, y + 0.17, -0.2]], [0.0575, 0.0575], "#4a3424", "torso_noarm", seg=8, kind="leather", crease=50); ribbon(c, [[s * 0.06, y + 0.1, -0.298], [s * 0.06, y + 0.0, -0.318], [s * 0.06, y - 0.06, -0.336]], 0.011, 0.005, "#4a3424", "torso_noarm", ref=[[0, 0.3, -1], [0, 0, -1], [0, 0, -1]])
    return c


@person
def survivor_b():
    J = skel(1.6, sh=0.165)
    c = Figure("survivor_b", J)
    k = 1.16; dress_ = cloth_tone("#93637a", low=0.4)
    ny, sy, hy, cy = J[3][1], J[5][1], J[0][1], J[2][1]
    f = face(c, "#986c52", k, iris="#4a3220", lips="#825645", hair="#a39c94", brows="#a39c94", w=0.98, jaw=0.94, chin=0.94, nose=1.0, age=1.0, smile=0.8, full=0.78, lids=(0.0094, 0.0062), tilt=-0.05, bshape=(0.002, 0.003, -0.003), fine=0.33, hairline=0.055, lift=1.0, ears=True, sunk=0.6, proj=0.65, wing=1.15, bridge=1.1, uneven=0.002)
    h = f.c; P = f.P; H = "#b5aea4"
    # hair drawn back from a middle part into a bun
    for s in (1, -1):
        for i in range(5):
            z = 0.078 - i * 0.029; e = 0.0145 * i
            lock(c, [P(s * 0.002, 0.118 - 0.09 * max(0, z - 0.02) ** 1.0 * 3 + 0.004, z + 0.006), P(s * (0.05 + 0.003 * i), 0.098 - 0.01 * abs(i - 2), z + 0.004), P(s * 0.0885, 0.036 - e * 0.35, z * 0.7 - 0.006), P(s * 0.084, 0.006 + e * 0.5, z * 0.35 - 0.05), P(s * 0.03, 0.03 + e * 0.6, -0.112)], 0.025, 0.01, H, "head", n=5, out=P(0, 0.02, -0.01), k=0.88 + 0.16 * (i % 3), root=0.7, tip=0.6)
    for i in range(5): a = i / 5 * 6.283; o = P(0, 0.062, -0.135); lock(c, [o + V([math.cos(a) * 0.012, math.sin(a) * 0.012, -0.034]), o + V([math.cos(a + 0.5) * 0.044, math.sin(a + 0.5) * 0.044, -0.022]), o + V([math.cos(a + 1.1) * 0.047, math.sin(a + 1.1) * 0.047, 0.016])], 0.034, 0.013, H, "head", n=4, out=o + V([0, 0, 0.01]), k=0.95 + 0.14 * (i % 3), root=0.6, tip=0.5)
    pipe(c, [P(-0.05, 0.085, -0.13), P(0.05, 0.045, -0.142)], [0.0035, 0.003], BRONZE, "head", seg=5, metal=0.7, rough=0.3, kind="metal")
    # long dress
    w, d, hem = 0.165, 0.115, 0.24
    prof = [(ny + 0.015, 0.07, 0.066, 0), (sy + 0.035, w * 0.68, d * 0.74, -0.008), (sy - 0.005, w * 0.97, d * 0.93, -0.004), (cy, w * 0.98, d * 1.06, 0.008), (hy + 0.045, 0.146, d * 1.0, 0.0), (hy - 0.1, 0.19, 0.142, 0), (hem, 0.288, 0.213, 0)]
    T = np.linspace(-math.pi, math.pi, 17, endpoint=False); fo = lambda t, y, u: 0.02 * np.sin(t * 7 + 0.5 + 0.5 * np.sin(t * 2)) * ss(hy + 0.03, hem, y) + 0.004 * np.sin(t * 13) * gauss(y, hy + 0.03, 0.07)
    G = shell(None, prof, T, [ny - 0.02, sy - 0.02, cy, hy + 0.1, hy + 0.045, hy - 0.03, hy - 0.16, hy - 0.4, hem + 0.05, hem + 0.045, hem], disp_=fo)
    C = gpaint(G, T, dress_); C[-2:] = hexc("#d8c08c"); C[-3] *= 0.75; sheet(c, G, C, "skirt0.8", closed=True, thick=0.008, inner="#4a3040", back=(-3, -1), kind="cloth", crease=80)
    belts(c, G, T, hy + 0.05, "#5e3a2a", h=0.017, seg=12, bw=0.044)
    # striped shawl with a fringe, pinned in front
    T = np.linspace(0.03, 2 * math.pi - 0.03, 18); ys = [ny + 0.03, ny - 0.02, ny - 0.075, ny - 0.118, ny - 0.122, ny - 0.155, ny - 0.159, ny - 0.27, ny - 0.274, ny - 0.31, ny - 0.314, ny - 0.4]
    G = shell(None, [(ny + 0.045, 0.093, 0.09, -0.006), (ny - 0.03, 0.165, 0.128, -0.006), (ny - 0.1, 0.24, 0.16, -0.004), (ny - 0.24, 0.282, 0.192, 0), (ny - 0.4, 0.29, 0.206, 0)], T, ys, power=2.05, disp_=lambda t, y, u: 0.02 * u * np.sin(6 * t + 1) - 0.03 * u * np.exp(-(np.minimum(t, 2 * math.pi - t) / 0.16) ** 2))
    G[..., 1] -= (0.07 * np.exp(-(np.minimum(T, 2 * math.pi - T) / 0.5) ** 2))[None] * np.linspace(0, 1, len(ys))[:, None]
    C = cloth_tone("#e2d2a6", low=0)(G.reshape(-1, 3)).reshape(G.shape); C[4:6] = hexc("#d8804a"); C[8:10] = hexc("#d8804a"); C[-1] *= 0.8
    sheet(c, G, C, "torso", thick=0.008, inner="#8a7a58", back=(0, -1), kind="knit", crease=80, rough=0.95)
    for j in range(1, 17, 2): e = G[-1, j]; o = V([e[0], 0, e[2]]) * 0.04; pipe(c, [e, e + V([0, -0.04, 0]) + o * 0.3], [0.008, 0.005], "#e2d2a6" if j % 2 else "#d0bd8c", "torso", seg=3, kind="knit")
    q = V([0, ny - 0.075, 0.137]); c.lathe([(0.001, 0.012), (0.012, 0.01), (0.016, 0.005), (0.022, 0.0)], BRONZE, 2, q, (66, 0, 0), 9, rough=0.3, metal=0.75, kind="metal", crease=45)
    for s in (1, -1):
        arms(c, s, (0.056, 0.055, 0.045), cloth_tone("#a8788e", low=0), seg=7, rows=7, drop=True); hands(c, s, "#986c52", 1.02, glove=False, nails="#c79a86")
        legs_(c, s, (0.08, 0.06, 0.05), cloth_tone("#4d4048"), seg=6, rows=4, to=0.75); boots(c, s, "#5e3a2a", 1.0, top=0.16, laces=None, cuff="#7a5038")
    o = V([-0.27, J[0][1] - 0.12, 0.05])   # knitting bag
    c.blob(disp(rbox(o, [0.07, 0.1, 0.045], 0.03), lambda p: 0.003 * np.sin(p[:, 1] * 90)), 60, tone("#9b6b3a"), 10, vox=0.015, kind="knit", crease=90)
    ribbon(c, [o + V([-0.05, 0.09, 0]), o + V([-0.035, 0.16, 0]), o + V([0.035, 0.16, 0]), o + V([0.05, 0.09, 0])], 0.009, 0.005, "#5e3a2a", 10, n=6, ref=[[0, 0, 1]] * 4)
    c.blob(ell(o + V([0.015, 0.1, 0.0]), 0.034), 24, "#c4532c", 10, vox=0.012, kind="knit", crease=100)
    return c
