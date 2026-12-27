"""Place loops, stereo, 16 seconds each. AMB[name] = (signal, average loudness target)."""
from lib import *
import sfx as X

AMB = {}
L = 16.0


def st_noise(slope, lo, hi, width=.6):
    a, b, c = loop_noise(L, slope, lo, hi), loop_noise(L, slope, lo, hi), loop_noise(L, slope, lo, hi)
    return np.vstack([c * (1 - width) + a * width, c * (1 - width) + b * width])


def wsvf(x, fc, q, mode="lp"):
    """Moving filter on a loop: run it twice round so the seam settles."""
    y = svf(np.tile(x, 2), np.tile(fc, 2), q, mode)
    return y[len(x):]


def wind(lo, hi, q, cyc=(1, 2, 3, 5, 8), slope=-.5):
    out = []
    g = loop_lfo(L, cyc, .15, 1)
    for _ in range(2):
        n = loop_noise(L, slope, 60, 9000)
        g2 = np.roll(g, int(RNG.uniform(0, .4) * SR))
        out.append(wsvf(n, lo + (hi - lo) * g2 ** 1.4, q, "bp") * (.25 + .75 * g2))
    return np.vstack(out)


def put(name, y, db, sec=1.4, wet=.2, dark=3500):
    AMB[name] = (np.vstack([hp(np.tile(c, 3), 45)[len(c):2 * len(c)] for c in verb_loop(y, sec, wet, dark, 12)]), db)


def build():
    seed(77)
    n = N(L)
    # Old Town: wind down alleys, a shutter, a far bell
    y = wind(260, 900, 2.2) * 1.5 + wind(900, 1900, 7, (2, 3, 5)) * .5 + st_noise(-.9, 40, 260) * .9
    for tt in (3.1, 3.55, 10.7):
        place(y, pan(X.modes(.5, [(184, 1, .06), (402, .7, .04), (770, .4, .02)]), .5), tt, .35, True)
    place(y, pan(lp(bell(6, X.D3, 5, .8, .1), 1100), -.5), 7.0, .16, True)
    put("oldtown", y, -31, 2.4, .35)
    # The Rows: crickets, dry leaves, a loose sheet
    y = wind(300, 700, 1.2) * .9 + st_noise(-.8, 50, 300) * .5
    for f, rate, p, g in ((4120, 13, -.6, .12), (4630, 17, .55, .09), (3710, 15, .1, .06)):
        tt = 0.0
        while tt < L - .3:
            for k in range(3 if RNG.uniform() < .85 else 5):
                w = np.sin(TAU * f * T(.026)) * np.hanning(N(.026))
                place(y, pan(w, p), tt + k / rate / 2.2, g * RNG.uniform(.7, 1), True)
            tt += RNG.choice([.42, .42, .42, .84, 1.3])
    for _ in range(4):
        place(y, pan(X.grains(1.2, 40, 1800, 8000, .008, None, .3), RNG.uniform(-.8, .8)), RNG.uniform(0, L), .5, True)
    put("rows", y, -32, .8, .12, 5000)
    # Port: slow water, groaning steel, a buoy bell
    y = wind(180, 520, 1.1, (1, 2, 3)) * .8
    sw = loop_lfo(L, (3, 4, 7), .1, 1)
    y += st_noise(-.55, 250, 3500, .8) * np.vstack([sw, np.roll(sw, N(.9))]) * .5
    for tt, f, p in ((2.2, 92, -.6), (9.4, 71, .6), (13.0, 118, .1)):
        s = 2.6
        g = svf(saw(s, f * (1 + .05 * np.sin(TAU * .6 * T(s)) + .02 * np.sin(TAU * 7 * T(s)))), 700 + 300 * np.sin(TAU * .4 * T(s)), 6, "bp") * curve(s, [(0, 0), (.8, 1), (1.7, .6), (s, 0)])
        place(y, pan(g, p), tt, .28, True)
    for tt in (5.2, 6.35, 12.1):
        place(y, pan(lp(bell(3, X.G4, 2.4, .9, .2), 2600), .7), tt, .11, True)
    for _ in range(9):
        place(y, pan(X.grains(.5, 12, 300, 1600, .02, .12, .5), RNG.uniform(-1, 1)), RNG.uniform(0, L), .4, True)
    put("port", y, -30, 2.6, .35, 2600)
    # Switchyard: transformer hum, rails ticking as they cool
    y = np.vstack([sum(g * np.sin(TAU * f * T(L) + RNG.uniform(0, 6)) for f, g in ((60, .5), (120, .55), (180, .16), (240, .22), (360, .12), (480, .06))) for _ in range(2)]) * loop_lfo(L, (2, 3), .75, 1) * .35
    y += wind(240, 760, 1.6) * .9 + st_noise(-.8, 50, 400) * .4
    for _ in range(16):
        f = RNG.uniform(1700, 3400)
        place(y, pan(modes(.5, [(f, 1, .09), (f * 1.51, .6, .06), (f * 2.3, .4, .04)]), RNG.uniform(-.9, .9)), RNG.uniform(0, L), RNG.uniform(.02, .07), True)
    put("switchyard", y, -31, 2.0, .35, 3500)
    # Pinewood: wind through needles, two owls
    g = loop_lfo(L, (1, 2, 3, 5), .2, 1)
    y = np.vstack([wsvf(loop_noise(L, -.25, 200, 12000), 900 + 2600 * np.roll(g, k) ** 1.5, .6, "bp") * np.roll(g, k) for k in (0, N(.35))]) * 1.0 + st_noise(-.9, 50, 300) * .5
    def hoot(f, sec):
        t = T(sec)
        return np.sin(TAU * np.cumsum(f * (1 - .03 * t / sec + .01 * np.sin(TAU * 5 * t))) / SR) * curve(sec, [(0, 0), (.06, 1), (sec * .7, .7), (sec, 0)]) + .1 * bp(noise(sec), f * .8, f * 3) * curve(sec, [(0, 0), (.06, 1), (sec, 0)])
    for t0, f, p, gg in ((2.0, 392, -.7, .22), (9.0, 349, .75, .14)):
        for dt, s in ((0, .22), (.42, .18), (.68, .62), (1.5, .3)):
            place(y, pan(hoot(f, s), p), t0 + dt, gg, True)
    for _ in range(3):
        place(y, pan(modes(.2, [(420, 1, .02), (950, .7, .012), (1800, .4, .006)]), RNG.uniform(-1, 1)), RNG.uniform(0, L), .18, True)
    put("pinewood", y, -31, 1.8, .3, 3800)
    # Galleria: dead air conditioning, drips, a tune the speakers half remember
    y = np.vstack([sum(g2 * np.sin(TAU * f * T(L) + RNG.uniform(0, 6)) for f, g2 in ((50, .4), (100, .4), (150, .2), (300, .1), (450, .06))) for _ in range(2)]) * .28
    y += st_noise(-.7, 60, 900, .5) * .8
    for _ in range(9):
        f = RNG.uniform(900, 1700)
        d = sine(.12, f * (1 + .5 * T(.12) / .12)) * exp(.12, .025, .002)
        place(y, pan(d, RNG.uniform(-.9, .9)), RNG.uniform(0, L), RNG.uniform(.08, .2), True)
    for k, f in enumerate((X.D5, X.A4, X.F4, X.G4, X.C5, X.A4, X.F4, X.D4)):
        nt = bp(felt_piano(1.6, f, .8), 500, 2300)
        place(y, pan(nt, -.2), 4 + k * 1.0 + RNG.uniform(-.03, .03), .22, True)
    put("galleria", y, -31, 3.2, .55, 3600)
    # weather
    y = st_noise(-.12, 500, 14000, .9) * .8 + st_noise(-.6, 80, 700) * .6 * loop_lfo(L, (2, 3, 5), .7, 1)
    for _ in range(420):
        k = RNG.uniform(.003, .012)
        f = RNG.uniform(1200, 5200)
        place(y, pan(modes(k * 4, [(f, 1, k)]), RNG.uniform(-1, 1)), RNG.uniform(0, L), RNG.exponential(.09), True)
    put("rain", y, -29, .7, .12, 5000)
    y = wind(420, 1500, 3.2, (1, 2, 3, 5, 7)) * 1.6 + wind(1500, 2900, 9, (2, 3, 5)) * .7 + st_noise(.05, 3000, 13000, .9) * .25 * loop_lfo(L, (3, 5, 8), .3, 1) + st_noise(-.9, 40, 300) * .9
    put("blizzard", y, -28, 1.6, .2)
    y = np.zeros((2, n))
    for k in range(6):
        c = TAU * (k + 1) / L
        f = (X.D3, X.F3, X.A3, X.D4, 233.1, X.A4)[k] * (1 + .004 * np.sin(c * T(L)))
        ph = np.cumsum(f) / SR
        ph *= round(ph[-1]) / ph[-1]
        y += pan(np.sin(TAU * ph) * loop_lfo(L, (1, 2, 3), 0, 1), RNG.uniform(-.9, .9)) * .16
    y += np.vstack([wsvf(loop_noise(L, -.3, 200, 9000), loop_lfo(L, (5, 7, 11), 700, 2600), 5, "bp") for _ in range(2)]) * loop_lfo(L, (4, 6, 9), .1, 1) * .5
    put("spores", y, -32, 2.6, .5, 3500)
    return AMB
