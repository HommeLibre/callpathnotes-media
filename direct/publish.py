#!/usr/bin/env python3
"""Direct publisher for Call Path Notes: YouTube and LinkedIn through their
official APIs, with no third-party scheduler in between.

Standard library only, so the GitHub Actions job needs no install step.

  publish.py check                      verify the credentials
  publish.py due                        publish every due entry of direct/queue.json
  publish.py one --id 001-loop --networks youtube,linkedin
                                        publish one video now

Add --dry-run to any command to see what would be sent without sending it.

Credentials come from the environment (GitHub Actions secrets):
  YT_CREDENTIALS  one JSON object: {"client_id": ..., "client_secret": ..., "refresh_token": ...}
                  (or the three variables YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN)
  LINKEDIN_ACCESS_TOKEN  (LINKEDIN_AUTHOR_URN and LINKEDIN_VERSION are optional)
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "direct" / "queue.json"
PUBLISHED = ROOT / "direct" / "published.json"
PARIS = ZoneInfo("Europe/Paris")
NETWORKS = ("youtube", "linkedin")
DEFAULT_TIME = "17:00"


class ApiError(Exception):
    pass


def http(method, url, headers=None, data=None, timeout=120):
    """Return (status, headers, body bytes). Raises ApiError on HTTP errors."""
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.headers, resp.read()
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:1500]
        raise ApiError(f"{method} {url.split('?')[0]} -> HTTP {e.code}: {body}") from None


def need(name):
    value = os.environ.get(name, "").strip()
    if not value and name.startswith("YT_"):
        # Single-secret form: YT_CREDENTIALS holds the three values as JSON.
        bundle = os.environ.get("YT_CREDENTIALS", "").strip()
        if bundle:
            try:
                value = str(json.loads(bundle).get(name[3:].lower(), "")).strip()
            except ValueError:
                raise ApiError("secret YT_CREDENTIALS is not valid JSON") from None
    if not value:
        raise ApiError(f"missing secret {name}")
    return value


def load_json(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def load_script(video_id):
    script = ROOT / "scripts" / f"{video_id}.json"
    video = ROOT / "videos" / f"{video_id}.mp4"
    if not script.exists():
        raise ApiError(f"no script {script.relative_to(ROOT)}")
    if not video.exists():
        raise ApiError(f"no video {video.relative_to(ROOT)}")
    return json.loads(script.read_text(encoding="utf-8")), video


# ---------------------------------------------------------------- YouTube

def youtube_token():
    body = urllib.parse.urlencode({
        "client_id": need("YT_CLIENT_ID"),
        "client_secret": need("YT_CLIENT_SECRET"),
        "refresh_token": need("YT_REFRESH_TOKEN"),
        "grant_type": "refresh_token",
    }).encode()
    _, _, raw = http("POST", "https://oauth2.googleapis.com/token",
                     {"Content-Type": "application/x-www-form-urlencoded"}, body)
    return json.loads(raw)["access_token"]


def youtube_check():
    token = youtube_token()
    _, _, raw = http("GET", "https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
                     {"Authorization": f"Bearer {token}"})
    items = json.loads(raw).get("items", [])
    if not items:
        raise ApiError("the Google authorization has no YouTube channel")
    return items[0]["snippet"]["title"]


def youtube_metadata(post, privacy, publish_at):
    yt = post["youtube"]
    status = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}
    if publish_at:
        # YouTube publishes by itself at publishAt; the video must be private until then.
        status["privacyStatus"] = "private"
        status["publishAt"] = publish_at
    return {
        "snippet": {
            "title": yt["title"][:100],
            "description": yt["description"][:5000],
            "categoryId": "28",
            "tags": [str(t) for t in yt.get("tags", [])][:30],
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": status,
    }


def youtube_publish(post, video, privacy, publish_at, dry_run):
    meta = youtube_metadata(post, privacy, publish_at)
    if dry_run:
        return {"dry_run": meta}
    token = youtube_token()
    size = video.stat().st_size
    _, headers, _ = http(
        "POST",
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        {"Authorization": f"Bearer {token}",
         "Content-Type": "application/json; charset=UTF-8",
         "X-Upload-Content-Type": "video/mp4",
         "X-Upload-Content-Length": str(size)},
        json.dumps(meta).encode())
    upload_url = headers["Location"]
    _, _, raw = http("PUT", upload_url,
                     {"Authorization": f"Bearer {token}", "Content-Type": "video/mp4",
                      "Content-Length": str(size)},
                     video.read_bytes(), timeout=600)
    vid = json.loads(raw)["id"]
    return {"id": vid, "url": f"https://www.youtube.com/shorts/{vid}",
            "privacy": meta["status"]["privacyStatus"],
            **({"publishAt": publish_at} if publish_at else {})}


# --------------------------------------------------------------- LinkedIn

def linkedin_version():
    """LinkedIn keeps each monthly version alive for about a year; the version
    of two months ago is always published and still supported."""
    override = os.environ.get("LINKEDIN_VERSION", "").strip()
    if override:
        return override
    today = dt.date.today()
    month = today.month - 2
    year = today.year
    if month < 1:
        month += 12
        year -= 1
    return f"{year}{month:02d}"


def linkedin_headers(extra=None):
    headers = {"Authorization": f"Bearer {need('LINKEDIN_ACCESS_TOKEN')}",
               "Linkedin-Version": linkedin_version(),
               "X-Restli-Protocol-Version": "2.0.0"}
    headers.update(extra or {})
    return headers


def linkedin_author():
    urn = os.environ.get("LINKEDIN_AUTHOR_URN", "").strip()
    if urn:
        return urn, urn
    _, _, raw = http("GET", "https://api.linkedin.com/v2/userinfo",
                     {"Authorization": f"Bearer {need('LINKEDIN_ACCESS_TOKEN')}"})
    info = json.loads(raw)
    return f"urn:li:person:{info['sub']}", info.get("name", info["sub"])


def linkedin_escape(text):
    """Posts API 'little text' format: reserved characters must be escaped,
    otherwise LinkedIn cuts the text at the first one. '#' stays as is when it
    starts a hashtag."""
    out = []
    for i, ch in enumerate(text):
        if ch == "#" and i + 1 < len(text) and re.match(r"\w", text[i + 1]):
            out.append(ch)
        elif ch in "\\|{}@[]()<>#*_~":
            out.append("\\" + ch)
        else:
            out.append(ch)
    return "".join(out)


def linkedin_body(post, author, video_urn, title, visibility):
    return {
        "author": author,
        "commentary": linkedin_escape(post["linkedin"])[:3000],
        "visibility": visibility,
        "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [],
                         "thirdPartyDistributionChannels": []},
        "content": {"media": {"title": title[:100], "id": video_urn}},
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False,
    }


def linkedin_publish(post, video, title, visibility, dry_run):
    if dry_run:
        return {"dry_run": linkedin_body(post, "urn:li:person:DRY", "urn:li:video:DRY", title, visibility),
                "version": linkedin_version()}
    author, _ = linkedin_author()
    data = video.read_bytes()
    js = {"Content-Type": "application/json"}
    _, _, raw = http("POST", "https://api.linkedin.com/rest/videos?action=initializeUpload",
                     linkedin_headers(js),
                     json.dumps({"initializeUploadRequest": {
                         "owner": author, "fileSizeBytes": len(data),
                         "uploadCaptions": False, "uploadThumbnail": False}}).encode())
    value = json.loads(raw)["value"]
    video_urn = value["video"]
    etags = []
    for part in value["uploadInstructions"]:
        chunk = data[part["firstByte"]:part["lastByte"] + 1]
        _, headers, _ = http("PUT", part["uploadUrl"],
                             {"Content-Type": "application/octet-stream"}, chunk, timeout=600)
        etags.append(headers["ETag"].strip('"'))
    http("POST", "https://api.linkedin.com/rest/videos?action=finalizeUpload",
         linkedin_headers(js),
         json.dumps({"finalizeUploadRequest": {
             "video": video_urn, "uploadToken": value.get("uploadToken", ""),
             "uploadedPartIds": etags}}).encode())
    # Wait until LinkedIn has processed the file (a 30 s clip takes a few seconds).
    status = "?"
    for _ in range(40):
        _, _, raw = http("GET", "https://api.linkedin.com/rest/videos/" + urllib.parse.quote(video_urn, safe=""),
                         linkedin_headers())
        status = json.loads(raw).get("status", "?")
        if status == "AVAILABLE":
            break
        if status == "PROCESSING_FAILED":
            raise ApiError(f"LinkedIn could not process the video {video_urn}")
        time.sleep(5)
    else:
        raise ApiError(f"LinkedIn video {video_urn} still {status} after 200 s")
    _, headers, _ = http("POST", "https://api.linkedin.com/rest/posts", linkedin_headers(js),
                         json.dumps(linkedin_body(post, author, video_urn, title, visibility)).encode())
    urn = headers.get("x-restli-id", "")
    return {"id": urn, "url": f"https://www.linkedin.com/feed/update/{urn}/", "visibility": visibility}


def linkedin_check():
    return linkedin_author()[1]


# ------------------------------------------------------------------ logic

def publish(video_id, networks, opts, published):
    """Publish one video on the given networks. Returns the list of failures.
    A network already recorded in published.json is never sent twice."""
    script, video = load_script(video_id)
    post = script["post"]
    done = published.setdefault(video_id, {})
    failures = []
    for network in networks:
        if network in done and not opts.dry_run and not opts.force:
            print(f"{video_id} {network}: already published, skipped ({done[network].get('url')})")
            continue
        try:
            if network == "youtube":
                result = youtube_publish(post, video, opts.privacy, opts.publish_at, opts.dry_run)
            elif network == "linkedin":
                result = linkedin_publish(post, video, script.get("title", video_id),
                                          opts.linkedin_visibility, opts.dry_run)
            else:
                raise ApiError(f"unknown network {network} (direct route: {', '.join(NETWORKS)})")
        except (ApiError, KeyError, OSError) as e:
            failures.append(f"{video_id} {network}: {e}")
            print(f"FAILED {video_id} {network}: {e}", file=sys.stderr)
            continue
        if opts.dry_run:
            print(f"{video_id} {network}: dry run\n{json.dumps(result, indent=1, ensure_ascii=False)}")
        else:
            result["at"] = dt.datetime.now(PARIS).isoformat(timespec="seconds")
            done[network] = result
            save_published(published)
            print(f"{video_id} {network}: published {result['url']}")
    return failures


def save_published(published):
    PUBLISHED.write_text(json.dumps(published, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def due_entries(queue, now):
    for entry in queue:
        when = dt.datetime.fromisoformat(f"{entry['date']}T{entry.get('time', DEFAULT_TIME)}").replace(tzinfo=PARIS)
        # An entry stays due for 3 days, so a missed run is caught up, but an
        # old forgotten line is never published by surprise.
        if when <= now <= when + dt.timedelta(days=3):
            yield entry


def upcoming_entries(queue, now, hours):
    """Entries that fall due within the next `hours` hours, with their time."""
    for entry in queue:
        when = dt.datetime.fromisoformat(f"{entry['date']}T{entry.get('time', DEFAULT_TIME)}").replace(tzinfo=PARIS)
        if now < when <= now + dt.timedelta(hours=hours):
            yield entry, when


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=("check", "due", "one"))
    p.add_argument("--id")
    p.add_argument("--networks", default="youtube,linkedin")
    p.add_argument("--privacy", default="public", choices=("public", "unlisted", "private"))
    p.add_argument("--publish-at", default="", help="YouTube only: ISO date-time; uploaded private, released by YouTube")
    p.add_argument("--linkedin-visibility", default="PUBLIC", choices=("PUBLIC", "CONNECTIONS"))
    p.add_argument("--ahead-hours", type=float, default=0,
                   help="due only: also upload YouTube videos due within this many hours, released by YouTube on time")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--force", action="store_true", help="publish again even if already recorded")
    opts = p.parse_args()

    if opts.command == "check":
        ok = True
        for name, fn in (("youtube", youtube_check), ("linkedin", linkedin_check)):
            try:
                print(f"{name}: OK ({fn()})")
            except (ApiError, KeyError, OSError) as e:
                ok = False
                print(f"{name}: NOT READY, {e}")
        return 0 if ok else 1

    published = load_json(PUBLISHED, {})
    failures = []
    if opts.command == "one":
        if not opts.id:
            p.error("--id is required")
        networks = [n.strip() for n in opts.networks.split(",") if n.strip()]
        failures = publish(opts.id, networks, opts, published)
    else:
        now = dt.datetime.now(PARIS)
        queue = load_json(QUEUE, [])
        entries = list(due_entries(queue, now))
        early = list(upcoming_entries(queue, now, opts.ahead_hours))
        if not entries and not early:
            print("nothing due")
        for entry in entries:
            failures += publish(entry["id"], entry.get("networks", list(NETWORKS)), opts, published)
        # Scheduled runs of GitHub Actions can be hours late. So a YouTube video due
        # later today is uploaded now as private, and YouTube itself releases it on time.
        for entry, when in early:
            if "youtube" in entry.get("networks", list(NETWORKS)):
                opts.publish_at = when.isoformat()
                failures += publish(entry["id"], ["youtube"], opts, published)
        opts.publish_at = ""
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
