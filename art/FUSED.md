# Fused guns

Two guns welded together become a new gun with a shape of its own. Each one is a function in `art/fused_*.py`, built by `art/fuse.py` into `public/assets/fused.{json,bin}`. Look at them with `tools/fuse_shot.mjs`.

```python
from fuse import cast, cut, curve, fused, mirror, sweep
from kit_mats import *

@fused("nailer+sawcaster", muzzle=[0, .05, .5], L=dict(p=[0, -.03, .2]), junk=[[.05, .03, .1]], flash=dict(kind="star", col="#ffd070", size=.5), fx=[dict(kind="spark", at=[0, .05, .4], when="fire", col="#ffc060", n=6)])
def saw_gun(g):
    cast(g.body, ENAMEL, lambda t: (...))                # shapes that melt into one casting
    w = g.part("blade", (0, .05, .34), dict(kind="spin", axis="y", idle=.3, fire=6))
    w.cyl(...)                                            # drawn round its own pivot
```

Units and axes: Y up, meters, the barrel points along +Z, +X is the holder's left. The right hand's grip is at 0,0,0. The model is drawn 1.2 to 1.3 times its size in the hands.

## What `@fused` takes
| Key | Meaning |
| --- | --- |
| `muzzle` | `[x, y, z]`, or a list of them that take turns |
| `R`, `L` | hands: `p` middle of what the hand closes round, `n` where the palm faces, `d` from the wrist to the knuckles. Leave out what is the same as on the gun whose body it keeps, see `HOLDS` in `src/render/holds.ts` |
| `s`, `sight`, `butt`, `mag`, `off`, `act`, `back`, `item`, `turn`, `load` (where the gun is held over a reload) | as in `HoldDef` in `src/render/holds.ts`. Only what differs from the body gun |
| `junk` | up to four places where welded junk sits, `[x, y, z]`, never in the way of a hand, the sight or a moving part |
| `flash` | what leaves the muzzle: `kind` star, bloom, fan, spit, ring or none, `col`, `size` in meters |
| `line` | the color of the line that goes out, `"#ffb040"`: the glow behind a lash, rope, wire, thread, water or cold. Without it, it looks as on the plain gun |
| `fx` | a list. `kind` arc, spark, flame, smoke, steam, frost, ember, glow or drip; `at`; `to` for an arc; `when` always, fire, reload or hot; `col`; `n` how much, 1 to 10 |

## How parts move
| `kind` | Keys |
| --- | --- |
| `spin` | `axis`, `idle` and `fire` in turns a second |
| `slide` | `by` [x, y, z] on a shot, `back` seconds to return |
| `swing` | `axis`, `angle` in radians there and back after a shot, `time` |
| `step` | `axis`, `angle` further with every shot, `time` |
| `open` | `axis`, `angle`, `when` fire or reload |
| `pull` | `by`: held back while loaded, let go on the shot, drawn again before the next |
| `drop` | `by`: comes out during a reload and goes back in |
| `beat` | `size`: swells and sinks slowly, more when it fires |
| `lag` | `axis`, `angle`: hangs loose and swings with every step |
| `tick` | `axis`, `angle`, `time`: swings to one side and back for ever, one beat every `time` seconds |
| `lash` | the coiled lash of a whip: hidden while the lash is out |

`also=dict(...)` gives a part a second move.

## Pieces in the street
Some guns send something out that is a model of its own. `g.loose("x_ball")` draws the pair's own in its place, round the same origin, the same way ahead and about the same size as the piece in `art/kit_held.py`. 300 to 900 triangles each, and few colors: they are seen small and in motion.

| Gun | Pieces |
| --- | --- |
| Chain Whip | `x_link` (repeated 12 to 17 times along the lash, z is along it), `x_hook` (its end) |
| Treadle | `x_treadle` (the table with legs), `x_tread_head`, `x_tread_wheel`, `x_tread_needle` |
| Harpoon Gun | `x_harpoon` |
| Fire Hose | `x_hosereel` (worn on the back) |
| Kegler | `x_ball` (radius .3) |
| Tar Pot | `x_tar` |
| Tin Flock | `x_bird`, `x_wing` (the left one, the right is mirrored) |
| Spike Driver | `x_spike` |
| Wire Gun | `x_peg` |
| Sawcaster, and any gun welded to one whose shots fly as blades (Saw Gun, Millwheel) | `x_blade`: lies flat and spins about Y through its own middle, radius .2, 150 to 700 triangles. It stands in for `sawblade` of the kit, in the air and in the hand that loads it |
| Thumper | `x_bomb`: tumbles about its own middle, .3 from end to end, 150 to 700 triangles. It stands in for `g_smoke` of the kit |

A pair may use the pieces of either gun that goes into it. Only those of a gun whose shot the pair keeps are ever seen.

## Shared shapes
`from fuse_lib import *` gives surfaces and shapes: `loft` (a limb through stations), `strap`, `spring`, `helix`, `hoop`, `plate`, `solid`, `sawdisc`, `nail`, `screw`, `ring`, `aim` and more.

`fuse.py --pose 1 --out /tmp/x/posed` builds the guns with every part as far as it goes, to look for what collides.
