/** More street plans. Each draws on a Draft like the ones in places.ts. */
import type { Draft } from "./zone";

export const PLANS: Record<string, (d: Draft) => void> = {};
