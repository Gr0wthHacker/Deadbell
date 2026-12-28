"""Renders the sounds, levels them, packs them, encodes MP3 and writes sfx.json. Every part has a file of its own, so one can be made without the rest.
Usage: python build.py [OUT_DIR] [part ...]   Then: python check.py [OUT_DIR]
Parts: sfx (sfx1, sfx2, loops), guns, foes, bosses, arms, kinds, place, amb, music, areas. None named: all of them. Each part keeps the others' lines in sfx.json."""
import json, os, re, subprocess, sys, tempfile
from lib import *
from scipy.io import wavfile
import pack as P

PARTS = ("sfx", "guns", "foes", "bosses", "arms", "kinds", "place", "amb", "music", "areas")
ARGS = sys.argv[1:]; WANT = [a for a in ARGS if a in PARTS] or list(PARTS); OUT = next((a for a in ARGS if a not in PARTS), P.HOME)
PAD = .12     # each loop is stored with this much of its own neighbor on both sides
SECOND = ("sexton", "haulback", "choir", "lamplighter", "boss", "bigbell", "terminus", "tram", "crane", "nest", "victory", "crier", "blast", "chargewarn", "gob", "blister", "mender", "echo", "peal_full", "newbest", "flareburst", "slab", "caltrops", "firebomb", "smoke", "barricade", "minearm", "medkit", "glass", "powerup", "rally", "buy", "upgrade")
# made anew in arms.py and place.py
MOVED = re.compile(r"^(nailer|crossbow|repeater|scattergun|arcrod|sawcaster|thumper)(_\d)?$|^(uitap|uiconfirm|uiback|uideny|pickupbronze|dry|reload)$")


def stereo(x, name, kb):
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        wavfile.write(f.name, SR, (np.atleast_2d(x).T).astype(np.float32)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f.name, "-ar", "32000", "-map_metadata", "-1", "-c:a", "libmp3lame", "-b:a", kb, "-joint_stereo", "1", os.path.join(OUT, name)], check=True)


def main():
    os.makedirs(OUT, exist_ok=True); path = os.path.join(OUT, "sfx.json")
    if not os.path.exists(path): json.dump({"cal": .1, "sfx": {}, "amb": {}, "music": {}}, open(path, "w"))
    if "sfx" in WANT:
        import sfx; S, L = sfx.build(); S = {k: v for k, v in S.items() if not MOVED.match(k)}
        P.pack(OUT, "sfx1.mp3", {k: v for k, v in S.items() if not k.startswith(SECOND)}, rate=44100, args=("-q:a", "5")); P.pack(OUT, "sfx2.mp3", {k: v for k, v in S.items() if k.startswith(SECOND)}, rate=44100, args=("-q:a", "5")); P.pack(OUT, "loops.mp3", L, True, 44100, ("-q:a", "5"))
    if "guns" in WANT:
        import guns; S, L = guns.build(); P.pack(OUT, "guns.mp3", S, args=("-q:a", "8")); P.pack(OUT, "gunloops.mp3", L, True, 24000, ("-b:a", "32k"))
    if "foes" in WANT: import foes; foes.pack(OUT)
    if "bosses" in WANT: import bosses; bosses.pack(OUT)
    if "arms" in WANT: import arms; arms.build(); P.pack(OUT, "arms20.mp3", arms.SFX); P.pack(OUT, "hands20.mp3", arms.HAND, args=("-q:a", "8"))
    if "kinds" in WANT: import kinds; kinds.build(); P.pack(OUT, "kinds.mp3", kinds.SFX); P.pack(OUT, "crowd.mp3", kinds.LOOPS, True, 24000, ("-b:a", "32k"))
    if "place" in WANT: import place; place.build(); P.pack(OUT, "place.mp3", place.SFX, args=("-q:a", "8")); P.pack(OUT, "small.mp3", place.SMALL); P.pack(OUT, "rain.mp3", place.LOOPS, True, 32000, ("-b:a", "40k"))
    if "amb" in WANT: subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "ambience.py"), OUT], check=True)
    if "areas" in WANT: import areas; areas.pack(OUT)
    if "music" in WANT:
        import music; new = {}
        for n, (x, db, lo) in music.build().items():
            y = x * 10 ** ((db - lufs(x)) / 20); y = limit(y, P.CEIL) if np.abs(y).max() > P.CEIL else y; p = N(PAD); z = np.concatenate([y[..., -p:], y, y[..., :p]], axis=-1) if lo else y
            stereo(z, f"mus_{n}.mp3", {"title": "88k", "boss": "96k", "victory": "80k", "zone_drone": "56k", "zone_pulse": "64k", "draft": "64k"}.get(n, "72k")); new[n] = [f"mus_{n}.mp3", PAD if lo else 0, round(y.shape[1] / SR, 6), int(lo)]
        with P.bank_open(OUT) as b: b["music"].update(new)
    print(f"total {sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT) if f.endswith('.mp3')) / 1e6:.2f} MB")


if __name__ == "__main__": main()
