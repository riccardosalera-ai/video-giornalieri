"""Gli agenti: Redattore (argomento), Sceneggiatore (copione), Revisore, Social manager."""
import json, re, xml.etree.ElementTree as ET
import requests
import gemini

FEEDS = {
    "Prima pagina": "https://news.google.com/rss?hl=it&gl=IT&ceid=IT:it",
    "Scienza e tecnologia": "https://news.google.com/rss/headlines/section/topic/SCIENCE?hl=it&gl=IT&ceid=IT:it",
    "Tecnologia": "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=it&gl=IT&ceid=IT:it",
    "Intrattenimento": "https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=it&gl=IT&ceid=IT:it",
}


def titoli_del_giorno(per_feed=12):
    """Titoli reali di oggi da Google News (gratis, senza chiave)."""
    out = []
    for nome, url in FEEDS.items():
        try:
            r = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
            items = ET.fromstring(r.content).findall(".//item")[:per_feed]
            out.append(f"[{nome}]")
            out += [f"- {i.findtext('title')} ({i.findtext('link')})" for i in items]
        except Exception as e:
            print(f"Feed {nome} non disponibile: {e}")
    return "\n".join(out)
from cast import del_formato
CAST = del_formato("notizia")
import scenes
import accessories

MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre"]


def data_it(d):
    return f"{d.day} {MESI[d.month - 1]} {d.year}"


SYSTEM_REDATTORE = (
        "Sei il caporedattore di un canale social italiano per adulti che racconta ogni giorno UNA notizia o "
        "curiosita' con un cartone animato comico e simpatico di massimo 50 secondi. Scegli SEMPRE notizie "
        "POSITIVE, curiose o che fanno sorridere: scoperte scientifiche, spazio, animali, record, invenzioni, "
        "belle storie, feste e ricorrenze, cibo, sport, cultura, tecnologia utile. Il pubblico deve finire il "
        "video con il sorriso. Usa SOLO fatti di cui sei certo o presenti nei titoli forniti. EVITA: morti e tragedie, guerre, attentati, cronaca nera, politica di "
        "parte, malattie gravi, minori coinvolti in fatti di cronaca, argomenti medici con consigli di salute."
    )


def redattore(oggi, storico, richiesta=None):
    """Sceglie l'argomento del giorno (o approfondisce quello richiesto da Ricky)."""
    recenti = [s.get("argomento", "") for s in storico[-60:]]
    system = SYSTEM_REDATTORE
    if richiesta:
        prompt = (
            f"Oggi e' {data_it(oggi)}. L'argomento del video di oggi lo ha scelto il produttore: \"{richiesta}\".\n"
            "Se puoi, cerca su Google le informazioni piu' recenti. Raccogli fatti certi e verificati e uno spunto "
            "comico positivo. Rispondi SOLO con JSON:\n"
            '{"argomento": "titolo breve", "perche_oggi": "...", "fatti": ["3-5 fatti verificati e precisi"], '
            '"fonti": ["url"], "spunto_comico": "..."}'
        )
        r = gemini.parse_json(gemini.generate(prompt, system=system, search=True, temperature=0.5))
        return r[0] if isinstance(r, list) else r
    titoli = titoli_del_giorno()
    prompt = (
        f"Titoli reali delle notizie di oggi:\n{titoli}\n\n"
        f"Oggi e' {data_it(oggi)}. Scegli dai titoli qui sopra oppure da una ricorrenza certa di oggi. Se puoi, cerca su Google le notizie e le ricorrenze di oggi (Italia e mondo) e scegli "
        f"l'argomento migliore per il video di oggi. Argomenti gia' fatti, da NON ripetere: {json.dumps(recenti, ensure_ascii=False)}.\n"
        "Verifica i fatti con almeno una fonte. Rispondi SOLO con JSON:\n"
        '{"argomento": "titolo breve", "perche_oggi": "...", "fatti": ["3-5 fatti verificati e precisi"], '
        '"fonti": ["url"], "spunto_comico": "..."}'
    )
    return gemini.parse_json(gemini.generate(prompt, system=system, search=True, temperature=0.7))


def proposte(oggi, storico, n=3):
    """Tre argomenti diversi tra cui Ricky sceglie quello del giorno."""
    recenti = [s.get("argomento", "") for s in storico[-60:]]
    titoli = titoli_del_giorno()
    prompt = (
        f"Titoli reali delle notizie di oggi:\n{titoli}\n\n"
        f"Oggi e' {data_it(oggi)}. Proponi {n} argomenti DIVERSI tra loro per il video di oggi (per esempio uno di "
        "scienza o spazio, uno di animali, cibo o curiosita', uno di sport, spettacolo o una ricorrenza certa di oggi). "
        "Scegli dai titoli qui sopra o da ricorrenze certe; se puoi, verifica su Google. "
        f"Argomenti gia' fatti, da NON ripetere: {json.dumps(recenti, ensure_ascii=False)}.\n"
        "Rispondi SOLO con JSON: {\"proposte\": [{\"argomento\": \"titolo breve\", \"perche_oggi\": \"...\", "
        "\"fatti\": [\"3-5 fatti verificati e precisi\"], \"fonti\": [\"url\"], \"spunto_comico\": \"...\"}]}"
    )
    r = None
    for tentativo in range(3):  # a volte la risposta non e' un JSON valido: si riprova
        try:
            r = gemini.parse_json(gemini.generate(prompt, system=SYSTEM_REDATTORE, search=tentativo < 2, temperature=0.8))
            break
        except ValueError as e:
            print(f"Proposte: risposta non valida ({e}), riprovo")
    if r is None:
        r = gemini.generate(prompt, system=SYSTEM_REDATTORE, json_out=True, temperature=0.7)
    lista = r.get("proposte", []) if isinstance(r, dict) else r
    lista = [x for x in lista if isinstance(x, dict) and x.get("argomento")]
    if len(lista) < n:
        raise RuntimeError(f"Solo {len(lista)} proposte ricevute")
    return lista[:n]


def sceneggiatore(oggi, notizia, note_revisione=None):
    cast_txt = "\n".join(f"- {k}: {v['descrizione']}" for k, v in CAST.items())
    system = (
        "Sei l'autore comico di una serie di cartoni animati brevi per adulti, in italiano, con un cast fisso:\n"
        f"{cast_txt}\n\n"
        "REGOLE DEL COPIONE:\n"
        "- Dialogo tra LIA e GINO, da 6 a 9 battute, in totale tra 80 e 115 parole (massimo 50 secondi).\n"
        "- TINA e' un'ospite: aggiungila (1 o 2 battute) SOLO se la notizia si presta a un collegamento, "
        "un'intervista o un'esperta. Di solito non c'e'.\n"
        "- TONO: scherzoso, solare, affettuoso, che conquista per simpatia. Battute leggere, giochi di parole, "
        "situazioni buffe. Mai cinismo, mai prese in giro cattive.\n"
        "- La prima battuta e' un gancio fortissimo di massimo 10 parole: deve far fermare lo scroll.\n"
        "- LIA porta i fatti veri (solo quelli forniti, niente invenzioni); GINO, pigrone buontempone, li commenta "
        "con battute affettuose e paragoni buffi (caffe', divano, pisolini, cibo).\n"
        "- Ultima battuta: una chiusura comica di GINO.\n"
        "- Umorismo intelligente da adulti, mai volgare, mai offensivo verso persone o gruppi reali.\n"
        "- Niente battute su morte, morire, annegare, suicidio, malattie o violenza, nemmeno per scherzo.\n"
        "- Battute brevi e parlate, senza emoji, senza hashtag, senza didascalie o indicazioni di scena.\n"
        "- Scrivi i numeri in lettere se aiutano la lettura ad alta voce.\n"
        "- Scrivi in italiano corretto con TUTTI gli accenti e gli apostrofi (attività, più, è, dall'altro), mai l'apostrofo al posto dell'accento."
    )
    scene_txt = "\n".join(f"- {k}: {v[1]}" for k, v in scenes.SCENE.items())
    acc_txt = "\n".join(f"- {k}: {v[1]}" for k, v in accessories.ACCESSORI.items())
    system += (
        f"\n\nAMBIENTAZIONI disponibili (scegline una adatta alla notizia):\n{scene_txt}\n\n"
        f"ACCESSORI disponibili (per ogni personaggio 0, 1 o 2 accessori in tema con la notizia; al massimo un "
        f"cappello per personaggio; varia tra i personaggi):\n{acc_txt}"
    )
    prompt = (
        f"Data: {data_it(oggi)}\nNotizia: {json.dumps(notizia, ensure_ascii=False)}\n"
        + (f"\nCORREGGI questi problemi della versione precedente: {note_revisione}\n" if note_revisione else "")
        + '\nRispondi SOLO con JSON: {"titolo_schermo": "max 32 caratteri", "ambientazione": "nome", '
        '"accessori": {"GINO": ["..."], "LIA": ["..."], "TINA": ["..."]}, '
        '"battute": [{"chi": "LIA" o "GINO" o "TINA", "testo": "..."}]}'
    )
    return gemini.generate(prompt, system=system, json_out=True)


def regista(notizia, copione):
    """Sceglie ambientazione e accessori in tema con la notizia."""
    scene_txt = "\n".join(f"- {k}: {v[1]}" for k, v in scenes.SCENE.items())
    acc_txt = "\n".join(f"- {k}: {v[1]}" for k, v in accessories.ACCESSORI.items() if k != "nessuno")
    presenti = sorted({b["chi"] for b in copione["battute"]})
    prompt = (
        "Sei il regista di un cartone animato. Scegli la scena e i costumi per la puntata di oggi.\n"
        f"Notizia: {notizia.get('argomento')}\nCopione: {json.dumps(copione['battute'], ensure_ascii=False)}\n\n"
        f"AMBIENTAZIONI (scegli la piu' vicina all'argomento; 'cucina' solo per cibo o casa):\n{scene_txt}\n\n"
        f"ACCESSORI:\n{acc_txt}\n\n"
        f"Personaggi in scena: {', '.join(presenti)}. Dai a OGNUNO 1 o 2 accessori che richiamano la notizia o la "
        "stagione (siamo a dicembre: sciarpa, berretto_lana o cappello_natale vanno bene se non c'e' di meglio). "
        "Al massimo un cappello a testa, e non tutti lo stesso accessorio.\n"
        'Rispondi SOLO con JSON: {"ambientazione": "nome", "accessori": {"NOME": ["accessorio"]}}'
    )
    r = gemini.generate(prompt, json_out=True, temperature=0.6)
    if isinstance(r, list):
        r = r[0] if r else {}
    return r


def revisore(copione, notizia):
    prompt = (
        "Controlla questo copione di un cartone comico per adulti.\n"
        f"Fatti verificati: {json.dumps(notizia.get('fatti', []), ensure_ascii=False)}\n"
        f"Copione: {json.dumps(copione, ensure_ascii=False)}\n\n"
        "Verifica: 1) tra 80 e 115 parole totali; 2) 6-10 battute di LIA e GINO, al massimo 2 di TINA; 3) nessun fatto inventato "
        "o sbagliato rispetto ai fatti verificati; 4) niente volgarita', offese, politica di parte o consigli medici; "
        "5) il gancio iniziale e' forte, il tono e' scherzoso e simpatico (non cinico) e la chiusura fa sorridere; "
        "6) titolo_schermo max 32 caratteri; 7) ambientazione e accessori sono coerenti con la notizia.\n"
        'Rispondi SOLO con JSON: {"ok": true/false, "problemi": "elenco breve, vuoto se ok"}'
    )
    return gemini.generate(prompt, json_out=True, temperature=0.2)


def social_manager(oggi, notizia, copione):
    prompt = (
        f"Video cartoon di oggi ({data_it(oggi)}) con Lia il cactus e Gino la moka.\n"
        f"Argomento: {notizia['argomento']}\nCopione: {json.dumps(copione['battute'], ensure_ascii=False)}\n\n"
        "Scrivi i testi per pubblicarlo. Regole: italiano corretto con tutti gli accenti (attività, più, è); niente promesse false o clickbait ingannevole; "
        "aggiungi alla didascalia la frase 'Video animato creato con l'aiuto dell'IA.'\n"
        'Rispondi SOLO con JSON: {"titolo_youtube": "max 90 caratteri, con #shorts alla fine", '
        '"didascalia": "2-3 frasi + 4-6 hashtag pertinenti, max 1500 caratteri"}'
    )
    return gemini.generate(prompt, json_out=True, temperature=0.7)


def crea_copione(oggi, notizia, tentativi=3):
    note = None
    for _ in range(tentativi):
        copione = sceneggiatore(oggi, notizia, note)
        if isinstance(copione, list):  # a volte il modello restituisce solo l'elenco
            copione = copione[0] if copione and isinstance(copione[0], dict) and "battute" in copione[0] \
                else {"titolo_schermo": notizia.get("argomento", "")[:32], "battute": copione}
        copione.setdefault("titolo_schermo", notizia.get("argomento", "")[:32])
        if copione.get("ambientazione") not in scenes.SCENE:
            copione["ambientazione"] = "cucina"
        acc = copione.get("accessori") or {}
        copione["accessori"] = {k: [a for a in (v if isinstance(v, list) else [v]) if a in accessories.ACCESSORI][:2]
                                for k, v in acc.items() if k in CAST}
        copione["battute"] = [b for b in copione["battute"] if b.get("chi") in CAST and b.get("testo")]
        esito = revisore(copione, notizia)
        if isinstance(esito, list):
            esito = esito[0] if esito else {"ok": True}
        print("Revisore:", esito)
        if esito.get("ok"):
            break
        note = esito.get("problemi")
    try:
        scelta = regista(notizia, copione)
        print("Regista:", scelta)
        if scelta.get("ambientazione") in scenes.SCENE:
            copione["ambientazione"] = scelta["ambientazione"]
        acc = scelta.get("accessori") or {}
        copione["accessori"] = {k: [a for a in (v if isinstance(v, list) else [v]) if a in accessories.ACCESSORI][:2]
                                for k, v in acc.items() if k in CAST}
    except Exception as e:
        print("Regista non disponibile:", e)
    return copione


# ======================================================================
# Altri formati: la freddura del giorno (Lampo) e il quiz del giorno (Dado)
# ======================================================================
TIPI_FREDDURA = {
    "colmo": "Qual e' il colmo per un/una ...? (il classico colmo)",
    "perche": "Sai perche' ...? (domanda su un comportamento buffo di un oggetto, animale o cibo)",
    "cosa_fa": "Cosa fa un/una ... quando/in ...? (situazione assurda con gioco di parole)",
    "cosa_dice": "Cosa dice un/una ... a un/una ...? (dialogo tra due oggetti, animali o cibi)",
    "come_si_chiama": "Come si chiama un/una ... che ...? (la risposta e' un nome o una parola inventata con un gioco di parole)",
    "differenza": "Qual e' la differenza tra ... e ...? (la risposta ribalta le parole)",
    "scenetta": "Mini barzelletta di due righe: 'Un ... entra in un ...' oppure 'Dottore, dottore...', con battuta finale",
    "incontro": "Si incontrano un/una ... e un/una ... (cosa si dicono?)",
}


def freddura(oggi, storico):
    usate = [s for s in storico if s.get("formato") == "freddura"]
    gia = [s.get("argomento", "") for s in usate][-80:]
    recenti = [s.get("tipo") for s in usate[-5:]]
    liberi = [t for t in TIPI_FREDDURA if t not in recenti] or list(TIPI_FREDDURA)
    tipo = liberi[oggi.toordinal() % len(liberi)]
    esempi = (
        "- Qual e' il colmo per un elettricista? Non fare scintille con la fidanzata.\n"
        "- Sai perche' il pomodoro non riesce a dormire? Perche' l'insalata... russa!\n"
        "- Cosa fa un gallo in chiesa? Il canto gregoriano... anzi, il chicchirichiesa.\n"
        "- Qual e' il colmo per un giardiniere? Avere un figlio che... non vale un fico secco.\n"
        "- Sai cosa dice una matita a un'altra matita? Sei temperata!\n"
    )
    prompt = (
        f"Oggi e' {data_it(oggi)}. Sei un autore di freddure italiane. Esempi dello stile che cerchiamo:\n{esempi}\n"
        f"OGGI TUTTE e 6 devono avere questa forma: {TIPI_FREDDURA[tipo]}. Varia i soggetti (animali, cibi, mestieri, "
        "oggetti di casa, sport, tecnologia).\n"
        "Scrivi 6 freddure NUOVE (non queste e non famose), brevi, adatte a un pubblico adulto e "
        "pulite. La risposta deve basarsi su un VERO doppio senso o gioco di parole in italiano (una parola che ha due "
        "significati, o che suona come un'altra), che si capisce al volo ascoltandola. Niente battute che sono solo "
        "frasi normali. Se c'e' una stagione o ricorrenza adatta (dicembre, Natale, freddo) puoi usarla in qualcuna. "
        "Mai volgare, mai offensiva, niente politica. Scrivi in italiano corretto con tutti gli accenti (è, perché, qual è). "
        f"Freddure gia' usate, da NON ripetere: {json.dumps(gia, ensure_ascii=False)}.\n"
        "Rispondi SOLO con JSON: {\"freddure\": [{\"domanda\": \"...\", \"risposta\": \"...\", "
        "\"doppio_senso\": \"la parola e i suoi due significati\"}]}"
    )
    r = gemini.generate(prompt, json_out=True, temperature=1.0)
    cand = r.get("freddure", []) if isinstance(r, dict) else r
    cand = [c for c in cand if isinstance(c, dict) and c.get("domanda") and c.get("risposta")]
    giudizio = gemini.generate(
        "Sei un comico italiano esperto e severo. Tra queste freddure scegli quella che fa piu' ridere (o sbuffare) "
        "un italiano adulto: il doppio senso deve essere chiaro, la risposta corta e a sorpresa, in italiano corretto.\n"
        f"{json.dumps(cand, ensure_ascii=False)}\n"
        "Rispondi SOLO con JSON: {\"indice\": numero da 0, \"titolo_schermo\": \"max 28 caratteri, incuriosisce senza svelare la battuta e senza la parola freddura\"}",
        json_out=True, temperature=0.2)
    giudizio = giudizio[0] if isinstance(giudizio, list) else giudizio
    i = int(giudizio.get("indice", 0)) if str(giudizio.get("indice", "0")).isdigit() else 0
    r = cand[min(i, len(cand) - 1)]
    print("Freddure candidate:", json.dumps(cand, ensure_ascii=False, indent=1), "\nScelta:", i)
    copione = {
        "formato": "freddura", "titolo_schermo": str(giudizio.get("titolo_schermo") or "La freddura")[:32], "ambientazione": "palco",
        "battute": [
            {"chi": "LAMPO", "testo": r["domanda"]},
            {"chi": "LAMPO", "testo": r["risposta"], "pausa_prima": 3.2, "battuta_finale": True},
        ],
    }
    return {"argomento": f"{r['domanda']} {r['risposta']}", "tipo": tipo}, copione


def quiz(oggi, storico, ieri=None):
    gia = [s.get("argomento", "") for s in storico if s.get("formato") == "quiz"][-80:]
    prompt = (
        f"Oggi e' {data_it(oggi)}. Prepara IL QUIZ DEL GIORNO per un cartone animato social italiano: una domanda di "
        "cultura generale curiosa e divertente (animali, cibo, geografia, scienza, storia, lingua italiana, record), "
        "con 3 risposte possibili di cui UNA SOLA giusta e certa. Le risposte sbagliate devono essere plausibili, cosi' "
        "le persone discutono nei commenti. Domanda breve (max 90 caratteri), risposte brevissime (max 28 caratteri). "
        "Niente politica, religione o temi tristi. Scrivi in italiano corretto con tutti gli accenti (è, perché, più). "
        f"Domande gia' fatte, da NON ripetere: {json.dumps(gia, ensure_ascii=False)}.\n"
        "Rispondi SOLO con JSON: {\"titolo_schermo\": \"il tema della domanda, max 28 caratteri, senza la parola quiz\", \"domanda\": \"...\", "
        "\"opzioni\": [\"risposta A\", \"risposta B\", \"risposta C\"], \"giusta\": \"A\" o \"B\" o \"C\", "
        "\"spiegazione\": \"una frase simpatica che spiega la risposta giusta\"}"
    )
    q = None
    for _ in range(3):
        c = gemini.generate(prompt, json_out=True, temperature=0.9)
        c = c[0] if isinstance(c, list) else c
        verifica = gemini.generate(
            "Controlla questa domanda di un quiz a risposta multipla. Deve avere UNA sola risposta giusta, certa e "
            "verificabile; le altre devono essere sicuramente sbagliate (niente casi ambigui o 'anche questa e' vera'); "
            "italiano corretto senza errori di battitura.\n"
            f"{json.dumps(c, ensure_ascii=False)}\n"
            'Rispondi SOLO con JSON: {"ok": true/false, "problema": "breve", "domanda_corretta": "la domanda con eventuali refusi corretti"}',
            json_out=True, temperature=0.1)
        verifica = verifica[0] if isinstance(verifica, list) else verifica
        print("Verifica quiz:", verifica)
        if verifica.get("ok"):
            q = c
            if verifica.get("domanda_corretta"):
                q["domanda"] = verifica["domanda_corretta"]
            break
        q = q or c
    q["opzioni"] = [str(o) for o in q["opzioni"]][:3]
    q["giusta"] = str(q.get("giusta", "A")).strip().upper()[:1]
    battute = []
    if ieri:
        idx = "ABC".index(ieri["giusta"])
        battute.append({"chi": "DADO", "mostra_soluzione": True,
                        "testo": f"Ieri vi ho chiesto: {ieri['domanda']} La risposta giusta era la {ieri['giusta']}: "
                                 f"{ieri['opzioni'][idx]}! {ieri.get('spiegazione', '')}".strip()})
        battute.append({"chi": "DADO", "testo": "E ora, il quiz di oggi!"})
    else:
        battute.append({"chi": "DADO", "testo": "Benvenuti al quiz del giorno! Pronti?"})
    battute.append({"chi": "DADO", "mostra_quiz": True, "testo": q["domanda"]})
    battute.append({"chi": "DADO", "mostra_quiz": True,
                    "testo": f"A: {q['opzioni'][0]}. B: {q['opzioni'][1]}. Oppure C: {q['opzioni'][2]}?"})
    battute.append({"chi": "DADO", "testo": "Scrivete A, B o C nei commenti e seguiteci: domani vi svelo la soluzione! Tempo!"})
    copione = {"formato": "quiz", "titolo_schermo": q["titolo_schermo"][:32], "ambientazione": "scuola",
               "battute": battute, "quiz": q, "quiz_ieri": ieri}
    return {"argomento": q["domanda"], "quiz": q}, copione


def social_formato(oggi, formato, copione):
    if formato == "freddura":
        b = copione["battute"]
        prompt = (f"Video cartoon 'La freddura del giorno' con Lampo la lampadina. Battuta: {b[0]['testo']} / {b[1]['testo']}\n"
                  "Scrivi titolo e didascalia senza svelare la battuta. Invita a taggare un amico. ")
    else:
        q = copione["quiz"]
        prompt = (f"Video cartoon 'Il quiz del giorno' con Dado. Domanda: {q['domanda']} Opzioni: {q['opzioni']}\n"
                  "Scrivi titolo e didascalia SENZA svelare la risposta; invita a scrivere A, B o C nei commenti e a tornare domani per la soluzione. ")
    prompt += ("Italiano corretto con tutti gli accenti; aggiungi alla didascalia 'Video animato creato con l'aiuto dell'IA.'\n"
               'Rispondi SOLO con JSON: {"titolo_youtube": "max 90 caratteri, con #shorts alla fine", '
               '"didascalia": "1-2 frasi + 4-6 hashtag pertinenti"}')
    r = gemini.generate(prompt, json_out=True, temperature=0.7)
    return r[0] if isinstance(r, list) else r


def scegli_scena(formato, copione, storico):
    """Il regista sceglie l'ambientazione in tema con la freddura o il quiz, senza ripetere le ultime."""
    import scenes
    ultime = [x.get("ambientazione") for x in storico if x.get("formato") == formato][-4:]
    scelte = {k: v[1] for k, v in scenes.SCENE.items() if k not in ultime}
    testo = " ".join(b["testo"] for b in copione["battute"])
    try:
        r = gemini.generate(
            f"Sei il regista di un cartone animato. Contenuto del video: {testo}\n"
            f"Scegli l'ambientazione piu' in tema tra queste:\n{json.dumps(scelte, ensure_ascii=False, indent=1)}\n"
            'Rispondi SOLO con JSON: {"ambientazione": "nome"}', json_out=True, temperature=0.4)
        r = r[0] if isinstance(r, list) else r
        if r.get("ambientazione") in scelte:
            return r["ambientazione"]
    except Exception as e:
        print("Regista non disponibile:", e)
    lista = [x for x in scenes.SCENE_FORMATO[formato] if x not in ultime]
    return lista[0] if lista else scenes.scena_del_giorno(formato, copione.get("_oggi"))
