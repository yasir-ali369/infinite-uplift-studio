"""One or more frames of every shot: python sheet.py film002 002-slug out.jpg [positions]"""
import sys; A = sys.argv[1:]; pos = [float(x) for x in (A[3].split(",") if len(A) > 3 else ["0.75"])]; sys.argv = ["render.py", A[0], A[1]]
from render import *
im = []
for i in range(len(F.SCENES)):
    for q in pos: im.append(cv2.resize(frame(ST[i] + (ST[i + 1] - ST[i]) * q), (320, 568), interpolation=cv2.INTER_AREA))
while len(im) % 6: im.append(np.zeros_like(im[0]))
cv2.imwrite(A[2], np.vstack([np.hstack(im[i:i + 6]) for i in range(0, len(im), 6)])[..., ::-1]); print("shots", [round(b - a, 2) for a, b in zip(ST, ST[1:])])
