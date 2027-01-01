"""Quality gate for shorts. Any FAIL stops the render / the upload.
python shorts/qa.py pre  film002 002-slug            before rendering (script, voice, timing, every shot, captions, sound, publish.json, eyes.txt)
python shorts/qa.py post film002 002-slug video.mp4  the finished file
python shorts/qa.py sheet film002 002-slug out       pictures of every shot at 3 moments, to LOOK at; then write NNN-slug/eyes.txt"""
import difflib, glob, hashlib, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
MODE, FILM, SLUG, *REST_ = sys.argv[1:]; sys.argv = ["render.py", FILM, SLUG]; D = f"{HERE}/{SLUG}"
fails, warns = [], []
def ok(c, msg, hard=True): (None if c else (fails if hard else warns).append(msg))
def load(p, d=None): return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else d
def film_id(): return hashlib.sha256(b"".join(open(f"{HERE}/{f}", "rb").read() for f in (FILM + ".py", "people.py", "draw.py")) + open(f"{D}/timeline.json", "rb").read()).hexdigest()[:12]
def loud(p):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[-1]
    return float(re.search(r"I:\s+(-?[\d.]+)", o)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", o)[1])
def script():
    from studio.language import hard_words
    s = load(f"{D}/short.json"); L = s["lines"]; tk = s.get("takes", {}); ok(9 <= len(L) <= 14, f"script: {len(L)} lines (9-14)")
    old = [(os.path.basename(os.path.dirname(p)), l["say"]) for p in glob.glob(f"{HERE}/0*/short.json") + glob.glob(f"{HERE}/[1-9]*/short.json") if os.path.basename(os.path.dirname(p)) < SLUG for l in load(p)["lines"][:-1]]
    for i, l in enumerate(L, 1):
        h = hard_words(l["say"]); ok(not h, f"script line {i}: hard words {h}")
        if i < len(L):
            for w, o in old: ok(difflib.SequenceMatcher(None, l["say"], o).ratio() < .72, f"script line {i} repeats {w}: {o}")
        b = f"{D}/voice/{i:02d}_s{tk.get(str(i), 7)}"; j = load(b + ".json"); ok(os.path.exists(b + ".flac") and bool(j and j["heard"]), f"voice line {i}: take missing or empty")
        if j and j["heard"]:
            n = len(re.sub(r"\W", "", l["say"])); m = len(re.sub(r"\W", "", "".join(w[0] for w in j["heard"]))); d = j["heard"][-1][2] - j["heard"][0][1]
            ok(.55 < m / n < 1.6, f"voice line {i}: words lost or added ({n} letters written, {m} heard)"); ok(4 < n / max(d, .1) < 26, f"voice line {i}: odd speed {n / max(d, .1):.0f} letters/s")
def publish():
    p = load(f"{D}/publish.json"); ok(p, "publish.json missing")
    if not p: return
    t, d = p["title"], p["description"]; tags = re.findall(r"#\w+", d)
    ok(len(t) <= 70, f"title too long for phones: {len(t)}"); ok("#" in t and "#shorts" not in t.lower(), "title needs one fitting hashtag, never #shorts"); ok("#InfiniteUplift" in tags, "description: #InfiniteUplift missing"); ok(3 <= len(tags) <= 5, f"description: {len(tags)} hashtags (3-5)")
    ok("?" in d, "description: no question for the comments"); ok("http" not in d, "description: link found"); ok(p["channel"] == "Infinite Uplift", "wrong channel"); ok((p.get("publish_pkt") or "").endswith("16:00") or SLUG < "002", f"publish time must be 16:00 PKT: {p.get('publish_pkt')}")
    for o in glob.glob(f"{HERE}/*/publish.json"):
        q = load(o); ok(o.startswith(D + "/") or q["title"] != t, f"title already used in {o}"); ok(o.startswith(D + "/") or not p.get("publish_pkt") or q.get("publish_pkt") != p["publish_pkt"], f"date already taken by {o}")
def pictures():
    import numpy as np, cv2, draw
    from render import F, ST, TL, frame, E
    boxes = []; orig = draw.text
    def rec(c, s, x, y, size, h="#fff", a=1.0, f="t", align=.5, stroke=0, sh="#000", rot=0, sc=1.0, shadow=True):
        import skia; w = skia.Font(draw.tf(f), size).measureText(s)
        if a > .8 and sc < 1.08: c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc); r = c.getTotalMatrix().mapRect(skia.Rect.MakeLTRB(-w * align - 8, -size * .87, w * (1 - align) + 8, size * .02)); c.restore(); boxes.append((s, r.fLeft, r.fTop, r.fRight, r.fBottom))
        return orig(c, s, x, y, size, h, a, f, align, stroke, sh, rot, sc, shadow)
    draw.text = rec; tot = TL["total"]; ok(32 <= tot <= 58, f"length {tot:.1f}s (32-58)"); n = len(ST) - 1; ok(n >= (18 if SLUG >= "002" else 10), f"only {n} shots: not rapid enough"); hist = np.zeros(512)
    for k in range(n):
        name = F.SCENES[k][1].__name__; a, b = ST[k], ST[k + 1]; d = b - a; last = k == n - 1
        ok(d > .75, f"shot {k + 1} {name}: only {d:.2f}s"); ok(d < (7 if last else 3.0) or SLUG < "002", f"shot {k + 1} {name}: {d:.2f}s is too long")
        if d <= 0: continue
        try: frame(float(b - .003), 0)          # the very last moment of a shot (an index that runs over crashes only there)
        except Exception as e: ok(False, f"shot {k + 1} {name} crashes at its last frame: {e!r}"); continue
        ts = np.arange(a + .02, b - .02, .2); prev = None; still = 0; seen = set()
        for t in ts:
            boxes.clear()
            try: im = frame(float(t), 0)
            except Exception as e: ok(False, f"shot {k + 1} {name} at {t:.2f}s crashes: {e!r}"); break
            g = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32); lum = float(g.mean()); 
            if t > a + .1: ok(lum > 9, f"shot {k + 1} {name} at {t:.1f}s: almost black ({lum:.0f})"); ok(lum < 238, f"shot {k + 1} {name} at {t:.1f}s: almost white")
            ok(g.std() > 7, f"shot {k + 1} {name} at {t:.1f}s: empty picture")
            if prev is not None: still = still + .2 if np.abs(g - prev).mean() < .22 else 0; ok(still < .55, f"shot {k + 1} {name}: nothing moves around {t:.1f}s")
            prev = g; q = (g[::8, ::8] // 32).astype(int).reshape(-1, 3); np.add.at(hist, q[:, 0] * 64 + q[:, 1] * 8 + q[:, 2], 1)
            for i, (s, l, tp, r, bt) in enumerate(boxes):
                if (s, "e") not in seen and (l < 14 or r > 1066): seen.add((s, "e")); ok(False, f"shot {k + 1} {name}: caption '{s}' is cut at the side ({l:.0f}..{r:.0f})")
                if (s, "b") not in seen and bt > 1530: seen.add((s, "b")); ok(False, f"shot {k + 1} {name}: caption '{s}' sits under YouTube's title area (bottom {bt:.0f}, limit 1530)")
                if (s, "t") not in seen and tp < 110: seen.add((s, "t")); ok(False, f"shot {k + 1} {name}: caption '{s}' is too high ({tp:.0f})")
                for s2, l2, t2, r2, b2 in boxes[i + 1:]:
                    iw, ih = min(r, r2) - max(l, l2), min(bt, b2) - max(tp, t2)
                    if iw > 0 and ih > 0 and iw * ih > .06 * min((r - l) * (bt - tp), (r2 - l2) * (b2 - t2)) and (s, s2) not in seen: seen.add((s, s2)); ok(False, f"shot {k + 1} {name}: captions '{s}' and '{s2}' overlap")
    f0 = frame(0.0, 0).mean(); ok(f0 > 22, f"first picture too dark ({f0:.0f})"); draw.text = orig; hist /= np.linalg.norm(hist); json.dump([round(float(x), 4) for x in hist], open(f"{D}/look.json", "w"))
    for p in sorted(glob.glob(f"{HERE}/*/look.json")):
        if not p.startswith(D + "/"): c = float(np.dot(hist, load(p))); print(f"   colours vs {os.path.basename(os.path.dirname(p))}: {c:.2f} alike"); ok(c < .93, f"colours too much like {p} ({c:.2f})")
    return n
def eyes(n):
    p = f"{D}/eyes.txt"; ok(os.path.exists(p), "eyes.txt missing: look at the picture sheet and write one line per shot")
    if os.path.exists(p):
        q = open(p, encoding="utf-8").read().strip().splitlines(); ok(q[0].strip() == film_id(), f"the film changed after it was looked at: look again (id {film_id()})"); ok(len(q) - 1 >= n, f"eyes.txt: {len(q) - 1} of {n} shots looked at"); ok(not any("FIX" in x for x in q), "eyes.txt still has FIX")
def sound(p, lv=True):
    i, pk = loud(p); print(f"   loudness {i} LUFS, peak {pk}"); ok(abs(i + 14) < 1.2, f"loudness {i} (want -14)"); ok(pk <= -.8, f"peak {pk}: may crackle"); v = load(f"{D}/levels.json")
    if lv: ok(v, "levels.json missing: run mixNNN.py again")
    if v: ok(v["voice"] - v["music"] > 8, f"music too loud under the voice ({v['voice'] - v['music']:.1f} dB below, want 8+)"); ok(v["voice"] - v["fx"] > 8, "sounds too loud under the voice"); ok(v["music"] > v["voice"] - 19, "music too quiet to feel", False)
if MODE == "sheet":
    import cv2, numpy as np
    from render import F, ST, frame
    n = len(ST) - 1; out = REST_[0]; k = 0
    for a in range(0, n, 6):
        rows = [np.hstack([cv2.resize(frame(ST[j] + (ST[j + 1] - ST[j]) * q), (324, 576), interpolation=cv2.INTER_AREA) for j in range(a, min(n, a + 6))]) for q in (.15, .55, .92)]; cv2.imwrite(f"{out}_{k}.jpg", np.vstack(rows)[..., ::-1]); k += 1
    print("eyes id", film_id(), "shots", [F.SCENES[j][1].__name__ for j in range(n)]); sys.exit()
if MODE == "pre": script(); publish(); n = pictures(); eyes(n); sound(f"{D}/mix.wav")
else:
    v = REST_[0]; TL = load(f"{D}/timeline.json"); j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", v], capture_output=True, text=True).stdout); V = next(s for s in j["streams"] if s["codec_type"] == "video"); A = [s for s in j["streams"] if s["codec_type"] == "audio"]
    ok((V["width"], V["height"]) == (1080, 1920), "not 1080x1920"); ok(A, "no sound track"); ok(abs(float(j["format"]["duration"]) - TL["total"]) < .4, "length differs from the plan"); ok(int(j["format"]["bit_rate"]) > 6e6, "picture quality too low")
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-vf", "blackdetect=d=0.3:pix_th=0.05", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr; ok("black_start" not in o, "black gap in the video"); o = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-af", "silencedetect=n=-45dB:d=0.9", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr; ok("silence_start" not in o, "silent gap in the sound"); sound(v, False)
print("\n".join(["WARN " + w for w in warns] + ["FAIL " + f for f in fails])); print(f"QA {MODE}: {'FAIL' if fails else 'PASS'} ({len(fails)} problems)"); sys.exit(bool(fails))
