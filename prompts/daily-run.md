# VDOs daily run (cloud, 12:00am ET)

Game engine (Chika, 2026-12-31: "I like all these, lets follow this game base format from now on"). Every night this run makes the
day's new low-poly game videos: mostly play-along games (`prompts/playalong.md`), plus a pause game (`prompts/pausegame.md`), schedules them in Buffer for the day that just started (morning,
midday and night; Chika, 2026-12-31: "up posting back up to 3 times per day"), pulls the latest numbers from Buffer, and rebuilds the dashboard. It runs entirely in Claude's cloud.
Don't stop to ask questions; make the best call, keep going, note it in the summary.

**Where things live**
- GitHub `Kairoapps/VDOs` (public) `main`: code, `anim/` (the animation builder), `sounds/` (alarm sounds + the free music
  library), `references/`, the database (`data/ledger.sqlite`), specs and voice takes (`work/anim/`), the dashboard (`reports/`).
- Branch `publish`: the finished videos Buffer downloads (`https://raw.githubusercontent.com/Kairoapps/VDOs/publish/<file>`).

## 0. Setup
1. `add_repo` owner `Kairoapps`, repo `VDOs`, access `push` (skip if the tool isn't there and the repo is already attached), then
   `GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch -b main https://github.com/Kairoapps/VDOs vdos && cd vdos`
2. `pip install -q --break-system-packages pillow numpy`
3. `export VDOS_ROOT=$PWD`; run every command below from the repo as `python3 -m vdos …`.

## 1. Pull the numbers from Buffer first
Buffer org `6acd0dec0ee270b5947c74de`; channel ids are in `config.toml` `[buffer]`.
1. `list_posts` with `dueAt.start` = 45 days ago, `includeMetrics: true`, `first: 100`, `sort` dueAt desc, paging with `after`
   until `hasNextPage` is false. Each page is too big to print: the tool saves it to a file. Write each page's JSON object
   (`{"edges": [...], "pageInfo": {...}}`) to `work/buffer/posts-<n>.json` (delete the old `posts-*.json` first) and run
   `python3 -m vdos sync-buffer work/buffer/posts-<n>.json`. If posts were deleted in Buffer by hand (a scheduled post from
   `work/buffer/created-*.json` that Buffer no longer lists), add `--deleted <id>,<id>` so the engine stops counting them.
2. `python3 -m vdos retire` (animations that have aired leave the library: each one posts once).
3. `python3 -m vdos review` — scores every post, updates what the planner leans toward, rebuilds `reports/dashboard.html`,
   and prints `summary`, `working`, `not_working`. Read them: they are the brief for tonight's videos (step 2) and go in the
   push notification.

## 2. Tonight's games
`python3 -m vdos anim-status` says how many to make (`make_tonight`: 3 minus what is already scheduled ahead for today, so it can be
0-3) and which game each one is: `play_<game>` → `prompts/playalong.md` + `anim/playalong.py`; `pause_<kind>` → `prompts/pausegame.md` +
`anim/pausegame.py`. Write a new spec for each, build it, check the sheets, add each with `vdos anim-add`. No voice and no ElevenLabs key are
needed. If one can't be made right in 3 rebuilds, skip it and say so (that day then has one post).

## 3. Publish
`python3 -m vdos publish` — `missing` must be empty for anything you are about to schedule.

## 4. Plan and schedule today
`python3 -m vdos plan` returns **the day's open slots (3 minus the posts already scheduled ahead): a morning, a midday and a night time, each at least 3 hours apart**, each going to TikTok +
Instagram Reels + YouTube Shorts + Facebook Page Reels. Posts already scheduled ahead for today stay as they are; an empty list means today is full. Every `video_url` must answer 200.
If `shortfall` is not 0, fewer than three new animations were ready: schedule what there is, never a repeat.

Each slot is a test; follow it exactly on every platform:
- `hashtags`: the 3-5 tags the plan picked, exactly those, after the description. Record `hashtag_set` as given.
- `description_style` and `post_emoji`: write the description per `prompts/voice.md`. Short and simple. **It does not have to
  say "Download Unsnooze"** (Chika, 2026-12-12); only the `download` style starts that way.
- Descriptions don't ask people to comment (see "Posting notes" in `prompts/pausegame.md`). Never promise to send or DM anything.

Per platform (`create_post`: `mode: "customScheduled"`, `dueAt` = the slot's `scheduled_at`, `schedulingType: "automatic"`,
`assets: [{"video": {"url": <video_url>}}]`; set `isAiGenerated: true` where the platform has it):
- **TikTok:** description + hashtags on one line. Never set `metadata.tiktok.title`.
- **Instagram:** `metadata.instagram = {"type": "reel", "shouldShareToFeed": true}`; description, blank line, hashtags.
- **Facebook:** `metadata.facebook = {"type": "reel"}`; same text as Instagram.
- **YouTube Shorts:** `metadata.youtube = {"type": "short", "title": <the video's hook, max 90 characters>, "categoryId": "22"}`;
  description, blank line, hashtags.
Retry a failed create once, then record it as `"status": "error"`. If a post fails with "daily posting limit", don't retry.

Write `work/buffer/created-<date>.json` (`{"slots": [{"variant_id", "scheduled_at", "time_slot", "hashtag_set",
"post_caption_style", "post_emoji", "posts": [{"platform", "channel_id", "buffer_post_id", "caption", "status"}]}]}`) and run
`python3 -m vdos record work/buffer/created-<date>.json`.

## 5. Dashboard
`python3 -m vdos dashboard` (again, so it shows today's schedule), then republish `reports/dashboard.html` to the existing
dashboard artifact (id in `reports/dashboard_artifact.txt`; read it first, then publish to the same URL; never create a new one).

## 6. Save
`python3 -m vdos alerts --ack`, then `python3 -m vdos cloud-save -m "daily run <date>"`. If the push is rejected,
`git pull --rebase` and push again. Never write a key or secret to any file (the repo is public).

## 7. Summary + push notification (always)
4-6 lines: the three posts (times, titles, platforms), what each video tested (game kind, its settings, length,
hashtags, description style), the `summary` line from `vdos review` (7-day views/likes/comments, what is working and what
isn't), anything that failed or was skipped.
