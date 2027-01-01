"""Short 006 'Sab se tez larka': retro sports poster. Brick-red track, lavender dawn, lime yellow. Long flat shadows, speed bands, print colours a little out of register."""
import math
import cv2, numpy as np, skia
from people import *
LI, BR, BR2, LA, LA2, CR, IN, PE = "#d8f235", "#c2402f", "#8f2a25", "#b7a2e6", "#7d68bd", "#fff1dc", "#26182f", "#ffb59a"
REH = dict(skin="#c98d5e", hair="#17121c", beard=.25, age=0, top=LI, style="tee", hstyle="side", legs="#2c2140", shoe="#fff1dc", num="1")
HAM = dict(skin="#a9704a", hair="#1c1216", beard=0, age=0, top="#8d76d6", style="tee", hstyle="messy", legs="#3a2a55", shoe="#7a4a3a", num="7")
COA = dict(skin="#bb8257", hair="#6d6468", beard=.2, beard_c="#6d6468", age=.7, top="#fff1dc", style="shirt", hstyle="short", moustache=True, legs="#3a2a55", brow_c="#4a4046", num="")
O1 = dict(skin="#d29a6c", hair="#2a1a18", beard=0, age=0, top="#ff8a5c", style="tee", hstyle="short", legs="#4a2a3a", shoe="#fff1dc", num="4"); O2 = dict(O1, skin="#96603e", top="#fff1dc", hstyle="messy", hair="#15100f", num="3")
def u(t): return t - NOW[1]
def dur(): return NOW[2] - NOW[1]
def cam(c, z=1, x=0, y=0, r=0, t=0, sh=0): c.translate(540 + sh * math.sin(t * 61), 960 + sh * math.cos(t * 47)); c.rotate(r); c.scale(z, z); c.translate(-540 + x, -960 + y)
def hit(t, e, d=.3, k=18): return k * (1 - (t - e) / d) ** 2 if 0 <= t - e < d else 0
# ---------------- print look ----------------
_tx = {}
def riso(a, t):
    if not _tx: r = np.random.default_rng(4); g = r.normal(0, 1, (H + 30, W + 30)).astype(np.float32); _tx["g"] = (1 + cv2.GaussianBlur(g, (0, 0), 1.0) * .10).astype(np.float32); y, x = np.mgrid[0:H, 0:W].astype(np.float32); _tx["l"] = ((np.sin(y * 2 * np.pi / 7) * .5 + .5) * .05).astype(np.float32)
    k = int(t * 8) % 4; o = (k * 9) % 23; M = lambda ch, dx, dy: cv2.warpAffine(ch, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    R, G, B = a[..., 0], M(a[..., 1], 3, -2), M(a[..., 2], -3, 3); f = cv2.merge([R, G, B]) / 255; f = np.clip((f - .5) * 1.10 + .5, 0, 1); g = _tx["g"][o:o + H, o:o + W]; return np.clip((f * (g - _tx["l"] * (1 - f.mean(2)))[..., None]) * np.float32([255, 250, 242]) + np.float32([6, 0, 8]), 0, 255).astype(np.uint8)
def pr(f):
    def g(c, t, E):
        s = skia.Surface(W, H); q = s.getCanvas(); q.clear(col(LA)); q.save(); cp = f(q, t, E); q.restore(); b = riso(s.toarray(colorType=skia.kRGB_888x_ColorType)[..., :3].astype(np.float32), t); c.drawImage(skia.Image.fromarray(np.ascontiguousarray(np.dstack([b, np.full((H, W), 255, np.uint8)])), colorType=skia.kRGBA_8888_ColorType), 0, 0); cp and cp(c)
    g.__name__ = f.__name__; return g
# ---------------- captions: leaning sports letters with a solid offset shadow ----------------
def cap(c, s, x, y, size, t, fg=CR, sh=IN, rot=-5, bar=None):
    if t < 0: return
    w0 = skia.Font(tf("t"), size).measureText(s); size *= min(1, 850 / w0); w = skia.Font(tf("t"), size).measureText(s) / 2; z = eo(t / .2); a = cl(z * 1.7 - .7); c.save(); c.translate(x - 220 * (1 - z), y); c.rotate(rot); c.skew(-.14, 0)
    if bar: g = eo((t - .03) / .22); c.drawRect(skia.Rect.MakeLTRB(-w - 34, -size * .99, -w - 34 + (2 * w + 68) * g, size * .16), P(bar, a))
    [c.drawLine(-w - 60 - 160 * i, -size * (.2 + .25 * i), -w - 60 - 160 * i - 300 * (1 - z), -size * (.2 + .25 * i), P(fg, 1 - z, sw=10)) for i in range(3) if z < .98]; c.restore()
    c.save(); c.skew(0, 0); q = 220 * (1 - z); c.translate(x - q, y); c.rotate(rot); c.skew(-.14, 0); c.translate(-(x - q), -y); not bar and text(c, s, x - q + size * .05, y + size * .055, size, sh, a, stroke=14, sh=sh, shadow=False); text(c, s, x - q, y, size, fg, a, shadow=False); c.restore()
def say(c, s, x, y, w, h, size, t, tail, bg=CR, fg=IN):
    if t < 0: return
    k = back(t / .25); c.save(); c.translate(x, y); c.scale(k, k); q = path([(-w / 2 + 30, -h / 2), (w / 2, -h / 2), (w / 2 - 30, h / 2), (-w / 2, h / 2)]); q = skia.Op(q, path([(tail[0] * .4 - 46, h * .3), (tail[0] * .4 + 46, h * .3), tail]), skia.PathOp.kUnion_PathOp) or q; c.save(); c.translate(12, 14); c.drawPath(q, P(IN)); c.restore(); c.drawPath(q, P(bg)); L = s.split("|"); [text(c, z, 0, (i - (len(L) - 1) / 2) * size * 1.14 + size * .36, size, fg, f="t", shadow=False) for i, z in enumerate(L)]; c.restore()
# ---------------- places ----------------
def sun(c, x, y, r, t=0, h=LI): c.drawCircle(x, y, r, P(h)); [c.drawRect(skia.Rect.MakeXYWH(x - r, y + r * (.15 + i * .2) + 6 * math.sin(t * 2), 2 * r, r * (.03 + .022 * i)), P(PE)) for i in range(4)]
def dawn(c, t, hor=1000, sx=760, sy=640, r=230, cols=(LA2, LA, PE)):
    sky(c, [cols[0], cols[1], cols[2], cols[2]], [0, .28, .55, 1]); sun(c, sx, sy, r, t); c.drawPath(path([(-300, hor), (-300, hor - 90), (100, hor - 200), (380, hor - 110), (700, hor - 240), (1000, hor - 120), (1400, hor - 200), (1400, hor)]), P(LA2)); [c.drawRect(skia.Rect.MakeXYWH(-40 + i * 118, hor - 46 - 30 * (i % 3), 90, 90), P("#5d4a96")) for i in range(11)]
def track(c, t, hor=1000, vx=540, sp=0, n=6, w=330):
    """Lanes running to a vanishing point."""
    c.drawRect(skia.Rect.MakeLTRB(-600, hor, 1700, 2700), P("#fff", shader=lin((0, hor), (0, 1920), [col("#d85a40"), col(BR), col(BR2)], [0, .4, 1]))); [c.drawLine(vx + (i - n / 2) * 12, hor, 540 + (i - n / 2) * w, 2100, P(CR, .9, sw=9)) for i in range(n + 1)]
    for i in range(9): z = ((i / 9 + t * sp) % 1) ** 2.2; y = hor + 1000 * z; c.drawLine(-300, y, 1400, y, P(BR2, .35, sw=2 + 22 * z))
    c.drawRect(skia.Rect.MakeLTRB(-600, hor - 12, 1700, hor + 8), P(CR))
def side(c, t, sp, y=1380, cols=(LA2, LA, PE), crowd=True, rel=1.0):
    """Side view track, the world runs to the left."""
    sky(c, [cols[0], cols[1], cols[2]], [0, .4, .8]); sun(c, 780, 620, 210, t); 
    if crowd:
        c.drawRect(skia.Rect.MakeLTRB(-600, 860, 1700, y), P("#5d4a96")); r = np.random.default_rng(2)
        for j in range(4):
            for i in range(20): x = (i * 90 + j * 41 - t * sp * .35) % 1800 - 300; yy = 900 + j * 88 - 8 * abs(math.sin(t * 7 + i * 1.7 + j)) * rel; c.drawCircle(x, yy, 25, P(["#a9704a", "#c98d5e", "#8a5a3c"][(i + j) % 3])); c.drawPath(path([(x - 34, yy + 78), (x - 28, yy + 28), (x + 28, yy + 28), (x + 34, yy + 78)]), P([LA, PE, CR, "#8d76d6", LI][(i * 3 + j) % 5])); c.drawArc(skia.Rect.MakeXYWH(x - 26, yy - 28, 52, 44), 180, 180, True, P(IN))
        c.drawRect(skia.Rect.MakeLTRB(-600, 1230, 1700, y), P(CR)); [c.drawRect(skia.Rect.MakeXYWH((i * 260 - t * sp) % 2080 - 400, 1230, 130, y - 1230), P(LI)) for i in range(8)]
    c.drawRect(skia.Rect.MakeLTRB(-600, y, 1700, 2700), P("#fff", shader=lin((0, y), (0, 1920), [col("#d85a40"), col(BR), col(BR2)], [0, .4, 1]))); [c.drawRect(skia.Rect.MakeLTRB(-600, yy, 1700, yy + 9 + i * 3), P(CR, .9)) for i, yy in enumerate((y + 20, y + 180, y + 400))]; [c.drawRect(skia.Rect.MakeXYWH((i * 410 - t * sp * 1.25) % 2460 - 500, y + 70 + (i % 3) * 130, 210, 10), P("#ff8a6c", .8)) for i in range(6)]
def bands(c, t, h=CR, n=9, a=.55, y0=300, y1=1750, sp=3600):
    r = np.random.default_rng(6)
    for i in range(n): y, l, v = r.uniform(y0, y1), r.uniform(240, 620), r.uniform(.7, 1.2); x = 1500 - (t * sp * v + r.uniform(0, 2400)) % 2600; c.drawPath(path([(x, y), (x + l, y - 5), (x + l, y + 5)]), P(h, a))
def rays(c, x, y, h, a=.3, n=16, rot=0):
    for i in range(n): an = math.radians(rot + i * 360 / n); w = math.pi / n * .5; c.drawPath(path([(x, y), (x + 2400 * math.cos(an - w), y + 2400 * math.sin(an - w)), (x + 2400 * math.cos(an + w), y + 2400 * math.sin(an + w))]), P(h, a))
# ---------------- people ----------------
def gait(q, torso=20, amp=1.0): w = math.sin(q); v = math.cos(q); return dict(torso=torso, head=-6, la=(-58 * w * amp, -58 * w * amp + 74), ra=(58 * w * amp, 58 * w * amp + 74), ll=(52 * w * amp + 4, 52 * w * amp - 40 * (1 - v) * .9 - 8), rl=(-52 * w * amp + 4, -52 * w * amp - 40 * (1 + v) * .9 - 8)), 26 * abs(w)
def num(c, x, y, s, n, pose, mirror=False, sit=False):
    if not n: return
    ta = pose.get("torso", 0); c.save(); c.translate(x, y - (0 if sit else 236 * s)); c.scale(s, s); c.rotate(ta * (-1 if mirror else 1)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-26, -128, 52, 56), 6, 6), P(CR)); text(c, n, 0, -82, 50, IN, shadow=False); c.restore()
def longsh(c, x, y, s, a=.5, l=1.0): c.drawPath(path([(x - 40 * s, y), (x + 50 * s, y), (x - 330 * s * l, y + 150 * s), (x - 470 * s * l, y + 150 * s)]), P(IN, a * .7))
def per(c, x, y, s, t, L, F, pose=None, n=True, shd=True, **k):
    p = pose or {}; shd and longsh(c, x, y + 2, s); person(c, x, y, s, t, L, F, p, light=k.pop("light", ("#ffe9b0", .28, 1)), **k); n and not k.get("back") and not k.get("sil") and num(c, x, y, s, L.get("num"), p, k.get("mirror", False), k.get("sit", False))
def runner(c, x, y, s, t, L, F, sp=14, torso=20, amp=1.0, ph=0, **k): p, b = gait(t * sp + ph, torso, amp); longsh(c, x, y + 4, s); per(c, x, y - b * s, s, t, L, F, p, shd=False, **k)
def bst(c, x, y, s, t, L, F, **k): bust(c, x, y, s, t, L, F, light=k.pop("light", ("#ffe9b0", .25, 1)), **k); L.get("num") and (c.save(), c.translate(x, y + 262 * s), c.scale(s * .78, s * .78), c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-82, -66, 164, 168), 14, 14), P(CR)), text(c, L["num"], 0, 70, 150, IN, shadow=False), c.restore())
def coach(c, x, y, s, t, F, **k):
    bst(c, x, y, s, t, COA, F, **{a: b for a, b in k.items() if a != "neck"}); c.save(); c.translate(x, y + 2.5 * math.sin(t * 2.1) * s); c.scale(s, s); c.translate(0, 60); c.rotate(k.get("tilt", 0)); c.translate(0, -60); q = k.get("turn", 0) * 20; c.drawPath(curve([(-90, -46), (-84, -110), (0, -150), (84, -110), (90, -46), (0, -66)]), P(BR)); c.drawPath(curve([(q - 74, -58), (q, -76), (q + 74, -58), (q + 92, -34), (q, -52), (q - 92, -34)]), P(BR2)); c.drawCircle(q * .7, -102, 17, P(LI)); c.restore()
    c.save(); c.translate(x, y); c.scale(s, s); c.drawPath(curve([(-70, 150), (-30, 260), (0, 300), (30, 260), (70, 150)], False), P(IN, sw=7)); k.get("neck", 1) and whistle(c, 4, 318, .5); c.restore()
def whistle(c, x, y, s): c.save(); c.translate(x, y); c.scale(s, s); c.drawCircle(0, 0, 62, P(LI)); c.drawPath(path([(0, -62), (170, -62), (170, -8), (40, 20)]), P(LI)); c.drawRect(skia.Rect.MakeXYWH(40, -62, 34, 26), P(IN)); c.drawCircle(0, 0, 24, P("#9db018")); c.restore()
def medal(c, x, y, s, t, n, k=1):
    c.save(); c.translate(x, y); c.rotate(5 * math.sin(t * 3 + x)); c.scale(s, s); [c.drawPath(path([(z * 74, -420), (z * 22, -420), (z * -6 + 14, -90), (z * -6 - 22, -90)]), P(h)) for z, h in ((-1, BR), (1, LA2))]; c.drawCircle(0, 0, 118, P("#a8760c")); c.drawCircle(0, 0, 106, P("#fff", shader=rad((-30, -40), 150, [col("#fff3a8"), col("#f5c11e"), col("#c8890c")]))); c.drawCircle(0, 0, 84, P("#a8760c", sw=6)); text(c, n, 0, 52, 140, "#7a5208", shadow=False); z = (t * .8 + x * .001) % 1; c.save(); c.clipPath(skia.Path().addCircle(0, 0, 106)); c.drawPath(path([(-240 + 480 * z, -130), (-190 + 480 * z, -130), (-250 + 480 * z, 130), (-300 + 480 * z, 130)]), P("#ffffff", .55)); c.restore(); c.restore()
def watch(c, x, y, r, sec, t):
    c.drawRect(skia.Rect.MakeXYWH(x - 30, y - r - 90, 60, 90), P(IN)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 60, y - r - 130, 120, 60), 18, 18), P(BR)); c.drawCircle(x + 14, y + 16, r + 24, P(IN, .5)); c.drawCircle(x, y, r + 24, P(IN)); c.drawCircle(x, y, r, P(CR)); [c.drawLine(x + r * (.78 if i % 5 == 0 else .88) * math.sin(i * .10472), y - r * (.78 if i % 5 == 0 else .88) * math.cos(i * .10472), x + r * .95 * math.sin(i * .10472), y - r * .95 * math.cos(i * .10472), P(IN, sw=9 if i % 5 == 0 else 4)) for i in range(60)]
    a = sec * 6.2832; q = skia.Path(); q.moveTo(x, y); q.arcTo(skia.Rect.MakeLTRB(x - r * .74, y - r * .74, x + r * .74, y + r * .74), -90, max(1, math.degrees(a) % 360), False); q.close(); c.drawPath(q, P(BR, .9)); c.drawLine(x - 40 * math.sin(a), y + 40 * math.cos(a), x + r * .86 * math.sin(a), y - r * .86 * math.cos(a), P(IN, sw=16)); c.drawCircle(x, y, 26, P(LI))
def tape(c, x0, x1, y, t, cut=0):
    if cut <= 0: c.drawRect(skia.Rect.MakeLTRB(x0, y, x1, y + 40), P(LI)); [c.drawRect(skia.Rect.MakeXYWH(x0 + i * 100, y, 50, 40), P(CR)) for i in range(int((x1 - x0) / 100) + 1)]
def conf(c, t, n=40, seed=3):
    r = np.random.default_rng(seed)
    for i in range(n): z = (t * r.uniform(.25, .5) + r.uniform(0, 1)) % 1; c.save(); c.translate(r.uniform(0, W) + 50 * math.sin(t * 2 + i), -40 + z * 1980); c.rotate(t * 200 + i * 40); c.drawRect(skia.Rect.MakeXYWH(-16, -9, 32, 18), P([LI, CR, BR, LA2, PE][i % 5])); c.restore()
def crowdf(c, t, F, y=1250, s=.95, n=5, L0=None):
    for j in range(2):
        for i in range(n): L = dict([O1, O2, REH, HAM][(i + j) % 4], num="", top=[CR, "#ff8a5c", LA, "#8d76d6", PE][(i * 2 + j) % 5], hstyle=["short", "messy", "side"][(i + j) % 3], glasses=(i + 2 * j) % 5 == 2); bust(c, 60 + i * 240 + j * 110, y - 260 + j * 330 - 10 * abs(math.sin(t * 6 + i * 2)) * F.get("hop", 1), s * (1 + .18 * j), t + i, L, F, turn=.2 * math.sin(i * 3))
# ---------------- shots ----------------
def a1(c, t, E):
    q = u(t); cam(c, 1.0 + .05 * q, 0, 0, -3, t, 4); side(c, t, 2200); bands(c, t, LI, 8, .8); [per(c, 500 - 130 * i, 1700, 2.15, t, REH, {}, gait((t - .035 * i) * 15, 24)[0], n=False, sil=LI, shd=False) if False else None for i in (2, 1)]; runner(c, 520 + 30 * q, 1740, 1.85, t, REH, dict(brow=.6, open=.95, mouth=.3, smile=.2, blink=False), 15, 24, turn=.6); bands(c, t + .4, CR, 5, .8)
    return lambda c: (cap(c, "SAB SE TEZ", 540, 350, 200, t + .15), cap(c, "LARKA", 540, 590, 200, t - E(1, .22), IN, rot=-5, bar=LI))
def a2(c, t, E):
    q = u(t); s = E(1, .62); cam(c, 1.0 + .09 * q, 0, 0, 0, t, hit(t, s, .3, 24)); sky(c, [BR2, BR, "#d85a40"]); rays(c, 540, 1050, BR2, .45, 16, t * 10); bst(c, 540, 1150, 2.15, t, REH, dict(brow=-.9, open=1.1 - .3 * cl(q), look=(0, .6), smile=-.6, mouth=.15), tilt=5 * ease(q / .7))
    return lambda c: cap(c, "HAAR GAYA?!", 540, 430, 250, t - s, LI)
def b1(c, t, E):
    q = u(t); cam(c, 1.0 + .05 * q, 0, 0, 0, t); dawn(c, t, 1050); track(c, t, 1050, 540, .0); conf(c, t, 34); [c.drawPath(curve([(540 + z * 90, 1290), (540 + z * 260, 1240 + 40 * math.sin(t * 9)), (540 + z * 430, 1330 + 50 * math.sin(t * 7 + 1)), (540 + z * 640, 1270)], False), P(LI, sw=34)) for z in (-1, 1)]; per(c, 540, 1760 - 30 * abs(math.sin(t * 6)), 2.1, t, REH, dict(smile=.95, open=.8, mouth=.5), dict(la=(-140, -168), ra=(140, 168), ll=(-10, -6), rl=(12, 6)), turn=0)
    return lambda c: (cap(c, "REHAN", 540, 400, 240, t - E(2, 0) - .05, IN, bar=LI),)
def b2(c, t, E):
    q = u(t); d = dur(); cam(c, 1.0 + .05 * q, 0, 0, 0, t); sky(c, ["#5d4a96", LA2, LA]); rays(c, 540, 1050, CR, .18, 18, t * 16); [medal(c, 190 + i * 350, lerp(200, [1120, 1000, 1120][i], back((q - .17 * i) / .35)), 1.25, t, str(i + 1)) for i in range(3) if q > .17 * i]
    return lambda c: cap(c, "3 SAAL, 3 GOLD!", 540, 420, 200, t - E(2, .66), LI)
def c1(c, t, E):
    q = u(t); cam(c, 1.0 + .04 * q, 0, 0, 0, t); side(c, t, 900); [runner(c, 640 + 130 * i + 60 * q, 1540 + 20 * i, .85, t, [O1, O2, REH][i], dict(smile=.5), 13, 18, ph=i, turn=.6) for i in range(3)]; runner(c, 330, 1740, 1.9, t, HAM, dict(brow=-.7, open=.8, mouth=.55, tired=True), 9, 12, .7, turn=.55); [c.drawCircle(470 + 60 * z + i * 20, 1010 + 130 * z + i * 30, 9 * (1 - z) + 3, P("#d9f1ff")) for i in range(3) for z in [(t * 1.6 + i * .33) % 1]]
    return lambda c: (cap(c, "AUR HAMZA...", 540, 370, 190, t - E(3, .02)), cap(c, "HAMESHA LAST", 540, 600, 180, t - E(3, .28), IN, bar=PE))
def c2(c, t, E):
    q = u(t); cam(c, 1.0 + .07 * q, 0, 0, 2, t); sky(c, [BR, "#ff8a5c", PE]); crowdf(c, t, dict(smile=1, mouth=.55 + .35 * abs(math.sin(t * 9)), open=.45, brow=.1), 1160)
    return lambda c: [cap(c, "HA HA", x, y, z, t - E(3, .44) - .18 * i, [LI, CR, LI][i], rot=r) for i, (x, y, z, r) in enumerate(((330, 380, 200, -10), (740, 560, 180, 8), (330, 720, 140, -6)))] and None
def c3(c, t, E):
    q = u(t); cam(c, 1.0 + .05 * q, 0, 0, 0, t); sky(c, ["#4b3a80", LA2, PE], [0, .4, .75]); sun(c, 540, 1120, 340, t); c.drawRect(skia.Rect.MakeLTRB(-600, 1340, 1700, 2700), P(IN)); [c.drawLine(-60, 1420 + i * 120, 1140, 1400 + i * 130, P(LA2, .5, sw=7)) for i in range(4)]; runner(c, 420 + 130 * q, 1390, 1.6, t, HAM, {}, 11, 14, .9, turn=.5, sil="#1d1226"); [c.drawLine((x - t * 700) % 1500 - 200, 1470 + k * 110, (x - t * 700) % 1500 - 60, 1470 + k * 110, P(LI, .6, sw=9)) for k in range(3) for x in (k * 210, k * 210 + 700)]
    return lambda c: cap(c, "PHIR BHI, ROZ!", 540, 430, 200, t - E(3, .70), LI)
def d1(c, t, E):
    q = u(t); cam(c, 1.02 + .07 * q, 0, 0, 0, t); dawn(c, t, 900, 250, 560, 170); track(c, t, 900, 1100); w = 7 * math.sin(t * 18); bst(c, 480, 1000, 1.7, t, HAM, dict(look=(.5, .9), open=.8, brow=.2), turn=.3, tilt=8); openpalm(c, 480, 1810, 1.45, 24, HAM); c.drawLine(800 + w, 1560 + w, 600 + w, 1690 + w * .5, P(IN, sw=30)); c.drawLine(600 + w, 1690 + w * .5, 572 + w, 1708 + w * .5, P(LI, sw=14)); hand(c, 960 + w, 1630 + w, 1.2, -58, HAM, "hold"); k = cl(q / dur()); [c.drawLine(500 + i * 24, 1690 + 14 * (i % 2), 514 + i * 24, 1712 - 14 * (i % 2), P(IN, sw=9)) for i in range(int(k * 4))]
    return lambda c: cap(c, "HAR RACE KE BAAD...", 540, 400, 165, t - E(4, .03))
def d2(c, t, E):
    q = u(t); cam(c, 1.0 + .12 * q, 0, 0, 0, t); sky(c, ["#4b3a80", LA2, "#4b3a80"]); rays(c, 540, 1000, IN, .25, 14, -t * 12); glow(c, 540, 1000, 620, LI, .35); hand(c, 540, 1290, 2.6, 0, HAM, "fist"); [text(c, "?", 540 + X, Y + 18 * math.sin(t * 3 + X), 210, LI, .9, rot=X * .04, shadow=False) for X, Y in ((-380, 1000), (380, 940), (330, 1380))]
    return lambda c: cap(c, "KYA LIKHTA THA?", 540, 430, 190, t - E(4, .64), IN, bar=LI)
def crouch(c, x, y, s, t, L, F, up=0, **k): per(c, x, y + 90 * s * (1 - up), s, t, L, F, dict(torso=lerp(74, 40, up), head=lerp(-34, -14, up), la=(lerp(8, -40, up), lerp(4, 20, up)), ra=(lerp(14, 50, up), lerp(6, 90, up)), ll=(lerp(70, 60, up), lerp(-50, -30, up)), rl=(lerp(-8, -44, up), lerp(-64, -60, up))), turn=.6, **k)
def e1(c, t, E):
    q = u(t); cam(c, 1.0 + .06 * q, 0, 0, 0, t); side(c, t, 0); [crouch(c, 800 - 250 * i, 1480 + i * 100, 1.15 + .22 * i, t + i, L, dict(brow=.6, open=.9, look=(.6, 0)), shd=False) for i, L in enumerate((O2, HAM, REH))]
    return lambda c: cap(c, "FINAL!", 540, 480, 330, t - E(5, .08), LI)
def e2(c, t, E):
    q = u(t); s = E(5, .36); cam(c, 1.0 + .08 * q, 0, 0, 0, t, 7 if t > s else 0); sky(c, [BR2, BR]); rays(c, 560, 1040, "#d85a40", .8, 18, t * 30); coach(c, 430, 1060, 1.9, t, dict(open=.9, brow=.5, mouth=.1, smile=-.1), turn=.2, neck=0); whistle(c, 512, 1190, 1.0); hand(c, 800, 1470, 1.2, -46, COA, "hold"); [c.drawArc(skia.Rect.MakeXYWH(660 - r, 1130 - r, 2 * r, 2 * r), -42, 84, False, P(LI, 1 - z, sw=18)) for i in range(3) for z in [(t * 2.4 + i / 3) % 1] for r in (90 + 330 * z,) if t > s]
    return lambda c: cap(c, "PHEEEE!", 560, 450, 250, t - s, CR)
def e3(c, t, E):
    q = u(t); cam(c, 1.0 + .05 * q, 0, 0, -3, t, 5); side(c, t, 2400); runner(c, 60 - 30 * q, 1560, 1.15, t, O1, dict(brow=.5, mouth=.4), 14, 20, ph=1, turn=.6); runner(c, 250 - 20 * q, 1600, 1.3, t, HAM, dict(brow=.4, open=.9, look=(.6, 0)), 14, 20, ph=2, turn=.6); runner(c, 680 + 60 * q, 1730, 2.0, t, REH, dict(brow=.5, smile=.6, open=.9), 15, 24, turn=.6); bands(c, t, CR, 8, .8)
    return lambda c: cap(c, "REHAN SAB SE AAGE", 540, 420, 180, t - E(5, .68), IN, bar=LI)
def f1(c, t, E):
    q = u(t); cam(c, 1.0 + .22 * ease(q / 1.8), 0, 8 * abs(math.sin(t * 13)), 0, t, 3); dawn(c, t, 1000, 540, 620, 210); track(c, t, 1000, 540, 1.4); z = .46 + .18 * q; [c.drawRect(skia.Rect.MakeXYWH(540 + s * 300 * z - 16, 1180 - 420 * z, 32, 420 * z), P(IN)) for s in (-1, 1)]; c.drawRect(skia.Rect.MakeLTRB(540 - 320 * z, 1180 - 480 * z, 540 + 320 * z, 1180 - 350 * z), P(IN)); text(c, "FINISH", 540, 1180 - 380 * z, 108 * z, LI, shadow=False); tape(c, 540 - 300 * z, 540 + 300 * z, 1180 - 130 * z, t)
    hand(c, 190 - 60 * math.sin(t * 13), 1900 + 90 * math.sin(t * 13), 1.0, 26, REH, "fist", mirror=True); hand(c, 890 - 60 * math.sin(t * 13), 1900 - 90 * math.sin(t * 13), 1.0, -26, REH, "fist")
    return lambda c: cap(c, "BAS 10 KADAM", 540, 390, 200, t - E(6, .18))
def f2(c, t, E):
    q = u(t); d = dur(); k = ease((q - .1) / .35); cam(c, 1.04 + .05 * q, 0, 0, -2, t, 4); side(c, t, lerp(1800, 500, k)); runner(c, -20, 1560, 1.15, t, HAM, dict(brow=.5, open=.9), 15, 20, ph=1, turn=.6); bands(c, t, CR, 5, .7); bst(c, 640, 1060, 2.0, t, REH, dict(smile=.75, brow=.2, open=.85, look=(lerp(.4, -.95, k), 0), blink=False), turn=lerp(.7, -.9, k), tilt=lerp(0, -5, k))
    return lambda c: cap(c, "PEECHE DEKHA!", 540, 420, 200, t - E(6, .68), IN, bar=PE)
def g1(c, t, E):
    q = u(t); d = dur(); cam(c, 1.0 + .10 * q, 0, 0, 0, t, hit(t, NOW[1], .25, 14)); sky(c, [LA2, LA, LA2]); rays(c, 540, 1120, "#5d4a96", .5, 16, t * 20); watch(c, 540, 1130, 370, .02 + .96 * cl(q / (d * .92)), t)
    return lambda c: cap(c, "1 SECOND", 540, 440, 270, t - E(7, .06), LI)
def g2(c, t, E):
    q = u(t); d = dur(); cam(c, 1.03, 0, 0, -3, t, 6); side(c, t, 1500); k = ease(q / (d * .8)); bands(c, t, LI, 10, .85, sp=4600); runner(c, lerp(560, 330, k), 1620, 1.6, t, REH, dict(smile=lerp(.5, -.6, k), open=1.1, lift=.6, brow=-.5, look=(.8 * k, 0)), 8, 10, .8, turn=lerp(-.7, .7, k)); runner(c, lerp(60, 740, k), 1760, 1.95, t, HAM, dict(brow=.8, open=1, mouth=.3, look=(.7, 0)), 17, 26, turn=.6)
    return lambda c: cap(c, "HAMZA!", 540, 450, 290, t - E(7, .52), CR)
def g3(c, t, E):
    q = u(t); s = NOW[1] + .28; cam(c, 1.0 + .07 * q, 0, 0, 0, t, hit(t, s, .3, 22)); sky(c, [LI, "#eefa9a", CR]); rays(c, 540, 1050, LI, .8, 16, t * 12); conf(c, t, 40); c.drawRect(skia.Rect.MakeLTRB(-50, 1640, 1130, 2100), P(BR)); [c.drawLine(540 + i * 130, 1640, 540 + i * 300, 2100, P(CR, sw=10)) for i in range(-3, 4)]; p = gait(.9 + q * 2, 8, .8)[0]; p.update(la=(-128, -160), ra=(128, 160)); per(c, 540, 1730, 2.05, t, HAM, dict(open=1.1, mouth=.7, smile=.6, brow=-.2, lift=.4), p, turn=.1)
    for z in (-1, 1): c.drawPath(curve([(540 + z * 60, 1290), (540 + z * 250, 1200 + 50 * math.sin(t * 12)), (540 + z * 430, 1300 + 50 * math.sin(t * 9 + 1)), (540 + z * 660, 1220)], False), P(BR, sw=36))
    return lambda c: cap(c, "AAGE NIKAL GAYA!", 540, 420, 190, t - E(7, .80), IN, sh=CR)
def h1(c, t, E):
    q = u(t); cam(c, 1.0 + .07 * q, 0, 0, 0, t); sky(c, ["#4b3a80", LA2]); crowdf(c, t, dict(open=1.3, lift=.9, mouth=.55, brow=-.4, hop=.15, blink=False), 1160); 
    return lambda c: cap(c, "GROUND CHUP", 540, 420, 220, t - E(8, .08))
def h2(c, t, E):
    q = u(t); s = E(8, .6); cam(c, 1.0 + .06 * q, 0, 0, 0, t); dawn(c, t, 1100, 200, 620, 170); track(c, t, 1100); z = eo(q / .45); coach(c, lerp(1300, 760, z), 1010, 1.55, t, dict(open=1.15, lift=.7, brow=-.1, mouth=.5 * abs(math.sin(t * 9)) * (q > .5), look=(-.6, .2)), turn=-.45); bst(c, 270, 1230, 1.45, t, HAM, dict(open=.95, smile=.25, brow=-.3, look=(.6, -.3), mouth=.15 + .1 * math.sin(t * 7)), turn=.45)
    return lambda c: say(c, "TU NE REHAN KO|HARAYA KAISE?", 520, 420, 860, 330, 130, t - s, (220, 290), LI)
def openpalm(c, x, y, s, rot, L):
    """Inside of an open hand: no nails, palm lines (the writing goes here)."""
    sk = mixc(L["skin"], "#ffd9b8", .38); dk = shade(sk, .66); c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); cloth(c, path([(-66, 70), (66, 70), (120, 1300), (-120, 1300)]), L["top"], 2, 6, (-90, 90, 90, 560)); c.drawPath(path([(-70, 62), (70, 62), (72, 104), (-72, 104)]), P(shade(L["top"], .7)))
    for k in range(4): a, x0 = math.radians(-14 + k * 9), -44 + k * 30; l = 122 - abs(k - 1.4) * 9; e = (x0 + math.sin(a) * l, -100 - math.cos(a) * l); c.drawLine(x0, -96, *e, P(dk, sw=33)); c.drawLine(x0, -96, *e, P(sk, sw=28)); [c.drawLine(lerp(x0, e[0], f) - 10, lerp(-100, e[1], f), lerp(x0, e[0], f) + 10, lerp(-100, e[1], f) - 1, P(dk, .7, sw=2.4)) for f in (.12, .48, .76)]
    q = path([(44, -14), (88, -58), (116, -96)], False); c.drawPath(q, P(dk, sw=36)); c.drawPath(q, P(sk, sw=31)); c.drawPath(curve([(-46, 80), (-54, 10), (-66, -50), (-60, -112), (52, -112), (66, -50), (56, 10), (46, 80)]), P("#fff", shader=lin((-70, 0), (80, 0), [col(shade(sk, .82)), col(sk), col(mixc(sk, "#ffffff", .15))])))
    for z in ([(-58, -84), (-20, -72), (20, -84), (34, -108)], [(54, -62), (10, -58), (-34, -30), (-50, 0)], [(50, -56), (22, -30), (10, 10), (14, 60)]): c.drawPath(curve(z, False), P(dk, .55, sw=3))
    c.restore()
def palm(c, x, y, s, t, k, txt="", L=HAM, z=1):
    """Hand that opens: k 0 fist .. 1 open, then the written time on the palm."""
    (hand(c, x, y, s, 0, L, "fist") if k < .5 else openpalm(c, x, y, s, 0, L)); k >= .5 and txt and (c.save(), c.translate(x, y - 46 * s), c.rotate(-6), text(c, txt, 0, 18 * s, (54 if len(txt) > 1 else 92) * s, IN, z, f="b", shadow=False), c.drawLine(-46 * s, 28 * s, 46 * s * z, 25 * s, P(IN, z, sw=3.4 * s)), c.restore())
def i0(c, t, E):
    q = u(t); cam(c, 1.0 + .07 * q, 0, 0, 0, t); dawn(c, t, 1150, 800, 700, 180); track(c, t, 1150); bst(c, 540, 1020, 2.1, t, HAM, dict(smile=.25, open=.85, brow=-.2, look=(.1, .8 * cl(q * 2)))); hand(c, 800, lerp(2100, 1690, eo(q / .5)), 1.5, -8 + 2 * math.sin(t * 5), HAM, "fist")
    return lambda c: cap(c, "HAMZA NE HAATH KHOLA", 540, 400, 160, t - E(9, .04))
def i1(c, t, E):
    q = u(t); o = NOW[1] + .12; cam(c, 1.0 + .06 * q, 0, 0, 0, t, hit(t, o, .2, 10)); sky(c, ["#4b3a80", LA2, LA]); t > o and rays(c, 540, 1100, CR, .22, 18, t * 14); palm(c, 540, 1330, 2.5, t, float(t > o)); t > o and (c.save(), c.translate(540, 1215), c.rotate(-6), c.drawTextBlob(skia.TextBlob.MakeFromString("14.2s", skia.Font(tf("b"), 125)), -165, 45, P(IN, .75, blur=13)), c.restore()); t > o + .1 and [c.drawLine(540 + 430 * math.cos(a) * 1, 900 + 430 * math.sin(a), 540 + (430 + 90 * cl((t - o) / .3)) * math.cos(a), 900 + (430 + 90 * cl((t - o) / .3)) * math.sin(a), P(LI, sw=14)) for a in np.arange(3.4, 6.1, .3)]
    return lambda c: cap(c, "REHAN KA NAAM NAHI", 540, 380, 165, t - E(9, .36))
def i2(c, t, E):
    q = u(t); s = E(9, .84); cam(c, 1.05 + .10 * q, 0, 0, 0, t, hit(t, s, .25, 12)); sky(c, [BR2, BR, "#ff8a5c"]); rays(c, 540, 1150, LI, .25, 16, t * 14); palm(c, 540, 1500, 4.0, t, 1, "14.2s", z=cl((q - .05) / .2))
    return lambda c: (cap(c, "KAL KA", 540, 340, 180, t - E(9, .76)), cap(c, "APNA TIME!", 540, 570, 210, t - s - .1, IN, bar=LI))
def j1(c, t, E):
    q = u(t); cam(c, 1.0 + .08 * q, 0, 0, 0, t); dawn(c, t, 1150, 780, 700, 200); track(c, t, 1150); bst(c, 540, 1100, 2.15, t, HAM, dict(smile=.3, brow=.1, open=.95, mouth=.45 * abs(math.sin(t * 9))), turn=.1)
    return lambda c: (cap(c, "REHAN SE RACE?", 540, 380, 185, t - E(10, .22)), cap(c, "KARTA HI NAHI", 540, 610, 185, t - E(10, .42), IN, bar=LI))
def j2(c, t, E):
    q = u(t); d = dur(); cam(c, 1.0 + .03 * q, 0, 0, -3, t, 4); side(c, t, 2000, crowd=False, cols=("#4b3a80", LA2, PE)); c.drawRect(skia.Rect.MakeLTRB(-600, 1180, 1700, 1380), P("#5d4a96")); k = ease(q / (d * .7)); bands(c, t, LI, 9, .8); c.saveLayerAlpha(None, 150); runner(c, lerp(620, 230, k), 1640, 1.75, t, dict(HAM, top="#d9ccff", skin="#cbb8e6", hair="#9a86cf", legs="#b7a2e6", shoe="#cbb8e6", num=""), dict(brow=-.5, open=.8, mouth=.3), 14, 18, ph=.8, turn=.6); c.restore(); runner(c, lerp(360, 740, k), 1760, 2.0, t, HAM, dict(brow=.7, smile=.4, open=1), 16, 24, turn=.6)
    return lambda c: (cap(c, "KAL WALE HAMZA", 540, 380, 185, t - E(10, .6)), cap(c, "KO HARATA HOON!", 540, 610, 180, t - E(10, .82), IN, bar=LI))
def k1(c, t, E):
    q = u(t); k = ease(q / .5); cam(c, 1.0 + .06 * q, 0, 0, 0, t); side(c, t * (1 - 0), 500 if q < .01 else 300); [bst(c, x, 950, .95, t + i, L, dict(smile=.6), turn=-.3 * (-1) ** i) for i, (x, L) in enumerate(((120, O1), (960, O2)))]; bst(c, 540, 1180, 1.95, t, REH, dict(brow=-.5, open=1, look=(.95 * math.sin(t * 5), 0), smile=-.3, blink=False), turn=.8 * math.sin(t * 5))
    for z in (0, 1): a = t > E(11, .3); a and z and (c.drawRect(skia.Rect.MakeLTRB(-60, 1400, 1140, 1560), P(CR)), [c.drawPath(path([(i * 170 - 100, 1400), (i * 170 - 15, 1400), (i * 170 - 85, 1560), (i * 170 - 170, 1560)]), P(BR)) for i in range(9)])
    return lambda c: (cap(c, "DOOSRON KO DEKHOGE", 540, 370, 160, t - E(11, .02)), cap(c, "TO RUK JAOGE", 540, 590, 190, t - E(11, .26), IN, bar=PE))
def k2(c, t, E):
    q = u(t); cam(c, 1.0 + .07 * q, 0, 0, 0, t); sky(c, ["#4b3a80", LA2]); c.drawRect(skia.Rect.MakeLTRB(540, -100, 1200, 2100), P(PE)); bst(c, 290, 1120, 1.55, t, HAM, dict(brow=.5, open=.95, look=(.8, 0), smile=.3), turn=.75); c.save(); c.clipRect(skia.Rect.MakeLTRB(540, -100, 1200, 2100)); c.saveLayerAlpha(None, 190); bst(c, 800, 1120, 1.55, t, dict(HAM, top="#d9ccff", num=""), dict(brow=.5, open=.95, look=(-.8, 0), smile=.3), turn=-.75); c.restore(); c.restore(); c.drawRect(skia.Rect.MakeLTRB(524, -100, 556, 2100), P(CR)); [c.drawLine(620 + i * 130 + 30 * math.sin(t), 700, 560 + i * 130 + 30 * math.sin(t), 900, P("#ffffff", .5, sw=14)) for i in range(3)]; c.drawCircle(540, 1120, 96 + 6 * math.sin(t * 8), P(BR)); text(c, "VS", 540, 1158, 110, CR, shadow=False)
    return lambda c: cap(c, "KHUD SE RACE KARO", 540, 430, 175, t - E(11, .46), LI)
def k3(c, t, E):
    q = u(t); d = dur(); cam(c, 1.0 + .05 * q, 0, 0, 0, t); sky(c, [LA2, LA, PE, CR], [0, .3, .6, 1]); sun(c, 800, 760, 250, t); n = min(3, int(q / (d * .26))); f = cl(q / (d * .26) - n); f = ease(f / .7) if n < 3 else 0
    for i in range(5): x, y = -40 + i * 250, 1640 - i * 130; c.drawRect(skia.Rect.MakeLTRB(x, y, x + 1400, 2400), P([BR2, BR, "#d85a40", "#ff8a5c", LI][i])); c.drawRect(skia.Rect.MakeLTRB(x, y, x + 1400, y + 14), P(CR)); text(c, f"Din {i + 1}", x + 120, y + 90, 62, CR if i < 4 else IN, f="b", shadow=False)
    x, y = 90 + (n + f) * 250, 1642 - (n + f) * 130 - 70 * math.sin(f * 3.14); w = math.sin(f * 3.14); per(c, x, y, 1.15, t, HAM, dict(smile=.7, open=.9, brow=.2), dict(la=(-50 * w, -10 * w), ra=(60 * w, 100 * w), ll=(50 * w, -20 * w), rl=(-20 * w, -40 * w), torso=8 * w), turn=.55, shd=False)
    return lambda c: cap(c, "ROZ EK KADAM AAGE!", 540, 400, 170, t - E(11, .78), IN, bar=LI)
def l0(c, t, E):
    q = u(t); cam(c, 1.0 + .07 * q, 0, 0, 0, t); sky(c, [LI, "#eefa9a", CR]); rays(c, 540, 1050, CR, .5, 16, t * 12); palm(c, 540, 1330, 2.5, t, 1, "?", REH if False else HAM)
    return lambda c: (cap(c, "KAL SE BETTER", 540, 360, 190, t - E(12, .02), CR), cap(c, "KIS CHEEZ MEIN?", 540, 590, 180, t - E(12, .22), LI, bar=IN))
def l1(c, t, E):
    q = u(t); cm, sb = E(12, .35), E(12, .84); cam(c, 1 + .012 * q, 0, 0, 0, t); dawn(c, t, 1180, 780, 900, 170); track(c, t, 1180); k = .35 * abs(math.sin(t * 7)); per(c, 230, 1740, 1.45, t, HAM, dict(smile=.85, open=.85, mouth=k), dict(ra=(36, 120 + 8 * math.sin(t * 4)), la=(-10, 4)), turn=.4); per(c, 620, 1740, 1.45, t + 1, REH, dict(smile=.8, open=.85, mouth=.35 * abs(math.sin(t * 6 + 2))), dict(ra=(20, 40), la=(-60, -110 - 8 * math.sin(t * 5))), turn=.4, mirror=True)
    def cp(c):
        z = t - cm
        if z > 0: s = "Roz 10 min reading"[:int(cl((z - .4) / 1.2) * 18)]; c.save(); c.translate(540, 390); g = back(z / .25); c.scale(g, g); B = lambda h: c.drawPath(path([(-420, -120), (450, -120), (420, 120), (-450, 120)]), P(h)); c.translate(12, 14); B(IN); c.translate(-12, -14); B(CR); c.drawCircle(-350, 0, 56, P(LA2)); c.drawCircle(-350, -16, 21, P(CR)); c.drawOval(skia.Rect.MakeXYWH(-385, 12, 70, 34), P(CR)); text(c, "Tumhara comment", -264, -26, 42, "#7d68bd", f="s", align=0, shadow=False); text(c, s, -264, 48, 62, IN, f="b", align=0, shadow=False); c.restore()
        z = t - sb + .6
        if z > 0: tp = z - .7; dn = tp > 0; cap(c, "SUBSCRIBED" if dn else "SUBSCRIBE", 540, 740, 150 - 8 * math.exp(-(tp / .09) ** 2), z, CR, rot=-3, bar="#5d4a96" if dn else "#e62117"); hand(c, lerp(1060, 830, ease(z / .6)), lerp(1420, 985, ease(z / .6)) - (16 if dn and tp < .15 else 0), .85, -18, HAM, "point")
    return cp
SCENES = [(1, a1), (1, a2, .5), (2, b1), (2, b2, .58), (3, c1), (3, c2, .44), (3, c3, .66), (4, d1), (4, d2, .58), (5, e1), (5, e2, .34), (5, e3, .6), (6, f1), (6, f2, .52), (7, g1), (7, g2, .4), (7, g3, .72), (8, h1), (8, h2, .3), (9, i0), (9, i1, .28), (9, i2, .64), (10, j1), (10, j2, .53), (11, k1), (11, k2, .45), (11, k3, .71), (12, l0), (12, l1, .33)]
SCENES = [(s[0], pr(s[1]), *s[2:]) for s in SCENES]
