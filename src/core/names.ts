/** Player and guild names: generated names, and a filter that folds look-alike letters before checking. */
import { Rng, hashStr } from "./rng";

const FIRST = ["Copper", "Iron", "Quiet", "Amber", "Harbor", "Rusty", "Silver", "Dusk", "North", "Paper", "Velvet", "Cinder", "Marble", "Willow", "Lantern", "Salt", "Brass", "Hollow", "Early", "Second", "Winter", "Cedar", "Slate", "Tidy"];
const SECOND = ["Finch", "Heron", "Badger", "Otter", "Moth", "Wren", "Hare", "Crane", "Beetle", "Lynx", "Raven", "Tern", "Marten", "Swift", "Pike", "Newt", "Kestrel", "Stoat", "Dove", "Fox", "Owl", "Vole", "Magpie", "Plover"];
export function generatedName(seed: number): string {
  const g = new Rng(seed, "name");
  return `${g.pick(FIRST)} ${g.pick(SECOND)} ${g.int(2, 99)}`;
}
const LOOKS: Record<string, string> = { "0": "o", "1": "i", "!": "i", "|": "i", "3": "e", "4": "a", "@": "a", "5": "s", "$": "s", "7": "t", "+": "t", "8": "b", "9": "g", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x", "у": "y", "і": "i", "ѕ": "s", "к": "k", "м": "m", "т": "t", "н": "h", "в": "b", "α": "a", "ε": "e", "ο": "o", "ι": "i", "κ": "k", "ν": "v", "ρ": "p", "τ": "t", "υ": "u" };
export function fold(raw: string): string {
  let s = raw.normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  s = [...s].map((c) => LOOKS[c] ?? c).join("").replace(/[^a-z]/g, "");
  return s.replace(/(.)\1+/g, "$1");
}
/** Stored shifted by 13 letters so the source does not read as a list of slurs. Matched anywhere in the folded name. */
const SHIFTED = "shpx fuvg phag ovgpu avttre avttn snttbg snt jurgr xvxr fcvpx puvax tbbx ergneq genaal qlxr jubber fyhg chffl pbpx qvpx gjng jnax nany nahf encr encvfg avtr puvyqzbyrfg crqb uvgyre anmv urvy xxx cbea cravf intvan phz obare gvggvr ovgpurf nffubyr onfgneq zveqn chgn chgb pbwbare zvreqn pnoeba znevpba creen wbqre culb pnenyub cbeen ohprgn zreqr chgnva rapphyr fnybcr arger svpxra uher fpurvffr sbgmr fpujhpugry arrtre xnmmb fgebamb iniinsnaphyb chggnan sebpvb xhejn cvmqn puhw fhxn oylng cvmqrp uhl mnyhcn xvyylbhefrys fhvpvqr furznyr gneq wvtnobb orn are cnxv xnssve envurq arteb".split(" ");
const WORDS = SHIFTED.map((w) => w.replace(/[a-z]/g, (c) => String.fromCharCode(((c.charCodeAt(0) - 97 + 13) % 26) + 97)).replace(/(.)\1+/g, "$1")).filter((w) => w.length >= 4 || w === "fag" || w === "cum" || w === "kkk");
const SHORT = new Set(["fag", "cum", "kkk", "k"]);
/** Ordinary words that contain a blocked one. */
const FINE = ["scunthorpe", "cocktail", "peacock", "hancock", "analyst", "analog", "canal", "grape", "drape", "scrape", "therapist", "cucumber", "document", "bastion", "dickens", "titanic", "perat", "reparat", "swank", "accumulat", "circumstance", "sukan", "computer", "computa", "reputa", "disputa", "amputa", "deputat", "snigger", "netherlands"].map((w) => w.replace(/(.)\1+/g, "$1"));
const STAFF = ["admin", "moderator", "deadbell", "support", "developer", "official", "practice", "bot", "par"];

export interface NameCheck { ok: boolean; name: string; why: string }
export function checkName(raw: string, max = 16): NameCheck {
  const name = raw.normalize("NFKC").replace(/\s+/g, " ").trim();
  const no = (why: string): NameCheck => ({ ok: false, name, why });
  if (name.length < 3) return no("Use at least 3 characters");
  if (name.length > max) return no(`Use ${max} characters or fewer`);
  if (!/^[\p{L}\p{N}][\p{L}\p{N} '\-.]*$/u.test(name)) return no("Use letters, numbers, spaces, dots and hyphens");
  if (/\d{5,}/.test(name.replace(/[ \-.]/g, ""))) return no("Leave out long numbers");
  if (/\.(com|net|org|gg|io|tv|me)\b/i.test(name)) return no("Leave out web addresses");
  const clean = (t: string) => { let f = fold(t); for (const w of FINE) f = f.split(w).join(""); return f; };
  const parts = name.toLowerCase().split(/[ \-.']/).filter(Boolean), words = parts.map(fold), f = clean(name);
  // letters spread out with spaces are read as one word; ordinary words are read one at a time
  const read = parts.some((w) => w.length <= 2 && /\D/.test(w)) ? [f, ...parts.map(clean)] : parts.map(clean);
  for (const w of WORDS) if (SHORT.has(w) ? words.includes(w) : read.some((t) => t.includes(w))) return no("Pick a different name");
  if (words.some((w) => STAFF.includes(w)) || STAFF.slice(0, 5).some((w) => f.includes(w))) return no("That name could be mistaken for staff or a practice player");
  return { ok: true, name, why: "" };
}
export function nameSeed(id: string): number { return hashStr("name|" + id); }
