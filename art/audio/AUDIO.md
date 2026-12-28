# Deadbell audio

Everything here is synthesized from code. No samples or outside recordings are used.

| File | What it makes |
| --- | --- |
| `lib.py` | Oscillators, filters, bells, felt piano, bowed strings, reverb, leveling |
| `arms.py` | The twenty guns up close: the seven old ones, what each does to whoever it hits (`hit_`), welded junk (`wl_`), and in the hands: reload steps (`rl_gun_step`), the action worked by hand (`rk_`), the trigger on nothing (`dr_`). `arms20.mp3`, `hands20.mp3` |
| `guns.py` | The twelve odd guns and their loops. `guns.mp3`, `gunloops.mp3` |
| `kinds.py` | Everyone who walks: a murmur (`id_`), noticing you (`al_`), the breath before a blow (`wu_`, exactly as long as `wind` in `core/data.ts`), and many at once as one crowd. `kinds.mp3`, `crowd.mp3` |
| `foes.py`, `bosses.py` | What the later eight and the six late bosses do. `foes8.mp3`, `bosses6.mp3` |
| `place.py` | One-shots of the street (`sp_`), rain on tin, glass and in the gutter, finds by worth (`pk_`), the bench (`bn_`), menus (`ui`), warnings (`wn_`). `place.mp3`, `rain.mp3`, `small.mp3` |
| `ambience.py` | Six place backgrounds and three weathers, 16 seconds each, with nothing in them that would give the loop away |
| `sfx.py` | Everything else: steps, blasts, bells, doors, trams. `sfx1.mp3`, `sfx2.mp3`, `loops.mp3` |
| `music.py`, `areas.py` | The score |
| `pack.py`, `build.py` | Level, pack sprites, encode MP3, write `sfx.json` under a lock. `build.py [part ...]` makes only the parts named |
| `check.py` | Decodes the shipped files: clipping, delay, seams, sounds too weak for a phone |
| `apart.py` | How far apart the sounds of a family are, with sheets |
| `hear.py` | Renders a scene of the street that `tools/scene.ts` wrote down, through the whole mixer, and measures it |
| `mix.py` | Four minutes of the score on paper |

Run: a venv with numpy, scipy, numba and matplotlib, ffmpeg with libmp3lame, then `python build.py arms place` and `python check.py`.

## The mixer

`src/audio/audio.ts` has the drawing at its top. Four buses: music with ambience, effects with their echo, menus, and warnings. A warning goes past everything and pulls the rest down 4.4 dB for up to 0.45 s. The small ones (Drifter, Skitter, Moth) are warnings too but pull nothing down, or a crowd would pump. Badly hurt: music goes dull at 750 Hz, the street at 2.6 kHz, warnings and the heartbeat stay clear. At the end a gentle compressor and a ceiling that bends, so nothing leaves above -0.4 dB. "Reduce loud sounds" sets the compressor low and hard.

At most 26 one-shots sound at once, and the loops beside them (up to about 8). Each kind has its own limit, the nearest first. When all are in use the least important gives way, and a warning counts four times as much. A crowd is one bed of breath, not many voices; a single voice still speaks now and then.

## Space

`src/audio/space.ts` makes two echoes from numbers when a street starts: that area's street and a room of the same place. A sound taps them at one of six levels, so an echo costs no node. Each rule in `audio.ts` says how much of a sound rings on: bells 0.5 to 0.7, blasts 0.6, guns 0.2 to 0.34, steps 0.045, menus nothing. Far things get quieter, lose their treble and grow wetter. Behind a wall (`sim.los`) a sound loses 3 dB and everything above 1.25 kHz. Phones with four cores or fewer get a street echo cut at 1.2 s.

## Where sounds are chosen

`src/play/sound.ts` takes the events of the street and hands them on: `gunsound.ts` (guns, by `beats.ts`), `foesound.ts` (the Hushed and the crowd), `streetsound.ts` (the place and the rain), `tollsound.ts` (big moves), `latesound.ts`, `bosssound.ts`. `soundmarks.ts` shows what matters and comes from out of sight; which events those are is in `HEARD`. `src/ui/menusound.ts` answers presses.

`tests/audiofx.test.ts` reads every `emit` in `src/core`. An event that makes no sound must be on the list there.

## Making a new sound

Low sounds need something between 200 and 900 Hz or a phone plays nothing: `presence()` adds it, `check.py` complains when more than 9 dB are lost under 300 Hz. A breath before a blow must rise and end where the blow lands. Notes are of D minor without its sixth. After a change run `python apart.py` (under 5 dB from its neighbor means two sounds will be mixed up) and:

    npx vite-node tools/scene.ts fight /tmp/mix && python art/audio/hear.py /tmp/mix --who

## Music

D minor. The motif is D A F G, answered by C A F D. The title states it on cello, the zone layers share it between piano and strings, the live players bend it six ways, every bell walks it, and the boss has it in low brass at half speed.

`src/audio/score.ts` plays it. One song runs at a time and has one clock; all its layers start on one sample. Songs: `title` (home), `depot` (every other screen), `zone`, `boss`, each with its chords written out in `SONGS`, the same chords as in `music.py` and `areas.py`. Change them in both.

**Danger.** Who is close and hunting counts most, then Stir, a little more when badly hurt, less indoors, nothing while the player creeps. It rises in half a second and falls in three. The `Conductor` turns it into five levels: breath, calm, uneasy, chase, horde. Up on the next beat; down only on a bar line, only below a lower mark, and not within two bars. `MIX` says how loud each layer is at each level. Every four bars the band is set out another way (`TURNS`).

**Layers.** A zone has four: the shared drone, the area's own color, the area's own drums, the shared full band. Colors are 16 bars at 80 bpm, 48 s. Drums of the five later areas are 8 bars, 24 s, and go round twice.

| Area | Color | Who plays live |
| --- | --- | --- |
| Old Town | plucked low strings, 3+3+2 | piano, music box |
| The Rows | gut guitar in three, squeezebox | reed, guitar |
| Container Port | half time, bowed plate, stabs that echo | far horn, vibraphone |
| Switchyard | muted sixteenths, a wire that repeats itself | hammered dulcimer |
| Pinewood | heartbeat, thumb piano in three | wooden whistle, guitar |
| The Galleria | a fast waltz on worn tape | vibraphone, music box |

**Live players.** Single notes in `notes.mp3`, played from cells in `AREAS`. A cell is eight beats of motif; notes on a beat move to the chord, the rest to its scale. Which cell, how late, which note is left out and whether anyone answers is chance.

**Handing over.** Street to boss on the next beat, boss to street on the next bar, into a street within two beats, to an ending on the next beat. A card or a pause does not stop the music, it goes behind a door (a low filter) and one piano stays. A beaten crowd gets one warm chord and about nine seconds of room.

**Answers.** `app.sound("answer:line")`, `best`, `join`, `lord`, and the two endings: steps up the ladder of whatever chord is playing.

**Bosses.** `boss_more` (voices, a bell figure, kettledrums) comes in with the second phase and is full in the third. Bosses without phases count thirds of their health. Each of the ten has its own instrument over it, written as notes in `src/play/bosssound.ts`; from the second phase it is doubled an octave up.

**Bells.** `src/audio/bells.ts` casts ten from numbers when the game first sounds: hum, prime, tierce, quint, nominal, twelfth and up, each partial a pair a hair apart. The tierce is a tone of its own, minor or major to fit the key. Every bell the game asks for by its old sample name is rung here, on a tone of the chord. A bell lying in the street rings on the beat for as long as it draws the dead, the band leans back for it, and the area's player answers with its last notes. The samples are still there for browsers that can't make a buffer. `inKey(i)` gives anyone else five rising notes that fit the moment.

At most 13 live notes, 9 bells and 4 to 8 layers sound at once.

To check: `SCORE_DUMP=/tmp/score/dump npx vitest run tests/score.test.ts`, then `python mix.py`. It writes sheets, and an MP3 of a four-minute stop in every area, to /tmp/score.

## Files and loops

`sfx.json` is `{ cal, sfx, amb, music }`. Each entry is `[file, start, duration, loop]` in seconds. Sprite files carry a click at `cal` seconds so the game can measure whether the browser kept the MP3 lead-in. Loops are stored with 0.12 s of their own neighbor on both sides, so the loop points are seamless even when the lead-in differs.

Names that end in `_1`, `_2` and so on are variants. `play("nailer")` picks one and never repeats it back to back. The five `stir_N` sounds are separate names.

## Levels

Effects are leveled by their loudest 0.1 s, from about -33 dB for a soft step to -8 dB for a blast. Music and backgrounds are leveled by average loudness: boss -16.5, title -19, zone layers and area colors -20 to -24, depot -22, backgrounds -28 to -32. Low sounds get added upper harmonics so they carry on a phone speaker.
