# TikTok refill, cloud task version (no API key)

Same job as `tiktok_buffer.py`, done by the daily Claude cloud task through the Buffer connector, so no Buffer API key is needed.

Constants: Buffer organization `6b27a8bb2fad368696ae3ec0`, TikTok channel `6b27cb4f01be4a856c86d46d`, queue limit 10, reserve 2, time zone Europe/Paris, default time 18:00. Video address: `https://raw.githubusercontent.com/HommeLibre/callpathnotes-media/media/videos/<id>.mp4`.

1. Read `direct/tiktok-queue.json`, `direct/tiktok-published.json` , `schedule.json` and `buffer-plan.json`.
2. Candidates: queue entries, in file order, whose `id` is not a key of `tiktok-published.json` and not an `id` of `schedule.json` or `buffer-plan.json`, and whose `scripts/<id>.json` and `videos/<id>.mp4` both exist. None: stop, report nothing.
3. `list_posts` with the organization, `channelIds` = the TikTok channel, `status` = `["scheduled"]`. Free places = 10 − 2 − that count. Zero or less: stop, report nothing.
4. For each candidate while free places remain:
   - Check once more with `list_posts` (scheduled, TikTok channel) that no scheduled post already has the same text; if one does, record it and skip.
   - `upload_asset` with the video address; if it says processing, check `list_assets` until ready (at most 3 minutes).
   - `create_post`: channel = TikTok, `schedulingType` automatic, text = `post.tiktok` of `scripts/<id>.json` unchanged, `assets` = `[{video: {id}}]`, `metadata.tiktok.isAiGenerated` true. If the entry has a `date` whose time (its `time` or 18:00, Paris) is more than 20 minutes ahead: `mode` customScheduled with that `dueAt` and the +01:00 or +02:00 offset; otherwise `mode` addToQueue. Never shareNow.
   - Add `"<id>": {"buffer_post": <post id>, "dueAt": <dueAt>, "at": <now>}` to `direct/tiktok-published.json`; one place less.
5. Commit `direct/tiktok-published.json` ("TikTok refill: record") and push to `media`, one `git push` alone.
6. Report in French, one short message, only if something was scheduled (ids and times), if fewer than 3 candidates remain after this run, or if a step failed twice (exact error).
