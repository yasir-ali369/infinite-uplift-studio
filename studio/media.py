"""TV / home-video elements (video 010, Pakistani dramas in India). Stage keys:
  tv     {x, y, w, kind: crt|flat, title, sub, color, at, static, glow}   paper TV set showing a title card
  tapes  {n, x, y, w, labels: [...], at, until, color}                    VHS cassettes sliding in one by one
"""
import math
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .common import H, W, add_glow, alpha_blit, color, ease_out, pil_to_rgba, px, text_sprite


@lru_cache(maxsize=16)
def _tv_sprite(kind, w):
    w = px(w)
    if kind == "crt":
        h = int(w * 0.82)
        img = Image.new("RGBA", (w + px(20), h + px(60)), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([px(14), px(14), w + px(14), h + px(14)], radius=px(30), fill=(0, 0, 0, 90))
        d.rounded_rectangle([0, 0, w, h], radius=px(30), fill=(120, 86, 60), outline=(60, 40, 30), width=px(5))
        d.rounded_rectangle([w * 0.06, h * 0.08, w * 0.76, h * 0.9], radius=px(40), fill=(20, 22, 26))
        for k in range(2):
            d.ellipse([w * 0.82, h * (0.18 + k * 0.2), w * 0.92, h * (0.18 + k * 0.2) + w * 0.1], fill=(200, 190, 170), outline=(60, 40, 30), width=px(3))
        for k in range(5):
            d.line([(w * 0.8, h * (0.62 + k * 0.05)), (w * 0.94, h * (0.62 + k * 0.05))], fill=(60, 40, 30), width=px(3))
        d.line([(w * 0.35, 0), (w * 0.2, -h * 0.25)], fill=(60, 60, 60), width=px(4))
        screen = (int(w * 0.06), int(h * 0.08), int(w * 0.76), int(h * 0.9))
    else:
        h = int(w * 0.6)
        img = Image.new("RGBA", (w + px(20), h + px(90)), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rectangle([px(14), px(14), w + px(14), h + px(14)], fill=(0, 0, 0, 90))
        d.rectangle([0, 0, w, h], fill=(24, 24, 28), outline=(10, 10, 12), width=px(6))
        d.rectangle([w * 0.42, h, w * 0.58, h + px(50)], fill=(40, 40, 44))
        d.rectangle([w * 0.3, h + px(50), w * 0.7, h + px(64)], fill=(40, 40, 44))
        screen = (int(w * 0.03), int(h * 0.05), int(w * 0.97), int(h * 0.95))
    return pil_to_rgba(img), screen


def draw_tv(img, tv, t, p, dur):
    at = tv.get("at", 0.0)
    if p < at:
        return
    k = ease_out(min(1.0, (p - at) * dur / 0.45))
    spr, (sx0, sy0, sx1, sy1) = _tv_sprite(tv.get("kind", "crt"), int(tv.get("w", 720)))
    spr = spr.copy()
    sw, sh = sx1 - sx0, sy1 - sy0
    col = np.array(color(tv.get("color", "#2b3a55")), np.float32)
    scr = np.ones((sh, sw, 3), np.float32) * col
    yy = np.linspace(0, 1, sh)[:, None]
    scr *= (0.75 + 0.35 * (1 - np.abs(yy - 0.45)))[..., None]
    if tv.get("static") and (p - at) * dur < 0.6:
        rng = np.random.default_rng(int(t * 30))
        scr = rng.uniform(40, 220, (sh, sw, 1)).repeat(3, 2).astype(np.float32)
    else:
        scr = _screen(sw, sh, tuple(int(c) for c in col), tv.get("title", ""), tv.get("sub", ""), tv.get("size", 64), tv.get("sub_size", 34)).copy()
    if False:
        if tv.get("title"):
            s = text_sprite(tv["title"], tv.get("size", 64), fnt="title", fill="white", stroke=4)
            if s.shape[1] > sw * 0.92:
                f = sw * 0.92 / s.shape[1]
                s = cv2.resize(s, (int(s.shape[1] * f), int(s.shape[0] * f)))
            tmp = np.clip(scr, 0, 255).astype(np.uint8)
            alpha_blit(tmp, s, (sw - s.shape[1]) / 2, sh * 0.42 - s.shape[0] / 2)
            if tv.get("sub"):
                s2 = text_sprite(tv["sub"], tv.get("sub_size", 34), fnt="bold", fill="yellow", stroke=3)
                if s2.shape[1] > sw * 0.92:
                    f = sw * 0.92 / s2.shape[1]
                    s2 = cv2.resize(s2, (int(s2.shape[1] * f), int(s2.shape[0] * f)))
                alpha_blit(tmp, s2, (sw - s2.shape[1]) / 2, sh * 0.68 - s2.shape[0] / 2)
            scr = tmp.astype(np.float32)
    scr = scr * (0.96 + 0.04 * math.sin(t * 40))
    spr[sy0:sy1, sx0:sx1, :3] = np.clip(scr, 0, 255).astype(np.uint8)
    spr[sy0:sy1, sx0:sx1, 3] = 255
    if tv.get("kind", "crt") == "crt":   # rounded screen corners stay dark
        pass
    sc = 0.7 + 0.3 * k
    spr = cv2.resize(spr, (max(2, int(spr.shape[1] * sc)), max(2, int(spr.shape[0] * sc))))
    cx, cy = W * tv.get("x", 0.5), H * tv.get("y", 0.5)
    if tv.get("glow", True):
        full = _tv_sprite(tv.get("kind", "crt"), int(tv.get("w", 720)))[0].shape[1]
        add_glow(img, W * tv.get("x", 0.5), H * tv.get("y", 0.5), full * 0.6, tuple(int(c) for c in col * 0.8 + 40), full * 0.25 + 1, 0.35 * k)
    alpha_blit(img, spr, cx - spr.shape[1] / 2, cy - spr.shape[0] / 2)


@lru_cache(maxsize=32)
def _screen(sw, sh, col, title, sub, size, sub_size):
    scr = np.ones((sh, sw, 3), np.float32) * np.array(col, np.float32)
    yy = np.linspace(0, 1, sh)[:, None]
    scr *= (0.75 + 0.35 * (1 - np.abs(yy - 0.45)))[..., None]
    tmp = np.clip(scr, 0, 255).astype(np.uint8)
    for txt, sz, fill, fnt, yfrac, stroke in ((title, size, "white", "title", 0.42, 4), (sub, sub_size, "yellow", "bold", 0.68, 3)):
        if not txt:
            continue
        s = text_sprite(txt, sz, fnt=fnt, fill=fill, stroke=stroke)
        if s.shape[1] > sw * 0.92:
            f = sw * 0.92 / s.shape[1]
            s = cv2.resize(s, (max(2, int(s.shape[1] * f)), max(2, int(s.shape[0] * f))))
        alpha_blit(tmp, s, (sw - s.shape[1]) / 2, sh * yfrac - s.shape[0] / 2)
    lines = (np.arange(sh) % max(2, px(4)) < 1)[:, None, None]
    return np.where(lines, tmp * 0.85, tmp).astype(np.float32)


@lru_cache(maxsize=64)
def _tape_sprite(label, col, w):
    w = px(w)
    h = int(w * 0.18)
    img = Image.new("RGBA", (w + px(8), h + px(8)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([px(6), px(6), w + px(6), h + px(6)], fill=(0, 0, 0, 90))
    d.rectangle([0, 0, w, h], fill=(28, 28, 30), outline=(10, 10, 10), width=px(3))
    d.rectangle([w * 0.06, h * 0.18, w * 0.94, h * 0.82], fill=tuple(col))
    from .stage import _fit_font
    f = _fit_font(label, "bold", 40, w * 0.8)
    tw = d.textlength(label, font=f)
    bb = d.textbbox((0, 0), label, font=f)
    d.text(((w - tw) / 2, h / 2 - (bb[3] - bb[1]) / 2 - bb[1]), label, font=f, fill=(40, 34, 30))
    return pil_to_rgba(img)


def draw_tapes(img, tp, t, p, dur):
    labels = tp.get("labels", ["DRAMA 1", "DRAMA 2", "DRAMA 3"])
    at, until = tp.get("at", 0.0), tp.get("until", 0.7)
    n = len(labels)
    w = int(tp.get("w", 520))
    cols = [(250, 246, 236), (238, 220, 160), (210, 230, 240), (240, 210, 210), (220, 240, 210)]
    for i, lab in enumerate(labels):
        start = at + (until - at) * i / max(1, n)
        if p < start:
            continue
        k = ease_out(min(1.0, (p - start) * dur / 0.35))
        spr = _tape_sprite(lab, cols[i % len(cols)], w)
        x = W * tp.get("x", 0.5) - spr.shape[1] / 2 + (1 - k) * W * 0.6
        y = H * tp.get("y", 0.75) - (i + 1) * spr.shape[0] * 0.95
        alpha_blit(img, spr, x, y)
