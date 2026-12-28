"""The score's moving parts: a color layer and a drum layer for each area, the depot at rest, what a boss adds as it is worn down, and the single
notes src/audio/score.ts plays live. Everything in a zone keeps to 80 bpm and the chords ZP of music.py, so any layer fits over any other.
Old Town's color and drums are zone_pulse and zone_perc in music.py.   python areas.py [OUT_DIR] makes only these files."""
import json, os, pickle, subprocess, sys, tempfile
from lib import *
import lib, music
from music import Score, hz, master, pizz, pad, horn, taiko, frame, stick, shaker, anvil, riser, ZB, ZBARS, ZP, Dm, Bb, Gm, F, C, A7, Eb, Am

R = lambda a, b: lib.RNG.uniform(a, b)
AREAS, NOTES = {}, {}
D3 = 1 / 3


# ------------------------------------------------------------------ players
def nylon(f, vel=.6, sec=1.8):
    """a gut-string guitar, plucked with the thumb"""
    t = T(sec); y = np.zeros(len(t))
    for k in range(1, 15):
        if f * k > 7000: break
        y += np.sin(np.pi * k * .27) / k ** (1.35 - .3 * vel) * np.exp(-t * (1 + .42 * k) / (1.15 * (196 / f) ** .4)) * (np.sin(TAU * f * k * (1 + .00006 * k * k) * t) + .3 * np.sin(TAU * f * k * 1.0009 * t))
    th = lp(noise(.05), 900) * exp(.05, .008) * .8; y[: len(th)] += th * vel
    y = y + .25 * svf(y, 105, 4, "bp") + .3 * svf(y, 215, 4, "bp")
    return y * vel * np.minimum(1, t / .0025) * np.clip((sec - t) / .15, 0, 1)


def reed(f, sec, vel=.6, a=.14, r=.3, wet=.004, cut=1500):
    """two brass reeds a hair apart: a pocket accordion, breathing"""
    t = T(sec); br = 1 + .06 * np.sin(TAU * R(.18, .3) * t + R(0, 6)); env = np.clip(t / a, 0, 1) ** 1.3 * np.clip((sec - t) / r, 0, 1) ** 1.3 * br
    y = saw(sec, f * (1 - .006 * np.exp(-t / .05)), .1) + .85 * saw(sec, f * (1 + wet), .6) + .3 * saw(sec, f * 2 * (1 - wet / 2), .3)
    y = svf(y, cut * (.35 + .65 * env) + f, .8) + .35 * svf(y, 850, 3, "bp")
    return hp(y, 120) * env * vel * .42


def whistle(f, sec, vel=.6, a=.09, r=.25, bend=-.03):
    """a wooden whistle: mostly one tone, and the breath around it"""
    t = T(sec); env = np.clip(t / a, 0, 1) ** 1.2 * np.clip((sec - t) / r, 0, 1) ** 1.4
    fr = f * (1 + bend * np.exp(-t / .05) + .0055 * np.sin(TAU * 4.6 * t) * np.clip((t - .45) / .5, 0, 1))
    return (sine(sec, fr) + .16 * sine(sec, fr * 2) * env + .06 * sine(sec, fr * 3) * env + svf(noise(sec), f * 1.02, 14, "bp") * 1.1 + bp(noise(sec), 1800, 6000) * .05 * (exp(sec, .06) * 3 + 1)) * env * vel * .7


def vibes(f, sec=2.6, vel=.6, motor=4.6):
    t = T(sec)
    y = np.exp(-t / 1.25 * (f / 440) ** .4) * np.sin(TAU * f * t) + .22 * vel * np.exp(-t / .22) * np.sin(TAU * f * 3.984 * t) + .07 * vel * np.exp(-t / .06) * np.sin(TAU * f * 9.6 * t)
    return y * (1 - .28 * (.5 + .5 * np.sin(TAU * motor * t))) * vel * np.minimum(1, t / .003) * np.clip((sec - t) / .3, 0, 1)


def kalimba(f, sec=1.1, vel=.6):
    t = T(sec); y = np.exp(-t / .42) * np.sin(TAU * f * t) + .2 * np.exp(-t / .05) * np.sin(TAU * f * 5.42 * t) + .16 * np.exp(-t / .3) * np.sin(TAU * f * 2.003 * t)
    k = bp(noise(.03), 300, 2200) * exp(.03, .005); y[: len(k)] += k * .9
    return y * vel * np.minimum(1, t / .0015) * np.clip((sec - t) / .1, 0, 1)


def dulcimer(f, sec=1.6, vel=.6):
    """hammered steel, two strings to a note"""
    t = T(sec); y = np.zeros(len(t))
    for k in range(1, 13):
        if f * k > 8500: break
        y += abs(np.sin(np.pi * k * .12)) / k ** .8 * np.exp(-t * (1 + .3 * k) / .75) * (np.sin(TAU * f * k * (1 + .00012 * k * k) * t) + .8 * np.sin(TAU * f * k * 1.0016 * t + 1))
    c = bp(noise(.02), 900, 4500) * exp(.02, .003); y[: len(c)] += c * .5
    return y * vel * .7 * np.minimum(1, t / .0012) * np.clip((sec - t) / .12, 0, 1)


def tine(f, sec=1.7, vel=.6):
    """one tooth of a music box comb"""
    t = T(sec); y = np.exp(-t / .75) * np.sin(TAU * f * t) + .3 * np.exp(-t / .09) * np.sin(TAU * f * 6.27 * t) + .1 * np.exp(-t / .5) * np.sin(TAU * f * 2.0 * t)
    c = hp(noise(.012), 2500) * exp(.012, .002); y[: len(c)] += c * .5
    return y * vel * np.minimum(1, t / .0012) * np.clip((sec - t) / .15, 0, 1)


def epiano(f, sec=2.0, vel=.5):
    t = T(sec); return np.sin(TAU * f * t + (.9 * vel * np.exp(-t / .5)) * np.sin(TAU * f * t) + .25 * vel * np.exp(-t / .08) * np.sin(TAU * f * 14 * t)) * np.exp(-t / .9) * vel * np.minimum(1, t / .004) * np.clip((sec - t) / .2, 0, 1)


def choir(freqs, sec, a, r, vowel=((420, 1), (900, .55), (2500, .1)), det=.005):
    """voices with their mouths nearly closed"""
    t = T(sec); env = np.clip(t / a, 0, 1) ** 1.3 * np.clip((sec - t) / r, 0, 1) ** 1.3; out = np.zeros((2, len(t)))
    for i, f in enumerate(freqs):
        for s in (-1, 0, 1):
            w = saw(sec, f * (1 + s * det * R(.5, 1) + .004 * np.sin(TAU * R(4.2, 5.4) * t + R(0, 6)) * np.clip(t - .4, 0, 1)), R(0, 1)); y = sum(g * svf(w, q, 5, "bp") for q, g in vowel) + .25 * lp(w, 300)
            out += pan(y, .7 * s + R(-.15, .15))
    return out * env / len(freqs) * .5


def bowl(f, sec, a=.9):
    """metal under a slow bow"""
    t = T(sec); env = np.clip(t / a, 0, 1) ** 1.5 * np.clip((sec - t) / (sec * .45), 0, 1) ** 1.5
    return sum(g * np.sin(TAU * f * k * t + R(0, 6)) * (1 + .3 * np.sin(TAU * R(.3, 1.1) * t + R(0, 6))) for k, g in ((1, 1), (2.76, .3), (5.4, .08))) * env * .5


def oildrum(vel=.6, f=147):
    return (modes(.9, [(f, 1, .16), (f * 1.52, .8, .13), (f * 2.29, .6, .1), (f * 3.6, .4, .06), (f * 5.1, .3, .04)]) + bp(noise(.9), 500, 2600) * exp(.9, .018) * .9) * vel


def logdrum(vel=.6, f=196):
    return (sine(.4, f * (1 + .06 * exp(.4, .02))) * exp(.4, .11) + .35 * sine(.4, f * 2.7) * exp(.4, .035) + bp(noise(.4), 400, 1600) * exp(.4, .008)) * vel


def brush(vel=.4, sec=.16):
    return bp(noise(sec), 1400, 7500) * curve(sec, [(0, 0), (.012, 1), (.05, .45), (sec, 0)], 1.3) * vel


def snare(vel=.5):
    return (sine(.2, 185 * (1 + .3 * exp(.2, .01))) * exp(.2, .045) * .8 + bp(noise(.2), 1200, 6500) * exp(.2, .05)) * vel


def wobble(x, depth=.0016, cyc=(5, 11)):
    """tape that no longer runs true. It comes round with the loop"""
    n = x.shape[-1]; t = np.arange(n); d = sum(np.sin(TAU * c * t / n + i) for i, c in enumerate(cyc)) * depth * SR * .5
    i = np.arange(n) + d; return np.vstack([np.interp(i, np.arange(-2000, n + 2000), np.concatenate([c[-2000:], c, c[:2000]])) for c in x])


def thin(y, k=.5, f=170):
    """a phone plays nothing down there, so less of it goes to the bottom and more to where it can be heard"""
    n = y.shape[1]; y = np.tile(y, 2)  # twice round, so the filters come in already running
    return np.vstack([c - k * lp(c, f, 1) + .5 * bp(c, 380, 1500, 1) for c in y])[:, n:]


# ------------------------------------------------------------------ colors: 16 bars each
def rows():
    """The Rows: a porch, a guitar in three, and a squeezebox someone left behind"""
    seed(611); s = Score(ZB, ZBARS)
    for bar in range(16):
        ch = ZP[bar // 2]; q = bar * 4; hi = [ch[1] + 12 if ch[1] < 50 else ch[1], ch[2], ch[3], ch[1] + 12]
        s.add("gtr", nylon(hz(ch[0] + (12 if ch[0] < 36 else 0)), .75, 2.4), q, .9, -.2); s.add("gtr", nylon(hz(ch[0] + 19 if ch is not A7 else 52), .55, 1.8), q + 2, .75, -.15)
        pat = [(2, 1), (4, 2), (5, 1), (8, 2), (10, 3), (11, 2)] if bar % 4 != 3 else [(1, 1), (2, 2), (4, 3), (5, 2), (7, 1), (8, 2), (9, 3), (11, 1)]
        for k, i in pat: s.add("gtr", nylon(hz(hi[i]), R(.36, .5), 1.7), q + k * D3, .7, .05 + .12 * i, .012)
        if bar % 2 == 0:
            for m in ch[1:]: s.add("reed", reed(hz(m + (12 if m < 53 else 0)), 7.2 * s.b, .34, 1.4, 1.8, .005, 900), q + .1, .3, (m % 5 - 2) * .22, .02)
    for b, m, d in ((12, 69, 1.6), (13.67, 67, .5), (14.33, 65, 1.4), (28, 62, 1.3), (29.33, 57, .6), (30, 65, 1.8), (44, 65, 1.3), (45.33, 64, .6), (46, 62, 1.7), (60, 61, 1.3), (61.33, 64, .6), (62, 67, 1.6)):
        s.add("reed", reed(hz(m), d * s.b + .3, .62, .09, .3, .004, 1500), b, .62, .3, .012)
    y = s.out("gtr", 1.5, .22, 3600, 111, 1) + s.out("reed", 2.2, .34, 3000, 112, .8); AREAS["area_rows"] = (master(thin(y, .85, 230), air=.9), -23, True)


def port():
    """Container Port: half as fast as everything else. Bowed plate, a horn out past the wall, stabs that echo off steel"""
    seed(621); s = Score(ZB, ZBARS)
    for i, ch in enumerate(ZP):
        q = i * 8; r = ch[0] + (12 if ch[0] < 38 else 0)
        for b, m, v in ((0, r, .9), (1.5, r, .5), (3, r + 7 if ch is not A7 else r + 7, .6), (4, r, .8), (6.5, ch[1] if ch[1] - r < 12 else r, .55), (7, r + 7, .6)): s.add("bass", pizz(hz(m), v, 1.3), q + b, .95, -.05)
        for b, m in ((.5, ch[2] + 12), (4.5, ch[3])): s.add("plate", bowl(hz(m), 5.2, 1.3), q + b, .4, .6 if b < 1 else -.6, .02)
        for b in (2.5, 6.5):
            for k in range(5):
                x = sum(epiano(hz(m + 12), .5, .5) for m in ch[1:]) / 2.2; s.add("stab", lp(x, 2400 * .66 ** k + 300), q + b + k * .75, .62 * .55 ** k, (-.7, .7)[k % 2] * min(1, k * .5 + .2))
        if i % 2 == 0: s.add("horn", lp(horn(hz(ch[0] + (12 if ch[0] < 36 else 0)), 3.4, .5, .5), 700) + 0, q + 4, .5, -.4); s.add("horn", lp(horn(hz(ch[0] + 7 + (12 if ch[0] < 36 else 0)), 2.6, .4, .5), 800), q + 5, .34, -.3)
    for b, m in ((3, 81), (11, 77), (19, 74), (27, 72), (35, 79), (43, 81), (51, 75), (59, 76)): s.add("ping", (sine(1.2, hz(m)) * exp(1.2, .3, .003) + .25 * sine(1.2, hz(m) * 2.76) * exp(1.2, .07, .002)) * .5, b, .32, .5 if b % 4 else -.5)
    y = s.out("bass", 1.8, .3, 2200, 121, 1.05) + s.out("plate", 3.6, .6, 3000, 122, .7) + s.out("stab", 2.4, .35, 2600, 123, .9) + s.out("horn", 4, .8, 1500, 124, .8) + s.out("ping", 3.8, .7, 3600, 125, .8); AREAS["area_port"] = (master(thin(y, .65), air=.6), -23, True)


def switchyard():
    """Switchyard: wheels over joints, a wire that will not stop talking, and a half step that leans on you"""
    seed(631); s = Score(ZB, ZBARS); morse = [(0, 1, 1.5, 2.5), (0, .5, 2, 2.5, 3), (.5, 1, 1.5, 3), (0, .5, 1, 2.5, 3, 3.5)]
    for bar in range(16):
        ch = ZP[bar // 2]; q = bar * 4; r = ch[0] + (12 if ch[0] < 38 else 0)
        for e in range(16):
            if e % 4 == 1 and bar % 4 != 3: continue
            acc = e % 8 in (0, 6); m = r + (12 if e % 8 == 6 else 0) + (1 if e == 14 and bar % 4 == 3 else 0)
            s.add("mot", lp(pizz(hz(m), .8 if acc else .45, .28), 1700), q + e * .25, .95 if acc else .6, -.3 if e % 2 else .1, .004)
        for b in morse[bar % 4]: s.add("wire", dulcimer(hz((69, 69, 70, 69, 67, 69, 70, 69)[bar // 2]), .5, R(.3, .42)), q + b, .5, .55, .005)
        if bar % 2 == 0:
            for m, p in ((r + 12, -.4), (r + 19 if ch is not A7 else r + 19, .4)): s.add("str", bowed(8 * s.b, hz(m), .5, .5, .8, .003, .7, (.35, .5, .75, 1, .6)), q, .6, p, .01)
        if bar % 4 == 1: s.add("str", bowed(1.1, hz(r + 13), .7, .03, .5, 0, 1), q + 3, .5, 0)
        for o in (0, .33, 2, 2.33): s.add("joint", (modes(.25, [(233, 1, .035), (410, .7, .02), (690, .4, .012)]) + lp(noise(.25), 500) * exp(.25, .02)) * (.8 if o % 1 == 0 else .55), q + o, .5, -.55 if o < 1 else .55, .003)
    y = s.out("mot", 1.0, .16, 2600, 131, 1) + s.out("wire", 2.2, .4, 3600, 132, .7) + s.out("str", 2.2, .32, 2600, 133, .8) + s.out("joint", 1.6, .4, 2400, 134, .9); AREAS["area_switchyard"] = (master(thin(y, .55), air=.5), -23, True)


def pinewood():
    """Pinewood: a slow heart, thumbs on iron tongues in three, and wind that nearly has a tune"""
    seed(641); s = Score(ZB, ZBARS); five = lambda ch: [m + 12 for m in ch[1:]]
    for bar in range(16):
        ch = ZP[bar // 2]; q = bar * 4; c = five(ch)
        for o, v in ((0, .55), (.4, .34), (2, .5), (2.4, .3)): s.add("heart", lp(frame(v, 98), 700), q + o, .9, 0, .006)
        pat = [(0, 0), (2, 1), (3, 2), (5, 1), (6, 0), (8, 2), (10, 1)] if bar % 2 == 0 else [(0, 2), (3, 1), (4, 0), (6, 2), (9, 1), (11, 0)]
        for k, i in pat: s.add("kal", kalimba(hz(c[i]), 1.2, R(.32, .5) + (.1 if k in (0, 6) else 0)), q + k * D3, .75, (-.45, .1, .5)[i], .01)
        if bar % 2 == 0:
            r = ch[0] + (12 if ch[0] < 38 else 0); s.add("low", bowed(8 * s.b + .8, hz(r), .5, 1.2, 1.2, .002, .45, (.5, 1, .7)), q - .3, .8, -.1); s.add("low", bowed(8 * s.b + .8, hz(r + 7), .4, 1.6, 1.4, .002, .4, (.3, .8, .5)), q - .2, .55, .25)
            w = svf(shaped(8 * s.b, -.3), hz(c[1] + 12) * loop_lfo(8 * s.b, (1, 2), .985, 1.015), 26, "bp") * np.sin(np.pi * T(8 * s.b) / (8 * s.b)) ** 2; s.add("wind", w, q, .5, .6 if bar % 4 else -.6, 0)
    for b, m, d in ((6, 74, 1.6), (22, 77, 1.4), (23.5, 74, 1.6), (38, 79, 1.4), (54, 75, 2)): s.add("wind", whistle(hz(m), d * s.b + .4, .3, .16, .5), b, .34, -.5, .02)
    y = s.out("heart", 1.6, .3, 1400, 141, 1) + s.out("kal", 2.4, .42, 3600, 142, .9) + s.out("low", 2.8, .4, 2200, 143, .85) + s.out("wind", 4, .8, 3600, 144, .8); AREAS["area_pinewood"] = (master(y), -23, True)


def galleria():
    """The Galleria: the waltz the shops used to play, on a tape that has stretched"""
    seed(651); s = Score(ZB, ZBARS)
    for bar in range(16):
        ch = ZP[bar // 2]; q = bar * 4; r = ch[0] + (12 if ch[0] < 38 else 0)
        for b in range(4):
            s.add("ep", epiano(hz(r if b % 2 == 0 else (r + 7 if r + 7 < 53 else r - 5)), 1.1, .6), q + b, .7, -.25)
            for k in (1, 2):
                for m in ch[1:]: s.add("ep", epiano(hz(m + (12 if m < 55 else 0)), .42, .34 if k == 1 else .26), q + b + k * D3, .34, .25, .006)
        if bar % 2 == 0: s.add("glass", bowl(hz(ch[2] + 24), 5.0, 1.2), q + .5, .16, .6)
    for b, m, v in ((0, 74, .5), (1, 69, .4), (1.67, 77, .42), (2.67, 79, .5), (8, 77, .46), (8.67, 74, .36), (9.67, 70, .42), (12, 72, .46), (13, 69, .36), (13.67, 77, .42), (14.67, 76, .46), (20, 74, .44), (20.67, 77, .4), (21.67, 81, .5),
                    (32, 74, .5), (33, 70, .4), (33.67, 79, .44), (34.67, 77, .46), (40, 77, .46), (41, 74, .38), (41.67, 69, .42), (44, 70, .4), (45, 69, .4), (48, 75, .5), (49, 70, .4), (49.67, 79, .44), (52, 79, .42), (53, 77, .4), (56, 76, .46), (57, 73, .4), (57.67, 79, .42), (60, 76, .44), (61, 73, .38), (62, 69, .42)): s.add("vib", vibes(hz(m), 2.2, v), b, .6, .35, .012)
    y = s.out("ep", 1.8, .3, 3000, 151, 1) + s.out("vib", 2.6, .45, 3600, 152, .85) + s.out("glass", 3.6, .7, 4200, 153, .7)
    y = np.vstack([hp(c, 110) for c in np.tile(y, 2)])[:, y.shape[1]:]; y = wobble(y, .0013); AREAS["area_galleria"] = (master(thin(y, .4), air=.5), -23, True)


# ------------------------------------------------------------------ drums: 8 bars each, so they come round twice
def drums():
    def kit(name, sd, f, air=1.2):
        seed(sd); s = Score(ZB, 8)
        for bar in range(8): f(s, bar, bar * 4)
        y = s.out("drum", 1.6, .27, 2200, sd, 1) + s.out("mid", 1.4, .28, 3400, sd + 1, .9) + s.out("top", 1.0, .18, 6500, sd + 2, .75); AREAS["perc_" + name] = (master(thin(y, .5, 120), th=.3, ratio=2.5, air=air), -20, True)

    def rows(s, bar, q):
        for o, v in ((0, 1), (2, .8), (3 + 2 * D3, .5)) if bar % 2 else ((0, 1), (1 + 2 * D3, .5), (2, .85)): s.add("drum", taiko(v, 55 if o == 0 else 73.4, .8), q + o, .9, -.05, .004)
        for o in (1, 3): s.add("mid", brush(.7, .2) + .8 * mix(.2, (snare(.5), 0, 1)), q + o, .7, .15, .006)
        for e in range(12): s.add("top", shaker((.3, .12, .2)[e % 3] * R(.8, 1.1), .08), q + e * D3, .75, .45, .004)
        for k in ((4, 5, 6) if bar % 2 else (10, 11)): s.add("top", stick(.42) + stick(.3), q + k * D3, .7, -.5, .004)
        if bar % 4 == 3:
            for k in range(6): s.add("mid", frame(.5 + .06 * k, (165, 147, 147, 131, 131, 110)[k]), q + 2 + k * D3, .8, -.4 + .15 * k, .004)

    def port(s, bar, q):
        for o, v in ((0, 1.05), (2.5, .85)) if bar % 2 == 0 else ((0, .95), (1.75, .5), (2.5, .9), (3.5, .6)): s.add("drum", taiko(v, 55 if o == 2.5 else 73.4, 1.3), q + o, 1, 0, .004)
        for o, f in ((1, 147), (2, 131), (3, 147), (3.25, 165)) if bar % 2 else ((1, 147), (3, 131)): s.add("mid", oildrum(.62, f), q + o, .75, .35 if f > 140 else -.35, .005)
        for e in range(8): s.add("top", (hp(noise(.12), 3800) * curve(.12, [(0, 0), (.02, 1), (.05, .3), (.07, .7), (.12, 0)])) * (.3 if e % 2 else .18), q + e * .5, .7, .5 if e % 2 else -.3, .008)
        if bar % 4 == 2: s.add("mid", anvil(.5, 294), q + 2, .5, -.6)
        if bar == 7:
            for k in range(6): s.add("drum", taiko(.5 + .08 * k, (87, 87, 73, 73, 62, 49)[k], .7), q + 2.5 + k * .25, .8, -.5 + .2 * k, .004)

    def switchyard(s, bar, q):
        for o, v in ((0, 1), (1.5, .7), (2, .8), (3.5, .75)): s.add("drum", taiko(v, 55 if o in (0, 2) else 73, .7), q + o, .9, -.1, .003)
        for e in range(16): v = (.5 if e % 8 in (4, 7) else .17 if e % 2 else .24) * R(.85, 1.1); s.add("mid", snare(v), q + e * .25, .75, .2, .003)
        for o in (.5, 1.5, 2.5, 3.5): s.add("top", brush(.34, .1), q + o, .7, -.45, .003)
        if bar % 2: s.add("mid", anvil(.5, 440), q + 1.5, .5, .55); s.add("mid", anvil(.36, 330), q + 1.75, .45, .6)
        if bar % 4 == 3:
            for k in range(8): s.add("drum", taiko(.4 + .07 * k, 82 if k % 2 else 98, .4), q + 2 + k * .25, .75, (-.4, .4)[k % 2], .003)

    def pinewood(s, bar, q):
        for o, v in ((0, 1), (2, .7), (2 + 2 * D3, .6)): s.add("drum", taiko(v, 55 if o else 73.4, 1.1), q + o, .95, 0, .006)
        for k, v, f in ((2, .5, 131), (3, .4, 147), (5, .55, 131), (8, .5, 147), (9, .4, 131), (11, .6, 110)) if bar % 2 else ((3, .55, 131), (5, .45, 147), (9, .6, 131), (10, .4, 147)): s.add("mid", frame(v, f), q + k * D3, .9, -.35, .007)
        for k, f in ((0, 196), (2, 233), (4, 196), (6, 175), (7, 196), (10, 233)): s.add("mid", logdrum(.42, f), q + k * D3, .7, .45, .006)
        for e in range(12): s.add("top", shaker((.22, .1, .16)[e % 3], .11), q + e * D3, .6, .2, .008)
        if bar % 4 == 3:
            for k in range(9): s.add("drum", taiko(.34 + .06 * k, 73 if k % 3 else 87, .5), q + 1 + k * D3, .75, -.4 + .1 * k, .005)

    def galleria(s, bar, q):
        for o, v in ((0, 1), (2, .75)) if bar % 2 else ((0, 1), (1, .5), (3, .7)): s.add("drum", taiko(v, 73.4 if o == 0 else 55, .7), q + o, .85, 0, .004)
        for b in range(4):
            for k in (1, 2): s.add("top", stick(.42 if k == 1 else .28), q + b + k * D3, .7, .5 if k == 1 else -.4, .004)
            if b % 2: s.add("mid", snare(.36) + .3 * mix(.2, (brush(.5), 0, 1)), q + b, .7, .1, .004)
        for k, f in ((4, 1245), (11, 932)) if bar % 2 else ((7, 1109),): s.add("top", modes(.8, [(f, .4, .2), (f * 2.32, .2, .09)]), q + k * D3, .35, .6, .006)
        if bar % 4 == 3:
            for k in range(6): s.add("mid", oildrum(.42 + .05 * k, 220 - 15 * k), q + 2 + k * D3, .7, .5 - .2 * k, .004)
    kit("rows", 711, rows); kit("port", 721, port); kit("switchyard", 731, switchyard); kit("pinewood", 741, pinewood); kit("galleria", 751, galleria)


# ------------------------------------------------------------------ the depot at rest, and the boss as it wears down
def depot():
    """72 bpm like the title, 12 bars. The stove is lit, somebody plays with one hand, and nobody is in a hurry"""
    seed(801); s = Score(72, 12); prog = [F, C, Dm, Bb, F, Am, Bb, C, Dm, Bb, Gm, C]
    for bar, ch in enumerate(prog):
        q = bar * 4; r = ch[0] + (12 if ch[0] < 38 else 0); s.add("gtr", nylon(hz(r), .5, 3.0), q, .8, -.2); up = [ch[2], ch[3], ch[1] + 12, ch[3]] if bar % 2 == 0 else [ch[1] if ch[1] > 49 else ch[1] + 12, ch[3], ch[2] + 12, ch[1] + 12]
        for k, m in enumerate(up): s.add("gtr", nylon(hz(m), R(.26, .38), 2.2), q + (1, 1.5, 2, 3)[k], .7, -.1 + .1 * k, .016)
        for m in ch[1:]: s.add("pad", pad([hz(m)], 4.8 * s.b, 1.3, 1.5, 620), q - .35, .1, (m % 5 - 2) * .25, 0)
        if bar % 3 == 0: s.add("low", bowed(8 * s.b, hz(r), .36, 1.2, 1.6, .003, .5, (.5, 1, .5)), q, .5, .1)
    for b, m, v in ((2.5, 72, .4), (3, 69, .36), (10, 74, .42), (11, 69, .36), (12.5, 77, .42), (14, 74, .38), (19, 72, .36), (26, 74, .4), (27, 72, .36), (28, 70, .34), (31, 67, .34), (34, 74, .42), (35, 69, .36), (36, 77, .42), (38, 74, .38), (42, 70, .36), (45, 67, .34), (46.5, 64, .34)): s.add("keys", felt_piano(2.8, hz(m), v), b, .72, .25, .018)
    y = s.out("gtr", 1.4, .2, 3200, 81, 1) + s.out("keys", 2.4, .36, 3400, 82, .85) + s.out("pad", 2.8, .4, 2400, 83, .9) + s.out("low", 2.2, .3, 2400, 84, .7); AREAS["depot"] = (master(thin(y, .8, 210), air=.75), -22, True)


def boss_more():
    """Over the boss music from its second phase on, bar for bar: voices, a bell figure twice as fast as the brass, kettledrums"""
    seed(811); s = Score(132, 24); prog = [Dm, Dm, Eb, Dm, Dm, Dm, Bb, A7, Gm, Gm, Dm, Dm, Eb, Eb, A7, A7, Dm, Eb, Dm, Bb, Gm, Eb, A7, A7]
    for bar, ch in enumerate(prog):
        q = bar * 4; r = ch[0] + (12 if ch[0] < 38 else 0)
        if bar == 0 or prog[bar - 1] is not ch or bar % 2 == 0:
            n = 2 if bar + 1 < 24 and prog[bar + 1] is ch and bar % 2 == 0 else 1; s.add("choir", choir([hz(m) for m in (r + 12, ch[2], ch[3], ch[2] + 12)], 4 * n * s.b + .5, .22, .5, ((520, 1), (980, .7), (2600, .08))), q, .9, 0, 0)
        fig = [ch[1] + 12, ch[3], ch[2] + 12, ch[3], ch[1] + 12, ch[2], ch[2] + 12, ch[3]]
        for e, m in enumerate(fig): s.add("bell", bell(1.0, hz(m + 12 if m < 62 else m), .5, .8, .12), q + e * .5, .36 if e % 2 else .5, -.5 if e % 2 else .5, .003)
        for o, v in ((0, .9), (1.5, .6), (3, .7), (3.5, .8)): s.add("ket", taiko(v, hz(r) if hz(r) > 60 else hz(r + 12), .7), q + o, .8, .2 if o % 1 else -.2, .003)
        if bar % 8 == 7: s.add("rise", riser(4 * s.b, 180, 2400), q, .5, 0, 0)
    y = s.out("choir", 2.6, .42, 2800, 91, 1.1) + s.out("bell", 2.2, .35, 3400, 92, .6) + s.out("ket", 1.6, .28, 2000, 93, .8) + s.out("rise", 1.6, .3, 3000, 94, .4); AREAS["boss_more"] = (master(y, th=.25, ratio=2.6, air=.45), -20, True)


# ------------------------------------------------------------------ single notes for the live players
def notes():
    """name_midi: a mono note with its own room, about as loud as the others"""
    seed(901)
    def put(n, m, x, sec, wet, dark, db=-20): y = verb(x, sec, wet, dark, tail=min(1.1, sec * .4), sd=5).mean(0); y = hp(y, 60); y = fade(y, .001, .5); NOTES[f"{n}_{m}"] = (y * 10 ** ((db - loud(y)) / 20), db)
    for m in (50, 62, 74): put("piano", m, felt_piano(2.8 if m < 70 else 2.2, hz(m), .5), 2.6, .4, 3800)
    for m in (52, 67): put("gtr", m, nylon(hz(m), .6, 1.9), 1.4, .25, 3400)
    for m in (62, 74): put("reed", m, reed(hz(m), 2.1, .6, .1, .7), 1.8, .35, 3000)
    for m in (50, 62): put("horn", m, lp(horn(hz(m), 2.4, .55, .16), 1500), 3.2, .7, 1800)
    for m in (62, 74): put("dulc", m, dulcimer(hz(m), 1.4, .6), 2.0, .4, 3600)
    for m in (67, 79): put("whis", m, whistle(hz(m), 1.9, .6, .09, .6), 2.8, .5, 3600)
    for m in (62, 74): put("vibes", m, vibes(hz(m), 2.4, .6), 2.0, .35, 3600)
    for m in (74, 86): put("tine", m, tine(hz(m), 1.6, .6), 1.2, .25, 4500)
    for m in (57, 69): x = choir([hz(m), hz(m) * 1.0], 3.6, 1.0, 1.6); put("choir", m, x.mean(0), 3.0, .5, 2400)
    for m in (38, 50): put("cello", m, bowed(3.2, hz(m), .5, .35, 1.4, .004, .7), 2.4, .4, 2600)


KB = {"area": "40k", "perc": "44k", "depot": "40k", "boss_more": "40k"}


def build():
    for f in (rows, port, switchyard, pinewood, galleria, drums, depot, boss_more, notes): f()
    return AREAS


def pack(out, ref=None):
    """encodes these files and lists them in the sfx.json that is there"""
    from scipy.io import wavfile
    path = os.path.join(out, "sfx.json"); build(); size, mus, inst = 0, {}, {}; P = N(.12); CAL = json.load(open(path))["cal"]
    def enc(x, name, kb):
        with tempfile.NamedTemporaryFile(suffix=".wav") as f: wavfile.write(f.name, SR, np.atleast_2d(x).T.astype(np.float32)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f.name, "-ar", "32000", "-map_metadata", "-1", "-c:a", "libmp3lame", "-b:a", kb, "-joint_stereo", "1", os.path.join(out, name)], check=True)
        return os.path.getsize(os.path.join(out, name))
    for n, (x, db, lo) in AREAS.items():
        y = x * 10 ** ((db - lufs(x)) / 20); y = limit(y, .84) if np.abs(y).max() > .84 else y; size += enc(np.concatenate([y[:, -P:], y, y[:, :P]], 1), f"mus_{n}.mp3", KB.get(n.split("_")[0], KB.get(n, "40k"))); mus[n] = [f"mus_{n}.mp3", .12, round(y.shape[1] / SR, 6), 1]
        if ref is not None: ref["mus_" + n] = y
    click = np.zeros(N(CAL + .1)); click[N(CAL)] = .8; parts, pos = [click], len(click)
    for n, (y, db) in NOTES.items():
        inst["n_" + n] = ["notes.mp3", round(pos / SR, 5), round(len(y) / SR, 4), 0]; parts += [y, np.zeros(N(.06))]; pos += len(y) + N(.06)
        if ref is not None: ref["note_" + n] = y
    size += enc(np.concatenate(parts), "notes.mp3", "32k"); 
    import pack as PK
    with PK.bank_open(out) as bank: bank["music"].update(mus); bank["music"].update(inst)
    print(f"areas {len(mus)} layers, {len(inst)} notes ({pos/SR:.0f} s), {size/1000:.0f} KB"); return size


if __name__ == "__main__":
    ref = {}; pack(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/assets/audio"), ref); pickle.dump(ref, open("/tmp/score/areas_ref.pkl", "wb"))
