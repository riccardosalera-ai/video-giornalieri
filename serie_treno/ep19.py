"""Episodio 19 di "L'ultimo treno per Fondovalle": il minuto che manca.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep19.py uscita.mp4 [--anteprima 3,10]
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

class BibliotecaLibro(S.Biblioteca):
    """La biblioteca con il libro verde appoggiato sulla poltrona vuota del signor Tomo."""

    def _davanti(self):
        img = super()._davanti()
        d = ImageDraw.Draw(img)
        x, y = self.TAVOLI["C"], 1245
        d.polygon([(x - 120, y), (x + 110, y - 20), (x + 130, y + 40), (x - 100, y + 60)], fill=(40, 110, 70, 255), outline=INK)
        d.line([(x - 120, y), (x + 110, y - 20), (x + 130, y + 40), (x - 100, y + 60), (x - 120, y)], fill=INK, width=6)
        for cx in (x - 30, x + 40):
            d.ellipse([cx - 22, y + 4, cx + 22, y + 34], outline=(240, 200, 90, 255), width=6)
        return img


V = S.Biblioteca
TAV = V.TAVOLI
CORR = V.CORRIDOIO
BORT = V.BORTOLO


E.V = V
E.TAV = TAV
E.BORT = BORT
E.COPIONE = "copione_ep19.json"
E.DISEGNO.update({"ROSMARINA": P.rosmarina})
E.TESTA.update({"ROSMARINA": 460})
E.COLORE.update({"ROSMARINA": (150, 230, 140)})
E.NOME.update({"ROSMARINA": "ROSMARINA"})
E.FERMI = ()
E.TEMPO.update({"TIC": 1.06, "TOMO": 1.15, "FIAMMETTA": 1.0})
E.FERMI = ()
E.DISEGNO.update({"MACCHINISTA": P.macchinista})
E.TESTA.update({"MACCHINISTA": 580})
E.NOME.update({"MACCHINISTA": "IL MACCHINISTA"})
E.COLORE.update({"MACCHINISTA": (200, 200, 200)})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 19", "hud": "S1 · EP 19", "titolo": "NOTTE 19  ·  IL MINUTO CHE MANCA",
    "numero": "19", "prossimo": "EPISODIO 20  ·  L'ULTIMA PAGINA (FINALE)",
    "miss_titolo": "L'AVEVI CAPITO PRIMA DI TIC?", "miss_tag": "IL COLPEVOLE",
    "miss_righe": [("Era il Professor Tomo.", INK), ("Quale indizio", INK),
                   ("te l'ha fatto capire?", INK), ("Domani: il FINALE", (170, 30, 40))],
    "miss_nonvista": "NON TE N'ERI ACCORTO?", "miss_commenti": "Scrivi nei commenti QUALE indizio",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "TOMO": {"x": TAV["C"] + 20, "y": 1700, "scala": 0.95, "strato": "medio", "braccia": "libro", "visibile": False, "palpebre": 0.3},
}
E.INIZIALE = INIZIALE

_dividi_auto = E.dividi.dividi
TAGLI_TIC = None


def _dividi_ep19(a, testi):
    tagli = _dividi_auto(a, testi)
    if TAGLI_TIC and testi and testi[0].startswith("Ieri, il libro aveva"):
        return TAGLI_TIC
    return tagli


E.dividi.dividi = _dividi_ep19

C_ = TAV["C"]
E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "z01"},
    {"pausa": 0.3},
    {"id": "z02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "z03", "sfx": [(0.5, "tictac", 0.6)]},
    {"pausa": 0.4},
    {"scena": "ristorante", "pausa": 2.0, "ora": "23:57", "sfx": [(0.0, "porta", 0.6)],
     "set": {"TIC": {"va": C_ - 400, "espr": "arrabbiato"}},
     "cam": {"punto": (C_ - 300, 1100), "z": 1.1, "taglio": True}},
    {"id": "z04", "sfx": [(0.8, "clac", 0.6), (1.8, "clac", 0.6), (2.8, "clac", 0.6)],
     "set": {"TIC": {"braccia": "pensa", "espr": "arrabbiato"}}, "cam": {"chi": ["TIC"], "z": 2.0, "taglio": True}},
    {"pausa": 0.6, "ora": "23:59", "set": {"TIC": {"braccia": "giu", "espr": "preoccupato"}}},
    {"id": "z05", "sfx": [(0.0, "tictac", 1.0)], "set": {"TIC": {"espr": "arrabbiato"}}, "cam": {"chi": ["TIC"], "z": 2.6, "z_fine": 3.0, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 1.4, "ora": "23:60", "sfx": [(0.2, "battito", 0.9)],
     "set": {"TIC": {"espr": "sorpreso", "lancette": "mezzanotte"}},
     "cam": {"chi": ["TIC"], "z": 1.8, "taglio": True}, "ombra": True},
    {"id": "z06", "set": {"TIC": {"espr": "felice"}}, "cam": {"chi": ["TIC"], "z": 2.2, "taglio": True}},
    {"scena": "lanterna", "pausa": 0.5, "sfx": [(0.0, "ronzio", 0.6)]},
    {"id": "z07"},
    {"pausa": 0.3},
    {"id": "z08"},
    {"pausa": 0.8, "sfx": [(0.0, "pagine", 1.0), (0.3, "colpo", 0.9)]},
    {"scena": "luce", "pausa": 1.2, "accendi": True, "ora": "23:60", "sfx": [(0.0, "battito", 1.0)],
     "set": {"TOMO": {"visibile": True, "espr": "sospettoso", "palpebre": 0.45, "a": "TIC"}, "TIC": {"espr": "spaventato", "a": "TOMO", "lancette": None}},
     "cam": {"chi": ["TIC", "TOMO"], "z": 1.3, "taglio": True}},
    {"id": "z09", "cam": {"chi": ["TOMO"], "z": 2.1, "z_fine": 2.5, "taglio": True}},
    {"pausa": 0.3},
    {"id": "z10", "set": {"TIC": {"espr": "arrabbiato", "braccia": "indica"}}, "cam": {"chi": ["TIC"], "z": 2.0, "taglio": True}},
    {"pausa": 0.3, "set": {"TIC": {"braccia": "giu"}}},
    {"id": "z11", "set": {"TOMO": {"espr": "felice", "palpebre": 0.5}}, "sfx": [(0.5, "battito", 0.7)],
     "cam": {"chi": ["TOMO"], "z": 2.2, "z_fine": 2.9, "taglio": True}},
    {"pausa": 0.4},
    {"id": "z12", "set": {"TOMO": {"espr": "sospettoso", "palpebre": 0.45}}, "sfx": [(0.2, "battito", 0.9), (1.4, "battito", 0.9)],
     "cam": {"chi": ["TOMO"], "z": 3.0, "taglio": True}},
    {"pausa": 1.4, "sfx": [(0.0, "whoosh", 0.9), (0.2, "porta", 0.8)],
     "set": {"TOMO": {"va": 3700, "a": None, "espr": "felice"}, "TIC": {"espr": "spaventato", "a": None}},
     "cam": {"chi": ["TIC", "TOMO"], "z": 1.1, "taglio": True}},
    {"id": "z13", "set": {"TIC": {"braccia": "indica", "espr": "spaventato"}}, "cam": {"chi": ["TIC"], "z": 2.0, "taglio": True}},
    {"pausa": 1.2, "sfx": [(0.0, "colpo", 1.0)], "set": {"TIC": {"braccia": "giu"}}, "cam": {"chi": ["TIC"], "z": 2.6, "z_fine": 3.0, "taglio": True}},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "z14"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FONO", "Ha sentito tutto.", (90, 50, 20), True),
              ("ROSMARINA", "Coltiva segreti.", (40, 100, 40), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def _fondo(t):
    f = S.grad(W, H, (26, 18, 14), (70, 44, 30)).convert("RGBA")
    g = S.glow(700, (255, 220, 160), 0.45)
    f.alpha_composite(g, (W // 2 - 700, 1050 - 700))
    return f


def _fine(f, titolo, t):
    d = ImageDraw.Draw(f)
    testo_ombra(d, (W // 2, 380), titolo, font(E.F_TIT, 90), (255, 206, 90), stroke=10)
    f.alpha_composite(E.risorse().vig)
    if t < 0.3:
        f = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), f, t / 0.3)
    return f


def _lanterna(t, dur):
    """Il libro aperto nel buio: dalla pagina di Fiammetta esce la luce della sua lanterna."""
    f = Image.new("RGBA", (W, H), (8, 6, 10, 255))
    forza = min(1.0, t / 0.8)
    g = S.glow(int(500 + 250 * forza), (255, 200, 110), 0.5 + 0.35 * forza + 0.05 * math.sin(t * 11))
    f.alpha_composite(g, (W // 2 - g.width // 2, 1080 - g.height // 2))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = 90, 760, W - 90, 1500
    cx = W // 2
    d.rounded_rectangle([x0 - 20, y0 - 20, x1 + 20, y1 + 30], 30, fill=(40, 110, 70), outline=INK[:3], width=8)
    d.polygon([(x0, y0 + 30), (cx - 6, y0), (cx - 6, y1), (x0, y1)], fill=(250, 238, 200), outline=INK[:3])
    d.polygon([(cx + 6, y0), (x1, y0 + 30), (x1, y1), (cx + 6, y1)], fill=(250, 238, 200), outline=INK[:3])
    lay = stile.gomma(lay, 1.0, lucido=0.8)
    f.alpha_composite(lay)
    im, (fx, fy) = P.fiammetta({"t": t, "espr": "felice", "braccia": "alza", "scala": 1.0, "bocca": 0.0})
    im = im.copy()
    im.putalpha(im.getchannel("A").point(lambda v: int(v * (0.5 + 0.5 * forza))))
    f.alpha_composite(im, (cx + 240 - fx, y1 - 40 - fy))
    d = ImageDraw.Draw(f)
    testo_ombra(d, (W // 2, 380), "LA LANTERNA", font(E.F_TIT, 100), (255, 206, 90), stroke=10)
    testo_ombra(d, (W // 2, 500), "ORE 23:60", font(E.F_TYPE, 56), (255, 255, 255), stroke=6)
    f.alpha_composite(E.risorse().vig)
    return f


E.SCENE_EXTRA["lanterna"] = lambda fr, t, dur: _lanterna(t, dur)


def occhiali_icona(r):
    """Un libro verde con due occhiali e un punto di domanda."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([int(0.45 * R), int(0.3 * R), int(1.55 * R), int(1.7 * R)], 12 * k, fill=(40, 110, 70), outline=INK[:3], width=5 * k)
    for cx in (int(0.78 * R), int(1.22 * R)):
        d.ellipse([cx - int(0.17 * R), int(0.9 * R), cx + int(0.17 * R), int(1.22 * R)], outline=(240, 200, 90), width=5 * k)
    d.text((R, int(0.58 * R)), "?", font=font(E.F_TIT, int(0.5 * R)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = occhiali_icona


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
    righe = ["La copertina del libro", "era verde, con gli occhiali..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 18!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
