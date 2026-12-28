# Model kit

202 original models built from code with Blender's bmesh. No outside assets.

Rebuild: `/opt/venv/bpy/bin/python art/kit.py` (about 20 s). Part of it: `--only drum,car_a` or `--group street` (groups are the `kit_*.py` files). Finished meshes are cached in `art/.cache`, so partial runs still write the whole pack to `public/assets/kit.{json,bin}`.

| File | Holds |
| --- | --- |
| `meshlib.py` | Primitives, bevels, wear, rust and dirt painting, ray-cast ambient occlusion, packing |
| `kit_mats.py` | Shared surfaces. Kept mid-bright so nothing goes black at dusk |
| `kit_street`, `kit_yard`, `kit_port`, `kit_rail`, `kit_forest`, `kit_inside` | Places |
| `kit_hazard`, `kit_job`, `kit_held` | Hazards, cars, job objects, pickups, weapons, bells, gadgets |
| `kit_panel`, `kit_roof` | Wall panels and roof props |
| `kit_depot` | Edge-of-town houses, Terminus Nine buildings, guild hall |

## Placing things
- Y up, meters, origin at the ground center, front faces +Z. Vehicles, wagons, trams, rails, fences and the crane run along X. Trams and cars point to +X.
- Wall panels: 1 m along X, back plane at z = 0, nothing goes behind it, so they can sit flat on a wall box. Skins: brick, plaster, siding, metal, shop, concrete. Variants: plain, window, lit, worn, trim. Neighbors meet without a visible seam. `panel_shop_trim` reaches 0.5 m out.
- `door_frame` covers a 2 m opening and has one door swung outward (about 1 m).
- `crane_load`: origin at the container's bottom center, cable runs up to 6 m. The crane hook sits at x = 0.4, y = 5.8.
- Held weapons: origin at the grip, barrel along +Z. They are true to size; scale 1.3 to 1.5 to read at game distance. `sawblade` is flat in XZ.
- The twelve odd guns (whip to spiker) are in `kit_held` too, with their loose pieces for the street under `x_` names: chain link and hook, treadle table, head, wheel and needle, harpoon, hose reel, iron ball, tar, bird and wing, spike, peg, ice. `src/render/armfx.ts` draws those. Tube and rod sides under six are smoothed there (`thin`), which keeps them small.
- Lamp heads: `lamp_street` bulb at (0.6, 3.45, 0). `bigbell` mouth at y = 0.72. `tram_post` bell at (0.44, 1.8, 0). `firebarrel` flame at y = 0.9, `campfire` at y = 0.4.
- Tinted by instance color (mask in mat.w): car_a, car_b, car_c, container, container_open, crane_load, banner. Everything else ignores the tint.

## Drawing
`src/render/pack.ts`: `loadPack("assets/kit")`, `pack.geometry(name)`, `pack.size(name)`, `kitMaterial({ grain, fade, side, extend, key })`, and the shared `kitUniforms` (uPlayer, uCam, uFade, uFadeR, uGlow). uGlow near 1.3 suits night scenes.

## Looking at it
`xvfb-run -a -s "-ac -screen 0 1280x1024x24" node tools/kit_shot.mjs out.png --names a,b,c` for close-ups, `--view game` for the game camera, `--view scene` for a small test street. `tools/gun_shot.mjs OUT.png '[{"gun":"hose","until":"wet","after":12}]'` shows guns in use against a crowd.
