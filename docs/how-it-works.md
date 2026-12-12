# How it works

Everything runs in one nightly scheduled task ("VDOs daily posting (cloud)"); its steps are in `prompts/daily-run.md`.

## Commands (`python3 -m vdos …`)
| Command | What it does |
|---|---|
| `sync-buffer <file>` | reads a saved Buffer `list_posts` page: post status + views, likes, comments, shares, saves, watch time |
| `retire` | animations whose post went out leave the library (each posts once) |
| `review` | scores posts, updates the weights the planner follows, rebuilds `reports/dashboard.html`, prints what is working |
| `anim-status` | what each of tonight's two videos should test + scenarios already used |
| `anim-add <mp4>` | adds a finished animation (reads its tests from the `spec.json` next to it) |
| `publish` | puts the videos Buffer needs on the `publish` branch |
| `plan` | today's two slots: times, hashtags, description style |
| `record <file>` | stores the Buffer posts that were created |
| `dashboard` | rebuilds the dashboard only |
| `alerts --ack` | failed posts since the last run |
| `cloud-save` | commits and pushes the database, specs, reports, sounds and `anim/` |

## Scoring
A post is ranked against the other posts on its own platform (percentile): views 40%, average watch time 30% (Instagram and
TikTok report it), shares + saves 15%, comments 15%. A video's score is the mean over its platforms, taken when the posts are
about 5 days old (at least 2). An option is "trusted" after 4 videos.

## How choices are made
For every test (posting time, hashtag count, each hashtag, description style, emoji count, music, voice, call to action,
caption look, hook type, length): options with fewer than 4 videos are picked first, least-used first. Once every option of a
test is trusted, 60% of choices follow the scores and 40% keep exploring. Settings: `config.toml` `[analysis]`.

## History
Until 2026-12-12 the engine also posted first-person skit clips (3 posts a day, a weekly review task, a clip uploader). Chika
dropped those: animations only, 2 posts a day, a daily review. The old posts stay in the database and in the channel totals.
