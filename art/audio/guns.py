"""The twelve odd guns: junk with a voice of its own. SFX[name] = (signal, loudness target in dB), LOOPS[name] = (signal that repeats exactly, loudness target)."""
from lib import *
from sfx import arc, grains, room

SFX, LOOPS = {}, {}
D3, E3, F3, G3, A3, Bb3, C4, Cs4, D4, E4, F4, G4, A4, Bb4, C5, Cs5, D5, E5, F5, G5, A5, D6 = [440 * 2 ** ((m - 69) / 12) for m in (50, 52, 53, 55, 57, 58, 60, 61, 62, 64, 65, 67, 69, 70, 72, 73, 74, 76, 77, 79, 81, 86)]


def put(name, x, db=-18.0, tail_db=-54):
    SFX[name] = (fade(trim(presence(x), tail_db)), db)


def clank(sec, f, d=.05, n=5, bright=1.0):
    return modes(sec, [(f * r * RNG.uniform(.98, 1.02), 1 / (1 + i * .5) * bright ** i, d / (1 + i * .4)) for i, r in enumerate((1, 1.63, 2.71, 4.2, 6.1)[:n])])


def sweep(sec, pts, env, q=1.6, slope=0.0):
    return svf(shaped(sec, slope) if slope else noise(sec), curve(sec, pts), q, "bp") * curve(sec, env)


def chirp(sec, a, b, wob=0.0, bright=.5):
    """a tin bird: a whistle through a reed, bent upward"""
    t = T(sec); k = t / sec; f = a + (b - a) * np.sin(k * np.pi * .62) + wob * np.sin(TAU * 31 * t); y = sine(sec, f) + bright * sine(sec, f * 2.01) * .5 + .18 * sine(sec, f * 3.02)
    return y * np.sin(np.pi * np.clip(k, 0, 1)) ** .7


def guns():
    seed(121)
    # whip: air, a rattle of links that runs out along it, the crack at the far end
    for i in range(2):
        s = .62; y = sweep(s, [(0, 420), (.08, 2900), (.24, 900), (s, 500)], [(0, 0), (.03, .5), (.08, 1), (.22, .15), (s, 0)], 1.8) * 1.6
        for k in range(15):
            place(y, clank(.07, RNG.uniform(1700, 3300), .014, 4), .004 + k * .0068 + RNG.uniform(0, .005), .16 + .02 * k)
        crack = hp(noise(.05), 2400) * exp(.05, .006, .0002) * 5 + bp(noise(.05), 700, 2600) * exp(.05, .01) * 2.5
        place(y, crack, .1, 1.25); place(y, clank(.22, 1240, .04, 5), .105, .4)  # where beats.ts has the hand end its swing
        for k in range(7):
            place(y, clank(.06, RNG.uniform(1500, 2700), .012, 3), .19 + k * .034 + RNG.uniform(0, .01), .22 - .025 * k)
        put(f"whip_{i+1}", room(y, .35, .2), -16)
    # tram door: a slab of wood and iron driven home, the pane jumps in its frame
    for i in range(2):
        s = .75; y = mix(s, (sweep(.16, [(0, 300), (.12, 1300), (.16, 700)], [(0, 0), (.1, .9), (.16, 0)], 1.2) * 1.3, 0, 1), (drive(modes(.6, [(88, 1.7, .1), (171, 1.2, .08), (262, .9, .07), (433, .7, .05), (705, .5, .035)]) + lp(noise(.6), 1700) * exp(.6, .024) * 3, 1.8), .09, 1), (bp(noise(.1), 1500, 6000) * exp(.1, .007) * 2, .09, 1))
        for k in range(8):
            place(y, modes(.1, [(RNG.uniform(2600, 4200), 1, .02), (RNG.uniform(5200, 7400), .5, .012)]), .11 + k * .028 + RNG.uniform(0, .012), .3 * .8 ** k)
        put(f"tramdoor_{i+1}", room(y, .55, .28), -12.5)
    # wire gun: a pneumatic cough, the peg, wire singing off the drum
    for i in range(2):
        s = .7; y = mix(s, (bp(noise(.2), 500, 5200) * exp(.2, .03, .001) * 2.4 + sine(.2, 210 * (.5 + exp(.2, .015))) * exp(.2, .03) * 1.3, 0, 1), (clank(.2, 780, .03), .012, .6), (sweep(.45, [(0, 1800), (.3, 4600), (.45, 5400)], [(0, 0), (.03, 1), (.3, .5), (.45, 0)], 7) * 1.7, .02, 1), (clank(.2, 1500, .03), .34, .5))
        put(f"wiregun_{i+1}", room(y, .3, .18), -18)
    # a taut wire struck: a low string with iron in it, bending as it settles
    for i in range(2):
        s = 1.1; f = (D3, F3)[i] * (1 + .09 * exp(s, .05)) * (1 + .006 * sine(s, 6.5)); y = sum(sine(s, f * k * (1 + .0009 * k * k)) * exp(s, .5 / (1 + .32 * k), .001) / (k ** .72) for k in range(1, 15)); y += hp(noise(s), 2500) * exp(s, .006) * 2.4 + clank(s, 2100, .03) * .4
        put(f"wiretwang_{i+1}", room(y, .6, .25), -17)
    # sewing machine set down, then the tack-tack of its stitches
    put("treadle", room(mix(.6, (modes(.3, [(132, 1.3, .06), (246, 1, .05), (520, .7, .04), (930, .4, .03)]) + lp(noise(.3), 1300) * exp(.3, .015) * 2.4, 0, 1), (clank(.2, 640, .04), .015, .7), (clank(.2, 1180, .035), .09, .4), (clank(.15, 2300, .05), .13, .25), *[(clank(.05, 2500 + 90 * k, .008, 3), .2 + k * .036, .28) for k in range(6)]), .35, .2), -17)
    for i in range(3):
        s = .13; p = (1, 1.06, .95)[i]; y = mix(s, (clank(.07, 1650 * p, .009, 4) + bp(noise(.07), 1800, 7000) * exp(.07, .004) * 1.7 + sine(.07, 230 * p) * exp(.07, .012) * 1.1, 0, 1), (clank(.06, 980 * p, .012, 4), .042, .55), (hp(noise(.03), 5000) * exp(.03, .004), .05, .7))
        put(f"stitch_{i+1}", room(y, .15, .12), -20.5)
    # harpoon: a spring as long as an arm lets go, the rope runs off its coil
    for i in range(2):
        s = .85; f = 104 * (1 + .55 * exp(s, .03)); tw = svf(saw(s, f) * .6 + saw(s, f * 1.507) * .35, 260 + 3000 * exp(s, .06), 2.6) * exp(s, .11)
        y = tw * 1.5 + lp(noise(s), 1500) * exp(s, .016) * 3 + modes(s, [(143, 1.3, .07), (318, .8, .05), (702, .5, .03)]); place(y, sweep(.55, [(0, 900), (.12, 2700), (.55, 1100)], [(0, 0), (.04, 1), (.3, .45), (.55, 0)], 2.2) * 1.5, .015); place(y, grains(.4, 46, 900, 3600, .004, None, .5), .05)
        put(f"harpoon_{i+1}", room(drive(y, 1.4), .5, .24), -14.5)
    s = .62; y = np.zeros(N(s)); t0 = 0.0; k = 0
    while t0 < s - .07:  # pawl on a ratchet, quicker as the slack goes
        place(y, clank(.05, 1350 * (1 + .012 * k), .008, 4) + sine(.05, 260) * exp(.05, .008) * .8, t0, .7 + .3 * (k % 2)); t0 += .036 * (1 - .4 * t0 / s); k += 1
    put("reel", room(y + sweep(s, [(0, 700), (s, 1500)], [(0, 0), (.08, .6), (s - .05, .5), (s, 0)], 3) * .6, .2, .12), -20)
    # gramophone: the needle finds its groove
    put("gramophone", room(mix(.5, (lp(noise(.12), 1200) * exp(.12, .012) * 2.4, 0, 1), (sweep(.4, [(0, 1500), (.4, 2600)], [(0, 0), (.06, .5), (.4, 0)], 1.4), .02, .8), *[(hp(noise(.01), 2500) * exp(.01, .002) * 3, .06 + .055 * k + RNG.uniform(0, .02), RNG.uniform(.2, .7)) for k in range(7)]), .2, .1), -24)
    # kegler: a spring slams, a heavy ball drops on boards and is off
    for i in range(2):
        s = .95; y = mix(s, (clank(.35, 370, .09), 0, .8), (drive(modes(.5, [(74, 1.8, .11), (139, 1.3, .09), (231, 1, .07), (402, .6, .045)]) + lp(noise(.5), 900) * exp(.5, .02) * 3, 1.7), .05, 1.1), (bp(noise(.1), 1000, 4200) * exp(.1, .008) * 1.6, .05, 1), (lp(shaped(.8, -.6), 700) * curve(.8, [(0, 0), (.1, 1), (.8, 0)]) * (1 + .5 * sine(.8, 17)) * 2.2, .1, .8))
        put(f"kegler_{i+1}", room(y, .5, .22), -13.5)
    # and the row that goes down: hollow maple, a dozen at once
    for i in range(2):
        s = .85; y = lp(noise(s), 1600) * exp(s, .012) * 2
        for k in range(17):
            f = RNG.uniform(520, 1080); tt = abs(RNG.normal(0, .13)); place(y, modes(.16, [(f, 1, .028), (f * 2.42, .7, .016), (f * 4.1, .35, .009)]) + bp(noise(.16), 1200, 5000) * exp(.16, .003) * .8, tt, (1 - tt) * RNG.uniform(.5, 1))
        put(f"pins_{i+1}", room(y, .55, .28), -14)
    # tar pot: a ladle lets fly, thick and wet
    def blub(sec, a, b, tau):
        return sine(sec, a + (b - a) * (1 - exp(sec, .05))) * exp(sec, tau, .006) + lp(noise(sec), 700) * exp(sec, tau * .5, .004) * 1.2
    for i in range(2):
        put(f"tarpot_{i+1}", room(mix(.6, (clank(.3, 540, .05), 0, .7), (sweep(.3, [(0, 280), (.12, 1200), (.3, 500)], [(0, 0), (.08, 1), (.3, 0)], 1.4) * 1.3, .01, 1), (blub(.2, 150, 420, .05), .03, 1.1), (blub(.16, 210, 560, .04), .13, .6)), .35, .2), -17)
        y = mix(.95, (drive(lp(noise(.4), 1500) * exp(.4, .035, .002) * 3 + sine(.4, 95 * (1 + exp(.4, .02))) * exp(.4, .07) * 1.2, 1.6), 0, 1), *[(blub(.15, RNG.uniform(120, 260), RNG.uniform(380, 760), .035), .1 + .09 * k + RNG.uniform(0, .05), .6 - .06 * k) for k in range(7)]); y += hp(noise(.95), 3200) * curve(.95, [(0, 0), (.06, .45), (.95, 0)]) * .5
        if not i: put("tarplop", room(y, .4, .2), -16)
    # tin flock: the key slips, a door springs, one bird more than you wanted
    for i in range(2):
        y = mix(.75, *[(clank(.04, 2100 + 130 * k, .007, 3), k * .021, .5) for k in range(7)], (clank(.25, 1500, .05), .15, .7), (chirp(.09, 2300, 3500, 60), .19, .7), (chirp(.13, 2700, 4300, 90), .3, .85), (chirp(.08, 3300, 2500, 40), .45, .5)); fl = hp(lp(noise(.45), 5200), 700) * np.clip(sine(.45, 27), 0, 1) ** 2 * curve(.45, [(0, 0), (.06, 1), (.45, 0)]) * 1.9; place(y, fl, .17, 1)
        put(f"flock_{i+1}", room(y, .3, .18), -18.5)
    for i, (a, b, c) in enumerate(((2500, 3900, .1), (3100, 2300, .12), (2700, 4400, .075))):
        put(f"chirp_{i+1}", room(mix(.3, (chirp(c, a, b, 70), 0, 1), (chirp(c * .8, a * 1.1, b * 1.06, 70), c * 1.15, .7)), .3, .18), -23)
    for i in range(2):
        put(f"peck_{i+1}", mix(.13, (clank(.09, 2500 * (1, 1.12)[i], .012, 4) + bp(noise(.09), 1800, 7000) * exp(.09, .004) * 1.8, 0, 1), (clank(.06, 3300, .01, 3), .036, .55)), -21)
    # spike driver: the ratchet of its key, the click when it is home, and the blow
    put("spiketick", mix(.09, (clank(.08, 1050, .013, 5) + sine(.08, 300) * exp(.08, .012), 0, 1), (clank(.05, 1900, .008, 3), .022, .4)), -24)
    put("spikeready", room(mix(.5, (clank(.3, 1320, .07, 5), 0, .8), (bell(.45, A5, .3, 1.1, .5), .01, .7)), .3, .15), -21)
    for i in range(2):
        s = 1.15; y = mix(s, (hp(noise(.02), 3000) * exp(.02, .003) * 5, 0, 1), (drive(sine(.8, 47 * (1 + 2.1 * exp(.8, .018))) * exp(.8, .12, .0006) * 1.9 + svf(noise(.8), 700 + 5200 * exp(.8, .03), .8) * exp(.8, .05, .0005) * 3, 2.1), .002, 1), (clank(.9, 610, .2), .006, 1), (clank(.7, 1430, .11), .012, .5), (sweep(.5, [(0, 5200), (.5, 900)], [(0, 0), (.02, 1), (.5, 0)], 2.4) * 1.4, .02, 1), (clank(.3, 300, .07), .17, .6))
        put(f"spiker_{i+1}", room(y, .9, .36), -10)
    put("spikestuck", room(mix(.8, (lp(noise(.3), 1800) * exp(.3, .018) * 3 + modes(.3, [(118, 1.2, .05), (244, .8, .04)]), 0, 1), (sum(sine(.7, 196 * r * (1 + .02 * sine(.7, 23) * exp(.7, .2))) * exp(.7, .22 / r ** .5) * g for r, g in ((1, 1), (2.76, .6), (5.4, .35))), .01, .7)), .4, .2), -17)
    # ice: it creeps shut, and it goes to pieces
    for i in range(2):
        s = .55; y = np.zeros(N(s)); t0 = 0
        for k in range(24):
            f = RNG.uniform(2400, 7800); place(y, modes(.07, [(f, 1, .009), (f * 1.51, .6, .006)]) + hp(noise(.07), 4000) * exp(.07, .002) * 1.4, (k / 24) ** .7 * .42 + RNG.uniform(0, .02), RNG.uniform(.25, .9))
        put(f"freeze_{i+1}", room(y + sweep(s, [(0, 5200), (s, 7600)], [(0, 0), (.2, .5), (s, 0)], 3) * .7, .35, .2, 7000), -20)
        s = 1.0; y = hp(noise(s), 2600) * exp(s, .014) * 3 + lp(noise(s), 1200) * exp(s, .018) * 2
        for k in range(30):
            f = RNG.uniform(1500, 6800); tt = RNG.exponential(.12)
            if tt < .85: place(y, modes(.16, [(f, 1, .032), (f * 1.59, .6, .022), (f * 2.63, .35, .012)]), tt, .55 * np.exp(-tt * 2.2))
        put(f"iceshatter_{i+1}", room(y, .5, .22, 7000), -15)


def loops():
    seed(131)
    # cold spray: a leaking valve with ice in it
    L = 1.8; y = loop_noise(L, .3, 4200, 11000) * (.6 + .4 * loop_lfo(L, (5, 9, 14))) * .8 + sum(sine(L, round(f * L) / L) * g for f, g in ((3120, .1), (4710, .06))) * loop_lfo(L, (4, 7, 11), .3, 1)
    for _ in range(34):
        f = RNG.uniform(3000, 8500); place(y, modes(.05, [(f, 1, .007), (f * 1.5, .6, .005)]), RNG.uniform(0, L), RNG.uniform(.1, .45), wrap=True)
    LOOPS["icespray"] = (y, -19)
    # the hose: a pump knocking behind a hard wide jet
    L = 2.0; y = loop_noise(L, -.6, 220, 2600) * (.65 + .35 * np.abs(np.sin(np.pi * 6 * T(L) / L * 2))) * 1.6 + loop_noise(L, -.4, 1200, 4200) * .3 * loop_lfo(L, (3, 5, 8), .5, 1)
    for k in range(12):
        place(y, lp(noise(.12), 420) * exp(.12, .03) * 2 + sine(.12, 82) * exp(.12, .03) * .8, k * L / 12, .55, wrap=True)
    LOOPS["hosejet"] = (y, -17)
    # an iron ball on cobbles
    L = 1.6; y = loop_noise(L, -.7, 60, 900) * 1.5 * (.6 + .4 * sine(L, 15 / L * 1.0) ** 2)
    for k in range(29):
        place(y, modes(.09, [(RNG.uniform(120, 190), 1, .02), (RNG.uniform(330, 520), .6, .014), (RNG.uniform(900, 1500), .35, .007)]), (k + RNG.uniform(0, .5)) * L / 29, RNG.uniform(.4, 1), wrap=True)
    LOOPS["ballroll"] = (y, -18)
    # the record: eight bars of a small, sour waltz. Horn over plucked strings, all of it through a tin throat
    b = .405; L = b * 24; y = np.zeros(N(L)); t = T(L); wow = 1 + .0045 * np.sin(TAU * 13 * t / L) + .0016 * np.sin(TAU * 71 * t / L)
    tune = [(0, F5, 2), (2, E5, 1), (3, D5, 2), (5, A4, 1), (6, Bb4, 1), (7, D5, 1), (8, F5, 1), (9, E5, 2.8), (12, G5, 2), (14, F5, 1), (15, E5, 1), (16, C5, 1), (17, A4, 1), (18, G4, 1), (19, Bb4, 1), (20, Cs5, 1), (21, D5, 2.7)]
    for s0, f, n in tune:
        d = n * b * .96; w = wow[N(s0 * b) if s0 else 0:][:N(d)]; vib = 1 + .008 * np.sin(TAU * 5.8 * T(d)[:len(w)]) * np.clip(T(d)[:len(w)] / .2, 0, 1); q = saw(d, (f * w * vib) if len(w) == N(d) else f); env = adsr(d, .035, .12, .75, .09); q = svf(q, 500 + 2300 * env, 1.1) * env + .25 * sine(d, f * 2) * env; place(y, q, s0 * b, .62, wrap=True)
    for k, (r, c) in enumerate(((D3, (F4, A4)), (A3, (F4, A4)), (G3, (D4, Bb4)), (A3, (Cs4, E4)), (C4 / 2, (E4, G4)), (A3, (C4, E4)), (E3, (Cs4, G4)), (D3, (F4, A4)))):
        place(y, felt_piano(.5, r, .9), k * 3 * b, .95, wrap=True)
        for j in (1, 2):
            for f in c: place(y, felt_piano(.22, f, .75), (k * 3 + j) * b, .42, wrap=True)
    y3 = np.tile(y, 3); y3 = drive(bp(y3, 380, 3300) * .9, 1.7); y3 += .55 * svf(y3, 1050, 5, "bp") + .3 * svf(y3, 2150, 6, "bp"); y = y3[len(y):2 * len(y)]
    y = y + loop_noise(L, 0, 1800, 7000) * .045
    for k in range(70):
        place(y, hp(noise(.008), 2200) * exp(.008, .0012) * 3, RNG.uniform(0, L), RNG.uniform(.05, .4) ** 1.3, wrap=True)
    for k in range(13):  # the same scratch comes round with the record
        place(y, bp(noise(.02), 900, 4000) * exp(.02, .003) * 3, k * L / 13 + .11, .3, wrap=True)
    LOOPS["shellac"] = (y, -17)


def build():
    guns(); loops(); return SFX, LOOPS
