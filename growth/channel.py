#!/usr/bin/env python3
"""Keeps the YouTube channel findable: channel description, keywords and
language from growth/channel.json, one public playlist per series, and every
published video added to the playlist of its series.

Idempotent: growth/state.json records the playlists and the videos already
added. At most MAX_INSERTS playlist additions per run (50 quota units each),
so the publisher always keeps its quota. Runs on GitHub Actions with the
YT_CREDENTIALS secret. Standard library only.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "direct"))
from publish import ApiError, http, youtube_token  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CONF = ROOT / "growth" / "channel.json"
STATE = ROOT / "growth" / "state.json"
API = "https://www.googleapis.com/youtube/v3"
MAX_INSERTS = 25


def call(token, method, path, body=None):
    headers = {"Authorization": f"Bearer {token}"}
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json; charset=UTF-8"
        data = json.dumps(body).encode()
    _, _, raw = http(method, f"{API}/{path}", headers, data)
    return json.loads(raw) if raw else {}


def online_videos():
    """Our script id -> YouTube id, for videos that are public now."""
    out = {}
    pub = ROOT / "direct" / "published.json"
    if pub.exists():
        for vid, nets in json.loads(pub.read_text(encoding="utf-8")).items():
            yt = nets.get("youtube", {})
            if "id" in yt:
                out[vid] = yt["id"]
    stats = ROOT / "stats" / "youtube.json"
    public = None
    if stats.exists():
        s = json.loads(stats.read_text(encoding="utf-8"))
        public = {v["video_id"] for v in s.get("videos", []) if v.get("privacy") == "public"}
        for v in s.get("videos", []):
            if v.get("id") and v.get("video_id"):
                out.setdefault(v["id"], v["video_id"])
    if public is not None:
        out = {k: v for k, v in out.items() if v in public}
    return out


def series_of(vid):
    f = ROOT / "scripts" / f"{vid}.json"
    if not f.exists():
        return None
    return json.loads(f.read_text(encoding="utf-8")).get("series", "") or ""


def update_channel(token, conf, log):
    ch = call(token, "GET", "channels?part=brandingSettings&mine=true")["items"][0]
    branding = ch.get("brandingSettings", {})
    channel = dict(branding.get("channel", {}))
    keywords = " ".join(f'"{k}"' if " " in k else k for k in conf["keywords"])
    wanted = {"description": conf["description"], "keywords": keywords,
              "defaultLanguage": conf["defaultLanguage"]}
    if all(channel.get(k) == v for k, v in wanted.items()):
        log.append("channel: already up to date")
        return
    channel.update(wanted)
    call(token, "PUT", "channels?part=brandingSettings",
         {"id": ch["id"], "brandingSettings": {"channel": channel}})
    log.append("channel: description, keywords and language updated")


def ensure_playlists(token, conf, state, log):
    known = state.setdefault("playlists", {})
    existing, page = {}, ""
    while True:
        r = call(token, "GET", f"playlists?part=snippet&mine=true&maxResults=50{page}")
        for p in r.get("items", []):
            existing[p["snippet"]["title"]] = p["id"]
        if not r.get("nextPageToken"):
            break
        page = f"&pageToken={r['nextPageToken']}"
    for series, pl in conf["playlists"].items():
        if series in known:
            continue
        if pl["title"] in existing:
            known[series] = existing[pl["title"]]
            log.append(f"playlist found: {pl['title']}")
            continue
        r = call(token, "POST", "playlists?part=snippet,status", {
            "snippet": {"title": pl["title"], "description": pl["description"], "defaultLanguage": "en"},
            "status": {"privacyStatus": "public"}})
        known[series] = r["id"]
        log.append(f"playlist created: {pl['title']}")


def fill_playlists(token, state, log):
    added = state.setdefault("added", {})
    inserts = 0
    for vid, yt_id in sorted(online_videos().items()):
        if vid in added:
            continue
        series = series_of(vid)
        playlist = state["playlists"].get(series)
        if series is None or not playlist:
            continue
        if inserts >= MAX_INSERTS:
            log.append("insert cap reached, the rest goes in the next run")
            break
        call(token, "POST", "playlistItems?part=snippet", {
            "snippet": {"playlistId": playlist, "resourceId": {"kind": "youtube#video", "videoId": yt_id}}})
        added[vid] = playlist
        inserts += 1
        log.append(f"added {vid} to {series or 'first shorts'}")
    if not inserts:
        log.append("playlists: nothing new to add")


def main():
    conf = json.loads(CONF.read_text(encoding="utf-8"))
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    log, failed = [], False
    token = youtube_token()
    for step in (lambda: update_channel(token, conf, log),
                 lambda: ensure_playlists(token, conf, state, log),
                 lambda: fill_playlists(token, state, log)):
        try:
            step()
        except ApiError as e:
            failed = True
            log.append(f"FAILED: {str(e)[:300]}")
            break
    state["last_run"] = log
    STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("\n".join(log))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
