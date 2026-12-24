"""Episodio 10 di "L'ultimo treno per Fondovalle": il minuto che manca.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep10.py uscita.mp4 [--anteprima 3,10]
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

V = S.VagoneRistorante
TAV = V.TAVOLI
CORR = V.CORRIDOIO
BORT = V.BORTOLO


E.V = V
E.TAV = TAV
E.BORT = BORT
E.COPIONE = "copione_ep10.json"
E.FERMI = ("TOMO",)
E.TEMPO.update({"TIC": 1.06, "TOMO": 1.2})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 10", "hud": "S1 · EP 10", "titolo": "NOTTE 10  ·  IL MINUTO CHE MANCA",
    "bigl_nome": "Fiammetta", "bigl_posto": "Nessuno", "bigl_timbro": "FIAMMETTA",
    "bigl_righe": ("Il biglietto di Fiammetta.", "Adesso la stella è intera."),
    "numero": "10", "prossimo": "EPISODIO 11  ·  DA SOLO", "bigl_xy": (2100, 1690),
    "miss_titolo": "CHI NON ERA AL SUO POSTO?", "miss_tag": "INDIZIO 11",
    "miss_righe": [("Quando si spengono le luci,", INK), ("la lanterna illumina il vagone.", INK),
                   ("Qualcuno non è dove dovrebbe.", INK), ("Chi manca al suo posto?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTO?", "miss_commenti": "Scrivi nei commenti CHI manca",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "FIAMMETTA": {"x": -300, "y": CORR, "scala": 1.05, "strato": "davanti"},
    "TOMO": {"x": TAV["C"], "y": V.SEDUTI, "scala": 0.92, "seduto": True, "braccia": "libro", "strato": "dietro", "palpebre": 0.3},
    "MESTOLO": {"x": V.BANCONE - 160, "y": 1450, "scala": 0.95, "braccia": "mescola", "strato": "dietro"},
}
E.INIZIALE = INIZIALE

# La registrazione di Tic ha pause lunghe anche dentro le battute: il taglio automatico
# chiudeva la prima battuta dopo "Il vagone ristorante". Qui fissiamo i primi due tagli a mano.
_dividi_auto = E.dividi.dividi


def _dividi_ep10(a, testi):
    tagli = _dividi_auto(a, testi)
    if testi and testi[0].startswith("Decima notte"):
        tagli = [(tagli[0][0], 9.3), (10.42, 18.68)] + list(tagli[2:])
    return tagli


E.dividi.dividi = _dividi_ep10

FERMO = (360, 360)   # i baffi-lancetta di Tic bloccati: si ferma per un minuto
C_ = TAV["C"]
E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "m01"},
    {"pausa": 0.3},
    {"id": "m02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "m03"},
    {"pausa": 0.3},
    {"id": "m04"},
    {"pausa": 0.8},
    {"scena": "ristorante", "pausa": 2.8, "ora": "23:50", "sfx": [(0.0, "porta", 0.5)],
     "set": {"TIC": {"va": 2150, "espr": "neutro"}, "FIAMMETTA": {"va": 1950, "espr": "preoccupato", "sguardo": (0.2, -0.8)}},
     "cam": {"punto": (2000, 1050), "z": 1.0, "taglio": True}},
    {"id": "m05", "set": {"MESTOLO": {"espr": "arrabbiato", "braccia": "alza", "a": "TIC"}, "TIC": {"a": "MESTOLO"}, "FIAMMETTA": {"sguardo": None, "a": "MESTOLO"}},
     "cam": {"chi": ["MESTOLO"], "z": 1.8, "taglio": True}},
    {"pausa": 0.3, "set": {"MESTOLO": {"braccia": "mescola", "espr": "sospettoso"}}},
    {"id": "m06", "set": {"FIAMMETTA": {"espr": "felice", "braccia": "fianchi"}}, "cam": {"chi": ["FIAMMETTA", "TIC"], "z": 1.5}},
    {"id": "m07", "set": {"MESTOLO": {"espr": "felice", "braccia": "indica"}, "FIAMMETTA": {"braccia": "giu"}},
     "cam": {"chi": ["MESTOLO"], "z": 1.8, "z_fine": 2.1}},
    {"pausa": 0.4, "set": {"MESTOLO": {"braccia": "mescola"}}},
    {"id": "m08", "set": {"TOMO": {"espr": "felice", "palpebre": 0.5, "a": "FIAMMETTA"}, "FIAMMETTA": {"a": "TOMO", "espr": "sorpreso"}, "TIC": {"a": "TOMO"}},
     "sfx": [(0.4, "battito", 0.7)], "cam": {"chi": ["TOMO"], "z": 2.1, "z_fine": 2.6, "taglio": True}},
    {"id": "m09", "set": {"FIAMMETTA": {"espr": "sospettoso", "braccia": "fianchi"}}, "cam": {"chi": ["FIAMMETTA"], "z": 2.0, "taglio": True}},
    {"id": "m10", "set": {"TOMO": {"espr": "sospettoso", "palpebre": 0.45}}, "sfx": [(0.2, "battito", 0.9), (1.2, "battito", 0.9)],
     "cam": {"chi": ["TOMO"], "z": 2.4, "z_fine": 3.0, "taglio": True}},
    {"pausa": 1.4, "ora": "23:59", "set": {"TIC": {"va": 1950, "a": "FIAMMETTA", "braccia": "giu"}, "FIAMMETTA": {"va": 2100, "a": "TIC", "braccia": "giu"},
                                           "TOMO": {"espr": "neutro", "palpebre": 0.3, "a": None}},
     "cam": {"punto": (2050, 1150), "z": 1.3, "taglio": True}},
    {"id": "m11", "set": {"TIC": {"espr": "preoccupato"}, "FIAMMETTA": {"espr": "preoccupato", "braccia": "lanterna"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.6, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}, "FIAMMETTA": {"espr": "preoccupato"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.4, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"x": 1950, "va": 1950, "espr": "neutro", "braccia": "giu", "verso": 1, "a": None, "lancette": FERMO},
             "FIAMMETTA": {"x": 2100, "va": 2100, "espr": "spaventato", "braccia": "lanterna", "verso": 1, "sguardo": (0.8, -0.3)},
             "TOMO": {"visibile": False}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.25, "taglio": True, "dx": 200}, "ombra": True},
    {"pausa": 1.6, "sfx": [(0.3, "pagine", 0.9)], "set": {"FIAMMETTA": {"sguardo": (0.9, -0.2)}},
     "cam": {"punto": (C_ - 60, 1180), "z": 1.55, "taglio": True}},
    {"id": "m12", "set": {"FIAMMETTA": {"verso": -1, "a": "TIC", "sguardo": None}},
     "cam": {"chi": ["FIAMMETTA", "TIC"], "z": 1.6, "taglio": True, "dx": 120}},
    {"pausa": 0.9, "sfx": [(0.05, "clac", 1.0), (0.3, "battito", 0.9), (0.5, "pagine", 1.0)], "set": {"FIAMMETTA": {"visibile": False}},
     "cam": {"chi": ["TIC"], "z": 1.6}},
    {"pausa": 0.6},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"espr": "sorpreso", "lancette": None}, "TOMO": {"visibile": True, "espr": "neutro", "palpebre": 0.3}},
     "cam": {"punto": (2050, 1120), "z": 1.1, "taglio": True}},
    {"id": "m13", "set": {"TIC": {"espr": "spaventato", "braccia": "alza"}}, "sfx": [(0.3, "battito", 0.9)],
     "cam": {"chi": ["TIC"], "z": 2.0, "z_fine": 2.4, "taglio": True}},
    {"id": "m14", "set": {"MESTOLO": {"espr": "spaventato", "braccia": "alza"}, "TIC": {"braccia": "giu"}}, "cam": {"chi": ["MESTOLO"], "z": 1.9, "taglio": True}},
    {"pausa": 0.3, "cam": {"punto": (2100, 1400), "z": 1.6}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "m15", "set": {"TIC": {"espr": "preoccupato", "a": None}, "MESTOLO": {"braccia": "giu", "espr": "preoccupato"}},
     "sfx": [(0.2, "battito", 0.8)], "cam": {"chi": ["TIC"], "z": 2.2, "z_fine": 2.7, "taglio": True}},
    {"pausa": 1.2, "sfx": [(0.0, "colpo", 1.0)], "set": {"TOMO": {"espr": "felice", "palpebre": 0.5}},
     "cam": {"chi": ["TOMO"], "z": 2.6, "taglio": True}},
    {"pausa": 0.3},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "m16"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FONO", "Ha sentito tutto.", (90, 50, 20), True),
              ("FIAMMETTA", "Dov'è finita?", (170, 70, 30), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def posto_icona(r):
    """Una sedia vuota sotto la luce della lanterna, con un punto di domanda."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = R
    d.ellipse([c - 0.9 * R, c - 0.9 * R, c + 0.9 * R, c + 0.9 * R], fill=(255, 220, 150))
    d.rounded_rectangle([c - 0.35 * R, c - 0.6 * R, c + 0.35 * R, c + 0.1 * R], 12 * k, fill=(150, 40, 50), outline=INK[:3], width=5 * k)
    d.rounded_rectangle([c - 0.45 * R, c + 0.05 * R, c + 0.45 * R, c + 0.25 * R], 8 * k, fill=(170, 50, 60), outline=INK[:3], width=5 * k)
    for sx in (-0.35, 0.35):
        d.line([c + sx * R, c + 0.25 * R, c + sx * R, c + 0.7 * R], fill=INK[:3], width=7 * k)
    d.text((c, c - 0.25 * R), "?", font=font(E.F_TIT, int(0.5 * R)), fill=(255, 230, 160), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = posto_icona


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
    righe = ["Quando sono tornate le luci,", "i baffi di Tic erano strani..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 9!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
