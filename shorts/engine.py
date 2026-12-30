"""Voice timing + final mix, shared by every short from 002 on."""
import json, os, subprocess, sys
import numpy as np
from score import *
def load(slug, takes, GAP, lead=.2):
    """Reads voice/<line>_s<seed>, trims it, writes timeline.json. Returns D, E(line, fraction) -> second, total, voice bus."""
    D = os.path.join(os.path.dirname(os.path.abspath(__file__)), slug); t = lead; lines = []; vo = []; st = json.load(open(f"{D}/short.json")); n = len(st["lines"])
    for i in range(1, n + 1):
        b = f"{D}/voice/{i:02d}_s{takes.get(str(i), 7)}"; a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", b + ".flac", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
        nz = np.where(np.abs(a) > .012)[0]; o = max(0, nz[0] - int(.03 * SR)); a = a[o:nz[-1] + int(.1 * SR)]; a = a * (.13 / np.sqrt(np.mean(a[np.abs(a) > .02] ** 2))); a[-2000:] *= np.linspace(1, 0, 2000); d = len(a) / SR
        w = json.load(open(b + ".json"))["heard"]; tot = sum(len(q[0]) for q in w); c = 0; pts = [[0, 0]]
        for q in w:
            z = min(d, max(0, q[1] - o / SR))
            if c and z > pts[-1][1]: pts.append([c / tot, z])
            c += len(q[0])
        pts.append([1, d]); lines.append([t, pts]); vo.append((t, a)); t += d + GAP.get(i, .25)
    json.dump({"lines": lines, "total": t}, open(f"{D}/timeline.json", "w")); print("lines", [round(l[0], 2) for l in lines], "total", round(t, 2)); V = Bus(t)
    for s, a in vo: V.add(a, s)
    return D, (lambda n, f: lines[n - 1][0] + float(np.interp(f, [p[0] for p in lines[n - 1][1]], [p[1] for p in lines[n - 1][1]]))), t, V
def finish(D, tot, V, M, S, music_db=-24.5):
    # ---------------- mix: narrator always on top ----------------
    v = V.a; sc = sosfilt(butter(2, 90, "high", fs=SR, output="sos"), v[:, 0]); sc = sc + .22 * hp(sc, 3200); env = np.sqrt(np.convolve(sc ** 2, np.ones(1764) / 1764, "same")) + 1e-6
    g = 10 ** (-np.maximum(0, 20 * np.log10(env) + 19) * .55 / 20); sc = sc * lp(g, 12) * 1.75; v = verb(np.stack([sc, sc], 1), .7, .035)
    pres = np.clip(lp(np.convolve((env > .02).astype(float), np.ones(8820) / 8820, "same"), 6), 0, 1)[:, None]
    mus = verb(M.a, 2.4, .3); mus = mus / np.sqrt(np.mean(mus ** 2)); mus = mus * 10 ** (music_db / 20) * (1 - .42 * pres) * 1.35
    fx = verb(S.a, 1.0, .12) * .30 * (1 - .42 * pres); n = int(tot * SR); x = (v + mus + fx)[:n]; f = np.ones(n); f[-int(.5 * SR):] = np.linspace(1, 0, int(.5 * SR)); x = limiter(x) * f[:, None]
    r = lambda a: 20 * np.log10(np.sqrt(np.mean(a[pres[:len(a), 0] > .9] ** 2))); print("voice", r(v[:n]), "music under", r(mus[:n]), "fx under", r(fx[:n]), "total", tot); json.dump({"voice": round(float(r(v[:n])), 1), "music": round(float(r(mus[:n])), 1), "fx": round(float(r(fx[:n])), 1)}, open(f"{D}/levels.json", "w"))
    import wave; raw = x.astype("<f8").tobytes(); src = ["-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-"]
    o = subprocess.run(["ffmpeg", "-hide_banner", *src, "-af", "ebur128", "-f", "null", "-"], input=raw, capture_output=True).stderr.decode(); lu = float(o.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0])
    subprocess.run(["ffmpeg", "-y", "-v", "error", *src, "-af", f"volume={-14 - lu}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=2:release=60,aresample=48000", f"{D}/mix.wav"], input=raw, check=True)
