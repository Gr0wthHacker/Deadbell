/** Rendered pictures of things in the game. pic("nailer", 48) */
export const PIC_NAMES = [
  "nailer", "crossbow", "repeater", "scattergun", "burner", "arcrod", "sawcaster", "thumper", "hand", "tin", "musicbox", "siren", "flare", "caltrops", "firebomb", "smoke", "barricade", "mine", "medkit", "coat", "boots", "charm",
  "scrap", "bronze", "meds", "core", "marks", "chest", "xp", "power",
  "ringer_mara", "ringer_wren", "ringer_odell", "ringer_ash", "face_mara", "face_wren", "face_odell", "face_ash",
  "foe_drifter", "foe_skitter", "foe_listener", "foe_blister", "foe_slab", "foe_gob", "foe_crier", "foe_low", "foe_echo", "foe_mender", "foe_sexton", "foe_haulback", "foe_choir", "foe_lamplighter", "foe_marked", "foe_nest",
  "place_oldtown", "place_rows", "place_port", "place_switchyard", "place_pinewood", "place_galleria",
  "build_workshop", "build_foundry", "build_infirmary", "build_mast", "build_greenhouse", "build_bunkhouse",
  "room_armory", "room_infirmary", "room_belltower", "room_foundry", "room_library", "room_kitchen", "room_maproom", "room_trophies", "guildhall",
  "tab_ride", "tab_gear", "tab_depot", "tab_guild", "tab_boards",
  "mode_daily", "mode_weekly", "mode_night", "mode_deep", "mode_war", "mode_raid", "mode_single", "mode_line",
  "job_power", "job_escort", "job_vault", "job_cell", "job_nest", "job_still", "job_gather", "job_hunt", "job_boss", "job_endless",
] as const;
export type PicName = (typeof PIC_NAMES)[number];
export const hasPic = (n: string): n is PicName => (PIC_NAMES as readonly string[]).includes(n);
/** width and height in CSS pixels. Leave alt empty when the name stands beside it. */
export function pic(name: string, w = 48, alt = "", h = w): HTMLImageElement {
  const i = document.createElement("img"); i.src = `assets/pic/${name}.webp`; i.width = w; i.height = h; i.alt = alt; i.decoding = "async"; i.draggable = false; i.onerror = () => { i.style.visibility = "hidden"; }; return i;
}
