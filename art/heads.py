"""The heads of the ten Ringers. A head is laid out as a stack of cross sections (how wide, how far forward, how far back at each height), then nose, lips, cheeks and lids are pushed out of it as smooth hills.
Every normal comes from the form itself and not from its triangles, so a cheek is smooth at any distance. Lengths are in head units (s = 1); +z is where the face looks."""
import math
import numpy as np
from peoplelib import V, hexc, vnoise, ss, rotm
from cast import gauss, curve, sheet, pipe, Face, lock, HD
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt


def pchip(xs, ys):
    """a smooth curve through points that never overshoots them. xs rising"""
    x, y = np.array(xs, float), np.array(ys, float); h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x))
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    def f(q):
        q = np.clip(q, x[0], x[-1]); i = np.clip(np.searchsorted(x, q, "right") - 1, 0, len(h) - 1); t = (q - x[i]) / h[i]; t2, t3 = t * t, t * t * t
        return (2 * t3 - 3 * t2 + 1) * y[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (3 * t2 - 2 * t3) * y[i + 1] + (t3 - t2) * h[i] * m[i + 1]
    return f


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def along(q, P):
    """how far the points q lie from the path P, how far along it (0 to 1), and on which side"""
    a, d = P[:-1], P[1:] - P[:-1]; L2 = (d ** 2).sum(1); ln = np.sqrt(L2); s0 = np.concatenate([[0], np.cumsum(ln)[:-1]]); w = q[:, None] - a[None]; t = np.clip((w * d[None]).sum(2) / L2, 0, 1); e = w - t[..., None] * d[None]; D = (e ** 2).sum(2); k = D.argmin(1); i = np.arange(len(q))
    return np.sqrt(D[i, k]), (s0[k] + t[i, k] * ln[k]) / ln.sum(), np.sign(d[k, 0] * e[i, k, 1] - d[k, 1] * e[i, k, 0])


class Form:
    """the surface: field(p) is below 0 inside"""
    def __init__(self, w=1.0, jaw=1.0, chin=1.0, long=0.0, cheek=1.0, hollow=0.0, square=0.0, brow=0.0, proj=1.0, nose=1.0, wing=1.0, tip=1.0, tipup=0.0, bridge=1.0, hump=0.0, dip=0.0, nlen=1.0, full=1.0, mw=0.0232, smile=0.0, smirk=0.0,
                 eye=0.0205, ex=0.0335, ey=0.004, age=0.0, crow=None, fore=None, bag=None, glab=1.0, hood=0.0, jowl=0.0, puff=0.0, corner=0.35, gony=-0.064, cheekw=1.0, chinz=0.0, high=0.0, bulb=0.0, bend=0.0, earsize=1.0, by=0.0, wave=1.0, mh=0.0, temple=1.0, forehead=1.0, deep=0.0, lids=(0.0092, 0.0058), ew=1.0, tilt=0.06, open_=0.0, bags=0.0, cleft=0.0, uneven=0.0):
        self.__dict__.update(locals()); del self.__dict__["self"]; self.lids = lids = (lids[0] * 0.93, lids[1])
        L = long
        # height: half width, front, back, middle, squareness of the front half
        T = [(-0.1125 - L, 0.0, 0.0655 + chinz, 0.0555, 0.0605, 2.0),
             (-0.1085 - L, 0.0155 * chin, 0.0775 + chinz, 0.036, 0.057, 2.0 + 0.5 * square),
             (-0.098 - L, 0.0310 * chin, 0.0838 + chinz, 0.010, 0.046, 2.05 + 0.5 * square),
             (-0.084 - L * 0.8, 0.0478 * (0.5 * jaw + 0.5 * chin), 0.0832, -0.018, 0.034, 2.05 + 0.4 * square),
             (-0.066 - L * 0.5, 0.0606 * jaw, 0.0838, -0.038, 0.020, 2.05 + 0.3 * square),
             (-0.044, 0.0682 * (0.6 * jaw + 0.4 * w) * (0.4 + 0.6 * cheekw), 0.0846, -0.064, 0.010, 2.05),
             (-0.020, 0.0730 * w * cheekw, 0.0852, -0.094, 0.0, 2.08),
             (0.006, 0.0770 * w * (0.5 + 0.5 * cheekw), 0.0856, -0.106, -0.006, 2.15),
             (0.030, 0.0795 * w * temple, 0.0888 * forehead ** 0.5, -0.111, -0.010, 2.2),
             (0.056, 0.0800 * w * temple, 0.0860 * forehead, -0.109, -0.012, 2.15),
             (0.080, 0.0750 * w, 0.0745 * forehead, -0.098, -0.012, 2.05),
             (0.100, 0.0620 * w, 0.0540, -0.079, -0.012, 2.0),
             (0.114, 0.0420 * w, 0.0290, -0.053, -0.012, 2.0),
             (0.1225, 0.0, -0.011, -0.013, -0.012, 2.0)]
        T = np.array(T); y = T[:, 0]; self.y0, self.y1 = y[0], y[-1]
        self.W2 = pchip(y, T[:, 1] ** 2); self.Z = pchip(y, T[:, 4]); self.F2 = pchip(y, (T[:, 2] - T[:, 4]) ** 2); self.B2 = pchip(y, (T[:, 4] - T[:, 3]) ** 2); self.N = pchip(y, T[:, 5])
        nl = nlen; self.ny = ny = -0.0245 - 0.0275 * (nl - 1)
        # the line of the nose from the side: height over the face
        tu = tipup; Y = [ny - 0.0165, ny - 0.0118 + 0.5 * tu, ny - 0.0066 + 0.8 * tu, ny - 0.0008 + tu, ny + 0.0075 + 0.4 * tu, ny + 0.019, 0.0035, 0.0135, 0.028, 0.045]
        H = [0.0002, 0.0064 * proj, 0.0150 * proj, 0.0184 * proj, 0.0166 * proj + 0.0006 * hump, 0.0112 * proj + 0.0022 * hump - 0.0014 * dip + 0.0014 * high, max(0.0012, 0.0062 * proj + 0.0014 * hump - 0.0012 * dip + 0.0028 * high), 0.0034 * bridge ** 0.5 + 0.0026 * high, 0.0009 + 0.0008 * max(0, high), 0]
        self.nh = pchip(Y, H)
        self.nw = pchip([ny - 0.017, ny - 0.006, ny + 0.002, ny + 0.012, ny + 0.026, 0.02, 0.045], [0.0082 * nose, 0.0088 * nose * tip, 0.0084 * nose * tip, 0.0064 * nose * bridge, 0.0056 * nose * bridge, 0.0078 * bridge, 0.012])
        self.my = -0.0610 - 0.35 * L + mh; self.e0 = V([ex * (0.5 + 0.5 * w), ey, 0.0628 - deep]); self.lines = self.creases()

    def creases(self):
        """the lines a life leaves, as paths over the face: (points, width, depth, how far the flesh beside it swells, how dark). The mesh gets a row of points along each, so they stay fine and clean"""
        A = self.age; o = []; my, mw, ny, ex, ey = self.my, self.mw, self.ny, self.e0[0], self.ey; EA = 0.0186 * self.ew
        if A <= 0: return o
        add = lambda P, n, *k: o.append((curve(P, n), *k)); ww = 0.0192 * max(1.0, self.nose * self.wing) + 0.0012; c = A if self.crow is None else self.crow; f = A if self.fore is None else self.fore; b = A if self.bag is None else self.bag
        add([(ww, ny + 0.0005), (ww + 0.0048, ny - 0.0110), (max(mw + 0.0070, ww + 0.0085), my + 0.0040), (mw + 0.0092, my - 0.0060)], 9, 0.0029, 0.0019 * A, 0.0012 * A, 0.32 * A)
        if A > 0.4: add([(mw + 0.0042, my - 0.0040), (mw + 0.0056, my - 0.0110), (mw + 0.0036, my - 0.0190)], 5, 0.0024, 0.0013 * A, 0.0008 * A, 0.34 * A)
        if HD[0] < 2: return o
        if c > 0:
            for x1, y1, y2 in ((0.0112, 0.0066, 0.0105), (0.0128, -0.0004, -0.0002), (0.0106, -0.0074, -0.0110)): add([(ex + EA + 0.0052, ey + 0.0010 + y1 * 0.35), (ex + EA + 0.0052 + x1 * 0.5, ey + 0.0010 + y1 * 0.72), (ex + EA + 0.0052 + x1, ey + 0.0010 + y2)], 4, 0.0017, 0.0009 * c, 0.0004 * c, 0.30 * c)
        if f > 0:
            for k, (y, x) in enumerate(((0.0460 + self.by, 0.034), (0.0575 + self.by, 0.036))): add([(0, y), (x * 0.14, y), (x * 0.5, y + 0.0012), (x * 0.78, y + 0.0006), (x, y - 0.0020)], 10, 0.0024, 0.0008 * f, 0.0005 * f, 0.22 * f)
            if self.glab: add([(0.0058, 0.0205 + self.by), (0.0066, 0.0270 + self.by), (0.0060, 0.0340 + self.by)], 4, 0.0015, 0.0010 * f, 0.0003 * f, 0.26 * f)
        if b > 0: add([(ex - 0.0150, ey - 0.0100), (ex - 0.0060, ey - 0.0165), (ex + 0.0060, ey - 0.0172), (ex + 0.0150, ey - 0.0120)], 8, 0.0021, 0.0013 * b, 0.0012 * b, 0.30 * b)
        return o

    def side(self, p):
        """how far the lower face stands out sideways: the edge of the jaw from chin to corner to ear, the hollow behind and under it, jowls, round cheeks"""
        ax, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; g = gauss; y0 = self.gony; y1 = -0.1005 - self.long; z0, z1 = -0.004, 0.056; k = (y1 - y0) / (z1 - z0); a = (y - y0 - k * (z - z0)) / math.hypot(1, k); m = 0.30; b = (z - z0 + m * (y - y0)) / math.hypot(1, m); d = smin(a, b, 0.012)
        on = ss(0.012, 0.030, ax) * ss(-0.022, -0.040, y) * ss(-0.060, -0.034, z) * ss(0.074, 0.052, z); s = (self.corner * 0.0034 * g(d, 0.0065, 0.0065) * ss(0.050, 0.024, z) - (0.35 + 0.65 * self.corner) * 0.0085 * ss(0.001, -0.014, d)) * on
        if self.jowl: s = s + self.jowl * (0.0052 * g(z, 0.040, 0.014) * g(y, -0.083 - self.long, 0.0115) - 0.0022 * g(z, 0.062, 0.006) * g(y, -0.088 - self.long, 0.010)) * ss(0.012, 0.03, ax)
        if self.puff: s = s + self.puff * 0.0042 * g(z, 0.034, 0.022) * g(y, -0.050, 0.019) * ss(0.012, 0.03, ax)
        return s

    def mline(self, x):
        q = x / self.mw; return self.my + self.smile * 0.0052 * q * q + self.smirk * 0.0042 * q * np.abs(q) + 0.0007 * self.wave * np.cos(q * 6.3)

    def relief(self, p):
        """how far the face stands out over the stack of sections, along z"""
        x, y, z = p.T; ax = np.abs(x); g = gauss; S = self; ny = S.ny; nr = ss(0.02, 0.05, z); an = np.abs(x - S.bend * (0.0030 * g(y, ny + 0.018, 0.010) - 0.0008 * g(y, ny, 0.007))) if S.bend else ax
        d = S.nh(y) * np.exp(-(an / S.nw(y)) ** 1.95) + 0.0026 * S.bulb * g(an, 0, 0.0080 * S.nose ** 0.5) * g(y, ny + S.tipup, 0.0074)
        d += 0.0092 * S.proj ** 0.6 * g(an, 0.0112 * S.nose * S.wing, 0.0050 * S.nose) * g(y, ny - 0.0040 + S.tipup * 0.4, 0.0062)      # wings
        d -= 0.0030 * g(ax, 0.0190 * S.nose * S.wing, 0.0030) * g(y, ny - 0.004, 0.0075)                                                # where they meet the cheek
        d -= (0.0056 + 0.0012 * S.brow) * g(ax, S.e0[0] + 0.001, 0.0215) * g(y, S.ey + 0.004, 0.0145)                                     # sockets
        d -= 0.0030 * g(ax, 0.0165, 0.0065) * g(y, S.ey + 0.006, 0.012)                                                                  # deeper by the nose
        d += (0.0016 + 0.0030 * S.brow) * g(ax, 0.031, 0.022) * g(y, 0.0275 + S.by + 0.1 * np.maximum(0, ax - 0.02), 0.0075)                       # brow
        d += 0.0042 * S.cheek * g(ax, 0.0465 * S.w, 0.0170) * g(y, -0.0205, 0.0130)
        d -= 0.0052 * S.hollow * g(ax, 0.0500 * S.w, 0.0135) * g(y, -0.0560, 0.0170)
        d += 0.0024 * g(ax, 0, 0.0250) * g(y, S.my - 0.001, 0.0165)                                                                             # the lips stand on a low mound
        m = S.mline(x); yy = y - m; q = np.clip(1 - (x / (S.mw * 1.04)) ** 2, 0, 1); f = S.full; o = S.open_
        cup = 1 - 0.20 * g(x, 0, 0.0030) + 0.10 * g(ax, 0.0052, 0.0030)
        d += 0.0050 * f ** 0.7 * cup * g(yy, 0.0036 * f, 0.0046 * f) * q ** 0.95 + 0.0060 * f ** 0.7 * g(yy, -0.0058 * f, 0.0046 * f) * q ** 0.9
        d -= (0.0032 + 0.004 * o) * g(yy, 0, 0.0010 + 0.0012 * o) * ss(1.1, 0.75, ax / S.mw)
        d -= 0.0020 * g(yy, -0.0152 * f ** 0.5, 0.0042) * g(x, 0, 0.0150) + 0.0010 * g(x, 0, 0.0028) * g(y, S.my + 0.0145, 0.0062)          # under the lip, and the groove over it
        d -= 0.0009 * g(ax, S.mw * 1.12, 0.0062) * g(yy, 0.0006 + 0.003 * S.smile, 0.0056) - (0.0004 + 0.0010 * max(0, S.smile)) * g(ax, S.mw * 1.55, 0.0110) * g(y, S.my + 0.008, 0.0100)   # corners, and the cheek that rises with a smile
        d += 0.0032 * g(ax, 0, 0.0145 * S.chin) * g(y, -0.0955 - S.long, 0.0085) - 0.0018 * S.cleft * g(x, 0, 0.0028) * g(y, -0.0965 - S.long, 0.0065)
        if S.puff: d += 0.0020 * S.puff * g(ax, 0.040, 0.016) * g(y, -0.046, 0.016)
        if S.smile > 0: t = np.clip((ny - 0.002 - y) / 0.036, 0, 1); d -= 0.0005 * S.smile * g(ax, 0.0205 + 0.0145 * t ** 0.85, 0.0034) * ss(ny - 0.002, ny - 0.012, y) * ss(S.my - 0.012, S.my + 0.004, y)
        for P, w, dp, sw, _ in S.lines:
            i = np.flatnonzero((ax > P[:, 0].min() - 4 * w) & (ax < P[:, 0].max() + 4 * w) & (y > P[:, 1].min() - 4 * w) & (y < P[:, 1].max() + 4 * w) & (z > 0.02))
            if len(i): e, t, sd = along(np.column_stack([ax[i], y[i]]), P); tp = ss(1.0, 0.70, t) * (1 if P[0, 0] == 0 else ss(0.0, 0.15, t)); d[i] += tp * (sw * g(e * sd, w * 1.9, w * 1.5) - dp * g(e, 0, w))
        return d * nr

    def base(self, p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; yc = np.clip(y, self.y0 + 1e-4, self.y1 - 1e-4)
        W = np.sqrt(np.maximum(self.W2(yc), 1e-8)); Z = self.Z(yc); q = z - Z; D = np.sqrt(np.maximum(np.where(q > 0, self.F2(yc), self.B2(yc)), 1e-8)); n = np.where(q > 0, self.N(yc), 2.0)
        r = ((x / W) ** n + (np.abs(q) / D) ** n + 1e-12) ** (1 / n); return (r - 1) * np.minimum(W, D) + np.abs(y - yc)

    def smooth(self, p):
        """without the small relief of the lids"""
        q = p.copy(); q[:, 2] -= self.relief(p); q[:, 0] = np.sign(p[:, 0]) * np.maximum(0, np.abs(p[:, 0]) - self.side(p)); b = self.base(q); a = p.copy(); a[:, 0] = np.abs(a[:, 0]); e = np.linalg.norm(a - self.e0, axis=1) - self.eye * 1.075
        return smin(b, e, 0.0065)

    def lid(self, x, y):
        """distance out from the opening of the eye, how far over its middle, how far along"""
        EA = 0.0186 * self.ew; dx, dy = np.abs(x) - self.e0[0], y - self.e0[1] + 0.0004; ct, st = math.cos(self.tilt), math.sin(self.tilt); a, b = dx * ct + dy * st, -dx * st + dy * ct
        h = np.where(b > 0, self.lids[0], self.lids[1]); r = np.sqrt((a / EA) ** 2 + (b / h) ** 2) + 1e-6; return (1 - 1 / r) * np.sqrt(a * a + b * b), b, a

    def crease(self, p):
        x, y, z = p.T; g, b, a = self.lid(x, y); nr = ss(0.03, 0.05, z) * ss(0.0186 * self.ew * 1.22, 0.0186 * self.ew * 0.80, a)
        return (self.hood * 0.0026 * gauss(g, 0.0048, 0.0034) * ss(0.0, 0.003, b) * ss(-0.008, 0.010, a) - 0.0019 * (1 - 0.4 * self.hood) * gauss(g, 0.0068 - 0.002 * ss(0.006, -0.012, a) - 0.0026 * self.hood, 0.0014) * ss(0.001, 0.004, b) + 0.0007 * gauss(g, 0.0030, 0.0022) * ss(0.0, 0.004, b) - (0.0005 + 0.0014 * self.bags) * gauss(g, 0.0078, 0.0018) * ss(-0.001, -0.005, b) + 0.0011 * self.bags * gauss(g, 0.0045, 0.0024) * ss(-0.001, -0.005, b)) * nr

    def field(self, p): return self.smooth(p - np.column_stack([np.zeros((len(p), 2)), self.crease(p)]))


def root(f, o, d, far, n=34):
    a = np.zeros(len(d)); b = np.full(len(d), far)
    for _ in range(n): m = (a + b) / 2; i = f(o + d * m[:, None]) < 0; a = np.where(i, m, a); b = np.where(i, b, m)
    return o + d * ((a + b) / 2)[:, None]


def visage(ch, skin, s=1.2, iris="#6b4a26", lips="#b0665c", lipk=0.62, hair=None, hairline=0.066, stubble=None, blush=1.0, freckles=0.0, soot=0.0, liner=0.0, shadow=None, scars=(), brows="#2a1a12", bshape=(0, 0, 0), bw=1.0, lash="#17100d", lashw=1.0, flick=0.0, gaze=(0.0, 0.0), ears=True, dens=1.0, neck=1.0, warm=1.0, teeth=False, slim=0.9, roots=None, adam=0.0, loose=0.0, **form):
    """a whole head on the neck of ch: skin, eyes, lashes, brows, ears, throat. Gives back what hair and hats need: P, W, at, on, front, hc, eyeR"""
    ch.slim = slim; c = ch.J[4] + V([0, 0.092 * s, 0.022 * s]); S = Form(**form); f = S.field; F = Face(); F.c, F.s, F.form = c, s, S
    org = V([0, -0.012, 0.0]); W = lambda p: c + np.asarray(p, float) * s; e0, eye = S.e0, S.eye; EA = 0.0186 * S.ew; lids = S.lids; ct, st = math.cos(S.tilt), math.sin(S.tilt)
    front = lambda xy: root(f, np.column_stack([np.asarray(xy, float), np.zeros(len(xy))]), np.tile([0, 0, 1.0], (len(xy), 1)), 0.2)

    def lidxy(t, g):
        x = (EA + g) * np.cos(t); up = np.sin(t) > 0
        y = np.where(up, (lids[0] + g * 1.05) * np.abs(np.sin(t)) ** 0.82, -(lids[1] + g * 0.9) * np.abs(np.sin(t)) ** 0.92) + np.where(up, 0.0013 * np.cos(t + 0.6) * -1 * np.sin(t), 0)
        return np.stack([e0[0] + x * ct - y * st, e0[1] - 0.0004 + x * st + y * ct], 1)
    pts, uv, loops, n0 = [], [], [], 0

    def proj(p):
        q = p - org; q = q / np.linalg.norm(q, axis=1, keepdims=True); th = np.arccos(np.clip(q[:, 2], -1, 1)); r = np.maximum(np.hypot(q[:, 0], q[:, 1]), 1e-9)
        return np.stack([q[:, 0] / r * th, q[:, 1] / r * th], 1)

    def put(p, u, loop=None):
        nonlocal n0
        i = np.arange(n0, n0 + len(p)); n0 += len(p); pts.append(p); uv.append(u)
        if loop is not None: loops.extend([(int(i[k]), int(i[k + 1])) for k in range(len(i) - 1)] + ([(int(i[-1]), int(i[0]))] if loop else []))
    nt = 26; T = np.linspace(0, 2 * math.pi, nt, endpoint=False); holes = []; gs = (0.0011, 0.0026, 0.0042, 0.0058, 0.0072, 0.0092, 0.0118, 0.0150); inner = []
    for sg in (1, -1):
        fl = V([sg, 1.0]); e = e0 * V([sg, 1, 1]); xy = lidxy(T, 0); p = front(xy * fl); u = proj(p); m = u.mean(0)
        q = lidxy(T, -0.0010) * fl; dz = np.sqrt(np.maximum((eye * 0.992) ** 2 - ((q - e[:2]) ** 2).sum(1), 1e-8)); ui = m + (u - m) * 0.9; inner.append(n0)
        put(np.column_stack([q, e[2] + dz]), ui, True); holes.append(ui); put(p, u, True)
        for g in gs[:-2] if S.age and HD[0] > 1 else gs: p = front(lidxy(T, g) * fl); put(p, proj(p), True)
    mw, f_ = S.mw, S.full; xs = np.linspace(-1, 1, 21); xs = np.sign(xs) * np.abs(xs) ** 0.88 * mw; qz = np.clip(1 - (xs / mw) ** 2, 0, 1)
    bow = 0.0080 * f_ * qz ** 0.75 * (1 - 0.22 * gauss(xs, 0, 0.0036)); low = -0.0104 * f_ * qz ** 0.75
    e_ = np.minimum(1, qz * 4)
    for h, sl in ((0 * xs, slice(None)), (0.0011 * e_, slice(1, -1)), (-0.0011 * e_, slice(1, -1))) + tuple((h * k, slice(2, -2)) for k in (0.42, 0.72, 1.0, 1.3) for h in (bow, low)):
        p = front(np.column_stack([xs, S.mline(xs) + h])[sl]); fl = p.copy()
        if np.abs(h).max() < 0.0012: b_, l_ = (front(np.column_stack([xs, S.mline(xs) + q * 0.42])[sl]) for q in (bow, low)); fl[:, 2] = np.maximum(p[:, 2], (b_[:, 2] * 0.45 + l_[:, 2] * 0.55))   # the groove is laid out as if it were filled, or its rows would cross
        put(p, proj(fl), False)
    a = np.linspace(0, 2 * math.pi, 34, endpoint=False); xy = np.column_stack([np.cos(a) * mw * 1.13, S.my + 0.003 * S.smile + np.sin(a) * 0.0185 * (0.6 + 0.4 * f_)]); p = front(xy); put(p, proj(p), True)
    for K, w_, _, _, _ in S.lines:   # a row along each line and one on either side
        d = np.gradient(K, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nx = np.column_stack([-d[:, 1], d[:, 0]])
        for k in (0, 1.35, -1.35):
            q = K + nx * w_ * k
            for q_, c_ in (((np.vstack([(q * V([-1.0, 1]))[:0:-1], q]), 1),) if K[0, 0] == 0 else ((q, 1), (q * V([-1.0, 1]), 1))): p = front(q_); put(p, proj(p), False)
    P0 = np.concatenate(uv); have = np.array(P0)

    def space(u):
        th = np.hypot(u[:, 0], u[:, 1]); nz = np.hypot(u[:, 0] / 0.27, (u[:, 1] + 0.10) / 0.27) < 1; fc = np.hypot(u[:, 0] / 0.85, (u[:, 1] + 0.1) / 1.0) < 1
        r = np.where(nz, 0.030, np.where(fc, 0.062, 0.095)); r = np.where(th > 1.15, 0.095 + (th - 1.15) * 0.10, r); return r / dens * (1.0 if HD[0] > 1 else 1.18)
    cand = []
    for q in (0.022, 0.04, 0.07, 0.13):
        g = np.arange(0, 2.7, q); X, Y = np.meshgrid(g, np.concatenate([-g[:0:-1], g])); X = X + (np.round(Y / q).astype(int) % 2) * q / 2 * (X > 0); k = np.column_stack([X.ravel(), Y.ravel()])
        lim = {0.022: 0.42, 0.04: 1.0, 0.07: 1.7, 0.13: 9}[q]; cand.append(k[np.hypot(*k.T) < lim])
    cand = np.concatenate(cand); cand = cand[np.hypot(*cand.T) < 2.62]; sp = space(cand); order = np.argsort(np.hypot(cand[:, 0], cand[:, 1] + 0.10)); G = np.zeros((6000, 2)) + 99; G[:len(have)] = have; m = len(have)
    for i in order:
        x, y = cand[i]
        if 0 < x < sp[i] * 0.45 or ((G[:m] - cand[i]) ** 2).sum(1).min() < sp[i] ** 2 * 0.72: continue
        G[m] = (x, y); m += 1
        if x > 0: G[m] = (-x, y); m += 1
    a = np.linspace(0, 2 * math.pi, 24, endpoint=False); fill = np.vstack([G[len(P0):m], np.column_stack([np.sin(a), np.cos(a)]) * 2.75])
    ray = lambda u: (lambda th: np.stack([np.sinc(th / math.pi) * u[:, 0], np.sinc(th / math.pi) * u[:, 1], np.cos(th)], 1))(np.hypot(*u.T))
    out = lambda u: root(f, np.tile(org, (len(u), 1)), ray(u), 0.24)
    put(out(fill), fill); P_, U_ = np.concatenate(pts), np.concatenate(uv)
    vo, _, fo, ov, _, _ = delaunay_2d_cdt([Vector(x) for x in U_], loops, [], 0, 1e-7); mp = [o[0] if o else -1 for o in ov]
    for i, o in enumerate(ov):
        if not o: u = np.array([vo[i][:]]); mp[i] = len(P_); P_ = np.vstack([P_, out(u)]); U_ = np.vstack([U_, u])
    tri = np.array([[mp[i] for i in t] for t in fo]); cen = U_[tri].mean(1)

    def inside(c_, poly):
        x, y = c_.T; r = np.zeros(len(c_), bool); j = len(poly) - 1
        for i in range(len(poly)): (xi, yi), (xj, yj) = poly[i], poly[j]; r ^= ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi); j = i
        return r
    for h in holes: tri = tri[~inside(cen, h)]; cen = U_[tri].mean(1)
    outer = np.arange(n0 - 24, n0); back = len(P_); v = np.vstack([P_, root(f, org[None], V([[0, 0, -1.0]]), 0.24)]); tri = np.vstack([tri, [(outer[i], back, outer[(i + 1) % 24]) for i in range(24)]])
    fn = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]); uw = np.vstack([U_, [[0, 0]]]); e1, e2 = uw[tri[:, 1]] - uw[tri[:, 0]], uw[tri[:, 2]] - uw[tri[:, 0]]; bad = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0] < 0; k = np.arange(len(tri)) >= len(tri) - 24; bad = np.where(k, (fn * (v[tri].mean(1) - org)).sum(1) < 0, bad); tri[bad] = tri[bad][:, ::-1]
    grad = lambda p, h=0.0009: (lambda g: g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9))(np.stack([f(p + d) - f(p - d) for d in np.eye(3) * h], 1))
    nn = grad(v); rim = np.zeros(len(v), bool)
    for b in inner: rim[b:b + nt] = True; q = v[b:b + nt] - v[b:b + nt].mean(0); nn[b:b + nt] = nn[b + nt:b + 2 * nt] * 0.6 - q / np.linalg.norm(q, axis=1, keepdims=True) * 0.6
    nn /= np.linalg.norm(nn, axis=1, keepdims=True)

    # ---- paint: clean skin, warmth where blood is near, and nothing that reads as dirt
    x, y, z = v.T; ax = np.abs(x); fr = ss(0.02, 0.045, z); sk = hexc(skin); g, b, a = S.lid(x, y); ny = S.ny
    mix = lambda c_, k, t: c_ * (1 - t[:, None]) + (hexc(k) if isinstance(k, str) else k) * t[:, None]
    col = np.tile(sk, (len(v), 1)); red = sk * V([1.02, 0.74, 0.72]) + V([0.05, 0, 0.012]); lite = np.clip(sk * V([1.10, 1.09, 1.05]) + 0.015, 0, 1)
    col = mix(col, red, np.clip((0.26 * gauss(ax, 0.046, 0.017) * gauss(y, -0.0190, 0.0130) + 0.26 * gauss(ax, 0, 0.0125) * gauss(y, ny - 0.001, 0.0095) + 0.16 * gauss(y, -0.098, 0.012) * gauss(ax, 0, 0.018)) * blush * fr, 0, 1))
    col = mix(col, lite, (0.55 * gauss(ax, 0.040, 0.013) * gauss(y, -0.0095, 0.0065) + 0.6 * gauss(ax, 0, 0.0042) * gauss(y, ny + 0.017, 0.017) + 0.35 * gauss(ax, 0, 0.026) * gauss(y, 0.052, 0.016) + 0.3 * gauss(ax, 0, 0.012) * gauss(y, -0.093, 0.006)) * fr)
    deep_ = sk * V([0.72, 0.56, 0.52])
    col = mix(col, deep_, np.clip(0.42 * gauss(g, 0.0066, 0.0024) * ss(0.0005, 0.004, b) + 0.08 * gauss(g, 0.004, 0.005) * ss(-0.001, -0.004, b) + 0.22 * gauss(ax, 0.0155, 0.0055) * gauss(y, S.ey + 0.006, 0.010), 0, 1) * fr)
    if shadow: col = mix(col, shadow, 0.62 * np.exp(-np.maximum(g, 0) / 0.0052) * ss(-0.001, 0.003, b) * fr)
    if liner: col = mix(col, lash, np.clip(liner * gauss(g, 0.0006, 0.0014) * ss(-0.003, 0.002, b), 0, 1) * fr)
    no = gauss(ax, 0.0072 * S.nose * S.wing, 0.0034 * S.nose) * gauss(y, ny - 0.0118 + S.tipup * 0.6, 0.0024) * ss(0.078, 0.088, z); col = mix(col, deep_ * 0.42, np.clip(no * 0.8, 0, 0.62))
    col = mix(col, deep_, 0.10 * gauss(y, ny - 0.0150, 0.0032) * gauss(ax, 0, 0.012) * fr + 0.22 * gauss(ax, 0.0192 * S.nose * S.wing, 0.0028) * gauss(y, ny - 0.004, 0.007) * fr)
    for K, w_, _, _, dk_ in S.lines: e_, t_, _ = along(np.column_stack([ax, y]), K); col = mix(col, sk * V([0.70, 0.50, 0.46]), np.clip(dk_ * gauss(e_, 0, w_ * 0.95) * ss(1.0, 0.65, t_) * (1 if K[0, 0] == 0 else ss(0, 0.18, t_)), 0, 0.6) * fr)
    yy = y - S.mline(x); q = np.clip(1 - (x / mw) ** 2, 0, 1); up, lo = 0.0084 * f_ * q ** 0.75 * (1 - 0.22 * gauss(x, 0, 0.0036)) + 1e-5, 0.0108 * f_ * q ** 0.75 + 1e-5
    lm = np.where(yy > 0, ss(1.16, 0.9, yy / up), ss(1.14, 0.86, -yy / lo)) * (ax < mw) * fr * (q > 0.02)
    lc = hexc(lips) * np.where(yy > 0, 0.93, 1.05)[:, None] * (1 + 0.14 * gauss(yy, -0.0056 * f_, 0.0022) * gauss(x, 0.003, 0.009))[:, None]; col = col * (1 - lipk * lm[:, None]) + lc * lipk * lm[:, None]
    col = mix(col, deep_ * 0.42, np.clip(0.95 * gauss(yy, 0, 0.0009 + 0.0011 * S.open_) * ss(1.06, 0.9, ax / mw), 0, 0.95) * fr)
    if teeth: tm = ss(0.0, 0.0007, yy + 0.0012) * ss(0.0036, 0.0026, yy + 0.0010) * ss(0.86, 0.74, ax / mw) * fr; col = mix(col, "#efe8db", tm)
    if stubble: t = ss(-0.030, -0.052, y + 0.25 * np.maximum(0, ax - 0.03)) * ss(-0.03, 0.02, z) * (1 - lm) * 0.42; t = np.maximum(t, 0.36 * gauss(y, S.my + 0.0125, 0.0055) * ss(0.030, 0.022, ax) * fr); col = mix(col, stubble, t)
    if soot: t = soot * np.clip(0.8 * gauss(y - 0.35 * x + 0.02, 0.0, 0.007) * gauss(x, 0.05, 0.016), 0, 0.7) * fr; col = mix(col, "#3a2a22", t)
    if hair: t = ss(-0.004, 0.004, y - hairline + np.maximum(0, 0.05 - z) * 0.98 - np.maximum(0, ax - 0.045) * 0.25); col = mix(col, hexc(hair) * 0.9, t)
    if roots:   # skin that darkens softly under the hair before the hair begins
        rl, rc = roots; an = np.arctan2(x, z + 0.012); t = ss(-0.0100, 0.0050, y - rl(an) + 0.004 * (vnoise(v, 60, 5) - 0.5)); col = mix(col, hexc(rc) * 0.8 + sk * 0.2, 0.86 * t)
    for bb in inner: upl = np.sin(T) > -0.05; col[bb:bb + nt] = np.where(upl[:, None], hexc(lash), sk * V([0.86, 0.60, 0.56])); col[bb + nt:bb + 2 * nt] = np.where(upl[:, None], hexc(lash) * 0.6 + sk * 0.25, sk * V([0.86, 0.66, 0.62]))
    qm = v[tri].mean(1); lipf = (qm[:, 2] > 0.04) & (np.abs(qm[:, 0]) < 0.040) & (np.abs(qm[:, 1] - S.my) < 0.020)   # nothing between the lips may be dropped as unseen
    for f_k in ((True, False) if HD[0] > 1 else (False,)):
        t_ = tri[lipf == f_k] if HD[0] > 1 else tri; ch.add(W(v), t_, lambda _: np.clip(col, 0, 1), "head", rough=lambda _: 0.56 - 0.20 * lm - 0.07 * gauss(ax, 0, 0.012) * fr - 0.05 * gauss(ax, 0.042, 0.015) * gauss(y, -0.013, 0.01), emis=0.0, crease=180, kind="skin"); q_ = ch.parts[-1]; q_["n"] = nn; q_["fine"] = True; u_ = np.unique(t_); mp_ = -np.ones(len(v), int); mp_[u_] = np.arange(len(u_)); q_["f"] = mp_[t_]
        for k_ in "vcmWn": q_[k_] = q_[k_][u_]
        if f_k: q_["keep"] = True
    F.P = lambda x, y, z: W(V([x, y, z])); F.W = W; F.front, F.hc, F.eyeR = front, c, eye
    F.at = lambda x, y, up=0.0: W(front([[x, y]])[0] + V([0, 0, up])); F.on = lambda dx, dy, dz, up=0.0: W((lambda d: root(f, org[None], d[None], 0.24)[0] + d * up)(V([dx, dy, dz], float) / np.linalg.norm([dx, dy, dz]))); F.skin = lambda p: W(root(f, np.tile(org, (len(p), 1)), (lambda d: d / np.linalg.norm(d, axis=1, keepdims=True))(np.asarray(p, float) - org), 0.24)); F.nrm = grad

    # ---- eyes: a smooth cap. The shader draws the iris from where each point sits on the ball (kind "eye")
    for sg in (1, -1):
        R = np.array([0, 0.2, 0.42, 0.62, 0.82, 1.02, 1.2]); n = 16; A = np.linspace(0, 2 * math.pi, n, endpoint=False); gx, gy = gaze; M = rotm(-gy * 57.3, gx * 57.3, 0)
        D = np.vstack([[0, 0, 1.0]] + [[math.sin(r) * math.sin(q), math.sin(r) * math.cos(q), math.cos(r)] for r in R[1:] for q in A]); vv = (D * (1 + 0.03 * np.maximum(0, D[:, 2:] - 0.9) / 0.1)) @ M.T * eye + e0 * V([sg, 1, 1])
        ff = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [t for k in range(len(R) - 2) for i in range(n) for a_, b_ in [(1 + k * n + i, 1 + k * n + (i + 1) % n)] for t in ((a_, a_ + n, b_ + n), (a_, b_ + n, b_))]
        ch.add(W(vv), [t[::-1] for t in ff], iris, "head", rough=lambda _: 0.5 + 0.5 * D[:, 0], metal=lambda _: 0.5 + 0.5 * D[:, 1], crease=180, kind="eye"); ch.parts[-1]["n"] = D @ M.T; ch.parts[-1]["fine"] = True
        # lashes: one dark band along the upper lid, longer to the outside
        t = np.linspace(0.02, math.pi - 0.30, 15); k = np.linspace(0, 1, 15); xy = lidxy(t, -0.0004) * V([sg, 1.0]); r0 = front(xy); L = (0.0016 + 0.0024 * lashw * ss(0.75, 0.05, k)) * ss(1.0, 0.86, k); o_ = np.column_stack([np.cos(t) * 0.75 * sg, 0.55 * np.sin(t) + 0.45, 0.62 + 0 * t]); o_ /= np.linalg.norm(o_, axis=1, keepdims=True)
        r1 = r0 + o_ * L[:, None]; r0 = r0 - V([0, 0.0004, 0.0004]); r1[0] += V([sg * (0.0010 + 0.0030 * flick), 0.0004 + 0.0016 * flick, 0]); mid = (r0 + r1) / 2 + V([0, 0.0003, 0.0004])
        sheet(ch, W(np.array([r0, mid, r1]).reshape(-1, 3)).reshape(3, 15, 3), lash, "head", thick=0.0005, wear=0, kind="hair", rough=0.6, crease=180, ref=W(V([sg * e0[0], e0[1], 0]))); ch.parts[-1]["fine"] = True
        t = np.linspace(-0.12, -1.7, 9); xy = lidxy(t, 0.0002) * V([sg, 1.0]); p = front(xy) + V([0, 0, 0.0002]); pipe(ch, W(p), [0.0006 * s, 0.0008 * s * lashw, 0.0002 * s], np.array(hexc(lash)) * 0.7 + sk * 0.2, "head", seg=4, n=9, kind="hair", rough=0.7)
    # ---- brows: hair laid on the skin, thin at both ends
    if brows:
        ib, mb, ob = bshape
        for sg in (1, -1):
            up_ = S.uneven * (1 if sg > 0 else -0.35); K = V([0, S.by]) + curve([(0.0120, 0.0248 + ib + up_ * 0.3), (0.0250, 0.0284 + mb + up_), (0.0395, 0.0304 + mb * 0.8 + ob * 0.3 + up_), (0.0525, 0.0240 + ob + up_ * 0.6)], 17); u = np.linspace(0, 1, 17); wd = 0.0031 * bw * np.interp(u, [0, 0.10, 0.45, 0.75, 1], [0.70, 1.0, 0.90, 0.55, 0.12]); d = np.gradient(K, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nx = np.column_stack([-d[:, 1], d[:, 0]]); rows = []; B = np.array(hexc(brows)); cc = []
            for j, (o_, lift, t_) in enumerate(((-1.0, 0.0001, 0.45), (-0.62, 0.0008, 0.95), (0.0, 0.0013, 1.05), (0.62, 0.0009, 0.92), (1.0, 0.0001, 0.42))):
                xy = (K + nx * (wd * o_)[:, None]) * V([sg, 1.0]); rows.append(front(xy) + V([0, 0, lift])); e_ = np.minimum(1, np.minimum(u * 7 + 0.35, (1 - u) * 5 + 0.45)); cc.append((B * t_ + sk * (1 - min(1, t_)))[None] * e_[:, None] + sk[None] * (1 - e_[:, None]) * 0.8)
            sheet(ch, W(np.array(rows).reshape(-1, 3)).reshape(5, 17, 3), np.clip(np.array(cc), 0, 1), "head", wear=0, kind="hair", rough=0.7, crease=180, ref=W(org)); ch.parts[-1]["fine"] = True
    if freckles:
        rng = np.random.default_rng(7); k = int(60 * freckles); X = np.clip(rng.normal(0, 0.030, k * 3), -0.056, 0.056); Y = -0.0165 + rng.normal(0, 0.0075, k * 3) + 0.0055 * np.exp(-(X / 0.012) ** 2); ok = (np.abs(X) > 0.007) | (Y > ny + 0.006); q = front(np.column_stack([X, Y])[ok][:k]); m_ = len(q); nq = grad(q); a_ = np.linspace(0, 2 * math.pi, 5, endpoint=False)
        for i in range(m_):
            t1 = np.cross([0, 1, 0.1], nq[i]); t1 /= np.linalg.norm(t1); t2 = np.cross(nq[i], t1); r_ = 0.00040 + 0.00045 * rng.random(); vv = q[i] + nq[i] * 0.00022 + r_ * (np.cos(a_)[:, None] * t1 + np.sin(a_)[:, None] * t2); ch.add(W(vv), [(0, 1, 2), (0, 2, 3), (0, 3, 4)], sk * V([0.88, 0.74, 0.67]), "head", rough=0.6, crease=180, kind="skin"); ch.parts[-1]["n"] = np.tile(nq[i], (5, 1)); ch.parts[-1]["fine"] = ch.parts[-1]["keep"] = True
    for q in scars:
        p = front(curve(q, 8)) + V([0, 0, 0.0001]); pipe(ch, W(p), [0.0003 * s, 0.0009 * s, 0.0010 * s, 0.0008 * s, 0.0003 * s], np.clip(sk * V([1.10, 0.96, 0.94]) + 0.03, 0, 1), "head", seg=4, n=8, kind="skin", rough=0.45, caps=(False, False))
    if ears: ear(ch, S, W, sk)
    a, bb = W(V([0, -0.036, -0.026])), ch.J[3] + V([0, -0.05, -0.004]); m, n = (9, 32) if HD[0] > 1 else (6, 20); T = np.linspace(0, 2 * math.pi, n, endpoint=False); G = []; C = []; at_ = np.abs((T + math.pi) % (2 * math.pi) - math.pi); r = neck * s
    for i in range(m):   # the throat: two cords that run down to the collarbones, a knot in front, looser with age
        t = i / (m - 1); o = a + (bb - a) * t + V([0, 0, -0.016 * t * (1 - t)]); rx, rz = np.interp(t, [0, 0.45, 1], [0.0455, 0.0415, 0.0560]) * r, np.interp(t, [0, 0.45, 1], [0.0490, 0.0440, 0.0500]) * r
        k = 0.0022 * gauss(at_, 1.25 - 0.75 * t, 0.20) - 0.0012 * gauss(at_, 0.85 - 0.5 * t, 0.22) + 0.0055 * adam * gauss(at_, 0, 0.20) * gauss(t, 0.46, 0.10) + loose * (0.0085 * gauss(at_, 0, 0.42) * gauss(t, 0.22, 0.24) + 0.0024 * np.cos(at_ * 9) * gauss(at_, 0.1, 0.5) * ss(0.05, 0.3, t))
        G.append(o + np.column_stack([np.sin(T) * (rx + k * s), 0 * T, np.cos(T) * (rz + k * s)])); C.append(np.clip(sk * V([0.96, 0.93, 0.92]) * (1 - 0.10 * loose * gauss(np.cos(at_ * 9), -1, 0.6) * gauss(at_, 0.1, 0.5))[:, None], 0, 1))
    sheet(ch, np.array(G), np.array(C), (3, 4), closed=True, wear=0, kind="skin", rough=0.56, crease=180, hd=1, ref=(a + bb) / 2)
    return F


def ear(ch, S, W, sk):
    """a shell: broad at the top, a rolled rim that runs round the back, a fold inside it, a bowl low and forward, and a soft lobe"""
    n = 28; T = np.linspace(0, 2 * math.pi, n, endpoint=False); ct, st = np.cos(T), np.sin(T); dk = sk * V([0.74, 0.54, 0.50])
    out_ = 1 + 0.16 * ct - 0.10 * gauss(ct, -1, 0.35); wide = 1 + 0.26 * ct - 0.10 * np.maximum(0, -st) * (ct > -0.3); lobe = gauss(ct, -1, 0.42)
    for sg in (1, -1):
        o = V([sg * 0.0738 * S.w * (0.4 + 0.6 * S.cheekw), -0.003 - 0.016 * (S.earsize - 1), -0.009]); R = rotm(-9, sg * 20, sg * -5); rows = []; cc = []
        #        size, how far out, how dark, how far its middle slides toward the bowl
        for r, h, k, sl in ((0.52, -0.016, 0.1, 0.2), (0.86, -0.006, 0.05, 0), (1.0, 0.0012, 0.0, 0), (0.985, 0.0056, 0.0, 0), (0.90, 0.0074, 0.0, 0), (0.80, 0.0058, 0.16, 0.06), (0.72, 0.0032, 0.40, 0.16), (0.62, 0.0042, 0.14, 0.32), (0.50, 0.0040, 0.10, 0.52), (0.38, 0.0008, 0.42, 0.74), (0.24, -0.0026, 0.66, 0.92), (0.10, -0.0038, 0.72, 1.0)):
            y = ct * 0.0248 * out_ * r - 0.0050 * sl; z = -st * 0.0150 * wide * r + 0.0036 * sl; hh = h * (1 - 0.55 * lobe * (r > 0.45)) + 0.0022 * lobe * (r < 0.85) * (r > 0.45); rim_ = (r > 0.7) * ss(-0.2, 0.5, st) ; hh = hh + 0.0016 * rim_ * (h > 0)
            rows.append(np.stack([sg * hh, y, z], 1) * S.earsize @ R.T + o); kk = k * (1 - lobe * 0.8); cc.append(sk[None] * (1 - kk[:, None]) + dk[None] * kk[:, None])
        m = len(rows); G = W(np.array(rows).reshape(-1, 3)).reshape(m, n, 3); sheet(ch, G, np.clip(np.array(cc) * V([1.0, 0.95, 0.94]), 0, 1), "head", closed=True, caps=(False, True), wear=0, kind="skin", rough=0.55, crease=180, ref=W(o - V([sg * 0.03, 0, 0])))


def grin(ch, F, w=0.86, drop=0.0068, tooth="#f6f1e6", side=0.0, dark=0.35):
    """a clean row of upper teeth between the lips. side: how far it slides to one corner"""
    W, mw = F.W, F.form.mw * w; xs = np.linspace(-1, 1, 17); q = 1 - np.abs(xs) ** 2.6; ml = lambda x: float(F.form.mline(np.array([x]))[0]); R = []; x_ = xs * mw + side
    for t, up in ((0, 0.0002), (0.14, 0.0011), (0.5, 0.0014), (0.86, 0.0011), (1, 0.0002)): R.append(F.front([(x, ml(x) + 0.0018 * k - t * drop * k) for x, k in zip(x_, q)]) + V([0, 0, up]))
    C = np.tile(V(hexc(tooth), float), (5, 17, 1)); C[0] *= 0.45; C[4] = hexc("#6a2a28"); C *= (1 - dark * np.abs(xs) ** 3)[None, :, None]; sheet(ch, W(np.array(R).reshape(-1, 3)).reshape(5, 17, 3), C, "head", wear=0, rough=0.22, crease=180, ref=W(V([0, -0.06, 0])), kind="plain" if HD[0] > 1 else "hair"); ch.parts[-1]["keep"] = ch.parts[-1]["fine"] = True
