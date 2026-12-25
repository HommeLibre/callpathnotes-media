#!/usr/bin/env python3
"""Deterministic half of the daily production run, so the scheduled assistant
only has to write scripts and copy figures.

  plan.py next-id               number for the next script (e.g. 007)
  plan.py schedule --per-day 5  give every finished, unscheduled video the next free slot
                                (5 a day at the --times; YouTube direct, LinkedIn+TikTok Buffer)
  plan.py schedule --cadence 2  older mode: one video every 2 days, all networks by Buffer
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
SCHEDULE = ROOT / "buffer-plan.json"   # LinkedIn + TikTok posts (07:03 task); schedule.json is kept empty for the retired task
PARIS = ZoneInfo("Europe/Paris")
_SETTINGS = json.loads((ROOT / "ops" / "settings.json").read_text(encoding="utf-8")) if (ROOT / "ops" / "settings.json").exists() else {}
LINKEDIN_TIMES = set(_SETTINGS.get("linkedinTimes", ["08:30"]))
# Videos on hold (ops/paused.json): kept, but never given a slot while listed.
PAUSED = set(json.loads((ROOT / "ops" / "paused.json").read_text(encoding="utf-8")).get("ids", [])) if (ROOT / "ops" / "paused.json").exists() else set()
EXTRA = {e["series"]: e["times"] for e in _SETTINGS.get("extraSeries", []) if e.get("times")}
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
    """Publication plan from both routes: buffer-plan.json (Buffer) and direct/queue.json."""
    entries = [dict(e, route="buffer") for e in load(SCHEDULE, []) if e.get("mode", "publish") == "publish"]
    entries += [dict(e, route="direct") for e in load(ROOT / "direct" / "queue.json", [])]
    return entries


def rotation_key(item):
    """Interleave series: episode 1 of every series, then episode 2, and so on."""
    vid, script = item
    ep = str(script.get("episode", ""))
    num = ep.rsplit(" ", 1)[-1]
    return (int(num) if num.isdigit() else 0, script.get("series", ""), vid)


def cmd_render_order(opts):
    todo = [(v, s) for v, s in scripts().items() if not (ROOT / "videos" / f"{v}.mp4").exists()]
    todo.sort(key=rotation_key)
    print(" ".join(v for v, _ in todo[:opts.max]))
    print(len(todo), file=sys.stderr)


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


def write_list(path, entries):
    lines = ",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in entries)
    path.write_text("[\n" + lines + "\n]\n", encoding="utf-8")


def cmd_schedule(opts):
    if opts.per_day:
        return schedule_slots(opts)
    schedule = load(SCHEDULE, [])
    today = dt.datetime.now(PARIS).date()
    planned = {e["id"] for e in plan_entries()}
    done = published_ids()
    dates = [dt.date.fromisoformat(e["date"]) for e in plan_entries()]
    last = max(dates, default=today)
    added = []
    for vid in sorted(scripts()):
        if vid in PAUSED or vid in planned or vid in done or not (ROOT / "videos" / f"{vid}.mp4").exists():
            continue
        # Never today: the 07:03 scheduling task may already have run.
        weekdays_from = dt.date.fromisoformat(opts.weekdays_from) if opts.weekdays_from else None
        day = next_slot(last, opts.cadence, weekdays_from, today + dt.timedelta(days=1))
        schedule.append({"date": day.isoformat(), "id": vid, "mode": "publish"})
        added.append({"id": vid, "date": day.isoformat()})
        last = day
    if added:
        schedule.sort(key=lambda e: (e["date"], e["id"]))
        write_list(SCHEDULE, schedule)
    print(json.dumps({"added": added}, ensure_ascii=False))


def schedule_slots(opts):
    """Several videos a day: each finished, unplanned video takes the first free
    slot from tomorrow on. YouTube goes by the direct route (direct/queue.json,
    released by YouTube at the slot time), LinkedIn and TikTok by Buffer
    (buffer-plan.json, posts created by the 06:55 task on the day itself)."""
    times = [t.strip() for t in opts.times.split(",") if t.strip()][:opts.per_day]
    arch_times = [t.strip() for t in opts.arch_times.split(",") if t.strip()]
    arch_series = opts.arch_series.strip()
    schedule = load(SCHEDULE, [])
    queue_path = ROOT / "direct" / "queue.json"
    queue = load(queue_path, [])
    today = dt.datetime.now(PARIS).date()
    planned = {e["id"] for e in plan_entries()}
    done = published_ids()
    taken = {(e["date"], e.get("time", "17:00")) for e in plan_entries()}
    day, added = today + dt.timedelta(days=1), []
    start = day
    for vid, script in sorted(scripts().items(), key=rotation_key):
        # oneOff: published at once by hand or by Astra, never given a slot.
        if script.get("oneOff") or vid in PAUSED or vid in planned or vid in done or not (ROOT / "videos" / f"{vid}.mp4").exists():
            continue
        # Architecture episodes have their own daily slots, on top of the others.
        # So has every series of "extraSeries" in ops/settings.json.
        pool = arch_times if arch_series and arch_times and script.get("series") == arch_series else EXTRA.get(script.get("series"), times)
        day = start
        while True:
            free = [t for t in pool if (day.isoformat(), t) not in taken]
            if free:
                break
            day += dt.timedelta(days=1)
        slot = (day.isoformat(), free[0])
        taken.add(slot)
        # LinkedIn: one post a day at most (profile with no network, limits hit on 21/12).
        nets = ["linkedin", "tiktok"] if slot[1] in LINKEDIN_TIMES else ["tiktok"]
        schedule.append({"date": slot[0], "time": slot[1], "id": vid, "mode": "publish", "networks": nets})
        queue.append({"id": vid, "date": slot[0], "time": slot[1], "networks": ["youtube"]})
        added.append({"id": vid, "date": slot[0], "time": slot[1]})
    if added:
        schedule.sort(key=lambda e: (e["date"], e.get("time", "17:00"), e["id"]))
        queue.sort(key=lambda e: (e["date"], e.get("time", "17:00"), e["id"]))
        write_list(SCHEDULE, schedule)
        write_list(queue_path, queue)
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
        "unscheduled": [v["id"] for v in videos if v["stage"] == "rendered" and v["id"] not in PAUSED],
        "missing_video": [v["id"] for v in videos if v["stage"] == "script"],
        "last_planned": max((e["date"] for e in plan.values()), default=""),
    }, ensure_ascii=False, indent=1))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("next-id").set_defaults(fn=cmd_next_id)
    r = sub.add_parser("render-order", help="scripts without a video, series interleaved")
    r.add_argument("--max", type=int, default=25)
    r.set_defaults(fn=cmd_render_order)
    s = sub.add_parser("schedule")
    s.add_argument("--cadence", type=int, default=2, choices=(1, 2, 3, 7))
    s.add_argument("--per-day", type=int, default=0, choices=range(0, 7),
                   help="videos a day (0: one every --cadence days, Buffer only)")
    s.add_argument("--times", default="08:30,11:00,13:30,17:00,19:30",
                   help="slot times, Paris; YouTube uploads them at the 06:21 run, so keep them before 22:00")
    s.add_argument("--arch-times", default="", help="extra slot times for the architecture series")
    s.add_argument("--arch-series", default="", help="series name that goes to --arch-times")
    s.add_argument("--weekdays-from", default=WEEKDAYS_FROM,
                   help="from this date on, one video per working day (empty string to disable)")
    s.set_defaults(fn=cmd_schedule)
    sub.add_parser("snapshot").set_defaults(fn=cmd_snapshot)
    opts = p.parse_args()
    opts.fn(opts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
