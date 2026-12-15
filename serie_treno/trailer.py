"""Trailer della serie (circa 35 secondi), per la prima pubblicazione.

    python serie_treno/trailer.py uscita.mp4 [--anteprima 3,10]

Usa lo stesso motore della pilota (pilota2.py) con una sua scaletta.
"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw

import pilota2 as E
from pilota2 import W, H, SR, F_TIT, F_TYPE, F_SUB, INK, TAV, V, font, testo_ombra, DISEGNO, risorse
import suono as A
import scenografie as S

E.COPIONE = "copione_trailer.json"
E.TITOLO_ESTERNO = False
E.GANCIO_ESTERNO = False

E.SCALETTA = [
    {"scena": "testo", "pausa": 2.6, "testo": ["Il Notturno 77", "non si ferma mai."], "sfx": [(0.2, "battito", 1.0), (1.2, "battito", 1.0)]},
    {"scena": "esterno", "id": "r01", "sfx": [(0.0, "braam", 0.8)]},
    {"scena": "ristorante", "id": "r02",
     "set": {"TIC": {"x": 300, "va": 1100, "espr": "neutro", "braccia": "giu"}, "FIAMMETTA": {"visibile": False}},
     "cam": {"punto": (520, 1150), "z": 1.15, "taglio": True}},
    {"scena": "nero", "pausa": 0.9, "sfx": [(0.0, "braam", 1.2)]},
    {"scena": "buio", "id": "r03",
     "set": {"TIC": {"x": 1700, "va": 1700, "espr": "spaventato", "braccia": "difesa", "verso": 1},
             "FIAMMETTA": {"visibile": True, "x": 1880, "va": 1880, "espr": "spaventato", "braccia": "lanterna", "verso": -1}},
     "cam": {"chi": ["FIAMMETTA"], "z": 2.2, "taglio": True}},
    {"pausa": 0.5, "sfx": [(0.0, "clac", 1.0)]},
    {"scena": "testo", "pausa": 2.4, "testo": ["Dodici passeggeri.", "Ogni notte, uno di meno."], "sfx": [(0.0, "riser", 0.6)]},
    {"scena": "ristorante", "id": "r04", "set": {"OMBRELLO": {"espr": "preoccupato", "sguardo": (0.6, 0.2)}, "TIC": {"x": 1100, "va": 1100}, "FIAMMETTA": {"visibile": False}},
     "cam": {"chi": ["OMBRELLO"], "z": 2.1, "taglio": True}},
    {"id": "r05", "set": {"LENTE": {"espr": "preoccupato", "braccia": "pensa", "sguardo": (0.3, -0.9)}},
     "cam": {"chi": ["LENTE"], "z": 2.2, "taglio": True}},
    {"scena": "testo", "pausa": 2.2, "testo": ["Tutti hanno un segreto."], "sfx": [(0.0, "battito", 1.0), (0.8, "battito", 1.0)]},
    {"scena": "sospetti", "pausa": 3.6, "sfx": [(0.0, "riser", 0.8)]},
    {"scena": "buio", "id": "r06", "set": {"FIAMMETTA": {"visibile": True, "x": 1880, "va": 1880, "a": "TIC", "espr": "spaventato", "braccia": "lanterna"}, "TIC": {"x": 1700, "va": 1700, "a": "FIAMMETTA", "espr": "spaventato", "braccia": "difesa"}},
     "cam": {"chi": ["TIC", "FIAMMETTA"], "z": 1.75, "taglio": True}},
    {"scena": "biglietto", "pausa": 1.3, "sfx": [(0.0, "braam", 1.0), (0.9, "timbro", 1.0)]},
    {"scena": "testo", "pausa": 2.6, "testo": ["20 notti. 20 indizi.", "Un solo colpevole."], "sfx": [(0.0, "braam", 0.9)]},
    {"scena": "lampi", "id": "r07", "sfx": [(0.0, "riser", 1.0)] + [(0.15 + q * 0.42 * 0.9 ** q, "battito", 0.9) for q in range(9)]},
    {"scena": "nero", "pausa": 1.3},
    {"scena": "testo", "pausa": 2.4, "testo": ["Riuscirai a scoprire", "chi è?"]},
    {"scena": "primissimo", "id": "r08", "set": {"TIC": {"espr": "preoccupato", "a": None, "braccia": "giu"}, "FIAMMETTA": {"visibile": False}},
     "cam": {"chi": ["TIC"], "z": 3.2, "taglio": True}},
    {"pausa": 0.5},
    {"scena": "logo", "pausa": 4.2, "sfx": [(0.0, "braam", 1.3), (1.0, "clac", 1.0)]},
    {"scena": "nero", "pausa": 0.5},
    {"scena": "dopo", "id": "r09", "set": {"TIC": {"espr": "felice", "braccia": "punzona", "a": None}}, "cam": {"chi": ["TIC"], "z": 1.6, "taglio": True}},
    {"pausa": 0.8, "sfx": [(0.1, "clac", 1.0)]},
]

FRASI = [("MESTOLO", "CHEF MESTOLO", "Cosa bolle in pentola?"), ("PIUMA", "SIG.RA PIUMA", "Non dorme mai."),
         ("TOMO", "PROF. TOMO", "Sa troppe cose."), ("FONO", "MAESTRO FONÒ", "Sente tutto."),
         ("LENTE", "ASTRONOMA LENTE", "Guarda le stelle."), ("BORTOLO", "BORTOLO", "Nessuno l'ha mai visto aperto.")]
_C = {}


def carta_sospetto(i):
    if i in _C:
        return _C[i]
    chi, nome, frase = FRASI[i]
    cols = [(90, 20, 30), (60, 30, 90), (20, 60, 40), (80, 50, 20), (30, 30, 90), (50, 40, 20)]
    col = cols[i]
    bg = S.grad(W, H, tuple(int(c * 0.3) for c in col), col).convert("RGBA")
    bg.alpha_composite(S.glow(700, (255, 230, 180), 0.35), (W // 2 - 700, 800 - 700))
    im, (fx, fy) = DISEGNO[chi]({"t": 0.3, "espr": "sospettoso", "scala": 1.5 if chi != "BORTOLO" else 2.0, "apri": 22,
                                 "braccia": {"MESTOLO": "mescola", "PIUMA": "tazza", "TOMO": "libro"}.get(chi, "giu"),
                                 "senza_formina": True})
    bg.alpha_composite(im, (W // 2 - fx, 1400 - fy))
    d = ImageDraw.Draw(bg)
    testo_ombra(d, (W // 2, 380), "SOSPETTATO", font(F_TYPE, 66), (255, 206, 90), stroke=7)
    testo_ombra(d, (W // 2, 1540), nome, font(F_TIT, 100), (250, 232, 190), stroke=10)
    testo_ombra(d, (W // 2, 1660), frase, font(F_TYPE, 56), (255, 255, 255), stroke=6)
    _C[i] = bg
    return bg


def scena_sospetti(t, dur):
    tc = dur / len(FRASI)
    i = min(len(FRASI) - 1, int(t / tc))
    k = (t - i * tc) / tc
    im = carta_sospetto(i)
    z = 1.0 + 0.07 * k
    cw, ch = W / z, H / z
    f = im.transform((W, H), Image.EXTENT, ((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2), Image.BILINEAR)
    if k < 0.12:
        f = Image.blend(Image.new("RGBA", (W, H), (255, 255, 255, 255)), f, k / 0.12)
    return f


def scena_colpevole(t, dur):
    f = S.grad(W, H, (10, 8, 26), (46, 24, 66)).convert("RGBA")
    f.alpha_composite(E.lineup(), (0, 800))
    d = ImageDraw.Draw(f)
    testo_ombra(d, (W // 2, 520), "CHI È IL", font(F_TIT, 120), (250, 232, 190), stroke=10)
    testo_ombra(d, (W // 2, 660), "COLPEVOLE?", font(F_TIT, 140), (255, 206, 90), stroke=10)
    f.alpha_composite(risorse().vig)
    return f


def scena_logo(t, dur):
    f = E.logo(t > 0.9).copy()
    d = ImageDraw.Draw(f)
    if t > 1.2:
        testo_ombra(d, (W // 2, 1460), "STAGIONE 1", font(F_TIT, 84), (255, 255, 255), stroke=8)
        testo_ombra(d, (W // 2, 1570), "OGNI GIORNO ALLE 13", font(F_TYPE, 66), (255, 206, 90), stroke=7)
    f.alpha_composite(risorse().vig)
    return f


def scena_testo(it, t, dur):
    f = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(f)
    righe = it["testo"]
    for k, rg in enumerate(righe):
        a = min(1, max(0, (t - 0.25 - k * 0.6) / 0.5)) * min(1, (dur - t) / 0.3)
        c = int(240 * a)
        d.text((W // 2, H // 2 - 60 + k * 120), rg, font=font(F_TIT, 92), fill=(c, int(c * 0.92), int(c * 0.8)), anchor="mm")
    return f


def scena_lampi(fr, t, dur, items):
    """Tagli sempre piu' veloci tra i momenti della puntata."""
    pool = ["sosp0", "fin", "sosp2", "bigl", "sosp4", "buio", "sosp1", "fin", "sosp3", "sosp5"]
    acc, k, d0 = 0.0, 0, 0.55
    while acc + d0 < t and k < 60:
        acc += d0
        d0 = max(0.12, d0 * 0.85)
        k += 1
    nome = pool[k % len(pool)]
    if nome.startswith("sosp"):
        f = carta_sospetto(int(nome[4])).copy()
    elif nome == "bigl":
        f = E.scena_biglietto(0.4, 1.0, 9)
    elif nome == "fin":
        f = E.finestrino(fr, 2.5, 3.0)
    else:
        f = E.vagone(fr, fr["t"], buio=0.85, luce_f=1.0)
    if t - acc < 0.05:
        f = Image.blend(f, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.6)
    return f


_orig = E.fotogramma


def fotogramma(fr, items):
    it = items[fr["idx"]]
    sc = it["scena"]
    if sc == "testo":
        j = fr["idx"]
        return letterbox(scena_testo(it, fr["t"] - it["start"], it["end"] - it["start"]), fr["t"]).convert("RGB")
    if sc == "nero":
        return letterbox(Image.new("RGBA", (W, H), (0, 0, 0, 255)), fr["t"]).convert("RGB")
    if sc in ("lampi", "primissimo", "dopo"):
        ts = fr["t"] - it["start"]
        if sc == "lampi":
            f = scena_lampi(fr, ts, it["end"] - it["start"], items)
        elif sc == "primissimo":
            f = E.vagone(fr, fr["t"], buio=0.62, luce_f=1.3)
        else:
            f = E.vagone(fr, fr["t"])
        if it.get("id"):
            if sc == "lampi":
                sub = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                E.sottotitoli(sub, it, fr["t"])
                f = letterbox(f, fr["t"])
                f.alpha_composite(sub.crop((0, 1380, W, 1640)), (0, H - BANDA - 30))
                return f.convert("RGB")
            else:
                E.sottotitoli(f, it, fr["t"])
        return letterbox(f, fr["t"]).convert("RGB")
    if sc in ("sospetti", "colpevole", "logo"):
        j = fr["idx"]
        while j > 0 and items[j - 1]["scena"] == sc:
            j -= 1
        k = fr["idx"]
        while k + 1 < len(items) and items[k + 1]["scena"] == sc:
            k += 1
        ts, dur = fr["t"] - items[j]["start"], items[k]["end"] - items[j]["start"]
        f = {"sospetti": scena_sospetti, "colpevole": scena_colpevole, "logo": scena_logo}[sc](ts, dur)
        if it.get("id"):
            E.sottotitoli(f, it, fr["t"])
        return letterbox(f, fr["t"]).convert("RGB")
    if sc == "buio" and fr["pose"].get("FIAMMETTA"):
        pass
    return letterbox(_orig(fr, items).convert("RGBA"), fr["t"]).convert("RGB")


BANDA = 210


def letterbox(f, t):
    """Look da film: colori piu' cupi e freddi, grana e bande nere."""
    a = np.asarray(f.convert("RGB"), np.float32)
    g = a.mean(axis=2, keepdims=True)
    a = g + (a - g) * 0.8
    a = (a / 255) ** 1.12 * 255
    a[..., 2] *= 1.05
    a[..., 0] *= 0.96
    rng = np.random.default_rng(int(t * 30))
    a += rng.normal(0, 6, a.shape[:2])[..., None]
    a[:BANDA] = 0
    a[-BANDA:] = 0
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def braam():
    t = np.arange(int(3.2 * SR)) / SR
    s = np.zeros(len(t))
    for f0, g in ((55, 1.0), (82.4, 0.7), (110, 0.5), (65.4, 0.6)):
        ph = 2 * np.pi * f0 * t
        s += g * (2 * ((ph / (2 * np.pi)) % 1) - 1)
    s = A._lp(s, 700)
    env = np.minimum(1, t / 0.12) * np.exp(-np.maximum(0, t - 0.4) * 1.3)
    sub = np.sin(2 * np.pi * 41 * t) * env * 0.8
    return (s * env * 0.6 + sub) * 0.9


def riser(d=2.2):
    t = np.arange(int(d * SR)) / SR
    f = 200 + 1800 * (t / d) ** 2
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3
    n = A.RNG.standard_normal(len(t)) * 0.4
    return (tone + n) * (t / d) ** 2


def audio(items, total):
    n = int(total * SR) + SR
    voce = np.zeros(n, np.float32)
    for it in items:
        if "audio" in it:
            A.add(voce, it["audio"] / (np.abs(it["audio"]).max() or 1) * 0.85, it["start"])
    sfx, mus = np.zeros(n), np.zeros(n)
    for it in items:
        for off, nome, g in it.get("sfx", []):
            at = it["start"] + off
            snd = {"clac": A.clac, "whoosh": lambda: A.whoosh(2.0), "battito": A.battito, "colpo": A.colpo,
                   "braam": braam, "riser": riser}.get(nome)
            if nome == "timbro":
                A.add(sfx, A.clac(), at, 0.8 * g)
            elif snd:
                A.add(sfx, snd(), at, 0.7 * g)
        if it["scena"] == "sospetti" and it.get("pausa"):
            for q in range(len(FRASI)):
                A.add(sfx, A.whoosh(0.4), it["start"] + q * it["pausa"] / len(FRASI), 0.4)
                A.add(sfx, A.battito()[: int(0.25 * SR)], it["start"] + q * it["pausa"] / len(FRASI) + 0.05, 0.8)
    A.add(mus, A.fade(A.drone(total), 1.0, 2.0), 0, 0.35)
    A.add(mus, A.fade(A.tema(total, bpm=100, tensione=0.8, carillon=True), 1.0, 2.0), 0, 0.25)
    train = A.treno(total + 1, 0.25)[:n]
    hop = 480
    env = np.abs(voce)
    env = np.repeat([env[i:i + hop].mean() for i in range(0, n, hop)], hop)[:n]
    speaking = np.convolve((env > 0.015).astype(float), np.ones(int(0.3 * SR)) / int(0.3 * SR), mode="same")
    duck = 1 - 0.5 * np.clip(speaking * 2, 0, 1)
    mix = voce + (mus * 0.6 + np.pad(train, (0, n - len(train))) * 0.5) * duck + sfx * 0.7
    mix = mix / (np.abs(mix).max() or 1) * 0.95
    return mix[: int(total * SR)].astype(np.float32)


E.fotogramma = fotogramma
E.audio = audio

if __name__ == "__main__":
    E.main()
