"""Hair and beards for the Ringers. Everything is laid on a grid that runs along the hair, so the shader (kind "strand") knows which way each strand goes: columns alternate 0 and 1 across, rows run 0 to 1 from root to tip."""
import math
import numpy as np
from peoplelib import V, hexc, vnoise, ss, KIND
from cast import gauss, curve, sheet, path_frames, gnormals, HD
from heads import root


def lay(ch, G, C, bind, closed=False, caps=(False, False), ref=None, **kw):
    """a grid of hair: rows along it, columns across"""
    m, n = G.shape[:2]; k0 = len(ch.parts); sheet(ch, G, np.clip(C, 0, 1), bind, closed=closed, caps=caps, wear=0, kind="strand", rough=0.5, crease=180, ref=ref, **kw); p = ch.parts[k0]; N = len(p["v"])
    u = np.tile(np.arange(n) % 2, m).astype(float); v = np.repeat(np.linspace(0, 1, m), n); u = np.concatenate([u, np.full(N - len(u), 0.5)]) if N > len(u) else u; v = np.concatenate([v, np.full(N - len(v), 1.0)]) if N > len(v) else v
    p["m"][:, 0] = u[:N]; p["m"][:, 1] = v[:N]; p["fine"] = True; return p


def strand(ch, pts, w, th, col, bind="head", n=14, seg=10, out=None, tip=0.06, root_=0.6, k=1.0, dark=0.72, light=1.12, ridge=0.10, seed=None, fat=0.35, tipc=None):
    """one full lock of hair: an oval, combed into ridges, thick near fat and drawn out to a point. pts and out in the world"""
    P = curve(pts, n); ref = (P[n // 2] - V(out, float)) if out is not None else V([0, 0, 1.0]); ref = ref / max(1e-6, np.linalg.norm(ref)); sd = len(ch.parts) if seed is None else seed
    u = np.linspace(0, 1, n); pr = np.where(u < fat, root_ + (1 - root_) * ss(0, fat, u), tip + (1 - tip) * (1 - np.maximum(0, (u - fat) / (1 - fat)) ** 1.9)); x, z, d = path_frames(P, ref); T = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    rg = 1 + ridge * np.cos(T * 3 + sd * 1.7) + ridge * 0.5 * np.cos(T * 5 + sd * 2.9); sq = lambda q: np.sign(q) * np.abs(q) ** 0.85
    G = P[:, None] + x[:, None] * (sq(np.sin(T)) * w * rg)[None, :, None] * pr[:, None, None] + z[:, None] * (np.cos(T) * th * rg)[None, :, None] * pr[:, None, None] ** 0.8
    a = np.array(hexc(col)) * k; g = np.interp(u, [0, 0.28, 0.6, 1], [dark, 1.0, light, light * 0.97])[:, None] * (0.90 + 0.12 * np.cos(T))[None] * (1 + 0.55 * (rg - 1))[None]; C = a * g[..., None]
    if tipc: t = ss(0.35, 1.0, u)[:, None, None]; C = C * (1 - t) + np.array(hexc(tipc)) * g[..., None] * t
    return lay(ch, G, C, bind, closed=True, caps=(False, True))


ORG = V([0, 0.020, -0.012])


def cast_out(F, d): d = d / np.linalg.norm(d, axis=-1, keepdims=True); return root(F.form.smooth, np.tile(ORG, (len(d), 1)), d, 0.26)


def scalp(ch, F, line, vol, col, n=52, m=12, sweep=0.0, comb=0.0016, dark=0.66, light=1.1, part=None, seed=3, bind="head", top=(0, 1.0, -0.25), edge=0.16, tight=1.0, span=None, skin=None, fade=0.10, jag=0.0):
    """hair that hugs the skull. line(a): the height of its edge at a, the angle round the head from the front, radians. vol(a, u): how far it stands off, u 0 at the crown and 1 at the edge. sweep: turns the flow. part: (angle, depth) of a parting. skin: the color it thins into over the last part of the way down, fade (a number, or a function of the angle: 0.3 is a barber's taper). jag: how uneven its edge is"""
    if HD[0] < 2: n, m = int(n * 0.62), max(7, int(m * 0.7))
    n -= n % 2; a0 = np.linspace(-math.pi, math.pi, n, endpoint=False) if span is None else np.linspace(span[0], span[1], n); u = np.linspace(0, 1, m) ** 0.92 if skin is None else 1 - (1 - np.linspace(0, 1, m)) ** 1.35; u[0] = 0.05
    A = a0[None] + (sweep(a0[None], u[:, None]) if callable(sweep) else sweep * (1 - u[:, None])); L = line(a0); jr = np.random.default_rng(seed + 7).normal(0, 1, n); L = L + jag * np.clip(jr, -1.6, 1.6); fd = np.maximum(0.02, np.broadcast_to(fade(a0) if callable(fade) else fade, (n,)) * (1 + 0.22 * np.clip(jr, -1.5, 1.5))); ax = np.column_stack([np.sin(a0), np.zeros(n), np.cos(a0)]); base = root(F.form.smooth, np.column_stack([np.zeros(n), L, np.full(n, -0.012)]), ax, 0.2) - ORG; base /= np.linalg.norm(base, axis=1, keepdims=True); tp = V(top, float); tp /= np.linalg.norm(tp)
    om = np.arccos(np.clip(base @ tp, -1, 1)); G = []; C = []; rng = np.random.default_rng(seed); r1 = rng.normal(0, 1, n); r1 = (r1 + np.roll(r1, 1)) * 0.6; c0 = np.array(hexc(col))
    for i in range(m):
        w = om * u[i]; so = np.sin(om); d = tp[None] * (np.sin(om - w) / so)[:, None] + base * (np.sin(w) / so)[:, None]
        if np.any(A[i] != a0): dl = A[i] - a0; cs, sn = np.cos(dl), np.sin(dl); r = d - (d @ tp)[:, None] * tp; d = (d @ tp)[:, None] * tp + r * cs[:, None] + np.cross(tp, r) * sn[:, None]
        p = cast_out(F, d); e = ss(0, edge, 1 - u[i]); t = np.asarray(vol(a0, u[i]), float) * (0.12 + 0.88 * e ** 0.6) + comb * r1 * e * ss(0.02, 0.3, u[i]); g = np.ones(n)
        if part is not None: q = np.exp(-((a0 - part[0]) / (0.05 + 0.25 * (1 - u[i]))) ** 2); t = t * (1 - part[1] * q); g = 1 - 0.5 * q * ss(0.1, 0.3, u[i])
        fk = ss(0, 1, 1 - (1 - u[i]) / fd) if skin is not None else 0; G.append(p + d * (t if skin is None else t * (1 - fk) ** 0.8 * (0.1 if i == m - 1 else 1) + 0.0003)[:, None]); cc_ = (c0 * (g * (1 + 0.10 * r1) * (light + (dark - light) * ss(0.45, 1, u[i]) * tight))[:, None]); C.append(cc_ if skin is None else cc_ * (1 - 0.90 * fk[:, None]) + np.array(hexc(skin)) * 0.90 * 0.90 * fk[:, None])
    G = np.array(G); lay(ch, F.W(G.reshape(-1, 3)).reshape(G.shape), np.array(C), bind, closed=span is None, caps=(True, False), ref=F.W(ORG)); return G


def beard(ch, F, top, low, thick, col, skin, a1=1.62, n=44, m=11, comb=0.0009, seed=5, dark=0.78, light=1.1, bind="head", soft=0.16, streak=None, drop=None):
    """a trimmed beard laid on the jaw. top(a), low(a): the heights of its edges at the angle a from the front. thick(a, v): how far it stands off, v 0 at the top edge, 1 under the jaw. It thins into the skin at every edge. streak: (color, half width in radians). drop(a, v): pulls it down into length"""
    a = np.linspace(-a1, a1, n); v = np.linspace(0, 1, m); rng = np.random.default_rng(seed); r1 = rng.normal(0, 1, n); r1 = (r1 + np.roll(r1, 1)) * 0.6; G = []; C = []; c0, sk = np.array(hexc(col)), np.array(hexc(skin)); A = np.column_stack([np.sin(a), np.zeros(n), np.cos(a)]); o = V([0, -0.045, 0.012]); ends = ss(a1, a1 - 0.30, np.abs(a))
    T_, L_ = top(a) + 0.0010 * np.clip(np.random.default_rng(seed + 1).normal(0, 1, n), -1.5, 1.5), low(a)
    for i in range(m):
        y = T_ + (L_ - T_) * v[i]; O = np.column_stack([np.zeros(n), np.maximum(y, -0.104 - F.form.long), np.full(n, 0.012)]); under = np.maximum(0, -0.104 - F.form.long - y); d = A * 1.0; p = root(F.form.smooth, O, d, 0.2); p = p * V([1, 1, 1]) + np.column_stack([0 * a, -under, 0 * a]); q = np.maximum(0, under); p[:, 0] *= 1 - q * 9; p[:, 2] = 0.012 + (p[:, 2] - 0.012) * (1 - q * 9)
        e = ends * ss(0, soft, v[i]) * ss(1.0, 1 - soft * 0.6, v[i]); t = np.asarray(thick(a, v[i]), float) * e ** 0.7 + comb * r1 * e + 0.0004; nd = F.nrm(p + V([0, 0, 0.0])) if False else d * 0.8 + V([0, -0.6 * v[i], 0]); nd /= np.linalg.norm(nd, axis=1, keepdims=True); g = p + nd * t[:, None]
        if drop is not None: g[:, 1] -= np.asarray(drop(a, v[i]), float)
        G.append(g); f = ss(0.0, 0.75, e); c = c0 * (1 + 0.12 * r1)[:, None] * (light + (dark - light) * v[i])
        if streak: s = np.exp(-(a / streak[1]) ** 4); c = c * (1 - s[:, None]) + np.array(hexc(streak[0])) * (1 + 0.1 * r1)[:, None] * s[:, None]
        C.append(c * f[:, None] + (sk * 0.72 + c * 0.28) * (1 - f[:, None]))
    G = np.array(G); lay(ch, F.W(G.reshape(-1, 3)).reshape(G.shape), np.array(C), bind, ref=F.W(o)); return G


def tash(ch, F, col, w=0.030, h=0.0062, curl=0.0, droop=0.010, y=0.0, k=1.0, th=0.0058, streak=None):
    """a mustache of three combed locks a side"""
    my, ny = F.form.my, F.form.ny; mid = (my + 0.0085 * F.form.full + ny - 0.0135) / 2 + 0.001 + y
    for s in (1, -1):
        for j, (dy, ww, hh, kk) in enumerate(((0.0016, 1.0, 0.8, 1.0), (-0.0008, 0.94, 1.0, 1.12), (-0.0030, 0.86, 0.8, 0.9))):
            X = np.array([0.0012, 0.009, 0.019, w * ww * 0.88, w * ww * 1.06]); Y = mid + dy + np.array([0.0012, 0.0014, -0.0016 - droop * 0.12, -droop * 0.62, -droop + curl * 1.6]); p = F.front(np.column_stack([X * s, Y])) + np.column_stack([0 * X, 0 * X, th * V([0.5, 0.72, 0.62, 0.5, 0.32 + curl * 60])]); 
            strand(ch, F.W(p), h * hh * 0.72 * F.s, th * 0.72 * F.s, streak if (streak and j == 1) else col, n=11, seg=8, out=F.W(V([0, my, 0.02])), tip=0.10, root_=0.62, k=k * kk, fat=0.4, dark=0.86)


def wisps(ch, F, line, col, skin, angs, reach=0.016, out=0.004, w=0.0011, lift=0.0035, turn=None, seed=1, k=1.0, bend=0.0, bind="head", up=1.0):
    """fine hairs that carry an edge over into the skin: each starts thin on the skin just past line(a) and runs back into the hair. turn(a): how far round the head it leans as it goes, radians. up: 1 for hair combed up and back, -1 for hair that hangs. Only the fine mesh has them"""
    if HD[0] < 2: return
    rng = np.random.default_rng(seed); angs = np.asarray(angs, float); n = len(angs); T = np.linspace(0, 1, 5); at = line(angs); r = rng.random((n, 4)); tn = np.zeros(n) if turn is None else np.asarray(turn(angs), float); rc = reach * (0.7 + 0.6 * r[:, 0]); st = -out * (0.1 + 1.2 * r[:, 1] ** 1.5)
    y = at[:, None] + up * (st[:, None] + (rc - st)[:, None] * T[None]); a = angs[:, None] + tn[:, None] * (T[None] + bend * np.sin(math.pi * T)[None]) * (0.7 + 0.6 * r[:, 2:3]); q = lambda a, y: root(F.form.smooth, np.column_stack([0 * a.ravel(), y.ravel(), np.full(a.size, -0.012)]), np.column_stack([np.sin(a.ravel()), 0 * a.ravel(), np.cos(a.ravel())]), 0.2)
    P = q(a, y); N = F.nrm(P); P = P.reshape(n, 5, 3); N = N.reshape(n, 5, 3); d = np.gradient(P, axis=1); sd = np.cross(N, d); sd /= np.maximum(np.linalg.norm(sd, axis=2, keepdims=True), 1e-9); wd = w * (0.7 + 0.7 * r[:, 3])[:, None] * np.array([0.12, 0.62, 1.0, 1.0, 0.7])[None]; h = np.array([0.0003, 0.0006, 0.0011, 0.30 * lift + 0.0003, 0.12 * lift])[None] * np.ones((n, 1)); c0, sk = np.array(hexc(col)) * k, np.array(hexc(skin)); mx = np.array([0.45, 0.85, 1.0, 1, 1.0])
    V_, F_, C_, N_, M_ = [], [], [], [], []
    for i in range(n):
        b = i * 15; g = 0.80 + 0.28 * rng.random(); V_.append(np.stack([P[i] + N[i] * h[i][:, None] * f + sd[i] * (wd[i] * e)[:, None] for e, f in ((-1, 0.8), (0, 1.15), (1, 0.8))], 1).reshape(-1, 3)); N_.append(np.repeat(N[i], 3, 0) + np.tile([[-0.35], [0], [0.35]], (5, 1)) * np.repeat(sd[i], 3, 0)); C_.append(np.repeat(c0[None] * g * mx[:, None] + sk[None] * 0.92 * (1 - mx[:, None]), 3, 0)); M_ += [(j % 2, t) for t in T for j in range(3)]
        F_ += [t for y_ in range(4) for x in range(2) for p in [b + y_ * 3 + x] for t in ((p, p + 1, p + 4), (p, p + 4, p + 3))]
    V_, N_, F_ = np.concatenate(V_), np.concatenate(N_), np.array(F_); N_ /= np.linalg.norm(N_, axis=1, keepdims=True); fn = np.cross(V_[F_[:, 1]] - V_[F_[:, 0]], V_[F_[:, 2]] - V_[F_[:, 0]]); bad = (fn * N_[F_].mean(1)).sum(1) < 0; F_[bad] = F_[bad][:, ::-1]
    C_ = np.clip(np.concatenate(C_), 0, 1); ch.add(F.W(V_), F_, lambda _: C_, bind, rough=0.55, crease=180, kind="strand"); p = ch.parts[-1]; p["n"] = N_; p["m"][:, :2] = np.array(M_, float); p["fine"] = p["keep"] = True


def spread(a0, a1, n, seed=1, both=True):
    """n angles strewn evenly from a0 to a1, and the same on the other side"""
    rng = np.random.default_rng(seed); a = lambda: a0 + (a1 - a0) * (np.arange(n) + rng.random(n)) / n; return np.concatenate([a(), -a()]) if both else a()
