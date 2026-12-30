"""Short 002 'Saal badal gaya': deep teal + copper + cream, lamp light, midnight clock, one diary."""
import math
import numpy as np, skia
from people import *
YASH = dict(skin="#c08355", hair="#1b1518", beard=.45, age=.3, top="#7d3f2a", style="kurta", hstyle="side", moustache=True, legs="#efe6d2")
AMMI = dict(skin="#cf9a6e", hair="#c4bdb4", age=.9, top="#c9863a", shawl="#e3a95c", style="dupatta", hstyle="cover", female=True, brow_c="#8a7f74", glasses=True, legs="#c9863a")
CU, CR, TL = "#d98945", "#f4e6c8", "#0d3338"
def u(t): return t - NOW[1]                       # seconds since this shot started
def cam(c, z=1, x=0, y=0, r=0, t=0, sh=0): c.translate(540 + sh * math.sin(t * 61), 960 + sh * math.cos(t * 47)); c.rotate(r); c.scale(z, z); c.translate(-540 + x, -960 + y)
def hit(t, e, d=.3, k=18): return k * (1 - (t - e) / d) ** 2 if 0 <= t - e < d else 0
def flash(c, t, e, h="#fff1d0", a=.5, d=.2):
    if 0 <= t - e < d: c.drawRect(skia.Rect.MakeWH(W, H), P(h, a * (1 - (t - e) / d)))
def motes(c, t, h="#ffd9a0", n=30, a=.45):
    r = np.random.default_rng(3)
    for i in range(n): x, y, s, p = r.uniform(0, W), r.uniform(0, H), r.uniform(1.5, 4.5), r.uniform(0, 6); c.drawCircle((x + 30 * math.sin(t * .6 + p)) % W, (y - t * 16 * s / 3) % H, s, P(h, a * (.4 + .6 * math.sin(t * 1.4 + p) ** 2), blur=1.2))
def fire(c, t, seed=1, n=6, y0=300, y1=820, k=1):
    for i in range(n):
        T0 = i * .37 + seed * .11; q = (t - T0) % (n * .37); r = np.random.default_rng(seed * 100 + i); x, y = r.uniform(120, 960), r.uniform(y0, y1); h = [CU, "#ffd98a", "#7fe0d2", "#ff8a6a"][i % 4]
        if q < .25: c.drawLine(x, y + 500 * (1 - q / .25), x, y + 560 * (1 - q / .25), P("#ffe9b8", .7 * k, sw=4)); continue
        q -= .25; R = 210 * eo(q / .8) * r.uniform(.7, 1.2); a = max(0, 1 - q / 1.3) * k
        if a > 0:
            glow(c, x, y, R * 1.6, h, .28 * a)
            for j in range(20): an = j * .314; dx, dy = math.cos(an), math.sin(an); g = 70 * q * q; c.drawLine(x + dx * R * .72, y + dy * R * .72 + g, x + dx * R, y + dy * R + g, P(h, a, sw=5)); c.drawCircle(x + dx * R, y + dy * R + g, 5, P("#fff6dc", a))
def skyline(c, t, y=1300, h="#082428"):
    r = np.random.default_rng(12); x = -200
    while x < 1300:
        w, hh = r.uniform(80, 150), r.uniform(120, 430); c.drawRect(skia.Rect.MakeLTRB(x, y - hh, x + w, 2400), P(h))
        for a in range(int(w // 30)):
            for b in range(int(hh // 46)):
                if r.random() < .45: c.drawRect(skia.Rect.MakeXYWH(x + 10 + a * 30, y - hh + 16 + b * 46, 13, 20), P("#ffc777", .45 + .4 * math.sin(t * 2 + a + b * 2) ** 2))
        x += w + 6
    for q in (180, 860): c.drawRect(skia.Rect.MakeXYWH(q, y - 640, 44, 700), P(h)); c.drawPath(curve([(q - 16, y - 640), (q + 22, y - 730), (q + 60, y - 640)]), P(h)); c.drawLine(q + 22, y - 720, q + 22, y - 770, P(h, sw=6))
    c.drawPath(curve([(330, y - 260), (400, y - 440), (530, y - 520), (660, y - 440), (730, y - 260), (730, y), (330, y)]), P(h))
def clock(c, x, y, R, hh, mm, t, ring=0):
    glow(c, x, y, R * 1.9, "#ffb866", .4 + .4 * ring); c.drawCircle(x + 14, y + 22, R, P("#000000", .5, blur=26)); c.drawCircle(x, y, R, P("#fff", shader=lin((x - R, y - R), (x + R, y + R), [col("#ffcf8f"), col("#9a5426"), col("#f0b06a")]))); c.drawCircle(x, y, R * .88, P("#fff", shader=rad((x - R * .2, y - R * .3), R * 1.3, [col("#fffaf0"), col("#e2cfa4")])))
    for i in range(60): a = i * math.pi / 30; k = i % 5 == 0; c.drawLine(x + R * (.72 if k else .8) * math.sin(a), y - R * (.72 if k else .8) * math.cos(a), x + R * .84 * math.sin(a), y - R * .84 * math.cos(a), P("#123338", sw=R * (.035 if k else .012)))
    text(c, "12", x, y - R * .47, R * .24, "#123338", shadow=False)
    for a, l, w in ((hh, .46, .055), (mm, .68, .036)): a = math.radians(a); c.drawLine(x - R * .1 * math.sin(a), y + R * .1 * math.cos(a), x + R * l * math.sin(a), y - R * l * math.cos(a), P("#123338", sw=R * w))
    a = t * 6.28 * .5; c.drawLine(x, y, x + R * .74 * math.sin(a), y - R * .74 * math.cos(a), P("#d2452c", sw=R * .015)); c.drawCircle(x, y, R * .055, P(CU))
LIST = ["GYM JANA HAI", "PAISE BACHANA", "AMMI KO ROZ CALL"]
def page(c, cx, cy, w, year, n=3.0, rot=0, sc=1, a=1, cross=0, old=0):
    """Diary page: list written up to n items (fraction = being written now). Returns pen point (page units) for the current item."""
    h = w * 1.34; k = w / 100; c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(sc, sc)
    if a < 1: c.saveLayerAlpha(None, int(255 * a))
    R = skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2); c.drawRect(R.makeOffset(w * .03, w * .05), P("#000000", .5, blur=w * .05)); c.drawRRect(skia.RRect.MakeRectXY(R, 2 * k, 2 * k), P("#fff", shader=lin((-w / 2, -h / 2), (w / 2, h / 2), [col(mixc("#fff8e6", "#d9b98a", old * .5)), col(mixc("#ecdcb8", "#b98f5a", old * .5))]))); c.drawRect(skia.Rect.MakeLTRB(-w / 2, -h / 2, -w / 2 + 9 * k, h / 2), P("#000000", .13, blur=4 * k))
    for i in range(9): y = -h / 2 + (40 + i * 10.6) * k; c.drawLine(-w / 2 + 8 * k, y, w / 2 - 6 * k, y, P("#4f8a8a", .32, sw=.4 * k))
    c.drawLine(-w / 2 + 14 * k, -h / 2, -w / 2 + 14 * k, h / 2, P("#d2452c", .45, sw=.5 * k)); text(c, "31 DECEMBER", -w / 2 + 19 * k, -h / 2 + 15 * k, 8 * k, "#8a4a26", f="b", align=0, shadow=False); text(c, str(year), -w / 2 + 19 * k, -h / 2 + 31 * k, 17 * k, "#123338", align=0, shadow=False); pen = (0, 0)
    for i, s in enumerate(LIST):
        y = -h / 2 + (50 + i * 21.2) * k; q = cl(n - i); 
        if n - i > -.001: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2 + 19 * k, y - 7 * k, 8 * k, 8 * k), 1.4 * k, 1.4 * k), P("#8a4a26", sw=.9 * k))
        fo = skia.Font(tf("b"), 6.5 * k); full = fo.measureText(s)
        if q > 0: c.save(); c.clipRect(skia.Rect.MakeXYWH(-w / 2 + 30 * k, y - 10 * k, full * q, 16 * k)); c.drawTextBlob(skia.TextBlob.MakeFromString(s, fo), -w / 2 + 30 * k, y, P("#17383c")); c.restore()
        if 0 < q < 1 or (q == 0 and n - i > -.001): pen = (-w / 2 + 30 * k + full * q, y)
        if cross > i: z = cl(cross - i); c.drawLine(-w / 2 + 29 * k, y - 2 * k, -w / 2 + 29 * k + (full + 2 * k) * z, y - 3 * k, P("#d2452c", sw=1.4 * k))
    if a < 1: c.restore()
    c.restore(); return pen
def pen(c, x, y, s=1, rot=32):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); c.drawPath(path([(0, 0), (-13, -44), (13, -44)]), P("#e9c98a")); c.drawLine(0, -4, 0, -34, P("#6b4a1e", sw=2)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-17, -330, 17, -44), 12, 12), P("#fff", shader=lin((-17, 0), (17, 0), [col("#0b2225"), col("#2b6b6e"), col("#0d2a2d")]))); c.drawRect(skia.Rect.MakeLTRB(-18, -74, 18, -58), P(CU)); c.restore()
def writing(c, x, y, t, s=1, L=None): pen(c, x, y, s); hand(c, x + 118 * s + 6 * math.sin(t * 21), y - 10 * s + 5 * math.sin(t * 27) + 150 * s, s * .95, -52, L or YASH, "hold")
def wood(c, t): sky(c, ["#3a2015", "#5a3320", "#24130c"]); [c.drawLine(-50, y + 14 * math.sin(y), 1130, y + 30 * math.sin(y * 2), P("#1a0c07", .35, sw=5, blur=2)) for y in range(60, 1920, 92)]; glow(c, 250, 250, 1100, "#ffb35e", .5)
def room(c, t, warm=1):
    sky(c, ["#0c3a3e", "#14535a", "#0a2a2f"]); c.drawRect(skia.Rect.MakeLTRB(-400, 1460, 1500, 2600), P("#fff", shader=lin((0, 1460), (0, 1920), [col("#4a2a1b"), col("#160b08")])))
    c.drawRect(skia.Rect.MakeXYWH(560, 300, 400, 560), P("#fff", shader=lin((0, 300), (0, 860), [col("#06171c"), col("#17464d")]))); c.save(); c.clipRect(skia.Rect.MakeXYWH(560, 300, 400, 560)); fire(c, t, 5, 5, 380, 650, .8); c.restore()
    for x in (560, 760, 960): c.drawLine(x, 300, x, 860, P("#2b1710", sw=17))
    for y in (300, 860): c.drawLine(560, y, 960, y, P("#2b1710", sw=17))
    for s, x in ((1, 500), (-1, 1020)):
        q = [(x - 60, 250), (x + 60, 250)] + [(x + 60 + s * 26 * math.sin(k * .5) + 5 * math.sin(t * 1.3 + k * .4), 250 + k * 74) for k in range(1, 11)] + [(x - 60 + 5 * math.sin(t * 1.3 + 4), 990)]; g = path(q); c.drawPath(g, P("#fff", shader=lin((x - 80, 0), (x + 90, 0), [col("#6b3319"), col("#c8703f"), col("#8f4825")]))); [c.drawLine(x - 42 + k * 24, 262, x - 42 + k * 24 + 6 * math.sin(t * 1.3 + k), 975, P("#3d1a0b", .5, sw=8, blur=4)) for k in range(5)]
    c.drawRect(skia.Rect.MakeLTRB(400, 236, 1130, 254), P("#d98945"))
    if warm: glow(c, 200, 900, 820, "#ffb35e", .55)
def lamp(c, x, y): c.drawLine(x, y, x, y + 210, P("#2b1710", sw=12)); c.drawOval(skia.Rect.MakeXYWH(x - 60, y + 200, 120, 26), P("#2b1710")); glow(c, x, y - 10, 330, "#ffd08a", .85); c.drawPath(path([(x - 95, y + 30), (x + 95, y + 30), (x + 48, y - 95), (x - 48, y - 95)]), P("#fff", shader=lin((0, y - 95), (0, y + 30), [col("#e8a052"), col("#ffe6b4")])))
def phone(c, x, y, s, rot=0, scr=None, sh=0, t=0):
    c.save(); c.translate(x + sh * math.sin(t * 70), y); c.rotate(rot + sh * .25 * math.sin(t * 63)); c.scale(s, s); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-190, -385, 210, 415), 56, 56), P("#000000", .5, blur=26)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-200, -400, 200, 400), 54, 54), P("#fff", shader=lin((-200, 0), (200, 0), [col("#3b3f45"), col("#0b0d10"), col("#5a6068")]))); R = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-184, -384, 184, 384), 42, 42); c.drawRRect(R, P("#07181b")); c.save(); c.clipRRect(R, True)
    if scr: scr(c)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-46, -372, 46, -350), 11, 11), P("#000000")); c.drawPath(path([(60, -400), (190, -400), (-60, 400), (-190, 400)]), P("#ffffff", .045)); c.restore(); c.restore()
def icon(c, x, y, r, h, down=False, k=1): c.save(); c.translate(x, y); c.scale(k, k); c.drawCircle(0, 0, r, P(h)); c.rotate(135 if down else 0); q = skia.Path(); q.moveTo(-r * .38, -r * .42); q.quadTo(-r * .42, r * .42, r * .42, r * .38); c.drawPath(q, P("#ffffff", sw=r * .2)); [c.drawLine(a, b, a + r * .14, b + r * .12 * z, P("#ffffff", sw=r * .3)) for a, b, z in ((-r * .42, -r * .42, 1), (r * .32, r * .36, 0))]; c.restore()
def callscr(t, state, cnt=0):
    def f(c):
        c.drawRect(skia.Rect.MakeLTRB(-200, -400, 200, 400), P("#fff", shader=lin((0, -400), (0, 400), [col("#1d6468" if state != "dead" else "#23282c"), col("#06191c")]))); [c.drawCircle(0, -120, 92 + 70 * ((t * .8 + i / 3) % 1), P("#8ff0e0", .4 * (1 - (t * .8 + i / 3) % 1), sw=5)) for i in range(3)] if state == "ring" else 0
        c.save(); p = skia.Path(); p.addCircle(0, -120, 92); c.clipPath(p, skia.ClipOp.kIntersect, True); c.drawRect(skia.Rect.MakeLTRB(-100, -220, 100, -20), P("#e9b66c" if state != "dead" else "#767a7c")); bust(c, 0, -122, .62, t, AMMI, dict(smile=.7), dark=.55 if state == "dead" else 0); c.restore()
        text(c, "AMMI", 0, 60, 78, CR, shadow=False); text(c, {"ring": "calling...", "dead": "Number not in service", "ok": "Roz call"}[state], 0, 112, 32, "#ff8a72" if state == "dead" else "#bfe9e2", f="s", shadow=False); icon(c, 0, 270, 58, "#c9382c" if state != "ok" else "#2fae62", state != "ok")
    return f
# ---------------- shots ----------------
def a1(c, t, E):
    sky(c, ["#062024", "#0f4147", "#2a6a66"]); q = u(t); c.save(); cam(c, 1.0 + .10 * q, 0, 0, -2 + 1.2 * q, t, hit(t, E(1, .45), .3, 16)); fire(c, t + 1.1, 2, 7, 200, 700); skyline(c, t, 1830); k = ease((t + .1) / (E(1, .45))); clock(c, 540, 1010, 420, lerp(357, 360, k), lerp(336, 360, k), t, k); c.restore(); flash(c, t, E(1, .45)); pop(c, "SAAL BADAL", 540, 300, 165, t + .3, CR, -3); pop(c, "RAHA HAI", 540, 465, 145, t + .1, "#ffb35e", -3)
def a2(c, t, E):
    q = u(t); sky(c, ["#0a2f34", "#17575c", "#071d20"]); glow(c, 540, 900, 1000, "#ffb35e", .35); c.save(); cam(c, 1 + .16 * q, 0, 40 * q, 0, t); c.saveLayerAlpha(None, 110); fire(c, t, 3, 6, 200, 900); c.restore(); bust(c, 540, 960, 2.75, t, YASH, dict(brow=.55, open=1.05, look=(0, 0), mouth=0), turn=.18, light=("#ffb35e", .42, 1)); c.restore(); pop(c, "TUM", 540, 365, 240, t - E(1, .62), CR, -3); pop(c, "BADLOGE?", 540, 1490, 225, t - E(1, .8), "#ffb35e", 2)
def b1(c, t, E):
    q = u(t); c.save(); cam(c, 1.02 + .07 * q, -30 * q, 0, 0, t); room(c, t); lamp(c, 190, 960); w = 8 * math.sin(t * 15); person(c, 430, 1240, 1.62, t, YASH, dict(open=.75, look=(.5, .9)), dict(torso=13, head=12, ll=(84, 2), rl=(80, 0), la=(30, 86), ra=(36 + w * .4, 84 + w)), turn=.6, light=("#ffc070", .3, -1), sit=True)
    c.drawRect(skia.Rect.MakeLTRB(80, 1190, 1100, 1232), P("#7a4526")); c.drawRect(skia.Rect.MakeLTRB(80, 1226, 1100, 1240), P("#331a0e")); c.drawRect(skia.Rect.MakeLTRB(110, 1240, 150, 1720), P("#40220f")); c.drawPath(path([(560, 1190), (800, 1190), (850, 1160), (600, 1156)]), P(CR)); c.restore(); motes(c, t); pop(c, "HAR 31 DECEMBER", 540, 250, 130, t - E(2, .25), CR, -2)
def b2(c, t, E):
    q = u(t); wood(c, t); n = 3 * cl(q / max(.6, NOW[2] - NOW[1] - .1)); c.save(); cam(c, 1.08 + .05 * q, 0, -20 * q, -3, t); px, py = page(c, 520, 960, 800, 2022, n, 0); pw = 520 + px, 960 + py; writing(c, *pw, t, .95); c.restore(); motes(c, t)
def c1(c, t, E):
    q = u(t); sky(c, ["#5a2415", "#a8502a", "#2a100a"]); [(c.save(), c.translate(540, 1000), c.rotate(i * 30 + t * 40), c.drawPath(path([(0, 0), (-90, -1500), (90, -1500)]), P("#ffb35e", .10)), c.restore()) for i in range(12)]; v = abs(math.sin(q * 6.5)); y = 1050 - 260 * v; c.save(); cam(c, 1, 0, 0, 0, t, 8 * (v < .1))
    person(c, 540, 1760, 1.9, t, dict(YASH, style="shirt", top="#1d6468", legs="#1b2b2e"), dict(brow=.8, mouth=.5, open=.8), dict(la=(-(112 + 30 * v), -178), ra=(112 + 30 * v, 178), ll=(-16, -8), rl=(16, 8)), turn=.0); yy = 1760 + 1.9 * (-376 + 88 * math.cos(math.radians(112 + 30 * v)) - 100); c.drawLine(120, yy, 960, yy, P("#d8dee0", sw=20)); [c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, yy - h, w, 2 * h), 12, 12), P("#fff", shader=lin((0, yy - h), (0, yy + h), [col("#4a5458"), col("#14191b")]))) for x, w, h in ((170, 46, 125), (118, 40, 92), (910, 46, 125), (962, 40, 92))]; c.restore(); pop(c, "GYM", 540, 380, 250, t - E(3, .05), CR, -4)
def c2(c, t, E):
    q = u(t); sky(c, ["#0f4a48", "#1f7a6c", "#08282a"]); c.save(); cam(c, 1 + .08 * q, 0, 0, 0, t); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(270, 760, 810, 1560), 90, 90), P("#dff5ee", .20)); fl = cl(q / 1.0); r = np.random.default_rng(5)
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(290, 760, 790, 1540), 74, 74), True)
    for i in range(int(12 + 90 * fl)): row = i // 9; c.drawOval(skia.Rect.MakeXYWH(286 + (i % 9) * 56 + r.uniform(-8, 8), 1490 - row * 40 + r.uniform(-6, 6), 74, 34), P("#8f5a1e")); 
    r = np.random.default_rng(5)
    for i in range(int(12 + 90 * fl)): row = i // 9; c.drawOval(skia.Rect.MakeXYWH(286 + (i % 9) * 56 + r.uniform(-8, 8), 1482 - row * 40 + r.uniform(-6, 6), 74, 32), P(["#ffcf6a", "#eeb04a"][i % 2]))
    c.restore(); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(270, 760, 810, 1560), 90, 90), P("#e9fff8", .7, sw=9)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(330, 700, 750, 780), 22, 22), P("#e9fff8", .5, sw=9)); c.drawLine(330, 860, 330, 1400, P("#ffffff", .5, sw=16, blur=4))
    for i in range(7): z = (q * 1.9 + i / 7) % 1; c.save(); c.translate(540 + 90 * math.sin(i * 9), 250 + 900 * z * z); c.scale(abs(math.cos(t * 9 + i)) + .12, 1); c.drawCircle(0, 0, 44, P("#ffd778")); c.drawCircle(0, 0, 32, P("#c98a2e", sw=5)); c.restore()
    c.restore(); pop(c, "PAISE", 540, 370, 240, t - E(3, .3), CR, 3)
def c3(c, t, E):
    q = u(t); sky(c, ["#e8a35a", "#c96a3a", "#5a2415"]); glow(c, 540, 700, 1000, "#ffe2a8", .6); c.save(); cam(c, 1.04 + .09 * q, 0, 0, 0, t); bust(c, 540, 830, 2.45, t, AMMI, dict(smile=.95, open=.8, lift=.4, mouth=.3 * abs(math.sin(t * 8))), turn=.25 + .1 * math.sin(t * 1.6), tilt=3 * math.sin(t * 1.8), light=("#fff0c0", .35, 1)); c.restore(); phone(c, 880, 1130, .56, 12 + 2 * math.sin(t * 5), callscr(t, "ok"), 0, t); motes(c, t, "#fff0c8", 40, .7); pop(c, "AMMI KO CALL", 540, 1500, 165, t - E(3, .68), CR, -2)
def flip(c, x, y, w, k, year):
    s = math.cos(k * math.pi)
    if s > 0: c.save(); c.translate(x - w / 2, 0); c.scale(max(.02, s), 1); page(c, w / 2, y, w, year); c.restore()
    else: c.save(); c.translate(x - w / 2, 0); c.scale(max(.02, -s), 1); c.drawRect(skia.Rect.MakeXYWH(-w, y - w * .67, w, w * 1.34), P("#e3cfa2")); c.restore()
def d1(c, t, E):
    q = u(t); wood(c, t); c.save(); cam(c, 1.02 + .05 * q, 0, 0, 2 - 2 * q, t); d = NOW[2] - NOW[1]; p = q / d * 3.0; i = min(2, int(p)); k = ease((p - i - .45) / .5); page(c, 640, 960, 760, 2023 + i + 1); flip(c, 640, 960, 760, k if i < 2 else 0, 2023 + i); c.restore(); pop(c, "PHIR WAHI", 540, 330, 185, (p - i) * d / 3 if p >= .2 else -1, "#ffb35e", -3); motes(c, t)
def d2(c, t, E):
    q = u(t); sky(c, ["#0a2f34", "#17575c", "#071d20"]); c.save(); cam(c, 1 + .1 * q, 0, 0, 0, t); i = int(q / .3); [bust(c, 540 + (j - 2) * 210, 1050 - abs(j - 2) * 30, 1.25, t + j, dict(YASH, top=["#7d3f2a", "#2f6f73", "#5b4a7a", "#8a6a2a", "#3f5a35"][j], beard=.2 + .13 * j, age=.05 + .1 * j), dict(smile=.5 - .18 * j, open=1 - .07 * j), turn=.2 * (2 - j), light=("#ffb35e", .35, 1), dark=0 if j <= i else .75) for j in (0, 4, 1, 3, 2)]; c.restore(); pop(c, "HAR SAAL", 540, 370, 215, q, CR, -3); pop(c, "WAHI WAADA", 540, 1490, 185, q - .3, "#ffb35e", 2)
FAN = [(255, 1010, -13), (395, 945, -7), (540, 915, 0), (685, 945, 7), (825, 1010, 13)]
def e1(c, t, E):
    q = u(t); wood(c, t); ts = [E(5, 0) + .09 * j for j in range(5)]; c.save(); cam(c, 1.0 + .04 * q, 0, 0, 0, t, max(hit(t, z, .14, 9) for z in ts))
    for j, z in enumerate(ts):
        if t > z - .1: k = eo((t - z + .1) / .16); x, y, r = FAN[j]; page(c, x, lerp(2200, y, k), 420, 2022 + j, rot=r * k, old=.8 - j * .2)
    c.restore(); pop(c, "5 SAAL", 540, 390, 240, t - E(5, .02), CR, -3); pop(c, "5 PAGES", 540, 1490, 205, t - E(5, .22), "#ffb35e", 2)
def e2(c, t, E):
    q = u(t); wood(c, t); c.drawRect(skia.Rect.MakeWH(W, H), P("#1a0b06", .45)); c.save(); cam(c, 1.0 + .06 * q, 0, 0, 0, t, hit(t, E(5, .8), .35, 20)); k = ease((t - E(5, .74)) / .22)
    for j in range(5): x, y, r = FAN[j]; page(c, lerp(x, 540, k), lerp(y, 960, k), lerp(420, 800, k), 2022 + j, rot=r * (1 - k), old=.5)
    if k > .9: [c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(290, 960 - 536 + (39 + i * 21.2) * 8, 580, 118), 30, 30), P("#ff4a2e", cl((t - E(5, .8) - i * .1) / .1), sw=11)) for i in range(3)]
    c.restore(); flash(c, t, E(5, .8), "#ff7a4a", .4); pop(c, "SAME", 300, 330, 210, t - E(5, .8), CR, -4); pop(c, "LIST", 760, 330, 210, t - E(5, .88), "#ff6a45", 4)
def f1(c, t, E):
    q = u(t); sky(c, ["#0d3f44", "#2a7a74", "#08262a"]); r = np.random.default_rng(6); c.save(); cam(c, 1.0 + .07 * q, 0, 0, 0, t, 5)
    for i in range(26): z = (q * r.uniform(.7, 1.3) + r.uniform(0, 1)) % 1; x, y = r.uniform(-80, 1160), lerp(2050, -200, z); c.save(); c.translate(x + 80 * math.sin(z * 9 + i), y); c.rotate(z * 500 + i * 40); c.scale(1, .4 + .6 * abs(math.cos(z * 11 + i))); c.drawRect(skia.Rect.MakeXYWH(-62, -76, 124, 152), P(CR)); c.drawRect(skia.Rect.MakeXYWH(-62, -76, 124, 36), P("#c94a2c")); text(c, str(1 + i % 31), 0, 52, 84, "#123338", shadow=False); c.restore()
    y = min(2027, 2022 + int(q / .16)); s = 1 + .12 * (1 - cl((q % .16) / .12)) * (y < 2027); c.save(); c.translate(540, 1000); c.scale(s, s); c.rotate(-3); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-360, -330, 390, 350), 34, 34), P("#000000", .5, blur=30)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-370, -340, 370, 340), 34, 34), P("#fff6e0")); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-370, -340, 370, -160), 34, 34), P("#c94a2c")); [c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(a - 14, -390, 28, 100), 14, 14), P("#d8dee0")) for a in (-220, 220)]; text(c, "SAAL", 0, -205, 120, "#ffffff", shadow=False); text(c, str(y), 0, 200, 330, "#123338", shadow=False); c.restore(); c.restore(); pop(c, "BADLA SIRF", 540, 330, 170, t - E(6, 0), CR, -2); pop(c, "CALENDAR", 540, 1500, 205, t - E(6, .55), "#ffb35e", 2)
def g1(c, t, E):
    q = u(t); sky(c, ["#0a282c", "#123f44", "#051517"]); c.save(); cam(c, 1.0 + .06 * q, 0, 0, 0, t); room(c, t, 1); lamp(c, 170, 980); bust(c, 560, 800, 1.95, t, dict(YASH, age=.45, beard=.6, top="#3a2a24"), dict(open=.62, look=(-.2, 1), brow=-.4), turn=-.1, tilt=5, light=("#ffb35e", .4, -1)); c.drawRect(skia.Rect.MakeLTRB(-60, 1560, 1140, 2400), P("#5a3320")); c.drawPath(path([(260, 1560), (860, 1560), (980, 1800), (150, 1800)]), P(CR)); c.restore(); motes(c, t); pop(c, "IS SAAL...", 540, 300, 170, t - E(7, .02), CR, -2)
def g2(c, t, E):
    q = u(t); wood(c, t); c.drawRect(skia.Rect.MakeWH(W, H), P("#04181b", .35)); st = E(7, .72); c.save(); cam(c, 1.1 + .06 * q, 0, -30, 2, t, 0); n = 2 * cl((t - NOW[1]) / max(.3, st - NOW[1])); px, py = page(c, 520, 960, 800, 2026, n + .001 * (n >= 2)); trem = 9 if t > st else 0; writing(c, 520 + px + trem * math.sin(t * 38), 960 + py + trem * math.sin(t * 31), t, .95, dict(YASH, top="#3a2a24"))
    if t > st: z = cl((t - st) / .7); c.drawPath(curve([(520 + px + math.cos(a) * 34 * z * (1 + .3 * math.sin(a * 5)), 975 + py + math.sin(a) * 30 * z * (1 + .3 * math.cos(a * 4))) for a in np.linspace(0, 5.7, 11)]), P("#17383c", .9))
    c.restore()
def h1(c, t, E):
    q = u(t); sky(c, ["#061a1d", "#0d3338", "#030d0f"]); glow(c, 540, 1200, 900, "#ffb35e", .25); c.save(); cam(c, 1.0 + .18 * ease(q / (NOW[2] - NOW[1])), 0, -150 * ease(q / 2), 0, t); page(c, 540, 960, 860, 2026, 2.001); a = .25 + .3 * math.sin(t * 6) ** 2; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(300, 960 - 576 + 82 * 8.6, 600, 125), 24, 24), P("#c94a2c", a, sw=8)); c.restore(); pop(c, "SIRF 2 KAAM", 540, 1480, 195, t - E(8, .5), "#ffb35e", -2); motes(c, t, "#ffb35e", 24)
def h2(c, t, E):
    q = u(t); sky(c, ["#061a1d", "#0d3338", "#030d0f"]); c.save(); cam(c, 1.0 + .10 * q, 0, 0, 0, t); bust(c, 540, 1010, 5.0, t, dict(YASH, age=.45, beard=.6, top="#3a2a24"), dict(brow=-.8, lift=.2, open=.95 - .25 * cl(q / 1.2), look=(.1 * math.sin(t * 3), .75)), turn=.05, light=("#ffb35e", .4, 1)); c.restore(); motes(c, t, "#ffb35e", 24)
def i1(c, t, E):
    q = u(t); sky(c, ["#04191c", "#0c3a40", "#020a0c"]); k = t > E(9, .5); glow(c, 540, 900, 900, "#5ad0c0" if not k else "#8a2a1e", .3); c.save(); cam(c, 1 + .08 * q, 0, 0, 0, t, hit(t, E(9, .5), .3, 14)); phone(c, 540, 900, 1.35, -4 + 1.5 * math.sin(t * 2), callscr(t, "dead" if k else "ring"), 0 if k else 3, t); hand(c, 700, 1560, 1.25, -28, dict(YASH, top="#3a2a24"), "hold"); c.restore()
def i2(c, t, E):
    q = u(t); sky(c, ["#0b3036", "#15484d", "#061c1f"]); c.save(); cam(c, 1.0 + .07 * q, -14 * q, 0, 0, t); c.drawRect(skia.Rect.MakeLTRB(-300, 1420, 1400, 2500), P("#23120b")); c.drawPath(path([(620, 250), (900, 250), (760, 1800), (120, 1800)]), P("#fff", blend=ADD, shader=lin((0, 250), (0, 1700), [col("#bfe9ff", .30), col("#bfe9ff", 0)])))
    for x in (330, 740): c.drawLine(x, 1100, x - 10, 1640, P("#3a1d10", sw=30))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(310, 620, 760, 1160), 60, 60), P("#5a2f1a")); [c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(350 + i * 96, 670, 60, 430), 22, 22), P("#341a0e")) for i in range(4)]; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(270, 1120, 810, 1210), 34, 34), P("#7a4526")); [c.drawLine(300 + 480 * k, 1200, 290 + 500 * k, 1650, P("#4a2614", sw=32)) for k in (0, 1)]
    sw = 10 * math.sin(t * 1.4); g = path([(520, 612), (770, 606), (786, 640), (800, 900), (822 + sw, 1390), (610 + sw, 1410), (590, 900), (560, 660)]); d = AMMI["shawl"]; c.drawPath(g, P("#fff", shader=lin((560, 0), (830, 0), [col(shade(d, .55)), col(d), col(shade(d, .7)), col(mixc(d, "#ffffff", .2))], [0, .35, .6, 1]))); [c.drawLine(585 + k * 44, 625, 640 + k * 42 + sw, 1385, P("#5a3410", .4, sw=9, blur=4)) for k in range(5)]; c.drawLine(608 + sw, 1370, 822 + sw, 1350, P("#fff0c0", .9, sw=9)); [c.drawLine(618 + k * 19 + sw, 1405 - k * 2, 616 + k * 19 + sw * 1.4, 1450 - k * 2, P(d, sw=5)) for k in range(11)]; c.drawOval(skia.Rect.MakeXYWH(350, 1105, 150, 40), P("#d9e6e2")); c.drawPath(path([(375, 1040), (475, 1040), (460, 1122), (390, 1122)]), P("#f4f7f4")); c.save(); c.translate(560, 1132); [c.drawCircle(k * 34, 0, 23, P("#1b1314", sw=5)) for k in (-1, 1)]; c.restore(); c.restore(); motes(c, t, "#d8f0ff", 44, .6)
def i3(c, t, E):
    q = u(t); sky(c, ["#062024", "#0d3a40", "#030f11"]); c.save(); cam(c, 1.05 + .10 * q, 0, 0, 0, t); bust(c, 540, 900, 3.0, t, dict(YASH, age=.45, beard=.6, top="#3a2a24"), dict(brow=-1, lift=.3, open=.72, look=(0, .8), smile=-.75, tear=cl(q / .4)), turn=.12, tilt=3, light=("#ffb35e", .38, 1)); c.restore(); motes(c, t, "#bfe9ff", 26)
def j1(c, t, E):
    q = u(t); sky(c, ["#2a1208", "#7a3a1a", "#1a0a05"]); s = E(10, .36); c.save(); cam(c, 1.2 - .12 * q, 0, 0, 3 - 3 * q, t, hit(t, s, .4, 26)); fire(c, t + 2, 9, 8, 100, 1300); skyline(c, t, 1880, "#1a0a05"); k = back((t - s + .25) / .25); clock(c, 540, 960, 470, 360, lerp(330, 360, cl(k) if t < s else 1), t, 1); [c.drawCircle(540, 960, 480 + 700 * z, P("#ffd98a", .7 * (1 - z), sw=16 * (1 - z) + 1)) for z in [cl((t - s) / .7)] if 0 < z < 1]; c.restore(); flash(c, t, s, a=.7); pop(c, "SAAL 12 BAJE", 540, 300, 170, t - E(10, .06), CR, -3)
def j2(c, t, E):
    q = u(t); sky(c, ["#0a3338", "#1f6b66", "#e08a45"], [0, .55, 1]); c.save(); cam(c, 1.0 + .05 * q, 0, 0, 0, t); hs = [(200, 1420), (880, 1420)]
    for i, (x, y) in enumerate(hs): c.drawPath(path([(x - 170, y - 160), (x, y - 330), (x + 170, y - 160)]), P("#5a2415")); c.drawRect(skia.Rect.MakeLTRB(x - 140, y - 170, x + 140, y + 160), P("#8a4526")); c.drawRect(skia.Rect.MakeLTRB(x - 60, y - 90, x + 60, y + 50), P("#ffdf9a")); glow(c, x, y - 20, 330, "#ffcf7a", .7); bust(c, x, y - 40, .36, t, [YASH, AMMI][i], dict(smile=.9), turn=.4 * (1 - 2 * i))
    c.drawRect(skia.Rect.MakeLTRB(-300, 1570, 1400, 2500), P("#0c2b2d")); k = ease(q / .7); A = skia.Path(); A.moveTo(200, 1090); A.cubicTo(300, 560, 780, 560, 880, 1090); m = skia.PathMeasure(A, False); g = skia.Path(); m.getSegment(0, m.getLength() * k, g, True)
    for w, a, b in ((40, .3, 18), (14, .9, 3), (6, 1, 0)): c.drawPath(g, P("#ffe3a0" if w < 40 else "#ffb35e", a, sw=w, blur=b))
    for i in range(7):
        z = (t * .9 + i / 7) % 1
        if z < k: p, _ = m.getPosTan(m.getLength() * z); glow(c, p.fX, p.fY, 70, "#fff0c0", .9)
    icon(c, 540, 830, 120, "#2fae62", k=back((q - .25) / .35) * (1 + .06 * math.sin(t * 12)) if q > .25 else 0.001); c.restore(); pop(c, "ZINDAGI", 540, 330, 190, t - E(10, .5), CR, -3); pop(c, "EK CALL SE", 540, 510, 160, t - E(10, .66), "#ffcf7a", -3); motes(c, t, "#fff0c8", 34, .7)
def k1(c, t, E):
    q = u(t); sky(c, ["#7a2f16", "#c96a2f", "#3a140a"]); c.save(); cam(c, 1.05 + .05 * q, 0, 0, -3 + 2 * q, t); page(c, 540, 960, 820, 2027, 3, cross=0); d = NOW[2] - NOW[1]
    for i in range(3):
        z = eo((q - d * (.25 + .22 * i)) / .16)
        if z > 0: y = 960 - 549 + (50 + i * 21.2) * 8.2 - 24; x = 130 + 23 * 8.2; g = path([(x - 34, y - 4), (x - 6, y + 28), (x + 58, y - 58)], False); m = skia.PathMeasure(g, False); s = skia.Path(); m.getSegment(0, m.getLength() * z, s, True); c.drawPath(s, P("#1f9a5c", sw=22))
    c.restore(); pop(c, "JO HAR SAAL LIKHTE HO", 540, 290, 104, t - E(11, .15), CR, -2)
def k2(c, t, E):
    q = u(t); s = E(11, .9); sky(c, ["#0b3a3f", "#1f7a74", "#06201f"]); [(c.save(), c.translate(540, 960), c.rotate(i * 22.5 + t * 30), c.drawPath(path([(0, 0), (-70, -1700), (70, -1700)]), P("#ffcf7a", .10)), c.restore()) for i in range(16)]; c.save(); cam(c, 1.0 + .08 * q, 0, 0, 0, t, max(hit(t, s, .4, 26), hit(t, E(11, .66), .2, 12))); bust(c, 540, 850, 2.2, t, YASH, dict(brow=.6, open=1.1, mouth=.55, smile=.2), turn=0, light=("#ffcf7a", .3, 1)); z = back((q) / .3); hand(c, 850, 1750 - 210 * z, 1.35, -14 + 2 * math.sin(t * 7), YASH, "point"); c.restore(); flash(c, t, s, a=.6); pop(c, "AAJ.", 240, 370, 200, t - E(11, .66), CR, -4); pop(c, "ABHI!", 720, 390, 250, t - s, "#ffb35e", 3)
def l1(c, t, E):
    q = u(t); sky(c, ["#0a3034", "#1a5c5e", "#071d20"]); glow(c, 540, 900, 900, "#ffb35e", .4); c.save(); cam(c, 1 + .03 * q, 0, 0, 0, t); cm, sb = E(12, .28), E(12, .8); names = ["Ammi", "Abbu", "Bhai", "Dost"]; k = int(q / .42) % 4
    def scr(c):
        c.drawRect(skia.Rect.MakeLTRB(-200, -400, 200, 400), P("#fff", shader=lin((0, -400), (0, 400), [col("#fdf3dc"), col("#ecd4a4")]))); text(c, "Contacts", 0, -290, 46, "#123338", f="b", shadow=False)
        for i, n in enumerate(names): y = -240 + i * 128; on = i == k; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-168, y, 336, 112), 26, 26), P("#1f8a6a" if on else "#ffffff", 1 if on else .8)); c.drawCircle(-112, y + 56, 36, P(["#c9863a", "#2f6f73", "#7d3f2a", "#5b4a7a"][i])); text(c, n[0], -112, y + 73, 46, "#ffffff", f="b", shadow=False); text(c, n, -60, y + 68, 36, "#ffffff" if on else "#123338", f="b", align=0, shadow=False); icon(c, 132, y + 56, 24, "#2fae62", k=1.15 if on else .9)
    phone(c, 540, lerp(1000, 1010, ease(q)), 1.32, 2.5 * math.sin(t * 1.7), scr, 2 if q < .6 else 0, t); c.restore(); pop(c, "KIS KO CALL?", 540, 330, 178, t - E(12, 0), CR, -2, out=cm + .5)
    if t > cm + .55: z = back((t - cm - .55) / .3); c.save(); c.translate(500, 320); c.scale(z, z); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-390, -84, 390, 84), 60, 60), P("#fffaf0")); c.drawCircle(-312, 0, 50, P("#c9863a")); c.drawCircle(-312, -12, 18, P("#fff3dc")); c.drawOval(skia.Rect.MakeXYWH(-343, 11, 62, 38), P("#fff3dc")); s = "Main aaj call karunga..."[:int(cl((t - cm - .8) / 1.2) * 24)]; text(c, s, -240, 15, 46, "#123338", f="s", align=0, shadow=False); c.restore()
    if t > sb - .75: z = t - sb + .75; tp = z - .85; dn = tp > 0; s = back(z / .35) * (1 - .1 * math.exp(-(tp / .09) ** 2)); c.save(); c.translate(500, 1430); c.scale(s, s); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-300, -82, 300, 82), 34, 34), P("#6b7080" if dn else "#e62117")); text(c, "SUBSCRIBED" if dn else "SUBSCRIBE", 0, 32, 88, "#ffffff", shadow=False); c.restore(); hand(c, lerp(980, 740, ease(z / .8)), lerp(1930, 1640, ease(z / .8)) - (14 if dn and tp < .15 else 0), .85, -16, YASH, "point")
SCENES = [(1, a1), (1, a2, .5), (2, b1), (2, b2, .5), (3, c1), (3, c2, .28), (3, c3, .55), (4, d1), (4, d2, .55), (5, e1), (5, e2, .55), (6, f1), (7, g1), (7, g2, .42), (8, h1), (8, h2, .8), (9, i1), (9, i2, 1.05), (9, i3, 2.3), (10, j1), (10, j2, .47), (11, k1), (11, k2, .62), (12, l1)]
