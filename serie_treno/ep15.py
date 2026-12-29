"""Episodio 15 di "L'ultimo treno per Fondovalle": il treno vuoto.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep15.py uscita.mp4 [--anteprima 3,10]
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

V = S.VagoneLetto
TAV = V.TAVOLI
CORR = V.CORRIDOIO
BORT = V.BORTOLO


E.V = V
E.TAV = TAV
E.BORT = BORT
E.COPIONE = "copione_ep15.json"
E.DISEGNO.update({"ROSMARINA": P.rosmarina})
E.TESTA.update({"ROSMARINA": 460})
E.COLORE.update({"ROSMARINA": (150, 230, 140)})
E.NOME.update({"ROSMARINA": "ROSMARINA"})
E.FERMI = ()
E.TEMPO.update({"TIC": 1.06, "PIUMA": 1.05, "MACCHINISTA": 1.05})
E.NOME.update({"MACCHINISTA": "IL MACCHINISTA"})
E.COLORE.update({"MACCHINISTA": (200, 200, 200)})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 15", "hud": "S1 · EP 15", "titolo": "NOTTE 15  ·  IL TRENO VUOTO",
    "bigl_nome": "Signora Piuma", "bigl_posto": "Vagone letto", "bigl_timbro": "QUINDICI!",
    "bigl_righe": ("Quindicesimo biglietto.", "E la voce dalla locomotiva tace."),
    "numero": "15", "prossimo": "EPISODIO 16  ·  IL TENDER", "bigl_xy": (1650, 1660),
    "miss_titolo": "GUARDA L'ASTUCCIO DI LENTE", "miss_tag": "INDIZIO 16",
    "miss_righe": [("Nell'astuccio di Lente", INK), ("c'è un posto vuoto.", INK),
                   ("Cosa manca?", INK), ("Dove l'hai già visto?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTO?", "miss_commenti": "Scrivi nei commenti COSA manca",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "PIUMA": {"x": TAV["B"], "y": V.SEDUTI, "scala": 0.92, "seduto": True, "strato": "dietro", "palpebre": 1.0},
    "LENTE": {"x": TAV["C"] + 40, "y": 1640, "scala": 0.85, "strato": "medio", "palpebre": 1.0, "braccia": "giu"},
}
E.INIZIALE = INIZIALE

FERMO = (360, 360)   # i baffi-lancetta di Tic bloccati: si ferma per un minuto
B_, C_ = TAV["B"], TAV["C"]
E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "v01"},
    {"pausa": 0.3},
    {"id": "v02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "v03", "sfx": [(0.5, "tictac", 0.6)]},
    {"pausa": 0.6},
    {"scena": "ristorante", "pausa": 2.0, "ora": "23:50", "sfx": [(0.0, "porta", 0.6)],
     "set": {"TIC": {"va": 900, "espr": "preoccupato"}},
     "cam": {"punto": (800, 1100), "z": 1.1, "taglio": True}},
    {"id": "v04", "set": {"TIC": {"espr": "sorpreso", "braccia": "indica"}}, "cam": {"chi": ["TIC"], "z": 1.9, "taglio": True}},
    {"pausa": 1.6, "set": {"TIC": {"va": B_ + 330, "braccia": "giu", "espr": "neutro"}},
     "cam": {"punto": (B_ + 400, 1150), "z": 1.0, "taglio": True}},
    {"id": "v05", "set": {"TIC": {"espr": "spaventato", "braccia": "alza", "a": "PIUMA"}}, "cam": {"chi": ["TIC", "PIUMA"], "z": 1.45, "taglio": True}},
    {"pausa": 0.3, "set": {"TIC": {"braccia": "giu"}}},
    {"id": "v06", "sfx": [(0.3, "battito", 0.7)], "cam": {"chi": ["PIUMA"], "z": 2.3, "z_fine": 2.7, "taglio": True}},
    {"pausa": 0.4},
    {"id": "v07", "set": {"TIC": {"espr": "preoccupato", "braccia": "pensa", "a": None}}, "cam": {"chi": ["TIC"], "z": 1.9, "taglio": True}},
    {"pausa": 1.2, "set": {"TIC": {"va": C_ - 280, "braccia": "giu", "a": "LENTE"}}, "cam": {"chi": ["TIC", "LENTE"], "z": 1.3, "taglio": True}},
    {"scena": "astuccio", "id": "v08", "sfx": [(0.0, "pagine", 0.7), (2.8, "battito", 0.9)]},
    {"pausa": 1.2, "sfx": [(0.2, "battito", 0.9)]},
    {"scena": "altoparlante", "pausa": 0.5, "sfx": [(0.0, "ronzio", 0.7)]},
    {"id": "v09"},
    {"pausa": 0.3},
    {"scena": "ristorante", "id": "v10", "set": {"TIC": {"espr": "felice", "braccia": "alza", "a": None}}, "cam": {"chi": ["TIC"], "z": 1.9, "taglio": True}},
    {"scena": "altoparlante", "pausa": 0.3, "sfx": [(0.0, "ronzio", 0.5)]},
    {"id": "v11"},
    {"pausa": 0.4},
    {"scena": "ristorante", "pausa": 1.0, "ora": "23:59", "set": {"TIC": {"braccia": "giu", "espr": "preoccupato"}},
     "cam": {"punto": (C_ - 300, 1150), "z": 1.2, "taglio": True}},
    {"id": "v12", "set": {"TIC": {"braccia": "pensa"}}, "cam": {"chi": ["TIC"], "z": 2.0, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.0, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"espr": "neutro", "braccia": "giu", "a": None, "lancette": FERMO}},
     "cam": {"punto": (B_ + 300, 1150), "z": 1.2, "taglio": True}, "ombra": True},
    {"id": "v13", "set": {"PIUMA": {"espr": "spaventato", "palpebre": 0.0}},
     "cam": {"chi": ["PIUMA"], "z": 2.0, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "pagine", 1.0)], "set": {"PIUMA": {"visibile": False}},
     "cam": {"chi": ["PIUMA"], "z": 2.0}},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"espr": "sorpreso", "lancette": None}},
     "cam": {"punto": (B_ + 300, 1120), "z": 1.1, "taglio": True}},
    {"pausa": 0.3, "cam": {"punto": (1650, 1380), "z": 1.6}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "v14", "set": {"TIC": {"espr": "spaventato", "a": None, "braccia": "giu"}},
     "sfx": [(0.2, "battito", 0.8)], "cam": {"chi": ["TIC"], "z": 2.0, "z_fine": 2.6, "taglio": True}},
    {"pausa": 1.2, "sfx": [(0.0, "colpo", 1.0)], "cam": {"chi": ["TIC"], "z": 2.6, "z_fine": 3.0, "taglio": True}},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "v15"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FONO", "Ha sentito tutto.", (90, 50, 20), True),
              ("ROSMARINA", "Coltiva segreti.", (40, 100, 40), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def _astuccio(t, dur):
    """L'astuccio di Lente: compasso, lente, mappa arrotolata e un posto vuoto a forma di stella."""
    f = S.grad(W, H, (16, 18, 44), (44, 40, 90)).convert("RGBA")
    g = S.glow(700, (190, 200, 255), 0.4)
    f.alpha_composite(g, (W // 2 - 700, 1050 - 700))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = 110, 640, W - 110, 1420
    d.rounded_rectangle([x0 + 14, y0 + 18, x1 + 14, y1 + 18], 40, fill=(6, 6, 16))
    d.rounded_rectangle([x0, y0, x1, y1], 40, fill=(70, 30, 90), outline=INK[:3], width=8)
    d.rounded_rectangle([x0 + 40, y0 + 40, x1 - 40, y1 - 40], 26, fill=(120, 40, 60), outline=INK[:3], width=5)
    # compasso
    cx, cy = 300, 990
    d.line([(cx, cy - 230), (cx - 90, cy + 190)], fill=(200, 200, 215), width=22)
    d.line([(cx, cy - 230), (cx + 90, cy + 190)], fill=(200, 200, 215), width=22)
    d.ellipse([cx - 32, cy - 262, cx + 32, cy - 198], fill=(214, 170, 90), outline=INK[:3], width=5)
    # lente d'ingrandimento
    lx, ly = 560, 900
    d.ellipse([lx - 110, ly - 110, lx + 110, ly + 110], fill=(190, 220, 255), outline=(214, 170, 90), width=20)
    d.line([(lx + 60, ly + 100), (lx + 100, ly + 260)], fill=(90, 50, 20), width=34)
    # mappa arrotolata
    d.rounded_rectangle([700, 760, 820, 1300], 50, fill=(246, 236, 210), outline=INK[:3], width=6)
    d.line([(700, 860), (820, 860)], fill=(170, 30, 40), width=8)
    # il posto vuoto: un incavo scuro con la sagoma di una pinza e una punta a stella
    sx, sy = 500, 1295
    d.rounded_rectangle([sx - 150, sy - 50, sx + 50, sy + 50], 30, fill=(60, 16, 30), outline=(40, 10, 20), width=5)
    pts = []
    for k in range(10):
        a = math.radians(-90 + 36 * k)
        r = 62 if k % 2 == 0 else 26
        pts.append((sx + 110 + r * math.cos(a), sy + r * math.sin(a)))
    d.polygon(pts, fill=(60, 16, 30), outline=(40, 10, 20))
    lay = stile.gomma(lay, 1.2, lucido=0.9)
    f.alpha_composite(lay)
    d = ImageDraw.Draw(f)
    testo_ombra(d, (W // 2, 380), "L'ASTUCCIO DI LENTE", font(E.F_TIT, 84), (255, 206, 90), stroke=10)
    f.alpha_composite(E.risorse().vig)
    if t < 0.3:
        f = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), f, t / 0.3)
    return f


def _altoparlante(t, dur):
    """L'altoparlante di ottone sul muro del vagone: la voce del macchinista dalla locomotiva."""
    f = S.grad(W, H, (30, 20, 20), (80, 46, 36)).convert("RGBA")
    g = S.glow(600, (255, 200, 140), 0.35)
    f.alpha_composite(g, (W // 2 - 600, 1000 - 600))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cx, cy = W // 2, 1000
    d.rounded_rectangle([cx - 40, cy - 420, cx + 40, cy - 180], 20, fill=(120, 80, 40), outline=INK[:3], width=6)
    d.polygon([(cx - 90, cy - 200), (cx + 90, cy - 200), (cx + 300, cy + 180), (cx - 300, cy + 180)], fill=(214, 170, 90), outline=INK[:3])
    d.ellipse([cx - 300, cy + 110, cx + 300, cy + 250], fill=(60, 40, 20), outline=INK[:3], width=8)
    d.ellipse([cx - 230, cy + 140, cx + 230, cy + 220], fill=(20, 12, 8))
    lay = stile.gomma(lay, 1.3, lucido=1.2)
    f.alpha_composite(lay)
    d = ImageDraw.Draw(f)
    for k in range(3):     # onde del suono che pulsano
        r = 330 + k * 90 + int(30 * math.sin(t * 8 - k))
        d.arc([cx - r, cy + 180 - r // 2, cx + r, cy + 180 + r], 30, 150, fill=(255, 230, 170), width=8)
    testo_ombra(d, (W // 2, 380), "DALLA LOCOMOTIVA...", font(E.F_TIT, 80), (255, 206, 90), stroke=10)
    f.alpha_composite(E.risorse().vig)
    if t < 0.25:
        f = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), f, t / 0.25)
    return f


E.SCENE_EXTRA["astuccio"] = lambda fr, t, dur: _astuccio(t, dur)
E.SCENE_EXTRA["altoparlante"] = lambda fr, t, dur: _altoparlante(t, dur)


def astuccio_icona(r):
    """Un incavo a forma di stella con un punto di domanda."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([int(0.25 * R), int(0.45 * R), int(1.75 * R), int(1.55 * R)], 18 * k, fill=(120, 40, 60), outline=INK[:3], width=5 * k)
    pts = []
    for n in range(10):
        a = math.radians(-90 + 36 * n)
        rr = 0.42 * R if n % 2 == 0 else 0.17 * R
        pts.append((R + rr * math.cos(a), R + rr * math.sin(a)))
    d.polygon(pts, fill=(50, 12, 24), outline=INK[:3])
    d.text((int(1.5 * R), int(0.45 * R)), "?", font=font(E.F_TIT, int(0.7 * R)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = astuccio_icona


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
    righe = ["Il segnalibro di Tomo", "aveva il bordo strappato..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 14!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
