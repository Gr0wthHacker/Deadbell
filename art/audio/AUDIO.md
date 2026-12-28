# Deadbell audio

Everything here is synthesized from code. No samples or outside recordings are used.

| File | What it makes |
| --- | --- |
| `lib.py` | Oscillators, filters, bells, felt piano, bowed strings, reverb, leveling |
| `sfx.py` | 172 one-shot sounds and 16 mono loops |
| `guns.py` | The twelve odd guns: 39 one-shots and 4 loops, one of them the gramophone's own waltz. Kept in `guns.mp3` and `gunloops.mp3`; `build.py --guns` makes only these |
| `foes.py` | The later eight: how each sounds when it is near and when it strikes, 39 one-shots in `foes8.mp3`. `python foes.py` makes only these |
| `bosses.py` | The six late bosses: voices, blows, and one note of each one's own instrument, in `bosses6.mp3`. `python bosses.py` makes only these |
| `ambience.py` | Six place backgrounds and three weathers, 16 seconds each |
| `music.py` | Title, zone (four layers), boss, draft, victory, defeat |
| `build.py` | Renders, levels, packs sprites, encodes MP3, writes `sfx.json` |
| `check.py` | Decodes the shipped files and checks peaks, delay, seams, layer sync, phone-speaker level |
| `look.py`, `lookmusic.py` | Spectrogram sheets in `/tmp` |

Run: `python -m venv v && v/bin/pip install numpy scipy numba matplotlib`, then `v/bin/python build.py` and `v/bin/python check.py`. ffmpeg with libmp3lame is required. A full build takes about two minutes.

## Music

D minor. The motif is D A F G, answered by C A F D. The title states it on cello, the zone layers share it between piano and strings, the music box bell plays it, the Galleria speakers half remember it, and the boss has it in low brass at half speed. The victory sting ends it in D major.

Each late boss has its own instrument over the boss music: post horn, band organ, sonar, plucked strings that repeat the motif a beat late, crossing bells, glass. `src/play/bosssound.ts` holds the six parts as notes and keeps them on the beat of the running track.

Zone layers are 16 bars at 80 bpm (48 s) and the same number of samples long: drone, pulse (Stir 0.35 to 1.2), percussion (1.6 to 2.6), full (3.1 to 4.2).

## Files and loops

`sfx.json` is `{ cal, sfx, amb, music }`. Each entry is `[file, start, duration, loop]` in seconds. Sprite files carry a click at `cal` seconds so the game can measure whether the browser kept the MP3 lead-in. Loops are stored with 0.12 s of their own neighbor on both sides, so the loop points are seamless even when the lead-in differs.

Names that end in `_1`, `_2` and so on are variants. `play("nailer")` picks one and never repeats it back to back. The five `stir_N` sounds are separate names.

## Levels

Effects are leveled by their loudest 0.1 s, from about -33 dB for a soft step to -8 dB for a blast. Music and backgrounds are leveled by average loudness: boss -16.5, title -19, zone layers -20 to -24, backgrounds -28 to -32. Low sounds get added upper harmonics so they carry on a phone speaker.
