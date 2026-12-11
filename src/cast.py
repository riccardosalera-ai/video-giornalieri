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
}
