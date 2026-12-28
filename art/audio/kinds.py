"""Everyone who walks, by ear. id_: near and at rest. al_: it has noticed you. wu_: it is about to strike, and the sound is exactly as long as the blow takes to come (wind in core/data.ts), rising to its end.
Also the crowd as one breathing thing. Kept in kinds.mp3 and crowd.mp3. Usage: python kinds.py [OUT_DIR]"""
import re, os, sys
from lib import *
from sfx import room, grains
from guns import clank, sweep
from foes import throat, swell, bubbles
from pack import pack, HOME

SFX, LOOPS = {}, {}
WIND = {m[1]: float(m[2]) for m in re.finditer(r'\{ id: "(\w+)", name: [^\n]*? wind: ([\d.]+)', open(re.sub(r"art/audio/.*$", "src/core/data.ts", os.path.abspath(__file__))).read())}
AH = ((720, 1, 6), (1180, .8, 7), (2700, .35, 7)); OH = ((430, 1.1, 5), (840, .8, 6), (2500, .2, 7)); EE = ((320, .8, 6), (2150, .9, 8), (3050, .6, 8)); UH = ((560, 1, 5), (1220, .6, 6), (2400, .3, 7))


def put(name, x, db, tail=-48): SFX[name] = (fade(trim(presence(x), tail), .004, .04), db)
def up(sec, p=2.0, end=.05): t = T(sec); return np.clip(t / sec, 0, 1) ** p * np.clip((sec - t) / end, 0, 1) ** .6
def rasp(sec, a, b, q=2.2): return svf(shaped(sec, -.2), np.linspace(a, b, N(sec)), q, "bp") * 2.6
def ticks(sec, n, f, d=.007, late=.6, rise=.5, g=1.0): return mix(sec, *[(clank(.05, f * (1 + rise * k / n), d, 3), max(0, (sec - .05)) * (k / n) ** late, g * (.4 + .6 * k / n)) for k in range(n)])


def near():
    seed(601)
    for i in range(2):
        j = (1, .9)[i]
        s = 1.15; put(f"id_drifter_{i+1}", room(throat(s, curve(s, [(0, 92 * j), (.4, 104 * j), (s, 78 * j)]), UH, .2, .03, i) * swell(s, .3, .6), .5, .22), -25)
        s = .55; put(f"id_skitter_{i+1}", room(mix(s, *[(clank(.03, 2300 * j * RNG.uniform(.94, 1.06), .004, 3) + bp(noise(.03), 2000, 6000) * exp(.03, .003), .028 * k + RNG.uniform(0, .008), .9 * (.5 + .5 * np.sin(k * .8))) for k in range(16)], (rasp(s, 3400, 2500) * swell(s, .1, .3), 0, .25)), .3, .16), -25)
        s = .8; put(f"id_listener_{i+1}", room(mix(s, *[(modes(.14, [(980 * j, 1, .022), (1930 * j, .6, .013), (420, .5, .03)]), t, g) for t, g in ((0, 1), (.13, .7), (.36, .9), (.43, .5))]), .9, .4), -23)
        s = 1.0; put(f"id_blister_{i+1}", room(bubbles(s, 15, 70 * j, 230) * swell(s, .1, .4) * 1.4 + throat(s, 62 * j, OH, .35, .1, i) * swell(s, .3, .5) * .6, .4, .18), -24)
        s = 1.1; put(f"id_slab_{i+1}", room(mix(s, (svf(saw(.8, curve(.8, [(0, 46), (.5, 64), (.8, 41)])), 620 * j, 10, "bp") * swell(.8, .2, .3) * 1.4, 0, 1), (clank(.35, 262 * j, .06, 5), .55, .7), (clank(.3, 318 * j, .05, 5), .68, .45), (throat(.9, 58, OH, .3, .05) * swell(.9, .3, .4), .05, .6)), .6, .24), -22)
        s = .8; put(f"id_gob_{i+1}", room(throat(s, curve(s, [(0, 118 * j), (.2, 96), (.5, 132), (s, 88)]), OH, .3, .25, i) * swell(s, .06, .4) * (.5 + .5 * np.sign(sine(s, 13))) + bubbles(s, 8, 200, 480) * .5, .3, .16), -24)
        s = 1.3; put(f"id_crier_{i+1}", room(throat(s, curve(s, [(0, 410 * j), (.12, 505 * j), (.45, 392), (.5, 470), (.8, 370), (s, 330)]), AH, .16, .015, i) * (swell(.45, .05, .25).tolist() + (swell(s - .45, .06, .6) * .8).tolist() + [0] * 9)[:N(s)], .8, .36), -25)
        s = 1.0; put(f"id_low_{i+1}", room(mix(s, *[(bp(noise(.05), 2200, 7500) * exp(.05, .012, .003), RNG.uniform(0, .8), RNG.uniform(.4, 1)) for _ in range(13)], (throat(s, 48 * j, UH, .1, .14, i) * swell(s, .3, .4), 0, .55)), .2, .1), -25)
        s = 1.1; a = throat(s, curve(s, [(0, 165 * j), (.5, 196 * j), (s, 147)]), AH, .12, .02, i) * swell(s, .35, .3); put(f"id_echo_{i+1}", room(mix(s + .5, (a[::-1], 0, .7), (a, .19, .5), (a, .38, .28)), 1.2, .5), -25)
        s = 1.4; m = (147, 175)[i]; put(f"id_mender_{i+1}", room(mix(s, (throat(.7, m, ((300, 1.2, 6), (760, .4, 7), (2300, .12, 7)), .05, 0) * swell(.7, .12, .2), 0, 1), (throat(.75, m * 1.189, ((300, 1.2, 6), (760, .4, 7), (2300, .12, 7)), .05, 0) * swell(.75, .1, .4), .6, 1)), .9, .4), -24)
        s = 1.4; put(f"id_marked_{i+1}", room(drive(throat(s, curve(s, [(0, 52 * j), (.5, 68), (s, 44)]), ((390, 1.2, 5), (860, 1, 6), (1900, .5, 6)), .25, .12, i) * swell(s, .2, .7) * 1.4, 2) + mix(s, (clank(.6, 205, .16, 5), .3, .4)), .9, .34), -20)


def alert():
    seed(631)
    s = .7; put("al_drifter", room(throat(s, curve(s, [(0, 98), (.22, 152), (s, 128)]), AH, .16, .03) * swell(s, .05, .4), .6, .28), -22)
    s = .4; put("al_skitter", room(throat(s, curve(s, [(0, 420), (.08, 780), (s, 610)]), EE, .3, .06) * swell(s, .02, .25), .4, .22), -22.5)
    s = .75; put("al_listener", room(mix(s, *[(modes(.12, [(1240 + 90 * k, 1, .018), (2480, .5, .01)]), .055 * k, .6 + .06 * k) for k in range(6)], (sine(.5, curve(.5, [(0, 310), (.5, 466)])) * swell(.5, .15, .25), .22, .8)), 1.0, .4), -21)
    s = .6; put("al_blister", room(throat(s, curve(s, [(0, 74), (.2, 118), (s, 60)]), OH, .3, .2) * swell(s, .03, .3) + bubbles(s, 14, 90, 330), .4, .2), -22)
    s = .75; put("al_slab", room(mix(s, (clank(.5, 232, .1, 5), 0, 1), (clank(.5, 246, .1, 5), .19, 1.1), (low_(.3, 120, 60), 0, 1), (low_(.3, 120, 60), .19, 1), (throat(.6, curve(.6, [(0, 62), (.6, 84)]), OH, .2, .06) * swell(.6, .2, .2), .1, .8)), .7, .3), -18)
    s = .5; put("al_gob", room(throat(s, curve(s, [(0, 108), (.07, 205), (.12, 96), (.22, 190), (s, 102)]), OH, .22, .2) * swell(s, .01, .25), .3, .18), -22)
    s = .7; put("al_crier", room(throat(s, curve(s, [(0, 350), (.1, 640), (.35, 590), (s, 520)]), AH, .3, .02) * swell(s, .03, .4) + rasp(s, 1500, 4200) * swell(s, .1, .4) * .3, 1.0, .4), -20)
    s = .45; put("al_low", room(mix(s, *[(bp(noise(.03), 1900, 7000) * exp(.03, .006), .016 * k, 1.4) for k in range(9)], (throat(.4, curve(.4, [(0, 58), (.4, 112)]), UH, .15, .1) * swell(.4, .06, .15), .04, 1)), .2, .14), -21)
    s = .6; a = throat(s, curve(s, [(0, 196), (.2, 294), (s, 262)]), AH, .1, .02) * swell(s, .04, .3); put("al_echo", room(mix(1.3, (a[::-1], 0, .9), (a, .55, 1), (a, .74, .55), (a, .93, .3)), 1.1, .42), -22)
    s = .8; put("al_mender", room(throat(s, 220, OH, .06, 0) * swell(s, .08, .4) + throat(s, 262, OH, .06, 0, 2) * swell(s, .16, .4) * .7, 1.2, .5), -21.5)
    s = 1.0; put("al_marked", room(drive(throat(s, curve(s, [(0, 60), (.25, 128), (s, 74)]), AH, .3, .1) * swell(s, .04, .5) * 1.6, 2.4) + mix(s, (clank(.8, 164, .22, 5), 0, .6)), 1.1, .4), -15.5)
    s = .6; put("al_waxer", room(lp(throat(s, curve(s, [(0, 88), (.25, 116), (s, 92)]), OH, .1, .02) * swell(s, .06, .3), 750, 3) * 2 + bubbles(s, 5, 160, 320) * .5, .3, .16), -21.5)
    s = .9; put("al_wether", room(mix(s, *[(bell(.6, 415, .3, .8, .8, .003), t, g) for t, g in ((0, 1), (.15, .8), (.3, .6))], (throat(.7, curve(.7, [(0, 130), (.2, 210), (.7, 170)]), AH, .1, .14) * swell(.7, .05, .3), .05, .6)), .7, .3), -19.5)
    s = .6; put("al_tether", room(mix(s, (svf(saw(.5, curve(.5, [(0, 70), (.5, 140)])), 1700, 8, "bp") * swell(.5, .1, .15), 0, 1.2), (clank(.2, 760, .05, 4), .36, .6)), .4, .2), -21)
    s = .7; put("al_kettle", room(sine(s, curve(s, [(0, 1250), (.2, 1720), (s, 1580)]) * (1 + .012 * sine(s, 21))) * swell(s, .08, .35) * .7 + bp(noise(s), 2800, 7500) * swell(s, .1, .3) * .5 + bubbles(s, 8, 200, 500) * .4, .4, .2), -22)
    s = .6; put("al_stilt", room(mix(s, *[(modes(.25, [(f, 1.4, .03), (f * 2.7, 1, .02), (f * 5.2, .5, .012)]), t, 1) for f, t in ((210, 0), (175, .11), (240, .2))], (throat(.5, 74, UH, .2, .03) * swell(.5, .15, .2), .1, .4)), .5, .24), -20)
    s = .5; b = np.maximum(0, sine(s, curve(s, [(0, 30), (s, 58)]))) ** 4; put("al_moth", bp(noise(s), 1300, 7200) * b * swell(s, .05, .2) * 2.4 + sine(s, curve(s, [(0, 2900), (s, 3700)])) * swell(s, .1, .2) * .15, -24)
    s = .7; put("al_halves", room(throat(s, curve(s, [(0, 277), (.2, 392), (s, 330)]), AH, .12, .03) * swell(s, .03, .4) * .7 + throat(s, curve(s, [(0, 131), (.3, 185), (s, 156)]), OH, .12, .03, 1) * swell(s, .09, .3), .6, .28), -21)
    s = .7; put("al_snuffer", room(rasp(s, 500, 2600, 3) * up(s, 1.6, .06) + mix(s, (svf(saw(.2, curve(.2, [(0, 430), (.2, 640)])), 2500, 9, "bp") * swell(.2, .03, .1), .46, .5)), .7, .34), -21)


def low_(s, a, b): return drive(sine(s, b + (a - b) * exp(s, .03)), 2.4) * exp(s, .07)


def windup():
    """one shape for all, so it means the same thing from everyone: it starts small, climbs, and stops dead where the blow lands. What climbs is each one's own"""
    seed(661); W = WIND
    def v(k, a, b, forms, breath=.2, rough=.04, sd=0, p=1.7, f=None): s = W[k]; return throat(s, np.linspace(a, b, N(s)) if f is None else f, forms, breath, rough, sd) * up(s, p)
    s = W["drifter"]; put("wu_drifter", v("drifter", 105, 205, AH, .4) + rasp(s, 700, 2400) * up(s) * .5, -19)
    s = W["skitter"]; put("wu_skitter", ticks(s, 15, 2200, .005, .7, .7, 1.2) + v("skitter", 480, 900, EE, .4, .05) * .7, -19)
    s = W["listener"]; put("wu_listener", ticks(s, 9, 1150, .016, .55, .8, .9) + sine(s, np.linspace(420, 980, N(s))) * up(s) * .6, -17.5)
    s = W["blister"]; put("wu_blister", mix(s, *[(sine(.07, np.linspace(1, 1.9, N(.07)) * (130 + 420 * k / 18)) * np.sin(np.pi * T(.07) / .07), (s - .08) * (k / 18) ** .7, .4 + .6 * k / 18) for k in range(18)]) * 1.2 + rasp(s, 400, 1500, 3) * up(s) * .5, -18.5)
    s = W["slab"]; put("wu_slab", svf(saw(s, np.linspace(48, 118, N(s))), np.linspace(700, 2100, N(s)), 7, "bp") * up(s, 1.3) * 1.8 + svf(saw(s, np.linspace(71, 171, N(s))), np.linspace(1500, 3300, N(s)), 9, "bp") * up(s, 1.5) + v("slab", 60, 98, OH, .2) * .7, -15.5)
    s = W["gob"]; put("wu_gob", v("gob", 90, 170, ((520, 1, 5), (1450, 1, 5), (2700, .5, 6)), .7, .3) * (.45 + .55 * np.abs(sine(s, np.linspace(14, 34, N(s))))) * 1.4, -18)
    s = W["crier"]; put("wu_crier", room(v("crier", 290, 760, AH, .35, .01, 0, 1.4) + rasp(s, 1300, 5200, 2.5) * up(s, 1.4) * .7, .6, .2)[:N(s)], -15.5)
    s = W["low"]; put("wu_low", v("low", 58, 190, UH, .15, .16) * 1.2 + mix(s, *[(bp(noise(.03), 2200, 7000) * exp(.03, .006), (s - .03) * (k / 14) ** .6, .5 + .06 * k) for k in range(14)]) * .8, -18)
    s = W["echo"]; a = v("echo", 175, 330, AH, .1, .02); put("wu_echo", mix(s, (a, 0, .8), (a[:N(s * .66)] * .6, s * .34, .7), (a[:N(s * .33)], s * .67, .9)), -18.5)
    s = W["mender"]; put("wu_mender", v("mender", 196, 294, OH, .08, 0) + v("mender", 233, 370, OH, .08, 0, 2) * .7 + ticks(s, 6, 2600, .006, .8, .2, .4), -18.5)
    s = W["marked"]; put("wu_marked", drive(v("marked", 56, 150, AH, .35, .1) * 1.6, 2.4) + ticks(s, 7, 420, .03, .7, .5, .6), -14)
    s = W["waxer"]; put("wu_waxer", lp(v("waxer", 82, 176, OH, .12, .03) * 1.6, 1500, 3) * 1.6 + bubbles(s, 14, 400, 1500, True) * up(s, .8) * 1.1, -16.5)
    s = W["wether"]; put("wu_wether", mix(s, *[(bell(.24, 415 * (1 + .03 * k), .12, .9, .9, .003), (s - .09) * (k / 7) ** .75, .45 + .09 * k) for k in range(7)])[:N(s)] + v("wether", 120, 230, AH, .1, .16) * .5, -17)
    s = W["tether"]; y = np.maximum(0, sine(s, np.linspace(3.5, 13, N(s)))) ** 2; put("wu_tether", svf(noise(s), np.linspace(900, 3400, N(s)), 3, "bp") * y * up(s, .9) * 3 + svf(saw(s, np.linspace(76, 190, N(s))), 1900, 8, "bp") * up(s) * .8, -17)
    s = W["kettle"]; put("wu_kettle", sine(s, np.linspace(1150, 2500, N(s)) * (1 + .014 * sine(s, 27))) * up(s, 1.3) * .7 + bp(noise(s), 2600, 8000) * up(s, 1.8) + clank(s, 480, .05) * .4, -18)
    s = W["stilt"]; put("wu_stilt", svf(saw(s, np.linspace(40, 116, N(s))), np.linspace(900, 2600, N(s)), 8, "bp") * up(s, 1.1) * 1.6 + ticks(s, 6, 300, .02, .7, 1.0, .8), -17)
    s = W["moth"]; put("wu_moth", bp(noise(s), 1800, 8000) * (.2 + .8 * np.maximum(0, sine(s, np.linspace(38, 85, N(s)))) ** 3) * up(s, 1.1, .02) * 2.4, -23)
    s = W["halves"]; put("wu_halves", v("halves", 247, 440, AH, .15, .03) * .8 + v("halves", 124, 233, OH, .15, .03, 1), -18)
    s = W["snuffer"]; put("wu_snuffer", rasp(s, 450, 3600, 3.4) * up(s, 1.4) * 1.3 + v("snuffer", 84, 168, UH, .8) * .4, -17.5)
    # the ten great ones, each with a thing of its own that climbs
    s = W["sexton"]; put("wu_sexton", mix(s, (svf(saw(s, np.linspace(39, 80, N(s))), np.linspace(520, 1500, N(s)), 6, "bp") * up(s, 1.1) * 2, 0, 1), *[(bell(.3, 147 * 2 ** (k / 12), .2, .9, .8), s * k / 5, .3 + .1 * k) for k in range(4)])[:N(s)], -13.5)
    s = W["haulback"]; put("wu_haulback", drive(svf(saw(s, np.linspace(44, 132, N(s))) + noise(s) * .5, np.linspace(420, 1900, N(s)), 2, "bp") * up(s, 1.2) * 3, 2.2) + ticks(s, 12, 340, .02, .6, .6, .6), -13)
    s = W["choir"]; put("wu_choir", sum(v("choir", a, b, AH, .08, 0, i, 1.3) for i, (a, b) in enumerate(((147, 220), (175, 277), (220, 330)))), -14)
    s = W["lamplighter"]; put("wu_lamplighter", svf(noise(s), np.linspace(1200, 6000, N(s)), 2.2, "bp") * up(s, 1.3) * 2.6 + sine(s, np.linspace(523, 1245, N(s))) * up(s, 1.6) * .5 + ticks(s, 5, 1900, .02, .7, .3, .5), -14.5)
    s = W["postmaster"]; put("wu_postmaster", mix(s, *[(sum(sine(.1, f * k) / k for k in range(1, 7)) * swell(.1, .01, .03), t * s, g) for f, t, g in ((294, 0, .5), (294, .22, .6), (440, .42, .8), (587, .64, 1), (587, .82, 1.1))])[:N(s)] + rasp(s, 900, 3000) * up(s) * .4, -14.5)
    s = W["carousel"]; put("wu_carousel", sum(np.sign(sine(s, f * np.linspace(1, 1.5, N(s)))) * .3 for f in (262, 330)) * up(s, 1.1) * (.5 + .5 * np.abs(sine(s, np.linspace(5, 14, N(s))))) + svf(saw(s, np.linspace(50, 120, N(s))), 1400, 7, "bp") * up(s), -15)
    s = W["diver"]; put("wu_diver", bubbles(s, 26, 180, 620, True) * up(s, .7) * 1.2 + sine(s, np.linspace(294, 660, N(s))) * up(s, 1.5) * .7 + clank(s, 190, .1) * .4, -15)
    s = W["understudy"]; put("wu_understudy", v("understudy", 220, 494, EE, .2, .01) + mix(s, *[(bp(noise(.03), 1600, 6000) * exp(.03, .006), (s - .03) * (k / 9) ** .7, 1) for k in range(9)]) * .7, -15.5)
    s = W["signalman"]; put("wu_signalman", mix(s, *[(clank(.16, f, .05, 4), t * s, .5 + .5 * t) for f, t in ((880, 0), (740, .16), (880, .32), (740, .46), (880, .6), (740, .72), (880, .82), (740, .91))])[:N(s)] + svf(saw(s, np.linspace(60, 140, N(s))), 1700, 8, "bp") * up(s) * .8, -15)
    s = W["hush"]; put("wu_hush", sum(sine(s, f * np.linspace(1, 1.26, N(s)) * (1 + .002 * sine(s, 6 + i))) for i, f in enumerate((880, 1109, 1319))) * up(s, 1.4, .02) * .5 + rasp(s, 3000, 7000, 3) * up(s, 2) * .4, -16.5)


def crowd():
    """many at once: breath and low voices with no single one to be heard, and the shuffle under them. Repeats after eight seconds and has no landmark to notice that by"""
    seed(691); L = 8.0
    for nm, ang in (("crowd", 0), ("crowdmad", 1)):
        y = np.zeros(N(L))
        for k in range(46):
            s = RNG.uniform(1.0, 2.2) * (.6 if ang else 1); f0 = RNG.uniform(66, 150) * (1.5 if ang else 1); sh = AH if ang or RNG.uniform() < .3 else (OH, UH)[k % 2]
            place(y, throat(s, curve(s, [(0, f0), (s * .4, f0 * RNG.uniform(1.04, 1.3)), (s, f0 * RNG.uniform(.75, .95))]), tuple((c * RNG.uniform(.9, 1.1), g, q) for c, g, q in sh), RNG.uniform(.2, .6), RNG.uniform(.02, .1), k) * swell(s, s * .4, s * .45), RNG.uniform(0, L), RNG.uniform(.4, 1), True)
        for k in range(120): place(y, lp(noise(.09), RNG.uniform(500, 1400)) * exp(.09, .02, .006), RNG.uniform(0, L), RNG.uniform(.5, 1.4) * (1.6 if ang else 1), True)
        y3 = verb_loop(y, .9, .5, 2600).mean(0); LOOPS[nm] = (y3 + loop_noise(L, -.5, 250, 1500) * .2 * loop_lfo(L, (2, 3, 5), .4, 1), -21 if ang else -23)


def build(): near(); alert(); windup(); crowd(); return SFX, LOOPS


if __name__ == "__main__": o = sys.argv[1] if len(sys.argv) > 1 else HOME; build(); pack(o, "kinds.mp3", SFX); pack(o, "crowd.mp3", LOOPS, True, 24000, ("-b:a", "32k"))
