import json, sys
from engine import *
TAKE = json.loads(sys.argv[1]); GAP = {1: .15, 2: .15, 3: .8, 4: .2, 5: .15, 6: .15, 7: .9, 8: .2, 9: .95, 10: 1.45, 11: .2, 12: .5}
D, E, tot, V = load("007-das-second-ki-deewar", TAKE, GAP); M, S = Bus(tot), Bus(tot)
def rub(m, d=1.2, v=.7):            # rubab: short plucked gut string with a skin body and ringing side strings
    f = N(m); n = int(SR / f); L = int(d * SR); cur = lp(np.random.default_rng(m + 5).uniform(-1, 1, n * 4), 4200)[-n:]; cur = cur - cur.mean(); o = np.zeros(L); k = 0
    while k < L: e = min(n, L - k); o[k:k + e] = cur[:e]; cur = .992 * (.56 * cur + .44 * np.roll(cur, 1)); k += n
    t = T(d)[:L]; o = o + .25 * lp(o, 420) + .05 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 2.2) * np.clip(t / .05, 0, 1); return o * np.clip(t / .0015, 0, 1) * np.clip((d - t) / .08, 0, 1) * 1.1 * v
def harm(m, d, v=.6):               # harmonium: two reeds a little apart, bellows swell
    t = T(d + .2); f = N(m); y = sum(a * (np.sin(2 * np.pi * f * k * t) + .8 * np.sin(2 * np.pi * f * 1.004 * k * t)) for k, a in ((1, .6), (2, .5), (3, .34), (4, .2), (5, .16), (6, .1))); return y * (1 + .10 * np.sin(2 * np.pi * 1.1 * t)) * np.clip(t / .09, 0, 1) * np.clip((d + .2 - t) / .2, 0, 1) * .085 * v
def ge(v=.8, b=1.0): t = T(.55); return np.sin(2 * np.pi * np.cumsum(72 * b * (1 + .38 * np.clip(t / .2, 0, 1) * np.exp(-t * 5) + .9 * np.exp(-t * 45))) / SR) * np.exp(-t * 7) * v
def na(v=.6): t = T(.32); f = 392; return (np.sin(2 * np.pi * f * t) + .55 * np.sin(2 * np.pi * 2.02 * f * t) + .3 * np.sin(2 * np.pi * 3.03 * f * t)) * np.exp(-t * 15) * np.clip(t / .001, 0, 1) * .5 * v
def te(v=.4, s=0): t = T(.07); return lp(hp(np.random.default_rng(s).normal(0, 1, len(t)), 500), 2600) * np.exp(-t * 60) * .8 * v
def brick(v=.8, s=0): t = T(.22); return np.sin(2 * np.pi * (150 + 12 * (s % 4)) * t) * np.exp(-t * 26) * v + lp(np.random.default_rng(s).normal(0, 1, len(t)), 1500) * np.exp(-t * 48) * v
def thak(v=1.0, s=0): t = T(.6); return (np.sin(2 * np.pi * np.cumsum(130 * np.exp(-t * 18) + 66) / SR) * np.exp(-t * 9) + .25 * np.sin(2 * np.pi * 910 * t) * np.exp(-t * 26) + lp(np.random.default_rng(s).normal(0, 1, len(t)), 2400) * np.exp(-t * 44) * .8) * v
def rubble(s=0): x = np.zeros(int(.7 * SR)); r = np.random.default_rng(s); [x.__setitem__(slice(i, i + len(b)), x[i:i + len(b)] + b) for q in range(9) for i in (int(r.uniform(0, .45) * SR),) for b in (brick(r.uniform(.15, .45), q)[:len(x) - i],)]; return x
def tape(): t = T(.16); return np.sin(2 * np.pi * np.cumsum(330 - 900 * t) / SR) * np.exp(-t * 34) * .8 + te(.5, 3).mean() * 0
HI, DM, GM, AM, BM = (38, 54, 57, 62), (38, 54, 57, 62), (43, 55, 59, 62), (45, 57, 61, 64), (47, 54, 59, 62); DN, BB, CC = (38, 53, 57, 62), (46, 53, 58, 62), (45, 55, 60, 64)
KE = "G.nt n.G. ".replace(" ", ""); BEAT = ["G", "", "n", "t", "", "n", "G", "n"]
def tab(a, b, sp, v=1.0, pat=BEAT):
    k, i = a, 0
    while k < b - .05: z = pat[i % len(pat)]; z == "G" and (M.add(ge(.85 * v), k, 1), M.add(na(.35 * v), k, .9, .2)); z == "n" and M.add(na(.6 * v), k, .9, .25); z == "t" and M.add(te(.6 * v, i), k, .9, .1); z == "K" and (M.add(ge(1.0 * v, .8), k, 1), M.add(te(.9 * v, i), k, 1)); k += sp; i += 1
def groove(a, b, sp, Q, mel, v=1.0, tb=1.0, pat=BEAT, hv=.5):
    tb and tab(a, b, sp, tb, pat); k, i = a, 0
    while k < b - .05:
        q = Q[(i // 8) % len(Q)]; i % 8 == 0 and [M.add(harm(m, min(sp * 7.6, b - k), hv * v), k, 1, p) for m, p in zip(q[1:], (-.35, 0, .35))]; i % 4 == 0 and M.add(rub(q[0], 1.0, .8 * v), k, 1); x = mel[i % len(mel)]; x and (M.add(rub(x, .9, .62 * v), k, 1, .15), M.add(rub(x - 12, .7, .22 * v), k + .012, 1, -.3)); k += sp; i += 1
def slow(a, b, n, Q, mel, v=1.0):
    sp = (b - a) / n
    for j in range(n): q = Q[j % len(Q)]; k = a + j * sp; M.add(rub(q[0], 1.6, .6 * v), k, 1); [M.add(harm(m, sp * .94, .62 * v), k, 1, p) for m, p in zip(q[1:], (-.35, 0, .35))]; [M.add(rub(x, 1.5, .55 * v), k + sp * o, 1, -.2 + .2 * i) for i, (x, o) in enumerate(zip(mel[j % len(mel)], (.02, .36, .68))) if x]
# 1) hook: angry run in a dark scale, then the wall lands
s1 = E(1, .63); groove(.03, s1 - .08, .115, [HI], [74, 75, 78, 79, 78, 75, 74, 0, 69, 70, 74, 75, 74, 70, 69, 0], 1, 1.0, ["G", "t", "n", "t"], .6); M.add(taiko(1.3, 48), s1); [M.add(harm(m, .7, 1), s1, 1) for m in (38, 50, 57, 62)]; M.add(rub(50, 1.2, 1), s1)
# 2) two brothers: bright, light hand drum
groove(E(2, 0) - .05, E(3, 0) - .12, .15, [DM, GM, AM, DM], [78, 0, 76, 78, 81, 0, 79, 78, 76, 0, 79, 78, 76, 74, 0, 0], .95, .8)
# 3) the fight: faster and higher, then everything stops
s3 = E(3, .97); groove(E(3, 0) - .05, s3, .12, [HI, (39, 55, 58, 63)], [74, 0, 75, 74, 78, 0, 75, 0, 79, 78, 75, 0, 81, 79, 78, 75], 1.0, 1.05, ["G", "n", "K", "t", "n", "K"], .6); M.add(taiko(1.4, 44), s3); [M.add(strings(m, E(4, 0) - s3, .1, .2, 1300, 1.3), s3) for m in (38, 50, 53, 57)]
# 4) clock, bricks, and a heavy slow walk
k0, k1 = E(4, 0) - .05, E(5, 0) - .1; slow(k0, k1, 3, [DN, BB, CC], [(69, 0, 65), (70, 69, 65), (64, 0, 62)], .95)
# 5) ten years
slow(E(5, 0) - .05, E(6, 0) - .1, 3, [BB, CC, DN], [(74, 72, 70), (69, 72, 69), (65, 0, 0)], 1.0)
# 6) the boy plays: small happy tune
groove(E(6, 0) - .05, E(7, 0) - .1, .135, [DM, BM, GM, AM], [86, 0, 83, 0, 81, 83, 0, 78, 81, 0, 78, 76, 78, 0, 0, 0], .85, .65, ["G", "", "n", "", "t", "n", "", "n"], .35)
# 7) + 8) he starts to think: plucked question, climbing notes
k = E(7, 0) - .05; e = E(8, 0) - .1; i = 0
while k < e: M.add(rub([62, 66, 69, 74, 73, 69, 66, 64][i % 8] + 12 * (i % 16 > 7), 1.2, .55), k, 1, -.3 + .2 * (i % 4)); i % 4 == 0 and M.add(na(.4), k, .8); k += .21; i += 1
[M.add(harm(m, e - E(7, 0), .55), E(7, 0), 1) for m in (54, 57, 61)]
k0, k1 = E(8, 0) - .05, E(9, 0) - .1; n = 12; [(M.add(rub(50 + [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19][j] + 12, 1.0, .5 + .03 * j), k0 + (k1 - k0) * j / n, 1), M.add(te(.3 + .04 * j, j), k0 + (k1 - k0) * (j + .5) / n, .8)) for j in range(n)]; [M.add(strings(m, k1 - k0, 1.6, .2, 1500, .9), k0) for m in (50, 57, 64)]
# 9) the box: soft, warm, one drum breath on the words
slow(E(9, 0) - .05, E(10, 0) - .12, 4, [GM, DM, (40, 55, 59, 64), AM], [(78, 0, 79), (81, 78, 0), (79, 78, 76), (76, 73, 0)], 1.1); [M.add(strings(m, 2.4, .6, .9, 1600, .9), E(9, .58)) for m in (55, 62, 71)]
# 10) two hammers keep the beat, then the wall is open
h1 = E(10, .36); h2 = E(10, .78); op = E(10, 1) - .1; [M.add(strings(m, op - E(10, 0), 1.2, .1, 1500, 1.0), E(10, 0)) for m in (38, 50, 57)]; k = h1; i = 0
while k < op - .1: M.add(ge(.7, .8), k, 1, -.5 if i % 2 == 0 else .5); M.add(rub([50, 57, 54, 57][i % 4], .6, .55), k, 1); k += .31; i += 1
groove(op, E(11, 0) - .1, .15, [DM, GM], [86, 0, 85, 83, 81, 0, 83, 85, 86, 0, 90, 88, 86, 0, 81, 0], 1.15, 1.0, BEAT, .8); [M.add(strings(m, E(11, 0) - op, .05, .3, 2200, 1.1), op) for m in (50, 62, 66, 69, 74)]
# 11) lesson: proud walk
groove(E(11, 0) - .05, E(12, 0) - .12, .16, [BM, GM, DM, AM], [78, 0, 81, 0, 83, 81, 78, 0, 79, 0, 83, 0, 81, 79, 78, 76], 1.1, .95, BEAT, .7); [M.add(strings(m, E(12, 0) - E(11, 0), .3, .2, 1900, .8), E(11, 0)) for m in (50, 57, 66)]
# 12) out
groove(E(12, 0), tot - .7, .16, [DM, GM, AM, DM], [78, 0, 76, 78, 81, 0, 79, 78, 76, 0, 79, 78, 76, 74, 0, 0], .8, .7); [M.add(harm(m, .55, .9), tot - .66, 1) for m in (50, 57, 62, 66)]; M.add(ge(1), tot - .66); M.add(rub(74, .7, .9), tot - .64)
# ---- element sounds: only what is on screen ----
def feet(a, b, gap, v=.6, s=0): [S.add(step(s + j), h, v, .2 * (-1) ** j) for j, h in enumerate(np.arange(a, b, gap))]
S.add(rubble(1), .1, .5); [S.add(brick(.8, j), E(1, .43) + .075 * j, .8) for j in range(13)]; S.add(stamp(), E(1, .43) + .98, .7)
S.add(popp(430), E(2, .17), .5); S.add(popp(520), E(2, .3), .5); feet(E(2, .42), E(2, .66), .3); S.add(ding(86), E(2, .56), .4); S.add(pap(4), E(2, .86), .8)
[S.add(pap(j), E(3, .05) + .24 * j, .6) for j in range(7)]; S.add(stamp(), E(3, .7), .7); S.add(rubble(2), s3 - .05, .9); S.add(ding(74), s3, .25)
a, b = E(4, 0) - .05, E(4, .3); [S.add(tick(2100 if j % 2 else 1700), a + (b - a) * .85 * j / 10, .9) for j in range(11)]; a, b = E(4, .32), E(4, .7); [S.add(brick(.9, j), h, .8, .2 * (-1) ** j) for j, h in enumerate(np.arange(a, b, .1))]; S.add(stamp(), E(4, .76), .9)
S.add(wood(), E(5, .08), .4); a, b = E(5, .43), E(5, .7); [S.add(pap(20 + j), a + (b - a) * .8 * j / 10, .7) for j in range(10)]; feet(E(5, .7), E(6, 0), .32, .8, 9)
S.add(wood(), E(6, .385), 1); S.add(tape(), E(6, .385), .8); S.add(pap(9), E(6, .7) + .5, .9); S.add(popp(560), E(6, .7) + .55, .4)
S.add(pap(12), E(7, .03), .6); S.add(ding(90), E(7, .33), .5); [S.add(popp(380 + 50 * j), E(7, .46) + .12 * j, .4) for j in range(4)]; [S.add(popp(300 + 60 * j), E(7, 1.0) + .2 * j + .05, .4) for j in range(3)]
S.add(wood(), E(8, .05), .7); [S.add(wood(), h, .5) for h in np.arange(E(8, .16), E(8, .48), .24)]; S.add(pap(14), E(8, .5) + .45, .8)
S.add(wood(), E(9, .02) + .1, .5); [S.add(tape(), E(9, .1) + .09 * j, .35) for j in range(5)]; [S.add(scrib(j), h, .7) for j, h in enumerate(np.arange(E(9, .6), E(9, 1), .12))]
h = E(10, .35); S.add(thak(1, 1), h, 1, -.3); S.add(rubble(5), h + .05, .7, -.3); [S.add(thak(.8, 2 + j), E(10, .5) + 1 / 2.3 * j, .9, .5) for j in range(max(2, int((E(10, .84) - E(10, .5)) * 2.3)))]; S.add(thak(1.3, 9), E(10, .84) + .08, 1); S.add(rubble(7), E(10, .84) + .12, 1); S.add(rubble(8), E(10, .84) + .3, .6)
a, b = E(11, 0) - .05, E(11, .41); [S.add(tick(1500 + 70 * j), a + (b - a) * .82 * j / 10, .9) for j in range(10)]; S.add(ding(81), E(11, .41) + .25 * (E(12, 0) - E(11, .41)) + .2, .5); S.add(ding(93), E(11, .41) + .6 * (E(12, 0) - E(11, .41)), .6)
[S.add(tick(900), E(12, .05) + .3 * j, .5) for j in range(4)]; [S.add(tick(2100), E(12, .33) + .45 + .05 * j, .3) for j in range(24)]; S.add(popp(540), E(12, .33) + .1, .5); S.add(tick(1300), E(12, .84) + .1, 1.1); S.add(ding(93), E(12, .84) + .15, .4)
finish(D, tot, V, M, S)
