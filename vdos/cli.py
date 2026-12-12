"""vdos command line. Every command prints JSON (or a path) so Claude's scheduled runs can parse it."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from . import animation, analysis, buffer_sync, config, dashboard, db, gitops, publish, reuse, scheduler


def out(obj) -> None:
    print(json.dumps(obj, indent=1, default=str))


def cmd_plan(a):
    out(scheduler.plan(a.date, seed=a.seed))


def cmd_record(a):
    out({"posts_recorded": scheduler.record(json.loads(Path(a.file).read_text()))})


def cmd_sync_buffer(a):
    res = buffer_sync.sync(json.loads(Path(a.file).read_text()))
    if a.deleted:
        res["marked_deleted"] = buffer_sync.mark_deleted(a.deleted.split(","))
    out(res)


def cmd_retire(a):
    with db.tx() as con:
        out({"retired": reuse.retire_exhausted(con)})


def cmd_alerts(a):
    """What is worth a push notification since the last time alerts were acknowledged: failed posts."""
    with db.tx() as con:
        last = con.execute("SELECT MAX(at) t FROM events WHERE kind='alerts_sent'").fetchone()["t"] or ""
        failed = [dict(r) for r in con.execute(
            "SELECT p.platform, p.buffer_post_id, p.error, s.variant_id FROM posts p JOIN slots s ON s.id=p.slot_id "
            "WHERE p.status='error' AND s.scheduled_at > ?", (last or "0",))]
        if a.ack:
            db.log_event(con, "alerts_sent", {})
    out({"failed_posts": failed, "notify": bool(failed)})


def cmd_review(a):
    """Nightly: score every post, update what the planner leans toward, rebuild the dashboard."""
    r = analysis.review()
    path = dashboard.build(r)
    out({"dashboard": str(path), "summary": analysis.summary_md(r), "working": r["verdicts"]["working"][:6],
         "not_working": r["verdicts"]["not_working"][:6], "too_early": [x["test"] for x in r["verdicts"]["too_early"]]})


def cmd_dashboard(a):
    print(dashboard.build())


def cmd_publish(a):
    import os
    remote = a.remote or os.environ.get("VDOS_REMOTE") or gitops._git("remote", "get-url", "origin")
    out(publish.publish(remote))


def cmd_cloud_save(a):
    out({"git": gitops.sync(a.message, push=True, paths=gitops.CLOUD_PATHS)})


def cmd_anim_add(a):
    out(animation.register(Path(a.file), a.title, a.summary, style=a.style, concept=a.concept or "", voice=a.voice, day=a.date,
                           spec_path=Path(a.spec) if a.spec else None))


def cmd_anim_status(a):
    out(animation.status())


def main(argv=None):
    p = argparse.ArgumentParser(prog="vdos")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("plan", help="plan today's slots (JSON for the posting run)")
    s.add_argument("--date"); s.add_argument("--seed", type=int); s.set_defaults(f=cmd_plan)
    s = sub.add_parser("record", help="record posts created in Buffer"); s.add_argument("file"); s.set_defaults(f=cmd_record)
    s = sub.add_parser("sync-buffer", help="update post status + metrics from saved Buffer list_posts JSON")
    s.add_argument("file"); s.add_argument("--deleted", help="comma-separated Buffer post ids deleted in Buffer"); s.set_defaults(f=cmd_sync_buffer)
    s = sub.add_parser("retire", help="retire videos whose one use was sent"); s.add_argument("--no-git", action="store_true"); s.set_defaults(f=cmd_retire)
    s = sub.add_parser("alerts", help="what to notify about"); s.add_argument("--ack", action="store_true"); s.set_defaults(f=cmd_alerts)
    s = sub.add_parser("review", help="nightly: score posts, update weights, rebuild the dashboard"); s.set_defaults(f=cmd_review)
    s = sub.add_parser("dashboard", help="rebuild the dashboard only"); s.set_defaults(f=cmd_dashboard)
    s = sub.add_parser("publish", help="put the videos Buffer needs on the publish branch")
    s.add_argument("--remote"); s.set_defaults(f=cmd_publish)
    s = sub.add_parser("cloud-save", help="commit + push the database, edits and reports (cloud run)")
    s.add_argument("-m", "--message", default="cloud run: ledger + edits"); s.set_defaults(f=cmd_cloud_save)
    s = sub.add_parser("anim-add", help="add a finished animation (mp4) to the library")
    s.add_argument("file"); s.add_argument("--title", required=True, help="the hook line (used like a clip's on-screen title)")
    s.add_argument("--summary", required=True); s.add_argument("--style", default="low_poly"); s.add_argument("--concept")
    s.add_argument("--voice", default="none"); s.add_argument("--date")
    s.add_argument("--spec", help="the build spec (default: spec.json next to the mp4): its music, voice, cta, look and hook type are stored as tests")
    s.set_defaults(f=cmd_anim_add)
    s = sub.add_parser("anim-status", help="animations in stock, concepts used, style to make next"); s.set_defaults(f=cmd_anim_status)

    a = p.parse_args(argv)
    config.load()
    a.f(a)


if __name__ == "__main__":
    sys.exit(main())
