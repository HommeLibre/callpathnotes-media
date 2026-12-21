#!/usr/bin/env python3
"""Finds recent YouTube videos of the contact center trade that are worth a
genuine comment from the Call Path Notes account. Writes growth/engage.json;
a person reads it, writes the comment and posts it by hand. Nothing is ever
posted, liked or subscribed from here.

Read-only on YouTube: 8 searches (100 quota units each) and two videos.list.
Runs on GitHub Actions with the YT_CREDENTIALS secret. Standard library only.
"""
import datetime as dt
import json
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "direct"))
from publish import ApiError, http, youtube_token  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "growth" / "engage.json"
SEEN = ROOT / "growth" / "engage-seen.json"
API = "https://www.googleapis.com/youtube/v3"
TOPICS = ['"contact center"', '"call center" AI', '"Amazon Connect"', '"IVR"', '"customer service" "AI agent"',
          '"Genesys Cloud"', '"customer experience" "contact center"', '"workforce management" "contact center"',
          '"voice bot" "customer service"', '"call center" "quality assurance"', '"CCaaS" "contact center"',
          '"call center" "customer experience"', '"contact center" shorts', '"call center" tips',
          '"agent assist"', '"Five9" OR "NICE CXone" OR "Talkdesk"', '"customer support" "AI"', '"Salesforce" "contact center"']
TERMS = ("contact center", "contact centre", "call center", "call centre", "ivr", "amazon connect", "genesys",
         "customer service", "customer experience", "cx ", "ccaas", "agent assist", "voice bot", "voicebot",
         "chatbot", "workforce management", "wfm", "routing", "queue", "five9", "nice cxone", "talkdesk", "twilio flex")
PICKS = 30  # candidates; the morning task keeps the 20 best


def get(token, path, params):
    _, _, raw = http("GET", f"{API}/{path}?{urllib.parse.urlencode(params)}", {"Authorization": f"Bearer {token}"})
    return json.loads(raw)


def main():
    today = dt.date.today()
    start = (today.toordinal() * 8) % len(TOPICS)
    topics = [TOPICS[(start + i) % len(TOPICS)] for i in range(8)]  # 8 searches = 800 quota units
    seen = json.loads(SEEN.read_text(encoding="utf-8")) if SEEN.exists() else []
    token = youtube_token()
    me = get(token, "channels", {"part": "id", "mine": "true"})["items"][0]["id"]
    after = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    found = {}
    for q in topics:
        r = get(token, "search", {"part": "snippet", "q": q, "type": "video", "order": "relevance",
                                   "publishedAfter": after, "relevanceLanguage": "en", "maxResults": 25})
        for it in r.get("items", []):
            vid = it["id"]["videoId"]
            if it["snippet"]["channelId"] != me and vid not in seen:
                found.setdefault(vid, q)
    if not found:
        print("no candidate")
        return 0
    stats = get(token, "videos", {"part": "snippet,statistics,contentDetails", "id": ",".join(list(found)[:50])})
    if len(found) > 50:
        more = get(token, "videos", {"part": "snippet,statistics,contentDetails", "id": ",".join(list(found)[50:100])})
        stats.setdefault("items", []).extend(more.get("items", []))
    cands = []
    now = dt.datetime.now(dt.timezone.utc)
    for v in stats.get("items", []):
        s, sn = v.get("statistics", {}), v["snippet"]
        if "commentCount" not in s:  # comments turned off
            continue
        views = int(s.get("viewCount", 0))
        age_days = max((now - dt.datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))).total_seconds() / 86400, 0.5)
        if views < 50 or sn.get("defaultAudioLanguage", "en")[:2] not in ("en", ""):
            continue
        text = f"{sn['title']} {sn.get('description', '')[:1500]}".lower()
        hits = sum(1 for t in TERMS if t in text)
        strong = any(t in sn["title"].lower() for t in TERMS[:9])
        if hits < 2 and not strong:
            continue
        cands.append({
            "video_id": v["id"], "url": f"https://www.youtube.com/watch?v={v['id']}",
            "title": sn["title"], "channel": sn["channelTitle"], "topic": found[v["id"]],
            "published": sn["publishedAt"][:10], "views": views, "comments": int(s.get("commentCount", 0)),
            "description": sn.get("description", "")[:600],
            "score": (views / age_days + 20 * int(s.get("commentCount", 0)) / age_days) * min(hits, 5),
        })
    cands.sort(key=lambda c: -c["score"])
    picks = cands[:PICKS]
    for c in picks:
        c.pop("score")
    OUT.write_text(json.dumps({"date": today.isoformat(), "topics": topics, "videos": picks},
                              indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    SEEN.write_text(json.dumps((seen + [c["video_id"] for c in picks])[-500:]) + "\n", encoding="utf-8")
    print(f"{len(picks)} videos picked from {len(cands)} candidates on {', '.join(topics)}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ApiError as e:
        print(f"FAILED: {str(e)[:300]}", file=sys.stderr)
        sys.exit(1)
