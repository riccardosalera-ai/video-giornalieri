"""Episodio 3 di "L'ultimo treno per Fondovalle": il vagone bagagli.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep3.py uscita.mp4 [--anteprima 3,10]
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

V = S.VagoneBagagli
TAV = V.TAVOLI
CORR = V.CORRIDOIO
BORT = V.BORTOLO


E.V = V
E.TAV = TAV
E.BORT = BORT
E.COPIONE = "copione_ep3.json"
E.DISEGNO.update({"NONNA": P.nonna, "TERMOS": P.termos})
E.TESTA.update({"NONNA": 345, "TERMOS": 520})
E.COLORE.update({"NONNA": (255, 170, 196), "TERMOS": (255, 140, 140)})
E.NOME.update({"NONNA": "NONNA CIABATTA", "TERMOS": "DOTT. TERMOS"})
E.FERMI = ("BORTOLO",)
E.TEMPO.update({"TOMO": 1.2, "TIC": 1.06})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 3", "hud": "S1 · EP 3", "titolo": "NOTTE 3  ·  IL VAGONE BAGAGLI",
    "bigl_nome": "Dott. Termos", "bigl_posto": "Bagagli  ·  in piedi", "bigl_timbro": "ANCORA!",
    "bigl_righe": ("Terzo biglietto bucato a STELLA.", "E dentro Bortolo... una bombetta."),
    "numero": "TRE", "prossimo": "EPISODIO 4  ·  LA BIBLIOTECA", "bigl_xy": (1250, 1700),
    "miss_titolo": "TROVA QUESTA ETICHETTA", "miss_tag": "INDIZIO 4",
    "miss_righe": [("È attaccata a una valigia", INK), ("e ha una scritta strana:", INK),
                   ("non è un nome e non è una città.", INK), ("Cosa c'è scritto?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI VISTA?", "miss_commenti": "Scrivi nei commenti COSA c'è scritto",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "FIAMMETTA": {"x": -300, "y": CORR, "scala": 1.05, "strato": "davanti"},
    "TOMO": {"x": 2600, "y": 1690, "scala": 0.92, "braccia": "libro", "strato": "medio", "palpebre": 0.3},
    "TERMOS": {"x": 1250, "y": 1700, "scala": 0.95, "strato": "medio", "braccia": "giu"},
    "BORTOLO": {"x": BORT, "y": 1712, "scala": 0.92, "strato": "medio"},
}
E.INIZIALE = INIZIALE

E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "f01"},
    {"pausa": 0.3},
    {"id": "f02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "f03"},
    {"pausa": 0.3},
    {"id": "f04"},
    {"pausa": 0.8},
    {"scena": "ristorante", "pausa": 2.4, "ora": "23:53", "sfx": [(0.0, "porta", 0.5)],
     "set": {"TIC": {"va": 600, "espr": "neutro"}, "FIAMMETTA": {"va": 420, "espr": "sospettoso"}},
     "cam": {"punto": (700, 1150), "z": 1.1, "taglio": True}},
    {"pausa": 1.4, "set": {"TIC": {"va": 1000}, "FIAMMETTA": {"va": 820}}, "cam": {"punto": (1300, 1150), "z": 1.15}},
    {"id": "f05", "set": {"FIAMMETTA": {"espr": "sorpreso", "braccia": "indica", "a": "BORTOLO", "verso": 1}},
     "cam": {"chi": ["FIAMMETTA", "BORTOLO"], "z": 1.2}},
    {"pausa": 0.8, "set": {"TIC": {"va": 1780, "a": "BORTOLO"}, "FIAMMETTA": {"va": 1550, "braccia": "giu"}},
     "cam": {"chi": ["TIC", "BORTOLO"], "z": 1.4}},
    {"id": "f06", "set": {"TIC": {"espr": "arrabbiato", "braccia": "indica"}}, "sfx": [(1.6, "colpo", 0.5)],
     "cam": {"chi": ["TIC", "BORTOLO"], "z": 1.55}},
    {"pausa": 0.8, "set": {"TIC": {"braccia": "fianchi"}, "BORTOLO": {"apri": 6}}, "sfx": [(0.2, "clac", 0.4)]},
    {"id": "f07", "set": {"TERMOS": {"va": 1450, "espr": "spaventato", "braccia": "difesa", "a": "TIC"}, "BORTOLO": {"apri": 0}},
     "cam": {"chi": ["TERMOS"], "z": 1.7, "taglio": True}},
    {"id": "f08", "set": {"FIAMMETTA": {"espr": "sospettoso", "braccia": "fianchi", "a": "TERMOS"}, "TERMOS": {"braccia": "giu"}},
     "cam": {"chi": ["FIAMMETTA", "TERMOS"], "z": 1.5}},
    {"id": "f09", "set": {"TERMOS": {"espr": "preoccupato", "a": "FIAMMETTA"}}, "cam": {"chi": ["TERMOS"], "z": 1.9, "z_fine": 2.2}},
    {"pausa": 1.6, "ora": "23:56", "set": {"TIC": {"va": 2250, "a": None, "espr": "neutro", "braccia": "giu"}, "FIAMMETTA": {"va": 2050, "braccia": "giu"}},
     "cam": {"chi": ["TIC", "TOMO"], "z": 1.3}},
    {"id": "f10", "set": {"TOMO": {"espr": "felice", "a": "TIC"}, "TIC": {"a": "TOMO", "espr": "sorpreso"}},
     "cam": {"chi": ["TOMO"], "z": 1.7, "z_fine": 2.1}},
    {"pausa": 0.6},
    {"id": "f11", "set": {"TIC": {"espr": "sospettoso", "braccia": "fianchi"}}, "cam": {"chi": ["TIC", "TOMO"], "z": 1.45}},
    {"pausa": 0.5},
    {"id": "f12", "set": {"TOMO": {"espr": "sospettoso", "palpebre": 0.45}}, "sfx": [(0.4, "battito", 0.8), (1.6, "battito", 0.8)],
     "cam": {"chi": ["TOMO"], "z": 2.2, "z_fine": 2.8, "taglio": True}},
    {"pausa": 1.2, "ora": "23:59", "set": {"TIC": {"va": 1550, "a": None, "braccia": "giu"}, "FIAMMETTA": {"va": 1350, "a": "TIC"},
                                           "TOMO": {"va": 2200}},
     "cam": {"punto": (1650, 1150), "z": 1.2, "taglio": True}},
    {"id": "f13", "set": {"TIC": {"espr": "preoccupato", "braccia": "alza"}}, "cam": {"chi": ["TIC", "TERMOS"], "z": 1.45}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}, "FIAMMETTA": {"espr": "preoccupato"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.4, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"x": 1550, "va": 1550, "espr": "spaventato", "braccia": "difesa", "verso": -1, "a": None, "lancette": None},
             "FIAMMETTA": {"x": 1700, "va": 1700, "espr": "spaventato", "braccia": "lanterna", "verso": -1, "sguardo": (-0.8, -0.3)}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.25, "taglio": True, "dx": -250}, "ombra": True},
    {"id": "f14", "set": {"TERMOS": {"espr": "spaventato", "braccia": "alza", "a": None, "sguardo": (0, 0)}},
     "cam": {"chi": ["TERMOS"], "z": 1.9, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "battito", 0.9)], "set": {"TERMOS": {"visibile": False}},
     "cam": {"chi": ["TERMOS"], "z": 1.9}},
    {"id": "f15", "set": {"FIAMMETTA": {"espr": "spaventato", "braccia": "lanterna", "a": "TIC"}, "TIC": {"espr": "spaventato", "a": "FIAMMETTA"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.75, "taglio": True}},
    {"pausa": 0.4},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"x": 1500, "va": 1500, "espr": "sorpreso", "braccia": "giu", "verso": -1, "a": None},
             "FIAMMETTA": {"x": 1720, "va": 1720, "espr": "spaventato", "braccia": "giu", "verso": 1, "a": None, "sguardo": None},
             "TOMO": {"espr": "neutro", "a": None, "palpebre": 0.2}},
     "cam": {"punto": (1600, 1120), "z": 1.12, "taglio": True}},
    {"id": "f16", "set": {"TIC": {"espr": "spaventato", "braccia": "alza"}}, "cam": {"chi": ["TIC"], "z": 1.6}},
    {"id": "f17", "set": {"FIAMMETTA": {"espr": "sorpreso", "braccia": "indica", "a": "BORTOLO"}, "TIC": {"braccia": "giu", "a": "BORTOLO"},
                          "BORTOLO": {"apri": 70}}, "sfx": [(0.0, "clac", 0.8)],
     "cam": {"chi": ["FIAMMETTA", "BORTOLO"], "z": 1.5, "taglio": True}},
    {"id": "f18", "set": {"TIC": {"espr": "preoccupato", "va": 1850}}, "cam": {"punto": (BORT, 1450), "z": 2.0, "taglio": True}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "f19", "sfx": [(0.0, "colpo", 1.0)], "set": {"TIC": {"espr": "preoccupato", "braccia": "giu", "a": None}},
     "cam": {"chi": ["TIC"], "z": 2.4, "taglio": True}},
    {"pausa": 0.6},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "f20"},
    {"pausa": 7.0},
]


def bombetta(frame, x0, y0, z, quando):
    """Il biglietto del dottor Termos per terra e, quando Bortolo si apre, la bombetta del signor Ombrello."""
    E.biglietto_base(frame, x0, y0, z, quando)
    d = ImageDraw.Draw(frame)
    bx, by = BORT - 10, 1395
    sx, sy = (bx - x0) * z, (by - y0) * z
    d.ellipse([sx - 70 * z, sy - 10 * z, sx + 70 * z, sy + 14 * z], fill=(30, 26, 36), outline=INK[:3], width=max(1, int(5 * z)))
    d.chord([sx - 44 * z, sy - 70 * z, sx + 44 * z, sy + 30 * z], 180, 360, fill=(30, 26, 36), outline=INK[:3], width=max(1, int(5 * z)))
    d.rectangle([sx - 42 * z, sy - 16 * z, sx + 42 * z, sy - 4 * z], fill=(120, 30, 40))


E.biglietto_base = E.biglietto_sul_tavolo
E.biglietto_sul_tavolo = bombetta

E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FIAMMETTA", "la clandestina", (170, 70, 30), False),
              ("TERMOS", "Ha paura di tutto.", (130, 30, 40), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def etichetta_icona(r):
    """L'etichetta da trovare, con un punto di domanda al posto della scritta."""
    k = 3
    im = Image.new("RGBA", (2 * r * k, 2 * r * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w, h = int(1.7 * r * k), int(0.95 * r * k)
    x0, y0 = r * k - w // 2, r * k - h // 2
    pts = [(x0, y0 + h * 0.25), (x0 + h * 0.25, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0 + h * 0.25, y0 + h), (x0, y0 + h * 0.75)]
    d.polygon(pts, fill=(250, 236, 196), outline=INK[:3])
    d.line(pts + [pts[0]], fill=INK[:3], width=6 * k)
    d.ellipse([x0 + 0.12 * h, y0 + 0.4 * h, x0 + 0.32 * h, y0 + 0.6 * h], fill=(46, 24, 66), outline=INK[:3], width=3 * k)
    d.line([x0 + 0.22 * h, y0 + 0.5 * h, x0 - 0.5 * h, y0 - 0.3 * h], fill=(170, 30, 40), width=5 * k)
    d.text((x0 + w * 0.58, y0 + h / 2), "?", font=font(E.F_TIT, int(h * 0.8)), fill=(170, 30, 40), anchor="mm")
    im = im.rotate(-10, resample=Image.BICUBIC).resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = etichetta_icona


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
    righe = ["Nel vagone letto, qualcuno", "non sapeva che ore fossero..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 2!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
