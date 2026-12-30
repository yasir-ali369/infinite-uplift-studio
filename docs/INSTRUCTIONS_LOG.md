# Owner instructions log

Newest at the bottom. Each entry is turned into a rule in `CHANNEL_RULES.md`.

## 2026-11-27
- Revive the Infinite Uplift channel with original content that can be monetized; no clips of other creators.
- Long videos like Zem TV: history facts and incidents, story-driven, curious.
- Animation with maps and characters that follow the story; realistic stock where needed.
- Voice: free, natural, Hindi/Urdu mix with modern English words (not the owner's own voice).
- Everything free; machine-independent, runs on GitHub; Claude does all the work.
- Pilot topic: "Ek Din Ka Mulk" (Carpatho-Ukraine, 1939).
- Save every instruction in the repo so any Claude chat given the repo link knows what to do.
- Keep everything organised; videos in a separate place for direct download; when space is
  needed delete the oldest videos first.
- Narration at 1.25x; length follows the script but stays between 4 and 10 minutes.
- Subscribe popup in the middle of the video, small, bottom-centre.
- Very strong hook at the start with questions about the video (Zem TV style) and strong visuals.
- Visuals must match each dialogue line; mix animation and realistic footage.
- 1080p quality.
- After each video send in chat (separate boxes): SEO description with chapters, titles, tags,
  and the YouTube settings to use.
- Subscribe popup: no logo and no "Infinite Uplift" text; just a simple animated SUBSCRIBE button with a finger tapping it. Apply to the current video too.
- Titles, description and tags in English, SEO-friendly, relevant keywords only.
- From now on the owner may send only the repo link; Claude must know the workflow from the repo.
- Owner may ask for trending-topic research or give a rough story idea; Claude researches,
  keeps facts accurate, makes it curious and writes the script.
- Hook = only questions and engaging lines; engaging, situational, intelligent narration that
  keeps viewers till the end.
- New music every video, free sources, curious and changing with the situation.
- Very good visualization with movement; follow the Zem TV format for now.
- Voice: smooth, native, no AI feel; same voice quality and loudness throughout (it dipped in
  places in the pilot). Language modern and easy Hindi/Urdu; difficult words in common English.
- Channel is a general education channel: true stories, facts, science, health, current affairs, psychology, history. The pilot went into the History playlist.
- Subscribe button: mid-video at the exact middle, popping up from the bottom in the bottom-right corner (not centre). At the end, when the narrator says to subscribe, the animation appears in the centre of the frame.
- Video 002: Black Friday history (1869 gold panic + Philadelphia police origin), combined into one video.
- If a story has two versions, keep both in front of the audience.
- Owner trusts Claude with hook and structure (already in the rules); propose ideas first, build after approval.

## 2026-11-30
- Next video: GTA 6 (trending). Owner wants game theme, energetic narration, unique question hook.
- Engaging, non-repetitive animation; same character keeps the same costume; smart stock use.
- Hook first 30 sec: fast-changing visuals. Music throughout, matching the situation.
- Relevant sound effect whenever something new appears (example: "destroyed" = glass breaking).
- Narrator: energetic per situation, smooth, fluent, native, modern words.
- Description must not say we used stock footage/animation or how the video was made.
- (after 003) Use much more stock video from both APIs (Pexels + Pixabay), mixed with animation, so the video is not all animated.
- Every sentence needs a new visual (new animation or new stock clip). Do not repeat animations (the car animation was repeated, even in the hook). Audience wants everything new except the characters.
- Added `studio/check.py` to enforce this before every push.
- Audience = Pakistan + India: research trending in both countries.
- Stock video must match the sentence, no irrelevant visual. Narration engaging. Every video: question hook + subscribe button.
- QA before every render (studio.check now also runs in GitHub Actions). Keep GitHub organized (docs/VIDEOS.md).
- Next: video 004 Galwan Valley (film Maatrubhumi releases 4 Dec 2026); re-render 003 GTA with new visuals.
- Next video 005: Marvel, bankruptcy to billions, before Avengers: Doomsday (India 17 Dec, worldwide 18 Dec).
- No logos: write the company/hero NAME big on a plain colour background instead. No lookalike heroes, no actor photos.
- Upload schedule (one video every Friday): 4 Dec = GTA 6 (003), 11 Dec = Galwan (004), 18 Dec = Marvel (005).

## 2026-12-01
- Next video 006: Santa Claus asal mein kaun tha (upload 25 Dec). Santa must look like Santa (red suit, white beard): public-domain folk figure, but no copy of Coca-Cola ads, no Rudolph design.
- Add questions: why 25 December, why gifts, kids' letters to Santa, age kids stop believing.
- Language for ALL videos: casual everyday Hindi/Urdu with common English words (south not dakshin/junoob, etc.). Easy script, no hard words. Santa (006) script simplified and re-rendered.
- Next video 007: Koh-i-Noor (history), all claimant countries shown equally.

## 2026-12-02
- Two videos per week now: Tuesday + Friday. Koh-i-Noor (007) goes Tuesday 29 Dec.
- Every video must open on the visual the story is about (e.g. the diamond), even small; many visual changes at start.
- Hook questions must be big and curious, not simple.
- Owner: when GitHub space is needed, Claude can delete old stories/videos itself. Already-made videos stay as they are (no rework of 007).
- Next video 008: "1 January hi naya saal kyun?" for Friday 1 Jan.

## 2026-12-03
- Background music slightly louder throughout every video (music_db -21 -> -18). SFX unchanged.
- Schedule idea (to finalise later): Galwan to a Tuesday, Santa/Christmas to Tuesday 22 Dec, new videos on Fridays.
- Next video 009: "Saal ki sab se lambi raat" (winter solstice science, Facts and Figures).
- (after 009) Owner, again: use modern language with English words, not traditional Hindi/Urdu (e.g. 009 said
  धरती, झुकाव, दशमलव, सुरंग, ईसवी...). Do NOT change video 009; apply from the next video. Added LANGUAGE RULE #1,
  `studio/language.py` word list, and a FAIL in `studio/check.py` for every hard word.
- Owner: video 009 (longest night) uploads Fri 11 Dec. Galwan moves to Tue 8 Dec, Santa to Tue 22 Dec. Open slots: Tue 15, Fri 25 Dec.
- Marvel (005) moves to Tue 15 Dec. New video 010 "Pakistani drame India mein famous kyun?" for Fri 18 Dec.
- Owner: background music must play continuously and be audible (also under the voice) -> duck_db -10 -> -6.
  Again: modern language with English words, easy language.
- Render speed: glow/blur layers are now cached (010's first render hit the 150-min limit; now ~20 min).
- Stock filter for brand/logo words added after a Jurassic Park VHS clip appeared in 010.

## 2026-12-04
- Owner: every story's animation colours/design/layout should match its era and mood (e.g. Chaplin = black & white
  old film). Added story `style` ("silent_film"), intertitle cards, vintage font (Limelight, OFL), reel/coffin/rotary/
  booths elements, cemetery + cornfield backgrounds, ragtime/silent_dark music moods.
- Video 011: Charlie Chaplin's stolen coffin, for Fri 25 Dec. No Chaplin photos and no Tramp lookalike (owner rule + copyright).
- Schedule: New Year video (008) -> Tue 29 Dec, Chaplin (011) -> Fri 1 Jan. Koh-i-Noor assumed Fri 25 Dec (to confirm).
- YouTube feedback on 010 (forwarded by owner): 4 s blank green screen at 4:14 ("trailer" stock clip) and Western
  cafe / elderly Western couple clips during South Asian watch-party and family lines; auto-thumbnail picked one.
  New rules: no chroma clips (auto-skip in stock.py), South Asian visuals for South Asian stories, review stock list.
- Owner: always tell the time and wait for approval before making or re-rendering a video.
- Owner: write scripts so the voice can speak them easily and fluently; English words/sentences in English letters where needed. Voice quality test (current vs better script vs other voices) proposed, waiting for approval.
- Owner decision: no voice test now. Next video uses the improved 'write for the voice' script style with the current voice; if still not natural, then test other voices / open-source TTS.
- Owner: file size is not a problem, quality first; use as many animations as needed; visuals can change within seconds if relevant.
- Owner asked to set up free open-source TTS in GitHub and test it on the Chaplin script vs the current voice. Added tools/voice_test.py + 'Voice test' workflow; needs HF_TOKEN secret (models are gated).
- Voice test done: edge.mp3 + parler.mp3 on release voice-test-011-...; IndicF5 too slow on CPU (cancelled after 3 h).

## 2026-12-07
- Owner picked Parler (fluent, good accent) but wants it deeper/mature/confident. Chaplin (011) re-rendered with the Parler voice; upload pending.
- 011 Parler render hit the 340-min limit on one runner. Added 'Render (Parler voice)' workflow (8 parallel narration jobs + render).
- Owner: Chaplin (011) final with Parler, uploads Fri 1 Jan. Next videos: all on Parler with slightly more bass (+3 dB low shelf). Every video its own colour theme (Chaplin dark, GTA pink).
- Owner picked the Kaala Taj Mahal story (012). Built with Parler voice, new "mughal_moon" look (moonlit blue + gold, gold frame), Mughal paper set (Taj, river, garden, fort, pool, scroll) and raag music (tanpura + santoor + tabla). Owner asked which playlists to make: list saved in docs/VIDEOS.md.
- Owner uploaded 012 as is (4 off-topic stock clips stayed). New rule: after every render do the full QA, especially
  stock clips vs sentence and mood; if anything is wrong, fix and re-render the corrected version straight away
  (standing approval). Added stock relevance gate + region/avoid words + STOCK QA table in the render log.
- 2026-12-08: owner picked Roopkund (013), asked for relevant visuals + animation. Built Himalaya ice set (lake, bones, DNA helix, timeline, skull fracture, pilgrims with parasols, hail/blizzard/fog), himalaya_ice look, frost music (pahadi flute + wind).
- 2026-12-08: first QA under the new rule on 013 found 6 wrong stock picks (revolutionary-war reenactment for WW2, umbrella art installation, typewriter desk for a 2019 scientist, Crete coast on the Southeast Asian line, generic hikers for pilgrims, path without mules). Fixed queries/animations and re-rendered right away (standing approval). Gate now matches compound words; "reenactment" clips blocked.
- 2026-12-22: owner asked for the next curiosity topic from the repo link; picked Mohenjo-daro / Indus script (014). Built indus_clay look, Indus set
  (seals, signs, city, dig, signboard, AI lab) and indus music. Added "Stock preview" workflow so wrong clips are caught before the long render.
- 2026-12-22: 014 script + animation pushed, NOT rendered yet: GitHub Actions refused to start jobs (billing / minutes limit on the private repo). Next step: run "Stock preview", fix clips, then "Render (Parler voice)".
- 2026-12-22: voice samples: owner rejected Kokoro/Piper pronunciation, likes Parler; heard Aman in the public demo and likes it too -> 014 set to Aman (tts_caption).
- 2026-12-22: owner wants Aman usable in his other repos -> added portable `voice-kit/` (parler_voice.py, voice.yml, README).
- 2026-12-24: owner made this repo PUBLIC (free Actions minutes; history scanned, no keys found) and asked for the 014 render. Never commit secrets here.
- 2026-12-24: 014 first render failed QA (late markers/train/arrow/card, one wrong clip, "AI" pronunciation) -> fixed and re-rendered.
- 2026-12-24: 014 corrected render done (release video-014-...-20261224-0722, 4:53, voice Aman); QA of all 52 lines ok; owner to listen to "AI" at 3:29-3:44.
- 2026-12-24: owner (second time): NEVER add sources to the description. Removed from the upload-notes code, rule made permanent.

## 2026-12-28
- Owner: ALL next videos in Aman's voice (now the default + enforced by studio.check from 015).
- Owner: releases must look like the MR Y repo (copy boxes, youtube.md, clean title), without sources and stock lists.
  Render workflows changed. Old releases 001-014: new text is ready in docs/release-text; Claude's session may not edit
  releases, so the owner runs Actions -> "Clean old releases (MR Y style)" once. Videos not re-rendered.
- Topic ideas offered for 015: Tashkent 1966 (Shastri, for Fri 8 Jan), CIA device on Nanda Devi, Swat city under the stadium, Vault B. Waiting for owner's choice.
- Owner (repeated): the "hawa" sound in 014 ("40,000 log" line) and older videos is very annoying and irrelevant. Cause: the engine
  put a whoosh on every picture change, plus crowd noise. Removed whoosh/crowd/cheer/wind from the engine, riser is now a soft tone.
- Owner: animation every second with the words like MR Y, own style + colours per video, each element with its own sound. Added
  "@word" times, `beats`, element sounds, checks and MOTION QA. 014 measured: long lines stood still 5-12 s. 014 not re-rendered (not asked).
- Owner: no subtitles in the video from now on; element sounds slightly quieter so they never cover the narrator; keep the question hook;
  narrator may ask to subscribe mid-video at a good moment and again at the end (button follows the line).

## 2026-12-30
- Owner: start daily life-lesson shorts, one a day at 6 PM PKT, made ahead and scheduled on YouTube; Claude watches views, weak points and
  competitors. Rules in docs/SHORTS_RULES.md. First sample: shorts/001-ek-hi-ghalti (46 s, Aman), waiting for the owner's approval.
- Owner approved sample 001 ("good, theek hai"). Wants rapid, powerful animation with every sentence, lesson stories/motivation on Infinite Uplift,
  and daily upload that works with his PC on or off. Added cloud render + YouTube upload workflow (keys still to be added by the owner).
- Owner: start today, take approval once for the batch, category Education, not made for kids. 001 uploaded and scheduled for 30 Dec 6 PM.
- Owner (most important, permanent): language Hindi for video + title/description, AI use = No, paid promotion = No; every short a unique colour/animation
  style that fits its script, nothing repetitive; detailed characters; do not ask him per video, schedule on your own judgment and keep going; message
  him only in an emergency.
- Owner: full trust, never wait for approval; keep 4 days scheduled, make new ones when 3 are left; language Hindi on every short is a must; no story,
  video or script twice; topics are Claude's choice (trending or own); repo must explain itself to his other Claude account.
- Owner: shorts stay lesson/motivation stories, long videos stay facts/mystery/history; channel description updated by him.
- Owner: shorts go live at 4 PM PKT from now on (permanent); titles with #lifelesson, never #shorts; own channel hashtag #InfiniteUplift; no need to match the long video; after a limit just go on in the next run.
- Owner: solid QA for shorts before every render, like the long videos. Added shorts/qa.py as a gate (machine check + look at every shot + check of the finished file).
