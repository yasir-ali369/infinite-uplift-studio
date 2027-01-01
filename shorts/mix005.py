import json, sys
from engine import *
TAKE = json.loads(sys.argv[1]); GAP = {1: .25, 2: .4, 3: .3, 4: .35, 5: .25, 6: .3, 7: .4, 8: .3, 9: .45, 10: .5, 11: .35, 12: .6}
D, E, tot, V = load("005-boss-ki-call", TAKE, GAP); M, S = Bus(tot), Bus(tot)
def vib(m, d=2.6, v=.7): t = T(d); f = N(m); return (np.sin(2 * np.pi * f * t) + .22 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 7)) * np.exp(-t * 1.5) * (1 + .22 * np.sin(2 * np.pi * 5.2 * t)) * np.clip(t / .003, 0, 1) * np.clip((d - t) / .1, 0, 1) * .36 * v
def ub(m, d=.6, v=.8): t = T(d); f = N(m) * (1 + .012 * np.exp(-t * 30)); ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + .5 * np.sin(2 * ph) * np.exp(-t * 5) + .28 * np.sin(3 * ph) * np.exp(-t * 9)) * np.exp(-t * 3) * np.clip(t / .005, 0, 1) * np.clip((d - t) / .06, 0, 1) * .8 * v
def brass(m, d, v=.6, mute=False):
    t = T(d + .12); f = N(m); ph = np.cumsum(f * (1 - .015 * np.exp(-t * 20) + .004 * np.sin(2 * np.pi * 5 * t) * np.clip(t - .2, 0, 1))) / SR; n = 5 if mute else 12; e = np.clip(t / .035, 0, 1) * (.75 + .25 * np.exp(-t * 5)) * np.clip((d + .12 - t) / .12, 0, 1)
    return sum(np.sin(2 * np.pi * k * ph) * np.exp(-(k - 1) * (.42 if mute else .26 + .25 * (1 - e))) for k in range(1, n + 1)) * e * .17 * v
def rim(v=.5): t = T(.09); return (np.sin(2 * np.pi * 820 * t) + .7 * np.sin(2 * np.pi * 1730 * t)) * np.exp(-t * 62) * v
def kick(v=.8): t = T(.32); return np.sin(2 * np.pi * np.cumsum(48 + 75 * np.exp(-t * 34)) / SR) * np.exp(-t * 10) * v
def clap(v=.5): t = T(.16); g = lp(hp(np.random.default_rng(12).normal(0, 1, len(t)), 900), 2600); return g * (np.exp(-t * 34) + .7 * np.exp(-np.clip(t - .014, 0, 1) * 60) * (t > .014)) * v
def ring(): t = T(.5); return (np.sin(2 * np.pi * 660 * t) + .6 * np.sin(2 * np.pi * 880 * t)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 15 * t))) * np.clip(t / .01, 0, 1) * np.clip((.5 - t) / .03, 0, 1) * .28
def buzz(): t = T(.45); return lp(np.sign(np.sin(2 * np.pi * 105 * t)), 420) * np.clip(t / .02, 0, 1) * np.clip((.45 - t) / .03, 0, 1) * .35
def shut(): t = T(.5); o = np.zeros(len(t)); [o.__iadd__(np.where(t > q, np.sin(2 * np.pi * (300 + 40 * k) * (t - q)) * np.exp(-np.clip(t - q, 0, 9) * 55), 0) * .5) for k, q in enumerate(np.arange(0, .45, .055))]; return o
def steel(): t = T(.9); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((1240, 7), (2130, 10), (3320, 15))) * .28
DM, BB, GM, A7 = (38, 53, 57, 60), (34, 53, 57, 62), (31, 55, 58, 62), (33, 55, 61, 64); F_, C_, DM2, BB2 = (41, 57, 60, 65), (36, 55, 60, 64), (38, 57, 62, 65), (34, 58, 62, 65)
def slow(a, b, n, Q, mel, v=1):
    sp = (b - a) / n
    for j in range(n):
        q = Q[j % len(Q)]; k = a + j * sp; M.add(ub(q[0], 1.1, .8 * v), k, 1); M.add(ub(q[0] + 7, .5, .45 * v), k + sp * .75, 1); [M.add(vib(m, 2.6, .7 * v), k + .05 * z, 1, -.4 + .3 * z) for z, m in enumerate(q[1:])]; M.add(strings(q[1], sp, .5, .5, 800, .7 * v), k); M.add(rim(.3 * v), k + sp / 2, .8, .3)
        mel and mel[j % len(mel)] and [M.add(brass(m, L * sp, .55 * v, True), k + o * sp, 1, .15) for o, L, m in mel[j % len(mel)]]
def jazz(a, b, Q, bt, mel=None, v=1.0, big=True):
    k = a; i = 0
    while k < b - .1:
        q = Q[(i // 8) % len(Q)]; w = [0, 0, 7, 7, 12, 12, 7, 5][i % 8]; i % 2 == 0 and M.add(ub(q[0] + w, bt * 2.1, .85 * v), k, 1); i % 4 == 0 and M.add(kick(.7 * v), k, 1); i % 4 == 2 and M.add(clap(.34 * v), k, 1); i % 8 in (3, 5, 7) and M.add(rim(.3 * v), k, .9, .35)
        if i % 8 in (0, 3): [M.add(vib(m + 12, .9, .6 * v), k, 1, p) for m, p in zip(q[1:], (-.4, 0, .4))]; big and [M.add(brass(m, bt * .9, .5 * v), k, 1, p) for m, p in zip(q[1:], (-.3, 0, .3))]
        x = mel[i % len(mel)] if mel else 0; x and M.add(brass(x, bt * 1.6, .62 * v), k, 1, .1); k += bt; i += 1
# 1) the empty chair: one bass line, then the stab
s1 = E(1, .66); [M.add(ub(m, .7, .9), .05 + j * (s1 - .15) / 6, 1) for j, m in enumerate((38, 41, 45, 44, 43, 41))]; [M.add(rim(.35), .05 + (j + .5) * (s1 - .15) / 6, 1, .3) for j in range(6)]; [M.add(brass(m, .5, 1), s1, 1, p) for m, p in ((50, -.3), (56, 0), (61, .2), (65, .3))]; M.add(taiko(1.2, 52), s1)
# 2) twelve years, the box, the park
s2 = E(2, .76); slow(E(2, 0) - .05, s2 - .1, 2, [DM, BB], [[(.2, .5, 69)], [(0, .35, 70), (.5, .4, 69)]]); M.add(taiko(1.3, 46), s2, 1); [M.add(brass(m, .7, .9), s2, 1) for m in (38, 50, 56, 57)]
slow(E(3, 0), E(5, 0) - .1, 5, [GM, DM, BB, GM, A7], [[(.1, .5, 74), (.65, .3, 72)], [(0, .7, 69)], [(.1, .4, 70), (.55, .4, 74)], [(0, .35, 72), (.5, .4, 70)], [(0, .8, 69)]])
# 3) gold bangles: warm turn to F
s5 = E(5, .74); slow(E(5, 0), s5 - .1, 2, [DM, GM], None, .8); [M.add(vib(m, 3, .9), s5 + .07 * j, 1, -.4 + .14 * j) for j, m in enumerate((65, 69, 72, 77, 81, 84))]; slow(E(6, 0) - .05, E(7, 0) - .05, 2, [F_, BB2], [[(.1, .4, 72), (.55, .4, 77)], [(0, .35, 74), (.5, .45, 76)]], 1.05)
# 4) work: swing band
mA = [77, 0, 76, 74, 0, 72, 74, 0, 76, 0, 72, 69, 0, 72, 0, 0]; jazz(E(7, 0), E(8, 0) - .12, [DM2, BB2, F_, C_], .185, mA, 1.0)
# 5) the night call: low pulse, held notes
k = E(8, 0); i = 0
while k < E(9, .98): M.add(ub([26, 26, 29, 25][(i // 4) % 4] + 12, .35, .7), k, 1); i % 2 and M.add(rim(.22), k, 1, .3); k += .34; i += 1
L = E(9, 0) - E(8, 0); [M.add(strings(m, L, .6, .4, 900, 1.1), E(8, 0)) for m in (50, 53, 56)]; L = E(10, 0) - E(9, 0); [M.add(strings(m, L, .5, .4, 1000, 1.1), E(9, 0)) for m in (46, 53, 58, 62)]; M.add(brass(65, 1.1, .5, True), E(9, .45), 1); M.add(brass(62, 1.4, .5, True), E(9, .72), 1)
# 6) revenge? ... then the answer
s10, e10 = E(10, .82), E(11, 0); k = E(10, 0); i = 0
while k < E(10, .42): M.add(spic(38 + (i % 3 == 0) * 1, 1), k, 1.5); M.add(kick(.5), k, 1) if i % 2 == 0 else None; k += .17; i += 1
[M.add(vib(m, 2.5, .8), E(10, .46) + .3 * j, 1) for j, m in enumerate((65, 69, 72))]; [M.add(brass(m, e10 - s10 - .1, .75), s10, 1, p) for m, p in ((53, -.3), (60, 0), (65, .2), (69, .3))]; [M.add(strings(m, e10 - s10, .05, .4, 2000, 1.1), s10) for m in (41, 57, 60, 65, 72)]; M.add(taiko(1.2, 58), s10)
# 7) lesson: full band in F, last line lighter
mB = [72, 0, 77, 0, 81, 0, 79, 77, 74, 0, 77, 0, 79, 76, 72, 0]; jazz(e10, E(12, 0) - .1, [F_, C_, DM2, BB2], .2, mB, 1.08); [M.add(strings(m, E(12, 0) - e10, .2, .4, 1800, .8), e10) for m in (53, 60, 65)]
jazz(E(12, 0), tot - .75, [F_, DM2, BB2, C_], .235, None, .8, False); [M.add(vib(m, 2, .9), tot - .7 + .05 * j, 1) for j, m in enumerate((53, 60, 65, 69, 77))]; M.add(ub(29, .8, .9), tot - .7, 1)
# ---- element sounds ----
[S.add(tick(900 - 40 * j), .1 + .12 * j * (1 + j * .1), .5) for j in range(7)]; S.add(stamp(), s1, 1.1); S.add(step(1), E(2, .05), .8); d = (E(2, .68) - E(2, .27)) * .62; [S.add(scrib(j), E(2, .27) + d * j / 12, .7) for j in range(12)]; S.add(stamp(), s2, .9)
S.add(wood(), E(3, .22) + .16, .9); S.add(wood(), E(3, .48) + .16, .8); [S.add(step(5 + j), h, .8, .1 * (-1) ** j) for j, h in enumerate(np.arange(E(3, .72), E(4, 0) - .1, .42))]; S.add(wood(), E(4, .1), .4); S.add(pap(4), E(4, .44), .7); S.add(pap(5), E(4, .58), .7); [S.add(popp(1500 + 200 * (j % 3)), E(4, .74) + .33 * j, .18, .4 * (-1) ** j) for j in range(4)]
S.add(steel(), E(5, .26), .8); [S.add(ding(91 + 2 * j), s5 + .1 * j, .45, -.2 + .1 * j) for j in range(5)]; [S.add(scrib(40 + j), h, .5) for j, h in enumerate(np.arange(E(6, .2), E(6, .5), .1))]; S.add(ding(86), E(6, .78), .3)
S.add(shut(), E(7, 0), .9); [S.add(tick(1500 + 90 * (j % 4)), E(7, .3) + .09 * j, .35) for j in range(int((E(7, .56) - E(7, .3)) / .09))]; d = E(7, .82) - E(7, .58); [S.add(wood(), E(7, .58) + d * .8 * (1 - (1 - (j + .6) / 9) ** (1 / 3)), .45) for j in range(9)]; S.add(ding(84), E(7, .86), .4)
[S.add(ring(), E(8, .18) + j * .85, .7) for j in range(int((E(9, 0) - .3 - E(8, .18)) / .85) + 1)]; [S.add(buzz(), E(8, .18) + j * .85, .5) for j in range(2)]; S.add(tick(1200), E(9, 0) - .08, .8); S.add(shut(), E(9, .46), .6); S.add(stamp(), E(9, .58), 1.1)
[S.add(heart(), h, .8) for h in np.arange(E(10, 0) + .1, E(10, .42), .8)]; S.add(popp(400), E(10, .42), .5); S.add(stamp(), s10, .7); S.add(ding(81), s10 + .1, .4); d = (E(11, .42) - e10) / 3; [S.add(tick(800), e10 + d * (j + .85), .9) for j in range(2)]; [S.add(step(20 + j), E(11, .42) + .3 * j, .7) for j in range(3)]; S.add(stamp(), E(11, .88), .8); S.add(ding(88), E(11, .9), .35)
S.add(wood(), E(12, .16), .7); S.add(scrib(77), E(12, .32), .9); S.add(scrib(78), E(12, .32) + .12, .9); S.add(popp(560), E(12, .42), .5); [S.add(tick(2100), E(12, .42) + .45 + .09 * j, .3) for j in range(12)]; S.add(tick(1300), E(12, .84) + .1, 1.1); S.add(ding(93), E(12, .84) + .15, .4)
finish(D, tot, V, M, S)
