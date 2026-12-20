"""Episodio 6 di "L'ultimo treno per Fondovalle": il teatrino.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep6.py uscita.mp4 [--anteprima 3,10]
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

V = S.Teatrino
TAV = V.TAVOLI
CORR = V.CORRIDOIO
BORT = V.BORTOLO


E.V = V
E.TAV = TAV
E.BORT = BORT
E.COPIONE = "copione_ep6.json"
E.FERMI = ("TOMO", "FONO")
E.TEMPO.update({"TIC": 1.06, "TOMO": 1.2})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 6", "hud": "S1 · EP 6", "titolo": "NOTTE 6  ·  IL TEATRINO",
    "bigl_nome": "Maestro Fonò", "bigl_posto": "Teatrino  ·  Prima fila", "bigl_timbro": "SEI!",
    "bigl_righe": ("Sesto biglietto bucato a STELLA.", "Ma il disco... è rimasto qui."),
    "numero": "6", "prossimo": "EPISODIO 7  ·  L'OSSERVATORIO", "bigl_xy": (TAV["A"] + 60, 1660),
    "miss_titolo": "ASCOLTA IL BUIO", "miss_tag": "INDIZIO 7",
    "miss_righe": [("Nel buio della serra", INK), ("il disco di Fonò ha registrato", INK),
                   ("un rumore. Alza il volume!", INK), ("Che rumore si sente?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI SENTITO?", "miss_commenti": "Scrivi il RUMORE nei commenti",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "FIAMMETTA": {"x": -300, "y": CORR, "scala": 1.05, "strato": "davanti"},
    "FONO": {"x": TAV["A"], "y": 1660, "scala": 0.9, "strato": "medio", "suona": True},
    "TOMO": {"x": TAV["C"], "y": E.V.SEDUTI, "scala": 0.92, "seduto": True, "braccia": "libro", "strato": "dietro", "palpebre": 0.3},
}
E.INIZIALE = INIZIALE

A_ = TAV["A"]
E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "t01"},
    {"pausa": 0.3},
    {"id": "t02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "t03"},
    {"pausa": 0.3},
    {"id": "t04"},
    {"pausa": 0.8},
    {"scena": "ristorante", "pausa": 2.6, "ora": "23:51", "sfx": [(0.0, "porta", 0.5)],
     "set": {"TIC": {"va": A_ + 520, "espr": "neutro"}, "FIAMMETTA": {"va": A_ + 330, "espr": "sorpreso", "sguardo": (0.2, -0.8)}},
     "cam": {"punto": (A_ + 300, 1100), "z": 1.08, "taglio": True}},
    {"id": "t05", "set": {"FONO": {"espr": "felice", "braccia": "alza", "a": "TIC"}, "TIC": {"a": "FONO"}, "FIAMMETTA": {"sguardo": None, "a": "FONO"}},
     "cam": {"chi": ["FONO"], "z": 1.8, "taglio": True}},
    {"pausa": 0.3, "set": {"FONO": {"braccia": "giu"}}},
    {"id": "t06", "set": {"FIAMMETTA": {"espr": "sospettoso", "braccia": "fianchi"}}, "cam": {"chi": ["FIAMMETTA", "FONO"], "z": 1.45}},
    {"id": "t07", "set": {"FONO": {"espr": "sospettoso", "braccia": "indica"}}, "cam": {"chi": ["FONO"], "z": 1.9, "z_fine": 2.3}},
    {"scena": "disco", "pausa": 4.2, "sfx": [(0.6, "battito", 0.6), (1.2, "pagine", 1.3), (2.4, "pagine", 1.3), (3.2, "battito", 0.6)]},
    {"id": "t08"},
    {"pausa": 0.5, "sfx": [(0.0, "pagine", 1.0)]},
    {"scena": "ristorante", "pausa": 0.4, "set": {"TIC": {"espr": "preoccupato", "braccia": "giu"}, "FIAMMETTA": {"braccia": "giu", "espr": "preoccupato"},
                                                   "FONO": {"braccia": "giu"}},
     "cam": {"punto": (TAV["C"] - 200, 1100), "z": 1.3, "taglio": True}},
    {"id": "t09", "set": {"TOMO": {"espr": "felice", "palpebre": 0.5, "a": "TIC"}},
     "sfx": [(0.3, "battito", 0.8)], "cam": {"chi": ["TOMO"], "z": 2.1, "z_fine": 2.6, "taglio": True}},
    {"id": "t10", "set": {"FIAMMETTA": {"espr": "sorpreso", "a": "TOMO", "va": A_ + 650}, "TIC": {"a": "TOMO"}},
     "cam": {"chi": ["FIAMMETTA"], "z": 1.9, "taglio": True}},
    {"id": "t11", "set": {"TOMO": {"espr": "sospettoso", "palpebre": 0.45, "a": "FIAMMETTA"}},
     "sfx": [(0.2, "battito", 0.9), (1.2, "battito", 0.9)], "cam": {"chi": ["TOMO"], "z": 2.4, "z_fine": 3.0, "taglio": True}},
    {"pausa": 0.5},
    {"id": "t12", "set": {"FONO": {"espr": "sospettoso", "braccia": "fianchi", "a": "TIC"}, "TIC": {"a": "FONO"}},
     "cam": {"chi": ["FONO"], "z": 1.8, "taglio": True}},
    {"pausa": 1.2, "ora": "23:59", "set": {"TIC": {"va": A_ + 420, "a": "FONO", "braccia": "giu"}, "FIAMMETTA": {"va": A_ + 270, "a": "TIC"},
                                           "FONO": {"braccia": "giu"}},
     "cam": {"punto": (A_ + 250, 1150), "z": 1.3}},
    {"id": "t13", "set": {"TIC": {"espr": "preoccupato"}, "FIAMMETTA": {"braccia": "lanterna"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.5, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}, "FIAMMETTA": {"espr": "preoccupato"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.4, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"x": 1500, "va": 1500, "espr": "spaventato", "braccia": "difesa", "verso": -1, "a": None, "lancette": None},
             "FIAMMETTA": {"x": 1700, "va": 1700, "espr": "spaventato", "braccia": "lanterna", "verso": -1, "sguardo": (-0.8, -0.3)}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.25, "taglio": True, "dx": -250}, "ombra": True},
    {"id": "t14", "set": {"FONO": {"espr": "spaventato", "braccia": "alza", "a": None, "sguardo": (0, 0)}},
     "cam": {"chi": ["FONO"], "z": 1.9, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "battito", 0.9)], "set": {"FONO": {"visibile": False}},
     "cam": {"chi": ["FONO"], "z": 1.9}},
    {"id": "t15", "set": {"FIAMMETTA": {"espr": "spaventato", "braccia": "lanterna", "a": "TIC"}, "TIC": {"espr": "spaventato", "a": "FIAMMETTA"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.75, "taglio": True}},
    {"pausa": 0.4},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"x": 1250, "va": 1250, "espr": "sorpreso", "braccia": "giu", "verso": -1, "a": None},
             "FIAMMETTA": {"x": 1450, "va": 1450, "espr": "spaventato", "braccia": "giu", "verso": -1, "a": None, "sguardo": None},
             "TOMO": {"espr": "neutro", "a": None, "palpebre": 0.2}},
     "cam": {"punto": (1100, 1120), "z": 1.1, "taglio": True}},
    {"id": "t16", "set": {"TIC": {"espr": "spaventato", "braccia": "alza", "va": A_ + 300}}, "cam": {"punto": (A_ + 150, 1350), "z": 1.7}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "t17", "set": {"FIAMMETTA": {"x": A_ + 480, "va": A_ + 480, "espr": "sospettoso", "braccia": "indica", "a": "TIC"},
                                           "TIC": {"braccia": "giu", "a": "FIAMMETTA", "espr": "preoccupato"}},
     "cam": {"chi": ["FIAMMETTA", "TIC"], "z": 1.45, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.0, "colpo", 1.0)], "set": {"FIAMMETTA": {"braccia": "giu"}, "TOMO": {"espr": "felice", "palpebre": 0.5}},
     "cam": {"chi": ["TOMO"], "z": 2.6, "taglio": True}},
    {"pausa": 0.4},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "t18"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FIAMMETTA", "la clandestina", (170, 70, 30), False),
              ("FONO", "Ha sentito tutto.", (90, 50, 20), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def _vinile(d, c, R, giro=0.0, etichetta=(200, 40, 60), testo=None, fnt=None):
    """Un disco nero con i solchi e l'etichetta colorata."""
    d.ellipse([c[0] - R, c[1] - R, c[0] + R, c[1] + R], fill=(24, 20, 28), outline=INK[:3], width=max(3, R // 30))
    for q in range(5, 18):
        rr = R * q / 19
        d.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], outline=(48, 44, 56), width=max(1, R // 120))
    # riflesso che gira
    for k in (0, math.pi):
        a = giro + k
        d.pieslice([c[0] - R * 0.93, c[1] - R * 0.93, c[0] + R * 0.93, c[1] + R * 0.93],
                   math.degrees(a) - 8, math.degrees(a) + 8, fill=(70, 66, 84))
    re = R * 0.34
    d.ellipse([c[0] - re, c[1] - re, c[0] + re, c[1] + re], fill=etichetta, outline=INK[:3], width=max(2, R // 60))
    if testo and fnt:
        d.text(c, testo, font=fnt, fill=(255, 240, 200), anchor="mm")
    d.ellipse([c[0] - R * 0.04, c[1] - R * 0.04, c[0] + R * 0.04, c[1] + R * 0.04], fill=(236, 232, 222))


def disco_icona(r):
    """Il disco di Fonò con un punto di domanda sull'etichetta."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _vinile(d, (R, R), int(R * 0.88), 0.7)
    d.text((R, R + R * 0.02), "?", font=font(E.F_TIT, int(0.42 * R)), fill=(255, 240, 200), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = disco_icona


def scena_disco(fr, t, dur):
    """Il disco di ieri notte che gira: si ascolta il buio della serra."""
    f = S.grad(W, H, (30, 8, 20), (90, 20, 40)).convert("RGBA")
    g = S.glow(560, (255, 160, 120), 0.35)
    f.alpha_composite(g, (W // 2 - 560, 1050 - 560))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    _vinile(d, (W // 2, 1050), 420, t * 3.5, (40, 110, 60), "SERRA", font(E.F_TIT, 64))
    # braccio del grammofono
    d.line([(W // 2 + 430, 560), (W // 2 + 330, 760), (W // 2 + 210, 900)], fill=(200, 170, 90), width=26)
    d.line([(W // 2 + 430, 560), (W // 2 + 330, 760), (W // 2 + 210, 900)], fill=INK[:3], width=6)
    d.ellipse([W // 2 + 395, 525, W // 2 + 465, 595], fill=(200, 170, 90), outline=INK[:3], width=6)
    d.rounded_rectangle([W // 2 + 180, 880, W // 2 + 250, 940], 12, fill=(200, 170, 90), outline=INK[:3], width=6)
    f.alpha_composite(stile.gomma(lay, 1.0, lucido=0.8))
    d = ImageDraw.Draw(f)
    testo_ombra(d, (W // 2, 300), "REGISTRAZIONE", font(E.F_TIT, 96), (255, 206, 90), stroke=10)
    testo_ombra(d, (W // 2, 410), "Notte 5  ·  la serra  ·  00:00", font(E.F_TYPE, 52), (255, 255, 255), stroke=6)
    if int(t * 2) % 2 == 0:
        d.ellipse([W // 2 - 190, 482, W // 2 - 150, 522], fill=(230, 40, 40))
    d.text((W // 2 - 130, 502), "PLAY", font=font(E.F_TYPE, 46), fill=(255, 255, 255), anchor="lm")
    # onda sonora: si agita quando si sentono le pagine
    att = sum(max(0, 1 - abs(t - p) / 0.6) for p in (1.5, 2.7, 4.8))
    y0 = 1620
    for i in range(40):
        x = 120 + i * (W - 240) / 39
        a = 20 + 160 * att * abs(math.sin(i * 1.7 + t * 13)) + 10 * math.sin(t * 5 + i)
        d.rounded_rectangle([x - 8, y0 - a / 2, x + 8, y0 + a / 2], 6, fill=(255, 206, 90))
    testo_ombra(d, (W // 2, 1800), "Alza il volume...", font(E.F_SUB, 56), (255, 255, 255), stroke=7)
    f.alpha_composite(E.risorse().vig)
    if t < 0.3:
        f = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), f, t / 0.3)
    return f


E.SCENE_EXTRA["disco"] = scena_disco


def disco_per_terra(frame, x0, y0, z, quando):
    """Dopo il buio: il biglietto di Fonò e il suo disco rimasto per terra."""
    E.biglietto_base(frame, x0, y0, z, quando)
    d = ImageDraw.Draw(frame)
    x, y = TAV["A"] - 70, 1700
    sx, sy = (x - x0) * z, (y - y0) * z
    rx, ry = 90 * z, 30 * z
    d.ellipse([sx - rx, sy - ry, sx + rx, sy + ry], fill=(24, 20, 28), outline=INK, width=max(2, int(4 * z)))
    d.ellipse([sx - rx * 0.34, sy - ry * 0.34, sx + rx * 0.34, sy + ry * 0.34], fill=(40, 110, 60))


E.biglietto_base = E.biglietto_sul_tavolo
E.biglietto_sul_tavolo = disco_per_terra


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
    righe = ["Nella serra, una foglia aveva", "macchie di un colore strano..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 5!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
