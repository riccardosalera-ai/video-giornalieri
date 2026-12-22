"""Episodio 8 di "L'ultimo treno per Fondovalle": il vagone postale.

Usa il motore di pilota2.py (Episodio 1) cambiando vagone, personaggi, copione e testi.

    python serie_treno/ep8.py uscita.mp4 [--anteprima 3,10]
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

V = S.VagonePostale
TAV = V.TAVOLI
CORR = V.CORRIDOIO
BORT = V.BORTOLO


E.V = V
E.TAV = TAV
E.BORT = BORT
E.COPIONE = "copione_ep8.json"
E.DISEGNO.update({"TIMBRO": P.timbro})
E.TESTA.update({"TIMBRO": 500})
E.COLORE.update({"TIMBRO": (240, 180, 120)})
E.NOME.update({"TIMBRO": "POSTINO TIMBRO"})
E.FERMI = ()
E.TEMPO.update({"TIC": 1.06})
E.EP.update({
    "stagione": "STAGIONE 1  ·  EPISODIO 8", "hud": "S1 · EP 8", "titolo": "NOTTE 8  ·  IL VAGONE POSTALE",
    "bigl_nome": "Postino Timbro", "bigl_posto": "Vagone postale", "bigl_timbro": "OTTO!",
    "bigl_righe": ("Ottavo biglietto bucato a STELLA.", "E una lettera firmata T."),
    "numero": "8", "prossimo": "EPISODIO 9  ·  I GIOCATTOLI", "bigl_xy": (2400, 1660),
    "miss_titolo": "LEGGI IL TIMBRO", "miss_tag": "INDIZIO 9",
    "miss_righe": [("Sulla lettera di Fiammetta", INK), ("c'è un timbro postale.", INK),
                   ("Leggi bene l'ora...", INK), ("Che ora c'è scritta?", (170, 30, 40))],
    "miss_nonvista": "NON L'HAI LETTO?", "miss_commenti": "Scrivi l'ORA nei commenti",
})

INIZIALE = {
    "TIC": {"x": -120, "y": CORR, "scala": 1.1, "strato": "davanti"},
    "FIAMMETTA": {"x": -300, "y": CORR, "scala": 1.05, "strato": "davanti"},
    "TIMBRO": {"x": TAV["B"] + 100, "y": 1700, "scala": 0.95, "strato": "medio", "braccia": "giu"},
}
E.INIZIALE = INIZIALE

B_ = TAV["B"]
SAC = V.SACCHI
E.SCALETTA = [
    {"scena": "freddo", "pausa": 0.8, "sfx": [(0.2, "battito", 0.9)]},
    {"id": "q01"},
    {"pausa": 0.3},
    {"id": "q02"},
    {"pausa": 0.8, "sfx": [(0.4, "clac", 1.0), (0.4, "colpo", 0.8)]},
    {"scena": "sigla", "pausa": 8 * 0.95 + 2.6},
    {"scena": "esterno", "pausa": 1.4},
    {"id": "q03"},
    {"pausa": 0.3},
    {"id": "q04"},
    {"pausa": 0.8},
    {"scena": "ristorante", "pausa": 2.6, "ora": "23:50", "sfx": [(0.0, "porta", 0.5)],
     "set": {"TIC": {"va": B_ - 420, "espr": "neutro"}, "FIAMMETTA": {"va": B_ - 600, "espr": "sorpreso", "sguardo": (0.2, -0.8)}},
     "cam": {"punto": (B_ - 200, 950), "z": 1.0, "taglio": True}},
    {"id": "q05", "set": {"TIMBRO": {"espr": "felice", "braccia": "alza", "a": "TIC"}, "TIC": {"a": "TIMBRO"}, "FIAMMETTA": {"sguardo": None, "a": "TIMBRO"}},
     "cam": {"chi": ["TIMBRO"], "z": 1.8, "taglio": True}},
    {"pausa": 0.3, "set": {"TIMBRO": {"braccia": "giu"}}},
    {"id": "q06", "set": {"FIAMMETTA": {"espr": "felice", "braccia": "fianchi"}}, "cam": {"chi": ["FIAMMETTA", "TIMBRO"], "z": 1.4}},
    {"id": "q07", "set": {"TIMBRO": {"espr": "sospettoso", "braccia": "indica", "a": "FIAMMETTA"}}, "cam": {"chi": ["TIMBRO"], "z": 1.9, "z_fine": 2.2}},
    {"id": "q08", "set": {"FIAMMETTA": {"espr": "sorpreso", "braccia": "giu"}, "TIMBRO": {"braccia": "giu"}},
     "sfx": [(0.3, "battito", 0.7)], "cam": {"chi": ["FIAMMETTA"], "z": 2.0, "taglio": True}},
    {"scena": "lettera", "pausa": 0.8, "sfx": [(0.0, "pagine", 0.6)]},
    {"id": "q09", "sfx": [(1.6, "battito", 0.9)]},
    {"pausa": 2.2, "sfx": [(0.2, "battito", 0.9)]},
    {"scena": "ristorante", "id": "q10", "set": {"TIC": {"espr": "spaventato", "braccia": "alza", "a": "FIAMMETTA"}, "FIAMMETTA": {"espr": "sospettoso", "a": "TIC", "braccia": "giu"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.5, "taglio": True}},
    {"pausa": 0.4, "set": {"TIC": {"braccia": "giu", "espr": "preoccupato"}}},
    {"id": "q11", "set": {"TIMBRO": {"espr": "preoccupato", "braccia": "pensa", "a": "TIC"}}, "cam": {"chi": ["TIMBRO"], "z": 1.9, "z_fine": 2.3, "taglio": True}},
    {"pausa": 1.8, "ora": "23:59", "set": {"TIMBRO": {"va": SAC - 300, "braccia": "giu", "a": None}, "TIC": {"va": SAC - 750, "a": "TIMBRO"},
                                           "FIAMMETTA": {"va": SAC - 900, "a": "TIMBRO"}},
     "cam": {"punto": (SAC - 400, 1150), "z": 1.2, "taglio": True}},
    {"id": "q12", "set": {"TIC": {"espr": "preoccupato", "braccia": "indica"}, "FIAMMETTA": {"braccia": "lanterna"}},
     "cam": {"chi": ["TIC", "TIMBRO"], "z": 1.4, "taglio": True}},
    {"pausa": 2.6, "sfx": [(0.0, "tictac", 1.0)],
     "set": {"TIC": {"espr": "sorpreso", "a": None, "lancette": "mezzanotte", "braccia": "giu"}, "FIAMMETTA": {"espr": "preoccupato"}},
     "cam": {"chi": ["TIC"], "z": 2.9, "taglio": True}},
    {"scena": "galleria", "pausa": 2.4, "sfx": [(0.0, "whoosh", 1.0)]},
    {"scena": "buio", "pausa": 2.4, "sfx": [(0.1, "battito", 0.9), (0.9, "pagine", 1.0), (1.6, "battito", 0.9)],
     "set": {"TIC": {"x": 1500, "va": 1500, "espr": "spaventato", "braccia": "difesa", "verso": 1, "a": None, "lancette": None},
             "FIAMMETTA": {"x": 1700, "va": 1700, "espr": "spaventato", "braccia": "lanterna", "verso": 1, "sguardo": (0.8, -0.3)}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.25, "taglio": True, "dx": 250}, "ombra": True},
    {"id": "q13", "set": {"TIMBRO": {"espr": "spaventato", "braccia": "alza", "a": None, "sguardo": (0, 0)}},
     "cam": {"chi": ["TIMBRO"], "z": 1.9, "taglio": True}},
    {"id": "q14", "set": {"FIAMMETTA": {"x": 1900, "va": 2050, "espr": "spaventato", "braccia": "indica", "a": "TIMBRO", "sguardo": None}},
     "cam": {"chi": ["FIAMMETTA"], "z": 1.7, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.05, "clac", 1.0), (0.3, "battito", 0.9)], "set": {"TIMBRO": {"visibile": False}},
     "cam": {"chi": ["TIMBRO"], "z": 1.9}},
    {"pausa": 0.4},
    {"scena": "luce", "pausa": 1.1, "accendi": True, "ora": "00:01", "sfx": [(0.0, "ronzio", 0.5)],
     "set": {"TIC": {"x": 1800, "va": 1800, "espr": "sorpreso", "braccia": "giu", "verso": 1, "a": None},
             "FIAMMETTA": {"x": 2050, "va": 2050, "espr": "spaventato", "braccia": "giu", "a": None, "sguardo": None}},
     "cam": {"punto": (2100, 1120), "z": 1.1, "taglio": True}},
    {"id": "q15", "set": {"TIC": {"espr": "spaventato", "braccia": "alza", "va": 2150}}, "cam": {"punto": (2350, 1350), "z": 1.6}},
    {"scena": "biglietto", "pausa": 0.5, "sfx": [(0.0, "colpo", 0.6)]},
    {"pausa": 3.6, "sfx": [(0.4, "timbro", 1.0)]},
    {"scena": "luce", "id": "q16", "set": {"FIAMMETTA": {"espr": "spaventato", "braccia": "giu", "a": "TIC"}, "TIC": {"braccia": "giu", "a": "FIAMMETTA", "espr": "preoccupato"}},
     "sfx": [(0.2, "battito", 0.8)], "cam": {"chi": ["FIAMMETTA"], "z": 2.0, "taglio": True}},
    {"pausa": 1.2, "sfx": [(0.0, "colpo", 1.0)], "set": {"TIC": {"espr": "preoccupato", "a": None}},
     "cam": {"chi": ["TIC"], "z": 2.6, "z_fine": 3.0, "taglio": True}},
    {"pausa": 0.3},
    {"scena": "missione", "pausa": 0.8, "sfx": [(0.0, "clac", 0.8)]},
    {"id": "q17"},
    {"pausa": 7.0},
]


E.SIGLA[:] = [("TIC", "il controllore", (38, 54, 118), False), ("FIAMMETTA", "la clandestina", (170, 70, 30), False),
              ("TIMBRO", "Consegna segreti.", (40, 60, 110), True), ("TOMO", "Sa troppe cose.", (20, 60, 40), True),
              ("BORTOLO", "Cosa nasconde?", (50, 40, 20), True), ("PIUMA", "Non dorme mai.", (60, 30, 90), True),
              ("LENTE", "Guarda le stelle.", (30, 30, 90), True), ("MESTOLO", "Cosa bolle in pentola?", (90, 20, 30), True)]
E.NOME["BORTOLO"] = "BORTOLO"


def busta_icona(r):
    """Una busta con il timbro tondo e un punto di domanda al posto dell'ora."""
    k = 3
    R = r * k
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = R
    w, h = 0.9 * R, 0.6 * R
    d.rectangle([c - w, c - h, c + w, c + h], fill=(246, 236, 210), outline=INK[:3], width=5 * k)
    d.line([(c - w, c - h), (c, c + 0.1 * R), (c + w, c - h)], fill=INK[:3], width=5 * k)
    tx, ty = c + 0.45 * R, c - 0.12 * R
    rr = 0.34 * R
    d.ellipse([tx - rr, ty - rr, tx + rr, ty + rr], fill=(246, 236, 210), outline=(170, 40, 50), width=4 * k)
    d.text((tx, ty + 0.02 * R), "?", font=font(E.F_TIT, int(0.45 * R)), fill=(170, 30, 40), anchor="mm")
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    return stile.gomma(im, r / 120, lucido=1.4)


E.EP["miss_icona"] = busta_icona


def timbro_postale(d, c, r, fnt_a, fnt_b, col=(170, 40, 50)):
    """Il timbro tondo sulla lettera: NOTTURNO 77 e l'ora (23:60, un'ora che non esiste)."""
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=col, width=max(3, r // 16))
    d.ellipse([x - r * 0.72, y - r * 0.72, x + r * 0.72, y + r * 0.72], outline=col, width=max(2, r // 24))
    d.text((x, y - r * 0.84), "NOTTURNO 77", font=fnt_a, fill=col, anchor="mm")
    d.text((x, y + r * 0.86), "FONDOVALLE", font=fnt_a, fill=col, anchor="mm")
    d.text((x, y - r * 0.18), "ORE", font=fnt_a, fill=col, anchor="mm")
    d.text((x, y + r * 0.22), "23:60", font=fnt_b, fill=col, anchor="mm")
    for k in range(4):
        yy = y - r * 0.3 + k * r * 0.2
        d.line([x + r * 1.1, yy, x + r * 2.4, yy + 6 * math.sin(k)], fill=col, width=max(2, r // 20))


def scena_lettera(fr, t, dur):
    """La lettera per Fiammetta, in primo piano: il testo si scrive da solo, il timbro è in alto a destra."""
    f = S.grad(W, H, (20, 30, 26), (60, 86, 70)).convert("RGBA")
    g = S.glow(620, (255, 220, 150), 0.4)
    f.alpha_composite(g, (W // 2 - 620, 1000 - 620))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    z = 1 + 0.03 * t
    x0, y0, x1, y1 = 90, 560, W - 90, 1500
    cx, cy = W / 2, (y0 + y1) / 2
    def T(x, y):
        return (cx + (x - cx) * z, cy + (y - cy) * z)
    p0, p1 = T(x0, y0), T(x1, y1)
    d.rectangle([p0[0] + 18, p0[1] + 22, p1[0] + 18, p1[1] + 22], fill=(0, 0, 0, 90))
    d.rectangle([p0, p1], fill=(246, 236, 210), outline=INK[:3], width=8)
    # francobollo mancante: solo il segno
    sx, sy = T(x1 - 150, y0 + 130)
    d.rectangle([sx - 80, sy - 96, sx + 80, sy + 96], outline=(190, 170, 140), width=4)
    timbro_postale(d, T(x1 - 290, y0 + 170), int(118 * z), font(E.F_TYPE, int(22 * z)), font(E.F_TYPE, int(46 * z)))
    d.text(T(x0 + 70, y0 + 110), "Per:  Fiammetta", font=font(E.F_TYPE, int(40 * z)), fill=INK[:3], anchor="lm")
    d.text(T(x0 + 70, y0 + 170), "Vagone: nessuno", font=font(E.F_TYPE, int(34 * z)), fill=(120, 100, 80), anchor="lm")
    righe = ["Il tuo capitolo", "comincia presto."]
    n = int(max(0, t - 0.6) * 14)
    y = y0 + 430
    for rg in righe:
        d.text(T(cx, y), rg[:max(0, n)], font=font(E.F_TIT, int(78 * z)), fill=(30, 40, 120), anchor="mm")
        n -= len(rg)
        y += 120
    if t > 3.4:
        d.text(T(x1 - 160, y1 - 120), "T.", font=font(E.F_TIT, int(120 * z)), fill=(30, 40, 120), anchor="mm")
    f.alpha_composite(stile.gomma(lay, 1.0, lucido=0.5))
    d = ImageDraw.Draw(f)
    testo_ombra(d, (W // 2, 330), "UNA LETTERA", font(E.F_TIT, 100), (255, 206, 90), stroke=10)
    testo_ombra(d, (W // 2, 440), "senza francobollo", font(E.F_TYPE, 52), (255, 255, 255), stroke=6)
    f.alpha_composite(E.risorse().vig)
    if t < 0.3:
        f = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), f, t / 0.3)
    return f


E.SCENE_EXTRA["lettera"] = scena_lettera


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
    righe = ["Nell'osservatorio, sul telescopio", "c'era qualcosa di strano..."]
    n = int(max(0, t - 0.5) * 26)
    y = 540
    for rg in righe:
        d.text((W // 2, y), rg[:max(0, n)], font=font(E.F_TYPE, 52), fill=INK, anchor="mm")
        n -= len(rg)
        y += 90
    if t > dur * 0.5:
        pul = 1 + 0.05 * math.sin(t * 7)
        testo_ombra(d, (W // 2, 850), "Non l'hai trovato?", font(E.F_SUB, 60), (255, 255, 255), stroke=7)
        testo_ombra(d, (W // 2, 950), "RIGUARDA L'EPISODIO 7!", font(E.F_TIT, int(64 * pul)), (255, 90, 80), stroke=9)
    f.alpha_composite(E.risorse().vig)
    if t > dur - 0.5:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (t - (dur - 0.5)) / 0.5)
    return f


E.scena_freddo = scena_freddo

if __name__ == "__main__":
    E.main()
