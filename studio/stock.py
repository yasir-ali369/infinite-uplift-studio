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


# Owner rule: no logos / brands / film titles / mismatched religious festivals in stock. Clips whose page title or
# tags mention any of these are skipped and the next result is used.
BLOCKED_WORDS = (
    "jurassic", "disney", "marvel", "netflix", "pixar", "star wars", "starwars", "batman", "superman", "spiderman",
    "spider-man", "harry potter", "pokemon", "nintendo", "playstation", "xbox", "coca cola", "coca-cola", "pepsi", "nike",
    "adidas", "apple logo", "iphone", "macbook", "samsung", "starbucks", "mcdonald", "burger king", "kfc",
    "youtube", "instagram", "facebook", "whatsapp", "tiktok", "twitter", "google", "logo", "brand", "trademark",
    "hanukkah", "menorah", "barbie", "lego", "ferrari", "lamborghini", "tesla", "bmw", "mercedes",
    "green screen", "greenscreen", "chroma", "blue screen", "bluescreen", "mock up", "mockup", "blank screen",
)


def _chroma_clip(path):
    """True if the clip is mostly a flat green/blue chroma screen (owner feedback 010: a blank green screen
    looked like a glitch for 4 seconds). Samples a few frames."""
    try:
        import cv2
        cap = cv2.VideoCapture(path)
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
        bad = 0
        for k in range(4):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * (0.1 + 0.25 * k)))
            ok, fr = cap.read()
            if not ok:
                continue
            fr = cv2.resize(fr, (160, 90)).astype(int)
            b, g, r = fr[..., 0], fr[..., 1], fr[..., 2]
            green = (g > 120) & (g > r * 1.5) & (g > b * 1.5)
            blue = (b > 120) & (b > r * 1.6) & (b > g * 1.3)
            if max(green.mean(), blue.mean()) > 0.18:
                bad += 1
        cap.release()
        return bad >= 1
    except Exception:
        return False


def _blocked(*texts):
    t = " ".join(x or "" for x in texts).lower().replace("-", " ")
    return any(w.replace("-", " ") in t for w in BLOCKED_WORDS)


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
    if _blocked(v.get("url"), " ".join(t for t in v.get("tags", []) if isinstance(t, str))):
        print(f"  stock '{query}': skipped (brand/logo words) {v.get('url')}")
        return "SKIP"
    files = [f for f in v.get("video_files", []) if f.get("width") and f.get("file_type") == "video/mp4"]
    if not files:
        return None
    # smallest file that is still full HD; otherwise the biggest available
    hd = sorted([f for f in files if f["width"] >= 1920], key=lambda f: f["width"])
    files = hd or sorted(files, key=lambda f: -f["width"])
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
    if _blocked(p.get("url"), p.get("alt")):
        print(f"  stock '{query}': skipped (brand/logo words) {p.get('url')}")
        return "SKIP"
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
    if _blocked(h.get("pageURL"), h.get("tags")):
        print(f"  stock '{query}': skipped (brand/logo words) {h.get('pageURL')}")
        return "SKIP"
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
    if _blocked(h.get("pageURL"), h.get("tags")):
        print(f"  stock '{query}': skipped (brand/logo words) {h.get('pageURL')}")
        return "SKIP"
    vids = h.get("videos", {})
    pick = vids.get("large") or vids.get("medium") or vids.get("small")
    if not pick or not pick.get("url"):
        return None
    path = _download(pick["url"], ".mp4")
    if path:
        CREDITS.append(f"Video by {h.get('user', 'Pixabay')} on Pixabay: {h.get('pageURL')}")
    return path


# Only licences that need NO attribution (owner rule: description never mentions stock/how it was made)
COMMONS_OK = ("public domain", "pd", "cc0")


def commons_photo(query, index=0):
    """Wikimedia Commons image with a free licence (public domain / CC0 / CC BY).
    House rule: only places, maps, objects, documents - never photos of real people."""
    r = _get("https://commons.wikimedia.org/w/api.php",
             headers={"User-Agent": "InfiniteUpliftStudio/1.0 (github.com/yasir-ali369)"},
             params={"action": "query", "format": "json", "generator": "search",
                     "gsrsearch": f"{query} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 15,
                     "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 1920})
    if not r:
        return None
    pages = sorted(r.json().get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    good = []
    for pg in pages:
        ii = (pg.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value", "").lower()
        if ii.get("width", 0) < 900 or not any(lic.startswith(k) for k in COMMONS_OK) or "sa" in lic.replace("-", " ").split():
            continue
        good.append((pg, ii, lic, meta))
    if not good:
        return None
    pg, ii, lic, meta = good[index % len(good)]
    url = ii.get("thumburl") or ii.get("url")
    path = _download(url, ".jpg")
    if path:
        import re
        artist = re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", "Unknown")).strip()
        CREDITS.append(f"{pg.get('title')} by {artist} ({lic}), Wikimedia Commons: "
                       f"{ii.get('descriptionurl', '')}")
    return path


def fetch(query, kind="video", index=0, source=None):
    """Returns (path, 'video'|'image') or (None, None)."""
    if source == "commons":
        path = commons_photo(query, index)
        if path:
            return path, "image"
    # Owner rule: use BOTH APIs. Alternate which one goes first per query, and never reuse a clip in one video.
    first_pixabay = int(hashlib.md5(query.encode()).hexdigest(), 16) % 2 == 1
    vids = [pixabay_video, pexels_video] if first_pixabay else [pexels_video, pixabay_video]
    pics = [pixabay_photo, pexels_photo] if first_pixabay else [pexels_photo, pixabay_photo]
    order = vids + pics if kind == "video" else pics + vids
    for fn in order:
        for i in range(index, index + 6):
            path = fn(query, i)
            if path == "SKIP":
                continue
            if not path:
                break
            if path.endswith(".mp4") and _chroma_clip(path):
                print(f"  stock '{query}': skipped (green/blue screen clip)")
                continue
            if path not in USED:
                USED.add(path)
                print(f"  stock '{query}' -> {CREDITS[-1] if CREDITS else path}")
                return path, ("video" if path.endswith(".mp4") else "image")
    return None, None


USED = set()  # clips already used in this render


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
    def __init__(self, path, kind, look="sepia", start=0.0):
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
            if start:
                n = self.cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, int(min(start * self.fps, max(0, n - 30))))
            self.step = self.fps / 24.0  # play at real speed in a 24 fps video
            self.pos = 1.0
        self.ok = (self.img is not None) or (self.cap is not None and self.cap.isOpened())

    def frame(self, t, p, zoom=(1.0, 1.12)):
        if self.kind == "image":
            base = self.img
        else:
            # read as many source frames as needed to keep real-time speed
            self.pos += self.step
            ok, fr = True, None
            while self.pos >= 1.0:
                ok, f2 = self.cap.read()
                if not ok:
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    ok, f2 = self.cap.read()
                if ok:
                    fr = f2
                self.pos -= 1.0
            if fr is not None:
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
