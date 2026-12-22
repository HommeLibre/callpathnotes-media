#!/usr/bin/env python3
"""Publishes the day's reels on Instagram through Meta's official API, without Buffer.

  instagram_publish.py check                 verify the token (and say when it expires)
  instagram_publish.py run --minutes 300     publish the slots of the next 5 hours, each at its time
  instagram_publish.py stats                 write stats/instagram.json
  add --dry-run to `run` to see the next posts without waiting or sending anything

ops/instagram.py chooses the videos and the times. GitHub's timer is often hours late,
so one run waits for every slot of its window instead of relying on one start per slot.
Before each post the last captions of the account are read: a video that is already
online is recorded, never sent twice. Standard library only.

Credential: IG_ACCESS_TOKEN (GitHub Actions secret), the long-lived token of the
account's own Meta app, valid 60 days. Permissions: instagram_business_basic,
instagram_business_content_publish, and instagram_business_manage_insights for views.
"""
import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
import tempfile
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ops"))
sys.path.insert(0, str(ROOT / "direct"))
import instagram  # noqa: E402
import plan  # noqa: E402
from publish import ApiError, http, need  # noqa: E402

API = "https://graph.instagram.com"
TOKEN_STATE = ROOT / "direct" / "instagram-token.json"
TOKEN_DAYS, WARN_DAYS = 60, 10


def api(method, path, **params):
    params["access_token"] = need("IG_ACCESS_TOKEN")
    query = urllib.parse.urlencode(params)
    if method == "GET":
        _, _, raw = http("GET", f"{API}/{path}?{query}")
    else:
        _, _, raw = http("POST", f"{API}/{path}", {"Content-Type": "application/x-www-form-urlencoded"}, query.encode())
    return json.loads(raw)


def account():
    return api("GET", "me", fields="user_id,username,followers_count,media_count")


def token_days_left():
    """Days before the token expires, counted from the first time this token was seen.
    Only a short fingerprint is kept: the repository is public."""
    mark = hashlib.sha256(need("IG_ACCESS_TOKEN").encode()).hexdigest()[:8]
    state = plan.load(TOKEN_STATE, {})
    today = dt.datetime.now(plan.PARIS).date()
    if state.get("mark") != mark:
        state = {"mark": mark, "since": today.isoformat()}
        instagram.write(TOKEN_STATE, state)
    return TOKEN_DAYS - (today - dt.date.fromisoformat(state["since"])).days


def online(limit=50):
    """First 40 characters of the last captions -> media."""
    items = api("GET", "me/media", fields="id,caption,permalink,timestamp", limit=limit).get("data", [])
    return {str(m.get("caption", "")).strip()[:40]: m for m in items}


def publish(user_id, post):
    box = api("POST", f"{user_id}/media", media_type="REELS", video_url=post["video"], caption=post["text"],
              share_to_feed="true", is_ai_generated="true")["id"]
    for _ in range(30):   # Instagram fetches and converts the file
        time.sleep(10)
        state = api("GET", box, fields="status_code,status")
        if state.get("status_code") == "FINISHED":
            return api("POST", f"{user_id}/media_publish", creation_id=box)["id"]
        if state.get("status_code") in ("ERROR", "EXPIRED"):
            raise ApiError(f"Instagram could not process {post['id']}: {state.get('status')}")
    raise ApiError(f"Instagram still processing {post['id']} after 5 minutes")


def record(vid, media_id, when, commit):
    published = plan.load(instagram.PUBLISHED, {})
    published[vid] = {"instagram": media_id, "dueAt": when.isoformat(timespec="seconds"),
                      "at": dt.datetime.now(plan.PARIS).isoformat(timespec="seconds")}
    instagram.write(instagram.PUBLISHED, published)
    if commit:
        save("Instagram: record " + vid)


def save(message):
    """Commit and push at once, so an interrupted run never forgets a post."""
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, check=True)
    git("add", "direct", "stats")
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT).returncode == 0:
        return
    git("commit", "-q", "-m", message)
    for attempt in range(4):
        try:
            git("pull", "-q", "--rebase", "origin", "media")
            git("push", "-q", "origin", "HEAD:media")
            return
        except subprocess.CalledProcessError:
            time.sleep(5 * (attempt + 1))
    raise ApiError("could not push the record of the last post")


def run(minutes, dry_run, commit):
    conf = plan.load(ROOT / "ops" / "settings.json", {})["instagram"]
    now = lambda: dt.datetime.now(plan.PARIS)
    end = now() + dt.timedelta(minutes=minutes)
    if dry_run:
        for p in instagram.due(now(), plan.load(instagram.PUBLISHED, {}), conf):
            print(p["dueAt"], p["id"], "in this run" if instagram.paris(p["dueAt"]) <= end else "later")
        return 0
    user_id = account()["user_id"]
    left = token_days_left()
    if left <= WARN_DAYS:
        print(f"::warning::Instagram token expires in {left} days: generate a new one (direct/INSTAGRAM.md)")
    failures = 0
    while failures < 2:
        posts = instagram.due(now(), plan.load(instagram.PUBLISHED, {}), conf)
        if not posts or instagram.paris(posts[0]["dueAt"]) > end:
            break
        post, when = posts[0], instagram.paris(posts[0]["dueAt"])
        print(f"{post['id']}: waiting for {post['dueAt']}", flush=True)
        time.sleep(max(0, (when - now()).total_seconds()))
        try:
            seen = online().get(post["text"][:40])
            media_id = seen["id"] if seen else publish(user_id, post)
        except (ApiError, KeyError, OSError) as e:
            failures += 1
            print(f"FAILED {post['id']}: {e}", file=sys.stderr, flush=True)
            continue
        record(post["id"], media_id, when, commit)
        print(f"{post['id']}: {'already online, recorded' if seen else 'published'} ({media_id})", flush=True)
    return 1 if failures else 0


def stats():
    posts, after = [], None
    for _ in range(10):
        page = api("GET", "me/media", fields="id,caption,permalink,like_count,comments_count", limit=50,
                   **({"after": after} if after else {}))
        for m in page.get("data", []):
            row = {"text": str(m.get("caption", ""))[:60], "likes": m.get("like_count"),
                   "comments": m.get("comments_count"), "url": m.get("permalink")}
            try:
                for i in api("GET", f"{m['id']}/insights", metric="views,shares").get("data", []):
                    row[i["name"]] = i["values"][0]["value"]
            except (ApiError, KeyError, IndexError) as e:
                print(f"no insights for {m['id']}: {e}", file=sys.stderr)
            posts.append(row)
        after = page.get("paging", {}).get("cursors", {}).get("after") if page.get("paging", {}).get("next") else None
        if not after:
            break
    if not posts:
        print("no reel online yet")
        return 0
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump({"metricsUpdatedAt": dt.datetime.now(plan.PARIS).isoformat(timespec="seconds"), "posts": posts}, f)
    code = instagram.stats(f.name)
    who = account()
    out = plan.load(instagram.STATS, {})
    if code == 0:
        out.update(source="Instagram API", followers=who.get("followers_count") or 0,
                   url=f"https://www.instagram.com/{who['username']}/")
        instagram.write(instagram.STATS, out)
    return code


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=("check", "run", "stats"))
    p.add_argument("--minutes", type=int, default=300)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--commit", action="store_true", help="commit and push the record after each post")
    o = p.parse_args()
    try:
        if o.command == "run":
            return run(o.minutes, o.dry_run, o.commit)
        if o.command == "stats":
            return stats()
        who = account()
        print(f"instagram: OK (@{who['username']}, {who.get('media_count', 0)} posts), token: {token_days_left()} days left")
        return 0
    except (ApiError, KeyError, OSError) as e:
        print(f"instagram: FAILED, {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
