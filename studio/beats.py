"""Owner rules 2026-12-28 (permanent): animation moves with the narration, and every element has its own soft sound.

- "@word" as any time value (`at`, `until`, `strike_at`...) = the moment the narrator says that word of the line's `say`.
- line["beats"] = [{"at": 0.45 | "@word", "visual": {...}}, ...]: the picture changes INSIDE the line.
- element_sounds(): the sound that belongs to what appears on screen (paper, stone, train...), never an air sound.
- Motion: finds pictures that stand still (printed as MOTION QA after the render)."""
import cv2
import numpy as np

BANNED_SFX = ("whoosh", "crowd", "cheer", "wind")   # air / hiss sounds the owner finds annoying


def word_pos(say, word):
    """Where in the line (0-1) the word is spoken, estimated from its place in the text."""
    i = say.find(word)
    return None if i < 0 else i / max(1, len(say))


def resolve(v, find):
    """Copy of a visual with every "@word" replaced by a 0-1 time."""
    if isinstance(v, dict):
        return {k: resolve(x, find) for k, x in v.items()}
    if isinstance(v, list):
        return [resolve(x, find) for x in v]
    if isinstance(v, str) and v.startswith("@") and len(v) > 1:
        return find(v[1:])
    return v


def make_finder(spoken, w0, w1):
    """spoken = [(say, voice start, voice length)]; returned times are fractions of the window w0..w1."""
    def find(word):
        for say, st, d in spoken:
            p = word_pos(say, word)
            if p is not None:
                return round(min(0.97, max(0.0, (st + p * d - w0) / max(1e-6, w1 - w0))), 4)
        raise ValueError(f'"@{word}" is not in the narration: {spoken[0][0][:60]}')
    return find


def resolve_line(line, spoken, w0, w1):
    """All "@word" times of one line; words inside a beat are timed from the start of that beat."""
    find = make_finder([spoken], w0, w1)
    bts = sorted((dict(b, at=resolve(b["at"], find)) for b in line.get("beats", [])), key=lambda b: b["at"])
    ends = [b["at"] for b in bts] + [1.0]
    at = lambda f: w0 + f * (w1 - w0)
    if line.get("visual"):
        line["visual"] = resolve(line["visual"], make_finder([spoken], w0, at(ends[0])))
    for i, b in enumerate(bts):
        b["visual"] = resolve(b["visual"], make_finder([spoken], at(b["at"]), at(ends[i + 1])))
    if bts:
        line["beats"] = bts
    if line.get("sfx"):
        line["sfx"] = resolve(line["sfx"], find)


def parts(line, w0, w1):
    """[(start, end, visual or None)] for a line: its visual, then its beats."""
    out = [[w0, w1, line.get("visual")]]
    for b in sorted(line.get("beats", []), key=lambda b: b["at"]):
        s = w0 + b["at"] * (w1 - w0)
        out[-1][1] = s
        out.append([s, w1, b["visual"]])
    return out


# what appears -> its own sound
ELEMENT_SOUND = {
    "seal": "stone", "signs": "chisel", "signboard": "stone", "rosetta": "stone", "stones": "stone", "bones": "stone",
    "skull": "stone", "taj": "stone", "bridge": "stone", "coffin": "thud", "rollseal": "stone", "signcloud": "chisel",
    "scroll": "paper", "openbook": "paper", "book": "paper", "calendar": "paper", "intertitle": "paper",
    "namecard": "paper", "items": "pop", "gem": "ding", "timeline": "tick", "board": "tick", "dayclock": "tick",
    "rotary": "ring", "booths": "ring", "tv": "click", "tapes": "click", "reel": "click", "screen": "type",
    "loco": "train", "procession": "steps", "pool": "water", "chars": "steps", "flag": "paper", "dna": "ding",
    "markers": "pop", "arrows": "tick", "sunpath": "ding", "globe": "ding", "orbit": "ding", "ice": "chisel",
}


def element_sounds(visual, most=4):
    """[(time 0-1, sound)] for the things that appear in a visual."""
    out = []
    for key, name in ELEMENT_SOUND.items():
        got = (visual or {}).get(key)
        if not got:
            continue
        for e in (got if isinstance(got, list) else [got]):
            if not isinstance(e, dict):
                continue
            if key == "chars" and e.get("action") != "march" and not e.get("enter"):
                continue          # people who only stand and talk make no footsteps
            at = e.get("at", 0.0)
            if isinstance(at, (int, float)) and all(abs(at - a) > 0.06 for a, _ in out):
                out.append((at, name))
    return sorted(out)[:most]


def timed_events(visual):
    """Different moments (0-1 or "@word") at which something happens in a visual."""
    ev = set()

    def walk(x):
        if isinstance(x, dict):
            for k, y in x.items():
                if (k == "at" or k.endswith("_at")) and (isinstance(y, str) or y > 0.05):
                    ev.add(y)
                else:
                    walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
    walk(visual or {})
    return ev


class Motion:
    """Compares every second of a picture with the second before it (before camera move and overlays)."""
    STILL = 0.35    # mean grey-level change (0-255) in one second below which nothing really moved

    def __init__(self, fps):
        self.fps, self.key, self.old, self.n, self.still = fps, None, None, 0, []

    def add(self, key, img, sec, label):
        if key != self.key:
            self.key, self.old, self.n = key, None, 0
        if self.n % self.fps == 0:
            small = cv2.resize(img, (240, 135), interpolation=cv2.INTER_AREA).astype(np.int16)
            if self.old is not None:
                m = float(np.abs(small - self.old).mean())
                if m < self.STILL:
                    self.still.append((sec, m, label))
            self.old = small
        self.n += 1

    def report(self):
        print("===== MOTION QA (seconds where the picture stands still) =====", flush=True)
        for sec, m, label in self.still:
            print(f"  STILL {int(sec) // 60}:{int(sec) % 60:02d}  change {m:.2f}  {label[:70]}", flush=True)
        print(f"  total still seconds: {len(self.still)}", flush=True)
        print("===== END MOTION QA =====", flush=True)
