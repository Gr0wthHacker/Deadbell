"""Small modeling kit on top of Blender's bmesh.

Everything is modeled straight in game axes: Y up, meters, origin at the ground
center, facing +Z. A Model collects parts; finish() paints wear, bakes ambient
occlusion by ray casting, and returns packed arrays (see src/render/assets.md).
"""
import json
import math
import os
import random

import bmesh
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

PI = math.pi
UP = Vector((0, 1, 0))


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


class Mat:
    """Surface: sRGB color, roughness, metalness, glow, tint mask, plus how it ages."""

    def __init__(self, color, rough=0.75, metal=0.0, glow=0.0, tint=0.0, wear=0.5, dirt=0.35, rust=0.0,
                 edge=None, vary=0.07, scale=1.6, streak=0.0, grad=None, ao=1.0):
        self.color = rgb(color) if isinstance(color, str) else color
        self.rough, self.metal, self.glow, self.tint = rough, metal, glow, tint
        self.wear, self.dirt, self.rust, self.vary, self.scale, self.streak = wear, dirt, rust, vary, scale, streak
        self.edge = rgb(edge) if isinstance(edge, str) else edge
        self.ao = ao
        self.grad = grad  # (bottom multiplier, top multiplier)

    def but(self, **k):
        m = Mat.__new__(Mat)
        m.__dict__.update(self.__dict__)
        for a, b in k.items():
            if a in ("color", "edge") and isinstance(b, str):
                b = rgb(b)
            setattr(m, a, b)
        return m


RUST = rgb("8a4a26")
RUST2 = rgb("5a3020")
DIRT = rgb("4a3f33")


def fnoise(p, s, seed=0.0):
    return noise.noise(Vector((p[0] * s + seed, p[1] * s - seed, p[2] * s + seed * 0.7)))


class Model:
    def __init__(self, name, seed=1, ground=True, ao=1.0, ao_dist=None, soft=50, bevmin=0.0, tilex=False, thin=None):
        self.name = name
        self.parts = []  # (bm, mat, matrix, soft angle)
        self.stack = [Matrix.Identity(4)]
        self.rng = random.Random(seed * 7919 + sum(map(ord, name)))
        self.ground, self.ao, self.ao_dist, self.soft = ground, ao, ao_dist, soft
        self.seed = self.rng.random() * 50
        self.tilex = tilex  # paint fades out toward x = +-0.5 so copies meet cleanly
        self.thin = thin  # soft angle for tubes and rods of 3 to 5 sides: smooth ones share their corners
        self.bevmin = bevmin  # skip bevels finer than this, to save triangles

    # -------------------------------------------------------- placement
    def at(self, x=0, y=0, z=0, ry=0, rx=0, rz=0, s=1):
        m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X") @ Matrix.Rotation(rz, 4, "Z")
        if s != 1:
            m = m @ (Matrix.Scale(s, 4) if not isinstance(s, tuple) else Matrix.Diagonal((*s, 1)))
        self.stack.append(self.stack[-1] @ m)
        return self

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.stack.pop()

    def add(self, bm, mat, m=None, soft=None):
        mm = self.stack[-1] @ m if m is not None else self.stack[-1].copy()
        if mm.determinant() < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        self.parts.append((bm, mat, mm, self.soft if soft is None else soft))

    # -------------------------------------------------------- primitives
    @staticmethod
    def _bevel(bm, w, seg=1, ang=30):
        lay = bm.faces.layers.int.get("bev") or bm.faces.layers.int.new("bev")
        if w <= 0:
            return
        es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(ang)]
        if not es:
            return
        old = set()
        for f in bm.faces:
            f[lay] = 0
        r = bmesh.ops.bevel(bm, geom=es, offset=w, segments=seg, profile=0.6, affect="EDGES", clamp_overlap=True)
        for f in r["faces"]:
            f[lay] = 1

    @staticmethod
    def _cut(bm, L):
        """Split long edges so painted detail has points to live on."""
        for _ in range(5):
            es = [e for e in bm.edges if e.calc_length() > L * 1.35]
            if not es:
                break
            bmesh.ops.subdivide_edges(bm, edges=es, cuts=1, use_grid_fill=True)

    def box(self, x, y, z, w, h, d, mat, bev=0.02, cut=0, ry=0, rx=0, rz=0, taper=None, seg=1, skew=0, nob=False):
        """x, z = center; y = bottom. taper = (top scale x, top scale z)."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            tx, tz = taper if taper and v.co.y > 0 else (1, 1)
            v.co = Vector((v.co.x * w * tx + (skew if v.co.y > 0 else 0), (v.co.y + 0.5) * h, v.co.z * d * tz))
        if nob:  # fixed to a wall: the hidden back face goes
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.9], context="FACES_ONLY")
        if cut:
            self._cut(bm, cut)
        self._bevel(bm, min(bev, 0.3 * min(w, h, d)) if bev >= self.bevmin else 0, seg)
        m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X") @ Matrix.Rotation(rz, 4, "Z")
        self.add(bm, mat, m)

    def cyl(self, x, y, z, r, h, mat, n=12, r2=None, axis="y", bev=0.0, cap=True, rot=0, cut=0, soft=None, tilt=None):
        """Cylinder starting at (x, y, z) and running h along the axis."""
        bm = bmesh.new()
        r2 = r if r2 is None else r2
        rings = max(1, int(round(h / cut))) if cut else 1
        rows = []
        for k in range(rings + 1):
            t = k / rings
            rr = r + (r2 - r) * t
            if rr < 1e-5:
                rows.append([bm.verts.new((0, h * t, 0))])
            else:
                rows.append([bm.verts.new((rr * math.sin(2 * PI * i / n + rot), h * t, rr * math.cos(2 * PI * i / n + rot))) for i in range(n)])
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                j = (i + 1) % n
                if len(b) == 1:
                    bm.faces.new((a[i], a[j], b[0]))
                elif len(a) == 1:
                    bm.faces.new((a[0], b[j], b[i]))
                else:
                    bm.faces.new((a[i], a[j], b[j], b[i]))
        if cap:
            if len(rows[0]) > 1:
                bm.faces.new(rows[0][::-1])
            if len(rows[-1]) > 1:
                bm.faces.new(rows[-1])
        self._bevel(bm, bev if bev >= self.bevmin else 0, 1, 60)
        m = Matrix.Translation((x, y, z))
        if axis == "x":
            m = m @ Matrix.Rotation(-PI / 2, 4, "Z")
        elif axis == "z":
            m = m @ Matrix.Rotation(PI / 2, 4, "X")
        if tilt:
            m = m @ Matrix.Rotation(tilt[0], 4, "X") @ Matrix.Rotation(tilt[1], 4, "Z")
        self.add(bm, mat, m, soft)

    def rod(self, a, b, r, mat, n=6, r2=None):
        a, b = Vector(a), Vector(b)
        d = b - a
        bm = bmesh.new()
        r2 = r if r2 is None else r2
        q = UP.rotation_difference(d).to_matrix().to_4x4()
        v0 = [bm.verts.new((r * math.sin(2 * PI * i / n), 0, r * math.cos(2 * PI * i / n))) for i in range(n)]
        v1 = [bm.verts.new((r2 * math.sin(2 * PI * i / n), d.length, r2 * math.cos(2 * PI * i / n))) for i in range(n)]
        for i in range(n):
            bm.faces.new((v0[i], v0[(i + 1) % n], v1[(i + 1) % n], v1[i]))
        bm.faces.new(v0[::-1])
        bm.faces.new(v1)
        self._bevel(bm, 0)
        self.add(bm, mat, Matrix.Translation(a) @ q, self.thin if n < 6 else None)

    def beam(self, a, b, w, d, mat, bev=0.01, roll=0):
        """Square bar between two points."""
        a, b = Vector(a), Vector(b)
        v = b - a
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for p in bm.verts:
            p.co = Vector((p.co.x * w, (p.co.y + 0.5) * v.length, p.co.z * d))
        self._bevel(bm, min(bev, 0.3 * min(w, d)) if bev >= self.bevmin else 0)
        yv = v.normalized()
        ref = Vector((0, 0, 1)) if abs(yv.z) < 0.9 else Vector((1, 0, 0))
        xv = yv.cross(ref).normalized()
        zv = xv.cross(yv)
        m = Matrix((xv, yv, zv)).transposed().to_4x4() @ Matrix.Rotation(roll, 4, "Y")
        self.add(bm, mat, Matrix.Translation(a) @ m)

    def tube(self, pts, r, mat, n=6, closed=False, r2=None):
        pts = [Vector(p) for p in pts]
        bm = bmesh.new()
        rows, prev = [], None
        N = len(pts)
        for k, p in enumerate(pts):
            a = pts[k - 1] if k or closed else p
            b = pts[(k + 1) % N] if k < N - 1 or closed else p
            t = (b - a).normalized()
            if prev is None:
                ref = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
                u = t.cross(ref).normalized()
            else:
                u = (prev - t * prev.dot(t)).normalized()
            prev = u
            w = t.cross(u)
            rr = r + ((r2 - r) * k / (N - 1) if r2 is not None else 0)
            rows.append([bm.verts.new(p + (u * math.cos(2 * PI * i / n) + w * math.sin(2 * PI * i / n)) * rr) for i in range(n)])
        pairs = list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if closed else [])
        for a, b in pairs:
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((a[i], a[j], b[j], b[i]))
        if not closed:
            bm.faces.new(rows[0][::-1])
            bm.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        self._bevel(bm, 0)
        self.add(bm, mat, None, self.thin if n < 6 else None)

    def torus(self, x, y, z, R, r, mat, n=16, k=6, axis="y"):
        pts = []
        for i in range(n):
            a = 2 * PI * i / n
            c, s = R * math.cos(a), R * math.sin(a)
            pts.append({"y": (x + c, y, z + s), "x": (x, y + c, z + s), "z": (x + c, y + s, z)}[axis])
        self.tube(pts, r, mat, n=k, closed=True)

    def lathe(self, x, y, z, prof, mat, n=16, axis="y", soft=None):
        """prof = [(radius, height)...] bottom to top on the outside."""
        bm = bmesh.new()
        rows = []
        for r, h in prof:
            if r < 1e-5:
                rows.append([bm.verts.new((0, h, 0))])
            else:
                rows.append([bm.verts.new((r * math.sin(2 * PI * i / n), h, r * math.cos(2 * PI * i / n))) for i in range(n)])
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                j = (i + 1) % n
                if len(a) == 1 and len(b) == 1:
                    continue
                if len(b) == 1:
                    bm.faces.new((a[i], a[j], b[0]))
                elif len(a) == 1:
                    bm.faces.new((a[0], b[j], b[i]))
                else:
                    bm.faces.new((a[i], a[j], b[j], b[i]))
        self._bevel(bm, 0)
        m = Matrix.Translation((x, y, z))
        if axis == "x":
            m = m @ Matrix.Rotation(-PI / 2, 4, "Z")
        elif axis == "z":
            m = m @ Matrix.Rotation(PI / 2, 4, "X")
        self.add(bm, mat, m, soft)

    def ball(self, x, y, z, r, mat, sub=2, s=(1, 1, 1), bump=0.0, bs=2.0, flat=None, soft=80):
        """Icosphere, optionally lumpy. flat = cut everything below this local height."""
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
        o = self.rng.random() * 90
        for v in bm.verts:
            k = 1 + bump * noise.noise(v.co * bs + Vector((o, o, -o)))
            v.co = Vector((v.co.x * r * s[0] * k, v.co.y * r * s[1] * k, v.co.z * r * s[2] * k))
            if flat is not None and v.co.y < flat:
                v.co.y = flat
        self._bevel(bm, 0)
        self.add(bm, mat, Matrix.Translation((x, y, z)), soft)

    def prism(self, poly, depth, mat, x=0, y=0, z=0, axis="z", bev=0.015, cut=0, seg=1):
        """Extrude a counter-clockwise outline. axis z: outline in XY, centered on z.
        axis x: outline in (Z, Y), centered on x. axis y: outline in XZ, rising from y."""
        bm = bmesh.new()
        if axis == "z":
            f = [(a, b, depth / 2) for a, b in poly]
            k = [(a, b, -depth / 2) for a, b in poly]
        elif axis == "x":
            f = [(depth / 2, b, a) for a, b in poly]
            k = [(-depth / 2, b, a) for a, b in poly]
        else:
            f = [(a, depth, b) for a, b in poly]
            k = [(a, 0, b) for a, b in poly]
        vf, vk = [bm.verts.new(p) for p in f], [bm.verts.new(p) for p in k]
        n = len(poly)
        bm.faces.new(vf)
        bm.faces.new(vk[::-1])
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((vf[i], vk[i], vk[j], vf[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if cut:
            self._cut(bm, cut)
        self._bevel(bm, bev if bev >= self.bevmin else 0, seg)
        self.add(bm, mat, Matrix.Translation((x, y, z)))

    def faces(self, verts, fs, mat, soft=None, double=False):
        bm = bmesh.new()
        vs = [bm.verts.new(v) for v in verts]
        for f in fs:
            bm.faces.new([vs[i] for i in f])
        if double:
            vs2 = [bm.verts.new(v) for v in verts]
            for f in fs:
                bm.faces.new([vs2[i] for i in reversed(f)])
        self._bevel(bm, 0)
        self.add(bm, mat, None, soft)

    def corrugated(self, x, y, z, w, h, depth, pitch, mat, rows=2, face="z", double=True):
        """Ribbed sheet, w along its length, h tall, facing +z (or +x)."""
        n = int(round(w / pitch))
        p = w / n
        xs = []
        for i in range(n):
            a = -w / 2 + i * p
            xs += [(a, 0), (a + p * 0.3, 0), (a + p * 0.45, depth), (a + p * 0.85, depth)]
        xs.append((w / 2, 0))
        vs, fs = [], []
        for r in range(rows + 1):
            for a, b in xs:
                vs.append((x + a, y + h * r / rows, z + b) if face == "z" else (x + b, y + h * r / rows, z - a))
        m = len(xs)
        for r in range(rows):
            for i in range(m - 1):
                a = r * m + i
                fs.append((a, a + 1, a + 1 + m, a + m))
        self.faces(vs, fs, mat, soft=20)

    # -------------------------------------------------------- finish
    def finish(self, rays=20):
        tris, ctr = [], []
        P, Nn, C, Mt, key = [], [], [], [], {}
        idx = []
        allv, allf = [], []
        corners = []  # (pos, normal, face normal, mat, bevel flag)
        for bm, mat, m, soft in self.parts:
            bm.verts.ensure_lookup_table()
            if m.to_3x3().determinant() < 0:
                pass
            bmesh.ops.transform(bm, matrix=m, verts=bm.verts[:])
            bmesh.ops.triangulate(bm, faces=bm.faces[:])
            bm.normal_update()
            bm.verts.index_update()
            lay = bm.faces.layers.int.get("bev")
            base = len(allv)
            allv.extend(v.co.copy() for v in bm.verts)
            cs = math.cos(math.radians(soft))
            areas = {f.index: f.calc_area() for f in bm.faces} if bm.faces.index_update() is None else {}
            for f in bm.faces:
                if areas[f.index] < 1e-9:
                    continue
                allf.append([v.index + base for v in f.verts])
                cc = f.calc_center_median()
                t = []
                for v in f.verts:
                    n = Vector((0, 0, 0))
                    for g in v.link_faces:
                        if g.normal.dot(f.normal) >= cs:
                            n += g.normal * areas[g.index]
                    n = n.normalized() if n.length > 1e-9 else f.normal.copy()
                    t.append((v.co.copy(), n, f.normal.copy(), mat, f[lay] if lay else 0, cc))
                corners.append(t)
            bm.free()
        zs = [v.y for v in allv]
        ymin, ymax = min(zs), max(zs)
        size = max(max(v[i] for v in allv) - min(v[i] for v in allv) for i in range(3))
        dist = self.ao_dist or min(1.6, max(0.12, size * 0.45))
        gf = list(allf)
        gv = list(allv)
        if self.ground:
            q = size * 3 + 2
            b = len(gv)
            gv += [Vector((-q, ymin - 0.001, -q)), Vector((q, ymin - 0.001, -q)), Vector((q, ymin - 0.001, q)), Vector((-q, ymin - 0.001, q))]
            gf += [[b, b + 2, b + 1], [b, b + 3, b + 2]]
        bvh = BVHTree.FromPolygons(gv, gf, epsilon=0.0)
        R = random.Random(5)
        dirs = []
        for i in range(rays):  # cosine weighted, stratified
            u, a = (i + 0.5) / rays, i * 2.399963
            r = math.sqrt(u)
            dirs.append((r * math.cos(a), r * math.sin(a), math.sqrt(max(0, 1 - u))))
        cache = {}

        def ao(p, n, cc):
            k = (round(p.x, 3), round(p.y, 3), round(p.z, 3), round(n.x, 1), round(n.y, 1), round(n.z, 1))
            if k in cache:
                return cache[k]
            o = p.lerp(cc, 0.06) + n * (dist * 0.012 + 0.002)
            ref = Vector((0, 1, 0)) if abs(n.y) < 0.9 else Vector((1, 0, 0))
            u = n.cross(ref).normalized()
            w = n.cross(u)
            s = 0.0
            for a, b, c in dirs:
                h = bvh.ray_cast(o, u * a + w * b + n * c, dist)
                if h[0] is None:
                    s += 1
                else:
                    s += (h[3] / dist) ** 1.4 * 0.9
            v = s / rays
            cache[k] = v
            return v

        sd = self.seed
        for t in corners:
            tri = []
            for p, n, fn, mat, bev, cc in t:
                c = mat.color
                rough, metal, glow, tint = mat.rough, mat.metal, mat.glow, mat.tint
                nz = fnoise(p, mat.scale, sd)
                nz2 = fnoise(p, mat.scale * 3.1, sd + 9)
                if self.tilex:
                    q = max(0.0, 1 - (2 * p.x) ** 4)
                    nz, nz2 = nz * q, nz2 * q
                k = 1 + mat.vary * (nz * 1.3 + nz2 * 0.7)
                if mat.grad:
                    tt = (p.y - ymin) / max(1e-6, ymax - ymin)
                    k *= mat.grad[0] + (mat.grad[1] - mat.grad[0]) * tt
                c = tuple(v * k for v in c)
                if glow < 0.3:
                    if mat.rust > 0:
                        low = max(0, 1 - (p.y - ymin) / 0.8) * 0.25
                        q = nz * 0.7 + nz2 * 0.45 + low + (mat.rust - 0.55) + (0.22 if bev else 0)
                        q = max(0.0, min(1.0, q * 3.2))
                        c = mix(c, mix(RUST, RUST2, 0.5 + 0.5 * nz2), q * 0.9)
                        rough = rough + (0.92 - rough) * q
                        metal = metal * (1 - 0.8 * q)
                        tint = tint * (1 - q)
                    if mat.streak > 0 and abs(fn.y) < 0.4:
                        s = noise.noise(Vector((p.x * 5.0 + sd, p.y * 0.35, p.z * 5.0)))
                        c = mix(c, tuple(v * 0.55 for v in c), max(0, s) * mat.streak)
                    if bev and mat.wear > 0:
                        e = mat.edge or mix(c, (0.93, 0.9, 0.84), 0.5)
                        c = mix(c, e, max(0, min(1, mat.wear * (0.85 + 1.1 * nz2))))
                        rough = rough * 0.92
                    if mat.dirt > 0 and self.ground:
                        g = max(0.0, 1 - (p.y - ymin) / 0.55)
                        gq = min(0.75, g * g * mat.dirt * (1 + nz2))
                        c = mix(c, DIRT, gq)
                        tint = tint * (1 - gq)
                    if fn.y > 0.7:  # tops catch a little more sky
                        c = tuple(v * 1.05 for v in c)
                a = 1.0
                if self.ao > 0 and glow < 0.3:
                    a = ao(p, n, cc)
                    a = 1 - self.ao * mat.ao * (1 - (0.42 + 0.58 * min(1, a * 1.12)))
                if glow < 0.3:  # a touch less saturated, so the lamps carry the color
                    lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
                    c = mix(c, (lum, lum, lum), 0.13)
                c = tuple(max(0, min(1, v * a)) for v in c)
                rec = (tuple(round(v, 4) for v in p), tuple(int(round(v * 31)) * 4 for v in n),
                       tuple(min(255, int(round(v * 63)) * 4) for v in c),
                       tuple(min(255, int(round(max(0, min(1, v)) * 16)) * 16) for v in (rough, metal, glow, tint)))
                j = key.get(rec)
                if j is None:
                    j = key[rec] = len(P)
                    P.append(rec[0]); Nn.append(rec[1]); C.append(rec[2]); Mt.append(rec[3])
                tri.append(j)
            if len(set(tri)) == 3:
                idx.append(tri)
        P = np.array(P, np.float32)
        return dict(P=P, N=np.array(Nn, np.int8), C=np.array(C, np.uint8), M=np.array(Mt, np.uint8),
                    I=np.array(idx, np.uint32).reshape(-1), h=ymax - min(0, ymin))


def pack(meshes, out_base):
    """Write <base>.bin and <base>.json."""
    buf, man = bytearray(), {}

    def al(b):
        while len(buf) % 4:
            buf.append(0)
        o = len(buf)
        buf.extend(b)
        return o
    for name, m in meshes.items():
        P = m["P"]
        lo, hi = P.min(0), P.max(0)
        ext = np.where(hi - lo < 1e-6, 1, hi - lo)
        q = np.zeros((len(P), 4), np.uint16)
        q[:, :3] = np.clip(np.round((P - lo) / ext * 65535), 0, 65535)
        n = np.zeros((len(P), 4), np.int8); n[:, :3] = m["N"]
        c = np.full((len(P), 4), 255, np.uint8); c[:, :3] = m["C"]
        assert len(P) < 65536, name
        v = al(q.astype("<u2").tobytes())
        al(n.tobytes()); al(c.tobytes()); al(m["M"].tobytes())
        i = al(m["I"].astype("<u2").tobytes())
        man[name] = {"v": v, "nv": len(P), "i": i, "ni": int(len(m["I"])), "min": [round(float(a), 5) for a in lo],
                     "max": [round(float(a), 5) for a in lo + ext], "skin": False, "h": round(float(hi[1]), 3)}
    while len(buf) % 4:
        buf.append(0)
    open(out_base + ".bin", "wb").write(buf)
    json.dump({"meshes": man}, open(out_base + ".json", "w"), separators=(",", ":"))
    return len(buf)
