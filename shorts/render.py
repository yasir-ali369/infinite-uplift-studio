"""python render.py film001 001-ek-hi-ghalti [preview t1,t2,..|video]"""
import importlib, json, os, subprocess, sys
import cv2, numpy as np, skia
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
F, S = importlib.import_module(sys.argv[1]), sys.argv[2]
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), S); FPS = 30
TL = json.load(open(f"{D}/timeline.json"))      # {"lines":[[start,[ [frac,sec],.. ]],..],"total":s}
def E(line, f):
    s, pts = TL["lines"][line - 1]
    if f > 1: return s + pts[-1][1] + f - 1          # 1.8 = 0.8 s after the line has ended
    return s + float(np.interp(f, [p[0] for p in pts], [p[1] for p in pts]))
ST = [0.0 if i == 0 else E(s[0], s[2] if len(s) > 2 else 0) - (.05 if len(s) > 2 and s[2] else .12) for i, s in enumerate(F.SCENES)] + [TL["total"]]   # (line, draw[, fraction of the line])
rng = np.random.default_rng(1); GR = [cv2.resize(rng.normal(0, 5.5, (960, 540)).astype(np.float32), (1080, 1920))[..., None] for _ in range(4)]
yy, xx = np.mgrid[-1:1:1920j, -1:1:1080j]; VG = (1 - .34 * np.clip(xx ** 2 * .8 + yy ** 2 * .9 - .25, 0, 1.4)).astype(np.float32)[..., None]
def frame(t, i=0):
    k = max(j for j in range(len(F.SCENES)) if t >= ST[j] - 1e-6); s = skia.Surface(1080, 1920); c = s.getCanvas(); c.save(); F.NOW[0] = t; F.NOW[1:] = [ST[k], ST[k + 1]]; F.SCENES[k][1](c, t, E); c.restore()
    a = s.toarray(colorType=skia.kRGB_888x_ColorType)[..., :3].astype(np.float32)
    sm = cv2.resize(a, (270, 480), interpolation=cv2.INTER_AREA); bl = cv2.resize(cv2.GaussianBlur(np.clip(sm - 165, 0, 255), (0, 0), 11), (1080, 1920))
    return np.clip((a + bl * .55) * VG + GR[i % 4], 0, 255).astype(np.uint8)
def part(q):
    k, n, tot = q; o = f"/tmp/p{k}.mp4"; w = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "18M", "-bufsize", "30M", "-threads", "1", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
    prev, still = None, []
    for i in range(k * tot // n, (k + 1) * tot // n):
        f = frame(i / FPS, i); w.stdin.write(f.tobytes()); g = cv2.resize(f, (108, 192), interpolation=cv2.INTER_AREA).astype(float)
        if prev is not None: still.append((i / FPS, float(np.abs(g - prev).mean())))
        prev = g
    w.stdin.close(); w.wait(); return o, still
if __name__ == "__main__":
    if sys.argv[3] == "preview":
        ts = [float(x) for x in sys.argv[4].split(",")]; im = [cv2.resize(frame(t), (360, 640), interpolation=cv2.INTER_AREA) for t in ts]
        while len(im) % 5: im.append(np.zeros_like(im[0]))
        cv2.imwrite(sys.argv[5], np.vstack([np.hstack(im[i:i + 5]) for i in range(0, len(im), 5)])[..., ::-1])
    else:
        n = os.cpu_count(); tot = int(TL["total"] * FPS)
        with Pool(n) as p: r = p.map(part, [(k, n, tot) for k in range(n)])
        open("/tmp/l.txt", "w").write("".join(f"file '{o}'\n" for o, _ in r)); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "/tmp/l.txt", "-i", f"{D}/mix.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", sys.argv[4]], check=True)
        m = sum((s for _, s in r), []); print("least moving:", sorted(m, key=lambda q: q[1])[:6])
