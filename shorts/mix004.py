import json, sys
from engine import *
TAKE = json.loads(sys.argv[1]); GAP = {1: .2, 2: .15, 3: .15, 4: .45, 5: .2, 6: .3, 7: .25, 8: .3, 9: .3, 10: .4, 11: .3, 12: .6}
D, E, tot, V = load("004-500-ka-note", TAKE, GAP); M, S = Bus(tot), Bus(tot)
def ks(m, d=1.4, v=.7, br=.5):      # nylon guitar (plucked string)
    f = N(m); n = int(SR / f); r = np.random.default_rng(m); b = lp(r.uniform(-1, 1, n * 4), 1500 + 3500 * br)[-n:]; L = int(d * SR); o = np.zeros(L); k = 0; cur = b - b.mean()
    while k < L: e = min(n, L - k); o[k:k + e] = cur[:e]; cur = .996 * (.5 * cur + .5 * np.roll(cur, 1)); k += n
    t = T(d)[:L]; return o * np.clip(t / .002, 0, 1) * np.clip((d - t) / .08, 0, 1) * .95 * v
def mar(m, v=.6): t = T(.7); f = N(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .35 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t * 22)) * np.clip(t / .002, 0, 1) * .5 * v
def dhol(lo=True, v=.7): t = T(.4); f = 78 if lo else 210; return np.sin(2 * np.pi * np.cumsum(f * (1 + .8 * np.exp(-t * 40))) / SR) * np.exp(-t * (9 if lo else 17)) * v
def bans(m, d, v=.6): t = T(d + .2); f = N(m); ph = 2 * np.pi * np.cumsum(f * (1 - .02 * np.exp(-t * 14) + .005 * np.sin(2 * np.pi * 5.4 * t) * np.clip(t - .12, 0, 1))) / SR; return (np.sin(ph) + .42 * np.sin(2 * ph) + .12 * np.sin(3 * ph)) * np.clip(t / .05, 0, 1) * np.clip((d + .2 - t) / .2, 0, 1) * .3 * v
def cloth_(): t = T(.14); return lp(np.random.default_rng(8).normal(0, 1, len(t)), 1600) * np.exp(-t * 34) * .8
def thud(): t = T(.45); return np.sin(2 * np.pi * np.cumsum(110 * np.exp(-t * 14) + 55) / SR) * np.exp(-t * 10) + lp(np.random.default_rng(2).normal(0, 1, len(t)), 1800) * np.exp(-t * 50) * .8
def coin(m): t = T(.5); f = N(m); return (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * 1.51 * f * t)) * np.exp(-t * 11) * .3
def groove(a, b, pr, bt, mel=None, v=1.0, drums=True):
    k = a; i = 0
    while k < b - .08:
        q = pr[(i // 8) % len(pr)]; M.add(ks(q[[0, 2, 1, 3, 0, 3, 2, 1][i % 8]] + (0 if i % 4 == 0 else 12 * (q[0] < 48 and i % 4 == 0)), 1.2, .8 * v), k, 1, -.25)
        if i % 2 == 0: M.add(mar(q[1 + (i // 2) % 3] + 12, .7 * v), k, .9, .35)
        if drums: i % 4 == 0 and M.add(dhol(True, .75 * v), k, 1); i % 4 == 3 and M.add(dhol(False, .4 * v), k, .9); i % 8 == 6 and M.add(dhol(False, .5 * v), k, .9)
        if mel and mel[i % len(mel)]: M.add(bans(mel[i % len(mel)], bt * 1.7, .6 * v), k, .9, .1)
        k += bt; i += 1
# 1) school days: playful guitar + marimba in C
C = [(48, 55, 60, 64), (45, 57, 60, 64), (41, 53, 60, 65), (43, 55, 59, 62)]; groove(.05, E(3, .48) - .1, C, .215, [0] * 16 + [76, 0, 79, 0, 81, 79, 76, 0, 77, 0, 76, 74, 72, 0, 74, 0]); groove(E(3, .48) - .1, E(4, 0) - .1, [(45, 57, 60, 64)], .3, None, .7, False)
# 2) anger: short low strings, faster, one hit on CHOR, then silence
s4 = E(4, .92); k = E(4, 0) - .05; i = 0
while k < s4 - .22: M.add(spic([33, 33, 36, 35][i % 4] + 12, 1), k, 1.6); i % 2 == 0 and M.add(dhol(True, .6 + .05 * i), k, 1); k += .19; i += 1
M.add(taiko(1.4, 45), s4, 1.05); [M.add(strings(m, 1.1, .02, .6, 1500, 1.5), s4) for m in (33, 45, 46)]
# 3) losing him, three years: guitar alone, slow, A minor
A = [(45, 60, 64, 69), (41, 57, 60, 65), (48, 60, 64, 67), (43, 59, 62, 67)]
def slow(a, b, n, bars, bar, top):
    sp = (b - a) / n
    for j in range(n): q = bars[j % len(bars)]; [M.add(ks(m, 2.4, .75, .3), a + j * sp + z * sp / 4, .95, -.3 + .2 * z) for z, m in enumerate(q)]; top and M.add(bans(top[j % len(top)], sp * .8, .5), a + j * sp + sp / 2, .8, .2); M.add(strings(q[0], sp, .4, .4, 700, .7), a + j * sp)
slow(E(5, 0) - .05, E(7, 0) - .1, 4, A, 0, [76, 72, 71, 69]); k = E(7, 0); [M.add(mar(m + 12, .7), k + .24 * j, 1, .3 * (-1) ** j) for j, m in enumerate((57, 60, 64, 57, 60, 65, 57, 62, 65, 60, 64, 67)) if k + .24 * j < E(7, .78)]
s7 = E(7, .8); [M.add(mar(m, .9), s7 + .07 * j, 1, -.4 + .2 * j) for j, m in enumerate((72, 76, 79, 84, 88))]; slow(E(8, 0), E(9, 0) - .05, 3, [(45, 60, 64, 71), (41, 57, 60, 67), (38, 57, 60, 65)], 0, [72, 71, 69]); g = E(9, 0); L = E(10, 0) - g - .1; [M.add(strings(m, L, .3, .3, 1500, 1.3), g) for m in (41, 53, 57, 60, 64)]; M.add(taiko(1, 48), E(9, .84), .9)
# 4) run and chai: full band in C, bansuri on top
k = E(10, 0); C2 = [(41, 57, 60, 65), (43, 59, 62, 67), (48, 60, 64, 67), (45, 57, 60, 64)]; mel2 = [84, 0, 83, 81, 79, 0, 76, 79, 81, 0, 79, 77, 76, 0, 74, 0]; s10 = E(10, .87); groove(k, s10 - .35, C2, .19, mel2, 1.05); M.add(ks(60, 2, .9), s10 - .05, 1); M.add(ks(67, 2, .9), s10 + .1, 1); M.add(ks(72, 2, .9), s10 + .25, 1)
a, b = E(11, 0) - .05, E(12, 0) - .1; groove(a, b, C2, .2, mel2, 1.1); k = a; j = 0
while k < b - .2: q = C2[j % 4]; L = min(1.6, b - k); M.add(strings(q[0] - 12, L, .06, .3, 900, 1.6), k); [M.add(strings(m, L, .08, .3, 2200, .9), k, 1, p) for m, p in zip(q[1:], (-.4, .1, .4))]; k += 1.6; j += 1
groove(E(12, 0), tot - .7, C, .24, [0, 0, 0, 0, 76, 0, 79, 0], .8); [M.add(ks(m, 2, .8), tot - .7 + .05 * j, 1) for j, m in enumerate((48, 60, 64, 67, 72))]
# element sounds
S.add(pap(1), .06, 1); S.add(popp(480), E(1, .45), .6); S.add(pap(2), E(2, .2), .9); [S.add(tick(1500), E(2, .5) + .038 * j, .45) for j in range(0, 28, 2)]; S.add(cloth_(), E(2, .76), 1); S.add(popp(300), E(2, .8), .5)
[S.add(popp(420 + 80 * j), E(3, 0) + d, .6) for j, d in enumerate((0, .45, .75))]; S.add(popp(260), E(3, .62), .5); S.add(thud(), E(4, .12), .5); S.add(stamp(), s4, 1.1); [S.add(heart(), h, .8) for h in np.arange(E(5, 0) + .1, E(5, .4) - .3, .9)]; S.add(thud(), E(5, .4) + .35, .9); S.add(pap(9), E(5, .4) + .1, .8); [S.add(step(j), h, .7, -.1) for j, h in enumerate(np.arange(E(5, .76), E(6, 0), .39))]
[S.add(pap(30 + j), E(6, .05) + .13 * j, .8) for j in range(6)]; d = (E(7, 0) - E(6, .52)) * .24; [S.add(popp(360 + 90 * j), E(6, .52) + d * j, .6) for j in range(3)]; d7 = E(7, .5) - E(7, 0); S.add(wood(), E(7, 0) + d7 * .25, .5); S.add(thud(), E(7, 0) + d7 * .8, 1.1); S.add(pap(40), E(7, .52), .9); [S.add(coin(88 + 3 * j), s7 + .09 * j, .7) for j in range(4)]
S.add(pap(41), E(8, 0), .8); [S.add(scrib(j), h, .5) for j, h in enumerate(np.arange(E(8, .3), E(8, .64), .11))]; [S.add(ding(74), E(8, .68) + .62 * j, .3) for j in range(3)]; S.add(pap(42), E(9, .05), .7); S.add(stamp(), E(9, .84), .8)
[S.add(step(50 + j), h, .9, .15 * (-1) ** j) for j, h in enumerate(np.arange(E(10, 0), E(10, .36), .24))]; [S.add(wood(), E(10, .36) + z, .7) for z in (.0, .14)]; S.add(popp(520), s10, .7); S.add(ding(84), s10 + .1, .4); [S.add(coin(84 + j * 2), E(11, 0) + .16 * j, .45, .3 * (-1) ** j) for j in range(7)]; [S.add(coin(96), E(11, .36) + z, .5) for z in (.3, .5)]; S.add(thud(), E(11, .86), .9)
[S.add(pap(60 + j), E(12, 0) + .12 * j, .8) for j in range(4)]; S.add(popp(560), E(12, .3), .5); [S.add(tick(2100), E(12, .3) + .45 + .1 * j, .3) for j in range(11)]; S.add(tick(1300), E(12, .84) + .1, 1.1); S.add(ding(93), E(12, .84) + .15, .4)
finish(D, tot, V, M, S)
