# Daily shorts (owner, 2026-12-30)

## MOST IMPORTANT, PERMANENT (owner, 2026-12-30)
1. **Run by yourself.** Do not message or ask the owner for each video. Pick the topic, make it, check it, upload it and schedule it for 4:00 PM PKT,
   one a day, on and on. Tell him only about an emergency (upload fails, channel disconnected, copyright/strike, credits or limits stop the work).
2. **Settings on every upload:** title + description language Hindi, video language Hindi, altered/AI content = No (true for our cartoon drawings;
   if a video ever shows realistic fake people, places or events, do not answer No: change the video), paid promotion = No, not made for kids,
   category Education, public.
3. **Every short has its own animation style and colours that fit its script.** Never the same palette, layout or shots as an earlier short. Write the look
   in the "Looks used" table below BEFORE drawing, and check it is different from all rows.
4. **Characters are detailed:** full faces (eyes with lids and iris, brows, hair strands, beard/wrinkles by age), clothes with folds and shading, real
   hands, feelings that change with the words. South Asian people and homes. Use and extend `shorts/people.py`; no plain stick or blob people.
5. Rapid, powerful animation: a new shot about every 1-1.5 s, on the strong words.

6. **Always 4 days ready (owner, 2026-12-30):** keep 4 shorts scheduled ahead. As soon as 3 or fewer are waiting, make new ones (at most 2 in one run)
   until 4 are waiting. Topics: your own choice, lesson stories or what is trending now, never a repeat.
7. **Nothing twice:** no story, script, title, twist, hook line, melody or look that was used before. Read every earlier `short.json` first.
8. Music, sounds, animation and picture quality must match each sentence. Fix it before uploading if it does not.
9. **Language Hindi is a must on every short** (video + title/description), with not made for kids, AI no, paid promotion no. The Action "Shorts
   settings" sets them by itself once the Google keys are in GitHub Secrets. The owner put the Google key setup off for now (2026-12-30):
   do not ask him for it again; only list the shorts without the language in the weekly report.
10. **Only ONE Claude account runs the daily job.** Before making a short: `git pull`, look at `uploads.json` and the folders; push the new
   `short.json` first (that reserves number and topic), so two chats never make the same day's short.

11. **Channel plan (owner's decision, 2026-12-30):** shorts = lesson and motivation stories; long videos = facts, mystery and history (Tue + Fri). Keep both.
    A short does NOT have to match the long video of that day (owner): choose topics by your own analysis of what works.
    Long videos already scheduled, 6 PM PKT: 1 Jan Chaplin's stolen coffin, 5 Jan Kaala Taj Mahal, 8 Jan Roopkund lake, 12 Jan Mohenjo-daro writing.

12. **Title, description, hashtags (owner, 2026-12-30):** title = strong curious line in Roman Urdu + ` #lifelesson` (or one other hashtag that fits the
    story better). Never `#shorts`, YouTube knows it already. Description: 1-2 lines that make people curious without giving away the twist, one
    question for the comments, then 4 hashtags: always `#InfiniteUplift` (the channel's own) first, `#lifelesson`, and two that fit the story.
13. **Be the channel's expert:** before choosing a topic look at how the last shorts did (views, how long people stay) and do more of what works. Use
    every skill and tool you have, spend vidIQ credits carefully (150 a month).
14. **Limit reached in the middle?** Push what is done after every step. The next run first finishes the unfinished short, then goes on. No message needed.

15. **Solid QA before every render (owner, 2026-12-30), like the long videos. No QA PASS = no video:**
    a) `python shorts/qa.py pre filmNNN NNN-slug`: machine check of script (hard words, repeats), voice, shot lengths, something moving all the time, black or
       empty pictures, captions cut / overlapping / under YouTube's buttons, colours too much like an earlier short, sound levels, title, hashtags, date.
    b) `python shorts/qa.py sheet filmNNN NNN-slug /tmp/sh`: OPEN every picture and look at every shot at 3 moments like a strict viewer: does it show what the
       sentence says? hands and arms right (not through the face, on the thing they hold)? same clothes in the same scene? anything cut off, odd colour,
       wrong text, ugly? Fix it, then write `eyes.txt`: first line the id the sheet printed, then one honest line per shot. Any later change needs a new look.
    c) The Action runs (a) again before rendering and `qa.py post` on the finished file. FAIL = it stops. Never lower a limit just to pass.
    d) Baked limits: captions between y 110 and 1530, at least 18 shots, 0.75-3 s each (last one up to 7 s), 32-58 s in all.

16. vidIQ upload count (3 a day) starts again at 1:00 PM Pakistan time; `vidiq_user_videos` and `vidiq_update_video` cost 5 credits each, so call them once.
    To replace a scheduled short: `vidiq_social_post_draft_update` with replaceScheduled (try twice if YouTube kept the time), publish, then check that the
    old copy has NO publish time any more.

17. vidIQ's 3 uploads count from midnight Pacific = 1:00 PM PKT. A run before 1 PM makes the film, saves the vidIQ draft and publishes the draft after 1 PM.
    Heavy skia ImageFilters (dilate) make a frame 10x slower: `film004.py` has the fast paper cut-out (`Paper`, `cut`), use that way.
    If vidIQ says "YouTube is temporarily limiting requests", wait and check the status again: it retries by itself. Never publish twice.

18. Learned 2027-01-01: 833+ letters in `short.json` = about 60 s, too long. Keep the 12 lines under about 780 letters in all. One "Shorts voice" run records only ONE
    folder: push the next `short.json` after the "Voice: ..." commit of the one before. Test the last frame of every shot (`qa.py pre` does it now).
    Full-frame looks (`film005.py` pencil, `film006.py` print) work on the finished picture with cv2; captions are drawn after it so they stay sharp.

19. `shorts/pending.json` = finished shorts whose vidIQ draft still waits for the upload count. Look there first in every run.
    A saved draft can show `scheduledFor: null` later: set `publishAt` again with `vidiq_social_post_draft_update`, see the time in the answer, then publish.

20. Learned 2027-01-02: Aman's "नई" (new) sounds like "नहीं" (no) - write `new`. Draw the whole film against a guessed `timeline.json` while the voice Action runs (about 20 min),
    then only move the fractions. Cracks / hammers / pieces go BEHIND faces. `film007.py` has the fast brush outline (`Pen`, `ink`). The finished mp4 in Releases can be downloaded
    with `gh api -H "Accept: application/octet-stream"`: look at real frames before uploading. First views: 001 1352, 002 1012, 003 989 in its first 17 hours (family stories work).

### Looks used (add a row for every short)
| # | Slug | Palette + style | Main pictures |
|---|---|---|---|
| 001 | ek-hi-ghalti | navy night, amber flame, pink dawn, flat vector | matches, exam papers, gap in the road, signpost |
| 002 | saal-badal-gaya | deep teal + copper + cream, ink-and-lamp, detailed faces | midnight clock, diary, phone "Ammi", empty chair |
| 003 | papa-ka-jhoot | plum + magenta night, street-lamp yellow, wet neon, comic halftone dots | rain, delivery bike, helmet eyes, door, fees envelope, hug |
| 004 | 500-ka-note | bright day: leaf green + mustard + sky blue, paper-cut collage with white edges | green 500 note, classroom, falling book, letter, two tea cups |
| 005 | boss-ki-call | black, white and graphite grey + ONE signal red, pencil sketch with hatching on drawing paper | red office chair, cardboard box, park bench, lunch box with gold bangles, phone "Boss" |
| 006 | sab-se-tez-larka | brick-red track + lavender dawn + lime yellow, retro sports poster, speed lines, long shadows | starting blocks, medals, time written on a palm, stopwatch, look back |
| 007 | das-second-ki-deewar | cobalt blue + ivory + turquoise + burnt orange, hand-painted glazed tiles, blue brush outline, cracks that get filled with gold | brick wall through a house, one shared plate, tape ball, ladder, box of new balls, two hammers |

### Topic list (approved 2026-12-30; after it, choose new lesson stories yourself)
31 Dec Saal Badal Raha Hai, Tum Kab Badloge? · 1 Jan Baap Ne Jhoot Bola, Beta Ro Para · 2 Jan 500 Ka Note Aur Ek Dost · 3 Jan Boss Ne Nikala, Phir Usi Ne
Call Ki · 4 Jan Sab Se Tez Larka Kyun Haar Gaya? · 5 Jan Ghussa 10 Second Ka, Nuqsan 10 Saal Ka · 6 Jan Log Kya Kahenge?

## Basics
- Life lesson / motivation shorts for the channel: solid script, one story + one lesson, voice Aman, music and sounds that fit and carry josh.
- Every short has its own animation or footage that acts out the script (new story, new look). All permanent rules in `CHANNEL_RULES.md` apply
  (no hawa sound, no burned subtitles, moves every second, question hook, sounds below the narrator, subscribe ask).
- One short a day, live at **4:00 PM Pakistan time** (owner changed it from 6 PM on 2026-12-30, permanent, every day). Make it early and schedule it on YouTube.
- Claude also looks after the channel: what gets views and why, weak points, competitors, what to do next.
- Public GitHub repos may be read or used where they help. Free methods only.
- **How a short is made (branch `shorts`):**
  1. `shorts/uploads.json` + vidIQ list = what is already scheduled. Next free date -> next topic. New folder `shorts/NNN-slug`, new row in "Looks used".
  2. `short.json`: 11-12 lines, 40-50 s, Hindi/Urdu in Devanagari + English words (`studio/language.py` hard_words must be empty). True feelings, one
     twist, one lesson. Invented people only; never present a made-up story as a real person's.
  3. Push it -> Action "Shorts voice" records Aman (2 takes per line) and commits `voice/`. Read the `heard` words, choose the take per line -> `takes`.
  4. `filmNNN.py`: shots `SCENES = [(line, fn[, fraction])]`, about 24 shots; fraction 1.8 = 0.8 s after the line ended. Characters from `people.py`
     (bust, person, hand). `film002.py` is the best example; copy its helpers, never its look.
  5. `mixNNN.py` with `engine.py` (load, finish) + `score.py`: new melody and instruments for the mood, own sound for every element.
  6. `python sheet.py filmNNN NNN-slug out.jpg 0.4,0.85` -> LOOK at every frame; fix overlaps, cut text, ugly shapes, text over text. No shot under 0.9 s.
  7. `publish.json` (channel, title in Roman Urdu + " #lifelesson", description in Roman Urdu, tags, category 27, publish_pkt) -> push ->
     Action "Shorts publish" renders it and puts it in Releases `short-NNN-slug`.
  8. If the Action already uploaded it (its slug is in `uploads.json` after the run: Google keys are set), only check the time and skip vidIQ.
     Otherwise vidIQ: import the release link (`vidiq_video_upload`), draft for the YouTube account "Infinite Uplift" (public, category 27, containsSyntheticMedia
     false, publishAt 16:00 +05:00), publish, check the status and that YouTube shows the right scheduled time. Add it to `uploads.json`, push.
- **Faster, stronger animation (owner, 2026-12-30, after sample 001):** the picture follows every sentence rapidly. Aim for a new shot, camera move or
  big action about every 1-1.5 s, hits exactly on the strong words, no shot over 2.5 s. The more powerful the animation, the more engaging the short.
- Channel = **Infinite Uplift**; topics = lesson stories and motivation.
- Must work with the owner's PC off: `publish.json` -> Action "Shorts publish" renders and uploads (private, goes public at `publish_pkt`).
  YouTube keys live only in GitHub Secrets (YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN). This repo is public: never commit them.
- Upload route (first choice): finished short in Releases (`short-NNN-slug`) -> vidIQ connector imports that link -> YouTube post scheduled for
  4:00 PM PKT (standing approval). `upload.py` with Google keys is only the backup. Make 7 shorts at a time so a week is always ready.
- Daily start: 2026-12-30, 6 PM PKT (001 uploaded, YouTube id Csyns3Zggz8). Settings for every short: category Education, not made for kids, public.
- Owner wants ONE approval for a batch, not one per video: show the batch (topics, titles, times) once, then make, upload and schedule it.
- vidIQ free plan: 3 YouTube uploads a day, credits are few. The connected channel must be Infinite Uplift (Jungle Zone was removed from vidIQ).
- Audit 2026-12-30: 5.9K views but 0 new subscribers in 30 days; half the viewers leave in the first 10%; audience mostly men 25-54, so lessons on
  work, money, home and relations too, first second strong, a reason to subscribe inside the story, Roman Urdu titles.
