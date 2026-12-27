"""Spectrogram contact sheets, for checking sounds by eye."""
import sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import spectrogram
from lib import SR, loud


def sheet(items, path, cols=5, fmax=12000):
    rows = (len(items) + cols - 1) // cols
    fig, ax = plt.subplots(rows, cols, figsize=(cols * 3.1, rows * 2.0), squeeze=False)
    for a in ax.flat:
        a.axis("off")
    for a, (nm, x) in zip(ax.flat, items):
        x = x if x.ndim == 1 else x.mean(0)
        n = 1024 if len(x) > 8000 else 256
        f, t, s = spectrogram(x, SR, nperseg=n, noverlap=n * 3 // 4)
        d = 10 * np.log10(s + 1e-12)
        a.pcolormesh(t, f / 1000, d, vmin=d.max() - 70, vmax=d.max(), cmap="magma", shading="auto", rasterized=True)
        a.set_ylim(0, fmax / 1000); a.axis("on"); a.tick_params(labelsize=6)
        a.set_title(f"{nm} {len(x)/SR:.2f}s pk{np.abs(x).max():.2f} L{loud(x):.0f}", fontsize=7)
    plt.tight_layout(); plt.savefig(path, dpi=75); plt.close()


if __name__ == "__main__":
    import sfx
    S, L = sfx.build()
    pick = lambda names: [(n, S[n][0]) for n in names]
    sheet(pick(["nailer_1", "crossbow_1", "repeater_1", "scattergun_1", "arcrod_1", "sawcaster", "thumper", "blast_1", "blast_far", "reload", "handbell_1", "tinalarm", "bigbell", "trambell", "terminusbell", "tramhorn", "trampass", "tramarrive", "cranedrop", "glass_1"]), "/tmp/s1.png")
    sheet(pick(["groan_1", "groan_2", "rush_1", "strike_1", "hitwet_1", "hitdry_1", "fall_1", "crier", "gob_1", "blister_1", "slab_1", "sexton_step_1", "sexton_drag", "sexton_roar", "haulback_roar", "lamplighter_roar", "choir_roar", "hurt_1", "takedown_1", "step_gravel_hard_1"]), "/tmp/s2.png")
    sheet([(n, np.tile(L[n][0], 2)) for n in L], "/tmp/s3.png")
