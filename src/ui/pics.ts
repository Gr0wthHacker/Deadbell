import { FUSED_PICS } from "./pics_fused";
/** Rendered pictures of things in the game. pic("nailer", 48) */
export const PIC_NAMES = [
  "nailer", "crossbow", "repeater", "scattergun", "burner", "arcrod", "sawcaster", "thumper", "whip", "tramdoor", "icebox", "wiregun", "treadle", "harpoon", "hose", "gramophone", "kegler", "tarpot", "flock", "spiker", "hand", "tin", "musicbox", "siren", "flare", "caltrops", "firebomb", "smoke", "barricade", "mine", "medkit", "coat", "boots", "charm",
  "scrap", "bronze", "meds", "core", "marks", "chest", "xp", "power",
  "ringer_mara", "ringer_wren", "ringer_odell", "ringer_ash", "face_mara", "face_wren", "face_odell", "face_ash",
  "ringer_juno", "ringer_bram", "ringer_tilda", "ringer_hollis", "ringer_vesper", "ringer_cass", "face_juno", "face_bram", "face_tilda", "face_hollis", "face_vesper", "face_cass", "group_ten",
  "foe_drifter", "foe_skitter", "foe_listener", "foe_blister", "foe_slab", "foe_gob", "foe_crier", "foe_low", "foe_echo", "foe_mender", "foe_sexton", "foe_haulback", "foe_choir", "foe_lamplighter", "foe_marked", "foe_nest",
  "foe_waxer", "foe_wether", "foe_tether", "foe_kettle", "foe_stilt", "foe_moth", "foe_halves", "foe_snuffer",
  "foe_postmaster", "foe_carousel", "foe_diver", "foe_understudy", "foe_signalman", "foe_hush",
  "place_oldtown", "place_rows", "place_port", "place_switchyard", "place_pinewood", "place_galleria",
  "build_workshop", "build_foundry", "build_infirmary", "build_mast", "build_greenhouse", "build_bunkhouse",
  "room_armory", "room_infirmary", "room_belltower", "room_foundry", "room_library", "room_kitchen", "room_maproom", "room_trophies", "guildhall",
  "tab_ride", "tab_gear", "tab_depot", "tab_guild", "tab_boards",
  "mode_daily", "mode_weekly", "mode_night", "mode_deep", "mode_war", "mode_raid", "mode_single", "mode_line",
  "job_power", "job_escort", "job_vault", "job_cell", "job_nest", "job_still", "job_gather", "job_hunt", "job_boss", "job_endless",
  "find_softsoles", "find_keenedge", "find_longreach", "find_firstword", "find_wrapped", "find_lightstep", "find_lullaby", "find_fortissimo", "find_bigbore", "find_throughline", "find_blastcap", "find_powder", "find_encore", "find_quickhands", "find_oiled", "find_longnote", "find_sharptongue", "find_bigbronze", "find_spare", "find_goodarm", "find_lastring", "find_tracers", "find_slowburn", "find_whitehot", "find_popping", "find_asbestos", "find_firewatch", "find_spares", "find_copper", "find_static", "find_grounded", "find_seize", "find_forked", "find_overclock", "find_gather", "find_thickcoat", "find_rooted", "find_secondwind", "find_scartissue", "find_restless", "find_cornered", "find_applause",
  "rule_blackout", "rule_downpour", "rule_whiteout", "rule_spores", "rule_thinwalls", "rule_restless", "rule_fog", "rule_runners", "rule_scarce", "rule_lasttram",
  "ringer_mara_harbor", "ringer_wren_frost", "ringer_odell_gala", "ringer_ash_forge",
  "ringer_mara_band", "ringer_wren_owl", "ringer_odell_diver", "ringer_ash_bees", "ringer_mara_lantern", "ringer_ash_eater", "ringer_wren_patch", "ringer_mara_teal", "ringer_mara_plum", "ringer_mara_gold", "ringer_wren_moss", "ringer_wren_ink", "ringer_odell_navy", "ringer_odell_ivory", "ringer_ash_slate", "ringer_ash_rose", "ringer_ash_mint",
  "bell_ship", "bell_glass", "bell_cow", "bell_gong", "bell_lantern", "bell_cup", "bell_skull", "bell_jar", "tram_night", "tram_sea", "tram_market", "tram_ghost", "tram_opera", "tram_rust",
  "trail_ember", "trail_moth", "trail_petal", "trail_chalk", "trail_leaf", "hall_lamps", "hall_ivy",
  "ringer_lord_ember", "gun_ember", "bell_ember", "tram_ember", "ringer_lord_tide", "gun_tide", "bell_tide", "tram_tide", "ringer_lord_thorn", "gun_thorn", "bell_thorn", "tram_thorn", "ringer_lord_storm", "gun_storm", "bell_storm", "tram_storm", "ringer_lord_dawn", "gun_dawn", "bell_dawn", "tram_dawn", "ringer_lord_hollow", "gun_hollow", "bell_hollow", "tram_hollow",
  "pad_coat", "pad_boots", "mate_gunner", "mate_medic", "mate_lookout", "mate_hauler", "mate_bellhop", "town_a", "town_b", "town_c", "town_d", "town_e", "town_f",
] as const;
export type PicName = (typeof PIC_NAMES)[number];
const FUSED = new Map(FUSED_PICS.map((id) => [id, `fused_${id.replace("+", "_")}`])), FUSED_NAMES = new Set(FUSED.values());
/** the picture of two guns in one, by the pair, or null: it has none yet, and both guns are shown */
export const fusedPic = (pair: string): string | null => FUSED.get(pair) ?? null;
export const hasPic = (n: string): n is PicName => FUSED_NAMES.has(n) || (PIC_NAMES as readonly string[]).includes(n) || /^(plan_[a-z]+|job_(hold|lamps|cart|pit|quiet))$/.test(n);
/** In a packed build most pictures travel in bundles, a few dozen to a file, and index.html says which is where. Without that list (the dev server, tests) each picture is a file of its own. */
const BUNDLE = new Map<string, string>(), got = new Map<string, Record<string, string>>(), asked = new Map<string, Promise<void>>();
try { for (const [file, names] of Object.entries(JSON.parse(globalThis.document?.getElementById("pics")?.textContent || "{}") as Record<string, string[]>)) for (const n of names) BUNDLE.set(n, file); } catch { /* no list, no bundles */ }
const hide = (i: HTMLImageElement) => { i.style.visibility = "hidden"; };
async function fill(i: HTMLImageElement, name: string): Promise<void> {
  const f = BUNDLE.get(name)!; if (!got.has(f)) { if (!asked.has(f)) asked.set(f, fetch(`assets/pic/${f}`).then((r) => { if (!r.ok) throw new Error(f); return r.json(); }).then((j: Record<string, string>) => { got.set(f, j); })); try { await asked.get(f); } catch { asked.delete(f); hide(i); return; } }
  const b = got.get(f)![name]; if (b) i.src = `data:image/webp;base64,${b}`; else hide(i);
}
/** a bundle is fetched when the first of its pictures comes near the screen */
const near = typeof IntersectionObserver === "undefined" ? null : new IntersectionObserver((seen) => { for (const e of seen) if (e.isIntersecting) { const i = e.target as HTMLImageElement; near!.unobserve(i); void fill(i, i.dataset.pic!); } }, { rootMargin: "320px", scrollMargin: "320px" } as IntersectionObserverInit);
/** width and height in CSS pixels. Leave alt empty when the name stands beside it. */
export function pic(name: string, w = 48, alt = "", h = w): HTMLImageElement {
  const i = document.createElement("img"), f = BUNDLE.get(name); i.dataset.pic = name; i.width = w; i.height = h; i.alt = alt; i.decoding = "async"; i.draggable = false; i.onerror = () => hide(i);
  if (!f) i.src = `assets/pic/${name}.webp`; else if (got.has(f) || !near) void fill(i, name); else near.observe(i); return i;
}
