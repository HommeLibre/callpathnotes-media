# Writing a Call Path Notes script

One JSON file per video in `scripts/<id>.json`. `id` is the next number from `python3 ops/plan.py next-id` plus a short English slug: `007-callback`. Check the file with `python3 ops/validate.py scripts/<id>.json` before committing; pushing it starts the render.

## Editorial line (v2, from 20/12/2026)

Every video must be worth saving: it names a problem people in or around contact centers really have, explains why it happens, and leaves the viewer with something they can apply on Monday (a checklist, a rule, a test). It prepares the audience for the problems the founder's product solves, never by advertising it: no product name in the video, no feature names, no dates, no customers.

- English, plain words, calm voice. Target 50 to 70 seconds: **155 to 190 spoken words** (the voice reads about 3 to 3.8 words a second), 10 to 12 scenes; 90 seconds and 220 words only for a cost calculation. One idea per sentence, short sentences, concrete words.
- Structure: hook the viewer recognises in two seconds (a time, a number, a failure) → the call path or system involved → the root cause (one plausible cause, "one possible reason") → how it shows up in the figures (a `bars` scene, marked "Simulated example" in the caption) → before/after → the saveable checklist, revealed one item per scene (`list` with `upto` 1, 2, 3…) → "Save this…" and a teaser for the next episode of the series → follow.
- Series. Every script belongs to one series and carries `"series"` and `"episode": "<series> · <n>"` (the next number in that series, from the existing scripts). Rotate series across the day so the five daily videos are different. Series:
  - **Change without breaking**: versioning, review before publish, test calls, rollback, change journals.
  - **From test to production**: copies of production, promotion between environments, configuration drift, release checklists.
  - **Let the business change it safely**: opening hours, holidays, messages, prompts and routing tables changed by business users with guard rails.
  - **See it before the customer does**: real-time supervision, queue alerts, silent failures, callbacks that expire.
  - **What a call really costs**: cloud contact center costs, wasted seconds, transfers, repeat calls.
  - **Inside the AWS contact center** (owner's request 21/12): animated architecture of Amazon Connect and the AWS services around it (Lex, Lambda, DynamoDB, Contact Lens, Kinesis, S3, Transcribe, Bedrock, EventBridge, CloudWatch, Customer Profiles, Cases, Tasks, Voice ID…), one flow per episode, packets moving from component to component, one failure and its fix. Episodes 2 onwards: where the audio goes, a chatbot handoff, real-time agent assist, callbacks, multi-region resilience, data lake and reporting, CRM integration, outbound campaigns. This series names AWS services; it stays factual and never names the founder's product.
  - **Broken customer journeys**: the everyday frustrations (loops, repeating your number, wrong team, hold time lies), each tied to an ops practice.
- Vendor neutral (Amazon Connect and Genesys Cloud may be named as examples, equally). Say "one possible reason", never "the reason". Numbers are simulated and said so. No real company, no real customer, no promise.
- Last scene, always: say "Follow Call Path Notes for the whole series.", show `{"big": "Call Path Notes", "sub": "Inside the contact center. Beyond the AI hype."}`.

## Hook, proof, voice (Astra study v2, 20/12/2026)

- **First scene = the whole problem in a screenshot.** A viewer who sees only the first frame can say what goes wrong. Good: "One edit. Three broken lines.", "Everything is green. Nobody can call.", "Cheaper calls. Costlier fixes.", "Who closed the office on Monday?". Never: "Welcome back", "Today we discuss", "Contact centers are complex", "Did you know".
- **Simulated proof, four layers.** The voice says "In this simulated example…", the caption of every invented figure starts with "Simulated example.", the footer stays, the post texts say it. Each number keeps its unit and scope: 100 calls × 30 extra seconds = 50 minutes of caller time, not 50 minutes of salary. Check every calculation and make spoken and shown numbers match.
- **Say it, show it.** `say` writes "five in the afternoon", "one hundred calls", "twenty five cents", "three out of ten", "the queue identifier"; the caption or visual shows "5 PM", "100 calls", "$0.25", "3 / 10", "Queue ID".
- Use: "One possible reason is…", "Imagine this situation.", "Here's what to check.", "Compare these two numbers.", "Save this checklist.", "Next time…". Avoid: "always", "every contact center", "saves millions", "guarantees", "the algorithm", "you won't believe".
- **Graphics.** A path has 4 boxes (5 only if the extra box is the mechanism). A bar chart answers one question, one unit, names the period and population in `label`, orange = the problem. Before/after shows a decision ("Weekly hours changed" → "Dated exception"). A checklist has 3 items (4 or 5 for a release procedure), each starting with a verb: Check, Test, Record, Verify, Confirm. Colours: cyan attention, orange error, green fixed.
- **Saveable.** Each video leaves one reusable thing: a checklist, a formula, a table template, a decision rule, a control test (before / at / after), an audit question or a three-step procedure. The "Save this…" line names its future use ("Save this check for your next holiday change"), never "Save this video". The complete checklist must stay readable for at least three seconds: the scene that ticks the last item has a spoken line of at least 12 words.
- **Next episode.** The teaser names the next subject of the same series from `ops/BACKLOG.md`.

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
  - `{"arch": {"nodes": ["caller", "connect"], "flows": [{"path": ["caller", "connect"], "color": "line", "n": 3}], "focus": "connect", "fail": null, "note": "Simulated example"}}`: an animated architecture. The script defines once, at top level, `"diagram": {"connect": {"label": "Amazon Connect", "abbr": "AC", "kind": "contact", "c": 1.5, "r": 2}}` (grid columns `c` 0-3, rows `r` 0-5, fractions allowed; `kind` colours the tile: contact, compute, data, ai, stream, storage, people, security, integration; `abbr` up to 3 characters) and `"links": [["caller", "connect"]]`. Each scene lists the visible `nodes` (new ones pop in, new links draw themselves), `flows` of packets running along linked nodes (`color` line, ok, fail, ai or data; `n` packets; `speed`; `stopAt`: the packets stop at that step, for a failure), one `focus` card that glows, an optional `fail` card (orange with a cross). Grow the same map scene after scene, keep 10 nodes at most, rows at least 1.6 apart, and show distribution with two flows from one node. See `scripts/018-aws-call-path.json`.
  - `{"before": {"head": "Today", "lines": ["…"]}, "after": {"head": "Better", "lines": ["…"]}}`: two columns, up to 5 lines of at most 24 characters each.

## One-off animated videos

A script with `"template": "<name>.html"` (a page of `pipeline/templates/`) and `"oneOff": true` draws its own animation and never takes a slot in the plan. Optional: `"fps": 60`, `"seconds"` (exact length, for a seamless loop), `"at"` on a scene (exact start of its line). The page implements `setup(timeline)` and `setTime(seconds)`; it may add `frame()` (JPEG data URL of its canvas) and `sounds()` (timed effects, synthesised by `pipeline/sfx.py`, no music licence). Example: `125-satisfying-sort` with `marbles.html`, in the v2 brand colours.

## Post texts

`post.linkedin` (hook question, cause, practice, the line "Simulated example. Voice-over is AI-generated.", 3 to 5 hashtags), `post.youtube.title` (under 70 characters, ends with ` #shorts`), `post.youtube.description` (two sentences with the words people search for, then the same disclaimer as the existing scripts), `post.tiktok` (one line that promises the saveable part, and 4 or 5 hashtags). The LinkedIn text carries the checklist itself as a numbered list and names the series episode. `post.youtube.tags`: 15 to 18 search keywords, under 500 characters in total, from the specific (the problem in the words people type) to the general (`contact center`, `call center`, `customer service`), ending with `Call Path Notes`. The YouTube description is long on purpose: the question, the cause, the practice, the channel line, the disclaimer, then 3 or 4 hashtags ending with `#Shorts`. Copy the structure of the most recent script in `scripts/`, including any field it has that is not described here.

- YouTube titles use the words people search for: "Why [problem] Happens", "How to Test [operation]", "Before You Change [object]", "The Hidden Cost of [failure]", "Three Checks for [task]".
- TikTok: one short sentence with the problem and what to save, then specific hashtags (#callcenter #ivr #contactcenter #customerservice), never generic virality hashtags.
- LinkedIn: question, likely cause, "Before the next …:" and the numbered checklist, one question to the reader ("Which of these checks is easiest to overlook?"), the series line, "Simulated example. Voice-over is AI-generated.", 3 hashtags. It must make sense without playing the video.
- Never imitate an identifiable real customer or a real company incident.
