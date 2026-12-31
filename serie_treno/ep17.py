"""Episodio 17 di "L'ultimo treno per Fondovalle": la locomotiva.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep17.py uscita.mp4 [--anteprima 3,10]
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

V = S.Locomotiva
TAV = V.TAVOLI
CORR = V.CORRIDOIO
BORT = V.BORTOLO


E.V = V
E.TAV = TAV
E.BORT = BORT
E.COPIONE = "copione_ep17.json"
E.DISEGNO.update({"ROSMARINA": P.rosmarina})
E.TESTA.update({"ROSMARINA": 460})
E.COLORE.update({"ROSMARINA": (150, 230, 140)})
E.NOME.update({"ROSMARINA": "ROSMARINA"})
E.FERMI = ()
E.TEMPO.update({"TIC": 1.06, "LENTE": 1.0})
E.DISEGNO.update({"MACCHINISTA": P.macchinista})
E.TESTA.update({"MACCHINISTA": 580})
E.NOME.update({"MACCHINISTA": "IL MACCHINISTA"})
E.COLORE.update({"MACCHINISTA": (200, 200, 200)})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 17", "hud": "S1 · EP 17", "titolo": "NOTTE 17  ·  LA LOCOMOTIVA",
    "bigl_nome": "Astronoma Lente", "bigl_posto": "Osservatorio", "bigl_timbro": "DICIASSETTE!",
    "bigl_righe": ("Diciassettesimo biglietto.", "Sul treno resta solo Tic."),
    "numero": "17", "prossimo": "EPISODIO 18  ·  LA FIRMA", "bigl_xy": (1300, 1660),
    "miss_titolo": "GUARDA IL BIGLIETTO FIRMATO", "miss_tag": "INDIZIO 18",
    "miss_righe": [("Sulla leva c'è un biglietto", INK), ("firmato con una T.", INK),
                   ("Su che foglio è scritto?", INK), ("Chi l'ha firmato?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTO?", "miss_commenti": "Scrivi nei commenti CHI è T.",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "LENTE": {"x": -420, "y": 1660, "scala": 0.85, "strato": "medio", "palpebre": 1.0, "braccia": "giu"},
}
E.INIZIALE = INIZIALE

# Il taglio automatico della voce di Tic va controllato: se serve, i tagli si fissano qui.
_dividi_auto = E.dividi.dividi
TAGLI_TIC = None


def _dividi_ep17(a, testi):
    tagli = _dividi_auto(a, testi)
    if TAGLI_TIC and testi and testi[0].startswith("Ieri, su una pagina bruciata"):
        return TAGLI_TIC + [(TAGLI_TIC[-1][1] + 0.6, tagli[-1][1])] if len(TAGLI_TIC) < len(testi) else TAGLI_TIC
    return tagli


E.dividi.dividi = _dividi_ep17

FERMO = (360, 360)   # i baffi-lancetta di Tic bloccati: si ferma per un minuto
LX, LY = V.LEVA
E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "x01"},
    {"pausa": 0.3},
    {"id": "x02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "x03"},
    {"pausa": 0.5},
    {"scena": "ristorante", "pausa": 2.2, "ora": "23:50", "sfx": [(0.0, "porta", 0.6), (0.4, "whoosh", 0.4)],
     "set": {"TIC": {"va": 1150, "espr": "preoccupato"}},
     "cam": {"punto": (1500, 1000), "z": 0.95, "taglio": True}},
    {"id": "x04", "set": {"TIC": {"espr": "spaventato", "braccia": "alza"}}, "cam": {"chi": ["TIC"], "z": 1.8, "taglio": True}},
    {"pausa": 1.6, "set": {"TIC": {"va": LX - 250, "braccia": "giu", "espr": "neutro"}}, "cam": {"punto": (LX - 200, 1100), "z": 1.2, "taglio": True}},
    {"id": "x05", "sfx": [(1.5, "colpo", 0.8)], "set": {"TIC": {"braccia": "indica", "espr": "arrabbiato"}}, "cam": {"punto": (LX - 120, 1100), "z": 1.6, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.0, "porta", 0.5)], "set": {"TIC": {"braccia": "giu", "espr": "sorpreso", "verso": -1}, "LENTE": {"va": 1150}},
     "cam": {"punto": (1300, 1100), "z": 1.1, "taglio": True}},
    {"id": "x06", "set": {"LENTE": {"sguardo": (0.3, -0.9)}}, "sfx": [(0.3, "battito", 0.6)], "cam": {"chi": ["LENTE"], "z": 1.7, "z_fine": 2.0, "taglio": True}},
    {"pausa": 0.3},
    {"id": "x07", "set": {"TIC": {"espr": "spaventato", "braccia": "alza", "a": "LENTE"}}, "cam": {"chi": ["TIC", "LENTE"], "z": 1.2, "taglio": True}},
    {"pausa": 0.6, "set": {"TIC": {"braccia": "giu", "verso": 1, "a": None}, "LENTE": {"va": 1450}}},
    {"id": "x08", "set": {"TIC": {"espr": "sospettoso", "braccia": "indica"}}, "cam": {"punto": (LX + 60, 950), "z": 1.6, "taglio": True}},
    {"scena": "firmato", "pausa": 0.6, "sfx": [(0.0, "pagine", 0.8)]},
    {"id": "x09", "sfx": [(0.6, "battito", 0.9)]},
    {"pausa": 0.4},
    {"id": "x10", "sfx": [(0.4, "battito", 0.9)]},
    {"pausa": 1.0},
    {"scena": "ristorante", "pausa": 1.0, "ora": "23:59", "set": {"TIC": {"braccia": "giu", "espr": "preoccupato", "a": "LENTE"}},
     "cam": {"chi": ["TIC", "LENTE"], "z": 1.15, "taglio": True}},
    {"id": "x11", "set": {"TIC": {"braccia": "pensa"}}, "cam": {"chi": ["TIC"], "z": 2.0, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.0, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"espr": "neutro", "braccia": "giu", "a": None, "lancette": FERMO}},
     "cam": {"chi": ["TIC", "LENTE"], "z": 1.15, "taglio": True}, "ombra": True},
    {"id": "x12", "set": {"LENTE": {"sguardo": (-0.6, -0.5)}}, "cam": {"chi": ["LENTE"], "z": 1.8, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "pagine", 1.0)], "set": {"LENTE": {"visibile": False}},
     "cam": {"chi": ["LENTE"], "z": 1.8}},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"espr": "sorpreso", "lancette": None}},
     "cam": {"punto": (1700, 1120), "z": 1.0, "taglio": True}},
    {"pausa": 0.3, "cam": {"punto": (1300, 1380), "z": 1.6}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "x13", "set": {"TIC": {"espr": "spaventato", "a": None, "braccia": "giu"}},
     "sfx": [(0.2, "battito", 0.8)], "cam": {"chi": ["TIC"], "z": 2.0, "z_fine": 2.6, "taglio": True}},
    {"pausa": 1.2, "sfx": [(0.0, "colpo", 1.0)], "cam": {"chi": ["TIC"], "z": 2.6, "z_fine": 3.0, "taglio": True}},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "x14"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FONO", "Ha sentito tutto.", (90, 50, 20), True),
              ("ROSMARINA", "Coltiva segreti.", (40, 100, 40), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def _firmato(t, dur):
    """Il biglietto appeso alla leva: un foglio del blocchetto del controllore, scritto a mano e firmato T."""
    f = S.grad(W, H, (24, 16, 14), (80, 40, 24)).convert("RGBA")
    g = S.glow(700, (255, 150, 70), 0.35 + 0.06 * math.sin(t * 8))
    f.alpha_composite(g, (W // 2 - 700, 1100 - 700))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = 150, 600, W - 150, 1480
    d.rounded_rectangle([x0 + 14, y0 + 18, x1 + 14, y1 + 18], 20, fill=(10, 6, 4))
    d.rounded_rectangle([x0, y0, x1, y1], 20, fill=(246, 240, 222), outline=INK[:3], width=7)
    d.rectangle([x0, y0, x1, y0 + 130], fill=(38, 54, 118))
    d.line([x0, y0 + 130, x1, y0 + 130], fill=INK[:3], width=6)
    for k in range(11):          # i forellini della spirale del blocchetto
        cx = x0 + 60 + k * (x1 - x0 - 120) / 10
        d.ellipse([cx - 12, y0 + 20, cx + 12, y0 + 44], fill=(246, 240, 222), outline=INK[:3], width=3)
    for k in range(6):
        yy = y0 + 250 + k * 90
        d.line([x0 + 50, yy, x1 - 50, yy], fill=(170, 190, 230), width=3)
    # il buco a stella in un angolo
    sx, sy = x1 - 90, y1 - 90
    pts = []
    for k in range(10):
        a = math.radians(-90 + 36 * k)
        r = 40 if k % 2 == 0 else 16
        pts.append((sx + r * math.cos(a), sy + r * math.sin(a)))
    d.polygon(pts, fill=(60, 30, 20))
    lay = stile.gomma(lay, 1.1, lucido=0.7)
    f.alpha_composite(lay)
    d = ImageDraw.Draw(f)
    d.text((W // 2, y0 + 66), "NOTTURNO 77  ·  BLOCCHETTO DEL CONTROLLORE", font=font(E.F_TYPE, 30), fill=(250, 232, 190), anchor="mm")
    righe = ["Il treno arriverà", "quando la storia", "sarà finita."]
    n = int(max(0, t - 0.3) * 22)
    for k, rg in enumerate(righe):
        d.text((x0 + 90, y0 + 215 + k * 90), rg[:max(0, n)], font=font(E.F_TIT, 62), fill=(30, 50, 150), anchor="lm")
        n -= len(rg)
    if n > 2:
        d.text((x1 - 260, y1 - 170), "T.", font=font(E.F_TIT, 130), fill=(30, 50, 150), anchor="mm")
    testo_ombra(d, (W // 2, 380), "IL BIGLIETTO FIRMATO", font(E.F_TIT, 80), (255, 206, 90), stroke=10)
    f.alpha_composite(E.risorse().vig)
    if t < 0.3:
        f = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), f, t / 0.3)
    return f


E.SCENE_EXTRA["firmato"] = lambda fr, t, dur: _firmato(t, dur)


def firma_icona(r):
    """Un foglietto blu e bianco con la T e un punto di domanda."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([int(0.4 * R), int(0.35 * R), int(1.6 * R), int(1.65 * R)], 10 * k, fill=(246, 240, 222), outline=INK[:3], width=5 * k)
    d.rectangle([int(0.4 * R), int(0.35 * R), int(1.6 * R), int(0.6 * R)], fill=(38, 54, 118))
    d.text((int(0.8 * R), int(1.15 * R)), "T.", font=font(E.F_TIT, int(0.7 * R)), fill=(30, 50, 150), anchor="mm")
    d.text((int(1.3 * R), int(1.15 * R)), "?", font=font(E.F_TIT, int(0.7 * R)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = firma_icona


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
    righe = ["Su una pagina bruciata", "si leggeva un titolo..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 16!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
