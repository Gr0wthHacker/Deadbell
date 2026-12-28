"""The Hushed, from drifter to mender. LO is the triangle target of each light crowd version."""
from cast import *  # noqa
from cast import BUILD, person  # noqa

GLOW = "#94f03c"     # their eyes
DARK = "#2a1418"     # inside a mouth or a wound
BLOOD = "#6b2a2c"
TOOTH = "#e6dfc0"


# ------------------------------------------------------------------ tools for the dead
def thin(v, f, tris, dense=None, sym=False):
    """collapse to a triangle count, keeping more where dense(v) is near 1"""
    me = bl_mesh(v, f); o = bpy.data.objects.new("o", me); bpy.context.scene.collection.objects.link(o)
    cur = sum(len(q) - 2 for q in f)
    if cur > tris:
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / cur; m.use_collapse_triangulate = True
        if sym: m.use_symmetry = True; m.symmetry_axis = "X"
        if dense is not None:
            g = o.vertex_groups.new(name="g")
            for i, w in enumerate(1 - 0.82 * np.clip(dense(np.asarray(v)), 0, 1)): g.add([i], float(w), "REPLACE")
            m.vertex_group = "g"; m.vertex_group_factor = 1.0
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles()
    vv = np.array([x.co[:] for x in e.vertices]); ff = np.array([t.vertices[:] for t in e.loop_triangles])
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    return vv, ff


def slope(f, p, e=0.003):
    g = np.stack([f(p + V(d) * e) - f(p - V(d) * e) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1)
    return g / np.maximum(1e-9, np.linalg.norm(g, axis=1))[:, None]


def curve(v, f):
    """how hollow (+) or raised (-) the surface is at each vertex"""
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n = np.zeros_like(v); s = np.zeros(len(v)); k = np.zeros(len(v))
    for i in range(3): np.add.at(n, f[:, i], fn)
    n /= np.maximum(1e-12, np.linalg.norm(n, axis=1))[:, None]
    for i in range(3):
        for a, b in ((f[:, i], f[:, (i + 1) % 3]), (f[:, (i + 1) % 3], f[:, i])):
            d = v[b] - v[a]; L = np.maximum(1e-9, np.linalg.norm(d, axis=1))
            np.add.at(s, a, (d * n[a]).sum(1) / L); np.add.at(k, a, 1)
    return s / np.maximum(k, 1)


class Dead(Char):
    """A Char whose sculpted parts keep the smooth normals of their field, with folds washed dark and edges brushed
    light, and whose crowd version is set part by part: lo is the triangle count there, 0 leaves the part out.
    low holds what is built anew for the crowd version: limbs and cloth as few-sided tubes."""

    def __init__(self, name, joints):
        super().__init__(name, joints); self.low = []

    def add(self, v, f, col, bind, lo=None, wash=0.55, field=None, **kw):
        super().add(v, f, col, bind, **kw)
        p = self.parts[-1]; p["lo"] = lo; p["field"] = field
        if wash and len(p["f"]) > 12:
            k = np.clip(curve(p["v"], p["f"]) * 1.6, -1, 1)
            p["c"] = np.clip(p["c"] * (1 - wash * np.maximum(k, 0) * 0.8 + wash * np.maximum(-k, 0) * 0.35)[:, None], 0, 1)
        return self

    def sculpt(self, f, tris, col, bind, vox=0.012, dense=None, sym=False, crease=100, wash=0.3, **kw):
        v, q = nets(f, vox); v, t = thin(v, q, tris, dense, sym)
        return self.add(v, t, col, bind, crease=crease, field=f, wash=wash, **kw)

    def lighter(self, target, keep=()):
        out = Dead(self.name + "_lo", self.J); L = []
        for p in self.parts:
            n = len(p["f"]); w = p.get("lo")
            if w is None: w = 0 if n < 90 else max(12, n // 7)
            if w: L.append((p, n, w))
        for f in self.low: f(out)
        new, out.parts, out.low = out.parts, [], []
        k = min(1, (target - sum(len(p["f"]) for p in new)) / max(1, sum(min(n, w) for _, n, w in L)) * 0.97)
        for p, n, w in L:
            w = int(w * k)
            if w >= n: out.parts.append(dict(p)); continue
            tol = max(0.012, 0.07 * (p["v"].max(0) - p["v"].min(0)).max())
            for t in (1, 1.5, 2.2, 3.5, 99):  # small shells can collapse into spikes: give those a little more
                v, f = (thin(p["v"], p["f"], max(4, int(w * t))) if w * t < n else (p["v"], p["f"]))
                if len(f) >= 4 and (v.max(0) - p["v"].max(0)).max() < tol and (p["v"].min(0) - v.min(0)).max() < tol: break
            near = np.array([np.argmin(((p["v"] - x) ** 2).sum(1)) for x in v])
            q = dict(p, v=v, f=f, c=p["c"][near], m=p["m"][near], W=p["W"][near], cr=max(p["cr"], 80)); q["c"] = np.clip(q["c"] * 1.06, 0, 1)
            out.parts.append(q)
        out.parts += new
        return out

    def finish(self, *a, **kw):
        self.low = []; geo = super().finish(*a, **kw); v, n = geo[0], geo[1]
        at = {}
        for i, x in enumerate(np.round(v, 7)): at.setdefault(tuple(x), []).append(i)
        for p in self.parts:
            f = p.get("field")
            if f is None: continue
            idx = np.array(sorted({i for x in np.round(p["v"], 7) for i in at.get(tuple(x), ())}))
            if not len(idx): continue
            g = slope(f, v[idx]); ok = (g * n[idx]).sum(1) > 0.35
            m = g[ok] * 0.85 + n[idx[ok]] * 0.15; n[idx[ok]] = m / np.linalg.norm(m, axis=1)[:, None]
        return geo


def fit(c, budget):
    """bring a character under its triangle budget: the big plain parts give way first, never the face"""
    big = [p for p in c.parts if len(p["f"]) > 70 and p["cr"] > 50 and not p.get("keep")]; n = sum(len(p["f"]) for p in c.parts); b = sum(len(p["f"]) for p in big)
    k = (budget - (n - b)) / b
    if k < 0.3: raise ValueError(f"{c.name}: {n - b} triangles in parts that must stay, {b} to share out")
    if k >= 1: return c
    for p in big:
        v, f = thin(p["v"], p["f"], int(len(p["f"]) * k) - 1); near = np.array([np.argmin(((p["v"] - x) ** 2).sum(1)) for x in v])
        p.update(v=v, f=f, c=p["c"][near], m=p["m"][near], W=p["W"][near]); p.pop("_bvh", None)
    return c


def settle(c, part, tris):
    """thin one part now and keep it so, before other things are laid on it"""
    p = c.parts[part]; v, f = thin(p["v"], p["f"], tris); near = np.array([np.argmin(((p["v"] - x) ** 2).sum(1)) for x in v])
    p.update(v=v, f=f, c=p["c"][near], m=p["m"][near], W=p["W"][near], keep=True); p.pop("_bvh", None)
    return part


def put(f, c, s=1.0, rot=(0, 0, 0)):
    """a field made round the origin, moved, sized and turned"""
    c = V(c, float); M = rotm(*rot); lo, hi = f.box
    q = np.array([[a[0], b[1], d[2]] for a in (lo, hi) for b in (lo, hi) for d in (lo, hi)]) @ M.T * s + c

    def g(p): return f(((p - c) @ M) / s) * s
    g.box = (q.min(0), q.max(0))
    return g


def bump(q, c, r): return np.exp(-(((q - V(c)) / V(r)) ** 2).sum(1))


def pallor(skin, seed=0, spot="#6d6a86", amt=0.3, vein=0.22):
    """cold skin: large bruised patches, fine veins, small speckle"""
    a, b = hexc(skin), hexc(spot)

    def g(v):
        t = (ss(0.52, 0.8, vnoise(v, 9, 11 + seed)) * amt)[:, None]
        k = np.abs(vnoise(v, 21, 4 + seed) - 0.5) < 0.035
        c = (a * (1 - t) + b * t) * (0.94 + 0.12 * vnoise(v, 34, 7 + seed))[:, None]
        return c * (1 - vein * k[:, None] * V([1, 0.75, 0.6]))
    return g


def face(c, skin, s=1.18, gape=0.6, jaw=1.0, w=1.0, sad=0.0, nose=1.0, eyes=GLOW, tris=900, lo=150, off=(0, 0, 0), rot=(0, 0, 0), nk=1.0, teeth=(6, 5), seed=0, stubble=None, beard=None, scalp=None, spot="#6d6a86", ears=1.0, extra=None, cut=None, gaunt=1.0, amt=0.3, eye=1.0, pale=0.07):
    """A dead face: sunk eyes with a glow far in, hollow cheeks, a jaw that hangs open. pale: how much light the skin gives back in the dark, so that the dead read as pallid and never as dark skinned. Returns head space: P(x, y, z) and its center."""
    h = c.J[4] + V([0, 0.105 * s, 0.022 * s]) + V(off, float); R = rotm(*rot)
    P = lambda x, y, z: h + R @ (V([x, y, z]) * s)
    o = 0.045 * gape; k = jaw
    f = U(ell((0, 0.024, -0.012), (0.082 * w, 0.096, 0.1)), ell((0, -0.018, 0.028), (0.063 * w, 0.06, 0.056)), k=0.04)
    f = U(f, ell((0, -0.047, 0.066), (0.034 * k, 0.022, 0.026)), k=0.022)
    jb = U(cone((0.058 * k, -0.026, 0.006), (0.052 * k, -0.07 - o * 0.7, 0.022), 0.017, 0.0155), cone((0.052 * k, -0.07 - o * 0.7, 0.022), (0.016 * k, -0.1 - o, 0.072), 0.0155, 0.016), ell((0, -0.103 - o, 0.075), (0.024 * k, 0.0155, 0.015)), k=0.014)
    jb = U(jb, cone((0.047 * w, -0.03, 0.052), (0.041 * k, -0.082 - o * 0.75, 0.046), 0.0085, 0.0085), k=0.012)
    f = U(f, mirror(jb), ell((0, -0.084 - o * 0.8, 0.03), (0.042 * k, 0.018, 0.044)), k=0.016)
    f = U(f, mirror(ell((0.048 * w, -0.015, 0.065), (0.025, 0.0125, 0.02), (0, 28, -14))), k=0.015)
    if nose: f = U(f, cone((0, 0.014, 0.088), (0, -0.017, 0.106 + 0.006 * nose), 0.0085, 0.012 * nose), mirror(ell((0.0105 * nose, -0.022, 0.098), (0.008, 0.0068, 0.009))), k=0.009)
    f = U(f, mirror(cone((0.011, 0.031 + 0.007 * sad, 0.09), (0.057 * w, 0.032 - 0.009 * sad, 0.064), 0.0105, 0.009)), k=0.013)
    if ears: f = U(f, mirror(sub(ell((0.087 * w, -0.004, -0.008), (0.0105, 0.027 * ears, 0.018), (0, 22, 0)), ell((0.096 * w, -0.002, 0.002), (0.007, 0.016 * ears, 0.009)), k=0.006)), k=0.006)
    f = sub(f, mirror(ell((0.033 * w, 0.0085, 0.092), (0.0225, 0.0175, 0.024), (0, 0, -8 * sad))), k=0.011)
    if gaunt: f = sub(f, mirror(ell((0.069 * w, -0.05 - o * 0.3, 0.052), V([0.017, 0.03 + o * 0.3, 0.03]) * (0.75 + 0.25 * gaunt))), mirror(ell((0.092 * w, 0.034, 0.045), (0.017, 0.03, 0.03))), k=0.014)
    if not nose: f = sub(f, mirror(ell((0.006, -0.012, 0.1), (0.006, 0.013, 0.014), (0, 0, 14))), k=0.004)
    if gape > 0: f = sub(f, ell((0, -0.071 - o * 0.52, 0.086), (0.0275 * k, 0.0105 + o * 0.6, 0.048)), k=0.008)
    n = (c.J[3] - h + V([0, -0.035, 0])) @ R / s
    f = U(f, cone(n, (0, -0.055, -0.016), 0.047 * nk, 0.044 * nk), k=0.022)
    f = U(f, mirror(cone((max(0.016, 0.02 * nk), n[1] + 0.012, n[2] + 0.034 * nk), (0.056, -0.045, -0.012), 0.0095, 0.0085)), k=0.014)
    if extra: f = U(f, extra, k=0.014)
    if cut: f = sub(f, cut, k=0.008)
    base = pallor(skin, seed, spot, amt)

    def col(v):
        q = ((v - h) @ R) / s; m = V([1, 1, 1]); a = np.abs(q); a[:, 1:] = q[:, 1:]
        cc = base(v)
        so = np.maximum(bump(a, (0.033 * w, 0.0085, 0.08), (0.021, 0.0165, 0.028)), 0)[:, None]
        cc = cc * (1 - so * V([0.72, 0.82, 0.74]))
        bag = bump(a, (0.036 * w, -0.012, 0.08), (0.02, 0.0075, 0.03))[:, None]; cc = cc * (1 - 0.32 * bag * V([0.6, 1, 0.7]))
        ho = bump(a, (0.06 * w, -0.052, 0.05), (0.02, 0.026, 0.03))[:, None]; cc = cc * (1 - 0.3 * ho * gaunt)
        rg = bump(a, (0.05 * w, -0.008, 0.085), (0.022, 0.008, 0.03))[:, None]; cc = cc * (1 + 0.12 * rg)
        tip = bump(a, (0, -0.02, 0.112), (0.014, 0.012, 0.014))[:, None]; cc = cc * (1 - 0.25 * tip * V([0.3, 1, 0.8]))
        if gape > 0:
            d = np.linalg.norm((q - V([0, -0.071 - o * 0.52, 0.086])) / V([0.0275 * k, 0.0105 + o * 0.6, 0.048]), axis=1)
            lip = (np.exp(-((d - 1.3) / 0.16) ** 2) * (q[:, 2] > 0.055))[:, None]; cc = cc * (1 - lip * V([0.42, 0.66, 0.6]))
            t = (ss(1.24, 1.08, d) * (q[:, 2] > 0.02))[:, None]; cc = cc * (1 - t) + hexc(DARK) * t
            run = (ss(0.55, 0.7, vnoise(v * V([1, 0.2, 1]), 70, 5 + seed)) * ss(-0.07 - o, -0.09 - o, q[:, 1]) * ss(0.045, 0.06, q[:, 2]) * (a[:, 0] < 0.026 * k))[:, None] * (1 - t); cc = cc * (1 - 0.75 * run) + hexc(BLOOD) * 0.75 * run
        if stubble:
            b = (ss(-0.035, -0.055, q[:, 1]) * ss(-0.005, 0.03, q[:, 2]) * ss(-0.15 - o, -0.13 - o, q[:, 1]))[:, None] * 0.5; cc = cc * (1 - b) + hexc(stubble) * b
        if beard:
            y_ = q[:, 1] + 0.016 * ss(0.05, 0.0, q[:, 2]) + 0.012 * (vnoise(v, 45, 2) - 0.5); b = ss(-0.05, -0.062, y_) * ss(-0.012, 0.008, q[:, 2]) * (1 - ss(-0.1, -0.115, q[:, 1]) * ss(0.056, 0.044, q[:, 2]))
            b = np.maximum(b, bump(a, (0.02, -0.043, 0.1), (0.02, 0.006, 0.02))) * (ss(1.24, 1.34, d) if gape > 0 else 1)
            b = np.clip(b, 0, 1)[:, None]; st = np.sin(q[:, 0] * 420 + q[:, 1] * 90 + 3 * np.sin(q[:, 1] * 60))[:, None]; cc = cc * (1 - b) + hexc(beard) * (0.85 + 0.3 * st) * b
        if scalp:  # hair color painted under the hair: (color, lowest y, the hollows that the hair leaves free)
            t = ss(scalp[1], scalp[1] + 0.012, q[:, 1])
            for e_, r_ in scalp[2]: t = t * ss(1.0, 1.07, np.linalg.norm((q - V(e_)) / V(r_), axis=1))
            cc = cc * (1 - t[:, None]) + hexc(scalp[0]) * 0.8 * t[:, None]
        return cc
    den = lambda v: (lambda q: ss(0.0, 0.05, q[:, 2]) * ss(0.075, 0.045, q[:, 1]) * ss(-0.17, -0.14, q[:, 1]))(((v - h) @ R) / s)
    c.sculpt(put(f, h, s, rot), tris, col, lambda v: neckhead(c, v, h, s, h[1] - (0.12 + o) * s), vox=0.0068 * s, dense=den, sym=not any(rot) and not cut, rough=0.55, kind="skin", lo=lo, emis=pale); c.parts[-1]["keep"] = True
    if gape > 0:  # the back of the mouth, facing out so that no edge light lifts it
        b = [P(0.0262 * k * math.sin(a), -0.071 - o * 0.52 + (0.0095 + o * 0.58) * math.cos(a), 0.066 - 0.012 * abs(math.sin(a))) for a in np.linspace(0, 6.283, 9)[:-1]]
        c.add(b + [P(0, -0.071 - o * 0.52, 0.06)], [(8, (i + 1) % 8, i) for i in range(8)], "#1d0c10", 4, lo=8, wash=0, rough=0.9)
    if gape > 0 and teeth:
        yt, yb = -0.0615 + 0.002, -0.0815 - o * 1.06
        for m, (y, ln, dy) in enumerate(((yt, 0.0135, -1), (yb, 0.0125, 1))):
            N = teeth[m]
            for i in range(N):
                u = (i + 0.5) / N * 2 - 1; r = (seed * 7 + i * 13 + m * 5) % 10 / 10
                if r > 0.86: continue
                x = u * 0.0225 * k; z = 0.0885 - 0.013 * u * u - 0.002 * m; b = P(x, y - dy * 0.004, z - 0.004); e = P(x + 0.002 * (r - 0.4), y + dy * ln * (0.7 + 0.5 * r), z)
                c.tube([b, e], [(0.0047 * s * k, 0.003 * s), (0.0034 * s * k, 0.002 * s)], hexc(TOOTH) * (0.75 + 0.3 * r), 4, seg=4, cap=(False, True), rough=0.4, wash=0, lo=0)
    if eyes:
        for g in (1, -1): c.sculpt(ell(P(g * 0.033 * w, 0.0075, 0.0715), 0.0098 * s * eye), 30, lambda v, g=g: hexc(eyes) * np.clip(0.35 + 0.75 * ss(0.0, 0.0095 * s, (v - P(g * 0.033 * w, 0.0075, 0.072)) @ (P(0, 0, 1) - h) / s), 0, 1)[:, None], 4, vox=0.005 * s, emis=0.9, rough=0.3, kind="glass", lo=0, wash=0); c.low.append(lambda q, g=g: q.tube([P(g * 0.033 * w, 0.0075, 0.07), P(g * 0.033 * w, 0.0075, 0.0885)], [0.0125 * s * eye, 0.0095 * s * eye], eyes, 4, seg=4, cap=(False, True), emis=0.9, wash=0))
    return P, h


def neckhead(c, v, h, s, y0=9.0):
    """the head turns whole, the neck bends"""
    t = ss(c.J[3][1] - 0.01, c.J[4][1] + 0.02 * s, v[:, 1])[:, None]
    fw = ss(0.02, 0.07, v[:, 2] - c.J[4][2])[:, None]; t = np.maximum(t, fw * ss(min(c.J[3][1] - 0.02, y0 - 0.05), min(c.J[3][1] + 0.05, y0 + 0.02), v[:, 1])[:, None])
    W = np.zeros((len(v), 17)); W[:, 4] = 1
    return W * t + c.w_near(v, (2, 3)) * (1 - t)


def paw(c, side, skin, s=1.12, tris=156, lo=34, curl=0.5, claw=0.4, seed=0, nails="#4b4040", glove=None, spread=1.0):
    """A hand with four separate fingers, big knuckles and dark tips, hung like cast.hand"""
    o = 7 if side > 0 else 10
    w, e = c.J[o], c.J[o - 1]; d = (w - e) / np.linalg.norm(w - e)
    f = V([0, 0, 1.0]) - d * d[2]; f /= np.linalg.norm(f); inn = np.cross(d, f) * side
    if inn[0] * side > 0: inn = -inn
    P = lambda a, b, h: w + (d * a + f * b + inn * h) * s
    M = np.stack([inn, d, f], 1)
    pz = cone(P(-0.012, 0, 0), P(0.02, 0, 0), 0.0225 * s, 0.026 * s); pm = U(cone(P(0.028, 0.017, 0), P(0.072, 0.024, 0.0), 0.02 * s, 0.0165 * s), cone(P(0.028, -0.012, 0), P(0.066, -0.026, 0.0), 0.02 * s, 0.0155 * s), cone(P(0.03, 0.003, 0), P(0.066, -0.001, 0), 0.0155 * s, 0.0135 * s), k=0.014 * s)
    parts = [pz, pm]; tips = []; g = 1.35 if glove else 1.0
    ln = 0.056 + 0.045 * claw
    for i in range(4):
        b = (0.034 - i * 0.0225) * spread; L = ln * (0.92, 1.06, 1.0, 0.78)[i]; cu = curl * (0.8 + 0.25 * i) * (1 + 0.25 * math.sin(seed * 3 + i * 2))
        k = P(0.076 - abs(i - 1.3) * 0.004, b, -0.002); m = P(0.076 + L * 0.55, b * (1.12 + 0.1 * claw), 0.008 + 0.014 * cu); t = P(0.076 + L * (1.12 - 0.3 * cu), b * (1.18 + 0.12 * claw), 0.014 + 0.048 * cu)
        parts += [cone(k, m, 0.0102 * s * g, 0.0088 * s * g), cone(m, t, 0.0094 * s * g, (0.0072 - 0.004 * min(1, claw)) * s * g)]; tips.append(t)
    a, b_, t = P(0.022, 0.026, 0.006), P(0.055, 0.056, 0.018), P(0.088, 0.062, 0.032)
    parts += [cone(a, b_, 0.0135 * s * g, 0.0105 * s * g), cone(b_, t, 0.0105 * s * g, 0.0065 * s * g)]; tips.append(t)
    base = pallor(skin, seed + 3, amt=0.2) if not glove else tone(glove, 0.2, 20)

    def col(v):
        cc = base(v)
        if glove: return cc
        q = np.min([np.linalg.norm(v - t, axis=1) for t in tips], axis=0); k = ss(0.034 * s, 0.008 * s, q)[:, None] * 0.8
        return cc * (1 - k) + hexc(nails) * k
    kd = dict(rough=0.6 if not glove else 0.8, kind="leather" if glove else "skin"); c.sculpt(U(*parts, k=0.006 * s), tris, col, o, vox=0.0068 * s, lo=0, **kd); c.parts[-1]["keep"] = True
    c.low.append(lambda q: q.tube([P(-0.01, 0, 0), P(0.06, 0.004, 0), P(0.1 + ln * 0.5, 0.004, 0.03 * curl + 0.01)], [(0.022 * s * g, 0.026 * s * g), (0.016 * s * g, 0.044 * s * g), (0.008 * s * g, 0.034 * s * g)], col, o, seg=4, cap=(False, True), ref=(0, 0, 1), crease=80, wash=0, **kd))
    c.low.append(lambda q: q.tube([P(0.03, 0.03, 0.006), P(0.085, 0.066, 0.03)], [0.014 * s, 0.006 * s], col, o, seg=3, cap=(False, True), crease=80, wash=0, **kd))


def limb(c, side, skin, r=(0.046, 0.034, 0.04, 0.024), tris=150, lo=30, seed=0, to=0.0):
    """Bare arm: small shoulder, bony elbow, lean forearm, wrist knob. to: where along the upper arm it starts"""
    o = 5 if side > 0 else 8; a, e, w = c.J[o], c.J[o + 1], c.J[o + 2]; F = w - e
    a = a + (e - a) * to; n = V([0, 0, -1.0]); out = V([side, 0, 0.0])
    f = U(cone(a, e, r[0], r[1]), cone(e, e + F * 0.3, r[1], r[2]), cone(e + F * 0.3, w + F * 0.04, r[2], r[3]), ell(e + n * r[1] * 0.7, r[1] * 0.62), ell(w - F * 0.03 + out * r[3] * 0.6 + n * 0.006, r[3] * 0.62), k=0.016)
    b = pallor(skin, seed)
    bn = "armL" if side > 0 else "armR"; cc = lambda v: b(v) * (1 - 0.25 * bump(v, e + n * r[1], (0.03, 0.035, 0.03)))[:, None]
    c.sculpt(f, tris, cc, bn, vox=0.0125, rough=0.6, kind="skin", lo=0, wash=0.12)
    if lo: c.low.append(lambda q: q.tube([a, e, e + F * 0.32, w + F * 0.02], [r[0], r[1] * 1.1, r[2] * 1.05, r[3] * 1.1], cc, bn, seg=5, cap=(False, False), kind="skin", rough=0.6, crease=85, wash=0))


def shank(c, side, skin, r=(0.072, 0.047, 0.052, 0.029), tris=170, lo=34, foot=True, seed=0, top=0.0, fs=1.0, toes=False):
    """Bare leg and foot, or from `top` along the thigh down. toes: each one its own piece, for legs with few triangles"""
    o = 11 if side > 0 else 14; a, k, f = c.J[o], c.J[o + 1], c.J[o + 2]; S = f - k
    a = a + (k - a) * top; x = f[0]
    F = [cone(a, k, r[0], r[1]), cone(k, k + S * 0.3 + V([0, 0, -0.016]), r[1] * 0.92, r[2]), cone(k + S * 0.3 + V([0, 0, -0.016]), f, r[2], r[3]), ell(k + V([0, 0.0, r[1] * 0.62]), r[1] * 0.66), cone(k + S * 0.15 + V([0, 0, 0.024]), f + V([0, 0.03, 0.012]), 0.017, 0.014)]
    if foot:
        G = lambda dx, y, z: V([x + dx * side * fs, y * fs, f[2] + z * fs])
        F += [cone(G(0, 0.055, 0.005), G(0.004, 0.034, 0.09), 0.031 * fs, 0.02 * fs), ell(G(0, 0.03, -0.028), (0.025 * fs, 0.03 * fs, 0.026 * fs)), ell(G(0.006, 0.02, 0.095), (0.041 * fs, 0.018 * fs, 0.03 * fs))]
        F += [cone(G(-0.022 + i * 0.0175, 0.018, 0.108 - i * 0.003), G(-0.026 + i * 0.0195, 0.0125, 0.142 - i * 0.009), 0.0105 * fs, 0.009 * fs) for i in range(4)]
    b = pallor(skin, seed + 1)

    def col(v):
        cc = b(v); kn = bump(v, k + V([0, 0, 0.04]), (0.035, 0.035, 0.03))[:, None]; cc = cc * (1 - 0.28 * kn * V([0.4, 1, 0.8]))
        t = (ss(0.2, 0.02, v[:, 1]) * (0.35 + 0.4 * vnoise(v, 22, 2)))[:, None]; return cc * (1 - t) + hexc("#4c453c") * t
    bn = "legL" if side > 0 else "legR"; c.sculpt(U(*F, k=0.013), tris, col, bn, vox=0.0115, rough=0.6, kind="skin", lo=0)
    if foot and toes:
        for i in range(5): z = 0.112 - i * 0.006; g = 0.0135 - i * 0.0014; c.tube([G(-0.025 + i * 0.0145, 0.02, z), G(-0.029 + i * 0.0165, 0.02 - i * 0.001, z + 0.022), G(-0.031 + i * 0.0175, 0.011, z + 0.041 - i * 0.002)], [(g, g * 0.95), (g * 1.05, g * 0.85), (g * 0.7, g * 0.5)], col, o + 2, seg=4, ref=(0, 1, 0), kind="skin", rough=0.6, crease=85, wash=0, lo=0)
    if lo: c.low.append(lambda q: q.tube(([a] if top < 0.8 else []) + [k + V([0, 0.02, 0.004]), k + S * 0.32 + V([0, 0, -0.01]), f + V([0, -0.01, 0])], ([r[0]] if top < 0.8 else []) + [r[1] * 1.08, r[2] * 1.1, r[3] * 1.15], col, bn, seg=5, cap=(False, False), kind="skin", rough=0.6, crease=85, wash=0))
    if lo and foot: c.low.append(lambda q: q.tube([V([x, 0.05, f[2] - 0.045 * fs]), V([x, 0.03, f[2] + 0.05 * fs]), V([x + 0.006 * side, 0.016, f[2] + 0.14 * fs])], [(0.026 * fs, 0.045 * fs), (0.036 * fs, 0.03 * fs), (0.038 * fs, 0.012 * fs)], col, bn, seg=4, ref=(0, 1, 0), kind="skin", rough=0.6, crease=60, wash=0))


def shoe(c, side, col, s=1.05, top=0.1, tris=150, lo=30, sole="#201b19", w=1.0, toe=None, laces=None):
    """Leather shoe or boot with a welt, a heel and creases over the toes"""
    o = 13 if side > 0 else 16; a, k = c.J[o], c.J[o - 1]; x = a[0]
    P = lambda dx, y, z: V([x + dx * s * side, y * s, a[2] + z * s]); up = a + (k - a) * min(1, top / max(0.1, (k - a)[1]))
    f = U(ell(P(0.004, 0.046, 0.1), V([0.043 * w, 0.032, 0.066]) * s), ell(P(0, 0.052, -0.012), V([0.037 * w, 0.045, 0.045]) * s), cone(P(0, 0.07, 0.03), P(0, 0.06, 0.06), 0.034 * s * w, 0.032 * s * w), cone(P(0, 0.07, 0.0), up, 0.041 * s * w, 0.05 * s * w), k=0.026 * s)
    f = U(f, rbox(P(0.004, 0.017, 0.062), V([0.047 * w, 0.0085, 0.108]) * s, 0.008 * s), rbox(P(0, 0.012, -0.022), V([0.037 * w, 0.014, 0.034]) * s, 0.006 * s), k=0.004 * s)

    def g(v):
        cc = hexc(col) * (0.82 + 0.34 * vnoise(v, 24, 8))[:, None]; z = (v[:, 2] - a[2]) / s; y = v[:, 1] / s
        if toe: cc = np.where((z > 0.115)[:, None] & (y > 0.026)[:, None], hexc(toe), cc)
        cc = cc * (1 - 0.3 * np.exp(-((z - 0.07) / 0.008) ** 2) * (y > 0.05))[:, None]
        t = ss(0.03, 0.025, y)[:, None]; cc = cc * (1 - t) + hexc(sole) * t
        m = (ss(0.12, 0.02, v[:, 1]) * vnoise(v, 15, 3) * 0.55)[:, None]; return cc * (1 - m) + hexc("#5d5344") * m
    c.sculpt(f, tris, g, (o - 1, o), vox=0.0105 * s, rough=0.5, kind="leather", lo=lo)
    if laces:
        for i in range(3): c.tube([P(-0.018, 0.094 - i * 0.013, 0.05 + i * 0.014), P(0.018, 0.09 - i * 0.013, 0.053 + i * 0.014)], [0.0035 * s] * 2, laces, o, seg=3, wash=0, lo=0)


def garment(c, prof, col, bind="torso", seg=22, rows=13, disp=None, holes=(), rag=0.0, ragn=5, sq=2.25, lo=150, slit=None, hemin=True, seed=0, kind="cloth", rough=0.9, crease=80, shade=1.0, dark=0.35, top=False, coarse=False, **kw):
    """Cloth round the body. prof: (y, rx, rz[, z0[, x0]]) from top to hem. disp(t, y) pushes in or out, meters, and is
    painted too. holes: (angle, y, half width m, half height m). t is 0 in front and +90 degrees at the character's left."""
    p = np.array([list(q) + [0] * (5 - len(q)) for q in prof], float); yy = np.linspace(0, 1, rows)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1))]); L /= L[-1]
    # keep every given ring, fill in between
    u = np.unique(np.concatenate([L, yy])); keep = [u[0]]
    for x in u[1:]:
        if x - keep[-1] > 0.35 / rows: keep.append(x)
        elif x in L: keep[-1] = x if keep[-1] not in L else keep[-1]
    u = np.array(keep)
    if coarse: u = L[np.unique([0] + [int(round(x)) for x in np.linspace(min(2, len(p) - 1), len(p) - 1, rows - 1)])]
    G = np.stack([np.interp(u, L, p[:, i]) for i in range(5)], 1); n = len(u)
    T = np.linspace(-math.pi, math.pi, seg, endpoint=False) + math.pi / seg
    TT, UU = np.meshgrid(T, np.arange(n)); TT = TT.copy(); Y = G[UU, 0].copy()
    if rag:
        r = np.abs(np.sin(TT * ragn + seed)) * 0.6 + 0.4 * np.abs(np.sin(TT * (ragn * 2.3) + seed * 2)); Y[-1] += (rag * r[-1]); Y[-2] = np.maximum(Y[-2], Y[-1] + 0.012)
    H = []
    for t0, y0, wt, hy in holes:
        i0 = np.argmin(np.abs(G[:, 0] - y0)); R0 = (G[i0, 1] + G[i0, 2]) / 2
        rho = lambda: (lambda a, b: (np.hypot(a, b) / (1 + 0.22 * np.sin(np.arctan2(b, a) * 5 + seed + t0)), a, b))(((TT - math.radians(t0) + math.pi) % (2 * math.pi) - math.pi) * R0 / wt, (Y - y0) / hy)
        d, a, b = rho(); m = (d > 0.6) & (d < 1.45); k = np.where(m, 1 / np.maximum(d, 1e-6), 1)
        TT += (a * k - a) * wt / R0; Y += (b * k - b) * hy; H.append(rho()[0] <= 1.02)
    s, co = np.sin(TT), np.cos(TT); s = np.sign(s) * np.abs(s) ** (2 / sq); co = np.sign(co) * np.abs(co) ** (2 / sq)
    D = disp(TT, Y) if disp else np.zeros_like(TT)
    X = np.interp(-Y, -G[:, 0], G[:, 1]) if np.all(np.diff(G[:, 0]) < 0) else G[UU, 1]; Z = np.interp(-Y, -G[:, 0], G[:, 2]) if np.all(np.diff(G[:, 0]) < 0) else G[UU, 2]
    x = s * (X + D) + G[UU, 4]; z = co * (Z + D) + G[UU, 3]
    vs = np.stack([x, Y, z], -1).reshape(-1, 3); inn = np.stack([s * (X + D - 0.007) + G[UU, 4], Y, co * (Z + D - 0.007) + G[UU, 3]], -1).reshape(-1, 3)
    F, B_ = [], []; near = np.zeros((n, seg), bool)
    for h in H: near |= h
    for i in range(n - 1):
        for j in range(seg):
            jj = (j + 1) % seg
            if slit is not None and slit[0] < j + 0.5 - seg / 2 < slit[1] and G[i, 0] < slit[2]: continue
            a, b, d, e = i * seg + j, i * seg + jj, (i + 1) * seg + j, (i + 1) * seg + jj
            for tr in (((a, d, e), (a, e, b)) if (i + j) % 2 else ((a, d, b), (b, d, e))):
                if any(all(h.reshape(-1)[q] for q in tr) for h in H): continue
                F.append(tr)
                if (hemin and i >= n - 3) or (top and i < 1) or any(near.reshape(-1)[q] for q in tr): B_.append(tr[::-1])
    nv = len(vs); vs = np.concatenate([vs, inn]); F = np.array(F + [tuple(q + nv for q in t) for t in B_])
    used = np.unique(F); mp = -np.ones(len(vs), int); mp[used] = np.arange(len(used))
    amp = max(1e-6, np.abs(D).max()); DD = np.concatenate([D.reshape(-1), D.reshape(-1)])[used] / amp; out = used < nv
    edge = np.concatenate([near.reshape(-1), near.reshape(-1)])[used]

    def cc(v):
        k = col(v) if callable(col) else np.tile(hexc(col), (len(v), 1))
        k = k * (1 + (0.16 * shade * DD if disp else 0))[:, None] if disp else k
        k = np.where(edge[:, None], k * 0.72, k)
        return np.where(out[:, None], k, k * dark)
    if lo: c.low.append(lambda q: garment(q, prof, col, bind, max(6, lo // 14), 5 if len(prof) > 6 else 3, disp, (), rag, ragn, sq, 0, None, False, seed, kind, rough, crease, shade, dark, coarse=True, **kw))
    return c.add(vs[used], mp[F], cc, bind, kind=kind, rough=rough, crease=crease, lo=0, **kw)


def folds(n=5, a=0.008, y0=1.0, y1=0.5, sag=0.006, seed=0, pull=()):
    """drapery: upright folds that grow from y0 down to y1, slack rolls across, and creases that run to pull points (angle, y, size)"""
    def f(t, y):
        g = ss(y0, y1, y); d = a * g * (np.sin(t * n + seed + 0.8 * np.sin(y * 7 + seed)) + 0.5 * np.sin(t * (n * 2 + 1) + seed * 2))
        d = d + sag * np.sin(y * 62 + 2.2 * np.sin(t * 2 + seed) + seed) * (0.45 + 0.55 * np.sin(t * 1.5 + seed * 3 + y * 5) ** 2)
        for t0, yy, k in pull:
            dt = (t - math.radians(t0) + math.pi) % (2 * math.pi) - math.pi; r = np.hypot(dt * 0.16, y - yy); d = d + k * np.sin(np.arctan2(y - yy, dt * 0.16) * 9) * np.exp(-((r - 0.07) / 0.05) ** 2)
        return d
    return f


def grime(col, seed=0, low="#5a5040", stains=(), var=0.1, y0=0.75, seam=None, amt=0.6):
    """garment color with wear, dirt from the ground up and stains: (center, radius, color)"""
    a, b = hexc(col), hexc(low)

    def g(v):
        c = a * (1 - var + 2 * var * vnoise(v, 8, 3 + seed))[:, None] * (0.95 + 0.1 * vnoise(v, 40, seed))[:, None]
        t = (ss(y0, 0.1, v[:, 1]) * amt * (0.5 + 0.7 * vnoise(v, 12, 5 + seed)))[:, None]; c = c * (1 - t) + b * t
        for p, r, k in stains:
            d = np.linalg.norm((v - V(p)) * V([1, 0.7, 1]), axis=1) / r + 0.7 * (vnoise(v, 20, 8 + seed) - 0.5); t = (ss(1.05, 0.65, d) * 0.85)[:, None]; c = c * (1 - t) + hexc(k) * t
        if seam: c = c * (1 - 0.4 * (seam(v))[:, None])
        return c
    return g


def arm(c, side, r=(0.068, 0.056, 0.048), col=TINT, to=0.93, seg=9, fold=0.1, rag=0.0, lo=36, flare=1.0, seed=0, tint=0.9, kind="cloth", **kw):
    """Sleeve with bunched elbow and wrinkles. to is measured along the whole arm from the elbow: below 0 it ends on the upper arm"""
    o = 5 if side > 0 else 8; a, e, w = c.J[o], c.J[o + 1], c.J[o + 2]; k = r[0] / 0.075; h = side
    inside = [a + V([-h * 0.082 * k, -0.026, 0]), a + V([-h * 0.044 * k, -0.013, 0]), a + V([-h * 0.014, -0.011, 0]) + (e - a) * 0.05]
    if to < 0:
        T = 1 + to; pts = inside + [a + (e - a) * T * q for q in (0.35, 0.7, 1.0)]; ra = [r[0] * 0.5, r[0] * 0.8, r[0] * 0.88, r[0] * 0.95, r[0] * 0.98 * flare ** 0.5, r[0] * flare]
    else:
        pts = inside + [a + (e - a) * q for q in (0.3, 0.58, 0.82)] + [e + (w - e) * q for q in (0.03, 0.2)] + [e + (w - e) * q * to for q in (0.5, 0.78, 1.0)]
        ra = [r[0] * 0.5, r[0] * 0.8, r[0] * 0.9, r[0] * 0.96, r[0] * 0.88, r[1] * 1.02, r[1] * 1.08, r[1], (r[1] + r[2]) / 2 * 1.03, r[2] * 1.07, r[2] * flare]
    n = len(pts); rn = [0, 0.1, 0.3, 0.7, 1.1, 1.3, 1.5, 1.2, 0.9, 1.0, 0.7] if n > 6 else [0, 0.1, 0.3, 0.6, 0.8, 1]

    def fo(t, u):
        i = int(round(u * (n - 1))); q = 1 + fold * rn[i] * (0.7 * math.sin(t * 3 + i * 2.4 + seed) + 0.5 * math.sin(t * 2 - i * 1.3))
        return q
    cl = col if callable(col) else grime(col, seed); bn = "armL" if side > 0 else "armR"
    c.tube(pts, ra, cl, bn, seg=seg, fold=fo, hem=0.03, tint=tint, kind=kind, lo=0, crease=80, wash=0.8, **kw)
    pk = [1, 2, n - 1] if n < 8 else [1, 3, 5, 6, n - 1]
    if lo: c.low.append(lambda q: q.tube([pts[i] for i in pk], [ra[i] for i in pk], cl, bn, seg=6 if n < 8 else 5, cap=(True, False), tint=tint, kind=kind, crease=80, wash=0, **kw))
    if rag:
        p = c.parts[-1]; k = n * seg; d = (w - e) if to > 0 else (e - a); d = d / np.linalg.norm(d)
        for j in range(seg): p["v"][k - seg + j] -= d * rag * abs(math.sin(j * 2.1 + seed))


def trouser(c, side, r=(0.09, 0.068, 0.062), col="#555", to=0.9, seg=10, fold=0.09, lo=44, seed=0, rag=0.0, hole=False, **kw):
    """Trouser leg: knee creases, stacked folds at the shoe, front press line"""
    o = 11 if side > 0 else 14; a, k, f = c.J[o], c.J[o + 1], c.J[o + 2]; S = f - k
    pts = [a + V([-side * 0.012, 0.085, 0]), a + (k - a) * 0.08, a + (k - a) * 0.35, a + (k - a) * 0.65, a + (k - a) * 0.88, k + S * 0.05 * to, k + S * 0.2 * to, k + S * 0.5 * to, k + S * 0.75 * to, k + S * 0.9 * to, k + S * to]
    ra = [r[0] * 0.95, r[0], r[0] * 0.95, r[0] * 0.86, r[1] * 1.04, r[1] * 1.06, r[1], r[1] * 0.96, r[2] * 0.98, r[2] * 1.1, r[2] * 1.02]
    if to < 0.6: pts = pts[:8]; ra = ra[:7] + [r[1] * 1.08]
    n = len(pts); rn = [0, .4, .5, .6, 1.2, 1.3, 1.0, .5, .9, 1.4, .9]

    def fo(t, u):
        i = int(round(u * (n - 1))); return 1 + fold * rn[i] * (0.7 * math.sin(t * 3 + i * 2.2 + seed) + 0.45 * math.sin(t * 2 - i * 1.6)) + 0.05 * max(0, math.cos(t)) ** 6
    bn = "legL" if side > 0 else "legR"; c.tube(pts, ra, col, bn, seg=seg, fold=fo, hem=0.03, kind="cloth", lo=0, crease=80, wash=0.9, **kw); pk = [1, 3, 5, n - 1] if n > 8 else [1, 3, 5, 7]
    if lo: c.low.append(lambda q: q.tube([pts[i] for i in pk], [ra[i] for i in pk], col, bn, seg=6, cap=(False, False), kind="cloth", crease=80, wash=0, **kw))
    if rag:
        p = c.parts[-1]; q = n * seg
        for j in range(seg): p["v"][q - seg + j, 1] += rag * abs(math.sin(j * 2.3 + seed))


def rib_chest(c, skin, w, d, tris=190, seed=0, lo=0, hips=True, z=0.0, bone=0.006, col=None, bind="torso", slim=0.72):
    """What shows through torn cloth: breastbone, ribs, collarbones, sunk belly"""
    J = c.J; cy, hy, sy, ny = J[2][1], J[0][1], J[5][1], J[3][1]
    f = U(ell([0, cy + 0.03, z], [w * 0.88, 0.17, d * 0.9]), ell([0, sy - 0.01, z - 0.004], [w * 1.0, 0.055, d * 0.6]), cone([0, cy - 0.06, z - 0.004], [0, hy, z], w * slim * 0.84, w * slim * 0.9 if hips else w * 0.5), k=0.045)
    f = U(f, mirror(cone([0.02, ny - 0.05, z + d * 0.62], [J[5][0] * 0.86, sy + 0.022, z + 0.012], 0.012, 0.01)), cone([0, sy - 0.03, z + d * 0.86], [0, cy - 0.05, z + d * 0.94], 0.012, 0.008), k=0.014)
    f = disp(f, lambda p: bone * np.sin((p[:, 1] - np.abs(p[:, 0]) * 0.55) * 150) * ss(cy - 0.13, cy - 0.07, p[:, 1]) * ss(sy - 0.02, sy - 0.07, p[:, 1]))
    b = col or pallor(skin, seed + 5)
    c.sculpt(f, tris, lambda v: b(v) * (1 - 0.16 * (np.sin((v[:, 1] - np.abs(v[:, 0]) * 0.55) * 150) > 0.3) * ss(cy - 0.13, cy - 0.07, v[:, 1]) * ss(sy - 0.02, sy - 0.07, v[:, 1]))[:, None], bind, vox=0.0145, rough=0.6, kind="skin", lo=lo)


def rip(c, p, l, w, col, bind, n=(0, 0, 1), sway=0.02, tint=0.9, seg=3, kind="cloth", lo=0):
    """a hanging strip of cloth, seen from both sides"""
    p = V(p, float); n = V(n, float); x = np.cross(V([0, 1.0, 0]), n); x /= np.linalg.norm(x)
    c.tube([p, p + V([0, -l * 0.5, 0]) + n * 0.012 + x * sway * 0.4, p + V([0, -l, 0]) + n * 0.004 + x * sway], [(w, 0.003), (w * 0.8, 0.003), (w * 0.25, 0.002)], col, bind, seg=4, cap=(False, True), ref=n, tint=tint, kind=kind, crease=40, lo=lo, wash=0)


def gash(c, p, r, bind, n=(0, 0, 1), glow=False, lo=0):
    """a tear in the skin: ragged lips, dark inside. glow only where the player should aim"""
    n = V(n, float); n /= np.linalg.norm(n); p = V(p, float); u = np.cross(n, V([0.35, 1.0, 0.1])); u /= np.linalg.norm(u); w = np.cross(n, u); N = 9; a = np.linspace(0, 6.283, N, endpoint=False)
    k = 1 + 0.28 * np.sin(a * 3 + r * 900) + 0.14 * np.sin(a * 5 + r * 300); R = lambda q, h: p + (np.cos(a) * k * r * 0.62 * q)[:, None] * u + (np.sin(a) * k * r * 1.15 * q)[:, None] * w + n * r * h
    vs = np.concatenate([R(1.25, -0.25), R(0.9, 0.42), R(0.58, 0.2), [p - n * r * 0.05]]); fs = []
    for q in range(2):
        for i in range(N): b, d = q * N + i, q * N + (i + 1) % N; fs += [(b, d, d + N), (b, d + N, b + N)]
    fs += [(2 * N + i, 2 * N + (i + 1) % N, 3 * N) for i in range(N)]
    if np.cross(vs[fs[0][1]] - vs[fs[0][0]], vs[fs[0][2]] - vs[fs[0][0]]) @ n < 0: fs = [f[::-1] for f in fs]
    cc = np.concatenate([np.tile(hexc("#9a6a70"), (N, 1)), np.tile(hexc("#8f3a3e"), (N, 1)), np.tile(hexc("#3a1016"), (N + 1, 1))]); c.add(vs, fs, lambda v: cc, bind, rough=0.4, kind="flesh", lo=lo, crease=70, wash=0)
    if glow: c.sculpt(ell(p + n * r * 0.12, r * 0.42), 24, GLOW, bind, vox=r * 0.2, emis=0.9, lo=8, wash=0)


def mane(c, P, s, col, fields, tris=240, lo=40, comb=26, seed=0, amp=0.0035, carve=(), bind=4, k=0.02, kind="hair", dry=1.0, vox=0.0085, rough=0.6):
    """hair in head space: joined masses, combed grooves, painted light and dark along the strands"""
    f = U(*fields, k=k) if len(fields) > 1 else fields[0]
    if carve: f = sub(f, *carve, k=0.008)
    f0 = f; f = disp(f, lambda q: amp * ss(0.012, 0.05, np.hypot(q[:, 0], q[:, 2] + 0.02)) * np.sin(np.arctan2(q[:, 0], q[:, 2] + 0.02) * comb + q[:, 1] * 24 + 2 * np.sin(q[:, 1] * 40 + seed)))
    h = P(0, 0, 0); M = np.stack([P(1, 0, 0) - h, P(0, 1, 0) - h, P(0, 0, 1) - h], 1) / s

    def g(p): return f(((p - h) @ M) / s) * s
    lo_, hi = f.box; q = np.array([[a[0], b[1], d[2]] for a in (lo_, hi) for b in (lo_, hi) for d in (lo_, hi)]) @ M.T * s + h; g.box = (q.min(0), q.max(0))

    def cc(v):
        q = ((v - h) @ M) / s; st = np.sin(np.arctan2(q[:, 0], q[:, 2] + 0.02) * comb + q[:, 1] * 24 + 2 * np.sin(q[:, 1] * 40 + seed))
        return hexc(col) * (0.86 - 0.2 * st + 0.35 * (vnoise(v * V([1, 0.3, 1]), 50, 2 + seed) - 0.5))[:, None]
    c.sculpt(g, tris, cc, bind, vox=vox * s, rough=rough, kind=kind, lo=0)
    if lo:
        def few(q):
            k = lambda p: f0(((p - h) @ M) / s) * s
            k.box = g.box; v, f_ = nets(k, 0.021 * s); v, f_ = thin(v, f_, lo); q.add(v, f_, lambda v: hexc(col) * (0.7 + 0.5 * vnoise(v, 45, 2))[:, None], bind, rough=rough, kind=kind, crease=80, wash=0)
        c.low.append(few)


def locks(c, P, s, col, L, r=0.012, bind=(3, 4), lo=0, seg=4):
    """hanging hair. L: (x, y, z, length, spread) in head space"""
    for i, (x, y, z, l, sp) in enumerate(L):
        p = P(x, y, z); d = V([x, 0, z]); d = d / max(1e-6, np.linalg.norm(d)); w = math.sin(i * 2.7)
        c.tube([p, p + d * 0.02 * sp + V([0, -0.3 * l, 0]), p + d * 0.028 * sp + V([0.008 * w, -0.68 * l, 0]), p + d * 0.018 * sp + V([0.018 * w, -l, 0])], [(r, r * 0.5), (r * 1.35, r * 0.55), (r * 1.0, r * 0.45), (r * 0.15, r * 0.15)], tone(col, 0.25, 40, i), bind, seg=seg, ref=d, kind="hair", rough=0.6, crease=70, cap=(False, True), lo=lo, wash=0.3)


def ribbon(c, pts, out, w, col, bind, lift=0.008, **kw):
    """a flat band through points, its middle raised and its edges pressed to what lies under it. out: the way it faces, one per point"""
    n = len(pts); vs = []
    for i in range(n):
        d = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]; o = V(out[i], float); s = np.cross(d, o); s /= np.linalg.norm(s); q = w[i] if hasattr(w, "__len__") else w
        vs += [pts[i] - s * q + o * lift * 0.35, pts[i] - s * q * 0.7 + o * lift, pts[i] + s * q * 0.7 + o * lift, pts[i] + s * q + o * lift * 0.35]
    fs = [t for i in range(n - 1) for k in range(3) for t in ((i * 4 + k, i * 4 + k + 1, i * 4 + k + 5), (i * 4 + k, i * 4 + k + 5, i * 4 + k + 4))]; vs = np.array(vs)
    m = fs[2]
    if np.cross(vs[m[1]] - vs[m[0]], vs[m[2]] - vs[m[0]]) @ V(out[0], float) < 0: fs = [f[::-1] for f in fs]
    kw.pop("th", None); kw.setdefault("lo", 0); kw.setdefault("crease", 50); kw.setdefault("wash", 0); c.add(vs, fs, col, bind, **kw); c.parts[-1]["keep"] = True


def girdle(c, part, y, t0, t1, w, col, n=10, bind="torso", lift=0.012, dy=None, **kw):
    """a band laid round a part from angle t0 to t1, 0 in front and +90 at the left"""
    p = c.parts[part]; b = BVHTree.FromPolygons([tuple(q) for q in p["v"]], [tuple(int(i) for i in t) for t in p["f"]]); L, O = [], []
    for t in np.linspace(math.radians(t0), math.radians(t1), n):
        d = V([math.sin(t), 0, math.cos(t)]); yy = y + (dy(t) if dy else 0); h = [b.ray_cast(Vector(d * 2 + V([0, yy + k, 0])), Vector(-d)) for k in (0, w * 0.8, -w * 0.8)]; h = [V(q[0][:]) for q in h if q[0] is not None]
        if h: L.append(max(h, key=lambda q: q @ d) * V([1, 0, 1]) + V([0, yy, 0])); O.append(d)
    ribbon(c, L, O, w, col, bind, lift, **kw)


def onto(c, part, x, y, lift=0.006, back=False, n=False):
    """the point on the front (or back) of a part at x, y"""
    p = c.parts[part]; key = "_bvh"
    if key not in p: p[key] = BVHTree.FromPolygons([tuple(q) for q in p["v"]], [tuple(int(i) for i in t) for t in p["f"]])
    h = p[key].ray_cast(Vector((x, y, -3 if back else 3)), Vector((0, 0, 1 if back else -1)))
    z = h[0].z if h[0] is not None else (-0.1 if back else 0.1)
    q = V([x, y, z + (-lift if back else lift)])
    return (q, V(h[1][:]) if h[1] is not None else V([0, 0, 1.0])) if n else q


def studs(c, part, x, ys, r=0.0065, col="#8f8a7a", bind="torso", lo=0, **kw):
    for y in ys: c.lathe([(r, 0), (r * 0.8, 0.004), (0.001, 0.005)], col, bind, onto(c, part, x, y, 0.0), (84, 0, 0), 5, rough=0.4, lo=lo, wash=0, **kw)


def sash(c, part, pts, w, col, bind="torso", back=False, th=0.004, lift=0.007, lo=0, **kw):
    """a flat band laid over a part through (x, y) points"""
    f = -1.0 if back else 1.0; P_ = [onto(c, part, x, y, 0.0, back) for x, y in pts]; q = w if hasattr(w, "__len__") else [w] * len(pts)
    for i, (x, y) in enumerate(pts):  # ride over what bulges under the edges
        z = [onto(c, part, x + e * q[i] * 0.8, y, 0.0, back)[2] * f for e in (-1, 1)]; P_[i][2] = max(P_[i][2] * f, *z) * f
    ribbon(c, P_, [V([0, 0, f])] * len(P_), q, col, bind, lift, lo=lo, **kw)


# ------------------------------------------------------------------ the crowd
@person
def drifter_a():
    """The clerk: thin, bald on top, shirt out, tie pulled down, one shoe"""
    c = Dead("drifter_a", skel(1.72, sh=0.178)); J = c.J; SK = "#c3d0d3"
    hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, gape=0.7, jaw=0.94, w=0.97, sad=1.0, nose=1.25, seed=1, spot="#7a7396", nk=0.86, tris=880, lo=128, scalp=("#54483c", -0.03, [((0, 0.13, 0.03), (0.1, 0.076, 0.13)), ((0, -0.03, 0.09), (0.11, 0.14, 0.085))]))
    mane(c, P, 1.18, "#54483c", [ell((0, 0.024, -0.013), (0.0868, 0.1005, 0.107))], 200, 34, carve=[ell((0, 0.13, 0.03), (0.1, 0.076, 0.13)), ell((0, -0.03, 0.09), (0.11, 0.14, 0.085)), ell((0, -0.09, 0.0), (0.12, 0.06, 0.08))], comb=20)
    c.tube([P(-0.078, 0.05, -0.02), P(-0.058, 0.094, -0.012), P(-0.01, 0.1195, -0.002), P(0.036, 0.109, 0.012), P(0.066, 0.078, 0.024)], [(0.003, 0.02), (0.003, 0.026), (0.003, 0.021), (0.0025, 0.013), (0.001, 0.002)], tone("#5a4d40", 0.3, 60), 4, seg=4, ref=(0, 0, 1), kind="hair", lo=0, wash=0)
    # spectacles, one side slipped
    for g in (1, -1): c.tube([P(g * 0.034 + 0.024 * math.sin(a), 0.004 + g * 0.004 + 0.02 * math.cos(a), 0.108 - 0.012 * (g * math.sin(a) > 0.3)) for a in np.linspace(0, 6.283, 8)], [0.0028] * 8, "#2b2624", 4, seg=3, cap=(False, False), lo=0, wash=0, rough=0.3)
    c.tube([P(-0.01, 0.004, 0.11), P(0.01, 0.01, 0.11)], [0.003] * 2, "#2b2624", 4, seg=3, lo=0, wash=0); c.tube([P(0.058, 0.01, 0.1), P(0.09, 0.01, 0.0)], [0.003] * 2, "#2b2624", 4, seg=3, lo=0, wash=0)
    rib_chest(c, SK, 0.148, 0.108, 190, 1)
    pl = lambda v: ((np.abs(v[:, 0] - 0.019) < 0.006) & (v[:, 2] > 0)) * 0.8
    garment(c, [(ny + 0.012, 0.07, 0.064), (sy + 0.045, 0.126, 0.08, -0.004), (sy + 0.002, 0.168, 0.1), (sy - 0.08, 0.17, 0.122), (cy - 0.02, 0.166, 0.122), (hy + 0.13, 0.146, 0.112), (hy + 0.03, 0.156, 0.12), (hy - 0.06, 0.166, 0.128), (hy - 0.15, 0.17, 0.13)],
            grime("#d8d6cf", 1, stains=[([0.05, cy - 0.1, 0.12], 0.09, "#5c2b2c"), ([-0.1, hy, 0.12], 0.06, "#7b5a46")], seam=pl, y0=1.1), "skirt0.55", 22, 13, folds(4, 0.009, cy, hy - 0.1, 0.0055, 1, [(0, cy, 0.004)]),
            holes=[(-38, cy + 0.0, 0.036, 0.062), (62, hy + 0.17, 0.04, 0.05), (165, cy + 0.03, 0.05, 0.085)], rag=0.05, ragn=2.5, tint=0.9, lo=150, seed=1)
    B0 = settle(c, len(c.parts) - 1, 500)
    studs(c, B0, 0.004, [cy + 0.03 - 0.075 * i for i in range(4)])
    # collar standing open, tie dragged to one side
    for g in (1, -1): c.tube([V([g * 0.066, ny + 0.012, -0.03]), V([g * 0.062, ny + 0.014, 0.034]), V([g * 0.03, ny - 0.006, 0.08]), V([g * 0.06, ny - 0.05, 0.088])], [(0.006, 0.02), (0.006, 0.022), (0.006, 0.02), (0.003, 0.004)], "#e2e0d8", (2, 3), seg=4, ref=(0, 1, 0), tint=0.7, kind="cloth", lo=10, wash=0)
    st = lambda v: np.where((np.sin((v[:, 1] + v[:, 0] * 0.8) * 150) > 0.35)[:, None], hexc("#cfa45a"), hexc("#a33632")) * (0.85 + 0.3 * vnoise(v, 30, 2))[:, None]
    sash(c, B0, [(0.012, ny - 0.075), (0.024, cy + 0.06), (0.05, cy - 0.05), (0.066, cy - 0.17), (0.07, cy - 0.205)], [0.015, 0.02, 0.027, 0.032, 0.004], st, lift=0.011, lo=16, kind="cloth", th=0.005)
    c.box(onto(c, B0, 0.008, ny - 0.066, 0.016), [0.034, 0.036, 0.024], st, "torso", (0, 0, 12), 0.008, kind="cloth", lo=0)
    c.tube([V([0.062, ny - 0.0, 0.03]), V([0.04, ny - 0.03, 0.082]), onto(c, B0, 0.008, ny - 0.066, 0.01), V([-0.044, ny - 0.02, 0.078]), V([-0.064, ny + 0.0, 0.03])], [(0.01, 0.004)] * 5, st, (2, 3), seg=4, ref=(0, 0, 1), lo=0, kind="cloth", wash=0)
    c.box(onto(c, B0, -0.085, cy + 0.045, 0.004), [0.062, 0.066, 0.006], "#d0cec6", "torso", (0, -14, 0), 0.003, tint=0.9, kind="cloth", lo=0); c.box(onto(c, B0, -0.09, cy + 0.074, 0.012), [0.008, 0.04, 0.008], "#2f5a8a", "torso", (0, 0, 0), 0.002, lo=0)
    # left sleeve whole with a loose cuff, right one gone at the shoulder
    arm(c, 1, (0.064, 0.054, 0.046), grime("#d8d6cf", 4, y0=0.9), 0.88, flare=1.25, lo=34); arm(c, -1, (0.066, 0.054, 0.046), grime("#d8d6cf", 5), -0.42, rag=0.06, flare=1.15, lo=20, seed=2, fold=0.05)
    limb(c, 1, SK, tris=60, to=0.9, lo=0); limb(c, -1, SK, tris=170, to=0.2, lo=30, seed=2)
    e = J[9]; rip(c, J[8] + (e - J[8]) * 0.58 + V([-0.04, 0, 0.02]), 0.15, 0.022, "#cfccc4", (8, 9), (-1, 0, 0.3)); rip(c, onto(c, B0, -0.085, cy - 0.055, 0.003), 0.12, 0.022, "#cfccc4", "torso")
    paw(c, 1, SK, seed=1); paw(c, -1, SK, seed=4, curl=0.8)
    pc = grime("#4b5466", 2, y0=0.6)
    trouser(c, 1, (0.084, 0.063, 0.058), pc, 0.9, seed=1); trouser(c, -1, (0.084, 0.063, 0.058), pc, 0.42, seed=2, rag=0.09, lo=34)
    shank(c, -1, SK, tris=180, top=0.85, seed=2, lo=30, toes=True)
    garment(c, [(hy + 0.045, 0.15, 0.112), (hy + 0.005, 0.152, 0.114), (hy - 0.09, 0.158, 0.12), (hy - 0.12, 0.13, 0.1)], pc, "torso", 14, 4, None, lo=0, tint=0, hemin=False)
    shoe(c, 1, "#6b4a34", laces="#1d1815", tris=170)
    gash(c, [-0.09, cy - 0.0, 0.1], 0.036, "torso", (-0.4, 0, 1)); gash(c, V(J[15]) + V([-0.01, -0.09, 0.034]), 0.026, 15)
    return fit(c, 3380)


@person
def drifter_b():
    """The night nurse: cap askew, hair come down, apron stained, one shoe left"""
    c = Dead("drifter_b", skel(1.64, sh=0.165)); J = c.J; SK = "#c6d3c2"
    hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    HC = "#673625"
    P, h = face(c, SK, gape=1.0, jaw=0.86, w=0.94, sad=0.3, nose=0.9, seed=2, spot="#6a7f86", nk=0.78, tris=860, lo=112, eye=1.05, scalp=(HC, -0.045, [((0.012, -0.045, 0.1), (0.078, 0.12, 0.085))]))
    mane(c, P, 1.18, HC, [ell((0, 0.032, -0.016), (0.0925, 0.099, 0.106)), ell((0.012, 0.06, -0.118), (0.045, 0.042, 0.04)), mirror(ell((0.08, -0.03, -0.012), (0.022, 0.07, 0.04)))], 260, 50, carve=[ell((0.012, -0.045, 0.1), (0.078, 0.12, 0.085))], comb=22, amp=0.004)
    locks(c, P, 1.18, HC, [(0.082, 0.0, 0.03, 0.24, 1), (0.088, 0.0, -0.01, 0.3, 1.2), (0.07, -0.01, -0.06, 0.27, 1), (-0.085, 0.01, 0.028, 0.17, 0.8), (-0.078, -0.01, -0.05, 0.25, 1), (0.02, -0.01, -0.095, 0.24, 1), (-0.04, -0.01, -0.088, 0.29, 1)], r=0.0145)
    c.tube([P(-0.03, 0.104, 0.075), P(-0.05, 0.05, 0.104), P(-0.046, -0.01, 0.112), P(-0.05, -0.08, 0.1), P(-0.036, -0.14, 0.095)], [(0.007, 0.004), (0.011, 0.004), (0.009, 0.004), (0.006, 0.003), (0.001, 0.001)], HC, 4, seg=4, kind="hair", lo=0, wash=0)
    # folded cap
    cap = lambda v: (lambda q: np.where((np.abs(q - 0.014) < 0.0065)[:, None], hexc("#b23a35"), hexc("#dcd8ca") * (0.82 + 0.3 * vnoise(v, 16, 3))[:, None]))((v - P(0.012, 0.112, -0.012)) @ rotm(-14, 0, -16)[:, 1])
    c.sculpt(put(sub(U(rbox((0, 0.018, 0.0), (0.066, 0.026, 0.05), 0.012), rbox((0, 0.034, -0.012), (0.078, 0.02, 0.036), 0.012), k=0.012), ell((0, -0.03, 0), (0.06, 0.04, 0.05)), k=0.006), P(0.012, 0.112, -0.012), 1.18, (-14, 0, -16)), 150, cap, 4, vox=0.0085, kind="cloth", lo=26, crease=60)
    dr = grime("#d2d0c8", 6, y0=0.95, stains=[([-0.1, 0.55, 0.12], 0.08, "#6b4a40")])
    garment(c, [(ny + 0.004, 0.064, 0.06), (sy + 0.045, 0.118, 0.074, -0.004), (sy + 0.004, 0.154, 0.093), (sy - 0.075, 0.156, 0.116, 0.006), (cy - 0.03, 0.148, 0.113, 0.006), (hy + 0.12, 0.122, 0.096), (hy + 0.07, 0.124, 0.098), (hy - 0.03, 0.156, 0.124), (hy - 0.16, 0.18, 0.15), (hy - 0.3, 0.2, 0.17), (0.47, 0.212, 0.182)],
            dr, "skirt0.8", 22, 14, folds(6, 0.013, hy + 0.08, 0.5, 0.004, 2), holes=[(-70, hy - 0.2, 0.06, 0.09), (140, cy + 0.02, 0.05, 0.07), (75, hy - 0.05, 0.035, 0.05)], rag=0.13, ragn=2.5, tint=0.92, lo=170, seed=2)
    B0 = settle(c, len(c.parts) - 1, 520)
    rib_chest(c, SK, 0.132, 0.1, 130, 2)
    for g in (1, -1): c.tube([V([g * 0.05, ny + 0.008, -0.03]), V([g * 0.056, ny + 0.004, 0.02]), V([g * 0.03, ny - 0.02, 0.07]), V([g * 0.062, ny - 0.05, 0.078]), ], [(0.006, 0.016), (0.006, 0.02), (0.005, 0.02), (0.003, 0.004)], "#e4e2da", (2, 3), seg=4, ref=(0, 1, 0), tint=0.4, kind="cloth", lo=8, wash=0)
    # apron: bib, waistband, skirt, straps crossed behind
    ap = grime("#ddd7c4", 7, y0=0.7, var=0.1, stains=[([0.03, cy - 0.04, 0.12], 0.085, "#6a2a2a"), ([-0.05, hy - 0.12, 0.15], 0.13, "#74322e"), ([0.09, hy - 0.28, 0.18], 0.07, "#6b3a30")])
    Y = [(cy + 0.04, 0.4), (cy - 0.03, 0.52), (hy + 0.12, 0.62), (hy + 0.07, 0.82), (hy - 0.03, 0.92), (hy - 0.15, 0.96), (hy - 0.27, 0.98), (hy - 0.33, 0.94)]
    vs = []; m = 9; G = c.parts[B0]
    for i, (y, a) in enumerate(Y):
        for j in range(m):
            t = (j / (m - 1) * 2 - 1); X = [0.075, 0.085, 0.09, 0.108, 0.125, 0.14, 0.15, 0.15][i] * t; yy = y + (0.05 * abs(math.sin(j * 1.9)) if i == 7 else 0) - 0.004 * t * t
            q = onto(c, B0, X, yy, 0.009 + (0.006 * math.sin(j * 1.7 + 0.5) if i > 4 else 0)); vs.append(q)
    fs = [t for i in range(len(Y) - 1) for j in range(m - 1) for t in ((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1))]
    c.add(np.array(vs), fs, ap, "skirt0.8", kind="cloth", rough=0.9, crease=80, lo=52)
    c.loft([([0, hy + 0.098, 0.002], 0.127, 0.103), ([0, hy + 0.094, 0.002], 0.133, 0.109), ([0, hy + 0.062, 0.002], 0.134, 0.11), ([0, hy + 0.058, 0.002], 0.128, 0.104)], "#a89f8a", "torso", seg=16, cap=(False, False), kind="cloth", lo=0, crease=50)
    for g in (1, -1):
        sash(c, B0, [(g * 0.07, cy + 0.035), (g * 0.08, sy - 0.03), (g * 0.085, sy + 0.03)], 0.014, "#a89f8a", kind="cloth"); sash(c, B0, [(g * 0.085, sy + 0.028), (g * 0.05, sy - 0.05), (-g * 0.03, cy - 0.02), (-g * 0.09, hy + 0.09)], 0.014, "#a89f8a", back=True, kind="cloth")
    for i, (x, l) in enumerate(((0.02, 0.2), (-0.02, 0.27))): c.tube([[x * 0.3, hy + 0.08, -0.112], [x * 2, hy - l * 0.4, -0.165], [x * 1.6, hy - l, -0.2]], [(0.012, 0.004), (0.018, 0.004), (0.014, 0.003)], "#a89f8a", (0, 11, 14), seg=4, ref=(0, 0, 1), kind="cloth", lo=0, wash=0)
    c.tube([[-0.024 + i * 0.012, hy + 0.092, -0.112 - 0.016 * abs(math.sin(i * 1.57))] for i in range(5)], [(0.02, 0.008), (0.03, 0.01), (0.012, 0.008), (0.03, 0.01), (0.02, 0.008)], "#a89f8a", "torso", seg=5, ref=(0, 1, 0), kind="cloth", lo=0)
    # watch pinned to the bib
    c.box(onto(c, B0, 0.052, cy + 0.015, 0.016), [0.012, 0.03, 0.005], "#b23a35", "torso", bevel=0.002, lo=0); c.lathe([(0.013, 0), (0.012, 0.006), (0.001, 0.007)], "#c9b67a", "torso", onto(c, B0, 0.052, cy - 0.012, 0.012), (86, 0, 0), 7, metal=0.6, rough=0.3, lo=0, wash=0)
    for s in (1, -1):
        arm(c, s, (0.062, 0.05, 0.045), grime("#d8d6ce", 8 + s), -0.38, flare=1.12, rag=0.0 if s > 0 else 0.05, fold=0.12, lo=20, seed=s + 2)
        limb(c, s, SK, (0.04, 0.03, 0.035, 0.021), 160, 30, seed=3 + s, to=0.25); paw(c, s, SK, 1.06, claw=0.7, seed=5 + s, curl=0.45 if s > 0 else 0.7)
        shank(c, s, SK, (0.064, 0.043, 0.047, 0.027), 180 if s < 0 else 130, 34, top=0.45, foot=s < 0, seed=6 + s, toes=True)
    shoe(c, 1, "#c9c3b2", 0.96, top=0.03, tris=130, lo=24, sole="#5a5148")
    # stocking slid down one leg
    o = V(J[12]); f = V(J[13]); S = f - o
    c.tube([o + S * 0.36 + V([0, 0, -0.012]), o + S * 0.4 + V([0, 0, -0.012]), o + S * 0.52 + V([0, 0, -0.01]), o + S * 0.8, f + V([0, 0.02, 0])], [0.058, 0.063, 0.054, 0.042, 0.04], grime("#9c958a", 3), "legL", seg=9, fold=lambda t, u: 1 + 0.07 * math.sin(t * 3 + u * 9), kind="knit", lo=0)
    gash(c, V(J[14]) + V([-0.02, -0.22, 0.062]), 0.034, 14); gash(c, J[8] + (J[9] - J[8]) * 0.75 + V([-0.012, 0, 0.034]), 0.022, 8)
    return fit(c, 3330)


@person
def drifter_c():
    """The track layer: a big man with a gut, hard hat on its straps, safety vest torn half away"""
    c = Dead("drifter_c", skel(1.76, sh=0.2)); J = c.J; SK = "#d3d6cf"
    hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 1.2, gape=0.55, jaw=1.22, w=1.06, sad=-0.5, nose=1.5, seed=3, spot="#8f8894", nk=1.12, tris=740, lo=110, gaunt=0.5, off=(0, 0, 0.012), amt=0.22, scalp=("#5b4a3b", -0.05, [((0, -0.03, 0.09), (0.12, 0.14, 0.085)), ((0, -0.09, 0.0), (0.12, 0.05, 0.09))]), beard="#a5a49b", extra=U(ell((0, -0.142, 0.076), (0.034, 0.028, 0.02)), cone((0, -0.15, 0.078), (0.012, -0.19, 0.08), 0.018, 0.005), cone((-0.022, -0.14, 0.07), (-0.03, -0.175, 0.07), 0.016, 0.004), mirror(cone((0.066, -0.05, 0.02), (0.05, -0.115, 0.045), 0.014, 0.02)), mirror(cone((0.008, -0.042, 0.1), (0.034, -0.062, 0.082), 0.008, 0.006)), k=0.014))
    # hard hat, brim, ridge, dent, loose strap
    M = (7, 0, -13); hc = lambda v: (lambda n: np.where((n > 0.7)[:, None], hexc("#7d6636"), hexc("#cf9f38") * (0.72 + 0.4 * vnoise(v, 9, 3))[:, None]))(vnoise(v, 22, 14))
    c.lathe([(0.168, -0.004), (0.17, 0.004), (0.142, 0.014), (0.137, 0.05), (0.118, 0.095), (0.074, 0.129), (0.001, 0.142)], hc, 4, P(-0.008, 0.045, 0.004), M, 16, rough=0.4, crease=42, lo=60)
    c.lathe([(0.168, -0.004), (0.12, 0.012), (0.001, 0.03)], "#4a3a22", 4, P(-0.008, 0.044, 0.004), M, 10, lo=0, wash=0); c.parts[-1]["f"] = c.parts[-1]["f"][:, ::-1]
    R = rotm(*M); q = P(-0.008, 0.045, 0.004)
    c.tube([q + R @ V([0, math.sin(a) * 0.144, math.cos(a) * 0.142]) for a in np.linspace(0.3, 2.84, 8)], [(0.014, 0.007)] * 8, hc, 4, seg=4, rough=0.4, lo=0, wash=0)
    c.tube([P(0.1, 0.045, 0.0), P(0.094, -0.05, 0.03), P(0.074, -0.14, 0.05), P(0.05, -0.2, 0.06)], [(0.008, 0.003)] * 4, "#2c2a28", 4, seg=4, ref=(1, 0, 0), lo=0, wash=0)
    # the gut, then the shirt that no longer covers it
    gut = U(ell([0, cy - 0.0, 0.0], [0.19, 0.18, 0.13]), ell([0, hy + 0.12, 0.045], [0.185, 0.14, 0.152]), ell([0, hy + 0.02, 0.0], [0.17, 0.09, 0.13]), k=0.05)
    gut = sub(gut, ell([0, hy + 0.09, 0.2], [0.012, 0.01, 0.02]), k=0.012); b = pallor(SK, 9, amt=0.4)
    c.sculpt(gut, 170, b, "torso", vox=0.018, kind="skin", rough=0.55, lo=30)
    garment(c, [(ny + 0.006, 0.086, 0.078), (sy + 0.05, 0.135, 0.098, -0.006), (sy + 0.004, 0.198, 0.122), (sy - 0.08, 0.212, 0.15), (cy - 0.03, 0.212, 0.166, 0.012), (hy + 0.15, 0.206, 0.18, 0.022), (hy + 0.07, 0.202, 0.178, 0.02), (hy - 0.03, 0.198, 0.158, 0.006)],
            grime("#cbc8bf", 9, y0=1.1, stains=[([0.02, sy - 0.04, 0.14], 0.08, "#6f6455"), ([-0.1, cy - 0.12, 0.17], 0.06, "#5c2b2c")]), "torso", 20, 11, folds(3, 0.006, cy, hy, 0.006, 4), holes=[(4, hy + 0.045, 0.12, 0.085), (150, hy + 0.12, 0.05, 0.06)], rag=0.05, ragn=3.5, tint=0.92, lo=130, seed=4)
    S0 = settle(c, len(c.parts) - 1, 340); studs(c, S0, 0.0, [sy - 0.03, sy - 0.07, sy - 0.11])
    # vest: whole on its left, right front ripped off below the chest
    def vest(v):
        k = hexc("#c4622a") * (0.74 + 0.4 * vnoise(v, 9, 3))[:, None]
        e = (np.abs(v[:, 0] - 0.03) < 0.012) & (v[:, 2] > 0.05); return np.where(e[:, None], hexc("#8f3f1c"), k)
    garment(c, [(sy + 0.052, 0.148, 0.112, -0.006), (sy + 0.006, 0.206, 0.136), (sy - 0.05, 0.222, 0.158), (cy - 0.0, 0.226, 0.172, 0.008), (cy - 0.1, 0.226, 0.186, 0.018), (hy + 0.12, 0.222, 0.192, 0.022), (hy + 0.03, 0.216, 0.178, 0.014)],
            vest, "torso_noarm", 18, 9, lambda t, y: 0.009 + folds(3, 0.006, cy, hy, 0.006, 4)(t, y), holes=[(-24, hy + 0.1, 0.13, 0.155), (0, sy + 0.0, 0.05, 0.12), (90, sy - 0.0, 0.085, 0.07), (-90, sy - 0.0, 0.085, 0.07), (118, hy + 0.08, 0.035, 0.05)], rag=0.04, ragn=3, tint=0.0, lo=100, seed=6, top=True, rough=0.7); settle(c, len(c.parts) - 1, 310)
    V0 = len(c.parts) - 1; sv = lambda v: hexc("#c3ccc4") * (0.75 + 0.35 * vnoise(v, 22, 6))[:, None]
    girdle(c, V0, cy - 0.1, 16, 318, 0.024, sv, 13, "torso_noarm", kind="plain", rough=0.45); girdle(c, V0, hy + 0.09, 34, 296, 0.02, sv, 12, "torso_noarm", lo=0, kind="plain", rough=0.45)
    for x, bk in ((0.12, False), (0.115, True), (-0.115, True)): sash(c, V0, [(x, cy - 0.08), (x, cy + 0.02), (x * 0.98, sy - 0.03), (x * 0.9, sy + 0.035)], 0.022, sv, "torso_noarm", bk, lift=0.013, rough=0.45)
    c.low.append(lambda q: q.loft([([0, cy - 0.07, 0.014], 0.238, 0.196), ([0, cy - 0.12, 0.016], 0.238, 0.2)], sv, "torso_noarm", seg=10, cap=(False, False), wash=0, power=2.25))
    rip(c, [-0.13, cy - 0.03, 0.175], 0.2, 0.03, "#c4642a", "torso", (-0.3, 0, 1), tint=0); rip(c, [-0.05, cy + 0.0, 0.19], 0.13, 0.024, "#c4642a", "torso", tint=0); rip(c, [-0.175, cy - 0.09, 0.12], 0.17, 0.028, "#b9c0b6", "torso", (-0.8, 0, 0.6), tint=0)
    c.box(onto(c, V0, 0.14, cy + 0.03, 0.012), [0.055, 0.09, 0.03], "#2c2f33", "torso", (0, 24, 0), 0.008, lo=8); c.tube([[0.155, cy + 0.07, 0.15], [0.16, cy + 0.15, 0.13]], [0.005, 0.004], "#2c2f33", "torso", seg=4, lo=0, wash=0)
    # sleeves shoved up over heavy forearms, a glove on one hand
    for s in (1, -1):
        arm(c, s, (0.082, 0.07, 0.066), grime("#c6c3ba", 10 + s), 0.16 if s > 0 else -0.25, rag=0.0 if s > 0 else 0.07, flare=1.1, lo=26, seed=s, fold=0.11)
        limb(c, s, SK, (0.06, 0.046, 0.054, 0.034), 160, 30, seed=8 + s, to=0.5)
    paw(c, 1, SK, 1.26, tris=140, seed=2, claw=0.2, curl=0.6); paw(c, -1, SK, 1.3, tris=140, seed=3, claw=0.1, curl=0.7, glove="#b0854e", lo=30)
    a, w = J[9], J[10]; d = (w - a) / np.linalg.norm(w - a); c.tube([w - d * 0.055, w - d * 0.05, w - d * 0.0, w + d * 0.02], [0.04, 0.05, 0.043, 0.036], tone("#9c7442", 0.2), 9, seg=8, kind="leather", lo=0)
    pc = grime("#6d5c4a", 6, y0=0.6)
    garment(c, [(hy + 0.035, 0.178, 0.138), (hy - 0.0, 0.18, 0.14), (hy - 0.09, 0.182, 0.138), (hy - 0.13, 0.14, 0.11)], pc, "torso", 16, 4, None, lo=20, tint=0, hemin=False)
    for s in (1, -1): trouser(c, s, (0.104, 0.082, 0.074), pc, 0.84, seed=4 + s, lo=42, fold=0.1); shoe(c, s, "#8a5a34", 1.16, top=0.16, tris=170, toe="#7d7f7e" if s < 0 else None, w=1.08, lo=30)
    belt(c, 0.182, 0.142, hy + 0.014, "#5a3a22", 0.02, None, seg=12); c.parts[-1]["lo"] = 0
    c.box([0.0, hy + 0.012, 0.156], [0.05, 0.042, 0.012], "#b98f45", "torso", bevel=0, metal=0.7, rough=0.35, lo=0)
    c.box([-0.17, hy - 0.05, 0.075], [0.05, 0.12, 0.1], tone("#7a4e2c", 0.2), (0, 14), (0, 20, 0), 0.012, kind="leather", lo=10)
    c.tube([[-0.185, hy + 0.09, 0.06], [-0.18, hy - 0.06, 0.08]], [0.011, 0.011], "#a2563a", (0, 14), seg=5, lo=0); c.box([-0.186, hy + 0.1, 0.06], [0.03, 0.026, 0.075], "#80878a", (0, 14), (0, 20, 0), 0, metal=0.6, rough=0.35, lo=0)
    gash(c, [-0.12, cy - 0.1, 0.15], 0.045, "torso", (-0.5, 0, 1))
    return fit(c, 3480)


# ------------------------------------------------------------------ the odd ones
@person
def skitter():
    """The dancer: skin on bone, torn skirt, ribbons still tied round the calves"""
    c = Dead("skitter", skel(1.6, sh=0.15, up=0.33, fo=0.34, leg=0.54, hip=0.085)); J = c.J; SK = "#cdd8d2"
    hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 1.2, gape=1.35, jaw=0.9, w=0.92, sad=-0.9, nose=0, seed=4, spot="#8a6f80", nk=0.6, gaunt=1.5, teeth=(8, 7), tris=1000, lo=130, ears=0.8, eye=1.05, scalp=("#6a5a52", -0.02, [((0, -0.02, 0.085), (0.12, 0.13, 0.09))]))
    mane(c, P, 1.2, "#6a5a52", [ell((0, 0.034, -0.022), (0.082, 0.092, 0.096)), ell((0, 0.075, -0.115), (0.03, 0.03, 0.028))], 260, 30, carve=[ell((0, -0.02, 0.085), (0.12, 0.13, 0.09)), ell((0, -0.09, 0.0), (0.12, 0.09, 0.09))], comb=26)
    locks(c, P, 1.2, "#6a5a52", [(0.075, 0.04, 0.03, 0.2, 1.4), (-0.08, 0.03, 0.02, 0.26, 1.2), (-0.07, 0.02, -0.05, 0.18, 1), (0.05, 0.0, -0.09, 0.22, 1), (-0.03, 0.05, 0.075, 0.13, 1.5)], r=0.008)
    # starved: ribs, a belly sunk to the spine, ridge of bone down the back
    rib_chest(c, SK, 0.146, 0.106, 720, 4, lo=70, bone=0.0085, slim=0.56)
    for i in range(8):
        y = hy + 0.05 + i * (ny - hy - 0.09) / 7; q = onto(c, len(c.parts) - 1, 0.0, y, -0.012, True); c.sculpt(cone(q, q + V([0, 0.012, -0.034]), 0.017, 0.006), 26, "#e3e0cc", "torso", vox=0.0085, kind="skin", lo=0)
    garment(c, [(hy + 0.075, 0.094, 0.078), (hy + 0.03, 0.106, 0.09), (hy - 0.02, 0.138, 0.118), (hy - 0.09, 0.172, 0.15), (hy - 0.19, 0.196, 0.174)], grime("#d2cfc6", 3, y0=1.0, stains=[([0.08, hy - 0.1, 0.14], 0.07, "#6b2e30")]), "skirt0.8", 26, 7, folds(9, 0.014, hy + 0.02, hy - 0.16, 0.002, 1), holes=[(40, hy - 0.08, 0.04, 0.045), (-120, hy - 0.09, 0.05, 0.05)], rag=0.1, ragn=3.5, tint=1.0, lo=140, seed=3)
    c.loft([([0, hy + 0.09, 0], 0.094, 0.078), ([0, hy + 0.086, 0], 0.1, 0.084), ([0, hy + 0.05, 0], 0.107, 0.09), ([0, hy + 0.045, 0], 0.1, 0.084)], tone("#7d4a55", 0.2, 20), "torso", seg=16, cap=(False, False), kind="cloth", lo=0, crease=50)
    for i in range(4): a = -1.1 + i * 1.5; rip(c, [math.sin(a) * 0.165, hy - 0.1, math.cos(a) * 0.145], 0.2 + 0.04 * (i % 2), 0.022, "#c4c1b7", (0, 11 if a > 0 and a < 3 else 14), (math.sin(a), 0, math.cos(a)), tint=1.0)
    for s in (1, -1):
        limb(c, s, SK, (0.036, 0.026, 0.031, 0.02), 230, 40, seed=5 + s); paw(c, s, SK, 1.35, tris=280, claw=1.5, curl=0.85, seed=2 + s, nails="#33252a")
        shank(c, s, SK, (0.056, 0.036, 0.041, 0.024), 270, 40, seed=6 + s, fs=1.06)
        k, f = J[12 if s > 0 else 15], J[13 if s > 0 else 16]
        q = c.parts[-1]; b = BVHTree.FromPolygons([tuple(x) for x in q["v"]], [tuple(int(y) for y in t) for t in q["f"]]); L, O = [], []
        for i in range(17):  # slipper ribbon wound up the calf
            m = k + (f - k) * (0.95 - 0.036 * i) + V([0, 0, -0.012]); d = V([math.sin(i * 1.15 * s), 0, math.cos(i * 1.15 * s)]); t = b.ray_cast(Vector(m + d * 0.3), Vector(-d))
            if t[0] is not None: L.append(V(t[0][:])); O.append(d)
        ribbon(c, L, O, 0.009, "#b8707c", 12 if s > 0 else 15, 0.012, kind="cloth")
    gash(c, [0.055, hy + 0.17, 0.05], 0.034, "torso", (0.3, 0, 1)); gash(c, [-0.08, sy - 0.04, 0.07], 0.028, "torso", (-0.4, 0.2, 1))
    return fit(c, 4860)


@person
def listener():
    """Blind under its bandage, all ear"""
    c = Dead("listener", skel(1.84, sh=0.17, neck=0.17, leg=0.51)); J = c.J; SK = "#c3d0cd"; s_ = 1.16
    hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, s_, gape=0.65, jaw=0.86, w=0.94, nose=0.8, eyes=None, seed=5, spot="#7d7690", nk=0.68, gaunt=1.3, tris=900, lo=120, ears=0.0)
    for i in range(4):
        y = 0.034 - i * 0.0155; t = (7, -11, 5, -6)[i]
        c.loft([(P(0, y + 0.012, -0.004), 0.09 * s_, 0.106 * s_, t), (P(0, y + 0.0095, -0.004), 0.0945 * s_, 0.1115 * s_, t), (P(0, y - 0.0095, -0.004), 0.0945 * s_, 0.1115 * s_, t), (P(0, y - 0.012, -0.004), 0.09 * s_, 0.106 * s_, t)], lambda v, i=i: hexc("#d9cfb2") * (0.72 + 0.4 * vnoise(v, 24, i))[:, None] * (1 - 0.6 * np.maximum(bump(v, P(0.034, 0.0, 0.1), (0.022, 0.03, 0.05)), bump(v, P(-0.034, -0.004, 0.1), (0.02, 0.036, 0.05)))[:, None] * V([0.5, 1, 1])), 4, seg=18, cap=(False, False), crease=60, kind="cloth", lo=0, wash=0)
    c.low.append(lambda q: q.loft([(P(0, 0.045, -0.004), 0.1 * s_, 0.116 * s_), (P(0, -0.024, -0.004), 0.1 * s_, 0.116 * s_)], tone("#d9cfb2", 0.2, 24), 4, seg=9, cap=(False, False), kind="cloth", wash=0))
    for j, (x, l) in enumerate(((0.03, 0.2), (-0.01, 0.28))): c.tube([P(0.004, 0.01, -0.112), P(x, -0.06, -0.15), P(x * 1.4, -l, -0.15)], [(0.012, 0.004), (0.019, 0.004), (0.008, 0.003)], tone("#d9cfb2", 0.2, 30), (3, 4), seg=4, kind="cloth", lo=0)
    # great ribbed ears, worn thin and torn at the rim
    for s in (1, -1):
        nr, na = 7, 17; o = P(s * 0.074, -0.004, -0.01); A = lambda j: math.radians(-40 + 150 * j / (na - 1)); rim = lambda j: 0.47 + 0.06 * math.sin(j * math.pi / (na - 1)) - (0.05 if j % 4 == 2 else 0.018 if j % 2 else 0) - (0.1 if (j == 6 and s > 0) or (j == 11 and s < 0) else 0)

        def pt(j, t, d=0.0):
            a = A(j); R_ = rim(j) * t ** 0.8 + 0.02; pl = (0.016 if j % 4 == 2 else 0.002 if j % 2 else -0.014) * t
            return o + V([s * math.cos(a) * R_, math.sin(a) * R_, 0.17 * t ** 1.6 - 0.06 * R_ + pl + d])
        vs = np.array([pt(j, i / (nr - 1), d) for d in (0.005, -0.005) for i in range(nr) for j in range(na)]); k = nr * na; fs = []
        for i in range(nr - 1):
            for j in range(na - 1):
                a, b, d, e = i * na + j, i * na + j + 1, (i + 1) * na + j, (i + 1) * na + j + 1; t = [(a, d, e), (a, e, b)]
                if s > 0: t = [x[::-1] for x in t]
                fs += t + [tuple(k + y for y in x[::-1]) for x in t]

        def ec(v, o=o, k=k):
            q = (v - o)[:, :2]; r = np.linalg.norm(q, axis=1) / 0.5; an = np.arctan2(q[:, 1], np.abs(q[:, 0])); r = r[:, None]
            cc = hexc("#c98d86") * (1 - r * 0.7) + hexc("#b7c3bd") * r * 0.85
            ve = np.abs(np.sin(an * 9 + 1.6 * vnoise(v, 9, 3) + r[:, 0] * 2.5)) < 0.16 + 0.05 * (1 - r[:, 0]); cc = np.where(ve[:, None], cc * V([0.72, 0.46, 0.5]), cc)
            back = np.arange(len(v)) >= k; return np.where(back[:, None], cc * 0.62, cc * (0.86 + 0.28 * vnoise(v, 24, 3))[:, None])
        c.add(vs, fs, ec, 4, rough=0.55, crease=80, emis=0.1, kind="skin", lo=90, wash=0.3); c.parts[-1]["keep"] = True
        for j in range(0, na, 4): c.tube([pt(j, 0.03, 0.004), pt(j, 0.4, 0.007), pt(j, 0.75, 0.006), pt(j, 1.05, 0.004)], [0.014, 0.0095, 0.006, 0.0025], pallor("#c7b3aa", 6), 4, seg=5, kind="skin", lo=10)
        c.sculpt(sub(ell(o + V([s * 0.02, 0.01, 0.018]), (0.04, 0.05, 0.03)), ell(o + V([s * 0.03, 0.01, 0.05]), (0.024, 0.032, 0.03)), k=0.01), 90, lambda v: hexc("#a8665f") * (0.8 + 0.4 * vnoise(v, 40, 1))[:, None], 4, vox=0.01, kind="skin", lo=0)
        c.sculpt(ell(o + V([s * 0.03, 0.01, 0.026]), 0.0175), 24, GLOW, 4, vox=0.009, emis=0.8, lo=8, wash=0)
    rib_chest(c, SK, 0.128, 0.09, 120, 6)
    rb = grime("#d0cdc4", 5, y0=1.0, stains=[([0.06, cy - 0.06, 0.1], 0.07, "#5c2b2c")], seam=lambda v: (np.abs(v[:, 0] - 0.012 * np.sin(v[:, 1] * 9)) < 0.007) * (v[:, 2] > 0) * 0.9)
    garment(c, [(ny + 0.0, 0.056, 0.054), (sy + 0.045, 0.118, 0.072), (sy + 0.002, 0.156, 0.092), (sy - 0.08, 0.156, 0.11), (cy - 0.03, 0.148, 0.108), (hy + 0.13, 0.13, 0.1), (hy + 0.04, 0.142, 0.115), (hy - 0.12, 0.168, 0.145), (hy - 0.32, 0.2, 0.175), (hy - 0.5, 0.222, 0.2), (0.36, 0.232, 0.21)], rb, "skirt0.8", 24, 17,
            folds(6, 0.014, hy + 0.05, 0.4, 0.004, 5), holes=[(55, hy - 0.3, 0.06, 0.11), (-48, cy - 0.02, 0.04, 0.05), (150, hy + 0.1, 0.05, 0.08)], rag=0.17, ragn=2.5, tint=0.95, lo=140, seed=5)
    B0 = settle(c, len(c.parts) - 1, 560); studs(c, B0, 0.0, [cy + 0.09 - 0.07 * i for i in range(6)], 0.008, "#b08a4a")
    c.loft([([0, ny - 0.02, 0], 0.074, 0.068), ([0, ny + 0.055, 0.004], 0.062, 0.06), ([0, ny + 0.06, 0.004], 0.07, 0.068), ([0, ny - 0.012, 0.004], 0.1, 0.09)], grime("#dad7ce", 2), (2, 3), seg=12, cap=(False, False), tint=0.8, kind="cloth", lo=0, crease=60)
    c.tube([V([math.sin(a) * 0.14, hy + 0.09 - 0.02 * math.sin(a), math.cos(a) * 0.112]) for a in np.linspace(0, 6.283, 17)], [0.009] * 17, tone("#a58c5c", 0.3, 60), "torso", seg=5, cap=(False, False), lo=0, kind="knit"); c.tube([[0.02, hy + 0.09, 0.118], [0.03, hy - 0.05, 0.145], [0.024, hy - 0.2, 0.17]], [0.009, 0.009, 0.012], tone("#a58c5c", 0.3, 60), (0, 11, 14), seg=5, lo=0, kind="knit")
    for s in (1, -1):
        arm(c, s, (0.06, 0.054, 0.064), grime("#d0cdc4", 6 + s), 0.74, rag=0.08, flare=1.3, tint=0.95, lo=34, seed=s + 1, seg=10); limb(c, s, SK, (0.04, 0.03, 0.033, 0.021), 90, 0, to=0.8); c.low.append(lambda q, s=s: q.tube([J[6 if s > 0 else 9] * 0.4 + J[7 if s > 0 else 10] * 0.6, J[7 if s > 0 else 10]], [0.03, 0.024], pallor(SK), 6 if s > 0 else 9, seg=4, cap=(False, False), kind="skin", wash=0))
        paw(c, s, SK, 1.25, tris=260, claw=1.0, curl=0.7, seed=6 + s); shank(c, s, SK, (0.055, 0.04, 0.043, 0.026), 200, 34, top=0.7, seed=7 + s)
    return fit(c, 4860)


SACS = [([0.17, 0.02, 0.27], 0.085), ([-0.2, -0.12, 0.25], 0.1), ([0.02, -0.3, 0.36], 0.09), ([-0.12, 0.16, 0.18], 0.07), ([0.3, -0.16, 0.05], 0.09), ([-0.33, 0.03, -0.02], 0.08), ([0.12, 0.12, -0.24], 0.1), ([-0.13, -0.05, -0.31], 0.11), ([0.2, -0.2, -0.24], 0.08), ([0.24, 0.2, 0.02], 0.08), ([-0.22, 0.2, -0.1], 0.075), ([-0.06, -0.06, 0.335], 0.05), ([0.13, -0.17, 0.33], 0.055)]


@person
def blister():
    """The banquet guest: braces over a belly full of light"""
    c = Dead("blister", skel(1.62, sh=0.24, hip=0.13, leg=0.42, ang=42)); J = c.J; SK = "#b7c6ab"
    hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]; pus = [(V(p) + V([0, cy, 0]), r) for p, r in SACS]
    P, h = face(c, SK, 1.1, gape=0.5, jaw=1.4, w=1.12, sad=0.5, nose=1.2, seed=6, spot="#8d8a4e", nk=1.5, gaunt=0, off=(0, -0.04, 0.05), tris=900, lo=110, extra=U(mirror(ell((0.052, -0.062, 0.04), (0.034, 0.036, 0.04))), ell((0, -0.142, 0.045), (0.062, 0.028, 0.045)), ell((-0.055, 0.062, 0.062), (0.022, 0.022, 0.02)), k=0.02), amt=0.4)
    c.sculpt(ell(P(-0.058, 0.066, 0.068), 0.021), 40, lambda v: hexc("#b6d94a") * (0.8 + 0.4 * vnoise(v, 60, 1))[:, None], 4, vox=0.009, emis=0.4, kind="flesh", rough=0.25, lo=8)
    bd = U(ell([0, cy - 0.12, 0.05], [0.33, 0.33, 0.31]), ell([0, cy + 0.12, -0.02], [0.27, 0.18, 0.22]), ell([0, hy - 0.02, 0.0], [0.23, 0.16, 0.2]), k=0.05); bd = U(bd, *[ell(p, r * 0.97) for p, r in pus], k=0.028)
    ctr = lambda p: p + (p - V([0, cy - 0.1, 0])) * V([0.25, 0.1, 0.25])

    def lit(v, m):
        g = np.zeros(len(v))
        for p, r in pus: g = np.maximum(g, np.exp(-((np.linalg.norm(v - ctr(p), axis=1) / (r * m)) ** 2)))
        return g

    def bc(v):
        g = lit(v, 0.92)[:, None]; e = np.zeros(len(v))
        for p, r in pus: q = v - p; e = np.maximum(e, np.exp(-(((np.linalg.norm(q, axis=1) - r * 1.12) / (r * 0.2)) ** 2)))
        a = pallor(SK, 3, "#7f7a4a", 0.45, 0)(v); a = a * (1 - 0.4 * e[:, None] * V([0.3, 1, 0.8]))
        ve = (np.abs(vnoise(v, 10, 9) - 0.5) < 0.03) | (np.abs(vnoise(v, 19, 4) - 0.5) < 0.025); a = np.where(ve[:, None], a * V([0.62, 0.5, 0.6]), a)
        k = hexc("#7fae2c") * (1 - g) + hexc("#d6f76a") * g; k = np.where((np.abs(vnoise(v, 26, 7) - 0.5) < 0.05)[:, None], k * V([0.62, 0.6, 0.4]), k)
        t = ss(0.12, 0.5, g); return a * (1 - t) + k * t
    c.sculpt(bd, 1500, bc, "torso", vox=0.019, emis=lambda v: 0.6 * ss(0.15, 0.95, lit(v, 0.88)), rough=0.3, kind="flesh", lo=0, wash=0.2); c.parts[-1]["keep"] = True
    G0 = len(c.parts) - 1
    core = U(ell([0, cy - 0.12, 0.05], [0.33, 0.33, 0.31]), ell([0, cy + 0.12, -0.02], [0.27, 0.18, 0.22]), ell([0, hy - 0.02, 0.0], [0.23, 0.16, 0.2]), k=0.05)

    def few(q):
        v, f = nets(core, 0.05); v, f = thin(v, f, 130); q.add(v, f, lambda v: bc(v) * V([1.06, 0.94, 0.9]), "torso", rough=0.4, kind="skin", crease=80, wash=0)
        for p_, r_ in pus[:8]:
            v, f = nets(ell(p_, r_ * 1.02), r_ * 0.55); v, f = thin(v, f, 26); d = V(ctr(p_)) - p_; d = d / np.linalg.norm(d)
            q.add(v, f, lambda v, p_=p_, r_=r_, d=d: hexc("#c3ea58") * (0.62 + 0.4 * np.clip((v - p_) @ d / r_, -1, 1))[:, None], "torso", emis=0.45, rough=0.25, kind="flesh", crease=80, wash=0)
    c.low.append(few)
    # what is left of a dress shirt, burst down the front
    garment(c, [(cy + 0.3, 0.14, 0.12, -0.02), (cy + 0.26, 0.225, 0.185, -0.03), (cy + 0.16, 0.305, 0.255, -0.02), (cy + 0.04, 0.343, 0.3, 0.0), (cy - 0.06, 0.356, 0.322, 0.012), (cy - 0.13, 0.36, 0.335, 0.02)], grime("#d4d2ca", 3, y0=1.2, amt=0.4), "torso", 26, 9, lambda t, y: 0.012 + folds(4, 0.008, cy + 0.2, cy - 0.1, 0.004, 3)(t, y) + 0.02 * (np.abs(np.abs(t) - 0.75) < 0.2),
            holes=[(0, cy - 0.02, 0.2, 0.24), (-62, cy - 0.03, 0.09, 0.08), (165, cy - 0.06, 0.13, 0.12), (100, cy + 0.02, 0.07, 0.07)], rag=0.08, ragn=3.5, tint=1.0, lo=0, seed=3, top=True)
    c.low.append(lambda q: q.loft([([0, cy + 0.27, -0.03], 0.21, 0.175), ([0, cy + 0.12, -0.06], 0.33, 0.25), ([0, cy - 0.06, -0.06], 0.365, 0.28)], grime("#d4d2ca", 3), "torso", seg=10, cap=(False, False), tint=1.0, kind="cloth", wash=0))
    for s in (1, -1): sash(c, G0, [(s * 0.14, cy + 0.24), (s * 0.17, cy + 0.12), (s * 0.19, cy - 0.04), (s * 0.18, cy - 0.2), (s * 0.15, hy + 0.05)], 0.017, "#7a2f34", lift=0.024, lo=0, kind="cloth"); sash(c, G0, [(s * 0.14, cy + 0.24), (s * 0.12, cy + 0.08), (s * 0.05, cy - 0.12), (s * 0.03, hy + 0.05)], 0.017, "#7a2f34", back=True, lift=0.03, kind="cloth")
    # bow tie, still neat
    for s in (1, -1): c.tube([V([0, ny + 0.0, 0.15]), V([s * 0.035, ny + 0.004, 0.15]), V([s * 0.075, ny + 0.01, 0.135])], [(0.01, 0.012), (0.024, 0.01), (0.034, 0.006)], "#7a2f34", (2, 3), seg=5, ref=(0, 0, 1), kind="cloth", lo=8)
    for s in (1, -1):
        arm(c, s, (0.088, 0.07, 0.06), grime("#d4d2ca", 4 + s), -0.35, rag=0.07, flare=1.1, lo=22, tint=1.0, seed=s, seg=10); limb(c, s, SK, (0.066, 0.047, 0.054, 0.034), 220, 36, seed=4 + s, to=0.25); paw(c, s, SK, 1.22, tris=230, claw=0.15, curl=0.5, seed=s + 7, spread=1.15)
        w, e = J[7 if s > 0 else 10], J[6 if s > 0 else 9]; q = e + (w - e) * 0.35 + V([s * 0.02, 0, 0.036]); c.sculpt(ell(q, 0.027), 44, lambda v: hexc("#b6d94a") * (0.75 + 0.4 * vnoise(v, 50, 1))[:, None], 6 if s > 0 else 9, vox=0.012, emis=0.45, kind="flesh", rough=0.25, lo=8)
        trouser(c, s, (0.138, 0.094, 0.08), grime("#4c505c", 3, y0=0.6), 0.88, seed=s + 2, lo=42, seg=11); shoe(c, s, "#3a2f2c", 1.2, tris=170, lo=30, w=1.1)
    garment(c, [(hy + 0.05, 0.24, 0.215, 0.01), (hy - 0.02, 0.25, 0.215), (hy - 0.1, 0.245, 0.19), (hy - 0.15, 0.19, 0.13)], grime("#4c505c", 3, y0=0.6), "torso", 18, 4, None, lo=0, tint=0, hemin=False)
    return fit(c, 4860)


@person
def slab():
    """The barricade: a man who wore the street, open only at the back"""
    c = Dead("slab", skel(2.0, sh=0.27, hip=0.15, up=0.27, fo=0.25, leg=0.47)); J = c.J; SK = "#c3d0ce"
    hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 1.2, gape=0.45, jaw=1.42, w=1.02, sad=-1.0, nose=1.3, seed=7, nk=1.45, gaunt=0.6, tris=720, lo=100, stubble="#7b8484", ears=0.0)
    scr = lambda v, a, b, n=0.7, sd=3: np.where((np.abs(vnoise(v * V([1, 0.35, 1]), 34, sd) - 0.5) < 0.03)[:, None], hexc("#b9c0c0"), np.where((vnoise(v, 13, sd + 5) > n)[:, None], hexc(b), hexc(a))) * (0.74 + 0.45 * vnoise(v, 8, sd))[:, None]
    # riot helmet, split visor
    c.lathe([(0.112, -0.075), (0.128, -0.07), (0.134, 0.0), (0.137, 0.045), (0.126, 0.095), (0.09, 0.14), (0.04, 0.162), (0.001, 0.165)], lambda v: scr(v, "#42525e", "#5f4a3a", 0.74), 4, P(0, 0.015, -0.014), (-6, 0, 0), 20, rough=0.4, metal=0.3, crease=60, kind="metal", lo=70); p = c.parts[-1]; m = p["v"][p["f"]].mean(1); q_ = (m - h) / 1.2; p["f"] = p["f"][~((q_[:, 2] > 0.02) & (q_[:, 1] < 0.045) & (np.abs(q_[:, 0]) < 0.13))]
    c.tube([P(-0.112, 0.04, 0.02), P(-0.085, 0.05, 0.085), P(0, 0.056, 0.128), P(0.085, 0.05, 0.085), P(0.112, 0.04, 0.02)], [(0.02, 0.01)] * 5, "#2c363d", 4, seg=5, ref=(0, 0.2, 1), kind="metal", lo=0)
    vz = [P(0.112 * math.sin(a) * 1.04, 0.046 - 0.052 * j - 0.012 * abs(math.sin(a * 7)) * (j == 1), 0.128 * math.cos(a) * 1.02) for j in (0, 1) for a in np.linspace(-1.25, -0.12, 7)]
    c.add(vz, [t for i in range(6) for t in ((i, i + 7, i + 8), (i, i + 8, i + 1), (i, i + 8, i + 7), (i, i + 1, i + 8))], lambda v: hexc("#5f7d88") * (0.8 + 0.6 * (np.abs(vnoise(v, 60, 2) - 0.5) < 0.05))[:, None], 4, rough=0.12, kind="glass", lo=0, wash=0)
    c.lathe([(0.001, 0.012), (0.018, 0.01), (0.02, 0)], "#8a9194", 4, P(0.113, 0.03, 0.02), (0, 0, -90), 7, metal=0.6, lo=0)
    ct = grime("#a3a5a1", 7, y0=1.0, stains=[([0.16, cy - 0.2, 0.2], 0.12, "#5f564c")])
    garment(c, [(ny + 0.01, 0.1, 0.09), (sy + 0.056, 0.19, 0.13), (sy + 0.004, 0.268, 0.165), (sy - 0.08, 0.276, 0.196), (cy, 0.272, 0.205), (hy + 0.16, 0.258, 0.21, 0.01), (hy + 0.05, 0.25, 0.205, 0.01), (hy - 0.12, 0.264, 0.21)], ct, "torso", 26, 12, folds(4, 0.01, cy, hy, 0.007, 7), holes=[(180, cy - 0.01, 0.19, 0.25)], rag=0.05, ragn=3.5, tint=0.9, lo=130, seed=7); T0 = settle(c, len(c.parts) - 1, 560)
    # the weak back: open, wet, lit from inside
    bk = sub(ell([0, cy - 0.02, -0.12], [0.18, 0.25, 0.085]), *[ell([x, cy + y, -0.225], [r * 1.05, r * 1.25, r * 0.8]) for x, y, r in ((0, 0.07, 0.055), (0.06, -0.06, 0.045), (-0.065, -0.03, 0.04), (0.01, -0.16, 0.035))], k=0.012)
    c.sculpt(bk, 420, lambda v: hexc("#8c3f42") * (0.6 + 0.6 * vnoise(v, 26, 4))[:, None] * np.where((np.abs(vnoise(v, 20, 9) - 0.5) < 0.05)[:, None], V([0.5, 0.4, 0.5]), 1), "torso_noarm", vox=0.017, rough=0.3, kind="flesh", lo=0); c.low.append(lambda q: q.lathe([(0.17, 0.0), (0.001, 0.035)], "#8c3f42", "torso_noarm", [0, cy - 0.02, -0.196], (-90, 0, 0), 8, kind="flesh", wash=0, rough=0.35))
    for x, y, r in ((0, 0.07, 0.055), (0.06, -0.06, 0.045), (-0.065, -0.03, 0.04), (0.01, -0.16, 0.035)): c.sculpt(ell([x, cy + y, -0.205], [r, r * 1.2, r * 0.75]), 60, lambda v, x=x, y=y, r=r: hexc("#a8f03c") * (0.45 + 0.6 * ss(r * 1.1, 0, np.linalg.norm(v[:, :2] - V([x, cy + y]), axis=1)))[:, None], "torso_noarm", vox=0.014, emis=0.85, kind="flesh", rough=0.2, lo=14, wash=0)
    for i in (0, 2): c.tube([[-0.15, cy + 0.14 - i * 0.095, -0.17], [0, cy + 0.12 - i * 0.095, -0.238 + 0.01 * (i % 2)], [0.15, cy + 0.15 - i * 0.095, -0.17]], [(0.008, 0.005), (0.01, 0.006), (0.008, 0.005)], "#ddd6c0", "torso_noarm", seg=5, ref=(0, 1, 0), kind="skin", lo=0)
    for s in (1, -1):
        arm(c, s, (0.108, 0.094, 0.082), grime("#a3a5a1", 8 + s), 0.9, lo=40, seg=11, seed=s); paw(c, s, SK, 1.55, tris=200, claw=0.05, curl=0.8, seed=s + 2)
        trouser(c, s, (0.135, 0.1, 0.09), grime("#474d54", 4, y0=0.8), 0.8, seed=s + 5, lo=42, seg=11); shoe(c, s, "#3c3431", 1.4, top=0.2, tris=200, w=1.08, toe="#6f7576", laces="#a08a5a", lo=30)
        a = J[12 if s > 0 else 15]; c.sculpt(sub(ell(a + V([0, 0.0, 0.045]), (0.105, 0.12, 0.095)), rbox(a + V([0, 0, -0.045]), (0.2, 0.2, 0.09), 0.002), k=0.006), 90, lambda v: scr(v, "#3b444b", "#6a4a34"), (11, 12) if s > 0 else (14, 15), vox=0.02, rough=0.45, kind="metal", lo=14, crease=60)
        a = J[5 if s > 0 else 8]
        # tire shoulder guards with cut treads
        T = np.linspace(-0.6, 3.75, 10); ring = [a + V([s * 0.02, 0.02 + math.sin(t) * 0.12, math.cos(t) * 0.12]) for t in T]
        c.tube(ring, [(0.056, 0.034)] * 10, lambda v: tone("#3a3e40", 0.3, 30)(v), (2, 5 if s > 0 else 8), seg=6, ref=(1, 0, 0), rough=0.9, crease=50, lo=48, kind="leather")
        for t in T[1:-1:2]: c.box(a + V([s * 0.02, 0.02 + math.sin(t) * 0.152, math.cos(t) * 0.152]), [0.1, 0.02, 0.026], "#25282a", (2, 5 if s > 0 else 8), (-math.degrees(t) + 90, 0, 0), 0, lo=0, kind="leather")
    garment(c, [(hy + 0.03, 0.24, 0.19), (hy - 0.08, 0.246, 0.19), (hy - 0.15, 0.2, 0.15)], grime("#474d54", 4, y0=0.8), "torso", 16, 3, None, lo=0, tint=0, hemin=False)
    # road sign breastplate, bolted over a chain harness
    zc = 0.24; oc = [(math.sin(math.pi / 8 + i * math.pi / 4), math.cos(math.pi / 8 + i * math.pi / 4)) for i in range(8)]; R_ = 0.255; vs = [[0, cy + 0.02, zc + 0.034]]
    for r, z in ((0.45, 0.032), (0.84, 0.02), (0.87, 0.02), (0.98, 0.004), (1.0, -0.004), (0.98, -0.024)): vs += [[x * R_ * r, cy + 0.02 + y * R_ * r, zc + z - (0.02 if i == 2 and r > 0.8 else 0)] for i, (x, y) in enumerate(oc)]
    fs = [(0, 1 + (i + 1) % 8, 1 + i) for i in range(8)] + [t for k in range(5) for i in range(8) for t in ((1 + k * 8 + i, 1 + k * 8 + (i + 1) % 8, 9 + k * 8 + (i + 1) % 8), (1 + k * 8 + i, 9 + k * 8 + (i + 1) % 8, 9 + k * 8 + i))]
    n_ = np.cross(V(vs[fs[0][1]]) - V(vs[0]), V(vs[fs[0][2]]) - V(vs[0]))
    if n_[2] < 0: fs = [f[::-1] for f in fs]
    c.add(vs, fs, lambda v: np.where((np.arange(len(v)) < 17)[:, None], hexc("#c23a2c"), np.where((np.arange(len(v)) < 33)[:, None], hexc("#dcd8c8"), hexc("#8f6a4c"))) * (0.8 + 0.3 * vnoise(v, 11, 3))[:, None], "torso_noarm", crease=25, rough=0.45, metal=0.3, kind="metal", lo=0, wash=0.2); c.parts[-1]["keep"] = True
    c.low.append(lambda q: [q.lathe([(0.001, z + 0.016), (R_ * r_, z)], K, "torso_noarm", [0, cy + 0.02, zc], (90, 22.5, 0), 8, wash=0, kind="metal", rough=0.45, crease=30) for r_, z, K in ((1.0, 0.0, "#dcd8c8"), (0.86, 0.012, "#b8372b"))])
    c.box([0, cy + 0.03, zc + 0.036], [0.27, 0.052, 0.01], lambda v: hexc("#e2decf") * (0.8 + 0.3 * vnoise(v, 14, 2))[:, None], "torso_noarm", (0, 0, 2), 0.002, kind="metal", lo=12)
    for x, y in ((0.17, 0.17), (-0.17, 0.17), (0.17, -0.13), (-0.17, -0.13)): c.lathe([(0.016, 0), (0.014, 0.008), (0.001, 0.012)], "#6f7678", "torso_noarm", [x, cy + 0.02 + y, zc + 0.012], (90, 0, 0), 6, metal=0.6, rough=0.35, lo=0, kind="metal")
    for s in (1, -1): sash(c, T0, [(s * 0.15, cy + 0.14), (s * 0.155, sy - 0.02), (s * 0.15, sy + 0.05)], 0.026, "#5b4630", lift=0.012, kind="leather", th=0.006); c.box(onto(c, T0, s * 0.155, sy - 0.05, 0.022), [0.07, 0.034, 0.01], "#8b9294", "torso_noarm", (-20, 0, 0), 0.004, metal=0.6, rough=0.35, lo=0, kind="metal")

    # car door strapped to the left forearm, manhole cover on the right. Both are placed for the raised guard
    def guard(o, pitch, off): R = rotm(pitch, 0, 0); return J[o] + R @ V(off, float), (pitch, 0, 0), R
    m, rt, R = guard(6, 109, [0.03, -0.12, 0.36]); at = lambda x, y, z: m + R @ V([x, y, z])
    door = sub(U(rbox(at(0, -0.1, 0), [0.29, 0.25, 0.036], 0.03, rt), rbox(at(-0.02, 0.14, 0), [0.25, 0.2, 0.03], 0.03, rt), k=0.02), rbox(at(-0.02, 0.2, 0), [0.19, 0.105, 0.1], 0.03, rt), k=0.01)
    door = sub(door, ell(at(-0.12, -0.05, 0.05), (0.07, 0.07, 0.03)), ell(at(0.1, -0.2, 0.05), (0.05, 0.05, 0.028)), rbox(at(0, -0.02, 0.041), [0.3, 0.006, 0.01], 0.002, rt), k=0.012)
    c.sculpt(door, 400, lambda v: scr(v, "#6aa9b6", "#96603e", 0.78, 4), 6, vox=0.0165, rough=0.35, metal=0.35, crease=50, kind="metal", lo=80); c.parts[-1]["field"] = None
    c.box(at(0.17, 0.045, 0.045), [0.1, 0.028, 0.02], "#d5dadb", 6, rt, bevel=0.006, metal=0.7, rough=0.3, kind="metal", lo=0); c.box(at(0, -0.13, 0.042), [0.52, 0.03, 0.014], "#28323a", 6, rt, bevel=0.004, lo=10); c.box(at(0, -0.31, 0.034), [0.5, 0.05, 0.012], tone("#9a6a48", 0.3, 20), 6, rt, bevel=0.004, lo=8)
    gz = [at(-0.02 + x, 0.2 + y, 0.004) for x, y in ((-0.18, -0.1), (-0.05, -0.1), (0.06, -0.1), (0.18, -0.1), (0.17, -0.03), (0.09, -0.05), (0.03, 0.0), (-0.03, -0.04), (-0.1, 0.02), (-0.18, 0.05))]
    c.add(gz, [t for q in ((0, 1, 7), (0, 7, 8), (0, 8, 9), (1, 2, 6), (1, 6, 7), (2, 3, 5), (2, 5, 6), (3, 4, 5)) for t in (q, q[::-1])], "#7fa6ad", 6, rough=0.1, kind="glass", lo=0, wash=0)
    m, rt, R = guard(9, 77, [-0.02, -0.04, 0.33])
    c.lathe([(0.001, 0.02), (0.05, 0.02), (0.054, 0.03), (0.09, 0.03), (0.094, 0.02), (0.125, 0.02), (0.13, 0.031), (0.165, 0.031), (0.17, 0.02), (0.2, 0.02), (0.212, 0.004), (0.2, -0.02), (0.001, -0.02)], lambda v: scr(v, "#a89f92", "#8a5f42", 0.74, 8), 9, m, (77 + 90, 0, 0), 14, rough=0.5, metal=0.4, crease=30, kind="metal", lo=70, wash=0.2)
    return fit(c, 4860)


@person
def gob():
    """The cook: jaw dropped on a throat full of acid"""
    c = Dead("gob", skel(1.7, sh=0.19, neck=0.14, lean=0.03)); J = c.J; SK = "#b9cbbb"; hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 1.18, gape=1.5, jaw=1.5, w=1.04, sad=0.6, nose=1.0, seed=8, spot="#7f8f4a", nk=0.9, gaunt=0.9, teeth=(7, 8), tris=940, lo=120, amt=0.4, scalp=("#4f5a4c", -0.03, [((0, 0.13, 0.03), (0.1, 0.08, 0.13)), ((0, -0.03, 0.09), (0.115, 0.14, 0.085))]))
    c.sculpt(ell(P(0, -0.128, 0.09), V([0.022, 0.012, 0.045]) * 1.18, (18, 0, 0)), 70, "#a04a52", 4, vox=0.009, kind="flesh", rough=0.25, lo=0)
    mane(c, P, 1.18, "#4f5a4c", [ell((0, 0.024, -0.013), (0.0905, 0.1005, 0.107))], 200, 30, carve=[ell((0, 0.13, 0.03), (0.1, 0.08, 0.13)), ell((0, -0.03, 0.09), (0.115, 0.14, 0.085)), ell((0, -0.1, 0.0), (0.12, 0.07, 0.09))])
    locks(c, P, 1.18, "#4f5a4c", [(0.07, 0.0, -0.05, 0.12, 1), (-0.075, 0.01, -0.03, 0.14, 1), (0.02, -0.01, -0.09, 0.13, 1)], r=0.009)
    sac = U(ell([0, ny - 0.03, 0.12], [0.1, 0.09, 0.09]), ell([0, ny - 0.16, 0.2], [0.165, 0.155, 0.135]), ell([0.02, ny - 0.27, 0.215], [0.13, 0.11, 0.11]), k=0.06)
    sac = U(sac, ell([-0.1, ny - 0.2, 0.27], 0.05), ell([0.1, ny - 0.13, 0.28], 0.04), k=0.03); sac = disp(sac, lambda p: 0.004 * np.sin(p[:, 1] * 60 + 2 * np.sin(p[:, 0] * 22)) * ss(ny - 0.2, ny - 0.05, p[:, 1])); sg = lambda v: ss(ny - 0.05, ny - 0.26, v[:, 1] + 0.05 * (vnoise(v, 12, 2) - 0.5))

    def sc(v):
        t = sg(v)[:, None]; k = pallor(SK, 4, "#8f9a4a", 0.5, 0)(v) * (1 - t) + hexc("#8fd42c") * t; b = ss(0.62, 0.8, vnoise(v, 24, 6))[:, None] * t; k = k * (1 - b) + hexc("#d8f77a") * b
        return np.where(((np.abs(vnoise(v, 14, 4) - 0.5) < 0.03) | (np.abs(vnoise(v, 27, 8) - 0.5) < 0.03))[:, None], k * V([0.55, 0.5, 0.45]), k)
    c.sculpt(sac, 880, sc, lambda v: (lambda a: c.w_near(v, (2, 3, 4)) * (1 - a) + c.weights(v, 2) * a)(ss(ny, ny - 0.2, v[:, 1])[:, None]), vox=0.0135, rough=0.15, emis=lambda v: 0.55 * sg(v), kind="flesh", lo=110, wash=0.25); c.parts[-1]["keep"] = True
    for x, l in ((0.02, 0.12), (-0.03, 0.17), (0.045, 0.08)): c.tube([P(x, -0.142, 0.098), P(x, -0.17, 0.099), P(x * 1.1, -0.17 - l * 0.5, 0.1), P(x, -0.17 - l, 0.1)], [0.004, 0.006, 0.0025, 0.0065], "#b8f04a", 4, seg=5, emis=0.6, kind="glass", rough=0.1, lo=0, wash=0)
    # double breasted kitchen jacket, eaten away round the sac
    rib_chest(c, SK, 0.155, 0.112, 130, 5)
    garment(c, [(ny + 0.008, 0.078, 0.074, 0.028), (sy + 0.045, 0.136, 0.088, 0.018), (sy + 0.002, 0.18, 0.112, 0.022), (sy - 0.08, 0.182, 0.132, 0.02), (cy - 0.02, 0.178, 0.134, 0.02), (hy + 0.13, 0.166, 0.128, 0.012), (hy + 0.03, 0.172, 0.13), (hy - 0.13, 0.19, 0.142)], grime("#dad8d0", 8, y0=1.1, stains=[([0.03, hy + 0.08, 0.13], 0.13, "#7f8c3a"), ([-0.12, hy - 0.02, 0.11], 0.09, "#6b2e2e")], seam=lambda v: (np.abs(v[:, 0] - 0.075) < 0.007) * (v[:, 2] > 0) * 0.8), "skirt0.5", 24, 13, folds(4, 0.009, cy, hy, 0.006, 8), holes=[(0, cy + 0.05, 0.085, 0.13), (-75, hy + 0.1, 0.05, 0.06), (150, cy, 0.05, 0.08)], rag=0.06, ragn=3.5, tint=0.9, lo=130, seed=8)
    B0 = settle(c, len(c.parts) - 1, 540)
    for x in (0.045, 0.108): studs(c, B0, x, [hy + 0.13, hy + 0.06, hy - 0.01], 0.009, "#3a3634")
    c.tube([V([math.sin(a) * 0.092, ny + 0.0 + 0.012 * math.cos(a), math.cos(a) * 0.086 + 0.03]) for a in np.linspace(1.0, 5.28, 9)], [(0.018, 0.012)] * 9, tone("#a8483a", 0.2, 30), (2, 3), seg=5, ref=(0, 1, 0), kind="cloth", lo=0)
    for s in (1, -1):
        arm(c, s, (0.072, 0.06, 0.056), grime("#dad8d0", 9 + s), -0.3 if s > 0 else 0.1, rag=0.06, flare=1.12, lo=26, seed=s + 4, seg=10); limb(c, s, SK, (0.048, 0.036, 0.042, 0.026), 200, 34, seed=9 + s, to=0.3); paw(c, s, SK, 1.18, tris=230, claw=0.6, curl=0.6, seed=9 + s)
    ck = lambda v: grime("#5d6068", 5, y0=0.6)(v) * np.where(((np.sin(v[:, 1] * 95) > 0) ^ (np.sin(np.arctan2(v[:, 2], np.abs(v[:, 0]) - 0.1) * 5) > 0))[:, None], 1.18, 0.8)
    trouser(c, 1, (0.09, 0.068, 0.06), ck, 0.4, rag=0.09, seed=1, lo=34); trouser(c, -1, (0.09, 0.068, 0.062), ck, 0.88, seed=3, lo=42); shank(c, 1, SK, tris=210, top=0.85, seed=3); shoe(c, -1, "#3d3937", 1.1, tris=170)
    garment(c, [(hy + 0.04, 0.16, 0.12), (hy - 0.09, 0.166, 0.124), (hy - 0.13, 0.135, 0.1)], ck, "torso", 14, 3, None, lo=0, tint=0, hemin=False)
    return fit(c, 4860)


@person
def crier():
    """The soprano: gown in rags, jaw hanging to the breastbone, light in the throat"""
    c = Dead("crier", skel(1.92, sh=0.165, neck=0.13, leg=0.53, hip=0.085)); J = c.J; SK = "#d3dcd8"; hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 1.16, gape=3.5, jaw=0.86, w=0.92, sad=1.6, nose=0.7, scalp=("#d2d1c2", -0.06, [((0, -0.05, 0.1), (0.073, 0.125, 0.09))]), seed=9, spot="#77708c", nk=0.72, gaunt=1.5, teeth=(7, 6), tris=1150, lo=140, eye=1.05)
    c.sculpt(ell(P(0, -0.15, 0.063), V([0.017, 0.074, 0.013]) * 1.16), 60, lambda v: hexc("#8fea3a") * (0.5 + 0.7 * bump(v, P(0, -0.16, 0.075), (0.03, 0.05, 0.05)))[:, None], (3, 4), vox=0.01, emis=0.95, lo=14, wash=0, kind="flesh")
    for s in (1, -1):  # strings of cheek
        for i in range(4): y = -0.085 - i * 0.037; c.tube([P(s * 0.034, y, 0.066), P(s * 0.02, y - 0.012, 0.078), P(s * 0.006, y - 0.02 - 0.006 * i, 0.076)], [0.0045, 0.0026, 0.001], "#a5615f", (3, 4), seg=4, kind="flesh", lo=0, wash=0)
    HC = "#e2e1d2"
    mane(c, P, 1.16, HC, [ell((0, 0.034, -0.019), (0.092, 0.099, 0.107)), mirror(cone((0.082, 0.02, -0.01), (0.1, -0.22, -0.02), 0.03, 0.02)), cone((0, 0.0, -0.08), (0, -0.28, -0.1), 0.06, 0.05)], 520, 90, carve=[ell((0, -0.05, 0.1), (0.073, 0.125, 0.09))], comb=16, amp=0.0028, bind=(3, 4), vox=0.0095)
    locks(c, P, 1.16, HC, [(0.09, 0.0, 0.035, 0.44, 1), (0.1, 0.0, 0.0, 0.55, 1.4), (0.085, -0.02, -0.06, 0.5, 1.2), (-0.09, 0.0, 0.035, 0.52, 1), (-0.1, 0.0, -0.005, 0.46, 1.4), (-0.08, -0.02, -0.065, 0.56, 1.2), (0.03, -0.05, -0.11, 0.6, 1), (-0.03, -0.05, -0.11, 0.52, 1)], r=0.015)
    c.low.append(lambda q: [q.tube([P(x, 0, z), P(x * 1.25, -0.2, z * 1.2), P(x * 1.1, -0.42, z)], [(0.02, 0.01), (0.03, 0.01), (0.004, 0.004)], tone(HC, 0.25, 40), (3, 4), seg=3, cap=(False, False), ref=(x, 0, z), kind="hair", wash=0) for x, z in ((0.09, 0.02), (-0.09, 0.02), (0.05, -0.1), (-0.05, -0.1))])
    rib_chest(c, SK, 0.142, 0.096, 200, 7, lo=0)
    gw = grime("#dcdfda", 9, y0=0.85, low="#5f5a50", stains=[([0.0, cy + 0.02, 0.1], 0.08, "#7a3436"), ([0.05, cy - 0.15, 0.1], 0.05, "#7a3436")])
    garment(c, [(sy - 0.035, 0.15, 0.098), (sy - 0.08, 0.15, 0.108), (cy - 0.02, 0.144, 0.108, 0.004), (hy + 0.13, 0.12, 0.092), (hy + 0.05, 0.13, 0.104), (hy - 0.08, 0.166, 0.142), (hy - 0.24, 0.2, 0.176), (hy - 0.42, 0.236, 0.21), (0.44, 0.258, 0.232), (0.36, 0.268, 0.242)], gw, "skirt0.8", 28, 17, folds(8, 0.017, hy + 0.06, 0.45, 0.003, 9), holes=[(35, hy - 0.3, 0.06, 0.12), (-80, hy - 0.16, 0.05, 0.08), (160, hy - 0.3, 0.07, 0.12)], rag=0.2, ragn=2.5, tint=0.8, lo=150, seed=9, top=True)
    B0 = settle(c, len(c.parts) - 1, 700)
    for i in range(9): a = -2.2 + i * 0.55; q = V([math.sin(a) * 0.148, sy - 0.03 - 0.012 * math.cos(a), math.cos(a) * 0.1]); c.tube([q, q + V([math.sin(a) * 0.026, 0.004, math.cos(a) * 0.026]), q + V([math.sin(a) * 0.02, -0.055 - 0.02 * (i % 2), math.cos(a) * 0.022])], [(0.026, 0.005), (0.04, 0.005), (0.006, 0.002)], grime("#d4d8d2", i), "torso", seg=4, ref=(math.sin(a), 0, math.cos(a)), tint=0.6, kind="cloth", lo=0)
    c.loft([([0, hy + 0.125, 0], 0.122, 0.094), ([0, hy + 0.122, 0], 0.13, 0.102), ([0, hy + 0.08, 0], 0.133, 0.106), ([0, hy + 0.077, 0], 0.125, 0.098)], tone("#7b9aa6", 0.2, 20), "torso", seg=16, cap=(False, False), kind="cloth", lo=0, crease=50)
    for i in range(11): a = -1.25 + i * 0.25; c.lathe([(0.0085, 0), (0.0085, 0.006), (0.001, 0.0115)], "#e8d9a8", (2, 3), V([math.sin(a) * 0.088, ny - 0.045 - 0.035 * math.cos(a), 0.04 + 0.052 * math.cos(a)]), (90, 0, 0), 5, metal=0.4, rough=0.25, lo=0, wash=0)
    for s in (1, -1):
        limb(c, s, SK, (0.041, 0.028, 0.032, 0.021), 230, 40, seed=11 + s); paw(c, s, SK, 1.25, tris=270, claw=1.15, curl=0.55, seed=11 + s, nails="#5a2f3a"); shank(c, s, SK, (0.055, 0.038, 0.041, 0.025), 200, 34, top=0.6, seed=12 + s)
        a, e, w = J[5 if s > 0 else 8], J[6 if s > 0 else 9], J[7 if s > 0 else 10]  # the long glove, rolled at one wrist
        if s > 0: c.tube([e + (w - e) * t for t in (0.1, 0.14, 0.4, 0.7, 0.98)], [0.036, 0.044, 0.039, 0.033, 0.029], grime("#7b9aa6", 4), 6, seg=9, fold=lambda t, u: 1 + 0.07 * math.sin(t * 3 + u * 11), kind="cloth", lo=0)
    return fit(c, 4860)


@person
def low():
    """Left in the park so long that the park took it"""
    c = Dead("low", skel(1.6, sh=0.2, leg=0.5, up=0.29, fo=0.29, ang=36)); J = c.J; SK = "#b0c2ae"; hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 1.25, gape=1.1, jaw=1.1, w=0.98, sad=-1.0, nose=0, scalp=("#55602f", -0.01, [((0, -0.02, 0.08), (0.12, 0.125, 0.09))]), seed=10, spot="#6f7a3c", nk=0.82, gaunt=1.3, teeth=(8, 7), tris=1000, lo=130, amt=0.5)
    ms = lambda col, sd=0: (lambda v: hexc(col) * (0.55 + 0.8 * vnoise(v, 38, sd))[:, None])
    mane(c, P, 1.25, "#55602f", [ell((0, 0.04, -0.03), (0.09, 0.095, 0.102)), ell((0.06, 0.02, -0.05), (0.035, 0.05, 0.05))], 260, 34, carve=[ell((0, -0.02, 0.08), (0.12, 0.125, 0.09)), ell((0, -0.08, 0.0), (0.12, 0.08, 0.09))], kind="fur", comb=13, amp=0.006)
    rib_chest(c, SK, 0.205, 0.135, 560, 8, lo=90, bone=0.008, slim=0.66)
    garment(c, [(cy + 0.12, 0.178, 0.126), (cy + 0.02, 0.196, 0.14), (cy - 0.08, 0.188, 0.138), (hy + 0.07, 0.15, 0.13), (hy - 0.06, 0.162, 0.135), (hy - 0.2, 0.178, 0.142), (hy - 0.32, 0.184, 0.142)], grime("#cfccc0", 11, y0=1.2, low="#5f6638"), "skirt0.6", 24, 12, folds(5, 0.011, cy, hy - 0.2, 0.006, 2), holes=[(20, cy - 0.02, 0.09, 0.1), (-60, hy + 0.02, 0.06, 0.07), (170, cy - 0.02, 0.1, 0.13), (90, hy - 0.05, 0.05, 0.08)], rag=0.2, ragn=2.5, tint=0.9, lo=110, seed=11, top=True)
    shank(c, 1, SK, (0.066, 0.044, 0.048, 0.029), 260, 40, seed=9); a, k = J[14], J[15]
    c.sculpt(U(cone(a, a + (k - a) * 0.72, 0.07, 0.05), ell(a + (k - a) * 0.8, 0.05), k=0.02), 90, pallor(SK, 3), 14, vox=0.018, kind="skin", rough=0.6, lo=22); gash(c, a + (k - a) * 0.9, 0.05, 14, (0, -1, 0.3)); c.tube([a + (k - a) * 0.86, a + (k - a) * 1.04], [0.018, 0.014], "#e6e0c8", 14, seg=6, kind="skin", lo=6)
    for s in (1, -1):
        arm(c, s, (0.078, 0.064, 0.056), grime("#cfccc0", 12 + s, low="#5f6638"), -0.45, rag=0.08, flare=1.15, lo=22, seed=s, seg=9)
        limb(c, s, SK, (0.054, 0.039, 0.047, 0.03), 230, 40, seed=13 + s, to=0.2); paw(c, s, SK, 1.5, tris=290, claw=1.2, curl=0.7, seed=13 + s, nails="#3a3420", lo=30)
        e, w = J[6 if s > 0 else 9], J[7 if s > 0 else 10]  # bindweed round the arm
        c.tube([e + (w - e) * (0.08 + 0.1 * i) + V([math.sin(i * 1.7) * 0.05, 0, math.cos(i * 1.7) * 0.05]) * (1 - 0.04 * i) for i in range(9)], [0.006] * 9, "#5f7a34", 6 if s > 0 else 9, seg=4, lo=0, wash=0)
        for i in (1, 4, 7): q = e + (w - e) * (0.08 + 0.1 * i) + V([math.sin(i * 1.7), 0, math.cos(i * 1.7)]) * 0.055; c.tube([q, q + V([math.sin(i * 1.7) * 0.03, 0.02, math.cos(i * 1.7) * 0.03]), q + V([math.sin(i * 1.7) * 0.06, 0.0, math.cos(i * 1.7) * 0.06])], [(0.004, 0.003), (0.022, 0.003), (0.002, 0.002)], "#7f9a40", 6 if s > 0 else 9, seg=4, ref=(0, 1, 0), lo=0, wash=0)
    # turf, blades and mushrooms on its back
    c.sculpt(disp(ell([0, cy + 0.0, -0.085], [0.18, 0.24, 0.065]), lambda p: 0.014 * np.sin(p[:, 0] * 60) * np.sin(p[:, 1] * 50) + 0.006 * np.sin(p[:, 0] * 130 + p[:, 1] * 90)), 300, lambda v: np.where((vnoise(v, 16, 4) > 0.6)[:, None], ms("#6b5a3a", 2)(v), ms("#66752f", 1)(v)), "torso_noarm", vox=0.0165, kind="fur", lo=0); c.low.append(lambda q: q.loft([([0, cy + 0.22, -0.09], 0.05, 0.03), ([0, cy + 0.08, -0.1], 0.16, 0.06), ([0, cy - 0.1, -0.095], 0.16, 0.06), ([0, cy - 0.24, -0.085], 0.05, 0.03)], ms("#66752f", 1), "torso_noarm", seg=6, kind="fur", wash=0))
    rng = np.random.default_rng(3)
    for i in range(26):
        y = hy + 0.04 + rng.random() * (sy - hy); x = (rng.random() - 0.5) * 0.3; b = V([x, y, -0.105 - 0.03 * (1 - (x / 0.18) ** 2)]); d = V([(rng.random() - 0.5) * 0.12, 0.09 + rng.random() * 0.1, -0.11 - rng.random() * 0.12])
        c.tube([b, b + d * 0.55, b + d * V([1.2, 0.7, 1.1])], [(0.015, 0.004), (0.012, 0.0035), (0.002, 0.002)], ["#7a8f3c", "#a39c4c", "#5f7a34", "#b39752"][i % 4], "torso_noarm", seg=3, lo=6 if i % 4 == 0 else 0, wash=0, cap=(False, False))
    for i, (x, y) in enumerate(((0.09, 0.06), (0.125, 0.03), (0.1, 0.0), (-0.1, -0.1), (-0.075, -0.13))):
        q = V([x, cy + y, -0.135]); r = 0.028 - 0.004 * (i % 3); c.lathe([(0.008, 0), (0.008, 0.035), (r, 0.032), (r * 0.8, 0.048), (0.001, 0.056)], lambda v: hexc("#d9cba6") * (0.75 + 0.4 * vnoise(v, 60, 1))[:, None], "torso_noarm", q, (-80, 0, 0), 8, lo=0, kind="flesh", rough=0.5)
    return fit(c, 4860)


@person
def echo():
    """The sound man: horns on his back still play what they heard last"""
    c = Dead("echo", skel(1.74, sh=0.178)); J = c.J; SK = "#c0cdc9"; hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 1.18, gape=0.9, jaw=1.0, w=0.98, sad=1.2, nose=1.1, seed=11, spot="#80708a", nk=0.85, tris=840, lo=120, scalp=("#3d3a3c", -0.03, [((0, -0.045, 0.1), (0.082, 0.125, 0.088))]))
    mane(c, P, 1.18, "#3d3a3c", [ell((0, 0.035, -0.018), (0.095, 0.104, 0.11)), ell((0.03, 0.1, 0.05), (0.05, 0.03, 0.045))], 230, 36, carve=[ell((0, -0.045, 0.1), (0.082, 0.125, 0.088)), ell((0, -0.1, 0.0), (0.12, 0.08, 0.1))])
    rib_chest(c, SK, 0.138, 0.098, 90, 9)
    garment(c, [(ny + 0.012, 0.07, 0.064), (sy + 0.045, 0.126, 0.08), (sy + 0.002, 0.17, 0.102), (sy - 0.08, 0.174, 0.124), (cy - 0.02, 0.17, 0.124), (hy + 0.13, 0.152, 0.114), (hy + 0.03, 0.158, 0.12), (hy - 0.15, 0.176, 0.134)], grime("#c3bfb2", 12, y0=1.1, stains=[([0.1, hy, 0.12], 0.07, "#5f3a34")], seam=lambda v: (np.abs(v[:, 0]) < 0.006) * (v[:, 2] > 0) * 0.8), "skirt0.55", 22, 13, folds(4, 0.009, cy, hy, 0.006, 11), holes=[(-50, hy + 0.12, 0.045, 0.06), (70, hy - 0.02, 0.05, 0.05)], rag=0.06, ragn=3.5, tint=0.9, lo=120, seed=12)
    B0 = settle(c, len(c.parts) - 1, 390)
    # gramophone horns on a back frame: fluted petals, brass outside, dark and lit within
    for s, tilt, r, y in ((1, 24, 0.23, 0.2), (-1, -34, 0.18, 0.28)):
        base = V([s * 0.09, cy + 0.02, -0.17]); M = (28, s * 26, -tilt); R = rotm(*M); a_, b_ = ("#c99648", "#8e5f34") if s > 0 else ("#a8604c", "#6d3a34")
        pr = [(0.02, 0.0), (0.024, 0.1), (0.036, 0.2), (0.07, 0.285), (r * 0.62, 0.345), (r * 0.86, 0.385), (r, 0.4), (r * 0.985, 0.392), (r * 0.8, 0.372), (r * 0.5, 0.315), (0.045, 0.24), (0.012, 0.2)]; n = len(pr); N = 16

        def hornc(v, base=base, R=R, a_=a_, b_=b_, n=n, N=N):
            i = np.arange(len(v)) // N; an = np.arange(len(v)) % N; k = np.where((i < 6)[:, None], hexc(a_), np.where((i < 8)[:, None], hexc("#e6c078"), hexc(b_))) * (0.72 + 0.4 * vnoise(v, 10, 4))[:, None]
            return k * np.where((an % 2 == 0)[:, None], 1.0, 0.72) * np.where((i >= 10)[:, None], 0.35, 1.0)
        c.lathe(pr, hornc, "torso_noarm", base, M, N, rough=0.35, metal=0.5, crease=60, kind="metal", lo=84, wash=0); p = c.parts[-1]; p["keep"] = True
        q = (p["v"] - base) @ R; an = np.arange(len(q)) % N; g = np.linalg.norm(q[:, [0, 2]], axis=1); fl = np.where(an % 2 == 0, 1.05, 0.95); w = ss(0.05, r, g); q[:, 0] *= 1 + (fl - 1) * w; q[:, 2] *= 1 + (fl - 1) * w; q[:, 1] += np.where(an % 2 == 0, 0.014, -0.008) * w; p["v"] = q @ R.T + base
        c.sculpt(ell(base + R @ V([0, 0.285, 0]), 0.045), 50, lambda v: hexc("#8fea3a") * 0.95 * np.ones((len(v), 1)), "torso_noarm", vox=0.018, emis=0.75, lo=12, wash=0)
        c.lathe([(0.03, 0.0), (0.034, 0.006), (0.034, 0.03), (0.024, 0.036)], "#5f6a6c", "torso_noarm", base + R @ V([0, 0.06, 0]), M, 10, metal=0.6, rough=0.3, kind="metal", lo=0)
    wd = lambda v: hexc("#7d5c3c") * (0.72 + 0.35 * vnoise(v * V([1, 8, 1]), 9, 2) + 0.15 * vnoise(v, 40, 1))[:, None]
    c.box([0, cy - 0.06, -0.165], [0.24, 0.28, 0.09], wd, "torso_noarm", bevel=0.012, kind="plain", lo=12)
    for y in (0.04, -0.16): c.box([0, cy + y, -0.166], [0.252, 0.022, 0.1], "#5a5f60", "torso_noarm", bevel=0, metal=0.6, rough=0.4, lo=0, kind="metal")
    c.lathe([(0.001, 0.008), (0.07, 0.008), (0.074, 0.004), (0.074, 0)], lambda v: np.where((np.hypot(v[:, 0], v[:, 1] - cy + 0.06) < 0.028)[:, None], hexc("#a8483a"), hexc("#1f2224")), "torso_noarm", [0, cy - 0.06, -0.212], (-90, 0, 0), 12, rough=0.25, lo=0, wash=0); c.lathe([(0.001, 0.0095), (0.024, 0.0095), (0.026, 0.008)], "#b04a3a", "torso_noarm", [0, cy - 0.06, -0.213], (-90, 0, 0), 10, lo=0, wash=0)
    # radio on the chest
    m = V([0.0, cy - 0.06, 0.168]); c.box(m, [0.25, 0.155, 0.075], lambda v: hexc("#8fa199") * (0.78 + 0.35 * vnoise(v, 14, 3))[:, None], "torso_noarm", (-4, 0, 0), 0.014, rough=0.45, lo=12); c.box(m + V([0, 0, 0.034]), [0.225, 0.13, 0.012], "#5b4a3a", "torso_noarm", (-4, 0, 0), 0.004, lo=0)
    c.lathe([(0.001, 0.004), (0.045, 0.006), (0.05, 0.014), (0.055, 0.014), (0.058, 0.0)], lambda v: np.where((np.sin(np.linalg.norm(v - m - V([-0.055, 0, 0.045]), axis=1) * 420) > 0)[:, None], hexc("#23282a"), hexc("#4c5658")), "torso_noarm", m + V([-0.055, 0, 0.04]), (86, 0, 0), 14, lo=10, wash=0)
    c.box(m + V([0.058, 0.028, 0.041]), [0.085, 0.034, 0.008], "#a6ee48", "torso_noarm", (-4, 0, 0), 0.0, emis=0.7, lo=12, wash=0); c.box(m + V([0.07, 0.028, 0.046]), [0.004, 0.034, 0.004], "#a8302a", "torso_noarm", (-4, 0, 0), 0.0, lo=0, wash=0)
    for x in (0.036, 0.062, 0.088): c.lathe([(0.001, 0.02), (0.01, 0.018), (0.013, 0)], "#d9c68a", "torso_noarm", m + V([x, -0.03, 0.04]), (86, 0, 0), 8, metal=0.4, rough=0.3, lo=0, wash=0)
    c.tube([m + V([0.1, 0.07, 0]), m + V([0.15, 0.2, 0.02]), m + V([0.13, 0.33, 0.05])], [0.004, 0.003, 0.002], "#b9c0c0", "torso_noarm", seg=4, metal=0.7, rough=0.3, lo=0)
    for s in (1, -1): sash(c, B0, [(s * 0.1, cy + 0.02), (s * 0.108, sy - 0.02), (s * 0.1, sy + 0.032)], 0.018, "#5e4a34", lift=0.01, kind="leather"); sash(c, B0, [(s * 0.1, sy + 0.032), (s * 0.1, sy - 0.03), (s * 0.095, cy + 0.02)], 0.018, "#5e4a34", back=True, lift=0.01, kind="leather")
    # tin cans on a cord round the waist
    c.tube([V([math.sin(a) * 0.178, hy - 0.02 - 0.012 * abs(math.sin(a * 3)), math.cos(a) * 0.14]) for a in np.linspace(-2.2, 2.2, 13)], [0.005] * 13, "#8a7a58", (0, 11, 14), seg=4, lo=0, wash=0)
    for i in range(6):
        a = -1.9 + i * 0.76; p = V([math.sin(a) * 0.2, hy - 0.1 - 0.035 * (i % 2), math.cos(a) * 0.158]); bn = (0, 11 if p[0] > 0 else 14); K = ["#c3c7be", "#b04e3a", "#c3c7be", "#5f9088", "#cfa844", "#c3c7be"][i]; T = (0, 0, 12 * (-1) ** i)
        c.tube([p + V([0, 0.08, 0]), p + V([0, 0.035, 0])], [0.004, 0.004], "#8a7a58", bn, seg=3, lo=0)
        c.lathe([(0.029, 0.0), (0.03, 0.022), (0.03, 0.054), (0.029, 0.074), (0.001, 0.066)], lambda v, K=K, p=p: np.where((np.abs(v[:, 1] - p[1]) < 0.024)[:, None], hexc(K), hexc("#b9bcb4")) * (0.75 + 0.4 * vnoise(v, 40, 2))[:, None], bn, p - V([0, 0.035, 0]), T, 8, rough=0.3, metal=0.55, crease=40, kind="metal", lo=14, wash=0)
    # earphones
    c.tube([P(0.1 * math.cos(a), 0.0 + 0.14 * math.sin(a), 0) for a in np.linspace(0, math.pi, 9)], [(0.014, 0.006)] * 9, "#2c3234", 4, seg=5, ref=(0, 0, 1), lo=20, kind="leather")
    for s in (1, -1): c.lathe([(0.001, 0.026), (0.026, 0.024), (0.034, 0.014), (0.042, 0.012), (0.044, 0.0)], lambda v: hexc("#4f585a") * (0.8 + 0.3 * vnoise(v, 40, 1))[:, None], 4, P(s * 0.09, 0.0, 0), (0, 0, -s * 90), 9, lo=14, kind="leather")
    c.tube([P(0.095, -0.04, 0.0), P(0.1, -0.13, 0.03), [0.13, sy - 0.06, 0.12], m + V([0.12, 0.03, 0.02])], [0.005] * 4, "#1f2325", (2, 3, 4), seg=4, lo=0, wash=0)
    arm(c, 1, (0.066, 0.055, 0.047), grime("#c3bfb2", 13), 0.88, flare=1.2, lo=34); arm(c, -1, (0.068, 0.056, 0.05), grime("#c3bfb2", 14), -0.35, rag=0.06, flare=1.1, lo=22, seed=3); limb(c, 1, SK, tris=60, to=0.9, lo=0); limb(c, -1, SK, tris=190, to=0.25, seed=5)
    paw(c, 1, SK, 1.14, tris=160, seed=5); paw(c, -1, SK, 1.14, tris=160, seed=8, curl=0.8); pc = grime("#5a5560", 8, y0=0.6)
    for s in (1, -1): trouser(c, s, (0.088, 0.066, 0.06), pc, 0.88, seed=s + 6, lo=40); shoe(c, s, "#6a4632", 1.08, tris=170, lo=28, laces="#1d1815")
    garment(c, [(hy + 0.04, 0.155, 0.115), (hy - 0.09, 0.162, 0.12), (hy - 0.12, 0.13, 0.1)], pc, "torso", 14, 3, None, lo=0, tint=0, hemin=False)
    return fit(c, 4850)


@person
def mender():
    """The wardrobe keeper: sews the fallen up again"""
    c = Dead("mender", skel(1.7, sh=0.185, lean=0.02)); J = c.J; SK, SACK = "#c0cecb", "#b9a57a"; hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    h = J[4] + V([0, 0.12, 0.03]); P = lambda x, y, z: h + V([x, y, z]); y = cy
    weave = lambda col, sd=0: (lambda v: hexc(col) * (0.78 + 0.3 * vnoise(v, 9, sd) + 0.14 * vnoise(v, 60, sd))[:, None] * np.where((vnoise(v, 7, sd + 3) > 0.68)[:, None], V([0.72, 0.64, 0.58]), 1))
    # stitched sackcloth hood with a hanging point, sockets cut out
    hd = U(ell(P(0, 0.0, 0), [0.112, 0.133, 0.122]), cone(P(0, 0.09, -0.03), P(0.03, 0.2, -0.1), 0.062, 0.022), cone(P(0.03, 0.2, -0.1), P(0.05, 0.17, -0.17), 0.022, 0.012), cone(P(0, -0.08, -0.01), P(0, -0.17, -0.02), 0.088, 0.105), ell(P(0, -0.03, 0.1), (0.022, 0.03, 0.03)), k=0.04)
    hd = disp(hd, lambda p: 0.005 * np.sin(p[:, 1] * 62 + 2 * np.sin(p[:, 0] * 30)) * (0.4 + ss(-0.02, -0.1, p[:, 1] - h[1])) + 0.004 * np.sin(np.arctan2(p[:, 0], p[:, 2] - h[2]) * 7 + p[:, 1] * 18) * ss(0.02, 0.08, np.hypot(p[:, 0], p[:, 2] - h[2])))
    hd = sub(hd, *[ell(P(s * 0.044, 0.018 + 0.004 * s, 0.112), [0.0255, 0.021, 0.03]) for s in (1, -1)], k=0.006)

    def hc(v):
        cc = weave(SACK, 2)(v); q = v - h
        for s in (1, -1): d = np.linalg.norm((q - V([s * 0.044, 0.018 + 0.004 * s, 0.112])) / V([0.0255, 0.021, 0.03]), axis=1); t = ss(1.3, 1.06, d)[:, None]; cc = cc * (1 - t) + hexc("#17110f") * t
        run = (ss(0.55, 0.7, vnoise(v * V([1, 0.2, 1]), 60, 5)) * ss(-0.05, -0.07, q[:, 1]) * ss(-0.16, -0.1, q[:, 1]) * (q[:, 2] > 0.06) * (np.abs(q[:, 0]) < 0.06))[:, None]; cc = cc * (1 - 0.7 * run) + hexc("#5a2426") * 0.7 * run
        return cc * (1 - 0.45 * (np.abs(q[:, 0] - 0.006) < 0.004) * (q[:, 1] > 0.045))[:, None]
    c.sculpt(hd, 900, hc, (3, 4), vox=0.0095, rough=0.95, kind="cloth", lo=140, wash=0.7); c.parts[-1]["keep"] = True; H0 = len(c.parts) - 1; on = lambda x, yy, l=0.003: onto(c, H0, x, h[1] + yy, l)
    for s in (1, -1): c.sculpt(ell(P(s * 0.044, 0.018 + 0.004 * s, 0.099), 0.0118), 28, GLOW, 4, vox=0.006, emis=0.95, lo=0, wash=0); c.low.append(lambda q, s=s: q.tube([P(s * 0.046, 0.02, 0.1), P(s * 0.046, 0.02, 0.124)], [0.015, 0.011], GLOW, 4, seg=4, cap=(False, True), emis=0.95, wash=0))
    st = lambda a, b, bn, r=0.0042, col="#3b2420": c.tube([a, (V(a) + V(b)) / 2 + (V(a) + V(b) - 2 * h) * 0.02, b], [r * 0.7, r, r * 0.7], col, bn, seg=3, lo=0, wash=0)
    for i in range(9): x = -0.064 + i * 0.016; q = -0.06 - 0.009 * math.sin(i * 1.1); c.tube([on(x - 0.004, q + 0.016), on(x, q, 0.005), on(x + 0.004, q - 0.016)], [0.0032, 0.0042, 0.0032], "#2c1816", (3, 4), seg=3, lo=0, wash=0)
    c.tube([on(-0.075 + i * 0.01875, -0.06 - 0.009 * math.sin(i * 2.2), 0.002) for i in range(9)], [0.004] * 9, "#1d0f0d", (3, 4), seg=4, lo=0, wash=0)
    for i in range(5): c.tube([on(-0.008, 0.052 + i * 0.017), on(0.006, 0.054 + i * 0.017, 0.005), on(0.02, 0.056 + i * 0.017)], [0.003, 0.004, 0.003], "#2c1816", 4, seg=4, lo=0, wash=0)
    girdle(c, H0, h[1] - 0.122, 0, 360, 0.009, tone("#7a5a3c", 0.3, 60), 17, (3, 4), lift=0.013, kind="knit", dy=lambda t: -0.008 * math.cos(t))
    dr = grime("#cfccc3", 14, y0=0.9)
    garment(c, [(ny + 0.0, 0.08, 0.075, 0.018), (sy + 0.04, 0.13, 0.09, 0.012), (sy + 0.004, 0.182, 0.114, 0.014), (sy - 0.08, 0.186, 0.138, 0.014), (cy - 0.03, 0.18, 0.138, 0.012), (hy + 0.12, 0.166, 0.13, 0.006), (hy + 0.03, 0.174, 0.136), (hy - 0.12, 0.204, 0.165), (hy - 0.28, 0.23, 0.194), (0.5, 0.25, 0.214), (0.42, 0.26, 0.222)], dr, "skirt0.8", 26, 16, folds(7, 0.014, hy + 0.05, 0.48, 0.005, 6), holes=[(-100, hy - 0.2, 0.06, 0.09), (110, hy - 0.28, 0.06, 0.08)], rag=0.12, ragn=2.5, tint=0.95, lo=150, seed=14)
    B0 = settle(c, len(c.parts) - 1, 560)
    # apron with a pocket, stitched patches and old stains
    ap = grime("#ddd3b8", 15, y0=0.6, stains=[([0.02, hy + 0.05, 0.14], 0.12, "#7a3432"), ([-0.1, hy - 0.2, 0.19], 0.1, "#6d302e"), ([0.12, hy - 0.3, 0.2], 0.07, "#7a4a34")]); Y = [(cy + 0.05, 0.09), (cy - 0.05, 0.11), (hy + 0.12, 0.13), (hy + 0.05, 0.145), (hy - 0.06, 0.16), (hy - 0.18, 0.18), (hy - 0.3, 0.195), (hy - 0.39, 0.2)]; m = 10; vs = []
    for i, (yy, X) in enumerate(Y):
        for j in range(m): t = j / (m - 1) * 2 - 1; vs.append(onto(c, B0, X * t, yy + (0.05 * abs(math.sin(j * 1.7)) if i == 7 else 0), 0.009 + (0.006 * math.sin(j * 1.9) if i > 3 else 0)))
    c.add(np.array(vs), [t for i in range(7) for j in range(m - 1) for t in ((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1))], ap, "skirt0.8", kind="cloth", rough=0.9, crease=80, lo=50)
    c.box(onto(c, B0, -0.03, hy - 0.06, 0.018), [0.17, 0.1, 0.012], grime("#c9bd9e", 3), (0, 11, 14), (4, 0, 0), 0.004, kind="cloth", lo=0)
    q = onto(c, B0, -0.07, hy - 0.0, 0.026)  # scissors in the pocket
    for s in (1, -1): c.tube([q + V([s * 0.017 + 0.015 * math.sin(a), 0.03 + 0.018 * math.cos(a), 0]) for a in np.linspace(0, 6.283, 8)], [0.004] * 8, "#aeb6b8", (0, 14), seg=4, cap=(False, False), metal=0.7, rough=0.3, kind="metal", lo=0, wash=0); c.tube([q + V([s * 0.012, 0.014, 0]), q + V([-s * 0.006, -0.04, -0.004])], [0.005, 0.004], "#aeb6b8", (0, 14), seg=4, metal=0.7, rough=0.3, kind="metal", lo=0, wash=0)
    for i, (x, K) in enumerate(((0.012, "#b23a3a"), (0.042, "#4f8a92"))): c.lathe([(0.017, 0), (0.017, 0.006), (0.0125, 0.008), (0.0125, 0.034), (0.017, 0.036), (0.017, 0.042), (0.001, 0.042)], K, (0, 11, 14), onto(c, B0, x, hy - 0.024, 0.028), (0, 0, 10 * (-1) ** i), 7, lo=0, kind="cloth", wash=0)
    # tape measure round the neck, pincushion on the wrist
    tp = lambda v: np.where((np.sin(v[:, 1] * 260) > 0.5)[:, None], hexc("#6a4a20"), hexc("#e0bd52"))
    for s, l in ((1, 0.3), (-1, 0.2)): c.tube([V([s * 0.03, ny + 0.01, -0.09]), V([s * 0.105, ny + 0.012, 0.01]), V([s * 0.1, ny - 0.05, 0.108])] + [onto(c, B0, s * (0.095 - 0.01 * i), ny - 0.1 - l * i / 3, 0.014) for i in range(4)], [(0.0125, 0.003)] * 7, tp, "torso_noarm", seg=4, ref=(0, 0, 1), lo=10, wash=0, kind="cloth")
    # the sack: a lumpy load, limbs pressing out, roped shut
    sk = U(ell([0.0, y + 0.02, -0.27], [0.23, 0.24, 0.19]), ell([0.08, y + 0.2, -0.24], [0.13, 0.12, 0.12]), ell([-0.12, y - 0.13, -0.28], [0.15, 0.13, 0.14]), cone([0.0, y + 0.22, -0.2], [0.02, y + 0.33, -0.17], 0.07, 0.045), cone([0.1, y - 0.1, -0.4], [0.17, y + 0.02, -0.4], 0.05, 0.04), k=0.05); sk = U(sk, ell([0.03, y + 0.36, -0.165], [0.075, 0.03, 0.06]), k=0.02)
    sk = disp(sk, lambda p: 0.006 * np.sin(p[:, 0] * 34 + p[:, 1] * 20) + 0.0055 * np.sin(p[:, 1] * 50 + 2 * np.sin(p[:, 0] * 16)) + 0.006 * np.sin(np.arctan2(p[:, 0], p[:, 2] + 0.17) * 11) * ss(y + 0.2, y + 0.3, p[:, 1]) * ss(0.01, 0.04, np.hypot(p[:, 0], p[:, 2] + 0.17)))
    patch = lambda v: (np.abs(v[:, 0] - 0.06) < 0.065) & (np.abs(v[:, 1] - y - 0.09) < 0.055) & (v[:, 2] < -0.3)
    c.sculpt(sk, 900, lambda v: np.where(patch(v)[:, None], weave("#7b6f86", 4)(v), weave(SACK, 5)(v)), "torso_noarm", vox=0.0165, rough=0.95, kind="cloth", lo=150, wash=0.8); S0 = len(c.parts) - 1
    for i in range(5): a, b = onto(c, S0, 0.0 + i * 0.03, y + 0.155, 0.003, True), onto(c, S0, 0.004 + i * 0.03, y + 0.13, 0.003, True); st(a, b, "torso_noarm", 0.004); a, b = onto(c, S0, 0.0 + i * 0.03, y + 0.045, 0.003, True), onto(c, S0, 0.004 + i * 0.03, y + 0.022, 0.003, True); st(a, b, "torso_noarm", 0.004)
    c.tube([V([0.012 + math.sin(a) * 0.062, y + 0.315, -0.172 + math.cos(a) * 0.056]) for a in np.linspace(0, 6.283, 11)], [0.011] * 11, "#7a5a3c", "torso_noarm", seg=5, cap=(False, False), kind="knit", lo=0)
    c.tube([[0.02, y + 0.31, -0.13], [0.05, y + 0.26, -0.02], onto(c, B0, 0.08, y + 0.1, 0.02), onto(c, B0, 0.05, y + 0.03, 0.026), onto(c, B0, 0.01, y - 0.05, 0.026), onto(c, B0, -0.03, y - 0.12, 0.024)], [0.013] * 6, tone("#7a5a3c", 0.3, 60), "torso_noarm", seg=5, kind="knit", lo=16)
    # an arm that has worked its way out
    a, b = V([-0.12, y + 0.06, -0.4]), V([-0.2, y + 0.2, -0.47]); F_ = [cone(a, b, 0.034, 0.024), ell(b + V([-0.012, 0.03, -0.006]), (0.028, 0.034, 0.018))] + [cone(b + V([-0.032 + i * 0.015, 0.05, -0.008]), b + V([-0.05 + i * 0.022, 0.1 - 0.01 * abs(i - 1.5), -0.02 + 0.012 * (i % 2)]), 0.0085, 0.0065) for i in range(4)]
    c.sculpt(U(*F_, k=0.012), 200, pallor(SK, 8), "torso_noarm", vox=0.0085, kind="skin", rough=0.6, lo=22); gash(c, onto(c, S0, 0.09, y - 0.1, -0.012, True), 0.05, "torso_noarm", (0.3, 0, -1), glow=True, lo=0)
    for s in (1, -1):
        arm(c, s, (0.07, 0.058, 0.054), grime("#cfccc3", 16 + s), 0.55, rag=0.03, flare=1.15, tint=0.95, lo=34, seed=s + 5, seg=10); limb(c, s, SK, (0.045, 0.034, 0.04, 0.025), 120, 30, seed=15 + s, to=0.7); paw(c, s, SK, 1.16, tris=190, claw=0.7, curl=0.7, seed=15 + s); shank(c, s, SK, (0.055, 0.042, 0.045, 0.028), 190, 34, top=0.7, seed=16 + s)
        o = 7 if s > 0 else 10; w, e = J[o], J[o - 1]; d = (w - e) / np.linalg.norm(w - e)
        for i in range(3):  # long needles held between the fingers
            a = w + d * 0.1 + V([0, 0, 0.03 - i * 0.03]); b = a + d * (0.28 - 0.03 * i) + V([s * 0.02 * (i - 1), 0, 0.05 * (1 - i)]); c.tube([a - d * 0.02, a, b], [0.004, 0.008, 0.0016], "#e6ece8", o, seg=3, metal=0.8, rough=0.2, emis=0.1, kind="metal", lo=8, wash=0)
        if s > 0: c.tube([w + d * 0.36, w + d * 0.25 + V([0.05, -0.05, 0.09]), w + V([0.0, -0.1, 0.12]), [0.1, hy - 0.05, 0.19]], [0.0045] * 4, "#c23c3c", (7, 0), seg=4, lo=8, wash=0)
        else: c.sculpt(ell(w - d * 0.04 + V([-0.02, 0.0, 0.03]), (0.03, 0.028, 0.03)), 50, "#a83a3a", 9, vox=0.012, kind="cloth", lo=0)
    return fit(c, 4850)


LO = dict(drifter_a=660, drifter_b=680, drifter_c=690, skitter=760, listener=860, blister=880, slab=890, gob=820, crier=760, low=820, echo=890, mender=880)
