# Instagram, direct route (Meta's official API, no Buffer)

Every video released on YouTube, TikTok or LinkedIn also goes to Instagram as a reel, once, oldest first. The owner keeps his 3 Buffer channels (22/12/2026), so Instagram does not use Buffer.

- `ops/instagram.py` chooses the videos and the times. Rhythm: `instagram` in `ops/settings.json` (`times`, and `ramp` = steps of [days, posts a day]: 3 a day for 3 days, 6 for 4 days, then 9, because the account is new). Caption: `post.instagram` of the script if there is one, else `post.linkedin`. At most 5 hashtags.
- `direct/instagram_publish.py` publishes, records in `direct/instagram-published.json` and collects the figures (`stats/instagram.json`).
- The workflow `Instagram` runs it by itself. Without the secret `IG_ACCESS_TOKEN` it does nothing.

Token: made in the owner's Meta app (App Dashboard > Instagram > API setup with Instagram login > Generate token), pasted by the owner in the repository secret `IG_ACCESS_TOKEN`. It lasts 60 days; the runs warn during the last 10 days. To renew it: generate a new one and replace the secret.
