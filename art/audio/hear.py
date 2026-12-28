"""Renders a scene that tools/scene.ts wrote down: the same nodes, wires and knobs the phone would have, at 32 kHz. Then measures it: loudness, peaks, what a phone speaker keeps, and how far warnings stand out.
Usage: python hear.py SCENE_DIR [--who]. Writes mix.wav. --who adds how loud each kind of sound is where it joins the mix, and each warning against everything else."""
import json, os, subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

D = sys.argv[1]; S = json.load(open(os.path.join(D, "scene.json"))); R = 32000; T0 = S["t0"]; END = S["end"]; TOT = int(END * R) + R; HOME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/assets/audio")
node = {n["id"]: n for n in S["nodes"]}; into = {}
for a, b, t in S["wires"]: into.setdefault(b, []).append((a, t))
FILES, memo, GR, W = {}, {}, {}, []


def load(f, ch, n, rate):
    if f not in FILES:
        if f.endswith(".f32"): FILES[f] = (np.fromfile(os.path.join(D, f), np.float32).reshape(ch, n), rate)
        else: raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(HOME, f), "-ar", str(R), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout; FILES[f] = (np.frombuffer(raw, np.float32).reshape(-1, 2).T, R)
    return FILES[f]


def knob(ev, i0, n):
    """a parameter over n samples from i0"""
    out = np.empty(n); order = []
    for e in ev:
        if e[0] == "c": order = [q for q in order if q[2] < e[2]]
        else: order.append(e)
    if len(order) == 1: out[:] = order[0][1]; return out
    order = sorted(order, key=lambda e: e[2]); t = (i0 + np.arange(n)) / R; cur = order[0][1]; tp = 0.0; out[:] = cur
    for k, e in enumerate(order):
        nx = order[k + 1][2] if k + 1 < len(order) else 1e18; kind = e[0]
        if kind in "le": a, b = np.searchsorted(t, [tp, e[2]]); q = (t[a:b] - tp) / max(1e-9, e[2] - tp); out[a:b] = cur + (e[1] - cur) * q if kind == "l" else cur * (max(1e-9, e[1]) / max(1e-9, cur)) ** q; cur = e[1]; tp = e[2]; out[b:] = cur
        elif kind == "v": out[np.searchsorted(t, e[2]):] = e[1]; cur = e[1]; tp = e[2]
        else: a = np.searchsorted(t, e[2]); out[a:] = e[1] + (cur - e[1]) * np.exp(-(t[a:] - e[2]) / max(1e-4, e[3])); cur = e[1] + (cur - e[1]) * np.exp(-(min(nx, 1e9) - e[2]) / max(1e-4, e[3])); tp = min(nx, 1e9)
    return out


def source(n):
    i0 = int(n["at"] * R)
    if n["kind"] == "osc":
        m = max(1, int((min(n["stopAt"], END + 1) - n["at"]) * R)); p = np.cumsum(knob(n["frequency"], i0, m)) / R; f = p % 1; y = {"sine": np.sin(2 * np.pi * p), "triangle": 2 * np.abs(2 * f - 1) - 1, "square": np.sign(.5 - f) * .8, "sawtooth": 2 * f - 1}[n.get("type") or "sine"]; return i0, np.vstack([y, y])
    if "buf" not in n: return i0, np.zeros((2, 1))
    d, sr = load(*n["buf"]); rate = knob(n["playbackRate"], i0, 1)[0]; loop = n["loop"]; dur = 1e9 if loop else min(n["len"], d.shape[1] / sr - n["from"]) / rate; m = max(1, int(min(min(n["stopAt"], END + 1) - n["at"], dur) * R)); pos = n["from"] + np.arange(m) / R * rate
    if loop: ls, le = n["loopStart"], n["loopEnd"] or d.shape[1] / sr; w = pos >= le; pos[w] = ls + (pos[w] - ls) % (le - ls)
    x = pos * sr; lo, hi = int(max(0, x.min())), int(x.max()) + 2; y = [np.interp(x, np.arange(lo, min(len(c), hi)), c[lo:hi]) if len(c) > lo else np.zeros(m) for c in d]; return i0, np.vstack([y[0], y[-1]])


def compress(x, th, kn, ra, at, re):
    """as the browser does it: a knee, a ratio, and the level made up afterwards by 0.6 of what full scale would lose"""
    def curve(v): o = v - th; return np.where(o <= 0, v, np.where(o < kn, v + (1 / ra - 1) * o * o / (2 * kn), th + kn / 2 + (o - kn / 2) / ra))
    lv = 20 * np.log10(np.abs(x).max(0) + 1e-6); want = curve(lv) - lv; st = 32; w = want[: len(want) // st * st].reshape(-1, st).min(1); g = np.empty(len(w)); e = 0.0; a, r = np.exp(-st / R / at), np.exp(-st / R / re)
    for i, v in enumerate(w): c = a if v < e else r; e = c * e + (1 - c) * v; g[i] = e
    G = np.interp(np.arange(x.shape[1]), np.arange(len(g)) * st + st / 2, g); GR["gr"] = G; return x * 10 ** ((G - .6 * float(curve(np.array(0.0)))) / 20)


def get(i):
    """(first sample, stereo signal) of a node"""
    if i in memo: return memo[i]
    n = node[i]; k = n["kind"]
    if k in ("osc", "buf"): r = source(n) if 0 <= n.get("at", -1) < END else (0, np.zeros((2, 1)))
    else:
        parts = [p for p in (get(a) for a, _ in into.get(i, [])) if p[1].shape[1] > 1]
        if not parts: memo[i] = (0, np.zeros((2, 1))); return memo[i]
        i0 = min(p[0] for p in parts); m = max(p[0] + p[1].shape[1] for p in parts) - i0; x = np.zeros((2, m))
        for a, y in parts: x[:, a - i0:a - i0 + y.shape[1]] += y
        if k == "gain": x = x * knob(n["gain"], i0, m)
        elif k == "pan":  # a mono sound is spread with equal power, a stereo one is leaned
            p = knob(n["pan"], i0, m); L, Q = x; a = np.where(p <= 0, p + 1, p) * np.pi / 2; x = np.vstack([L * np.cos((p + 1) * np.pi / 4), L * np.sin((p + 1) * np.pi / 4)]) if np.allclose(L, Q) else np.where(p <= 0, np.vstack([L + Q * np.cos(a), Q * np.sin(a)]), np.vstack([L * np.cos(a), Q + L * np.sin(a)]))
        elif k == "biquad":
            f = np.clip(knob(n["frequency"], i0, m), 20, R * .49); q = 10 ** (n["Q"][-1][1] / 20)
            if f.min() < R * .48:
                zi = np.zeros((2, 2)); st = m if np.ptp(f) < 1 else 256; out = np.empty_like(x)
                for s in range(0, m, st):
                    w = 2 * np.pi * f[s] / R; al = np.sin(w) / 2 / q; c = np.cos(w); a = np.array([1 + al, -2 * c, 1 - al]); b = {"highpass": np.array([(1 + c) / 2, -(1 + c), (1 + c) / 2]), "bandpass": np.array([al, 0, -al])}.get(n.get("type"), np.array([(1 - c) / 2, 1 - c, (1 - c) / 2])); out[:, s:s + st], zi = lfilter(b / a[0], a / a[0], x[:, s:s + st], axis=1, zi=zi)
                x = out
        elif k == "conv" and "buf" in n: d, _ = load(*n["buf"]); x = np.vstack([fftconvolve(x[c], d[c]) for c in (0, 1)])
        elif k == "comp": x = compress(x, *[n[p][-1][1] for p in ("threshold", "knee", "ratio", "attack", "release")])
        elif k == "shape" and "curve" in n: c = np.array(n["curve"]); x = np.interp(np.clip(x, -1, 1), np.linspace(-1, 1, len(c)), c)
        r = (i0, x)
    memo[i] = r; return r


def db(x): return 10 * np.log10(np.mean(x ** 2) + 1e-12)
def hp(x, f, o=4): return sosfilt(butter(o, f, "high", fs=R, output="sos"), x)
def kw(x): return hp(x, 60, 2) + .58 * hp(x, 1500, 2)
def seg(r): i0, x = r; y = np.zeros((2, TOT)); n = min(x.shape[1], TOT - i0); y[:, i0:i0 + n] = x[:, :n]; return y[:, int(T0 * R):int(END * R)]


def main():
    mix = seg(get(into["out"][0][0])); win = int(.4 * R); short = [db(kw(mix[:, i:i + win])) for i in range(0, mix.shape[1] - win, win // 2)]; gr = GR.get("gr", np.zeros(1))[int(T0 * R):int(END * R)]
    print(json.dumps(dict(scene=os.path.basename(D.rstrip("/")), seconds=round(END - T0, 1), peak_dBFS=round(float(20 * np.log10(np.abs(mix).max() + 1e-9)), 2), at_ceiling=int((np.abs(mix) > .93).sum()), loud_avg=round(float(db(kw(mix))), 1), loud_max=round(float(max(short)), 1), phone_avg=round(float(db(hp(mix, 300))), 1), most_pressed_dB=round(float(gr.min()), 1)))); wavfile.write(os.path.join(D, "mix.wav"), R, mix.T.astype(np.float32))


def who():
    b = json.load(open(os.path.join(HOME, "sfx.json"))); at = {}
    for g in ("sfx", "amb", "music"):
        for k, v in b[g].items(): at.setdefault(v[0], []).append((v[1], v[2], k))
    def of(n): f = n.get("buf", ["~tone"])[0]; q = n["loopStart"] if n["loop"] else n["from"]; return "~tone" if n["kind"] == "osc" else next((k for s, d, k in at.get(f, []) if s - .02 <= q < s + d), "made by score.ts" if f.endswith(".f32") else f)
    comp = next(n["id"] for n in S["nodes"] if n["kind"] == "comp"); B = dict(zip(("street", "menus", "warnings"), sorted(a for a, _ in into[into[comp][0][0]]))); up, level = {}, {}
    for a, c, _ in S["wires"]: up.setdefault(a, []).append(c)
    print({k: f"{db(kw(seg(get(v)))):.1f}, phone {db(hp(seg(get(v)), 300)):.1f}" for k, v in B.items()})
    for n in S["nodes"]:
        if n["kind"] not in ("buf", "osc") or n.get("at", -1) < 0 or (n["at"] < T0 and not (n.get("loop") and n["stopAt"] > END)): continue
        x = n["id"]
        while up.get(x) and len(into.get(up[x][0], [])) == 1: x = up[x][0]
        i0, y = get(x); y = y[:, int(T0 * R) - i0:int(END * R) - i0] if n["at"] < T0 else y[:, :int(END * R) - i0]; w = int(.1 * R) if y.shape[1] < 8 * R else y.shape[1] - 1; e = max((db(kw(y[:, j:j + w])) for j in range(0, max(1, y.shape[1] - w + 1), w // 2)), default=-99); k = of(n); k = k.rsplit("_", 1)[0] if k[-1:].isdigit() else k; level.setdefault(k, []).append(e)
        if k.startswith(("wu_", "wn_")): W.append((k, i0, y.shape[1]))
    for k, v in sorted(level.items(), key=lambda q: -np.max(q[1])): print(f"  {k:18s} x{len(v):<4d} loudest {np.max(v):6.1f}  usual {np.median(v):6.1f}")
    wb, st, out = hp(seg(get(B["warnings"])), 700), hp(seg(get(B["street"])), 700), {}
    for k, i0, m in W:
        j = i0 - int(T0 * R); a, c = wb[:, j + int(m * .45):j + m], st[:, j + int(m * .45):j + m]
        if a.shape[1] > 400: out.setdefault(k, []).append(db(a) - db(c))
    print("warnings over everything else, above 700 Hz, dB:", {k: f"{np.median(v):.1f} (least {np.min(v):.1f})" for k, v in sorted(out.items())})


if __name__ == "__main__":
    main()
    if "--who" in sys.argv: who()
