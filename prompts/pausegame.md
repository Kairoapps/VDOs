# Tonight's pause games (part of the daily run)

**Since 2026-12-31 play-along games lead (`prompts/playalong.md`); `vdos anim-status` still assigns one pause game on a full night.**
**Chika, 2026-12-29: "I like these ... from now on the videos should be like this."** A *pause game*: a 6-8
second loop the viewer tries to pause on the right frame, modelled on two FixSleep shorts she shared (50K and 13K views against
~2K for our narrated stories: "pause it before he hits snooze", "how many tries did it take you?"). No narration, no music, no
story beats. The narrated story videos (`prompts/animation.md`, `anim/build.py`) are retired; don't make them.

One brand-new video per posting slot every night, never a repeat (Chika, 2026-12-31: 3 posts a day, "focusing mainly on these
formats. I like the pause game a lot"). A video is posted once and never repeated.

## What never changes
- **The pixel low-poly look** of the /low-poly Claude skill (Chika, 2026-12-29: "use our claude animation skill and use the pixel
  animation format"): the picture comes from the low-poly scene in `anim/lowpoly` (360x640 shown 3x with hard pixels, blocky
  pixel-cube characters). No `"render"` field in a spec; the builder refuses one.
- **The store bar** (Chika, 2026-12-29: "This bit is very important. We need this"): the white bar with the app icon, "Unsnooze"
  and the black "Download on the App Store" badge, on screen for the whole video. `pausegame.py` draws it; never remove, move
  or restyle it, and keep the game's action above it. One badge only: Unsnooze is iPhone only.
- **The safe zone** (Chika, 2026-12-31, with a YouTube Shorts screenshot: "we need to center the text more, the ui in
  youtube/insta/tiktok is blocking it"): the apps cover the top ~230 px, everything below ~1440 px and the right-hand buttons.
  `pausegame.py` now starts the title lower and puts the store bar higher, a little smaller and left of the buttons. Check on
  the sheet that nothing important sits in those areas.
- Our own character, art and wording. Copy the game mechanic, never FixSleep's art, mascot, name or exact lines.
- App facts from `references/unsnooze-app.md` and `references/unsnooze-site.md`: only challenges and settings the app really
  has, no prices, ratings or promises about results, "Unsnooze" with a capital.
- No voice: there is no ElevenLabs key in the task any more and none is needed.

## Steps
1. `python3 -m vdos anim-status` → `tonight`: three entries, each with a `subject` (`pause_snooze`, `pause_challenge`, ...: the game
   kind is the part after `pause_`) and `concepts_used`. The three videos of a night are three different kinds while there are three kinds.
2. Read the last 6 pause-game specs (`work/anim/A*/spec.json` with a `"kind"`): their titles, scenario lines, challenge sets and
   settings. Tonight's three must differ from all of them in the title or scenario line and in at least two settings.
3. Write `work/anim/<id>/spec.json`, `<id>` = `A<yyyymmdd>-<n>` (today, Eastern; `anim-add` numbers them in order, so use the
   next free numbers):
   ```json
   {"id": "A20261230-001", "style": "low_poly", "kind": "snooze", "subject": "pause_snooze", "hook_shape": "challenge",
    "concept": "pause-before-she-snoozes-exam-day", "title": "pause before she hits snooze",
    "summary": "two sentences: what the game is and what happens when you miss",
    "text": {"line1": "pause before she hits", "line2": "SNOOZE", "sub": "7:00 AM, exam day"},
    "start": "7:00", "snooze_min": 9, "cycles": [1.8, 1.6, 1.45, 1.3, 1.2], "mood": "dawn"}
   ```
   Leave `look` out: the builder picks a new character and room that differ from the last videos and saves them in the spec.
   - **`snooze`** (subject `pause_snooze`): the character reaches for the snooze button once per cycle, faster each time; the
     green window is the two frames before the hand lands. Vary: the scenario line `text.sub` (a time + a day that matters: exam
     day, first day at the new job, flight at 8, gym day 1, monday; never one already used), `start`, `snooze_min` (5, 9 or 10),
     `cycles` (4-5 values between 1.1 and 1.9 s, total 6-8 s), `mood` (`night` or `dawn`), and the wording `win` ("PERFECT!
     HE'S UP"), `late` ("TOO LATE"), `stamp` ("SNOOZED!"). `text.line1` <= 22 characters, `line2` one or two words.
     Standard since 2026-12-31 (Chika: "make the snooze game harder, and the frame where they get it should be the CTA"): the
     green window is a single frame and the winning frame is the download card (icon, "Unsnooze", the App Store badge, big).
     Cycles may now go down to 0.8 s; 5-6 of them.
   - **`challenge`** (subject `pause_challenge`): challenge cards flick past (`hold` frames each, 2-4) while the character does
     each one in its own set; whatever you pause on is tomorrow's alarm. Vary: `challenges` (6-10 keys from `CH` in
     `anim/pausegame.py`, or all 21 app challenges (Chika, 2026-12-31: "try to list every challenge in the app"): squats, pushups, dance, simon_says, stairs, 67, shake, scan, walk, typing, cereal,
     jumping_jacks, math, memory, matching, unscramble, cups, maze, tapping, house_hunt, make_bed, affirmation; a different set and
     order each time), `seed`, `hold`, `seconds` (6-8), `label` ("TOMORROW, 6:30 AM"), and the title lines ("pause to get /
     tomorrow's alarm", "whatever you land on / you do at 6 a.m.").
   - **`streak`** (subject `pause_streak`, added 2026-12-31): the wake-up streak counter races from `from` to `to`, once per
     entry in `holds` (frames per day, e.g. `[3, 3, 2, 2, 2, 1, 1]`: each run is faster); pause exactly on `target` (day 30)
     and you land on the download card. Vary: `target` / `from` / `to`, `holds`, the title lines, `label`, `shot` (the scene
     behind: `stretch_win`, `dance`, ...).
   - **A new kind** is welcome when the two above start to repeat (roughly once a week): add a `frames_<kind>` function and a
     `KINDS` entry in `anim/pausegame.py` (copy the closest one), a shot in `anim/lowpoly/index.html` if it needs one, and
     `"pause_<kind>"` to `subjects` in `config.toml`. It must be a real pause game: something moving fast, one short winning
     window, an obvious miss, the app shown as the thing that stops it. Ideas: pause on the made bed, stop the dance timer on
     zero, pause when the streak hits day 30, stop him at the top stair.
4. `python3 anim/pausegame.py work/anim/<id>/spec.json --snap` and Read `<id>.snaps.jpg`: the pixel-cube character is visible
   and doing what the game says.
5. `python3 anim/pausegame.py work/anim/<id>/spec.json` (about a minute) and Read `<id>.sheet.jpg`: the title reads at a
   glance, nothing is cut off at the edges, the action sits between the title and the store bar, the store bar is there on
   every frame, the win and miss frames both appear, `seconds` is 6-8. At most 3 rebuilds per video; if one can't be made
   right, post one and say so. Never fill a slot with a repeat.
6. `python3 -m vdos anim-add work/anim/<id>/<id>.mp4 --title "<the on-screen title>" --summary "<2 sentences>" --concept <slug> --voice none`

## Posting notes for pause games
- YouTube title = the on-screen title (`title`).
- Descriptions follow the slot's `description_style` and emoji count (`prompts/voice.md`), written about the game: how many
  tries it took, which challenge you landed on. A `question` style post asks exactly that ("how many tries did it take you?",
  "which one did you get?"); that is a question, not a request to comment. No other comment asks.
