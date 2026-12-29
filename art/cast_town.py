"""The people of the tram town, the ones who are saved: six of them, a mix of ages and builds, in ordinary clothes.
Each has wool near the face, something light on the head or the shoulders and something carried from home, so the street camera tells them from a Ringer and from the dead. survivor_a and survivor_b come first; the others share their bones.
How big: about 10,000 triangles, a little under the light mesh of a Ringer. The face, the hair and the hands keep all of theirs and big plain cloth is thinned."""
import os
from cast import *  # noqa
import looks
from cast import person  # noqa
from hair import lay, cast_out, ORG, scalp, strand, beard, tash
from heads import root
from peoplelib import KIND, reduce_mesh, nets, bl_mesh
import bpy

TAU_ = 2 * math.pi
def sh_(col, k): return "#%02x%02x%02x" % tuple(int(round(255 * min(1.0, float(x) * k))) for x in hexc(col))
MOST, DENS = 10500, 0.68


class Town(Figure):
    """a Figure with softer baked shade: these faces must stay warm at any hour"""
    def finish(self, **kw): kw.setdefault("ao_min", 0.72); return super().finish(**kw)


def lean(c, most=MOST):
    """drops what no one can see. The face, the hair, the hands and small trim stay as they are; ears and big plain cloth are thinned to what is left"""
    c.unseen(); skin = KIND["skin"]; fix, thin = [], []
    for p in c.parts:
        k, n = p["m"][0, 4] * 255, len(p["f"]); two = n < 1100 and np.abs(p["c"][p["f"][:, 0]] - p["c"][p["f"][:, 1]]).max() > 0.22     # an edge between two colors smears when it is thinned
        (thin if not p.get("fine") and p.get("n") is None and n > (300 if abs(k - skin) < 0.5 or p.get("keep") else 150) and not two else fix).append(p)
    a, b = sum(len(p["f"]) for p in fix), sum(len(p["f"]) for p in thin); q = (most - a) / max(1, b); o = Town(c.name, c.J)
    if q < 1:
        for p in thin:
            w = int(320 if abs(p["m"][0, 4] * 255 - skin) < 0.5 else max(90, len(p["f"]) * max(0.50, q))); v, f = reduce_mesh(p["v"], p["f"], w, 0); near = np.array([np.argmin(((p["v"] - x) ** 2).sum(1)) for x in v]); fix.append(dict(v=v, f=f, c=p["c"][near], m=p["m"][near], W=p["W"][near], cr=max(p["cr"], 65)))
    else: fix += thin
    if os.environ.get("TELL"): inv = {v: k for k, v in KIND.items()}; print(" ".join(f"{i}:{inv[int(round(p[chr(109)][0, 4] * 255))]}{len(p[chr(102)])}{chr(42) if any(p is t for t in thin) else str()}" for i, p in enumerate(c.parts) if len(p["f"]) > 60))
    o.parts = fix; print(f"  {c.name}: kept {a}, thinned {b} by {q:.2f}"); return o


def cap_(c, F, line, rows, col_n=30, top=(0, 1.0, -0.35), at=ORG, kind="cloth", rough=0.85, fold=None, wear=0.5, bind="head", crease=78):
    """cloth that lies on the skull whatever its shape. line(a): the height of its edge at the angle a. rows from the edge up: (0 at the edge to 1 at the top, how far it stands off, color)"""
    a0 = np.linspace(-math.pi, math.pi, col_n, endpoint=False); ax = np.column_stack([np.sin(a0), 0 * a0, np.cos(a0)]); base = root(F.form.smooth, np.column_stack([0 * a0, line(a0), 0 * a0 - 0.012]), ax, 0.2) - ORG; base /= np.linalg.norm(base, axis=1, keepdims=True); tp = V(top, float); tp /= np.linalg.norm(tp); om = np.arccos(np.clip(base @ tp, -1, 1)); G = []; C = []
    for u, off, k in rows:
        w = om * (1 - u); d = tp[None] * (np.sin(om - w) / np.sin(om))[:, None] + base * (np.sin(w) / np.sin(om))[:, None]; e = off + (fold(a0, u) if fold else 0 * a0); G.append(F.W(cast_out(F, d) + d * e[:, None])); C.append(np.tile(hexc(k), (col_n, 1)))
    sheet(c, np.array(G), np.array(C), bind, closed=True, caps=(False, True), kind=kind, rough=rough, crease=crease, wear=wear, ref=F.W(ORG)); c.parts[-1]["fine"] = True


def torso_(c, w, d, waist, hips, hem, sx, extra=(), T=None, ys=None, fold=None, neck=0.068):
    """the shell of a coat, a shirt or a cardigan. waist, hips and hem: (height, half width, half depth, z)"""
    J = c.J; ny, sy = J[3][1], J[5][1]; T = ring_t(18) if T is None else T
    G = shell(None, trunk(ny, sy, sx, w, d, neck=neck) + [waist, hips, hem], T, ys, disp_=fold); return G, T


def folds(k, amp, y0, y1): return lambda t, y, u: amp * np.cos((t - math.pi) * k) * ss(y0, y1, y)


def curls(c, F, line, col, top, side, lo=0.50, N=190, n=50, m=18, size=0.0055, down=0.0015, k=1.0):
    """close natural curls: a cap that follows the skull and ends at the hairline, top thick above and side thick over the ears, with small coils in its skin. lo: how dark it is between the coils"""
    q = 1 - 1.55 * (np.arange(N) + 0.5) / N; a = np.arange(N) * 2.39996; Q = np.column_stack([np.sqrt(1 - q * q) * np.sin(a), q, np.sqrt(1 - q * q) * np.cos(a)]) + 0.035 * np.sin(np.arange(N)[:, None] * V([3.1, 5.3, 7.7])); Q /= np.linalg.norm(Q, axis=1, keepdims=True)
    a0 = np.linspace(-math.pi, math.pi, n, endpoint=False); base = root(F.form.smooth, np.column_stack([0 * a0, line(a0) + down, 0 * a0 - 0.012]), np.column_stack([np.sin(a0), 0 * a0, np.cos(a0)]), 0.2) - ORG; base /= np.linalg.norm(base, axis=1, keepdims=True); tp = V([0, 0.94, -0.34]); om = np.arccos(np.clip(base @ tp, -1, 1)); G = []; C = []
    for i in range(m):
        u = 0.03 + 0.97 * (i / (m - 1)) ** 0.86; w = om * u; d = tp[None] * (np.sin(om - w) / np.sin(om))[:, None] + base * (np.sin(w) / np.sin(om))[:, None]; b = np.exp(-((d[:, None] - Q[None]) ** 2).sum(2).min(1) / size); e = float(ss(1.0, 0.70, u)); full = (top - (top - side) * ss(0.55, 1.25, np.abs(a0)) * ss(0.35, 0.85, u)) * (1 - (1 - e) ** 2.2) + 0.0004
        G.append(cast_out(F, d) + d * (full * (0.80 + 0.30 * b))[:, None]); C.append(np.array(hexc(col))[None] * k * ((lo + (1.02 - lo) * b + 0.10 * d[:, 1]) * (0.72 + 0.28 * float(ss(1.0, 0.86, u))))[:, None])
    G = np.array(G); sheet(c, F.W(G.reshape(-1, 3)).reshape(m, n, 3), np.clip(np.array(C), 0, 1), "head", closed=True, caps=(True, False), wear=0, kind="fur", rough=0.85, crease=180, ref=F.W(ORG)); c.parts[-1]["fine"] = True


def plait(c, F, pts, w, col, bind, lumps=8, seg=8, tie=None, k=1.0):
    """a braid: two sides that swell by turns, combed along"""
    n = lumps * 3 + 1; P = curve(pts, n); u = np.linspace(0, 1, n); x, z, _ = path_frames(P); T = np.linspace(0, TAU_, seg, endpoint=False); r = w * np.interp(u, [0, 0.08, 0.75, 1], [0.8, 1.0, 0.92, 0.55]); G = []; C = []
    for i in range(n):
        q = u[i] * lumps * math.pi; a, b = abs(math.sin(q)) ** 0.7, abs(math.cos(q)) ** 0.7; s_ = np.sin(T); sw = np.where(s_ > 0.1, 0.78 + 0.34 * a, np.where(s_ < -0.1, 0.78 + 0.34 * b, 0.86)); G.append(P[i] + x[i] * (s_ * r[i] * sw * 1.12)[:, None] + z[i] * (np.cos(T) * r[i] * 0.80 * sw)[:, None]); C.append(np.array(hexc(col))[None] * k * (0.40 + 0.70 * (sw - 0.6) / 0.5)[:, None])
    lay(c, np.array(G), np.array(C), bind, closed=True, caps=(True, True))
    if tie: e, f = P[-2], P[-1]; dn = (f - e) / np.linalg.norm(f - e); pipe(c, [f - dn * 0.010, f - dn * 0.008, f + dn * 0.006, f + dn * 0.008], [w * 0.50, w * 0.72, w * 0.72, w * 0.50], tie, bind, seg=8, kind="cloth", crease=50); strand(c, [f + dn * 0.004, f + dn * 0.022, f + dn * 0.046], w * 0.62, w * 0.46, col, bind, n=6, seg=6, tip=0.10, root_=0.6, out=f + V([0, 0, -0.1]), k=k * 1.05)


def scarf_(c, r, y, th, col, stripe, tails, bind=(2, 3), z=0.004, n=20, wide=1.0, ring=True):
    """a wool scarf wound once round the neck, plump in front, with flat ends that hang where tails say"""
    p = c.J[3]; k_ = 5; e = 0.03; wd = TAU_ / k_
    if stripe is not None and ring: A = np.sort(np.concatenate([[i * wd + o + 0.45 for o in (0.0, e, wd * 0.18, wd * 0.36, wd * 0.36 + e, wd * 0.68)] for i in range(k_)]) % TAU_); on = np.array([e * 0.9 <= (a - 0.45) % wd <= wd * 0.36 + 1e-6 for a in A])
    else: A = np.linspace(0, TAU_, n, endpoint=False)
    n = len(A); f = np.exp(-(np.minimum(A, TAU_ - A) / 0.8) ** 2); B = np.linspace(0, TAU_, 7, endpoint=False); G = []; C = []
    for b in np.append(B, TAU_):
        rr = r * wide * (1 + 0.05 * np.sin(A * 3 + 1)) + th * 0.62 * math.cos(b) * (1 + 0.2 * f); G.append(np.stack([np.sin(A) * rr, p[1] + y + th * math.sin(b) * (1 + 0.16 * f) - 0.020 * f + 0.004 * np.sin(A * 4 + b), np.cos(A) * rr * 0.95 + z + 0.010 * f], 1)); C.append(np.tile(hexc(col), (n, 1)) * (0.93 + 0.10 * math.sin(b)))
    G = np.array(G); C = np.array(C)
    if stripe is not None and ring: C[:, on] = hexc(stripe)
    sheet(c, G, np.clip(C, 0, 1), bind, closed=True, wear=0.4, kind="knit", rough=0.95, crease=85, ref=None)
    for pts, w, b in tails:
        m = 11; P = curve(pts, m); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); N = V([0, 0, 1.0]) - d * d[:, 2:3]; N /= np.linalg.norm(N, axis=1, keepdims=True); x = np.cross(d, N); u = np.linspace(0, 1, m); W = w * np.interp(u, [0, 0.3, 1], [0.62, 0.94, 1.06])
        G = np.stack([P + x * (q * W)[:, None] + N * (0.009 * (1 - q ** 4) + e) for q, e in ((-1, 0), (-0.86, 0.004), (0, 0.006), (0.86, 0.004), (1, 0))], 1); C = np.tile(hexc(col), (m, 5, 1))
        if stripe is not None: P2 = G.copy(); q0, q1 = -5, -3; G[q0 + 0] = P2[q0 + 1] * 0.94 + P2[q0] * 0.06; G[q1 + 0] = P2[q1 - 1] * 0.06 + P2[q1] * 0.94; C[q0 + 1:q1] = hexc(stripe); G[q0 + 1] = P2[q0 + 1]; G[q1 - 1] = P2[q1] * 0.88 + P2[q1 - 1] * 0.12
        sheet(c, G, C, b, thick=0.010, inner=0.7, back=(0, -1), ref=P.mean(0) - V([0, 0, 0.2]), wear=0.3, kind="knit", rough=0.95, crease=80)
        for i in range(5): q = P[-1] + x[-1] * W[-1] * (-0.8 + 0.4 * i) + N[-1] * 0.003; pipe(c, [q, q + d[-1] * 0.030], [0.0085, 0.0050], hexc(col) * (0.95 if i % 2 else 0.85), b, seg=4, caps=(False, True), kind="knit", rough=0.95)


def sling_(c, G, T, s, y0, w, col, bind="torso_noarm", lift=0.008, n=24, t=0.006, kind="leather"):
    """a strap from the shoulder of side s to the other hip and back up, close on the cloth"""
    sy = c.J[5][1]; P, N = [], []; A = np.linspace(-math.pi, math.pi, 73); W_ = max(on_grid(G, T, None, a, y0)[0][0] for a in A)
    for a in np.linspace(0, TAU_, 17)[:-1]:
        k = 0.5 + 0.5 * math.cos(a); y = y0 + (sy + 0.030 - y0) * k ** 0.85; x = s * (-W_ * 0.97 * (1 - k) + 0.120 * k); f = 1 if math.sin(a) >= -1e-6 else -1
        if k > 0.90 and math.sin(a) > -1e-6: P.append(V([s * 0.114, sy + 0.066 - 0.026 * abs(math.sin(a)), 0.075 * math.sin(a)])); N.append(V([s * 0.25, 1, 1.1 * math.sin(a)])); continue
        if k > 0.74: continue
        q = [(abs(g[0][0] - x) + (0 if g[0][2] * f > -0.02 else 1), i_) for i_, g in enumerate(on_grid(G, T, None, b, y, lift) for b in A)]; g = on_grid(G, T, None, A[min(q)[1]], y, lift); P.append(g[0]); N.append(g[1])
    p, q = on_grid(G, T, None, s * (math.pi - 0.66), sy - 0.020, lift); P += [p, V([s * 0.112, sy + 0.050, -0.070]), P[0]]; N += [q, V([0, 0.8, -0.6]), N[0]]; ribbon(c, P, w, t, col, bind, n=n, ref=N, kind=kind)


def shut(G, T):
    """a shell with its first column again at the end, so things can be laid over its back seam"""
    return np.concatenate([G, G[:, :1]], 1), np.append(T, T[0] + TAU_)


def girdle(c, G, T, y, h, col, lift=0.009, bind="torso", n=22, kind="cloth"):
    """a plain band of cloth round a waist"""
    R = [on_grid(G, T, None, a, y) for a in np.linspace(-math.pi, math.pi, n, endpoint=False)]; sheet(c, [[p + V([N[0], 0, N[2]]) / math.hypot(N[0], N[2]) * o + V([0, d, 0]) for p, N in R] for d, o in ((h, 0.0), (h * 0.86, lift), (-h * 0.86, lift), (-h, 0.0))], col, bind, closed=True, wear=0, kind=kind, crease=50, ref=V([0, y, 0]))


def peak(c, F, at, tl, col, rx=0.085, rz=0.1015, a=1.0, L=0.034, drop=0.012, n=13):
    """the soft peak of a cloth cap"""
    A = np.linspace(-a, a, n); R = rotm(*tl); G = []
    for q, (o_, y) in enumerate(((0.0, 0.002), (0.5, -0.25 * drop), (0.94, -0.85 * drop), (1.0, -1.05 * drop), (0.92, -1.25 * drop), (0.0, -0.45 * drop))): w_ = np.cos(A / a * math.pi / 2) ** 0.55; G.append(np.stack([np.sin(A) * (rx + o_ * L * 0.6 * w_), y * w_, np.cos(A) * rz + o_ * L * w_ * (0.35 + 0.65 * np.cos(A))], 1) @ R.T + V(at))
    G = np.array(G); sheet(c, F.W(G.reshape(-1, 3)).reshape(G.shape), np.array([np.tile(hexc(sh_(col, k)), (n, 1)) for k in (0.9, 1.0, 1.06, 0.95, 0.75, 0.6)]), "head", wear=0, kind="cloth", rough=0.85, crease=60, ref=F.W(V([0, 0.030, 0.09])))


def satchel(c, p, n, w, h, d, col, trim, bind, btn="#dca24a"):
    """a soft square bag with a flap that comes low and one strap down its middle"""
    M = frame_to(n); p = V(p, float); ry = math.degrees(math.atan2(n[0], n[2])); c.box(p, [w, h, d], cloth_tone(col, low=0, var=0.05), bind, (0, ry, 0), d * 0.30, kind="leather", rough=0.55, crease=50); X = np.linspace(-1, 1, 5); R = []; C = []
    for y, z, k in ((0.50, -0.46, 0.85), (0.56, 0.0, 0.95), (0.49, 0.56, 1.12), (0.06, 0.62, 1.0), (-0.12, 0.61, 0.98), (-0.16, 0.60, 0.7)): R.append([p + M @ V([x * w * 0.525, (y + (0.05 * x * x if y < 0 else 0)) * h, z * d]) for x in X]); C.append(np.tile(hexc(sh_(col, k * 0.86)), (5, 1)))
    sheet(c, R, np.clip(np.array(C), 0, 1), bind, thick=0.005, back=(-1,), ref=p, wear=0, kind="leather", rough=0.5, crease=55); ribbon(c, [p + M @ V([0, y * h, z * d]) for y, z in ((0.50, 0.60), (0.05, 0.68), (-0.30, 0.62))], w * 0.075, 0.004, trim, bind, n=3, ref=[M[:, 2]] * 3); button(c, p + M @ V([0, -0.02 * h, d * 0.70]), n, 0.011, bind, btn, 8)


def bare(c, s, skin, r=(0.047, 0.043, 0.031), t0=0.0):
    """a forearm out of a rolled sleeve"""
    o = 6 if s > 0 else 9; e, w = c.J[o], c.J[o + 1]; d = w - e; pipe(c, [e + d * t for t in (t0 - 0.05, t0 + 0.08, 0.30, 0.62, 0.90, 1.06)], [r[0] * 0.9, r[0] * 0.98, r[1] * 1.02, r[1] * 0.86, r[2], r[2] * 0.98], lambda v: np.array(hexc(skin))[None] * (0.96 + 0.07 * vnoise(v, 20, 3))[:, None], o, seg=9, n=8, kind="skin", rough=0.6, crease=120)


def rolled(c, s, col, t=0.10, r=0.057, l=0.040):
    """the roll of a sleeve just past the elbow"""
    o = 6 if s > 0 else 9; e, w = c.J[o], c.J[o + 1]; d = (w - e) / np.linalg.norm(w - e); q = e + (w - e) * t; pipe(c, [q - d * l * 0.5, q - d * l * 0.40, q, q + d * l * 0.40, q + d * l * 0.5, q + d * l * 0.38], [r * 0.80, r * 0.98, r * 1.06, r * 0.98, r * 0.84, r * 0.66], lambda v: np.tile(hexc(col), (len(v), 1)), o, seg=11, caps=(False, False), kind="cloth", crease=60)


# ------------------------------------------------------------------ the six
@person
def survivor_a():
    """a young woman off to the early tram: a coral wool coat with cream at the neck, a big cream beret, a chestnut braid, a pack and a rolled blanket"""
    J = skel(1.68, sh=0.175, neck=0.082); c = Figure("survivor_a", J); c.slim = 0.9
    CO, CR, H, SK, MO = "#e08a6c", "#eddcb8", "#7a4326", "#e8b795", "#5f8a78"; coat = cloth_tone(CO, low=0.0, var=0.05); ny, sy, hy, cy = J[3][1], J[5][1], J[0][1], J[2][1]; sx, wy = J[5][0], hy + 0.09
    line = lambda a: 0.0560 + 0.0050 * np.exp(-((np.abs(a) - 0.40) / 0.20) ** 2) - 0.034 * ss(0.6, 1.28, np.abs(a)) - 0.062 * ss(1.5, 2.4, np.abs(a))
    F = looks.visage(c, SK, dens=DENS, s=1.17, iris="#66703e", lips="#c26a5e", brows="#6a3a20", w=0.99, cheekw=1.05, jaw=0.96, chin=0.90, long=-0.004, puff=0.9, corner=0.1, nose=0.86, wing=1.04, bulb=0.5, tipup=0.0030, dip=0.8, proj=0.90, nlen=0.88, smile=1.05, smirk=0.1, wave=0.6, mw=0.0238, full=1.02, ex=0.0342, ew=1.06, tilt=0.04, lids=(0.0104, 0.0062), by=0.0024, bshape=(0.0030, 0.0024, -0.0018), bw=0.92, lashw=1.05, flick=0.35, cheek=1.35, freckles=0.8, blush=1.5, neck=0.90, earsize=0.95, roots=(line, H))
    W = F.W; o = W(V([0, 0.0, -0.012])); scalp(c, F, line, lambda a, u: 0.0020 + 0.0065 * ss(0.74, 0.92, u), H, n=52, m=11, skin=SK, fade=0.07, dark=0.85)
    for j in range(3): strand(c, [W(V(p) + V([-0.002 * j, -0.006 * j + 0.003, -0.0025 * j])) for p in ((0.026, 0.057, 0.0865), (0.002, 0.056, 0.0935), (-0.040, 0.043, 0.0870), (-0.069, 0.014, 0.060), (-0.0775, -0.026, 0.042), (-0.071, -0.058, 0.044))], (0.0125 - 0.001 * j) * F.s, 0.0060 * F.s, H, "head", out=o, k=1.0 + 0.12 * j, tip=0.06, n=12, seg=7, light=1.25)
    for j in range(2): strand(c, [W(V(p) + V([0.002 * j, -0.004 * j, -0.002 * j])) for p in ((0.022, 0.057, 0.0870), (0.048, 0.048, 0.0810), (0.0720, 0.024, 0.052), (0.0785, -0.014, 0.038), (0.0750, -0.048, 0.040))], (0.0115 - 0.001 * j) * F.s, 0.0060 * F.s, H, "head", out=o, k=1.0 + 0.10 * j, tip=0.10, n=10, seg=7, light=1.25)
    nk = J[3]; plait(c, F, [W(V([0.052, -0.030, -0.040])), W(V([0.082, -0.075, -0.012])), nk + V([0.118, 0.010, 0.062]), nk + V([0.122, -0.085, 0.142]), nk + V([0.112, -0.200, 0.162]), nk + V([0.106, -0.275, 0.160])], 0.0235, H, (2, 3), lumps=9, tie=MO, k=1.12)
    # the tam: a ribbed band and a full soft crown, gathered into it, that falls back and to one side
    n = 28; gt = lambda i: float(ss(2.5, 7.5, i)); rb = lambda T, i, y: np.stack([np.sin(T), 0 * T, np.cos(T)], 1) * (0.0013 * np.cos(T * 18) * (0 < i < 3) + 0.0030 * np.cos(T * 9) * (3 < i < 7))[:, None] + np.stack([np.full(n, 0.013 * gt(i)), -0.012 * np.sin(T) * gt(i) + 0.010 * np.cos(T) * gt(i), np.full(n, -0.020 * gt(i))], 1)
    looks.turned(c, F, [(0.000, 0.0810, 0.0985, 0, sh_(CR, 0.55)), (0.0010, 0.0880, 0.1058, 0, sh_(CR, 0.90)), (0.0190, 0.0885, 0.1065, 0, sh_(CR, 0.94)), (0.0205, 0.0862, 0.1036, 0, sh_(CR, 0.66)), (0.0290, 0.0990, 0.1160, 0, sh_(CR, 0.90)), (0.0440, 0.1110, 0.1270, 0, sh_(CR, 0.98)), (0.0620, 0.1130, 0.1290, 0, CR), (0.0790, 0.1020, 0.1170, 0, sh_(CR, 1.03)), (0.0910, 0.0760, 0.0880, 0, sh_(CR, 1.05)), (0.0960, 0.0420, 0.0490, 0, sh_(CR, 1.05)), (0.0970, 0.0140, 0.0170, 0, CR)], tilt=(-10, 0, -4), at=(0, 0.045, -0.010), n=n, wob=rb, kind="knit", rough=0.95, crease=85)
    q = W(V([0.026, 0.150, -0.052])); c.blob(ell(q, 0.0250), 120, CO, "head", vox=0.0075, kind="fur", crease=110)
    # the coat: a clean A line, a deep cream hem band, horn toggles
    hem = 0.660; T = ring_t(24); fo = folds(6, 0.0085, hy + 0.05, hem)
    G = shell(None, trunk(ny, sy, sx, 0.168, 0.119) + [(cy - 0.02, 0.166, 0.126, 0.008), (wy + 0.03, 0.150, 0.120, 0.006), (hy - 0.02, 0.177, 0.140, 0.002), (hem, 0.226, 0.176, -0.006)], T, [ny + 0.012, sy + 0.05, sy + 0.028, sy - 0.012, sy - 0.07, cy, wy + 0.03, hy + 0.02, hy - 0.10, hem + 0.050, hem + 0.046, hem + 0.004, hem], disp_=fo)
    C = gpaint(G, T, coat); C[-3:] = hexc(sh_(CO, 0.70)); C[-1] *= 0.9; sheet(c, G, C, "skirt0.75", closed=True, thick=0.008, inner="#8a4a38", back=(-4, -1), kind="cloth", crease=80, rough=0.9, wear=0.4)
    laid(c, G, T, [(ny - 0.02, -0.18, 0.18), (cy, -0.16, 0.16), (wy, -0.17, 0.17), (hy - 0.08, -0.14, 0.14), (hem + 0.004, -0.13, 0.13)], sh_(CO, 1.08), "skirt0.75", lift=0.007, thick=0.006, n=3)
    for i in range(4):
        q, N = on_grid(G, T, None, 0.0, cy + 0.030 - i * 0.075, 0.015); b = "torso" if i < 3 else "skirt0.75"; pipe(c, [q + V([-0.040, 0, -0.004]), q + V([0, 0, 0.002]), q + V([0.040, 0, -0.004])], [0.0042] * 2, "#8a5a34", b, seg=3, n=3, kind="leather"); pipe(c, [q + V([-0.021, 0.002, 0.003]), q + V([-0.013, 0.001, 0.005]), q + V([0.013, -0.001, 0.005]), q + V([0.021, -0.002, 0.003])], [0.0028, 0.0078, 0.0078, 0.0028], "#f0d9a8", b, seg=5, n=4, kind="plain", rough=0.35, crease=120)
    for s in (1, -1): patch(c, G, T, *sorted((s * 0.57, s * 1.27)), hy - 0.058, hy - 0.018, sh_(CO, 0.76), "skirt0.75", n=(2, 5), lift=0.008, wear=0)
    scarf_(c, 0.088, 0.020, 0.034, CR, MO, [([nk + V([-0.034, 0.000, 0.110]), nk + V([-0.046, -0.070, 0.142]), nk + V([-0.052, -0.160, 0.158]), nk + V([-0.054, -0.225, 0.158])], 0.034, (1, 2))])
    for s in (1, -1):
        A_ = arms(c, s, (0.074, 0.063, 0.052), coat, seg=9, to=0.82, rough=0.9); cuffs(c, s, 0.053, sh_(CO, 0.70), l=0.050, to=0.92, flare=1.18, seg=12); hands(c, s, "#dcab8a", 1.06, glove=False, nails="#f0c0ae")
        legs_(c, s, (0.088, 0.067, 0.056), cloth_tone("#7f6a55", low=0), seg=9, to=0.45); boots(c, s, "#8a5030", 1.04, top=0.32, laces="#f3e6c8", cuff="#f3e6c8", sole="#4a3224", welt="#d8b888", seg=10)
        q1, q2, q3 = (on_grid(G, T, None, s * t, y, 0.006)[0] for t, y in ((1.08, cy - 0.11), (0.92, cy + 0.05), (0.80, sy + 0.010))); ribbon(c, [q1, q2, q3, [s * 0.116, sy + 0.062, -0.005], [s * 0.1, sy + 0.02, -0.112], [s * 0.09, cy, -0.135]], 0.0165, 0.006, "#6a4a32", "torso_noarm", n=10, ref=[[s * 0.6, 0, 1], [s * 0.4, 0, 1], [0, 0.4, 1], [0, 1, 0], [0, 0.4, -1], [0, 0, -1]])
    # a canvas pack and a rolled blanket with two stripes
    y = cy; pk = cloth_tone(MO, low=0, var=0.05); c.blob(U(rbox([0, y - 0.035, -0.195], [0.126, 0.160, 0.066], 0.040), rbox([0, y - 0.090, -0.262], [0.088, 0.070, 0.028], 0.024), k=0.010), 380, pk, "torso_noarm", vox=0.012, kind="cloth", crease=70)
    X = np.linspace(-1, 1, 5); sheet(c, [[V([x * 0.130 * k, y + yy, z]) for x in X] for yy, z, k in ((0.110, -0.135, 0.96), (0.124, -0.200, 1.0), (0.104, -0.266, 1.0), (0.010, -0.274, 0.98))], sh_(MO, 0.80), "torso_noarm", thick=0.006, back=(-1,), ref=[0, y, -0.15], kind="cloth", crease=60)
    Z = [-0.172, -0.168, -0.122, -0.118, -0.098, -0.094, 0.094, 0.098, 0.118, 0.122, 0.168, 0.172]; T_ = np.linspace(0, TAU_, 14, endpoint=False); G_ = [[V([x, y + 0.170 + math.sin(a) * r, -0.200 + math.cos(a) * r]) for a in T_] for x, r in zip(Z, [0.036] + [0.050] * 10 + [0.036])]; K = [CR, CR, CR, CO, CO, CR, CR, CO, CO, CR, CR, CR]; sheet(c, G_, np.array([np.tile(hexc(k), (14, 1)) for k in K]), "torso_noarm", closed=True, caps=(True, True), kind="knit", crease=60, wear=0)
    for s in (1, -1): pipe(c, [[s * 0.066, y + 0.170, -0.200], [s * 0.067, y + 0.170, -0.200], [s * 0.085, y + 0.170, -0.200], [s * 0.086, y + 0.170, -0.200]], [0.050, 0.0535, 0.0535, 0.050], "#6a4a32", "torso_noarm", seg=14, kind="leather", crease=50, caps=(False, False)); ribbon(c, [[s * 0.076, y + 0.105, -0.272], [s * 0.076, y + 0.02, -0.284], [s * 0.076, y - 0.03, -0.284]], 0.0095, 0.004, "#6a4a32", "torso_noarm", ref=[[0, 0.3, -1], [0, 0, -1], [0, 0, -1]]); button(c, [s * 0.076, y + 0.012, -0.289], (0, 0, -1), 0.010, "torso_noarm", seg=8)
    return lean(c)


@person
def survivor_b():
    """the retired tram inspector: close silver curls, thin gold glasses, a well cut teal wool coat with broad lapels and an enamel brooch, a plum silk scarf over an ivory roll neck, charcoal trousers, a flat document case"""
    J = skel(1.68, sh=0.172, hip=0.094, neck=0.084); c = Figure("survivor_b", J); c.slim = 0.9
    PL, IV, SC, S_, SK, CH, LE, GD, HB = "#2f7684", "#f3ead6", "#a34468", "#dedbd6", "#97664a", "#4d4650", "#8a4a2c", "#e0a850", "#4a2c22"; coat = cloth_tone(PL, low=0, var=0.05); ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]; sx, wy = J[5][0], hy + 0.095
    line = lambda a: 0.0700 - 0.0020 * np.exp(-(a / 0.16) ** 2) - 0.047 * ss(0.62, 1.24, np.abs(a)) - 0.010 * np.exp(-((np.abs(a) - 1.27) / 0.12) ** 2) - 0.062 * ss(1.55, 2.3, np.abs(a))
    F = looks.visage(c, SK, dens=DENS, s=1.15, iris="#5e3c22", lips="#a0504a", brows="#8f867e", w=0.97, cheekw=1.07, jaw=0.95, chin=0.98, long=0.004, puff=0.5, jowl=0.2, corner=0.25, nose=1.0, wing=1.10, bulb=0.6, proj=0.96, high=-0.2, nlen=0.98, smile=1.35, smirk=0.0, wave=0.5, mw=0.0238, age=0.42, fore=0.2, glab=0, full=1.05, ex=0.0342, ew=1.02, tilt=0.05, lids=(0.0092, 0.0054), hood=0.35, by=0.0026, bshape=(0.0024, 0.0024, -0.0014), bw=1.1, lashw=0.95, flick=0.3, cheek=1.5, blush=0.9, neck=0.90, roots=(line, "#b8aea4"))
    W = F.W; scalp(c, F, line, lambda a, u: 0.0030, sh_(S_, 0.72), n=44, m=8, skin=SK, fade=lambda a: 0.10 + 0.08 * ss(0.8, 1.2, np.abs(a)), dark=0.80)
    curls(c, F, line, S_, 0.0190, 0.0105, lo=0.62)
    for s in (1, -1): M = frame_to((s * 0.12, -0.05, 1)); looks.wire(c, F, [V([s * 0.0318, -0.0005, 0.0925]) + M @ V([math.sin(q) * 0.0208, math.cos(q) * 0.0180, 0]) for q in np.linspace(0, TAU_, 19)], 0.0012, GD, n=25, seg=5); looks.wire(c, F, [(s * 0.0525, 0.0050, 0.0890), (s * 0.0720, 0.0085, 0.0560), (s * 0.0790, 0.0060, 0.0060)], 0.0010, GD, n=7, seg=5)
    looks.wire(c, F, [(-0.0115, 0.0030, 0.0932), (0, 0.0062, 0.0955), (0.0115, 0.0030, 0.0932)], 0.0012, GD, n=6, seg=5)
    # small gold earrings
    for s in (1, -1): c.blob(ell(W(V([s * 0.0800, -0.0320, -0.004])), 0.0050), 40, "#e8b45c", "head", vox=0.0028, kind="metal", metal=0.8, rough=0.25, crease=120)
    # blouse and trousers under the coat
    T = ring_t(18); prof = trunk(ny, sy, sx * 0.95, 0.146, 0.110, neck=0.060) + [(cy, 0.148, 0.124, 0.012), (wy + 0.02, 0.132, 0.112, 0.008), (hy - 0.02, 0.142, 0.114, 0.004), (hy - 0.054, 0.142, 0.106, 0.002), *pelvis(c, 0.084, 0.100)[3:]]
    G = shell(None, prof, T, [ny + 0.012, sy + 0.04, sy - 0.02, cy, wy + 0.02, hy - 0.052, hy - 0.076, hy - 0.108]); C = gpaint(G, T, cloth_tone(IV, low=0, var=0.03)); C[4:] = hexc(CH); sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="cloth", crease=80, wear=0.2)
    # the coat: cut close at the waist and straight below it, crossed over in front
    hem = 0.500; n = 25; V_ = np.linspace(0, 1, n)
    rr = curve([(ny + 0.010, 0.084, 0.082, -0.006, 0.56), (sy + 0.050, sx * 0.72, 0.090, -0.010, 0.52), (sy + 0.028, sx * 0.91, 0.112, -0.008, 0.46), (sy - 0.014, sx * 1.0, 0.128, -0.003, 0.40), (sy - 0.09, 0.168, 0.140, 0.006, 0.30), (cy - 0.03, 0.163, 0.140, 0.010, 0.14), (wy, 0.154, 0.133, 0.006, -0.010), (hy - 0.05, 0.188, 0.167, -0.002, -0.030), (hy - 0.20, 0.208, 0.192, -0.006, -0.030), (hem, 0.220, 0.206, -0.008, -0.030)], 16); K = []
    for y, rx, rz, zo, g in rr: a = g + (TAU_ - 2 * g) * V_; u = float(ss(wy - 0.02, hem, y)); q = 1 + 0.028 * u * np.cos((a - math.pi) * 6) * ss(0.5, 1.1, a) * ss(0.5, 1.1, TAU_ - a); s_, c_ = np.sin(a), np.cos(a); pw = 2 / 2.2; K.append(np.stack([np.sign(s_) * np.abs(s_) ** pw * rx * q, np.full(n, y), np.sign(c_) * np.abs(c_) ** pw * rz * q + zo], 1))
    K = np.array(K); C = coat(K.reshape(-1, 3)).reshape(K.shape); C[:, 0] *= 1.10; C[:, -1] *= 1.10; C[-1] *= 0.80; sheet(c, K, C, "skirt0.75", thick=0.010, inner="#1c444e", back=(0, 5, 10, -1), kind="cloth", crease=78, rough=0.92, wear=0.35); DK = sh_(PL, 0.80)
    for s in (1, -1): revers(c, K, s, (0.6, 7.6), [(0, 0.040, 0.0), (0.26, 0.070, 0.004), (0.33, 0.054, 0.0), (0.42, 0.086, 0.014), (0.78, 0.050, 0.0), (1, 0.008, 0.0)], DK, m=11)
    def on(y, x, lift):
        i_ = int(np.clip(np.searchsorted(-K[:, 0, 1], -y) - 1, 0, len(K) - 2)); f_ = (K[i_, 0, 1] - y) / (K[i_, 0, 1] - K[i_ + 1, 0, 1]); R_ = K[i_] * (1 - f_) + K[i_ + 1] * f_; fr = R_[R_[:, 2] > 0.0]; fr = fr[np.argsort(fr[:, 0])]; z = np.interp(x, fr[:, 0], fr[:, 2]); dz = (np.interp(x + 0.02, fr[:, 0], fr[:, 2]) - np.interp(x - 0.02, fr[:, 0], fr[:, 2])) / 0.04; N = V([-dz, 0, 1.0]); N /= np.linalg.norm(N); return V([x, y, z]) + N * lift, N
    # the overlap: one panel laid over the closing, with a clean edge on her left
    ys = [cy - 0.050, wy + 0.03, wy - 0.02, hy - 0.05, hy - 0.16, hy - 0.27, hem + 0.004]; X = np.linspace(-0.030, 0.066, 4); sheet(c, [[on(y, 0.006 + x * (0.55 if q == 0 else 1.0), 0.009)[0] for x in X] for q, y in enumerate(ys)], sh_(PL, 1.06), "skirt0.75", thick=0.006, back=(0, 2, -1), ref=V([0, wy, 0]), kind="cloth", rough=0.92, crease=75, wear=0)
    for y in (wy + 0.022, wy - 0.060, wy - 0.142): p, N = on(y, 0.050, 0.0165); button(c, p, N, 0.0145, "skirt0.75", HB, 10)
    for s in (1, -1):        # slant pockets, and a half belt at the back with two buttons
        F_ = [[on(y + (0.012 if x_ > 0.5 else 0.0), s * (0.088 + 0.066 * x_), l)[0] for x_ in (0, 0.5, 1)] for y, l in ((hy - 0.004, 0.001), (hy - 0.007, 0.0065), (hy - 0.036, 0.0075), (hy - 0.038, 0.002))]; sheet(c, F_, np.array([np.tile(hexc(sh_(PL, k)), (3, 1)) for k in (0.5, 0.86, 0.80, 0.5)]), "torso", ref=V([0, hy, 0]), wear=0, kind="cloth", crease=50)
    m_ = n // 2; R = []; iw = int(np.argmin(np.abs(K[:, m_, 1] - (wy + 0.004))))
    for d, l in ((0.022, -0.001), (0.018, 0.0065), (-0.018, 0.0065), (-0.022, -0.001)): R.append([K[iw, j] * V([1, 0, 1]) + V([0, wy + 0.004 + d, 0]) + V([K[iw, j][0], 0, K[iw, j][2] - 0.02]) / np.linalg.norm(V([K[iw, j][0], 0, K[iw, j][2] - 0.02])) * l for j in range(m_ - 5, m_ + 6)])
    sheet(c, R, np.array([np.tile(hexc(sh_(PL, k)), (11, 1)) for k in (0.55, 0.90, 0.84, 0.5)]), "torso", ref=V([0, wy, 0]), wear=0, kind="cloth", crease=50)
    for j in (m_ - 3, m_ + 3): N = V([K[iw, j][0], 0, K[iw, j][2]]); N /= np.linalg.norm(N); button(c, K[iw, j] * V([1, 0, 1]) + V([0, wy + 0.004, 0]) + N * 0.0080, N, 0.0125, "torso", HB, 9)
    # a fine silk scarf, once round the collar of the coat and down inside the lapels, one end longer than the other
    nk = J[3]; A = np.linspace(0, TAU_, 22, endpoint=False); f = np.exp(-(np.minimum(A, TAU_ - A) / 0.9) ** 2)
    G_ = np.array([np.stack([np.sin(A) * r, nk[1] + y - 0.004 * l * f, np.cos(A) * r * 0.97 + 0.004], 1) for y, r, l in ((-0.010, 0.058, 1), (0.040, 0.0585, 0), (0.046, 0.0635, 0), (0.040, 0.0680, 0), (0.016, 0.0690, 0), (-0.012, 0.0700, 1))]); sheet(c, G_, np.array([np.tile(hexc(sh_(IV, k)), (22, 1)) for k in (0.8, 0.85, 1.0, 1.02, 0.98, 0.9)]), (2, 3), closed=True, wear=0, kind="knit", rough=0.95, crease=90, ref=nk + V([0, 0.02, 0]))
    G_ = np.array([np.stack([np.sin(A) * r, nk[1] + y - 0.034 * l * f, np.cos(A) * r * 0.97 + 0.002 + 0.016 * l * f], 1) for y, r, l in ((0.004, 0.0700, 0.7), (0.022, 0.0780, 0.7), (0.026, 0.0860, 0.8), (0.014, 0.0930, 0.9), (0.006, 0.0890, 1.0), (0.000, 0.0960, 1.05), (-0.014, 0.0975, 1.15), (-0.026, 0.0880, 1.2))]); sheet(c, G_, np.array([np.tile(hexc(sh_(SC, k)), (22, 1)) for k in (0.7, 0.95, 1.10, 1.06, 0.80, 1.05, 1.0, 0.7)]), (2, 3), closed=True, wear=0, kind="cloth", rough=0.42, crease=85, ref=nk + V([0, 0.0, 0]))
    for s, L_, x0 in ((-1, 0.262, -0.021), (1, 0.262, 0.020)):
        ys = np.linspace(nk[1] - 0.022, nk[1] - L_, 7); w = np.interp(np.linspace(0, 1, 7), [0, 0.3, 1], [0.017, 0.024, 0.026]); R = []
        for y, w_ in zip(ys, w): fr = on_grid(G, T, None, 0.0, min(y, sy + 0.03))[0][2]; R.append([V([x0 + 0.006 * s * (ys[0] - y) / L_ + q * w_, y, max(fr, 0.092 if y > sy else 0) + 0.020 + 0.004 * (s > 0) + 0.0045 * math.cos(q * 6.3)]) for q in (-1, -0.5, 0, 0.5, 1)])
        C = np.tile(hexc(SC), (7, 5, 1)) * np.array([0.86, 1.10, 0.90, 1.12, 0.92])[None, :, None]; sheet(c, np.array(R), np.clip(C, 0, 1), (1, 2), thick=0.004, back=(0, -1), kind="cloth", rough=0.42, crease=80, wear=0, ref=nk + V([0, -0.1, 0]))
    # the brooch on her left lapel: enamel in a gold ring
    q, N = on(sy - 0.060, 0.086, 0.026); ry = math.degrees(math.atan2(N[0], N[2])); c.lathe([(0.001, 0.010), (0.012, 0.009), (0.0165, 0.006), (0.0215, 0.0)], "#e0a850", "torso_noarm", q, (86, ry, 0), 14, rough=0.28, metal=0.8, kind="metal", crease=45); c.lathe([(0.001, 0.0155), (0.007, 0.0140), (0.0125, 0.0085)], "#d8506e", "torso_noarm", q, (86, ry, 0), 12, kind="glass", rough=0.1, crease=120)
    for s in (1, -1):
        arms(c, s, (0.071, 0.060, 0.050), coat, seg=10, to=0.84, rough=0.92); cuffs(c, s, 0.051, DK, l=0.056, to=0.94, flare=1.12, seg=12); hands(c, s, "#8c5f45", 1.04, glove=False, nails="#c9957e")
        legs_(c, s, (0.082, 0.066, 0.058), cloth_tone(CH, low=0), seg=9, to=0.88); boots(c, s, "#6e3226", 1.02, top=0.165, laces="#4a221a", sole="#2a1c18", welt="#c89a62", seg=12)
    # a flat document case, brass at the lock, the handle under her hand
    p = V([-0.246, hy - 0.135, 0.040]); nn = (-1, 0, 0.26); M = frame_to(nn); satchel(c, p, nn, 0.250, 0.170, 0.050, LE, sh_(LE, 0.62), (0, 14))
    h0, h1 = p + M @ V([-0.042, 0.090, 0]), p + M @ V([0.042, 0.090, 0]); pipe(c, [h0, h0 + V([0, 0.036, 0]), (h0 + h1) / 2 + V([0, 0.050, 0]), h1 + V([0, 0.036, 0]), h1], [0.0060] * 2, sh_(LE, 0.62), (0, 14), n=9, seg=6, kind="leather", rough=0.5)
    return lean(c, 11000)


@person
def survivor_c():
    """the grocer: broad and ruddy, a ginger mustache going gray, a tweed cap, sleeves rolled, a long cream apron with a brick band"""
    J = skel(1.76, sh=0.205, hip=0.112, neck=0.082); c = Figure("survivor_c", J); c.slim = 0.95
    SH, CR, BL, SK, H, TW = "#a8ad6c", "#efe2c4", "#a5502f", "#dba583", "#a06a42", "#8f6c48"; ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]; sx, wy = J[5][0], hy + 0.085
    line = lambda a: 0.050 - 0.0330 * ss(0.80, 1.16, np.abs(a)) - 0.028 * np.exp(-((np.abs(a) - 1.31) / 0.13) ** 2) - 0.070 * ss(1.65, 2.4, np.abs(a)); HG = "#a08470"
    F = looks.visage(c, SK, dens=DENS, s=1.20, iris="#6b7f86", lips="#b8695c", brows="#9a5a34", w=1.05, cheekw=1.08, jaw=1.10, chin=1.06, corner=0.3, jowl=0.8, puff=1.0, square=0.4, nose=1.24, wing=1.16, bulb=1.4, proj=1.04, nlen=0.98, smile=1.25, wave=0.4, mw=0.0262, full=0.92, age=0.35, glab=0, bag=0.2, ex=0.0345, lids=(0.0086, 0.0050), hood=0.4, by=0.0018, bshape=(0.0022, 0.0034, -0.0016), bw=1.7, lashw=0.45, cheek=1.6, blush=1.7, neck=1.10, adam=0.2, earsize=1.10, roots=(line, HG))
    W = F.W; o = W(V([0, 0.0, -0.012])); scalp(c, F, line, lambda a, u: 0.0018 + 0.0045 * ss(0.70, 0.92, u), HG, n=48, m=9, skin=SK, fade=lambda a: 0.12 + 0.06 * ss(0.8, 1.2, np.abs(a)), dark=0.85)
    tash(c, F, H, w=0.036, h=0.0108, curl=0.0085, droop=0.011, th=0.0092, k=1.0, y=-0.0026)
    at, tl = (0, 0.050, -0.010), (-10, 0, 0); n = 32; gt = lambda i: float(ss(2.5, 6.5, i)); rb = lambda T, i, y: np.stack([np.sin(T) * 0.0022 * np.cos(T * 8) * (3 < i < 7), - 0.0060 * np.cos(T) * gt(i), 0.010 * gt(i) + np.cos(T) * 0.0022 * np.cos(T * 8) * (3 < i < 7)], 1)
    looks.turned(c, F, [(0.000, 0.0840, 0.1005, 0, sh_(TW, 0.5)), (0.0010, 0.0925, 0.1095, 0, sh_(TW, 1.15)), (0.0160, 0.0928, 0.1100, 0, sh_(TW, 1.2)), (0.0175, 0.0910, 0.1080, 0, sh_(TW, 0.62)), (0.0270, 0.1030, 0.1200, 0, sh_(TW, 0.95)), (0.0440, 0.1130, 0.1310, 0, TW), (0.0620, 0.1100, 0.1270, 0, sh_(TW, 1.05)), (0.0780, 0.0890, 0.1030, 0, sh_(TW, 1.08)), (0.0870, 0.0480, 0.0560, 0, sh_(TW, 1.10)), (0.0885, 0.0140, 0.0160, 0, TW)], tilt=tl, at=at, n=n, wob=rb, kind="cloth", rough=0.95, crease=80)
    peak(c, F, at, tl, TW, rx=0.0908, rz=0.1075, L=0.042, drop=0.016); c.blob(ell(W(V([0, 0.1405, -0.020])), (0.012, 0.007, 0.012)), 40, sh_(TW, 0.9), "head", vox=0.005, kind="cloth", crease=110)
    # shirt, braces and trousers
    T = ring_t(22); prof = trunk(ny, sy, sx, 0.202, 0.150, neck=0.076) + [(cy - 0.03, 0.206, 0.170, 0.016), (my, 0.208, 0.184, 0.022), (wy, 0.204, 0.176, 0.016), *pelvis(c, 0.106, 0.116)]
    G = shell(None, prof, T, [ny + 0.012, sy + 0.05, sy + 0.028, sy - 0.012, sy - 0.07, cy, my, wy + 0.006, wy + 0.002, hy - 0.02, hy - 0.058, hy - 0.108], disp_=lambda t, y, u: 0.003 * np.sin(t * 9) * gauss(y, wy + 0.03, 0.03)); C = gpaint(G, T, cloth_tone(SH, low=0, var=0.04)); C[8:] = cloth_tone(sh_("#7d6a56", 1.12), low=0)(G[8:].reshape(-1, 3)).reshape(G[8:].shape); C[(np.abs(T)[None] < 0.24) & (G[..., 1] > sy + 0.01)] = hexc("#d39c7a"); sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="cloth", crease=80, wear=0.4); G, T = shut(G, T)
    fold_collar(c, ((0.080, 0.0, 0), (0.083, 0.036, 0), (0.091, 0.040, 0.1), (0.110, 0.008, 0.8), (0.115, -0.006, 1)), sh_(SH, 1.04), gap=0.30, drop=0.046, n=15, edge=1.08)
    # the apron: a bib and a long skirt in one, a brick band at the top and at the hem, strings tied behind
    hem = 0.520; ap = [(cy + 0.075, 0.206, 0.158, 0.012), (cy - 0.02, 0.212, 0.180, 0.017), (my, 0.214, 0.194, 0.023), (wy, 0.212, 0.190, 0.018), (hy - 0.02, 0.222, 0.192, 0.012), (hy - 0.20, 0.240, 0.206, 0.008), (hem, 0.256, 0.222, 0.008)]
    ys = [cy + 0.075, cy + 0.071, cy + 0.045, cy + 0.041, cy - 0.02, my, wy, hy - 0.06, hy - 0.20, hem + 0.056, hem + 0.052, hem + 0.022, hem + 0.018, hem]; hw = lambda y: np.interp(y, [hem, hy - 0.1, wy, my + 0.02, cy + 0.08], [1.30, 1.42, 1.50, 0.70, 0.56]); X = np.linspace(-1, 1, 17); half = lambda U_: np.array([hw(y) for y in ys])[:, None] * X[None]
    A = shell(None, ap, half, ys, power=2.15, disp_=lambda t, y, u: 0.007 * np.cos(t * 6) * ss(hy, hem, y)); C = np.tile(hexc(CR), (*A.shape[:2], 1)); C[1:3] = hexc(BL); C[10:12] = hexc(BL); C[:, 0] *= 0.86; C[:, -1] *= 0.86
    sheet(c, A, C, "skirt0.75", thick=0.007, inner="#d8c8a0", back=(0, 5, 8, -1), kind="cloth", crease=75, wear=0.3, ref=V([0, hy, 0]))
    P_ = np.array([[A[7, i] * (1 - v) + A[8, i] * v + V([0, 0, 0.010]) for i in range(6, 11)] for v in (0.10, 0.16, 0.95)]); sheet(c, P_, np.array([np.tile(hexc(BL), (5, 1)), np.tile(hexc(sh_(CR, 0.96)), (5, 1)), np.tile(hexc(sh_(CR, 0.90)), (5, 1))]), "skirt0.75", thick=0.005, back=(-1,), kind="cloth", crease=60, wear=0, ref=V([0, hy, 0]))
    girdle(c, G, T, wy + 0.004, 0.012, CR, lift=0.008); b_ = on_grid(G, T, None, 3.12, wy, 0.012)[0]
    for s in (1, -1):
        pipe(c, [b_, b_ + V([s * 0.044, 0.030, -0.012]), b_ + V([s * 0.074, 0.006, -0.008]), b_ + V([s * 0.040, -0.014, -0.006]), b_], [(0.007, 0.012)] * 2, CR, "torso_noarm", seg=5, n=9, kind="cloth", crease=80); ribbon(c, [b_, b_ + V([s * 0.022, -0.055, -0.016]), b_ + V([s * 0.034, -0.125, -0.014])], 0.012, 0.003, CR, "torso_noarm", n=4, ref=[[0, 0, -1]] * 3, kind="cloth")
        q = [on_grid(G, T, None, s * t, y, 0.007) for t, y in ((0.52, cy + 0.070), (0.56, sy + 0.012))]; r = [on_grid(G, T, None, s * t, y, 0.007) for t, y in ((2.55, sy - 0.02), (2.80, cy), (3.02, wy))]; ribbon(c, [a for a, _ in q] + [V([s * 0.112, sy + 0.064, 0.008]), V([s * 0.110, sy + 0.050, -0.070])] + [a for a, _ in r], 0.014, 0.005, CR, "torso_noarm", n=13, ref=[b for _, b in q] + [V([0, 1, 0.2]), V([0, 0.8, -0.6])] + [b for _, b in r], kind="cloth"); button(c, q[0][0] + V([0, -0.012, 0.010]), q[0][1], 0.011, "torso_noarm", "#dca24a", 8)
        arms(c, s, (0.084, 0.074, 0.060), cloth_tone(SH, low=0, var=0.04), seg=10, to=0.14); rolled(c, s, sh_(SH, 1.10), t=0.13, r=0.066, l=0.050); bare(c, s, "#d39c7a", (0.052, 0.050, 0.036)); hands(c, s, "#d39c7a", 1.24, glove=False, nails="#eab8a4")
        legs_(c, s, (0.112, 0.082, 0.066), cloth_tone("#7d6a56", low=0), seg=9, to=0.86); boots(c, s, "#5a4030", 1.14, top=0.18, laces="#d8c49a", seg=12)
    return lean(c)


@person
def survivor_d():
    """the student: tall and thin, black hair that falls over the brow, an oatmeal sweater too big for them, a long mustard scarf, books in a satchel"""
    J = skel(1.80, sh=0.176, hip=0.092, neck=0.084); c = Figure("survivor_d", J); c.slim = 0.9
    OA, RU, CR, H, SK, LE = "#e2d0a8", "#b8542e", "#f3e6c8", "#231a1c", "#d09a72", "#a2683a"; ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]; sx, wy = J[5][0], hy + 0.085
    line = lambda a: 0.0730 - 0.051 * ss(0.78, 1.14, np.abs(a)) - 0.024 * np.exp(-((np.abs(a) - 1.27) / 0.12) ** 2) - 0.056 * ss(1.65, 2.4, np.abs(a))
    F = looks.visage(c, SK, dens=DENS, s=1.15, iris="#4a2f1e", lips="#b06a5a", brows="#1e1614", w=0.95, cheekw=1.03, jaw=0.95, chin=0.94, long=0.004, corner=0.4, puff=0.2, nose=0.94, wing=1.06, bulb=0.4, proj=0.96, nlen=1.0, smile=0.9, smirk=0.35, wave=0.5, mw=0.0236, full=0.96, ex=0.0338, ew=1.02, lids=(0.0092, 0.0056), tilt=0.06, by=0.0024, bshape=(0.0026, 0.0022, -0.0016), bw=1.25, lashw=0.6, cheek=1.15, blush=1.1, neck=0.92, adam=0.8, roots=(line, H), earsize=1.05)
    W = F.W; o = W(V([0, 0.0, -0.02])); scalp(c, F, line, lambda a, u: 0.0060 + 0.0130 * ss(0.95, 0.35, u) * (0.6 + 0.4 * np.cos(a * 0.5) ** 2), H, n=60, m=12, part=(-0.45, 0.5), skin=SK, fade=lambda a: 0.06 + 0.12 * ss(0.7, 1.2, np.abs(a)), dark=0.95, light=1.3, comb=0.0026)
    for j in range(7):      # one long sweep from the parting across the brow, and three short locks the other way
        q = j / 6; strand(c, [W(V(p) + V([0.004 * math.sin(j * 2.3), 0.0, 0.0])) for p in ((-0.034, 0.112 - 0.010 * q, 0.036 + 0.030 * q), (-0.008 + 0.006 * q, 0.122 - 0.026 * q, 0.056 + 0.034 * q), (0.028 + 0.004 * q, 0.106 - 0.032 * q, 0.072 + 0.024 * q), (0.056, 0.074 - 0.020 * q, 0.070 + 0.014 * q), (0.074 - 0.012 * q, 0.042 - 0.006 * q, 0.050 + 0.026 * q))], (0.0165 - 0.003 * q) * F.s, 0.0075 * F.s, H, "head", out=o, k=0.95 + 0.22 * (j % 3), tip=0.12, root_=0.45, n=12, seg=7, light=1.4, dark=0.85)
    for j in range(3): strand(c, [W(V(p) + V([0, -0.006 * j, 0.002 * j])) for p in ((-0.032, 0.108, 0.050 + 0.008 * j), (-0.054, 0.096, 0.060 + 0.006 * j), (-0.074, 0.062, 0.050 + 0.004 * j), (-0.0790, 0.030, 0.034 + 0.006 * j))], 0.0135 * F.s, 0.0070 * F.s, H, "head", out=o, k=1.0 + 0.2 * j, tip=0.12, root_=0.5, n=10, seg=7, light=1.4, dark=0.85)
    # the sweater: roomy, a ribbed hem and neck, two rust stripes across the chest
    T = ring_t(24); prof = trunk(ny, sy, sx, 0.176, 0.126, neck=0.070) + [(cy - 0.02, 0.178, 0.138, 0.008), (my, 0.176, 0.140, 0.008), (hy - 0.035, 0.174, 0.142, 0.004), (hy - 0.060, 0.160, 0.130, 0.002), (hy - 0.105, 0.157, 0.128, 0.0)]
    G = shell(None, prof, T, [ny + 0.012, sy + 0.05, sy + 0.028, sy - 0.012, cy + 0.052, cy + 0.048, cy + 0.024, cy + 0.020, cy + 0.006, cy + 0.002, cy - 0.022, cy - 0.026, my, hy - 0.035, hy - 0.056, hy - 0.060, hy - 0.105], disp_=lambda t, y, u: 0.0045 * np.sin(t * 5 + 1) * gauss(y, hy - 0.01, 0.05) + 0.0018 * np.cos(t * 24) * ss(hy - 0.05, hy - 0.062, y))
    C = gpaint(G, T, cloth_tone(OA, low=0, var=0.04)); C[5:7] = hexc(RU); C[9:11] = hexc(RU); C[14:] *= 0.88; sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="knit", rough=0.95, crease=80, wear=0.5); G, T = shut(G, T)
    fold_collar(c, ((0.074, 0.006, 0), (0.077, 0.036, 0), (0.084, 0.040, 0.1), (0.102, 0.012, 0.8), (0.106, 0.000, 1)), "#f4ece0", gap=0.34, drop=0.040, n=13); nk = J[3]
    scarf_(c, 0.090, 0.012, 0.030, "#d9a13c", CR, ring=False, tails= [([nk + V([0.036, -0.004, 0.108]), nk + V([0.052, -0.080, 0.146]), nk + V([0.062, -0.200, 0.166]), nk + V([0.066, -0.340, 0.170])], 0.036, (1, 2)), ([nk + V([-0.020, -0.004, 0.110]), nk + V([-0.034, -0.070, 0.140]), nk + V([-0.040, -0.180, 0.154])], 0.034, (1, 2))], n=22)
    sling_(c, G, T, 1, hy + 0.030, 0.0165, "#7a4a2a"); satchel(c, [-0.228, hy - 0.120, 0.030], (-1, 0, 0.30), 0.225, 0.170, 0.072, LE, "#7a4a2a", (0, 14))
    for i, (k, h_) in enumerate((("#4f7f94", 0.055), ("#b8542e", 0.040))): M = frame_to((-1, 0, 0.30)); c.box(V([-0.228, hy - 0.030, 0.030]) + M @ V([0.030 - 0.075 * i, h_ * 0.5 - 0.015, -0.006]), [0.062, h_ + 0.03, 0.036], k, (0, 14), (0, math.degrees(math.atan2(-1, 0.30)), 0), 0.004, kind="plain", rough=0.7, crease=30)
    for s in (1, -1):
        arms(c, s, (0.076, 0.068, 0.057), cloth_tone(OA, low=0, var=0.04), seg=10, to=0.84, kind="knit", rough=0.95); cuffs(c, s, 0.052, sh_(OA, 0.88), l=0.046, to=0.95, flare=1.06, seg=11, kind="knit"); hands(c, s, "#c48e67", 1.12, glove=False, nails="#e6b8a0")
        legs_(c, s, (0.090, 0.068, 0.058), cloth_tone("#8f6040", low=0), seg=9, to=0.80); boots(c, s, "#6a4028", 1.12, top=0.185, laces="#f3e6c8", sole="#3a2a20", welt="#c8a878", seg=12)
        lg = 11 if s > 0 else 14; k_, f_ = J[lg + 1], J[lg + 2]; d = f_ - k_; pipe(c, [k_ + d * t for t in (0.70, 0.705, 0.79, 0.795, 0.785)], [0.050, 0.0575, 0.0575, 0.053, 0.044], sh_("#8f6040", 1.18), lg + 1, seg=12, caps=(False, False), kind="cloth", crease=50)
    return lean(c)


@person
def survivor_e():
    """a fitter from the tram sheds: deep brown skin, a round of soft curls with a pencil behind the ear, an apricot shirt with rolled sleeves, faded blue dungarees, a red lunch pail"""
    J = skel(1.67, sh=0.178, hip=0.104, neck=0.082); c = Figure("survivor_e", J); c.slim = 0.92
    AP, DN, MU, H, SK, RD = "#eba878", "#6f93ac", "#e0a83a", "#33221c", "#8f5e44", "#c8452f"; ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]; sx, wy = J[5][0], hy + 0.090
    line = lambda a: 0.0700 - 0.0050 * np.exp(-(a / 0.14) ** 2) - 0.0440 * ss(0.62, 1.22, np.abs(a)) - 0.010 * np.exp(-((np.abs(a) - 1.24) / 0.10) ** 2) - 0.050 * ss(1.6, 2.4, np.abs(a))
    F = looks.visage(c, SK, dens=DENS, s=1.16, iris="#5a3820", lips="#a0524c", brows="#1a100c", w=0.99, cheekw=1.05, jaw=0.98, chin=0.98, corner=0.3, puff=0.4, nose=1.06, wing=1.20, bulb=0.5, proj=0.90, high=-0.5, nlen=0.92, mw=0.0248, full=1.22, smile=1.0, smirk=0.25, wave=0.6, ex=0.0342, ew=1.03, tilt=0.08, lids=(0.0098, 0.0058), by=0.0020, bshape=(0.0016, 0.0030, 0.0004), bw=1.1, lashw=1.1, flick=0.5, cheek=1.45, blush=1.1, neck=0.94, age=0.18, glab=0, roots=(line, H))
    looks.grin(c, F, w=0.66, drop=0.0046); W = F.W; o = V([0, 0.052, -0.020]); scalp(c, F, line, lambda a, u: 0.0040, H, n=44, m=8, skin=SK, fade=0.08, dark=0.9)
    curls(c, F, line, H, 0.0390, 0.0250, lo=0.42, N=120, n=52, m=19, size=0.0085, k=1.15)
    a_, b_ = W(V([0.0770, 0.0270, 0.060])), W(V([0.0900, 0.0130, -0.040])); d = (b_ - a_) / np.linalg.norm(b_ - a_); pipe(c, [a_ - d * 0.016, a_ - d * 0.010], [0.0008, 0.0028], "#3a2c28", "head", seg=6, kind="plain", crease=50); pipe(c, [a_ - d * 0.010, a_], [0.0030, 0.0062], "#ecd0a0", "head", seg=6, kind="plain", crease=50); pipe(c, [a_, b_], [0.0062] * 2, "#e8b02c", "head", seg=6, kind="plain", rough=0.4, crease=50); pipe(c, [b_, b_ + d * 0.008], [0.0066] * 2, "#d8604a", "head", seg=6, kind="plain", crease=50)
    # the shirt, with the seat of the dungarees below it
    T = ring_t(22); prof = trunk(ny, sy, sx, 0.166, 0.122, neck=0.066) + [(cy - 0.02, 0.166, 0.136, 0.012), (wy + 0.03, 0.144, 0.122, 0.006), (wy - 0.01, 0.148, 0.126, 0.002), *pelvis(c, 0.100, 0.106)]
    G = shell(None, prof, T, [ny + 0.012, sy + 0.05, sy + 0.028, sy - 0.012, sy - 0.07, cy, wy + 0.05, wy + 0.022, wy + 0.018, wy - 0.010, hy - 0.03, hy - 0.060, hy - 0.108], disp_=lambda t, y, u: 0.003 * np.sin(t * 9) * gauss(y, wy + 0.05, 0.03)); C = gpaint(G, T, cloth_tone(AP, low=0, var=0.04)); C[8:] = cloth_tone(sh_(DN, 1.16), low=0, var=0.06)(G[8:].reshape(-1, 3)).reshape(G[8:].shape); C[(np.abs(T)[None] < 0.34) & (G[..., 1] > sy - 0.02)] = hexc("#87583f"); sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="cloth", crease=80, wear=0.4); G, T = shut(G, T)
    fold_collar(c, ((0.070, 0.0, 0), (0.074, 0.034, 0), (0.082, 0.038, 0.1), (0.106, 0.006, 0.8), (0.112, -0.008, 1)), sh_(AP, 1.02), gap=0.46, drop=0.050, n=15, edge=1.06)
    girdle(c, G, T, wy + 0.006, 0.020, sh_(DN, 0.86), lift=0.008)
    laid(c, G, T, [(cy + 0.058, -0.56, 0.56), (cy + 0.040, -0.57, 0.57), (cy - 0.03, -0.62, 0.62), (wy + 0.02, -0.80, 0.80)], cloth_tone(DN, low=0, var=0.05), "torso_noarm", lift=0.010, thick=0.007, n=9, crease=75); laid(c, G, T, [(cy + 0.060, -0.565, 0.565), (cy + 0.042, -0.572, 0.572)], sh_(DN, 0.80), "torso_noarm", lift=0.0135, thick=0.004, n=9)
    patch(c, G, T, -0.30, 0.30, cy - 0.055, cy + 0.020, sh_(DN, 1.08), "torso_noarm", n=(3, 5), round_=-0.012, lift=0.018, line=0.78); pipe(c, [on_grid(G, T, None, 0.12, y, 0.026)[0] for y in (cy - 0.010, cy + 0.048)], [0.0042] * 2, RD, "torso_noarm", seg=6, kind="plain", rough=0.4)
    for s in (1, -1):
        q = [on_grid(G, T, None, s * t, y, 0.010) for t, y in ((0.50, cy + 0.045), (0.60, sy + 0.010))]; r = [on_grid(G, T, None, s * t, y, 0.008) for t, y in ((2.55, sy - 0.02), (2.85, cy), (3.02, wy + 0.02))]; ribbon(c, [a for a, _ in q] + [V([s * 0.100, sy + 0.066, 0.006]), V([s * 0.098, sy + 0.050, -0.070])] + [a for a, _ in r], 0.0165, 0.006, sh_(DN, 0.92), "torso_noarm", n=13, ref=[b for _, b in q] + [V([0, 1, 0.2]), V([0, 0.8, -0.6])] + [b for _, b in r], kind="cloth"); button(c, on_grid(G, T, None, s * 0.50, cy + 0.045, 0.018)[0], q[0][1], 0.0125, "torso_noarm", "#dca24a", 10)
        patch(c, G, T, *sorted((s * 0.55, s * 1.20)), hy - 0.058, hy + 0.045, sh_(DN, 0.90), "torso", n=(3, 4), lift=0.006, line=0.85)
        arms(c, s, (0.076, 0.067, 0.056), cloth_tone(AP, low=0, var=0.04), seg=10, to=0.14); rolled(c, s, sh_(AP, 1.08), t=0.12, r=0.060, l=0.046); bare(c, s, "#87583f", (0.045, 0.043, 0.031)); hands(c, s, "#87583f", 1.08, glove=False, nails="#c08a76")
        legs_(c, s, (0.106, 0.080, 0.070), cloth_tone(DN, low=0, var=0.06), seg=10, to=0.80); boots(c, s, "#8a5030", 1.06, top=0.160, laces="#e0a83a", sole="#3a2a20", welt="#d8b888", seg=12)
        lg = 11 if s > 0 else 14; a_, k_, f_ = J[lg], J[lg + 1], J[lg + 2]; d = f_ - k_; pipe(c, [k_ + d * t for t in (0.66, 0.665, 0.79, 0.795, 0.785)], [0.060, 0.0725, 0.0725, 0.067, 0.054], sh_(DN, 1.28), lg + 1, seg=12, caps=(False, False), kind="cloth", crease=50)
    # the lunch pail
    o = V([-0.250, hy - 0.130, 0.045]); c.lathe([(0.001, -0.070), (0.056, -0.070), (0.059, -0.066), (0.059, 0.030), (0.063, 0.032), (0.063, 0.044), (0.059, 0.046), (0.050, 0.060), (0.020, 0.068), (0.001, 0.069)], RD, (0, 14), o, seg=16, kind="plain", rough=0.28, crease=40); c.lathe([(0.0595, -0.030), (0.0605, -0.029), (0.0605, -0.012), (0.0595, -0.011)], CREAM_, (0, 14), o, seg=16, kind="plain", rough=0.3, crease=40)
    pipe(c, [o + V([0, 0.036, 0.062]), o + V([0.004, 0.090, 0.050]), o + V([0.006, 0.108, 0]), o + V([0.004, 0.090, -0.050]), o + V([0, 0.036, -0.062])], [0.0040] * 2, "#b8b2a6", (0, 14), n=11, seg=5, kind="metal", metal=0.6, rough=0.3); pipe(c, [o + V([0.006, 0.107, 0.026]), o + V([0.006, 0.107, -0.026])], [0.0085] * 2, "#a2683a", (0, 14), seg=8, kind="plain", rough=0.6)
    return lean(c)


CREAM_ = "#f3e6c8"


@person
def survivor_f():
    """the old piano teacher: pink cheeks, a short white beard, a soft olive hat, a camel coat over a green cardigan, a checked scarf, a bag of sheet music"""
    J = skel(1.71, sh=0.176, hip=0.094, neck=0.080); c = Figure("survivor_f", J); c.slim = 0.92
    CA, OL, GR, SK, WH, RU, LE = "#c79a62", "#7d7a4a", "#5f7f5c", "#efc4a8", "#f1ece2", "#b8482e", "#7a4a30"; coat = cloth_tone(CA, low=0, var=0.05); ny, sy, hy, cy, my = J[3][1], J[5][1], J[0][1], J[2][1], J[1][1]; sx, wy = J[5][0], hy + 0.09
    line = lambda a: 0.050 - 0.0330 * ss(0.80, 1.16, np.abs(a)) - 0.026 * np.exp(-((np.abs(a) - 1.31) / 0.13) ** 2) - 0.072 * ss(1.65, 2.4, np.abs(a))
    F = looks.visage(c, SK, dens=DENS, s=1.17, iris="#6d8794", lips="#c07a6c", brows="#e6e0d6", w=0.98, cheekw=1.04, jaw=0.98, chin=1.0, corner=0.3, puff=0.6, nose=1.16, wing=1.10, bulb=1.1, proj=1.06, hump=0.4, nlen=1.06, smile=1.2, wave=0.4, mw=0.0240, full=0.84, age=0.75, fore=0.3, glab=0, bag=0.4, hood=0.8, ex=0.0338, tilt=-0.03, lids=(0.0084, 0.0050), by=0.0024, bshape=(0.0032, 0.0036, -0.0022), bw=1.75, lashw=0.4, cheek=1.5, blush=2.0, neck=0.96, loose=0.5, earsize=1.14, roots=(line, "#d8cfc4"))
    W = F.W; scalp(c, F, line, lambda a, u: 0.0020 + 0.0065 * ss(0.70, 0.90, u), WH, n=48, m=9, skin=SK, fade=0.10, dark=0.9); ch_ = lambda a: np.exp(-(a / 0.42) ** 2)
    beard(c, F, lambda a: -0.052 - 0.029 * np.exp(-(a / 0.30) ** 4) + 0.060 * ss(0.75, 1.42, np.abs(a)) + 0.013 * np.exp(-((np.abs(a) - 1.52) / 0.16) ** 2), lambda a: -0.120 + 0.054 * ss(0.6, 1.6, np.abs(a)) + 0.040 * ss(1.25, 1.72, np.abs(a)), lambda a, v: 0.0085 + 0.0100 * ch_(a) * v, WH, SK, drop=lambda a, v: 0.018 * ch_(a) * ss(0.45, 1.0, v), n=40, m=10, a1=1.72)
    tash(c, F, WH, w=0.032, h=0.0080, droop=0.013, th=0.0080, k=1.02)
    at, tl = (0, 0.049, -0.009), (-7, 0, 5); n = 28; br = lambda T, i, y: np.stack([0 * T, (0.014 * np.abs(np.sin(T)) ** 2 - 0.007 * np.cos(T) + 0.004 * np.cos(T) ** 2) * (i in (3, 4, 5)) + 0.45 * (0.014 * np.abs(np.sin(T)) ** 2 - 0.007 * np.cos(T)) * (i in (2, 6)) - (0.022 * np.exp(-(np.sin(T) / 0.42) ** 2) * (np.cos(T) > -0.2) if i >= 11 else 0 * T), 0 * T], 1)
    looks.turned(c, F, [(0.000, 0.0855, 0.1015, 0, sh_(OL, 0.5)), (0.0035, 0.0905, 0.1070, 0, sh_(OL, 0.6)), (0.0045, 0.1150, 0.1320, 0, sh_(OL, 0.85)), (0.0065, 0.1330, 0.1500, 0, sh_(OL, 0.95)), (0.0090, 0.1355, 0.1525, 0, sh_(OL, 1.25)), (0.0115, 0.1330, 0.1500, 0, sh_(OL, 1.12)), (0.0105, 0.1150, 0.1320, 0, OL), (0.0115, 0.0945, 0.1105, 0, sh_(OL, 0.8)), (0.0400, 0.0920, 0.1080, 0, OL), (0.0700, 0.0880, 0.1040, 0, sh_(OL, 1.04)), (0.0880, 0.0800, 0.0960, 0, sh_(OL, 1.10)), (0.0940, 0.0560, 0.0720, 0, sh_(OL, 1.05)), (0.0930, 0.0200, 0.0300, 0, OL)], tilt=tl, at=at, n=n, wob=br, kind="cloth", rough=0.9, crease=75)
    looks.turned(c, F, [(0.0115, 0.0940, 0.1100, 0, sh_(RU, 0.6)), (0.0130, 0.0968, 0.1128, 0, RU), (0.0330, 0.0955, 0.1115, 0, sh_(RU, 1.08)), (0.0345, 0.0918, 0.1078, 0, sh_(RU, 0.6))], tilt=tl, at=at, n=n, caps=(False, False), rough=0.6, crease=50)
    # cardigan and shirt, then the coat over them, open in front with broad lapels
    T = ring_t(20); prof = trunk(ny, sy, sx * 0.95, 0.150, 0.112, neck=0.064) + [(cy, 0.150, 0.126, 0.012), (wy + 0.02, 0.148, 0.128, 0.012), (hy - 0.02, 0.154, 0.128, 0.006), (hy - 0.054, 0.152, 0.116, 0.002), *pelvis(c, 0.090, 0.110)[3:]]
    G = shell(None, prof, T, [ny + 0.012, sy + 0.04, sy - 0.02, cy + 0.052, cy + 0.046, wy + 0.02, hy - 0.052, hy - 0.056, hy - 0.076, hy - 0.108]); C = gpaint(G, T, cloth_tone(GR, low=0, var=0.05)); C[7:] = hexc("#4c3e34"); C[(np.abs(T)[None] < 0.34) & (G[..., 1] > cy + 0.050)] = hexc("#f4ece0"); sheet(c, G, C, "torso", closed=True, caps=(True, True), kind="knit", rough=0.95, crease=80, wear=0.3)
    laid(c, G, T, [(cy + 0.03, -0.10, 0.10), (wy, -0.11, 0.11), (hy - 0.052, -0.11, 0.11)], sh_(GR, 0.82), "torso_noarm", lift=0.004, thick=0.004, n=3, m=4)
    for i in range(3): q, N = on_grid(G, T, None, 0.0, cy + 0.010 - i * 0.056, 0.0085); button(c, q, N, 0.0105, "torso_noarm", "#e8d2a0", 8)
    hem = 0.520; n = 23; V_ = np.linspace(0, 1, n)
    rr = curve([(ny + 0.010, 0.086, 0.084, -0.006, 0.60), (sy + 0.050, sx * 0.72, 0.090, -0.010, 0.56), (sy + 0.028, sx * 0.90, 0.112, -0.008, 0.52), (sy - 0.014, sx * 0.99, 0.130, -0.003, 0.50), (sy - 0.09, 0.178, 0.142, 0.004, 0.48), (cy - 0.04, 0.176, 0.150, 0.008, 0.46), (wy, 0.176, 0.152, 0.008, 0.45), (hy - 0.08, 0.196, 0.168, 0.002, 0.48), (hy - 0.24, 0.216, 0.186, -0.004, 0.54), (hem, 0.234, 0.202, -0.010, 0.60)], 14); K = []
    for y, rx, rz, zo, g in rr: a = g + (TAU_ - 2 * g) * V_; u = float(ss(hy + 0.02, hem, y)); q = 1 + 0.035 * u * np.cos((a - math.pi) * 5); s_, c_ = np.sin(a), np.cos(a); pw = 2 / 2.2; K.append(np.stack([np.sign(s_) * np.abs(s_) ** pw * rx * q, np.full(n, y), np.sign(c_) * np.abs(c_) ** pw * rz * q + zo], 1))
    K = np.array(K); C = coat(K.reshape(-1, 3)).reshape(K.shape); C[:, 0] *= 1.12; C[:, -1] *= 1.12; C[-1] *= 0.82; sheet(c, K, C, "skirt0.75", thick=0.010, inner="#8a5a3a", back=(0, 4, 8, -1), kind="cloth", crease=78, rough=0.92, wear=0.4)
    for s in (1, -1):
        revers(c, K, s, (0.8, 6.6), [(0, 0.044, 0.0), (0.22, 0.066, 0.004), (0.30, 0.056, 0.0), (0.42, 0.082, 0.012), (0.75, 0.044, 0.0), (1, 0.006, 0.0)], sh_(CA, 0.88), m=9)
        for i_ in (7, 9): j0 = 1 if s > 0 else n - 2; q = K[i_, j0]; N = V([q[0] * 0.6, 0, 0.16]); button(c, q + N / np.linalg.norm(N) * 0.002, N, 0.0140, "skirt0.75", "#7a4a30", 9)
        arms(c, s, (0.076, 0.066, 0.055), coat, seg=10, to=0.82, rough=0.92); cuffs(c, s, 0.055, sh_(CA, 0.86), l=0.060, to=0.93, flare=1.12, seg=12); hands(c, s, "#e6b89c", 1.06, glove=False, nails="#f2ccba")
        legs_(c, s, (0.092, 0.070, 0.060), cloth_tone("#6a5648", low=0), seg=9, to=0.88); boots(c, s, "#5a3626", 1.06, top=0.165, laces="#3a241a", sole="#2a1c16", welt="#a8804e", seg=12)
    nk = J[3]; scarf_(c, 0.084, 0.016, 0.030, RU, "#f0dcae", [([nk + V([0.030, -0.004, 0.102]), nk + V([0.040, -0.070, 0.136]), nk + V([0.046, -0.180, 0.154]), nk + V([0.048, -0.260, 0.158])], 0.034, (1, 2))], n=20)
    satchel(c, [-0.248, hy - 0.115, 0.040], (-1, 0, 0.30), 0.220, 0.155, 0.075, LE, "#5a3422", (0, 14)); M = frame_to((-1, 0, 0.30)); c.box(V([-0.248, hy - 0.030, 0.040]) + M @ V([0.0, 0.008, -0.010]), [0.170, 0.080, 0.012], "#f6efdc", (0, 14), (0, math.degrees(math.atan2(-1, 0.30)), 0), 0.002, kind="plain", rough=0.8, crease=30)
    h0, h1 = V([-0.248, hy - 0.045, 0.040]) + M @ V([-0.045, 0, 0]), V([-0.248, hy - 0.045, 0.040]) + M @ V([0.045, 0, 0]); pipe(c, [h0, h0 + V([0, 0.045, 0]), (h0 + h1) / 2 + V([0, 0.062, 0]), h1 + V([0, 0.045, 0]), h1], [0.0058] * 2, "#5a3422", (0, 14), n=9, seg=6, kind="leather", rough=0.5)
    return lean(c)


# ------------------------------------------------------------------ the dog
def soft(c, f, tris, col, bind, vox=0.010, kind="fur", rough=0.8, keep=None):
    """one smooth body from a distance field: thinned, set back on the field and lit by the field itself, so it is round at any distance. keep(v): 0 to 1, where to spend triangles"""
    v, q = nets(f, vox); q = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); me = bl_mesh(v, q); o = bpy.data.objects.new("o", me); bpy.context.scene.collection.objects.link(o)
    if len(q) > tris:
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / len(q); m.use_collapse_triangulate = True
        if keep is not None:
            g = o.vertex_groups.new(name="k"); [g.add([i], float(1 - 0.92 * k), "REPLACE") for i, k in enumerate(np.clip(keep(v), 0, 1))]; m.vertex_group = "k"; m.vertex_group_factor = 1.0
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); v = np.array([x.co[:] for x in e.vertices]); t = np.array([x.vertices[:] for x in e.loop_triangles]); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    gr = lambda p, h=0.0015: np.stack([f(p + d) - f(p - d) for d in np.eye(3) * h], 1) / (2 * h)
    for _ in range(3): g = gr(v); v = v - g * (f(v) / np.maximum((g ** 2).sum(1), 0.05))[:, None]
    n = gr(v); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); c.add(v, t, col, bind, rough=rough, crease=180, kind=kind); p = c.parts[-1]; p["n"] = n; p["fine"] = True; return p


@person
def dog():
    """the town's dog: tan with a dark saddle, white muzzle, chest and socks, one ear up and one folded, a red collar with a bell"""
    J = np.array([[0, .5, -.27], [0, .53, -.08], [0, .52, .16], [0, .58, .3], [0, .74, .4], [.09, .44, .2], [.09, .25, .16], [.09, .05, .2], [-.09, .44, .2], [-.09, .25, .16], [-.09, .05, .2], [.085, .46, -.28], [.09, .26, -.24], [.09, .06, -.32], [-.085, .46, -.28], [-.09, .26, -.24], [-.09, .06, -.32]], float)
    c = Town("dog", J); TAN, DK, CR = "#d8944e", "#553526", "#f6e8c8"; H = J[4]; mx = lambda a, k, t: a * (1 - t[:, None]) + np.array(hexc(k)) * t[:, None]
    fur = lambda v, s=1.0: np.array(hexc(TAN))[None] * (0.93 + 0.14 * vnoise(v * V([1.5, 1, 0.5]), 26, 2))[:, None] * s
    lk = lambda p, d, l, r: (lambda p, d: U(cone(p, p + d * l * 0.5, r, r * 0.80), cone(p + d * l * 0.5, p + d * l, r * 0.80, r * 0.42), k=0.012))(V(p), V(d) / np.linalg.norm(d))
    pair = lambda p, d, l, r: [lk([g * p[0], p[1], p[2]], [g * d[0], d[1], d[2]], l, r) for g in (1, -1)]

    # the body: a deep chest, a tucked belly, round haunches, and a ruff of a few full locks
    bd = U(ell([0, .515, .13], [.108, .138, .170]), ell([0, .530, -.08], [.088, .102, .190]), ell([0, .515, -.26], [.096, .112, .120]), cone([0, .56, .20], [0, .752, .385], .094, .064), *[ell(J[o] + V([g * .004, .015, 0]), [.046, .090, .068]) for o, g in ((5, 1), (8, -1))], *[ell(J[o] + V([g * .004, .0, .012]), [.052, .102, .090]) for o, g in ((11, 1), (14, -1))], k=.050)
    bd = U(bd, *pair((.030, .575, .285), (.10, -1, .16), .130, .036), *pair((.066, .560, .235), (.18, -1, .02), .140, .036), lk((0, .560, .300), (0, -1, .12), .140, .040), k=.026)

    def coat_(v):
        n = vnoise(v * V([1, 1, .6]), 22, 3) - 0.5; k = fur(v); k = mx(k, DK, .96 * ss(.545, .575, v[:, 1] + .030 * n) * ss(.265, .225, v[:, 2] + .03 * n) * ss(-.385, -.355, v[:, 2]))
        return mx(k, CR, np.maximum(ss(.430, .405, v[:, 1] + .02 * n) * ss(.090, .070, np.abs(v[:, 0])) * ss(-.24, -.18, v[:, 2]), ss(.262, .290, v[:, 2] + .02 * n) * ss(.640, .600, v[:, 1]) * ss(.105, .085, np.abs(v[:, 0]))))
    soft(c, bd, 1500, coat_, (0, 1, 2, 3), vox=.0115)

    # the head: a broad skull, a square muzzle, soft cheeks, an open smiling mouth
    S = 1.13; o = H + V([0, -.01, -.01]); hp = lambda x, y, z: V([x, y, z]); m2 = lambda x, y, z, r, rot=(0, 0, 0): [ell(hp(g * x, y, z), r, (rot[0], g * rot[1], g * rot[2])) for g in (1, -1)]
    f = U(ell(hp(0, .022, .022), [.072, .066, .078]), *m2(.036, -.012, .050, [.036, .038, .044]), k=.030); f = U(f, cone(hp(0, .000, .085), hp(0, -.006, .176), .037, .0290), *m2(.0150, -.016, .160, [.0215, .0215, .0340]), k=.020); f = U(f, *m2(.0330, .0480, .0800, [.0200, .0110, .0170], (0, 20, -14)), k=.016)
    f = sub(f, *m2(.0350, .0285, .1080, [.0145, .0125, .0150]), ell(hp(0, .034, .112), [.010, .020, .022]), k=.012); f = U(f, cone(hp(0, -.044, .050), hp(0, -.057, .146), .0250, .0165), k=.008); f = sub(f, ell(hp(0, -.0400, .160), [.050, .0065, .078], (10, 0, 0)), k=.003)
    lh = lambda p, d, l, r: [lk((g * p[0], p[1], p[2]), (g * d[0], d[1], d[2]), l, r) for g in (1, -1)]
    f = U(f, *lh((.052, -.006, .040), (.12, -.80, -.55), .036, .027), lk((0, -.058, .128), (0, -.95, .15), .034, .0165), k=.016)

    def face_(v):
        q = v; n = vnoise(v, 30, 1) - .5; x = np.abs(q[:, 0]); k = fur(v);
        k = mx(k, CR, np.maximum.reduce([ss(.098, .116, q[:, 2] + .010 * n), ss(-.012, -.032, q[:, 1] + .010 * n) * ss(-.02, .02, q[:, 2]), ss(.0130, .0070, x) * ss(.045, .075, q[:, 2])])); k = mx(k, "#6e3a2e", .55 * ss(.012, .0, np.abs(q[:, 1] + .034)) * ss(.150, .176, q[:, 2]))
        return mx(k, "#5a2528", ss(.0080, .0040, np.abs(q[:, 1] + .041 + (q[:, 2] - .16) * .17)) * ss(.085, .1, q[:, 2]))
    n0 = len(c.parts); at = lambda v: o + v * S; soft(c, f, 1900, face_, 4, vox=.0060, keep=lambda v: 0.55 * ss(.05, .09, v[:, 2]) + 0.45)
    soft(c, U(ell(hp(0, -.001, .2010), [.0195, .0150, .0145]), *m2(.0110, -.0055, .2005, [.0105, .0095, .0110]), k=.006), 120, "#1b1312", 4, vox=.0045, kind="glass", rough=.16)
    X = np.linspace(-1, 1, 5); G = [[hp(x * w, y - .0035 * (1 - x * x), z) for x in X] for w, y, z in ((.0130, -.0430, .115), (.0160, -.0470, .150), (.0175, -.0560, .1770), (.0175, -.0740, .1870), (.0140, -.0890, .1860), (.0060, -.0960, .1820))]; sheet(c, G, np.array([[hexc(sh_("#ec8a8c", k * (0.86 if abs(x) < 0.1 else 1.0))) for x in X] for k in (.7, .85, 1.0, 1.04, 1.04, 1.0)]), 4, thick=.0045, ref=hp(0, -.2, .05), kind="flesh", rough=.25, crease=100, wear=0)
    for g in (1, -1):
        e = hp(g * .0345, .0290, .0930); n, R = 14, np.linspace(0, 1.75, 8); A = np.linspace(0, TAU_, n, endpoint=False); M = frame_to((g * .30, .04, 1)); D = np.array([[M @ V([math.sin(r) * math.sin(a), math.sin(r) * math.cos(a), math.cos(r)]) for a in A] for r in np.maximum(R, .02)]); C = np.array([np.tile(hexc(k), (n, 1)) for k in ("#0c0706", "#0c0706", "#0f0806", "#7a4320", "#9a5a2a", "#4a2816", "#1a0e0a", "#1a0e0a")]); sheet(c, e + D * .0142, C, 4, closed=True, kind="glass", rough=.06, crease=180, wear=0, ref=e); c.parts[-1]["fine"] = True
        c.blob(ell(e + M @ V([-.0036, .0046, .0128]), (.0026, .0026, .0014), (0, g * 16, 0)), 24, "#ffffff", 4, vox=.0022, emis=1.0, crease=130)
        Q = np.linspace(-1.38, 1.38, 11)      # lids: a full one above that comes a third of the way down, a thin one below
        for th, w0, k0, k1, y1 in ((.0030, .0165, .95, TAN, .20), (.0022, .0158, -.80, "#8a5630", -.62)):
            R_ = []
            for v_ in (0.0, 0.34, 0.68, 1.0): lt = (1.45 if k0 > 0 else -1.45) * (1 - v_) + (k0 if k0 > 0 else k0) * v_; R_.append([e + M @ (V([math.sin(q) * math.cos(lt * math.cos(q) ** .5), math.sin(lt * math.cos(q) ** .5), math.cos(q) * math.cos(lt * math.cos(q) ** .5)]) * (w0 + (.0012 if v_ == 0 else 0))) for q in Q])
            sheet(c, R_, np.array([np.tile(hexc(k), (11, 1)) for k in (k1, k1, k1, "#2e1a12")]), 4, thick=th * .5, back=(0, -1), ref=e, kind="fur", rough=.7, crease=120, wear=0)
        # ears: the left stands up, the right folds over
        L = [(.046, .052, .000, .0360), (.055, .090, .000, .0370), (.063, .124, .002, .0290), (.0685, .150, .005, .0150), (.0700, .162, .007, .0050)] if g > 0 else [(.047, .052, .000, .0350), (.058, .088, .001, .0370), (.066, .101, .012, .0370), (.073, .090, .030, .0340), (.078, .066, .037, .0240), (.080, .044, .035, .0060)]
        P = curve(L, 9 if g > 0 else 12); U_ = np.linspace(-1, 1, 7); wd = V([g * .95, 0, -.31]) if g > 0 else V([g * .62, 0, -.78]); nr = V([g * .31, 0, .95]) if g > 0 else V([g * .78, 0, .62])
        G = [[hp(g * x, y, z) + wd * u * w * .64 - nr * .26 * w * (1 - u * u) * (1 if g > 0 or i < 4 else -.6) for u in U_] for i, (x, y, z, w) in enumerate(P)]
        C = np.array([[hexc(sh_(DK, 1.0 + .16 * (abs(u) > .9))) for u in U_] for _ in P])
        sheet(c, G, C, 4, thick=.0050, inner="#d99c84", ref=np.array(G)[1, 3] + nr * .1, kind="fur", rough=.85, crease=120, wear=.3)
    for p in c.parts[n0:]:
        p["v"] = at(p["v"]); p["W"] = c.weights(p["v"], 4)

    # legs: a full thigh, a clean shin, a round paw with toes
    for g in (1, -1):
        for o_, r in ((5 if g > 0 else 8, (.053, .0385, .0315, .0290)), (11 if g > 0 else 14, (.072, .0430, .0310, .0280))):
            a, k, ft = J[o_], J[o_ + 1], J[o_ + 2]; toe = [ell(ft + V([t * .0165, -.028, .042 - .004 * abs(t)]), [.0135, .0175, .0220]) for t in (-1, 0, 1)]; f = U(cone(a, k, r[0], r[1]), cone(k, ft + V([0, .015, 0]), r[2], r[3]), ell(ft + V([0, -.018, .012]), [.0330, .0290, .0400]), k=.022)
            f = U(f, *toe, k=.0035); soft(c, f, 330, lambda v: mx(fur(v), CR, ss(.195, .165, v[:, 1] + .02 * (vnoise(v, 30, 4) - .5))), (o_, o_ + 1, o_ + 2), vox=.0088, keep=lambda v: ss(.09, .05, v[:, 1]))
    # the tail: one full plume with a white tip
    T = curve([[0, .555, -.350], [0, .625, -.445], [.003, .715, -.510], [.007, .800, -.520], [.010, .865, -.480], [.010, .895, -.430]], 12); R = np.interp(np.linspace(0, 1, 12), [0, .25, .6, .85, 1], [.024, .030, .036, .025, .007])
    soft(c, U(*[cone(T[i], T[i + 1], R[i], R[i + 1]) for i in range(11)], k=.012), 230, lambda v: mx(np.array(hexc(DK))[None] * (1.0 + .16 * vnoise(v, 24, 1))[:, None], CR, ss(.805, .830, v[:, 1] + .02 * (vnoise(v, 30, 2) - .5))), 0, vox=.0095)
    # the collar, close on the neck, and the bell
    ax = V([0, .60, .80]); ax /= np.linalg.norm(ax); cn = V([0, .635, .288]); M = frame_to(ax); A = np.linspace(0, TAU_, 26, endpoint=False); ring = root(bd, np.tile(cn, (26, 1)), np.array([M @ V([math.sin(a), math.cos(a), 0]) for a in A]), .25) - cn; rr = np.linalg.norm(ring, axis=1); rr = np.array([max(rr[(i + j) % 26] for j in (-2, -1, 0, 1, 2)) for i in range(26)]); rr = (np.roll(rr, 1) + rr + np.roll(rr, -1)) / 3; di = np.array([M @ V([math.sin(a), math.cos(a), 0]) for a in A])
    G = [cn + ax * h + di * (rr + t)[:, None] for h, t in ((-.0150, .000), (-.0135, .0075), (.0135, .0075), (.0150, .000))]; sheet(c, G, "#cf3f2c", 3, closed=True, wear=0, kind="leather", rough=.42, crease=50, ref=cn)
    for a in (.75, 1.5, 2.25, -.75, -1.5, -2.25): i = int(round(((a + math.pi) % TAU_) / TAU_ * 26)) % 26; button(c, cn + di[i] * (rr[i] + .0070), di[i], .0072, 3, "#eac46a", 8)
    i = 13; b = cn + di[i] * (rr[i] + .012) + V([0, -.004, .004]); pipe(c, [b + V([math.sin(a) * .0100, -.006 + math.cos(a) * .0110, 0]) for a in np.linspace(0, TAU_, 10)], [.0028] * 2, "#eac46a", 3, seg=5, kind="metal", metal=.7, rough=.3, caps=(False, False)); c.bell(b + V([0, -.058, .004]), .031, 3, "#dca03c", (0, 0, 0), 14)
    print(f"  dog: {sum(len(p['f']) for p in c.parts)}"); return c
