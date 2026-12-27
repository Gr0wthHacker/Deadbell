import type { BoardId, Provider } from "../../core/boards";
import type { Guild } from "../../core/guild";
import type { HallBonus, Save } from "../../core/meta";
import type { StartOptions } from "../../core/route";

export type ScreenId = "home" | "lines" | "gear" | "item" | "depot" | "ringers" | "power" | "guild" | "findguild" | "members" | "guildset" | "events" | "war" | "raid" | "boards" | "contracts" | "store" | "settings" | "profile";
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
  badge?(id: ScreenId): boolean;
  /** Null until a store is connected. */
  shop?: { price(id: string): string | null; buy(id: string): Promise<string> } | null;
}
