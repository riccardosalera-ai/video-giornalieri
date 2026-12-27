"""Episodio 13 di "L'ultimo treno per Fondovalle": l'inchiostro.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep13.py uscita.mp4 [--anteprima 3,10]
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
E.COPIONE = "copione_ep13.json"
E.DISEGNO.update({"ROSMARINA": P.rosmarina})
E.TESTA.update({"ROSMARINA": 460})
E.COLORE.update({"ROSMARINA": (150, 230, 140)})
E.NOME.update({"ROSMARINA": "ROSMARINA"})
E.FERMI = ()
E.TEMPO.update({"TIC": 1.06, "MESTOLO": 1.05})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 13", "hud": "S1 · EP 13", "titolo": "NOTTE 13  ·  L'INCHIOSTRO",
    "bigl_nome": "Chef Mestolo", "bigl_posto": "Vagone ristorante", "bigl_timbro": "TREDICI!",
    "bigl_righe": ("Tredicesimo biglietto bucato.", "E Tic adesso è solo."),
    "numero": "13", "prossimo": "EPISODIO 14  ·  L'ULTIMO PASSEGGERO", "bigl_xy": (2050, 1660),
    "miss_titolo": "GUARDA BENE LA PENNA", "miss_tag": "INDIZIO 14",
    "miss_righe": [("Sulla penna bagnata di blu", INK), ("c'è incisa una lettera.", INK),
                   ("Quale lettera è?", INK), ("Chi ha un nome così?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTA?", "miss_commenti": "Scrivi nei commenti la LETTERA",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "MESTOLO": {"x": -420, "y": CORR, "scala": 0.95, "strato": "davanti", "braccia": "giu"},
}
E.INIZIALE = INIZIALE

FERMO = (360, 360)   # i baffi-lancetta di Tic bloccati: si ferma per un minuto
OX, OY = V.OCULARE
E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "k01"},
    {"pausa": 0.3},
    {"id": "k02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "k03"},
    {"scena": "gocce", "pausa": 2.2, "sfx": [(0.3, "battito", 0.8)]},
    {"scena": "ristorante", "pausa": 1.6, "ora": "23:50", "sfx": [(0.0, "porta", 0.6)],
     "set": {"TIC": {"va": 1200, "espr": "preoccupato"}},
     "cam": {"punto": (1100, 1100), "z": 1.1, "taglio": True}},
    {"id": "k04", "set": {"MESTOLO": {"va": 850, "braccia": "alza", "espr": "arrabbiato", "a": "TIC"}, "TIC": {"a": "MESTOLO", "espr": "sorpreso"}},
     "cam": {"chi": ["MESTOLO", "TIC"], "z": 1.45, "taglio": True}},
    {"pausa": 1.8, "sfx": [(0.0, "porta", 0.5)], "set": {"MESTOLO": {"braccia": "giu", "espr": "neutro", "va": 1800, "a": None}, "TIC": {"va": 2150, "a": None, "espr": "neutro"}},
     "cam": {"punto": (1500, 1100), "z": 1.05, "taglio": True}},
    {"id": "k05", "set": {"TIC": {"braccia": "indica", "a": None}}, "cam": {"chi": ["TIC"], "z": 1.9, "taglio": True}},
    {"pausa": 0.3, "set": {"TIC": {"braccia": "giu"}}},
    {"id": "k06", "set": {"MESTOLO": {"espr": "spaventato", "a": "TIC"}}, "cam": {"chi": ["MESTOLO"], "z": 1.8, "taglio": True}},
    {"pausa": 0.4, "set": {"MESTOLO": {"espr": "neutro"}}},
    {"id": "k07", "set": {"TIC": {"braccia": "indica", "a": "MESTOLO", "espr": "sorpreso"}}, "cam": {"punto": (OX - 100, OY), "z": 1.5, "taglio": True}},
    {"scena": "penna", "pausa": 0.8, "sfx": [(0.0, "battito", 0.8)]},
    {"id": "k08"},
    {"pausa": 0.4, "sfx": [(0.0, "battito", 0.9)]},
    {"id": "k09"},
    {"pausa": 0.6},
    {"scena": "ristorante", "id": "k10", "set": {"MESTOLO": {"espr": "spaventato", "braccia": "alza", "a": "TIC"}, "TIC": {"braccia": "giu"}},
     "cam": {"chi": ["MESTOLO"], "z": 1.8, "taglio": True}},
    {"pausa": 1.2, "ora": "23:59", "set": {"MESTOLO": {"braccia": "giu"}, "TIC": {"a": "MESTOLO", "espr": "preoccupato"}},
     "cam": {"chi": ["TIC", "MESTOLO"], "z": 1.3, "taglio": True}},
    {"id": "k11", "set": {"TIC": {"braccia": "pensa"}}, "cam": {"chi": ["TIC"], "z": 2.0, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.0, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"espr": "neutro", "braccia": "giu", "a": None, "lancette": FERMO}},
     "cam": {"chi": ["TIC", "MESTOLO"], "z": 1.3, "taglio": True}, "ombra": True},
    {"id": "k12", "set": {"MESTOLO": {"espr": "spaventato", "braccia": "alza", "a": None}},
     "cam": {"chi": ["MESTOLO"], "z": 1.8, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "battito", 0.9)], "set": {"MESTOLO": {"visibile": False}},
     "cam": {"chi": ["MESTOLO"], "z": 1.8}},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"espr": "sorpreso", "lancette": None}},
     "cam": {"punto": (1950, 1120), "z": 1.1, "taglio": True}},
    {"pausa": 0.3, "cam": {"punto": (2000, 1380), "z": 1.6}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "k13", "set": {"TIC": {"espr": "spaventato", "a": None, "braccia": "giu"}},
     "sfx": [(0.2, "battito", 0.8)], "cam": {"chi": ["TIC"], "z": 2.0, "z_fine": 2.6, "taglio": True}},
    {"pausa": 1.2, "sfx": [(0.0, "colpo", 1.0)], "cam": {"chi": ["TIC"], "z": 2.6, "z_fine": 3.0, "taglio": True}},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "k14"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FONO", "Ha sentito tutto.", (90, 50, 20), True),
              ("ROSMARINA", "Coltiva segreti.", (40, 100, 40), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def _gocce(t, dur):
    """Il pavimento del corridoio con le gocce di inchiostro blu che portano verso la coda."""
    f = S.grad(W, H, (40, 22, 18), (90, 50, 34)).convert("RGBA")
    d = ImageDraw.Draw(f)
    for k in range(14):      # assi del pavimento in prospettiva
        x = W // 2 + (k - 7) * 260
        d.line([(W // 2 + (k - 7) * 40, 500), (x, H)], fill=(60, 34, 24), width=6)
    for k in range(9):
        y = 500 + int((k / 9) ** 1.6 * (H - 500))
        d.line([(0, y), (W, y)], fill=(70, 40, 28), width=3)
    quante = min(9, int(t * 5) + 1)
    for k in range(quante):
        p = k / 8
        y = int(H - 160 - p ** 0.8 * (H - 760))
        x = int(W // 2 + math.sin(k * 1.7) * 160 * (1 - p))
        r = int(70 * (1 - 0.75 * p))
        d.ellipse([x - r, y - int(r * 0.55), x + r, y + int(r * 0.55)], fill=(30, 60, 180), outline=INK[:3], width=max(2, r // 10))
        d.ellipse([x - r // 2, y - int(r * 0.35), x - r // 6, y - int(r * 0.15)], fill=(150, 180, 255))
    g = S.glow(420, (120, 160, 255), 0.25)
    f.alpha_composite(g, (W // 2 - 420, 600 - 420))
    d = ImageDraw.Draw(f)
    testo_ombra(d, (W // 2, 330), "GOCCE BLU", font(E.F_TIT, 100), (130, 170, 255), stroke=10)
    f.alpha_composite(E.risorse().vig)
    if t < 0.3:
        f = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), f, t / 0.3)
    return f


def _penna(t, dur):
    """La penna d'oca accanto al telescopio, bagnata di blu, con una T incisa sul cannello."""
    f = S.grad(W, H, (20, 24, 50), (50, 40, 80)).convert("RGBA")
    g = S.glow(700, (190, 200, 255), 0.4)
    f.alpha_composite(g, (W // 2 - 700, 1100 - 700))
    lay = Image.new("RGBA", (1400, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    # piuma
    d.polygon([(560, 200), (760, 90), (1080, 60), (1340, 110), (1180, 200), (1340, 290), (1080, 340), (760, 310)],
              fill=(244, 240, 228), outline=INK[:3])
    for k in range(10):
        x = 780 + k * 55
        d.line([(x, 200), (x + 70, 90 + k * 2)], fill=(200, 196, 186), width=4)
        d.line([(x, 200), (x + 70, 310 - k * 2)], fill=(200, 196, 186), width=4)
    d.line([(560, 200), (1250, 200)], fill=(170, 160, 140), width=8)
    # cannello con la lettera incisa
    d.rounded_rectangle([220, 140, 600, 260], 50, fill=(214, 170, 90), outline=INK[:3], width=7)
    d.text((420, 196), "T", font=font(E.F_TIT, 104), fill=(70, 40, 15), anchor="mm")
    # pennino bagnato di blu
    d.polygon([(60, 200), (230, 150), (230, 250)], fill=(170, 170, 185), outline=INK[:3])
    d.polygon([(60, 200), (150, 180), (150, 220)], fill=(30, 60, 180))
    d.line([(60, 200), (230, 200)], fill=INK[:3], width=4)
    lay = stile.gomma(lay, 1.0, lucido=1.0)
    lay = lay.rotate(12, expand=True, resample=Image.BICUBIC)
    sc = 0.74 + 0.04 * min(1, t / dur)
    lay = lay.resize((int(lay.width * sc), int(lay.height * sc)), Image.LANCZOS)
    f.alpha_composite(lay, (W // 2 - lay.width // 2, 1050 - lay.height // 2))
    d = ImageDraw.Draw(f)
    for k, (x, y, r) in enumerate([(150, 1260, 40), (250, 1300, 24), (110, 1330, 18)]):
        d.ellipse([x - r, y - int(r * 0.6), x + r, y + int(r * 0.6)], fill=(30, 60, 180), outline=INK[:3], width=4)
    testo_ombra(d, (W // 2, 380), "LA PENNA", font(E.F_TIT, 100), (255, 206, 90), stroke=10)
    f.alpha_composite(E.risorse().vig)
    if t < 0.3:
        f = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), f, t / 0.3)
    return f


E.SCENE_EXTRA["gocce"] = lambda fr, t, dur: _gocce(t, dur)
E.SCENE_EXTRA["penna"] = lambda fr, t, dur: _penna(t, dur)


def penna_icona(r):
    """Una penna d'oca con un punto di domanda."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(int(0.5 * R), int(1.5 * R)), (int(1.1 * R), int(0.5 * R)), (int(1.6 * R), int(0.35 * R)), (int(1.45 * R), int(0.9 * R))],
              fill=(244, 240, 228), outline=INK[:3])
    d.line([(int(0.5 * R), int(1.5 * R)), (int(1.55 * R), int(0.4 * R))], fill=INK[:3], width=4 * k)
    d.polygon([(int(0.35 * R), int(1.75 * R)), (int(0.45 * R), int(1.45 * R)), (int(0.6 * R), int(1.55 * R))], fill=(30, 60, 180), outline=INK[:3])
    d.text((int(0.7 * R), int(0.75 * R)), "?", font=font(E.F_TIT, int(0.8 * R)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = penna_icona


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
    righe = ["Sul bordo della pagina", "c'era un'impronta..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 12!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
