# Writing a Call Path Notes script

One JSON file per video in `scripts/<id>.json`. `id` is the next number from `python3 ops/plan.py next-id` plus a short English slug: `007-callback`. Check the file with `python3 ops/validate.py scripts/<id>.json` before committing; pushing it starts the render.

## Editorial line (v2, from 20/12/2026)

Every video must be worth saving: it names a problem people in or around contact centers really have, explains why it happens, and leaves the viewer with something they can apply on Monday (a checklist, a rule, a test). It prepares the audience for the problems the founder's product solves, never by advertising it: no product name in the video, no feature names, no dates, no customers.

- English, plain words, calm voice. 45 to 90 seconds, 120 to 220 spoken words, 8 to 14 scenes.
- Structure: hook the viewer recognises in two seconds (a time, a number, a failure) → the call path or system involved → the root cause (one plausible cause, "one possible reason") → how it shows up in the figures (a `bars` scene, marked "Simulated example" in the caption) → before/after → the saveable checklist, revealed one item per scene (`list` with `upto` 1, 2, 3…) → "Save this…" and a teaser for the next episode of the series → follow.
- Series. Every script belongs to one series and carries `"series"` and `"episode": "<series> · <n>"` (the next number in that series, from the existing scripts). Rotate series across the day so the five daily videos are different. Series:
  - **Change without breaking**: versioning, review before publish, test calls, rollback, change journals.
  - **From test to production**: copies of production, promotion between environments, configuration drift, release checklists.
  - **Let the business change it safely**: opening hours, holidays, messages, prompts and routing tables changed by business users with guard rails.
  - **See it before the customer does**: real-time supervision, queue alerts, silent failures, callbacks that expire.
  - **What a call really costs**: cloud contact center costs, wasted seconds, transfers, repeat calls.
  - **Broken customer journeys**: the everyday frustrations (loops, repeating your number, wrong team, hold time lies), each tied to an ops practice.
- Vendor neutral (Amazon Connect and Genesys Cloud may be named as examples, equally). Say "one possible reason", never "the reason". Numbers are simulated and said so. No real company, no real customer, no promise.
- Last scene, always: say "Follow Call Path Notes for the whole series.", show `{"big": "Call Path Notes", "sub": "Inside the contact center. Beyond the AI hype."}`.

## Scenes

```json
{"say": "spoken line", "caption": "on-screen line with *highlight*", "show": { ... }}
```

- `say` is read by the voice: write numbers in letters ("press one", "five p.m." is fine), no symbols, no abbreviations the voice would spell badly.
- `caption` is optional (defaults to `say`), at most 95 characters, `*stars*` colour the key words.
- `show` is exactly one of:
  - `{"big": "Press 1", "sub": "small line", "bigColor": "fail"}`: a big word. Keep `big` under 16 characters.
  - `{"nodes": ["Caller", "Main menu", "Queue", "Agent"], "active": 1}`: up to 5 boxes, each label under 22 characters; `active`, optional `fail`, `loopTo`, `fix`, `fixFrom` as before. Keep the same `nodes` over consecutive scenes so the dot travels.
  - `{"list": ["item", "item"], "head": "Before you publish", "upto": 2}`: a checklist, up to 5 items of at most 40 characters (60 hard limit); the first `upto` items are ticked. Repeat the same list over consecutive scenes with `upto` growing: each new item slides in.
  - `{"bars": [["Mon", 4], ["Tue", 6]], "label": "Abandoned calls", "unit": "%", "hi": 1}`: up to 7 bars, labels of 5 characters at most, `hi` = the bar in orange.
  - `{"before": {"head": "Today", "lines": ["…"]}, "after": {"head": "Better", "lines": ["…"]}}`: two columns, up to 5 lines of at most 24 characters each.

## Post texts

`post.linkedin` (hook question, cause, practice, the line "Simulated example. Voice-over is AI-generated.", 3 to 5 hashtags), `post.youtube.title` (under 70 characters, ends with ` #shorts`), `post.youtube.description` (two sentences with the words people search for, then the same disclaimer as the existing scripts), `post.tiktok` (one line that promises the saveable part, and 4 or 5 hashtags). The LinkedIn text carries the checklist itself as a numbered list and names the series episode. `post.youtube.tags`: 15 to 18 search keywords, under 500 characters in total, from the specific (the problem in the words people type) to the general (`contact center`, `call center`, `customer service`), ending with `Call Path Notes`. The YouTube description is long on purpose: the question, the cause, the practice, the channel line, the disclaimer, then 3 or 4 hashtags ending with `#Shorts`. Copy the structure of the most recent script in `scripts/`, including any field it has that is not described here.
