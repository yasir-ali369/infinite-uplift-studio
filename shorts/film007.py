"""Short 007 'Das second ki deewar': hand-painted glazed tiles. Cobalt + ivory + turquoise + burnt orange, blue brush outline, cracks that later get filled with gold."""
import math
import cv2, numpy as np, skia
from people import *
CO, DE, IV, TQ, OR, GO, LB, RE = "#1f55b5", "#0d2660", "#f8f1df", "#2cb8b2", "#ee7424", "#f7bb3a", "#bfe0f2", "#d2431f"
ASIF = dict(skin="#b3774b", hair="#1d1719", beard=.72, age=.3, top=TQ, style="kurta", hstyle="side", moustache=True, legs=IV, shawl=IV)
NAS = dict(skin="#c68b5d", hair="#1a1417", beard=0, age=.05, top=OR, style="kurta", hstyle="short", moustache=True, legs=IV)
ASI2 = dict(ASIF, hair="#8b8785", beard_c="#a5a09c", brow_c="#6d6866", age=.85, beard=.8); NAS2 = dict(NAS, hair="#3a3336", age=.55, beard=0, beard_c="#4a4244")
BOY = dict(skin="#cf9566", hair="#1b1518", beard=0, age=0, top="#3f7fe0", style="hoodie", hstyle="messy", legs="#f0e2c0", shoe=IV)
def u(t): return t - NOW[1]
def dur(): return NOW[2] - NOW[1]
def cam(c, z=1, x=0, y=0, r=0, t=0, sh=0): c.translate(540 + sh * math.sin(t * 61), 960 + sh * math.cos(t * 47)); c.rotate(r); c.scale(z, z); c.translate(-540 + x, -960 + y)
def hit(t, e, d=.3, k=18): return k * (1 - (t - e) / d) ** 2 if 0 <= t - e < d else 0
def rr(a, b, c_, d, r): return skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(a, b, c_, d), r, r)
class Pen:
    """Canvas proxy: between ink() and its restore() everything becomes one painted figure with a cobalt brush line round it."""
    def __init__(s, c): s.st = [[c, 0, None, None]]
    def __getattr__(s, n): return getattr(s.st[-1][0], n)
    def save(s): s.st[-1][1] += 1; return s.st[-1][0].save()
    def saveLayer(s, *a): s.st[-1][1] += 1; return s.st[-1][0].saveLayer(*a)
    def saveLayerAlpha(s, *a): s.st[-1][1] += 1; return s.st[-1][0].saveLayerAlpha(*a)
    def push(s, o): m = s.st[-1][0].getTotalMatrix(); f = skia.Surface(W, H); c = f.getCanvas(); c.setMatrix(m); s.st.append([c, 0, f, (o, m)])
    def restore(s):
        c, d, f, z = s.st[-1]
        if d or f is None: s.st[-1][1] -= 1; c.restore(); return
        s.st.pop(); (w, h), m = z; k = math.hypot(m.getScaleX(), m.getSkewY()); im = f.makeImageSnapshot(); A = f.toarray(colorType=skia.kRGBA_8888_ColorType)[..., 3]; q = cv2.resize(A, (W // 2, H // 2), interpolation=cv2.INTER_AREA); r = max(1, round(w * k / 2)); q = cv2.GaussianBlur(cv2.dilate(q, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))), (3, 3), 0)
        p = s.st[-1][0]; p.save(); p.resetMatrix(); p.drawImageRect(skia.Image.fromarray(np.ascontiguousarray(q), colorType=skia.kAlpha_8_ColorType), skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear), P(h)); p.drawImage(im, 0, 0); p.restore()
def ink(c, w=9, h=DE): c.push((w, h))
# ---------------- glaze on the finished picture ----------------
_tx = {}
def glaze(a, t):
    if not _tx:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); S = 216.; d = np.minimum(np.minimum(x % S, S - x % S), np.minimum((y + 84) % S, S - (y + 84) % S)); m = 1 - .24 * np.exp(-(d / 2.4) ** 2); ed = .10 * np.exp(-((d - 8) / 4.5) ** 2); r = np.random.default_rng(5); n = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 15); n /= n.std(); m -= .055 * np.exp(-(n / .035) ** 2); _tx["m"] = m; _tx["e"] = ed * 255; _tx["d"] = x + y * .55; tl = r.uniform(-4, 4, (12, 6)).astype(np.float32); _tx["t"] = tl[((y + 84) // S).astype(int), (x // S).astype(int)]
    b = ((_tx["d"] - t * 420) % 2900 - 300) / 120; gl = 15 * np.exp(-b * b) + 7 * np.exp(-((b - 2.3) / .5) ** 2); return np.clip(a * _tx["m"][..., None] + (_tx["e"] * .55 + gl + _tx["t"])[..., None], 0, 255).astype(np.uint8)
def border(c, t):
    for y0, y1, s in ((0, 84, 1), (1836, 1920, -1)):
        c.drawRect(skia.Rect.MakeLTRB(0, y0, W, y1), P(DE)); yl = y1 if s > 0 else y0; c.drawRect(skia.Rect.MakeLTRB(0, yl - 7, W, yl + 7), P(GO)); o = (t * 46 * s) % 108; cy = (y0 + y1) / 2
        for i in range(-2, 12):
            x = i * 108 + o; [(c.save(), c.translate(x, cy), c.rotate(k * 60 + t * 20 * s), c.drawOval(skia.Rect.MakeLTRB(-8, -32, 8, -8), P(IV if i % 2 else OR)), c.restore()) for k in range(6)]; c.drawCircle(x, cy, 9, P(GO)); c.drawPath(curve([(x + 34, cy), (x + 54, cy - 15), (x + 74, cy), (x + 54, cy + 15)]), P(TQ))
def gz(f):
    def g(c, t, E):
        s = skia.Surface(W, H); q = s.getCanvas(); q.clear(col(IV)); p = Pen(q); p.save(); cp = f(p, t, E); p.restore(); b = glaze(s.toarray(colorType=skia.kRGB_888x_ColorType)[..., :3].astype(np.float32), t); c.drawImage(skia.Image.fromarray(np.ascontiguousarray(np.dstack([b, np.full((H, W), 255, np.uint8)])), colorType=skia.kRGBA_8888_ColorType), 0, 0); border(c, t); cp and cp(c)
    g.__name__ = f.__name__; return g
# ---------------- captions: letters on a painted name tile ----------------
def cap(c, s, x, y, size, t, bg=IV, fg=CO, rot=0, ed=OR):
    if t < 0: return
    w0 = skia.Font(tf("t"), size).measureText(s); size *= min(1, 820 / w0); w = skia.Font(tf("t"), size).measureText(s) / 2 + size * .3; k = back(t / .22); a = cl(t / .05); tp, bt = -size * 1.06, size * .24
    c.save(); c.translate(x, y); c.rotate(rot); c.save(); c.scale(k, 1); c.drawRRect(rr(-w + 10, tp + 16, w + 10, bt + 16, 20), P(DE, .55 * a)); c.drawRRect(rr(-w, tp, w, bt, 20), P(bg, a)); c.drawRRect(rr(-w + 9, tp + 9, w - 9, bt - 9, 13), P(ed, a, sw=6)); [c.drawCircle(i * (w - 9), j, 11, P(ed, a)) for i in (-1, 1) for j in (tp + 9, bt - 9)]; c.restore(); c.restore()
    t > .05 and text(c, s, x, y, size, fg, a, rot=rot, sc=1 + .08 * (1 - eo((t - .05) / .15)), shadow=False)
def say(c, L, x, y, w, h, size, t, tail, bg=IV, fg=DE):
    if t < 0: return
    k = back(t / .25); c.save(); c.translate(x, y); c.scale(k, k); q = skia.Path(); q.addRRect(rr(-w / 2, -h / 2, w / 2, h / 2, 60)); sg = 1 if tail[1] > 0 else -1; q = skia.Op(q, path([(tail[0] * .5 - 44, sg * h * .3), (tail[0] * .5 + 44, sg * h * .3), tail]), skia.PathOp.kUnion_PathOp) or q; c.drawPath(q, P(DE, sw=22)); c.drawPath(q, P(bg)); c.restore()
    if t > .08: [text(c, z, x, y + (i - (len(L) - 1) / 2) * size * 1.14 + size * .36, size, fg, shadow=False) for i, z in enumerate(L)]
# ---------------- painted tiles, cracks ----------------
_pt = {}
def flower(c, x, y, r, a, b, m, rot=0):
    for k in range(8): c.save(); c.translate(x, y); c.rotate(rot + k * 45); c.drawPath(curve([(0, -r * .2), (r * .17, -r * .55), (0, -r), (-r * .17, -r * .55)]), P(a if k % 2 == 0 else b)); c.restore()
    c.drawCircle(x, y, r * .2, P(m)); c.drawCircle(x, y, r * .2, P(a, sw=r * .05))
def kashi(c, t, bg=IV, a=CO, b=TQ, m=OR, al=1.0, v=(14, 20), s=216):
    key = (bg, a, b, m)
    if key not in _pt:
        f = skia.Surface(216, 216); q = f.getCanvas(); q.clear(col(bg)); flower(q, 108, 108, 84, a, b, m); [flower(q, i, j, 46, b, a, m, 22) for i in (0, 216) for j in (0, 216)]; [q.drawArc(skia.Rect.MakeXYWH(i - 74, j - 74, 148, 148), 0, 360, False, P(a, .8, sw=5)) for i in (0, 216) for j in (0, 216)]; _pt[key] = f.makeImageSnapshot()
    sh = _pt[key].makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Matrix().setScale(s / 216, s / 216).postTranslate(t * v[0], t * v[1])); c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2300), P(bg)); c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2300), skia.Paint(Shader=sh, Alphaf=al))
def shadeb(c, h=DE, a=.5, y0=0, y1=H): c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2300), P("#fff", shader=lin((0, y0), (0, y1), [col(h, 0), col(h, a)])))
def crack(c, x, y, k, seed=1, n=7, L=900, h=DE, w=13, a0=0, a1=360, gold=False):
    if k <= 0: return
    r = np.random.default_rng(seed)
    for i in range(n):
        an = math.radians(a0 + (a1 - a0) * (i + r.uniform(.15, .85)) / n); q = [(x, y)]; l = 0; br = []
        while l < L: d = r.uniform(45, 110); an2 = an + r.uniform(-.65, .65); q.append((q[-1][0] + d * math.cos(an2), q[-1][1] + d * math.sin(an2))); l += d; r.random() < .4 and br.append((len(q) - 1, an + r.choice([-1, 1]) * r.uniform(.6, 1.1), r.uniform(60, 190)))
        m = max(1, k * (len(q) - 1)); g = int(m); s = q[:g + 1]; g + 1 < len(q) and s.append((lerp(q[g][0], q[g + 1][0], m - g), lerp(q[g][1], q[g + 1][1], m - g)))
        for (x1, y1), (x2, y2), j in zip(s, s[1:], range(99)):
            ww = max(3, w * (1 - j / len(q) * .75)); gold and c.drawLine(x1, y1, x2, y2, P("#8a5a10", sw=ww + 7)); c.drawLine(x1, y1, x2, y2, P(h, sw=ww)); c.drawLine(x1 + 3, y1 + 3, x2 + 3, y2 + 3, P("#ffffff", .55, sw=max(2, ww * .25)))
        for j, b, d in br:
            if j < len(s) - 1: e = (q[j][0] + d * math.cos(b), q[j][1] + d * math.sin(b)); gold and c.drawLine(*q[j], *e, P("#8a5a10", sw=w * .5 + 6)); c.drawLine(*q[j], *e, P(h, sw=w * .5))
def rays(c, x, y, h, a=.3, n=16, rot=0):
    for i in range(n): an = math.radians(rot + i * 360 / n); w = math.pi / n * .5; c.drawPath(path([(x, y), (x + 2400 * math.cos(an - w), y + 2400 * math.sin(an - w)), (x + 2400 * math.cos(an + w), y + 2400 * math.sin(an + w))]), P(h, a))
# ---------------- the wall ----------------
def bricks(c, L, T_, R, B, bw=150, bh=62, k=1.0, hole=None, seed=3, fall=260, dk=0):
    """Rows come from the floor up, k 0..1. hole=(x,y,r): bricks inside are gone."""
    rows = int(math.ceil((B - T_) / bh)); rg = np.random.default_rng(seed); cs = ["#e9793a", "#d9632a", "#f08c4e", "#c95522"]; c.save(); c.clipRect(skia.Rect.MakeLTRB(L, -900, R, B)); done = k * rows
    for j in range(rows):
        z = cl(done - j); rv = rg.random((int((R - L) / bw) + 3, 3))
        if z <= 0: continue
        y = B - (j + 1) * bh - fall * (1 - eo(z)); z >= 1 and c.drawRect(skia.Rect.MakeLTRB(L, y, R, y + bh), P("#f3e3c4")) if not hole else None
        for i in range(-1, int((R - L) / bw) + 2):
            x = L + i * bw + (j % 2) * bw / 2; h = rv[i + 1]
            if hole and math.hypot((x + bw / 2 - hole[0]), (y + bh / 2 - hole[1]) * 1.05) < hole[2] * (.84 + .32 * h[0]): continue
            hole and c.drawRect(skia.Rect.MakeXYWH(x, y, bw, bh), P("#f3e3c4")); q = rr(x + 4, y + 4, x + bw - 4, y + bh - 4, 7); hh = shade(cs[int(h[1] * 4)], 1 - dk); c.drawRRect(q, P(hh)); c.drawRect(skia.Rect.MakeXYWH(x + 10, y + 8, bw - 22, 7), P("#ffffff", .25)); c.drawRect(skia.Rect.MakeXYWH(x + 10, y + bh - 14, bw - 22, 7), P(DE, .25)); h[2] > .72 and flower(c, x + bw / 2, y + bh / 2, bh * .33, IV, GO, CO)
    c.restore()
def coping(c, L, R, y): c.drawRRect(rr(L - 16, y - 34, R + 16, y + 8, 10), P(DE)); c.drawRRect(rr(L - 10, y - 28, R + 10, y + 2, 8), P(IV))
def door(c, x, y, h=TQ, s=1):
    c.save(); c.translate(x, y); c.scale(s, s); q = skia.Path(); q.moveTo(-105, 0); q.lineTo(-105, -300); q.cubicTo(-105, -400, -30, -410, 0, -460); q.cubicTo(30, -410, 105, -400, 105, -300); q.lineTo(105, 0); q.close(); c.drawPath(q, P(DE, sw=34)); c.drawPath(q, P(GO, sw=18)); c.drawPath(q, P(h)); c.drawLine(0, 0, 0, -440, P(DE, sw=6)); [c.drawRRect(rr(a, b, a + 66, b + 110, 8), P(DE, .45, sw=6)) for a in (-84, 18) for b in (-280, -140)]; [c.drawCircle(z * 16, -170, 8, P(GO)) for z in (-1, 1)]; c.restore()
def win(c, x, y, s=1, lit=0):
    c.save(); c.translate(x, y); c.scale(s, s); q = skia.Path(); q.moveTo(-70, 90); q.lineTo(-70, -40); q.quadTo(-70, -95, 0, -125); q.quadTo(70, -95, 70, -40); q.lineTo(70, 90); q.close(); c.drawPath(q, P(DE, sw=22)); c.drawPath(q, P(GO if lit else "#8fc4e6")); [c.drawLine(a, 90, a, -100 + abs(a) * .6, P(DE, sw=5)) for a in (-36, 0, 36)]; c.drawLine(-70, 0, 70, 0, P(DE, sw=5)); c.restore()
def floor(c, y, a="#dfeaf0", b="#6fa3da", dk=0):
    c.drawRect(skia.Rect.MakeLTRB(-400, y, 1500, 2300), P(shade(a, 1 - dk))); n = 9; ys = [y + 620 * (i / n) ** 1.6 for i in range(n + 3)]
    for j in range(n + 2):
        for i in range(-9, 9):
            if (i + j) % 2: k0, k1 = (ys[j] - y) / 620 * 170 + 90, (ys[j + 1] - y) / 620 * 170 + 90; c.drawPath(path([(540 + i * k0, ys[j]), (540 + (i + 1) * k0, ys[j]), (540 + (i + 1) * k1, ys[j + 1]), (540 + i * k1, ys[j + 1])]), P(shade(b, 1 - dk)))
def house(c, t, y=1380, night=False, two=False, roof=520, shp=False):
    sky(c, ["#08194a", "#1f4aa0", "#4a86cf"] if night else ["#48b9d6", "#a8e2e6", "#f8f1df"], [0, .45, .8])
    if night: c.drawCircle(830, 330, 80, P(IV)); c.drawCircle(868, 305, 74, P("#0f2a68")); [c.drawCircle((i * 263) % 1100, 120 + (i * 97) % 400, 4 + 3 * math.sin(t * 4 + i), P(IV, .9)) for i in range(18)]
    else: c.drawCircle(830, 330, 92, P(GO)); [c.drawLine(830 + 118 * math.cos(k * .5236 + t * .6), 330 + 118 * math.sin(k * .5236 + t * .6), 830 + 160 * math.cos(k * .5236 + t * .6), 330 + 160 * math.sin(k * .5236 + t * .6), P(GO, sw=12)) for k in range(12)]
    w = "#6f93cf" if night else "#fdf6e6"; c.drawRect(skia.Rect.MakeLTRB(-200, roof, 1280, y), P(w)); c.save(); c.clipRect(skia.Rect.MakeLTRB(-200, roof, 1280, roof + 108)); kashi(c, 0, DE if night else CO, IV, TQ, GO, 1, (0, 0), 108); c.restore(); c.drawRect(skia.Rect.MakeLTRB(-210, roof - 24, 1290, roof), P(DE)); c.drawRect(skia.Rect.MakeLTRB(-200, roof + 108, 1280, roof + 120), P(GO))
    win(c, 110, 930, 1, night); win(c, 970, 930, 1, night); (door(c, 300, y, TQ), door(c, 780, y, OR)) if two else shp or door(c, 540, y, TQ, 1.1); c.drawRect(skia.Rect.MakeLTRB(-200, y - 26, 1280, y), P(CO)); floor(c, y, dk=.35 if night else 0)
def per(c, x, y, s, t, L, F, pose=None, w=7, sh=True, **k):
    sh and not k.get("sit") and c.drawOval(skia.Rect.MakeXYWH(x - 120 * s, y - 16 * s, 240 * s, 44 * s), P(DE, .28)); ink(c, w / max(.6, s) * s); person(c, x, y, s, t, L, F, pose, **k); c.restore()
def kid(c, x, y, s, t, F, pose=None, mirror=False, turn=.4, **k):
    """Child: small body, big head."""
    p = dict(REST); p.update(pose or {}); c.drawOval(skia.Rect.MakeXYWH(x - 110 * s, y - 14 * s, 220 * s, 38 * s), P(DE, .28)); ink(c, 6); person(c, x, y, s, t, BOY, F, p, turn=turn, mirror=mirror, **k); ta = math.radians(p["torso"]); c.save(); c.translate(x, y); c.scale(-s if mirror else s, s); c.translate(math.sin(ta) * 208, -math.cos(ta) * 168 - 312); c.rotate(p["torso"] * .5 + p["head"]); head(c, BOY, F, t, turn, k.get("back", False)); c.restore(); c.restore()
def bst(c, x, y, s, t, L, F, w=10, **k): ink(c, w); bust(c, x, y, s, t, L, F, light=k.pop("light", ("#fff2cc", .22, 1)), **k); c.restore()
def han(c, *a, w=9, **k): ink(c, w); hand(c, *a, **k); c.restore()
# ---------------- things ----------------
def ball(c, x, y, r, rot=0, new=True, shine=0):
    """Tape tennis ball."""
    h, tp = (OR, IV) if new else ("#8f8a84", "#b9b3a8"); c.save(); c.translate(x, y); c.rotate(rot); c.drawCircle(0, 0, r + max(3, r * .07), P(DE)); c.drawCircle(0, 0, r, P("#fff", shader=rad((-r * .3, -r * .35), r * 1.5, [col(mixc(h, "#ffffff", .45)), col(h), col(shade(h, .62))], [0, .45, 1]))); c.save(); c.clipPath(skia.Path().addCircle(0, 0, r)); [c.drawOval(skia.Rect.MakeXYWH(z * r * 1.05 - r * .62, -r * .95, r * 1.24, r * 1.9), P(tp, sw=r * .13)) for z in (-1, 1)]
    if not new: [c.drawOval(skia.Rect.MakeXYWH(-r * .6 + i * r * .33, -r * .5 + (i * 7 % 5) * r * .22, r * .3, r * .2), P("#4f4a46", .6)) for i in range(5)]
    c.restore(); c.restore(); c.drawOval(skia.Rect.MakeXYWH(x - r * .56, y - r * .68, r * .42, r * .26), P("#ffffff", .8 if new else .2))
    for i in range(8 if shine else 0): a = i * math.pi / 4 + shine; c.drawLine(x + r * 1.22 * math.cos(a), y + r * 1.22 * math.sin(a), x + r * 1.5 * math.cos(a), y + r * 1.5 * math.sin(a), P(GO, sw=max(5, r * .07)))
def bat(c, x, y, s, rot): c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); ink(c, 6); c.drawRRect(rr(-9, -10, 9, 70, 6), P(CO)); c.drawRRect(rr(-26, 66, 26, 260, 14), P("#f0c98a")); c.drawRect(skia.Rect.MakeLTRB(-4, 80, 6, 250), P("#c9975a")); c.restore(); c.restore()
def hammer(c, x, y, s, rot): c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); ink(c, 8); c.drawRRect(rr(-20, -420, 20, 150, 14), P("#d99a55")); c.drawRect(skia.Rect.MakeLTRB(-9, -400, -1, 140), P("#ffffff", .3)); c.drawRRect(rr(-150, -520, 150, -380, 20), P("#fff", shader=lin((0, -520), (0, -380), [col("#cfe0f2"), col("#7f9cc4"), col("#3d5a8c")]))); c.drawRect(skia.Rect.MakeLTRB(-150, -520, -116, -380), P(DE, .35)); c.drawRect(skia.Rect.MakeLTRB(116, -520, 150, -380), P(DE, .35)); c.restore(); c.restore()
def ladder(c, x, y, h, rot=0): c.save(); c.translate(x, y); c.rotate(rot); ink(c, 6); [c.drawLine(z * 62, 0, z * 54, -h, P("#e0a860", sw=20)) for z in (-1, 1)]; [c.drawLine(-62, -60 - i * 96, 62, -60 - i * 96, P("#c98a3e", sw=18)) for i in range(int((h - 60) // 96) + 1)]; c.restore(); c.restore()
def cash(c, x, y, w, rot, h="#4fb0a0"): c.save(); c.translate(x, y); c.rotate(rot); hh = w * .46; c.drawRRect(rr(-w / 2 - 6, -hh / 2 - 6, w / 2 + 6, hh / 2 + 6, 8), P(DE)); c.drawRRect(rr(-w / 2, -hh / 2, w / 2, hh / 2, 5), P(h)); c.drawRRect(rr(-w / 2 + w * .05, -hh / 2 + w * .05, w / 2 - w * .05, hh / 2 - w * .05, 4), P(IV, .85, sw=w * .018)); flower(c, 0, 0, hh * .34, IV, GO, CO); c.restore()
def debris(c, x, y, z, n=14, seed=1, v=900):
    if not 0 < z < 1.2: return
    r = np.random.default_rng(seed)
    for i in range(n): a = r.uniform(-3.0, -.1); s = r.uniform(.4, 1) * v; px, py = x + math.cos(a) * s * z, y + math.sin(a) * s * z + 1500 * z * z; w = r.uniform(18, 52); c.save(); c.translate(px, py); c.rotate(z * 500 * r.uniform(-1, 1)); c.drawRect(skia.Rect.MakeXYWH(-w / 2 - 4, -w * .3 - 4, w + 8, w * .6 + 8), P(DE)); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -w * .3, w, w * .6), P(["#e9793a", "#c95522", IV][i % 3])); c.restore()
def plate(c, x, y, r, t):
    c.drawCircle(x + 10, y + 22, r + 12, P(DE, .35)); c.drawCircle(x, y, r + 10, P(DE)); c.drawCircle(x, y, r, P(IV)); c.drawCircle(x, y, r * .93, P(CO, sw=r * .05)); [flower(c, x + r * .8 * math.cos(k * .5236), y + r * .8 * math.sin(k * .5236), r * .11, CO, TQ, OR, k * 30) for k in range(12)]; c.drawCircle(x, y, r * .62, P(TQ, sw=r * .03))
def roti(c, x, y, r, rot=0): c.save(); c.translate(x, y); c.rotate(rot); c.drawCircle(0, 0, r + 6, P(DE)); c.drawCircle(0, 0, r, P("#fff", shader=rad((-r * .2, -r * .2), r * 1.3, [col("#fbe3ad"), col("#e8b767")]))); [c.drawOval(skia.Rect.MakeXYWH(r * .7 * math.cos(i * 2.1) * (.3 + .1 * (i % 6)) - 14, r * .9 * math.sin(i * 2.1) * (.3 + .1 * (i % 6)) - 10, 30, 20), P("#a8652a", .7)) for i in range(11)]; c.restore()
# ---------------- shots ----------------
def a1(c, t, E):                                   # the ten seconds
    q = u(t); kashi(c, t, RE, GO, OR, IV, .9, (0, 90)); shadeb(c, DE, .55, 700); cam(c, 1.0 + .08 * q, 0, 0, 0, t, 5); rays(c, 540, 900, GO, .22, 16, t * 20)
    crack(c, 540, 950, .45 + q * .7, 4, 13, 1300, DE, 17); bst(c, 540, 1120, 3.0, t, NAS, dict(brow=1.8, open=.95, mouth=.55 + .45 * abs(math.sin(t * 12)), smile=-.5, blink=False), turn=.05, tilt=2.5 * math.sin(t * 7), w=12)
    def f(c): cap(c, "10 SECOND", 540, 330, 205, t + .3, IV, RE, -3, CO); cap(c, "KA GHUSSA", 540, 560, 165, t - E(1, .22), DE, GO, 2, GO)
    return f
def a2(c, t, E):                                   # the wall falls in between
    q = u(t); kashi(c, t, LB, CO, TQ, IV, .8); shadeb(c, CO, .5, 500); k = cl(q / .9); cam(c, 1.0 + .03 * q, 0, 0, 0, t, 7 * (1 - k))
    bst(c, 215, 1020, 1.75, t, ASI2, dict(brow=-.7, open=.75, look=(-.5, .5)), turn=-.3, tilt=-4); bst(c, 865, 1040, 1.75, t + 1, NAS2, dict(brow=-.5, open=.7, look=(.5, .5)), turn=.3, tilt=4)
    bricks(c, 420, 430, 660, 2000, 120, 66, k); k >= 1 and coping(c, 420, 660, 415); c.drawLine(420, 2000 - 1570 * k, 420, 2000, P(DE, sw=9)); c.drawLine(660, 2000 - 1570 * k, 660, 2000, P(DE, sw=9))
    def f(c): cap(c, "10 SAAL KI", 540, 330, 165, t - E(1, .43), IV, CO, -2); cap(c, "DEEWAR?", 540, 1480, 205, t - E(1, .63), DE, GO, 2, GO)
    return f
def b1(c, t, E):
    q = u(t); kashi(c, t, IV, TQ, CO, OR, .75); shadeb(c, TQ, .5, 500); cam(c, 1.02 + .06 * q, 0, 0, 0, t); b = 12 * abs(math.sin(t * 5)); bst(c, 750, 1010 - b, 2.0, t + .7, NAS, dict(smile=.95, open=.8, mouth=.45), turn=-.3, tilt=-7); bst(c, 340, 980 + b * .5, 2.05, t, ASIF, dict(smile=.9, open=.7, mouth=.3), turn=.3, tilt=6)
    def f(c): cap(c, "DO BHAI", 540, 320, 190, t - E(2, .02), DE, GO, -2, GO); cap(c, "ASIF", 300, 1440, 120, t - E(2, .17), IV, CO, -3, TQ); cap(c, "NASIR", 770, 1440, 120, t - E(2, .3), IV, CO, 3, OR)
    return f
def b2(c, t, E):
    q = u(t); cam(c, 1.0 + .07 * q, 0, -20 * q, 0, t); house(c, t, 1400, shp=True); s = E(2, .52); door(c, 300, 1400, TQ, 1.0); z = back((t - s + .1) / .3)
    if t > s - .1: c.save(); c.translate(760, 1400); c.scale(z, z); c.drawRRect(rr(-235, -520, 235, 0, 14), P(DE)); c.drawRRect(rr(-218, -505, 218, 0, 10), P("#7b4a2a")); [(c.drawRect(skia.Rect.MakeLTRB(-205, yy, 205, yy + 12), P("#e0a860")), [c.drawRRect(rr(-190 + i * 66, yy - 62, -142 + i * 66, yy, 8), P([TQ, OR, IV, GO, LB, RE][(i + j) % 6])) for i in range(6)]) for j, yy in enumerate((-330, -230, -130))]; c.drawRect(skia.Rect.MakeLTRB(-235, -110, 235, 0), P(CO)); [c.drawPath(path([(-250 + i * 62.5, -520), (-187.5 + i * 62.5, -520), (-187.5 + i * 62.5, -440 + 8 * math.sin(t * 5 + i)), (-219 + i * 62.5, -415 + 8 * math.sin(t * 5 + i)), (-250 + i * 62.5, -440 + 8 * math.sin(t * 5 + i))]), P(OR if i % 2 else IV)) for i in range(8)]; c.drawRRect(rr(-250, -600, 250, -515, 12), P(DE)); text(c, "ASIF & NASIR", 0, -532, 70, GO, shadow=False); c.restore()
    w = math.sin(t * 9); per(c, 330 + 30 * q, 1560, 1.1, t, ASIF, dict(smile=.7, open=.8), dict(ra=(20 + 10 * w, 40), la=(-12, 0), ll=(14 * w, 10 * w), rl=(-14 * w, -10 * w)), turn=.5); per(c, 520 + 30 * q, 1600, 1.1, t, NAS, dict(smile=.8, open=.8, mouth=.3), dict(ra=(30, 100 + 12 * w), la=(-10, 0), ll=(-14 * w, -10 * w), rl=(14 * w, 10 * w)), turn=.3)
    def f(c): cap(c, "EK GHAR", 300, 350, 130, t - E(2, .42), IV, CO, -3, TQ); cap(c, "EK SHOP", 770, 350, 130, t - s, IV, RE, 3, OR)
    return f
def b3(c, t, E):                                   # one plate from above
    q = u(t); kashi(c, t, CO, IV, LB, GO, .55, (8, 8)); cam(c, 1.0 + .06 * q, 0, 0, 5 * q, t); plate(c, 540, 1000, 400, t); k = ease((q - .15) / .5); d = 150 * ease((q - .5) / .5)
    c.drawCircle(540, 860, 112, P(DE)); c.drawCircle(540, 860, 104, P(OR)); c.drawCircle(540, 860, 96, P("#c9501c")); [c.drawCircle(540 + 60 * math.cos(i * 1.4), 860 + 58 * math.sin(i * 1.4), 16, P("#f3c65a")) for i in range(5)]
    for m in (-1, 1): c.save(); c.clipRect(skia.Rect.MakeLTRB(540 if m > 0 else -400, 0, 1500 if m > 0 else 540, 2400)); c.restore(); c.save(); c.translate(m * d, 0); c.save(); c.clipRect(skia.Rect.MakeLTRB(540 if m > 0 else 200, 800, 900 if m > 0 else 540, 1400)); roti(c, 540, 1120, 165); c.restore(); han(c, 540 + m * lerp(620, 262, k), lerp(1900, 1352, k), 1.05, -m * 34, ASIF if m < 0 else NAS, "hold", mirror=m < 0); c.restore()
    return lambda c: cap(c, "EK HI PLATE", 540, 340, 180, t - E(2, .66), IV, CO, -2)
def c1(c, t, E):                                   # the cash on the counter
    q = u(t); kashi(c, t, "#8a2a1a", OR, RE, GO, .6, (0, 40)); cam(c, 1.03 + .07 * q, 0, 0, 0, t, 4); c.drawRect(skia.Rect.MakeLTRB(-400, 1060, 1500, 2300), P("#a8612c")); [c.drawLine(-100, 1120 + i * 120, 1200, 1100 + i * 120, P("#7c421a", sw=6)) for i in range(7)]; c.drawRect(skia.Rect.MakeLTRB(-400, 1050, 1500, 1074), P(DE)); s = 60 * math.sin(t * 11)
    for m, L, x in ((1, ASIF, 250), (-1, NAS, 830)): bst(c, x + 10 * math.sin(t * 9) * m, 760, 1.45, t + m, L, dict(brow=1.7, open=.85, mouth=.3 + .6 * abs(math.sin(t * 10 + m)), smile=-.4, look=(.7 * m, .2)), turn=.55 * m, tilt=4 * m)
    c.drawRect(skia.Rect.MakeLTRB(-400, 1180, 1500, 2300), P("#b56a31")); c.drawRect(skia.Rect.MakeLTRB(-400, 1172, 1500, 1190), P(DE)); [cash(c, 540 + s + 14 * i, 1400 - 12 * i, 420, -6 + 4 * i, ["#4fb0a0", "#f0b24a", "#6f9ade"][i % 3]) for i in range(4)]
    for m, L in ((-1, ASIF), (1, NAS)): han(c, 540 + s + m * 330, 1560, .95, -m * 62, L, "hold", mirror=m < 0)
    return lambda c: cap(c, "PAISON PAR LARAI", 540, 340, 160, t - E(3, .08), IV, RE, -2, OR)
def c2(c, t, E):
    q = u(t); s = E(3, .7); kashi(c, t, RE, OR, GO, IV, .7, (0, 160)); shadeb(c, DE, .6, 800); cam(c, 1.02 + .1 * q, 0, 0, -2, t, 6 + hit(t, s, .4, 26)); rays(c, 540, 1100, IV, .16, 18, t * 30); bst(c, 540, 1230, 2.5, t, NAS, dict(brow=1.8, open=1.0, mouth=.5 + .5 * abs(math.sin(t * 13)), smile=-.6, blink=False), turn=.15, tilt=4 * math.sin(t * 6), w=12)
    def f(c): t < E(3, .69) and cap(c, "NASIR CHILLAYA", 540, 480, 165, t - E(3, .5), DE, GO, -3, GO); say(c, ["TU MERA", "BHAI NAHI!"], 540, 510, 880, 430, 175, t - E(3, .69), (40, 330), IV, RE)
    return f
def c3(c, t, E):                                   # the picture breaks
    q = u(t); kashi(c, t, LB, CO, TQ, IV, .8, (0, 10)); shadeb(c, DE, .6, 500); cam(c, 1.1 - .04 * q, 0, 0, 0, t, hit(t, NOW[1], .5, 26)); crack(c, 540, 900, cl(q / .3), 19, 12, 1300, DE, 17); bst(c, 540, 1010, 2.9, t, ASIF, dict(brow=-.95, open=1.15, lift=.5, mouth=.12, tear=cl((q - .3) / .3), blink=False), turn=-.12, tilt=-3, w=12); crack(c, 540, 1500, cl((q - .1) / .35), 9, 5, 420, DE, 15, 15, 165)
    return lambda c: q > .1 and cap(c, "10 SECOND...", 540, 350, 170, q - .1, DE, IV, -3, RE)
def d1(c, t, E):                                   # the ten seconds on a clock
    q = u(t); d = dur(); k = cl(q / (d * .85)); kashi(c, t, DE, CO, "#2a6fc0", OR, .7, (0, 60)); cam(c, 1.0 + .05 * q, 0, 0, 0, t); x, y, r = 540, 960, 370; c.drawCircle(x + 12, y + 24, r + 44, P("#050f2c", .7)); c.drawCircle(x, y, r + 44, P(GO)); c.drawCircle(x, y, r + 26, P(DE)); c.drawCircle(x, y, r, P(IV)); w = skia.Path(); w.moveTo(x, y); w.arcTo(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), -90, max(.5, 359 * k), False); w.close(); c.drawPath(w, P(RE, .9)); n = min(10, 1 + int(k * 10)); [c.drawLine(x + r * .86 * math.sin(i * .62832), y - r * .86 * math.cos(i * .62832), x + r * .97 * math.sin(i * .62832), y - r * .97 * math.cos(i * .62832), P(DE, sw=14)) for i in range(10)]; flower(c, x, y, r * .75, CO, TQ, GO, t * 30); c.drawCircle(x, y, 168, P(IV)); c.drawCircle(x, y, 168, P(DE, sw=12)); text(c, str(n), x, y + 88, 240, RE if n > 6 else CO, sc=1 + .25 * (1 - eo((k * 10 % 1) / .4)), shadow=False)
    return lambda c: cap(c, "BAS 10 SECOND", 540, 380, 165, t - E(4, .02), IV, RE, -2, GO)
def d2(c, t, E):                                   # brick after brick
    q = u(t); d = dur(); k = cl(.18 + .8 * q / d); cam(c, 1.04, 0, 0, 0, t, 3); house(c, t, 1380, two=True); per(c, 190, 1640, 1.45, t, ASIF, dict(brow=-.5, open=.7), dict(head=8, torso=-3), turn=-.6); per(c, 890, 1640, 1.45, t, NAS, dict(brow=.6, open=.7), dict(la=(-24, 60), ra=(24, -60), head=-4), turn=.6); bricks(c, 430, 640, 650, 1760, 110, 62, k, None, 3, 420); m = 1760 - 1120 * k; [c.drawLine(z, max(640, m), z, 1760, P(DE, sw=9)) for z in (430, 650)]
    return lambda c: cap(c, "AGLE HI DIN...", 540, 350, 155, t - E(4, .3), IV, CO, -2)
def d3(c, t, E):                                   # the whole house in two
    q = u(t); s = E(4, .76); cam(c, 1.25 - .25 * eo(q / .6), 0, 60 * (1 - eo(q / .6)), 0, t, hit(t, s, .35, 22)); house(c, t, 1400, two=True, roof=480); c.drawRect(skia.Rect.MakeLTRB(-400, -400, 540, 2300), P(TQ, .22)); c.drawRect(skia.Rect.MakeLTRB(540, -400, 1500, 2300), P(OR, .20)); bricks(c, 465, 400, 615, 2100, 150, 62, 1); [c.drawLine(z, 400, z, 2100, P(DE, sw=10)) for z in (465, 615)]; coping(c, 465, 615, 400); crack(c, 540, 1800, cl((q - .2) / .5), 12, 8, 620, DE, 12, 180, 360)
    for m, L, x in ((-1, ASIF, 220), (1, NAS, 860)): w = math.sin(t * 8); per(c, x + m * 26 * q, 1640, 1.15, t, L, dict(), dict(head=8, ll=(9 * w, 6 * w), rl=(-9 * w, -6 * w)), back=True)
    return lambda c: cap(c, "DEEWAR BAN GAYI", 540, 330, 155, t - s, DE, GO, -2, GO)
def e1(c, t, E):                                   # Eid, alone on each side
    q = u(t); cam(c, 1.0 + .05 * q, 0, 0, 0, t)
    for m, L, x in ((-1, ASIF, 245), (1, NAS, 835)):
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-400 if m < 0 else 540, -400, 540 if m < 0 else 1500, 2300)); kashi(c, t * m, DE, CO, TQ if m < 0 else OR, GO, .6, (10, 14)); glow(c, x, 1000, 520, GO, .35); bst(c, x, 1090, 1.45, t + m, dict(L, age=L["age"] + .2), dict(brow=-.7, open=.55, look=(0, .7), smile=-.25), turn=.15 * m, tilt=3 * m); c.restore()
        c.drawRect(skia.Rect.MakeLTRB(-400, 1556, 1500, 2300), P(DE)); c.drawRect(skia.Rect.MakeLTRB(-400, 1566, 1500, 2300), P("#b56a31")); c.drawRect(skia.Rect.MakeLTRB(-400, 1566, 1500, 1590), P("#e0a860")); c.save(); c.translate(x, 1496); ink(c, 7); c.drawPath(curve([(-120, -30), (120, -30), (90, 50), (0, 74), (-90, 50)]), P(IV)); c.drawOval(skia.Rect.MakeLTRB(-120, -56, 120, -4), P("#fbe7b0")); [c.drawLine(-80 + i * 20, -40, -70 + i * 20, -22, P(OR, sw=6)) for i in range(8)]; c.restore(); [c.drawLine(-40 + i * 40 + 8 * math.sin(t * 4 + i), -70, -40 + i * 40 - 8 * math.sin(t * 4 + i), -130, P(IV, .6, sw=7)) for i in range(3)]; c.restore()
    bricks(c, 480, -50, 600, 2000, 120, 62, 1); [c.drawLine(z, -50, z, 2000, P(DE, sw=9)) for z in (480, 600)]; c.save(); c.translate(540, 640); c.rotate(-20 + 8 * math.sin(t * 2)); mn = skia.Op(skia.Path().addCircle(0, 0, 105), skia.Path().addCircle(44, -18, 92), skia.PathOp.kDifference_PathOp); c.drawPath(mn, P(DE, sw=24)); c.drawPath(mn, P(GO)); c.restore()
    sh = E(5, .14); return lambda c: cap(c, "EID AAYI", 540, 350, 190, t - E(5, .0) + .05, IV, CO, -2, GO) if t < sh else cap(c, "SHADIYAN AAYI", 540, 350, 165, t - sh, DE, GO, 2, OR)
def e2(c, t, E):                                   # ten years on the wall
    q = u(t); d = dur(); k = cl(q / (d * .8)); n = min(10, 1 + int(k * 10)); cam(c, 1.0 + .06 * q, 0, 0, 0, t); c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2300), P(DE)); bricks(c, -60, -60, 1140, 2000, 216, 96, 1, None, 8); r = np.random.default_rng(3)
    for i in range(9):
        g = cl(k * 1.35 - i * .04); x = 40 + i * 128; pts = [(x + 42 * math.sin(j * 1.1 + i), 1960 - j * 130 * g) for j in range(9 + i % 4)]; c.drawPath(curve(pts, False), P(DE, sw=15)); c.drawPath(curve(pts, False), P("#1f8f7c", sw=9)); [(c.save(), c.translate(*p), c.rotate(40 * (-1) ** j + 8 * math.sin(t * 3 + j)), c.drawOval(skia.Rect.MakeXYWH(4, -17 * g, 62 * g, 34 * g), P(DE)), c.drawOval(skia.Rect.MakeXYWH(8, -12 * g, 52 * g, 25 * g), P(TQ if j % 2 else "#58c98e")), c.restore()) for j, p in enumerate(pts)]
    z = 1 + .2 * (1 - eo((k * 10 % 1) / .4)); c.save(); c.translate(540, 940); c.rotate(-3); c.scale(z, z); c.drawRRect(rr(-270, -290, 270, 290, 26), P(DE)); c.drawRRect(rr(-252, -272, 252, 272, 20), P(IV)); c.drawRRect(rr(-252, -272, 252, -150, 20), P(RE)); [c.drawCircle(a, -272, 20, P(GO)) for a in (-130, 130)]; text(c, "SAAL", 0, -172, 96, IV, shadow=False); text(c, str(n), 0, 190, 340, CO, shadow=False); c.restore()
    return lambda c: cap(c, "POORE 10 SAAL", 540, 380, 160, t - E(5, .48), IV, RE, -2, GO)
def e3(c, t, E):
    q = u(t); cam(c, 1.0 + .05 * q, 0, 0, 0, t); house(c, t, 1400, two=True, roof=480); w = math.sin(t * 8.5); p = dict(ll=(24 * w, 18 * w), rl=(-24 * w, -18 * w), la=(-18 * w, 4), ra=(18 * w, 12), head=5)
    per(c, 400 - 90 * q, 1680, 1.55, t, ASI2, dict(brow=.3, open=.55, look=(.6, .2), blink=False), p, turn=.6, mirror=True); per(c, 690 + 90 * q, 1690, 1.55, t, NAS2, dict(brow=.3, open=.55, look=(.6, .2), blink=False), p, turn=.6); bricks(c, 485, 430, 595, 2100, 110, 62, 1); [c.drawLine(z, 430, z, 2100, P(DE, sw=10)) for z in (485, 595)]; coping(c, 485, 595, 430)
    return lambda c: cap(c, "HELLO BHI NAHI!", 540, 340, 165, t - E(5, .7), DE, GO, -2, RE)
def backyard(c, t, wx=None, n=False):
    """Courtyard with the wall seen from the front."""
    sky(c, ["#48b9d6", "#a8e2e6", "#f8f1df"], [0, .45, .8]); [c.drawOval(skia.Rect.MakeXYWH(x + 20 * t % 400, y, w, w * .3), P("#ffffff", .8)) for x, y, w in ((60, 300, 300), (700, 420, 260))]; c.drawRect(skia.Rect.MakeLTRB(-400, 860, 1500, 1400), P(DE)); bricks(c, -400, 870, 1500, 1400, 150, 62, 1); coping(c, -400, 1500, 866); floor(c, 1400)
def f1(c, t, E):
    q = u(t); s = E(6, .385); cam(c, 1.0 + .05 * q, 0, 0, 0, t, hit(t, s, .25, 14)); backyard(c, t); k = ease((t - s + .22) / .22); [c.drawLine(820 + i * 26, 1560, 820 + i * 26, 1370, P(DE, sw=17)) or c.drawLine(820 + i * 26, 1560, 820 + i * 26, 1370, P("#f0c98a", sw=10)) for i in range(3)]
    kid(c, 560, 1660, 1.5, t, dict(smile=.8, open=1, look=(-.5, -.4 * k), lift=.3, mouth=.3), dict(torso=8 - 14 * k, la=(20 - 40 * k, 60 + 40 * k), ra=(26 - 60 * k, 60 + 70 * k), ll=(-16, -10), rl=(18, 8)), mirror=True, turn=.5); a = lerp(60, -130, k); bat(c, 500 - 50 * k, 1330 - 50 * k, 1.35, a)
    z = (t - s) / .5; bx, by = (lerp(-60, 400, cl(q / max(.1, s - NOW[1]))), 1480 - 130 * abs(math.sin(cl(q / max(.1, s - NOW[1])) * 4.7))) if t < s else (400 + 300 * z, 1400 - 1300 * z); ball(c, bx, by, 34, t * 700)
    return lambda c: cap(c, "ROZ CRICKET", 540, 350, 175, t - E(6, .2), IV, CO, -2)
def f2(c, t, E):                                   # over the wall
    q = u(t); d = dur(); k = cl(q / (d * .9)); cam(c, 1.1, 0, -120, 0, t); sky(c, ["#2a9cc8", "#9adfe6", "#f8f1df"], [0, .5, .9]); rays(c, 540, 1900, IV, .18, 18, t * 8); c.drawRect(skia.Rect.MakeLTRB(-400, 1290, 1500, 2300), P(DE)); bricks(c, -400, 1300, 1500, 2100, 190, 82, 1, None, 5); coping(c, -400, 1500, 1296); x = lerp(120, 960, k); y = 1250 - 2500 * k * (1 - k) * 1.05 + 120 * k
    [ball(c, lerp(120, 960, max(0, k - j * .05)), 1250 - 2625 * max(0, k - j * .05) * (1 - max(0, k - j * .05)) + 120 * max(0, k - j * .05), 62 - j * 11, 0) for j in (4, 3, 2, 1)]; ball(c, x, y, 78, t * 600)
    return lambda c: cap(c, "DEEWAR KE PAAR", 540, 360, 155, t - E(6, .47), IV, RE, -2)
def f3(c, t, E):                                   # and it always comes back
    q = u(t); s = NOW[1] + .55; cam(c, 1.0 + .05 * q, 0, 0, 0, t); backyard(c, t); k = cl(q / .55); up = ease(q / .4); kid(c, 480, 1680, 1.75, t, dict(smile=.95, open=1.1, look=(.7, -.6), lift=.6, mouth=.5), dict(la=(-40, -150), ra=(40, 150), torso=0, head=-4), turn=0); x, y = lerp(1150, 735, k), lerp(700, 900, k) - 420 * k * (1 - k) * 2; ball(c, x, y + (6 * math.sin(t * 9) if k >= 1 else 0), 56, t * 500 * (k < 1), True, t * 2 if k >= 1 else 0)
    return lambda c: cap(c, "HAR BAAR WAPAS!", 540, 350, 165, t - E(6, .72), DE, GO, -2, TQ)
def g1(c, t, E):
    q = u(t); s = E(7, .33); kashi(c, t, TQ, IV, CO, GO, .65); shadeb(c, DE, .45, 700); cam(c, 1.0 + .09 * q, 0, 0, 0, t, hit(t, s, .3, 14)); rays(c, 540, 960, IV, .2, 16, t * 25); t > s and [c.drawLine(540 + 330 * math.cos(a), 990 + 330 * math.sin(a), 540 + 410 * math.cos(a), 990 + 410 * math.sin(a), P(GO, sw=20)) for a in (k * .5236 + t for k in range(12))]; han(c, 560, 1480, 1.75, -4, NAS2, "open"); ball(c, 540, 990 + 10 * math.sin(t * 4), 265, 20 * math.sin(t * 1.5))
    return lambda c: cap(c, "BILKUL NEW!", 540, 380, 190, t - s, IV, RE, -3, GO)
def g2(c, t, E):
    q = u(t); cam(c, 1.0 + .07 * q, 0, 0, 0, t); kashi(c, t, "#ffe3a8", OR, GO, CO, .6); shadeb(c, OR, .5, 700); bst(c, 430, 1180, 2.25, t, BOY, dict(smile=.6, open=1.1, lift=.5, mouth=.25 + .55 * abs(math.sin(t * 11)), look=(.3, -.3)), turn=.2, tilt=5 * math.sin(t * 4)); [ball(c, 880, 880 + i * 210, 82, t * 40 + i * 50, True) for i in range(4) if q > .12 * i]
    return lambda c: say(c, ["PAPA, YE HAMESHA", "NEW AATI HAI!"], 540, 440, 900, 330, 124, t - E(7, .65), (-60, 260), IV, CO)
def g3(c, t, E):                                   # he turns to the wall
    q = u(t); cam(c, 1.02 + .08 * q, 0, 0, 0, t); c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2300), P(DE)); bricks(c, -60, -60, 1140, 2000, 216, 96, 1, None, 8, dk=.25); glow(c, 760, 700, 700, GO, .35); k = ease(q / .5); bst(c, 430, 1060, 2.7, t, NAS2, dict(brow=-.35, open=.75 + .45 * k, lift=.9 * k, look=(-.3 + 1.2 * k, -.1), blink=False, mouth=.15 * k), turn=-.3 + .85 * k, tilt=3, w=12); [text(c, "?", 860 + 60 * math.sin(i * 2), 620 + i * 190, 190, GO, cl((q - .2 * i) / .15), stroke=22, sh=DE, rot=12 * math.sin(t * 4 + i), shadow=False) for i in range(3)]
    return lambda c: None
def h1(c, t, E):
    q = u(t); d = dur(); cam(c, 1.0 + .06 * q, 0, 10 * q, 0, t); backyard(c, t); ladder(c, 560, 1600, 760, 5); w = math.sin(t * 9); k = cl(q / d); per(c, 590, 1560 - 330 * k, 1.35, t, NAS2, dict(), dict(la=(-35, -150 + 22 * w), ra=(35, 150 + 22 * w), ll=(-22 - 18 * w, 20), rl=(22 - 18 * w, -20), head=-4), back=True, sh=False); kid(c, 190, 1690, 1.15, t, dict(open=1.1, smile=.4, look=(.5, -.8), lift=.6), dict(ra=(30, 120)), turn=.6)
    return lambda c: cap(c, "LADDER LAGAI", 540, 350, 165, t - E(8, .12), IV, CO, -2)
def h2(c, t, E):                                   # from the other side: his head comes up
    q = u(t); k = eo((q - .1) / .55); cam(c, 1.0 + .10 * q, 0, 0, 0, t); sky(c, ["#2a9cc8", "#9adfe6", "#f8f1df"], [0, .4, .75]); rays(c, 540, 900, GO, .22, 18, t * 10); bst(c, 540, lerp(1560, 860, k), 2.1, t, NAS2, dict(open=1.25, lift=.9, brow=-.3, look=(0, .7), mouth=.25, blink=False)); c.drawRect(skia.Rect.MakeLTRB(-400, 1120, 1500, 2300), P(DE)); bricks(c, -400, 1130, 1500, 2100, 190, 82, 1, None, 5); coping(c, -400, 1500, 1126)
    g = eo((q - .04) / .16)
    for m in (-1, 1) if g > .05 else (): hx = 540 + m * 300; ink(c, 8); [c.drawRRect(rr(hx - 62 + i * 32, 1070, hx - 34 + i * 32, 1078 + 94 * g, 14), P(NAS2["skin"])) for i in range(4)]; c.restore()
    return lambda c: cap(c, "DEEWAR KE US PAAR...", 540, 340, 145, t - E(8, .6), DE, GO, -2, GO)
def bx(c, x, y, s, t, near=False):
    c.save(); c.translate(x, y); c.scale(s, s); c.drawOval(skia.Rect.MakeLTRB(-420, 300, 420, 400), P(DE, .35)); [c.drawPath(path(p), P(DE, sw=20)) or c.drawPath(path(p), P(h)) for p, h in (([(-330, -60), (-400, -210), (-120, -230), (-20, -60)], "#c98a4a"), ([(330, -60), (400, -210), (120, -230), (20, -60)], "#b87a3c"), ([(-330, -60), (330, -60), (330, 60), (-330, 60)], "#6b3f1c"))]
    for j, (n, yy) in enumerate(((5, -96), (6, -46), (5, 6))): [ball(c, (i - (n - 1) / 2) * 112 + 6 * math.sin(t * 3 + i + j), yy + 5 * math.sin(t * 4 + i * 2 + j), 62, 40 * i + 30 * j + t * 14) for i in range(n)]
    f = path([(-330, 30), (330, 30), (310, 360), (-310, 360)]); c.drawPath(f, P(DE, sw=20)); c.drawPath(f, P("#fff", shader=lin((-330, 0), (330, 0), [col("#b87a3c"), col("#e0a860"), col("#c98a4a")]))); c.drawRRect(rr(-235, 100, 235, 300, 10), P(DE)); c.drawRRect(rr(-226, 109, 226, 291, 6), P(IV)); [c.drawPath(curve([(-180 + j * 30, 160 + i * 42 + 9 * (-1) ** j) for j in range(12 - 3 * i)], False), P(CO, .8, sw=7)) for i in range(3)]; c.restore()
def i1(c, t, E):
    q = u(t); cam(c, 1.0 + .08 * q, 0, 0, 0, t); house(c, t, 1260, roof=420); glow(c, 540, 1180, 700, GO, .5); bx(c, 540, 1270, 1.25 * back((q + .12) / .35), t)
    return lambda c: cap(c, "NEW BALLS KA BOX!", 540, 360, 160, t - E(9, .14), IV, RE, -2, GO)
def i2(c, t, E):                                   # the label, written word by word
    q = u(t); kashi(c, t, "#d99a55", "#b87a3c", "#e8b778", IV, .5, (6, 6)); cam(c, 1.0 + .05 * q, 0, 0, -3, t); [ball(c, 90 + i * 225 + 5 * math.sin(t * 3 + i), 640 + 12 * (i % 2), 116, 60 * i + t * 16) for i in range(5)]; c.drawRRect(rr(90, 800, 1010, 1420, 24), P(DE)); c.drawRRect(rr(108, 818, 992, 1402, 16), P(IV)); c.drawRRect(rr(134, 844, 966, 1376, 10), P(OR, sw=7)); a, b, e = E(9, .69), E(9, .77), E(9, .86)
    for s, y, z, g in (("MERE", 1000, a, CO), ("BHATEEJE", 1170, b, RE), ("KE LIYE", 1330, e, CO)): w = cl((t - z) / .22); w > 0 and (c.save(), c.clipRect(skia.Rect.MakeLTRB(140, y - 180, 140 + 800 * w, y + 40)), text(c, s, 540, y, 165, g, shadow=False), c.restore())
    k = cl((t - a) / max(.1, e + .22 - a)); xx = 230 + 620 * ((t - a) * 2.2 % 1 if k < 1 else 1.2); yy = 1000 if t < b else 1170 if t < e else 1330; c.save(); c.translate(xx, yy - 30); c.rotate(28); ink(c, 7); c.drawRRect(rr(-20, -330, 20, -50, 8), P(CO)); c.drawPath(path([(-20, -50), (20, -50), (0, 0)]), P("#f0c98a")); c.restore(); c.restore()
    return lambda c: cap(c, "US PAR LIKHA THA", 540, 380, 145, t - E(9, .47), DE, GO, -2, GO)
def i3(c, t, E):
    q = u(t); kashi(c, t, CO, LB, TQ, GO, .5); shadeb(c, DE, .7, 300); cam(c, 1.02 + .08 * q, 0, 0, 0, t); glow(c, 540, 1500, 800, GO, .45); bst(c, 540, 1000, 3.1, t, NAS2, dict(brow=-1, open=.8, lift=.4, look=(0, .6), smile=-.35, tear=1, mouth=.1, blink=False), tilt=3 + math.sin(t * 2), w=12, light=("#ffd98a", .4, 1))
    return lambda c: None
def night(c, t): c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2300), P("#06153f"))
def j1(c, t, E):
    q = u(t); s = E(10, .35); k = ease((q) / max(.1, s - NOW[1])); b = cl((t - s) / .12); cam(c, 1.0 + .04 * q, 0, 0, 0, t, hit(t, s, .35, 30)); night(c, t); bricks(c, -60, 300, 1140, 2000, 190, 82, 1, None, 5, dk=.42); coping(c, -60, 1140, 296); glow(c, 900, 200, 500, LB, .5); t > s and crack(c, 250, 1010, cl((t - s) / .15), 21, 11, 560, "#06153f", 18); bst(c, 800, 900, 1.9, t, NAS2, dict(brow=.9, open=.95, tear=1, mouth=.3, smile=-.2, look=(-.9, .2), blink=False), turn=-.55, tilt=-4, light=(LB, .4, 1)); a = lerp(38, -36, ease(k) ** 2) + 26 * cl((t - s - .2) / .4); hammer(c, 610, 1490, 1.15, a); han(c, 610, 1570, .95, a * .5 - 22, NAS2, "fist"); debris(c, 250, 1010, t - s, 14, 3, 800)
    return lambda c: cap(c, "USI RAAT...", 540, 340, 180, t - E(10, .02), IV, CO, -2, GO)
def j2(c, t, E):                                   # the same sound from the other side
    q = u(t); cam(c, 1.02 + .05 * q, 0, 0, 0, t); night(c, t); bricks(c, -60, -60, 1140, 2000, 216, 96, 1, None, 8, dk=.38); pu = (t * 2.3) % 1; x, y = 800, 920; [c.drawArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), 0, 360, False, P(GO, .9 * (1 - z), sw=16)) for z in (pu, (pu + .5) % 1) for r in (80 + 420 * z,)]; crack(c, x, y, .4 + .2 * q, 15, 9, 380, "#06153f", 15); cam(c, 1, hit(pu, 0, .2, 10), 0, 0, t); bst(c, 330, 1180, 2.3, t, NAS2, dict(brow=-.3, open=1.25, lift=1, look=(.9, -.2), mouth=.2, tear=.8, blink=False), turn=.5, tilt=8, light=(LB, .4, 1))
    return lambda c: (cap(c, "DOOSRI TARAF SE BHI", 540, 350, 145, t - E(10, .48), IV, CO, -2, GO), t > E(10, .72) and cap(c, "THAK! THAK!", 690, 620, 135, (t - E(10, .72)), DE, GO, 5, RE))
def hole(c, t, r, x=540, y=980, glowa=.8):
    night(c, t); c.save(); c.clipPath(skia.Path().addCircle(x, y, r * 1.14 + 130 * min(1, r / 200)), skia.ClipOp.kIntersect, True); sky(c, ["#f7bb3a", "#ffe3a0", "#ee7424"]); rays(c, x, y, IV, .35, 18, t * 22)
def j3(c, t, E):                                   # and the wall opens
    q = u(t); s = NOW[1] + .12; k = eo((t - s) / .35); cam(c, 1.0 + .08 * q, 0, 0, 0, t, hit(t, s, .45, 32)); R = 395 * k; hole(c, t, R); bst(c, 540, 1060, 2.1, t, ASI2, dict(brow=-.8, open=1, smile=.45, tear=1, lift=.5, look=(0, .1), blink=False), light=(IV, .3, 1), turn=.1); hammer(c, 850, 1400, 1.0, 14 + 4 * math.sin(t * 5)); c.restore(); bricks(c, -60, -60, 1140, 2000, 170, 82, 1, (540, 980, R), 5, dk=.4); debris(c, 540, 980, t - s, 26, 5, 1200)
    return lambda c: cap(c, "ASIF BHI TORR RAHA THA!", 540, 350, 150, t - E(10, .92), IV, RE, -2, GO)
def j4(c, t, E):                                   # heads together in the gap
    q = u(t); R = 440 + 50 * eo(q / .6); cam(c, 1.0 + .06 * q, 0, 0, 0, t); hole(c, t, R); ink(c, 11); bust(c, 715, 1085, 2.0, t + .5, ASI2, dict(open=.35, brow=-.8, smile=.75, tear=1, blink=False), turn=-.45, tilt=-13, light=(IV, .3, 1)); bust(c, 365, 1105, 1.95, t, NAS2, dict(open=.35, brow=-.9, smile=1, tear=1, blink=False), turn=.45, tilt=13, light=(IV, .3, -1)); c.restore(); c.restore(); bricks(c, -60, -60, 1140, 2000, 170, 82, 1, (540, 980, R), 5, dk=.4); crack(c, 540, 980, cl(q / .5), 31, 0, 10, GO)
    for i in range(16): a = i * .3927 + .2; z = (t * .8 + i * .17) % 1; flower(c, 540 + (R + 20 + 260 * z) * math.cos(a), 980 + (R + 20 + 260 * z) * math.sin(a), 30 * (1 - z) + 4, GO, IV, OR, t * 90)
    return lambda c: None
def k1(c, t, E):                                   # count to ten
    q = u(t); d = dur(); k = cl(q / (d * .82)); n = min(10, 1 + int(k * 10)); kashi(c, t, LB, CO, TQ, IV, .7); c.save(); c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2300), P(RE, .78 * (1 - k))); c.restore(); cam(c, 1.0 + .05 * q, 0, 0, 0, t, 5 * (1 - k)); bst(c, 540, 1020, 2.3, t, NAS, dict(brow=lerp(1, -.1, k), open=lerp(1.05, .8, k), smile=lerp(-.6, 1, k), mouth=.3 * (1 - k)), tilt=3 * math.sin(t * 6) * (1 - k), w=12)
    def f(c):
        cap(c, "10 TAK GINO", 540, 340, 190, t - E(11, .2), IV, RE, -2, GO)
        for i in range(10): x, y = 180 + (i % 5) * 180, 1330 + (i // 5) * 150; on = i < n; z = 1 + .3 * (1 - eo((k * 10 - i) / .5)) if on else 1; c.drawCircle(x, y, 62 * z, P(DE)); c.drawCircle(x, y, 53 * z, P(GO if on else IV)); text(c, str(i + 1), x, y + 27 * z, 74 * z, DE if on else "#9aa9c8", shadow=False)
    return f
def k2(c, t, E):                                   # the broken plate, joined with gold
    q = u(t); d = dur(); k = ease(q / (d * .42)); g = cl((q - d * .36) / (d * .3)); kashi(c, t, DE, CO, "#2a6fc0", TQ, .55); rays(c, 540, 960, GO, .22 * g, 18, t * 14); cam(c, 1.0 + .05 * q, 0, 0, 0, t, hit(t, NOW[1] + d * .42, .3, 16)); an = [-90, -28, 35, 100, 160, 215]; x, y, r = 540, 920, 385
    for i, a in enumerate(an):
        b = an[(i + 1) % 6] + (360 if i == 5 else 0); m = math.radians((a + b) / 2); o = 190 * (1 - k); c.save(); c.translate(o * math.cos(m), o * math.sin(m)); c.rotate((1 - k) * 22 * (-1) ** i, x, y); pz = skia.Path(); pz.moveTo(x + 24, y - 16); pz.arcTo(skia.Rect.MakeLTRB(x - r - 20, y - r - 20, x + r + 20, y + r + 20), a, b - a, False); pz.close(); c.clipPath(pz, skia.ClipOp.kIntersect, True); plate(c, x, y, r, t); c.restore()
    if g > 0: [[c.drawPath(curve(ps, False), P(h, sw=w)) for h, w in (("#8a5a10", 24), (GO, 16), ("#fff0b8", 5))] for a in an for L_ in ((r + 8) * g,) for ps in ([(x + 24, y - 16), (x + L_ * .4 * math.cos(math.radians(a + 7)), y + L_ * .4 * math.sin(math.radians(a + 7))), (x + L_ * .7 * math.cos(math.radians(a - 4)), y + L_ * .7 * math.sin(math.radians(a - 4))), (x + L_ * math.cos(math.radians(a)), y + L_ * math.sin(math.radians(a)))],)]; glow(c, x, y, 420, GO, .35 * g)
    def f(c): cap(c, "10 SECOND CHUP", 540, 370, 165, t - E(11, .41), IV, CO, -2, TQ); cap(c, "10 SAAL KA PYAR", 540, 1500, 165, t - E(11, .62), DE, GO, 2, GO)
    return f
def l0(c, t, E):
    q = u(t); cam(c, 1.0 + .05 * q, 0, 0, 0, t); kashi(c, t, OR, GO, IV, CO, .55); shadeb(c, RE, .5, 800); c.save(); c.translate(540, 1030); c.rotate(-4 + 1.5 * math.sin(t * 9)); c.drawRRect(rr(-262, -452, 262, 452, 66), P(DE)); c.drawRRect(rr(-232, -422, 232, 422, 44), P("#0f2f7c")); c.drawCircle(0, -190, 122, P(GO)); c.drawCircle(0, -190, 110, P(LB)); c.drawCircle(0, -215, 42, P(CO)); c.drawPath(curve([(-78, -108), (0, -160), (78, -108), (50, -92), (-50, -92)]), P(CO)); text(c, "???", 0, 50, 120, IV, shadow=False); text(c, "Last call: 10 saal pehle", 0, 120, 36, LB, f="s", shadow=False); pu = .5 + .5 * math.sin(t * 7); c.drawCircle(0, 280, 92 + 16 * pu, P("#35c27a", .35)); c.drawCircle(0, 280, 84, P("#23a862")); c.save(); c.translate(0, 280); c.rotate(-20 + 12 * math.sin(t * 20)); c.drawPath(curve([(-42, -24), (-20, -34), (-10, -8), (8, 10), (34, 20), (24, 42), (-14, 26), (-36, 2)]), P(IV)); c.restore(); c.restore(); z = back(q / .35); han(c, lerp(1250, 790, z), lerp(2000, 1560, z), 1.0, -28, NAS, "point")
    return lambda c: cap(c, "KIS SE BAAT BAND HAI?", 540, 360, 160, t - E(12, .04), IV, RE, -2, CO)
def l1(c, t, E):                                   # one courtyard again
    q = u(t); cm, sb = E(12, .33), E(12, .84); cam(c, 1.02 + .008 * q, 0, 0, 0, t); house(c, t, 1330, roof=560); [c.drawPath(curve([(540, 1330), (525, 1400), (560, 1480), (520, 1580), (565, 1700), (530, 1920)], False), P(h, sw=w)) for h, w in (("#8a5a10", 30), (GO, 20), ("#fff0b8", 6))]
    b = 16 * abs(math.sin(t * 6)); per(c, 180, 1690, 1.35, t, ASI2, dict(smile=.9, open=.7, mouth=.3), dict(ra=(50, 110 + 14 * math.sin(t * 6)), la=(-10, 6)), turn=.5); per(c, 900, 1690, 1.35, t, NAS2, dict(smile=.9, open=.75, mouth=.3), dict(ra=(50, 110 - 14 * math.sin(t * 6)), la=(-10, 6)), turn=.5, mirror=True); kid(c, 540, 1770 - b, 1.1, t, dict(smile=1, open=1, mouth=.6, look=(.6 * math.sin(t * 2), -.5)), dict(la=(-45, -140), ra=(45, 140)), turn=0); z = (t * .55) % 2; z = z if z < 1 else 2 - z; ball(c, lerp(330, 750, z), 1010 - 560 * z * (1 - z), 40, t * 400)
    def f(c):
        if t > cm + .1: y = t - cm - .1; s = "Apne bhai se, 2 saal se..."[:int(cl((y - .3) / 1.3) * 26)]; say(c, [], 540, 320, 940, 230, 10, y, (-250, 190)); y > .15 and (c.drawCircle(175, 318, 58, P(TQ)), c.drawCircle(175, 302, 22, P(IV)), c.drawOval(skia.Rect.MakeXYWH(139, 330, 72, 36), P(IV)), text(c, "Tumhara comment", 262, 298, 40, "#7d8db5", f="s", align=0, shadow=False), text(c, s, 262, 364, 50, DE, f="b", align=0, shadow=False))
        if t > sb - .65: y = t - sb + .65; tp = y - .75; dn = tp > 0; cap(c, "SUBSCRIBED" if dn else "SUBSCRIBE", 460, 690, 130 - 8 * math.exp(-(tp / .09) ** 2), y, "#5b6a8f" if dn else RE, IV, -2, GO); hand(c, lerp(1400, 985, ease(y / .7)) - (14 if dn and tp < .15 else 0), 720, .72, -82, NAS, "point")
    return f
SCENES = [(a, gz(f), *r) for a, f, *r in [(1, a1), (1, a2, .43), (2, b1), (2, b2, .4), (2, b3, .62), (3, c1), (3, c2, .41), (3, c3, .95), (4, d1), (4, d2, .29), (4, d3, .7), (5, e1), (5, e2, .43), (5, e3, .7), (6, f1), (6, f2, .43), (6, f3, .7), (7, g1), (7, g2, .5), (7, g3, .98), (8, h1), (8, h2, .5), (9, i1), (9, i2, .5), (9, i3, 1.06), (10, j1), (10, j2, .46), (10, j3, .84), (10, j4, 1.25), (11, k1), (11, k2, .41), (12, l0), (12, l1, .31)]]
