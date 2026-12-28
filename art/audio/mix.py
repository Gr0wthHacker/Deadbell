"""Plays four minutes of a stop on paper: what src/audio/score.ts scheduled, with the shipped files and the bells, mixed as the game mixes them.
First:  SCORE_DUMP=/tmp/score/dump npx vitest run tests/score.test.ts      Then: python mix.py [area ...]
Checks peaks, loudness at each level of danger, room for warnings from 1 to 4 kHz, and how alike one round of the loop is to the next. Sheets and MP3s for listening go to /tmp/score."""
import json, os, subprocess, sys
from lib import *

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "../../public/assets/audio"); D = "/tmp/score/dump"; J = json.load(open(os.path.join(OUT, "sfx.json")))["music"]; B = json.load(open(D + "/bells.json")); _f = {}
NAMES = ["oldtown", "rows", "port", "switchyard", "pinewood", "galleria"]


def dec(f, ch=2):
    if f not in _f: r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(OUT, f), "-ar", str(SR), "-ac", str(ch), "-f", "f32le", "-"], capture_output=True, check=True).stdout; _f[f] = np.frombuffer(r, np.float32).reshape(-1, ch).T.astype(float)
    return _f[f]


def cut(n):
    f, s, d, lo = J[n]; x = dec(f); return x[:, N(s): N(s) + N(d)]


def gate(ev, n):
    """a gain that glides to each new value, as setTargetAtTime does. ev: (time, value)"""
    g = np.zeros(n); v = 0.
    for i, (t, to) in enumerate(ev):
        a = min(n, N(t)); b = min(n, N(ev[i + 1][0])) if i + 1 < len(ev) else n; tc = .42 if to < v else .14; k = np.arange(b - a) / SR; g[a:b] = to + (v - to) * np.exp(-k / tc); v = g[b - 1] if b > a else v
    return g


def bend(x, r):
    x = np.atleast_2d(x); return np.vstack([np.interp(np.arange(int(x.shape[1] / r)) * r, np.arange(x.shape[1]), c) for c in x])


CH = [((2, 5, 9), 0), ((2, 5, 9), 0), ((10, 2, 5), 0), ((5, 9, 0), 0), ((7, 10, 2), 0), ((2, 5, 9), 0), ((3, 7, 10), 3), ((9, 1, 4, 7), 1)]


def third(m, i):
    """minor where the key has it, else major, as bells.ts does"""
    c, x = CH[i]; sc = {2, 4, 5, 7, 9, 10, 0} if x == 0 else {2, 4, 5, 7, 9, 10, 1} if x == 1 else {2, 3, 5, 7, 9, 10, 0}; return 3 if (m + 3) % 12 in sc and not ((m + 4) % 12 in c and (m + 3) % 12 not in c) else 4


def play(area, sec=236):
    L = json.load(open(f"{D}/stop_{area}.json")); n = N(sec); t0 = next(l["at"] for l in L if l["what"].startswith("song:")); lay, live, bel = np.zeros((2, n)), np.zeros((2, n)), np.zeros((2, n)); parts = {}
    for name in dict.fromkeys(l["what"][5:] for l in L if l["what"].startswith("gain:")):
        x = cut(name); ev = [(l["at"], l["v"]) for l in L if l["what"] == "gain:" + name]; y = np.zeros((2, n)); i = N(t0); r = x.shape[1]; y[:, i:] = x[:, np.arange(n - i) % r]; y *= gate(ev, n); parts[name] = y; lay += y
    at = {}
    for k in J:
        if k.startswith("n_"): _, w, m = k.split("_"); at.setdefault(w, []).append(int(m))
    for l in L:
        kind, _, who = l["what"].partition(":")
        if kind == "note": ref = min(at[who], key=lambda m: abs(m - l["v"])); place(live, bend(cut(f"n_{who}_{ref}"), 2 ** ((l["v"] - ref) / 12)), l["at"], 1.15 * l["vol"])
        if kind in ("ring", "cast"): b = np.fromfile(f"{D}/bell_{who}.f32", np.float32).astype(float); q = bend(np.interp(np.arange(int(len(b) * SR / B["rate"])) * B["rate"] / SR, np.arange(len(b)), b), 2 ** ((l["v"] - B["at"][who]) / 12))[0]; t = np.arange(len(q)) / SR; q = q + B["third"][who][0] * np.exp(-t / max(.01, B["third"][who][1])) * np.sin(TAU * 440 * 2 ** ((l["v"] + third(l["v"], int(((l["at"] - t0) / .75 + .02) % 64 // 8)) - 69) / 12) * t); place(bel if kind == "ring" else live, q, l["at"], l["vol"])
    return L, t0, lay, live, bel, parts


def report(area):
    L, t0, lay, live, bel, parts = play(area); mus = (lay + live) * .7 ** 2 * 1.15; bells = bel * .9 ** 2; y = mus + bells; w = N(.75); lv = [(0, 1)] + [(l["at"], int(l["what"][-1])) for l in L if l["what"].startswith("level:")]
    lo = np.array([lufs(mus[:, i:i + w]) for i in range(0, mus.shape[1] - w, w)]); at = np.array([next(v for t, v in reversed(lv) if t <= i * .75 + .3) for i in range(len(lo))]); step = {k: round(float(np.median(lo[at == k])), 1) for k in range(5) if (at == k).any()}
    band = np.vstack([bp(c, 1000, 4000) for c in mus]); fight = np.repeat(at >= 3, w); b14 = 10 * np.log10((band[:, :len(fight)][:, fight] ** 2).mean() + 1e-12)
    # how alike two rounds of the loop are, bar by bar: the same bar 48 seconds later, by its spectrum over time
    bar = N(3); i0 = N(t0); F = []
    for i in range(i0, mus.shape[1] - bar, bar): s = np.abs(np.fft.rfft(mus.mean(0)[i:i + bar // 16 * 16].reshape(16, -1) * np.hanning(bar // 16), axis=1))[:, 4:240] ** .5; F.append((s - s.mean(0)).ravel())
    same = [float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9)) for a, b in zip(F, F[16:])]
    print(f"{area:11s} music peak {np.abs(mus).max():.2f}  with bells {np.abs(y).max():.2f}  loudness by level {step}  1-4 kHz in a fight {b14:.1f} dB  one round against the next {np.median(same):.2f} (1 is the same)  live notes {sum(l['what'].startswith('note') for l in L)}")
    return L, lv, mus, bells, lo, at, np.abs(y).max()


if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from scipy.signal import spectrogram
    from scipy.io import wavfile
    want = sys.argv[1:] or NAMES; fig, ax = plt.subplots(len(want), 1, figsize=(19, 2.7 * len(want)), squeeze=False)
    for a, n in zip(ax[:, 0], want):
        L, lv, mus, bells, lo, at, pk = report(n); f, t, s = spectrogram((mus + bells).mean(0), SR, nperseg=4096, noverlap=1024); a.pcolormesh(t, f, 10 * np.log10(s + 1e-13), vmin=-100, vmax=-40, cmap="magma", shading="auto", rasterized=True); a.set_yscale("symlog", linthresh=200); a.set_ylim(50, 9000); a.set_title(n, fontsize=9)
        b = a.twinx(); b.step([q[0] for q in lv] + [236], [q[1] for q in lv] + [lv[-1][1]], "c", where="post", lw=1.6); b.plot(np.arange(len(lo)) * .75, (lo + 50) / 8, "w", lw=.8); b.set_ylim(-.2, 4.4)
        for l in L:
            if l["what"].startswith("ring"): b.plot(l["at"], 4.2, "y|", ms=6)
            if l["what"].startswith("note"): b.plot(l["at"], -.05 + (l["v"] - 40) / 60, "g.", ms=2)
        with open(f"/tmp/score/{n}.wav", "wb") as q: wavfile.write(q, SR, (mus + bells).T.astype(np.float32) / max(1, pk) * 1.0)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"/tmp/score/{n}.wav", "-b:a", "128k", f"/tmp/score/listen_{n}.mp3"]); os.remove(f"/tmp/score/{n}.wav")
    plt.tight_layout(); plt.savefig("/tmp/score/stops.png", dpi=62)
