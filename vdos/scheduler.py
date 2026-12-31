"""Daily planning: which animations post today, at what times, with which hashtags and description style.

`plan()` returns a JSON-able plan that Claude turns into Buffer posts (writing the descriptions),
then `record()` stores what was actually created. Every choice is a test the dashboard reports on.
"""
from __future__ import annotations

import json
import random
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from . import config, db, reuse, weights


def _mins(a: str) -> int:
    return int(a[:2]) * 60 + int(a[3:])


def _exposure(con, column: str) -> dict[str, int]:
    return {r[column]: r["n"] for r in con.execute(f"SELECT {column}, COUNT(*) n FROM slots GROUP BY {column}")}


def _balanced(con, dimension: str, options: list[str], seen: dict[str, int], rng, min_n: int, exploit: float) -> str:
    """Test first, then lean on winners: an option with fewer than `min_n` uses is picked first (least used wins);
    once every option has enough, follow the weights `vdos review` learned `exploit` of the time, else pick at random."""
    opts = list(options)
    rng.shuffle(opts)
    under = [o for o in opts if seen.get(o, 0) < min_n]
    if under:
        return min(under, key=lambda o: seen.get(o, 0))
    if rng.random() < exploit:
        return weights.choose(con, dimension, opts, rng=rng)
    return opts[0]


def _open_times(con, cfg, rng, busy: list[str]) -> list[str]:
    """Times for the parts of the day (morning / midday / night) that nothing scheduled ahead already fills, each at least
    `min_gap_hours` from every other post of the day (2026-12-31: videos can be scheduled days ahead)."""
    p, a = cfg["posting"], cfg["analysis"]; gap = p["min_gap_hours"] * 60; seen = _exposure(con, "time_slot"); out: list[str] = []
    parts = [("morning_slots", 0, 720), ("midday_slots", 720, 960), ("night_slots", 960, 1440)]
    for key, lo, hi in parts:
        if any(lo <= _mins(b) < hi for b in busy): continue
        ok = [t for t in p.get(key, []) if all(abs(_mins(t) - _mins(b)) >= gap for b in busy + out)]
        later = [k for k, l, _ in parts if l > lo and not any(l <= _mins(b) < _ for b in busy)]      # leave room for the next open part
        room = [t for t in ok if all(any(_mins(x) - _mins(t) >= gap for x in p.get(k, [])) for k in later)]
        if room or ok: out.append(_balanced(con, "time_slot", room or ok, seen, rng, a["min_posts_per_value"], a["exploit_share"]))
    return out


def _pick_times(con, cfg, rng) -> list[str]:
    """One morning, one midday (when 3 posts a day) and one night time, each at least `min_gap_hours` after the one before."""
    p, a = cfg["posting"], cfg["analysis"]
    seen = _exposure(con, "time_slot")
    am = _balanced(con, "time_slot", p["morning_slots"], seen, rng, a["min_posts_per_value"], a["exploit_share"])
    gap = p["min_gap_hours"] * 60; n = int(p["posts_per_day"]); prev = am; mid = None
    if n >= 3 and p.get("midday_slots"):
        ok = [t for t in p["midday_slots"] if _mins(t) - _mins(am) >= gap] or p["midday_slots"][-1:]
        mid = prev = _balanced(con, "time_slot", ok, seen, rng, a["min_posts_per_value"], a["exploit_share"])
    ok = [t for t in p["night_slots"] if _mins(t) - _mins(prev) >= gap] or p["night_slots"][-1:]
    pm = _balanced(con, "time_slot", ok, seen, rng, a["min_posts_per_value"], a["exploit_share"])
    return ([am, mid, pm] if mid else [am, pm])[:n]


def tag_exposure(con) -> dict[str, int]:
    seen: dict[str, int] = {}
    for r in con.execute("SELECT hashtag_set FROM slots WHERE hashtag_set LIKE '#%'"):
        for t in r["hashtag_set"].split():
            seen[t] = seen.get(t, 0) + 1
    return seen


def _pick_hashtags(con, cfg, rng, taken: set[str], n_seen: dict[str, int]) -> list[str]:
    """3-5 different tags from the pool, none already used today. Little-used tags first, then tags weighted by score."""
    h, a = cfg["hashtags"], cfg["analysis"]
    n = int(_balanced(con, "hashtag_count", [f"{k} tags" for k in h["per_post"]], n_seen, rng, a["min_posts_per_value"], a["exploit_share"]).split()[0])
    pool = [t.lower() for t in h["pool"] if t.lower() not in taken]
    seen, w = tag_exposure(con), weights.get(con, "hashtag")
    mean = sum(w.values()) / len(w) if w else 1.0
    out: list[str] = []
    while pool and len(out) < n:
        under = [t for t in pool if seen.get(t, 0) < a["min_posts_per_value"]]
        if under and (len(out) < max(1, n // 2) or rng.random() > a["exploit_share"]):
            lo = min(seen.get(t, 0) for t in under)
            t = rng.choice([x for x in under if seen.get(x, 0) == lo])
        else:
            t = rng.choices(pool, weights=[max(0.01, w.get(x, mean)) for x in pool], k=1)[0]
        out.append(t)
        pool.remove(t)
    return out


def plan(day: str | None = None, seed: int | None = None) -> dict:
    cfg = config.load()
    tz = ZoneInfo(cfg["posting"]["timezone"])
    rng = random.Random(seed)
    d = date.fromisoformat(day) if day else datetime.now(tz).date()
    base = cfg.public_base_url
    a = cfg["analysis"]
    with db.tx() as con:
        already = con.execute("SELECT COUNT(*) c FROM slots s WHERE substr(s.scheduled_at,1,10)=? AND EXISTS (SELECT 1 FROM posts p WHERE p.slot_id=s.id AND p.status!='deleted')", (d.isoformat(),)).fetchone()["c"]      # a slot whose posts were all deleted in Buffer no longer counts (2026-12-29)
        n = max(0, int(cfg["posting"]["posts_per_day"]) - already)
        ready = [r for r in reuse.clip_table(con) if r["status"] == "available" and r["topic"] == "animation"]
        ready.sort(key=lambda r: r["id"], reverse=True)          # newest first: tonight's videos before older stock
        busy = [r["scheduled_at"][11:16] for r in con.execute("SELECT s.scheduled_at FROM slots s WHERE substr(s.scheduled_at,1,10)=? AND EXISTS (SELECT 1 FROM posts p WHERE p.slot_id=s.id AND p.status!='deleted')", (d.isoformat(),))]
        times = (_open_times(con, cfg, rng, busy)[:n] if busy else _pick_times(con, cfg, rng)[-n:]) if n else []
        picks = []
        taken = {t for r in con.execute("SELECT hashtag_set FROM slots WHERE substr(scheduled_at,1,10)=? AND hashtag_set LIKE '#%'", (d.isoformat(),)) for t in r["hashtag_set"].split()}
        style_seen, emoji_seen = _exposure(con, "post_caption_style"), _exposure(con, "post_emoji")
        count_seen: dict[str, int] = {}
        for r in con.execute("SELECT hashtag_set FROM slots WHERE hashtag_set LIKE '#%'"):
            k = f"{len(r['hashtag_set'].split())} tags"
            count_seen[k] = count_seen.get(k, 0) + 1
        for t, clip in zip(times, ready):
            local = datetime.combine(d, time(int(t[:2]), int(t[3:])), tzinfo=tz)
            if local < datetime.now(tz) + timedelta(minutes=15):
                continue  # slot already passed today
            v = con.execute("SELECT * FROM variants WHERE clip_id=? AND active=1 ORDER BY id", (clip["id"],)).fetchone()
            spec = json.loads(v["spec_json"] or "{}")
            tags = _pick_hashtags(con, cfg, rng, taken, count_seen)
            taken |= set(tags)
            count_seen[f"{len(tags)} tags"] = count_seen.get(f"{len(tags)} tags", 0) + 1
            ds = _balanced(con, "post_caption_style", cfg["descriptions"]["styles"], style_seen, rng, a["min_posts_per_value"], a["exploit_share"])
            em = _balanced(con, "post_emoji", cfg["descriptions"]["emojis"], emoji_seen, rng, a["min_posts_per_value"], a["exploit_share"])
            style_seen[ds] = style_seen.get(ds, 0) + 1
            emoji_seen[em] = emoji_seen.get(em, 0) + 1
            picks.append({
                "variant_id": v["id"], "clip_id": clip["id"], "kind": "animation",
                "video_url": f"{base}/{v['file_name']}" if base else None, "file": v["file_name"],
                "scheduled_at": local.isoformat(), "time_slot": t, "daypart": "morning" if local.hour < 12 else "night",
                "hashtags": tags, "hashtag_set": " ".join(tags),
                "description_style": ds, "post_caption_style": ds, "post_emoji": em,
                "hook": v["caption_text"], "summary": spec.get("summary", ""), "duration_s": v["duration_s"],
                "music": v["sound_type"], "voice": v["sound_id"], "cta_style": v["cta_mode"], "cta_line": v["cta_text"],
                "platforms": list(cfg["posting"]["platforms"]),
            })
    return {"date": d.isoformat(), "slots": picks, "shortfall": n - len(picks), "animations_ready": len(ready),
            "platforms": cfg["posting"]["platforms"]}


def record(payload: dict) -> int:
    """payload: {"slots":[{"variant_id","scheduled_at","time_slot","hashtag_set","post_caption_style","post_emoji",
                 "posts":[{"platform","channel_id","buffer_post_id","caption","status"}]}]}"""
    n = 0
    with db.tx() as con:
        for s in payload["slots"]:
            v = con.execute("SELECT clip_id FROM variants WHERE id=?", (s["variant_id"],)).fetchone()
            cur = con.execute("""INSERT INTO slots(variant_id, clip_id, scheduled_at, time_slot, hashtag_set, created_at,
                                 post_caption_style, post_emoji, platforms) VALUES (?,?,?,?,?,?,?,?,?)""",
                              (s["variant_id"], v["clip_id"], s["scheduled_at"], s.get("time_slot"), s.get("hashtag_set"), db.now_iso(),
                               s.get("post_caption_style") or s.get("description_style"), s.get("post_emoji"),
                               ",".join(p["platform"] for p in s.get("posts", [])) or None))
            for p in s.get("posts", []):
                con.execute("INSERT INTO posts(slot_id, platform, channel_id, buffer_post_id, caption, status, error) VALUES (?,?,?,?,?,?,?)",
                            (cur.lastrowid, p["platform"], p.get("channel_id"), p.get("buffer_post_id"), p.get("caption"),
                             p.get("status", "scheduled"), p.get("error")))
                n += 1
    return n
