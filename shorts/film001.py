"""Short 001 'Ek hi ghalti': every scene, timed on the spoken words. E(line, frac) = second when that part of the line is said."""
import math
import numpy as np, skia
from draw import *
FLOOR = 1330
def dust(c, t, h="#ffd9a0", n=46, a=.5, seed=3, up=14):
    r = np.random.default_rng(seed)
    for i in range(n):
        x, y, s, ph = r.uniform(0, W), r.uniform(0, H), r.uniform(1.5, 4.6), r.uniform(0, 6.3)
        c.drawCircle((x + 26 * math.sin(t * .5 + ph)) % W, (y - t * up * (s / 3)) % H, s, P(h, a * (.45 + .55 * math.sin(t * 1.3 + ph) ** 2), blur=1.2))
def cam(c, z=1, x=0, y=0, r=0, t=0, shake=0, cx=W / 2, cy=H / 2):
    c.translate(cx + shake * math.sin(t * 61), cy + shake * math.cos(t * 47)); c.rotate(r + .25 * math.sin(t * .9)); c.scale(z, z); c.translate(-cx + x + 5 * math.sin(t * .7), -cy + y + 5 * math.cos(t * .83))
def hit(t, e, d=.35, k=20): return k * (1 - (t - e) / d) ** 2 if 0 <= t - e < d else 0
def flash(c, t, e, h="#ffffff", a=.5, d=.18):
    if 0 <= t - e < d: c.drawRect(skia.Rect.MakeWH(W, H), P(h, a * (1 - (t - e) / d)))
DIP = dict(torso=16, head=22, la=(-10, 4), ra=(6, 16))

def s_match(c, t, E):                      # 1: eleven burnt matches, one left
    a, b, e = E(1, 0), E(1, .5), E(1, 1)
    last = E(1, .22); weak = E(1, .55)
    sky(c, ["#0a0f24", "#1a2244", "#0a0c18"]); k = eo((t - last) / .35) if t > last else 0
    if t > weak: k *= 1 - .62 * ease((t - weak) / 1.1) + .1 * math.sin(t * 23) * cl((t - weak))
    z = 1.34 + .16 * ease((t - last) / 1.2) - .2 * ease((t - weak) / 2); px = lerp(150, -95, ease((t + .1) / (last + .2)))
    c.save(); cam(c, z, px, -40, 0, t, hit(t, last, .3, 12)); xs = 760
    if k > 0: glow(c, xs, 760, 1000, "#ff8a2a", .3 * k)
    c.drawRect(skia.Rect.MakeLTRB(-900, 1270, 2200, 2400), P("#fff", shader=lin((0, 1270), (0, 1700), [col("#241a18"), col("#07070c")])))
    if k > 0: c.save(); c.clipRect(skia.Rect.MakeLTRB(-900, 1270, 2200, 2400)); c.scale(1, .32); c.drawCircle(xs, 4150, 760, P("#fff", blend=ADD, shader=rad((xs, 4150), 760, [col("#ff8a2a", .55 * k), col("#ff8a2a", 0)]))); c.restore()
    for i in range(11):
        x = xs - (i + 1) * 104; match(c, x, 1285, 400, True, rot=3 * math.sin(i * 2.2), w=22)
        st = t + i * .11
        for j in range(5):                 # smoke from burnt heads
            q = (st * .35 + j / 5) % 1; c.drawCircle(x + 14 + 22 * math.sin(q * 7 + i), 900 - q * 210, 8 + 22 * q, P("#93a0c4", .10 * (1 - q), blur=9))
        if k > 0: c.drawLine(x + 11, 1275, x + 11, 1000, P("#ffa14a", .5 * k * (1 - i / 11), sw=3, blur=1.5))
        c.drawLine(x - 11, 1275, x - 11, 960, P("#8fb0ff", .55 * (1 - .7 * k), sw=4, blur=2))
    glow(c, xs, 850, 330, "#ff9a5a", .5 * (1 - k)); match(c, xs, 1285, 400, False, w=24)
    if k > 0:
        flame(c, xs, 862, 1.55, t, k)
        for j in range(9): q = (t * .9 + j / 9) % 1; c.drawCircle(xs + 60 * math.sin(j * 5 + q * 4), 830 - q * 420, 3.4 * (1 - q) + 1, P("#ffc266", k * (1 - q)))
    c.restore(); dust(c, t, a=.25 + .35 * k); flash(c, t, last, "#ffb45a", .5)
    pop(c, "SIRF 1", 540, 420, 200, t + .3, "#ffffff", -3, out=last - .15); pop(c, "BAAKI HAI", 540, 600, 170, t + .3, "#ff6a52", -3, out=last - .15)
    pop(c, "LAST", 540, 420, 210, t - last, "#ffffff", -3, out=weak - .1); pop(c, "CHANCE?", 540, 610, 210, t - last - .22, "#ffb02e", -3, out=weak - .1)
    pop(c, "HAAR", 540, 420, 210, t - E(1, .72), "#ffffff", 2); pop(c, "MAAN LOGE?", 540, 610, 180, t - E(1, .84), "#ff4a35", 2)

def hall(c, t):
    sky(c, ["#1c3a5c", "#2d5876", "#17283f"])
    for i in range(3):
        x = 150 + i * 330; c.drawRect(skia.Rect.MakeXYWH(x, 330, 220, 420), P("#fff", shader=lin((0, 330), (0, 750), [col("#ffe6b0"), col("#f3b76a")]))); c.drawLine(x + 110, 330, x + 110, 750, P("#1a2c44", sw=10)); c.drawLine(x, 540, x + 220, 540, P("#1a2c44", sw=10))
        c.drawPath(path([(x, 750), (x + 220, 750), (x + 60, 1700), (x - 260, 1700)]), P("#fff", blend=ADD, shader=lin((0, 700), (0, 1600), [col("#ffd694", .22), col("#ffd694", 0)])))
    c.drawRect(skia.Rect.MakeLTRB(-600, FLOOR, 1700, 2600), P("#fff", shader=lin((0, FLOOR), (0, 1900), [col("#3b2b2e"), col("#15121d")])))
    q = t * 1.0; cx, cy = 905, 250; c.drawCircle(cx, cy, 78, P("#f4ecd8")); c.drawCircle(cx, cy, 78, P("#131e30", sw=12))
    c.drawLine(cx, cy, cx + 55 * math.sin(q * 3), cy - 55 * math.cos(q * 3), P("#c8322a", sw=5)); c.drawLine(cx, cy, cx + 36 * math.sin(q * .3 + 1), cy - 36 * math.cos(q * .3 + 1), P("#131e30", sw=8))
def desk(c, x, y, h="#8a5a35"):
    c.drawRect(skia.Rect.MakeLTRB(x - 40, y, x - 14, FLOOR), P(shade(h, .55))); c.drawRect(skia.Rect.MakeLTRB(x + 330, y, x + 356, FLOOR), P(shade(h, .55)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 80, y - 16, x + 400, y + 22), 8, 8), P(h)); c.drawRect(skia.Rect.MakeLTRB(x - 76, y + 12, x + 396, y + 22), P(shade(h, .6)))
def seated(c, x, y, s, t, face, up=0, write=1, top="#e2a02f", **k):
    w = 9 * math.sin(t * 13) * write; man(c, x, y, s, dict(torso=14 - 10 * up, head=14 - 14 * up, ll=(86, 4), rl=(82, 0), la=(28, 84), ra=(38 + w * .5, 80 + w)), face=face, t=t, top=top, light=("#ffce86", .32, -1), **k)
def s_exam(c, t, E):                       # 2: writes the exam -> FAIL
    f = E(2, .78); c.save(); cam(c, 1.06 + .1 * ease((t - E(2, 0)) / 2.4), 0, 0, 0, t, hit(t, f, .4, 26)); hall(c, t)
    for i, (x, s) in enumerate(((150, .95), (930, .95))): man(c, x, 1150, s, dict(torso=16, head=16, ll=(86, 4), rl=(82, 0), la=(28, 84), ra=(38, 80 + 6 * math.sin(t * 11 + i * 2))), t=t + i, sil="#142238")
    c.drawRect(skia.Rect.MakeLTRB(270, 1128, 440, 1150), P("#5c3b25")); c.drawRect(skia.Rect.MakeLTRB(285, 1150, 305, FLOOR), P("#3a2517")); c.drawRect(skia.Rect.MakeLTRB(405, 1150, 425, FLOOR), P("#3a2517"))
    seated(c, 360, 1110, 1.62, t, "strong" if t < f else "wow", up=ease((t - f) / .2), write=1 if t < f - .3 else 0); desk(c, 520, 1050)
    c.drawPath(path([(590, 1034), (760, 1034), (800, 1024), (625, 1022)]), P("#f5eeda")); c.restore()
    g = t - (f - .75)
    if g > 0: k = back(g / .4); c.drawRect(skia.Rect.MakeWH(W, H), P("#060a18", .55 * cl(g / .3))); paper(c, 540 + 14 * math.sin(t * 1.9), lerp(2300, 900, k), 720, 1, rot=lerp(20, -4, k) + 2.2 * math.sin(t * 2.3), sc=1 + .07 * max(0, g - .4), stamp=cl((t - f) / .22)); flash(c, t, f, "#ff3a2a", .35)
    dust(c, t, "#ffe2ae")

def s_eleven(c, t, E):                     # 3: ten more, one after another
    a, m, e = E(3, 0), E(3, .3), E(3, .93); sky(c, ["#3a1020", "#5a1824", "#170a14"])
    for i in range(14):                    # turning rays
        q = i / 14 * 360 + t * 16; c.save(); c.translate(540, 1000); c.rotate(q); c.drawPath(path([(0, 0), (-120, -1700), (120, -1700)]), P("#ff5a3a", .06)); c.restore()
    ts = [E(3, .22), E(3, .36)] + list(np.linspace(E(3, .5), E(3, .88), 8)); n = 1 + sum(t >= q for q in ts)
    sh = max([hit(t, q, .22, 16) for q in ts]); c.save(); cam(c, 1, 0, 0, 0, t, sh); r = np.random.default_rng(5)
    for i, q in enumerate([-9] + ts):
        x, y, ro = 540 + r.uniform(-120, 120), 1210 + r.uniform(-60, 60), r.uniform(-20, 20)
        if t < q - .12: continue
        k = eo((t - q + .12) / .16) if q > 0 else 1
        paper(c, x, lerp(y - 700, y, k), 600, i + 1, rot=ro + (1 - k) * 25, sc=lerp(1.4, 1, k), stamp=cl((t - q) / .12) if q > 0 else 1, wash=.0)
    c.restore(); last = max([a] + [q for q in ts if q <= t]); s = 1 + .35 * (1 - eo((t - last) / .18))
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 900), P("#fff", shader=lin((0, 480), (0, 860), [col("#1a0810", .92), col("#1a0810", 0)]))); text(c, str(n), 540, 510, 340, "#ffffff" if n < 11 else "#ffb02e", 1, stroke=26, sc=s, rot=-4)
    pop(c, "BAAR FAIL", 540, 660, 125, t - ts[0], "#ff6a52", -4)

def city(c, t, h, y0, n, seed, sp):
    r = np.random.default_rng(seed); x = -300 - (t * sp) % 60
    for i in range(n):
        w, hh = r.uniform(90, 170), r.uniform(180, 520); c.drawRect(skia.Rect.MakeXYWH(x, y0 - hh, w, hh + 900), P(h))
        for a in range(int(w // 34)):
            for b in range(int(hh // 52)):
                if r.random() < .3: c.drawRect(skia.Rect.MakeXYWH(x + 12 + a * 34, y0 - hh + 18 + b * 52, 12, 18), P("#ffcf82", .55 + .3 * math.sin(t * 2 + a * 3 + b)))
        x += w + r.uniform(4, 30)
def bubble(c, s, x, y, t, size=52, d=1, h="#ffffff", fg="#1a1f33"):
    if t < 0: return
    k = back(t / .28); fo = skia.Font(tf("b"), size); w = fo.measureText(s) / 2 + 40; c.save(); c.translate(x, y + 5 * math.sin(t * 3)); c.scale(k, k); q = path([(d * 20, 30), (d * 70, 105), (d * 80, 30)])
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w, -62, w, 44), 42, 42), P("#000000", .4, blur=16)); c.drawPath(q, P(h)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w, -62, w, 44), 42, 42), P(h)); text(c, s, 0, 12, size, fg, f="b", shadow=False); c.restore()
def s_left(c, t, E):                       # 4: friends move on up the road, people talk
    a, b1, b2 = E(4, 0), E(4, .45), E(4, .7); u = t - a; sky(c, ["#33234f", "#8a4a62", "#e08a5a", "#f2b26a"], [0, .35, .58, .7])
    c.save(); cam(c, 1.0 + .04 * u, 0, 0, 0, t); glow(c, 760, 900, 520, "#ffcf82", .7); c.drawCircle(760, 900, 105, P("#ffe9bd")); city(c, t, "#4c2f52", 1130, 12, 4, 3); city(c, t, "#2d1f3f", 1210, 12, 9, 6)
    road = skia.Path(); road.moveTo(-300, 1420); road.cubicTo(300, 1400, 700, 1330, 1500, 1010); road.lineTo(1500, 2600); road.lineTo(-300, 2600); road.close(); c.drawPath(road, P("#fff", shader=lin((0, 1100), (0, 1900), [col("#2a1c33"), col("#100b1a")])))
    g = lambda x: 1413 - 330 * max(0, (x - 40) / 1300) ** 1.7
    for i in range(3):
        x = 430 + i * 125 + u * 125; p, dy = walk(t + i * .37, .95); s = 1.08 - .2 * cl((x - 400) / 800); man(c, x, g(x) - 128 * s + dy * .4, s, p, t=t, sil="#1b1230")
    k = ease((t - b1) / 1.2); man(c, 235, 1408 - 128 * 1.5, 1.5, mix(dict(head=-6), dict(torso=10, head=30, la=(-4, 0), ra=(2, 4)), k), face="sad" if t < b2 + .8 else "shut", t=t, light=("#ffb870", .4, 1)); c.restore()
    bubble(c, "Chhod de yaar!", 420, 640, t - b1, 62, -1); bubble(c, "Tere bas ki baat nahi", 600, 470, t - b2, 62, -1, "#ff5a45", "#ffffff"); dust(c, t, "#ffd9a0", 30)

def room(c, t, warm=0, wall="#1b2547"):
    sky(c, [shade(wall, .55), wall, shade(wall, .8)]); c.drawRect(skia.Rect.MakeLTRB(-600, 1480, 1700, 2600), P("#fff", shader=lin((0, 1480), (0, 1960), [col("#2c2136"), col("#0d0a16")]))); c.drawRect(skia.Rect.MakeLTRB(-600, 1462, 1700, 1482), P(shade(wall, .5)))
def s_night(c, t, E):                      # 5: broken at night, then an idea
    a, i = E(5, 0), E(5, .5); u = t - a; up = ease((t - i) / .45); c.save(); cam(c, 1.02 + .05 * u + .1 * up, 0, -20 * up, 0, t); room(c, t)
    c.drawRect(skia.Rect.MakeXYWH(560, 420, 380, 520), P("#fff", shader=lin((0, 420), (0, 940), [col("#0b1636"), col("#2a4a86")]))); c.drawCircle(800, 560, 62, P("#eef3ff")); glow(c, 800, 560, 300, "#9fbcff", .5)
    for j in range(16): r = np.random.default_rng(j); c.drawCircle(r.uniform(575, 925), r.uniform(440, 820), 2.6, P("#ffffff", .4 + .6 * math.sin(t * 3 + j) ** 2))
    q = (t * 160) % 700; c.save(); c.clipRect(skia.Rect.MakeXYWH(560, 420, 380, 520)); c.drawCircle(500 + q, 730, 60, P("#5c78b5", .5, blur=24)); c.drawCircle(570 + q, 745, 74, P("#5c78b5", .5, blur=24)); c.restore()
    for x in (560, 750, 940): c.drawLine(x, 420, x, 940, P("#0c1228", sw=16))
    for y in (420, 680, 940): c.drawLine(560, y, 940, y, P("#0c1228", sw=16))
    c.drawPath(path([(580, 940), (920, 940), (640, 1860), (60, 1860)]), P("#fff", blend=ADD, shader=lin((0, 940), (0, 1800), [col("#8fb0ff", .25), col("#8fb0ff", .03)])))
    r = np.random.default_rng(8)
    for j in range(7): c.save(); c.translate(r.uniform(120, 980), r.uniform(1590, 1800)); c.scale(1, .42); paper(c, 0, 0, 150, j + 1, rot=r.uniform(-60, 60), stamp=1, wash=.35); c.restore()
    sob = 5 * math.sin(t * 5) * (1 - up); man(c, 440, 1500, 1.75, mix(dict(torso=36 + sob * .6, head=40, ll=(118, 18), rl=(112, 12), la=(62, 98), ra=(66, 100)), dict(torso=2, head=-8, ll=(112, 14), rl=(106, 8), la=(36, 74), ra=(44, 86)), up), face="shut" if up < .5 else "wow", t=t, light=("#a9c4ff", .42, 1), blink=False)
    c.restore()
    if t > i: bx, by, k = 640, 760, back((t - i) / .3); glow(c, bx, by, 520 * k, "#ffc65a", .5); c.save(); c.translate(bx, by); c.scale(k, k); c.rotate(6 * math.sin(t * 5)); c.drawCircle(0, 0, 74, P("#ffd873")); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-32, 62, 32, 112), 10, 10), P("#8c93a8")); c.drawPath(path([(-22, 20), (-10, -18), (0, 12), (10, -18), (22, 20)], False), P("#c9760f", sw=6)); [c.drawLine(110 * math.cos(z), 110 * math.sin(z), 145 * math.cos(z), 145 * math.sin(z), P("#ffd873", sw=9)) for z in [k2 * .785 + math.pi for k2 in range(5)]]; c.restore()
    dust(c, t, "#b9ccff", 34, .4)
SLOT = [(200, 420), (430, 400), (660, 425), (890, 405), (200, 735), (430, 715), (660, 740), (890, 720), (315, 1050), (545, 1030), (775, 1055)]
def s_wall(c, t, E):                       # 6: pins the eleven papers to the wall
    a, e = E(6, .42), E(6, 1.0); ts = np.linspace(a, e, 11); c.save(); cam(c, 1.1 - .08 * ease((t - E(6, 0)) / 3.5), 0, 0, 0, t, max(hit(t, q, .15, 7) for q in ts)); room(c, t, wall="#4a3550")
    glow(c, 540, 260, 1100, "#ffb25a", .42); sw = 5 * math.sin(t * 1.7); c.save(); c.translate(540, -100); c.rotate(sw); c.drawLine(0, 0, 0, 250, P("#120d1c", sw=7)); c.drawPath(path([(-80, 300), (80, 300), (36, 240), (-36, 240)]), P("#d98a2b")); c.drawCircle(0, 306, 30, P("#fff0c4")); glow(c, 0, 310, 260, "#ffd58a", .8); c.restore()
    n = -1
    for j, q in enumerate(ts):
        if t < q - .16: continue
        n = j; k = eo((t - q + .16) / .16); x, y = SLOT[j]; paper(c, lerp(540, x, k), lerp(1450, y, k), 200, j + 1, rot=(j * 37 % 9 - 4) + (1 - k) * 60, sc=lerp(1.6, 1, k), stamp=1)
        if k >= 1: c.drawCircle(x, y - 122, 9, P("#e8442f")); c.drawCircle(x - 3, y - 125, 3, P("#ffffff", .8))
    j = max(0, n); x, y = SLOT[j]; tx = lerp(330, 740, (x - 200) / 690); prev = SLOT[max(0, j - 1)][0]; px = lerp(330, 740, (prev - 200) / 690); X = lerp(px, tx, ease((t - (ts[j] - .16)) / .28)) if n >= 0 else 540
    aim = 180 - math.degrees(math.atan2(x - X, 1230 - y)) if n >= 0 else 30; sq = hit(t, ts[j], .2, 14); st = 4 * math.sin(t * 9)
    if n < 0: aim = lerp(20, 60, ease((t - E(6, 0)) / 1))
    man(c, X, 1490 + sq - 128 * 1.6 + 150, 1.75, dict(head=-3, la=(-12 + st, 6), ra=(aim, aim + 4), ll=(-7, -5), rl=(7, 5)), view="back", t=t, light=("#ffb25a", .28, 1)); c.restore(); dust(c, t)
    if n >= 0: text(c, f"{n + 1}/11", 920, 1500, 110, "#ffffff", .95, stroke=14, sc=1 + .3 * (1 - eo((t - ts[n]) / .15)))
def s_same(c, t, E):                       # 7: the same red circle on every one
    a, h, w, e = E(7, 0), E(7, .42), E(7, .68), E(7, 1); sky(c, ["#1d1228", "#3a1d35", "#0c0812"]); k = ease((t - w + .25) / .4); c.save(); cam(c, 1 + .05 * (t - a), 0, 0, 0, t, hit(t, w + .15, .5, 24)); glow(c, 540, 900, 950, "#ff5a3a", .12 + .3 * k)
    ts = np.linspace(h - .3, w - .3, 11)
    for j in range(11):
        x, y = SLOT[j]; y += 190; paper(c, lerp(x, 540, k), lerp(y, 1010, k), lerp(200, 760, k), j + 1, rot=(j * 37 % 9 - 4) * (1 - k), stamp=0, ring=eo((t - ts[j]) / .25), wash=.42 * (1 - k) * (1 if t < ts[j] else .35), shadow=j < 2 or k < .5)
    if k >= 1: z = 1 + .035 * math.sin(t * 9); c.save(); c.translate(540, 1181); c.scale(z, z); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-385, -90, 385, 90), 80, 80), P("#ff2d22", .85, sw=16, blur=7)); c.restore()
    c.restore(); flash(c, t, w + .15, "#ff3020", .5)
    pop(c, "WOHI EK", 540, 260, 150, t - w - .1, "#ffffff", -3); pop(c, "GHALTI!", 540, 440, 190, t - w - .3, "#ff4a35", -3); dust(c, t, "#ff9a7a", 30)

GX0, GX1 = 640, 900                        # the gap in the road
def cliff(c, t, h1="#24345f", h2="#0e1530"):
    for x0, x1 in ((-900, GX0), (GX1, 2600)):
        c.drawRect(skia.Rect.MakeLTRB(x0, 1240, x1, 3000), P("#fff", shader=lin((0, 1240), (0, 2000), [col(h1), col(h2)]))); c.drawRect(skia.Rect.MakeLTRB(x0, 1240, x1, 1262), P("#7fa0e0" if h1 == "#24345f" else "#ffd48a"))
def s_gap(c, t, E):                        # 8: not eleven failures: one gap, stopped eleven times
    a, b, e = E(8, 0), E(8, .47), E(8, 1); sky(c, ["#0a1130", "#1f2f66", "#3b4f93"]); c.save(); cam(c, .98 + .05 * (t - a) / 3, 0, 60, 0, t); glow(c, 1000, 900, 800, "#7fa0ff", .3)
    for j in range(4): c.drawPath(path([(-300 + j * 420, 1300), (0 + j * 420, 760 + 70 * (j % 2)), (330 + j * 420, 1300)]), P("#18245299"[:7]))
    cliff(c, t); c.drawRect(skia.Rect.MakeLTRB(GX0, 1240, GX1, 3000), P("#fff", shader=lin((0, 1240), (0, 1900), [col("#ff3a2a", .30 + .15 * math.sin(t * 6)), col("#ff3a2a", 0)])))
    ts = np.linspace(a, E(8, .9), 11); n = 0
    for j, q in enumerate(ts):
        g = t - q
        if g < 0: continue
        n = j + 1; stop = GX0 - 62 - (10 - j) * 0; x = min(stop, -140 + g * 1250); mv = x < stop; p, dy = walk(t + j * .3, 1.9, 1.15); st = 0 if mv else (t - q - (stop + 140) / 1250); fade = 1 if mv else max(.13, 1 - st * 1.5)
        xx = x if mv else stop - 46 * (10 - j) * ease(st * 2.2) * .95; pose = p if mv else mix(dict(torso=-14, la=(-60, -100), ra=(70, 110), ll=(-6, -20), rl=(14, 4)), dict(torso=4, head=12), ease(st * 2)); c.saveLayerAlpha(None, int(255 * (fade if j < 10 else 1))); man(c, xx, 1240 - 128 * 1.35, 1.35, pose, t=t, face="wow", light=("#9fbcff", .3, 1)); c.restore()
    c.save(); c.translate(770, 1080 + 8 * math.sin(t * 4)); c.drawPath(path([(-34, -34), (34, 34)], False), P("#ff3a2a", sw=20)); c.drawPath(path([(34, -34), (-34, 34)], False), P("#ff3a2a", sw=20)); c.restore(); c.restore()
    q = E(8, .3)
    if t < b: pop(c, "11 BAAR FAIL", 540, 480, 150, t - a - .1, "#ffffff", -2); kk = ease((t - q) / .25); c.drawLine(110, 440, 110 + 860 * kk, 415, P("#ff3a2a", sw=22)) if kk > 0 else 0
    else: pop(c, "1 GHALTI", 540, 420, 200, t - b, "#ffb02e", -2); pop(c, f"x {n}", 540, 600, 160, t - b - .25, "#ffffff", -2)
    dust(c, t, "#a9c4ff", 30)

def dawn(c, t, k): sky(c, ["#28306e", "#b4527a", "#ff9a55", "#ffd98a"], [0, .38, .62, .78]); glow(c, 760, 1050 - 180 * k, 1100, "#ffcf6a", .75 * k)
def s_fix(c, t, E):                        # 9: lays the plank, runs across, PASS
    a, f, r0, ps = E(9, 0), E(9, .36), E(9, .55), E(9, .88); c.save(); x = 430
    if t > r0: x = 430 + (t - r0) * 760
    cam(c, 1.05, -max(0, min(520, (x - 560) * .75)), 60, 0, t, hit(t, f, .3, 18)); k = ease((t - f) / 1); dawn(c, t, .4 + .6 * k)
    for j in range(6): c.drawPath(path([(-300 + j * 420, 1300), (0 + j * 420, 780 + 70 * (j % 2)), (330 + j * 420, 1300)]), P("#7a3f6c"))
    cliff(c, t, "#4b2b52", "#1a1026"); c.drawRect(skia.Rect.MakeLTRB(GX0, 1262, GX1, 3000), P("#fff", shader=lin((0, 1240), (0, 1600), [col("#5a2a4c", .9), col("#0d0716")]))); d = back((t - f + .35) / .35); ang = lerp(-80, 0, cl(d) if t < f else 1) + (hit(t, f, .25, 3))
    c.save(); c.translate(GX0 - 40, 1240); c.rotate(ang); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, -22, 345, 10), 6, 6), P("#fff", shader=lin((0, -22), (0, 10), [col("#e3a75c"), col("#9a622c")]))); text(c, "EK GHALTI THEEK", 172, 1, 25, "#3a1f0c", shadow=False); c.restore()
    if t < r0: q = ease((t - a) / (f - a)); man(c, 540 - 60 * (1 - q), 1240 - 128 * 1.5 + 22 * (1 - q), 1.5, dict(torso=lerp(34, 8, q), head=6, la=(lerp(20, 78, q), lerp(30, 88, q)), ra=(lerp(30, 86, q), lerp(40, 92, q)), ll=(-26, -18), rl=(30, 4)), t=t, face="strong", light=("#ffd08a", .45, 1))
    else:
        p, dy = walk(t, 2.6, 1.75); p["torso"] = 15
        for j in range(3): c.saveLayerAlpha(None, 50 - j * 14); man(c, x - 60 - j * 46, 1240 - 192 + dy, 1.5, walk(t - .03 * (j + 1), 2.6, 1.75)[0], t=t, sil="#ffcf7a"); c.restore()
        man(c, x, 1240 - 192 + dy - abs(math.sin(t * 16)) * 14, 1.5, p, t=t, face="happy", light=("#ffd08a", .45, 1))
        for j in range(6): z = (t * 2.4 + j / 6) % 1; c.drawCircle(x - 50 - 110 * z, 1235 - 50 * z * ((j % 3) + .5), 14 * (1 - z) + 3, P("#ffe3b0", .4 * (1 - z)))
    c.restore(); g = t - ps + .28
    if g > 0:
        k = back(g / .35); c.drawRect(skia.Rect.MakeWH(W, H), P("#2a1030", .45 * cl(g / .2)))
        for i in range(16): c.save(); c.translate(540, 880); c.rotate(i * 22.5 + t * 22); c.drawPath(path([(0, 0), (-70, -1500), (70, -1500)]), P("#ffd873", .13 * cl(g))); c.restore()
        paper(c, 540, lerp(-700, 880, k), 740, 12, rot=lerp(-25, 4, k) + math.sin(t * 2), stamp=cl((t - ps) / .18), good=True); flash(c, t, ps, "#fff2c0", .7, .3); r = np.random.default_rng(2)
        if t > ps:
            for i in range(90): v, an, w = r.uniform(500, 1700), r.uniform(-2.7, -.44), r.uniform(10, 22); z = t - ps; c.save(); c.translate(540 + v * math.cos(an) * z * .75, 960 + v * math.sin(an) * z + 900 * z * z); c.rotate(z * 500 + i * 30); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -w / 4, w, w / 2), P(["#ffb02e", "#ff5a45", "#4ed0a0", "#5aa0ff", "#ffffff"][i % 5])); c.restore()
def s_sign(c, t, E):                       # 10: HAAR is a signpost, not a wall
    a, b, e = E(10, 0), E(10, .4), E(10, 1); c.save(); q = ease((t - b) / .5); wk = max(0, t - b - .35); cam(c, 1.02, -wk * 26, 0, 0, t, hit(t, a + .45, .25, 10)); dawn(c, t, .7 + .3 * q)
    for i in range(4): c.save(); c.translate(150 + i * 300 + t * 14, 430 + 70 * (i % 2)); [c.drawCircle(dx, dy, r, P("#ffe9cf", .55, blur=16)) for dx, dy, r in ((-60, 6, 40), (0, -10, 58), (64, 8, 44))]; c.restore()
    for h, y, f, s in (("#8d4a74", 1120, 1.1, 60), ("#5b3160", 1260, 1.7, 90)):
        p = skia.Path(); p.moveTo(-500, 3000); [p.lineTo(x, y + s * math.sin(x / 210 * f + y)) for x in range(-500, 1900, 30)]; p.lineTo(1900, 3000); p.close(); c.drawPath(p, P(h))
    p = skia.Path(); p.moveTo(-500, 1490); p.cubicTo(300, 1500, 700, 1470, 1900, 1250); p.lineTo(1900, 3000); p.lineTo(-500, 3000); p.close(); c.drawPath(p, P("#fff", shader=lin((0, 1300), (0, 1900), [col("#3a2145"), col("#140c1e")]))); c.drawPath(p, P("#ffd48a", .6, sw=6))
    gx = lambda x: 1492 - max(0, x - 200) ** 1.6 / 260
    c.drawRect(skia.Rect.MakeXYWH(705, 760, 34, 760), P("#fff", shader=lin((705, 0), (739, 0), [col("#7a4a26"), col("#c98a4a")]))); wob = 5 * math.exp(-max(0, t - b - .4) * 4) * math.sin(t * 26) if t > b + .4 else 0
    c.save(); c.translate(722, 850); c.rotate(lerp(-90, -9, back((t - b) / .5) if t > b else 0) + wob + 1.2 * math.sin(t * 3)); c.drawPath(path([(-230, -85), (190, -85), (300, 0), (190, 85), (-230, 85)]), P("#000000", .35, blur=18)); c.drawPath(path([(-230, -85), (190, -85), (300, 0), (190, 85), (-230, 85)]), P(["#c93426", "#1f9a5c"][int(q > .5)])); c.drawPath(path([(-230, -85), (190, -85), (300, 0), (190, 85), (-230, 85)]), P("#fff3d8", sw=9)); text(c, "HAAR", -10, 52, 140, "#ffffff", shadow=False); c.restore()
    if wk <= 0: man(c, 330, gx(330) - 192, 1.5, dict(torso=-3, head=-14, la=(-8, 4), ra=(8, 20)), face="calm" if t < b else "wow", t=t, light=("#ffd08a", .5, 1))
    else: p, dy = walk(t, 1.2); x = 330 + wk * 150; man(c, x, gx(x) - 192 + dy * .5, 1.5, p, face="happy", t=t, light=("#ffd08a", .5, 1))
    for i in range(6): z = t * 1.0; x = (i * 90 + t * 130) % 1500 - 200; y = 560 + 40 * math.sin(i + t) + i * 14; w = 16 * math.sin(t * 9 + i); c.drawPath(path([(x - 22, y - w), (x, y), (x + 22, y - w)], False), P("#3a2145", sw=5))
    c.restore(); dust(c, t, "#fff0c8", 40)
    if t < b: pop(c, "ROKTI NAHI", 540, 420, 180, t - E(10, .22), "#ffffff", -2, out=b - .12)
    else: pop(c, "RASTA", 540, 400, 170, t - E(10, .58), "#ffffff", -2); pop(c, "BATATI HAI", 540, 570, 170, t - E(10, .72), "#ffd45a", -2)
def s_end(c, t, E):                        # 11-12: the last match is yours + comment + subscribe
    a, g, cm, sb = E(11, 0), E(11, .55), E(12, 0), E(12, .74); u = t - a; sky(c, ["#05060d", "#0d1022", "#04050a"]); c.save(); k = min(1, .5 + u); z = ease((t - cm) / .5); cam(c, 1.25 - .06 * z, 0, 130 * z, 0, t); glow(c, 540, 900, 1000, "#ff8a2a", .3 * k)
    c.drawRect(skia.Rect.MakeLTRB(-900, 1270, 2200, 2600), P("#fff", shader=lin((0, 1270), (0, 1700), [col("#3a261c"), col("#07070c")])))
    for i in range(11): s = 1 if i % 2 else -1; x = 540 + s * (i // 2 + 1) * 104; match(c, x, 1285, 330, True, rot=s * 3, w=20); c.drawLine(x - s * 11, 1275, x - s * 11, 1050, P("#ffa14a", .45 * (1 - (i // 2) / 6), sw=3, blur=1.5))
    match(c, 540, 1285, 400, False, w=24); flame(c, 540, 862, 1.7, t, k)
    for j in range(14): q = (t * .8 + j / 14) % 1; c.drawCircle(540 + 90 * math.sin(j * 5 + q * 4), 830 - q * 560, 4 * (1 - q) + 1, P("#ffc266", 1 - q))
    c.restore(); dust(c, t, a=.5)
    pop(c, "TUMHARI WO", 540, 330, 130, t - E(11, .35), "#ffffff", -2, out=cm); pop(c, "EK GHALTI?", 540, 500, 185, t - g, "#ffb02e", -2, out=cm)
    if t > cm:
        q = t - cm; k = back(q / .35); c.save(); c.translate(500, 420); c.scale(k, k); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-400, -95, 400, 95), 60, 60), P("#f6f3ec")); c.drawCircle(-320, 0, 52, P("#e2a02f")); c.drawCircle(-320, -12, 19, P("#fff3dc")); c.drawOval(skia.Rect.MakeXYWH(-352, 12, 64, 40), P("#fff3dc"))
        s = "Meri ghalti thi..."[:int(cl((q - .3) / 1.3) * 18)]; w = text(c, s, -245, 16, 52, "#1a1f33", f="s", align=0, shadow=False); c.drawRect(skia.Rect.MakeXYWH(-238 + w, -30, 5, 58), P("#1a1f33", 1 if int(t * 3) % 2 else .1)); c.restore()
    if t > sb - .7:
        q = t - sb + .7; k = back(q / .35); tp = q - .85; dn = tp > 0; s = k * (1 - .1 * math.exp(-((tp) / .09) ** 2)); c.save(); c.translate(500, 1400); c.scale(s, s); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-300, -82, 300, 82), 34, 34), P("#6b7080" if dn else "#e62117")); text(c, "SUBSCRIBED" if dn else "SUBSCRIBE", 0, 32, 88, "#ffffff", shadow=False); c.restore()
        fx, fy = lerp(900, 700, ease(q / .8)), lerp(1750, 1450, ease(q / .8)) + (26 * ease(tp / .3) if dn else 0); c.save(); c.translate(fx, fy); c.rotate(-22); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-24, 0, 24, 170), 24, 24), P("#c78a5e")); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-24, 100, 110, 260), 40, 40), P("#c78a5e")); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-13, 7, 13, 38), 11, 11), P("#f0c9a4")); c.drawRect(skia.Rect.MakeLTRB(-20, 230, 112, 420), P("#e2a02f")); c.restore()
SCENES = [(1, s_match), (2, s_exam), (3, s_eleven), (4, s_left), (5, s_night), (6, s_wall), (7, s_same), (8, s_gap), (9, s_fix), (10, s_sign), (11, s_end)]
