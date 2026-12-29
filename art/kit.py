"""Builds the static model kit.

  /opt/venv/bpy/bin/python art/kit.py [--only name,name | --group street] [--rays 20] [--out public/assets/kit]

Finished meshes are cached in art/.cache, so a partial run still writes a full pack.
"""
import argparse
import importlib
import os
import pickle
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402,F401  (loads mathutils and bmesh)

from meshlib import Mat, Model, pack  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, ".cache")

# name: (x, y, z) size, used to check footprints and to stand in for anything missing
SIZES = {
    "fountain": (5, 2.2, 5), "statue": (2, 3.2, 2), "bench": (1.7, .9, .7), "planter": (1.1, .9, 1.1), "cafe_table": (1, .9, 1), "market_stall": (3, 2.4, 2),
    "lamp_street": (1, 4.2, .4), "crate": (.9, .9, .9), "barrel": (.7, 1, .7), "trashbags": (.9, .7, .9), "bin": (.7, 1.1, .7), "bollard": (.3, .9, .3), "handcart": (.9, 1, 1.6),
    "jersey": (1, .85, .55), "hydrant": (.5, .9, .5), "phonebox": (.95, 2.4, .95), "newsstand": (.95, 1.5, .8), "sandbags": (1.1, .8, .8), "rubble": (1.1, .6, 1.1), "firebarrel": (.7, 1.2, .7),
    "floodlight": (1, 2.4, 1), "sign_post": (.7, 2.4, .2), "bus_stop": (3, 2.5, 1.2),
    "fence": (1, 1.1, .12), "hedge": (1, 1.1, 1), "mailbox": (.4, 1.2, .5), "swing": (3, 2.2, 1.4), "grill": (1, 1.1, .7), "woodpile": (1.1, .8, .8), "kennel": (1, 1, 1.1), "tree_oak": (4.6, 5.6, 4.6),
    "container": (6, 2.7, 2.6), "container_open": (6, 2.7, 2.6), "pallet": (1.1, .16, .9), "pallet_goods": (1.1, 1.3, .9), "forklift": (2.2, 2.1, 1), "spool": (1, 1, .8), "quay_bollard": (.6, .7, .6),
    "crane": (14.6, 9, 4), "crane_load": (6, 6, 2.6), "wagon": (12, 3.3, 2.7), "flatwagon": (12, 1.6, 2.7), "rail": (4, .3, 2.4), "signal": (.6, 3.6, .5), "buffer": (1, 1.2, 2.4), "sleepers": (2.4, .8, 1),
    "tram": (12, 3.6, 2.6), "tram_plow": (12.8, 3.6, 2.8),
    "pine_a": (3.2, 7.6, 3.2), "pine_b": (2.8, 6.4, 2.8), "pine_c": (3.4, 8, 3.4), "stump": (.8, .5, .8), "log": (3, .6, .6), "rock_a": (1.2, .9, 1.1), "rock_b": (1, .6, 1), "bush": (1.1, .9, 1.1),
    "tent": (3, 1.7, 3), "campfire": (1, .7, 1), "picnic": (1.8, .8, 1.7), "tallgrass": (1, .9, 1), "fern": (.9, .5, .9), "deadtree": (2.4, 4.6, 2.4),
    "kiosk": (2, 2.4, 2), "shelf": (1, 1.7, .5), "clothes_rack": (1, 1.5, .5), "mannequin": (.6, 1.8, .4), "plant_pot": (.8, 1.5, .8), "counter": (1, 1, .6), "vending": (.95, 1.9, .8), "bench_mall": (1, .5, .6),
    "bed": (1, .7, 1.9), "table": (1, .75, .9), "chair": (.5, .95, .5), "sofa": (1, .8, .85), "fridge": (.8, 1.8, .75), "stove": (.7, .95, .65), "wardrobe": (1, 2, .6), "desk": (1, 1.2, .65), "locker": (.9, 1.9, .5),
    "bookshelf": (1, 1.9, .4), "bathtub": (1, .65, 1.6), "tv": (1, 1.1, .45),
    "drum": (.64, .92, .64), "car_a": (4.4, 1.45, 1.9), "car_b": (4.7, 2.1, 1.95), "car_c": (4.9, 1.8, 1.95), "cable_pole": (2.6, 4.4, 1), "gas_valve": (1, 1, .6),
    "breaker": (.95, 1.9, .6), "vault": (2, 2, 1), "cell": (.6, .7, .5), "nest": (1.7, 1.3, 1.7), "bigbell": (2.6, 3.4, 2), "tram_post": (.8, 2.6, .8), "cache_meds": (.7, .5, .5), "cache_scrap": (.8, .6, .6),
    "cache_find": (.8, .7, .6), "supply_drop": (1.6, 1.8, 1.6), "radio_set": (1, 1.5, .7), "stash": (.9, .6, .7), "trader_cart": (2, 2.2, 1.6),
    "nailer": (.08, .2, .4), "crossbow": (.6, .2, .7), "repeater": (.08, .2, .95), "scattergun": (.09, .2, .8), "burner": (.15, .3, .8), "arcrod": (.12, .2, .9), "sawcaster": (.36, .2, .7), "thumper": (.14, .25, .75), "sawblade": (.4, .03, .4),
    "bell_hand": (.24, .4, .24), "bell_tin": (.26, .3, .2), "bell_musicbox": (.3, .3, .24), "bell_siren": (.3, .4, .3), "bell_flare": (.24, .36, .24), "g_caltrops": (.4, .14, .4), "g_firebomb": (.18, .36, .18),
    "g_smoke": (.2, .3, .2), "g_barricade": (2, 1.1, .5), "g_mine": (.4, .14, .4), "g_medkit": (.36, .28, .2),
    "corner_post": (.24, 2.75, .24), "door_frame": (2.2, 2.7, .3), "ac": (1.1, .8, 1), "chimney": (.7, 1.3, .7), "skylight": (1.4, .6, 1.2), "roofvent": (.6, .8, .6), "tank": (1.6, 2.2, 1.6), "antenna": (1, 2.4, 1), "dish": (1, 1.1, 1),
    "rimhouse_a": (4, 7.4, 3), "rimhouse_b": (4, 6.6, 3), "rimhouse_c": (4, 8, 3), "noisewall": (4, 3, .4),
    "depot_workshop": (7.5, 5, 6), "depot_foundry": (7.5, 8, 6), "depot_infirmary": (7, 5, 6), "depot_mast": (5, 12, 5), "depot_greenhouse": (7, 4.2, 5), "depot_bunkhouse": (8, 5.6, 6), "depot_platform": (13, 4, 4.5),
    "guildhall": (12, 12, 9), "banner": (1.2, 4, .4), "trophy": (.8, 1.5, .8),
}
SKINS = ["brick", "plaster", "siding", "metal", "shop", "concrete"]
for s_ in SKINS:
    for v_ in ("plain", "window", "worn", "trim", "lit"):
        SIZES[f"panel_{s_}_{v_}"] = (1, 2.7, .1)
GLUE = {"wagon"}

GROUPS = ["street", "yard", "port", "rail", "forest", "inside", "hazard", "job", "held", "panel", "roof", "depot", "station", "camp", "far"]
SKIP = os.environ.get("KIT_SKIP", "").split(",")  # groups someone else is still working on
BUILD = {}


def model(**kw):
    """Decorator: the function draws into a fresh Model."""
    def wrap(fn):
        BUILD[fn.__name__] = (fn, kw)
        return fn
    return wrap


def add(name, fn, **kw):
    BUILD[name] = (fn, kw)


def stand_in(m, size):
    x, y, z = size
    a = Mat("8d8576", rust=.3)
    m.box(0, 0, 0, x, y * .55, z, a, bev=.05)
    m.box(0, y * .55, 0, x * .8, y * .45, z * .8, a.but(color="b08a4a"), bev=.05)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--group", default="")
    ap.add_argument("--rays", type=int, default=20)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "public", "assets", "kit"))
    a = ap.parse_args()
    sys.modules["kit"] = sys.modules[__name__]
    where = {}
    for g in GROUPS:
        if g not in SKIP and os.path.exists(os.path.join(HERE, f"kit_{g}.py")):
            before = set(BUILD)
            importlib.import_module(f"kit_{g}")
            for n in set(BUILD) - before:
                where[n] = g
    names = list(SIZES) + [n for n in BUILD if n not in SIZES]
    want = set(a.only.split(",")) if a.only else set(n for n in names if where.get(n) in a.group.split(",")) if a.group else set(names)
    os.makedirs(CACHE, exist_ok=True)
    out, t0 = {}, time.time()
    for n in names:
        cp = os.path.join(CACHE, n + ".pkl")
        if n not in want and os.path.exists(cp):
            out[n] = pickle.load(open(cp, "rb"))
            continue
        t = time.time()
        fn, kw = BUILD.get(n, (None, {}))
        m = Model(n, **kw)
        if fn:
            fn(m)
        else:
            stand_in(m, SIZES[n])
        r = m.finish(a.rays)
        r["real"] = bool(fn)
        out[n] = r
        pickle.dump(r, open(cp, "wb"))
        lo, hi = r["P"].min(0), r["P"].max(0)
        sz = hi - lo
        note = ""
        if n in SIZES and any(sz[i] > SIZES[n][i] * 1.25 + .1 or sz[i] < SIZES[n][i] * .6 - .1 for i in range(3)):
            note = f"  size {sz.round(2)} wanted {SIZES[n]}"
        if a.only or a.group or note:
            print(f"{n:24s} {len(r['I']) // 3:5d} tris {len(r['P']):5d} verts {time.time() - t:4.1f}s y0={lo[1]:.2f}{note}", flush=True)
    size = pack(out, a.out)
    miss = [n for n in names if not out[n].get("real")]
    print(f"{len(out)} models, {size / 1e6:.2f} MB, {sum(len(o['I']) for o in out.values()) // 3} tris, {time.time() - t0:.0f}s; stand-ins: {len(miss)}", flush=True)
    if miss and len(miss) < 60:
        print(" ".join(miss))


if __name__ == "__main__":
    main()
