# Writing a Call Path Notes script

One JSON file per video in `scripts/<id>.json`. `id` is the next number from `python3 ops/plan.py next-id` plus a short English slug: `007-callback`. Check the file with `python3 ops/validate.py scripts/<id>.json` before committing; pushing it starts the render.

## Editorial line

- English, plain words, calm voice. One video, one idea: a problem the customer can see, one plausible technical cause, one good practice. 25 to 40 seconds, at most 85 spoken words.
- Inside the contact center, beyond the hype: IVR and menus, routing, queues, transfers, bots, callbacks, agent desktop, workforce management, quality, reporting.
- Vendor neutral. Say "one possible reason", never "the reason". No statistics that cannot be sourced, no real company, no real customer, no promise.
- First scene: a hook the viewer recognises in two seconds. Last scene, always: say "Follow Call Path Notes for more.", caption "Follow *Call Path Notes* for more.", show `{"big": "Call Path Notes", "sub": "Inside the contact center. Beyond the AI hype."}`.

## Scenes (5 to 10)

```json
{"say": "spoken line", "caption": "on-screen line with *highlight*", "show": { ... }}
```

- `say` is read by the voice: write numbers in letters ("press one"), no symbols, no abbreviations the voice would spell badly.
- `caption` is optional (defaults to `say`), at most 95 characters, `*stars*` colour the key words.
- `show` is either a big word or a call path:
  - `{"big": "Press 1", "sub": "small line", "bigColor": "fail"}` (`bigColor` optional, orange for a failure). Keep `big` under 16 characters.
  - `{"nodes": ["Caller", "Main menu", "Queue", "Agent"], "active": 1}`: up to 5 boxes from top to bottom, each label under 22 characters. `active` is the index of the box the call has reached. Optional: `fail` (index of the box in error, orange), `loopTo` (index the call is sent back to, draws the loop arrow), `fix` (label of the green fix box, drawn beside the `active` box or beside `fixFrom`).
  - Keep the same `nodes` list over consecutive scenes so the dot travels instead of jumping.

## Post texts

`post.linkedin` (hook question, cause, practice, the line "Simulated example. Voice-over is AI-generated.", 3 to 5 hashtags), `post.youtube.title` (under 70 characters, ends with ` #shorts`), `post.youtube.description` (two sentences with the words people search for, then the same disclaimer as the existing scripts), `post.tiktok` (one line and 4 or 5 hashtags). `post.youtube.tags`: 15 to 18 search keywords, under 500 characters in total, from the specific (the problem in the words people type) to the general (`contact center`, `call center`, `customer service`), ending with `Call Path Notes`. The YouTube description is long on purpose: the question, the cause, the practice, the channel line, the disclaimer, then 3 or 4 hashtags ending with `#Shorts`. Copy the structure of the most recent script in `scripts/`, including any field it has that is not described here.
