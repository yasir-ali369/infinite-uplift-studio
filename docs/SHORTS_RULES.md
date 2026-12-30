# Daily shorts (owner, 2026-12-30)
- Life lesson / motivation shorts for the channel: solid script, one story + one lesson, voice Aman, music and sounds that fit and carry josh.
- Every short has its own animation or footage that acts out the script (new story, new look). All permanent rules in `CHANNEL_RULES.md` apply
  (no hawa sound, no burned subtitles, moves every second, question hook, sounds below the narrator, subscribe ask).
- One short a day, live at **6:00 PM Pakistan time**. Make it early and schedule it on YouTube.
- Claude also looks after the channel: what gets views and why, weak points, competitors, what to do next.
- Public GitHub repos may be read or used where they help. Free methods only.
- How it is made: `shorts/NNN-slug/short.json` (script) -> push on branch `shorts` -> Action "Shorts voice" records Aman and commits it back ->
  `mixNNN.py` (music, sounds, timing) -> `render.py filmNNN NNN-slug video out.mp4`. New short = new `filmNNN.py`; `draw.py` and `score.py` are shared.
