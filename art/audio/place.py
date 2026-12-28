"""The street when nobody touches it (sp_), rain on what it falls on, and the small things in the hand: finds by their worth (pk_), the bench (bn_), the menus (ui).
Kept in place.mp3, rain.mp3 and small.mp3. Usage: python place.py [OUT_DIR]"""
import sys
from lib import *
from sfx import room, grains
from guns import clank, sweep
from foes import swell, bubbles
from pack import pack, HOME

SFX, SMALL, LOOPS = {}, {}, {}
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def put(name, x, db=-24.0, tail=-48, to=None): (SFX if to is None else to)[name] = (fade(trim(presence(x), tail), .004, .05), db)
def hinge(s, a, b, form=1500, q=9): return svf(saw(s, curve(s, [(0, a), (s * .55, b), (s, a * .8)])), curve(s, [(0, form), (s * .5, form * 1.7), (s, form * .8)]), q, "bp") * swell(s, .15, .3)


def street():
    seed(711)
    for i in range(2):
        s = 1.6; j = (1, 1.19)[i]; put(f"sp_sign_{i+1}", room(mix(s, (hinge(.9, 88 * j, 150 * j), 0, 1), (hinge(.6, 120 * j, 80 * j, 1900), .8, .7), (clank(.4, 720 * j, .08, 5), .82, .12)), 1.2, .4), -29)
        s = 1.4; put(f"sp_shutter_{i+1}", room(mix(s, *[(modes(.4, [(184 * j, 1, .06), (402 * j, .8, .04), (770, .4, .02)]) + bp(noise(.4), 600, 2400) * exp(.4, .008), t, g) for t, g in ((0, .5), (.26, 1), (.41, .45))], (hinge(.3, 90, 130), 0, .3)), 1.4, .4), -27)
    s = 3.2; put("sp_wire", room(sum(sine(s, f * (1 + .004 * sine(s, .7 + i))) * swell(s, .9 + .2 * i, 1.4) * g for i, (f, g) in enumerate(((196, .6), (294, 1), (441, .7), (590, .4), (884, .25)))) * (.7 + .3 * sine(s, 6.5)), 1.4, .4), -31)
    s = 4.0; put("sp_tram", room(lp(shaped(s, -.6), 900) * swell(s, 1.6, 2) * (1 + .3 * sine(s, 5.2)) * 1.6 + mix(s, *[(clank(.3, 510, .06, 4), 1.2 + .19 * k + .34 * (k // 2), .12) for k in range(5)], (bell(1.2, hz(77), .8, .8, .3), 2.4, .16), (bell(1.2, hz(77), .8, .8, .3), 2.62, .12)), 2.4, .7, 1800), -29)
    s = 5; put("sp_bell", lp(verb(bell(s, hz(50), 3.6, .8, .1), 3.2, .7, 1500).mean(0), 1300), -31, -40)
    for i in range(2): put(f"sp_drip_{i+1}", room(mix(.6, *[(sine(.12, (1080, 860)[i] * (1 + .55 * T(.12) / .12)) * exp(.12, .025, .002), t, g) for t, g in ((0, 1), (.21, .4))]), 1.8, .8), -29)
    for i in range(2):
        s = 1.7; y = np.zeros(N(s))
        for k, (t, f) in enumerate(((0, 1), (.36, 1.08), (.66, .98), (.93, .9))[: 4 - i]):
            d = .3; w = curve(d, [(0, 900 * f), (.07, 1500 * f), (.18, 1290 * f), (d, 830 * f)]); place(y, (saw(d, w) * .4 + sine(d, w)) * swell(d, .03, .12), t, 1 - .15 * k)
        put(f"sp_gull_{i+1}", room(lp(y, 4200), 1.8, .6), -31)
    s = 3.4; put("sp_hull", room(hinge(s, 71, 98, 520, 6) * 1.4 + hinge(s, 106, 142, 900, 8) * .5, 2.6, .6, 1800), -28)
    s = 3.6; put("sp_buoy", lp(verb(mix(s, (bell(3, hz(67), 2.2, .9, .2), 0, 1), (bell(2.4, hz(67), 2.2, .9, .2), 1.15, .55)), 2.4, .5, 2400).mean(0), 2600), -31)
    s = 2.4; put("sp_gust", svf(shaped(s, -.3), curve(s, [(0, 380), (1.0, 1500), (s, 420)]), .8, "bp") * curve(s, [(0, 0), (1.0, 1), (s, 0)]) ** 1.5 * 3, -29)
    for i in range(2):
        s = 2.2; y = np.zeros(N(s))
        for dt, d in ((0, .22), (.42, .18), (.68, .62), (1.5, .3)): f = (392, 349)[i]; t = T(d); place(y, sine(d, f * (1 - .03 * t / d + .01 * np.sin(TAU * 5 * t))) * swell(d, .05, d * .3) + bp(noise(d), f * .8, f * 3) * swell(d, .05, .1) * .1, dt, 1)
        put(f"sp_owl_{i+1}", room(y, 1.6, .5), -31)
    s = 1.1; put("sp_branch", room(mix(s, *[(modes(.2, [(420 * f, 1, .02), (950 * f, .7, .012), (1800, .4, .006)]) + bp(noise(.2), 900, 4000) * exp(.2, .005), t, g) for t, f, g in ((0, 1, .5), (.13, 1.2, .3), (.38, .9, 1))]), 1.0, .4), -28)
    s = 1.2; put("sp_rail", room(mix(s, *[(modes(.5, [(f, 1, .09), (f * 1.51, .6, .06), (f * 2.3, .4, .04)]), t, g) for f, t, g in ((1900, 0, .8), (2370, .3, .4), (1770, .42, .6))]), 1.6, .5), -31)
    s = 1.6; put("sp_relay", room(mix(s, (clank(.2, 640, .03, 5), 0, 1), (sum(sine(1.2, f) * g for f, g in ((120, 1), (240, .6), (360, .4), (600, .2))) * swell(1.2, .05, .8), .03, .7), (clank(.15, 560, .03, 4), 1.2, .5)), 1.4, .4), -29)
    s = 1.5; y = np.zeros(N(s))
    for k in range(16): place(y, sine(.03, 4300 + 120 * (k % 3)) * np.hanning(N(.03)), .05 * k + .22 * (k // 5), .7)
    put("sp_cricket", y, -33)
    s = 1.8; put("sp_leaves", grains(s, 60, 1800, 8000, .008, None, .5) * swell(s, .5, .8), -31)
    s = 1.8; put("sp_dog", room(mix(s, *[(svf(saw(.16, curve(.16, [(0, 330), (.04, 470), (.16, 240)])), 900, 2, "bp") * swell(.16, .008, .08), t, g) for t, g in ((0, 1), (.3, .8), (.95, .9))]), 2.4, 1.2, 1500), -32)
    # the mall speaker: a few notes of the tune it once played all day, through a torn cone
    for i, tune in enumerate(((74, 69, 65, 67), (72, 69, 65, 62))):
        s = 4.0; y = np.zeros(N(s))
        for k, m in enumerate(tune): place(y, felt_piano(1.4, hz(m), .8), .62 * k, 1)
        put(f"sp_speaker_{i+1}", room(drive(bp(y, 520, 2300) * 3, 2) + bp(noise(s), 900, 3000) * .03, 2.2, .7), -30)
    s = 1.3; put("sp_glass", room(mix(s, *[(modes(.3, [(f, 1, .05), (f * 1.6, .5, .03)]), t, g) for f, t, g in ((3100, 0, .6), (2650, .11, .3), (3900, .5, .35), (3300, .56, .2))]), 1.8, .5), -33)


def rain():
    seed(741); L = 5.0
    def drops(n, f0, f1, d, amp, second=1.6):
        y = np.zeros(N(L))
        for _ in range(n): f = RNG.uniform(f0, f1); k = RNG.uniform(.5, 1.5) * d; place(y, modes(k * 5, [(f, 1, k), (f * second, .5, k * .6)]), RNG.uniform(0, L), RNG.exponential(amp), True)
        return y
    LOOPS["rain_tin"] = (drops(620, 620, 2600, .012, .2, 2.7) + drops(60, 260, 520, .035, .2, 2.3) + loop_noise(L, -.3, 700, 7000) * .22, -26)
    LOOPS["rain_glass"] = (drops(520, 2100, 5600, .006, .16) + drops(70, 900, 1500, .012, .14) + loop_noise(L, -.1, 2500, 9000) * .14, -28)
    y = drops(26, 520, 1150, .02, .3, 1.9)
    for _ in range(46): f = RNG.uniform(380, 900); d = .06; place(y, sine(d, f * (1 + .7 * T(d) / d)) * np.sin(np.pi * T(d) / d), RNG.uniform(0, L), RNG.uniform(.1, .5), True)
    LOOPS["rain_gutter"] = (y + bubbles_loop(L) * .5 + loop_noise(L, -.5, 300, 2400) * .2 * loop_lfo(L, (3, 5, 8), .6, 1), -28)


def bubbles_loop(L):
    y = np.zeros(N(L))
    for _ in range(150): d = RNG.uniform(.02, .05); f = RNG.uniform(500, 1500); place(y, sine(d, f * (1 + .8 * T(d) / d)) * np.sin(np.pi * T(d) / d), RNG.uniform(0, L), RNG.uniform(.05, .3), True)
    return y


def small():
    """soft, wood, brass and paper. All notes are of D minor without its sixth, so they sit with the music"""
    seed(771); S = lambda n, x, db, tail=-46: put(n, x, db, tail, SMALL)
    wood = lambda f, d=.02, g=1: modes(max(.1, d * 6), [(f, 1, d), (f * 2.4, .4, d * .5), (f * 4.1, .12, d * .3)]) * g
    paper = lambda s, a=1500, b=5200: bp(noise(s), a, b) * swell(s, s * .3, s * .5) * (.5 + .5 * np.abs(loop_lfo(s, (5, 9, 14), -1, 1))) * 1.6
    brass = lambda m, s=.5, t=.2: bell(s, hz(m), t, .55, .06)
    S("uitap", mix(.12, (wood(620, .012), 0, 1), (lp(noise(.05), 1400) * exp(.05, .005), 0, .8)), -29)
    S("uitab", mix(.18, (paper(.12), 0, .5), (wood(520, .014), .05, .9)), -29)
    S("uiconfirm", mix(.55, (wood(440, .02), 0, .7), (brass(74, .5, .22), .012, .6), (brass(81, .45, .2), .075, .5)), -25)
    S("uiback", mix(.32, (wood(392, .02), 0, .8), (wood(294, .026), .06, 1), (paper(.16, 900, 3200), 0, .3)), -27)
    S("uideny", mix(.3, (wood(196, .03), 0, 1), (wood(185, .03), .1, 1), (lp(noise(.06), 700) * exp(.06, .012), 0, 1)), -25)
    S("uiopen", mix(.5, (paper(.34), 0, 1), (wood(330, .02), .26, .5)), -28)
    # finds, by worth: scrap is a chink, bronze a coin, better junk has more notes and more air
    for i in range(3): S(f"pk_scrap_{i+1}", mix(.24, (clank(.12, (1480, 1610, 1390)[i], .02, 4, .7), 0, .7), (clank(.1, (1900, 1750, 2080)[i], .018, 3, .7), .035 + .008 * i, .5), (wood(300, .02), 0, .6)), -26)
    S("pk_bronze", mix(.7, (brass(86, .5, .22), 0, .7), (brass(93, .6, .26), .06, .8), (clank(.08, 2300, .012, 3, .6), 0, .3)), -23)
    S("pk_meds", mix(.5, (paper(.2, 1200, 4200), 0, .8), (clank(.1, 1150, .02, 3, .6), .12, .4), (brass(69, .4, .16), .14, .5), (brass(74, .36, .16), .22, .5)), -24)
    S("pk_plain", mix(.5, (clank(.2, 640, .035, 5, .8), 0, .9), (wood(230, .03), 0, 1), (brass(69, .4, .14), .05, .5)), -23)
    S("pk_good", mix(.9, (clank(.2, 700, .04, 5, .8), 0, .7), (wood(250, .03), 0, .8), (brass(69, .6, .26), .05, .7), (brass(77, .7, .3), .13, .75)), -21.5)
    S("pk_rare", mix(1.7, (low2(.4, 150, 73), 0, .9), (clank(.3, 760, .06, 5, .8), 0, .6), *[(brass(m, 1.2, .5), .06 + .085 * k, .62) for k, m in enumerate((69, 74, 77, 81, 86))], (hp(noise(1.2), 5000) * swell(1.2, .3, .8) * .12, .2, 1)), -19)
    S("pk_gun", mix(.8, (clank(.3, 410, .05, 5, .8), 0, 1), (clank(.2, 820, .03, 5, .8), .13, .8), (low2(.2, 170, 90), 0, .8), (brass(62, .6, .24), .15, .6), (brass(69, .6, .24), .2, .5)), -20)
    # the bench: a leather roll opens, heat takes hold, and what is made says so. Prying is iron on iron, then something gives
    S("bn_open", mix(.7, (paper(.3, 700, 2800), 0, 1), *[(clank(.16, f, .03, 4, .7), t, .4) for f, t in ((880, .2), (1240, .28), (720, .35))], (wood(210, .04), .4, .9)), -23)
    S("bn_close", mix(.5, (paper(.26, 700, 2800), 0, .9), (wood(190, .04), .22, 1), (clank(.12, 760, .02, 4, .7), .23, .3)), -24)
    s = 1.25; hum = drive(sum(sine(s, f) for f in (120, 240.5, 361)) * .4 + saw(s, 120) * .3, 3) * curve(s, [(0, 0), (.03, 1), (.5, .8), (.62, 0), (s, 0)])
    S("bn_weld", mix(s, (lp(hum, 3000), 0, .7), (grains(.6, 90, 1800, 7000, .004, None, 1.1) * curve(.6, [(0, 1), (.5, .7), (.6, 0)]), 0, 1), (svf(noise(.5), curve(.5, [(0, 5200), (.5, 1400)]), .7) * exp(.5, .14, .01) * .8, .6, 1), (clank(.5, 520, .12, 5, .8), .62, .7)), -19)
    S("bn_made", mix(1.8, (low2(.5, 150, 73), 0, 1), *[(brass(m, 1.4, .6), .07 * k, .7) for k, m in enumerate((62, 69, 74, 77, 81))]), -18.5)
    S("bn_pry", room(mix(.8, (hingey(.4), 0, 1), (clank(.3, 690, .06, 5), .4, 1), (low2(.16, 210, 110), .4, .9), (clank(.16, 1180, .03, 4), .56, .4)), .3, .16), -20)
    S("bn_apart", mix(.8, (clank(.2, 930, .03, 5), 0, .8), (clank(.2, 610, .04, 5), .12, .9), (clank(.2, 760, .03, 5), .26, .7), (wood(200, .04), .4, 1)), -21)
    S("bn_scrap", mix(.5, *[(clank(.14, RNG.uniform(700, 1700), .025, 4, .8), .05 * k, .7 - .08 * k) for k in range(6)], (wood(180, .04), 0, .8)), -22)
    # warnings with a voice of their own
    S("wn_ammo", mix(.16, (clank(.08, 1750, .012, 3, .6), 0, .8), (clank(.08, 1560, .012, 3, .6), .06, .6)), -25)
    S("wn_behind", mix(.34, (wood(880, .03), 0, 1), (wood(1108, .034), .09, 1.1), (wood(440, .03), .09, .6), (bp(noise(.3), 900, 2600) * swell(.3, .2, .06), 0, .4)), -16)
    S("wn_horde", mix(2.6, (lp(sum(saw(2.6, f * (1 + .003 * sine(2.6, 4.2))) for f in (73.4, 110, 146.8)), 1500) * swell(2.6, .5, 1.1) * .7, 0, 1), (svf(noise(2.6), curve(2.6, [(0, 300), (1.2, 1400), (2.6, 500)]), 1.5, "bp") * swell(2.6, 1.0, 1.0) * 1.4, 0, 1)), -16)
    # the junk press: a piece in the hopper, the lever, the works going round and slowing, the hatch
    S("jp_drop", mix(.42, (clank(.24, 640, .05, 5, .8), 0, 1), (clank(.18, 910, .03, 4, .7), .09, .6), (clank(.12, 720, .02, 4, .6), .17, .35), (wood(150, .05), .01, .9)), -22)
    S("jp_lever", room(mix(.7, (hingey(.3), 0, .9), *[(clank(.06, 1500 + 60 * k, .008, 3, .6), .04 * k, .5) for k in range(7)], (low2(.3, 170, 62), .31, 1.2), (clank(.3, 480, .09, 5, .9), .32, .8)), .3, .14), -19)
    d = 2.0; at = [1.9 * (k / 22) ** 1.55 for k in range(23)]; mot = lp(saw(d, curve(d, [(0, 58), (.25, 96), (1.2, 88), (d, 40)])), 900) * curve(d, [(0, 0), (.12, 1), (1.3, .8), (d, 0)])
    S("jp_run", room(mix(d + .1, (drive(mot, 2), 0, .5), *[(clank(.1, (880, 1175, 988, 1319)[k % 4] * (1 - .004 * k), .02, 4, .7), t, .8) for k, t in enumerate(at)], *[(wood(170 + 30 * (k % 3), .035), t + .02, .7) for k, t in enumerate(at) if k % 2], (grains(1.5, 60, 1500, 6000, .004, None, 1.0) * curve(1.5, [(0, .4), (.4, 1), (1.5, 0)]), .05, .5)), .3, .12), -19)
    S("jp_out", room(mix(1.5, (low2(.4, 190, 58), 0, 1.3), (clank(.5, 430, .13, 5, .9), 0, .9), (bp(noise(.7), 2500, 9000) * exp(.7, .18, .01), .03, .5), (brass(86, 1.3, .5), .16, .9), (brass(93, 1.1, .35), .17, .4)), .35, .2), -17.5)


def low2(s, a, b): return drive(sine(s, b + (a - b) * exp(s, .025)) + .3 * sine(s, 2 * (b + (a - b) * exp(s, .025))), 2.2) * exp(s, s * .22, .001)
def hingey(s): return svf(saw(s, curve(s, [(0, 60), (s, 170)])), curve(s, [(0, 900), (s, 2600)]), 7, "bp") * curve(s, [(0, 0), (.05, .6), (s - .02, 1), (s, 0)]) * 1.5


def build(): street(); rain(); small(); return SFX, LOOPS, SMALL


if __name__ == "__main__":
    o = sys.argv[1] if len(sys.argv) > 1 else HOME; build(); pack(o, "place.mp3", SFX, args=("-q:a", "8")); pack(o, "small.mp3", SMALL); pack(o, "rain.mp3", LOOPS, True, 32000, ("-b:a", "40k"))
