"""Sculpting helpers for the Deadbell cast.

Coordinates are the game's own: X = character's left, Y up, +Z forward, meters.
Organic shapes are signed distance fields polygonized with surface nets and reduced with
Blender's decimate modifier. Clothing is lofted from rings so hems and folds stay clean.
"""
import json, math, os, struct
import numpy as np
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BONES = ["hips", "spine", "chest", "neck", "head", "armL", "foreL", "handL", "armR", "foreR", "handR",
         "thighL", "shinL", "footL", "thighR", "shinR", "footR"]
B = {n: i for i, n in enumerate(BONES)}
CHILD = {0: 1, 1: 2, 2: 3, 3: 4, 5: 6, 6: 7, 8: 9, 9: 10, 11: 12, 12: 13, 14: 15, 15: 16}
V = np.array


# ------------------------------------------------------------------ color
def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def vnoise(p, f=6.0, seed=0):
    """cheap smooth value noise in [0,1]"""
    q = np.asarray(p) * f + seed * 17.13
    i = np.floor(q).astype(np.int64)
    t = q - i
    t = t * t * (3 - 2 * t)

    def h(a):
        n = (a[:, 0] * 374761393 + a[:, 1] * 668265263 + a[:, 2] * 2147483647) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) * (t[:, 2] if dz else 1 - t[:, 2])
                r = r + w * h(i + np.array([dx, dy, dz]))
    return r


def ss(a, b, x):
    t = np.clip((x - a) / ((b - a) or 1e-6), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ distance fields
def cone(a, b, ra, rb):
    a, b = V(a, float), V(b, float)

    def f(p):
        ba = b - a
        h = np.clip(((p - a) @ ba) / max(1e-9, ba @ ba), 0, 1)
        return np.linalg.norm(p - a - h[:, None] * ba, axis=1) - (ra + (rb - ra) * h)
    f.box = (np.minimum(a - ra, b - rb), np.maximum(a + ra, b + rb))
    return f


def rotm(rx=0, ry=0, rz=0):
    rx, ry, rz = (math.radians(a) for a in (rx, ry, rz))
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    X = V([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Y = V([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = V([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Y @ X @ Z


def ell(c, r, rot=(0, 0, 0)):
    c, r = V(c, float), V(r if hasattr(r, "__len__") else (r, r, r), float)
    M = rotm(*rot)

    def f(p):
        q = (p - c) @ M
        k0 = np.linalg.norm(q / r, axis=1)
        k1 = np.linalg.norm(q / (r * r), axis=1)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
    m = r.max()
    f.box = (c - m, c + m)
    return f


def rbox(c, h, rad=0.01, rot=(0, 0, 0)):
    c, h = V(c, float), V(h, float)
    M = rotm(*rot)

    def f(p):
        q = np.abs((p - c) @ M) - (h - rad)
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0) - rad
    m = np.linalg.norm(h)
    f.box = (c - m, c + m)
    return f


def U(*fs, k=0.03):
    def f(p):
        d = fs[0](p)
        for g in fs[1:]:
            e = g(p)
            h = np.clip(0.5 + 0.5 * (d - e) / k, 0, 1)
            d = d + (e - d) * h - k * h * (1 - h)
        return d
    f.box = (np.min([g.box[0] for g in fs], axis=0), np.max([g.box[1] for g in fs], axis=0))
    return f


def sub(a, *cuts, k=0.015):
    def f(p):
        d = a(p)
        for g in cuts:
            e = -g(p)
            h = np.clip(0.5 - 0.5 * (d - e) / k, 0, 1)
            d = d + (e - d) * h + k * h * (1 - h)
        return d
    f.box = a.box
    return f


def disp(a, fn):
    def f(p):
        return a(p) + fn(p)
    f.box = a.box
    return f


def mirror(f):
    """field for +X geometry, repeated on -X"""
    def g(p):
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        return f(q)
    lo, hi = f.box
    m = max(abs(lo[0]), abs(hi[0]))
    g.box = (V([-m, lo[1], lo[2]]), V([m, hi[1], hi[2]]))
    return g


def nets(f, vox):
    lo, hi = f.box[0] - vox * 2.5, f.box[1] + vox * 2.5
    n = np.ceil((hi - lo) / vox).astype(int) + 1
    ax = [lo[i] + vox * np.arange(n[i]) for i in range(3)]
    G = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
    D = np.concatenate([f(G[i:i + 200000]) for i in range(0, len(G), 200000)]).reshape(n)
    S = D < 0
    c = [S[a:n[0] - 1 + a, b:n[1] - 1 + b, d:n[2] - 1 + d] for a in (0, 1) for b in (0, 1) for d in (0, 1)]
    cnt = sum(x.astype(int) for x in c)
    act = (cnt > 0) & (cnt < 8)
    idx = -np.ones(act.shape, int)
    cells = np.argwhere(act)
    idx[act] = np.arange(len(cells))
    P = np.zeros((len(cells), 3)); W = np.zeros(len(cells))
    cor = [(a, b, d) for a in (0, 1) for b in (0, 1) for d in (0, 1)]
    for a in cor:
        for ax_ in range(3):
            if a[ax_]:
                continue
            b = list(a); b[ax_] = 1
            va = D[tuple((cells + a).T)]; vb = D[tuple((cells + b).T)]
            m = (va < 0) != (vb < 0)
            t = np.where(m, va / np.where(m, va - vb, 1), 0)
            q = np.tile(np.array(a, float), (len(cells), 1)); q[:, ax_] = t
            P[m] += q[m]; W[m] += 1
    verts = lo + (cells + P / W[:, None]) * vox
    faces = []
    for ax_ in range(3):
        o1, o2 = [(1, 2), (2, 0), (0, 1)][ax_]
        sl = [slice(0, n[0] - 1), slice(0, n[1] - 1), slice(0, n[2] - 1)]
        A = S[tuple(sl)]
        s2 = list(sl); s2[ax_] = slice(1, n[ax_])
        C = S[tuple(s2)]
        for flip, m in ((False, A & ~C), (True, ~A & C)):
            e = np.argwhere(m)
            e = e[(e[:, o1] > 0) & (e[:, o2] > 0)]
            u, v = np.zeros(3, int), np.zeros(3, int)
            u[o1] = 1; v[o2] = 1
            q = np.stack([idx[tuple((e - u - v).T)], idx[tuple((e - v).T)], idx[tuple(e.T)], idx[tuple((e - u).T)]], 1)
            q = q[(q >= 0).all(1)]
            faces.append(q[:, ::-1] if flip else q)
    return verts, np.concatenate(faces)


def bl_mesh(v, f):
    me = bpy.data.meshes.new("m")
    me.from_pydata([tuple(x) for x in v], [], [tuple(int(i) for i in q) for q in f])
    me.update()
    return me


def reduce_mesh(v, f, tris, smooth=1):
    me = bl_mesh(v, f)
    o = bpy.data.objects.new("o", me)
    bpy.context.scene.collection.objects.link(o)
    if smooth:
        m = o.modifiers.new("s", "SMOOTH"); m.iterations = smooth; m.factor = 0.4
    cur = sum(len(q) - 2 for q in f)
    if tris and cur > tris:
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / cur; m.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg).to_mesh()
    e.calc_loop_triangles()
    vv = np.array([x.co[:] for x in e.vertices])
    ff = np.array([t.vertices[:] for t in e.loop_triangles])
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    return vv, ff


# ------------------------------------------------------------------ character
# what a part is made of: src/render/crowd.ts gives each its own weave, grain or shine
KIND = dict(plain=0, skin=1, cloth=2, knit=3, leather=4, hair=5, metal=6, fur=7, flesh=8, glass=9, veil=10, eye=11, strand=12)


class Char:
    fine_ = 1     # 2 while the finer mesh is built: round things get twice the sides
    def __init__(self, name, joints):
        self.name = name
        self.J = np.array(joints, float)
        self.parts = []  # v, f, col(N,3), mat(N,4), W(N,17), crease angle

    # -- weights
    def seg(self, b):
        a = self.J[b]
        if b in CHILD:
            return a, self.J[CHILD[b]]
        if b == 4:
            return a, a + V([0, 0.2, 0.0])
        if b in (7, 10):
            p = self.J[b - 1]
            return a, a + (a - p) / max(1e-6, np.linalg.norm(a - p)) * 0.12
        return a, a + V([0, -0.03, 0.14])

    def w_near(self, v, bones, p=5):
        W = np.zeros((len(v), 17))
        for b in bones:
            a, e = self.seg(b)
            ba = e - a
            h = np.clip(((v - a) @ ba) / (ba @ ba), 0, 1)
            d = np.linalg.norm(v - a - h[:, None] * ba, axis=1)
            W[:, b] = 1 / (d + 0.012) ** p
        return W / W.sum(1, keepdims=True)

    def w_torso(self, v, skirt=0.0, arms=True):
        J = self.J
        ys = [J[0][1], (J[1][1] + J[0][1]) / 2 + 0.05, (J[2][1] * 0.6 + J[1][1] * 0.4) + 0.05, J[3][1] - 0.02, J[4][1]]
        W = np.zeros((len(v), 17))
        y = v[:, 1]
        for i in range(5):
            w = np.ones(len(v))
            if i > 0: w = np.minimum(w, ss(ys[i - 1], ys[i], y))
            if i < 4: w = np.minimum(w, 1 - ss(ys[i], ys[i + 1], y))
            W[:, i] = w
        if arms:
            for s, b in ((1, 5), (-1, 8)):
                x = v[:, 0] * s
                k = 0.45 * ss(abs(J[b][0]) - 0.03, abs(J[b][0]) + 0.08, x) * ss(J[b][1] - 0.22, J[b][1] - 0.05, y)
                W *= (1 - k)[:, None]
                W[:, b] += k
        if skirt > 0:
            hy = J[11][1]
            k = min(0.96, skirt * 1.24) * ss(hy + 0.055, hy - 0.13, y)  # the cloth over a thigh goes with the thigh, or the knee comes through it
            l = ss(-0.10, 0.10, v[:, 0])
            W *= (1 - k)[:, None]
            W[:, 11] += k * l; W[:, 14] += k * (1 - l)
        return W / W.sum(1, keepdims=True)

    def weights(self, v, bind):
        if callable(bind):
            return bind(v)
        if isinstance(bind, int):
            W = np.zeros((len(v), 17)); W[:, bind] = 1
            return W
        if isinstance(bind, str):
            if bind == "torso": return self.w_torso(v)
            if bind == "torso_noarm": return self.w_torso(v, arms=False)
            if bind.startswith("skirt"): return self.w_torso(v, float(bind[5:] or 0.7))
            if bind == "armL": return self.w_near(v, (2, 5, 6, 7)) if False else self.w_near(v, (5, 6, 7))
            if bind == "armR": return self.w_near(v, (8, 9, 10))
            if bind == "legL": return self.w_near(v, (11, 12, 13))
            if bind == "legR": return self.w_near(v, (14, 15, 16))
            return self.weights(v, B[bind])
        return self.w_near(v, bind)

    # -- parts
    def add(self, v, f, col, bind, rough=0.85, metal=0.0, emis=0.0, tint=0.0, crease=50, kind="plain"):
        v = np.asarray(v, float); f = np.asarray(f, int)
        n = len(v)
        c = col(v) if callable(col) else np.tile(col if not isinstance(col, str) else hexc(col), (n, 1))
        def ch(x): return np.broadcast_to(np.asarray(x(v) if callable(x) else x, float), (n,))
        m = np.stack([ch(rough), ch(metal), ch(emis), ch(tint), ch(KIND[kind] / 255)], 1)  # the last one tells the shader what it is made of
        self.parts.append(dict(v=v, f=f, c=np.clip(c, 0, 1), m=m, W=self.weights(v, bind), cr=crease))
        return self

    def blob(self, f, tris, col, bind, vox=0.016, smooth=1, **kw):
        v, q = nets(f, vox)
        v, t = reduce_mesh(v, q, tris, smooth)
        return self.add(v, t, col, bind, **kw)

    def loft(self, rings, col, bind, seg=14, fold=None, cap=(True, True), hem=None, power=2.0, arc=None, **kw):
        """rings: (center, rx, rz[, tiltdeg about X[, tilt about Z]]) with horizontal ring planes,
        or dicts with explicit frame. fold(theta, t) scales the radius. hem = depth of inner turn-up at the last ring."""
        n = len(rings)
        T = np.linspace(0, 2 * math.pi, seg, endpoint=False) if arc is None else np.linspace(arc[0], arc[1], seg)
        vs, R = [], []
        for i, r in enumerate(rings):
            c, rx, rz = V(r[0], float), r[1], r[2]
            M = rotm(r[3] if len(r) > 3 else 0, 0, r[4] if len(r) > 4 else 0)
            s, co = np.sin(T), np.cos(T)
            if power != 2:
                s = np.sign(s) * np.abs(s) ** (2 / power); co = np.sign(co) * np.abs(co) ** (2 / power)
            k = np.ones(seg) if fold is None else np.array([fold(t, i / (n - 1)) for t in T])
            loc = np.stack([s * rx * k, np.zeros(seg), co * rz * k], 1)
            R.append(loc @ M.T + c)
        if hem:
            c = V(rings[-1][0], float)
            up = c - V(rings[-2][0], float); up = -up / np.linalg.norm(up)
            R.append(c + (R[-1] - c) * 0.94 + up * 0.004)
            R.append(c + (R[-2] - c) * 0.86 + up * hem)
        vs = np.concatenate(R)
        F = []
        m = len(R)
        rng = seg if arc is None else seg - 1
        for i in range(m - 1):
            for j in range(rng):
                a, b = i * seg + j, i * seg + (j + 1) % seg
                F.append((a, a + seg, b + seg)); F.append((a, b + seg, b))
        for end, k in ((0, 0), (1, m - 1)):
            if cap[end] and arc is None:
                ci = len(vs)
                vs = np.vstack([vs, R[k].mean(0)])
                for j in range(seg):
                    a, b = k * seg + j, k * seg + (j + 1) % seg
                    F.append((ci, a, b) if end == 0 else (ci, b, a))
        F = np.array(F)
        # orientation: rings run along decreasing or increasing height, so make sure faces look outward
        ctr = np.array([r.mean(0) for r in R])
        fc = vs[F].mean(1)
        nrm = np.cross(vs[F[:, 1]] - vs[F[:, 0]], vs[F[:, 2]] - vs[F[:, 0]])
        near = ctr[np.argmin(((fc[:, None] - ctr[None]) ** 2).sum(2), 1)]
        if ((fc - near) * nrm).sum() < 0:
            F = F[:, ::-1]
        if hem:
            lin = m - 2
            colf = col
            nn = seg * lin

            def col2(v, colf=colf, nn=nn):
                c = colf(v) if callable(colf) else np.tile(hexc(colf) if isinstance(colf, str) else colf, (len(v), 1))
                c = c.copy(); c[nn:] *= 0.45
                return c
            col = col2
        return self.add(vs, F, col, bind, **kw)

    def tube(self, pts, radii, col, bind, seg=8, flat=1.0, fold=None, cap=(True, True), ref=(0, 0, 1), hem=None, **kw):
        """tube along a path, cross sections square to it. radii may be numbers or (side, front) pairs"""
        pts = [V(p, float) for p in pts]
        n = len(pts)
        R = []
        T = np.linspace(0, 2 * math.pi, seg, endpoint=False)
        for i in range(n):
            d = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
            d = d / np.linalg.norm(d)
            r = V(ref, float)
            z = r - d * (r @ d)
            if np.linalg.norm(z) < 1e-3: z = V([1, 0, 0]) - d * d[0]
            z /= np.linalg.norm(z)
            x = np.cross(z, d)
            ra = radii[i] if i < len(radii) else radii[-1]
            rx, rz = ra if hasattr(ra, "__len__") else (ra, ra * flat)
            k = np.ones(seg) if fold is None else np.array([fold(t, i / (n - 1)) for t in T])
            R.append(pts[i] + (np.sin(T) * rx * k)[:, None] * x + (np.cos(T) * rz * k)[:, None] * z)
        if hem:
            d = pts[-1] - pts[-2]; d /= np.linalg.norm(d)
            R.append(pts[-1] + (R[-1] - pts[-1]) * 0.75 - d * hem)
        vs = np.concatenate(R)
        F = []
        m = len(R)
        for i in range(m - 1):
            for j in range(seg):
                a, b = i * seg + j, i * seg + (j + 1) % seg
                F.append((a, a + seg, b + seg)); F.append((a, b + seg, b))
        for end, k in ((0, 0), (1, m - 1)):
            if cap[end]:
                ci = len(vs)
                vs = np.vstack([vs, R[k].mean(0)])
                for j in range(seg):
                    a, b = k * seg + j, k * seg + (j + 1) % seg
                    F.append((ci, a, b) if end == 0 else (ci, b, a))
        F = np.array(F)
        fc = vs[F[:seg * 2]].mean(1)
        nrm = np.cross(vs[F[:seg * 2, 1]] - vs[F[:seg * 2, 0]], vs[F[:seg * 2, 2]] - vs[F[:seg * 2, 0]])
        if ((fc - (pts[0] + pts[1]) / 2) * nrm).sum() < 0:
            F = F[:, ::-1]
        return self.add(vs, F, col, bind, **kw)

    def box(self, c, size, col, bind, rot=(0, 0, 0), bevel=0.008, **kw):
        """beveled box"""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if bevel:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * 0.45), segments=1, affect="EDGES", profile=0.5)
        return self._bm(bm, c, rot, col, bind, **kw)

    def _bm(self, bm, c, rot, col, bind, **kw):
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.normal_update()
        bm.verts.index_update()
        v = np.array([x.co[:] for x in bm.verts]); f = np.array([[l.index for l in q.verts] for q in bm.faces])
        bm.free()
        v = v @ rotm(*rot).T + V(c, float)
        kw.setdefault("crease", 35)
        return self.add(v, f, col, bind, **kw)

    def lathe(self, prof, col, bind, c=(0, 0, 0), rot=(0, 0, 0), seg=12, **kw):
        """profile of (radius, height) pairs turned about Y"""
        if getattr(self, "slim", 1.0) < 1 and self.fine_ > 1: seg = max(seg * 2, 14); crease = kw.get("crease", 0); kw["crease"] = max(35, min(crease or 45, 50))
        T = np.linspace(0, 2 * math.pi, seg, endpoint=False)
        vs = np.concatenate([np.stack([np.sin(T) * r, np.full(seg, y), np.cos(T) * r], 1) for r, y in prof])
        F = []
        for i in range(len(prof) - 1):
            for j in range(seg):
                a, b = i * seg + j, i * seg + (j + 1) % seg
                F.append((a, b, b + seg)); F.append((a, b + seg, a + seg))
        F = np.array(F)
        A = np.linalg.norm(np.cross(vs[F[:, 1]] - vs[F[:, 0]], vs[F[:, 2]] - vs[F[:, 0]]), axis=1)
        F = F[A > 1e-9]
        if prof[-1][1] < prof[0][1]:
            F = F[:, ::-1]
        vs = vs @ rotm(*rot).T + V(c, float)
        return self.add(vs, F, col, bind, **kw)

    def bell(self, c, r, bind, col="#c98a3a", rot=(0, 0, 0), seg=10, broken=False):
        def shade(v):
            return hexc(col) * (0.8 + 0.35 * vnoise(v, 30, 3))[:, None]
        p = [(0.001, 1.25), (0.16, 1.22), (0.18, 1.05), (0.45, 0.95), (0.6, 0.6), (0.68, 0.25), (0.95, 0.0), (0.86, -0.02), (0.6, 0.2), (0.5, 0.55), (0.001, 0.8)]
        self.lathe([(a * r, b * r) for a, b in p], shade, bind, c, rot, seg, rough=0.35, metal=0.75, crease=60, kind="metal")
        if not broken:
            d = rotm(*rot) @ V([0, 0.02 * r, 0])
            self.blob(ell(V(c) + d, r * 0.2), 24, "#4a3a2a", bind, vox=r * 0.12, rough=0.5, metal=0.6)
        return self

    def lighter(self, target, keep=()):
        """a cheaper copy for crowds: small trim goes, big shapes are collapsed"""
        total = 0; ps = []
        for p in self.parts:
            ext = p["v"].max(0) - p["v"].min(0)
            glow = p["m"][:, 2].max() > 0.3
            brow = p.get("fine") and abs(p["m"][0, 4] * 255 - KIND["hair"]) < 0.5     # brows and lashes: a face is nothing without them
            if np.sort(ext)[1] < (0.006 if brow else 0.03) and not glow: continue
            ps.append(p); total += len(p["f"])
        out = Char(self.name + "_lo", self.J)
        for p in ps:
            n = len(p["f"])
            glow = p["m"][:, 2].max() > 0.3
            two = np.abs(p["c"][p["f"][:, 0]] - p["c"][p["f"][:, 1]]).max() > 0.22 and abs(p["m"][0, 4] * 255 - KIND["strand"]) > 0.5     # bands and edges in two colors smear when the mesh is thinned
            want = int(max(8, n * target / total * (0.8 if n > 60 else 1.6) * (1.9 if two and n > 60 else 1))); want = n if two and n < 1100 else want
            if want >= n or n < 14 or (n < 70 and p["cr"] <= 22):
                q = dict(p)
            else:
                v, f = reduce_mesh(p["v"], p["f"], want, 0)
                if len(f) < 4: q = dict(p)
                else:
                    near = np.array([np.argmin(((p["v"] - x) ** 2).sum(1)) for x in v])
                    q = dict(v=v, f=f, c=p["c"][near], m=p["m"][near], W=p["W"][near], cr=max(p["cr"], 65))
            if abs(q["m"][0, 4] * 255 - KIND["strand"]) < 0.5: q["m"] = q["m"].copy(); q["m"][:, 0] = 0.55; q["m"][:, 1] = 0; q["m"][:, 4] = KIND["hair"] / 255     # thinned, it has no even columns left to comb
            out.parts.append(q)
        return out

    # -- finish: normals with creases, AO, dirt, pack
    def finish(self, ao_dist=0.45, rays=128, ao_min=0.42, dirt=0.25, dirt_col="#3a3026"):
        V_, F_, own, base = [], [], [], 0
        for i, p in enumerate(self.parts):
            V_.append(p["v"]); F_.append(p["f"] + base); own += [i] * len(p["f"]); base += len(p["v"])
        allv, allf = np.concatenate(V_), np.concatenate(F_)
        bvh = BVHTree.FromPolygons([tuple(x) for x in allv], [tuple(int(i) for i in t) for t in allf], epsilon=0.0)
        # evenly spread directions, more of them near the normal
        k_ = np.arange(rays); r2 = (k_ + 0.5) / rays; ph = k_ * 2.399963
        hemi = np.stack([np.sqrt(r2) * np.cos(ph), np.sqrt(r2) * np.sin(ph), np.sqrt(1 - r2)], 1)
        out = []
        for pi, p in enumerate(self.parts):
            nv, nn, src, nf = smooth_normals(p["v"], p["f"], p["cr"])
            if p.get("n") is not None: nn = np.asarray(p["n"], float)[src]  # the maker of the part knows its form better than its triangles do
            c = p["c"][src].copy()
            # a tangent frame that never flips from one vertex to the next
            sg = np.where(nn[:, 2] >= 0, 1.0, -1.0); a = -1 / (sg + nn[:, 2]); b = nn[:, 0] * nn[:, 1] * a
            t1 = np.stack([1 + sg * nn[:, 0] ** 2 * a, sg * b, -sg * nn[:, 0]], 1); t2 = np.stack([b, sg + nn[:, 1] ** 2 * a, -nn[:, 1]], 1)
            D = hemi[None, :, :1] * t1[:, None] + hemi[None, :, 1:2] * t2[:, None] + hemi[None, :, 2:] * nn[:, None]
            O = nv + nn * 0.006
            ao = np.ones(len(nv)); cast = bvh.ray_cast
            for i in range(len(nv)):
                o = Vector(O[i]); h = 0.0
                for d in D[i].tolist():
                    q = cast(o, d, ao_dist)
                    if q[0] is not None and (q[3] > 0.016 or own[q[2]] != pi): h += 1 - (q[3] / ao_dist) ** 0.7 * 0.75  # a part's own facets do not shade it
                ao[i] = 1 - h / rays
            if (np.abs(p["m"][0, 4] * 255 - KIND["eye"]) < 0.5): ao[:] = 1
            for _ in range(4 if p.get("fine") else 0): ao = smooth_over(nf, nv, ao)
            ao = ao_min + (1 - ao_min) * smooth_over(nf, nv, ao) ** 1.1
            em = p["m"][src][:, 2]
            skin = np.abs(p["m"][src][:, 4] * 255 - KIND["skin"]) < 0.5; ao = np.where(skin, 1 - (1 - ao) * (0.34 if p.get("fine") and p.get("n") is None or not p.get("fine") and False else 0.50 if p.get("fine") else 0.62), ao)  # light gets into skin: no face goes black under a hood or a hat
            top = 0.84 + 0.2 * nn[:, 1]
            k = (ao * top) * (1 - em) + em
            dn = vnoise(nv, 7, 2) * 0.6 + np.where(skin, 0.5, vnoise(nv, 19, 5)) * 0.4  # fine mottling reads as blotches on a face
            low = ss(0.7, 0.0, nv[:, 1])
            dk = np.clip(dirt * np.where(skin, 0.55, 1) * (dn * 1.2 - 0.35) * (0.5 + 1.2 * low), 0, 0.8) * (1 - em)
            if p.get("fine"): dk = dk * 0; k = np.clip((1 - (1 - ao) * 1.0) * (0.94 + 0.06 * nn[:, 1]), 0, 1)  # a face is painted clean: nothing is laid over it but a little shade
            c = c * (1 - dk[:, None]) + hexc(dirt_col) * dk[:, None]
            c = np.clip(c * k[:, None], 0, 1)
            W = p["W"][src]
            out.append((nv, nn, c, p["m"][src], W, nf))
        base, P = 0, [[] for _ in range(6)]
        for o in out:
            for i in range(5): P[i].append(o[i])
            P[5].append(o[5] + base); base += len(o[0])
        return [np.concatenate(x) for x in P]


def smooth_normals(v, f, crease):
    """Splits vertices where faces meet at more than the crease angle. Faces that touch along a softer edge share one normal, weighted by area and corner angle."""
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    area = np.linalg.norm(fn, axis=1)
    ok = area > 1e-10
    f, fn, area = f[ok], fn[ok], area[ok]
    un = fn / area[:, None]
    e = [v[f[:, (c + 1) % 3]] - v[f[:, c]] for c in range(3)]
    e = [x / np.maximum(1e-12, np.linalg.norm(x, axis=1))[:, None] for x in e]
    ang = np.stack([np.arccos(np.clip(-(e[c] * e[(c + 2) % 3]).sum(1), -1, 1)) for c in range(3)], 1)
    wt = ang * np.sqrt(area / area.max())[:, None]
    cosc = math.cos(math.radians(crease))
    up = list(range(len(f) * 3))  # corners, joined across soft edges

    def root(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    edge = {}
    F = f.tolist()
    for t, q in enumerate(F):
        for c in range(3):
            a, b = q[c], q[(c + 1) % 3]
            edge.setdefault((a, b) if a < b else (b, a), []).append((t, c, (c + 1) % 3))
    for (lo, hi), L in edge.items():
        for i in range(1, len(L)):
            for j in range(i):
                if un[L[i][0]] @ un[L[j][0]] <= cosc: continue
                for x in (lo, hi):
                    a, b = (next(t * 3 + c for c in cs if F[t][c] == x) for t, *cs in (L[i], L[j]))
                    up[root(a)] = root(b)
    R = np.array([root(a) for a in range(len(up))])
    _, first, nf = np.unique(R, return_index=True, return_inverse=True)
    src = f.reshape(-1)[first]
    nn = np.zeros((len(first), 3))
    np.add.at(nn, nf.reshape(-1), (un[:, None] * wt[:, :, None]).reshape(-1, 3))
    L = np.linalg.norm(nn, axis=1); bad = L < 1e-6
    nn[bad] = un[first[bad] // 3]; L[bad] = 1
    return v[src], nn / L[:, None], src, nf.reshape(-1, 3)


def smooth_over(f, v, x, turns=3):
    """evens out a value over the surface, near neighbors first"""
    a = np.concatenate([f[:, 0], f[:, 1], f[:, 2], f[:, 1], f[:, 2], f[:, 0]]); b = np.concatenate([f[:, 1], f[:, 2], f[:, 0], f[:, 0], f[:, 1], f[:, 2]])
    w = np.exp(-np.linalg.norm(v[a] - v[b], axis=1) / 0.03)
    s = np.zeros(len(v)); np.add.at(s, a, w)
    for _ in range(turns):
        q = np.zeros(len(v)); np.add.at(q, a, w * x[b])
        x = (x * 1.5 + q) / (1.5 + s)
    return x


def pack(chars, out):
    blob = bytearray()
    meta = {}

    def put(a):
        while len(blob) % 4: blob.append(0)
        o = len(blob); blob.extend(a.tobytes()); return o
    for ch, (v, n, c, m, W, f) in chars:
        lo, hi = v.min(0), v.max(0)
        q = np.zeros((len(v), 4), np.uint16)
        q[:, :3] = np.round((v - lo) / np.maximum(hi - lo, 1e-6) * 65535)
        nn = np.zeros((len(v), 4), np.int8); nn[:, :3] = np.round(n * 127)
        cc = np.full((len(v), 4), 255, np.uint8); cc[:, :3] = np.round(c * 255)
        mm = np.round(np.clip(m[:, :4], 0, 1) * 255).astype(np.uint8)
        top = np.argsort(-W, axis=1)[:, :3]
        w = np.take_along_axis(W, top, 1)
        w[w < 0.06] = 0
        w /= w.sum(1, keepdims=True)
        wi = np.floor(w * 255).astype(int); wi[:, 0] += 255 - wi.sum(1)
        jj = np.zeros((len(v), 4), np.uint8); jj[:, :3] = top; jj[:, 3] = np.round(m[:, 4] * 255)
        ww = np.zeros((len(v), 4), np.uint8); ww[:, :3] = wi
        o = put(q); put(nn); put(cc); put(mm); put(jj); put(ww)
        assert len(v) < 65536
        i = put(f.astype(np.uint16).reshape(-1))
        meta[ch.name] = dict(v=o, nv=len(v), i=i, ni=int(f.size), min=[round(float(x), 5) for x in lo], max=[round(float(x), 5) for x in hi],
                             skin=True, joints=[[round(float(x), 4) for x in j] for j in ch.J], h=round(float(hi[1]), 3))
    open(out + ".bin", "wb").write(blob)
    json.dump({"meshes": meta}, open(out + ".json", "w"), separators=(",", ":"))
    return meta, len(blob)
