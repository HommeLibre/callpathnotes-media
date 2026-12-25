#!/usr/bin/env python3
"""Holds videos already uploaded to YouTube for a later release: they stay on
the channel, private, without a release date. A video already public is left alone.

  hold.py 020-diff-review ...

Runs on GitHub Actions with the YT_CREDENTIALS secret. Standard library only.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "direct"))
from publish import PUBLISHED, ApiError, http, load_json, youtube_token  # noqa: E402

API = "https://www.googleapis.com/youtube/v3"


def main():
    published = load_json(PUBLISHED, {})
    ids = {published[v]["youtube"]["id"]: v for v in sys.argv[1:] if "youtube" in published.get(v, {})}
    if not ids:
        print("nothing to hold")
        return 0
    auth = {"Authorization": f"Bearer {youtube_token()}"}
    _, _, raw = http("GET", f"{API}/videos?part=status&id={','.join(ids)}", auth)
    failures = 0
    for item in json.loads(raw)["items"]:
        name, status = ids[item["id"]], item["status"]
        if status["privacyStatus"] == "public":
            print(f"{name}: already public, left alone")
            continue
        # Same status, minus publishAt: the release date goes, the video stays private.
        body = {"id": item["id"], "status": {"privacyStatus": "private",
                "selfDeclaredMadeForKids": status.get("selfDeclaredMadeForKids", False)}}
        try:
            http("PUT", f"{API}/videos?part=status", {**auth, "Content-Type": "application/json"},
                 json.dumps(body).encode())
            print(f"{name}: held (private, no release date)")
        except ApiError as e:
            failures += 1
            print(f"FAILED {name}: {e}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
