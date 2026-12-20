#!/usr/bin/env python3
"""Collects the public figures of the YouTube channel and writes them to
stats/youtube.json (latest picture) and stats/history.csv (one line per video
and per day, so growth can be charted).

Runs on GitHub Actions with the same YT_CREDENTIALS secret as the publisher.
Read-only on YouTube. Standard library only.
"""
import csv
import datetime as dt
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "direct"))
from publish import ApiError, http, youtube_token  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "stats" / "youtube.json"
HISTORY = ROOT / "stats" / "history.csv"
PARIS = ZoneInfo("Europe/Paris")
API = "https://www.googleapis.com/youtube/v3"
FIELDS = ["date", "video_id", "id", "views", "likes", "comments", "subscribers"]


def get(token, path):
    _, _, raw = http("GET", f"{API}/{path}", {"Authorization": f"Bearer {token}"})
    return json.loads(raw)


def our_ids():
    """YouTube video id -> our script id, from what the direct route recorded."""
    path = ROOT / "direct" / "published.json"
    published = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    return {v["youtube"]["id"]: k for k, v in published.items() if "id" in v.get("youtube", {})}


def titles():
    """Normalised YouTube title -> our script id, for videos sent through Buffer."""
    out = {}
    for f in sorted((ROOT / "scripts").glob("*.json")):
        try:
            s = json.loads(f.read_text(encoding="utf-8"))
            out[norm(s["post"]["youtube"]["title"])] = s["id"]
        except (ValueError, KeyError):
            continue
    return out


def norm(text):
    return "".join(c for c in text.lower() if c.isalnum())


def main():
    token = youtube_token()
    ch = get(token, "channels?part=snippet,statistics,contentDetails&mine=true")["items"][0]
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], ""
    while True:
        r = get(token, f"playlistItems?part=contentDetails&maxResults=50&playlistId={uploads}"
                       + (f"&pageToken={page}" if page else ""))
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        page = r.get("nextPageToken", "")
        if not page:
            break
    by_yt, by_title, videos = our_ids(), titles(), []
    for i in range(0, len(ids), 50):
        r = get(token, "videos?part=snippet,statistics,status,contentDetails&id=" + ",".join(ids[i:i + 50]))
        for v in r.get("items", []):
            st = v.get("statistics", {})
            videos.append({
                "id": by_yt.get(v["id"]) or by_title.get(norm(v["snippet"]["title"])) or "",
                "video_id": v["id"],
                "url": f"https://www.youtube.com/shorts/{v['id']}",
                "title": v["snippet"]["title"],
                "published_at": v["snippet"]["publishedAt"],
                "privacy": v["status"]["privacyStatus"],
                "publish_at": v["status"].get("publishAt", ""),
                "views": int(st.get("viewCount", 0)),
                "likes": int(st.get("likeCount", 0)),
                "comments": int(st.get("commentCount", 0)),
            })
    videos.sort(key=lambda v: v["published_at"], reverse=True)
    cs = ch["statistics"]
    now = dt.datetime.now(PARIS)
    data = {
        "collected_at": now.isoformat(timespec="seconds"),
        "channel": {
            "id": ch["id"], "title": ch["snippet"]["title"],
            "subscribers": int(cs.get("subscriberCount", 0)),
            "views": int(cs.get("viewCount", 0)),
            "videos": int(cs.get("videoCount", 0)),
        },
        "videos": videos,
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    # History: one line per video and per day; a second run the same day replaces the day's lines.
    today = now.date().isoformat()
    rows = []
    if HISTORY.exists():
        with HISTORY.open(encoding="utf-8", newline="") as f:
            rows = [r for r in csv.DictReader(f) if r["date"] != today]
    subs = data["channel"]["subscribers"]
    rows.append({"date": today, "video_id": "CHANNEL", "id": "", "views": data["channel"]["views"],
                 "likes": "", "comments": "", "subscribers": subs})
    for v in videos:
        if v["privacy"] == "public":
            rows.append({"date": today, "video_id": v["video_id"], "id": v["id"], "views": v["views"],
                         "likes": v["likes"], "comments": v["comments"], "subscribers": ""})
    with HISTORY.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{data['channel']['title']}: {subs} subscribers, {data['channel']['views']} views, "
          f"{len(videos)} videos ({sum(v['privacy'] == 'public' for v in videos)} public)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ApiError, KeyError, IndexError, OSError) as e:
        print(f"FAILED: {e}", file=sys.stderr)
        sys.exit(1)
