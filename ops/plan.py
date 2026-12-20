#!/usr/bin/env python3
"""Deterministic half of the daily production run, so the scheduled assistant
only has to write scripts and copy figures.

  plan.py next-id               number for the next script (e.g. 007)
  plan.py schedule --cadence 2  give every finished, unscheduled video the next free date
                                (every <cadence> days until --weekdays-from, then every
                                working day Monday to Friday, always at 17:00 Paris)
  plan.py snapshot              JSON picture of the channel for the phone dashboard

Standard library only.
"""
import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
SCHEDULE = ROOT / "schedule.json"
PARIS = ZoneInfo("Europe/Paris")
# Rhythm agreed with the owner on 20/12/2026: one video every two days until
# 6 January 2027, then one per working day.
WEEKDAYS_FROM = "2027-01-07"


def load(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def scripts():
    out = {}
    for f in sorted((ROOT / "scripts").glob("*.json")):
        try:
            s = json.loads(f.read_text(encoding="utf-8"))
            out[s["id"]] = s
        except (ValueError, KeyError):
            continue
    return out


def youtube():
    return load(ROOT / "stats" / "youtube.json", {"channel": {}, "videos": []})


def published_ids():
    ids = {v["id"] for v in youtube()["videos"] if v.get("id") and v.get("privacy") == "public"}
    ids |= set(load(ROOT / "direct" / "published.json", {}))
    return ids


def plan_entries():
    """Publication plan from both routes: schedule.json (Buffer) and direct/queue.json."""
    entries = [dict(e, route="buffer") for e in load(SCHEDULE, []) if e.get("mode", "publish") == "publish"]
    entries += [dict(e, route="direct") for e in load(ROOT / "direct" / "queue.json", [])]
    return entries


def cmd_next_id(_):
    nums = [int(i[:3]) for i in scripts() if i[:3].isdigit()]
    print(f"{max(nums, default=0) + 1:03d}")


def next_slot(last, cadence, weekdays_from, earliest):
    """Next publication day after `last`, never before `earliest`."""
    day = max(last + dt.timedelta(days=cadence), earliest)
    if weekdays_from is None or day < weekdays_from:
        return day
    day = max(last + dt.timedelta(days=1), weekdays_from, earliest)
    while day.weekday() >= 5:
        day += dt.timedelta(days=1)
    return day


def cmd_schedule(opts):
    schedule = load(SCHEDULE, [])
    today = dt.datetime.now(PARIS).date()
    planned = {e["id"] for e in plan_entries()}
    done = published_ids()
    dates = [dt.date.fromisoformat(e["date"]) for e in plan_entries()]
    last = max(dates, default=today)
    added = []
    for vid in sorted(scripts()):
        if vid in planned or vid in done or not (ROOT / "videos" / f"{vid}.mp4").exists():
            continue
        # Never today: the 07:03 scheduling task may already have run.
        weekdays_from = dt.date.fromisoformat(opts.weekdays_from) if opts.weekdays_from else None
        day = next_slot(last, opts.cadence, weekdays_from, today + dt.timedelta(days=1))
        schedule.append({"date": day.isoformat(), "id": vid, "mode": "publish"})
        added.append({"id": vid, "date": day.isoformat()})
        last = day
    if added:
        schedule.sort(key=lambda e: (e["date"], e["id"]))
        lines = ",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in schedule)
        SCHEDULE.write_text("[\n" + lines + "\n]\n", encoding="utf-8")
    print(json.dumps({"added": added}, ensure_ascii=False))


def cmd_snapshot(_):
    yt = youtube()
    by_id = {v["id"]: v for v in yt["videos"] if v.get("id") and v.get("privacy") == "public"}
    today = dt.datetime.now(PARIS).date().isoformat()
    plan = {}
    for e in plan_entries():
        plan.setdefault(e["id"], e)
    videos = []
    for vid, s in scripts().items():
        v = {"id": vid, "title": s.get("title", vid)}
        if vid in by_id:
            y = by_id[vid]
            v.update(stage="published", date=y["published_at"][:10],
                     youtube={"url": y["url"], "videoId": y["video_id"], "views": y["views"],
                              "likes": y["likes"], "comments": y["comments"], "publishedAt": y["published_at"]})
        elif not (ROOT / "videos" / f"{vid}.mp4").exists():
            v.update(stage="script")
        elif vid in plan:
            late = plan[vid]["date"] < today
            v.update(stage="scheduled", date=plan[vid]["date"], time=plan[vid].get("time", "17:00"))
            if late:
                v["note"] = "La date est passée et la vidéo n'apparaît pas sur YouTube : à vérifier."
        else:
            v.update(stage="rendered")
        videos.append(v)
    history = []
    hist = ROOT / "stats" / "history.csv"
    if hist.exists():
        with hist.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if r["video_id"] == "CHANNEL":
                    history.append({"date": r["date"], "ytViews": int(r["views"] or 0), "ytSubs": int(r["subscribers"] or 0)})
    ch = yt.get("channel", {})
    print(json.dumps({
        "youtube": {"collectedAt": yt.get("collected_at", ""), "subscribers": ch.get("subscribers"),
                    "views": ch.get("views"), "videos": ch.get("videos"), "publicVideos": len(by_id)},
        "history": history[-120:],
        "videos": videos,
        "unscheduled": [v["id"] for v in videos if v["stage"] == "rendered"],
        "missing_video": [v["id"] for v in videos if v["stage"] == "script"],
        "last_planned": max((e["date"] for e in plan.values()), default=""),
    }, ensure_ascii=False, indent=1))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("next-id").set_defaults(fn=cmd_next_id)
    s = sub.add_parser("schedule")
    s.add_argument("--cadence", type=int, default=2, choices=(1, 2, 3, 7))
    s.add_argument("--weekdays-from", default=WEEKDAYS_FROM,
                   help="from this date on, one video per working day (empty string to disable)")
    s.set_defaults(fn=cmd_schedule)
    sub.add_parser("snapshot").set_defaults(fn=cmd_snapshot)
    opts = p.parse_args()
    opts.fn(opts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
