# Infinite Uplift Studio: instructions for Claude

This repo makes long-form history/incident videos for the YouTube channel **Infinite Uplift**
(owner: Yasir). Any Claude chat that gets this repo link must follow this file and
`docs/CHANNEL_RULES.md`. Every new instruction from the owner must be added to
`docs/CHANNEL_RULES.md` (rule) and `docs/INSTRUCTIONS_LOG.md` (dated log) in the same push.

## DAILY SHORTS (separate job, branch `shorts`)
This channel also gets one life-lesson short every day at 6:00 PM Pakistan time. Everything about it (permanent rules, workflow, looks used, topics)
is on the branch **`shorts`**: `git checkout shorts`, then read `docs/SHORTS_RULES.md` completely before doing anything with shorts.
- A daily scheduled task on the owner's first Claude account already makes and uploads them (since 2026-12-30). From any other chat or account: do NOT
  start a second daily job. First ask the owner whether he wants to move the job here, change a rule, or only see the status (`shorts/uploads.json`).
- For shorts the owner gave standing approval; the "Approval first" rule below is for the long videos.

## Talking to the owner
- Reply in **Roman Urdu** with English terms. Direct, step-by-step, complete outputs.
- **Most repeated owner instruction:** narration in modern everyday language with English words, never traditional
  Hindi/Urdu words (see LANGUAGE RULE #1 in `docs/CHANNEL_RULES.md`).
- The owner does not code. Do all repo work yourself; tell him only what to click or check.
- **Approval first:** never start a new video or a re-render before the owner approves; tell him the time first.
  Exception: mistakes found in our own post-render QA are fixed and re-rendered right away.
- **Voice of every new video = Aman** (`"voice": "parler"`, Aman caption; render with "Render (Parler voice)").
- **No whoosh/wind/crowd noise ever; every element has its own fitting soft sound; animation moves every second with the
  words** (`"@word"` times + `beats`, MOTION QA = 0 still seconds). See the two PERMANENT rules in `docs/CHANNEL_RULES.md`.
- **No subtitles in the video**, sounds always below the narrator, subscribe asked mid-video (natural moment) + at the end.
- Every video's look (colours, style, animation, music) matches its era and mood; people in stock clips match
  the people in the story (South Asian stories -> South Asian visuals). See `docs/CHANNEL_RULES.md`.

## If the owner only sends the repo link
Read this file and `docs/CHANNEL_RULES.md`, then ask (in Roman Urdu) which he wants:
his own topic, his rough story idea, or trending-topic research (offer 3-5 researched topics).

## Making a new video (the workflow)
1. Owner gives a topic / rough idea, or asks for trending topics (research them on the web).
2. Research it on the web first. Every date, number and name must come from a source;
   put the source URLs in `sources`. (record only: NEVER in the YouTube description or in the chat text he copies). If sources disagree, say so in the script.
3. Write `stories/NNN-slug/story.json` (next free number) following `docs/STORY_FORMAT.md`
   and every rule in `docs/CHANNEL_RULES.md`.
4. Run `python -m studio.check stories/NNN-slug` (owner's variety rules: new visual every line, 40%+ stock,
   no repeated animation, hook looks not reused before the middle, AND the language rule: no bookish Hindi/Urdu
   word where an easy English word exists, see `studio/language.py`). Fix every FAIL. Then re-read every `say`
   line yourself once more only for language: modern words + English (Earth, tilt, distance, tunnel...).
5. Preview locally before pushing (no voice/stock in the sandbox):
   `STUDIO_OFFLINE=1 STUDIO_SCALE=0.5 python -m studio.render stories/NNN-slug`
   and look at frames (ffmpeg -ss ... -frames:v 1).
6. Commit and push to `main`. The "Render video" GitHub Action renders it (~20-30 min),
   publishes it under **Releases** (mp4, thumbnail, subtitles.srt, youtube.md) and deletes the
   oldest videos when there are more than 20.
7. Watch the run with `gh run list` / `gh run view`. When done, read the job log: it prints
   youtube.md between `===== UPLOAD NOTES` and `===== END NOTES =====`.
8. Send the owner in chat, each in its own code block: **Titles**, **Description**
   (English, SEO, with real chapter timestamps), **Tags** (English), **Settings**. Plus the Releases link.
8b. FULL QA before step 8 (owner rule 2026-12-07): read the `===== STOCK QA =====` table in the log; every clip must
   match its sentence + mood + region. If anything is wrong: fix and re-render right away (standing approval),
   deliver only the corrected video.
9. Be honest: Claude cannot watch or hear the final video (downloads are blocked in the
   sandbox). Say what was checked (preview frames, logs) and ask the owner to review.

## Code map
- `studio/render.py`: timeline (voice per line), audio mix, frame loop, thumbnail, SRT, upload notes
- `studio/maps.py`: paper maps, regions (REGIONS dict for historical borders), arrows, markers
- `studio/stage.py`: backgrounds, puppet characters (CHAR_STYLES), effects
- `studio/cards.py`: title/fact/quote cards, subtitles, pop text, punch fx, subscribe button popup
- `studio/beats.py`: word-synced times, pictures changing inside a line, element sounds, motion QA
- `studio/stock.py`: Pexels, Pixabay, Wikimedia Commons (free licences only)
- `studio/audio.py`: edge-tts voice, original procedural music, sfx, mixing
- New characters, regions or backgrounds for a story: add them to the code, keep the paper style.
