# Tonight's play-along games (part of the daily run)

**Chika, 2026-12-31: "I like all these, lets follow this game base format from now on."** Play-along games are the main format:
the viewer plays with their own body or eyes while the video runs (modelled on reels Chika shared: move to the beat, dodge with
your real head, follow the cup, spot the difference). Body games earn shares, tracking games earn comments. Most of a night's
videos are play-along games (`play_per_night` in `config.toml`); the rest are pause games (`prompts/pausegame.md`).

## What never changes
- The pixel low-poly look, our own character and wording, and the safe zone, as in `prompts/pausegame.md`.
- The store bar: on screen for the whole game, but **small, centred and low** (Chika, 2026-12-31: "center this and move it down a
  little. dont make it TOO prominent"). `playalong.py` draws it; don't restyle it. The video ends on the big download card.
- The instruction is on screen from the first frame. No intro, no logo, no narrator. 18-33 seconds. Difficulty rises.
- The end card asks one question ("which level got you?", "how far did you get?", "did you get it?"). Never "comment ...".
- App facts from `references/unsnooze-app.md`; no invented numbers ("99% fail").

## Steps
1. `python3 -m vdos anim-status` -> `tonight`: a `subject` starting with `play_` is one of these games (the part after `play_`).
   Videos scheduled ahead for today already fill some slots, so `make_tonight` can be lower than usual, even 0.
2. Read the earlier specs of the same game (`grep -l '"game": "<game>"' work/anim/*/spec.json`). Tonight's must play differently:
   new patterns, song, wall order, seed or differences, never a copy with another colour.
3. Write `work/anim/<id>/spec.json` (`id` = `A<yyyymmdd>-<n>`, numbered like the pause games). Leave `look` out: a new character
   and room are picked and saved.
4. `python3 anim/playalong.py work/anim/<id>/spec.json --snap 1,8,16` and Read `<id>.snaps.jpg`; then build it without `--snap`
   (1-2 minutes) and Read `<id>.sheet.jpg`. Title readable, nothing important under the apps' buttons, notes / walls / phones
   clearly visible against the room, the store bar on every game frame, the download card last.
5. `python3 -m vdos anim-add work/anim/<id>/<id>.mp4 --title "<the on-screen instruction>" --summary "<2 sentences>" --concept <slug> --voice none`

## The games (every spec: `id`, `game`, `end` = the end-card question)
- **`drums`** tap along with two fingers. `bpm` (90-118), `levels`: 4 of `["NAME", [bar, bar, bar]]`, a bar = 16 characters
  (sixteenth notes): `L`, `R`, `B` (both) or `.`. Level 1 has 4 hits a bar, level 4 up to 10. At most 4 sixteenths in a row
  without a gap before level 4, and always alternate hands in fast runs. Write your own patterns, never a known song's beat.
- **`piano`** four fingers, a tune that speeds up. `song`: `frere_jacques`, `ode_to_joy`, `twinkle`, `mary`, `jingle_bells`
  (December only), all public domain. `runs`: `["NAME", bpm, "a"|"b"|"all"]`, e.g. 108 / 132 / 172. Add a tune to `SONGS` in
  `playalong.py` when these repeat: it must be public domain (written before 1900) and 32 beats long. Never a modern song.
- **`dodge`** lean and duck through walls of SNOOZE buttons. `levels`: 4 of `[name, seconds per wall, "LRD...", moves 0|1]`; the
  first name is empty (the arrows show there). 1.35 s down to 0.5 s; 24-32 walls. Add `"crf": 25` (the file is big otherwise).
- **`shuffle`** which phone has the alarm. `alarm` (start slot 0-2), `seed`, `speeds`: 3 of `[swaps, seconds per swap]`, .65 down
  to .25. The builder prints the answer; vary where it ends up. Never put the answer in the description.
- **`spot`** find the differences. `seconds` (9-13), `diffs`: 4 or 5 of `lamp`, `plant`, `mug`, `poster`, `books`, `curtain`,
  `quilt`, `clock` (not `clock` together with `lamp` or `mug`: their circles overlap).
- **A new game** is welcome about once a week: a function in `playalong.py` + a `GAMES` entry + a shot in
  `anim/lowpoly/index.html`, and `"play_<game>"` in `subjects` in `config.toml`. It must be something the viewer does with their own
  body or eyes, with levels.

## Posting notes
- YouTube title = the on-screen instruction ("dodge SNOOZE with your real head").
- Descriptions follow the slot's `description_style` and emoji count (`prompts/voice.md`), about playing it: where it got you, who
  you'd send it to. No spoilers, no comment asks.
