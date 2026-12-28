"""Renders everything, levels it, packs sprites, encodes MP3 and writes sfx.json.
Usage: python build.py [OUT_DIR] [--guns]   Then: python check.py [OUT_DIR]
--guns: only the odd guns (guns.py), which have two files of their own, into the sfx.json that is there."""
import json, os, pickle, subprocess, sys, tempfile
from lib import *
from scipy.io import wavfile
import sfx, ambience, music, guns, foes, bosses

ONLY = "--guns" in sys.argv
if ONLY: sys.argv.remove("--guns")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/assets/audio")
CAL = 0.1     # a click this far into every sprite file lets the game find the decoder's delay
GAP = 0.09    # silence between sprites
PAD = 0.12    # each loop is stored with this much of its own neighbor on both sides
CEIL = 0.84

SECOND = ("sexton", "haulback", "choir", "lamplighter", "boss", "bigbell", "terminus", "tram", "crane", "nest", "victory", "crier", "blast", "chargewarn", "gob", "blister", "mender", "echo", "peal_full", "newbest", "flareburst", "slab", "buy", "upgrade", "powerup", "medkit", "barricade", "minearm", "firebomb", "smoke", "caltrops", "glass", "rally")


def level(x, target, measure):
    g = 10 ** ((target - measure(x)) / 20)
    y = x * g
    return limit(y, CEIL) if np.abs(y).max() > CEIL else y


def encode(x, name, args, rate=44100):
    path = os.path.join(OUT, name)
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        wavfile.write(f.name, SR, (np.atleast_2d(x).T).astype(np.float32))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f.name, "-ar", str(rate), "-map_metadata", "-1", "-c:a", "libmp3lame", *args, path], check=True)
    return os.path.getsize(path)


def wrap_pad(x):
    p = N(PAD)
    return np.concatenate([x[..., -p:], x, x[..., :p]], axis=-1)


def odd(bank, ref):
    """guns.mp3 and gunloops.mp3, then the list of everything"""
    S, Lp = guns.build(); spr = bank["sfx"]; click = np.zeros(N(CAL + .1)); click[N(CAL)] = .8; total = 0
    for k in [k for k, v in spr.items() if v[0] in ("guns.mp3", "gunloops.mp3")]: del spr[k]
    for fname, items, lo in (("guns.mp3", S, 0), ("gunloops.mp3", Lp, 1)):
        parts, pos = [click], len(click)
        for n, (x, db) in items.items():
            y = np.atleast_1d(level(x, db, loud)); z = wrap_pad(y) if lo else y; p = N(PAD) if lo else 0; gap = N(.03 if lo else GAP)
            spr[n] = [fname, round((pos + p) / SR, 5), round(len(y) / SR, 6 if lo else 4), lo]; ref[n] = y; parts += [z, np.zeros(gap)]; pos += len(z) + gap
        total += encode(np.concatenate(parts), fname, ["-b:a", "32k"] if lo else ["-q:a", "8"], 24000 if lo else 32000)
    json.dump(bank, open(os.path.join(OUT, "sfx.json"), "w"), separators=(",", ":")); pickle.dump(ref, open("/tmp/audio_ref.pkl", "wb")); print(f"guns {len(S)} sounds, {len(Lp)} loops, {total/1000:.0f} KB"); return total


def main():
    os.makedirs(OUT, exist_ok=True)
    if ONLY: return odd(json.load(open(os.path.join(OUT, "sfx.json"))), pickle.load(open("/tmp/audio_ref.pkl", "rb")) if os.path.exists("/tmp/audio_ref.pkl") else {})
    S, Lp = sfx.build(); A = ambience.build(); M = music.build()
    spr, amb, mus, total, ref = {}, {}, {}, 0, {}
    click = np.zeros(N(CAL + .1)); click[N(CAL)] = .8
    for fname, sel in (("sfx1.mp3", lambda n: not n.startswith(SECOND)), ("sfx2.mp3", lambda n: n.startswith(SECOND))):
        parts, pos = [click], len(click)
        for n in S:
            if not sel(n):
                continue
            x, db = S[n]
            y = level(x, db, loud)
            y = np.atleast_1d(y)
            spr[n] = [fname, round(pos / SR, 4), round(len(y) / SR, 4), 0]
            ref[n] = y
            parts += [y, np.zeros(N(GAP))]; pos += len(y) + N(GAP)
        total += encode(np.concatenate(parts), fname, ["-q:a", "5"])
    parts, pos = [click], len(click)
    for n, (x, db) in Lp.items():
        y = level(x, db, loud); z = wrap_pad(y)
        spr[n] = ["loops.mp3", round((pos + N(PAD)) / SR, 5), round(len(y) / SR, 6), 1]
        ref[n] = y
        parts += [z, np.zeros(N(.03))]; pos += len(z) + N(.03)
    total += encode(np.concatenate(parts), "loops.mp3", ["-q:a", "5"])
    for n, (x, db) in A.items():
        y = level(x, db, lufs)
        total += encode(wrap_pad(y), f"amb_{n}.mp3", ["-b:a", "56k", "-joint_stereo", "1"], 32000)
        amb[n] = [f"amb_{n}.mp3", PAD, round(y.shape[1] / SR, 6), 1]; ref["amb_" + n] = y
    for n, (x, db, lo) in M.items():
        y = level(x, db, lufs)
        kb = {"title": "88k", "boss": "96k", "victory": "80k", "defeat": "72k", "zone_drone": "56k", "zone_pulse": "64k", "zone_perc": "72k", "zone_full": "72k", "draft": "64k"}[n]
        total += encode(wrap_pad(y) if lo else y, f"mus_{n}.mp3", ["-b:a", kb, "-joint_stereo", "1"], 32000)
        mus[n] = [f"mus_{n}.mp3", PAD if lo else 0, round(y.shape[1] / SR, 6), int(lo)]; ref["mus_" + n] = y
    total += odd({"cal": CAL, "sfx": spr, "amb": amb, "music": mus}, ref)
    total += foes.pack(OUT) + bosses.pack(OUT)
    print(f"total {total/1e6:.2f} MB")
    for f in sorted(os.listdir(OUT)):
        print(f"  {f:24s} {os.path.getsize(os.path.join(OUT, f))/1000:7.0f} KB")


main()
