"""Pipeline giornaliera: argomento -> copione -> voci -> video -> pubblicazione.

Uso:
  python src/main.py --modalita bozza      # crea il video e lo mette in bozza su Buffer (approvazione)
  python src/main.py --modalita pubblica   # pubblica subito
  python src/main.py --modalita nessuna    # crea solo il video (prova)
  python src/main.py --demo                # nessuna API: copione di esempio e voce finta
  python src/main.py --proposte            # apre la issue con i 3 argomenti del mattino (email a Ricky)
  python src/main.py --issue 12 --modalita pubblica   # usa la risposta di Ricky (env COMMENTO) alla issue 12
"""
import argparse, datetime, json, os, sys
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render
from cast import CAST

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORICO = os.path.join(ROOT, "data/storico.json")

DEMO = {
    "titolo_schermo": "Oggi si consegnano i Nobel",
    "ambientazione": "palco",
    "accessori": {"GINO": ["papillon"], "LIA": ["corona"], "TINA": ["occhiali_tondi"]},
    "battute": [
        {"chi": "LIA", "testo": "Gino! Oggi a Stoccolma consegnano i premi Nobel!"},
        {"chi": "GINO", "testo": "Bello. E a me chi lo dà un premio per essermi svegliato alle sei?"},
        {"chi": "LIA", "testo": "Lo sai che Alfred Nobel aveva inventato la dinamite?"},
        {"chi": "TINA", "testo": "Collegamento da Stoccolma: qui è tutto un luccichio!"},
        {"chi": "GINO", "testo": "Io un premio lo vincerei. Categoria: pisolino."},
    ],
}


def carica_storico():
    if os.path.exists(STORICO):
        return json.load(open(STORICO, encoding="utf-8"))
    return []


def salva_storico(storico):
    with open(STORICO, "w", encoding="utf-8") as f:
        json.dump(storico, f, ensure_ascii=False, indent=2)


BORBOTTIO = []  # personaggi rimasti senza voce vera


def crea_voci(battute, out_dir):
    """Una registrazione per battuta (sincronia perfetta). Se le voci gratuite del giorno non bastano,
    ripiega su una sola registrazione per personaggio divisa sulle pause."""
    import gemini
    voci = [None] * len(battute)
    for chi, c in CAST.items():
        idx = [i for i, b in enumerate(battute) if b["chi"] == chi]
        if not idx:
            continue
        try:
            for i in idx:
                wav = gemini.speak(battute[i]["testo"], c["voce"], c["stile_voce"])
                open(os.path.join(out_dir, f"battuta-{i + 1:02d}-{chi.lower()}.wav"), "wb").write(wav)
                voci[i] = render.read_wav(wav)
            continue
        except Exception as e:
            print(f"Voci per battuta non disponibili per {chi} ({e}); provo una registrazione unica")
        mancanti = [i for i in idx if voci[i] is None]
        testo = "\n\n".join(battute[i]["testo"] for i in mancanti)
        try:
            wav = gemini.speak(testo, c["voce"], c["stile_voce"] + ". Fai una pausa netta di un secondo tra una frase e l'altra")
            open(os.path.join(out_dir, f"voce-{chi.lower()}.wav"), "wb").write(wav)
            pezzi = render.split_on_pauses(render.read_wav(wav, trim=False), len(mancanti), [battute[i]["testo"] for i in mancanti])
            if pezzi is None:
                raise RuntimeError("divisione non riuscita")
            for i, p in zip(mancanti, pezzi):
                voci[i] = p
        except Exception as e:
            print(f"Voce di {chi} non disponibile ({e}); uso il borbottio")
            BORBOTTIO.append(chi)
            for i in mancanti:
                voci[i] = render.babble(battute[i]["testo"], {"GINO": 120, "LIA": 260, "TINA": 200}.get(chi, 200))
    return voci


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modalita", default=os.environ.get("MODALITA", "bozza"), choices=["bozza", "pubblica", "nessuna"])
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--proposte", action="store_true")
    ap.add_argument("--issue", type=int)
    ap.add_argument("--formato", choices=["notizia", "freddura", "quiz", "serie", "serie-youtube"], default="notizia")
    ap.add_argument("--playlist", help="aggiunge alla playlist il video YouTube con questo titolo ('ultimo' = l'ultimo pubblicato)")
    args = ap.parse_args()

    if args.playlist:
        import youtube_playlist
        titolo = args.playlist
        if titolo == "tutti":  # rimette in playlist tutti i video pubblicati che non ci sono finiti
            nomi = {"freddura": "Lampo: la freddura del giorno", "quiz": "Dado: il quiz del giorno"}
            for v in carica_storico():
                pl = str((v.get("buffer") or {}).get("playlist", "")) if isinstance(v.get("buffer"), dict) else ""
                if v.get("modalita") != "pubblica" or not v.get("titolo") or pl.startswith("https://"):
                    continue
                try:
                    print(youtube_playlist.aggiungi(v["titolo"], attesa=0, nome=nomi.get(v.get("formato"))))
                except Exception as e:
                    print(f"Non aggiunto: {v['titolo']} ({e})")
            return
        if titolo == "ultimo":
            titolo = next(s["titolo"] for s in reversed(carica_storico()) if s.get("modalita") == "pubblica")
        nome = PLAYLIST_SERIE if "fondovalle" in titolo.lower() else None
        print(youtube_playlist.aggiungi(titolo, attesa=0, nome=nome))
        return

    if args.proposte:
        return main_proposte()
    if args.issue:
        import scelta
        issue, lista = scelta.leggi_issue(args.issue)
        if issue.get("state") == "closed":  # video di oggi gia' fatto (es. due risposte di fila)
            print("Proposte gia' chiuse: il video di oggi e' gia' stato fatto")
            return
        cid, testo = scelta.commento_evento()
        numero, libero = scelta.interpreta(os.environ.get("COMMENTO") or testo)
        scelta.cancella_email_citata(cid, testo)
        if numero and numero <= len(lista):
            scelta_notizia = lista[numero - 1]
        elif libero:
            scelta_notizia = {"richiesta": libero}
        else:
            scelta.commenta(args.issue, "Non ho capito la scelta: rispondi solo con 1, 2 o 3, oppure scrivi un argomento.")
            return
        scelta.commenta(args.issue, f"Ricevuto! Creo il video su: **{scelta_notizia.get('argomento') or libero}**. "
                        "Tra circa 10 minuti ti scrivo qui com'è andata.")
        try:
            esito = crea_video(args, scelta_notizia)
            scelta.commenta(args.issue, esito)
            scelta.chiudi(args.issue)
        except Exception as e:
            scelta.commenta(args.issue, f"Qualcosa non ha funzionato e il video non è uscito: `{str(e)[:300]}`. "
                            "Puoi riprovare rispondendo di nuovo con il numero.")
            raise
        return
    if args.formato != "notizia":
        return crea_formato(args)
    crea_video(args, None)


QUIZ = os.path.join(ROOT, "data/quiz.json")
# GitHub a volte fa partire gli orari programmati con ore di ritardo: fuori da queste fasce (ora italiana) non si fa nulla
FASCE = {"proposte": (6, 12), "serie": (13, 16), "freddura": (19, 22), "quiz": (19, 22)}
SPECIALI = os.path.join(ROOT, "speciali")


def fuori_orario(cosa):
    if os.environ.get("GITHUB_EVENT_NAME") != "schedule":
        return False
    ora = datetime.datetime.now(ZoneInfo("Europe/Rome")).hour
    da, a = FASCE[cosa]
    if da <= ora < a:
        return False
    print(f"Orario programmato arrivato in ritardo ({ora}:00): {cosa} si fa solo tra le {da} e le {a}")
    return True


def pubblica_speciale(args, oggi, cartella):
    """Video gia' pronto (es. un episodio della serie del treno) in speciali/<data>-<formato>/: video.mp4 + testi.json."""
    video = os.path.join(cartella, "video.mp4")
    testi = json.load(open(os.path.join(cartella, "testi.json"), encoding="utf-8"))
    print(f"Video pronto per oggi: {cartella} ({testi['titolo_youtube']})")
    esiti = None
    if args.modalita != "nessuna":
        import buffer_api
        servizi = [x.strip() for x in os.environ.get(f"SERVIZI_{args.formato.upper()}", "tiktok,instagram").split(",")]
        esiti = buffer_api.pubblica(video, testi, bozza=(args.modalita == "bozza"), servizi=servizi)
    storico = carica_storico()
    storico.append({"data": oggi.isoformat(), "formato": args.formato, "argomento": os.path.basename(cartella),
                    "tipo": "speciale", "titolo": testi.get("titolo_youtube"), "modalita": args.modalita, "buffer": esiti})
    salva_storico(storico)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(f"## {args.formato}: video pronto\n\n**Titolo:** {testi['titolo_youtube']}\n\n**Buffer:** {esiti}\n")
    canali = {k: v for k, v in (esiti or {}).items() if k != "playlist"}
    if canali and all(str(v).startswith("ERRORE") for v in canali.values()):
        sys.exit(1)


TRAILER_SERIE = "2026-12-15-freddura"  # il trailer e' uscito su TikTok e Instagram al posto della freddura
PLAYLIST_SERIE = "L'ultimo treno per Fondovalle"


def serie_youtube(args, oggi):
    """Su YouTube la serie esce con un giorno di ritardo, con la run delle 19, nello spazio che era della notizia (Buffer: max 2 video al giorno).
    Ogni giorno va su YouTube il primo video della serie (trailer, poi gli episodi in ordine) uscito su TikTok/Instagram
    in un giorno precedente e non ancora pubblicato su YouTube: uno al giorno, e se un giorno salta si recupera dopo."""
    if args.modalita != "pubblica" or "youtube" not in os.environ.get("SERIE_YOUTUBE", "youtube"):
        return
    storico = carica_storico()
    if any(s.get("data") == oggi.isoformat() and s.get("formato") == "serie-youtube"
           and not str((s.get("buffer") or {}).get("youtube", "")).startswith("ERRORE") for s in storico):
        print("Serie su YouTube: oggi gia' pubblicata")
        return
    fatti = {s.get("argomento") for s in storico if s.get("formato") == "serie-youtube"
             and not str((s.get("buffer") or {}).get("youtube", "")).startswith("ERRORE")}  # se fallisce, ci riprova alla run successiva
    cartelle = [TRAILER_SERIE] + sorted(c for c in os.listdir(SPECIALI) if c.endswith("-serie"))
    prossimo = next((c for c in cartelle if c[:10] < oggi.isoformat() and c not in fatti
                     and os.path.exists(os.path.join(SPECIALI, c, "video.mp4"))), None)
    if not prossimo:
        print("Serie su YouTube: nessun video in attesa")
        return
    cartella = os.path.join(SPECIALI, prossimo)
    testi = json.load(open(os.path.join(cartella, "testi.json"), encoding="utf-8"))
    print(f"Serie su YouTube: {prossimo} ({testi['titolo_youtube']})")
    import buffer_api, time, youtube_playlist
    if youtube_playlist.configurato():  # dal 29/12 Buffer gratuito non pubblica piu' su YouTube: carico con l'API
        try:
            esiti = youtube_playlist.carica(os.path.join(cartella, "video.mp4"), testi["titolo_youtube"],
                                            testi["didascalia"], PLAYLIST_SERIE)
        except Exception as e:
            esiti = {"youtube": f"ERRORE: {e}"}
        storico = carica_storico()
        storico.append({"data": oggi.isoformat(), "formato": "serie-youtube", "argomento": prossimo, "tipo": "speciale",
                        "titolo": testi.get("titolo_youtube"), "modalita": "pubblica", "buffer": esiti})
        salva_storico(storico)
        print("Serie su YouTube:", esiti)
        return
    try:
        attesa = buffer_api.youtube_attesa()
    except Exception as e:
        print("Limite YouTube non verificabile:", e)
        attesa = 0
    if attesa > 95 * 60:
        print(f"Serie su YouTube: limite di Buffer, il posto si libera tra {attesa // 60} minuti. Riprovo alla prossima run")
        return
    if attesa:
        print(f"Serie su YouTube: aspetto {attesa // 60} minuti che si liberi il posto (limite di 2 video in 24 ore)")
        time.sleep(attesa)
    esiti = buffer_api.pubblica(os.path.join(cartella, "video.mp4"), testi, bozza=False, servizi=["youtube"])
    if not str(esiti.get("youtube", "ERRORE")).startswith("ERRORE"):
        import youtube_playlist
        if youtube_playlist.configurato():
            try:
                esiti["playlist"] = youtube_playlist.aggiungi(testi["titolo_youtube"], nome=PLAYLIST_SERIE)
            except Exception as e:
                esiti["playlist"] = f"ERRORE: {e}"
    storico = carica_storico()
    storico.append({"data": oggi.isoformat(), "formato": "serie-youtube", "argomento": prossimo, "tipo": "speciale",
                    "titolo": testi.get("titolo_youtube"), "modalita": "pubblica", "buffer": esiti})
    salva_storico(storico)
    print("Serie su YouTube:", esiti)


def crea_formato(args):
    """La freddura del giorno (Lampo) o il quiz del giorno (Dado)."""
    import agents, scenes
    if fuori_orario(args.formato):
        return
    oggi = datetime.datetime.now(ZoneInfo("Europe/Rome")).date()
    if args.formato == "serie-youtube":  # solo il recupero della serie su YouTube, a mano
        return serie_youtube(args, oggi)
    if args.formato == "freddura":
        # Buffer conta i video YouTube sulle ultime 24 ore (non per giorno): la musica esce verso le 8,
        # quindi la serie su YouTube va con la run delle 19 per restare sempre a piu' di 24 ore dalla precedente
        try:
            serie_youtube(args, oggi)
        except Exception as e:
            print("Serie su YouTube non riuscita:", e)
    storico = carica_storico()
    speciale = os.path.join(SPECIALI, f"{oggi.isoformat()}-{args.formato}")
    if os.path.exists(os.path.join(speciale, "video.mp4")):
        # un video pronto ha la precedenza (anche se oggi questo formato e' gia' uscito con l'orario vecchio)
        if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and any(
                s.get("argomento") == os.path.basename(speciale) and s.get("modalita") != "nessuna" for s in storico):
            print(f"{os.path.basename(speciale)} gia' pubblicato: niente da fare")
            return
        return pubblica_speciale(args, oggi, speciale)
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and any(
            s.get("data") == oggi.isoformat() and s.get("formato") == args.formato and s.get("modalita") != "nessuna"
            for s in storico):
        print(f"{args.formato} di oggi gia' fatto: niente da fare")
        return
    if args.formato == "serie":
        print(f"Nessun episodio della serie pronto per oggi in {speciale}: niente da pubblicare")
        return
    out_dir = os.path.join(ROOT, "output", f"{oggi.isoformat()}-{args.formato}")
    os.makedirs(out_dir, exist_ok=True)
    video = os.path.join(out_dir, f"{args.formato}-{oggi.isoformat()}.mp4")
    date_label = f"{oggi.day} {agents.MESI[oggi.month - 1]}"
    if args.formato == "freddura":
        notizia, copione = agents.freddura(oggi, storico)
    else:
        ieri = json.load(open(QUIZ, encoding="utf-8")) if os.path.exists(QUIZ) else None
        if ieri and ieri.get("data") == oggi.isoformat():
            ieri = ieri.get("precedente")  # rifacendo il quiz di oggi, la soluzione resta quella di ieri
        notizia, copione = agents.quiz(oggi, storico, ieri)
    copione["ambientazione"] = agents.scegli_scena(args.formato, copione, storico)
    print("Copione:", json.dumps(copione, ensure_ascii=False, indent=1))
    voci = crea_voci(copione["battute"], out_dir)
    testi = agents.social_formato(oggi, args.formato, copione)
    durata = render.render(copione, voci, date_label, video, tmpdir=out_dir)
    json.dump({"data": oggi.isoformat(), "formato": args.formato, "copione": copione, "testi": testi, "durata": durata},
              open(os.path.join(out_dir, "dettagli.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    if BORBOTTIO and args.modalita != "nessuna":
        print("Voci gratuite finite: il video non viene pubblicato")
        args.modalita = "nessuna"
    esiti = None
    if args.modalita != "nessuna":
        import buffer_api
        servizi = [x.strip() for x in os.environ.get(f"SERVIZI_{args.formato.upper()}", "tiktok,instagram").split(",")]
        esiti = buffer_api.pubblica(video, testi, bozza=(args.modalita == "bozza"), servizi=servizi)
        if args.modalita == "pubblica" and not str(esiti.get("youtube", "ERRORE")).startswith("ERRORE"):
            import youtube_playlist
            if youtube_playlist.configurato():
                nome = {"freddura": "Lampo: la freddura del giorno", "quiz": "Dado: il quiz del giorno"}[args.formato]
                try:
                    esiti["playlist"] = youtube_playlist.aggiungi(testi["titolo_youtube"], nome=nome)
                except Exception as e:
                    esiti["playlist"] = f"non aggiunto ({e})"
    if args.formato == "quiz" and args.modalita != "nessuna":
        prima = json.load(open(QUIZ, encoding="utf-8")) if os.path.exists(QUIZ) else None
        json.dump({**copione["quiz"], "data": oggi.isoformat(),
                   "precedente": prima if prima and prima.get("data") != oggi.isoformat() else (prima or {}).get("precedente")},
                  open(QUIZ, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    storico = carica_storico()
    storico.append({"data": oggi.isoformat(), "formato": args.formato, "argomento": notizia.get("argomento"),
                    "tipo": notizia.get("tipo"), "ambientazione": copione["ambientazione"],
                    "titolo": testi.get("titolo_youtube"), "modalita": args.modalita, "buffer": esiti})
    salva_storico(storico)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(f"## {args.formato}: {copione['titolo_schermo']}\n\n**Titolo:** {testi['titolo_youtube']}\n\n")
            for b in copione["battute"]:
                f.write(f"- **{b['chi']}**: {b['testo']}\n")
            f.write(f"\n**Durata:** {durata:.1f} s · **Modalità:** {args.modalita} · **Buffer:** {esiti}\n")
    canali = {k: v for k, v in (esiti or {}).items() if k != "playlist"}
    if canali and all(str(v).startswith("ERRORE") for v in canali.values()):
        sys.exit(1)


def main_proposte():
    import agents, scelta
    if fuori_orario("proposte"):
        return
    oggi = datetime.datetime.now(ZoneInfo("Europe/Rome")).date()
    oggi_txt = f"{oggi.day} {agents.MESI[oggi.month - 1]}"
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and scelta.gia_inviate(oggi_txt):
        print("Proposte di oggi gia' inviate: niente da fare")
        return
    lista = agents.proposte(oggi, carica_storico())
    print("Proposte:", json.dumps(lista, ensure_ascii=False, indent=1))
    scelta.apri_proposte(f"{oggi.day} {agents.MESI[oggi.month - 1]}", lista)


def crea_video(args, scelta_notizia):

    oggi = datetime.datetime.now(ZoneInfo("Europe/Rome")).date()
    out_dir = os.path.join(ROOT, "output", oggi.isoformat())
    os.makedirs(out_dir, exist_ok=True)
    video = os.path.join(out_dir, f"video-{oggi.isoformat()}.mp4")

    import agents
    date_label = f"{oggi.day} {agents.MESI[oggi.month - 1]}"

    if args.demo:
        notizia, copione = {"argomento": "Premi Nobel"}, DEMO
        voci = [render.babble(b["testo"], {"GINO": 120, "LIA": 260, "TINA": 200}[b["chi"]]) for b in copione["battute"]]
        testi = {"titolo_youtube": "Demo #shorts", "didascalia": "Demo"}
    else:
        import gemini
        storico = carica_storico()
        if scelta_notizia and scelta_notizia.get("richiesta"):
            notizia = agents.redattore(oggi, storico, richiesta=scelta_notizia["richiesta"])
        else:
            notizia = scelta_notizia or agents.redattore(oggi, storico)
        print("Argomento:", json.dumps(notizia, ensure_ascii=False, indent=1))
        copione = agents.crea_copione(oggi, notizia)
        print("Copione:", json.dumps(copione, ensure_ascii=False, indent=1))
        voci = crea_voci(copione["battute"], out_dir)
        testi = agents.social_manager(oggi, notizia, copione)

    durata = render.render(copione, voci, date_label, video, tmpdir=out_dir)
    json.dump({"data": oggi.isoformat(), "notizia": notizia, "copione": copione, "testi": testi, "durata": durata},
              open(os.path.join(out_dir, "dettagli.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    esiti = None
    if BORBOTTIO and args.modalita != "nessuna":
        print("Voci gratuite finite: il video non viene pubblicato")
        args.modalita = "nessuna"
        avviso = ("Le voci gratuite di Gemini per oggi sono finite, quindi i personaggi borbottano: "
                  "non l'ho pubblicato. Le voci tornano verso le 9:00, poi rispondi di nuovo con il numero.")
    else:
        avviso = None
    if args.modalita != "nessuna" and not args.demo:
        import buffer_api
        esiti = buffer_api.pubblica(video, testi, bozza=(args.modalita == "bozza"))
        if args.modalita == "pubblica" and not str(esiti.get("youtube", "ERRORE")).startswith("ERRORE"):
            import youtube_playlist
            if youtube_playlist.configurato():
                try:
                    esiti["playlist"] = youtube_playlist.aggiungi(testi["titolo_youtube"])
                except Exception as e:
                    esiti["playlist"] = f"non aggiunto ({e})"
                    print("Playlist:", e)

    if not args.demo:
        storico = carica_storico()
        storico.append({"data": oggi.isoformat(), "argomento": notizia.get("argomento"),
                        "titolo": testi.get("titolo_youtube"), "modalita": args.modalita, "buffer": esiti})
        salva_storico(storico)

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(f"## {copione['titolo_schermo']}\n\n**Argomento:** {notizia.get('argomento')}\n\n")
            f.write(f"**Titolo:** {testi['titolo_youtube']}\n\n**Didascalia:**\n\n{testi['didascalia']}\n\n### Copione\n\n")
            for b in copione["battute"]:
                f.write(f"- **{b['chi']}**: {b['testo']}\n")
            f.write(f"\n**Durata:** {durata:.1f} s · **Modalità:** {args.modalita} · **Buffer:** {esiti}\n")
    canali = {k: v for k, v in (esiti or {}).items() if k != "playlist"}
    if canali and all(str(v).startswith("ERRORE") for v in canali.values()):
        raise RuntimeError(f"Pubblicazione non riuscita: {esiti}")
    run = os.environ.get("GITHUB_RUN_ID")
    link = f"https://github.com/{os.environ.get('GITHUB_REPOSITORY')}/actions/runs/{run}" if run else ""
    stato = {"pubblica": "Pubblicato sui canali", "bozza": "Messo in bozza su Buffer", "nessuna": "Solo creato, non pubblicato"}
    if avviso:
        raise RuntimeError(avviso)
    righe = [f"**{stato[args.modalita]}**: {testi.get('titolo_youtube')} ({durata:.0f} secondi)."]
    if esiti:
        righe.append("\n".join(f"- {k}: {v}" for k, v in esiti.items()))
    if link:
        righe.append(f"Il video si scarica da qui: {link}")
    return "\n\n".join(righe)


if __name__ == "__main__":
    main()
