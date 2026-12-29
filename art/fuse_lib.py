"""Shapes and surfaces the fused guns share. Import what is needed: from fuse_lib import *

Everything is drawn into a Model (g.body or a part). X is to the holder's left, Y up, Z ahead."""
import math
from contextlib import contextmanager

import bmesh
from mathutils import Matrix, Vector

from fuse import cast, curve, cut, fused, mirror, sweep  # noqa: F401
from meshlib import PI, Mat, Model, mix  # noqa: F401

sin, cos = math.sin, math.cos
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def M(c, rough=.45, metal=0., **k):
    """A surface: color, roughness, metal. Glow: glow=1 burns, .3 is a lit window"""
    return Mat(c, rough, metal, **{**dict(rust=0, dirt=0, wear=.3, vary=.05, scale=5), **k})


STEEL = M("a9b3b9", .36, .55, edge="e8eef0")
STEEL_D = M("667078", .42, .5, edge="b9c4c8")
BLUED = M("52779c", .36, .4, edge="b4d2ea")
BRASS = M("d6a24a", .34, .55, edge="ffe2a0")
BRASS_D = M("99692c", .42, .5, edge="e2b264")
COPPER = M("cf7a4c", .34, .55, edge="ffc09a")
NICKEL = M("c9ced0", .3, .55, edge="ffffff")
WALNUT = M("80502f", .5, 0, vary=.2, scale=9, streak=.25, edge="b98556")
INK = M("2b2f36", .6, .2, edge="69727a")
CREAM = M("efe3c6", .4, 0, edge="fffaf0")
PORCELAIN = M("eceae2", .25, 0, edge="ffffff", vary=.03)
CORD = M("eadfc2", .85, 0, vary=.08)
HOLE = Mat("0d0d10", .9, wear=0, dirt=0, vary=0)


def solid(m, vs, fs, mat, soft=40, bev=0):
    """Closed shape from corners and faces, turned the right way out"""
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in vs]
    for f in fs:
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    Model._bevel(bm, bev)
    m.add(bm, mat, None, soft)


def hoop(m, c, sec, a0, a1, n, mat, soft=40, x=0):
    """A cross section [(x, r)...] turned round an axle that lies across at c = (z, y), from angle a0 to a1 in degrees. 0 is ahead, 90 is up. A full turn closes"""
    full = abs(a1 - a0) >= 359.9
    k, N = len(sec), n if full else n + 1
    vs, fs = [], []
    for i in range(N):
        a = math.radians(a0 + (a1 - a0) * i / n)
        vs += [(x + u, c[1] + r * math.sin(a), c[0] + r * math.cos(a)) for u, r in sec]
    for i in range(n):
        for j in range(k):
            a, b, q = i * k, (i + 1) % N * k, (j + 1) % k
            fs.append((a + j, a + q, b + q, b + j))
    if not full:
        fs += [tuple(range(k)), tuple(range((N - 1) * k, N * k))]
    solid(m, vs, fs, mat, soft)


def oval(a, b, n=12, p=2.):
    """p above 2: squarer"""
    o = []
    for i in range(n):
        c, s = math.cos(2 * PI * i / n), math.sin(2 * PI * i / n)
        o.append((a * math.copysign(abs(c) ** (2 / p), c), b * math.copysign(abs(s) ** (2 / p), s)))
    return o


def line(pts, n=6):
    """A smooth line through (a, b) points"""
    return [(p[0], p[1]) for p in curve([(a, b, 0) for a, b in pts], n)]


def plate(m, pts, w, mat, x=0, bev=.003, n=0, seg=1):
    """A flat piece, seen from the side, w thick"""
    p = line(list(pts) + [pts[0]], n)[:-1] if n else pts
    m.prism(p, w, mat, x=x, axis="x", bev=bev, seg=seg)


def boss(m, x, y, z, prof, mat, s=1, n=16):
    """Something round that stands out of a side: prof = [(radius, how far out)...]"""
    with m.at(x, y, z, rz=-s * PI / 2):
        m.lathe(0, 0, 0, prof, mat, n=n)


def side_loft(m, path, ring, mat, size=None, soft=50):
    """A cross section [(across, up)...] along a path [(z, y)...] in the middle plane. size(t): its size on the way, one number or (across, up)"""
    N, k = len(path), len(ring)
    vs, fs = [], []
    for i, (z, y) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(N - 1, i + 1)]
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        s = size(i / (N - 1)) if size else 1
        sx, sy = s if isinstance(s, tuple) else (s, s)
        vs += [(u * sx, y + d.x * w * sy, z - d.y * w * sy) for u, w in ring]
    for i in range(N - 1):
        for j in range(k):
            q = (j + 1) % k
            fs.append((i * k + j, i * k + q, i * k + k + q, i * k + k + j))
    fs += [tuple(range(k)), tuple(range((N - 1) * k, N * k))]
    solid(m, vs, fs, mat, soft)


def trigger(m, z=.045, y=-.008, mat=BRASS, guard=STEEL_D, z1=.105, low=-.062):
    side_loft(m, line([(z + .002, y + .004), (z - .002, y - .012), (z - .001, y - .026), (z + .0075, y - .038)], 3), oval(.0046, .0038, 6), mat)
    if guard:
        side_loft(m, line([(z1, y + .006), (z1 + .002, y - .02), (z1 - .016, low + .004), (z1 - .042, low), (.022, low + .006), (.012, low + .02)], 3), oval(.0062, .0032, 6), guard)


def sawdisc(m, x, y, z, r, n, th, mat, bite=.13, phase=0., bev=0.):
    """A blade that stands upright: hooked teeth all round"""
    o = []
    for i in range(n):
        a = 2 * PI * (i + phase) / n
        for da, k in ((0, 1), (.2, 1 - bite), (.55, 1 - bite * 1.05), (.8, 1 - bite * .55)):
            b = a + da * 2 * PI / n
            o.append((r * k * math.cos(b), r * k * math.sin(b)))
    m.prism(o[::-1], th, mat, x=x, y=y, z=z, axis="x", bev=bev)


def nail(m, a, d, L, r, mat, head=True, n=6):
    """A nail with its head at a, pointing along d"""
    with aim(m, a, Vector(a) + Vector(d)):
        m.lathe(0, 0, 0, ([(r * 2.1, 0), (r * 2.1, r * .7), (r, r * 1.1)] if head else [(r, 0)]) + [(r, L * .86), (0, L)], mat, n=n)


def loft(m, st, mat, n=14, p=2.4, step=5, soft=50):
    """A shaped limb through stations (x, y, z, half width, half height), smooth in place and in size"""
    out = []
    for i in range(len(st) - 1):
        a, b, c, d = st[max(0, i - 1)], st[i], st[i + 1], st[min(len(st) - 1, i + 2)]
        for k in range(step):
            t = k / step
            out.append([.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in range(5)] if step > 1 else b)
    out.append(st[-1])
    K = len(out) - 1
    sweep(m, [o[:3] for o in out], oval(1, 1, n, p), mat, scale=lambda t: tuple(out[round(t * K)][3:5]), soft=soft)


def _fn(v):
    return v if callable(v) else (lambda t: v)


def strap(m, path, w, h, mat, side=X, k=10, sq=.75, soft=50):
    """A bar with rounded edges along a path. w: its width along side, h: its thickness across, both may be functions of 0 to 1 along the way"""
    P = [Vector(p) for p in path]
    N = len(P)
    w, h, side = _fn(w), _fn(h), Vector(side).normalized()
    bm = bmesh.new()
    rows = []
    for i, p in enumerate(P):
        t = (P[min(N - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        a = (side - t * side.dot(t)).normalized()
        b = t.cross(a)
        q = i / (N - 1)
        row = []
        for j in range(k):
            g = 2 * PI * (j + .5) / k
            c, s = math.cos(g), math.sin(g)
            row.append(bm.verts.new(p + a * (math.copysign(abs(c) ** sq, c) * w(q) / 2) + b * (math.copysign(abs(s) ** sq, s) * h(q) / 2)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(k):
            bm.faces.new((a[j], a[(j + 1) % k], b[(j + 1) % k], b[j]))
    bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    m._bevel(bm, 0)
    m.add(bm, mat, None, soft)


def keys(*kv):
    """A soft step through (place, value) pairs, places from 0 to 1"""
    def f(t):
        for (a, u), (b, v) in zip(kv, kv[1:]):
            if t <= b:
                q = (t - a) / max(1e-6, b - a)
                q = max(0, min(1, q))
                return u + (v - u) * q * q * (3 - 2 * q)
        return kv[-1][1]
    return f


@contextmanager
def aim(m, a, b=None, roll=0):
    """Draw as if standing at a and looking up at b: +Y runs from a to b"""
    a = Vector(a)
    d = (Vector(b) - a) if b is not None else Y
    q = Y.rotation_difference(d).to_matrix().to_4x4()
    m.stack.append(m.stack[-1] @ Matrix.Translation(a) @ q @ Matrix.Rotation(roll, 4, "Y"))
    try:
        yield d.length
    finally:
        m.stack.pop()


def spring(m, R, r, h, turns, mat, seg=12, n=5, R2=None):
    """A spring standing on 0,0,0"""
    N = int(turns * seg)
    R2 = R if R2 is None else R2
    m.tube([((R + (R2 - R) * i / N) * math.cos(2 * PI * i / seg), h * i / N, (R + (R2 - R) * i / N) * math.sin(2 * PI * i / seg)) for i in range(N + 1)], r, mat, n=n)


def helix(m, R, r, z0, z1, turns, mat, per=12, n=5, rk=None):
    """Wire wound round the barrel's axis"""
    N = int(turns * per)
    m.tube([((R if rk is None else rk(i / N)) * cos(2 * PI * i / per), (R if rk is None else rk(i / N)) * sin(2 * PI * i / per), z0 + (z1 - z0) * i / N) for i in range(N + 1)], r, mat, n=n)


def ring(m, p, d, R, r, mat, n=16, k=6):
    with aim(m, p, Vector(p) + Vector(d)):
        m.torus(0, 0, 0, R, r, mat, n=n, k=k)


def screw(m, p, out, r=.006, mat=BRASS, h=.003):
    """A slotted screw head, out: the way it faces"""
    p = Vector(p)
    with aim(m, p - Vector(out) * .001, p + Vector(out) * h, roll=.6):
        m.cyl(0, 0, 0, r, h + .001, mat, n=10, bev=.0008)
        m.box(0, h + .0008, 0, r * 1.5, .0007, r * .3, INK, bev=0)


def fletch(m, z, L, h, r, mat, turn=0.0, n=3):
    """Feathers round a bolt that lies along Z on the line 0,0"""
    for i in range(n):
        a = turn + i * 2 * PI / n
        c, s = math.sin(a), math.cos(a)
        v = [(c * r, s * r, z), (c * (r + h * .75), s * (r + h * .75), z - .004), (c * (r + h), s * (r + h), z + L * .15), (c * (r + h * .55), s * (r + h * .55), z + L * .6), (c * r, s * r, z + L)]
        o = Vector((s, -c, 0)) * .0009
        vs = [tuple(Vector(q) + o) for q in v] + [tuple(Vector(q) - o) for q in v]
        bm = bmesh.new()
        q = [bm.verts.new(p) for p in vs]
        bm.faces.new(q[:5])
        bm.faces.new(q[5:][::-1])
        for j in range(5):
            bm.faces.new((q[j], q[5 + j], q[5 + (j + 1) % 5], q[(j + 1) % 5]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        m._bevel(bm, 0)
        m.add(bm, mat)
