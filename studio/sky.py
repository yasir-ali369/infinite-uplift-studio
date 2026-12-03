"""Sky / space elements (video 009, longest night): starfield background, paper globe with tilt and
day-night line, orbit around the sun, sun path arcs over the horizon, a 24-hour day/night clock.

Stage keys (see docs/STORY_FORMAT.md):
  bg "space"
  globe    {x, y, r, tilt, season: dec|jun|equinox, sun: left|right, spin, lines: [...], labels, at, pole_glow}
  orbit    {x, y, rx, ry, a0, a1, at, until, tilt, marks: [{a, text, color}], near: bool, earth, sun}
  sunpath  {arcs: [{kind: summer|equinox|winter, color, label}], sun_on, at, until, ground}
  dayclock {x, y, r, day_h, at, big, small, compare_h, left, right}
  openbook {title, x, y, w, at, glow}   old poetry book lying open (no real page art)
"""
import math
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .common import H, W, alpha_blit, color, ease, ease_out, lerp, pil_to_rgba, px, text_sprite

SUN = (255, 196, 70)
NIGHT = (16, 20, 44)


# --------------------------------------------------------------------------
# Background: deep space with paper stars
# --------------------------------------------------------------------------
@lru_cache(maxsize=2)
def space_bg():
    y = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array((10, 12, 30), np.float32), np.array((30, 26, 60), np.float32)
    img = (top * (1 - y) + bot * y) * np.ones((1, W, 1), np.float32)
    img = img.astype(np.uint8).copy()
    rng = np.random.default_rng(42)
    for _ in range(260):
        x, yy = int(rng.uniform(0, W)), int(rng.uniform(0, H))
        c = int(rng.uniform(120, 240))
        cv2.circle(img, (x, yy), max(1, px(rng.choice([1, 1, 2, 3]))), (c, c, min(255, c + 15)), -1, cv2.LINE_AA)
    # faint milky band
    band = np.zeros((H, W), np.float32)
    cv2.line(band, (0, int(H * 0.85)), (W, int(H * 0.15)), 1.0, px(220))
    band = cv2.GaussianBlur(band, (0, 0), px(90))
    img = img.astype(np.float32) + band[..., None] * np.array((40, 30, 60), np.float32)
    return np.clip(img, 0, 255).astype(np.float32)


def twinkle(img, t):
    rng = np.random.default_rng(7)
    for i in range(30):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        k = max(0.0, math.sin(t * rng.uniform(1.5, 3.5) + i))
        L = int(px(10) * k)
        if L > 0:
            cv2.line(img, (int(x - L), int(y)), (int(x + L), int(y)), (255, 255, 240), max(1, px(2)), cv2.LINE_AA)
            cv2.line(img, (int(x), int(y - L)), (int(x), int(y + L)), (255, 255, 240), max(1, px(2)), cv2.LINE_AA)


# --------------------------------------------------------------------------
# Globe
# --------------------------------------------------------------------------
@lru_cache(maxsize=2)
def _land_map():
    """Equirectangular 0/1 land mask (invented paper continents, smooth blobs)."""
    rng = np.random.default_rng(5)
    m = np.zeros((180, 360), np.float32)
    blobs = [(-100, 45, 40, 22), (-60, -15, 18, 30), (15, 50, 30, 14), (20, 5, 22, 30), (80, 45, 55, 20),
             (78, 22, 10, 10), (135, -25, 20, 12), (0, -80, 180, 10), (-40, 72, 18, 8), (105, 60, 40, 12)]
    yy, xx = np.mgrid[0:180, 0:360]
    for lon, lat, rx, ry in blobs:
        cx, cy = lon + 180, 90 - lat
        for dx in (-360, 0, 360):
            d = ((xx - cx - dx) / rx) ** 2 + ((yy - cy) / ry) ** 2
            m += np.exp(-d * 1.6)
    m += cv2.GaussianBlur(rng.normal(0, 1, (180, 360)).astype(np.float32), (0, 0), 6) * 0.9
    return (m > 0.32).astype(np.float32)


@lru_cache(maxsize=8)
def _disk_coords(R):
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
    inside = xx ** 2 + yy ** 2 <= R * R
    lat = np.arcsin(np.clip(-yy / R, -1, 1))
    cl = np.cos(lat)
    lon = np.arcsin(np.clip(xx / (R * np.maximum(cl, 1e-4)), -1, 1))
    return inside, lat, lon


def _globe_sprite(R, spin_deg, lines, ice=True):
    inside, lat, lon = _disk_coords(R)
    land = _land_map()
    lon_d = (np.degrees(lon) + spin_deg) % 360
    lat_d = np.degrees(lat)
    li = np.clip((90 - lat_d).astype(int), 0, 179)
    lo = np.clip(lon_d.astype(int), 0, 359)
    L = land[li, lo]
    ocean = np.array((52, 110, 170), np.float32)
    green = np.array((96, 150, 92), np.float32)
    rgb = ocean * (1 - L[..., None]) + green * L[..., None]
    if ice:
        polar = (np.abs(lat_d) > 72)[..., None]
        rgb = np.where(polar, np.array((236, 240, 244), np.float32), rgb)
    # paper shading (soft rim)
    rgb = rgb * (0.82 + 0.18 * np.cos(lat)[..., None] * np.cos(lon)[..., None])
    a = inside.astype(np.float32) * 255
    spr = np.dstack([np.clip(rgb, 0, 255), a]).astype(np.uint8)
    spr = np.ascontiguousarray(spr)
    for name in lines:   # latitude lines in the globe's own frame
        latv = {"equator": 0.0, "cancer": 23.4, "capricorn": -23.4, "arctic": 66.6, "antarctic": -66.6}[name]
        y = int(R - R * math.sin(math.radians(latv)))
        half = int(R * math.cos(math.radians(latv)))
        col = (255, 230, 120, 255) if name in ("cancer", "capricorn") else (255, 255, 255, 255)
        if name in ("arctic", "antarctic"):
            col = (170, 220, 255, 255)
        for xx in range(R - half, R + half, max(2, px(16))):   # dashed
            cv2.line(spr, (xx, y), (min(xx + px(9), R + half), y), col, max(1, px(3)), cv2.LINE_AA)
    cv2.circle(spr, (R, R), R, (40, 50, 70, 255), max(1, px(4)), cv2.LINE_AA)
    return spr


def draw_globe(img, g, t, p, dur):
    at = g.get("at", 0.0)
    if p < at:
        return
    k = ease_out(min(1.0, (p - at) * dur / 0.5))
    R = int(px(g.get("r", 300)) * (0.6 + 0.4 * k))
    if R < 8:
        return
    season = g.get("season", "dec")
    sun_left = g.get("sun", "left") == "left"
    tilt = g.get("tilt", 23.4)
    if season == "equinox":
        ang = 0.0
    else:
        # north pole leans toward the sun in June, away in December
        toward = season == "jun"
        lean_right = (toward and not sun_left) or (not toward and sun_left)
        ang = -tilt if lean_right else tilt      # cv2: positive = counter-clockwise (top leans left)
    spin = g.get("spin0", 0) + t * g.get("spin", 18)
    spr = _globe_sprite(R, spin, tuple(g.get("lines", ["equator"])), g.get("ice", True))
    D = spr.shape[0]
    pad = int(R * 0.5)
    big = np.zeros((D + 2 * pad, D + 2 * pad, 4), np.uint8)
    big[pad:pad + D, pad:pad + D] = spr
    c = big.shape[0] / 2
    # axis line (drawn before rotation, vertical through the poles)
    ax_col = (230, 70, 60, 255)
    cv2.line(big, (int(c), int(c - R - pad * 0.7)), (int(c), int(c + R + pad * 0.7)), ax_col, max(2, px(5)), cv2.LINE_AA)
    cv2.putText(big, "N", (int(c + px(12)), int(c - R - pad * 0.45)), cv2.FONT_HERSHEY_DUPLEX, px(30) / 22, (255, 255, 255, 255), max(1, px(2)), cv2.LINE_AA)
    M = cv2.getRotationMatrix2D((c, c), ang, 1.0)
    big = cv2.warpAffine(big, M, (big.shape[1], big.shape[0]))
    # night half: the side away from the sun (terminator vertical in the sun's frame)
    if g.get("night", True):
        yy, xx = np.mgrid[0:big.shape[0], 0:big.shape[1]].astype(np.float32)
        dx = (xx - c) / R
        dark = np.clip((dx if sun_left else -dx) * 6 + 0.5, 0, 1) * 0.72
        rgb = big[..., :3].astype(np.float32)
        nt = np.array(NIGHT, np.float32)
        big[..., :3] = (rgb * (1 - dark[..., None]) + nt * dark[..., None]).astype(np.uint8)
    cx, cy = W * g.get("x", 0.5), H * g.get("y", 0.52)
    alpha_blit(img, big, cx - c, cy - c)
    if g.get("rays", True):
        n = 6
        for i in range(n):
            yv = cy - R * 0.9 + i * (1.8 * R / (n - 1))
            run = (t * px(260) + i * px(70)) % px(260)
            if sun_left:
                x0 = cx - R - px(380) + run
                x1 = x0 + px(150)
                if x1 < cx - math.sqrt(max(0, R * R - (yv - cy) ** 2)):
                    cv2.arrowedLine(img, (int(x0), int(yv)), (int(x1), int(yv)), SUN, max(2, px(5)), cv2.LINE_AA, tipLength=0.25)
            else:
                x0 = cx + R + px(380) - run
                x1 = x0 - px(150)
                if x1 > cx + math.sqrt(max(0, R * R - (yv - cy) ** 2)):
                    cv2.arrowedLine(img, (int(x0), int(yv)), (int(x1), int(yv)), SUN, max(2, px(5)), cv2.LINE_AA, tipLength=0.25)
    if g.get("sun_disc", True):
        sx = px(-60) if sun_left else W + px(60)
        glow = np.zeros_like(img)
        cv2.circle(glow, (int(sx), int(cy)), px(260), SUN, -1)
        img[:] = np.clip(img.astype(np.int16) + (cv2.GaussianBlur(glow, (0, 0), px(60)) * 0.5).astype(np.int16), 0, 255).astype(np.uint8)
        cv2.circle(img, (int(sx), int(cy)), px(170), SUN, -1, cv2.LINE_AA)
    for lab in g.get("labels", []):
        if p < lab.get("at", 0):
            continue
        s = text_sprite(lab["text"], lab.get("size", 40), fnt="bold", fill=lab.get("color", "white"), stroke=5)
        alpha_blit(img, s, W * lab.get("x", 0.5) - s.shape[1] / 2, H * lab.get("y", 0.1) - s.shape[0] / 2)


# --------------------------------------------------------------------------
# Orbit (side-tilted ellipse), Earth's axis always points the same way in space
# --------------------------------------------------------------------------
def _small_earth(r, ang, sun_dir):
    """Little globe with axis, lit half facing sun_dir (radians, direction from earth to sun)."""
    S = 2 * r + 1
    pad = int(r * 0.8)
    spr = np.zeros((S + 2 * pad, S + 2 * pad, 4), np.uint8)
    c = spr.shape[0] // 2
    cv2.circle(spr, (c, c), r, (60, 120, 180, 255), -1, cv2.LINE_AA)
    cv2.ellipse(spr, (c - r // 4, c - r // 5), (r // 2, r // 3), 20, 0, 360, (96, 150, 92, 255), -1, cv2.LINE_AA)
    cv2.ellipse(spr, (c + r // 3, c + r // 3), (r // 3, r // 4), -10, 0, 360, (96, 150, 92, 255), -1, cv2.LINE_AA)
    # dark half
    yy, xx = np.mgrid[0:spr.shape[0], 0:spr.shape[1]].astype(np.float32)
    proj = ((xx - c) * math.cos(sun_dir) + (yy - c) * math.sin(sun_dir)) / max(r, 1)
    dark = np.clip(-proj * 5 + 0.3, 0, 1) * 0.75 * (spr[..., 3] > 0)
    spr[..., :3] = (spr[..., :3] * (1 - dark[..., None]) + np.array(NIGHT) * dark[..., None]).astype(np.uint8)
    dx, dy = math.sin(math.radians(ang)), -math.cos(math.radians(ang))
    L = r + pad * 0.75
    cv2.line(spr, (int(c - dx * L), int(c - dy * L)), (int(c + dx * L), int(c + dy * L)), (230, 70, 60, 255), max(2, px(4)), cv2.LINE_AA)
    cv2.circle(spr, (c, c), r, (30, 40, 60, 255), max(1, px(2)), cv2.LINE_AA)
    return spr


def draw_orbit(img, o, t, p, dur):
    at, until = o.get("at", 0.0), o.get("until", 1.0)
    cx, cy = W * o.get("x", 0.5), H * o.get("y", 0.52)
    rx, ry = px(o.get("rx", 640)), px(o.get("ry", 260))
    off = px(o.get("offset", 70))    # sun sits off-centre (ellipse!)
    sx = cx + off
    # orbit path
    pts = [(int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 180)]
    for i in range(0, len(pts) - 1, 2):
        cv2.line(img, pts[i], pts[i + 1], (200, 200, 230), max(1, px(3)), cv2.LINE_AA)
    # sun
    glow = np.zeros_like(img)
    sr = px(o.get("sun", 95))
    cv2.circle(glow, (int(sx), int(cy)), int(sr * 1.9), SUN, -1)
    pulse = 0.5 + 0.1 * math.sin(t * 3)
    img[:] = np.clip(img.astype(np.int16) + (cv2.GaussianBlur(glow, (0, 0), sr * 0.6) * pulse).astype(np.int16), 0, 255).astype(np.uint8)
    cv2.circle(img, (int(sx), int(cy)), sr, SUN, -1, cv2.LINE_AA)
    cv2.circle(img, (int(sx), int(cy)), int(sr * 0.75), (255, 222, 120), -1, cv2.LINE_AA)
    for m in o.get("marks", []):
        if p < m.get("at", 0):
            continue
        a = math.radians(m["a"])
        mx, my = cx + rx * math.cos(a), cy + ry * math.sin(a)
        cv2.circle(img, (int(mx), int(my)), px(9), color(m.get("color", "yellow")), -1, cv2.LINE_AA)
        s = text_sprite(m["text"], m.get("size", 34), fnt="bold", fill=m.get("color", "yellow"), stroke=5)
        dy = -px(110) if my < cy else px(80)
        alpha_blit(img, s, mx - s.shape[1] / 2, my + dy - s.shape[0] / 2)
    if o.get("near") and p > o.get("near_at", 0.3):
        k = ease(min(1.0, (p - o.get("near_at", 0.3)) * dur / 0.8))
        near = (cx + rx, cy)
        far = (cx - rx, cy)
        cv2.line(img, (int(sx + sr), int(cy)), (int(lerp(sx + sr, near[0], k)), int(cy)), (120, 255, 160), max(2, px(5)), cv2.LINE_AA)
        cv2.line(img, (int(sx - sr), int(cy)), (int(lerp(sx - sr, far[0], k)), int(cy)), (255, 120, 120), max(2, px(5)), cv2.LINE_AA)
    # earth
    a = lerp(o.get("a0", 0), o.get("a1", 0), ease(min(1.0, max(0.0, (p - at) / max(1e-6, until - at)))))
    a = math.radians(a)
    ex, ey = cx + rx * math.cos(a), cy + ry * math.sin(a)
    sun_dir = math.atan2(cy - ey, sx - ex)
    er = px(o.get("earth", 46))
    spr = _small_earth(er, o.get("tilt", 23.4), sun_dir)
    alpha_blit(img, spr, ex - spr.shape[1] / 2, ey - spr.shape[0] / 2)


# --------------------------------------------------------------------------
# Sun path over the horizon: summer arc high, winter arc low
# --------------------------------------------------------------------------
ARC_H = {"summer": 0.62, "equinox": 0.45, "winter": 0.27}
ARC_W = {"summer": 0.46, "equinox": 0.40, "winter": 0.30}


def draw_sunpath(img, sp, t, p, dur):
    gy = H * sp.get("ground", 0.8)
    cx = W * 0.5
    for i, arc in enumerate(sp.get("arcs", [])):
        if p < arc.get("at", 0):
            continue
        kind = arc.get("kind", "winter")
        hh, ww = H * ARC_H[kind], W * ARC_W[kind]
        col = color(arc.get("color", "yellow"))
        k = ease(min(1.0, (p - arc.get("at", 0)) * dur / 1.0))
        pts = [(int(cx + ww * math.cos(a)), int(gy - hh * math.sin(a))) for a in np.linspace(math.pi, math.pi - math.pi * k, 80)]
        for j in range(0, len(pts) - 1, 2):
            cv2.line(img, pts[j], pts[j + 1], col, max(2, px(5)), cv2.LINE_AA)
        if arc.get("label") and k > 0.95:
            s = text_sprite(arc["label"], 34, fnt="bold", fill=arc.get("color", "yellow"), stroke=5)
            alpha_blit(img, s, cx - s.shape[1] / 2, gy - hh - px(60) - s.shape[0] / 2)
    on = sp.get("sun_on")
    if on:
        at, until = sp.get("at", 0.1), sp.get("until", 0.95)
        q = min(1.0, max(0.0, (p - at) / max(1e-6, until - at)))
        hh, ww = H * ARC_H[on], W * ARC_W[on]
        a = math.pi - math.pi * q
        x, y = cx + ww * math.cos(a), gy - hh * math.sin(a)
        glow = np.zeros_like(img)
        cv2.circle(glow, (int(x), int(y)), px(110), SUN, -1)
        img[:] = np.clip(img.astype(np.int16) + (cv2.GaussianBlur(glow, (0, 0), px(40)) * 0.6).astype(np.int16), 0, 255).astype(np.uint8)
        cv2.circle(img, (int(x), int(y)), px(55), SUN, -1, cv2.LINE_AA)
    # ground strip over everything below the horizon
    cv2.rectangle(img, (0, int(gy)), (W, H), (70, 92, 70), -1)
    cv2.line(img, (0, int(gy)), (W, int(gy)), (40, 56, 40), max(2, px(5)), cv2.LINE_AA)
    for lab, xx in (("EAST", 0.1), ("WEST", 0.9)):
        s = text_sprite(lab, 30, fnt="bold", fill="white", stroke=4)
        alpha_blit(img, s, W * xx - s.shape[1] / 2, gy + px(40))


# --------------------------------------------------------------------------
# 24-hour clock: day part (sun yellow) vs night part (navy)
# --------------------------------------------------------------------------
def draw_dayclock(img, d, t, p, dur):
    at = d.get("at", 0.0)
    if p < at:
        return
    k = ease(min(1.0, (p - at) * dur / 1.4))
    cx, cy, R = W * d.get("x", 0.5), H * d.get("y", 0.52), px(d.get("r", 280))
    day = d.get("day_h", 10.3) / 24.0
    S = int(2 * R + px(40))
    spr = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(spr)
    c = S / 2
    dr.ellipse([c - R - px(10), c - R - px(10), c + R + px(10), c + R + px(10)], fill=(250, 246, 236, 255), outline=(60, 50, 44, 255), width=px(5))
    dr.pieslice([c - R, c - R, c + R, c + R], 0, 360, fill=NIGHT + (255,))
    # day centred on noon (top): start angle -90 - day*180
    span = 360 * day * k
    dr.pieslice([c - R, c - R, c + R, c + R], -90 - span / 2, -90 + span / 2, fill=SUN + (255,))
    dr.ellipse([c - R * 0.55, c - R * 0.55, c + R * 0.55, c + R * 0.55], fill=(250, 246, 236, 255))
    if d.get("compare_h") and k > 0.6:   # thin outer ring: a summer day for comparison
        sp2 = 360 * d["compare_h"] / 24.0
        dr.arc([c - R - px(22), c - R - px(22), c + R + px(22), c + R + px(22)], -90 - sp2 / 2, -90 + sp2 / 2, fill=(240, 120, 60, 255), width=px(10))
    arr = pil_to_rgba(spr)
    alpha_blit(img, arr, cx - c, cy - c)
    if d.get("big"):
        s = text_sprite(d["big"], d.get("big_size", 74), fnt="title", fill="ink", stroke=0, shadow=False)
        alpha_blit(img, s, cx - s.shape[1] / 2, cy - s.shape[0] / 2 - px(14))
    if d.get("small"):
        s = text_sprite(d["small"], 28, fnt="bold", fill="ink", stroke=0, shadow=False)
        alpha_blit(img, s, cx - s.shape[1] / 2, cy + px(44))
    for txt, xx, col in ((d.get("left"), -1, "yellow"), (d.get("right"), 1, "white")):
        if txt and k > 0.8:
            s = text_sprite(txt, 40, fnt="bold", fill=col, stroke=5)
            alpha_blit(img, s, cx + xx * (R + px(60)) - (s.shape[1] if xx < 0 else 0), cy - s.shape[0] / 2)


# --------------------------------------------------------------------------
# Open poetry book (Yalda night): two cream pages with ink lines, title above
# --------------------------------------------------------------------------
@lru_cache(maxsize=8)
def _openbook_sprite(w):
    w = px(w)
    h = int(w * 0.62)
    img = Image.new("RGBA", (w + px(20), h + px(20)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([px(14), px(18), w + px(14), h + px(18)], radius=px(16), fill=(0, 0, 0, 90))
    d.rounded_rectangle([0, 0, w, h], radius=px(16), fill=(120, 40, 36), outline=(60, 24, 20), width=px(4))
    m = px(16)
    for side in (0, 1):
        x0 = m + side * (w / 2 - m / 2)
        x1 = x0 + w / 2 - m * 1.5
        d.rectangle([x0, m, x1, h - m], fill=(246, 236, 210), outline=(190, 160, 110), width=px(3))
        d.rectangle([x0 + px(14), m + px(14), x1 - px(14), h - m - px(14)], outline=(200, 160, 70), width=px(2))
        rng = np.random.default_rng(3 + side)
        y = m + px(40)
        while y < h - m - px(40):
            for half in (0, 1):   # two half-lines per couplet, written right to left
                xa = x0 + px(30) + half * (x1 - x0 - px(60)) / 2
                xb = xa + (x1 - x0 - px(60)) / 2 - px(12)
                pts = [(xx, y + math.sin(xx / px(9) + rng.uniform(0, 6)) * px(3)) for xx in np.linspace(xb, xa + rng.uniform(0, px(30)), 24)]
                d.line(pts, fill=(50, 40, 34), width=max(1, px(3)))
            y += px(34)
    d.line([(w / 2, m), (w / 2, h - m)], fill=(90, 60, 40), width=px(4))
    return pil_to_rgba(img)


def draw_openbook(img, b, t, p, dur):
    at = b.get("at", 0.0)
    if p < at:
        return
    k = ease_out(min(1.0, (p - at) * dur / 0.5))
    spr = _openbook_sprite(int(b.get("w", 760)))
    cx, cy = W * b.get("x", 0.5), H * b.get("y", 0.6) + (1 - k) * px(80)
    if b.get("glow", True):
        glow = np.zeros_like(img)
        cv2.circle(glow, (int(cx), int(cy)), int(spr.shape[1] * 0.55), (255, 210, 130), -1)
        img[:] = np.clip(img.astype(np.int16) + (cv2.GaussianBlur(glow, (0, 0), spr.shape[1] * 0.2 + 1) * (0.35 + 0.08 * math.sin(t * 5))).astype(np.int16), 0, 255).astype(np.uint8)
    alpha_blit(img, spr, cx - spr.shape[1] / 2, cy - spr.shape[0] / 2, k)
    if b.get("title"):
        s = text_sprite(b["title"], b.get("size", 64), fnt="title", fill="yellow", stroke=6)
        alpha_blit(img, s, cx - s.shape[1] / 2, cy - spr.shape[0] / 2 - s.shape[0] - px(6))
