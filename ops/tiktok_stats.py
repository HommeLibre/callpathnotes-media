#!/usr/bin/env python3
"""Write stats/tiktok.json from the TikTok figures that Buffer returns.

  tiktok_stats.py /tmp/tiktok.json

Buffer is the only free source without a key of our own, and only the Claude tasks
reach it (connector). The input is what they copy from `list_posts` (TikTok channel,
status sent, includeMetrics true):

  {"metricsUpdatedAt": "<the newest one>", "posts": [
     {"text": "<at least the first 40 characters>", "views": 0, "likes": 0, "comments": 0, "shares": 0}]}

A video keeps its highest known count: Buffer and TikTok start at 0 and fill in a
day later, and Buffer's free plan forgets posts after 30 days. Refuses an empty list, so
a failed read never erases good figures. Standard library only.
"""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan  # noqa: E402

OUT = plan.ROOT / "stats" / "tiktok.json"
FIELDS = ("views", "likes", "comments", "shares")


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    posts = data.get("posts") or []
    if not posts:
        print("no post in the input: stats/tiktok.json left as it is", file=sys.stderr)
        return 1
    texts = {vid: s.get("post", {}).get("tiktok", "").strip()[:40] for vid, s in plan.scripts().items()}
    videos = plan.load(OUT, {}).get("videos", {})
    unmatched = []
    for p in posts:
        head = str(p.get("text", "")).strip()[:40]
        vid = next((v for v, t in texts.items() if t and t == head), None)
        if not vid:
            unmatched.append(head)
            continue
        old = videos.get(vid, {})
        videos[vid] = {f: max(int(p.get(f) or 0), int(old.get(f) or 0)) for f in FIELDS}
    out = {
        "collected_at": dt.datetime.now(plan.PARIS).isoformat(timespec="seconds"),
        "metrics_updated_at": data.get("metricsUpdatedAt", ""),
        "source": "Buffer (refreshed once a day)",
        "total": {"posts": len(videos), **{f: sum(v[f] for v in videos.values()) for f in FIELDS}},
        "videos": dict(sorted(videos.items())),
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"total": out["total"], "unmatched": unmatched}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
