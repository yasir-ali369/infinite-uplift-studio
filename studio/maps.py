"""Animated paper-style maps: camera moves, highlighted countries, custom
historical regions, markers, labels and growing arrows."""
import json
import math
import os
from functools import lru_cache

import cv2
import numpy as np

from .common import (ASSETS, H, W, alpha_blit, color, ease, ease_out, lerp,
                     paper_label, px, text_sprite)

SEA = np.array((168, 190, 196), np.float32)
LAND = (224, 212, 184)
BORDER = (150, 134, 110)

# Hand-drawn historical regions (lon, lat). Approximate, for storytelling.
REGIONS = {
    # Subcarpathian Rus' / Carpatho-Ukraine before Nov 1938 (approx. Zakarpattia)
    "carpatho_full": [(22.15, 48.40), (22.13, 48.65), (22.35, 48.85), (22.55, 49.08),
                      (22.90, 49.00), (23.40, 48.90), (23.80, 48.70), (24.20, 48.40),
                      (24.62, 48.00), (24.30, 47.92), (23.70, 47.95), (23.10, 47.98),
                      (22.85, 47.95), (22.55, 48.10), (22.30, 48.30)],
    # Southern strip with Uzhhorod, Mukachevo, Berehove given to Hungary (approx.)
    "vienna_strip": [(22.15, 48.40), (22.13, 48.65), (22.40, 48.70), (22.85, 48.52),
                     (23.15, 48.22), (23.05, 47.98), (22.85, 47.95), (22.55, 48.10),
                     (22.30, 48.30)],
    # What was left to Carpatho-Ukraine after the Vienna Award (approx.)
    "carpatho_rump": [(22.40, 48.70), (22.35, 48.85), (22.55, 49.08), (22.90, 49.00),
                      (23.40, 48.90), (23.80, 48.70), (24.20, 48.40), (24.62, 48.00),
                      (24.30, 47.92), (23.70, 47.95), (23.05, 47.98), (23.15, 48.22),
                      (22.85, 48.52)],
}


def merc(lon, lat):
    lat = max(-85.0, min(85.0, lat))
    x = math.radians(lon)
    y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    return x, y


def merc_arr(coords):
    a = np.asarray(coords, np.float64)
    lat = np.clip(a[:, 1], -85, 85)
    x = np.radians(a[:, 0])
    y = np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))
    return np.stack([x, y], 1)


@lru_cache(maxsize=1)
def world():
    """List of (iso, name, [ring arrays in mercator])."""
    with open(os.path.join(ASSETS, "geo", "countries.json")) as fh:
        data = json.load(fh)
    out = []
    for f in data["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        rings = []
        for poly in polys:
            outer = poly[0]
            if len(outer) < 3:
                continue
            m = merc_arr(outer)
            rings.append((m, m.min(0), m.max(0)))
        out.append((f["properties"]["iso"], f["properties"]["name"], rings))
    return out


class Camera:
    def __init__(self, lon, lat, span):
        """span = visible width in degrees of longitude."""
        self.cx, self.cy = merc(lon, lat)
        self.scale = W / math.radians(span)  # pixels per mercator unit

    def to_px(self, m):
        x = (m[..., 0] - self.cx) * self.scale + W / 2
        y = H / 2 - (m[..., 1] - self.cy) * self.scale
        return np.stack([x, y], -1)

    def ll(self, lon, lat):
        mx, my = merc(lon, lat)
        return ((mx - self.cx) * self.scale + W / 2, H / 2 - (my - self.cy) * self.scale)

    def bounds(self):
        hw, hh = W / 2 / self.scale, H / 2 / self.scale
        return (self.cx - hw, self.cy - hh, self.cx + hw, self.cy + hh)


def lerp_view(a, b, t):
    # interpolate zoom in log space so it feels natural
    lon = lerp(a[0], b[0], t)
    lat = lerp(a[1], b[1], t)
    span = math.exp(lerp(math.log(a[2]), math.log(b[2]), t))
    return lon, lat, span


def _poly_px(cam, m):
    return np.round(cam.to_px(m) * 8).astype(np.int32)  # 3 bits subpixel


def draw_base(cam, fills):
    """Sea + land + highlighted countries. fills: {iso: (rgb, alpha)}."""
    img = np.empty((H, W, 3), np.float32)
    img[:] = SEA
    bx0, by0, bx1, by1 = cam.bounds()
    land_mask = np.zeros((H, W), np.uint8)
    layers = []
    for iso, _, rings in world():
        vis = [r[0] for r in rings
               if not (r[2][0] < bx0 or r[1][0] > bx1 or r[2][1] < by0 or r[1][1] > by1)]
        if not vis:
            continue
        pts = [_poly_px(cam, m) for m in vis]
        cv2.fillPoly(land_mask, pts, 255, cv2.LINE_AA, shift=3)
        layers.append((iso, pts))
    # soft drop shadow of the land, like a paper cut-out lying on the sea
    sh = cv2.GaussianBlur(np.roll(np.roll(land_mask, px(7), 0), px(5), 1), (0, 0), px(6))
    img *= (1 - 0.28 * sh[..., None] / 255.0)
    land = np.zeros((H, W, 3), np.uint8)
    land[:] = LAND
    for iso, pts in layers:
        if iso in fills:
            rgb, a = fills[iso]
            base = np.array(LAND, np.float32)
            c = tuple(int(v) for v in base * (1 - a) + np.array(rgb, np.float32) * a)
            cv2.fillPoly(land, pts, c, cv2.LINE_AA, shift=3)
    lm = land_mask[..., None].astype(np.float32) / 255.0
    img = img * (1 - lm) + land.astype(np.float32) * lm
    out = img.astype(np.uint8)
    lw = max(1, px(2))
    for iso, pts in layers:
        cv2.polylines(out, pts, True, BORDER, lw, cv2.LINE_AA, shift=3)
    return out


def draw_region(img, cam, coords, rgb, a, edge=True):
    pts = [_poly_px(cam, merc_arr(coords))]
    over = img.copy()
    cv2.fillPoly(over, pts, rgb, cv2.LINE_AA, shift=3)
    cv2.addWeighted(over, a, img, 1 - a, 0, img)
    if edge and a > 0.05:
        dark = tuple(int(c * 0.55) for c in rgb)
        cv2.polylines(img, pts, True, dark, max(1, px(3)), cv2.LINE_AA, shift=3)


def _bezier(p0, p2, bend, n=48):
    p0, p2 = np.array(p0, float), np.array(p2, float)
    mid = (p0 + p2) / 2
    d = p2 - p0
    normal = np.array([-d[1], d[0]])
    p1 = mid + normal * bend
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2


def draw_arrow(img, cam, a, prog):
    if prog <= 0:
        return
    p0 = cam.ll(*a["from"])
    p2 = cam.ll(*a["to"])
    pts = _bezier(p0, p2, a.get("bend", 0.18))
    k = max(2, int(len(pts) * prog))
    seg = pts[:k]
    rgb = color(a.get("color", "red"))
    thick = px(a.get("width", 14))
    cv2.polylines(img, [np.round(seg * 8).astype(np.int32)], False, (30, 24, 20),
                  thick + px(6), cv2.LINE_AA, shift=3)
    cv2.polylines(img, [np.round(seg * 8).astype(np.int32)], False, rgb, thick,
                  cv2.LINE_AA, shift=3)
    tip, prev = seg[-1], seg[max(0, len(seg) - 4)]
    d = tip - prev
    n = np.linalg.norm(d)
    if n > 1e-3:
        d /= n
        nrm = np.array([-d[1], d[0]])
        s = thick * 2.2
        head = np.array([tip + d * s, tip - d * s * 0.4 + nrm * s, tip - d * s * 0.4 - nrm * s])
        cv2.fillPoly(img, [np.round(head * 8).astype(np.int32)], (30, 24, 20), cv2.LINE_AA, shift=3)
        head2 = np.array([tip + d * (s - px(5)), tip - d * s * 0.3 + nrm * (s - px(6)),
                          tip - d * s * 0.3 - nrm * (s - px(6))])
        cv2.fillPoly(img, [np.round(head2 * 8).astype(np.int32)], rgb, cv2.LINE_AA, shift=3)


_sprite_cache = {}


def _label(text, size, style):
    key = (text, size, style)
    if key not in _sprite_cache:
        if style == "tag":
            _sprite_cache[key] = paper_label(text, size)
        elif style == "country":
            _sprite_cache[key] = text_sprite(text.upper(), size, "title", fill=(80, 68, 56),
                                             stroke=0, shadow=False)
        else:
            _sprite_cache[key] = text_sprite(text, size, "bold", stroke=5)
    return _sprite_cache[key]


def draw_marker(img, cam, m, t_local, now):
    x, y = cam.ll(m["lon"], m["lat"])
    pop = ease_out(t_local / 0.6)
    r = px(m.get("size", 13)) * pop
    rgb = color(m.get("color", "red"))
    if m.get("pulse", True):
        ph = (now * 1.2) % 1.0
        rr = int(r + px(40) * ph)
        over = img.copy()
        cv2.circle(over, (int(x), int(y)), rr, rgb, max(1, px(4)), cv2.LINE_AA)
        cv2.addWeighted(over, 0.7 * (1 - ph), img, 1 - 0.7 * (1 - ph), 0, img)
    kind = m.get("kind", "dot")
    if kind == "star":
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rad = r * 1.9 if i % 2 == 0 else r * 0.8
            pts.append((x + rad * math.cos(ang), y + rad * math.sin(ang)))
        p = np.round(np.array(pts) * 8).astype(np.int32)
        cv2.fillPoly(img, [p], (30, 24, 20), cv2.LINE_AA, shift=3)
        p2 = np.round((np.array(pts) - [x, y]) * 0.78 * 8 + np.array([x, y]) * 8).astype(np.int32)
        cv2.fillPoly(img, [p2], color("yellow"), cv2.LINE_AA, shift=3)
    elif kind == "burst":
        pts = []
        for i in range(16):
            ang = i * math.pi / 8 + now * 0.5
            rad = r * 2.3 if i % 2 == 0 else r * 1.1
            pts.append((x + rad * math.cos(ang), y + rad * math.sin(ang)))
        p = np.round(np.array(pts) * 8).astype(np.int32)
        cv2.fillPoly(img, [p], (250, 150, 40), cv2.LINE_AA, shift=3)
        cv2.circle(img, (int(x), int(y)), int(r * 0.9), (200, 40, 30), -1, cv2.LINE_AA)
    else:
        cv2.circle(img, (int(x), int(y)), int(r + px(4)), (30, 24, 20), -1, cv2.LINE_AA)
        cv2.circle(img, (int(x), int(y)), int(r), rgb, -1, cv2.LINE_AA)
    if m.get("name") and pop > 0.3:
        spr = _label(m["name"], m.get("label_size", 30), "tag")
        dx = m.get("dx", 1)
        lx = x + px(26) if dx > 0 else x - spr.shape[1] - px(26)
        alpha_blit(img, spr, lx, y - spr.shape[0] / 2, min(1, (pop - 0.3) / 0.4))


def render_map(scene, t, dur, fills_extra=None):
    """Render one frame of a map scene at time t (seconds) of dur."""
    p = t / max(dur, 1e-6)
    v0 = scene.get("view", [20, 48, 30])
    v1 = scene.get("to", v0)
    mv = scene.get("move", [0.0, 1.0])
    mt = ease((p - mv[0]) / max(1e-6, mv[1] - mv[0]))
    cam = Camera(*lerp_view(v0, v1, mt))

    fills = {}
    for h in scene.get("highlight", []):
        a = ease((p - h.get("at", 0)) / 0.12) * h.get("alpha", 0.75)
        if a > 0:
            fills[h["iso"]] = (color(h.get("color", "red")), a)
    img = draw_base(cam, fills)

    for r in scene.get("regions", []):
        at, until = r.get("at", 0), r.get("until", 2)
        a = ease((p - at) / 0.1) * (1 - ease((p - until) / 0.1)) * r.get("alpha", 0.85)
        if a > 0:
            coords = REGIONS.get(r["id"]) if isinstance(r.get("id"), str) else None
            coords = coords or r.get("coords")
            pulse = 1.0
            if r.get("pulse"):
                pulse = 0.85 + 0.15 * math.sin(t * 4)
            draw_region(img, cam, coords, color(r.get("color", "yellow")), a * pulse)

    for a in scene.get("arrows", []):
        prog = ease_out((p - a.get("at", 0)) / a.get("dur", 0.25))
        draw_arrow(img, cam, a, prog)

    for lab in scene.get("labels", []):
        a = ease((p - lab.get("at", 0)) / 0.1)
        if a <= 0:
            continue
        spr = _label(lab["text"], lab.get("size", 44), lab.get("style", "country"))
        x, y = cam.ll(lab["lon"], lab["lat"])
        alpha_blit(img, spr, x - spr.shape[1] / 2, y - spr.shape[0] / 2, a)

    for m in scene.get("markers", []):
        at = m.get("at", 0)
        if p >= at:
            draw_marker(img, cam, m, (p - at) * dur, t)
    return img
