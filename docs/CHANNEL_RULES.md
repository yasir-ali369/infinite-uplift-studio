# Channel rules (from the owner, always follow)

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
- Niche: history facts, incidents, curious "ansuni" stories (Zem TV style storytelling).
- 100% original: own script, own animation, free voice, free stock. Never reuse other creators' videos.
- Every video must be unique: different hook style, visual mix and pacing each time.
- Facts must be researched and sourced. No made-up details.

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

## Movement
- Nothing static: maps move, paper scenes get a slow push-in/pan, characters animate,
  stock clips use Ken Burns. Change the visual every few seconds where the dialogue allows.

## Zem TV format (followed for now)
Understood from research, not from watching their videos: hook of questions in the first
20 s with no greeting; fast, confident narration; constant visual changes (maps, archive-style
footage, on-screen dates/numbers); chapters with cliffhangers; ending with a takeaway and a
question to the audience. Titles use curiosity ("Why...", "The day...", "Downfall of...").

## On-screen extras
- A small **subscribe popup** pops up at bottom-centre in the middle of the video
  (`subscribe_at`, default 0.45 of the length). It is ONLY a plain red SUBSCRIBE button with
  animation and a finger that taps it (turns grey "SUBSCRIBED"). No logo, no channel name.
- Roman Urdu subtitles burned in; subtitles.srt also exported.

## Language
- Narration: Hindustani (Hindi/Urdu mix) with modern English words, written in Devanagari
  in `say` so the Hindi voice reads it naturally. Subtitles in Roman Urdu in `sub`.

## Delivery
- Videos are published as GitHub **Releases** ("Videos" on the repo page): mp4, thumbnail,
  subtitles.srt, upload.txt. When space is needed the **oldest videos are deleted first**
  (keep the newest 20).
- After every render send in chat, in separate code blocks: titles (3 options),
  SEO description with chapters, tags, and YouTube upload settings.
- **Titles, description, tags and chapter names are in ENGLISH**, SEO-friendly: main keyword
  in the title and first two lines of the description, relevant keywords only (no spam),
  3-5 hashtags at the end. Settings notes for the owner stay in Roman Urdu.
