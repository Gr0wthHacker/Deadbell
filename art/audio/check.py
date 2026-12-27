"""Decodes the shipped files and checks them: peaks, loudness, delay, loop seams, layer sync."""
import json, os, pickle, subprocess, sys
from lib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/assets/audio")
J = json.load(open(os.path.join(OUT, "sfx.json"))); REF = pickle.load(open("/tmp/audio_ref.pkl", "rb"))
_c = {}


def dec(f):
    if f not in _c:
        ch = 2 if f.startswith(("amb", "mus")) else 1
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(OUT, f), "-ar", "44100", "-ac", str(ch), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        _c[f] = np.frombuffer(r, np.float32).reshape(-1, ch).T.astype(float)
    return _c[f]


def delay(a, b, mx=3000):
    """How many samples b must move to match a."""
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    c = np.fft.irfft(np.fft.rfft(b, n) * np.conj(np.fft.rfft(a, n)), n)
    c = np.concatenate([c[-mx:], c[:mx]])
    return int(np.argmax(c)) - mx, c.max() / np.sqrt((a ** 2).sum() * (b ** 2).sum() + 1e-12)


bad = []
print("file              len s   peak   avg dB")
for f in sorted({v[0] for g in ("sfx", "amb", "music") for v in J[g].values()}):
    x = dec(f); pk = np.abs(x).max()
    print(f"{f:20s}{x.shape[1]/SR:6.1f}{pk:7.2f}{lufs(x):8.1f}")
    if pk > 0.999: bad.append(("clip", f, pk))
for f in ("sfx1.mp3", "sfx2.mp3", "loops.mp3"):
    x = dec(f)[0][: N(.2)]; print(f, "click at", np.argmax(np.abs(x)) / SR, "expected", J["cal"])
L = {}
for n, (f, s, d, lo) in J["sfx"].items():
    if lo: continue
    x = dec(f)[0][N(s): N(s) + N(d)]
    dl, c = delay(REF[n], x, 400)
    L[n] = loud(x)
    if abs(dl) > 30 or c < .85: bad.append(("sprite", n, dl, round(c, 2)))
    if np.abs(x[-40:]).max() > .02: bad.append(("abrupt end", n, round(np.abs(x[-40:]).max(), 3)))
    if loud(x) - loud(hp(x, 420)) > 13: bad.append(("weak on phone speakers", n, round(loud(x) - loud(hp(x, 420)), 1)))
print("sprites", len(L), "loudest", sorted(L, key=L.get)[-5:], round(max(L.values()), 1), "quietest", sorted(L, key=L.get)[:3], round(min(L.values()), 1))
print("loop                 period err  seam/typical step")
for g in ("sfx", "amb", "music"):
    for n, (f, s, d, lo) in J[g].items():
        if not lo: continue
        x = dec(f).mean(0); i, m = N(s), N(d)
        a, b = x[i - 2000:i + 3000], x[i + m - 2000:i + m + 3000]
        k = min(len(a), len(b)); dl, c = delay(a[:k], b[:k], 200)
        step = abs(x[i] - x[i + m - 1]); typ = np.percentile(np.abs(np.diff(x[i:i + m])), 99) + 1e-6
        err = np.sqrt(((a[:k] - b[:k]) ** 2).mean()) / (np.sqrt((x[i:i+m] ** 2).mean()) + 1e-9)
        print(f"{g+':'+n:22s}{dl:4d} corr {c:.3f}  err {err:.2f}  {step/typ:.2f}")
        if dl or c < .75 or step / typ > 2.5: bad.append(("seam", n, dl, round(c, 3), round(step / typ, 2)))
print("layer sync (samples against the render):")
for n in ("zone_drone", "zone_pulse", "zone_perc", "zone_full"):
    f, s, d, lo = J["music"][n]
    x = dec(f).mean(0)[N(s): N(s) + N(d)]; print(" ", n, delay(REF["mus_" + n].mean(0), x, 3000), len(x))
print("level lost on a phone speaker (dB):", {n: round(lufs(dec(v[0])) - lufs(np.vstack([hp(c, 420) for c in dec(v[0])])), 1) for n, v in {**J["music"], **J["amb"]}.items()})
print("PROBLEMS:" if bad else "no problems", *bad, sep="\n  ")
