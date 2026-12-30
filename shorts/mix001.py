import json, os, subprocess, sys
import numpy as np
from score import *
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "001-ek-hi-ghalti"); TAKE = json.loads(sys.argv[1])
GAP = {1: .32, 2: .22, 3: .28, 4: .45, 5: .3, 6: .3, 7: .5, 8: .55, 9: .6, 10: .5, 11: .25, 12: .9}
t = .25; lines = []; vo = []; 
for i in range(1, 13):
    b = f"{D}/voice/{i:02d}_s{TAKE.get(str(i), 7)}"; a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", b + ".flac", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
    nz = np.where(np.abs(a) > .012)[0]; o = max(0, nz[0] - int(.03 * SR)); a = a[o:nz[-1] + int(.1 * SR)]; a = a * (.13 / np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)))
    a[-2000:] *= np.linspace(1, 0, 2000); d = len(a) / SR; w = json.load(open(b + ".json"))["heard"]; tot = sum(len(q[0]) for q in w); c = 0; pts = [[0, 0]]
    for q in w:
        z = min(d, max(0, q[1] - o / SR)); 
        if c and z > pts[-1][1]: pts.append([c / tot, z])
        c += len(q[0])
    pts.append([1, d]); lines.append([t, pts]); vo.append((t, a)); t += d + GAP[i]
tot = t; json.dump({"lines": lines, "total": tot}, open(f"{D}/timeline.json", "w"))
E = lambda n, f: lines[n - 1][0] + float(np.interp(f, [p[0] for p in lines[n - 1][1]], [p[1] for p in lines[n - 1][1]]))
V, M, S, R = Bus(tot), Bus(tot), Bus(tot), Bus(tot)
for s, a in vo: V.add(a, s)
# ---------------- music (A minor -> C major when he passes) ----------------
M.add(strings(33, E(2, 0), 1.2, 1, 500, 1.6), 0); M.add(strings(45, E(2, 0), 1.2, 1, 900, .9), 0)
for k in np.arange(.1, E(2, 0) - .3, .92): S.add(heart(), k, .75)
for k, m in ((.1, 76), (E(1, .22), 81), (E(1, .55), 77), (E(1, .8), 76)): M.add(piano(m, 3, .6), k, .8)
b = .25; k = E(2, 0); i = 0; ch = [(57, 60, 64), (53, 57, 60), (50, 53, 57), (52, 56, 59)]          # exam / eleven fails: rising ostinato
while k < E(4, 0) - .15:
    g = .45 + .75 * (k - E(2, 0)) / (E(4, 0) - E(2, 0)); q = ch[(i // 8) % 4]; M.add(spic(q[[0, 1, 2, 1][i % 4]] + 12, g), k, 1, -.3); 
    if i % 4 == 0: M.add(spic(q[0] - 12, g), k, 1.4, .3); M.add(taiko(.45 * g), k)
    k += b; i += 1
M.add(taiko(1), E(4, 0) - .1, .9)
k = E(4, 0); i = 0; seq = [(45, 64, 72), (41, 65, 72), (48, 64, 67), (43, 62, 71), (45, 64, 69), (41, 60, 69), (50, 62, 65), (52, 64, 68)]   # sad piano
span = (E(6, 0) - E(4, 0)) / 8
for q in seq:
    M.add(piano(q[0], 4, .6), k, .8, -.2); M.add(piano(q[1], 3, .5), k + span * .33, .7, .2); M.add(piano(q[2], 3, .55), k + span * .66, .75, .25)
    for m in (q[0] + 12, q[1]): M.add(strings(m, span, .7, .8, 900, .55), k)
    k += span
M.add(ding(84), E(5, .5), .5); M.add(ding(88), E(5, .5) + .12, .5)
k = E(6, 0); i = 0
while k < E(7, .6):                                                                                       # wall: building pulse
    x = (k - E(6, 0)) / (E(7, .6) - E(6, 0)); q = [(57, 60, 64), (57, 62, 65), (55, 59, 64), (56, 59, 64)][min(3, int(x * 4))]; M.add(spic(q[i % 3] + 12, .4 + .7 * x), k, 1, .25); 
    if i % 2 == 0: M.add(spic(q[0] - 12, .5 + .6 * x), k, 1.2, -.25)
    k += b; i += 1
M.add(strings(52, E(7, .6) - E(6, 0), 3, .1, 1500, .9), E(6, 0)); M.add(strings(64, E(7, .6) - E(6, .5), 2.4, .1, 2200, .8), E(6, .5))
h = E(7, .68) + .15
for m, g in ((33, 2), (45, 1.4), (52, 1), (60, .8), (63, .8)): M.add(strings(m, E(8, 0) - h, .02, .5, 1600, g), h)
M.add(taiko(1.3, 50), h, 1); k = E(8, 0); i = 0
q8 = [(45, 57, 64), (41, 57, 65)]; mid = E(8, .47)
for (a0, a1), q in zip(((k, mid), (mid, E(8, 1) + .3)), q8): [M.add(strings(m, a1 - a0, .4, .5, 1400, 1), a0) for m in q]; M.add(piano(q[0], 3, .7), a0); M.add(piano(q[2] + 12, 3, .7), a0 + .02)
ps = E(9, .88)                                                                                            # fix -> run -> PASS
for j, k in enumerate(np.arange(E(9, 0), ps - .45, .25)): x = j / 12; M.add(spic([60, 64, 67, 64][j % 4] + 12, .5 + .6 * x), k); M.add(taiko(.3 + .3 * x, 70), k, .8 if j % 2 == 0 else .4)
def epic(t0, t1):
    pr = [(48, 60, 64, 67), (43, 59, 62, 67), (45, 60, 64, 69), (41, 57, 60, 65)]; mel = [79, 76, 74, 72, 74, 76, 79, 84]; k = t0; i = 0; bt = .42
    while k < t1 - .1:
        q = pr[(i // 4) % 4]
        if i % 4 == 0:
            L = min(bt * 4, t1 - k); M.add(strings(q[0] - 12, L, .05, .5, 900, 1.8), k); [M.add(strings(m, L, .08, .5, 2300, 1), k, 1, p) for m, p in zip(q[1:], (-.4, .1, .4))]
        if i % 2 == 0: M.add(strings(mel[(i // 2) % 8], bt * 2, .06, .4, 3200, 1.1), k, 1, .15); M.add(piano(mel[(i // 2) % 8], 2.5, .7), k, .8)
        M.add(taiko([1, .45, .75, .45][i % 4]), k, .9); M.add(taiko(.3, 95), k + bt / 2, .7); k += bt; i += 1
epic(ps, E(11, 0) - .25); M.add(taiko(1.2, 50), E(11, 0) - .2)
k = E(11, 0); sp = (tot - k) / 5
for q in ((45, 64, 72, 76), (41, 65, 72, 77), (48, 64, 72, 79), (43, 62, 71, 74), (45, 64, 69, 76)):
    [M.add(piano(m, 3.4, .55), k + j * sp / 4, .8, -.3 + .2 * j) for j, m in enumerate(q)]; [M.add(strings(m, sp, .6, .7, 1000, .6), k) for m in q[:2]]; k += sp
for k in np.arange(E(11, .3), E(12, 0), .92): S.add(heart(), k, .6)
# ---------------- sounds ----------------
S.add(strike(), E(1, .22) - .04, .9)
for k in np.arange(E(2, 0), E(2, .6), .5): S.add(tick(), k, .25, .5)
for j, k in enumerate(np.arange(E(2, .05), E(2, .7), .13)): S.add(scrib(j), k, .35, -.1)
S.add(pap(2), E(2, .78) - .5, .7); S.add(stamp(), E(2, .78), 1.1)
for j, q in enumerate([E(3, .22), E(3, .36)] + list(np.linspace(E(3, .5), E(3, .88), 8))): S.add(pap(j), q - .09, .6, (-1) ** j * .3); S.add(stamp(), q, .8)
for j, k in enumerate(np.arange(E(4, 0), E(5, 0) - .3, .5)): S.add(step(j), k, .3 * (1 - j / 14), .4)
S.add(popp(480), E(4, .45), .6, -.2); S.add(popp(360), E(4, .7), .6, .2)
for k in np.arange(E(5, 0), E(5, .5), .75): S.add(tick(1500), k, .3, .4)
for j, q in enumerate(np.linspace(E(6, .42), E(6, 1), 11)): S.add(pap(20 + j), q - .1, .5); S.add(wood(), q, .4, -.4 + .08 * j)
for j, q in enumerate(np.linspace(E(7, .42) - .3, E(7, .68) - .3, 11)): S.add(scrib(40 + j), q, .5); S.add(popp(500 + 45 * j), q, .22)
for j, q in enumerate(np.linspace(E(8, 0), E(8, .9), 11)): S.add(step(j), q + .3, .5); S.add(step(j + 1), q + .42, .5)
S.add(scrib(70), E(8, .3), .8); S.add(popp(700), E(8, .47), .5)
S.add(wood(), E(9, .36), 1.4); S.add(stamp(), E(9, .36), .5)
for j, k in enumerate(np.arange(E(9, .55), ps - .3, .19)): S.add(step(j), k, .8); 
S.add(stamp(), ps, 1); [S.add(ding(m), ps + .05 * j, .5) for j, m in enumerate((84, 88, 91, 96))]
S.add(wood(), E(10, 0) + .45, .6); S.add(wood(), E(10, .4) + .22, .9); S.add(ding(91), E(10, .4) + .3, .4)
for j, k in enumerate(np.arange(E(10, .4) + .8, E(11, 0) - .3, .5)): S.add(step(j), k, .4)
S.add(popp(560), E(12, 0), .5); [S.add(tick(2300), k, .3) for k in np.arange(E(12, 0) + .35, E(12, 0) + 1.6, .1)]; S.add(tick(1300), E(12, .74) + .15, 1.1); S.add(ding(93), E(12, .74) + .2, .35)
# ---------------- mix: narrator always on top ----------------
v = V.a; sc = sosfilt(butter(2, 90, "high", fs=SR, output="sos"), v[:, 0]); sc = sc + .22 * hp(sc, 3200); env = np.sqrt(np.convolve(sc ** 2, np.ones(1764) / 1764, "same")) + 1e-6
g = 10 ** (-np.maximum(0, 20 * np.log10(env) + 19) * .55 / 20); sc = sc * lp(g, 12) * 1.75; v = verb(np.stack([sc, sc], 1), .7, .035)
pres = np.clip(lp(np.convolve((env > .02).astype(float), np.ones(8820) / 8820, "same"), 6), 0, 1)[:, None]
mus = verb(M.a, 2.4, .3); mus = mus / np.sqrt(np.mean(mus ** 2)); mus = mus * 10 ** (-24.5 / 20) * (1 - .42 * pres) * 1.35
fx = verb(S.a, 1.0, .12) * .30 * (1 - .42 * pres); n = int(tot * SR); x = (v + mus + fx)[:n]; f = np.ones(n); f[-int(.5 * SR):] = np.linspace(1, 0, int(.5 * SR)); x = limiter(x) * f[:, None]
r = lambda a: 20 * np.log10(np.sqrt(np.mean(a[pres[:len(a), 0] > .9] ** 2))); print("voice", r(v[:n]), "music under", r(mus[:n]), "fx under", r(fx[:n]), "total", tot)
import wave; raw = x.astype("<f8").tobytes(); src = ["-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-"]
o = subprocess.run(["ffmpeg", "-hide_banner", *src, "-af", "ebur128", "-f", "null", "-"], input=raw, capture_output=True).stderr.decode(); lu = float(o.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0])
subprocess.run(["ffmpeg", "-y", "-v", "error", *src, "-af", f"volume={-14 - lu}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=2:release=60,aresample=48000", f"{D}/mix.wav"], input=raw, check=True)
print([round(l[0], 2) for l in lines])
