"""The faces, hair and headwear of the ten Ringers, each a function of its Figure. Bodies are in cast_ringers.py and cast_ringers2.py."""
import math
import numpy as np
from peoplelib import V, hexc, vnoise, ss, rotm, KIND
from cast import gauss, curve, sheet, pipe, frame_to, HD
from heads import root, visage, grin
from hair import scalp, strand, beard, tash, lay, wisps, spread

TAU = 2 * math.pi


def mara(c):
    """the conductor: dark hair to the jaw, tucked behind one ear, a level look"""
    F = visage(c, "#bd8d6c", 1.17, iris="#8a5a2a", lips="#a9594f", hair=None, brows="#22140e", w=0.96, cheekw=1.03, jaw=0.94, chin=0.86, corner=0.65, chinz=0.001, nose=0.80, wing=0.92, proj=1.12, high=0.9, hump=0.35, nlen=1.06, smile=0.05, smirk=0.35, wave=0.4, mw=0.0225, full=1.10, by=-0.0006, bshape=(-0.0012, 0.0012, 0.0004), bw=1.12, tilt=0.12, ew=1.06, lids=(0.0086, 0.0056), lashw=1.1, flick=0.5, cheek=1.25, neck=0.94, liner=0.35)
    W, H = F.W, "#33201a"
    line = lambda a: 0.050 - 0.030 * ss(0.7, 1.35, np.abs(a)) - 0.060 * ss(1.5, 2.3, np.abs(a))
    scalp(c, F, line, lambda a, u: 0.001 + 0.013 * ss(0.62, 0.85, u), H, n=56, m=10)
    o = W(V([0, -0.01, -0.012])); rng = np.random.default_rng(2)
    for i in range(15):   # the fall of it, ear to ear round the back
        a = 1.22 + (TAU - 2.44) * i / 14; s = np.sign(math.sin(a)); q = lambda b, y, r: W(V([math.sin(b) * 0.0815 * r, y, math.cos(b) * 0.098 * r - 0.012])); k = 1 - 0.12 * (i % 3) / 2; dn = -0.096 - 0.012 * rng.random()
        strand(c, [q(a, 0.062, 0.99), q(a + 0.02 * s, 0.020, 1.10), q(a, -0.035, 1.17), q(a - 0.05 * s, -0.080, 1.12), q(a - 0.16 * s, dn - 0.022, 0.94)], 0.0225 * F.s, 0.0105 * F.s, H, (3, 4), out=o, k=k, tip=0.35, root_=0.85, fat=0.3, seg=10, n=13)
    for s, L in ((1, [(0.020, 0.066, 0.074), (0.052, 0.058, 0.068), (0.077, 0.030, 0.050), (0.0845, -0.020, 0.036), (0.077, -0.068, 0.040), (0.066, -0.098, 0.044)]), (-1, [(-0.030, 0.064, 0.072), (-0.060, 0.050, 0.060), (-0.079, 0.018, 0.040), (-0.084, -0.022, 0.026), (-0.077, -0.066, 0.034), (-0.069, -0.092, 0.040)])):
        for j in range(3): strand(c, [W(V(p) + V([-s * 0.0035 * j, -0.004 * j, 0.0045 * (1 - j)])) for p in L], (0.0100 - 0.0012 * j) * F.s, 0.0062 * F.s, H, "head", out=o, k=1.0 + 0.14 * j, tip=0.12, root_=0.5, n=14, seg=8)
    # the cap: a dark band, a soft crown pulled up in front, gold piping, a black peak and a winged bell
    CP, BD, GD = "#c4532c", "#4a2a1c", "#d8a04a"; at, tl = (0, 0.044, -0.008), (-4, 0, 0)
    cr = lambda T, i, y: np.stack([0 * T, 0.0085 * np.cos(T) * (i >= 6) * min(1.0, (i - 5) / 3), 0 * T], 1)
    turned(c, F, [(-0.003, 0.0815, 0.0985, 0, shade(BD, 0.5)), (0.0000, 0.0855, 0.1025, 0, BD), (0.0230, 0.0870, 0.1040, 0, shade(BD, 1.05)), (0.0240, 0.0895, 0.1065, 0, GD), (0.0270, 0.0895, 0.1065, 0, GD), (0.0280, 0.0880, 0.1050, 0, shade(CP, 0.7)), (0.0370, 0.1000, 0.1160, -0.001, CP), (0.0480, 0.1090, 0.1240, -0.002, shade(CP, 1.03)), (0.0590, 0.1120, 0.1265, -0.003, shade(CP, 1.05)), (0.0670, 0.1080, 0.1220, -0.004, shade(CP, 1.10)), (0.0715, 0.0960, 0.1090, -0.004, shade(CP, 1.05)), (0.0735, 0.0700, 0.0800, -0.004, CP), (0.0740, 0.0300, 0.0340, -0.004, CP)], tilt=tl, at=at, wob=cr, crease=62, rough=0.85)
    A = np.linspace(-1.08, 1.08, 27 if HD[0] > 1 else 15); R = rotm(*tl); G = []
    for q, (o_, y) in enumerate(((0.0, 0.0010), (0.012, -0.0020), (0.024, -0.0062), (0.0335, -0.0108), (0.0350, -0.0128), (0.0330, -0.0138), (0.020, -0.0078), (0.0, -0.0018))): w_ = np.cos(A / 1.08 * math.pi / 2) ** 0.55; G.append(np.stack([np.sin(A) * (0.0850 + o_ * 0.62 * w_), y * w_ * 1.05, np.cos(A) * 0.1015 + o_ * w_ * (0.35 + 0.65 * np.cos(A))], 1) @ R.T + V(at))
    G = np.array(G); C = np.array([shade("#241a18", k_) if not g_ else hexc(GD) for k_, g_ in ((1, 0), (1.1, 0), (1.2, 0), (1.2, 0), (1.0, 1), (0.9, 0), (0.8, 0), (0.7, 0))])[:, None] * np.ones((1, len(A), 1)); sheet(c, W(G.reshape(-1, 3)).reshape(G.shape), C, "head", wear=0, kind="leather", rough=0.22, crease=60, ref=W(V([0, 0.036, 0.09])))
    b = V([0, 0.0580, 0.1005]); disc(c, F, b, (0, 0.10, 1), 0.0100, "#e6b45a", dome=0.0045, kind="metal", rough=0.25); rim(c, F, b, (0, 0.10, 1), 0.0108, 0.0013, GD, n=26)
    for s in (1, -1):
        for j in range(3): strand(c, [W(b + V([s * x, y, z])) for x, y, z in ((0.0110, 0.0030 - 0.0036 * j, 0.0020), (0.0210 - 0.0020 * j, 0.0068 - 0.0040 * j, 0.0006), (0.0330 - 0.0048 * j, 0.0092 - 0.0048 * j, -0.0038))], 0.0024 * F.s, 0.0012 * F.s, "#e6b45a", "head", out=W(V([0, 0.05, 0])), n=8, seg=6, tip=0.1, ridge=0.0, dark=0.95); q = c.parts[-1]; q["m"][:, 0] = 0.28; q["m"][:, 1] = 0.75; q["m"][:, 4] = KIND["metal"] / 255
    wire(c, F, [R @ V([math.sin(a) * 0.0872, 0.0062, math.cos(a) * 0.1045]) + V(at) for a in np.linspace(-1.12, 1.12, 15)], 0.0019, GD, n=26); 
    for s in (1, -1): disc(c, F, R @ V([s * math.sin(1.14) * 0.0872, 0.0062, math.cos(1.14) * 0.1045]) + V(at), (s * 0.9, 0, 0.45), 0.0048, GD, dome=0.0025, kind="metal", rough=0.28, n=14)
    return F


def turned(ch, F, rows, tilt=(0, 0, 0), at=(0, 0, 0), n=48, bind="head", kind="cloth", rough=0.8, metal=0.0, caps=(False, True), crease=55, wob=None, ref=None, wear=0.0, thick=0.0, **kw):
    """something that goes round the head: rows of (height, half width, half depth, how far back, color), in head units, tipped by tilt about at"""
    if HD[0] < 2 and n == 48 and len(rows) != 13: n = 38     # the light mesh thins what is over 1,100 triangles by itself
    T = np.linspace(0, TAU, n, endpoint=False); R = rotm(*tilt); o = V(at, float); G = []; C = []
    for i, (y, rx, rz, z, col) in enumerate(rows):
        q = np.stack([np.sin(T) * rx, np.full(n, float(y)), np.cos(T) * rz + z], 1)
        if wob is not None: q = q + wob(T, i, y)
        G.append(F.W(q @ R.T + o)); C.append(np.tile(np.asarray(hexc(col) if isinstance(col, str) else col, float), (n, 1)))
    k0 = len(ch.parts); sheet(ch, np.array(G), np.clip(np.array(C), 0, 1), bind, closed=True, caps=caps, kind=kind, rough=rough, metal=metal, crease=crease, wear=wear, ref=ref if ref is not None else F.W(o + V([0, 0.02, 0])), thick=thick, **kw); return ch.parts[k0]


def shade(col, k): return np.clip(np.array(hexc(col)) * k, 0, 1)


def soft(rows, n):
    """more rows on a smooth path through a few"""
    P = curve([r[:4] for r in rows], n); u = np.linspace(0, len(rows) - 1, n); return [(*P[i], rows[int(round(u[i]))][4]) for i in range(n)]


def rim(ch, F, c, nrm, r, w, col, n=28, sq=1.0, seg=8, metal=0.75, rough=0.28, kind="metal"):
    """a thin round frame. c and r in head units"""
    M = frame_to(nrm); A = np.linspace(0, TAU, n, endpoint=False); B = np.linspace(0, TAU, seg, endpoint=False); c = V(c, float)
    G = [[c + M @ V([math.sin(a) * (r + math.cos(b) * w), math.cos(a) * (r + math.cos(b) * w) * sq, math.sin(b) * w]) for a in A] for b in np.append(B, 0)]
    sheet(ch, F.W(np.array(G).reshape(-1, 3)).reshape(seg + 1, n, 3), col, "head", closed=True, wear=0, kind=kind, metal=metal, rough=rough, crease=180, ref=None); p = ch.parts[-1]
    m = (p["v"] - F.W(c)); v = p["v"]; q = p["f"][0]; nn = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]); a = 0.5 * (v[q[0]] + v[q[2]]) - F.W(c); ring = (a - (a @ M[:, 2]) * M[:, 2]); ring = ring / np.linalg.norm(ring) * r * F.s
    if nn @ (a - ring) < 0: p["f"] = p["f"][:, ::-1]
    return M


def disc(ch, F, c, nrm, r, col, dome=0.006, n=24, kind="glass", rough=0.06, emis=0.0, sq=1.0, two=None):
    M = frame_to(nrm); A = np.linspace(0, TAU, n, endpoint=False); c = V(c, float); G = []; C = []
    for q in (1.0, 0.72, 0.4, 0.12): G.append([c + M @ V([math.sin(a) * r * q, math.cos(a) * r * q * sq, dome * (1 - q * q)]) for a in A]); C.append([shade(col, 0.72 + 0.5 * max(0, math.cos(a - 0.7)) * q + 0.2 * (1 - q)) for a in A])
    sheet(ch, F.W(np.array(G).reshape(-1, 3)).reshape(4, n, 3), np.array(C), "head", closed=True, caps=(False, True), ref=F.W(c - M[:, 2] * 0.05), wear=0, kind=kind, rough=rough, emis=emis, crease=180)


def wire(ch, F, pts, r, col, n=10, seg=6, metal=0.75, rough=0.3, kind="metal", bind="head"): pipe(ch, [F.W(V(p, float)) for p in pts], [r * F.s] * 2, col, bind, seg=seg, n=n, kind=kind, metal=metal, rough=rough, crease=180)


def fall(c, F, H, angles, line, rad, w, th, bind=(3, 4), k=(1.0, 0.9, 1.08), tip=0.3, n=13, seg=10, root_=0.85, cen=-0.012, fat=0.3, **kw):
    """locks that hang from the head at the given angles. line(a, i): heights, rad(a, i): how far out at each, as parts of the skull"""
    o = F.W(V([0, -0.01, cen]))
    for i, a in enumerate(angles):
        Y, R = line(a, i), rad(a, i); dr = kw.get("drift", lambda a, i: np.zeros(len(Y)))(a, i); strand(c, [F.W(V([math.sin(a + d) * 0.0815 * F.form.w * r, y, math.cos(a + d) * 0.098 * r + cen])) for y, r, d in zip(Y, R, dr)], w * F.s, th * F.s, H, bind, out=o, k=k[i % len(k)], tip=tip, root_=root_, fat=fat, seg=seg, n=n, tipc=kw.get("tipc"))


def wren(c):
    """the scout: pale, freckled, green eyes, copper hair loose in the hood"""
    line = lambda a: 0.0580 + 0.0040 * np.exp(-((np.abs(a) - 0.45) / 0.20) ** 2) - 0.040 * ss(0.6, 1.28, np.abs(a)) - 0.066 * ss(1.5, 2.4, np.abs(a))
    F = visage(c, "#f0cdb4", 1.15, iris="#4f9a68", lips="#c26c64", brows="#7a3c20", w=0.93, cheekw=1.04, temple=1.02, jaw=0.88, chin=0.78, long=-0.005, corner=0.2, puff=0.35, nose=0.80, wing=1.0, proj=0.86, nlen=0.82, tipup=0.0032, dip=1.0, bulb=0.15, full=1.02, mw=0.0205, smile=0.3, smirk=0.5, wave=0.8, ex=0.0345, ew=1.06, lids=(0.0102, 0.0062), tilt=0.08, by=0.0010, bshape=(0.0010, 0.0020, -0.0010), bw=0.88, lashw=1.05, flick=0.4, cheek=1.2, freckles=1.0, blush=1.2, neck=0.90, ears=False, liner=0.2, roots=(line, "#9a4322"))
    W, H = F.W, "#9a4322"; o = W(V([0, 0.0, -0.012]))
    scalp(c, F, line, lambda a, u: 0.0085, H, part=(-0.35, 0.7), n=60, m=11, skin="#f0cdb4", fade=0.07, jag=0.0014, dark=0.85)
    wisps(c, F, line, H, "#f0cdb4", spread(0.02, 1.15, 46, 3), reach=0.018, out=0.0055, w=0.0012, lift=0.0055, turn=lambda a: 0.10 * np.sign(a + 0.35), seed=4)
    # a long sweep across the brow to her left, a shorter one the other way, and two locks that fall out over the collar
    for j in range(5): strand(c, [W(V(p) + V([0.002 * j, -0.0055 * j + 0.004, -0.0025 * j])) for p in ((-0.026, 0.082, 0.070), (0.004, 0.074, 0.092), (0.040, 0.052, 0.086), (0.066, 0.018, 0.062), (0.073, -0.022, 0.050), (0.066, -0.056, 0.050))], (0.0115 - 0.001 * j) * F.s, 0.0058 * F.s, H, "head", out=o, k=1.0 + 0.09 * (j % 3), tip=0.06, n=16, seg=8, light=1.25)
    for j in range(3): strand(c, [W(V(p) + V([-0.002 * j, -0.004 * j, -0.002 * j])) for p in ((-0.028, 0.080, 0.070), (-0.052, 0.062, 0.074), (-0.075, 0.030, 0.036), (-0.0785, -0.012, 0.024), (-0.074, -0.044, 0.024))], (0.0105 - 0.001 * j) * F.s, 0.0055 * F.s, H, "head", out=o, k=0.95 + 0.1 * j, tip=0.06, n=14, seg=8, light=1.25)
    for s, L in ((1, -0.150), (-1, -0.128)):
        for j in range(3): strand(c, [W(V([s * (0.070 + 0.003 * j), 0.010, 0.020])), W(V([s * (0.078 + 0.002 * j), -0.040, 0.018])), W(V([s * (0.072 + 0.004 * j), -0.090, 0.038 + 0.004 * j])), W(V([s * (0.062 + 0.008 * j), L + 0.012 * j, 0.062 + 0.004 * j]))], 0.0105 * F.s, 0.0065 * F.s, H, (3, 4), out=o, k=0.92 + 0.12 * j, tip=0.08, n=13, seg=8, light=1.25)
    return F


def odell(c):
    """the old ringmaster: silver beard kept close, a waxed mustache, warm eyes under strong brows"""
    line = lambda a: 0.0560 + 0.0110 * np.exp(-((np.abs(a) - 0.52) / 0.20) ** 2) - 0.0440 * ss(0.78, 1.18, np.abs(a)) - 0.070 * ss(1.65, 2.5, np.abs(a)) - 0.030 * np.exp(-((np.abs(a) - 1.31) / 0.13) ** 2)
    F = visage(c, "#8e6148", 1.22, iris="#7a4c22", lips="#8c5144", brows="#d8d2c6", w=1.0, jaw=1.04, chin=1.12, corner=0.7, square=0.9, long=0.003, nose=1.28, wing=1.22, bulb=0.9, proj=1.02, high=-0.6, nlen=1.02, smile=0.7, wave=0.5, mw=0.0250, full=1.05, age=0.8, hood=0.7, brow=1.2, ex=0.0345, tilt=-0.05, lids=(0.0078, 0.0054), bshape=(0.0022, 0.0040, -0.0026), bw=1.9, lashw=0.3, cheek=1.25, blush=0.5, neck=1.05, adam=0.7, loose=0.4, roots=(line, "#a59c90"))
    W, S_ = F.W, "#c9c4ba"
    scalp(c, F, line, lambda a, u: 0.0055 + 0.0040 * ss(1.4, 2.4, np.abs(a)), S_, n=64, m=11, dark=0.85, skin="#8e6148", fade=lambda a: 0.12 + 0.10 * ss(0.7, 1.2, np.abs(a)) - 0.16 * np.exp(-((np.abs(a) - 1.30) / 0.16) ** 2) + 0.08 * ss(1.7, 2.4, np.abs(a)), jag=0.0013)
    wisps(c, F, line, S_, "#8e6148", spread(0.02, 1.05, 24, 3), reach=0.015, out=0.005, w=0.0011, lift=0.0034, turn=lambda a: 0.08 * np.sign(a), seed=4); wisps(c, F, line, S_, "#8e6148", spread(1.05, 1.48, 10, 5), reach=0.016, out=0.002, w=0.0011, lift=0.003, turn=lambda a: 0.16 * np.sign(a), seed=6); wisps(c, F, line, S_, "#8e6148", spread(2.15, 3.12, 14, 7), reach=0.014, out=0.007, w=0.0012, lift=0.004, seed=8)
    ch_ = lambda a: np.exp(-(a / 0.42) ** 2)
    beard(c, F, lambda a: -0.052 - 0.029 * np.exp(-(a / 0.30) ** 4) + 0.060 * ss(0.75, 1.42, np.abs(a)) + 0.013 * np.exp(-((np.abs(a) - 1.52) / 0.16) ** 2), lambda a: -0.120 + 0.054 * ss(0.6, 1.6, np.abs(a)) + 0.040 * ss(1.25, 1.72, np.abs(a)), lambda a, v: 0.0080 + 0.0085 * ch_(a) * v, S_, "#8e6148", drop=lambda a, v: 0.026 * ch_(a) * ss(0.45, 1.0, v), n=52, m=12, a1=1.72)
    for i in range(7): x = (i - 3) / 3; strand(c, [W(V([x * 0.024, -0.086, 0.078 - 0.006 * x * x])), W(V([x * 0.023, -0.112, 0.096 - 0.010 * x * x])), W(V([x * 0.015, -0.138, 0.094 - 0.008 * x * x])), W(V([x * 0.006, -0.162 + 0.014 * abs(x), 0.088]))], 0.0098 * F.s, 0.0075 * F.s, S_, "head", out=W(V([0, -0.10, 0.03])), k=1.0 + 0.06 * (i % 3), tip=0.10, root_=0.25, dark=1.0, n=14, seg=8)
    tash(c, F, "#dcd7cd", w=0.038, h=0.0085, curl=0.0125, droop=0.009, th=0.0085)
    # the top hat: a curled brim, a waist, a gold band
    HT = "#4a2b2c"; br = lambda T, i, y: np.stack([0 * T, (0.020 * np.abs(np.sin(T)) ** 2.2 - 0.007 * np.cos(T) ** 2) * (i in (3, 4, 5)) + (0.010 * np.abs(np.sin(T)) ** 2.2 - 0.003 * np.cos(T) ** 2) * (i in (2, 6)), 0 * T], 1)
    turned(c, F, [(0.000, 0.0880, 0.1020, 0, shade(HT, 0.55)), (0.0045, 0.0935, 0.1080, 0, shade(HT, 0.6)), (0.0060, 0.125, 0.140, 0, shade(HT, 0.8)), (0.0085, 0.1500, 0.1660, 0, shade(HT, 0.95)), (0.0120, 0.1530, 0.1690, 0, shade(HT, 1.3)), (0.0150, 0.1500, 0.1660, 0, shade(HT, 1.1)), (0.0130, 0.125, 0.140, 0, HT), (0.0150, 0.0990, 0.1130, 0, shade(HT, 0.8)), (0.024, 0.0965, 0.1105, 0, HT), (0.07, 0.0945, 0.1085, 0, HT), (0.11, 0.0985, 0.1125, 0, HT), (0.140, 0.1050, 0.1190, 0, shade(HT, 1.05)), (0.1455, 0.1035, 0.1175, 0, shade(HT, 1.25)), (0.1470, 0.098, 0.112, 0, shade(HT, 1.05)), (0.1450, 0.045, 0.051, 0, shade(HT, 0.85))], tilt=(-7, 0, 4), at=(0, 0.062, -0.010), wob=br, rough=0.42, crease=70)
    turned(c, F, [(0.0150, 0.0990, 0.1130, 0, shade("#d99a3e", 0.6)), (0.0165, 0.1015, 0.1155, 0, "#d99a3e"), (0.0400, 0.0995, 0.1135, 0, shade("#d99a3e", 1.1)), (0.0415, 0.0960, 0.1100, 0, shade("#d99a3e", 0.6))], tilt=(-7, 0, 4), at=(0, 0.062, -0.010), rough=0.32, metal=0.3, caps=(False, False), crease=50)
    return F


def ash(c):
    """the smith: copper hair swept back, a shadow of beard, a hard jaw and light eyes"""
    line = lambda a: 0.0640 - 0.0440 * ss(0.78, 1.14, np.abs(a)) - 0.026 * np.exp(-((np.abs(a) - 1.27) / 0.12) ** 2) - 0.058 * ss(1.65, 2.5, np.abs(a))
    F = visage(c, "#e0b596", 1.17, iris="#4d8cb8", lips="#b9756a", brows="#6e2f18", w=0.98, jaw=1.03, chin=1.2, corner=1.0, square=1.4, long=0.003, chinz=0.002, nose=1.05, bridge=1.35, hump=0.9, bend=1.0, proj=1.04, smile=0.0, smirk=0.75, wave=0.1, mw=0.0245, full=0.80, brow=1.3, by=-0.0010, bshape=(-0.0026, -0.0026, -0.0008), bw=1.55, ex=0.0327, lids=(0.0070, 0.0052), tilt=0.02, lashw=0.35, hollow=0.55, stubble="#6b3a24", cleft=0.9, neck=1.08, adam=1.0, scars=(((0.0435, 0.0385), (0.0465, 0.0300), (0.0480, 0.0225)),), uneven=0.0008, blush=0.7, roots=(line, "#7a3c20"))
    W, H = F.W, "#a84a1e"; o = W(V([0, 0.03, -0.02]))
    scalp(c, F, line, lambda a, u: (0.0055 + 0.012 * (1 - u) + 0.004 * ss(1.0, 0.4, np.abs(a))) * (1 - 0.45 * ss(0.8, 1.3, np.abs(a)) * ss(0.35, 0.8, u)), H, n=80, m=15, dark=0.72, skin="#e0b596", fade=lambda a: 0.10 + 0.16 * ss(0.7, 1.2, np.abs(a)) + 0.12 * ss(1.6, 2.2, np.abs(a)), jag=0.0014)
    wisps(c, F, line, H, "#e0b596", spread(0.72, 1.12, 16, 3), reach=0.015, out=0.004, w=0.0008, lift=0.003, turn=lambda a: 0.17 * np.sign(a), seed=4); wisps(c, F, line, H, "#e0b596", spread(1.12, 1.46, 14, 5), reach=0.015, out=0.003, w=0.0007, lift=0.0024, turn=lambda a: 0.09 * np.sign(a), seed=6); wisps(c, F, line, H, "#e0b596", spread(2.45, 3.12, 20, 7), reach=0.015, out=0.005, w=0.0009, lift=0.0030, seed=8)
    # the long top, combed up off the brow and back
    for r, (n, wd, K) in enumerate(((5, 0.0150, ((0.076, -0.052), (0.092, -0.075), (0.084, -0.098), (0.062, -0.106))), (6, 0.0150, ((0.095, 0.004), (0.113, -0.026), (0.108, -0.058), (0.088, -0.088))), (6, 0.0150, ((0.088, 0.050), (0.121, 0.040), (0.127, 0.002), (0.112, -0.042))), (7, 0.0145, ((0.074, 0.072), (0.100, 0.082), (0.127, 0.062), (0.132, 0.020), (0.120, -0.022))))):
        for i in range(n):   # back rows first, so each one lies over the roots of the one behind it
            u = (i / (n - 1)) * 2 - 1 + 0.10 * (r % 2); j = math.sin(i * 2.9 + r * 1.7); x = u * 0.0500; m = len(K) - 1
            strand(c, [W(V([x * (1 + 0.06 * q) + 0.013 * (q / m) ** 1.4 * (1 + 0.5 * j), y - 0.020 * abs(u) ** 2.2 * (0.5 + q / m) + 0.003 * j * q / m, z - 0.012 * u * u])) for q, (y, z) in enumerate(K)], wd * F.s, 0.0080 * F.s, H, "head", out=o, k=0.94 + 0.09 * ((i + r) % 3), tip=0.06, root_=0.5, n=15, seg=8, light=1.28, dark=0.8)
    # a band under it, and goggles pushed up
    bw = lambda T, i, y: (lambda q: np.stack([np.sin(T) * q, 0.004 * np.cos(T), np.cos(T) * q], 1))(0.0105 * np.exp(-((np.abs((T + math.pi) % TAU - math.pi) - 1.9) / 0.85) ** 2))
    turned(c, F, [(0.0480, 0.0800, 0.0985, -0.0075, shade("#e07a28", 0.55)), (0.0490, 0.0830, 0.1015, -0.0075, "#e07a28"), (0.0560, 0.0842, 0.1022, -0.0085, shade("#e07a28", 1.1)), (0.0630, 0.0828, 0.1000, -0.0095, "#e07a28"), (0.0640, 0.0790, 0.0960, -0.0100, shade("#e07a28", 0.55))], wob=bw, caps=(False, False), crease=60)
    for s in (1, -1):
        g, nr = V([s * 0.0300, 0.0680, 0.0945]), (s * 0.26, 0.42, 1); rim(c, F, g, nr, 0.0245, 0.0042, "#c8913f", n=30, sq=0.86); M = frame_to(nr); rim(c, F, g - M[:, 2] * 0.0055, nr, 0.0238, 0.0050, "#3a2418", n=26, sq=0.86, metal=0, rough=0.55, kind="leather"); disc(c, F, g, nr, 0.0232, "#ffb14a", dome=0.0045, emis=0.10, sq=0.86)
    wire(c, F, [(-0.0055, 0.0725, 0.1000), (0, 0.0745, 0.1020), (0.0055, 0.0725, 0.1000)], 0.0026, "#c8913f", n=6)
    return F


def juno(c):
    """the courier: deep brown skin, big bright eyes, two full puffs"""
    line = lambda a: 0.0810 - 0.0045 * np.exp(-(a / 0.12) ** 2) - 0.0140 * ss(0.12, 0.66, np.abs(a)) - 0.0460 * ss(0.58, 1.22, np.abs(a)) - 0.010 * np.exp(-((np.abs(a) - 1.24) / 0.10) ** 2) - 0.050 * ss(1.6, 2.4, np.abs(a))
    F = visage(c, "#96603f", 1.15, iris="#7a4820", lips="#a04a48", brows="#1a0f0c", w=0.97, cheekw=1.04, jaw=0.96, chin=0.98, long=-0.005, puff=1.0, corner=0.1, nose=1.10, wing=1.24, bulb=0.7, proj=0.80, high=-0.9, nlen=0.86, mw=0.0252, full=1.36, smile=1.1, wave=0.6, ex=0.0345, ew=1.05, tilt=0.10, lids=(0.0110, 0.0064), by=0.0022, bshape=(0.0026, 0.0026, -0.0012), bw=0.98, lashw=1.25, flick=0.8, cheek=1.1, neck=0.89, liner=0.4, shadow="#7c4768", blush=1.0, gaze=(-0.05, 0.02), roots=(line, "#2c1a15"))
    grin(c, F, w=0.70, drop=0.0050)
    W, H = F.W, "#2c1a15"; rng = np.random.default_rng(3)
    scalp(c, F, line, lambda a, u: 0.0055, H, n=72, m=13, part=(0.0, 0.7), comb=0.0010, dark=0.9, edge=0.22, skin="#96603f", fade=lambda a: 0.08 + 0.10 * ss(0.7, 1.2, np.abs(a)), jag=0.0011)
    wisps(c, F, line, H, "#96603f", spread(0.02, 1.0, 26, 3), reach=0.017, out=0.0045, w=0.0012, lift=0.0036, turn=lambda a: 0.10 * np.sign(a) * (1 - np.abs(a) * 0.5), seed=4)
    wisps(c, F, line, H, "#96603f", spread(1.0, 1.45, 8, 5), reach=0.020, out=0.006, w=0.0011, lift=0.003, turn=lambda a: 0.20 * np.sign(a), seed=6)
    for s in (1, -1):   # each puff: a cloud of tight curls round a soft core
        o = V([s * 0.0830, 0.1080, -0.0250]); n, m = 34, 17; T = np.linspace(0, TAU, n, endpoint=False); G = []; C = []
        for i in range(m):
            p = math.pi * (i + 0.0001) / (m - 1) * 0.998; d = np.stack([np.sin(p) * np.sin(T), np.full(n, np.cos(p)), np.sin(p) * np.cos(T)], 1); b = 0.6 * vnoise(d * 1.0, 5.2, 3) + 0.4 * vnoise(d, 11, 8); r = 0.0485 * (0.90 + 0.22 * b); G.append(o + d * r[:, None] * V([1.04, 0.98, 1.0])); C.append(shade(H, 1.0)[None] * (0.35 + 1.15 * b + 0.25 * d[:, 1])[:, None])
        sheet(c, W(np.array(G).reshape(-1, 3)).reshape(m, n, 3), np.clip(np.array(C), 0, 1), "head", closed=True, wear=0, kind="fur", rough=0.85, crease=180, ref=W(o)); c.parts[-1]["fine"] = True
        for i in range(56):   # curls on its skin
            z = 1 - 2 * (i + 0.5) / 56; a = i * 2.39996; q = math.sqrt(1 - z * z); d = V([q * math.sin(a), z, q * math.cos(a)])
            if d @ V([-s * 0.62, -0.72, 0.1]) > 0.72: continue
            u = np.cross(d, V([0.3, 1, 0.2])); u /= np.linalg.norm(u); w = np.cross(d, u); b = rng.random() * 6; r = 0.0078 + 0.0028 * rng.random(); pts = [o + d * (0.0455 + 0.0032 * j) + (u * math.cos(b + j * 1.7) + w * math.sin(b + j * 1.7)) * r for j in range(5)]
            strand(c, [W(p) for p in pts], 0.0060 * F.s, 0.0052 * F.s, H, "head", out=W(o), n=10, seg=5, tip=0.35, root_=0.6, k=1.05 + 0.5 * rng.random(), ridge=0.05, light=1.3)
        b0 = V([s * 0.0560, 0.0870, -0.0200]); d = (o - b0) / np.linalg.norm(o - b0); pipe(c, [W(b0 - d * 0.003), W(b0 + d * 0.003), W(b0 + d * 0.0105), W(b0 + d * 0.0165)], [x * F.s for x in (0.020, 0.0265, 0.0265, 0.021)], "#f4c33c", "head", seg=22, n=9, caps=(False, False), kind="cloth", crease=70)
    # the headset: a slim band, two cups and a thin arm to the lips
    A = np.linspace(-1.50, 1.50, 25); wv = [V([math.sin(a) * 0.0905, 0.006 + math.cos(a) * 0.1235, 0.006]) for a in A]
    G = [[W(p + V([0, 0, z]) + V([math.sin(a), math.cos(a), 0]) * h) for p, a in zip(wv, A)] for z, h in ((-0.0085, 0.000), (-0.0070, 0.0040), (0.0070, 0.0040), (0.0085, 0.000), (0.0070, -0.0010), (-0.0070, -0.0010), (-0.0085, 0.0))]; sheet(c, G, "#f7f0de", "head", wear=0, kind="plain", rough=0.28, crease=50, ref=W(V([0, 0.02, 0.006])))
    for s in (1, -1):
        at = V([s * 0.0850, 0.000, 0.0060]); prof = [(-0.006, 0.0250), (0.000, 0.0275), (0.0075, 0.0275), (0.0095, 0.0262), (0.0105, 0.0235)]; Q = np.linspace(0, TAU, 32, endpoint=False)
        sheet(c, [[W(at + V([s * x, math.cos(q) * r, math.sin(q) * r * 0.86])) for q in Q] for x, r in prof], np.array([[shade("#2a2a34", 1.0)] * 32] * 2 + [[shade("#f4c33c", 1.0)] * 32] * 3), "head", closed=True, caps=(False, True), wear=0, kind="plain", rough=0.3, crease=50, ref=W(at)); disc(c, F, at + V([s * 0.0108, 0, 0]), (s, 0, 0), 0.0150, "#5ed0c8", dome=0.0020, emis=0.25, kind="plain", rough=0.25)
    wire(c, F, [(-0.0890, -0.0140, 0.0180), (-0.0830, -0.0450, 0.0480), (-0.0540, -0.0640, 0.0800), (-0.0400, -0.0660, 0.0880)], 0.0014, "#3a3a44", n=14, metal=0.4); wire(c, F, [(-0.0440, -0.0655, 0.0860), (-0.0360, -0.0660, 0.0895)], 0.0040, "#22222a", n=6, seg=10, kind="knit", metal=0, rough=0.9)
    return F


def bram(c):
    """the groundskeeper: broad and gentle, long fair hair, a thick beard with two short plaits"""
    line = lambda a: 0.0600 + 0.0040 * np.exp(-((np.abs(a) - 0.45) / 0.20) ** 2) - 0.030 * ss(0.6, 1.28, np.abs(a)) - 0.066 * ss(1.5, 2.4, np.abs(a))
    F = visage(c, "#dfb08f", 1.29, iris="#4a86a0", lips="#b87a6a", brows="#a8783c", w=1.05, jaw=1.09, chin=1.12, corner=0.4, puff=0.6, nose=1.32, tip=1.1, wing=1.08, bulb=1.2, proj=1.08, high=0.2, nlen=1.06, smile=0.45, wave=0.5, mw=0.0245, brow=0.9, square=0.8, age=0.6, hood=0.5, eye=0.0197, ew=0.93, lids=(0.0080, 0.0055), tilt=-0.09, bshape=(0.0016, 0.0020, -0.0042), bw=2.0, lashw=0.3, cheek=1.35, blush=1.3, full=0.95, neck=1.18, ears=False, roots=(line, "#a87c42"))
    W, H = F.W, "#c2904c"; o = W(V([0, -0.01, -0.012]))
    scalp(c, F, line, lambda a, u: 0.009, H, n=52, m=9, skin="#dfb08f", fade=0.13, jag=0.0014, dark=0.85)
    wisps(c, F, line, H, "#dfb08f", spread(0.02, 1.15, 26, 3), reach=0.018, out=0.0055, w=0.0013, lift=0.0055, turn=lambda a: 0.12 * np.sign(a), seed=4)
    fall(c, F, H, [1.30 + (TAU - 2.60) * i / 14 for i in range(15)], lambda a, i: (0.072, 0.012, -0.045, -0.095, -0.140 - 0.012 * (i % 3)), lambda a, i: (0.88, 1.13, 1.18, 1.16, 1.22), 0.0230, 0.0110, tip=0.28, n=11, seg=8)
    ch_ = lambda a: np.exp(-(a / 0.55) ** 2)
    beard(c, F, lambda a: -0.046 - 0.034 * np.exp(-(a / 0.30) ** 4) + 0.052 * ss(0.65, 1.45, np.abs(a)), lambda a: -0.126 + 0.054 * ss(0.7, 1.6, np.abs(a)), lambda a, v: 0.0115 + 0.0125 * ch_(a) * v, H, "#dfb08f", drop=lambda a, v: 0.036 * ch_(a) * ss(0.4, 1.0, v), n=50, m=12, comb=0.0013)
    for i in range(9):
        x = (i - 4) / 4; strand(c, [W(V([x * 0.046, -0.076 + 0.018 * x * x, 0.076 - 0.030 * x * x])), W(V([x * 0.045, -0.115 + 0.018 * x * x, 0.101 - 0.034 * x * x])), W(V([x * 0.036, -0.152 + 0.022 * x * x, 0.101 - 0.026 * x * x])), W(V([x * 0.024, -0.188 + 0.034 * x * x, 0.094 - 0.012 * x * x]))], 0.0125 * F.s, 0.0095 * F.s, H, (3, 4), out=W(V([0, -0.10, 0.02])), k=0.98 + 0.08 * (i % 3), tip=0.14, root_=0.25, dark=1.0, n=14, seg=8)
    for s in (1, -1):   # plaits
        for j in range(3):
            t = np.linspace(0, 1, 13); strand(c, [W(V([s * 0.0165 + 0.0050 * math.sin(x * 12.6 + j * TAU / 3), -0.126 - 0.066 * x, 0.1125 - 0.004 * x + 0.0040 * math.sin(2 * (x * 12.6 + j * TAU / 3))])) for x in t], 0.0056 * F.s, 0.0050 * F.s, H, (3, 4), out=W(V([0, -0.15, 0.05])), n=22, seg=6, tip=0.6, root_=0.8, k=1.12 + 0.06 * j, ridge=0.05)
        wire(c, F, [(s * 0.0165, -0.190, 0.1085), (s * 0.0165, -0.199, 0.1080)], 0.0072, "#d8a04a", n=5, seg=14); strand(c, [W(V([s * 0.0165, y, 0.108])) for y in (-0.198, -0.207, -0.216, -0.225)], 0.0066 * F.s, 0.0058 * F.s, H, (3, 4), out=W(V([0, -0.2, 0.05])), n=8, seg=7, tip=0.15, k=1.1)
    tash(c, F, H, w=0.040, h=0.0098, droop=0.020, th=0.0100, k=1.12)
    # a wide felt hat with a pinched crown
    HT = "#5a4531"; wb = lambda T, i, y: np.stack([0 * T, (0.0115 * np.abs(np.sin(T)) ** 2 - 0.0070 * np.cos(T)) * (i in (3, 4, 5)) + (0.005 * np.abs(np.sin(T)) ** 2 - 0.003 * np.cos(T)) * (i in (2, 6)) - 0.016 * np.exp(-((T - math.pi) / 9) ** 2) * np.exp(-(np.sin(T) / 0.42) ** 2) * (i == 13) * (0.6 + 0.4 * np.cos(T)), 0 * T], 1)
    turned(c, F, [(0.000, 0.0890, 0.1030, 0, shade(HT, 0.5)), (0.005, 0.0950, 0.1100, 0, shade(HT, 0.6)), (0.0065, 0.135, 0.150, 0, shade(HT, 0.8)), (0.0060, 0.1720, 0.1880, 0, shade(HT, 0.95)), (0.0090, 0.1750, 0.1910, 0, shade(HT, 1.25)), (0.0115, 0.1720, 0.1880, 0, shade(HT, 1.05)), (0.0120, 0.135, 0.150, 0, HT), (0.0140, 0.1010, 0.1160, 0, shade(HT, 0.8)), (0.024, 0.0985, 0.1130, 0, HT), (0.055, 0.0960, 0.1105, -0.001, HT), (0.080, 0.0920, 0.1060, -0.003, HT), (0.096, 0.0820, 0.0960, -0.005, shade(HT, 1.08)), (0.1010, 0.0640, 0.0780, -0.006, shade(HT, 1.08)), (0.0960, 0.0300, 0.0420, -0.006, shade(HT, 0.9))], tilt=(-6, 0, -3), at=(0, 0.056, -0.010), wob=wb, rough=0.92, crease=70)
    turned(c, F, [(0.0140, 0.1010, 0.1160, 0, shade("#a8552f", 0.55)), (0.0155, 0.1032, 0.1182, 0, "#a8552f"), (0.0330, 0.1010, 0.1158, 0, shade("#a8552f", 1.1)), (0.0345, 0.0970, 0.1118, 0, shade("#a8552f", 0.55))], tilt=(-6, 0, -3), at=(0, 0.056, -0.010), caps=(False, False), crease=50)
    return F


def tilda(c):
    """the clockmaker: silver hair wound high, round gold spectacles, a quick amused look"""
    line = lambda a: 0.0675 - 0.0050 * np.exp(-(a / 0.13) ** 2) + 0.0030 * np.exp(-((np.abs(a) - 0.50) / 0.18) ** 2) - 0.046 * ss(0.66, 1.24, np.abs(a)) - 0.012 * np.exp(-((np.abs(a) - 1.26) / 0.10) ** 2) - 0.066 * ss(1.55, 2.3, np.abs(a))
    F = visage(c, "#f0d2bd", 1.15, iris="#3f8478", lips="#b8686a", brows="#a9a7ac", w=0.98, jaw=0.96, chin=0.88, jowl=1.0, corner=0.1, nose=0.98, wing=1.0, tip=1.1, bulb=0.5, nlen=1.15, tipup=-0.0014, hump=0.5, high=0.4, proj=1.05, smile=0.95, smirk=0.2, wave=0.5, mw=0.0235, full=0.8, age=1.0, hood=1.0, tilt=-0.04, lids=(0.0088, 0.0056), by=0.0022, bshape=(0.0030, 0.0030, -0.0016), bw=0.66, lashw=0.95, cheek=1.35, blush=1.2, neck=0.93, loose=1.0, earsize=1.14, glab=0, roots=(line, "#c9bfbd"))
    W, H = F.W, "#cfd0d8"; top = V([0, 0.1240, -0.0350]); o = W(V([0, 0.03, -0.012]))
    scalp(c, F, line, lambda a, u: 0.0075 + 0.010 * np.sin(np.clip(u, 0, 1) * math.pi), H, n=80, m=16, edge=0.32, skin="#f0d2bd", fade=lambda a: 0.10 + 0.08 * ss(0.7, 1.2, np.abs(a)), jag=0.0013, top=(0, 1, -0.32), comb=0.0022, sweep=0.5, dark=0.86)
    wisps(c, F, line, H, "#f0d2bd", spread(0.02, 1.0, 36, 3), reach=0.020, out=0.005, w=0.0012, lift=0.0062, turn=lambda a: 0.10 * np.sign(a), seed=4); wisps(c, F, line, H, "#f0d2bd", spread(1.0, 1.46, 14, 5), reach=0.022, out=0.007, w=0.0011, lift=0.005, turn=lambda a: 0.20 * np.sign(a), seed=6); wisps(c, F, line, H, "#f0d2bd", spread(1.7, 3.1, 30, 7), reach=0.020, out=0.007, w=0.0012, lift=0.005, turn=lambda a: 0.05 * np.sign(a), seed=8)
    for j, (r, y, tw) in enumerate(((0.0400, 0.0040, 0.0165), (0.0290, 0.0245, 0.0150), (0.0140, 0.0400, 0.0125))):   # the coil: a rope of three that climbs
        for i in range(3): t = np.linspace(0, 1, 15); strand(c, [W(top + V([math.sin(TAU * x + i * 2.1) * (r + 0.0035 * math.cos(x * 19 + i * 2.1)), y - 0.004 + 0.005 * x + 0.0042 * math.sin(x * 19 + i * 2.1), math.cos(TAU * x + i * 2.1) * (r + 0.0035 * math.cos(x * 19 + i * 2.1))])) for x in t], tw * 0.62 * F.s, tw * 0.66 * F.s, H, "head", out=W(top), n=26, seg=8, tip=0.55, root_=0.55, k=0.94 + 0.09 * i, fat=0.4)
    for s in (1, -1):   # two fine tendrils let go in front of each ear
        for j, L in enumerate((-0.040, -0.024)): strand(c, [W(V(p)) for p in ((s * 0.0730, 0.044, 0.016 + 0.004 * j), (s * 0.0775, 0.018, 0.021 + 0.005 * j), (s * 0.0770, -0.008, 0.026 + 0.004 * j), (s * (0.0765 - 0.001 * j), L, 0.020 + 0.008 * j))], 0.0024 * F.s, 0.0018 * F.s, "#e2e0e2", "head", out=o, n=14, seg=6, tip=0.08, root_=0.8, k=1.05)
    G_ = "#e2ae56"   # one long clock hand through the coil, with a pierced end
    a, b = top + V([-0.075, 0.000, 0.012]), top + V([0.082, 0.050, 0.018]); wire(c, F, [a, b], 0.0018, G_, n=4); d = (b - a) / np.linalg.norm(b - a); rim(c, F, b + d * 0.0075, (0, 0, 1), 0.0070, 0.0016, G_, n=22); wire(c, F, [b + d * 0.0145, b + d * 0.027], 0.0014, G_, n=3); disc(c, F, a - d * 0.004, (0, 0, 1), 0.0050, "#5ed8c8", dome=0.004, emis=0.15)
    for s in (1, -1):
        g = V([s * 0.0318 * F.form.w ** 0.5, 0.0010, 0.0905]); rim(c, F, g, (s * 0.12, -0.05, 1), 0.0228, 0.0013, G_, n=36); wire(c, F, [(s * 0.0550, 0.0060, 0.0870), (s * 0.0720, 0.0085, 0.0560), (s * 0.0780, 0.0060, 0.0060)], 0.0011, G_, n=10)
    wire(c, F, [(-0.0095, 0.0040, 0.0922), (0, 0.0072, 0.0945), (0.0095, 0.0040, 0.0922)], 0.0013, G_, n=8)
    g, nr = V([0.0600, 0.0345, 0.0850]), (0.35, 0.35, 1); rim(c, F, g, nr, 0.0125, 0.0015, G_, n=26); disc(c, F, g, nr, 0.0122, "#5ed8c8", dome=0.003, emis=0.12); wire(c, F, [(0.0520, 0.0140, 0.0885), (0.0560, 0.0215, 0.0880)], 0.0011, G_, n=3)   # one spare lens, swung up
    return F


def hollis(c):
    """the lamplighter: lean and weathered, pale eyes, a black beard with one white streak, a yellow watch cap"""
    line = lambda a: 0.052 - 0.0360 * ss(0.80, 1.16, np.abs(a)) - 0.030 * np.exp(-((np.abs(a) - 1.31) / 0.13) ** 2) - 0.073 * ss(1.65, 2.4, np.abs(a))
    F = visage(c, "#c2926f", 1.17, iris="#7fb4c4", lips="#a86a5c", brows="#2a2628", w=0.95, cheekw=1.02, jaw=0.98, chin=1.02, corner=0.9, long=0.008, nose=0.92, wing=0.96, hump=1.0, high=1.1, proj=1.08, nlen=1.12, smile=-0.05, smirk=0.2, wave=0.1, mw=0.0230, brow=1.1, hollow=1.3, cheek=1.4, age=0.45, square=0.5, deep=0.0016, ex=0.0325, ew=0.99, lids=(0.0068, 0.0052), tilt=0.05, bshape=(-0.0030, -0.0002, -0.0026), bw=1.35, lashw=0.4, full=0.82, neck=0.98, adam=1.0, blush=0.6, roots=(line, "#2c2a2e"))
    W, H = F.W, "#2c2a2e"
    scalp(c, F, line, lambda a, u: 0.0045 + 0.0045 * ss(1.5, 2.2, np.abs(a)), H, n=72, m=13, skin="#c2926f", fade=lambda a: 0.14 + 0.10 * ss(0.8, 1.2, np.abs(a)) - 0.16 * np.exp(-((np.abs(a) - 1.30) / 0.16) ** 2) + 0.06 * ss(1.7, 2.4, np.abs(a)), jag=0.0013, dark=0.8)
    wisps(c, F, line, H, "#c2926f", spread(0.80, 1.14, 14, 3), reach=0.014, out=0.004, w=0.0007, lift=0.003, turn=lambda a: 0.15 * np.sign(a), seed=4); wisps(c, F, line, H, "#c2926f", spread(1.14, 1.48, 14, 5), reach=0.015, out=0.003, w=0.0007, lift=0.0024, turn=lambda a: 0.08 * np.sign(a), seed=6); wisps(c, F, line, H, "#c2926f", spread(2.15, 3.12, 18, 7), reach=0.014, out=0.006, w=0.0008, lift=0.004, seed=8)
    ch_ = lambda a: np.exp(-(a / 0.36) ** 2)
    beard(c, F, lambda a: -0.052 - 0.030 * np.exp(-(a / 0.29) ** 4) + 0.060 * ss(0.75, 1.42, np.abs(a)) + 0.013 * np.exp(-((np.abs(a) - 1.52) / 0.16) ** 2), lambda a: -0.124 + 0.056 * ss(0.6, 1.6, np.abs(a)) + 0.040 * ss(1.25, 1.72, np.abs(a)), lambda a, v: 0.0068 + 0.0085 * ch_(a) * v, H, "#c2926f", drop=lambda a, v: 0.020 * ch_(a) * ss(0.45, 1.0, v), n=54, m=13, a1=1.72, streak=("#e4e0da", 0.13), light=1.25, dark=0.95)
    for i in range(7): x = (i - 3) / 3; strand(c, [W(V([x * 0.022, -0.086, 0.076 - 0.006 * x * x])), W(V([x * 0.021, -0.112, 0.094 - 0.010 * x * x])), W(V([x * 0.013, -0.134, 0.091 - 0.008 * x * x])), W(V([x * 0.005, -0.153 + 0.012 * abs(x), 0.086]))], 0.0090 * F.s, 0.0070 * F.s, "#e4e0da" if abs(x) < 0.4 else H, "head", out=W(V([0, -0.10, 0.03])), k=1.0 + 0.08 * (i % 3), tip=0.08, root_=0.25, dark=1.0, n=14, seg=8)
    tash(c, F, H, w=0.033, h=0.0075, droop=0.016, th=0.0075, k=1.1)
    # the watch cap: a deep ribbed turn-up and a soft crown
    Y = "#f0b62e"; n = 112 if HD[0] > 1 else 56; rb = lambda T, i, y: np.stack([np.sin(T), 0 * T, np.cos(T)], 1) * (0.0013 * np.cos(T * 28) * (0 < i < 10))[:, None] + np.stack([0 * T, 0.006 * np.cos(T) * (y < 0.09), 0 * T], 1)
    p = turned(c, F, [(0.0440, 0.0800, 0.0970, -0.008, shade(Y, 0.5)), (0.0420, 0.0855, 0.1035, -0.008, shade(Y, 0.85)), (0.0470, 0.0890, 0.1070, -0.008, Y), (0.0600, 0.0900, 0.1080, -0.009, shade(Y, 1.04)), (0.0740, 0.0890, 0.1065, -0.010, shade(Y, 1.04)), (0.0785, 0.0855, 0.1030, -0.011, shade(Y, 0.85)), (0.0775, 0.0825, 0.0995, -0.012, shade(Y, 0.6)), (0.0880, 0.0835, 0.1000, -0.013, shade(Y, 0.92)), (0.1060, 0.0790, 0.0950, -0.017, Y), (0.1240, 0.0660, 0.0800, -0.024, Y), (0.1360, 0.0430, 0.0530, -0.031, shade(Y, 1.03)), (0.1400, 0.0140, 0.0180, -0.036, shade(Y, 0.95))], n=n, wob=rb, kind="cloth", rough=0.95, crease=80, tilt=(-3, 0, 0)); p["c"] = np.clip(p["c"] * np.resize(np.array([1.10, 1.0, 0.80, 1.0] if HD[0] > 1 else [1.10, 0.80]), len(p["c"]))[:, None], 0, 1)
    disc(c, F, (0.0260, 0.0640, 0.0960), (0.26, 0.1, 1), 0.0100, "#e2ae56", dome=0.0025, kind="metal", rough=0.3); return F


def vesper(c):
    """the illusionist: violet hair cut sharp, violet eyes, a gold star at the cheek, a tall leaning hat"""
    line = lambda a: 0.0600 + 0.0040 * np.exp(-((np.abs(a) - 0.45) / 0.20) ** 2) - 0.034 * ss(0.6, 1.28, np.abs(a)) - 0.066 * ss(1.5, 2.4, np.abs(a))
    F = visage(c, "#b98a70", 1.13, iris="#8a52d8", lips="#8e3f5e", brows="#241a3c", w=0.90, cheekw=1.06, jaw=0.92, chin=0.8, long=0.005, corner=0.5, nose=0.73, wing=0.85, tip=0.86, proj=1.10, high=1.2, tipup=0.0014, nlen=1.05, full=1.30, mw=0.0215, smile=-0.05, smirk=0.85, wave=0.7, tilt=0.15, ew=1.12, lids=(0.0080, 0.0053), bshape=(-0.0032, 0.0034, 0.0058), bw=0.92, lashw=1.4, flick=1.2, cheek=1.6, hollow=0.7, neck=0.88, liner=0.9, shadow="#5a3fae", lash="#150e22", blush=0.6, gaze=(-0.05, 0.02), uneven=0.0014, ears=False, lipk=0.8, roots=(line, "#33265e"))
    W, H, T_ = F.W, "#33265e", "#9a55dc"; o = W(V([0, -0.01, -0.02]))
    scalp(c, F, line, lambda a, u: 0.0095, H, part=(-0.45, 0.8), n=60, m=10, skin="#b98a70", fade=0.13, jag=0.0013, dark=0.85)
    wisps(c, F, line, H, "#b98a70", spread(0.02, 1.1, 30, 3), reach=0.018, out=0.005, w=0.0012, lift=0.006, turn=lambda a: 0.10 * np.sign(a + 0.45), seed=4)
    fall(c, F, H, [1.16 + (TAU - 2.32) * i / 16 for i in range(17)], lambda a, i: (0.080, 0.022, -0.040, -0.092 - 0.020 * math.sin(a), -0.128 - 0.030 * math.sin(a)), lambda a, i: (0.84, 1.12, 1.19, 1.13, 0.99), 0.0225, 0.0105, tip=0.22, tipc=T_, drift=lambda a, i: V([0, 0, 0, -0.05, -0.14]) * np.sign(math.sin(a)))
    for j in range(5): strand(c, [W(V(p) + V([0.0022 * j, -0.005 * j + 0.005, -0.0030 * j])) for p in ((-0.034, 0.082, 0.066), (-0.004, 0.077, 0.090), (0.034, 0.057, 0.088), (0.062, 0.020, 0.066), (0.0735, -0.034, 0.052), (0.068, -0.086, 0.055), (0.060, -0.124, 0.060))], (0.0120 - 0.001 * j) * F.s, 0.0060 * F.s, H, "head" if j < 5 else (3, 4), out=o, k=1.0 + 0.12 * (j % 3), tip=0.05, n=18, seg=8, tipc=T_, light=1.3)
    for j in range(3): strand(c, [W(V(p) + V([-0.002 * j, -0.004 * j, -0.0025 * j])) for p in ((-0.036, 0.080, 0.064), (-0.056, 0.060, 0.068), (-0.071, 0.026, 0.050), (-0.075, -0.024, 0.042), (-0.069, -0.076, 0.046))], (0.0110 - 0.001 * j) * F.s, 0.0058 * F.s, H, "head", out=o, k=0.95 + 0.14 * j, tip=0.05, n=15, seg=8, tipc=T_, light=1.3)
    # gold leaf under the left eye: one star, two dots
    def leaf(x, y, r, pts=4, kk=0.34):
        A = [i * math.pi / pts for i in range(pts * 2)]; xy = [(x, y)] + [(x + math.sin(a) * r * (kk if i % 2 else 1) * 0.8, y + math.cos(a) * r * (kk if i % 2 else 1)) for i, a in enumerate(A)]; p = F.front(xy); nn = F.nrm(p); m = pts * 2
        c.add(W(p + nn * 0.0006), [(0, 1 + (i + 1) % m, 1 + i) for i in range(m)][::1], "#f2c66a", "head", rough=0.25, metal=0.6, emis=0.12, crease=180, kind="metal"); q = c.parts[-1]; q["n"] = nn; q["keep"] = q["fine"] = True; t = q["f"][0]; v = q["v"]
        if (np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]]) @ nn[0]) < 0: q["f"] = q["f"][:, ::-1]
    leaf(0.0365, -0.0205, 0.0085); leaf(0.0365, -0.0325, 0.0024, 4, 0.7); leaf(0.0480, -0.0165, 0.0020, 4, 0.7)
    # the hat
    HT, GD = "#2a2c66", "#f0c25a"; n = 48
    def bend(T, i, y): u = float(ss(0.06, 0.24, y)); return np.stack([np.full(len(T), 0.052 * u), (0.016 * np.abs(np.sin(T)) ** 2 - 0.006 * np.cos(T)) * (i in (3, 4, 5)) + 0.4 * (0.016 * np.abs(np.sin(T)) ** 2 - 0.006 * np.cos(T)) * (i in (2, 6)) - 0.30 * u * np.sin(T) * 0.09, np.full(len(T), -0.030 * u)], 1)
    turned(c, F, [(0.000, 0.0850, 0.1000, 0, shade(HT, 0.5)), (0.004, 0.0905, 0.1060, 0, shade(HT, 0.6)), (0.0050, 0.120, 0.136, 0, shade(HT, 0.8)), (0.0070, 0.1450, 0.1610, 0, shade(HT, 0.95)), (0.0098, 0.1478, 0.1638, 0, GD), (0.0125, 0.1450, 0.1610, 0, shade(HT, 1.1)), (0.0110, 0.120, 0.136, 0, HT), (0.0125, 0.0955, 0.1105, 0, shade(HT, 0.8)), (0.024, 0.0925, 0.1070, 0, HT), (0.060, 0.0880, 0.1015, 0, HT), (0.100, 0.0865, 0.0995, 0, HT), (0.140, 0.0885, 0.1010, 0, HT), (0.180, 0.0930, 0.1055, 0, HT), (0.212, 0.0990, 0.1115, 0, shade(HT, 1.1)), (0.2165, 0.0985, 0.1110, 0, GD), (0.2190, 0.0940, 0.1065, 0, shade(HT, 1.1)), (0.2150, 0.0420, 0.0480, 0, shade(HT, 0.8))], tilt=(-8, 0, -7), at=(0.002, 0.066, -0.012), wob=bend, rough=0.40, crease=70, n=n)
    turned(c, F, [(0.0125, 0.0955, 0.1105, 0, shade("#8a4cc8", 0.6)), (0.0140, 0.0975, 0.1125, 0, "#8a4cc8"), (0.0350, 0.0945, 0.1090, 0, shade("#8a4cc8", 1.15)), (0.0365, 0.0905, 0.1050, 0, shade("#8a4cc8", 0.6))], tilt=(-8, 0, -7), at=(0.002, 0.066, -0.012), rough=0.35, caps=(False, False), crease=50)
    return F


def cass(c):
    """the racer: warm tan skin, an easy open grin, a crop of loose curls under a checkered band"""
    line = lambda a: 0.056 - 0.0360 * ss(0.78, 1.14, np.abs(a)) - 0.026 * np.exp(-((np.abs(a) - 1.27) / 0.12) ** 2) - 0.056 * ss(1.65, 2.4, np.abs(a))
    F = visage(c, "#d3a37d", 1.17, iris="#8a6426", lips="#b56c60", brows="#26180f", w=1.0, jaw=1.02, chin=1.04, corner=0.5, puff=0.4, square=0.6, nose=1.08, wing=1.16, bulb=0.9, tipup=0.0022, dip=0.6, proj=0.96, nlen=0.95, smile=1.35, smirk=0.35, wave=0.6, mw=0.0282, ex=0.0340, tilt=0.0, lids=(0.0088, 0.0050), bshape=(0.0006, 0.0014, -0.0016), bw=1.7, uneven=0.0026, lashw=0.55, cheek=1.4, full=0.92, blush=1.1, neck=1.0, adam=0.6, roots=(line, "#3a261c"))
    W, H = F.W, "#3a261c"; rng = np.random.default_rng(4)
    grin(c, F, dark=0.3)
    scalp(c, F, line, lambda a, u: 0.0042, H, n=72, m=13, dark=0.6, light=0.6, skin="#d3a37d", fade=lambda a: 0.12 + 0.18 * ss(0.7, 1.2, np.abs(a)) + 0.10 * ss(1.6, 2.2, np.abs(a)), jag=0.0014)
    wisps(c, F, line, H, "#d3a37d", spread(0.78, 1.14, 12, 3), reach=0.013, out=0.004, w=0.0007, lift=0.003, turn=lambda a: 0.15 * np.sign(a), seed=4); wisps(c, F, line, H, "#d3a37d", spread(1.14, 1.46, 11, 5), reach=0.014, out=0.003, w=0.0007, lift=0.0024, turn=lambda a: 0.08 * np.sign(a), seed=6)
    for i in range(212):   # curls, long on top and short at the sides
        t = (i + 0.5) / 212; th = math.acos(1 - 1.30 * t); a = i * 2.39996; d = V([math.sin(th) * math.sin(a), math.cos(th), math.sin(th) * math.cos(a)]); y = 0.018 + d[1] * 0.098 if d[1] > 0.6 else float(root(F.form.smooth, V([[0, 0.018, -0.012]]), d[None], 0.26)[0][1])
        if (d[2] > 0.20 and y < 0.069) or (d[2] > -0.30 and y < 0.030 and abs(d[0]) > 0.6) or 0.038 < y < 0.067: continue
        lf = float(ss(0.35, 0.9, d[1])); fr = max(0.0, d[2]) * lf; p0 = root(F.form.smooth, V([[0, 0.018, -0.012]]), d[None], 0.26)[0] + d * 0.0015; y = p0[1]; u = np.cross(d, V([0.3, 1, 0.2])); u /= np.linalg.norm(u); w = np.cross(d, u); b = rng.random() * 6; r = 0.0060 + 0.0040 * lf + 0.0025 * rng.random(); hg = 0.009 + 0.019 * lf * (0.75 + 0.5 * rng.random()); m_ = 7
        strand(c, [W(p0 + d * (hg * j / (m_ - 1)) + (u * math.cos(b + j * 1.05) + w * math.sin(b + j * 1.05)) * r * (0.6 if j == 0 else 1 - 0.05 * j) + V([0, 0.002 * lf, 0.010 * fr * (j / (m_ - 1)) ** 2])) for j in range(m_)], (0.0060 + 0.0014 * lf) * F.s, (0.0050 + 0.0012 * lf) * F.s, H, "head", out=W(V([0, 0.02, -0.012])), n=12, seg=6, tip=0.30, root_=0.8, k=0.80 + 0.45 * rng.random(), ridge=0.06, light=1.3, dark=0.8)
    n = 40; A = np.linspace(0, TAU, n + 1); v = []; Fc = []; cc = []; nn = []; bl = lambda a: 0.0095 * np.exp(-((np.abs((a + math.pi) % TAU - math.pi) - 2.15) / 0.62) ** 2); g = lambda a, y, o: V([math.sin(a) * (0.0812 + o + bl(a)), y + 0.006 * math.cos(a), math.cos(a) * (0.0985 + o + bl(a)) - 0.0085])   # the band: sharp squares
    for r, (y0, y1) in enumerate(((0.0420, 0.0530), (0.0530, 0.0640))):
        for j in range(n): b = len(v); v += [g(A[j], y0, 0.0052), g(A[j + 1], y0, 0.0052), g(A[j + 1], y1, 0.0052), g(A[j], y1, 0.0052)]; nn += [V([math.sin(x), 0, math.cos(x)]) for x in (A[j], A[j + 1], A[j + 1], A[j])]; Fc += [(b, b + 1, b + 2), (b, b + 2, b + 3)]; cc += [hexc("#f4eedd") if (j + r) % 2 else hexc("#d8402c")] * 4
    v, cc, nn = W(np.array(v)), np.array(cc), np.array(nn)
    for q in range(0, len(Fc), 54): t = np.array(Fc[q:q + 54]); b = t.min(); e = t.max() + 1; c.add(v[b:e], t - b, lambda _: cc[b:e], "head", kind="cloth", rough=0.7, crease=20); c.parts[-1]["n"] = nn[b:e]   # in pieces small enough to go into the light mesh whole
    for y0, y1, q in ((0.0400, 0.0420, 0), (0.0640, 0.0660, 1)): turned(c, F, [((y0, y1)[q], 0.0780, 0.0953, -0.0085, shade("#26262c", 0.6)), ((y0, y1)[q] + (0.0004 if not q else -0.0004), 0.0862, 0.1035, -0.0085, "#26262c"), ((y1, y0)[q], 0.0864, 0.1037, -0.0085, "#26262c")][::1 if not q else -1], n=n, wob=lambda T, i, y: np.stack([np.sin(T) * bl(T), 0.006 * np.cos(T), np.cos(T) * bl(T)], 1), caps=(False, False), crease=50)
    return F


LOOKS = {k: v for k, v in list(globals().items()) if k in ("mara", "wren", "odell", "ash", "juno", "bram", "tilda", "hollis", "vesper", "cass")}
