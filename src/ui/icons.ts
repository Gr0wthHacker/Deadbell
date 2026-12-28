/** Original line icons, 24 by 24. The body takes the text color; parts marked with class "a" take the accent. */
const L = (d: string) => `<path d="${d}"/>`;
const A = (d: string) => `<path class="a" d="${d}"/>`;
const C = (x: number, y: number, r: number, a = false) => `<circle${a ? ' class="a"' : ""} cx="${x}" cy="${y}" r="${r}"/>`;
const F = (d: string) => `<path class="f" d="${d}"/>`;

const ICONS: Record<string, string> = {
  // weapons
  nailer: L("M3 7h13v5h-4v2H9l-1 6H4l1-6V12H3z") + L("M16 8h3v3h-3") + A("M19 9.5h3"),
  crossbow: L("M5 19 17 7") + L("M9 5c5 0 10 5 10 10") + L("M9 5 19 15") + A("M14 10l6-6M20 4h-3M20 4v3"),
  repeater: L("M2 10h5l2-2h7v4H9l-3 1-3 3H2z") + L("M16 9.5h6") + L("M11 12v4h2.500l.5-4") + A("M9 5h6M10 5v3M14 5v3"),
  scattergun: L("M2 10h6l1-2h9v4H9l-3 1-3 4H2z") + L("M11 12v2h5v-2") + A("M20 7l2-2M20.500 10H23M20 13l2 2"),
  burner: L("M3 9h10v4H9l-1 5H4l1-5H3z") + L("M5 9V6h4v3") + A("M15 14c0-3 3-3 2-7 3 2 5 4 5 7a3.500 3.500 0 0 1-7 0z"),
  arcrod: L("M4 20 12 12") + L("M10 10l4 4") + C(15, 9, 2.4) + A("M18 3l-1 3 3 .5-1.500 3.500M20 14l-2.500-1"),
  sawcaster: C(12, 12, 6) + C(12, 12, 1.6, true) + L("M12 3v3M12 18v3M3 12h3M18 12h3M5.600 5.600l2.200 2.200M16.200 16.200l2.200 2.200M18.400 5.600l-2.200 2.200M7.800 16.200l-2.200 2.200"),
  thumper: L("M3 13 14 5l3.500 4.500L7 17.500z") + L("M7 17.500 5 21l-3-3 2-3") + L("M10 15l2 4 2.500-1.500-1.500-4.500") + C(20, 5, 1.800, true),
  // bells
  hand: L("M12 3v4M8 17c0-6 1-10 4-10s4 4 4 10z") + L("M6.500 17h11") + C(12, 19.500, 1.500, true),
  tin: L("M7 8h10l-1 10H8z") + L("M6 8h12M9 5h6") + C(12, 13, 2, true) + A("M3 10l2 1M21 10l-2 1"),
  musicbox: L("M4 11h16v8H4z") + L("M4 11l3-4h10l3 4") + A("M10 17v-4l5-1v4") + C(9, 17, 1, true) + C(14, 16, 1, true),
  siren: L("M7 18v-5a5 5 0 0 1 10 0v5z") + L("M5 18h14v3H5z") + A("M12 5V2M5 8 3 6M19 8l2-2"),
  flare: L("M9 20c0-5 .5-9 3-9s3 4 3 9z") + L("M7.500 20h9") + A("M12 9c-2-2 0-3 0-6 2 2 3 4 0 6zM6 9 4.500 7M18 9l1.500-2"),
  // gadgets
  caltrops: L("M12 5v7l-6 5M12 12l6 5") + C(12, 12, 1.500, true) + L("M4 8l2 2M20 8l-2 2"),
  firebomb: L("M9 9h6v2l2 4v5H7v-5l2-4z") + L("M10 9V6h4v3") + A("M12 6c-1.500-1.500 0-2.500 0-4 1.500 1.300 2 2.700 0 4"),
  smoke: L("M8 13h8v8H8z") + L("M10 13v-2h4v2") + A("M7 9a2.500 2.500 0 0 1 2-4 3.500 3.500 0 0 1 6.500 0A2.500 2.500 0 0 1 17 9"),
  barricade: L("M4 7l16 3M4 12l16-2M4 17l16-3") + L("M7 5v15M17 5v15"),
  mine: L("M4 17a8 5 0 0 1 16 0z") + L("M3 17h18v2H3z") + C(12, 10, 1.500, true) + A("M12 6V4M8 7 7 5.500M16 7l1-1.500"),
  medkit: L("M4 8h16v11H4z") + L("M9 8V5h6v3") + A("M12 10.500v6M9 13.500h6"),
  // gear slots
  tool: L("M14 6a4 4 0 0 0-5 5l-6 6 3 3 6-6a4 4 0 0 0 5-5l-2.500 2.500-3-3z"),
  tool2: L("M5 4l7 7M4 7l3-3") + L("M19 4 6 17l-2 3 3-2L20 5z") + L("M14 14l5 5"),
  bell: L("M12 3v2M6 17c1.500-2 1-4 1.500-7a4.500 4.500 0 0 1 9 0c.5 3 0 5 1.500 7z") + C(12, 20, 1.500, true),
  coat: L("M8 3 4 6l1 15h5V10M16 3l4 3-1 15h-5V10") + L("M8 3l4 5 4-5") + C(12, 13, .800, true) + C(12, 17, .800, true),
  boots: L("M7 3h6v10l6 3v4H7z") + L("M7 17h12") + A("M13 6h-3M13 9h-3"),
  charm: L("M8 3c0 5 1 6 4 8 3-2 4-3 4-8") + C(12, 16, 4.500) + C(12, 16, 1.300, true),
  // depot
  workshop: L("M3 20V10l6-4v4l6-4v4l6-4v14z") + A("M7 15h2M12 15h2M17 15h1"),
  foundry: L("M5 20h14M7 20l1-8h8l1 8") + L("M10 12V5h4v7") + A("M12 3V1.500M15 4l1.500-1M9 4 7.500 3"),
  infirmary: L("M4 20V9l8-5 8 5v11z") + A("M12 10v6M9 13h6"),
  mast: L("M12 8v13M8 21l4-9 4 9M9.500 17h5") + C(12, 6, 1.500, true) + A("M7.500 9.500a5 5 0 0 1 0-7M16.500 9.500a5 5 0 0 0 0-7"),
  greenhouse: L("M4 20V11l8-6 8 6v9z") + L("M4 12h16M12 5v7") + A("M12 20v-5c-3 0-3-2-3-2M12 16c3 0 3-2 3-2"),
  bunkhouse: L("M3 5v15M21 11v9M3 16h18M3 11h18v5") + C(7, 8.500, 1.600, true) + L("M3 6h9v5"),
  // guild rooms
  armory: L("M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6z") + A("M9 14l6-6M9 8l6 6"),
  belltower: L("M7 21V9l5-6 5 6v12z") + L("M10 13a2 2 0 0 1 4 0v3h-4z") + C(12, 17.500, .800, true),
  hallfoundry: L("M3 9h12l5 3h-5v2l2 5H8l2-5V12C6 12 4 11 3 9z") + A("M17 5l2 2M20 4v2"),
  library: L("M4 5c3-1 6 0 8 2 2-2 5-3 8-2v14c-3-1-6 0-8 2-2-2-5-3-8-2z") + L("M12 7v14") + A("M7 10l2 .5M7 13.500l2 .5"),
  kitchen: L("M5 10h14l-1 9H6z") + L("M3 10h18") + A("M9 7c-1-1.500 1-2 0-4M14 7c-1-1.500 1-2 0-4"),
  maproom: L("M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2z") + L("M9 4v14M15 6v14") + C(12, 11, 1.300, true),
  trophies: L("M7 4h10v5a5 5 0 0 1-10 0z") + L("M7 5H4c0 3 1 5 4 5M17 5h3c0 3-1 5-4 5M12 14v4M8 20h8") + A("M12 6v3"),
  // find families
  quiet: L("M4 13c0-6 4-9 8-9s8 3 8 7c0 4-3 4-4 7-1 2-4 3-6 1") + A("M4 4l16 16"),
  loud: L("M4 9h4l6-5v16l-6-5H4z") + A("M17 9a4 4 0 0 1 0 6M19.500 6.500a8 8 0 0 1 0 11"),
  fire: L("M12 3c1 4 6 6 6 11a6 6 0 0 1-12 0c0-3 2-4 2-7 2 1 3 2 3 4 1-2 2-4 1-8z") + A("M12 19a2.500 2.500 0 0 1-2-4l2-2 2 2a2.500 2.500 0 0 1-2 4z"),
  volt: L("M13 2 5 14h6l-1 8 9-13h-6z"),
  grit: L("M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6z") + A("M8 12l3 3 5-6"),
  // jobs
  power: L("M6 3h12v18H6z") + L("M9 7h6M9 17h6") + A("M12.500 9 10 13h4l-2.500 3"),
  escort: C(8, 7, 2.500) + C(16.500, 8.500, 2, true) + L("M4 20c0-5 1-8 4-8s4 3 4 8M14 20c0-4 .5-7 2.500-7S20 16 20 20"),
  vault: L("M4 4h16v16H4z") + C(12, 12, 4) + C(12, 12, 1, true) + L("M12 8v2M12 14v2M8 12h2M14 12h2M7 20v1.500M17 20v1.500"),
  cell: L("M7 6h10v15H7z") + L("M10 6V3h4v3") + A("M12.500 9 10 13.500h4L11.500 18"),
  nest: L("M4 18c0-5 3-6 4-9 1 2 2 2 2 4 1-4 3-5 4-9 1 4 4 5 4 9 2 1 2 3 2 5z") + C(12, 16, 1.300, true),
  still: L("M6 17c1.500-2 1-4 1.500-7a4.500 4.500 0 0 1 9 0c.5 3 0 5 1.500 7z") + A("M3 7l2 1.500M21 7l-2 1.500M3 13h2M19 13h2"),
  gather: C(12, 12, 3, true) + C(5, 6, 1.500) + C(19, 6, 1.500) + C(5, 18, 1.500) + C(19, 18, 1.500) + L("M6.500 7.300 9 9.500M17.500 7.300 15 9.500M6.500 16.700 9 14.500M17.500 16.700 15 14.500"),
  hunt: C(12, 12, 7) + L("M12 2v5M12 17v5M2 12h5M17 12h5") + C(12, 12, 1.500, true),
  boss: L("M5 11a7 7 0 0 1 14 0c0 3-1 4-2 5v4H7v-4c-1-1-2-2-2-5z") + C(9.500, 11.500, 1.500, true) + C(14.500, 11.500, 1.500, true) + L("M10.500 20v-2.500M13.500 20v-2.500"),
  endless: L("M12 3a9 9 0 1 0 9 9 7 7 0 0 1-9-9z") + A("M17 4v3M15.500 5.500h3"),
  // materials
  scrap: L("M4 14l4-9 7 2 5 6-4 7-8-1z") + A("M9 10l4 1 1 4"),
  bronze: L("M6 9h12l3 8H3z") + L("M6 9l2-3h8l2 3") + A("M9 13h6"),
  meds: L("M8 9h8v12H8z") + L("M7 5h10v4H7z") + A("M12 12v6M9 15h6"),
  core: L("M12 3l8 5v8l-8 5-8-5V8z") + C(12, 12, 3, true),
  marks: C(12, 12, 8) + L("M9 16c1-1 .5-3 1-5a2 2 0 0 1 4 0c.5 2 0 4 1 5z") + A("M12 7.500V6.500"),
  // interface
  ride: L("M6 4h12v13H6z") + L("M6 11h12M4 20l3-3M20 20l-3-3") + C(9, 14, .900, true) + C(15, 14, .900, true),
  gear: L("M8 3 4 6l1 15h14l1-15-4-3-4 4z") + A("M12 11v7"),
  bench: L("M2 8h6V6h13c0 4-3 5-6 6v3h3v4H7v-4h3v-3c-4 0-7-1-8-4z") + A("M12 2.500 14 .8M16 3l2-1.200"),
  depot: L("M3 21V9l9-6 9 6v12") + L("M7 21v-9h10v9") + A("M7 15h10M7 18h10"),
  guild: L("M5 3h14v12l-7 6-7-6z") + A("M9 13c1-1 .5-2 1-4a2 2 0 0 1 4 0c.5 2 0 3 1 4z"),
  boards: L("M9 21V8h6v13M3 21v-7h6M21 21V11h-6") + A("M12 3v2.500M10.500 4.200h3"),
  heart: L("M12 20C5 15 3 12 3 8.500A4.500 4.500 0 0 1 12 7a4.500 4.500 0 0 1 9 1.500C21 12 19 15 12 20z"),
  health: L("M12 20C5 15 3 12 3 8.500A4.500 4.500 0 0 1 12 7a4.500 4.500 0 0 1 9 1.500C21 12 19 15 12 20z") + A("M7 11h3l1.500-2.500L13 13l1-2h3"),
  damage: L("M5 19 17 7M14 5l5 5") + A("M19 5l2-2M4 15l5 5"),
  stir: L("M6 16c1.500-2 1-4 1.500-6.500a4.500 4.500 0 0 1 9 0C17 12 16.500 14 18 16z") + A("M3 8c0-2 1-3 2-4M21 8c0-2-1-3-2-4"),
  noise: C(12, 12, 2, true) + L("M8 8a6 6 0 0 0 0 8M16 8a6 6 0 0 1 0 8M5 5a10 10 0 0 0 0 14M19 5a10 10 0 0 1 0 14"),
  dash: L("M13 5l7 7-7 7") + A("M3 8h7M5 12h9M3 16h7"),
  swap: L("M4 8h14l-3-3M20 16H6l3 3"),
  bag: L("M6 9h12l1.500 9a2.500 2.500 0 0 1-2.500 3H7a2.500 2.500 0 0 1-2.500-3zM9 9V7a3 3 0 0 1 6 0v2") + A("M8.500 14h7M12 12.500v3"),
  setoff: C(12, 12, 4) + A("M12 3v3M12 18v3M3 12h3M18 12h3M6 6l2 2M16 16l2 2M18 6l-2 2M8 16l-2 2"),
  hold: L("M7 11V6a1.500 1.500 0 0 1 3 0v4V4.500a1.500 1.500 0 0 1 3 0V10V6a1.500 1.500 0 0 1 3 0v7c0 5-2 8-5.500 8C7 21 6 18 4 14c1-1.500 2-1 3 0"),
  map: L("M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2z") + L("M9 4v14M15 6v14"),
  lock: L("M6 11h12v9H6z") + L("M8.500 11V8a3.500 3.500 0 0 1 7 0v3") + C(12, 15.500, 1.200, true),
  check: L("M4 12.500 9.500 18 20 6.500"),
  close: L("M5 5l14 14M19 5 5 19"),
  back: L("M15 4l-8 8 8 8"),
  next: L("M9 4l8 8-8 8"),
  up: L("M12 20V5M5.500 11.500 12 5l6.500 6.500"),
  plus: L("M12 5v14M5 12h14"),
  settings: L("M4 7h9M17 7h3M4 17h3M11 17h9") + C(15, 7, 2, true) + C(9, 17, 2, true),
  store: L("M4 10h16l-1 11H5z") + L("M3 6h18v4H3z") + A("M9 14a3 3 0 0 0 6 0"),
  contract: L("M6 3h9l4 4v14H6z") + L("M15 3v4h4") + A("M9 12h6M9 16h4"),
  clock: C(12, 12, 8) + A("M12 7v5l3.500 2"),
  trophy: L("M7 4h10v5a5 5 0 0 1-10 0z") + L("M7 5H4c0 3 1 5 4 5M17 5h3c0 3-1 5-4 5M12 14v4M8 20h8"),
  person: C(12, 8, 4) + L("M4 21c0-5 3-8 8-8s8 3 8 8"),
  flag: L("M6 21V3M6 4h12l-3 4 3 4H6"),
  swords: L("M5 4l11 11M19 4 8 15") + L("M13 18l5-5M11 18l-5-5") + A("M16.500 16.500 20 20M7.500 16.500 4 20"),
  star: L("M12 3l2.700 5.700 6.300.8-4.600 4.300 1.200 6.200L12 17l-5.600 3 1.200-6.200L3 9.500l6.300-.8z"),
  tram: L("M6 4h12v13H6z") + L("M6 11h12M9 17l-3 4M15 17l3 4M9 2h6") + C(9, 14, .900, true) + C(15, 14, .900, true),
  replay: L("M5 12a7 7 0 1 0 2-5M5 4v4h4") + A("M10.500 9.500v5l4-2.500z"),
};
export type IconName = keyof typeof ICONS;
/** Markup for an icon. size in pixels. Decorative by default: pass a label when it stands alone. */
export function icon(name: string, size = 24, label = ""): string {
  const body = ICONS[name] ?? ICONS.charm;
  return `<svg class="ic" viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" ${label ? `role="img" aria-label="${label.replace(/"/g, "")}"` : 'aria-hidden="true"'}>${body}</svg>`;
}
export const iconNames = (): string[] => Object.keys(ICONS);
