"""Builds every character for Deadbell. Run: /opt/venv/bpy/bin/python art/people.py [names...]
Writes public/assets/people.json and people.bin. With names, only those are rebuilt (others come from the cache in art/.cache)."""
import os, pickle, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from peoplelib import *  # noqa

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "public", "assets", "people")

# palette
SKIN_D = "#8fa3a0"   # the Hushed: pallid blue-gray
SKIN_D2 = "#7c9291"
SICK = "#8dff2e"     # sickly green glow
WOUND = "#5a2f35"
TINT = "#c9c6bd"     # light base for areas the instance tint colors
BRONZE = "#c4853a"
LEATHER = "#6b4326"
IRON = "#5d6468"


def skel(h=1.75, sh=0.19, hip=0.10, up=0.27, fo=0.25, leg=0.52, ang=30, neck=0.09, lean=0.0):
    s = h / 1.75
    L = leg * h
    hipy = L + 0.02 * s
    chest = hipy + (h * 0.84 - hipy) * 0.62
    ny = h * 0.84
    a = math.radians(ang); b = math.radians(ang - 8)
    sy = ny - 0.065 * s
    J = [None] * 17
    J[0] = [0, hipy, 0]; J[1] = [0, hipy + (chest - hipy) * 0.42, 0]; J[2] = [0, chest, lean * 0.6]
    J[3] = [0, ny, lean]; J[4] = [0, ny + neck * s, lean + 0.015]
    for sg, o in ((1, 5), (-1, 8)):
        x = sh * s
        ex, ey = x + math.sin(a) * up * s, sy - math.cos(a) * up * s
        J[o] = [sg * x, sy, lean * 0.8]
        J[o + 1] = [sg * ex, ey, lean * 0.8]
        J[o + 2] = [sg * (ex + math.sin(b) * fo * s), ey - math.cos(b) * fo * s, lean * 0.8 + 0.03]
    for sg, o in ((1, 11), (-1, 14)):
        J[o] = [sg * hip * s, L, 0]; J[o + 1] = [sg * hip * 1.1 * s, L * 0.53, 0.012]; J[o + 2] = [sg * hip * 1.15 * s, 0.085 * s, -0.02]
    return np.array(J, float)


def tone(col, var=0.12, f=9, seed=1, base=None):
    """flat color with soft mottling, optional second color near the ground"""
    a = hexc(col)

    def g(v):
        n = vnoise(v, f, seed)[:, None]
        c = a * (1 - var + 2 * var * n)
        if base:
            t = (ss(0.5, 0.05, v[:, 1]) * 0.7)[:, None]
            c = c * (1 - t) + hexc(base) * t
        return c
    return g


def split(top, bottom, y, soft=0.01, var=0.08):
    a, b = hexc(top), hexc(bottom)

    def g(v):
        t = ss(y - soft, y + soft, v[:, 1])[:, None]
        return (a * t + b * (1 - t)) * (1 - var + 2 * var * vnoise(v, 11, 4)[:, None])
    return g


# ------------------------------------------------------------------ shared body pieces
def head(ch, skin="#b07a55", s=1.0, hair=None, jaw=1.0, nose=1.0, gaunt=0.0, tris=420, lips=None, eyes="dark", off=(0, 0, 0), bind=4, mouth=0.0, beard=None, blind=False, old=0, nk=1.0, teeth=False):
    """A sculpted head on the head joint. Returns its center."""
    c = ch.J[bind] + V([0, 0.105 * s, 0.022 * s]) + V(off, float)
    P = lambda x, y, z: c + V([x, y, z]) * s
    f = U(ell(P(0, 0.022, -0.012), V([0.084, 0.098, 0.1]) * s), ell(P(0, -0.052, 0.024), V([0.060 * jaw, 0.062, 0.066]) * s), k=0.05 * s)
    f = U(f, ell(P(0, -0.095, 0.052), V([0.026 * jaw, 0.022, 0.024]) * s), k=0.03 * s)                     # chin
    f = U(f, mirror(ell(P(0.043, -0.012, 0.064) - V([c[0], 0, 0]), V([0.03, 0.02, 0.022]) * s)) if abs(c[0]) < 1e-6 else ell(P(0, -0.012, 0.064), V([0.06, 0.02, 0.022]) * s), k=0.02 * s)
    f = U(f, cone(P(0, 0.02, 0.083), P(0, -0.022, 0.108 + 0.008 * nose), 0.011 * s, 0.017 * s * nose), k=0.014 * s)      # nose
    f = U(f, cone(P(-0.045, 0.036, 0.077), P(0.045, 0.036, 0.077), 0.013 * s, 0.013 * s), k=0.018 * s)       # brow
    f = U(f, cone(ch.J[3] + V([off[0], -0.03, off[2] * 0.3]) if bind == 4 else P(0, -0.2, -0.01), P(0, -0.06, -0.012), 0.056 * s * nk, 0.05 * s * nk), k=0.03 * s)  # neck
    cuts = [ell(P(sg * 0.034, 0.012, 0.094), V([0.021, 0.0135, 0.02]) * s) for sg in (1, -1)]
    if gaunt:
        cuts += [ell(P(sg * 0.062, -0.05, 0.06), V([0.02, 0.034, 0.03]) * s * (0.8 + 0.4 * gaunt)) for sg in (1, -1)]
    if mouth:
        cuts.append(ell(P(0, -0.062 - 0.01 * mouth, 0.088), V([0.026, 0.012 + 0.02 * mouth, 0.03]) * s))
    f = sub(f, *cuts, k=0.012 * s)
    ears = [ell(P(sg * 0.088, 0.0, -0.006), V([0.012, 0.028, 0.019]) * s, (0, sg * 20, 0)) for sg in (1, -1)]
    f = U(f, *ears, k=0.01 * s)
    sk = hexc(skin)

    def col(v):
        q = (v - c) / s
        cc = sk * (0.94 + 0.12 * vnoise(v, 22, 7))[:, None]
        fr = q[:, 2] > 0.03
        red = np.exp(-(((np.abs(q[:, 0]) - 0.045) / 0.022) ** 2 + ((q[:, 1] + 0.02) / 0.02) ** 2)) * fr
        cc = cc * (1 - 0.18 * red[:, None] * V([0, 1, 1]))
        so = np.exp(-(((np.abs(q[:, 0]) - 0.034) / 0.021) ** 2 + ((q[:, 1] - 0.012) / 0.016) ** 2)) * fr
        cc = cc * (1 - (0.5 if gaunt else 0.3) * so[:, None])
        li = np.exp(-((q[:, 0] / 0.024) ** 2 + ((q[:, 1] + 0.064) / 0.0085) ** 2)) * (q[:, 2] > 0.06)
        cc = cc * (1 - li[:, None]) + (hexc(lips) if lips else sk * V([0.72, 0.5, 0.5])) * li[:, None]
        if mouth:
            mm = np.linalg.norm((q - V([0, -0.062 - 0.01 * mouth, 0.088])) / V([0.026, 0.012 + 0.02 * mouth, 0.03]), axis=1)
            mk = ss(1.25, 1.02, mm)[:, None]
            cc = cc * (1 - mk) + hexc("#451820") * mk
        if beard:
            b = ss(-0.03, -0.055, q[:, 1]) * ss(0.0, 0.03, q[:, 2]) * (1 - li)
            cc = cc * (1 - 0.8 * b[:, None]) + hexc(beard) * 0.8 * b[:, None]
        if hair:
            hl = ss(0.05, 0.058, q[:, 1] + np.maximum(0, -q[:, 2]) * 1.1 - np.maximum(0, np.abs(q[:, 0]) - 0.05) * 0.4)
            cc = cc * (1 - hl[:, None]) + hexc(hair) * (0.8 + 0.4 * vnoise(v, 40, 3)[:, None]) * hl[:, None]
        return cc
    ch.blob(f, tris, col, "head" if bind == 4 else bind, vox=0.0095 * s, rough=0.62, crease=75)
    if teeth:
        yt, yb = -0.062 - 0.01 * mouth + 0.012 + 0.017 * mouth, -0.062 - 0.01 * mouth - 0.010 - 0.017 * mouth
        for i in range(5):
            x = -0.016 + i * 0.008
            ch.tube([P(x, yt, 0.09 - abs(x) * 0.5), P(x, yt - 0.014, 0.094 - abs(x) * 0.5)], [0.0042 * s, 0.0015 * s], "#d8d2b0", bind, seg=3)
            ch.tube([P(x, yb, 0.084 - abs(x) * 0.5), P(x, yb + 0.013, 0.09 - abs(x) * 0.5)], [0.0042 * s, 0.0015 * s], "#d8d2b0", bind, seg=3)
    if not blind:
        for sg in (1, -1):
            e = P(sg * 0.034, 0.013, 0.0785)
            if eyes == "dark":
                ch.blob(ell(e, 0.0155 * s), 40, "#efe6d8", bind, vox=0.007 * s, rough=0.2, crease=80)
                ch.blob(ell(e + V([sg * -0.002, -0.001, 0.0115]) * s, V([0.0085, 0.0095, 0.007]) * s), 24, "#23170f", bind, vox=0.005 * s, rough=0.15, crease=80)
                ch.tube([P(sg * 0.014, 0.031, 0.092), P(sg * 0.036, 0.038, 0.094), P(sg * 0.058, 0.03, 0.08)], [0.004 * s, 0.006 * s, 0.003 * s], hair or "#2b1b12", bind, seg=4)
            elif eyes:
                ch.blob(ell(e, 0.0165 * s), 36, eyes, bind, vox=0.0075 * s, emis=1.0, crease=80)
    return c


def hair_shell(ch, c, s, col, f_extra=(), tris=260, cut_y=0.02, bind=4, puff=1.08, back=0.0):
    """hair as one carved mass"""
    P = lambda x, y, z: c + V([x, y, z]) * s
    f = ell(P(0, 0.03, -0.014), V([0.09, 0.1, 0.107]) * s * puff)
    if f_extra: f = U(f, *[g(P, s) for g in f_extra], k=0.03 * s)
    f = sub(f, ell(P(0, -0.055, 0.085), V([0.085, 0.115, 0.075]) * s), k=0.012 * s)
    f = disp(f, lambda p: 0.004 * s * np.sin(np.arctan2(p[:, 0] - c[0], p[:, 2] - c[2]) * 17 + p[:, 1] * 30))
    ch.blob(f, tris, lambda v: hexc(col) * (0.7 + 0.6 * vnoise(v * V([1, 0.25, 1]), 60, 2))[:, None], bind, vox=0.0105 * s, rough=0.7, crease=60)


def hand(ch, side, col, s=1.0, tris=150, curl=0.5, claw=0.0, emis=0.0):
    o = 7 if side > 0 else 10
    w, e = ch.J[o], ch.J[o - 1]
    d = (w - e) / np.linalg.norm(w - e)
    x = V([side * 1.0, 0, 0]); f = V([0, 0, 1.0]) - d * d[2]; f /= np.linalg.norm(f)
    inn = np.cross(d, f) * side      # palm faces the leg
    if inn[0] * side > 0: inn = -inn
    P = lambda a, b, c: w + (d * a + f * b + inn * c) * s
    parts = [ell(P(0.045, 0, 0), V([0.03, 0.05, 0.043]) * s, (0, 0, 0)), cone(P(-0.02, 0, 0), P(0.03, 0, 0), 0.03 * s, 0.032 * s)]
    ln = 0.05 + 0.05 * claw
    for i in range(4):
        b = 0.031 - i * 0.021
        k = P(0.078 - abs(i - 1.3) * 0.004, b, 0)
        m = P(0.078 + ln * 0.6, b * 1.12, 0.012 + 0.02 * curl)
        t = P(0.078 + ln * (1.05 - 0.3 * curl), b * 1.15, 0.02 + 0.045 * curl)
        parts += [cone(k, m, 0.0115 * s, 0.0105 * s), cone(m, t, 0.0105 * s, (0.008 - 0.004 * claw) * s)]
    parts += [cone(P(0.025, 0.03, 0.006), P(0.06, 0.062, 0.016), 0.013 * s, 0.011 * s), cone(P(0.06, 0.062, 0.016), P(0.092, 0.064, 0.026), 0.011 * s, 0.008 * s)]
    ch.blob(U(*parts, k=0.008 * s), tris, col, o, vox=0.0085 * s, rough=0.8, emis=emis, crease=70)


def boot(ch, side, col, s=1.0, top=0.26, tris=170, sole="#2a211b", w=1.0, bare=False):
    o = 13 if side > 0 else 16
    a = ch.J[o]; k = ch.J[o - 1]
    x = a[0]
    y0 = 0.0
    P = lambda dx, y, z: V([x + dx * s * side, y0 + y * s, a[2] + z * s])
    up = a + (k - a) * min(1, top / max(0.1, (k - a)[1]))
    f = U(ell(P(0.004, 0.045, 0.1), V([0.05 * w, 0.042, 0.085]) * s), ell(P(0, 0.05, -0.005), V([0.044 * w, 0.05, 0.055]) * s), cone(P(0, 0.06, 0.0), up, 0.045 * s * w, 0.06 * s * w), k=0.04 * s)
    sl = rbox(P(0.004, 0.012, 0.05), V([0.045 * w, 0.016, 0.118]) * s, 0.014 * s)
    f = U(f, sl, k=0.008 * s)

    def g(v):
        c = col(v) if callable(col) else np.tile(hexc(col), (len(v), 1))
        c = c * (0.85 + 0.3 * vnoise(v, 20, 8))[:, None]
        t = ss(0.028 * s, 0.02 * s, v[:, 1])[:, None]
        return c if bare else c * (1 - t) + hexc(sole) * t
    ch.blob(f, tris, g, (o - 1, o), vox=0.0125 * s, rough=0.6, crease=60)


def sleeve(ch, side, r=(0.075, 0.062, 0.05), col="#888", fold=0.09, seg=10, cuff=None, to=0.93, puff=0.0, **kw):
    o = 5 if side > 0 else 8
    a, e, w = ch.J[o], ch.J[o + 1], ch.J[o + 2]
    k_ = r[0] / 0.075
    en = e + (w - e) * to
    pts = [a + V([-side * 0.075, 0.0, 0]) * k_, a + V([-side * 0.028, 0.004, 0]) * k_ + (e - a) * 0.06, a + (e - a) * 0.45, a + (e - a) * 0.82, e + (w - e) * 0.06, e + (w - e) * 0.35, e + (w - e) * 0.7 * to, en]
    ra = [r[0] * 0.7, r[0] * 0.98, r[0] * 0.94, r[1] * 1.02, r[1] * 1.03, r[1], r[2] * 1.05, r[2] * 1.08]
    rn = [0.0, 0.2, 0.7, 1.3, 1.4, 1.0, 0.8, 0.4]

    def fo(t, u):
        i = min(7, int(round(u * 7)))
        return 1 + fold * rn[i] * math.sin(t * 3 + i * 2.1) + fold * 0.4 * math.sin(t * 5 - i * 3)
    ch.tube(pts, ra, col, "armL" if side > 0 else "armR", seg=seg, fold=fo, hem=0.0 if cuff else 0.03, cap=(True, True), **kw)
    if cuff:
        d = (w - e) / np.linalg.norm(w - e)
        ch.tube([en - d * 0.05, en - d * 0.045, en + d * 0.005, en + d * 0.01], [r[2] * 1.1, r[2] * 1.32, r[2] * 1.4, r[2] * 1.2], cuff, o + 1, seg=seg, hem=0.03, crease=40, **{k: v for k, v in kw.items() if k != "tint"})


def leg(ch, side, r=(0.1, 0.072, 0.06), col="#555", fold=0.08, seg=10, to=0.86, **kw):
    o = 11 if side > 0 else 14
    a, k, f = ch.J[o], ch.J[o + 1], ch.J[o + 2]
    pts = [a + V([-side * 0.01, 0.07, 0]), a + (k - a) * 0.1, a + (k - a) * 0.5, a + (k - a) * 0.88, k + (f - k) * 0.1 * to, k + (f - k) * 0.55 * to, k + (f - k) * to]
    ra = [r[0] * 0.95, r[0], r[0] * 0.88, r[1] * 1.03, r[1] * 1.03, r[1] * 0.98, r[2]]

    def fo(t, u):
        i = int(round(u * 6))
        return 1 + fold * [0, .4, .5, 1, 1.1, .8, .8][i] * math.sin(t * 3 + i * 1.7) + fold * 0.4 * math.sin(t * 5 + i)
    ch.tube(pts, ra, col, "legL" if side > 0 else "legR", seg=seg, fold=fo, hem=0.03, **kw)


def torso(ch, w=0.2, d=0.125, col="#777", waist=0.9, hem=None, flare=1.3, skirt=0.7, fold=0.05, folds=9, seg=20, neck=0.07, open_=0.0, chestd=1.0, belly=0.0, hemd=0.08, ragged=0.0, sh=None, slit=0.0, trim=0.0, back=0.0, **kw):
    """coat or shirt from the collar down. hem = height it ends at"""
    J = ch.J
    ny, sy, hy, cy = J[3][1], J[5][1], J[0][1], J[2][1]
    z = lambda y: np.interp(y, [hy, cy, ny], [J[0][2], J[2][2], J[3][2]])
    hem = hem if hem is not None else hy - 0.12
    sh = sh or w
    ys = [ny + 0.015, sy + 0.035, sy - 0.005, sy - 0.08, cy - 0.02, (cy + hy) / 2 + 0.02, hy + 0.04]
    rx = [neck, sh * 0.68, sh * 0.97, w * 1.0, w * 0.97, w * waist * 0.98, w * waist]
    rz = [neck * 0.95, d * 0.72, d * 0.92, d * 1.05 * chestd, d * 1.03 * chestd, d * (0.95 + belly * 0.5), d * (0.96 + belly * 0.4)]
    zo = [0.0, -0.008, -0.004, 0.006 * chestd, 0.008, 0.008 + belly * 0.05, belly * 0.03]
    n = max(1, int(round((hy - hem) / 0.13)))
    for i in range(1, n + 1):
        t = i / n
        ys.append(hy + 0.04 + (hem - hy - 0.04) * t)
        k = waist + (flare - waist) * (t ** 0.8)
        rx.append(w * k); rz.append(d * (0.96 + (flare * 1.08 - 0.96) * t ** 0.8)); zo.append(0)
    if trim:
        ys.insert(-1, ys[-1] + trim); ys.insert(-1, ys[-2] - 0.004)
        for q in (rx, rz, zo): q.insert(-1, q[-1] * 0.985); q.insert(-1, q[-1])
    rings = [([0, y, z(y) + o], a, b) for y, a, b, o in zip(ys, rx, rz, zo)]
    m = len(rings) - 1

    def fo(t, u):
        i = u * m
        k = ss(5.0, m, i) if m > 5 else 0
        r = 1 + fold * (0.3 + k) * math.sin(t * folds + 0.7 + i * 0.12) * (0.65 + 0.35 * math.sin(t * 2 + 1))
        if slit and i > 6: r *= 1 - slit * k * max(0, 1 - (min(t, 2 * math.pi - t) / 0.3) ** 2)
        if back and i > 6: r *= 1 + back * k * max(0, -math.cos(t))
        if ragged and i > m - 0.5: r *= 1 - ragged * abs(math.sin(t * 5 + 1.3))
        return r
    ch.loft(rings, col, f"skirt{skirt}", seg=seg, fold=fo, hem=hemd, cap=(True, True), power=2.25, **kw)
    return rings, z


def collar(ch, r=0.085, h=0.06, col="#555", out=1.35, seg=14, bind=(2, 3), zoff=0.0, **kw):
    p = ch.J[3]
    c = lambda y, zz=0: [p[0], p[1] + y, p[2] + zz + zoff]
    ch.loft([(c(-0.02), r * 1.15, r * 1.1), (c(h * 0.8, 0.0), r * 1.06, r), (c(h), r * 1.14, r * 1.08), (c(h * 0.78), r * (1 + (out - 1) * 0.55), r * (1 + (out - 1) * 0.5)), (c(h * 0.05, 0.004), r * out, r * out * 0.94)], col, bind, seg=seg, cap=(False, False), hem=0.01, **kw)


def scarf(ch, r=0.1, col="#e0cda4", th=0.032, bind=(2, 3), tail=None, seg=14, y=0.02, wraps=2):
    p = ch.J[3]
    for w in range(wraps):
        pts = []
        n = seg
        rr = r * (1.0 + 0.12 * (wraps - 1 - w))
        ring = [(math.sin(2 * math.pi * i / n), math.cos(2 * math.pi * i / n)) for i in range(n + 1)]
        P_ = [[p[0] + a * rr, p[1] + y + w * th * 1.05 + 0.012 * math.sin(i * 1.3 + w) - 0.018 * b, p[2] + b * rr * 0.92] for i, (a, b) in enumerate(ring)]
        ch.tube(P_, [(th * (0.95 + 0.12 * math.sin(i * 2.3)), th * 0.75) for i in range(n + 1)], tone(col, 0.14, 25, w + 3), bind, seg=6, cap=(False, False), ref=(0, 1, 0), crease=70)
    if tail:
        for (x, z, l, b) in tail:
            a = V([p[0] + x, p[1] + y, p[2] + z])
            pts = [a, a + V([x * 0.25, -l * 0.3, z * 0.35]), a + V([x * 0.2, -l * 0.65, z * 0.4]), a + V([x * 0.35, -l, z * 0.42])]
            ch.tube(pts, [(0.032, 0.014), (0.045, 0.012), (0.05, 0.011), (0.052, 0.008)], tone(col, 0.14, 25, 5), b, seg=6, ref=(0, 0, 1), crease=60)


def belt(ch, w, d, y, col=LEATHER, th=0.03, buckle=BRONZE, z=0, bind="torso", seg=20):
    ch.loft([([0, y + th, z], w, d), ([0, y + th * 0.9, z], w * 1.045, d * 1.06), ([0, y - th * 0.9, z], w * 1.045, d * 1.06), ([0, y - th, z], w, d)], tone(col, 0.1), bind, seg=seg, cap=(False, False), power=2.25, rough=0.55, crease=40)
    if buckle: ch.box([0, y, z + d * 1.07], [0.06, 0.05, 0.014], buckle, bind, rough=0.35, metal=0.7)


def strap(ch, pts, col=LEATHER, w=0.024, bind="torso_noarm", **kw):
    ch.tube(pts, [(w, 0.008)] * len(pts), col, bind, seg=4, crease=30, rough=0.6, **kw)


BUILD = {}


def person(fn):
    BUILD[fn.__name__] = fn
    return fn


# ------------------------------------------------------------------ Ringers
def buttons(c, x, y0, n, step, z, r=0.013):
    for i in range(n):
        c.lathe([(0.001, 0.009), (r * 0.85, 0.006), (r, 0)], BRONZE, "torso", [x, y0 - i * step, z], (84, 0, 0), 6, rough=0.3, metal=0.8, emis=0.05)


def trimmed(main, trim, hem, h=0.045, front=0.026, x0=0.0, dark=None):
    a, b = hexc(main), hexc(trim)

    def g(v):
        k = a * (0.86 + 0.26 * vnoise(v, 8, 2))[:, None]
        t = np.maximum(ss(hem + h + 0.004, hem + h - 0.004, v[:, 1]), (ss(front, front * 0.5, np.abs(v[:, 0] - x0)) * (v[:, 2] > 0.04) if front > 0 else 0))[:, None]
        return k * (1 - t) + b * (0.9 + 0.2 * vnoise(v, 20, 5))[:, None] * t
    return g


@person
def mara():
    J = skel(1.72, sh=0.18)
    c = Char("mara", J)
    OC, TR = "#d8983a", "#6e3a20"
    h = head(c, "#b0744c", 1.2, hair="#2a1911", lips="#9c4a40", tris=400)
    hair_shell(c, h, 1.2, "#2a1911", tris=200, puff=1.07, f_extra=[lambda P, s: cone(P(0.055, -0.03, -0.045), P(0.08, -0.095, -0.015), 0.04 * s, 0.026 * s), lambda P, s: cone(P(-0.055, -0.03, -0.045), P(-0.08, -0.095, -0.015), 0.04 * s, 0.026 * s), lambda P, s: ell(P(0, -0.04, -0.07), V([0.08, 0.07, 0.045]) * s)])
    hc = h + V([0, 0.082, -0.008])
    c.loft([(hc + V([0, -0.014, 0]), 0.114, 0.13, -6), (hc + V([0, 0.02, 0]), 0.118, 0.134, -6), (hc + V([0, 0.044, -0.002]), 0.156, 0.166, -8), (hc + V([0, 0.082, -0.008]), 0.15, 0.158, -10), (hc + V([0, 0.1, -0.012]), 0.09, 0.095, -12)],
           split("#c4532c", "#4a2a1c", hc[1] + 0.024, 0.004), "head", seg=16, rough=0.8, crease=48)
    c.tube([hc + V([-0.106, -0.004, 0.07]), hc + V([-0.064, -0.014, 0.142]), hc + V([0, -0.02, 0.166]), hc + V([0.064, -0.014, 0.142]), hc + V([0.106, -0.004, 0.07])], [(0.02, 0.006), (0.04, 0.007), (0.046, 0.007), (0.04, 0.007), (0.02, 0.006)], "#2c1d17", "head", seg=5, ref=(0, 1, 0), rough=0.3, crease=50)
    c.lathe([(0.001, 0.014), (0.02, 0.011), (0.027, 0.0)], BRONZE, "head", hc + V([0, 0.034, 0.158]), (78, 0, 0), 8, rough=0.3, metal=0.8, emis=0.1)
    torso(c, 0.185, 0.125, trimmed(OC, TR, 0.5), hem=0.5, flare=1.55, skirt=0.75, fold=0.1, folds=6, seg=26, waist=0.82, slit=0.3, trim=0.05)
    collar(c, 0.088, 0.075, tone(TR), out=1.45, seg=12)
    scarf(c, 0.094, "#f0e0b8", 0.036, tail=[(0.05, 0.115, 0.3, (1, 2))], seg=12)
    belt(c, 0.16, 0.128, J[0][1] + 0.05, LEATHER)
    for s in (1, -1):
        sleeve(c, s, (0.074, 0.062, 0.05), tone(OC, 0.14, 8), cuff=tone(TR))
        hand(c, s, tone("#6b442a"), 1.15, tris=130)
        leg(c, s, (0.095, 0.07, 0.062), tone("#5a4c3c"), seg=8)
        boot(c, s, tone("#8a4524"), 1.12, top=0.32, tris=150)
        c.box([s * 0.14, J[0][1] - 0.02, 0.12], [0.09, 0.085, 0.04], tone("#96602a"), (0, 11 if s > 0 else 14), (0, s * 22, 0), 0.012)
    buttons(c, 0.05, J[2][1] + 0.06, 3, 0.09, 0.136)
    y = J[2][1]
    c.box([0, y + 0.03, -0.155], [0.2, 0.28, 0.05], tone(LEATHER), "torso_noarm", bevel=0.015)
    c.bell([0, y - 0.13, -0.25], 0.16, "torso_noarm", BRONZE, (-8, 0, 0), 14)
    strap(c, [[-0.09, J[3][1] - 0.0, -0.1], [-0.118, J[5][1] + 0.07, 0.02], [-0.115, y + 0.1, 0.142], [-0.07, y - 0.01, 0.166], [0.02, y - 0.12, 0.166], [0.1, J[1][1] + 0.03, 0.14], [0.17, J[1][1] + 0.01, 0.06], [0.175, J[1][1] + 0.02, -0.05], [0.09, y - 0.08, -0.145]], "#5e381e", 0.022)
    c.bell([0.2, J[0][1] - 0.09, 0.03], 0.042, (0, 11), BRONZE, (0, 0, 8), 8)
    return c


@person
def wren():
    J = skel(1.64, sh=0.165, hip=0.09)
    c = Char("wren", J)
    RED, CREAM = "#b8432a", "#e6d6b0"
    h = head(c, "#e0b08a", 1.18, hair="#5a2d1a", lips="#a5564a", tris=360)
    # mask
    P = lambda x, y, z: h + V([x, y, z]) * 1.18
    c.blob(disp(U(ell(P(0, -0.062, 0.028), V([0.07, 0.056, 0.078]) * 1.18), cone(P(0, -0.03, 0.09), P(0, -0.05, 0.095), 0.02, 0.024), k=0.03), lambda p: 0.003 * np.sin(p[:, 1] * 160)), 130, tone(CREAM, 0.1, 30), (3, 4), vox=0.012)
    # hood, open at the front, with a soft point at the back
    hood = U(ell(P(0, 0.028, -0.022), V([0.114, 0.124, 0.128]) * 1.18), cone(P(0, 0.07, -0.08), P(0, 0.015, -0.17), 0.06, 0.018), cone(P(0, -0.06, -0.03), P(0, -0.13, -0.02), 0.11, 0.125), k=0.05)
    hood = sub(hood, ell(P(0, -0.004, 0.075), V([0.085, 0.108, 0.13]) * 1.18), ell(P(0, 0.0, -0.005), V([0.094, 0.106, 0.108]) * 1.18), k=0.01)
    hood = disp(hood, lambda p: 0.004 * np.sin(np.arctan2(p[:, 0], p[:, 1] - h[1]) * 9))
    hq = h.copy()

    def hc(v):
        q = (v - hq) / 1.18
        r = np.linalg.norm((q - V([0, 0.0, -0.005])) / V([0.094, 0.106, 0.108]), axis=1)
        t = ss(1.12, 1.03, r)[:, None]
        return hexc(RED) * (0.85 + 0.3 * vnoise(v, 9, 1))[:, None] * (1 - t) + hexc("#4a1d16") * t
    c.blob(hood, 420, hc, (3, 4), vox=0.0125, rough=0.9, crease=65)
    # shoulder cape
    ny = J[3][1]
    c.loft([([0, ny + 0.03, -0.01], 0.1, 0.1), ([0, ny - 0.035, -0.008], 0.165, 0.125), ([0, ny - 0.085, -0.005], 0.225, 0.155), ([0, ny - 0.2, 0], 0.262, 0.185), ([0, ny - 0.3, -0.005], 0.285, 0.21), ([0, ny - 0.335, -0.01], 0.29, 0.216)],
           lambda v: hexc(RED) * (0.84 + 0.3 * vnoise(v, 8, 2))[:, None] * (1 - 0.35 * ss(ny - 0.3, ny - 0.32, v[:, 1]))[:, None], lambda v: c.w_torso(v), seg=22, hem=0.06, cap=(False, False),
           fold=lambda t, u: 1 + 0.085 * u * math.sin(7 * t + 0.6) - (0.12 * u if min(t, 6.283 - t) < 0.2 else 0), rough=0.9)
    c.lathe([(0.001, 0.014), (0.02, 0.011), (0.027, 0.0)], BRONZE, 2, [0, ny - 0.04, 0.128], (60, 0, 0), 8, rough=0.3, metal=0.8, emis=0.1)
    torso(c, 0.15, 0.105, trimmed(CREAM, "#8c5a30", J[0][1] - 0.17, 0.03, 0.0), hem=J[0][1] - 0.17, flare=1.3, waist=0.84, fold=0.09, folds=5, seg=18, skirt=0.8, trim=0.03, slit=0.25)
    belt(c, 0.128, 0.108, J[0][1] + 0.045, LEATHER, seg=16)
    for s in (1, -1):
        sleeve(c, s, (0.058, 0.05, 0.04), tone("#a8926a", 0.12, 10), seg=8)
        o = 6 if s > 0 else 9
        e, w = J[o], J[o + 1]
        d = (w - e)
        for i in range(4): c.tube([e + d * (0.28 + i * 0.16), e + d * (0.28 + i * 0.16 + 0.13)], [0.05 - i * 0.002, 0.047 - i * 0.002], tone("#7a4a28"), o, seg=8, crease=40)
        hand(c, s, tone("#7a4a28"), 1.02, tris=120)
        leg(c, s, (0.08, 0.06, 0.052), tone("#6b5a48"), seg=8)
        boot(c, s, tone("#6e3b22"), 1.0, top=0.36, tris=150, w=0.92)
    # quiver
    y = J[2][1]
    c.tube([[0.1, y - 0.24, -0.17], [-0.02, y + 0.0, -0.215], [-0.09, y + 0.15, -0.21]], [(0.05, 0.036), (0.056, 0.042), (0.06, 0.046)], split("#8a5228", "#5e381e", y - 0.16), "torso_noarm", seg=8, crease=45)
    for i, (dx, dz) in enumerate([(0, 0), (0.026, 0.012), (-0.02, 0.018), (0.008, -0.022), (-0.024, -0.014)]):
        a = V([-0.09 + dx, y + 0.12, -0.21 + dz]); b = a + V([-0.075, 0.2 + 0.02 * (i % 3), 0.0])
        c.tube([a, b], [0.006, 0.006], "#cbb38a", "torso_noarm", seg=4)
        c.box(b - V([-0.012, 0.035, 0]), [0.036, 0.07, 0.005], CREAM if i % 2 else BRONZE, "torso_noarm", (0, i * 40, 20), 0)
    c.bell([-0.15, J[0][1] - 0.09, 0.05], 0.04, (0, 14), BRONZE, (0, 0, -8), 8)
    c.box([0.13, J[0][1] - 0.03, 0.08], [0.07, 0.08, 0.04], tone("#96602a"), (0, 11), (0, 40, 0), 0.012)
    return c


@person
def odell():
    J = skel(1.86, sh=0.225, hip=0.115)
    c = Char("odell", J)
    WINE, CREAM = "#8e3430", "#ecdfc0"
    h = head(c, "#7d5238", 1.24, hair="#b9b2a4", lips="#7a4038", tris=380, jaw=1.15, nose=1.25)
    P = lambda x, y, z: h + V([x, y, z]) * 1.24
    # beard and moustache
    bd = U(ell(P(0, -0.085, 0.04), V([0.072, 0.062, 0.06]) * 1.24), cone(P(0, -0.11, 0.055), P(0, -0.185, 0.05), 0.066, 0.03), cone(P(0.07, 0.0, 0.0), P(0.062, -0.06, 0.03), 0.02, 0.035), cone(P(-0.07, 0.0, 0.0), P(-0.062, -0.06, 0.03), 0.02, 0.035), k=0.03)
    bd = sub(bd, ell(P(0, -0.058, 0.105), V([0.03, 0.012, 0.03]) * 1.24), ell(P(0, 0.0, 0.05), V([0.07, 0.044, 0.09]) * 1.24), k=0.012)
    bd = disp(bd, lambda p: 0.004 * np.sin(p[:, 0] * 190 + p[:, 1] * 20))
    c.blob(bd, 300, lambda v: hexc("#cfc8ba") * (0.75 + 0.45 * vnoise(v * V([1, 0.3, 1]), 60, 2))[:, None], 4, vox=0.0115, crease=60)
    for s in (1, -1): c.tube([P(0, -0.036, 0.108), P(s * 0.034, -0.042, 0.1), P(s * 0.068, -0.03, 0.078)], [0.014, 0.017, 0.005], "#ddd6c8", 4, seg=5)
    # low crowned top hat
    t = h + V([0, 0.078, -0.012])
    c.loft([(t + V([0, 0.012, 0.004]), 0.118, 0.134, -7), (t + V([0, 0.002, 0.006]), 0.205, 0.225, -7), (t + V([0, 0.014, 0.006]), 0.21, 0.23, -7), (t + V([0, 0.022, 0.002]), 0.122, 0.138, -7), (t + V([0, 0.062, -0.002]), 0.12, 0.135, -7), (t + V([0, 0.066, -0.002]), 0.118, 0.133, -7), (t + V([0, 0.165, -0.014]), 0.134, 0.148, -9), (t + V([0, 0.176, -0.016]), 0.12, 0.134, -9)],
           lambda v: hexc("#4a2b2c") * (0.85 + 0.4 * vnoise(v, 12, 1))[:, None], 4, seg=18, crease=40, rough=0.6)
    c.loft([(t + V([0, 0.02, 0.002]), 0.127, 0.143, -7), (t + V([0, 0.06, -0.002]), 0.126, 0.141, -7)], "#d99a3e", 4, seg=16, cap=(False, False), rough=0.35, metal=0.5)
    hem = J[0][1] - 0.16
    torso(c, 0.225, 0.155, tone(CREAM, 0.08), hem=J[0][1] - 0.02, flare=1.0, waist=0.95, belly=0.55, seg=18, fold=0.0, chestd=1.0, sh=0.2)
    # waistcoat front
    c.loft([([0, J[2][1] + 0.1, 0.018], 0.2, 0.15), ([0, J[2][1] - 0.05, 0.02], 0.215, 0.166), ([0, J[1][1], 0.026], 0.222, 0.178), ([0, J[0][1] + 0.03, 0.02], 0.222, 0.172), ([0, J[0][1] - 0.05, 0.016], 0.226, 0.168)],
           lambda v: np.where((np.abs(v[:, 0]) < np.clip((v[:, 1] - J[2][1] + 0.06) * 0.55, 0, 1))[:, None], hexc(CREAM), hexc("#a8772e") * (0.85 + 0.3 * vnoise(v, 14, 1))[:, None]), "torso_noarm", seg=9, arc=(-1.0, 1.0), cap=(False, False), crease=60)
    buttons(c, 0.0, J[2][1] - 0.06, 4, 0.062, 0.196)
    c.tube([[0.02, J[1][1] - 0.02, 0.2], [0.07, J[1][1] - 0.065, 0.19], [0.13, J[1][1] - 0.02, 0.165]], [0.006, 0.006, 0.006], BRONZE, "torso_noarm", seg=4, metal=0.8, rough=0.3)
    # tailcoat, open in front, long behind
    cw = lambda v: hexc(WINE) * (0.84 + 0.3 * vnoise(v, 8, 2))[:, None]
    ny = J[3][1]
    rr = [([0, ny - 0.01, -0.008], 0.095, 0.095), ([0, J[5][1] + 0.03, -0.01], 0.165, 0.125), ([0, J[5][1] - 0.01, -0.006], 0.225, 0.15), ([0, J[5][1] - 0.1, 0], 0.236, 0.168), ([0, J[2][1] - 0.04, 0.0], 0.236, 0.175), ([0, J[1][1], 0.005], 0.236, 0.18), ([0, J[0][1] + 0.02, 0.0], 0.24, 0.185), ([0, J[0][1] - 0.14, -0.02], 0.265, 0.21), ([0, J[0][1] - 0.32, -0.05], 0.27, 0.23), ([0, J[0][1] - 0.5, -0.07], 0.25, 0.24)]
    g0 = [0.62, 0.62, 0.62, 0.66, 0.75, 0.82, 0.95, 1.35, 1.7, 1.95]
    n = 20
    vs, fs = [], []
    for i, (cc, rx, rz) in enumerate(rr):
        for j in range(n):
            a = g0[i] + (2 * math.pi - 2 * g0[i]) * j / (n - 1)
            f = 1 + 0.05 * ss(5, 9, V([i]))[0] * math.sin(a * 6)
            if i > 6 and abs(a - math.pi) < 0.16: f *= 0.9
            vs.append([math.sin(a) * rx * f, cc[1], math.cos(a) * rz * f + cc[2]])
    m = len(rr)
    k0 = len(vs)
    vs += [[x * 0.955, y, z * 0.955] for x, y, z in vs]
    for i in range(m - 1):
        for j in range(n - 1):
            a, b, d, e = i * n + j, i * n + j + 1, (i + 1) * n + j, (i + 1) * n + j + 1
            fs += [(a, d, e), (a, e, b), (k0 + a, k0 + e, k0 + d), (k0 + a, k0 + b, k0 + e)]
        for j, q in ((0, 0), (n - 1, 1)):
            a, d = i * n + j, (i + 1) * n + j
            fs += [(a, k0 + a, k0 + d), (a, k0 + d, d)] if q == 0 else [(a, k0 + d, k0 + a), (a, d, k0 + d)]
    for j in range(n - 1):
        a = (m - 1) * n + j
        fs += [(a, k0 + a, k0 + a + 1), (a, k0 + a + 1, a + 1)]
    c.add(vs, fs, lambda v: np.where((np.arange(len(v)) >= k0)[:, None], hexc("#4a1f1d"), cw(v)), "skirt0.65", crease=55, rough=0.75)
    for s in (1, -1):  # lapels, epaulettes
        c.tube([[s * 0.075, ny - 0.005, 0.085], [s * 0.12, J[5][1] - 0.03, 0.142], [s * 0.125, J[2][1], 0.168], [s * 0.15, J[1][1], 0.155]], [(0.035, 0.01), (0.05, 0.01), (0.045, 0.01), (0.01, 0.006)], tone("#4f1d1b"), "torso_noarm", seg=4, crease=30)
        a = J[5 if s > 0 else 8]
        c.blob(U(rbox(a + V([-s * 0.03, 0.082, 0]), [0.075, 0.012, 0.055], 0.01, (0, 0, -s * 16)), k=0.01), 60, BRONZE, (2, 5 if s > 0 else 8), vox=0.014, rough=0.35, metal=0.7, emis=0.06)
        for i in range(5):
            q = a + V([s * 0.04, 0.05, -0.05 + i * 0.025]); c.tube([q, q + V([s * 0.012, -0.055, 0])], [0.011, 0.009], "#d9a048", (2, 5 if s > 0 else 8), seg=4, metal=0.5, rough=0.4)
        sleeve(c, s, (0.088, 0.075, 0.06), cw, cuff=tone("#d6a24a"))
        hand(c, s, tone(CREAM), 1.28, tris=130)
        leg(c, s, (0.112, 0.08, 0.07), tone("#4a4342"), seg=8)
        boot(c, s, tone("#33241f"), 1.22, top=0.2, tris=140)
    scarf(c, 0.098, CREAM, 0.03, wraps=1, seg=12)
    c.bell([0.25, J[0][1] - 0.13, 0.05], 0.075, (0, 11), BRONZE, (0, 0, 6), 10)
    c.tube([[0.25, J[0][1] - 0.03, 0.05], [0.235, J[0][1] + 0.05, 0.05]], [0.01, 0.01], LEATHER, (0, 11), seg=4)
    return c


@person
def ash():
    J = skel(1.74, sh=0.19)
    c = Char("ash", J)
    COAT, APR = "#d9c9a4", "#7a4424"
    h = head(c, "#d29a72", 1.18, hair="#8a3c1c", lips="#a05548", tris=380)
    P = lambda x, y, z: h + V([x, y, z]) * 1.18
    # swept-up hair and bandana
    hr = U(ell(P(0, 0.07, -0.02), V([0.07, 0.066, 0.095]) * 1.18), cone(P(0, 0.1, 0.05), P(0.01, 0.15, 0.075), 0.045, 0.018), cone(P(0.03, 0.1, 0.0), P(0.045, 0.158, 0.01), 0.045, 0.016), cone(P(-0.03, 0.1, -0.03), P(-0.03, 0.158, -0.05), 0.045, 0.016), cone(P(0, 0.08, -0.08), P(0, 0.12, -0.135), 0.045, 0.014), k=0.03)
    c.blob(disp(hr, lambda p: 0.004 * np.sin(p[:, 0] * 150 + p[:, 2] * 60)), 280, lambda v: hexc("#b04e20") * (0.65 + 0.7 * vnoise(v, 40, 2))[:, None], 4, vox=0.0125, crease=55)
    c.loft([(P(0, 0.066, -0.004), 0.1, 0.116, 14), (P(0, 0.062, -0.004), 0.112, 0.128, 14), (P(0, 0.03, -0.006), 0.112, 0.128, 14), (P(0, 0.026, -0.006), 0.1, 0.116, 14)], tone("#e07a28", 0.12, 20), 4, seg=16, cap=(False, False), crease=60)
    c.tube([P(0, 0.03, -0.11), P(0.03, -0.02, -0.14), P(0.05, -0.08, -0.14)], [(0.02, 0.008), (0.028, 0.008), (0.012, 0.006)], tone("#e07a28"), 4, seg=5, ref=(1, 0, 0))
    for s in (1, -1):  # goggles pushed up
        c.lathe([(0.001, 0.02), (0.026, 0.018), (0.034, 0.022), (0.036, 0.0)], lambda v: np.where((np.linalg.norm(v - P(s * 0.037, 0.066, 0.102) - V([0, .008, .018]), axis=1) < 0.028)[:, None], hexc("#ffb347"), hexc("#54381f")), 4, P(s * 0.037, 0.06, 0.1), (68, 0, 0), 10, rough=0.25, metal=0.5, emis=0.12, crease=45)
    torso(c, 0.2, 0.135, trimmed(COAT, "#5a4634", 0.62, 0.05, 0.0), hem=0.62, flare=1.45, waist=0.9, fold=0.1, folds=6, seg=24, skirt=0.75, trim=0.055)
    collar(c, 0.1, 0.1, tone("#b8a47c"), out=1.5, seg=12)
    # leather apron
    y = J[2][1]
    c.loft([([0, y + 0.06, 0.02], 0.168, 0.13), ([0, y - 0.06, 0.022], 0.196, 0.142), ([0, J[1][1], 0.022], 0.2, 0.142), ([0, J[0][1] + 0.03, 0.022], 0.205, 0.145), ([0, J[0][1] - 0.12, 0.03], 0.25, 0.19), ([0, J[0][1] - 0.32, 0.04], 0.3, 0.235), ([0, J[0][1] - 0.42, 0.045], 0.32, 0.25)],
           lambda v: hexc(APR) * (0.75 + 0.5 * vnoise(v, 7, 6))[:, None] * (1 - 0.45 * ss(J[0][1] - 0.2, J[0][1] - 0.42, v[:, 1]))[:, None], "skirt0.75", seg=11, arc=(-0.95, 0.95), cap=(False, False), rough=0.55, crease=60, fold=lambda t, u: 1 + 0.03 * u * math.sin(8 * t))
    belt(c, 0.198, 0.162, J[0][1] + 0.05, "#4f2c18", 0.026, z=0.012)
    c.box([0.0, y - 0.07, 0.17], [0.12, 0.07, 0.02], tone("#8f5630"), "torso_noarm", bevel=0.008)
    for s in (1, -1):
        c.tube([[s * 0.1, y + 0.05, 0.155], [s * 0.115, J[5][1] + 0.02, 0.105], [s * 0.1, J[5][1] + 0.075, 0.0], [s * 0.09, y + 0.05, -0.14]], [(0.018, 0.008)] * 4, "#4f2c18", "torso_noarm", seg=4)
        sleeve(c, s, (0.08, 0.07, 0.06), tone(COAT, 0.14, 8))
        o = 6 if s > 0 else 9
        e, w = J[o], J[o + 1]; d = w - e
        c.tube([e + d * 0.45, e + d * 0.5, e + d * 0.95, e + d * 1.02], [0.07, 0.078, 0.062, 0.05], tone("#a35a26"), o, seg=10, crease=45, hem=0.03)
        hand(c, s, tone("#a35a26"), 1.3, tris=130)
        leg(c, s, (0.1, 0.075, 0.066), tone("#5b4a3a"), seg=8)
        boot(c, s, tone("#4b3226"), 1.18, top=0.28, tris=150)
        # fuel tanks
        c.lathe([(0.001, 0.0), (0.05, 0.012), (0.068, 0.045), (0.068, 0.3), (0.05, 0.34), (0.022, 0.352), (0.022, 0.38), (0.001, 0.385)], lambda v: np.where((np.abs(v[:, 1] - y + 0.09) < 0.02)[:, None], hexc("#efe0b8"), hexc("#c4562a" if s > 0 else BRONZE)), "torso_noarm", [s * 0.076, y - 0.24, -0.225], (0, 0, 0), 10, rough=0.4, metal=0.45, crease=45)
    c.box([0, y - 0.05, -0.16], [0.2, 0.26, 0.05], tone("#4a3a30"), "torso_noarm", bevel=0.012)
    c.tube([[0.076, y + 0.14, -0.225], [0.0, y + 0.19, -0.225], [-0.076, y + 0.14, -0.225]], [0.012] * 3, IRON, "torso_noarm", seg=6, metal=0.7, rough=0.4)
    c.tube([[-0.076, y + 0.14, -0.225], [-0.2, y + 0.06, -0.2], [-0.27, y - 0.12, -0.08], [-0.235, J[0][1], 0.05]], [0.013] * 4, "#3a2a22", "torso_noarm", seg=6)
    c.bell([0.215, J[0][1] - 0.08, 0.06], 0.042, (0, 11), BRONZE, (0, 0, 8), 8)
    return c


@person
def survivor_a():
    J = skel(1.68, sh=0.175)
    c = Char("survivor_a", J)
    Y = "#d9b23c"
    h = head(c, "#c98f68", 1.16, hair="#3a2418", tris=300)
    P = lambda x, y, z: h + V([x, y, z]) * 1.16
    c.blob(disp(sub(ell(P(0, 0.05, -0.014), V([0.1, 0.098, 0.116]) * 1.16), rbox(P(0, -0.06, 0.02), V([0.2, 0.09, 0.2]), 0.01), k=0.02), lambda p: 0.0035 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 20)), 160, tone("#3f8c8a", 0.16, 30), 4, vox=0.0135)
    c.blob(ell(P(0, 0.155, -0.02), 0.03), 40, "#e8d9b4", 4, vox=0.014)
    c.loft([(P(0, 0.05, -0.004), 0.11, 0.125, -4), (P(0, 0.045, -0.004), 0.12, 0.136, -4), (P(0, 0.018, -0.004), 0.12, 0.136, -4), (P(0, 0.014, -0.004), 0.108, 0.122, -4)], tone("#2f6c6c"), 4, seg=14, cap=(False, False))
    torso(c, 0.18, 0.125, trimmed(Y, "#a07c20", 0.64, 0.03, 0.02), hem=0.64, flare=1.4, waist=0.95, fold=0.08, folds=5, seg=20, skirt=0.75, trim=0.03)
    c.loft([([0, J[3][1] - 0.02, -0.03], 0.11, 0.1), ([0, J[3][1] + 0.03, -0.055], 0.14, 0.13), ([0, J[3][1] + 0.02, -0.07], 0.12, 0.1), ([0, J[3][1] - 0.03, -0.08], 0.05, 0.05)], tone("#b8922a"), (2, 3), seg=12)
    for s in (1, -1):
        sleeve(c, s, (0.074, 0.064, 0.055), tone(Y, 0.12, 8), seg=8); hand(c, s, tone("#c98f68"), 1.08, tris=100)
        leg(c, s, (0.09, 0.068, 0.06), tone("#4d5a6b"), seg=8); boot(c, s, tone("#8c3b2a"), 1.08, top=0.26, tris=110)
        c.tube([[s * 0.09, J[2][1] - 0.1, 0.14], [s * 0.1, J[5][1], 0.115], [s * 0.095, J[5][1] + 0.066, 0.0], [s * 0.09, J[2][1], -0.13]], [(0.02, 0.009)] * 4, "#5a4a34", "torso_noarm", seg=4)
    y = J[2][1]
    c.blob(disp(U(rbox([0, y - 0.04, -0.21], [0.14, 0.19, 0.085], 0.05), rbox([0, y - 0.1, -0.3], [0.1, 0.09, 0.03], 0.025), k=0.02), lambda p: 0.004 * np.sin(p[:, 1] * 60)), 170, tone("#6f7f4a", 0.16, 12), "torso_noarm", vox=0.02)
    c.tube([[-0.16, y + 0.17, -0.2], [0.16, y + 0.17, -0.2]], [0.055, 0.055], tone("#b2654a"), "torso_noarm", seg=8)
    return c


@person
def survivor_b():
    J = skel(1.6, sh=0.165)
    c = Char("survivor_b", J)
    h = head(c, "#8d5f45", 1.16, hair="#a39c94", lips="#84443c", tris=300, old=1)
    hair_shell(c, h, 1.16, "#b5aea4", tris=200, puff=1.06, f_extra=[lambda P, s: ell(P(0, 0.07, -0.125), 0.052 * s)])
    torso(c, 0.165, 0.115, trimmed("#93637a", "#d8c08c", 0.24, 0.04, 0.0), hem=0.24, flare=1.75, waist=0.9, fold=0.1, folds=6, seg=20, skirt=0.8, trim=0.045)
    ny = J[3][1]
    c.loft([([0, ny + 0.03, -0.012], 0.095, 0.09), ([0, ny - 0.03, -0.01], 0.165, 0.125), ([0, ny - 0.1, -0.006], 0.225, 0.155), ([0, ny - 0.24, 0], 0.262, 0.19), ([0, ny - 0.38, 0], 0.27, 0.205), ([0, ny - 0.42, 0], 0.275, 0.208)],
           lambda v: hexc("#e2d2a6") * (0.85 + 0.3 * vnoise(v, 10, 2))[:, None] * np.where((np.abs(((v[:, 1] - ny) * 9) % 1 - 0.5) < 0.16)[:, None], hexc("#d8804a") / hexc("#e2d2a6"), 1), "torso", seg=20, hem=0.06, cap=(False, False), fold=lambda t, u: 1 + 0.08 * u * math.sin(6 * t + 1) - (0.14 * u if min(t, 6.283 - t) < 0.25 else 0))
    for s in (1, -1):
        sleeve(c, s, (0.062, 0.055, 0.045), tone("#a8788e"), seg=8); hand(c, s, tone("#8d5f45"), 1.02, tris=100)
        leg(c, s, (0.08, 0.06, 0.052), tone("#4d4048"), seg=7); boot(c, s, tone("#5e3a2a"), 1.0, top=0.16, tris=100)
    c.blob(disp(rbox([-0.27, J[0][1] - 0.12, 0.05], [0.07, 0.1, 0.045], 0.03), lambda p: 0.003 * np.sin(p[:, 1] * 90)), 90, tone("#9b6b3a"), 10, vox=0.018)
    return c


# ------------------------------------------------------------------ the Hushed
def wound(ch, p, r, bind, glow=True, n=(0, 0, 1)):
    n = V(n, float); n /= np.linalg.norm(n)
    p = V(p, float)
    ch.blob(ell(p, (r, r * 0.8, r * 0.6)), 40, tone(WOUND, 0.3, 30), bind, vox=r * 0.35, rough=0.35)
    if glow: ch.blob(ell(p + n * r * 0.42, (r * 0.55, r * 0.4, r * 0.35)), 20, SICK, bind, vox=r * 0.25, emis=0.85)


def bare_arm(c, s, skin, r=(0.05, 0.036, 0.042, 0.026), tris=110, cap=None):
    o = 5 if s > 0 else 8
    a, e, w = c.J[o], c.J[o + 1], c.J[o + 2]
    c.blob(U(ell(a + (e - a) * 0.02, r[0] * 1.15), cone(a, e, r[0], r[1]), cone(e, e + (w - e) * 0.4, r[1], r[2]), cone(e + (w - e) * 0.4, w, r[2], r[3]), k=0.02), tris, tone(skin, 0.12, 14), "armL" if s > 0 else "armR", vox=0.016)
    if cap is not None:
        c.tube([a + V([-s * 0.07, 0.0, 0]), a + V([-s * 0.026, 0.004, 0]), a + (e - a) * 0.3, a + (e - a) * 0.55], [r[0] * 1.0, r[0] * 1.45, r[0] * 1.42, r[0] * 1.45], cap, "armL" if s > 0 else "armR", seg=8, tint=0.9, hem=0.03, fold=lambda t, u: 1 + (0.14 * math.sin(4 * t) if u > .9 else 0))


def bare_leg(c, s, skin, r=(0.075, 0.05, 0.052, 0.032), tris=110, foot=True, fs=1.0):
    o = 11 if s > 0 else 14
    a, k, f = c.J[o], c.J[o + 1], c.J[o + 2]
    fl = cone(f, V([f[0], 0.02 * fs, f[2] + 0.12 * fs]), 0.036 * fs, 0.02 * fs)
    c.blob(U(cone(a, k, r[0], r[1]), cone(k, k + (f - k) * 0.35 + V([0, 0, -0.01]), r[1], r[2]), cone(k + (f - k) * 0.35, f, r[2], r[3]), *( [fl, ell(V([f[0], 0.022 * fs, f[2] + 0.08 * fs]), V([0.042, 0.02, 0.07]) * fs)] if foot else []), k=0.022), tris, tone(skin, 0.12, 14, base="#5d6660"), "legL" if s > 0 else "legR", vox=0.0165)


def shirt_tone(col, base="#6a6458"):
    return tone(col, 0.16, 7, 3, base=base)


def base_dead(name, h=1.72, shirt=TINT, pants="#59606a", skin=SKIN_D, sh=0.178, w=0.175, d=0.115, hem=-0.1, mouth=0.7, shoes="#4a3d38", torn=0.3, sk=None, bare=(False, False), headkw=None, sleeves=(0.93, 0.93), tris=240, hands=80, boots=80, legs=8, claw=0.5, flare=1.12, hs=1.18, seg=14, body=True):
    J = sk if sk is not None else skel(h, sh=sh)
    c = Char(name, J)
    hk = dict(gaunt=1.0, eyes=SICK, mouth=mouth, tris=tris, lips="#4a3038", s=hs); hk.update(headkw or {})
    hc = head(c, skin, **hk)
    if body:
        torso(c, w, d, shirt_tone(shirt), hem=J[0][1] + hem, flare=flare, waist=0.86, fold=0.09, folds=5, seg=seg, tint=0.9, ragged=torn, neck=0.078, slit=0.0)
    for i, s in enumerate((1, -1)):
        if sleeves[i] > 0.4: sleeve(c, s, (0.068, 0.056, 0.047), shirt_tone(shirt), seg=8, tint=0.9, to=sleeves[i])
        elif sleeves[i] >= 0: bare_arm(c, s, skin, cap=shirt_tone(shirt) if sleeves[i] > 0 else None)
        hand(c, s, tone(skin, 0.1, 20), 1.15, tris=hands, claw=claw, curl=0.6)
        leg(c, s, (0.088, 0.066, 0.058), tone(pants, 0.16, 8, base="#4e463c"), seg=legs, to=0.86 if not bare[i] else 0.35)
        if bare[i]: bare_leg(c, s, skin, r=(0.03, 0.045, 0.047, 0.032), tris=90)
        else: boot(c, s, tone(shoes, 0.1), 1.08, top=0.09, tris=boots)
    return c, hc


@person
def drifter_a():
    c, h = base_dead("drifter_a", sleeves=(0.93, 0.3), bare=(False, True))
    J = c.J
    hair_shell(c, h, 1.18, "#4b4f49", tris=110, puff=1.04)
    wound(c, [-0.07, J[2][1] - 0.02, 0.122], 0.05, "torso")
    c.tube([[0.0, J[3][1] - 0.02, 0.09], [0.015, J[3][1] - 0.09, 0.128], [0.03, J[2][1] - 0.02, 0.14], [0.045, J[2][1] - 0.14, 0.135]], [(0.022, 0.012), (0.018, 0.008), (0.034, 0.008), (0.012, 0.006)], "#8a4742", "torso", seg=5)
    collar(c, 0.08, 0.035, shirt_tone("#dedbd2"), out=1.4, seg=8, tint=0.6)
    return c


def strands(c, h, s, col, n, l, bind=(3, 4), r=0.016):
    for i in range(n):
        a = math.pi * (0.32 + 1.36 * i / (n - 1))
        x, z = math.sin(a), math.cos(a)
        p = h + V([x * 0.085, 0.05, z * 0.098 - 0.01]) * s
        ll = l * (0.8 + 0.35 * math.sin(i * 2.7) ** 2)
        c.tube([p, p + V([x * 0.03, -0.07, z * 0.02]) * s, p + V([x * 0.045, -ll * 0.6, z * 0.03]), p + V([x * 0.03, -ll, z * 0.015])], [(r * 1.2, r * 0.6), (r * 1.7, r * 0.7), (r * 1.4, r * 0.6), (r * 0.3, r * 0.3)], tone(col, 0.25, 30, i), bind, seg=4, ref=(x, 0, z))


@person
def drifter_b():
    J = skel(1.64, sh=0.165)
    c = Char("drifter_b", J)
    h = head(c, "#9aada8", 1.18, gaunt=1.0, eyes=SICK, mouth=1.1, tris=230, lips="#4a3038")
    hair_shell(c, h, 1.18, "#5c4a3c", tris=110, puff=1.05)
    strands(c, h, 1.18, "#5c4a3c", 9, 0.27)
    torso(c, 0.155, 0.11, shirt_tone(TINT), hem=0.5, flare=1.5, waist=0.8, fold=0.12, folds=5, seg=16, tint=0.95, ragged=0.35, skirt=0.8)
    for s in (1, -1):
        bare_arm(c, s, "#9aada8", (0.042, 0.031, 0.035, 0.023), 100, cap=shirt_tone(TINT)); hand(c, s, tone("#9aada8"), 1.1, tris=80, claw=0.8)
        bare_leg(c, s, "#9aada8", (0.07, 0.046, 0.046, 0.03), 110)
    c.loft([([0, J[0][1] + 0.05, 0], 0.13, 0.108), ([0, J[0][1] + 0.0, 0], 0.137, 0.115)], "#6d4a44", "torso", seg=14, cap=(False, False))
    wound(c, [0.06, J[2][1] + 0.03, 0.115], 0.045, "torso")
    wound(c, V(J[12]) + V([0, 0.1, 0.045]), 0.032, 11, glow=False)
    return c


@person
def drifter_c():
    J = skel(1.76, sh=0.2)
    c, h = base_dead("drifter_c", sk=J, shirt="#7d8184", pants="#5a5148", w=0.2, d=0.135, sleeves=(0.93, 0.93), bare=(False, False), shoes="#6b5233", hem=-0.06, torn=0.1, mouth=0.9)
    y = J[2][1]
    # work vest, tinted, with worn reflective bands
    def vest(v):
        k = hexc("#8f7d4a") * (0.78 + 0.4 * vnoise(v, 9, 3))[:, None]
        b = (np.abs(v[:, 1] - (y - 0.1)) < 0.0242) | ((np.abs(np.abs(v[:, 0]) - 0.12) < 0.02) & (v[:, 1] > y - 0.08))
        return np.where(b[:, None], hexc("#c9d0b4"), k)
    ys = [J[5][1] + 0.052, J[5][1] - 0.01, y - 0.0, y - 0.074, y - 0.078, y - 0.122, y - 0.126, J[0][1] + 0.02]
    rx = [0.15, 0.218, 0.23, 0.228, 0.228, 0.224, 0.224, 0.212]; rz = [0.118, 0.158, 0.172, 0.17, 0.17, 0.167, 0.167, 0.158]
    c.loft([([0, a, 0.0], b, d) for a, b, d in zip(ys, rx, rz)], vest, "torso", seg=18, cap=(False, False), hem=0.03, arc=None, fold=lambda t, u: 1 - (0.13 if min(t, 6.283 - t) < 0.18 else 0))
    # hard hat, knocked sideways
    P = lambda x, yy, z: h + V([x, yy, z]) * 1.18
    M = (10, 0, -14)
    c.lathe([(0.15, 0.0), (0.152, 0.012), (0.122, 0.018), (0.118, 0.055), (0.085, 0.1), (0.03, 0.12), (0.001, 0.122)], tone("#a99c62", 0.25, 14), 4, P(-0.012, 0.045, -0.006), M, 14, rough=0.5, crease=45)
    c.tube([P(-0.012, 0.075, 0.1), P(-0.014, 0.148, 0.03), P(-0.02, 0.15, -0.05), P(-0.02, 0.09, -0.12)], [0.014] * 4, tone("#8f8350"), 4, seg=5)
    wound(c, [0.12, J[1][1], 0.12], 0.05, "torso")
    c.tube([[-0.12, y + 0.02, 0.15], [-0.2, y - 0.2, 0.2], [-0.16, y - 0.36, 0.17]], [0.009] * 3, "#2f2f33", "torso", seg=5)
    c.box([-0.12, y + 0.02, 0.16], [0.05, 0.1, 0.03], "#2f3134", "torso", bevel=0.008)
    return c


@person
def skitter():
    J = skel(1.6, sh=0.15, up=0.33, fo=0.34, leg=0.54, hip=0.085)
    c = Char("skitter", J)
    SK = "#a9b7b0"
    h = head(c, SK, 1.2, gaunt=1.4, eyes=SICK, mouth=2.0, tris=300, lips="#5a2f35", jaw=0.95, nose=0.6, nk=0.62, teeth=True)
    strands(c, h, 1.14, "#c8ccbe", 5, 0.16, r=0.009)
    hy, cy, ny = J[0][1], J[2][1], J[3][1]
    # starved body: ribs, sunk belly, spine ridge
    bd = U(ell([0, cy + 0.02, 0.0], [0.128, 0.15, 0.095]), ell([0, J[5][1], -0.006], [0.15, 0.045, 0.06]), cone([0, cy - 0.08, -0.02], [0, hy, 0.0], 0.062, 0.072), ell([0, hy - 0.01, 0], [0.105, 0.07, 0.075]), k=0.045)
    bd = disp(bd, lambda p: 0.007 * np.sin((p[:, 1] - np.abs(p[:, 0]) * 0.5) * 130) * ss(cy - 0.12, cy - 0.06, p[:, 1]) * ss(cy + 0.14, cy + 0.08, p[:, 1]))
    c.blob(bd, 420, tone(SK, 0.14, 14, base="#7f8a84"), "torso", vox=0.0145, smooth=0)
    for i in range(6):
        y = hy + 0.06 + i * 0.085
        c.blob(cone([0, y, -0.07 - 0.02 * math.sin(i * 0.7)], [0, y + 0.03, -0.115 - 0.025 * math.sin(i * 0.7)], 0.02, 0.006), 18, "#c9cfc0", "torso", vox=0.012)
    torso_r = [([0, hy + 0.05, 0], 0.1, 0.085), ([0, hy - 0.02, 0], 0.118, 0.098), ([0, hy - 0.12, 0], 0.15, 0.125), ([0, hy - 0.2, 0], 0.16, 0.135)]
    c.loft(torso_r, shirt_tone(TINT), "skirt0.8", seg=12, tint=1.0, hem=0.05, fold=lambda t, u: 1 + 0.12 * u * math.sin(5 * t) - (0.2 * abs(math.sin(3.5 * t)) if u > .9 else 0))
    for s in (1, -1):
        bare_arm(c, s, SK, (0.037, 0.026, 0.031, 0.021), 120); hand(c, s, tone(SK), 1.35, tris=140, claw=1.6, curl=0.8)
        bare_leg(c, s, SK, (0.058, 0.038, 0.042, 0.026), 130, fs=1.1)
    wound(c, [0.0, hy + 0.13, 0.055], 0.04, "torso")
    return c


@person
def listener():
    J = skel(1.84, sh=0.17, neck=0.17, leg=0.51)
    c = Char("listener", J)
    SK = "#a4b2b0"
    h = head(c, SK, 1.16, gaunt=1.1, blind=True, mouth=0.8, tris=260, nose=0.7, nk=0.7)
    P = lambda x, y, z: h + V([x, y, z]) * 1.16
    # cloth wound over the eyes
    for i in range(3):
        c.loft([(P(0, 0.034 - i * 0.017, 0.0), 0.098 - i * .002, 0.118, 8 - 9 * i), (P(0, 0.018 - i * 0.017, 0.0), 0.104, 0.124, 8 - 9 * i), (P(0, 0.002 - i * 0.017, 0.0), 0.098, 0.118, 8 - 9 * i)], tone("#d8cfb4", 0.2, 26, i), 4, seg=12, cap=(False, False), crease=70)
    c.tube([P(0.0, 0.01, -0.11), P(0.03, -0.08, -0.15), P(0.02, -0.19, -0.15)], [(0.018, 0.006), (0.024, 0.006), (0.01, 0.005)], tone("#d8cfb4"), 4, seg=4)
    # ears: great ribbed fans
    for s in (1, -1):
        nr, na = 5, 9
        o = P(s * 0.078, -0.01, -0.01)
        vs = []
        for side in (1, -1):
            for i in range(nr):
                for j in range(na):
                    a = math.radians(-38 + 146 * j / (na - 1))
                    R = (0.46 + 0.06 * math.sin(j * math.pi / (na - 1)) - (0.05 if j % 2 else 0)) * (i / (nr - 1)) ** 0.8 + 0.02
                    cup = 0.16 * (i / (nr - 1)) ** 1.6
                    q = V([s * math.cos(a) * R, math.sin(a) * R, cup - 0.06 * R + (0.018 if j % 2 else -0.012) * (i / (nr - 1))])
                    vs.append(o + q + V([0, 0, side * 0.006]))
        k = nr * na; fs = []
        for i in range(nr - 1):
            for j in range(na - 1):
                a, b, d, e = i * na + j, i * na + j + 1, (i + 1) * na + j, (i + 1) * na + j + 1
                t = [(a, d, e), (a, e, b)]
                if s > 0: t = [x[::-1] for x in t]
                fs += t + [tuple(k + y for y in x[::-1]) for x in t]
        vs = np.array(vs)

        def ec(v, o=o):
            r = np.linalg.norm((v - o)[:, :2], axis=1) / 0.5
            c_ = hexc("#b99a92") * (1 - r[:, None] * 0.55) + hexc("#8fa3a0") * r[:, None] * 0.75
            return c_ * (0.8 + 0.4 * vnoise(v, 24, 3))[:, None]
        c.add(vs, fs, ec, 4, rough=0.7, crease=80, emis=0.06)
        for j in range(0, na, 2):
            a = math.radians(-38 + 146 * j / (na - 1)); R = 0.49 + 0.06 * math.sin(j * math.pi / (na - 1))
            pt = lambda t: o + V([s * math.cos(a) * R * t, math.sin(a) * R * t, 0.16 * t ** 2 - 0.06 * R * t])
            c.tube([pt(0.05), pt(0.5), pt(1.03)], [0.017, 0.011, 0.005], tone("#93a29c"), 4, seg=5)
        c.blob(ell(o + V([s * 0.03, 0.02, 0.03]), 0.024), 24, SICK, 4, vox=0.012, emis=0.8)
    torso(c, 0.155, 0.105, shirt_tone(TINT), hem=0.36, flare=1.45, waist=0.86, fold=0.12, folds=5, seg=16, tint=0.95, ragged=0.25, skirt=0.8, neck=0.06)
    for s in (1, -1):
        sleeve(c, s, (0.058, 0.055, 0.062), shirt_tone(TINT), seg=8, tint=0.95, to=0.8); hand(c, s, tone(SK), 1.25, tris=110, claw=1.0)
        bare_leg(c, s, SK, (0.055, 0.04, 0.042, 0.028), 90)
    return c


@person
def blister():
    J = skel(1.62, sh=0.24, hip=0.13, leg=0.42, ang=42)
    c = Char("blister", J)
    SK = "#93a68e"
    h = head(c, SK, 1.1, gaunt=0.2, eyes=SICK, mouth=0.8, tris=220, jaw=1.3, off=(0, -0.04, 0.05))
    hy, cy = J[0][1], J[2][1]
    pus = [([0.17, cy + 0.02, 0.27], 0.085), ([-0.2, cy - 0.12, 0.25], 0.1), ([0.02, cy - 0.3, 0.36], 0.09), ([-0.12, cy + 0.16, 0.18], 0.07), ([0.3, cy - 0.16, 0.05], 0.09), ([-0.33, cy + 0.03, -0.02], 0.08), ([0.12, cy + 0.12, -0.24], 0.1), ([-0.13, cy - 0.05, -0.31], 0.11), ([0.2, cy - 0.2, -0.24], 0.08), ([0.24, cy + 0.2, 0.02], 0.08), ([-0.22, cy + 0.2, -0.1], 0.075)]
    bd = U(ell([0, cy - 0.12, 0.05], [0.33, 0.33, 0.31]), ell([0, cy + 0.12, -0.02], [0.27, 0.18, 0.22]), ell([0, hy - 0.02, 0.0], [0.23, 0.16, 0.2]), *[ell(p, r * 0.95) for p, r in pus], k=0.05)

    def bc(v):
        g = np.zeros(len(v))
        for p, r in pus: g = np.maximum(g, np.exp(-(((np.linalg.norm(v - (V(p) + V(p) * V([.25, 0, .25])), axis=1)) / (r * 0.8)) ** 2)))
        a = hexc(SK) * (0.8 + 0.35 * vnoise(v, 9, 3))[:, None]
        vein = np.abs(vnoise(v, 11, 9) - 0.5) < 0.035
        a = np.where(vein[:, None], hexc("#5f6f6e"), a)
        return a * (1 - g[:, None]) + hexc("#a4d63a") * g[:, None]

    def be(v):
        g = np.zeros(len(v))
        for p, r in pus: g = np.maximum(g, np.exp(-(((np.linalg.norm(v - (V(p) + V(p) * V([.25, 0, .25])), axis=1)) / (r * 0.7)) ** 2)))
        return 0.55 * g
    c.blob(bd, 760, bc, "torso", vox=0.026, emis=be, rough=0.38)
    # what is left of a shirt
    c.loft([([0, cy + 0.27, -0.03], 0.2, 0.17), ([0, cy + 0.16, -0.025], 0.3, 0.25), ([0, cy + 0.03, 0.0], 0.335, 0.29), ([0, cy - 0.04, 0.01], 0.345, 0.3)], shirt_tone(TINT), "torso", seg=16, tint=1.0, cap=(False, False), hem=0.03, fold=lambda t, u: 1 + 0.03 * math.sin(5 * t) - (0.0 if u < .9 else 0.12 * abs(math.sin(4 * t))) - (0.2 if min(t, 6.283 - t) < 0.45 else 0))
    for s in (1, -1):
        bare_arm(c, s, SK, (0.066, 0.045, 0.05, 0.034), 110, cap=shirt_tone(TINT)); hand(c, s, tone(SK), 1.2, tris=80)
        leg(c, s, (0.13, 0.085, 0.07), tone("#575a5e", 0.16, base="#4e463c"), seg=8); boot(c, s, tone("#4a3d38"), 1.15, top=0.09, tris=80)
    return c


@person
def slab():
    J = skel(2.0, sh=0.27, hip=0.15, up=0.27, fo=0.25, leg=0.47)
    c = Char("slab", J)
    SK = "#879a98"
    h = head(c, SK, 1.2, gaunt=0.6, eyes=SICK, mouth=0.5, tris=200, jaw=1.3)
    P = lambda x, y, z: h + V([x, y, z]) * 1.2
    # riot helmet with cracked visor
    c.lathe([(0.125, 0.0), (0.132, 0.03), (0.13, 0.08), (0.1, 0.13), (0.05, 0.155), (0.001, 0.16)], tone("#4c5a63", 0.2, 14), 4, P(0, 0.012, -0.012), (-6, 0, 0), 14, rough=0.45, metal=0.3, crease=50)
    c.tube([P(-0.1, 0.03, 0.05), P(-0.06, 0.026, 0.115), P(0, 0.024, 0.132), P(0.06, 0.026, 0.115), P(0.1, 0.03, 0.05)], [(0.02, 0.008)] * 5, "#39444b", 4, seg=5, ref=(0, 0.2, 1))
    hy, cy = J[0][1], J[2][1]
    torso(c, 0.27, 0.19, shirt_tone("#8b8d8a"), hem=hy - 0.12, flare=1.05, waist=0.88, fold=0.06, folds=5, seg=16, tint=0.9, belly=0.4, sh=0.27, ragged=0.1)
    # weak back: torn open and glowing
    c.blob(ell([0.0, cy - 0.02, -0.185], [0.15, 0.21, 0.05]), 110, tone(WOUND, 0.3, 24), "torso_noarm", vox=0.03, rough=0.35)
    for i, (x, y, r) in enumerate([(0, 0.06, 0.055), (0.05, -0.06, 0.045), (-0.06, -0.03, 0.04), (0.01, -0.15, 0.035)]):
        c.blob(ell([x, cy + y, -0.225], [r, r * 1.2, r * 0.6]), 28, SICK, "torso_noarm", vox=0.018, emis=0.85)
    for s in (1, -1):
        sleeve(c, s, (0.105, 0.092, 0.08), shirt_tone("#8b8d8a"), seg=9, tint=0.9); hand(c, s, tone(SK), 1.6, tris=90)
        leg(c, s, (0.13, 0.095, 0.085), tone("#54585c", 0.16, base="#4e463c"), seg=8); boot(c, s, tone("#3f3835"), 1.4, top=0.18, tris=90)
        a = J[5 if s > 0 else 8]
        # tire shoulder guards
        c.tube([a + V([s * 0.02 + math.cos(t) * 0.0, 0.02 + math.sin(t) * 0.12, math.cos(t) * 0.12]) for t in np.linspace(-0.6, 3.75, 8)], [(0.055, 0.036)] * 8, tone("#2f3335", 0.25, 30), (2, 5 if s > 0 else 8), seg=6, ref=(1, 0, 0), rough=0.9, crease=40)
    # road sign breastplate
    oc = [(math.sin(math.pi / 8 + i * math.pi / 4), math.cos(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
    R = 0.25; zc = 0.235
    vs = [[0, cy + 0.02, zc + 0.035]] + [[x * R * 0.86, cy + 0.02 + y * R * 0.86, zc + 0.02] for x, y in oc] + [[x * R, cy + 0.02 + y * R, zc] for x, y in oc] + [[x * R, cy + 0.02 + y * R, zc - 0.02] for x, y in oc]
    fs = []
    for i in range(8):
        j = (i + 1) % 8; fs += [(0, 1 + j, 1 + i), (1 + i, 1 + j, 9 + j), (1 + i, 9 + j, 9 + i), (9 + i, 9 + j, 17 + j), (9 + i, 17 + j, 17 + i)]
    fs = [f[::-1] for f in fs]
    n_ = np.cross(V(vs[fs[0][1]]) - V(vs[fs[0][0]]), V(vs[fs[0][2]]) - V(vs[fs[0][0]]))
    if n_[2] < 0: fs = [f[::-1] for f in fs]
    c.add(vs, fs, lambda v: np.where(((np.arange(len(v)) < 9))[:, None], hexc("#a5382e") * (0.8 + 0.4 * vnoise(v, 12, 1))[:, None], hexc("#d9d6c8")), "torso_noarm", crease=20, rough=0.5, metal=0.35)
    c.box([0, cy + 0.03, zc + 0.034], [0.26, 0.05, 0.008], tone("#d9d6c8", 0.2, 20), "torso_noarm", bevel=0)
    # car door strapped to the left forearm, manhole cover on the right. Both are placed for the raised guard
    def guard(o, pitch, off):
        a_ = math.radians(pitch); R = rotm(pitch, 0, 0)
        return J[o] + R @ V(off, float), (pitch, 0, 0), R
    m, rt, R = guard(6, 109, [0.03, -0.12, 0.36])
    at = lambda x, y, z: m + R @ V([x, y, z])
    dc = lambda v: hexc("#5b8a94") * (0.8 + 0.4 * vnoise(v, 6, 4))[:, None] * np.where((vnoise(v, 13, 8) > 0.7)[:, None], V([1.0, 0.62, 0.45]), 1)
    c.blob(sub(U(rbox(at(0, -0.1, 0), [0.29, 0.25, 0.036], 0.03, rt), rbox(at(-0.02, 0.14, 0), [0.25, 0.2, 0.03], 0.03, rt), k=0.02), rbox(at(-0.02, 0.2, 0), [0.19, 0.105, 0.1], 0.03, rt), k=0.01), 280, dc, 6, vox=0.024, rough=0.4, metal=0.4, crease=40)
    c.box(at(0.17, 0.05, 0.045), [0.1, 0.028, 0.02], "#d5dadb", 6, rt, bevel=0.006, metal=0.7, rough=0.3)
    c.box(at(0, -0.12, 0.042), [0.52, 0.035, 0.014], "#2f3a41", 6, rt, bevel=0.004)
    c.box(at(0, -0.3, 0.034), [0.5, 0.05, 0.012], tone("#9a6a48", 0.3, 20), 6, rt, bevel=0.004)
    m, rt, R = guard(9, 77, [-0.02, -0.04, 0.33])
    c.lathe([(0.001, 0.02), (0.1, 0.02), (0.105, 0.034), (0.15, 0.034), (0.155, 0.02), (0.2, 0.02), (0.21, 0.0), (0.2, -0.02), (0.001, -0.02)], lambda v: hexc("#8a7f70") * (0.65 + 0.5 * vnoise(v, 22, 2))[:, None], 9, m, (77 + 90, 0, 0), 14, rough=0.55, metal=0.45, crease=30)
    return c


@person
def gob():
    J = skel(1.7, sh=0.19, neck=0.14, lean=0.03)
    c, h = base_dead("gob", sk=J, sleeves=(0.3, 0.3), bare=(True, False), hem=-0.02, w=0.185, d=0.13, mouth=0.1, skin="#8ba294", headkw=dict(jaw=1.35, gaunt=0.7), torn=0.25)
    P = lambda x, y, z: h + V([x, y, z]) * 1.18
    ny, cy = J[3][1], J[2][1]
    # gaping lower jaw resting on a hanging sac
    c.blob(sub(U(ell(P(0, -0.105, 0.075), V([0.075, 0.04, 0.085]) * 1.18), k=0.02), ell(P(0, -0.085, 0.085), V([0.058, 0.034, 0.075]) * 1.18), k=0.01), 130, lambda v: np.where((np.linalg.norm((v - P(0, -0.085, 0.085)) / (V([0.058, 0.034, 0.075]) * 1.18), axis=1) < 1.12)[:, None], hexc("#6b2f38"), hexc("#8ba294")), 4, vox=0.0125)
    for i in range(5): c.blob(cone(P(-0.05 + i * 0.025, -0.075, 0.145 - 0.012 * abs(i - 2)), P(-0.05 + i * 0.025, -0.05, 0.15 - 0.012 * abs(i - 2)), 0.008, 0.003), 12, "#d8d2b0", 4, vox=0.006)
    sac = U(ell([0, ny - 0.03, 0.12], [0.1, 0.09, 0.09]), ell([0, ny - 0.16, 0.2], [0.165, 0.155, 0.135]), ell([0.02, ny - 0.27, 0.215], [0.13, 0.11, 0.11]), k=0.06)
    sac = disp(sac, lambda p: 0.006 * np.sin(p[:, 1] * 55 + np.sin(p[:, 0] * 30)))
    sg = lambda v: ss(ny - 0.05, ny - 0.26, v[:, 1])

    def sc(v):
        t = sg(v)[:, None]
        vein = (np.abs(vnoise(v, 16, 4) - 0.5) < 0.045)[:, None]
        k = hexc("#93a88c") * (1 - t) + hexc("#8fd42c") * t
        return np.where(vein, k * 0.5, k)
    c.blob(sac, 420, sc, lambda v: (lambda a: c.w_near(v, (2, 3, 4)) * (1 - a) + c.weights(v, 2) * a)(ss(ny, ny - 0.2, v[:, 1])[:, None]), vox=0.0185, rough=0.2, emis=lambda v: 0.5 * sg(v))
    strands(c, h, 1.18, "#59604f", 6, 0.12, r=0.01)
    return c


@person
def crier():
    J = skel(1.92, sh=0.165, neck=0.13, leg=0.53, hip=0.085)
    c = Char("crier", J)
    SK = "#b3beb8"
    h = head(c, SK, 1.16, gaunt=1.3, eyes=SICK, mouth=0.0, tris=260, nose=0.6, jaw=0.8, nk=0.75)
    P = lambda x, y, z: h + V([x, y, z]) * 1.16
    # jaw torn down to the breastbone
    jw = U(cone(P(0.05, -0.04, 0.03), P(0.04, -0.25, 0.085), 0.022, 0.02), cone(P(-0.05, -0.04, 0.03), P(-0.04, -0.25, 0.085), 0.022, 0.02), cone(P(-0.04, -0.25, 0.085), P(0.04, -0.25, 0.085), 0.024, 0.024), ell(P(0, -0.27, 0.09), V([0.042, 0.03, 0.03]) * 1.16), k=0.02)
    c.blob(jw, 190, tone(SK, 0.1, 20), (3, 4), vox=0.0125)
    c.blob(ell(P(0, -0.13, 0.045), V([0.045, 0.125, 0.035]) * 1.16), 110, lambda v: hexc("#5a1f2a") * (0.7 + 0.5 * vnoise(v, 20, 1))[:, None], (3, 4), vox=0.014, rough=0.3)
    c.blob(ell(P(0, -0.12, 0.072), V([0.022, 0.075, 0.018]) * 1.16), 50, SICK, (3, 4), vox=0.011, emis=0.9)
    for s in (1, -1):
        for i in range(3):
            c.tube([P(s * 0.047, -0.075 - i * 0.05, 0.052 + i * 0.012), P(s * 0.024, -0.085 - i * 0.05, 0.075 + i * 0.012), P(0, -0.08 - i * 0.05, 0.08 + i * 0.012)], [0.005, 0.003, 0.004], "#8c5a56", (3, 4), seg=3)
    hair_shell(c, h, 1.16, "#dcdccc", tris=120, puff=1.04)
    strands(c, h, 1.16, "#dcdccc", 11, 0.5, r=0.018)
    torso(c, 0.145, 0.1, shirt_tone("#d8dcd8"), hem=0.42, flare=1.7, waist=0.84, fold=0.13, folds=5, seg=18, tint=0.8, ragged=0.3, skirt=0.8, neck=0.065)
    for s in (1, -1):
        bare_arm(c, s, SK, (0.036, 0.027, 0.03, 0.021), 100, cap=shirt_tone("#d8dcd8")); hand(c, s, tone(SK), 1.25, tris=100, claw=1.2)
        bare_leg(c, s, SK, (0.055, 0.038, 0.04, 0.027), 100)
    c.tube([[-0.1, J[2][1], 0.105], [-0.02, J[2][1] - 0.02, 0.122], [0.07, J[2][1] - 0.05, 0.112]], [(0.022, 0.006)] * 3, "#8ea9b3", "torso", seg=4)
    return c


@person
def low():
    J = skel(1.6, sh=0.2, leg=0.5, up=0.29, fo=0.29, ang=36)
    c = Char("low", J)
    SK = "#7f9484"
    h = head(c, SK, 1.25, gaunt=1.2, eyes=SICK, mouth=1.7, tris=270, jaw=1.1, nk=0.8, teeth=True)
    hy, cy = J[0][1], J[2][1]
    bd = U(ell([0, cy + 0.03, 0], [0.185, 0.16, 0.115]), ell([0, J[5][1], -0.01], [0.2, 0.06, 0.08]), cone([0, cy - 0.08, 0], [0, hy, 0], 0.1, 0.1), k=0.05)
    c.blob(disp(bd, lambda p: 0.006 * np.sin((p[:, 1] - np.abs(p[:, 0]) * 0.5) * 110) * ss(cy - 0.14, cy - 0.06, p[:, 1])), 300, tone(SK, 0.18, 12), "torso", vox=0.02, smooth=0)
    c.loft([([0, cy + 0.1, 0], 0.17, 0.12), ([0, cy - 0.05, 0], 0.185, 0.128), ([0, hy + 0.05, 0], 0.135, 0.12), ([0, hy - 0.1, 0], 0.16, 0.13), ([0, hy - 0.3, 0], 0.17, 0.13)], shirt_tone(TINT, "#8a8472"), "skirt0.6", seg=12, tint=0.9, hem=0.05, cap=(False, False), fold=lambda t, u: 1 + 0.07 * math.sin(5 * t) - (0.35 * abs(math.sin(3 * t)) if u > .9 else 0))
    # one leg gone at the knee, the other trailing
    bare_leg(c, 1, SK, (0.065, 0.043, 0.045, 0.03), 110)
    a, k = J[14], J[15]
    c.blob(cone(a, a + (k - a) * 0.75, 0.07, 0.05), 50, tone(SK), 14, vox=0.02)
    wound(c, a + (k - a) * 0.86, 0.055, 14, n=(0, -1, 0.3))
    for s in (1, -1):
        bare_arm(c, s, SK, (0.052, 0.038, 0.046, 0.03), 120, cap=shirt_tone(TINT)); hand(c, s, tone(SK), 1.5, tris=130, claw=1.3)
    # grass and litter grown into its back
    rng = np.random.default_rng(3)
    for i in range(16):
        y = hy + 0.02 + rng.random() * (J[5][1] - hy); x = (rng.random() - 0.5) * 0.28
        b = V([x, y, -0.09]); d = V([(rng.random() - 0.5) * 0.12, 0.1 + rng.random() * 0.1, -0.1 - rng.random() * 0.12])
        c.tube([b, b + d * 0.55, b + d * V([1.2, 0.7, 1.1])], [(0.018, 0.005), (0.015, 0.004), (0.003, 0.002)], ["#6f8038", "#8f8a45", "#57692f", "#a08a4a"][i % 4], "torso_noarm", seg=4)
    c.blob(disp(ell([0, cy, -0.09], [0.15, 0.2, 0.05]), lambda p: 0.02 * np.sin(p[:, 0] * 60) * np.sin(p[:, 1] * 50)), 110, tone("#5b6630", 0.35, 14), "torso_noarm", vox=0.026)
    return c


@person
def echo():
    c, h = base_dead("echo", h=1.74, sleeves=(0.93, 0.3), bare=(False, False), mouth=1.2, w=0.18, skin="#93a49f", shirt="#b9b4a6", hem=-0.14)
    J = c.J; cy, ny = J[2][1], J[3][1]
    P = lambda x, y, z: h + V([x, y, z]) * 1.18
    # gramophone horns on a back frame
    for s, tilt, r, y in ((1, 24, 0.23, 0.2), (-1, -34, 0.18, 0.28)):
        base = V([s * 0.09, cy + 0.02, -0.17])
        pr = [(0.02, 0.0), (0.024, 0.1), (0.04, 0.2), (0.085, 0.3), (r * 0.8, 0.38), (r, 0.41), (r * 0.96, 0.405), (0.075, 0.3), (0.02, 0.2)]
        col = lambda v, s=s: hexc("#b98a45" if s > 0 else "#8a5a4a") * (0.7 + 0.5 * vnoise(v, 10, 4))[:, None]
        c.lathe(pr, col, "torso_noarm", base, (28, s * 26, -tilt), 12, rough=0.4, metal=0.55, crease=50)
        ct = base + rotm(28, s * 26, -tilt) @ V([0, 0.3, 0])
        c.blob(ell(ct, 0.05), 30, SICK, "torso_noarm", vox=0.022, emis=0.7)
    c.box([0, cy - 0.06, -0.165], [0.24, 0.28, 0.09], tone("#6d5136", 0.2, 14), "torso_noarm", bevel=0.012)
    # radio on the chest
    c.box([0.0, cy - 0.06, 0.155], [0.24, 0.15, 0.075], tone("#7f8c86", 0.15, 14), "torso_noarm", (-4, 0, 0), 0.014, rough=0.5)
    c.lathe([(0.001, 0.004), (0.045, 0.008), (0.052, 0.014), (0.056, 0.0)], "#2c3131", "torso_noarm", [-0.055, cy - 0.06, 0.19], (86, 0, 0), 12)
    c.box([0.06, cy - 0.035, 0.195], [0.085, 0.032, 0.01], SICK, "torso_noarm", (-4, 0, 0), 0.0, emis=0.6)
    c.lathe([(0.001, 0.018), (0.013, 0.016), (0.015, 0)], "#c9b67a", "torso_noarm", [0.045, cy - 0.085, 0.19], (86, 0, 0), 7)
    c.lathe([(0.001, 0.018), (0.013, 0.016), (0.015, 0)], "#c9b67a", "torso_noarm", [0.082, cy - 0.085, 0.19], (86, 0, 0), 7)
    for s in (1, -1): c.tube([[s * 0.1, cy, 0.14], [s * 0.11, J[5][1] + 0.01, 0.11], [s * 0.1, J[5][1] + 0.062, 0], [s * 0.09, cy, -0.12]], [(0.016, 0.008)] * 4, "#51402e", "torso_noarm", seg=4)
    # tin cans on a cord round the waist and one arm
    for i in range(6):
        a = -1.9 + i * 0.76
        p = V([math.sin(a) * 0.2, J[0][1] - 0.1 - 0.035 * (i % 2), math.cos(a) * 0.155])
        c.tube([p + V([0, 0.09, 0]) * 1.0, p + V([0, 0.035, 0])], [0.004, 0.004], "#8a7a58", (0, 11 if p[0] > 0 else 14), seg=3)
        c.lathe([(0.026, 0.0), (0.03, 0.004), (0.03, 0.07), (0.026, 0.074), (0.001, 0.066)], ["#b9bcb4", "#a8503c", "#b9bcb4", "#6f8f86", "#c2a24c", "#b9bcb4"][i], (0, 11 if p[0] > 0 else 14), p - V([0, 0.035, 0]), (0, 0, 12 * (-1) ** i), 8, rough=0.35, metal=0.6, crease=40)
    # earphones
    c.tube([P(-0.1, 0.0, 0), P(-0.085, 0.09, 0), P(0, 0.135, -0.004), P(0.085, 0.09, 0), P(0.1, 0.0, 0)], [(0.014, 0.007)] * 5, "#33393b", 4, seg=4, ref=(0, 0, 1))
    for s in (1, -1): c.lathe([(0.001, 0.02), (0.032, 0.018), (0.04, 0.0)], "#454c4e", 4, P(s * 0.092, 0.0, 0), (0, 0, -s * 90), 9)
    return c


@person
def mender():
    J = skel(1.7, sh=0.185, lean=0.02)
    c = Char("mender", J)
    SK, SACK = "#93a5a4", "#b3a078"
    h = J[4] + V([0, 0.12, 0.03])
    P = lambda x, y, z: h + V([x, y, z])
    # stitched sackcloth hood
    hd = disp(U(ell(P(0, 0.0, 0), [0.115, 0.135, 0.125]), cone(P(0, 0.1, -0.03), P(0.02, 0.2, -0.1), 0.06, 0.02), cone(P(0, -0.08, -0.01), P(0, -0.17, -0.02), 0.09, 0.1), k=0.05), lambda p: 0.006 * np.sin(p[:, 1] * 70 + np.sin(p[:, 0] * 40)))
    c.blob(hd, 330, tone(SACK, 0.22, 14), (3, 4), vox=0.0155, rough=0.95)
    for s in (1, -1):
        c.blob(ell(P(s * 0.045, 0.018, 0.104), [0.025, 0.021, 0.022]), 30, "#1f1a17", 4, vox=0.011)
        c.blob(ell(P(s * 0.045, 0.018, 0.117), 0.0135), 24, SICK, 4, vox=0.007, emis=1.0)
    for i in range(6):
        x = -0.06 + i * 0.024; y = -0.055 - 0.01 * math.sin(i)
        c.tube([P(x, y + 0.017, 0.117 - x * x * 5), P(x + 0.006, y - 0.017, 0.12 - x * x * 5)], [0.004, 0.004], "#3b2420", 4, seg=3)
    c.tube([P(-0.068, -0.055, 0.1), P(0, -0.062, 0.122), P(0.068, -0.055, 0.1)], [0.005] * 3, "#3b2420", 4, seg=3)
    torso(c, 0.185, 0.135, shirt_tone(TINT), hem=0.42, flare=1.45, waist=0.92, fold=0.11, folds=5, seg=18, tint=0.95, ragged=0.2, skirt=0.8)
    y = J[2][1]
    # stained apron
    c.loft([([0, y + 0.02, 0.02], 0.15, 0.135), ([0, J[1][1], 0.02], 0.19, 0.142), ([0, J[0][1], 0.02], 0.2, 0.15), ([0, J[0][1] - 0.2, 0.03], 0.24, 0.19), ([0, J[0][1] - 0.38, 0.035], 0.27, 0.215)],
           lambda v: np.where((vnoise(v, 8, 6) > 0.66)[:, None], hexc("#7a3b38"), hexc("#d5ccb4") * (0.8 + 0.3 * vnoise(v, 12, 2))[:, None]), "skirt0.75", seg=9, arc=(-0.8, 0.8), cap=(False, False), crease=60)
    # the sack: a lumpy load with limbs pressing out
    sk = U(ell([0.0, y + 0.02, -0.27], [0.23, 0.24, 0.19]), ell([0.08, y + 0.2, -0.24], [0.13, 0.12, 0.12]), ell([-0.12, y - 0.13, -0.28], [0.15, 0.13, 0.14]), cone([0.0, y + 0.22, -0.2], [0.02, y + 0.33, -0.17], 0.07, 0.05), k=0.06)
    sk = disp(sk, lambda p: 0.009 * np.sin(p[:, 0] * 34 + p[:, 1] * 20) + 0.007 * np.sin(p[:, 1] * 50))
    c.blob(sk, 420, tone(SACK, 0.25, 9), "torso_noarm", vox=0.026, rough=0.95)
    c.tube([[0.02, y + 0.31, -0.17], [0.05, y + 0.25, -0.02], [0.08, y + 0.1, 0.13], [0.02, y - 0.05, 0.155]], [0.014] * 4, "#6d5136", "torso_noarm", seg=5)
    c.blob(U(cone([-0.12, y + 0.06, -0.4], [-0.2, y + 0.2, -0.47], 0.035, 0.024), ell([-0.215, y + 0.235, -0.48], [0.03, 0.045, 0.022]), k=0.02), 80, tone(SK), "torso_noarm", vox=0.016)
    wound(c, [0.1, y - 0.05, -0.44], 0.055, "torso_noarm", n=(0.3, 0, -1))
    for i in range(4):
        c.tube([[0.02 + i * 0.03, y - 0.0 + i * 0.045, -0.462 + i * 0.012], [0.07 + i * 0.03, y - 0.02 + i * 0.045, -0.452 + i * 0.012]], [0.006, 0.006], "#3b2420", "torso_noarm", seg=3)
    for s in (1, -1):
        sleeve(c, s, (0.068, 0.056, 0.05), shirt_tone(TINT), seg=8, tint=0.95, to=0.72); hand(c, s, tone(SK), 1.15, tris=90, claw=0.6)
        bare_leg(c, s, SK, (0.055, 0.042, 0.044, 0.03), 90)
        o = 7 if s > 0 else 10
        w, e = J[o], J[o - 1]; d = (w - e) / np.linalg.norm(w - e)
        for i in range(3):  # long needles
            a = w + d * 0.1 + V([0, 0, 0.03 - i * 0.03])
            c.tube([a, a + d * (0.27 - 0.03 * i) + V([s * 0.02 * (i - 1), 0, 0.05 * (1 - i)])], [0.008, 0.002], "#dfe6e2", o, seg=4, metal=0.8, rough=0.25, emis=0.08)
        if s > 0: c.tube([w + d * 0.36, w + d * 0.25 + V([0.05, -0.05, 0.09]), w + V([0.0, -0.1, 0.12]), [0.1, J[0][1] - 0.05, 0.19]], [0.004] * 4, "#a83a3a", (7, 0), seg=3)
    return c


def decal(ch, part, inside, box_, col, res=0.012, lift=0.006, bind=None, **kw):
    """paint thrown on the front of a part: a thin sheet laid over its surface"""
    p = ch.parts[part]
    bvh = BVHTree.FromPolygons([tuple(x) for x in p["v"]], [tuple(int(i) for i in t) for t in p["f"]])
    x0, y0, x1, y1 = box_
    nx, ny = int((x1 - x0) / res) + 1, int((y1 - y0) / res) + 1
    vs, idx, fs = [], {}, []
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + i * res, y0 + j * res
            h = bvh.ray_cast(Vector((x, y, 3)), Vector((0, 0, -1)))
            if h[0] is not None: idx[i, j] = len(vs); vs.append([x, y, h[0].z + lift])
    for j in range(ny - 1):
        for i in range(nx - 1):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if all(k in idx for k in q) and inside(x0 + (i + .5) * res, y0 + (j + .5) * res):
                a, b, c_, d = (idx[k] for k in q); fs += [(a, b, c_), (a, c_, d)]
    ch.add(vs, fs, col, bind, crease=80, **kw)
    p = ch.parts[-1]; used = np.unique(p["f"]); mp = -np.ones(len(p["v"]), int); mp[used] = np.arange(len(used))
    for k in "vcmW": p[k] = p[k][used]
    p["f"] = mp[p["f"]]


def big_boot(c, s, k, col="#3f3530", top=0.3, tris=150): boot(c, s, tone(col, 0.15), k, top=top, tris=tris)


@person
def sexton():
    J = skel(2.75, sh=0.21, hip=0.105, up=0.29, fo=0.28)
    k = 2.75 / 1.75
    c = Char("sexton", J)
    CO = "#4b5560"
    h = head(c, "#a3b0aa", 1.7, gaunt=1.4, eyes=SICK, mouth=1.0, tris=320, jaw=1.1, nose=1.3)
    P = lambda x, y, z: h + V([x, y, z]) * 1.7
    strands(c, h, 1.7, "#c9ccc0", 11, 0.42, r=0.026)
    # gravekeeper's hat
    t = P(0, 0.07, -0.01)
    c.loft([(t + V([0, 0.0, 0]), 0.17, 0.19, -6), (t + V([0, -0.03, 0.0]), 0.4, 0.42, -6), (t + V([0, -0.012, 0.0]), 0.41, 0.43, -6), (t + V([0, 0.035, 0]), 0.185, 0.205, -7), (t + V([0, 0.09, -0.004]), 0.178, 0.198, -7), (t + V([0, 0.2, -0.02]), 0.165, 0.18, -9), (t + V([0.0, 0.26, -0.03]), 0.12, 0.125, -14)],
           lambda v: np.where(((v[:, 1] > t[1] + 0.03) & (v[:, 1] < t[1] + 0.1) & (np.hypot(v[:, 0], v[:, 2] - t[2]) < 0.22))[:, None], hexc("#7a6a48"), hexc("#363c42") * (0.8 + 0.5 * vnoise(v, 6, 1))[:, None]), 4, seg=18, crease=45,
           fold=lambda a, u: 1 + (0.05 * math.sin(3 * a + 1) if .1 < u < .4 else 0))
    hem = 0.42
    torso(c, 0.33, 0.22, tone(CO, 0.22, 4, 3, base="#6a5c44"), hem=hem, flare=1.7, waist=0.88, fold=0.12, folds=6, seg=26, skirt=0.75, ragged=0.22, neck=0.12, slit=0.25, chestd=1.05, hemd=0.14)
    # caped shoulders
    ny = J[3][1]
    c.loft([([0, ny + 0.06, -0.015], 0.15, 0.15), ([0, ny - 0.05, -0.01], 0.27, 0.2), ([0, ny - 0.14, 0], 0.39, 0.26), ([0, ny - 0.34, 0], 0.46, 0.31), ([0, ny - 0.5, -0.01], 0.49, 0.34)], tone("#3a424b", 0.25, 5, 7, base=None), "torso", seg=22, hem=0.1, cap=(False, False), fold=lambda a, u: 1 + 0.08 * u * math.sin(6 * a) - (0.16 * u if min(a, 6.283 - a) < 0.3 else 0) - (0.08 * abs(math.sin(5.5 * a)) if u > .95 else 0))
    for s in (1, -1):
        sleeve(c, s, (0.115, 0.1, 0.1), tone(CO, 0.2, 5), seg=10, to=0.85); hand(c, s, tone("#a3b0aa"), 1.95, tris=150, claw=1.0)
        leg(c, s, (0.14, 0.11, 0.095), tone("#3d3f44"), seg=8); big_boot(c, s, 1.75)
    belt(c, 0.3, 0.215, J[0][1] + 0.08, "#5c4630", 0.045, IRON)
    # ring of keys, soil on the chest
    c.bell([0.0, J[2][1] - 0.03, 0.27], 0.06, "torso_noarm", "#7d8f7a", (10, 0, 0), 8)
    # spade in the right hand, held along the forearm line
    w, e = J[10], J[9]
    a = V([w[0] - 0.05, w[1] - 0.12, w[2] + 0.02])
    ax = V([-0.08, -0.55, 0.62]); ax /= np.linalg.norm(ax)
    p0, p1 = a - ax * 0.75, a + ax * 0.85
    c.tube([p0, (p0 + p1) / 2, p1], [0.026, 0.026, 0.028], tone("#7d6444", 0.2, 16), 10, seg=7)
    c.tube([p0 + V([0.11, 0, 0]), p0, p0 - V([0.11, 0, 0])], [0.024] * 3, tone("#7d6444"), 10, seg=6)
    up = np.cross(ax, V([1, 0, 0])); up /= np.linalg.norm(up)
    vs, fs = [], []
    prof = [(-0.02, 0.04, 0.0), (0.03, 0.15, 0.0), (0.25, 0.165, 0.015), (0.4, 0.13, 0.03), (0.5, 0.02, 0.045)]
    for th in (0.014, -0.014):
        for l, ww, b in prof:
            for x, dz in ((-1, 0.035), (0, 0), (1, 0.035)): vs.append(p1 + ax * l + V([x * ww, 0, 0]) + up * (b + dz + th))
    n = len(prof)
    for i in range(n - 1):
        for j in range(2):
            q, r_, d, e_ = i * 3 + j, i * 3 + j + 1, i * 3 + j + 3, i * 3 + j + 4; o = n * 3
            fs += [(q, r_, e_), (q, e_, d), (o + q, o + e_, o + r_), (o + q, o + d, o + e_)]
        for j in (0, 2):
            q, d, o = i * 3 + j, i * 3 + j + 3, n * 3
            fs += [(q, d, o + d), (q, o + d, o + q)] if j == 0 else [(q, o + d, d), (q, o + q, o + d)]
    v_ = np.array(vs); nn = np.cross(v_[fs[0][1]] - v_[fs[0][0]], v_[fs[0][2]] - v_[fs[0][0]])
    if nn @ up < 0: fs = [f[::-1] for f in fs]
    c.add(vs, fs, lambda v: hexc("#8e979a") * (0.65 + 0.55 * vnoise(v, 9, 2))[:, None] * np.where((vnoise(v, 12, 9) > 0.62)[:, None], V([0.9, 0.6, 0.42]), 1), 10, rough=0.35, metal=0.65, crease=35)
    # cracked bell hanging from the left fist on a chain
    w = J[7]
    top = w + V([0.05, -0.16, 0.05])
    for i in range(3): c.tube([top + V([0, -0.055 * i, 0]) + V([math.cos(t) * (0.022 if i % 2 else 0.004), math.sin(t) * 0.036, math.cos(t) * (0.004 if i % 2 else 0.022)]) for t in np.linspace(0, 6.283, 7)], [0.008] * 7, IRON, 7, seg=4, metal=0.7, rough=0.4)
    bc = top + V([0, -0.62, 0]); R = 0.33
    prof = [(0.02, 0.44), (0.09, 0.43), (0.19, 0.37), (0.23, 0.25), (0.26, 0.1), (0.35, -0.02), (0.32, -0.02), (0.22, 0.1), (0.18, 0.28), (0.02, 0.36)]
    m0 = len(c.parts)
    c.lathe(prof, lambda v: hexc("#8a7a4e") * (0.6 + 0.6 * vnoise(v, 7, 3))[:, None] * np.where((vnoise(v, 9, 5) > 0.58)[:, None], V([0.62, 1.05, 0.95]), 1), 7, bc, (4, 20, 6), 18, rough=0.4, metal=0.6, crease=50)
    pt = c.parts[m0]; q = pt["v"][pt["f"]].mean(1) - bc  # bite out a wedge and a crack
    an = np.arctan2(q[:, 0], q[:, 2]); keep = ~((np.abs(an - 0.5) < 0.32) & (q[:, 1] < 0.2)) & ~((np.abs(an - 0.5) < 0.16) & (q[:, 1] < 0.32))
    pt["f"] = pt["f"][keep]
    c.blob(ell(bc + V([0, 0.03, 0]), [0.06, 0.08, 0.06]), 40, SICK, 7, vox=0.03, emis=0.6)
    return c


@person
def haulback():
    J = skel(2.45, sh=0.31, hip=0.16, up=0.33, fo=0.32, leg=0.42, neck=0.06, lean=0.08, ang=34)
    c = Char("haulback", J)
    SK = "#8b9d96"
    hy, cy, ny = J[0][1], J[2][1], J[3][1]
    h = head(c, SK, 1.45, gaunt=0.6, eyes=SICK, mouth=0.9, tris=260, jaw=1.45, off=(0, -0.06, 0.12))
    # mountain of back
    bd = U(ell([0, cy + 0.06, -0.06], [0.5, 0.4, 0.36]), ell([0, ny + 0.02, -0.16], [0.4, 0.26, 0.3]), ell([0, hy + 0.1, 0.02], [0.33, 0.28, 0.27]), ell(J[5] + V([0.02, 0.0, 0]), 0.21), ell(J[8] + V([-0.02, 0.0, 0]), 0.21), ell([0.13, cy + 0.12, 0.2], [0.19, 0.14, 0.13]), ell([-0.13, cy + 0.12, 0.2], [0.19, 0.14, 0.13]), k=0.09)
    bd = disp(bd, lambda p: 0.012 * np.sin(p[:, 1] * 24 + np.sin(p[:, 0] * 14) * 2))
    c.blob(bd, 700, lambda v: hexc(SK) * (0.75 + 0.4 * vnoise(v, 6, 3))[:, None] * np.where((np.abs(vnoise(v, 7, 9) - 0.5) < 0.03)[:, None], 0.7, 1), "torso", vox=0.036, rough=0.6)
    # torn conductor's overalls
    c.loft([([0, cy - 0.1, 0.0], 0.42, 0.33), ([0, hy + 0.16, 0.02], 0.36, 0.3), ([0, hy, 0.01], 0.35, 0.29), ([0, hy - 0.2, 0], 0.37, 0.3)], tone("#50606c", 0.22, 6, base="#6a5c44"), "skirt0.7", seg=16, hem=0.06, cap=(False, False), fold=lambda t, u: 1 + 0.05 * math.sin(6 * t) - (0.12 * abs(math.sin(4 * t)) if u in (0, 1) else 0))
    for s in (1, -1):
        o = 5 if s > 0 else 8
        a, e, w = J[o], J[o + 1], J[o + 2]
        c.blob(U(cone(a, e, 0.17, 0.12), ell(a + (e - a) * 0.5 + V([0, 0, 0.05]), 0.14), cone(e, e + (w - e) * 0.4, 0.12, 0.135), cone(e + (w - e) * 0.4, w, 0.135, 0.09), k=0.05), 200, tone(SK, 0.16, 8), "armL" if s > 0 else "armR", vox=0.034)
        hand(c, s, tone(SK), 2.4, tris=150, claw=0.4)
        leg(c, s, (0.2, 0.14, 0.12), tone("#50606c", 0.22, 6, base="#6a5c44"), seg=9); big_boot(c, s, 1.8, top=0.2)
        c.tube([[s * 0.24, cy + 0.0, 0.34], [s * 0.3, ny + 0.02, 0.2], [s * 0.26, ny + 0.25, -0.12], [s * 0.2, cy + 0.2, -0.42]], [(0.045, 0.016)] * 4, tone("#5a4630"), "torso_noarm", seg=5)
        # chains over the shoulders, trailing behind
        pts = [V([s * 0.36, ny + 0.0, 0.16]), V([s * 0.34, ny + 0.24, -0.06]), V([s * 0.33, cy + 0.2, -0.42]), V([s * 0.3, hy + 0.1, -0.42]), V([s * 0.33, 0.5, -0.5]), V([s * 0.36, 0.07, -0.72]), V([s * 0.42, 0.04, -1.02])]
        L = np.cumsum([0] + [np.linalg.norm(pts[i + 1] - pts[i]) for i in range(len(pts) - 1)])
        nl = 17
        for i in range(nl):
            t = L[-1] * i / nl; j = min(len(pts) - 2, int(np.searchsorted(L, t, side="right") - 1)); d = pts[j + 1] - pts[j]; d_ = d / np.linalg.norm(d)
            p = pts[j] + d_ * (t - L[j]); sd = np.cross(d_, V([1, 0, 0]) if i % 2 else V([0, 0.5, 1])); sd /= np.linalg.norm(sd)
            b = "torso_noarm" if j < 3 else (0,)
            c.tube([p + d_ * math.sin(q) * 0.09 + sd * math.cos(q) * 0.045 for q in np.linspace(0, 6.283, 6)], [0.02] * 6, tone("#77706a", 0.25, 20), b, seg=4, metal=0.65, rough=0.45, cap=(False, False))
    # tram bumper: striped beam, coupling, lamps
    by, bz = cy - 0.02, 0.5
    def stripes(v):
        k = ((v[:, 0] * 1.0 + v[:, 1] * 1.0) * 5.2) % 1 < 0.5
        return np.where(k[:, None], hexc("#d9b03a"), hexc("#33302e")) * (0.7 + 0.45 * vnoise(v, 8, 5))[:, None]
    n = 17
    xs = np.linspace(-0.78, 0.78, n); vs, fs = [], []
    for i, x in enumerate(xs):
        zb = bz - 0.2 * (abs(x) / 0.78) ** 2.2
        for yy, zz in ((0.13, -0.05), (0.13, 0.03), (0.07, 0.06), (-0.07, 0.06), (-0.13, 0.03), (-0.13, -0.05)): vs.append([x, by + yy, zb + zz])
    for i in range(n - 1):
        for j in range(6):
            a, b = i * 6 + j, i * 6 + (j + 1) % 6; fs += [(a, b, b + 6), (a, b + 6, a + 6)]
    for i, r in ((0, 1), (n - 1, 0)):
        q = [i * 6 + j for j in range(6)]; t = [(q[0], q[j + 1], q[j]) for j in range(1, 5)]; fs += t if r == 0 else [x[::-1] for x in t]
    v_ = np.array(vs); f_ = np.array(fs); nn = np.cross(v_[f_[4, 1]] - v_[f_[4, 0]], v_[f_[4, 2]] - v_[f_[4, 0]])
    if ((v_[f_[:, :]].mean(1) - np.stack([v_[f_].mean(1)[:, 0], np.full(len(f_), by), np.full(len(f_), bz - 0.05)], 1)) * np.cross(v_[f_[:, 1]] - v_[f_[:, 0]], v_[f_[:, 2]] - v_[f_[:, 0]])).sum() < 0: fs = [x[::-1] for x in fs]
    c.add(vs, fs, stripes, "torso_noarm", crease=30, rough=0.45, metal=0.4)
    c.box([0, by - 0.02, bz + 0.13], [0.16, 0.14, 0.16], tone("#4c4a48", 0.2, 14), "torso_noarm", bevel=0.02, metal=0.6, rough=0.5)
    c.lathe([(0.05, 0.0), (0.11, 0.02), (0.12, 0.06), (0.001, 0.065)], tone("#6d6862", 0.2, 14), "torso_noarm", [0, by - 0.02, bz + 0.2], (90, 0, 0), 12, metal=0.6, rough=0.45, crease=35)
    for s in (1, -1):
        c.lathe([(0.001, 0.05), (0.07, 0.04), (0.085, 0.05), (0.095, 0.0), (0.06, -0.08)], lambda v, s=s: np.where((np.hypot(v[:, 0] - s * 0.42, v[:, 1] - by - 0.21) < 0.075)[:, None], hexc(SICK if s > 0 else "#2f3432"), hexc("#a59a80")), "torso_noarm", [s * 0.42, by + 0.21, bz - 0.06], (86, 0, 0), 12, rough=0.35, metal=0.4, crease=40,
                emis=(lambda v: np.where((np.hypot(v[:, 0] - 0.42, v[:, 1] - by - 0.21) < 0.075), 0.9, 0)) if s > 0 else 0.0)
        c.box([s * 0.5, by, bz - 0.24], [0.07, 0.07, 0.34], tone("#4c4a48"), "torso_noarm", (0, 0, 0), 0.01, metal=0.6, rough=0.5)
    wound(c, [0.1, ny + 0.1, -0.42], 0.1, "torso_noarm", n=(0, 0.4, -1)); wound(c, [-0.16, cy + 0.1, -0.42], 0.08, "torso_noarm", n=(0, 0, -1))
    strands(c, h, 1.45, "#4d534a", 6, 0.14, r=0.014)
    return c


@person
def choir():
    k = 1.25
    J = skel(2.1, sh=0.2, neck=0.09, leg=0.46)
    hy, cy = J[0][1], J[2][1]
    for s, o in ((1, 5), (-1, 8)):  # the arm chain is a second torso, neck and head
        J[o] = [s * 0.17, hy + 0.22, 0.03]; J[o + 1] = [s * 0.36, hy + 0.55, 0.06]; J[o + 2] = [s * 0.45, hy + 0.72, 0.08]
    c = Char("choir", J)
    ROBE, WHITE = "#4a5a72", "#dcdccc"
    def robe(v): return hexc(ROBE) * (0.75 + 0.45 * vnoise(v, 5, 2))[:, None] * (1 - 0.25 * ss(0.6, 0.1, v[:, 1]))[:, None] + hexc("#6a5c44") * (0.35 * ss(0.4, 0.05, v[:, 1]))[:, None]
    # one great skirt
    c.loft([([0, hy + 0.3, 0.0], 0.3, 0.2), ([0, hy + 0.1, 0.0], 0.38, 0.26), ([0, hy - 0.2, 0.0], 0.47, 0.35), ([0, hy - 0.55, 0], 0.58, 0.46), ([0, 0.16, 0], 0.68, 0.56), ([0, 0.05, 0], 0.7, 0.58)], robe, "skirt0.5", seg=30, hem=0.12, fold=lambda t, u: 1 + 0.09 * u * math.sin(10 * t) + 0.04 * u * math.sin(3 * t + 1))
    faces = [(4, V([0, 0, 0]), J[4] + V([0, 0.11, 0.03]), 1.25), (7, V([0, 0, 0]), J[7] + V([0.04, 0.13, 0.03]), 1.15), (10, V([0, 0, 0]), J[10] + V([-0.04, 0.13, 0.03]), 1.15)]
    torso(c, 0.2, 0.14, robe, hem=hy - 0.02, flare=1.2, waist=1.0, fold=0.06, folds=6, seg=16, neck=0.08, skirt=0.1)
    for s, o in ((1, 5), (-1, 8)):
        a, e, w = J[o], J[o + 1], J[o + 2]
        d = (e - a) / np.linalg.norm(e - a)
        c.tube([a - d * 0.1, a + (e - a) * 0.25, a + (e - a) * 0.6, e - d * 0.05, e + d * 0.02, w], [(0.17, 0.13), (0.185, 0.14), (0.19, 0.135), (0.175, 0.115), (0.12, 0.09), (0.065, 0.065)], robe, "armL" if s > 0 else "armR", seg=12, fold=lambda t, u: 1 + 0.05 * math.sin(5 * t))
    for b, _, hc, sc in faces:
        s = 0 if b == 4 else (1 if b == 7 else -1)
        # white singer's collar
        base = J[3] if b == 4 else J[b - 1] * 0.45 + J[b] * 0.55
        tl = -s * 24
        c.loft([(base + V([0, 0.05, 0]), 0.09, 0.09, 0, tl), (base + V([0, -0.02, 0.0]), 0.17, 0.14, 0, tl), (base + V([-s * 0.03, -0.12, 0.0]), 0.23, 0.18, 0, tl), (base + V([-s * 0.05, -0.18, 0.0]), 0.245, 0.195, 0, tl)], tone(WHITE, 0.16, 12), (2, 3) if b == 4 else b - 1, seg=16, hem=0.03, cap=(False, False), fold=lambda t, u: 1 + 0.07 * u * math.sin(8 * t))
        P = lambda x, y, z, hc=hc, sc=sc: hc + rotm(0, s * 24, tl * 0.5) @ (V([x, y, z]) * sc)
        off = (hc - J[b] - V([0, 0.105 * sc, 0.022 * sc]))
        ch_head(c, hc, sc, b, s, tl)
    # joined hands, held out
    for s in (1, -1):
        c.tube([[s * 0.2, cy + 0.06, 0.1], [s * 0.24, cy - 0.14, 0.26], [s * 0.07, cy - 0.16, 0.36]], [0.085, 0.09, 0.1], robe, 2, seg=9, hem=0.05)
        c.blob(U(ell([s * 0.02, cy - 0.12, 0.4], [0.022, 0.06, 0.05]), *[cone([s * 0.02, cy - 0.08 + i * 0.0, 0.38 + i * 0.022], [s * 0.012, cy - 0.0, 0.39 + i * 0.02], 0.012, 0.008) for i in range(4)], k=0.01), 90, tone("#a9b6b0"), 2, vox=0.012)
    c.box([0, cy - 0.2, 0.36], [0.24, 0.02, 0.17], tone("#8a4038"), 2, (24, 0, 0), 0.006)
    c.box([0, cy - 0.185, 0.365], [0.22, 0.018, 0.155], tone("#e6dfc4"), 2, (24, 0, 0), 0.004)
    return c


def ch_head(c, hc, sc, b, s, tl):
    """hooded singer's face with a wide open mouth"""
    M = rotm(0, s * 24, tl * 0.5)
    P = lambda x, y, z: hc + M @ (V([x, y, z]) * sc)
    r = (0, s * 24, tl * 0.5)
    f = U(ell(P(0, 0.02, -0.01), V([0.082, 0.1, 0.095]) * sc, r), ell(P(0, -0.075, 0.03), V([0.055, 0.075, 0.058]) * sc, r), cone(P(0, 0.015, 0.08), P(0, -0.02, 0.1), 0.011 * sc, 0.014 * sc), k=0.04 * sc)
    f = sub(f, ell(P(0, -0.085, 0.085), V([0.032, 0.05, 0.05]) * sc, r), *[ell(P(g * 0.034, 0.014, 0.09), V([0.021, 0.015, 0.02]) * sc, r) for g in (1, -1)], k=0.012 * sc)
    c.blob(f, 300, tone("#b9c4bc", 0.12, 24), b, vox=0.0115 * sc)
    c.blob(ell(P(0, -0.085, 0.052), V([0.03, 0.046, 0.022]) * sc, r), 40, SICK, b, vox=0.013 * sc, emis=0.8)
    for g in (1, -1): c.blob(ell(P(g * 0.034, 0.013, 0.078), 0.013 * sc), 20, SICK, b, vox=0.008 * sc, emis=1.0)
    hd = sub(U(ell(P(0, 0.025, -0.02), V([0.112, 0.128, 0.12]) * sc, r), cone(P(0, -0.07, -0.03), P(0, -0.13, -0.02), 0.09 * sc, 0.1 * sc), k=0.04), ell(P(0, -0.015, 0.09), V([0.076, 0.122, 0.13]) * sc, r), ell(P(0, 0.0, 0), V([0.09, 0.108, 0.1]) * sc, r), k=0.01)
    c.blob(disp(hd, lambda p: 0.004 * np.sin(p[:, 1] * 60)), 260, tone("#3b475c", 0.25, 8), b, vox=0.0155 * sc)


@person
def lamplighter():
    J = skel(2.85, sh=0.15, hip=0.07, up=0.31, fo=0.31, leg=0.55, neck=0.1, ang=22)
    c = Char("lamplighter", J)
    CO = "#5b5548"
    h = head(c, "#aab6ae", 1.45, gaunt=1.5, eyes=SICK, mouth=0.8, tris=300, nose=1.8, jaw=0.85)
    P = lambda x, y, z: h + V([x, y, z]) * 1.45
    strands(c, h, 1.45, "#3f423b", 9, 0.24, r=0.016)
    t = P(0, 0.07, -0.01)
    c.loft([(t, 0.13, 0.15, -5), (t + V([0, -0.004, 0]), 0.23, 0.25, -5), (t + V([0, 0.01, 0]), 0.235, 0.255, -5), (t + V([0, 0.025, 0]), 0.14, 0.158, -5), (t + V([0, 0.08, 0]), 0.138, 0.155, -5), (t + V([0.0, 0.22, -0.01]), 0.128, 0.142, -8), (t + V([0.03, 0.3, -0.025]), 0.15, 0.162, -13), (t + V([0.045, 0.4, -0.045]), 0.16, 0.17, -20), (t + V([0.05, 0.41, -0.05]), 0.1, 0.11, -24)],
           lambda v: np.where(((v[:, 1] > t[1] + 0.02) & (v[:, 1] < t[1] + 0.09) & (np.hypot(v[:, 0], v[:, 2] - t[2]) < 0.17))[:, None], hexc("#8a6a3a"), hexc("#3a3833") * (0.75 + 0.6 * vnoise(v, 7, 1))[:, None]), 4, seg=16, crease=45)
    torso(c, 0.21, 0.15, tone(CO, 0.22, 5, 3, base="#6e604a"), hem=0.75, flare=1.6, waist=0.76, fold=0.13, folds=6, seg=22, skirt=0.8, ragged=0.3, neck=0.1, slit=0.35, hemd=0.12)
    collar(c, 0.115, 0.13, tone("#4a463c"), out=1.6, seg=14)
    for s in (1, -1):
        sleeve(c, s, (0.075, 0.062, 0.06), tone(CO, 0.2, 6), seg=9, cuff=tone("#8a6a3a"), to=0.9); hand(c, s, tone("#aab6ae"), 1.75, tris=140, claw=1.3)
        leg(c, s, (0.095, 0.07, 0.062), tone("#45443f"), seg=8); big_boot(c, s, 1.45, "#3a332d", top=0.34, tris=130)
    belt(c, 0.165, 0.128, J[0][1] + 0.05, "#5c4630", 0.035, BRONZE)

    def lamp(p, r, bind, tilt=(0, 0, 0), lit=False):
        M = rotm(*tilt); q = lambda x, y, z: V(p) + M @ (V([x, y, z]) * r)
        fr = tone("#6d5f45", 0.25, 20)
        c.lathe([(0.5 * r, 0.0), (0.56 * r, 0.08 * r), (0.001, 0.09 * r)], fr, bind, q(0, 0, 0), tilt, 6, rough=0.5, metal=0.6, crease=25)
        c.lathe([(a * r, b * r) for a, b in [(0.42, 0.09), (0.55, 0.95), (0.001, 0.96)]], "#9dff4a" if lit else "#46534f", bind, V(p), tilt, 6, rough=0.12, metal=0.1, crease=25, emis=0.55 if lit else 0.02)
        c.lathe([(a * r, b * r) for a, b in [(0.72, 0.95), (0.7, 1.02), (0.3, 1.3), (0.14, 1.34), (0.14, 1.45), (0.001, 1.46)]], fr, bind, V(p), tilt, 6, rough=0.5, metal=0.6, crease=25)
        for i in range(6):
            a = i * math.pi / 3
            c.tube([q(math.sin(a) * 0.45, 0.06, math.cos(a) * 0.45), q(math.sin(a) * 0.58, 0.97, math.cos(a) * 0.58)], [0.035 * r, 0.035 * r], "#54492f", bind, seg=3)
    # dead lamps: a rack on the back, two at the belt
    y = J[2][1]
    c.tube([[-0.3, y + 0.24, -0.22], [0.3, y + 0.24, -0.22]], [0.018, 0.018], tone("#6b5436"), "torso_noarm", seg=5)
    for s in (1, -1): c.tube([[s * 0.1, y + 0.24, -0.22], [s * 0.1, J[5][1] + 0.09, 0], [s * 0.1, y - 0.0, 0.165]], [(0.02, 0.01)] * 3, "#54422c", "torso_noarm", seg=4)
    for i, (x, dy) in enumerate([(-0.27, -0.28), (0.0, -0.34), (0.27, -0.26)]):
        c.tube([[x, y + 0.24, -0.23], [x, y + dy + 0.27, -0.25]], [0.006, 0.006], IRON, "torso_noarm", seg=3); lamp([x, y + dy, -0.26], 0.18, "torso_noarm", (8, 0, (i - 1) * 8))
    lamp([0.2, J[0][1] - 0.28, 0.05], 0.13, (0, 11), (0, 0, 8)); lamp([-0.19, J[0][1] - 0.22, 0.08], 0.11, (0, 14), (0, 0, -8))
    # hooked pole in the right hand
    w = J[10]
    a = V([w[0] - 0.03, w[1] - 0.12, w[2] + 0.03]); ax = V([-0.03, 0.42, 0.9]); ax /= np.linalg.norm(ax)
    p0, p1 = a - ax * 1.15, a + ax * 1.75
    c.tube([p0, a, p1], [0.022, 0.024, 0.02], tone("#6b5436", 0.25, 12), 10, seg=6)
    up = V([0, 1, 0]) - ax * ax[1]; up /= np.linalg.norm(up)
    c.tube([p1 - ax * 0.05, p1 + ax * 0.16, p1 + ax * 0.3 - up * 0.05, p1 + ax * 0.33 - up * 0.2, p1 + ax * 0.2 - up * 0.3, p1 + ax * 0.06 - up * 0.24], [0.026, 0.026, 0.026, 0.024, 0.018, 0.004], "#8d8a80", 10, seg=6, metal=0.7, rough=0.35)
    c.tube([p1 + ax * 0.02, p1 + ax * 0.06 + up * 0.16], [0.024, 0.006], "#8d8a80", 10, seg=5, metal=0.7, rough=0.35)
    c.tube([p1 - ax * 0.12, p1 - ax * 0.0], [0.034, 0.034], BRONZE, 10, seg=8, metal=0.7, rough=0.4)
    return c


@person
def marked():
    J = skel(2.2, sh=0.26, hip=0.13, leg=0.47, up=0.3, fo=0.31)
    J[8] = J[8] + V([-0.05, 0.02, 0]); J[9] = J[9] + V([-0.12, -0.06, 0]); J[10] = J[10] + V([-0.16, -0.18, 0.02])
    c = Char("marked", J)
    SK = "#9a8f92"
    h = head(c, SK, 1.4, gaunt=1.1, eyes=SICK, mouth=1.8, tris=300, jaw=1.3, teeth=True)
    hy, cy, ny = J[0][1], J[2][1], J[3][1]
    bd = U(ell([0, cy + 0.03, -0.01], [0.33, 0.27, 0.2]), ell([-0.12, J[5][1] + 0.03, -0.05], [0.26, 0.16, 0.17]), ell([0.12, cy + 0.1, 0.12], [0.15, 0.1, 0.09]), ell([-0.12, cy + 0.1, 0.12], [0.16, 0.1, 0.1]), cone([0, cy - 0.12, 0.0], [0, hy, 0], 0.2, 0.18), ell(J[5], 0.13), ell(J[8], 0.21), k=0.06)
    bd = disp(bd, lambda p: 0.007 * np.sin((p[:, 1] - np.abs(p[:, 0]) * 0.4) * 60) * ss(cy + 0.03, cy - 0.06, p[:, 1]))
    mc = V([0.02, cy + 0.06, 0.0])

    c.blob(bd, 760, lambda v: hexc(SK) * (0.78 + 0.35 * vnoise(v, 8, 3))[:, None], "torso", vox=0.026, rough=0.6)

    def bellshape(x, y):
        x -= mc[0]; y -= mc[1]
        return (abs(x) < 0.05 + 0.06 * min(1, max(0, (0.05 - y) / 0.16)) and -0.09 < y < 0.09) or (abs(x) < 0.15 and abs(y + 0.105) < 0.018) or math.hypot(x, y + 0.145) < 0.026 or (abs(x) < 0.018 and 0 < y < 0.12)
    decal(c, len(c.parts) - 1, bellshape, (-0.16, mc[1] - 0.19, 0.2, mc[1] + 0.14), tone("#efe6cf", 0.2, 26), 0.018, bind="torso", rough=0.9)
    leg_c = tone("#5d5046", 0.2, 7, base="#4e463c")
    c.loft([([0, hy + 0.1, 0], 0.2, 0.18), ([0, hy, 0], 0.23, 0.2), ([0, hy - 0.16, 0], 0.27, 0.23)], leg_c, "skirt0.8", seg=14, hem=0.05, cap=(False, False), fold=lambda t, u: 1 + 0.05 * math.sin(6 * t))
    belt(c, 0.205, 0.185, hy + 0.09, "#54422c", 0.035, IRON, seg=14)
    for s in (1, -1):
        leg(c, s, (0.14, 0.1, 0.085), leg_c, seg=9, to=0.6); bare_leg(c, s, SK, (0.06, 0.07, 0.078, 0.052), 120, fs=1.55)
    a, e, w = J[5], J[6], J[7]
    c.blob(U(cone(a, e, 0.11, 0.08), ell(a + (e - a) * 0.5, 0.1), cone(e, w, 0.085, 0.055), k=0.03), 150, tone(SK, 0.14, 9), "armL", vox=0.026); hand(c, 1, tone(SK), 1.7, tris=120, claw=1.0)
    a, e, w = J[8], J[9], J[10]  # the overgrown arm
    c.blob(disp(U(cone(a, e, 0.17, 0.14), ell(a + (e - a) * 0.45, 0.18), cone(e, e + (w - e) * 0.5, 0.15, 0.17), cone(e + (w - e) * 0.5, w, 0.17, 0.12), k=0.05), lambda p: 0.01 * np.sin(p[:, 1] * 40 + p[:, 2] * 30)), 320, tone(SK, 0.2, 8), "armR", vox=0.032)
    hand(c, -1, tone("#8a6f74"), 2.7, tris=200, claw=1.5)
    for i, (t, q) in enumerate([(0.1, 0), (0.45, 0), (0.85, 0), (0.25, 1), (0.6, 1)]):
        b = (a + (e - a) * t) if q == 0 else (e + (w - e) * t)
        d = V([-0.8, 0.45, -0.35 + 0.2 * (i % 2)]); d /= np.linalg.norm(d)
        c.tube([b + d * 0.12, b + d * 0.24, b + d * 0.4 + V([0, 0.04, 0])], [0.045, 0.03, 0.004], lambda v: hexc("#e0d8bc") * (0.8 + 0.3 * vnoise(v, 20, 1))[:, None], 8 if q == 0 else 9, seg=6)
    for i in range(6):  # glowing spine
        y = hy + 0.12 + i * 0.13; z = -0.17 - 0.05 * math.sin(i * 0.62)
        c.tube([[0, y, z], [0, y + 0.05, z - 0.1], [0, y + 0.14, z - 0.19]], [0.045, 0.03, 0.004], "#e0d8bc", "torso_noarm", seg=6)
        c.blob(ell([0.0, y - 0.04, z - 0.03], [0.045, 0.04, 0.03]), 24, SICK, "torso_noarm", vox=0.02, emis=0.8)
    strands(c, h, 1.4, "#403a3a", 7, 0.2, r=0.016)
    return c


@person
def dog():
    J = np.array([[0, .5, -.27], [0, .53, -.08], [0, .52, .16], [0, .58, .3], [0, .74, .4], [.09, .44, .2], [.09, .25, .16], [.09, .05, .2], [-.09, .44, .2], [-.09, .25, .16], [-.09, .05, .2], [.085, .46, -.28], [.09, .26, -.24], [.09, .06, -.32], [-.085, .46, -.28], [-.09, .26, -.24], [-.09, .06, -.32]], float)
    c = Char("dog", J)
    TAN, DK, CR = "#c98a4a", "#4a2e1e", "#efdcb4"

    def fur(v):
        n = vnoise(v * V([2, 1, 0.6]), 34, 2)
        k = hexc(TAN) * (0.75 + 0.5 * n)[:, None]
        sad = ss(0.5, 0.6, v[:, 1] + n * 0.05) * ss(0.38, 0.2, v[:, 2])
        k = k * (1 - sad[:, None]) + hexc(DK) * (0.8 + 0.5 * n)[:, None] * sad[:, None]
        be = ss(0.42, 0.36, v[:, 1]) * (np.abs(v[:, 0]) < 0.09) * (v[:, 1] > 0.3)
        ch_ = ss(0.24, 0.3, v[:, 2]) * ss(0.6, 0.5, v[:, 1])
        be = np.maximum(be, ch_)[:, None]
        return k * (1 - be) + hexc(CR) * be
    bd = U(ell([0, .5, .13], [.115, .145, .18]), ell([0, .52, -.08], [.095, .115, .2]), ell([0, .5, -.26], [.1, .12, .13]), cone([0, .55, .22], [0, .7, .36], .1, .07), k=.06)
    c.blob(disp(bd, lambda p: 0.004 * np.sin(p[:, 2] * 90 + np.sin(p[:, 1] * 60))), 460, fur, (0, 1, 2, 3), vox=0.0185)
    H = J[4]
    hd = U(ell(H + V([0, .02, .03]), [.075, .07, .085]), cone(H + V([0, -.005, .08]), H + V([0, -.025, .19]), .042, .029), ell(H + V([0, -.045, .13]), [.028, .018, .06]), k=.03)
    hd = sub(hd, *[ell(H + V([g * .036, .032, .096]), .013) for g in (1, -1)], k=.008)

    def hc(v):
        q = v - H; k = fur(v) * 0 + hexc(TAN) * (0.8 + 0.4 * vnoise(v, 30, 1))[:, None]
        mz = ss(.1, .14, q[:, 2])[:, None]; k = k * (1 - mz) + hexc(DK) * mz
        ck = (ss(.0, -.03, q[:, 1]) * ss(.12, .06, q[:, 2]))[:, None]
        return k * (1 - ck) + hexc(CR) * ck
    c.blob(hd, 300, hc, 4, vox=0.0125)
    c.blob(ell(H + V([0, -.014, .218]), [.016, .013, .012]), 24, "#17110f", 4, vox=0.008, rough=0.2)
    for g in (1, -1):
        c.blob(ell(H + V([g * .036, .031, .1]), .0125), 24, "#2a170d", 4, vox=0.007, rough=0.1)
        c.tube([H + V([g * .045, .06, .0]), H + V([g * .056, .105, -.005]), H + V([g * .06, .155, .0])], [(.034, .014), (.028, .011), (.004, .003)], lambda v: hexc(DK) * (0.9 + 0.5 * vnoise(v, 30, 1))[:, None], 4, seg=6)
        for o, r in ((5 if g > 0 else 8, (.052, .032, .026, .021)), (11 if g > 0 else 14, (.075, .04, .03, .021))):
            a, k, f = J[o], J[o + 1], J[o + 2]
            c.blob(U(cone(a, k, r[0], r[1]), cone(k, f, r[2], r[3]), ell(f + V([0, -.025, .025]), [.026, .024, .042]), k=.02), 120, lambda v: (lambda t: hexc(TAN) * (1 - t) + hexc(CR) * t)(ss(.2, .08, v[:, 1])[:, None]) * (0.85 + 0.3 * vnoise(v, 24, 3))[:, None], (o, o + 1, o + 2), vox=0.0145)
    c.tube([[0, .56, -.36], [0, .62, -.47], [0, .74, -.54], [0, .85, -.52]], [(.026, .026), (.038, .038), (.042, .042), (.006, .006)], lambda v: hexc(DK) * (0.8 + 0.6 * vnoise(v, 30, 1))[:, None], 0, seg=7)
    c.tube([[math.sin(t) * .088, .645 - math.cos(t) * .045, .3 + math.cos(t) * .08] for t in np.linspace(0, 6.283, 11)], [(.016, .012)] * 11, "#a8392a", (3,), seg=5, cap=(False, False))
    c.bell([0, .545, .395], .035, 3, BRONZE, (0, 0, 0), 8)
    return c


LO = dict(drifter_a=640, drifter_b=640, drifter_c=700, skitter=640, listener=760, blister=760, slab=900, gob=760, crier=760, low=640, echo=900, mender=820)


# ------------------------------------------------------------------ main
def main():
    want = sys.argv[1:]
    cache = os.path.join(HERE, ".cache"); os.makedirs(cache, exist_ok=True)
    done = []
    for n, fn in BUILD.items():
        p = os.path.join(cache, n + ".pkl")
        if (want and n not in want) and os.path.exists(p):
            done += pickle.load(open(p, "rb")); continue
        t = time.time()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        ch = fn()
        lo = ch.lighter(LO[n]) if n in LO else None
        geo = ch.finish(); ch.parts = []
        res = [(ch, geo)]
        if lo: g2 = lo.finish(rays=24); lo.parts = []; res.append((lo, g2))
        pickle.dump(res, open(p, "wb")); done += res
        print(f"{n:14s} tris {len(geo[5]):5d} verts {len(geo[0]):5d} h {geo[0][:,1].max():.2f}  lo {len(g2[5]) if lo else 0} {time.time() - t:.1f}s", flush=True)
    meta, size = pack(done, OUT)
    print("packed", len(meta), "meshes", size // 1024, "KB")


if __name__ == "__main__":
    main()
