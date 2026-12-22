#!/usr/bin/env python3
"""Write stats/widget.json, the small public file the owner's Android widget reads.

  widget_feed.py --ideas 3 --li-reactions 4 --li-impressions 120 \
                 --alert "one French sentence, or nothing"

An option left out keeps its last value. YouTube and TikTok figures and the plan come
from the repository itself (stats/youtube.json, stats/tiktok.json written by
tiktok_stats.py, stats/instagram.json written by instagram.py, buffer-plan.json, direct/queue.json). Nothing private goes in:
the repository is public. Standard library only.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan  # noqa: E402

OUT = plan.ROOT / "stats" / "widget.json"


DAYS_BACK, DAYS_AHEAD = 7, 7


def before_value(feed, *path):
    for key in path:
        feed = (feed or {}).get(key)
    return feed or 0


def day_list(scripts, yt, tiktok, instagram):
    """One row per video, from 7 days back to 7 days ahead, for the widget's list by day.

    The slot is the planned one, else the moment YouTube released it (videos published by
    hand). YouTube views are not here: the widget reads the fresher stats/youtube.json."""
    rows = {}
    for v in yt.get("videos", []):
        if v.get("id") and v.get("privacy") == "public":
            at = dt.datetime.fromisoformat(v["published_at"].replace("Z", "+00:00")).astimezone(plan.PARIS)
            rows[v["id"]] = {"date": at.date().isoformat(), "time": at.strftime("%H:%M")}
    for e in plan.plan_entries():
        rows[e["id"]] = {"date": e["date"], "time": e.get("time", "17:00")}
    today = dt.datetime.now(plan.PARIS).date()
    first, last = (today - dt.timedelta(days=DAYS_BACK)).isoformat(), (today + dt.timedelta(days=DAYS_AHEAD)).isoformat()
    out = []
    for vid, slot in rows.items():
        if not first <= slot["date"] <= last:
            continue
        row = {"id": vid, "title": scripts.get(vid, {}).get("title", vid)[:80], **slot}
        if vid in tiktok:
            row["tt"] = tiktok[vid]["views"]
        if vid in instagram:
            row["ig"] = instagram[vid]["views"]
        out.append(row)
    return sorted(out, key=lambda r: (r["date"], r["time"], r["id"]))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ideas", type=int, default=None, help="ideas approved or proposed, waiting")
    p.add_argument("--li-reactions", type=int, default=None)
    p.add_argument("--li-impressions", type=int, default=None)
    p.add_argument("--alert", default=None, help="one short French sentence when something needs the owner")
    o = p.parse_args()

    before = plan.load(OUT, {})
    keep = lambda new, *path: new if new is not None else before_value(before, *path)
    scripts = plan.scripts()
    yt = plan.youtube()
    ch = yt.get("channel", {})
    done = plan.published_ids()
    upcoming = []
    for e in sorted(plan.plan_entries(), key=lambda e: (e["date"], e.get("time", "17:00"))):
        if e["id"] in done and e.get("route") == "direct":
            continue
        nets = e.get("networks") or (["youtube", "linkedin", "tiktok"] if e.get("route") == "buffer" else ["youtube"])
        upcoming.append({"id": e["id"], "title": scripts.get(e["id"], {}).get("title", e["id"]),
                         "date": e["date"], "time": e.get("time", "17:00"), "networks": nets})
    # Posts scheduled by hand in Buffer outside schedule.json (catch-up of older videos).
    for e in plan.load(plan.ROOT / "ops" / "catchup.json", []):
        upcoming.append({"id": e["id"], "title": scripts.get(e["id"], {}).get("title", e["id"]),
                         "date": e["date"], "time": e.get("time", "17:00"), "networks": e["networks"]})
    merged = {}
    for u in upcoming:   # one row per video and slot, networks of both routes together
        m = merged.setdefault((u["id"], u["date"], u["time"]), dict(u, networks=[]))
        m["networks"] += [n for n in u["networks"] if n not in m["networks"]]
    upcoming = sorted(merged.values(), key=lambda u: (u["date"], u["time"]))
    today = dt.datetime.now(plan.PARIS).date().isoformat()
    upcoming = [u for u in upcoming if u["date"] >= today][:8]

    tt = plan.load(plan.ROOT / "stats" / "tiktok.json", {})
    ig = plan.load(plan.ROOT / "stats" / "instagram.json", {})
    feed = {
        "updatedAt": dt.datetime.now(plan.PARIS).isoformat(timespec="seconds"),
        "youtube": {"subscribers": ch.get("subscribers") or 0, "views": ch.get("views") or 0,
                    "videoViews": sum(v.get("views") or 0 for v in yt.get("videos", []))},
        "tiktok": {k: tt.get("total", {}).get(k, 0) for k in ("views", "likes", "posts")},
        # None until Instagram has figures: the widget then leaves the network out.
        "instagram": {k: ig["total"].get(k, 0) for k in ("views", "likes", "posts")} if ig.get("total") else None,
        "linkedin": {"reactions": keep(o.li_reactions, "linkedin", "reactions"),
                     "impressions": keep(o.li_impressions, "linkedin", "impressions")},
        "ideasPending": keep(o.ideas, "ideasPending"),
        "upcoming": upcoming,
        "videos": day_list(scripts, yt, tt.get("videos", {}), ig.get("videos", {})),
        "alert": before.get("alert") if o.alert is None else o.alert.strip()[:140] or None,
    }
    OUT.write_text(json.dumps(feed, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(feed, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
