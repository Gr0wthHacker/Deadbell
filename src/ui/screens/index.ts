import type { App, ScreenId } from "./app";
import { mountDepot, mountGear, mountItem } from "./depot";
import { DEPOT } from "../../core/meta";
import { mountRingers } from "./ringers";
import { RINGER_IDS, type RingerId } from "../../core/data";
import { mountBench } from "./bench";
import { mountPress } from "./press";
import { mountBook, mountLandmarks } from "./book";
import { mountBoards, mountEvents } from "./boards";
import { mountFindGuild, mountGuild, mountGuildSet, mountMembers, mountRaid, mountWar } from "./guild";
import { mountContracts, mountHome, mountLines, mountPower } from "./play";
import { mountGuide } from "./guide";
import { mountPeople } from "./people";
import { mountShop } from "./shop";
import { mountSides } from "./sides";
import { mountDeep } from "./deep";
import { mountSeason } from "./season";
import { mountStore } from "./store";
import { mountWardrobe } from "./wardrobe";
import { mountProfile, mountSettings } from "./you";

export { mountHaul, mountRoute } from "./play";
export { mountRingers } from "./ringers";
export { mountPeople } from "./people";
export type { App, ScreenId } from "./app";
/** Draws a screen into root. Everything on it is replaced. */
export function mount(root: HTMLElement, app: App, id: ScreenId = "home", arg?: unknown): void {
  switch (id) {
    case "home": return mountHome(root, app);
    case "lines": return mountLines(root, app, arg);
    case "gear": return mountGear(root, app);
    case "item": return mountItem(root, app, arg as number);
    case "depot": return mountDepot(root, app, DEPOT.find((d) => d.id === arg)?.id ?? null);
    case "ringers": return mountRingers(root, app, typeof arg === "string" && (RINGER_IDS as string[]).includes(arg) ? (arg as RingerId) : undefined);
    case "power": return mountPower(root, app);
    case "guild": return mountGuild(root, app);
    case "findguild": return void mountFindGuild(root, app);
    case "members": return mountMembers(root, app);
    case "guildset": return mountGuildSet(root, app);
    case "events": return void mountEvents(root, app);
    case "war": return mountWar(root, app, arg as number | undefined);
    case "raid": return mountRaid(root, app);
    case "boards": return void mountBoards(root, app, arg as any);
    case "contracts": return mountContracts(root, app);
    case "store": return mountStore(root, app, arg);
    case "season": return mountSeason(root, app, arg);
    case "wardrobe": return mountWardrobe(root, app, arg);
    case "settings": return mountSettings(root, app);
    case "profile": return mountProfile(root, app);
    case "book": return mountBook(root, app, arg as any);
    case "guide": return mountGuide(root, app, arg as string | undefined);
    case "shop": return mountShop(root, app);
    case "bench": return mountBench(root, app, arg);
    case "press": return mountPress(root, app);
    case "people": return mountPeople(root, app, arg);
    case "sides": return mountSides(root, app, arg);
    case "deep": return mountDeep(root, app, arg);
    case "landmarks": return mountLandmarks(root, app, arg as any);
  }
}
