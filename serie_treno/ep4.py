"""Episodio 4 di "L'ultimo treno per Fondovalle": la biblioteca.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep4.py uscita.mp4 [--anteprima 3,10]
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

V = S.Biblioteca
TAV = V.TAVOLI
CORR = V.CORRIDOIO
BORT = V.BORTOLO


E.V = V
E.TAV = TAV
E.BORT = BORT
E.COPIONE = "copione_ep4.json"
E.DISEGNO.update({"NONNA": P.nonna, "TERMOS": P.termos, "GOMMA": P.gomma})
E.TESTA.update({"NONNA": 345, "TERMOS": 520, "GOMMA": 430})
E.COLORE.update({"NONNA": (255, 170, 196), "TERMOS": (255, 140, 140), "GOMMA": (250, 160, 170)})
E.NOME.update({"NONNA": "NONNA CIABATTA", "TERMOS": "DOTT. TERMOS", "GOMMA": "MASTRO GOMMA"})
E.FERMI = ("TOMO",)
E.TEMPO.update({"TOMO": 1.2, "TIC": 1.06})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 4", "hud": "S1 · EP 4", "titolo": "NOTTE 4  ·  LA BIBLIOTECA",
    "bigl_nome": "Mastro Gomma", "bigl_posto": "Biblioteca  ·  Leggio", "bigl_timbro": "QUATTRO!",
    "bigl_righe": ("Quarto biglietto bucato a STELLA.", "E Tomo non si è mai mosso..."),
    "numero": "4", "prossimo": "EPISODIO 5  ·  LA SERRA", "bigl_xy": (TAV["A"], 1320),
    "miss_titolo": "TROVA IL LIBRO STRAPPATO", "miss_tag": "INDIZIO 5",
    "miss_righe": [("A un libro di questa carrozza", INK), ("manca una pagina.", INK),
                   ("Il buco ha una forma precisa.", INK), ("Che forma ha? Dov'è il libro?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTO?", "miss_commenti": "Scrivi nei commenti la FORMA del buco",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "FIAMMETTA": {"x": -300, "y": CORR, "scala": 1.05, "strato": "davanti"},
    "TOMO": {"x": TAV["C"], "y": E.V.SEDUTI, "scala": 0.92, "seduto": True, "braccia": "libro", "strato": "dietro", "palpebre": 0.3},
    "GOMMA": {"x": TAV["A"] + 150, "y": 1700, "scala": 0.95, "strato": "medio", "braccia": "giu"},
}
E.INIZIALE = INIZIALE

E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "g01"},
    {"pausa": 0.3},
    {"id": "g02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "g03"},
    {"pausa": 0.3},
    {"id": "g04"},
    {"pausa": 0.8},
    {"scena": "ristorante", "pausa": 2.6, "ora": "23:53", "sfx": [(0.0, "porta", 0.5)],
     "set": {"TIC": {"va": 500, "espr": "neutro"}, "FIAMMETTA": {"va": 330, "espr": "sorpreso", "sguardo": (0.2, -0.8)}},
     "cam": {"punto": (650, 1100), "z": 1.08, "taglio": True}},
    {"id": "g05", "set": {"GOMMA": {"espr": "sospettoso", "braccia": "pensa", "a": "TIC"}, "TIC": {"a": "GOMMA"}, "FIAMMETTA": {"sguardo": None, "a": "GOMMA"}},
     "cam": {"chi": ["GOMMA"], "z": 1.7, "taglio": True}},
    {"pausa": 0.6, "set": {"GOMMA": {"braccia": "giu", "espr": "felice"}}},
    {"id": "g06", "set": {"FIAMMETTA": {"espr": "sospettoso", "braccia": "fianchi"}}, "cam": {"chi": ["FIAMMETTA", "GOMMA"], "z": 1.4}},
    {"pausa": 0.4},
    {"id": "g07", "set": {"GOMMA": {"espr": "preoccupato", "braccia": "fianchi"}}, "cam": {"chi": ["GOMMA"], "z": 1.9, "z_fine": 2.3}},
    {"pausa": 1.8, "ora": "23:56", "set": {"TIC": {"va": 2150, "a": None, "espr": "neutro", "braccia": "giu"}, "FIAMMETTA": {"va": 1950, "braccia": "giu"},
                                           "GOMMA": {"va": 1100}},
     "cam": {"punto": (1700, 1100), "z": 1.15}},
    {"id": "g08", "set": {"TOMO": {"espr": "felice", "a": "TIC"}, "TIC": {"a": "TOMO", "espr": "sorpreso"}},
     "cam": {"chi": ["TOMO"], "z": 1.7, "z_fine": 2.0}},
    {"pausa": 0.5},
    {"id": "g09", "set": {"TIC": {"espr": "sospettoso", "braccia": "fianchi"}}, "cam": {"chi": ["TIC", "TOMO"], "z": 1.45}},
    {"pausa": 0.5},
    {"id": "g10", "set": {"TOMO": {"espr": "sospettoso", "palpebre": 0.45}}, "sfx": [(0.4, "battito", 0.8), (1.6, "battito", 0.8)],
     "cam": {"chi": ["TOMO"], "z": 2.2, "z_fine": 2.8, "taglio": True}},
    {"pausa": 1.0, "ora": "23:59", "set": {"GOMMA": {"va": 1500, "a": "TIC"}, "TIC": {"va": 1800, "a": "GOMMA", "braccia": "giu"}, "FIAMMETTA": {"va": 1650}},
     "cam": {"punto": (1650, 1150), "z": 1.25, "taglio": True}},
    {"id": "g11", "set": {"GOMMA": {"espr": "neutro", "braccia": "indica"}}, "cam": {"chi": ["GOMMA"], "z": 1.8}},
    {"id": "g12", "set": {"FIAMMETTA": {"espr": "spaventato", "braccia": "alza", "a": "GOMMA"}, "GOMMA": {"braccia": "giu"}},
     "cam": {"chi": ["FIAMMETTA", "GOMMA"], "z": 1.5, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}, "FIAMMETTA": {"espr": "preoccupato", "braccia": "giu"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.4, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"x": 1800, "va": 1800, "espr": "spaventato", "braccia": "difesa", "verso": -1, "a": None, "lancette": None},
             "FIAMMETTA": {"x": 1950, "va": 1950, "espr": "spaventato", "braccia": "lanterna", "verso": -1, "sguardo": (-0.8, -0.3)}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.25, "taglio": True, "dx": -250}, "ombra": True},
    {"id": "g13", "set": {"GOMMA": {"espr": "spaventato", "braccia": "alza", "a": None, "sguardo": (0, 0)}},
     "cam": {"chi": ["GOMMA"], "z": 1.9, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "battito", 0.9)], "set": {"GOMMA": {"visibile": False}},
     "cam": {"chi": ["GOMMA"], "z": 1.9}},
    {"id": "g14", "set": {"FIAMMETTA": {"espr": "spaventato", "braccia": "lanterna", "a": "TIC"}, "TIC": {"espr": "spaventato", "a": "FIAMMETTA"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.75, "taglio": True}},
    {"pausa": 0.4},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"x": 1300, "va": 1300, "espr": "sorpreso", "braccia": "giu", "verso": -1, "a": None},
             "FIAMMETTA": {"x": 1550, "va": 1550, "espr": "spaventato", "braccia": "giu", "verso": -1, "a": None, "sguardo": None},
             "TOMO": {"espr": "neutro", "a": None, "palpebre": 0.2}},
     "cam": {"punto": (1300, 1120), "z": 1.1, "taglio": True}},
    {"id": "g15", "set": {"TIC": {"espr": "spaventato", "braccia": "alza", "va": 1000}}, "cam": {"punto": (TAV["A"] + 100, 1250), "z": 1.7}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "g16", "set": {"FIAMMETTA": {"espr": "sospettoso", "braccia": "indica", "a": "TOMO", "verso": 1, "x": 1900, "va": 1900},
                                           "TIC": {"x": 1700, "va": 1700, "braccia": "giu", "a": "TOMO"}},
     "cam": {"chi": ["FIAMMETTA", "TOMO"], "z": 1.4, "taglio": True}},
    {"id": "g17", "set": {"TOMO": {"espr": "felice", "palpebre": 0.5, "a": "FIAMMETTA"}, "FIAMMETTA": {"braccia": "giu", "espr": "spaventato"}},
     "sfx": [(0.2, "battito", 0.9), (1.3, "battito", 0.9)], "cam": {"chi": ["TOMO"], "z": 2.3, "z_fine": 3.0, "taglio": True}},
    {"pausa": 0.6},
    {"id": "g18", "sfx": [(0.0, "colpo", 1.0)], "set": {"TIC": {"espr": "preoccupato", "braccia": "giu", "a": None}},
     "cam": {"chi": ["TIC"], "z": 2.4, "taglio": True}},
    {"pausa": 0.6},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "g19"},
    {"pausa": 7.0},
]



E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FIAMMETTA", "la clandestina", (170, 70, 30), False),
              ("GOMMA", "Cancella gli errori.", (140, 40, 70), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def libro_icona(r):
    """Il libro aperto da trovare: una pagina con un buco coperto da un punto di domanda."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = R
    w, h = int(0.85 * R), int(1.05 * R)
    top = c - h // 2
    d.rectangle([c - w - 10 * k, top + h - 10 * k, c + w + 10 * k, top + h + 14 * k], fill=(40, 90, 70), outline=INK[:3], width=5 * k)
    d.polygon([(c - w, top + 14 * k), (c - 4 * k, top), (c - 4 * k, top + h), (c - w, top + h)], fill=(246, 236, 210), outline=INK[:3])
    d.polygon([(c + 4 * k, top), (c + w, top + 14 * k), (c + w, top + h), (c + 4 * k, top + h)], fill=(246, 236, 210), outline=INK[:3])
    d.line([(c - w, top + 14 * k), (c - 4 * k, top), (c - 4 * k, top + h), (c - w, top + h), (c - w, top + 14 * k)], fill=INK[:3], width=5 * k)
    d.line([(c + 4 * k, top), (c + w, top + 14 * k), (c + w, top + h), (c + 4 * k, top + h), (c + 4 * k, top)], fill=INK[:3], width=5 * k)
    for q in range(6):
        y = top + 30 * k + q * (h - 60 * k) // 6
        d.line([c - w + 14 * k, y, c - 18 * k, y - 3 * k], fill=(150, 140, 130), width=3 * k)
    d.text((c + w // 2, top + h // 2), "?", font=font(E.F_TIT, int(h * 0.6)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = libro_icona


def scena_freddo(fr, t, dur):
    """L'aiuto sull'indizio di ieri, senza svelarlo."""
    f = S.grad(W, H, (16, 10, 30), (70, 30, 40)).convert("RGBA")
    g = S.glow(600, (255, 190, 110), 0.5)
    f.alpha_composite(g, (W // 2 - 600, 1250 - 600))
    im, (fx, fy) = P.fiammetta({"t": t, "espr": "felice" if t < dur * 0.55 else "sospettoso", "braccia": "lanterna",
                                "scala": 1.6, "bocca": 0.0, "sguardo": (-0.3, -0.3)})
    f.alpha_composite(im, (W // 2 + 60 - fx, 1640 - fy))
    d = ImageDraw.Draw(f)
    testo_ombra(d, (W // 2, 230), E.EP["stagione"], font(E.F_TYPE, 46), (255, 206, 90), stroke=6)
    testo_ombra(d, (W // 2, 360), "L'INDIZIO DI IERI", font(E.F_TIT, 104), (255, 206, 90), stroke=10)
    box = [80, 450, W - 80, 760]
    d.rounded_rectangle(box, 30, fill=(244, 230, 186), outline=(214, 166, 62), width=8)
    righe = ["Tra le valigie, una scritta", "parlava di storie, non di viaggi..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 3!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
