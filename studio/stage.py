"""Cut-paper stage: layered backgrounds, puppet characters and effects."""
import math
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .common import (H, SCALE, W, alpha_blit, color, ease, ease_out, lerp,
                     font, pil_to_rgba, px)

# --------------------------------------------------------------------------
# Backgrounds
# --------------------------------------------------------------------------
SKIES = {
    "day": ((232, 222, 196), (196, 210, 206)),
    "dusk": ((246, 196, 140), (190, 120, 120)),
    "night": ((24, 30, 58), (58, 64, 98)),
    "battle": ((120, 52, 40), (214, 120, 70)),
    "grey": ((170, 170, 160), (210, 206, 194)),
}

MOUNTAIN_SETS = {
    "day": [(150, 170, 160), (110, 140, 128), (76, 110, 96), (52, 82, 70)],
    "dusk": [(170, 120, 120), (130, 90, 100), (92, 66, 82), (62, 46, 62)],
    "night": [(64, 72, 108), (48, 54, 86), (34, 40, 66), (22, 26, 46)],
    "battle": [(140, 80, 70), (104, 60, 56), (74, 44, 44), (48, 30, 30)],
    "grey": [(150, 150, 146), (120, 122, 118), (92, 94, 92), (64, 66, 66)],
}


def _sky(mood):
    top, bot = SKIES[mood]
    g = np.linspace(0, 1, H)[:, None, None]
    sky = np.array(top, np.float32) * (1 - g) + np.array(bot, np.float32) * g
    return np.repeat(sky, W, 1)


def _ridge(width, base, amp, seed, rough=0.5):
    rng = np.random.default_rng(seed)
    n = 18
    xs = np.linspace(0, width, n)
    ys = base - rng.uniform(0.2, 1.0, n) * amp
    # sharp cut-paper peaks: linear between points, plus small jitter
    xx = np.arange(width)
    y = np.interp(xx, xs, ys)
    y += rng.normal(0, amp * 0.02 * rough, width).cumsum() * 0.02
    return y


def _layer_rgba(width, ridge, rgb, edge=True):
    img = Image.new("RGBA", (width, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(x, float(ridge[x])) for x in range(0, width, 4)] + [(width, H), (0, H)]
    sh = [(x + px(6), y + px(8)) for x, y in pts]
    d.polygon(sh, fill=(0, 0, 0, 80))
    img = img.filter(ImageFilter.GaussianBlur(px(6)))
    d = ImageDraw.Draw(img)
    d.polygon(pts, fill=tuple(rgb) + (255,))
    if edge:
        light = tuple(min(255, int(c * 1.25 + 10)) for c in rgb) + (255,)
        d.line(pts[:-2], fill=light, width=max(1, px(3)))
    return pil_to_rgba(img)


def _house(d, x, base, w, h, wall, roof, lit):
    d.rectangle([x, base - h, x + w, base], fill=wall)
    d.polygon([(x - w * 0.12, base - h), (x + w / 2, base - h - w * 0.55),
               (x + w * 1.12, base - h)], fill=roof)
    win = (250, 214, 120) if lit else (60, 50, 44)
    ww = w * 0.18
    for i in (0.22, 0.6):
        d.rectangle([x + w * i, base - h * 0.62, x + w * i + ww, base - h * 0.62 + ww * 1.2], fill=win)


def _church(d, x, base, s, wall, roof, lit):
    d.rectangle([x, base - s * 1.1, x + s * 0.7, base], fill=wall)
    d.rectangle([x + s * 0.18, base - s * 1.7, x + s * 0.52, base - s * 1.1], fill=wall)
    d.ellipse([x + s * 0.12, base - s * 2.05, x + s * 0.58, base - s * 1.6], fill=roof)
    d.polygon([(x + s * 0.35, base - s * 2.35), (x + s * 0.28, base - s * 2.0),
               (x + s * 0.42, base - s * 2.0)], fill=roof)
    d.line([(x + s * 0.35, base - s * 2.55), (x + s * 0.35, base - s * 2.3)], fill=roof, width=px(5))
    d.line([(x + s * 0.28, base - s * 2.47), (x + s * 0.42, base - s * 2.47)], fill=roof, width=px(5))
    win = (250, 214, 120) if lit else (60, 50, 44)
    d.ellipse([x + s * 0.27, base - s * 0.9, x + s * 0.43, base - s * 0.55], fill=win)


def _town_layer(width, mood, seed):
    rng = np.random.default_rng(seed)
    img = Image.new("RGBA", (width, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    base = H * 0.80
    night = mood in ("night", "battle")
    walls = [(214, 196, 164), (196, 176, 146), (224, 210, 180)]
    roofs = [(140, 70, 56), (110, 64, 52), (90, 80, 70)]
    if night:
        walls = [(70, 70, 96), (60, 62, 88), (80, 78, 104)]
        roofs = [(40, 40, 62), (34, 36, 56), (46, 44, 66)]
    x = -px(40)
    i = 0
    while x < width:
        w = rng.uniform(110, 190) * SCALE
        h = rng.uniform(90, 150) * SCALE
        if i == 4:
            _church(d, x, base, 160 * SCALE, walls[0], roofs[2], night)
            x += 140 * SCALE
        else:
            _house(d, x, base, w, h, walls[i % 3], roofs[i % 3], night and rng.random() < 0.6)
            x += w + rng.uniform(20, 60) * SCALE
        i += 1
    ground = (96, 120, 90) if not night else (30, 34, 50)
    if mood == "battle":
        ground = (70, 46, 40)
    d.rectangle([0, base, width, H], fill=ground)
    return pil_to_rgba(img)


def _hall(mood):
    img = Image.new("RGB", (W, H), (176, 150, 116))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H * 0.12], fill=(140, 110, 84))
    for i in range(3):
        cx = W * (0.22 + 0.28 * i)
        ww, hh = W * 0.1, H * 0.42
        y0 = H * 0.18
        sky = (196, 210, 220) if mood != "night" else (40, 48, 80)
        d.rectangle([cx - ww / 2, y0 + ww / 2, cx + ww / 2, y0 + hh], fill=sky)
        d.ellipse([cx - ww / 2, y0, cx + ww / 2, y0 + ww], fill=sky)
        d.line([(cx, y0), (cx, y0 + hh)], fill=(120, 92, 70), width=px(6))
        d.line([(cx - ww / 2, y0 + hh * 0.55), (cx + ww / 2, y0 + hh * 0.55)], fill=(120, 92, 70), width=px(6))
    d.rectangle([0, H * 0.72, W, H], fill=(112, 78, 56))
    for k in range(12):
        d.line([(k * W / 12, H * 0.72), (k * W / 12 - W * 0.05, H)], fill=(96, 66, 48), width=px(3))
    # long table
    d.rectangle([W * 0.18, H * 0.66, W * 0.82, H * 0.72], fill=(90, 58, 40))
    arr = np.array(img).astype(np.float32)
    if mood == "night":
        arr *= 0.55
    return arr


def _city_layer(width, mood, seed):
    """1950s-60s downtown: tall store blocks with awnings, signs and lit windows."""
    rng = np.random.default_rng(seed + 40)
    img = Image.new("RGBA", (width, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    base = H * 0.74
    night = mood in ("night", "battle")
    walls = [(196, 150, 120), (176, 170, 150), (150, 120, 100), (210, 196, 170)]
    if night:
        walls = [(66, 62, 86), (56, 58, 82), (76, 70, 92), (60, 54, 74)]
    awn = [(196, 52, 44), (38, 92, 170), (74, 120, 84), (238, 190, 52)]
    x = -px(20)
    i = 0
    while x < width:
        w = rng.uniform(170, 260) * SCALE
        h = rng.uniform(260, 470) * SCALE
        wall = walls[i % 4]
        d.rectangle([x, base - h, x + w, base], fill=wall, outline=_outline(wall), width=px(2))
        d.rectangle([x - px(4), base - h - px(14), x + w + px(4), base - h], fill=_outline(wall))
        rows = int((h - 120 * SCALE) / (52 * SCALE))
        for r in range(rows):
            for c in range(3):
                wx = x + w * (0.14 + 0.28 * c)
                wy = base - h + px(26) + r * 52 * SCALE
                lit = night and rng.random() < 0.55
                d.rectangle([wx, wy, wx + w * 0.16, wy + 30 * SCALE],
                            fill=(250, 214, 120) if lit else (90, 100, 110) if not night else (40, 40, 60))
        # shop front + awning
        d.rectangle([x + w * 0.08, base - px(95), x + w * 0.92, base], fill=(230, 220, 180) if not night else (250, 214, 120))
        a = awn[i % 4]
        for k in range(6):
            col = a if k % 2 == 0 else (245, 240, 228)
            d.polygon([(x + w * (0.04 + 0.153 * k), base - px(118)), (x + w * (0.04 + 0.153 * (k + 1)), base - px(118)),
                       (x + w * (0.04 + 0.153 * (k + 1)), base - px(92)), (x + w * (0.04 + 0.153 * k), base - px(92))], fill=col)
        if i % 2 == 0:
            sw, sh_ = w * 0.5, px(44)
            sx, sy = x + w * 0.25, base - h * 0.55
            d.rectangle([sx, sy, sx + sw, sy + sh_], fill=(196, 52, 44), outline=(250, 246, 236), width=px(3))
        x += w + rng.uniform(6, 26) * SCALE
        i += 1
    # road + pavement
    d.rectangle([0, base, width, base + px(26)], fill=(150, 146, 136) if not night else (60, 60, 76))
    d.rectangle([0, base + px(26), width, H], fill=(70, 70, 74) if not night else (30, 30, 42))
    for k in range(0, width, px(120)):
        d.rectangle([k, H * 0.9, k + px(60), H * 0.9 + px(8)], fill=(238, 220, 150))
    return pil_to_rgba(img)


def _car(d, x, y, w, body, night):
    h = w * 0.32
    d.rounded_rectangle([x, y - h, x + w, y], radius=int(h * 0.3), fill=body, outline=_outline(body), width=px(2))
    d.polygon([(x + w * 0.22, y - h), (x + w * 0.32, y - h * 1.7), (x + w * 0.7, y - h * 1.7), (x + w * 0.8, y - h)],
              fill=tuple(int(c * 0.85) for c in body))
    d.polygon([(x + w * 0.3, y - h * 1.05), (x + w * 0.36, y - h * 1.55), (x + w * 0.49, y - h * 1.55), (x + w * 0.49, y - h * 1.05)],
              fill=(180, 200, 210))
    d.polygon([(x + w * 0.53, y - h * 1.05), (x + w * 0.53, y - h * 1.55), (x + w * 0.66, y - h * 1.55), (x + w * 0.73, y - h * 1.05)],
              fill=(180, 200, 210))
    for cx_ in (0.22, 0.78):
        d.ellipse([x + w * cx_ - h * 0.42, y - h * 0.42, x + w * cx_ + h * 0.42, y + h * 0.42], fill=(26, 24, 24))
        d.ellipse([x + w * cx_ - h * 0.18, y - h * 0.18, x + w * cx_ + h * 0.18, y + h * 0.18], fill=(170, 170, 170))
    lamp = (255, 240, 170) if night else (240, 230, 200)
    d.ellipse([x + w - px(14), y - h * 0.8, x + w + px(2), y - h * 0.5], fill=lamp)


def _traffic_layer(width, mood, seed):
    rng = np.random.default_rng(seed + 77)
    img = Image.new("RGBA", (width, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    night = mood in ("night", "battle")
    bodies = [(196, 52, 44), (38, 92, 170), (238, 190, 52), (74, 120, 84), (236, 226, 204), (46, 104, 112)]
    x = 0
    while x < width:
        w = rng.uniform(200, 250) * SCALE
        _car(d, x, H * 0.86, w, bodies[int(rng.integers(0, 6))], night)
        x += w + rng.uniform(10, 40) * SCALE
    return pil_to_rgba(img)


def _store(mood):
    """Shop interior: shelves of boxes and a big sale banner."""
    img = Image.new("RGB", (W, H), (226, 214, 190))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(5)
    cols = [(196, 52, 44), (38, 92, 170), (238, 190, 52), (74, 120, 84), (46, 104, 112), (236, 226, 204)]
    for row in range(3):
        y = H * (0.56 + 0.12 * row)
        d.rectangle([0, y, W, y + px(12)], fill=(120, 86, 60))
        x = px(10)
        while x < W:
            bw, bh = rng.uniform(50, 110) * SCALE, rng.uniform(50, 100) * SCALE
            c = cols[int(rng.integers(0, 6))]
            d.rectangle([x, y - bh, x + bw, y], fill=c, outline=_outline(c), width=px(2))
            x += bw + rng.uniform(4, 14) * SCALE
    d.rectangle([W * 0.25, H * 0.31, W * 0.75, H * 0.44], fill=(196, 52, 44), outline=(250, 246, 236), width=px(6))
    from .common import font
    f = font("title", 110)
    d.text((W * 0.5, H * 0.375), "SALE  -70%", font=f, fill=(250, 246, 236), anchor="mm")
    for k, (tx, ty) in enumerate(((0.1, 0.3), (0.9, 0.28))):
        d.polygon([(W * tx - px(70), H * ty), (W * tx + px(70), H * ty), (W * tx + px(70), H * ty + px(80)),
                   (W * tx, H * ty + px(110)), (W * tx - px(70), H * ty + px(80))], fill=(238, 190, 52))
        d.text((W * tx, H * ty + px(45)), ("-50%", "DEAL")[k], font=font("title", 52), fill=(40, 34, 30), anchor="mm")
    d.rectangle([0, H * 0.82, W, H], fill=(190, 176, 150))
    for k in range(16):
        d.line([(k * W / 16, H * 0.82), (k * W / 16 - W * 0.04, H)], fill=(170, 156, 130), width=px(3))
    arr = np.array(img).astype(np.float32)
    if mood == "night":
        arr *= 0.6
    return arr


def _exchange(mood):
    """1869 New York Gold Room: wooden hall, columns, big price board."""
    img = Image.new("RGB", (W, H), (120, 82, 56))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H * 0.1], fill=(86, 58, 40))
    for i in range(6):
        cx = W * (0.08 + 0.168 * i)
        d.rectangle([cx - px(26), H * 0.1, cx + px(26), H * 0.8], fill=(176, 150, 110), outline=(120, 96, 66), width=px(3))
        d.rectangle([cx - px(36), H * 0.1, cx + px(36), H * 0.14], fill=(150, 124, 90))
    # blackboard behind
    d.rectangle([W * 0.3, H * 0.3, W * 0.7, H * 0.56], fill=(34, 40, 36), outline=(150, 110, 60), width=px(10))
    d.rectangle([0, H * 0.78, W, H], fill=(84, 56, 40))
    for k in range(14):
        d.line([(k * W / 14, H * 0.78), (k * W / 14 - W * 0.05, H)], fill=(70, 46, 34), width=px(3))
    arr = np.array(img).astype(np.float32)
    if mood in ("night", "battle"):
        arr *= 0.65
    if mood == "battle":
        arr[..., 0] *= 1.25
    return np.clip(arr, 0, 255)



# ---------------------------------------------------------------- neon / game theme
NEON_PINK, NEON_CYAN, NEON_PURPLE = (255, 70, 160), (60, 230, 240), (150, 80, 255)


def _neon_sky():
    g = np.linspace(0, 1, H)[:, None, None]
    top, mid, bot = np.array((24, 10, 52), np.float32), np.array((120, 30, 110), np.float32), np.array((255, 120, 90), np.float32)
    sky = np.where(g < 0.55, top * (1 - g / 0.55) + mid * (g / 0.55), mid * (1 - (g - 0.55) / 0.45) + bot * ((g - 0.55) / 0.45))
    sky = np.repeat(sky, W, 1).astype(np.float32)
    img = Image.fromarray(sky.astype(np.uint8))
    d = ImageDraw.Draw(img)
    cx, cy, r = W * 0.5, H * 0.56, H * 0.24          # retro striped sun
    for k in range(int(r * 2)):
        y = cy - r + k
        if y > cy + r * 0.15 and (int((y - cy) / px(14)) % 2 == 0):
            continue
        half = math.sqrt(max(0, r * r - (y - cy) ** 2))
        f = k / (2 * r)
        col = (int(255), int(220 - 120 * f), int(90 + 60 * f))
        d.line([(cx - half, y), (cx + half, y)], fill=col)
    rng = np.random.default_rng(9)
    for _ in range(90):
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.35)
        d.point((x, y), fill=(255, 240, 255))
    return np.array(img).astype(np.float32)


def _palm(d, x, base, h, col):
    top = (x + h * 0.08, base - h)
    d.line([(x, base), top], fill=col, width=max(3, int(h * 0.05)))
    for a in range(0, 360, 40):
        ang = math.radians(a)
        ex = top[0] + math.cos(ang) * h * 0.38
        ey = top[1] + math.sin(ang) * h * 0.16 + h * 0.1
        d.polygon([top, (ex, ey), (top[0] + math.cos(ang + 0.25) * h * 0.2, top[1] + math.sin(ang + 0.25) * h * 0.1)], fill=col)


def _neon_skyline(width, seed):
    rng = np.random.default_rng(seed + 11)
    img = Image.new("RGBA", (width, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    base = H * 0.72
    x = 0
    while x < width:
        w = rng.uniform(80, 190) * SCALE
        h = rng.uniform(140, 420) * SCALE
        body = (28, 14, 48)
        d.rectangle([x, base - h, x + w, base], fill=body)
        edge = [NEON_PINK, NEON_CYAN, NEON_PURPLE][int(rng.integers(0, 3))]
        d.line([(x, base - h), (x + w, base - h)], fill=edge, width=px(3))
        for r_ in range(int(h / (34 * SCALE))):
            for c_ in range(int(w / (30 * SCALE))):
                if rng.random() < 0.35:
                    wx, wy = x + px(8) + c_ * 30 * SCALE, base - h + px(14) + r_ * 34 * SCALE
                    d.rectangle([wx, wy, wx + px(12), wy + px(16)], fill=(255, 210, 120) if rng.random() < 0.7 else edge)
        x += w + rng.uniform(4, 20) * SCALE
    for k in range(12):
        _palm(d, rng.uniform(0, width), base + px(10), rng.uniform(220, 330) * SCALE, (16, 6, 26))
    # road + grid
    d.rectangle([0, base, width, H], fill=(20, 8, 34))
    for k in range(0, width, px(160)):
        d.rectangle([k, H * 0.9, k + px(80), H * 0.9 + px(7)], fill=NEON_CYAN)
    d.line([(0, base), (width, base)], fill=NEON_PINK, width=px(4))
    return pil_to_rgba(img)


def _office(mood):
    """Game studio at night: rows of desks with glowing monitors."""
    img = Image.new("RGB", (W, H), (38, 40, 58))
    d = ImageDraw.Draw(img)
    for i in range(4):  # windows with city lights
        x0 = W * (0.06 + 0.24 * i)
        d.rectangle([x0, H * 0.08, x0 + W * 0.18, H * 0.42], fill=(20, 22, 44), outline=(70, 74, 96), width=px(6))
        rng = np.random.default_rng(i)
        for _ in range(18):
            wx, wy = x0 + rng.uniform(0.01, 0.17) * W, H * rng.uniform(0.2, 0.4)
            d.rectangle([wx, wy, wx + px(6), wy + px(8)], fill=(250, 210, 120))
    d.rectangle([0, H * 0.74, W, H], fill=(56, 50, 60))
    for k in range(5):  # desks + monitors
        x = W * (0.02 + 0.2 * k)
        d.rectangle([x, H * 0.7, x + W * 0.17, H * 0.74], fill=(120, 90, 66))
        d.rectangle([x + W * 0.03, H * 0.56, x + W * 0.14, H * 0.68], fill=(18, 20, 26))
        d.rectangle([x + W * 0.035, H * 0.565, x + W * 0.135, H * 0.67], fill=(60, 190, 230) if k % 2 else (120, 230, 140))
        for r in range(4):
            d.line([(x + W * 0.045, H * (0.58 + r * 0.022)), (x + W * (0.07 + 0.012 * ((k + r) % 5)), H * (0.58 + r * 0.022))],
                   fill=(20, 40, 60), width=px(3))
        d.rectangle([x + W * 0.08, H * 0.68, x + W * 0.09, H * 0.7], fill=(30, 30, 34))
    return np.array(img).astype(np.float32)


def _gamer_room(mood):
    img = Image.new("RGB", (W, H), (34, 28, 54))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, px(10)], fill=NEON_PINK)          # LED strip
    d.rectangle([0, H * 0.74, W, H], fill=(52, 40, 66))
    # big TV with glow
    d.rectangle([W * 0.3, H * 0.16, W * 0.7, H * 0.52], fill=(10, 10, 14))
    d.rectangle([W * 0.31, H * 0.175, W * 0.69, H * 0.505], fill=(40, 120, 200))
    d.rectangle([W * 0.31, H * 0.42, W * 0.69, H * 0.505], fill=(240, 110, 80))
    d.rectangle([W * 0.45, H * 0.52, W * 0.55, H * 0.56], fill=(20, 20, 24))
    # posters + shelf
    for i, col in enumerate((NEON_CYAN, (238, 190, 52), NEON_PURPLE)):
        x = W * (0.05 + 0.08 * i)
        d.rectangle([x, H * 0.18, x + W * 0.06, H * 0.36], fill=col, outline=(250, 246, 236), width=px(3))
    d.rectangle([W * 0.76, H * 0.4, W * 0.96, H * 0.42], fill=(120, 90, 66))
    for i in range(6):
        d.rectangle([W * (0.77 + 0.03 * i), H * 0.33, W * (0.77 + 0.03 * i) + px(22), H * 0.4],
                    fill=[(196, 52, 44), (38, 92, 170), (238, 190, 52)][i % 3])
    # couch
    d.rounded_rectangle([W * 0.2, H * 0.66, W * 0.8, H * 0.8], radius=px(30), fill=(110, 60, 90))
    return np.array(img).astype(np.float32)


def _stage(mood):
    """Launch event: dark stage, spotlights, huge screen (use a "board" or "screen" on it)."""
    img = Image.new("RGB", (W, H), (14, 10, 24))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([W * 0.2, H * 0.08, W * 0.8, H * 0.6], fill=(24, 18, 44), outline=NEON_PURPLE, width=px(8))
    for i, x in enumerate((0.1, 0.35, 0.65, 0.9)):
        col = (NEON_PINK, NEON_CYAN, NEON_CYAN, NEON_PINK)[i] + (40,)
        d.polygon([(W * x, 0), (W * x - px(60), 0), (W * (0.5 + (x - 0.5) * 0.3) - px(150), H * 0.8),
                   (W * (0.5 + (x - 0.5) * 0.3) + px(150), H * 0.8)], fill=col)
    d.rectangle([0, H * 0.7, W, H], fill=(30, 22, 46))
    d.line([(0, H * 0.7), (W, H * 0.7)], fill=NEON_CYAN, width=px(5))
    return np.array(img.convert("RGB")).astype(np.float32)


@lru_cache(maxsize=16)
def background_layers(kind, mood, seed=3):
    """Returns (sky float32 HxWx3, [ (rgba layer, parallax factor) ])."""
    if kind == "hall":
        return _hall(mood), []
    if kind == "store":
        return _store(mood), []
    if kind == "office":
        return _office(mood), []
    if kind == "gamer_room":
        return _gamer_room(mood), []
    if kind == "stage":
        return _stage(mood), []
    if kind == "lot":
        return _lot(mood), []
    if kind == "cinema":
        return _cinema(mood), []
    if kind == "xmas_room":
        return _xmas_room(mood), []
    if kind == "palace":
        return _palace(mood), []
    if kind in ("himalaya", "roopkund", "lakeshore"):
        from . import himalaya
        return {"himalaya": himalaya.himalaya_bg, "roopkund": himalaya.roopkund_bg, "lakeshore": himalaya.lakeshore_bg}[kind](mood).copy(), []
    if kind in ("yamuna", "garden", "fort"):
        from . import mughal
        return {"yamuna": mughal.yamuna_bg, "garden": mughal.garden_bg, "fort": mughal.fort_bg}[kind](mood).copy(), []
    if kind in ("mohenjo", "indus_city", "greatbath", "dig", "clay_desk", "ai_lab"):
        from . import indus
        return indus.BGS[kind](mood).copy(), []
    if kind == "space":
        from .sky import space_bg
        return space_bg().copy(), []
    if kind in ("cemetery", "cornfield"):
        from . import vintage
        return _sky(mood), (vintage.cemetery_layers(mood) if kind == "cemetery" else vintage.cornfield_layers(mood))
    if kind == "neon":
        return _neon_sky(), [(_neon_skyline(int(W * 1.5), seed), 0.5),
                             (_traffic_layer(int(W * 2), "night", seed), 2.4)]
    if kind == "neon_road":   # empty road: for car chases and characters
        return _neon_sky(), [(_neon_skyline(int(W * 1.5), seed), 0.9)]
    if kind == "exchange":
        return _exchange(mood), []
    if kind == "city":
        sky = _sky(mood)
        width = int(W * 1.4)
        cols = MOUNTAIN_SETS[mood]
        r = _ridge(width, H * 0.5, H * 0.1, seed * 10)
        return sky, [(_layer_rgba(width, r, cols[0]), 0.1),
                     (_city_layer(width, mood, seed), 0.6),
                     (_traffic_layer(int(W * 2), mood, seed), 2.2)]
    sky = _sky(mood)
    width = int(W * 1.25)
    cols = MOUNTAIN_SETS[mood]
    layers = []
    bases = [0.52, 0.62, 0.72, 0.84]
    amps = [0.28, 0.26, 0.22, 0.16]
    n = 4 if kind == "mountains" else 2
    for i in range(n):
        r = _ridge(width, H * bases[i], H * amps[i], seed * 10 + i)
        layers.append((_layer_rgba(width, r, cols[i]), 0.15 + 0.25 * i))
    if kind in ("town", "battle"):
        layers.append((_town_layer(width, mood, seed), 0.9))
    if kind == "field":
        r = np.full(width, H * 0.80) + np.sin(np.arange(width) / (90 * SCALE)) * px(10)
        layers.append((_layer_rgba(width, r, (96, 120, 90) if mood == "day" else cols[3]), 1.0))
    return sky, layers


def _moon_stars(img, t, mood):
    if mood != "night":
        return
    rng = np.random.default_rng(11)
    for _ in range(120):
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.45)
        tw = 0.6 + 0.4 * math.sin(t * rng.uniform(1, 3) + rng.uniform(0, 6))
        c = int(200 * tw)
        cv2.circle(img, (int(x), int(y)), max(1, px(2)), (c, c, c), -1, cv2.LINE_AA)
    cv2.circle(img, (int(W * 0.8), int(H * 0.18)), px(60), (238, 232, 206), -1, cv2.LINE_AA)
    cv2.circle(img, (int(W * 0.8) + px(22), int(H * 0.18) - px(10)), px(56), SKIES["night"][0], -1, cv2.LINE_AA)


def render_background(kind, mood, t, drift=1.0):
    sky, layers = background_layers(kind, mood)
    img = sky.copy()
    if kind not in ("hall", "store", "exchange", "office", "gamer_room", "stage", "neon", "neon_road", "cinema", "xmas_room", "palace", "space", "yamuna", "garden", "fort", "himalaya", "roopkund", "lakeshore",
                    "mohenjo", "indus_city", "greatbath", "dig", "clay_desk", "ai_lab"):
        img = img.astype(np.uint8)
        _moon_stars(img, t, mood)
        img = img.astype(np.float32)
    for rgba, par in layers:
        off = -((t * px(14) * par * drift) % (rgba.shape[1] - W))
        alpha_blit(img, rgba, off, 0)
    if kind == "yamuna":
        from .mughal import water_shimmer
        img = np.clip(img, 0, 255).astype(np.uint8)
        water_shimmer(img, t, mood)
        img = img.astype(np.float32)
    return img


# --------------------------------------------------------------------------
# Characters (paper puppets)
# --------------------------------------------------------------------------
SKIN = [(224, 182, 150), (206, 160, 124), (190, 142, 108)]

CHAR_STYLES = {
    "priest": dict(coat=(30, 28, 32), long=True, hat="kamilavka", beard=(230, 228, 220), collar=(240, 240, 240)),
    "politician": dict(coat=(70, 72, 80), tie=(150, 40, 40), hat="fedora", mustache=True),
    "soldier_hu": dict(coat=(104, 110, 76), hat="helmet", rifle=True, belt=(70, 50, 36)),
    "officer_hu": dict(coat=(104, 110, 76), hat="peaked", belt=(70, 50, 36), mustache=True),
    "sich": dict(coat=(60, 76, 60), hat="mazepynka", rifle=True, armband=True, belt=(60, 44, 30)),
    "student": dict(coat=(90, 70, 56), hat="cap", scarf=(38, 92, 170)),
    "villager_m": dict(coat=(236, 230, 214), vest=(120, 40, 34), hat="fedora", mustache=True),
    "villager_f": dict(coat=(236, 230, 214), skirt=(170, 50, 46), scarf_head=(200, 140, 40)),
    "soviet": dict(coat=(110, 100, 70), hat="pilotka", rifle=True, belt=(70, 50, 36)),
    "diplomat": dict(coat=(36, 36, 44), tie=(40, 40, 40), hat="none", glasses=True),
    # 1869 New York
    "financier": dict(coat=(28, 28, 34), tie=(40, 40, 40), hat="tophat", beard=(44, 34, 30)),
    "fisk": dict(coat=(110, 50, 46), vest=(200, 160, 70), hat="tophat", mustache=True),
    "president": dict(coat=(34, 38, 58), tie=(30, 30, 30), hat="none", beard=(110, 76, 50), hair=(110, 76, 50)),
    "broker": dict(coat=(96, 84, 70), tie=(120, 40, 40), hat="bowler", mustache=True),
    # 1960s / today
    "police_us": dict(coat=(34, 52, 100), hat="police", belt=(30, 26, 24), badge=True),
    # Chaplin story (video 011): 1970s Switzerland, generic looks only (no real-person likeness)
    "police_eu": dict(coat=(60, 70, 64), hat="police", belt=(30, 26, 24), badge=True),
    "widow": dict(coat=(30, 30, 34), skirt=(26, 26, 30), hair=(40, 30, 26), long_hair=True),
    "mechanic": dict(coat=(70, 80, 100), hat="none", hair=(60, 44, 30), belt=(40, 34, 30)),
    "mechanic_b": dict(coat=(90, 70, 50), hat="none", hair=(30, 26, 24), mustache=(30, 26, 24)),
    "reporter": dict(coat=(120, 96, 70), tie=(38, 92, 170), hat="fedora", glasses=True),
    "shopper_m": dict(coat=(46, 104, 150), hat="none", hair=(50, 36, 30), bag=(196, 52, 44)),
    "shopper_f": dict(coat=(190, 70, 110), skirt=(60, 60, 90), hair=(70, 44, 30), long_hair=True, bag=(238, 190, 52)),
    "worker": dict(coat=(150, 150, 150), vest=(38, 92, 170), hat="none", hair=(30, 24, 22), tag=True),
    # game world (original characters, NOT any game's real characters)
    "developer": dict(coat=(90, 96, 110), hat="none", hair=(40, 30, 26), glasses=True, beard=(40, 30, 26), tag=True),
    "dev_f": dict(coat=(60, 140, 130), skirt=(40, 40, 60), hair=(30, 22, 20), long_hair=True, glasses=True, tag=True),
    "gamer": dict(coat=(200, 50, 60), hat="headset", hair=(30, 24, 20)),
    "gamer_f": dict(coat=(120, 70, 200), skirt=(30, 30, 50), hat="headset", hair=(90, 50, 30), long_hair=True),
    "exec": dict(coat=(26, 34, 60), tie=(196, 52, 44), hat="none", hair=(170, 170, 170), glasses=True),
    "hacker": dict(coat=(70, 74, 90), hat="hood"),
    "fan_m": dict(coat=(38, 92, 170), hat="cap", hair=(30, 24, 20)),
    "fan_f": dict(coat=(238, 120, 60), skirt=(40, 40, 60), hair=(40, 26, 20), long_hair=True),
    # Himalaya border (neutral: two uniform colours, no national symbols)
    "soldier_in": dict(coat=(108, 116, 74), hat="helmet", belt=(70, 50, 36)),
    "officer_in": dict(coat=(108, 116, 74), hat="peaked", belt=(70, 50, 36), mustache=True),
    "soldier_cn": dict(coat=(64, 86, 70), hat="ushanka", belt=(40, 36, 30)),
    "explorer": dict(coat=(150, 110, 70), long=True, hat="pagri", beard=(40, 30, 26), belt=(90, 60, 40)),
    # mystery silhouettes (for story characters we must not draw, e.g. a game's leads)
    "shadow_m": dict(coat=(16, 14, 22), hat="none", hair=(16, 14, 22), silhouette=True),
    "shadow_f": dict(coat=(16, 14, 22), skirt=(16, 14, 22), hair=(16, 14, 22), long_hair=True, silhouette=True),
    "shadow_gold": dict(coat=(16, 14, 22), hat="none", hair=(16, 14, 22), silhouette=True, rim=(255, 200, 60)),
    # comics + film business (paper puppets, generic looks)
    "publisher": dict(coat=(84, 70, 60), tie=(150, 40, 40), hat="fedora", glasses=True),
    "artist": dict(coat=(236, 230, 214), vest=(90, 70, 56), hat="none", hair=(40, 30, 26), glasses=True),
    "lawyer": dict(coat=(40, 40, 48), tie=(90, 30, 40), hat="none", hair=(70, 60, 50), glasses=True, bag=(90, 60, 40)),
    "banker": dict(coat=(30, 34, 46), vest=(120, 120, 130), tie=(38, 92, 170), hat="none", hair=(120, 110, 100)),
    "producer": dict(coat=(110, 40, 50), hat="none", hair=(40, 30, 26), glasses=True, beard=(60, 50, 44)),
    "fixer": dict(coat=(60, 66, 80), tie=(238, 190, 52), hat="none", hair=(30, 24, 22)),
    "film_boss": dict(coat=(26, 34, 60), tie=(40, 40, 40), hat="none", hair=(200, 200, 200), glasses=True),
    "tech_ceo": dict(coat=(18, 18, 20), hat="none", hair=(120, 110, 100), glasses=True),
    "capper": dict(coat=(50, 50, 56), hat="cap", hair=(40, 30, 26), glasses=True),
    # Christmas / Santa story (public-domain folk figures, own paper style)
    "santa": dict(coat=(196, 36, 40), hat="santa", beard=(250, 250, 248), big_beard=True, belt=(24, 22, 26), fur=(250, 250, 248), boots=True),
    "santa_tan": dict(coat=(140, 100, 64), hat="furcap", beard=(250, 250, 248), big_beard=True, belt=(60, 40, 30), fur=(236, 226, 206), boots=True),
    "bishop": dict(coat=(168, 36, 44), long=True, hat="mitre", beard=(240, 240, 236), big_beard=True, collar=(240, 226, 170), staff=True),
    "sailor": dict(coat=(40, 58, 104), hat="sailor", beard=(60, 44, 34), hair=(60, 44, 34)),
    "poor_father": dict(coat=(116, 100, 80), long=True, hat="none", hair=(150, 146, 140), beard=(150, 146, 140)),
    "daughter": dict(coat=(150, 120, 160), skirt=(110, 84, 120), hair=(60, 40, 30), long_hair=True),
    "child_m": dict(coat=(40, 120, 180), hat="none", hair=(50, 36, 28)),
    "child_f": dict(coat=(220, 110, 140), skirt=(170, 70, 100), hair=(70, 46, 30), long_hair=True),
    "roman": dict(coat=(236, 230, 214), long=True, hat="none", hair=(60, 50, 40), collar=(160, 40, 40)),
    "reformer": dict(coat=(28, 26, 30), long=True, hat="beret", hair=(70, 50, 40), collar=(240, 240, 240)),
    "poet": dict(coat=(50, 70, 60), tie=(240, 240, 236), hat="none", hair=(150, 146, 140)),
    "soldier_union": dict(coat=(44, 56, 104), hat="peaked", belt=(40, 34, 30)),
    "colonel": dict(coat=(64, 84, 120), tie=(30, 30, 36), hat="police", badge=True),
    "postal": dict(coat=(40, 80, 160), tie=(240, 240, 240), hat="cap", hair=(60, 40, 30), bag=(120, 80, 50)),
    # Koh-i-Noor story (paper kings, generic looks)
    "mughal": dict(coat=(236, 226, 196), long=True, hat="turban", turban=(250, 246, 236), jewel=True, beard=(40, 30, 26), belt=(200, 160, 60), collar=(200, 160, 60)),
    "nadir": dict(coat=(150, 40, 40), long=True, hat="kulah", beard=(30, 24, 22), belt=(200, 160, 60), sword=True),
    "afghan_king": dict(coat=(40, 90, 70), long=True, hat="turban", turban=(236, 226, 206), beard=(30, 24, 22), belt=(200, 160, 60)),
    "shuja": dict(coat=(70, 60, 90), long=True, hat="turban", turban=(200, 190, 210), beard=(50, 40, 34)),
    "begum": dict(coat=(140, 50, 90), skirt=(110, 40, 70), hair=(30, 24, 22), long_hair=True, collar=(200, 160, 60)),
    "sikh_king": dict(coat=(236, 200, 80), long=True, hat="turban", turban=(240, 150, 40), jewel=True, beard=(236, 236, 230), belt=(150, 40, 40)),
    "boy_king": dict(coat=(240, 236, 220), hat="turban", turban=(230, 130, 40), jewel=True, belt=(200, 160, 60)),
    "queen": dict(coat=(40, 40, 60), skirt=(30, 30, 48), hair=(80, 60, 44), long_hair=True, hat="tiara", collar=(240, 240, 240)),
    "redcoat": dict(coat=(180, 30, 36), hat="shako", belt=(240, 240, 240)),
    "company_man": dict(coat=(40, 40, 48), vest=(220, 210, 190), hat="tophat", hair=(120, 100, 80), beard=(120, 100, 80)),
    # Kaala Taj story (video 012): generic paper looks, no real-person likeness
    "mughal_old": dict(coat=(236, 226, 196), long=True, hat="turban", turban=(250, 246, 236), jewel=True, beard=(236, 236, 230), belt=(200, 160, 60), collar=(200, 160, 60)),
    "prince": dict(coat=(54, 70, 52), long=True, hat="turban", turban=(220, 200, 150), jewel=True, beard=(24, 20, 18), belt=(200, 160, 60), sword=True),
    "traveller": dict(coat=(110, 70, 42), long=True, hat="cavalier", hair=(120, 86, 56), mustache=(110, 76, 50), collar=(236, 230, 214)),
    "mason": dict(coat=(236, 230, 214), hat="pagri", mustache=(30, 24, 20), belt=(150, 110, 70)),
    "architect": dict(coat=(200, 180, 140), long=True, hat="turban", turban=(170, 60, 56), beard=(60, 50, 40), belt=(120, 80, 50)),
    "archaeologist": dict(coat=(176, 156, 110), hat="fedora", hair=(40, 30, 26), glasses=True, belt=(90, 70, 50)),
    "guide": dict(coat=(60, 90, 120), hat="none", hair=(26, 22, 20), mustache=(26, 22, 20), tag=True),
    # Roopkund story (video 013)
    "ranger": dict(coat=(126, 118, 76), hat="fedora", mustache=(30, 24, 20), belt=(80, 56, 36), hair=(30, 24, 20)),
    "scientist": dict(coat=(244, 244, 240), long=True, hat="none", hair=(40, 30, 26), glasses=True),
    "scientist_f": dict(coat=(244, 244, 240), skirt=(60, 70, 90), hat="none", hair=(30, 22, 20), long_hair=True, glasses=True),
    "pilgrim": dict(coat=(236, 226, 200), hat="pagri", mustache=(40, 30, 26), belt=(200, 120, 40)),
    "raja": dict(coat=(150, 40, 40), long=True, hat="turban", turban=(240, 190, 80), jewel=True, mustache=(30, 24, 20), belt=(220, 180, 70), sword=True),
    "trekker": dict(coat=(220, 80, 50), hat="cap", hair=(30, 24, 20)),
    # Indus script story (video 014)
    "indus_m": dict(coat=(238, 222, 188), long=True, hat="none", hair=(30, 22, 18), beard=(30, 22, 18), belt=(170, 80, 50)),
    "indus_f": dict(coat=(196, 88, 54), skirt=(178, 72, 46), hair=(24, 18, 16), long_hair=True, scarf=(240, 196, 100)),
    "indus_trader": dict(coat=(60, 104, 110), long=True, hat="pagri", beard=(30, 22, 18), belt=(220, 170, 80)),
    "akkadian": dict(coat=(150, 96, 60), long=True, hat="none", hair=(26, 20, 18), beard=(26, 20, 18), collar=(230, 200, 140), belt=(230, 200, 140)),
    "coder": dict(coat=(40, 54, 70), hat="none", hair=(24, 20, 18), glasses=True, beard=(24, 20, 18)),
    "professor": dict(coat=(96, 70, 52), vest=(210, 196, 166), hat="none", hair=(150, 146, 140), glasses=True),
    "jeweller": dict(coat=(90, 80, 70), vest=(200, 190, 170), hat="none", hair=(120, 110, 100), glasses=True),
    # Calendar story
    "caesar": dict(coat=(240, 236, 226), long=True, hat="laurel", hair=(60, 50, 40), collar=(160, 30, 40), belt=(160, 30, 40)),
    "pope": dict(coat=(246, 244, 238), long=True, hat="zucchetto", hair=(200, 200, 200), collar=(200, 160, 60), belt=(200, 160, 60)),
    "astronomer": dict(coat=(30, 30, 36), long=True, hat="none", hair=(120, 110, 100), beard=(120, 110, 100), glasses=True),
    "georgian": dict(coat=(70, 40, 60), vest=(230, 220, 190), hat="tricorn", hair=(240, 240, 240)),
    "georgian_f": dict(coat=(110, 130, 170), skirt=(90, 110, 150), hair=(150, 110, 70), long_hair=True),
    "office_worker": dict(coat=(70, 90, 120), tie=(160, 40, 40), hat="none", hair=(40, 30, 26)),
    # Drama-fans story (video 010): everyday South Asian viewers, generic looks
    "viewer_m": dict(coat=(236, 230, 214), long=True, hat="none", hair=(30, 24, 20), mustache=(30, 24, 20)),
    "viewer_f": dict(coat=(170, 50, 80), skirt=(150, 40, 70), hair=(26, 20, 18), long_hair=True, scarf=(240, 200, 90)),
    "aunty": dict(coat=(60, 120, 110), skirt=(50, 100, 95), hair=(60, 54, 50), long_hair=True, scarf_head=(236, 226, 206), glasses=True),
    "uncle": dict(coat=(120, 100, 80), long=True, hat="none", hair=(200, 200, 196), mustache=(200, 200, 196), glasses=True),
    "youth_m": dict(coat=(40, 60, 90), hat="none", hair=(24, 20, 18)),
    "youth_f": dict(coat=(240, 200, 90), skirt=(60, 80, 120), hair=(30, 24, 20), long_hair=True),
    # ORIGINAL paper superheroes (owner rule: never a real company's hero)
    "hero_a": dict(coat=(20, 140, 140), hat="none", hair=(30, 24, 20), cape=(232, 122, 40), mask=(232, 122, 40), belt=(238, 190, 52)),
    "hero_b": dict(coat=(110, 60, 150), hat="none", hair=(60, 40, 30), cape=(236, 186, 52), mask=(236, 186, 52), belt=(60, 40, 90)),
    "hero_c": dict(coat=(150, 160, 172), hat="none", hair=(20, 18, 16), cape=(30, 150, 150), mask=(30, 150, 150), belt=(40, 40, 50), long_hair=True),
}


def _outline(rgb):
    return tuple(int(c * 0.6) for c in rgb)


@lru_cache(maxsize=64)
def character_sprite(kind, height=440, seed=0):
    st = CHAR_STYLES[kind]
    hpx = px(height)
    s = hpx / 440.0
    Wc, Hc = int(260 * s), int(480 * s)
    img = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed + len(kind))
    skin = SKIN[int(rng.integers(0, 3))]
    cx = Wc / 2
    coat = st["coat"]
    ol = _outline(coat)
    lw = max(1, int(3 * s))
    top = 150 * s  # shoulders

    def P(*pts):
        return [(cx + x * s, y * s) for x, y in pts]

    # cape (drawn first, behind everything)
    if st.get("cape"):
        cp = st["cape"]
        d.polygon(P((-58, 150), (58, 150), (96, 455), (40, 440), (0, 458), (-40, 440), (-96, 455)),
                  fill=cp, outline=_outline(cp), width=lw)
    # legs
    if st.get("long"):
        d.polygon(P((-62, 150), (62, 150), (78, 470), (-78, 470)), fill=coat, outline=ol, width=lw)
    elif st.get("skirt"):
        d.polygon(P((-20, 380), (-6, 380), (-8, 470), (-24, 470)), fill=(60, 44, 36))
        d.polygon(P((6, 380), (20, 380), (24, 470), (8, 470)), fill=(60, 44, 36))
        d.polygon(P((-56, 260), (56, 260), (84, 400), (-84, 400)), fill=st["skirt"], outline=_outline(st["skirt"]), width=lw)
        d.line(P((-80, 385), (80, 385)), fill=(240, 220, 120), width=int(6 * s))
    else:
        pants = tuple(int(c * 0.75) for c in coat)
        d.polygon(P((-46, 290), (-4, 290), (-10, 462), (-44, 462)), fill=pants, outline=_outline(pants), width=lw)
        d.polygon(P((4, 290), (46, 290), (44, 462), (10, 462)), fill=pants, outline=_outline(pants), width=lw)
        d.rounded_rectangle(P((-50, 452), (-4, 472)), radius=int(6 * s), fill=(36, 28, 24))
        d.rounded_rectangle(P((4, 452), (50, 472)), radius=int(6 * s), fill=(36, 28, 24))
    # torso
    torso = coat
    d.polygon(P((-60, 150), (60, 150), (54, 300), (-54, 300)), fill=torso, outline=ol, width=lw)
    if st.get("vest"):
        d.polygon(P((-56, 160), (-14, 160), (-14, 290), (-52, 290)), fill=st["vest"])
        d.polygon(P((56, 160), (14, 160), (14, 290), (52, 290)), fill=st["vest"])
    if st.get("collar"):
        d.rectangle(P((-12, 150), (12, 162)), fill=st["collar"])
    if st.get("tie"):
        d.polygon(P((-16, 150), (16, 150), (0, 180)), fill=(240, 240, 240))
        d.polygon(P((-6, 156), (6, 156), (9, 230), (0, 242), (-9, 230)), fill=st["tie"])
    if st.get("belt"):
        d.rectangle(P((-56, 262), (56, 276)), fill=st["belt"])
        d.rectangle(P((-8, 262), (8, 276)), fill=(200, 170, 90))
    if st.get("scarf"):
        d.polygon(P((-34, 146), (34, 146), (30, 170), (-30, 170)), fill=st["scarf"])
        d.polygon(P((10, 160), (30, 160), (26, 230), (12, 226)), fill=st["scarf"])
    # arms
    sleeve = coat if not st.get("vest") else st["coat"]
    d.polygon(P((-60, 152), (-80, 160), (-90, 290), (-68, 292), (-58, 190)), fill=sleeve, outline=_outline(sleeve), width=lw)
    d.polygon(P((60, 152), (80, 160), (90, 290), (68, 292), (58, 190)), fill=sleeve, outline=_outline(sleeve), width=lw)
    d.ellipse(P((-92, 284), (-66, 310)), fill=skin)
    d.ellipse(P((66, 284), (92, 310)), fill=skin)
    if st.get("armband"):
        d.rectangle(P((-88, 200), (-62, 212)), fill=(38, 92, 170))
        d.rectangle(P((-88, 212), (-62, 224)), fill=(238, 190, 52))
    if st.get("rifle"):
        d.line(P((96, 120), (70, 330)), fill=(92, 62, 40), width=int(12 * s))
        d.line(P((97, 112), (101, 70)), fill=(170, 170, 170), width=int(4 * s))
    if st.get("long_hair"):
        d.rounded_rectangle(P((-50, 50), (50, 180)), radius=int(30 * s), fill=st["hair"])
    if st.get("bag"):
        b = st["bag"]
        d.arc(P((62, 270), (96, 320)), 180, 360, fill=_outline(b), width=int(5 * s))
        d.rectangle(P((56, 296), (104, 360)), fill=b, outline=_outline(b), width=lw)
    if st.get("fur"):
        fc = st["fur"]
        d.rectangle(P((-62, 300), (62, 318)), fill=fc)
        d.rectangle(P((-8, 152), (8, 300)), fill=fc)
        d.ellipse(P((-94, 280), (-64, 296)), fill=fc)
        d.ellipse(P((64, 280), (94, 296)), fill=fc)
    if st.get("boots"):
        d.rounded_rectangle(P((-50, 430), (-6, 462)), radius=int(8 * s), fill=(24, 22, 26))
        d.rounded_rectangle(P((6, 430), (50, 462)), radius=int(8 * s), fill=(24, 22, 26))
    if st.get("staff"):
        d.line(P((-100, 300), (-100, 20)), fill=(200, 160, 60), width=int(9 * s))
        d.arc(P((-130, 0), (-80, 50)), 180, 360, fill=(200, 160, 60), width=int(9 * s))
    if st.get("badge"):
        d.polygon(P((-36, 180), (-22, 180), (-22, 196), (-29, 204), (-36, 196)), fill=(238, 190, 52))
    if st.get("tag"):
        d.rectangle(P((-40, 180), (-14, 194)), fill=(250, 246, 236))
    # neck + head
    d.rectangle(P((-12, 128), (12, 152)), fill=skin)
    d.ellipse(P((-44, 46), (44, 140)), fill=skin, outline=_outline(skin), width=lw)
    # face
    eye = (30, 24, 22)
    d.ellipse(P((-22, 84), (-12, 96)), fill=eye)
    d.ellipse(P((12, 84), (22, 96)), fill=eye)
    d.line(P((-26, 76), (-10, 74)), fill=eye, width=int(4 * s))
    d.line(P((10, 74), (26, 76)), fill=eye, width=int(4 * s))
    if st.get("mask"):
        d.rounded_rectangle(P((-42, 76), (42, 104)), radius=int(12 * s), fill=st["mask"])
        d.ellipse(P((-26, 82), (-8, 98)), fill=(250, 250, 250))
        d.ellipse(P((8, 82), (26, 98)), fill=(250, 250, 250))
        d.ellipse(P((-20, 86), (-13, 94)), fill=eye)
        d.ellipse(P((13, 86), (20, 94)), fill=eye)
    if st.get("glasses"):
        d.ellipse(P((-28, 80), (-6, 100)), outline=eye, width=int(3 * s))
        d.ellipse(P((6, 80), (28, 100)), outline=eye, width=int(3 * s))
    if st.get("beard"):
        d.polygon(P((-42, 100), (42, 100), (30, 150), (0, 168), (-30, 150)), fill=st["beard"])
        d.ellipse(P((-12, 112), (12, 122)), fill=(150, 90, 80))
    else:
        d.line(P((-10, 120), (10, 120)), fill=(150, 80, 70), width=int(4 * s))
    if st.get("big_beard"):
        bc = st["beard"]
        d.polygon(P((-46, 96), (46, 96), (44, 160), (20, 205), (0, 214), (-20, 205), (-44, 160)), fill=bc, outline=_outline(bc), width=lw)
        d.polygon(P((-26, 108), (0, 102), (26, 108), (14, 118), (-14, 118)), fill=bc)
        d.ellipse(P((-10, 112), (10, 122)), fill=(170, 80, 80))
    if st.get("mustache"):
        d.polygon(P((-20, 108), (20, 108), (14, 116), (-14, 116)), fill=(60, 44, 36))
    if st.get("hair") and st.get("hat", "none") == "none":
        d.chord(P((-46, 40), (46, 112)), 180, 360, fill=st["hair"])
    # hats
    hat = st.get("hat")
    if hat == "kamilavka":
        d.rectangle(P((-40, 30), (40, 66)), fill=(24, 22, 26))
        d.ellipse(P((-40, 22), (40, 40)), fill=(36, 34, 40))
    elif hat == "fedora":
        hc = (60, 50, 44) if kind != "politician" else (40, 40, 46)
        d.ellipse(P((-62, 52), (62, 70)), fill=hc)
        d.rounded_rectangle(P((-38, 18), (38, 62)), radius=int(14 * s), fill=hc)
        d.rectangle(P((-38, 48), (38, 56)), fill=(30, 26, 24))
    elif hat == "helmet":
        d.chord(P((-52, 30), (52, 120)), 180, 360, fill=(84, 92, 60), outline=(50, 56, 36), width=lw)
        d.rectangle(P((-56, 72), (56, 80)), fill=(70, 76, 50))
    elif hat == "peaked":
        d.ellipse(P((-46, 34), (46, 64)), fill=(96, 102, 70))
        d.rectangle(P((-40, 50), (40, 66)), fill=(70, 50, 40))
        d.chord(P((-30, 58), (30, 80)), 0, 180, fill=(30, 26, 24))
    elif hat == "mazepynka":
        d.polygon(P((-42, 70), (42, 70), (36, 34), (0, 22), (-36, 34)), fill=(52, 66, 50))
        d.polygon(P((-6, 30), (6, 30), (4, 50), (-4, 50)), fill=(238, 190, 52))
    elif hat == "cap":
        d.chord(P((-44, 34), (44, 100)), 180, 360, fill=(70, 60, 50))
        d.polygon(P((10, 64), (60, 70), (10, 74)), fill=(50, 42, 36))
    elif hat == "headset":
        d.chord(P((-46, 40), (46, 112)), 180, 360, fill=st.get("hair", (30, 24, 20)))
        d.arc(P((-50, 36), (50, 120)), 180, 360, fill=(20, 20, 24), width=int(9 * s))
        d.rounded_rectangle(P((-58, 82), (-40, 118)), radius=int(6 * s), fill=(220, 50, 70))
        d.rounded_rectangle(P((40, 82), (58, 118)), radius=int(6 * s), fill=(220, 50, 70))
        d.line(P((-48, 112), (-20, 132)), fill=(20, 20, 24), width=int(4 * s))
    elif hat == "hood":
        d.chord(P((-56, 30), (56, 150)), 160, 380, fill=(56, 60, 74))
        d.polygon(P((-56, 92), (-44, 150), (-36, 92)), fill=(56, 60, 74))
        d.polygon(P((56, 92), (44, 150), (36, 92)), fill=(56, 60, 74))
    elif hat == "ushanka":
        d.ellipse(P((-50, 30), (50, 92)), fill=(70, 84, 64))
        d.rectangle(P((-50, 66), (50, 80)), fill=(150, 130, 100))
        d.rounded_rectangle(P((-58, 74), (-40, 120)), radius=int(6 * s), fill=(150, 130, 100))
        d.rounded_rectangle(P((40, 74), (58, 120)), radius=int(6 * s), fill=(150, 130, 100))
    elif hat == "laurel":
        for k in range(9):
            a = math.radians(195 + k * 150 / 8)
            lx, ly = 50 * math.cos(a), 66 + 34 * math.sin(a)
            d.ellipse(P((lx - 11, ly - 7), (lx + 11, ly + 7)), fill=(80, 140, 60), outline=(50, 100, 40))
    elif hat == "zucchetto":
        d.chord(P((-34, 34), (34, 74)), 180, 360, fill=(250, 250, 250), outline=(200, 200, 200))
    elif hat == "tricorn":
        d.polygon(P((-60, 58), (60, 58), (40, 24), (0, 36), (-40, 24)), fill=(30, 26, 30))
    elif hat == "turban":
        tc = st.get("turban", (236, 226, 206))
        d.ellipse(P((-56, 22), (56, 96)), fill=tc, outline=_outline(tc), width=lw)
        for k in range(3):
            d.arc(P((-52, 30 + k * 12), (52, 92 + k * 6)), 200, 340, fill=_outline(tc), width=int(3 * s))
        if st.get("jewel"):
            d.ellipse(P((-12, 36), (12, 60)), fill=(230, 240, 255), outline=(200, 160, 60), width=int(4 * s))
            d.line(P((0, 36), (8, 4)), fill=(250, 250, 250), width=int(5 * s))
    elif hat == "cavalier":
        d.ellipse(P((-74, 52), (74, 72)), fill=(40, 30, 26))
        d.chord(P((-42, 22), (42, 86)), 180, 360, fill=(48, 36, 30))
        d.rectangle(P((-42, 50), (42, 58)), fill=(150, 40, 40))
        d.ellipse(P((20, 4), (74, 40)), fill=(236, 230, 214))
    elif hat == "kulah":
        d.polygon(P((-44, 70), (44, 70), (30, -10), (0, -30), (-30, -10)), fill=(40, 30, 30), outline=(200, 160, 60), width=lw)
        d.rounded_rectangle(P((-50, 58), (50, 78)), radius=int(8 * s), fill=(200, 160, 60))
    elif hat == "tiara":
        d.polygon(P((-36, 54), (36, 54), (30, 30), (16, 44), (0, 22), (-16, 44), (-30, 30)), fill=(230, 200, 80), outline=(160, 120, 30))
    elif hat == "shako":
        d.rectangle(P((-36, 6), (36, 64)), fill=(24, 24, 30))
        d.rectangle(P((-42, 58), (42, 70)), fill=(24, 24, 30))
        d.ellipse(P((-8, 14), (8, 30)), fill=(230, 200, 80))
    elif hat == "pagri":
        d.ellipse(P((-52, 34), (52, 92)), fill=(230, 220, 200))
        for k in range(3):
            d.arc(P((-50, 40 + k * 12), (50, 96 + k * 6)), 200, 340, fill=(200, 188, 166), width=int(4 * s))
    elif hat == "tophat":
        d.ellipse(P((-58, 52), (58, 68)), fill=(20, 20, 24))
        d.rectangle(P((-36, -10), (36, 60)), fill=(24, 24, 28))
        d.rectangle(P((-36, 44), (36, 52)), fill=(120, 40, 40))
    elif hat == "bowler":
        d.ellipse(P((-56, 54), (56, 68)), fill=(40, 34, 30))
        d.chord(P((-40, 18), (40, 96)), 180, 360, fill=(46, 40, 34))
    elif hat == "police":
        d.ellipse(P((-48, 30), (48, 60)), fill=(30, 46, 90))
        d.rectangle(P((-40, 46), (40, 66)), fill=(24, 24, 30))
        d.chord(P((-32, 58), (32, 80)), 0, 180, fill=(14, 14, 16))
        d.ellipse(P((-7, 40), (7, 54)), fill=(238, 190, 52))
    elif hat == "santa":
        d.polygon(P((-46, 66), (46, 66), (20, 10), (70, 30), (84, 52)), fill=(196, 36, 40), outline=_outline((196, 36, 40)), width=lw)
        d.rounded_rectangle(P((-52, 56), (52, 80)), radius=int(10 * s), fill=(250, 250, 248))
        d.ellipse(P((74, 40), (100, 66)), fill=(250, 250, 248))
    elif hat == "furcap":
        d.chord(P((-48, 26), (48, 100)), 180, 360, fill=(110, 76, 50))
        d.rounded_rectangle(P((-52, 56), (52, 76)), radius=int(10 * s), fill=(236, 226, 206))
    elif hat == "mitre":
        d.polygon(P((-38, 70), (38, 70), (34, 10), (0, -34), (-34, 10)), fill=(244, 238, 224), outline=(200, 160, 60), width=lw)
        d.line(P((0, -30), (0, 68)), fill=(200, 160, 60), width=int(7 * s))
        d.line(P((-30, 30), (30, 30)), fill=(200, 160, 60), width=int(7 * s))
    elif hat == "sailor":
        d.ellipse(P((-48, 46), (48, 70)), fill=(240, 240, 240))
        d.rectangle(P((-36, 40), (36, 62)), fill=(240, 240, 240))
        d.rectangle(P((-36, 56), (36, 64)), fill=(30, 40, 80))
    elif hat == "beret":
        d.ellipse(P((-52, 34), (52, 70)), fill=(24, 22, 26))
    elif hat == "pilotka":
        d.polygon(P((-44, 66), (44, 66), (30, 40), (-30, 40)), fill=(110, 100, 70))
        d.ellipse(P((-6, 46), (6, 58)), fill=(200, 40, 40))
    if st.get("scarf_head"):
        d.chord(P((-50, 36), (50, 130)), 160, 380, fill=st["scarf_head"])
        d.polygon(P((-46, 96), (-30, 150), (-56, 150)), fill=st["scarf_head"])
    # drop shadow
    arr = np.array(img)
    if st.get("silhouette"):  # pure dark shape with a neon rim: mystery character
        arr[..., :3] = (16, 12, 24)
        edge = cv2.dilate(arr[..., 3], np.ones((5, 5), np.uint8)) - arr[..., 3]
        rim = np.zeros_like(arr)
        rc = st.get("rim", (255, 70, 160))
        rim[..., 0], rim[..., 1], rim[..., 2], rim[..., 3] = rc[0], rc[1], rc[2], edge
        arr = np.where(edge[..., None] > 0, rim, arr)
    a = arr[..., 3].astype(np.float32)
    sh = cv2.GaussianBlur(a, (0, 0), 6 * s)
    out = np.zeros((Hc + int(20 * s), Wc + int(20 * s), 4), np.uint8)
    out[int(10 * s):int(10 * s) + Hc, int(14 * s):int(14 * s) + Wc, 3] = (sh * 0.45).astype(np.uint8)
    alpha_blit_rgba(out, arr, 0, 0)
    return out


def alpha_blit_rgba(dst, src, x, y):
    h, w = src.shape[:2]
    region = dst[y:y + h, x:x + w].astype(np.float32)
    sa = src[..., 3:4].astype(np.float32) / 255
    da = region[..., 3:4] / 255
    oa = sa + da * (1 - sa)
    rgb = (src[..., :3] * sa + region[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
    dst[y:y + h, x:x + w, :3] = rgb.astype(np.uint8)
    dst[y:y + h, x:x + w, 3] = (oa[..., 0] * 255).astype(np.uint8)


def _transform(sprite, flip, angle, sy):
    spr = sprite[:, ::-1] if flip else sprite
    if abs(angle) < 0.05 and abs(sy - 1) < 0.003:
        return spr
    h, w = spr.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h), angle, 1.0)
    M[1] *= sy
    M[1, 2] += h * (1 - sy)
    return cv2.warpAffine(spr, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def draw_character(img, c, t, p, dur):
    at = c.get("at", 0.0)
    until = c.get("until", 2.0)
    if p < at or p > until:
        return
    local = (p - at) * dur
    spr = character_sprite(c["type"], c.get("height", 440), c.get("seed", 0))
    ground = H * c.get("y", 0.86)
    x = W * c.get("x", 0.5)
    action = c.get("action", "idle")
    phase = c.get("seed", 0) * 1.7
    bob, ang, sy = 0.0, 0.0, 1.0
    if action == "march":
        x2 = W * c.get("x2", c.get("x", 0.5) + 0.5)
        x = lerp(x, x2, min(1.0, (p - at) / max(1e-6, min(until, 1.0) - at)))
        bob = abs(math.sin(local * 6 + phase)) * px(10)
        ang = math.sin(local * 6 + phase) * 3
    elif action == "talk":
        sy = 1 + 0.012 * math.sin(local * 9 + phase)
        ang = math.sin(local * 1.6 + phase) * 1.5
        bob = math.sin(local * 2 + phase) * px(3)
    elif action == "fear":
        ang = math.sin(local * 20) * 1.5
    elif action == "cheer":
        bob = abs(math.sin(local * 7 + phase)) * px(34)
        ang = math.sin(local * 7 + phase) * 4
    elif action == "shock":
        k = min(1.0, local / 0.25)
        sy = 1 + 0.12 * (1 - k) * math.sin(local * 40)
        ang = math.sin(local * 25) * 2 * (1 - k) - 3 * k
    elif action == "dig":   # bending down and up, like digging
        ang = 8 + math.sin(local * 5 + phase) * 9
        bob = -abs(math.sin(local * 5 + phase)) * px(14)
    elif action == "type":
        bob = abs(math.sin(local * 16 + phase)) * px(3)
        ang = math.sin(local * 3 + phase) * 0.8
    else:
        sy = 1 + 0.006 * math.sin(local * 2.2 + phase)
        ang = math.sin(local * 1.1 + phase) * 1.0
    enter = c.get("enter")
    if enter and local < 0.7:
        k = 1 - ease_out(local / 0.7)
        if enter == "left":
            x -= W * 0.6 * k
        elif enter == "right":
            x += W * 0.6 * k
        elif enter == "up":
            ground += H * 0.6 * k
    out_t = (until - p) * dur
    opacity = min(1.0, out_t / 0.4) if until < 1.5 else 1.0
    s = _transform(spr, c.get("flip", False), ang, sy)
    alpha_blit(img, s, x - s.shape[1] / 2, ground - s.shape[0] - bob + px(20), opacity)


# --------------------------------------------------------------------------
# Effects
# --------------------------------------------------------------------------
def fx_snow(img, t, n=140, seed=1):
    rng = np.random.default_rng(seed)
    xs, ys = rng.uniform(0, W, n), rng.uniform(0, H, n)
    sp, sz = rng.uniform(30, 90, n) * SCALE, rng.uniform(2, 5, n) * SCALE
    for i in range(n):
        y = (ys[i] + t * sp[i]) % H
        x = (xs[i] + math.sin(t + i) * px(20)) % W
        cv2.circle(img, (int(x), int(y)), max(1, int(sz[i])), (245, 245, 245), -1, cv2.LINE_AA)


def fx_smoke(img, t, n=10, seed=2):
    rng = np.random.default_rng(seed)
    q = 4
    mask = np.zeros((H // q, W // q), np.float32)
    for i in range(n):
        x0 = rng.uniform(0, W)
        life = (t * 0.15 + rng.uniform(0, 1)) % 1.0
        y = H * 0.8 - life * H * 0.7
        r = int((px(60) + life * px(160)) / q)
        cv2.circle(mask, (int((x0 + life * px(80)) / q), int(y / q)), r, 1.0 - 0.6 * life, -1)
    mask = cv2.GaussianBlur(mask, (0, 0), px(30) / q)
    mask = cv2.resize(mask, (W, H))[..., None] * 0.5
    smoke = np.array((80, 74, 70), np.float32)
    img[:] = (img.astype(np.float32) * (1 - mask) + smoke * mask).astype(np.uint8)


def fx_flash(img, t, seed=3):
    rng = np.random.default_rng(seed)
    times = rng.uniform(0, 60, 40)
    for k, t0 in enumerate(np.sort(times)):
        dt = t - t0 % 9
        if 0 <= dt < 0.5:
            x = rng.uniform(0.1, 0.9) * W
            y = H * rng.uniform(0.55, 0.7)
            r = int(px(140) * (1 - dt / 0.5) + px(30))
            over = img.copy()
            cv2.circle(over, (int(x), int(y)), r, (255, 200, 90), -1, cv2.LINE_AA)
            cv2.addWeighted(over, 0.6 * (1 - dt / 0.5), img, 1 - 0.6 * (1 - dt / 0.5), 0, img)


def fx_embers(img, t, n=60, seed=4):
    rng = np.random.default_rng(seed)
    xs = rng.uniform(0, W, n)
    sp = rng.uniform(40, 120, n) * SCALE
    for i in range(n):
        y = H - ((t * sp[i] + rng.uniform(0, H)) % H)
        x = xs[i] + math.sin(t * 2 + i) * px(30)
        cv2.circle(img, (int(x), int(y)), max(1, px(3)), (255, 160, 60), -1, cv2.LINE_AA)


def draw_flag(img, t, x, y, w, h, colors):
    """Waving flag with horizontal stripes, pole on the left."""
    cv2.line(img, (int(x), int(y - px(10))), (int(x), int(y + h * 3.2)), (70, 50, 36), px(10), cv2.LINE_AA)
    cols = 30
    n = len(colors)
    for i in range(cols):
        x0 = x + w * i / cols
        x1 = x + w * (i + 1) / cols
        wave0 = math.sin(t * 4 - i * 0.35) * px(10) * (i / cols)
        wave1 = math.sin(t * 4 - (i + 1) * 0.35) * px(10) * ((i + 1) / cols)
        shade = 0.88 + 0.12 * math.cos(t * 4 - i * 0.35)
        for k, c in enumerate(colors):
            c = color(c)
            y0 = y + h * k / n
            y1 = y + h * (k + 1) / n
            pts = np.array([(x0, y0 + wave0), (x1, y0 + wave1), (x1, y1 + wave1), (x0, y1 + wave0)])
            cv2.fillPoly(img, [np.round(pts * 8).astype(np.int32)],
                         tuple(int(v * shade) for v in c), cv2.LINE_AA, shift=3)


def _crowd(spec):
    """Expand {"crowd": {...}} into many characters (shoppers, brokers...)."""
    types = spec.get("type", ["shopper_m", "shopper_f"])
    if isinstance(types, str):
        types = [types]
    n = spec.get("n", 8)
    rng = np.random.default_rng(spec.get("seed", 5))
    out = []
    for i in range(n):
        x = spec.get("x0", 0.05) + (spec.get("x1", 0.95) - spec.get("x0", 0.05)) * (i + rng.uniform(-0.3, 0.3)) / max(1, n - 1)
        c = dict(type=types[i % len(types)], x=x, y=spec.get("y", 0.82) + rng.uniform(-0.03, 0.03),
                 height=int(spec.get("height", 300) * rng.uniform(0.9, 1.1)), seed=i + spec.get("seed", 5),
                 action=spec.get("action", "idle"), flip=bool(rng.random() < 0.5) if spec.get("action") != "march" else False,
                 at=spec.get("at", 0.0))
        if spec.get("action") == "march":
            c["x2"] = x + spec.get("dx", 0.4)
        out.append(c)
    return out


def draw_board(img, b, t, p, dur):
    """Animated price board: number runs from `from` to `to` (gold price, sale price...)."""
    at, until = b.get("at", 0.05), b.get("until", 0.85)
    if p < at - 0.02:
        return
    k = ease(min(1.0, max(0.0, (p - at) / max(1e-6, until - at))))
    v0, v1 = b.get("from", 100), b.get("to", 160)
    v = v0 + (v1 - v0) * k
    falling = v1 < v0
    col = color(b.get("color", "red" if falling else "green"))
    dec = b.get("decimals", 0)
    txt = f"{b.get('prefix', '$')}{v:,.{dec}f}{b.get('suffix', '')}"
    from .common import text_sprite
    lab = text_sprite(b.get("label", "GOLD"), 46, fnt="bold", fill="yellow", stroke=4)
    num = text_sprite(txt, b.get("size", 130), fnt="title", fill=col, stroke=6)
    cx, cy = W * b.get("x", 0.5), H * b.get("y", 0.45)
    alpha_blit(img, lab, cx - lab.shape[1] / 2, cy - num.shape[0] / 2 - lab.shape[0] + px(10))
    shake = math.sin(t * 40) * px(4) if 0.02 < k < 0.98 else 0
    alpha_blit(img, num, cx - num.shape[1] / 2 + shake, cy - num.shape[0] / 2)


def render_stage(scene, t, dur):
    p = t / max(dur, 1e-6)
    kind = scene.get("bg", "mountains")
    mood = scene.get("mood", "day")
    img = render_background(kind, mood, t, scene.get("drift", 1.0))
    img = np.clip(img, 0, 255).astype(np.uint8)
    fx = scene.get("fx", [])
    if "smoke" in fx:
        fx_smoke(img, t)
    if "flash" in fx:
        fx_flash(img, t)
    if scene.get("flag"):
        fl = scene["flag"]
        a = fl.get("at", 0)
        if p >= a:
            rise = ease_out((p - a) * dur / 1.5)
            fh = px(fl.get("h", 150))
            draw_flag(img, t, W * fl.get("x", 0.5), H * 0.12 + (1 - rise) * H * 0.3,
                      px(fl.get("w", 240)), fh, fl.get("colors", ["blue", "yellow"]))
    if scene.get("studios"):
        draw_studios(img, scene["studios"], t, p, dur)
    if scene.get("book"):
        draw_book(img, scene["book"], t, p, dur)
    if scene.get("board"):
        draw_board(img, scene["board"], t, p, dur)
    if scene.get("screen"):
        draw_screen(img, scene["screen"], t, p, dur)
    if any(scene.get(k) for k in ("ice", "bones", "procession", "timeline", "dna", "skull")):
        from . import himalaya as hm
        if scene.get("ice"):
            hm.draw_ice(img, scene["ice"], t, p, dur)
        for bo in (scene["bones"] if isinstance(scene.get("bones"), list) else ([scene["bones"]] if scene.get("bones") else [])):
            hm.draw_bones(img, bo, t, p, dur)
        if scene.get("procession"):
            hm.draw_procession(img, scene["procession"], t, p, dur)
        if scene.get("timeline"):
            hm.draw_timeline(img, scene["timeline"], t, p, dur)
        if scene.get("dna"):
            hm.draw_dna(img, scene["dna"], t, p, dur)
        if scene.get("skull"):
            hm.draw_skull(img, scene["skull"], t, p, dur)
    if any(scene.get(k) for k in ("taj", "bridge", "stones", "pool")):
        from . import mughal
        if scene.get("stones"):
            mughal.draw_stones(img, scene["stones"], t, p, dur)
        for tj in (scene["taj"] if isinstance(scene.get("taj"), list) else ([scene["taj"]] if scene.get("taj") else [])):
            mughal.draw_taj(img, tj, t, p, dur)
        if scene.get("bridge"):
            mughal.draw_bridge(img, scene["bridge"], t, p, dur)
        if scene.get("pool"):
            mughal.draw_pool(img, scene["pool"], t, p, dur)
    if any(scene.get(k) for k in ("seal", "signs", "signboard", "rosetta", "loco", "rollseal", "signcloud")):
        from . import indus
        indus.draw_all(img, scene, t, p, dur)
    chars = list(scene.get("chars", []))
    if scene.get("crowd"):
        chars += _crowd(scene["crowd"])
    for c in sorted(chars, key=lambda c: c.get("y", 0.86)):
        draw_character(img, c, t, p, dur)
    if scene.get("chase"):
        draw_chase(img, scene["chase"], t, p, dur)
    if scene.get("namecard"):
        draw_namecards(img, scene["namecard"], t, p, dur)
    if scene.get("sleigh"):
        draw_sleigh(img, scene["sleigh"], t, p, dur)
    if scene.get("gem"):
        draw_gem(img, scene["gem"], t, p, dur)
    if kind == "space":
        from .sky import twinkle
        twinkle(img, t)
    if scene.get("sunpath") or scene.get("orbit") or scene.get("globe") or scene.get("dayclock") or scene.get("openbook"):
        from . import sky
        if scene.get("sunpath"):
            sky.draw_sunpath(img, scene["sunpath"], t, p, dur)
        if scene.get("orbit"):
            sky.draw_orbit(img, scene["orbit"], t, p, dur)
        if scene.get("globe"):
            sky.draw_globe(img, scene["globe"], t, p, dur)
        if scene.get("dayclock"):
            sky.draw_dayclock(img, scene["dayclock"], t, p, dur)
        if scene.get("openbook"):
            sky.draw_openbook(img, scene["openbook"], t, p, dur)
    if any(scene.get(k) for k in ("reel", "coffin", "rotary", "booths", "intertitle")):
        from . import vintage
        for key, fn in (("reel", vintage.draw_reel), ("coffin", vintage.draw_coffin), ("rotary", vintage.draw_rotary),
                        ("booths", vintage.draw_booths)):
            if scene.get(key):
                fn(img, scene[key], t, p, dur)
    if scene.get("tv") or scene.get("tapes"):
        from . import media
        for tv in (scene["tv"] if isinstance(scene.get("tv"), list) else ([scene["tv"]] if scene.get("tv") else [])):
            media.draw_tv(img, tv, t, p, dur)
        if scene.get("tapes"):
            media.draw_tapes(img, scene["tapes"], t, p, dur)
    if scene.get("calendar"):
        for c in (scene["calendar"] if isinstance(scene["calendar"], list) else [scene["calendar"]]):
            draw_calendar(img, c, t, p, dur)
    if scene.get("items"):
        for it in (scene["items"] if isinstance(scene["items"], list) else [scene["items"]]):
            draw_items(img, it, t, p, dur)
    if scene.get("transfer"):
        draw_transfers(img, scene["transfer"], t, p, dur)
    if "snow" in fx:
        fx_snow(img, t)
    if "embers" in fx:
        fx_embers(img, t)
    if "confetti" in fx:
        fx_confetti(img, t)
    if "money" in fx:
        fx_money(img, t)
    if "glitch" in fx:
        fx_glitch(img, t)
    if "rain" in fx:
        fx_rain(img, t)
    if any(k in fx for k in ("hail", "blizzard", "fog")):
        from . import himalaya as hm
        if "fog" in fx:
            hm.fx_fog(img, t)
        if "blizzard" in fx:
            hm.fx_blizzard(img, t)
        if "hail" in fx:
            hm.fx_hail(img, t)
    if "dust" in fx:
        from .indus import fx_dust
        fx_dust(img, t)
    if "petals" in fx or "gold_dust" in fx:
        from . import mughal
        if "petals" in fx:
            mughal.fx_petals(img, t)
        if "gold_dust" in fx:
            mughal.fx_gold_dust(img, t)
    if scene.get("scroll"):
        from .mughal import draw_scroll
        draw_scroll(img, scene["scroll"], t, p, dur)
    if scene.get("intertitle"):
        from .vintage import draw_intertitle
        draw_intertitle(img, scene["intertitle"], t, p, dur)
    return img


def fx_rain(img, t):
    rng = np.random.default_rng(int(t * 24))
    for _ in range(140):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        L = px(rng.uniform(25, 45))
        cv2.line(img, (int(x), int(y)), (int(x - L * 0.25), int(y + L)), (200, 205, 215), max(1, px(2)), cv2.LINE_AA)


# --------------------------------------------------------------------------
# Game-theme elements
# --------------------------------------------------------------------------
@lru_cache(maxsize=16)
def _car_sprite(body, police=False, w=420):
    w = int(w * SCALE)
    h = int(w * 0.62)
    img = Image.new("RGBA", (w + px(20), h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = h - px(14)
    _car(d, px(4), y, w, body, True)
    if police:
        d.rectangle([px(4) + w * 0.38, y - w * 0.32 * 1.7 - px(14), px(4) + w * 0.62, y - w * 0.32 * 1.7], fill=(30, 30, 34))
        d.rectangle([px(4) + w * 0.05, y - w * 0.2, px(4) + w * 0.95, y - w * 0.12], fill=(250, 250, 250))
    return pil_to_rgba(img)


def draw_chase(img, ch, t, p, dur):
    """Sports car chased by police cars across the screen, sirens flashing."""
    at, until = ch.get("at", 0.0), ch.get("until", 1.0)
    if p < at or p > until:
        return
    k = (p - at) / max(1e-6, until - at)
    ground = H * ch.get("y", 0.95)
    sp = ch.get("speed", 1.0)
    lead = _car_sprite(tuple(color(ch.get("car", "red"))), False, ch.get("size", 420))
    xs = lerp(-0.35, 1.25, k * sp)
    bounce = math.sin(t * 30) * px(2)
    alpha_blit(img, lead, W * xs - lead.shape[1] / 2, ground - lead.shape[0] + bounce)
    for i in range(ch.get("police", 2)):
        cop = _car_sprite((30, 30, 36), True, ch.get("size", 420))
        x = W * (xs - 0.3 * (i + 1)) - cop.shape[1] / 2
        alpha_blit(img, cop, x, ground - cop.shape[0] + math.sin(t * 28 + i) * px(2))
        on = int(t * 8 + i) % 2 == 0
        lx = int(x + cop.shape[1] * 0.45)
        ly = int(ground - cop.shape[0] * 0.92)
        cv2.circle(img, (lx, ly), px(16), (255, 40, 40) if on else (40, 80, 255), -1, cv2.LINE_AA)
        cv2.circle(img, (lx + px(40), ly), px(16), (40, 80, 255) if on else (255, 40, 40), -1, cv2.LINE_AA)
        glow = np.zeros_like(img)
        cv2.circle(glow, (lx + px(20), ly), px(120), (255, 40, 40) if on else (40, 80, 255), -1, cv2.LINE_AA)
        img[:] = np.clip(img.astype(np.int16) + (cv2.GaussianBlur(glow, (0, 0), px(40)) * 0.35).astype(np.int16), 0, 255).astype(np.uint8)


def draw_screen(img, sc, t, p, dur):
    """A phone / monitor / post card with typed text (leaks, tweets, headlines)."""
    at = sc.get("at", 0.05)
    if p < at:
        return
    local = (p - at) * dur
    kind = sc.get("kind", "monitor")
    cx, cy = W * sc.get("x", 0.5), H * sc.get("y", 0.4)
    w = px(sc.get("w", 760 if kind != "phone" else 380))
    h = int(w * (0.56 if kind != "phone" else 1.5))
    pop = ease_out(min(1.0, local / 0.3))
    w2, h2 = int(w * (0.8 + 0.2 * pop)), int(h * (0.8 + 0.2 * pop))
    x0, y0 = int(cx - w2 / 2), int(cy - h2 / 2)
    frame = (18, 18, 22)
    cv2.rectangle(img, (x0 - px(14), y0 - px(14)), (x0 + w2 + px(14), y0 + h2 + px(14)), frame, -1, cv2.LINE_AA)
    bg = tuple(color(sc.get("bg", "white"))) if sc.get("bg") else ((14, 18, 22) if kind == "monitor" else (250, 250, 250))
    cv2.rectangle(img, (x0, y0), (x0 + w2, y0 + h2), bg, -1)
    dark = sum(bg) < 300
    head = sc.get("title")
    yy = y0 + px(20)
    from .common import text_sprite
    if head:
        cv2.rectangle(img, (x0, y0), (x0 + w2, y0 + px(70)), tuple(color(sc.get("title_color", "red"))), -1)
        hs = text_sprite(head, 40, fnt="bold", fill="white", stroke=0)
        alpha_blit(img, hs, x0 + px(20), y0 + px(35) - hs.shape[0] / 2)
        yy = y0 + px(90)
    txt = sc.get("text", "")
    n = int(len(txt) * min(1.0, local / max(0.3, sc.get("type_time", 1.4))))
    shown = txt[:n] + ("_" if int(t * 3) % 2 == 0 and n < len(txt) else "")
    lines = shown.split("\n")
    for ln in lines:
        if not ln:
            yy += px(30)
            continue
        ts = text_sprite(ln, sc.get("size", 46 if kind != "phone" else 32), fnt="bold", fill=("matrix" if sc.get("hacker") else "white") if dark else "ink",
                         stroke=0, max_width=w2 - px(40))
        alpha_blit(img, ts, x0 + px(24), yy)
        yy += ts.shape[0] + px(10)


def fx_glitch(img, t, strength=1.0):
    k = int(t * 12)
    rng = np.random.default_rng(k)
    if rng.random() < 0.55:
        sh = int(px(18) * strength * rng.uniform(0.3, 1))
        img[..., 0] = np.roll(img[..., 0], sh, axis=1)
        img[..., 2] = np.roll(img[..., 2], -sh, axis=1)
        for _ in range(4):
            y = int(rng.uniform(0, H - px(40)))
            hh = int(rng.uniform(px(6), px(40)))
            img[y:y + hh] = np.roll(img[y:y + hh], int(rng.uniform(-px(60), px(60))), axis=1)
    img[::4] = (img[::4] * 0.82).astype(np.uint8)


def fx_confetti(img, t, n=160, seed=6):
    rng = np.random.default_rng(seed)
    cols = [(255, 70, 160), (60, 230, 240), (238, 190, 52), (120, 230, 140), (250, 250, 250)]
    for i in range(n):
        x0, sp, ph = rng.uniform(0, W), rng.uniform(0.6, 1.4), rng.uniform(0, 10)
        y = (rng.uniform(-H, 0) + t * px(260) * sp) % (H + px(40)) - px(20)
        x = x0 + math.sin(t * 2 + ph) * px(30)
        a = t * 5 + ph
        dx, dy = math.cos(a) * px(10), math.sin(a) * px(5)
        pts = np.array([(x - dx, y - dy), (x + dx, y - dy + px(4)), (x + dx, y + dy + px(8)), (x - dx, y + dy + px(4))], np.int32)
        cv2.fillPoly(img, [pts], cols[i % len(cols)], cv2.LINE_AA)


def fx_money(img, t, n=40, seed=8):
    rng = np.random.default_rng(seed)
    for i in range(n):
        x0, sp, ph = rng.uniform(0, W), rng.uniform(0.5, 1.1), rng.uniform(0, 10)
        y = (rng.uniform(-H, 0) + t * px(220) * sp) % (H + px(80)) - px(40)
        x = x0 + math.sin(t * 1.5 + ph) * px(50)
        w, h = px(70), px(34)
        ang = math.sin(t * 2 + ph) * 35
        box = cv2.boxPoints(((x, y), (w, h * abs(math.cos(t * 3 + ph)) + px(4)), ang)).astype(np.int32)
        cv2.fillPoly(img, [box], (90, 170, 100), cv2.LINE_AA)
        cv2.polylines(img, [box], True, (40, 110, 60), px(2), cv2.LINE_AA)


# --------------------------------------------------------------------------
# Film-business elements (Marvel video): studio buildings, rights cards,
# big name cards, comic book. NO real logos / character designs: names only.
# --------------------------------------------------------------------------
def _lot(mood):
    """Film studio lot: sky, far hills, flat paper ground (studios stand on it)."""
    img = Image.fromarray(np.clip(_sky(mood), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    cols = MOUNTAIN_SETS[mood]
    r = _ridge(W, H * 0.6, H * 0.08, 77)
    d.polygon([(0, H)] + [(x, r[x]) for x in range(0, W, 8)] + [(W, H)], fill=cols[1])
    d.rectangle([0, H * 0.82, W, H], fill=(150, 146, 136) if mood == "day" else (60, 58, 66))
    for x in range(0, W, px(160)):
        d.rectangle([x, H * 0.905, x + px(80), H * 0.915], fill=(236, 226, 204, 160))
    return np.array(img.convert("RGB")).astype(np.float32)


def _cinema(mood):
    """Dark cinema hall: glowing screen, projector beam, rows of seats."""
    img = Image.new("RGB", (W, H), (16, 10, 14))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, W * 0.1, H], fill=(90, 20, 30))
    d.rectangle([W * 0.9, 0, W, H], fill=(90, 20, 30))
    for i in range(6):
        d.line([(W * 0.02 * i, 0), (W * 0.02 * i, H)], fill=(60, 12, 20), width=px(6))
        d.line([(W - W * 0.02 * i, 0), (W - W * 0.02 * i, H)], fill=(60, 12, 20), width=px(6))
    d.rectangle([W * 0.16, H * 0.3, W * 0.84, H * 0.66], fill=(200, 210, 230))
    d.polygon([(W * 0.5, H * 0.02), (W * 0.16, H * 0.3), (W * 0.84, H * 0.3)], fill=(255, 250, 220, 26))
    for row in range(3):
        y = H * (0.78 + row * 0.08)
        for k in range(16):
            x = W * (k / 15) + (row % 2) * px(40)
            d.rounded_rectangle([x - px(46), y - px(40), x + px(46), y + px(60)], radius=px(18), fill=(54 - row * 10, 16, 24))
    return np.array(img.convert("RGB")).astype(np.float32)


def _fit_font(text, fnt, size, max_w):
    from .common import font as _f
    while size > 12:
        f = _f(fnt, size)
        if ImageDraw.Draw(Image.new("RGB", (4, 4))).textlength(text, font=f) <= max_w:
            return f
        size -= 4
    return _f(fnt, size)


@lru_cache(maxsize=64)
def _studio_sprite(name, col, w, h):
    w, h = px(w), px(h)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = tuple(col)
    wall = tuple(int(232 * 0.8 + c * 0.2) for c in col)
    sign = int(h * 0.26)
    d.rectangle([0, sign, w - 1, h - 1], fill=wall, outline=_outline(wall), width=px(4))
    d.rectangle([0, 0, w - 1, sign], fill=col, outline=_outline(col), width=px(5))
    f = _fit_font(name, "title", min(110, int(sign / SCALE * 0.62)), w * 0.86)
    tw = d.textlength(name, font=f)
    bb = d.textbbox((0, 0), name, font=f)
    d.text(((w - tw) / 2, sign / 2 - (bb[3] - bb[1]) / 2 - bb[1]), name, font=f, fill=(255, 255, 255),
           stroke_width=px(3), stroke_fill=_outline(col))
    cols = max(2, w // px(90))
    for r in range(3):
        for c in range(cols):
            x0 = w * (c + 0.25) / cols
            y0 = sign + (h - sign) * (0.08 + r * 0.22)
            d.rectangle([x0, y0, x0 + w * 0.5 / cols, y0 + (h - sign) * 0.13], fill=(250, 226, 150), outline=_outline(wall), width=px(2))
    d.rectangle([w * 0.4, h - (h - sign) * 0.24, w * 0.6, h - 1], fill=_outline(wall))
    return pil_to_rgba(img)


def draw_studios(img, lst, t, p, dur):
    """Paper studio buildings with a big NAME sign in the studio colour.
    {"name": "SONY", "color": "#1f5fa8", "x": .5, "w": 420, "h": 380, "at": 0,
     "stamp": "BANKRUPT", "stamp_at": .5, "shake": true, "glow": true, "dim": false}"""
    from .common import text_sprite
    for b in lst:
        at = b.get("at", 0.0)
        if p < at:
            continue
        local = (p - at) * dur
        spr = _studio_sprite(b["name"], tuple(color(b.get("color", "red"))), b.get("w", 420), b.get("h", 380))
        rise = ease_out(min(1.0, local / 0.6))
        ground = H * b.get("y", 0.86)
        x = W * b.get("x", 0.5) - spr.shape[1] / 2
        if b.get("shake") and p > b.get("stamp_at", at):
            x += math.sin(t * 50) * px(5)
        y = ground - spr.shape[0] * rise
        if b.get("glow"):
            g = np.zeros_like(img)
            pulse = 0.5 + 0.5 * math.sin(t * 5)
            cv2.rectangle(g, (int(x - px(20)), int(y - px(20))), (int(x + spr.shape[1] + px(20)), int(ground)),
                          tuple(int(c) for c in color(b.get("color", "red"))), -1)
            img[:] = np.clip(img.astype(np.int16) + (cv2.GaussianBlur(g, (0, 0), px(30)) * (0.25 + 0.25 * pulse)).astype(np.int16), 0, 255).astype(np.uint8)
        alpha_blit(img, spr[: int(spr.shape[0] * rise) + 1] if rise < 1 else spr, x, y, 0.55 if b.get("dim") else 1.0)
        if b.get("stamp") and p >= b.get("stamp_at", 0.5):
            k = min(1.0, (p - b.get("stamp_at", 0.5)) * dur / 0.25)
            st = text_sprite(b["stamp"], int(b.get("stamp_size", 70) * (2.2 - 1.2 * k)), fnt="title", fill="red", stroke=6, stroke_fill="white")
            M = cv2.getRotationMatrix2D((st.shape[1] / 2, st.shape[0] / 2), 14, 1.0)
            st = cv2.warpAffine(st, M, (st.shape[1], st.shape[0]))
            alpha_blit(img, st, W * b.get("x", 0.5) - st.shape[1] / 2, ground - spr.shape[0] * 0.5 - st.shape[0] / 2)


@lru_cache(maxsize=64)
def _card_sprite(text, col, size, w):
    w = px(w)
    f = _fit_font(text, "title", size, w * 0.88)
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    bb = d0.textbbox((0, 0), text, font=f)
    h = int((bb[3] - bb[1]) * 1.9)
    img = Image.new("RGBA", (w + px(12), h + px(12)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = tuple(col)
    d.rounded_rectangle([px(10), px(10), w + px(10), h + px(10)], radius=px(18), fill=(0, 0, 0, 90))
    d.rounded_rectangle([0, 0, w, h], radius=px(18), fill=col, outline=_outline(col), width=px(5))
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, h / 2 - (bb[3] - bb[1]) / 2 - bb[1]), text, font=f, fill=(255, 255, 255),
           stroke_width=px(3), stroke_fill=_outline(col))
    return pil_to_rgba(img)


def draw_transfers(img, lst, t, p, dur):
    """Name cards flying from one place to another (rights moving between studios).
    {"text": "SPIDER-MAN", "color": "#1f5fa8", "from": [.2, .5], "to": [.8, .5], "at": .2, "until": .6}"""
    for c in lst:
        if p < c.get("show", 0.0):
            continue
        at, until = c.get("at", 0.2), c.get("until", 0.6)
        k = ease(min(1.0, max(0.0, (p - at) / max(1e-6, until - at))))
        (x0, y0), (x1, y1) = c.get("from", [0.25, 0.5]), c.get("to", [0.75, 0.5])
        x = lerp(x0, x1, k)
        y = lerp(y0, y1, k) - math.sin(math.pi * k) * c.get("arc", 0.12)
        col0 = color(c.get("color0", c.get("color", "red")))
        col1 = color(c.get("color", "red"))
        col = tuple(int(lerp(a, b, k)) for a, b in zip(col0, col1)) if k < 1 else tuple(col1)
        spr = _card_sprite(c["text"], col, c.get("size", 64), c.get("w", 420))
        alpha_blit(img, spr, W * x - spr.shape[1] / 2, H * y - spr.shape[0] / 2)


def draw_namecards(img, lst, t, p, dur):
    """Big plain-colour name cards (character / company NAMES instead of logos or designs).
    {"text": "IRON MAN", "bg": "#b8862b", "sub": "1963", "x": .5, "y": .56, "w": 900, "at": 0}"""
    from .common import text_sprite
    if isinstance(lst, dict):
        lst = [lst]
    for c in lst:
        at = c.get("at", 0.0)
        if p < at or p > c.get("until", 2.0):
            continue
        local = (p - at) * dur
        pop = ease_out(min(1.0, local / 0.3))
        spr = _card_sprite(c["text"], tuple(color(c.get("bg", "red"))), c.get("size", 120), c.get("w", 900))
        if pop < 1:
            sc = 0.6 + 0.4 * pop
            spr = cv2.resize(spr, (max(2, int(spr.shape[1] * sc)), max(2, int(spr.shape[0] * sc))))
        cx, cy = W * c.get("x", 0.5), H * c.get("y", 0.56)
        if c.get("strike") and p > c.get("strike_at", 0.5):
            pass
        alpha_blit(img, spr, cx - spr.shape[1] / 2, cy - spr.shape[0] / 2)
        if c.get("sub"):
            ss = text_sprite(c["sub"], c.get("sub_size", 56), fnt="bold", fill=c.get("sub_color", "yellow"), stroke=5)
            alpha_blit(img, ss, cx - ss.shape[1] / 2, cy + spr.shape[0] / 2 + px(10))
        if c.get("strike") and p > c.get("strike_at", 0.5):
            k = min(1.0, (p - c.get("strike_at", 0.5)) * dur / 0.3)
            x0 = int(cx - spr.shape[1] / 2)
            cv2.line(img, (x0, int(cy + spr.shape[0] * 0.3)), (int(x0 + spr.shape[1] * k), int(cy - spr.shape[0] * 0.3)),
                     (220, 30, 30), px(16), cv2.LINE_AA)


@lru_cache(maxsize=16)
def _book_sprite(title, sub, price, col, w):
    w = px(w)
    h = int(w * 1.42)
    img = Image.new("RGBA", (w + px(16), h + px(16)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = tuple(col)
    d.rectangle([px(14), px(14), w + px(14), h + px(14)], fill=(0, 0, 0, 90))
    d.rectangle([0, 0, w, h], fill=(244, 236, 214), outline=(40, 34, 30), width=px(5))
    d.rectangle([0, 0, w, h * 0.2], fill=col, outline=(40, 34, 30), width=px(5))
    f = _fit_font(title, "title", 90, w * 0.86)
    tw = d.textlength(title, font=f)
    d.text(((w - tw) / 2, h * 0.04), title, font=f, fill=(255, 255, 255), stroke_width=px(3), stroke_fill=(40, 34, 30))
    # generic burst + speed lines (no real cover art)
    cx, cy = w * 0.5, h * 0.58
    pts = []
    for i in range(24):
        r = w * (0.38 if i % 2 == 0 else 0.24)
        a = math.pi * 2 * i / 24
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=(250, 210, 60), outline=(40, 34, 30))
    for i in range(10):
        a = math.pi * 2 * i / 10
        d.line([(cx + w * 0.42 * math.cos(a), cy + w * 0.42 * math.sin(a)), (cx + w * 0.6 * math.cos(a), cy + w * 0.6 * math.sin(a))],
               fill=(40, 34, 30), width=px(4))
    f2 = _fit_font(sub, "title", 70, w * 0.4)
    tw = d.textlength(sub, font=f2)
    d.text((cx - tw / 2, cy - px(36)), sub, font=f2, fill=(196, 52, 44), stroke_width=px(2), stroke_fill=(40, 34, 30))
    d.ellipse([w * 0.72, h * 0.22, w * 0.96, h * 0.22 + w * 0.24], fill=(255, 255, 255), outline=(40, 34, 30), width=px(3))
    f3 = _fit_font(price, "bold", 44, w * 0.2)
    tw = d.textlength(price, font=f3)
    d.text((w * 0.84 - tw / 2, h * 0.22 + w * 0.06), price, font=f3, fill=(40, 34, 30))
    return pil_to_rgba(img)


def draw_book(img, b, t, p, dur):
    """A generic paper comic book (title text + burst, never real cover art)."""
    at = b.get("at", 0.0)
    if p < at:
        return
    local = (p - at) * dur
    spr = _book_sprite(b.get("title", "COMICS #1"), b.get("sub", "1939"), b.get("price", "10c"),
                       tuple(color(b.get("color", "red"))), b.get("w", 360))
    k = ease_out(min(1.0, local / 0.5))
    ang = (1 - k) * 25 + math.sin(t * 1.5) * 2
    M = cv2.getRotationMatrix2D((spr.shape[1] / 2, spr.shape[0] / 2), ang, 0.5 + 0.5 * k)
    spr = cv2.warpAffine(spr, M, (spr.shape[1], spr.shape[0]))
    alpha_blit(img, spr, W * b.get("x", 0.5) - spr.shape[1] / 2, H * b.get("y", 0.56) - spr.shape[0] / 2)


# --------------------------------------------------------------------------
# Christmas elements (Santa video): cosy room, flying sleigh, flying items.
# Generic designs only (no film/ad character, plain brown reindeer).
# --------------------------------------------------------------------------
def _xmas_room(mood):
    """Living room: wall, window with snow, fireplace with fire glow, stockings, tree."""
    night = mood in ("night", "dusk", "grey")
    wall = (120, 58, 52) if night else (176, 96, 80)
    img = Image.new("RGB", (W, H), wall)
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, W, px(90)):
        d.rectangle([x, 0, x + px(45), H * 0.78], fill=tuple(max(0, c - 10) for c in wall))
    d.rectangle([0, H * 0.78, W, H], fill=(96, 66, 44))
    for x in range(0, W, px(160)):
        d.line([(x, H * 0.78), (x - px(80), H)], fill=(80, 54, 36), width=px(4))
    # window
    wx0, wy0, wx1, wy1 = W * 0.06, H * 0.14, W * 0.26, H * 0.5
    d.rectangle([wx0, wy0, wx1, wy1], fill=(24, 34, 64) if night else (150, 190, 230), outline=(240, 232, 214), width=px(14))
    d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=(240, 232, 214), width=px(8))
    d.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], fill=(240, 232, 214), width=px(8))
    # fireplace
    fx0, fx1 = W * 0.38, W * 0.62
    d.rectangle([fx0 - px(30), H * 0.36, fx1 + px(30), H * 0.42], fill=(240, 232, 214))
    d.rectangle([fx0, H * 0.42, fx1, H * 0.78], fill=(150, 80, 60))
    for r in range(8):
        for c in range(6):
            x = fx0 + (fx1 - fx0) * c / 6 + (r % 2) * px(30)
            d.rectangle([x, H * (0.42 + r * 0.045), x + (fx1 - fx0) / 6 - px(4), H * (0.42 + r * 0.045) + px(40)], outline=(120, 60, 46), width=px(2))
    d.rectangle([W * 0.43, H * 0.56, W * 0.57, H * 0.78], fill=(30, 20, 18))
    d.polygon([(W * 0.45, H * 0.78), (W * 0.48, H * 0.62), (W * 0.5, H * 0.7), (W * 0.52, H * 0.6), (W * 0.55, H * 0.78)], fill=(250, 160, 40))
    d.polygon([(W * 0.47, H * 0.78), (W * 0.5, H * 0.66), (W * 0.53, H * 0.78)], fill=(255, 220, 90))
    # stockings on the mantel
    for k, col in enumerate([(200, 40, 40), (40, 130, 80), (200, 40, 40)]):
        x = W * (0.42 + k * 0.08)
        d.rectangle([x, H * 0.42, x + px(40), H * 0.52], fill=col)
        d.ellipse([x - px(10), H * 0.5, x + px(55), H * 0.56], fill=col)
        d.rectangle([x - px(4), H * 0.42, x + px(44), H * 0.445], fill=(250, 250, 248))
    # tree
    tx = W * 0.84
    for i, (w, y) in enumerate([(0.13, 0.74), (0.105, 0.6), (0.08, 0.47), (0.055, 0.35)]):
        d.polygon([(tx - W * w, H * y), (tx + W * w, H * y), (tx, H * (y - 0.2))], fill=(34, 110, 60), outline=(20, 70, 40))
    d.rectangle([tx - px(26), H * 0.74, tx + px(26), H * 0.8], fill=(100, 60, 40))
    d.polygon([(tx, H * 0.1), (tx + px(18), H * 0.15), (tx, H * 0.2), (tx - px(18), H * 0.15)], fill=(250, 210, 60))
    return np.array(img.convert("RGB")).astype(np.float32)


@lru_cache(maxsize=4)
def _sleigh_sprite(n, size):
    w = px(size * (1.0 + 0.55 * n))
    h = px(size * 0.7)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    u = px(size) / 100.0
    # sleigh (left/back)
    d.polygon([(10 * u, 20 * u), (90 * u, 20 * u), (96 * u, 50 * u), (14 * u, 50 * u)], fill=(170, 30, 36), outline=(90, 16, 20))
    d.rectangle([20 * u, 8 * u, 50 * u, 22 * u], fill=(120, 80, 50))
    d.ellipse([30 * u, 0, 56 * u, 16 * u], fill=(196, 36, 40))
    d.arc([0, 44 * u, 110 * u, 66 * u], 0, 180, fill=(220, 180, 60), width=max(2, int(4 * u)))
    # reindeer (generic brown, no glowing nose)
    for k in range(n):
        x = (110 + k * 55) * u
        d.ellipse([x, 22 * u, x + 42 * u, 40 * u], fill=(130, 90, 56))
        for lx in (6, 14, 28, 36):
            d.line([(x + lx * u, 36 * u), (x + (lx - 4) * u, 52 * u)], fill=(90, 60, 36), width=max(2, int(4 * u)))
        d.line([(x + 36 * u, 26 * u), (x + 46 * u, 12 * u)], fill=(130, 90, 56), width=max(2, int(7 * u)))
        d.ellipse([x + 40 * u, 4 * u, x + 56 * u, 18 * u], fill=(130, 90, 56))
        d.line([(x + 46 * u, 6 * u), (x + 40 * u, -6 * u)], fill=(200, 170, 120), width=max(2, int(3 * u)))
        d.line([(x + 50 * u, 6 * u), (x + 58 * u, -6 * u)], fill=(200, 170, 120), width=max(2, int(3 * u)))
        d.line([(x - 14 * u if k else 92 * u, 32 * u), (x + 4 * u, 30 * u)], fill=(60, 40, 30), width=max(1, int(2 * u)))
    return pil_to_rgba(img)


def draw_sleigh(img, sl, t, p, dur):
    """Flying sleigh with plain reindeer. {"at": 0, "until": 1, "y": .25, "size": 120, "n": 4, "dir": 1}"""
    at, until = sl.get("at", 0.0), sl.get("until", 1.0)
    if p < at or p > until:
        return
    k = (p - at) / max(1e-6, until - at)
    spr = _sleigh_sprite(sl.get("n", 4), sl.get("size", 120))
    if sl.get("dir", 1) < 0:
        spr = spr[:, ::-1].copy()
        x = W * 1.05 - (W * 1.1 + spr.shape[1]) * k
    else:
        x = -spr.shape[1] + (W * 1.1 + spr.shape[1]) * k
    y = H * sl.get("y", 0.3) - math.sin(k * math.pi) * H * sl.get("arc", 0.08) + math.sin(t * 6) * px(6)
    # sparkle trail
    for j in range(10):
        tx = x + (spr.shape[1] if sl.get("dir", 1) < 0 else 0) - j * px(28) * sl.get("dir", 1)
        cv2.circle(img, (int(tx), int(y + spr.shape[0] * 0.7 + math.sin(j + t * 8) * px(6))), max(1, px(5 - j * 0.4)),
                   (255, 236, 160), -1, cv2.LINE_AA)
    alpha_blit(img, spr, x, y)


@lru_cache(maxsize=16)
def _item_sprite(kind, size):
    s = px(size)
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if kind == "bag":
        d.ellipse([s * 0.15, s * 0.3, s * 0.85, s * 0.98], fill=(150, 110, 60), outline=(90, 60, 30), width=max(1, s // 24))
        d.rectangle([s * 0.38, s * 0.18, s * 0.62, s * 0.34], fill=(150, 110, 60))
        d.line([(s * 0.34, s * 0.32), (s * 0.66, s * 0.32)], fill=(240, 200, 60), width=max(1, s // 14))
        for cx, cy in ((0.42, 0.62), (0.58, 0.68), (0.5, 0.8)):
            d.ellipse([s * (cx - 0.08), s * (cy - 0.08), s * (cx + 0.08), s * (cy + 0.08)], fill=(240, 200, 60), outline=(170, 130, 30))
    elif kind == "gift":
        cols = [(200, 40, 40), (40, 120, 200), (40, 140, 80), (150, 80, 200)]
        c = cols[size % len(cols)]
        d.rectangle([s * 0.1, s * 0.3, s * 0.9, s * 0.95], fill=c, outline=_outline(c), width=max(1, s // 24))
        d.rectangle([s * 0.44, s * 0.3, s * 0.56, s * 0.95], fill=(250, 210, 60))
        d.rectangle([s * 0.1, s * 0.5, s * 0.9, s * 0.6], fill=(250, 210, 60))
        d.ellipse([s * 0.26, s * 0.12, s * 0.5, s * 0.32], outline=(250, 210, 60), width=max(2, s // 14))
        d.ellipse([s * 0.5, s * 0.12, s * 0.74, s * 0.32], outline=(250, 210, 60), width=max(2, s // 14))
    elif kind == "letter":
        d.rectangle([s * 0.05, s * 0.25, s * 0.95, s * 0.8], fill=(250, 246, 236), outline=(120, 110, 100), width=max(1, s // 30))
        d.line([(s * 0.05, s * 0.25), (s * 0.5, s * 0.55), (s * 0.95, s * 0.25)], fill=(120, 110, 100), width=max(1, s // 30))
        d.rectangle([s * 0.72, s * 0.3, s * 0.88, s * 0.46], fill=(200, 40, 40))
    elif kind == "diamond":
        d.polygon([(s * 0.2, s * 0.35), (s * 0.35, s * 0.2), (s * 0.65, s * 0.2), (s * 0.8, s * 0.35), (s * 0.5, s * 0.85)], fill=(214, 232, 250), outline=(120, 150, 190))
        d.line([(s * 0.2, s * 0.35), (s * 0.8, s * 0.35)], fill=(160, 190, 225), width=max(1, s // 30))
    else:  # coin
        d.ellipse([s * 0.1, s * 0.1, s * 0.9, s * 0.9], fill=(240, 196, 60), outline=(170, 130, 30), width=max(1, s // 16))
    return pil_to_rgba(img)


def draw_items(img, it, t, p, dur):
    """Objects flying from A to B one after another.
    {"kind": "bag|gift|letter|coin", "n": 3, "from": [x, y], "to": [x, y], "at": .1, "until": .8, "size": 110, "spread": .05, "pile": false}"""
    at, until, n = it.get("at", 0.1), it.get("until", 0.8), it.get("n", 3)
    (x0, y0), (x1, y1) = it.get("from", [0.5, -0.1]), it.get("to", [0.5, 0.7])
    rnd = np.random.default_rng(it.get("seed", 3))
    offs = rnd.uniform(-1, 1, (n, 2)) * it.get("spread", 0.05)
    step = (until - at) / max(1, n)
    for i in range(n):
        s0 = at + i * step
        if p < s0:
            continue
        k = ease(min(1.0, (p - s0) / max(1e-6, step * 1.6)))
        x = lerp(x0, x1 + offs[i, 0], k)
        y = lerp(y0, y1 + offs[i, 1], k) - math.sin(math.pi * k) * it.get("arc", 0.1)
        spr = _item_sprite(it.get("kind", "gift"), it.get("size", 110) + (i % 4 if it.get("kind") == "gift" else 0))
        alpha_blit(img, spr, W * x - spr.shape[1] / 2, H * y - spr.shape[0] / 2)


# --------------------------------------------------------------------------
# Gem (Koh-i-Noor video): a glowing paper diamond that can shrink (recut).
# --------------------------------------------------------------------------
@lru_cache(maxsize=8)
def _gem_sprite(size, cut):
    s = px(size)
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if cut == "old":   # rough, flat, uneven (pre-1852)
        pts = [(0.18, 0.38), (0.4, 0.2), (0.72, 0.22), (0.86, 0.42), (0.78, 0.74), (0.5, 0.86), (0.24, 0.72)]
    else:              # oval brilliant
        pts = [(0.5 + 0.36 * math.cos(a), 0.5 + 0.28 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
    P2 = [(x * s, y * s) for x, y in pts]
    d.polygon(P2, fill=(214, 232, 250), outline=(120, 150, 190))
    c = (s * 0.5, s * 0.5)
    for i, p in enumerate(P2):
        d.line([c, p], fill=(160, 190, 225), width=max(1, s // 90))
        if i % 2 == 0:
            q = P2[(i + 1) % len(P2)]
            d.polygon([c, p, q], fill=(236, 246, 255))
    d.ellipse([s * 0.4, s * 0.4, s * 0.6, s * 0.6], fill=(255, 255, 255))
    return pil_to_rgba(img)


def draw_gem(img, g, t, p, dur):
    """{"x": .5, "y": .55, "size": 300, "cut": "old|new", "at": 0, "shrink_to": .6, "shrink_at": .4, "glow": true}"""
    at = g.get("at", 0.0)
    if p < at:
        return
    local = (p - at) * dur
    k = ease_out(min(1.0, local / 0.4))
    sc = 1.0
    if g.get("shrink_to") and p > g.get("shrink_at", 0.5):
        sc = lerp(1.0, g["shrink_to"], min(1.0, (p - g.get("shrink_at", 0.5)) * dur / 1.2))
    cut = g.get("cut", "new")
    if g.get("recut") and p > g.get("shrink_at", 0.5) + 0.05:
        cut = "new"
    spr = _gem_sprite(int(g.get("size", 300)), cut)
    size = max(4, int(spr.shape[1] * sc * (0.5 + 0.5 * k)))
    spr = cv2.resize(spr, (size, size))
    cx, cy = W * g.get("x", 0.5), H * g.get("y", 0.55) + math.sin(t * 2) * px(6)
    if g.get("glow", True):
        glow = np.zeros_like(img)
        pulse = 0.6 + 0.4 * math.sin(t * 4)
        cv2.circle(glow, (int(cx), int(cy)), int(size * 0.55), (180, 220, 255), -1)
        img[:] = np.clip(img.astype(np.int16) + (cv2.GaussianBlur(glow, (0, 0), size * 0.25 + 1) * 0.55 * pulse).astype(np.int16), 0, 255).astype(np.uint8)
    alpha_blit(img, spr, cx - size / 2, cy - size / 2)
    for i in range(4):   # twinkles
        a = t * 1.3 + i * 1.6
        r = size * 0.45
        tx, ty = cx + math.cos(a) * r, cy + math.sin(a * 1.3) * r * 0.7
        L = px(14) * (0.5 + 0.5 * math.sin(t * 6 + i))
        cv2.line(img, (int(tx - L), int(ty)), (int(tx + L), int(ty)), (255, 255, 255), max(1, px(3)), cv2.LINE_AA)
        cv2.line(img, (int(tx), int(ty - L)), (int(tx), int(ty + L)), (255, 255, 255), max(1, px(3)), cv2.LINE_AA)


def _palace(mood):
    """Paper Mughal-style hall: marble wall, scalloped arches, carpet, raised throne under a canopy."""
    night = mood in ("night", "dusk", "grey")
    wall = (196, 180, 156) if night else (236, 226, 206)
    img = Image.new("RGB", (W, H), wall)
    d = ImageDraw.Draw(img, "RGBA")
    shade = tuple(int(c * 0.72) for c in wall)
    for k in range(6):
        x0 = W * (0.02 + k * 0.165)
        x1 = x0 + W * 0.13
        d.rectangle([x0, H * 0.24, x1, H * 0.72], fill=shade)
        r = (x1 - x0) / 2
        for j in range(5):   # scalloped top
            cx = x0 + (j + 0.5) * (x1 - x0) / 5
            d.ellipse([cx - r / 5, H * 0.24 - r / 5, cx + r / 5, H * 0.24 + r / 5], fill=shade)
        d.pieslice([x0, H * 0.24 - r, x1, H * 0.24 + r], 180, 360, fill=shade)
        d.rectangle([x0 + px(8), H * 0.24, x1 - px(8), H * 0.72], outline=(200, 160, 60), width=px(3))
    d.rectangle([0, H * 0.72, W, H], fill=(140, 34, 40) if not night else (100, 24, 30))
    for x in range(0, W, px(120)):
        d.polygon([(x, H * 0.86), (x + px(60), H * 0.8), (x + px(120), H * 0.86), (x + px(60), H * 0.92)], outline=(220, 180, 70), fill=None)
    d.rectangle([0, H * 0.71, W, H * 0.735], fill=(200, 160, 60))
    if night:
        for k in range(8):
            x = W * (0.06 + k * 0.125)
            d.ellipse([x - px(40), H * 0.12 - px(40), x + px(40), H * 0.12 + px(40)], fill=(255, 210, 120, 60))
            d.polygon([(x - px(10), H * 0.12), (x + px(10), H * 0.12), (x, H * 0.09)], fill=(255, 220, 140))
    return np.array(img.convert("RGB")).astype(np.float32)


# --------------------------------------------------------------------------
# Calendar (New Year video): a big paper tear-off calendar page that flips.
# --------------------------------------------------------------------------
@lru_cache(maxsize=64)
def _cal_page(top, big, bottom, col, w):
    w = px(w)
    h = int(w * 1.15)
    img = Image.new("RGBA", (w + px(14), h + px(14)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = tuple(col)
    d.rounded_rectangle([px(12), px(12), w + px(12), h + px(12)], radius=px(18), fill=(0, 0, 0, 90))
    d.rounded_rectangle([0, 0, w, h], radius=px(18), fill=(250, 246, 236), outline=(60, 50, 44), width=px(4))
    d.rounded_rectangle([0, 0, w, h * 0.24], radius=px(18), fill=col)
    d.rectangle([0, h * 0.14, w, h * 0.24], fill=col)
    for k in range(5):
        x = w * (0.15 + k * 0.175)
        d.ellipse([x - px(10), -px(4), x + px(10), px(16)], fill=(60, 50, 44))
    f1 = _fit_font(top, "title", 80, w * 0.86)
    tw = d.textlength(top, font=f1); bb = d.textbbox((0, 0), top, font=f1)
    d.text(((w - tw) / 2, h * 0.12 - (bb[3] - bb[1]) / 2 - bb[1]), top, font=f1, fill=(255, 255, 255))
    f2 = _fit_font(big, "title", 300, w * 0.8)
    tw = d.textlength(big, font=f2); bb = d.textbbox((0, 0), big, font=f2)
    d.text(((w - tw) / 2, h * 0.58 - (bb[3] - bb[1]) / 2 - bb[1]), big, font=f2, fill=(40, 34, 30))
    if bottom:
        f3 = _fit_font(bottom, "bold", 60, w * 0.86)
        tw = d.textlength(bottom, font=f3)
        d.text(((w - tw) / 2, h * 0.86), bottom, font=f3, fill=(120, 100, 90))
    return pil_to_rgba(img)


def draw_calendar(img, c, t, p, dur):
    """{"pages": [["OCTOBER", "4", "1582"], ["OCTOBER", "15", "1582"]], "at": 0, "until": .6, "x": .5, "y": .55,
        "w": 420, "color": "red", "stamp": "10 DIN GAYAB!", "stamp_at": .7}
    Pages flip one after another between at and until (top page tears away upward)."""
    pages = c.get("pages", [["JANUARY", "1", ""]])
    at, until = c.get("at", 0.0), c.get("until", 0.6)
    n = len(pages)
    pos = 0.0 if n == 1 else min(1.0, max(0.0, (p - at) / max(1e-6, until - at))) * (n - 1)
    i = min(n - 1, int(pos))
    frac = pos - i
    col = tuple(color(c.get("color", "red")))
    cx, cy = W * c.get("x", 0.5), H * c.get("y", 0.55)
    w = c.get("w", 420)
    nxt = _cal_page(*[str(v) for v in pages[min(n - 1, i + 1)]], col, w)
    cur = _cal_page(*[str(v) for v in pages[i]], col, w)
    if frac > 0 and i + 1 < n:
        alpha_blit(img, nxt, cx - nxt.shape[1] / 2, cy - nxt.shape[0] / 2)
        k = ease(frac)
        M = cv2.getRotationMatrix2D((cur.shape[1] / 2, 0), -25 * k, 1.0)
        spr = cv2.warpAffine(cur, M, (cur.shape[1], cur.shape[0]))
        alpha_blit(img, spr, cx - spr.shape[1] / 2 + k * px(60), cy - spr.shape[0] / 2 - k * H * 0.9, 1.0 - 0.6 * k)
    else:
        alpha_blit(img, cur, cx - cur.shape[1] / 2, cy - cur.shape[0] / 2)
    if c.get("stamp") and p >= c.get("stamp_at", 0.7):
        from .common import text_sprite
        k = min(1.0, (p - c.get("stamp_at", 0.7)) * dur / 0.25)
        st = text_sprite(c["stamp"], int(c.get("stamp_size", 70) * (2.0 - k)), fnt="title", fill="red", stroke=6, stroke_fill="white")
        M = cv2.getRotationMatrix2D((st.shape[1] / 2, st.shape[0] / 2), 12, 1.0)
        st = cv2.warpAffine(st, M, (st.shape[1], st.shape[0]))
        alpha_blit(img, st, cx - st.shape[1] / 2, cy - st.shape[0] / 2 + px(40))
