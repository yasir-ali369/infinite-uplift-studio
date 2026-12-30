# Daily shorts (owner, 2026-12-30)

## MOST IMPORTANT, PERMANENT (owner, 2026-12-30)
1. **Run by yourself.** Do not message or ask the owner for each video. Pick the topic, make it, check it, upload it and schedule it for 6:00 PM PKT,
   one a day, on and on. Tell him only about an emergency (upload fails, channel disconnected, copyright/strike, credits or limits stop the work).
2. **Settings on every upload:** title + description language Hindi, video language Hindi, altered/AI content = No (true for our cartoon drawings;
   if a video ever shows realistic fake people, places or events, do not answer No: change the video), paid promotion = No, not made for kids,
   category Education, public.
3. **Every short has its own animation style and colours that fit its script.** Never the same palette, layout or shots as an earlier short. Write the look
   in the "Looks used" table below BEFORE drawing, and check it is different from all rows.
4. **Characters are detailed:** full faces (eyes with lids and iris, brows, hair strands, beard/wrinkles by age), clothes with folds and shading, real
   hands, feelings that change with the words. South Asian people and homes. Use and extend `shorts/people.py`; no plain stick or blob people.
5. Rapid, powerful animation: a new shot about every 1-1.5 s, on the strong words.

### Looks used (add a row for every short)
| # | Slug | Palette + style | Main pictures |
|---|---|---|---|
| 001 | ek-hi-ghalti | navy night, amber flame, pink dawn, flat vector | matches, exam papers, gap in the road, signpost |
| 002 | saal-badal-gaya | deep teal + copper + cream, ink-and-lamp, detailed faces | midnight clock, diary, phone "Ammi", empty chair |

### Topic list (approved 2026-12-30; after it, choose new lesson stories yourself)
31 Dec Saal Badal Raha Hai, Tum Kab Badloge? · 1 Jan Baap Ne Jhoot Bola, Beta Ro Para · 2 Jan 500 Ka Note Aur Ek Dost · 3 Jan Boss Ne Nikala, Phir Usi Ne
Call Ki · 4 Jan Sab Se Tez Larka Kyun Haar Gaya? · 5 Jan Ghussa 10 Second Ka, Nuqsan 10 Saal Ka · 6 Jan Log Kya Kahenge?

## Basics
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
