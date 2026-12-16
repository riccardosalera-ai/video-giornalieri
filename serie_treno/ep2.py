"""Episodio 2 di "L'ultimo treno per Fondovalle": il vagone letto.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep2.py uscita.mp4 [--anteprima 3,10]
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
NONNA_X, PIUMA_X, TOMO_X = TAV["A"], TAV["B"], TAV["C"]

E.V = V
E.TAV = TAV
E.BORT = BORT
E.COPIONE = "copione_ep2.json"
E.DISEGNO.update({"NONNA": P.nonna, "TERMOS": P.termos})
E.TESTA.update({"NONNA": 345, "TERMOS": 520})
E.COLORE.update({"NONNA": (255, 170, 196), "TERMOS": (255, 140, 140)})
E.NOME.update({"NONNA": "NONNA CIABATTA", "TERMOS": "DOTT. TERMOS"})
E.FERMI = ("NONNA", "PIUMA", "TOMO", "BORTOLO")
E.TEMPO.update({"NONNA": 1.25, "TOMO": 1.2, "PIUMA": 1.12, "TIC": 1.06})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 2", "hud": "S1 · EP 2", "titolo": "NOTTE 2  ·  IL VAGONE LETTO",
    "bigl_nome": "Nonna Ciabatta", "bigl_posto": "Letto  ·  Cuccetta 1", "bigl_timbro": "DI NUOVO!",
    "bigl_righe": ("Un altro biglietto bucato a STELLA.", "Seconda notte, secondo passeggero."),
    "numero": "DUE", "prossimo": "EPISODIO 3  ·  IL VAGONE BAGAGLI", "bigl_xy": (NONNA_X - 150, 1196),
    "miss_titolo": "TROVA QUESTO OROLOGIO", "miss_tag": "INDIZIO 3",
    "miss_righe": [("È piccolo, sta vicino a un passeggero", INK), ("e segna un'ora DIVERSA", INK),
                   ("da tutti gli altri orologi.", INK), ("Che ora segna? Di chi è?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTO?", "miss_commenti": "Scrivi nei commenti CHE ORA segna e di chi è",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "FIAMMETTA": {"x": -300, "y": CORR, "scala": 1.05, "strato": "davanti"},
    "NONNA": {"x": NONNA_X + 40, "y": E.V.SEDUTI, "scala": 0.95, "seduto": True, "strato": "dietro", "palpebre": 0.6},
    "PIUMA": {"x": PIUMA_X, "y": E.V.SEDUTI, "scala": 0.92, "seduto": True, "braccia": "tazza", "strato": "dietro"},
    "TOMO": {"x": TOMO_X + 30, "y": E.V.SEDUTI, "scala": 0.92, "seduto": True, "braccia": "libro", "strato": "dietro", "palpebre": 0.3},
    "TERMOS": {"x": 1180, "y": 1700, "scala": 0.95, "strato": "medio", "braccia": "tazza"},
    "BORTOLO": {"x": BORT, "y": 1712, "scala": 0.92, "strato": "medio"},
}
E.INIZIALE = INIZIALE

E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "e01"},
    {"pausa": 0.3},
    {"id": "e02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "e03"},
    {"pausa": 0.3},
    {"id": "e04"},
    {"pausa": 0.8},
    {"scena": "ristorante", "pausa": 1.6, "ora": "23:54", "sfx": [(0.0, "porta", 0.5)],
     "set": {"TIC": {"va": 380, "espr": "neutro"}, "FIAMMETTA": {"va": 200, "espr": "felice"}},
     "cam": {"punto": (420, 1250), "z": 1.25, "taglio": True}},
    {"id": "e05", "set": {"NONNA": {"espr": "felice", "palpebre": 0.25, "a": "TIC"}, "TIC": {"a": "NONNA", "braccia": "punzona", "espr": "felice"}},
     "cam": {"chi": ["NONNA", "TIC"], "z": 1.5}},
    {"pausa": 0.5, "sfx": [(0.1, "clac", 0.8)], "set": {"TIC": {"braccia": "giu"}}},
    {"id": "e06", "set": {"TERMOS": {"va": 1000, "espr": "preoccupato", "a": "TIC"}, "TIC": {"va": 600, "a": "TERMOS", "espr": "neutro"},
                          "FIAMMETTA": {"va": 450}},
     "cam": {"chi": ["TERMOS"], "z": 1.6}},
    {"id": "e07", "set": {"FIAMMETTA": {"espr": "felice", "braccia": "fianchi", "a": "TERMOS"}},
     "cam": {"chi": ["FIAMMETTA", "TERMOS"], "z": 1.35}},
    {"id": "e08", "set": {"TERMOS": {"espr": "spaventato", "braccia": "difesa"}}, "cam": {"chi": ["TERMOS"], "z": 1.8}},
    {"pausa": 0.6, "ora": "23:56", "set": {"TIC": {"va": 1180, "a": None}, "FIAMMETTA": {"va": 1000, "braccia": "giu"},
                                           "TERMOS": {"va": 760, "braccia": "tazza", "espr": "preoccupato"}},
     "cam": {"chi": ["TIC"], "z": 1.35}},
    {"id": "e09", "set": {"PIUMA": {"espr": "sospettoso", "a": "TIC"}, "TIC": {"a": "PIUMA"}},
     "cam": {"chi": ["PIUMA"], "z": 1.7, "dx": 60}},
    {"id": "e10", "set": {"TIC": {"espr": "preoccupato", "braccia": "fianchi"}}, "cam": {"chi": ["TIC", "PIUMA"], "z": 1.45}},
    {"id": "e11", "set": {"PIUMA": {"espr": "sospettoso", "palpebre": 0.3}, "TIC": {"braccia": "giu"}},
     "cam": {"chi": ["PIUMA"], "z": 1.9, "z_fine": 2.3, "dx": 40}},
    {"pausa": 0.6, "ora": "23:57", "set": {"TIC": {"va": 1900, "a": None}, "FIAMMETTA": {"va": 1750}}, "cam": {"chi": ["TIC"], "z": 1.4}},
    {"id": "e12", "set": {"TOMO": {"espr": "sospettoso", "a": "TIC"}, "TIC": {"a": "TOMO", "espr": "neutro"}},
     "cam": {"chi": ["TOMO"], "z": 1.7, "z_fine": 2.2}},
    {"id": "e13", "set": {"FIAMMETTA": {"espr": "preoccupato", "a": "TOMO"}}, "cam": {"chi": ["FIAMMETTA", "TOMO"], "z": 1.45}},
    {"id": "e14", "set": {"TOMO": {"espr": "felice", "palpebre": 0.45}}, "sfx": [(0.3, "battito", 0.8), (1.4, "battito", 0.8)],
     "cam": {"chi": ["TOMO"], "z": 2.2, "z_fine": 2.7, "taglio": True}},
    {"id": "e15", "ora": "23:58", "set": {"FIAMMETTA": {"espr": "sorpreso", "braccia": "indica", "a": "BORTOLO", "verso": 1}},
     "cam": {"chi": ["FIAMMETTA", "BORTOLO"], "z": 1.25, "taglio": True}},
    {"id": "e16", "set": {"TIC": {"va": 2450, "espr": "sorpreso", "a": "BORTOLO"}, "FIAMMETTA": {"braccia": "giu"}},
     "cam": {"chi": ["TIC", "BORTOLO"], "z": 1.5}},
    {"pausa": 0.5, "ora": "23:59"},
    {"id": "e17", "set": {"PIUMA": {"espr": "preoccupato", "palpebre": 0, "sguardo": (0.2, -0.8)}},
     "cam": {"chi": ["PIUMA"], "z": 1.8, "dx": 80, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte"}, "FIAMMETTA": {"espr": "preoccupato"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.4, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"x": 1080, "va": 1080, "espr": "spaventato", "braccia": "difesa", "verso": -1, "a": None, "lancette": None},
             "FIAMMETTA": {"x": 1230, "va": 1230, "espr": "spaventato", "braccia": "lanterna", "verso": -1, "sguardo": (-0.8, -0.3)},
             "TERMOS": {"x": 1500, "va": 1500, "espr": "spaventato", "braccia": "difesa"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.25, "taglio": True, "dx": -250}, "ombra": True},
    {"id": "e18", "set": {"NONNA": {"espr": "spaventato", "braccia": "alza", "a": None, "palpebre": 0, "sguardo": (0, 0)}},
     "cam": {"chi": ["NONNA"], "z": 1.9, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "battito", 0.9)], "set": {"NONNA": {"visibile": False}, "BORTOLO": {"visibile": False}},
     "cam": {"chi": ["NONNA"], "z": 1.9}},
    {"id": "e19", "set": {"FIAMMETTA": {"espr": "spaventato", "braccia": "lanterna", "a": "TIC"}, "TIC": {"espr": "spaventato", "a": "FIAMMETTA"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.75, "taglio": True}},
    {"pausa": 0.4},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"x": 950, "va": 950, "espr": "sorpreso", "braccia": "giu", "verso": -1, "a": None},
             "FIAMMETTA": {"x": 1250, "va": 1250, "espr": "spaventato", "braccia": "giu", "verso": -1, "a": None, "sguardo": None},
             "PIUMA": {"espr": "spaventato", "braccia": "giu"}, "TOMO": {"espr": "sospettoso", "a": None, "palpebre": 0},
             "TERMOS": {"espr": "spaventato", "braccia": "difesa"}},
     "cam": {"punto": (1150, 1120), "z": 1.12, "taglio": True}},
    {"id": "e20", "set": {"TIC": {"espr": "spaventato", "braccia": "alza"}}, "cam": {"punto": (820, 1150), "z": 1.45}},
    {"id": "e21", "set": {"FIAMMETTA": {"espr": "sorpreso", "braccia": "indica", "va": 1000}, "TIC": {"braccia": "giu"}},
     "cam": {"punto": (NONNA_X - 150, 1180), "z": 2.2}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "e22", "set": {"TERMOS": {"espr": "spaventato", "braccia": "alza", "va": 1700, "a": None, "verso": 1}},
     "cam": {"chi": ["TERMOS"], "z": 1.5, "taglio": True}},
    {"pausa": 0.5, "cam": {"punto": (BORT, 1500), "z": 1.6}},
    {"scena": "finestrino", "pausa": 3.0, "sfx": [(0.6, "colpo", 1.0)]},
    {"id": "e23"},
    {"pausa": 0.6},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "e24"},
    {"pausa": 7.0},
]

# la sigla: chi c'e' in questo vagone
E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FIAMMETTA", "la clandestina", (170, 70, 30), False),
              ("PIUMA", "Non dorme mai.", (60, 30, 90), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("NONNA", "Dorme come un sasso.", (150, 60, 90), True), ("TERMOS", "Ha paura di tutto.", (130, 30, 40), True),
              ("BORTOLO", "Si sposta da solo?", (50, 40, 20), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def orologio_icona(r):
    """La sveglia da trovare, con un punto di domanda al posto delle lancette."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = R
    rr = int(R * 0.72)
    for s in (-1, 1):
        bx = c + s * int(R * 0.5)
        d.ellipse([bx - R * 0.2, c - R * 0.95, bx + R * 0.2, c - R * 0.55], fill=(230, 186, 80), outline=INK[:3], width=6 * k)
        d.line([c + s * R * 0.45, c + R * 0.6, c + s * R * 0.6, c + R * 0.9], fill=INK[:3], width=10 * k)
    d.ellipse([c - rr, c - rr + R * 0.08, c + rr, c + rr + R * 0.08], fill=(230, 186, 80), outline=INK[:3], width=6 * k)
    ri = int(rr * 0.8)
    cy = c + int(R * 0.08)
    d.ellipse([c - ri, cy - ri, c + ri, cy + ri], fill=(252, 248, 236), outline=INK[:3], width=3 * k)
    for q in range(12):
        a = math.radians(q * 30)
        d.line([c + ri * 0.82 * math.sin(a), cy - ri * 0.82 * math.cos(a), c + ri * 0.95 * math.sin(a), cy - ri * 0.95 * math.cos(a)],
               fill=INK[:3], width=3 * k)
    d.text((c, cy), "?", font=font(E.F_TIT, int(ri * 1.3)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = orologio_icona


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
    righe = ["Tra i fornelli, qualcosa", "brillava più di una stella..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 1!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
