"""One file of sounds at a time: levels them, encodes them, and writes their places into sfx.json while holding a lock, so two builders never lose each other's lines."""
import contextlib, fcntl, json, os, subprocess, sys, tempfile
from lib import *
from scipy.io import wavfile

HOME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/assets/audio")
CEIL = .84


@contextlib.contextmanager
def bank_open(out):
    """the map, read and written back under the lock"""
    path = os.path.join(out, "sfx.json")
    with open("/tmp/deadbell_audio.lock", "w") as k:
        fcntl.flock(k, fcntl.LOCK_EX); bank = json.load(open(path)); yield bank
        with open(path + ".new", "w") as f: json.dump(bank, f, separators=(",", ":"))
        os.replace(path + ".new", path)


def level(x, db):
    y = x * 10 ** ((db - loud(x)) / 20); return limit(y, CEIL) if np.abs(y).max() > CEIL else y


def pack(out, fname, items, loops=False, rate=32000, args=("-q:a", "7")):
    """items: name -> (signal, loudness). Names of this file that are no longer made are dropped; a name another file had moves here."""
    cal = .1; click = np.zeros(N(cal + .1)); click[N(cal)] = .8; parts, pos, new = [click], len(click), {}; p = N(.12) if loops else 0; gap = N(.03 if loops else .09)
    for n, (x, db) in items.items():
        y = level(np.atleast_1d(x), db); z = np.concatenate([y[-p:], y, y[:p]]) if loops else y; new[n] = [fname, round((pos + p) / SR, 5), round(len(y) / SR, 6 if loops else 4), int(loops)]; parts += [z, np.zeros(gap)]; pos += len(z) + gap
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        wavfile.write(f.name, SR, np.concatenate(parts).astype(np.float32)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f.name, "-ar", str(rate), "-map_metadata", "-1", "-c:a", "libmp3lame", *args, os.path.join(out, fname)], check=True)
    with bank_open(out) as b: b["sfx"] = {**{k: v for k, v in b["sfx"].items() if v[0] != fname and k not in new}, **new}
    size = os.path.getsize(os.path.join(out, fname)); print(f"{fname}: {len(items)} sounds, {pos / SR:.1f} s, {size / 1000:.0f} KB"); return size
