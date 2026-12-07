"""Mughal moonlight elements (video 012, Kaala Taj Mahal). Paper style, original drawings (no photos).

Backgrounds:
  bg "yamuna"   moonlit river: far bank on the horizon, wide river with moon shimmer (mood night | dusk | day)
  bg "garden"   Mughal charbagh garden: water channel, cypress rows, red sandstone wall (night | dusk | day)
  bg "fort"     inside a red sandstone fort: big arched window that looks across the river to a small white Taj

Stage keys:
  taj     {x, y, w, tone: white|black|ghost, at, until, build, scaffold, reflect: true|"dark", glow}
          one or a list. (x, y) = centre of the base. `build` grows it from the bottom between at and until.
  bridge  {x0, x1, y, at, until, tone}   arched bridge drawn left -> right (ghost = dashed, imagined)
  scroll  {title, lines, x, y, w, at, size}   old paper scroll that unrolls; lines appear one by one
  stones  {x, y, w, at, turn_at, label}  dig trench; dark stones turn white after turn_at ("asal mein safed")
  pool    {x, y, w, at, fountains, reflect: "dark"|"white"}  octagonal pool with fountains and a Taj reflection
fx: "petals" (rose petals), "gold_dust" (floating gold sparkles)
"""
import math
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .common import H, W, add_glow, alpha_blit, ease, ease_out, font, pil_to_rgba, px, text_sprite

GOLD = (214, 172, 84)


# ---------------------------------------------------------------- Taj sprite
TONES = {
    "white": dict(fill=(242, 238, 228), shade=(206, 200, 188), line=(150, 140, 124), inlay=(196, 164, 104), dark=(170, 162, 150)),
    "black": dict(fill=(40, 38, 46), shade=(24, 24, 30), line=(196, 156, 70), inlay=(214, 172, 84), dark=(14, 14, 18)),
    "ghost": dict(fill=(230, 226, 240, 46), shade=(210, 206, 230, 60), line=(236, 230, 250, 210), inlay=(236, 230, 250, 150), dark=(200, 200, 230, 70)),
}


def _onion(cx, base, top, r):
    """Onion dome outline points (unit coords)."""
    pts = []
    n = 40
    for i in range(n + 1):
        s = i / n                      # 0 base -> 1 tip
        y = base - (base - top) * s
        if s < 0.62:
            hw = r * (0.86 + 0.16 * math.sin(math.pi * s / 0.62))
        else:
            q = (s - 0.62) / 0.38
            hw = r * 0.95 * (1 - q) ** 1.25 * (1 + 0.25 * q)
        pts.append((cx - hw, y))
    right = [(2 * cx - x, y) for x, y in reversed(pts)]
    return pts + right


def _small_dome(d, P, cx, base, r, h, tone):
    d.polygon(P(*_onion(cx, base, base - h, r)), fill=tone["fill"], outline=tone["line"])
    d.line(P((cx, base - h), (cx, base - h - 2.5)), fill=tone["inlay"], width=2)


@lru_cache(maxsize=24)
def taj_sprite(w, tone_name):
    """Paper Taj Mahal, width w px. Unit grid: 100 wide, 92 tall."""
    w = px(w)
    tone = TONES[tone_name]
    u = w / 100.0
    h = int(92 * u)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    lw = max(1, int(u * 0.45))

    def P(*pts):
        return [(x * u, y * u) for x, y in pts]

    def R(x0, y0, x1, y1, fill, outline=None):
        d.rectangle(P((x0, y0), (x1, y1)), fill=fill, outline=outline, width=lw)

    def arch(x0, x1, y_bot, y_top, fill):
        cx = (x0 + x1) / 2
        spring = y_top + (x1 - x0) * 0.55
        pts = [(x0, y_bot), (x0, spring)]
        for i in range(1, 12):
            a = i / 12
            pts.append((x0 + (cx - x0) * a, spring - (spring - y_top) * math.sin(a * math.pi / 2)))
        pts.append((cx, y_top))
        for i in range(11, 0, -1):
            a = i / 12
            pts.append((x1 - (x1 - cx) * a, spring - (spring - y_top) * math.sin(a * math.pi / 2)))
        pts += [(x1, spring), (x1, y_bot)]
        d.polygon(P(*pts), fill=fill, outline=tone["line"])

    # plinth
    R(1, 82, 99, 92, tone["shade"], tone["line"])
    for k in range(12):
        x = 1 + k * 98 / 12
        d.line(P((x, 82), (x, 92)), fill=tone["line"], width=max(1, lw // 2))
    R(0, 80.5, 100, 82.5, tone["fill"], tone["line"])
    # minarets
    for mx in (6, 94):
        d.polygon(P((mx - 2.3, 81), (mx + 2.3, 81), (mx + 1.6, 24), (mx - 1.6, 24)), fill=tone["fill"], outline=tone["line"])
        for by in (64, 47, 31):
            R(mx - 2.9, by, mx + 2.9, by + 1.4, tone["shade"], tone["line"])
        for k in range(4):     # faint courses
            yy = 70 - k * 13
            d.line(P((mx - 1.8, yy), (mx + 1.8, yy)), fill=tone["inlay"], width=max(1, lw // 2))
        R(mx - 2.4, 21.5, mx + 2.4, 24, tone["shade"], tone["line"])
        _small_dome(d, P, mx, 21.5, 2.4, 5.5, tone)
    # side chamfer faces
    d.polygon(P((22, 52), (26, 49), (26, 81), (22, 81)), fill=tone["shade"], outline=tone["line"])
    d.polygon(P((78, 52), (74, 49), (74, 81), (78, 81)), fill=tone["shade"], outline=tone["line"])
    # main block
    R(26, 49, 74, 81, tone["fill"], tone["line"])
    # stacked side arches
    for x0 in (28.5, 64.5):
        for (yb, yt) in ((63, 52.5), (79, 66)):
            arch(x0, x0 + 7, yb, yt, tone["dark"])
        R(x0 - 1, 51, x0 + 8, 64, None, tone["inlay"])
        R(x0 - 1, 65, x0 + 8, 80, None, tone["inlay"])
    for x0 in (22.6, 74.6):    # chamfer arches
        arch(x0 + 0.4, x0 + 2.8, 63, 55, tone["dark"])
        arch(x0 + 0.4, x0 + 2.8, 79, 68, tone["dark"])
    # central pishtaq (big gateway arch)
    R(39, 50, 61, 81, tone["fill"], tone["line"])
    R(40.2, 51.2, 59.8, 81, None, tone["inlay"])
    arch(42.5, 57.5, 81, 56, tone["dark"])
    arch(46.5, 53.5, 81, 66, tone["shade"])
    # parapet + little pinnacles
    R(25, 47.6, 75, 49.4, tone["shade"], tone["line"])
    for xx in (26, 39, 61, 74):
        d.polygon(P((xx - 0.6, 47.6), (xx + 0.6, 47.6), (xx, 43.5)), fill=tone["fill"], outline=tone["line"])
    # chhatris (small domed kiosks)
    for cx in (31.5, 68.5):
        R(cx - 4, 42.5, cx + 4, 47.6, tone["fill"], tone["line"])
        for k in range(3):
            xx = cx - 3 + k * 3
            d.line(P((xx, 43), (xx, 47.4)), fill=tone["dark"], width=max(1, int(u * 0.9)))
        R(cx - 4.6, 41.8, cx + 4.6, 42.8, tone["shade"], tone["line"])
        _small_dome(d, P, cx, 41.8, 4.0, 8, tone)
    # drum
    R(37, 38.5, 63, 47.6, tone["fill"], tone["line"])
    d.line(P((37, 41), (63, 41)), fill=tone["inlay"], width=lw)
    # main onion dome
    d.polygon(P(*_onion(50, 38.6, 6.5, 14.5)), fill=tone["fill"], outline=tone["line"])
    d.arc(P((38, 14), (62, 38)), 200, 250, fill=tone["shade"], width=max(1, int(u * 1.2)))
    # finial with crescent
    d.line(P((50, 6.5), (50, 1.4)), fill=tone["inlay"], width=max(1, int(u * 0.7)))
    for yy in (5.6, 4.0):
        d.ellipse(P((49.1, yy - 0.7), (50.9, yy + 0.7)), fill=tone["inlay"])
    d.arc(P((48.6, -0.2), (51.4, 2.6)), 200, 340, fill=tone["inlay"], width=max(1, int(u * 0.6)))
    return pil_to_rgba(img)


@lru_cache(maxsize=12)
def _reflection(w, tone_name, dark):
    spr = taj_sprite(w, tone_name)[::-1].copy()
    rgb = spr[..., :3].astype(np.float32)
    if dark:
        rgb = rgb * 0.18 + np.array([6, 8, 18], np.float32)
        a = spr[..., 3].astype(np.float32) * 0.92
    else:
        rgb = rgb * 0.78 + np.array([8, 14, 30], np.float32)
        a = spr[..., 3].astype(np.float32) * 0.42
    fade = np.linspace(1.0, 0.25, spr.shape[0])[:, None]
    return np.dstack([np.clip(rgb, 0, 255), a * fade]).astype(np.uint8)


def _ripple(spr, t):
    out = np.empty_like(spr)
    rows = spr.shape[0]
    for y in range(0, rows, 2):
        sh = int(math.sin(y * 0.09 + t * 2.4) * px(3) * (0.4 + y / rows))
        out[y:y + 2] = np.roll(spr[y:y + 2], sh, axis=1)
    return out


def draw_taj(img, tj, t, p, dur):
    at = tj.get("at", 0.0)
    if p < at:
        return
    w = int(tj.get("w", 700))
    tone = tj.get("tone", "white")
    spr = taj_sprite(w, tone)
    sh, sw = spr.shape[:2]
    cx, by = W * tj.get("x", 0.5), H * tj.get("y", 0.62)
    fade = ease_out(min(1.0, (p - at) * dur / 0.8))
    if tone == "ghost":
        fade *= 0.75 + 0.25 * math.sin(t * 2.2)
    if tj.get("glow"):
        add_glow(img, cx, by - sh * 0.5, sw * 0.42, (255, 230, 170) if tone != "black" else (120, 110, 160), sw * 0.18 + 1, 0.30 * fade)
    if tj.get("reflect"):
        ref = _reflection(w, tone, tj["reflect"] == "dark")
        alpha_blit(img, _ripple(ref, t), cx - sw / 2, by + px(4), fade)
    if tj.get("build") is not None or tj.get("until"):
        until = tj.get("until", at + 0.7)
        k = ease(min(1.0, max(0.0, (p - at) / max(1e-6, until - at))))
        k = max(k, tj.get("build", 0.0)) if tj.get("build") else k
        rows = max(1, int(sh * k))
        part = spr[sh - rows:]
        alpha_blit(img, part, cx - sw / 2, by - rows)
        if tj.get("scaffold", True) and k < 0.999:
            top = by - rows
            col = (150, 110, 64)
            for xx in np.linspace(cx - sw * 0.32, cx + sw * 0.32, 9):
                cv2.line(img, (int(xx), int(by)), (int(xx), int(top - px(30))), col, max(1, px(4)), cv2.LINE_AA)
            for yy in np.arange(by, top - px(30), -px(46)):
                cv2.line(img, (int(cx - sw * 0.34), int(yy)), (int(cx + sw * 0.34), int(yy)), col, max(1, px(3)), cv2.LINE_AA)
        return
    alpha_blit(img, spr, cx - sw / 2, by - sh, fade)


def draw_bridge(img, br, t, p, dur):
    at, until = br.get("at", 0.0), br.get("until", br.get("at", 0.0) + 0.5)
    if p < at:
        return
    k = ease(min(1.0, (p - at) / max(1e-6, until - at)))
    x0, x1, y = W * br.get("x0", 0.3), W * br.get("x1", 0.7), H * br.get("y", 0.7)
    ghost = br.get("tone", "ghost") == "ghost"
    col = (236, 230, 250) if ghost else (200, 196, 186)
    n = int(br.get("arches", 9))
    xe = x0 + (x1 - x0) * k
    th = max(1, px(5))
    # deck
    seg = px(26) if ghost else 0
    x = x0
    while x < xe:
        xb = min(xe, x + (seg or (xe - x)))
        cv2.line(img, (int(x), int(y)), (int(xb), int(y)), col, th, cv2.LINE_AA)
        x = xb + (seg * 0.6 if ghost else 0) + (0 if ghost else 1)
    # arches under the deck
    aw = (x1 - x0) / n
    for i in range(n):
        ax = x0 + i * aw
        if ax + aw > xe:
            break
        cv2.ellipse(img, (int(ax + aw / 2), int(y + aw * 0.55)), (int(aw * 0.45), int(aw * 0.45)), 0, 180, 360, col, th, cv2.LINE_AA)
        cv2.line(img, (int(ax + aw * 0.05), int(y)), (int(ax + aw * 0.05), int(y + aw * 0.6)), col, th, cv2.LINE_AA)
    if br.get("label") and k > 0.98:
        s = text_sprite(br["label"], br.get("size", 60), fnt="title", fill="white", stroke=6)
        alpha_blit(img, s, (x0 + x1) / 2 - s.shape[1] / 2, y - s.shape[0] - px(20))


# ---------------------------------------------------------------- scroll
@lru_cache(maxsize=16)
def _scroll_paper(w, h):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    rng = np.random.default_rng(w + h)
    pts = []
    for i in range(30):
        pts.append((w * i / 29, rng.uniform(0, px(6))))
    for i in range(30):
        pts.append((w - rng.uniform(0, px(6)), h * i / 29))
    for i in range(30):
        pts.append((w - w * i / 29, h - rng.uniform(0, px(6))))
    for i in range(30):
        pts.append((rng.uniform(0, px(6)), h - h * i / 29))
    d.polygon(pts, fill=(232, 214, 172, 255))
    paper = np.array(img).astype(np.float32)
    stain = cv2.GaussianBlur(rng.normal(0, 1, (h // 8 + 1, w // 8 + 1)).astype(np.float32), (0, 0), 1.5)
    stain = cv2.resize(stain, (w, h))[..., None]
    paper[..., :3] = np.clip(paper[..., :3] - stain * 10, 0, 255)
    img = Image.fromarray(paper.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([px(18), px(18), w - px(18), h - px(18)], outline=(150, 110, 60, 200), width=px(3))
    return np.array(img)


def draw_scroll(img, sc, t, p, dur):
    at = sc.get("at", 0.0)
    if p < at:
        return
    w = px(sc.get("w", 1100))
    lines = sc.get("lines", [])
    size = sc.get("size", 46)
    h = px(150 + 74 * len(lines) * size / 46 + (90 if sc.get("title") else 0))
    paper = _scroll_paper(w, h)
    cx, cy = W * sc.get("x", 0.5), H * sc.get("y", 0.5)
    k = ease_out(min(1.0, (p - at) * dur / 1.0))
    show = max(2, int(h * k))
    x0, y0 = cx - w / 2, cy - h / 2
    alpha_blit(img, paper[:show], x0, y0)
    rod = (120, 74, 40)
    for yy in (y0 - px(10), y0 + show - px(4)):
        cv2.rectangle(img, (int(x0 - px(30)), int(yy)), (int(x0 + w + px(30)), int(yy + px(22))), rod, -1, cv2.LINE_AA)
        for ex in (x0 - px(36), x0 + w + px(36)):
            cv2.circle(img, (int(ex), int(yy + px(11))), px(18), GOLD, -1, cv2.LINE_AA)
    if k < 0.95:
        return
    yy = y0 + px(40)
    if sc.get("title"):
        s = text_sprite(sc["title"], int(size * 1.15), fnt="vintage", fill=(110, 40, 30), stroke=0, shadow=False)
        alpha_blit(img, s, cx - s.shape[1] / 2, yy)
        yy += px(90)
    n = len(lines)
    t0 = at + (1.0 / max(dur, 1e-6))
    for i, ln in enumerate(lines):
        li = t0 + i * (max(0.05, (sc.get("until", 0.8) - t0)) / max(1, n))
        if p < li:
            break
        a = min(1.0, (p - li) * dur / 0.5)
        s = text_sprite(ln, size, fnt="semi", fill=(60, 40, 30), stroke=0, shadow=False, max_width=w - px(120))
        alpha_blit(img, s, cx - s.shape[1] / 2, yy, a)
        yy += s.shape[0] - px(8)


# ---------------------------------------------------------------- dig trench + stones
def draw_stones(img, st, t, p, dur):
    at = st.get("at", 0.0)
    if p < at:
        return
    w = px(st.get("w", 1300))
    cx, cy = W * st.get("x", 0.5), H * st.get("y", 0.72)
    x0, x1 = int(cx - w / 2), int(cx + w / 2)
    k = ease_out(min(1.0, (p - at) * dur / 0.6))
    top, bot = int(cy - px(120)), int(cy + px(150))
    cv2.rectangle(img, (0, top - px(10)), (W, H), (92, 70, 50), -1)
    cv2.rectangle(img, (x0, top), (x1, bot), (58, 42, 30), -1)
    for i in range(6):   # soil layers
        yy = top + int((bot - top) * (i + 1) / 7)
        cv2.line(img, (0, yy), (x0, yy + px(6)), (78, 58, 42), px(4), cv2.LINE_AA)
        cv2.line(img, (x1, yy + px(4)), (W, yy), (78, 58, 42), px(4), cv2.LINE_AA)
    turn = st.get("turn_at")
    q = 0.0 if turn is None else ease(min(1.0, max(0.0, (p - turn) * dur / 1.6)))
    rng = np.random.default_rng(5)
    n = 7
    for i in range(n):
        bx = x0 + px(40) + i * (w - px(80)) / n
        bw = (w - px(80)) / n - px(18)
        bh = rng.uniform(px(70), px(110))
        y1 = bot - px(16) - rng.uniform(0, px(30))
        if (i + 1) / n > k + 0.15:
            continue
        dark = np.array((36, 36, 42), np.float32)
        white = np.array((236, 232, 222), np.float32)
        # stones turn one after another
        qi = min(1.0, max(0.0, q * 1.6 - i * 0.08))
        col = tuple(int(c) for c in dark * (1 - qi) + white * qi)
        cv2.rectangle(img, (int(bx), int(y1 - bh)), (int(bx + bw), int(y1)), col, -1, cv2.LINE_AA)
        cv2.rectangle(img, (int(bx), int(y1 - bh)), (int(bx + bw), int(y1)), (20, 18, 16), px(3), cv2.LINE_AA)
        if qi < 1:   # stain spots
            for _ in range(4):
                sx, sy = bx + rng.uniform(0.1, 0.9) * bw, y1 - rng.uniform(0.1, 0.9) * bh
                cv2.circle(img, (int(sx), int(sy)), px(int(rng.uniform(6, 14))), (20, 20, 24), -1, cv2.LINE_AA)
    if st.get("label") and (turn is None or q > 0.6):
        s = text_sprite(st["label"], st.get("size", 70), fnt="title", fill="yellow", stroke=7)
        alpha_blit(img, s, cx - s.shape[1] / 2, top - s.shape[0] - px(30))


# ---------------------------------------------------------------- octagonal pool
def draw_pool(img, po, t, p, dur):
    at = po.get("at", 0.0)
    if p < at:
        return
    w = px(po.get("w", 1200))
    cx, cy = W * po.get("x", 0.5), H * po.get("y", 0.8)
    rx, ry = w / 2, w / 2 * 0.28
    oct_ = np.array([(cx + rx * math.cos(math.radians(22.5 + 45 * i)), cy + ry * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)], np.int32)
    rim = np.array([(cx + (rx + px(26)) * math.cos(math.radians(22.5 + 45 * i)), cy + (ry + px(12)) * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)], np.int32)
    cv2.fillPoly(img, [rim], (170, 84, 62), cv2.LINE_AA)
    cv2.fillPoly(img, [oct_], (22, 34, 60), cv2.LINE_AA)
    k = ease_out(min(1.0, (p - at) * dur / 1.0))
    if po.get("reflect"):
        dark = po["reflect"] == "dark"
        tw = int(po.get("taj_w", 520))
        ref = _reflection(tw, "white", dark)
        ref = _ripple(ref, t)
        # clip the reflection to the pool (draw into a copy, then mask)
        layer = img.copy()
        rh = min(ref.shape[0], int(ry * 2))
        alpha_blit(layer, ref[:rh], cx - ref.shape[1] / 2, cy - ry + px(4), k)
        mask = np.zeros(img.shape[:2], np.uint8)
        cv2.fillPoly(mask, [oct_], 255)
        img[mask > 0] = layer[mask > 0]
    cv2.polylines(img, [oct_], True, (220, 200, 160), px(3), cv2.LINE_AA)
    n = int(po.get("fountains", 0))
    for i in range(n):
        a = math.radians(360 * i / max(1, n))
        fx_, fy = cx + rx * 0.8 * math.cos(a), cy + ry * 0.8 * math.sin(a)
        hgt = px(40) * (0.8 + 0.2 * math.sin(t * 6 + i))
        cv2.line(img, (int(fx_), int(fy)), (int(fx_), int(fy - hgt)), (220, 232, 245), max(1, px(3)), cv2.LINE_AA)
        cv2.circle(img, (int(fx_), int(fy - hgt)), max(1, px(4)), (240, 246, 255), -1, cv2.LINE_AA)


# ---------------------------------------------------------------- fx
def fx_petals(img, t, n=46, seed=12):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x0, sp, ph = rng.uniform(0, W), rng.uniform(0.05, 0.11), rng.uniform(0, 1)
        y = ((t * sp + ph) % 1.0) * (H + px(60)) - px(30)
        x = x0 + math.sin(t * 1.3 + ph * 9) * px(50)
        ang = (t * 80 + ph * 360) % 360
        col = (196, 40, 70) if rng.random() < 0.7 else (236, 120, 150)
        cv2.ellipse(img, (int(x), int(y)), (px(11), px(6)), ang, 0, 360, col, -1, cv2.LINE_AA)


def fx_gold_dust(img, t, n=70, seed=13):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x0, y0, sp, ph = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(8, 22), rng.uniform(0, 6.28)
        y = (y0 - t * px(sp)) % H
        x = x0 + math.sin(t * 0.8 + ph) * px(20)
        a = 0.5 + 0.5 * math.sin(t * 3 + ph)
        c = (int(255 * a), int(214 * a), int(120 * a))
        r = px(2 + 2 * a)
        cur = img[int(y) % H, int(x) % W].astype(np.int32)
        cv2.circle(img, (int(x), int(y)), r, tuple(int(min(255, cur[i] + c[i])) for i in range(3)), -1, cv2.LINE_AA)


# ---------------------------------------------------------------- backgrounds
SKY_COLS = {
    "night": ((10, 14, 38), (46, 62, 104)),
    "dusk": ((40, 36, 84), (236, 150, 118)),
    "day": ((96, 156, 214), (226, 232, 236)),
    "grey": ((60, 66, 80), (150, 156, 166)),
}


def _grad(top, bot, y0=0.0, y1=1.0):
    g = np.clip((np.linspace(0, 1, H) - y0) / max(1e-6, y1 - y0), 0, 1)[:, None, None]
    return np.repeat(np.array(top, np.float32) * (1 - g) + np.array(bot, np.float32) * g, W, 1)


def _stars_moon(img, mood, moon=(0.82, 0.18), r=70):
    if mood != "night":
        return
    d = ImageDraw.Draw(img, "RGBA")
    rng = np.random.default_rng(21)
    for _ in range(160):
        x, y, s = rng.uniform(0, W), rng.uniform(0, H * 0.5), rng.uniform(1, 2.6)
        c = int(rng.uniform(150, 240))
        d.ellipse([x - px(s), y - px(s), x + px(s), y + px(s)], fill=(c, c, min(255, c + 15)))
    mx, my = W * moon[0], H * moon[1]
    for k, a in ((3.2, 18), (2.2, 30), (1.5, 50)):
        d.ellipse([mx - px(r) * k, my - px(r) * k, mx + px(r) * k, my + px(r) * k], fill=(200, 210, 240, a))
    d.ellipse([mx - px(r), my - px(r), mx + px(r), my + px(r)], fill=(246, 242, 222))
    for cx, cy, cr in ((-0.3, -0.2, 0.18), (0.25, 0.15, 0.12), (0.05, 0.35, 0.1)):
        d.ellipse([mx + px(r) * (cx - cr), my + px(r) * (cy - cr), mx + px(r) * (cx + cr), my + px(r) * (cy + cr)], fill=(226, 222, 204))


def _cypress(d, x, base, h, col):
    w = h * 0.16
    d.ellipse([x - w / 2, base - h, x + w / 2, base], fill=col)
    d.polygon([(x - w / 2, base - h * 0.5), (x, base - h * 1.08), (x + w / 2, base - h * 0.5)], fill=col)


@lru_cache(maxsize=8)
def yamuna_bg(mood):
    top, bot = SKY_COLS.get(mood, SKY_COLS["night"])
    sky = _grad(top, bot, 0.0, 0.6)
    img = Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8))
    _stars_moon(img, mood)
    d = ImageDraw.Draw(img, "RGBA")
    night = mood == "night"
    bank = (22, 28, 44) if night else ((70, 56, 70) if mood == "dusk" else (110, 120, 100))
    # far bank with trees
    rng = np.random.default_rng(4)
    d.rectangle([0, H * 0.6, W, H * 0.63], fill=bank)
    x = 0
    while x < W:
        r = rng.uniform(px(16), px(34))
        d.ellipse([x - r, H * 0.6 - r * 1.2, x + r, H * 0.6 + r * 0.2], fill=bank)
        x += r * rng.uniform(1.2, 2.4)
    # river
    w_top = (30, 44, 80) if night else ((120, 90, 120) if mood == "dusk" else (110, 150, 180))
    w_bot = (10, 16, 34) if night else ((60, 46, 72) if mood == "dusk" else (60, 96, 130))
    river = _grad(w_top, w_bot, 0.63, 1.0)
    arr = np.array(img).astype(np.float32)
    arr[int(H * 0.63):] = river[int(H * 0.63):]
    # near bank (dark grass)
    arr[int(H * 0.93):] = np.array((14, 20, 22) if night else (60, 70, 50), np.float32)
    return arr


def water_shimmer(img, t, mood, x=0.82):
    if mood not in ("night", "dusk"):
        return
    col = (240, 236, 210) if mood == "night" else (255, 200, 150)
    rng = np.random.default_rng(int(t * 6))
    for i in range(34):
        y = H * 0.64 + (i / 34) ** 1.4 * H * 0.28
        half = px(10) + (i / 34) * px(120)
        cx = W * x + math.sin(t * 2 + i) * px(14) + rng.uniform(-px(30), px(30))
        cv2.line(img, (int(cx - half * rng.uniform(0.2, 1)), int(y)), (int(cx + half * rng.uniform(0.2, 1)), int(y)), col, max(1, px(3)), cv2.LINE_AA)


@lru_cache(maxsize=8)
def garden_bg(mood):
    top, bot = SKY_COLS.get(mood, SKY_COLS["night"])
    sky = _grad(top, bot, 0.0, 0.5)
    img = Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8))
    _stars_moon(img, mood, moon=(0.16, 0.16), r=56)
    d = ImageDraw.Draw(img, "RGBA")
    night = mood == "night"
    f = 0.55 if night else (0.8 if mood == "dusk" else 1.0)

    def c(rgb):
        return tuple(int(v * f) for v in rgb)

    hz = H * 0.5
    # red sandstone wall + corner towers
    d.rectangle([0, hz - px(70), W, hz], fill=c((168, 82, 58)))
    for k in range(0, W, px(60)):
        d.rectangle([k + px(8), hz - px(70), k + px(44), hz - px(34)], fill=c((140, 66, 46)))
    for tx in (W * 0.06, W * 0.94):
        d.rectangle([tx - px(50), hz - px(190), tx + px(50), hz], fill=c((178, 88, 62)))
        d.chord([tx - px(54), hz - px(250), tx + px(54), hz - px(140)], 180, 360, fill=c((236, 226, 206)))
    # lawns
    d.polygon([(0, hz), (W * 0.46, hz), (W * 0.2, H), (0, H)], fill=c((52, 96, 62)))
    d.polygon([(W, hz), (W * 0.54, hz), (W * 0.8, H), (W, H)], fill=c((52, 96, 62)))
    # paths + water channel (perspective)
    d.polygon([(W * 0.46, hz), (W * 0.54, hz), (W * 0.8, H), (W * 0.2, H)], fill=c((214, 196, 166)))
    d.polygon([(W * 0.485, hz), (W * 0.515, hz), (W * 0.62, H), (W * 0.38, H)], fill=c((40, 70, 110)))
    # cypress rows
    for side in (-1, 1):
        for i in range(7):
            q = i / 6
            x = W * 0.5 + side * (W * 0.06 + q * W * 0.38)
            base = hz + q * (H - hz) * 0.9
            hgt = px(70) + q * px(300)
            _cypress(d, x, base, hgt, c((24, 66, 44)))
    return np.array(img).astype(np.float32)


@lru_cache(maxsize=8)
def fort_bg(mood):
    night = mood in ("night", "dusk", "grey")
    wall = (150, 70, 50) if night else (186, 92, 64)
    img = Image.new("RGB", (W, H), wall)
    d = ImageDraw.Draw(img, "RGBA")
    # window view: sky, river, small white Taj
    x0, x1, y0, y1 = W * 0.3, W * 0.7, H * 0.18, H * 0.78
    top, bot = SKY_COLS["night" if night else "dusk"]
    view = Image.fromarray(np.clip(_grad(top, bot, 0.15, 0.6), 0, 255).astype(np.uint8))
    _stars_moon(view, "night" if night else "dusk", moon=(0.6, 0.28), r=34)
    vd = ImageDraw.Draw(view)
    vd.rectangle([0, H * 0.6, W, H], fill=(24, 34, 62))
    vd.rectangle([0, H * 0.58, W, H * 0.605], fill=(24, 28, 40))
    view_arr = np.array(view)
    tj = taj_sprite(300, "white")
    ty = int(H * 0.585 - tj.shape[0] / H * H)
    alpha_blit(view_arr, tj, W * 0.5 - tj.shape[1] / 2, ty)
    ref = _reflection(300, "white", False)
    alpha_blit(view_arr, ref, W * 0.5 - ref.shape[1] / 2, H * 0.585)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    cx = (x0 + x1) / 2
    spring = y0 + (x1 - x0) * 0.45
    pts = [(x0, y1), (x0, spring)]
    for i in range(1, 20):
        a = i / 20
        pts.append((x0 + (cx - x0) * a, spring - (spring - y0) * math.sin(a * math.pi / 2)))
    for i in range(20, -1, -1):
        a = i / 20
        pts.append((x1 - (x1 - cx) * a, spring - (spring - y0) * math.sin(a * math.pi / 2)))
    pts += [(x1, spring), (x1, y1)]
    md.polygon(pts, fill=255)
    img.paste(Image.fromarray(view_arr), (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    d.line(pts + [pts[0]], fill=(236, 226, 206), width=px(14))
    # white marble jali panels on both sides
    for jx in (W * 0.06, W * 0.76):
        d.rectangle([jx, H * 0.22, jx + W * 0.18, H * 0.74], fill=(226, 216, 196), outline=GOLD, width=px(5))
        for gy in range(int(H * 0.24), int(H * 0.72), px(40)):
            for gx in range(int(jx + px(14)), int(jx + W * 0.18 - px(14)), px(40)):
                d.regular_polygon((gx + px(20), gy + px(20), px(14)), 8, fill=(120, 80, 60) if night else (150, 100, 70))
    # floor + ledge
    d.rectangle([0, H * 0.78, W, H], fill=(206, 196, 176) if not night else (150, 140, 124))
    d.rectangle([0, H * 0.77, W, H * 0.8], fill=(236, 226, 206) if not night else (180, 170, 150))
    for x in range(0, W, px(140)):
        d.line([(x, H * 0.8), (x - px(60), H)], fill=(130, 120, 104), width=px(3))
    arr = np.array(img).astype(np.float32)
    if night:
        arr[:, :] *= 0.9
    return arr
