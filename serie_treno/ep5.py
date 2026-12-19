"""Episodio 5 di "L'ultimo treno per Fondovalle": la serra.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep5.py uscita.mp4 [--anteprima 3,10]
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

V = S.Serra
TAV = V.TAVOLI
CORR = V.CORRIDOIO
BORT = V.BORTOLO


E.V = V
E.TAV = TAV
E.BORT = BORT
E.COPIONE = "copione_ep5.json"
E.DISEGNO.update({"ROSMARINA": P.rosmarina})
E.TESTA.update({"ROSMARINA": 460})
E.COLORE.update({"ROSMARINA": (150, 230, 140)})
E.NOME.update({"ROSMARINA": "ROSMARINA"})
E.FERMI = ()
E.TEMPO.update({"TIC": 1.06, "ROSMARINA": 1.05})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 5", "hud": "S1 · EP 5", "titolo": "NOTTE 5  ·  LA SERRA",
    "bigl_nome": "Fiammetta", "bigl_posto": "Nessuno", "bigl_timbro": "MEZZA STELLA",
    "bigl_righe": ("Il punzone si è fermato a METÀ.", "E il biglietto è quello di Fiammetta..."),
    "mezza": True,
    "numero": "5", "prossimo": "EPISODIO 6  ·  IL TEATRINO", "bigl_xy": (1650, 1660),
    "miss_titolo": "GUARDA LE FOGLIE", "miss_tag": "INDIZIO 6",
    "miss_righe": [("In questa serra, una pianta", INK), ("ha le foglie macchiate.", INK),
                   ("Non è terra. Non è acqua.", INK), ("Di che COLORE sono le macchie?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTA?", "miss_commenti": "Scrivi il COLORE nei commenti",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "FIAMMETTA": {"x": -300, "y": CORR, "scala": 1.05, "strato": "davanti"},
    "ROSMARINA": {"x": TAV["B"] + 120, "y": 1700, "scala": 0.95, "strato": "medio", "braccia": "giu"},
}
E.INIZIALE = INIZIALE

C = TAV["C"]
E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "r01"},
    {"pausa": 0.3},
    {"id": "r02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "r03"},
    {"pausa": 0.3},
    {"id": "r04"},
    {"pausa": 0.8},
    {"scena": "ristorante", "pausa": 2.6, "ora": "23:52", "sfx": [(0.0, "porta", 0.5)],
     "set": {"TIC": {"va": 600, "espr": "neutro"}, "FIAMMETTA": {"va": 420, "espr": "sorpreso", "sguardo": (0.2, -0.8)}},
     "cam": {"punto": (800, 1100), "z": 1.08, "taglio": True}},
    {"id": "r05", "set": {"ROSMARINA": {"espr": "sospettoso", "braccia": "alza", "a": "TIC", "va": 1150},
                          "TIC": {"a": "ROSMARINA", "espr": "sorpreso"}, "FIAMMETTA": {"sguardo": None, "a": "ROSMARINA"}},
     "cam": {"chi": ["ROSMARINA"], "z": 1.7, "taglio": True}},
    {"pausa": 0.5, "set": {"ROSMARINA": {"braccia": "giu", "espr": "felice"}, "TIC": {"espr": "neutro"}}},
    {"id": "r06", "set": {"FIAMMETTA": {"espr": "sospettoso", "braccia": "fianchi"}}, "cam": {"chi": ["FIAMMETTA", "ROSMARINA"], "z": 1.4}},
    {"pausa": 0.3},
    {"id": "r07", "set": {"ROSMARINA": {"espr": "neutro", "braccia": "pensa"}}, "cam": {"chi": ["ROSMARINA"], "z": 1.8, "z_fine": 2.1}},
    {"pausa": 0.4},
    {"id": "r08", "set": {"TIC": {"espr": "sospettoso", "braccia": "fianchi"}, "FIAMMETTA": {"braccia": "giu"}},
     "sfx": [(0.3, "battito", 0.7)], "cam": {"chi": ["TIC"], "z": 2.0, "taglio": True}},
    {"pausa": 1.8, "ora": "23:56", "set": {"ROSMARINA": {"va": C - 250, "a": None, "braccia": "giu", "espr": "preoccupato"},
                                           "TIC": {"va": C - 650, "braccia": "giu", "espr": "neutro"}, "FIAMMETTA": {"va": C - 480}},
     "cam": {"punto": (C - 300, 1150), "z": 1.15}},
    {"id": "r09", "set": {"ROSMARINA": {"braccia": "indica", "a": "TIC", "espr": "preoccupato"}},
     "cam": {"chi": ["ROSMARINA", "TIC"], "z": 1.35}},
    {"id": "r10", "set": {"FIAMMETTA": {"espr": "sorpreso", "a": "ROSMARINA"}, "ROSMARINA": {"braccia": "giu"}},
     "cam": {"chi": ["FIAMMETTA"], "z": 1.9, "taglio": True}},
    {"pausa": 0.3},
    {"id": "r11", "set": {"ROSMARINA": {"espr": "sospettoso", "braccia": "pensa"}},
     "sfx": [(0.2, "battito", 0.7)], "cam": {"chi": ["ROSMARINA"], "z": 1.9, "z_fine": 2.2, "taglio": True}},
    {"pausa": 1.4, "cam": {"punto": (C - 100, 1150), "z": 1.3, "taglio": True}},
    {"pausa": 0.6, "ora": "23:59", "set": {"TIC": {"va": 1750, "a": None}, "FIAMMETTA": {"va": 1550}, "ROSMARINA": {"va": 1950, "braccia": "giu"}},
     "cam": {"punto": (1750, 1150), "z": 1.25}},
    {"id": "r12", "set": {"TIC": {"espr": "preoccupato", "a": "FIAMMETTA"}, "FIAMMETTA": {"a": "TIC", "braccia": "lanterna"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.5, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}, "FIAMMETTA": {"espr": "preoccupato"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.4, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"x": 1450, "va": 1450, "espr": "spaventato", "braccia": "difesa", "verso": 1, "a": None, "lancette": None},
             "FIAMMETTA": {"x": 1300, "va": 1300, "espr": "spaventato", "braccia": "lanterna", "verso": 1, "sguardo": (0.8, -0.3)}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.25, "taglio": True, "dx": 250}, "ombra": True},
    {"id": "r13", "set": {"ROSMARINA": {"espr": "spaventato", "braccia": "alza", "a": None, "sguardo": (0, 0), "va": 2150}},
     "cam": {"chi": ["ROSMARINA"], "z": 1.8, "taglio": True}},
    {"id": "r14", "set": {"FIAMMETTA": {"x": 1700, "va": 1800, "espr": "arrabbiato", "braccia": "lanterna", "a": "ROSMARINA", "sguardo": None},
                          "ROSMARINA": {"va": 2050}},
     "sfx": [(0.0, "colpo", 0.8)], "cam": {"chi": ["FIAMMETTA", "ROSMARINA"], "z": 1.5, "taglio": True}},
    {"pausa": 0.4},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"x": 1500, "va": 1500, "espr": "sorpreso", "braccia": "giu", "verso": 1, "a": None},
             "FIAMMETTA": {"x": 1750, "va": 1750, "espr": "spaventato", "braccia": "giu", "a": None, "sguardo": None},
             "ROSMARINA": {"x": 2050, "va": 2050, "espr": "spaventato", "braccia": "giu"}},
     "cam": {"punto": (1750, 1120), "z": 1.1, "taglio": True}},
    {"id": "r15", "set": {"TIC": {"espr": "felice", "braccia": "alza", "a": "ROSMARINA"}}, "cam": {"chi": ["TIC", "ROSMARINA"], "z": 1.3}},
    {"pausa": 0.3, "set": {"TIC": {"braccia": "giu"}}},
    {"id": "r16", "set": {"ROSMARINA": {"espr": "preoccupato", "a": "FIAMMETTA", "braccia": "pensa"}, "FIAMMETTA": {"espr": "felice", "a": "ROSMARINA"}},
     "cam": {"chi": ["ROSMARINA", "FIAMMETTA"], "z": 1.6, "taglio": True}},
    {"pausa": 0.5, "set": {"FIAMMETTA": {"espr": "sorpreso", "a": None, "sguardo": (0, 0.9)}, "ROSMARINA": {"braccia": "giu"}},
     "cam": {"punto": (1680, 1400), "z": 1.8}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "r17", "set": {"FIAMMETTA": {"espr": "spaventato", "a": "TIC", "sguardo": None, "va": 1850}, "TIC": {"a": "FIAMMETTA", "espr": "preoccupato"}},
     "sfx": [(0.2, "battito", 0.8)], "cam": {"chi": ["FIAMMETTA"], "z": 2.0, "taglio": True}},
    {"pausa": 0.5},
    {"id": "r18", "sfx": [(0.0, "colpo", 1.0)], "set": {"TIC": {"espr": "spaventato", "braccia": "giu", "va": 1400}},
     "cam": {"chi": ["TIC"], "z": 2.4, "z_fine": 2.9, "taglio": True}},
    {"pausa": 0.6},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "r19"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FIAMMETTA", "la clandestina", (170, 70, 30), False),
              ("ROSMARINA", "Coltiva segreti.", (40, 100, 40), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def foglia_icona(r):
    """La foglia da guardare: grande e verde, con tre macchie coperte da un punto di domanda."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = R
    pts = []
    for q in range(41):
        u = q / 40
        a = math.pi * u
        pts.append((c - 0.42 * R * math.sin(a), c - 0.8 * R + 1.6 * R * u))
    for q in range(40, -1, -1):
        u = q / 40
        a = math.pi * u
        pts.append((c + 0.42 * R * math.sin(a), c - 0.8 * R + 1.6 * R * u))
    d.polygon(pts, fill=(110, 190, 90), outline=INK[:3])
    d.line(pts + [pts[0]], fill=INK[:3], width=6 * k)
    d.line([c, c - 0.75 * R, c, c + 0.95 * R], fill=(60, 120, 50), width=5 * k)
    for q in (-0.4, 0.0, 0.4):
        y = c + q * R
        d.line([c, y + 0.15 * R, c - 0.3 * R, y - 0.05 * R], fill=(60, 120, 50), width=3 * k)
        d.line([c, y + 0.15 * R, c + 0.3 * R, y - 0.05 * R], fill=(60, 120, 50), width=3 * k)
    d.ellipse([c - 0.3 * R, c - 0.3 * R, c + 0.3 * R, c + 0.3 * R], fill=(246, 236, 210), outline=INK[:3], width=5 * k)
    d.text((c, c + 0.02 * R), "?", font=font(E.F_TIT, int(0.5 * R)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = foglia_icona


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
    righe = ["In biblioteca, a un libro mancava", "un pezzo dalla forma familiare..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 4!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
