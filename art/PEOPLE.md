# Characters

Rebuild everything (about 25 seconds): `/opt/venv/bpy/bin/python art/people.py`
Rebuild some and keep the rest: `/opt/venv/bpy/bin/python art/people.py mara slab`
Output: `public/assets/people.json` and `people.bin`. Per-character results are cached in `art/.cache` (safe to delete).

- `art/peoplelib.py`: sculpting tools (distance fields, lofted cloth, tubes, bells), weights, ambient occlusion, light versions, packing. Coordinates are the game's: Y up, facing +Z, meters.
- `art/people.py`: one function per character. `skel()` sets proportions. `LO` sets the triangle target of each `<name>_lo` crowd version.
- `src/render/anim.ts`: how each character moves. `STYLES` holds posture and gait, `CLIPS` the lengths. Clips are baked for each mesh's own joints at load (about 0.1 s, 2.6 MB texture).
- `src/render/crowd.ts`: drawing. One draw call per mesh in use, plus one for its shadow.

Pictures: `xvfb-run -a -s "-ac -screen 0 1280x1024x24" node tools/people_shot.mjs OUT.png MODE [names]` with MODE `close`, `face`, `game`, `crowd`, or `clip NAME clip clip run+aim`. `LO=1` forces the light versions.

All shapes, colors and motion are original and made by this code. No outside assets.

Clothes added in the game, not in Blender: `src/render/outfits.ts` (store outfits and dyes), `src/render/padded.ts` (padded blast clothes for the four Ringers, and what each trade wears on survivor_a and survivor_b). `src/render/dress.ts` builds them into the person's own mesh. A dye finds paint by hue, height, bone and `kind`, so keep the colors and kinds of the main garments when changing a Ringer.
