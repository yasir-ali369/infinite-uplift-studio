"""Title cards, fact cards, quote cards and frame overlays (subtitles, tags)."""
import math

import cv2
import numpy as np

from .common import (H, W, alpha_blit, color, ease, ease_out, paper_label, px,
                     text_sprite)
from .stage import render_background

_cache = {}


def _spr(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def _paper_bg(tint="paper"):
    c = np.array(color(tint), np.float32)
    img = np.empty((H, W, 3), np.float32)
    img[:] = c
    # faint diagonal stripes for a printed look
    yy, xx = np.mgrid[0:H, 0:W]
    stripes = ((xx + yy) // px(26)) % 2
    img *= (1 - 0.025 * stripes[..., None])
    return img


def render_title(scene, t, dur):
    p = t / max(dur, 1e-6)
    bg = render_background(scene.get("bg", "mountains"), scene.get("mood", "night"), t)
    img = (np.clip(bg, 0, 255) * 0.55).astype(np.uint8)
    pop = ease_out(t / 0.8)
    title = _spr(("title", scene["text"]), lambda: text_sprite(
        scene["text"], scene.get("size", 150), "title", fill=scene.get("color", "yellow"),
        stroke=8, max_width=W * 0.85))
    s = 0.85 + 0.15 * pop + 0.03 * p
    spr = cv2.resize(title, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
    alpha_blit(img, spr, W / 2 - spr.shape[1] / 2, H * 0.45 - spr.shape[0] / 2, pop)
    if scene.get("kicker"):
        k = _spr(("kick", scene["kicker"]), lambda: paper_label(scene["kicker"], 40, bg="red", fg="white"))
        a = ease((t - 0.5) / 0.5)
        alpha_blit(img, k, W / 2 - k.shape[1] / 2, H * 0.45 - spr.shape[0] / 2 - k.shape[0] - px(10), a)
    if scene.get("sub"):
        sb = _spr(("sub", scene["sub"]), lambda: text_sprite(scene["sub"], 48, "semi", fill="white",
                                                              stroke=4, max_width=W * 0.7))
        a = ease((t - 0.9) / 0.6)
        alpha_blit(img, sb, W / 2 - sb.shape[1] / 2, H * 0.45 + spr.shape[0] / 2, a)
    return img


def render_fact(scene, t, dur):
    img = _spr(("factbg", scene.get("tint", "paper")), lambda: _paper_bg(scene.get("tint", "paper")))
    img = img.astype(np.uint8).copy()
    items = scene.get("items") or [{"big": scene.get("big", ""), "small": scene.get("small", "")}]
    n = len(items)
    for i, it in enumerate(items):
        delay = i * (dur * 0.8 / n) if n > 1 else 0
        lt = t - delay
        if lt < 0:
            continue
        pop = ease_out(lt / 0.5)
        big = _spr(("big", it["big"]), lambda: text_sprite(it["big"], it.get("size", 130), "title",
                                                          fill=it.get("color", "red"), stroke=0,
                                                          shadow=True, max_width=W * 0.85))
        cy = H * (0.42 if n == 1 else 0.17 + 0.5 * i / max(1, n - 1)) - (px(30) if it.get("small") else 0)
        s = 0.6 + 0.4 * pop
        spr = cv2.resize(big, None, fx=s, fy=s)
        alpha_blit(img, spr, W / 2 - spr.shape[1] / 2, cy - spr.shape[0] / 2, pop)
        if it.get("small"):
            sm = _spr(("small", it["small"]), lambda: text_sprite(it["small"], 44, "semi", fill="ink",
                                                                  stroke=0, shadow=False,
                                                                  max_width=W * 0.8))
            alpha_blit(img, sm, W / 2 - sm.shape[1] / 2, cy + spr.shape[0] / 2 - px(10),
                       ease((lt - 0.3) / 0.4))
    return img


def render_quote(scene, t, dur):
    img = _spr(("qbg",), lambda: _paper_bg("ink")).astype(np.uint8).copy()
    q = _spr(("q", scene["text"]), lambda: text_sprite("“" + scene["text"] + "”", 70, "bold",
                                                       fill="white", stroke=0, max_width=W * 0.75))
    alpha_blit(img, q, W / 2 - q.shape[1] / 2, H * 0.45 - q.shape[0] / 2, ease(t / 0.8))
    if scene.get("by"):
        b = _spr(("qb", scene["by"]), lambda: text_sprite("- " + scene["by"], 44, "semi", fill="yellow",
                                                          stroke=0))
        alpha_blit(img, b, W / 2 - b.shape[1] / 2, H * 0.45 + q.shape[0] / 2, ease((t - 0.6) / 0.6))
    return img


# --------------------------------------------------------------------------
# Overlays
# --------------------------------------------------------------------------
def overlay_tag(img, text, t):
    spr = _spr(("tag", text), lambda: paper_label(text, 38, bg="yellow", fg="ink", fnt="bold", rot=2))
    a = ease(t / 0.5)
    alpha_blit(img, spr, px(50), px(44) - (1 - a) * px(30), a)


def overlay_sub(img, text):
    if not text:
        return
    spr = _spr(("sub", text), lambda: text_sprite(text, 54, "bold", fill="white", stroke=6,
                                                  max_width=W * 0.8))
    alpha_blit(img, spr, W / 2 - spr.shape[1] / 2, H - spr.shape[0] - px(60))


def overlay_watermark(img, text="INFINITE UPLIFT"):
    spr = _spr(("wm", text), lambda: text_sprite(text, 26, "title", fill="white", stroke=0, shadow=True))
    alpha_blit(img, spr, W - spr.shape[1] - px(36), px(30), 0.55)


def chunk_subs(text, dur, max_words=6):
    """Split a subtitle line into timed chunks proportional to length."""
    words = text.split()
    if not words:
        return []
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words or w.endswith((".", ",", "?", "!", "...")) and len(cur) >= 3:
            chunks.append(" ".join(cur))
            cur = []
    if cur:
        if chunks and len(cur) <= 2:
            chunks[-1] += " " + " ".join(cur)
        else:
            chunks.append(" ".join(cur))
    total = sum(len(c) for c in chunks)
    out, acc = [], 0.0
    for c in chunks:
        d = dur * len(c) / total
        out.append((acc, acc + d, c))
        acc += d
    return out
