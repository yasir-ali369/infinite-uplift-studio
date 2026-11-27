# story.json format

One folder per video: `stories/<slug>/story.json`. Pushing it to `main` renders it on GitHub Actions.

## Top level

| Key | Meaning |
|---|---|
| `slug` | folder/output name |
| `voice` | edge-tts voice, default `hi-IN-MadhurNeural` (also `hi-IN-SwaraNeural`, `ur-PK-AsadNeural`, `ur-PK-UzmaNeural`) |
| `rate` | speaking speed, default `"+25%"` (1.25x house rule) |
| `music_mood` | default mood for calm scenes: `mystery`, `curious`, `epic`, `sad`, `hope` |
| `music_db` | music level under voice, default `-21` |
| `youtube` | ENGLISH: `titles` (3 options), `description` (SEO, keywords in first 2 lines), `tags`, `hashtags` |
| `subscribe_at` | mid-video corner popup time as fraction of length (default 0.5 = exact middle) |
| `thumbnail` | `scene` (index) or `visual` (any scene spec), `at` (0-1), `text`, `tag`, `size` |
| `sources` | list of URLs, printed in upload notes |
| `scenes` | list of scenes (below) |

At 1.25x, ~170-180 spoken words = 1 minute. Keep the video between 4 and 10 minutes.

## Every scene

- `lines`: `[{"say": "<Devanagari for the voice>", "sub": "<Roman Urdu subtitle>", "pause": 0.22,
  "visual": {<any scene spec>}, "text": "BIG POP TEXT", "text_color": "red", "punch": ["zoom","flash","shake","boom"]}]`.
  `visual` replaces the scene picture while that line is spoken (match visuals to the dialogue).
  `"subscribe": true` shows the centre subscribe animation on that line (automatic when the line says "सब्सक्राइब"). Write numbers/years in words in `say` (उन्नीस सौ उनतालीस), digits in `sub`.
- `tag`: yellow paper tag top-left (date/place)
- `chapter`: YouTube chapter title in English (auto timestamps)
- `sfx`: `whoosh` (default between scenes), `boom`, or `none`
- `tension`: 0-1 (sets the music mood when `music` is not given)
- `music`: `mystery|curious|tension|action|sad|hope|epic` (situational score, new per video)

## Scene types

**`map`**: `view` and `to` = `[lon, lat, span_in_degrees]`, `move` = `[start, end]` fraction.
`highlight` = `[{iso, color, at, alpha}]` (ISO3 like `HUN`), `regions` = `[{id | coords, color, at, until, pulse}]` (ids in `studio/maps.py` REGIONS),
`labels` = `[{text, lon, lat, at, size, style}]`, `markers` = `[{name, lon, lat, at, kind: dot|star|burst, color, dx}]`,
`arrows` = `[{from:[lon,lat], to:[lon,lat], at, dur, color, bend, width}]`. All `at` values are fractions (0-1) of the scene.

**`stage`**: `bg` = `mountains|town|battle|field|hall|city|store|exchange`, `mood` = `day|dusk|night|battle|grey`, `fx` = `snow|smoke|flash|embers`,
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
