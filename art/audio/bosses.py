"""The six late bosses: a voice each, what each does, and one note of its own instrument. The game plays that note over the boss music by its own score (src/play/bosssound.ts), so a whole theme costs one short sample.
Kept in bosses6.mp3. Usage: python bosses.py [OUT_DIR]: renders only these, into the sfx.json that is there."""
import json, os, subprocess, sys, tempfile
from lib import *
from sfx import room, growl, whisper, rattle, grains
from guns import clank, sweep
from foes import throat, swell, bubbles

FILE = "bosses6.mp3"; SFX = {}
HZ = lambda m: 440 * 2 ** ((m - 69) / 12)


def put(name, x, db=-18.0, tail_db=-50): SFX[name] = (fade(trim(presence(x), tail_db), .003, .05), db)
def big(x, sec=1.8, wet=.4, dark=2800, tail=.6, sd=8): return verb(x, sec, wet, dark, tail=tail, sd=sd).mean(0)


def brass(sec, f, bright=1.0, a=.03):
    """a horn with a narrow bore: the tone opens as it is blown"""
    t = T(sec); en = np.clip(t / a, 0, 1) * np.clip((sec - t) / .12, 0, 1); f = f * (1 - .03 * exp(sec, .02) + .004 * np.sin(TAU * 5.4 * t) * np.clip(t * 2, 0, 1)); s = drive(saw(sec, f) * .7 + saw(sec, f * 1.003) * .4, 1.6)
    return svf(s, (700 + 3800 * bright * np.clip(t / (a * 3), 0, 1) * (.75 + .25 * np.exp(-t * 2))), 1.1) * en + svf(s, 1450, 5, "bp") * en * .5


def pipe(sec, f, chiff=1.0):
    """an organ pipe with a wheezing bellows behind it"""
    t = T(sec); trem = 1 + .16 * np.sin(TAU * 6.4 * t); fr = f * (1 + .006 * np.sin(TAU * 6.4 * t + 1)); y = sum(g * sine(sec, fr * k) for k, g in ((1, 1), (2, .55), (3, .42), (4, .2), (5, .22), (7, .1))) + .35 * sine(sec, fr * 2.012); en = np.clip(t / .018, 0, 1) * np.clip((sec - t) / .06, 0, 1)
    return y * trem * en * .5 + bp(noise(sec), f * 1.8, f * 5) * exp(sec, .022, .002) * chiff * 1.2


def paper(sec, n):
    y = np.zeros(N(sec))
    for k in range(n): d = RNG.uniform(.02, .07); place(y, bp(noise(d), RNG.uniform(1400, 2600), 9000) * exp(d, d * .3, .003), RNG.uniform(0, 1) ** 1.4 * (sec - .08), RNG.uniform(.3, 1))
    return y


def glass(sec, f): t = T(sec); return sum(g * sine(sec, f * k * (1 + .0008 * np.sin(TAU * r * t))) * exp(sec, d, .05) for k, g, d, r in ((1, 1, .9, 4.1), (2.003, .3, .6, 5.3), (2.98, .18, .4, 3.2), (4.2, .07, .2, 6)))


def build():
    SFX.clear(); seed(1206)
    # postmaster: a horn that calls the street out, and a voice with paper in it
    s = 2.3; y = np.zeros(N(s))
    for m, tt, d, g in ((57, 0, .16, .7), (57, .19, .12, .6), (62, .33, .5, 1), (69, .84, .85, .9)): place(y, brass(d, HZ(m), 1.1), tt, g)
    put("postmaster_roar", big(mix(s, (y, 0, .8), (growl(1.7, 54, "oaou", curve(1.7, [(0, 0), (.3, .8), (.9, 1), (1.7, 0)]), 5, .66), .5, .9), (paper(1.6, 46), .5, .7))), -10)
    s = .9; put("postmaster_stamp", room(mix(s, (drive(sine(.5, 62 * (1 + 1.4 * exp(.5, .016))) * exp(.5, .1) * 1.6, 1.8), 0, 1), (modes(.4, [(212, 1.2, .06), (530, 1, .04), (1180, .7, .02), (2350, .4, .01)]), 0, .8), (clank(.3, 640, .07), .008, .7), (paper(.5, 14), .06, .5)), .6, .25), -11)
    put("parcel_land", room(mix(.4, (modes(.3, [(150, 1.4, .05), (340, 1, .03), (760, .6, .014)]) + lp(noise(.3), 1500) * exp(.3, .015) * 1.5, 0, 1), (paper(.2, 5), .01, .5)), .3, .15), -20)
    for i in range(2): put(f"parcel_tick_{i+1}", mix(.09, (clank(.06, (2300, 1850)[i], .008, 3), 0, 1), (modes(.05, [(620, .8, .006)]), 0, .6)), -23)
    put("parcel_ring", mix(.95, *[(bell(.3, (1240, 1480)[k % 2], .16, 1.1, .9), .045 * k, .5 + .02 * k) for k in range(20)]), -17)
    put("parcel_pop", room(mix(.9, (drive(sine(.5, 105 * (1 + 1.6 * exp(.5, .02))) * exp(.5, .09) * 1.6, 2), 0, 1), (noise(.3) * exp(.3, .03, .001) * 1.6, 0, 1), (paper(.8, 40), .04, .9), (clank(.3, 1700, .05), .02, .3)), .6, .25), -10)
    put("pm_note", big(brass(.62, HZ(62), .9), 1.6, .3, 3400, .5), -17)
    # carousel: bellows fill, the tune starts too low and climbs, and the whole ride groans
    s = 2.6; y = np.zeros(N(s)); t = T(s)
    for k, m in enumerate((50, 57, 62, 65, 69)): x = curve(s, [(0, .72), (1.1, 1.0), (1.9, 1.03), (s, .9)]); place(y, sum(g * sine(s, HZ(m) * x * q) for q, g in ((1, 1), (2, .5), (3, .4), (5, .15))) * curve(s, [(0, 0), (.3 + .12 * k, .1), (1.0, 1), (2.1, .8), (s, 0)]) * (1 + .3 * np.sin(TAU * (5 + 1.5 * t / s) * t)), 0, .24)
    put("carousel_roar", big(mix(s, (y, 0, 1), (svf(saw(s, curve(s, [(0, 26), (1.2, 52), (s, 30)])), curve(s, [(0, 500), (1.2, 1300), (s, 600)]), 8, "bp") * swell(s, .3, .7), 0, 1.1), (whisper(1.4, "aeia", curve(1.4, [(0, 0), (.4, 1), (1.4, 0)]), .3, 1.1, 4), .8, .8))), -10)
    s = 1.3; put("carousel_crack", room(mix(s, (modes(.5, [(176, 1.6, .07), (410, 1.2, .05), (930, .9, .025), (2100, .5, .012)]), 0, 1), (grains(.7, 26, 500, 4200, .008, .16, .9), .02, .9), (throat(.8, curve(.8, [(0, 900), (.16, 1280), (.8, 420)]) * (1 + .06 * np.sin(TAU * 17 * T(.8))), ((1300, 1, 6), (2300, .7, 7)), .2, .1) * swell(.8, .03, .5), .05, .8), (drive(sine(.5, 74 * (1 + exp(.5, .02))) * exp(.5, .1) * 1.4, 1.6), .42, 1)), .6, .25), -12)
    s = 1.2; put("carousel_whirl", room(sweep(s, [(0, 240), (1.0, 2300), (s, 900)], [(0, 0), (.9, 1), (s, 0)], 1.8) * 1.6 + mix(s, *[(pipe(.13, HZ(62 + k), .8), .1 * k, .3 + .05 * k) for k in range(11)]), .5, .25), -15)
    put("ca_note", big(pipe(.34, HZ(62)), .9, .2, 4200, .3), -18)
    # diver: something speaks inside a bell full of water
    s = 2.4; put("diver_roar", big(mix(s, (svf(growl(s, 38, "ouou", curve(s, [(0, 0), (.4, .8), (1.2, 1), (s, 0)]), 6, .52), 620, 1.6) * 1.5, 0, 1.2), (bubbles(s, 70, 140, 620), 0, .8), (modes(s, [(98, 1, .5), (171, .6, .35), (263, .4, .25)]) * .8, .02, .8)), 2.0, .45, 2000), -10)
    s = 1.2; put("diver_dive", room(mix(s, (sweep(.6, [(0, 1800), (.5, 240), (.6, 180)], [(0, 0), (.05, 1), (.6, 0)], 1.1) * 1.8, 0, 1), (bubbles(1.1, 40, 130, 700), .08, 1), (sine(.5, curve(.5, [(0, 190), (.5, 48)])) * exp(.5, .16) * 1.2, .02, 1)), .5, .25), -14)
    s = 1.5; put("diver_rise", room(mix(s, (sine(.4, curve(.4, [(0, 46), (.4, 150)])) * swell(.4, .3, .06), 0, .9), (svf(noise(1.2), curve(1.2, [(0, 1100), (.12, 5200), (1.2, 1500)]), .8) * exp(1.2, .3, .01) * 3, .26, 1), (drive(sine(.6, 58 * (1 + exp(.6, .03))) * exp(.6, .14) * 1.6, 1.6), .28, 1), (grains(.9, 34, 900, 5200, .008, .3, .7), .5, .6)), .8, .3), -11)
    s = 1.8; put("diver_clang", big(mix(s, (bell(s, 196, 1.2, 1.2, 1.0, .004), 0, 1), (clank(.5, 330, .14), 0, .9), (drive(sine(.4, 70) * exp(.4, .09) * 1.4, 1.6), 0, .8), (growl(.9, 58, "ao", swell(.9, .1, .5), 6, .6), .15, .5)), 1.4, .3, 3400), -10)
    put("di_note", big(mix(1.3, (sine(1.3, HZ(74)) * exp(1.3, .34, .004) + .3 * sine(1.3, HZ(74) * 2.01) * exp(1.3, .12, .002), 0, 1), (sine(.9, HZ(74)) * exp(.9, .25, .01), .36, .22)), 2.6, .5, 2600, .9), -18)
    # understudy: one laugh, badly timed, and a few hands that clap
    s = 2.3; y = np.zeros(N(s))
    for k, (tt, p) in enumerate(((0, 250), (.24, 292), (.46, 270), (.66, 246), (.85, 226), (1.05, 200))): d = .2; place(y, throat(d, curve(d, [(0, p * 1.12), (d, p * .82)]), ((880, 1, 6), (1420, .8, 7), (2900, .35, 7)), .16, .05) * swell(d, .015, .12), tt, 1 - .06 * k)
    c = np.zeros(N(s))
    for k in range(26): place(c, bp(noise(.03), RNG.uniform(900, 1500), 5200) * exp(.03, .006, .001), .5 + RNG.uniform(0, 1.6), RNG.uniform(.3, .9))
    put("understudy_roar", big(mix(s, (y, 0, 1.2), (c, 0, 1), (y[: N(1.4)] * 0 + growl(1.4, 74, "eae", curve(1.4, [(0, 0), (.6, .6), (1.4, 0)]), 4, .8) * .6, .4, .6)), 1.9, .45, 3600), -11)
    put("understudy_pages", mix(.8, (paper(.7, 34), 0, 1), (sweep(.4, [(0, 500), (.2, 2600), (.4, 900)], [(0, 0), (.15, 1), (.4, 0)], 1.4), 0, .7)), -19)
    s = 1.0; put("understudy_gasp", big(whisper(.7, "ae", curve(.7, [(0, 0), (.5, 1), (.6, .2), (.7, 0)]), .9, 1.1, 5) + mix(.7, *[(whisper(.4, "ea", swell(.4, .2, .1), .9, RNG.uniform(.9, 1.3), 5), RNG.uniform(0, .25), .5) for _ in range(5)]), 1.2, .4, 4200, .3), -16)
    y = np.zeros(N(.9)); place(y, sum(sine(.9, HZ(62) * k * (1 + .0003 * k * k)) * exp(.9, .26 / k ** .7, .001) * np.sin(np.pi * k * .19) / k ** .75 for k in range(1, 15)), 0, 1); place(y, bp(noise(.02), 1500, 6000) * exp(.02, .004), 0, .7); put("un_note", big(y, 1.0, .22, 4600, .3), -17)
    # signalman: a whistle a long way down the line, then all at once here; levers
    s = 2.5; en = curve(s, [(0, 0), (.12, .5), (.7, .6), (.8, 1), (1.9, 1), (s, 0)]); x = curve(s, [(0, .96), (.15, 1), (1.9, 1), (s, .93)]); put("signalman_roar", big(sum(g * sine(s, f * x * (1 + .004 * np.sin(TAU * 6 * T(s) + f))) for f, g in ((294, 1), (349, .9), (440, .8), (523, .5), (588, .35))) * en * .5 + bp(noise(s), 900, 5200) * en * .7 + growl(s, 49, "aoa", curve(s, [(0, 0), (.9, 0), (1.3, 1), (s, 0)]), 5, .6) * .8, 2.2, .45, 3600), -10)
    s = .8; put("signalman_set", room(mix(s, (clank(.3, 420, .05), 0, 1), (modes(.3, [(130, 1.4, .06), (290, 1, .04)]), 0, 1), (rattle(.3, 60, exp(.3, .2), 900), .08, .4), (clank(.4, 560, .09), .3, 1.1), (modes(.3, [(98, 1.6, .07)]), .3, 1)), .5, .22), -14)
    s = 1.4; put("signalman_points", room(mix(s, (clank(.4, 300, .08), 0, 1), (sweep(.5, [(0, 1900), (.4, 3600), (.5, 2600)], [(0, 0), (.1, 1), (.5, 0)], 5) * .8, .1, .7), (clank(.6, 510, .16), .5, 1.2), (drive(sine(.4, 66) * exp(.4, .09) * 1.4, 1.5), .5, 1)), .7, .3), -12)
    put("si_note", big(bell(1.0, HZ(74), .42, 1.25, .9, .003), 1.2, .25, 5000, .3), -18)
    # hush: a breath in, and then what a room sounds like when everyone in it stops
    s = 2.8; y = np.zeros(N(s))
    for k in range(14): d = RNG.uniform(.4, .8); place(y, whisper(d, ("sua", "eui", "uae", "iou")[k % 4][:3].replace("s", "u"), swell(d, .15, .3), .95, RNG.uniform(1.1, 1.5), 6), RNG.uniform(.1, 1.5), RNG.uniform(.2, .6))
    put("hush_roar", big(mix(s, (svf(shaped(1.7, -.4), curve(1.7, [(0, 240), (1.55, 2600), (1.7, 900)]), 2, "bp") * curve(1.7, [(0, 0), (1.5, 1), (1.58, 0), (1.7, 0)]) ** 2 * 3.4, 0, 1), (y, 0, .9), (glass(1.1, 1245) * .5, 1.62, .6), (sine(1.0, 41) * exp(1.0, .4, .01) * 1.3, 1.6, .9)), 3.0, .5, 3000, 1.0), -12)
    s = .95; put("hush_gasp", big(svf(shaped(s, -.2), curve(s, [(0, 500), (.8, 3400), (s, 2000)]), 1.8, "bp") * curve(s, [(0, 0), (.78, 1), (.83, 0), (s, 0)]) ** 1.6 * 3 + mix(s, *[(whisper(.5, "ia", swell(.5, .3, .05), .95, k, 5), .28, .4) for k in (1.1, 1.3, 1.5)]), .8, .3, 4200, .2), -13)
    s = 1.5; put("hush_seen", mix(s, (big(np.flip(glass(.8, 988)) * .9, 1.6, .4, 5200, .6), 0, 1), (throat(.9, curve(.9, [(0, 1500), (.2, 2100), (.9, 900)]), ((2100, 1, 7), (3400, .6, 7)), .4, .1) * swell(.9, .04, .6), .55, .4), (paper(.7, 22), .55, .5)), -12)
    put("hush_quiet", big(mix(1.2, (sine(1.2, curve(1.2, [(0, 196), (1.2, 98)])) * exp(1.2, .3, .02), 0, .8), (lp(noise(1.2), 400) * swell(1.2, .05, .9) * 2, 0, 1)), 1.4, .3, 1200, .3), -20)
    put("hu_note", big(glass(1.7, HZ(74)), 3.2, .55, 5200, 1.0), -20)
    return SFX


def pack(out):
    path = os.path.join(out, "sfx.json"); cal = json.load(open(path))["cal"]; click = np.zeros(N(cal + .1)); click[N(cal)] = .8; parts, pos, spr = [click], len(click), {}
    for n, (x, db) in build().items():
        y = x * 10 ** ((db - loud(x)) / 20); y = limit(y, .84) if np.abs(y).max() > .84 else y; spr[n] = [FILE, round(pos / SR, 5), round(len(y) / SR, 4), 0]; parts += [y, np.zeros(N(.09))]; pos += len(y) + N(.09)
    from scipy.io import wavfile
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        wavfile.write(f.name, SR, np.concatenate(parts).astype(np.float32)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f.name, "-ar", "32000", "-map_metadata", "-1", "-c:a", "libmp3lame", "-q:a", "7", os.path.join(out, FILE)], check=True)
    bank = json.load(open(path)); bank["sfx"] = {**{k: v for k, v in bank["sfx"].items() if v[0] != FILE}, **spr}; json.dump(bank, open(path, "w"), separators=(",", ":"))
    size = os.path.getsize(os.path.join(out, FILE)); print(f"bosses {len(SFX)} sounds, {size/1000:.0f} KB, {pos/SR:.1f} s"); return size


if __name__ == "__main__": pack(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/assets/audio"))
