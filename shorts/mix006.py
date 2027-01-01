import json, sys
from engine import *
TAKE = json.loads(sys.argv[1]); GAP = {1: .25, 2: .2, 3: .25, 4: .3, 5: .15, 6: .15, 7: .7, 8: .3, 9: .4, 10: .3, 11: .25, 12: .6}
D, E, tot, V = load("006-sab-se-tez-larka", TAKE, GAP); M, S = Bus(tot), Bus(tot)
def organ(m, d, v=.6): t = T(d + .1); f = N(m); return sum(a * np.sin(2 * np.pi * f * r * t + .12 * r * np.sin(2 * np.pi * 6.3 * t)) for r, a in ((.5, .5), (1, 1), (2, .55), (3, .25), (4, .22), (6, .08))) * np.clip(t / .012, 0, 1) * np.clip((d + .1 - t) / .1, 0, 1) * .16 * v
def lead(m, d, v=.6): t = T(d + .1); f = N(m); ph = np.cumsum(f * (1 + .005 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t - .12, 0, 1))) / SR; y = 2 * (ph % 1) - 1 + .7 * (2 * ((ph * 1.006) % 1) - 1); return lp(y, 2600) * np.clip(t / .01, 0, 1) * np.exp(-t * 1.2) * np.clip((d + .1 - t) / .1, 0, 1) * .17 * v
def sbass(m, d=.22, v=.8): t = T(d + .04); f = N(m); ph = np.cumsum(np.full(len(t), f)) / SR; return lp(np.sign(np.sin(2 * np.pi * ph)) + .6 * np.sin(2 * np.pi * ph), 620) * np.exp(-t * 4) * np.clip(t / .004, 0, 1) * np.clip((d + .04 - t) / .04, 0, 1) * .42 * v
def snr(v=.6, s=1): t = T(.14); return (np.sin(2 * np.pi * 196 * t) * np.exp(-t * 28) + lp(hp(np.random.default_rng(s).normal(0, 1, len(t)), 700), 3600) * np.exp(-t * 36) * .8) * v
def tom(f=110, v=.7): t = T(.4); return np.sin(2 * np.pi * np.cumsum(f * (1 + .7 * np.exp(-t * 30))) / SR) * np.exp(-t * 11) * v
def kick(v=.9): t = T(.28); return np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-t * 38)) / SR) * np.exp(-t * 12) * v
def pl(m, d=.9, v=.6): t = T(d); f = N(m); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 9) + .2 * np.sin(2 * np.pi * 5 * f * t) * np.exp(-t * 16)) * np.exp(-t * 4.5) * np.clip(t / .002, 0, 1) * np.clip((d - t) / .05, 0, 1) * .4 * v
def wah(m, v=.6): t = T(.3); f = N(m) * (1 - .22 * t / .3); ph = np.cumsum(f) / SR; return sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, 6)) * np.sin(np.pi * t / .3) ** .7 * .3 * v
def pea(): t = T(.75); f = 2350 + 130 * np.sign(np.sin(2 * np.pi * 27 * t)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip(t / .02, 0, 1) * np.clip((.75 - t) / .08, 0, 1) * .34
EM, CM, G_, D_, AM, BM = (40, 55, 59, 64), (36, 55, 60, 64), (43, 55, 59, 62), (38, 57, 62, 66), (45, 57, 60, 64), (47, 54, 59, 63)
def drive(a, b, Q, bt, mel=None, v=1.0, kit=2, org=True):
    k = a; i = 0
    while k < b - .06:
        q = Q[(i // 16) % len(Q)]; z = i % 16; z % 2 == 0 and M.add(sbass(q[0] + (12 if z in (6, 14) else 0), bt * 1.7, .8 * v), k, 1); kit and z % 4 == 0 and M.add(kick(.8 * v), k, 1)
        if kit > 1: z in (4, 12) and M.add(snr(.55 * v, i), k, 1); z in (7, 10, 15) and M.add(snr(.16 * v, i), k, .9, .3)
        org and z in (0, 6, 12) and [M.add(organ(m + 12, bt * 2.2, .6 * v), k, 1, p) for m, p in zip(q[1:], (-.4, 0, .4))]; M.add(pl(q[1 + (i * 2 + i // 3) % 3] + 24, .5, .3 * v), k, 1, .4 * (-1) ** i); x = mel[i % len(mel)] if mel else 0; x and M.add(lead(x, bt * 2.2, .75 * v), k, 1, .08); k += bt; i += 1
def calm(a, b, n, Q, mel=None, v=1):
    sp = (b - a) / n
    for j in range(n): q = Q[j % len(Q)]; k = a + j * sp; M.add(sbass(q[0], sp * .5, .45 * v), k, 1); [M.add(organ(m, sp * .96, .42 * v), k, 1, p) for m, p in zip(q[1:], (-.3, 0, .3))]; [M.add(pl(q[1 + z % 3] + 12 * (1 + z // 3), 1.2, .6 * v), k + z * sp / 6, 1, -.4 + .16 * z) for z in range(6)]; mel and mel[j % len(mel)] and M.add(lead(mel[j % len(mel)], sp * .7, .4 * v), k + sp * .25, 1)
# 1) hook: race band, hard stop on HAAR GAYA
s1 = E(1, .62); drive(.03, s1 - .12, [EM], .125, [76, 0, 79, 76, 83, 0, 81, 79, 76, 0, 74, 76], 1.0); M.add(taiko(1.3, 50), s1); [M.add(organ(m, .8, 1), s1, 1) for m in (40, 52, 58, 64)]
# 2) Rehan the hero: proud G major
drive(E(2, 0) - .05, E(3, 0) - .1, [G_, D_], .135, [79, 0, 0, 78, 79, 0, 83, 0, 86, 0, 83, 0, 81, 0, 78, 0], .95)
# 3) Hamza last, laughed at, runs anyway
calm(E(3, 0) - .05, E(3, .42), 1, [EM], None, .9); [M.add(wah(m, .9), E(3, .44) + .17 * j, 1, -.3 + .2 * j) for j, m in enumerate((62, 58, 62, 58, 55))]; drive(E(3, .66), E(4, 0) - .1, [CM], .16, None, .7, 1, False); calm(E(4, 0) - .05, E(5, 0) - .2, 3, [EM, CM, AM], [71, 76, 72], .95)
# 4) final: drum line, whistle, full speed, and the heart stops for one second
k = E(5, 0) - .05; e = E(5, .34); n = max(6, int((e - k) / .11)); [M.add(tom([92, 92, 120, 92, 138, 120][j % 6], .45 + .45 * j / n), k + j * (e - k) / n, 1, -.3 + .12 * (j % 6)) for j in range(n)]
mr = [88, 0, 86, 83, 0, 86, 0, 83, 81, 0, 79, 81, 83, 0, 0, 0]; s6 = E(6, .52); drive(E(5, .5), s6 - .03, [EM, CM, G_, D_], .12, mr, 1.05)
k = s6; i = 0
while k < E(7, 0) - .05: M.add(sbass(40 + (i % 4 == 3), .2, .8), k, 1); i % 2 == 0 and M.add(kick(.6), k, 1); k += .2; i += 1
L = E(7, 0) - s6; [M.add(strings(m, L, .2, .1, 1500, 1.2), s6) for m in (52, 55, 58, 64)]
g7 = E(7, .4); [M.add(heart() * 1.1, E(7, 0) + .05 + j * .62, 1) for j in range(int((g7 - E(7, 0)) / .62) + 1)]; drive(g7, E(7, 1) + .05, [EM, CM], .115, [88, 0, 91, 0, 90, 88, 86, 0], 1.12); f7 = E(7, 1) + .1; M.add(taiko(1.4, 55), f7); [M.add(organ(m, .35, 1.0), f7, 1) for m in (43, 55, 59, 62, 67)]
# 5) silence, the question, the open hand
k = E(8, .28); [M.add(pl(m, 1.1, .7), k + .28 * j, 1, .3 * (-1) ** j) for j, m in enumerate((64, 67, 71, 66, 69, 72, 71)) if k + .28 * j < E(9, 0) - .1]; s9 = E(9, .84); calm(E(9, 0) - .05, s9 - .08, 3, [EM, AM, CM], [71, 72, 76], 1.0); [M.add(pl(m, 1.8, 1), s9 + .06 * j, 1, -.3 + .15 * j) for j, m in enumerate((67, 71, 74, 79, 83))]; [M.add(organ(m, max(.3, E(10, 0) - s9 - .15), .7), s9, 1) for m in (43, 59, 62, 67)]
# 6) answer + lesson: slow march that turns into the race band in G
calm(E(10, 0) - .05, E(10, .53) - .05, 2, [CM, D_], [79, 81], 1.0); mw = [83, 0, 86, 0, 91, 0, 90, 86, 88, 0, 86, 83, 86, 0, 81, 0]; drive(E(10, .53), E(11, 0) - .1, [G_, EM], .128, mw, 1.05); a, b = E(11, 0) - .05, E(12, 0) - .1; drive(a, b, [CM, D_, EM, G_], .135, mw, 1.1); [M.add(strings(m, b - a, .2, .3, 2000, 1.0), a) for m in (55, 62, 67)]
drive(E(12, 0), tot - .75, [G_, CM], .15, None, .75, 1); [M.add(organ(m, .6, .8), tot - .7, 1) for m in (43, 55, 59, 62, 67)]; M.add(kick(1), tot - .7, 1); M.add(pl(79, 1.2, 1), tot - .68, 1)
# ---- element sounds: feet, medals, pen, whistle, watch ----
def feet(a, b, gap, v=.7, s=0): [S.add(step(s + j), h, v, .15 * (-1) ** j) for j, h in enumerate(np.arange(a, b, gap))]
feet(.05, E(1, .5), .21); S.add(stamp(), s1, 1); S.add(popp(500), E(2, .05), .6); [S.add(ding(84 + 3 * j), E(2, .58) + .17 * j + .12, .5, -.4 + .4 * j) for j in range(3)]; feet(E(3, 0), E(3, .42), .35, .8, 9); [S.add(popp(300 + 70 * (j % 2)), E(3, .44) + .18 * j, .5) for j in range(3)]; feet(E(3, .66), E(4, 0), .285, .8, 20)
[S.add(scrib(j), h, .6) for j, h in enumerate(np.arange(E(4, .2), E(4, .55), .17))]; S.add(pap(3), E(4, .6), .9); S.add(popp(260), E(4, .64), .5); S.add(wood(), E(5, .08), .8); S.add(pea(), E(5, .36), .75); feet(E(5, .6), E(6, .52), .2, .9, 40); S.add(tick(900), E(6, .68), .9)
[S.add(tick(2300 if j % 2 else 1900), E(7, 0) + .1 * j, .8) for j in range(int((g7 - E(7, 0)) / .1))]; feet(g7, E(7, .72), .17, 1, 60); S.add(pap(8), E(7, .72) + .28, 1); S.add(ding(88), E(7, .72) + .3, .5); feet(E(8, .28), E(8, .5), .2, .8, 80); S.add(popp(430), E(8, .6), .6)
S.add(pap(11), E(9, .28) + .1, 1); S.add(ding(79), E(9, .28) + .14, .35); S.add(stamp(), s9, .7); S.add(popp(480), E(10, .22), .4); feet(E(10, .57), E(11, 0), .2, .8, 90); S.add(tick(700), E(11, .3), 1); S.add(stamp(), E(11, .46), .6); d = (E(12, 0) - E(11, .71)) * .26; [S.add(wood(), E(11, .71) + d * (j + .7), .7) for j in range(3)]
S.add(popp(540), E(12, .03), .5); [S.add(tick(2100), E(12, .35) + .45 + .08 * j, .3) for j in range(15)]; S.add(tick(1300), E(12, .84) + .1, 1.1); S.add(ding(93), E(12, .84) + .15, .4)
finish(D, tot, V, M, S)
