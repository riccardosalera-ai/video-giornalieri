"""Scelta mattutina dell'argomento tramite una issue di GitHub.

Ogni mattina il bot apre una issue con 3 proposte e menziona Ricky: GitHub gli manda un'email.
Ricky risponde all'email (o commenta la issue) con 1, 2 o 3, oppure scrive un argomento suo,
e la risposta fa partire il video.
"""
import base64, json, os, re
import requests

API = "https://api.github.com"
ETICHETTA = "argomenti-del-giorno"


def _h():
    return {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"}


def _repo():
    return os.environ["GITHUB_REPOSITORY"]


def _req(metodo, path, **kw):
    r = requests.request(metodo, f"{API}/repos/{_repo()}{path}", headers=_h(), timeout=30, **kw)
    if r.status_code >= 300:
        raise RuntimeError(f"GitHub {metodo} {path}: {r.status_code} {r.text[:300]}")
    return r.json() if r.text else {}


def _assicura_etichetta():
    try:
        _req("POST", "/labels", json={"name": ETICHETTA, "color": "f9a825",
                                      "description": "Proposte del mattino per il video"})
    except RuntimeError:
        pass  # esiste gia'


def chiudi_vecchie():
    for i in _req("GET", f"/issues?state=open&labels={ETICHETTA}&per_page=50"):
        # chiusa senza commento: un commento arriverebbe a Ricky come un'email senza argomenti
        _req("PATCH", f"/issues/{i['number']}", json={"state": "closed", "state_reason": "not_planned"})


def gia_inviate(oggi_txt):
    titolo = f"Argomenti del {oggi_txt}:"
    return any(i["title"].startswith(titolo) for i in _req("GET", f"/issues?state=all&labels={ETICHETTA}&per_page=10"))


def apri_proposte(oggi_txt, proposte):
    _assicura_etichetta()
    chiudi_vecchie()
    owner = os.environ.get("GITHUB_REPOSITORY_OWNER", "")
    righe = [f"@{owner} buongiorno! Ecco le proposte per il video di oggi.", "",
             "**Rispondi a questa email con 1, 2 o 3** (oppure commenta qui). Puoi anche scrivere un argomento tuo, "
             "per esempio: *i pinguini che fanno il bagno di Natale*. Appena rispondi creo il video e lo pubblico.", ""]
    for n, p in enumerate(proposte, 1):
        righe += [f"### {n}. {p.get('argomento')}", "", f"{p.get('perche_oggi', '')}", "",
                  f"Lo spunto comico: _{p.get('spunto_comico', '')}_", ""]
        fonti = [f for f in p.get("fonti", []) if isinstance(f, str) and f.startswith("http")][:2]
        if fonti:
            righe += ["Fonti: " + ", ".join(f"[{k + 1}]({f})" for k, f in enumerate(fonti)), ""]
    righe += ["Se non rispondi, oggi non esce nessun video.", "",
              "<!-- proposte:" + base64.b64encode(json.dumps(proposte, ensure_ascii=False).encode()).decode() + " -->"]
    issue = _req("POST", "/issues", json={"title": f"Argomenti del {oggi_txt}: rispondi 1, 2 o 3",
                                          "body": "\n".join(righe), "labels": [ETICHETTA]})
    print("Issue con le proposte:", issue["html_url"])
    return issue


PAROLE = {"uno": 1, "primo": 1, "prima": 1, "due": 2, "secondo": 2, "seconda": 2, "tre": 3, "terzo": 3, "terza": 3}


def interpreta(commento):
    """Restituisce (numero, None) oppure (None, argomento libero) oppure (None, None)."""
    testo = "\n".join(r for r in (commento or "").splitlines() if not r.lstrip().startswith(">")).strip()
    testo = re.split(r"\n\s*(?:--\s*$|On .+wrote:|Il giorno .+ha scritto:)", testo)[0].strip()
    if not testo:
        return None, None
    m = re.match(r"^\W*(?:n\.?|numero|il|la|opzione|scelgo|vada per|voglio)?\s*([1-3])(?!\d)", testo, re.I)
    if m:
        return int(m.group(1)), None
    prima = re.sub(r"[^\w\s]", " ", testo.lower()).split()
    if prima and len(prima) <= 3:
        for w in prima:
            if w in PAROLE:
                return PAROLE[w], None
    if len(testo) >= 4:
        return None, testo[:300]
    return None, None


def leggi_issue(numero):
    issue = _req("GET", f"/issues/{numero}")
    m = re.search(r"<!-- proposte:([A-Za-z0-9+/=]+) -->", issue.get("body") or "")
    return issue, (json.loads(base64.b64decode(m.group(1))) if m else [])


def commento_evento():
    """Il commento che ha fatto partire il run (dal file dell'evento di GitHub): (id, testo) oppure (None, "")."""
    try:
        ev = json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8"))
        c = ev.get("comment") or {}
        return c.get("id"), c.get("body") or ""
    except (KeyError, OSError, ValueError):
        return None, ""


def cancella_email_citata(cid, testo):
    """Una risposta via email cita tutta l'email di GitHub, con i link personali per le notifiche:
    con il repository pubblico non deve restare visibile. La scelta resta nel commento "Ricevuto!" del bot."""
    if cid and re.search(r"email_token|unsubscribe|ha scritto:|wrote:", testo or ""):
        try:
            _req("DELETE", f"/issues/comments/{cid}")
            print("Risposta email cancellata dalla issue (conteneva l'email citata)")
        except RuntimeError as e:
            print("Risposta email non cancellata:", e)


def commenta(numero, testo):
    _req("POST", f"/issues/{numero}/comments", json={"body": testo})


def chiudi(numero):
    _req("PATCH", f"/issues/{numero}", json={"state": "closed", "state_reason": "completed"})
