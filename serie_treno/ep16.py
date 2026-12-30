"""Episodio 16 di "L'ultimo treno per Fondovalle": il tender.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep16.py uscita.mp4 [--anteprima 3,10]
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

V = S.Tender
TAV = V.TAVOLI
CORR = V.CORRIDOIO
BORT = V.BORTOLO


E.V = V
E.TAV = TAV
E.BORT = BORT
E.COPIONE = "copione_ep16.json"
E.DISEGNO.update({"ROSMARINA": P.rosmarina})
E.TESTA.update({"ROSMARINA": 460})
E.COLORE.update({"ROSMARINA": (150, 230, 140)})
E.NOME.update({"ROSMARINA": "ROSMARINA"})
E.FERMI = ()
E.TEMPO.update({"TIC": 1.06, "MACCHINISTA": 1.08})
E.DISEGNO.update({"MACCHINISTA": P.macchinista})
E.TESTA.update({"MACCHINISTA": 580})
E.NOME.update({"MACCHINISTA": "IL MACCHINISTA"})
E.COLORE.update({"MACCHINISTA": (200, 200, 200)})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 16", "hud": "S1 · EP 16", "titolo": "NOTTE 16  ·  IL TENDER",
    "bigl_nome": "Il Macchinista", "bigl_posto": "Tender", "bigl_timbro": "SEDICI!",
    "bigl_righe": ("Sedicesimo biglietto.", "E adesso chi guida il treno?"),
    "numero": "16", "prossimo": "EPISODIO 17  ·  LA LOCOMOTIVA", "bigl_xy": (1700, 1660),
    "miss_titolo": "GUARDA LA PAGINA BRUCIATA", "miss_tag": "INDIZIO 17",
    "miss_righe": [("Nel carbone c'è una pagina", INK), ("del libro, mezza bruciata.", INK),
                   ("Si legge un capitolo.", INK), ("Quale titolo ha?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTA?", "miss_commenti": "Scrivi nei commenti il TITOLO",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "MACCHINISTA": {"x": 1950, "y": 1700, "scala": 0.95, "strato": "medio", "braccia": "giu", "verso": -1},
}
E.INIZIALE = INIZIALE

# Il taglio automatico della voce di Tic metteva insieme le prime due battute: qui le separo
# sulla pausa misurata (6,8 - 8,0 s).
_dividi_auto = E.dividi.dividi


def _dividi_ep16(a, testi):
    tagli = _dividi_auto(a, testi)
    if testi and testi[0].startswith("Ieri, nell'astuccio"):
        tagli = [(tagli[0][0], 6.8), (8.0, 14.74)] + list(tagli[2:])
    return tagli


E.dividi.dividi = _dividi_ep16

FERMO = (360, 360)   # i baffi-lancetta di Tic bloccati: si ferma per un minuto
MX = 1950
PX, PY = V.CARBONE
E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "w01"},
    {"pausa": 0.3},
    {"id": "w02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "w03"},
    {"pausa": 0.5},
    {"scena": "ristorante", "pausa": 2.2, "ora": "23:50", "sfx": [(0.0, "porta", 0.6)],
     "set": {"TIC": {"va": 1300, "espr": "preoccupato"}},
     "cam": {"punto": (1300, 1100), "z": 1.0, "taglio": True}},
    {"id": "w04", "set": {"MACCHINISTA": {"espr": "felice", "braccia": "alza", "a": "TIC"}, "TIC": {"a": "MACCHINISTA", "espr": "sorpreso"}},
     "cam": {"chi": ["MACCHINISTA"], "z": 1.7, "taglio": True}},
    {"pausa": 0.3, "set": {"MACCHINISTA": {"braccia": "giu"}}},
    {"id": "w05", "set": {"TIC": {"espr": "felice", "braccia": "indica"}}, "cam": {"chi": ["TIC", "MACCHINISTA"], "z": 1.35, "taglio": True}},
    {"pausa": 0.3, "set": {"TIC": {"braccia": "giu"}}},
    {"id": "w06", "set": {"MACCHINISTA": {"espr": "preoccupato"}}, "cam": {"chi": ["MACCHINISTA"], "z": 2.0, "z_fine": 2.4, "taglio": True}},
    {"pausa": 0.6},
    {"id": "w07", "set": {"TIC": {"espr": "sospettoso", "braccia": "indica", "a": None}}, "cam": {"punto": (PX - 200, PY - 50), "z": 1.5, "taglio": True}},
    {"pausa": 0.3, "set": {"TIC": {"braccia": "giu"}}},
    {"id": "w08", "set": {"MACCHINISTA": {"espr": "sorpreso", "braccia": "indica", "a": None, "verso": 1}}, "cam": {"chi": ["MACCHINISTA"], "z": 1.9, "taglio": True}},
    {"pausa": 0.3, "set": {"MACCHINISTA": {"braccia": "giu", "verso": -1, "a": "TIC"}}},
    {"scena": "paginabruciata", "id": "w09", "sfx": [(0.0, "pagine", 0.8), (2.4, "battito", 0.9)]},
    {"pausa": 1.0, "sfx": [(0.2, "battito", 0.9)]},
    {"scena": "ristorante", "id": "w10", "set": {"MACCHINISTA": {"espr": "spaventato", "braccia": "alza"}},
     "cam": {"chi": ["MACCHINISTA"], "z": 2.0, "taglio": True}},
    {"pausa": 1.0, "ora": "23:59", "set": {"MACCHINISTA": {"braccia": "giu", "espr": "preoccupato"}, "TIC": {"espr": "preoccupato"}},
     "cam": {"chi": ["TIC", "MACCHINISTA"], "z": 1.3, "taglio": True}},
    {"id": "w11", "set": {"TIC": {"braccia": "indica"}}, "cam": {"chi": ["TIC"], "z": 2.0, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.0, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"espr": "neutro", "braccia": "giu", "a": None, "lancette": FERMO}},
     "cam": {"chi": ["TIC", "MACCHINISTA"], "z": 1.25, "taglio": True}, "ombra": True},
    {"id": "w12", "set": {"MACCHINISTA": {"espr": "spaventato", "braccia": "alza", "a": None}},
     "cam": {"chi": ["MACCHINISTA"], "z": 1.9, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "pagine", 1.0)], "set": {"MACCHINISTA": {"visibile": False}},
     "cam": {"chi": ["MACCHINISTA"], "z": 1.9}},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5), (0.2, "whoosh", 0.6)],
     "set": {"TIC": {"espr": "sorpreso", "lancette": None}},
     "cam": {"punto": (1600, 1120), "z": 1.05, "taglio": True}},
    {"pausa": 0.3, "cam": {"punto": (1700, 1380), "z": 1.6}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "w13", "set": {"TIC": {"espr": "spaventato", "a": None, "braccia": "giu"}},
     "sfx": [(0.2, "battito", 0.8)], "cam": {"chi": ["TIC"], "z": 2.0, "z_fine": 2.6, "taglio": True}},
    {"pausa": 1.2, "sfx": [(0.0, "colpo", 1.0)], "cam": {"chi": ["TIC"], "z": 2.6, "z_fine": 3.0, "taglio": True}},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "w14"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FONO", "Ha sentito tutto.", (90, 50, 20), True),
              ("ROSMARINA", "Coltiva segreti.", (40, 100, 40), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def _paginabruciata(t, dur):
    """Una pagina del libro mezza bruciata: si legge ancora il titolo del capitolo di stanotte."""
    f = S.grad(W, H, (20, 14, 12), (70, 34, 20)).convert("RGBA")
    g = S.glow(700, (255, 140, 60), 0.4 + 0.08 * math.sin(t * 9))
    f.alpha_composite(g, (W // 2 - 700, 1150 - 700))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = 170, 560, W - 170, 1500
    import random as _r
    rng = _r.Random(7)
    bordo = [(x0, y0), (x1, y0 + 20)]
    for k in range(12):          # bordo inferiore e destro bruciati, frastagliati
        bordo.append((x1 - k * (x1 - x0) / 12 + rng.randint(-20, 20), y1 - 60 + rng.randint(-70, 40)))
    bordo.append((x0 + 10, y1 - 200))
    d.polygon(bordo, fill=(60, 26, 14))
    inner = [(x + (12 if x < W // 2 else -12), y - 18) for x, y in bordo]
    d.polygon(inner, fill=(240, 226, 196), outline=INK[:3])
    d.text((W // 2, y0 + 120), "Capitolo 16", font=font(E.F_TIT, 76), fill=(110, 80, 50), anchor="mm")
    d.text((W // 2, y0 + 220), "Il tender", font=font(E.F_TYPE, 64), fill=(140, 100, 70), anchor="mm")
    for k in range(5):
        yy = y0 + 330 + k * 75
        d.line([x0 + 90, yy, x1 - 90 - k * 40, yy], fill=(200, 186, 160), width=4)
    for k in range(6):          # macchie di bruciato
        cx, cy = rng.randint(x0 + 60, x1 - 60), rng.randint(y0 + 380, y1 - 200)
        r = rng.randint(20, 50)
        d.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=(120, 70, 40, 150))
    lay = stile.gomma(lay, 1.1, lucido=0.7)
    f.alpha_composite(lay)
    d = ImageDraw.Draw(f)
    testo_ombra(d, (W // 2, 380), "LA PAGINA BRUCIATA", font(E.F_TIT, 84), (255, 206, 90), stroke=10)
    f.alpha_composite(E.risorse().vig)
    if t < 0.3:
        f = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), f, t / 0.3)
    return f


E.SCENE_EXTRA["paginabruciata"] = lambda fr, t, dur: _paginabruciata(t, dur)


def fiamma_icona(r):
    """Una pagina con l'angolo bruciato e un punto di domanda."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(int(0.45 * R), int(0.3 * R)), (int(1.55 * R), int(0.3 * R)), (int(1.55 * R), int(1.2 * R)), (int(1.3 * R), int(1.45 * R)),
           (int(1.15 * R), int(1.3 * R)), (int(0.95 * R), int(1.7 * R)), (int(0.45 * R), int(1.7 * R))]
    d.polygon(pts, fill=(240, 226, 196), outline=INK[:3])
    d.line(pts + [pts[0]], fill=INK[:3], width=5 * k)
    d.line(pts[2:6], fill=(90, 40, 20), width=9 * k)
    d.text((R, int(0.95 * R)), "?", font=font(E.F_TIT, int(0.8 * R)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = fiamma_icona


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
    righe = ["Nell'astuccio di Lente", "c'era un posto vuoto..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 15!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
