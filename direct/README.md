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
