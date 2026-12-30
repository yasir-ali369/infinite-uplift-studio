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
- Daily start: 2026-12-30, 6 PM PKT (001 uploaded, YouTube id Csyns3Zggz8). Settings for every short: category Education, not made for kids, public.
- Owner wants ONE approval for a batch, not one per video: show the batch (topics, titles, times) once, then make, upload and schedule it.
- vidIQ free plan: 3 YouTube uploads a day, credits are few. The connected channel must be Infinite Uplift (Jungle Zone was removed from vidIQ).
- Audit 2026-12-30: 5.9K views but 0 new subscribers in 30 days; half the viewers leave in the first 10%; audience mostly men 25-54, so lessons on
  work, money, home and relations too, first second strong, a reason to subscribe inside the story, Roman Urdu titles.
