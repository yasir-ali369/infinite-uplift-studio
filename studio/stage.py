"""Cut-paper stage: layered backgrounds, puppet characters and effects."""
import math
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .common import (H, SCALE, W, alpha_blit, color, ease, ease_out, lerp,
                     pil_to_rgba, px)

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


@lru_cache(maxsize=16)
def background_layers(kind, mood, seed=3):
    """Returns (sky float32 HxWx3, [ (rgba layer, parallax factor) ])."""
    if kind == "hall":
        return _hall(mood), []
    if kind == "store":
        return _store(mood), []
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
    if kind not in ("hall", "store", "exchange"):
        img = img.astype(np.uint8)
        _moon_stars(img, t, mood)
        img = img.astype(np.float32)
    for rgba, par in layers:
        off = -((t * px(14) * par * drift) % (rgba.shape[1] - W))
        alpha_blit(img, rgba, off, 0)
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
    "reporter": dict(coat=(120, 96, 70), tie=(38, 92, 170), hat="fedora", glasses=True),
    "shopper_m": dict(coat=(46, 104, 150), hat="none", hair=(50, 36, 30), bag=(196, 52, 44)),
    "shopper_f": dict(coat=(190, 70, 110), skirt=(60, 60, 90), hair=(70, 44, 30), long_hair=True, bag=(238, 190, 52)),
    "worker": dict(coat=(150, 150, 150), vest=(38, 92, 170), hat="none", hair=(30, 24, 22), tag=True),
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
    if st.get("glasses"):
        d.ellipse(P((-28, 80), (-6, 100)), outline=eye, width=int(3 * s))
        d.ellipse(P((6, 80), (28, 100)), outline=eye, width=int(3 * s))
    if st.get("beard"):
        d.polygon(P((-42, 100), (42, 100), (30, 150), (0, 168), (-30, 150)), fill=st["beard"])
        d.ellipse(P((-12, 112), (12, 122)), fill=(150, 90, 80))
    else:
        d.line(P((-10, 120), (10, 120)), fill=(150, 80, 70), width=int(4 * s))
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
    elif hat == "pilotka":
        d.polygon(P((-44, 66), (44, 66), (30, 40), (-30, 40)), fill=(110, 100, 70))
        d.ellipse(P((-6, 46), (6, 58)), fill=(200, 40, 40))
    if st.get("scarf_head"):
        d.chord(P((-50, 36), (50, 130)), 160, 380, fill=st["scarf_head"])
        d.polygon(P((-46, 96), (-30, 150), (-56, 150)), fill=st["scarf_head"])
    # drop shadow
    arr = np.array(img)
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
    if scene.get("board"):
        draw_board(img, scene["board"], t, p, dur)
    chars = list(scene.get("chars", []))
    if scene.get("crowd"):
        chars += _crowd(scene["crowd"])
    for c in sorted(chars, key=lambda c: c.get("y", 0.86)):
        draw_character(img, c, t, p, dur)
    if "snow" in fx:
        fx_snow(img, t)
    if "embers" in fx:
        fx_embers(img, t)
    return img
