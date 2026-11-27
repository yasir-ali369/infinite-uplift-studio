"""Title cards, fact cards, quote cards and frame overlays (subtitles, tags)."""
import math

import cv2
import numpy as np

from .common import (H, W, alpha_blit, color, ease, ease_out, lerp, paper_label, px,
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


# --------------------------------------------------------------------------
# Hook / emphasis effects
# --------------------------------------------------------------------------
def overlay_pop_text(img, text, lt, color_bg="red"):
    """Big punchy on-screen text (questions in the hook, key numbers)."""
    spr = _spr(("pop", text, color_bg), lambda: paper_label(text, 76, bg=color_bg, fg="white",
                                                            fnt="title", rot=-2))
    k = ease_out(lt / 0.25)
    if k <= 0:
        return
    s = 1.35 - 0.35 * k
    spr2 = cv2.resize(spr, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
    alpha_blit(img, spr2, W / 2 - spr2.shape[1] / 2, H * 0.2 - spr2.shape[0] / 2, min(1, k * 1.5))


def apply_punch(img, lt, kinds):
    """Zoom punch / shake / white flash at the start of a line."""
    if "zoom" in kinds and lt < 0.45:
        z = 1 + 0.14 * (1 - ease_out(lt / 0.45))
        h, w = img.shape[:2]
        cw, ch = int(w / z), int(h / z)
        x0, y0 = (w - cw) // 2, (h - ch) // 2
        img = cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_LINEAR)
    if "shake" in kinds and lt < 0.5:
        a = (1 - lt / 0.5) * px(18)
        dx = int(math.sin(lt * 90) * a)
        dy = int(math.cos(lt * 70) * a)
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        img = cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), borderMode=cv2.BORDER_REFLECT)
    if "flash" in kinds and lt < 0.22:
        a = 0.85 * (1 - lt / 0.22)
        img = cv2.addWeighted(img, 1 - a, np.full_like(img, 255), a, 0)
    return img


def _subscribe_sprites():
    """Plain red SUBSCRIBE button (no logo, no channel name) + a pointing hand."""
    from PIL import Image, ImageDraw
    from .common import font, pil_to_rgba
    out = []
    for done in (False, True):
        w, h = px(330), px(96)
        im = Image.new("RGBA", (w + px(16), h + px(18)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([px(6), px(10), w + px(6), h + px(10)], radius=px(20), fill=(0, 0, 0, 100))
        d.rounded_rectangle([0, 0, w, h], radius=px(20),
                            fill=(110, 110, 110, 255) if done else (214, 30, 30, 255))
        d.text((w / 2, h / 2), "SUBSCRIBED" if done else "SUBSCRIBE", font=font("bold", 36),
               fill=(255, 255, 255, 255), anchor="mm")
        out.append(pil_to_rgba(im))
    # pointing hand (index finger up)
    s = SCALE_HAND = px(1)
    hw, hh = px(110), px(150)
    hand = Image.new("RGBA", (hw, hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(hand)
    skin, line = (255, 222, 190, 255), (40, 30, 26, 255)
    lw = max(1, px(4))
    d.rounded_rectangle([px(38), px(4), px(62), px(80)], radius=px(12), fill=skin, outline=line, width=lw)
    d.rounded_rectangle([px(20), px(62), px(96), px(140)], radius=px(26), fill=skin, outline=line, width=lw)
    d.rounded_rectangle([px(4), px(74), px(34), px(110)], radius=px(14), fill=skin, outline=line, width=lw)
    for x in (px(62), px(80)):
        d.line([(x, px(70)), (x, px(92))], fill=line, width=lw)
    d.rounded_rectangle([px(41), px(66), px(59), px(76)], radius=px(4), fill=skin)
    out.append(pil_to_rgba(hand))
    return out


def overlay_subscribe(img, lt, dur=4.6, pos="corner"):
    """Subscribe button pops up (bottom-right corner mid-video, or centre of the frame when the
    narrator asks to subscribe), a finger taps it, it turns grey, then it slides away."""
    if lt < 0 or lt > dur:
        return
    btn, btn_done, hand = _spr(("subscribe2",), _subscribe_sprites)
    big = 1.45 if pos == "center" else 1.0
    k_in = ease_out(lt / 0.4)
    k_out = ease((lt - (dur - 0.4)) / 0.4)
    tap = 1.9
    clicked = lt > tap
    # bounce-in, press-down on tap
    sc_ = big * (0.6 + 0.4 * k_in) * (0.92 if tap - 0.05 < lt < tap + 0.15 else 1.0)
    b = btn_done if clicked else btn
    b = cv2.resize(b, None, fx=sc_, fy=sc_, interpolation=cv2.INTER_LINEAR)
    if pos == "center":
        cx = W / 2
        cy = H / 2 + (1 - k_in) * px(120) + k_out * px(220)
    else:  # bottom-right, rises from the bottom edge
        cx = W - px(230)
        cy = H - px(330) + (1 - k_in) * px(380) + k_out * px(380)
    x, y = cx - b.shape[1] / 2, cy - b.shape[0] / 2
    alpha_blit(img, b, x, y, (1 - k_out) * min(1, k_in * 1.5))
    if 0.7 < lt < dur - 0.3:
        p = ease((lt - 0.7) / 1.1)
        tx, ty = cx + px(60) * big, cy + px(10)
        hx = lerp(cx + px(330), tx, p)
        hy = lerp(cy + px(220), ty, p)
        if tap - 0.05 < lt < tap + 0.15:
            hy += px(8)
        if tap < lt < tap + 0.35:
            r = int(px(20) + (lt - tap) * px(120))
            cv2.circle(img, (int(tx), int(ty)), r, (255, 255, 255), max(1, px(4)), cv2.LINE_AA)
        hd = hand if big == 1.0 else cv2.resize(hand, None, fx=big, fy=big)
        alpha_blit(img, hd, hx - px(50) * big, hy - px(6), 1 - k_out)
