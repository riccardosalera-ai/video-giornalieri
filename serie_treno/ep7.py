"""Episodio 7 di "L'ultimo treno per Fondovalle": l'osservatorio.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep7.py uscita.mp4 [--anteprima 3,10]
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

V = S.Osservatorio
TAV = V.TAVOLI
CORR = V.CORRIDOIO
BORT = V.BORTOLO


E.V = V
E.TAV = TAV
E.BORT = BORT
E.COPIONE = "copione_ep7.json"
E.DISEGNO.update({"BUSSOLA": P.bussola})
E.TESTA.update({"BUSSOLA": 470})
E.COLORE.update({"BUSSOLA": (150, 220, 210)})
E.NOME.update({"BUSSOLA": "BUSSOLA"})
E.FERMI = ()
E.TEMPO.update({"TIC": 1.06, "LENTE": 1.1})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 7", "hud": "S1 · EP 7", "titolo": "NOTTE 7  ·  L'OSSERVATORIO",
    "bigl_nome": "Bussola", "bigl_posto": "Osservatorio", "bigl_timbro": "SETTE!",
    "bigl_righe": ("Settimo biglietto bucato a STELLA.", "E sulla mappa di Lente, un buco nuovo."),
    "numero": "7", "prossimo": "EPISODIO 8  ·  IL VAGONE POSTALE", "bigl_xy": (2050, 1660),
    "miss_titolo": "GUARDA IL TELESCOPIO", "miss_tag": "INDIZIO 8",
    "miss_righe": [("Sul grande telescopio", INK), ("c'è qualcosa che non", INK),
                   ("dovrebbe esserci.", INK), ("Che cos'è? Dove si trova?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTO?", "miss_commenti": "Scrivi nei commenti COSA hai visto",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "FIAMMETTA": {"x": -300, "y": CORR, "scala": 1.05, "strato": "davanti"},
    "LENTE": {"x": 1250, "y": 1660, "scala": 0.85, "strato": "medio", "verso": 1, "sguardo": (0.3, -0.9)},
    "BUSSOLA": {"x": 3500, "y": 1700, "scala": 0.95, "strato": "medio", "braccia": "giu"},
}
E.INIZIALE = INIZIALE

MX, MY = V.MAPPA
E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "o01"},
    {"pausa": 0.3},
    {"id": "o02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "o03"},
    {"pausa": 0.3},
    {"id": "o04"},
    {"pausa": 0.8},
    {"scena": "ristorante", "pausa": 2.6, "ora": "23:50", "sfx": [(0.0, "porta", 0.5)],
     "set": {"TIC": {"va": 820, "espr": "sorpreso"}, "FIAMMETTA": {"va": 640, "espr": "sorpreso", "sguardo": (0.2, -0.9)}},
     "cam": {"punto": (1100, 900), "z": 1.0, "taglio": True}},
    {"id": "o05", "set": {"LENTE": {"espr": "preoccupato", "braccia": "pensa"}, "TIC": {"a": "LENTE", "espr": "neutro"}, "FIAMMETTA": {"sguardo": None, "a": "LENTE"}},
     "cam": {"chi": ["LENTE"], "z": 1.8, "z_fine": 2.1, "taglio": True}},
    {"pausa": 0.3, "set": {"LENTE": {"braccia": "giu", "sguardo": None, "a": "FIAMMETTA"}}},
    {"id": "o06", "set": {"FIAMMETTA": {"espr": "felice", "braccia": "indica"}}, "cam": {"chi": ["FIAMMETTA", "LENTE"], "z": 1.4}},
    {"id": "o07", "set": {"LENTE": {"espr": "felice", "braccia": "indica"}, "FIAMMETTA": {"braccia": "giu", "sguardo": (0.6, -0.9)}},
     "cam": {"punto": (MX, MY + 80), "z": 1.55, "taglio": True}},
    {"id": "o08", "set": {"TIC": {"espr": "sospettoso", "braccia": "fianchi"}, "LENTE": {"braccia": "giu", "a": "TIC"}},
     "sfx": [(0.3, "battito", 0.8)], "cam": {"chi": ["TIC"], "z": 2.1, "taglio": True}},
    {"pausa": 0.3},
    {"id": "o09", "set": {"LENTE": {"espr": "preoccupato", "braccia": "pensa"}}, "cam": {"chi": ["LENTE"], "z": 1.9, "z_fine": 2.2, "taglio": True}},
    {"pausa": 1.6, "sfx": [(0.0, "porta", 0.7)], "set": {"BUSSOLA": {"va": 2000, "espr": "felice"}, "TIC": {"braccia": "giu", "espr": "sorpreso"},
                                                         "LENTE": {"braccia": "giu"}},
     "cam": {"punto": (1700, 1100), "z": 1.05, "taglio": True}},
    {"id": "o10", "set": {"BUSSOLA": {"braccia": "alza", "a": "TIC"}}, "cam": {"chi": ["BUSSOLA"], "z": 1.8, "taglio": True}},
    {"pausa": 0.3, "set": {"BUSSOLA": {"braccia": "giu"}}},
    {"id": "o11", "set": {"FIAMMETTA": {"espr": "preoccupato", "a": "BUSSOLA", "va": 1100}}, "cam": {"chi": ["FIAMMETTA"], "z": 1.9, "taglio": True}},
    {"id": "o12", "set": {"BUSSOLA": {"espr": "sospettoso", "braccia": "indica"}}, "sfx": [(0.4, "battito", 0.7)],
     "cam": {"chi": ["BUSSOLA"], "z": 1.9, "z_fine": 2.3, "taglio": True}},
    {"pausa": 1.6, "ora": "23:59", "set": {"TIC": {"va": 1600, "a": "BUSSOLA", "espr": "preoccupato"}, "FIAMMETTA": {"va": 1800, "a": "BUSSOLA"},
                                           "BUSSOLA": {"braccia": "giu", "va": 2050}},
     "cam": {"punto": (2350, 1180), "z": 1.45, "taglio": True}},
    {"id": "o13", "set": {"FIAMMETTA": {"braccia": "lanterna"}}, "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.5, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}, "FIAMMETTA": {"espr": "preoccupato"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.4, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"x": 1500, "va": 1500, "espr": "spaventato", "braccia": "difesa", "verso": 1, "a": None, "lancette": None},
             "FIAMMETTA": {"x": 1700, "va": 1700, "espr": "spaventato", "braccia": "lanterna", "verso": 1, "sguardo": (0.8, -0.3)}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.25, "taglio": True, "dx": 250}, "ombra": True},
    {"id": "o14", "set": {"BUSSOLA": {"espr": "spaventato", "braccia": "alza", "a": None, "sguardo": (0, 0)}},
     "cam": {"chi": ["BUSSOLA"], "z": 1.9, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "battito", 0.9)], "set": {"BUSSOLA": {"visibile": False}},
     "cam": {"chi": ["BUSSOLA"], "z": 1.9}},
    {"id": "o15", "set": {"FIAMMETTA": {"espr": "spaventato", "braccia": "lanterna", "a": "TIC"}, "TIC": {"espr": "spaventato", "a": "FIAMMETTA"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.75, "taglio": True}},
    {"pausa": 0.4},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"x": 1500, "va": 1500, "espr": "sorpreso", "braccia": "giu", "verso": 1, "a": None},
             "FIAMMETTA": {"x": 1750, "va": 1750, "espr": "spaventato", "braccia": "giu", "a": None, "sguardo": None},
             "LENTE": {"espr": "spaventato", "a": None}},
     "cam": {"punto": (1650, 1120), "z": 1.05, "taglio": True}},
    {"id": "o16", "set": {"TIC": {"espr": "spaventato", "braccia": "indica", "sguardo": (0.2, -0.9)}},
     "sfx": [(0.8, "battito", 0.8)], "cam": {"punto": (MX, MY + 40), "z": 1.6, "taglio": True}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "o17", "set": {"LENTE": {"espr": "spaventato", "braccia": "alza", "a": "TIC"}, "TIC": {"braccia": "giu", "a": "LENTE", "espr": "sospettoso"}},
     "cam": {"chi": ["LENTE"], "z": 1.9, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.0, "colpo", 1.0)], "set": {"LENTE": {"braccia": "giu"}},
     "cam": {"chi": ["TIC"], "z": 2.5, "taglio": True}},
    {"pausa": 0.4},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "o18"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FIAMMETTA", "la clandestina", (170, 70, 30), False),
              ("BUSSOLA", "Conosce la strada?", (30, 70, 90), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def telescopio_icona(r):
    """Il telescopio d'ottone con l'oculare coperto da un punto di domanda."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = R
    ang = math.radians(-35)
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = -sa, ca
    def tubo(r0, r1, l0, l1, col):
        p = [(c + ca * l0 + nx * r0, c + sa * l0 + ny * r0), (c + ca * l1 + nx * r1, c + sa * l1 + ny * r1),
             (c + ca * l1 - nx * r1, c + sa * l1 - ny * r1), (c + ca * l0 - nx * r0, c + sa * l0 - ny * r0)]
        d.polygon(p, fill=col, outline=INK[:3])
        d.line(p + [p[0]], fill=INK[:3], width=5 * k)
    tubo(0.18 * R, 0.28 * R, -0.5 * R, 0.8 * R, (210, 168, 84))
    ox_, oy_ = c - ca * 0.62 * R, c - sa * 0.62 * R
    d.ellipse([ox_ - 0.3 * R, oy_ - 0.3 * R, ox_ + 0.3 * R, oy_ + 0.3 * R], fill=(246, 236, 210), outline=INK[:3], width=5 * k)
    d.text((ox_, oy_ + 0.02 * R), "?", font=font(E.F_TIT, int(0.45 * R)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = telescopio_icona


def mappa_bucata(frame, x0, y0, z, quando):
    """Dopo il buio: il biglietto di Bussola per terra e un buco a stella nuovo sulla mappa del cielo."""
    E.biglietto_base(frame, x0, y0, z, quando)
    d = ImageDraw.Draw(frame)
    x, y = MX - 40, MY - 130
    S.Osservatorio.stella(d, (x - x0) * z, (y - y0) * z, 30 * z, (8, 8, 16, 255), outline=(255, 120, 90, 255), width=max(2, int(4 * z)))


E.biglietto_base = E.biglietto_sul_tavolo
E.biglietto_sul_tavolo = mappa_bucata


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
    righe = ["Nel teatrino, il disco di Fonò", "ha registrato il buio..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai sentito?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 6!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
