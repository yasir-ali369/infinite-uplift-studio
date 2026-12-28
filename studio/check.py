"""Pre-render check for the owner's engagement + language rules (run before every push):

    python -m studio.check stories/NNN-slug

- every line must bring a NEW visual (animation or stock); characters may repeat, scenes may not
- no stock query used twice, no stage setup reused (background + elements) in the video
- the hook (first scene) must not reuse anything that appears later before the middle
- at least ~40% of lines should be stock footage (both Pexels and Pixabay are used automatically)
Exit code 1 when a rule is broken, so fix the story before pushing."""
import json
import os
import sys

from .language import hard_words


def signature(v):
    """What the viewer actually sees (characters ignored on purpose: they may repeat)."""
    t = v.get("type", "stage")
    if t == "stock":
        return ("stock", v.get("query", "").lower().strip())
    if t == "stage":
        keys = []
        for k in ("board", "screen", "chase", "crowd", "studios", "transfer", "namecard", "book", "sleigh", "items", "gem", "calendar", "globe", "orbit", "sunpath", "dayclock", "openbook", "tv", "tapes", "reel", "coffin", "rotary", "booths", "intertitle", "taj", "bridge", "scroll", "stones", "pool", "ice", "bones", "procession", "timeline", "dna", "skull", "seal", "signs", "signboard", "rosetta", "loco", "rollseal", "signcloud"):
            if v.get(k):
                keys.append(k + ":" + json.dumps(v[k], sort_keys=True)[:160])
        keys += sorted(f for f in v.get("fx", []) if f in ("money", "confetti", "glitch"))
        return ("stage", v.get("bg"), v.get("mood"), tuple(keys))
    if t == "map":
        return ("map", json.dumps(v.get("view")), json.dumps(v.get("to")))
    if t in ("fact", "quote", "title"):
        return (t, json.dumps({k: v.get(k) for k in ("items", "text", "by")}, sort_keys=True))
    return (t, json.dumps(v, sort_keys=True)[:80])


def bg_of(v):
    return v.get("bg") if v.get("type", "stage") == "stage" else None


CAR_BGS = ("city", "neon")  # these backgrounds have moving traffic


def families(v):
    """Look-alike groups the audience notices (owner: the car animation felt repeated)."""
    out = set()
    if v.get("type", "stage") != "stage":
        return out
    b = v.get("bg")
    if b in CAR_BGS or v.get("chase"):
        out.add("cars")
    if b:
        out.add("bg:" + b)
    for f in v.get("fx", []):
        if f in ("money", "confetti", "glitch"):
            out.add("fx:" + f)
    return out


def main(path):
    if os.path.isdir(path):
        path = os.path.join(path, "story.json")
    story = json.load(open(path, encoding="utf-8"))
    problems, warns = [], []
    seen = {}
    bgs = {}
    fam_lines = []
    n = stock = 0
    line_no = 0
    for si, sc in enumerate(story["scenes"]):
        base = {k: v for k, v in sc.items() if k not in ("lines", "chapter", "music", "tension", "tag", "sfx")}
        for li, line in enumerate(sc.get("lines", [])):
            line_no += 1
            v = line.get("visual") or (base if li == 0 else None)
            if v is None:
                problems.append(f"scene {si} line {li + 1}: no new visual (same as previous line)")
                continue
            n += 1
            if v.get("type") == "stock":
                stock += 1
            sig = signature(v)
            if sig in seen:
                problems.append(f"scene {si} line {li + 1}: visual repeats scene {seen[sig][0]} line {seen[sig][1]} -> {sig[:2]}")
            else:
                seen[sig] = (si, li + 1)
            fam_lines.append((si, li + 1, families(v)))
            b = bg_of(v)
            if b:
                bgs.setdefault(b, []).append(line_no)
    # owner's language rule: easy English words instead of bookish Hindi/Urdu
    for si, sc in enumerate(story["scenes"]):
        for li, line in enumerate(sc.get("lines", [])):
            for w, rep in hard_words(line.get("say", "")):
                problems.append(f"scene {si} line {li + 1}: hard word '{w}' -> use English '{rep}' (language rule)")
    # owner 2026-12-28: every new video (015+) is narrated by Aman (Parler)
    num = str(story.get("slug", "")).split("-")[0]
    if num.isdigit() and int(num) >= 15:
        if story.get("voice") != "parler" or not story.get("tts_caption", "Aman").startswith("Aman"):
            problems.append('voice: must be "voice": "parler" with the Aman caption (owner rule)')
        if any(l.get("voice", "parler") != "parler" for sc in story["scenes"] for l in sc.get("lines", [])):
            problems.append("voice: a line uses another voice, all lines must be Aman")
    # hook must open with question(s)
    first = story["scenes"][0].get("lines", [])[:3]
    if not any("?" in l.get("say", "") for l in first):
        problems.append("hook: the first lines must ask the audience a question (Zem TV style)")
    # narrator asks to subscribe near the end (the animated button pops up then and mid-video automatically)
    tail = [l for sc in story["scenes"][-2:] for l in sc.get("lines", [])]
    if not any("सब्सक्राइब" in l.get("say", "") or "subscribe" in l.get("sub", "").lower() for l in tail):
        problems.append("ending: narrator must ask viewers to subscribe (shows the subscribe button)")
    total = max(1, n)
    ratio = stock / total
    if ratio < 0.4:
        problems.append(f"only {stock}/{total} lines ({ratio:.0%}) are stock footage: target 40%+ (mix stock + animation)")
    # same background over and over feels repetitive even with different elements
    for b, ls in bgs.items():
        if len(ls) > max(4, total // 8):
            warns.append(f"background '{b}' used {len(ls)} times: vary it")
    cars = [f"{a}.{b}" for a, b, f in fam_lines if "cars" in f]
    if len(cars) > 2:
        warns.append(f"car/traffic animation appears {len(cars)} times ({', '.join(cars)}): max 2 per video")
    hook = set().union(*[f for a, b, f in fam_lines if a == 0]) if fam_lines else set()
    half = len(fam_lines) // 2
    for a, b, f in fam_lines[:half]:
        if a > 0 and (f & hook):
            problems.append(f"scene {a} line {b}: reuses hook look {sorted(f & hook)} before the middle of the video")
    for w in warns:
        print("WARN ", w)
    for p in problems:
        print("FAIL ", p)
    print(f"lines {total}, stock {stock} ({ratio:.0%}), problems {len(problems)}, warnings {len(warns)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
