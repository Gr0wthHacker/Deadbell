"""Can they be told apart? Reads the shipped files and compares each sound of a family with all the others: how bright, how long, how it moves, and what a phone speaker leaves of it.
Usage: python apart.py [OUT.png] [family ...]   Families: guns, hits, near, notice, blow, reload"""
import json, os, re, subprocess, sys
import numpy as np
from lib import loud, hp, SR
from scipy.signal import spectrogram
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

HOME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/assets/audio"); B = json.load(open(os.path.join(HOME, "sfx.json")))["sfx"]; F = {}
G = "nailer crossbow repeater scattergun arcrod sawcaster thumper whip tramdoor wiregun treadle harpoon gramophone kegler tarpot flock spiker burner_on icespray hosejet shellac".split()


def get(n):
    f, s, d, _ = B[n]
    if f not in F: F[f] = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(HOME, f), "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
    return F[f][int(s * SR):int((s + min(d, 3)) * SR)]


def first(n): return n if n in B else n + "_1"


def marks(x):
    """bands by time: 24 bands a third of an octave wide from 150 Hz, 12 moments over the first 0.6 s, as levels in dB under the loudest. This is roughly what an ear on a phone has to go by"""
    f, t, S = spectrogram(np.pad(x, (0, max(0, int(.7 * SR) - len(x)))), SR, nperseg=1024, noverlap=768); e = [150 * 2 ** (i / 3.6) for i in range(25)]; P = np.array([S[(f >= a) & (f < b)].sum(0) + 1e-14 for a, b in zip(e, e[1:])]); w = [np.searchsorted(t, .6 * (i / 12) ** 1.4) for i in range(13)]; M = np.array([P[:, a:max(a + 1, b)].mean(1) for a, b in zip(w, w[1:])]).T; M = 10 * np.log10(M); return np.maximum(M - M.max(), -45)


def main():
    out = next((a for a in sys.argv[1:] if a.endswith(".png")), "/tmp/apart.png"); fam = {"guns": [first(g) for g in G], "hits": sorted(k for k in B if re.match(r"hit_.*_1$", k)), "near": sorted(k for k in B if re.match(r"id_.*_1$", k)) + [first(k) for k in "waxer wether tether kettle stilt moth halves snuffer".split()], "notice": sorted(k for k in B if k.startswith("al_")), "blow": sorted(k for k in B if k.startswith("wu_")), "reload": sorted(k for k in B if k.startswith("rl_") and k.endswith(("_in", "_crank", "_pour")))}
    want = [a for a in sys.argv[1:] if a in fam] or list(fam)
    for q in want:
        N = fam[q]; X = [get(n) for n in N]; M = [marks(x) for x in X]; D = np.array([[np.sqrt(np.mean((a - b) ** 2)) for b in M] for a in M]); np.fill_diagonal(D, 99); print(f"\n{q}: {len(N)}. How far apart (dB, about 6 is a small change of one sound): nearest pair {D.min():.1f}, middle {np.median(D[D < 99]):.1f}")
        for n, x, d in zip(N, X, D):
            s = np.abs(np.fft.rfft(x, 65536)) ** 2; f = np.fft.rfftfreq(65536, 1 / SR); c = (s * f).sum() / s.sum(); e = np.cumsum(x ** 2); e /= e[-1]; t50, t90 = np.searchsorted(e, .5) / SR, np.searchsorted(e, .9) / SR; print(f"  {n:20s} center {c:5.0f} Hz  half by {t50*1000:4.0f} ms  gone by {t90*1000:4.0f} ms  loud {loud(x):6.1f}  phone {loud(hp(x, 300, 4)):6.1f}  peak {np.abs(x).max():.2f}  nearest {N[int(d.argmin())]} {d.min():.1f}")
        k = 7; r = -(-len(N) // k); fig, ax = plt.subplots(r, k, figsize=(k * 2.5, r * 1.9), squeeze=False)
        for a in ax.flat: a.axis("off")
        for a, n, x in zip(ax.flat, N, X):
            f, t, S = spectrogram(x, SR, nperseg=1024, noverlap=896); a.axis("on"); a.pcolormesh(t, f, 10 * np.log10(S + 1e-12), vmin=-110, vmax=-45, cmap="magma"); a.set_yscale("log"); a.set_ylim(80, 14000); a.set_title(n, fontsize=8); a.tick_params(labelsize=5)
        plt.tight_layout(); plt.savefig(out.replace(".png", f"_{q}.png"), dpi=80); plt.close()


main()
