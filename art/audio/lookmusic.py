"""Score view: spectrogram, loudness and note energy per bar for each piece."""
import pickle, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import spectrogram
from lib import *
R = pickle.load(open("/tmp/audio_ref.pkl", "rb"))
names = ["mus_title", "mus_zone_drone", "mus_zone_pulse", "mus_zone_perc", "mus_zone_full", "mus_boss", "mus_draft", "mus_victory"]
fig, ax = plt.subplots(len(names), 2, figsize=(17, 2.1 * len(names)), gridspec_kw={"width_ratios": [2, 1]})
NN = "C Db D Eb E F Gb G Ab A Bb B".split()
for r, n in enumerate(names):
    x = R[n]; m = x.mean(0)
    f, t, s = spectrogram(m, SR, nperseg=4096, noverlap=2048); d = 10 * np.log10(s + 1e-13)
    a = ax[r, 0]; a.pcolormesh(t, f, d, vmin=d.max() - 75, vmax=d.max(), cmap="magma", shading="auto", rasterized=True); a.set_yscale("symlog", linthresh=200); a.set_ylim(30, 12000)
    e = [lufs(x[:, i:i + N(1)]) for i in range(0, x.shape[1] - N(1), N(1))]
    b = a.twinx(); b.plot(np.arange(len(e)) + .5, e, "c", lw=1); b.set_ylim(-45, -8)
    side = np.sqrt(((x[0] - x[1]) ** 2).mean() / ((x[0] + x[1]) ** 2).mean())
    a.set_title(f"{n} side/mid {side:.2f} crest {20*np.log10(np.abs(x).max()/np.sqrt((x**2).mean())):.0f}dB", fontsize=8)
    ch = np.zeros((12, 24)); seg = x.shape[1] / 24
    for k in range(24):
        w = m[int(k * seg):int((k + 1) * seg)]; F = np.abs(np.fft.rfft(w * np.hanning(len(w)))) ** 2; fr = np.fft.rfftfreq(len(w), 1 / SR)
        ok = (fr > 60) & (fr < 1500); pc = np.round(69 + 12 * np.log2(fr[ok] / 440)).astype(int) % 12
        ch[:, k] = np.bincount(pc, F[ok], 12); ch[:, k] /= ch[:, k].max()
    ax[r, 1].imshow(ch ** .5, aspect="auto", origin="lower", cmap="viridis"); ax[r, 1].set_yticks(range(12), NN, fontsize=6)
plt.tight_layout(); plt.savefig("/tmp/m.png", dpi=62)
