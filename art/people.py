"""Builds every character for Deadbell. Run: /opt/venv/bpy/bin/python art/people.py [names...]
Writes public/assets/people.json and people.bin. With names, only those are rebuilt (others come from the cache in art/.cache).
CACHE_ONLY=1 with names only fills the cache, so several can run side by side, and "people.py pack" then packs it all.
With HD=2 PEOPLE_OUT=/tmp/x/people set, only the named ones are written, and only there."""
import os, pickle, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import *  # noqa
from cast import BUILD
import cast_ringers, cast_ringers2, cast_hushed, cast_bosses, cast_late, cast_bosses2, cast_town  # noqa
from cast_hushed import LO
LO["button"] = 520

import cast; cast.HD[0] = int(os.environ.get("HD", "1")); cast.Char.fine_ = cast.HD[0]
HERE = os.path.dirname(os.path.abspath(__file__))
ALONE = "PEOPLE_OUT" in os.environ
OUT = os.environ.get("PEOPLE_OUT", os.path.join(HERE, "..", "public", "assets", "people"))


# ------------------------------------------------------------------ main
RINGERS = ["mara", "wren", "odell", "ash", "juno", "bram", "tilda", "hollis", "vesper", "cass"]


def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True)


def fine(k): cast.HD[0] = k; cast.Char.fine_ = k


def main():
    """A Ringer is built twice: a light mesh for the pack that everyone loads, and a fine one of its own, hd/NAME, that the game fetches when it shows them up close"""
    want = sys.argv[1:]
    cache = os.path.join(HERE, ".cache"); os.makedirs(cache, exist_ok=True)
    done, near = [], []
    for n, fn in BUILD.items():
        p = os.path.join(cache, n + ".pkl"); ringer = n in RINGERS and not ALONE
        if ALONE and want and n not in want: continue
        if (want and n not in want) and os.path.exists(p):
            r = pickle.load(open(p, "rb")); done += r[:1] if ringer else r; near += r[1:] if ringer else []; continue
        t = time.time(); fresh()
        if ringer:
            fine(1); ch = fn(); lo = ch.lighter(8800); lo.name = n; g = lo.finish(rays=40, ao_min=0.70, dirt=0.03, ao_dist=0.26); lo.parts = []; fresh()
            fine(2); ch = fn(); geo = ch.finish(); ch.parts = []; res = [(lo, g), (ch, geo)]; done += res[:1]; near += res[1:]; pickle.dump(res, open(p, "wb"))
            print(f"{n:14s} light {len(g[5]):5d}  fine {len(geo[5]):5d} verts {len(geo[0]):5d} h {geo[0][:,1].max():.2f}  {time.time() - t:.1f}s", flush=True); continue
        ch = fn()
        lo = ch.lighter(LO[n]) if n in LO else None
        geo = ch.finish(); ch.parts = []
        res = [(ch, geo)]
        if lo: g2 = lo.finish(rays=24); lo.parts = []; res.append((lo, g2))
        if not ALONE: pickle.dump(res, open(p, "wb"))
        done += res
        print(f"{n:14s} tris {len(geo[5]):5d} verts {len(geo[0]):5d} h {geo[0][:,1].max():.2f}  lo {len(g2[5]) if lo else 0} {time.time() - t:.1f}s", flush=True)
    if os.environ.get("CACHE_ONLY"): return     # several can run at once, each for its own names. Then: people.py pack
    if ALONE: done = [r for r in done if r[0].name.split("_lo")[0] in want or r[0].name in want]
    meta, size = pack(done, OUT)
    print("packed", len(meta), "meshes", size // 1024, "KB")
    if near:
        hd = os.path.join(os.path.dirname(OUT), "hd"); os.makedirs(hd, exist_ok=True); print("fine", {r[0].name: pack([r], os.path.join(hd, r[0].name))[1] // 1024 for r in near}, "KB")


if __name__ == "__main__":
    main()
