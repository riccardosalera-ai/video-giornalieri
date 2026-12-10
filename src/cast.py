"""Bibbia del cast: personalita', voci e posizione in scena.

Per cambiare voce basta modificare "voce" (voci Gemini TTS: Zephyr, Puck,
Charon, Kore, Fenrir, Leda, Orus, Aoede, Algenib, Laomedeia, ...).
"""
import puppets

CAST = {
    "GINO": {
        "parts": puppets.gino_parts,
        "larghezza": puppets.GINO_W,
        "colore": (190, 200, 215),
        "x": 40,
        "voce": "Algenib",
        "stile_voce": "voce maschile adulta, roca, assonnata e sarcastica, tono asciutto e annoiato, ritmo calmo",
        "descrizione": (
            "Gino e' una vecchia moka da caffe' in acciaio. Sempre assonnato, brontolone e sarcastico, "
            "commenta tutto con battute secche e un po' ciniche, ma sotto sotto e' affettuoso. "
            "Usa frasi brevi. Non e' mai volgare e non offende nessuno."
        ),
    },
    "LIA": {
        "parts": puppets.lia_parts,
        "larghezza": puppets.LIA_W,
        "colore": (120, 225, 140),
        "x": 560,
        "voce": "Laomedeia",
        "stile_voce": "voce femminile giovane, entusiasta, vivace e curiosa, ritmo rapido e allegro",
        "descrizione": (
            "Lia e' un cactus in un vaso di terracotta con un fiore rosa in testa. Entusiasta, curiosissima, "
            "adora i fatti e le curiosita'. E' lei che porta la notizia e spiega i dati veri, in modo chiaro e preciso."
        ),
    },
}
