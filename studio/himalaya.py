"""Himalaya ice elements (video 013, Roopkund Skeleton Lake). Paper style, original drawings.

Backgrounds:
  bg "himalaya"  layered snow peaks, cold sky (mood day | dusk | night | storm)
  bg "lakeshore" close view from the shore of the lake (ice band: ice {"band": [0.52, 0.74]})
  bg "roopkund"  small glacial lake in a bowl of rock and snow, seen from the slope (day | dusk | night | storm)
Stage keys:
  bones       {x, y, w, at, n, seed, glow}       scattered paper bones and skulls (one or a list)
  ice         {at, until}                        frozen lake surface that melts away between at and until (roopkund bg)
  dna         {x, y, h, at, groups:[{label, n, color}]}  turning double helix + group counters
  timeline    {at, y, from, to, points:[{year, label, color}], gap}  800 CE ... 1800 CE line with a gap arrow
  skull       {x, y, w, at, crack_at}            big skull, a crack draws in at crack_at
  procession  {at, n, y0, y1, x0, x1, parasols}  pilgrims walking up the slope (some with parasols)
fx: "hail" (big hailstones that bounce), "blizzard" (sideways snow), "fog" (slow drifting mist)
"""
import math
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .common import H, W, add_glow, alpha_blit, ease, ease_out, pil_to_rgba, px, text_sprite

SKIES = {
    "day": ((120, 168, 214), (218, 232, 242)),
    "dusk": ((46, 52, 96), (236, 168, 140)),
    "night": ((8, 12, 30), (34, 48, 84)),
    "storm": ((40, 44, 54), (110, 118, 130)),
}
BONE = (232, 226, 206)
BONE_LINE = (120, 110, 92)


def _grad(top, bot, y0=0.0, y1=1.0):
    g = np.clip((np.linspace(0, 1, H) - y0) / max(1e-6, y1 - y0), 0, 1)[:, None, None]
    return np.repeat(np.array(top, np.float32) * (1 - g) + np.array(bot, np.float32) * g, W, 1)


def _ridge(rng, base, amp, n=9, jag=0.35):
    xs = np.linspace(-0.05, 1.05, n) * W
    ys = base - rng.uniform(0.4, 1.0, n) * amp
    pts = []
    for i in range(n - 1):
        pts.append((xs[i], ys[i]))
        mx = (xs[i] + xs[i + 1]) / 2 + rng.uniform(-0.1, 0.1) * W / n
        pts.append((mx, max(ys[i], ys[i + 1]) + rng.uniform(0, jag) * amp))
    pts.append((xs[-1], ys[-1]))
    return pts


def _peaks(d, rng, base, amp, rock, snow, shade, snowline=0.45):
    pts = _ridge(rng, base, amp)
    d.polygon(pts + [(W * 1.05, H), (-W * 0.05, H)], fill=rock)
    # snow caps on every peak vertex: triangle with a zigzag lower edge + a shaded right face
    for i in range(0, len(pts), 2):
        tx, ty = pts[i]
        h = max(0.0, (base - ty) * snowline)
        if h < 4:
            continue
        left, right = (tx - h * 0.85, ty + h), (tx + h * 0.85, ty + h)
        zig = []
        for k in range(7):
            zx = left[0] + (right[0] - left[0]) * k / 6
            zig.append((zx, ty + h * (0.72 if k % 2 else 1.0)))
        d.polygon([(tx, ty)] + zig[::-1], fill=snow)
        d.polygon([(tx, ty), (tx + h * 0.85, ty + h), (tx + h * 0.15, ty + h * 0.8)], fill=shade)


@lru_cache(maxsize=8)
def himalaya_bg(mood):
    top, bot = SKIES.get(mood, SKIES["day"])
    img = Image.fromarray(np.clip(_grad(top, bot, 0, 0.65), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    if mood == "night":
        rng = np.random.default_rng(3)
        for _ in range(220):
            x, y, s = rng.uniform(0, W), rng.uniform(0, H * 0.5), rng.uniform(1, 2.4)
            c = int(rng.uniform(150, 245))
            d.ellipse([x - px(s), y - px(s), x + px(s), y + px(s)], fill=(c, c, 255))
    dim = {"day": 1.0, "dusk": 0.8, "night": 0.45, "storm": 0.6}.get(mood, 1.0)

    def c(rgb, k=1.0):
        return tuple(int(min(255, v * dim * k)) for v in rgb)

    rng = np.random.default_rng(7)
    _peaks(d, rng, H * 0.62, H * 0.42, c((150, 160, 186)), c((236, 242, 250)), c((190, 204, 228)))
    _peaks(d, rng, H * 0.78, H * 0.36, c((110, 118, 140)), c((244, 248, 252)), c((176, 192, 220)))
    # foreground snow slope
    d.polygon([(0, H * 0.82), (W * 0.4, H * 0.76), (W, H * 0.86), (W, H), (0, H)], fill=c((232, 238, 246)))
    d.polygon([(0, H * 0.9), (W * 0.55, H * 0.86), (W, H * 0.95), (W, H), (0, H)], fill=c((206, 216, 232)))
    for _ in range(14):
        x, y = rng.uniform(0, W), rng.uniform(H * 0.84, H * 0.98)
        r = rng.uniform(px(10), px(34))
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.4], fill=c((90, 92, 100)))
    return np.array(img).astype(np.float32)


@lru_cache(maxsize=8)
def roopkund_bg(mood):
    top, bot = SKIES.get(mood, SKIES["day"])
    img = Image.fromarray(np.clip(_grad(top, bot, 0, 0.4), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    dim = {"day": 1.0, "dusk": 0.8, "night": 0.45, "storm": 0.62}.get(mood, 1.0)

    def c(rgb):
        return tuple(int(min(255, v * dim)) for v in rgb)

    rng = np.random.default_rng(11)
    _peaks(d, rng, H * 0.42, H * 0.3, c((140, 146, 168)), c((240, 244, 250)), c((186, 198, 222)), snowline=0.6)
    # the bowl: rock + snow slopes falling to the lake
    d.polygon([(0, H * 0.36), (W * 0.3, H * 0.44), (W * 0.7, H * 0.44), (W, H * 0.34), (W, H), (0, H)], fill=c((118, 112, 108)))
    d.polygon([(0, H * 0.38), (W * 0.22, H * 0.48), (W * 0.1, H * 0.7), (0, H * 0.75)], fill=c((236, 240, 248)))
    d.polygon([(W, H * 0.36), (W * 0.8, H * 0.48), (W * 0.92, H * 0.72), (W, H * 0.76)], fill=c((236, 240, 248)))
    for _ in range(90):   # scree
        x, y = rng.uniform(0, W), rng.uniform(H * 0.45, H)
        r = rng.uniform(px(6), px(26))
        g = int(rng.uniform(80, 150))
        d.polygon([(x - r, y), (x - r * 0.3, y - r * 0.8), (x + r, y - r * 0.2), (x + r * 0.6, y + r * 0.4)], fill=c((g, g - 4, g - 8)))
    # lake (ellipse)
    d.ellipse([W * 0.24, H * 0.5, W * 0.76, H * 0.74], fill=c((150, 160, 150)))
    d.ellipse([W * 0.26, H * 0.515, W * 0.74, H * 0.725], fill=c((62, 104, 112)))
    d.ellipse([W * 0.32, H * 0.53, W * 0.6, H * 0.6], fill=c((96, 140, 146)))
    return np.array(img).astype(np.float32)


@lru_cache(maxsize=8)
def lakeshore_bg(mood):
    """Close view from the shore: lake water across the middle, scree + snow patches in front."""
    top, bot = SKIES.get(mood, SKIES["day"])
    img = Image.fromarray(np.clip(_grad(top, bot, 0, 0.42), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    dim = {"day": 1.0, "dusk": 0.8, "night": 0.45, "storm": 0.62}.get(mood, 1.0)

    def c(rgb):
        return tuple(int(min(255, v * dim)) for v in rgb)

    rng = np.random.default_rng(23)
    _peaks(d, rng, H * 0.5, H * 0.38, c((130, 136, 160)), c((240, 244, 250)), c((184, 196, 220)), snowline=0.55)
    d.rectangle([0, H * 0.48, W, H * 0.52], fill=c((96, 92, 90)))
    # water with a soft reflection band
    d.rectangle([0, H * 0.52, W, H * 0.74], fill=c((54, 92, 104)))
    for k in range(8):
        y = H * (0.54 + k * 0.025)
        d.line([(W * rng.uniform(0, 0.4), y), (W * rng.uniform(0.6, 1), y)], fill=c((90, 130, 140)), width=px(3))
    # near shore
    d.polygon([(0, H * 0.72), (W * 0.3, H * 0.76), (W * 0.65, H * 0.73), (W, H * 0.77), (W, H), (0, H)], fill=c((112, 106, 100)))
    for _ in range(70):
        x, y = rng.uniform(0, W), rng.uniform(H * 0.76, H)
        r = rng.uniform(px(10), px(40))
        g = int(rng.uniform(70, 150))
        d.polygon([(x - r, y), (x - r * 0.3, y - r * 0.7), (x + r, y - r * 0.2), (x + r * 0.7, y + r * 0.4)], fill=c((g, g - 4, g - 8)))
    for _ in range(5):
        x, y = rng.uniform(0, W), rng.uniform(H * 0.8, H * 0.97)
        d.ellipse([x - px(120), y - px(30), x + px(120), y + px(30)], fill=c((234, 240, 248)))
    return np.array(img).astype(np.float32)


def draw_ice(img, ic, t, p, dur):
    """White ice sheet over the lake, cracks then melts (alpha down) between at and until."""
    at, until = ic.get("at", 0.0), ic.get("until", 1.0)
    k = 0.0 if p < at else ease(min(1.0, (p - at) / max(1e-6, until - at)))
    a = 1.0 - k
    if a <= 0.01:
        return
    lay = img.copy()
    band = ic.get("band")
    if band:
        cv2.rectangle(lay, (0, int(H * band[0])), (W, int(H * band[1])), (226, 236, 246), -1)
        xr, yr = (0.05, 0.95), (band[0] + 0.02, band[1] - 0.02)
    else:
        cv2.ellipse(lay, (int(W * 0.5), int(H * 0.62)), (int(W * 0.24), int(H * 0.105)), 0, 0, 360, (226, 236, 246), -1, cv2.LINE_AA)
        xr, yr = (0.3, 0.7), (0.55, 0.69)
    rng = np.random.default_rng(2)
    for _ in range(10):
        x0, y0 = W * rng.uniform(*xr), H * rng.uniform(*yr)
        pts = [(x0, y0)]
        for _ in range(4):
            x0 += rng.uniform(-px(60), px(60))
            y0 += rng.uniform(-px(14), px(14))
            pts.append((x0, y0))
        cv2.polylines(lay, [np.array(pts, np.int32)], False, (150, 176, 200), max(1, px(3)), cv2.LINE_AA)
    cv2.addWeighted(lay, a, img, 1 - a, 0, img)


# ---------------------------------------------------------------- bones
@lru_cache(maxsize=4)
def _skull_sprite(w, crack=False):
    w = px(w)
    h = int(w * 1.1)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = max(1, w // 40)
    d.ellipse([w * 0.05, 0, w * 0.95, h * 0.78], fill=BONE, outline=BONE_LINE, width=lw)
    d.rounded_rectangle([w * 0.22, h * 0.55, w * 0.78, h * 0.98], radius=w * 0.12, fill=BONE, outline=BONE_LINE, width=lw)
    for ex in (0.3, 0.7):
        d.ellipse([w * (ex - 0.14), h * 0.36, w * (ex + 0.14), h * 0.58], fill=(40, 36, 34))
    d.polygon([(w * 0.5, h * 0.6), (w * 0.44, h * 0.72), (w * 0.56, h * 0.72)], fill=(50, 44, 40))
    for k in range(6):
        x = w * (0.3 + k * 0.08)
        d.line([(x, h * 0.8), (x, h * 0.96)], fill=BONE_LINE, width=lw)
    return np.array(im)


def _bone(img, x, y, ln, ang, col=BONE):
    dx, dy = math.cos(ang) * ln / 2, math.sin(ang) * ln / 2
    th = max(2, int(ln * 0.12))
    cv2.line(img, (int(x - dx), int(y - dy)), (int(x + dx), int(y + dy)), col, th, cv2.LINE_AA)
    for sx, sy in ((x - dx, y - dy), (x + dx, y + dy)):
        nx, ny = -math.sin(ang) * th * 0.5, math.cos(ang) * th * 0.5
        for s in (-1, 1):
            cv2.circle(img, (int(sx + nx * s), int(sy + ny * s)), max(2, int(th * 0.6)), col, -1, cv2.LINE_AA)


def draw_bones(img, bo, t, p, dur):
    at = bo.get("at", 0.0)
    if p < at:
        return
    n = int(bo.get("n", 18))
    w = W * bo.get("w", 0.6)
    cx, cy = W * bo.get("x", 0.5), H * bo.get("y", 0.8)
    rng = np.random.default_rng(bo.get("seed", 1))
    k = ease_out(min(1.0, (p - at) * dur / 1.2))
    if bo.get("glow"):
        add_glow(img, cx, cy, w * 0.4, (200, 230, 255), w * 0.12 + 1, 0.25 * k)
    shown = int(n * k + 0.999)
    for i in range(n):
        x = cx + rng.uniform(-0.5, 0.5) * w
        y = cy + rng.uniform(-0.5, 0.5) * w * 0.18
        ln = px(rng.uniform(40, 90))
        ang = rng.uniform(0, math.pi)
        skull = rng.random() < 0.28
        if i >= shown:
            continue
        if skull:
            s = _skull_sprite(int(rng.uniform(46, 70)))
            alpha_blit(img, s, x - s.shape[1] / 2, y - s.shape[0] / 2)
        else:
            _bone(img, x, y, ln, ang)


def draw_skull(img, sk, t, p, dur):
    at = sk.get("at", 0.0)
    if p < at:
        return
    w = int(sk.get("w", 420))
    cr = sk.get("crack_at")
    s = _skull_sprite(w).copy()
    cx, cy = W * sk.get("x", 0.5), H * sk.get("y", 0.5)
    k = ease_out(min(1.0, (p - at) * dur / 0.6))
    sc = 0.85 + 0.15 * k
    s = cv2.resize(s, (max(2, int(s.shape[1] * sc)), max(2, int(s.shape[0] * sc))))
    alpha_blit(img, s, cx - s.shape[1] / 2, cy - s.shape[0] / 2, k)
    if cr is not None and p >= cr:
        q = min(1.0, (p - cr) * dur / 0.5)
        sw, sh = s.shape[1], s.shape[0]
        pts = [(0.5, 0.02), (0.46, 0.12), (0.53, 0.2), (0.47, 0.3), (0.55, 0.36)]
        m = max(2, int(len(pts) * q + 0.999))
        poly = np.array([(cx - sw / 2 + x * sw, cy - sh / 2 + y * sh) for x, y in pts[:m]], np.int32)
        cv2.polylines(img, [poly], False, (40, 30, 28), max(2, px(7)), cv2.LINE_AA)
        if q > 0.6 and sk.get("label"):
            t_ = text_sprite(sk["label"], sk.get("size", 64), fnt="title", fill="yellow", stroke=7)
            alpha_blit(img, t_, cx - t_.shape[1] / 2, cy + sh / 2 + px(10))


# ---------------------------------------------------------------- DNA
COLS = {"orange": (240, 150, 50), "blue": (80, 150, 240), "green": (90, 200, 120), "white": (240, 240, 240), "red": (230, 70, 60)}


def draw_dna(img, dn, t, p, dur):
    at = dn.get("at", 0.0)
    if p < at:
        return
    cx, cy, h = W * dn.get("x", 0.25), H * dn.get("y", 0.5), H * dn.get("h", 0.75)
    k = ease_out(min(1.0, (p - at) * dur / 0.8))
    n = 26
    amp = px(110)
    for i in range(n):
        y = cy - h / 2 + h * i / (n - 1)
        if (i / (n - 1)) > k:
            break
        ph = t * 2.2 + i * 0.45
        x1, x2 = cx + math.sin(ph) * amp, cx - math.sin(ph) * amp
        front = math.cos(ph) > 0
        c1, c2 = (90, 170, 255), (255, 150, 70)
        cv2.line(img, (int(x1), int(y)), (int(x2), int(y)), (200, 210, 230), max(1, px(4)), cv2.LINE_AA)
        r = px(13)
        for (x, col, f) in ((x1, c1, front), (x2, c2, not front)):
            cv2.circle(img, (int(x), int(y)), int(r * (1.15 if f else 0.8)), col, -1, cv2.LINE_AA)
    groups = dn.get("groups", [])
    gx = W * dn.get("gx", 0.58)
    for j, g in enumerate(groups):
        ga = at + 0.15 + j * dn.get("step", 0.2)
        if p < ga:
            continue
        q = min(1.0, (p - ga) * dur / 0.8)
        y = H * (0.28 + j * 0.2)
        col = COLS.get(g.get("color", "white"), (240, 240, 240))
        num = int(round(g["n"] * q))
        s = text_sprite(str(num), 150, fnt="title", fill=col, stroke=8)
        alpha_blit(img, s, gx, y - s.shape[0] / 2)
        lab = text_sprite(g["label"], 54, fnt="semi", fill="white", stroke=6)
        alpha_blit(img, lab, gx + px(200), y - lab.shape[0] / 2)


# ---------------------------------------------------------------- timeline
def draw_timeline(img, tl, t, p, dur):
    at = tl.get("at", 0.0)
    if p < at:
        return
    y = H * tl.get("y", 0.55)
    x0, x1 = W * 0.08, W * 0.92
    y_from, y_to = tl.get("from", 600), tl.get("to", 2000)
    k = ease(min(1.0, (p - at) * dur / 1.0))
    cv2.line(img, (int(x0), int(y)), (int(x0 + (x1 - x0) * k), int(y)), (240, 244, 250), px(8), cv2.LINE_AA)
    for yr in range(int(y_from), int(y_to) + 1, 200):
        x = x0 + (yr - y_from) / (y_to - y_from) * (x1 - x0)
        if x > x0 + (x1 - x0) * k:
            break
        cv2.line(img, (int(x), int(y - px(14))), (int(x), int(y + px(14))), (240, 244, 250), px(4), cv2.LINE_AA)
        s = text_sprite(str(yr), 40, fnt="semi", fill=(220, 230, 245), stroke=4)
        alpha_blit(img, s, x - s.shape[1] / 2, y + px(24))
    pts = tl.get("points", [])
    xs = []
    for j, pt in enumerate(pts):
        pa = at + 0.25 + j * 0.25
        x = x0 + (pt["year"] - y_from) / (y_to - y_from) * (x1 - x0)
        xs.append(x)
        if p < pa:
            continue
        q = ease_out(min(1.0, (p - pa) * dur / 0.5))
        col = COLS.get(pt.get("color", "white"), (240, 240, 240))
        cv2.circle(img, (int(x), int(y)), int(px(26) * q) + 1, col, -1, cv2.LINE_AA)
        s = text_sprite(pt["label"], 54, fnt="title", fill=col, stroke=6)
        alpha_blit(img, s, x - s.shape[1] / 2, y - px(60) - s.shape[0], q)
    if tl.get("gap") and len(xs) >= 2 and p >= at + 0.25 + len(pts) * 0.25:
        q = ease_out(min(1.0, (p - (at + 0.25 + len(pts) * 0.25)) * dur / 0.6))
        ya = y + px(110)
        xa, xb = xs[0], xs[0] + (xs[-1] - xs[0]) * q
        cv2.arrowedLine(img, (int(xa), int(ya)), (int(xb), int(ya)), (255, 214, 90), px(7), cv2.LINE_AA, tipLength=0.04)
        if q > 0.9:
            s = text_sprite(tl["gap"], 70, fnt="title", fill="yellow", stroke=7)
            alpha_blit(img, s, (xs[0] + xs[-1]) / 2 - s.shape[1] / 2, ya + px(20))


# ---------------------------------------------------------------- procession
def draw_procession(img, pr, t, p, dur):
    at = pr.get("at", 0.0)
    if p < at:
        return
    n = int(pr.get("n", 14))
    x0, y0 = W * pr.get("x0", 0.05), H * pr.get("y0", 0.92)
    x1, y1 = W * pr.get("x1", 0.85), H * pr.get("y1", 0.62)
    col = (40, 36, 44) if pr.get("dark", True) else (120, 60, 40)
    for i in range(n):
        q = ((i / n) + (p - at) * 0.35) % 1.0
        x, y = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q
        sc = 1.0 - 0.45 * q
        hgt = px(90) * sc
        bob = math.sin(t * 6 + i) * px(3)
        cv2.circle(img, (int(x), int(y - hgt + bob)), max(2, int(hgt * 0.13)), col, -1, cv2.LINE_AA)
        cv2.line(img, (int(x), int(y - hgt * 0.85 + bob)), (int(x), int(y - hgt * 0.35)), col, max(2, int(hgt * 0.16)), cv2.LINE_AA)
        step = math.sin(t * 6 + i) * hgt * 0.12
        cv2.line(img, (int(x), int(y - hgt * 0.35)), (int(x - step), int(y)), col, max(2, int(hgt * 0.1)), cv2.LINE_AA)
        cv2.line(img, (int(x), int(y - hgt * 0.35)), (int(x + step), int(y)), col, max(2, int(hgt * 0.1)), cv2.LINE_AA)
        if pr.get("parasols") and i % 3 == 0:
            top = y - hgt * 1.35 + bob
            cv2.line(img, (int(x), int(y - hgt * 0.6)), (int(x), int(top)), col, max(1, int(hgt * 0.05)), cv2.LINE_AA)
            cv2.ellipse(img, (int(x), int(top)), (int(hgt * 0.4), int(hgt * 0.18)), 0, 180, 360, (200, 60, 50), -1, cv2.LINE_AA)
            cv2.ellipse(img, (int(x), int(top)), (int(hgt * 0.4), int(hgt * 0.18)), 0, 180, 360, (240, 190, 80), max(1, px(2)), cv2.LINE_AA)


# ---------------------------------------------------------------- fx
def fx_hail(img, t, n=60, seed=31):
    rng = np.random.default_rng(seed)
    floor = H * 0.9
    for i in range(n):
        x0, sp, ph = rng.uniform(0, W), rng.uniform(0.6, 1.1), rng.uniform(0, 1)
        q = (t * sp + ph) % 1.0
        r = px(rng.uniform(7, 14))
        if q < 0.85:
            y = q / 0.85 * floor
            x = x0 + q * px(80)
            cv2.line(img, (int(x - px(10)), int(y - px(40))), (int(x), int(y)), (210, 220, 235), max(1, px(2)), cv2.LINE_AA)
        else:
            b = (q - 0.85) / 0.15
            y = floor - math.sin(b * math.pi) * px(40)
            x = x0 + px(80) + b * px(30)
        cv2.circle(img, (int(x), int(y)), int(r), (236, 244, 252), -1, cv2.LINE_AA)
        cv2.circle(img, (int(x - r * 0.3), int(y - r * 0.3)), max(1, int(r * 0.35)), (255, 255, 255), -1, cv2.LINE_AA)


def fx_blizzard(img, t, n=260, seed=32):
    rng = np.random.default_rng(seed)
    xs, ys = rng.uniform(0, W, n), rng.uniform(0, H, n)
    sp, sz = rng.uniform(300, 700, n), rng.uniform(1.5, 4, n)
    for i in range(n):
        x = (xs[i] + t * px(sp[i])) % W
        y = (ys[i] + t * px(sp[i]) * 0.35 + math.sin(t * 3 + i) * px(10)) % H
        cv2.line(img, (int(x - px(18)), int(y - px(6))), (int(x), int(y)), (240, 244, 250), max(1, int(px(sz[i]))), cv2.LINE_AA)


@lru_cache(maxsize=2)
def _fog_layer():
    rng = np.random.default_rng(5)
    small = rng.random((H // 40 + 2, (W * 2) // 40 + 2)).astype(np.float32)
    small = cv2.GaussianBlur(small, (0, 0), 2.2)
    big = cv2.resize(small, (W * 2, H))
    big = (big - big.min()) / (big.max() - big.min() + 1e-6)
    return (np.clip(big - 0.35, 0, 1) * 0.55)[..., None]


def fx_fog(img, t):
    fog = _fog_layer()
    off = int((t * px(40)) % W)
    a = fog[:, off:off + W]
    img[:] = (img.astype(np.float32) * (1 - a) + np.array([226, 232, 242], np.float32) * a).astype(np.uint8)
