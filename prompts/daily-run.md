# VDOs daily run (cloud, 12:00am ET)

Runs entirely in Claude's cloud — Chika's Mac does not need to be on. Don't stop to ask questions; make the best call, keep going, note it in the summary.

**Where things live**
- GitHub `Kairoapps/VDOs` (public) `main`: code, raw clips (`media/raw/`, Git LFS, uploaded by the Mac), sounds, references, the database (`data/ledger.sqlite`), edits (`work/`), reports.
- Branch `publish`: the rendered videos Buffer downloads (`https://raw.githubusercontent.com/Kairoapps/VDOs/publish/<file>`).
- It runs at midnight Eastern and schedules the day that just started (`vdos plan` defaults to today in Eastern time). This run renders new clips, schedules Buffer, then saves the database/edits back to `main`.

## 0. Setup

1. `add_repo` owner `Kairoapps`, repo `VDOs`, access `push`, then clone **without downloading media**:
   `GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch -b main https://github.com/Kairoapps/VDOs vdos && cd vdos` (main only: the publish branch is large)
2. `pip install -q --break-system-packages pillow numpy` (ffmpeg, Node, Chrome and Python 3.11+ are already there).
3. `export VDOS_ROOT=$PWD` and run every command below from the repo as `python3 -m vdos …`. Always add `--no-git` to `ingest`, `retire` and `weekly` (saving happens in step 6).

## 1. New clips: ingest, edit, render

```
python3 -m vdos pending-raw          # new clips in media/raw (Mac, LFS) or media/inbox (web uploads, plain git)
git lfs pull -I "<the media/raw paths, comma-separated>"   # skip if only media/inbox files
python3 -m vdos ingest --no-git
python3 -m vdos prep --skip-transcribe
```
For each newly prepped clip (oldest first, at most 12 — edit every new upload in the same night when you can): read `work/<clip>/context.md`, look at 6–10 frames spread across `work/<clip>/frames/` (Read them), find the frame where the challenge completes, and write `work/<clip>/edit.json` following `prompts/edit-clip.md` exactly (cuts, `dismiss_at`, `angle`, titles for `gotta` / `pov` / `crashing_out` with different emoji counts, `bed` alarm). Also read `references/` first.
`variants` picks each version's sound and speed level weighted by what has performed; don't override them. The on-screen CTA is off (`[cta] modes = ["none"]` since 2026-11-25), so new versions have no green "comment UNSNOOZE" text.
Then pull what rendering needs and render:
```
git lfs pull -I "media/raw/<clip files you edited>"
python3 -m vdos variants <clip>      # once per edited clip (3 versions each)
```
If the weekly review left `work/<clip>/more.json` (`{"n": 2}`), pull that clip's raw file, run `python3 -m vdos variants <clip> -n 2`, and rename the file to `more.done-<date>.json`.

## 1b. Tonight's animation

Follow `prompts/animation.md`: write TWO new animated stories (Chika, 2026-11-29: animations never repeat, so both of the day's animation slots need a new one), build each with `anim/build.py`, check the sheets, `vdos anim-add` each.
(3 slots a day, 2 of them animations — Chika, 2026-11-28: back to 3 from 4.) If the build can't be made right, skip it and carry on.

## 2. Publish videos for Buffer

```
python3 -m vdos publish
```
This rebuilds the `publish` branch with every active version plus any video with a post still pending, and drops retired ones. `missing` in the output must be empty for anything you're about to schedule; if a needed file is missing, pull its raw clip and re-render that clip.

## 3. Sync with Buffer

Buffer org `6acd0dec0ee270b5947c74de` ("My organization"); channel IDs are in `config.toml` `[buffer]`.
1. `list_posts` with `dueAt.start` = 40 days ago, `includeMetrics: true`, `first: 100`, paging with `after`. Save each page's raw JSON to `work/buffer/posts-<n>.json`; run `python3 -m vdos sync-buffer work/buffer/posts-<n>.json`.
2. `python3 -m vdos retire --no-git`.

## 4. Plan and schedule today

```
python3 -m vdos plan
```
Every `video_url` must answer 200 (`curl -sI`) before you use it. Slots stay between 8:00am and 9:00pm Eastern (config). The plan has **3 slots, 2 of them animations (Chika, 2026-11-28: back to 3 from 4; `"kind": "animation"`; the plan's `animations` field shows planned/ready), and every slot goes to TikTok + Instagram Reels + Facebook Page Reels + YouTube Shorts = 3 posts a day per platform.** If `animations.planned` is less than 2, say so in the summary (not enough animations were ready). No slideshows (dropped 2026-11-25). Post each slot only to the platforms in its `platforms` list. `plan` still checks Buffer's rolling-24h limits (`platform_daily_max`; the plan's `limits` field shows any platform that got fewer slots); if a post fails with "daily posting limit", don't retry it. Schedule only today and skip if today is already scheduled.

Captions in Chika's voice (`prompts/voice.md`, `references/style.md`), using the slot's `summary`, `topic`, `format`, `angle`, `caption_text` (the on-screen title; echo it, don't just repeat it). **Each slot is a caption test — follow it exactly, on every platform in the slot:**
- **First line on every platform: "Download the Unsnooze app"** (its own line, at the very start of the caption/description; not counted in `post_emoji`). Then the caption.
- `post_caption_style`: `hook_cta` / `relatable` / `question` (definitions in `prompts/voice.md`).
- `post_emoji`: exactly that many emojis in the caption text (`0`, `1`, or `2-3`), hashtags not counted.
- Hashtags: use the slot's `hashtags` exactly (3–5 tags, already chosen) — don't add, drop or swap any, so the hashtag test stays clean.
- Never ask people to comment "UNSNOOZE" (or any keyword) in a caption — dropped 2026-11-25. If a slot's `cta` is ever not `none` (an old version), say so in the summary.
Per platform:
- **Instagram:** "Download the Unsnooze app", then the caption in the slot's style, then the hashtags. `hook_cta` uses the soft CTA ("unsnooze makes you actually get up. link in bio").
- **TikTok:** "Download the Unsnooze app", then one punchy line in the slot's style + hashtags. **Never set `metadata.tiktok.title`** (Chika, 2026-11-26: a TikTok title hides the "Download the Unsnooze app" line of the description). Only send `metadata.tiktok.isAiGenerated` (animation slots, see `prompts/animation.md`).
- **YouTube Shorts:** no real title (Chika, 2026-11-26). Buffer requires one, so `metadata.youtube.title` is exactly "Download the Unsnooze app" on every Short; `categoryId` "22"; description starts with "Download the Unsnooze app", then a line in the slot's style (emoji count from `post_emoji`) + the hashtags.
- **Facebook Page (Reel):** the same caption as Instagram ("Download the Unsnooze app" first, slot's style, line breaks, then the hashtags in the same text — Reels have one description field, no title). Buffer channel `facebook` in `config.toml`.

`create_post` per platform: `mode: "customScheduled"`, `dueAt` = slot `scheduled_at`, `schedulingType: "automatic"`, `assets: [{"video": {"url": <video_url>}}]`, Instagram `metadata.instagram = {"type": "reel", "shouldShareToFeed": true}`, Facebook `metadata.facebook = {"type": "reel"}`. Retry a failed create once, then record it as `"status": "error"`.

Write `work/buffer/created-<date>.json` (`{"slots": [{"variant_id", "scheduled_at", "time_slot", "hashtag_set", "post_caption_style", "post_emoji", "posts": [{"platform", "channel_id", "buffer_post_id", "caption", "status"}]}]}`) and run `python3 -m vdos record work/buffer/created-<date>.json`.

## 5. Notify + dashboard

```
python3 -m vdos alerts --ack
python3 -m vdos dashboard
```
If `notify` is true, one push notification: inventory ("X days of clips left — record ~N, best: <shot_list>") when `heads_up`/`urgent`/`empty`, clips retired / made evergreen, failed posts. If `urgent`/`empty` and no "Record clips (VDOs)" event in the next 3 days, add a 45-min Google Calendar event on the next free evening with the shot list.
Publish `reports/dashboard.html` to the dashboard artifact with publish_files (as index.html; slug in `reports/dashboard_artifact.txt`, base_version from get_artifact). Always republish to that slug, never create a new one.

## 6. Save

```
python3 -m vdos cloud-save -m "daily run <date>"
```
(commits `data/`, `work/`, `reports/`, `sounds/`, `config.toml` to `main` and pushes; it never touches LFS media.) If the push is rejected, `git pull --rebase` and push again.

## 7. Summary

3–5 lines: posts scheduled (times, clips, which slots are animations, which went to YouTube; Facebook included), tonight's animation (concept, voice: elevenlabs or captions only, or why it was skipped), clips edited/rendered, failures, inventory level. Send it as a push notification too.
