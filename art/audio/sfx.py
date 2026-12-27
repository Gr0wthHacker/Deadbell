"""Every short effect and every mono loop. SFX[name] = (signal, loudness target in dB)
LOOPS[name] = (signal that repeats exactly, loudness target)."""
from lib import *

SFX, LOOPS = {}, {}
# D minor pentatonic: D F G A C
D2, F2, G2, A2, C3, D3, F3, G3, A3, C4, D4, F4, G4, A4, C5, D5, F5, G5, A5, C6, D6, F6, G6, A6, C7, D7 = [
    440 * 2 ** ((m - 69) / 12) for m in (38, 41, 43, 45, 48, 50, 53, 55, 57, 60, 62, 65, 67, 69, 72, 74, 77, 79, 81, 84, 86, 89, 91, 93, 96, 98)]


def put(name, x, db=-18.0, tail_db=-54):
    SFX[name] = (fade(trim(presence(x), tail_db)), db)


def room(x, sec=0.35, wet=0.25, dark=3500, sd=3):
    return verb(x, sec, wet, dark, sd=sd).mean(0)


# ------------------------------------------------------------- weapons
def shot(body, crack, tail, top, sec, punch=1.0, air=1.0, wet=0.3, size=0.5):
    """Click, crack, body and air, each decaying at its own speed, then glued with saturation."""
    j = RNG.uniform(0.96, 1.04)
    click = hp(noise(0.004), 4000) * 3
    cr = svf(noise(sec), crack * j * (0.35 + 0.65 * exp(sec, 0.018)), 0.9, "bp") * exp(sec, 0.028, 0.0004) * 4
    f = body * j * (1 + 2.4 * exp(sec, 0.013))
    bd = sine(sec, f, 0.6) * exp(sec, 0.06, 0.0008) * punch
    ar = svf(shaped(sec, -0.4), top * (0.12 + 0.88 * exp(sec, tail * 0.5)), 0.6) * exp(sec, tail, 0.002) * air
    y = mix(sec, (click, 0, 1), (cr, 0, 1), (bd, 0, 1.4), (ar, 0.001, 0.9))
    y = drive(y, 1.9)
    return room(y, size, wet, 3800)


def nailer(i):
    s = 0.22
    psh = bp(noise(s), 1800, 9000) * exp(s, 0.022, 0.001) * 2.2
    pop = sine(s, 320 * (0.5 + exp(s, 0.012))) * exp(s, 0.02) * 1.0
    tick = modes(s, [(2350 * RNG.uniform(.97, 1.03), 0.5, 0.018), (3720, 0.4, 0.012), (5400, 0.25, 0.008)])
    bolt = mix(s, (modes(0.06, [(820, 0.6, 0.012), (1460, 0.4, 0.01)]), 0.045, 0.5))
    return room(drive(psh + pop + tick + bolt, 1.6), 0.18, 0.18)


def crossbow():
    s = 0.42
    snap = bp(noise(s), 700, 4200) * exp(s, 0.014, 0.0006) * 2
    f = 146 * (1 + 0.5 * exp(s, 0.02))
    twang = (saw(s, f) * 0.5 + saw(s, f * 2.01) * 0.3) * exp(s, 0.075)
    twang = svf(twang, 300 + 3500 * exp(s, 0.05), 2.2)
    wood = modes(s, [(212, 1, 0.05), (388, 0.7, 0.035), (640, 0.4, 0.02)])
    whoosh = svf(noise(s), 1400 + 2600 * exp(s, 0.1), 1.4, "bp") * curve(s, [(0, 0), (0.03, 1), (0.2, 0), (1, 0)]) * 0.9
    return room(snap + twang * 1.1 + wood * 0.9 + whoosh, 0.25, 0.15)


def arc(sec, tau, n):
    y = np.zeros(N(sec))
    for _ in range(n):
        t0 = RNG.exponential(tau)
        if t0 > sec - 0.03:
            continue
        g = np.exp(-t0 / tau) * RNG.uniform(0.4, 1.2)
        k = RNG.uniform(0.004, 0.02)
        place(y, bp(noise(k * 4), RNG.uniform(900, 2600), RNG.uniform(5000, 14000)) * exp(k * 4, k) * 4, t0, g)
    b = saw(sec, 118 * (1 + 0.06 * loop_lfo(sec, (3, 7, 11), -1, 1))) * exp(sec, tau * 1.1)
    b = drive(bp(b * (0.4 + 0.6 * (RNG.standard_normal(len(b)) > -0.3)), 200, 6000), 4) * 0.45
    return y + b


def weapons():
    seed(11)
    for i in range(3):
        put(f"nailer_{i+1}", nailer(i), -19)
    for i in range(2):
        put(f"crossbow_{i+1}", crossbow(), -20)
    for i in range(3):
        put(f"repeater_{i+1}", shot(92, 2600, 0.13, 9000, 0.42, 1.1, 0.9, 0.35, 0.55), -14)
    for i in range(3):
        put(f"scattergun_{i+1}", shot(58, 1500, 0.24, 6500, 0.75, 1.6, 1.4, 0.45, 0.8), -11)
    for i in range(2):
        y = arc(0.5, 0.09, 46)
        put(f"arcrod_{i+1}", room(y + sine(0.5, 1800 * exp(0.5, 0.05) + 90) * exp(0.5, 0.04) * 0.6, 0.3, 0.25), -16)
    # sawcaster: spring release, then a ringing disc
    s = 0.6
    disc = modes(s, [(f, 0.35, d) for f, d in ((1180, .22), (1893, .2), (2710, .16), (3988, .12), (5330, .09))]) * (1 + 0.6 * sine(s, 38))
    put("sawcaster", room(disc + bp(noise(s), 400, 3000) * exp(s, 0.018) * 2.4 + sine(s, 160 * (0.6 + exp(s, 0.02))) * exp(s, 0.05), 0.3, 0.2), -17)
    for i in range(3):
        put(f"sawbounce_{i+1}", modes(0.3, [(RNG.uniform(1500, 1900), .5, .07), (RNG.uniform(2700, 3300), .5, .06), (4600, .3, .04), (6900, .2, .02)]) + hp(noise(0.3), 5000) * exp(0.3, 0.012), -20)
    # thumper: a hollow tube
    s = 0.6
    tube = modes(s, [(96, 1.3, 0.09), (188, 0.8, 0.07), (283, 0.5, 0.05), (470, .3, .03)]) + lp(noise(s), 900) * exp(s, 0.05, 0.003) * 2 + bp(noise(s), 1200, 5000) * exp(s, 0.012)
    put("thumper", room(drive(tube, 1.8), 0.5, 0.3), -14)
    # reload: slide back, seat, slide home
    def clack(f, d=0.02):
        return modes(0.12, [(f, .7, d), (f * 1.63, .5, d * .7), (f * 2.71, .35, d * .5), (f * 4.2, .2, d * .3)]) + bp(noise(0.12), 1500, 9000) * exp(0.12, 0.006) * 1.2
    slide = svf(noise(0.13), curve(0.13, [(0, 1800), (0.13, 3400)]), 1.6, "bp") * adsr(0.13, .02, .5, .8, .05)
    put("reload", mix(0.62, (clack(900), 0, .8), (slide, 0.05, .5), (clack(620, .03), 0.24, 1), (slide[::-1], 0.33, .45), (clack(1150), 0.45, 1.1)), -22)
    put("dry", mix(0.14, (clack(1700, .008), 0, 1), (clack(1300, .008), 0.05, .5)), -24)
    # blast near and far
    for i in range(2):
        s = 2.2
        boom = sine(s, 34 + 60 * exp(s, 0.05), .5) * exp(s, 0.34, 0.002) * 1.5
        fire = svf(shaped(s, -0.5), 260 + 7000 * exp(s, 0.07), 0.6) * exp(s, 0.32, 0.002) * 2.6
        deb = np.zeros(N(s))
        for _ in range(26):
            tt = RNG.uniform(0.12, 1.3)
            place(deb, modes(0.08, [(RNG.uniform(500, 2600), 1, .012), (RNG.uniform(1500, 5000), .6, .008)]), tt, 0.22 * np.exp(-tt * 1.6))
        y = drive(boom + fire + hp(noise(s), 3000) * exp(s, 0.01) * 3, 2.2) + deb
        put(f"blast_{i+1}", room(y, 1.4, 0.4, 2600, 5), -8)
    s = 2.6
    put("blast_far", room(lp(sine(s, 30 + 26 * exp(s, .09)) * exp(s, .4, .02) * 1.4 + svf(shaped(s, -.8), 120 + 520 * exp(s, .2), .6) * exp(s, .55, .02) * 2.4, 600), 2.0, .7, 900, 6), -17)
    # flare burst
    s = 1.2
    y = svf(shaped(s, -.3), 600 + 9000 * exp(s, .12), .7) * exp(s, .26, .006) * 2.4 + sine(s, 55 + 90 * exp(s, .04)) * exp(s, .12)
    put("flareburst", room(drive(y, 1.6), .9, .35), -12)


# ------------------------------------------------------------- bells
def bells():
    seed(22)
    for i in range(2):
        put(f"handbell_{i+1}", verb(bell(3.2, D5 * (1, 1.0006)[i], 2.6, 1.0, .4, .0016), 1.6, .22, 5200, tail=.4).mean(0), -15)
    # tin alarm: a cheap clapper worried back and forth
    tin = [(1, .9, 1), (1.57, .7, .7), (2.13, .8, .6), (2.92, .6, .4), (3.86, .5, .3), (5.1, .4, .2), (6.6, .3, .12)]
    y = np.zeros(N(0.75))
    for k in range(9):
        place(y, bell(.3, A5 * RNG.uniform(.995, 1.005), .22, 1.05, .9, .003, table=tin), k * .062, .75 + .35 * (k % 2))
    put("tinalarm", room(y, .4, .15), -16)
    put("flarebell", verb(bell(2.2, G4, 1.8, 1.1, .5), 1.2, .2, 4500, tail=.3).mean(0), -15)
    put("bigbell", verb(bell(6.0, D3, 5.2, 1.0, .5, .0011, 1.2), 3.2, .4, 3600, tail=1.0, sd=9).mean(0), -12, -46)
    put("trambell", mix(1.5, (bell(1.4, F5, .9, 1.1, .7, .002), 0, 1), (bell(1.2, F5, .9, 1.1, .7, .002), .17, .85)), -16)
    y = np.zeros(N(7))
    for tt, f, g in ((0, D3, 1), (.9, A3, .55), (1.8, F3, .6)):
        place(y, bell(5, f, 4.2, 1, .45, .0012, 1.1), tt, g)
    put("terminusbell", verb(y, 3.4, .45, 3400, tail=.6, sd=10).mean(0), -13, -46)
    put("bellthrow", svf(noise(.3), curve(.3, [(0, 500), (.12, 2400), (.3, 700)]), 1.8, "bp") * curve(.3, [(0, 0), (.1, 1), (.3, 0)]) * 1.4
        + mix(.3, (bell(.25, D6, .12, 1, .1), .02, .2)), -23)
    put("bellland", mix(.6, (lp(noise(.12), 500) * exp(.12, .02) * 3, 0, 1), (bell(.5, D5, .3, .8, .3), .01, .45)), -20)
    put("lastring", verb(drive(bell(2.4, D4, 1.5, 1.3, 1.2, .004) * 1.2, 1.4), 1.4, .3, tail=.4).mean(0), -12)
    put("bellbreak", mix(1.0, (bell(.9, D5 * .93, .25, 1.2, 1.4, .02), 0, 1), (modes(.5, [(740, 1, .05), (1330, .8, .05), (2150, .6, .04), (3900, .5, .03)]), .03, .9), (modes(.4, [(610, 1, .04), (1710, .7, .03)]), .19, .5)), -15)

    # loops: music box plays the bell motif D A F G / C A F D
    L = 5.6
    y = np.zeros(N(L))
    box = [(1, 1, 1), (2.76, .35, .3), (5.4, .2, .12), (8.9, .08, .05)]
    seq = [(0, D6), (1, A5), (2, F6), (3, G5), (4, C6), (5, A5), (6, F5), (7, D5)]
    for k, f in seq:
        place(y, bell(1.6, f, 1.1, 1, .35, .0005, table=box), k * .7 + RNG.uniform(0, .012), .8, wrap=True)
        if k % 2 == 0:
            place(y, bell(1.6, f / 2, 1.1, 1, .1, .0005, table=box), k * .7 + .35, .28, wrap=True)
    LOOPS["musicbox"] = (verb_loop(y, .7, .22).mean(0), -21)
    # hand-cranked siren: pitch rises and falls, two voices a fourth apart
    L = 3.2
    u = .5 - .5 * np.cos(TAU * T(L) / L)
    f0 = 292 + 293 * u
    ph = np.cumsum(f0) / SR
    f0 = f0 * (round(ph[-1]) / ph[-1])
    ph = np.cumsum(f0) / SR
    raw = np.sign(np.sin(TAU * ph)) * .5 + np.sin(TAU * ph) + .5 * np.sin(TAU * ph * 2) + .4 * np.sin(TAU * ph * 3)
    raw = np.tile(raw, 3)
    raw = (lp(bp(raw, 300, 2600), 3000) + .1 * bp(np.tile(loop_noise(L), 3), 500, 2500))[len(u):2 * len(u)]
    LOOPS["siren"] = (verb_loop(raw * (.5 + .5 * u), 1.6, .35, 3000).mean(0), -15)
    # flare fuse
    L = 1.6
    y = loop_noise(L, .1, 1800, 11000) * .5
    for _ in range(60):
        place(y, hp(noise(.02), 3000) * exp(.02, .003) * 4, RNG.uniform(0, L), RNG.uniform(.1, .7), wrap=True)
    LOOPS["fuse"] = (y, -25)
    # a hung bell being swung, for the held hand bell
    L = 1.5
    y = np.zeros(N(L))
    for tt, g, f in ((0, 1, D5), (.75, .72, D5 * 1.003)):
        place(y, bell(3.4, f, 1.5, .95, .35, .0016), tt, g, wrap=True)
    LOOPS["bellring"] = (verb_loop(y, 1.4, .2, 5000).mean(0), -17)
    L = 3.0
    y = np.zeros(N(L))
    for tt, g in ((0, 1), (1.5, .8)):
        place(y, bell(7, D3, 4.2, 1, .5, .0011, 1.1), tt, g, wrap=True)
    LOOPS["bigbellring"] = (verb_loop(y, 2.8, .35, 3400, 9).mean(0), -14)


# ------------------------------------------------------------- the world
def grains(sec, n, lo, hi, tau, spread=None, g=1.0, wrap=False):
    y = np.zeros(N(sec))
    for _ in range(n):
        k = RNG.uniform(tau * .5, tau * 1.6)
        a, b = sorted(RNG.uniform(lo, hi, 2))
        b = max(b, a * 1.4)
        t0 = RNG.uniform(0, sec) if spread is None else abs(RNG.normal(0, spread))
        place(y, bp(noise(k * 5), a, b) * exp(k * 5, k) * 3, t0, g * RNG.uniform(.2, 1), wrap=wrap)
    return y


def world():
    seed(33)
    for i in range(3):
        fr = [RNG.uniform(a, b) for a, b in ((420, 560), (980, 1220), (1700, 2100), (2900, 3500), (4600, 5600))]
        put(f"metal_{i+1}", room(modes(.7, [(f, 1 / (1 + j * .35), .16 / (1 + j * .5)) for j, f in enumerate(fr)]) + bp(noise(.7), 1000, 8000) * exp(.7, .008) * 1.6, .4, .15), -18)
    for i in range(2):
        y = hp(noise(.9), 3500) * exp(.9, .02) * 2.2
        for _ in range(34):
            f = RNG.uniform(2200, 9500)
            tt = RNG.exponential(.14)
            if tt < .8:
                place(y, modes(.12, [(f, 1, .02), (f * 1.47, .6, .014), (f * 2.1, .3, .01)]), tt, .4 * np.exp(-tt * 2.5))
        put(f"glass_{i+1}", room(y, .4, .15, 6000), -17)
    y = np.zeros(N(1.3))
    for k in range(17):
        f = RNG.uniform(1100, 1900)
        place(y, modes(.09, [(f, 1, .018), (f * 1.8, .7, .012), (f * 3.1, .4, .008)]), k * .072 + RNG.uniform(0, .02), RNG.uniform(.5, 1))
    put("cranechain", room(y, .5, .2), -20)
    s = 2.0
    slam = modes(s, [(71, 1.6, .3), (143, 1.1, .26), (226, .9, .24), (391, .7, .2), (612, .5, .16), (977, .35, .12), (1530, .25, .08)]) + sine(s, 38 + 40 * exp(s, .04)) * exp(s, .22) * 1.4 + lp(noise(s), 2500) * exp(s, .05) * 3
    put("cranedrop", room(drive(slam, 1.8), 1.3, .4, 2600), -9)
    s = .32
    for i in range(3):
        put(f"zap_{i+1}", arc(.32, .06, 30), -18)
    s = 1.7
    horn = sum(saw(s, f * (1 - .02 * exp(s, .05)), RNG.uniform()) * g for f, g in ((D4, 1), (D4 * 1.003, .7), (F4 * .998, .85), (A4, .6)))
    horn = lp(bp(drive(horn * .5, 1.8), 220, 3600), 2600) * adsr(s, .05, .3, .85, .22)
    put("tramhorn", verb(horn, 1.6, .35, 2600, tail=.7).mean(0), -11)
    # tram pass: rumble and rail joints rise and fall, pitch bends as it goes by
    s = 3.6
    e = np.exp(-((T(s) - 1.5) / .62) ** 2)
    dop = 1.07 - .14 / (1 + np.exp(-(T(s) - 1.5) / .16))
    mot = sum(saw(s, f * dop) * g for f, g in ((73, 1), (147.5, .6), (311, .3), (932, .08)))
    y = svf(mot, 300 + 1700 * e, .8) * .6 + svf(shaped(s, -.7), 200 + 3000 * e, .7) * 1.6
    y += svf(noise(s), 2900 * dop, 9, "bp") * .5 * e
    for k in range(18):
        tt = .3 + k * .155 + (k % 2) * .05
        place(y, modes(.14, [(190, 1, .03), (430, .8, .025), (1250, .5, .015), (2700, .3, .01)]), tt, 1.3)
    put("trampass", room(drive(y * (.04 + e), 1.4), .8, .25), -10)
    # tram arrival: slowing motor, brake sing, air
    s = 4.4
    slow = np.interp(T(s), [0, 3.0, s], [1, .12, .1])
    y = svf(saw(s, 92 * slow + 22) + .6 * saw(s, 187 * slow + 40), 260 + 1100 * slow, .8) * .5 * np.interp(T(s), [0, .8, 2.9, 3.2, s], [0, 1, .7, 0, 0])
    y += svf(shaped(s, -.7), 200 + 1800 * slow, .7) * 1.1 * np.interp(T(s), [0, .8, 3, s], [0, 1, .12, 0])
    sq = sine(s, 1865 + 40 * loop_lfo(s, (5, 9, 13), -1, 1)) * .16 + sine(s, 2790 + 60 * loop_lfo(s, (4, 11), -1, 1)) * .1
    y += sq * np.interp(T(s), [0, 1.5, 2.3, 2.9, 3.05, s], [0, 0, .5, .8, 0, 0])
    y += hp(noise(s), 2500) * np.interp(T(s), [0, 3.15, 3.2, 3.9, s], [0, 0, 1.1, .1, 0])
    y = place(y, bell(1.1, F5, .8, 1.1, .6), 3.3, .5)
    put("tramarrive", room(y, .9, .2), -13)
    put("alarmstart", mix(.5, (saw(.09, A4) * .5, 0, 1), (saw(.09, D5) * .5, .12, 1)), -18)
    put("door", mix(.5, (modes(.3, [(130, 1, .05), (245, .8, .04), (520, .4, .02)]), .12, 1.2), (svf(noise(.16), 900, 3, "bp") * adsr(.16, .05, .3, .6, .04), 0, .7)), -22)
    put("powerdown", (saw(1.4, 220 * exp(1.4, .5) + 20) * .4 + sine(1.4, 110 * exp(1.4, .5) + 20)) * exp(1.4, .5), -17)
    put("acid", grains(.7, 40, 1200, 7000, .02, .2) + svf(noise(.7), 3400, 1, "bp") * exp(.7, .2, .02) * .9, -21)
    put("caltrops", mix(.6, *[(modes(.12, [(RNG.uniform(3000, 5200), 1, .025), (RNG.uniform(6000, 9000), .6, .015)]), RNG.uniform(0, .35), RNG.uniform(.3, .9)) for _ in range(12)]), -23)
    put("firebomb", mix(.9, (hp(noise(.3), 3500) * exp(.3, .03) * 2, 0, 1), (svf(shaped(.85, -.5), 300 + 2400 * exp(.85, .15), .7) * exp(.85, .25, .03) * 2.2, .03, 1)), -15)
    put("smoke", svf(noise(1.0), 1500 + 2500 * exp(1.0, .2), .7, "bp") * adsr(1.0, .02, .3, .4, .5) * 1.5 + mix(1.0, (sine(.1, 160) * exp(.1, .02), 0, 1.2)), -20)
    put("barricade", mix(.6, *[(modes(.2, [(f, 1, .05), (f * 2.3, .6, .03), (f * 3.9, .3, .02)]), tt, g) for f, tt, g in ((150, 0, 1), (205, .1, .7), (178, .22, .9))]), -17)
    put("minearm", mix(.4, (sine(.06, D6) * exp(.06, .03), .06, .5), (sine(.09, A6) * exp(.09, .04), .17, .5), (modes(.05, [(900, 1, .01)]), 0, 1)), -25)
    put("medkit", mix(.7, (bp(noise(.22), 1200, 6000) * adsr(.22, .03, .3, .5, .1), 0, .9), (felt_piano(.5, D5, .7), .2, .7), (felt_piano(.45, A5, .7), .28, .6)), -20)

    # loops
    L = 2.4
    y = loop_noise(L, -.9, 60, 1400) * loop_lfo(L, (2, 3, 5, 8), .5, 1) * 1.2 + loop_noise(L, -.2, 700, 4500) * loop_lfo(L, (3, 7, 11), .15, .6) * .35
    for _ in range(46):
        k = RNG.uniform(.002, .006)
        place(y, bp(noise(k * 5), 1200, 9000) * exp(k * 5, k) * 4, RNG.uniform(0, L), RNG.exponential(.35), wrap=True)
    LOOPS["fire"] = (y, -23)
    L = 1.2
    LOOPS["burner"] = (loop_noise(L, -.45, 90, 5200) * loop_lfo(L, (6, 9, 14), .7, 1) + loop_noise(L, .1, 2500, 9000) * .25 * loop_lfo(L, (5, 8), .5, 1), -18)
    L = 1.0
    t = T(L)
    f = np.where((t * 4 % 2) < 1, A4, F4)
    ph = np.cumsum(f) / SR
    ph *= round(ph[-1]) / ph[-1]
    sq = np.tanh(4 * np.sin(TAU * ph)) * .6 + .3 * np.sin(TAU * 2 * ph)
    LOOPS["caralarm"] = (verb_loop(bp(np.tile(sq * (.55 + .45 * (np.sin(TAU * 8 * t) > -.6)), 3), 380, 3200)[len(t):2 * len(t)], .5, .2).mean(0), -17)
    L = 1.6
    LOOPS["gas"] = (loop_noise(L, .15, 900, 9000) * .8 + loop_noise(L, -.6, 80, 900) * .7 * loop_lfo(L, (7, 11), .7, 1), -18)
    L = 1.0
    y = sum(g * np.sin(TAU * f * T(L) + RNG.uniform(0, 6)) for f, g in ((60, .9), (120, 1), (180, .4), (240, .55), (360, .35), (600, .18), (1080, .07)))
    for _ in range(16):
        place(y, hp(noise(.02), 2500) * exp(.02, .002) * 5, RNG.uniform(0, L), RNG.exponential(.18), wrap=True)
    LOOPS["cable"] = (y, -25)
    L = 1.0
    y = sum(g * np.sin(TAU * f * T(L)) for f, g in ((50, .9), (100, .9), (150, .5), (200, .5), (301, .25), (450, .2))) * (1 + .12 * np.sin(TAU * 5 * T(L))) + loop_noise(L, -.5, 300, 2500) * .3
    LOOPS["generator"] = (y, -22)
    L = 1.0
    t = T(L)
    y = sum(np.sin(TAU * 74 * k * t + 1.2 * np.sin(TAU * 11 * t) + k) / k for k in range(1, 22))
    y = np.tile(y * .5 + loop_noise(L, 0, 1800, 7000) * .7 * (.5 + .5 * np.sin(TAU * 22 * t)), 3)
    y = drive(bp(y, 120, 6500), 1.6)[len(t):2 * len(t)]
    LOOPS["drill"] = (y, -15)
    L = .5
    t = T(L)
    y = sum(np.sin(TAU * f * t + .8 * np.sin(TAU * 34 * t)) * g for f, g in ((1180, .5), (1894, .5), (2710, .4), (3990, .25))) * (1 + .5 * np.sin(TAU * 34 * t)) + loop_noise(L, .2, 2500, 9000) * .5
    LOOPS["saw"] = (y, -22)
    L = .92
    y = np.zeros(N(L))
    for tt, g, f in ((0, 1, 52), (.26, .7, 44)):
        place(y, sine(.3, f * (1 + .7 * exp(.3, .02))) * exp(.3, .06, .004), tt, g)
        place(y, lp(noise(.1), 220) * exp(.1, .02, .002) * 2, tt, g * .6)
    LOOPS["heartbeat"] = (drive(y, 1.5), -17)
    L = 1.6
    y = np.zeros(N(L))
    for k, f in enumerate((D5, A5, D5, A5)):
        place(y, np.sin(TAU * f * T(.12)) * exp(.12, .06, .003), k * .4, .5, wrap=True)
    LOOPS["beacon"] = (y, -25)
    L = 3.0
    y = loop_noise(L, -.8, 40, 420) * 1.2 + sum(g * np.sin(TAU * f * T(L)) for f, g in ((55, .5), (110, .3), (220, .1)))
    LOOPS["tramidle"] = (y * loop_lfo(L, (3, 5), .8, 1), -23)


# ------------------------------------------------------------- steps
def steps():
    seed(44)
    def stone(h):
        s = .16
        return mix(s, (lp(noise(.08), 420) * exp(.08, .013, .001) * 3 * h, 0, 1), (modes(.07, [(RNG.uniform(780, 1050), .6, .007), (RNG.uniform(1700, 2300), .45, .005), (3300, .3, .003)]) * h, .003, .9), (bp(noise(.09), 1500, 6000) * exp(.09, .018, .004) * .8, .02, .55))
    def grass(h):
        return grains(.24, 34, 1400, 8000, .009, .05, .6) + lp(noise(.24), 300) * exp(.24, .02, .004) * 2 * h
    def wood(h):
        f = RNG.uniform(.94, 1.06)
        return modes(.24, [(118 * f, 1 * h, .04), (207 * f, .8 * h, .032), (344 * f, .5, .02), (690 * f, .25, .012)]) + bp(noise(.24), 900, 5000) * exp(.24, .006) * .8
    def gravel(h):
        return grains(.26, 48, 1100, 7500, .004, .055, .9) + lp(noise(.26), 350) * exp(.26, .016, .002) * 1.6 * h
    def tile(h):
        return room(modes(.14, [(RNG.uniform(1500, 1900), .6 * h, .008), (RNG.uniform(2900, 3600), .5, .006), (5200, .25, .004)]) + lp(noise(.14), 500) * exp(.14, .01) * 2.2 * h, .55, .22, 5500)
    for nm, fn in (("stone", stone), ("grass", grass), ("wood", wood), ("gravel", gravel), ("tile", tile)):
        for i in range(3):
            put(f"step_{nm}_soft_{i+1}", lp(fn(.45), 2600), -33)
            put(f"step_{nm}_hard_{i+1}", fn(1.0), -26)


# ------------------------------------------------------------- the Hushed
VOW = {"a": (760, 1180, 2500, 3500), "o": (460, 830, 2450, 3300), "u": (330, 720, 2200, 3100), "e": (520, 1750, 2500, 3500), "i": (290, 2150, 2900, 3600)}


def whisper(sec, path, env, rough=.4, scale=1.0, q=9, src=None):
    """Air through a moving throat. No pitch: these people lost their voices."""
    t = T(sec)
    ts = np.linspace(0, sec, len(path))
    ex = shaped(sec, -.25) if src is None else src
    # flutter in the airway
    fl = lp(RNG.standard_normal(len(t)), 26) ; fl /= np.abs(fl).max()
    ex = ex * (1 - rough + rough * np.clip(.5 + 1.4 * fl, 0, 1.6))
    y = np.zeros(len(t))
    for j, g in enumerate((1.0, .8, .4, .28)):
        f = np.interp(t, ts, [VOW[v][j] for v in path]) * scale
        y += g * svf(ex, f, q * (.7 + .2 * j), "bp") * .5
    return (y + hp(ex, 3800) * .06) * env


def rattle(sec, rate, env, f=520):
    """Dry clicks in the throat."""
    y = np.zeros(N(sec))
    tt = 0.0
    while tt < sec - .03:
        place(y, modes(.03, [(f * RNG.uniform(.8, 1.2), 1, .004), (f * 2.4, .5, .003), (f * 4.6, .3, .002)]), tt, RNG.uniform(.4, 1))
        tt += max(.006, RNG.normal(1 / rate, .35 / rate))
    return y * env


def growl(sec, f, path, env, dirt=5.0, scale=.72):
    """Boss voice: torn low tone plus breath, through a big throat."""
    wob = lp(RNG.standard_normal(N(sec)), 38); wob /= np.abs(wob).max()
    fr = f * (1 + .35 * wob)
    src = saw(sec, fr) + .8 * saw(sec, fr * .5) + .4 * saw(sec, fr * 1.49)
    src = drive(src + shaped(sec, -.4) * 1.6, dirt)
    y = whisper(sec, path, env, .35, scale, 5, src * .6)
    return drive(y + lp(src, 170) * env * .35, 1.8)


def hushed():
    seed(55)
    pats = [("ua", 1.3), ("aou", 1.6), ("oe", 1.1), ("eau", 1.7), ("uo", 1.4), ("ao", 1.0)]
    for i, (p, s) in enumerate(pats):
        e = curve(s, [(0, 0), (s * RNG.uniform(.25, .45), 1), (s * .7, .55), (s, 0)], 1.3)
        y = whisper(s, p, e, .5, RNG.uniform(.82, 1.05)) + rattle(s, RNG.uniform(20, 38), curve(s, [(0, .1), (s * .6, .5), (s, 0)])) * .16
        put(f"groan_{i+1}", room(y, .6, .25, 3000), -25)
    for i in range(3):
        s = .55
        put(f"rush_{i+1}", whisper(s, "iea", curve(s, [(0, 0), (.09, 1), (.3, .7), (s, 0)]), .3, 1.12, 5) * 1.3 + rattle(s, 44, exp(s, .3), 760) * .22, -22)
    for i in range(3):
        s = .26
        put(f"strike_{i+1}", svf(noise(s), curve(s, [(0, 600), (.1, 2600), (s, 500)]), 1.5, "bp") * curve(s, [(0, 0), (.09, 1), (s, 0)]) * 1.3 + whisper(s, "ea", exp(s, .08, .01), .2) * .8, -22)
    for i in range(4):
        s = .24
        k = RNG.uniform(.9, 1.1)
        th = sine(s, 95 * k * (1 + 1.2 * exp(s, .01))) * exp(s, .035)
        sq = grains(s, 14, 400, 2600, .008, .03, .8)
        put(f"hitwet_{i+1}", drive(th * 1.2 + sq + lp(noise(s), 900) * exp(s, .018) * 2, 1.5), -19)
        put(f"hitdry_{i+1}", drive(th * .8 + modes(s, [(RNG.uniform(380, 520), .8, .015), (RNG.uniform(900, 1300), .6, .009), (2400, .4, .005)]) + bp(noise(s), 1500, 7000) * exp(s, .006) * 1.4, 1.5), -19)
    for i in range(3):
        s = .75
        th = lambda g: sine(.2, 70 * (1 + exp(.2, .012))) * exp(.2, .045) * g + lp(noise(.2), 700) * exp(.2, .025) * 2 * g
        y = mix(s, (th(1), .16, 1), (th(.6), .3 + .03 * i, 1), (whisper(.4, "ao", exp(.4, .12, .02), .4, .9), 0, .9), (grains(.3, 14, 700, 3500, .008, .1, .4), .2, 1))
        put(f"fall_{i+1}", y, -20)
    # crier: whatever voice is left, all of it at once
    s = 1.7
    e = curve(s, [(0, 0), (.12, .7), (.5, 1), (1.3, .85), (s, 0)])
    wob = lp(RNG.standard_normal(N(s)), 60); wob /= np.abs(wob).max()
    f = curve(s, [(0, 420), (.25, 980), (1.1, 1120), (s, 640)]) * (1 + .09 * wob + .03 * sine(s, 31))
    src = drive(saw(s, f) + .7 * saw(s, f * 1.51) + .5 * saw(s, f * .5) + shaped(s, 0) * 2, 4)
    y = whisper(s, "aeia", e, .15, 1.18, 4, src * .6) + hp(src, 3000) * e * .08
    put("crier", verb(drive(y, 1.8), 1.8, .4, 5000, tail=.6).mean(0), -11)
    for i in range(2):
        s = .5
        put(f"gob_{i+1}", mix(s, (whisper(.2, "ui", curve(.2, [(0, 0), (.15, 1), (.2, .2)]), .6, .9), 0, 1), (sine(.12, 210 * (1 + 1.6 * T(.12) / .12)) * exp(.12, .03), .17, 1.1), (grains(.25, 18, 700, 4200, .009, .05, .9), .17, 1)), -20)
    for i in range(2):
        s = .95
        y = sine(s, 48 + 85 * exp(s, .03)) * exp(s, .1) * 1.4 + svf(noise(s), 400 + 3200 * exp(s, .05), .9) * exp(s, .07) * 3 + grains(s, 60, 350, 3200, .014, .2, .9)
        put(f"blister_{i+1}", room(drive(y, 1.7), .5, .25), -13)
    for i in range(3):
        k = RNG.uniform(.94, 1.06)
        put(f"slab_{i+1}", room(modes(.5, [(265 * k, 1, .09), (468 * k, .9, .08), (811 * k, .7, .06), (1390 * k, .6, .05), (2260 * k, .4, .03)]) + bp(noise(.5), 1500, 8000) * exp(.5, .005) * 2, .3, .12), -17)
    put("lowrise", whisper(.5, "uea", curve(.5, [(0, 0), (.06, 1), (.5, 0)]), .3, 1.05) + grains(.5, 50, 1500, 8000, .009, .1, .6), -18)
    s = 1.1
    put("mender", whisper(s, "uiu", curve(s, [(0, 0), (.6, 1), (s, 0)]), .7, .8) * 1.2 + sine(s, D3 * (1 + .01 * sine(s, 6))) * curve(s, [(0, 0), (.6, .22), (s, 0)]), -21)
    s = 1.0
    put("echo", np.flip(room(whisper(.6, "oa", exp(.6, .2, .02), .3, 1), .4, .8))[: N(s)] * 1.0, -20)
    for i in range(2):
        s = .8
        y = sine(s, 36 + 34 * exp(s, .03)) * exp(s, .13, .002) * 1.6 + lp(noise(s), 420) * exp(s, .06) * 2.6 + mix(s, (grains(.3, 20, 600, 3500, .006, .06, .5), .03, 1))
        put(f"sexton_step_{i+1}", room(drive(y, 1.5), .9, .35, 1800), -14)
    s = 1.5
    y = svf(noise(s), 640 + 180 * loop_lfo(s, (5, 9, 14), -1, 1), 5, "bp") * loop_lfo(s, (4, 7, 11), .3, 1) * 1.5 + grains(s, 60, 900, 4200, .005, None, .5)
    y = mix(s, (y * adsr(s, .15, .4, .8, .4), 0, 1), (bell(1.2, D3 * .97, 1.2, .8, .3), .08, .35), (bell(.8, D3 * .97, .8, .8, .3), .72, .22))
    put("sexton_drag", room(y, .9, .3, 2500), -18)
    for nm, f, p, s, sc, d in (("sexton_roar", 47, "uoau", 2.4, .62, 5), ("haulback_roar", 62, "oaeo", 1.9, .7, 7), ("lamplighter_roar", 88, "iaei", 1.8, .95, 4)):
        e = curve(s, [(0, 0), (s * .16, .8), (s * .4, 1), (s * .75, .6), (s, 0)])
        put(nm, verb(growl(s, f, p, e, d, sc), 1.8, .4, 2600, tail=.6, sd=8).mean(0), -10)
    # choir: three voices singing, almost, D F A
    s = 2.8
    y = np.zeros((2, N(s)))
    e = curve(s, [(0, 0), (.7, .8), (1.7, 1), (s, 0)])
    for f, pn, pa in ((D3, -.6, "uoa"), (F3, 0, "oau"), (A3, .6, "aou")):
        v = f * (1 + .02 * loop_lfo(s, (3, 5, 9), -1, 1) - .05 * exp(s, .25))
        y += pan(whisper(s, pa, e, .3, .85, 7, saw(s, v) * .5 + saw(s, v * 1.012) * .4 + shaped(s, -.3) * .9), pn)
    put("choir_roar", verb(y, 2.6, .6, 3200, tail=.9, sd=8).mean(0), -11)
    for i in range(3):
        put(f"bosshit_{i+1}", room(drive(sine(.35, 60 * (1 + exp(.35, .015))) * exp(.35, .06) * 1.3 + lp(noise(.35), 1600) * exp(.35, .02) * 2.4 + modes(.35, [(330, .5, .03), (720, .4, .02)]), 1.7), .4, .2), -15)
    put("nestpulse", mix(.8, (sine(.4, 62 * (1 + .5 * exp(.4, .05))) * exp(.4, .1, .02), 0, 1), (grains(.5, 26, 350, 1800, .012, .1, .5), .04, 1)), -21)
    put("nestdie", room(grains(1.1, 90, 300, 3000, .016, .25, 1) + sine(1.1, 50 + 60 * exp(1.1, .06)) * exp(1.1, .15) * 1.4 + whisper(1.1, "aou", exp(1.1, .4, .02), .5, .7) * 1.2, .7, .3), -14)
    put("chargewarn", growl(.8, 70, "uoa", curve(.8, [(0, 0), (.7, 1), (.8, 0)]), 6, .7), -14)


# ------------------------------------------------------------- player and rewards
def player():
    seed(66)
    for i in range(3):
        s = .34
        put(f"hurt_{i+1}", mix(s, (whisper(s, ("ae", "oe", "ua")[i], exp(s, .09, .012), .1, 1.05, 6, shaped(s, -.3) + saw(s, (190, 172, 205)[i] * (1 - .25 * T(s) / s)) * .35), 0, 1.5), (sine(.14, 90 * (1 + exp(.14, .01))) * exp(.14, .03), 0, 1.1), (bp(noise(.1), 800, 4000) * exp(.1, .012), 0, 1)), -16)
    put("playerdown", mix(1.6, (SFX["hurt_1"][0], 0, 1), (sine(.3, 62) * exp(.3, .08), .45, 1.2), (lp(noise(.3), 600) * exp(.3, .05) * 2, .45, 1), (bell(1.1, D3, 1, .6, .1), .5, .3)), -16)
    put("dash", svf(noise(.34), curve(.34, [(0, 700), (.08, 3400), (.34, 600)]), 1.1, "bp") * curve(.34, [(0, 0), (.05, 1), (.34, 0)]) * 1.6 + sine(.34, 110 * exp(.34, .1) + 40) * exp(.34, .05) * .5, -20)
    put("dashready", bell(.3, A5, .15, .8, .1) * .6, -30)
    for i in range(2):
        s = .42
        put(f"takedown_{i+1}", mix(s, (svf(noise(.12), curve(.12, [(0, 900), (.06, 4800), (.12, 2000)]), 2, "bp") * adsr(.12, .03, .1, .5, .04) * 1.5, 0, 1), (lp(noise(.12), 800) * exp(.12, .016) * 3 + sine(.12, 105) * exp(.12, .03), .08, 1), (whisper(.3, "oa", exp(.3, .08, .02), .2, .9), .1, .7)), -21)
    for i in range(3):
        put(f"pickup_{i+1}", mix(.28, *[(modes(.16, [(f, 1, .03), (f * 1.62, .5, .02), (f * 2.76, .3, .012)]), tt, g) for f, tt, g in ((C6 * (1, 1.12, .89)[i], 0, .8), (G6 * (1, 1.12, .89)[i], .055, .7))]), -25)
    put("pickupbronze", mix(.7, (bell(.6, D5, .4, 1, .3), 0, 1), (bell(.5, A5, .35, 1, .3), .07, .7)), -20)
    put("cacheopen", mix(1.0, (modes(.12, [(480, 1, .02), (930, .7, .015), (1900, .4, .01)]), 0, 1), (svf(noise(.28), curve(.28, [(0, 500), (.28, 1300)]), 6, "bp") * adsr(.28, .06, .3, .7, .08) * 1.4, .06, .8), (felt_piano(.6, D5, .8), .3, .8), (felt_piano(.6, F5, .8), .37, .7), (felt_piano(.6, A5, .85), .44, .8)), -18)
    ch = lambda notes, gap, sec, br=1.0, dec=1.4: verb(mix(sec, *[(bell(sec - k * gap, f, dec, br, .3), k * gap, .8) for k, f in enumerate(notes)]), 1.2, .25, 5200, tail=.3).mean(0)
    put("levelup", ch((D4, F4, A4, D5, F5), .07, 1.7) + 0, -15)
    put("find", ch((A4, D5), .09, 1.1, .9, .9), -18)
    put("chime", ch((D4, A4, D5, F5, A5, D6), .055, 2.2, 1.0, 1.8), -14)
    seed(67)
    put("peal_ring", ch((D5, F5, A5), .065, 1.5, 1.05, 1.1), -15)
    put("peal_chorus", ch((D5, F5, A5, D6, A5, F6), .06, 2.0, 1.05, 1.5), -13)
    y = np.zeros(N(3.6))
    for k, f in enumerate((D4, A4, D5, F5, G5, A5, C6, D6, F6, A6)):
        place(y, bell(3.6 - k * .055, f, 2.2, 1.05, .35), k * .055, .6)
    place(y, bell(3.0, D3, 3, 1, .6, .0012, 1.2), .58, 1.0); place(y, bell(3.0, D5, 2, 1, .4), .58, .8); place(y, bell(3.0, A5, 2, 1, .3), .58, .6)
    put("peal_full", verb(y, 2.4, .35, 4800, tail=.5).mean(0), -11)
    for k, f in enumerate((D3, F3, A3, D4, F4)):
        y = bell(2.6, f, 2.2, 1.0 + .06 * k, .5 + .1 * k, .0016 + .0006 * k)
        if k >= 2:
            place(y, bell(2.0, f * (1.5 if k < 4 else 1.4142), 1.5, 1, .3, .003), .16, .45)
        y += lp(sine(2.6, f / 2) * exp(2.6, .5, .05), 200) * .5
        put(f"stir_{k+1}", verb(y, 2.0, .35, 3600, tail=.3).mean(0), -15 + k * .8)
    put("objective", mix(1.3, (felt_piano(1.0, D4, .9), 0, .9), (felt_piano(1.0, A4, .9), .02, .8), (bell(1.1, D5, .9, .9, .2), .1, .6), (bell(1.0, A5, .8, .9, .2), .22, .55)), -16)
    put("jobdone", ch((D4, A4, F5, A5, D6), .11, 2.6, 1, 1.8), -13)
    put("breaker", mix(1.3, (modes(.3, [(150, 1.2, .06), (320, .9, .05), (780, .6, .03), (1900, .4, .015)]) + bp(noise(.3), 600, 7000) * exp(.3, .01) * 2, 0, 1), ((saw(1.2, 40 + 60 * (1 - exp(1.2, .3))) * .4 + sine(1.2, 50 + 50 * (1 - exp(1.2, .3)))) * adsr(1.2, .25, .5, .9, .3) * .7, .06, 1), (arc(.4, .06, 24), .02, .5)), -15)
    put("powerup", mix(1.6, (svf(saw(1.5, 55 * 2 ** (T(1.5) / .9)) * .5, 300 + 2500 * T(1.5) / 1.5, 1) * curve(1.5, [(0, 0), (.9, .7), (1.5, 0)]), 0, .7), (bell(.9, D5, .8, 1, .3), .75, 1), (bell(.8, A5, .7, 1, .3), .8, .8)), -15)
    put("rally", ch((A3, D4, F4), .09, 1.4, .9, 1.2), -17)
    put("uitap", modes(.07, [(D6, .6, .012), (D7, .25, .006)]) + lp(noise(.07), 900) * exp(.07, .005), -28)
    put("uiconfirm", mix(.45, (felt_piano(.4, D5, .8), 0, .9), (felt_piano(.38, A5, .8), .05, .8)), -23)
    put("uiback", mix(.35, (felt_piano(.3, A4, .7), 0, .9), (felt_piano(.28, D4, .7), .045, .9)), -25)
    put("uideny", mix(.3, (modes(.12, [(146, 1, .03), (220, .6, .02)]), 0, 1), (modes(.12, [(138, 1, .03), (207, .6, .02)]), .09, .9)), -23)
    put("buy", mix(.9, (bell(.5, A5, .3, 1.1, .4), 0, .7), (bell(.7, D6, .5, 1.1, .4), .08, 1), (grains(.3, 14, 3500, 9000, .01, .09, .4), .05, 1)), -19)
    put("upgrade", mix(1.4, (modes(.2, [(640, 1, .05), (1520, .8, .04), (2900, .5, .03), (4700, .3, .02)]), 0, 1), (modes(.2, [(660, 1, .05), (1560, .8, .04), (2950, .5, .03)]), .16, .9), (bell(1.0, D5, 1, 1, .3), .32, .9), (bell(.95, F5, .9, 1, .3), .37, .7), (bell(.9, A5, .9, 1, .3), .42, .7)), -16)
    put("countdown", felt_piano(.3, D5, .9), -21)
    put("newbest", ch((A4, D5, F5, A5, D6, F6, A6), .075, 2.8, 1, 2), -13)


def build():
    weapons(); bells(); world(); steps(); hushed(); player()
    for k in ("heartbeat", "tramidle", "generator", "bigbellring"):
        x, d = LOOPS[k]
        LOOPS[k] = (presence(np.tile(x, 3))[len(x):2 * len(x)], d)
    return SFX, LOOPS


if __name__ == "__main__":
    import time
    t = time.time()
    for f in (weapons, bells, world, steps, hushed, player):
        t0 = time.time(); f(); print(f.__name__, round(time.time() - t0, 1), "s")
    print(len(SFX), "sfx", round(sum(len(v[0]) for v in SFX.values()) / SR, 1), "s;", len(LOOPS), "loops", round(sum(len(v[0]) for v in LOOPS.values()) / SR, 1), "s")
