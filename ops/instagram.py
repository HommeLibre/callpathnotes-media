#!/usr/bin/env python3
"""Instagram half of the daily Buffer scheduling, so the scheduled assistant only
has to upload and create the posts (runbook: direct/INSTAGRAM.md).

  instagram.py due                      posts to create today, as JSON: id, dueAt, video, text
  instagram.py record ID POST_ID DUEAT  note a created post in direct/instagram-published.json
  instagram.py stats FILE               write stats/instagram.json from Buffer's figures

Every video released on another network goes to Instagram once, oldest first. A
video never goes out on Instagram before its slot on the other networks. The
account is new, so the number of posts a day grows by steps (`instagram.ramp` of
ops/settings.json, counted from the first recorded post); once the older videos are
all out, Instagram follows the pace of the other networks. Standard library only.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan  # noqa: E402

PUBLISHED = plan.ROOT / "direct" / "instagram-published.json"
STATS = plan.ROOT / "stats" / "instagram.json"
RAW = "https://raw.githubusercontent.com/HommeLibre/callpathnotes-media/media/videos/"
FIELDS = ("views", "likes", "comments", "shares")
MARGIN = dt.timedelta(minutes=20)


def caption(script):
    post = script.get("post", {})
    return str(post.get("instagram") or post.get("linkedin") or "").strip()


def paris(text):
    return dt.datetime.fromisoformat(str(text).replace("Z", "+00:00")).astimezone(plan.PARIS)


def releases():
    """Video id -> first moment it is, or will be, public on another network."""
    out = {}

    def note(vid, when):
        out[vid] = min(when, out.get(vid, when))

    for v in plan.youtube()["videos"]:
        if v.get("id") and v.get("privacy") == "public":
            note(v["id"], paris(v["published_at"]))
    for vid, nets in plan.load(plan.ROOT / "direct" / "published.json", {}).items():
        for n in nets.values():
            if n.get("publishAt") or n.get("at"):
                note(vid, paris(n.get("publishAt") or n["at"]))
    for vid, n in plan.load(plan.ROOT / "direct" / "tiktok-published.json", {}).items():
        if n.get("dueAt"):
            note(vid, paris(n["dueAt"]))
    for e in plan.plan_entries():
        note(e["id"], dt.datetime.fromisoformat(f"{e['date']}T{e.get('time', '17:00')}").replace(tzinfo=plan.PARIS))
    return out


def limit_of(day, published, ramp):
    """Posts allowed on `day`: ramp = [[days, posts a day], ...], the last step stays."""
    first = min((paris(p["dueAt"]).date() for p in published.values()), default=day)
    age = (day - first).days
    for days, posts in ramp:
        if age < days:
            return posts
        age -= days
    return ramp[-1][1]


def due(now, published, conf):
    today = now.date()
    slots = [dt.datetime.fromisoformat(f"{today}T{t}").replace(tzinfo=plan.PARIS) for t in conf["times"]]
    already = sum(paris(p["dueAt"]).date() == today for p in published.values())
    left = limit_of(today, published, conf["ramp"]) - already
    used = {paris(p["dueAt"]) for p in published.values()}
    slots = [s for s in slots if s > now + MARGIN and s not in used]
    if left <= 0 or not slots:
        return []
    # Few posts in a long day: spread them instead of taking the first slots in a row.
    if left < len(slots):
        slots = [slots[(2 * i + 1) * len(slots) // (2 * left)] for i in range(left)]
    scripts = plan.scripts()
    waiting = sorted((when, vid) for vid, when in releases().items()
                     if vid not in published and vid in scripts and caption(scripts[vid])
                     and (plan.ROOT / "videos" / f"{vid}.mp4").exists())
    out = []
    for slot in slots:
        if waiting and waiting[0][0] <= slot:
            _, vid = waiting.pop(0)
            out.append({"id": vid, "dueAt": slot.isoformat(timespec="seconds"),
                        "video": f"{RAW}{vid}.mp4", "text": caption(scripts[vid])})
    return out


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def stats(path):
    """Same rules as tiktok_stats.py: keep the best known count, refuse an empty list."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    posts = data.get("posts") or []
    if not posts:
        print("no post in the input: stats/instagram.json left as it is", file=sys.stderr)
        return 1
    heads = {caption(s)[:40]: vid for vid, s in plan.scripts().items() if caption(s)}
    videos, unmatched = plan.load(STATS, {}).get("videos", {}), []
    for p in posts:
        head = str(p.get("text", "")).strip()[:40]
        vid = heads.get(head)
        if not vid:
            unmatched.append(head)
            continue
        old = videos.get(vid, {})
        videos[vid] = {f: max(int(p.get(f) or 0), int(old.get(f) or 0)) for f in FIELDS}
        if p.get("url") or old.get("url"):
            videos[vid]["url"] = p.get("url") or old["url"]
    total = {"posts": len(videos), **{f: sum(v[f] for v in videos.values()) for f in FIELDS}}
    write(STATS, {"collected_at": dt.datetime.now(plan.PARIS).isoformat(timespec="seconds"),
                  "metrics_updated_at": data.get("metricsUpdatedAt", ""),
                  "source": "Buffer (refreshed once a day)", "total": total, "videos": dict(sorted(videos.items()))})
    print(json.dumps({"total": total, "unmatched": unmatched}, ensure_ascii=False))
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("due").add_argument("--now", help="ISO time with offset, to try another moment")
    r = sub.add_parser("record")
    for name in ("id", "post_id", "due_at"):
        r.add_argument(name)
    sub.add_parser("stats").add_argument("file")
    o = p.parse_args()
    published = plan.load(PUBLISHED, {})
    if o.cmd == "stats":
        return stats(o.file)
    if o.cmd == "record":
        if o.id in published:
            print(f"{o.id} is already recorded: nothing changed", file=sys.stderr)
            return 1
        published[o.id] = {"buffer_post": o.post_id, "dueAt": paris(o.due_at).isoformat(timespec="seconds"),
                           "at": dt.datetime.now(plan.PARIS).isoformat(timespec="seconds")}
        write(PUBLISHED, published)
        return 0
    now = paris(o.now) if o.now else dt.datetime.now(plan.PARIS)
    print(json.dumps(due(now, published, plan.load(plan.ROOT / "ops" / "settings.json", {})["instagram"]),
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
