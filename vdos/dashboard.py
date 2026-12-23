"""Self-contained HTML dashboard (no external assets), rebuilt every night after the Buffer sync.

It answers two questions: how are the videos doing on every channel (views, likes, comments, shares), and what is
working or not among the things under test (posting time, hashtags, description, music, voice, call to action...).
"""
from __future__ import annotations

import html
from datetime import date
from pathlib import Path

from . import analysis, config

PLAT = {"instagram": "Instagram", "tiktok": "TikTok", "youtube": "YouTube", "facebook": "Facebook", "all": "All channels"}
SHORT = {"instagram": "IG", "tiktok": "TT", "youtube": "YT", "facebook": "FB"}

CSS = """
:root{--surface:#ffffff;--page:#f6f6f3;--ink:#121212;--ink2:#55544f;--muted:#8a8984;--grid:#e7e6e1;--bar:#2a78d6;--bar-weak:#c4dbf6;
--good:#0ca30c;--warning:#e09b00;--critical:#d03b3b;--accent:#2BFF4F;--chip:#efeee9}
@media (prefers-color-scheme:dark){:root{--surface:#191918;--page:#0e0e0d;--ink:#f0efec;--ink2:#c3c2b7;--muted:#8f8e86;--grid:#2c2c2a;
--bar:#4a93ea;--bar-weak:#1d4f88;--chip:#262624}}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--page);color:var(--ink);font:14px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif}
main{max-width:1180px;margin:0 auto;padding:24px 16px 64px}
header{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:8px;margin-bottom:6px}
h1{font-size:24px;margin:0;letter-spacing:-.01em}h2{font-size:18px;margin:34px 0 12px;letter-spacing:-.01em}h3{font-size:14px;margin:0 0 10px}
.sub{color:var(--ink2);font-size:13px}
nav{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--page) 92%,transparent);backdrop-filter:blur(6px);
 display:flex;gap:6px;overflow-x:auto;padding:10px 0;margin:8px 0 4px;border-bottom:1px solid var(--grid)}
nav a{white-space:nowrap;text-decoration:none;color:var(--ink2);font-size:13px;padding:5px 11px;border-radius:999px;background:var(--chip)}
nav a:hover{color:var(--ink)}
.grid{display:grid;gap:12px}.g4{grid-template-columns:repeat(auto-fit,minmax(190px,1fr))}
.g3{grid-template-columns:repeat(auto-fit,minmax(300px,1fr))}.g2{grid-template-columns:repeat(auto-fit,minmax(340px,1fr))}
.card{background:var(--surface);border:1px solid var(--grid);border-radius:14px;padding:16px 18px;min-width:0}
.tile .v{font-size:30px;font-weight:680;font-variant-numeric:tabular-nums;margin:2px 0}.tile .l{color:var(--ink2);font-size:13px}
.badge{display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--ink2)}.dot{width:9px;height:9px;border-radius:50%;flex:none}
.row{display:grid;grid-template-columns:minmax(90px,40%) 1fr 74px;align-items:center;gap:10px;padding:4px 0}
.row .k{color:var(--ink2);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.row .n{color:var(--muted);font-size:12px;text-align:right;font-variant-numeric:tabular-nums}
.track{height:14px;background:color-mix(in srgb,var(--grid) 55%,transparent);border-radius:4px}
.fill{height:100%;border-radius:4px;background:var(--bar)}.fill.weak{background:var(--bar-weak)}
.note{color:var(--muted);font-size:12px;margin-top:8px}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--grid);font-size:13px;vertical-align:top}
th{color:var(--ink2);font-weight:600;cursor:pointer;user-select:none;white-space:nowrap}
tr:hover td{background:color-mix(in srgb,var(--bar) 6%,transparent)}.scroll{overflow-x:auto}
.leaders{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}
.leader{background:var(--surface);border:1px solid var(--grid);border-radius:12px;padding:12px 14px}
.leader .d{color:var(--muted);font-size:12px}.leader .w{font-weight:650;font-size:15px;margin:2px 0;overflow-wrap:anywhere}
.leader .s{font-size:12px;color:var(--ink2)}
.tag{display:inline-block;font-size:11px;padding:1px 7px;border-radius:999px;background:var(--chip);color:var(--ink2);margin-left:4px}
.tag.ok{background:color-mix(in srgb,var(--good) 18%,transparent);color:var(--good)}
.video{display:flex;flex-direction:column;gap:6px}.video .t{font-weight:600;overflow-wrap:anywhere}
.video .meta{display:flex;flex-wrap:wrap;gap:4px}.rank{font-size:12px;color:var(--muted)}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:4px}.stats div{background:var(--chip);border-radius:8px;padding:6px 8px}
.stats b{display:block;font-size:15px;font-variant-numeric:tabular-nums}.stats span{font-size:11px;color:var(--muted)}
.links a{font-size:12px;color:var(--bar);margin-right:8px}
.swatch{display:inline-block;width:12px;height:12px;border-radius:3px;border:1px solid var(--grid);vertical-align:-1px;margin-right:6px}
.filters{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}
.filters button{border:1px solid var(--grid);background:var(--surface);color:var(--ink2);border-radius:999px;padding:4px 10px;cursor:pointer;font-size:12px}
.filters button.on{border-color:var(--bar);color:var(--ink)}ul{margin:0;padding-left:18px}
.how{color:var(--ink2);font-size:13px;margin:-4px 0 12px}

:root{--c-instagram:#c2410c;--c-tiktok:#0f766e;--c-youtube:#b91c1c;--c-facebook:#1d4ed8}
@media (prefers-color-scheme:dark){:root{--c-instagram:#fb923c;--c-tiktok:#2dd4bf;--c-youtube:#f87171;--c-facebook:#60a5fa}}
.delta{font-size:12px;font-weight:600}.delta.up{color:var(--good)}.delta.down{color:var(--critical)}
.verdict{display:grid;grid-template-columns:1fr auto;gap:2px 10px;padding:9px 0;border-bottom:1px solid var(--grid)}
.verdict:last-child{border-bottom:0}.verdict .what{color:var(--muted);font-size:12px}.verdict .val{font-weight:650;overflow-wrap:anywhere}
.verdict .num{text-align:right;font-variant-numeric:tabular-nums;font-size:12px;color:var(--ink2);grid-row:span 2;align-self:center}
h3 .dot{display:inline-block;margin-right:7px;vertical-align:1px}
.legend{display:flex;flex-wrap:wrap;gap:12px;font-size:12px;color:var(--ink2);margin-top:8px}.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px}
svg text{fill:var(--muted);font-size:10px}td.r,th.r{text-align:right}
.pill{display:inline-block;font-size:11px;padding:1px 7px;border-radius:999px;background:var(--chip);color:var(--ink2);margin:0 3px 3px 0;white-space:nowrap}
"""


def _e(x) -> str:
    return html.escape("" if x is None else str(x))


def _num(x) -> str:
    x = float(x or 0)
    return f"{x / 1000000:.1f}M" if x >= 1000000 else f"{x / 1000:.1f}k" if x >= 10000 else f"{x:,.0f}"


def _delta(now: float, prev: float) -> str:
    if not prev:
        return ""
    ch = 100 * (now - prev) / prev
    return f'<span class="delta {"up" if ch >= 0 else "down"}">{"▲" if ch >= 0 else "▼"} {abs(ch):.0f}% vs the week before</span>'


def _bars(rows: list[dict], limit: int = 10) -> str:
    if not rows:
        return '<div class="note">No scored videos yet.</div>'
    out = []
    for r in rows[:limit]:
        tip = f"{r['value']}: score {r['median']} from {r['n']} videos, {r['avg_views']:,} views on average" + ("" if r["enough"] else " (not enough data yet)")
        out.append(f'<div class="row" title="{_e(tip)}"><div class="k">{_e(r["value"])}</div>'
                   f'<div class="track"><div class="{"fill" if r["enough"] else "fill weak"}" style="width:{max(2, min(100, r["median"])):.1f}%"></div></div>'
                   f'<div class="n">{r["median"]:.0f} · n={r["n"]}</div></div>')
    return "".join(out)


def _chart(series: list[dict]) -> str:
    """Stacked bars: views by the day a video was posted, one colour per channel."""
    W, H, L, B = 760, 220, 38, 22
    top = max((sum(d[p] for p in analysis.PLATFORMS) for d in series), default=0) or 1
    step = 10 ** (len(str(int(top))) - 1)
    top = -(-top // step) * step
    bw = (W - L) / len(series)
    g = []
    for k in range(5):
        y = H - B - (H - B - 8) * k / 4
        g.append(f'<line x1="{L}" x2="{W}" y1="{y:.1f}" y2="{y:.1f}" stroke="var(--grid)"/><text x="{L - 5}" y="{y + 3:.1f}" text-anchor="end">{_num(top * k / 4)}</text>')
    for i, d in enumerate(series):
        y = H - B
        tot = sum(d[p] for p in analysis.PLATFORMS)
        tip = f"{d['date']}: {tot:,.0f} views on {d['posts']} posts (" + ", ".join(f"{SHORT[p]} {d[p]:,.0f}" for p in analysis.PLATFORMS) + ")"
        seg = ""
        for p in analysis.PLATFORMS:
            h = (H - B - 8) * d[p] / top
            if h > 0:
                y -= h
                seg += f'<rect x="{L + i * bw + 1.5:.1f}" y="{y:.1f}" width="{bw - 3:.1f}" height="{h:.1f}" fill="var(--c-{p})" rx="1"/>'
        g.append(f'<g><title>{_e(tip)}</title><rect x="{L + i * bw:.1f}" y="8" width="{bw:.1f}" height="{H - B - 8}" fill="transparent"/>{seg}</g>')
        if i % 5 == 0 or i == len(series) - 1:
            g.append(f'<text x="{L + i * bw + bw / 2:.1f}" y="{H - 6}" text-anchor="middle">{date.fromisoformat(d["date"]).strftime("%b %-d")}</text>')
    legend = "".join(f'<span><i style="background:var(--c-{p})"></i>{PLAT[p]}</span>' for p in analysis.PLATFORMS)
    return (f'<div class="scroll"><svg viewBox="0 0 {W} {H}" style="width:100%;min-width:520px;height:auto" role="img" '
            f'aria-label="Views by posting day and channel, last 30 days">{"".join(g)}</svg></div><div class="legend">{legend}</div>')


def _channels(rows: list[dict]) -> str:
    body = "".join(
        f'<tr{" style=font-weight:650" if r["platform"] == "all" else ""}><td>{_e(PLAT[r["platform"]])}</td><td class="r">{r["posts"]}</td>'
        f'<td class="r">{_num(r["views"])}</td><td class="r">{_num(r["avg_views"])}</td><td class="r">{_num(r["likes"])}</td>'
        f'<td class="r">{_num(r["comments"])}</td><td class="r">{_num(r["shares"])}</td><td class="r">{r["engagement"]:.1f}%</td></tr>' for r in rows)
    return ('<div class="scroll"><table><thead><tr><th>Channel</th><th class="r">Posts</th><th class="r">Views</th><th class="r">Views / post</th>'
            '<th class="r">Likes</th><th class="r">Comments</th><th class="r">Shares + saves</th><th class="r">Engagement</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def _verdicts(rows: list[dict], empty: str) -> str:
    if not rows:
        return f'<div class="note">{_e(empty)}</div>'
    return "".join(f'<div class="verdict"><div class="what">{_e(r["test"])}</div><div class="num">score {r["median"]:.0f}<br>{_num(r["avg_views"])} views · n={r["n"]}</div>'
                   f'<div class="val">{_e(r["value"])}</div></div>' for r in rows[:8])


def build(result: dict | None = None, out: Path | None = None) -> Path:
    cfg = config.load()
    r = result or analysis.review(write=False)
    a7 = next(x for x in r["channels"]["7"] if x["platform"] == "all")
    p7 = next(x for x in r["channels"]["prev7"] if x["platform"] == "all")
    tiles = "".join(
        f'<div class="card tile"><div class="l">{label}</div><div class="v">{_num(a7[k])}</div>{_delta(a7[k], p7[k])}</div>'
        for k, label in (("views", "Views, last 7 days"), ("likes", "Likes"), ("comments", "Comments"), ("shares", "Shares + saves")))
    tiles += (f'<div class="card tile"><div class="l">Posts sent, last 7 days</div><div class="v">{a7["posts"]}</div>'
              f'<span class="badge">{r["scheduled"]} scheduled · {len(r["failed"])} failed</span></div>')
    v = r["verdicts"]
    early = ", ".join(_e(x["test"]) for x in v["too_early"]) or "none"
    tests = "".join(f'<div class="card"><h3>{_e(title)}</h3>{_bars(r["ranking"].get(dim, []))}'
                    f'{f"<div class=note>{_e(note)}</div>" if note else ""}</div>' for dim, title, note in analysis.DIMENSIONS)
    tag_rows = "".join(f'<tr><td>{_e(x["value"])}</td><td class="r">{x["median"]:.0f}</td><td class="r">{_num(x["avg_views"])}</td>'
                       f'<td class="r">{x["n"]}</td><td>{"trusted" if x["enough"] else "early"}</td></tr>' for x in r["ranking"].get("hashtag", []))
    vids = "".join(
        f'<tr><td>{_e(s["date"])}<br><span class="note">{_e(s["time_slot"])}</span></td><td><b>{_e(s["title"])}</b><br>'
        + "".join(f'<span class="pill">{_e(t)}</span>' for t in s["tags"])
        + f'</td><td class="r">{s["score"]:.0f}</td><td class="r">{_num(s["total_views"])}</td>'
        + "".join(f'<td class="r">{_num(s["views"].get(p, 0))}</td>' for p in analysis.PLATFORMS)
        + f'<td class="r">{_num(s["likes"])}</td><td class="r">{_num(s["comments"])}</td><td class="r">{_num(s["shares"])}</td>'
        f'<td class="r">{str(s["watch"]) + "%" if s["watch"] is not None else "—"}</td>'
        f'<td><span class="pill">{_e(s["music"])}</span><span class="pill">{_e(s["voice"])}</span><span class="pill">{_e(s["cta_style"])}</span><span class="pill">{_e(s["subject"])}</span>'
        f'<span class="pill">{_e(s["length"])}</span><span class="pill">{_e(s["post_caption_style"])}</span></td></tr>'
        for s in sorted(r["videos"], key=lambda s: s["scheduled_at"], reverse=True))
    failed = "".join(f"<li>{_e(f['scheduled_at'][:10])} {_e(PLAT.get(f['platform'], f['platform']))}: {_e((f['error'] or '')[:140])}</li>" for f in r["failed"])
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Unsnooze videos</title><meta name="claude:search" content="A performance dashboard for short animated videos posted to TikTok, Instagram, YouTube Shorts and Facebook. It shows views, likes, comments and shares per video and channel, and ranks what is working and what is not: posting time, hashtags, description style, subject, music, voice, call to action and length."><style>{CSS}</style></head><body><main>
<header><h1>Unsnooze videos</h1><div class="sub">Updated {_e(r["generated_at"][:16].replace("T", " "))} UTC from Buffer · refreshed every night · {r["n_posts"]} posts tracked</div></header>
<nav><a href="#top">Overview</a><a href="#channels">Channels</a><a href="#working">What's working</a><a href="#tests">All tests</a>
<a href="#hashtags">Hashtags</a><a href="#videos">Every video</a></nav>
<section id="top"><div class="grid g4">{tiles}</div>
<div class="card" style="margin-top:12px"><h3>Views by posting day, last 30 days</h3>{_chart(r["series"])}
<div class="note">Each bar is the views so far on the videos posted that day. The newest days are still growing.</div></div></section>
<h2 id="channels">Channels</h2>
<div class="grid"><div class="card"><h3>Last 7 days</h3>{_channels(r["channels"]["7"])}</div>
<div class="card"><h3>Last 30 days</h3>{_channels(r["channels"]["30"])}</div></div>
<div class="note">Engagement = likes + comments + shares + saves, as a share of views.</div>
<h2 id="working">What's working, and what isn't</h2>
<div class="how">For every test with enough data: the best and the worst option. Score is 0-100 (how a video ranks against the others on the
same channel: views 40%, watch time 30%, shares and saves 15%, comments 15%). An option is trusted after {cfg["analysis"]["min_posts_per_value"]} videos.</div>
<div class="grid g2"><div class="card"><h3><span class="dot" style="background:var(--good)"></span>Working</h3>{_verdicts(v["working"], "Not enough data yet: the new tests started on 2026-12-12.")}</div>
<div class="card"><h3><span class="dot" style="background:var(--critical)"></span>Not working</h3>{_verdicts(v["not_working"], "Not enough data yet.")}</div></div>
<div class="note">Still collecting data: {early}.</div>
<h2 id="tests">All tests</h2><div class="how">Light bars have fewer than {cfg["analysis"]["min_posts_per_value"]} videos. New videos pick little-tested options first, then lean {int(cfg["analysis"]["exploit_share"] * 100)}% toward what scores best.</div>
<div class="grid g3">{tests}</div>
<h2 id="hashtags">Hashtags</h2><div class="card"><div class="scroll"><table><thead><tr><th>Hashtag</th><th class="r">Score</th><th class="r">Avg views / video</th><th class="r">Videos</th><th>Data</th></tr></thead>
<tbody>{tag_rows or '<tr><td colspan="5" class="note">No scored videos yet.</td></tr>'}</tbody></table></div>
<div class="note">Every post gets 3-5 tags from the pool in config.toml; no tag is used twice on the same day.</div></div>
<h2 id="videos">Every video</h2><div class="card"><div class="scroll"><table id="vids"><thead><tr><th>Posted</th><th>Video</th><th class="r">Score</th><th class="r">Views</th>
{"".join(f'<th class="r">{SHORT[p]}</th>' for p in analysis.PLATFORMS)}<th class="r">Likes</th><th class="r">Comments</th><th class="r">Shares</th><th class="r">Watched</th><th>Tested</th></tr></thead>
<tbody>{vids or '<tr><td colspan="13" class="note">No scored videos yet.</td></tr>'}</tbody></table></div>
<div class="note">Animations from the last 60 days that are at least {cfg["analysis"]["early_age_days"]} days old. Click a header to sort. Watched = average share of the video watched (Instagram and TikTok).</div></div>
{f'<h2>Failed posts (7 days)</h2><div class="card"><ul>{failed}</ul></div>' if failed else ''}
</main><script>
document.querySelectorAll('table').forEach(t=>t.querySelectorAll('th').forEach((th,i)=>th.onclick=()=>{{const tb=t.tBodies[0];
const rows=[...tb.rows];const dir=th.dataset.d=th.dataset.d==='1'?'-1':'1';const n=s=>{{s=s.replace(/,/g,'');const m=parseFloat(s);return isNaN(m)?null:m*(/k\b/.test(s)?1e3:/M\b/.test(s)?1e6:1)}};
rows.sort((a,b)=>{{const x=a.cells[i].innerText,y=b.cells[i].innerText,p=n(x),q=n(y);return (p!==null&&q!==null?p-q:x.localeCompare(y))*dir}}).forEach(r=>tb.appendChild(r));}}));
</script></body></html>"""
    out = out or (cfg.path("reports") / "dashboard.html")
    out.write_text(page)
    return out
