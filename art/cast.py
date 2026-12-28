"""Shared parts for the cast: palette, skeleton, heads, hands, clothes. Used by cast_ringers.py, cast_hushed.py and cast_bosses.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from peoplelib import *  # noqa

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


def strands(c, h, s, col, n, l, bind=(3, 4), r=0.016):
    for i in range(n):
        a = math.pi * (0.32 + 1.36 * i / (n - 1))
        x, z = math.sin(a), math.cos(a)
        p = h + V([x * 0.085, 0.05, z * 0.098 - 0.01]) * s
        ll = l * (0.8 + 0.35 * math.sin(i * 2.7) ** 2)
        c.tube([p, p + V([x * 0.03, -0.07, z * 0.02]) * s, p + V([x * 0.045, -ll * 0.6, z * 0.03]), p + V([x * 0.03, -ll, z * 0.015])], [(r * 1.2, r * 0.6), (r * 1.7, r * 0.7), (r * 1.4, r * 0.6), (r * 0.3, r * 0.3)], tone(col, 0.25, 30, i), bind, seg=4, ref=(x, 0, z))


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


