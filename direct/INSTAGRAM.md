# Instagram, daily cloud task (Buffer connector, no API key)

Every video released on YouTube, TikTok or LinkedIn also goes to Instagram as a reel, once, oldest first. `ops/instagram.py` chooses the videos and the times; this run uploads them and creates the posts.

Constants: Buffer organization `6b27a8bb2fad368696ae3ec0`; the Instagram channel is the only channel of that organization whose `service` is `instagram`. Rhythm: `instagram` in `ops/settings.json` (`times`, and `ramp` = steps of [days, posts a day]: 3 a day for 3 days, 6 for 4 days, then 9, because the account is new). Buffer's free plan keeps at most 10 waiting posts per channel.

1. `list_channels`. No Instagram channel, or it is disconnected or locked: report it (step 6) and stop.
2. `list_posts` on that channel, status `scheduled`, then `sent`, `first` 100. A video whose caption (first 40 characters) is already there but whose id is missing from `direct/instagram-published.json` was posted by an interrupted run: `python3 ops/instagram.py record <id> <post id> <dueAt>`.
3. `python3 ops/instagram.py due` prints today's posts. Keep at most 10 minus the scheduled posts. Empty: go to step 5.
4. For each one, in order:
   - `upload_asset` with `url` = its `video` and `name` = `<id>.mp4`; if it says processing, check `list_assets` until ready (3 minutes at most).
   - `create_post`: the Instagram channel, `schedulingType` automatic, `mode` customScheduled, `dueAt` and `text` copied unchanged, `assets` `[{video: {id}}]`, `metadata.instagram` = `{type: "reel", shouldShareToFeed: true, isAiGenerated: true}`.
   - At once: `python3 ops/instagram.py record <id> <post id> <dueAt>`.
   - Refused: fix the arguments from the error and try once more; refused again, go on with the next one and keep the exact reason.
   Then commit `direct/instagram-published.json` ("Instagram: record"), `git pull --rebase origin media`, push.
5. Figures: `list_posts` on the channel, status `sent`, `includeMetrics` true, `first` 100, newest first, until 30 days back. No post, or two failures: skip this step. Write /tmp/instagram.json: `{"metricsUpdatedAt": <newest>, "posts": [{"text": <first 60 characters>, "views", "likes" (metric `reactions`), "comments", "shares", "url": <link of the post, if given>}]}`, numbers copied as they are, a missing one left out. Run `python3 ops/instagram.py stats /tmp/instagram.json`, then `python3 ops/widget_feed.py` with no option. Commit `stats/instagram.json` and `stats/widget.json` ("Instagram figures"), pull with rebase, push.
6. Report in French, one short message, only if the channel is missing or disconnected, a post was refused or is in error, or a step failed twice.
