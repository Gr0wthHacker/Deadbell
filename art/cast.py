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


# ------------------------------------------------------------------ fine parts for the Ringers
class Figure(Char):
    """a Char that is looked at up close: softer baked shade and very little dirt on faces"""
    def unseen(self, near=0.11, rays=40):
        """drops faces that lie snug under something that moves with them, where no one can see them"""
        vs, fs, w, own, base = [], [], [], [], 0
        for i, p in enumerate(self.parts):
            vs.append(p["v"]); fs.append(p["f"] + base); base += len(p["v"]); w.append(p["W"][p["f"]].mean(1)); own += [(i, t) for t in range(len(p["f"]))]
        v, f, w = np.concatenate(vs), np.concatenate(fs), np.concatenate(w)
        bvh = BVHTree.FromPolygons([tuple(x) for x in v], [tuple(int(i) for i in t) for t in f], epsilon=0.0)
        g = (np.arange(rays) + 0.5) / rays; a = np.arange(rays) * 2.39996; z = 1 - 0.93 * g; q = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1)
        n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); L = np.linalg.norm(n, axis=1, keepdims=True); n = n / np.maximum(L, 1e-12); c = v[f].mean(1)
        keep = np.ones(len(f), bool)
        for t in range(len(f)):
            if L[t, 0] < 1e-10: keep[t] = False; continue
            M = frame_to(n[t], (0, 1, 0) if abs(n[t][1]) < 0.9 else (1, 0, 0)); D = q @ M.T; seen = False
            for o in (c[t], *(c[t] * 0.06 + v[f[t]] * 0.94), *(c[t] * 0.1 + (v[f[t]] + v[np.roll(f[t], 1)]) * 0.45)):
                o = Vector(o + n[t] * 0.0012)
                for d in D:
                    h = bvh.ray_cast(o, Vector(d), near)
                    if h[0] is None or np.abs(w[h[2]] - w[t]).sum() > 0.6: seen = True; break
                if seen: break
            keep[t] = seen
        k = 0
        for p in self.parts:
            m = len(p["f"])
            if not p.get("keep"): p["f"] = p["f"][keep[k:k + m]]
            k += m
        self.parts = [p for p in self.parts if len(p["f"])]
        for p in self.parts:
            u = np.unique(p["f"]); mp = -np.ones(len(p["v"]), int); mp[u] = np.arange(len(u)); p["f"] = mp[p["f"]]
            for a in "vcmWn":
                if p.get(a) is not None: p[a] = p[a][u]
        return int((~keep).sum())

    def finish(self, **kw):
        self.unseen()
        for k, v in dict(ao_min=0.70 if HD[0] > 1 else 0.6, dirt=0.03, rays=40, ao_dist=0.26).items(): kw.setdefault(k, v)
        return super().finish(**kw)


def gauss(x, c, w): return np.exp(-(((x - c) / w) ** 2))


def curve(pts, n):
    """n points on a smooth path through pts (any width)"""
    p = np.array(pts, float); m = len(p)
    if m == 2: return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n)[:, None]
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for u in np.linspace(0, m - 1, n):
        i = min(int(u), m - 2); t = u - i
        a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def gnormals(G, closed):
    a = np.roll(G, -1, 1) - np.roll(G, 1, 1) if closed else np.gradient(G, axis=1)
    b = np.gradient(G, axis=0)
    n = np.cross(a, b)
    return n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)


HD = [1]     # how many times finer the grids of cloth, hair and leather are laid than they are written down


BEND = 0.0007     # m. A grid gets more rows or columns only where they move its surface at least this far


def finer(G, C, k, closed):
    """k times as many rows and columns on smooth curves through the old ones. Rows laid close together, for a sharp edge, stay sharp"""
    def go(X, S, k, wrap):   # along axis 0. S: where the points are, for the lengths between them
        if wrap: X = np.concatenate([X[-2:], X, X[:3]]); S = np.concatenate([S[-2:], S, S[:3]])
        m = len(X); h = np.maximum(np.linalg.norm(np.diff(S, axis=0), axis=2), 1e-6)[..., None]; d = np.diff(X, axis=0) / h; T = np.zeros_like(X)
        w = np.minimum(h[1:], h[:-1]) / np.maximum(h[1:], h[:-1]); mid = (d[:-1] * h[1:] + d[1:] * h[:-1]) / (h[1:] + h[:-1]); T[1:-1] = mid; T[0], T[-1] = d[0], d[-1]
        a = np.linalg.norm(d[:-1], axis=2, keepdims=True); b = np.linalg.norm(d[1:], axis=2, keepdims=True); cs = (d[:-1] * d[1:]).sum(2, keepdims=True) / np.maximum(a * b, 1e-12); soft = np.clip((cs - 0.45) / 0.35, 0, 1) * np.clip((w - 0.10) / 0.22, 0, 1)     # a sharp turn or a sudden step in spacing marks an edge
        out = []
        lo, hi = (2, m - 3) if wrap else (0, m - 1)
        for i in range(lo, hi):
            t0 = T[i] if 0 < i < m - 1 else d[i]; t1 = T[i + 1] if i + 1 < m - 1 else d[i]
            if 0 < i: t0 = t0 * soft[i - 1] + d[i] * (1 - soft[i - 1])
            if i + 1 < m - 1: t1 = t1 * soft[i] + d[i] * (1 - soft[i])
            for q in range(k): t = q / k; t2, t3 = t * t, t * t * t; out.append((2 * t3 - 3 * t2 + 1) * X[i] + (t3 - 2 * t2 + t) * h[i] * t0 + (3 * t2 - 2 * t3) * X[i + 1] + (t3 - t2) * h[i] * t1)
        if not wrap: out.append(X[-1])
        return np.array(out)
    def lin(X, k, wrap):
        if wrap: X = np.concatenate([X, X[:1]])
        out = [X[i] * (1 - q / k) + X[i + 1] * q / k for i in range(len(X) - 1) for q in range(k)]
        if not wrap: out.append(X[-1])
        return np.array(out)
    tr = lambda X: X.transpose(1, 0, 2); ka = kb = 1
    if len(G) > 2:
        A, B = go(G, G, k, False), lin(G, k, False)
        if np.quantile(np.linalg.norm(A - B, axis=2).max(1), 0.9) > BEND: G, C, ka = A, lin(C, k, False), k
    Gt = tr(G); A, B = go(Gt, Gt, k, closed), lin(Gt, k, closed)
    if np.quantile(np.linalg.norm(A - B, axis=2).max(1), 0.9) > BEND: G, C, kb = tr(A), tr(lin(tr(C), k, closed)), k
    return G, C, ka, kb


def crisp(G, C, C0, k, w=0.0012):
    """Where one color ends and another begins from row to row, two rows close together mark the line, so a hem or a stripe has a clean edge and does not fade. C0: the colors before the rows were made finer, k: how many fine rows to one of those. Also gives back where each fine row went"""
    hue = C0 / np.maximum(np.linalg.norm(C0, axis=2, keepdims=True), 1e-3)     # a change of color, not of light
    st = {i for i in range(len(C0) - 1) if np.median(np.abs(C0[i + 1] - C0[i]).max(1)) > 0.05 and np.median(np.linalg.norm(hue[i + 1] - hue[i], axis=1)) > 0.17 and np.median(np.linalg.norm(G[(i + 1) * k] - G[i * k], axis=1)) > 0.012}; g, c, at = [], [], []
    for r in range(len(G)):
        i, q = divmod(r, k); at.append(len(g)); on = i in st
        if on and 2 * q == k: d = (G[r + 1] - G[r - 1]); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); g += [G[r] - d * w, G[r] + d * w]; c += [C0[i], C0[i + 1]]; continue
        g.append(G[r]); c.append(C[r] if not on else C0[i] if 2 * q < k else C0[i + 1])
        if on and 2 * q < k < 2 * (q + 1): d = G[r + 1] - G[r]; m = (G[r + 1] + G[r]) / 2; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); g += [m - d * w, m + d * w]; c += [C0[i], C0[i + 1]]
    return np.array(g), np.array(c), at


def sheet(ch, G, col, bind, closed=False, thick=0.0, inner=0.45, ref=None, wear=1.0, caps=(False, False), back=None, **kw):
    """cloth laid on a grid of points G[row][column]. thick gives it a back and an edge (back: which rows the back keeps). Hollows go darker and ridges lighter by themselves"""
    G = np.array(G, float); m, n = G.shape[:2]
    N = gnormals(G, closed)
    if ref is None:
        mid = G.mean(1, keepdims=True) if closed else np.concatenate([np.zeros((m, 1, 1)), G[:, :, 1:2].mean(1, keepdims=True), np.zeros((m, 1, 1))], 2)
        o = (N * (G - mid)).sum()
    else: o = (N * (G - V(ref, float))).sum()
    flip = o < 0
    if flip: N = -N
    v = G.reshape(-1, 3)
    # paint
    C = col(v) if callable(col) else np.tile(hexc(col) if isinstance(col, str) else col, (m * n, 1)) if np.ndim(col) < 2 else np.asarray(col).reshape(-1, 3)
    if wear:
        nb = [np.roll(G, 1, 1), np.roll(G, -1, 1)] if closed else [np.concatenate([G[:, :1], G[:, :-1]], 1), np.concatenate([G[:, 1:], G[:, -1:]], 1)]
        lap = ((nb[0] + nb[1]) / 2 - G); L = (lap * N).sum(2) / np.maximum(np.linalg.norm(nb[0] - nb[1], axis=2), 1e-4)
        if not closed: L[:, 0] = L[:, -1] = 0
        L = L - np.median(L)
        if m > 2:
            up = np.zeros((m, n)); q = (G[:-2] + G[2:]) / 2 - G[1:-1]
            up[1:-1] = (q * N[1:-1]).sum(2) / np.maximum(np.linalg.norm(G[:-2] - G[2:], axis=2), 1e-4); L = L + up * 0.8
        C = C * np.clip(1 - (2.4 if HD[0] > 1 else 4.2) * wear * L, 0.62, 1.22).reshape(-1, 1)
    k_ = kw.pop("hd", HD[0]); again = kw.pop("repaint", False)
    if k_ > 1 and m > 1 and n > 2 and kw.get("kind") != "strand":
        G, C, ka_, kb_ = finer(G, C.reshape(m, n, 3), k_, closed)
        if back is not None: back = [(i % m) * ka_ for i in back]
        if kw.get("kind", "plain") in ("cloth", "leather", "plain"):
            G, C, at_ = crisp(G, C, C[::ka_], ka_)
            if back is not None: back = [at_[i] for i in back]
            if not closed: a_, b_, _ = crisp(G.transpose(1, 0, 2), C.transpose(1, 0, 2), C[:, ::kb_].transpose(1, 0, 2), kb_); G, C = a_.transpose(1, 0, 2), b_.transpose(1, 0, 2)
        C = C.reshape(-1, 3)
        if again: C = col(G.reshape(-1, 3))
        m, n = G.shape[:2]; N = gnormals(G, closed); N = -N if flip else N; v = G.reshape(-1, 3)
    F = []
    for i in range(m - 1):
        for j in range(n if closed else n - 1):
            a, b = i * n + j, i * n + (j + 1) % n
            F += [(a, b, b + n), (a, b + n, a + n)]
    vs, cs = [v], [C]
    k = m * n
    if thick:
        bk = list(range(m)) if back is None else sorted({i % m for i in back}); nb_ = len(bk)
        vs.append((G - N * thick)[bk].reshape(-1, 3)); cb = C.reshape(m, n, 3)[bk].reshape(-1, 3); cs.append(cb * inner if not isinstance(inner, str) else np.tile(hexc(inner), (len(cb), 1)))
        for i in range(nb_ - 1):
            for j in range(n if closed else n - 1):
                a, b = k + i * n + j, k + i * n + (j + 1) % n; F += [(b + n, b, a), (a + n, b + n, a)]
        E = []
        for j in range(n if closed else n - 1):
            q = (j + 1) % n
            if not caps[0] and bk[0] == 0: E.append((q, j, k + q, k + j))
            if not caps[1]: E.append(((m - 1) * n + j, (m - 1) * n + q, k + (nb_ - 1) * n + j, k + (nb_ - 1) * n + q))
        if not closed:
            for sd, c0 in ((0, 0), (1, n - 1)):
                for i in range(m - 1):
                    bi = lambda i: k + min(range(nb_), key=lambda q: abs(bk[q] - i)) * n + c0
                    a, b, A, B_ = i * n + c0, (i + 1) * n + c0, bi(i), bi(i + 1); E.append((a, b, A, B_) if sd == 0 else (b, a, B_, A))
        for a, b, A, B_ in E:
            F.append((a, A, b)); 
            if A != B_: F.append((A, B_, b))
    base = sum(len(x) for x in vs)
    for end, i in ((0, 0), (1, m - 1)):
        if caps[end] and closed:
            vs.append(G[i].mean(0)[None]); cs.append(C[i * n:(i + 1) * n].mean(0)[None])
            for j in range(n):
                a, b = i * n + j, i * n + (j + 1) % n
                F.append((base, b, a) if end == 0 else (base, a, b))
            base += 1
    F = np.array(F)
    if flip: F = F[:, ::-1]
    c = np.concatenate(cs)
    kw.setdefault("crease", 62)
    return ch.add(np.concatenate(vs), F, lambda _: c, bind, **kw)


def cloth_tone(col, dust="#8a7c66", low=0.42, hem=None, var=0.07, seed=1, f=8):
    """cloth paint: soft mottling and dust that gathers toward the ground"""
    a = hexc(col)

    def g(v):
        c = a * (1 - var + 2 * var * (0.65 * vnoise(v, f, seed) + 0.35 * vnoise(v, f * 3.1, seed + 2)))[:, None]
        t = ss(low + 0.12, low - 0.18, v[:, 1] + 0.1 * (vnoise(v, 13, 9) - 0.5)) * 0.3
        return c * (1 - t[:, None]) + hexc(dust) * a.max() * t[:, None]
    return g


def path_frames(P, ref=(0, 0, 1)):
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    r = V(ref, float); z = r - d * (d @ r)[:, None]; z /= np.maximum(np.linalg.norm(z, axis=1, keepdims=True), 1e-6)
    return np.cross(z, d), z, d


def pipe(ch, pts, rad, col, bind, seg=6, n=None, flat=1.0, ref=(0, 0, 1), caps=(True, True), bump=None, **kw):
    """smooth tube. rad: numbers or (side, front) pairs along the path"""
    n = n or len(pts)
    P = curve(pts, n); r = np.array([x if hasattr(x, "__len__") else (x, x * flat) for x in rad], float)
    u = np.linspace(0, 1, n); R = np.stack([np.interp(u, np.linspace(0, 1, len(r)), r[:, i]) for i in (0, 1)], 1)
    x, z, d = path_frames(P, ref)
    T = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    k = np.ones((n, seg)) if bump is None else 1 + bump(T[None], u[:, None])
    G = P[:, None] + x[:, None] * (np.sin(T)[None] * R[:, :1] * k)[..., None] + z[:, None] * (np.cos(T)[None] * R[:, 1:] * k)[..., None]
    kw.setdefault("wear", 0.0)
    return sheet(ch, G, col, bind, closed=True, caps=caps, **kw)


# ------------------------------------------------------------------ head
def trace(f, o, d, far=0.3, n=60):
    t = np.full(len(d), far)
    for _ in range(n): t = np.maximum(t - f(o + d * t[:, None]) * 0.85, 0)
    return o + d * t[:, None]


class Face: pass


def face(ch, skin, s=1.2, w=1.0, jaw=1.0, chin=1.0, cheek=1.0, brow=1.0, nose=1.0, nlen=1.0, hump=0.0, lids=(0.0108, 0.0074), tilt=0.0, eye=0.0215, iris="#6b4a26", lips="#9c4a40", full=1.0,
         mw=0.0275, smile=0.0, smirk=0.0, age=0.0, tired=0.0, hair=None, hairline=0.062, stubble=None, soot=0.0, gaze=(0, 0), brows=None, bshape=(0.0, 0.0, 0.0), bthick=1.0, blush=1.0, fine=0.61, bags=0.0, ears=True, lash="#1c120e", narrow=0.0, lift=1.0,
         proj=1.0, wing=1.0, tip=1.0, tipup=0.0, bridge=1.0, bend=0.0, square=0.0, drop=0.0, ew=1.0, uneven=0.0, sunk=1.0, freckles=0.0, scars=(), lashw=1.0):
    """A head laid out by hand: rings of points round the eyes and lips, a finer mesh at the nose, a coarser one behind.
    Sits where head() puts it. Lengths are in head units (s = 1).
    The nose: proj how far it stands out, wing its width at the nostrils, tip, tipup, bridge and bend. The jaw: square puts corners on it, drop makes the chin longer. ew widens the eyes, uneven lifts one brow over the other."""
    c = ch.J[4] + V([0, 0.105 * s, 0.022 * s])
    F = Face(); F.c, F.s = c, s
    ab = lambda p: np.abs(p * V([1, 0, 0])) + p * V([0, 1, 1])
    EX, EY, EZ = 0.0338 * (0.5 + 0.5 * w), 0.006, 0.0635; EA = 0.0192 * ew
    e0 = V([EX, EY, EZ])
    ny = -0.027 - 0.006 * (nlen - 1) * 4
    body = U(ell((0, 0.03, -0.012), (0.083 * w, 0.092, 0.098)), ell((0, -0.03, 0.02), (0.063 * w, 0.078, 0.066)), k=0.05)
    body = U(body, cone((0.050 * jaw, -0.055, 0.004), (0.014 * chin, -0.098 - drop, 0.06), 0.021, 0.017), k=0.03)
    if square: body = U(body, ell((0.0535 * jaw, -0.064 - drop * 0.5, 0.012), V([0.016, 0.019, 0.022]) * (0.7 + 0.45 * square)), k=0.022)
    body = U(body, ell((0, -0.1 - drop, 0.066), (0.019 * chin, 0.0155, 0.0155)), k=0.02)
    body = U(body, ell((0.044 * w, -0.021, 0.054), V([0.022, 0.018, 0.019]) * cheek, (0, 30, 0)), k=0.03)
    body = U(body, cone((0.013, 0.031, 0.0835), (0.054 * w, 0.033, 0.063), 0.0105 * brow, 0.010), k=0.02)
    body = U(body, ell((0, -0.063, 0.0645), (0.029, 0.025, 0.0225)), k=0.026)
    body = sub(body, ell((0.036, 0.004, 0.1), (0.0245, 0.0155, 0.0205), (0, 14, 0)), k=0.02)
    body = sub(body, ell((0.056 * w, -0.066, 0.078), V([0.02, 0.028, 0.017 + 0.005 * narrow]) * (0.55 + 0.45 * sunk)), k=0.034)
    body = U(body, cone((0.0022 * bridge, 0.026, 0.0835), (0.003 * bridge, ny + 0.007, 0.0985 + 0.0045 * proj), 0.0068 * nose * bridge, 0.0082 * nose), k=0.012)
    if hump: body = U(body, ell((0, 0.004, 0.0945 + 0.002 * proj), (0.0072 * bridge, 0.013, 0.006 + 0.004 * hump)), k=0.01)
    body = U(body, ell((0, ny + tipup, 0.1010 + 0.0050 * proj), V([0.0112, 0.0092, 0.0095]) * nose * tip), k=0.008)
    body = U(body, ell((0.0122 * nose * wing, ny - 0.003 + tipup * 0.4, 0.0945 + 0.002 * proj), V([0.0076 * (0.6 + 0.4 * wing), 0.0074, 0.0108]) * nose), k=0.0055)
    body = U(body, ell(e0, eye * 1.085), k=0.007)
    def f(p):
        if bend: p = p + V([1.0, 0, 0]) * (bend * gauss(p[:, 1], ny + 0.012, 0.018) * ss(0.075, 0.095, p[:, 2]))[:, None]
        return body(ab(p))
    org = V([0, -0.012, 0.0])
    ct, st = math.cos(tilt), math.sin(tilt)
    my = -0.0625

    def lidxy(t, g):
        """loop round the left eye, g meters out from the opening"""
        x = (EA + g) * np.cos(t); up = np.sin(t) > 0
        y = np.where(up, (lids[0] + g * 1.05) * np.abs(np.sin(t)) ** 0.85, -(lids[1] + g * 0.9) * np.abs(np.sin(t)) ** 0.95)
        y = y + np.where(up, 0.0014 * np.cos(t + 0.5), 0)
        return np.stack([EX + x * ct - y * st, EY - 0.0005 + x * st + y * ct], 1)

    def mline(x):
        q = x / mw
        return my + smile * 0.006 * q * q + smirk * 0.005 * q * np.abs(q) + 0.0008 * np.cos(q * 6.3)

    def lid_g(x, y):
        """distance out from the lid opening, up positive only"""
        dx, dy = np.abs(x) - EX, y - EY + 0.0005
        a, b = dx * ct + dy * st, -dx * st + dy * ct
        h = np.where(b > 0, lids[0], lids[1]); r = np.sqrt((a / EA) ** 2 + (b / h) ** 2) + 1e-6
        return (1 - 1 / r) * np.sqrt(a * a + b * b), b, a

    def relief(p):
        x, y, z = p.T; fr = ss(0.03, 0.05, z); d = np.zeros(len(p))
        g, b, a = lid_g(x, y)
        d -= 0.0021 * gauss(g, 0.0088, 0.0021) * ss(0.001, 0.005, b) * fr                       # fold over the lid
        d -= (0.0006 + 0.0016 * bags) * gauss(g, 0.0092, 0.002) * ss(-0.002, -0.006, b) * fr
        d += 0.0016 * bags * gauss(g, 0.0055, 0.0028) * ss(-0.002, -0.006, b) * fr
        m = mline(x); q = np.clip(1 - (x / (mw * 1.05)) ** 2, 0, 1); yy = y - m
        d -= 0.0034 * gauss(yy, 0, 0.0016) * ss(1.2, 0.8, np.abs(x) / mw) * fr
        d += (0.0022 * gauss(yy, 0.0042, 0.0032) + 0.0034 * gauss(yy, -0.0055, 0.0042)) * q * full * fr
        d -= 0.0016 * gauss(yy, -0.0145, 0.0038) * q * fr                                      # under the lower lip
        d -= 0.0012 * gauss(x, 0, 0.0028) * gauss(y, my + 0.017, 0.007) * fr                   # philtrum
        d -= 0.0010 * gauss(np.abs(x), mw * 1.12, 0.0055) * gauss(yy, 0.0005 + 0.004 * smile, 0.005) * fr   # corners
        t = np.clip((-0.026 - y) / 0.04, 0, 1); lx = 0.021 + 0.019 * t ** 0.8                  # cheek fold
        d -= (0.0004 + 0.0021 * age + 0.0008 * max(smile, 0)) * gauss(np.abs(x), lx, 0.0035) * ss(-0.024, -0.034, y) * ss(-0.074, -0.06, y) * fr
        if age:
            for k in (0.052, 0.062, 0.071): d -= 0.0012 * age * gauss(y + 0.05 * np.abs(x) ** 1.5, k, 0.0026) * ss(0.05, 0.03, np.abs(x)) * fr
            for k in (-0.4, 0.0, 0.4): d -= 0.0014 * age * gauss(b - k * (a - 0.02), 0.0, 0.0017) * ss(0.022, 0.026, a) * ss(0.044, 0.034, a) * fr
            d -= 0.0014 * age * gauss(np.abs(x), 0.0055, 0.0018) * gauss(y, 0.034, 0.008) * fr
        d -= 0.0052 * gauss(np.abs(x), 0.0082 * nose * wing, 0.0034 * nose * wing) * gauss(y, ny - 0.0088 + tipup * 0.6, 0.0026) * ss(0.078, 0.088, z)      # nostrils
        d -= 0.0011 * gauss(np.abs(x), 0.0212 * nose * wing, 0.0026) * gauss(y, ny - 0.001, 0.008) * fr
        return d

    # points: rings first, then fill
    pts, uv, loops = [], [], []

    def proj(p):
        q = p - org; q = q / np.linalg.norm(q, axis=1, keepdims=True)
        th = np.arccos(np.clip(q[:, 2], -1, 1)); r = np.maximum(np.hypot(q[:, 0], q[:, 1]), 1e-9)
        return np.stack([q[:, 0] / r * th, q[:, 1] / r * th], 1)

    def front(xy):
        xy = np.asarray(xy, float)
        return trace(f, np.column_stack([xy, np.zeros(len(xy))]), np.tile([0, 0, 1.0], (len(xy), 1)))
    n0 = 0

    def put(p, u, loop=None):
        nonlocal n0
        i = np.arange(n0, n0 + len(p)); n0 += len(p); pts.append(p); uv.append(u)
        if loop is not None: loops.extend([(int(i[k]), int(i[k + 1])) for k in range(len(i) - 1)] + ([(int(i[-1]), int(i[0]))] if loop else []))
        return i
    T = np.linspace(0, 2 * math.pi, 16, endpoint=False)
    holes = []
    for sg in (1, -1):
        fl = V([sg, 1.0]); e = e0 * V([sg, 1, 1])
        xy = lidxy(T, 0); p = front(xy * fl); u = proj(p); m = u.mean(0)
        q = lidxy(T, -0.0012) * fl; dz = np.sqrt(np.maximum((eye * 0.985) ** 2 - ((q - e[:2]) ** 2).sum(1), 1e-8))
        ui = m + (u - m) * 0.86
        put(np.column_stack([q, e[2] + dz]), ui, True); holes.append(ui)
        put(p, u, True)
        for g in (0.0022, 0.0055, 0.0088, 0.0125):
            p = front(lidxy(T, g) * fl); put(p, proj(p), True)
    xs = np.linspace(-1, 1, 13); xs = np.sign(xs) * np.abs(xs) ** 0.85 * mw
    qz = np.clip(1 - (xs / mw) ** 2, 0, 1)
    bow = 0.0072 * full * qz ** 0.75 * (1 - 0.18 * gauss(xs, 0, 0.004)); low = -0.0105 * full * qz ** 0.65
    for k in (0, 0.5, 1.0): 
        xy = np.column_stack([xs, mline(xs) + bow * k]); sl = slice(None) if k == 0 else slice(1, -1); p = front(xy[sl]); put(p, proj(p), False)
        if k:
            xy = np.column_stack([xs, mline(xs) + low * k]); p = front(xy[sl]); put(p, proj(p), False)
    a = np.linspace(0, 2 * math.pi, 26, endpoint=False)
    xy = np.column_stack([np.cos(a) * mw * 1.2, my + 0.004 * smile + np.sin(a) * 0.0165 * (0.6 + 0.4 * full)]); p = front(xy); put(p, proj(p), True)
    # fill
    P0 = np.concatenate(uv)

    def space(u):
        th = np.hypot(u[:, 0], u[:, 1])
        r = np.minimum(0.082, 0.05 + 0.3 * np.maximum(0, np.hypot(u[:, 0], (u[:, 1] + 0.12) / 1.25)) ** 1.6)
        r = np.where(np.hypot(u[:, 0] / 0.27, (u[:, 1] + 0.14) / 0.24) < 1, 0.044, r)
        r = np.where(th > 1.25, 0.082 + (th - 1.25) * 0.4, r)
        return r / fine
    cand = []
    for st_ in (0.03, 0.05, 0.09, 0.16):
        g = np.arange(0, 2.7, st_)
        X, Y = np.meshgrid(g, np.concatenate([-g[:0:-1], g])); X = X + (np.round(Y / st_).astype(int) % 2) * st_ / 2 * (X > 0)
        cand.append(np.column_stack([X.ravel(), Y.ravel()]))
    cand = np.concatenate(cand); cand = cand[np.hypot(*cand.T) < 2.62]
    sp = space(cand)
    order = np.argsort(np.hypot(cand[:, 0], cand[:, 1] + 0.14)); half = []
    have = np.array(P0)
    for i in order:
        x, y = cand[i]
        if 0 < x < sp[i] * 0.45: continue
        if ((have - cand[i]) ** 2).sum(1).min() < sp[i] ** 2 * 0.72: continue
        half.append((x, y)); add_ = [[x, y]] + ([[-x, y]] if x > 0 else []); have = np.vstack([have, add_])
    a = np.linspace(0, 2 * math.pi, 18, endpoint=False)
    fill = np.vstack([have[len(P0):], np.column_stack([np.sin(a), np.cos(a)]) * 2.75])
    th = np.hypot(*fill.T); q = np.stack([np.sinc(th / math.pi) * fill[:, 0], np.sinc(th / math.pi) * fill[:, 1], np.cos(th)], 1)
    put(trace(f, np.tile(org, (len(q), 1)), q), fill)
    P_, U_ = np.concatenate(pts), np.concatenate(uv)
    from mathutils.geometry import delaunay_2d_cdt
    vo, _, fo, ov, _, _ = delaunay_2d_cdt([Vector(x) for x in U_], loops, [], 0, 1e-7)
    mp = [o[0] if o else -1 for o in ov]
    for i, o in enumerate(ov):   # rings that cross: keep the crossing as a point of its own
        if not o:
            u = np.array([vo[i][:]]); h_ = float(np.hypot(*u[0])); q = V([[np.sinc(h_ / math.pi) * u[0, 0], np.sinc(h_ / math.pi) * u[0, 1], math.cos(h_)]])
            mp[i] = len(P_); P_ = np.vstack([P_, trace(f, org[None], q)]); U_ = np.vstack([U_, u])
    tri = np.array([[mp[i] for i in t] for t in fo]); tri = tri[(tri >= 0).all(1)]

    def inside(c_, poly):
        x, y = c_.T; r = np.zeros(len(c_), bool); j = len(poly) - 1
        for i in range(len(poly)):
            (xi, yi), (xj, yj) = poly[i], poly[j]
            r ^= ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi); j = i
        return r
    cen = U_[tri].mean(1)
    for h in holes: tri = tri[~inside(cen, h)]; cen = U_[tri].mean(1)
    # the fine relief, pushed in and out of the smooth form
    v = P_.copy()
    gr = lambda p: np.stack([f(p + d) - f(p - d) for d in np.eye(3) * 0.002], 1)
    nn = gr(v); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    lid0 = np.zeros(len(v), bool)
    for k in (0, 1): b = k * len(T) * 6; lid0[b:b + len(T)] = True
    ra = v - org; ra /= np.linalg.norm(ra, axis=1, keepdims=True); v = v + (nn * 0.35 + ra * 0.65) * (relief(v) * ~lid0)[:, None]
    outer = np.arange(n0 - 18, n0); back = len(v); v = np.vstack([v, trace(f, org[None], V([[0, 0, -1.0]]))])
    tri = np.vstack([tri, [(outer[i], back, outer[(i + 1) % 18]) for i in range(18)]])
    fn = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]); bad = (fn * (v[tri].mean(1) - org)).sum(1) < 0
    tri[bad] = tri[bad][:, ::-1]
    lid0 = np.append(lid0, False)
    # paint
    x, y, z = v.T; ax = np.abs(x); fr = ss(0.02, 0.045, z); sk = hexc(skin)
    col = np.tile(sk, (len(v), 1)) * (0.97 + 0.06 * vnoise(v, 30, 7))[:, None]
    red = (0.12 * gauss(ax, 0.046, 0.02) * gauss(y, -0.022, 0.018) + 0.09 * gauss(ax, 0, 0.014) * gauss(y, ny, 0.013) + 0.06 * gauss(y, -0.1, 0.014) * gauss(ax, 0, 0.02)) * fr * blush
    col *= 1 - red[:, None] * V([0.1, 1, 0.95])
    g, b, a = lid_g(x, y)
    so = (0.13 + 0.18 * tired) * gauss(g, 0.007, 0.008) * fr * np.where(b > 0, 1, 0.75 + tired)
    col *= 1 - so[:, None] * V([0.75, 1.0, 0.85])
    col *= (1 + 0.07 * gauss(ax, 0.044, 0.014) * gauss(y, -0.008, 0.01) + 0.08 * gauss(ax, 0, 0.006) * gauss(y, -0.004, 0.03) * fr + 0.05 * gauss(y, 0.05, 0.02) * gauss(ax, 0, 0.04))[:, None]
    ln = -relief(v); col *= np.clip(1 - 95 * np.clip(ln, 0, 0.004), 0.55, 1)[:, None]
    col *= (1 - 0.05 * gauss(y, ny - 0.0125, 0.004) * gauss(ax, 0, 0.011) * fr)[:, None]
    no = gauss(ax, 0.0082 * nose * wing, 0.004 * nose * wing) * gauss(y, ny - 0.0092 + tipup * 0.6, 0.0032) * ss(0.076, 0.088, z); col *= 1 - 0.6 * no[:, None]
    yy = y - mline(x); q = np.clip(1 - (x / mw) ** 2, 0, 1)
    up, lo = 0.0078 * full * q ** 0.75, 0.0112 * full * q ** 0.65
    lm = np.where(yy > 0, ss(1.25, 0.85, yy / np.maximum(up, 1e-4)), ss(1.2, 0.85, -yy / np.maximum(lo, 1e-4))) * (ax < mw) * fr * (q > 0.02)
    lc = hexc(lips) * np.where(yy > 0, 0.86, 1.08)[:, None] * (1 + 0.16 * gauss(yy, -0.0055 * full, 0.0022) * gauss(ax, 0.004, 0.009))[:, None]
    col = col * (1 - 0.88 * lm[:, None]) + lc * 0.88 * lm[:, None]
    ml = gauss(yy, 0, 0.0013) * ss(1.1, 0.96, ax / mw) * fr; col = col * (1 - 0.82 * ml[:, None]) + hexc("#2a100e") * 0.82 * ml[:, None]
    if freckles:
        t = freckles * ss(0.5, 0.72, vnoise(v, 150, 4)) * (gauss(ax, 0.034, 0.024) * gauss(y, -0.02, 0.014) + gauss(ax, 0, 0.012) * gauss(y, -0.012, 0.012)) * fr; col = col * (1 - 0.45 * t[:, None] * V([0.55, 0.9, 1.0]))
    if stubble:
        t = ss(-0.03, -0.05, y + 0.25 * np.maximum(0, ax - 0.03)) * ss(-0.03, 0.02, z) * (1 - lm) * 0.32; col = col * (1 - t[:, None]) + hexc(stubble) * t[:, None]
    if soot:
        t = soot * np.clip(ss(0.5, 0.75, vnoise(v * V([1, 1.6, 1]), 26, 5)) * gauss(ax, 0.05, 0.03) * gauss(y, -0.03, 0.03) + 0.7 * gauss(y - 0.35 * x, 0.045, 0.014) * ss(0.45, 0.7, vnoise(v, 40, 8)), 0, 0.75) * fr
        col = col * (1 - t[:, None]) + hexc("#3a2a22") * t[:, None]
    if hair:
        t = ss(-0.004, 0.004, y - hairline + np.maximum(0, 0.06 - z) * 0.95 - np.maximum(0, ax - 0.045) * 0.25); col = col * (1 - t[:, None]) + hexc(hair) * (0.75 + 0.3 * vnoise(v, 50, 3))[:, None] * t[:, None]
    col = np.clip(col * lift, 0, 1); n_ = len(T)
    for k in (0, 1):
        b0 = k * n_ * 6; upl = np.sin(T) > -0.02
        col[b0:b0 + n_] = np.where(upl[:, None], hexc(lash), sk * V([0.72, 0.45, 0.42]))
        col[b0 + n_:b0 + 2 * n_] *= np.where(upl, 0.42, 0.8)[:, None]
    W = lambda p: c + np.asarray(p, float) * s
    ch.add(W(v), tri, lambda _: col, "head", rough=lambda _: 0.62 - 0.1 * lm - 0.08 * gauss(ax, 0, 0.012) * fr, emis=0.055, crease=180, kind="skin")
    F.P = lambda x, y, z: W(V([x, y, z])); F.W = W
    F.at = lambda x, y, up=0.0: W(front([[x, y]])[0] + V([0, 0, up]))
    F.on = lambda dx, dy, dz, up=0.0: W((lambda d: trace(f, org[None], d[None])[0] + d * up)(V([dx, dy, dz], float) / np.linalg.norm([dx, dy, dz])))
    # eyes
    for sg in (1, -1):
        R = [0.001, 0.215, 0.225, 0.455, 0.47, 0.53, 0.56, 1.3]; n = 11; S = hexc("#f1e9dc"); I = hexc(iris)
        A = np.linspace(0, 2 * math.pi, n, endpoint=False); gx, gy = gaze; M = rotm(-gy * 57.3, gx * 57.3, 0)
        G = np.array([[M @ V([math.sin(r) * math.sin(q), math.sin(r) * math.cos(q), math.cos(r) + (0.035 if r < 0.5 else 0)]) * eye + e0 * V([sg, 1, 1]) for q in A] for r in R])
        cc = np.array([[hexc("#0d0908") if r < 0.22 else (I * (0.72 if r < 0.3 else 1.18) * (1 - 0.42 * math.cos(q)) if r < 0.471 else I * 0.28 if r < 0.531 else S * (1 - 0.32 * max(0, math.cos(q)) - 0.1 * (r > 0.8))) for q in A] for r in R])
        sheet(ch, W(G.reshape(-1, 3)).reshape(G.shape), np.clip(cc, 0, 1), "head", closed=True, wear=0, ref=W(e0 * V([sg, 1, 1])), rough=0.12, crease=180)
        for (ox, oy, r) in ((-0.25, 0.17, 0.1),):
            d = V([ox + gx * 0.6, oy + gy * 0.6, 0]); d[2] = math.sqrt(1 - d[0] ** 2 - d[1] ** 2); p = W(e0 * V([sg, 1, 1]) + d * eye * 1.045)
            X = V([1, 0, -d[0]]); Y = np.cross(d, X); q = np.linspace(0, 2 * math.pi, 7, endpoint=False)
            vv = np.vstack([p + d * 0.0006, p + (np.sin(q)[:, None] * X + np.cos(q)[:, None] * Y) * r * eye * s]); ff = [(0, 1 + (i + 1) % 7, 1 + i) for i in range(7)]
            nrm = np.cross(vv[ff[0][1]] - vv[0], vv[ff[0][2]] - vv[0]); ff = ff if nrm @ d > 0 else [t[::-1] for t in ff]
            ch.add(vv, ff, "#fffaf0" if r > 0.08 else "#c9c4bb", "head", rough=0.2, emis=0.9 if r > 0.08 else 0.35, crease=180)
        # upper lashes: a thin dark line with a wing at the outer corner
        t = np.linspace(0.12, math.pi - 0.25, 9); xy = lidxy(t, 0.0006) * V([sg, 1.0]); p = front(xy) + V([0, 0, 0.0003]); p[0] += V([sg * 0.0022, 0.001, -0.0012])
        pipe(ch, W(p), [0.0005 * s] + [0.0015 * s * lashw] * 5 + [0.0007 * s * lashw], lash, "head", seg=3, n=9, kind="hair", rough=0.6)
    if brows:
        ib, mb, ob = bshape
        for sg in (1, -1):
            up_ = uneven * (1 if sg > 0 else -0.35); K = [(0.011, 0.0265 + ib + up_ * 0.3), (0.024, 0.0325 + mb + up_), (0.040, 0.0345 + mb * 0.8 + ob * 0.3 + up_), (0.0555, 0.0275 + ob + up_ * 0.6)]
            B_ = curve([[sg * a_, b_] for a_, b_ in K], 13)
            for i in range(3):
                a0, a1 = B_[max(0, i * 4 - (i > 0))], B_[min(12, i * 4 + 6)]; off = V([0, -0.0014 + 0.0016 * (i % 2)]); md = (a0 + a1) / 2 + V([0, 0.0010])
                q = front([a0 + off, md + off * 0.4, a1 + V([0, 0.0006])]) + V([0, 0, 0.0007]); th = bthick * (1.0 - 0.18 * i)
                lock(ch, W(q), 0.0044 * s * th, 0.0026 * s, brows, "head", n=4, seg=4, k=0.9 + 0.12 * (i % 2), tip=0.1, root=0.55)
    for q in scars:     # a pale line where a cut has healed: points on the face, right side negative
        p = front(curve(q, 6)) + V([0, 0, 0.0002]); pipe(ch, W(p), [0.0004 * s, 0.0014 * s, 0.0016 * s, 0.0012 * s, 0.0004 * s], np.clip(sk * V([1.12, 1.0, 0.98]) * lift + 0.05, 0, 1), "head", seg=3, n=6, kind="skin", rough=0.5, caps=(False, False))
    if ears:
        for sg in (1, -1):
            o = V([sg * 0.0815 * w, -0.004, -0.008]); R_ = (0, sg * 24, sg * -6)
            er = U(ell(o, (0.0082, 0.0245, 0.0165), R_), cone(o + V([sg * 0.005, 0.018, 0.006]), o + V([sg * 0.012, 0.02, -0.008]), 0.0042, 0.005), cone(o + V([sg * 0.012, 0.02, -0.008]), o + V([sg * 0.013, -0.004, -0.015]), 0.005, 0.0045), cone(o + V([sg * 0.013, -0.004, -0.015]), o + V([sg * 0.004, -0.024, 0.002]), 0.0045, 0.006), k=0.005)
            er = sub(er, ell(o + V([sg * 0.0125, 0.002, 0.0]), (0.0052, 0.0125, 0.007), R_), k=0.004)
            vv, q = nets(er, 0.0034); vv, t = reduce_mesh(vv, q, 108, 2); hol = np.exp(-(((vv - o - V([sg * 0.006, 0.0, 0.0])) / V([0.005, 0.014, 0.008])) ** 2).sum(1))
            cc = sk * (1 - 0.45 * hol)[:, None] * V([1.02, 0.9, 0.88]); ch.add(W(vv), t, lambda _: cc, "head", rough=0.6, crease=120, kind="skin")
    # neck
    a, bb = W(V([0, -0.055, -0.006])), ch.J[3] + V([0, -0.045, -0.004])
    pipe(ch, [a, (a + bb) / 2 + V([0, 0, -0.002]), bb], [(0.050 * s, 0.050 * s), (0.044 * s, 0.045 * s), (0.056 * s, 0.05 * s)], lambda v: np.tile(sk * 0.93, (len(v), 1)), (3, 4), seg=12, n=3, kind="skin", rough=0.62, caps=(False, False), crease=180)
    F.front, F.hc, F.eyeR = front, c, eye
    return F


# ------------------------------------------------------------------ hair
def lock(ch, pts, w, th, col, bind="head", n=6, seg=4, out=None, tip=0.12, root=0.7, k=1.0):
    """one lock of hair: flat, with a ridge, thick in the middle and drawn out to a point. out: a point it should face away from"""
    P = curve(pts, n); ref = (P[n // 2] - V(out, float)) if out is not None else V([0, 0, 1.0]); ref = ref / np.linalg.norm(ref)
    u = np.linspace(0, 1, n); pr = np.interp(u, [0, 0.3, 0.65, 1], [root, 1, 0.92, tip]); a = hexc(col) * k
    x, z, d = path_frames(P, ref); T = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    G = P[:, None] + x[:, None] * (np.sin(T)[None] * w * pr[:, None])[..., None] + z[:, None] * (np.cos(T)[None] * th * pr[:, None])[..., None]
    sh = (0.78 + 0.3 * np.cos(T))[None] * np.interp(u, [0, 0.35, 0.6, 1], [0.72, 1.12, 1.0, 0.86])[:, None]
    sh = sh * (1 + 0.1 * np.sin(np.arange(seg) * 2.4 + len(ch.parts)))[None]
    return sheet(ch, G, np.clip(a * sh[..., None], 0, 1), bind, closed=True, wear=0, caps=(False, True), crease=100, kind="hair", rough=0.55)


# ------------------------------------------------------------------ hands
GRIP_AT = (0.062, 0.006)     # the middle of a grip in hands(), before the palm is set: along the hand from the wrist, and out of the palm. Times the hand's size
GRIP_DEEP = 0.028     # m from the line of the forearm to the middle of what any hand holds. DEEP in src/render/holds.ts is the same number


def hands(ch, side, col, s=1.0, glove=True, trim=None, hold=None, nails=None):
    """a hand closed round a grip 3 to 4 cm thick that runs across the palm at GRIP_AT, from the little finger up past the thumb. hold: 1 shut, 0 slack. Returns P(along, toward the thumb, out of the palm)"""
    s = s * (0.45 + 0.55 * getattr(ch, "slim", 1.0)); o = 7 if side > 0 else 10; hold = (1.0 if side < 0 else 0.72) if hold is None else hold
    w, e = ch.J[o], ch.J[o - 1]
    d = (w - e) / np.linalg.norm(w - e)
    f = V([0, 0, 1.0]) - d * d[2]; f /= np.linalg.norm(f)
    inn = np.cross(d, f)
    if inn[0] * side > 0: inn = -inn
    sh = GRIP_DEEP / s - GRIP_AT[1]; P = lambda a, b, c_: w + (d * a + f * b + inn * (c_ + sh * ss(-0.005, 0.042, a))) * s     # big hands and small ones hold a thing in the same place
    base = hexc(col); kind = "leather" if glove else "skin"
    dark = base * V([0.7, 0.66, 0.64]); M = np.stack([d, f, inn], 1)

    def paint(v):
        q = (v - w) @ M / s; q[:, 2] -= sh * ss(-0.005, 0.042, q[:, 0])
        c = base * (0.95 + 0.1 * vnoise(v, 40, 3))[:, None]
        kn = gauss(q[:, 0], 0.082, 0.009) * ss(-0.016, -0.028, q[:, 2]); c = c * (1 + 0.2 * kn)[:, None]
        web = ss(0.066, 0.08, q[:, 0]) * ss(-0.02, -0.03, q[:, 2]) * (0.5 - 0.5 * np.cos((q[:, 1] - 0.0002) / 0.0208 * 2 * math.pi)); c = c * (1 - 0.2 * web)[:, None]      # between the knuckles
        return c * (1 - 0.2 * np.exp(-(np.hypot(q[:, 0] - GRIP_AT[0], q[:, 2] - GRIP_AT[1]) / 0.022) ** 2))[:, None] * (1.0 if glove else V([1.05, 0.98, 0.95]))
    # palm: rings from the wrist to the knuckles, leaning back so that the grip has room. along, out of the palm, half width, half thickness
    rows = [(-0.02, 0.0, 0.0275, 0.0245), (0.014, -0.004, 0.034, 0.021), (0.038, -0.0135, 0.0425, 0.017), (0.062, -0.0225, 0.0445, 0.0145), (0.080, -0.0235, 0.0425, 0.0135), (0.092, -0.0175, 0.036, 0.008)]
    T = np.linspace(0, 2 * math.pi, 10, endpoint=False); G = []
    for a, c0, rb, rc in rows:
        sg = np.sign(np.cos(T)) * np.abs(np.cos(T)) ** 0.8; k = 0.0035 * (a > 0.05) * np.cos((sg * rb) / 0.021 * 2 * math.pi + 3.1) * (np.sin(T) < 0)
        G.append([P(a + (0.004 * (1 - q * q) - 0.006 * max(0, -q)) * (a > 0.05), q * rb, c0 + (rc + kk) * r_) for q, r_, kk in zip(sg, np.sin(T), k)])
    sheet(ch, G, paint, o, closed=True, caps=(True, True), ref=None, wear=0.6, kind=kind, rough=0.72, crease=80); ch.parts[-1]["keep"] = True
    big_ = 0.03 * max(0, 1 - 1.12 / s)      # a big hand closes further round the same grip
    # fingers: closed and slack, and between them by hold
    SHUT = V([(0.070, -0.0215), (0.0920, -0.0150), (0.0960, 0.0055), (0.0815, 0.0225), (0.0560, 0.0255)]); OPEN = V([(0.070, -0.0215), (0.0985, -0.0165), (0.1130, 0.0005), (0.1130, 0.0215), (0.0985, 0.0335)])
    for i in range(4):
        b = 0.0322 - i * 0.0214; L = (0.95, 1.05, 1.0, 0.86)[i]; h_ = float(np.clip(hold - 0.16 * (i == 0) + 0.06 * (i - 1.5) * (hold < 1), 0, 1)); r = (0.0113, 0.0118, 0.0112, 0.0099)[i]
        K = SHUT * h_ + OPEN * (1 - h_); K[2:, 1] -= big_; K = K[0] + (K - K[0]) * V([L, 0.5 + 0.5 * L]); bb = b * V([1, 1.03, 1.02, 0.97, 0.93]) + 0.0008 * (i - 1.5)
        q = [V([a, y, c_]) for (a, c_), y in zip(K, bb)]; q[0][0] -= abs(i - 1.2) * 0.003; q.insert(3, q[2] * 0.5 + q[3] * 0.5 + V([0.0022, 0, 0.0018]))
        rr = [r * 0.75, r * 1.12, r * 1.08, r * 0.97, r * 1.02, r * 0.55]; Q = [P(*x) for x in q]

        def fc(v, Q=Q):
            j = lambda n, wd: np.exp(-(np.linalg.norm(v - Q[n], axis=1) / (wd * s)) ** 2)
            c = paint(v) * (1 - 0.2 * j(0, 0.013) + 0.12 * j(2, 0.0125) + 0.08 * j(4, 0.011) - 0.1 * j(3, 0.008))[:, None]
            if nails: t = j(5, 0.0085)[:, None] * 0.6; c = c * (1 - t) + hexc(nails) * t
            return c
        pipe(ch, Q, [x * s for x in rr], fc, o, seg=5, ref=tuple(f), caps=(False, True), kind=kind, rough=0.68, crease=85)
    a0 = [V([0.004, 0.017, -0.004]), V([0.026, 0.035, 0.004]), V([0.047, 0.051, 0.013]), V([0.069, 0.0535, 0.0265]), V([0.089, 0.0450, 0.0345])]; a1 = [a0[0], a0[1], V([0.049, 0.054, 0.010]), V([0.073, 0.059, 0.019]), V([0.095, 0.055, 0.027])]
    Q = [P(*(a * hold + b * (1 - hold) - V([0, 0, big_ * (i > 1)]))) for i, (a, b) in enumerate(zip(a0, a1))]

    def tc(v):
        c = paint(v); j = np.exp(-(np.linalg.norm(v - Q[3], axis=1) / (0.012 * s)) ** 2); c = c * (1 + 0.1 * j)[:, None]
        if nails: t = np.exp(-(np.linalg.norm(v - Q[4], axis=1) / (0.0085 * s)) ** 2)[:, None] * 0.6; c = c * (1 - t) + hexc(nails) * t
        return c
    pipe(ch, Q, [0.0165 * s, 0.0180 * s, 0.0138 * s, 0.0132 * s, 0.0068 * s], tc, o, seg=6, ref=tuple(inn), caps=(False, True), kind=kind, rough=0.68, crease=85)
    if glove:
        t = hexc(trim) if trim else dark
        pipe(ch, [P(-0.03, 0, 0.002), P(-0.018, 0, 0.0015), P(-0.002, 0, -0.001)], [(0.03 * s, 0.032 * s), (0.0355 * s, 0.0375 * s), (0.029 * s, 0.0325 * s)], lambda v: np.tile(t, (len(v), 1)), o, seg=9, ref=tuple(f), caps=(False, False), kind="leather", crease=50)
    return P


# ------------------------------------------------------------------ clothes
def shell(ys, prof, T, rows, power=2.25, disp_=None):
    """grid round the body. prof: list of (y, rx, rz, z offset), smooth between. disp_(T, y, u) pushes the cloth out, in meters"""
    pr = np.array(sorted(prof, key=lambda p: -p[0]), float)
    u0 = np.concatenate([[0], np.cumsum(np.abs(np.diff(pr[:, 0])) + 0.25 * np.abs(np.diff(pr[:, 1])))]); u0 /= u0[-1]
    d = curve(pr, 8 * len(pr)); du = curve(u0[:, None], 8 * len(pr))[:, 0]
    if isinstance(rows, int): U_ = np.linspace(0, 1, rows)
    else: U_ = np.interp(-np.asarray(rows, float), -d[:, 0], du)
    Q = np.stack([np.interp(U_, du, d[:, i]) for i in range(4)], 1)
    T = T(U_) if callable(T) else np.asarray(T)[None]
    s_, c_ = np.sin(T), np.cos(T); s_ = np.sign(s_) * np.abs(s_) ** (2 / power); c_ = np.sign(c_) * np.abs(c_) ** (2 / power)
    D = np.zeros((len(Q), len(T))) if disp_ is None else disp_(T, Q[:, :1], U_[:, None])
    k = 1 + D / np.maximum(1e-3, (Q[:, 1:2] + Q[:, 2:3]) / 2)
    G = np.stack([s_ * Q[:, 1:2] * k, np.repeat(Q[:, :1], T.shape[1], 1), c_ * Q[:, 2:3] * k + Q[:, 3:4]], 2)
    return G


def ring_t(n, extra=(), gap=0.024):
    """angles round a body, with close pairs of columns where a seam or an edge runs"""
    T = np.linspace(-math.pi, math.pi, n, endpoint=False); step = 2 * math.pi / n
    for e in extra: T = T[np.abs(T - e) > step * 0.45]
    T = np.concatenate([T] + [[e - gap, e, e + gap] for e in extra]); return np.sort(T)


def trunk(ny, sy, sh, w, d, neck=0.068, slope=1.0):
    """the top of any coat, shirt or dress for shell(): out from the neck, down along the shoulder to the seam where the sleeve starts, and over the chest. sh: how far out the shoulder joint is"""
    return [(ny + 0.018, neck, neck * 0.96, 0.0), (ny + 0.001, neck * 1.24, neck * 1.08, -0.004), (sy + 0.050 * slope, sh * 0.70, d * 0.60, -0.010), (sy + 0.030 * slope, sh * 0.885, d * 0.76, -0.008), (sy - 0.012, sh * 0.985, d * 0.93, -0.003), (sy - 0.075, max(w, sh * 0.99), d * 1.04, 0.007)]


def pelvis(ch, r, d, top=0.02):
    """the seat of a pair of trousers, for the foot of a shell(): as wide as the thighs of width r that come out of it"""
    hy = ch.J[0][1]; w = abs(ch.J[11][0]) + 0.80 * r; return [(hy + top, w * 0.955, d * 0.98, 0.004), (hy - 0.032, w, d * 0.90, -0.006), (hy - 0.058, w * 0.88, d * 0.79, -0.011), (hy - 0.080, w * 0.60, d * 0.66, -0.014), (hy - 0.098, w * 0.30, d * 0.48, -0.014), (hy - 0.108, w * 0.08, d * 0.22, -0.014)]


def laid(ch, G, T, rows, col, bind="torso", lift=0.007, thick=0.006, n=5, edge=None, er=0.0028, roll=0.0, m=None, both=True, **kw):
    """a flat piece of cloth laid on a shell: lapels, facings, plackets, panels. rows: (height, inner angle, outer angle, how much lower its outer edge hangs). edge: the color of a cord along its outer edge and its two ends"""
    q = curve([(*r, 0.0) if len(r) < 4 else r for r in rows], m) if m else np.array([(*r, 0.0) if len(r) < 4 else r for r in rows], float); U_ = np.linspace(0, 1, n)
    R = np.array([[on_grid(G, T, None, t0 + (t1 - t0) * u, y - dy * u, lift + roll * math.sin(math.pi * u))[0] for u in U_] for y, t0, t1, dy in q])
    kw.setdefault("kind", "cloth"); kw.setdefault("wear", 0.0); kw.setdefault("crease", 60); sheet(ch, R, col, bind, thick=thick, inner=0.5, back=(0, len(q) // 2, -1), ref=[0, float(q[:, 0].mean()), 0], **kw)
    if edge: pipe(ch, R[:, -1] + 0, [er, er], edge, bind, seg=5, n=len(R), caps=(True, True), kind=kw.get("ek", "cloth"), rough=0.5, crease=120)
    return R


def piped(ch, G, T, tys, r, col, bind="torso", lift=0.003, n=None, **kw):
    """a cord sewn along a shell through (angle, height) points"""
    P = [on_grid(G, T, None, t, y, lift)[0] for t, y in tys]; kw.setdefault("kind", "cloth"); kw.setdefault("rough", 0.6)
    pipe(ch, P, [r, r], col, bind, seg=5, n=n or len(P), crease=120, **kw)


def mantle(ch, o, prof, hem, col, edge, n=29, rows=8, power=2.2, fold=0.010, gap=0.42, inner="#2c3322", thick=0.009, band=0.026, kind="cloth", rough=0.95, piping=None, wear=0.8):
    """a short cape that lies on the shoulders and goes with the arms. prof: (depth below the neck, half width, half depth, z). hem(t): how far down it reaches at the angle t from the front"""
    ny, sx, sy = ch.J[3][1], ch.J[5][0], ch.J[5][1]; T = np.linspace(gap, 2 * math.pi - gap, n); pr = curve(sorted(prof), 60); G = []; H = np.array([hem(t if t < math.pi else t - 2 * math.pi) for t in T]); d0 = pr[0, 0]
    U_ = list(np.linspace(0, 1, rows)[:-1] * 0.97) ; U_ = [u for u in U_ if u < 1 - 1.4 * band / H.max()] + [None, -1, -2, -3]
    for u in U_:
        d = d0 + (H - d0) * u if u is not None and u >= 0 else H - {None: band + 0.004, -1: band, -2: 0.004, -3: 0.0}[u]; k = [np.interp(d, pr[:, 0], pr[:, i]) for i in (1, 2, 3)]; f = np.clip((d - 0.05) / 0.2, 0, 1); q = 1 + fold * f * np.sin(7 * T + 0.6) / 0.2
        s_, c_ = np.sin(T), np.cos(T); s_ = np.sign(s_) * np.abs(s_) ** (2 / power); c_ = np.sign(c_) * np.abs(c_) ** (2 / power); G.append(np.stack([s_ * k[0] * q, ny - d, c_ * k[1] * q + k[2]], 1))
    G = np.array(G); C = np.asarray(col(G.reshape(-1, 3)) if callable(col) else np.tile(hexc(col), (G.shape[0] * n, 1))).reshape(G.shape).copy(); C[-3:] = hexc(edge); C[-4] *= 0.8; G[-3:-1] += gnormals(G, False)[-3:-1] * (0.0025 if (gnormals(G, False)[3, n // 2] @ V([0, 0, -1.0])) > 0 else -0.0025)
    def w(v):
        W = ch.w_torso(v, arms=False); x = np.abs(v[:, 0]); k = 0.86 * ss(sx * 0.62, sx + 0.035, x)
        W = W * (1 - k)[:, None]; W[:, 5] += k * (v[:, 0] > 0); W[:, 8] += k * (v[:, 0] <= 0); return W
    sheet(ch, G, np.clip(C, 0, 1), w, thick=thick, inner=inner, back=(0, len(G) // 2, -1), kind=kind, crease=78, rough=rough, wear=wear)
    if piping: pipe(ch, G[-4] + 0, [0.003] * 2, piping, w, seg=5, n=n, crease=120)
    def at(t, d, lift=0.0):
        """a point on it at the angle t and the depth d, and the way it faces"""
        k = [np.interp(d, pr[:, 0], pr[:, i]) for i in (1, 2, 3)]; q = [np.interp(d + 0.01, pr[:, 0], pr[:, i]) for i in (1, 2, 3)]; s_, c_ = math.sin(t), math.cos(t); s_ = math.copysign(abs(s_) ** (2 / power), s_); c_ = math.copysign(abs(c_) ** (2 / power), c_)
        N = V([s_ / k[0], 0, c_ / k[1]]); N /= np.linalg.norm(N); N = N + V([0, min(3.0, (abs(s_) * (q[0] - k[0]) + abs(c_) * (q[1] - k[1])) / 0.01), 0]); N /= np.linalg.norm(N); return V([s_ * k[0], ny - d, c_ * k[1] + k[2]]) + N * lift, N
    return G, T, at


def revers(ch, G, s, rows, w, col, edge=None, m=10, lift=0.0, bind="torso_noarm", er=0.0026, **kw):
    """a lapel folded back from the front edge of a coat laid as a sheet G. s: 1 for its first column, -1 for its last. rows: from which row to which. w: (how far down 0..1, how wide, how much its point is lifted)"""
    n = G.shape[1]; j0 = 0 if s > 0 else n - 1; R = []; w = np.array(w, float)
    for q in range(m):
        u = q / (m - 1); i = rows[0] + (rows[1] - rows[0]) * u; a = min(int(i), len(G) - 2); b = i - a; e = G[a, j0] * (1 - b) + G[a + 1, j0] * b; o = G[a, j0 + s * 3] * (1 - b) + G[a + 1, j0 + s * 3] * b; d = o - e; d[1] = 0; d /= np.linalg.norm(d); wd, up = np.interp(u, w[:, 0], w[:, 1]), np.interp(u, w[:, 0], w[:, 2]); nn = V([-d[2], 0, d[0]]); nn = nn if nn[2] > 0 else -nn
        R.append([e - d * 0.010 + nn * (0.002 + lift), e - d * 0.005 + nn * (0.012 + lift), e + d * wd * 0.5 + nn * (0.013 + lift) + V([0, up * 0.4, 0]), e + d * wd + nn * (0.009 + lift) + V([0, up, 0])])
    R = np.array(R); C = np.tile(hexc(col), (m, 4, 1)) * np.array([0.75, 1.15, 1.0, 1.1])[None, :, None]; kw.setdefault("kind", "cloth"); kw.setdefault("rough", 0.6)
    sheet(ch, R, np.clip(C, 0, 1), bind, thick=0.006, back=(0, m // 2, -1), ref=[0, float(R[:, :, 1].mean()), -0.1], wear=0, crease=70, **kw)
    if edge: pipe(ch, R[:, -1] + V([0, 0, 0.002]), [er, er], edge, bind, seg=5, n=2 * m, crease=120, kind="cloth", rough=0.5)


def tailored(ch, side, r, col, seg, to, amp, kind, gather, bind=None, **kw):
    """the sleeve of a Ringer's coat: set into the shoulder, fuller at the biceps, close at the wrist, with three folds inside the elbow and one that rests on the cuff"""
    fine_ = HD[0] > 1; seg = seg * 2 - 2 if fine_ else seg; kw["hd"] = 1      # laid fine by itself
    o = 5 if side > 0 else 8; a, e, w = ch.J[o], ch.J[o + 1], ch.J[o + 2]; en = e + (w - e) * to; q = r[0] / 0.074; ua, fa = e - a, w - e
    K = [a + V([-side * 0.066 * q, -0.004, 0]), a + V([-side * 0.034 * q, -0.003, 0]), a + V([-side * 0.004 * q, -0.007 * q, 0]) + ua * 0.02, a + ua * 0.16, a + ua * 0.38, a + ua * 0.66, a + ua * 0.9, e + fa * 0.1, e + fa * 0.35, e + fa * 0.65]; rr = [0.75 * r[0], 0.77 * r[0], 0.785 * r[0], 0.80 * r[0], 0.775 * r[0], (0.32 * r[0] + 0.50 * r[1]), 0.80 * r[1], 0.80 * r[1], 0.80 * r[1], 0.36 * r[1] + 0.44 * r[2]]
    n = max(2, sum(1 for t in (-0.02, 0.05, 0.12, 0.38, 0.68) if t < to)); K = K[:7 + (to > 0.12) + (to > 0.38) + (to > 0.68)]; rr = rr[:len(K)]; K.append(en); rr.append(0.82 * (r[2] if to > 0.7 else r[1] * (1 - to * 0.6) + r[2] * to * 0.6))
    P = curve(K, 160); R = np.interp(np.linspace(0, 1, 160), np.linspace(0, 1, len(rr)), rr); R = np.convolve(np.pad(R, 6, "edge"), np.ones(13) / 13, "valid"); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); le = L[np.argmin(np.linalg.norm(P - e, axis=1))]; Le = L[-1]
    at = [0, 0.03, 0.058, 0.085, 0.115, 0.155, 0.195]; at = [x * q for x in at if x * q < le - 0.07] + [le + x for x in ((-0.062, -0.049, -0.039, -0.030, -0.021, -0.013, -0.004, 0.005, 0.014, 0.022, 0.031, 0.041, 0.054) if fine_ else (-0.062, -0.046, -0.032, -0.018, -0.004, 0.010, 0.024, 0.038, 0.054))]; at = [x for x in at if x < Le - 0.05] + ([(max([x for x in at if x < Le - 0.05]) + Le - 0.05) / 2] if to > 0.6 else []) + [Le - x for x in (0.046, 0.034, 0.022, 0.011, 0.0)]; at = np.unique(np.clip(at, 0, Le))
    P = np.stack([np.interp(at, L, P[:, i]) for i in range(3)], 1); R = np.interp(at, L, R); x, z, d = path_frames(P); T = np.linspace(0, 2 * math.pi, seg, endpoint=False)[None]; l = (at - le)[:, None]; b = (Le - at)[:, None]; g = lambda c_, w_, v: np.exp(-((v - c_) / w_) ** 2); fr = 0.5 + 0.5 * np.cos(T); out = np.sin(T) * side * (1 if x[len(x) // 2][0] > 0 else -1)
    ll = l + 0.012 * np.sin(T); D = (0.0046 * g(-0.030, 0.0095, ll) + 0.0060 * g(0.0, 0.0095, ll) + 0.0044 * g(0.030, 0.0100, ll) - 0.0034 * g(-0.015, 0.008, ll) - 0.0034 * g(0.015, 0.008, ll)) * fr ** 0.8 + 0.0035 * g(0.0, 0.035, l) * (1 - fr)     # three folds inside the elbow, the cloth drawn smooth over its point
    D = D + 0.0030 * g(0.0, 0.5, np.sin((T + side * 0.8 + l * 7) * 1.0)) * g(-0.17, 0.07, l) * (1 - 0.5 * fr)        # one long fold down from the armpit
    if to > 0.6: D = D + 0.0046 * g(0.020, 0.0085, b + 0.006 * np.sin(T + 1)) - 0.0022 * g(0.034, 0.008, b) + gather * np.abs(np.sin(T * 4)) * g(0, 0.05, b)
    D = D * min(1.25, amp / 1.45); G = P[:, None] + x[:, None] * (np.sin(T) * (R[:, None] + D))[..., None] + z[:, None] * (np.cos(T) * (R[:, None] * 0.98 + D))[..., None]
    v = G.reshape(-1, 3); c = col(v) if callable(col) else np.tile(hexc(col), (len(v), 1)); kw.setdefault("wear", 0.7 if HD[0] > 1 else 0.0); sheet(ch, G, c, bind or ("armL" if side > 0 else "armR"), closed=True, caps=(True, True), kind=kind, crease=80, **kw); return P, R, d


def ringed(ch, side, res, t0, t1, out, col, bind=None, edge=None, seg=12, **kw):
    """a band sewn round a sleeve. res: what arms() gave back. t0, t1: along the arm, 0 to 1 shoulder to elbow, 1 to 2 elbow to wrist"""
    o = 5 if side > 0 else 8; a, e, w = ch.J[o], ch.J[o + 1], ch.J[o + 2]; P0, R0, _ = res; at = lambda t: a + (e - a) * t if t < 1 else e + (w - e) * (t - 1); rd = lambda q: R0[int(np.argmin(np.linalg.norm(P0 - q, axis=1)))]
    q0, q1 = at(t0), at(t1); u = (q1 - q0) / np.linalg.norm(q1 - q0); r0, r1 = rd(q0), rd(q1); P = [q0, q0 + u * 0.0015, q0 + u * 0.004, q1 - u * 0.004, q1 - u * 0.0015, q1]; R = [r0 - 0.002, r0 + out * 0.8, r0 + out, r1 + out, r1 + out * 0.8, r1 - 0.002]
    x, z, _ = path_frames(np.array(P)); T = np.linspace(0, 2 * math.pi, seg, endpoint=False); G = np.array(P)[:, None] + x[:, None] * (np.sin(T)[None] * np.array(R)[:, None])[..., None] + z[:, None] * (np.cos(T)[None] * np.array(R)[:, None])[..., None]
    kw.setdefault("kind", "cloth"); sheet(ch, G, col, bind if bind is not None else (o if t1 <= 1 else o + 1), closed=True, wear=0, crease=50, ref=None, **kw)
    if edge: pipe(ch, [q1 + u * 0.001 + (x[0] * math.sin(b) + z[0] * math.cos(b)) * (r1 + 0.001) for b in np.append(T, 0)], [0.0028] * 2, edge, bind if bind is not None else (o if t1 <= 1 else o + 1), seg=5, n=seg + 1, caps=(False, False), crease=120, kind="cloth")


def arms(ch, side, r=(0.075, 0.062, 0.05), col="#888", seg=10, rows=10, to=0.9, amp=1.45, kind="cloth", drop=False, gather=0.0, **kw):
    """a sleeve with a shoulder, creases at the elbow and slack above the cuff"""
    if getattr(ch, "slim", 1.0) < 1 and not drop: return tailored(ch, side, r, col, seg, to, amp, kind, gather, **kw)
    o = 5 if side > 0 else 8; q_ = getattr(ch, "slim", 1.0); r = tuple(x * q_ for x in r); amp = amp * (0.8 if q_ < 1 else 1)
    a, e, w = ch.J[o], ch.J[o + 1], ch.J[o + 2]; k_ = r[0] / 0.075; en = e + (w - e) * to
    K = [a + V([-side * 0.085, 0.012, 0]) * k_, a + V([-side * 0.045, 0.012, 0]) * k_, a + V([-side * 0.004, 0.002, 0]) * k_ + (e - a) * 0.02, a + (e - a) * 0.3, a + (e - a) * 0.65, e - (e - a) * 0.12, e + (w - e) * 0.1, e + (w - e) * 0.42, e + (w - e) * 0.72 * to, en]
    rr = [r[0] * 0.78, r[0] * 1.0, r[0] * 1.03, r[0] * 0.95, r[1] * 1.03, r[1] * 1.0, r[1] * 1.02, r[1] * 1.0, r[2] * 1.12, r[2] * 1.0]
    if drop: K = [a + (e - a) * 0.12 + V([-side * 0.012, 0, 0]), a + (e - a) * 0.2] + K[3:]; rr = [r[0] * 0.45, r[0] * 0.7, r[0] * 0.76, r[1] * 0.9] + rr[5:]      # for arms under a cape
    P = curve(K, rows); R = curve(np.array(rr)[:, None], rows)[:, 0]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); le = L[np.argmin(np.linalg.norm(P - e, axis=1))]
    x, z, d = path_frames(P); T = np.linspace(0, 2 * math.pi, seg, endpoint=False); T_, l = T[None], (L - le)[:, None]
    inner = 0.5 + 0.5 * np.cos(T_)      # front of the elbow, where it creases
    D = 0.0062 * np.sin(l * 125 + 1.2 * np.sin(T_ + side)) * np.exp(-(l / 0.062) ** 2) * (0.35 + 0.65 * inner)
    D = D + 0.0034 * np.sin(2 * T_ + l * 34 * side) * np.exp(-((l + 0.15) / 0.1) ** 2)
    D = D + 0.0046 * np.sin((L[-1] - L)[:, None] * 118 + np.sin(T_ * 2) * 0.9) * np.exp(-((L[-1] - L)[:, None] / 0.07) ** 2) + gather * np.abs(np.sin(T_ * 4)) * np.exp(-((L[-1] - L)[:, None] / 0.05) ** 2)
    D = D * amp
    G = P[:, None] + x[:, None] * (np.sin(T_) * (R[:, None] + D))[..., None] + z[:, None] * (np.cos(T_) * (R[:, None] * 0.97 + D))[..., None]
    v = G.reshape(-1, 3); c = col(v) if callable(col) else np.tile(hexc(col), (len(v), 1))
    sheet(ch, G, c, "armL" if side > 0 else "armR", closed=True, caps=(True, True), kind=kind, crease=80, **kw)
    return P, R, d


def cuffs(ch, side, r, col, l=0.065, to=0.95, flare=1.18, seg=9, line=None, bind=None, kind="cloth", thick=0.006, out=0.004, **kw):
    """a turned back cuff with real thickness"""
    if getattr(ch, "slim", 1.0) < 1: r = r * 0.86; flare = 1 + (flare - 1) * 0.72
    o = 5 if side > 0 else 8; e, w = ch.J[o + 1], ch.J[o + 2]; d = (w - e) / np.linalg.norm(w - e); en = e + (w - e) * to
    P = np.array([en - d * l, en - d * (l - 0.004), en - d * (l * 0.55), en - d * 0.012, en - d * 0.007, en]); R = r * np.array([1.02, 1.1, 1.0 + (flare - 1) * 0.55, flare, flare, flare]) + out
    x, z, _ = path_frames(P); T = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    G = P[:, None] + x[:, None] * (np.sin(T)[None] * R[:, None])[..., None] + z[:, None] * (np.cos(T)[None] * R[:, None])[..., None]
    v = G.reshape(-1, 3); c = col(v) if callable(col) else np.tile(hexc(col), (len(v), 1))
    if line: c = c.reshape(6, seg, 3); c[3:5] = hexc(line); c = c.reshape(-1, 3)
    sheet(ch, G, c, o + 1 if bind is None else bind, closed=True, thick=thick, inner=0.4, kind=kind, crease=50, wear=0.4, back=(0, -1), **kw)
    ch.parts[-1]["keep"] = True
    return en, d, x[2], z[2], R


def legs_(ch, side, r=(0.1, 0.072, 0.06), col="#555", seg=9, rows=8, to=0.86, amp=1.0, kind="cloth", top=0.0, **kw):
    """a trouser leg with creases behind and over the knee, and slack at the boot"""
    o = 11 if side > 0 else 14; a, k, f = ch.J[o], ch.J[o + 1], ch.J[o + 2]; en = k + (f - k) * to
    if getattr(ch, "slim", 1.0) < 1: return trouser(ch, side, r, col, seg, to, amp, kind, top, a, k, f, en, **kw)
    K = [a + V([-side * 0.01, top, 0]), a + (k - a) * 0.12, a + (k - a) * 0.5, a + (k - a) * 0.88, k + (f - k) * 0.12 * to, k + (f - k) * 0.55 * to, en]
    P = curve(K, rows); R = curve(np.array([r[0] * 0.74, r[0] * 0.95, r[0] * 0.88, r[1] * 1.03, r[1], r[1] * 0.98, r[2]])[:, None], rows)[:, 0]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); lk = L[np.argmin(np.linalg.norm(P - k, axis=1))]
    x, z, d = path_frames(P); T = np.linspace(0, 2 * math.pi, seg, endpoint=False)[None]; l = (L - lk)[:, None]; q = (L[-1] - L)[:, None]
    D = 0.0055 * np.sin(l * 95 + 1.1 * np.sin(T)) * np.exp(-(l / 0.085) ** 2) + 0.006 * np.sin(q * 90 + np.sin(T * 2 + side)) * np.exp(-(q / 0.09) ** 2) + 0.004 * np.sin(2 * T + l * 16) * np.exp(-((l + 0.22) / 0.12) ** 2)
    R = R[:, None] + D * amp
    G = P[:, None] + x[:, None] * (np.sin(T) * R)[..., None] + z[:, None] * (np.cos(T) * R)[..., None]
    sheet(ch, G, col, "legL" if side > 0 else "legR", closed=True, caps=(True, True), kind=kind, crease=80, **kw)


def trouser(ch, side, r, col, seg, to, amp, kind, top, a, k, f, en, press=0.0, **kw):
    """a Ringer's trouser leg: straight from the hip, a knee with two folds behind it, close along the shin, and one soft break where it meets the boot"""
    seg = seg * 2 if HD[0] > 1 else seg; kw["hd"] = 1; th, sh = k - a, en - k; L1, L2 = np.linalg.norm(th), np.linalg.norm(sh); q = r[0] / 0.095
    K = [a + V([-side * 0.010, top + 0.03, 0.002]), a + th * 0.10, a + th * 0.35, a + th * 0.62, a + th * 0.86, k + V([0, 0, 0.003]), k + sh * min(0.45, 0.13 / max(L2, 1e-3)), k + sh * 0.72, en]; rr = [0.74 * r[0], 0.88 * r[0], 0.84 * r[0], 0.42 * r[0] + 0.43 * r[1], 0.87 * r[1], 0.84 * r[1], 0.83 * r[1], 0.38 * r[1] + 0.44 * r[2], 0.88 * r[2]]; tuck = to < 0.75
    if tuck: rr[-3:] = [0.79 * r[1], 0.77 * r[1], 0.70 * r[1]]
    P = curve(K, 160); R = np.interp(np.linspace(0, 1, 160), np.linspace(0, 1, len(rr)), rr); R = np.convolve(np.pad(R, 8, "edge"), np.ones(17) / 17, "valid"); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); lk = L[np.argmin(np.linalg.norm(P - k, axis=1))]; Le = L[-1]
    at = [0, 0.05, 0.11, 0.19, 0.27]; at = [x for x in at if x < lk - 0.08] + [lk + x for x in (-0.065, -0.044, -0.026, -0.010, 0.006, 0.022, 0.040, 0.062)]; at = [x for x in at if x < Le - 0.07] + ([(max(x for x in at if x < Le - 0.07) + Le - 0.07) / 2] if L2 > 0.2 else []) + [Le - x for x in (0.062, 0.046, 0.032, 0.018, 0.0)]; at = np.unique(np.clip(at, 0, Le))
    P = np.stack([np.interp(at, L, P[:, i]) for i in range(3)], 1); R = np.interp(at, L, R)[:, None]; x, z, d = path_frames(P); T = np.linspace(0, 2 * math.pi, seg, endpoint=False)[None]; l, b = (at - lk)[:, None], (Le - at)[:, None]; g = lambda c_, w_, v: np.exp(-((v - c_) / w_) ** 2); bk = 0.5 - 0.5 * np.cos(T); fr = 1 - bk
    ll = l + 0.010 * np.cos(T + 0.6 * side); D = (0.0050 * g(-0.020, 0.011, ll) + 0.0055 * g(0.012, 0.011, ll) - 0.0034 * g(-0.004, 0.009, ll)) * bk + 0.0050 * g(0.0, 0.042, l) * fr ** 2 + 0.0055 * g(0.07, 0.07, l) * bk + 0.0028 * np.sin(T * 2 + l * 9 + side) * g(-0.2, 0.09, l)
    if not tuck: D = D + 0.0055 * g(0.026, 0.012, b + 0.008 * np.cos(T)) - 0.0025 * g(0.044, 0.010, b)
    if press: D = D + press * g(0, 0.16, (T + math.pi) % (2 * math.pi) - math.pi) * ss(0.0, 0.1, at)[:, None]
    R = R + D * min(1.3, amp); G = P[:, None] + x[:, None] * (np.sin(T) * R)[..., None] + z[:, None] * (np.cos(T) * R * 1.03)[..., None]; kw.setdefault("wear", 0.7 if HD[0] > 1 else 0.0)
    sheet(ch, G, col, "legL" if side > 0 else "legR", closed=True, caps=(True, True), kind=kind, crease=80, **kw)


def boots(ch, side, col, s=1.0, top=0.28, sole="#2a211b", w=1.0, laces="#d8c49a", cap=None, cuff=None, straps=(), seg=10, shaft=1.0, welt=None):
    """boot with a sole and heel, a toe cap, laces and a turned top"""
    w = w * getattr(ch, "slim", 1.0); shaft = shaft * getattr(ch, "slim", 1.0); o = 13 if side > 0 else 16; a, k = ch.J[o], ch.J[o - 1]; x0 = a[0]; bind = (o - 1, o)
    ax = lambda y: x0 + (k[0] - a[0]) * max(0, (y - a[1]) / (k[1] - a[1])); az = lambda y: a[2] + (k[2] - a[2]) * max(0, (y - a[1]) / (k[1] - a[1]))
    # rows: height, front, back, half width
    R = [(0.02, 0.186, -0.062, 0.05), (0.044, 0.185, -0.064, 0.0512), (0.064, 0.16, -0.06, 0.0468), (0.082, 0.122, -0.057, 0.043), (0.1, 0.088, -0.055, 0.041), (0.122, 0.066, -0.055, 0.041), (0.15, 0.058, -0.058, 0.044)]
    fine_ = getattr(ch, "slim", 1.0) < 1; te = 0.70 if fine_ else 0.64; hl_ = 0.013 if fine_ else 0.0; q0, q1 = (0.0475 / 0.94, 0.0175) if fine_ else (0.05, 0.011)
    if fine_: s = s * 0.97; R = [(0.02, 0.184, -0.060, 0.0475), (0.038, 0.184, -0.062, 0.0492), (0.054, 0.166, -0.0595, 0.0462), (0.071, 0.132, -0.0565, 0.0425), (0.092, 0.095, -0.0535, 0.0395), (0.116, 0.066, -0.052, 0.0380), (0.145, 0.0515, -0.0525, 0.0390)]
    n = max(2, int(round((top / s - 0.15) / 0.045)))
    for i in range(1, n + 1):
        t = i / n; y = 0.15 + (top / s - 0.15) * t; q = shaft * (q0 + q1 * t); m_ = R[6] if i == 1 else m_; k_ = 0.0012 if fine_ else 0.003; R.append((y, m_[1] + (q + 0.002 - m_[1]) * t + k_ * math.sin(i * 2.4), m_[2] - (q + 0.004 + m_[2]) * t - (0.005 * math.sin(math.pi * t) if fine_ else 0) - k_ * math.sin(i * 2.4 + 1), m_[3] + (q - m_[3]) * t))
    T = np.linspace(0, 2 * math.pi, seg, endpoint=False)

    def ring(y, zf, zb, hw, g=0.0):
        zc = zb + 0.055; c_, s_ = np.cos(T), np.sin(T); fr = c_ > 0; lf = zf - zc
        z = np.where(fr, zc + lf * np.abs(c_) ** (te if lf > 0.09 else 1.0) , zc + (zb - zc) * np.abs(c_)); hw_ = np.where(fr, hw * (1 + 0.1 * np.sin(math.pi * np.abs(c_)) * (lf > 0.1)), hw)
        x = np.where(fr & (lf > 0.09), np.sign(s_) * np.abs(s_) ** 0.78, s_) * hw_ * w
        x = x + np.where(fr, -0.008 * np.abs(c_) ** 2 * (lf > 0.1), 0) + (0.004 if lf > 0.1 else 0)
        Y = y + hl_ * ss(0.035, -0.02, z) * ss(0.13, 0.05, y)
        return np.stack([ax(y * s) + side * x * s * (1 + g / hw), Y * s, (np.where(z > zc, z + g * np.abs(c_), z - g * np.abs(c_))) * s + (az(y * s) if y > 0.1 else a[2])], 1)
    base = hexc(col); own = bool(cap) and HD[0] > 1; cp = hexc(cap) if cap and not own else base * 0.82

    def paint(v):
        z = (v[:, 2] - a[2]) / s; y = v[:, 1] / s
        c = base * (0.9 + 0.2 * vnoise(v, 24, 8))[:, None]
        t = ss(0.112, 0.116 if HD[0] > 1 else 0.122, z) * ss(0.1, 0.08, y); c = c * (1 - t[:, None]) + cp * (1.05 + 0.35 * gauss(z, 0.165, 0.02) * gauss(y, 0.056, 0.015))[:, None] * t[:, None]
        c = c * (1 - 0.35 * gauss(z, 0.115, 0.006) * ss(0.1, 0.08, y))[:, None]
        hl = ss(-0.03, -0.045, z) * ss(0.12, 0.1, y); c = c * (1 - 0.18 * hl)[:, None]
        t = (0.14 if HD[0] > 1 or hasattr(ch, "slim") else 0.38) * ss(0.075, 0.03, y + 0.04 * (vnoise(v, 30, 4) - 0.5)); return c * (1 - t[:, None]) + hexc("#8a7a62") * t[:, None]
    G = np.array([ring(*r) for r in R])
    sheet(ch, G, paint, bind, closed=True, kind="leather", rough=0.5, crease=70, wear=0.8, caps=(False, False))
    if own:     # a cap of its own, with a clean edge
        ry = [r[0] for r in R]; g = []
        for y in (0.018, 0.026, 0.036, 0.046, 0.056, 0.066, 0.074, 0.0805):
            zf, zb, hw = (float(np.interp(y, ry, [r[i] for r in R])) for i in (1, 2, 3)); zc = zb + 0.055; lf = zf - zc; q = np.arccos(np.clip((0.1185 - zc) / lf, 0, 1) ** (1 / te)); t_ = np.linspace(-q, q, 13); c_, s_ = np.cos(t_), np.sin(t_); o = 0.0022
            z = zc + (lf + o) * c_ ** te; x = np.sign(s_) * np.abs(s_) ** 0.78 * (hw + o) * (1 + 0.1 * np.sin(math.pi * c_)) * w - 0.008 * c_ ** 2 + 0.004; g.append(np.stack([ax(y * s) + side * x * s, np.full(13, y * s + 0.001), z * s + a[2]], 1))
        sheet(ch, np.array(g), hexc(cap), bind, thick=0.002, kind="leather", rough=0.35, crease=80, wear=0, ref=V([x0, 0.03 * s, a[2] + 0.06 * s]), hd=1)
    S = [ring(0.0, 0.186, -0.061, 0.048), ring(0.019, 0.191, -0.0645, 0.0525), ring(0.024, 0.186, -0.0605, 0.0485)] if fine_ else [ring(0.0, 0.188, -0.065, 0.052), ring(0.02, 0.195, -0.067, 0.056), ring(0.025, 0.188, -0.063, 0.0515)]
    if fine_: q = S[0]; zz = (q[:, 2] - a[2]) / s; q[:, 1] = s * (0.021 * ss(-0.022, -0.012, zz) * ss(0.105, 0.045, zz) + 0.012 * ss(0.13, 0.19, zz))
    for q, y in ((S[0], 0.013),) if not fine_ else ():
        zz = (q[:, 2] - a[2]) / s; q[:, 1] = np.where((zz > -0.012) & (zz < 0.06), y * s, q[:, 1] + 0.012 * s * ss(0.13, 0.19, zz))
    wl = hexc(welt) if welt else hexc(sole) * 2.1
    cs = np.tile(hexc(sole), (3 * seg, 1)); cs[seg:2 * seg] = hexc(sole) * 1.35; cs[2 * seg:] = np.clip(wl, 0, 1)
    sheet(ch, S, cs, bind, closed=True, caps=(True, False), kind="leather", rough=0.85, crease=35, wear=0)
    zf = lambda y: np.interp(y, [r[0] for r in R], [r[1] for r in R])
    if laces:
        ys = [0.08, 0.102, 0.126, 0.152]
        for i, y in enumerate(ys):   # crossed laces over a tongue
            wd = 0.0165; f = lambda y_, dx: V([ax(y_ * s) + dx * s, y_ * s + 0.002, (zf(y_) - 0.0035 * (abs(dx) / wd) ** 2 + 0.004) * s + (az(y_ * s) if y_ > 0.1 else a[2])])
            if i < len(ys) - 1:
                for q in (1, -1): pipe(ch, [f(y, -q * wd), f((y + ys[i + 1]) / 2, 0) + V([0, 0, 0.002 * q + 0.002]), f(ys[i + 1], q * wd)], [0.0022 * s, 0.0026 * s, 0.0022 * s], laces, bind, seg=3, n=3, caps=(False, False), kind="cloth", rough=0.9)
        p = f(ys[-1], 0)
        for q in (1, -1): pipe(ch, [p, p + V([q * 0.022, 0.006, 0.008]) * s, p + V([q * 0.016, -0.014, 0.008]) * s], [0.002 * s, 0.0034 * s, 0.0016 * s], laces, bind, seg=3, n=3, caps=(False, False), kind="cloth", rough=0.9)
    r = R[-1]; t_ = top / s; cu = hexc(cuff) if cuff else base * 0.85
    C = np.array([ring(t_ - 0.034, r[1], r[2], r[3], 0.001), ring(t_ - 0.029, r[1], r[2], r[3], 0.0075), ring(t_ - 0.004, r[1], r[2], r[3], 0.0085), ring(t_ + 0.001, r[1], r[2], r[3], 0.003)])
    sheet(ch, C, lambda v: np.tile(cu, (len(v), 1)) * (0.9 + 0.2 * vnoise(v, 30, 2))[:, None], bind, closed=True, kind="leather", rough=0.55, crease=55, wear=0.3)
    for y in straps:
        q = [np.interp(y, [r[0] for r in R], [r[i] for r in R]) for i in (1, 2, 3)]
        C = np.array([ring(y - 0.012, *q, 0.001), ring(y, *q, 0.0065), ring(y + 0.012, *q, 0.001)])
        sheet(ch, C, base * 0.62, bind, closed=True, kind="leather", rough=0.5, crease=40, wear=0)
        buckle(ch, V([ax(y * s) + side * (q[2] * w + 0.006) * s, y * s, az(y * s) + 0.012 * s]), (side, 0, 0.25), 0.026 * s, 0.028 * s, bind)


def frame_to(n, up=(0, 1, 0)):
    n = V(n, float); n /= np.linalg.norm(n); x = np.cross(V(up, float), n); x /= np.linalg.norm(x); return np.stack([x, np.cross(n, x), n], 1)


def buckle(ch, p, n, w, h, bind, col=BRONZE, t=0.0045):
    """square frame with a tongue"""
    M = frame_to(n); q = lambda a, b, c: V(p, float) + M @ V([a, b, c])
    O = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; k = t / min(w, h) * 2.2
    G = [[q(a * f, b * f, z) for a, b in O] for f, z in ((1.0, 0), (1.0, t), (1 - k, t * 1.15), (1 - k, 0))]
    sheet(ch, G, hexc(col), bind, closed=True, ref=q(0, 0, -0.05), wear=0, kind="metal", rough=0.3, metal=0.8, crease=30)
    pipe(ch, [q(-w * 0.42, 0, t), q(w * 0.45, 0, t * 1.5)], [t * 0.4, t * 0.35], hexc(col) * 1.1, bind, seg=3, caps=(False, True), kind="metal", rough=0.3, metal=0.8)


def button(ch, p, n, r=0.012, bind="torso", col=BRONZE, seg=6):
    M = frame_to(n); T = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    G = [[V(p, float) + M @ V([math.sin(t) * r * a, math.cos(t) * r * a, h * r]) for t in T] for a, h in ((1.0, 0), (1.0, 0.38), (0.6, 0.6))]
    c = np.repeat(np.array([0.55, 1.15, 1.1])[:, None] * hexc(col), seg, 0)
    return sheet(ch, G, np.clip(c, 0, 1), bind, closed=True, caps=(False, True), ref=V(p, float) - M[:, 2] * 0.05, wear=0, kind="metal", rough=0.3, metal=0.75, crease=60)


def on_grid(G, T, ys, t, y, lift=0.0):
    """a point on a shell() grid at angle t and height y, and the way it faces"""
    i = int(np.argmin(np.abs(G[:, 0, 1] - y))); i0 = min(max(i if G[i, 0, 1] >= y else i - 1, 0), len(G) - 2)
    a = np.clip((G[i0, 0, 1] - y) / max(1e-6, G[i0, 0, 1] - G[i0 + 1, 0, 1]), 0, 1)
    j = int(np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2)); b = np.clip((t - T[j]) / (T[j + 1] - T[j]), 0, 1)
    p = (G[i0, j] * (1 - b) + G[i0, j + 1] * b) * (1 - a) + (G[i0 + 1, j] * (1 - b) + G[i0 + 1, j + 1] * b) * a
    N = np.cross(G[i0, min(j + 2, len(T) - 1)] - G[i0, max(j - 1, 0)], G[min(i0 + 2, len(G) - 1), j] - G[max(i0 - 1, 0), j]); N /= np.linalg.norm(N)
    if N @ (p * V([1, 0, 1])) < 0: N = -N
    return p + N * lift, N


def patch(ch, G, T, t0, t1, y0, y1, col, bind, n=(4, 4), lift=0.004, thick=0.006, round_=0.0, line=None, puff=0.0, **kw):
    """a pocket, flap or badge that follows the cloth under it"""
    A = np.linspace(t0, t1, n[1]); Y = np.linspace(y1, y0, n[0]); R = []
    for i, y in enumerate(Y):
        row = []
        for j, a in enumerate(A):
            q = abs(2 * j / (n[1] - 1) - 1); yy = y + round_ * (q ** 2) * (i == n[0] - 1); u = i / (n[0] - 1)
            row.append(on_grid(G, T, None, a, yy, lift + puff * math.sin(math.pi * min(1, u * 1.0)) * (1 - q ** 3) if puff else lift)[0])
        R.append(row)
    R = np.array(R); c = col(R.reshape(-1, 3)) if callable(col) else np.tile(hexc(col), (R.shape[0] * R.shape[1], 1))
    if line is not None: c = c.reshape(n[0], n[1], 3); c[-1] = c[-1] * line; c[:, 0] = c[:, 0] * line; c[:, -1] = c[:, -1] * line; c = c.reshape(-1, 3)
    kw.setdefault("kind", "cloth"); kw.setdefault("wear", 0.4)
    return sheet(ch, R, np.clip(c, 0, 1), bind, thick=thick, inner=0.5, crease=45, back=(-1,), **kw)


def ribbon(ch, pts, w, t, col, bind, n=None, ref=None, edge=0.8, **kw):
    """strap with thickness and darker edges. ref: a point it should face away from, or a list of facings, one per point"""
    n = n or len(pts); P = curve(pts, n)
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    if ref is not None and np.ndim(ref) == 2: N = curve(ref, n)
    else: N = P - (V(ref, float) if ref is not None else V([0, 0, 0]) + P * V([0, 1, 0]))
    N = N - d * (N * d).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True); x = np.cross(d, N)
    W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w) if hasattr(w, "__len__") else np.full(n, w)
    prof = [(-1, 0), (-0.9, 1), (0, 1.12), (0.9, 1), (1, 0)]
    G = np.stack([P + x * (a * W)[:, None] + N * (b * t) for a, b in prof], 1)
    c = np.tile(np.array([0.5, edge, 1.08, edge, 0.5])[None, :, None] * hexc(col), (n, 1, 1)); c = c * (0.93 + 0.14 * vnoise(G.reshape(-1, 3), 30, 2)).reshape(n, 5, 1)
    kw.setdefault("kind", "leather"); kw.setdefault("rough", 0.55)
    return sheet(ch, G, np.clip(c, 0, 1), bind, closed=True, wear=0, caps=(True, True), crease=40, **kw)


def belts(ch, G, T, y, col=LEATHER, h=0.024, t=0.007, bind="torso", buck=True, col2=None, sag=0.0, seg=22, bw=0.058):
    """belt laid on a shell, with a frame buckle, a loose tongue and holes"""
    A = np.linspace(-math.pi, math.pi, seg, endpoint=False); R = []
    for a in A:
        yy = y - sag * math.cos(a); p, N = on_grid(G, T, None, a, yy); r = np.linalg.norm(p[[0, 2]]); N = V([N[0], 0, N[2]]); N /= np.linalg.norm(N); R.append((p, N))
    rows = [(h, 0.0), (h * 0.9, t), (0, t * 1.25), (-h * 0.9, t), (-h, 0.0)]
    H = np.array([[p + N * (o + 0.002) + V([0, dy, 0]) for p, N in R] for dy, o in rows])
    c = np.repeat(np.array([0.5, 0.78, 1.08, 0.78, 0.5])[:, None] * hexc(col), seg, 0) * (0.92 + 0.16 * vnoise(H.reshape(-1, 3), 26, 2))[:, None]
    sheet(ch, H, np.clip(c, 0, 1), bind, closed=True, wear=0, kind="leather", rough=0.5, crease=45)
    if buck:
        p, N = on_grid(G, T, None, 0.0, y - sag); buckle(ch, p + N * (t * 1.3 + 0.002), N, bw, h * 2.5, bind)
        for a in (0.42, 0.5): 
            p, N = on_grid(G, T, None, a, y - sag); ch.box(p + N * (t + 0.003), [0.004, 0.004, 0.004], "#2a1a10", bind, bevel=0)


def knit_scarf(ch, r=0.1, col="#e0cda4", th=0.03, bind=(2, 3), wraps=2, y=0.02, seg=16, tails=(), stripe=None):
    """rib knit scarf: ribs are real ridges, ends have a fringe"""
    p = ch.J[3]; a = hexc(col)
    for w in range(wraps):
        rr = r * (1.0 + 0.1 * (wraps - 1 - w)); A = np.linspace(0, 2 * math.pi, seg, endpoint=False)
        P = np.stack([p[0] + np.sin(A) * rr, p[1] + y + w * th * 1.15 + 0.01 * np.sin(A * 2 + w * 2) - 0.02 * np.cos(A), p[2] + np.cos(A) * rr * 0.93], 1)
        T = np.linspace(0, 2 * math.pi, 6, endpoint=False); o = np.stack([np.sin(A), 0 * A, np.cos(A)], 1)
        k = 1 + 0.05 * np.sin(A * 8 + 0.8)[:, None] * np.ones(6)[None] + 0.1 * np.sin(A * 3 + w)[:, None]
        G = P[:, None] + o[:, None] * (np.cos(T)[None] * th * 0.72 * k)[..., None] + V([0, 1, 0]) * (np.sin(T)[None] * th * k)[..., None]
        c = a * (0.9 + 0.16 * (np.arange(seg) % 2)[:, None] + 0.06 * np.cos(T * 2)[None])[..., None] * V([1, 1, 1]); c = np.broadcast_to(c, G.shape)
        G2 = np.concatenate([G, G[:1]]); c2 = np.concatenate([c, c[:1]])
        sheet(ch, G2, np.clip(c2, 0, 1), bind, closed=True, ref=None, wear=0.5, kind="knit", rough=0.95, crease=80)
    for pts, w, b in tails:
        n = 9; P = curve(pts, n); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); N = V([0, 0, 1.0]) - d * d[:, 2:3]; N /= np.linalg.norm(N, axis=1, keepdims=True); x = np.cross(d, N)
        U_ = np.linspace(-1, 1, 5); rib = 0.0035 * np.array([-1, 1, -1, 1, -1]); W = np.interp(np.linspace(0, 1, n), [0, 0.25, 1], [w * 0.7, w * 0.95, w * 1.1])
        G = np.stack([P + x * (q * W)[:, None] + N * (0.012 * (1 - q ** 4) + rb + 0.003 * np.sin(np.arange(n) * 1.3 + q * 2))[:, None] for q, rb in zip(U_, rib)], 1)
        c = np.tile(a * 1.0, (n, 5, 1)) * (0.88 + 0.16 * (np.arange(5) % 2))[None, :, None]
        if stripe: c[n - 3:n - 1] = hexc(stripe) * (0.88 + 0.16 * (np.arange(5) % 2))[None, :, None]
        sheet(ch, G, np.clip(c, 0, 1), b, thick=0.012, inner=0.7, back=(0, -1), ref=P.mean(0) - V([0, 0, 0.2]), wear=0.5, kind="knit", rough=0.95, crease=80)
        for i in range(6):
            q = P[-1] + x[-1] * W[-1] * (-0.85 + 0.34 * i) + N[-1] * 0.003; pipe(ch, [q, q + d[-1] * 0.04], [0.0058, 0.0025], a * (0.86 + 0.1 * (i % 2)), b, seg=3, caps=(False, False), kind="knit", rough=0.95)


def gpaint(G, T, col, seams=(), bands=(), seam=0.5):
    """paint for a shell(): col everywhere, dark lines down the seams (angles), bands (y0, y1, color) across"""
    v = G.reshape(-1, 3); c = (col(v) if callable(col) else np.tile(hexc(col), (len(v), 1))).reshape(G.shape).copy(); y = G[..., 1]
    for y0, y1, q in bands:
        m = (y >= min(y0, y1) - 1e-4) & (y <= max(y0, y1) + 1e-4); b = q(v).reshape(G.shape) if callable(q) else np.broadcast_to(hexc(q), G.shape); c[m] = b[m]
    for e in seams: c[:, np.abs(T - e) < 1e-6] *= seam
    return c


def pouch(ch, p, n, size, col, bind, flap=0.55, btn=BRONZE):
    """belt pouch: soft box, flap over the front, a stud"""
    M = frame_to(n); w, h, d = size; p = V(p, float); ry = math.degrees(math.atan2(n[0], n[2])); a = hexc(col)
    ch.box(p, [w, h, d], lambda v: a * (0.86 + 0.2 * vnoise(v, 30, 1))[:, None], bind, (0, ry, 0), min(w, h, d) * 0.28, kind="leather", rough=0.55, crease=50)
    X = np.linspace(-1, 1, 5); R = []
    for u, z, y in ((0, -0.5, 0.52), (0.3, 0.1, 0.56), (0.45, 0.56, 0.5), (0.8, 0.6, 0.5 - flap * 0.6), (1, 0.58, 0.5 - flap)):
        R.append([p + M @ V([x * w * 0.53, (y + (0.14 * x * x if u == 1 else 0)) * h, z * d]) for x in X])
    c = np.tile(a * 0.8, (5, 5, 1)); c[4] *= 0.75; c[2] *= 1.2
    sheet(ch, R, c, bind, thick=0.005, back=(-1,), ref=p, wear=0, kind="leather", rough=0.5, crease=50)
    if btn: button(ch, p + M @ V([0, (0.5 - flap + 0.13) * h, d * 0.6]), n, 0.009, bind, btn, 6)


def jingle(ch, p, r, bind, rot=(0, 0, 0), col=BRONZE, seg=7):
    """small brass bell on a loop, for belts"""
    ch.lathe([(0.12 * r, 1.45 * r), (0.2 * r, 1.12 * r), (0.62 * r, 0.8 * r), (0.72 * r, 0.3 * r), (1.0 * r, 0.0), (0.6 * r, 0.12 * r)], lambda v: hexc(col) * (0.85 + 0.3 * vnoise(v, 60, 3))[:, None], bind, p, rot, seg, rough=0.3, metal=0.75, crease=60, kind="metal")


def cuff_buttons(ch, side, info, n=2, step=0.026, r=0.0085):
    en, d, x, z, R = info; o = V([side, 0, 0.4]); o = o - d * (o @ d); o /= np.linalg.norm(o)
    for i in range(n):
        l = 0.016 + step * i; button(ch, en - d * l + o * (R[4] - (R[4] - R[2]) * min(1, l / 0.036) + 0.0005), o, r, 6 if side > 0 else 9)


def fold_collar(ch, rows, col, bind=(2, 3), gap=0.34, n=15, drop=0.052, thick=0.007, edge=1.45, kind="cloth", **kw):
    """turned down collar with points. rows: (radius, height over the neck joint, how far out it is 0..1)"""
    p = ch.J[3]; T = np.linspace(gap, 2 * math.pi - gap, n); fr = np.exp(-((np.minimum(T, 2 * math.pi - T) - gap) / 0.42) ** 2)
    K = np.array([np.stack([p[0] + np.sin(T) * r, p[1] + y - drop * fr * q, p[2] + np.cos(T) * r * 0.95 + 0.022 * fr * q], 1) for r, y, q in rows]); m = len(rows)
    c = (col(K.reshape(-1, 3)) if callable(col) else np.tile(hexc(col), (m * n, 1))).reshape(m, n, 3).copy(); c[1] *= 1.2; c[-2] *= edge; c[-1] *= 0.8; c[:, 0] *= 1.2; c[:, -1] *= 1.2
    sheet(ch, K, np.clip(c, 0, 1), bind, thick=thick, back=(0, 2, -1), wear=0.3, kind=kind, crease=70, ref=p + V([0, 0.03, 0]), **kw)
