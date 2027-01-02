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
  - **Contact center of tomorrow** (owner's request 22/12): speech to speech, AI agents and their tools, generative AI and RAG, CRM and ticketing integrations, speech analytics, evaluation, workforce management, what is new in the products. Own format and own animations: see the section of the same name below. It has its own daily slots (`extraSeries` in `ops/settings.json`) and its own programme (`ops/TOMORROW-BACKLOG.md`).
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

## New formats

Since 25/12/2026 the 20:30 slot belongs to these three series (MMO's choice after the audience review: a few careful videos, not many alike). They replace the rules above on length, structure and visuals.

| Series | What it is | Models |
|---|---|---|
| `The machine` | A physical machine that shows one idea: marbles, a track, a door. Satisfying first, lesson second. | `191-machine-thousand-callers` (crowd.html), `195-machine-lost-call` (loop.html), `244-machine-cut-the-line` (cutline.html) |
| `The call` | A tiny comedy between a caller and an absurd system. The last line leads back into the first. | `192-call-sorry-bot` (bot.html), `193-call-endless-menu` (keypad.html), `230-call-two-bots` (callback.html) |
| `The secret` | One everyday thing people noticed and never understood, shown and heard. Check the fact in two sources and say "often" when it is not always true. | `194-secret-hold-music` (hold.html), `212-secret-upside-down-keypad` (layouts.html), `236-secret-fake-ring` (ringback.html) |

One script a day, the series in turn. No `oneOff`, so the plan gives it the next free 20:30. A new idea deserves a new page: start from `pipeline/templates/kit.js` (colours, marbles, headlines, easing) and never publish the same picture twice with other words. `bot.html` and `keypad.html` can be reused with new dialogue, one time in three at most.

Trend remakes (26/12/2026, `oneOff`, universal subjects): `196-crush-seven` (crush.html, the "crushing tube" trend), `197-trillion-tower` (tower.html), `198-days-left` (lights.html), `199-last-country` (arena.html, `data.seed` picks the run; `window.trial(seed)` lists the eliminations). `213-paint-battle` (paint.html, `data.teams` = 12 flags and colours, `window.trial(seed)` sums up a run to choose one with suspense), `214-domino-wrong-note` (dominoes.html with another tune, palette and speed). `"voice": false` makes a video with effects only. `CPN_JOBS=4 bash ops/render_one.sh <id>` films four times faster for templates whose setTime() can jump to any instant. `216-rice-doubles` (grains.html, icons.js: one grain doubled on 64 squares next to objects at true scale), `217-ball-mountain-king` (bounce.html: a ball bounces on every note of `data.song`, tempo from `slow` up to `end`; try `seed` values for a compact path). `240-guess-the-inside` (slice.html, the "243 cuts" trend: a blade dices five objects on a tune and the cubes rebuild the next one; a new object = one more `id` in `skin()` and `shp()`), `241-twenty-four-marbles-meet` (lanes.html, pendulum wave on rails: `data.k`, `cycle`, `chords`, `lines`), `242-tables-close-the-hole` (fit.html, tables that flip, slide or glide into a hole until it closes; a new shape = one more entry of `data.levels`; not 6 flipping pieces, laid out they draw a six-pointed star), `243-last-marble-standing` (stairs.html, elimination down a staircase: `data.parts` is the tune, `seed` the order, `window.trial(seed)` lists who falls when).

Checklist, all of it before the push:

1. Length 15 to 28 seconds, 35 to 65 spoken words, `"at": 0.05` on the first scene.
2. Frame 0 is already complete: headline of at most 6 words, main object visible, something about to happen.
3. Something changes every 2 to 3 seconds, and there is one turn that nobody expects.
4. A person who has never worked in a call center understands it with the sound off, and with the eyes closed for the jokes.
5. The last second leads into frame 0 (loop). The subscribe badge (`follow`), no "save this", no logo at the end.
6. Text stays between y = 120 and y = 1500 when it matters, and nothing passes over the headline.
7. The words "simulated" and "AI-generated voice" are on the picture or in the post text.
8. Look at a contact sheet of about 18 frames before the full render, then run `ops/render_one.sh <id>`: it checks the file and brings the sound to -14 LUFS.
9. Read the `estimated TikTok stream` line printed by `ops/render_one.sh`. Under 1,300 kbit/s is normal; over 2,000 (210 and 211 were near 2,900) a slow phone network can stall: fewer moving parts or a plainer background. The size of our own file says little, TikTok re-encodes everything.
10. Push the script and its page. The `Render` job builds the video and gives it the next free 20:30.

If no idea passes the checklist that day, publish nothing at 20:30. An empty slot costs less than a weak video.

## A reason to subscribe, on every video

Owner's decision, 26/12/2026: every video must win as many subscribers as possible. It overrides every "no follow" rule of this file.
1. Every new script has `"follow": "<promise>|every day. Follow!"` at top level: `render.mjs` draws a red badge over the last 3.2 seconds (page built on `kit.js`; `"followAt"` = earlier start, `"followY"` = other height when it hides something that matters, 1545 by default). Two lines, 64 characters at most.
2. The promise says what comes next, never "follow for more": "A new AI fail every day", "A new simulation every day", or better the next episode by name ("Your 2027 superpower is tomorrow"). Promise only what is really in the calendar.
3. When the length allows it, a last spoken line after the question: "Follow for the next one." Videos built as a loop keep the badge alone.
4. The YouTube description has a line "Subscribe: <the same promise>." before the hashtags, and the TikTok text "Follow: <the same promise>." before the hashtags.
5. Look at the last frame on the contact sheet: the badge hides neither the headline nor the result.

Daily series "Pause on 2027" (`pause.html`, `oneOff`, ids 200 to 204, planned by hand until 31/12): the remake of the "pause on 2027" Short that made 16 million views in 3 days.

## Viral contact center videos

Owner's decision, 26/12/2026. It replaces the length, structure and visuals of "Contact center of tomorrow" (the facts rules of that section stay). Reason: the explained episodes made 0 to 5 views on YouTube, one reached 164; the two simulations of 26/12 passed 690 and 780 in a few hours.

**Recipe.** One contact center idea, told as something that happens to objects, that anyone understands with the sound off.
1. 18 to 24 seconds, 25 to 45 spoken words, first line at `"at": 0.05`, nobody explains anything.
2. Frame 0 is complete and already moving: a headline of at most 7 words with a number, a danger or a challenge ("The AI host says YES to everyone", "4 machines. Watch PINE").
3. One thing to follow with the eyes (a crowd, a word, a flag, a counter) and tension that grows: more balls, faster beat, cracks, fewer survivors.
4. A crash, a spill, a loss or a reveal between 55 and 75 % of the length.
5. Then the lesson in one short line, seen and not explained: one rule, one number, one guilty machine.
6. The last headline is a question people want to answer in the comments ("Which side is your Monday?"). No "save this", no logo at the end.
7. No product name in the picture or the voice. Product names, the practice and the checklist go into the description, the tags and the LinkedIn text.
8. Title: the hook, then one emoji, then ` #shorts`. Description: what happens, the question, the series line, the disclaimer. TikTok: hook, question, disclaimer, 5 hashtags, with broad ones first (#simulation, #satisfying, #ai, #fail) and one or two of the trade.
9. Never the same page two slots in a row. Three uses of a page a week at most; otherwise draw a new one from `kit.js` and `viral.js` (night stage, headline, emoji, agent face, marble physics).

| Page | What happens | Data | Model |
|---|---|---|---|
| `relay.html` | A message crosses four machines; one loses or changes a word. The camera falls with it, then rewinds to the guilty one | `start`, `steps` (`name`, `emoji`, `text`, `at`, `lost` or `added`), `result`, `rewind`, `culprit`, `verdict` | 143, 149, 151 |
| `split.html` | Two agents, the same calls at the same moments, one difference; one side overflows | `calls`, `over`, `left`/`right` (`label`, `each`), `reveal` | 146 |
| `roof.html` | An AI host lets everybody in until the roof falls; then a human limit | `max`, `asks`, `collapse`, `rebuild` | 142 |
| `arena.html` | 32 flags, one gap, one survivor | `seed`, `swap`, `heads` | 148 (`window.trial(seed)` to choose a run) |
| `doors.html` | A caller with a burning toaster falls from door to door, blows up at the right one, then one word saves it | `floors` (`sign`, `land`, `hello`, `reveal`, `drop`), `boom`, `again` | 145 |
| `rope.html` | The line is a rope; words cross it until it snaps, then an AI judge stamps FAIL, corrected at the end | `words`, `talk`, `snap`, `grade`, `stamp`, `fix` | 152 |
| `vault.html` | An AI presses REFUND and real coins pour out of a glass vault until it is empty; then one lock | `coins`, `value`, `presses` ([time, seconds open]), `lock`, `tries` | 154 (`window.info()` gives the time of the last coin) |
| `papers.html` | One field is asked, the whole file falls card by card on the van; then one card and the gate opens | `need`, `labels`, `count`, `from`, `to`, `again`, `card`, `leave`, `back` | 155 |
| `coaster.html` | The call curve is a roller coaster; the cart crashes in the hole of the fake Monday, then the average leaves callers without an agent | `mondays`, `fake`, `drop`, `plan`, `pour`, `fix` (the averages are computed: change the captions if you change the numbers) | 157 |
| `sofa.html` | A sofa eats the caller, one more bite at every sales pitch, until GULP; then repair first | `pitch`, `gulp`, `burp`, `rule`, `free`; scenes with a `speaker` take a `bubble` | 158 |
| `tomato.html` | A crowd throws tomatoes at an agent for a few bad ratings; the recording is played, then the real culprit rolls in and takes them | `calls`, `bad`, `name`, `big`, `play`, `wipe`, `turn`, `boom`; scenes with a `speaker` take a `bubble` | 161 |
| `mallet.html` | Calls land on a tower, an agent's mallet knocks the oldest one out at the bottom; it leans and falls, then two agents keep it low | `first`, `every`, `swing`, `fall`, `again` (`window.info.fell` gives the height at the fall: put it in the caption) | 222 |
| `voices.html` | Two voices surf their sound waves, race and tie; the order never said which one; one more word decides | `line`, `go`, `tie`, `order`, `orderAt`, `fix`, `fixAt`, `winner`, `vote`; a scene with `lane` 0 or 1 is that voice speaking | 164 |
| `spin.html` | A wheel of red and blue bikes picks whose file opens; blue holds the pointer until the last second, then it stops on red; one question settles it | `n` slices, `go`, `stop`, `turns`, `dad`, `ask`, `fixed`, `vote` | 166 |
| `judges.html` | The same agent before two AI judges; each point lifts both platforms, the last one opens a trapdoor on one side | `rows`, `marks`, `pass`, `fail`, `score`, `quote`, `words`, `yes`, `no`, `vote` | 167 |
| `yell.html` | A boss shouts at an old picture of an agent, every shout cracks the screen until it bursts; next to it the live agent relaxes more and more; then the picture refreshes | `shouts` ([time, word]), `props` ([time, emoji]), `age` (seconds), `smash`, `fresh`, `rule`, `vote` | 169 |
| `lineup.html` | A police line-up: a word, three suspects who deny, the tape, a cage falls on the guilty one and on the one who blamed the wrong person | `word`, `names`, `note`, `say` ([from, to, suspect]), `tape`, `lines`, `cage`, `cage2`, `gift`, `vote`; a scene with `who` moves that suspect's mouth | 170 |
| `cutline.html` | You are the blue marble, next in line; VIPs slip in under you until the tube throws you at the screen; one rule lets you through | `ev`, `ev2` ([time, "v" in or "s" served]), `behind`, `reset`, `rule`, `vote` (`window.info`: launch time and number of VIPs, put it in the caption) | 244 |
| `press.html` | Countdown of things under the press; each bursts into balls of its own colours, the floor opens once, the last one breaks the press (67 s, no voice) | `rounds` (`thing` from `things.js`, `no`, `in`, `hits`, `keep`, `grind`), `drain`, `last` | 206. Round 2 is promised to viewers: read the comments of 206 first |
| `dominoes.html` (208, three.js, needs `"webgl": true`) | 3D domino chain that plays a tune while it falls, then uncovers a picture. Data: `song` as [beats, midi] (traditional tunes only), `chords`, `wall`, `picture` (rows of characters), `phone`. A new song or a new picture is a new script, no code. About 5 min to render |  |  |
| `gear.html` (209, 215: level 2 with `hole`, `types`, `cap`, `goldSize`, `hello`; level 3 is picked by viewers) | A bot gear in a glass ring that grows with every call it eats, until one call breaks it. One level = one script: `waves`, `grow` (calls to fill the ring), `crack`, `gold`, `burst`. Watch `left` and the `g` table in the page's `info` when tuning |  |  |
| `rings.html` (210, three.js, needs `"webgl": true`) | 24 rings of beads bounce around a phone, each landing plays a note, all land together every 15 s; the last frame joins the first (61 s loop) | `beat`, `beats`, `start`, `own`, `rounds` (`shape` from `SHAPES`, `colors`, `speeds`, `wave`, `key`); scenes take `hold` (s) | 210. The next shape is promised to viewers. The render is over 100 MB: encode again at `-crf 23 -maxrate 10M` before the push |
| `beads.html` (211, three.js, needs `"webgl": true`) | 2,000 beads bounce in waves, land together every 15 s and draw a picture with their colours; loops (62 s) | `beads`, `start`, `round`, `rest`, `bounces`, `rounds` (`wave` from `WAVES`, `amount` under 2.4, `colors`, `picture` from `PICTURES`, `key`); scenes take `hold` (s) | 211. The next picture is promised to viewers: add a drawing to `PICTURES`. Encode again as for `rings.html` |
| `escape.html` (220) | Balls in 50 rings: every bounce is a note, every beat breaks a ring, a new ball = a new voice, the last ring is gold (62 s, no voice) | `rings`, `gold` (beats), `q0`, `q1` (seconds per beat), `voices` (`from` in beats, `notes` as [beats, midi], `v`), `bass`, `chords` (8-beat loop) | 220. The next song is promised to viewers: a new song is a new script, no code. 225 adds `finale` (word shown after the last ring), `label`, `tail` and a harmony of any length |
| `track.html` (223) | Eye test on a tune: one gold ball turns white among identical balls in a ring, every note is a bounce, then letters, countdown, reveal; 3 levels (62 s, no voice) | `song`, `bass`, `levels` (`n` balls, `v` px/s, `unit` seconds per sixteenth, `from`, `white`, `stop`, `show`), `seed` | 223. Answers the comments of 217 and 218 (the camera made it too easy). The next song is promised to viewers |
| `duet.html` (227) | Two balls play one tune on the two sides of a glass wall, a mirror picture; the glass stops at the end, they meet, a heart (62 s, no voice) | `song` (third value 1 = played without a bounce), `bass`, `end`, `meet`, `half`, `seed` (`window.trial(seed)`: height, times of the near misses; pick one with near misses in the first 2 seconds) | 227. The next song is promised to viewers |
| `track.html` with `golds` (226) | Same eye test with several gold balls to follow | levels take `golds` ([0,1]) and `up` (semitones); `tints` | 226. PROMISED: a version with 3 gold balls |
| `race.html` (224) | Marble race of flags down a long track, with gates that regroup everybody, live top 3, podium (62 s, no voice) | `teams` (names of `flags.js`), `sections`, `gates` (opening times), `goal`, `seed` (`window.trial(seed)`: winner, gaps, lead changes) | 224. The next race is promised with the countries asked in the comments |
| `months.html` (228) | Musical elimination: a gold ball hops from name to name, one hop per note; each phrase of the tune breaks one name; winner, then the ranking of the twelve (62 s, no voice) | `names` (12), `song`, `bass`, `phrase`, `cuts`, `start`, `end`, `slow`, `seed` (sets the order), `prize`, `left` | 228. PROMISED: the zodiac signs |
| `year.html` (231) | A gold ball breaks the 365 days of a year, one note a day, on a real calendar; the broken days uncover the next year in gold, last five days counted slowly (62 s, no voice) | `year`, `next`, `notes` (one per day: 366 in a leap year), `start`, `slow`, `fast` (time of the last quick note), `last` (times of the final days), `zoom`, `zoomFrom`, `zoomFor` | 231. The next song is promised to the comments |
| `months.html` with `emojis`, `key` (232) | The zodiac version of 228. Small seeds always give the same winner: use a large one | `emojis` (12), `key` (semitones from B major at the end) | 232. PROMISED: a new 2027 game |
| `track.html` with `marks` (233) | Three balls to follow: love, money, luck | `marks` (one emoji per ball to follow) | 233 (keeps the promise of 226). The next song is promised to the comments |
| `duet.html` with `names`, `clock`, `finale` (229) | 2026 and 2027 play the same tune on the two sides of a wall and meet at midnight, last ten seconds counted | see the head of the page | 229. The next song is promised to the comments |
| `train.html` (235, three.js, needs `"webgl": true`) | Leafy digits on a station platform: the 6 of 2026 hugs its friends and leaves by train, the 7 arrives on the front of a locomotive at midnight, fireworks (62 s, 30 fps, no voice, about 8 min to render with `CPN_JOBS=4`) | `song`, `chords`; story times in `K`, camera cuts in `CUTS`, characters in `digit(n, palette, flowers, seed)` | 235. The next story is promised to the comments |
| `cups.html` (221) | Follow the ball under the cups, 7 levels, faster and faster; the ball really follows every swap (63 s, no voice) | `seed`, `intro`, `levels` (`n` cups 3, 4, 5 or 7, `q` seconds per beat, `per` moves per beat, `pairs`, `turn`) | 221. Level 8 is promised to viewers. Viewers of 217 had found the ball "too easy to follow" |
| `kitten.html` (234, three.js, needs `"webgl": true`) | A furry 3D kitten stomps balloon words into the snow on the beats of Auld Lang Syne, gets fluffier at each word, flattens the 26 of 2026, pulls 2027 down on a rope, blows hearts and waves (62 s, no voice; about 16 min to render at 60 fps with `CPN_JOBS=4`) | `q` (seconds per beat), `song`, `chords`, `words` (six: whole word, letters, belly flop, the one that comes back, two short ones letter by letter; letters available: see `G` in the page) | 234. PROMISED: the next word or thing to squash is picked in the comments. The choreography is in `story()` |
| `spiral.html` (237, three.js, needs `"webgl": true`) | A true canon: 8 marbles hop down one spiral of musical keys, each one 8 beats after the one before; one of them turns gold (62 s, no voice) | `song` (whole number of `loop` beats over a repeating harmony, so that the entries fit), `bass`, `colors`, `win`, `gold`, `tail` | 237. PROMISED: the next song is picked in the comments |
| `fill.html` (238) | Marbles multiply on every note inside a glass shape until it is full, then the count appears and the glass bursts; the last shape (cat) wakes up (61.5 s, no voice) | `R`, `rounds` (`shape` of `SHAPES`, `start`, `q`, `colors`, `glow`, `key`, `fill` = packing, .9 to .94), `song`, `full`, `bars` | 238. PROMISED: the next shape is picked in the comments (add a polygon to `SHAPES`) |
| `panes.html` (239, three.js, needs `"webgl": true`) | One marble breaks 150 glass floors, one per note; on long notes the glass is thick, it cracks and gives way; the last floor takes 3 hits and the marble is gold inside (62 s, no voice) | `song` ([units, midi, hold 0/1, chord]), `last`, `open`, `land`, `outro` | 239. PROMISED: what breaks next is picked in the comments |
| `hole.html` (245, three.js, needs `"webgl": true`, toys in `toys3d.js`) | A hole swallows one toy per note and grows from 1.5 cm to the Sun (endless zoom), burps the first button back (60 s, no voice, 8 min to render with `CPN_JOBS=4`) | `song`, `parts` (slice of the song, `q`, `up`, `bass`), `grow` (log growth per second), `size0`, `menu` ([from, to, toy, colours]), `big` ([time, toy, tolerance, shortest note]), `lands`, `eat`, `burp` | 245. PROMISED: its next meal is picked in the comments (add a toy to `TOYS`, or another menu) |
| `popcorn.html` (246, three.js, needs `"webgl": true`) | Every kernel pops on a note, flies to a board and becomes one pixel of an emoji to guess; the eyes come last (60 s, no voice) | `cols`, `q`, `tune`, `bass`, `rounds` (`pic` emoji, `at`, `fill`, `hold`, `up`, `pow`, `bg`, `bulb`) | 246. PROMISED: the next animal is picked in the comments: a new emoji is a new script, no code |
| `jelly.html` (247, three.js, needs `"webgl": true`) | Blades cut jelly cubes on the notes, 8, 64 then 512 wobbly pieces, the floor opens; the last jelly has a face and breaks the knife (60 s, no voice) | `levels` (`look` 0 to 3, `n`, `cuts` [[beat, axis]], `burst`, `heal`, `burst2`, `drop`), `tries`, `snap`, `tune`, `keys` | 247. PROMISED: what the knife cuts next is picked in the comments |
| `jellies.html` (248, round 2 of 247, three.js, needs `"webgl": true`) | A jelly fruit and a jelly planet are opened to show their inside, then diced; the green jelly with a face multiplies at each cut (2, 8, 64, 512), turns red, eats the knife and becomes king (60 s, no voice) | `balls` (`look` 0 watermelon or 1 Earth, `first`, `close`, `cuts` or `seq`, `burst`, `drop`), `live` (`wake`, `splits`, `swarm`, `merge`, `crown`), `tempo`, `rest`, `song` | 248. PROMISED: the weapon of round 3 is picked in the comments |
| `lasers.html` (249, round 3, short format of 25 s, three.js, needs `"webgl": true`) | A layered candy jelly ball is opened and diced by red, green and blue lasers; the jelly king splits into 8 then 64, all put sunglasses on and the laser is reflected back (no voice) | `balls` (`look` 4 candy layers, 0 watermelon, 1 Earth), `live` (`splits`, `shades`, `fire`, `boom`, `merge`), `tempo`, `rest`, `song`, `roots` | 249. PROMISED: the weapon of round 4 is picked in the comments |
| `crush.html`, `tower.html`, `lights.html` | Multiplying balls, a growing tower, lights that go out | see 196, 197, 198 | |

Checks before the push: the voice lines do not overlap (`pipeline/tts.py` gives their lengths), nothing passes over the headline, the numbers shown are true in the simulation, "Simulated example" is on the picture.

## Contact center of tomorrow

This series replaces the rules above on length, structure and visuals. Model to copy: `scripts/130-tomorrow-press-one.json`.

- **Every script has** `"template": "tomorrow.html"`, `"series": "Contact center of tomorrow"`, `"episode": "Contact center of tomorrow · <n>"`, and no `oneOff`.
- **28 to 42 seconds: 85 to 125 spoken words, 7 to 10 scenes.** Our first viewers left after 1.5 to 2 seconds: the first scene is a `hook` of at most 7 words, spoken in under 3 seconds, that states a surprise or a loss. The second scene already shows the thing working. No introduction, no "today", no "imagine".
- **Show, do not explain.** One idea. A concrete person, order, call or shift. Then what happens behind it, then the takeaway, then the follow line. Never two scenes in a row with the same still picture: change the visual, or make the same one progress (`upto`, `step`, `active`, `now`).
- **Vary.** Across episodes, change the opening icon, the background, the order of the visuals. Two consecutive episodes never use the same main visual.
- **The saveable part** is a `list` of 2 or 3 items (last but one scene). **The last scene** is always `{"say": "Follow Call Path Notes for the contact center of tomorrow.", "show": {"big": "Call Path Notes", "sub": "<one short line tied to the episode>"}}`.
- **Facts.** Only what the "Verified facts" column of `ops/TOMORROW-BACKLOG.md` says, no more: preview stays "in preview", regions and versions stay out unless they are the subject. Names: "Amazon Connect" when speaking (now documented as Amazon Connect Customer), "agentic CX designer" (never "CX Cloud Designer"), "conversational analytics, formerly Contact Lens". Every invented number belongs to the simulated example; the page always shows "Simulated example". When AI can be wrong, say so: this series explains, it does not sell. No layoffs angle, no contempt for agents.
- **Voice.** Short sentences, spoken English. `say` is read as written: "A.I." reads well as "AI"; write "CRM", "ServiceNow", "Dynamics three sixty five", percentages in letters. `caption` (optional) is the same sentence as it should be displayed ("85%", "Dynamics 365"); it follows the voice word by word.
- **Dialogues.** In a `voice` scene, `"speaker": "caller"` or `"ai"` (next to `say`) changes the voice; `say` is then exactly the text of the turn shown. One scene per turn, the same `turns` in each, `upto` growing. A scene without `speaker` is the narrator. A turn in Spanish needs `"lang": "es"` next to `speaker` (native voices); no other foreign language is available, and the narrator always speaks English.

`show` holds exactly one visual, plus an optional `"bg": "ink" | "cream" | "coral"`. Repeat the same data over consecutive scenes and change only the progress field: the picture then continues instead of restarting.

| Visual | Data | Progress |
|---|---|---|
| `hook` | `{"hook": "Nobody presses 1 anymore", "strike": "presses 1", "icon": "keypad"}`; hook up to 40 characters, `strike` optional, `icon` optional: keypad (falls apart), wave, core (the AI) or an icon below | |
| `voice` | `{"voice": {"badge": "Speech to speech", "turns": [["caller", "…"], ["ai", "…"]], "upto": 1}}`; up to 6 turns of 130 characters | `upto` |
| `tools` | `{"tools": {"head": "While it talks", "center": "AI agent", "items": [["Order status", "truck"]], "active": [0], "done": [], "result": "Solved"}}`; 3 to 6 items of 18 characters | `active`, `done`, `result` |
| `rag` | `{"rag": {"question": "…", "docs": ["Warranty", "Returns policy"], "pick": 1, "snippet": "…", "answer": "…", "step": 1}}`; 2 to 4 documents; snippet up to 44 characters is best | `step` 1 scan, 2 passage lifted, 3 answer with source |
| `models` | `{"models": {"head": "One door, many models", "door": "Amazon Bedrock", "items": ["…"], "pick": 2}}`; the wheel turns without `pick`, stops on it with `pick` | `pick` |
| `score` | `{"score": {"head": "Call reviewed", "items": [["Greeting", true], ["Offered the upgrade", false]], "upto": 2, "score": 80}}`; 3 to 6 criteria; the score must match the criteria | `upto`, `score` |
| `ask` | `{"ask": {"prompt": "Which customers called twice?", "dots": 160, "hit": 19, "answers": ["19 of 160 calls", "Top reason: late refund"]}}`; first scene without `answers` (the question is typed), then with; `hit` matches the answer | `answers` |
| `forecast` | `{"forecast": {"head": "Monday, before it happens", "label": "Calls per half hour", "history": [20, 42, 80], "predict": [30, 62], "ticks": ["Last Monday", "Next Monday"], "staff": "Agents needed", "step": 1}}`; 5 to 9 history points, 3 to 6 predicted | `step` 1 history, 2 forecast, 3 agents needed |
| `adherence` | `{"adherence": {"head": "Plan against reality", "rows": [{"name": "Leo", "plan": [["phone", 3], ["break", 0.5]], "actual": [["late", 0.5], ["phone", 3]]}], "now": 0.6}}`; 1 to 3 people, block types phone, break, lunch, training, meeting, late, away; same total length in plan and actual; the page works out the percentage | `now` 0 to 1 |
| `versus` | `{"versus": {"left": {"head": "Yesterday", "lines": ["…"]}, "right": {"head": "Tomorrow", "lines": ["…"]}, "show": "left"}}`; 1 to 4 lines of 32 characters; `show: "left"` first, then without it. Neutral comparison by default; a side takes `"mark": "good"` (ticks) or `"bad"` (crosses, coral). Only when the right side replaces the left one (old way, new way), add `"replace": true`: the left side is struck out | `show` |
| `flow` | `{"flow": {"head": "One sentence, four systems", "nodes": [["Caller", "person"], ["AI agent", "core"]], "active": 1, "fail": 1}}`; 3 to 5 nodes | `active`, `fail` |
| `counter` | `{"counter": {"head": "Occupancy", "from": 0, "to": 85, "unit": "%", "label": "of logged-in time on contacts"}}` | |
| `list` | `{"list": ["…"], "head": "Before you launch", "upto": 3}`; items of 44 characters at most | `upto` |
| `big` | `{"big": "…", "sub": "…"}` | |

Icons: person phone headset db doc ticket crm calendar chart shield chat gear card truck search clock mail key star core. `head` takes 34 characters.

Post texts follow the section below, with "Contact center of tomorrow · <n>" as the series line. Hashtags of the subject first (#VoiceAI, #AIAgents, #RAG, #WorkforceManagement, #AmazonConnect, #Genesys, #Salesforce, #ServiceNow) then #ContactCenter.

## Post texts

`post.linkedin` (hook question, cause, practice, the line "Simulated example. Voice-over is AI-generated.", 3 to 5 hashtags), `post.youtube.title` (under 70 characters, ends with ` #shorts`), `post.youtube.description` (two sentences with the words people search for, then the same disclaimer as the existing scripts), `post.tiktok` (one line that promises the saveable part, and 4 or 5 hashtags). The LinkedIn text carries the checklist itself as a numbered list and names the series episode. `post.youtube.tags`: 15 to 18 search keywords, under 500 characters in total, from the specific (the problem in the words people type) to the general (`contact center`, `call center`, `customer service`), ending with `Call Path Notes`. The YouTube description is long on purpose: the question, the cause, the practice, the channel line, the disclaimer, then 3 or 4 hashtags ending with `#Shorts`. Copy the structure of the most recent script in `scripts/`, including any field it has that is not described here.

- YouTube titles use the words people search for: "Why [problem] Happens", "How to Test [operation]", "Before You Change [object]", "The Hidden Cost of [failure]", "Three Checks for [task]".
- TikTok: one short sentence with the problem and what to save, then specific hashtags (#callcenter #ivr #contactcenter #customerservice), never generic virality hashtags.
- LinkedIn: question, likely cause, "Before the next …:" and the numbered checklist, one question to the reader ("Which of these checks is easiest to overlook?"), the series line, "Simulated example. Voice-over is AI-generated.", 3 hashtags. It must make sense without playing the video.
- Never imitate an identifiable real customer or a real company incident.
