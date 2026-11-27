"""Free stock footage/photos from Pexels and Pixabay, graded to look archival.

Keys come from env vars PEXELS_API_KEY / PIXABAY_API_KEY (GitHub secrets).
If a key is missing or nothing is found, the scene falls back to a paper stage."""
import hashlib
import os

import cv2
import numpy as np
import requests

from .common import H, W, ROOT

CACHE = os.path.join(ROOT, ".cache", "stock")
CREDITS = []  # filled during a render, written to the upload notes


def _get(url, headers=None, params=None):
    try:
        r = requests.get(url, headers=headers, params=params, timeout=30)
        if r.status_code == 200:
            return r
        print(f"  stock: {url.split('?')[0]} -> HTTP {r.status_code}")
    except requests.RequestException as e:
        print(f"  stock: request failed: {e}")
    return None


def _download(url, ext):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, hashlib.md5(url.encode()).hexdigest() + ext)
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    r = _get(url)
    if not r:
        return None
    with open(path, "wb") as fh:
        fh.write(r.content)
    return path


def pexels_video(query, index=0):
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return None
    r = _get("https://api.pexels.com/videos/search", {"Authorization": key},
             {"query": query, "orientation": "landscape", "per_page": 10, "size": "medium"})
    if not r:
        return None
    vids = r.json().get("videos", [])
    if not vids:
        return None
    v = vids[index % len(vids)]
    files = [f for f in v.get("video_files", []) if f.get("width") and f["width"] >= 1280
             and f.get("file_type") == "video/mp4"]
    files.sort(key=lambda f: f["width"])
    if not files:
        return None
    path = _download(files[0]["link"], ".mp4")
    if path:
        CREDITS.append(f"Video by {v.get('user', {}).get('name', 'Pexels')} on Pexels: {v.get('url')}")
    return path


def pexels_photo(query, index=0):
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return None
    r = _get("https://api.pexels.com/v1/search", {"Authorization": key},
             {"query": query, "orientation": "landscape", "per_page": 10})
    if not r:
        return None
    ph = r.json().get("photos", [])
    if not ph:
        return None
    p = ph[index % len(ph)]
    path = _download(p["src"]["large2x"], ".jpg")
    if path:
        CREDITS.append(f"Photo by {p.get('photographer', 'Pexels')} on Pexels: {p.get('url')}")
    return path


def pixabay_photo(query, index=0):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return None
    r = _get("https://pixabay.com/api/", params={"key": key, "q": query, "image_type": "photo",
                                                 "orientation": "horizontal", "per_page": 10,
                                                 "safesearch": "true"})
    if not r:
        return None
    hits = r.json().get("hits", [])
    if not hits:
        return None
    h = hits[index % len(hits)]
    path = _download(h.get("largeImageURL") or h["webformatURL"], ".jpg")
    if path:
        CREDITS.append(f"Image by {h.get('user', 'Pixabay')} on Pixabay: {h.get('pageURL')}")
    return path


def pixabay_video(query, index=0):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return None
    r = _get("https://pixabay.com/api/videos/", params={"key": key, "q": query, "per_page": 10,
                                                        "safesearch": "true"})
    if not r:
        return None
    hits = r.json().get("hits", [])
    if not hits:
        return None
    h = hits[index % len(hits)]
    vids = h.get("videos", {})
    pick = vids.get("medium") or vids.get("large") or vids.get("small")
    if not pick or not pick.get("url"):
        return None
    path = _download(pick["url"], ".mp4")
    if path:
        CREDITS.append(f"Video by {h.get('user', 'Pixabay')} on Pixabay: {h.get('pageURL')}")
    return path


def fetch(query, kind="video", index=0):
    """Returns (path, 'video'|'image') or (None, None)."""
    order = ([pexels_video, pixabay_video, pexels_photo, pixabay_photo] if kind == "video"
             else [pexels_photo, pixabay_photo, pexels_video, pixabay_video])
    for fn in order:
        path = fn(query, index)
        if path:
            return path, ("video" if path.endswith(".mp4") else "image")
    return None, None


def _cover(img):
    h, w = img.shape[:2]
    s = max(W / w, H / h) * 1.12  # a little extra for Ken Burns movement
    return cv2.resize(img, (int(w * s) + 2, int(h * s) + 2), interpolation=cv2.INTER_AREA)


def grade(img, look):
    """Archival look: sepia / cold / plain."""
    f = img.astype(np.float32)
    if look == "sepia":
        g = f.mean(-1, keepdims=True)
        f = g * np.array([1.08, 0.96, 0.78], np.float32) * 0.9 + f * 0.1
    elif look == "bw":
        f = np.repeat(f.mean(-1, keepdims=True), 3, -1)
    elif look == "cold":
        f = f * np.array([0.9, 0.98, 1.08], np.float32)
    f = (f - 128) * 1.08 + 128
    return np.clip(f, 0, 255)


class StockClip:
    def __init__(self, path, kind, look="sepia"):
        self.kind, self.look = kind, look
        self.img = None
        self.cap = None
        if kind == "image":
            im = cv2.imread(path)
            self.img = _cover(im[..., ::-1]) if im is not None else None
        else:
            self.cap = cv2.VideoCapture(path)
            self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 25
            self.last = None
        self.ok = (self.img is not None) or (self.cap is not None and self.cap.isOpened())

    def frame(self, t, p, zoom=(1.0, 1.12)):
        if self.kind == "image":
            base = self.img
        else:
            ok, fr = self.cap.read()
            if not ok:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, fr = self.cap.read()
            if ok:
                self.last = _cover(fr[..., ::-1])
            base = self.last
            if base is None:
                return None
        # Ken Burns: slow zoom + pan
        z = zoom[0] + (zoom[1] - zoom[0]) * p
        bh, bw = base.shape[:2]
        cw, ch = int(W / z * (bw / (W * 1.12))), int(H / z * (bh / (H * 1.12)))
        cw, ch = min(cw, bw), min(ch, bh)
        x0 = int((bw - cw) * (0.3 + 0.4 * p))
        y0 = int((bh - ch) * 0.5)
        crop = base[y0:y0 + ch, x0:x0 + cw]
        out = cv2.resize(crop, (W, H), interpolation=cv2.INTER_LINEAR)
        return grade(out, self.look).astype(np.uint8)

    def close(self):
        if self.cap is not None:
            self.cap.release()
