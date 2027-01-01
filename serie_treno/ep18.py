"""Episodio 18 di "L'ultimo treno per Fondovalle": la firma.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep18.py uscita.mp4 [--anteprima 3,10]
"""
import math
import sys

from PIL import Image, ImageDraw

import pilota2 as E
import personaggi as P
import scenografie as S
import stile

W, H = E.W, E.H
INK = E.INK
font, testo_ombra = E.font, E.testo_ombra

class BibliotecaLibro(S.Biblioteca):
    """La biblioteca con il libro verde appoggiato sulla poltrona vuota del signor Tomo."""

    def _davanti(self):
        img = super()._davanti()
        d = ImageDraw.Draw(img)
        x, y = self.TAVOLI["C"], 1245
        d.polygon([(x - 120, y), (x + 110, y - 20), (x + 130, y + 40), (x - 100, y + 60)], fill=(40, 110, 70, 255), outline=INK)
        d.line([(x - 120, y), (x + 110, y - 20), (x + 130, y + 40), (x - 100, y + 60), (x - 120, y)], fill=INK, width=6)
        for cx in (x - 30, x + 40):
            d.ellipse([cx - 22, y + 4, cx + 22, y + 34], outline=(240, 200, 90, 255), width=6)
        return img


V = BibliotecaLibro
TAV = V.TAVOLI
CORR = V.CORRIDOIO
BORT = V.BORTOLO


E.V = V
E.TAV = TAV
E.BORT = BORT
E.COPIONE = "copione_ep18.json"
E.DISEGNO.update({"ROSMARINA": P.rosmarina})
E.TESTA.update({"ROSMARINA": 460})
E.COLORE.update({"ROSMARINA": (150, 230, 140)})
E.NOME.update({"ROSMARINA": "ROSMARINA"})
E.FERMI = ()
E.TEMPO.update({"TIC": 1.06, "VOCE": 1.1})
E.NOME.update({"VOCE": "???"})
E.COLORE.update({"VOCE": (130, 200, 150)})
E.DISEGNO.update({"MACCHINISTA": P.macchinista})
E.TESTA.update({"MACCHINISTA": 580})
E.NOME.update({"MACCHINISTA": "IL MACCHINISTA"})
E.COLORE.update({"MACCHINISTA": (200, 200, 200)})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 18", "hud": "S1 · EP 18", "titolo": "NOTTE 18  ·  LA FIRMA",
    "bigl_nome": "Tic", "bigl_posto": "Ultima pagina", "bigl_timbro": "IL PROSSIMO?",
    "bigl_righe": ("Il biglietto di Tic.", "Bucato solo a metà..."),
    "numero": "18", "prossimo": "EPISODIO 19  ·  IL MINUTO CHE MANCA", "bigl_xy": (2250, 1660), "mezza": True,
    "miss_titolo": "GUARDA LA COPERTINA DEL LIBRO", "miss_tag": "INDIZIO 19",
    "miss_righe": [("La copertina è verde", INK), ("con due occhiali dorati.", INK),
                   ("A chi assomiglia", INK), ("questo libro?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTA?", "miss_commenti": "Scrivi nei commenti A CHI assomiglia",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
}
E.INIZIALE = INIZIALE

_dividi_auto = E.dividi.dividi
# Tagli a mano sulle pause misurate della registrazione di Tic (il taglio automatico slittava).
TAGLI_TIC = [(0.0, 6.46), (7.2, 13.16), (14.04, 20.56), (21.36, 26.1), (26.68, 31.14), (31.8, 33.4),
             (34.0, 37.82), (38.7, 45.18), (45.82, 51.48), (52.36, 55.58), (56.46, 61.68), (62.76, 73.24)]


def _dividi_ep18(a, testi):
    tagli = _dividi_auto(a, testi)
    if TAGLI_TIC and testi and testi[0].startswith("Ieri, sulla leva"):
        return TAGLI_TIC
    return tagli


E.dividi.dividi = _dividi_ep18

FERMO = (360, 360)   # i baffi-lancetta di Tic bloccati: si ferma per un minuto
C_ = TAV["C"]
E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "y01"},
    {"pausa": 0.3},
    {"id": "y02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "y03", "sfx": [(0.6, "battito", 0.6)]},
    {"pausa": 0.4},
    {"scena": "ristorante", "pausa": 2.0, "ora": "23:50", "sfx": [(0.0, "porta", 0.6)],
     "set": {"TIC": {"va": 1200, "espr": "preoccupato"}},
     "cam": {"punto": (1200, 1100), "z": 1.1, "taglio": True}},
    {"id": "y04", "set": {"TIC": {"braccia": "pensa"}}, "cam": {"chi": ["TIC"], "z": 1.9, "taglio": True}},
    {"pausa": 1.6, "set": {"TIC": {"va": C_ - 330, "braccia": "giu", "espr": "neutro"}},
     "cam": {"punto": (C_ - 150, 1100), "z": 1.15, "taglio": True}},
    {"id": "y05", "set": {"TIC": {"braccia": "indica", "espr": "sorpreso"}}, "cam": {"punto": (C_ - 80, 1150), "z": 1.5, "taglio": True}},
    {"pausa": 0.4, "set": {"TIC": {"braccia": "giu"}}, "sfx": [(0.1, "battito", 0.9)]},
    {"id": "y06", "sfx": [(0.0, "pagine", 0.6)], "cam": {"punto": (C_, 1200), "z": 2.2, "z_fine": 2.6, "taglio": True}},
    {"pausa": 0.3},
    {"id": "y07", "set": {"TIC": {"espr": "spaventato", "braccia": "alza"}}, "cam": {"chi": ["TIC"], "z": 2.0, "taglio": True}},
    {"pausa": 0.4, "set": {"TIC": {"braccia": "giu", "espr": "sospettoso"}}},
    {"scena": "copertina", "id": "y08", "sfx": [(0.0, "pagine", 0.8), (2.2, "battito", 0.9)]},
    {"pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"scena": "calligrafia", "id": "y09", "sfx": [(0.0, "pagine", 0.8)]},
    {"pausa": 0.6},
    {"scena": "ristorante", "id": "y10", "set": {"TIC": {"espr": "sospettoso", "braccia": "pensa"}},
     "cam": {"chi": ["TIC"], "z": 2.1, "z_fine": 2.5, "taglio": True}},
    {"pausa": 1.0, "ora": "23:59", "set": {"TIC": {"braccia": "giu", "espr": "preoccupato"}},
     "cam": {"punto": (C_ - 150, 1150), "z": 1.2, "taglio": True}},
    {"id": "y11", "cam": {"chi": ["TIC"], "z": 2.0, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 1.6, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0)],
     "set": {"TIC": {"espr": "neutro", "braccia": "giu", "a": None, "lancette": FERMO}},
     "cam": {"chi": ["TIC"], "z": 1.6, "taglio": True}, "ombra": True},
    {"id": "y12", "sfx": [(0.2, "pagine", 1.0)], "cam": {"chi": ["TIC"], "z": 2.2, "z_fine": 2.8, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "battito", 0.9)]},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"espr": "sorpreso", "lancette": None}},
     "cam": {"punto": (C_ - 150, 1120), "z": 1.1, "taglio": True}},
    {"pausa": 0.3, "cam": {"punto": (2150, 1380), "z": 1.6}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "y13", "set": {"TIC": {"espr": "spaventato", "a": None, "braccia": "giu"}},
     "sfx": [(0.2, "battito", 0.8)], "cam": {"chi": ["TIC"], "z": 2.0, "z_fine": 2.6, "taglio": True}},
    {"pausa": 1.2, "sfx": [(0.0, "colpo", 1.0)], "cam": {"chi": ["TIC"], "z": 2.6, "z_fine": 3.0, "taglio": True}},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "y14"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FONO", "Ha sentito tutto.", (90, 50, 20), True),
              ("ROSMARINA", "Coltiva segreti.", (40, 100, 40), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def _fondo(t):
    f = S.grad(W, H, (26, 18, 14), (70, 44, 30)).convert("RGBA")
    g = S.glow(700, (255, 220, 160), 0.45)
    f.alpha_composite(g, (W // 2 - 700, 1050 - 700))
    return f


def _fine(f, titolo, t):
    d = ImageDraw.Draw(f)
    testo_ombra(d, (W // 2, 380), titolo, font(E.F_TIT, 90), (255, 206, 90), stroke=10)
    f.alpha_composite(E.risorse().vig)
    if t < 0.3:
        f = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), f, t / 0.3)
    return f


def _copertina(t, dur):
    """La copertina del libro: verde, con due occhiali dorati disegnati sopra."""
    f = _fondo(t)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = 170, 560, W - 170, 1560
    d.rounded_rectangle([x0 + 16, y0 + 20, x1 + 16, y1 + 20], 30, fill=(10, 6, 4))
    d.rounded_rectangle([x0, y0, x1, y1], 30, fill=(40, 110, 70), outline=INK[:3], width=9)
    d.rectangle([x0 + 40, y0, x0 + 100, y1], fill=(30, 86, 54))
    d.rounded_rectangle([x0 + 170, y0 + 90, x1 - 80, y0 + 300], 20, fill=(214, 170, 90), outline=INK[:3], width=6)
    # gli occhiali dorati
    cy = y0 + 560
    for cx in (W // 2 - 130, W // 2 + 170):
        d.ellipse([cx - 110, cy - 100, cx + 110, cy + 100], outline=(240, 200, 90), width=22)
        d.ellipse([cx - 110, cy - 100, cx + 110, cy + 100], outline=INK[:3], width=5)
    d.line([(W // 2 - 20, cy - 20), (W // 2 + 60, cy - 20)], fill=(240, 200, 90), width=18)
    lay = stile.gomma(lay, 1.2, lucido=1.0)
    f.alpha_composite(lay)
    d = ImageDraw.Draw(f)
    d.text(((x0 + 170 + x1 - 80) // 2, y0 + 160), "IL VIAGGIO", font=font(E.F_TIT, 62), fill=(80, 50, 20), anchor="mm")
    d.text(((x0 + 170 + x1 - 80) // 2, y0 + 240), "PER FONDOVALLE", font=font(E.F_TIT, 52), fill=(80, 50, 20), anchor="mm")
    return _fine(f, "LA COPERTINA", t)


def _calligrafia(t, dur):
    """La pagina nuova: una calligrafia tonda e blu che si scrive da sola."""
    f = _fondo(t)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = 150, 540, W - 150, 1600
    d.rectangle([x0 + 14, y0 + 18, x1 + 14, y1 + 18], fill=(10, 6, 4))
    d.rectangle([x0, y0, x1, y1], fill=(246, 236, 210), outline=INK[:3], width=7)
    lay = stile.gomma(lay, 1.0, lucido=0.6)
    f.alpha_composite(lay)
    d = ImageDraw.Draw(f)
    d.text((W // 2, y0 + 110), "Capitolo 18", font=font(E.F_TIT, 64), fill=(120, 90, 60), anchor="mm")
    d.text((W // 2, y0 + 190), "La firma", font=font(E.F_TYPE, 48), fill=(150, 120, 90), anchor="mm")
    righe = ["Il controllore aprì il libro", "e capì che mancava", "solo un personaggio:", "lui."]
    n = int(max(0, t - 0.3) * 20)
    for k, rg in enumerate(righe):
        d.text((x0 + 70, y0 + 330 + k * 110), rg[:max(0, n)], font=font(E.F_TIT, 58), fill=(30, 50, 150), anchor="lm")
        n -= len(rg)
    if n > 0:
        d.text((x1 - 150, y1 - 110), "T.", font=font(E.F_TIT, 110), fill=(30, 50, 150), anchor="mm")
    return _fine(f, "LA CALLIGRAFIA", t)


E.SCENE_EXTRA["copertina"] = lambda fr, t, dur: _copertina(t, dur)
E.SCENE_EXTRA["calligrafia"] = lambda fr, t, dur: _calligrafia(t, dur)


def occhiali_icona(r):
    """Un libro verde con due occhiali e un punto di domanda."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([int(0.45 * R), int(0.3 * R), int(1.55 * R), int(1.7 * R)], 12 * k, fill=(40, 110, 70), outline=INK[:3], width=5 * k)
    for cx in (int(0.78 * R), int(1.22 * R)):
        d.ellipse([cx - int(0.17 * R), int(0.9 * R), cx + int(0.17 * R), int(1.22 * R)], outline=(240, 200, 90), width=5 * k)
    d.text((R, int(0.58 * R)), "?", font=font(E.F_TIT, int(0.5 * R)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = occhiali_icona


def scena_freddo(fr, t, dur):
    """L'aiuto sull'indizio di ieri, senza svelarlo."""
    f = S.grad(W, H, (16, 10, 30), (70, 30, 40)).convert("RGBA")
    g = S.glow(600, (255, 190, 110), 0.5)
    f.alpha_composite(g, (W // 2 - 600, 1250 - 600))
    im, (fx, fy) = P.tic({"t": t, "espr": "preoccupato" if t < dur * 0.55 else "sospettoso", "braccia": "pensa",
                          "scala": 1.45, "bocca": 0.0, "sguardo": (-0.3, -0.3)})
    f.alpha_composite(im, (W // 2 + 40 - fx, 2050 - fy))
    d = ImageDraw.Draw(f)
    testo_ombra(d, (W // 2, 230), E.EP["stagione"], font(E.F_TYPE, 46), (255, 206, 90), stroke=6)
    testo_ombra(d, (W // 2, 360), "L'INDIZIO DI IERI", font(E.F_TIT, 104), (255, 206, 90), stroke=10)
    box = [80, 450, W - 80, 760]
    d.rounded_rectangle(box, 30, fill=(244, 230, 186), outline=(214, 166, 62), width=8)
    righe = ["Sulla leva c'era un biglietto", "firmato con una T..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 17!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
