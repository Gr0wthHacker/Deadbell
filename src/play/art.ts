/** Small drawn pictures the play screen needs beside the rendered ones: bells, hazards, a hand, keys. */
import { h, ic } from "../ui/screens/dom";
import { hasPic, pic } from "../ui/pics";

const svg = (body: string, vb = "0 0 48 48", cls = "") => { const t = document.createElement("span"); t.className = `art ${cls}`; t.innerHTML = `<svg viewBox="${vb}" width="100%" height="100%" aria-hidden="true">${body}</svg>`; return t; };
/** A rendered picture. Until it is there, or if it can't load, the line icon stands in. */
export function thing(name: string, size: number, icon: string): HTMLElement {
  const i = pic(name, size); i.style.width = i.style.height = `${size}px`; const t = h("span.th", null, i, ic(icon, Math.round(size * 0.72))); i.onerror = () => t.classList.add("nopic"); return t;
}
/** The emblem of a find: its rendered picture, or the family's line icon when there is none. */
export const findArt = (id: string, fam: string, size: number): HTMLElement => (hasPic(`find_${id}`) ? thing(`find_${id}`, size, fam) : ic(fam, Math.round(size * 0.6)));
const BELL = "M14 3.2a2 2 0 0 1 4 0c4.200 1 6.600 4.600 6.900 9.400.3 5 1.100 7.400 3.600 9.900H3.500c2.500-2.500 3.300-4.900 3.600-9.900C7.400 7.800 9.800 4.200 14 3.200z";
const bell = (a: string, b: string, line: string, shine: string) => `<circle cx="16" cy="25" r="3.400" fill="${b}" stroke="${line}" stroke-width="1.300"/><path d="${BELL}" fill="${a}" stroke="${line}" stroke-width="1.600"/><path d="M4.800 20.500h22.400" stroke="${b}" stroke-width="2"/><path d="M11.500 8c-1.600 2-1.600 5-1.800 9" stroke="${shine}" stroke-width="2.200" fill="none" stroke-linecap="round"/>`;
/** One of the five Stir bells: a dark one with a bright one rising inside it. */
export const stirBell = () => h("i", null, svg(bell("#33413f", "#26312f", "#0c1413", "#5d6e6a"), "0 0 32 30", "dk"), h("em", null, svg(bell("#f3b03c", "#b9741c", "#3a1d03", "#fff0bd"), "0 0 32 30")));
const HAZ: Record<string, string> = {
  drum: `<path d="M12 10v29c0 6 24 6 24 0V10z" fill="#c8381f"/><path d="M12 10v29c0 2 3 3.500 6 4V13z" fill="#e8583a"/><ellipse cx="24" cy="10" rx="12" ry="4.500" fill="#f08a6a"/><ellipse cx="24" cy="10" rx="8" ry="2.600" fill="#7c1c0c"/><path d="M12 19c0 6 24 6 24 0M12 30c0 6 24 6 24 0" stroke="#7c1c0c" stroke-width="2" fill="none"/><path d="M25 22c1 3 4 4 4 8a5 5 0 0 1-10 0c0-3 2-3 2-5 1 .5 1.500 1 2 2 1-1 2-3 2-5z" fill="#ffd98a"/>`,
  car: `<path d="M5 33V24l5-2 5-9h18l6 9 4 2v9z" fill="#4c8fae"/><path d="M12 22l4-7h7v7zM25 22v-7h7l4 7z" fill="#cfeaf2"/><path d="M5 28h38v6H5z" fill="#2d6079"/><circle cx="14" cy="35" r="5" fill="#14191a"/><circle cx="34" cy="35" r="5" fill="#14191a"/><circle cx="14" cy="35" r="2" fill="#9aa"/><circle cx="34" cy="35" r="2" fill="#9aa"/><path d="M24 2l2.500 6L33 6l-3 5 4 2H14l4-2-3-5 6.500 2z" fill="#ffb03a"/>`,
  alarm: `<path d="M5 37V28l5-2 5-9h18l6 9 4 2v9z" fill="#4c8fae"/><path d="M12 26l4-7h7v7zM25 26v-7h7l4 7z" fill="#cfeaf2"/><path d="M5 32h38v6H5z" fill="#2d6079"/><circle cx="14" cy="39" r="5" fill="#14191a"/><circle cx="34" cy="39" r="5" fill="#14191a"/><path d="M17 12a10 10 0 0 1 14 0M12.500 8a16 16 0 0 1 23 0" stroke="#ffc25a" stroke-width="3" fill="none" stroke-linecap="round"/>`,
  oil: `<path d="M7 36c0-5 8-4 11-7s10-3 13 0 10 2 10 7-8 7-17 7S7 41 7 36z" fill="#11181c"/><path d="M13 36c2-2 6-1 8-3" stroke="#6b8aa0" stroke-width="2.500" fill="none" stroke-linecap="round"/><path d="M25 5c1 6 9 9 9 17a9.500 9.500 0 0 1-19 0c0-5 3-6 3-10 3 1 4 3 4.500 6C25 15 26 10 25 5z" fill="#f0642c"/><path d="M25 16c.5 3 4 4.500 4 8a4.500 4.500 0 0 1-9 0c0-3 3-4 5-8z" fill="#ffd070"/>`,
  crane: `<path d="M24 2v14M24 14l-13 9M24 14l13 9" stroke="#d9c79a" stroke-width="2.500" fill="none"/><path d="M7 23h34v14H7z" fill="#c78a2c"/><path d="M7 23h34v4H7z" fill="#efb557"/><path d="M13 27v10M19 27v10M25 27v10M31 27v10M37 27v10" stroke="#8a5a14" stroke-width="2"/><path d="M14 41l4 5 4-5zM26 41l4 5 4-5z" fill="#f0694a"/>`,
  gas: `<path d="M6 33h14V21h8v12h4" stroke="#8fa09a" stroke-width="7" fill="none"/><circle cx="24" cy="15" r="8" fill="none" stroke="#d6452a" stroke-width="4"/><path d="M24 7v16M16 15h16" stroke="#d6452a" stroke-width="3"/><path d="M31 33c5-6 8-3 14-8-1 5 1 6-1 11-3 5-9 4-13 1z" fill="#ffab3c"/>`,
  fall: `<path d="M10 42h12V24h-4V12a6 6 0 0 0-12 0" fill="none" stroke="#8fa09a" stroke-width="3"/><g transform="rotate(52 14 40)"><path d="M10 40V20h8v20z" fill="#7a5230"/><path d="M14 2l11 14h-6l7 9H2l7-9H3z" fill="#3f8a58"/></g><path d="M30 8a20 20 0 0 1 13 16M43 24l-6-3M43 24l2-6" stroke="#ffb84a" stroke-width="3.500" fill="none" stroke-linecap="round"/>`,
  hydrant: `<path d="M17 20h14v20H17zM14 40h20v5H14zM15 16h18v5H15z" fill="#c8381f"/><path d="M18 16a6 6 0 0 1 12 0z" fill="#e8583a"/><path d="M11 25h6v8h-6zM31 25h6v8h-6z" fill="#8f2413"/><path d="M24 11C22 5 15 3 9 8M24 11c2-6 9-8 15-3M24 11V2" stroke="#8fd4f0" stroke-width="3.500" fill="none" stroke-linecap="round"/>`,
};
export const hazard = (k: string) => svg(HAZ[k] ?? HAZ.drum, "0 0 48 48", "haz");
/** a pointing hand, the finger tip at 20,4 */
export const hand = () => svg(`<path d="M17 6.500a3.500 3.500 0 0 1 7 0V20l2-.5a3 3 0 0 1 3.500 1.200 3 3 0 0 1 4.500.8 3 3 0 0 1 4.300 2.300c.7 5 .2 10-2.300 14.200V44H20c-2-4-6-8-9.500-12.500-1.800-2.500 1-5.500 3.700-3.700L17 30z" fill="#fff3dc" stroke="#33200f" stroke-width="2.200" stroke-linejoin="round"/><path d="M24 20v6M29.500 21v5M34 22.500v4" stroke="#33200f" stroke-width="1.800" stroke-linecap="round"/><path d="M19 38h17v6H20z" fill="#1f7463"/>`, "0 0 48 48", "hand");
export const key = (t: string) => h("kbd", null, t);
/** a mouse with the button to press lit */
export const mouse = (right = false) => svg(`<path d="M14 6h20a4 4 0 0 1 4 4v18a14 14 0 0 1-28 0V10a4 4 0 0 1 4-4z" fill="#f5e7c9" stroke="#33200f" stroke-width="2.500"/><path d="${right ? "M38 21V10a4 4 0 0 0-4-4H24v15z" : "M10 21V10a4 4 0 0 1 4-4h10v15z"}" fill="#e2701c" stroke="#33200f" stroke-width="2.500"/>`, "0 0 48 48", "mouse");
