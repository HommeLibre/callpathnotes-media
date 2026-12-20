#!/usr/bin/env python3
"""Brings the title, description and tags of videos already on YouTube in line
with their scripts (post.youtube). Changes nothing else: not the file, not the
visibility, not the publication date.

  metadata.py               every public video that has a script
  metadata.py 001-loop ...  only these

Runs on GitHub Actions with the YT_CREDENTIALS secret. Standard library only.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "direct"))
from publish import ApiError, http, youtube_metadata, youtube_token  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
API = "https://www.googleapis.com/youtube/v3"


def main():
    wanted = set(sys.argv[1:])
    stats = json.loads((ROOT / "stats" / "youtube.json").read_text(encoding="utf-8"))
    online = {v["id"]: v["video_id"] for v in stats["videos"] if v.get("id")}
    published = ROOT / "direct" / "published.json"
    if published.exists():
        for vid, nets in json.loads(published.read_text(encoding="utf-8")).items():
            if "id" in nets.get("youtube", {}):
                online[vid] = nets["youtube"]["id"]
    todo = {k: v for k, v in sorted(online.items()) if not wanted or k in wanted}
    missing = wanted - set(todo)
    if missing:
        print(f"not on YouTube, skipped: {', '.join(sorted(missing))}")
    if not todo:
        print("nothing to update")
        return 0
    token = youtube_token()
    failures = 0
    for vid, yt_id in todo.items():
        script = ROOT / "scripts" / f"{vid}.json"
        if not script.exists():
            continue
        post = json.loads(script.read_text(encoding="utf-8"))["post"]
        snippet = youtube_metadata(post, "public", "")["snippet"]
        try:
            http("PUT", f"{API}/videos?part=snippet",
                 {"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"},
                 json.dumps({"id": yt_id, "snippet": snippet}).encode())
            print(f"{vid} ({yt_id}): updated, {len(snippet.get('tags', []))} tags, "
                  f"description {len(snippet['description'])} characters")
        except ApiError as e:
            failures += 1
            print(f"FAILED {vid} ({yt_id}): {e}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
