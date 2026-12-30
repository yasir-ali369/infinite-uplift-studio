"""Detailed South Asian characters for shorts: bust (close-up), person (full body), hand (close-up).
LOOK = dict(skin, hair, beard(0-1), age(0-1), top, style: kurta|shirt|hoodie|shawl|dupatta, female, glasses, moustache)
FACE = dict(brow(-1 sad..1 angry), lift, open(0-1.3), look(x,y), smile(-1..1), mouth(0-1 open), tear(0-1), blink)"""
import math
import numpy as np, skia
from draw import *
def mixc(a, b, k): a, b = a.lstrip("#"), b.lstrip("#"); return "#" + "".join("%02x" % int(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), k)) for i in (0, 2, 4))
def curve(pts, close=True):
    """Smooth closed/open path through points (Catmull-Rom)."""
    n = len(pts); p = skia.Path(); p.moveTo(*pts[0]); g = (lambda i: pts[i % n]) if close else (lambda i: pts[max(0, min(n - 1, i))])
    for i in range(n if close else n - 1):
        a, b, d, e = g(i - 1), g(i), g(i + 1), g(i + 2); p.cubicTo(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6, d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, *d)
    if close: p.close()
    return p
def clip(c, p): c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True)
def head(c, L, F, t=0, turn=0.0, back=False):
    """Local units: face about 150 wide, skull top -108, chin +108, centre 0,0. turn -1..1."""
    sk = L.get("skin", "#c68a5c"); dk = shade(sk, .72); hr = L.get("hair", "#1a1417"); age = L.get("age", 0); fem = L.get("female"); q = turn * 20
    c.drawOval(skia.Rect.MakeLTRB(-90 - q * .5, -14, -58 - q * .5, 40), P(shade(sk, .84))); c.drawOval(skia.Rect.MakeLTRB(58 - q * .5, -14, 90 - q * .5, 40), P(shade(sk, .84)))
    for s in (-1, 1): e = skia.Path(); e.moveTo(s * 78 - q * .5, -4); e.quadTo(s * 68 - q * .5, 10, s * 76 - q * .5, 28); c.drawPath(e, P(dk, .7, sw=4))
    w = 70 if fem else 76; F0 = curve([(0, -108), (w * .8, -78), (w, -10), (w * .9, 48), (w * .48, 92), (q * .25, 108 if not fem else 104), (-w * .48, 92), (-w * .9, 48), (-w, -10), (-w * .8, -78)])
    if back: c.drawPath(F0, P(sk)); c.drawPath(curve([(0, -120), (82, -80), (86, 0), (70, 62), (0, 76), (-70, 62), (-86, 0), (-82, -80)]), P(hr)); return
    c.drawPath(F0, P("#fff", shader=rad((q + 14, -20), 170, [col(mixc(sk, "#ffffff", .16)), col(sk), col(shade(sk, .74))], [0, .5, 1])))
    clip(c, F0)
    for s in (-1, 1): c.drawCircle(q + s * 42, 34, 26, P("#d0503c", .16, blur=12)); c.drawOval(skia.Rect.MakeXYWH(q + s * 31 - 27, -30, 54, 38), P(shade(sk, .62), .30 + .25 * age, blur=8))
    c.drawPath(path([(q - 14, 60), (q + 14, 60), (q + 9, 70), (q - 9, 70)]), P(shade(sk, .6), .35, blur=5))
    if L.get("beard", 0) > 0:
        b = L["beard"]; bc = L.get("beard_c", hr); B = curve([(-84, -4), (-66, 26), (-48, 40), (q - 26, 44), (q, 40), (q + 26, 44), (48, 40), (66, 26), (84, -4), (84, 130), (-84, 130)]); hole = curve([(q - 27, 62), (q, 55), (q + 27, 62), (q, 79)])
        B.addPath(hole); B.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(B, P(bc, .32 + .6 * b, blur=4 if b < .6 else 2)); r = np.random.default_rng(4)
        for i in range(int(130 * b)): x, y = r.uniform(-72, 72), r.uniform(44, 106); (abs(x - q) > 30 or y > 82) and c.drawLine(x, y, x + x * .05, y + r.uniform(7, 14), P(mixc(bc, "#ffffff", r.uniform(0, .25 + .3 * age)), .5, sw=2))
    if age > .3:
        for k in range(3): e = skia.Path(); e.moveTo(q - 38, -66 + k * 11); e.quadTo(q, -72 + k * 11, q + 38, -66 + k * 11); c.drawPath(e, P(dk, .5 * age, sw=2.6))
        for s in (-1, 1):
            e = skia.Path(); e.moveTo(q + s * 22, 30); e.quadTo(q + s * 42, 48, q + s * 38, 68); c.drawPath(e, P(dk, .75 * age, sw=3.4))
            for k in (-1, 0, 1): c.drawLine(q + s * 60, -8 + k * 2, q + s * 72, -10 + k * 9, P(dk, .7 * age, sw=2.4))
    c.restore()
    op = F.get("open", 1); bl = (t % 3.3) < .13 and F.get("blink", True); op = .06 if bl else op; lx, ly = F.get("look", (0, 0)); br, lf = F.get("brow", 0), F.get("lift", 0)
    for s in (-1, 1):
        ex, ey = q * 1.15 + s * 31, -12; hw, hh = (18.5 if not fem else 19.5), 11.5 * op
        E0 = skia.Path(); E0.moveTo(ex - hw, ey + 2); E0.cubicTo(ex - hw * .5, ey - hh * 1.35, ex + hw * .5, ey - hh * 1.35, ex + hw, ey + 1); E0.cubicTo(ex + hw * .5, ey + hh, ex - hw * .5, ey + hh, ex - hw, ey + 2); E0.close()
        c.drawPath(E0, P("#f7efe6")); clip(c, E0); ix, iy = ex + lx * 8, ey - .5 + ly * 5
        c.drawCircle(ix, iy, 10, P("#fff", shader=rad((ix, iy + 2), 10, [col("#8a5227"), col("#4a2814"), col("#1c0e08")], [0, .6, 1]))); c.drawCircle(ix, iy, 4.6, P("#080405")); c.drawCircle(ix + 3.6, iy - 3.8, 2.7, P("#ffffff")); c.drawCircle(ix - 3, iy + 3.6, 1.3, P("#ffffff", .7)); c.drawRect(skia.Rect.MakeLTRB(ex - 24, ey - 22, ex + 24, ey - hh * .55), P("#000000", .28, blur=4)); c.restore()
        u = skia.Path(); u.moveTo(ex - hw - 1, ey + 2); u.cubicTo(ex - hw * .5, ey - hh * 1.4, ex + hw * .5, ey - hh * 1.4, ex + hw + 2, ey + 1); c.drawPath(u, P("#160d0d", sw=5 if fem else 4)); u.offset(0, -8); c.drawPath(u, P(dk, .6, sw=2.4))
        if fem: c.drawLine(ex + s * hw, ey, ex + s * (hw + 8), ey - 6, P("#160d0d", sw=4))
        if age > .3 or F.get("tired"): u = skia.Path(); u.moveTo(ex - 14, ey + 15); u.quadTo(ex, ey + 23, ex + 15, ey + 14); c.drawPath(u, P(dk, .7, sw=2.6))
        by = -39 - lf * 9; inn, out = br * 9 - 5, -br * 5 + 3                # brow: + = angry (inner end down)
        xi, xo = ex - s * 19, ex + s * 21; r = np.random.default_rng(7)
        bc = L.get("brow_c", hr)
        for k in range(15): v = k / 14; bx, yy = lerp(xi, xo, v), by + lerp(inn, out, v) - 5 * math.sin(v * 3.14); c.drawLine(bx - s * 4, yy + 3.4 * (1 - v * .6), bx + s * 5, yy - 2.8 * (1 - v * .5), P(bc, .95, sw=4.6 if not fem else 3))
        if L.get("glasses"): c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(ex - 27, ey - 20, 54, 42), 15, 15), P("#201a1c", sw=5)); c.drawLine(ex - 14, ey - 12, ex + 2, ey - 16, P("#ffffff", .5, sw=4))
        tr = F.get("tear", 0)
        if tr > 0:
            c.drawPath(E0, P("#bfe6ff", .13)); z = (t * .42 + (.5 if s > 0 else 0)) % 1; ty = ey + 12 + z * 78; c.drawLine(ex + s * 4, ey + 10, ex + s * 7, ty, P("#cfeaff", .32 * tr, sw=2.6)); c.drawCircle(ex + s * 7, ty, 4.4, P("#d9f1ff", tr)); c.drawCircle(ex + s * 7 - 1.4, ty - 1.4, 1.5, P("#ffffff", tr))
    if L.get("glasses"): c.drawLine(q * 1.15 - 5, -14, q * 1.15 + 5, -14, P("#201a1c", sw=5))
    nx = q * 1.5; n = skia.Path(); n.moveTo(nx - 5, -20); n.cubicTo(nx - 7, 4, nx - 15, 16, nx - 15, 24); n.cubicTo(nx - 12, 32, nx - 4, 30, nx, 33); n.cubicTo(nx + 5, 30, nx + 13, 32, nx + 15, 24); c.drawPath(n, P(dk, .9, sw=3.6)); c.drawLine(nx + 3, -12, nx + 4, 17, P("#ffffff", .22, sw=6, blur=3)); [c.drawOval(skia.Rect.MakeXYWH(nx + a - 4, 26, 8, 4.5), P("#3a1a12", .75)) for a in (-7, 7)]
    if L.get("moustache") or L.get("beard", 0) > .5: c.drawPath(curve([(q - 33, 50), (q - 16, 40), (q, 43), (q + 16, 40), (q + 33, 50), (q + 14, 51), (q, 49), (q - 14, 51)]), P(L.get("beard_c", hr)))
    sm, mo = F.get("smile", 0), F.get("mouth", 0); mx, my = q * 1.25, 62; mw = 25 + 6 * abs(sm)
    top = skia.Path(); top.moveTo(mx - mw, my - sm * 7); top.quadTo(mx, my + sm * 8 - 2, mx + mw, my - sm * 7); lip = "#b0564c" if fem else mixc(sk, "#8d3b34", .55)
    if mo > .05 or sm > .6:
        o = max(mo, .35 if sm > .6 else 0) * 26; M = skia.Path(); M.moveTo(mx - mw, my - sm * 7); M.quadTo(mx, my + sm * 6 - 3, mx + mw, my - sm * 7); M.quadTo(mx, my + sm * 8 + o * 1.7, mx - mw, my - sm * 7); M.close(); c.drawPath(M, P("#4a1518")); clip(c, M); c.drawRect(skia.Rect.MakeLTRB(mx - 30, my - 14, mx + 30, my + 1.5 + sm * 4), P("#fbf6ee")); c.drawOval(skia.Rect.MakeXYWH(mx - 14, my + o * .55, 28, 18), P("#c4605a")); c.restore(); c.drawPath(M, P(lip, sw=5))
    else: c.drawPath(top, P("#5d2620", sw=4.6)); l = skia.Path(); l.moveTo(mx - 14, my + 9); l.quadTo(mx, my + 14, mx + 14, my + 9); c.drawPath(l, P(lip, .8, sw=5))
    # hair
    st = L.get("hstyle", "short"); hs = mixc(hr, "#ffffff", .22)
    if st == "cover":                       # dupatta over the head
        d = L["top"]; c.drawPath(curve([(0, -132), (74, -112), (104, -30), (108, 70), (92, 150), (66, 150), (74, 60), (66, -30), (40, -78), (0, -90), (-40, -78), (-66, -30), (-74, 60), (-66, 150), (-92, 150), (-108, 70), (-104, -30), (-74, -112)]), P("#fff", shader=lin((-100, 0), (100, 0), [col(shade(d, .62)), col(d), col(mixc(d, "#ffffff", .22))])))
        c.drawPath(curve([(0, -90), (40, -78), (62, -36), (52, -52), (20, -72), (0, -68), (-20, -72), (-52, -52), (-62, -36), (-40, -78)]), P(hr)); [c.drawLine(k * 5, -88, k * 8, -70 + abs(k) * 3, P(hs, .25, sw=2)) for k in range(-5, 6)]
        for s in (-1, 1): e = skia.Path(); e.moveTo(s * 50, -112); e.quadTo(s * 92, -40, s * 84, 90); c.drawPath(e, P(shade(d, .55), .6, sw=4)); e.offset(-s * 13, 6); c.drawPath(e, P("#f1cf7a", .9, sw=3.4))
    elif st != "bald":
        hp = {"short": [(-79, 6), (-88, -50), (-62, -112), (-6, -134), (56, -122), (88, -66), (80, 6), (72, -34), (52, -66), (16, -62), (-26, -78), (-62, -54), (-71, -24)], "side": [(-79, 10), (-90, -50), (-66, -112), (-4, -142), (66, -126), (94, -70), (80, 8), (72, -30), (58, -70), (6, -84), (-52, -60), (-71, -22)], "messy": [(-80, 8), (-96, -44), (-78, -106), (-34, -128), (-8, -148), (26, -126), (66, -132), (84, -92), (98, -52), (80, 6), (70, -36), (44, -52), (22, -44), (-6, -66), (-34, -48), (-60, -58), (-72, -24)], "long": [(-84, 120), (-98, 20), (-92, -62), (-56, -124), (0, -138), (56, -124), (92, -62), (98, 20), (84, 120), (66, 90), (72, 0), (52, -60), (0, -88), (-52, -60), (-72, 0), (-66, 90)]}[st]
        H = curve(hp); c.drawPath(H, P("#fff", shader=lin((-60, -130), (70, 20), [col(mixc(hr, "#ffffff", .13)), col(hr), col(shade(hr, .7))]))); clip(c, H); r = np.random.default_rng(11)
        for k in range(46): x = r.uniform(-88, 88); e = skia.Path(); e.moveTo(x * .5, -140); e.quadTo(x * 1.05, -104, x * 1.12 + 8, -30 + r.uniform(-20, 40)); c.drawPath(e, P(hs if r.random() < .6 else shade(hr, .5), .34, sw=r.uniform(1.4, 3)))
        if age > .5: [c.drawLine(s * 80, -40 + k * 8, s * 72, -14 + k * 8, P("#d8d4cf", .8, sw=3)) for s in (-1, 1) for k in range(5)]
        c.restore()
def cloth(c, sh, h, seed=1, n=9, box=(-260, 80, 260, 520)):
    c.drawPath(sh, P("#fff", shader=lin((box[0], 0), (box[2], 0), [col(shade(h, .55)), col(h), col(mixc(h, "#ffffff", .18)), col(shade(h, .72))], [0, .4, .62, 1]))); clip(c, sh); r = np.random.default_rng(seed)
    for k in range(n): x = r.uniform(box[0], box[2]); y = r.uniform(box[1], box[3]); e = skia.Path(); e.moveTo(x, y); e.quadTo(x + r.uniform(-30, 30), y + 60, x + r.uniform(-50, 50), y + r.uniform(100, 170)); c.drawPath(e, P("#000000", .20, sw=r.uniform(5, 13), blur=4)); e.offset(8, 0); c.drawPath(e, P("#ffffff", .10, sw=4, blur=2))
    c.restore()
def bust(c, x, y, s, t, L, F, turn=0, tilt=0, light=None, dark=0, back=False):
    """x,y = face centre."""
    c.save(); c.translate(x, y + 2.5 * math.sin(t * 2.1) * s); c.scale(s, s); c.saveLayer(skia.Rect.MakeLTRB(-330, -260, 330, 700), None); top = L["top"]; sk = L.get("skin", "#c68a5c"); st = L.get("style", "shirt")
    c.drawPath(curve([(-34, 60), (34, 60), (40, 150), (60, 176), (-60, 176), (-40, 150)]), P("#fff", shader=lin((0, 80), (0, 170), [col(shade(sk, .55)), col(shade(sk, .85))])))
    B = curve([(-52, 138), (-150, 172), (-218, 236), (-246, 420), (-250, 720), (250, 720), (246, 420), (218, 236), (150, 172), (52, 138), (0, 178)]); cloth(c, B, top, 3)
    if st == "kurta": c.drawPath(path([(-9, 172), (9, 172), (9, 400), (-9, 400)]), P(shade(top, .7))); c.drawPath(curve([(-56, 136), (-40, 160), (0, 184), (40, 160), (56, 136), (46, 176), (0, 200), (-46, 176)]), P(mixc(top, "#ffffff", .25))); [c.drawCircle(0, 212 + k * 44, 6, P("#f1e6cc")) for k in range(4)]
    elif st == "shirt": [c.drawPath(path([(z * 4, 186), (z * 58, 126), (z * 86, 172), (z * 40, 232)]), P(mixc(top, "#ffffff", .22))) for z in (-1, 1)]; c.drawLine(0, 190, 0, 700, P(shade(top, .6), sw=5)); [c.drawCircle(9, 250 + k * 66, 6, P("#f6f2e8")) for k in range(4)]
    elif st == "hoodie": c.drawPath(curve([(-70, 130), (-104, 170), (-40, 214), (0, 222), (40, 214), (104, 170), (70, 130), (44, 176), (0, 190), (-44, 176)]), P(shade(top, .75))); [c.drawLine(z * 20, 210, z * 24, 310, P("#f3efe6", sw=7)) for z in (-1, 1)]
    if st in ("shawl", "dupatta"): d = L.get("shawl", mixc(top, "#ffffff", .15)); S = curve([(-88, 116), (-214, 208), (-262, 420), (-262, 720), (-60, 720), (30, 420), (150, 250), (96, 130), (20, 226)]); cloth(c, S, d, 6); e = skia.Path(); e.moveTo(-60, 720); e.quadTo(30, 420, 150, 250); c.drawPath(e, P("#f1cf7a", .9, sw=7))
    c.save(); c.translate(0, 60); c.rotate(tilt); c.translate(0, -60); c.drawOval(skia.Rect.MakeLTRB(-52, 74, 52, 136), P("#000000", .3, blur=10)); head(c, L, F, t, turn, back); c.restore()
    if light: h, a, d = light; c.drawRect(skia.Rect.MakeLTRB(-330, -260, 330, 700), P("#fff", blend=ATOP, shader=lin((-150 * d, 0), (170 * d, 0), [col("#04060f", .6), col("#04060f", .1), col(h, 0), col(h, a)], [0, .42, .6, 1])))
    if dark: c.drawRect(skia.Rect.MakeLTRB(-330, -260, 330, 700), P("#04060f", dark, blend=ATOP))
    c.restore(); c.restore()
def tube(c, pts, w, h):
    """Sleeve / trouser leg: one smooth tapered tube with a soft highlight."""
    for (p, q), (wa, wb) in zip(zip(pts, pts[1:]), w):
        an = math.atan2(q[1] - p[1], q[0] - p[0]) + math.pi / 2; u, v = math.cos(an), math.sin(an); c.drawPath(path([(p[0] + u * wa, p[1] + v * wa), (q[0] + u * wb, q[1] + v * wb), (q[0] - u * wb, q[1] - v * wb), (p[0] - u * wa, p[1] - v * wa)]), P(h)); c.drawCircle(*p, wa, P(h)); c.drawCircle(*q, wb, P(h))
    m = path(pts, False); m.offset(w[0][0] * .3, 0); c.drawPath(m, P("#ffffff", .16, sw=w[0][1] * .7, blur=5)); m.offset(-w[0][0] * .85, 0); c.drawPath(m, P("#000000", .30, sw=w[0][1] * .7, blur=6)); k = pts[1]; [c.drawLine(k[0] - 14, k[1] + d, k[0] + 9, k[1] + d - 5, P("#000000", .28, sw=3, blur=1.5)) for d in (-9, 3)]
def person(c, x, y, s, t, L, F, pose=None, turn=.5, back=False, light=None, dark=0, sil=None, mirror=False, sit=False):
    """Full body, x,y = feet (hips when sit=True). Pose angles as in draw.man: la ra ll rl torso head."""
    p = dict(REST); p.update(pose or {}); top, leg, sk = L["top"], L.get("legs", "#2a2f45"), L.get("skin", "#c68a5c"); c.save(); c.translate(x, y); c.scale(-s if mirror else s, s); c.saveLayer(skia.Rect.MakeLTRB(-420, -640, 420, 260), None)
    if not sit: c.translate(0, -236)
    ta = math.radians(p["torso"]); br = 2 * math.sin(t * 2.2); S = (math.sin(ta) * 168, -math.cos(ta) * (168 + br)); J = lambda o, a, l: (o[0] + math.sin(math.radians(a)) * l, o[1] + math.cos(math.radians(a)) * l)
    def leg_(o, a, k): kn = J(o, a[0], 112); f = J(kn, a[1], 108); tube(c, [o, kn, f], [(32, 24), (24, 18)], shade(leg, k)); c.save(); c.translate(*f); c.rotate(-a[1] * .5); c.drawPath(curve([(-22, -8), (10, -14), (46, 4), (54, 18), (-24, 18)]), P(L.get("shoe", "#3a2418"))); c.drawRect(skia.Rect.MakeLTRB(-22, 14, 52, 20), P("#120c0a")); c.restore()
    def arm(o, a, k): el = J(o, a[0], 88); f = J(el, a[1], 80); tube(c, [o, el, f], [(25, 20), (20, 16)], shade(top, k)); g = J(f, a[1], 15); c.save(); c.translate(*g); c.rotate(-a[1]); c.drawPath(curve([(-12, -14), (12, -14), (15, 6), (9, 26), (-9, 26), (-14, 8)]), P(sk)); c.drawLine(12, -4, 20, 10, P(sk, sw=8)); [c.drawLine(q, 12, q, 24, P(shade(sk, .7), sw=2)) for q in (-4, 3)]; c.restore()
    arm((S[0] - 26, S[1] + 26), p["la"], .68); leg_((-14, 0), p["ll"], .72); leg_((14, 0), p["rl"], 1)
    k = L.get("style") in ("kurta", "shawl", "dupatta"); n = (math.cos(ta), math.sin(ta)); hem = [(56, 96), (-58, 96)] if k and not sit else [(48, 26), (-48, 26)]
    B = curve([(S[0], S[1] - 6), (S[0] + 58 * n[0], S[1] + 18 + 58 * n[1]), (S[0] * .4 + 54, S[1] * .45), *hem, (S[0] * .4 - 54, S[1] * .45), (S[0] - 58 * n[0], S[1] + 18 - 58 * n[1])]); cloth(c, B, top, 5, 5, (-70, -170, 70, 60))
    if k: c.drawLine(S[0] + 6, S[1] + 20, S[0] * .5 + 8, -70, P(shade(top, .6), sw=5))
    c.save(); c.translate(S[0] + math.sin(ta) * 40, S[1] - 62); c.rotate(p["torso"] * .5 + p["head"]); c.scale(.74, .74); c.drawRect(skia.Rect.MakeLTRB(-26, 60, 26, 112), P(shade(sk, .72))); head(c, L, F, t, turn, back); c.restore()
    if L.get("style") in ("shawl", "dupatta"): cloth(c, curve([(S[0] - 62, S[1] + 6), (S[0] + 20, S[1] + 26), (S[0] + 60, S[1] + 10), (30, -40), (-40, 60), (-74, 40)]), L.get("shawl", mixc(top, "#ffffff", .2)), 8, 3, (-70, -170, 70, 20))
    arm((S[0] + 30, S[1] + 28), p["ra"], .95)
    R = skia.Rect.MakeLTRB(-420, -640, 420, 520)
    if sil: c.drawRect(R, P(sil, 1, blend=ATOP))
    if light: h, a, d = light; c.drawRect(R, P("#fff", blend=ATOP, shader=lin((-110 * d, 0), (150 * d, 0), [col("#04060f", .6), col("#04060f", .1), col(h, 0), col(h, a)], [0, .42, .6, 1])))
    if dark: c.drawRect(R, P("#04060f", dark, blend=ATOP))
    c.restore(); c.restore()
def hand(c, x, y, s, rot, L, kind="hold", t=0, mirror=False):
    """Big close-up right hand, wrist at 0,0, fingers go up (-y). kind: hold | point | open | fist"""
    sk = L.get("skin", "#c68a5c"); dk = shade(sk, .66); c.save(); c.translate(x, y); c.rotate(rot); c.scale(-s if mirror else s, s); g = lambda: P("#fff", shader=lin((-70, 0), (80, 0), [col(shade(sk, .7)), col(sk), col(mixc(sk, "#ffffff", .2))]))
    cloth(c, path([(-66, 70), (66, 70), (120, 1300), (-120, 1300)]), L["top"], 2, 6, (-90, 90, 90, 560)); c.drawPath(path([(-70, 62), (70, 62), (72, 104), (-72, 104)]), P(shade(L["top"], .7))); c.drawPath(curve([(-46, 80), (-50, 10), (-66, -60), (-56, -112), (56, -112), (64, -50), (50, 10), (46, 80)]), g())
    def fing(x0, y0, a, l1, l2, a2, w):
        r1, r2 = math.radians(a), math.radians(a2); m = (x0 + math.sin(r1) * l1, y0 - math.cos(r1) * l1); e = (m[0] + math.sin(r2) * l2, m[1] - math.cos(r2) * l2); q = path([(x0, y0), m, e], False); c.drawPath(q, P(dk, sw=w + 4)); c.drawPath(q, P(sk, sw=w)); c.drawCircle(m[0], m[1], w * .32, P(dk, .35, blur=3)); c.save(); c.translate(*e); c.rotate(a2); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w * .27, -w * .42, w * .54, w * .56), 6, 6), P("#f0c9ae")); c.restore()
    if kind == "open": [fing(-44 + k * 30, -104, -14 + k * 9, 66 - abs(k - 1.4) * 9, 54, -12 + k * 9, 27) for k in range(4)]; fing(54, -34, 52, 56, 44, 40, 29)
    elif kind == "point": fing(-42, -104, -8, 92, 74, -5, 28); [fing(-12 + k * 27, -102, 4, 42, 34, 170, 27) for k in range(3)]; fing(50, -40, -10, 50, 46, -46, 28)
    elif kind == "hold": fing(-44, -100, 16, 72, 58, 46, 28); fing(-14, -106, 14, 64, 56, 52, 28); [fing(16 + k * 24, -100, 10, 42, 40, 150, 26) for k in range(2)]; fing(52, -34, 16, 62, 60, -14, 30)
    else: [fing(-42 + k * 28, -92, 2, 40, 36, 176, 29) for k in range(4)]; fing(52, -40, -30, 46, 50, -72, 30)
    c.restore()
