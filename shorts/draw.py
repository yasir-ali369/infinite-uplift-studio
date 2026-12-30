"""Vector drawing kit for shorts (skia): people, papers, matches, light, text."""
import math, os
import numpy as np, skia
W, H = 1080, 1920
FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")
_tf = {}
def tf(n):
    if n not in _tf: _tf[n] = skia.Typeface.MakeFromFile(os.path.join(FD, {"t": "Anton-Regular.ttf", "b": "Poppins-Bold.ttf", "s": "Poppins-SemiBold.ttf"}[n]))
    return _tf[n]
def col(h, a=1.0):
    h = h.lstrip("#"); h = h if len(h) == 6 else "".join(q * 2 for q in h); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(max(0, min(1, a)) * 255))
def P(h, a=1.0, sw=None, blur=0, blend=None, shader=None):
    p = skia.Paint(AntiAlias=True, Color=col(h, a))
    if sw: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(sw); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if blend: p.setBlendMode(blend)
    if shader: p.setShader(shader)
    return p
NOW = [0.0]
ADD = skia.BlendMode.kPlus; ATOP = skia.BlendMode.kSrcATop; SCREEN = skia.BlendMode.kScreen
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eo(x): return 1 - (1 - cl(x)) ** 3
def back(x):
    x = cl(x); s = 1.9; return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t
def lin(p0, p1, cs, pos=None): return skia.GradientShader.MakeLinear([p0, p1], cs, pos)
def rad(c0, r, cs, pos=None): return skia.GradientShader.MakeRadial(c0, max(1, r), cs, pos)
def sky(c, stops, pos=None): c.drawRect(skia.Rect.MakeLTRB(-600, -600, W + 600, H + 600), P("#000000", shader=lin((0, 0), (0, H), [col(s) for s in stops], pos)))
def glow(c, x, y, r, h, a=1.0): c.drawCircle(x, y, r, P(h, 1, blend=ADD, shader=rad((x, y), r, [col(h, a), col(h, a * .35), col(h, 0)], [0, .35, 1])))
def path(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
    if close: p.close()
    return p
def text(c, s, x, y, size, h="#ffffff", a=1.0, f="t", align=.5, stroke=0, sh="#000000", rot=0, sc=1.0, shadow=True):
    fo = skia.Font(tf(f), size); w = fo.measureText(s)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    b = skia.TextBlob.MakeFromString(s, fo)
    if shadow: c.drawTextBlob(b, -w * align, size * .06, P("#000000", .55 * a, blur=size * .09))
    if stroke: c.drawTextBlob(b, -w * align, 0, P(sh, a, sw=stroke))
    c.drawTextBlob(b, -w * align, 0, P(h, a)); c.restore(); return w * sc
def pop(c, s, x, y, size, t, h="#ffffff", rot=0, f="t", out=None, stroke=18, sh="#0b0f1e"):
    if t < 0: return
    a = cl(t / .08)
    if out is not None: a *= 1 - ease((NOW[0] - out) / .2)
    if a <= 0: return
    k = 1 + .55 * (1 - eo(t / .2)) + .02 * math.sin(t * 5)
    text(c, s, x, y, size, h, a, f, stroke=stroke, sh=sh, rot=rot, sc=k)
def limb(c, x, y, a1, a2, l1, l2, w, h):
    r1, r2 = math.radians(a1), math.radians(a2)
    kx, ky = x + math.sin(r1) * l1, y + math.cos(r1) * l1; ex, ey = kx + math.sin(r2) * l2, ky + math.cos(r2) * l2
    p = skia.Path(); p.moveTo(x, y); p.quadTo(kx, ky, (kx + ex) / 2, (ky + ey) / 2) if False else (p.lineTo(kx, ky)); p.lineTo(ex, ey)
    c.drawPath(p, P(h, sw=w)); return ex, ey
SK, HR = "#c78a5e", "#17131a"
def shade(h, k):
    h = h.lstrip("#"); return "#" + "".join("%02x" % int(cl(int(h[i:i + 2], 16) * k, 0, 255)) for i in (0, 2, 4))
REST = dict(torso=0, head=0, la=(-8, 2), ra=(8, 14), ll=(-4, -4), rl=(5, 5))
def man(c, x, y, s=1, pose=None, top="#e2a02f", legs="#27324f", mirror=False, face="calm", t=0, view="side", light=None, dark=0, blink=True, sil=None):
    """x,y = hip point (hip is 128*s above the floor when standing)."""
    p = dict(REST); p.update(pose or {})
    c.save(); c.translate(x, y); c.scale(-s if mirror else s, s)
    c.saveLayer(skia.Rect.MakeLTRB(-260, -330, 260, 220), None)
    sk, hr = SK, HR
    if sil: top = legs = sk = hr = sil
    ta = math.radians(p["torso"]); br = math.sin(t * 2.4) * 2
    sx, sy = math.sin(ta) * 92, -math.cos(ta) * (92 + br)
    def shoe(e, a):
        c.save(); c.translate(*e); c.rotate(-a * .5 if abs(a) < 80 else -a + 90)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-15, -10, 32, 15), 11, 11), P(sil or "#eef0f4")); c.drawRect(skia.Rect.MakeLTRB(-13, 9, 30, 15), P(sil or "#b9402f")); c.restore()
    def hand(e): c.drawCircle(*e, 13.5, P(sk))
    # far limbs
    e = limb(c, sx - 6, sy + 16, *p["la"], 52, 48, 27, shade(top, .68) if not sil else sil); hand(e)
    e = limb(c, -7, 0, *p["ll"], 62, 62, 34, shade(legs, .75) if not sil else sil); shoe(e, p["ll"][1])
    e = limb(c, 7, 0, *p["rl"], 62, 62, 36, legs); shoe(e, p["rl"][1])
    # torso
    q = skia.Path(); nx, ny = math.cos(ta), math.sin(ta)
    q.moveTo(-30, 12); q.quadTo(-36, sy * .5, sx - 36 * nx, sy + 16 - 36 * ny); q.quadTo(sx, sy - 16, sx + 36 * nx, sy + 16 + 36 * ny); q.quadTo(38, sy * .45, 32, 12); q.quadTo(0, 24, -30, 12); q.close()
    c.drawPath(q, P(top))
    if not sil:
        c.drawPath(path([(-28, 6), (30, 6), (31, 14), (-30, 14)]), P(shade(top, .7)))
        c.drawCircle(sx - 4, sy + 6, 27, P(shade(top, .8)))           # hood
    # head
    ha = p["torso"] * .5 + p["head"]; hx, hy = sx + math.sin(ta) * 48 + p["head"] * .35, sy - 42 + abs(p["head"]) * .25
    c.drawPath(path([(sx, sy + 6), (hx, hy + 20)], False), P(shade(sk, .8) if not sil else sil, sw=24))
    c.save(); c.translate(hx, hy); c.rotate(ha)
    c.drawOval(skia.Rect.MakeLTRB(-39, -46, 39, 42), P(sk))
    if view == "back":
        c.drawOval(skia.Rect.MakeLTRB(-42, -52, 42, 30), P(hr)); c.drawOval(skia.Rect.MakeLTRB(-47, -10, -33, 14), P(sk)); c.drawOval(skia.Rect.MakeLTRB(33, -10, 47, 14), P(sk))
    else:
        h = skia.Path(); h.moveTo(-40, 14); h.cubicTo(-54, -30, -34, -68, 6, -62); h.cubicTo(40, -62, 50, -34, 38, -16); h.cubicTo(26, -30, 6, -32, -8, -22); h.cubicTo(-18, -16, -22, 0, -24, 16); h.close(); c.drawPath(h, P(hr))
        c.drawOval(skia.Rect.MakeLTRB(-33, -8, -15, 16), P(shade(sk, .9) if not sil else sil))
        if not sil:
            bl = .12 if (blink and (t % 3.1) < .12) or face == "shut" else 1
            for ex in (6, 28):
                if face == "shut" or bl < 1:
                    e = skia.Path(); e.moveTo(ex - 6, 2); e.quadTo(ex, 7, ex + 6, 2); c.drawPath(e, P("#2a1712", sw=3.4))
                else:
                    r = 8.5 if face == "wow" else 6.2
                    c.drawOval(skia.Rect.MakeXYWH(ex - r * .85, -r + 1, r * 1.7, r * 2), P("#fffaf0")); c.drawCircle(ex + 1.8, 1.5, r * .62, P("#1b1010")); c.drawCircle(ex + 3.4, -.8, 1.6, P("#ffffff"))
            bw = {"sad": (-13, -6, -8, -14), "wow": (-22, -22, -22, -22), "angry": (-9, -14, -13, -8)}.get(face, (-13, -14, -14, -13))
            bw = {"sad": (-10, -16, -16, -10), "shut": (-9, -14, -14, -9), "strong": (-15, -11, -11, -15)}.get(face, bw)
            c.drawLine(-1, bw[0], 11, bw[1], P(hr, sw=5)); c.drawLine(22, bw[2], 34, bw[3], P(hr, sw=5))
            n = skia.Path(); n.moveTo(18, 6); n.quadTo(25, 14, 17, 17); c.drawPath(n, P(shade(sk, .72), sw=3.2))
            m = skia.Path()
            if face == "wow": c.drawOval(skia.Rect.MakeXYWH(9, 22, 13, 15), P("#5a2320"))
            else:
                k = {"sad": -6, "shut": -5, "happy": 9, "strong": 3}.get(face, 1); m.moveTo(6, 27 - k * .3); m.quadTo(16, 27 + k, 26, 26 - k * .3)
                if face == "happy": m.close(); c.drawPath(m, P("#ffffff"))
                c.drawPath(m, P("#5a2320", sw=3.4))
    c.restore()
    e = limb(c, sx + 6, sy + 18, *p["ra"], 52, 48, 28, top if sil else shade(top, .9)); hand(e)
    if light and not sil:
        h, a, d = light; c.drawRect(skia.Rect.MakeLTRB(-260, -330, 260, 220), P("#fff", blend=ATOP, shader=lin((-120 * d, 0), (190 * d, 0), [col("#050818", .62), col("#050818", .15), col(h, a)], [0, .55, 1])))
    if dark: c.drawRect(skia.Rect.MakeLTRB(-260, -330, 260, 220), P("#060a1c", dark, blend=ATOP))
    c.restore(); c.restore()
def walk(t, sp=1.0, amp=1.0):
    q = t * 6.2 * sp; a, b = math.sin(q), math.sin(q + math.pi)
    k = lambda s, ph: s * 30 * amp - max(0, math.cos(ph)) * 0 - (24 * amp * max(0, math.sin(ph + 2.2)))
    return dict(ll=(a * 30 * amp, k(a, q)), rl=(b * 30 * amp, k(b, q + math.pi)), la=(b * 28 * amp, b * 28 * amp + 22 * amp), ra=(a * 28 * amp, a * 28 * amp + 22 * amp)), abs(math.cos(q)) * -7 * amp
def mix(a, b, k):
    o = {}
    for q in REST:
        u, v = a.get(q, REST[q]), b.get(q, REST[q]); o[q] = tuple(lerp(i, j, k) for i, j in zip(u, v)) if isinstance(u, tuple) else lerp(u, v, k)
    return o
MX, MY = .74, .665     # where the one mistake (Q7) sits on every paper
def paper(c, cx, cy, w, n=1, rot=0, sc=1, stamp=0, ring=0, wash=0, good=False, a=1, seed=None, shadow=True, writing=1.0):
    h = w * 1.36; c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(sc, sc)
    if a < 1: c.saveLayerAlpha(skia.Rect.MakeLTRB(-w, -h, w, h), int(cl(a) * 255))
    R = skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2)
    if shadow: c.drawRect(R.makeOffset(w * .03, w * .045), P("#000000", .5, blur=w * .04))
    c.drawRect(R, P("#fff", shader=lin((0, -h / 2), (w * .2, h / 2), [col("#fbf5e4"), col("#e9dfc4")])))
    rng = np.random.default_rng(seed or n * 13); u = w / 100
    text(c, f"EXAM {n}", -w / 2 + 8 * u, -h / 2 + 15 * u, 9 * u, "#27324f", f="b", align=0, shadow=False)
    c.drawLine(-w / 2 + 8 * u, -h / 2 + 19 * u, w / 2 - 8 * u, -h / 2 + 19 * u, P("#27324f", .6, sw=.8 * u))
    for q in range(8):
        y = -h / 2 + (27 + q * 12.6) * u; L = rng.uniform(34, 52)
        if (q + 1) / 8 > writing + .001: continue
        text(c, f"Q{q + 1}", -w / 2 + 8 * u, y + 3 * u, 6.4 * u, "#27324f", f="b", align=0, shadow=False)
        for r in range(2):
            c.drawLine(-w / 2 + 22 * u, y + (r * 4.6 - 1) * u, -w / 2 + (22 + L * (1 - .3 * r)) * u, y + (r * 4.6 - 1) * u, P("#5b6584", .75, sw=1.3 * u))
        tx, ty = -w / 2 + MX * w + 8 * u, y + 1 * u
        if q == 5 and not good:
            c.drawLine(tx - 4 * u, ty - 4 * u, tx + 4 * u, ty + 4 * u, P("#d2261f", sw=2.2 * u)); c.drawLine(tx + 4 * u, ty - 4 * u, tx - 4 * u, ty + 4 * u, P("#d2261f", sw=2.2 * u))
        else: c.drawPath(path([(tx - 4 * u, ty), (tx - 1 * u, ty + 3.6 * u), (tx + 5 * u, ty - 4.4 * u)], False), P("#2c9a57", sw=2 * u))
    if wash: c.drawRect(R, P("#070b1d", wash))
    ry = -h / 2 + (27 + 5 * 12.6) * u
    if ring > 0:
        r = skia.Rect.MakeLTRB(-w / 2 + 4 * u, ry - 9 * u, w / 2 - 4 * u, ry + 10 * u)
        for bl, al in ((5 * u, .8), (0, 1)):
            p = P("#ff2d22", al, sw=2.6 * u, blur=bl); q = skia.Path(); q.addArc(r, -160, 359 * cl(ring)); c.drawPath(q, p)
    if stamp > 0:
        k = 1 + 1.6 * (1 - eo(stamp)); c.save(); c.translate(0, -2 * u); c.rotate(-16); c.scale(k, k); al = cl(stamp * 3) * .93; g = "#159a50" if good else "#d2261f"; s = "PASS" if good else "FAIL"
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-34 * u, -16 * u, 34 * u, 16 * u), 4 * u, 4 * u), P(g, al, sw=2.8 * u)); text(c, s, 0, 10.5 * u, 27 * u, g, al, shadow=False); c.restore()
    if a < 1: c.restore()
    c.restore()
def flame(c, x, y, s, t, k=1.0):
    if k <= .02: return
    f = 1 + .08 * math.sin(t * 17) + .06 * math.sin(t * 29 + 1); sw = math.sin(t * 5.3) * 7 + math.sin(t * 11) * 4; s *= k
    glow(c, x, y - 40 * s, 620 * (s ** .6) * f, "#ff7a1c", .30 * k); glow(c, x, y - 40 * s, 230 * s * f, "#ffb14a", .55 * k)
    for sc, h, b in ((1, "#ff6a13", 7), (.74, "#ffb02e", 4), (.42, "#fff3c4", 2)):
        a, hh = 34 * s * sc, 128 * s * sc * f; q = skia.Path(); q.moveTo(x, y + 12 * s); q.cubicTo(x - a * 1.5, y - hh * .2, x - a * .7, y - hh * .55, x + sw * s * sc, y - hh); q.cubicTo(x + a * .8, y - hh * .5, x + a * 1.5, y - hh * .2, x, y + 12 * s); c.drawPath(q, P(h, .95, blur=b * s))
def match(c, x, y, L, burnt, rot=0, w=16):
    c.save(); c.translate(x, y); c.rotate(rot)
    if burnt:
        q = skia.Path(); q.moveTo(0, 0); q.lineTo(0, -L * .52); q.quadTo(2, -L * .74, 13, -L * .86); c.drawPath(q, P("#fff", sw=w, shader=lin((0, 0), (0, -L * .9), [col("#8d6c49"), col("#5b4330"), col("#120e10"), col("#0a090c")], [0, .35, .6, 1]))); c.drawCircle(13, -L * .87, w * .62, P("#0b0a0d"))
    else:
        c.drawLine(0, 0, 0, -L, P("#fff", sw=w, shader=lin((-w / 2, 0), (w / 2, 0), [col("#f0cf9b"), col("#b98a55")]))); c.drawOval(skia.Rect.MakeLTRB(-w * .82, -L - w * 1.5, w * .82, -L + w * 1.1), P("#d63a28")); c.drawOval(skia.Rect.MakeLTRB(-w * .5, -L - w * 1.2, -w * .05, -L - w * .2), P("#ff9a84", .8))
    c.restore()
