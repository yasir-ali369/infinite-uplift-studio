# Infinite Uplift Studio

Tareekhi kahaniyon ki 8-10 minute ki animated videos (Hindi/Urdu voice, paper-cut animation, maps, free stock footage) poori tarah free mein GitHub par banane ka tool.

## Repo ka naqsha

| Kya | Kahan |
|---|---|
| Har video ki script + visuals | `stories/NNN-naam/story.json` |
| Saari videos ki list | [`docs/VIDEOS.md`](docs/VIDEOS.md) |
| Channel ke rules (owner ki har hidayat) | [`docs/CHANNEL_RULES.md`](docs/CHANNEL_RULES.md) |
| Hidayat ka record (tareekh ke saath) | [`docs/INSTRUCTIONS_LOG.md`](docs/INSTRUCTIONS_LOG.md) |
| story.json kaise likhte hain | [`docs/STORY_FORMAT.md`](docs/STORY_FORMAT.md) |
| Render se pehle QA check | `python -m studio.check stories/NNN-naam` (GitHub par bhi khud chalta hai) |

## Video kaise banti hai

1. Claude se chat mein topic batayein. Claude research karke `stories/<naam>/story.json` likhega aur yahan push karega.
2. Push hote hi **Actions** tab mein "Render video" khud chal jata hai (takreeban 20-40 minute).
3. Video tayyar hote hi repo ke **Releases** (videos) page par aa jati hai: https://github.com/yasir-ali369/infinite-uplift-studio/releases
   Har video ke saath milega:
   - `<naam>.mp4` - final video (1920x1080)
   - `thumbnail.jpg` - YouTube thumbnail (1280x720)
   - `subtitles.srt` - YouTube par upload karne ke liye subtitles
   - `upload.txt` - titles, SEO description (chapters ke saath), tags aur settings
4. Sirf naye 20 videos rakhe jate hain; is se zyada hon to sab se purani video pehle delete hoti hai.

Kisi purani story ko dobara render karna ho: **Actions → Render video → Run workflow** aur story ka folder naam likh dein (jaise `ek-din-ka-mulk`).

## Ek dafa ka setup

Repo **Settings → Secrets and variables → Actions → New repository secret**:

| Naam | Kahan se |
|---|---|
| `PEXELS_API_KEY` | https://www.pexels.com/api/ |
| `PIXABAY_API_KEY` | https://pixabay.com/api/docs/ (login ke baad "key" wali line mein) |

Keys na hon to bhi video banegi, bas stock footage ki jagah paper animation aa jayegi.

## Sab free kaise hai

| Hissa | Source |
|---|---|
| Awaaz | Microsoft neural voices (`edge-tts`), default `hi-IN-MadhurNeural` |
| Animation, maps, characters | Isi repo ka code, khud banta hai |
| Map data | Natural Earth (public domain) |
| Stock video/photo | Pexels, Pixabay (credits `upload.txt` mein) |
| Music | Code se bana original music. Apni pasand ka chahiye to YouTube Audio Library se mp3 download karke `assets/music/` mein daal dein, tool khud use karega |
| Fonts | Anton, Poppins (Google Fonts, OFL license) |

Note: `edge-tts` Microsoft ki free service ka unofficial istemal hai. Kabhi band hui to voice badalni padegi.

## Apne computer par chalana (optional)

```
pip install -r requirements.txt     # ffmpeg bhi install hona chahiye
python -m studio.render stories/ek-din-ka-mulk
STUDIO_SCALE=0.5 python -m studio.render stories/ek-din-ka-mulk   # jaldi preview
```

Story likhne ka format: `docs/STORY_FORMAT.md`. Channel ke rules: `docs/CHANNEL_RULES.md`. Claude ke liye hidayat: `CLAUDE.md`.
