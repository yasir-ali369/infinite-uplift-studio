import json, sys
from engine import *
TAKE = json.loads(sys.argv[1]); GAP = {1: .25, 2: .2, 3: .22, 4: .2, 5: .2, 6: .55, 7: .35, 8: .55, 9: 2.45, 10: .35, 11: .4, 12: .9}
D, E, tot, V = load("002-saal-badal-gaya", TAKE, GAP); M, S = Bus(tot), Bus(tot)
def pluck(m, v=.7):                 # santoor-like string
    t = T(1.6); f = N(m); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * 2.004 * f * t) + .25 * np.sin(2 * np.pi * 3.01 * f * t)) * np.exp(-t * 4.2) * np.clip(t / .002, 0, 1) * .4 * v
def pops(): t = T(.5); return lp(np.random.default_rng(5).normal(0, 1, len(t)), 1500) * np.exp(-t * 16) * .9 + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 14)
def bell(m=60): t = T(4); f = N(m); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, .8), (2.0, .6, 1.2), (2.4, .4, 1.6), (3.0, .3, 2.2), (4.5, .2, 3))) * .4
def ringt(): t = T(.42); return (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * np.clip(t / .01, 0, 1) * np.clip((.42 - t) / .02, 0, 1) * .3
def beep(f=620): t = T(.24); return np.sin(2 * np.pi * f * t) * np.clip(t / .01, 0, 1) * np.clip((.24 - t) / .02, 0, 1) * .4
# opening: tick tock to midnight
s1 = E(1, .45); [S.add(tick(1500 if j % 2 else 1900), k, .55) for j, k in enumerate(np.arange(.05, s1, .25))]; S.add(bell(55), s1, .9); M.add(taiko(1.1, 50), s1); [S.add(pops(), s1 + d, .35, p) for d, p in ((.25, -.5), (.6, .4), (1.05, -.2), (1.4, .5))]
for m in (38, 50, 57): M.add(strings(m, E(2, 0) - .1, .6, .5, 900, 1.3), 0)
# the yearly list: bright santoor groove in D dorian, faster every year
ch = [(50, 62, 65, 69), (48, 60, 64, 67), (46, 58, 62, 65), (45, 57, 61, 64)]; k = E(2, 0); i = 0
while k < E(6, 1) - .02:
    x = (k - E(2, 0)) / (E(6, 1) - E(2, 0)); b = .235 - .055 * x; q = ch[(i // 8) % 4]; M.add(pluck(q[1 + [0, 2, 1, 2, 0, 1, 2, 1][i % 8]] + 12, .55 + .35 * x), k, 1, -.3 + .1 * (i % 7))
    if i % 4 == 0: M.add(spic(q[0], .8), k, 1.5, .2); M.add(taiko(.35 + .35 * x, 75), k, .9)
    if i % 4 == 2 and x > .35: M.add(taiko(.3, 110), k, .7)
    if i % 8 == 0: [M.add(strings(m, b * 8, .15, .3, 1500, .7), k) for m in q[1:3]]
    k += b; i += 1
M.add(taiko(1.2, 48), E(6, 1), 1)
# this year: only piano, long rests
seq = [(38, 65, 69), (46, 62, 65), (43, 58, 62), (45, 57, 61)]; k = E(7, 0) + .1; sp = (E(9, 0) - k) / 4
for q in seq: M.add(piano(q[0], 4, .5), k, .9); M.add(piano(q[1], 3.4, .5), k + sp * .36, .85, .2); M.add(piano(q[2], 3.4, .45), k + sp * .7, .8, .3); k += sp
g = E(9, 1) - .15; [M.add(strings(m, E(10, 0) - g - .1, .6, .4, 1500, 1.25), g) for m in (38, 50, 57, 65)]; [M.add(piano(m, 4, .6), g + d, .9) for m, d in ((69, 0), (67, .42), (65, .84), (64, 1.26))]
# midnight -> one call: big D major
def epic(a, b):
    pr = [(50, 62, 66, 69), (45, 61, 64, 69), (47, 62, 66, 71), (43, 59, 62, 67)]; mel = [78, 76, 74, 76, 78, 81, 83, 81]; k = a; i = 0; bt = .40
    while k < b - .1:
        q = pr[(i // 4) % 4]
        if i % 4 == 0: L = min(bt * 4, b - k); M.add(strings(q[0] - 12, L, .05, .4, 900, 1.8), k); [M.add(strings(m, L, .08, .4, 2300, 1), k, 1, p) for m, p in zip(q[1:], (-.4, .1, .4))]
        if i % 2 == 0: M.add(strings(mel[(i // 2) % 8], bt * 2, .06, .3, 3200, 1), k, 1, .15)
        M.add(pluck(q[1 + i % 3] + 12, .8), k, 1, -.3); M.add(pluck(q[1 + (i + 1) % 3] + 12, .6), k + bt / 2, 1, .3); M.add(taiko([1, .45, .75, .45][i % 4]), k, .9); k += bt; i += 1
s10 = E(10, .36); [S.add(bell(62), s10, 1)]; epic(s10, E(12, 0) - .15); k = E(12, 0); sp = (tot - k) / 4
for q in ((50, 62, 66, 69), (47, 62, 66, 71), (43, 59, 62, 67), (50, 62, 66, 74)): [M.add(piano(m, 3.2, .55), k + j * sp / 4, .85, -.3 + .2 * j) for j, m in enumerate(q)]; [M.add(strings(m, sp, .5, .6, 1100, .6), k) for m in q[:2]]; k += sp
# element sounds
for j, k in enumerate(np.arange(E(2, .5), E(2, 1), .12)): S.add(scrib(j), k, .5, .1)
for k in np.arange(E(3, 0) + .1, E(3, .28), .48): S.add(stamp(), k, .6)
for j, k in enumerate(np.arange(E(3, .28), E(3, .55), .13)): S.add(ding(91 + j % 5), k, .22, (-1) ** j * .3)
S.add(ringt(), E(3, .58), .6); S.add(popp(700), E(3, .68), .5); d = (E(4, .55) - E(4, 0)) / 3; [S.add(pap(j), E(4, 0) + d * j + d * .55, .9) for j in range(3)]; [S.add(popp(420 + 60 * j), E(4, .55) + .3 * j, .4) for j in range(5)]
[S.add(pap(9 + j), E(5, 0) + .09 * j, .8, -.4 + .2 * j) for j in range(5)]; S.add(stamp(), E(5, .8), 1); [S.add(scrib(60 + j), E(5, .8) + .1 * j, .6) for j in range(3)]; [S.add(tick(1700), E(6, 0) + .16 * j, .6) for j in range(6)]; S.add(pap(33), E(6, .55), .8)
S.add(pap(40), E(7, .1), .7); [S.add(scrib(80 + j), k, .5) for j, k in enumerate(np.arange(E(7, .42), E(7, .72), .12))]; [S.add(heart(), k, .8) for k in np.arange(E(8, 0), E(9, 0) - .3, .95)]
[S.add(ringt(), E(9, 0) + z, .5) for z in (0, .62)]; [S.add(beep(), E(9, .52) + .36 * j, .5) for j in range(3)]
[S.add(pops(), s10 + z, .4, p) for z, p in ((.2, -.5), (.5, .5), (.85, 0))]; S.add(popp(640), E(10, .5) + .3, .7); [S.add(ding(86 + 3 * j), E(10, .55) + .2 * j, .35) for j in range(4)]
d = E(11, .62) - E(11, 0); [S.add(tick(1200), E(11, 0) + d * (.25 + .22 * j), .9) for j in range(3)]; S.add(stamp(), E(11, .9), 1.1)
[S.add(tick(2100), E(12, 0) + .42 * j, .5) for j in range(1, 5)]; S.add(popp(560), E(12, .28) + .55, .5); S.add(tick(1300), E(12, .8) + .1, 1.1); S.add(ding(93), E(12, .8) + .15, .35)
finish(D, tot, V, M, S)
