"""Daily review: score every post, rank each thing under test, update the weights the planner follows.

Runs every night (`vdos review`) right after the Buffer sync, so the dashboard and tomorrow's choices use today's numbers.
"""
from __future__ import annotations

import json
import statistics
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from . import config, db

# What is tested, in dashboard order: (key, title, what it means).
DIMENSIONS = [
    ("time_slot", "Posting time", "Eastern time the video went out"),
    ("daypart", "Morning vs night", "posts before noon vs after"),
    ("weekday", "Day of the week", ""),
    ("hashtag_count", "Number of hashtags", "2, 3 or 4 per post"),
    ("post_caption_style", "Description style", "the line above the hashtags"),
    ("post_emoji", "Emojis in the description", ""),
    ("music", "Background music", "library track, the built-in bed, or none"),
    ("voice", "Voice", "ElevenLabs narrator"),
    ("cta_style", "Call to action", "last spoken line + download card wording"),
    ("look", "Caption look", "how the on-screen words are drawn"),
    ("hook_shape", "Hook type", "how the first line is built"),
    ("length", "Length", "seconds"),
    ("subject", "Subject", "what the video is about (wake-up story, benefits of waking early, a feature, one challenge...)"),
]
SCORE_WEIGHTS = {"views": 0.4, "watch": 0.3, "shares_saves": 0.15, "comments": 0.15}
PLATFORMS = ["instagram", "tiktok", "youtube", "facebook"]


def _pct(values: list[float], v: float) -> float:
    if not values:
        return 50.0
    return 100.0 * (sum(1 for x in values if x < v) + 0.5 * sum(1 for x in values if x == v)) / len(values)


def _watch_pct(raw_json: str | None, duration: float | None) -> float | None:
    """Average watch time as a share of the video's length (Buffer reports it for Instagram and TikTok only)."""
    if not raw_json or not duration:
        return None
    try:
        for x in json.loads(raw_json) or []:
            if x.get("type") == "averageTimeWatched" and x.get("value") is not None:
                return min(1.5, float(x["value"]) / float(duration))
    except (ValueError, TypeError, AttributeError):
        return None
    return None


def length_bucket(s: float | None) -> str:
    if s is None:
        return "?"
    return "under 30s" if s < 30 else "30-40s" if s < 40 else "40-50s" if s < 50 else "50-60s" if s <= 60 else "over 60s"


def all_posts(con) -> list[dict]:
    """Every sent post with its latest numbers (animations and the older skit clips)."""
    rows = con.execute(
        """SELECT p.id, p.platform, p.slot_id, p.external_url, p.sent_at, s.scheduled_at, s.time_slot, s.hashtag_set, s.variant_id,
                  s.post_caption_style, s.post_emoji, v.clip_id, v.caption_text, v.duration_s, v.sound_type, v.sound_id, v.cta_mode,
                  v.caption_style, v.hook_type, c.topic, c.angle,
                  m.views, m.likes, m.comments, m.shares, m.saves, m.reach, m.raw_json, m.age_days
           FROM posts p JOIN slots s ON s.id=p.slot_id JOIN variants v ON v.id=s.variant_id JOIN clips c ON c.id=v.clip_id
           LEFT JOIN metrics m ON m.post_id=p.id AND m.pulled_at=(SELECT MAX(pulled_at) FROM metrics WHERE post_id=p.id)
           WHERE p.status='sent'""").fetchall()
    out = []
    for r in rows:
        d = dict(r)
        for k in ("views", "likes", "comments", "shares", "saves"):
            d[k] = d[k] or 0
        d["watch"] = _watch_pct(d.pop("raw_json"), d["duration_s"])
        d["animation"] = d["topic"] == "animation"
        out.append(d)
    return out


def scored_videos(con, days: int = 60) -> list[dict]:
    """One row per animation video (a slot = the same video on every platform) with a 0-100 score.
    A post is scored against the other posts on its own platform (percentile), so a small channel counts as much as a big one."""
    cfg = config.load()
    tz = ZoneInfo(cfg["posting"]["timezone"])
    early = cfg["analysis"]["early_age_days"]
    since = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    posts = [p for p in all_posts(con) if p["animation"] and p["scheduled_at"] >= since and (p["age_days"] or 0) >= early * 0.8]
    by_platform = defaultdict(list)
    for p in posts:
        v = p["views"]
        p["ss_rate"] = (p["shares"] + p["saves"]) / v if v else 0
        p["c_rate"] = p["comments"] / v if v else 0
        by_platform[p["platform"]].append(p)
    for rows in by_platform.values():
        vs, sr, cr = [r["views"] for r in rows], [r["ss_rate"] for r in rows], [r["c_rate"] for r in rows]
        wr = [r["watch"] for r in rows if r["watch"] is not None]
        for r in rows:
            parts = [(SCORE_WEIGHTS["views"], _pct(vs, r["views"])), (SCORE_WEIGHTS["shares_saves"], _pct(sr, r["ss_rate"])),
                     (SCORE_WEIGHTS["comments"], _pct(cr, r["c_rate"]))]
            if r["watch"] is not None and len(wr) > 1:
                parts.append((SCORE_WEIGHTS["watch"], _pct(wr, r["watch"])))
            r["score"] = sum(w * x for w, x in parts) / sum(w for w, _ in parts)
    slots = defaultdict(list)
    for p in posts:
        slots[p["slot_id"]].append(p)
    out = []
    for sid, rows in slots.items():
        r0 = rows[0]
        when = datetime.fromisoformat(r0["scheduled_at"].replace("Z", "+00:00")).astimezone(tz)
        tags = [t for t in (r0["hashtag_set"] or "").split() if t.startswith("#")]
        watch = [r["watch"] for r in rows if r["watch"] is not None]
        out.append({
            "slot_id": sid, "variant_id": r0["variant_id"], "clip_id": r0["clip_id"], "scheduled_at": r0["scheduled_at"],
            "date": when.date().isoformat(), "title": r0["caption_text"] or r0["variant_id"],
            "score": statistics.mean(r["score"] for r in rows),
            "views": {r["platform"]: r["views"] for r in rows}, "total_views": sum(r["views"] for r in rows),
            "likes": sum(r["likes"] for r in rows), "comments": sum(r["comments"] for r in rows),
            "shares": sum(r["shares"] + r["saves"] for r in rows),
            "watch": round(100 * statistics.mean(watch)) if watch else None,
            "urls": {r["platform"]: r["external_url"] for r in rows if r.get("external_url")},
            "tags": tags, "duration_s": r0["duration_s"],
            # the things under test
            "time_slot": r0["time_slot"] or when.strftime("%H:%M"), "daypart": "morning" if when.hour < 12 else "night",
            "weekday": when.strftime("%A"), "hashtag_count": f"{len(tags)} tags" if tags else "older set",
            "post_caption_style": r0["post_caption_style"] or "older", "post_emoji": r0["post_emoji"] or "older",
            "music": r0["sound_type"] or "builtin", "voice": r0["sound_id"] or "Jack John", "cta_style": r0["cta_mode"] or "link_in_bio",
            "look": r0["caption_style"] or "serif", "hook_shape": r0["hook_type"] or "claim", "length": length_bucket(r0["duration_s"]),
            "subject": r0["angle"] if r0.get("angle") and r0["angle"] not in ("animation", "challenge", "sus", "multi_challenge") else "wake_struggle",
        })
    return sorted(out, key=lambda s: s["scheduled_at"])


def _summ(groups: dict, min_n: int) -> list[dict]:
    rows = [{"value": k, "n": len(v), "median": round(statistics.median(x["score"] for x in v), 1),
             "avg_views": round(statistics.mean(x["total_views"] for x in v)), "enough": len(v) >= min_n} for k, v in groups.items()]
    return sorted(rows, key=lambda r: (not r["enough"], -r["median"]))


def rank(videos: list[dict]) -> dict[str, list[dict]]:
    min_n = config.load()["analysis"]["min_posts_per_value"]
    res = {}
    for dim, _, _ in DIMENSIONS:
        g = defaultdict(list)
        for s in videos:
            g[s[dim]].append(s)
        res[dim] = _summ(g, min_n)
    g = defaultdict(list)
    for s in videos:
        for t in s["tags"]:
            g[t].append(s)
    res["hashtag"] = _summ(g, min_n)
    return res


def update_weights(con, ranking: dict) -> None:
    exploit = config.load()["analysis"]["exploit_share"]
    now = db.now_iso()
    for dim, rows in ranking.items():
        if not rows:
            continue
        qual = [r for r in rows if r["enough"]]
        denom = sum(max(1.0, r["median"]) ** 2 for r in qual)
        con.execute("DELETE FROM weights WHERE dimension=?", (dim,))
        for r in rows:
            w = (1 - exploit) / len(rows) if qual else 1.0 / len(rows)
            if qual and r["enough"]:
                w += exploit * max(1.0, r["median"]) ** 2 / denom
            con.execute("INSERT INTO weights(dimension, value, weight, median_score, n, updated_at) VALUES (?,?,?,?,?,?)",
                        (dim, r["value"], round(w, 4), r["median"], r["n"], now))


def verdicts(ranking: dict) -> dict:
    """What is working and what is not: for every test with at least two trusted options, the best and the worst."""
    titles = {k: t for k, t, _ in DIMENSIONS} | {"hashtag": "Hashtag"}
    good, bad, early = [], [], []
    for dim, rows in ranking.items():
        ok = [r for r in rows if r["enough"]]
        if len(ok) >= 2 and ok[0]["median"] - ok[-1]["median"] >= 5:
            good.append({"test": titles[dim], **ok[0]})
            bad.append({"test": titles[dim], **ok[-1]})
        elif rows:
            early.append({"test": titles[dim], "options": len(rows), "need": max(0, 2 - len(ok))})
    return {"working": sorted(good, key=lambda r: -r["median"]), "not_working": sorted(bad, key=lambda r: r["median"]), "too_early": early}


def channel_totals(posts: list[dict], days: int | None) -> list[dict]:
    now = datetime.now(timezone.utc)
    out = []
    for plat in PLATFORMS + ["all"]:
        rows = [p for p in posts if (plat == "all" or p["platform"] == plat)
                and (days is None or (p["sent_at"] or p["scheduled_at"]) >= (now - timedelta(days=days)).isoformat())]
        v = sum(p["views"] for p in rows)
        out.append({"platform": plat, "posts": len(rows), "views": v, "likes": sum(p["likes"] for p in rows),
                    "comments": sum(p["comments"] for p in rows), "shares": sum(p["shares"] + p["saves"] for p in rows),
                    "avg_views": round(v / len(rows)) if rows else 0,
                    "engagement": round(100 * sum(p["likes"] + p["comments"] + p["shares"] + p["saves"] for p in rows) / v, 2) if v else 0})
    return out


def daily_series(posts: list[dict], days: int = 30) -> list[dict]:
    """Views by the day a video was posted (Eastern), per platform, for the trend chart."""
    tz = ZoneInfo(config.load()["posting"]["timezone"])
    today = datetime.now(tz).date()
    out = {(today - timedelta(days=i)).isoformat(): {p: 0 for p in PLATFORMS} | {"posts": 0} for i in range(days - 1, -1, -1)}
    for p in posts:
        d = datetime.fromisoformat((p["sent_at"] or p["scheduled_at"]).replace("Z", "+00:00")).astimezone(tz).date().isoformat()
        if d in out and p["platform"] in PLATFORMS:
            out[d][p["platform"]] += p["views"]
            out[d]["posts"] += 1
    return [{"date": d, **v} for d, v in out.items()]


def review(write: bool = True) -> dict:
    """Score, rank, update the planner's weights. Returns everything the dashboard shows."""
    with db.tx() as con:
        posts = all_posts(con)
        videos = scored_videos(con)
        ranking = rank(videos)
        if write:
            update_weights(con, ranking)
        failed = [dict(r) for r in con.execute(
            """SELECT p.platform, p.error, s.variant_id, s.scheduled_at FROM posts p JOIN slots s ON s.id=p.slot_id
               WHERE p.status='error' AND s.scheduled_at >= ?""", ((datetime.now(timezone.utc) - timedelta(days=7)).isoformat(),))]
        scheduled = con.execute("SELECT COUNT(*) n FROM posts WHERE status='scheduled'").fetchone()["n"]
        stock = con.execute("""SELECT COUNT(*) n FROM clips c WHERE c.topic='animation' AND c.status='edited'
                               AND NOT EXISTS (SELECT 1 FROM slots s WHERE s.clip_id=c.id)""").fetchone()["n"]
    recent = sorted(videos, key=lambda s: -s["score"])
    return {"generated_at": db.now_iso(), "videos": videos, "ranking": ranking, "verdicts": verdicts(ranking),
            "channels": {"7": channel_totals(posts, 7), "prev7": [dict(x) for x in _prev7(posts)], "30": channel_totals(posts, 30),
                         "all": channel_totals(posts, None)},
            "series": daily_series(posts), "top": recent[:6], "bottom": recent[-3:][::-1] if len(recent) > 8 else [],
            "failed": failed, "scheduled": scheduled, "in_stock": stock, "n_posts": len(posts), "score_weights": SCORE_WEIGHTS}


def _prev7(posts: list[dict]) -> list[dict]:
    now = datetime.now(timezone.utc)
    lo, hi = (now - timedelta(days=14)).isoformat(), (now - timedelta(days=7)).isoformat()
    return channel_totals([p for p in posts if lo <= (p["sent_at"] or p["scheduled_at"]) < hi], None)


def summary_md(r: dict) -> str:
    """A few lines for the nightly push notification."""
    a7 = next(x for x in r["channels"]["7"] if x["platform"] == "all")
    L = [f"Last 7 days: {a7['views']:,.0f} views, {a7['likes']:,.0f} likes, {a7['comments']:,.0f} comments on {a7['posts']} posts."]
    for k, label in (("working", "Working"), ("not_working", "Not working")):
        if r["verdicts"][k]:
            L.append(f"{label}: " + "; ".join(f"{x['test']} = {x['value']} (score {x['median']:.0f}, n={x['n']})" for x in r["verdicts"][k][:4]))
    if r["top"]:
        t = r["top"][0]
        L.append(f"Best recent video: \"{t['title']}\" ({t['total_views']:,.0f} views, score {t['score']:.0f}).")
    return "\n".join(L)
