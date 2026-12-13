"""Bibbia del cast: personalita', voci e ruolo.

Per cambiare voce basta modificare "voce" (voci Gemini TTS: Zephyr, Puck,
Charon, Kore, Fenrir, Leda, Orus, Aoede, Algenib, Laomedeia, ...).
"ospite": True = compare solo quando il copione le da' delle battute.
"""
import puppets

CAST = {
    "GINO": {
        "parts": puppets.gino_parts,
        "colore": (190, 200, 215),
        "voce": "Algenib",
        "stile_voce": "voce maschile adulta calda e sorniona, da pigrone buontempone: rilassata, divertita, ride sotto i baffi",
        "descrizione": (
            "Gino e' una moka da caffe' con due baffoni e gli occhi sempre mezzi chiusi: un pigrone buontempone. "
            "Vorrebbe solo riposare, ma trova sempre il lato divertente delle cose con battute affettuose, "
            "giochi di parole e paragoni con il caffe', il divano e il cibo. Non e' mai cinico, mai volgare, mai cattivo."
        ),
    },
    "LIA": {
        "parts": puppets.lia_parts,
        "colore": (120, 225, 140),
        "voce": "Laomedeia",
        "stile_voce": "voce femminile giovane, entusiasta, vivace e curiosa, ritmo rapido e allegro",
        "descrizione": (
            "Lia e' un cactus con il fiore rosa in testa e due occhioni. Entusiasta e curiosissima, porta la notizia "
            "e spiega i fatti veri in modo chiaro e allegro, e cerca di svegliare Gino con il suo entusiasmo."
        ),
    },
    "TINA": {
        "parts": puppets.tina_parts,
        "colore": (130, 175, 245),
        "ospite": True,
        "voce": "Kore",
        "stile_voce": "voce femminile adulta brillante da inviata del telegiornale, simpatica e scattante",
        "descrizione": (
            "Tina e' una tazzina da caffe', inviata speciale con il microfono. Compare SOLO quando serve un terzo "
            "ruolo: un'intervista, un collegamento dal luogo della notizia, un'esperta o un dettaglio sorprendente. "
            "Al massimo 2 battute, brevi e frizzanti."
        ),
    },
    # ---- personaggi degli altri formati (non compaiono nella notizia)
    "LAMPO": {
        "parts": puppets.lampo_parts,
        "formato": "freddura",
        "colore": (255, 214, 80),
        "voce": "Puck",
        "stile_voce": "voce maschile giovane da comico di cabaret: brillante, ammiccante, con i tempi comici giusti",
        "descrizione": "Lampo e' una lampadina comica: racconta la freddura del giorno e si accende quando arriva la battuta.",
    },
    "DADO": {
        "parts": puppets.dado_parts,
        "formato": "quiz",
        "colore": (240, 240, 235),
        "voce": "Fenrir",
        "stile_voce": "voce maschile da presentatore di quiz televisivo: allegra, coinvolgente, con un pizzico di suspense",
        "descrizione": "Dado e' un dado col papillon, presentatore del quiz del giorno.",
    },
}


def del_formato(formato):
    return {k: v for k, v in CAST.items() if v.get("formato", "notizia") == formato}

