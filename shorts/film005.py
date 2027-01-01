"""Short 005 'Boss ki call': graphite pencil sketch on drawing paper, only signal red (and the gold bangles) keep their colour. Hatching is made from the light of each frame."""
import math
import cv2, numpy as np, skia
from people import *
R_, GO, PAP, K = "#e3141c", "#f5b400", "#efece4", "#161618"
KAM = dict(skin="#e0b48c", hair="#17130f", beard=.35, age=.25, top="#f2f2f0", style="shirt", hstyle="side", moustache=True, legs="#3a3a40")
KAM2 = dict(KAM, top="#55555c", beard=.5, age=.35)
BOS = dict(skin="#e3bc98", hair="#8d8a88", beard=0, age=.9, top="#2b2b30", style="shirt", hstyle="side", moustache=True, glasses=True, legs="#232327", brow_c="#77726e", beard_c="#8d8a88")
BOS2 = dict(BOS, top="#8f8f94", beard=.3)
WIF = dict(skin="#d6a780", hair="#1b1514", age=.1, top="#d9d6d0", style="dupatta", shawl="#b9b6b0", female=True, hstyle="cover", legs="#8d8a86")
GIRL = dict(skin="#d6a780", hair="#1b1514", age=0, top="#a9a9ae", style="shirt", female=True, hstyle="long", legs="#55555c")
def u(t): return t - NOW[1]
def dur(): return NOW[2] - NOW[1]
def cam(c, z=1, x=0, y=0, r=0, t=0, sh=0): c.translate(540 + sh * math.sin(t * 61), 960 + sh * math.cos(t * 47)); c.rotate(r); c.scale(z, z); c.translate(-540 + x, -960 + y)
def hit(t, e, d=.3, k=18): return k * (1 - (t - e) / d) ** 2 if 0 <= t - e < d else 0
# ---------------- pencil engine ----------------
_tx = {}
def tex():
    if not _tx:
        r = np.random.default_rng(5); y, x = np.mgrid[0:H + 40, 0:W + 40].astype(np.float32); n = lambda s, k: cv2.resize(r.normal(0, 1, (s, s)).astype(np.float32), (W + 40, H + 40), interpolation=cv2.INTER_CUBIC) * k
        for i, (a, b, p) in enumerate(((.78, .62, 11.), (.7, -.71, 12.5))): q = np.sin((x * a + y * b + n(26, 5) + n(7, 14)) * 2 * np.pi / p); _tx[i] = np.clip((q + .15 + n(90, .28)) * 1.5, 0, 1).astype(np.float32)
        _tx["g"] = (1 + cv2.GaussianBlur(r.normal(0, 1, (H + 40, W + 40)).astype(np.float32), (0, 0), .8) * .085).astype(np.float32)
    return _tx
def pencil(a, t):
    T = tex(); k = int(t * 9) % 4; o, p = ((0, 0), (17, 9), (6, 29), (31, 21))[k]; s = lambda q: T[q][p:p + H, o:o + W]; R, G, B = a[..., 0], a[..., 1], a[..., 2]; g = (R * .3 + G * .59 + B * .11) / 255
    mr = np.clip((R - np.maximum(G, B) - 92) / 45, 0, 1); mg = np.clip((np.minimum(R, G) - B - 95) / 40, 0, 1); m = np.maximum(mr, mg)
    h1, h2, pg = s(0), s(1), s("g"); ink = np.clip((.66 - g) / .28, 0, 1) * h1 * .42 + np.clip((.40 - g) / .22, 0, 1) * h2 * .42; d = cv2.GaussianBlur(g, (0, 0), 1.1) - cv2.GaussianBlur(g, (0, 0), 3.4); e = np.clip((-d - .010) * 13, 0, 1)
    v = (np.clip(g, 0, 1) ** .88) * (1 - ink) * (1 - .72 * e) * pg; out = cv2.merge([22 + v * 224, 22 + v * 220, 26 + v * 208]); mx = np.maximum(np.maximum(R, G), 1) / 228.; w = np.clip(mx, .25, 1.12) * (1 - .30 * np.clip((.9 - mx) * 2, 0, 1) * h1) * (1 - .6 * e) * (.94 + .06 * h2) * pg
    hue = cv2.merge([np.full_like(g, 232.), 24 + mg * 158, 30 - mg * 8]); m = m[..., None]; return np.clip(out * (1 - m) + hue * w[..., None] * m, 0, 255).astype(np.uint8)
def sk_(f):
    """Shot = f(canvas, t, E) draws the picture and returns a function that draws the captions on top (captions stay clean)."""
    def g(c, t, E):
        s = skia.Surface(W, H); q = s.getCanvas(); q.clear(col(PAP)); q.save(); cp = f(q, t, E); q.restore(); a = s.toarray(colorType=skia.kRGB_888x_ColorType)[..., :3].astype(np.float32); b = pencil(a, t); c.drawImage(skia.Image.fromarray(np.ascontiguousarray(np.dstack([b, np.full((H, W), 255, np.uint8)])), colorType=skia.kRGBA_8888_ColorType), 0, 0); cp and cp(c)
    g.__name__ = f.__name__; return g
# ---------------- captions: marker letters + a red pencil line ----------------
def cap(c, s, x, y, size, t, fg=K, hl=PAP, line=True, rot=-2, box=None):
    if t < 0: return
    w0 = skia.Font(tf("t"), size).measureText(s); size *= min(1, 900 / w0); w = skia.Font(tf("t"), size).measureText(s) / 2; k = 1 + .45 * (1 - eo(t / .17)); a = cl(t / .05); c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k)
    if box: r = np.random.default_rng(len(s)); q = [(-w - 34, -size * 1.04), (w + 30, -size * 1.0), (w + 38, size * .17), (-w - 26, size * .22)]; c.drawPath(path([(X + r.uniform(-7, 7), Y + r.uniform(-7, 7)) for X, Y in q]), P(box, a))
    elif line:
        z = ease((t - .08) / .3)
        if z > 0: p = skia.Path(); p.moveTo(-w, size * .2); [p.lineTo(-w + 2 * w * z * i / 12, size * .2 + 7 * math.sin(i * 2.1 + int(t * 9))) for i in range(13)]; c.drawPath(p, P(R_, a, sw=15))
    c.restore(); pop(c, s, x, y, size, .2 + t if t > .2 else t, fg, rot, stroke=0 if box else 26, sh=hl)
def say(c, s, x, y, w, h, size, t, tail, bg="#ffffff", fg=K):
    if t < 0: return
    k = back(t / .25); c.save(); c.translate(x, y); c.scale(k, k); q = skia.Path(); q.addOval(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)); sg = 1 if tail[1] > 0 else -1; q = skia.Op(q, path([(tail[0] * .3 - 46, sg * h * .3), (tail[0] * .3 + 46, sg * h * .3), tail]), skia.PathOp.kUnion_PathOp) or q; c.drawPath(q, P(bg)); c.drawPath(q, P(K if bg != K else PAP, sw=9)); L = s.split("|"); [text(c, z, 0, (i - (len(L) - 1) / 2) * size * 1.12 + size * .36, size, fg, f="t", shadow=False) for i, z in enumerate(L)]; c.restore()
# ---------------- things ----------------
def rr(x, y, w, h, r=14): return skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
def box_(c, x, y, w, h, h_="#8a8a8e", r=14, edge=True): c.drawRRect(rr(x, y, w, h, r), P("#fff", shader=lin((x, 0), (x + w, 0), [col(mixc(h_, "#ffffff", .25)), col(h_), col(shade(h_, .7))]))); edge and c.drawRRect(rr(x, y, w, h, r), P(K, sw=6))
def shadow(c, x, y, w, a=.35): c.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - w * .07, w, w * .14), P("#000000", a, blur=16))
def chair(c, x, y, s, turn=0.0):
    """Red office chair, x,y = floor. turn in radians turns it round its stem."""
    shadow(c, x, y, 330 * s); c.save(); c.translate(x, y); c.scale(s, s); q = math.cos(turn); f = .35 + .65 * abs(q); side = math.sin(turn)
    for a in range(5): an = a * 1.2566 + turn; c.drawLine(0, -70, 125 * math.cos(an), -18 + 22 * math.sin(an), P(K, sw=17)); c.drawCircle(125 * math.cos(an), -6 + 22 * math.sin(an), 15, P("#3a3a40"))
    c.drawLine(0, -70, 0, -190, P("#55555c", sw=24)); red = lambda a, b: P("#fff", shader=lin((-150 * f, 0), (150 * f, 0), [col("#a80d14"), col(R_), col("#f02a30"), col("#b81018")]))
    B = rr(-132 * f + side * 60, -560, 264 * f, 320, 60); S = rr(-150 * f - side * 10, -240, 300 * f, 74, 34)
    for z in ((S, B) if q < 0 else (B, S)): c.drawRRect(z, red(0, 0)); c.drawRRect(z, P("#4a0508", sw=6))
    if q > 0: [c.drawLine(-90 * f + side * 60, -470 + i * 78, 90 * f + side * 60, -470 + i * 78, P("#7a0a10", .8, sw=6)) for i in range(3)]
    for z in (-1, 1): X = z * 168 * f; c.drawLine(X, -190, X, -330, P(K, sw=14)); c.drawRRect(rr(X - 46 * f, -346, 92 * f, 26, 12), P(K))
    c.restore()
def office(c, t, y=1400, dark=0, win=True):
    g = lambda h: mixc(h, "#1c1c20", dark); sky(c, [g("#c9c7c2"), g("#e6e3db"), g("#d2cfc8")]); win and [(c.drawRect(skia.Rect.MakeXYWH(80 + i * 330, 560, 270, 470), P(g("#f7f5ef"))), [c.drawRect(skia.Rect.MakeXYWH(92 + i * 330 + j * 52, 1030 - h, 46, h), P(g("#a9a8a8"))) for j, h in enumerate(((180, 260, 140, 300, 210), (300, 160, 240, 190, 280), (200, 310, 170, 250, 150))[i])], c.drawRect(skia.Rect.MakeXYWH(80 + i * 330, 560, 270, 470), P(K, sw=12)), c.drawLine(215 + i * 330, 560, 215 + i * 330, 1030, P(K, sw=7))) for i in range(3)]
    c.drawRect(skia.Rect.MakeLTRB(-500, y, 1600, 2600), P("#fff", shader=lin((0, y), (0, 1920), [col(g("#a5a29c")), col(g("#6c6a68"))]))); c.drawRect(skia.Rect.MakeLTRB(-500, y - 18, 1600, y), P(K)); [c.drawLine(540 + i * 110, y, 540 + i * 420, 1950, P(K, .25, sw=4)) for i in range(-4, 5)]
def desk(c, x, y, w, h=300): shadow(c, x, y + h, w * 1.1); box_(c, x - w / 2 + 30, y + 30, w - 60, h - 30, "#6a6a6e", 6); box_(c, x - w / 2, y, w, 44, "#3c3c42", 8); [c.drawRect(skia.Rect.MakeXYWH(x + w * .18, y + 70 + i * 95, w * .22, 74), P(K, sw=5)) for i in range(2 if h > 250 else 1)]
def tie(c, x, y, s, k=1.0, sway=0, loose=0):
    """Red tie for a bust(): x,y = face centre, s = bust scale."""
    c.save(); c.translate(x, y); c.scale(s, s); c.translate(0, 178 + 26 * loose); c.rotate(sway); c.drawPath(path([(-22, 0), (22, 0), (14, 36), (-14, 36)]), P("#b80f16")); L = 36 + 290 * k; c.drawPath(path([(-14, 36), (14, 36), (38, L - 30), (0, L + 16), (-38, L - 30)]), P("#fff", shader=lin((-36, 0), (36, 0), [col("#a80d14"), col(R_), col("#c01219")]))); [c.drawLine(-w, 84 + i * 70 + w * .25, w, 84 + i * 70 - w * .25, P("#ffffff", .5, sw=7)) for i in range(4) if 100 + i * 70 < L for w in [9 + 24 * (48 + i * 70) / max(1, L - 66)]]; c.restore()
def hp(x, y, s, pose, side="ra", mirror=False, sit=False):
    """Where the hand of person() is."""
    p = dict(REST); p.update(pose); ta = math.radians(p["torso"]); S = (math.sin(ta) * 168, -math.cos(ta) * 168); o = (S[0] + 30, S[1] + 28) if side == "ra" else (S[0] - 26, S[1] + 26); a, b = map(math.radians, p[side]); X, Y = o[0] + math.sin(a) * 88 + math.sin(b) * 104, o[1] + math.cos(a) * 88 + math.cos(b) * 104; return x + X * s * (-1 if mirror else 1), y + (Y - (0 if sit else 236)) * s
def ptie(c, x, y, s, torso=0, mirror=False, sit=False): c.save(); c.translate(x, y - (0 if sit else 236 * s)); c.scale(-s if mirror else s, s); ta = math.radians(torso); c.rotate(torso); c.drawPath(path([(8, -160), (24, -160), (27, -62), (17, -46), (7, -62)]), P(R_)); c.restore()
def mug(c, x, y, s, t=0, steam=False):
    c.save(); c.translate(x, y); c.scale(s, s); q = skia.Path(); q.addArc(skia.Rect.MakeXYWH(40, -60, 90, 100), -90, 190); c.drawPath(q, P(K, sw=30)); c.drawPath(q, P("#f4f2ec", sw=18)); box_(c, -80, -90, 160, 170, "#f4f2ec", 18); c.drawPath(path([(0, 26), (-36, -14), (-20, -38), (0, -22), (20, -38), (36, -14)]), P(R_)); steam and [c.drawPath(curve([(-30 + k * 60 + 12 * math.sin(t * 3 + i), -110 - i * 34) for i in range(4)], False), P("#77777c", .8, sw=8)) for k in (0, 1)]; c.restore()
def photo(c, x, y, s, rot, t):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); box_(c, -130, -160, 260, 320, "#5a5a60", 10); c.drawRect(skia.Rect.MakeLTRB(-104, -134, 104, 134), P("#f2efe8")); c.save(); c.clipRect(skia.Rect.MakeLTRB(-104, -134, 104, 134)); bust(c, 0, -10, .78, t, GIRL, dict(smile=.9, open=.85)); c.restore(); c.drawRect(skia.Rect.MakeLTRB(-104, -134, 104, 134), P(K, sw=5)); c.restore()
def carton(c, x, y, w, h, back_=False):
    if back_: c.drawPath(path([(x - w / 2, y - h / 2), (x - w / 2 + 50, y - h / 2 - 90), (x + w / 2 - 50, y - h / 2 - 90), (x + w / 2, y - h / 2)]), P("#6d6a66")); c.drawPath(path([(x - w / 2, y - h / 2), (x - w / 2 + 50, y - h / 2 - 90), (x + w / 2 - 50, y - h / 2 - 90), (x + w / 2, y - h / 2)]), P(K, sw=7)); return
    c.drawPath(path([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2 - 24, y + h / 2), (x - w / 2 + 24, y + h / 2)]), P("#fff", shader=lin((x - w / 2, 0), (x + w / 2, 0), [col("#c9c6bf"), col("#b0ada6"), col("#85827d")]))); c.drawPath(path([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2 - 24, y + h / 2), (x - w / 2 + 24, y + h / 2)]), P(K, sw=8)); c.drawRRect(rr(x - w * .12, y - h * .16, w * .24, h * .2, 20), P("#3a3a40"))
def room(c, t, y=1480, dark=0):
    g = lambda h: mixc(h, "#1a1a1e", dark); sky(c, [g("#dcd9d2"), g("#eeebe3"), g("#d5d2cb")]); [c.drawLine(i * 120 - 30, -50, i * 120 - 30, y, P(K, .10, sw=5)) for i in range(10)]; c.drawRect(skia.Rect.MakeLTRB(-500, y, 1600, 2600), P(g("#9c9994"))); c.drawRect(skia.Rect.MakeLTRB(-500, y - 20, 1600, y), P(g("#4a4a50"))); [c.drawLine(-50, y + 70 + i * 90, 1130, y + 70 + i * 90, P(K, .25, sw=4)) for i in range(5)]
def tree(c, x, y, s, t, k=0): c.drawPath(path([(x - 26 * s, y), (x - 12 * s, y - 320 * s), (x + 12 * s, y - 320 * s), (x + 26 * s, y)]), P("#4a4a4e")); r = np.random.default_rng(k + 3); [c.drawCircle(x + r.uniform(-130, 130) * s + 5 * math.sin(t * 1.5 + i), y + r.uniform(-520, -290) * s, r.uniform(50, 86) * s, P(["#8b8b8e", "#a4a4a6", "#6f6f73"][i % 3])) for i in range(13)]
def park(c, t, y=1420, dark=0):
    g = lambda h: mixc(h, "#232328", dark); sky(c, [g("#f4f1ea"), g("#dedbd4")]); [c.drawRect(skia.Rect.MakeXYWH(-30 + i * 125, 760 - h, 110, 700 + h), P(g("#cfccc6"))) for i, h in enumerate((60, 200, 120, 260, 30, 180, 230, 90, 160))]; c.drawRect(skia.Rect.MakeLTRB(-500, y - 90, 1600, 2600), P(g("#b3b1ab"))); tree(c, 130, y, 1.35, t, 1); tree(c, 960, y + 10, 1.5, t, 2); c.drawPath(curve([(-300, y + 120), (540, y + 60), (1400, y + 130), (1400, 2600), (-300, 2600)]), P(g("#8f8d88")))
def bench(c, x, y, w): shadow(c, x, y + 170, w * 1.1); [box_(c, x - w / 2, y - 230 + i * 66, w, 46, "#5a5a5f", 8) for i in range(3)]; box_(c, x - w / 2 - 20, y, w + 40, 44, "#4a4a50", 8); [c.drawRect(skia.Rect.MakeXYWH(x + k * w * .4 - 15, y + 40, 30, 130), P(K)) for k in (-1, 1)]
def leaf(c, t, n=9, h="#55555a"):
    r = np.random.default_rng(5)
    for i in range(n): z = (t * r.uniform(.2, .4) + r.uniform(0, 1)) % 1; c.save(); c.translate(r.uniform(0, 1100) + 90 * math.sin(z * 7 + i), -40 + z * 1950); c.rotate(t * 120 + i * 50); c.drawPath(curve([(0, -24), (13, 0), (0, 24), (-13, 0)]), P(h)); c.restore()
def bangles(c, x, y, s, t, n=4):
    for i in range(n):
        X, Y = x + (i - (n - 1) / 2) * 62 * s, y + (i % 2) * 24 * s; q = skia.Rect.MakeXYWH(X - 105 * s, Y - 52 * s, 210 * s, 104 * s); c.drawOval(q, P("#8a5a00", sw=27 * s)); c.drawOval(q, P(GO, sw=19 * s)); q.offset(0, -4 * s); c.drawOval(q, P("#ffe680", sw=5 * s)); [c.drawCircle(X + 105 * s * math.cos(a), Y + 52 * s * math.sin(a), 6 * s, P("#a86e00")) for a in np.arange(0, 6.28, .52)]
    for i in range(6): z = (t * 1.3 + i * .37) % 1; X, Y = x + 190 * s * math.cos(i * 2.2), y - 20 * s + 90 * s * math.sin(i * 3.1); g = 34 * s * math.sin(z * 3.14); c.drawLine(X - g, Y, X + g, Y, P("#ffcf20", sw=7)); c.drawLine(X, Y - g, X, Y + g, P("#ffcf20", sw=7))
def tiffin(c, x, y, s, k=0):
    """Steel lunch box seen from above-front. k 0 closed .. 1 lid lifted."""
    c.save(); c.translate(x, y); c.scale(s, s); shadow(c, 0, 210, 720, .5); box_(c, -300, -40, 600, 240, "#c5c5c8", 60); c.drawOval(skia.Rect.MakeXYWH(-300, -130, 600, 200), P("#77777c")); c.drawOval(skia.Rect.MakeXYWH(-272, -112, 544, 168), P("#e9e9ea")); c.drawOval(skia.Rect.MakeXYWH(-300, -130, 600, 200), P(K, sw=8)); c.restore()
def lid(c, x, y, s, k): c.save(); c.translate(x + 90 * k * s, y - 150 * s - 520 * k * s); c.rotate(-26 * k); c.scale(s, s); c.drawOval(skia.Rect.MakeXYWH(-312, -60, 624, 210), P("#8d8d92")); c.drawOval(skia.Rect.MakeXYWH(-312, -90, 624, 200), P("#fff", shader=lin((-300, 0), (300, 0), [col("#a5a5a9"), col("#f4f4f4"), col("#9a9a9f")]))); c.drawOval(skia.Rect.MakeXYWH(-312, -90, 624, 200), P(K, sw=8)); c.drawOval(skia.Rect.MakeXYWH(-60, -34, 120, 46), P("#5a5a60")); c.restore()
def laptop(c, x, y, s, t, back_=False):
    c.save(); c.translate(x, y); c.scale(s, s); box_(c, -170, -230, 340, 220, "#2f2f35", 14)
    if not back_: c.drawRect(skia.Rect.MakeLTRB(-150, -212, 150, -30), P("#f5f3ee")); n = int(t * 7) % 9; [c.drawRect(skia.Rect.MakeXYWH(-130, -194 + i * 18, 60 + (i * 67) % 180, 9), P("#77777c" if i % 3 else R_)) for i in range(n)]
    else: c.drawCircle(0, -120, 20, P("#8a8a90"))
    c.drawPath(path([(-170, -10), (170, -10), (215, 26), (-215, 26)]), P("#8a8a90")); c.drawPath(path([(-170, -10), (170, -10), (215, 26), (-215, 26)]), P(K, sw=5)); c.restore()
def phone(c, x, y, s, rot, t, name="", ring=True):
    c.save(); c.translate(x, y); c.rotate(rot + (2.2 * math.sin(t * 55) if ring else 0)); c.scale(s, s); c.drawRRect(rr(-190, -380, 380, 760, 54), P(K)); c.drawRRect(rr(-168, -356, 336, 712, 38), P("#f7f5ef")); c.drawCircle(0, -170, 88, P("#8a8a90")); c.drawCircle(0, -196, 32, P("#efece4")); c.drawOval(skia.Rect.MakeXYWH(-54, -154, 108, 62), P("#efece4")); text(c, name, 0, 6, 76, R_, shadow=False); text(c, "Calling" + "." * (1 + int(t * 4) % 3), 0, 74, 40, K, f="s", shadow=False)
    for X, h in ((-90, R_), (90, "#55555c")): z = (t * 1.8) % 1; X > 0 and c.drawCircle(X, 236, 56 + 44 * z, P(K, .5 * (1 - z), sw=6)); c.drawCircle(X, 236, 54, P(h)); c.save(); c.translate(X, 236); c.rotate(135 if X < 0 else 0); c.drawPath(curve([(-26, -20), (-12, -26), (-4, -8), (-12, 0), (2, 14), (12, 6), (28, 14), (22, 28), (0, 26), (-24, 4)]), P("#ffffff")); c.restore()
    c.restore()
def rays(c, x, y, h, a=.3, n=16, rot=0):
    for i in range(n): an = math.radians(rot + i * 360 / n); w = math.pi / n * .5; c.drawPath(path([(x, y), (x + 2400 * math.cos(an - w), y + 2400 * math.sin(an - w)), (x + 2400 * math.cos(an + w), y + 2400 * math.sin(an + w))]), P(h, a))
# ---------------- shots ----------------
def a1(c, t, E):
    q = u(t); cam(c, 1.0 + .10 * q, 0, 0, 0, t); sky(c, ["#26262b", "#55555b", "#2a2a2f"]); c.drawPath(path([(430, -100), (650, -100), (1000, 1640), (80, 1640)]), P("#f5f2ea", .62, blur=30)); c.drawOval(skia.Rect.MakeXYWH(60, 1500, 960, 230), P("#f5f2ea", .8)); chair(c, 540, 1640, 1.55, 6.2832 * (1 - eo(q / 1.2)))
    return lambda c: (cap(c, "JOB GAYI?", 540, 360, 230, t + .3, "#ffffff", K, False), cap(c, "EK MINUTE MEIN", 540, 600, 150, t - E(1, .38), "#ffffff", K, False, 2, R_))
def a2(c, t, E):
    q = u(t); s = E(1, .66); cam(c, 1.0 + .09 * q, 0, 0, 0, t, hit(t, s, .35, 26)); sky(c, ["#e9e6de", "#cfccc5"]); rays(c, 540, 1000, "#8a8a8e", .35, 18, t * 14); bust(c, 540, 1120, 2.3, t, KAM, dict(open=1.25, lift=.8, brow=-.6, mouth=.35, blink=False), tilt=3 * math.sin(t * 3)); tie(c, 540, 1120, 2.3, 1, 2 * math.sin(t * 3))
    return lambda c: (cap(c, "JOB SE", 540, 360, 190, t - s, K, PAP, False), cap(c, "NIKALA?", 540, 590, 210, t - s - .14, "#ffffff", K, False, 3, R_))
def b1(c, t, E):
    q = u(t); cam(c, 1.0 + .05 * q, 0, 0, 0, t); office(c, t, 1400); chair(c, 800, 1480, 1.0, 0); person(c, 800, 1560, 1.5, t, BOS, dict(brow=.6, smile=-.3, mouth=.4 * abs(math.sin(t * 9))), dict(ra=(50, 96), la=(-14, 20)), turn=.5, mirror=True); desk(c, 810, 1330, 560, 330); z = ease(q / .5); person(c, 270, 1740, 1.7, t, KAM, dict(brow=-.5, open=1, lift=.4, look=(.6, 0)), dict(la=(-8, 4), ra=(10, 14), head=-4), turn=.6); ptie(c, 270, 1740, 1.7)
    return lambda c: cap(c, "KAMRAN", 540, 400, 200, t - E(2, 0) - .05)
def b2(c, t, E):
    q = u(t); d = dur(); cam(c, 1.0 + .06 * q, 0, 0, 0, t); sky(c, ["#f2efe7", "#dedbd3"]); [c.drawLine(-20, y, 1100, y, P("#8a8a8e", .35, sw=4)) for y in range(140, 1900, 84)]; n = 12 * cl(q / (d * .62)); r = np.random.default_rng(3)
    for i in range(12):
        k = cl(n - i)
        if k <= 0: continue
        g, j = divmod(i, 5); x0, y0 = 170 + (g % 2) * 440, 720 + (g // 2) * 430
        if j < 4: x = x0 + j * 76; c.drawLine(x + r.uniform(-5, 5), y0, x + r.uniform(-6, 6), y0 + 290 * k, P(K, sw=22))
        else: c.drawLine(x0 - 44, y0 + 232, x0 - 44 + 322 * k, y0 + 232 - 190 * k, P(R_, sw=24))
    hx, hy = 20 * math.sin(t * 16), 14 * math.cos(t * 13); c.drawLine(880 + hx, 1440 + hy, 742 + hx, 1200 + hy, P(K, sw=28)); c.drawLine(742 + hx, 1200 + hy, 722 + hx, 1166 + hy, P("#8a8a8e", sw=14)); hand(c, 930 + hx, 1560 + hy, 1.15, -36, KAM, "hold")
    return lambda c: cap(c, "12 SAAL KI JOB", 540, 420, 190, t - E(2, .32))
def b3(c, t, E):
    q = u(t); s = E(2, .78); cam(c, 1.02 + .10 * q, 0, 0, 0, t, hit(t, s, .3, 20)); sky(c, ["#3a3a40", "#77777c", "#3a3a40"]); bust(c, 540, 1180, 2.35, t, BOS, dict(brow=.9, open=.8, smile=-.3, mouth=.55 * abs(math.sin(t * 10))), tilt=-2); hand(c, 900, 1800 - 130 * back(q / .25), 1.1, -20 + 2 * math.sin(t * 9), BOS, "point")
    return lambda c: say(c, "KAL SE|MAT ANA!", 540, 430, 800, 430, 160, t - s + .1, (60, 330), R_, "#ffffff")
def c1(c, t, E):
    q = u(t); m = E(3, .27); cam(c, 1.0 + .05 * q, 0, 0, 0, t, hit(t, m + .18, .2, 10)); room(c, t, 1180); carton(c, 540, 1330, 760, 460, True); z = ease((t - m) / .2); t > m - .02 and mug(c, 460, lerp(500, 1040, z), 1.5, t); carton(c, 540, 1330, 760, 460); hand(c, 985, 1600, 1.0, -26, KAM, "fist"); hand(c, 95, 1600, 1.0, 26, KAM, "fist", mirror=True)
    return lambda c: cap(c, "APNA MUG", 540, 420, 200, t - m)
def c1b(c, t, E):
    q = u(t); cam(c, 1.0 + .08 * q, 0, 0, 0, t); room(c, t, 1700, .12); photo(c, 540, 1060 + 6 * math.sin(t * 4), 2.35, -3 + 1.5 * math.sin(t * 2), t); hand(c, 900, 1640, 1.15, -30, KAM, "hold"); hand(c, 180, 1640, 1.15, 30, KAM, "hold", mirror=True); z = (t * .9) % 1; c.drawCircle(660, 760 + 600 * z * z, 15, P("#ffffff", 1 - z * .4)); c.drawCircle(660, 760 + 600 * z * z, 15, P(K, .7, sw=4))
    return lambda c: cap(c, "BETI KI PHOTO", 540, 420, 180, t - NOW[1] - .08)
def c2(c, t, E):
    q = u(t); cam(c, 1.0 + .03 * q, 0, 0, 0, t); office(c, t, 1180, .1, False); [c.drawPath(path([(s * 1700 + 540, -300), (s * 300 + 540, 620), (s * 300 + 540, 1180), (s * 1700 + 540, 2300)]), P("#b0ada7")) for s in (-1, 1)]; c.drawRect(skia.Rect.MakeLTRB(420, 760, 660, 1180), P("#fbf9f3")); c.drawRect(skia.Rect.MakeLTRB(420, 760, 660, 1180), P(K, sw=12)); glow(c, 540, 960, 420, "#ffffff", .5)
    for i, (x, s) in enumerate(((120, 1.15), (960, 1.15), (270, .72), (820, .72))): Y0 = 1290 - (70 if s < 1 else 0); c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, 0, 1500, Y0 + 20)); bust(c, x, 1130 - (40 if s < 1 else 0), s * .8, t + i, [dict(KAM, hstyle="short"), dict(BOS, hair="#1b1714", brow_c="#1b1714", beard=.4, beard_c="#1b1714", age=.1, glasses=True), GIRL, dict(KAM, beard=0, hstyle="messy")][i], dict(look=(.6 if x < 540 else -.6, .8), brow=-.5, smile=-.4), turn=.5 if x < 540 else -.5); c.restore(); shadow(c, x, Y0 + 330 * s, 440 * s); box_(c, x - 210 * s, Y0, 420 * s, 330 * s, "#7a7a80", 8)
    w = math.sin(q * 7); s = 1.75 - .30 * q; carton(c, 540 + 6 * w, 1800 - 90 * q - 300 * s, 250 * s, 130 * s, True); carton(c, 540 + 6 * w, 1800 - 90 * q - 290 * s, 250 * s, 130 * s); person(c, 540 + 6 * w, 1800 - 90 * q, s, t, KAM, {}, dict(head=10, la=(-26, 24), ra=(26, -24), ll=(-4, -4 + 14 * max(0, w)), rl=(4, 4 + 14 * max(0, -w))), back=True)
    return lambda c: cap(c, "CHUP CHAAP...", 540, 380, 180, t - E(3, .74))
def d1(c, t, E):
    q = u(t); cam(c, 1.0 + .05 * q, 0, 0, 0, t); room(c, t, 1500); c.drawRect(skia.Rect.MakeLTRB(90, 560, 470, 1500), P("#fbf9f3")); glow(c, 280, 1000, 500, "#ffffff", .5); c.drawRect(skia.Rect.MakeLTRB(90, 560, 470, 1500), P(K, sw=18)); w = 20 * math.sin(t * 9); person(c, 300, 1700, 1.72, t, KAM, dict(smile=.55, brow=-.7, open=.8, look=(.5, .1)), dict(ra=(60, 150 + w), la=(-8, 2)), turn=.5); ptie(c, 300, 1700, 1.72); person(c, 800, 1700, 1.6, t + 1, WIF, dict(smile=.3, brow=-.4, look=(.5, 0)), dict(ra=(20, 60), la=(-8, 2)), turn=.5, mirror=True); person(c, 590, 1730, 1.0, t + 2, GIRL, dict(smile=.95, open=.9), dict(ra=(70, 160 - w), la=(-10, 2)), turn=.5, mirror=True)
    return lambda c: cap(c, "GHAR PAR NAHI BATAYA", 540, 400, 150, t - E(4, .03))
def d2(c, t, E):
    q = u(t); k = ease(q / .5); cam(c, 1.0 + .08 * q, 0, 0, 0, t); room(c, t, 2100); bust(c, 540, 760, 2.9, t, KAM, dict(brow=-.7, open=.7, look=(0, .7), smile=-.3)); tie(c, 540, 760, 2.9, 1, 4 * math.sin(t * 8) * (1 - k), .7 * (1 - k)); hand(c, 760, 1560 - 50 * k, 1.05, -38, KAM, "hold"); hand(c, 330, 1640 - 50 * k, 1.05, 34, KAM, "hold", mirror=True)
    return lambda c: cap(c, "ROZ SUBAH TIE", 540, 330, 175, t - E(4, .42))
def d3(c, t, E):
    q = u(t); cam(c, 1.12 - .06 * q, 0, 0, 0, t); park(c, t, 1420); bench(c, 540, 1490, 760); person(c, 560, 1478, 1.55, t, KAM, dict(brow=-.8, open=.65, look=(.3, .9), smile=-.5), dict(ll=(62, 2), rl=(74, 2), la=(20, 62), ra=(34, 78), torso=7, head=10), turn=.4, sit=True); ptie(c, 560, 1478, 1.55, 7, sit=True); leaf(c, t); [c.drawPath(curve([(X + (t * 130) % 700, Y), (X + 22 + (t * 130) % 700, Y - 16 - 10 * math.sin(t * 14)), (X + 44 + (t * 130) % 700, Y)], False), P(K, sw=6)) for X, Y in ((60, 640), (190, 700), (-60, 740))]
    return lambda c: cap(c, "PARK MEIN, AKELA", 540, 400, 165, t - E(4, .62))
def e1(c, t, E):
    q = u(t); k = ease((t - E(5, .26)) / .45); cam(c, 1.0 + .07 * q, 0, 0, 0, t); park(c, t, 900, .05); c.drawRect(skia.Rect.MakeLTRB(-50, 1330, 1130, 2000), P("#4a4a50")); [c.drawLine(-20, 1330 + i * 150, 1100, 1330 + i * 150, P(K, sw=9)) for i in range(5)]; tiffin(c, 540, 1380, 1.2); lid(c, 540, 1380, 1.2, .55 * k); hand(c, 930, 1560 - 560 * k * .6, 1.15, -62, KAM, "hold")
    return lambda c: cap(c, "LUNCH BOX", 540, 380, 210, t - E(5, .12))
def e2(c, t, E):
    q = u(t); s = E(5, .74); cam(c, 1.02 + .08 * q, 0, 0, 0, t, hit(t, s, .25, 12)); sky(c, ["#3a3a40", "#55555b", "#2a2a2f"]); z = back((t - s + .15) / .35) if t > s - .15 else 0; t > s and rays(c, 540, 1120, "#f5f2ea", .22, 18, t * 20); tiffin(c, 540, 1240, 1.5); roti = t < s - .15; z > 0 and bangles(c, 540, 1195 - 20 * z, 1.25 * z, t); roti and text(c, "?", 540, 1260, 170, K, shadow=False)
    return lambda c: (cap(c, "ROTI NAHI...", 540, 380, 180, t - E(5, .46), "#ffffff", K, False), cap(c, "GOLD KI CHOORIYAN!", 540, 640, 150, t - s, K, PAP, False, 2, GO))
def note_(c, x, y, w, rot, L, k):
    c.save(); c.translate(x, y); c.rotate(rot); h = w * .72; c.drawRect(skia.Rect.MakeXYWH(-w / 2 + 14, -h / 2 + 18, w, h), P("#000000", .4, blur=14)); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), P("#fdfbf5")); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), P(K, sw=7)); [c.drawLine(-w * .44, -h * .2 + i * h * .27, w * .44, -h * .2 + i * h * .27, P("#9a9a9e", .7, sw=4)) for i in range(3)]; c.restore()
def f1(c, t, E):
    q = u(t); k = cl((t - E(6, .2)) / max(.3, E(6, .5) - E(6, .2))); cam(c, 1.0 + .06 * q, 0, 0, 0, t); sky(c, ["#8a8a8e", "#b9b7b1", "#77777c"]); note_(c, 540, 960, 900, -3, 0, k); bangles(c, 330, 1420, .8, t, 3); hand(c, 960, 1400, 1.2, -36, KAM, "hold"); S = ["MUJHE SAB", "PATA HAI."]; n = int(k * 18)
    c.save(); c.translate(540, 960); c.rotate(-3); [text(c, s[:max(0, n - o)], -390, -70 + i * 178, 150, K, align=0, shadow=False) for i, (s, o) in enumerate(zip(S, (0, 9)))]; c.restore()
    return lambda c: cap(c, "SAATH LIKHA THA", 540, 400, 155, t - E(6, .02))
def f2(c, t, E):
    q = u(t); cam(c, 1.0 + .08 * q, 0, 0, 0, t); sky(c, ["#fbf9f3", "#d9d6cf"]); rays(c, 540, 1000, "#c9c6bf", .5, 16, t * 10); bust(c, 540, 1080, 2.3, t, WIF, dict(smile=.55, brow=-.3, open=.85, tear=.6, mouth=.2 * abs(math.sin(t * 7))), tilt=4)
    return lambda c: (cap(c, "APNA KAAM", 540, 370, 190, t - E(6, .56)), cap(c, "SHURU KARO!", 540, 610, 190, t - E(6, .76), "#ffffff", K, False, 2, R_))
def g1(c, t, E):
    q = u(t); k = eo(q / .55); cam(c, 1.0 + .06 * q, 0, 0, 0, t); sky(c, ["#dedbd4", "#c5c2bb"]); [c.drawRect(skia.Rect.MakeXYWH(-60 + (j % 2) * 70 + i * 150, j * 74, 142, 66), P("#b5b2ac")) for i in range(9) for j in range(22)]; c.drawRect(skia.Rect.MakeLTRB(-50, 1600, 1130, 2000), P("#77777a")); c.drawRect(skia.Rect.MakeLTRB(190, 700, 890, 1600), P("#3a3a40")); glow(c, 540, 1000, 520, "#ffffff", .55); c.drawLine(540, 700, 540, 800, P(K, sw=6)); c.drawCircle(540, 826, 36, P(GO)); c.save(); c.clipRect(skia.Rect.MakeLTRB(190, 600, 890, 1410)); bust(c, 540, 1130, 1.15, t, KAM, dict(smile=.5, brow=.1, open=.95)); c.restore(); desk(c, 540, 1400, 560, 200); laptop(c, 540, 1390, .85, t, True); y = lerp(1600, 790, k); c.save(); c.clipRect(skia.Rect.MakeLTRB(190, 700, 890, 1600)); c.drawRect(skia.Rect.MakeLTRB(190, 700, 890, y), P("#9a9a9e")); [c.drawLine(190, yy, 890, yy, P(K, .6, sw=5)) for yy in np.arange(y, 690, -46)]; c.restore(); c.drawRect(skia.Rect.MakeLTRB(190, 700, 890, 1600), P(K, sw=18)); box_(c, 160, 560, 760, 140, R_, 10); text(c, "KAMRAN & CO.", 540, 664, 96, "#ffffff", shadow=False)
    return lambda c: cap(c, "CHHOTI SI SHOP", 540, 380, 180, t - E(7, .04))
def g2(c, t, E):
    q = u(t); cam(c, 1.0 + .08 * q, 0, 0, 0, t); sky(c, ["#1d1d21", "#3c3c42", "#26262b"]); c.drawCircle(820, 690, 170, P("#f5f2ea")); c.drawCircle(820, 690, 170, P(K, sw=16)); [c.drawLine(820 + 140 * math.cos(i * .5236), 690 + 140 * math.sin(i * .5236), 820 + 156 * math.cos(i * .5236), 690 + 156 * math.sin(i * .5236), P(K, sw=8)) for i in range(12)]; c.drawLine(820, 690, 820 + 120 * math.cos(q * 11), 690 + 120 * math.sin(q * 11), P(R_, sw=12)); c.drawLine(820, 690, 820 + 78 * math.cos(q * 1.5), 690 + 78 * math.sin(q * 1.5), P(K, sw=16)); glow(c, 540, 1400, 640, "#ffffff", .45); bust(c, 440, 1060, 1.75, t, KAM, dict(brow=.4, open=.75, look=(.2, .8), tired=True), light=("#ffffff", .35, 1)); c.drawRect(skia.Rect.MakeLTRB(-60, 1600, 1200, 2100), P("#2c2c31")); box_(c, -60, 1560, 1200, 60, "#55555b", 6); laptop(c, 470, 1560, 1.5, t, True); mug(c, 860, 1480, .9, t, True)
    return lambda c: cap(c, "DIN RAAT MEHNAT", 540, 380, 175, t - E(7, .36), "#ffffff", K)
def g3(c, t, E):
    q = u(t); d = dur(); n = 9 * eo(q / (d * .8)); cam(c, 1.04, 0, 20 * q, 0, t); sky(c, ["#fbf9f3", "#dcd9d2"]); [c.drawRect(skia.Rect.MakeXYWH(-30 + i * 160, 1250 - h, 150, 900), P("#cbc8c2")) for i, h in enumerate((100, 300, 200, 60, 260, 340, 150))]; c.drawRect(skia.Rect.MakeLTRB(-50, 1640, 1130, 2000), P("#8f8d88"))
    for i in range(9):
        k = cl(n - i)
        if k > 0: y = 1640 - (i + 1) * 104; yy = y - 220 * (1 - ease(k)); box_(c, 270, yy, 540, 104, "#6a6a70" if i else "#3c3c42", 2); [c.drawRect(skia.Rect.MakeXYWH(296 + j * 84, yy + 24, 60, 56), P("#fbf9f3" if (i + j) % 4 else GO)) for j in range(6)]
    n > 8.6 and (box_(c, 300, 1640 - 9 * 104 - 110, 480, 104, R_, 8), text(c, "KAMRAN & CO.", 540, 1640 - 9 * 104 - 32, 72, "#ffffff", shadow=False))
    return lambda c: cap(c, "DO SAAL BAAD", 540, 370, 200, t - NOW[1] - .1)
def g4(c, t, E):
    q = u(t); cam(c, 1.0 + .07 * q, 0, 0, 0, t); office(c, t, 1350); L = [dict(KAM, hstyle="short", beard=0), GIRL, dict(BOS, hair="#1b1714", brow_c="#1b1714", age=.1, beard=.5, beard_c="#1b1714"), dict(WIF, top="#8a8a90", shawl="#77777c")]; [bust(c, 110 + i * 285, 980 - 8 * abs(math.sin(t * 5 + i)), 1.0, t + i, l, dict(smile=.9, open=.85)) for i, l in enumerate(L)]; bust(c, 540, 1180, 2.0, t, KAM2, dict(smile=.75, open=.9, brow=.1)); tie(c, 540, 1180, 2.0)
    return lambda c: cap(c, "APNI COMPANY!", 540, 400, 190, t - E(7, .86), "#ffffff", K, False, -3, R_)
def h1(c, t, E):
    q = u(t); cam(c, 1.0 + .08 * q, 0, 0, 0, t); sky(c, ["#141417", "#2e2e33", "#1a1a1e"]); c.drawCircle(800, 660, 120, P("#f5f2ea")); c.drawCircle(850, 630, 108, P("#1e1e22")); c.drawRect(skia.Rect.MakeLTRB(560, 480, 1000, 1000), P("#77777c", sw=18)); c.drawLine(780, 480, 780, 1000, P("#77777c", sw=12)); bust(c, 300, 960, 1.5, t, KAM2, dict(open=1.15, lift=.6, look=(.5, .9), blink=False), turn=.35, tilt=5, light=("#ffffff", .25, 1)); box_(c, -60, 1420, 1200, 600, "#4a4a50", 4); glow(c, 650, 1560, 620, "#ffffff", .6); c.save(); c.translate(650, 1580); c.scale(1, .5); phone(c, 0, 0, 1.0, 24, t, "BOSS"); c.restore(); [c.drawArc(skia.Rect.MakeXYWH(650 - r, 1540 - r * .8, 2 * r, 1.6 * r), a, 60, False, P(R_, 1 - z, sw=14)) for z in [(t * 2) % 1] for r in (330 + 130 * z,) for a in (-60, 180)]
    return lambda c: cap(c, "EK RAAT...", 540, 380, 200, t - E(8, .04), "#ffffff", K)
def h2(c, t, E):
    q = u(t); s = E(8, .62); cam(c, 1.0 + .12 * q, 0, 0, 0, t, hit(t, s, .3, 24)); sky(c, ["#2a2a2f", "#4a4a50", "#1d1d21"]); rays(c, 540, 1040, "#8a8a8e", .25, 16, t * 24); phone(c, 540, 1060, 1.3, -4, t, "BOSS"); hand(c, 860, 1760, 1.25, -34, KAM2, "hold")
    return lambda c: cap(c, "PURANA BOSS!", 540, 400, 200, t - s, "#ffffff", K, False, -3, R_)
def i1(c, t, E):
    q = u(t); cam(c, 1.0 + .08 * q, 0, 0, 0, t, 2); sky(c, ["#4a4a50", "#8a8a8e", "#3a3a40"]); bust(c, 540, 1060, 2.4, t, BOS2, dict(brow=-1, open=.75, look=(0, .7), mouth=.3 * abs(math.sin(t * 8)), tired=True, tear=.5), tilt=-5); c.save(); c.translate(790, 1130); c.rotate(12); box_(c, -38, -170, 76, 330, K, 26); c.restore(); hand(c, 842, 1335, 1.15, -18, BOS2, "fist")
    return lambda c: say(c, "KAMRAN...", 480, 420, 640, 240, 130, t - E(9, .30), (40, 260))
def i2(c, t, E):
    q = u(t); s = E(9, .58); cam(c, 1.0 + .05 * q, 0, 0, 0, t, hit(t, s, .3, 20)); sky(c, ["#c5c2bb", "#e2dfd7"]); c.drawRect(skia.Rect.MakeLTRB(110, 560, 970, 1480), P("#8f8d88")); [c.drawLine(110, y, 970, y, P(K, .6, sw=6)) for y in range(600, 1480, 52)]; c.drawRect(skia.Rect.MakeLTRB(110, 560, 970, 1480), P(K, sw=18)); c.drawRect(skia.Rect.MakeLTRB(-50, 1480, 1130, 2000), P("#6a6a6e")); chair(c, 790, 1700, .9, .5 + .2 * math.sin(t * 2)); leaf(c, t, 7); 
    if t > s: k = 1 + .6 * (1 - eo((t - s) / .18)); c.save(); c.translate(540, 980); c.rotate(-12); c.scale(k, k); c.drawRRect(rr(-380, -130, 760, 260, 24), P(PAP)); c.drawRRect(rr(-380, -130, 760, 260, 24), P(R_, sw=26)); text(c, "CLOSED", 0, 82, 220, R_, shadow=False); c.restore()
    return lambda c: cap(c, "COMPANY BAND", 540, 390, 190, t - E(9, .48))
def i3(c, t, E):
    q = u(t); cam(c, 1.0 + .04 * q, 0, 0, 0, t); A = path([(-100, -100), (1200, -100), (1200, 900), (-100, 1060)]); c.save(); c.clipPath(A, skia.ClipOp.kIntersect, True); sky(c, ["#4a4a50", "#9a9a9e"]); bust(c, 540, 740, 1.6, t, BOS2, dict(brow=-1, open=.8, mouth=.35 * abs(math.sin(t * 9)), tear=1, look=(0, .3)), tilt=-4); c.restore(); B = path([(-100, 1060), (1200, 900), (1200, 2100), (-100, 2100)]); c.save(); c.clipPath(B, skia.ClipOp.kIntersect, True); c.drawRect(skia.Rect.MakeWH(W, 2100), P("#ebe8e0")); bust(c, 540, 1420, 1.75, t + 1, KAM2, dict(open=1.15, lift=.6, brow=-.3, look=(.2, -.2))); tie(c, 540, 1420, 1.75); c.restore(); c.drawLine(-100, 1060, 1200, 900, P(R_, sw=22))
    return lambda c: cap(c, "KOI JOB MILEGI?", 540, 400, 180, t - E(9, .74), "#ffffff", K)
def j1(c, t, E):
    q = u(t); cam(c, 1.0 + .10 * q, 0, 0, 0, t); sky(c, ["#1a1a1e", "#3a3a40"]); c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, 541, 1920)); c.drawRect(skia.Rect.MakeWH(W, H), P(R_)); rays(c, 540, 1000, "#a80d14", .5, 18, t * 20); c.restore(); bust(c, 540, 1060, 2.5, t, KAM2, dict(brow=lerp(.9, .2, cl(q / 1.2)), open=.85, smile=-.3, look=(.5 * math.sin(t * 5), 0), blink=False)); tie(c, 540, 1060, 2.5)
    return lambda c: cap(c, "BADLA?", 540, 400, 260, t - E(10, .08), "#ffffff", K)
def j2(c, t, E):
    q = u(t); cam(c, 1.0 + .05 * q, 0, 0, 0, t); sky(c, ["#d5d2cb", "#f2efe7"]); c.drawRRect(rr(150, 560, 780, 560, 60), P("#8a8a90")); c.save(); c.clipRRect(rr(150, 560, 780, 560, 60), skia.ClipOp.kIntersect, True); bust(c, 540, 860, 1.25, t, BOS, dict(brow=.9, mouth=.4 * abs(math.sin(t * 10)), smile=-.3)); c.restore(); c.drawRRect(rr(150, 560, 780, 560, 60), P(K, sw=10)); [c.drawCircle(540 - 30 * i, 1190 + 62 * i, 30 - 8 * i, P("#8a8a90")) for i in range(2)]; bust(c, 540, 1480, 1.35, t, KAM2, dict(open=.8, look=(0, -.9), brow=-.2)); tie(c, 540, 1480, 1.35)
    return lambda c: cap(c, "WOH DIN YAAD THA", 540, 400, 165, t - NOW[1] - .1)
def j3(c, t, E):
    q = u(t); s = E(10, .76); cam(c, 1.0 + .07 * q, 0, 0, 0, t); sky(c, ["#fbf9f3", "#d9d6cf"]); glow(c, 540, 900, 900, "#ffffff", .5); bust(c, 540, 1120, 2.3, t, KAM2, dict(smile=.45, brow=-.25, open=.85, mouth=.4 * abs(math.sin(t * 9)) * (t > s - .2))); tie(c, 540, 1120, 2.3); c.save(); c.translate(785, 1190); c.rotate(12); box_(c, -38, -170, 76, 330, K, 26); c.restore(); hand(c, 835, 1400, 1.1, -18, KAM2, "fist")
    return lambda c: say(c, "SIR...", 480, 430, 560, 260, 170, t - s, (60, 290))
def j4(c, t, E):
    q = u(t); s = E(10, .84); cam(c, 1.0 + .07 * q, 0, 0, 0, t, hit(t, s, .25, 14)); sky(c, ["#f5f2ea", "#bdbab4"]); rays(c, 540, 1000, "#ffffff", .5, 16, t * 12); bust(c, 540, 1160, 2.3, t, BOS2, dict(brow=-1, open=.7, smile=lerp(-.3, .6, ease(q / .7)), tear=1, mouth=.15), tilt=3); c.save(); c.translate(785, 1230); c.rotate(12); box_(c, -38, -170, 76, 330, K, 26); c.restore(); hand(c, 835, 1440, 1.1, -18, BOS2, "fist")
    return lambda c: (cap(c, "KAL SE", 540, 370, 200, t - s, K, PAP, False), cap(c, "AA JANA!", 540, 620, 220, t - s - .16, "#ffffff", K, False, 3, R_))
def k1(c, t, E):
    q = u(t); d = dur(); n = min(2, int(q / (d / 3))); cam(c, 1.0 + .04 * q, 0, 0, 0, t); office(c, t, 1420); a = (q / (d / 3) - n); L, F = [(BOS, dict(brow=.5, smile=.2)), (KAM2, dict(smile=.5)), (GIRL, dict(smile=.9))][n]; z = ease(a / .2) * ease((1 - a) / .15); chair(c, 540, 1690, 1.5, 6.28 * ease((a - .8) / .2)); z > .05 and (c.saveLayerAlpha(None, int(255 * z)), person(c, 540, 1380, 1.75, t, L, F, dict(ll=(38, 2), rl=(46, 2), la=(-22, 34), ra=(30, -10)), turn=0, sit=True), c.restore())
    return lambda c: (cap(c, "KURSI KISI KI", 540, 360, 175, t - E(11, .02)), cap(c, "PERMANENT NAHI", 540, 590, 165, t - E(11, .2), "#ffffff", K, False, 2, R_))
def k2(c, t, E):
    q = u(t); cam(c, 1.0 + .05 * q, 0, 0, 0, t); office(c, t, 1400); z = ease(q / .7); w = math.sin(q * 9) * (1 - z); p = dict(ra=(44, 74), la=(-10, 6)); person(c, 820, 1720, 1.65, t, BOS2, dict(brow=-.7, open=.9, smile=.1, look=(.4, .3)), dict(la=(-8 + 10 * w, 4), ra=(12, 20), ll=(-4 - 10 * w, -4), rl=(4 + 10 * w, 4), head=4), turn=.5, mirror=True); person(c, 250, 1720, 1.7, t + 1, KAM2, dict(smile=.7, brow=-.1, look=(.5, 0)), p, turn=.6); ptie(c, 250, 1720, 1.7); chair(c, lerp(470, 530, z), 1760, 1.0, .5)
    return lambda c: cap(c, "JAB BAARI TUMHARI AYE", 540, 400, 150, t - E(11, .46))
def k3(c, t, E):
    q = u(t); s, s2 = E(11, .69), E(11, .83); cam(c, 1.0 + .06 * q, 0, 0, 0, t, hit(t, s2, .3, 20)); sky(c, ["#fbf9f3", "#cfccc5"]); rays(c, 540, 1300, R_, .85, 12, t * 9); bust(c, 300, 1090, 1.55, t, KAM2, dict(smile=.8, open=.85, look=(.5, 0)), turn=.4); tie(c, 300, 1090, 1.55); bust(c, 800, 1090, 1.5, t + 1, BOS2, dict(smile=.5, brow=-.7, open=.75, tear=.8, look=(-.5, 0)), turn=-.4); j = 8 * math.sin(t * 9); hand(c, 385, 1660 + j, 1.15, 58, KAM2, "hold"); hand(c, 700, 1660 + j, 1.15, -58, BOS2, "hold", mirror=True)
    return lambda c: (cap(c, "BADLA NAHI", 540, 360, 190, t - s), cap(c, "RESPECT DO!", 540, 620, 210, t - s2, "#ffffff", K, False, 3, K))
def l0(c, t, E):
    q = u(t); a, b = E(12, .10), E(12, .21); cam(c, 1.0 + .05 * q, 0, 0, 0, t); c.drawRect(skia.Rect.MakeLTRB(-50, -50, 540, 2000), P("#f2efe7")); c.drawRect(skia.Rect.MakeLTRB(540, -50, 1130, 2000), P("#2a2a2f")); z = eo((t - a) / .3); w = eo((t - b) / .3)
    for X, k, o, h in ((270, z, 1, "#6a6a70"), (810, w, 0, "#6a6a70")): box_(c, X - 190, 720, 380, 720, "#9a9a9e", 6); (glow(c, X, 1000, 340, "#ffffff", .7), c.drawPath(path([(X - 190, 720), (X - 190 + 380 * (1 - .8 * k), 680), (X - 190 + 380 * (1 - .8 * k), 1480), (X - 190, 1440)]), P(h)), c.drawPath(path([(X - 190, 720), (X - 190 + 380 * (1 - .8 * k), 680), (X - 190 + 380 * (1 - .8 * k), 1480), (X - 190, 1440)]), P(K, sw=10))) if o else (c.drawRect(skia.Rect.MakeXYWH(X - 190, 720, 380, 720), P("#55555b")), k > .02 and (c.drawLine(X - 150, 800, X - 150 + 300 * k, 800 + 560 * k, P(R_, sw=46)), c.drawLine(X + 150, 800, X + 150 - 300 * k, 800 + 560 * k, P(R_, sw=46))))
    c.drawLine(540, -50, 540, 2000, P(R_, sw=18))
    return lambda c: (cap(c, "TUM JOB DETE?", 540, 340, 180, t - NOW[1] - .05, "#ffffff", K, False, -2, R_), cap(c, "HAAN", 272, 620, 120, t - a, K, PAP, rot=-3), cap(c, "NAHI", 808, 620, 120, t - b, "#ffffff", K, rot=3))
def l1(c, t, E):
    q = u(t); cm, sb = E(12, .33), E(12, .84); cam(c, 1.0 + .012 * q, 0, 0, 0, t); office(c, t, 1330); chair(c, 880, 1620, 1.0, .6 * math.sin(t * 1.3)); k = .35 * abs(math.sin(t * 7)); person(c, 360, 1730, 1.5, t, KAM2, dict(smile=.7, open=.9, mouth=k), dict(ra=(30, 120 + 8 * math.sin(t * 4)), la=(-10, 4)), turn=.3); ptie(c, 360, 1730, 1.5)
    def cp(c):
        z = t - cm
        if z > 0: s = "Haan, zaroor!"[:int(cl((z - .4) / 1.1) * 13)]; c.save(); c.translate(540, 390); g = back(z / .25); c.scale(g, g); c.drawRRect(rr(-440, -120, 880, 240, 40), P("#ffffff")); c.drawRRect(rr(-440, -120, 880, 240, 40), P(K, sw=9)); c.drawCircle(-350, 0, 56, P("#55555c")); c.drawCircle(-350, -16, 21, P(PAP)); c.drawOval(skia.Rect.MakeXYWH(-385, 12, 70, 34), P(PAP)); text(c, "Tumhara comment", -264, -26, 42, "#77777c", f="s", align=0, shadow=False); text(c, s, -264, 48, 66, K, f="b", align=0, shadow=False); c.restore()
        z = t - sb + .6
        if z > 0: tp = z - .7; dn = tp > 0; cap(c, "SUBSCRIBED" if dn else "SUBSCRIBE", 540, 740, 150 - 8 * math.exp(-(tp / .09) ** 2), z, "#ffffff", K, False, -2, "#4a4a50" if dn else R_); c.saveLayer(None, skia.Paint(ColorFilter=skia.ColorFilters.Matrix([.3, .59, .11, 0, 0] * 3 + [0, 0, 0, 1, 0]))); hand(c, lerp(1060, 830, ease(z / .6)), lerp(1420, 985, ease(z / .6)) - (16 if dn and tp < .15 else 0), .85, -18, KAM2, "point"); c.restore()
    return cp
SCENES = [(1, a1), (1, a2, .6), (2, b1), (2, b2, .27), (2, b3, .68), (3, c1), (3, c1b, .41), (3, c2, .70), (4, d1), (4, d2, .29), (4, d3, .57), (5, e1), (5, e2, .42), (6, f1), (6, f2, .54), (7, g1), (7, g2, .3), (7, g3, .58), (7, g4, .82), (8, h1), (8, h2, .48), (9, i1), (9, i2, .46), (9, i3, .72), (10, j1), (10, j2, .4), (10, j3, .68), (10, j4, .82), (11, k1), (11, k2, .43), (11, k3, .68), (12, l0), (12, l1, .31)]
SCENES = [(s[0], sk_(s[1]), *s[2:]) for s in SCENES]
