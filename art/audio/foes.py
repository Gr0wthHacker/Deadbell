"""The later eight: a sound that says one is near, and one for what it does. Kept in a file of their own, foes8.mp3.
Usage: python foes.py [OUT_DIR]: renders only these, into the sfx.json that is there."""
import json, os, subprocess, sys, tempfile
from lib import *
from sfx import room
from guns import clank, sweep

FILE = "foes8.mp3"; SFX = {}


def put(name, x, db=-18.0, tail_db=-50): SFX[name] = (fade(trim(presence(x), tail_db), .004, .04), db)


def throat(sec, f, forms, breath=.12, rough=0.0, sd=0.0):
    """a voice: a buzzing cord through a few resonances. forms: (Hz or curve, level, narrowness)"""
    t = T(sec); f = np.broadcast_to(np.asarray(f, float), (N(sec),)) * (1 + .012 * np.sin(TAU * 5.3 * t + sd) + rough * np.sin(TAU * 37 * t + 3 * np.sin(TAU * 11 * t)))
    s = saw(sec, f) + .5 * saw(sec, f * 1.006) + noise(sec) * breath * 8; return sum(g * svf(s, c, q, "bp") / q ** .5 for c, g, q in forms)


def swell(sec, a, r): t = T(sec); return np.clip(t / a, 0, 1) ** 1.3 * np.clip((sec - t) / r, 0, 1) ** 1.2


def bubbles(sec, n, a, b, late=False):
    y = np.zeros(N(sec))
    for k in range(n):
        f = RNG.uniform(a, b); d = RNG.uniform(.03, .07); tt = RNG.uniform(0, 1) ** (.6 if late else 1) * (sec - .1); place(y, sine(d, f * (1 + 1.1 * T(d) / d)) * np.sin(np.pi * T(d) / d) ** .8, tt, RNG.uniform(.3, 1))
    return y


def build():
    SFX.clear(); seed(808); air = lambda s: bp(noise(s), 500, 4000)
    # waxer: a hum behind a shut mouth, spit of a wick, one slow drop
    for i in range(2):
        s = 1.25; f = curve(s, [(0, 96), (.4, 112), (.9, 88), (s, 80)]) * (1, .88)[i]; y = throat(s, f, ((260, 1.3, 5), (520, .5, 7), (1150, .12, 6)), .03) * swell(s, .3, .5) * 1.5
        for k in range(9): place(y, hp(noise(.02), 3500) * exp(.02, .003), .2 + RNG.uniform(0, .8), RNG.uniform(.6, 1.6))
        place(y, sine(.09, 420 * (1 + 1.2 * T(.09) / .09)) * exp(.09, .025, .004), .92, .8); put(f"waxer_{i+1}", room(y, .4, .2), -23)
    for i in range(2): s = .6; put(f"waxer_hit_{i+1}", room(mix(s, (lp(noise(.3), 1500) * exp(.3, .03, .002) * 3 + sine(.3, 120 * (1 + exp(.3, .02))) * exp(.3, .05), .05, 1), (bubbles(.35, 7, 220, 640), .08, .8), (hp(noise(.4), 3800) * exp(.4, .09, .01) * .9, .07, 1), (throat(.5, 118, ((420, 1, 5), (900, .5, 6)), .1, .05) * swell(.5, .05, .3), 0, .9)), .35, .2), -17)
    # bellwether: a cracked bell carried at a walk. It clonks and buzzes and does not ring
    cr = lambda s, f, g=1.0: modes(s, [(f, 1, .16), (f * 1.47, .8, .1), (f * 2.09, .7, .07), (f * 2.76, .5, .05), (f * 4.3, .35, .03)]) * (1 + .7 * np.sign(sine(s, f * .5)) * exp(s, .12)) * g + bp(noise(s), 1200, 5200) * exp(s, .006) * 2
    for i in range(3): s = .62; put(f"wether_{i+1}", room(mix(s, (cr(.6, (311, 296, 322)[i]), 0, 1), (cr(.35, (311, 296, 322)[i] * 1.02, .5), .19 + .03 * i, .5)), .4, .2), -19)
    s = 1.5; call = throat(s, curve(s, [(0, 210), (.2, 330), (.7, 300), (s, 190)]) * (1 + .09 * np.sign(sine(s, 11))), ((700, 1.1, 5), (1250, .8, 7), (2600, .35, 6)), .1, .06) * swell(s, .08, .6)
    put("wether_call", room(mix(s, (call, .05, 1), (cr(.7, 311), 0, 1.4), (cr(.7, 296), .28, 1.2), (cr(.7, 322), .56, 1)), .7, .3), -14.5)
    s = 1.6; put("wether_down", room(mix(s, (cr(1.2, 262), 0, 1.5), (cr(.6, 330, .8), .3, 1), (cr(.5, 402, .6), .52, .8), (cr(.4, 380, .5), .66, .6), (throat(.9, curve(.9, [(0, 260), (.9, 120)]), ((640, 1, 5), (1180, .6, 6)), .15, .08) * swell(.9, .05, .5), .02, .8)), .7, .3), -14)
    # tether: cable that creaks on its drum, a hook that knocks
    for i in range(2):
        s = 1.0; t = T(s); y = svf(saw(s, curve(s, [(0, 34), (.5, 58), (s, 40)]) * (1, 1.2)[i]), curve(s, [(0, 900), (.5, 1700), (s, 1000)]), 7, "bp") * swell(s, .2, .4) * .9
        for tt in (.12, .52, .67): place(y, clank(.18, 1050 * RNG.uniform(.94, 1.06), .035, 5), tt, .7)
        put(f"tether_{i+1}", room(y, .4, .2), -22)
    s = .82; y = np.zeros(N(s))
    for tt, g, d in ((.0, .6, .2), (.21, .75, .19), (.4, .9, .17), (.57, 1.1, .22)): place(y, sweep(d, [(0, 420), (d * .5, 1500 + 700 * g), (d, 500)], [(0, 0), (d * .5, 1), (d, 0)], 2.2) * 1.6, tt, g); place(y, clank(.06, 1500, .01, 3), tt + d * .5, .2)
    put("tether_whirl", room(y, .4, .2), -17)
    s = .8; put("tether_throw", room(mix(s, (sweep(.3, [(0, 700), (.08, 3400), (.3, 1300)], [(0, 0), (.04, 1), (.3, 0)], 1.8) * 1.7, 0, 1), *[(clank(.04, 1500 + 22 * k, .006, 4), .03 + .021 * k, .55 * .97 ** k) for k in range(26)], (throat(.35, curve(.35, [(0, 230), (.35, 150)]), ((560, 1, 5), (1100, .6, 6)), .2, .05) * swell(.35, .02, .2), 0, .7)), .45, .22), -15)
    s = .7; put("tether_hit", room(mix(s, (clank(.3, 900, .05), 0, 1), (lp(noise(.2), 1400) * exp(.2, .02) * 3, .005, 1), (sum(sine(.6, 147 * k * (1 + .08 * exp(.6, .06))) * exp(.6, .16 / k ** .6) / k ** .8 for k in range(1, 9)), .03, .8)), .4, .2), -14.5)
    for i in range(2):
        s = .62; y = svf(saw(s, curve(s, [(0, 46), (s, 74)])), curve(s, [(0, 700), (s, 2100)]), 8, "bp") * swell(s, .1, .15)
        for k in range(7): place(y, clank(.05, 1180 * (1 + .015 * k), .009, 4), .04 + k * .07, .5)
        put(f"tether_haul_{i+1}", room(y, .3, .15), -19)
    # kettle: a simmer with a lid that will not sit still; the whistle; all of it at once
    for i in range(3):
        s = .95; y = bubbles(s, 20, 170, 520) * .9 + lp(noise(s), 420) * swell(s, .15, .3) * .8
        for tt in RNG.uniform(.05, .8, 5): place(y, clank(.06, 1900 * RNG.uniform(.9, 1.1), .01, 3), tt, .22)
        put(f"kettle_{i+1}", room(y, .3, .16), -23)
    s = 1.1; t = T(s); f = curve(s, [(0, 900), (.25, 1550), (.7, 2350), (s, 2620)]) * (1 + .012 * np.sin(TAU * 27 * t)); en = curve(s, [(0, 0), (.12, .4), (.8, 1), (1.02, 1), (s, 0)])
    put("kettle_boil", room((sine(s, f) + .5 * sine(s, f * 1.5) + .25 * sine(s, f * 2.01)) * en * .8 + bp(noise(s), 2500, 8000) * en ** 2 * .9 + bubbles(s, 34, 200, 700, True) * .6 + clank(s, 820, .1) * 0, .4, .2), -14.5)
    s = 1.3; put("kettle_scald", room(mix(s, (clank(.5, 420, .12), 0, .9), (drive(sine(.5, 70 * (1 + exp(.5, .03))) * exp(.5, .1) * 1.6, 1.6), 0, 1), (svf(noise(s), curve(s, [(0, 6500), (.3, 4200), (s, 1800)]), .8) * exp(s, .34, .004) * 3.4, .01, 1), (sine(.5, curve(.5, [(0, 2700), (.5, 1200)])) * exp(.5, .12), .02, .4)), .6, .26), -11)
    # stilt: hollow poles on stone, and the straps that hold them
    for i in range(3): s = .4; f = (172, 158, 187)[i]; put(f"stilt_{i+1}", room(mix(s, (modes(.3, [(f, 1.5, .035), (f * 2.7, 1, .025), (f * 5.1, .6, .014), (f * 8.3, .3, .008)]) + bp(noise(.3), 900, 5000) * exp(.3, .004) * 1.6, 0, 1), (svf(saw(.22, curve(.22, [(0, 70), (.22, 96)])), 1300, 9, "bp") * swell(.22, .06, .1), .1, .22)), .5, .25), -20)
    s = 1.0; put("stilt_over", room(svf(saw(s, curve(s, [(0, 38), (.5, 72), (s, 46)])), curve(s, [(0, 700), (.5, 1500), (s, 800)]), 8, "bp") * swell(s, .15, .4) * 1.2 + sweep(s, [(0, 250), (.5, 900), (s, 300)], [(0, 0), (.45, 1), (s, 0)], 1.4), .5, .24), -18.5)
    for i in range(2): s = .75; put(f"stilt_stamp_{i+1}", room(mix(s, (sweep(.16, [(0, 260), (.13, 1500), (.16, 800)], [(0, 0), (.12, 1), (.16, 0)], 1.4), 0, 1), (drive(modes(.5, [(92, 1.8, .08), (176, 1.4, .06), (410, 1, .04), (980, .6, .02)]) + lp(noise(.5), 1500) * exp(.5, .02) * 3, 1.7), .12, 1.2), (bp(noise(.1), 1500, 6000) * exp(.1, .008) * 2, .12, 1)), .55, .28), -13)
    # moth: dry wings, too many of them
    for i in range(3):
        s = .5; t = T(s); f = curve(s, [(0, 24), (.2, 38), (s, 27)]) * (1, 1.14, .9)[i]; b = np.maximum(0, np.sin(TAU * np.cumsum(f) / SR)) ** 5; put(f"moth_{i+1}", bp(noise(s), 900, 6500) * b * swell(s, .08, .2) * 2 + lp(noise(s), 500) * b * .6 * swell(s, .08, .2), -26)
    for i in range(2): s = .26; put(f"moth_bite_{i+1}", mix(s, (bp(noise(.12), 2200, 7800) * exp(.12, .02, .004) * 2, 0, 1), (sine(.12, curve(.12, [(0, 3100), (.12, 1900)])) * swell(.12, .01, .08) * .7, .01, 1), (bp(noise(.05), 1500, 6000) * exp(.05, .01), .11, 1.3)), -22)
    # halves: two voices a half step apart that will not agree, then cloth and thread
    for i in range(2):
        s = 1.3; a = throat(s, curve(s, [(0, 262), (.5, 294), (s, 236)]), ((820, 1, 6), (1350, .7, 7), (2900, .3, 6)), .12, .02, 1) * swell(s, .25, .6); b = throat(s, curve(s, [(0, 122), (.6, 139), (s, 108)]), ((480, 1.1, 5), (980, .7, 6)), .12, .03, 2) * swell(s, .12, .5)
        put(f"halves_{i+1}", room(mix(s + .1, (a, .1 * i, .7), (b, .1 - .1 * i, 1.1)), .5, .24), -20)
    s = 1.0; y = np.zeros(N(s))
    for k in range(30): place(y, bp(noise(.03), 1000 + 60 * k, 5200) * exp(.03, .006, .001), .015 * k + RNG.uniform(0, .006), 1.4 * (.5 + k / 40))
    for k in range(6): place(y, sum(sine(.12, (520 + 90 * k) * q) * exp(.12, .02 / q) for q in (1, 2.02, 3.1)), .06 + .075 * k, .7)
    put("halves_rip", room(mix(s, (y, 0, 1.2), (throat(.8, curve(.8, [(0, 330), (.2, 460), (.8, 240)]), ((900, 1, 6), (1500, .8, 7), (3000, .4, 6)), .15, .06) * swell(.8, .04, .5), .1, .8), (throat(.8, curve(.8, [(0, 150), (.2, 190), (.8, 105)]), ((520, 1, 5), (1080, .7, 6)), .15, .08) * swell(.8, .04, .5), .14, 1), (lp(noise(.2), 900) * exp(.2, .03) * 3, .42, .8)), .5, .24), -13)
    # snuffer: breath going the wrong way, brass on a hinge
    for i in range(2):
        s = 1.2; t = T(s); en = curve(s, [(0, 0), (.85, 1), (.93, 0), (s, 0)]) ** 2; put(f"snuffer_{i+1}", room(svf(shaped(s, -.3), curve(s, [(0, 380), (.9, 1500), (s, 700)]) * (1, 1.15)[i], 2.6, "bp") * en * 3 + mix(s, (svf(saw(.2, curve(.2, [(0, 410), (.2, 520)])), 2300, 9, "bp") * swell(.2, .05, .08), .9, .28)), .6, .28), -21)
    s = 1.3; put("snuffer_out", room(mix(s, (clank(.3, 690, .06), 0, .8), (svf(noise(1.1), curve(1.1, [(0, 6800), (.2, 2600), (1.1, 500)]), .9) * exp(1.1, .22, .004) * 2.4, .02, 1), (drive(sine(1.1, curve(1.1, [(0, 130), (.4, 58), (1.1, 44)])) * exp(1.1, .3, .01), 1.4), .06, 1.2)), .9, .34), -14.5)
    s = .7; put("snuffer_run", room(sweep(s, [(0, 300), (.42, 2200), (s, 500)], [(0, 0), (.4, 1), (.5, .5), (s, 0)], 1.5) * 1.6 + throat(s, curve(s, [(0, 70), (.4, 150), (s, 90)]), ((700, .6, 6), (1900, .5, 8)), .9) * swell(s, .35, .2) * .6, .5, .26), -16.5)
    return SFX


def pack(out):
    path = os.path.join(out, "sfx.json"); bank = json.load(open(path)); cal = bank["cal"]; click = np.zeros(N(cal + .1)); click[N(cal)] = .8; parts, pos = [click], len(click); spr = bank["sfx"]
    for k in [k for k, v in spr.items() if v[0] == FILE]: del spr[k]
    for n, (x, db) in build().items():
        y = x * 10 ** ((db - loud(x)) / 20); y = limit(y, .84) if np.abs(y).max() > .84 else y; spr[n] = [FILE, round(pos / SR, 5), round(len(y) / SR, 4), 0]; parts += [y, np.zeros(N(.09))]; pos += len(y) + N(.09)
    from scipy.io import wavfile
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        wavfile.write(f.name, SR, np.concatenate(parts).astype(np.float32)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f.name, "-ar", "32000", "-map_metadata", "-1", "-c:a", "libmp3lame", "-q:a", "7", os.path.join(out, FILE)], check=True)
    bank2 = json.load(open(path)); bank2["sfx"] = {**{k: v for k, v in bank2["sfx"].items() if v[0] != FILE}, **{k: v for k, v in spr.items() if v[0] == FILE}}; json.dump(bank2, open(path, "w"), separators=(",", ":"))  # read again: another file's builder may have written meanwhile
    size = os.path.getsize(os.path.join(out, FILE)); print(f"foes {len(SFX)} sounds, {size/1000:.0f} KB, {pos/SR:.1f} s"); return size


if __name__ == "__main__": pack(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/assets/audio"))
