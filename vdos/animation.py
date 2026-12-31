"""Animated videos (made in code by the nightly run, see anim/ and prompts/animation.md).

An animation is one row in `clips` (id A<yyyymmdd>-<nnn>, topic "animation") and one row in `variants` (the finished mp4 in
media/edited). What the video tests is stored on the variant: music -> sound_type, voice -> sound_id, call to action ->
cta_mode / cta_text, caption look -> caption_style, hook type -> hook_type; the subject (what the video is about) -> clips.angle. `vdos review` ranks those.
"""
from __future__ import annotations

import hashlib
import json
import random
import secrets
import shutil
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from . import config, db, media, reuse

TOPIC = FORMAT = ANGLE = "animation"


def is_animation(row) -> bool:
    return (row["topic"] if "topic" in row.keys() else None) == TOPIC or str(row["id"]).startswith("A")


def _spec_fields(mp4: Path, spec_path: Path | None) -> dict:
    """The per-video tests, read from the build spec next to the mp4 (work/anim/<id>/spec.json)."""
    sp = Path(spec_path) if spec_path else mp4.parent / "spec.json"
    try:
        d = json.loads(sp.read_text())
    except (OSError, ValueError):
        d = {}
    cfg = config.load().get("animation") or {}
    m = d.get("music")
    lib = config.load().path("sounds") / "music"
    music = "none" if m == "none" else m if m and (lib / f"{m}.mp3").exists() else "builtin"
    return {"music": music, "voice_name": (d.get("voice_name") or cfg.get("elevenlabs_voice", "Jack John")).split(" - ")[0],
            "cta_style": d.get("cta_style") or "link_in_bio", "cta_line": d.get("cta_line") or "Download Unsnooze. Link in bio.",
            "look": d.get("theme") or "serif", "hook_shape": d.get("hook_shape") or "claim",
            "subject": d.get("subject") or "wake_struggle"}


def register(mp4: Path, title: str, summary: str, style: str = "low_poly", concept: str = "", voice: str = "none",
             day: str | None = None, spec_path: Path | None = None) -> dict:
    """Add a finished animation (1080x1920 mp4) to the library so `plan` can schedule it.
    What the video is testing (music, voice, call to action, caption look, hook type) comes from its spec."""
    cfg = config.load()
    mp4 = Path(mp4)
    sha = hashlib.sha256(mp4.read_bytes()).hexdigest()
    info = media.probe(mp4)
    t = _spec_fields(mp4, spec_path)
    tz = ZoneInfo(cfg["posting"]["timezone"])
    d = (day or datetime.now(tz).date().isoformat()).replace("-", "")
    with db.tx() as con:
        dup = con.execute("SELECT id FROM clips WHERE sha256=?", (sha,)).fetchone()
        if dup:
            return {"clip_id": dup["id"], "duplicate": True}
        n = con.execute("SELECT COUNT(*) c FROM clips WHERE id LIKE ?", (f"A{d}-%",)).fetchone()["c"] + 1
        cid = f"A{d}-{n:03d}"
        vid = f"{cid}_v1"
        fname = f"{vid}_{secrets.token_hex(3)}.mp4"
        shutil.copy2(mp4, cfg.path("edited") / fname)
        con.execute("""INSERT INTO clips(id, file_name, sha256, duration_s, width, height, has_audio, captured_at, ingested_at,
                       topic, format, status, notes, angle) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (cid, mp4.name, sha, info.get("duration"), info.get("width"), info.get("height"), 1, db.now_iso(), db.now_iso(),
                     TOPIC, FORMAT, "edited", f"animation:{style}:{concept}", t["subject"]))
        spec = {"kind": "animation", "style": style, "concept": concept, "voice": voice, "summary": summary, **t}
        con.execute("""INSERT INTO variants(id, clip_id, file_name, hook_type, caption_style, overlay_text, speed, start_s, duration_s,
                       spec_json, created_at, active, caption_text, title_style, sound_id, sound_type, speed_level, cta_mode, cta_text, title_emoji)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (vid, cid, fname, t["hook_shape"], t["look"], title, 1.0, 0.0, info.get("duration"), json.dumps(spec), db.now_iso(), 1,
                     title, f"anim_{style}", t["voice_name"], t["music"], "base", t["cta_style"], t["cta_line"], "none"))
        con.execute("UPDATE clips SET reuse_cap=? WHERE id=?", (int((cfg.get("animation") or {}).get("max_uses", 1)), cid))
        db.log_event(con, "animation", {"clip": cid, "style": style, "concept": concept})
    wd = cfg.path("work") / cid
    wd.mkdir(parents=True, exist_ok=True)
    (wd / "edit.json").write_text(json.dumps({"topic": TOPIC, "format": FORMAT, "angle": t["subject"], "summary": summary,
                                              "style": style, "concept": concept, "title": title, "voice": voice, **t}, indent=2))
    return {"clip_id": cid, "variant_id": vid, "file": fname, "duration_s": info.get("duration"), "tests": t}


def status() -> dict:
    """What the nightly run needs: animations in stock, concepts already used, and what each of tonight's new videos should test
    (music, voice, call to action, caption look, hook type, length). Options with little data come first; once every option
    of a test has enough videos, the choice follows the scores `vdos review` learned."""
    from . import weights
    cfg = config.load()
    acfg = cfg.get("animation") or {}
    an = cfg["analysis"]
    n_new = int(acfg.get("new_per_night", 2))
    today = datetime.now(ZoneInfo(cfg["posting"]["timezone"])).date().isoformat()
    with db.tx() as con:      # videos scheduled ahead for today already fill some of its slots (2026-12-31)
        ahead = con.execute("SELECT COUNT(*) c FROM slots s WHERE substr(s.scheduled_at,1,10)=? AND EXISTS (SELECT 1 FROM posts p WHERE p.slot_id=s.id AND p.status!='deleted')", (today,)).fetchone()["c"]
    n_play = int(acfg.get("play_per_night", 0)); mix = (["play_"] * n_play + ["pause_"] * max(0, n_new - n_play))[:n_new]
    n_new = max(0, n_new - ahead); mix = mix[len(mix) - n_new:]
    rng = random.Random(datetime.now().toordinal())
    with db.tx() as con:
        rows = [r for r in reuse.clip_table(con) if r["topic"] == TOPIC]
        used = []
        for r in con.execute("SELECT id, notes FROM clips WHERE topic=? ORDER BY id", (TOPIC,)):
            parts = (r["notes"] or "").split(":", 2)
            used.append({"clip": r["id"], "concept": parts[2] if len(parts) > 2 else ""})
        cols = {"music": "sound_type", "voice": "sound_id", "cta_style": "cta_mode", "look": "caption_style", "hook_shape": "hook_type"}
        seen = {k: {r[0]: r[1] for r in con.execute(f"SELECT {c}, COUNT(*) FROM variants WHERE clip_id LIKE 'A%' GROUP BY {c}")} for k, c in cols.items()}
        seen["subject"] = {}
        for r in con.execute("SELECT angle, COUNT(*) FROM clips WHERE id LIKE 'A%' GROUP BY angle"):
            k = r[0] if r[0] and r[0] != ANGLE else "wake_struggle"      # videos before 2026-12-14 were all wake-up stories
            seen["subject"][k] = seen["subject"].get(k, 0) + r[1]
        seen["length"] = {}
        for r in con.execute("SELECT duration_s FROM variants WHERE clip_id LIKE 'A%'"):
            from .analysis import length_bucket
            b = length_bucket(r["duration_s"]).rstrip("s")
            seen["length"][b] = seen["length"].get(b, 0) + 1
        opts = {"music": list(acfg.get("music", ["builtin"])), "voice": list((acfg.get("voices") or {"Jack John": {}})),
                "cta_style": list((acfg.get("ctas") or {"link_in_bio": {}})), "look": list(acfg.get("looks", ["serif"])),
                "hook_shape": list(acfg.get("hook_shapes", ["claim"])), "length": list(acfg.get("length_targets", ["40-50"])),
                "subject": list(acfg.get("subjects", ["wake_struggle"]))}
        tonight = []
        for i in range(n_new):
            pick = {}
            for k, o in opts.items():
                o = o[:]
                if k == "subject":      # play_per_night of the videos are play-along games, the rest pause games; never the same game twice a night
                    o = [x for x in o if x.startswith(mix[i]) and x not in [t["subject"] for t in tonight]] or o
                rng.shuffle(o)
                under = [x for x in o if seen[k].get(x, 0) < an["min_posts_per_value"]]
                v = min(under, key=lambda x: seen[k].get(x, 0)) if under else (
                    weights.choose(con, k, o, rng=rng) if rng.random() < an["exploit_share"] else o[0])
                pick[k] = v
                seen[k][v] = seen[k].get(v, 0) + 1
            vc = (acfg.get("voices") or {}).get(pick["voice"], {})
            ct = (acfg.get("ctas") or {}).get(pick["cta_style"], {})
            if len(tonight) and pick["subject"] == tonight[-1]["subject"] and len(opts["subject"]) > 1:      # two different subjects a night
                pick["subject"] = min((x for x in opts["subject"] if x != pick["subject"]), key=lambda x: seen["subject"].get(x, 0))
            tonight.append({"length_seconds": pick["length"], "hook_shape": pick["hook_shape"], "subject": pick["subject"],
                            "spec": {"subject": pick["subject"], "music": pick["music"], "theme": pick["look"], "hook_shape": pick["hook_shape"],
                                     "voice_name": pick["voice"], **({"voice_id": vc["id"]} if vc.get("id") else {}),
                                     "voice_settings": {k: vc[k] for k in ("stability", "speed") if k in vc},
                                     "cta_style": pick["cta_style"], "cta_line": ct.get("line", "Download Unsnooze. Link in bio."),
                                     "cta_card": {k: ct[k] for k in ("title", "bio") if k in ct}}})
    live = [r for r in rows if r["status"] in ("available", "cooling")]
    return {"in_stock": len(live), "make_tonight": n_new, "style": "low_poly", "tonight": tonight, "concepts_used": used[-30:]}
