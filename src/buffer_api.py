"""Pubblicazione tramite Buffer (YouTube Shorts, Instagram Reels, TikTok).

Documentazione: https://developers.buffer.com
"""
import base64, os, time
import requests

GQL = "https://api.buffer.com"
UPLOAD = "https://uploads.buffer.com/uploads"


def _headers():
    tok = os.environ.get("BUFFER_API_KEY")
    if not tok:
        raise RuntimeError("Manca il secret BUFFER_API_KEY")
    return {"Authorization": f"Bearer {tok}"}


def gql(query, variables=None):
    r = requests.post(GQL, json={"query": query, "variables": variables or {}}, headers=_headers(), timeout=60)
    data = r.json() if r.headers.get("content-type", "").startswith("application/json") else {"raw": r.text}
    if r.status_code >= 400 or data.get("errors"):
        raise RuntimeError(f"Buffer {r.status_code}: {str(data)[:800]}")
    return data["data"]


def organization_id():
    oid = os.environ.get("BUFFER_ORG_ID")
    if oid:
        return oid
    orgs = gql("query { account { organizations { id name } } }")["account"]["organizations"]
    return orgs[0]["id"]


def channels(org):
    q = "query($o: OrganizationId!) { channels(input: {organizationId: $o}) { id name displayName service isQueuePaused } }"
    try:
        return gql(q, {"o": org})["channels"]
    except RuntimeError:
        q = 'query { channels(input: {organizationId: "%s"}) { id name displayName service isQueuePaused } }' % org
        return gql(q)["channels"]


def upload_video(path, org):
    size = os.path.getsize(path)
    meta = "filename {},organizationId {}".format(
        base64.b64encode(os.path.basename(path).encode()).decode(), base64.b64encode(org.encode()).decode())
    h = {**_headers(), "Tus-Resumable": "1.0.0", "Content-Type": "application/offset+octet-stream",
         "Upload-Length": str(size), "Upload-Metadata": meta}
    with open(path, "rb") as f:
        r = requests.post(UPLOAD, data=f, headers=h, timeout=600)
    if r.status_code >= 300:
        raise RuntimeError(f"Upload Buffer {r.status_code}: {r.text[:500]}")
    asset = r.json()
    asset_id = asset.get("id") or asset.get("asset", {}).get("id")
    wait = 5
    while asset.get("status") not in (None, "ready"):
        if asset.get("status") == "failed":
            raise RuntimeError(f"Buffer: elaborazione video fallita {asset}")
        time.sleep(wait); wait = min(wait * 2, 60)
        q = 'query { assets(input: {organizationId: "%s", ids: ["%s"]}) { edges { node { id status type } } } }' % (org, asset_id)
        asset = gql(q)["assets"]["edges"][0]["node"]
    return asset_id


CREATE = """
mutation($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess { post { id } }
    ... on MutationError { message }
  }
}"""


def _metadata(service, titolo):
    if service == "youtube":
        return {"youtube": {"title": titolo[:100], "privacy": "public", "madeForKids": False,
                            "isAiGenerated": True, "categoryId": "23"}}
    if service == "instagram":
        return {"instagram": {"type": "reel", "shouldShareToFeed": True, "isAiGenerated": True}}
    if service == "tiktok":
        return {"tiktok": {"isAiGenerated": True}}
    return None


def create_post(channel, asset_id, testo, titolo, bozza):
    base = {"text": testo, "channelId": channel["id"], "schedulingType": "automatic",
            "mode": "addToQueue" if bozza else "shareNow",
            "assets": [{"video": {"id": asset_id, "metadata": {"thumbnailOffset": 1500}}}]}
    if bozza:
        base["saveToDraft"] = True
    meta = _metadata(channel["service"], titolo)
    tentativi = [dict(base, metadata=meta)] if meta else []
    if channel["service"] == "youtube":  # YouTube richiede almeno il titolo
        tentativi.append(dict(base, metadata={"youtube": {"title": titolo[:100]}}))
    tentativi.append(base)
    ultimo = None
    for inp in tentativi:
        try:
            res = gql(CREATE, {"input": inp})["createPost"]
        except RuntimeError as e:
            ultimo = str(e)
            continue
        if res.get("post"):
            return res["post"]["id"]
        ultimo = res.get("message")
    raise RuntimeError(f"Post non creato su {channel['service']}: {ultimo}")


def stato_post(post_id):
    try:
        n = gql('query($i: PostInput!) { post(input: $i) { status error { message } } }', {"i": {"id": post_id}})["post"]
        return n.get("status"), (n.get("error") or {}).get("message")
    except Exception as e:
        return None, str(e)


def youtube_attesa(margine=300):
    """Buffer fa passare al massimo 2 video YouTube nelle ultime 24 ore (non per giorno di calendario).
    Restituisce quanti secondi aspettare perche' si liberi un posto (0 = si puo' pubblicare subito)."""
    import datetime as dt
    org = organization_id()
    r = gql('query($i: PostsInput!) { posts(first: 30, input: $i) { edges { node { status channelService sentAt dueAt } } } }',
            {"i": {"organizationId": org, "sort": [{"field": "dueAt", "direction": "desc"}]}})
    ora = dt.datetime.now(dt.timezone.utc)
    usciti = []
    for e in r["posts"]["edges"]:
        n = e["node"]
        if n["channelService"] != "youtube" or n["status"] not in ("sent", "sending"):
            continue
        t = dt.datetime.fromisoformat((n.get("sentAt") or n["dueAt"]).replace("Z", "+00:00"))
        if ora - t < dt.timedelta(hours=24):
            usciti.append(t)
    if len(usciti) < 2:
        return 0
    libero = sorted(usciti)[-2] + dt.timedelta(hours=24, seconds=margine)
    return max(0, int((libero - ora).total_seconds()))


def pubblica(video_path, testi, bozza=True, servizi=None):
    org = organization_id()
    servizi = servizi or [s.strip() for s in os.environ.get("BUFFER_SERVIZI", "youtube,instagram,tiktok").split(",")]
    chans = [c for c in channels(org) if c["service"] in servizi]
    if not chans:
        raise RuntimeError("Nessun canale YouTube/Instagram/TikTok collegato a Buffer")
    asset = upload_video(video_path, org)
    esiti = {}
    for c in chans:
        testo = testi["didascalia"] if c["service"] != "youtube" else testi["didascalia"]
        try:
            esiti[c["service"]] = create_post(c, asset, testo, testi["titolo_youtube"], bozza)
            print(f"{'Bozza creata' if bozza else 'Pubblicato'} su {c['service']} ({c.get('displayName') or c['name']})")
        except RuntimeError as e:
            esiti[c["service"]] = f"ERRORE: {e}"
            print(e)
    # Buffer accetta il post e poi puo' rifiutarlo (es. limite giornaliero di YouTube): controllo l'esito vero
    if not bozza:
        import time
        for _ in range(12):
            attesa = [k for k, v in esiti.items() if not str(v).startswith("ERRORE") and stato_post(v)[0] in ("sending", "scheduled", None)]
            if not attesa:
                break
            time.sleep(15)
        for k, v in list(esiti.items()):
            if str(v).startswith("ERRORE"):
                continue
            st, err = stato_post(v)
            if st == "error":
                esiti[k] = f"ERRORE: {err}"
                print(f"{k}: {err}")
    return esiti
