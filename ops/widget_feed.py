#!/usr/bin/env python3
"""Write stats/widget.json, the small public file the owner's Android widget reads.

  widget_feed.py --ideas 3 --li-reactions 4 --li-impressions 120 --tt-views 300 \
                 --alert "one French sentence, or nothing"

YouTube figures and the upcoming plan come from the repository itself
(stats/youtube.json, buffer-plan.json, direct/queue.json). Nothing private goes in:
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


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ideas", type=int, default=0, help="ideas approved or proposed, waiting")
    p.add_argument("--li-reactions", type=int, default=0)
    p.add_argument("--li-impressions", type=int, default=0)
    p.add_argument("--tt-views", type=int, default=0)
    p.add_argument("--alert", default="", help="one short French sentence when something needs the owner")
    o = p.parse_args()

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

    feed = {
        "updatedAt": dt.datetime.now(plan.PARIS).isoformat(timespec="seconds"),
        "youtube": {"subscribers": ch.get("subscribers") or 0, "views": ch.get("views") or 0,
                    "videoViews": sum(v.get("views") or 0 for v in yt.get("videos", []))},
        "tiktok": {"views": o.tt_views},
        "linkedin": {"reactions": o.li_reactions, "impressions": o.li_impressions},
        "ideasPending": o.ideas,
        "upcoming": upcoming,
        "alert": o.alert.strip()[:140] or None,
    }
    OUT.write_text(json.dumps(feed, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(feed, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
