> **RETIRED 2026-12-29.** Chika: "from now on the videos should be like this" (6-8 second pause games). The nightly run now
> follows `prompts/pausegame.md`. Everything below describes the old narrated story videos and is kept for reference only.

# Tonight's animations (part of the daily run)

Two brand-new low-poly animated videos every night, one per posting slot. An animation is posted once and never repeated.
LOW POLY ONLY (`anim/`, built with `python3 anim/build.py`; tool docs and the full shot table: `anim/README.md`).

**The look is the /low-poly Claude skill's (Chika, 2026-12-12, after the samples: "please use low poly style based on the Claude
skill. The characters are currently not low poly (pixel cube style)").** That means the PS1-era look of
https://github.com/artemnovitckii/claude-animation-skills `skills/low-poly`: the scene rendered at 360x640 and shown 3x with
hard pixels, blocky characters made of a few boxes, wobbly snapped vertices, dithered colours, pixel textures drawn in code.
In a spec: **leave out `"render"` entirely** (never `"soft"` or `"clay"`: those are the smooth rounded looks she turned down).
On the snaps and the sheet the character must read as pixel cubes; if anything looks smooth or rounded, the spec is wrong.

**App screens are optional (Chika, 2026-12-12: "you don't always have to show screens from my app. If you do, only show like
one or two").** At most 2 `phone` overlays in a video, and some videos have none: say what the app does in words and show the
character doing it (squats, walking to the kitchen, climbing the stairs). No app-screen grid on the "it's called Unsnooze" beat
unless it is one of the two.

## What Chika asked for (2026-12-21; newest wins over anything below or older in the repo)
- **Narrator: Liam** ("Liam - Energetic, Social Media Creator", ElevenLabs v3 at "Natural" stability 0.5). Every video, no
  other voices. v3 tone tags are welcome where they fit the line, sparingly: `[curious]`, `[excited]`, `[laughs]`,
  `[sighs]`, `[whispers]` (at most 3 per video, never on the call to action). They make the read less flat.
- **Calls to action: only `link_in_bio`, `comment_unsnooze` and `search_app_store`.** `send_to_friend` and
  `friend_plus_link` are gone; don't add them back.
- **Cut what wasn't working** (from the dashboard): no `number` hooks, no `classic`/`clean` caption looks, no 50-60 s
  videos (30-40 or 40-50 only), no `early_benefits` subject, three weak music tracks removed. `anim-status` already
  assigns only what is left.
- **New subject `sleep_tips`** (after the competitor @fixsleep.app, whose breakout reels, 348K and 39K views against
  ~2K for the rest, are save-worthy cheat sheets: a "fall asleep -> wake up" table that fills in one row at a time while
  the narrator reads it). Open on the useful thing itself, not a story: a hook like "Fall asleep at one of these times
  and you won't wake up groggy" or "This is why you wake up tired even after 8 hours". Teach ONE practical idea with a
  `chart` overlay (see anim/README.md): sleep comes in cycles of roughly 90 minutes, so a bedtime 5 or 6 cycles before
  the alarm (e.g. fall asleep 10:00 PM -> 5:30 AM, 10:30 -> 6:00, 11:00 -> 6:30, 11:30 -> 7:00, 12:00 -> 7:30); the
  same wake-up time every day, weekends too; daylight soon after waking; the phone across the room. Give the chart
  4-6 rows and at least 4 seconds on screen, and let the character act it out around it (bed, alarm, getting up).
  Then Unsnooze as the way to actually get up at that time. Everyday wording only ("about 90 minutes", "a lot of
  people"), no medical or health claims, no promises of results. Its hashtags lean on the sleep tags in the pool.

## What Chika asked for (2026-12-14)
- **Not every video is about waking up.** Each video gets a `subject` from `anim-status` (in its `spec` block); write the story
  for that subject, and the two videos of a night always have different subjects. App facts for every subject:
  `references/unsnooze-app.md` (from the app's own docs; the app now has 21 challenges).
  - `wake_struggle`: the classic one: snoozing, being late, the alarm you sleep through. (The only one built on that pain point.)
  - `sleep_tips`: one save-worthy sleep / wake-up tip on a `chart` cheat sheet (details in the 2026-12-21 section above).
  - `feature_voice`: recording your own voice as the alarm (up to 2 minutes). Tell it through what someone records: a message
    from last-night you, a roommate's recording, a pep talk, a threat to yourself.
  - `challenge_spotlight`: one specific challenge, front to back, as the whole story (e.g. Scan a Code with your toothpaste's
    barcode, Make Bed, Simon Says, Dancing that freezes when you stop, Stair Climb, Maze, Cup Shuffle, House Hunt). Name its
    setting ("the barcode on your toothpaste", "20 push-ups"). Pick one not spotlighted in the last 6 specs.
  - `challenge_stack`: up to 4 challenges in a row on one alarm, each one waking you up a bit more.
  - `streaks`: the streak, streak freezes, the calendar, badges like Early Bird, the evening "streak at risk" reminder.
  - `no_escape`: what happens when you try to cheat it: lock the phone, force-quit, dismiss from the lock screen: it rings
    again; only 3 Emergency Stops a week.
  - `random_challenge`: Random mode, a surprise challenge every morning (and practice mode in the Explore tab).
  The "real pain point" rule below applies to `wake_struggle`; other subjects open on their own moment (the good morning, the
  funny recording, the challenge in action) and keep the hook, callback and "talk to the viewer" rules.
- **Background music is quieter** (`music_gain` 0.25 and a deeper dip under the voice; set in `config.toml`, applied by
  `build.py`). Don't raise it in a spec.
- **Calls to action keep rotating** (`[animation.ctas]`, 3 since 2026-12-21). Use exactly the one `anim-status` assigns. (Chika, 2026-12-14,
  turned down `save_this`, `follow_tomorrow` and `try_challenge`; 2026-12-17 also dropped `try_tomorrow`, `set_one_alarm`
  and `name_only`: don't add any of them back.)

## What Chika asked for (2026-12-12)
- **30-60 seconds, more dialogue.** 14-20 beats. Full spoken sentences that lead into each other, not three-word fragments.
  `anim-status` gives each video a length target (30-40 or 40-50 s since 2026-12-21); check `seconds` in the build output.
- **Experiment.** Each video is a test of music, voice, call to action, caption look and hook type. Use what `anim-status`
  assigns (step 1); don't swap in your favourites. The dashboard only learns if the tests are followed.
- **Music is a test too**: tracks from the free library in `sounds/music/` (all CC0, listed in `library.json`), the built-in bed,
  or no music at all.
- **Voice**: Liam only since 2026-12-21 (`[animation.voices]` in `config.toml`).
- **Different calls to action** (`[animation.ctas]`): the last spoken line and the wording on the download card change; the card
  design itself stays. Two of them are special (Chika, 2026-12-12): `comment_unsnooze` ("Comment Unsnooze if you want the app.", Chika 2026-12-17) is the only
  place a video may ask for a comment, and it never promises to send anything (there is no auto-reply yet); (`send_to_friend` / `friend_plus_link` were dropped on 2026-12-21.) Any other video does not ask for comments.
- **Figma is optional**: for real app UI bits you may read (never edit) the Unsnooze file, key `3Ug3mROsgOOhGXoCAOpZvX`, node
  `80743:1159` (https://www.figma.com/design/3Ug3mROsgOOhGXoCAOpZvX/Unsnooze?node-id=80743-1159). Most videos should keep using
  the phone screens the builder already draws. If the connector isn't there, carry on without it.

## What works in this niche (from three Soft Pre-Alarm videos Chika shared, 35-53 s each; copy the method, not their look)
- **Open on a moment or a claim the viewer is already living**: "It's 7am, your alarm goes off, and your first thought is..." /
  "Slept eight hours and still feel tired? That's not you being lazy."
- **Explain one small insight** in plain talk ("here's what's interesting: you're awake enough to turn it off, but not awake
  enough to decide"), with a simple on-screen visual for it (a meter, a timeline, a label).
- **Then the turn**: "now imagine this..." / "what if we change that?", the better morning shown in the same place.
- **The app arrives late and plainly**, founder voice: "so we built an app that does exactly this. It's called ...", then one or
  two lines on how it works, then the close. No hype words.
- Calm narrator, soft music under the voice, captions two or three words at a time with one word in yellow (our `bold` look),
  slow camera, few colours. They end on the app name, not a hard sell.

## Rules that still hold
- **Talk to the viewer**: "you" / "your" in at least two thirds of the lines, including the hook. "We" is fine for the app
  ("so we built..."). No "I/he" narration.
- **One idea carried through**: the hook's claim comes back as the last story line (the callback), on a calm close shot. The
  download card rises over that shot automatically.
- **A real pain point** of heavy sleepers, shown specifically, named before the app appears (for `wake_struggle`; see the subjects above).
- **The hook decides the video**: beat 1's caption and voice line must work in the first 2 seconds with the sound off:
  <= 9 words on screen, no app name, no greeting, `"cap_pos": "top"`. Write 3 candidates in the hook type `anim-status`
  assigned (claim, question, comparison, confession, imagine) and pick the strongest.
- **Never the same video twice**: a scenario not in `concepts_used`; at most 2 shots shared with any of the last 4 specs; a
  different opening and closing shot from the last 3; at most a third of the beats in the bedroom; at least 2 other places, one
  of them not used by the last 3 videos. Add a new place or shot to `anim/lowpoly/index.html` when the story needs one (and
  to the table in `anim/README.md`); with ~100 shots in the table, a new set is welcome but no longer required every night.
- **A different character each night**: `build.py` picks the look (body build, hair, clothes, room); on the sheet the
  silhouette must differ from the last video's.
- **App facts** from `references/unsnooze-app.md` (newer) and `references/unsnooze-site.md`: 21 challenges (name two or three per video, at least two not in the last 4
  specs, none repeated across the two videos of a night; shown mostly by the character, not by app screens), rings again if you lock the phone, up to 4 challenges in a row, streaks.
  iPhone only. No prices, ratings or promises about results. Write "Unsnooze" with a capital everywhere.
- At least 4 story sound effects (`sfx`), no `"render"` field (pixel low poly), `"voice_sep": " "`, no exclamation marks or hype tone tags.
- **Voice is required**: always build with `--require-voice`; never add a captions-only video.

## Steps
1. `python3 -m vdos anim-status` → `tonight`: two entries. Each has `length_seconds`, `hook_shape`, `subject` and a `spec` block (subject, music,
   theme, voice_name / voice_id / voice_settings, cta_style, cta_line, cta_card). Copy the block into that video's spec as is.
   Also read `working` / `not_working` from `vdos review` (daily-run step 1) and lean the story choices that way.
2. Voice check: `curl -s -o /dev/null -w '%{http_code}' -H "xi-api-key: $ELEVENLABS_API_KEY" https://api.elevenlabs.io/v1/user`
   must print 200. The key is the `ELEVENLABS_API_KEY=` line of the scheduled task's prompt; use it only as a prefix on this
   curl and on the build command, never in a file, commit, log, description or notification (the repo is public). Not 200:
   skip tonight's animations and start the push notification with "ANIMATION SKIPPED: no voice (<code>)".
3. Read the last 4 specs in `work/anim/A*/spec.json` (shots, places, challenges, hooks). Write the two stories.
4. Spec: `work/anim/<id>/spec.json`, `<id>` = `A<yyyymmdd>-<n>` (today, Eastern). Fields: `id`, `style: "low_poly"`,
   no `render` field, `voice_sep: " "`, `concept`, `title` (the hook), `summary` (2 sentences), the `spec` block from step 1,
   `beats`. Put `"lift": true` on the beat where the app arrives.
5. `python3 anim/build.py <spec> --snap` and Read the snaps: every shot shows what its line says.
6. `ELEVENLABS_API_KEY=… python3 anim/build.py <spec> --require-voice` (5-10 minutes per video on this machine: run it in the
   background with `nohup` and poll; run the two builds one after the other). If the machine restarts and kills a build, run the
   same command again with `VDOS_RESUME=1` in front: it keeps the frames already rendered and the recorded voice. Read `<id>.sheet.jpg`: captions readable and off
   the face, the pixel-cube look, at most 2 phone screens (in the top third), download card last with the right wording, `seconds` inside the length target
   (add or trim beats if not). At most 3 rebuilds per video. After a good build add `"voice_dir": "vo"` to the spec.
7. `python3 -m vdos anim-add work/anim/<id>/<id>.mp4 --title "<hook>" --summary "<2 sentences>" --concept <slug> --voice elevenlabs`
   (it reads the tests from `spec.json` next to the mp4).
