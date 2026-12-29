"""Builds the fused guns: one new model for every pair of guns.

  /opt/venv/bpy/bin/python art/fuse.py [--only nailer+sawcaster,...] [--file fused_a] [--rays 20] [--out public/assets/fused]

Each fused gun is a function in an art/fused_*.py file. It draws into a Gun: a body that never moves, and parts that do.
Finished guns are cached in art/.cache/fused, so a partial run still writes the whole pack.
The pack is laid out like the kit (src/render/assets.md); fused.json also holds "guns": where the hands go, how the parts move, what comes out of it.
"""
import argparse
import glob
import importlib
import os
import pickle
import sys
import time
import json

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import bmesh  # noqa: E402
import math  # noqa: E402
from mathutils import Vector  # noqa: E402

from meshlib import Model, pack  # noqa: E402

CACHE = os.path.join(HERE, ".cache", "fused")
GUNS = {}


def fused(pair, **kw):
    """Decorator. pair: the two weapon ids in the order of the alphabet, joined by +. Everything else is written to fused.json as it is, see KEYS."""
    a, b = pair.split("+")
    assert a <= b, pair

    def wrap(fn):
        GUNS[pair] = (fn, kw, os.path.basename(sys.modules[fn.__module__].__file__))
        return fn
    return wrap


def slug(pair):
    return "f_" + pair.replace("+", "_")


class Gun:
    """body: the part that stays still. part(): one that moves, drawn round its own pivot."""

    def __init__(self, pair):
        self.pair, self.name = pair, slug(pair)
        self.body = Model(self.name, ground=False, ao_dist=.12)
        self.parts = []
        self.pieces = []

    def part(self, name, at, move, **kw):
        """at: where the pivot sits on the gun. move: how it moves, see MOVES in tools/FUSED.md. Draw with the pivot at 0,0,0"""
        m = Model(f"{self.name}.{name}", ground=False, ao_dist=.08, **kw)
        self.parts.append((name, at, move, m))
        return m

    def loose(self, piece):
        """What the street shows in place of a piece from the kit: x_ball, x_bird and so on, see art/FUSED.md. Drawn round the same origin and at the same size as the kit's own"""
        m = Model(f"{self.name}.{piece}", ground=False, ao_dist=.1)
        self.pieces.append((piece, m))
        return m


# ---------------------------------------------------------------- shapes that flow into each other
def _mesh_of(parts):
    bm = bmesh.new()
    for b, _, m, _s in parts:
        me = bpy.data.meshes.new("t")
        b.to_mesh(me)
        me.transform(m)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        b.free()
    return bm


def _run(bm, mods):
    me = bpy.data.meshes.new("c")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("c", me)
    bpy.context.scene.collection.objects.link(ob)
    for kind, kv in mods:
        md = ob.modifiers.new(kind, kind)
        for k, v in kv.items():
            setattr(md, k, v)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    m2 = bpy.data.meshes.new_from_object(ev)
    out = bmesh.new()
    out.from_mesh(m2)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    bpy.data.meshes.remove(m2)
    return out


def cast(m, mat, draw, voxel=.005, smooth=6, tris=1800, soft=50):
    """One casting: whatever draw(t) puts into t melts into a single skin with rounded inner corners, as if poured in one mold.
    voxel: the finest detail that survives, m. smooth: how far edges round over. tris: what is left of it."""
    t = Model("cast", ground=False)
    draw(t)
    out = _run(_mesh_of(t.parts), [("REMESH", dict(mode="VOXEL", voxel_size=voxel, use_smooth_shade=True)), ("SMOOTH", dict(factor=.5, iterations=smooth))])
    n = sum(len(f.verts) - 2 for f in out.faces)
    if n > tris:
        out = _run(out, [("DECIMATE", dict(ratio=tris / n))])
    m._bevel(out, 0)
    m.add(out, mat, None, soft)


def cut(m, mat, draw, away, bev=.003, soft=35):
    """A solid with pieces taken out of it: draw(t) is what stays, away(t) is what goes. Edges get a fine bevel that catches the light."""
    t = Model("a", ground=False)
    draw(t)
    c = Model("b", ground=False)
    away(c)
    knives = []
    for q in c.parts:
        bm = _mesh_of([q])
        me = bpy.data.meshes.new("k")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("k", me)
        bpy.context.scene.collection.objects.link(ob)
        knives.append((ob, me))
    out = _mesh_of(t.parts)
    out = _run(out, [("BOOLEAN", dict(operation="DIFFERENCE", solver="EXACT", object=ob)) for ob, _ in knives])
    for ob, me in knives:
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
    bmesh.ops.dissolve_limit(out, angle_limit=math.radians(1), verts=out.verts[:], edges=out.edges[:])
    m._bevel(out, bev)
    m.add(out, mat, None, soft)


def sweep(m, path, ring, mat, scale=None, closed=False, soft=50):
    """A cross section run along a path: ring = [(across, up)...], path = [(x, y, z)...], scale(t) its size on the way"""
    P = [Vector(p) for p in path]
    N, k = len(P), len(ring)
    vs, fs = [], []
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(N - 1, i + 1)]
        t = (b - a).normalized()
        up = Vector((0, 1, 0)) if abs(t.y) < .95 else Vector((0, 0, 1))
        x = up.cross(t).normalized()
        y = t.cross(x)
        s = scale(i / (N - 1)) if scale else 1
        sx, sy = s if isinstance(s, tuple) else (s, s)
        vs += [tuple(p + x * u * sx + y * w * sy) for u, w in ring]
    for i in range(N - 1):
        for j in range(k):
            q = (j + 1) % k
            fs.append((i * k + j, i * k + q, i * k + k + q, i * k + k + j))
    fs += [tuple(range(k))[::-1], tuple(range((N - 1) * k, N * k))]
    m.faces(vs, fs, mat, soft=soft)


def curve(pts, n=8):
    """A smooth line through the points, n steps between each two"""
    P = [Vector(p) for p in pts]
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(P[-1])]


def mirror(fn):
    """Runs fn(1) and fn(-1): the left and the right"""
    fn(1)
    fn(-1)


def pose(g, k):
    """Turns and moves every part as far as it goes, times k"""
    from mathutils import Matrix
    for name, at, move, m in g.parts:
        t = Matrix.Identity(4)
        for q in (move, move.get("also") or {}):
            if "angle" in q:
                ax = q["axis"]
                t = t @ Matrix.Rotation(q["angle"] * k * (-1 if str(ax).startswith("-") else 1), 4, Vector(ax) if not isinstance(ax, str) else ax[-1].upper())
            if "by" in q:
                t = Matrix.Translation(Vector(q["by"]) * k) @ t
        m.parts = [(b, mt, t @ mm, s) for b, mt, mm, s in m.parts]


# ---------------------------------------------------------------- the pack
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--file", default="")
    ap.add_argument("--pose", type=float, default=0, help="1 puts every part where its move takes it at most, to look for what collides. Use with --out in /tmp")
    ap.add_argument("--rays", type=int, default=20)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "public", "assets", "fused"))
    a = ap.parse_args()
    sys.modules["fuse"] = sys.modules[__name__]
    import types
    k = types.ModuleType("kit")  # so that shapes from the kit files can be borrowed
    k.add = lambda *a, **k: None
    k.model = lambda **kw: (lambda fn: fn)
    sys.modules["kit"] = k
    for f in sorted(glob.glob(os.path.join(HERE, "fused_*.py"))):
        n = os.path.basename(f)[:-3]
        if a.file and n != a.file:
            continue
        importlib.import_module(n)
    posed = {}
    want = set(a.only.split(",")) if a.only else set(GUNS)
    os.makedirs(CACHE, exist_ok=True)
    for pair in sorted(want):
        fn, kw, src = GUNS[pair]
        t = time.time()
        g = Gun(pair)
        fn(g)
        if a.pose:
            pose(g, a.pose)
        made = {g.name: g.body.finish(a.rays)}
        info = dict(kw, n=g.name, parts=[])
        for name, at, move, m in g.parts:
            made[m.name] = m.finish(a.rays)
            info["parts"].append(dict(n=m.name, at=[round(v, 4) for v in at], **move))
        for piece, m in g.pieces:
            made[m.name] = m.finish(a.rays)
            info.setdefault("loose", {})[piece] = m.name
        if a.pose:
            posed[pair] = (made, info)
        else:
            pickle.dump((made, info), open(os.path.join(CACHE, g.name + ".pkl"), "wb"))
        P = made[g.name]["P"]
        lo, hi = P.min(0), P.max(0)
        print(f"{pair:28s} {sum(len(q['I']) for q in made.values()) // 3:6d} tris in {len(made)}  x {lo[0]:.2f}..{hi[0]:.2f} y {lo[1]:.2f}..{hi[1]:.2f} z {lo[2]:.2f}..{hi[2]:.2f}  {time.time() - t:.1f}s", flush=True)
    out, guns = {}, {}
    if a.pose:
        for pair, (made, info) in posed.items():
            out.update(made)
            guns[pair] = info
    for p in [] if a.pose else sorted(glob.glob(os.path.join(CACHE, "*.pkl"))):
        if a.file and os.path.basename(p)[:-4] not in {slug(q) for q in GUNS}:
            continue
        made, info = pickle.load(open(p, "rb"))
        out.update(made)
        guns[os.path.basename(p)[2:-4].replace("_", "+")] = info
    size = pack(out, a.out)
    d = json.load(open(a.out + ".json"))
    d["guns"] = guns
    json.dump(d, open(a.out + ".json", "w"), separators=(",", ":"))
    print(f"{len(guns)} fused guns, {size / 1e6:.2f} MB, {sum(len(o['I']) for o in out.values()) // 3} tris")


if __name__ == "__main__":
    main()
