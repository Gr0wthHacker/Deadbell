import type { Provider } from "../../core/boards";
import type { Guild } from "../../core/guild";
import type { HallBonus, Save } from "../../core/meta";
import type { StartOptions } from "../../core/route";

export type ScreenId = "home" | "lines" | "gear" | "item" | "depot" | "ringers" | "power" | "guild" | "findguild" | "members" | "war" | "raid" | "boards" | "contracts" | "store" | "settings" | "profile";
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
  badge?(id: ScreenId): boolean;
  /** Null until a store is connected. */
  shop?: { price(id: string): string | null; buy(id: string): Promise<string> } | null;
}
