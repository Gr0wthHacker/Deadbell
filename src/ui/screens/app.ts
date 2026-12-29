import type { BoardId, Provider } from "../../core/boards";
import type { Guild } from "../../core/guild";
import type { HallBonus, Save } from "../../core/meta";
import type { StartOptions } from "../../core/route";

export type ScreenId = "home" | "lines" | "gear" | "item" | "depot" | "ringers" | "power" | "guild" | "findguild" | "members" | "guildset" | "events" | "war" | "raid" | "boards" | "contracts" | "store" | "settings" | "profile" | "book" | "landmarks" | "guide" | "shop" | "season" | "wardrobe" | "bench" | "press" | "people" | "sides" | "deep";
/** The 3D set behind the screens. A screen that wants it adds class "see" to its .scr and calls view(). */
export interface StageApi {
  /** Moves the camera and dresses the set. focus is a building, room or ringer id; loot lists picture names to lay out. */
  view(v: "home" | "gear" | "ringers" | "depot" | "guild" | "haul" | "fitting", o?: { /** fitting: the look to show, owned or not */ look?: string; ringer?: string; /** fitting: the open part of the screen as shares of it: left, top, right, bottom */ area?: [number, number, number, number]; focus?: string; loot?: { pic: string; tier: number }[]; won?: boolean }): void;
  /** Where a building, hall room or ringer stands on screen, in CSS pixels. Null when out of view. */
  at(id: string): { x: number; y: number } | null;
  /** Called when the player taps something in the 3D set. */
  onPick: ((id: string) => void) | null;
  /** Turns the character by a drag, in pixels. */
  spin(dx: number): void;
  /** A short reaction: build = dust and sparks at focus, equip = character shows it, levelup, cheer. */
  play(what: "build" | "equip" | "levelup" | "cheer", id?: string): void;
}
/** What screens need from main.ts. */
export interface App {
  save: Save; provider: Provider; guild: Guild | null; hall: HallBonus;
  now(): number;
  go(id: ScreenId, arg?: unknown): void;
  /** Starts a run. Practice runs are not ranked and use no tries. */
  play(o: Omit<StartOptions, "now" | "hall">, practice?: boolean): void;
  /** Writes the save, and reloads guild and hall. */
  persist(): void;
  reload(): Promise<void>;
  toast(text: string): void;
  /** Applies text size, sound, colors and so on at once. */
  applySettings?(): void;
  /** Shows a kept run again. The Watch buttons appear only when this is set. Get the run from provider.replay(boardId, key, rowId). */
  watch?(boardId: BoardId, key: string, rowId: string): void;
  /** Makes an online record and moves this save to it. "" when it worked. The button appears only when this is set and the provider is not online. */
  goOnline?(): Promise<string>;
  /** Whether a tab has something new that has not been looked at. */
  badge?(id: ScreenId): boolean;
  /** Forgets every lesson and first meeting, so the next ride teaches again. */
  relearn?(): void;
  /** Plays a menu sound by its name in sfx.json. */
  sound?(name: string, o?: { vol?: number; rate?: number; delay?: number }): void;
  /** Plays one track of the soundtrack over and over, by its file without the ending, such as "mus_boss". null brings back the menu music. */
  music?(track: string | null): void;
  /** True the first time it is asked for k on this device, for cards that are shown once. */
  once?(k: string): boolean;
  stage?: StageApi | null;
  /** Null until a store is connected. */
  shop?: { price(id: string): string | null; buy(id: string): Promise<string> } | null;
}
