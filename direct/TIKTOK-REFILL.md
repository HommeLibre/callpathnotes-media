# TikTok refill, cloud task version (no API key)

Same job as `tiktok_buffer.py`, done by the daily Claude cloud task through the Buffer connector, so no Buffer API key is needed.

Constants: Buffer organization `6b27a8bb2fad368696ae3ec0`, TikTok channel `6b27cb4f01be4a856c86d46d`, queue limit 10, reserve 2, time zone Europe/Paris, default time 18:00. Video address: `https://raw.githubusercontent.com/HommeLibre/callpathnotes-media/media/videos/<id>.mp4`.

1. Read `direct/tiktok-queue.json`, `direct/tiktok-published.json` , `schedule.json` and `buffer-plan.json`.
2. Candidates: queue entries, in file order, whose `id` is not a key of `tiktok-published.json` and not an `id` of `schedule.json` or `buffer-plan.json`, and whose `scripts/<id>.json` and `videos/<id>.mp4` both exist. None: go to step 7.
3. `list_posts` with the organization, `channelIds` = the TikTok channel, `status` = `["scheduled"]`. Free places = 10 − 2 − that count. Zero or less: go to step 7.
4. For each candidate while free places remain:
   - Check once more with `list_posts` (scheduled, TikTok channel) that no scheduled post already has the same text; if one does, record it and skip.
   - `upload_asset` with the video address; if it says processing, check `list_assets` until ready (at most 3 minutes).
   - `create_post`: channel = TikTok, `schedulingType` automatic, text = `post.tiktok` of `scripts/<id>.json` unchanged, `assets` = `[{video: {id}}]`, `metadata.tiktok.isAiGenerated` true. If the entry has a `date` whose time (its `time` or 18:00, Paris) is more than 20 minutes ahead: `mode` customScheduled with that `dueAt` and the +01:00 or +02:00 offset; otherwise `mode` addToQueue. Never shareNow.
   - Add `"<id>": {"buffer_post": <post id>, "dueAt": <dueAt>, "at": <now>}` to `direct/tiktok-published.json`; one place less.
5. Commit `direct/tiktok-published.json` ("TikTok refill: record") and push to `media`, one `git push` alone.
6. Report in French, one short message, only if something was scheduled (ids and times), if fewer than 3 candidates remain after this run, or if a step failed twice (exact error).
7. TikTok figures, every run, even when nothing was scheduled (Buffer refreshes them once a day, around 11:36 Paris; this is the run that puts them on the owner's phone):
   - `list_posts` with the organization, the TikTok channel, status `["sent"]`, `includeMetrics` true, `first` 100, newest first. Follow `pageInfo` until the posts are older than 30 days. If it fails twice or returns no post, stop here and change nothing.
   - Write /tmp/tiktok.json: `{"metricsUpdatedAt": <newest>, "posts": [{"text": <first 60 characters>, "views", "likes" (metric `reactions`), "comments", "shares"}]}`, numbers copied as they are. Run `git pull --rebase origin media`, `python3 ops/tiktok_stats.py /tmp/tiktok.json`, then `python3 ops/widget_feed.py` with no option (it keeps the other figures).
   - Commit `stats/tiktok.json` and `stats/widget.json` ("TikTok figures"), push alone.
   - Dashboard (artifact slug `e75146a5-29b1-456e-a6e6-39aa126dca66`, tools `db_get`, `db_write`): `update` of `state/summary` with its `ifVersion`: `tiktok` = `total` of `stats/tiktok.json`, and `history` with today's entry's `ttViews` set to `total.views` (other entries and fields unchanged; add no entry). Then `update` of `videos/<id>` for each video whose TikTok figures changed: `tiktok: {views, likes, comments, shares}`. If the dashboard tools are missing, skip this point.
   - Report nothing about this step unless it failed twice.
