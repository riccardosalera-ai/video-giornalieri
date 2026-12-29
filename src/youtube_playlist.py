"""Mette i video pubblicati (da Buffer) in una playlist dedicata del canale YouTube.

Serve una chiave OAuth di YouTube nei secret: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.
Senza quei secret non fa nulla. La playlist si crea da sola la prima volta.
"""
import os, time
import requests

API = "https://www.googleapis.com/youtube/v3"
NOME = os.environ.get("YT_PLAYLIST") or "Gino e Lia: la notizia del giorno"


def configurato():
    return all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))


def _token():
    r = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"})
    if r.status_code != 200:
        raise RuntimeError(f"Chiave YouTube non valida: {r.text[:200]}")
    return r.json()["access_token"]


def _api(metodo, path, token, **kw):
    r = requests.request(metodo, f"{API}/{path}", headers={"Authorization": f"Bearer {token}"}, timeout=30, **kw)
    if r.status_code >= 300:
        raise RuntimeError(f"YouTube {path}: {r.status_code} {r.text[:300]}")
    return r.json()


def playlist(token, nome=None):
    nome = nome or NOME
    pagina = None
    while True:
        p = {"part": "snippet", "mine": "true", "maxResults": 50}
        if pagina:
            p["pageToken"] = pagina
        r = _api("GET", "playlists", token, params=p)
        for pl in r.get("items", []):
            if pl["snippet"]["title"].strip().lower() == nome.lower():
                return pl["id"]
        pagina = r.get("nextPageToken")
        if not pagina:
            break
    r = _api("POST", "playlists", token, params={"part": "snippet,status"}, json={
        "snippet": {"title": nome, "description": "Ogni giorno un nuovo video animato: notizie positive, freddure e quiz.",
                    "defaultLanguage": "it"},
        "status": {"privacyStatus": "public"}})
    print("Playlist creata:", nome)
    time.sleep(10)
    return r["id"]


def _norm(t):
    import re
    t = (t or "").lower().replace("#shorts", "")
    return " ".join(re.sub(r"[^\w\s]", " ", t).split())


def trova_video(token, titolo, attesa=900):
    """Cerca tra gli ultimi caricamenti del canale il video con quel titolo (Buffer lo carica con un po' di ritardo)."""
    uploads = _api("GET", "channels", token, params={"part": "contentDetails", "mine": "true"})["items"][0][
        "contentDetails"]["relatedPlaylists"]["uploads"]
    fine = time.time() + attesa
    while True:
        r = _api("GET", "playlistItems", token, params={"part": "snippet", "playlistId": uploads, "maxResults": 50})
        b = _norm(titolo)
        items = r.get("items", [])
        # prima il titolo identico: i titoli della serie hanno lo stesso inizio e cambia solo il numero dell'episodio
        for it in items:
            if _norm(it["snippet"]["title"]) == b:
                return it["snippet"]["resourceId"]["videoId"]
        for it in items:  # titolo accorciato da YouTube (oltre i 100 caratteri): va bene solo se e' l'inizio del nostro
            t = it["snippet"]["title"]
            if len(t) >= 95 and b.startswith(_norm(t)):
                return it["snippet"]["resourceId"]["videoId"]
        if time.time() > fine:
            print("Titoli sul canale:", [it["snippet"]["title"] for it in r.get("items", [])][:15])
            return None
        time.sleep(60)


def aggiungi(titolo, attesa=900, nome=None):
    token = _token()
    pl = playlist(token, nome)
    vid = trova_video(token, titolo, attesa)
    if not vid:
        raise RuntimeError(f"Video \"{titolo}\" non trovato sul canale")
    try:
        gia = _api("GET", "playlistItems", token, params={"part": "snippet", "playlistId": pl, "videoId": vid}).get("items")
    except RuntimeError:
        gia = None  # playlist appena creata: YouTube a volte non la vede ancora
    if not gia:
        _api("POST", "playlistItems", token, params={"part": "snippet"},
             json={"snippet": {"playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": vid}}})
    print(f"Video aggiunto alla playlist {nome or NOME}: https://youtu.be/{vid}")
    return f"https://www.youtube.com/playlist?list={pl}"


def carica(video, titolo, descrizione, nome_playlist=None):
    """Carica il video direttamente sul canale con l'API di YouTube (Buffer gratuito non pubblica piu' su YouTube)."""
    token = _token()
    meta = {"snippet": {"title": titolo[:100], "description": descrizione[:4900], "categoryId": "23",
                        "defaultLanguage": "it"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": True}}
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos",
                      params={"uploadType": "resumable", "part": "snippet,status"}, timeout=60, json=meta,
                      headers={"Authorization": f"Bearer {token}", "X-Upload-Content-Type": "video/mp4",
                               "X-Upload-Content-Length": str(os.path.getsize(video))})
    if r.status_code >= 300:
        raise RuntimeError(f"YouTube upload: {r.status_code} {r.text[:300]}")
    with open(video, "rb") as f:
        r = requests.put(r.headers["Location"], data=f, timeout=600,
                         headers={"Authorization": f"Bearer {token}", "Content-Type": "video/mp4"})
    if r.status_code >= 300:
        raise RuntimeError(f"YouTube upload: {r.status_code} {r.text[:300]}")
    v = r.json()
    vid = v["id"]
    print(f"Pubblicato su youtube (API diretta): https://youtu.be/{vid} stato {v.get('status', {}).get('privacyStatus')}"
          f" {v.get('status', {}).get('uploadStatus')}")
    esito = {"youtube": vid}
    try:
        pl = playlist(token, nome_playlist)
        _api("POST", "playlistItems", token, params={"part": "snippet"},
             json={"snippet": {"playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": vid}}})
        print(f"Video aggiunto alla playlist {nome_playlist or NOME}: https://youtu.be/{vid}")
        esito["playlist"] = f"https://www.youtube.com/playlist?list={pl}"
    except Exception as e:
        esito["playlist"] = f"ERRORE: {e}"
    return esito
