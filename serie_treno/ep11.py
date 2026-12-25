"""Episodio 11 di "L'ultimo treno per Fondovalle": da solo.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep11.py uscita.mp4 [--anteprima 3,10]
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
E.COPIONE = "copione_ep11.json"
E.DISEGNO.update({"ROSMARINA": P.rosmarina})
E.TESTA.update({"ROSMARINA": 460})
E.COLORE.update({"ROSMARINA": (150, 230, 140)})
E.NOME.update({"ROSMARINA": "ROSMARINA"})
E.FERMI = ()
E.TEMPO.update({"TIC": 1.06, "ROSMARINA": 1.05})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 11", "hud": "S1 · EP 11", "titolo": "NOTTE 11  ·  DA SOLO",
    "numero": "11", "prossimo": "EPISODIO 12  ·  LA PAGINA STRAPPATA",
    "miss_titolo": "GUARDA LE PAGINE DEL LIBRO", "miss_tag": "INDIZIO 12",
    "miss_righe": [("Nel libro ci sono i disegni", INK), ("di tutti gli scomparsi.", INK),
                   ("Ma uno non è ancora sparito...", INK), ("Chi è?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTO?", "miss_commenti": "Scrivi nei commenti CHI è",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "ROSMARINA": {"x": -400, "y": 1700, "scala": 0.95, "strato": "medio", "braccia": "giu"},
}
E.INIZIALE = INIZIALE

FERMO = (360, 360)   # i baffi-lancetta di Tic bloccati: si ferma per un minuto
C_ = TAV["C"]
E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "d01"},
    {"pausa": 0.3},
    {"id": "d02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "d03"},
    {"pausa": 0.3},
    {"id": "d04"},
    {"pausa": 0.8},
    {"scena": "ristorante", "pausa": 2.8, "ora": "23:50", "sfx": [(0.0, "porta", 0.5)],
     "set": {"TIC": {"va": 1300, "espr": "preoccupato"}},
     "cam": {"punto": (1100, 1050), "z": 1.05, "taglio": True}},
    {"pausa": 1.2, "sfx": [(0.0, "porta", 0.6)], "set": {"ROSMARINA": {"va": 900, "espr": "felice"}, "TIC": {"a": "ROSMARINA", "espr": "sorpreso"}},
     "cam": {"punto": (1100, 1100), "z": 1.15}},
    {"id": "d05", "set": {"ROSMARINA": {"braccia": "alza", "a": "TIC"}}, "cam": {"chi": ["ROSMARINA"], "z": 1.8, "taglio": True}},
    {"pausa": 0.3, "set": {"ROSMARINA": {"braccia": "giu"}}},
    {"id": "d06", "set": {"TIC": {"espr": "felice", "braccia": "indica"}}, "cam": {"chi": ["TIC", "ROSMARINA"], "z": 1.45, "taglio": True}},
    {"pausa": 1.6, "set": {"TIC": {"va": C_ - 350, "braccia": "giu", "espr": "neutro"}, "ROSMARINA": {"va": C_ - 100}},
     "cam": {"punto": (C_ - 250, 1100), "z": 1.2, "taglio": True}},
    {"id": "d07", "set": {"ROSMARINA": {"espr": "sorpreso", "braccia": "indica", "a": "TIC"}, "TIC": {"a": "ROSMARINA"}},
     "cam": {"chi": ["ROSMARINA"], "z": 1.8, "taglio": True}},
    {"scena": "libro", "pausa": 0.8, "sfx": [(0.0, "pagine", 0.8)]},
    {"id": "d08", "sfx": [(0.6, "battito", 0.8)]},
    {"pausa": 0.3},
    {"id": "d09"},
    {"pausa": 0.3},
    {"id": "d10", "sfx": [(0.4, "battito", 0.8)]},
    {"pausa": 0.4},
    {"id": "d11"},
    {"pausa": 1.6, "sfx": [(0.3, "battito", 0.9)]},
    {"scena": "ristorante", "id": "d12", "set": {"TIC": {"espr": "preoccupato", "a": None, "braccia": "pensa"}, "ROSMARINA": {"braccia": "giu", "espr": "preoccupato"}},
     "cam": {"chi": ["TIC"], "z": 2.0, "z_fine": 2.4, "taglio": True}},
    {"pausa": 1.2, "ora": "23:59", "set": {"TIC": {"braccia": "giu", "a": "ROSMARINA"}},
     "cam": {"punto": (C_ - 250, 1150), "z": 1.3, "taglio": True}},
    {"id": "d13", "set": {"TIC": {"braccia": "indica"}, "ROSMARINA": {"a": "TIC"}}, "cam": {"chi": ["TIC", "ROSMARINA"], "z": 1.5, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.0, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"espr": "neutro", "braccia": "giu", "a": None, "lancette": FERMO}},
     "cam": {"chi": ["TIC", "ROSMARINA"], "z": 1.3, "taglio": True}, "ombra": True},
    {"id": "d14", "set": {"ROSMARINA": {"espr": "spaventato", "braccia": "alza", "a": None, "va": C_ + 40}},
     "cam": {"chi": ["ROSMARINA"], "z": 1.8, "taglio": True}},
    {"pausa": 0.6, "sfx": [(0.05, "colpo", 1.0), (0.2, "pagine", 1.0)], "set": {"ROSMARINA": {"va": C_ - 100}}},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"espr": "sorpreso", "lancette": None}, "ROSMARINA": {"espr": "preoccupato", "braccia": "giu"}},
     "cam": {"punto": (C_ - 250, 1120), "z": 1.15, "taglio": True}},
    {"scena": "libro2", "id": "d15", "sfx": [(0.3, "battito", 0.9)]},
    {"pausa": 1.2, "sfx": [(0.0, "colpo", 1.0)]},
    {"scena": "luce", "pausa": 1.2, "set": {"TIC": {"espr": "spaventato", "a": None}}, "cam": {"chi": ["TIC"], "z": 2.6, "z_fine": 3.0, "taglio": True}},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "d16"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FONO", "Ha sentito tutto.", (90, 50, 20), True),
              ("ROSMARINA", "Coltiva segreti.", (40, 100, 40), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


_SCHIZZI = {}


def schizzo(nome, alto):
    """Il disegno di un personaggio come illustrazione color seppia nelle pagine del libro."""
    chiave = (nome, alto)
    if chiave not in _SCHIZZI:
        fn = {"OMBRELLO": P.ombrello, "NONNA": P.nonna, "TERMOS": P.termos, "GOMMA": P.gomma, "FONO": P.fono,
              "BUSSOLA": P.bussola, "TIMBRO": P.timbro, "CARICA": P.carica, "TIC": P.tic}[nome]
        im, _ = fn({"t": 0.5, "espr": "neutro", "palpebre": 0.6})
        bb = im.getbbox()
        im = im.crop(bb)
        s = alto / im.height
        im = im.resize((max(1, int(im.width * s)), alto), Image.LANCZOS)
        a = im.getchannel("A")
        g = im.convert("L").point(lambda v: int(30 + v * 0.62))
        sep = Image.merge("RGB", (g.point(lambda v: min(255, v + 40)), g.point(lambda v: min(255, v + 18)), g))
        sep.putalpha(a.point(lambda v: int(v * 0.95)))
        _SCHIZZI[chiave] = sep
    return _SCHIZZI[chiave]


def _libro(t, dur, strappato):
    f = S.grad(W, H, (26, 18, 14), (70, 44, 30)).convert("RGBA")
    g = S.glow(700, (255, 220, 160), 0.45)
    f.alpha_composite(g, (W // 2 - 700, 1050 - 700))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = 40, 520, W - 40, 1620
    cx = W // 2
    d.rounded_rectangle([x0 - 20, y0 - 20, x1 + 20, y1 + 30], 30, fill=(40, 90, 70), outline=INK[:3], width=8)
    d.rectangle([x0, y0, cx - 6, y1], fill=(246, 236, 210), outline=INK[:3], width=6)
    if strappato:
        pts = [(cx + 6, y0)]
        for k in range(18):
            yy = y0 + (y1 - y0) * (k + 1) / 18
            pts.append((cx + 60 + (28 if k % 2 else 0), yy))
        pts.append((cx + 6, y1))
        d.polygon(pts, fill=(246, 236, 210), outline=INK[:3])
        d.line(pts, fill=INK[:3], width=5)
    else:
        d.rectangle([cx + 6, y0, x1, y1], fill=(246, 236, 210), outline=INK[:3], width=6)
    d.line([cx, y0, cx, y1], fill=(150, 130, 100), width=10)
    d.text(((x0 + cx) // 2, y0 + 60), "IL VIAGGIO PER FONDOVALLE", font=font(E.F_TYPE, 30), fill=(120, 90, 60), anchor="mm")
    f.alpha_composite(lay)
    # pagina sinistra: gli scomparsi, uno alla volta
    nomi = ["OMBRELLO", "NONNA", "TERMOS", "GOMMA", "FONO", "BUSSOLA", "TIMBRO", "CARICA"]
    quanti = len(nomi) if strappato else min(len(nomi), int(1 + max(0, t - 0.4) * 1.6))
    cols, rows = 2, 4
    cw, ch = (cx - x0 - 40) / cols, (y1 - y0 - 140) / rows
    for k, nome in enumerate(nomi[:quanti]):
        r, c = divmod(k, cols)
        im = schizzo(nome, int(ch * 0.86))
        px = int(x0 + 20 + c * cw + cw / 2 - im.width / 2)
        py = int(y0 + 110 + r * ch + (ch - im.height) / 2)
        f.alpha_composite(im, (px, py))
    d = ImageDraw.Draw(f)
    if not strappato:
        # pagina destra: il capitolo di Fiammetta, ancora bianco, e un piccolo disegno in fondo
        d.text(((cx + x1) // 2, y0 + 120), "Capitolo 11", font=font(E.F_TIT, 52), fill=(120, 90, 60), anchor="mm")
        d.text(((cx + x1) // 2, y0 + 190), "La lanterna", font=font(E.F_TYPE, 40), fill=(150, 120, 90), anchor="mm")
        for k in range(9):
            yy = y0 + 300 + k * 80
            d.line([cx + 60, yy, x1 - 60, yy], fill=(226, 214, 186), width=3)
        im = schizzo("TIC", 190)
        f.alpha_composite(im, (x1 - 60 - im.width, y1 - 40 - im.height))
    if strappato:
        testo_ombra(d, (W // 2, 380), "L'ULTIMA PAGINA", font(E.F_TIT, 92), (255, 206, 90), stroke=10)
        testo_ombra(d, (W // 2, 1760), "...è stata strappata.", font(E.F_SUB, 58), (255, 255, 255), stroke=7)
    else:
        testo_ombra(d, (W // 2, 380), "IL LIBRO", font(E.F_TIT, 100), (255, 206, 90), stroke=10)
    f.alpha_composite(E.risorse().vig)
    if t < 0.3:
        f = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), f, t / 0.3)
    return f


E.SCENE_EXTRA["libro"] = lambda fr, t, dur: _libro(t, dur, False)
E.SCENE_EXTRA["libro2"] = lambda fr, t, dur: _libro(t, dur, True)


def libro_icona(r):
    """Un libro aperto con un punto di domanda."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = R
    w, h = int(0.85 * R), int(1.0 * R)
    top = c - h // 2
    d.rectangle([c - w - 10 * k, top + h - 10 * k, c + w + 10 * k, top + h + 14 * k], fill=(40, 90, 70), outline=INK[:3], width=5 * k)
    d.polygon([(c - w, top + 14 * k), (c - 4 * k, top), (c - 4 * k, top + h), (c - w, top + h)], fill=(246, 236, 210), outline=INK[:3])
    d.polygon([(c + 4 * k, top), (c + w, top + 14 * k), (c + w, top + h), (c + 4 * k, top + h)], fill=(246, 236, 210), outline=INK[:3])
    d.text((c - w // 2, top + h // 2), "?", font=font(E.F_TIT, int(h * 0.55)), fill=(170, 30, 40), anchor="mm")
    d.text((c + w // 2, top + h // 2), "?", font=font(E.F_TIT, int(h * 0.55)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = libro_icona

# stanotte non sparisce nessuno: niente biglietto bucato sul pavimento
E.biglietto_sul_tavolo = lambda frame, x0, y0, z, quando: None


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
    righe = ["Quando si sono spente le luci,", "qualcuno non era al suo posto..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 10!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
