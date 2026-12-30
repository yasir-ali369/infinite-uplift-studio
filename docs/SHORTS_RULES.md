# Daily shorts (owner, 2026-12-30)
- Life lesson / motivation shorts for the channel: solid script, one story + one lesson, voice Aman, music and sounds that fit and carry josh.
- Every short has its own animation or footage that acts out the script (new story, new look). All permanent rules in `CHANNEL_RULES.md` apply
  (no hawa sound, no burned subtitles, moves every second, question hook, sounds below the narrator, subscribe ask).
- One short a day, live at **6:00 PM Pakistan time**. Make it early and schedule it on YouTube.
- Claude also looks after the channel: what gets views and why, weak points, competitors, what to do next.
- Public GitHub repos may be read or used where they help. Free methods only.
- How it is made: `shorts/NNN-slug/short.json` (script) -> push on branch `shorts` -> Action "Shorts voice" records Aman and commits it back ->
  `mixNNN.py` (music, sounds, timing) -> `render.py filmNNN NNN-slug video out.mp4`. New short = new `filmNNN.py`; `draw.py` and `score.py` are shared.
- **Faster, stronger animation (owner, 2026-12-30, after sample 001):** the picture follows every sentence rapidly. Aim for a new shot, camera move or
  big action about every 1-1.5 s, hits exactly on the strong words, no shot over 2.5 s. The more powerful the animation, the more engaging the short.
- Channel = **Infinite Uplift**; topics = lesson stories and motivation.
- Must work with the owner's PC off: `publish.json` -> Action "Shorts publish" renders and uploads (private, goes public at `publish_pkt`).
  YouTube keys live only in GitHub Secrets (YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN). This repo is public: never commit them.
- Upload route (first choice): finished short in Releases (`short-NNN-slug`) -> vidIQ connector imports that link -> YouTube post scheduled for
  6:00 PM PKT after the owner approves the batch. `upload.py` with Google keys is only the backup. Make 7 shorts at a time so a week is always ready.
