"""Old-era elements (video 011, Chaplin). Stage keys:
  bg "cemetery" | "cornfield"                     night outdoor backgrounds (moon + stars work)
  intertitle {text, sub, at, size}                silent-film title card: black, double white border, vintage font
  reel       {x, y, r, at, spin}                  two spinning film reels with a film strip (projector feel)
  coffin     {x, y, w, at, open, lift, dirt}      plain wooden coffin; `lift` raises it, `dirt` adds a soil mound
  rotary     {x, y, w, at, ring}                  old rotary telephone, shakes and shows "RING" lines when ringing
  booths     {n, at, catch, catch_at, y}          a row of street phone booths; `catch` = index that gets a police light
"""
import math
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .common import H, W, alpha_blit, ease_out, font, pil_to_rgba, px, text_sprite


# ---------------- backgrounds ----------------
def _layer(width, draw_fn, seed):
    img = Image.new("RGBA", (width, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    draw_fn(d, width, np.random.default_rng(seed))
    return np.array(img)


def cemetery_layers(mood):
    def hills(d, w, rng):
        pts = [(x, H * 0.62 - math.sin(x / w * 6.0) * H * 0.03 - rng.uniform(0, H * 0.01)) for x in range(0, w + 40, 40)]
        d.polygon(pts + [(w, H), (0, H)], fill=(52, 60, 58, 255))

    def stones(d, w, rng):
        d.rectangle([0, H * 0.78, w, H], fill=(40, 46, 42, 255))
        x = px(30)
        while x < w:
            kind = rng.integers(0, 3)
            sw, sh = rng.uniform(px(50), px(90)), rng.uniform(px(80), px(150))
            base = H * 0.8 + rng.uniform(0, px(30))
            col = (int(rng.uniform(120, 160)),) * 3 + (255,)
            if kind == 0:   # rounded headstone
                d.rounded_rectangle([x, base - sh, x + sw, base], radius=int(sw / 2), fill=col, outline=(30, 30, 30, 255), width=px(3))
            elif kind == 1:  # cross
                d.rectangle([x + sw * 0.4, base - sh * 1.2, x + sw * 0.6, base], fill=col)
                d.rectangle([x + sw * 0.1, base - sh * 0.95, x + sw * 0.9, base - sh * 0.8], fill=col)
            else:  # flat block
                d.rectangle([x, base - sh * 0.6, x + sw * 1.2, base], fill=col, outline=(30, 30, 30, 255), width=px(3))
            if rng.random() < 0.18:   # bare tree
                tx = x + sw + px(40)
                d.line([(tx, base), (tx, base - px(330))], fill=(24, 26, 24, 255), width=px(14))
                for k in range(5):
                    yy = base - px(150) - k * px(35)
                    dx = rng.uniform(px(60), px(130)) * (1 if k % 2 else -1)
                    d.line([(tx, yy), (tx + dx, yy - px(60))], fill=(24, 26, 24, 255), width=px(7))
            x += sw + rng.uniform(px(60), px(160))

    return [(_layer(int(W * 1.5), hills, 1), 0.2), (_layer(int(W * 1.5), stones, 2), 0.6)]


def cornfield_layers(mood):
    def far(d, w, rng):
        d.rectangle([0, H * 0.6, w, H], fill=(70, 66, 40, 255))
        for x in range(0, w, px(14)):
            hgt = rng.uniform(px(40), px(80))
            d.line([(x, H * 0.62), (x + rng.uniform(-6, 6), H * 0.62 - hgt)], fill=(90, 96, 52, 255), width=px(5))

    def near(d, w, rng):
        d.rectangle([0, H * 0.82, w, H], fill=(60, 48, 30, 255))
        x = 0
        while x < w:
            hgt = rng.uniform(px(220), px(380))
            base = H * 0.86 + rng.uniform(0, px(30))
            d.line([(x, base), (x + rng.uniform(-10, 10), base - hgt)], fill=(110, 120, 60, 255), width=px(9))
            for k in range(4):   # leaves
                yy = base - hgt * (0.3 + k * 0.17)
                dx = px(70) * (1 if k % 2 else -1)
                d.line([(x, yy), (x + dx, yy + px(30))], fill=(120, 136, 66, 255), width=px(7))
            if rng.random() < 0.5:
                d.ellipse([x - px(10), base - hgt * 0.7, x + px(12), base - hgt * 0.5], fill=(214, 190, 100, 255))
            x += rng.uniform(px(50), px(90))

    return [(_layer(int(W * 1.5), far, 3), 0.25), (_layer(int(W * 1.5), near, 4), 0.7)]


# ---------------- elements ----------------
@lru_cache(maxsize=32)
def _intertitle(text, sub, size):
    img = Image.new("RGB", (W, H), (12, 12, 12))
    d = ImageDraw.Draw(img)
    m = px(70)
    d.rectangle([m, m, W - m, H - m], outline=(230, 230, 230), width=px(6))
    d.rectangle([m + px(18), m + px(18), W - m - px(18), H - m - px(18)], outline=(200, 200, 200), width=px(2))
    for cx, cy in ((m, m), (W - m, m), (m, H - m), (W - m, H - m)):     # corner ornaments
        d.ellipse([cx - px(22), cy - px(22), cx + px(22), cy + px(22)], fill=(12, 12, 12), outline=(230, 230, 230), width=px(4))
        d.ellipse([cx - px(8), cy - px(8), cx + px(8), cy + px(8)], fill=(230, 230, 230))
    f = font("vintage", px(size))
    lines = text.split("\n")
    hs = [d.textbbox((0, 0), ln, font=f) for ln in lines]
    total = sum(b[3] - b[1] for b in hs) + px(24) * (len(lines) - 1)
    y = H / 2 - total / 2 - (px(40) if sub else 0)
    for ln, b in zip(lines, hs):
        tw = b[2] - b[0]
        while tw > W - 2 * m - px(80) and f.size > px(30):
            f = font("vintage", f.size - px(4))
            b = d.textbbox((0, 0), ln, font=f)
            tw = b[2] - b[0]
        d.text((W / 2 - tw / 2 - b[0], y - b[1]), ln, font=f, fill=(240, 240, 236))
        y += (b[3] - b[1]) + px(24)
    if sub:
        fs = font("vintage", px(int(size * 0.32)))
        b = d.textbbox((0, 0), sub, font=fs)
        d.text((W / 2 - (b[2] - b[0]) / 2 - b[0], y + px(30)), sub, font=fs, fill=(190, 190, 186))
        dl = W * 0.18
        d.line([(W / 2 - dl, y + px(10)), (W / 2 + dl, y + px(10))], fill=(200, 200, 200), width=px(3))
    return np.array(img)


def draw_intertitle(img, it, t, p, dur):
    if p < it.get("at", 0.0):
        return
    k = ease_out(min(1.0, (p - it.get("at", 0.0)) * dur / 0.25))
    card = _intertitle(it["text"], it.get("sub", ""), it.get("size", 200))
    img[:] = (img.astype(np.float32) * (1 - k) + card.astype(np.float32) * k).astype(np.uint8)


@lru_cache(maxsize=8)
def _reel_sprite(r):
    S = 2 * r + 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    d.ellipse([c - r, c - r, c + r, c + r], fill=(60, 60, 64, 255), outline=(20, 20, 20, 255), width=px(5))
    d.ellipse([c - r * 0.88, c - r * 0.88, c + r * 0.88, c + r * 0.88], fill=(34, 30, 28, 255))
    for k in range(6):
        a = k * math.pi / 3
        hx, hy = c + math.cos(a) * r * 0.55, c + math.sin(a) * r * 0.55
        d.ellipse([hx - r * 0.2, hy - r * 0.2, hx + r * 0.2, hy + r * 0.2], fill=(0, 0, 0, 0))
    d.ellipse([c - r * 0.15, c - r * 0.15, c + r * 0.15, c + r * 0.15], fill=(180, 180, 180, 255))
    return np.array(im)


def draw_reel(img, rl, t, p, dur):
    if p < rl.get("at", 0.0):
        return
    r = px(rl.get("r", 170))
    cx, cy = W * rl.get("x", 0.5), H * rl.get("y", 0.42)
    spr = _reel_sprite(r)
    for k, (dx, dy, sc) in enumerate(((-1.15, 0, 1.0), (1.15, 0.05, 0.85))):
        rr = int(r * sc)
        s = cv2.resize(spr, (2 * rr + 4, 2 * rr + 4))
        M = cv2.getRotationMatrix2D((s.shape[1] / 2, s.shape[0] / 2), -t * rl.get("spin", 120) * (1 + k * 0.2), 1)
        s = cv2.warpAffine(s, M, (s.shape[1], s.shape[0]))
        alpha_blit(img, s, cx + dx * r - s.shape[1] / 2, cy + dy * r - s.shape[0] / 2)
    # film strip running down between them
    x0, x1 = int(cx - px(60)), int(cx + px(60))
    y0 = int(cy + r * 0.2)
    cv2.rectangle(img, (x0, y0), (x1, H), (30, 30, 30), -1)
    off = int((t * px(220)) % px(40))
    for y in range(y0 - off, H, px(40)):
        cv2.rectangle(img, (x0 + px(8), y), (x0 + px(20), y + px(18)), (220, 220, 220), -1)
        cv2.rectangle(img, (x1 - px(20), y), (x1 - px(8), y + px(18)), (220, 220, 220), -1)
        cv2.rectangle(img, (x0 + px(30), y - px(6)), (x1 - px(30), y + px(30)), (90, 90, 90), 1)


@lru_cache(maxsize=8)
def _coffin_sprite(w, open_):
    w = px(w)
    h = int(w * 0.34)
    im = Image.new("RGBA", (w + px(20), h + px(20)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(0, h * 0.5), (w * 0.22, 0), (w, h * 0.12), (w, h * 0.88), (w * 0.22, h), (0, h * 0.5)]
    sh = [(x + px(10), y + px(12)) for x, y in pts]
    d.polygon(sh, fill=(0, 0, 0, 100))
    d.polygon(pts, fill=(110, 74, 46, 255), outline=(50, 32, 20, 255))
    d.line(pts, fill=(50, 32, 20, 255), width=px(5))
    for k in range(1, 4):   # planks
        y = h * k / 4
        d.line([(w * 0.12, y), (w * 0.98, y)], fill=(86, 56, 34, 255), width=px(2))
    for hx in (w * 0.35, w * 0.6, w * 0.85):   # handles
        d.rectangle([hx - px(18), h * 0.08 - px(6), hx + px(18), h * 0.08 + px(6)], fill=(170, 160, 140, 255))
        d.rectangle([hx - px(18), h * 0.92 - px(6), hx + px(18), h * 0.92 + px(6)], fill=(170, 160, 140, 255))
    if not open_:
        d.line([(w * 0.5, h * 0.3), (w * 0.5, h * 0.7)], fill=(200, 190, 160, 255), width=px(6))
        d.line([(w * 0.42, h * 0.42), (w * 0.58, h * 0.42)], fill=(200, 190, 160, 255), width=px(6))
    return np.array(im)


def draw_coffin(img, cf, t, p, dur):
    at = cf.get("at", 0.0)
    if p < at:
        return
    k = ease_out(min(1.0, (p - at) * dur / 0.5))
    spr = _coffin_sprite(int(cf.get("w", 620)), bool(cf.get("open", False)))
    cx, cy = W * cf.get("x", 0.5), H * cf.get("y", 0.72)
    if cf.get("lift"):
        q = min(1.0, max(0.0, (p - cf.get("lift_at", 0.3)) / 0.5))
        cy -= ease_out(q) * H * cf.get("lift", 0.25)
        cx += math.sin(t * 3) * px(6) * q
    if cf.get("dirt"):
        cv2.ellipse(img, (int(cx), int(H * cf.get("y", 0.72) + spr.shape[0] * 0.45)), (int(spr.shape[1] * 0.6), px(60)), 0, 180, 360, (70, 52, 36), -1, cv2.LINE_AA)
    alpha_blit(img, spr, cx - spr.shape[1] / 2, cy - spr.shape[0] / 2 + (1 - k) * px(60), k)


@lru_cache(maxsize=4)
def _rotary_sprite(w):
    w = px(w)
    h = int(w * 0.8)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(w * 0.12, h * 0.95), (w * 0.88, h * 0.95), (w * 0.78, h * 0.42), (w * 0.22, h * 0.42)], fill=(30, 30, 32, 255))
    d.rounded_rectangle([w * 0.05, h * 0.18, w * 0.95, h * 0.38], radius=int(h * 0.1), fill=(36, 36, 38, 255))
    d.ellipse([w * 0.0, h * 0.12, w * 0.22, h * 0.42], fill=(36, 36, 38, 255))
    d.ellipse([w * 0.78, h * 0.12, w * 1.0, h * 0.42], fill=(36, 36, 38, 255))
    c, r = (w * 0.5, h * 0.68), w * 0.2
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(220, 216, 200, 255))
    for k in range(10):
        a = math.radians(-60 + k * 28)
        hx, hy = c[0] + math.cos(a) * r * 0.72, c[1] + math.sin(a) * r * 0.72
        d.ellipse([hx - r * 0.13, hy - r * 0.13, hx + r * 0.13, hy + r * 0.13], fill=(30, 30, 32, 255))
    d.ellipse([c[0] - r * 0.3, c[1] - r * 0.3, c[0] + r * 0.3, c[1] + r * 0.3], fill=(240, 236, 220, 255))
    return np.array(im)


def draw_rotary(img, ph, t, p, dur):
    if p < ph.get("at", 0.0):
        return
    spr = _rotary_sprite(int(ph.get("w", 540)))
    cx, cy = W * ph.get("x", 0.5), H * ph.get("y", 0.6)
    ring = ph.get("ring", True) and (int(t * 2.5) % 2 == 0)
    if ring:
        cx += math.sin(t * 60) * px(7)
        for side in (-1, 1):
            for k in range(3):
                x = cx + side * (spr.shape[1] * 0.55 + k * px(28))
                cv2.line(img, (int(x), int(cy - spr.shape[0] * 0.3 - k * px(10))), (int(x + side * px(30)), int(cy - spr.shape[0] * 0.45 - k * px(14))),
                         (240, 240, 240), max(2, px(6)), cv2.LINE_AA)
    alpha_blit(img, spr, cx - spr.shape[1] / 2, cy - spr.shape[0] / 2)
    if ph.get("label"):
        s = text_sprite(ph["label"], ph.get("size", 52), fnt="vintage", fill="white", stroke=5)
        alpha_blit(img, s, W * ph.get("x", 0.5) - s.shape[1] / 2, cy - spr.shape[0] * 0.5 - px(40) - s.shape[0])


@lru_cache(maxsize=4)
def _booth_sprite(w):
    w = px(w)
    h = int(w * 2.3)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, h * 0.06, w, h], fill=(150, 150, 150, 255), outline=(40, 40, 40, 255), width=px(5))
    d.rectangle([0, 0, w, h * 0.08], fill=(90, 90, 90, 255))
    for row in range(5):
        for col in range(2):
            x0 = w * (0.1 + col * 0.42)
            y0 = h * (0.12 + row * 0.15)
            d.rectangle([x0, y0, x0 + w * 0.36, y0 + h * 0.12], fill=(200, 210, 210, 255))
    d.rectangle([w * 0.25, h * 0.015, w * 0.75, h * 0.055], fill=(240, 240, 230, 255))
    return np.array(im)


def draw_booths(img, bt, t, p, dur):
    n = bt.get("n", 7)
    at = bt.get("at", 0.0)
    w = int(bt.get("w", 150))
    spr = _booth_sprite(w)
    gap = W / (n + 1)
    for i in range(n):
        start = at + i * 0.04
        if p < start:
            continue
        k = ease_out(min(1.0, (p - start) * dur / 0.3))
        x = gap * (i + 1) - spr.shape[1] / 2
        y = H * bt.get("y", 0.85) - spr.shape[0] + (1 - k) * px(80)
        alpha_blit(img, spr, x, y, k)
        if bt.get("catch") == i and p > bt.get("catch_at", 0.6):
            on = int(t * 6) % 2 == 0
            cv2.circle(img, (int(x + spr.shape[1] / 2), int(y - px(40))), px(26), (250, 250, 250) if on else (90, 90, 90), -1, cv2.LINE_AA)
            cv2.rectangle(img, (int(x - px(8)), int(y - px(8))), (int(x + spr.shape[1] + px(8)), int(y + spr.shape[0])), (250, 250, 250), px(6))
