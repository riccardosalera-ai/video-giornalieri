"""Episodio 9 di "L'ultimo treno per Fondovalle": i giocattoli.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep9.py uscita.mp4 [--anteprima 3,10]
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

V = S.VagoneGiocattoli
TAV = V.TAVOLI
CORR = V.CORRIDOIO
BORT = V.BORTOLO


E.V = V
E.TAV = TAV
E.BORT = BORT
E.COPIONE = "copione_ep9.json"
E.DISEGNO.update({"CARICA": P.carica})
E.TESTA.update({"CARICA": 520})
E.COLORE.update({"CARICA": (250, 130, 130)})
E.NOME.update({"CARICA": "CAPORALE CARICA"})
E.FERMI = ()
E.TEMPO.update({"TIC": 1.06, "CARICA": 1.15})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 9", "hud": "S1 · EP 9", "titolo": "NOTTE 9  ·  I GIOCATTOLI",
    "bigl_nome": "Caporale Carica", "bigl_posto": "Vagone giocattoli", "bigl_timbro": "NOVE!",
    "bigl_righe": ("Nono biglietto bucato a STELLA.", "E Tic... non si è accorto di niente."),
    "numero": "9", "prossimo": "EPISODIO 10  ·  IL MINUTO CHE MANCA", "bigl_xy": (2050, 1660),
    "miss_titolo": "GUARDA I BAFFI DI TIC", "miss_tag": "INDIZIO 10",
    "miss_righe": [("Quando tornano le luci,", INK), ("guarda bene Tic.", INK),
                   ("I suoi baffi sono lancette...", INK), ("Cosa hanno di strano?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTO?", "miss_commenti": "Scrivi nei commenti cosa hai visto",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "FIAMMETTA": {"x": -300, "y": CORR, "scala": 1.05, "strato": "davanti"},
    "CARICA": {"x": 1300, "y": 1700, "scala": 0.9, "strato": "medio", "braccia": "giu"},
}
E.INIZIALE = INIZIALE

FERMO = (360, 360)   # i baffi-lancetta di Tic bloccati dritti in giù: si è fermato anche lui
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
    {"scena": "ristorante", "pausa": 2.6, "ora": "23:50", "sfx": [(0.0, "porta", 0.5)],
     "set": {"TIC": {"va": 880, "espr": "neutro"}, "FIAMMETTA": {"va": 700, "espr": "felice", "sguardo": (0.2, -0.8)}},
     "cam": {"punto": (1100, 950), "z": 1.0, "taglio": True}},
    {"id": "g05", "set": {"CARICA": {"espr": "sospettoso", "braccia": "saluta", "a": "TIC"}, "TIC": {"a": "CARICA", "espr": "sorpreso"}, "FIAMMETTA": {"sguardo": None, "a": "CARICA"}},
     "cam": {"chi": ["CARICA"], "z": 1.8, "taglio": True}},
    {"pausa": 0.3, "set": {"CARICA": {"braccia": "giu", "espr": "felice"}, "TIC": {"espr": "neutro"}}},
    {"id": "g06", "set": {"FIAMMETTA": {"espr": "felice", "braccia": "indica"}}, "cam": {"chi": ["FIAMMETTA", "CARICA"], "z": 1.4}},
    {"id": "g07", "set": {"CARICA": {"espr": "preoccupato", "braccia": "pensa"}, "FIAMMETTA": {"braccia": "giu"}},
     "cam": {"chi": ["CARICA"], "z": 1.9, "z_fine": 2.2}},
    {"id": "g08", "set": {"TIC": {"espr": "sorpreso", "braccia": "fianchi"}}, "sfx": [(0.2, "battito", 0.7)],
     "cam": {"chi": ["TIC"], "z": 2.0, "taglio": True}},
    {"pausa": 0.3},
    {"id": "g09", "set": {"CARICA": {"espr": "sospettoso", "braccia": "indica", "a": "TIC"}}, "sfx": [(1.2, "battito", 0.8)],
     "cam": {"chi": ["CARICA"], "z": 2.0, "z_fine": 2.5, "taglio": True}},
    {"pausa": 0.3, "set": {"CARICA": {"braccia": "giu"}}},
    {"id": "g10", "set": {"TIC": {"espr": "arrabbiato", "braccia": "alza"}}, "cam": {"chi": ["TIC"], "z": 2.1, "taglio": True}},
    {"pausa": 0.4, "set": {"TIC": {"braccia": "giu", "espr": "preoccupato"}}},
    {"id": "g11", "set": {"FIAMMETTA": {"espr": "preoccupato", "a": "TIC", "sguardo": (0.6, -0.8)}}, "sfx": [(0.2, "battito", 0.8)],
     "cam": {"chi": ["FIAMMETTA", "TIC"], "z": 1.6, "taglio": True}},
    {"pausa": 1.6, "ora": "23:59", "set": {"TIC": {"va": 1550, "a": "CARICA", "braccia": "giu"}, "FIAMMETTA": {"va": 1750, "a": "TIC", "sguardo": None},
                                           "CARICA": {"va": 2050, "a": "TIC"}},
     "cam": {"punto": (1800, 1150), "z": 1.25, "taglio": True}},
    {"id": "g12", "set": {"TIC": {"espr": "preoccupato", "braccia": "indica"}, "FIAMMETTA": {"braccia": "lanterna"}, "CARICA": {"braccia": "saluta"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.5, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}, "FIAMMETTA": {"espr": "preoccupato"}, "CARICA": {"braccia": "giu"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.4, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"x": 1550, "va": 1550, "espr": "neutro", "braccia": "giu", "verso": 1, "a": None, "lancette": FERMO, "palpebre": 0.0},
             "FIAMMETTA": {"x": 1750, "va": 1750, "espr": "spaventato", "braccia": "lanterna", "verso": 1, "sguardo": (0.8, -0.3)}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.25, "taglio": True, "dx": 250}, "ombra": True},
    {"id": "g13", "set": {"CARICA": {"espr": "spaventato", "braccia": "giu", "a": None, "sguardo": (0, 0)}},
     "cam": {"chi": ["CARICA"], "z": 1.9, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "battito", 0.9)], "set": {"CARICA": {"visibile": False}},
     "cam": {"chi": ["CARICA"], "z": 1.9}},
    {"id": "g14", "set": {"FIAMMETTA": {"espr": "spaventato", "braccia": "lanterna", "verso": -1, "sguardo": None, "a": "TIC"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.6, "taglio": True}},
    {"pausa": 0.4},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"espr": "sorpreso", "verso": 1},
             "FIAMMETTA": {"espr": "spaventato", "braccia": "giu", "a": "TIC", "sguardo": None}},
     "cam": {"punto": (1650, 1120), "z": 1.1, "taglio": True}},
    {"id": "g15", "set": {"TIC": {"espr": "spaventato", "braccia": "alza", "a": "FIAMMETTA"}}, "cam": {"chi": ["TIC"], "z": 2.0, "taglio": True}},
    {"pausa": 0.3, "set": {"TIC": {"braccia": "giu"}}, "cam": {"punto": (2000, 1380), "z": 1.6}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "g16", "set": {"FIAMMETTA": {"espr": "spaventato", "braccia": "indica", "a": "TIC"}, "TIC": {"braccia": "giu", "a": "FIAMMETTA", "espr": "preoccupato"}},
     "sfx": [(0.2, "battito", 0.8)], "cam": {"chi": ["FIAMMETTA", "TIC"], "z": 1.6, "taglio": True}},
    {"pausa": 1.4, "sfx": [(0.0, "colpo", 1.0)], "set": {"TIC": {"espr": "spaventato", "a": None}, "FIAMMETTA": {"braccia": "giu"}},
     "cam": {"chi": ["TIC"], "z": 2.6, "z_fine": 3.1, "taglio": True}},
    {"pausa": 0.3},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "g17"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FIAMMETTA", "la clandestina", (170, 70, 30), False),
              ("CARICA", "Si ferma a mezzanotte.", (140, 30, 30), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def baffi_icona(r):
    """Il quadrante di Tic con le lancette-baffi dritte in giù e un punto di domanda."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = R
    rr = int(0.8 * R)
    d.ellipse([c - rr - 14 * k, c - rr - 14 * k, c + rr + 14 * k, c + rr + 14 * k], fill=(214, 170, 70), outline=INK[:3], width=5 * k)
    d.ellipse([c - rr, c - rr, c + rr, c + rr], fill=(250, 246, 236), outline=INK[:3], width=4 * k)
    for q in range(12):
        a = math.radians(q * 30)
        d.line([c + 0.82 * rr * math.cos(a), c + 0.82 * rr * math.sin(a), c + 0.95 * rr * math.cos(a), c + 0.95 * rr * math.sin(a)], fill=INK[:3], width=3 * k)
    d.line([c - 10 * k, c, c - 10 * k, c + 0.7 * rr], fill=INK[:3], width=9 * k)
    d.line([c + 10 * k, c, c + 10 * k, c + 0.7 * rr], fill=INK[:3], width=9 * k)
    d.text((c, c - 0.42 * rr), "?", font=font(E.F_TIT, int(0.6 * rr)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = baffi_icona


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
    righe = ["Sul timbro della lettera", "c'era un'ora molto strana..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 8!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
