"""Short 003 'Papa ka jhoot': plum + magenta rain night, street-lamp yellow, comic book ink + halftone dots, slanted panels."""
import math
import numpy as np, skia
from people import *
PAPA = dict(skin="#bb7f54", hair="#4b4346", beard=.3, beard_c="#5d5356", age=.75, top="#7f93bd", style="shirt", hstyle="side", moustache=True, legs="#2b2438", brow_c="#3b3336")
RIDE = dict(PAPA, top="#e23d6d", style="hoodie")
BETA = dict(skin="#c88e60", hair="#17121c", beard=.0, age=0, top="#ffb930", style="hoodie", hstyle="messy", legs="#33406e")
DO1 = dict(skin="#a96f47", hair="#1a1416", beard=.5, age=.1, top="#3aa79b", style="shirt", hstyle="side", moustache=True, legs="#2a2f45")
DO2 = dict(skin="#d19a6d", hair="#2a1a14", beard=0, age=0, top="#8a5fe0", style="hoodie", hstyle="short", glasses=True, legs="#2a2f45")
YE, WH, INK, MG, PL = "#ffd23f", "#fff4e2", "#150720", "#d92c7a", "#3a1452"
def u(t): return t - NOW[1]
def left(t): return NOW[2] - t
def cam(c, z=1, x=0, y=0, r=0, t=0, sh=0): c.translate(540 + sh * math.sin(t * 61), 960 + sh * math.cos(t * 47)); c.rotate(r); c.scale(z, z); c.translate(-540 + x, -960 + y)
def hit(t, e, d=.3, k=18): return k * (1 - (t - e) / d) ** 2 if 0 <= t - e < d else 0
def flash(c, t, e, h=WH, a=.5, d=.18):
    if 0 <= t - e < d: c.drawRect(skia.Rect.MakeWH(W, H), P(h, a * (1 - (t - e) / d)))
# ---- comic kit ----
def dots(c, h, a=.35, y0=0, y1=H, up=True, st=36, k=.62):
    """Halftone: dots grow towards one edge."""
    for j, y in enumerate(np.arange(y0, y1 + st, st * .5)):
        v = (y - y0) / max(1, y1 - y0); r = st * k * (v if up else 1 - v)
        if r > 1.2:
            for x in np.arange(-st + (j % 2) * st / 2, W + st, st): c.drawCircle(x, y, r, P(h, a))
def rays(c, x, y, h, a=.16, n=18, rot=0, r=2200):
    for i in range(n): an = math.radians(rot + i * 360 / n); w = math.pi / n * .5; c.drawPath(path([(x, y), (x + r * math.cos(an - w), y + r * math.sin(an - w)), (x + r * math.cos(an + w), y + r * math.sin(an + w))]), P(h, a))
def cap(c, s, x, y, size, t, bg=YE, fg=INK, rot=-3):
    """Caption on a slanted ink box (comic narration box)."""
    if t < 0: return
    m = 940 - 2 * abs(x - 540); w0 = skia.Font(tf("t"), size).measureText(s) + size * .56; size = size * min(1, m / w0) if m > 300 else size
    k = 1 + .5 * (1 - eo(t / .16)); a = cl(t / .06); w = skia.Font(tf("t"), size).measureText(s) / 2 + size * .28; tp, bt = -size * 1.02, size * .2
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); q = [(-w - 10, tp), (w + 16, tp + 8), (w - 6, bt), (-w + 8, bt + 8)]
    c.save(); c.translate(12, 16); c.drawPath(path(q), P(INK, .75 * a)); c.restore(); c.drawPath(path(q), P(bg, a)); c.drawPath(path(q), P(INK, a, sw=8)); c.restore()
    pop(c, s, x, y - size * .02, size, t, fg, rot, stroke=0)
def bubble(c, x, y, w, h, s, size, t, tail=(0, 160), bg="#ffffff", fg=INK, spiky=False, f="b"):
    if t < 0: return
    k = back(t / .28); c.save(); c.translate(x, y); c.scale(k, k); n = 26 if spiky else 40; pts = []
    for i in range(n): an = i * 2 * math.pi / n; r = (1.16 if i % 2 else .93) if spiky else 1; pts.append((w / 2 * r * abs(math.cos(an)) ** (.62 if not spiky else 1) * (1 if math.cos(an) > 0 else -1), h / 2 * r * abs(math.sin(an)) ** (.62 if not spiky else 1) * (1 if math.sin(an) > 0 else -1)))
    b = path(pts); tx = tail[0]; m = path([(tx * .35 - 34, h * .3 * (1 if tail[1] > 0 else -1)), (tx * .35 + 34, h * .3 * (1 if tail[1] > 0 else -1)), (tx, tail[1])])
    q = skia.Op(b, m, skia.PathOp.kUnion_PathOp) or b
    c.save(); c.translate(10, 14); c.drawPath(q, P(INK, .5)); c.restore(); c.drawPath(q, P(bg)); c.drawPath(q, P(INK, sw=8)); L = s.split("|")
    for i, z in enumerate(L): text(c, z, 0, (i - (len(L) - 1) / 2) * size * 1.12 + size * .34, size, fg, f=f, shadow=False)
    c.restore()
def panel(c, pts, fn, bw=16):
    p = path(pts); c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True); fn(); c.restore(); c.drawPath(p, P(WH, sw=bw + 10)); c.drawPath(p, P(INK, sw=bw - 6))
def rain(c, t, n=90, a=.42, sp=2600, wet=None):
    r = np.random.default_rng(8)
    for i in range(n):
        z = r.uniform(.5, 1.1); x, y = r.uniform(-60, 1300), (r.uniform(0, 2100) + t * sp * z) % 2100 - 100; l = 70 * z; xx = x - (y * .16); c.drawLine(xx, y, xx - l * .16, y + l, P("#cfd4ff", a * z, sw=3.6 * z))
    if wet:
        for i in range(16): q = (t * 1.9 + r.uniform(0, 1)) % 1; x, y = r.uniform(0, W), r.uniform(wet, 1900); c.drawOval(skia.Rect.MakeXYWH(x - 44 * q, y - 11 * q, 88 * q, 22 * q), P("#ffe9b0", .55 * (1 - q), sw=3.5))
def street(c, t, y=1400, lampx=850):
    sky(c, ["#1c0830", "#5a1a63", "#a42a6e"], [0, .5, .85]); r = np.random.default_rng(21); x = -160
    for lay, hh0, hh1, hc in ((0, 700, 1050, "#331047"), (1, 380, 760, "#220a33")):
        x = -200
        while x < 1300:
            w, hh = r.uniform(150, 260), r.uniform(hh0, hh1); c.drawRect(skia.Rect.MakeLTRB(x, y - hh, x + w, y), P(hc)); c.drawLine(x, y - hh, x + w, y - hh, P("#7a2f80", .8, sw=5))
            for i in range(int(w // 52)):
                for j in range(int(hh // 92)):
                    if r.random() < .36: c.drawRect(skia.Rect.MakeXYWH(x + 18 + i * 50, y - hh + 34 + j * 90, 26, 42), P(YE if r.random() < .75 else "#ff7ab0", .55 + .35 * math.sin(t * 1.7 + i * 2 + j) ** 2))
            x += w + 8
    c.drawRect(skia.Rect.MakeLTRB(-400, y, 1500, 2500), P("#fff", shader=lin((0, y), (0, 1920), [col("#6b2468"), col("#1b0829")])))
    for i in range(9): q = r.uniform(-50, 1100); c.drawRect(skia.Rect.MakeXYWH(q + 8 * math.sin(t * 3 + i), y + 10, r.uniform(16, 40), r.uniform(150, 420)), P(YE if i % 2 else "#ff7ab0", .16, blur=9))
    if lampx is not None: c.drawLine(lampx, y + 30, lampx, y - 640, P(INK, sw=22)); c.drawPath(curve([(lampx, y - 630), (lampx - 40, y - 720), (lampx - 150, y - 715)], False), P(INK, sw=18)); c.drawPath(path([(lampx - 210, y - 690), (lampx - 90, y - 690), (lampx - 115, y - 735), (lampx - 185, y - 735)]), P(INK)); c.drawPath(path([(lampx - 205, y - 688), (lampx - 95, y - 688), (lampx + 150, y + 90), (lampx - 470, y + 90)]), P("#fff", blend=ADD, shader=lin((0, y - 690), (0, y + 90), [col(YE, .42), col(YE, .03)]))); glow(c, lampx - 150, y - 680, 300, YE, .9)
def room(c, t, y=1500, lamp=True):
    sky(c, ["#4a1a5e", "#7a2a72", "#5a1c58"]); 
    for i in range(12): c.drawRect(skia.Rect.MakeXYWH(-40 + i * 100, -200, 46, 2000), P("#ffffff", .035))
    c.drawRect(skia.Rect.MakeLTRB(-400, y, 1500, 2600), P("#fff", shader=lin((0, y), (0, 1920), [col("#a4553c"), col("#3a1626")]))); c.drawRect(skia.Rect.MakeLTRB(-400, y - 26, 1500, y), P("#2a0d38"))
    for i in range(6): c.drawLine(540 + (i - 2.5) * 200, y, 540 + (i - 2.5) * 460, 1960, P("#2a0d1c", .45, sw=5))
    if lamp: glow(c, 860, 420, 900, YE, .42); c.drawLine(860, -100, 860, 330, P(INK, sw=8)); c.drawPath(path([(760, 420), (960, 420), (905, 320), (815, 320)]), P(YE)); c.drawPath(path([(760, 420), (960, 420), (905, 320), (815, 320)]), P(INK, sw=8))
def door(c, x, y, w, h, k, t, out=None):
    """k 0 closed .. 1 open (swings to the left); rain night behind it."""
    R = skia.Rect.MakeLTRB(x - w / 2, y - h, x + w / 2, y); c.save(); c.clipRect(R); c.drawRect(R, P("#fff", shader=lin((0, y - h), (0, y), [col("#1c0830"), col("#a42a6e")]))); glow(c, x + 60, y - h * .7, w, "#ff9ac0", .5); rain(c, t, 60); 
    if out: out()
    c.restore(); c.drawRect(R, P(INK, sw=34)); c.drawRect(R, P("#c9793f", sw=20)); d = w * (1 - .86 * k)
    if k < 1.01: c.drawPath(path([(x - w / 2, y - h), (x - w / 2 + d, y - h - 40 * math.sin(k * 3.1)), (x - w / 2 + d, y + 40 * math.sin(k * 3.1)), (x - w / 2, y)]), P(mixc("#d6843f", "#7a3a22", k))); c.drawPath(path([(x - w / 2, y - h), (x - w / 2 + d, y - h - 40 * math.sin(k * 3.1)), (x - w / 2 + d, y + 40 * math.sin(k * 3.1)), (x - w / 2, y)]), P(INK, sw=9)); c.drawCircle(x - w / 2 + d * .86, y - h * .47, 15, P(YE)); [c.drawRect(skia.Rect.MakeXYWH(x - w / 2 + d * .18, y - h * z, d * .62, h * .34), P(INK, .5, sw=7)) for z in (.9, .45)]
def helmet(c, x, y, s, t, turn=0, tilt=0, visor=0, shine=True, sway=True):
    """Full helmet over a bust() head (same x, y, s, turn, tilt). The eyes stay visible in the window."""
    c.save(); c.translate(x, y + (2.5 * math.sin(t * 2.1) * s if sway else 0)); c.scale(s, s); c.translate(0, 60); c.rotate(tilt); c.translate(0, -60); q = turn * 20
    S = curve([(0, -150), (84, -128), (122, -60), (124, 30), (104, 104), (56, 136), (0, 144), (-56, 136), (-104, 104), (-124, 30), (-122, -60), (-84, -128)]); O = curve([(q, -60), (q + 58, -56), (q + 84, -34), (q + 84, 6), (q + 66, 32), (q, 40), (q - 66, 32), (q - 84, 6), (q - 84, -34), (q - 58, -56)])
    sh = skia.Op(S, O, skia.PathOp.kDifference_PathOp); c.drawPath(sh, P("#fff", shader=lin((-120, -140), (120, 140), [col("#ff6a94"), col("#d92c5e"), col("#7a1238")]))); c.save(); c.clipPath(sh, skia.ClipOp.kIntersect, True)
    c.drawRect(skia.Rect.MakeXYWH(q - 17, -160, 34, 110), P(WH)); c.drawPath(curve([(-120, 60), (-60, 92), (0, 98), (60, 92), (120, 60), (120, 80), (60, 112), (0, 118), (-60, 112), (-120, 80)]), P(WH, .9)); c.restore(); c.drawPath(S, P(INK, sw=6)); c.drawPath(O, P(INK, sw=9)); [c.drawLine(q - 24 + k * 16, 62, q - 24 + k * 16, 78, P(INK, sw=5)) for k in range(4)]
    if visor > 0: c.save(); c.clipPath(O, skia.ClipOp.kIntersect, True); c.drawRect(skia.Rect.MakeLTRB(-130, -90, 130, -60 + 105 * visor), P("#2a1040", .55)); c.drawPath(path([(q - 60, -70), (q - 28, -70), (q - 62, 50), (q - 94, 50)]), P("#ffffff", .28)); c.restore()
    if shine: e = skia.Path(); e.moveTo(-96, -60); e.quadTo(-84, -112, -44, -128); c.drawPath(e, P("#ffffff", .75, sw=8))
    c.restore()
def rider(c, x, y, s, t, L, F, pose, turn=.3, hel=True, **k):
    person(c, x, y, s, t, L, F, pose, turn=turn, **k)
    if hel: ta = math.radians(pose.get("torso", 0)); br = 2 * math.sin(t * 2.2); m = -1 if k.get("mirror") else 1; hx, hy = math.sin(ta) * 208, -math.cos(ta) * (168 + br) - 62 - (0 if k.get("sit") else 236); c.save(); c.translate(x, y); c.scale(m, 1); helmet(c, hx * s, hy * s, .74 * s, t, turn, pose.get("torso", 0) * .5 + pose.get("head", 0), sway=False); c.restore()
def burger(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    for p, h in ((curve([(-100, -14), (-84, -70), (0, -98), (84, -70), (100, -14)]), "#f0a03c"), (curve([(-108, -14), (-60, 6), (-20, -8), (20, 8), (64, -8), (108, -10), (100, 14), (-100, 14)]), "#58b947"), (path([(-98, 8), (98, 8), (92, 38), (-92, 38)]), "#6b2a1a"), (path([(-98, 8), (98, 8), (40, 34), (10, 12)]), YE), (curve([(-98, 40), (98, 40), (84, 78), (-84, 78)]), "#e08f30")): c.drawPath(p, P(h)); c.drawPath(p, P(INK, sw=6))
    [c.drawOval(skia.Rect.MakeXYWH(a, b, 14, 8), P(WH)) for a, b in ((-50, -62), (-14, -78), (26, -66), (52, -46), (-20, -48))]; c.restore()
def bag(c, x, y, s, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); q = path([(-120, -150), (120, -150), (108, 170), (-108, 170)]); c.drawPath(q, P("#fff", shader=lin((-120, 0), (120, 0), [col("#b87840"), col("#e8b274"), col("#c98a50")]))); c.drawPath(q, P(INK, sw=9)); [c.drawLine(-120 + k * 30, -150, -105 + k * 30, -172 + 22 * (k % 2), P(INK, sw=8)) for k in range(8)]; burger(c, 0, 10, .8); c.restore()
def bike(c, x, y, s, t, sp=1, box=True):
    c.save(); c.translate(x, y); c.scale(s, s)
    for a in (-150, 160):
        c.drawCircle(a, 0, 72, P(INK)); c.drawCircle(a, 0, 52, P("#b9a6c9", sw=8)); [c.drawLine(a, 0, a + 50 * math.cos(t * 16 * sp + k * 1.047), 50 * math.sin(t * 16 * sp + k * 1.047), P("#b9a6c9", sw=4)) for k in range(6)]
    c.drawPath(path([(-150, 0), (-60, -20), (60, -14), (160, 0), (110, -170)], False), P(INK, sw=17)); c.drawPath(curve([(-170, -110), (-40, -122), (60, -92), (110, -150), (130, -120), (70, -50), (-60, -44), (-150, -76)]), P("#e23d6d")); c.drawPath(curve([(-170, -110), (-40, -122), (60, -92), (110, -150), (130, -120), (70, -50), (-60, -44), (-150, -76)]), P(INK, sw=7)); c.drawPath(curve([(-180, -124), (-20, -136), (0, -116), (-170, -102)]), P(INK)); c.drawLine(110, -165, 84, -196, P(INK, sw=13)); c.drawOval(skia.Rect.MakeXYWH(118, -172, 34, 44), P(YE)); glow(c, 150, -150, 260, YE, .7); c.drawPath(path([(148, -150), (900, -260), (900, 60)]), P("#fff", blend=ADD, shader=lin((148, 0), (800, 0), [col(YE, .4), col(YE, 0)])))
    if not box: c.restore(); return
    R = skia.Rect.MakeXYWH(-290, -330, 180, 180); c.drawRect(R, P(YE)); c.drawRect(R, P(INK, sw=9)); burger(c, -200, -232, .62); c.restore()
def drops(c, t, s0=5, n=20):
    r = np.random.default_rng(s0)
    for i in range(n): x, y, w = r.uniform(0, W), r.uniform(0, H), r.uniform(5, 13); y = (y + t * r.uniform(20, 160)) % H; c.drawOval(skia.Rect.MakeXYWH(x, y, w, w * 1.5), P("#e9e2ff", .5)); c.drawCircle(x + w * .35, y + w * .4, w * .18, P("#ffffff", .9))
def wbust(c, *a, ink=9, **k):
    """bust with a comic ink outline."""
    f = skia.ImageFilters; pa = skia.Paint(ImageFilter=f.Merge([f.ColorFilter(skia.ColorFilters.Blend(col(INK), skia.BlendMode.kSrcIn), f.Dilate(ink, ink)), None])); c.saveLayer(None, pa); bust(c, *a, **k); c.restore()
def layer(c, ink=8):
    f = skia.ImageFilters; c.saveLayer(None, skia.Paint(ImageFilter=f.Merge([f.ColorFilter(skia.ColorFilters.Blend(col(INK), skia.BlendMode.kSrcIn), f.Dilate(ink, ink)), None])))
# ---------------- shots ----------------
def a1(c, t, E):
    q = u(t); sky(c, ["#5a1a63", "#d92c7a", "#ff9a4a"]); rays(c, 540, 900, YE, .22, 16, t * 14); dots(c, PL, .55, 1050, 1920); c.save(); cam(c, 1.02 + .08 * q, 0, 0, 0, t); wbust(c, 540, 1010, 2.6, t, PAPA, dict(smile=.55, open=.95, look=(.25 * math.sin(t * 2.4), 0), lift=.3), turn=.15, light=(YE, .35, 1)); c.restore(); cap(c, "TUMHARE", 540, 300, 150, t + .3, WH, INK, -3); cap(c, "PAPA NE", 540, 500, 175, t + .22, YE, INK, 2)
def a2(c, t, E):
    q = u(t); sky(c, ["#1c0830", "#6b1f6e", "#d92c7a"]); dots(c, MG, .5, 900, 1920); c.save(); cam(c, 1.0 + .05 * q, 0, 0, 0, t, hit(t, E(1, .62), .3, 16)); wbust(c, 540, 1080, 2.5, t, BETA, dict(open=1.2, brow=-.25, lift=.8, mouth=.35, look=(0, -.6)), turn=-.12, light=(YE, .35, -1)); c.restore(); bubble(c, 540, 430, 900, 420, "", 10, t - E(1, .56), (60, 340), spiky=True); pop(c, "JHOOT", 540, 440, 190, t - E(1, .57), "#d3205f", -4, stroke=0); pop(c, "BOLA HAI?", 540, 575, 118, t - E(1, .74), INK, -2, stroke=0)
def b1(c, t, E):
    q = u(t); c.save(); cam(c, 1.0 + .07 * q, 30 - 40 * q, 0, 0, t); street(c, t); w = math.sin(q * 6.5); layer(c); person(c, 380 + 150 * q, 1660, 1.55, t, dict(PAPA), dict(open=.7, brow=-.3, look=(.4, .7)), dict(torso=9, head=8, ll=(26 * w, 8 + 20 * w), rl=(-26 * w, 8 - 20 * w), la=(-16 * w, 10), ra=(10 + 8 * w, 16)), turn=.6, light=(YE, .4, 1)); c.restore(); rain(c, t, 110, wet=1450); c.restore(); cap(c, "HAR RAAT", 430, 330, 170, t - E(2, .02), YE, INK, -4); cap(c, "LATE!", 740, 540, 190, t - E(2, .22), MG, WH, 4)
def b2(c, t, E):
    q = u(t); c.save(); cam(c, 1.04 + .05 * q, 0, 0, -1.5, t); room(c, t, 1500, False); glow(c, 860, 420, 900, YE, .42); R = 175; x, y = 300, 620; c.drawCircle(x + 14, y + 18, R, P(INK, .6)); c.drawCircle(x, y, R, P(WH)); c.drawCircle(x, y, R, P(INK, sw=16)); [c.drawLine(x + R * .78 * math.sin(k * .5236), y - R * .78 * math.cos(k * .5236), x + R * .9 * math.sin(k * .5236), y - R * .9 * math.cos(k * .5236), P(INK, sw=9)) for k in range(12)]; m = 300 + 40 * ease(q / 1.2)
    for a, l, w in ((330 + m / 12, .48, 15), (m, .72, 10)): a = math.radians(a); c.drawLine(x, y, x + R * l * math.sin(a), y - R * l * math.cos(a), P(MG if w == 10 else INK, sw=w))
    layer(c); person(c, 640, 1700, 1.95, t, PAPA, dict(smile=.35, open=.62, tired=True), dict(torso=5, head=9 + 2 * math.sin(t * 2), la=(-8, 4), ra=(10, 14)), turn=-.35, light=(YE, .35, 1)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(700, 1420, 190, 140), 20, 20), P("#4a2a20")); c.drawRect(skia.Rect.MakeXYWH(770, 1396, 50, 30), P("#4a2a20", sw=11)); c.restore(); c.restore(); cap(c, "SAME JAWAB", 540, 330, 165, t - E(2, .5), YE, INK, -3)
def b3(c, t, E):
    q = u(t); sky(c, ["#ff9a4a", "#d92c7a", "#5a1a63"]); dots(c, YE, .35, 0, 1000, False); rays(c, 540, 1300, INK, .12, 20, -t * 12)
    c.save(); cam(c, 1.0 + .05 * q, 0, 0, 0, t); wbust(c, 540, 1330, 1.75, t, PAPA, dict(smile=.5, open=.7, mouth=.35 * abs(math.sin(t * 9)), tired=True), turn=.1, light=(YE, .35, 1))
    for i, (x, y, d) in enumerate(((330, 440, "MONDAY"), (750, 640, "TUESDAY"), (350, 850, "WEDNESDAY"))): bubble(c, x, y, 520, 230, d + "|Office meeting", 54, q - .18 * i, (120 * (1 if x < 500 else -1), 190), YE if i == 1 else "#ffffff")
    c.restore()
def c1(c, t, E):
    q = u(t); sky(c, ["#8a1238", "#d92c5e", "#3a0a2a"]); rays(c, 540, 900, INK, .25, 22, 6 * math.sin(t * 9)); c.save(); cam(c, 1.02 + .08 * q, 0, 0, -2, t, 5); wbust(c, 540, 960, 2.8, t, BETA, dict(brow=.95, open=.85, mouth=.25 + .5 * abs(math.sin(t * 11)), smile=-.4, look=(.5, 0)), turn=.35, tilt=2 * math.sin(t * 5), light=("#ffb0c8", .3, 1)); c.restore(); cap(c, "MERE LIYE", 540, 340, 180, t - E(3, .27), WH, INK, -4)
def c2(c, t, E):
    q = u(t); s = E(3, .6); c.save(); cam(c, 1.0 + .04 * q, 0, 0, 0, t, hit(t, s, .35, 26)); room(c, t, 1560); k = 1 - ease((t - s + .28) / .28); door(c, 560, 1560, 560, 1080, k, t, lambda: (c.drawRect(skia.Rect.MakeWH(W, H), P("#ffb930", .55)), person(c, 600, 1500, 1.75, t, BETA, dict(), dict(la=(-14, 0), ra=(14, 10), ll=(-10, -6), rl=(12, 4)), back=True))); c.restore(); flash(c, t, s, WH, .4)
    if t > s: bubble(c, 540, 470, 860, 330, "", 10, t - s, (0, 100), YE, spiky=True); pop(c, "TIME NAHI!", 540, 520, 165, t - s, "#c01b52", -4, stroke=0)
def d1(c, t, E):
    q = u(t); c.save(); cam(c, 1.03 + .06 * q, 0, 0, 0, t); room(c, t, 1700, False); glow(c, 860, 420, 900, YE, .42); c.drawRect(skia.Rect.MakeWH(W, H), P(INK, .3)); wbust(c, 540, 960, 2.55, t, PAPA, dict(smile=lerp(-.1, .8, ease(q / .7)), open=.72, brow=-.25, look=(-.3, .3), tired=True), turn=-.15, tilt=3, light=(YE, .45, 1)); c.restore(); cap(c, "SIRF SMILE", 540, 360, 175, t - E(4, .12), YE, INK, -3)
def d2(c, t, E):
    q = u(t); s = NOW[1] + .42; sky(c, ["#5a2430", "#8a3d34", "#2a0f1e"]); [c.drawLine(-50, y, 1130, y + 24, P(INK, .35, sw=6)) for y in range(80, 1920, 130)]; glow(c, 760, 500, 900, YE, .45); c.save(); cam(c, 1.0 + .06 * q, 0, 0, -3, t, hit(t, s, .25, 14)); k = eo(q / .42); y = lerp(1900, 960, k)
    c.save(); c.translate(500, y); c.rotate(-6); R = skia.Rect.MakeLTRB(-360, -230, 360, 230); c.drawRect(R.makeOffset(16, 26), P(INK, .55, blur=10)); [c.drawRect(skia.Rect.MakeXYWH(-300 + i * 26, -290 - i * 12, 520, 260), P(["#7fc27a", "#5ea85c", "#97d08a"][i % 3])) or c.drawRect(skia.Rect.MakeXYWH(-300 + i * 26, -290 - i * 12, 520, 260), P(INK, sw=5)) for i in range(4)]; c.drawRect(R, P("#fff", shader=lin((0, -230), (0, 230), [col("#fff0d0"), col("#e8c890")]))); c.drawPath(path([(-360, -230), (0, 40), (360, -230)], False), P("#a8804a", sw=6)); c.drawRect(R, P(INK, sw=9)); text(c, "COLLEGE FEES", 0, 150, 92, "#c01b52", shadow=False); c.restore()
    hx = 860 + 560 * ease((q - .55) / .5); hand(c, hx, y + 330 + 200 * ease((q - .55) / .5), 1.25, -38, PAPA, "hold"); c.restore(); cap(c, "TABLE PAR FEES", 540, 340, 150, t - E(4, .55), YE, INK, -3)
def e1(c, t, E):
    q = u(t); c.save(); cam(c, 1.0 + .06 * q, 0, 0, 1 - q, t); room(c, t, 1650, False); glow(c, 860, 420, 900, YE, .42); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-60, 1080, 1140, 1700), 90, 90), P("#2b8f86")); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-60, 1080, 1140, 1700), 90, 90), P(INK, sw=10)); j = lambda i: 14 * abs(math.sin(t * 7 + i))
    wbust(c, 215, 960 - j(0), 1.35, t, DO1, dict(smile=.9, mouth=.6, open=.7), turn=.5, light=(YE, .3, 1), ink=7); wbust(c, 865, 950 - j(2), 1.35, t + 1, DO2, dict(smile=.9, mouth=.5, open=.8), turn=-.5, light=(YE, .3, 1), ink=7); wbust(c, 540, 1080 - j(1), 1.6, t + .4, BETA, dict(smile=.85, mouth=.4, open=.8), turn=.1, light=(YE, .3, 1), ink=7); c.restore(); cap(c, "EK RAAT...", 540, 370, 185, t - E(5, .02), YE, INK, -3)
def e2(c, t, E):
    q = u(t); sky(c, ["#ff9a4a", "#d92c7a", "#5a1a63"]); dots(c, YE, .3, 0, 1100, False); s = E(5, .72); c.save(); cam(c, 1.0 + .05 * q, 0, 0, 0, t, hit(t, s, .25, 14)); c.save(); c.translate(500, 1020); c.rotate(-7); c.scale(1.3, 1.3); R = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-215, -400, 215, 400), 54, 54); c.save(); c.translate(16, 22); c.drawRRect(R, P(INK, .5)); c.restore(); c.drawRRect(R, P(INK)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-194, -380, 194, 380), 38, 38), P(WH)); c.drawRect(skia.Rect.MakeLTRB(-194, -330, 194, -240), P(MG)); text(c, "FATAFAT FOOD", 0, -266, 46, "#ffffff", f="b", shadow=False); burger(c, 0, -90 + 10 * math.sin(t * 6), 1.45); text(c, "Rs 850", 0, 112, 64, INK, f="b", shadow=False); on = t > s; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-160, 180, 160, 290), 30, 30), P("#1fa35c" if on else MG)); text(c, "ORDERED!" if on else "ORDER", 0, 254, 56, "#ffffff", f="b", shadow=False); c.restore()
    z = ease((t - s + .4) / .4); hand(c, lerp(980, 740, z), lerp(1950, 1640, z) - (18 if on and t - s < .15 else 0), .95, -20, BETA, "point"); c.restore(); cap(c, "BURGER ORDER", 540, 350, 160, t - E(5, .5), WH, INK, -3)
def f1(c, t, E):
    q = u(t); s = NOW[1] + .3; sky(c, ["#3a1452", "#7a2a72", "#1c0830"]); [c.drawRect(skia.Rect.MakeXYWH(-40 + (j % 2) * -90 + i * 190, j * 96, 180, 86), P("#ffffff", .06)) for i in range(8) for j in range(21)]; c.save(); cam(c, 1.0 + .06 * q, 0, 0, 0, t, hit(t, s, .3, 12)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(360, 650, 720, 1130), 60, 60), P(WH)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(360, 650, 720, 1130), 60, 60), P(INK, sw=12)); on = t > s; c.drawCircle(540, 890, 110, P(YE if on else "#d8b28a")); c.drawCircle(540, 890, 110, P(INK, sw=12))
    if on: glow(c, 540, 890, 420, YE, .7); [c.drawArc(skia.Rect.MakeLTRB(540 - r, 890 - r, 540 + r, 890 + r), a, 60, False, P(YE, .9 * (1 - z), sw=16)) for z in ((t * 2.4) % 1, (t * 2.4 + .5) % 1) for r in (200 + 260 * z,) for a in (150, -30, -120)]
    z = ease(q / .3); hand(c, lerp(900, 690, z), lerp(1900, 1310, z), 1.35, -20, RIDE, "point"); c.restore(); cap(c, "TING TONG!", 540, 420, 200, t - s, YE, INK, -4)
def f2(c, t, E):
    q = u(t); k = ease(q / .55); c.save(); cam(c, 1.0 + .10 * ease(q / 1.2), 0, -20 * q, 0, t); room(c, t, 1560, False); c.drawRect(skia.Rect.MakeWH(W, H), P(INK, .25)); door(c, 540, 1560, 640, 1150, k, t, lambda: rider(c, 560, 1550, 1.85, t, RIDE, dict(open=.9), dict(la=(-12, 0), ra=(38, 86)), 0, sil="#1c0830")); c.drawPath(path([(240, 1570), (860, 1570), (1050, 1950), (60, 1950)]), P(YE, .22 * k)); c.restore(); cap(c, "DARWAZA KHULA", 540, 330, 150, q - .1, WH, INK, -2)
def f3(c, t, E):
    q = u(t); c.save(); cam(c, 1.0 + .08 * q, 0, -40, 0, t); street(c, t, 1440, 930); layer(c, 7); rider(c, 500, 1720, 2.05, t, RIDE, dict(open=.95, blink=False), dict(la=(-10, 4), ra=(52, 100)), .1, light=(YE, .35, 1)); c.restore(); bag(c, 895, 1115, .8, 3 * math.sin(t * 4)); rain(c, t, 110, wet=1500); c.restore(); cap(c, "DELIVERY BOY", 540, 330, 165, t - E(6, .66), YE, INK, -3)
def g1(c, t, E):
    q = u(t); sky(c, ["#1c0830", "#4a1660", "#14061f"]); c.save(); z = 1 + .16 * q; cam(c, z, 0, 0, 0, t); F = dict(open=.9, brow=-.55, look=(-.1 * math.sin(t * 2), .1), blink=False); wbust(c, 540, 1010, 4.7, t, RIDE, F, turn=0, light=(YE, .3, 1)); helmet(c, 540, 1010, 4.7, t, 0, 0); drops(c, t, 5, 26); c.restore(); cap(c, "WOH AANKHEIN", 540, 330, 175, t - E(7, .05), YE, INK, -3)
def g2(c, t, E):
    q = u(t); sky(c, ["#d92c7a", "#5a1a63", "#1c0830"]); k = eo(q / .22); c.save(); cam(c, 1.0 + .03 * q, 0, 0, 0, t, hit(t, E(7, .72), .35, 22))
    def top(): c.save(); c.translate(-1100 * (1 - k), 0); sky(c, ["#ffb930", "#ff7a3a", "#d92c7a"]); bust(c, 540, 640, 3.6, t, BETA, dict(open=1.3, lift=1, brow=-.3, mouth=.4, look=(0, .5), blink=False), turn=0, light=(WH, .3, 1)); c.restore()
    def bot(): c.save(); c.translate(1100 * (1 - k), 0); sky(c, ["#1c0830", "#4a1660", "#7a2a72"]); bust(c, 540, 1330, 3.6, t, RIDE, dict(open=.85, brow=-.8, look=(0, -.5), tear=cl(q / .5), blink=False), light=(YE, .35, -1)); helmet(c, 540, 1330, 3.6, t); c.restore()
    panel(c, [(-40, 380), (1120, 250), (1120, 900), (-40, 1010)], top); panel(c, [(-40, 1030), (1120, 920), (1120, 1620), (-40, 1700)], bot); c.restore(); cap(c, "PAPA!", 540, 1020, 250, t - E(7, .72), YE, "#c01b52", -6)
def h1(c, t, E):
    q = u(t); c.save(); cam(c, 1.0 + .07 * q, 0, 0, 0, t); room(c, t, 1650, False); glow(c, 860, 420, 900, YE, .42); wbust(c, 250, 860, 1.35, t, DO1, dict(open=1, lift=.4, look=(.5, 0), smile=.2), turn=.4, light=(YE, .3, 1), ink=7); wbust(c, 830, 840, 1.35, t + 1, DO2, dict(open=1, lift=.4, look=(-.5, 0), smile=.3), turn=-.4, light=(YE, .3, 1), ink=7); c.drawRect(skia.Rect.MakeWH(W, H), P(INK, .28)); wbust(c, 540, 1180, 2.1, t, BETA, dict(open=1.05, brow=-.5, lift=.6, look=(0, .2), mouth=.12, blink=False), light=(YE, .35, 1)); c.restore(); cap(c, "DOST PEECHE THAY", 540, 350, 140, t - E(8, .04), WH, INK, -3)
def h2(c, t, E):
    q = u(t); sky(c, ["#1c0830", "#6b1f6e", "#a42a6e"]); rain(c, t, 60, .3); c.save(); cam(c, 1.0 + .06 * q, 0, 0, 0, t); F = dict(open=.7, brow=-.8, look=(-.1, .75)); wbust(c, 540, 1010, 2.4, t, RIDE, F, tilt=4, light=(YE, .4, 1)); helmet(c, 540, 1010, 2.4, t, 0, 4); tr = 4 * math.sin(t * 23); bag(c, 560 + tr, 1560, 1.15, 2 * math.sin(t * 9)); hand(c, 840 + tr, 1690, 1.2, -62, RIDE, "hold"); c.restore(); bubble(c, 540, 430, 900, 290, "Sir, aapka order.", 92, t - E(8, .66), (60, 260))
def i1(c, t, E):
    q = u(t); c.save(); cam(c, 1.06 - .04 * q, 0, 0, 0, t); street(c, t, 1400, 880); s = 1.75 - .28 * q; w = math.sin(q * 6); layer(c, 7); rider(c, 520 - 24 * q, 1720 - 60 * q, s, t, RIDE, dict(), dict(head=8, torso=0, la=(-10, -4), ra=(10, 4), ll=(-5, -5 + 10 * max(0, w)), rl=(5, 5 + 10 * max(0, -w))), 0, back=True, hel=False, light=(YE, .35, 1)); c.restore(); rain(c, t, 130, wet=1450); c.restore(); cap(c, "PHIR JHOOT", 540, 340, 190, t - E(9, .12), MG, WH, -4)
def i2(c, t, E):
    q = u(t); sky(c, ["#3a1452", "#7a2a72", "#1c0830"]); dots(c, MG, .35, 1000, 1920); c.save(); cam(c, 1.0 + .07 * q, 0, 0, 0, t); wbust(c, 540, 880, 2.7, t, BETA, dict(open=.8, brow=-1, lift=.4, smile=-.7, look=(0, .8), tear=cl(q / .4)), turn=.1, tilt=3, light=("#ff9ac0", .4, 1)); c.restore(); cap(c, "TAKE BETE KO", 540, 330, 150, t - E(9, .52), WH, INK, -3); cap(c, "SHARAM NA AYE", 540, 1450, 140, t - E(9, .7), YE, INK, 2)
def j1(c, t, E):
    q = u(t); sky(c, ["#5a1a63", "#a42a6e", "#2a0d38"]); y = 1330; c.drawRect(skia.Rect.MakeLTRB(-50, y, 1130, 1920), P("#fff", shader=lin((0, y), (0, 1920), [col("#7a2a78"), col("#1b0829")]))); [c.drawLine(x - (t * 2400) % 500, y + 60 + k * 90, x + 200 - (t * 2400) % 500, y + 60 + k * 90, P(YE, .35, sw=7)) for k in range(5) for x in range(k * 70, 1900, 420)]; w = q * 11; c.save(); cam(c, 1.0, 0, 0, -3, t, 7); layer(c, 9); cloth(c, curve([(360, -260), (790, -260), (800, 500), (740, 640), (560, 670), (400, 640), (345, 500)]), BETA["top"], 4, 9, (340, 0, 800, 460)); c.restore(); layer(c, 9)
    for i, ph in ((0, w + math.pi), (1, w)):
        fx, fy = 540 + 300 * math.sin(ph), y + 150 - 260 * max(0, math.cos(ph)); hx, hy = 560, 610; kx, ky = (fx + hx) / 2 + 130, (fy + hy) / 2 - 20; h = shade("#4a5a9a", .7 + .3 * i); tube(c, [(hx, hy), (kx, ky), (fx, fy - 90)], [(105, 84), (84, 58)], h); sk = shade(BETA["skin"], .8 + .2 * i); an = -24 * max(0, math.cos(ph)); c.save(); c.translate(fx, fy - 90); c.rotate(-an); c.drawPath(curve([(-46, -20), (40, -20), (60, 40), (170, 84), (196, 112), (180, 134), (-40, 134), (-66, 90)]), P(sk)); [c.drawCircle(150 + k * 14, 108 + k * 5, 15 - k * 1.5, P(mixc(sk, "#ffffff", .15))) for k in range(4)]; c.restore()
    c.restore()
    for i, ph in ((0, w + math.pi), (1, w)):
        z = (ph / (2 * math.pi) + .5) % 1
        if z < .45: r = np.random.default_rng(i); fx = 540; [c.drawOval(skia.Rect.MakeXYWH(fx + math.cos(a) * 420 * z * 1.6 * g, y + 170 - math.sin(a) * 520 * z * g + 900 * z * z, 22 * (1 - z), 30 * (1 - z)), P("#ffe9f4", .9)) for a, g in zip(r.uniform(.2, 2.9, 20), r.uniform(.4, 1.1, 20))]
    c.restore(); rain(c, t, 90); cap(c, "NANGE PAON", 540, 340, 185, t - E(10, .03), YE, INK, -4)
def j2(c, t, E):
    q = u(t); c.save(); cam(c, 1.03 + .05 * q, 60 - 120 * q, 0, 2, t, 5); street(c, t, 1420, 980); w = math.sin(q * 13); layer(c, 7); rider(c, 900, 1660, 1.3, t, RIDE, dict(), dict(la=(-9, 0), ra=(9, 0), head=6), 0, back=True, hel=False, light=(YE, .35, 1)); person(c, 250 + 230 * q, 1730, 1.75, t, dict(BETA, shoe=BETA["skin"]), dict(open=1, brow=-.7, mouth=.85, tear=1), dict(torso=20, head=-6, la=(-52 * w, -52 * w + 60), ra=(52 * w, 52 * w + 60), ll=(48 * w, 48 * w - 40 * (w < 0) - 10), rl=(-48 * w, -48 * w - 40 * (w > 0) - 10)), turn=.55, light=(YE, .35, 1)); c.restore(); rain(c, t, 120, wet=1450); c.restore(); bubble(c, 420, 480, 640, 280, "", 10, q - .08, (60, 330), spiky=True); pop(c, "PAPAAA!", 420, 530, 140, q - .08, "#c01b52", -5, stroke=0)
def hug(c, t, x=0, y=0, s=1, dark=0):
    c.save(); c.translate(x, y); c.scale(s, s); layer(c, 9); bust(c, 640, 760, 2.0, t, RIDE, dict(open=.42, brow=-.9, smile=.5, tear=1, blink=False), turn=-.3, tilt=-9, light=(YE, .4, 1)); bust(c, 400, 900, 1.95, t, BETA, dict(), turn=0, tilt=12, back=True, light=(YE, .4, -1))
    for a, b, k, rot in (((960, 1230), (560, 1370), (250, 1250), -70), ((940, 1060), (700, 1180), (420, 1110), -84)):
        tube(c, [a, b, k], [(92, 74), (74, 56)], RIDE["top"]); c.save(); c.translate(*k); c.rotate(rot); c.drawPath(curve([(-48, 20), (-52, -50), (-40, -96), (40, -96), (52, -50), (48, 20)]), P(PAPA["skin"])); [c.drawPath(path([(-34 + j * 22, -86), (-36 + j * 23, -150 + 9 * abs(j - 1.4))], False), P(shade(PAPA["skin"], .66), sw=29)) or c.drawPath(path([(-34 + j * 22, -86), (-36 + j * 23, -150 + 9 * abs(j - 1.4))], False), P(PAPA["skin"], sw=22)) for j in range(4)]; c.restore()
    c.restore(); c.restore()
def j3(c, t, E):
    q = u(t); s = NOW[1] + .12; sky(c, ["#5a1a63", "#d92c7a", "#ff9a4a"]); rays(c, 540, 900, YE, .25, 18, t * 16); c.save(); cam(c, 1.1 + .06 * q, 0, 40, 0, t, hit(t, s, .3, 20)); hug(c, t, 0, 30); c.restore(); rain(c, t * .5, 60, .3); flash(c, t, s, WH, .5); cap(c, "SAB KE SAAMNE", 540, 330, 155, t - E(10, .32), WH, INK, -3)
def j4(c, t, E):
    q = u(t); s = E(10, .72); sky(c, ["#ffb930", "#ff7a3a", "#d92c7a"]); rays(c, 540, 1100, WH, .28, 20, t * 30); dots(c, MG, .4, 1200, 1920); c.save(); cam(c, 1.0 + .07 * q, 0, 0, 0, t, hit(t, s, .35, 24)); wbust(c, 760, 1080, 1.75, t, dict(RIDE), dict(open=.6, smile=.7, brow=-.7, tear=1, mouth=.2), turn=-.25, tilt=4, light=(WH, .3, 1)); wbust(c, 340, 1100, 1.8, t, BETA, dict(open=.85, brow=-.2, smile=.6, mouth=.4 + .5 * abs(math.sin(t * 10)), tear=.8, lift=.4), turn=.12, tilt=-3, light=(WH, .3, -1)); c.restore(); cap(c, "YEH MERE", 540, 330, 170, t - E(10, .62), WH, INK, -3); cap(c, "PAPA HAIN!", 540, 560, 215, t - s, "#c01b52", WH, -3)
LIES = [(300, 640, "Office|meeting thi", 0), (770, 850, "Mujhe|bhook nahi", .24), (320, 1080, "Joote abhi|theek hain", .48), (760, 1290, "Main thaka|nahi hoon", .72)]
def k1(c, t, E):
    q = u(t); sky(c, ["#3a1452", "#8a2a7a", "#1c0830"]); dots(c, MG, .4, 700, 1920); c.save(); cam(c, 1.0 + .05 * q, 0, 0, 0, t); m = NOW[1]; c.saveLayerAlpha(None, 100); bust(c, 540, 960, 2.9, t, PAPA, dict(smile=.4, open=.7), light=(YE, .3, 1)); c.restore()
    for i, (x, y, s, d) in enumerate(LIES): bubble(c, x + 6 * math.sin(t * 3 + i), y + 8 * math.sin(t * 2.4 + i * 2), 480, 250, s, 60, q - d * .8, (110 * (1 if x < 500 else -1), 200), YE if i % 2 else "#ffffff")
    c.restore(); cap(c, "KUCH JHOOT", 540, 360, 185, t - E(11, .08), MG, WH, -3)
def heart_(c, x, y, s, h, a=1):
    p = skia.Path(); p.moveTo(x, y + 80 * s); p.cubicTo(x - 160 * s, y - 20 * s, x - 90 * s, y - 130 * s, x, y - 50 * s); p.cubicTo(x + 90 * s, y - 130 * s, x + 160 * s, y - 20 * s, x, y + 80 * s); c.drawPath(p, P(h, a)); c.drawPath(p, P(INK, a, sw=8 * min(1.2, s)))
def k2(c, t, E):
    q = u(t); s = E(11, .72); sky(c, ["#ffb930", "#ff7a6a", "#d92c7a"]); rays(c, 540, 1050, WH, .25, 18, t * 18); c.save(); cam(c, 1.0 + .05 * q, 0, 0, 0, t, hit(t, s, .3, 18)); k = back(q / .4); heart_(c, 540, 1010, 4.4 * k * (1 + .04 * math.sin(t * 9)), "#e2205f")
    for i in range(9): z = (t * .5 + i / 9) % 1; heart_(c, 100 + (i * 397) % 900, 1750 - 1300 * z, .3 + .15 * (i % 3), WH if i % 2 else YE, 1 - z)
    wbust(c, 700, 1130, 1.55, t, PAPA, dict(smile=.7, open=.7, brow=-.1), turn=-.2, tilt=-3, light=(WH, .3, 1)); G = dict(BETA, top="#2a1a52"); wbust(c, 370, 1150, 1.55, t, G, dict(smile=.9, open=.8), turn=.2, tilt=3, light=(WH, .3, -1)); c.save(); c.translate(370, 1000 + 2.5 * math.sin(t * 2.1)); c.rotate(3); c.drawPath(path([(-110, -10), (110, -10), (100, 34), (-100, 34)]), P("#2a1a52")); g = path([(0, -86), (190, -20), (0, 46), (-190, -20)]); c.drawPath(g, P("#3b2670")); c.drawPath(g, P(INK, sw=8)); c.drawLine(0, -20, 140, 10, P(YE, sw=7)); c.drawLine(140, 10, 140 + 8 * math.sin(t * 5), 90, P(YE, sw=9)); c.restore()
    c.restore(); cap(c, "WOH PYAR HAI", 540, 380, 185, t - s, WH, "#c01b52", -3)
def l0(c, t, E):
    q = u(t); sky(c, ["#2a7ac0", "#7a5ad0", "#d92c7a"]); rays(c, 540, 1000, WH, .18, 18, t * 16); dots(c, YE, .3, 1100, 1920); 
    for i in range(6): a = i * 1.05 + t * .8; text(c, "?", 540 + 430 * math.cos(a), 900 + 520 * math.sin(a), 150 + 20 * math.sin(t * 5 + i), YE if i % 2 else WH, .9, stroke=16, sh=INK, rot=14 * math.sin(t * 4 + i))
    c.save(); cam(c, 1.0 + .05 * q, 0, 0, 0, t); wbust(c, 540, 960, 2.4, t, PAPA, dict(smile=.45, open=.85, look=(.6 * math.sin(t * 3), 0), lift=.5 + .4 * math.sin(t * 4), brow=-.1), turn=.1 * math.sin(t * 3), tilt=2 * math.sin(t * 3), light=(YE, .3, 1)); z = back(q / .35); hand(c, 610, lerp(2100, 1390, z), 1.15, -7, PAPA, "point"); c.restore()
    cap(c, "KAUN SA JHOOT?", 540, 360, 165, t - E(12, .05), YE, INK, -3)
def l1(c, t, E):
    q = u(t); cm, sb = E(12, .36), E(12, .86); sky(c, ["#7a2a8a", "#ff6a7a", "#ffc24a"], [0, .45, .8]); glow(c, 760, 1050, 700, "#fff0b0", .8); c.drawCircle(760, 1080, 120, P("#fff2c0")); c.save(); cam(c, 1 + .012 * q, 0, 0, 0, t); r = np.random.default_rng(2)
    for i in range(16): w = 150 + r.uniform(0, 80); x = (i * 190 - t * 130) % 3040 - 400; h = r.uniform(120, 420); c.drawRect(skia.Rect.MakeLTRB(x, 1300 - h, x + w, 1300), P("#8a2f78")); [c.drawRect(skia.Rect.MakeXYWH(x + 22 + a * 50, 1320 - h + b * 80, 24, 36), P(YE, .5)) for a in range(int(w // 52)) for b in range(int(h // 90))]
    c.drawRect(skia.Rect.MakeLTRB(-60, 1300, 1140, 2000), P("#fff", shader=lin((0, 1300), (0, 1920), [col("#5a2468"), col("#2a0d38")]))); [c.drawRect(skia.Rect.MakeXYWH((i * 300 - t * 900) % 1500 - 260, 1500, 170, 16), P(YE, .9)) for i in range(5)]
    b = 5 * math.sin(t * 13); bx, by = 540, 1400 + b; layer(c, 6); rider(c, bx - 135, by - 200, 1.0, t, BETA, dict(smile=.95, open=.8, mouth=.3), dict(torso=4, ll=(66, 10), rl=(70, 14), la=(60, 100), ra=(62, 104)), .5, sit=True, light=(YE, .35, 1)); c.restore(); bike(c, bx + 20, by, 1.35, t, box=False); layer(c, 6); rider(c, bx + 10, by - 196, 1.05, t, RIDE, dict(open=.8), dict(torso=8, ll=(74, 8), rl=(78, 12), la=(30, 76), ra=(34, 80)), .5, sit=True, light=(YE, .35, 1)); c.restore(); c.restore()
    if t > cm + .15:
        z = t - cm - .15; s = "Mujhe bhook nahi hai..."[:int(cl((z - .3) / 1.3) * 23)]; bubble(c, 540, 400, 940, 250, "", 10, z, (-300, 210)); c.drawCircle(180, 395, 56, P(MG)); c.drawCircle(180, 380, 21, P(WH)); c.drawOval(skia.Rect.MakeXYWH(145, 408, 70, 38), P(WH)); text(c, "Tumhara comment", 262, 380, 40, "#8a7a90", f="s", align=0, shadow=False); text(c, s, 262, 440, 54, INK, f="b", align=0, shadow=False)
    if t > sb - .65: z = t - sb + .65; tp = z - .75; dn = tp > 0; cap(c, "SUBSCRIBED" if dn else "SUBSCRIBE", 500, 745, 130 - 8 * math.exp(-(tp / .09) ** 2), z, "#6b7080" if dn else "#e62117", "#ffffff", -2); hand(c, lerp(1010, 790, ease(z / .7)), lerp(1400, 955, ease(z / .7)) - (14 if dn and tp < .15 else 0), .8, -18, BETA, "point")
SCENES = [(1, a1), (1, a2, .5), (2, b1), (2, b2, .36), (2, b3, .66), (3, c1), (3, c2, .5), (4, d1), (4, d2, .4), (5, e1), (5, e2, .45), (6, f1), (6, f2, .2), (6, f3, .52), (7, g1), (7, g2, .45), (8, h1), (8, h2, .38), (9, i1), (9, i2, .45), (10, j1), (10, j2, .22), (10, j3, .46), (10, j4, .64), (11, k1), (11, k2, .55), (12, l0), (12, l1, .3)]
