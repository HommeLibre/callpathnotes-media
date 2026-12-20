# Call Path Notes — media

Short vertical videos about what really happens inside contact centers. *Inside the contact center. Beyond the AI hype.*

Call Path Notes is an independent publication by the founder of ConnectOps. All scenarios are simulated; no real customer data. Voice-over is AI-generated (Kokoro, Apache-2.0). Product names and trademarks belong to their respective owners; no endorsement or affiliation is implied.

- `scripts/` one JSON per video: scenes (spoken line, caption, diagram) and the post text for each network.
- `pipeline/` renderer: `bash pipeline/setup.sh` once, then `node pipeline/render.mjs scripts/<id>.json` writes `videos/<id>.mp4` (1080x1920, H.264, AAC).
- `videos/` the published MP4 files.
- `RUNBOOK.md` instructions for the scheduled cloud task.
