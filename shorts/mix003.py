import json, sys
from engine import *
TAKE = json.loads(sys.argv[1]); GAP = {1: .3, 2: .25, 3: .3, 4: .3, 5: .25, 6: .3, 7: .6, 8: .45, 9: .45, 10: .5, 11: .4, 12: .8}
D, E, tot, V = load("003-papa-ka-jhoot", TAKE, GAP); M, S = Bus(tot), Bus(tot)
def ep(m, d=1.8, v=.7):             # warm electric piano (soft FM)
    t = T(d); f = N(m); return np.sin(2 * np.pi * f * t + 1.5 * v * np.exp(-t * 5) * np.sin(2 * np.pi * f * t) + .5 * np.exp(-t * 14) * np.sin(2 * np.pi * 7 * f * t)) * np.exp(-t * 1.9) * np.clip(t / .004, 0, 1) * np.clip((d - t) / .1, 0, 1) * (1 + .12 * np.sin(2 * np.pi * 4.6 * t)) * .42 * v
def bass(m, d=.5, v=.8): t = T(d); f = N(m); return (np.sin(2 * np.pi * f * t) + .45 * np.sin(4 * np.pi * f * t) + .2 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 3.4) * np.clip(t / .006, 0, 1) * np.clip((d - t) / .05, 0, 1) * .7 * v
def drop(k): t = T(.12); f = 900 + 160 * (k * 7 % 9); return np.sin(2 * np.pi * np.cumsum(f * (1 + .7 * t / .12)) / SR) * np.exp(-t * 46) * .4
def splash(k): t = T(.2); return lp(np.random.default_rng(k).normal(0, 1, len(t)), 900) * np.exp(-t * 26) * 1.1 + np.sin(2 * np.pi * np.cumsum(260 + 500 * t) / SR) * np.exp(-t * 30) * .4
def slam(): t = T(.7); return np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 18) + 48) / SR) * np.exp(-t * 8) * 1.2 + lp(np.random.default_rng(6).normal(0, 1, len(t)), 1300) * np.exp(-t * 38)
def chime(m): t = T(1.5); f = N(m); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 2 * f * t) + .18 * np.sin(2 * np.pi * 4.1 * f * t) * np.exp(-t * 6)) * np.exp(-t * 2.6) * np.clip(t / .003, 0, 1) * .5
def flute(m, d, v=.6): t = T(d + .25); f = N(m); ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5.1 * t) * np.clip(t - .15, 0, 1))) / SR; return (np.sin(ph) + .3 * np.sin(2 * ph) + .1 * np.sin(3 * ph)) * np.clip(t / .07, 0, 1) * np.clip((d + .25 - t) / .25, 0, 1) * .3 * v
# 1) night groove in G minor: walking bass + electric piano on the off beat, a small secret-like tune
pr = [(43, 58, 62, 65), (39, 58, 63, 67), (46, 58, 62, 65), (45, 57, 60, 66)]; tune = [70, 0, 74, 72, 70, 0, 67, 0, 70, 0, 75, 74, 72, 0, 69, 0]; k = .05; i = 0; b = .30; end = E(6, .15)
while k < end - .1:
    q = pr[(i // 8) % 4]; x = k / end
    if i % 2 == 0: M.add(bass(q[0] + [0, 7, 12, 7][(i // 2) % 4], .5, .9), k, 1)
    if i % 4 in (1, 3): [M.add(ep(m, .7, .5), k, .7, p) for m, p in zip(q[1:], (-.4, 0, .4))]
    if tune[i % 16] and i >= 16: M.add(flute(tune[i % 16], b * 1.5, .5), k, .8, .25)
    if i % 8 == 0: M.add(taiko(.45, 70), k, .8)
    if i % 8 == 6: M.add(wood(), k, .28, -.2)
    if E(3, 0) < k < E(4, 0): M.add(spic(q[0] + 12, .9), k, 1.4)
    k += b; i += 1
# 2) the door: everything stops, one held note, heart
g = E(6, .15); L = E(7, .45) - g; [M.add(strings(m, L, .8, .3, 1300, 1.3), g) for m in (43, 55, 58)]; [M.add(spic(43 + 12 * (j % 2), .5 + j * .06), g + .3 * j, 1.3) for j in range(int(L / .3))]; [S.add(heart(), h, .9) for h in np.arange(E(7, 0) - .1, E(7, .7), .75)]
s7 = E(7, .72); M.add(taiko(1.3, 46), s7, 1); [M.add(strings(m, E(8, .3) - s7, .04, .8, 1700, 1.5), s7) for m in (39, 51, 58, 67)]
# 3) Sir, aapka order: piano alone
seq = [(39, 67, 70), (46, 65, 70), (41, 65, 69), (43, 62, 70), (39, 63, 67), (41, 60, 69)]; k = E(8, .25); sp = (E(10, 0) - .1 - k) / 6
for a, m, n in seq: M.add(piano(a, 4, .5), k, .9); M.add(piano(m, 3.4, .5), k + sp * .33, .9, -.2); M.add(piano(n, 3.4, .55), k + sp * .66, .9, .25); k += sp
[M.add(strings(m, E(10, 0) - E(9, 0), 1, .4, 1000, .8), E(9, 0)) for m in (51, 58)]
# 4) he runs: B flat major, full strings, drums at running speed
ch = [(46, 58, 62, 65), (41, 57, 60, 65), (43, 58, 62, 67), (39, 58, 63, 67)]; mel = [77, 79, 82, 81, 79, 77, 74, 77, 79, 82, 84, 82, 86, 84, 82, 79]; k = E(10, 0); i = 0; bt = .36; en = E(12, 0) - .1
while k < en - .1:
    q = ch[(i // 4) % 4]; v = .7 + .3 * min(1, i / 8)
    if i % 4 == 0: L = min(bt * 4, en - k); M.add(strings(q[0] - 12, L, .05, .4, 900, 1.9 * v), k); [M.add(strings(m, L, .07, .4, 2400, 1.05 * v), k, 1, p) for m, p in zip(q[1:], (-.4, .1, .4))]
    M.add(strings(mel[i % 16], bt, .04, .25, 3400, 1.1 * v), k, 1, .15); M.add(ep(q[1 + i % 3] + 12, .8, .6), k + bt / 2, .8, -.3); M.add(taiko([1, .4, .8, .5][i % 4] * v, 64), k, .95); i % 2 and M.add(taiko(.3, 120), k + bt / 2, .7); k += bt; i += 1
k = E(12, 0); sp = (tot - k) / 5
for j, q in enumerate(((46, 62, 65, 70), (43, 62, 67, 70), (39, 63, 67, 70), (41, 60, 65, 69), (46, 62, 65, 74))): [M.add(ep(m, 2.4, .6), k + z * sp / 4, .9, -.3 + .2 * z) for z, m in enumerate(q)]; [M.add(strings(m, sp, .4, .5, 1200, .6), k) for m in q[:2]]; M.add(bass(q[0], .9, .7), k); k += sp
# element sounds
r = np.random.default_rng(2)
S.add(popp(300), .05, .5); S.add(popp(430), .13, .5); S.add(popp(260), E(1, .56), .8); [S.add(step(j), h, .8, .2 * (-1) ** j) for j, h in enumerate(np.arange(E(2, 0), E(2, .36), .48))]; [S.add(drop(j), h, .35, r.uniform(-.8, .8)) for j, h in enumerate(np.arange(E(2, 0), E(2, .36), .11))]
[S.add(tick(1500 + 300 * (j % 2)), h, .5, -.4) for j, h in enumerate(np.arange(E(2, .36), E(2, .66), .3))]; [S.add(popp(420 + 70 * j), E(2, .66) + .18 * j, .5) for j in range(3)]
S.add(slam(), E(3, .6), 1.1); S.add(pap(3), E(4, .4) + .36, 1); S.add(stamp(), E(4, .4) + .40, .5); [S.add(popp(500 + 80 * (j % 3)), E(5, 0) + .22 * j, .3, .3 * (-1) ** j) for j in range(5)]; S.add(tick(1300), E(5, .72), 1.1); S.add(ding(86), E(5, .74), .35)
db = E(6, 0) + .18; S.add(chime(79), db, .9); S.add(chime(75), db + .42, .9); S.add(wood(), E(6, .2), .8); S.add(wood(), E(6, .2) + .3, .5); [S.add(drop(j + 3), h, .35, r.uniform(-.8, .8)) for j, h in enumerate(np.arange(E(6, .52), E(7, .45), .13))]
S.add(stamp(), s7, .9); S.add(pap(12), E(8, .38), .7); S.add(pap(13), E(8, .6), .5); [S.add(step(20 + j), h, .5, -.2) for j, h in enumerate(np.arange(E(9, 0) + .2, E(9, .45), .55))]; [S.add(drop(j), h, .3, r.uniform(-.8, .8)) for j, h in enumerate(np.arange(E(9, 0), E(10, 0), .17))]
[S.add(splash(j), h, .9, .15 * (-1) ** j) for j, h in enumerate(np.arange(E(10, 0), E(10, .42), .28))]; S.add(taiko(1.2, 50), E(10, .42) + .07, .9); S.add(stamp(), E(10, .72), .6); [S.add(popp(400 + 60 * j), E(11, 0) - .1 + .2 * j, .5) for j in range(4)]; S.add(ding(82), E(11, .72), .5); S.add(ding(89), E(11, .72) + .18, .4)
S.add(popp(560), E(12, .36) + .3, .5); [S.add(tick(2100), E(12, .36) + .62 + .1 * j, .3) for j in range(12)]; S.add(tick(1300), E(12, .86) + .1, 1.1); S.add(ding(93), E(12, .86) + .15, .4)
finish(D, tot, V, M, S)
