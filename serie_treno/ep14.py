"""Episodio 14 di "L'ultimo treno per Fondovalle": l'ultimo passeggero.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep14.py uscita.mp4 [--anteprima 3,10]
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
E.COPIONE = "copione_ep14.json"
E.DISEGNO.update({"ROSMARINA": P.rosmarina})
E.TESTA.update({"ROSMARINA": 460})
E.COLORE.update({"ROSMARINA": (150, 230, 140)})
E.NOME.update({"ROSMARINA": "ROSMARINA"})
E.FERMI = ()
E.TEMPO.update({"TIC": 1.06, "TOMO": 1.2})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 14", "hud": "S1 · EP 14", "titolo": "NOTTE 14  ·  L'ULTIMO PASSEGGERO",
    "bigl_nome": "Signor Tomo", "bigl_posto": "Biblioteca", "bigl_timbro": "QUATTORDICI!",
    "bigl_righe": ("Quattordicesimo biglietto.", "Sul treno è rimasto solo Tic."),
    "numero": "14", "prossimo": "EPISODIO 15  ·  IL TRENO VUOTO", "bigl_xy": (2250, 1660),
    "miss_titolo": "GUARDA IL SEGNALIBRO DI TOMO", "miss_tag": "INDIZIO 15",
    "miss_righe": [("Il segnalibro di Tomo", INK), ("ha il bordo strappato.", INK),
                   ("Da dove viene", INK), ("quel pezzo di carta?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTO?", "miss_commenti": "Scrivi nei commenti DA DOVE viene",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "TOMO": {"x": TAV["C"], "y": V.SEDUTI, "scala": 0.92, "seduto": True, "braccia": "libro", "strato": "dietro", "palpebre": 0.3},
}
E.INIZIALE = INIZIALE

# La registrazione di Tic ha molte pause lunghe dentro le battute e il taglio automatico
# sbagliava. Qui i tagli sono fissati a mano sulle pause misurate.
_dividi_auto = E.dividi.dividi


def _dividi_ep14(a, testi):
    tagli = _dividi_auto(a, testi)
    if testi and testi[0].startswith("Ieri, sulla penna"):
        tagli = [(0.0, 7.9), (8.68, 15.66), (16.5, 22.72), (23.84, 28.2), (29.92, 34.66),
                 (35.5, 36.92), (37.62, 42.64), (43.44, 50.06), (50.94, tagli[-1][1])]
    return tagli


E.dividi.dividi = _dividi_ep14

FERMO = (360, 360)   # i baffi-lancetta di Tic bloccati: si ferma per un minuto
C_ = TAV["C"]
E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "u01"},
    {"pausa": 0.3},
    {"id": "u02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "u03", "sfx": [(0.5, "tictac", 0.6)]},
    {"pausa": 0.6},
    {"scena": "ristorante", "pausa": 2.0, "ora": "23:50", "sfx": [(0.0, "porta", 0.6)],
     "set": {"TIC": {"va": 1300, "espr": "preoccupato"}},
     "cam": {"punto": (1200, 1100), "z": 1.1, "taglio": True}},
    {"id": "u04", "set": {"TIC": {"espr": "sorpreso", "braccia": "indica"}}, "cam": {"chi": ["TIC"], "z": 1.9, "taglio": True}},
    {"pausa": 1.6, "set": {"TIC": {"va": C_ - 330, "braccia": "giu", "espr": "neutro"}},
     "cam": {"punto": (C_ - 150, 1100), "z": 1.15, "taglio": True}},
    {"id": "u05", "set": {"TOMO": {"espr": "felice", "palpebre": 0.5, "a": "TIC"}, "TIC": {"a": "TOMO", "espr": "sorpreso"}},
     "cam": {"chi": ["TOMO"], "z": 2.1, "z_fine": 2.4, "taglio": True}},
    {"pausa": 0.3},
    {"id": "u06", "set": {"TIC": {"espr": "sospettoso", "braccia": "indica"}}, "cam": {"chi": ["TIC"], "z": 1.9, "taglio": True}},
    {"pausa": 0.3, "set": {"TIC": {"braccia": "giu"}}},
    {"id": "u07", "set": {"TOMO": {"espr": "neutro", "palpebre": 0.3}}, "cam": {"chi": ["TOMO"], "z": 2.2, "z_fine": 2.6, "taglio": True}},
    {"pausa": 0.3},
    {"id": "u08", "set": {"TIC": {"espr": "neutro", "braccia": "pensa"}}, "cam": {"chi": ["TIC", "TOMO"], "z": 1.4, "taglio": True}},
    {"pausa": 0.3, "set": {"TIC": {"braccia": "giu"}}},
    {"id": "u09", "set": {"TOMO": {"espr": "felice", "palpebre": 0.5}}, "sfx": [(0.4, "pagine", 0.7)],
     "cam": {"chi": ["TOMO"], "z": 2.1, "taglio": True}},
    {"scena": "segnalibro", "pausa": 0.8, "sfx": [(0.0, "battito", 0.9)]},
    {"id": "u10", "sfx": [(0.8, "battito", 0.9)]},
    {"pausa": 1.0},
    {"scena": "ristorante", "id": "u11", "ora": "23:59", "set": {"TOMO": {"espr": "sospettoso", "palpebre": 0.45, "a": "TIC"}},
     "sfx": [(0.2, "battito", 0.9)], "cam": {"chi": ["TOMO"], "z": 2.4, "z_fine": 3.0, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}, "TOMO": {"espr": "neutro", "palpebre": 0.3, "a": None}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.0, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"espr": "neutro", "braccia": "giu", "a": None, "lancette": FERMO}},
     "cam": {"chi": ["TIC", "TOMO"], "z": 1.3, "taglio": True}, "ombra": True},
    {"id": "u12", "set": {"TOMO": {"espr": "spaventato", "palpebre": 0.0}},
     "cam": {"chi": ["TOMO"], "z": 2.0, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "pagine", 1.0)], "set": {"TOMO": {"visibile": False}},
     "cam": {"chi": ["TOMO"], "z": 2.0}},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"espr": "sorpreso", "lancette": None}},
     "cam": {"punto": (C_ - 150, 1120), "z": 1.1, "taglio": True}},
    {"pausa": 0.3, "cam": {"punto": (2150, 1380), "z": 1.6}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "u13", "set": {"TIC": {"espr": "spaventato", "a": None, "braccia": "giu"}},
     "sfx": [(0.2, "battito", 0.8)], "cam": {"chi": ["TIC"], "z": 2.0, "z_fine": 2.6, "taglio": True}},
    {"pausa": 1.2, "sfx": [(0.0, "colpo", 1.0)], "cam": {"chi": ["TIC"], "z": 2.6, "z_fine": 3.0, "taglio": True}},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "u14"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FONO", "Ha sentito tutto.", (90, 50, 20), True),
              ("ROSMARINA", "Coltiva segreti.", (40, 100, 40), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def _segnalibro(t, dur):
    """Il libro di Tomo, chiuso, con un segnalibro dal bordo strappato e una macchiolina blu."""
    f = S.grad(W, H, (26, 18, 14), (70, 44, 30)).convert("RGBA")
    g = S.glow(700, (255, 220, 160), 0.45)
    f.alpha_composite(g, (W // 2 - 700, 1050 - 700))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    bx0, by0, bx1, by1 = 170, 760, 910, 1560
    # segnalibro: una striscia di carta color avorio con il bordo superiore strappato
    sx0, sx1 = 450, 760
    top = 520 - int(40 * min(1, t / 1.0))
    pts = [(sx0, by0 + 40)]
    for k in range(9):
        pts.append((sx0 + (sx1 - sx0) * k / 8, top + (22 if k % 2 else 0)))
    pts.append((sx1, by0 + 40))
    d.polygon(pts, fill=(246, 236, 210), outline=INK[:3])
    d.line(pts, fill=INK[:3], width=5)
    d.line([(sx0 + 20, top + 110), (sx1 - 20, top + 110)], fill=(200, 186, 160), width=3)
    d.line([(sx0 + 20, top + 160), (sx1 - 30, top + 160)], fill=(200, 186, 160), width=3)
    d.ellipse([sx1 - 110, top + 50, sx1 - 30, top + 150], fill=(40, 70, 190, 200))
    # il libro chiuso
    d.rounded_rectangle([bx0 + 16, by0 + 20, bx1 + 16, by1 + 20], 26, fill=(10, 6, 4))
    d.rounded_rectangle([bx0, by0, bx1, by1], 26, fill=(40, 90, 70), outline=INK[:3], width=8)
    d.rectangle([bx0 + 40, by0, bx0 + 90, by1], fill=(30, 70, 54))
    d.rounded_rectangle([bx0 + 170, by0 + 160, bx1 - 70, by0 + 360], 16, fill=(214, 170, 90), outline=INK[:3], width=5)
    lay = stile.gomma(lay, 1.2, lucido=0.9)
    f.alpha_composite(lay)
    d = ImageDraw.Draw(f)
    d.text(((bx0 + 170 + bx1 - 70) // 2, by0 + 260), "STORIE DI TRENI", font=font(E.F_TIT, 54), fill=(80, 50, 20), anchor="mm")
    testo_ombra(d, (W // 2, 380), "IL SEGNALIBRO", font(E.F_TIT, 96), (255, 206, 90), stroke=10)
    f.alpha_composite(E.risorse().vig)
    if t < 0.3:
        f = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), f, t / 0.3)
    return f


E.SCENE_EXTRA["segnalibro"] = lambda fr, t, dur: _segnalibro(t, dur)


def segnalibro_icona(r):
    """Un segnalibro strappato con un punto di domanda."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, x1, y1 = int(0.65 * R), int(1.35 * R), int(1.8 * R)
    pts = [(x0, y1)] + [(x0 + (x1 - x0) * n / 6, int(0.3 * R) + (12 * k if n % 2 else 0)) for n in range(7)] + [(x1, y1)]
    d.polygon(pts, fill=(246, 236, 210), outline=INK[:3])
    d.line(pts + [pts[0]], fill=INK[:3], width=5 * k)
    d.text((R, int(1.05 * R)), "?", font=font(E.F_TIT, int(0.8 * R)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = segnalibro_icona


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
    righe = ["Sulla penna bagnata di blu", "c'era incisa una lettera..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 13!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
