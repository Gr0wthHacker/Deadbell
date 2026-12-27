/** Loaded only inside the Android app: back button, leaving and coming back, the splash, and the screen staying on in a fight. */
import { App } from "@capacitor/app";
import { registerPlugin } from "@capacitor/core";
import { SplashScreen } from "@capacitor/splash-screen";

const Screen = registerPlugin<{ awake(o: { on: boolean }): Promise<void> }>("Screen");
const play = document.getElementById("play")!;
let on = false;
const awake = () => { const want = !play.hidden && !document.hidden; if (want !== on) { on = want; void Screen.awake({ on }).catch(() => {}); } };
new MutationObserver(awake).observe(play, { attributes: true, attributeFilter: ["hidden"] });
document.addEventListener("visibilitychange", awake); awake();

/** main.ts answers true when it closed something. False means there is nothing left to go back to. */
void App.addListener("backButton", () => { const back = (window as unknown as { deadbellBack?: () => boolean }).deadbellBack; if (!back?.()) void App.minimizeApp(); });
// Android may end the app without another word once it is in the background, so the save is written on the way out
void App.addListener("pause", () => { dispatchEvent(new Event("pagehide")); });
void App.addListener("resume", () => { dispatchEvent(new Event("resize")); });
// the page's own loading screen has the same color, so the hand-over does not show
requestAnimationFrame(() => requestAnimationFrame(() => void SplashScreen.hide().catch(() => {})));
