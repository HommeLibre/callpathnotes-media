#!/usr/bin/env python3
"""TikTok without limit, for free: keep the TikTok queue of Buffer topped up.

Buffer's free plan holds 10 scheduled posts per channel at a time, and a place
frees up every time a post goes out. This script, run every 30 minutes by
GitHub Actions, fills the free places of the TikTok channel from
direct/tiktok-queue.json, so any number of videos go out over time without
anyone touching a computer. Buffer is an audited TikTok partner: the videos are
published publicly, which TikTok's own API refuses to personal tools.

  tiktok_buffer.py check          verify the key and show the TikTok queue
  tiktok_buffer.py fill           fill the free places from the queue file
  tiktok_buffer.py fill --dry-run show what would be scheduled

Secret (GitHub Actions): BUFFER_API_KEY, created at publish.buffer.com/settings/api.
Standard library only.
"""
import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "direct" / "tiktok-queue.json"
RECORD = ROOT / "direct" / "tiktok-published.json"
BUFFER_ROUTE = ROOT / "schedule.json"  # videos the holiday Buffer task already handles
PARIS = ZoneInfo("Europe/Paris")
API = "https://api.buffer.com"
UPLOAD = "https://uploads.buffer.com/uploads/url"
ORGANIZATION = os.environ.get("BUFFER_ORGANIZATION_ID", "6b27a8bb2fad368696ae3ec0")
TIKTOK_CHANNEL = os.environ.get("BUFFER_TIKTOK_CHANNEL_ID", "6b27cb4f01be4a856c86d46d")
VIDEO_URL = "https://raw.githubusercontent.com/HommeLibre/callpathnotes-media/media/videos/{id}.mp4"
LIMIT = int(os.environ.get("BUFFER_QUEUE_LIMIT", "10"))
# Places left free for the other routes (the holiday task, manual posts).
RESERVE = int(os.environ.get("BUFFER_RESERVE", "2"))
DEFAULT_TIME = "18:00"


class ApiError(Exception):
    pass


def key():
    value = os.environ.get("BUFFER_API_KEY", "").strip()
    if not value:
        raise ApiError("missing secret BUFFER_API_KEY")
    return value


def http(url, body, extra=None, timeout=90):
    headers = {"Authorization": f"Bearer {key()}", "Content-Type": "application/json",
               "User-Agent": "callpathnotes-publisher"}
    headers.update(extra or {})
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise ApiError(f"{url} -> HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:800]}") from None


def gql(query):
    _, data = http(API, {"query": query})
    if data.get("errors"):
        raise ApiError("GraphQL: " + "; ".join(e.get("message", "?") for e in data["errors"]))
    return data["data"]


def s(value):
    """GraphQL string literal (JSON escaping is valid GraphQL escaping)."""
    return json.dumps(value, ensure_ascii=False)


def scheduled_tiktok_posts():
    data = gql(
        "query { posts(first: 50, input: {organizationId: %s, filter: {status: [scheduled], channelIds: [%s]}}) "
        "{ edges { node { id dueAt text } } } }" % (s(ORGANIZATION), s(TIKTOK_CHANNEL)))
    return [e["node"] for e in data["posts"]["edges"]]


def upload_video(video_id):
    _, asset = http(UPLOAD, {"url": VIDEO_URL.format(id=video_id),
                             "metadata": {"name": f"{video_id}.mp4", "organizationId": ORGANIZATION}},
                    {"Prefer": "wait=60"}, timeout=120)
    asset_id = asset.get("id")
    if not asset_id:
        raise ApiError(f"upload returned no asset id: {asset}")
    wait = 5
    for _ in range(8):
        if asset.get("status") == "ready":
            return asset_id
        if asset.get("status") == "failed":
            raise ApiError(f"Buffer could not process {video_id}.mp4")
        time.sleep(wait)
        wait = min(wait * 2, 60)
        try:
            items = gql("query { assets(input: {organizationId: %s, ids: [%s]}) { id status } }"
                        % (s(ORGANIZATION), s(asset_id)))["assets"]
            asset = items[0] if isinstance(items, list) and items else asset
        except ApiError:
            pass  # status query shape unknown: carry on, createPost accepts a processing asset
    return asset_id


def create_post(text, asset_id, due_at):
    if due_at:
        when = 'mode: customScheduled, dueAt: %s' % s(due_at)
    else:
        when = "mode: addToQueue"
    data = gql(
        "mutation { createPost(input: {channelId: %s, text: %s, schedulingType: automatic, %s, "
        "assets: [{video: {id: %s}}], metadata: {tiktok: {isAiGenerated: true}}}) "
        "{ ... on PostActionSuccess { post { id dueAt } } ... on MutationError { message } } }"
        % (s(TIKTOK_CHANNEL), s(text), when, s(asset_id)))["createPost"]
    if "post" not in data:
        raise ApiError(f"createPost refused: {data.get('message', data)}")
    return data["post"]


def load(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def due_at(entry, now):
    """ISO time for a dated entry, or None (next free slot of the Buffer queue)."""
    if not entry.get("date"):
        return None
    when = dt.datetime.fromisoformat(f"{entry['date']}T{entry.get('time', DEFAULT_TIME)}").replace(tzinfo=PARIS)
    if when <= now + dt.timedelta(minutes=20):
        return None  # date passed: go out at the next free slot rather than never
    return when.isoformat()


def fill(dry_run, force):
    record = load(RECORD, {})
    buffer_route = {e["id"] for e in load(BUFFER_ROUTE, [])}
    queue = load(QUEUE, [])
    scheduled = [] if dry_run and not os.environ.get("BUFFER_API_KEY") else scheduled_tiktok_posts()
    free = LIMIT - RESERVE - len(scheduled)
    print(f"TikTok queue in Buffer: {len(scheduled)} scheduled, {max(free, 0)} place(s) for this route")
    now = dt.datetime.now(PARIS)
    failures = []
    for entry in queue:
        vid = entry["id"]
        if vid in record:
            continue
        if vid in buffer_route and not force:
            print(f"{vid}: skipped, already handled by the holiday Buffer task (schedule.json)")
            continue
        if free <= 0:
            print("no free place left; the rest waits for the next run")
            break
        script = ROOT / "scripts" / f"{vid}.json"
        if not script.exists() or not (ROOT / "videos" / f"{vid}.mp4").exists():
            failures.append(f"{vid}: script or video missing in the repository")
            continue
        text = json.loads(script.read_text(encoding="utf-8"))["post"]["tiktok"]
        when = due_at(entry, now)
        if dry_run:
            print(f"{vid}: would schedule on TikTok {when or 'at the next free slot'}: {text[:60]}...")
            free -= 1
            continue
        try:
            post = create_post(text, upload_video(vid), when)
        except (ApiError, KeyError, OSError) as e:
            failures.append(f"{vid}: {e}")
            print(f"FAILED {vid}: {e}", file=sys.stderr)
            continue
        record[vid] = {"buffer_post": post["id"], "dueAt": post.get("dueAt"),
                       "at": now.isoformat(timespec="seconds")}
        RECORD.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
        free -= 1
        print(f"{vid}: scheduled on TikTok for {post.get('dueAt')}")
    return failures


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=("check", "fill"))
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--force", action="store_true", help="also take ids of schedule.json")
    opts = p.parse_args()
    try:
        if opts.command == "check":
            posts = scheduled_tiktok_posts()
            print(f"Buffer OK: {len(posts)} TikTok post(s) scheduled (limit {LIMIT}, reserve {RESERVE})")
            for post in posts:
                print(f"  {post.get('dueAt')}  {(post.get('text') or '')[:50]}")
            return 0
        failures = fill(opts.dry_run, opts.force)
    except ApiError as e:
        print(f"FAILED: {e}", file=sys.stderr)
        return 1
    for f in failures:
        print(f"FAILED {f}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
