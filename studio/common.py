"""Shared helpers: canvas size, fonts, easing, paper texture, text sprites."""
import os
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
FONT_DIR = os.path.join(ASSETS, "fonts")

# Output size. SCALE lets a quick preview render at lower resolution.
SCALE = float(os.environ.get("STUDIO_SCALE", "1.0"))
W = int(1920 * SCALE) // 2 * 2
H = int(1080 * SCALE) // 2 * 2
FPS = int(os.environ.get("STUDIO_FPS", "24"))

PALETTE = {
    "paper": (236, 226, 204),
    "ink": (40, 34, 30),
    "red": (196, 52, 44),
    "blue": (38, 92, 170),
    "yellow": (238, 190, 52),
    "green": (74, 120, 84),
    "teal": (46, 104, 112),
    "grey": (130, 126, 118),
    "white": (250, 246, 236),
    "black": (18, 16, 16),
    "hungary": (178, 70, 58),
    "czech": (70, 110, 160),
    "carpatho": (238, 190, 52),
    "poland": (190, 160, 120),
    "romania": (150, 150, 110),
    "germany": (90, 90, 90),
    "soviet": (170, 40, 40),
    "gold": (214, 166, 60),
    "matrix": (80, 255, 120),
    "pink": (255, 70, 160),
    "cyan": (60, 230, 240),
    "purple": (150, 80, 255),
    "usa": (60, 80, 150),
    "orange": (240, 130, 50),
    "sky": (120, 190, 240),
}


def color(c):
    if isinstance(c, str):
        if c.startswith("#"):
            c = c.lstrip("#")
            return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
        return PALETTE[c]
    return tuple(c)


def px(v):
    """Scale a 1080p pixel value to the current output size."""
    return max(1, int(round(v * SCALE)))


@lru_cache(maxsize=64)
def font(name, size):
    files = {
        "title": "Anton-Regular.ttf",
        "bold": "Poppins-Bold.ttf",
        "semi": "Poppins-SemiBold.ttf",
        "regular": "Poppins-Regular.ttf",
        "vintage": "Limelight-Regular.ttf",
    }
    return ImageFont.truetype(os.path.join(FONT_DIR, files[name]), px(size))


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = min(1.0, max(0.0, t))
    return 1 - (1 - t) ** 3


def lerp(a, b, t):
    return a + (b - a) * t


@lru_cache(maxsize=4)
def paper_texture(w, h, seed=7):
    """Soft fibre/grain texture around 1.0, multiplied over frames."""
    rng = np.random.default_rng(seed)
    small = rng.normal(0, 1, (h // 4 + 1, w // 4 + 1)).astype(np.float32)
    small = cv2.GaussianBlur(small, (0, 0), 2.0)
    big = cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)
    fine = rng.normal(0, 1, (h, w)).astype(np.float32)
    tex = 1.0 + 0.035 * big + 0.02 * fine
    return np.clip(tex, 0.9, 1.08)[..., None]


@lru_cache(maxsize=4)
def vignette(w, h, strength=0.35):
    y, x = np.ogrid[:h, :w]
    d = ((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2
    v = 1 - strength * np.clip(d, 0, 1.6) / 1.6
    return v.astype(np.float32)[..., None]


def finish(frame):
    """Paper grain + vignette on a float/uint8 RGB frame -> uint8."""
    f = frame.astype(np.float32) * paper_texture(W, H) * vignette(W, H)
    return np.clip(f, 0, 255).astype(np.uint8)


def alpha_blit(dst, sprite, x, y, opacity=1.0):
    """Blend an RGBA uint8 sprite onto an RGB uint8/float frame at (x, y)."""
    sh, sw = sprite.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + sw, dst.shape[1]), min(y + sh, dst.shape[0])
    if x1 <= x0 or y1 <= y0:
        return dst
    s = sprite[y0 - y:y1 - y, x0 - x:x1 - x]
    a = (s[..., 3:4].astype(np.float32) / 255.0) * opacity
    region = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = (region * (1 - a) + s[..., :3].astype(np.float32) * a).astype(dst.dtype)
    return dst


def pil_to_rgba(img):
    return np.array(img.convert("RGBA"))


def text_sprite(text, size, fnt="bold", fill="white", stroke=6, stroke_fill="black",
                max_width=None, align="center", shadow=True, spacing=8):
    """Render text (optionally wrapped) to an RGBA numpy sprite."""
    f = font(fnt, size)
    lines = [text]
    if max_width:
        lines = wrap(text, f, max_width)
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    sw = px(stroke) if stroke else 0
    sizes = [d.textbbox((0, 0), ln, font=f, stroke_width=sw) for ln in lines]
    lw = [b[2] - b[0] for b in sizes]
    lh = max(b[3] - b[1] for b in sizes) if sizes else 0
    total_h = lh * len(lines) + px(spacing) * (len(lines) - 1)
    pad = px(16)
    img = Image.new("RGBA", (max(lw) + pad * 2, total_h + pad * 2), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        if align == "center":
            x = pad + (max(lw) - lw[i]) / 2 - sizes[i][0]
        else:
            x = pad - sizes[i][0]
        y = pad + i * (lh + px(spacing)) - sizes[i][1]
        if shadow:
            dr.text((x + px(4), y + px(5)), ln, font=f, fill=(0, 0, 0, 110),
                    stroke_width=sw, stroke_fill=(0, 0, 0, 110))
        dr.text((x, y), ln, font=f, fill=color(fill) + (255,), stroke_width=sw,
                stroke_fill=color(stroke_fill) + (255,) if sw else None)
    return pil_to_rgba(img)


def wrap(text, f, max_width):
    words = text.split()
    lines, cur = [], ""
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if d.textlength(trial, font=f) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def paper_label(text, size=34, bg="white", fg="ink", fnt="bold", rot=0.0):
    """A torn-paper tag with text, as RGBA sprite."""
    f = font(fnt, size)
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    b = d.textbbox((0, 0), text, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    padx, pady = px(22), px(12)
    w, h = tw + padx * 2, th + pady * 2
    m = px(14)
    img = Image.new("RGBA", (w + m * 2, h + m * 2), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    rng = np.random.default_rng(abs(hash(text)) % 2**32)
    pts = []
    n = 14
    for i in range(n):
        pts.append((m + w * i / (n - 1), m + rng.uniform(-2, 2) * SCALE))
    for i in range(n):
        pts.append((m + w + rng.uniform(-2, 2) * SCALE, m + h * i / (n - 1)))
    for i in range(n):
        pts.append((m + w - w * i / (n - 1), m + h + rng.uniform(-2, 2) * SCALE))
    for i in range(n):
        pts.append((m + rng.uniform(-2, 2) * SCALE, m + h - h * i / (n - 1)))
    shadow = [(x + px(5), y + px(6)) for x, y in pts]
    dr.polygon(shadow, fill=(0, 0, 0, 90))
    img = img.filter(ImageFilter.GaussianBlur(px(3)))
    dr = ImageDraw.Draw(img)
    dr.polygon(pts, fill=color(bg) + (255,))
    dr.text((m + padx - b[0], m + pady - b[1]), text, font=f, fill=color(fg) + (255,))
    if rot:
        img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
    return pil_to_rgba(img)


@lru_cache(maxsize=64)
def glow_layer(cx, cy, r, col, sigma):
    """Blurred glow disc as float32 HxWx3, cached (blurring a full frame every frame is very slow)."""
    g = np.zeros((H, W, 3), np.float32)
    cv2.circle(g, (int(cx), int(cy)), int(r), tuple(float(c) for c in col), -1)
    return cv2.GaussianBlur(g, (0, 0), max(1.0, float(sigma)))


def add_glow(img, cx, cy, r, col, sigma, strength):
    """img += cached glow * strength (in place, uint8)."""
    g = glow_layer(int(cx), int(cy), int(r), tuple(int(c) for c in col), round(float(sigma), 1))
    img[:] = np.clip(img.astype(np.float32) + g * strength, 0, 255).astype(np.uint8)
