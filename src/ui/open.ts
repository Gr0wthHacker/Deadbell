/** The part of the page left open for the 3D set, as shares of the window: left, top, right, bottom. Measured with the page at its top, so scrolling never moves the camera. Null when it is too small to show anyone. */
export type Open = [number, number, number, number];
export function openArea(b: { left: number; top: number; right: number; bottom: number }, w: number, h: number, scrolled = 0): Open | null {
  if (!(w > 0 && h > 0)) return null; const pad = 6, l = Math.max(0, b.left) + pad, r = Math.min(w, b.right) - pad, t = Math.max(0, b.top + scrolled) + pad, m = Math.min(h, b.bottom + scrolled) - pad;
  return r - l < 70 || m - t < 90 ? null : [l / w, t / h, r / w, m / h];
}
