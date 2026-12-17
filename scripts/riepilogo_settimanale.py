"""Riepilogo settimanale: visualizzazioni e interazioni dei video della settimana.

Legge le metriche dei post da Buffer (YouTube, Instagram, TikTok), le collega ai video
di data/storico.json e apre una issue che menziona Ricky, cosi' GitHub gli manda un'email.

  BUFFER_API_KEY=... GITHUB_TOKEN=... python scripts/riepilogo_settimanale.py [--giorni 7] [--prova]
"""
import argparse, datetime as dt, json, os, sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "src"))
import buffer_api as b

FORMATI = {None: "Notizia (Gino e Lia)", "freddura": "Freddura (Lampo)", "quiz": "Quiz (Dado)",
           "serie": "Serie del treno", "serie-youtube": "Serie del treno"}
SOCIAL = ("youtube", "instagram", "tiktok")
ETICHETTA = "riepilogo-settimanale"


def post_buffer(dal):
    """Post inviati da Buffer a partire da `dal` (datetime UTC), con le metriche."""
    org = b.organization_id()
    q = """query($i: PostsInput!, $a: String) { posts(first: 50, after: $a, input: $i) {
             pageInfo { hasNextPage endCursor }
             edges { node { id channelService sentAt externalLink text metricsUpdatedAt
                            metrics { type value } } } } }"""
    inp = {"organizationId": org, "filter": {"status": ["sent"]}, "sort": [{"field": "dueAt", "direction": "desc"}]}
    out, cur = [], None
    for _ in range(10):
        r = b.gql(q, {"i": inp, "a": cur})["posts"]
        nodi = [e["node"] for e in r["edges"]]
        out += [n for n in nodi if n.get("sentAt") and n["sentAt"] >= dal.isoformat()]
        if not r["pageInfo"]["hasNextPage"] or (nodi and nodi[-1].get("sentAt", "") < dal.isoformat()):
            break
        cur = r["pageInfo"]["endCursor"]
    return out


def raggruppa(posts):
    storico = json.load(open(os.path.join(QUI, "..", "data", "storico.json")))
    per_id = {}
    for v in storico:
        if isinstance(v.get("buffer"), dict):
            for s in SOCIAL:
                if v["buffer"].get(s):
                    per_id[v["buffer"][s]] = v
    video = {}
    for p in posts:
        v = per_id.get(p["id"])
        if not v:
            continue  # post di altri progetti sullo stesso Buffer (es. musica)
        titolo = v["titolo"].replace("#shorts", "").strip()
        formato = FORMATI.get(v.get("formato"), v.get("formato") or "Notizia (Gino e Lia)")
        if "fondovalle" in titolo.lower():
            formato = "Serie del treno"
        chiave = (formato, v["argomento"]) if formato != "Serie del treno" else (formato, titolo.split("·")[-1].strip())
        g = video.setdefault(chiave, {"titolo": titolo, "formato": formato, "data": v["data"], "social": {}})
        m = {x["type"]: x["value"] for x in (p.get("metrics") or [])}
        g["social"][p["channelService"]] = {**m, "link": p.get("externalLink")}
    for g in video.values():
        for k in ("views", "reactions", "comments", "shares", "saves"):
            g[k] = sum(int(s.get(k) or 0) for s in g["social"].values())
    return sorted(video.values(), key=lambda g: -g["views"])


def n(x):
    return f"{int(x):,}".replace(",", ".")


def testo(video, dal, al):
    owner = os.environ.get("GITHUB_REPOSITORY_OWNER", "")
    tot = {k: sum(g[k] for g in video) for k in ("views", "reactions", "comments", "shares")}
    righe = [f"@{owner} ecco come sono andati i video dal {dal:%d/%m} al {al:%d/%m}.", "",
             f"**{len(video)} video, {n(tot['views'])} visualizzazioni, {n(tot['reactions'])} mi piace, "
             f"{n(tot['comments'])} commenti, {n(tot['shares'])} condivisioni.**", ""]
    if not video:
        return "\n".join(righe + ["Nessun video pubblicato in questi giorni."])
    righe += ["### I più visti", "", "| # | Video | Formato | Visual. | Mi piace | Commenti | YT | IG | TT |",
              "|---|---|---|---|---|---|---|---|---|"]
    for i, g in enumerate(video[:5], 1):
        cella = lambda s: n(g["social"][s].get("views") or 0) if s in g["social"] else "–"
        righe.append(f"| {i} | {g['titolo'][:60]} ({g['data'][8:]}/{g['data'][5:7]}) | {g['formato']} | {n(g['views'])} | "
                     f"{n(g['reactions'])} | {n(g['comments'])} | {cella('youtube')} | {cella('instagram')} | {cella('tiktok')} |")
    righe += ["", "### Per piattaforma", ""]
    for s, nome in (("youtube", "YouTube"), ("instagram", "Instagram"), ("tiktok", "TikTok")):
        vs = [g["social"][s] for g in video if s in g["social"]]
        if vs:
            v = sum(int(x.get("views") or 0) for x in vs)
            righe.append(f"- **{nome}**: {n(v)} visualizzazioni su {len(vs)} video "
                         f"(media {n(v / len(vs))}), {n(sum(int(x.get('reactions') or 0) for x in vs))} mi piace")
    righe += ["", "### Per formato", ""]
    per_f = {}
    for g in video:
        per_f.setdefault(g["formato"], []).append(g)
    for f, gs in sorted(per_f.items(), key=lambda kv: -sum(g["views"] for g in kv[1]) / len(kv[1])):
        v = sum(g["views"] for g in gs)
        righe.append(f"- **{f}**: {len(gs)} video, media {n(v / len(gs))} visualizzazioni, "
                     f"{n(sum(g['comments'] for g in gs))} commenti".replace(" 1 commenti", " 1 commento"))
    piu_commentato = max(video, key=lambda g: (g["comments"], g["reactions"]))
    if piu_commentato["comments"]:
        righe += ["", f"Il video più commentato è **{piu_commentato['titolo'][:60]}** con {piu_commentato['comments']} commenti."]
    righe += ["", "_Dati presi da Buffer. Le metriche si aggiornano con qualche ora di ritardo, "
              "quindi i video degli ultimi giorni possono crescere ancora._"]
    return "\n".join(righe)


def apri_issue(titolo, corpo):
    import requests
    repo, h = os.environ["GITHUB_REPOSITORY"], {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                                                "Accept": "application/vnd.github+json"}
    api = f"https://api.github.com/repos/{repo}"
    esistenti = requests.get(f"{api}/issues?state=all&labels={ETICHETTA}&per_page=10", headers=h, timeout=30).json()
    if any(i.get("title") == titolo for i in esistenti if isinstance(i, dict)):
        print("Riepilogo gia' inviato:", titolo)
        return
    requests.post(f"{api}/labels", headers=h, timeout=30,
                  json={"name": ETICHETTA, "color": "1e88e5", "description": "Statistiche della settimana"})
    for i in esistenti:
        if isinstance(i, dict) and i.get("state") == "open":
            requests.patch(f"{api}/issues/{i['number']}", headers=h, timeout=30, json={"state": "closed"})
    r = requests.post(f"{api}/issues", headers=h, timeout=30, json={"title": titolo, "body": corpo, "labels": [ETICHETTA]})
    r.raise_for_status()
    print("Riepilogo:", r.json()["html_url"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--giorni", type=int, default=7)
    ap.add_argument("--prova", action="store_true", help="stampa il testo senza aprire la issue")
    a = ap.parse_args()
    al = dt.datetime.now(dt.timezone.utc)
    dal = (al - dt.timedelta(days=a.giorni)).replace(hour=0, minute=0, second=0, microsecond=0)
    video = raggruppa(post_buffer(dal))
    corpo = testo(video, dal, al - dt.timedelta(days=1))
    print(corpo)
    if not a.prova:
        apri_issue(f"Riepilogo settimanale dal {dal:%d/%m} al {(al - dt.timedelta(days=1)):%d/%m}", corpo)
