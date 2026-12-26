"""Episodio 12 di "L'ultimo treno per Fondovalle": la pagina strappata.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep12.py uscita.mp4 [--anteprima 3,10]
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
E.COPIONE = "copione_ep12.json"
E.DISEGNO.update({"ROSMARINA": P.rosmarina})
E.TESTA.update({"ROSMARINA": 460})
E.COLORE.update({"ROSMARINA": (150, 230, 140)})
E.NOME.update({"ROSMARINA": "ROSMARINA"})
E.FERMI = ()
E.TEMPO.update({"TIC": 1.06, "ROSMARINA": 1.05, "MESTOLO": 1.05})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 12", "hud": "S1 · EP 12", "titolo": "NOTTE 12  ·  LA PAGINA STRAPPATA",
    "bigl_nome": "Rosmarina", "bigl_posto": "Vagone serra", "bigl_timbro": "DODICI!",
    "bigl_righe": ("Dodicesimo biglietto bucato.", "E la pagina è ancora qui."),
    "numero": "12", "prossimo": "EPISODIO 13  ·  L'INCHIOSTRO", "bigl_xy": (2100, 1690),
    "miss_titolo": "GUARDA IL BORDO DELLA PAGINA", "miss_tag": "INDIZIO 13",
    "miss_righe": [("Sul bordo della pagina", INK), ("c'è un'impronta di dito.", INK),
                   ("Di che colore è?", INK), ("Dove l'hai già vista?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTA?", "miss_commenti": "Scrivi nei commenti DOVE l'hai vista",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "ROSMARINA": {"x": -380, "y": CORR, "scala": 0.95, "strato": "davanti", "braccia": "giu"},
    "MESTOLO": {"x": V.BANCONE - 160, "y": 1450, "scala": 0.95, "braccia": "mescola", "strato": "dietro"},
}
E.INIZIALE = INIZIALE

FERMO = (360, 360)   # i baffi-lancetta di Tic bloccati: si ferma per un minuto
C_ = TAV["C"]
M_ = V.BANCONE - 160
E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "p01"},
    {"pausa": 0.3},
    {"id": "p02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "p03"},
    {"pausa": 0.6},
    {"scena": "ristorante", "pausa": 2.2, "ora": "23:50", "sfx": [(0.0, "porta", 0.6)],
     "set": {"TIC": {"va": 1100, "espr": "preoccupato"}, "ROSMARINA": {"va": 850, "espr": "preoccupato"}},
     "cam": {"punto": (1000, 1100), "z": 1.1, "taglio": True}},
    {"id": "p04", "set": {"ROSMARINA": {"braccia": "indica", "a": "TIC", "espr": "sorpreso"}, "TIC": {"a": "ROSMARINA"}},
     "cam": {"chi": ["ROSMARINA"], "z": 1.8, "taglio": True}},
    {"pausa": 1.6, "sfx": [(0.0, "pagine", 0.7)],
     "set": {"ROSMARINA": {"braccia": "giu", "va": C_ - 330, "a": None}, "TIC": {"va": C_ - 60, "a": None}},
     "cam": {"punto": (C_ + 50, 1100), "z": 1.05, "taglio": True}},
    {"id": "p05", "sfx": [(0.0, "colpo", 0.8)], "set": {"MESTOLO": {"braccia": "alza", "espr": "arrabbiato", "a": "TIC"}, "TIC": {"a": "MESTOLO", "espr": "sorpreso"}},
     "cam": {"chi": ["MESTOLO"], "z": 1.8, "taglio": True}},
    {"pausa": 0.3, "set": {"MESTOLO": {"braccia": "mescola", "espr": "neutro"}}},
    {"id": "p06", "set": {"TIC": {"espr": "felice", "braccia": "alza"}}, "cam": {"chi": ["TIC", "MESTOLO"], "z": 1.45, "taglio": True}},
    {"scena": "pagina", "pausa": 0.8, "sfx": [(0.0, "pagine", 0.9)]},
    {"id": "p07"},
    {"pausa": 0.4, "sfx": [(0.0, "battito", 0.8)]},
    {"id": "p08", "sfx": [(0.5, "battito", 0.9)]},
    {"pausa": 0.5},
    {"scena": "ristorante", "id": "p09", "set": {"MESTOLO": {"espr": "arrabbiato", "braccia": "alza", "a": "TIC"}, "TIC": {"braccia": "giu"}},
     "cam": {"chi": ["MESTOLO"], "z": 1.8, "taglio": True}},
    {"pausa": 0.3, "set": {"MESTOLO": {"braccia": "mescola", "espr": "neutro", "a": None}}},
    {"id": "p10", "set": {"TIC": {"espr": "preoccupato", "a": None, "braccia": "pensa"}},
     "cam": {"chi": ["TIC"], "z": 2.0, "z_fine": 2.4, "taglio": True}},
    {"pausa": 1.2, "ora": "23:59", "set": {"TIC": {"braccia": "giu", "a": "ROSMARINA"}, "ROSMARINA": {"a": "TIC"}},
     "cam": {"punto": (C_ - 200, 1150), "z": 1.3, "taglio": True}},
    {"id": "p11", "set": {"ROSMARINA": {"espr": "felice", "braccia": "alza"}}, "cam": {"chi": ["ROSMARINA", "TIC"], "z": 1.5, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"ROSMARINA": {"braccia": "giu"}, "TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.0, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"espr": "neutro", "braccia": "giu", "a": None, "lancette": FERMO}},
     "cam": {"chi": ["TIC", "ROSMARINA"], "z": 1.3, "taglio": True}, "ombra": True},
    {"id": "p12", "set": {"ROSMARINA": {"espr": "spaventato", "braccia": "alza", "a": None}},
     "cam": {"chi": ["ROSMARINA"], "z": 1.8, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "battito", 0.9)], "set": {"ROSMARINA": {"visibile": False}},
     "cam": {"chi": ["ROSMARINA"], "z": 1.8}},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"espr": "sorpreso", "lancette": None}, "MESTOLO": {"espr": "spaventato"}},
     "cam": {"punto": (C_ + 150, 1120), "z": 1.1, "taglio": True}},
    {"id": "p13", "set": {"MESTOLO": {"braccia": "alza", "a": "TIC"}}, "cam": {"chi": ["MESTOLO"], "z": 1.8, "taglio": True}},
    {"pausa": 0.3, "set": {"MESTOLO": {"braccia": "mescola"}}, "cam": {"punto": (2000, 1380), "z": 1.6}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "p14", "set": {"TIC": {"espr": "spaventato", "a": None, "braccia": "giu"}},
     "sfx": [(0.2, "battito", 0.8)], "cam": {"chi": ["TIC"], "z": 2.0, "z_fine": 2.6, "taglio": True}},
    {"pausa": 1.2, "sfx": [(0.0, "colpo", 1.0)], "cam": {"chi": ["TIC"], "z": 2.6, "z_fine": 3.0, "taglio": True}},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "p15"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FONO", "Ha sentito tutto.", (90, 50, 20), True),
              ("ROSMARINA", "Non lascia solo nessuno.", (40, 100, 40), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


_SCHIZZI = {}


def schizzo(nome, alto):
    """Il disegno di un personaggio come illustrazione color seppia nelle pagine del libro."""
    chiave = (nome, alto)
    if chiave not in _SCHIZZI:
        fn = {"OMBRELLO": P.ombrello, "NONNA": P.nonna, "TERMOS": P.termos, "GOMMA": P.gomma, "FONO": P.fono,
              "BUSSOLA": P.bussola, "FIAMMETTA": P.fiammetta, "TIMBRO": P.timbro, "CARICA": P.carica, "TIC": P.tic}[nome]
        im, _ = fn({"t": 0.5, "espr": "neutro", "palpebre": 0.6, **({"braccia": "giu"} if nome == "FIAMMETTA" else {})})
        bb = im.getbbox()
        im = im.crop(bb)
        if nome == "FIAMMETTA":   # via il filo che esce dal bordo del disegno
            im = im.crop((int(im.width * 0.31), 0, im.width, im.height))
        s = alto / im.height
        im = im.resize((max(1, int(im.width * s)), alto), Image.LANCZOS)
        a = im.getchannel("A")
        g = im.convert("L").point(lambda v: int(30 + v * 0.62))
        sep = Image.merge("RGB", (g.point(lambda v: min(255, v + 40)), g.point(lambda v: min(255, v + 18)), g))
        sep.putalpha(a.point(lambda v: int(v * 0.95)))
        _SCHIZZI[chiave] = sep
    return _SCHIZZI[chiave]


def _pagina(t, dur):
    """La pagina strappata: Fiammetta disegnata con la lanterna e un'impronta blu sul bordo."""
    f = S.grad(W, H, (26, 18, 14), (70, 44, 30)).convert("RGBA")
    g = S.glow(700, (255, 220, 160), 0.45)
    f.alpha_composite(g, (W // 2 - 700, 1050 - 700))
    d = ImageDraw.Draw(f)
    x0, y0, x1, y1 = 170, 500, W - 150, 1660
    pts = [(x0, y0)]
    for k in range(22):
        yy = y0 + (y1 - y0) * (k + 1) / 22
        pts.append((x0 + (30 if k % 2 else -4), yy))
    pts += [(x1, y1), (x1, y0)]
    d.polygon([(p[0] + 14, p[1] + 16) for p in pts], fill=(10, 6, 4))
    d.polygon(pts, fill=(246, 236, 210), outline=INK[:3])
    d.line(pts[:23], fill=INK[:3], width=5)
    d.rectangle([x0 + 30, y0, x1, y1], outline=INK[:3], width=6)
    cx = (x0 + x1) // 2 + 10
    d.text((cx, y0 + 110), "Capitolo 11", font=font(E.F_TIT, 60), fill=(120, 90, 60), anchor="mm")
    d.text((cx, y0 + 190), "La lanterna", font=font(E.F_TYPE, 44), fill=(150, 120, 90), anchor="mm")
    im = schizzo("FIAMMETTA", 560)
    f.alpha_composite(im, (cx - im.width // 2, y0 + 250))
    d = ImageDraw.Draw(f)
    # l'impronta di inchiostro blu sul bordo destro
    ix, iy = x1 - 110, y0 + 820
    imp = Image.new("RGBA", (200, 240), (0, 0, 0, 0))
    di = ImageDraw.Draw(imp)
    di.ellipse([30, 20, 170, 220], fill=(40, 70, 190, 200))
    for k in range(7):
        di.arc([40 + k * 9, 30 + k * 11, 160 - k * 9, 210 - k * 11], 0, 340, fill=(230, 236, 250, 150), width=4)
    imp = imp.rotate(-18, expand=True, resample=Image.BICUBIC)
    f.alpha_composite(imp, (ix - imp.width // 2, iy - imp.height // 2))
    d = ImageDraw.Draw(f)
    testo_ombra(d, (W // 2, 380), "LA PAGINA STRAPPATA", font(E.F_TIT, 84), (255, 206, 90), stroke=10)
    f.alpha_composite(E.risorse().vig)
    if t < 0.3:
        f = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), f, t / 0.3)
    return f


E.SCENE_EXTRA["pagina"] = lambda fr, t, dur: _pagina(t, dur)


def pagina_icona(r):
    """Un foglio strappato con un'impronta e un punto di domanda."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = int(0.45 * R), int(0.25 * R), int(1.6 * R), int(1.75 * R)
    pts = [(x0, y0)] + [(x0 + (12 * k if n % 2 else 0), y0 + (y1 - y0) * (n + 1) / 8) for n in range(8)] + [(x1, y1), (x1, y0)]
    d.polygon(pts, fill=(246, 236, 210), outline=INK[:3])
    d.line(pts + [pts[0]], fill=INK[:3], width=5 * k)
    d.ellipse([x1 - int(0.42 * R), int(0.95 * R), x1 - int(0.1 * R), int(1.35 * R)], fill=(40, 70, 190))
    d.text((int(0.95 * R), int(0.95 * R)), "?", font=font(E.F_TIT, int(0.9 * R)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = pagina_icona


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
    righe = ["Nel libro c'era il disegno", "di qualcuno ancora qui..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 11!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
