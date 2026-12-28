"""Bosses, the marked one and the dog."""
from cast import *  # noqa
from cast import BUILD, person  # noqa

GLOW = "#6ee01c"   # deeper than SICK, so big glowing areas keep their color
FLAME = "#ffb03c"
TAU = 2 * math.pi


# ------------------------------------------------------------------ set piece helpers
def lerp(a, b, t): return a * (1 - t) + b * t


def mix_(c, col, t):
    """lay a color over vertex colors, t per vertex"""
    t = np.clip(t, 0, 1)[:, None]
    return c * (1 - t) + (hexc(col) if isinstance(col, str) else col) * t


def cloth(col, lo=None, y0=0.0, y1=0.6, amt=0.7, var=0.16, f=5, seed=3, streak=0.12):
    """dyed cloth: soft mottling, streaks that run down, mud from the hem up"""
    a = hexc(col)

    def g(v):
        n = vnoise(v, f, seed); s = vnoise(v * V([1, 0.18, 1]), 22, seed + 5)
        c = a * (1 - var - streak + 2 * var * n + 2 * streak * s)[:, None]
        return mix_(c, lo, amt * ss(y1, y0, v[:, 1] + (n - 0.5) * 0.3 * (y1 - y0))) if lo else c
    return g


def steel(col, rust="#8a4a26", amt=0.8, f=11, seed=2, th=0.55):
    a = hexc(col)

    def g(v):
        n = vnoise(v, f, seed) * 0.65 + vnoise(v, f * 3.1, seed + 3) * 0.35
        return mix_(a * (0.78 + 0.44 * vnoise(v, f * 2, seed + 7))[:, None], rust, amt * ss(th, th + 0.12, n))
    return g


def wood(col, seed=4, ax=1):
    s = V([30, 30, 30.0]); s[ax] = 3
    return lambda v: hexc(col) * (0.68 + 0.6 * vnoise(v * s, 1, seed))[:, None]


def vnorm(p):
    v, f = p["v"], p["f"]
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n = np.zeros_like(v)
    for k in range(3): np.add.at(n, f[:, k], fn)
    return n / np.maximum(1e-9, np.linalg.norm(n, axis=1))[:, None]


def edges(c, lo=0.5, hi=0.45, a=0, b=None):
    """the painter's pass: hollows darker, ridges and worn edges lighter"""
    for p in c.parts[a:b]:
        if p.get("raw"): continue
        v, f = p["v"], p["f"]
        # corners that sit on the same point count as one
        _, u = np.unique(np.round(v, 5), axis=0, return_inverse=True); u = u.reshape(-1); m = u.max() + 1
        P = np.zeros((m, 3)); P[u] = v
        S = np.zeros((m, 3)); L = np.zeros(m); N = np.zeros(m); nr = np.zeros((m, 3)); np.add.at(nr, u, vnorm(p))
        nr /= np.maximum(1e-9, np.linalg.norm(nr, axis=1))[:, None]
        for i, j in ((0, 1), (1, 2), (2, 0), (1, 0), (2, 1), (0, 2)):
            x, y = u[f[:, i]], u[f[:, j]]
            np.add.at(S, x, P[y]); np.add.at(L, x, np.linalg.norm(P[y] - P[x], axis=1)); np.add.at(N, x, 1)
        ok = N > 0; h = np.zeros(m)
        h[ok] = (((S[ok] / N[ok][:, None]) - P[ok]) * nr[ok]).sum(1) / np.maximum(L[ok] / N[ok], 1e-6)
        h = np.clip(h * 2.2, -1, 1)[u] * (1 - np.clip(p["m"][:, 2], 0, 1))
        g = .35 if p['cr'] >= 100 else 1
        k = 1 - lo * g * np.maximum(h, 0) + hi * g * np.maximum(-h, 0)
        p["c"] = np.clip(p["c"] * k[:, None], 0, 1)


def spill(c, at, r, col, s=0.6, skip=(), a=0, b=None):
    """light baked from a glowing thing onto what is near and faces it"""
    at = V(at, float)
    for p in c.parts[a:b]:
        if p.get("raw"): continue
        d = at - p["v"]; l = np.linalg.norm(d, axis=1)
        if l.min() > r: continue
        w = s * np.clip(1 - l / r, 0, 1) ** 1.6 * np.clip(0.15 + (vnorm(p) * d).sum(1) / np.maximum(l, 1e-6), 0, 1)
        w *= p["m"][:, 2] < 0.3
        alb = p["c"].mean(1, keepdims=True) * 0.75 + 0.3
        p["c"] = p["c"] * (1 - w[:, None]) + np.clip(hexc(col) * alb * 1.5, 0, 1) * w[:, None]
        p["m"] = p["m"].copy(); p["m"][:, 2] = np.maximum(p["m"][:, 2], w * 0.7)


def raw(c, n=1):
    for p in c.parts[-n:]: p["raw"] = True


class Surf:
    """asks a finished part where its surface is, to lay trim, pockets and stitches on it"""
    def __init__(s, *parts, ctr=(0, 0)):
        vs, fs, b = [], [], 0
        for p in parts: vs.append(p["v"]); fs.append(p["f"] + b); b += len(p["v"])
        s.v = np.concatenate(vs); f = np.concatenate(fs)
        s.t = BVHTree.FromPolygons([tuple(x) for x in s.v], [tuple(int(i) for i in t) for t in f]); s.ctr = ctr

    def at(s, a, y, lift=0.0, slope=0.0):
        """angle about the body (0 is front, positive to its left) and height"""
        d = Vector((math.sin(a), slope, math.cos(a))).normalized()
        h = s.t.ray_cast(Vector((s.ctr[0], y, s.ctr[1])) + d * 3, -d)
        if h[0] is None: return V([s.ctr[0], y, s.ctr[1]]), V(d[:])
        n = h[1] if h[1].dot(d) > 0 else -h[1]
        return V(h[0][:]) + V(n[:]) * lift, V(n[:])

    def ray(s, o, d, lift=0.0):
        d = Vector(d).normalized(); h = s.t.ray_cast(Vector(o), d)
        if h[0] is None: return V(o, float), -V(d[:])
        n = h[1] if h[1].dot(d) < 0 else -h[1]
        return V(h[0][:]) + V(n[:]) * lift, V(n[:])


def sheet(c, P, col, bind, th=0.012, back=True, out=None, **kw):
    """a grid of points made into cloth, leather or plate with thickness"""
    P = np.asarray(P, float); a, b = P.shape[:2]; kw.setdefault("crease", 50); kw.setdefault("kind", "cloth")
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); n /= np.maximum(1e-9, np.linalg.norm(n, axis=2))[..., None]
    flip = (n * (P - V(out, float))).sum() < 0 if out is not None else False
    if flip: n = -n
    v = np.concatenate([P.reshape(-1, 3), (P - n * th).reshape(-1, 3)]); I = lambda i, j: i * b + j; o = a * b; F = []
    for i in range(a - 1):
        for j in range(b - 1):
            q = (I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1)); F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
            if back is True or (back == 'rim' and (i in (0, a - 2) or j == b - 2)): F += [(o + q[0], o + q[2], o + q[1]), (o + q[0], o + q[3], o + q[2])]
    if back == "none": F = np.array(F); return c.add(P.reshape(-1, 3), F[:, ::-1] if flip else F, col, bind, **kw)
    rim = [I(i, 0) for i in range(a)] + [I(a - 1, j) for j in range(1, b)] + [I(i, b - 1) for i in range(a - 2, -1, -1)] + [I(0, j) for j in range(b - 2, 0, -1)]
    for i in range(len(rim)):
        x, y = rim[i], rim[(i + 1) % len(rim)]; F += [(x, o + x, o + y), (x, o + y, y)]
    F = np.array(F)
    if flip: F = F[:, ::-1]
    return c.add(v, F, col, bind, **kw)


def patch(c, S, a0, a1, y0, y1, col, bind, na=5, ny=4, lift=0.008, th=0.02, shape=None, **kw):
    """cloth laid on a surface between two angles and two heights, y0 on top. shape(u, v) moves a point (angle, height)"""
    P = np.zeros((na, ny, 3))
    for i in range(na):
        for j in range(ny):
            u, v = i / (na - 1), j / (ny - 1); a, y = lerp(a0, a1, u), lerp(y0, y1, v)
            if shape: da, dy = shape(u, v); a += da; y += dy
            P[i, j] = S.at(a, y, lift)[0]
    return sheet(c, P, col, bind, th, False, out=[S.ctr[0], (y0 + y1) / 2, S.ctr[1]], **kw)


def stitches(c, pts, col, bind, w=0.005, l=0.55, seg=3, **kw):
    """a row of short raised stitches along points"""
    for i in range(len(pts) - 1):
        a, b = V(pts[i]), V(pts[i + 1])
        c.tube([a, a + (b - a) * l], [w, w], col, bind, seg=seg, cap=(False, False), kind="plain", **kw)


def shell(c, R, col, bind, cap=False, flip=False, **kw):
    """closed rings of points (n, seg, 3), first to last, skinned over. cap closes the last"""
    R = np.asarray(R, float); n, m = R.shape[:2]; v = R.reshape(-1, 3); F = []
    for i in range(n - 1):
        for j in range(m): a, b = i * m + j, i * m + (j + 1) % m; F += [(a, a + m, b + m), (a, b + m, b)]
    k = len(F); mid = R.mean(1); ce = np.repeat((mid[:-1] + mid[1:]) / 2, 2 * m, 0)
    if cap: v = np.vstack([v, R[-1].mean(0)]); F += [(len(v) - 1, (n - 1) * m + (j + 1) % m, (n - 1) * m + j) for j in range(m)]
    F = np.array(F); f = F[:k]; no = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if (((v[f].mean(1) - ce) * no).sum() < 0) != flip: F = F[:, ::-1]
    return c.add(v, F, col, bind, **kw)


def rope(c, pts, r, col, bind, seg=6, **kw):
    """laid cord: light and dark strands wind round it"""
    a = hexc(col); n = len(pts)
    def g(v): i = np.arange(len(v)); return a * (np.where((i // seg + i % seg) % 3 == 0, .4, 1.08) * (.85 + .3 * vnoise(v, 40, 2)))[:, None]
    c.tube(pts, [r * (1.08 if i % 2 else .94) for i in range(n)], g, bind, seg=seg, kind="cloth", crease=80, **kw)


def studs(c, pts, r, col, bind, seg=5, **kw):
    """domed rivets or buttons: (point, normal) pairs"""
    kw = dict(rough=0.35, metal=0.7, kind="metal", crease=60) | kw
    for p, n in pts:
        n = V(n, float); n /= np.linalg.norm(n); x = np.cross(n, V([0, 1, 0]) if abs(n[1]) < .9 else V([1, 0, 0])); x /= np.linalg.norm(x); y = np.cross(n, x)
        T = np.arange(seg) * TAU / seg; ring = lambda q, h: V(p) + (np.cos(T)[:, None] * x + np.sin(T)[:, None] * y) * q * r + n * h * r
        v = np.vstack([ring(1, -0.15), ring(0.8, 0.45), V(p) + n * r * 0.6]); F = []
        for i in range(seg):
            j = (i + 1) % seg; F += [(i, j, seg + j), (i, seg + j, seg + i), (seg + i, seg + j, 2 * seg)]
        c.add(v, F, col, bind, **kw)


def chainrun(c, pts, n, r, w, bind, col, seg=4, k=6):
    """links along a path"""
    pts = [V(p, float) for p in pts]; L = np.cumsum([0] + [np.linalg.norm(pts[i + 1] - pts[i]) for i in range(len(pts) - 1)]); st = L[-1] / n
    for i in range(n):
        t = st * (i + .5); j = min(len(pts) - 2, int(np.searchsorted(L, t, side="right") - 1)); d = pts[j + 1] - pts[j]; d /= np.linalg.norm(d); p = pts[j] + d * (t - L[j])
        sd = np.cross(d, V([1, 0, 0.1]) if i % 2 else V([0.1, 0.5, 1])); sd /= np.linalg.norm(sd)
        c.tube([p + d * math.sin(q) * st * 0.68 + sd * math.cos(q) * w for q in np.linspace(0, TAU, k + 1)], [r] * (k + 1), col, bind(j) if callable(bind) else bind, seg=seg, metal=0.65, rough=0.42, cap=(False, False), kind="metal")


def candle(c, p, r, h, bind, lit=True, drips=5, seg=8, flame=1.0, wax="#e8d9ae"):
    p = V(p, float); sd = p[0] * 9 + p[2] * 5
    def fo(t, u): return 1 + (0.28 * max(0, math.sin(drips * t + sd)) if u < .1 else 0.12 * max(0, math.sin(drips * t + sd)) if u < .6 else 0)
    c.loft([(p + V([0, -0.01, 0]), r * 1.55, r * 1.55), (p + V([0, h * .35, 0]), r * 1.12, r * 1.12), (p + V([0, h, 0]), r * 1.05, r * 1.05), (p + V([0, h * .93, 0]), r * .6, r * .6)], lambda v: hexc(wax) * (0.72 + 0.32 * ss(p[1], p[1] + h, v[:, 1]))[:, None], bind, seg=seg, fold=fo, cap=(False, True), crease=75, rough=0.35, kind="flesh", emis=(lambda v: 0.28 * ss(p[1] + h * .3, p[1] + h, v[:, 1])) if lit else 0.0)
    if lit:
        q = p + V([0, h, 0]); f = r * 2.6 * flame
        c.tube([q, q + V([0, f * .3, 0]), q + V([0, f * .62, 0.0]), q + V([r * .3, f * 1.25, 0])], [r * .22, r * .62, r * .5, r * .04], lambda v: lerp(hexc("#ffd873"), hexc("#ff8a24"), ss(q[1] + f * .4, q[1] + f * 1.2, v[:, 1])[:, None]), bind, seg=6, emis=1.0, crease=90)
        raw(c)
    else: c.tube([p + V([0, h, 0]), p + V([r * .2, h + r * .8, 0])], [r * .12, r * .1], "#1c1814", bind, seg=3)


def rblob(c, f, tris, col, bind, vox=0.016, smooth=1, keep=None, drop=None, **kw):
    """like Char.blob, but keep(v) in 0..1 says where polygons matter, and drop(centers) cuts away what is never seen"""
    v, q = nets(f, vox); q = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    if drop is not None:
        q = q[~drop(v[q].mean(1))]; u = np.unique(q); mp = -np.ones(len(v), int); mp[u] = np.arange(len(u)); v, q = v[u], mp[q]
    me = bl_mesh(v, q); o = bpy.data.objects.new("o", me); bpy.context.scene.collection.objects.link(o)
    if smooth: m = o.modifiers.new("s", "SMOOTH"); m.iterations = smooth; m.factor = 0.4
    if len(q) > tris:
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / len(q); m.use_collapse_triangulate = True
        if keep is not None:
            g = o.vertex_groups.new(name="k"); k = 1 - KW * np.clip(keep(v), 0, 1)
            for i in range(len(v)): g.add([i], float(k[i]), "REPLACE")
            m.vertex_group = "k"; m.vertex_group_factor = KEEPF; m.invert_vertex_group = KEEPI
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles()
    vv = np.array([x.co[:] for x in e.vertices]); ff = np.array([t.vertices[:] for t in e.loop_triangles])
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    return c.add(vv, ff, col, bind, **kw)


KEEPF, KEEPI, KW = 0.1, False, 0.5


def visage(c, hc, s, skin, bind, M=None, tris=1200, jaw=1.0, chin=0.0, nose=1.0, hook=0.0, cheek=1.0, hollow=1.0, brow=1.0, mouth=(0.03, 0.012, -0.066), lip=1.0, eyes=GLOW, er=0.0125, lid=1.0, slant=0.0, neck=None, dark="#2c3336", lips="#5a3a40", inner="#2a0f14", vein="#5b6a72", teeth=0, tcol="#d9cfa6", tl=1.0, vox=0.0052, socket=1.0, paint=None, wbind=None, emis=0.0, drop=None):
    """A boss's face, carved: brow, lids, cheekbones, hollows, nostrils, lips and teeth. mouth = half width, half height, height"""
    M = np.eye(3) if M is None else M; hc = V(hc, float); mw, mh, my = mouth
    P = lambda x, y, z: hc + M @ (V([x, y, z]) * s)
    zf = 0.088
    base = U(ell([0, 0.024, -0.012], [0.08, 0.094, 0.099]), ell([0, -0.05 + chin * .5, 0.018], [0.057 * jaw, 0.062 - chin * .5, 0.064]), k=0.045)
    base = U(base, ell([0, -0.1 + chin, 0.056], [0.024 * jaw, 0.02, 0.022]), k=0.03)
    base = U(base, ell([0.049, -0.014, 0.058], V([0.026, 0.013, 0.02]) * cheek, (0, 38, -12)), ell([0.045 * jaw, -0.08 + chin * .7, 0.012], [0.014, 0.02, 0.026]), k=0.02)
    base = U(base, cone([0.006, 0.032 - slant * .3, 0.09], [0.054, 0.036 + slant, 0.066], 0.011 * brow, 0.009 * brow), k=0.014)
    base = sub(base, ell([0.034, 0.008, 0.094], V([0.021, 0.0155, 0.018]) * socket), ell([0.066, -0.052, 0.056], V([0.016, 0.034, 0.026]) * (0.6 + .4 * hollow)), ell([0.093, 0.028, 0.038], [0.012, 0.024, 0.028]), k=0.02)
    n1 = V([0, -0.026 - hook, 0.106 + 0.013 * nose])
    base = U(base, cone([0, 0.026, 0.084], [0, 0.002, 0.097 + 0.007 * nose], 0.0075, 0.0095 + .001 * nose), k=0.01)
    base = U(base, cone([0, 0.002, 0.097 + 0.007 * nose], n1, 0.0095 + .001 * nose, 0.0095 * nose ** .5), ell([0.0105 * nose ** .5, -0.025 - hook * .3, 0.094 + .003 * nose], [0.0085, 0.0085, 0.014]), k=0.011)
    base = sub(base, ell([0.0085, -0.035 - hook * .4, 0.1 + .004 * nose], [0.0042, 0.005, 0.0065]), cone([0.027, -0.04, 0.094], [mw + 0.014, my, 0.083], 0.0015, 0.003), k=0.009)
    if mh > 0: # lips are a rolled rim round the opening
        k_ = 7; rim = [V([mw * 1.12 * math.sin(t), my + (mh * 1.15 + .003) * math.cos(t), zf + 0.012 - 0.35 * abs(mw * math.sin(t)) - 0.1 * (1 - math.cos(t)) * .1 - max(0, -math.cos(t)) * mh * .28]) for t in np.linspace(0, math.pi, k_)]
        base = U(base, *[cone(rim[i], rim[i + 1], .0062 * lip, .0062 * lip) for i in range(k_ - 1)], k=0.008)
        base = sub(base, ell([0, my, zf], [mw, mh, 0.036]), k=0.005)
    base = U(base, ell([0.086, 0.0, -0.006], [0.008, 0.026, 0.017], (0, 20, 0)), k=0.008)
    base = sub(base, ell([0.094, 0.002, 0.0], [0.005, 0.015, 0.009], (0, 20, 0)), k=0.006)

    def f(p):
        q = ((p - hc) @ M) / s; r = q.copy(); r[:, 0] = np.abs(r[:, 0]); d = base(r)
        d = d + 0.0011 * np.sin(q[:, 1] * 420 + np.abs(q[:, 0]) * 60) * ss(0.045, 0.06, q[:, 1]) * ss(.05, .08, q[:, 2])  # brow lines
        return d * s
    R = 0.15 * s; f.box = (hc - R, hc + R)
    if neck: # (from, radius): world point the neck grows out of
        nk = cone(neck[0], P(0, -0.05, -0.012), neck[1] * 1.1, 0.045 * s); f0 = f
        cords = [cone(V(neck[0]) + V([g * neck[1] * .45, 0.02, neck[1] * .85]), P(g * .05, -.055, -.005), .011 * s, .008 * s) for g in (1, -1)]
        nk = U(nk, *cords, k=.012 * s); f = U(f0, nk, k=0.022 * s)
        if mh > 0: f = sub(f, ell(P(0, my, zf), V([mw, mh, 0.03]) * s), k=0.004 * s)
    sk = hexc(skin); dk = hexc(dark)

    def col(v):
        q = ((v - hc) @ M) / s; x = np.abs(q[:, 0]); fr = ss(0.02, 0.05, q[:, 2])
        k = sk * (0.84 + 0.2 * vnoise(v, 14 / s, 7) + 0.12 * vnoise(v, 45 / s, 3))[:, None]
        E = lambda a, b, cx, cy: np.exp(-(((x - cx) / a) ** 2 + ((q[:, 1] - cy) / b) ** 2)) * fr
        k = lerp(k, dk, (0.7 * E(0.021, 0.017, 0.034, 0.007) * (socket > 0))[:, None])
        k = lerp(k, dk, (0.6 * hollow * E(0.016, 0.03, 0.06, -0.05))[:, None])
        k = mix_(k, vein, 0.55 * ss(.035, .0, np.abs(vnoise(v, 16 / s, 21) - .5)) * ss(.0, .05, x + np.maximum(q[:, 1], 0)))
        k = k * (1 + 0.22 * E(0.02, 0.008, 0.05, -0.008) + 0.2 * np.exp(-((x / .008) ** 2)) * fr * ss(-.04, 0, q[:, 1]) * ss(.03, .0, q[:, 1]))[:, None]
        k = mix_(k, "#7a4048", 0.35 * np.exp(-((x / .016) ** 2 + ((q[:, 1] + .03) / .014) ** 2)) * fr)
        if mh > 0:
            e = np.sqrt((q[:, 0] / (mw + .004)) ** 2 + ((q[:, 1] - my) / (mh + .004)) ** 2) * 1.0; on = ss(.055, .07, q[:, 2])
            k = mix_(k, lips, ss(1.6, 1.15, e) * on * .9)
            e2 = np.linalg.norm((q - V([0, my, zf])) / V([mw, mh, .036]), axis=1); k = mix_(k, inner, ss(1.22, 1.03, e2) * ss(1.1, .9, e))
        return paint(q, k) if paint else k
    if wbind is None and bind == 4 and neck is not None:
        y0, y1 = c.J[3][1] - 0.04 * s, c.J[4][1] + 0.02 * s
        def wbind(v):
            W = np.zeros((len(v), 17)); t = ss(y0, y1, v[:, 1]); W[:, 4] = t; W[:, 3] = 1 - t; return W
    def keep(v):
        q = ((v - hc) @ M) / s; x = np.abs(q[:, 0])
        return np.maximum.reduce([ss(.034, .018, np.hypot(x - .035, (q[:, 1] - .008) * 1.1)), ss(1.9, 1.2, np.hypot(q[:, 0] / (mw + .006), (q[:, 1] - my) / (mh + .008))), ss(.03, .018, np.hypot(x, (q[:, 1] + .02) * .8)), .45 * ss(.02, .05, q[:, 2])]) * ss(.02, .05, q[:, 2])
    rblob(c, f, tris, col, wbind or bind, vox=vox * s, rough=0.58, crease=120, kind="skin", smooth=1, emis=emis, keep=keep, drop=(lambda v: drop(((v - hc) @ M) / s)) if drop else None)
    if lid: # lids: two rolled edges that follow the eyeball
        for g in (1, -1):
            for up in (1, -1):
                rows = [(.98, 0), (1.24, 0), (1.3, .35), (1.12, 1)]; vs, F = [], []; nc = 6; ec = V([g * .035, .0075 + slant * .15, .0725])
                for t in np.linspace(-1, 1, nc):
                    az = math.radians(t * 84) + g * .2; op = (.44 * lid * (1 - t * t) if up > 0 else .4 * lid * (1 - t * t)) * up + slant * 16 * t * g; top = math.radians(68) * up * (1 - .25 * t * t)
                    for k_, u in rows:
                        el = lerp(op, top, u); vs.append(ec + V([math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)]) * er * k_)
                for i in range(nc - 1):
                    for j in range(3): q = i * 4 + j; f_ = [(q, q + 4, q + 5), (q, q + 5, q + 1)]; F += f_ if up > 0 else [x[::-1] for x in f_]
                vs = np.array([P(*x) for x in vs]); L = np.tile([.4, .95, 1.1, .75], nc)[:, None]
                c.add(vs, F, lambda v, L=L: sk * L * (.92 if up > 0 else .8), bind, rough=.5, crease=100, kind="skin", emis=emis); c.parts[-1]["raw"] = True
    if eyes:
        for g in (1, -1):
            e = P(g * 0.035, 0.0075 + slant * .15, 0.0725)
            c.blob(ell(e, er * s), 32, lambda v, e=e: lerp(hexc("#a6f04a"), hexc(eyes), ss(.25, .9, np.linalg.norm(v - (e + M @ V([0, 0, er * s * 1.1])), axis=1) / (er * s))[:, None]), bind, vox=er * s * .42, emis=1.0, crease=120); raw(c)
    if teeth and mh > 0:
        for up in (1, -1):
            n = teeth if up > 0 else teeth - 1
            for i in range(n):
                x = (i - (n - 1) / 2) / max(1, n - 1) * 2 * mw * .82; w = mw * .82 / max(1, n - 1) * .98; z = zf + 0.006 - 0.32 * abs(x)
                yr = my + up * (mh * math.sqrt(max(0.05, 1 - (x / mw) ** 2)) + .002); ln = tl * (.0085 + .0045 * math.sin(i * 2.4 + up)) + .002
                c.tube([P(x, yr, z - .003), P(x * .98, yr - up * ln * .7, z), P(x * .96, yr - up * ln, z - .001)], [(w * s, .0034 * s), (w * .92 * s, .003 * s), (w * .4 * s, .001 * s)], lambda v, yr=yr, ln=ln: hexc(tcol) * (0.6 + .5 * np.clip(np.abs(((v - hc) @ M)[:, 1] / s - yr) / ln, 0, 1))[:, None], bind, seg=4, cap=(False, False), ref=tuple(M @ V([.4, 0, 1])), rough=.3, crease=95, kind="glass")
    return P


def bhand(c, side, skin, s=1.0, tris=420, curl=0.45, claw=0.0, nail="#3d3a30", spread=1.0, thick=1.0, vein="#5b6a72", tips=None, thumb=0.0, kind="skin", at=None, bone=None):
    """hand with jointed fingers, knuckles and nails or claws. curl 1 closes round a grip"""
    o = 7 if side > 0 else 10; w, e = c.J[o], c.J[o - 1]
    if at: e, w = V(at[0], float), V(at[1], float); o = bone
    d = (w - e) / np.linalg.norm(w - e); f = V([0, 0, 1.0]) - d * d[2]; f /= np.linalg.norm(f)
    inn = np.cross(d, f); inn = -inn if inn[0] * side > 0 else inn
    P = lambda a, b, k: w + (d * a + f * b + inn * k) * s
    parts = [ell(P(0.045, 0, 0), V([0.034, 0.05, 0.04]) * s), cone(P(-0.03, 0, 0), P(0.03, 0, 0), 0.027 * s * thick, 0.03 * s), cone(P(.02, .02, .008), P(.06, .035, .018), .018 * s, .014 * s)]; nails = []
    for i in range(4):
        b = (0.032 - i * 0.0215) * (1 + .1 * (spread - 1)); L = [.036, .042, .038, .03][i] * (1 + .5 * claw); r = [.0118, .0122, .0115, .0098][i] * thick
        p = P(0.074 - abs(i - 1.2) * 0.005, b, -0.002); ang = 0.12 + curl * .75; sp = (b / .03) * .12 * spread
        parts.append(ell(p, r * 1.22 * s))
        for q in range(3):
            v = d * math.cos(ang) + inn * math.sin(ang) + f * sp; v /= np.linalg.norm(v); l = L * [1, .78, .62][q] * s; n = p + v * l
            parts += [cone(p, n, r * (1 - .1 * q) * s, r * (.9 - .13 * q) * s)]
            if q < 2: parts.append(ell(n, r * 1.06 * s))
            if q == 2: nails.append((n, v, r * s, V(np.cross(v, f))))
            p = n; ang += curl * (.95 if q == 0 else .7) + .12
    p = P(.03, .034, .01); ta = [(d * .62 + f * .66 + inn * .42, .04), (d * .8 + f * (.3 - thumb) + inn * (.5 + thumb * .6), .034), (d * .9 + f * (.05 - thumb) + inn * (.5 + thumb), .026)]
    for q, (v, l) in enumerate(ta):
        v = v / np.linalg.norm(v); n = p + v * l * s * (1 + .3 * claw); parts += [cone(p, n, (.0145 - .001 * q) * s * thick, (.013 - .002 * q) * s * thick), ell(n, .0125 * s * thick * (1 - .12 * q))]; p = n
    nails.append((p, v, .011 * s * thick, V(np.cross(v, f))))
    sk = hexc(skin)

    def col(v):
        q = v - w; a = (q @ d) / s
        k = sk * (0.82 + 0.3 * vnoise(v, 16 / s, 4))[:, None]
        k = mix_(k, vein, .5 * ss(.05, .0, np.abs(vnoise(v, 20 / s, 11) - .5)) * ss(.09, .05, a))
        return mix_(k, tips, ss(.1, .17, a + np.abs(q @ inn) / s * .6)) if tips else mix_(k, "#6e4448", .28 * ss(.07, .085, a) * ss(.1, .088, a))
    # the glove of flesh, then nails
    c.blob(U(*parts, k=0.007 * s), tris, col, o, vox=0.0078 * s, rough=0.6, crease=100, kind=kind)
    for n, v, r, up in nails:
        up = up / np.linalg.norm(up); up = up if up @ inn < 0 else -up; l = r * (1.1 + 4.2 * claw)
        c.tube([n - v * r * .7 + up * r * .5, n + v * r * .7 + up * r * .42, n + v * (r * .7 + l) - up * l * .35 * claw], [(r * .82, r * .45), (r * .74, r * .42), (r * .1, r * .1)], lambda v_: hexc(nail) * (0.7 + .5 * vnoise(v_, 50, 1))[:, None], o, seg=4, cap=(False, False), ref=tuple(up), rough=.3, crease=95, kind="glass")


def bboot(c, side, col, s, top=0.3, sole="#241c17", cap="#6b5a48", tris=300, strap=None, metal=BRONZE, w=1.0, turn=0.0):
    """work boot: welted sole, toe cap, creased ankle, straps"""
    o = 13 if side > 0 else 16; a = c.J[o]; k = c.J[o - 1]; yaw = side * 7
    R = rotm(0, yaw, 0); P = lambda x, y, z: V([a[0], 0, a[2]]) + R @ (V([x, y, z]) * s)
    up = a + (k - a) * min(1, top / (k - a)[1])
    f = U(ell(P(0, 0.052, 0.105), V([0.046 * w, 0.04, 0.07]) * s, (0, yaw, 0)), ell(P(0, 0.05, 0.03), V([0.041 * w, 0.045, 0.08]) * s, (0, yaw, 0)), ell(P(0, 0.055, -0.02), V([0.042 * w, 0.05, 0.045]) * s), cone(P(0, 0.07, -0.005), up, 0.044 * s * w, 0.058 * s * w), k=0.032 * s)
    f = disp(f, lambda p: .0022 * s * np.sin(p[:, 1] / s * 130 + p[:, 2] / s * 40) * ss(.05 * s, .09 * s, p[:, 1]) * ss(.2 * s, .13 * s, p[:, 1]))
    b = hexc(col)

    def g(v):
        q = (v - V([a[0], 0, a[2]])) @ R / s; n = vnoise(v, 12, 8)
        k = b * (0.7 + 0.5 * n)[:, None]; t = ss(.115, .12, q[:, 2]) * (q[:, 1] < .1)
        k = mix_(k, cap, t * .85); return mix_(k, "#6a5c44", .55 * ss(.09, .02, q[:, 1]) * n * 1.6)
    c.blob(f, tris, g, (o - 1, o), vox=0.0115 * s, rough=0.55, crease=80, kind="leather")
    def so(t, u): return 1 + .1 * math.cos(t) * abs(math.sin(t))
    c.loft([(P(0, 0.03, .05), .046 * w * s, .118 * s, 0), (P(0, .024, .05), .05 * w * s, .123 * s), (P(0, 0.0, .05), .048 * w * s, .12 * s)], lambda v: hexc(sole) * (.8 + .5 * vnoise(v, 30, 2))[:, None], o, seg=13, fold=so, power=2.5, cap=(False, False), crease=40, kind="leather")
    q = c.parts[-1]; q["v"] = (q["v"] - P(0, 0, .05)) @ R.T + P(0, 0, .05)
    if strap:
        for t in (0.42, 0.8) if top > .3 else (.75,):
            m = lerp(P(0, .07, -.005), up, t); r = lerp(.044, .058, t) * s * w * 1.14
            c.tube([m - V([0, .017 * s, 0]), m - V([0, .013 * s, 0]), m + V([0, .013 * s, 0]), m + V([0, .017 * s, 0])], [r * .95, r * 1.05, r * 1.05, r * .95], strap, (o - 1, o), seg=10, cap=(False, False), kind="leather", crease=40, rough=.5)
            c.box(m + R @ V([side * r * .5, 0, r * .96]), [.03 * s, .04 * s, .012 * s], metal, (o - 1, o), (0, side * 28, 0), 0, metal=.7, rough=.35, kind="metal")


def bsleeve(c, side, r, col, seg=12, to=0.95, folds=1.0, bell=1.0, cuff=None, trim=None, wrist=1.0, kind="cloth", puff=1.0):
    """sleeve with folds that gather at the elbow, turned back cuff, piping"""
    o = 5 if side > 0 else 8; a, e, w = c.J[o], c.J[o + 1], c.J[o + 2]; en = e + (w - e) * to; k_ = r[0] / .075
    T = [(a + V([-side * .07, .0, 0]) * k_, .72), (a + V([-side * .03, .006, 0]) * k_ + (e - a) * .05, 1.0 * puff), (a + (e - a) * .25, 1.02 * puff), (a + (e - a) * .55, .93)]
    pts = [p for p, _ in T]; ra = [r[0] * x for _, x in T]
    for t, x in ((.82, 1.1), (1.0, 1.05)): pts.append(a + (e - a) * t); ra.append(r[1] * x)
    for t, x in ((.15, 1.1), (.45, 1.0), (1, 1.05)): pts.append(e + (en - e) * t); ra.append(lerp(r[1], r[2] * bell, t) * x)
    n = len(pts)

    def fo(t, u):
        i = int(round(u * (n - 1))); g = [0, .2, .5, .8, 1.3, .8, 1.3, .9, .7][i]
        return 1 + folds * g * (.05 * math.sin(2 * t + i * 2.2) + .045 * math.sin(4 * t - i * 1.7))
    ab = "armL" if side > 0 else "armR"
    c.tube(pts, ra, col, ab, seg=seg, fold=fo, hem=None if cuff else .06, crease=80, kind=kind)
    d = (w - e) / np.linalg.norm(w - e)
    if cuff:
        R = r[2] * bell; L = .075 * k_ * wrist
        c.tube([en - d * L, en - d * L * .98, en + d * .008, en + d * .014], [R * 1.02, R * 1.3, R * 1.42, R * 1.28], cuff, o + 1, seg=seg, hem=.05, crease=45, cap=(False, True), kind=kind, fold=lambda t, u: 1 + .03 * math.sin(3 * t + u * 4))
        if trim:
            c.tube([en - d * L * 1.06, en - d * L * .9, en - d * L * .74], [R * 1.26, R * 1.42, R * 1.28], trim, o + 1, seg=seg, cap=(False, False), crease=60, kind="cloth")
    return en, d


def locks(c, hc, s, col, n, l, bind=(3, 4), r=0.017, a0=.3, a1=1.7, top=.05, wave=.02, tip=None, seed=0, seg=4, M=None, out=.045):
    """hair in tapered, bent clumps"""
    M = np.eye(3) if M is None else M; a_ = hexc(col)
    for i in range(n):
        t = math.pi * (a0 + (a1 - a0) * i / max(1, n - 1)); x, z = math.sin(t), math.cos(t); j = i + seed
        L = l * (.72 + .4 * abs(math.sin(j * 2.7))); p = V(hc) + M @ (V([x * .078, top + .012 * math.sin(j * 5), z * .092 - .01]) * s); w = wave * math.sin(j * 1.9)
        o = lambda y, q: p + M @ (V([x * q * s, 0, z * q * s])) + V([w * math.sin(y * 7 + j) * s, -y, w * math.cos(y * 6 + j) * s])
        rr = r * s * (.8 + .4 * abs(math.sin(j * 3.3)))
        k = (.75 + .4 * abs(math.sin(j * 1.3)))
        c.tube([o(-.01, -.02), o(L * .16, .022), o(L * .42, out), o(L * .72, out * 1.05), o(L, out * .6)], [(rr, rr * .6), (rr * 1.25, rr * .85), (rr * 1.1, rr * .8), (rr * .7, rr * .5), (rr * .08, rr * .08)], lambda v, k=k, p=p, L=L: mix_(a_ * k * (.8 + .4 * vnoise(v * V([1, .15, 1]), 70, j))[:, None], tip or col, ss(p[1] - L * .4, p[1] - L, v[:, 1]) * .8), bind, seg=seg, cap=(False, False), ref=(x, 0, z), crease=130, kind="hair", rough=.55)


def coat(c, prof, col, bind, seg=40, fold=None, th=.02, power=2.2, hemd=.1, inside=.42, **kw):
    """prof: (height, half width, half depth, z) from the top down. fold(angle, t) as in loft, t runs with height"""
    y0, y1 = prof[0][0], prof[-1][0]; n = len(prof); T = [(y0 - p[0]) / (y0 - y1) for p in prof]
    kw.setdefault("kind", "cloth"); kw.setdefault("crease", 80)
    c.loft([([0, y, z], a, b) for y, a, b, z in prof], col, bind, seg=seg, fold=(lambda t, u: fold(t, T[int(round(u * (n - 1)))])) if fold else None, hem=hemd, power=power, **kw)
    return Surf(c.parts[-1])


def pleat(t, n, sharp=.5):
    """soft round fold tops with narrow valleys"""
    x = math.sin(n * t / 2); return abs(x) ** sharp * 2 - 1.25



def minibell(c, p, r, bind, col, rot=(0, 0, 0), seg=7):
    a = hexc(col)
    c.lathe([(x * r, y * r) for x, y in ((.12, 1.35), (.4, 1.08), (.58, .6), (.68, .25), (1, 0), (.7, .1))], lambda v: a * (.65 + .5 * vnoise(v, 40, 2))[:, None], bind, p, rot, seg, rough=.3, metal=.7, crease=70, kind="metal")


@person
def sexton():
    J = skel(2.75, sh=0.21, hip=0.105, up=0.29, fo=0.28)
    c = Char("sexton", J)
    CO, CA, VERD, SOIL = "#5f6e80", "#434f5e", "#5fae93", "#6e5a3e"
    hy, cy, ny = J[0][1], J[2][1], J[3][1]
    s = 1.72; hc = J[4] + V([0, 0.105, 0.03]) * 1.7
    visage(c, hc, s, "#ccd3c2", 4, tris=770, drop=lambda q: q[:, 1] > .085, jaw=1.05, chin=-0.02, nose=1.15, hook=0.0, hollow=1.3, cheek=1.15, brow=1.25, mouth=(0.031, 0.0125, -0.071), teeth=7, slant=-0.006, neck=(J[3] + V([0, -0.02, 0.0]), 0.085), dark="#2b3a38", emis=0.14)
    locks(c, hc, s, "#dfe2d0", 21, 0.42, r=0.0125, a0=0.36, a1=1.64, tip="#8f9a86", wave=.018)
    for g in (1, -1): # a gravedigger's side whiskers, thick from the ear to the jaw, and nothing on the lip
        for i, (y, l) in enumerate(((.012, .075), (-.018, .085), (-.05, .08), (-.078, .062))):
            c.tube([hc + V([x * g, yy, z]) * s for x, yy, z in ((.071 - .004 * i, y, .03 + .006 * i), (.088 - .006 * i, y - l * .35, .04 + .008 * i), (.086 - .01 * i, y - l * .75, .046 + .009 * i), (.07 - .01 * i, y - l * 1.15, .046 + .01 * i))], [(.014, .01), (.026, .016), (.02, .013), (.002, .002)], tone("#d3d6c4", .3, 40, i), 4, seg=5, kind="hair", crease=90)

    # hat: wide brim with a rolled edge, dented crown, ribbon, candles stuck on with wax
    t = hc + V([0, 0.075, -0.015]) * s
    wav = lambda a: 0.022 * math.sin(2 * a + 0.6) + 0.012 * math.sin(5 * a)
    felt = lambda v: mix_(hexc("#424c55") * (0.7 + 0.45 * vnoise(v, 7, 1) + .15 * vnoise(v, 40, 2))[:, None], "#7a6a50", 0.5 * ss(.55, .8, vnoise(v, 9, 6)))
    na = 18; rows = [(.165, 0), (.28, -.022), (.39, -.03), (.425, -.016), (.425, -.034), (.39, -.048), (.28, -.04), (.165, -.018)]
    shell(c, [[t + rotm(-6, 0, 0) @ V([math.sin(a) * r * .97, h + wav(a) * (1 if r > .3 else .4), math.cos(a) * r * (1.03 - (.1 if r > .4 and abs(a - 4.4) < .25 else 0))]) for a in np.arange(na) * TAU / na] for r, h in rows], felt, 4, crease=60, kind="cloth")
    crown = [(0.0, .172, .19, -6), (.045, .176, .194, -6), (.12, .172, .188, -7), (.2, .165, .178, -9), (.25, .15, .158, -12), (.272, .11, .115, -14), (.255, .05, .05, -14)]
    c.loft([(t + V([0, y, -y * .1]), a, b, q) for y, a, b, q in crown], felt, 4, seg=14, crease=75, kind="cloth", fold=lambda a, u: 1 - (.14 * u * max(0, math.cos(a)) ** 3 + .1 * u * max(0, math.cos(a - 2.3)) ** 4))
    c.loft([(t + V([0, y, -y * .1]), a, b, -6) for y, a, b in ((.012, .176, .194), (.014, .186, .204), (.075, .184, .2), (.078, .174, .19))], lambda v: hexc(VERD) * (.62 + .4 * vnoise(v, 18, 3))[:, None], 4, seg=20, cap=(False, False), crease=50, kind="cloth")
    c.box(t + V([.17, .045, .09]), [.016, .075, .07], BRONZE, 4, (0, -28, 0), 0, metal=.8, rough=.3, kind="metal")
    for a, r, h, w in ((0.62, .335, .13, .034), (-0.85, .33, .1, .03), (2.7, .32, .15, .034)):
        q = t + rotm(-6, 0, 0) @ V([math.sin(a) * r, -.022 + wav(a), math.cos(a) * r]); candle(c, q, w, h, 4, drips=3, seg=6)

    # greatcoat
    def fold(a, u):
        k = ss(.42, 1, u); q = 1 + (.03 + .1 * k) * pleat(a + .15 * math.sin(3 * a), 11) * (.35 + .65 * k)
        q *= 1 - .3 * k * max(0, 1 - (min(a, TAU - a) / .2) ** 2)
        return q * (1 - (.07 * abs(math.sin(6.5 * a + 1)) if u > .99 else 0))
    prof = [(2.35, .115, .11, 0), (2.27, .23, .165, -.005), (2.2, .325, .2, 0), (2.08, .345, .24, .01), (1.86, .33, .24, .012), (1.66, .292, .215, .008), (1.54, .29, .21, 0), (1.42, .33, .245, 0), (1.2, .4, .31, 0), (.98, .455, .36, 0), (.7, .52, .42, 0), (.43, .575, .465, 0)]
    b = "skirt0.75"
    wool = cloth(CO, SOIL, .4, 1.15, .85)
    S = coat(c, prof, wool, b, seg=25, fold=fold, hemd=.12)
    patch(c, S, -.12, .17, 2.2, 1.6, lambda v: wool(v) * 1.12, b, 4, 6, .012, .03)
    studs(c, [S.at(.05 + g * .11, y, .022) for y in (1.98, 1.84, 1.7) for g in (1, -1)], .021, "#b08a48", b)
    for g in (1, -1): # pockets with flaps, stitched
        patch(c, S, g * .55, g * 1.0, 1.33, 1.1, lambda v: wool(v) * .92, b, 5, 3, .014, .03)
        patch(c, S, g * .52, g * 1.03, 1.36, 1.25, lambda v: wool(v) * 1.2, b, 5, 3, .03, .03, shape=lambda u, v: (0, -.03 * v * math.sin(u * math.pi)))
        stitches(c, [S.at(g * lerp(.56, .99, q), 1.345, .037)[0] for q in np.linspace(0, 1, 7)], VERD, b, .0045)
        studs(c, [S.at(g * .775, 1.245, .036)], .016, "#b08a48", b)
    # belt with a coffin nail buckle, key ring, bell rope
    S2 = [([0, y, 0], a, d) for y, a, d in ((1.6, .3, .222), (1.595, .318, .238), (1.5, .318, .24), (1.495, .3, .222))]
    c.loft(S2, lambda v: hexc("#74512f") * (.75 + .5 * vnoise(v, 14, 2))[:, None], "torso", seg=22, cap=(False, False), power=2.2, crease=45, rough=.5, kind="leather")
    c.box([0.03, 1.547, .245], [.13, .125, .022], "#a8874c", "torso", bevel=.008, metal=.8, rough=.35, kind="metal"); c.box([0.03, 1.547, .256], [.08, .075, .016], "#33281e", "torso", bevel=0); c.box([0.045, 1.547, .264], [.1, .016, .014], "#c7a860", "torso", bevel=0, metal=.8, rough=.3, kind="metal")
    kc = V([.2, 1.4, .27])
    c.tube([kc + V([math.sin(a) * .06, math.cos(a) * .06, 0]) for a in np.linspace(0, TAU, 10)], [.008] * 10, "#8d8f88", (0, 11), seg=4, cap=(False, False), metal=.7, rough=.35, kind="metal")
    for i, (a, l) in enumerate(((-.45, .2), (.05, .26), (.5, .17))):
        p = kc + V([math.sin(a) * .06, -math.cos(a) * .06, .004]); e = p + V([a * .12, -l, .01 * i]); m = ["#b08a48", "#8b938f", VERD][i]
        c.tube([p + V([0, .02, 0]), p + V([0, -.02, 0]), e], [(.022, .008), (.02, .008), (.008, .008)], m, (0, 11), seg=5, metal=.7, rough=.35, kind="metal"); c.box(e + V([.022, .012, 0]), [.045, .035, .012], m, (0, 11), bevel=0, metal=.7, rough=.35, kind="metal")

    # two capes with a verdigris border, open at the front
    def cape(y0, y1, r0, r1, op, nu, vs_, fr, lift=0, dag=.05):
        P = np.zeros((nu, len(vs_), 3))
        for i in range(nu):
            for j, v in enumerate(vs_):
                a = lerp(op, TAU - op, i / (nu - 1)); k = 1 + fr * v * pleat(a, 13) * .5 + .02 * math.sin(3 * a)
                rx, rz = (np.interp(v, r0[0], r0[1]), np.interp(v, r0[0], r0[2]))
                y = lerp(y0, y1, v) - (dag * (abs(math.sin(6.5 * a))) if v > .8 else 0) * ss(.8, 1, v) + .03 * v * abs(math.sin(a)) ** 2
                P[i, j] = [math.sin(a) * rx * k, y, math.cos(a) * rz * k - .012 - lift]
        n0 = len(c.parts)
        sheet(c, P, cloth(CA, None, var=.2), "torso", .016, back='rim', out=[0, (y0 + y1) / 2 - .25, 0])
        q = c.parts[n0]; m = nu * len(vs_); u_ = np.tile(np.array(vs_), nu * 2); a_ = np.repeat(np.linspace(0, 1, nu), len(vs_)); a_ = np.concatenate([a_, a_])
        q["c"] = mix_(q["c"], VERD, ((u_ > .9) | (a_ < .02) | (a_ > .98)) * .85 * (np.arange(2 * m) < m)) * np.where(np.arange(2 * m) < m, 1, .5)[:, None]
        return Surf(q)
    R = ([0, .13, .27, .55, 1], [.135, .3, .435, .49, .525], [.13, .2, .265, .315, .35])
    cape(ny + .055, ny - .5, R, None, .3, 27, [0, .13, .28, .89, .9, 1], .13)
    R = ([0, .25, .55, 1], [.15, .31, .455, .5], [.15, .22, .28, .32])
    cape(ny + .075, ny - .22, R, None, .42, 24, [0, .25, .55, .84, .85, 1], .1, 0, .03)
    # stand collar and clasp
    c.loft([([0, ny - .01, 0], .15, .145), ([0, ny + .1, -.005], .16, .155, -8), ([0, ny + .13, -.008], .175, .17, -10), ([0, ny + .12, -.008], .155, .15, -10), ([0, ny + .03, 0], .13, .125)], cloth(CA), (2, 3), seg=16, cap=(False, False), crease=60, kind="cloth", fold=lambda a, u: 1 - .1 * max(0, math.cos(a)) ** 8)
    for g in (1, -1): c.lathe([(.05, 0), (.05, .012), (.035, .022), (.02, .018), (.001, .03)], "#c7a860", "torso", [g * .105, ny - .1, .228], (78, 0, 0), 8, metal=.8, rough=.3, kind="metal", crease=50)
    chainrun(c, [[.1, ny - .105, .25], [0, ny - .155, .275], [-.1, ny - .105, .25]], 5, .007, .017, "torso", "#c7a860", 3, 5)
    for g in (1, -1): # clergy bands at the throat, the one clean thing on it
        sheet(c, [[[g * (.012 + u * (.05 + .02 * v)) , ny + .02 - .23 * v, .163 + .105 * v ** .6 + .006 * u] for v in (0, .35, .97, 1)] for u in (0, .5, 1)], lambda v: hexc("#ece6d2") * (.8 + .2 * vnoise(v, 20, 2))[:, None], "torso_noarm", .008, False, out=[0, ny - .1, -2])
    # safety bells from the graves, hung on a cross strap
    pts = [S.at(a, y, .02)[0] for a, y in ((-.5, 2.1), (-.3, 2.0), (-.08, 1.88), (.18, 1.76), (.5, 1.64))]
    for i, r in ((1, .042), (2, .05)): minibell(c, pts[i] + V([0, -.075, .035]), r * 1.1, "torso_noarm", [VERD, "#b08a48", VERD][i - 1], (8, 0, 0), 6)
    rope(c, pts, .013, "#c2a772", "torso_noarm", 5)

    skin = "#b3bdb0"
    for g in (1, -1):
        bsleeve(c, g, (0.125, 0.105, 0.1), wool, 9, .84, cuff=lambda v: hexc(CA) * (.85 + .4 * vnoise(v, 9, 3))[:, None], trim=VERD, bell=1.05, puff=.86)
        bhand(c, g, skin, 2.0, 220, .95 if g < 0 else 1.05, .1, nail="#5a4a30", thick=.95, tips="#5e5040", thumb=.5)
        bboot(c, g, "#4b3d33", 1.75, .3, tris=140, strap="#74512f", metal=VERD)
        o = 11 if g > 0 else 14; c.tube([lerp(J[o], J[o + 2], .5), lerp(J[o], J[o + 2], .8), lerp(J[o], J[o + 2], .95)], [.12, .11, .1], tone("#3d3f44"), o + 1, seg=7, cap=(False, False), kind="cloth", crease=80)

    # spade
    w = J[10]; a = V([w[0] - 0.05 + .02, w[1] - 0.12, w[2] + 0.02]); ax = V([-0.08, -0.55, 0.62]); ax /= np.linalg.norm(ax); p0, p1 = a - ax * 0.75, a + ax * 0.85
    c.tube([p0, lerp(p0, p1, .3), lerp(p0, p1, .62), p1 + ax * .05], [0.025, 0.029, 0.026, 0.03], lambda v: hexc("#94704a") * (.6 + .6 * vnoise(np.stack([v @ ax * 2, v[:, 0] * 40, v[:, 1] * 40 + v[:, 2] * 40], 1), 1, 4))[:, None], 10, seg=8, kind="plain")
    c.tube([p0 + V([x, 0, 0]) - ax * .03 * math.cos(x * 9) for x in (-.13, -.07, 0, .07, .13)], [.02, .026, .03, .026, .02], wood("#94704a", 4, 0), 10, seg=7, kind="plain")
    for q in (.72,): c.tube([p1 - ax * q + ax * .012 * i for i in range(7)], [.034 if i % 2 else .04 for i in range(7)], "#c2a772", 10, seg=6, kind="cloth", crease=80)
    up = np.cross(ax, V([1, 0, 0])); up /= np.linalg.norm(up); up = up if up[1] > 0 else -up
    c.tube([p1 - ax * .16, p1 - ax * .02, p1 + ax * .1, p1 + ax * .24], [(.036, .036), (.042, .04), (.045, .034), (.012, .01)], steel("#8b8f8c"), 10, seg=8, ref=tuple(up), metal=.6, rough=.4, kind="metal", crease=50)
    studs(c, [(p1 - ax * .09 + up * .038, up), (p1 - ax * .03 + up * .04, up)], .013, "#c7a860", 10)
    L = [(-.012, .15), (.0, .168), (.12, .178), (.27, .17), (.4, .13), (.49, .06), (.515, .012)]
    P = np.array([[p1 + ax * l + V([x * ww, 0, 0]) + up * (.05 * x * x - .012 + .1 * max(0, l) ** 2) for l, ww in L] for x in (-1, -.55, 0, .55, 1)])
    sheet(c, P, steel("#9aa09d", amt=.7), 10, .014, out=p1 - up * 3, kind="metal", metal=.65, rough=.35, crease=40)
    q = c.parts[-1]; X = np.abs(np.repeat([-1, -.55, 0, .55, 1], 7)); lv = np.tile(np.arange(7), 5); ed = np.tile((X > .9) * .7 + (lv > 4) * .7, 2); q["c"] = np.clip(mix_(q["c"], "#dfe4dc", ed), 0, 1)
    q["c"] = mix_(q["c"], SOIL, .7 * ss(.45, .7, vnoise(q["v"], 13, 12)) * (np.tile(lv, 2) > 1) * (np.tile(lv, 2) < 5))
    for g in (1, -1): c.box(p1 + V([g * .1, 0, 0]) + up * .03, [.12, .02, .03], "#8b8f8c", 10, (40, 0, 0), .006, metal=.6, rough=.4, kind="metal")

    # the cracked bell in the left fist
    w = J[7]; top = w + V([0.05, -0.16, 0.05]); bc = top + V([0, -0.62, 0]); tl = (4, 20, 6)
    M = rotm(*tl); hk = bc + M @ V([0, .5, 0])
    chainrun(c, [top + V([0, .14, 0]), top + V([0, 0, 0]), hk], 4, .013, .03, 7, "#8d8f88", 3, 7)
    bronze = lambda v: mix_(hexc("#a98a4c") * (.62 + .5 * vnoise(v, 9, 3))[:, None], VERD, .9 * ss(.46, .66, vnoise(v, 7, 5) * .7 + vnoise(v, 24, 6) * .3))
    ns = 17
    c.lathe([(.001, .455), (.07, .45), (.13, .42), (.178, .36), (.2, .3), (.214, .29), (.21, .262), (.226, .17), (.25, .1), (.268, .085), (.262, .066), (.3, .015), (.338, -.02), (.34, -.045), (.32, -.05)], bronze, 7, bc, tl, ns, rough=.36, metal=.6, crease=42, kind="metal")
    n0 = len(c.parts) - 1
    c.lathe([(.32, -.05), (.27, .02), (.215, .13), (.185, .27), (.12, .37), (.001, .39)], lambda v: lerp(hexc("#86e02c"), hexc("#2f7a14"), ss(.05, .34, np.linalg.norm(v - bc - V([0, .1, 0]), axis=1))[:, None]), 7, bc, tl, ns, crease=80, emis=lambda v: .85 - .5 * ss(.2, .38, np.linalg.norm(v - bc - V([0, .1, 0]), axis=1)))
    p = c.parts[-1]; p["raw"] = True
    if ((vnorm(p) * (p["v"] - bc)).sum() > 0): p["f"] = p["f"][:, ::-1]
    A0 = .5
    for p in c.parts[n0:n0 + 2]:
        q = (p["v"][p["f"]].mean(1) - bc) @ M; an = (np.arctan2(q[:, 0], q[:, 2]) - A0 + math.pi) % TAU - math.pi; y = q[:, 1]
        p["f"] = p["f"][~((np.abs(an) < .42 - .9 * np.maximum(y, 0)) & (y < .13 + .1 * np.sin(an * 9)))]
    def on(a, y): r = np.interp(y, [-.05, .015, .1, .17, .27, .36, .42], [.34, .302, .262, .23, .216, .18, .135]); return bc + M @ V([math.sin(A0 + a) * r, y, math.cos(A0 + a) * r])
    crack = [on(-.02, .1), on(.07, .17), on(-.05, .215), on(.06, .27), on(-.02, .32), on(.1, .37)]
    c.tube(crack, [.022, .016, .013, .011, .008, .003], "#7be825", 7, seg=5, emis=1.0); raw(c)
    c.tube([crack[2], on(-.22, .235), on(-.3, .28)], [.009, .007, .002], "#7be825", 7, seg=4, emis=1.0); raw(c)
    c.tube([crack[3], on(.24, .29), on(.33, .25)], [.008, .006, .002], "#7be825", 7, seg=4, emis=1.0); raw(c)
    c.tube([bc + M @ V([math.sin(a) * .06, .47 + math.cos(a) * .055, 0]) for a in np.linspace(-1.9, 1.9, 7)], [.022] * 7, bronze, 7, seg=6, metal=.6, rough=.38, kind="metal")
    studs(c, [(on(a, .284), M @ V([math.sin(A0 + a), 0, math.cos(A0 + a)])) for a in np.arange(12) * TAU / 12 + .26], .014, "#c7a860", 7, 4)
    c.blob(U(cone(bc + M @ V([.03, .3, 0]), bc + M @ V([.06, .0, .02]), .014, .018), ell(bc + M @ V([.065, -.03, .02]), .055), k=.02), 70, "#4a3f2c", 7, vox=.02, metal=.6, rough=.4, kind="metal", crease=80)
    edges(c)
    spill(c, bc + V([0, -.05, 0]), .75, "#7dff2a", .75); spill(c, bc + M @ V([math.sin(A0) * .45, .12, math.cos(A0) * .45]), .5, "#7dff2a", .7)
    for g in (1, -1): spill(c, hc + V([g * .035, .0, .125]) * s, .13, "#7dff2a", .7)
    for a_, r in ((.62, .335), (-.85, .33), (2.7, .32)): spill(c, t + V([math.sin(a_) * r, .16, math.cos(a_) * r]), .32, "#ff9a3a", .8)
    return c


@person
def haulback():
    J = skel(2.45, sh=0.31, hip=0.16, up=0.33, fo=0.32, leg=0.42, neck=0.06, lean=0.08, ang=34)
    c = Char("haulback", J)
    SK, BLUE, YEL, RUST = "#93a59b", "#46627a", "#e0b02c", "#93502a"
    hy, cy, ny = J[0][1], J[2][1], J[3][1]
    MUD = "#6a5c44"

    # back, chest and shoulders as one carved mass
    lats = [cone([g * .42, ny - .1, -.05], [g * .27, hy + .34, .0], .16, .1) for g in (1, -1)]
    f = U(ell([0, cy + 0.06, -0.06], [0.48, 0.38, 0.34]), ell([0, ny + 0.02, -0.17], [0.4, 0.26, 0.3]), ell([0, hy + 0.1, 0.02], [0.33, 0.28, 0.27]), *lats, ell(J[5] + V([0.03, 0.01, 0]), [.21, .22, .22]), ell(J[8] + V([-0.03, 0.01, 0]), [.21, .22, .22]), k=0.07)
    f = U(f, *[ell([g * .16, cy + .14, .2], [.2, .13, .13], (0, g * 14, g * 10)) for g in (1, -1)], *[cone([g * .1, ny + .17, -.1], [g * .4, ny + .06, -.04], .11, .1) for g in (1, -1)], k=0.035)
    f = sub(f, cone([0, ny + .2, -.46], [0, cy - .1, -.44], .03, .03), *[cone([g * .18, ny + .1, -.48], [g * .33, cy + .02, -.4], .02, .02) for g in (1, -1)], k=.06)
    f = disp(f, lambda p: 0.006 * np.sin(p[:, 1] * 38 + np.sin(p[:, 0] * 16) * 2) * ss(.05, -.1, p[:, 2]) + .008 * (vnoise(p, 14, 3) - .5))

    def flesh(v):
        k = hexc(SK) * (0.74 + 0.4 * vnoise(v, 5, 3))[:, None]
        k = mix_(k, "#5a6f78", .6 * ss(.035, 0, np.abs(vnoise(v, 6.5, 9) - .5)))
        k = mix_(k, "#8a5560", .5 * ss(.55, .75, vnoise(v, 4, 31))); return mix_(k, "#3c3a34", .5 * ss(.6, .8, vnoise(v, 9, 15)))
    # hidden behind the overalls and the beam
    rblob(c, f, 790, flesh, "torso", vox=.03, rough=.55, kind="skin", crease=120, drop=lambda v: v[:, 1] < hy + .1, keep=lambda v: ss(cy, ny, v[:, 1]) * .5)
    B_ = Surf(c.parts[-1], ctr=(0, -.05)); skin_ = c.parts[-1]

    # head: small, sunk between the shoulders, jaw caged in a riveted iron muzzle, crushed driver's cap
    s = 1.5; hc = J[4] + V([0, 0.105, 0.022]) * s + V([0, -0.055, 0.13])
    P = visage(c, hc, s, "#a3b4a6", 4, tris=660, jaw=1.5, cheek=1.3, hollow=.6, brow=1.8, nose=1.15, slant=-.012, mouth=(.044, .021, -.07), teeth=8, tl=1.2, lip=1.3, drop=lambda q: q[:, 1] > .075, emis=.08, er=.0135)
    iron = steel("#7d7a74", RUST, .85)
    for y, r0, w_ in ((-.034, 1.0, .011), (-.108, .92, .012)):
        c.tube([P(math.sin(a) * .083 * r0, y + .02 * (1 - math.cos(a)) * (1 if y > -.05 else .7), math.cos(a) * .118 * r0 + .002) for a in np.linspace(-1.75, 1.75, 11)], [(.007 * s, w_ * s)] * 11, iron, 4, seg=4, ref=(0, 1, 0), metal=.6, rough=.45, kind="metal", crease=40)
    for a in (-.78, -.4, 0, .4, .78):
        c.tube([P(math.sin(a) * .085, -.03, math.cos(a) * .12), P(math.sin(a) * .089, -.072, math.cos(a) * .127), P(math.sin(a) * .08, -.11, math.cos(a) * .113)], [(.006 * s, .005 * s)] * 3, iron, 4, seg=5, cap=(False, False), metal=.6, rough=.45, kind="metal", crease=80)
    studs(c, [(P(math.sin(a) * .09, -.034 + .02 * (1 - math.cos(a)), math.cos(a) * .127), V([math.sin(a), 0, math.cos(a)])) for a in (-1.3, -.78, -.4, 0, .4, .78, 1.3)], .011, "#b9aa88", 4, 4)
    t = P(0, .07, -.012); M = rotm(-10, 0, 7); q_ = lambda x, y, z: t + M @ V([x, y, z])
    navy = lambda v: hexc("#2f4660") * (.75 + .5 * vnoise(v, 12, 3))[:, None]
    c.loft([(q_(0, -.02, 0), .132, .15, -10, 7), (q_(0, .035, 0), .134, .152, -10, 7), (q_(0, .05, .0), .175, .19, -12, 9), (q_(.01, .085, -.012), .168, .182, -16, 12), (q_(.015, .1, -.02), .1, .1, -18, 14)], navy, 4, seg=16, crease=50, kind="cloth", fold=lambda a, u: 1 + (.06 * math.sin(3 * a + 1) if u > .3 else 0))
    c.loft([(q_(0, -.018, 0), .134, .152, -10, 7), (q_(0, -.016, 0), .139, .157, -10, 7), (q_(0, .012, 0), .139, .157, -10, 7), (q_(0, .014, 0), .134, .152, -10, 7)], "#c23b2a", 4, seg=16, cap=(False, False), crease=45, kind="cloth")
    sheet(c, [[q_(math.sin(a) * r * .9, -.018 - .035 * (r - .14) / .08, math.cos(a) * r * 1.12) for r in (.138, .185, .215 - .05 * a * a)] for a in np.linspace(-.85, .85, 7)], "#1d2023", 4, .01, out=q_(0, -1, 0), kind="leather", rough=.3)
    c.lathe([(.034, 0), (.034, .008), (.024, .016), (.001, .02)], "#e0b04a", 4, q_(0, .03, .158), (76, 0, 0), 8, metal=.8, rough=.25, kind="metal", crease=45)

    # overalls: bib, waist, braces, patches, stitched seams
    deni = cloth(BLUE, MUD, .15, .95, .8, var=.18, streak=.16)
    b = "skirt0.7"
    S = coat(c, [(cy - .02, .455, .36, 0), (cy - .16, .435, .35, 0), (hy + .22, .4, .335, .01), (hy + .06, .372, .31, .01), (hy - .1, .385, .32, 0), (hy - .22, .39, .325, 0)], deni, b, seg=26, hemd=.05, cap=(False, False), fold=lambda a, u: 1 + .02 * math.sin(4 * a + u * 9) + .03 * u * math.sin(7 * a) - (.1 * abs(math.sin(4.5 * a + .5)) if u < .01 else 0))
    BS = Surf(skin_, c.parts[-1])
    for g in (1, -1):
        patch(c, S, g * .5, g * .98, hy + .17, hy - .06, lambda v: deni(v) * 1.15, b, 5, 3, .012, .03)
        stitches(c, [S.at(g * lerp(.52, .96, q), hy + .15, .024)[0] for q in np.linspace(0, 1, 7)], "#d8b060", b, .006)
        # trouser legs with knee patches and rolled hems
        o = 11 if g > 0 else 14; a, k, ft = J[o], J[o + 1], J[o + 2]; lb = "legL" if g > 0 else "legR"
        pts = [a + V([0, .06, 0]), a + V([g * .01, -.1, 0]), lerp(a, k, .6), lerp(a, k, .92), lerp(k, ft, .12), lerp(k, ft, .36), lerp(k, ft, .58), lerp(k, ft, .6)]
        c.tube(pts, [.2, .205, .18, .16, .166, .15, .17, .185], deni, lb, seg=11, kind="cloth", crease=80, hem=.06, cap=(False, False), fold=lambda t, u, g=g: 1 + [0, .02, .03, .06, .07, .06, .05, .05][int(round(u * 7))] * (math.sin(3 * t + u * 14 + g) + .6 * math.sin(5 * t - u * 9)))
        L = Surf(c.parts[-1], ctr=(k[0], k[2]))
        patch(c, L, -.65, .65, k[1] + .13, k[1] - .13, lambda v: hexc("#8a5a34") * (.75 + .5 * vnoise(v, 14, 2))[:, None], lb, 5, 4, .01, .03, kind="leather")
        stitches(c, [L.at(x, y, .024)[0] for x, y in [(-.58, k[1] + z) for z in (-.1, -.05, 0, .05, .1)] + [(x, k[1] + .11) for x in (-.3, 0, .3, .55)]], "#d8b060", lb, .006)
        bboot(c, g, "#4a3429", 1.85, .2, tris=180, cap="#8d8f88", w=1.15)
        # braces ride over the traps
        pts = [B_.at(g * .5, cy - .12, .03)[0] + V([0, 0, .03]), B_.at(g * .5, cy + .12, .02)[0]] + [B_.ray(o_, d_, .02)[0] for o_, d_ in (((g * .29, ny - .03, 2), (0, 0, -1)), ((g * .29, 4, .02), (0, -1, 0)), ((g * .27, 4, -.2), (0, -1, 0)))] + [BS.ray((g * x, y, -3), (0, 0, 1), .03)[0] for x, y in ((.25, ny + .02), (.235, cy + .22), (.22, cy + .1), (.205, cy - .02), (.19, cy - .12), (.185, cy - .2))]
        c.tube(pts, [(.014, .052)] * len(pts), lambda v: hexc("#7a5230") * (.7 + .55 * vnoise(v, 16, 5))[:, None], "torso_noarm", seg=6, ref=(1, 0, 0), kind="leather", crease=40, rough=.5)
        studs(c, [BS.ray((g * .186, cy - .175, -3), (0, 0, 1), .044)], .026, "#c9a24a", "torso_noarm", 6)

    # arms, hands
    for g in (1, -1):
        o = 5 if g > 0 else 8; a, e, w = J[o], J[o + 1], J[o + 2]; d = e - a; z = V([0, 0, 1.0]); x = V([g, 0, 0])
        f = U(cone(a, e, .13, .11), ell(a + d * .5 + z * .055, [.1, .16, .1], (0, 0, g * 34)), ell(a + d * .5 - z * .06, [.1, .17, .09], (0, 0, g * 34)), cone(e, lerp(e, w, .4), .112, .13), cone(lerp(e, w, .4), w, .13, .085), ell(lerp(e, w, .3) + x * .05 + z * .03, [.075, .14, .085], (0, 0, g * 26)), k=.035)
        rblob(c, disp(f, lambda p: .006 * (vnoise(p, 16, 4) - .5)), 230, flesh, "armL" if g > 0 else "armR", vox=.026, rough=.55, kind="skin", crease=120)
        A = c.parts[-1]
        # iron cuffs torn from a wall, rag wraps
        n = (w - e) / np.linalg.norm(w - e); m = lerp(e, w, .84)
        c.tube([m - n * .06, m - n * .058, m + n * .045, m + n * .047], [.09, .118, .112, .085], iron, o + 1, seg=9, metal=.6, rough=.45, kind="metal", crease=40, cap=(False, False))
        studs(c, [(m + (x * math.sin(q) + np.cross(n, x) * math.cos(q)) * .114, x * math.sin(q) + np.cross(n, x) * math.cos(q)) for q in np.arange(5) * TAU / 5], .016, "#b9aa88", o + 1, 4)
        chainrun(c, [m + n * .05 + x * .1, m + n * .2 + x * .14 + V([0, -.06, 0]), m + V([g * .1, -.42, 0])], 2, .016, .042, o + 1, "#8a857c", 3, 5)
        bhand(c, g, "#8d9c90", 2.45, 280, .5, .12, nail="#3a352b", thick=1.25, tips="#4b4a40")
        # chain from the shoulder down the back to the ground
        pts = [B_.ray(o_, d_, .05)[0] for o_, d_ in (((g * .38, 4, .04), (0, -1, 0)), ((g * .38, 4, -.1), (0, -1, 0)), ((g * .36, ny - .06, -3), (0, 0, 1)), ((g * .34, cy + .1, -3), (0, 0, 1)))] + [V([g * .32, hy + .1, -.42]), V([g * .33, .5, -.5]), V([g * .36, .07, -.72]), V([g * .42, .04, -1.02])]
        pts = list(curve(pts, 30))
        chainrun(c, pts, 14, .019, .042, "torso_noarm", steel("#8a857c", RUST, .8, 14), 3, 5)
        c.tube([V([g * .42, .05, -1.0]), V([g * .44, .05, -1.12]), V([g * .5, .06, -1.17]), V([g * .56, .05, -1.1]), V([g * .53, .05, -1.03])], [.03, .03, .028, .022, .004], iron, (0,), seg=5, metal=.6, rough=.45, kind="metal", crease=80)

    # tram bumper: sprung beam with worn paint, bolts, coupling, two lamps
    by, bz = cy - .02, .52; n = 13; xs = np.linspace(-.8, .8, n); prof = ((.115, -.05), (.135, .0), (.12, .035), (.05, .062), (-.05, .062), (-.12, .035), (-.135, 0), (-.115, -.05)); m = len(prof); dent = lambda x, y: .05 * math.exp(-((x - .33) / .09) ** 2) + .03 * math.exp(-((x + .55) / .07) ** 2)
    zb = lambda x: bz - .2 * (abs(x) / .8) ** 2.2
    vs = [[x, by + y * (1 - .12 * (abs(x) > .79)), zb(x) + z - dent(x, y)] for x in xs for y, z in prof]; fs = []
    for i in range(n - 1):
        for j in range(m): a, b2 = i * m + j, i * m + (j + 1) % m; fs += [(a, b2, b2 + m), (a, b2 + m, a + m)]
    for i, r in ((0, 1), (n - 1, 0)): t_ = [(i * m, i * m + j + 1, i * m + j) for j in range(1, m - 1)]; fs += t_ if r == 0 else [x[::-1] for x in t_]
    vs, fs = np.array(vs), np.array(fs); ce = vs[fs].mean(1); no = np.cross(vs[fs[:, 1]] - vs[fs[:, 0]], vs[fs[:, 2]] - vs[fs[:, 0]])
    if ((ce - np.stack([ce[:, 0], np.full(len(ce), by), np.array([zb(x) for x in ce[:, 0]])], 1)) * no).sum() < 0: fs = fs[:, ::-1]
    c.add(vs, fs, steel("#6b5a4c", RUST, .9), "torso_noarm", crease=35, rough=.55, metal=.45, kind="metal")
    # hazard stripes: one leaning strip of paint each, so that their edges stay sharp
    w_ = .098; paint = {0: YEL, 1: "#24221f"}
    for k in range(-10, 10):
        P_ = np.zeros((3, 5, 3))
        for i in range(3):
            for j, (y, q, r_) in enumerate(((.139, -.05, .2), (.125, .035, .115), (.05, .067, .05), (-.05, .067, -.05), (-.121, .038, -.121))):
                x = min(.8, max(-.8, (k + i / 2) * w_ + r_ * .9)); P_[i, j] = [x, by + y, zb(x) + q - dent(x, y)]
        if np.ptp(P_[:, :, 0]) < .1 and abs(P_[1, 2, 0]) > .79: continue
        sheet(c, P_, lambda v, k=k: mix_(hexc(paint[k % 2]) * (.78 + .4 * vnoise(v, 9, 5))[:, None], "#7a4526", .85 * ss(.6, .72, vnoise(v, 11, 8))), "torso_noarm", .004, "none", out=[0, by, -1], kind="metal", metal=.2, rough=.45, crease=60)
    studs(c, [(V([x, by + y, zb(x) + .05 - dent(x, y)]), (0, 0, 1)) for x in (-.7, -.24, .24, .7) for y in (.08, -.08)], .022, "#a39a88", "torso_noarm", 6)
    dk = steel("#5b5854", RUST, .7)
    c.box([0, by - .02, bz + .12], [.17, .15, .15], dk, "torso_noarm", bevel=.02, metal=.6, rough=.5, kind="metal")
    c.lathe([(.06, 0), (.06, .05), (.12, .07), (.125, .1), (.09, .115), (.001, .09)], dk, "torso_noarm", [0, by - .02, bz + .17], (90, 0, 0), 14, metal=.6, rough=.4, crease=40, kind="metal")
    chainrun(c, [[.05, by - .1, bz + .2], [.0, by - .3, bz + .2], [-.05, by - .1, bz + .2]], 4, .013, .034, "torso_noarm", "#8a857c", 3, 5)
    for g in (1, -1):
        lit = g > 0; L = V([g * .43, by + .24, bz - .03]); R = rotm(84 if lit else 70, g * 6 if lit else -26, 0)
        c.lathe([(.001, -.17), (.05, -.16), (.085, -.1), (.1, -.02), (.118, .0), (.122, .03), (.112, .045), (.098, .035), (.09, .02)], steel("#b08a48" if lit else "#7d6a4a", "#4f7a68", .7), "torso_noarm", L, (84, 6, 0) if lit else (70, -26, 0), 12, rough=.35, metal=.6, crease=42, kind="metal")
        c.lathe([(.098, .03), (.075, .05), (.04, .062), (.001, .066)], (lambda v, L=L: lerp(hexc("#e6ffa8"), hexc("#7be825"), ss(.0, .1, np.hypot(v[:, 0] - L[0], v[:, 1] - L[1]))[:, None])) if lit else "#27332f", "torso_noarm", L, (84, 6, 0) if lit else (70, -26, 0), 12, rough=.1, crease=80, emis=1.0 if lit else 0, kind="glass"); raw(c)
        for a in ((0, .115), (math.pi / 2, .115)): c.tube([L + R @ V([math.sin(a[0]) * .105 * q, .05 + .035 * math.sqrt(max(0, 1 - q * q)), math.cos(a[0]) * .105 * q]) for q in (-1, -.5, .5, 1)], [.007] * 4, dk, "torso_noarm", seg=3, metal=.6, rough=.45, kind="metal", cap=(False, False))
        c.tube([L + V([0, -.09, -.06]), [g * .43, by + .1, bz - .1]], [.03, .035], dk, "torso_noarm", seg=6, metal=.6, rough=.5, kind="metal", cap=(False, False))
        c.tube([[g * .52, by, bz - .12], [g * .47, by, bz - .24], [g * .4, by + .0, bz - .4]], [.05, .05, .05], dk, "torso_noarm", seg=6, metal=.6, rough=.5, kind="metal")
        for i in range(1): c.lathe([(.05, 0), (.08, .008), (.08, .03), (.05, .038)], "#8a7a5e", "torso_noarm", [g * .505 - g * .02 * i, by, bz - .27 + i * .07], (90, 0, 0), 9, metal=.6, rough=.45, crease=40, kind="metal")
    # rail spikes driven into the back, plates stitched over old wounds
    for x, y, l in ((.12, ny + .1, .2), (-.2, ny + .02, .24), (.26, cy + .1, .18), (-.08, cy + .02, .16)):
        p, n_ = B_.ray((x, y, -3), (0, 0, 1)); d = n_ + V([x, .5, 0]); d /= np.linalg.norm(d)
        c.tube([p - d * .05, p + d * l * .85, p + d * l * .86, p + d * l], [.022, .026, .045, .042], iron, "torso_noarm", seg=4, metal=.6, rough=.45, kind="metal", crease=40)
        c.blob(ell(p, .05), 24, "#4e2a30", "torso_noarm", vox=.03, rough=.3, kind="flesh", crease=100)
    wound(c, B_.ray((-.3, ny - .02, -3), (0, 0, 1))[0], .085, "torso_noarm", n=(-.3, .3, -1)); wound(c, B_.ray((.06, cy + .22, -3), (0, 0, 1))[0], .07, "torso_noarm", n=(0, .2, -1))
    edges(c)
    spill(c, V([.43, by + .24, bz + .13]), .55, "#7dff2a", .8)
    for g in (1, -1): spill(c, P(g * .035, .0, .125), .13, "#7dff2a", .7)
    return c


@person
def choir():
    J = skel(2.1, sh=0.2, neck=0.09, leg=0.46)
    hy, cy = J[0][1], J[2][1]
    for s, o in ((1, 5), (-1, 8)):  # the arm chain is a second torso, neck and head
        J[o] = [s * 0.17, hy + 0.22, 0.03]; J[o + 1] = [s * 0.36, hy + 0.55, 0.06]; J[o + 2] = [s * 0.45, hy + 0.72, 0.08]
    c = Char("choir", J)
    ROBE, IVORY, GOLD, RED, MUD = "#3f5582", "#e9e4d0", "#d6a640", "#b0303a", "#6a5c44"
    silk = cloth(ROBE, MUD, .02, .38, .55, var=.16, streak=.16)
    # one great skirt for the three of them, deep pleats and a worked gold hem
    prof = [(hy + .5, .15, .1, 0), (hy + .3, .29, .195, 0), (hy + .1, .385, .26, 0), (hy - .16, .465, .36, 0), (hy - .46, .56, .455, 0), (.19, .66, .55, 0), (.185, .662, .552, 0), (.11, .682, .572, 0), (.04, .7, .585, 0)]
    N = 13
    def fold(a, u): k = ss(.12, .75, u); return 1 + (.012 + .062 * k) * pleat(a + .1 * math.sin(2 * a), N * 2, .6) + .025 * k * math.sin(3 * a + 1)
    def skirt(v): t = ((v[:, 1] < .188) & (v[:, 1] > .105))[:, None]; return np.where(t, hexc(GOLD) * (.62 + .5 * vnoise(v, 26, 2))[:, None], silk(v))
    b = "skirt0.5"
    S = coat(c, prof, skirt, b, seg=44, fold=fold, hemd=.1, power=2.0, cap=(False, True))
    # crimson stole down the front with gold bells worked on it
    G = np.array([[[x * (1 + .5 * v), lerp(hy + .24, .3, v) - .05 * (1 - abs(x) / .1) * (v > .99), 0] for v in (0, .2, .4, .6, .8, .93, .94, 1)] for x in (-.1, -.05, 0, .05, .1)])
    for i in range(5):
        for j in range(8): G[i, j] = S.ray((G[i, j][0], G[i, j][1], 3), (0, 0, -1), .03)[0]
    # keep it hanging flat across the pleats
    G[:, :, 2] = np.maximum(G[:, :, 2], G[:, :, 2].max(0) - .012)
    n0 = len(c.parts); sheet(c, G, lambda v: hexc(RED) * (.7 + .45 * vnoise(v, 8, 2))[:, None], b, .03, False, out=[0, 1, -3])
    q = c.parts[n0]; X = np.tile(np.repeat([1, 0, 0, 0, 1], 8), 2); Y = np.tile(np.tile([0, 0, 0, 0, 0, 0, 1, 1], 5), 2); q["c"] = mix_(q["c"], GOLD, np.maximum(X, Y) * .9)
    for i, y in enumerate((.8, .52)):
        z = np.interp(y, [.3, hy + .24], [G[2, 7, 2], G[2, 0, 2]]) + .012; k = 1.15 + .25 * i
        L = [(.012, .055), (.03, .04), (.036, .0), (.055, -.035), (0, -.035)]
        minibell(c, [0, y - .02, z + .035], .05 * k, b, GOLD, (8, 0, 0), 7)

    # middle singer's body, then the two leaning out
    torso(c, .215, .15, silk, hem=hy + .1, flare=1.25, waist=1.05, fold=.05, folds=6, seg=12, neck=.08, skirt=.1, kind="cloth", crease=80)
    for s, o in ((1, 5), (-1, 8)):
        a, e, w = J[o], J[o + 1], J[o + 2]; d = (e - a) / np.linalg.norm(e - a)
        c.tube([a - d * .12, a + (e - a) * .25, a + (e - a) * .6, e - d * .05, e + d * .02, w], [(.17, .13), (.185, .145), (.192, .14), (.175, .118), (.12, .09), (.065, .065)], silk, "armL" if s > 0 else "armR", seg=12, kind="cloth", crease=80, fold=lambda t, u: 1 + .05 * math.sin(5 * t) + .03 * math.sin(9 * t + u * 5))
        for i in range(4): studs(c, [(lerp(a, e, .3 + .2 * i) + V([-s * .02, 0, .135 + .008 * (i < 2)]), V([-s * .1, -.1, 1]))], .013, GOLD, o, 5)
    c.loft([([0, y, 0], a, d) for y, a, d in ((hy + .52, .222, .158), (hy + .44, .262, .185), (hy + .36, .285, .195))], lambda v: hexc(RED) * (.7 + .4 * vnoise(v, 9, 2))[:, None], "torso", seg=14, cap=(False, False), kind="cloth", crease=80)
    # bell rope that ties them into one, with hand bells
    pts = [S.at(a, hy + .2 + .03 * math.sin(a * 2 + 1), .035)[0] for a in np.linspace(-.1, TAU + .1, 23)]
    rope(c, pts, .027, "#d9c294", "torso", 4, cap=(False, False)); rope(c, [p + V([0, .05 + .008 * math.sin(i), .0]) for i, p in enumerate(pts)], .027, "#c23b45", "torso", 4, cap=(False, False))
    for a, l, r in ((.62, .16, .055), (.85, .27, .065), (-.7, .22, .06)):
        p = S.at(a, hy + .2, .05)[0]; q, n = S.at(a, hy + .2 - l, .05); rope(c, [p, lerp(p, q, .5) + n * .02, q], .012, "#d9c294", b, 3); minibell(c, q + V([0, -r * 1.3, .01]), r, b, GOLD, (0, 0, 6 if a > 0 else -8), 7)

    heads = [(4, 0, J[4] + V([0, .11, .03]), 1.25), (7, 1, J[7] + V([.04, .13, .03]), 1.15), (10, -1, J[10] + V([-.04, .13, .03]), 1.15)]
    for bo, s, hc, sc in heads:
        tl = -s * 24; M = rotm(0, s * 24, tl * .5); Q = lambda x, y, z: hc + M @ (V([x, y, z]) * sc)
        base = J[3] if bo == 4 else J[bo - 1] * .45 + J[bo] * .55; cb = (2, 3) if bo == 4 else bo - 1
        # surplice collar with a scalloped lace edge
        c.loft([(base + V([0, .05, 0]), .09, .09, 0, tl), (base + V([0, -.02, 0]), .17, .14, 0, tl), (base + V([-s * .03, -.12, 0]), .235, .185, 0, tl), (base + V([-s * .05, -.2, 0]), .256, .206, 0, tl)],
               lambda v, base=base: hexc(IVORY) * (.76 + .3 * vnoise(v * V([1, .3, 1]), 16, 3))[:, None], cb, seg=20, cap=(False, False), kind="cloth", crease=80, fold=lambda t, u: 1 + .05 * u * pleat(t, 11) - (.05 * abs(math.sin(11 * t)) if u > .95 else 0))
        # ruff
        n = 10; ns = n * 4; B0 = Q(0, -.128, -.012); P_ = np.zeros((ns + 1, 2, 3))
        for i in range(ns + 1):
            a = i / ns * TAU; z = math.sin(i * math.pi / 2)
            for j, r_ in enumerate((.06, .138)): P_[i, j] = B0 + M @ (V([math.sin(a + .03 * math.cos(i * math.pi / 2)) * r_, z * (.004 + .018 * j) - .012 * j + .01 * j * math.cos(a), math.cos(a + .03 * math.cos(i * math.pi / 2)) * r_]) * sc)
        for up in (1, -1):
            sheet(c, P_ + M @ V([0, .0025 * up, 0]), lambda v, B0=B0, up=up: hexc("#f6f1e2") * (.5 + .5 * ss(.06, .15, np.linalg.norm(v - B0, axis=1) / 1.2))[:, None] * (1 if up > 0 else .6), bo, .004, "none", out=B0 - V([0, 3 * up, 0]), crease=100)
        e_ = P_[:, 1] + (P_[:, 1] - B0) * .015; h_ = M @ V([0, .0055 * sc, 0]); sheet(c, np.stack([e_ - h_, e_ + h_], 1), GOLD, bo, .004, "none", out=B0, crease=100)
        # face
        kw = dict(teeth=5, tl=.9, lip=1.15, inner="#1d3a10", lips="#6d3a44", dark="#39434a", drop=lambda q: (q[:, 2] < -.02) | (q[:, 1] > .1), emis=.1, vein="#7d93a8")
        my, mh = -.078, .036
        if s == 0: visage(c, hc, sc, "#dcdccb", bo, M, tris=540, jaw=.86, chin=-.028, nose=1.0, hollow=1.5, cheek=1.1, mouth=(.0265, .041, -.085), lid=.8, slant=-.006, er=.0125, **kw); my, mh = -.085, .041
        elif s > 0: visage(c, hc, sc, "#cfd3c6", bo, M, tris=430, jaw=1.0, chin=-.018, nose=1.35, hollow=1.0, cheek=1.2, mouth=(.031, .034, my), lid=0, eyes=None, socket=.8, **kw); mh = .034
        else: visage(c, hc, sc, "#d3d6cb", bo, M, tris=430, jaw=.9, chin=-.022, nose=.8, hollow=1.3, mouth=(.0245, .037, my), lid=.42, slant=.004, brow=.8, er=.0125, **kw); mh = .037
        c.blob(ell(Q(0, my, .05), V([.026, mh * .96, .014]) * sc, (0, s * 24, 0)), 50, lambda v, q=Q(0, my, .07): lerp(hexc("#b4f05a"), hexc("#3c9412"), ss(.004, .036 * sc, np.linalg.norm((v - q) * V([1.3, .8, 1]), axis=1))[:, None]), bo, vox=.011 * sc, emis=1.0, crease=120); raw(c)
        # glowing tears, a blindfold, a cracked cheek mended with gold
        if s <= 0:
            for g in (1, -1): c.tube([Q(g * .034, -.004, .0875), Q(g * .038, -.03, .087), Q(g * .036, -.055, .078), Q(g * .035, -.09, .067)], [(.004, .003), (.0035, .003), (.003, .003), (.001, .001)], "#5cc01a", bo, seg=4, emis=.9, cap=(False, False), ref=tuple(M @ V([0, 0, 1]))); raw(c)
        if s < 0:
            for L in ([(-.05, .07, .064), (-.03, .05, .089), (-.036, .034, .092), (-.012, .03, .1)], [(-.03, .05, .089), (-.004, .058, .094)], [(-.052, -.02, .08), (-.062, -.045, .06), (-.048, -.07, .058)]): c.tube([Q(*p) for p in L], [.0035] * (len(L) - 1) + [.001], GOLD, bo, seg=4, metal=.8, rough=.25, kind="metal")
        if s > 0:
            for k_, (y, h) in enumerate(((.022, .014), (.002, .013))): c.tube([Q(math.sin(a) * .092, y + .008 * math.cos(a) + .004 * math.sin(a * 3 + k_), math.cos(a) * (.104 + .006 * k_) - .002) for a in np.linspace(-1.7, 1.7, 11)], [(.006 * sc, h * sc)] * 11, lambda v: hexc(RED) * (.65 + .6 * vnoise(v * V([1, 3, 1]), 26, 2))[:, None], bo, seg=5, ref=tuple(M @ V([0, 1, 0.01])), kind="cloth", crease=70, cap=(False, False))
        # hood with gold piping, open at the face
        fz = [(.074, .07, .106, .004), (.088, .079, .118, .006), (.062, .1, .136, .01), (.02, .115, .144, .012), (-.05, .116, .138, .01), (-.105, .09, .108, .0), (-.138, .045, .058, -.012)]
        ring = lambda z, rx, ry, y, m, i: [Q(math.sin(a) * rx * (1 + .025 * math.sin(4 * a + i * 1.3) * (i > 1)), y - .012 + math.cos(a) * ry * (1 + .05 * max(0, math.cos(a)) ** 6), z) for a in np.arange(m) * TAU / m]
        shell(c, [ring(*q, 16, i) for i, q in enumerate(fz)], cloth("#34466c", None, var=.2), bo, cap=True, kind="cloth", crease=80)
        shell(c, [ring(*q, 12, 0) for q in ((.076, .072, .108, .004), (.03, .1, .126, .01), (-.02, .09, .115, .01))], "#0d121b", bo, flip=True); raw(c)
        c.tube([Q(math.sin(a) * .078, -.006 + math.cos(a) * .117 * (1 + .05 * max(0, math.cos(a)) ** 6), .09) for a in np.linspace(-.12, TAU + .12, 18)], [.0075 * sc] * 18, GOLD, bo, seg=4, ref=tuple(M @ V([0, 0, 1])), cap=(False, False), kind="metal", metal=.6, rough=.35, crease=100)
        if s == 0: # a crown of organ pipes
            for i in range(-3, 4):
                a = i * .36; h = .15 - .022 * abs(i); p = Q(math.sin(a) * .122, .05 + math.cos(a) * .07, -.035); u_ = M @ V([math.sin(a) * .5, 1, -.1]); u_ /= np.linalg.norm(u_); r = (.0165 - .001 * abs(i)) * sc
                c.tube([p - u_ * .04, p + u_ * h * .36, p + u_ * h * .43, p + u_ * h * sc], [r * .7, r, r * .72, r * 1.05], lambda v: hexc(GOLD) * (.75 + .4 * vnoise(v, 20, 2))[:, None], bo, seg=6, cap=(False, True), kind="metal", metal=.75, rough=.28, crease=45)
                c.parts[-1]["c"][-1] = 0.03
            c.tube([Q(math.sin(a) * .125, .055 + math.cos(a) * .078, -.022) for a in np.linspace(-1.35, 1.35, 11)], [.0085 * sc] * 11, RED, bo, seg=5, kind="cloth", crease=80)
    # sleeves, hands and the open hymn book
    bk = V([0, cy - .17, .42]); R = rotm(26, 0, 0)
    for s in (1, -1):
        e, w = V([s * .29, cy - .19, .2]), V([s * .2, cy - .245, .32])
        c.tube([[s * .19, cy + .1, .08], [s * .26, cy - .02, .14], [s * .285, cy - .15, .2], e * .35 + w * .65 + V([0, -.02, 0]), w * 1.0], [(.08, .08), (.1, .09), (.105, .1), (.1, .125), (.105, .15)], silk, 2, seg=12, hem=.07, kind="cloth", crease=80, fold=lambda t, u: 1 + .06 * math.sin(3 * t + u * 8))
        d = (w - (e * .35 + w * .65)); d /= np.linalg.norm(d)
        c.tube([w - d * .035, w - d * .015, w + d * .006], [(.106, .15), (.111, .157), (.108, .152)], GOLD, 2, seg=12, cap=(False, False), kind="metal", metal=.55, rough=.35, crease=80)
        bhand(c, s, "#c3cdbf", 1.3, 170, .3, .0, nail="#6b6a58", at=(e, w - d * .02 + V([0, .005, 0])), bone=2)
    X = np.linspace(-1, 1, 11); hump = lambda x: .035 * math.exp(-((abs(x) - .3) / .32) ** 2) - .012 * (abs(x) < .05)
    sheet(c, [[bk + R @ V([x * .18, hump(x) + .008, z]) for z in (-.12, .12)] for x in X], lambda v: hexc("#f0e6c4") * (.8 + .2 * vnoise(v, 14, 2))[:, None], 2, .02, False, out=bk - R @ V([0, 3, 0]), crease=70, emis=.22)
    sheet(c, [[bk + R @ V([x * .192, hump(x) * .6 - .014, z]) for z in (-.132, .132)] for x in np.linspace(-1, 1, 7)], RED, 2, .014, True, out=bk - R @ V([0, 3, 0]), kind="leather", crease=50)
    for g in (-1, 1): # staves and notes
        for i in range(4): sheet(c, [[bk + R @ V([g * x * .18, hump(x) + .0105, -.085 + i * .055 + dz]) for dz in (0, .006)] for x in (.16, .4, .64, .88)], "#3a2a20", 2, .002, "none", out=bk - R @ V([0, 3, 0]))
        for i, (x, z) in enumerate(((.3, -.08), (.5, -.035), (.72, .02), (.4, .075))): c.lathe([(.009, 0), (.001, .003)], RED, 2, bk + R @ V([g * x * .18, hump(x) + .011, z]), (26, 0, 0), 5)
    edges(c)
    for bo, s, hc, sc in heads:
        M = rotm(0, s * 24, -s * 12); spill(c, hc + M @ (V([0, -.09, .15]) * sc), .3, "#7dff2a", .8)
    spill(c, bk + V([0, .28, .02]), .5, "#7dff2a", .35)
    return c


@person
def lamplighter():
    J = skel(2.85, sh=0.15, hip=0.07, up=0.31, fo=0.31, leg=0.55, neck=0.1, ang=22)
    c = Char("lamplighter", J)
    CO, BRASS, OCH, SOOT, TEAL = "#a08a62", "#c79a45", "#cf8f2e", "#24211e", "#4f9496"
    hy, cy, ny = J[0][1], J[2][1], J[3][1]
    s = 1.47; hc = J[4] + V([0, .105, .022]) * 1.45
    P = visage(c, hc, s, "#c2c9b8", 4, tris=790, jaw=.94, chin=-.022, nose=1.2, hook=0, hollow=1.35, cheek=1.15, brow=.9, mouth=(.036, .0105, -.076), teeth=9, tl=.95, lip=.9, lid=0, eyes=None, neck=(J[3] + V([0, -.03, 0]), .062), drop=lambda q: q[:, 1] > .082, emis=.09, dark="#33302a", tcol="#d8c98e",
               paint=lambda q, k: mix_(k, SOOT, .55 * ss(.5, .75, vnoise(q, 30, 5)) * ss(.0, -.06, q[:, 1])))
    brass = steel(BRASS, "#4f6a58", .55, 12, 3, .6)
    # goggles: the one bright thing on it
    for g in (1, -1):
        e = P(g * .037, .009, .088); r = (0, g * 16, 0); L = rotm(0, g * 16, 0)
        c.lathe([(.024 * s, -.016 * s), (.03 * s, -.01 * s), (.03 * s, .008 * s), (.034 * s, .01 * s), (.034 * s, .02 * s), (.026 * s, .022 * s), (.024 * s, .014 * s)], brass, 4, e, (90, 0, 0), 12, metal=.75, rough=.28, kind="metal", crease=42)
        q = c.parts[-1]; q["v"] = (q["v"] - e) @ L.T + e
        c.lathe([(.0245 * s, .013 * s), (.015 * s, .02 * s), (.0002, .0225 * s)], lambda v, e=e, L=L: lerp(hexc("#b8f268"), hexc("#56c414"), ss(.004, .036, np.linalg.norm(v - e - L @ V([-.004, .006, .03]), axis=1))[:, None]), 4, e, (90, 0, 0), 12, emis=1.0, rough=.1, crease=120, kind="glass"); raw(c)
        q = c.parts[-1]; q["v"] = (q["v"] - e) @ L.T + e
        studs(c, [(e + L @ V([math.cos(a) * .032 * s, math.sin(a) * .032 * s, .021 * s]), L @ V([0, 0, 1])) for a in (.8, 2.4, 3.9, 5.5)], .006, "#6d5a3a", 4, 4)
        c.tube([P(g * .066, .01, .078), P(g * .088, .016, .035), P(g * .092, .02, -.03), P(g * .05, .024, -.1), P(0, .025, -.115)], [(.005 * s, .013 * s)] * 5, "#5a3a24", 4, seg=5, ref=(0, 1, 0), kind="leather", crease=60, cap=(False, False))
    c.tube([P(-.012, .013, .106), P(0, .017, .11), P(.012, .013, .106)], [.005 * s] * 3, brass, 4, seg=5, metal=.7, rough=.3, kind="metal")
    locks(c, hc, s, "#8b8875", 14, .15, r=.012, a0=.42, a1=1.58, wave=.012, tip="#5d5a4c", out=.03)
    # stovepipe hat, dented and scorched, matches in the band
    t = P(0, .068, -.012); silk = lambda v: mix_(hexc("#5a5348") * (.75 + .5 * vnoise(v * V([1, .3, 1]), 14, 1))[:, None], SOOT, .8 * ss(t[1] + .3, t[1] + .42, v[:, 1] + .08 * vnoise(v, 14, 3)))
    br = [(.135, .153, .004), (.2, .22, -.006), (.245, .268, .012), (.25, .273, .022), (.244, .266, .026), (.2, .22, .01), (.137, .155, .02)]
    c.loft([(t + V([0, y, 0]), a, b, -5) for a, b, y in br], silk, 4, seg=20, cap=(False, False), kind="cloth", crease=70, fold=lambda a, u: 1 + (.03 * math.sin(3 * a + 1) if .3 < u < .8 else 0)); q = c.parts[-1]; q["v"][:, 1] += .022 * np.abs(q["v"][:, 0] / .24) ** 2
    cr = [(0, 0, 0, .138, .156, -5), (0, .08, 0, .137, .154, -5), (.004, .15, -.006, .13, .145, -7), (.012, .2, -.012, .136, .15, -9), (.024, .265, -.02, .134, .148, -12), (.038, .34, -.034, .152, .165, -17), (.048, .405, -.048, .165, .176, -22), (.05, .412, -.05, .155, .166, -22), (.044, .385, -.042, .14, .15, -20)]
    c.loft([(t + V([x, y, z]), a, b, q) for x, y, z, a, b, q in cr], silk, 4, seg=16, kind="cloth", crease=70, fold=lambda a, u: 1 - (.12 * max(0, math.cos(a - .7)) ** 5 if .3 < u < .55 else 0) - (.09 * max(0, math.cos(a + 1.4)) ** 6 if u > .7 else 0))
    c.loft([(t + V([0, y, 0]), a, b, -5) for y, a, b in ((.02, .138, .156), (.024, .146, .165), (.075, .145, .163), (.08, .137, .154))], OCH, 4, seg=18, cap=(False, False), kind="cloth", crease=50)
    for i, a in enumerate((.95, 1.1, 1.25)):
        p = t + V([math.sin(a) * .15, .03, math.cos(a) * .168]); u = V([math.sin(a) * .15, 1, .05 * i]); c.tube([p, p + u * (.12 + .012 * i)], [.005, .005], "#d9c79a", 4, seg=4, cap=(False, False)); c.blob(ell(p + u * (.125 + .012 * i), [.009, .013, .009]), 14, "#c63a26", 4, vox=.009, crease=100)

    # long coat: fitted, double row of buttons, hem burnt into strips
    wool = cloth(CO, "#6a5238", .6, 1.5, .5, var=.16, streak=.14); b = "skirt0.8"
    def wl(v): k = wool(v); return mix_(k, SOOT, ss(1.3, .95, v[:, 1] + .16 * (vnoise(v, 9, 4) - .5)) * .92)
    def fold(a, u):
        k = ss(.42, 1, u); q = 1 + (.03 + .11 * k) * pleat(a + .12 * math.sin(2 * a + 1), 10) * (.3 + .7 * k)
        return q * (1 - .4 * k * max(0, 1 - (min(a, TAU - a) / .26) ** 2))
    S = coat(c, [(ny + .02, .085, .085, 0), (ny - .05, .15, .115, -.006), (ny - .1, .215, .145, -.002), (ny - .22, .222, .165, .008), (cy + .02, .212, .165, .012), (cy - .2, .172, .135, .008), (hy + .1, .158, .125, 0), (hy - .05, .19, .15, 0), (hy - .25, .235, .185, 0), (hy - .45, .275, .215, 0), (hy - .65, .305, .24, 0), (.92, .33, .262, 0)], wl, b, seg=26, fold=fold, hemd=.1, cap=(True, False))
    # burnt strips hang from the hem
    ns = 9
    for i in range(ns):
        a0 = .32 + (TAU - .64) * i / ns; a1 = a0 + (TAU - .64) / ns * .96; l = .14 + .16 * abs(math.sin(i * 2.3)); m = (a0 + a1) / 2
        p0, p1, pm = S.at(a0, .93, -.012)[0], S.at(a1, .93, -.012)[0], S.at(m, .93, -.004)[0]; o = V([math.sin(m), 0, math.cos(m)])
        G = [[p0 + V([0, .02, 0]), p0 + o * .012 + V([0, -l * .5, 0]) + (p1 - p0) * .08, p0 * .55 + p1 * .45 + o * .01 + V([0, -l, 0])], [pm + V([0, .02, 0]), pm + o * .022 + V([0, -l * .5, 0]), p0 * .5 + p1 * .5 + o * .012 + V([0, -l * 1.04, 0])], [p1 + V([0, .02, 0]), p1 + o * .01 + V([0, -l * .5, 0]) - (p1 - p0) * .12, p0 * .42 + p1 * .58 + o * .01 + V([0, -l, 0])]]
        sheet(c, G, lambda v, l=l: mix_(hexc("#2b2622") * (.8 + .5 * vnoise(v, 20, 1))[:, None], "#ff7a1e", .95 * ss(.925 - l * .62, .925 - l, v[:, 1])), b, .01, True, out=[0, 1, 0], emis=lambda v, l=l: .75 * ss(.925 - l * .7, .925 - l, v[:, 1]))
    # waistcoat front, lapels, buttons
    patch(c, S, -.42, .42, ny - .1, hy + .02, lambda v: hexc(TEAL) * (.65 + .3 * vnoise(v, 9, 2) + .3 * (np.sin(v[:, 0] * 190) > .3))[:, None], b, 7, 5, .006, .02)
    studs(c, [S.at(0, y, .012) for y in np.linspace(ny - .2, hy + .1, 5)], .014, BRASS, b)
    for g in (1, -1):
        patch(c, S, g * .37, g * .44, ny - .1, .95, lambda v: hexc(OCH) * (.55 + .3 * vnoise(v, 12, 2))[:, None], b, 2, 6, .014, .03)
        G = np.array([[S.at(g * lerp(.36, x1, u), y + (.03 * u if y > ny - .2 else 0), .02 + .012 * u)[0] for y, x1 in ((ny - .04, .7), (ny - .14, 1.0), (ny - .17, .86), (ny - .22, 1.02), (cy - .02, .66), (cy - .18, .42))] for u in (0, .5, 1)]); sheet(c, G, lambda v: hexc("#4d4436") * (.8 + .4 * vnoise(v, 12, 2))[:, None], "torso_noarm", .02, False, out=[0, cy, -2])
        studs(c, [S.at(g * .6, y, .014) for y in (cy - .08, cy - .2, hy + .16)], .017, BRASS, b)
        patch(c, S, g * .55, g * 1.15, hy - .1, hy - .19, lambda v: wool(v) * 1.05, b, 4, 2, .02, .03); studs(c, [S.at(g * .85, hy - .165, .024)], .013, BRASS, b)
        bsleeve(c, g, (.078, .066, .062), wool, 9, .88, cuff=lambda v: hexc("#4d4436") * (.8 + .4 * vnoise(v, 12, 3))[:, None], trim=OCH, bell=1.05)
        bhand(c, g, "#b4bdac", 1.85, 235, .95 if g < 0 else .4, .35, nail="#2b2620", thick=.85, tips="#2a2520", thumb=.45 if g < 0 else 0)
        leg(c, g, (.095, .07, .06), tone("#4d4a44", .2, 9), seg=6, kind="cloth"); bboot(c, g, "#3d332b", 1.5, .4, tris=140, strap="#6b4a2c", metal=BRASS, cap="#5a4a3a")
        # elbow patch, wax run down the shoulder
        A = Surf(*[p for p in c.parts[-14:] if len(p["v"]) > 60][:1])
        for i, (x, z) in enumerate(((.17, .03),)): c.blob(U(ell([g * x, ny - .055 - .1 * (x - .1), z], [.035, .016, .034]), cone([g * (x + .02), ny - .07, z + .035], [g * (x + .03), ny - .16 - .03 * i, z + .075], .012, .009), cone([g * (x + .035), ny - .075, z], [g * (x + .06), ny - .15, z + .01], .011, .008), k=.012), 44, "#e2d4a8", "torso", vox=.012, rough=.3, crease=110, kind="flesh")
        candle(c, [g * .165, ny - .05, .02], .019, .05 if g > 0 else .075, "torso", False, 4, 7)
    # high collar and an ochre muffler
    muf = lambda v: hexc(OCH) * (.6 + .35 * vnoise(v, 12, 3) + .2 * (np.sin(v[:, 1] * 160 + v[:, 0] * 60) > 0))[:, None]
    for k_ in (0, 1):
        c.tube([[math.sin(a) * (.128 - .012 * k_), ny + .015 + .062 * k_ + .014 * math.sin(a * 3 + k_ * 2) - .022 * math.cos(a), math.cos(a) * (.124 - .01 * k_) + .008] for a in np.linspace(-.2, TAU + .2, 14)], [(.044 + .006 * math.sin(i * 2.3), .036) for i in range(14)], muf, (2, 3), seg=6, cap=(False, False), ref=(0, 1, 0), kind="knit", crease=90)
    G = np.array([[S.ray((x + .05 * v * v, ny - .02 - .5 * v, 3), (0, 0, -1), .045 + .01 * math.sin(v * 9))[0] for v in (0, .15, .35, .6, .85, 1)] for x in (.02, .055, .09)]); G[:, 0] += V([0, .03, .0]); sheet(c, G, muf, "torso_noarm", .016, True, out=[0, cy, -2], kind="knit", crease=70)
    for i in range(4): p = lerp(G[0, 5], G[2, 5], i / 3); c.tube([p, p + V([.004, -.05, .004])], [.009, .003], OCH, "torso_noarm", seg=4, kind="knit")
    c.loft([([0, y, 0], a, d) for y, a, d in ((hy + .1, .165, .13), (hy + .095, .176, .142), (hy + .035, .178, .145), (hy + .03, .167, .132))], lambda v: hexc("#6b4a2c") * (.7 + .5 * vnoise(v, 16, 2))[:, None], "torso", seg=20, cap=(False, False), crease=45, kind="leather", rough=.5)
    c.box([0, hy + .065, .15], [.085, .08, .016], brass, "torso", bevel=.005, metal=.75, rough=.3, kind="metal"); c.box([0, hy + .065, .157], [.05, .045, .012], "#2a221a", "torso", bevel=0)
    c.box([.12, hy - .0, .135], [.075, .09, .05], "#5a3a24", (0, 11), (0, 32, 0), .01, kind="leather"); c.box([.123, hy + .03, .137], [.08, .035, .056], "#7a5230", (0, 11), (0, 32, 0), .006, kind="leather")

    def lamp(p, r, bind, tilt=(0, 0, 0), lit=0.0):
        M = rotm(*tilt); q = lambda x, y, z: V(p) + M @ (V([x, y, z]) * r)
        kw = dict(rough=.38, metal=.7, crease=28, kind="metal")
        c.lathe([(a * r, b_ * r) for a, b_ in ((.3, -.1), (.52, .0), (.52, .08), (.42, .12))], brass, bind, p, tilt, 6, **kw)
        gl = lambda v: lerp(hexc("#d2ff7a"), hexc("#3f9a18"), ss(.05, .75, np.linalg.norm((v - q(0, .42, 0)) * V([1, .8, 1]), axis=1) / r)[:, None]) if lit else hexc("#51666a") * (.55 + .6 * vnoise(v, 18, 2))[:, None]
        c.lathe([(a * r, b_ * r) for a, b_ in ((.4, .1), (.47, .5), (.54, .95))], gl, bind, p, tilt, 6, rough=.08, crease=28, emis=lit, kind="glass")
        if lit: raw(c)
        c.lathe([(a * r, b_ * r) for a, b_ in ((.68, .9), (.7, .98), (.46, 1.16), (.2, 1.26), (.2, 1.4), (.27, 1.42), (.001, 1.52))], brass, bind, p, tilt, 6, **kw)
        for i in range(6): a = i * math.pi / 3; c.tube([q(math.sin(a) * .45, .08, math.cos(a) * .45), q(math.sin(a) * .575, .96, math.cos(a) * .575)], [.045 * r] * 2, "#5a4a2e", bind, seg=3, cap=(False, False), kind="metal", metal=.6, rough=.4)
        c.tube([q(math.sin(a) * .16, 1.58 + math.cos(a) * .14, 0) for a in np.linspace(0, TAU, 6)], [.03 * r] * 6, "#8d8a80", bind, seg=3, cap=(False, False), kind="metal", metal=.7, rough=.4)
    # the yoke of dead lamps on its back, one still holding a stolen flame
    c.tube([[-.34, cy + .27, -.24], [-.17, cy + .3, -.23], [0, cy + .275, -.225], [.17, cy + .3, -.23], [.34, cy + .27, -.24]], [.017, .022, .024, .022, .017], wood("#8a6a44", 4, 0), "torso_noarm", seg=6)
    for g in (1, -1): c.tube([[g * .1, cy + .28, -.225], [g * .115, ny - .04, -.12], [g * .115, ny - .035, .0], [g * .12, ny - .12, .165], [g * .13, cy + .04, .19], [g * .15, cy - .15, .14]], [(.022, .009)] * 6, "#5a3a24", "torso_noarm", seg=4, kind="leather", crease=40)
    for i, (x, dy, r, l) in enumerate([(-.3, -.26, .18, 0), (0.0, -.33, .21, .85), (.3, -.22, .17, 0)]):
        c.tube([[x, cy + .27, -.24], [x, cy + dy + r * 1.7, -.26]], [.007, .007], IRON, "torso_noarm", seg=3, cap=(False, False), kind="metal", metal=.6); lamp([x, cy + dy, -.27], r, "torso_noarm", (8, 0, (i - 1) * 8), l)
    lamp([.225, hy - .28, .05], .14, (0, 11), (0, 0, 8)); lamp([-.215, hy - .22, .08], .12, (0, 14), (0, 0, -8), .8)
    # the pole: hook to take a lamp down, snuffer to end it
    w = J[10]; a = V([w[0] - .01, w[1] - .12, w[2] + .03]); ax = V([-.03, .42, .9]); ax /= np.linalg.norm(ax); p0, p1 = a - ax * 1.15, a + ax * 1.75
    c.tube([p0, lerp(p0, a, .5), a, lerp(a, p1, .5), p1], [.022, .026, .025, .024, .021], lambda v: hexc("#8a6a44") * (.6 + .6 * vnoise(np.stack([v @ ax * 2, v[:, 0] * 40, v[:, 1] * 40 - v[:, 2] * 18], 1), 1, 4))[:, None], 10, seg=8)
    up = V([0, 1, 0]) - ax * ax[1]; up /= np.linalg.norm(up); sd = np.cross(ax, up)
    c.tube([p0 - ax * .04, p0 - ax * .03, p0 + ax * .09, p0 + ax * .1], [.012, .032, .032, .022], brass, 10, seg=8, metal=.7, rough=.3, kind="metal", crease=45)
    for q in (.16, 1.0): c.tube([a + ax * (q + z) for z in (-.03, -.025, .025, .03)], [.024, .034, .034, .024], brass, 10, seg=8, cap=(False, False), metal=.7, rough=.3, kind="metal", crease=45)
    c.tube([a + ax * (-.09 + .017 * i) for i in range(9)], [.031 if i % 2 else .036 for i in range(9)], "#6b4a2c", 10, seg=6, kind="leather", cap=(False, False), crease=80)
    irn = steel("#9a978c", "#5a3a26", .6)
    c.tube([p1 - ax * .16, p1 - ax * .14, p1 - ax * .02, p1 + ax * .04], [.022, .038, .036, .028], brass, 10, seg=8, metal=.75, rough=.28, kind="metal", crease=45)
    c.tube([p1 - ax * .05, p1 + ax * .16, p1 + ax * .28 - up * .03, p1 + ax * .345 - up * .12, p1 + ax * .31 - up * .24, p1 + ax * .2 - up * .3, p1 + ax * .08 - up * .25], [.027, .026, .027, .027, .024, .018, .003], irn, 10, seg=7, metal=.7, rough=.32, kind="metal", crease=70)
    c.tube([p1 + ax * .02, p1 + ax * .05 + up * .1, p1 + ax * .06 + up * .15], [.02, .018, .016], irn, 10, seg=6, metal=.7, rough=.35, kind="metal")
    k0 = p1 + ax * .06 + up * .13; c.tube([k0 + up * .05 + ax * .01, k0 + up * .02 + ax * .04, k0 - up * .0 + ax * .12, k0 - up * .02 + ax * .2, k0 - up * .02 + ax * .19], [.01, .03, .05, .085, .07], brass, 10, seg=10, metal=.75, rough=.28, kind="metal", crease=60, cap=(True, True)); c.parts[-1]["c"][-1] = .02
    edges(c)
    for g in (1, -1): spill(c, P(g * .037, -.004, .145), .2, "#7dff2a", .75)
    spill(c, V([0, cy - .25, -.38]), .45, "#7dff2a", .7); spill(c, V([-.24, hy - .17, .2]), .35, "#7dff2a", .7); 
    return c


@person
def marked():
    J = skel(2.2, sh=0.26, hip=0.13, leg=0.47, up=0.3, fo=0.31)
    J[8] = J[8] + V([-0.05, 0.02, 0]); J[9] = J[9] + V([-0.12, -0.06, 0]); J[10] = J[10] + V([-0.16, -0.18, 0.02])
    c = Char("marked", J)
    SK, RAW, BONE, CHALK, PAPER = "#b7c2be", "#8a3a48", "#e6dcbc", "#f4ecd6", "#ead9a8"
    hy, cy, ny = J[0][1], J[2][1], J[3][1]

    def flesh(red=0.0):
        def g(v):
            k = hexc(SK) * (.76 + .36 * vnoise(v, 6, 3))[:, None]
            k = mix_(k, "#7f7f96", .5 * ss(.04, 0, np.abs(vnoise(v, 8, 9) - .5)))
            inf = ss(-.08, -.5, v[:, 0] + .25 * (vnoise(v, 5, 13) - .5)) * .75 + red
            return mix_(k, RAW, inf * (.55 + .5 * vnoise(v, 11, 5)))
        return g
    s = 1.42; hc = J[4] + V([0, .105, .022]) * 1.4
    P = visage(c, hc, s, "#c3cdc8", 4, tris=1250, jaw=1.15, chin=-.016, nose=.75, hollow=1.5, cheek=1.35, brow=1.5, slant=-.012, mouth=(.036, .031, -.074), teeth=9, tl=1.35, lip=1.0, neck=(J[3] + V([0, -.04, 0]), .085), dark="#33363e", vein="#5b6a72", emis=.05, er=.0135,
               paint=lambda q, k: mix_(k, RAW, .22 * ss(-.02, -.09, q[:, 0] + .05 * (vnoise(q, 30, 2) - .5))))
    locks(c, hc, s, "#a9aa9c", 13, .11, r=.012, a0=.5, a1=1.5, top=.03, wave=.012, out=.025)
    # body: ribs, pecs, belly cords, swollen right shoulder
    f = U(ell([0, cy + .02, -.01], [.32, .27, .19]), ell([-.13, J[5][1] + .04, -.05], [.26, .17, .17]), cone([0, cy - .12, 0], [0, hy - .02, 0], .19, .18), ell(J[5] + V([.01, 0, 0]), .135), ell(J[8], [.21, .22, .21]), cone([.05, ny + .02, -.06], [.27, J[5][1] + .07, -.03], .09, .07), k=.055)
    f = U(f, ell([.135, cy + .1, .125], [.145, .095, .08], (0, 14, 8)), ell([-.14, cy + .11, .13], [.16, .11, .09], (0, -14, -8)), k=.022)
    f = U(f, *[ell([g * .055, cy - .14 - .085 * i, .165 - .008 * i], [.05, .036, .035]) for g in (1, -1) for i in range(3)], k=.022)
    f = sub(f, *[cone([g * .2, cy - .04 - .06 * i, .17], [g * .31, cy + .02 - .055 * i, .03], .007, .007) for g in (1, -1) for i in range(3)], cone([0, ny - .05, -.25], [0, hy + .1, -.21], .012, .012), k=.03)
    f = disp(f, lambda p: .009 * (vnoise(p, 12, 3) - .5))
    rblob(c, f, 1250, flesh(), "torso", vox=.019, rough=.55, kind="skin", crease=120, keep=lambda v: .7 * ss(0, .06, v[:, 2]), drop=lambda v: v[:, 1] < hy - .02)
    BD = Surf(c.parts[-1])

    # the mark: a chalk bell, thrown on thick, edges burning
    mx, my = .0, cy + .055
    def lay(pts, lift=.012): return [BD.ray((mx + x, my + y, 3), (0, 0, -1), lift)[0] for x, y in pts]
    prof = [(.13, .02), (.12, .05), (.09, .076), (.04, .09), (-.025, .1), (-.065, .125), (-.095, .168)]
    G = np.array([lay([(x * w, y) for x in (-1, -.6, -.2, .2, .6, 1)]) for y, w in prof])
    sheet(c, G, lambda v: hexc(CHALK) * (.8 + .25 * vnoise(v, 30, 2))[:, None], "torso", .014, False, out=[0, cy, -2], rough=.95, kind="plain", emis=.3)
    G = np.array([lay([(math.cos(a) * .034 * q, -.125 + math.sin(a) * .03 * q) for q in (.05, .6, 1)]) for a in np.linspace(0, TAU, 9)]); sheet(c, G, CHALK, "torso", .01, False, out=[0, cy, -2], rough=.95, kind="plain", emis=.3)
    out = [(w + .015, y + .004) for y, w in prof[:-1]] + [(.186, -.1)]
    for g in (1, -1): c.tube(lay([(g * x, y) for x, y in [(0, .152)] + out], .006), [.007] * 8, "#7be825", "torso", seg=4, emis=.95, cap=(False, False)); raw(c)
    c.tube(lay([(x, -.106) for x in np.linspace(-.186, .186, 7)], .004), [.006] * 7, "#7be825", "torso", seg=4, emis=.95, cap=(False, False)); raw(c)
    for x, l in ((-.12, .1), (-.03, .06), (.09, .13)): c.tube(lay([(x, -.09), (x + .004, -.09 - l * .6), (x, -.09 - l)], .003), [(.011, .006), (.008, .005), (.002, .002)], CHALK, "torso", seg=4, kind="plain", rough=.95)

    # torn trousers, rope belt, bounty tickets
    pant = cloth("#5f5a4c", "#463c30", .15, .8, .8, var=.2, streak=.16)
    S = coat(c, [(hy + .1, .2, .185, 0), (hy + .03, .222, .205, 0), (hy - .08, .245, .22, 0), (hy - .2, .262, .232, 0)], pant, "skirt0.8", seg=20, hemd=.05, cap=(False, False), fold=lambda a, u: 1 + .03 * pleat(a, 12) - (.12 * abs(math.sin(4.5 * a)) if u > .99 else 0))
    pts = [S.at(a, hy + .07 + .012 * math.sin(a * 2), .02)[0] for a in np.linspace(-.1, TAU + .1, 21)]
    for k_ in (0, 1): rope(c, [p + V([0, .036 * k_ - .02, 0]) for p in pts], .019, "#c2a26a", "torso", 5, cap=(False, False))
    for x, l in ((.05, .26), (.085, .2)): p = S.ray((x, hy + .06, 3), (0, 0, -1), .035)[0]; rope(c, [p, p + V([.01, -l * .5, .015]), p + V([.0, -l, .02])], .014, "#c2a26a", "skirt0.8", 5)
    for g in (1, -1):
        o = 11 if g > 0 else 14; a, k, ft = J[o], J[o + 1], J[o + 2]; lb = "legL" if g > 0 else "legR"
        end = .62 if g > 0 else .3
        pts = [a + V([0, .05, 0]), lerp(a, k, .12), lerp(a, k, .5), lerp(a, k, .88), lerp(k, ft, .08), lerp(k, ft, end * .6), lerp(k, ft, end)]
        c.tube(pts, [.135, .145, .122, .112, .115, .108, .118], pant, lb, seg=12, kind="cloth", crease=80, hem=.05, cap=(False, False), fold=lambda t, u, g=g: (1 + [0, .02, .03, .07, .07, .05, .03][int(round(u * 6))] * (math.sin(3 * t + u * 13 + g) + .6 * math.sin(5 * t - u * 9))) * (1 - (.22 * abs(math.sin(3.5 * t + g)) if u > .99 else 0)))
        L = Surf(c.parts[-1], ctr=(k[0], k[2])); patch(c, L, -.5, .55, k[1] + .1, k[1] - .09, lambda v: hexc("#7a3b34") * (.75 + .5 * vnoise(v, 14, 2))[:, None], lb, 4, 3, .01, .03)
        stitches(c, [L.at(x, k[1] + .085, .022)[0] for x in np.linspace(-.42, .5, 6)], "#d9c79a", lb, .005)
        f = U(cone(lerp(a, k, .9), lerp(k, ft, .35) + V([0, 0, -.02]), .06, .082), cone(lerp(k, ft, .35) + V([0, 0, -.02]), ft + V([0, .03, 0]), .08, .048), ell(ft + V([0, -.06, -.03]), [.045, .05, .05]), cone(ft + V([0, -.01, .02]), V([ft[0] + g * .012, .035, ft[2] + .14]), .05, .034), k=.03)
        toes = [(V([ft[0] + g * (-.036 + .024 * i) + g * .012, .03, ft[2] + .15 - .006 * i * i]), V([ft[0] + g * (-.044 + .03 * i) + g * .012, .022, ft[2] + .205 - .009 * i * i])) for i in range(4)]
        f = U(f, *[cone(p, q, .018, .015) for p, q in toes], k=.01)
        rblob(c, f, 290, lambda v: mix_(flesh()(v), "#4e463c", .7 * ss(.2, .0, v[:, 1])), lb, vox=.0165, rough=.6, kind="skin", crease=120, keep=lambda v: ss(.14, .06, v[:, 1]), drop=lambda v, k=k: v[:, 1] > k[1] - .03)
        for p, q in toes: c.tube([q + V([0, .008, -.004]), q + (q - p) * .55 + V([0, -.006, 0])], [(.013, .01), (.002, .002)], "#3a3028", o + 2, seg=4, kind="glass", crease=95, rough=.3)
    # good arm: wrapped wrist
    a, e, w = J[5], J[6], J[7]; d = e - a
    f = U(cone(a, e, .1, .072), ell(a + d * .5 + V([.01, 0, .04]), [.066, .12, .066], (0, 0, 30)), ell(a + d * .5 + V([0, 0, -.045]), [.064, .12, .06], (0, 0, 30)), cone(e, lerp(e, w, .35), .073, .084), cone(lerp(e, w, .35), w, .084, .05), k=.025)
    rblob(c, f, 230, flesh(), "armL", vox=.02, rough=.55, kind="skin", crease=120); bhand(c, 1, "#b39aa0", 1.7, 260, .45, .35, nail="#3a3028", tips="#5b4048")
    n = (w - e) / np.linalg.norm(w - e)
    c.tube([lerp(e, w, .55 + .055 * i) for i in range(8)], [.078 - .0022 * i + (.007 if i % 2 else 0) for i in range(8)], lambda v: hexc("#cbbf9f") * (.62 + .5 * vnoise(v, 14, 4))[:, None], 6, seg=8, cap=(False, False), kind="cloth", crease=70)
    # the overgrown arm: cords of muscle, split hide, growths
    a, e, w = J[8], J[9], J[10]; d = e - a; m1, m2 = lerp(e, w, .45), lerp(e, w, .8); z, x = V([0, 0, 1.0]), V([-1.0, 0, 0])
    f = U(cone(a, e, .16, .13), ell(a + d * .42 + z * .07 + x * .02, [.12, .19, .11], (0, 0, -34)), ell(a + d * .5 - z * .07, [.115, .18, .1], (0, 0, -34)), cone(e, m1, .14, .165), cone(m1, w, .165, .105), ell(lerp(e, w, .35) + x * .07 + z * .05, [.1, .19, .11], (0, 0, -20)), ell(lerp(e, w, .4) - x * .05 + z * .06, [.08, .17, .09], (0, 0, -20)), k=.035)
    f = U(f, *[ell(p, r_) for p, r_ in ((a + d * .15 + x * .13 + V([0, .06, .06]), .075), (a + d * .6 + x * .12 - z * .05, .06), (m1 + x * .14 + z * .02, .07), (e + x * .09 - z * .06, .075))], k=.03)
    f = disp(f, lambda p: .016 * (vnoise(p, 13, 6) - .5) + .004 * np.sin((p @ (d / np.linalg.norm(d))) * 12 + np.arctan2(p[:, 2], p[:, 0]) * 8))
    rblob(c, f, 620, flesh(.25), "armR", vox=.024, rough=.45, kind="flesh", crease=120); A = Surf(c.parts[-1])
    bhand(c, -1, "#8d4a52", 2.75, 420, .5, .6, nail="#e6dcbc", thick=1.35, tips="#5b1f2b")
    ctr = lambda t: lerp(a, e, t) if t <= 1 else lerp(e, w, t - 1)
    def on(t, q, l=.004): p = ctr(t); dr = x * math.cos(q) + z * math.sin(q) + V([0, .35 * math.cos(q), 0]); return A.ray(p + dr * 1.0, -dr, l)
    for L in ([(.2, .7), (.4, .95), (.55, .75), (.8, .95), (1.0, .7)], [(.4, .95), (.5, 1.35)], [(1.1, .5), (1.25, .75), (1.42, .5), (1.6, .8), (1.78, .65)], [(1.42, .5), (1.5, .15)], [(.3, -.6), (.6, -.3), (.8, -.6)]):
        pts = [on(t, q)[0] for t, q in L]; c.tube(pts, [(.017, .009)] + [(.02, .01)] * (len(L) - 2) + [(.004, .003)], "#74dd22", "armR", seg=4, emis=1.0, cap=(False, False)); raw(c)
    # bone horns with a ragged collar of skin
    for t, q, l in ((.02, .1, .3), (.42, -.1, .34), (.85, .1, .26), (1.2, -.15, .3), (1.55, .15, .24), (.2, -.7, .24), (.65, -.8, .22)):
        p, n_ = on(t, q); u_ = n_ + V([-.25, .75, -.1]); u_ /= np.linalg.norm(u_); r_ = .02 + .085 * l; bn = 8 if t <= 1 else 9
        c.tube([p - n_ * .03, p + n_ * .025, p + n_ * .03], [r_ * 1.5, r_ * 1.35, r_ * .9], RAW, bn, seg=7, kind="flesh", crease=90, rough=.35, cap=(False, False), fold=lambda th, u: 1 + .15 * math.sin(3 * th + u * 4))
        c.tube([p, p + n_ * l * .3 + u_ * l * .05, p + n_ * l * .45 + u_ * l * .3, p + n_ * l * .45 + u_ * l * .72], [r_, r_ * .85, r_ * .55, .003], lambda v, p=p, l=l: hexc(BONE) * (.5 + .55 * ss(0, l * .6, np.linalg.norm(v - p, axis=1)) + .12 * np.sin(np.linalg.norm(v - p, axis=1) * 190))[:, None], bn, seg=6, crease=80, rough=.35, kind="glass", cap=(False, False))
    # spine: plates with light in the gaps
    for i in range(7):
        y = hy + .12 + i * .115; p, n_ = BD.ray((0, y, -3), (0, 0, 1)); l = .13 + .07 * math.sin((i + .6) * .45)
        c.tube([p + V([0, -.02, .02]), p + V([0, .02, -l * .45]), p + V([0, .09, -l])], [(.042, .05), (.026, .036), (.003, .004)], lambda v, p=p: hexc(BONE) * (.55 + .5 * ss(0, .12, p[2] - v[:, 2]))[:, None], "torso_noarm", seg=6, crease=70, rough=.35, kind="glass", cap=(False, False))
        c.blob(ell(p + V([0, -.055, -.004]), [.05, .03, .022]), 22, "#74dd22", "torso_noarm", vox=.02, emis=1.0, crease=120); raw(c)
        for g in (1, -1): q_ = BD.ray((g * .1, y - .02, -3), (0, 0, 1), .003)[0]; c.tube([p + V([g * .03, -.045, .0]), q_, BD.ray((g * .15, y - .06, -3), (0, 0, 1), .0)[0]], [.009, .007, .002], "#74dd22", "torso_noarm", seg=3, emis=.9, cap=(False, False)); raw(c)
    # hunters' leavings: bounty tickets pinned on it, two bolts, a cut noose
    for x, y, rz, k_ in ((.2, cy - .05, 8, 1), (-.2, cy + .17, -14, 1.1)):
        M = rotm(0, 0, rz); q = lambda u, v: BD.ray((x + (M @ V([u, v, 0]))[0] * k_, y + (M @ V([u, v, 0]))[1] * k_, 3), (0, 0, -1), .016 + .03 * max(0, -v - .02) * 1.2)[0]
        sheet(c, [[q(u, v) for v in (.06, .02, -.03, -.08)] for u in (-.042, 0, .042)], lambda v: hexc(PAPER) * (.8 + .3 * vnoise(v, 24, 2))[:, None], "torso_noarm", .004, True, out=[0, y, -2], kind="plain", rough=.9)
        sheet(c, [[q(u, v) + V([0, 0, .004]) for v in (-.02, -.05)] for u in (-.02, .02)], "#b0303a", "torso_noarm", .002, "none", out=[0, y, -2]); sheet(c, [[q(u, v) + V([0, 0, .004]) for v in (.036, .026)] for u in (-.03, .03)], "#33261e", "torso_noarm", .002, "none", out=[0, y, -2])
        studs(c, [(q(0, .055) + V([0, 0, .006]), V([0, .3, 1]))], .01, IRON, "torso_noarm", 5)
    for x, y in ((.2, cy + .2), (.13, cy - .02)):
        p, n_ = BD.ray((x, y, -3), (0, 0, 1)); u_ = V([.25, .3, -1]); u_ /= np.linalg.norm(u_)
        c.tube([p - u_ * .03, p + u_ * .3], [.011, .011], wood("#8a6a44", 5, 2), "torso_noarm", seg=5); q = p + u_ * .3
        for t in (0, 2.1, 4.2): h_ = V([math.cos(t), math.sin(t), 0]); sheet(c, [[q - u_ * .1, q - u_ * .02], [q - u_ * .12 + h_ * .035, q - u_ * .01 + h_ * .035]], "#b0303a", "torso_noarm", .003, True, kind="plain")
    pts = [[math.sin(a) * .118, ny + .0 - .035 * math.cos(a) + .01 * math.sin(3 * a), math.cos(a) * .112 + .01] for a in np.linspace(.1, TAU + .5, 17)]; rope(c, pts, .02, "#c2a26a", (2, 3), 5, cap=(False, False))
    pts = [BD.ray((x_, y_, 3), (0, 0, -1), .022)[0] for x_, y_ in ((.06, ny - .05), (.12, ny - .11), (.175, ny - .18), (.2, ny - .26))]; rope(c, pts, .017, "#c2a26a", "torso_noarm", 5)
    edges(c)
    for g in (1, -1): spill(c, P(g * .035, .0, .125), .12, "#7dff2a", .7)
    spill(c, V([0, my - .02, .36]), .32, "#7dff2a", .4); spill(c, V([0, cy + .1, -.42]), .45, "#7dff2a", .55)
    for L in ((.4, .85), (1.3, .6)): p, n_ = on(*L); spill(c, p + n_ * .1, .28, "#7dff2a", .7)
    return c


@person
def dog():
    J = np.array([[0, .5, -.27], [0, .53, -.08], [0, .52, .16], [0, .58, .3], [0, .74, .4], [.09, .44, .2], [.09, .25, .16], [.09, .05, .2], [-.09, .44, .2], [-.09, .25, .16], [-.09, .05, .2], [.085, .46, -.28], [.09, .26, -.24], [.09, .06, -.32], [-.085, .46, -.28], [-.09, .26, -.24], [-.09, .06, -.32]], float)
    c = Char("dog", J)
    TAN, DK, CR = "#cf8f4c", "#5a3a26", "#f1e0ba"; H = J[4]
    f3 = V([1.4, 1, .55])
    lock = lambda p, d, l, r: (lambda p, d: U(cone(p, p + d * l * .5, r, r * .72), cone(p + d * l * .5, p + d * l + V([0, -.1 * l, 0]), r * .72, r * .12), k=.004))(V(p, float), V(d, float) / np.linalg.norm(d))
    W2 = lambda L: [lock(*(([g * p[0], p[1], p[2]], [g * d[0], d[1], d[2]], l, r))) for p, d, l, r in L for g in (1, -1)]

    def fur(v):
        n = vnoise(v * f3, 34, 2) * .6 + vnoise(v * f3, 70, 5) * .4; k = hexc(TAN) * (.72 + .5 * n)[:, None]
        sad = ss(.5, .59, v[:, 1] + n * .07) * ss(.36, .22, v[:, 2]) * ss(-.36, -.28, v[:, 2] + .06 * n)
        k = mix_(k, hexc(DK) * .9, sad * .92)
        return mix_(k, CR, np.maximum(ss(.42, .36, v[:, 1] + .04 * n) * (np.abs(v[:, 0]) < .1), ss(.24, .3, v[:, 2]) * ss(.62, .52, v[:, 1])) * .95)
    bd = U(ell([0, .5, .13], [.11, .14, .175]), ell([0, .52, -.08], [.092, .11, .2]), ell([0, .5, -.26], [.098, .118, .125]), cone([0, .55, .22], [0, .7, .36], .096, .068), *[ell(J[o] + V([g * .008, .01, 0]), [.045, .085, .065]) for o, g in ((5, 1), (8, -1))], *[ell(J[o] + V([g * .0, .0, .015]), [.05, .1, .085]) for o, g in ((11, 1), (14, -1))], k=.045)
    bd = disp(bd, lambda p: .006 * np.sin(p[:, 2] * 85 + np.sin(p[:, 1] * 50) * 1.5 + np.abs(p[:, 0]) * 60) * ss(.44, .5, p[:, 1]))
    # rough coat: chest, breeches, elbows and a ridge down the back, all part of the sculpt
    T_ = W2([((.03, .5, .285), (.25, -1, .25), .07, .022), ((.05, .45, .25), (.35, -1, .1), .07, .024), ((.07, .42, .03), (.2, -.35, -1), .06, .02), ((.09, .5, .02), (.25, -.5, -1), .07, .022), ((.085, .53, -.12), (.2, -.4, -1), .07, .022), ((.09, .43, -.32), (.12, -.9, -.3), .07, .022), ((.085, .5, -.345), (.15, -.7, -.7), .07, .022), ((.022, .615, .1), (.1, .25, -1), .07, .018), ((.02, .622, -.06), (.12, .25, -1), .075, .018), ((.022, .61, -.2), (.12, .2, -1), .07, .018), ((.05, .68, .3), (.3, -.6, -.7), .06, .02)])
    T_ += [lock((0, .54, .305), (0, -1, .3), .08, .024), lock((0, .43, .24), (0, -1, .0), .07, .024), lock((0, .625, .02), (0, .3, -1), .07, .018), lock((0, .625, -.14), (0, .3, -1), .075, .018)]
    bd = U(bd, *T_, k=.011)
    rblob(c, bd, 720, fur, (0, 1, 2, 3), vox=.0105, kind="fur", crease=100, rough=.85)
    BD = Surf(c.parts[-1])

    # head: broad skull, square whiskered muzzle, open smiling mouth
    m = lambda x, y, z, r, rot=(0, 0, 0): [ell(H + V([g * x, y, z]), r, (rot[0], g * rot[1], g * rot[2])) for g in (1, -1)]
    f = U(ell(H + V([0, .02, .025]), [.07, .066, .078]), *m(.036, -.008, .055, [.034, .036, .042]), k=.03)
    f = U(f, cone(H + V([0, -.002, .085]), H + V([0, -.008, .182]), .036, .027), *m(.014, -.018, .165, [.02, .02, .032]), *m(.032, .05, .085, [.02, .013, .018]), k=.018)
    f = sub(f, *m(.035, .029, .108, [.016, .014, .016]), ell(H + V([0, .03, .115]), [.01, .02, .022]), k=.01)
    f = U(f, cone(H + V([0, -.045, .05]), H + V([0, -.06, .148]), .024, .015), k=.008)
    f = sub(f, ell(H + V([0, -.041, .16]), [.05, .0065, .075], (10, 0, 0)), k=.003)
    # moustache, eyebrows, cheeks, beard and a forelock
    h_ = lambda p, d, l, r: (V(p) + H, d, l, r)
    B_ = [((.018, -.018, .182), (.55, -.8, .1), .036, .012), ((.026, -.016, .16), (.6, -.8, -.15), .044, .014), ((.031, -.012, .135), (.65, -.75, -.4), .044, .014), ((.022, .05, .094), (.35, .25, .9), .026, .0095), ((.036, .051, .09), (.7, .1, .7), .03, .0105), ((.054, .002, .055), (.55, -.6, -.6), .046, .017), ((.05, -.026, .045), (.4, -.8, -.5), .046, .017), ((.034, -.046, .05), (.25, -.9, -.4), .04, .015), ((.009, -.062, .135), (.1, -.95, .15), .034, .011)]
    f = U(f, *[lock(*h_((g * p[0], p[1], p[2]), (g * d[0], d[1], d[2]), l, r)) for p, d, l, r in B_ for g in (1, -1)], lock(*h_((0, -.064, .142), (0, -.95, .2), .042, .012)), lock(*h_((.004, .078, .035), (.1, .45, .9), .042, .015)), lock(*h_((-.014, .08, .02), (-.35, .7, .6), .04, .014)), lock(*h_((.018, .078, .018), (.4, .8, .3), .038, .014)), k=.006)

    def hc(v):
        q = v - H; n = vnoise(v, 40, 1); x = np.abs(q[:, 0]); k = hexc(TAN) * (.78 + .4 * n)[:, None]
        k = mix_(k, DK, .8 * ss(.075, .05, q[:, 2]) * ss(.01, .05, q[:, 1]) * ss(.012, .03, x + .01 * n))
        k = mix_(k, DK, .75 * np.exp(-(((x - .036) / .017) ** 2 + ((q[:, 1] - .03) / .015) ** 2)) * ss(.06, .09, q[:, 2]))
        k = mix_(k, CR, np.maximum.reduce([ss(.1, .125, q[:, 2] + .015 * n), ss(-.005, -.035, q[:, 1]), .9 * ss(.012, .004, x) * ss(.05, .09, q[:, 2])]))
        k = mix_(k, "#8a4a3a", .4 * ss(.02, .0, np.abs(q[:, 1] + .02)) * ss(.17, .19, q[:, 2]))
        return mix_(k, "#4a1f22", ss(.0085, .004, np.abs(q[:, 1] + .041 + (q[:, 2] - .16) * .17)) * ss(.085, .1, q[:, 2]))
    n0 = len(c.parts); rblob(c, f, 700, hc, 4, vox=.0062, kind="fur", crease=110, rough=.8, keep=lambda v: ss(.05, .09, v[:, 2] - H[2]))
    c.blob(U(ell(H + V([0, -.002, .205]), [.0185, .0145, .014]), *m(.011, -.006, .204, [.01, .009, .011]), k=.006), 50, "#191210", 4, vox=.0055, rough=.15, kind="glass", crease=120)
    sheet(c, [[H + V([x * w, y + .003 * (1 - x * x) * -1, z]) for w, y, z in ((.014, -.044, .12), (.0165, -.05, .165), (.017, -.066, .186), (.013, -.086, .188), (.006, -.095, .184))] for x in (-1, 0, 1)], lambda v: hexc("#e07a80") * (.85 + .3 * vnoise(v, 60, 2))[:, None], 4, .004, True, out=H + V([0, -.2, 0]), kind="flesh", rough=.25, crease=100)
    for g in (1, -1):
        e = H + V([g * .034, .03, .097]); lk = V([g * .35, .05, 1]) / 1.06
        c.blob(ell(e, .0135), 44, lambda v, e=e, lk=lk: mix_(np.tile(hexc("#7a4420"), (len(v), 1)), "#0d0705", ss(.0085, .006, np.linalg.norm(v - e - lk * .0125, axis=1))), 4, vox=.005, rough=.08, crease=130, kind="glass")
        for o_, r_, em in (((.002 * 1, .0055), .0036, .9), ((-.004, -.004), .0018, .5)): c.blob(ell(e + lk * .0128 + V([o_[0], o_[1], 0]), r_), 10, "#ffffff", 4, vox=.002 if r_ < .003 else .003, emis=em, crease=130); raw(c)
        # lids and brow tufts give it its look
        c.tube([e + V([-g * .013, .004, .006]), e + V([-g * .003, .0125, .011]), e + V([g * .009, .0095, .007]), e + V([g * .015, .0, -.001])], [.003, .0045, .004, .002], DK, 4, seg=4, crease=100, kind="fur")
        # ears: the left stands, the right flops over
        if g > 0: L = [(.045, .055, .0, .034), (.056, .095, .0, .033), (.062, .13, .004, .02), (.064, .158, .008, .003)]
        else: L = [(.046, .055, .0, .034), (.062, .092, .004, .035), (.078, .098, .032, .03), (.084, .07, .052, .018), (.084, .046, .056, .003)]
        P_ = [[H + V([g * x + u * w * .55, y, z + (.012 * (1 - u * u) * -1 if g > 0 else 0) + u * g * w * .3]) for x, y, z, w in L] for u in (-1, -.35, .35, 1)]
        sheet(c, P_, lambda v: hexc(DK) * (.85 + .6 * vnoise(v, 40, 1))[:, None], 4, .007, True, out=H + V([0, .08, -.4]) if g < 0 else H + V([0, .1, .4]), kind="fur", crease=90)
        q_ = c.parts[-1]; nn = len(q_["v"]) // 2
        q_["c"][nn:] = mix_(q_["c"][nn:], "#d99a86", np.full(nn, .7))

    for p in c.parts[n0:]: p["v"] = H + V([0, -.01, -.01]) + (p["v"] - H) * 1.13  # a big head on it is half the charm
    for g in (1, -1):
        for o, r in ((5 if g > 0 else 8, (.05, .038, .031, .028)), (11 if g > 0 else 14, (.07, .042, .031, .027))):
            a, k, ft = J[o], J[o + 1], J[o + 2]; toe = [ell(ft + V([t * .015, -.03, .042 - .004 * abs(t)]), [.0125, .0155, .02]) for t in (-1, 0, 1)]
            f = U(cone(a, k, r[0], r[1]), cone(k, ft + V([0, .01, 0]), r[2], r[3]), ell(ft + V([0, -.022, .012]), [.03, .026, .037]), k=.018); f = U(f, *toe, k=.004)
            f = U(f, *[lock((ft[0], y, lerp(ft[2], k[2], (y - ft[1]) / (k[1] - ft[1])) - .014), (0, -.8, -.6), .042, .014) for y in (.21, .16, .115)], lock((ft[0] + g * .02, .17, lerp(ft[2], k[2], .55)), (g * .25, -1, -.25), .05, .016), k=.009)
            rblob(c, f, 138, lambda v: mix_(hexc(TAN) * (.75 + .45 * vnoise(v * f3, 40, 3))[:, None], CR, ss(.2, .12, v[:, 1] + .04 * vnoise(v, 40, 4))), (o, o + 1, o + 2), vox=.0098, kind="fur", crease=110, keep=lambda v: ss(.09, .05, v[:, 1]))
            for t in (-1, 0, 1): c.tube([ft + V([t * .015, -.033, .058 - .004 * abs(t)]), ft + V([t * .015, -.042, .071 - .004 * abs(t)])], [.0045, .001], "#2a1d16", o + 2, seg=3, cap=(False, False))
    # flag of a tail
    T = [V(p) for p in ([0, .55, -.35], [0, .62, -.46], [.004, .72, -.535], [.008, .81, -.55], [.008, .875, -.52])]; t_ = [cone(T[i], T[i + 1], r, q) for i, (r, q) in enumerate(((.024, .025), (.025, .025), (.025, .022), (.022, .006)))]
    for i in range(8):
        t = .9 + i * .36; j = min(3, int(t)); d = T[j + 1] - T[j]; d /= np.linalg.norm(d); b_ = np.cross(d, V([1, 0, 0])); b_ = b_ if b_[2] < 0 else -b_; t_.append(lock(lerp(T[j], T[j + 1], t - j) + b_ * .008, b_ * .75 + d + V([.3 * (-1) ** i, 0, 0]), .075, .018))
    rblob(c, U(*t_, k=.012), 150, lambda v: mix_(hexc(DK) * (.85 + .5 * vnoise(v, 30, 1))[:, None], CR, ss(.79, .85, v[:, 1])), 0, vox=.0105, kind="fur", crease=110)
    # collar, buckle, bell
    pts = [[math.sin(t) * .087, .648 - math.cos(t) * .047, .3 + math.cos(t) * .08] for t in np.linspace(-.12, TAU + .12, 15)]
    c.tube(pts, [(.018, .009)] * 15, lambda v: hexc("#c23a2a") * (.8 + .3 * vnoise(v, 30, 2))[:, None], (3,), seg=4, ref=(0, 1, 0), cap=(False, False), kind="leather", crease=70, rough=.45)
    studs(c, [(V([math.sin(t) * .099, .648 - math.cos(t) * .047, .3 + math.cos(t) * .092]), V([math.sin(t), 0, math.cos(t)])) for t in (.7, 1.3, -.7, -1.3)], .0065, "#e8c46a", 3, 5)
    B0 = V([0, .54, .4]); c.tube([B0 + V([math.sin(a) * .01, .052 + math.cos(a) * .011, 0]) for a in np.linspace(0, TAU, 7)], [.003] * 7, "#e8c46a", 3, seg=3, cap=(False, False), kind="metal", metal=.7, rough=.3)
    c.lathe([(.001, .046), (.014, .042), (.021, .03), (.024, .014), (.033, .0), (.03, -.004), (.018, .01), (.001, .03)], lambda v: hexc("#d9a03c") * (.8 + .3 * vnoise(v, 60, 2))[:, None], 3, B0, (0, 0, 0), 8, metal=.75, rough=.25, kind="metal", crease=60)
    c.blob(ell(B0 + V([0, -.004, 0]), .009), 20, "#5a4020", 3, vox=.006, metal=.6, rough=.4, kind="metal", crease=120)
    edges(c, .4, .3)
    return c

