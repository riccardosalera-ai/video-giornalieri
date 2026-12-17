"""Raccoglie visualizzazioni e interazioni dei post pubblicati (solo lettura).

YouTube: API ufficiale con la chiave OAuth del canale (YT_*).
TikTok e Instagram: quello che Buffer espone sui post inviati.
Scrive output/statistiche.json.
"""
import json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import buffer_api as b
import youtube_playlist as yt

out = {"youtube": [], "buffer": [], "note": []}

# ---------- YouTube ----------
try:
    tok = yt._token()
    ch = yt._api("GET", "channels", tok, params={"part": "snippet,statistics,contentDetails", "mine": "true"})["items"]
    out["youtube_canali"] = [{"id": c["id"], "titolo": c["snippet"]["title"], "stat": c["statistics"]} for c in ch]
    ids = []
    for c in ch:
        up = c["contentDetails"]["relatedPlaylists"]["uploads"]
        pag = None
        while True:
            p = {"part": "contentDetails", "playlistId": up, "maxResults": 50}
            if pag: p["pageToken"] = pag
            r = yt._api("GET", "playlistItems", tok, params=p)
            ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
            pag = r.get("nextPageToken")
            if not pag: break
    for i in range(0, len(ids), 50):
        r = yt._api("GET", "videos", tok, params={"part": "snippet,statistics,contentDetails", "id": ",".join(ids[i:i+50])})
        for v in r.get("items", []):
            out["youtube"].append({"id": v["id"], "titolo": v["snippet"]["title"], "canale": v["snippet"]["channelTitle"],
                                   "pubblicato": v["snippet"]["publishedAt"], "durata": v["contentDetails"]["duration"],
                                   **{k: int(x) for k, x in v["statistics"].items()}})
    # YouTube Analytics (se la chiave ha lo scope): tempo di visione e condivisioni
    try:
        import requests
        r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", timeout=30,
                         headers={"Authorization": f"Bearer {tok}"},
                         params={"ids": "channel==MINE", "startDate": "2026-12-01", "endDate": "2026-12-31",
                                 "metrics": "views,likes,comments,shares,subscribersGained,averageViewDuration,averageViewPercentage",
                                 "dimensions": "video", "sort": "-views", "maxResults": 200})
        out["youtube_analytics"] = r.json() if r.ok else {"errore": r.status_code, "testo": r.text[:300]}
    except Exception as e:
        out["youtube_analytics"] = {"errore": str(e)}
except Exception as e:
    out["note"].append(f"YouTube: {e}")

# ---------- Buffer ----------
def campi(tipo):
    try:
        tp = b.gql('query { __type(name: "%s") { fields { name type { name kind ofType { name kind ofType { name } } } } } }' % tipo)["__type"]
        return tp["fields"] if tp else []
    except Exception as e:
        out["note"].append(f"introspezione {tipo}: {e}")
        return []

post_f = campi("Post")
out["buffer_campi_post"] = [f["name"] for f in post_f]
extra = ""
for f in post_f:
    if any(k in f["name"].lower() for k in ("stat", "metric", "insight", "analytic", "engagement", "interaction")):
        t = f["type"]
        while t.get("ofType"): t = t["ofType"]
        sub = campi(t["name"]) if t.get("name") else []
        if sub:
            semplici = [s["name"] for s in sub if (s["type"].get("kind") in ("SCALAR", "ENUM")) or
                        ((s["type"].get("ofType") or {}).get("kind") in ("SCALAR", "ENUM"))]
            out[f"buffer_campi_{f['name']}"] = [s["name"] for s in sub]
            if semplici:
                extra += " %s { %s }" % (f["name"], " ".join(semplici))
        else:
            extra += " " + f["name"]
try:
    org = b.organization_id()
    base = "id status channelService sentAt dueAt externalLink text"
    try:
        r = b.gql('query($i: PostsInput!) { posts(first: 100, input: $i) { edges { node { %s%s } } } }' % (base, extra),
                  {"i": {"organizationId": org, "filter": {"status": ["sent"]}, "sort": [{"field": "dueAt", "direction": "desc"}]}})
    except RuntimeError as e:
        out["note"].append(f"Buffer con metriche: {e}")
        r = b.gql('query($i: PostsInput!) { posts(first: 100, input: $i) { edges { node { %s } } } }' % base,
                  {"i": {"organizationId": org, "filter": {"status": ["sent"]}, "sort": [{"field": "dueAt", "direction": "desc"}]}})
    out["buffer"] = [e["node"] for e in r["posts"]["edges"]]
except Exception as e:
    out["note"].append(f"Buffer: {e}")

os.makedirs("output", exist_ok=True)
json.dump(out, open("output/statistiche.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: (v if not isinstance(v, list) or len(v) < 5 else f"{len(v)} elementi") for k, v in out.items()}, ensure_ascii=False, indent=1)[:4000])
