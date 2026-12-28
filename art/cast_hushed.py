"""The Hushed, from drifter to mender. LO is the triangle target of each light crowd version."""
from cast import *  # noqa
from cast import BUILD, person, sheet, path_frames, curve as path  # noqa

GLOW = "#94f03c"     # their eyes
DARK = "#2a1418"     # inside a mouth or a wound
BLOOD = "#6b2a2c"
TOOTH = "#e6dfc0"
SHOW = bool(os.environ.get("SHOW"))
NEAR = 6820          # triangles a near mesh may have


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


def slope(f, p, e=0.0022):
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


def hollow(f, v, r=0.009):
    """the same, asked of the form and not of its triangles, so paint in the folds is as smooth as the form"""
    n = slope(f, v); a = np.cross(n, V([0.31, 0.87, 0.38])); a /= np.maximum(1e-6, np.linalg.norm(a, axis=1))[:, None]; b = np.cross(n, a); s = 0
    for t in np.arange(6) * math.pi / 3: s = s + f(v + (a * math.cos(t) + b * math.sin(t)) * r)
    return np.clip(-(s / 6 - f(v)) / r * 2.6, -1, 1)


def onform(f, v, n=5):
    """moves points onto the surface of a form"""
    for _ in range(n): v = v - slope(f, v) * np.clip(f(v), -0.004, 0.004)[:, None] * 0.85
    return v


class Dead(Char):
    """A Char whose sculpted parts keep the smooth normals of their field, with folds washed dark and edges brushed
    light, and whose crowd version is set part by part: lo is the triangle count there, 0 leaves the part out.
    low holds what is built anew for the crowd version: limbs and cloth as few-sided tubes. few is on while that is built:
    everywhere else round things get more sides than they are written with."""
    few = False; more = 1.5

    def __init__(self, name, joints):
        super().__init__(name, joints); self.low = []

    def add(self, v, f, col, bind, lo=None, wash=0.55, field=None, **kw):
        super().add(v, f, col, bind, **kw)
        p = self.parts[-1]; p["lo"] = lo; p["field"] = field
        if wash and len(p["f"]) > 12:
            k = hollow(field, p["v"]) if field is not None else np.clip(curve(p["v"], p["f"]) * 1.6, -1, 1)
            p["c"] = np.clip(p["c"] * (1 - wash * np.maximum(k, 0) * 0.8 + wash * np.maximum(-k, 0) * 0.35)[:, None], 0, 1)
        return self

    def sculpt(self, f, tris, col, bind, vox=0.012, dense=None, sym=False, crease=100, wash=0.3, **kw):
        if not self.few: tris = int(tris * (self.more if tris > 40 else 2.2)); vox = vox * 0.74
        v, q = nets(f, vox); v, t = thin(v, q, tris, dense, sym)
        if not self.few: v = onform(f, v)
        return self.add(v, t, col, bind, crease=crease, field=f, wash=wash, **kw)

    def sides(self, seg, r):
        """how many sides a round thing of this radius gets"""
        if self.few or seg < 5: return seg
        return max(seg, min(26, int(round(seg * (1.0 if r < 0.007 else 1.25 if r < 0.016 else 1.5 if r < 0.05 else 1.7)))))

    def tube(self, pts, radii, col, bind, seg=8, fold=None, **kw):
        big = max(max(x) if hasattr(x, "__len__") else x for x in radii)
        if not self.few and fold is None:
            r0 = radii[len(radii) // 2]; rnd = not hasattr(r0, "__len__") or min(r0) > 0.45 * max(r0)
            if seg == 4 and rnd and big > 0.0055: seg = 6
            if 2 < len(pts) < 9: pts, radii = self.bend(pts, radii)
        return super().tube(pts, radii, col, bind, seg=self.sides(seg, big), fold=fold, **kw)

    def bend(self, pts, radii):
        """more rings where a path turns, on a smooth curve through the given ones. Rings laid close together, and sharp steps, stay as they are"""
        P = np.array([V(p, float) for p in pts]); R = np.array([x if hasattr(x, "__len__") else (x, x) for x in (list(radii) + [radii[-1]] * len(pts))[:len(pts)]], float); m = len(P)
        X = np.concatenate([P, R], 1); h = np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=1), 1e-6); d = np.diff(X, axis=0) / h[:, None]; T = np.zeros_like(X); T[0], T[-1] = d[0], d[-1]
        for i in range(1, m - 1): T[i] = (d[i - 1] * h[i] + d[i] * h[i - 1]) / (h[i] + h[i - 1])
        out = [X[0]]
        for i in range(m - 1):
            a = np.arccos(np.clip(T[i][:3] @ T[i + 1][:3] / max(1e-9, np.linalg.norm(T[i][:3]) * np.linalg.norm(T[i + 1][:3])), -1, 1)); step = np.abs(d[i][3:]).max()
            k = 1 if step > 0.9 or h[i] < 0.012 or (a < 0.22 and (i in (0, m - 2) or np.abs(T[i][3:] - T[i + 1][3:]).max() * h[i] < 0.004)) else 2
            for q in range(1, k):
                t = q / k; t2, t3 = t * t, t ** 3; y = (2 * t3 - 3 * t2 + 1) * X[i] + (t3 - 2 * t2 + t) * h[i] * T[i] + (3 * t2 - 2 * t3) * X[i + 1] + (t3 - t2) * h[i] * T[i + 1]; y[3:] = np.clip(y[3:], np.minimum(R[i], R[i + 1]), np.maximum(R[i], R[i + 1]) * 1.05); out.append(y)
            out.append(X[i + 1])
        out = np.array(out); return [x[:3] for x in out], [tuple(x[3:]) for x in out]

    def loft(self, rings, col, bind, seg=14, fold=None, hem=None, **kw):
        return super().loft(rings, col, bind, seg=self.sides(seg, max(r[1] for r in rings)), fold=fold, hem=hem, **kw)

    def lathe(self, prof, col, bind, c=(0, 0, 0), rot=(0, 0, 0), seg=12, **kw):
        return super().lathe(prof, col, bind, c, rot, seg if kw.pop("exact", False) else self.sides(seg, max(r for r, _ in prof)), **kw)

    def lighter(self, target, keep=()):
        out = Dead(self.name + "_lo", self.J); out.few = True; L = []
        for p in self.parts:
            n = len(p["f"]); w = p.get("lo")
            if w is None: w = 0 if n < 160 else max(12, n // 13)
            if w: L.append((p, n, w))
        for f in self.low: f(out)
        new, out.parts, out.low = out.parts, [], []
        k = min(1, (target - sum(len(p["f"]) for p in new)) / max(1, sum(min(n, w) for _, n, w in L)) * 0.97)
        for p, n, w in L:
            w = int(w * k)
            if w >= n: out.parts.append(dict(p)); continue
            tol = max(0.012, 0.07 * (p["v"].max(0) - p["v"].min(0)).max())
            for t in (1, 1.5, 2.2, 3.5, 99):  # small shells can collapse into spikes: give those a little more
                v, f = (thin(p["v"], p["f"], max(4, int(w * t)), p.get("dense")) if w * t < n else (p["v"], p["f"]))
                if len(f) >= 4 and (v.max(0) - p["v"].max(0)).max() < tol and (p["v"].min(0) - v.min(0)).max() < tol: break
            near = np.array([np.argmin(((p["v"] - x) ** 2).sum(1)) for x in v])
            q = dict(p, v=v, f=f, c=p["c"][near], m=p["m"][near], W=p["W"][near], cr=max(p["cr"], 80)); q["c"] = np.clip(q["c"] * 1.06, 0, 1); q.pop("n", None); q.pop("fine", None)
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
            g = slope(f, v[idx]); ok = (g * n[idx]).sum(1) > 0.35; t = 0.85 if self.name.endswith("_lo") else 0.97
            m = g[ok] * t + n[idx[ok]] * (1 - t); n[idx[ok]] = m / np.linalg.norm(m, axis=1)[:, None]
        return geo


def recut(p, tris):
    a = len(p["v"]), len(p["c"])
    if a[0] != a[1]: print("uneven", a)
    v, f = thin(p["v"], p["f"], tris, p.get("dense"))
    if p.get("field") is not None: v = onform(p["field"], v, 3)
    near = np.array([np.argmin(((p["v"] - x) ** 2).sum(1)) for x in v]); p.update(v=v, f=f, c=p["c"][near], m=p["m"][near], W=p["W"][near]); p.pop("_bvh", None); p.pop("n", None)


def fit(c, budget=NEAR):
    """bring a character under its triangle budget: the big plain parts give way first, then hands, shoes and body cloth, the face never"""
    budget = max(budget, NEAR); size = lambda P: sum(len(p["f"]) for p in P); n = size(c.parts)
    if SHOW: print("   ", *sorted(((len(p["f"]), "*" if p.get("keep") else "", [k_ for k_, v_ in KIND.items() if v_ == round(p["m"][0, 4] * 255)][0], np.round((p["v"].max(0) + p["v"].min(0)) / 2, 2).tolist()) for p in c.parts), key=lambda x: -x[0])[:34], sep="\n    ")
    soft = [p for p in c.parts if p.get("n") is None and p.get("dense") is None and len(p["f"]) > 130 and p["cr"] > 45]; A = [p for p in soft if not p.get("keep")]; B_ = [p for p in soft if p.get("keep")]; rest = n - size(A) - size(B_)
    k = min(1, (budget - rest - size(B_)) / max(1, size(A))); q = 1.0
    if k < 0.8: k = max(k, min(0.8, (budget - rest) / max(1, size(A) + size(B_)))); q = min(1, (budget - rest - size(A) * k) / max(1, size(B_)))
    print(f"  {c.name}: {n} triangles, plain parts kept at {k:.2f}, hands and body at {q:.2f}", flush=True)
    if min(k, q) < 0.15: raise ValueError(f"{c.name}: {rest} triangles in parts that must stay")
    for P, t in ((A, k), (B_, q)):
        for p in P:
            if t < 1: recut(p, int(len(p["f"]) * t) - 1)
    return c


def settle(c, part, tris):
    """thin one part now and keep it so, before other things are laid on it"""
    p = c.parts[part]; recut(p, int(tris * 1.6)); p["keep"] = True
    return part


def put(f, c, s=1.0, rot=(0, 0, 0)):
    """a field made round the origin, moved, sized and turned"""
    c = V(c, float); M = rotm(*rot); lo, hi = f.box
    q = np.array([[a[0], b[1], d[2]] for a in (lo, hi) for b in (lo, hi) for d in (lo, hi)]) @ M.T * s + c

    def g(p): return f(((p - c) @ M) / s) * s
    g.box = (q.min(0), q.max(0))
    return g


def bump(q, c, r): return np.exp(-(((q - V(c)) / V(r)) ** 2).sum(1))


def mix(c, k, t): return c * (1 - t[:, None]) + (hexc(k) if isinstance(k, str) else k) * t[:, None]


def pallor(skin, seed=0, spot="#6d6a86", amt=0.3, vein=0.22):
    """cold skin: one even tone with wide, soft drifts of a second. Anything smaller reads as dirt"""
    a, b = hexc(skin) * 0.87, hexc(spot)

    def g(v):
        t = ss(0.45, 0.95, vnoise(v, 6.5, 11 + seed)) * amt * 0.8
        return mix(np.tile(a, (len(v), 1)), a * 0.45 + b * 0.55, t) * (0.97 + 0.06 * vnoise(v, 14, 7 + seed))[:, None]
    return g


def grid(c, G, col, bind, closed=True, **kw):
    """a sheet of cloth, skin or teeth laid on rows and columns of points"""
    kw.setdefault("wear", 0.0); kw.setdefault("lo", 0); kw.setdefault("wash", 0); sheet(c, np.asarray(G, float), col, bind, closed=closed, **kw); return c.parts[-1]


def eyeball(c, at, turn, r, col, bind=4, power=0.42, gaze=(0, 0), look=0.77):
    """a wet ball with a lit iris that fills most of the opening. The shader draws the iris (kind "eye"); the light is strongest in its ring"""
    R = np.array([0, 0.22, 0.44, 0.66, 0.92, 1.25]); n = 11; A = np.linspace(0, 2 * math.pi, n, endpoint=False); M = turn @ rotm(-gaze[1] * 57.3, gaze[0] * 57.3, 0)
    D = np.vstack([[0, 0, 1.0]] + [[math.sin(q) * math.sin(a), math.sin(q) * math.cos(a), math.cos(q)] for q in R[1:] for a in A]); e = np.concatenate([[0.0]] + [np.full(n, x) for x in (0.35, 1.0, 0.70, 0.15, 0.0)]) * power
    F = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [t for k in range(len(R) - 2) for i in range(n) for a, b in [(1 + k * n + i, 1 + k * n + (i + 1) % n)] for t in ((a, b + n, a + n), (a, b, b + n))]
    c.add(V(at) + D @ M.T * r, F, col, bind, rough=lambda _: 0.5 + 0.5 * D[:, 0] * look, metal=lambda _: 0.5 + 0.5 * D[:, 1] * look, emis=lambda _: e, crease=180, kind="eye", lo=0, wash=0); p = c.parts[-1]
    if (np.cross(p["v"][F[0][1]] - p["v"][0], p["v"][F[0][2]] - p["v"][0]) @ M[:, 2]) < 0: p["f"] = p["f"][:, ::-1]
    p["n"] = D @ M.T; p["fine"] = True; p["keep"] = True


def jaws(c, P, s, y, z, w, N, ln, up, seed, col=TOOTH, fang=0.0, bind=4, gum="#74404a", curve_=0.55, gone=0.05, lean=0.0):
    """a row of teeth set in a gum along the arch of the jaw: each one rounded, narrower at the tip, with a dark gap to the next. up: -1 they hang, 1 they stand"""
    rng = np.random.default_rng(seed + (7 if up > 0 else 0)); X = []; Lk = []; dp = []; tone_ = []
    for i in range(N):
        r = rng.random(); out = r < gone and 0 < i < N - 1; u0 = (i + 0.5) / N * 2 - 1; l = ln * (0.92 + 0.16 * rng.random()) * (1 - 0.22 * u0 * u0) * (1 + fang * (abs(abs(i - (N - 1) / 2) - max(1, N // 4)) < 0.6)) * (0.35 if out else 1); sh = (rng.random() - 0.5) * 0.0016
        for q in (-0.47, -0.27, 0.27, 0.47): X.append((i + 0.5 + q) / N * 2 - 1); Lk.append(l * (0.93 if abs(q) > 0.4 else 1)); dp.append((-0.0024 if abs(q) > 0.4 else 0) + sh - (0.004 if out else 0)); tone_.append((0.62 if abs(q) > 0.4 else 1.0) * (0.86 + 0.2 * rng.random()) * (0.5 if out else 1))
    X, Lk, dp, tone_ = map(np.array, (X, Lk, dp, tone_)); mid = (np.floor((X + 1) / 2 * N) + 0.5) / N * 2 - 1; rows, C = [], []
    for t, nar, dz, k in ((0.0, 0.96, 0.0002, 0.88), (0.96, 0.86, -0.0004, 1.2), (0.85, 0.84, -0.0055, 0.7)):
        x = (mid + (X - mid) * nar) * w; zz = z - curve_ * x * x / max(w, 1e-6) + dp + dz + lean * t; yy = y + up * Lk * t - up * 0.18 * x * x / max(w, 1e-6); rows.append([P(a, b, d) for a, b, d in zip(x, yy, zz)]); C.append(hexc(col)[None] * (tone_ * k)[:, None] * (V([1.0, 0.92, 0.80]) if t == 0 else 1))
    grid(c, rows, np.array(C), bind, closed=False, ref=P(0, y, z - 0.05), rough=0.28, crease=70, kind="plain", emis=0.05)
    a = np.linspace(-1.03, 1.03, 8) * w; Char.tube(c, [P(x, y - up * 0.0016 - up * 0.18 * x * x / w, z - 0.0040 - curve_ * x * x / w) for x in a], [(0.0036 * s, 0.0044 * s)] * 8, gum, bind, seg=5, ref=(0, 0, 1), kind="flesh", rough=0.3, wash=0, lo=0, crease=90)


def face(c, skin, s=1.18, gape=0.6, jaw=1.0, w=1.0, sad=0.0, nose=1.0, eyes=GLOW, tris=900, lo=190, off=(0, 0, 0), rot=(0, 0, 0), nk=1.0, teeth=(6, 5), seed=0, stubble=None, beard=None, scalp=None, spot="#6d6a86", ears=1.0, extra=None, cut=None, gaunt=1.0, amt=0.3, eye=1.0, pale=0.07, fang=0.12, brow=1.0, old=1.0, tongue=True, gaze=(0, 0), throat=None, rings=1.0):
    """A dead face: a skull with skin drawn tight over it. Deep sockets, each with a glassy eye and a lit iris between two heavy lids, cheekbones that stand out over hollow cheeks, a jaw that hangs open on real gums. pale: how much light the skin gives back in the dark, so that the dead read as pallid and never as dark skinned. Returns head space: P(x, y, z) and its center."""
    tris = max(tris, 900); lo = max(lo, 190); h = c.J[4] + V([0, 0.105 * s, 0.022 * s]) + V(off, float); R = rotm(*rot)
    P = lambda x, y, z: h + R @ (V([x, y, z]) * s)
    o = 0.045 * gape; k = jaw; g_ = max(0.0, gaunt)
    # the skull
    f = U(ell((0, 0.026, -0.014), (0.0815 * w, 0.0945, 0.1)), ell((0, 0.05, 0.03), (0.063 * w, 0.05, 0.057)), ell((0, -0.015, 0.03), (0.06 * w, 0.056, 0.05)), k=0.035)
    f = sub(f, mirror(ell((0.093 * w, 0.028, 0.05), (0.02 + 0.004 * g_, 0.034, 0.034))), k=0.02)                                           # temples
    f = U(f, mirror(cone((0.0325 * w, -0.0185, 0.0815), (0.0640 * w, -0.0135, 0.050), 0.0105, 0.0098)), mirror(cone((0.0640 * w, -0.0135, 0.050), (0.080 * w, -0.006, 0.004), 0.0095, 0.007)), k=0.013)     # cheekbones and the arch behind them
    f = U(f, ell((0, -0.0440, 0.0660), (0.034 * (0.5 + 0.5 * k), 0.021, 0.0265)), k=0.02)                                                    # what holds the upper teeth
    jb = U(cone((0.062 * (0.5 * w + 0.5 * k), -0.022, 0.004), (0.054 * k, -0.071 - o * 0.7, 0.016), 0.0135, 0.0145), cone((0.054 * k, -0.071 - o * 0.7, 0.016), (0.017 * k, -0.0985 - o, 0.0715), 0.0145, 0.0135), ell((0, -0.1015 - o, 0.0735), (0.024 * k, 0.0155, 0.0155)), k=0.012)
    jb = U(jb, cone((0.052 * w, -0.024, 0.050), (0.045 * k, -0.077 - o * 0.72, 0.040), 0.0068, 0.0072), k=0.010)                               # the string of the cheek
    f = U(f, mirror(jb), ell((0, -0.084 - o * 0.8, 0.026), (0.042 * k, 0.018, 0.044)), mirror(ell((0.0385 * (0.4 * w + 0.6 * k), -0.052 - o * 0.36, 0.044), (0.0125, 0.040 + o * 0.42, 0.034), (0, 24, 0))), k=0.013)     # and skin over the cheek, however far the jaw drops
    if nose: f = U(f, cone((0, 0.017, 0.0865), (0, -0.0165, 0.1045 + 0.006 * nose), 0.0072, 0.0098 * nose ** 0.6), mirror(ell((0.0108 * nose ** 0.7, -0.0225, 0.0955), (0.0074 * nose ** 0.5, 0.0066, 0.0095))), k=0.008)
    b0, b1, b2 = 0.0255 + 0.0065 * sad, 0.0310 + 0.001 * sad, 0.0225 - 0.0085 * sad
    f = U(f, mirror(U(cone((0.0095, b0, 0.0890), (0.0330 * w, b1, 0.0868), 0.0092 * brow, 0.0098 * brow), cone((0.0330 * w, b1, 0.0868), (0.0610 * w, b2, 0.0590), 0.0098 * brow, 0.0072), k=0.006)), k=0.0095)      # brow
    if ears: pass
    f = sub(f, mirror(ell((0.0335 * w, 0.0075, 0.0945), (0.0218, 0.0178, 0.0265), (0, 0, -9 * sad))), k=0.0075)                             # sockets
    if g_: f = sub(f, mirror(ell((0.0790 * w, -0.0500 - o * 0.3, 0.0500), V([0.0205, 0.030 + o * 0.32, 0.036]) * (0.72 + 0.24 * g_))), k=0.012)
    if nose: f = sub(f, mirror(cone((0.0058 * nose ** 0.6, -0.0290, 0.1000), (0.0050, -0.0200, 0.0960), 0.0033, 0.002)), k=0.0028)
    else: f = sub(f, mirror(cone((0.0074, -0.0205, 0.1010), (0.0028, 0.0060, 0.0950), 0.0074, 0.0030)), k=0.0035)
    if old: f = sub(f, mirror(cone((0.0195, -0.0225, 0.0965), (0.0330 * (0.6 + 0.4 * k), -0.0560 - o * 0.4, 0.0800), 0.0022, 0.0026)), k=0.0085)     # the fold from nose to mouth
    mc, mr = V([0, -0.071 - o * 0.52, 0.086]), V([0.0265 * k, 0.0105 + o * 0.6, 0.040])
    if gape > 0:
        f = sub(f, ell(mc, mr), k=0.0045); f1 = f
        f = disp(f1, lambda q: -0.0024 * np.exp(-((np.linalg.norm((q - mc) / mr, axis=1) - 1.15) / 0.10) ** 2) * ss(0.045, 0.065, q[:, 2]))                 # lips: a thin torn rim
    n = (c.J[3] - h + V([0, -0.035, 0])) @ R / s
    f = U(f, cone(n, (0, -0.055, -0.016), 0.046 * nk, 0.043 * nk), k=0.018)
    f = U(f, mirror(cone((max(0.014, 0.018 * nk), n[1] + 0.012, n[2] + 0.036 * nk), (0.058, -0.045, -0.012), 0.0085, 0.0085)), ell((0, (n[1] - 0.10) / 2 - o * 0.2, (n[2] - 0.016) / 2 + 0.043 * nk), (0.0095, 0.018, 0.0085)), k=0.010)      # cords of the throat
    if extra: f = U(f, extra, k=0.014)
    if cut: f = sub(f, cut, k=0.008)
    base = pallor(skin, seed, spot, amt); sk = hexc(skin) * 0.90; deep = sk * V([0.40, 0.30, 0.38]); lite = np.clip(sk * 1.13 + 0.02, 0, 1)

    def col(v):
        q = ((v - h) @ R) / s; a = np.abs(q); a[:, 1:] = q[:, 1:]; fr = ss(0.0, 0.035, q[:, 2]); cc = base(v)
        bn = np.maximum.reduce([bump(a, (0.050 * w, -0.0100, 0.075), (0.020, 0.0065, 0.03)), bump(a, (0.032 * w, 0.0350, 0.092), (0.024, 0.0060, 0.02)), 0.8 * bump(a, (0, 0.004, 0.10), (0.005, 0.018, 0.02)), 0.8 * bump(a, (0.02 * k, -0.1 - o, 0.085), (0.020, 0.008, 0.02))])
        cc = mix(cc, lite, 0.75 * bn)
        ho = np.maximum(bump(a, (0.066 * w, -0.050 - o * 0.3, 0.045), (0.018, 0.026 + o * 0.3, 0.035)) * min(1.2, g_), 0.7 * bump(a, (0.082 * w, 0.030, 0.045), (0.016, 0.028, 0.03))); cc = mix(cc, cc * 0.5 + hexc(spot) * 0.30 * sk.mean(), 0.62 * ho)
        so = np.linalg.norm((a - V([0.0335 * w, 0.0070, 0.0800])) / V([0.0265, 0.0225, 0.0340]), axis=1); cc = mix(cc, deep, 0.92 * rings * ss(1.22, 0.58, so)); cc = mix(cc, deep * V([0.5, 0.42, 0.5]), 0.85 * ss(0.74, 0.40, so))
        cc = mix(cc, sk * V([0.62, 0.44, 0.50]), 0.55 * bump(a, (0, -0.021, 0.112), (0.015, 0.009, 0.015)) + (0.0 if nose else 0.95 * bump(a, (0.004, -0.010, 0.095), (0.009, 0.016, 0.02))))
        if not nose: cc = mix(cc, DARK, ss(0.0, -0.004, f_nose(q)) * fr)
        if gape > 0:
            d = np.linalg.norm((q - mc) / mr, axis=1); front = ss(0.018, 0.04, q[:, 2]) * ss(0.046, 0.034, a[:, 0] / k); cc = mix(cc, sk * V([0.46, 0.27, 0.32]), 0.92 * ss(1.30, 1.12, d) * front); cc = mix(cc, sk * V([0.70, 0.56, 0.62]), 0.5 * np.exp(-((d - 1.38) / 0.16) ** 2) * front)
            cc = mix(cc, BLOOD, 0.6 * bump(q, (0.004, -0.088 - o * 1.12, 0.085), (0.0125 * k, 0.011, 0.03)))
            cc = mix(cc, "#1a0a0e", ss(1.12, 1.0, d) * (q[:, 2] > 0.015))
        if stubble: cc = mix(cc, stubble, (ss(-0.035, -0.055, q[:, 1]) * ss(-0.005, 0.03, q[:, 2]) * ss(-0.15 - o, -0.13 - o, q[:, 1])) * 0.45)
        if beard:
            y_ = q[:, 1] + 0.016 * ss(0.05, 0.0, q[:, 2]); b = ss(-0.05, -0.062, y_) * ss(-0.012, 0.008, q[:, 2]) * (1 - ss(-0.1, -0.115, q[:, 1]) * ss(0.056, 0.044, q[:, 2]))
            b = np.maximum(b, bump(a, (0.02, -0.043, 0.1), (0.02, 0.006, 0.02))) * (ss(1.1, 1.2, d) if gape > 0 else 1); cc = mix(cc, beard, np.clip(b, 0, 1))
        if scalp:  # hair color painted under the hair: (color, lowest y, the hollows that the hair leaves free)
            t = ss(scalp[1], scalp[1] + 0.012, q[:, 1])
            for e_, r_ in scalp[2]: t = t * ss(1.0, 1.07, np.linalg.norm((q - V(e_)) / V(r_), axis=1))
            cc = mix(cc, hexc(scalp[0]) * 0.75, t * 0.85)
        return np.clip(cc, 0, 1)
    f_nose = mirror(cone((0.0074, -0.0205, 0.1010), (0.0028, 0.0060, 0.0950), 0.0074, 0.0030))
    def den(v):
        q = ((v - h) @ R) / s; a = np.abs(q); a[:, 1:] = q[:, 1:]; b = ss(0.0, 0.05, q[:, 2]) * ss(0.06, 0.035, q[:, 1]) * ss(-0.15 - o, -0.12 - o, q[:, 1]) * 0.62
        b = np.maximum(b, 0.95 * bump(a, (0.0335 * w, 0.008, 0.08), (0.028, 0.024, 0.04)))
        if gape > 0: b = np.maximum(b, 0.95 * np.exp(-((np.linalg.norm((q - mc) / mr, axis=1) - 1.08) / 0.2) ** 2) * ss(0.04, 0.06, q[:, 2]))
        return np.maximum(0.16 * ss(-0.05, 0.0, q[:, 1]), np.maximum(b, 0.8 * bump(a, (0, -0.018, 0.105), (0.022, 0.02, 0.02))))
    c.sculpt(put(f, h, s, rot), tris, col, lambda v: neckhead(c, v, h, s, h[1] - (0.12 + o) * s), vox=0.0060 * s, dense=den, sym=not any(rot) and not cut, rough=0.5, kind="skin", lo=lo, emis=pale, wash=0.34); p = c.parts[-1]; p["keep"] = True; p["dense"] = den; p["fine"] = True
    if gape > 0:  # the back of the mouth, facing out so that no edge light lifts it
        b = [P(0.0262 * k * math.sin(a), -0.071 - o * 0.52 + (0.0095 + o * 0.58) * math.cos(a), 0.062 - 0.012 * abs(math.sin(a))) for a in np.linspace(0, 6.283, 9)[:-1]]
        c.add(b + [P(0, -0.071 - o * 0.52, 0.056)], [(8, (i + 1) % 8, i) for i in range(8)], "#16070b", 4, lo=8, wash=0, rough=0.9)
    if gape > 0 and teeth:
        yt, yb = -0.0605 + 0.001, -0.0825 - o * 1.08; wd = 0.0232 * k
        jaws(c, P, s, yt, 0.0880, wd, teeth[0] + 1, 0.0128 + 0.0015 * min(gape, 2), -1, seed, fang=fang); jaws(c, P, s, yb, 0.0835, wd * 0.94, teeth[1] + 1, 0.0105 + 0.001 * min(gape, 2), 1, seed + 3, fang=fang * 0.6)
        if tongue and gape > 0.45: y0 = -0.0835 - o * 1.02; c.tube([P(0, y0 + 0.010, 0.050), P(0.001, y0 + 0.0115, 0.066), P(0.002, y0 + 0.0065, 0.0795)], [(0.0125 * s * k, 0.006 * s), (0.0135 * s * k, 0.0055 * s), (0.007 * s * k, 0.0025 * s)], "#5a2834", 4, seg=8, ref=(0, 1, 0), kind="flesh", rough=0.3, wash=0, lo=0, crease=120)
    if eyes:
        r = 0.0150 * eye ** 0.55; zc = 0.0675; lc = lambda v: mix(np.tile(sk * V([0.50, 0.40, 0.47]), (len(v), 1)), sk * V([0.80, 0.74, 0.78]), ss(0.003, 0.009, np.abs((((v - h) @ R) / s)[:, 1] - 0.007)))
        for g in (1, -1):
            E = V([g * 0.0335 * w, 0.0070, zc]); eyeball(c, P(*E), R, r * s, eyes, gaze=(gaze[0] - g * 0.03, gaze[1]))
            for up in (1, -1):  # heavy lids, a slit between them that slants the way it feels
                U_ = np.linspace(-1, 1, 8); G = []; top = math.radians(78 if up > 0 else -76); op = (0.90 if (seed + (g > 0)) % 3 == 0 else 1.05) * min(1.2, eye ** 0.4)
                ln = (math.radians(21) * op if up > 0 else -math.radians(24)) * (1 - np.abs(U_) ** 2.4) - math.radians(9) * sad * -U_ * g * (1 if up > 0 else 0.6) * -1 - math.radians(3)
                for t, rr in ((0.0, 1.05), (0.5, 1.11), (0.96, 1.12), (1.0, 1.0)): ph = top * (1 - t) + ln * t; th = U_ * math.radians(76); G.append([P(*(E + r * rr * V([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]))) for a, b in zip(th, ph)])
                grid(c, G, lc, 4, closed=False, ref=P(*(E - V([0, 0, 0.02]))), kind="skin", rough=0.42, crease=120, emis=pale)
            c.low.append(lambda q, g=g: q.tube([P(g * 0.0335 * w, 0.0075, 0.070), P(g * 0.0335 * w, 0.0075, 0.0895)], [(0.0135 * s * eye ** 0.8, 0.0105 * s * eye ** 0.8), (0.0105 * s * eye ** 0.8, 0.0075 * s * eye ** 0.8)], eyes, 4, seg=5, cap=(False, True), ref=(0, 1, 0), emis=0.95, wash=0))
    if ears:  # a shell with a rolled rim, dry and thin
        n_ = 11; T = np.linspace(0, 2 * math.pi, n_, endpoint=False); ct, st = np.cos(T), np.sin(T); tall = 1 + 0.12 * ct; wide = (1 + 0.28 * ct) * np.where(ct < -0.4, 0.78, 1)
        for g in (1, -1):
            O = V([g * (0.0845 * w), -0.004, -0.008]); M = rotm(-9, g * 24, g * -6); G = [[P(*(O + M @ V([g * hh, a * 0.0275 * ears * rr, -b * 0.0165 * rr]))) for a, b in zip(ct * tall, st * wide)] for rr, hh in ((0.6, -0.014), (1.0, 0.0), (0.97, 0.0052), (0.80, 0.0042), (0.55, 0.0006), (0.22, -0.0030))]
            C = np.array([np.tile(sk * x, (n_, 1)) for x in (V([0.8, 0.75, 0.8]), V([0.94, 0.9, 0.92]), V([1.05, 1.02, 1.0]), V([0.74, 0.62, 0.68]), V([0.5, 0.38, 0.44]), V([0.3, 0.2, 0.25]))]); grid(c, G, C, 4, caps=(False, True), ref=P(*(O - V([g * 0.03, 0, 0]))), kind="skin", rough=0.5, crease=120, emis=pale)
    return P, h


def neckhead(c, v, h, s, y0=9.0):
    """the head turns whole, the neck bends"""
    t = ss(c.J[3][1] - 0.01, c.J[4][1] + 0.02 * s, v[:, 1])[:, None]
    fw = ss(0.02, 0.07, v[:, 2] - c.J[4][2])[:, None]; t = np.maximum(t, fw * ss(min(c.J[3][1] - 0.02, y0 - 0.05), min(c.J[3][1] + 0.05, y0 + 0.02), v[:, 1])[:, None])
    W = np.zeros((len(v), 17)); W[:, 4] = 1
    return W * t + c.w_near(v, (2, 3)) * (1 - t)


def paw(c, side, skin, s=1.12, tris=156, lo=34, curl=0.5, claw=0.4, seed=0, nails="#4b4040", glove=None, spread=1.0):
    """A hand with four separate fingers, big knuckles, cords over the back and, on the dead who grab, horn claws of their own"""
    o = 7 if side > 0 else 10
    w, e = c.J[o], c.J[o - 1]; d = (w - e) / np.linalg.norm(w - e)
    f = V([0, 0, 1.0]) - d * d[2]; f /= np.linalg.norm(f); inn = np.cross(d, f) * side
    if inn[0] * side > 0: inn = -inn
    P = lambda a, b, h: w + (d * a + f * b + inn * h) * s
    g = 1.32 if glove else 1.0; ln = 0.056 + 0.045 * claw; talon = claw >= 0.55 and not glove
    pz = cone(P(-0.018, 0, 0), P(0.018, 0, 0), 0.0215 * s * g ** 0.4, 0.0235 * s * g ** 0.4); pm = U(cone(P(0.026, 0.017, 0), P(0.072, 0.0265, -0.002), 0.0165 * s, 0.0140 * s), cone(P(0.026, -0.012, 0), P(0.066, -0.0275, -0.002), 0.0165 * s, 0.0130 * s), cone(P(0.03, 0.003, 0), P(0.068, -0.001, -0.003), 0.0145 * s, 0.0128 * s), k=0.012 * s)
    parts = [pz, pm]; tips = []; knk = []
    for i in range(4):
        b = (0.034 - i * 0.0225) * spread; L = ln * (0.92, 1.06, 1.0, 0.78)[i]; cu = curl * (0.8 + 0.25 * i) * (1 + 0.25 * math.sin(seed * 3 + i * 2))
        k = P(0.076 - abs(i - 1.3) * 0.004, b, -0.004); m = P(0.076 + L * 0.52, b * (1.12 + 0.1 * claw), 0.004 + 0.012 * cu); t = P(0.076 + L * (1.10 - 0.3 * cu), b * (1.18 + 0.12 * claw), 0.014 + 0.048 * cu)
        parts += [cone(k, m, 0.0096 * s * g, 0.0080 * s * g), ell(k, 0.0114 * s * g), ell(m, 0.0098 * s * g), cone(m, t, 0.0080 * s * g, (0.0066 - 0.002 * min(1, claw)) * s * g)]; tips.append((m, t)); knk += [k, m]
        if not glove: parts.append(cone(P(0.022, b * 0.35, -0.0165), k + inn * -0.0045 * s, 0.0034 * s, 0.0044 * s))
    a, b_, t = P(0.018, 0.024, 0.006), P(0.055, 0.056, 0.018), P(0.088, 0.062, 0.032)
    parts += [cone(a, b_, 0.0125 * s * g, 0.0098 * s * g), cone(b_, t, 0.0098 * s * g, 0.0062 * s * g)]; tips.append((b_, t))
    base = pallor(skin, seed + 3, amt=0.2) if not glove else tone(glove, 0.08, 14); sk = hexc(glove or skin)

    def col(v):
        cc = base(v); kn = np.max([np.exp(-(np.linalg.norm(v - q, axis=1) / (0.011 * s)) ** 2) for q in knk], axis=0); web = np.max([np.exp(-(np.linalg.norm(v - (knk[2 * i] + knk[2 * i + 2]) / 2 - d * 0.006 * s, axis=1) / (0.009 * s)) ** 2) for i in range(3)], axis=0)
        cc = mix(cc, sk * 0.5, 0.55 * web)
        if glove: return cc * (1 + 0.1 * kn)[:, None]
        cc = mix(cc, sk * V([0.80, 0.62, 0.68]), 0.45 * kn); q = np.min([np.linalg.norm(v - t, axis=1) for _, t in tips], axis=0)
        return mix(cc, nails, ss(0.034 * s, 0.008 * s, q) * 0.8)
    kd = dict(rough=0.55 if not glove else 0.7, kind="leather" if glove else "skin"); c.sculpt(U(*parts, k=0.0045 * s), max(205, tris), col, o, vox=0.0062 * s, lo=0, wash=0.45, **kd); c.parts[-1]["keep"] = True
    if talon:
        for m, t in tips:
            u = (t - m) / np.linalg.norm(t - m); x = inn; L = (0.018 + 0.026 * (claw - 0.4)) * s; c.tube([t - u * 0.007 * s, t + u * L * 0.45 + x * L * 0.06, t + u * L * 0.92 + x * L * 0.42], [(0.0070 * s, 0.0056 * s), (0.0052 * s, 0.0044 * s), 0.0006], hexc(nails) * 1.25, o, seg=5, kind="glass", rough=0.25, lo=0, wash=0, crease=100, cap=(False, True))
    c.low.append(lambda q: q.tube([P(-0.01, 0, 0), P(0.06, 0.004, 0), P(0.1 + ln * 0.5, 0.004, 0.03 * curl + 0.01)] + ([P(0.1 + ln * 1.05, 0.004, 0.05 * curl + 0.01)] if talon else []), [(0.022 * s * g, 0.026 * s * g), (0.016 * s * g, 0.044 * s * g), (0.008 * s * g, 0.034 * s * g), (0.002, 0.012 * s)], col, o, seg=4, cap=(False, True), ref=(0, 0, 1), crease=80, wash=0, **kd))
    c.low.append(lambda q: q.tube([P(0.03, 0.03, 0.006), P(0.085, 0.066, 0.03)], [0.014 * s, 0.006 * s], col, o, seg=3, cap=(False, True), crease=80, wash=0, **kd))


def limb(c, side, skin, r=(0.046, 0.034, 0.04, 0.024), tris=150, lo=30, seed=0, to=0.0):
    """Bare arm: a knob of a shoulder, bone at the elbow, two cords down a lean forearm, a wrist knob. to: where along the upper arm it starts"""
    o = 5 if side > 0 else 8; a, e, w = c.J[o], c.J[o + 1], c.J[o + 2]; F = w - e; A0 = a
    a = a + (e - a) * to; n = V([0, 0, -1.0]); out = V([side, 0, 0.0]); u = F / np.linalg.norm(F); fw = np.cross(u, out); fw /= np.linalg.norm(fw)
    f = U(cone(a, e, r[0] * 0.94, r[1] * 0.92), cone(e, e + F * 0.3, r[1] * 0.94, r[2] * 0.94), cone(e + F * 0.3, w + F * 0.04, r[2] * 0.94, r[3] * 0.96), k=0.014)
    f = U(f, ell(e + n * r[1] * 0.72, r[1] * 0.56), ell(w - F * 0.03 + out * r[3] * 0.62 + n * 0.006, r[3] * 0.56), cone(e + F * 0.08 + V([0, 0, r[1] * 0.75]) + out * r[1] * 0.35, w - F * 0.12 + V([0, 0, r[3] * 0.62]), 0.0115, 0.006), cone(e + F * 0.08 + V([0, 0, r[1] * 0.6]) - out * r[1] * 0.55, w - F * 0.14 + V([0, 0, r[3] * 0.55]) - out * r[3] * 0.4, 0.0115, 0.006), k=0.010)
    if to < 0.15: f = U(f, ell(a + (e - A0) * 0.36 + V([0, 0, r[0] * 0.45]), (r[0] * 0.62, 0.052, r[0] * 0.55)), ell(a + out * r[0] * 0.35, r[0] * 0.80), k=0.016)
    b = pallor(skin, seed); sk = hexc(skin)
    bn = "armL" if side > 0 else "armR"; cc = lambda v: mix(mix(b(v), sk * V([0.76, 0.60, 0.66]), 0.5 * bump(v, e + n * r[1], (0.03, 0.035, 0.03))), sk * V([0.70, 0.66, 0.78]), 0.35 * ss(0.10, 0.0, np.linalg.norm(v - w, axis=1)))
    c.sculpt(f, tris, cc, bn, vox=0.0115, rough=0.52, kind="skin", lo=0, wash=0.4); c.parts[-1]["fine"] = True
    if lo: c.low.append(lambda q: q.tube([a, e, e + F * 0.32, w + F * 0.02], [r[0], r[1] * 1.1, r[2] * 1.05, r[3] * 1.1], cc, bn, seg=5, cap=(False, False), kind="skin", rough=0.6, crease=85, wash=0))


def shank(c, side, skin, r=(0.072, 0.047, 0.052, 0.029), tris=170, lo=34, foot=True, seed=0, top=0.0, fs=1.0, toes=False):
    """Bare leg and foot, or from `top` along the thigh down. toes: each one its own piece, for legs with few triangles"""
    o = 11 if side > 0 else 14; a, k, f = c.J[o], c.J[o + 1], c.J[o + 2]; S = f - k
    a = a + (k - a) * top; x = f[0]
    F = [cone(a, k, r[0] * 0.97, r[1] * 0.9), cone(k, k + S * 0.3 + V([0, 0, -0.018]), r[1] * 0.86, r[2] * 0.94), cone(k + S * 0.3 + V([0, 0, -0.018]), f, r[2] * 0.94, r[3] * 0.94)]
    if foot:
        G = lambda dx, y, z: V([x + dx * side * fs, y * fs, f[2] + z * fs])
        F += [cone(G(0, 0.055, 0.005), G(0.004, 0.034, 0.09), 0.029 * fs, 0.019 * fs), ell(G(0, 0.028, -0.028), (0.024 * fs, 0.028 * fs, 0.026 * fs)), ell(G(0.006, 0.02, 0.095), (0.040 * fs, 0.017 * fs, 0.03 * fs))]
        F += [cone(G(-0.024 + i * 0.0165, 0.018, 0.108 - i * 0.003), G(-0.029 + i * 0.0185, 0.0115, 0.146 - i * 0.009), (0.0105 - 0.0008 * i) * fs, (0.0095 - 0.0009 * i) * fs) for i in range(5)]
        F += [ell(G(d, 0.066, -0.004), 0.0125 * fs) for d in (0.024, -0.024)]
    fd = U(U(*F, k=0.013), ell(k + V([0, 0.0, r[1] * 0.62]), (r[1] * 0.60, r[1] * 0.68, r[1] * 0.5)), cone(k + S * 0.13 + V([0, 0, 0.026]), f + V([0, 0.03, 0.014]), 0.0125, 0.010), k=0.009)
    b = pallor(skin, seed + 1); sk = hexc(skin)

    def col(v):
        cc = mix(b(v), sk * V([0.76, 0.58, 0.66]), 0.5 * bump(v, k + V([0, 0, 0.04]), (0.035, 0.035, 0.03)))
        return mix(cc, "#4c453c", ss(0.16, 0.01, v[:, 1]) * 0.62)
    bn = "legL" if side > 0 else "legR"; c.sculpt(fd, tris, col, bn, vox=0.0105, dense=lambda v: 0.8 * ss(0.10, 0.05, v[:, 1]), rough=0.55, kind="skin", lo=0, wash=0.4); c.parts[-1]["fine"] = True
    if lo: c.low.append(lambda q: q.tube(([a] if top < 0.8 else []) + [k + V([0, 0.02, 0.004]), k + S * 0.32 + V([0, 0, -0.01]), f + V([0, -0.01, 0])], ([r[0]] if top < 0.8 else []) + [r[1] * 1.08, r[2] * 1.1, r[3] * 1.15], col, bn, seg=5, cap=(False, False), kind="skin", rough=0.6, crease=85, wash=0))
    if lo and foot: c.low.append(lambda q: q.tube([V([x, 0.05, f[2] - 0.045 * fs]), V([x, 0.03, f[2] + 0.05 * fs]), V([x + 0.006 * side, 0.016, f[2] + 0.14 * fs])], [(0.026 * fs, 0.045 * fs), (0.036 * fs, 0.03 * fs), (0.038 * fs, 0.012 * fs)], col, bn, seg=4, ref=(0, 1, 0), kind="skin", rough=0.6, crease=60, wash=0))


def shoe(c, side, col, s=1.05, top=0.1, tris=150, lo=30, sole="#201b19", w=1.0, toe=None, laces=None):
    """Leather shoe or boot with a welt, a heel and creases over the toes"""
    o = 13 if side > 0 else 16; a, k = c.J[o], c.J[o - 1]; x = a[0]
    P = lambda dx, y, z: V([x + dx * s * side, y * s, a[2] + z * s]); up = a + (k - a) * min(1, top / max(0.1, (k - a)[1]))
    f = U(ell(P(0.004, 0.044, 0.102), V([0.042 * w, 0.031, 0.066]) * s), ell(P(0, 0.052, -0.012), V([0.036 * w, 0.045, 0.045]) * s), cone(P(0, 0.07, 0.03), P(0, 0.06, 0.06), 0.034 * s * w, 0.032 * s * w), cone(P(0, 0.07, 0.0), up, 0.040 * s * w, 0.048 * s * w), k=0.022 * s)
    f = sub(f, *[cone(P(-0.05, 0.081 - 0.007 * i, 0.066 + 0.016 * i), P(0.05, 0.081 - 0.007 * i, 0.066 + 0.016 * i), 0.0036 * s, 0.0036 * s) for i in range(2)], k=0.007 * s)
    if top > 0.14: f = sub(f, *[cone(P(-0.07, 0.125 + 0.05 * i, 0.05), P(0.07, 0.115 + 0.05 * i, 0.05), 0.006 * s, 0.006 * s) for i in range(2)], k=0.012 * s)
    f = U(f, cone(P(0.006, 0.0135, 0.120), P(0.004, 0.0135, 0.075), 0.0135 * s, 0.0135 * s), rbox(P(0.004, 0.0145, 0.075), V([0.0415 * w, 0.0125, 0.090]) * s, 0.012 * s), rbox(P(0, 0.0145, -0.022), V([0.0365 * w, 0.0155, 0.036]) * s, 0.010 * s), k=0.003 * s)

    def g(v):
        cc = hexc(col) * (0.94 + 0.12 * vnoise(v, 12, 8))[:, None]; z = (v[:, 2] - a[2]) / s; y = v[:, 1] / s
        if toe: cc = np.where((z > 0.115)[:, None] & (y > 0.026)[:, None], hexc(toe), cc)
        cc = mix(cc, sole, ss(0.031, 0.025, y)); return mix(cc, "#5d5344", ss(0.11, 0.02, v[:, 1]) * 0.28)
    c.sculpt(f, tris, g, (o - 1, o), vox=0.0092 * s, rough=0.45, kind="leather", lo=0, wash=0.5); c.parts[-1]["keep"] = True
    if lo:
        c.low.append(lambda q: q.tube([P(0, 0.040, -0.052), P(0.002, 0.048, 0.035), P(0.004, 0.030, 0.120), P(0.004, 0.018, 0.166)], [(0.030 * s * w, 0.036 * s), (0.040 * s * w, 0.046 * s), (0.043 * s * w, 0.030 * s), (0.026 * s * w, 0.014 * s)], lambda v: g(v) * 1.1, o, seg=5, ref=(0, 1, 0), cap=(True, True), kind="leather", rough=0.5, crease=70, wash=0))
        if top > 0.14: c.low.append(lambda q: q.tube([up, P(0, 0.055, -0.004)], [0.052 * s * w, 0.041 * s * w], lambda v: g(v) * 1.1, (o - 1, o), seg=5, cap=(True, False), kind="leather", rough=0.5, crease=80, wash=0))
    if laces:
        for i in range(3): c.tube([P(-0.018, 0.094 - i * 0.013, 0.05 + i * 0.014), P(0, 0.0965 - i * 0.013, 0.057 + i * 0.014), P(0.018, 0.09 - i * 0.013, 0.053 + i * 0.014)], [0.0035 * s] * 3, laces, o, seg=3, wash=0, lo=0)


def vee(x): return 2 * np.sqrt(np.maximum(0, (1 + np.sin(x)) / 2)) - 1     # a fold of cloth: round on top, sharp in the valley


def tear(rag, n, seed, sway=0.35):
    """how far a torn hem is gone at an angle: long shallow waves, and narrow rips that run up into the cloth. 0 to 1, times rag"""
    g = np.random.default_rng(int(seed * 7 + n * 10)); k = max(4, int(n * 2.4)); at = (np.arange(k) + g.random(k) * 0.7) / k * 2 * math.pi - math.pi; wd = 0.15 + 0.16 * g.random(k); hi = 0.45 + 0.55 * g.random(k)

    def f(t):
        t = np.asarray(t, float); q = sway * (0.5 + 0.5 * np.sin(t * 2 + seed) * np.sin(t * 3 + seed * 2)); r = np.zeros_like(q)
        for a, w, h in zip(at, wd, hi): r = np.maximum(r, h * np.clip(1 - np.abs((t - a + math.pi) % (2 * math.pi) - math.pi) / w, 0, 1) ** 0.8)
        return rag * np.clip(q + r * (1 - sway * 0.5), 0, 1)
    f.at = at; return f


def garment(c, prof, col, bind="torso", seg=22, rows=13, disp=None, holes=(), rag=0.0, ragn=5, sq=2.25, lo=150, slit=None, hemin=True, seed=0, kind="cloth", rough=0.9, crease=80, shade=1.0, dark=0.35, top=False, coarse=False, keep_=False, threads=0, **kw):
    """Cloth round the body. prof: (y, rx, rz[, z0[, x0]]) from top to hem. disp(t, y) pushes in or out, meters, and is
    painted too. holes: (angle, y, half width m, half height m). t is 0 in front and +90 degrees at the character's left."""
    given = (seg, rows, slit)
    if not coarse:
        seg_ = int(round(seg * 1.7 / 2)) * 2; slit = (slit[0] * seg_ / seg, slit[1] * seg_ / seg, slit[2]) if slit else None; seg = seg_; rows = int(rows * 1.55); sq = 2 + (sq - 2) * 0.5
    p = np.array([list(q) + [0] * (5 - len(q)) for q in prof], float); yy = np.linspace(0, 1, rows)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1))]); L /= L[-1]
    if not coarse and len(p) > 4:  # a body has no corners: a smooth line through the given rings
        fine_ = path(p, 12 * len(p)); fl = path(L[:, None], 12 * len(p))[:, 0]; fl = np.maximum.accumulate(fl); u = np.linspace(0, 1, rows); G = np.stack([np.interp(u, fl, fine_[:, i]) for i in range(5)], 1); n = rows
    else:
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
        rt = tear(rag, ragn, seed); gone = rt(T)
        if coarse: gone = rag * (0.10 + 0.75 * np.abs(np.sin(np.arange(seg) * 1.9 + seed))); Y[-1] += gone; Y[-2] = np.maximum(Y[-2], Y[-1] + 0.012)
        else: y1 = G[-1, 0]; reach = min(rag * 1.7, (G[0, 0] - y1) * 0.8); q = np.clip((y1 + reach - Y) / reach, 0, 1); Y = Y + q ** 1.3 * gone[None]
    H = []
    for t0, y0, wt, hy in holes:
        i0 = np.argmin(np.abs(G[:, 0] - y0)); R0 = (G[i0, 1] + G[i0, 2]) / 2
        rho = lambda: (lambda a, b: (np.hypot(a, b) / (1 + 0.20 * np.sin(np.arctan2(b, a) * 3 + seed + t0) + 0.16 * np.sin(np.arctan2(b, a) * 7 + seed * 2)), a, b))(((TT - math.radians(t0) + math.pi) % (2 * math.pi) - math.pi) * R0 / wt, (Y - y0) / hy)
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
    edge = np.concatenate([near.reshape(-1), near.reshape(-1)])[used]; row = np.concatenate([UU.reshape(-1)] * 2)[used]
    hem_ = (row == n - 1) * (0.34 if rag else 0.2) + (row == n - 2) * 0.12 if not coarse and hemin else np.zeros(len(used))

    def cc(v):
        k = col(v) if callable(col) else np.tile(hexc(col), (len(v), 1))
        k = k * (1 + 0.24 * shade * np.maximum(DD, 0) - 0.46 * shade * np.maximum(-DD, 0) ** 1.3)[:, None] if disp else k
        k = np.where(edge[:, None], k * 0.62, k) * (1 - hem_)[:, None]
        return np.where(out[:, None], k, k * dark)
    if lo: c.low.append(lambda q: garment(q, prof, col, bind, max(8, lo // 12), 7 if len(prof) > 8 else 6 if len(prof) > 6 else 4 if len(prof) > 4 else 3, disp, (), rag, ragn, sq, 0, None, False, seed, kind, rough, crease, shade, dark, coarse=True, **kw))
    c.add(vs[used], mp[F], cc, bind, kind=kind, rough=rough, crease=crease, lo=0, **kw)
    if threads and rag:  # what still hangs where it tore
        me = len(c.parts) - 1; j = np.argsort(-gone)[::max(1, seg // (threads * 3))][:threads]; Q = np.stack([x, Y, z], -1)
        for i, q in enumerate(j): a = Q[-1, q]; nn = V([math.sin(T[q]), 0, math.cos(T[q])]); rip(c, a + V([0, 0.02, 0]) - nn * 0.003, 0.7 * gone[q] + 0.03, 0.008 + 0.006 * (i % 2), lambda v: (col(v) if callable(col) else np.tile(hexc(col), (len(v), 1))) * 0.8, bind, nn, sway=0.03 * (-1) ** i, tint=kw.get("tint", 0), kind=kind)
        c.parts.append(c.parts.pop(me))
    return c


def folds(n=5, a=0.008, y0=1.0, y1=0.5, sag=0.006, seed=0, pull=(), slack=1.0):
    """drapery: upright folds that grow from y0 down to y1, each one round on top and sharp in its valley, slack that breaks over the waist in slanting creases, and creases that run to pull points (angle, y, size)"""
    def f(t, y):
        g = ss(y0, y1, y); d = 1.35 * a * g * (0.75 + 1.05 * vee(t * n + seed + 0.7 * np.sin(y * 5 + seed)) + 0.45 * np.sin(t * (n * 2 + 1) + seed * 2 + y * 3))
        d = d + sag * 1.3 * vee(y * 58 + 2.4 * np.sin(t + seed) + 1.6 * np.sin(t * 2 + seed * 2) + seed) * np.maximum(0, np.sin(t * 1.5 + seed * 3 + y * 5)) ** 1.5 * (0.35 + 0.65 * ss(y0 + 0.16, y0 - 0.02, y))
        d = d + slack * 0.0052 * min(1.3, a / 0.008) * (vee(np.abs(np.sin(t)) * 5.5 - y * 62 + seed) + 0.6) * np.exp(-((y - y0 - 0.055) / 0.055) ** 2) * ss(0.1, 0.5, np.abs(np.sin(t))) * ss(1.0, 0.8, np.abs(np.sin(t)))     # slack that hangs from the shoulders
        for t0, yy, k in pull:
            dt = (t - math.radians(t0) + math.pi) % (2 * math.pi) - math.pi; r = np.hypot(dt * 0.16, y - yy); d = d + k * vee(np.arctan2(y - yy, dt * 0.16) * 7) * np.exp(-((r - 0.07) / 0.05) ** 2)
        return d
    return f


def grime(col, seed=0, low="#5a5040", stains=(), var=0.1, y0=0.75, seam=None, amt=0.6):
    """garment color: one cloth, faded in wide drifts, dirt that rises from the ground in one soft edge, and stains: (center, radius, color)"""
    a, b = hexc(col), hexc(low)

    def g(v):
        c = a * (1 - var * 0.6 + 1.2 * var * vnoise(v, 5, 3 + seed))[:, None]
        c = mix(c, b, ss(y0, 0.08, v[:, 1] + 0.10 * (vnoise(v, 7, 5 + seed) - 0.5)) * amt * 0.85)
        for p, r, k in stains:
            d = np.linalg.norm((v - V(p)) * V([1, 0.62, 1]), axis=1) / r + 0.35 * (vnoise(v, 13, 8 + seed) - 0.5); c = mix(c, k, 0.58 * ss(1.05, 0.25, d))
        if seam: c = c * (1 - 0.4 * (seam(v))[:, None])
        return c
    return g


def rowsat(u, w, m):
    """m places along 0 to 1, closer together where w is large"""
    a = np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2)]); return np.interp(np.linspace(0, a[-1], m), a, u)


def sleeve_(c, P, R, D, col, bind, seg, hem=0.022, rip_=None, **kw):
    """a tube of cloth: a path, a radius for each ring, how far each point stands off it. The end is turned in"""
    x, z, d = path_frames(P); T = np.linspace(0, 2 * math.pi, seg, endpoint=False); G = P[:, None] + x[:, None] * (np.sin(T)[None] * (R[:, None] + D))[..., None] + z[:, None] * (np.cos(T)[None] * (R[:, None] + D))[..., None]
    if rip_ is not None: q = np.clip((np.arange(len(P)) - (len(P) - 5)) / 4, 0, 1)[:, None] ** 1.2; G = G - d[-1] * (q * rip_(T)[None])[..., None]
    I = P[-1] + (G[-1] - P[-1]) * 0.90; J_ = P[-1] + (G[-1] - P[-1]) * 0.80 - d[-1] * hem; G = np.concatenate([G, I[None], J_[None]]); n, m = G.shape[:2]
    v = G.reshape(-1, 3); C = (col(v) if callable(col) else np.tile(hexc(col), (len(v), 1))) * (lambda q: 1 + 0.22 * np.maximum(q, 0) - 0.50 * np.maximum(-q, 0))(np.concatenate([D, D[-1:], D[-1:]]).reshape(-1) / max(1e-6, np.abs(D).max()))[:, None]; C = C.reshape(n, m, 3); C[-3] *= 0.84; C[-2] *= 0.45; C[-1] *= 0.28
    return grid(c, G, C.reshape(-1, 3), bind, closed=True, caps=(True, True), crease=82, rough=kw.pop("rough", 0.9), wash=0.15, **kw)


def arm(c, side, r=(0.068, 0.056, 0.048), col=TINT, to=0.93, seg=9, fold=0.1, rag=0.0, lo=36, flare=1.0, seed=0, tint=0.9, kind="cloth", **kw):
    """A sleeve set into the shoulder, not stuck on it: it slopes on from the neck, breaks in sharp creases at the elbow and lies in slack rolls over the cuff. to is measured along the whole arm from the elbow: below 0 it ends on the upper arm"""
    o = 5 if side > 0 else 8; a, e, w = c.J[o], c.J[o + 1], c.J[o + 2]; k = r[0] / 0.075; h = side
    ins = [a + V([-h * 0.082 * k, -0.026 * k, 0]), a + V([-h * 0.046 * k, -0.026 * k, 0]), a + V([-h * 0.014 * k, -0.034 * k, 0]) + (e - a) * 0.03]
    if to < 0: T_ = 1 + to; K = ins + [a + (e - a) * T_ * q for q in (0.4, 0.72, 1.0)]; rr = [r[0] * 0.70, r[0] * 0.86, r[0] * 0.92, r[0] * 0.88, r[0] * 0.90 * flare ** 0.5, r[0] * 0.95 * flare]
    else: K = ins + [a + (e - a) * q for q in (0.3, 0.6, 0.85)] + [e + (w - e) * q for q in (0.04, 0.22)] + [e + (w - e) * q * to for q in (0.5, 0.78, 1.0)]; rr = [r[0] * 0.70, r[0] * 0.86, r[0] * 0.92, r[0] * 0.88, r[0] * 0.84, r[1] * 1.0, r[1] * 1.04, r[1] * 0.99, (r[1] + r[2]) / 2 * 1.02, r[2] * 1.06, r[2] * flare]
    few_k, few_r = [K[i] for i in ((1, 2, len(K) - 1) if to < 0 else (1, 3, 5, 6, len(K) - 1))], [rr[i] * 1.03 for i in ((1, 2, len(K) - 1) if to < 0 else (1, 3, 5, 6, len(K) - 1))]
    P = path(K, 80); R = path(np.array(rr)[:, None], 80)[:, 0]; n_ = 10 if r[0] < 0.08 else 13; q_ = np.linspace(0, 1, 80); ue = np.argmin(np.linalg.norm(P - e, axis=1)) / 79; m = 8 if to < 0 else 17
    at_ = np.linspace(0, 1, m) if to < 0 else rowsat(q_, 0.5 + 2.2 * np.exp(-((q_ - ue) / 0.10) ** 2) + 1.6 * ss(0.80, 0.95, q_) + 0.5 * ss(0.15, 0.0, q_), m); P = np.stack([np.interp(at_, q_, P[:, i]) for i in range(3)], 1); R = np.interp(at_, q_, R); T = np.linspace(0, 2 * math.pi, n_, endpoint=False)[None]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); le = L[np.argmin(np.linalg.norm(P - e, axis=1))]; l = (L - le)[:, None]; en = (L[-1] - L)[:, None]; q = fold / 0.1 * k
    D = 0.0085 * vee(L[:, None] * 80 + 1.3 * np.sin(T + side) + seed) * np.exp(-((L[:, None] - 0.13) / 0.07) ** 2) * (0.35 + 0.65 * np.maximum(0, np.cos(T + side * 0.6)))
    if to >= 0: D = D + 0.0110 * vee(l * 112 + 1.4 * np.sin(T + seed)) * np.exp(-(l / 0.065) ** 2) * (0.45 + 0.55 * np.cos(T)) + 0.0040 * np.sin(2 * T + l * 30 * side) * np.exp(-((l + 0.12) / 0.09) ** 2) + 0.0085 * vee(en * 104 + 0.9 * np.sin(T * 2 + seed)) * np.exp(-(en / 0.085) ** 2)
    D = D * q * ss(0, 0.05, L[:, None]); cl = col if callable(col) else grime(col, seed); bn = "armL" if side > 0 else "armR"
    sleeve_(c, P, R, D, cl, bn, n_, rip_=tear(rag * 1.25, 2.6, seed + 5 * (side > 0)) if rag else None, tint=tint, kind=kind, **kw)
    if lo: c.low.append(lambda q: q.tube(few_k, few_r, cl, bn, seg=6 if to < 0 else 5, cap=(True, False), tint=tint, kind=kind, crease=80, wash=0, **kw))


def trouser(c, side, r=(0.09, 0.068, 0.062), col="#555", to=0.9, seg=10, fold=0.09, lo=44, seed=0, rag=0.0, hole=False, **kw):
    """Trouser leg: creases that fan from the crotch, breaks behind the knee, stacked folds on the shoe"""
    o = 11 if side > 0 else 14; a, k, f = c.J[o], c.J[o + 1], c.J[o + 2]; S = f - k
    K = [a + V([-side * 0.022, 0.065, 0]), a + (k - a) * 0.08, a + (k - a) * 0.35, a + (k - a) * 0.65, a + (k - a) * 0.88, k + S * 0.05 * to, k + S * 0.2 * to + V([0, 0, -0.006]), k + S * 0.5 * to + V([0, 0, -0.006]), k + S * 0.75 * to, k + S * 0.9 * to, k + S * to]
    rr = [r[0] * 0.78, r[0] * 0.98, r[0] * 0.95, r[0] * 0.86, r[1] * 1.03, r[1] * 1.04, r[1], r[1] * 0.96, r[2] * 0.98, r[2] * 1.08, r[2] * 1.04]
    if to < 0.6: K = K[:8]; rr = rr[:4] + [r[1] * 1.14, r[1] * 1.17, r[1] * 1.13, r[1] * 1.14]
    pk = [1, 3, 5, len(K) - 1]; few_k, few_r = [K[i] for i in pk], [rr[i] for i in pk]
    P = path(K, 80); R = path(np.array(rr)[:, None], 80)[:, 0]; n_ = 11 if r[0] < 0.11 else 14; q_ = np.linspace(0, 1, 80); uk = np.argmin(np.linalg.norm(P - k, axis=1)) / 79; m = 18 if to >= 0.6 else 12
    at_ = rowsat(q_, 0.5 + 2.0 * np.exp(-((q_ - uk) / 0.09) ** 2) + (2.0 * ss(0.78, 0.92, q_) if to >= 0.6 else 0.6 * ss(0.8, 1, q_)), m); P = np.stack([np.interp(at_, q_, P[:, i]) for i in range(3)], 1); R = np.interp(at_, q_, R); T = np.linspace(0, 2 * math.pi, n_, endpoint=False)[None]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); lk = L[np.argmin(np.linalg.norm(P - k, axis=1))]; l = (L - lk)[:, None]; en = (L[-1] - L)[:, None]; q = fold / 0.09 * r[0] / 0.09
    D = 0.0100 * vee(L[:, None] * 48 - 2.2 * T * side + seed) * np.exp(-((L[:, None] - 0.12) / 0.09) ** 2) * np.maximum(0, np.cos(T + side * 0.7)) + 0.0115 * (vee(l * 92 + 1.2 * np.sin(T + seed)) + 0.35) * np.exp(-(l / 0.085) ** 2) * (0.45 - 0.55 * np.cos(T + 0.4 * side)) + 0.0065 * (vee(l * 80 + 2 + 1.7 * np.sin(T * 2)) + 0.5) * np.exp(-(l / 0.08) ** 2)
    if to >= 0.6: D = D + 0.0120 * vee(en * 84 + 1.1 * np.sin(T * 2 + seed) + seed) * np.exp(-(en / 0.12) ** 2)
    D = (D + 0.0028 * np.exp(-(((T + math.pi) % (2 * math.pi) - math.pi) / 0.25) ** 2) + 0.004 * np.sin(2 * T + l * 14)) * q; bn = "legL" if side > 0 else "legR"
    sleeve_(c, P, R, D, col, bn, n_, rip_=tear(rag * 1.2, 2.8, seed + 2) if rag else None, kind="cloth", **kw)
    if lo: c.low.append(lambda q: q.tube(few_k, few_r, col, bn, seg=6, cap=(False, False), kind="cloth", crease=80, wash=0, **kw))


def lapels(c, y, rx, rz, col, open_=0.5, fall=0.05, tint=0.7, bind=(2, 3), z=0.0, up=0.03, lo=12, flop=(0, 0), **kw):
    """a turned down shirt collar with two points. y: the neck line. open_: half the gap in front, radians. flop: how much lower each point hangs"""
    n = 17; T = np.linspace(open_, 2 * math.pi - open_, n); fr = np.exp(-((np.minimum(T, 2 * math.pi - T) - open_) / 0.40) ** 2); fl = np.where(T < math.pi, flop[0], flop[1]); G = []
    for r, yy, q in ((0.985, -0.008, 0.0), (0.965, up * 0.9, 0.0), (1.015, up * 1.06, 0.05), (1.12, up * 0.35, 0.45), (1.26, -up * 0.5, 1.0)): G.append(np.stack([np.sin(T) * rx * r, y + yy - (fall + fl) * fr * q + 0.018 * np.cos(T + math.pi) * 0.8, z + np.cos(T) * rz * r + 0.018 * fr * q], 1))
    cl = col if callable(col) else grime(col, 3, y0=0.2); k = np.array([0.55, 0.7, 1.12, 1.04, 0.8])[:, None, None]; G = np.array(G); C = cl(G.reshape(-1, 3)).reshape(5, n, 3) * k; C[:, 0] *= 0.85; C[:, -1] *= 0.85
    grid(c, G, C.reshape(-1, 3), bind, closed=False, thick=0.004, back=(2, -1), ref=(0, y, z), kind="cloth", crease=60, tint=tint, wash=0, **kw)
    t = np.linspace(0, 2 * math.pi, 14, endpoint=False); grid(c, [np.stack([np.sin(t) * rx * k_, 0 * t + y + dy, z + np.cos(t) * rz * k_], 1) for k_, dy in ((0.45, -0.004), (1.03, -0.010))], '#171214', bind, ref=(0, y - 1, z), kind='plain', crease=170)     # shut below the collar, so nobody sees through it
    if lo: c.low.append(lambda q: [q.tube([V([s * rx * 0.55, y + up * 0.5, z + rz * 0.85]), V([s * rx * 0.75, y - fall * 0.9, z + rz * 1.22])], [(0.034, 0.008), (0.012, 0.005)], cl, bind, seg=3, cap=(False, True), tint=tint, kind="cloth", wash=0, ref=(0, 0, 1)) for s in (1, -1)])


def rib_chest(c, skin, w, d, tris=190, seed=0, lo=0, hips=True, z=0.0, bone=0.006, col=None, bind="torso", slim=0.72):
    """What shows through torn cloth: breastbone, ribs, collarbones, sunk belly"""
    J = c.J; cy, hy, sy, ny = J[2][1], J[0][1], J[5][1], J[3][1]
    f = U(ell([0, cy + 0.03, z], [w * 0.88, 0.17, d * 0.9]), ell([0, sy - 0.01, z - 0.004], [w * 1.0, 0.055, d * 0.6]), cone([0, cy - 0.06, z - 0.004], [0, hy, z], w * slim * 0.84, w * slim * 0.9 if hips else w * 0.5), k=0.045)
    f = U(f, mirror(cone([0.02, ny - 0.05, z + d * 0.62], [J[5][0] * 0.86, sy + 0.022, z + 0.012], 0.0105, 0.009)), cone([0, sy - 0.03, z + d * 0.86], [0, cy - 0.05, z + d * 0.94], 0.0105, 0.007), k=0.012)
    rb = lambda p: (p[:, 1] - np.abs(p[:, 0]) * 0.55) * 128; on_ = lambda p: ss(cy - 0.13, cy - 0.07, p[:, 1]) * ss(sy - 0.02, sy - 0.07, p[:, 1])
    f = disp(f, lambda p: -bone * vee(rb(p)) * -1 * -1 * on_(p) * (0.35 + 0.65 * ss(0.012, 0.04, np.abs(p[:, 0]))))
    b = col or pallor(skin, seed + 5); sk = hexc(skin)
    c.sculpt(f, int(max(90, tris * (1.2 if lo or tris > 300 else 0.75))), lambda v: mix(b(v), sk * V([0.60, 0.52, 0.60]), 0.85 * ss(0.3, -0.9, vee(rb(v))) * on_(v)), bind, vox=0.0125, rough=0.52, kind="skin", lo=lo, wash=0.4); c.parts[-1]["fine"] = True


def rip(c, p, l, w, col, bind, n=(0, 0, 1), sway=0.02, tint=0.9, seg=3, kind="cloth", lo=0):
    """a hanging strip of cloth, seen from both sides, curled and frayed to a point"""
    p = V(p, float); n = V(n, float); x = np.cross(V([0, 1.0, 0]), n); x /= np.linalg.norm(x)
    c.tube([p, p + V([0, -l * 0.36, 0]) + n * 0.012 + x * sway * 0.2, p + V([0, -l * 0.74, 0]) + n * 0.006 + x * sway * 0.9, p + V([0, -l, 0]) + n * 0.012 + x * sway], [(w, 0.003), (w * 0.9, 0.003), (w * 0.6, 0.0028), (w * 0.08, 0.001)], col, bind, seg=4, cap=(False, True), ref=n, tint=tint, kind=kind, crease=40, lo=lo, wash=0)


def band(c, pts, w, col, bind, face_=(0, 0, 1), twist=0.0, n=10, cols=4, curl=0.0, thick=0.0035, lo=0, kind="cloth", wave=0.0, cut=0.0, edge=0.8, **kw):
    """a long strip of cloth that hangs and turns: a smooth path, one width or several along it, twist in degrees from end to end. curl bows it across, cut slants its end"""
    X = path(pts, n); u = np.linspace(0, 1, n); W = np.interp(u, np.linspace(0, 1, len(w)), w) if hasattr(w, "__len__") else np.full(n, w); x, z, d = path_frames(X, face_); a = np.radians(twist) * u; x_ = x * np.cos(a)[:, None] + z * np.sin(a)[:, None]; z_ = z * np.cos(a)[:, None] - x * np.sin(a)[:, None]; q = np.linspace(-1, 1, cols + 1)
    G = X[:, None] + x_[:, None] * (q[None] * W[:, None])[..., None] + z_[:, None] * (curl * (1 - q[None] ** 2) * W[:, None] + wave * np.sin(q[None] * 4 + u[:, None] * 7) * W[:, None])[..., None]; G[-1] += d[-1] * (q * cut)[:, None]
    k = np.interp(np.abs(q), [0, 0.7, 1], [1.0, 1.06, edge])[None] * (1 + 0.10 * np.sin(u * 9))[:, None]; v = G.reshape(-1, 3); C = (col(v) if callable(col) else np.tile(hexc(col), (len(v), 1))) * k.reshape(-1, 1); p = grid(c, G, np.clip(C, 0, 1), bind, closed=False, thick=thick, back=(0, n // 2, -1), inner=0.72, ref=X.mean(0) - z_.mean(0), kind=kind, crease=75, **kw)
    if lo: c.low.append(lambda q_: Char.tube(q_, [X[0], X[n // 2], X[-1]], [(W[0], 0.005), (W[n // 2], 0.005), (W[-1], 0.004)], col, bind, seg=3, cap=(False, True), ref=tuple(face_), kind=kind, crease=40, **{k_: v_ for k_, v_ in kw.items() if k_ in ("tint", "emis", "rough")}))
    return p


def stand(c, y, rx, rz, h, col, bind=(2, 3), open_=0.45, z=0.0, flare=1.25, lean=0.02, trim=None, point=0.0, thick=0.006, kind="cloth", lo=12, n=17, **kw):
    """a collar that stands up round the neck. trim: a second color along its edge. point: how much higher it is at the sides of the face"""
    T = np.linspace(open_, 2 * math.pi - open_, n); s_ = np.exp(-((np.minimum(T, 2 * math.pi - T) - 1.1) / 0.6) ** 2); fr = np.exp(-((np.minimum(T, 2 * math.pi - T) - open_) / 0.3) ** 2); rows = (0.0, 0.45, 0.86, 0.90, 1.0) if trim else (0.0, 0.5, 0.94, 1.0)
    G = np.array([np.stack([np.sin(T) * rx * (1 + (flare - 1) * t ** 1.4), y + (h + point * s_ - h * 0.3 * fr) * t, z - lean * t + np.cos(T) * rz * (1 + (flare - 1) * t ** 1.4)], 1) for t in rows]); cl = hexc(col) if not callable(col) else col(np.zeros((1, 3)))[0]
    C = np.array([cl * k for k in (0.7, 0.95, 1.05)] + ([hexc(trim), hexc(trim) * 1.05] if trim else [cl * 1.2]))[:, None].repeat(n, 1); grid(c, G, np.clip(C, 0, 1).reshape(-1, 3), bind, closed=False, thick=thick, back=(0, -1), inner=0.55, ref=(0, y, z), kind=kind, crease=60, **kw)
    if lo: j = np.linspace(0, n - 1, 7).astype(int); c.low.append(lambda q: grid(q, G[[0, -1]][:, j], hexc(trim) if trim else cl, bind, closed=False, thick=0.006, back=(0, -1), inner=0.6, ref=(0, y, z), kind=kind, crease=60, **kw))


def bulb(c, p, r, col, bind, d=(0, 0, 1), emis=0.8, seg=12, tall=1.0, back=0.35, core=0.6, lo=8, kind="glass", rough=0.2, **kw):
    """a round blister or lamp, bright in its middle and darker at its rim. d: the way it faces"""
    if lo and not c.few: c.low.append(lambda q_: bulb(q_, p, r, col, bind, d, emis, 5, tall, back, core, 0, kind, rough, **kw)); lo = 0
    d = V(d, float); d /= np.linalg.norm(d); ax = np.cross([0, 1.0, 0], d); an = math.acos(np.clip(d[1], -1, 1)); a = np.linspace(-back * math.pi / 2, math.pi / 2, 3 if c.few else 6); x = ax / max(1e-9, np.linalg.norm(ax)); p = V(p, float)
    prof = [(math.cos(q) * r, math.sin(q) * r * tall) for q in a[:-1]] + [(0.0006, r * tall)]; Char.lathe(c, prof, col, bind, (0, 0, 0), (0, 0, 0), seg, emis=emis, kind=kind, rough=rough, lo=lo, wash=0, crease=170, **kw); q = c.parts[-1]
    t = np.clip(q["v"][:, 1] / (r * tall), 0, 1); base = q["c"]; q["c"] = np.clip(base * (0.45 + (0.55 + core) * t ** 1.5)[:, None], 0, 1); q["m"][:, 2] = emis * (0.45 + 0.55 * t); K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]]) if np.linalg.norm(ax) > 1e-6 else np.zeros((3, 3)); R = np.eye(3) + math.sin(an) * K + (1 - math.cos(an)) * K @ K
    n = q["v"] / np.maximum(1e-9, np.linalg.norm(q["v"], axis=1))[:, None]; q["v"] = q["v"] @ R.T + p; q["W"] = c.weights(q["v"], bind); q["n"] = n @ R.T; q["fine"] = True; q["keep"] = True; return q


def sewn(c, part, x, y, w, h, col, bind="torso", back=False, turn=0.0, thread="#2c2018", n=5, lift=0.004, kind="cloth", stitch=True, **kw):
    """a patch that follows the cloth under it, held by a few long stitches"""
    t = math.radians(turn); at = lambda a, b, l: onto(c, part, x + (a * w * math.cos(t) - b * h * math.sin(t)), y + (a * w * math.sin(t) + b * h * math.cos(t)), l, back); u = np.linspace(-1, 1, n); G = np.array([[at(a * (1 - 0.06 * b * b), -b * (1 - 0.06 * a * a), lift + 0.002 * (1 - a * a) * (1 - b * b)) for a in u] for b in u])
    k = np.array([[0.72 if abs(a) == 1 or abs(b) == 1 else 1.05 for a in u] for b in u]); cl = (col(G.reshape(-1, 3)) if callable(col) else np.tile(hexc(col), (n * n, 1))) * k.reshape(-1, 1); grid(c, G, cl, bind, closed=False, thick=0.004, back=(0, -1), ref=(x, y, 5 if back else -5), kind=kind, crease=60, **kw)
    if stitch:
        for a, b in ((-0.5, 1), (0.5, 1), (-0.5, -1), (0.5, -1), (1, -0.4), (1, 0.4), (-1, -0.4), (-1, 0.4)): p, q = at(a * 0.80, b * 0.80, lift + 0.005), at(a * 1.22, b * 1.22, 0.002); Char.tube(c, [p, (p + q) / 2 + V([0, 0, -0.003 if back else 0.003]), q] if abs(a) == 1 or abs(b) == 1 else [p, q], [0.0022] * 3, thread, bind, seg=3, lo=0, wash=0)


def gash(c, p, r, bind, n=(0, 0, 1), glow=False, lo=0):
    """a tear in the skin: drawn lips, dark inside. glow only where the player should aim"""
    n = V(n, float); n /= np.linalg.norm(n); p = V(p, float); u = np.cross(n, V([0.35, 1.0, 0.1])); u /= np.linalg.norm(u); w = np.cross(n, u); N = 14; a = np.linspace(0, 6.283, N, endpoint=False)
    k = 1 + 0.10 * np.sin(a * 3 + r * 900); R = lambda q, h: p + (np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 1.25 * k * r * 0.50 * q)[:, None] * u + (np.sin(a) * k * r * 1.2 * (0.35 + 0.65 * q))[:, None] * w + n * r * h
    vs = np.concatenate([R(1.35, -0.25), R(1.0, 0.24), R(0.66, 0.12), [p - n * r * 0.05]]); fs = []
    for q in range(2):
        for i in range(N): b, d = q * N + i, q * N + (i + 1) % N; fs += [(b, d, d + N), (b, d + N, b + N)]
    fs += [(2 * N + i, 2 * N + (i + 1) % N, 3 * N) for i in range(N)]
    if np.cross(vs[fs[0][1]] - vs[fs[0][0]], vs[fs[0][2]] - vs[fs[0][0]]) @ n < 0: fs = [f[::-1] for f in fs]
    cc = np.concatenate([np.tile(hexc("#8d7078"), (N, 1)), np.tile(hexc("#7d3d46"), (N, 1)), np.tile(hexc("#2a0c12"), (N + 1, 1))]); c.add(vs, fs, lambda v: cc, bind, rough=0.35, kind="skin", lo=lo, crease=100, wash=0)
    if glow: c.sculpt(ell(p + n * r * 0.12, r * 0.42), 24, GLOW, bind, vox=r * 0.2, emis=0.9, lo=8, wash=0)


def tress(c, pts, w, th, col, bind, n=8, seg=6, out=(0, 0, 1), tip=0.05, root=0.6, seed=0, dark=0.62, light=1.12, lo=0, fat=0.35):
    """one full lock of hair: an oval, ridged, drawn out to a point. Its columns run 0 1 0 1, so the shader combs it along its length (kind "strand")"""
    X = path(pts, n); u = np.linspace(0, 1, n); pr = np.where(u < fat, root + (1 - root) * ss(0, fat, u), tip + (1 - tip) * (1 - np.maximum(0, (u - fat) / (1 - fat)) ** 1.8)); x, z, d = path_frames(X, out); T = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    rg = 1 + 0.12 * np.cos(T * 3 + seed * 1.7); G = X[:, None] + x[:, None] * (np.sin(T) * w * rg)[None, :, None] * pr[:, None, None] + z[:, None] * (np.cos(T) * th * rg)[None, :, None] * pr[:, None, None] ** 0.8
    a = hexc(col) * (0.92 + 0.16 * ((seed * 37) % 10) / 10); g = np.interp(u, [0, 0.3, 0.65, 1], [dark, 1.0, light, light * 0.9])[:, None] * (0.88 + 0.14 * np.cos(T))[None]; C = np.clip(a * g[..., None], 0, 1)
    p = grid(c, G, C.reshape(-1, 3), bind, closed=True, caps=(False, True), kind="strand", rough=0.5, crease=150, lo=lo); N = len(p["v"]); q = np.tile(np.arange(seg) % 2, n).astype(float); v = np.repeat(u, seg)
    p["m"][:, 0] = np.concatenate([q, np.full(N - len(q), 0.5)]); p["m"][:, 1] = np.concatenate([v, np.full(N - len(v), 1.0)]); p["fine"] = True; p["keep"] = True; return p


def curtain(c, P, s, col, a0, a1, y0, L, bind=(3, 4), r=(0.098, 0.112), flare=1.12, n=17, m=7, seed=0, z0=-0.014, gap=0.55, lo=30, part=None, wave=1.0):
    """hair that falls as one sheet round the back of the head, from angle a0 to a1 (degrees, 0 in front, 90 at its left), in broad combed locks with ends of every length. L: how long, or a function of the angle in radians"""
    A = np.radians(np.linspace(a0, a1, n)); rng = np.random.default_rng(seed + 5); lk = np.arange(n) // 2; Ln = np.array([L(a) if callable(L) else L for a in A]) * (0.86 + 0.28 * rng.random(n // 2 + 1))[lk] * np.where(np.arange(n) % 2 == 0, 0.74, 1.0); G = []; u = np.linspace(0, 1, m)
    for t in u:
        ph = np.where(np.arange(n) % 2 == 0, 0.93, 1.05) * (1 + (flare - 1) * t) * (0.86 + 0.14 * ss(0, 0.2, t)) * (1 - 0.10 * ss(0.7, 1, t)); aa = A + wave * 0.05 * np.sin(t * 5 + lk * 1.7) * t; G.append([P(math.sin(a) * r[0] * q, y0 - l * t, z0 + math.cos(a) * r[1] * q) for a, q, l in zip(aa, ph, Ln)])
    G = np.array(G); k = np.interp(u, [0, 0.25, 0.7, 1], [0.70, 0.96, 1.08, 0.94])[:, None] * np.where(np.arange(n) % 2 == 0, 0.70, 1.12)[None] * (0.94 + 0.12 * rng.random(n // 2 + 1))[lk][None]; p = grid(c, G, np.clip(hexc(col) * k[..., None], 0, 1).reshape(-1, 3), bind, closed=False, thick=0.007 * s, back=(0, m // 2, -1), inner=0.5, ref=P(0, y0 - 0.1, 0.02), kind="strand", rough=0.5, crease=150); N = len(p["v"]); q = np.tile(np.arange(n) % 2, 12)[:N].astype(float); q = np.concatenate([q, np.full(N - len(q), 0.5)]); v = np.concatenate([np.repeat(u, n), np.full(N, 0.5)])[:N]
    p["m"][:, 0] = q; p["m"][:, 1] = v; p["fine"] = True; p["keep"] = True
    if lo: j = np.unique(np.linspace(0, n - 1, max(4, lo // 5)).astype(int)); E_ = G[[0, m // 2, -1]][:, j].copy(); up_ = V([0, 1.0, 0]); hh = E_[2] @ up_; E_[2] -= ((hh - hh.mean()) * 0.8 + 0.02 * np.where(np.arange(len(j)) % 2, 1, -1))[:, None] * up_; c.low.append(lambda q_: grid(q_, E_, hexc(col) * 0.98, bind, closed=False, thick=0.006, back=(0, -1), inner=0.6, ref=P(0, y0 - 0.1, 0.02), kind="hair", crease=90))


def mane(c, P, s, col, fields, tris=240, lo=40, comb=26, seed=0, amp=0.0035, carve=(), bind=4, k=0.02, kind="hair", dry=1.0, vox=0.0085, rough=0.6):
    """hair in head space: joined masses with a few broad combed waves, dark at the root and in the hollows, light where it turns"""
    f = U(*fields, k=k) if len(fields) > 1 else fields[0]
    if carve: f = sub(f, *carve, k=0.005)
    f0 = f; cb = max(5, round(comb * 0.42)); wv = lambda q: np.arctan2(q[:, 0], q[:, 2] + 0.02) * cb + q[:, 1] * 16 + 1.2 * np.sin(q[:, 1] * 26 + seed); f = disp(f, lambda q: -amp * 0.75 * ss(0.015, 0.055, np.hypot(q[:, 0], q[:, 2] + 0.02)) * vee(wv(q)))
    h = P(0, 0, 0); M = np.stack([P(1, 0, 0) - h, P(0, 1, 0) - h, P(0, 0, 1) - h], 1) / s

    def g(p): return f(((p - h) @ M) / s) * s
    lo_, hi = f.box; q = np.array([[a[0], b[1], d[2]] for a in (lo_, hi) for b in (lo_, hi) for d in (lo_, hi)]) @ M.T * s + h; g.box = (q.min(0), q.max(0))

    def cc(v):
        q = ((v - h) @ M) / s; return hexc(col) * (0.94 + 0.16 * vee(wv(q)) + 0.10 * ss(0.02, 0.10, q[:, 1]))[:, None]
    edge_ = (lambda v: ss(0.012, 0.002, np.min([np.abs(q_(((v - h) @ M) / s)) for q_ in carve], axis=0))) if carve else None
    c.sculpt(g, tris, cc, bind, vox=vox * 0.85 * s, rough=rough, kind=kind, lo=0, wash=0.4, dense=edge_); c.parts[-1]['keep'] = True; c.parts[-1]['dense'] = edge_ or (lambda v: np.zeros(len(v)))
    if lo:
        def few(q):
            k = lambda p: f0(((p - h) @ M) / s) * s
            k.box = g.box; v, f_ = nets(k, 0.019 * s); v, f_ = thin(v, f_, lo); q.add(v, f_, lambda v: hexc(col) * (0.86 + 0.2 * ss(-0.02, 0.09, ((v - h) @ M)[:, 1] / s))[:, None], bind, rough=rough, kind=kind, crease=100, wash=0, field=k)
        c.low.append(few)


def locks(c, P, s, col, L, r=0.012, bind=(3, 4), lo=0, seg=4, matted=1.0):
    """hanging hair, lock by lock, matted at the ends. L: (x, y, z, length, spread) in head space"""
    for i, (x, y, z, l, sp) in enumerate(L):
        p = P(x, y, z); d = V([x, 0, z]); d = d / max(1e-6, np.linalg.norm(d)); w = math.sin(i * 2.7) * matted; e = np.cross([0, 1.0, 0], d)
        tress(c, [p + V([0, 0.022, 0]) - d * 0.012, p + d * 0.010 * sp + V([0, -0.10 * l, 0]), p + d * 0.024 * sp + V([0, -0.36 * l, 0]) + e * 0.010 * w, p + d * 0.028 * sp + V([0, -0.70 * l, 0]) - e * 0.008 * w, p + d * 0.016 * sp + V([0, -l, 0]) + e * 0.012 * w], r * 1.9, r * 0.70, col, bind, n=7 if l > 0.2 else 5, seg=6, out=d, seed=i, lo=lo)


def ribbon(c, pts, out, w, col, bind, lift=0.008, **kw):
    """a flat band through points, its middle raised and its edges pressed to what lies under it. out: the way it faces, one per point"""
    n = len(pts); vs = []
    for i in range(n):
        d = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]; o = V(out[i], float); s = np.cross(d, o); s /= np.linalg.norm(s); q = w[i] if hasattr(w, "__len__") else w
        vs += [pts[i] - s * q + o * max(lift * 0.35, lift - 0.008), pts[i] - s * q * 0.8 + o * lift, pts[i] + s * q * 0.8 + o * lift, pts[i] + s * q + o * max(lift * 0.35, lift - 0.008)]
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
    q = w if hasattr(w, "__len__") else [w] * len(pts)
    if not c.few and len(pts) < 8: m = 5 * (len(pts) - 1) + 1; e = np.linspace(0, len(pts) - 1, m); q = np.interp(e, np.arange(len(pts)), q); pts = path(np.array(pts, float), m)
    f = -1.0 if back else 1.0; P_ = [onto(c, part, x, y, 0.0, back) for x, y in pts]
    N_ = [(lambda n_: (n_ + V([0, 0, 0.35 * f])) / np.linalg.norm(n_ + V([0, 0, 0.35 * f])))(onto(c, part, x, y, 0.0, back, True)[1] * V([0.6, 1, 1])) for x, y in pts]
    for i, (x, y) in enumerate(pts):  # ride over what bulges under the edges
        z = [onto(c, part, x + e * q[i] * 0.8, y, 0.0, back)[2] * f for e in (-1, 1)]; P_[i][2] = max(P_[i][2] * f, *z) * f
    if not c.few and len(P_) > 6:  # it is drawn tight: it bridges what lies between two humps
        z = np.array([p[2] * f for p in P_]); z = np.maximum(z, np.convolve(np.pad(np.maximum.reduce([np.pad(z, 1, "edge")[k_:len(z) + k_] for k_ in (0, 1, 2)]), 1, "edge"), [0.25, 0.5, 0.25], "valid") * 0.6 + z * 0.4)
        for p, e in zip(P_, z): p[2] = e * f
    ribbon(c, P_, N_, q, col, bind, lift, lo=lo, **kw)


# ------------------------------------------------------------------ the crowd
@person
def drifter_a():
    """The clerk: thin, bald on top, shirt out, tie pulled down, one shoe"""
    c = Dead("drifter_a", skel(1.72, sh=0.178)); J = c.J; SK = "#c3d0d3"
    hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, gape=0.7, jaw=0.94, w=0.97, sad=1.0, nose=1.25, seed=1, spot="#7a7396", nk=0.86, tris=880, lo=128, scalp=("#54483c", -0.03, [((0, 0.13, 0.03), (0.1, 0.076, 0.13)), ((0, -0.03, 0.09), (0.11, 0.14, 0.085))]))
    HC = "#54483c"
    mane(c, P, 1.18, HC, [ell((0, 0.016, -0.020), (0.0880, 0.0900, 0.0985)), mirror(ell((0.074, 0.004, 0.012), (0.0125, 0.040, 0.030)))], 230, 40, carve=[ell((0, 0.135, 0.02), (0.13, 0.082, 0.17)), ell((0, -0.03, 0.105), (0.13, 0.17, 0.085)), ell((0, -0.10, 0.0), (0.12, 0.055, 0.12))], comb=30, amp=0.002)
    for i, (z, y, l) in enumerate(((-0.035, 0.0, 0.0), (-0.016, 0.004, 0.012), (0.004, 0.006, 0.026), (0.023, 0.004, 0.010))):  # what he still combs over
        tress(c, [P(-0.076, 0.048, z - 0.012), P(-0.060, 0.092 + y, z), P(-0.018, 0.1195 + y * 0.4, z + 0.004), P(0.030, 0.1130, z + 0.012), P(0.062 + l * 0.4, 0.086 - l, z + 0.020)], 0.0085, 0.0028, HC, 4, n=7, seg=4, out=(0, 1, 0.1), seed=i, tip=0.1)
    c.low.append(lambda q: q.tube([P(-0.08, 0.05, -0.02), P(-0.02, 0.123, -0.01), P(0.06, 0.09, 0.01)], [(0.03, 0.004), (0.03, 0.004), (0.012, 0.003)], HC, 4, seg=3, cap=(False, False), ref=(0, 1, 0), kind="hair", wash=0))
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
    lapels(c, ny + 0.012, 0.074, 0.070, "#e2e0d8", 0.42, 0.045, flop=(0.02, 0.0), up=0.026)
    st = lambda v: np.where((np.sin((v[:, 1] + v[:, 0] * 0.8) * 95) > 0.3)[:, None], hexc("#cfa45a"), hexc("#a33632"))
    sash(c, B0, [(0.012 + 0.054 * t, ny - 0.075 - 0.262 * t) for t in np.linspace(0, 0.86, 14)] + [(0.0625, cy - 0.205)], [0.0145 + 0.0175 * t for t in np.linspace(0, 1, 14)] + [0.003], st, lift=0.011, lo=16, kind="cloth", th=0.005)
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
    curtain(c, P, 1.18, HC, 72, 292, 0.030, lambda a: 0.235 + 0.05 * math.sin(a * 3 + 1), r=(0.094, 0.108), n=19, seed=2, lo=40)
    for i, K in enumerate(([(-0.022, 0.112, 0.066), (-0.050, 0.062, 0.102), (-0.060, 0.000, 0.098), (-0.058, -0.075, 0.088), (-0.044, -0.150, 0.088)], [(-0.030, 0.108, 0.045), (-0.070, 0.056, 0.066), (-0.088, -0.010, 0.050), (-0.089, -0.085, 0.040), (-0.080, -0.180, 0.050)], [(0.034, 0.110, 0.055), (0.072, 0.060, 0.074), (0.089, 0.000, 0.052), (0.089, -0.080, 0.042), (0.076, -0.165, 0.052)])): tress(c, [P(*q) for q in K], (0.0125, 0.024, 0.024)[i], (0.005, 0.008, 0.008)[i], HC, 4, n=8, seg=6, out=(0, 0, 1), seed=i)
    # folded cap
    cap = lambda v: (lambda q: np.where((np.abs(q - 0.014) < 0.0065)[:, None], hexc("#b23a35"), hexc("#dcd8ca") * (0.82 + 0.3 * vnoise(v, 16, 3))[:, None]))((v - P(0.012, 0.112, -0.012)) @ rotm(-14, 0, -16)[:, 1])
    c.sculpt(put(sub(U(rbox((0, 0.018, 0.0), (0.066, 0.026, 0.05), 0.012), rbox((0, 0.034, -0.012), (0.078, 0.02, 0.036), 0.012), k=0.012), ell((0, -0.03, 0), (0.06, 0.04, 0.05)), k=0.006), P(0.012, 0.112, -0.012), 1.18, (-14, 0, -16)), 150, "#e2dfd2", 4, vox=0.0085, kind="cloth", lo=26, crease=60)
    c.box(P(0.012, 0.112, -0.012) + rotm(-14, 0, -16) @ V([0, 0.021, 0.0565]) * 1.18, [0.118, 0.014, 0.006], "#b23a35", 4, (-14, 0, -16), 0.002, lo=6); c.box(P(0.012, 0.112, -0.012) + rotm(-14, 0, -16) @ V([0, 0.037, 0.0265]) * 1.18, [0.034, 0.010, 0.008], "#b23a35", 4, (-14, 0, -16), 0.002, lo=0); c.box(P(0.012, 0.112, -0.012) + rotm(-14, 0, -16) @ V([0, 0.037, 0.0265]) * 1.18, [0.010, 0.030, 0.008], "#b23a35", 4, (-14, 0, -16), 0.002, lo=0)
    lapels(c, ny + 0.004, 0.066, 0.064, "#e4e2da", 0.5, 0.045, tint=0.4, up=0.024)
    dr = grime("#d2d0c8", 6, y0=0.95, stains=[([-0.1, 0.55, 0.12], 0.08, "#6b4a40")])
    garment(c, [(ny + 0.004, 0.064, 0.06), (sy + 0.045, 0.118, 0.074, -0.004), (sy + 0.004, 0.154, 0.093), (sy - 0.075, 0.156, 0.116, 0.006), (cy - 0.03, 0.148, 0.113, 0.006), (hy + 0.12, 0.122, 0.096), (hy + 0.07, 0.124, 0.098), (hy - 0.03, 0.156, 0.124), (hy - 0.16, 0.18, 0.15), (hy - 0.3, 0.2, 0.17), (0.47, 0.212, 0.182)],
            dr, "skirt0.8", 22, 14, folds(6, 0.013, hy + 0.08, 0.5, 0.004, 2), holes=[(-70, hy - 0.2, 0.06, 0.09), (140, cy + 0.02, 0.05, 0.07), (75, hy - 0.05, 0.035, 0.05)], rag=0.13, ragn=2.5, tint=0.92, lo=170, seed=2)
    B0 = settle(c, len(c.parts) - 1, 520)
    rib_chest(c, SK, 0.132, 0.1, 130, 2)
    # apron: bib, waistband, skirt, straps crossed behind
    ap = grime("#ddd7c4", 7, y0=0.7, var=0.1, stains=[([0.03, cy - 0.04, 0.12], 0.075, "#5a2a2a"), ([-0.05, hy - 0.10, 0.15], 0.11, "#5f2e2c"), ([0.09, hy - 0.28, 0.18], 0.07, "#5b3a30")])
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
        sash(c, B0, [(g * 0.07, cy + 0.035), (g * 0.08, sy - 0.03), (g * 0.080, sy + 0.035), (g * 0.072, sy + 0.054)], 0.014, "#a89f8a", kind="cloth"); sash(c, B0, [(g * 0.085, sy + 0.028), (g * 0.05, sy - 0.05), (-g * 0.03, cy - 0.02), (-g * 0.09, hy + 0.09)], 0.014, "#a89f8a", back=True, kind="cloth")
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
    P, h = face(c, SK, 1.2, gape=0.55, jaw=1.22, w=1.06, sad=-0.5, nose=1.5, seed=3, spot="#8f8894", nk=1.12, tris=740, lo=110, gaunt=0.5, off=(0, 0, 0.012), amt=0.22, scalp=("#5b4a3b", -0.05, [((0, -0.03, 0.09), (0.12, 0.14, 0.085)), ((0, -0.09, 0.0), (0.12, 0.05, 0.09))]), beard="#8d897c")
    BD = "#a39f92"
    for i, (x, y, z, l, w_) in enumerate(((0.070, -0.052, 0.018, 0.085, 0.017), (0.061, -0.084, 0.040, 0.085, 0.017), (0.043, -0.112, 0.058, 0.080, 0.017), (0.020, -0.124, 0.076, 0.092, 0.017), (-0.004, -0.126, 0.080, 0.115, 0.018), (-0.026, -0.122, 0.074, 0.085, 0.017), (-0.048, -0.108, 0.055, 0.090, 0.017), (-0.063, -0.080, 0.038, 0.075, 0.017), (-0.071, -0.050, 0.016, 0.085, 0.017))): tress(c, [P(x * 0.98, y + 0.016, z - 0.004), P(x * 1.07, y - l * 0.30, z + 0.012), P(x * 0.86, y - l * 0.72, z + 0.013), P(x * 0.60 + 0.006, y - l, z + 0.004)], w_ * 1.2, w_ * 0.62, BD, 4, n=6, seg=6, out=(x, 0, 0.08), seed=i, root=0.7)
    for g in (1, -1): tress(c, [P(g * 0.002, -0.040, 0.1035), P(g * 0.018, -0.043, 0.1040), P(g * 0.034, -0.058, 0.0925), P(g * 0.042, -0.082, 0.0800)], 0.0085, 0.0060, BD, 4, n=6, seg=6, out=(g * 0.3, 0, 1), seed=11 + g, root=0.8)
    c.low.append(lambda q: q.tube([P(0, -0.095, 0.055), P(0, -0.145, 0.082), P(0.004, -0.23, 0.084)], [(0.070, 0.034), (0.052, 0.024), (0.006, 0.006)], BD, 4, seg=5, cap=(False, True), kind="hair", wash=0))
    # hard hat, brim, ridge, dent, loose strap
    M = (7, 0, -13); hc = lambda v: hexc("#cf9f38") * (0.90 + 0.14 * vnoise(v, 6, 3))[:, None]
    c.lathe([(0.168, -0.004), (0.17, 0.004), (0.142, 0.014), (0.137, 0.05), (0.118, 0.095), (0.074, 0.129), (0.001, 0.142)], hc, 4, P(-0.008, 0.045, 0.004), M, 16, rough=0.4, crease=42, lo=0); c.low.append(lambda q: q.lathe([(0.12, 0.004), (0.172, -0.002), (0.140, 0.040), (0.082, 0.124), (0.001, 0.143)], hc, 4, P(-0.008, 0.045, 0.004), M, 8, rough=0.4, crease=50, wash=0))
    c.lathe([(0.168, -0.004), (0.12, 0.012), (0.001, 0.03)], "#4a3a22", 4, P(-0.008, 0.044, 0.004), M, 10, lo=0, wash=0); c.parts[-1]["f"] = c.parts[-1]["f"][:, ::-1]
    R = rotm(*M); q = P(-0.008, 0.045, 0.004)
    c.tube([q + R @ V([0, math.sin(a) * 0.144, math.cos(a) * 0.142]) for a in np.linspace(0.3, 2.84, 8)], [(0.014, 0.007)] * 8, hc, 4, seg=4, rough=0.4, lo=0, wash=0)
    c.tube([P(0.1, 0.045, 0.0), P(0.094, -0.05, 0.03), P(0.074, -0.14, 0.05), P(0.05, -0.2, 0.06)], [(0.008, 0.003)] * 4, "#2c2a28", 4, seg=4, ref=(1, 0, 0), lo=0, wash=0)
    # the gut, then the shirt that no longer covers it
    gut = U(ell([0, cy - 0.0, 0.0], [0.19, 0.18, 0.13]), ell([0, hy + 0.12, 0.045], [0.185, 0.14, 0.152]), ell([0, hy + 0.02, 0.0], [0.17, 0.09, 0.13]), k=0.05)
    gut = sub(gut, ell([0, hy + 0.09, 0.2], [0.012, 0.01, 0.02]), k=0.012); b = pallor(SK, 9, amt=0.4)
    c.sculpt(gut, 170, b, "torso", vox=0.018, kind="skin", rough=0.55, lo=30)
    garment(c, [(ny + 0.006, 0.086, 0.078), (sy + 0.05, 0.135, 0.098, -0.006), (sy + 0.004, 0.198, 0.122), (sy - 0.08, 0.212, 0.15), (cy - 0.03, 0.212, 0.166, 0.012), (hy + 0.15, 0.206, 0.18, 0.022), (hy + 0.07, 0.202, 0.178, 0.02), (hy - 0.03, 0.198, 0.158, 0.006)],
            grime("#cbc8bf", 9, y0=1.1, stains=[([0.02, sy - 0.04, 0.14], 0.08, "#6f6455"), ([-0.1, cy - 0.12, 0.17], 0.06, "#5c2b2c")]), "torso", 20, 11, folds(3, 0.006, cy, hy, 0.003, 4, slack=0), holes=[(4, hy + 0.045, 0.12, 0.085), (150, hy + 0.12, 0.05, 0.06)], rag=0.05, ragn=3.5, tint=0.92, lo=130, seed=4)
    S0 = settle(c, len(c.parts) - 1, 340); studs(c, S0, 0.0, [sy - 0.03, sy - 0.07, sy - 0.11])
    # vest: whole on its left, right front ripped off below the chest
    def vest(v):
        k = hexc("#d9702f") * (0.92 + 0.14 * vnoise(v, 5, 3))[:, None]
        e = (np.abs(v[:, 0] - 0.03) < 0.012) & (v[:, 2] > 0.05); return k
    garment(c, [(sy + 0.052, 0.148, 0.112, -0.006), (sy + 0.006, 0.206, 0.136), (sy - 0.05, 0.222, 0.158), (cy - 0.0, 0.226, 0.172, 0.008), (cy - 0.1, 0.226, 0.186, 0.018), (hy + 0.12, 0.222, 0.192, 0.022), (hy + 0.03, 0.216, 0.178, 0.014)],
            vest, "torso_noarm", 18, 9, lambda t, y: 0.020 + folds(3, 0.006, cy, hy, 0.003, 4, slack=0)(t, y), holes=[(-24, hy + 0.1, 0.13, 0.155), (0, sy + 0.0, 0.05, 0.12), (90, sy - 0.0, 0.085, 0.07), (-90, sy - 0.0, 0.085, 0.07), (118, hy + 0.08, 0.035, 0.05)], rag=0.04, ragn=3, tint=0.0, lo=100, seed=6, top=True, rough=0.7, shade=0.6, wash=0.15); settle(c, len(c.parts) - 1, 400)
    V0 = len(c.parts) - 1; sv = lambda v: hexc("#c3ccc4") * (0.92 + 0.12 * vnoise(v, 9, 6))[:, None]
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
    HC = "#5b4b44"
    mane(c, P, 1.2, HC, [ell((0, 0.034, -0.022), (0.0835, 0.0925, 0.0965)), ell((0, 0.078, -0.112), (0.034, 0.033, 0.030))], 260, 34, carve=[ell((0, -0.02, 0.085), (0.12, 0.13, 0.09)), ell((0, -0.09, 0.0), (0.12, 0.09, 0.09))], comb=26, amp=0.0022)
    curtain(c, P, 1.2, HC, 112, 248, -0.004, lambda a: 0.17 + 0.05 * math.sin(a * 5), r=(0.080, 0.106), n=11, m=6, seed=4, z0=-0.012, lo=20)      # what came loose from the knot
    for i, K in enumerate(([(0.070, 0.070, 0.030), (0.090, 0.010, 0.034), (0.092, -0.080, 0.036), (0.080, -0.190, 0.050)], [(-0.068, 0.072, 0.034), (-0.090, 0.010, 0.040), (-0.094, -0.100, 0.040), (-0.078, -0.250, 0.056)], [(-0.050, 0.094, 0.050), (-0.066, 0.052, 0.084), (-0.064, -0.020, 0.092), (-0.052, -0.110, 0.094)])): tress(c, [P(*q) for q in K], (0.011, 0.012, 0.0065)[i], (0.005, 0.005, 0.003)[i], HC, 4, n=8, seg=6, out=(K[1][0], 0, 0.04), seed=i)
    # starved: ribs, a belly sunk to the spine, ridge of bone down the back
    rib_chest(c, SK, 0.146, 0.106, 620, 4, lo=80, bone=0.0090, slim=0.56); c.parts[-1]["dense"] = lambda v: 0.6 * ss(0.0, 0.05, v[:, 2])
    for i in range(8):
        y = hy + 0.05 + i * (ny - hy - 0.09) / 7; q = onto(c, len(c.parts) - 1, 0.0, y, -0.012, True); c.sculpt(cone(q, q + V([0, 0.012, -0.034]), 0.017, 0.006), 26, "#e3e0cc", "torso", vox=0.0085, kind="skin", lo=0)
    garment(c, [(hy + 0.075, 0.094, 0.078), (hy + 0.03, 0.106, 0.09), (hy - 0.02, 0.138, 0.118), (hy - 0.09, 0.172, 0.15), (hy - 0.19, 0.196, 0.174)], grime("#d2cfc6", 3, y0=1.0, stains=[([0.08, hy - 0.1, 0.14], 0.07, "#6b2e30")]), "skirt0.8", 26, 7, folds(9, 0.014, hy + 0.02, hy - 0.16, 0.002, 1), holes=[(40, hy - 0.08, 0.04, 0.045), (-120, hy - 0.09, 0.05, 0.05)], rag=0.1, ragn=3.5, tint=1.0, lo=140, seed=3)
    girdle(c, len(c.parts) - 1, hy + 0.055, -180, 180, 0.021, "#7d4a55", 24, lift=0.007, kind="cloth", lo=26)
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
    gash(c, [0.055, hy + 0.17, 0.05], 0.034, "torso", (0.3, 0, 1))
    return fit(c, 4860)


@person
def listener():
    """Blind under its bandage, all ear"""
    c = Dead("listener", skel(1.84, sh=0.17, neck=0.17, leg=0.51)); J = c.J; SK = "#c3d0cd"; s_ = 1.16
    hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, s_, gape=0.65, jaw=0.86, w=0.94, nose=0.8, eyes=None, seed=5, spot="#7d7690", nk=0.68, gaunt=1.3, tris=900, lo=120, ears=0.0)
    for i in range(4):
        y = 0.034 - i * 0.0155; t = (7, -11, 5, -6)[i]
        c.loft([(P(0, y + 0.012, -0.004), 0.09 * s_, 0.106 * s_, t), (P(0, y + 0.0095, -0.004), 0.0945 * s_, 0.1115 * s_, t), (P(0, y - 0.0095, -0.004), 0.0945 * s_, 0.1115 * s_, t), (P(0, y - 0.012, -0.004), 0.09 * s_, 0.106 * s_, t)], lambda v, i=i: hexc("#d9cfb2") * (0.92 + 0.10 * math.sin(i * 2)) * np.ones((len(v), 1)) * (1 - 0.6 * np.maximum(bump(v, P(0.034, 0.0, 0.1), (0.022, 0.03, 0.05)), bump(v, P(-0.034, -0.004, 0.1), (0.02, 0.036, 0.05)))[:, None] * V([0.5, 1, 1])), 4, seg=18, cap=(False, False), crease=60, kind="cloth", lo=0, wash=0)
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
            t_ = np.clip(r, 0, 1) ** 1.2; cc = hexc("#d98c86") * (1 - t_) + hexc("#b9a7a4") * t_
            ve = np.abs(np.sin(an * 9 + 1.6 * vnoise(v, 9, 3) + r[:, 0] * 2.5)) < 0.16 + 0.05 * (1 - r[:, 0]); cc = cc * (1 - 0.30 * np.exp(-(np.abs(np.sin(an * 9)) / 0.35) ** 2)[:, None] * V([0.6, 1, 0.9]))
            back = np.arange(len(v)) >= k; return np.where(back[:, None], cc * 0.66, cc)
        c.add(vs, fs, ec, 4, rough=0.5, crease=80, emis=0.16, kind="skin", lo=100, wash=0.2); c.parts[-1]["keep"] = True
        for j in range(0, na, 4): c.tube([pt(j, 0.03, 0.004), pt(j, 0.4, 0.007), pt(j, 0.75, 0.006), pt(j, 1.05, 0.004)], [0.014, 0.0095, 0.006, 0.0025], pallor("#c7b3aa", 6), 4, seg=5, kind="skin", lo=10)
        c.sculpt(sub(ell(o + V([s * 0.02, 0.01, 0.018]), (0.04, 0.05, 0.03)), ell(o + V([s * 0.03, 0.01, 0.05]), (0.024, 0.032, 0.03)), k=0.01), 90, lambda v: hexc("#a8665f") * (0.8 + 0.4 * vnoise(v, 40, 1))[:, None], 4, vox=0.01, kind="skin", lo=0)
        bulb(c, o + V([s * 0.026, 0.01, 0.024]), 0.0185, GLOW, 4, (s * 0.25, 0, 1), emis=0.7)
    rib_chest(c, SK, 0.128, 0.09, 120, 6)
    rb = grime("#d0cdc4", 5, y0=1.0, stains=[([0.06, cy - 0.06, 0.1], 0.07, "#5c2b2c")], seam=lambda v: (np.abs(v[:, 0] - 0.012 * np.sin(v[:, 1] * 9)) < 0.007) * (v[:, 2] > 0) * 0.9)
    garment(c, [(ny + 0.0, 0.056, 0.054), (sy + 0.045, 0.118, 0.072), (sy + 0.002, 0.156, 0.092), (sy - 0.08, 0.156, 0.11), (cy - 0.03, 0.148, 0.108), (hy + 0.13, 0.13, 0.1), (hy + 0.04, 0.142, 0.115), (hy - 0.12, 0.168, 0.145), (hy - 0.32, 0.2, 0.175), (hy - 0.5, 0.222, 0.2), (0.36, 0.232, 0.21)], rb, "skirt0.8", 24, 17,
            folds(6, 0.014, hy + 0.05, 0.4, 0.004, 5), holes=[(55, hy - 0.3, 0.06, 0.11), (-48, cy - 0.02, 0.04, 0.05), (150, hy + 0.1, 0.05, 0.08)], rag=0.17, ragn=2.5, tint=0.95, lo=140, seed=5)
    B0 = settle(c, len(c.parts) - 1, 560); studs(c, B0, 0.0, [cy + 0.09 - 0.07 * i for i in range(6)], 0.008, "#b08a4a")
    c.loft([([0, ny - 0.02, 0], 0.074, 0.068), ([0, ny + 0.055, 0.004], 0.062, 0.06), ([0, ny + 0.06, 0.004], 0.07, 0.068), ([0, ny - 0.012, 0.004], 0.1, 0.09)], grime("#dad7ce", 2), (2, 3), seg=12, cap=(False, False), tint=0.8, kind="cloth", lo=0, crease=60)
    girdle(c, B0, hy + 0.09, -180, 180, 0.0095, "#a58c5c", 24, lift=0.012, kind="knit", dy=lambda t: -0.02 * math.sin(t)); girdle(c, B0, hy + 0.115, -180, 180, 0.0095, "#94794a", 24, lift=0.012, kind="knit", dy=lambda t: -0.012 * math.sin(t)); c.tube([[0.02, hy + 0.09, 0.118], [0.03, hy - 0.05, 0.145], [0.024, hy - 0.2, 0.17]], [0.009, 0.009, 0.012], tone("#a58c5c", 0.3, 60), (0, 11, 14), seg=5, lo=0, kind="knit")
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
    bulb(c, P(-0.056, 0.064, 0.064), 0.023, "#a8cf44", 4, (-0.5, 0.45, 0.8), emis=0.4)
    bd = U(ell([0, cy - 0.12, 0.05], [0.33, 0.33, 0.31]), ell([0, cy + 0.12, -0.02], [0.27, 0.18, 0.22]), ell([0, hy - 0.02, 0.0], [0.23, 0.16, 0.2]), k=0.05); bd = U(bd, *[ell(p, r * 0.97) for p, r in pus], k=0.028)
    ctr = lambda p: p + (p - V([0, cy - 0.1, 0])) * V([0.25, 0.1, 0.25])

    def lit(v, m):
        g = np.zeros(len(v))
        for p, r in pus: g = np.maximum(g, np.exp(-((np.linalg.norm(v - ctr(p), axis=1) / (r * m)) ** 2)))
        return g

    def bc(v):
        g = lit(v, 0.92)[:, None]; e = np.zeros(len(v))
        for p, r in pus: q = v - p; e = np.maximum(e, np.exp(-(((np.linalg.norm(q, axis=1) - r * 1.12) / (r * 0.2)) ** 2)))
        a = pallor(SK, 3, "#7f7a4a", 0.35, 0)(v); a = a * (1 - 0.42 * e[:, None] * V([0.35, 1, 0.8]))
        a = mix(a, hexc(SK) * V([0.80, 0.52, 0.56]), 0.45 * ss(0.62, 0.95, vnoise(v * V([1, 0.6, 1]), 5, 9))); k = hexc("#6f9a2a") * (1 - g) + hexc("#dcf87a") * g
        t = ss(0.12, 0.5, g); return a * (1 - t) + k * t
    c.sculpt(bd, 1050, bc, "torso", vox=0.019, emis=lambda v: 0.7 * ss(0.15, 0.95, lit(v, 0.88)), rough=0.24, kind="skin", lo=0, wash=0.3, dense=lambda v: ss(0.15, 0.6, lit(v, 1.15))); c.parts[-1]["keep"] = True; c.parts[-1]["dense"] = lambda v: ss(0.15, 0.6, lit(v, 1.15))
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
    for s in (1, -1): sash(c, G0, [(s * 0.14, cy + 0.24), (s * 0.17, cy + 0.12), (s * 0.19, cy - 0.04), (s * 0.18, cy - 0.2), (s * 0.15, hy + 0.05)], 0.016, "#7a2f34", lift=0.036, lo=0, kind="cloth"); sash(c, G0, [(s * 0.14, cy + 0.24), (s * 0.12, cy + 0.08), (s * 0.05, cy - 0.12), (s * 0.03, hy + 0.05)], 0.016, "#7a2f34", back=True, lift=0.042, kind="cloth")
    # bow tie, still neat
    bt = onto(c, G0, 0.0, ny - 0.062, 0.022); bt[2] = max(bt[2], 0.165)
    for s in (1, -1): c.tube([bt, bt + V([s * 0.034, 0.003, 0.004]), bt + V([s * 0.080, 0.007, -0.010])], [(0.010, 0.012), (0.024, 0.012), (0.036, 0.007)], "#983a42", (2, 3), seg=7, ref=(0, 0, 1), kind="cloth", lo=8, wash=0)
    c.box(bt + V([0, 0, 0.006]), [0.024, 0.030, 0.024], "#7a2f34", (2, 3), bevel=0.006, kind="cloth", lo=0)
    for s in (1, -1):
        arm(c, s, (0.088, 0.07, 0.06), grime("#d4d2ca", 4 + s), -0.35, rag=0.07, flare=1.1, lo=22, tint=1.0, seed=s, seg=10); limb(c, s, SK, (0.066, 0.047, 0.054, 0.034), 220, 36, seed=4 + s, to=0.25); paw(c, s, SK, 1.22, tris=230, claw=0.15, curl=0.5, seed=s + 7, spread=1.15)
        w, e = J[7 if s > 0 else 10], J[6 if s > 0 else 9]; q = e + (w - e) * 0.35 + V([s * 0.02, 0, 0.036]); bulb(c, q, 0.028, "#a8cf44", 6 if s > 0 else 9, (s * 0.5, 0.1, 1), emis=0.45)
        trouser(c, s, (0.138, 0.094, 0.08), grime("#4c505c", 3, y0=0.6), 0.88, seed=s + 2, lo=42, seg=11); shoe(c, s, "#3a2f2c", 1.2, tris=170, lo=30, w=1.1)
    garment(c, [(hy + 0.05, 0.24, 0.215, 0.01), (hy - 0.02, 0.25, 0.215), (hy - 0.1, 0.245, 0.19), (hy - 0.15, 0.19, 0.13)], grime("#4c505c", 3, y0=0.6), "torso", 18, 4, None, lo=0, tint=0, hemin=False)
    return fit(c, 4860)


@person
def slab():
    """The barricade: a man who wore the street, open only at the back"""
    c = Dead("slab", skel(2.0, sh=0.27, hip=0.15, up=0.27, fo=0.25, leg=0.47)); J = c.J; SK = "#c3d0ce"
    hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 1.2, gape=0.45, jaw=1.42, w=1.02, sad=-1.0, nose=1.3, seed=7, nk=1.45, gaunt=0.6, tris=720, lo=100, stubble="#7b8484", ears=0.0)
    scr = lambda v, a, b, n=0.7, sd=3: mix(np.tile(hexc(a), (len(v), 1)), b, ss(n - 0.06, n + 0.10, vnoise(v, 7, sd + 5))) * (0.88 + 0.22 * vnoise(v, 5, sd))[:, None]
    # riot helmet, split visor
    c.lathe([(0.112, -0.075), (0.128, -0.07), (0.134, 0.0), (0.137, 0.045), (0.126, 0.095), (0.09, 0.14), (0.04, 0.162), (0.001, 0.165)], lambda v: scr(v, "#42525e", "#5f4a3a", 0.74), 4, P(0, 0.015, -0.014), (-6, 0, 0), 20, rough=0.4, metal=0.3, crease=60, kind="metal", lo=70); p = c.parts[-1]; m = p["v"][p["f"]].mean(1); q_ = (m - h) / 1.2; p["f"] = p["f"][~((q_[:, 2] > 0.02) & (q_[:, 1] < 0.045) & (np.abs(q_[:, 0]) < 0.13))]
    c.tube([P(-0.121, 0.036, 0.020), P(-0.095, 0.042, 0.080), P(0, 0.047, 0.125), P(0.095, 0.042, 0.080), P(0.121, 0.036, 0.020)], [(0.026, 0.013)] * 5, "#2c363d", 4, seg=6, ref=(0, 0.2, 1), kind="metal", lo=0)
    va = np.linspace(-1.30, 0.02, 9); vb = np.interp(va, [-1.3, -0.95, -0.62, -0.40, -0.22, 0.02], [0.060, 0.074, 0.070, 0.050, 0.030, 0.006]); vz = np.array([[P(0.1165 * math.sin(a) * (1 + 0.05 * t), 0.050 - b * t, 0.1305 * math.cos(a) * (1 + 0.05 * t)) for a, b in zip(va, vb)] for t in (0, 0.5, 0.94, 1.0)])
    grid(c, vz, np.repeat(np.array([hexc("#4d6b78"), hexc("#5d808d"), hexc("#7fa3ad"), hexc("#d5e6e6")]), 9, 0), 4, closed=False, thick=0.003, back=(0, -1), inner=0.8, ref=P(0, 0, 0), rough=0.1, kind="glass", crease=70)
    c.lathe([(0.001, 0.012), (0.018, 0.01), (0.02, 0)], "#8a9194", 4, P(0.113, 0.03, 0.02), (0, 0, -90), 7, metal=0.6, lo=0)
    ct = grime("#a3a5a1", 7, y0=1.0, stains=[([0.16, cy - 0.2, 0.2], 0.12, "#5f564c")])
    garment(c, [(ny + 0.01, 0.1, 0.09), (sy + 0.056, 0.19, 0.13), (sy + 0.004, 0.268, 0.165), (sy - 0.08, 0.276, 0.196), (cy, 0.272, 0.205), (hy + 0.16, 0.258, 0.21, 0.01), (hy + 0.05, 0.25, 0.205, 0.01), (hy - 0.12, 0.264, 0.21)], ct, "torso", 26, 12, folds(4, 0.01, cy, hy, 0.007, 7), holes=[(180, cy - 0.01, 0.19, 0.25)], rag=0.05, ragn=3.5, tint=0.9, lo=130, seed=7); T0 = settle(c, len(c.parts) - 1, 560)
    # the weak back: open, wet, lit from inside
    bk = sub(ell([0, cy - 0.02, -0.12], [0.18, 0.25, 0.085]), *[ell([x, cy + y, -0.225], [r * 1.05, r * 1.25, r * 0.8]) for x, y, r in ((0, 0.07, 0.055), (0.06, -0.06, 0.045), (-0.065, -0.03, 0.04), (0.01, -0.16, 0.035))], k=0.012)
    c.sculpt(bk, 280, lambda v: hexc("#7e353c") * (0.85 + 0.3 * vnoise(v, 9, 4))[:, None], "torso_noarm", vox=0.017, rough=0.3, kind="flesh", lo=0); c.low.append(lambda q: q.lathe([(0.17, 0.0), (0.001, 0.035)], "#8c3f42", "torso_noarm", [0, cy - 0.02, -0.196], (-90, 0, 0), 8, kind="flesh", wash=0, rough=0.35))
    for x, y, r in ((0, 0.07, 0.055), (0.06, -0.06, 0.045), (-0.065, -0.03, 0.04), (0.01, -0.16, 0.035)): bulb(c, [x, cy + y, -0.205], r * 1.05, "#a8f03c", "torso_noarm", (0, 0, -1), emis=0.8, tall=0.8, lo=14)
    for i in (0, 2): c.tube([[-0.15, cy + 0.14 - i * 0.095, -0.17], [0, cy + 0.12 - i * 0.095, -0.238 + 0.01 * (i % 2)], [0.15, cy + 0.15 - i * 0.095, -0.17]], [(0.008, 0.005), (0.01, 0.006), (0.008, 0.005)], "#ddd6c0", "torso_noarm", seg=5, ref=(0, 1, 0), kind="skin", lo=0)
    for s in (1, -1):
        arm(c, s, (0.108, 0.094, 0.082), grime("#a3a5a1", 8 + s), 0.9, lo=40, seg=11, seed=s); paw(c, s, SK, 1.55, tris=200, claw=0.05, curl=0.8, seed=s + 2)
        trouser(c, s, (0.135, 0.1, 0.09), grime("#474d54", 4, y0=0.8), 0.8, seed=s + 5, lo=42, seg=11); shoe(c, s, "#3c3431", 1.4, top=0.2, tris=200, w=1.08, toe="#6f7576", laces="#a08a5a", lo=30)
        a = J[12 if s > 0 else 15]; c.sculpt(sub(ell(a + V([0, 0.0, 0.045]), (0.105, 0.12, 0.095)), rbox(a + V([0, 0, -0.045]), (0.2, 0.2, 0.09), 0.002), k=0.006), 90, lambda v: scr(v, "#3b444b", "#6a4a34"), (11, 12) if s > 0 else (14, 15), vox=0.02, rough=0.45, kind="metal", lo=14, crease=60)
        a = J[5 if s > 0 else 8]
        # tire shoulder guards with cut treads
        T = np.linspace(-0.6, 3.75, 10); ring = [a + V([s * 0.02, 0.02 + math.sin(t) * 0.12, math.cos(t) * 0.12]) for t in T]
        c.tube(ring, [(0.056, 0.034)] * 10, lambda v: tone("#3a3e40", 0.08, 10)(v), (2, 5 if s > 0 else 8), seg=6, ref=(1, 0, 0), rough=0.9, crease=50, lo=48, kind="leather")
        for t in T[1:-1:2]: c.box(a + V([s * 0.02, 0.02 + math.sin(t) * 0.152, math.cos(t) * 0.152]), [0.1, 0.02, 0.026], "#25282a", (2, 5 if s > 0 else 8), (-math.degrees(t) + 90, 0, 0), 0, lo=0, kind="leather")
    garment(c, [(hy + 0.03, 0.24, 0.19), (hy - 0.08, 0.246, 0.19), (hy - 0.15, 0.2, 0.15)], grime("#474d54", 4, y0=0.8), "torso", 16, 3, None, lo=0, tint=0, hemin=False)
    # road sign breastplate, bolted over a chain harness
    zc = 0.24; oc = [(math.sin(math.pi / 8 + i * math.pi / 4), math.cos(math.pi / 8 + i * math.pi / 4)) for i in range(8)]; R_ = 0.255; vs = [[0, cy + 0.02, zc + 0.034]]
    for r, z in ((0.45, 0.032), (0.84, 0.02), (0.87, 0.02), (0.98, 0.004), (1.0, -0.004), (0.98, -0.024)): vs += [[x * R_ * r, cy + 0.02 + y * R_ * r, zc + z - (0.02 if i == 2 and r > 0.8 else 0)] for i, (x, y) in enumerate(oc)]
    fs = [(0, 1 + (i + 1) % 8, 1 + i) for i in range(8)] + [t for k in range(5) for i in range(8) for t in ((1 + k * 8 + i, 1 + k * 8 + (i + 1) % 8, 9 + k * 8 + (i + 1) % 8), (1 + k * 8 + i, 9 + k * 8 + (i + 1) % 8, 9 + k * 8 + i))]
    n_ = np.cross(V(vs[fs[0][1]]) - V(vs[0]), V(vs[fs[0][2]]) - V(vs[0]))
    if n_[2] < 0: fs = [f[::-1] for f in fs]
    c.add(vs, fs, lambda v: np.where((np.arange(len(v)) < 17)[:, None], hexc("#c23a2c"), np.where((np.arange(len(v)) < 33)[:, None], hexc("#dcd8c8"), hexc("#8f6a4c"))) * (0.8 + 0.3 * vnoise(v, 11, 3))[:, None], "torso_noarm", crease=25, rough=0.45, metal=0.3, kind="metal", lo=0, wash=0.2); c.parts[-1]["keep"] = True
    c.low.append(lambda q: [q.lathe([(0.001, z + 0.016), (R_ * r_, z)], K, "torso_noarm", [0, cy + 0.02, zc + 0.03], (90, 22.5, 0), 8, wash=0, kind="metal", rough=0.45, crease=30) for r_, z, K in ((1.0, 0.0, "#dcd8c8"), (0.86, 0.012, "#b8372b"))])
    c.box([0, cy + 0.03, zc + 0.036], [0.27, 0.052, 0.01], lambda v: hexc("#e2decf") * (0.8 + 0.3 * vnoise(v, 14, 2))[:, None], "torso_noarm", (0, 0, 2), 0.002, kind="metal", lo=12)
    for x, y in ((0.17, 0.17), (-0.17, 0.17), (0.17, -0.13), (-0.17, -0.13)): c.lathe([(0.016, 0), (0.014, 0.008), (0.001, 0.012)], "#6f7678", "torso_noarm", [x, cy + 0.02 + y, zc + 0.012], (90, 0, 0), 6, metal=0.6, rough=0.35, lo=0, kind="metal")
    for s in (1, -1): sash(c, T0, [(s * 0.15, cy + 0.14), (s * 0.155, sy - 0.02), (s * 0.15, sy + 0.062)], 0.026, "#5b4630", lift=0.016, kind="leather", th=0.006); c.box(onto(c, T0, s * 0.155, sy - 0.05, 0.022), [0.07, 0.034, 0.01], "#8b9294", "torso_noarm", (-20, 0, 0), 0.004, metal=0.6, rough=0.35, lo=0, kind="metal")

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
    c.lathe([(0.001, 0.02), (0.05, 0.02), (0.054, 0.03), (0.09, 0.03), (0.094, 0.02), (0.125, 0.02), (0.13, 0.031), (0.165, 0.031), (0.17, 0.02), (0.2, 0.02), (0.212, 0.004), (0.2, -0.02), (0.001, -0.02)], lambda v: scr(v, "#a89f92", "#8a5f42", 0.74, 8), 9, m, (77 + 90, 0, 0), 14, rough=0.5, metal=0.4, crease=30, kind="metal", lo=0, wash=0.2); c.low.append(lambda q: [q.lathe(p_, k_, 9, m, (77 + 90, 0, 0), 9, rough=0.5, metal=0.3, crease=30, kind="metal", wash=0) for p_, k_ in (([(0.001, 0.024), (0.20, 0.022), (0.212, 0.0), (0.001, -0.02)], "#8f8778"), ([(0.001, 0.034), (0.10, 0.032)], "#b8ae9e"))])
    return fit(c, 4860)


@person
def gob():
    """The cook: jaw dropped on a throat full of acid"""
    c = Dead("gob", skel(1.7, sh=0.19, neck=0.14, lean=0.03)); J = c.J; SK = "#b9cbbb"; hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 1.18, gape=1.5, jaw=1.5, w=1.04, sad=0.6, nose=1.0, seed=8, spot="#7f8f4a", nk=0.9, gaunt=0.9, teeth=(7, 8), tris=940, lo=120, amt=0.4, tongue=False, scalp=("#4f5a4c", -0.03, [((0, 0.13, 0.03), (0.1, 0.08, 0.13)), ((0, -0.03, 0.09), (0.115, 0.14, 0.085))]))
    c.sculpt(ell(P(0, -0.128, 0.09), V([0.022, 0.012, 0.045]) * 1.18, (18, 0, 0)), 70, "#86404a", 4, vox=0.008, kind="flesh", rough=0.25, lo=0)
    mane(c, P, 1.18, "#4f5a4c", [ell((0, 0.024, -0.013), (0.0905, 0.1005, 0.107))], 200, 30, carve=[ell((0, 0.13, 0.03), (0.1, 0.08, 0.13)), ell((0, -0.03, 0.09), (0.115, 0.14, 0.085)), ell((0, -0.1, 0.0), (0.12, 0.07, 0.09))])
    locks(c, P, 1.18, "#4f5a4c", [(0.07, 0.0, -0.05, 0.12, 1), (-0.075, 0.01, -0.03, 0.14, 1), (0.02, -0.01, -0.09, 0.13, 1)], r=0.009)
    sac = U(ell([0, ny - 0.03, 0.12], [0.1, 0.09, 0.09]), ell([0, ny - 0.16, 0.2], [0.165, 0.155, 0.135]), ell([0.02, ny - 0.27, 0.215], [0.13, 0.11, 0.11]), k=0.06)
    sac = U(sac, ell([-0.1, ny - 0.2, 0.27], 0.05), ell([0.1, ny - 0.13, 0.28], 0.04), k=0.03); sac = disp(sac, lambda p: -0.0042 * vee(p[:, 1] * 74 + 1.6 * np.sin(p[:, 0] * 20)) * ss(ny - 0.17, ny - 0.05, p[:, 1])); sg = lambda v: ss(ny + 0.02, ny - 0.27, v[:, 1])

    def sc(v):
        g = sg(v); k = mix(pallor(SK, 4, "#8f9a4a", 0.3, 0)(v), "#76883a", ss(0.0, 0.22, g)); k = mix(k, "#6fb824", ss(0.2, 0.7, g)); c0 = V([0.01, ny - 0.22, 0.36]); k = mix(k, "#dcfa86", 0.85 * g * np.exp(-(np.linalg.norm((v - c0) * V([1, 0.8, 0.7]), axis=1) / 0.085) ** 2))
        return mix(k, "#5a6a2a", 0.55 * g * ss(0.26, 0.10, v[:, 2]))
    c.sculpt(sac, 880, sc, lambda v: (lambda a: c.w_near(v, (2, 3, 4)) * (1 - a) + c.weights(v, 2) * a)(ss(ny, ny - 0.2, v[:, 1])[:, None]), vox=0.0135, rough=0.2, emis=lambda v: 0.62 * sg(v) * ss(0.12, 0.30, v[:, 2]), kind="skin", lo=120, wash=0.25); c.parts[-1]["keep"] = True
    for x, l in ((0.02, 0.12), (-0.03, 0.17), (0.045, 0.08)): c.tube([P(x, -0.142, 0.098), P(x, -0.17, 0.099), P(x * 1.1, -0.17 - l * 0.5, 0.1), P(x, -0.17 - l, 0.1)], [0.004, 0.006, 0.0025, 0.0065], "#b8f04a", 4, seg=5, emis=0.6, kind="glass", rough=0.1, lo=0, wash=0)
    # double breasted kitchen jacket, eaten away round the sac
    rib_chest(c, SK, 0.155, 0.112, 130, 5)
    garment(c, [(ny + 0.008, 0.078, 0.074, 0.028), (sy + 0.045, 0.136, 0.088, 0.018), (sy + 0.002, 0.18, 0.112, 0.022), (sy - 0.08, 0.182, 0.132, 0.02), (cy - 0.02, 0.178, 0.134, 0.02), (hy + 0.13, 0.166, 0.128, 0.012), (hy + 0.03, 0.172, 0.13), (hy - 0.13, 0.19, 0.142)], grime("#dad8d0", 8, y0=1.1, stains=[([0.03, hy + 0.08, 0.13], 0.13, "#7f8c3a"), ([-0.12, hy - 0.02, 0.11], 0.09, "#6b2e2e")], seam=lambda v: (np.abs(v[:, 0] - 0.075) < 0.007) * (v[:, 2] > 0) * 0.8), "skirt0.5", 24, 13, folds(4, 0.009, cy, hy, 0.006, 8), holes=[(0, cy + 0.05, 0.085, 0.13), (-75, hy + 0.1, 0.05, 0.06), (150, cy, 0.05, 0.08)], rag=0.06, ragn=3.5, tint=0.9, lo=130, seed=8)
    B0 = settle(c, len(c.parts) - 1, 540)
    for x in (0.045, 0.108): studs(c, B0, x, [hy + 0.13, hy + 0.06, hy - 0.01], 0.009, "#3a3634")
    c.tube([V([math.sin(a) * 0.092, ny + 0.0 + 0.012 * math.cos(a), math.cos(a) * 0.086 + 0.03]) for a in np.linspace(0.9, 5.38, 12)], [(0.020, 0.013)] * 12, "#a8483a", (2, 3), seg=7, ref=(0, 1, 0), kind="cloth", lo=0, wash=0)
    for g, l in ((1, 0.09), (-1, 0.12)): c.tube([V([g * 0.080, ny - 0.004, 0.085]), V([g * 0.100, ny - 0.04, 0.115]), V([g * (0.100 + l * 0.2), ny - 0.04 - l, 0.125])], [(0.010, 0.008), (0.020, 0.006), (0.012, 0.004)], "#a8483a", "torso", seg=6, ref=(0, 0, 1), kind="cloth", lo=0, wash=0)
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
    P, h = face(c, SK, 1.16, gape=3.5, jaw=0.86, w=0.92, sad=1.6, nose=0.7, scalp=("#d2d1c2", -0.06, [((0, -0.05, 0.1), (0.073, 0.125, 0.09))]), seed=9, spot="#77708c", nk=0.72, gaunt=1.5, teeth=(7, 6), tris=1150, lo=150, eye=1.15, ears=0, tongue=False)
    c.sculpt(ell(P(0, -0.15, 0.063), V([0.017, 0.074, 0.013]) * 1.16), 60, lambda v: hexc("#8fea3a") * (0.5 + 0.7 * bump(v, P(0, -0.16, 0.075), (0.03, 0.05, 0.05)))[:, None], (3, 4), vox=0.01, emis=0.95, lo=14, wash=0, kind="flesh")
    for s in (1, -1):  # strings of cheek
        for i in range(4): y = -0.085 - i * 0.037; c.tube([P(s * 0.034, y, 0.066), P(s * 0.02, y - 0.012, 0.078), P(s * 0.006, y - 0.02 - 0.006 * i, 0.076)], [0.0045, 0.0026, 0.001], "#a5615f", (3, 4), seg=4, kind="flesh", lo=0, wash=0)
    HC = "#e2e1d2"
    mane(c, P, 1.16, HC, [ell((0, 0.034, -0.019), (0.0925, 0.0995, 0.1075)), mirror(cone((0.082, 0.02, -0.01), (0.094, -0.06, -0.01), 0.022, 0.014))], 330, 60, carve=[ell((0, -0.05, 0.1), (0.073, 0.125, 0.09))], comb=22, amp=0.0022, bind=4, vox=0.0095)
    curtain(c, P, 1.16, HC, 64, 296, 0.052, lambda a: 0.50 + 0.07 * math.sin(a * 3 + 1) + 0.05 * math.cos(a), r=(0.103, 0.116), flare=1.16, n=25, m=8, seed=9, lo=60, wave=1.4)
    for i, K in enumerate(([(0.006, 0.120, 0.030), (0.058, 0.092, 0.052), (0.090, 0.010, 0.050), (0.112, -0.16, 0.050), (0.104, -0.32, 0.066), (0.088, -0.47, 0.070)], [(-0.006, 0.120, 0.030), (-0.058, 0.092, 0.052), (-0.090, 0.010, 0.050), (-0.110, -0.18, 0.052), (-0.108, -0.36, 0.062), (-0.090, -0.54, 0.076)])): tress(c, [P(*q) for q in K], 0.026, 0.0095, HC, (3, 4), n=10, seg=6, out=(K[2][0], 0, 0.05), seed=i, tip=0.06)
    c.low.append(lambda q: [q.tube([P(x, 0.05, z), P(x * 1.15, -0.2, z * 1.2), P(x * 0.95, -0.48, z * 1.3)], [(0.022, 0.012), (0.026, 0.010), (0.004, 0.004)], HC, (3, 4), seg=3, cap=(False, False), ref=(x, 0, z), kind="hair", wash=0) for x, z in ((0.095, 0.045), (-0.095, 0.045))])
    rib_chest(c, SK, 0.142, 0.096, 200, 7, lo=0)
    gw = grime("#dcdfda", 9, y0=0.85, low="#5f5a50", stains=[([0.0, cy + 0.02, 0.1], 0.08, "#7a3436"), ([0.05, cy - 0.15, 0.1], 0.05, "#7a3436")])
    garment(c, [(sy - 0.035, 0.15, 0.098), (sy - 0.08, 0.15, 0.108), (cy - 0.02, 0.144, 0.108, 0.004), (hy + 0.13, 0.12, 0.092), (hy + 0.05, 0.13, 0.104), (hy - 0.08, 0.166, 0.142), (hy - 0.24, 0.2, 0.176), (hy - 0.42, 0.236, 0.21), (0.44, 0.258, 0.232), (0.36, 0.268, 0.242)], gw, "skirt0.8", 28, 17, folds(8, 0.017, hy + 0.06, 0.45, 0.003, 9), holes=[(35, hy - 0.3, 0.06, 0.12), (-80, hy - 0.16, 0.05, 0.08), (160, hy - 0.3, 0.07, 0.12)], rag=0.2, ragn=2.5, tint=0.8, lo=150, seed=9, top=True)
    B0 = settle(c, len(c.parts) - 1, 700)
    for i in range(9): a = -2.2 + i * 0.55; q = V([math.sin(a) * 0.148, sy - 0.03 - 0.012 * math.cos(a), math.cos(a) * 0.1]); c.tube([q, q + V([math.sin(a) * 0.026, 0.004, math.cos(a) * 0.026]), q + V([math.sin(a) * 0.02, -0.055 - 0.02 * (i % 2), math.cos(a) * 0.022])], [(0.026, 0.005), (0.04, 0.005), (0.006, 0.002)], grime("#d4d8d2", i), "torso", seg=4, ref=(math.sin(a), 0, math.cos(a)), tint=0.6, kind="cloth", lo=0)
    girdle(c, B0, hy + 0.10, -180, 180, 0.024, "#7b9aa6", 26, lift=0.007, kind="cloth", lo=0); c.low.append(lambda q: q.loft([([0, hy + 0.125, 0], 0.136, 0.107), ([0, hy + 0.075, 0], 0.142, 0.114)], "#7b9aa6", "torso", seg=8, cap=(False, False), wash=0, kind="cloth")); band(c, [onto(c, B0, 0.02, hy + 0.10, 0.016), V([0.045, hy - 0.02, 0.150]), V([0.050, hy - 0.16, 0.195]), V([0.075, hy - 0.30, 0.220])], [0.016, 0.022, 0.024, 0.026], "#7b9aa6", (0, 11), twist=30, n=8, cols=2, cut=0.02, curl=0.1)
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
    rib_chest(c, SK, 0.205, 0.135, 380, 8, lo=90, bone=0.008, slim=0.66)
    garment(c, [(cy + 0.12, 0.178, 0.126), (cy + 0.02, 0.196, 0.14), (cy - 0.08, 0.188, 0.138), (hy + 0.07, 0.15, 0.13), (hy - 0.06, 0.162, 0.135), (hy - 0.2, 0.178, 0.142), (hy - 0.32, 0.184, 0.142)], grime("#cfccc0", 11, y0=1.2, low="#5f6638"), "skirt0.6", 24, 12, folds(5, 0.011, cy, hy - 0.2, 0.006, 2), holes=[(20, cy - 0.02, 0.09, 0.1), (-60, hy + 0.02, 0.06, 0.07), (170, cy - 0.02, 0.1, 0.13), (90, hy - 0.05, 0.05, 0.08)], rag=0.2, ragn=2.5, tint=0.9, lo=110, seed=11, top=True)
    settle(c, len(c.parts) - 1, 430)
    shank(c, 1, SK, (0.066, 0.044, 0.048, 0.029), 260, 40, seed=9); a, k = J[14], J[15]
    c.sculpt(U(cone(a, a + (k - a) * 0.72, 0.07, 0.05), ell(a + (k - a) * 0.8, 0.05), k=0.02), 90, pallor(SK, 3), 14, vox=0.018, kind="skin", rough=0.6, lo=22); gash(c, a + (k - a) * 0.9, 0.05, 14, (0, -1, 0.3)); c.tube([a + (k - a) * 0.86, a + (k - a) * 1.04], [0.018, 0.014], "#e6e0c8", 14, seg=6, kind="skin", lo=6)
    for s in (1, -1):
        arm(c, s, (0.078, 0.064, 0.056), grime("#cfccc0", 12 + s, low="#5f6638"), -0.45, rag=0.08, flare=1.15, lo=22, seed=s, seg=9)
        limb(c, s, SK, (0.054, 0.039, 0.047, 0.03), 230, 40, seed=13 + s, to=0.2); paw(c, s, SK, 1.5, tris=290, claw=1.2, curl=0.7, seed=13 + s, nails="#3a3420", lo=30)
        e, w = J[6 if s > 0 else 9], J[7 if s > 0 else 10]  # bindweed round the arm
        c.tube([e + (w - e) * (0.08 + 0.1 * i) + V([math.sin(i * 1.7) * 0.05, 0, math.cos(i * 1.7) * 0.05]) * (1 - 0.04 * i) for i in range(9)], [0.006] * 9, "#5f7a34", 6 if s > 0 else 9, seg=4, lo=0, wash=0)
        for i in (1, 4, 7): q = e + (w - e) * (0.08 + 0.1 * i) + V([math.sin(i * 1.7), 0, math.cos(i * 1.7)]) * 0.055; c.tube([q, q + V([math.sin(i * 1.7) * 0.03, 0.02, math.cos(i * 1.7) * 0.03]), q + V([math.sin(i * 1.7) * 0.06, 0.0, math.cos(i * 1.7) * 0.06])], [(0.004, 0.003), (0.022, 0.003), (0.002, 0.002)], "#7f9a40", 6 if s > 0 else 9, seg=4, ref=(0, 1, 0), lo=0, wash=0)
    # turf, blades and mushrooms on its back
    c.sculpt(disp(ell([0, cy + 0.0, -0.085], [0.18, 0.24, 0.065]), lambda p: 0.014 * np.sin(p[:, 0] * 60) * np.sin(p[:, 1] * 50) + 0.006 * np.sin(p[:, 0] * 130 + p[:, 1] * 90)), 300, lambda v: mix(np.tile(hexc("#66752f"), (len(v), 1)), "#6b5a3a", 0.8 * ss(0.45, 0.8, vnoise(v, 10, 4))), "torso_noarm", vox=0.0165, kind="fur", lo=0); c.parts[-1]["dense"] = lambda v: np.zeros(len(v)); c.low.append(lambda q: q.loft([([0, cy + 0.22, -0.09], 0.05, 0.03), ([0, cy + 0.08, -0.1], 0.16, 0.06), ([0, cy - 0.1, -0.095], 0.16, 0.06), ([0, cy - 0.24, -0.085], 0.05, 0.03)], ms("#66752f", 1), "torso_noarm", seg=6, kind="fur", wash=0))
    rng = np.random.default_rng(3)
    for i in range(26):
        y = hy + 0.04 + rng.random() * (sy - hy); x = (rng.random() - 0.5) * 0.3; b = V([x, y, -0.105 - 0.03 * (1 - (x / 0.18) ** 2)]); d = V([(rng.random() - 0.5) * 0.12, 0.09 + rng.random() * 0.1, -0.11 - rng.random() * 0.12])
        c.tube([b, b + d * 0.55, b + d * V([1.2, 0.7, 1.1])], [(0.015, 0.004), (0.012, 0.0035), (0.002, 0.002)], ["#7a8f3c", "#a39c4c", "#5f7a34", "#b39752"][i % 4], "torso_noarm", seg=3, lo=6 if i % 4 == 0 else 0, wash=0, cap=(False, False))
    for i, (x, y) in enumerate(((0.09, 0.06), (0.125, 0.03), (0.1, 0.0), (-0.1, -0.1), (-0.075, -0.13))):
        q = V([x, cy + y, -0.135]); r = 0.028 - 0.004 * (i % 3); c.lathe([(0.008, 0), (0.008, 0.035), (r, 0.032), (r * 0.8, 0.048), (0.001, 0.056)], lambda v: hexc("#d9cba6") * (0.75 + 0.4 * vnoise(v, 60, 1))[:, None], "torso_noarm", q, (-80, 0, 0), 7, exact=True, lo=0, kind="skin", rough=0.5, crease=70)
    return fit(c, 4860)


@person
def echo():
    """The sound man: horns on his back still play what they heard last"""
    c = Dead("echo", skel(1.74, sh=0.178)); J = c.J; SK = "#c0cdc9"; hy, cy, sy, ny = J[0][1], J[2][1], J[5][1], J[3][1]
    P, h = face(c, SK, 1.18, gape=0.9, jaw=1.0, w=0.98, sad=1.2, nose=1.1, seed=11, spot="#80708a", nk=0.85, tris=840, lo=120, ears=0, scalp=("#3d3a3c", -0.03, [((0, -0.045, 0.1), (0.082, 0.125, 0.088))]))
    mane(c, P, 1.18, "#3d3a3c", [ell((0, 0.035, -0.018), (0.095, 0.104, 0.11)), ell((0.03, 0.1, 0.05), (0.05, 0.03, 0.045))], 230, 36, carve=[ell((0, -0.045, 0.1), (0.082, 0.125, 0.088)), ell((0, -0.1, 0.0), (0.12, 0.08, 0.1))])
    rib_chest(c, SK, 0.138, 0.098, 90, 9)
    garment(c, [(ny + 0.012, 0.07, 0.064), (sy + 0.045, 0.126, 0.08), (sy + 0.002, 0.17, 0.102), (sy - 0.08, 0.174, 0.124), (cy - 0.02, 0.17, 0.124), (hy + 0.13, 0.152, 0.114), (hy + 0.03, 0.158, 0.12), (hy - 0.15, 0.176, 0.134)], grime("#c3bfb2", 12, y0=1.1, stains=[([0.1, hy, 0.12], 0.07, "#5f3a34")], seam=lambda v: (np.abs(v[:, 0]) < 0.006) * (v[:, 2] > 0) * 0.8), "skirt0.55", 22, 13, folds(4, 0.009, cy, hy, 0.006, 11), holes=[(-50, hy + 0.12, 0.045, 0.06), (70, hy - 0.02, 0.05, 0.05)], rag=0.06, ragn=3.5, tint=0.9, lo=120, seed=12)
    B0 = settle(c, len(c.parts) - 1, 390)
    # gramophone horns on a back frame: fluted petals, brass outside, dark and lit within
    for s, tilt, r, y in ((1, 24, 0.23, 0.2), (-1, -34, 0.18, 0.28)):
        base = V([s * 0.09, cy + 0.02, -0.17]); M = (28, s * 26, -tilt); R = rotm(*M); a_, b_ = ("#c99648", "#8e5f34") if s > 0 else ("#a8604c", "#6d3a34")
        pr = [(0.02, 0.0), (0.024, 0.1), (0.036, 0.2), (0.07, 0.285), (r * 0.62, 0.345), (r * 0.86, 0.385), (r, 0.4), (r * 0.985, 0.392), (r * 0.8, 0.372), (r * 0.5, 0.315), (0.045, 0.24), (0.012, 0.2)]; n = len(pr); N = 16

        def hornc(v, base=base, R=R, a_=a_, b_=b_, n=n, N=N):
            i = np.arange(len(v)) // N; an = np.arange(len(v)) % N; k = np.where((i < 6)[:, None], hexc(a_), np.where((i < 8)[:, None], hexc("#e6c078"), hexc(b_))) * (0.90 + 0.14 * vnoise(v, 6, 4))[:, None]
            return k * np.where((an % 2 == 0)[:, None], 1.05, 0.70) * np.where((i >= 10)[:, None], 0.35, 1.0)
        c.lathe(pr, hornc, 2, base, M, N, exact=True, rough=0.35, metal=0.5, crease=60, kind="metal", lo=84, wash=0); p = c.parts[-1]; p["keep"] = True
        q = (p["v"] - base) @ R; an = np.arange(len(q)) % N; g = np.linalg.norm(q[:, [0, 2]], axis=1); fl = np.where(an % 2 == 0, 1.05, 0.95); w = ss(0.05, r, g); q[:, 0] *= 1 + (fl - 1) * w; q[:, 2] *= 1 + (fl - 1) * w; q[:, 1] += np.where(an % 2 == 0, 0.014, -0.008) * w; p["v"] = q @ R.T + base
        bulb(c, base + R @ V([0, 0.285, 0]), 0.047, "#8fea3a", 2, R @ V([0, 1, 0]), emis=0.8, lo=12)
        c.lathe([(0.03, 0.0), (0.034, 0.006), (0.034, 0.03), (0.024, 0.036)], "#5f6a6c", 2, base + R @ V([0, 0.06, 0]), M, 10, metal=0.6, rough=0.3, kind="metal", lo=0)
    wd = lambda v: hexc("#7d5c3c") * (0.72 + 0.35 * vnoise(v * V([1, 8, 1]), 9, 2) + 0.15 * vnoise(v, 40, 1))[:, None]
    c.box([0, cy - 0.06, -0.165], [0.24, 0.28, 0.09], wd, 2, bevel=0.012, kind="plain", lo=12)
    for y in (0.04, -0.16): c.box([0, cy + y, -0.166], [0.252, 0.022, 0.1], "#5a5f60", 2, bevel=0, metal=0.6, rough=0.4, lo=0, kind="metal")
    c.lathe([(0.001, 0.008), (0.07, 0.008), (0.074, 0.004), (0.074, 0)], lambda v: np.where((np.hypot(v[:, 0], v[:, 1] - cy + 0.06) < 0.028)[:, None], hexc("#a8483a"), hexc("#1f2224")), 2, [0, cy - 0.06, -0.212], (-90, 0, 0), 12, rough=0.25, lo=0, wash=0); c.lathe([(0.001, 0.0095), (0.024, 0.0095), (0.026, 0.008)], "#b04a3a", 2, [0, cy - 0.06, -0.213], (-90, 0, 0), 10, lo=0, wash=0)
    # radio on the chest
    m = V([0.0, cy - 0.06, 0.168]); c.box(m, [0.25, 0.155, 0.075], lambda v: hexc("#8fa199") * (0.78 + 0.35 * vnoise(v, 14, 3))[:, None], "torso_noarm", (-4, 0, 0), 0.014, rough=0.45, lo=12); c.box(m + V([0, 0, 0.034]), [0.225, 0.13, 0.012], "#5b4a3a", "torso_noarm", (-4, 0, 0), 0.004, lo=0)
    c.lathe([(0.001, 0.004), (0.045, 0.006), (0.05, 0.014), (0.055, 0.014), (0.058, 0.0)], lambda v: np.where((np.sin(np.linalg.norm(v - m - V([-0.055, 0, 0.045]), axis=1) * 420) > 0)[:, None], hexc("#23282a"), hexc("#4c5658")), "torso_noarm", m + V([-0.055, 0, 0.04]), (86, 0, 0), 14, lo=10, wash=0)
    c.box(m + V([0.058, 0.028, 0.041]), [0.085, 0.034, 0.008], "#a6ee48", "torso_noarm", (-4, 0, 0), 0.0, emis=0.7, lo=12, wash=0); c.box(m + V([0.07, 0.028, 0.046]), [0.004, 0.034, 0.004], "#a8302a", "torso_noarm", (-4, 0, 0), 0.0, lo=0, wash=0)
    for x in (0.036, 0.062, 0.088): c.lathe([(0.001, 0.02), (0.01, 0.018), (0.013, 0)], "#d9c68a", "torso_noarm", m + V([x, -0.03, 0.04]), (86, 0, 0), 8, metal=0.4, rough=0.3, lo=0, wash=0)
    c.tube([m + V([0.1, 0.07, 0]), m + V([0.15, 0.2, 0.02]), m + V([0.13, 0.33, 0.05])], [0.004, 0.003, 0.002], "#b9c0c0", "torso_noarm", seg=4, metal=0.7, rough=0.3, lo=0)
    for s in (1, -1): sash(c, B0, [(s * 0.1, cy + 0.02), (s * 0.108, sy - 0.02), (s * 0.1, sy + 0.050)], 0.018, "#5e4a34", lift=0.013, kind="leather"); sash(c, B0, [(s * 0.1, sy + 0.050), (s * 0.1, sy - 0.03), (s * 0.095, cy + 0.02)], 0.018, "#5e4a34", back=True, lift=0.01, kind="leather")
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
    weave = lambda col, sd=0: (lambda v: mix(np.tile(hexc(col), (len(v), 1)), hexc(col) * V([0.70, 0.62, 0.56]), 0.6 * ss(0.5, 0.95, vnoise(v, 5, sd + 3))) * (0.94 + 0.10 * vnoise(v, 9, sd))[:, None])
    # stitched sackcloth hood with a hanging point, sockets cut out
    hd = U(ell(P(0, 0.0, 0), [0.112, 0.133, 0.122]), cone(P(0, 0.09, -0.03), P(0.03, 0.2, -0.1), 0.062, 0.022), cone(P(0.03, 0.2, -0.1), P(0.05, 0.17, -0.17), 0.022, 0.012), cone(P(0, -0.08, -0.01), P(0, -0.17, -0.02), 0.088, 0.105), ell(P(0, -0.03, 0.1), (0.022, 0.03, 0.03)), k=0.04)
    hd = disp(hd, lambda p: (lambda y_, r_, t_: -0.0055 * vee(t_ * 9) * np.exp(-((y_ + 0.122) / 0.045) ** 2) * ss(0.02, 0.06, r_) - 0.0042 * vee(y_ * 58 + 1.4 * np.sin(t_ * 2)) * ss(-0.075, -0.10, y_) - 0.0045 * vee(t_ * 6 + y_ * 20) * ss(0.05, 0.11, y_) * ss(0.015, 0.05, r_))(p[:, 1] - h[1], np.hypot(p[:, 0], p[:, 2] - h[2]), np.arctan2(p[:, 0], p[:, 2] - h[2])))
    hd = sub(hd, *[ell(P(s * 0.044, 0.018 + 0.004 * s, 0.112), [0.0255, 0.021, 0.03]) for s in (1, -1)], k=0.006)

    def hc(v):
        cc = weave(SACK, 2)(v); q = v - h
        for s in (1, -1): d = np.linalg.norm((q - V([s * 0.044, 0.018 + 0.004 * s, 0.112])) / V([0.0255, 0.021, 0.03]), axis=1); t = ss(1.3, 1.06, d)[:, None]; cc = cc * (1 - t) + hexc("#17110f") * t
        cc = mix(cc, "#5a3230", 0.6 * bump(q, (0.0, -0.082, 0.1), (0.045, 0.022, 0.06)))
        return cc * (1 - 0.45 * (np.abs(q[:, 0] - 0.006) < 0.004) * (q[:, 1] > 0.045))[:, None]
    c.sculpt(hd, 900, hc, (3, 4), vox=0.0095, rough=0.95, kind="cloth", lo=140, wash=0.7); c.parts[-1]["keep"] = True; H0 = len(c.parts) - 1; on = lambda x, yy, l=0.003: onto(c, H0, x, h[1] + yy, l)
    for s in (1, -1): eyeball(c, P(s * 0.044, 0.018 + 0.004 * s, 0.0935), np.eye(3), 0.0165, GLOW, look=0.70); c.low.append(lambda q, s=s: q.tube([P(s * 0.046, 0.02, 0.1), P(s * 0.046, 0.02, 0.124)], [0.015, 0.011], GLOW, 4, seg=4, cap=(False, True), emis=0.95, wash=0))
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
    sk = disp(sk, lambda p: -0.0065 * vee(p[:, 1] * 30 + 1.8 * np.sin(p[:, 0] * 14) + p[:, 0] * 10) * ss(y + 0.26, y + 0.1, p[:, 1]) * 0.7 - 0.0085 * 0.7 * vee(np.arctan2(p[:, 0], p[:, 2] + 0.17) * 7) * ss(y + 0.15, y + 0.3, p[:, 1]) * ss(0.025, 0.07, np.hypot(p[:, 0], p[:, 2] + 0.17)))
    patch = lambda v: (np.abs(v[:, 0] - 0.06) < 0.065) & (np.abs(v[:, 1] - y - 0.09) < 0.055) & (v[:, 2] < -0.3)
    c.sculpt(sk, 900, weave(SACK, 5), 2, vox=0.0165, rough=0.95, kind="cloth", lo=150, wash=0.8); S0 = settle(c, len(c.parts) - 1, 700); sewn(c, S0, 0.07, y + 0.09, 0.062, 0.052, "#7b6f86", 2, True, 8); sewn(c, S0, -0.10, y - 0.06, 0.046, 0.050, "#8f6a4c", 2, True, -14)
    c.tube([V([0.012 + math.sin(a) * 0.062, y + 0.315, -0.172 + math.cos(a) * 0.056]) for a in np.linspace(0, 6.283, 11)], [0.011] * 11, "#7a5a3c", 2, seg=5, cap=(False, False), kind="knit", lo=0)
    c.tube([[0.02, y + 0.31, -0.13], [0.05, y + 0.26, -0.02], onto(c, B0, 0.08, y + 0.1, 0.02), onto(c, B0, 0.05, y + 0.03, 0.026), onto(c, B0, 0.01, y - 0.05, 0.026), onto(c, B0, -0.03, y - 0.12, 0.024)], [0.013] * 6, tone("#7a5a3c", 0.3, 60), 2, seg=5, kind="knit", lo=16)
    # an arm that has worked its way out
    a, b = V([-0.12, y + 0.06, -0.4]), V([-0.2, y + 0.2, -0.47]); F_ = [cone(a, b, 0.034, 0.024), ell(b + V([-0.012, 0.03, -0.006]), (0.028, 0.034, 0.018))] + [cone(b + V([-0.032 + i * 0.015, 0.05, -0.008]), b + V([-0.05 + i * 0.022, 0.1 - 0.01 * abs(i - 1.5), -0.02 + 0.012 * (i % 2)]), 0.0085, 0.0065) for i in range(4)]
    c.sculpt(U(*F_, k=0.012), 200, pallor(SK, 8), 2, vox=0.0085, kind="skin", rough=0.6, lo=22); gash(c, onto(c, S0, 0.09, y - 0.1, -0.012, True), 0.05, 2, (0.3, 0, -1), glow=True, lo=0)
    for s in (1, -1):
        arm(c, s, (0.07, 0.058, 0.054), grime("#cfccc3", 16 + s), 0.55, rag=0.03, flare=1.15, tint=0.95, lo=34, seed=s + 5, seg=10); limb(c, s, SK, (0.045, 0.034, 0.04, 0.025), 120, 30, seed=15 + s, to=0.7); paw(c, s, SK, 1.16, tris=190, claw=0.7, curl=0.7, seed=15 + s); shank(c, s, SK, (0.055, 0.042, 0.045, 0.028), 190, 34, top=0.7, seed=16 + s)
        o = 7 if s > 0 else 10; w, e = J[o], J[o - 1]; d = (w - e) / np.linalg.norm(w - e)
        for i in range(3):  # long needles held between the fingers
            a = w + d * 0.1 + V([0, 0, 0.03 - i * 0.03]); b = a + d * (0.28 - 0.03 * i) + V([s * 0.02 * (i - 1), 0, 0.05 * (1 - i)]); c.tube([a - d * 0.02, a, b], [0.004, 0.008, 0.0016], "#e6ece8", o, seg=3, metal=0.8, rough=0.2, emis=0.1, kind="metal", lo=8, wash=0)
        if s > 0: c.tube([w + d * 0.36, w + d * 0.25 + V([0.05, -0.05, 0.09]), w + V([0.0, -0.1, 0.12]), [0.1, hy - 0.05, 0.19]], [0.0045] * 4, "#c23c3c", (7, 0), seg=4, lo=0, wash=0)
        else: c.sculpt(ell(w - d * 0.04 + V([-0.02, 0.0, 0.03]), (0.03, 0.028, 0.03)), 50, "#a83a3a", 9, vox=0.012, kind="cloth", lo=0)
    return fit(c, 4850)


LO = dict(drifter_a=860, drifter_b=880, drifter_c=890, skitter=880, listener=930, blister=930, slab=940, gob=920, crier=920, low=900, echo=940, mender=940)
