# Channel rules (from the owner, always follow)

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
- Very strong, Zem TV style: open on the most shocking fact, then fire 2-4 **questions**
  the video will answer ("Kaise? Kisne? Kyun?").
- Fast cuts: every hook line gets its own `visual`, big pop `text` and `punch` effects
  (zoom / flash / shake / boom). No slow intro, no "assalam o alaikum doston" before the hook.

## Visuals
- Visuals must match what the line is saying. Use per-line `visual` overrides generously.
- Mix animation (paper maps, characters, scenes) with realistic stock footage wherever the
  dialogue needs something real (places, objects, weather, crowds, old film look).
- Stock sources: Pexels, Pixabay, Wikimedia Commons (public domain / CC0 / CC BY only).
- Never use real photos of real people; show people as paper characters.
- 1080p (1920x1080), 24 fps.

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
