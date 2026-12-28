"""Decodes the shipped files and checks them: clipping, the click that tells the decoder's delay, sounds that end short or are too weak on a phone speaker, loop seams, layers of one length, the loudest stacks of the score, the pitch of its notes. Needs nothing but the files.
Usage: python check.py [OUT_DIR]"""
import json, os, subprocess, sys
from lib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/assets/audio")
J = json.load(open(os.path.join(OUT, "sfx.json"))); _c = {}; bad = []


def dec(f):
    if f not in _c:
        ch = 2 if f.startswith(("amb", "mus")) else 1; r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(OUT, f), "-ar", "44100", "-ac", str(ch), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        _c[f] = np.frombuffer(r, np.float32).reshape(-1, ch).T.astype(float)
    return _c[f]


print("file              len s     KB   peak   avg dB")
for f in sorted({v[0] for g in ("sfx", "amb", "music") for v in J[g].values()}):
    x = dec(f); pk = np.abs(x).max(); print(f"{f:20s}{x.shape[1] / SR:6.1f}{os.path.getsize(os.path.join(OUT, f)) / 1000:7.0f}{pk:7.2f}{lufs(x):8.1f}")
    if pk > .999: bad.append(("clip", f, round(pk, 2)))
for f in sorted({v[0] for v in J["sfx"].values()}):
    at = np.argmax(np.abs(dec(f)[0][: N(.17)])) / SR
    if abs(at - J["cal"]) > .002: bad.append(("click", f, at))
L, P = {}, {}
for n, (f, s, d, lo) in J["sfx"].items():
    if lo: continue
    x = dec(f)[0][N(s): N(s) + N(d)]; L[n] = loud(x); P[n] = L[n] - loud(hp(x, 300, 4))
    if np.abs(x[-40:]).max() > .03: bad.append(("abrupt end", n, round(np.abs(x[-40:]).max(), 3)))
    if P[n] > 9: bad.append(("weak on a phone", n, round(P[n], 1)))
print("one-shots", len(L), "loudest", sorted(L, key=L.get)[-5:], round(max(L.values()), 1), "quietest", sorted(L, key=L.get)[:3], round(min(L.values()), 1), "usual loss on a phone", round(float(np.median(list(P.values()))), 1), "dB")
print("loop                    corr   step at the seam against a usual one")
for g in ("sfx", "amb", "music"):
    for n, (f, s, d, lo) in J[g].items():
        if not lo: continue
        x = dec(f).mean(0); i, m = N(s), N(d); a, b = x[i - 2000:i + 3000], x[i + m - 2000:i + m + 3000]; k = min(len(a), len(b)); c = (a[:k] * b[:k]).sum() / np.sqrt((a[:k] ** 2).sum() * (b[:k] ** 2).sum() + 1e-12); q = abs(x[i] - x[i + m - 1]) / (np.percentile(np.abs(np.diff(x[i:i + m])), 99) + 1e-6)
        print(f"{g + ':' + n:24s}{c:.3f}  {q:.2f}")
        if c < .7 or q > 2.5: bad.append(("seam", n, round(c, 3), round(q, 2)))
z = {J["music"][n][2] for n in J["music"] if n in ("zone_drone", "zone_pulse", "zone_perc", "zone_full")}
if len(z) != 1: bad.append(("layers differ", z))
# the score: every layer fits the 48 seconds of the zone, the loudest stacks do not clip, and the live players' notes are in tune
M = J["music"]; cut = lambda n: dec(M[n][0])[:, N(M[n][1]): N(M[n][1]) + N(M[n][2])]; areas = [n[5:] for n in M if n.startswith("area_")]
for n in areas:
    if abs(M["area_" + n][2] - 48) > 1e-6 or abs(M["perc_" + n][2] * 2 - 48) > 1e-6: bad.append(("length", n))
print("score, loudest stacks:                 peak   avg dB   1-4 kHz dB   lost on a phone dB")
def stack(name, xs):
    n = max(x.shape[1] for x, _ in xs); y = sum(np.tile(x, (1, -(-n // x.shape[1])))[:, :n] * g for x, g in xs); pk = np.abs(y).max(); print(f"  {name:36s}{pk:5.2f}{lufs(y):8.1f}{10 * np.log10(np.mean([(bp(c, 1000, 4000) ** 2).mean() for c in y])):12.1f}{lufs(y) - lufs(np.vstack([hp(c, 420) for c in y])):14.1f}")
    if pk * .7 ** 2 * 1.15 > .95: bad.append(("stack clips", name, round(pk, 2)))  # at the volume the game starts with
for n, c, p in [("oldtown", "zone_pulse", "zone_perc")] + [(n, "area_" + n, "perc_" + n) for n in areas]: stack("horde, " + n, [(cut("zone_drone"), .7), (cut(c), .72), (cut(p), .95), (cut("zone_full"), .92)])
stack("boss, last phase", [(cut("boss"), .95), (cut("boss_more"), .9)]); stack("depot", [(cut("depot"), 1)]); stack("title", [(cut("title"), 1)])
off = {}
for n in M:
    if not n.startswith("n_"): continue
    x = cut(n)[0]; f0 = 440 * 2 ** ((int(n.split("_")[2]) - 69) / 12); w = x[N(.12): N(.12) + N(.9)]; F = np.abs(np.fft.rfft(w * np.hanning(len(w)), 1 << 19)); fr = np.fft.rfftfreq(1 << 19, 1 / SR); z = (fr > f0 * .97) & (fr < f0 * 1.03); off[n] = 1200 * np.log2(fr[z][F[z].argmax()] / f0)
    if abs(off[n]) > 10: bad.append(("out of tune", n, round(off[n], 1)))
print(f"live notes {len(off)}, furthest from pitch {max(off, key=lambda k: abs(off[k]))} {max(off.values(), key=abs):.1f} cents")
print("PROBLEMS:" if bad else "no problems", *bad, sep="\n  ")
