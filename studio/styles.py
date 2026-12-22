"""Whole-video looks that match a story's era and mood (owner rule, 2026-12-04).

story.json: "style": "silent_film"  -> black & white old-film look on every frame (grain, flicker, dust,
scratches, gate weave, heavy vignette). Subtitles, watermark and the subscribe button are drawn after the
style, so they stay sharp and readable. Default "none" = normal paper look.
"""
import math
from functools import lru_cache

import cv2
import numpy as np

from .common import H, W, px


@lru_cache(maxsize=1)
def _grain_bank():
    rng = np.random.default_rng(11)
    bank = []
    for _ in range(8):
        g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
        g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
        bank.append(g)
    return bank


@lru_cache(maxsize=1)
def _heavy_vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return np.clip(1.08 - 0.55 * d ** 2.2, 0.25, 1.0)


def silent_film(img, fi):
    rng = np.random.default_rng(fi * 7919 + 3)
    g = img.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    g = (g - 128) * 1.18 + 128                                   # punchy contrast
    g = g * 0.9 + 22                                              # lift the blacks a little (night scenes stay readable)
    g = g * (1.0 + 0.035 * math.sin(fi * 1.7) + rng.uniform(-0.03, 0.03))   # flicker
    g = g + _grain_bank()[fi % 8] * 9                            # grain
    g = g * _heavy_vignette()
    # dust specks
    for _ in range(int(rng.integers(0, 5))):
        cx, cy = int(rng.uniform(0, W)), int(rng.uniform(0, H))
        cv2.circle(g, (cx, cy), int(rng.uniform(1, px(4)) + 1), float(rng.choice([15, 240])), -1, cv2.LINE_AA)
    # vertical scratches (some frames)
    if rng.random() < 0.35:
        x = int(rng.uniform(W * 0.05, W * 0.95))
        cv2.line(g, (x, 0), (x + int(rng.uniform(-8, 8)), H), float(rng.choice([30, 225])), max(1, px(2)), cv2.LINE_AA)
    g = np.clip(g, 0, 255)
    # slight silver-warm tone
    out = np.stack([g * 1.02, g * 1.0, g * 0.94], -1)
    out = np.clip(out, 0, 255).astype(np.uint8)
    # gate weave: tiny vertical jitter
    dy = int(round(math.sin(fi * 0.9) * px(2)))
    if dy:
        out = np.roll(out, dy, axis=0)
    return out


@lru_cache(maxsize=1)
def _soft_vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return np.clip(1.05 - 0.28 * d ** 2.0, 0.6, 1.0)[..., None]


@lru_cache(maxsize=1)
def _mughal_frame():
    """Thin gold double border with small corner flowers (RGBA float layer)."""
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    gold = (214, 172, 84, 210)
    m1, m2 = px(16), px(26)
    d.rectangle([m1, m1, W - m1, H - m1], outline=gold, width=max(1, px(3)))
    d.rectangle([m2, m2, W - m2, H - m2], outline=(214, 172, 84, 120), width=max(1, px(1)))
    for cx, cy in ((m2, m2), (W - m2, m2), (m2, H - m2), (W - m2, H - m2)):
        r = px(16)
        for k in range(8):
            a = math.radians(k * 45)
            x, y = cx + math.cos(a) * r * 0.7, cy + math.sin(a) * r * 0.7
            d.ellipse([x - r * 0.35, y - r * 0.35, x + r * 0.35, y + r * 0.35], fill=gold)
        d.ellipse([cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35], fill=(160, 40, 50, 230))
    a = np.array(im).astype(np.float32)
    return a[..., :3], a[..., 3:4] / 255.0


def mughal_moon(img, fi):
    """Video 012 look: moonlit split tone (blue-silver shadows, warm gold highlights), soft vignette, gold frame."""
    f = img.astype(np.float32)
    lum = (f @ np.array([0.299, 0.587, 0.114], np.float32))[..., None] / 255.0
    shadow = (1 - lum) ** 2 * np.array([-8, 2, 22], np.float32)
    high = lum ** 2 * np.array([16, 8, -14], np.float32)
    f = (f + shadow + high - 128) * 1.06 + 128
    f = f * _soft_vignette()
    rgb, a = _mughal_frame()
    f = f * (1 - a) + rgb * a
    return np.clip(f, 0, 255).astype(np.uint8)


@lru_cache(maxsize=1)
def _frost_edges():
    """Frosted white corners (alpha map)."""
    rng = np.random.default_rng(9)
    small = rng.random((H // 24 + 2, W // 24 + 2)).astype(np.float32)
    small = cv2.GaussianBlur(small, (0, 0), 1.2)
    noise = cv2.resize(small, (W, H))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    a = np.clip((d - 1.05) * 1.6 + (noise - 0.5) * 0.5, 0, 0.55)
    return a[..., None]


def himalaya_ice(img, fi):
    """Video 013 look: cold blue split tone, slightly lower saturation, frosted corners."""
    f = img.astype(np.float32)
    lum = (f @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    f = f * 0.86 + lum * 0.14                       # a bit less colour
    f = f + (1 - lum / 255.0) * np.array([-10, 0, 18], np.float32) + (lum / 255.0) * np.array([-4, 2, 8], np.float32)
    f = f * _soft_vignette()
    a = _frost_edges()
    f = f * (1 - a) + np.array([236, 244, 252], np.float32) * a
    return np.clip(f, 0, 255).astype(np.uint8)


@lru_cache(maxsize=1)
def _clay_edges():
    """Uneven baked-clay darkening at the borders + a few hairline cracks in the corners (multiply map)."""
    rng = np.random.default_rng(14)
    noise = cv2.resize(cv2.GaussianBlur(rng.random((H // 30 + 2, W // 30 + 2)).astype(np.float32), (0, 0), 1.4), (W, H))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.maximum(np.abs(x - W / 2) / (W / 2), np.abs(y - H / 2) / (H / 2))
    m = 1 - np.clip((d - 0.9) * 5 + (noise - 0.5) * 0.6, 0, 0.36)
    for cx, cy, sx, sy in ((0, 0, 1, 1), (W, 0, -1, 1), (0, H, 1, -1), (W, H, -1, -1)):
        for _ in range(3):
            pts, px_, py_ = [], cx + sx * rng.uniform(0, W * 0.08), cy + sy * rng.uniform(0, H * 0.03)
            for _ in range(6):
                pts.append((px_, py_))
                px_ += sx * rng.uniform(-10, 30) * W / 1920
                py_ += sy * rng.uniform(8, 32) * W / 1920
            cv2.polylines(m, [np.array(pts, np.int32)], False, 0.45, max(1, px(2)), cv2.LINE_AA)
    return m[..., None]


def indus_clay(img, fi):
    """Video 014 look: terracotta warmth (amber highlights, brown shadows), clay-dark cracked edges.
    Teal AI scenes keep their colour because the shift is small."""
    f = img.astype(np.float32)
    lum = (f @ np.array([0.299, 0.587, 0.114], np.float32))[..., None] / 255.0
    f = f + (1 - lum) * np.array([12, 2, -4], np.float32) + lum * np.array([8, 2, -16], np.float32)
    f = (f - 128) * 1.05 + 128
    return np.clip(f * _soft_vignette() * _clay_edges(), 0, 255).astype(np.uint8)


STYLES = {"indus_clay": indus_clay, "silent_film": silent_film, "mughal_moon": mughal_moon, "himalaya_ice": himalaya_ice}


def apply(img, style, fi):
    fn = STYLES.get(style or "none")
    return fn(img, fi) if fn else img
