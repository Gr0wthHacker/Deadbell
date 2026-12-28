/** Every press in the menus is answered by something soft: wood for a button, paper for a page or a switch, a little brass for the one that matters. Screens that make a sound of their own for a press are not talked over. */
interface Tapper { tap?(name: string, vol?: number): void }
export function pressName(b: Element): string { const c = b.classList; return c.contains("back") || b.getAttribute("aria-label") === "Back" || /^(close|not now|cancel)$/i.test(b.textContent?.trim() ?? "") ? "uiback" : b.hasAttribute("aria-pressed") || b.hasAttribute("aria-selected") || b.hasAttribute("aria-expanded") || b.getAttribute("role") === "switch" || b.getAttribute("role") === "tab" ? "uitab" : c.contains("main") ? "uiconfirm" : "uitap"; }
export function menuSound(root: HTMLElement, a: Tapper, only = "") {
  root.addEventListener("click", (e) => { const b = (e.target as Element | null)?.closest?.("button, [role=button], summary, input[type=checkbox]"); if (!b || (b as HTMLButtonElement).disabled || (only && !b.closest(only))) return; const n = pressName(b); setTimeout(() => a.tap?.(n), 0); }, true);
}
