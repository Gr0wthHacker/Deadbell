"""The twenty guns up close: the seven old ones made new, what each does in the hands (reload, rack, dry), what each does to whoever it hits, and what welded junk adds to a shot.
Kept in arms20.mp3 and hands20.mp3. Usage: python arms.py [OUT_DIR]. The moments the pieces are played at are in src/play/beats.ts."""
import re, sys
from lib import *
from sfx import room, arc, grains
from guns import clank, sweep, chirp
from foes import bubbles, swell
from pack import pack, HOME

SFX, HAND = {}, {}


def put(name, x, db=-18.0, tail_db=-50, to=None): (SFX if to is None else to)[name] = (fade(trim(presence(x), tail_db), .0015, .03), db)


def low(sec, f0, f1, fall, tau, dirt=2.2):
    """weight a phone can play: a falling tone pushed until it has harmonics of its own"""
    f = f1 + (f0 - f1) * exp(sec, fall); return drive(sine(sec, f, .4) + .35 * sine(sec, f * 2.02) + .2 * sine(sec, f * 3.03), dirt) * exp(sec, tau, .0008)


def snap(sec, a, b, tau, g=1.0): return bp(noise(sec), a, b) * exp(sec, tau, .0004) * 4 * g


def air(sec, top, end, tau, slope=-.3): return svf(shaped(sec, slope), end + (top - end) * exp(sec, tau * .45), .6) * exp(sec, tau, .002)


def shots():
    seed(401)
    for i in range(4):  # nailer: a cough of air, a steel pin, the spring that comes back
        p = (1, 1.05, .96, 1.02)[i]; s = .24
        put(f"nailer_{i+1}", room(mix(s, (low(.09, 420 * p, 190, .012, .02), 0, 1.3), (snap(s, 1500, 6500, .013), 0, .75), (clank(.08, 2150 * p, .012, 4), .004, .5), (sweep(.09, [(0, 5200), (.09, 1700)], [(0, .8), (.09, 0)], 1.1), .012, .8), (clank(.07, 1180 * p, .01, 4), .062, .42)), .16, .14), -19)
    for i in range(3):  # crossbow: gut string and yew, and something thin that leaves
        s = .5; f = (131, 139, 125)[i] * (1 + .6 * exp(s, .016)); tw = sum(sine(s, f * k * (1 + .0006 * k * k)) * exp(s, .11 / k ** .6, .0008) / k ** .55 for k in range(1, 12))
        put(f"crossbow_{i+1}", room(mix(s, (tw, 0, .9), (modes(.25, [(233, 1.2, .04), (418, 1, .03), (690, .7, .02), (1240, .3, .01)]), 0, 1.2), (snap(.06, 600, 3000, .008), 0, .9), (sweep(.34, [(0, 2600), (.1, 3900), (.34, 1900)], [(0, 0), (.03, .6), (.34, 0)], 3.2), .02, .8)), .3, .16), -19.5)
    for i in range(4):  # repeater: dry and brassy, a crack with a chest behind it. The case lands a little later
        s = .62; p = (1, .97, 1.03, .985)[i]; tt = .2 + .03 * i
        put(f"repeater_{i+1}", room(drive(mix(s, (hp(noise(.006), 3500), 0, 3), (snap(.2, 950, 3600, .03), 0, 2.0), (snap(.2, 420, 1300, .038), 0, 2.2), (low(.22, 420 * p, 128, .016, .05), 0, 1.0), (air(.5, 7000, 700, .1, -.2), .002, 1.5)), 1.7) + mix(s, (clank(.16, 3350 * p, .04, 4, .8), tt, .05), (clank(.12, 3600 * p, .03, 3, .8), tt + .085, .03)), .5, .3), -14)
    for i in range(3):  # scattergun: two barrels wide, a slam and a long rolling breath
        s = .95; p = (1, .95, 1.04)[i]
        put(f"scattergun_{i+1}", room(drive(mix(s, (hp(noise(.01), 2600), 0, 3), (snap(.3, 450, 3200, .05), 0, 2.8), (low(.5, 290 * p, 72, .026, .11, 3.6), 0, 1.6), (low(.3, 250 * p, 80, .02, .06, 3), .021, .8), (air(.9, 5200, 420, .21, -.3), .002, 2.6), (modes(.4, [(296 * p, .5, .09), (611 * p, .35, .06), (1034, .2, .04)]), .004, .6)), 2.1), .8, .4), -11)
    for i in range(3):  # arc rod: it draws breath, snaps, and goes on spitting
        s = .55; f = curve(s, [(0, 300), (.02, 2600), (.05, 900), (s, 180)]) * (1, 1.08, .94)[i]
        put(f"arcrod_{i+1}", room(mix(s, (saw(s, f) * exp(s, .05) * .7, 0, 1), (arc(s, .085, 40), .008, .85), (drive(saw(s, 100 * (1 + .1 * np.sign(sine(s, 47)))), 3) * exp(s, .1) * .35, .01, 1), (low(.12, 260, 90, .02, .03), .006, .9), (hp(noise(.01), 5000) * 4, .012, 1)), .3, .22), -16)
    for i in range(2):  # sawcaster: the arm lets go and a blade goes off singing
        s = .8; w = 1 + .7 * sine(s, 31 + 5 * i); d = modes(s, [(f * (1, 1.04)[i], .4, t) for f, t in ((870, .24), (1390, .26), (2230, .2), (3580, .14), (5170, .08))]) * w
        put(f"sawcaster_{i+1}", room(mix(s, (clank(.2, 540, .035, 5), 0, 1), (low(.12, 300, 120, .015, .03), 0, 1.1), (snap(.05, 900, 5000, .008), 0, .7), (d, .012, .8), (sweep(.5, [(0, 1500), (.5, 3300)], [(0, 0), (.08, .6), (.5, 0)], 4), .02, .7)), .35, .2), -17)
    for i in range(2):  # thumper: a drainpipe with a charge in it. Thoonk
        s = .7; f = (1, .94)[i]
        put(f"thumper_{i+1}", room(drive(mix(s, (sine(s, 118 * f * (1 + 1.1 * exp(s, .03))) * exp(s, .11, .002), 0, 1.6), (sum(sine(s, 205 * f * k * (1 + .25 * exp(s, .03))) * exp(s, .09 / k, .002) / k for k in (1, 2, 3, 4)), 0, 1), (lp(noise(.3), 1300) * exp(.3, .03, .002), 0, 3), (clank(.2, 690, .03, 4), .05, .3), (sweep(.45, [(0, 900), (.45, 260)], [(0, 0), (.05, .8), (.45, 0)], 1.5), .02, 1.2)), 1.7), .5, .28), -13.5)
    put("burner_on", room(mix(.7, (clank(.08, 1500, .012, 4), 0, .7), (clank(.08, 1620, .012, 4), .05, .7), (svf(shaped(.6, -.4), curve(.6, [(0, 300), (.08, 3600), (.6, 900)]), .7) * swell(.6, .05, .4), .07, 2.4), (low(.3, 190, 70, .05, .09), .08, 1)), .4, .2), -17)
    put("burner_off", room(mix(.6, (svf(shaped(.5, -.4), curve(.5, [(0, 2600), (.5, 260)]), .7) * exp(.5, .1, .004), 0, 2.4), (sweep(.35, [(0, 4600), (.35, 6400)], [(0, .5), (.35, 0)], 5), .06, .5), (clank(.06, 1350, .012, 3), .2, .3)), .3, .18), -23)


# what each is made of, so that all of it sounds like one thing: pitch of its metal or wood, how long that rings, what loose stuff is in it
MADE = dict(nailer=(1450, .014, "air"), crossbow=(430, .022, "wood"), repeater=(1020, .03, "brass"), scattergun=(610, .03, "iron"), burner=(760, .035, "gas"), arcrod=(1950, .02, "volt"), sawcaster=(1190, .06, "disc"), thumper=(330, .04, "pipe"), whip=(1720, .02, "chain"), tramdoor=(236, .05, "slab"),
            icebox=(2650, .022, "ice"), wiregun=(840, .05, "wire"), treadle=(1120, .016, "iron"), harpoon=(520, .045, "rope"), hose=(705, .05, "water"), gramophone=(345, .03, "needle"), kegler=(196, .05, "ball"), tarpot=(455, .045, "tar"), flock=(2350, .02, "toy"), spiker=(560, .07, "rail"))


def knock(f, d, kind, g=1.0):
    """one part meets another"""
    s = max(.09, d * 5); wood = kind in ("wood", "needle", "slab", "ball"); y = (modes(s, [(f, 1.1, d), (f * 1.83, .8, d * .7), (f * 3.1, .4, d * .4), (f * 5.2, .2, d * .25)]) if wood else clank(s, f, d, 5)) + bp(noise(s), 900 if wood else 1500, 4200 if wood else 7500) * exp(s, .004) * (1.1 if wood else 1.5) + low(s, f * .5 + 90, f * .22 + 70, .01, .016) * .7; return y * g


def loose(kind, sec):
    """what trickles, hisses or rattles in this one"""
    if kind == "air": return sweep(sec, [(0, 6200), (sec, 2600)], [(0, .9), (sec, 0)], 1.2)
    if kind == "gas": return sweep(sec, [(0, 3200), (sec, 5200)], [(0, 0), (.03, .8), (sec, 0)], 2.6)
    if kind == "volt": return arc(sec, sec * .35, 12) * .5
    if kind == "chain": return sum(place(np.zeros(N(sec)), clank(.06, RNG.uniform(1500, 2900), .012, 3), RNG.uniform(0, max(.01, sec - .07)), .5) for _ in range(7))
    if kind == "ice": return grains(sec, 26, 2600, 7000, .012) if sec > .1 else hp(noise(sec), 4000) * exp(sec, .02)
    if kind == "water": return bubbles(sec, 7, 260, 900) * .7 + bp(noise(sec), 900, 4200) * swell(sec, .03, .1) * .5
    if kind == "tar": return bubbles(sec, 5, 90, 260) * 1.2 + lp(noise(sec), 600) * swell(sec, .04, .1) * .8
    if kind in ("rope", "wire"): return svf(saw(sec, curve(sec, [(0, 62), (sec, 98)])), 1500 if kind == "rope" else 2900, 7, "bp") * swell(sec, .03, .06) * .7
    if kind == "needle": return bp(noise(sec), 1500, 4200) * swell(sec, .03, .08) * (.5 + .5 * np.abs(sine(sec, 23))) * .7
    if kind == "disc": return modes(sec, [(1190, .3, .1), (1910, .3, .08), (3050, .2, .06)])
    if kind == "toy": return chirp(min(sec, .09), 2500, 3300, 50) * .5
    if kind == "ball": return lp(noise(sec), 480) * swell(sec, .03, .08) * (1 + .7 * sine(sec, 19)) * 1.4
    return sweep(sec, [(0, 1700), (sec, 3100)], [(0, 0), (sec * .3, .5), (sec, 0)], 1.8)


def hands():
    seed(431); src = open(re.sub(r"art/audio/.*$", "src/play/beats.ts", __import__("os").path.abspath(__file__))).read()
    for w, (f, d, k) in MADE.items():
        line = re.search(rf"^  {w}: .*$", src, re.M).group(0); used = sorted(set(re.findall(r'\], "|\[[\d.]+, "(\w+)"\]', line)) - {""})
        for q in used:
            L = loose(k, .16); L = np.atleast_1d(L)
            if q == "out": y = mix(.34, (knock(f * 1.12, d, k), 0, .8), (L[::-1] if k not in ("water", "tar", "volt", "air", "gas") else L, .03, .7), (sweep(.13, [(0, 2600), (.13, 900)], [(0, .5), (.13, 0)], 1.6), .02, .6))
            elif q == "in": y = mix(.34, (sweep(.1, [(0, 900), (.1, 2700)], [(0, 0), (.09, .6), (.1, 0)], 1.6), 0, .7), (knock(f * .72, d * 1.25, k), .085, 1.15), (L, .1, .45))
            elif q == "close": y = mix(.32, (knock(f * 1.3, d * .8, k), 0, .7), (knock(f * .94, d * 1.2, k), .036, 1.15), (clank(.06, max(900, f * 2.4), .008, 3), .04, .4))
            elif q == "crank": y = mix(.36, *[(knock(f * (1.05 + .05 * j), d * .5, k), j * .046 * (1 - .05 * j), .55 + .08 * j) for j in range(5)], (loose("rope" if k in ("wood", "rope", "wire") else "iron", .22), .01, .7))
            elif q == "wind": y = mix(.4, *[(clank(.05, max(1100, f) * (1 + .035 * j), .007, 4), j * .036, .5 + .05 * j) for j in range(8)], (sweep(.3, [(0, 500), (.3, 1100)], [(0, 0), (.2, .5), (.3, 0)], 5), 0, .8))
            else: y = mix(.8, (grains(.6, 60, 2400, 7200, .014) if k == "ice" else bubbles(.6, 22, 110, 420), .03, 1.1), (knock(f, d, k), 0, .5), (lp(noise(.6), 900 if k == "tar" else 3800) * swell(.6, .1, .3), .03, .8))
            put(f"rl_{w}_{q}", room(y, .14, .1), -22.5, to=HAND)
        if re.search(r"rack:", line):
            put(f"rk_{w}", room(mix(.36, (knock(f * 1.2, d * .7, k), 0, .75), (sweep(.09, [(0, 1500), (.09, 2900)], [(0, 0), (.05, .7), (.09, 0)], 1.8), .02, .7), (knock(f * .88, d, k), .092, 1.1), (np.atleast_1d(loose(k, .12)), .05, .4)), .16, .12), -21.5, to=HAND)
        # nothing left: the trigger, and what this one does instead of going off
        put(f"dr_{w}", mix(.2, (knock(max(700, f * 1.7), .008, k), 0, .9), (np.atleast_1d(loose(k, .1)) * .5, .02, .8), (knock(max(520, f * 1.25), .007, k), .055, .5)), -23, to=HAND)


def flesh(g=1.0, f=150, tau=.03): return low(.18, f * 1.8, f, .014, tau) * g + lp(noise(.18), 1500) * exp(.18, .018) * 2.2 * g + bp(noise(.18), 500, 1900) * exp(.18, .012) * 1.2


def hits():
    seed(461)
    for i in range(2):
        j = (1, 1.07)[i]
        H = dict(
            nailer=mix(.2, (flesh(.35, 260, .01), 0, 1), (clank(.09, 2900 * j, .016, 4), 0, 1.1), (sweep(.06, [(0, 6500), (.06, 3000)], [(0, 1), (.06, 0)], 1.2), .004, .8)),
            crossbow=mix(.3, (flesh(.5, 170), 0, 1), (modes(.2, [(265 * j, 1, .05), (520, 1, .04), (1130, .6, .022)]), .004, 1.4), (svf(saw(.2, 96), 1500, 9, "bp") * exp(.2, .05), .01, .8)),
            repeater=mix(.24, (flesh(.8, 165), 0, 1), (snap(.12, 700, 2600, .02), 0, 1.5), (lp(noise(.12), 1100) * exp(.12, .03), .02, 1.6)),
            scattergun=mix(.3, (flesh(1.1, 120), 0, 1), *[(lp(noise(.03), 2600) * exp(.03, .006), .01 + .012 * q + RNG.uniform(0, .01), 3.4) for q in range(11)]),
            burner=mix(.34, (bp(noise(.3), 2300, 8000) * exp(.3, .06, .006) * (.4 + .6 * loop_lfo(.3, (7, 13, 19))), 0, 2.2), (low(.1, 150, 90, .02, .03), 0, .5)),
            arcrod=mix(.26, (arc(.24, .04, 18), 0, .9), (drive(saw(.2, 100 * j), 3) * exp(.2, .04) * .5, 0, 1), (flesh(.4, 190, .015), 0, 1)),
            sawcaster=mix(.32, (svf(saw(.24, curve(.24, [(0, 240 * j), (.24, 150)])) + noise(.24), 2300, 1.6, "bp") * swell(.24, .01, .12) * (.4 + .6 * np.abs(sine(.24, 58))), 0, 2), (flesh(.7), .01, 1)),
            whip=mix(.26, (snap(.08, 900, 5200, .01), 0, 1.2), (flesh(.6, 200, .02), .003, 1), *[(clank(.05, RNG.uniform(1700, 2900), .01, 3), .02 + .022 * k, .34) for k in range(4)]),
            tramdoor=mix(.4, (modes(.35, [(118 * j, 1.6, .07), (226, 1.2, .055), (388, .9, .04), (742, .5, .025)]), 0, 1.4), (flesh(.9, 110, .045), .004, 1), (clank(.2, 1900, .03, 3), .03, .14)),
            icebox=mix(.2, *[(modes(.07, [(RNG.uniform(3000, 6200) * j, 1, .01), (RNG.uniform(5500, 8200), .5, .006)]), RNG.uniform(0, .07), .8) for _ in range(5)], (bp(noise(.1), 3000, 8000) * exp(.1, .02), 0, .8)),
            wiregun=mix(.4, (sum(sine(.36, 392 * j * k * (1 + .05 * exp(.36, .02))) * exp(.36, .07 / k ** .5) / k ** .8 for k in range(1, 8)), 0, .8), (snap(.05, 1500, 6000, .006), 0, .9), (flesh(.5), .006, 1)),
            treadle=mix(.16, (clank(.05, 1500 * j, .009, 4), 0, 1), (clank(.05, 1130 * j, .009, 4), .05, 1), (flesh(.25, 260, .008), .05, .8)),
            harpoon=mix(.42, (flesh(1.2, 118, .05), 0, 1), (bp(noise(.3), 300, 1300) * swell(.3, .03, .2) * (.5 + .5 * sine(.3, 24)), .04, 1.7), (clank(.2, 610 * j, .04, 4), 0, .35)),
            hose=mix(.26, (bp(noise(.24), 500, 3400) * exp(.24, .045, .004), 0, 2.4), (bubbles(.2, 6, 300, 900), .03, .6), (low(.1, 170, 110, .02, .025), 0, .5)),
            gramophone=mix(.24, (sum(sine(.2, 147 * j * k) / k for k in range(1, 9)) * exp(.2, .07, .012) * (.35 + .65 * np.abs(sine(.2, 21))), 0, .7), (svf(saw(.2, 294 * j), 1300, 5, "bp") * exp(.2, .07, .012), 0, 2)),
            kegler=mix(.36, (modes(.3, [(196 * j, 1.3, .05), (520, 1.4, .05), (985, 1.1, .035), (1720, .5, .02)]), 0, 1.4), (flesh(.7, 105, .04), .003, 1), (modes(.2, [(760 * j, 1, .03), (1840, .5, .014)]), .07, .8)),
            tarpot=mix(.34, (lp(noise(.3), 900) * exp(.3, .05, .004), 0, 3), (bubbles(.26, 8, 80, 260), .02, 1.1), (sine(.1, curve(.1, [(0, 95), (.1, 260)])) * exp(.1, .04), .06, 1)),
            thumper=mix(.36, (low(.3, 210 * j, 62, .03, .08, 3), 0, 1.6), (lp(noise(.3), 700) * exp(.3, .05), 0, 2.4)),
            flock=mix(.18, (clank(.05, 2900 * j, .008, 3), 0, .7), (clank(.05, 3300 * j, .008, 3), .028, .5), (chirp(.07, 2700, 3700, 60), .05, .3), (flesh(.3, 300, .008), 0, 1)),
            spiker=mix(.5, (low(.45, 190 * j, 48, .03, .11, 3), 0, 1.8), (snap(.2, 700, 2800, .03), 0, 1.3), (clank(.4, 560 * j, .1, 5), .004, .5), (grains(.3, 22, 700, 2600, .012), .03, .6)))
        for w, y in H.items(): put(f"hit_{w}_{i+1}", room(y, .16, .1), {"burner": -27, "icebox": -26, "hose": -26, "gramophone": -25, "treadle": -24, "nailer": -23.5, "flock": -24, "spiker": -15, "tramdoor": -17, "kegler": -17, "harpoon": -18, "scattergun": -18.5}.get(w, -20.5))


def junk():
    """on top of a shot, each a word long"""
    seed(487); A = 440; hz = lambda m: 440 * 2 ** ((m - 69) / 12); tw = lambda f, s, t, n=8: sum(sine(s, f * k * (1 + .001 * k * k)) * exp(s, t / k ** .6, .001) / k ** .8 for k in range(1, n))
    J = dict(
        saw=(svf(saw(.26, 118) + .4 * noise(.26), 2700, 2.4, "bp") * swell(.26, .02, .12) * (.45 + .55 * np.abs(sine(.26, 44))) * 2 + modes(.26, [(1490, .2, .08), (2360, .2, .06)])),
        battery=mix(.26, (arc(.22, .05, 14), .01, .8), (drive(saw(.18, 120), 4) * exp(.18, .05) * .4, 0, 1)),
        petrol=svf(shaped(.4, -.4), curve(.4, [(0, 500), (.05, 3000), (.4, 700)]), .8) * swell(.4, .03, .3) * 2.4,
        spring=sine(.4, 210 * (1 + .5 * np.abs(sine(.4, 9)) * exp(.4, .12))) * exp(.4, .1, .002) + tw(330, .4, .07) * (1 + .5 * sine(.4, 24)) * .6,
        magnet=sum(sine(.4, f * (1 + .012 * sine(.4, 13))) * swell(.4, .12, .2) * g for f, g in ((98, 1), (196, .8), (392, .5), (588, .3))),
        frost=mix(.34, (bp(noise(.3), 3600, 8600) * exp(.3, .07, .008), 0, 2), *[(modes(.06, [(RNG.uniform(3600, 7000), 1, .009)]), RNG.uniform(.02, .2), .5) for _ in range(9)]),
        nails=mix(.24, *[(clank(.05, RNG.uniform(2700, 4300), .008, 3), RNG.uniform(0, .13), .5) for _ in range(9)]),
        fireworks=mix(.5, (sweep(.3, [(0, 1700), (.3, 5200)], [(0, 0), (.25, .7), (.3, 0)], 12), 0, 1), (snap(.05, 1500, 6500, .008), .3, 1.2), *[(snap(.03, 2500, 8000, .003), .33 + .02 * k, .5) for k in range(6)]),
        pillow=lp(noise(.3), 520) * exp(.3, .06, .012) * 3,
        dice=mix(.26, *[(modes(.05, [(RNG.uniform(1300, 2100), 1, .008), (3900, .4, .004)]), t, .8) for t in (0, .045, .08, .15, .185)]),
        mirror=bell(.5, hz(86), .2, 1.1, .2) + mix(.5, (bell(.4, hz(86) * 1.012, .16, 1.1, .1), .06, .7)),
        anvil=bell(.8, 466, .5, 1.3, .9, .002) * .7 + mix(.8, (low(.3, 160, 70, .02, .06), 0, 1.3)),
        glue=mix(.34, (bubbles(.3, 5, 120, 340), 0, 1.2), (svf(noise(.2), curve(.2, [(0, 500), (.2, 1900)]), 5, "bp") * swell(.2, .1, .03), .1, 1)),
        soap=sine(.24, curve(.24, [(0, 900), (.1, 1750), (.24, 1250)])) * swell(.24, .03, .1) * .7 + bubbles(.24, 5, 900, 2100) * .6,
        scope=clank(.16, 2450, .02, 4) * .6 + mix(.16, (clank(.1, 3050, .02, 3), .05, .5)),
        piggy=mix(.34, *[(bell(.2, f, .09, 1.2, .2), t, .6) for f, t in ((2350, 0), (2790, .05), (3140, .11), (2510, .17))]),
        chain=mix(.36, *[(clank(.06, RNG.uniform(1300, 2300), .014, 4), .024 * k + RNG.uniform(0, .008), .6) for k in range(11)]),
        paint=mix(.34, (lp(noise(.25), 1700) * exp(.25, .035, .003), 0, 2.6), (clank(.1, 1350, .02, 4), 0, .4), (bubbles(.2, 5, 300, 800), .06, .7)),
        balloon=sine(.3, curve(.3, [(0, 520), (.16, 830), (.3, 700)]) * (1 + .03 * sine(.3, 41))) * swell(.3, .04, .1) * .7 + svf(noise(.3), 1300, 9, "bp") * swell(.3, .05, .1) * .5,
        flywheel=sum(sine(.4, curve(.4, [(0, 180), (.4, 330)]) * k) / k for k in (1, 2, 3, 5)) * swell(.4, .1, .2) * (.6 + .4 * sine(.4, 32)),
        boomerang=sweep(.46, [(0, 700), (.23, 1900), (.46, 700)], [(0, 0), (.1, 1), (.46, 0)], 2.4) * (.3 + .7 * np.abs(sine(.46, 8.5))) * 2,
        fangs=mix(.24, (clank(.05, 1900, .006, 3), 0, .8), (clank(.05, 2050, .006, 3), .06, .8), (sweep(.12, [(0, 700), (.12, 1500)], [(0, 0), (.1, .6), (.12, 0)], 4), .1, 1)),
        honey=sine(.4, curve(.4, [(0, 236), (.4, 262)]) * (1 + .02 * sine(.4, 27))) * swell(.4, .1, .2) + svf(saw(.4, 236), 900, 4, "bp") * swell(.4, .1, .2) * .6,
        ivy=mix(.36, *[(bp(noise(.03), 1400, 5200) * exp(.03, .005), .3 * (k / 12) ** .8, 1.4 * (.5 + k / 20)) for k in range(12)], (svf(saw(.3, 74), 1900, 9, "bp") * swell(.3, .1, .1), .02, .7)),
        foghorn=lp(sum(saw(.55, f) for f in (87.3, 131, 174.6)), 900) * swell(.55, .05, .2) * .8,
        domino=mix(.4, *[(modes(.05, [(1180 + 45 * k, 1, .009), (2700, .5, .005)]), .032 * k * (1 - .02 * k), .8 - .04 * k) for k in range(10)]),
        disco=mix(.5, *[(bell(.3, hz(m), .14, 1.2, .1), .038 * k, .55) for k, m in enumerate((86, 91, 93, 98, 93, 98))]),
        candle=mix(.7, (sine(.6, 587 * (1 + .012 * sine(.6, 5.5))) * swell(.6, .2, .3), 0, .6), (sine(.6, 698 * (1 + .012 * sine(.6, 5.1))) * swell(.6, .3, .25), .04, .4), (bp(noise(.6), 900, 2600) * swell(.6, .25, .3), 0, .5)),
        vane=mix(.6, (arc(.4, .09, 26), .06, .8), (low(.5, 130, 44, .08, .16), .05, 1.2), (svf(saw(.2, 640), 2100, 9, "bp") * swell(.2, .05, .1), 0, .5)),
        clock=mix(.4, (clank(.06, 1650, .012, 4), 0, 1), (clank(.06, 1250, .012, 4), .13, .8), (bell(.2, hz(93), .08, 1.2, .4), .2, .4), (bell(.2, hz(93), .08, 1.2, .4), .245, .4)))
    for k, y in J.items(): put(f"wl_{k}", room(y, .2, .14), -21 if k in ("anvil", "foghorn", "fireworks", "vane") else -23)


def build(): shots(); hits(); junk(); hands(); return SFX, HAND


if __name__ == "__main__":
    o = sys.argv[1] if len(sys.argv) > 1 else HOME; build(); pack(o, "arms20.mp3", SFX); pack(o, "hands20.mp3", HAND, args=("-q:a", "8"))
