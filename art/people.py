"""Builds every character for Deadbell. Run: /opt/venv/bpy/bin/python art/people.py [names...]
Writes public/assets/people.json and people.bin. With names, only those are rebuilt (others come from the cache in art/.cache).
With PEOPLE_OUT=/tmp/x/people set, only the named ones are written, and only there."""
import os, pickle, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import *  # noqa
from cast import BUILD
import cast_ringers, cast_ringers2, cast_hushed, cast_bosses, cast_late, cast_bosses2  # noqa
from cast_hushed import LO
LO["button"] = 520

HERE = os.path.dirname(os.path.abspath(__file__))
ALONE = "PEOPLE_OUT" in os.environ
OUT = os.environ.get("PEOPLE_OUT", os.path.join(HERE, "..", "public", "assets", "people"))


# ------------------------------------------------------------------ main
def main():
    want = sys.argv[1:]
    cache = os.path.join(HERE, ".cache"); os.makedirs(cache, exist_ok=True)
    done = []
    for n, fn in BUILD.items():
        p = os.path.join(cache, n + ".pkl")
        if ALONE and want and n not in want: continue
        if (want and n not in want) and os.path.exists(p):
            done += pickle.load(open(p, "rb")); continue
        t = time.time()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        ch = fn()
        lo = ch.lighter(LO[n]) if n in LO else None
        geo = ch.finish(); ch.parts = []
        res = [(ch, geo)]
        if lo: g2 = lo.finish(rays=24); lo.parts = []; res.append((lo, g2))
        pickle.dump(res, open(p, "wb")); done += res
        print(f"{n:14s} tris {len(geo[5]):5d} verts {len(geo[0]):5d} h {geo[0][:,1].max():.2f}  lo {len(g2[5]) if lo else 0} {time.time() - t:.1f}s", flush=True)
    if ALONE: done = [r for r in done if r[0].name.split("_lo")[0] in want or r[0].name in want]
    meta, size = pack(done, OUT)
    print("packed", len(meta), "meshes", size // 1024, "KB")


if __name__ == "__main__":
    main()
