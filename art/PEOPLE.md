# Characters

Rebuild everything (about 3 minutes): `/opt/venv/bpy/bin/python art/people.py`
Rebuild some and keep the rest: `/opt/venv/bpy/bin/python art/people.py mara slab`
Output: `public/assets/people.json` and `people.bin`. Per-character results are cached in `art/.cache` (safe to delete).

- `art/peoplelib.py`: sculpting tools (distance fields, lofted cloth, tubes, bells), weights, ambient occlusion, light versions, packing. Coordinates are the game's: Y up, facing +Z, meters.
- `art/people.py`: one function per character. `skel()` sets proportions. `LO` sets the triangle target of each `<name>_lo` crowd version.
- `art/cast.py`: faces, hands, cloth and hair the cast is made with, and the first four Ringers. `art/cast_ringers2.py`: Juno, Bram, Tilda, Hollis, Vesper, Cass, and Button the tin dog. Ringers stay under 10,000 triangles.
- Faces: `face()` in `art/cast.py`. No two Ringers share a nose, a jaw or a brow: `proj wing tip bridge bend hump` shape the nose, `square drop chin jaw cheek sunk` the lower face, `uneven` lifts one brow, `ew eye lids` open the eyes. Lips stay close to the skin's own color. Skin keeps some light in the dark (`finish` halves the baked shade on it), so no face goes black under a hat.
- Hands: `hands()` closes on a grip 3 to 4 cm thick that runs across the palm, its middle 0.068 m from the wrist along the hand and 0.028 m out from the line of the forearm on the palm side (`GRIP_DEEP`, the same numbers as `REACH` and `DEEP` in `src/render/holds.ts`). The left hand is a little slacker.
- The dead are pallid gray, green or tallow, never dark skinned, and wear no likeness of any people: no black faces with bright eyes or mouths, no hooked noses, no slanted eyes, no painted lips. `pale` in the Hushed `face()` keeps them light in shade. The snuffer has no face: a brass snuffer hangs from a bent stem where a head would be.
- `art/cast_late.py`: the later eight, and the two halves that `halves` leaves (`half_a`, `half_b`, cut from the same body by `clip_part`). A part with both `tint` and `emis` glows by its tint: the kettle's grate and seams heat up through `hot` in `src/render/crowd.ts`. How they move is in `src/render/anim_late.ts`, what they do to the air in `src/render/latefx.ts`, their sounds in `art/audio/foes.py` and `src/play/latesound.ts`. `node tools/late_shot.mjs OUT.png [scene]` shows them at work in a street.
- `art/cast_bosses2.py`: the six late bosses (postmaster, carousel, diver, understudy, signalman, hush) and `ridehorse`, a carousel horse with its rider. A part tagged `tint=T(k)` breaks off at stage k and one tagged `AT(k)` shows only at stage k; the stage comes from `AddOpts.stage`. Kind 10, `veil`, is the hush's lace: `fade` takes it from net to ghost.
- `src/render/bossanim.ts`: how the six move. `src/render/bossfx.ts`: what they leave on the street, in at most four draw calls. `src/play/bosssound.ts`: their voices, and each one's part over the boss music.
- `src/render/bodies.ts`: how wide, deep and tall each of the ten is, for whatever is fitted on them.
- `src/render/holds.ts`: the Ringer who is played, in the street and in front in the menus, is posed every frame instead: `HOLDS` says how each of the twenty weapons is carried, aimed, kicked and reloaded, `OWN` what sets each Ringer apart. Both arms are bent to the grips and both feet stay where they were set down, from the joints of the mesh itself. `src/play/beats.ts` holds the moments of a reload that hands and sounds share. `node tools/hold_shot.mjs` draws any of it.
- `src/render/anim.ts`: how each character moves. `STYLES` holds posture and gait, `CLIPS` the lengths. Clips are baked for each mesh's own joints at load (about 0.1 s, 4.8 MB texture).
- `src/render/crowd.ts`: drawing. One draw call per mesh in use, plus one for its shadow.

Pictures: `xvfb-run -a -s "-ac -screen 0 1280x1024x24" node tools/people_shot.mjs OUT.png MODE [names]` with MODE `close`, `face`, `bust` (heads filling the frame), `hands` (the grip from three sides), `game`, `crowd`, or `clip NAME clip clip run+aim`. `LO=1` forces the light versions, `PAD=1` puts the padded clothes on.
Big moves: `src/render/tollfx.ts` draws them, `src/play/tollsound.ts` sounds them, and `node tools/toll_shot.mjs OUT.png [ringer:tick,tick]` makes pictures the same way.

Late bosses at work: `node tools/boss_shot.mjs OUT.png [boss[@phase][!how][:tick,tick]]` the same way, with how one of rise, parcels, whirl, act, dive, lanes, seen, lunge, down, dead, horses.

All shapes, colors and motion are original and made by this code. No outside assets.

Clothes added in the game, not in Blender: `src/render/outfits.ts` (store outfits and dyes), `src/render/padded.ts` (padded blast clothes for the ten Ringers, and what each trade wears on survivor_a and survivor_b). `src/render/dress.ts` builds them into the person's own mesh. A dye finds paint by hue, height, bone and `kind`, so keep the colors and kinds of the main garments when changing a Ringer.
