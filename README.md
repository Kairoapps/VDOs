# VDOs

Makes two low-poly animated Unsnooze videos every night and posts them through Buffer to TikTok, Instagram Reels,
YouTube Shorts and the Facebook Page: one in the morning, one at night. Animations only (since 2026-12-12).

## How it works

**Claude's nightly cloud run** (12:00am ET, `prompts/daily-run.md`; no laptop needed):
1. pulls every post's numbers from Buffer and scores them,
2. writes, voices and renders two new animations (`prompts/animation.md`, `anim/`), each one testing a different mix of
   music, voice, call to action, caption look, hook type and length,
3. schedules them for today (a morning time and a night time, at least 3 hours apart) with 2-4 hashtags and a short
   description, both chosen as tests,
4. rebuilds and republishes the dashboard.

Dashboard: https://claude.ai/artifact/LHT3nppU4oZTC9zEWMbrFk — views, likes, comments and shares per channel, and what is
working or not (posting time, hashtags, description, music, voice, call to action...). Refreshed every night.

## Folders

| Folder | What's in it |
|---|---|
| `anim/` | the animation builder (three.js scene, shot library, `build.py`) |
| `sounds/alarm/` | alarm sounds used in the videos |
| `sounds/music/` | free-to-use background music (CC0, sources in `library.json`) |
| `references/` | the Unsnooze website facts and style notes |
| `prompts/` | instructions for the nightly run |
| `work/anim/` | every video's script (`spec.json`), voice takes and contact sheet |
| `reports/` | the dashboard |
| `config.toml` | posting times, the hashtag pool, description styles, voices, calls to action, music |

## What gets tested

- **Every post:** morning and night posting times, 2-4 hashtags from a pool, description style and emoji count.
- **Every video:** background music (library track, built-in bed, or none), narrator voice, call to action, caption look,
  hook type, length (30-60 s).
New options are tried first; once each has a few videos, choices lean 60% toward what scores best and keep testing the rest.

Details: [docs/how-it-works.md](docs/how-it-works.md).
