"""Original score. One motif, D A F G then C A F D, runs through the title, the zones and the boss.
MUSIC[name] = (stereo signal, average loudness target, loops?)."""
from lib import *

MUSIC = {}


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


class Score:
    """Beats in, stereo buses out. Everything wraps, so the end runs into the start."""

    def __init__(self, bpm, bars, sig=4, wrap=True, tail=0.0):
        self.b = 60 / bpm
        self.sec = bars * sig * self.b + tail
        self.wrap = wrap
        self.bus = {}

    def add(self, bus, x, beat, g=1.0, p=0.0, hum=0.008):
        if bus not in self.bus:
            self.bus[bus] = np.zeros((2, N(self.sec)))
        x = pan(x, p) if x.ndim == 1 else x
        place(self.bus[bus], x, max(0 if not self.wrap else -1e9, beat * self.b + (RNG.normal(0, hum) if hum else 0)), g, self.wrap)

    def out(self, bus, sec, wet, dark=4500, sd=2, g=1.0):
        x = self.bus[bus]
        if self.wrap:
            return verb_loop(x, sec, wet, dark, sd) * g
        return verb(x, sec, wet, dark, tail=0.001, sd=sd)[:, : x.shape[1]] * g


def master(x, loop=True, th=.22, ratio=2.2, air=0.35):
    """Gentle glue. Loops are run three times round so the compressor has no memory of a start."""
    n = x.shape[1]
    y = np.tile(x, 3) if loop else x
    y = np.vstack([hp(c, 32) for c in y])
    m, s = (y[0] + y[1]) / 2, (y[0] - y[1]) / 2
    y = np.vstack([m + hp(s, 160) * 1.12, m - hp(s, 160) * 1.12])  # keep the bass in the middle
    y = np.vstack([c - .25 * lp(c, 90) + air * hp(c, 900) for c in y])  # tilt towards what a phone can play
    y = y / (np.sqrt((y ** 2).mean()) + 1e-9) * .16
    y = comp(y, th, ratio, .015, .25)
    return y[:, n:2 * n] if loop else y


# --------------------------------------------------------- more players
def pizz(f, vel=.8, sec=.9):
    t = T(sec)
    y = np.zeros(len(t))
    for k in range(1, 13):
        if f * k > 9000: break
        y += np.sin(np.pi * k * .21) / k ** .9 * np.exp(-t / (.34 / (1 + .5 * k) * (150 / f) ** .3)) * np.sin(TAU * f * k * (1 + .0002 * k * k) * t)
    c = bp(noise(.04), 600, 4500) * exp(.04, .005) * 1.2
    y[: len(c)] += c * vel
    b = .5 * svf(y, 220, 5, "bp") + .4 * svf(y, 440, 5, "bp")
    return lp(y + b, 1200 + 4200 * vel) * vel * np.minimum(1, t / .002) * np.clip((sec - t) / .1, 0, 1)


def pad(freqs, sec, a, r, cut=900, move=.3, det=.004):
    """Slow bowed choir: several detuned voices, opened and closed by a breath."""
    out = np.zeros((2, N(sec)))
    t = T(sec)
    env = np.clip(t / a, 0, 1) ** 1.2 * np.clip((sec - t) / r, 0, 1) ** 1.2
    for i, f in enumerate(freqs):
        for s in (-1, 1):
            w = saw(sec, f * (1 + s * det * RNG.uniform(.5, 1) + .0015 * np.sin(TAU * RNG.uniform(.1, .3) * t + RNG.uniform(0, 6))), RNG.uniform())
            c = cut * (1 + move * np.sin(TAU * RNG.uniform(.05, .13) * t + RNG.uniform(0, 6))) * (.5 + .5 * env)
            out += pan(svf(w, c, .8), s * (.3 + .55 * i / max(1, len(freqs) - 1)))
    return out * env / len(freqs) * .7


def horn(f, sec, vel=.8, a=.07):
    """Low brass: brightness follows loudness."""
    t = T(sec)
    env = np.clip(t / a, 0, 1) * np.clip((sec - t) / .16, 0, 1) * (.72 + .28 * np.exp(-t / .25))
    fr = f * (1 - .012 * np.exp(-t / .035) + .0025 * np.sin(TAU * 4.8 * t) * np.clip(t - .3, 0, 1))
    s = saw(sec, fr, .2) + .7 * saw(sec, fr * 1.003, .6) + .3 * saw(sec, fr * .997, .9)
    y = svf(s, 180 + f + 2300 * env ** 2 * vel, .9)
    return drive(y * .5, 1.4) * env * vel


def taiko(vel=1.0, f=62, sec=1.1):
    y = sine(sec, f * (1 + .7 * exp(sec, .03))) * exp(sec, .26, .001) + .5 * sine(sec, f * 1.58 * (1 + .4 * exp(sec, .02))) * exp(sec, .1)
    y += lp(noise(sec), 1300) * exp(sec, .018) * 2.2 * vel + bp(noise(sec), 1500, 5000) * exp(sec, .006) * 1.2 * vel
    k = 8 * f if f < 60 else 6 * f  # the skin, which is all a phone speaker hears of a big drum
    y += (.55 * sine(sec, k * (1 + .25 * exp(sec, .012))) * exp(sec, .045) + .35 * sine(sec, k * 1.5) * exp(sec, .03) + bp(noise(sec), 350, 1100) * exp(sec, .035) * 2.0) * vel
    return drive(y * vel, 1.7)


def frame(vel=.7, f=128):
    return (sine(.4, f * (1 + .3 * exp(.4, .015))) * exp(.4, .08) + bp(noise(.4), 400, 3200) * exp(.4, .022) * 1.4) * vel


def stick(vel=.5):
    return (modes(.12, [(860, .7, .012), (1730, .6, .009), (3100, .4, .006)]) + hp(noise(.12), 3000) * exp(.12, .008) * .5) * vel


def shaker(vel=.4, sec=.09):
    return hp(noise(sec), 5500) * curve(sec, [(0, 0), (.014, 1), (sec, 0)], 1.5) * vel


def anvil(vel=.6, f=410):
    return (modes(1.2, [(f, .8, .3), (f * 1.73, .7, .24), (f * 2.61, .6, .2), (f * 4.12, .4, .12), (f * 6.3, .25, .07)]) + bp(noise(1.2), 2000, 9000) * exp(1.2, .008)) * vel


def riser(sec, f0=200, f1=5000):
    t = T(sec)
    return svf(noise(sec), f0 * (f1 / f0) ** (t / sec), 1.2, "bp") * (t / sec) ** 2.2


Dm, Bb, Gm, F, C, A7, Eb, Am = [38, 50, 53, 57], [34, 50, 53, 58], [43, 50, 55, 58], [41, 48, 53, 57], [36, 48, 52, 55], [33, 49, 52, 55], [39, 51, 55, 58], [33, 48, 52, 57]


# --------------------------------------------------------- title and depot
def title():
    """72 bpm, 24 bars. Piano alone, then cello with the motif, bells, a turn to F major, home."""
    seed(101)
    s = Score(72, 24)
    prog = [Dm, Bb, F, C, Dm, Bb, F, C, Dm, Bb, Gm, A7, Gm, C, F, Bb, Gm, C, Am, Dm, Bb, F, Gm, A7]
    for bar, ch in enumerate(prog):
        q = bar * 4
        soft = .42 if bar < 4 else .5 if bar < 12 else .6 if bar < 20 else .46
        up = [ch[1], ch[2], ch[3], ch[2] + 12, ch[3], ch[2]] if bar % 4 != 3 else [ch[1], ch[3], ch[2] + 12, ch[3] + 12, ch[3], ch[2]]
        s.add("piano", felt_piano(3.4, hz(ch[0]), soft + .08), q, .85, -.25)
        if bar >= 12: s.add("piano", felt_piano(2.8, hz(ch[0] + 12), soft - .1), q + .02, .4, -.2)
        for k, m in enumerate(up):
            s.add("piano", felt_piano(2.3, hz(m), soft * RNG.uniform(.72, .95)), q + .5 + k * .5 + (.02 if k % 2 else 0), .62, -.2 + .09 * k)
        # pads breathe underneath from bar 5
        if bar >= 4 and bar % 2 == 0:
            nx = prog[(bar + 1) % 24]
            for c, o in ((ch, 0), (nx, 4)):
                s.add("pad", pad([hz(m) for m in c[1:]], 4.6 * s.b, 1.2, 1.4, 700 if bar < 12 else 1000), q + o - .3, .34 if bar < 12 else .46, 0, 0)
    # right hand answers in the opening
    for beat, m, v in ((3, 69, .4), (3.5, 72, .42), (7, 65, .4), (11.5, 69, .42), (12, 67, .44), (15, 64, .4)):
        s.add("piano", felt_piano(2.6, hz(m), v), beat, .8, .25)
    # cello: motif stated plainly, then opened out (beat, note, length)
    mel = [(16, 62, 2), (18, 57, 1), (19, 65, 1), (20, 67, 3), (23, 65, 1), (24, 60, 2), (26, 57, 1), (27, 65, 1), (28, 64, 3.6),
           (32, 62, 2), (34, 57, 1), (35, 65, 1), (36, 70, 2.5), (38.5, 69, .5), (39, 67, 1), (40, 67, 1.5), (41.5, 65, .5), (42, 62, 2), (44, 61, 3.7),
           (48, 70, 2), (50, 69, 1), (51, 67, 1), (52, 67, 1.5), (53.5, 64, .5), (54, 72, 2), (56, 69, 3), (59, 65, 1), (60, 65, 1), (61, 67, 1), (62, 62, 2),
           (64, 70, 1.5), (65.5, 69, .5), (66, 67, 2), (68, 72, 2), (70, 76, 2), (72, 72, 2), (74, 69, 2), (76, 69, 1), (77, 65, 1), (78, 62, 2),
           (80, 62, 2), (82, 57, 1), (83, 58, 1), (84, 57, 3.6), (88, 58, 2), (90, 55, 2), (92, 57, 2), (94, 52, 2)]
    for b, m, d in mel:
        v = .52 if b < 48 else .66 if b < 80 else .46
        s.add("cello", bowed(d * s.b + .22, hz(m - 12), v, .13, .3, .005, .9, (.75, 1, .85)), b - .05, 1.0, .12, .012)
        if 48 <= b < 80:
            s.add("cello", bowed(d * s.b + .22, hz(m), v * .5, .2, .3, .005, .8, (.7, 1, .8)), b - .02, .55, -.3, .015)
    for bar in range(12, 24):  # low cello
        s.add("cello", bowed(4 * s.b + .4, hz(prog[bar][0]), .42, .5, .5, .003, .6), bar * 4 - .1, .75, -.1)
    # bells ring the motif over the turn, and once at the end like a far tower
    for b, m, g in ((48, 74, .5), (50, 69, .4), (52, 77, .45), (54, 79, .5), (56, 72, .4), (58, 69, .35), (60, 65, .35), (62, 62, .4), (66, 74, .4), (70, 79, .4), (72, 76, .35), (80, 50, .9), (88, 50, .7), (0, 50, .6)):
        s.add("bell", bell(5 if m < 60 else 3.2, hz(m), 4.4 if m < 60 else 2.4, .85, .16), b, g * .42, .35 if m >= 60 else -.3)
    y = s.out("piano", 2.4, .3, 4200, 21, 1.0) + s.out("cello", 2.6, .34, 3800, 22, .95) + s.out("pad", 3.2, .45, 3200, 23, .9) + s.out("bell", 3.6, .5, 4200, 24, .8)
    MUSIC["title"] = (master(y), -19, True)


# --------------------------------------------------------- zones: four layers in step
ZB, ZBARS = 80, 16
ZP = [Dm, Dm, Bb, F, Gm, Dm, Eb, A7]  # two bars each


def zone():
    beat = lambda bar: bar * 4
    # 0. drone
    seed(201)
    s = Score(ZB, ZBARS)
    for i, ch in enumerate(ZP):
        q = beat(i * 2)
        root = ch[0]
        s.add("low", bowed(8 * s.b + 1.2, hz(root), .55, 1.1, 1.2, .002, .5, (.6, 1, .8, .7)), q - .4, 1.0, -.12)
        s.add("low", bowed(8 * s.b + 1.2, hz(root + 7 if i != 7 else root + 12), .4, 1.6, 1.4, .003, .5, (.4, .8, 1, .5)), q - .3, .65, .2)
        s.add("air", pad([hz(m + 12) for m in ch[1:]], 8 * s.b + 1.5, 2.2, 2.0, 620), q - .5, .3, 0, 0)
        w = svf(shaped(8 * s.b, -.3), loop_lfo(8 * s.b, (1, 2, 3), 500, 1700), 5, "bp") * np.sin(np.pi * T(8 * s.b) / (8 * s.b)) ** 1.5
        s.add("air", w, q, .22, -.6 if i % 2 else .6)
    for b, m, g in ((6, 62, .5), (15, 57, .35), (22, 65, .4), (31, 67, .4), (38, 60, .35), (46, 57, .4), (54, 65, .3), (61, 61, .35)):
        s.add("bell", lp(bell(5, hz(m), 4, .75, .08), 2200), b, g * .3, RNG.uniform(-.6, .6))
    d = s.out("low", 2.8, .35, 2400, 31, 1) + s.out("air", 3.4, .5, 3400, 32, .9) + s.out("bell", 4, .7, 3400, 33, .7)
    MUSIC["zone_drone"] = (master(d, th=.3), -24, True)

    # 1. pulse: plucked low strings, 3+3+2, with the motif in fragments on felt piano
    seed(202)
    s = Score(ZB, ZBARS)
    for bar in range(ZBARS):
        ch = ZP[bar // 2]
        q = beat(bar)
        pat = [0, 1.5, 3, 3.5] if bar % 4 != 3 else [0, .75, 1.5, 2.25, 3, 3.5]
        cell = [ch[0] + 12, ch[1], ch[0] + 12, ch[2]] if bar % 2 == 0 else [ch[0] + 12, ch[2], ch[1], ch[0] + 12]
        for k, o in enumerate(pat):
            s.add("pizz", pizz(hz(cell[k % 4]), .85 if k == 0 else .62), q + o, .8, -.25)
        for e in range(8):  # quiet high eighths, in and out of the light
            v = .2 + .12 * np.sin(np.pi * ((bar * 8 + e) % 32) / 32) + (.08 if e in (0, 3, 6) else 0)
            m = [ch[1], ch[2], ch[3], ch[2]][e % 4] + 12
            s.add("tick", pizz(hz(m), v + .1, .35), q + e * .5, .5, .45 if e % 2 else .1)
    for b, m, v in ((8, 74, .45), (10, 69, .4), (11, 77, .42), (12, 79, .46), (24, 72, .42), (26, 69, .4), (27, 65, .38), (28, 72, .42), (40, 74, .45), (42, 69, .4), (43, 77, .43), (44, 79, .48), (45.5, 77, .4), (48, 79, .45), (50, 75, .42), (52, 70, .4), (56, 69, .44), (58, 73, .42), (60, 76, .46)):
        s.add("piano", felt_piano(2.6, hz(m), v), b, .7, .3)
    d = s.out("pizz", 1.4, .22, 3200, 34, 1) + s.out("tick", 1.8, .35, 4500, 35, .8) + s.out("piano", 2.8, .45, 3800, 36, .75)
    MUSIC["zone_pulse"] = (master(d), -23, True)

    # 2. percussion
    seed(203)
    s = Score(ZB, ZBARS)
    for bar in range(ZBARS):
        q = beat(bar)
        big = {0: [(0, 1), (1.5, .55), (3, .8)], 1: [(0, .9), (2.5, .5), (3, .75)], 2: [(0, 1), (1.5, .6), (2.75, .5), (3, .8)], 3: [(0, .9), (1.5, .6), (3, .7), (3.5, .85)]}[bar % 4]
        for o, v in big:
            s.add("drum", taiko(v, 55 if o != 3 else 73.4), q + o, .95, -.08, .005)
        for o, v in ((1, .5), (2, .35), (2.25, .22), (3.75, .3)) if bar % 2 else ((1, .5), (1.75, .24), (2.5, .36)):
            s.add("frame", frame(v, (146.8, 130.8, 110)[bar % 3]), q + o, .9, .3, .006)
        for e in range(16):
            v = (.34 if e % 4 == 0 else .2 if e % 2 == 0 else .11) * RNG.uniform(.8, 1.1)
            if bar >= 4 or e % 2 == 0:
                s.add("top", shaker(v), q + e * .25, .8, .5 if e % 2 else .35, .004)
        for o in ((.75, 2.75) if bar % 2 else (2.75, 3.25)):
            s.add("top", stick(.38), q + o, .7, -.55, .005)
        if bar % 4 == 2: s.add("metal", anvil(.42, 388), q + 1, .5, .55)
        if bar % 8 == 5: s.add("metal", anvil(.36, 512), q + 2.5, .5, -.6)
        if bar in (7, 15):  # fills back into the loop
            for k, o in enumerate((2, 2.25, 2.5, 2.75, 3, 3.25, 3.5, 3.75)):
                s.add("drum", taiko(.4 + .07 * k, (110, 98, 98, 87.3, 87.3, 73.4, 73.4, 55)[k], .6), q + o, .8, -.5 + k * .14, .004)
    d = s.out("drum", 1.7, .28, 2200, 37, 1) + s.out("frame", 1.3, .28, 3500, 38, .9) + s.out("top", 1.0, .16, 6500, 39, .8) + s.out("metal", 2.6, .5, 4500, 40, .7)
    MUSIC["zone_perc"] = (master(d, th=.3, ratio=2.5, air=.9), -20, True)

    # 3. full: massed cellos carry the motif, brass swells, high strings shiver
    seed(204)
    s = Score(ZB, ZBARS)
    mel = [(0, 62, 2), (2, 57, 1), (3, 65, 1), (4, 67, 3), (7, 65, 1), (8, 62, 2), (10, 57, 1), (11, 65, 1), (12, 69, 4),
           (16, 70, 2), (18, 69, 1), (19, 65, 1), (20, 65, 2), (22, 67, 2), (24, 60, 2), (26, 57, 1), (27, 65, 1), (28, 72, 2), (30, 69, 2),
           (32, 70, 1.5), (33.5, 69, .5), (34, 67, 2), (36, 62, 2), (38, 67, 2), (40, 69, 2), (42, 65, 1), (43, 62, 1), (44, 57, 4),
           (48, 67, 2), (50, 70, 1), (51, 75, 1), (52, 74, 2), (54, 70, 2), (56, 69, 2), (58, 73, 2), (60, 76, 2.5), (62.5, 73, 1.5)]
    for b, m, d in mel:
        for oc, g, p in ((-12, 1, -.3), (0, .55, .35)):
            s.add("mel", bowed(d * s.b + .2, hz(m + oc), .8, .08, .22, .006, 1.15, (.8, 1, .9)), b - .03, g, p + RNG.uniform(-.08, .08), .012)
    for i, ch in enumerate(ZP):
        q = beat(i * 2)
        for k, (o, ln, v) in enumerate(((0, 3, .75), (4, 2.6, .85))):
            for m in (ch[0], ch[0] + 12, ch[1] if ch[1] - ch[0] > 11 else ch[1] + 12):
                s.add("brass", horn(hz(m), ln * s.b, v, .22 if k == 0 else .12), q + o, .34, (-.35, .0, .35)[(m + k) % 3])
        n = N(8 * s.b)
        tr = np.tile(np.hanning(N(s.b / 6)), n // N(s.b / 6) + 1)[:n] * .7 + .3
        for m, p in ((ch[2] + 24, -.7), (ch[3] + 24, .7)):
            s.add("high", bowed(8 * s.b, hz(m), .34, .6, .5, .002, 1.3, (.5, .8, 1, .7)) * tr, q, .55, p, 0)
        s.add("bell", bell(4.5, hz(ch[0] + 12 if ch[0] > 36 else ch[0] + 24), 3.6, .95, .35), q, .5, 0)
    d = s.out("mel", 2.4, .3, 4200, 41, 1.1) + s.out("brass", 2.4, .3, 2800, 42, .9) + s.out("high", 2.8, .4, 5500, 43, .6) + s.out("bell", 3.4, .45, 4000, 44, .6)
    MUSIC["zone_full"] = (master(d), -20, True)


# --------------------------------------------------------- boss
def boss():
    """132 bpm, 24 bars. The motif in low brass at half speed over a 3+3+2 engine."""
    seed(301)
    s = Score(132, 24)
    prog = [Dm, Dm, Eb, Dm, Dm, Dm, Bb, A7, Gm, Gm, Dm, Dm, Eb, Eb, A7, A7, Dm, Eb, Dm, Bb, Gm, Eb, A7, A7]
    for bar, ch in enumerate(prog):
        q = bar * 4
        r = ch[0] if ch[0] > 34 else ch[0] + 12
        for e in range(16):
            acc = e in (0, 3, 6, 8, 11, 14)
            m = r + (0 if acc or e % 4 else 12) + (1 if (e in (6, 14) and bar % 4 == 3) else 0)
            s.add("eng", bowed(.25 * s.b * (1.5 if acc else 1.0) + .03, hz(m), .95 if acc else .55, .012, .05, 0, 1.5), q + e * .25, (.95 if acc else .55) * (.5 if 16 <= bar < 20 else 1), -.35 if e % 2 else .3, .003)
        calm = 16 <= bar < 20  # the floor drops out before the last climb
        for o, v in ((0, .8),) if calm else ((0, 1), (.75, .7), (1.5, .85), (2, .95), (2.75, .7), (3.5, .85)):
            s.add("drum", taiko(v, 55 if o in (0, 2) else 73.4, .7), q + o, .85, -.1, .003)
        for o in () if calm else (1, 3):
            s.add("snap", frame(.95, 170) + bp(noise(.4), 1500, 7000) * exp(.4, .05) * .8, q + o, .75, .12, .003)
        for e in range(8 if bar < 8 else 16):
            s.add("top", shaker(.3 if e % 2 == 0 else .18, .06), q + e * (.5 if bar < 8 else .25), .7, .45, .003)
        if bar % 2 == 0: s.add("metal", anvil(.6, 330 if bar % 4 else 392), q, .5, .5)
        if bar % 4 == 0: s.add("bell", bell(5, hz(38 if bar % 8 else 50), 4, 1.05, .6, .0016), q, .8, 0)
        if bar % 8 == 7:
            for k in range(8):
                s.add("drum", taiko(.5 + .06 * k, (110, 110, 98, 98, 87.3, 87.3, 73.4, 73.4)[k], .5), q + 2 + k * .25, .8, -.6 + .17 * k, .003)
            s.add("rise", riser(4 * s.b), q, .7, 0, 0)
    mel = [(0, 50, 4), (4, 45, 2), (6, 53, 2), (8, 55, 6), (14, 53, 2), (16, 48, 4), (20, 45, 2), (22, 53, 2), (24, 50, 4), (28, 49, 4),
           (32, 58, 3), (35, 57, 1), (36, 55, 4), (40, 53, 2), (42, 57, 2), (44, 50, 4), (48, 51, 3), (51, 55, 1), (52, 58, 4), (56, 57, 4), (60, 61, 4),
           (64, 62, 4), (68, 58, 2), (70, 55, 2), (72, 57, 2), (74, 53, 2), (76, 53, 2), (78, 50, 2), (80, 55, 3), (83, 58, 1), (84, 63, 4), (88, 61, 4), (92, 57, 4)]
    for b, m, d in mel:
        for oc, g, p in ((0, 1, -.2), (-12, .8, .2)):
            s.add("brass", horn(hz(m + oc), d * s.b * .96, .95, .05), b, .62 * g, p)
        if b >= 32:
            s.add("str", bowed(d * s.b + .1, hz(m + 12), .85, .05, .15, .007, 1.3), b, .6, -.45, .01)
            s.add("str", bowed(d * s.b + .1, hz(m + 24), .6, .06, .15, .007, 1.2), b, .4, .5, .01)
    for i in range(12):  # shivering seconds up high
        ch = prog[i * 2]
        n = N(8 * s.b)
        tr = np.tile(np.hanning(N(s.b / 4)), n // N(s.b / 4) + 2)[:n]
        for m, p in ((ch[2] + 24, -.8), (ch[2] + 25, .8)):
            s.add("str", bowed(8 * s.b, hz(m), .3, .3, .3, 0, 1.3, (.3, .6, 1)) * tr, i * 8, .35 if i % 2 else .22, p, 0)
    y = s.out("eng", 1.3, .16, 3200, 51, .9) + s.out("drum", 1.6, .24, 2200, 52, 1.0) + s.out("snap", 1.4, .25, 4000, 53, .7) + s.out("top", .8, .12, 7000, 54, .6) \
        + s.out("metal", 2.4, .45, 4500, 55, .5) + s.out("bell", 3.2, .45, 4000, 56, .7) + s.out("brass", 2.2, .28, 3000, 57, 1.0) + s.out("str", 2.2, .3, 5000, 58, .8) + s.out("rise", 1.5, .3, 5000, 59, .35)
    MUSIC["boss"] = (master(y, th=.2, ratio=3, air=.7), -16.5, True)


# --------------------------------------------------------- draft and pause
def draft():
    seed(401)
    s = Score(64, 8)
    prog = [Bb, F, Gm, Dm, Bb, F, Eb, A7]
    for bar, ch in enumerate(prog):
        q = bar * 4
        s.add("pad", pad([hz(m) for m in ch[1:]] + [hz(ch[2] + 12)], 5 * s.b, 1.3, 1.5, 850), q - .3, .5, 0, 0)
        s.add("piano", felt_piano(3.5, hz(ch[0] + 12), .42), q, .7, -.2)
        for k, m in enumerate((ch[2], ch[3], ch[1] + 12)):
            s.add("piano", felt_piano(2.6, hz(m), .34), q + 1 + k * .75, .6, -.1 + .15 * k)
    for b, m in ((2, 74), (6, 69), (10, 77), (14, 79), (18, 72), (22, 69), (26, 67), (30, 64)):
        s.add("bell", bell(4, hz(m), 3, .8, .06), b, .3, .4 if b % 4 else -.3)
    y = s.out("pad", 3.2, .45, 3200, 61, 1) + s.out("piano", 2.8, .4, 3800, 62, .9) + s.out("bell", 3.6, .6, 4000, 63, .7)
    MUSIC["draft"] = (master(y), -23, True)


# --------------------------------------------------------- stings
def stings():
    seed(501)
    s = Score(96, 2, wrap=False, tail=3.6)
    for b, m in ((0, 62), (.5, 57), (1, 65), (1.5, 67), (2, 69), (3, 74)):
        s.add("a", bowed((1 if b < 2 else 1.2 if b < 3 else 4.6) * s.b + .15, hz(m), .85, .05, .5, .006, 1.2), b, .8, -.25)
        s.add("a", bowed((1 if b < 2 else 1.2 if b < 3 else 4.6) * s.b + .15, hz(m - 12), .85, .05, .5, .006, 1.1), b, .9, .2)
        s.add("b", bell(3, hz(m + 12), 2.2, 1, .3), b, .4, .4)
    for b, ch, v in ((0, Dm, .6), (2, F, .8), (3, [38, 50, 54, 57], .9)):  # last chord turns to D major
        for m in ch:
            s.add("br", horn(hz(m), (1.9 if b < 3 else 4.2) * s.b, v, .06), b, .4, RNG.uniform(-.4, .4))
        s.add("d", taiko(v, 73.4), b, .9)
    s.add("b", bell(5, hz(50), 4, 1, .5), 3, .8, 0); s.add("b", bell(4, hz(66), 3, 1, .3), 3.06, .35, -.4); s.add("b", bell(4, hz(81), 2.4, 1, .3), 3.12, .3, .5)
    y = s.out("a", 2.2, .3, 4200, 71) + s.out("b", 3, .4, 4500, 72, .8) + s.out("br", 2.2, .3, 3000, 73, .9) + s.out("d", 1.6, .3, 2200, 74, .9)
    MUSIC["victory"] = (fade(master(y, False), .001, 1.2), -17, False)
    seed(502)
    s = Score(60, 4, 1, wrap=False, tail=3.0)
    for b, m, d in ((0, 62, 1), (1, 57, .7), (1.7, 53, .8), (2.5, 50, 3.6)):
        s.add("a", bowed(d + .25, hz(m - 12), .6, .12, .5 if b < 2 else 2.2, .006, .7), b, 1, -.1)
    s.add("p", felt_piano(4, hz(38), .55), 0, .8, -.2)
    for b, m in ((2.5, 38), (2.52, 50), (2.54, 53), (2.56, 57)):
        s.add("p", felt_piano(4, hz(m), .5), b, .7, 0)
    s.add("b", lp(bell(4.4, hz(38), 4, .8, .2), 1800), 2.5, .7, 0)
    y = s.out("a", 3, .4, 3000, 75) + s.out("p", 3, .4, 3200, 76, .9) + s.out("b", 4, .6, 2400, 77, .7)
    MUSIC["defeat"] = (fade(master(y, False), .001, 1.8), -19, False)


def build():
    title(); zone(); boss(); draft(); stings()
    return MUSIC


if __name__ == "__main__":
    import time
    for f in (title, zone, boss, draft, stings):
        t = time.time(); f(); print(f.__name__, round(time.time() - t, 1), "s")
