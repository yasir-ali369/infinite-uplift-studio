# Channel rules (from the owner, always follow)

## ✅ APPROVAL FIRST (owner, 2026-12-04)
- Never start making or RE-RENDERING a video without the owner's approval. First tell him what will change and
  how long it will take (script/fixes + render time, see below), then wait for "ok/approve".
  Exception (owner 2026-12-07): fixing mistakes found in our own post-render QA -> re-render immediately, no wait.
- Typical times: new video = research + script + checks ~1-1.5 h, then render ~25-40 min.
  Re-render of an existing video with a few fixes = ~10-20 min fixes + ~25-40 min render.

## 🔍 FULL QA AFTER EVERY RENDER, THEN FIX + RE-RENDER YOURSELF (owner, 2026-12-07, after video 012)
- After the render, ALWAYS do the full QA before sending anything to the owner:
  1. Read the `===== STOCK QA =====` table in the job log: every stock clip must match its SENTENCE and the MOOD
     (012 had fireworks for a moon line, Egyptian hieroglyphs for an Agra dig, a Europe flood, a Western house).
     Check clip page names/tags; anything off-topic, wrong region or wrong mood = FAIL.
  2. Check preview frames, chapters/length, music level, language, visuals per line (the usual QA).
- If QA finds a wrong clip or any mistake: fix it and START THE RE-RENDER RIGHT AWAY with the corrected version
  (owner gave standing approval for these QA fix re-renders). Deliver only the corrected video.
- Code helps: story `"region": "south_asia"` + `"stock_avoid": [...]` reject off-region clips, and a clip must match
  at least half of the query's key words (studio/stock.py). The code is a filter, not a replacement for your review.

## 🎯 VISUALS MUST MATCH WHO WE TALK ABOUT (YouTube feedback on video 010, 2026-12-04)
- No blank / green-screen / chroma clips ever (they look like a glitch and viewers leave).
  `studio/stock.py` now skips chroma clips automatically and blocks words like "green screen", "mockup".
- When the narration is about South Asian people, places or culture (Pakistan, India, Delhi, Lahore, families,
  watch parties, weddings...), stock people must look South Asian: put "indian"/"pakistani"/"south asian" in the
  query, and if the clip may still show Western people, use our own animation (South Asian characters, living
  room, namecards, motion-graphic cards) instead. Never Western cafes/couples for a South Asian story.
- After each render read the STOCK USED list (and the log's `stock 'query' -> clip` lines) and replace any clip
  that does not fit before sending.
- Remind the owner to upload `thumbnail.jpg` as custom thumbnail (YouTube otherwise picks a random frame).

## 💎 QUALITY OVER FILE SIZE (owner, 2026-12-04)
- File size does not matter (e.g. 011 is 1.1 GB because of film grain; that is fine). Never lower quality to save
  space. Use as many animations/effects as the story needs; visuals may change every few seconds if that keeps
  them relevant to what is being said.

## 🎙️ VOICE = AMAN FOR ALL NEW VIDEOS (owner, 2026-12-28) - overrides the older voice notes below
- Every new video (015 onward) is narrated by **Aman** (Parler, `"voice": "parler"`). It is the default caption in
  `studio/audio.py` and `studio.check` FAILS on any other voice. 011-013 keep Rohit in their own `tts_caption`.

## 📝 NO SUBTITLES IN THE VIDEO + SOUNDS BELOW THE NARRATOR (owner, 2026-12-28) - PERMANENT
- No subtitles burned into the video any more. `sub` is still written: it makes subtitles.srt for optional upload on YouTube.
  Big pop words, numbers and name cards that belong to the animation stay.
- Element sounds are a little quieter (`SFX_DB`) and drop further while the narrator speaks (`SFX_DUCK_DB`):
  the narrator is always clearly on top.
- Subscribe is asked twice when it fits: once mid-video at a natural moment (right after a surprising answer or before a
  cliffhanger, one short sentence, 30-75% of the video, never in the middle of a tragic part) and once at the end. The corner
  button pops up exactly on the mid-video line (or in the middle if there is none), the centre button on the last one.
- Hook stays: strong big questions. The narrator keeps talking to the viewer like a storyteller all through.

## 🔇 NO AIR / HISS SOUNDS, EVER (owner, 2026-12-28, said more than once) - PERMANENT
- The "hawa" sound (whoosh) that played on nearly every picture change, plus the crowd noise and wind, was very
  annoying (e.g. 014 at "40,000 log rehte the"). `whoosh`, `crowd`, `cheer`, `wind` are removed from the engine and
  `studio.check` FAILS on them. Never add them back, also not under another name, not in music either.
- Every sound must belong to what is on screen and stay soft, under the voice. Elements bring their own sound
  automatically when they appear (`ELEMENT_SOUND` in `studio/beats.py`: paper, stone, chisel, train, water, steps, tick...).
  A new element in `studio/` = add its own fitting sound there. No fitting sound = no sound.
- Background music keeps playing softly through the whole video.

## 🎬 ANIMATION MOVES EVERY SECOND, WITH THE WORDS (owner, 2026-12-28, "jaise MR Y mein") - PERMANENT
- Animation is the life of the video: powerful, acting out exactly what is being said at that moment, never standing still.
- Time elements on the spoken word: `"at": "@word"` (word copied from `say`). Change the picture inside long lines with
  `beats`. `studio.check` FAILS (015+) when an animation has no new event about every 2.5 s or one stock clip runs over 6 s.
- After every preview AND render read `MOTION QA` in the log: still seconds on animations must be 0 (1-2 at most);
  fix them before sending. Offline previews also list stock lines (no clips there), ignore those.
- Every video has its own colouring + animation style that fits its topic (`"style"` is required from 015), never a copy
  of an earlier video's look, and new elements drawn for that story.

## 📦 RELEASE STYLE = SAME AS THE MR Y REPO (owner, 2026-12-28)
- Release title and tag = video folder name only. Files: mp4, thumbnail.jpg, subtitles.srt, youtube.md.
- Release text = youtube.md: Titles, Description, Tags, Settings, each in its own copy box, then the video length.
- NEVER sources, source links or the stock clip list in the release. Stock record is only in the render log
  (001-014: `docs/stock-record/`), sources only in story.json.

## 🎙️ Older voice notes (Parler, 2026-12-07)
- Every new video uses `"voice": "parler"` (deep, mature, confident + a slight bass boost `PARLER_EQ`).
  Only a little more bass than video 011, never heavy. Render with Actions -> "Render (Parler voice)".

- **Second approved voice: Aman (owner, 2026-12-22, "Aman ki bhi bohat achi hai").** Same Parler model; set `tts_caption` in story.json
  with "Aman speaks with..." (copy it from 014). Since 2026-12-28 Aman is the default. Owner rejected Kokoro and Piper
  (pronunciation not good). Possible upgrade to test later: bodhan-ai/indic-speak (gated, owner must accept the licence).

## 🎨 LOOK MATCHES THE STORY (owner, 2026-12-04)
- Every video's animation colours, design, layout and music must fit the story's era and mood, so viewers feel it.
  Example: Chaplin (silent-film era, dark mystery) -> whole video black & white old-film look
  (`"style": "silent_film"` in story.json: grain, flicker, dust, scratches), silent-film title cards
  (`intertitle`), film reels, old rotary phones, ragtime/stride piano music (`ragtime`, `silent_dark` moods).
- Owner repeated again (2026-12-07): every video gets its own colour theme like Chaplin = dark black & white,
  GTA = pink/neon. Pick the palette from the story's mood before writing scenes.
- Owner repeated (2026-12-04): EVERY video, not just Chaplin: animation, colour combination, style and visuals
  must feel relevant to what the viewer is hearing, so they stay engaged.
- Plan the look BEFORE writing scenes: era (1700s, 1940s, 1980s VHS, modern neon...), palette, fonts, props,
  backgrounds, music moods. Add new elements/styles to `studio/` when the story needs them.

## 🎙️ WRITE FOR THE VOICE (owner, 2026-12-04)
- Write `say` so it is EASY TO SPEAK and sounds like a fluent native speaker talking, not reading:
  short natural sentences, few commas (every comma = a pause; too many make the voice robotic), no long lists.
- English words and short English sentences go in ENGLISH LETTERS inside the Devanagari line when that is how
  people say them (e.g. "ये Oscar history का सबसे लंबा standing ovation है"), so the voice says them like
  normal Hinglish instead of breaking them up. Full English sentences are fine where needed.
- Don't change pitch per line just for "energy" (sounds fake); use rate only, gently.

- Voice test tool (2026-12-04): Actions -> "Voice test" (story folder, number of lines) narrates the same script
  with the current voice (edge), Indic Parler-TTS (Rohit) and IndicF5, and publishes MP3s as release
  `voice-test-<story>`. The open-source models are gated: repo secret `HF_TOKEN` is needed. Never clone a voice we
  have no permission for (IndicF5 terms); the F5 reference clip is AI4Bharat's own example prompt.
  Results 2026-12-04 (free CPU runner, 15 lines ~2 min audio): Parler ~34 min (full video ~2 h narration);
  IndicF5 did not finish in 3 h -> not usable without a GPU.
- **Owner's choice (2026-12-07): Parler voice** (more fluent, better accent, fewer mistakes than Madhur), made
  deeper, mature and confident via the caption (`PARLER_CAPTION` in studio/audio.py, override with `tts_caption`).
  story.json: `"voice": "parler"`, `"tts_speed": 1.15`. Narration takes ~2 h on the free runner (cached in .cache/tts,
  so re-renders of the same lines are fast).
  A single runner is too slow (first 011 attempt hit the 340-min limit), so Parler stories are rendered with
  Actions -> "Render (Parler voice)" (story folder): 8 parallel narrate jobs (tools/narrate_chunk.py) make the
  voice, then the normal render runs. A push no longer auto-renders a Parler story.

## ⚠️ LANGUAGE RULE #1 (owner has repeated this many times, 2026-12-03)
- Narration = **modern everyday Hindi/Urdu + English words.** Whenever an easy English word exists, USE THE ENGLISH
  WORD, not the traditional Hindi/Urdu one. Examples: Earth (not धरती/पृथ्वी), tilt (not झुकाव), point (23 point 4, not
  दशमलव), degree/temperature (not तापमान), tunnel (not सुरंग), distance (not दूरी/फ़ासला), moment (not लम्हा), result
  (not नतीजा), proof (not सबूत), sea/ocean (not समंदर), journey (not सफ़र), Egypt (not मिस्र), Stone Age (not पत्थर का
  ज़माना), AD/CE (not ईसवी), according to (not मुताबिक़), south/north (not दक्षिण/उत्तर).
- Write the English word in Devanagari in `say` (अर्थ, टिल्ट, टनल) and in English in `sub` (Earth, tilt, tunnel).
- `python -m studio.check` now FAILS on every word in `studio/language.py` (HARD_WORDS). That list is a minimum:
  before every render, Claude ALSO re-reads every line and swaps any other bookish word for English.
  Every new word the owner points out goes into HARD_WORDS in the same push.
- Video 009 was made before this check (owner: leave it as it is). Apply from video 010 onward.

## Topics
- The owner may (a) give a topic, (b) give a rough story idea, or (c) ask for trending topics.
  For (c) research what is trending/current (news, anniversaries "on this day", viral
  history questions) and propose 3-5 topics with a one-line curiosity hook each.
- For (a)/(b): research properly, pick the most surprising angle, then write the script.
  Accuracy first: every fact sourced.

## Script quality
- Intelligent, high-level storytelling for adults, not childish. Explain cause and effect.
- Engaging narration: short punchy sentences, rhetorical questions, mini-cliffhangers before
  chapter changes ("lekin asli twist abhi baaqi tha..."), tone changes with the situation
  (calm for background, tense for danger, heavy for tragedy, uplifting for the lesson).
- Goal: keep viewers watching till the end. End with a lesson and a question for comments.

## Content
- Niche: general **education** channel in Hindi/Urdu: true stories, history, facts, science,
  health, psychology, current affairs, general knowledge (Zem TV style storytelling).
- Each video goes in its topic playlist (e.g. "Untold History & True Stories"); suggest the
  playlist in the upload notes.
- 100% original: own script, own animation, free voice, free stock. Never reuse other creators' videos.
- Every video must be unique: different hook style, visual mix and pacing each time.
- Facts must be researched and sourced. No made-up details.
- **Two (or more) versions:** when sources disagree on a story, a number or a date (or there is a
  popular version and a researched one), show ALL versions to the audience on screen and in the
  narration ("Version 1 ... Version 2 ..."), say which sources say what, and do not hide any.
  Debunk viral myths only with a source.

## Length and pace
- Narration speed **1.25x** (edge-tts rate `+25%`, the default).
- Length follows the script, but must be **minimum 4 min, maximum 10 min**. The renderer
  stops if the voice track is outside this range.

## Hook (first 20-30 seconds)
- Very strong, Zem TV style: the hook is made of **questions** (plus at most one shocking
  fact to set them up) that the video will answer ("Kaise? Kisne? Kyun?"). Nothing else.
- Fast cuts: every hook line gets its own `visual`, big pop `text` and `punch` effects
  (zoom / flash / shake / boom). No slow intro, no "assalam o alaikum doston" before the hook.

## Visuals
- Visuals must match what the line is saying. Use per-line `visual` overrides generously.
- Mix animation (paper maps, characters, scenes) with realistic stock footage wherever the
  dialogue needs something real (places, objects, weather, crowds, old film look).
- Stock sources: Pexels, Pixabay, Wikimedia Commons (public domain / CC0 / CC BY only).
- Never use real photos of real people; show people as paper characters.
- 1080p (1920x1080), 24 fps.

## Music
- A **new original score for every video** (seeded by the story slug), changing with the
  situation per scene: `music` = mystery | curious | tension | action | sad | hope | epic
  (default from `tension`: >=0.8 action, >=0.4 tension). Free only. If the owner adds tracks
  (e.g. YouTube Audio Library) to `assets/music/`, those are used instead.
- **Background music level (owner, 2026-12-03):** a little louder than before, all through the video:
  `music_db` default is now **-18** (was -21). Only slightly: the voice must always stay clear on top. Sound
  effects stay as they are.
- **Music must be heard continuously, also under the voice (owner, 2026-12-03, video 010):** ducking under the
  voice is softer now: `duck_db` default **-6** (was -10), so the music never disappears while the narrator speaks.

## Movement
- Nothing static: maps move, paper scenes get a slow push-in/pan, characters animate,
  stock clips use Ken Burns. Change the visual every few seconds where the dialogue allows.

## Zem TV format (followed for now)
Understood from research, not from watching their videos: hook of questions in the first
20 s with no greeting; fast, confident narration; constant visual changes (maps, archive-style
footage, on-screen dates/numbers); chapters with cliffhangers; ending with a takeaway and a
question to the audience. Titles use curiosity ("Why...", "The day...", "Downfall of...").

## On-screen extras
- Subscribe popup = ONLY a plain red SUBSCRIBE button with animation and a finger that taps
  it (turns grey "SUBSCRIBED"). No logo, no channel name.
  - **Mid-video:** at the exact middle of the video (8 min video -> 4:00), it rises from the
    bottom edge in the **bottom-right corner**, never in the centre of the frame.
  - **End:** when the narrator asks to subscribe (line contains "सब्सक्राइब"/"subscribe", or
    `"subscribe": true` on the line) the same animation appears **in the centre of the frame**.
- Subtitles: only subtitles.srt, nothing burned into the video (owner 2026-12-28).

## Opening + schedule (owner, 2026-12-02)
- **Open on the main subject:** the very first frame shows the thing the story is about (the diamond, Santa,
  the company name...), even small, as our own animation. Then fast visual changes in the first 30 s.
- **Hook = big, curious questions,** not simple ones: surprising facts and mysteries that make people need the answer.
- **Two videos a week:** Tuesday + Friday.
- **GitHub space (owner, 2026-12-02):** Claude may delete old story folders / old videos itself whenever space
  becomes a problem. The workflow keeps the newest 20 videos and removes older copies of the same story automatically.

## Language and voice
- Narration: **easy, modern Hindustani** (simple Hindi/Urdu that everyone understands).
- **Casual everyday words + common English (owner, 2026-12-01, ALL videos):** write like people talk at home today.
  Use common English words instead of hard Hindi/Urdu: south/north (not dakshin/junoob/uttar), history, war,
  civil war, army, soldiers, record, deal, poem, scholars, volunteer, post office, average, famous, secret, etc.
  No heavy words like riwayat, mukhalifat, razakarana, khana jangi, mojid, tareekhdaan, ausatan, pur-asrar.
  Before every render, re-read the script once only for hard words and replace them.
  Replace any difficult Hindi or Urdu word with the common English word people actually use
  (e.g. "plan", "deal", "border", "army", "president", "attack"). No bookish words like
  "ख़ुदमुख़्तार", "मुनज़्ज़म", "तस्दीक़", "संगठित", "घोषित". Written in Devanagari in `say` so the voice
  reads it naturally. Subtitles in Roman Urdu in `sub`.
- Voice must sound smooth, native and **not AI-like**, with the **same loudness from start
  to end** (no dips). The renderer levels every line, compresses the voice and normalises to
  YouTube loudness (-14 LUFS). Pick the voice the owner approves from the "Voice samples"
  release (Actions → Voice samples); default `hi-IN-MadhurNeural`.
- Write for the ear: short sentences, natural pauses (`pause`), commas where a person
  would breathe, no long lists in one line.

## Delivery
- Videos are published as GitHub **Releases** ("Videos" on the repo page): mp4, thumbnail,
  subtitles.srt, youtube.md. When space is needed the **oldest videos are deleted first**
  (keep the newest 20).
- After every render send in chat, in separate code blocks: titles (3 options),
  SEO description with chapters, tags, and YouTube upload settings.
- **Titles, description, tags and chapter names are in ENGLISH**, SEO-friendly: main keyword
  in the title and first two lines of the description, relevant keywords only (no spam),
  3-5 hashtags at the end. Settings notes for the owner stay in Roman Urdu.

## Engagement rules (owner, 2026-11-30)
- **Animation and graphics must be engaging and NOT repetitive.** Do not reuse the same scene/pose/card
  again and again unless the story needs it. Every scene should look different from the last one.
- **Same character = same look.** A recurring person keeps the same costume all video (a priest always in a
  priest's robe, a police officer always in uniform) and his actions match what the line says.
- **Use stock footage intelligently:** only when the clip really matches the line; otherwise animation.
- **Hook (first ~30 sec): visuals change fast** (new visual every 2-4 sec: cuts, pop text, zooms, new elements).
- **Music all through the video**, in the background, changing with the situation (tension, sad, hope, action).
- **Sound effects:** whenever something NEW appears on screen (tag, card, character, animation) play a
  relevant sound. Match the meaning: something destroyed = glass breaking, money = cash register/coins,
  crash = impact, phone/notification = pop, police = siren, etc. (no crowd murmur, no whoosh: see the rule at the top)
- **Narrator voice:** energetic ("josh") and following the situation (fast/excited in action, calm/slow in
  sad parts), smooth, fluent, native-sounding, never stuck or robotic; modern easy Hindi/Urdu with common
  English words.
- **Description: NEVER add sources, source links or a "Sources" section** (owner said it twice, 2026-12-24, permanent). Sources stay in story.json only, for our own fact check.
- **Description:** never mention stock footage, animation, music source or how the video was made.
  (Stock credits are only written in the render log for the owner's record. Only no-attribution licences are used.)
- **Copyright:** never draw or show other companies' characters, logos or game/film footage (e.g. GTA's
  Jason/Lucia, Rockstar logo). Use original characters and a matching theme instead.
- **No logos, no lookalikes (owner, 2026-11-30, Marvel video):** no company logo (Marvel, Sony, Disney, Fox...),
  no hero that looks like a real character (no Spider-Man/Hulk-style cartoon), no photos of real actors.
  Instead: the NAME in big text on a plain colour card (`namecard`), paper studio buildings with the name
  (`studios`), name cards moving between studios (`transfer`), original paper heroes (`hero_a/b/c`) and
  silhouettes with a name label (`shadow_gold`). Never a costume pattern (e.g. red + web) behind a name.
- **Public-domain figures look like themselves (owner, 2026-12-01):** folk/historical figures (Santa, St Nicholas,
  Sinterklaas) must look like the real thing (classic red suit, white beard, bishop robes). Still never copy a
  company's version of them (e.g. Coca-Cola Santa ads, Rudolph's trademark design).

## Visual variety rules (owner, 2026-11-30, after video 003)
- **Every sentence (line) gets a NEW visual**: a new animation setup OR a new stock clip. Never keep the same
  picture for the next line. Only the **characters** may repeat (same look all video).
- **Mix stock + animation all through the video**: at least ~40% of lines are real stock clips (Pexels AND
  Pixabay are both used, the tool alternates them and never reuses a clip), so the video does not look fully animated.
- **Never repeat an animation/background**, especially in the hook: what the audience sees in the first
  30 sec must NOT come back before the middle. Example of the mistake: the car/traffic animation was used again
  and again (city/neon backgrounds have traffic; car chases): max 2 car scenes per video.
- Before pushing, run `python -m studio.check stories/NNN-slug` and fix every FAIL (and the WARNs).
- **Stock filter (2026-12-03):** `studio/stock.py` skips clips whose title/tags contain brand, logo, film-title or
  mismatched-festival words (BLOCKED_WORDS: e.g. a "Jurassic Park" VHS clip in video 010, a "Hanukkah" clip in 009).
  After every render, read the STOCK USED list in the render log; if a clip clearly does not fit, add the word and re-render.
  The render log prints which query picked which clip (`stock 'query' -> ...`).

## Audience + QA rules (owner, 2026-11-30)
- **Audience is Pakistan AND India.** When looking for topics, research trending searches/videos in BOTH
  countries (Google Trends PK + IN, YouTube trending PK + IN) and prefer topics that work for both.
  On India-Pakistan or India-China topics: show every side's claims equally, take no side.
- **Stock must match the sentence.** Use stock only when the clip really shows what the line says;
  if no relevant clip is likely, use animation. No irrelevant visual, ever.
- **Narration engaging** all through: questions, cliffhangers, short punchy sentences, energy per line.
- **Every video starts with a question hook** (first lines ask the audience questions).
- **Subscribe button** (plain animated button + tapping finger, no logo) appears mid-video automatically and
  again when the narrator asks to subscribe at the end. Every video ends with that ask.
- **QA before every render:** `python -m studio.check` runs locally AND in GitHub Actions before rendering
  (the render stops if a rule is broken), plus a local offline preview where frames are checked by eye.
- **Keep GitHub organized:** one folder per video in `stories/`, the list of all videos in `docs/VIDEOS.md`.
