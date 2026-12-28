# story.json format

One folder per video: `stories/<slug>/story.json`. Pushing it to `main` renders it on GitHub Actions.

## Top level

| Key | Meaning |
|---|---|
| `slug` | folder/output name |
| `voice` | always `"parler"` for new videos (speaker Aman, the default `tts_caption`); older videos used edge-tts `hi-IN-MadhurNeural` |
| `rate` | speaking speed, default `"+25%"` (1.25x house rule) |
| `music_mood` | default mood for calm scenes: `mystery`, `curious`, `epic`, `sad`, `hope` |
| `music_db` | music level under voice, default `-18` (owner 2026-12-03: a little louder than the old -21) |
| `duck_db` | how much the music dips while the narrator talks, default `-6` (owner: music must stay audible) |
| `youtube` | ENGLISH: `titles` (3 options), `description` (SEO, keywords in first 2 lines), `tags`, `hashtags` |
| `subscribe_at` | mid-video corner popup time as fraction of length (default 0.5 = exact middle) |
| `thumbnail` | `scene` (index) or `visual` (any scene spec), `at` (0-1), `text`, `tag`, `size` |
| `sources` | list of URLs, our own record only, never printed in the description |
| `region` | `south_asia` adds default stock avoid words (Europe, Egypt, church, fireworks...) |
| `stock_avoid` | extra words: a stock clip whose page title/tags contain one is skipped |
| `scenes` | list of scenes (below) |

At 1.25x, ~170-180 spoken words = 1 minute. Keep the video between 4 and 10 minutes.

## Every scene

- `lines`: `[{"say": "<Devanagari for the voice>", "sub": "<Roman Urdu subtitle>", "pause": 0.22,
  "visual": {<any scene spec>}, "text": "BIG POP TEXT", "text_color": "red", "punch": ["zoom","flash","shake","boom"]}]`.
  `visual` replaces the scene picture while that line is spoken (match visuals to the dialogue).
  `"subscribe": true` shows the centre subscribe animation on that line (automatic when the line says "सब्सक्राइब"). Write numbers/years in words in `say` (उन्नीस सौ उनतालीस), digits in `sub`.
- `tag`: yellow paper tag top-left (date/place)
- `chapter`: YouTube chapter title in English (auto timestamps)
- `sfx`: a fitting sound or nothing (no automatic sound; `whoosh`, `wind`, `crowd`, `cheer` are banned)
- `tension`: 0-1 (sets the music mood when `music` is not given)
- `music`: `mystery|curious|tension|action|sad|hope|epic` (situational score, new per video)

## Word-synced animation (owner rule 2026-12-28, needed from video 015)
- Any time value (`at`, `until`, `stamp_at`...) can be `"@word"`: the moment the narrator says that word. Copy the word
  exactly from the line's `say`. The time is estimated from the word's place in the text.
- `beats` on a line changes the picture inside it; times inside a beat's visual count from the start of that beat:
  `"beats": [{"at": "@सीधी", "visual": {...}}, {"at": 0.7, "visual": {"type": "stock", "query": "..."}}]`
  (`"@word"` works inside a beat too; pick a word spoken during that beat).
- Each element that appears plays its own soft sound; `sfx` on a line replaces it for the first picture.

## Scene types

**`map`**: `view` and `to` = `[lon, lat, span_in_degrees]`, `move` = `[start, end]` fraction.
`highlight` = `[{iso, color, at, alpha}]` (ISO3 like `HUN`), `regions` = `[{id | coords, color, at, until, pulse}]` (ids in `studio/maps.py` REGIONS),
`labels` = `[{text, lon, lat, at, size, style}]`, `markers` = `[{name, lon, lat, at, kind: dot|star|burst, color, dx}]`,
`arrows` = `[{from:[lon,lat], to:[lon,lat], at, dur, color, bend, width}]`. All `at` values are fractions (0-1) of the scene.

**`stage`**: `bg` = `mountains|town|battle|field|hall|city|store|exchange|neon|neon_road|office|gamer_room|stage|lot|cinema|xmas_room|palace`, `mood` = `day|dusk|night|battle|grey`, `fx` = `snow|smoke|flash|embers`,
`flag` = `{x, at, colors, w, h}`, `chars` = `[{type, x, y, at, until, action: idle|talk|march|fear, x2, enter: left|right|up, flip, seed}]`.
Character types: `priest, politician, soldier_hu, officer_hu, sich, student, villager_m, villager_f, soviet, diplomat`,
`financier, fisk, president, broker` (1869 New York), `police_us, reporter, shopper_m, shopper_f, worker` (1960s/today).
`crowd` = `{type: [..], n, action, x0, x1, y, height, dx, at, seed}` adds many characters at once.
`board` = `{label, from, to, at, until, x, y, size, prefix, suffix, decimals, color}` animated price/number board
(red when falling, green when rising). `city` has moving traffic; `store` has a SALE banner; `exchange` is the 1869 Gold Room.

**`stock`**: `query`, `kind` = `video|image`, `look` = `sepia|bw|cold|plain`, `pick` (result index), `from` (start second in the clip),
`source: "commons"` (Wikimedia Commons free-licence photo; places/objects only, never real people), `fallback` (a stage scene used if nothing is found).

**`title`**: `text`, `kicker`, `sub`, `bg`, `mood`, `size`, `color`.

**`fact`**: `items` = `[{big, small, color}]` (1-3 items, revealed one by one).

**`quote`**: `text`, `by`.

Colors: `red, blue, yellow, green, teal, grey, white, black, ink, hungary, czech, carpatho, poland, romania, germany, soviet` or `#rrggbb`.


## Game / modern theme additions (video 003)
- Characters: `developer, dev_f, gamer, gamer_f, exec, hacker, fan_m, fan_f`, and `shadow_m, shadow_f`
  (dark silhouettes with a neon rim, for people we must not draw, e.g. a game's own characters).
- Actions: `idle, talk, march, fear, cheer, shock, type`.
- `chase` = `{at, until, car, police, speed, size, y}` sports car chased by police cars with flashing lights.
- `screen` = `{kind: monitor|phone, title, title_color, text ("\n" lines), hacker, x, y, w, size}` typed text card.
- `fx`: `smoke, flash, snow, embers, confetti, money, glitch`.
- Line `energy` = `hype|high|normal|calm|sad|whisper` (narrator speed + pitch follow the situation).
- Line `sfx` = name or list: `pop, ding/notify, cash, coins, glass, siren, engine, screech, type, beep/alarm,
  camera, riser, glitch, thud, click, boom, bell, thunder, ring, stone, chisel, paper, steps, water, train, tick, heart, knock`; dict form `{"name", "at" (0-1 of line or seconds), "gain"}`.
  A line with pop `text` and no sfx gets a pop sound automatically. Scene `sfx` can also be any of these names.
- Music moods: `mystery, curious, tension, action, sad, hope, epic, synth, hype, cool`.


### Film-business elements (stage scenes)
- `studios`: list of paper buildings `{name, color, x, w, h, at, glow, dim, shake, stamp, stamp_at}` (name only, never a logo).
- `transfer`: list of name cards flying `{text, color0, color, from:[x,y], to:[x,y], at, until, w, size}` (e.g. film rights).
- `namecard`: one or a list of big plain-colour name cards `{text, bg, sub, x, y, w, size, at, until, strike, strike_at}`.
- `book`: generic comic book `{title, sub, price, color, x, y, w}` (no real cover art).
- Characters: `hero_a`, `hero_b`, `hero_c` (original caped heroes), `shadow_gold` (silhouette, gold rim), `publisher`,
  `artist`, `lawyer`, `banker`, `producer`, `fixer`, `film_boss`, `tech_ceo`, `capper`.

### Christmas elements (stage scenes)
- `sleigh`: `{at, until, y, size, n, dir, arc}` flying sleigh with plain brown reindeer.
- `items`: one or a list of `{kind: bag|gift|letter|coin, n, from:[x,y], to:[x,y], at, until, size, spread, arc}` objects flying in one by one.
- Characters: `santa`, `santa_tan` (old brown-coat Santa), `bishop` (St Nicholas), `sailor`, `poor_father`, `daughter`,
  `child_m`, `child_f` (use `height` ~260-280), `roman`, `reformer`, `poet`, `colonel`, `postal`, `soldier_union`.

### History elements (Koh-i-Noor)
- `gem`: `{x, y, size, cut: old|new, at, glow, recut, shrink_to, shrink_at}` glowing paper diamond (recut = old shape turns into oval while shrinking).
- `items` kind `diamond` for a small flying diamond.
- Background `palace` (paper Mughal-style hall). Characters: `mughal`, `nadir`, `afghan_king`, `shuja`, `begum`, `sikh_king`,
  `boy_king`, `queen`, `redcoat`, `company_man`, `jeweller` (hats: `turban` with `turban` colour + `jewel`, `kulah`, `tiara`, `shako`).

### Calendar element
- `calendar`: one or a list of `{pages: [[top, big, bottom], ...], at, until, x, y, w, color, stamp, stamp_at}` paper tear-off
  calendar; pages flip one by one between `at` and `until`. Characters: `caesar`, `pope`, `astronomer`, `georgian`, `georgian_f`, `office_worker`.

### Sky / space elements (video 009, longest night)
- Background `space` (stars + milky band). Elements in `studio/sky.py`:
- `globe`: `{x, y, r, season: dec|jun|equinox, sun: left|right, tilt, spin, lines: [equator, cancer, capricorn, arctic, antarctic], night, rays, sun_disc, labels: [{text, x, y, at, size, color}], at}`
  paper Earth with tilted axis (N), day/night line and sun rays (December: north leans away from the sun).
- `orbit`: `{a0, a1, at, until, rx, ry, offset, earth, sun, marks: [{a, text, color, at}], near, near_at}` Earth moving on an
  ellipse around an off-centre sun; axis always points the same way. `near` draws the closest/farthest distance lines.
- `sunpath`: `{arcs: [{kind: summer|equinox|winter, color, label, at}], sun_on, at, until, ground}` sun arcs over the horizon (east left).
- `dayclock`: `{day_h, big, small, left, right, compare_h, x, y, r, at}` 24-hour ring: day (yellow) vs night (navy).
- `openbook`: `{title, w, x, y, at, glow}` an old poetry book lying open (no real page art).

### TV / home-video elements (video 010)
- `tv`: one or a list of `{kind: crt|flat, title, sub, color, x, y, w, at, static, glow}` paper TV showing a title card (no real footage).
- `tapes`: `{labels: [...], x, y, w, at, until}` VHS cassettes with handwritten labels sliding in one by one.
- Characters: `viewer_m`, `viewer_f`, `aunty`, `uncle`, `youth_m`, `youth_f` (everyday South Asian viewers).

### Era styles + old-film elements (video 011)
- Top-level `"style": "silent_film"`: black & white old-film look on every frame and the thumbnail (subtitles stay clean).
- `intertitle`: `{text, sub, at, size}` silent-film card (black, double white border, Limelight font). Use as a stage key.
- `reel` `{x, y, r, spin, at}`, `coffin` `{x, y, w, lift, lift_at, dirt, open, at}`, `rotary` `{x, y, w, ring, label, at}`,
  `booths` `{n, w, y, catch, catch_at, at}`. Backgrounds `cemetery`, `cornfield`. fx `rain`.
- Characters: `police_eu`, `widow`, `mechanic`, `mechanic_b` (generic, no real-person likeness).
- Music moods `ragtime` (stride piano, playful) and `silent_dark` (minor, piano + drone).

### Mughal moonlight elements (video 012, `studio/mughal.py`)
- Top-level `"style": "mughal_moon"`: moonlit split tone (blue shadows, gold highlights), soft vignette, thin gold frame.
- Backgrounds `yamuna` (moonlit river, shimmer), `garden` (Mughal charbagh: channel, cypress, red wall), `fort` (red sandstone fort, arched window with a small Taj across the river, marble jali).
- `taj`: one or a list of `{x, y, w, tone: white|black|ghost, at, until (build from bottom with scaffold), reflect: true|"dark", glow}`.
- `bridge` `{x0, x1, y, at, until, tone, arches}`, `scroll` `{title, lines, x, y, w, size, at, until}`,
  `stones` `{x, y, w, at, turn_at, label}` (dark stones turn white), `pool` `{x, y, w, fountains, reflect: "dark", taj_w}`.
- fx `petals`, `gold_dust`. Characters `mughal_old`, `prince`, `traveller`, `mason`, `architect`, `archaeologist`, `guide`.
- Music moods `raag` (tanpura + santoor + tabla), `raag_calm`, `raag_dark` (Bhairavi-like scale), `raag_epic`.

### Himalaya ice elements (video 013, `studio/himalaya.py`)
- `"style": "himalaya_ice"`: cold blue split tone, a bit less colour, frosted corners.
- Backgrounds `himalaya` (snow peaks; day|dusk|night|storm), `roopkund` (wide view of a small lake in a rock bowl),
  `lakeshore` (close view from the shore; ice band `ice {"band": [0.52, 0.74]}`).
- `bones` (one or list) `{x, y, w, n, at, seed, glow}`, `ice {at, until, band}`, `dna {x, y, h, at, groups, step}`,
  `timeline {from, to, points:[{year,label,color}], gap}`, `skull {x, y, w, at, crack_at, label}`,
  `procession {n, parasols, x0, y0, x1, y1}`. fx `hail`, `blizzard`, `fog`.
- Characters `ranger`, `scientist`, `scientist_f`, `pilgrim`, `raja`, `trekker`. Music `frost`, `frost_dark`, `frost_tension`.

### Indus clay + AI elements (video 014, `studio/indus.py`)
- `"style": "indus_clay"`: terracotta warmth, baked-clay dark edges with small cracks.
- Backgrounds `mohenjo` (brick ruins + mound), `indus_city` (living city street), `greatbath`, `dig` (trench with soil layers),
  `clay_desk` (lamp-lit table for close-ups), `ai_lab` (teal grid room; mood `dusk` = red warning look).
- `seal` (one or list) `{x, y, w, at, signs, tone: stone|clay|scan, scan, glow}`, `signs` (one or list) `{names, x, y, size, gap, at, step, color, q, rtl, box}`
  (names: fish jar man three two wheel comb arrow diamond leaf trident bearer hill crab gate), `signboard {y, w, step}`,
  `rosetta {x, y, w, labels}`, `loco {at, until, y}` (steam train on bricks), `rollseal {at, until}`, `signcloud {n}`. fx `dust`.
- Characters `indus_m`, `indus_f`, `indus_trader`, `akkadian`, `coder`, `professor`. Music `indus`, `indus_dark`, `indus_ai`.
- Pop `text` sits near y 0.2: keep seals/signboards below y 0.3 on lines that have pop text.

### Check stock clips BEFORE the long render
Actions -> "Stock preview" (story folder): picks the same clips as the render in ~2 min and prints a contact sheet (base64) in the log.
Look at every clip, fix the queries, then start "Render (Parler voice)".

### Two traps found in the 014 QA (check every story for them)
- A scene's own picture is timed over the WHOLE scene. In a multi-line scene, `at` values above ~0.1 on that picture never show.
  Give line 1 its own `visual` copy (see the META loop in `tools/build014.py`).
- Parler reads Latin "AI" as "aai" and "BC" unclearly: write ए आई, बी सी, पियर रिव्यू in `say` (subtitles stay "AI", "BC").
