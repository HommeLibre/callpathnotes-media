# Direct publishing (no third-party scheduler)

A second way out, next to Buffer: `publish.py` sends a video straight to YouTube and LinkedIn through their official APIs. It runs on GitHub Actions (`.github/workflows/direct-publish.yml`), free for a public repository, with no computer to keep on.

| Network | Direct route | Real limit |
| --- | --- | --- |
| YouTube | yes | 100 uploads a day; public without an API audit |
| LinkedIn | yes, to a member profile | posting to a Page needs LinkedIn's Community Management approval; the access token lasts 60 days |
| TikTok | no | an unaudited API client can only post private videos, and the audit excludes personal tools; use Buffer or TikTok's own scheduler |

## Use

- **One video now, from a phone:** GitHub app > this repository > Actions > *Direct publish* > Run workflow, type the id (`001-loop`), pick the networks.
- **On a date:** add a line to `direct/queue.json`; the job runs every 30 minutes and publishes what is due (Europe/Paris time, 17:00 if no `time`).

```json
[{"id": "007-example", "date": "2027-01-08", "time": "17:00", "networks": ["youtube", "linkedin"]}]
```

- `direct/published.json` records every publication. A video is never sent twice to the same network.
- **Do not list here a video that Buffer already publishes on the same network**, or it will appear twice. `schedule.json` belongs to the Buffer route, `direct/queue.json` to this one.

## Secrets (repository settings > Secrets and variables > Actions)

`YT_CREDENTIALS`: one JSON object `{"client_id": …, "client_secret": …, "refresh_token": …}` from an OAuth client (type *TVs and limited input devices*) of a Google Cloud project with the YouTube Data API v3, consent screen *In production* (in *Testing* the refresh token dies after 7 days), scope `youtube`.

`LINKEDIN_ACCESS_TOKEN`: token of a LinkedIn developer app with the products *Share on LinkedIn* and *Sign in with LinkedIn using OpenID Connect* (scopes `openid profile w_member_social`). Renew every 60 days.

Run the workflow with *Only check the credentials* to verify both.

## TikTok without limit (through Buffer)

TikTok's own API only lets personal tools post private videos. Buffer is an audited TikTok partner, and its free plan holds 10 scheduled posts **per channel at a time**: each post that goes out frees a place. `tiktok_buffer.py`, run every 30 minutes by `.github/workflows/tiktok-refill.yml`, fills the free places of the TikTok channel from `direct/tiktok-queue.json`. Over time there is no limit on the number of videos (TikTok itself caps a creator at about 15 posts a day).

```json
[{"id": "008-example", "date": "2027-01-12", "time": "18:00"}, {"id": "009-example"}]
```

- An entry with a date is scheduled at that time (Europe/Paris, 18:00 if no time); without a date it takes the next slot of the Buffer posting schedule.
- 2 places are always left free for the holiday task and for manual posts (`BUFFER_RESERVE`).
- Ids already in `schedule.json` are skipped: that task schedules them itself. `direct/tiktok-published.json` records what was scheduled, so nothing goes out twice.
- Secret: `BUFFER_API_KEY`, created at publish.buffer.com/settings/api (free plan: 1,000 API requests per channel every 30 days, about 6 per video).

The same refill also runs **without any API key** as a daily Claude cloud task through the Buffer connector, following `direct/TIKTOK-REFILL.md`. The GitHub job stays inert until a `BUFFER_API_KEY` secret exists; keep only one of the two active.
