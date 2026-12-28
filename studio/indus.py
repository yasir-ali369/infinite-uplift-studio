"""Indus clay + AI elements (video 014, the Indus script). Paper style, original drawings.

Backgrounds:
  bg "clay_desk"   dark study table with a warm lamp (seal close-ups)
  bg "mohenjo"     brick ruins with the round mound on top (day | dusk | night)
  bg "indus_city"  the living city: brick houses, straight street, covered drain
  bg "greatbath"   big brick pool with steps and columns
  bg "dig"         excavation trench with soil layers and buried bricks
  bg "ai_lab"      dark teal room with a glowing grid
Stage keys:
  seal       (one or list) {x, y, w, at, signs:[..], scan, glow}   carved square seal, animal + signs
  signs      (one or list) {names:[..], x, y, size, gap, at, step, color, q, rtl, box}  signs appear one by one
  signboard  {x, y, w, at, step, fall_at}        ten big white signs on a wooden board
  rosetta    {x, y, w, at, labels:[..], unknown} stone with three bands of writing
  loco       {at, y}                             old steam train running on a bed of bricks
  rollseal   {at, until}                         cylinder seal rolling out a picture on wet clay
  signcloud  {n, at, color}                      many signs floating slowly
"""
import math
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .common import H, W, add_glow, alpha_blit, ease, ease_out, px, text_sprite

SKIES = {"day": ((132, 186, 214), (246, 226, 186)), "dusk": ((92, 52, 74), (244, 158, 84)),
         "night": ((14, 16, 38), (66, 52, 74))}
DIM = {"day": 1.0, "dusk": 0.82, "night": 0.42}


def _col(mood):
    k = DIM.get(mood, 1.0)
    return lambda rgb, m=1.0: tuple(int(min(255, v * k * m)) for v in rgb)


def _sky(mood, end=0.6):
    top, bot = SKIES.get(mood, SKIES["day"])
    g = np.clip(np.linspace(0, 1, H) / end, 0, 1)[:, None, None]
    a = np.repeat(np.array(top, np.float32) * (1 - g) + np.array(bot, np.float32) * g, W, 1)
    img = Image.fromarray(a.astype(np.uint8))
    if mood == "night":
        d, rng = ImageDraw.Draw(img), np.random.default_rng(4)
        for _ in range(200):
            x, y, s = rng.uniform(0, W), rng.uniform(0, H * 0.45), px(rng.uniform(1, 2.2))
            d.ellipse([x - s, y - s, x + s, y + s], fill=(210, 206, 190))
    return img


def _bricks(d, x0, y0, x1, y1, c, bw=58, bh=22, seed=1, base=(178, 98, 62)):
    """Brick wall rectangle, thin mortar lines, each brick a slightly different clay tone."""
    rng = np.random.default_rng(seed)
    d.rectangle([x0, y0, x1, y1], fill=c((120, 66, 44)))
    bw, bh = px(bw), px(bh)
    r, y = 0, y0
    while y < y1:
        x = x0 - (bw / 2 if r % 2 else 0)
        while x < x1:
            m = rng.uniform(0.86, 1.12)
            a, b = max(x0, x + 1), min(x1, x + bw - 2)
            if b > a and min(y1, y + bh - 2) > y + 1:
                d.rectangle([a, y + 1, b, min(y1, y + bh - 2)], fill=c(base, m))
            x += bw
        y += bh
        r += 1


@lru_cache(maxsize=6)
def mohenjo_bg(mood):
    img = _sky(mood)
    d, c = ImageDraw.Draw(img), _col(mood)
    d.polygon([(0, H * .56), (W * .3, H * .5), (W * .62, H * .42), (W * .9, H * .5), (W, H * .55), (W, H), (0, H)], fill=c((206, 158, 104)))
    # round brick mound (stupa) on the high ground
    cx, y = W * .66, H * .43
    _bricks(d, cx - W * .13, y - H * .05, cx + W * .13, y + H * .02, c, seed=2)
    d.pieslice([cx - W * .075, y - H * .22, cx + W * .075, y + H * .1], 180, 360, fill=c((190, 112, 72)))
    for k in range(5):
        yy = y - H * .05 - k * H * .024
        w = W * .075 * math.sqrt(max(0, 1 - ((k * .024 + .01) / .165) ** 2))
        d.line([(cx - w, yy), (cx + w, yy)], fill=c((140, 78, 52)), width=px(3))
    # rows of broken walls coming closer
    rng = np.random.default_rng(6)
    for row, (yb, hh, n) in enumerate(((.6, .06, 9), (.73, .1, 7), (.93, .17, 5))):
        d.rectangle([0, H * (yb - .02), W, H * (yb + .1)], fill=c((196, 146, 94), 1 - row * .05))
        for i in range(n):
            x0 = W * (i + rng.uniform(.0, .22)) / n
            x1 = x0 + W / n * rng.uniform(.45, .72)
            h = H * hh * rng.uniform(.55, 1.05)
            _bricks(d, x0, H * yb - h, x1, H * yb, c, 40 + row * 14, 15 + row * 6, seed=row * 20 + i)
    d.rectangle([0, H * .93, W, H], fill=c((182, 132, 84)))
    return np.array(img).astype(np.float32)


@lru_cache(maxsize=6)
def city_bg(mood):
    img = _sky(mood)
    d, c = ImageDraw.Draw(img), _col(mood)
    hz, vx = H * .5, W * .5
    d.rectangle([0, hz, W, H], fill=c((214, 170, 116)))
    for i in range(6):
        x = W * (.36 + i * .05)
        h = H * (.07 + .03 * (i % 3))
        _bricks(d, x, hz - h, x + W * .05, hz, c, 26, 10, seed=i, base=(204, 140, 96))
    # houses on both sides, stepping toward the viewer
    for side in (-1, 1):
        for i, (off, w, top, bot) in enumerate(((.13, .1, .33, .56), (.2, .14, .22, .68), (.32, .24, .08, .86))):
            x0, x1 = vx + side * W * off, vx + side * W * (off + w)
            a, b = min(x0, x1), max(x0, x1)
            _bricks(d, a, H * top, b, H * bot, c, 36 + i * 12, 14 + i * 5, seed=40 + i + side)
            d.rectangle([a - px(8), H * top - px(14), b + px(8), H * top], fill=c((232, 206, 160)))
            dw = (b - a) * .26
            m = (a + b) / 2
            d.rectangle([m - dw / 2, H * (bot - (bot - top) * .5), m + dw / 2, H * bot], fill=c((70, 42, 32)))
            d.rectangle([m + dw, H * (top + .05), m + dw * 1.6, H * (top + .11)], fill=(250, 200, 110) if mood != "day" else c((80, 50, 38)))
    # covered drain along the street
    d.polygon([(vx + W * .07, hz + H * .06), (vx + W * .1, hz + H * .06), (vx + W * .3, H), (vx + W * .18, H)], fill=c((120, 74, 52)))
    for k in range(9):
        q = (k / 9) ** 1.5
        y = hz + H * .06 + q * H * .44
        xa, xb = vx + W * (.07 + .11 * q), vx + W * (.1 + .2 * q)
        d.line([(xa, y), (xb, y)], fill=c((214, 146, 100)), width=max(2, int(px(12) * (q + .2))))
    return np.array(img).astype(np.float32)


@lru_cache(maxsize=6)
def bath_bg(mood):
    img = _sky(mood, .4)
    d, c = ImageDraw.Draw(img), _col(mood)
    _bricks(d, 0, H * .24, W, H * .46, c, 50, 18, seed=3)
    for i in range(11):
        x = W * (.02 + i * .096)
        d.rectangle([x, H * .2, x + W * .026, H * .46], fill=c((226, 190, 140)))
        d.rectangle([x - W * .006, H * .185, x + W * .032, H * .21], fill=c((240, 212, 166)))
    d.rectangle([0, H * .46, W, H], fill=c((210, 156, 106)))
    outer = [(W * .2, H * .52), (W * .8, H * .52), (W * .95, H * .95), (W * .05, H * .95)]
    for k, m in enumerate((1.0, .88, .76)):
        s = k * .025
        d.polygon([(W * (.2 + s), H * (.52 + s)), (W * (.8 - s), H * (.52 + s)), (W * (.95 - s * 1.6), H * (.95 - s)), (W * (.05 + s * 1.6), H * (.95 - s))], fill=c((178, 98, 62), m))
    d.polygon([(W * .27, H * .6), (W * .73, H * .6), (W * .84, H * .89), (W * .16, H * .89)], fill=c((60, 142, 152)))
    for k in range(7):
        y = H * (.63 + k * .037)
        d.line([(W * (.3 + .03 * (k % 3)), y), (W * (.45 + .06 * (k % 4)), y)], fill=c((130, 200, 200)), width=px(4))
    for k in range(5):  # steps at the far end
        d.rectangle([W * .44, H * (.53 + k * .018), W * .56, H * (.546 + k * .018)], fill=c((222, 150, 104), 1 - k * .07))
    return np.array(img).astype(np.float32)


@lru_cache(maxsize=6)
def dig_bg(mood):
    img = _sky(mood, .25)
    d, c = ImageDraw.Draw(img), _col(mood)
    rng = np.random.default_rng(8)
    ys = [.2, .36, .5, .66, .84, 1.0]
    for i, col in enumerate(((214, 172, 116), (188, 138, 90), (164, 112, 72), (140, 92, 60), (112, 74, 52))):
        pts = [(W * k / 12, H * ys[i] + rng.uniform(-1, 1) * H * .012) for k in range(13)]
        d.polygon(pts + [(W, H), (0, H)], fill=c(col))
    for _ in range(130):
        x, y, r = rng.uniform(0, W), rng.uniform(H * .24, H), px(rng.uniform(3, 11))
        d.ellipse([x - r, y - r * .7, x + r, y + r * .7], fill=c((96, 66, 48), rng.uniform(.9, 1.7)))
    _bricks(d, W * .04, H * .56, W * .24, H * .82, c, seed=5)
    _bricks(d, W * .78, H * .5, W * .97, H * .82, c, seed=6)
    d.polygon([(0, H * .84), (W, H * .84), (W, H), (0, H)], fill=c((126, 84, 58)))
    # measuring rod
    for k in range(8):
        d.rectangle([W * .74, H * (.44 + k * .05), W * .748, H * (.49 + k * .05)], fill=c((230, 60, 50) if k % 2 else (246, 240, 226)))
    return np.array(img).astype(np.float32)


@lru_cache(maxsize=6)
def desk_bg(mood):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * .5) / (W * .62)) ** 2 + ((yy - H * .46) / (H * .75)) ** 2)
    k = np.clip(1.05 - r, .12, 1)[..., None]
    base = np.zeros((H, W, 3), np.float32) + np.array((132, 78, 50) if mood != "night" else (70, 62, 84), np.float32)
    grain = np.sin(yy / px(7) + np.sin(xx / px(210)) * 3) * 5 + np.sin(yy / px(31) + np.sin(xx / px(330)) * 2) * 7
    out = (base + grain[..., None]) * k
    for i in range(1, 5):
        out[int(H * i / 5):int(H * i / 5) + px(4)] *= .55
    return np.clip(out, 0, 255)


@lru_cache(maxsize=6)
def ai_bg(mood):
    img = Image.new("RGB", (W, H), (8, 20, 30))
    d = ImageDraw.Draw(img)
    for i in range(33):
        x = W * i / 32
        d.line([(x, 0), (x, H * .72)], fill=(14, 46, 56), width=1)
        d.line([(W / 2 + (x - W / 2) * .7, H * .72), (W / 2 + (x - W / 2) * 3, H)], fill=(22, 84, 92), width=px(2))
    for i in range(14):
        y = H * .72 * i / 13
        d.line([(0, y), (W, y)], fill=(14, 46, 56), width=1)
        y = H * (.72 + .28 * (i / 13) ** 2)
        d.line([(0, y), (W, y)], fill=(22, 84, 92), width=px(2))
    a = np.array(img).astype(np.float32)
    add = np.zeros_like(a)
    cv2.ellipse(add, (W // 2, int(H * .72)), (int(W * .5), int(H * .12)), 0, 0, 360, (16, 70, 74), -1)
    small = cv2.GaussianBlur(cv2.resize(add, (W // 4, H // 4)), (0, 0), px(120) / 4)
    a += cv2.resize(small, (W, H))
    if mood == "dusk":
        a = a * np.array([2.4, .9, .6], np.float32) + np.array([18, 4, 0], np.float32)
    return np.clip(a, 0, 255)


BGS = {"mohenjo": mohenjo_bg, "indus_city": city_bg, "greatbath": bath_bg, "dig": dig_bg, "clay_desk": desk_bg, "ai_lab": ai_bg}


# ---------------------------------------------------------------- signs (public-domain, 4000+ year old shapes, redrawn simply)
ALL_SIGNS = ["fish", "jar", "man", "three", "wheel", "comb", "arrow", "diamond", "leaf", "trident", "bearer", "hill", "two", "crab", "gate"]


@lru_cache(maxsize=256)
def _mask(name, s):
    m = np.zeros((s, s), np.uint8)
    lw = max(2, int(s * .075))

    def P(*p):
        return [np.array([(int(x * s), int(y * s)) for x, y in p], np.int32)]

    def L(*p, closed=False):
        cv2.polylines(m, P(*p), closed, 255, lw, cv2.LINE_AA)

    def E(x, y, rx, ry, a0=0, a1=360):
        cv2.ellipse(m, (int(x * s), int(y * s)), (int(rx * s), int(ry * s)), 0, a0, a1, 255, lw, cv2.LINE_AA)

    if name == "fish":
        t = np.linspace(0, 1, 24)
        L(*[(.5 - .24 * math.sin(math.pi * k), .1 + .62 * k) for k in t], (.72, .9))
        L(*[(.5 + .24 * math.sin(math.pi * k), .1 + .62 * k) for k in t], (.28, .9))
    elif name == "jar":
        L((.2, .14), (.3, .2), (.24, .5), (.36, .84), (.64, .84), (.76, .5), (.7, .2), (.8, .14))
        L((.1, .26), (.27, .32))
        L((.9, .26), (.73, .32))
    elif name in ("man", "bearer"):
        E(.5, .17, .08, .08)
        L((.5, .26), (.5, .6), (.32, .9))
        L((.5, .6), (.68, .9))
        L((.28, .5), (.5, .34), (.72, .5))
        if name == "bearer":
            L((.08, .3), (.92, .3))
            L((.08, .3), (.08, .56))
            L((.92, .3), (.92, .56))
    elif name in ("two", "three"):
        for x in ((.38, .62) if name == "two" else (.25, .5, .75)):
            L((x, .22), (x, .78))
    elif name == "wheel":
        E(.5, .5, .36, .4)
        for a in range(0, 180, 60):
            r = math.radians(a + 90)
            L((.5 - .36 * math.cos(r), .5 - .4 * math.sin(r)), (.5 + .36 * math.cos(r), .5 + .4 * math.sin(r)))
    elif name == "comb":
        L((.14, .26), (.86, .26))
        for i in range(5):
            L((.14 + i * .18, .26), (.14 + i * .18, .78))
    elif name == "arrow":
        L((.5, .1), (.5, .9))
        L((.24, .4), (.5, .1), (.76, .4))
    elif name == "diamond":
        L((.5, .1), (.82, .5), (.5, .9), (.18, .5), closed=True)
        L((.34, .3), (.66, .7))
        L((.66, .3), (.34, .7))
    elif name == "leaf":
        L((.5, .92), (.5, .3))
        L((.5, .1), (.82, .42), (.6, .64), (.5, .55), (.4, .64), (.18, .42), closed=True)
    elif name == "trident":
        L((.5, .92), (.5, .1))
        L((.18, .14), (.22, .5), (.78, .5), (.82, .14))
    elif name == "hill":
        L((.06, .82), (.28, .24), (.5, .82), (.72, .24), (.94, .82), closed=True)
    elif name == "crab":
        E(.5, .55, .2, .22)
        L((.34, .4), (.14, .3), (.24, .12))
        L((.66, .4), (.86, .3), (.76, .12))
        L((.36, .7), (.16, .88))
        L((.64, .7), (.84, .88))
    elif name == "gate":
        L((.16, .86), (.16, .16), (.84, .16), (.84, .86), closed=True)
        L((.38, .86), (.38, .44), (.62, .44), (.62, .86))
    return m


def sign_sprite(name, size, col, shadow=True):
    s = px(size)
    m = _mask(name, s)
    pad = px(8)
    out = np.zeros((s + pad, s + pad, 4), np.uint8)
    if shadow:
        out[pad:, pad:, 3] = (m * .5).astype(np.uint8)
    a = m[..., None] / 255.0
    out[:s, :s, :3] = (np.array(col) * a).astype(np.uint8)
    out[:s, :s, 3] = np.maximum(out[:s, :s, 3], m)
    out[:s, :s, :3] = np.where(m[..., None] > 0, np.array(col, np.uint8), out[:s, :s, :3])
    return out


COLS = {"clay": (120, 62, 40), "white": (250, 242, 222), "teal": (90, 240, 220), "gold": (250, 200, 90), "red": (240, 90, 70), "dark": (58, 36, 28)}


def draw_signs(img, sg, t, p, dur):
    at = sg.get("at", 0.0)
    names = sg["names"]
    size, gap = sg.get("size", 150), sg.get("gap", 24)
    step = sg.get("step", 0.35)
    n = len(names)
    tot = n * px(size) + (n - 1) * px(gap)
    x0, y = W * sg.get("x", .5) - tot / 2, H * sg.get("y", .5)
    el = (p - at) * dur
    if el < 0:
        return
    if sg.get("box"):
        q = ease_out(min(1, el / .4))
        pad = px(34)
        a, b = int(x0 - pad), int(x0 + tot + pad)
        c, e = int(y - px(size) / 2 - pad), int(y + px(size) / 2 + pad)
        lay = img.copy()
        cv2.rectangle(lay, (a, c), (b, e), (224, 190, 142), -1)
        cv2.rectangle(lay, (a, c), (b, e), (140, 90, 60), px(7), cv2.LINE_AA)
        cv2.addWeighted(lay, q, img, 1 - q, 0, img)
    col = COLS.get(sg.get("color", "white"), (250, 242, 222))
    for i, nm in enumerate(names):
        k = n - 1 - i if sg.get("rtl") else i
        q = el - k * step
        if q < 0:
            continue
        s = sign_sprite(nm, size, col, sg.get("shadow", True))
        x = x0 + i * (px(size) + px(gap))
        dy = (1 - ease_out(min(1, q / .35))) * px(50) + math.sin(t * 1.6 + i) * px(4)
        alpha_blit(img, s, x, y - px(size) / 2 + dy, min(1, q / .25))
        if sg.get("q") and q > .4:
            w = text_sprite("?", 70, fnt="title", fill="yellow", stroke=6)
            alpha_blit(img, w, x + px(size) / 2 - w.shape[1] / 2, y + px(size) / 2 + px(34), min(1, (q - .4) / .3))


def draw_signcloud(img, sc, t, p, dur):
    if p < sc.get("at", 0):
        return
    rng = np.random.default_rng(sc.get("seed", 3))
    n = int(sc.get("n", 40))
    k = min(1.0, (p - sc.get("at", 0)) * dur / 1.5)
    col = COLS.get(sc.get("color", "teal"), (90, 240, 220))
    for i in range(n):
        x, y, z = rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(.4, 1)
        nm = ALL_SIGNS[int(rng.integers(0, len(ALL_SIGNS)))]
        if i > n * k:
            continue
        yy = ((y - t * .025 * z) % 1.1) - .05
        s = sign_sprite(nm, int(50 + 70 * z) // 10 * 10, col, False)
        alpha_blit(img, s, W * x + math.sin(t * .7 + i) * px(16) - s.shape[1] / 2, H * yy, .25 + .5 * z * (.7 + .3 * math.sin(t * 2 + i)))


# ---------------------------------------------------------------- seal
@lru_cache(maxsize=16)
def _seal_sprite(w, signs, tone):
    s = px(w)
    base = {"stone": (222, 206, 176), "clay": (196, 116, 76), "scan": (40, 96, 104)}[tone]
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([s * .03, s * .04, s * .99, s * .99], radius=s * .07, fill=(0, 0, 0, 110))
    d.rounded_rectangle([0, 0, s * .96, s * .96], radius=s * .07, fill=base + (255,))
    dk = tuple(int(v * .5) for v in base) + (255,)
    md = tuple(int(v * .78) for v in base) + (255,)
    lw = max(2, int(s * .012))
    d.rounded_rectangle([s * .035, s * .035, s * .925, s * .925], radius=s * .05, outline=md, width=lw)
    # one-horned animal, side view (simple cut-paper shape)
    def P(*pts):
        return [(x * s, y * s) for x, y in pts]
    d.polygon(P((.27, .52), (.36, .47), (.62, .49), (.75, .47), (.78, .56), (.76, .68), (.70, .70), (.36, .69), (.29, .64)), fill=md, outline=dk)
    d.polygon(P((.36, .47), (.30, .40), (.27, .33), (.19, .37), (.12, .44), (.14, .49), (.22, .47), (.27, .58)), fill=md, outline=dk)
    d.line(P((.25, .34), (.25, .25), (.18, .17), (.17, .13)), fill=dk, width=lw * 2, joint="curve")
    d.polygon(P((.28, .34), (.35, .31), (.31, .38)), fill=md, outline=dk)
    d.ellipse([s * .195, s * .385, s * .22, s * .41], fill=dk)
    for x in (.33, .39, .67, .73):
        d.polygon(P((x - .02, .67), (x + .025, .67), (x + .015, .87), (x - .012, .87)), fill=md, outline=dk)
    d.line(P((.78, .5), (.84, .6), (.83, .78)), fill=dk, width=lw * 2)
    # stand in front of the animal
    d.line(P((.15, .87), (.15, .62)), fill=dk, width=lw * 2)
    d.polygon(P((.09, .60), (.21, .60), (.19, .66), (.11, .66)), fill=md, outline=dk)
    d.rectangle([s * .11, s * .53, s * .19, s * .57], fill=md, outline=dk)
    a = np.array(im)
    n = len(signs)
    sz = min(.15, .58 / max(1, n))
    for i, nm in enumerate(signs):
        g = _mask(nm, max(8, int(sz * s)))
        x, y = int(s * (.32 + i * sz * 1.04)), int(s * .09)
        reg = a[y:y + g.shape[0], x:x + g.shape[1]]
        g = g[:reg.shape[0], :reg.shape[1]]
        k = g[..., None] / 255.0
        reg[..., :3] = (reg[..., :3] * (1 - k) + np.array(dk[:3]) * k).astype(np.uint8)
    rng = np.random.default_rng(2)
    nz = cv2.resize(rng.normal(0, 7, (s // 3 + 1, s // 3 + 1)).astype(np.float32), (s, s))[..., None]
    a[..., :3] = np.clip(a[..., :3] + nz, 0, 255).astype(np.uint8)
    return a


def draw_seal(img, sl, t, p, dur):
    at = sl.get("at", 0.0)
    if p < at:
        return
    w = sl.get("w", 480)
    spr = _seal_sprite(w, tuple(sl.get("signs", ["fish", "jar", "three", "man"])), sl.get("tone", "stone"))
    q = ease_out(min(1, (p - at) * dur / .5)) if at > 0 else 1.0
    cx, cy = W * sl.get("x", .5), H * sl.get("y", .5) + math.sin(t * 1.2) * px(6)
    if sl.get("glow"):
        add_glow(img, W * sl.get("x", .5), H * sl.get("y", .5), px(w) * .5, (255, 190, 110), px(90), .45 * q)
    if q < 1:
        z = .6 + .4 * q
        spr = cv2.resize(spr, (max(1, int(spr.shape[1] * z)), max(1, int(spr.shape[0] * z))))
    h_, w_ = spr.shape[:2]
    alpha_blit(img, spr, cx - w_ / 2, cy - h_ / 2, q)
    if sl.get("scan"):   # laser line moving up and down
        y = cy + math.sin(t * 2.1) * h_ * .46
        x0, x1 = int(cx - w_ * .58), int(cx + w_ * .56)
        y0, y1 = int(max(0, y - px(70))), int(min(H, y))
        if y1 > y0:
            reg = img[y0:y1, max(0, x0):x1].astype(np.float32)
            g = np.linspace(0, .45, y1 - y0)[:, None, None]
            img[y0:y1, max(0, x0):x1] = (reg * (1 - g) + np.array([60, 250, 220]) * g).astype(np.uint8)
        cv2.line(img, (x0, int(y)), (x1, int(y)), (150, 255, 236), px(5), cv2.LINE_AA)
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            a, b = int(cx + sx * w_ * .56), int(cy + sy * h_ * .56)
            cv2.line(img, (a, b), (a - sx * px(50), b), (90, 240, 220), px(5), cv2.LINE_AA)
            cv2.line(img, (a, b), (a, b - sy * px(50)), (90, 240, 220), px(5), cv2.LINE_AA)


# ---------------------------------------------------------------- signboard
BOARD = ["wheel", "arrow", "jar", "wheel", "leaf", "diamond", "wheel", "gate", "trident", "wheel"]


def draw_signboard(img, sb, t, p, dur):
    at = sb.get("at", 0.0)
    if p < at:
        return
    el = (p - at) * dur
    w = px(sb.get("w", 1640))
    h = int(w * .13)
    cx, cy = W * sb.get("x", .5), H * sb.get("y", .4)
    lay = np.zeros((h + px(20), w + px(20), 4), np.uint8)
    im = Image.fromarray(lay)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([px(12), px(12), w + px(12), h + px(12)], radius=px(10), fill=(0, 0, 0, 120))
    d.rounded_rectangle([0, 0, w, h], radius=px(10), fill=(98, 60, 38, 255), outline=(60, 36, 24, 255), width=px(8))
    for k in range(1, 5):
        d.line([(px(10), h * k / 5), (w - px(10), h * k / 5)], fill=(80, 48, 30, 255), width=px(3))
    lay = np.array(im)
    alpha_blit(img, lay, cx - w / 2, cy - h / 2, min(1, el / .4))
    sz = int(w / 10 * .74)
    step = sb.get("step", .3)
    for i, nm in enumerate(BOARD):
        q = el - .4 - i * step
        if q < 0:
            continue
        m = _mask(nm, sz)
        s = np.dstack([np.full((sz, sz, 3), (252, 248, 236), np.uint8), m])
        alpha_blit(img, s, cx - w / 2 + w * (i + .5) / 10 - sz / 2, cy - sz / 2, min(1, q / .25))
    if sb.get("shine", True):
        add_glow(img, cx, cy, w * .3, (255, 220, 160), px(120), .18 + .06 * math.sin(t * 2))


# ---------------------------------------------------------------- rosetta-style stone
def draw_rosetta(img, rs, t, p, dur):
    at = rs.get("at", 0.0)
    if p < at:
        return
    el = (p - at) * dur
    w, h = px(rs.get("w", 560)), px(rs.get("w", 560) * 1.25)
    cx, cy = W * rs.get("x", .32), H * rs.get("y", .5)
    x0, y0 = cx - w / 2, cy - h / 2
    pts = np.array([(x0 + w * a, y0 + h * b) for a, b in ((.06, .1), (.3, .0), (.72, .03), (.93, .16), (1, .5), (.96, .93), (.7, 1), (.1, .98), (0, .55))], np.int32)
    cv2.fillPoly(img, [pts + px(14)], (18, 14, 12), cv2.LINE_AA)
    cv2.fillPoly(img, [pts], (74, 74, 82), cv2.LINE_AA)
    cv2.polylines(img, [pts], True, (120, 120, 130), px(6), cv2.LINE_AA)
    rng = np.random.default_rng(5)
    for b in range(3):
        if el < .4 + b * .7:
            continue
        col = ((250, 200, 90), (150, 220, 240), (240, 240, 230))[b]
        top = y0 + h * (.12 + b * .285)
        for r in range(5):
            y = top + r * h * .048
            x = x0 + w * .11
            while x < x0 + w * .86:
                l = px(rng.uniform(8, 34)) if b else px(16)
                if b == 0:
                    k = int(rng.integers(0, 3))
                    q = (int(x + l / 2), int(y))
                    if k == 0:
                        cv2.circle(img, q, px(8), col, px(3), cv2.LINE_AA)
                    elif k == 1:
                        cv2.line(img, (q[0], q[1] - px(9)), (q[0], q[1] + px(9)), col, px(4), cv2.LINE_AA)
                    else:
                        cv2.polylines(img, [np.array([(q[0] - px(8), q[1] + px(7)), (q[0], q[1] - px(8)), (q[0] + px(8), q[1] + px(7))], np.int32)], True, col, px(3), cv2.LINE_AA)
                elif b == 1:
                    cv2.ellipse(img, (int(x + l / 2), int(y)), (int(l / 2), px(6)), 0, 180 * (r % 2), 180 + 180 * (r % 2), col, px(3), cv2.LINE_AA)
                else:
                    cv2.line(img, (int(x), int(y)), (int(x + l), int(y)), col, px(5), cv2.LINE_AA)
                x += l + px(12)
        lab = (rs.get("labels") or ["1", "2", "3"])[b]
        s = text_sprite(lab, 58, fnt="title", fill=col, stroke=6)
        alpha_blit(img, s, cx + w / 2 + px(40), top + h * .09 - s.shape[0] / 2)


# ---------------------------------------------------------------- brick railway
def draw_loco(img, lo, t, p, dur):
    y = H * lo.get("y", .8)
    _y = int(y)
    rng = np.random.default_rng(3)
    for r in range(3):
        for i in range(44):
            x = int(W * i / 42 - (px(22) if r % 2 else 0))
            c = rng.uniform(.8, 1.15)
            cv2.rectangle(img, (x, _y + px(26) + r * px(24)), (x + px(42), _y + px(46) + r * px(24)), tuple(int(v * c) for v in (186, 100, 62)), -1)
    cv2.line(img, (0, _y + px(16)), (W, _y + px(16)), (70, 70, 78), px(12))
    k = min(1.0, max(0.0, (p - lo.get("at", 0)) / max(.01, lo.get("until", 1.0) - lo.get("at", 0))))
    x = int(-W * .5 + W * 1.25 * k)
    u = px(1000) / 1000
    dk, md = (38, 36, 42), (120, 34, 30)

    def R(a, b, c, d, col):
        cv2.rectangle(img, (int(x + a * u), int(y + b * u)), (int(x + c * u), int(y + d * u)), col, -1)
    for car in range(2):
        ox = -420 * (car + 1)
        R(ox, -190, ox + 380, -40, (92, 58, 40))
        for j in range(8):
            R(ox + 8 + j * 46, -222 - 14 * (j % 2), ox + 48 + j * 46, -190, (190, 104, 66))
        for wx in (70, 300):
            cv2.circle(img, (int(x + (ox + wx) * u), int(y - 26 * u)), int(40 * u), dk, -1, cv2.LINE_AA)
    R(0, -300, 170, -40, md)
    R(30, -270, 130, -180, (236, 200, 130))
    R(-14, -320, 190, -296, dk)
    R(170, -220, 520, -70, dk)
    cv2.circle(img, (int(x + 520 * u), int(y - 145 * u)), int(75 * u), (56, 54, 62), -1, cv2.LINE_AA)
    R(430, -310, 476, -215, dk)
    R(420, -330, 486, -306, dk)
    for i, wx in enumerate((70, 210, 340, 470)):
        r = int((52 if i < 3 else 36) * u)
        c = (int(x + wx * u), int(y - r + 12 * u))
        cv2.circle(img, c, r, md, -1, cv2.LINE_AA)
        cv2.circle(img, c, r, dk, max(2, int(8 * u)), cv2.LINE_AA)
        a = t * 5
        cv2.line(img, (int(c[0] - r * math.cos(a)), int(c[1] - r * math.sin(a))), (int(c[0] + r * math.cos(a)), int(c[1] + r * math.sin(a))), dk, max(2, int(7 * u)), cv2.LINE_AA)
    lay = img.copy()
    for i in range(9):
        q = (t * .8 + i / 9) % 1
        cv2.circle(lay, (int(x + (452 - q * 420) * u), int(y - (340 + q * 170) * u)), int((26 + 70 * q) * u), (224, 218, 210), -1, cv2.LINE_AA)
    cv2.addWeighted(lay, .5, img, .5, 0, img)


# ---------------------------------------------------------------- cylinder seal
def draw_rollseal(img, rs, t, p, dur):
    k = ease(min(1.0, max(0.0, (p - rs.get("at", 0)) / max(.01, rs.get("until", .8) - rs.get("at", 0)))))
    x0, x1, y0, y1 = int(W * .12), int(W * .88), int(H * .34), int(H * .74)
    cv2.rectangle(img, (x0 + px(12), y0 + px(14)), (x1 + px(12), y1 + px(14)), (24, 16, 12), -1)
    cv2.rectangle(img, (x0, y0), (x1, y1), (196, 140, 98), -1)
    xr = int(x0 + (x1 - x0) * k)
    clay, dk = (222, 170, 124), (132, 84, 56)
    pic = img.copy()

    def man(cx, s, sit=False, small=False):
        hh = (y1 - y0) * (.8 if not small else .42) * s
        b = y1 - px(26) - (px(120) if small else 0)
        cx = int(W * cx)
        cv2.circle(pic, (cx, int(b - hh)), int(hh * .11), clay, -1, cv2.LINE_AA)
        body = [(cx - hh * .13, b - hh * .87), (cx + hh * .13, b - hh * .87), (cx + hh * .2, b), (cx - hh * .2, b)]
        cv2.fillPoly(pic, [np.array(body, np.int32)], clay, cv2.LINE_AA)
        cv2.polylines(pic, [np.array(body, np.int32)], True, dk, px(4), cv2.LINE_AA)
        cv2.line(pic, (cx, int(b - hh * .72)), (int(cx + hh * .3), int(b - hh * .6)), clay, px(16), cv2.LINE_AA)
        for j in range(1, 4):
            cv2.line(pic, (int(cx - hh * .17), int(b - hh * .2 * j)), (int(cx + hh * .17), int(b - hh * .2 * j)), dk, px(3), cv2.LINE_AA)
    man(.24, .95)
    man(.36, .9)
    man(.62, 1.0)
    man(.655, .8, small=True)
    # wedge writing column
    rng = np.random.default_rng(9)
    for c in range(3):
        for r in range(7):
            cx, cy = W * (.745 + c * .04), y0 + (y1 - y0) * (.12 + r * .12)
            a = rng.uniform(-.6, 1.6)
            l = px(26)
            tip = (int(cx + math.cos(a) * l), int(cy + math.sin(a) * l))
            tri = np.array([(cx - px(8), cy - px(8)), (cx + px(8), cy - px(4)), (cx - px(2), cy + px(10))], np.int32)
            cv2.fillPoly(pic, [tri], dk, cv2.LINE_AA)
            cv2.line(pic, (int(cx), int(cy)), tip, dk, px(5), cv2.LINE_AA)
    img[y0:y1, x0:max(x0 + 1, xr)] = pic[y0:y1, x0:max(x0 + 1, xr)]
    if k < 1:
        w = px(120)
        a, b = y0 - px(40), y1 + px(40)
        xs = np.arange(-w // 2, w // 2)
        shade = np.sqrt(np.clip(1 - (xs / (w / 2)) ** 2, 0, 1))[None, :, None]
        X0, X1 = max(0, xr - w // 2), min(W, xr - w // 2 + len(xs))
        cyl = (np.array([70, 104, 96]) * (.35 + .75 * shade)).astype(np.uint8)
        img[a:b, X0:X1] = np.repeat(cyl, b - a, 0)[:, :X1 - X0]
        for r in range(6):
            yy = int(a + (b - a) * (.14 + r * .14))
            xx = int(xr + math.sin(t * 6 + r) * w * .34)
            cv2.circle(img, (xx, yy), px(9), (24, 44, 40), px(4), cv2.LINE_AA)


def _many(v):
    return v if isinstance(v, list) else ([v] if v else [])


KEYS = ("seal", "signs", "signboard", "rosetta", "loco", "rollseal", "signcloud")


def draw_all(img, scene, t, p, dur):
    if scene.get("signcloud"):
        draw_signcloud(img, scene["signcloud"], t, p, dur)
    if scene.get("loco"):
        draw_loco(img, scene["loco"], t, p, dur)
    if scene.get("rollseal"):
        draw_rollseal(img, scene["rollseal"], t, p, dur)
    if scene.get("rosetta"):
        draw_rosetta(img, scene["rosetta"], t, p, dur)
    if scene.get("signboard"):
        draw_signboard(img, scene["signboard"], t, p, dur)
    for s in _many(scene.get("seal")):
        draw_seal(img, s, t, p, dur)
    for s in _many(scene.get("signs")):
        draw_signs(img, s, t, p, dur)


def fx_dust(img, t, n=70, seed=12):
    """Warm dust floating in the light."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        x, y, s = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.5, 4)
        xx = (x + t * px(18) * s / 3) % W
        yy = (y + math.sin(t * .8 + i) * px(20)) % H
        cv2.circle(img, (int(xx), int(yy)), px(s), (252, 222, 170), -1, cv2.LINE_AA)
