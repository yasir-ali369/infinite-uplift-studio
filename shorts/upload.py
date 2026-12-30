"""Upload a finished short with the official YouTube API, private until its publish time.
python shorts/upload.py shorts/NNN-slug video.mp4   (needs YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN from GitHub Secrets)
Without the secrets it only checks the data (dry run)."""
import datetime as dt, json, os, sys
import requests
folder, video = sys.argv[1], sys.argv[2]
p = json.load(open(f"{folder}/publish.json", encoding="utf-8")); log = "shorts/uploads.json"
done = json.load(open(log)) if os.path.exists(log) else {}
slug = os.path.basename(folder.rstrip("/"))
if slug in done: print(f"NOT uploaded again: {slug} is already on YouTube {done[slug]}"); sys.exit(0)
assert 0 < len(p["title"]) <= 100 and len(p["description"].encode()) < 5000 and not set("<>") & set(p["title"] + p["description"])
status = {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False}   # cartoon drawings only; never for realistic fake footage
if p.get("publish_pkt"):                       # "2027-01-02 18:00" Pakistan time
    at = dt.datetime.strptime(p["publish_pkt"], "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone(dt.timedelta(hours=5)))
    if at < dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=20): sys.exit(f"publish time {p['publish_pkt']} is already over: set a new one")
    status["publishAt"] = at.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
body = {"snippet": {"title": p["title"], "description": p["description"], "tags": p.get("tags", []), "categoryId": p.get("category", "27"), "defaultLanguage": "hi", "defaultAudioLanguage": "hi"}, "status": status, "paidProductPlacementDetails": {"hasPaidProductPlacement": False}}
print(json.dumps(body, ensure_ascii=False, indent=1))
key = [os.environ.get(k, "") for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")]
if not all(key): print("DRY RUN: YouTube secrets are not set, nothing uploaded"); sys.exit(0)
r = requests.post("https://oauth2.googleapis.com/token", data=dict(client_id=key[0], client_secret=key[1], refresh_token=key[2], grant_type="refresh_token"), timeout=60)
if r.status_code != 200: sys.exit(f"Google sign-in failed: {r.json().get('error')}")
H = {"Authorization": "Bearer " + r.json()["access_token"]}
ch = requests.get("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true", headers=H, timeout=60).json().get("items", [])
name = ch[0]["snippet"]["title"] if ch else None; print("channel:", name)
if (name or "").strip() != p["channel"]: sys.exit(f"STOP: connected channel is {name!r}, this short is for {p['channel']!r}")
r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status,paidProductPlacementDetails", headers={**H, "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(os.path.getsize(video))}, json=body, timeout=60)
if r.status_code != 200: sys.exit(f"YouTube refused: {r.text[:600]}")
r = requests.put(r.headers["Location"], headers={**H, "Content-Type": "video/mp4"}, data=open(video, "rb"), timeout=1800)
if r.status_code not in (200, 201): sys.exit(f"Upload failed: {r.text[:600]}")
v = r.json(); done[slug] = {"id": v["id"], "publish_pkt": p.get("publish_pkt"), "settings": "ok"}
json.dump(done, open(log, "w"), ensure_ascii=False, indent=1); print("UPLOADED", done[slug])
