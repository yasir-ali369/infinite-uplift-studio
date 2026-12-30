"""Owner's fixed settings on every short in uploads.json that does not have them yet: language Hindi (video + title/description), not made for kids,
AI = No, paid promotion = No. Title, description, tags, privacy and publish time are read first and sent back unchanged. Needs the Google keys."""
import json, os, sys
import requests
log = "shorts/uploads.json"; done = json.load(open(log)); todo = {s: v for s, v in done.items() if v.get("settings") != "ok"}
key = [os.environ.get(k, "") for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")]
print("without settings:", list(todo))
if not all(key): print("YouTube keys are not set: nothing changed"); sys.exit(0)
r = requests.post("https://oauth2.googleapis.com/token", data=dict(client_id=key[0], client_secret=key[1], refresh_token=key[2], grant_type="refresh_token"), timeout=60)
if r.status_code != 200: sys.exit(f"Google sign-in failed: {r.json().get('error')}")
H = {"Authorization": "Bearer " + r.json()["access_token"]}; api = "https://www.googleapis.com/youtube/v3/"
ch = requests.get(api + "channels?part=snippet&mine=true", headers=H, timeout=60).json().get("items", [])
if not ch or ch[0]["snippet"]["title"].strip() != "Infinite Uplift": sys.exit("STOP: the keys belong to another channel")
for slug, v in todo.items():
    it = requests.get(api + f"videos?part=snippet,status&id={v['id']}", headers=H, timeout=60).json().get("items", [])
    if not it or it[0]["snippet"]["channelId"] != ch[0]["id"]: print("not found:", slug); continue
    sn, st = it[0]["snippet"], it[0]["status"]
    snip = {k: sn[k] for k in ("title", "description", "tags", "categoryId") if k in sn}; snip.update(defaultLanguage="hi", defaultAudioLanguage="hi")
    stat = {k: st[k] for k in ("privacyStatus", "publishAt", "license", "embeddable", "publicStatsViewable") if k in st}; stat.update(selfDeclaredMadeForKids=False, containsSyntheticMedia=False)
    u = requests.put(api + "videos?part=snippet,status,paidProductPlacementDetails", headers=H, json={"id": v["id"], "snippet": snip, "status": stat, "paidProductPlacementDetails": {"hasPaidProductPlacement": False}}, timeout=60)
    print(slug, u.status_code, "" if u.ok else u.text[:300])
    if u.ok: v["settings"] = "ok"
json.dump(done, open(log, "w"), ensure_ascii=False, indent=1)
