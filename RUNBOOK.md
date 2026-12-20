# Runbook for the scheduled cloud task

You run in a cloud container with this repository checked out. Nobody is watching; the owner only has a phone.

1. Read `schedule.json`. Find the entry whose `date` is today (Europe/Paris). If none, stop and say so.
2. If `videos/<id>.mp4` is missing: `bash pipeline/setup.sh`, then `node pipeline/render.mjs scripts/<id>.json`. Check with ffprobe: 1080x1920, h264, an audio stream, 20 to 45 seconds. Commit the MP4 and push to `media`.
3. The public address of the video is `https://raw.githubusercontent.com/HommeLibre/callpathnotes-media/media/videos/<id>.mp4`.
4. With the Buffer connector, create one post per connected channel (LinkedIn, YouTube, TikTok), scheduled today at 17:00 Europe/Paris, with the video address above and the texts in the `post` object of the script (`linkedin`, `youtube.title` + `youtube.description`, `tiktok`). Never publish immediately. Never post to a channel twice for the same id: list the queue first.
5. Mark the entry `"status": "scheduled"` in `schedule.json`, commit, push.
6. Send one push notification in French: title of the video, the address, "part à 17 h sauf suppression dans Buffer".

Rules: never change a script's wording; never spend money or start a trial; never reply to comments or send messages; if a step fails twice, stop and notify the owner in French with the exact error.
