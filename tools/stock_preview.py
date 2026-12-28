"""Stock preview BEFORE the long render: python tools/stock_preview.py stories/NNN-slug
Picks the same clips the render will pick and prints a small contact sheet (base64 JPEG) into the log, so Claude can
look at every clip and fix wrong ones first (2-3 min instead of a full ~45 min render)."""
import base64, json, os, sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from studio import stock

story = json.load(open(os.path.join(sys.argv[1], "story.json"), encoding="utf-8"))
stock.set_story(story)
cells, i = [], 0
if os.environ.get("QUERIES", "").strip():   # compare other search words: "query a; query b" -> 3 candidates each
    story["scenes"] = [{"lines": [{"visual": {"type": "stock", "query": q.strip().removeprefix("img:"), "pick": k,
                                               "kind": "image" if q.strip().startswith("img:") else "video"}} for k in range(4)]}
                       for q in os.environ["QUERIES"].split(";") if q.strip()]
for si, sc in enumerate(story["scenes"]):
    for li, line in enumerate(sc["lines"]):
      for v in [line.get("visual") or (sc if li == 0 else {})] + [b["visual"] for b in line.get("beats", [])]:
        if v.get("type") != "stock":
            continue
        i += 1
        path, kind = stock.fetch(v["query"], v.get("kind", "video"), v.get("pick", 0), v.get("source"))
        fr = None
        if path and kind == "video":
            cap = cv2.VideoCapture(path)
            cap.set(cv2.CAP_PROP_POS_MSEC, 2000)
            ok, fr = cap.read()
            fr = fr if ok else None
        elif path:
            fr = cv2.imread(path)
        cell = np.zeros((180, 320, 3), np.uint8) if fr is None else cv2.resize(fr, (320, 180), interpolation=cv2.INTER_AREA)
        cv2.putText(cell, f"{i}", (8, 34), 0, 1.1, (0, 0, 0), 6)
        cv2.putText(cell, f"{i}", (8, 34), 0, 1.1, (0, 255, 255), 2)
        cells.append(cell)
        print(f"PICK {i} scene {si} line {li + 1} | {v['query']} | {'NONE -> fallback' if fr is None else stock.CREDITS[-1]}", flush=True)
while len(cells) % 4:
    cells.append(np.zeros((180, 320, 3), np.uint8))
sheet = np.vstack([np.hstack(cells[k:k + 4]) for k in range(0, len(cells), 4)])
b = base64.b64encode(cv2.imencode(".jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 72])[1].tobytes()).decode()
for k in range(0, len(b), 4000):
    print("B64:" + b[k:k + 4000])
