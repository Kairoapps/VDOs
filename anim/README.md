# Animations

Animated Unsnooze videos made entirely in code. Since 2026-12-12 they are the only videos: two new ones a night, one per posting slot.
The nightly run writes a story spec, builds it here, checks the contact sheet and adds it to the library with `vdos anim-add`.
The procedure for the run is in `prompts/animation.md`; this file documents the tool.

## Play-along games (2026-12-31: the main format)
`python3 anim/playalong.py work/anim/<id>/spec.json [--snap t1,t2,...]` builds an 18-33 second game the viewer plays along with:
`drums`, `piano`, `dodge`, `shuffle`, `spot`. Shots `play_*` in `anim/lowpoly/index.html` (a HUD scene drawn over the bedroom), UI and
synthesised sound in `playalong.py`. Spec fields and the nightly procedure: `prompts/playalong.md`.

## Pause games (2026-12-29; one a night since 2026-12-31)
`python3 anim/pausegame.py work/anim/<id>/spec.json [--snap]` builds a 6-8 second pause game: the low-poly scene below as the
picture, the game UI and the always-on store bar (icon, "Unsnooze", App Store badge) drawn on top, ticks and a thud for sound.
Kinds: `snooze` (shot `pause_snooze`) and `challenge` (the challenge shots). Spec fields and the nightly procedure:
`prompts/pausegame.md`. `build.py` (the narrated story videos) is no longer used by the nightly run.

## Styles
- **low_poly** (live): `anim/lowpoly/` — a PS1-style bedroom and character in three.js (360x640, vertex snapping, dither, pixel textures
  drawn in code), rendered in headless Chrome. The technique comes from the `/low-poly` skill in
  https://github.com/artemnovitckii/claude-animation-skills (MIT), rebuilt as an Unsnooze scene with a shot library.
- **zach_3d** (off until tested, weight 0 in `config.toml`): the `/zach-3d-films` skill from the same repo. Its engine ships one
  armour short; an Unsnooze version needs its own shots and props and one supervised build before it runs unattended.

## Build
```
python3 anim/build.py work/anim/<id>/spec.json --snap    # quick: one 3D still per shot -> <id>.snaps.jpg (look at it first)
python3 anim/build.py work/anim/<id>/spec.json           # ~1 minute -> <id>.mp4 + <id>.sheet.jpg (look at it before adding)
python3 -m vdos anim-add work/anim/<id>/<id>.mp4 --title "<hook line>" --summary "<what happens>" --style low_poly --concept <slug> --voice elevenlabs|none
```
Needs Node, ffmpeg, Pillow, numpy and Chrome (`/usr/bin/google-chrome`, or set `CHROME`). The first build runs `npm install` in `anim/lowpoly`.

## Spec
```json
{"id": "A20261127-001", "style": "low_poly", "concept": "five-more-minutes", "title": "five more minutes",
 "summary": "one or two sentences: what happens (used for the post captions)",
 "beats": [
  {"shot": "snooze_slaps", "line": "[groggy] Snoozed. Seven times.", "caption": "snoozed. *seven* times.",
   "overlay": [{"type": "card", "label": "ALARM", "big": "6:00 AM", "at": 0.1}, {"type": "stamp", "text": "SNOOZED ×7", "at": 1.75}]},
  {"shot": "pushups", "lift": true, "caption": "now it wants *10 push-ups.*",
   "overlay": [{"type": "phone", "screen": "pushups", "from": 7, "to": 10, "total": 10}]}
 ],
 "cta_line": "Download Unsnooze. Link in bio!"}
```
- **beats**: 7-14, in order; the finished video is 45-60 seconds (Chika, 2026-11-28; 14-18 beats). Each beat is one shot with one caption. The video ends with the download card (app icon, App Store
  listing, badge, "LINK IN BIO"), added automatically. This CTA is the same on every video (Chika, 2026-11-27):
  keep `cta_line` as "Download Unsnooze. Link in bio." (no tone tag since 2026-11-28: calmer voice) and never remove or restyle the card.
- **caption**: lowercase, short; `*stars*` mark the 1-3 words shown in white (the rest is yellow). `\n` breaks lines, otherwise it wraps at ~24 characters.
- **line**: what the voice says (defaults to the caption). ElevenLabs tone tags like `[groggy]` are allowed.
- **dur** / **min**: fixed or minimum seconds for the beat. Without them a beat lasts as long as its voice line (or reading time).
- **lift**: put it on the beat where the story turns to Unsnooze; the drums come in there.
- **p**: shot options: `{"clock": "6:45", "mood": "night"|"dawn"|"day", "tilt": 12}`.
- **then**: cut to a second shot inside one beat: `{"shot": "thinking", "then": {"shot": "shake_phone", "at": 1.6}}`.
- **voice**: `false` forces captions only. `voice_dir` points at ready-made lines (`l01.mp3` ... one per beat, plus one for the CTA).

### Shots
| Shot | What happens | Notes |
|---|---|---|
| `asleep_smoke_alarm` | asleep, smoke alarm flashing red, Zzz | night |
| `bolt_upright` | bolts upright in bed, hands over ears, "!" | needs >= 1.2 s |
| `smoke_alarm_swat` | alarm from below, then he swats at it | best >= 2.5 s |
| `phone_buzz_asleep` | phone buzzing on the nightstand at 6:00, he sleeps on | |
| `snooze_slaps` | slaps snooze three times (0.4, 1.05, 1.6 s), clock jumps to 7:30 | needs >= 2.4 s; stamp at 1.75 |
| `late_sprint` | wakes at 8:47 and sprints for the door | needs >= 1.4 s |
| `facepalm` | hand over his face | |
| `set_alarm_in_bed` | at night, sitting in bed setting the alarm | good for `phone` `grid` overlay |
| `pushups` / `squats` | does the challenge next to the ringing phone | `phone` overlay with a counter |
| `walk_steps` | walks toward the camera holding the phone | `phone` `walk` |
| `shake_phone` | shakes the phone hard | `phone` `shake` |
| `thinking` | chin in hand | `tiles` overlay (math, memory...) |
| `floor_ping` | collapsed on the rug, the phone pings again | |
| `stretch_win` | alarm off: stretch, then fist pump at the sunny window | pump at 0.9 s; `DISMISSED` stamp at 0.9 |
| `talk` | talks to the camera with his hands | any line |
| `out_the_door` | walks out with his backpack, smiling | |
| `across_room_go` | the alarm is on the window sill "across the room": eyes shut, he shuffles over and taps it off (78% of the shot) | added 2026-11-28; needs >= 3.2 s |
| `back_to_bed` | ...then shuffles straight back and face-plants into bed (62%) | added 2026-11-28; needs >= 3.2 s |
| `bus_stop` | PLACE: a street with a bus stop. `p.mode` `miss` (default): he sprints after the bus as it pulls away, turns back, sags; `catch`: he waits with his backpack and waves as the bus pulls in | added 2026-11-28; needs >= 2.8 s |
| `class_late` | PLACE: a classroom. He tiptoes in through the back door and every classmate turns to look | added 2026-11-28 |
| `class_desk` | classroom, at his desk with the alarm standing on it. `p.mode` `slump` (default): asleep on the desk; `early`: awake, smiling, empty room. `p.face` = the alarm's face | added 2026-11-28 |
| `cafe_late` | PLACE: a cafe (his job). He bursts in through the door, late; the boss behind the counter turns to look | added 2026-11-28; needs >= 3 s |
| `cafe_work` | behind the cafe counter in an apron. `p.mode` `tired` (default): nodding off next to the boss; `early`: alone, awake, wiping the counter | added 2026-11-28 |
| `cafe_talk` | in front of the counter, talking to the camera. `p.phone` holds his phone up, `p.boss` the boss stares, `p.view` `close` | added 2026-11-28 |
| `bed_top` | bedroom from the ceiling: starfished asleep, phone lit up by his head. `p.slap`: his hand flops onto it (0.7, 1.6 s); with `p.once` one tap at 0.6 s and the phone stays dark; `p.quiet`: phone dark | added 2026-11-28; good under `bubble` texts |
| `dog_wake` | a dog on the bed while he sleeps. `p.mode` `stare` (default): sits staring at the camera, head tilting; `paw`: leans over and noses his face | added 2026-11-28 |
| `dog_up` | he sits up in bed yawning while the dog bounces beside the bed. `p.ring`: no dog, the phone keeps ringing and he stares at it | added 2026-11-28 |
| `dog_door` | the dog waits at the bedroom door, leash in its mouth; he shuffles over. `p.close`: close on the dog | added 2026-11-28 |
| `dog_walk` | PLACE: the street at sunrise; he walks the dog on a leash | added 2026-11-28; needs >= 2 s |
| `dog_end` | street at sunrise, low and close on the dog sitting, looking up; he stands behind | added 2026-11-28 |
| `roommate_wake` | bedroom: the phone rings, you sleep on, the roommate stands by the bed with both hands over their ears | added 2026-11-29; put `"ring": true` on the beat |
| `kitchen_mate` | PLACE: the kitchen at 6 a.m. The roommate stares at the camera over a mug. `p.mode` `text`: texting you, furious | added 2026-11-29; good under `bubble` texts |
| `kitchen_you` | kitchen in daylight, you awake, talking to the camera. `p.phone` holds the phone up, `p.mug` a coffee instead (calm, smiling), `p.view` `close` | added 2026-11-29 |
| `kitchen_walk` | the walking challenge: ringing phone in hand, you shuffle across the kitchen toward the camera | added 2026-11-29; `phone` `walk` |
| `neighbor` | PLACE: the flat downstairs. The neighbour bangs the ceiling with a broom (0.3 s, then every 0.6 s). `p.mode` `asleep`: asleep on the sofa | added 2026-11-29; `thud` sfx on the hits |
| `building` | PLACE: the building from the street at night; the windows light up one by one, yours stays dark and ringing. `p.mode` `quiet`: dawn, only yours lit | added 2026-11-29 |
| `nightstand_ring` | bedroom, close on the phone ringing on the nightstand, you asleep behind it | added 2026-11-29; `"ring": true` |
| `gym_wait` | PLACE: a gym with two treadmills. Your gym buddy waits, looking at the door and the phone. `p.mode` `text`: texting you; `reply`: reads your late reply, shakes their head | added 2026-11-29; good under `bubble` texts |
| `gym_alone` | the gym buddy jogs on one treadmill, the other is empty | added 2026-11-29 |
| `gym_both` | you jog next to the gym buddy. `p.mode` `look`: the buddy does a double take; `p.view` `close`: close on you | added 2026-11-29 |
| `gym_talk` | you in the gym, phone held up, talking to the camera | added 2026-11-29 |
| `phone_tap` | standing, both thumbs on the phone (typing, memory, matching, unscramble, tap pattern, cup shuffle). `p.place` `kitchen`; `p.say`: says it out loud (affirmation) | added 2026-11-29 |
| `kitchen_scan` | kitchen: cereal box in one hand, phone pointed at it until it beeps (70% of the shot): Barcode Scan / House Hunt | added 2026-11-29 |
| `hands_67` | the "67" challenge: hands bouncing up and down in turn | added 2026-11-29 |
| `stair_climb` | PLACE: a stairwell. Phone in hand, you climb the flight one step at a time | added 2026-11-29 |
| `library_study` | PLACE: a library desk at night (lamp, open book, shelves, moon in the window). `p.mode` `study` (default): head down, writing; `crash`: asleep on the book, the phone ringing beside you; `talk`: sits up, talks to the camera; `phone`: holds the phone up. `p.view` `close` | added 2026-11-30 |
| `exam_seat` | the classroom on exam day, every classmate head down, writing. `p.mode` `empty` (default): your desk, front and centre, is empty; `there`: you sit there writing; `done`: you look up, calm. `p.view` `close` | added 2026-11-30 |
| `office_board` | PLACE: an office. Close on the whiteboard where two coworkers keep the "HOW LATE TODAY?" tally. `p.mode` `bet` (default): one points at the tally; `win`: one cheers, one shakes their head; `check`: both stare at the board, ON TIME circled | added 2026-11-30 |
| `office_in` | the office, your desk in front. `p.mode` `empty` (default): empty chair, the coworker behind looks at it; `late`: you sneak in and every head turns (use `p.tilt` 17 to keep the caption off your face); `sit`: slumped at the desk; `phone`: phone held up, talking; `early`: at your desk with a coffee, nobody else in. `p.view` `close` | added 2026-11-30 |
| `airport_gate` | PLACE: an airport gate at sunrise, the aircraft outside the window wall. `p.mode` `wait` (default): you stand by your suitcase with a coffee, early and calm; `phone`: phone held up, talking; `plane`: the aircraft pulls away outside the glass (nobody in shot). `p.view` `close` | added 2026-12-01; use `p.tilt` 9-11 when the caption sits on the face |
| `airport_walk` | you stride through the terminal pulling the suitcase, wide awake | added 2026-12-01 |
| `first_ring` | bedroom, 4 a.m. on a flight day: packed suitcase by the bed, the phone rings and you sit straight up and tap it off (1.0 s; the ring sound is built in) | added 2026-12-01; needs >= 2.2 s |
| `sofa_nap` | PLACE: the living room (sofa under the window, coffee table with the phone, floor lamp). `p.mode` `nap` (default): asleep on the sofa in evening light; `set`: sitting, setting the phone; `tap`: it rings on the table and your hand flops onto it (0.7 s, ring sound built in); `wake`: dark, you sit up, lost; `late`: dark, wide awake, scrolling (good with `p.view` `close`); `phone`: standing, phone held up, talking; `up`: on your feet, stretching (`p.tilt` 9-11 for the last two) | added 2026-12-01 |
| `dinner` | PLACE: a restaurant in the evening, two friends at the table and your chair between them. `p.mode` `empty` (default): they wait, glancing at your empty chair; `text`: one texts you; `there`: you sit between them, everyone smiling. `p.view` `close` | added 2026-12-01; good under `bubble` texts |
| `shoes_door` | PLACE: the front hallway, running shoes (tag still on) on the mat by the door. `p.mode` `night` (default): close on the shoes in the dark; `day`: the same in daylight; `promise`: at night you stand over them, pointing; `talk` / `phone`: you in the hallway, talking (phone held up; `p.tilt` 7 keeps the caption off the face); `tie`: dawn, shoes on, you stretch at the door | added 2026-12-02 |
| `park_run` | PLACE: a park at sunrise (path, trees, bench, pond). `p.mode` `empty` (default): the path without you, another runner jogs past; `run`: you jog along the path (`p.tilt` 5); `end`: low and close, you stand on the path, catching your breath | added 2026-12-02 |
| `car_curb` | PLACE: the street in front of your building with the car-pool van at the curb. `p.mode` `honk` (default): dawn, it honks under your dark window; `run`: you burst out of the door and run for it; `phone`: daylight, no van, you on the pavement with the phone up (`p.tilt` 3); `wait`: you are at the curb first, waving as the van pulls in | added 2026-12-02; `honk` sfx |
| `car_inside` | inside the van through the windscreen: driver, front passenger, a friend in the back and your seat (back right). `p.mode` `wait` (default): three dead stares, your seat empty; `text`: the passenger texts, the driver honks; `you`: you in the back, sheepish, silence; `happy`: everyone talking, you with a coffee. `p.view` `close` (on your seat) | added 2026-12-02 |
| `mom_call` | PLACE: your mum's living room (armchair, lamp, family photos, wall clock). `p.mode` `call` (default): dawn, she stands with the phone at her ear waiting for you to pick up, glancing at the clock; `again`: she reads the screen, shakes her head and dials again; `happy`: daylight, tea in hand, she picks up YOUR call, smiling. `p.view` `close` | added 2026-12-03; good under `bubble` missed calls |
| `phone_ear` | you with the phone at your ear. `p.mode` `bed` (default): sitting up in bed, eyes shut, mumbling into the phone, then you tip back over (65% of the shot); `kitchen`: daylight, coffee in hand, you make the call, smiling (`p.view` `close`) | added 2026-12-03; needs >= 2.6 s in `bed` |
| `elevator` | PLACE: an elevator on its way down (the counter above the mirror counts 5..1). `p.mode` `dress` (default): you hop on one foot pulling a shoe on, toast in your mouth; `stare`: the neighbour beside you stares, you freeze; `talk` / `phone`: you alone, talking to the camera (phone held up); `calm`: dressed, coffee in hand, the neighbour does a double take. `p.view` `close` | added 2026-12-03; keep cards off the top centre in `close` (the floor counter is there) |
| `door_dash` | the front hallway (the `shoes_door` set) in the morning. `p.mode` `rush` (default): you run for the front door, one shoe on and one in your hand, toast in your mouth, and look back; `calm`: both shoes on, backpack on, coffee in hand, unhurried | added 2026-12-03 |
| `train_platform` | PLACE: a train platform (yellow line, tracks, the 8:15 departure board). `p.mode` `miss` (default): you sprint down the platform as the doors shut and the train pulls out, turn back and sag; `gone`: close on you bent over by the empty track (board: DEPARTED); `bench`: slumped on the bench, then you look up; `talk` / `phone`: talking to the camera (phone held up); `wait`: early, coffee in hand, the train pulls in and the doors open (board: ON TIME) | added 2026-12-04; needs >= 2.8 s in `miss` / `wait`; `bus` sfx works as the train |
| `train_inside` | PLACE: inside the train, on the bench under the windows, the town sliding past, a sleepy passenger further along; you ride with a coffee. `p.view` `close` | added 2026-12-04 |
| `keys_hunt` | the front hallway (the `shoes_door` set) in the morning. `p.mode` `hunt` (default): you pat every pocket and spin around looking for your keys; `found`: you lift them off the hook and jingle them, unhurried | added 2026-12-04 |
| `court_dock` | PLACE: a courtroom. You stand in the dock, the judge looks down from the bench behind you. `p.mode` `swear` (default): hand raised, eyes darting; `guilty`: you sag, the judge glares; `talk` / `phone`: talking to the camera (phone held up); `free`: relaxed, coffee, the judge smiles. `p.view` `close` | added 2026-12-04 |
| `court_judge` | the courtroom, close on the judge. `p.mode` `stare` (default); `evidence`: holds up your phone, reads it, looks at you; `gavel`: bangs the gavel (0.5 s, then every 0.7 s; add `thud` sfx); `smile`: gavel down, a nod | added 2026-12-04; captions sit on the bench front |
| `meeting_nod` | PLACE: a meeting room at two in the afternoon, seen from the screen; you sit between two coworkers with three coffee cups. `p.mode` `nod` (default): your head sinks, jerks up, sinks again; `caught`: face down on the table, both coworkers staring, then you jolt awake (50% of the shot); `awake`: sitting up, one cup, you raise your hand and they turn to you. `p.view` `close` | added 2026-12-05; `p.tilt` 7 keeps the caption off big heads |
| `cafe_order` | the cafe (the `cafe_late` set) as a customer, no apron. `p.mode` `third` (default): slumped at the counter on your third coffee, sipping and yawning, empties beside you, the barista staring; `talk` / `phone`: talking to the camera (phone held up); `one`: wide awake, one coffee. `p.view` `close` | added 2026-12-05; `p.tilt` 8 in the wide view |
| `market` | PLACE: a Saturday market (three stalls under striped awnings, the bread stall in the middle, an A-board out front). `p.mode` `sold` (default): past noon, bare stalls, the vendor packing, you stand at the SOLD OUT board and sag; `late`: you jog in, stop at the board and sag; `talk` / `phone`: talking to the camera; `early`: morning, full stalls, FRESH BREAD on the board, the vendor waves, you are first in line; `bread`: you hold up a warm baguette. `p.view` `close` | added 2026-12-05; `p.tilt` 6 in the wide view (the caption then crosses the top of the board) |
| `hilltop` | PLACE: a hilltop in the morning (summit signpost, cairn, blue mountains behind). `p.mode` `friends` (default): your two friends take a summit selfie without you; `with`: you walk up and join them, they turn and wave; `end`: you stand at the top between them, hands on your hips. `p.view` `close` (low and close on you) | added 2026-12-05; `p.tilt` 5 in the wide view; good under a `bubble` text |
| `taxi_ride` | PLACE: the back seat of a taxi, seen through the windscreen (driver in front, the fare meter climbing under the roof, the street sliding away). `p.mode` `meter` (default): you slump and keep glancing at the meter; `talk` / `phone`: talking to the camera (phone held up). `p.view` `close` (the meter is out of shot) | added 2026-12-06; `p.tilt` 2 leaves the top free for a hook; `tick` sfx for the meter |
| `reception` | PLACE: a dentist's reception (front desk, receptionist, DENTIST sign, wall clock). `p.mode` `fee` (default): you read the bill in your hand, then sag; `talk` / `phone`: talking to the camera; `ontime`: the clock says 8:55, you are there smiling and the receptionist waves you in. `p.view` `close` | added 2026-12-06; `p.tilt` 5 wide / 3 close keeps the caption off the face |
| `kid_wake` | bedroom: the phone rings, you sleep on, your kid stands by the bed dressed with a backpack, arms crossed, then turns and stares at the camera (55%) | added 2026-12-06; put `"ring": true` on the beat |
| `school_gate` | PLACE: the school gate (brick school with a bell tower, railings). `p.mode` `late` (default): gate shut, yard empty, you and your kid run up and your kid looks up at you; `talk` / `phone`: you talk to the camera, your kid stares up at you; `early`: gate open, other kids walking in, you two stroll up and your kid waves; `end`: your kid waves from the yard, you stand in front (use `p.view` `close`) | added 2026-12-06; `p.tilt` 6 in the wide view; `bell` sfx |
| `school_office` | PLACE: the school office's late desk (LATE SIGN-IN). `p.mode` `slip` (default): 8:25, your kid holds up a pink late slip and stares at the camera, you rub your neck, the secretary glares; `empty`: 7:55, nobody at the desk, the secretary smiles | added 2026-12-06; `p.tilt` 5 in `empty` |
| `cinema` | PLACE: a cinema, seen from the screen (two rows of red seats, neighbours on both sides). `p.mode` `scroll` (default): the film is on, you sit lit up by your phone, the neighbour turns and glares (45%); `type`: you answer a message with both thumbs, everyone around you glares; `watch`: phone away, popcorn, everyone watches. `p.view` `close` | added 2026-12-07; dark set: keep the hook at the top, bubbles left/right |
| `crosswalk` | PLACE: a street crossing in daylight (zebra stripes, a waiting car, the pedestrian signal, shops). `p.mode` `scroll` (default): you cross head down in your phone, the signal turns red (45%) and the car bounces on its horn; `calm`: you cross head up with a coffee, signal green; `talk` / `phone`: on the near pavement, talking to the camera (`p.tilt` 8). `p.view` `close` | added 2026-12-07; `honk` sfx |
| `vending` | PLACE: the break room at work (a nearly empty SNACKS machine, water cooler, notice board). `p.mode` `buy` (default): you press the keypad, then turn round chewing a snack bar, dead-eyed (45%); `talk` / `phone`: talking to the camera; `pass`: you walk straight past with a coffee; `calm`: standing with the coffee, smiling. `p.view` `close` | added 2026-12-07; `p.tilt` 5-6 for a short character |
| `breakfast` | PLACE: a breakfast table by a sunny window (plate of eggs and toast, juice, a steaming mug). `p.mode` `empty` (default): the chair is empty; `sit`: you sit there eating, unhurried. `p.view` `close` | added 2026-12-07 |
| `stove_cook` | the kitchen in daylight: you at the counter with a pan, flipping an egg every 1.3 s | added 2026-12-07 |
| `court` | PLACE: an outdoor basketball court (hoop, painted key, fence, the town behind). `p.mode` `wait` (default): your two friends wait under the hoop, one checks the phone, then looks at the camera; `short`: they start one-on-one without you; `late`: you jog in, they stop and stare; `talk` / `phone`: you at the front, talking to the camera; `early`: morning light, you dribble alone and your friends walk in waving; `play`: you take the shot (your back to the camera), it drops at 1.5 s, they cheer; `end`: ball under your arm, friends behind (use `p.view` `close`) | added 2026-12-08; needs >= 3 s in `late` / `play` / `early`; `thud` sfx for the bounces; cards top-left (the hoop is top centre) |
| `bathroom` | PLACE: a bathroom (tiles, sink and mirror, shower curtain, towel). `p.mode` `text` (default): toothbrush in your mouth, half asleep, both thumbs typing on the phone; `brush`: you brush your teeth, unhurried; `scan` (added 2026-12-27): Scan a Code, the toothpaste tube (`tubeH`) in one hand, the ringing phone pointed at its barcode until it beeps (70% of the shot). `p.view` `close` | added 2026-12-08; good under a `bubble` text |
| `bus_inside` | PLACE: inside a city bus, seen from the front (two columns of green seats, yellow poles, the town sliding past). `p.mode` `stand` (default): every seat is taken, you hang on to the pole by the door, backpack on, swaying; `talk` / `phone`: the same spot, talking to the camera; `sit`: an almost empty bus at sunrise, you sit in the front seat with a coffee. `p.view` `close` | added 2026-12-08; `bus` sfx |
| `coffee_pot` | the coffee corner of the break room (the `vending` set). `p.mode` `empty` (default): you tip the glass pot over your mug, one drop falls (45%), you shake it and sag; `full`: a full pot, you pour the first cup; `calm`: the pot back on the machine, you sip from the full mug. `p.view` `close` | added 2026-12-08; needs >= 3.2 s in `empty`; `tick` sfx for the drop |
| `interview` | PLACE: an interview room (two interviewers behind a table, your chair in front, the wall clock). `p.mode` `empty` (default): 9:04, your chair is empty, one interviewer checks his watch, then both look up; `late`: you burst in from the side, both heads turn, you raise a hand and sag; `talk` / `phone`: you at the front, talking to the camera (use `p.view` `close`); `sit`: the reverse shot over the interviewers' shoulders, 8:58 on the clock behind you, you in the chair, smiling and talking. `p.view` `close` | added 2026-12-09; needs >= 3 s in `late` (`p.tilt` 3 keeps the caption off your face) |
| `lobby` | PLACE: the lobby outside the interview room (four chairs under the INTERVIEWS sign, wall clock). `p.mode` `wait` (default): 8:59, three candidates sit ready with their folders, then all look at the empty chair; `early`: 8:40, nobody else is there, you sit with a coffee. `p.view` `close` (early) | added 2026-12-09; `p.tilt` 4-5 keeps the caption off the faces |
| `trash_day` | PLACE: your street on bin day (row of houses, your red front door and path, the neighbours' bins at the curb, the CITY WASTE garbage truck). `p.mode` `miss` (default): the truck pulls away, you run down the path dragging the full bin, reach the curb too late, look after it and sag; `full`: you by your overflowing bin, bags piled up, flies, holding your nose; `talk` / `phone`: the same spot, talking to the camera; `out`: sunrise, you wheel the bin to the curb, unhurried; `early`: the truck pulls up and you are already there with a coffee, waving; `end`: the bin is empty, lid open, you with the coffee (use `p.view` `close`) | added 2026-12-09; needs >= 3 s in `miss` / `out` / `early`; `p.tilt` 5 in the wide views when a caption is on; `bus` sfx works as the truck |
| `truck_back` | the same street from beside the moving garbage truck, looking back past the collector on the rear step. `p.mode` `chase` (default): you run after the truck dragging your bin and fall behind; `wave`: sunrise, the bin is empty, you wave the truck off with a coffee and the collector waves back | added 2026-12-09; needs >= 2.6 s |
| `clock_shop` | PLACE: an alarm-clock shop (three shelves of alarm clocks under the ALARM CLOCKS sign, EXTRA LOUD tag, counter and cashier on the right). `p.mode` `buy` (default): you at the counter with yet another alarm clock, the cashier looks at it, then at you; `shelf`: you reach up, take a clock down and turn round with it, half asleep; `talk` / `phone`: you at the front, talking to the camera; `return`: a box with all four clocks on the counter, you smiling, the cashier scratches their head. `p.view` `close` | added 2026-12-10; `bell` sfx for the shop door |
| `clock_row` | bedroom, close on the nightstand: four alarm clocks ringing and rattling, you asleep behind them. `p.mode` `ring` (default); `off`: your arm comes over and they go quiet one by one (0.7, 1.2, 1.7, 2.2 s) | added 2026-12-10; `"ring": true`; keep stamps low (y ~1560), the clocks sit mid-frame |
| `video_call` | PLACE: a video call, seen as the call itself (four tiles: Dana, Mo, Priya and you bottom right; call controls below; the top quarter is empty for a hook or a `bubble`). `p.mode` `off` (default): your tile is dark ("camera off"), the others sit bored, then glance your way; `croak`: your tile lights up green as you speak and everyone winces; `ask`: Dana talks to you, the others wait; `on`: your camera is on, you wave, everyone smiles. `p.view` `close` (with `on`): close on your tile | added 2026-12-10; captions cross the bottom row of tiles |
| `home_desk` | PLACE: your desk at home, the laptop between you and the camera (window, bookshelf, plant behind). `p.mode` `slump` (default): wrapped in a blanket, chin on your hand, nodding off, then you jolt; `talk` / `phone`: still in the blanket, talking to the camera; `ready`: no blanket, coffee, webcam light on, you wave at the laptop. `p.view` `close` | added 2026-12-10 |
| `bed_laptop` | bedroom: you in bed with the laptop on the quilt, lit by the screen. `p.mode` `join` (default): flat on your back, eyes shut; `panic`: you sit bolt upright (0.3 s), hands in your hair | added 2026-12-10 |
| `doorstep` | PLACE: your front doorstep (front door that swings inward, bell, mat, your bedroom window, hedge) with the courier. `p.mode` `slip` (default): close on the SORRY WE MISSED YOU slip stuck to your closed door; `ring`: the courier presses your bell twice (0.3, 1.1 s), waits, then turns to the camera with your parcel; `leave`: he sticks the slip on the door (0.6 s) and walks off down the path with the parcel; `open`: he rings (0.2 s), the door opens, you step out awake and he hands you the parcel; `end`: you on the doorstep holding the parcel (use `p.view` `close`) | added 2026-12-11; `bell` sfx on the presses; needs >= 3 s in `ring` / `leave` / `open` |
| `parcel_depot` | PLACE: the parcel depot (shelves of parcels under PARCEL PICKUP, counter and clerk, a rope and a queue of three). `p.mode` `queue` (default): you stand last in line with the slip, lean out to look past the line, then sag and look at the camera; `talk` / `phone`: you at the front, talking to the camera. `p.view` `close` | added 2026-12-11; cards top-left (the sign is top centre) |
| `chair_clothes` | PLACE: the wardrobe corner of your room, The Chair buried under a pile of clothes. `p.mode` `grab` (default): you hop on one foot, a shoe in one hand, toast in your mouth, yanking a shirt off the pile; `sniff`: you hold the shirt up, sniff it twice (0.5, 1.0 s), shrug | added 2026-12-11 |
| `wardrobe` | the wardrobe corner, calm. `p.mode` `hanger` (default): the chair is empty, you take a shirt down on its hanger and turn round with it; `mirror`: you straighten your collar by the mirror, then drop your hands and smile; `talk` / `phone`: you at the front, talking to the camera, the piled chair behind you. `p.view` `close` | added 2026-12-11 |
| `hotel_buffet` | PLACE: a hotel breakfast room (the buffet under BREAKFAST 7 - 10, wall clock, waiter). `p.mode` `closed` (default): 10:04, bare buffet, CLOSED card, you stand at it with an empty plate, then turn to the camera; `late`: you jog in as the waiter carries the last tray of eggs away, reach after it and sag; `talk` / `phone`: talking to the camera; `early`: 8:10, full buffet, you fill your plate and turn round with it; `end`: you with the full plate (use `p.view` `close`) | added 2026-12-12; needs >= 3 s in `closed` / `late` / `early` |
| `hotel_hall` | PLACE: a hotel corridor, your door (412) in the middle, the housekeeping cart. `p.mode` `knock` (default): DO NOT DISTURB on the handle, housekeeping knocks (0.3, 0.75, 1.2 s), checks her watch, turns to the camera; `out`: the door opens, you step out with your backpack and wave, she waves back | added 2026-12-12; needs >= 3 s; `thud` sfx on the knocks |
| `lecture_hall` | PLACE: a lecture hall at 8 a.m., seen from the front (three tiers of desks, ten students, ECON 101 sign, clock). `p.mode` `empty` (default): 8:40, everyone writes, the seat front and centre is empty; `late`: you tiptoe in from the front right and every head turns (`p.tilt` 2 keeps the caption off your face); `talk` / `phone`: talking to the camera; `early`: 7:52, two students in the hall, you sit front and centre with a coffee, writing; `end`: close on you in your seat (use `p.view` `close`) | added 2026-12-12 |
| `quad` | PLACE: the campus quad (brick lecture building with columns and a clock tower, path, trees, bench). `p.mode` `run` (default): 8:40 on the tower, you sprint along the path with your backpack; `stroll`: sunrise, 7:40, you walk it with a coffee and another student waves | added 2026-12-12; needs >= 2.6 s; `steps` sfx |
| `dance` | the Dancing challenge in the living room (the `sofa_nap` set), phone ringing on the coffee table: you dance. `p.mode` `freeze`: you stop dead between 45% and 75% of the shot, then start again | added 2026-12-16; needs >= 3 s in `freeze` |
| `simon_says` | the Simon Says challenge in the living room: a finger to your nose (0.5 s) and hold; at 65% of the shot both hands go on your head | added 2026-12-16; needs >= 3 s |
| `pause_snooze` | pause game: ONE slow reach for the snooze button per shot, the hand lands at 80% of the shot, eyes open just before. `p.clock` / `p.clock2`: the time before / after | added 2026-12-29; used by `anim/pausegame.py`, not by story specs |
| `store_art` | the real "15+ ways to wake up" App Store screenshot, full screen | no overlays |
| `alarm_slapped` | the alarm itself (a phone with a face) rears up ringing on the nightstand and gets slapped flat at 0.75 / 1.5 / 2.25 s; he sleeps on | added 2026-11-28; needs >= 3 s; stamp at 0.75 |
| `alarm_talk` | the alarm talks to the camera from the nightstand | added 2026-11-28; `p`: `face` annoyed/dead/determined/happy, `bg` asleep/gone/made, `view` 0 close / 1 wide with the bed / 2 low hero, plus `mood`, `clock` |
| `alarm_thrown` | he throws the alarm across the room; it lands on the rug (0.8 s), lies there, then rings again (1.6 s) | added 2026-11-28; needs >= 2.4 s |
| `alarm_held` | up and smiling, he holds the happy alarm up to the camera | added 2026-11-28; day |

Every new video needs at least 2 new shots and a new scenario (Chika, 2026-11-27; `prompts/animation.md` step 2): don't rebuild the
same wake/snooze/late/win sequence from this table. A story may need a shot that isn't here. Add `S.<name> = (u, d, k, t) => {...}` to `anim/lowpoly/index.html` by copying the closest
one (`pose({...})` sets every joint, `cam(...)` the camera, `mood(...)` the light), add it to `TILTS` if cards sit above his head,
and check it with `--snap` before building. Shots must depend only on the time arguments.

### Overlays (2D, on top of the 3D)
- `bubble`: `{"type": "bubble", "from": "group chat", "text": "where are you??", "side": "left|right", "at": 0.9, "x": 640, "y": 520}` — a chat message (added 2026-11-28).
- `card`: `{"type": "card", "label": "ALARM", "big": "6:00 AM", "accent": "orange|red|green", "at": 0.1, "x": 500, "y": 320}` — dark app-style card.
- `stamp`: `{"type": "stamp", "text": "LATE", "color": "red|green", "at": 0.8, "x": 650, "y": 470}` — slams on with a thud.
- `phone`: `{"type": "phone", "screen": "pushups|walk|shake|squats|grid", "from": 7, "to": 10, "total": 10, "x": 835, "y": 440, "scale": 0.6}` —
  `pushups` and `grid` are the real app screens (from the App Store screenshots); the others are drawn in the app's style.
- `chart`: `{"type": "chart", "title": "BEST TIME TO WAKE UP", "cols": ["FALL ASLEEP", "WAKE UP"], "rows": [["10:00 PM", "5:30 AM"], ["10:30 PM", "6:00 AM"]], "accent": "orange|red|green", "at": 0.1, "step": 0.55, "x": 540, "y": 760}` — a cheat-sheet card whose rows fill in one at a time (`step` seconds apart, a pop on each). Keep it up 4+ s (to carry it into the next beat, repeat it there with `"at": 0` and `"start"` = the rows already filled, so it continues instead of refilling; with `"start"` = all rows it just stays up). Added 2026-12-21 for `sleep_tips`.
- `tiles`: `{"type": "tiles", "names": ["math", "memory"], "ats": [0.1, 0.8]}` — real challenge tiles: memory, walking, matching, math, house_hunt, affirmation.
Keep overlays in the top third; the character is framed below them. Only show challenges and numbers the app really has.

## Voice and sound
- Voice: ElevenLabs, always the same voice (Chika, 2026-11-27): `elevenlabs_voice_id` and model pinned in `config.toml` `[animation]`. The key comes from `ELEVENLABS_API_KEY`, which the nightly
  scheduled task sets on the build command only (never commit it: this repo is public). `api.elevenlabs.io` must be allowed in
  claude.ai Settings > Capabilities > Allowed websites (Cowork sessions; the Claude Code environment's network secret does not reach
  them — found 2026-11-26). Without a voice the build makes a captions-only video, unless `--require-voice` is passed (the nightly
  run always passes it: captions-only animations are not posted).
- Music: an original lo-fi bed generated in `build.py` (no licence needed), ducked under the voice.
- Sound effects: smoke-alarm chirps, the phone alarm from `sounds/alarm/`, thuds on stamps, chimes on the win and the download card.

## The look (2026-12-12)

New videos use the pixelated PS1 look of the /low-poly skill: no `"render"` field in the spec (360x640 shown 3x with hard pixels,
box characters, vertex snapping, dither). `"render": "soft"` and `"clay"` (smooth rounded shapes) still exist in the code but
are not used: Chika asked for the pixel-cube look. At most 2 `phone` overlays per video; none is fine.

## Tests a spec can carry (2026-12-12)

`vdos anim-status` assigns these per video and `vdos anim-add` stores them, so the dashboard can say what works:
- `"music"`: a track id from `sounds/music/` (free-to-use, CC0, see `sounds/music/library.json`), `"none"` (no bed), or a built-in bed name.
- `"voice_id"`, `"voice_name"`, `"voice_settings": {"stability", "speed"}`: the ElevenLabs narrator for this video (`[animation.voices]` in `config.toml`).
- `"cta_style"`, `"cta_line"` (the last spoken line) and `"cta_card": {"title": [line 1, line 2], "bio": "LINK IN BIO"}`: the wording on the download card. The card's design does not change.
- `"theme"`: the caption look. `classic` (yellow, black outline), `bold` (big bold captions, two or three words at a time in the middle of the frame, starred words in yellow), `pop` / `clean` / `classic` / `paper` (outlined lines).
- `"hook_shape"`: claim, question, number, comparison, confession or imagine (a label for the dashboard).
The finished video is 30-60 seconds (14-20 beats).

## Background music

The build writes its own music; there is no music file. `anim/build.py` has five original lo-fi tracks (`sunday`,
`slow_morning`, `get_up`, `late_night`, `bright`: same instruments, different key, tempo and chords). By default the
track is picked from the video's id, so it changes from video to video but repeats now and then. To choose one, add
`"music": "<name>"` to the spec. The build prints which track it used.

## Themes, builds and sound effects (2026-11-28)

- **Theme**: `"theme"` in the spec (`classic`, `paper`, `clean`, `pop`): caption colours, card and stamp style, font. Captions are always outlined text with no background box (Chika, 2026-11-28).
  `build.py` picks one the last 3 videos didn't use and saves it; the download card is never themed.
- **Build**: `look` also has `tall` (0.9-1.08), `wide` (0.86-1.24), `headS` (0.9-1.2), `sleeves` long/short, `shorts`, `acc` none/headphones/scarf.
- **Places**: other sets stand far from the bedroom in the same scene (`BX` bus stop, `CX` classroom, `FZ` cafe); a shot poses him there, moves
  the camera and calls `setSky(...)`. Copy that pattern for a new place.
- **More places (2026-11-29)**: kitchen (`KX`,`KZ`), the flat downstairs (`NX`,`NZ`), the building front (`GX`,`GZ`). Extras with posable arms and faces: `mkExtra(...)` + `xPose(...)` (the roommate `mate`, the neighbour `nb`).
- **More places (2026-11-30)**: a library desk at night (`LX`,`LZ`, its own `deskLamp` light) and an office (`OX`,`OZ`; coworkers `cwA`/`cwB`/`cwC`, whiteboard texture `boardTex`).
- **More places (2026-12-01)**: an airport gate (`AX`,`AZ`; aircraft `jet`, the `suitcase` prop), a living room (`VX`,`VZ`; `livLamp`) and a restaurant (`RX`,`RZ`; friends `frA`/`frB`, `dinLamp`).
- **More places (2026-12-02)**: a front hallway (`HX`,`HZ`; `runShoes`, `hallLamp`), a park (`PX`,`PZ`; the `jogger` extra), the car-pool van `car` parked in the `building` set, and its interior (`WX`,`WZ`; friends `carA`/`carB`/`carC`). New sfx `honk`.
- **More places (2026-12-03)**: your mum's living room (`QX`,`QZ`; the `mum` extra, `mumLamp`) and an elevator (`EX`,`EZ`; the `nbr` neighbour, `floorMat` counter). Hero props: `toastM` (toast in the mouth), `shoeOff(true)` (left shoe in the hand, sock on the foot), `EAR` (arm pose, phone at the ear).
- **More places (2026-12-04)**: a train platform (`TX`,`TZ`; the `train` with sliding doors `setDoors(0..1)`, departure board `depMat`), the inside of the train (`IX`,`IZ`; the `pax` passenger, scenery `tinScn`) and a courtroom (`JX`,`JZ`; the `judge` extra with gavel and your phone as evidence, `courtLamp`). Hero prop: `keysH` (keys in the right hand).
- **More places (2026-12-05)**: a meeting room (`MRX`,`MRZ`; coworkers `mtA`/`mtB`, `meetCups`, `meetLamp`), a Saturday market (`MKX`,`MKZ`; the `vend` vendor with a crate, `mkGoods` for the full stalls, board texture `mkSignMat`) and a hilltop (`HLX`,`HLZ`; hikers `hkA`/`hkB`). Hero prop: `breadH` (a baguette in the right hand); `cafeCups` are the empties on the cafe counter.
- **More places (2026-12-06)**: a taxi (`TKX`,`TKZ`; the `cab` driver, meter textures `fareTex`, scenery `taxiScn`), a dentist's reception (`DNX`,`DNZ`; the `recep` extra, `dentLamp`, clock `dentClkMat`), the school gate (`SGX`,`SGZ`; gate leaves `gateL`/`gateR`, schoolkids `sk1`/`sk2`) and the school office (`SOX`,`SOZ`; the `secy` secretary, `soLamp`, clock `soClkMat`). `kid` is your kid: a 0.62-scale extra in the scene root (world coordinates) with a backpack and a pink `kid.slip`. Hero prop: `billH` (a bill in the right hand).
- **More places (2026-12-07)**: a cinema (`CNX`,`CNZ`; seated extras `cnA`-`cnD` via `seatLegs`, screen light `cinLamp`, phone light `cinGlow`), a street crossing (`CWX`,`CWZ`; `cwCar`, signal `walkMat`/`stopMat`, the `ped` extra), the break room at work (`VNX`,`VNZ`; `vendLamp`) and a breakfast table (`BFX`,`BFZ`; `bfLamp`, `bfSteam`). Hero props: `popH` (popcorn), `barH` (snack bar), `forkH`, `panH` + `panEgg` (frying pan).
- **More places (2026-12-08)**: an outdoor basketball court (`BKX`,`BKZ`; friends `bkA`/`bkB`, the world ball `bkBall`, hero prop `ballH`), a bathroom (`BTX`,`BTZ`; `bathLamp`, hero prop `brushM`: toothbrush in the mouth), the inside of a bus (`BIX`,`BIZ`; seated passengers `bsA`-`bsD`, scenery `busScn`, `busStraps`, `busLamp`) and the coffee corner of the break room (`potW` glass pot with `potFill`, `coffStream`, `coffDrip`, `coffLamp`).
- **More places (2026-12-09)**: an interview room (`IVX`,`IVZ`; interviewers `ivA`/`ivB`, clock `ivClkMat`, `ivLamp`; `ivFront` is the front wall with the door, shown only in the reverse shot), its lobby (`LBX`,`LBZ`; candidates `cdA`/`cdB`/`cdC`, clock `lobClkMat`, `lobLamp`) and your street on bin day (`TRX`,`TRZ`; the garbage truck `gtruck` with the `binman` collector on its rear step, your wheelie bin `binW` with `binLid`, `binBags`, `bagsPile`, and `flies`).
- **More places (2026-12-10)**: an alarm-clock shop (`CKX`,`CKZ`; the `shopK` cashier, `mkClock(...)` builds an alarm clock, `retBox` the box of returns, hero prop `clockH`, the nightstand's `clocks4`), a video call (`VCX`,`VCZ`; coworkers `vcA`/`vcB`/`vcC` stand in boxes behind a dark front mask, rows staggered in depth; `vcOffT` your dark tile, `vcRing` the green speaking frame) and a desk at home (`HDX`,`HDZ`; `hdLamp`, `hdGlow`, webcam light `hdLed`). Hero props: `blanketH` (a blanket round the shoulders), `lapB` + `lapGlow` (the laptop in bed).
- **More places (2026-12-11)**: your front doorstep (`DSX`,`DSZ`; the door leaf `dsLeaf` swings inward, `dsSlip` the missed-delivery slip, the `cour` courier with `cour.par`), a parcel depot (`POX`,`POZ`; clerk `poK`, queue `pq1`-`pq3`, `poLamp`) and the wardrobe corner (`WRX`,`WRZ`; `pileG` the pile on The Chair, `wrLamp`). Hero props: `parcelH` (a parcel in both arms), `slipH` (the slip), `shirtH` and `hangerH` (a shirt / a shirt on a hanger in the right hand; call `hang(prop, aR.h)` after `pose()` so it hangs straight down). `mkParcel(...)` builds a parcel.
- **More places (2026-12-12)**: a hotel breakfast room (`HBX`,`HBZ`; the `hbS` waiter with `hbS.tray`, guests `hbG1`/`hbG2`, `hbFood` for the full buffet, `hbClosed` the CLOSED card, clock `hbClkMat`, `hbLamp`), a hotel corridor (`HCX`,`HCZ`; door leaf `hcLeaf`, the `hcDnd` hanger, the `hkp` housekeeper, `hcLamp`), a lecture hall (`LHX`,`LHZ`; students `lhS[]`, the `prof`, clock `lhClkMat`, `lhMug`, `lhLamp`) and the campus quad (`QDX`,`QDZ`; tower clock `qdClkMat`, students `qdS1`/`qdS2`). Hero prop: `plateH` (a plate held in front, `plateFood` on it). These sets use `flatTex` wood so a dark `look.wood` cannot turn them black.
- **`"ring": true`** on a beat plays the phone alarm through it (for shots not in the built-in ringing list).
- **Sound effects**: a beat's `"sfx": [{"name": "bus", "at": 0.0, "dur": 2.8, "vol": 1}]`. Names: `whoosh`, `pop`, `ding`, `bell`, `bus`,
  `steps`, `scratch`, `sad`, `tick`, `flop`, `sparkle`, `thud`, `honk` (all synthesised in `build.py`). Cuts get a whoosh and cards a pop automatically.
- **Music level**: `music_gain` in `config.toml` `[animation]` (0.48; ducked to half under the voice).
- **Voice**: `elevenlabs_stability` in `config.toml` (1.0 = steadiest, calmest).

## Clay look (2026-11-29, the default for new videos) and more challenge screens

- `"render": "clay"`: everything `soft` does, plus rounder capsule shapes, small wide-set dot eyes, lighter cheeks, ACES filmic tone mapping, a rim
  light, deeper nights, and in `build.py` a soft bloom and a little contrast. Modelled on the Renno video Chika uploaded ("It all comes down to
  willpower": matte toy-like figures, navy night bedroom with a warm glow, peach sunrise exteriors, small italic serif captions, app screens
  floating centre-top, prop close-ups). Copy the look, not their character, shots or logo.
- `phone` screens: `pushups` and `grid` are real screenshots; `walk`, `shake`, `squats`, `stairs`, `67` are counter rings; `math`, `typing`,
  `unscramble`, `memory`, `tap_pattern`, `matching`, `cups`, `barcode`, `house_hunt`, `affirmation` are drawn in the app's style (`task_screen`).
- Captions: "unsnooze" is capitalized automatically.

## Soft look and quiet captions (2026-11-28, modelled on a Renno video Chika likes; approved, now the default for new videos)

- `"render": "soft"` in the spec: every box gets rounded edges and smooth shading, textures are drawn clean (no pixel noise), faces are
  round dot eyes and simple mouths, the key light casts soft shadows, frames render at 720x1280 and get a gentle vignette. Without it
  the build is the pixelated PS1 look, unchanged. All shots work in both.
- `"theme": "serif"` (picked automatically with `render: soft`): captions in small italic serif, white with one accent word, the whole
  line at once; `"cap_pos": "top"` on a beat draws it large at the top (the hook). `card` overlays become bare text (small label + big value).
- The ending is always the original download card. A per-video end card was tried once and Chika rejected it (2026-11-28); `"end"` in a spec is ignored.
- `"voice_sep": " "`: the one-take voice read joins the lines with a space (flowing short lines) instead of a pause after each.
