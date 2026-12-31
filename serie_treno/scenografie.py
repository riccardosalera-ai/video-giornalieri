"""Scenografie della serie: il cielo notturno, il treno visto da fuori, la galleria
e gli interni dei vagoni (per ora il vagone ristorante).

Gli interni sono panorami larghi (il "mondo") su cui la telecamera si muove.
I finestrini sono trasparenti: dietro scorre il paesaggio notturno.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

INK = (14, 10, 22, 255)
W, H = 1080, 1920


def grad(w, h, top, bottom):
    a = np.linspace(0, 1, h)[:, None, None]
    col = np.array(top)[None, None, :] * (1 - a) + np.array(bottom)[None, None, :] * a
    return Image.fromarray(np.repeat(col, w, axis=1).astype("uint8"))


def glow(r, color, strength=1.0):
    """Alone luminoso radiale (RGBA) di raggio r."""
    yy, xx = np.mgrid[-r:r, -r:r]
    d = np.sqrt(xx ** 2 + yy ** 2) / r
    a = np.clip(1 - d, 0, 1) ** 2 * 255 * strength
    img = np.zeros((2 * r, 2 * r, 4), dtype=np.uint8)
    img[..., :3] = color
    img[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
    return Image.fromarray(img)


# ------------------------------------------------------------------ cielo e paesaggio
def cielo(w, h, seed=1, luna=(780, 330, 120)):
    rng = random.Random(seed)
    img = grad(w, h, (12, 14, 46), (70, 40, 104)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for _ in range(int(w * h / 4000)):
        x, y = rng.randrange(w), rng.randrange(int(h * 0.8))
        r = rng.choice([1, 1, 2, 2, 3])
        c = rng.randint(180, 255)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(c, c, 255, 255))
    if luna:
        lx, ly, lr = luna
        g = glow(int(lr * 3), (200, 210, 255), 0.55)
        img.alpha_composite(g, (lx - g.width // 2, ly - g.height // 2))
        d = ImageDraw.Draw(img)
        d.ellipse([lx - lr, ly - lr, lx + lr, ly + lr], fill=(250, 244, 214, 255))
        for dx, dy, r in ((-40, -20, 26), (30, 40, 18), (45, -45, 12), (-20, 55, 14)):
            d.ellipse([lx + dx - r, ly + dy - r, lx + dx + r, ly + dy + r], fill=(232, 222, 186, 255))
    return img


def montagne(w, h, base, alt, col, seed, neve=False, n=7):
    """Striscia di montagne ripetibile in orizzontale (RGBA)."""
    rng = random.Random(seed)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    peaks = [(i * w / n + rng.uniform(-40, 40), base - alt * rng.uniform(0.55, 1.0)) for i in range(n)]
    peaks.append((w + peaks[0][0], peaks[0][1]))
    pts = [(0, h)]
    prev = (peaks[-1][0] - w, peaks[-1][1])
    pts.append((0, (prev[1] + peaks[0][1]) / 2))
    for i in range(len(peaks) - 1):
        (x0, y0), (x1, y1) = peaks[i], peaks[i + 1]
        pts.append((x0, y0))
        pts.append(((x0 + x1) / 2, base - alt * 0.25 + rng.uniform(-20, 20)))
    pts.append((w, (peaks[-2][1] + peaks[-1][1]) / 2))
    pts.append((w, h))
    d.polygon(pts, fill=col)
    if neve:
        for x, y in peaks[:-1] + [(peaks[0][0] + w, peaks[0][1])]:
            d.polygon([(x - 46, y + 58), (x, y), (x + 46, y + 58), (x + 20, y + 46), (x, y + 64), (x - 22, y + 48)], fill=(222, 226, 246, 255))
    return img


class Paesaggio:
    """Il paesaggio che scorre dietro i finestrini: piu' strati a velocita' diverse."""

    def __init__(self, w, h, seed=3):
        self.w, self.h = w, h
        self.sky = cielo(w, h, seed, luna=(int(w * 0.62), 330, 70))
        self.layers = [
            (montagne(2400, h, 760, 360, (52, 46, 98, 255), seed + 1, neve=True), 40),
            (montagne(2400, h, 880, 220, (34, 30, 70, 255), seed + 2), 140),
            (montagne(2400, h, 980, 120, (22, 20, 46, 255), seed + 3, n=11), 420),
        ]
        pali = Image.new("RGBA", (900, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(pali)
        d.rectangle([420, 300, 446, h], fill=(10, 8, 18, 255))
        d.rectangle([360, 340, 506, 356], fill=(10, 8, 18, 255))
        self.layers.append((pali, 2600))

    def frame(self, t, speed=1.0):
        img = self.sky.copy()
        for layer, v in self.layers:
            off = int(t * v * speed) % layer.width
            x = -off
            while x < self.w:
                img.alpha_composite(layer, (x, 0))
                x += layer.width
        return img


# ------------------------------------------------------------------ treno visto da fuori
def treno_sagoma(n_vagoni=5, t=0.0, luci=1.0):
    """Treno di profilo (RGBA) lungo; luci 0..1 accende i finestrini."""
    car_w, gap = 520, 24
    w = 620 + n_vagoni * (car_w + gap) + 40
    h = 400
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    body, dark = (34, 30, 56, 255), (20, 18, 34, 255)
    win = tuple(int(c) for c in (np.array([40, 34, 60]) * (1 - luci) + np.array([255, 206, 110]) * luci)) + (255,)
    # vagoni (a sinistra) e locomotiva (a destra)
    x = 20
    for i in range(n_vagoni):
        d.rounded_rectangle([x, 120, x + car_w, 320], 22, fill=body, outline=INK, width=6)
        d.rounded_rectangle([x - 6, 100, x + car_w + 6, 140], 18, fill=dark, outline=INK, width=6)
        for k in range(5):
            wx = x + 30 + k * 98
            d.rounded_rectangle([wx, 160, wx + 66, 236], 10, fill=win, outline=INK, width=5)
        d.rectangle([x + 10, 262, x + car_w - 10, 270], fill=(170, 130, 60, 255))
        for wx in (x + 80, x + 150, x + car_w - 150, x + car_w - 80):
            rot = t * 14
            d.ellipse([wx - 34, 290, wx + 34, 358], fill=dark, outline=INK, width=6)
            d.line([wx, 324, wx + 28 * math.cos(rot), 324 + 28 * math.sin(rot)], fill=(120, 110, 140, 255), width=5)
        x += car_w + gap
        d.rectangle([x - gap, 250, x, 270], fill=dark)
    # locomotiva
    lx = x
    d.rounded_rectangle([lx, 150, lx + 520, 330], 30, fill=(24, 22, 44, 255), outline=INK, width=6)
    d.rounded_rectangle([lx, 60, lx + 190, 230], 16, fill=body, outline=INK, width=6)
    d.rounded_rectangle([lx + 40, 90, lx + 150, 160], 10, fill=win, outline=INK, width=5)
    d.rectangle([lx + 360, 60, lx + 420, 160], fill=dark, outline=INK, width=6)
    d.ellipse([lx + 350, 40, lx + 430, 80], fill=dark, outline=INK, width=6)
    d.ellipse([lx + 470, 190, lx + 540, 260], fill=(255, 240, 180, 255), outline=INK, width=6)
    d.polygon([(lx + 520, 300), (lx + 600, 340), (lx + 520, 340)], fill=dark, outline=INK)
    for wx in (lx + 90, lx + 230, lx + 370):
        rot = t * 10
        d.ellipse([wx - 56, 268, wx + 56, 380], fill=(120, 30, 40, 255), outline=INK, width=7)
        d.line([wx, 324, wx + 46 * math.cos(rot), 324 + 46 * math.sin(rot)], fill=INK, width=8)
    d.line([lx + 90 + 46 * math.cos(t * 10), 324 + 46 * math.sin(t * 10), lx + 370 + 46 * math.cos(t * 10), 324 + 46 * math.sin(t * 10)], fill=(200, 200, 210, 255), width=10)
    return img, (lx + 390, 40), (lx + 505, 225)


def viadotto(w, y, h=900):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = (44, 34, 64, 255)
    d.rectangle([0, 0, w, 60], fill=col)
    d.rectangle([0, 0, w, 14], fill=(70, 56, 94, 255))
    for x in range(-80, w + 200, 260):
        d.rectangle([x, 60, x + 50, h], fill=col)
        d.chord([x + 50, -60, x + 260, 300], 0, 180, fill=(0, 0, 0, 0))
        d.rectangle([x + 50, 60, x + 260, 120], fill=col)
        d.ellipse([x + 50, 100, x + 260, 400], fill=(0, 0, 0, 0))
    return img


def galleria(w=W, h=H):
    """Il fianco della montagna con l'imbocco della galleria del Silenzio."""
    img = cielo(w, h, 9, luna=(820, 260, 80))
    d = ImageDraw.Draw(img)
    rock = (40, 34, 66, 255)
    d.polygon([(0, 420), (260, 300), (520, 360), (760, 220), (1080, 340), (1080, h), (0, h)], fill=rock)
    rng = random.Random(4)
    for _ in range(60):
        x, y = rng.randrange(w), rng.randrange(420, h)
        r = rng.randint(20, 70)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(48, 42, 78, 255))
    # imbocco
    cx, top, bot, rw = 540, 900, 1560, 330
    d.rectangle([cx - rw - 60, top + 120, cx + rw + 60, bot], fill=(70, 62, 96, 255))
    d.ellipse([cx - rw - 60, top - 60, cx + rw + 60, top + 300], fill=(70, 62, 96, 255))
    for i in range(13):
        a = math.radians(180 + 15 * i)
        x0, y0 = cx + (rw + 30) * math.cos(a), top + 120 + (rw - 60) * math.sin(a) * 0.9
        d.line([cx + rw * math.cos(a), top + 120 + (rw - 90) * math.sin(a) * 0.9, x0, y0], fill=INK, width=6)
    d.rectangle([cx - rw, top + 120, cx + rw, bot], fill=(4, 3, 8, 255))
    d.ellipse([cx - rw, top - 30 + 30, cx + rw, top + 270], fill=(4, 3, 8, 255))
    # targa
    d.rounded_rectangle([cx - 230, top - 150, cx + 230, top - 70], 10, fill=(200, 184, 140, 255), outline=INK, width=6)
    # binari
    d.polygon([(cx - rw + 40, bot), (cx + rw - 40, bot), (cx + 420, h), (cx - 420, h)], fill=(30, 26, 40, 255))
    for k in range(8):
        y = bot + (h - bot) * (k / 8) ** 1.4
        ww = rw - 40 + (420 - rw + 40) * (y - bot) / (h - bot)
        d.line([cx - ww, y, cx + ww, y], fill=(90, 70, 60, 255), width=8 + k * 2)
    for s in (-1, 1):
        d.line([cx + s * (rw - 120), bot, cx + s * 260, h], fill=(170, 170, 190, 255), width=10)
    return img, (cx, top - 110)


# ------------------------------------------------------------------ vagone ristorante
class VagoneRistorante:
    WW, HH = 3300, 1920
    PAV = 1560           # dove inizia il pavimento
    SEDUTI = 1385        # piedi dei personaggi seduti (nascosti dal tavolo)
    CORRIDOIO = 1790     # piedi di chi cammina nel corridoio
    TAVOLI = {"A": 640, "B": 1290, "C": 2330}
    BORTOLO = 1830
    BANCONE = 2880
    FINESTRE = [380, 960, 1560, 2100, 2640]
    LAMPADE = [380, 960, 1560, 2100, 2640, 3060]

    def __init__(self, gomma=True):
        self.parete, self.mask = self._parete()
        self.primo_piano = self._tavoli()
        self.lampada = self._lampada()
        if gomma:
            import stile
            self.parete = stile.gomma(self.parete, 1.3, forza=0.8, lucido=0.6)
            self.primo_piano = stile.gomma(self.primo_piano, 1.3, forza=0.9, lucido=0.8)
            self.lampada = stile.gomma(self.lampada, 0.8)

    def _parete(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (120, 30, 40, 255))
        d = ImageDraw.Draw(img)
        # carta da parati damascata
        for y in range(240, 1010, 70):
            for x in range(-20 + (y // 70 % 2) * 45, w, 90):
                d.polygon([(x, y - 22), (x + 14, y), (x, y + 22), (x - 14, y)], fill=(150, 44, 54, 255))
                d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(200, 140, 70, 255))
        # soffitto
        d.rectangle([0, 0, w, 230], fill=(60, 30, 26, 255))
        for x in range(0, w, 160):
            d.rectangle([x, 0, x + 18, 230], fill=(90, 50, 34, 255))
        d.rectangle([0, 200, w, 246], fill=(190, 140, 60, 255), outline=INK, width=6)
        # boiserie
        d.rectangle([0, 1000, w, self.PAV], fill=(96, 44, 26, 255))
        d.rectangle([0, 990, w, 1024], fill=(150, 90, 50, 255), outline=INK, width=6)
        for x in range(20, w, 220):
            d.rounded_rectangle([x, 1060, x + 190, 1500], 10, fill=(110, 54, 32, 255), outline=(70, 32, 18, 255), width=6)
        # pavimento: tappeto
        d.rectangle([0, self.PAV, w, h], fill=(110, 26, 34, 255))
        d.rectangle([0, self.PAV, w, self.PAV + 26], fill=(60, 22, 20, 255))
        for x in range(0, w, 120):
            d.polygon([(x, 1700), (x + 60, 1660), (x + 120, 1700), (x + 60, 1740)], fill=(150, 44, 50, 255), outline=(210, 160, 80, 255))
        d.line([0, 1630, w, 1630], fill=(210, 160, 80, 255), width=6)
        d.line([0, 1770, w, 1770], fill=(210, 160, 80, 255), width=6)
        # finestrini (buchi trasparenti)
        mask = Image.new("L", (w, h), 255)
        md = ImageDraw.Draw(mask)
        for x in self.FINESTRE:
            box = [x - 170, 380, x + 170, 860]
            d.rounded_rectangle([box[0] - 28, box[1] - 28, box[2] + 28, box[3] + 28], 120, fill=(70, 36, 20, 255), outline=INK, width=8)
            md.rounded_rectangle(box, 100, fill=0)
            d.rounded_rectangle(box, 100, outline=(200, 150, 70, 255), width=6)
            # tende
            for s in (-1, 1):
                cx = x + s * 205
                d.polygon([(cx - 40, 330), (cx + 40, 330), (cx + 30 - s * 30, 700), (cx + 50 * s, 960), (cx - 30 * s, 960), (cx - 34, 700)], fill=(170, 30, 44, 255), outline=INK)
                d.ellipse([cx - 22 - s * 12, 680, cx + 22 - s * 12, 720], fill=(220, 170, 70, 255), outline=INK, width=4)
            # appliques
        for x in [(a + b) // 2 for a, b in zip(self.FINESTRE, self.FINESTRE[1:])]:
            d.rectangle([x - 8, 640, x + 8, 700], fill=(190, 140, 60, 255), outline=INK, width=4)
            d.ellipse([x - 26, 580, x + 26, 650], fill=(255, 220, 140, 255), outline=INK, width=5)
        # portaoggetti sopra i finestrini
        d.rectangle([0, 300, w, 316], fill=(190, 140, 60, 255))
        for x in range(0, w, 40):
            d.line([x, 316, x + 20, 340], fill=(190, 140, 60, 255), width=4)
        # porte alle estremita'
        for x0 in (20, w - 250):
            d.rounded_rectangle([x0, 300, x0 + 230, self.PAV], 14, fill=(80, 40, 22, 255), outline=INK, width=8)
            d.ellipse([x0 + 55, 420, x0 + 175, 540], fill=(30, 30, 60, 255), outline=(200, 150, 70, 255), width=8)
            d.ellipse([x0 + 180, 900, x0 + 206, 926], fill=(220, 170, 70, 255), outline=INK, width=4)
        # sedili imbottiti dietro i tavoli
        for x in self.TAVOLI.values():
            for s in (-1, 1):
                sx = x + s * 230
                d.rounded_rectangle([sx - 80, 1000, sx + 80, 1500], 40, fill=(150, 34, 46, 255), outline=INK, width=7)
                for k in range(3):
                    d.ellipse([sx - 6, 1080 + k * 110, sx + 6, 1092 + k * 110], fill=(100, 20, 30, 255))
            d.rounded_rectangle([x - 150, 1050, x + 150, 1500], 40, fill=(140, 30, 42, 255), outline=INK, width=7)
        # bancone della cucina con fornelli e mensole
        bx = self.BANCONE
        d.rectangle([bx - 320, 420, bx + 150, 900], fill=(80, 40, 24, 255), outline=INK, width=6)
        for yy in (560, 720):
            d.rectangle([bx - 320, yy, bx + 150, yy + 18], fill=(160, 100, 50, 255), outline=INK, width=4)
            rng = random.Random(yy)
            for k in range(7):
                xx = bx - 290 + k * 62
                c = rng.choice([(60, 120, 80), (140, 40, 50), (200, 160, 60), (80, 90, 150)])
                d.rounded_rectangle([xx, yy - 90, xx + 34, yy], 8, fill=c + (255,), outline=INK, width=4)
                d.rectangle([xx + 10, yy - 112, xx + 24, yy - 90], fill=c + (255,), outline=INK, width=3)
        img.putalpha(mask)
        return img, mask

    def _tavoli(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for name, x in self.TAVOLI.items():
            d.rectangle([x - 14, 1380, x + 14, 1600], fill=(70, 34, 20, 255), outline=INK, width=6)
            d.ellipse([x - 90, 1580, x + 90, 1616], fill=(70, 34, 20, 255), outline=INK, width=6)
            d.polygon([(x - 260, 1280), (x + 260, 1280), (x + 280, 1440), (x + 230, 1460), (x + 150, 1440), (x + 60, 1462), (x - 40, 1442), (x - 140, 1462), (x - 230, 1440), (x - 280, 1440)], fill=(246, 244, 236, 255), outline=INK)
            d.line([(x - 260, 1280), (x + 260, 1280), (x + 280, 1440), (x + 230, 1460), (x + 150, 1440), (x + 60, 1462), (x - 40, 1442), (x - 140, 1462), (x - 230, 1440), (x - 280, 1440), (x - 260, 1280)], fill=INK, width=7, joint="curve")
            d.rectangle([x - 262, 1270, x + 262, 1290], fill=(250, 250, 246, 255), outline=INK, width=6)
            # lumino da tavolo
            d.rectangle([x + 150, 1200, x + 162, 1272], fill=(190, 140, 60, 255), outline=INK, width=4)
            d.polygon([(x + 120, 1210), (x + 192, 1210), (x + 176, 1160), (x + 136, 1160)], fill=(220, 70, 60, 255), outline=INK)
            # vaso e piatti
            d.rounded_rectangle([x - 190, 1210, x - 160, 1272], 8, fill=(140, 200, 220, 255), outline=INK, width=4)
            d.line([x - 175, 1210, x - 182, 1160], fill=(60, 120, 60, 255), width=5)
            d.ellipse([x - 196, 1140, x - 168, 1168], fill=(240, 80, 110, 255), outline=INK, width=3)
            d.ellipse([x - 90, 1258, x + 20, 1282], fill=(255, 255, 255, 255), outline=INK, width=4)
        # bancone davanti a Chef Mestolo
        bx = self.BANCONE
        d.rectangle([bx - 330, 1180, bx + 160, 1580], fill=(110, 56, 30, 255), outline=INK, width=8)
        d.rectangle([bx - 350, 1160, bx + 180, 1200], fill=(170, 110, 60, 255), outline=INK, width=7)
        for x in range(bx - 300, bx + 140, 110):
            d.rounded_rectangle([x, 1240, x + 90, 1540], 10, fill=(126, 66, 36, 255), outline=(80, 40, 20, 255), width=5)
        # pentolone
        d.rounded_rectangle([bx + 10, 1060, bx + 150, 1166], 16, fill=(90, 96, 110, 255), outline=INK, width=7)
        d.rectangle([bx - 2, 1052, bx + 162, 1072], fill=(130, 136, 150, 255), outline=INK, width=6)
        return img

    def _lampada(self):
        img = Image.new("RGBA", (200, 420), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.line([100, 0, 100, 300], fill=(190, 140, 60, 255), width=6)
        d.polygon([(40, 380), (160, 380), (130, 300), (70, 300)], fill=(230, 200, 120, 255), outline=INK)
        d.line([(40, 380), (160, 380), (130, 300), (70, 300), (40, 380)], fill=INK, width=6)
        d.ellipse([84, 370, 116, 402], fill=(255, 246, 200, 255), outline=INK, width=4)
        return img


class VagoneLetto:
    """Il vagone letto: cuccette a scompartimento aperto con tende di velluto blu, finestrino sopra ogni letto."""
    WW, HH = 3300, 1920
    PAV = 1560
    SEDUTI = 1385
    CORRIDOIO = 1790
    TAVOLI = {"A": 700, "B": 1450, "C": 2200}    # centri delle cuccette (Nonna, Piuma, Tomo)
    BORTOLO = 2900
    BANCONE = 2900
    FINESTRE = [700, 1450, 2200, 2780]
    LAMPADE = [330, 1075, 1825, 2560, 3000]
    OROLOGIO = (1450 + 215, 1085)  # la sveglia della Signora Piuma, ferma alle 23:59

    def __init__(self, gomma=True):
        self.parete, self.mask = self._parete()
        self.primo_piano = self._letti()
        self.lampada = self._lampada()
        if gomma:
            import stile
            self.parete = stile.gomma(self.parete, 1.3, forza=0.8, lucido=0.6)
            self.primo_piano = stile.gomma(self.primo_piano, 1.3, forza=0.9, lucido=0.8)
            self.lampada = stile.gomma(self.lampada, 0.8)

    def _parete(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (40, 44, 96, 255))
        d = ImageDraw.Draw(img)
        # parete blu notte con stelline
        rng = random.Random(7)
        for _ in range(240):
            x, y = rng.randrange(w), rng.randrange(260, 1000)
            d.regular_polygon((x, y, rng.choice((5, 7))), 4, fill=(70, 78, 150, 255))
        # soffitto curvo e portabagagli
        d.rectangle([0, 0, w, 230], fill=(26, 26, 52, 255))
        for x in range(0, w, 160):
            d.rectangle([x, 0, x + 18, 230], fill=(46, 44, 84, 255))
        d.rectangle([0, 200, w, 246], fill=(200, 160, 80, 255), outline=INK, width=6)
        # boiserie scura
        d.rectangle([0, 1000, w, self.PAV], fill=(56, 36, 48, 255))
        d.rectangle([0, 990, w, 1024], fill=(110, 76, 70, 255), outline=INK, width=6)
        # pavimento: passatoia viola
        d.rectangle([0, self.PAV, w, h], fill=(50, 30, 70, 255))
        d.rectangle([0, self.PAV, w, self.PAV + 26], fill=(26, 16, 36, 255))
        d.rectangle([0, 1650, w, 1760], fill=(110, 60, 140, 255))
        for x in range(0, w, 100):
            d.ellipse([x + 40, 1694, x + 60, 1714], fill=(220, 180, 90, 255))
        d.line([0, 1650, w, 1650], fill=(220, 180, 90, 255), width=6)
        d.line([0, 1760, w, 1760], fill=(220, 180, 90, 255), width=6)
        mask = Image.new("L", (w, h), 255)
        md = ImageDraw.Draw(mask)
        for x in self.FINESTRE:
            box = [x - 170, 380, x + 170, 860]
            d.rounded_rectangle([box[0] - 28, box[1] - 28, box[2] + 28, box[3] + 28], 120, fill=(46, 30, 40, 255), outline=INK, width=8)
            md.rounded_rectangle(box, 100, fill=0)
            d.rounded_rectangle(box, 100, outline=(210, 170, 90, 255), width=6)
            # tendina a rullo alzata
            d.rounded_rectangle([x - 190, 330, x + 190, 372], 16, fill=(90, 110, 200, 255), outline=INK, width=6)
        for x in self.TAVOLI.values():
            # nicchia della cuccetta, cuscino e lumino da lettura
            d.rounded_rectangle([x - 250, 900, x + 250, 1540], 40, fill=(30, 30, 70, 255), outline=INK, width=8)
            d.rounded_rectangle([x - 240, 1210, x + 240, 1320], 30, fill=(236, 236, 250, 255), outline=INK, width=7)
            d.rounded_rectangle([x - 230, 1150, x - 70, 1260], 40, fill=(250, 250, 255, 255), outline=INK, width=7)
            d.line([x - 200, 1205, x - 100, 1205], fill=(200, 200, 226, 255), width=5)
            d.rectangle([x + 180, 960, x + 196, 1010], fill=(200, 160, 80, 255), outline=INK, width=4)
            d.ellipse([x + 160, 920, x + 216, 976], fill=(130, 190, 255, 255), outline=INK, width=5)
            # tende di velluto raccolte ai lati
            for s in (-1, 1):
                cx = x + s * 290
                d.polygon([(cx - 50, 250), (cx + 50, 250), (cx + 34, 760), (cx + 56 * s, 1520), (cx - 40 * s, 1520), (cx - 40, 760)], fill=(60, 50, 150, 255), outline=INK)
                d.line([(cx - 50, 250), (cx + 50, 250), (cx + 34, 760), (cx + 56 * s, 1520), (cx - 40 * s, 1520), (cx - 40, 760), (cx - 50, 250)], fill=INK, width=6)
                for k in range(3):
                    xx = cx - 30 + k * 30
                    d.line([(xx, 270), (xx + 4 * s, 1500)], fill=(44, 36, 120, 255), width=6)
                d.ellipse([cx - 26 - s * 10, 740, cx + 26 - s * 10, 790], fill=(230, 190, 90, 255), outline=INK, width=4)
            d.rectangle([x - 360, 236, x + 360, 252], fill=(200, 160, 80, 255))
        # la sveglia della Signora Piuma su una mensolina: segna sempre 23:59
        ox, oy = self.OROLOGIO
        d.rectangle([ox - 60, oy + 44, ox + 60, oy + 60], fill=(110, 76, 70, 255), outline=INK, width=5)
        for s in (-1, 1):
            d.ellipse([ox + s * 26 - 14, oy - 50, ox + s * 26 + 14, oy - 22], fill=(220, 180, 80, 255), outline=INK, width=4)
            d.line([ox + s * 20, oy + 30, ox + s * 30, oy + 46], fill=INK, width=6)
        d.ellipse([ox - 40, oy - 40, ox + 40, oy + 40], fill=(220, 180, 80, 255), outline=INK, width=6)
        d.ellipse([ox - 30, oy - 30, ox + 30, oy + 30], fill=(252, 248, 236, 255), outline=INK, width=3)
        for k in range(12):
            a = math.radians(k * 30)
            d.line([ox + 24 * math.sin(a), oy - 24 * math.cos(a), ox + 28 * math.sin(a), oy - 28 * math.cos(a)], fill=INK, width=3)
        a = math.radians(59 * 6)
        d.line([ox, oy, ox + 24 * math.sin(a), oy - 24 * math.cos(a)], fill=INK, width=4)
        a = math.radians(359.5 * 0.5 * 2 * 0.5 * 2)
        d.line([ox, oy, ox - 3, oy - 17], fill=INK, width=6)
        # porte alle estremita'
        for x0 in (20, w - 250):
            d.rounded_rectangle([x0, 300, x0 + 230, self.PAV], 14, fill=(50, 34, 44, 255), outline=INK, width=8)
            d.ellipse([x0 + 55, 420, x0 + 175, 540], fill=(30, 30, 60, 255), outline=(210, 170, 90, 255), width=8)
            d.ellipse([x0 + 180, 900, x0 + 206, 926], fill=(220, 180, 90, 255), outline=INK, width=4)
        img.putalpha(mask)
        return img, mask

    def _letti(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for name, x in self.TAVOLI.items():
            # coperta a quadri e bordo del letto davanti alle gambe di chi e' seduto
            col = {"A": (230, 140, 170), "B": (150, 110, 200), "C": (90, 150, 120)}[name]
            dark = tuple(int(c * 0.75) for c in col)
            d.rounded_rectangle([x - 248, 1300, x + 248, 1470], 34, fill=col + (255,), outline=INK, width=8)
            for xx in range(x - 220, x + 240, 60):
                d.line([xx, 1306, xx, 1464], fill=dark + (255,), width=10)
            d.line([x - 244, 1380, x + 244, 1380], fill=dark + (255,), width=10)
            d.rectangle([x - 262, 1460, x + 262, 1560], fill=(86, 56, 60, 255), outline=INK, width=8)
            d.rectangle([x - 262, 1460, x + 262, 1480], fill=(140, 100, 80, 255), outline=INK, width=5)
            for s in (-1, 1):
                d.ellipse([x + s * 230 - 12, 1500, x + s * 230 + 12, 1524], fill=(220, 180, 90, 255), outline=INK, width=4)
        return img

    def _lampada(self):
        img = Image.new("RGBA", (200, 420), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.line([100, 0, 100, 250], fill=(200, 160, 80, 255), width=6)
        d.ellipse([46, 230, 154, 338], fill=(120, 170, 255, 255), outline=INK, width=6)
        d.ellipse([70, 250, 108, 286], fill=(210, 230, 255, 255))
        d.rectangle([84, 226, 116, 246], fill=(200, 160, 80, 255), outline=INK, width=4)
        return img


class VagoneBagagli:
    """Il vagone bagagli: pile di valigie, reti portabagagli, gabbie vuote, una lampadina nuda.
    Su una valigia c'e' un'etichetta "CAPITOLO 1" (l'indizio dell'Episodio 3)."""
    WW, HH = 3300, 1920
    PAV = 1560
    SEDUTI = 1385
    CORRIDOIO = 1790
    TAVOLI = {"A": 700, "B": 1500, "C": 2300}   # pile di valigie
    BORTOLO = 2050
    BANCONE = 2900
    FINESTRE = [420, 1900, 2900]
    LAMPADE = [700, 1500, 2300, 3000]
    ETICHETTA = (1500 + 90, 1100)

    def __init__(self, gomma=True):
        self.parete, self.mask = self._parete()
        self.primo_piano = self._davanti()
        self.lampada = self._lampada()
        if gomma:
            import stile
            self.parete = stile.gomma(self.parete, 1.3, forza=0.8, lucido=0.6)
            self.primo_piano = stile.gomma(self.primo_piano, 1.3, forza=0.9, lucido=0.8)
            self.lampada = stile.gomma(self.lampada, 0.8)

    @staticmethod
    def _valigia(d, x0, y0, x1, y1, col, rng):
        dark = tuple(int(c * 0.7) for c in col)
        d.rounded_rectangle([x0, y0, x1, y1], 18, fill=col + (255,), outline=INK, width=7)
        d.rectangle([x0 + 4, y0 + (y1 - y0) // 2 - 6, x1 - 4, y0 + (y1 - y0) // 2 + 6], fill=dark + (255,))
        for xx in (x0 + (x1 - x0) // 4, x1 - (x1 - x0) // 4):
            d.rectangle([xx - 8, y0, xx + 8, y1], fill=(110, 70, 40, 255), outline=INK, width=3)
        cx = (x0 + x1) // 2
        d.rounded_rectangle([cx - 30, y0 - 22, cx + 30, y0 + 4], 10, outline=INK, width=8)
        if rng.random() < 0.6:
            ax, ay = rng.randint(x0 + 20, max(x0 + 21, x1 - 90)), rng.randint(y0 + 14, max(y0 + 15, y1 - 60))
            d.rounded_rectangle([ax, ay, ax + 70, ay + 44], 8, fill=rng.choice([(240, 220, 160), (200, 230, 240), (250, 200, 200)]) + (255,), outline=INK, width=4)

    def _parete(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (78, 62, 44, 255))
        d = ImageDraw.Draw(img)
        # assi di legno
        for x in range(0, w, 110):
            d.rectangle([x, 230, x + 108, self.PAV], fill=(92, 72, 50, 255) if (x // 110) % 2 else (84, 66, 46, 255))
            d.line([x, 230, x, self.PAV], fill=(54, 40, 28, 255), width=5)
            for y in (420, 900, 1300):
                d.ellipse([x + 50, y, x + 60, y + 10], fill=(40, 30, 22, 255))
        d.rectangle([0, 0, w, 230], fill=(34, 28, 22, 255))
        for x in range(0, w, 160):
            d.rectangle([x, 0, x + 18, 230], fill=(56, 46, 34, 255))
        d.rectangle([0, 200, w, 246], fill=(120, 110, 96, 255), outline=INK, width=6)
        # pavimento di assi
        d.rectangle([0, self.PAV, w, h], fill=(70, 50, 34, 255))
        for y in range(self.PAV + 40, h, 70):
            d.line([0, y, w, y], fill=(50, 36, 24, 255), width=5)
        mask = Image.new("L", (w, h), 255)
        md = ImageDraw.Draw(mask)
        for x in self.FINESTRE:
            box = [x - 130, 360, x + 130, 640]
            d.rounded_rectangle([box[0] - 24, box[1] - 24, box[2] + 24, box[3] + 24], 60, fill=(50, 40, 30, 255), outline=INK, width=8)
            md.rounded_rectangle(box, 50, fill=0)
            for k in range(1, 4):
                xx = box[0] + k * (box[2] - box[0]) // 4
                d.line([xx, box[1], xx, box[3]], fill=(60, 60, 66, 255), width=10)
        # rete portabagagli
        d.rectangle([0, 700, w, 716], fill=(130, 130, 140, 255), outline=INK, width=4)
        for x in range(0, w, 50):
            d.line([x, 716, x + 25, 790], fill=(160, 150, 120, 255), width=4)
            d.line([x + 50, 716, x + 25, 790], fill=(160, 150, 120, 255), width=4)
        d.line([0, 790, w, 790], fill=(160, 150, 120, 255), width=5)
        rng = random.Random(11)
        x = 40
        while x < w - 200:
            ww = rng.randint(140, 260)
            self._valigia(d, x, 700 - rng.randint(90, 150), x + ww, 700, rng.choice([(150, 60, 50), (60, 100, 120), (160, 130, 70), (90, 120, 70), (120, 80, 140)]), rng)
            x += ww + rng.randint(20, 70)
        # gabbie vuote appese
        for gx in (1160, 2620):
            d.line([gx, 246, gx, 830], fill=(120, 110, 96, 255), width=5)
            d.ellipse([gx - 90, 830, gx + 90, 900], outline=(200, 170, 90, 255), width=8)
            for k in range(-80, 90, 26):
                d.line([gx + k, 860, gx + k * 0.9, 1100], fill=(200, 170, 90, 255), width=5)
            d.line([gx - 92, 1100, gx + 92, 1100], fill=(200, 170, 90, 255), width=8)
            d.rectangle([gx - 40, 990, gx + 10, 1060], outline=(200, 170, 90, 255), width=4)
        # pile di valigie contro la parete
        for nome, cx in self.TAVOLI.items():
            rng = random.Random(cx)
            y = self.PAV
            for k in range(4):
                ww = rng.randint(300, 420) - k * 40
                hh = rng.randint(110, 150)
                off = rng.randint(-30, 30)
                col = rng.choice([(150, 60, 50), (60, 100, 120), (160, 130, 70), (90, 120, 70), (120, 80, 140), (70, 70, 90)])
                self._valigia(d, cx - ww // 2 + off, y - hh, cx + ww // 2 + off, y, col, rng)
                y -= hh + 8
        # l'etichetta da viaggio con la scritta strana
        ex, ey = self.ETICHETTA
        d.line([ex - 60, ey - 30, ex, ey + 6], fill=(150, 30, 40, 255), width=5)
        tag = Image.new("RGBA", (190, 96), (0, 0, 0, 0))
        td = ImageDraw.Draw(tag)
        td.polygon([(0, 22), (22, 0), (190, 0), (190, 96), (22, 96), (0, 74)], fill=(250, 236, 196, 255), outline=INK)
        td.line([(0, 22), (22, 0), (190, 0), (190, 96), (22, 96), (0, 74), (0, 22)], fill=INK, width=5)
        td.ellipse([12, 40, 28, 56], fill=(78, 62, 44, 255), outline=INK, width=3)
        try:
            from PIL import ImageFont
            import os
            fo = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "font", "SpecialElite-Regular.ttf"), 27)
        except Exception:
            fo = None
        td.text((106, 32), "CAPITOLO", font=fo, fill=(60, 40, 120), anchor="mm")
        td.text((106, 66), "1", font=fo, fill=(60, 40, 120), anchor="mm")
        tag = tag.rotate(-12, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(tag, (ex - 10, ey - 20))
        # porte
        for x0 in (20, w - 250):
            d.rounded_rectangle([x0, 300, x0 + 230, self.PAV], 14, fill=(60, 46, 34, 255), outline=INK, width=8)
            d.ellipse([x0 + 55, 420, x0 + 175, 540], fill=(30, 30, 60, 255), outline=(170, 150, 110, 255), width=8)
        img.putalpha(mask)
        return img, mask

    def _davanti(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        rng = random.Random(4)
        for cx in (260, 1080, 2700, 3120):
            ww, hh = rng.randint(260, 340), rng.randint(110, 140)
            self._valigia(d, cx - ww // 2, h + 30 - hh, cx + ww // 2, h + 30, rng.choice([(150, 60, 50), (60, 100, 120), (160, 130, 70)]), rng)
        return img

    def _lampada(self):
        img = Image.new("RGBA", (200, 420), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.line([100, 0, 100, 280], fill=(40, 36, 30, 255), width=5)
        d.rectangle([86, 270, 114, 300], fill=(120, 110, 96, 255), outline=INK, width=4)
        d.ellipse([70, 292, 130, 360], fill=(255, 236, 170, 255), outline=INK, width=5)
        return img


class Biblioteca:
    """La carrozza biblioteca: scaffali che dondolano, scale a pioli, poltrone, pagine che volano.
    Su uno scaffale c'e' un libro aperto a cui manca una pagina strappata a forma di finestrino (l'indizio dell'Episodio 4)."""
    WW, HH = 3300, 1920
    PAV = 1560
    SEDUTI = 1385
    CORRIDOIO = 1790
    TAVOLI = {"A": 800, "B": 1650, "C": 2500}   # poltrone / leggio
    BORTOLO = 2900
    BANCONE = 2900
    FINESTRE = [1225, 2075]
    LAMPADE = [400, 1225, 2075, 2900]
    LIBRO = (380, 1180)

    def __init__(self, gomma=True):
        self.parete, self.mask = self._parete()
        self.primo_piano = self._davanti()
        self.lampada = self._lampada()
        if gomma:
            import stile
            self.parete = stile.gomma(self.parete, 1.3, forza=0.8, lucido=0.6)
            self.primo_piano = stile.gomma(self.primo_piano, 1.3, forza=0.9, lucido=0.8)
            self.lampada = stile.gomma(self.lampada, 0.8)

    @staticmethod
    def _scaffale(d, x0, x1, y0, y1, rng):
        d.rectangle([x0, y0, x1, y1], fill=(70, 40, 26, 255), outline=INK, width=8)
        ys = list(range(y0 + 20, y1 - 40, 150))
        for y in ys:
            x = x0 + 14
            while x < x1 - 30:
                bw = rng.randint(22, 40)
                bh = rng.randint(90, 128)
                col = rng.choice([(150, 40, 46), (40, 90, 70), (40, 60, 120), (170, 120, 50), (100, 50, 110), (60, 40, 30)])
                if rng.random() < 0.12:
                    d.polygon([(x, y + 130), (x + bh * 0.5, y + 130 - bh * 0.85), (x + bh * 0.5 + bw, y + 130 - bh * 0.85 + 10), (x + bw, y + 130)], fill=col + (255,), outline=INK)
                    x += int(bh * 0.5) + bw + 6
                    continue
                d.rectangle([x, y + 130 - bh, x + bw, y + 130], fill=col + (255,), outline=INK, width=4)
                d.line([x + 4, y + 130 - bh + 16, x + bw - 4, y + 130 - bh + 16], fill=(230, 190, 90, 255), width=3)
                x += bw + 2
            d.rectangle([x0, y + 130, x1, y + 146], fill=(120, 76, 44, 255), outline=INK, width=5)

    def _parete(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (40, 70, 56, 255))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, w, 230], fill=(26, 40, 32, 255))
        for x in range(0, w, 160):
            d.rectangle([x, 0, x + 18, 230], fill=(46, 66, 52, 255))
        d.rectangle([0, 200, w, 246], fill=(200, 160, 80, 255), outline=INK, width=6)
        d.rectangle([0, self.PAV, w, h], fill=(90, 30, 36, 255))
        d.rectangle([0, self.PAV, w, self.PAV + 26], fill=(50, 20, 22, 255))
        for x in range(0, w, 140):
            d.ellipse([x + 50, 1680, x + 90, 1720], fill=(150, 50, 56, 255), outline=(220, 180, 90, 255), width=4)
        mask = Image.new("L", (w, h), 255)
        md = ImageDraw.Draw(mask)
        rng = random.Random(21)
        # scaffali a tutta altezza tra i finestrini
        for x0, x1 in ((40, 980), (1470, 1830), (2320, 3260)):
            self._scaffale(d, x0, x1, 270, self.PAV, rng)
        for x in self.FINESTRE:
            box = [x - 170, 380, x + 170, 860]
            d.rectangle([x - 245, 260, x + 245, self.PAV], fill=(56, 90, 70, 255))
            d.rounded_rectangle([box[0] - 28, box[1] - 28, box[2] + 28, box[3] + 28], 120, fill=(70, 40, 26, 255), outline=INK, width=8)
            md.rounded_rectangle(box, 100, fill=0)
            d.rounded_rectangle(box, 100, outline=(210, 170, 90, 255), width=6)
            d.rectangle([x - 240, 1000, x + 240, self.PAV], fill=(80, 50, 30, 255), outline=INK, width=6)
        # scale a pioli
        for lx in (900, 2400):
            for s in (-1, 1):
                d.line([lx + s * 50, 300, lx + s * 70, self.PAV], fill=(150, 100, 56, 255), width=14)
            for y in range(360, self.PAV, 110):
                d.line([lx - 52 - (y - 300) * 0.016, y, lx + 52 + (y - 300) * 0.016, y], fill=(150, 100, 56, 255), width=10)
        # il libro aperto con la pagina strappata a forma di finestrino
        bx, by = self.LIBRO
        d.rectangle([bx - 140, by + 40, bx + 140, by + 60], fill=(120, 76, 44, 255), outline=INK, width=5)
        d.polygon([(bx - 130, by + 40), (bx - 6, by + 30), (bx - 6, by - 90), (bx - 128, by - 80)], fill=(246, 236, 210, 255), outline=INK)
        d.polygon([(bx + 6, by + 30), (bx + 130, by + 40), (bx + 128, by - 80), (bx + 6, by - 90)], fill=(246, 236, 210, 255), outline=INK)
        for k in range(5):
            d.line([bx - 110, by - 60 + k * 18, bx - 24, by - 64 + k * 18], fill=(150, 140, 130, 255), width=3)
        d.rounded_rectangle([bx + 28, by - 74, bx + 108, by + 18], 30, fill=(46, 38, 30, 255), outline=(150, 120, 80, 255), width=3)
        for k in range(8):
            yy = by - 70 + k * 12
            d.line([bx + 26, yy, bx + 32, yy + 6], fill=(246, 236, 210, 255), width=3)
        # porte
        for x0 in (20, w - 250):
            d.rounded_rectangle([x0, 300, x0 + 230, self.PAV], 14, fill=(60, 36, 24, 255), outline=INK, width=8)
            d.ellipse([x0 + 55, 420, x0 + 175, 540], fill=(30, 30, 60, 255), outline=(210, 170, 90, 255), width=8)
        img.putalpha(mask)
        return img, mask

    def _davanti(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        # poltrona di Tomo e leggio del bibliotecario
        x = self.TAVOLI["C"]
        d.rounded_rectangle([x - 200, 1280, x + 200, 1560], 50, fill=(40, 90, 70, 255), outline=INK, width=8)
        for s in (-1, 1):
            d.rounded_rectangle([x + s * 200 - 50, 1240, x + s * 200 + 50, 1520], 40, fill=(34, 76, 60, 255), outline=INK, width=8)
        d.rectangle([x - 180, 1540, x + 180, 1580], fill=(60, 36, 24, 255), outline=INK, width=6)
        lx = self.TAVOLI["A"]
        d.rectangle([lx - 12, 1400, lx + 12, 1700], fill=(110, 70, 40, 255), outline=INK, width=5)
        d.polygon([(lx - 110, 1330), (lx + 110, 1300), (lx + 110, 1380), (lx - 110, 1410)], fill=(130, 84, 48, 255), outline=INK)
        d.ellipse([lx - 70, 1690, lx + 70, 1720], fill=(110, 70, 40, 255), outline=INK, width=5)
        return img

    def _lampada(self):
        img = Image.new("RGBA", (200, 420), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.line([100, 0, 100, 260], fill=(200, 160, 80, 255), width=6)
        d.polygon([(50, 330), (150, 330), (126, 260), (74, 260)], fill=(70, 150, 100, 255), outline=INK)
        d.line([(50, 330), (150, 330), (126, 260), (74, 260), (50, 330)], fill=INK, width=6)
        d.ellipse([86, 322, 114, 350], fill=(255, 246, 200, 255), outline=INK, width=4)
        return img


class Serra:
    """La serra viaggiante: tetto di vetro ad archi, felci, rampicanti, vasi e lucciole.
    Su una grande foglia ci sono macchie d'inchiostro blu (l'indizio dell'Episodio 5)."""
    WW, HH = 3300, 1920
    PAV = 1560
    SEDUTI = 1385
    CORRIDOIO = 1790
    TAVOLI = {"A": 700, "B": 1650, "C": 2600}
    BORTOLO = 2900
    BANCONE = 2900
    FINESTRE = [700, 1650, 2600]
    LAMPADE = [1175, 2125]
    MACCHIE = (2600, 1250)

    def __init__(self, gomma=True):
        self.parete, self.mask = self._parete()
        self.primo_piano = self._davanti()
        self.lampada = self._lampada()
        if gomma:
            import stile
            self.parete = stile.gomma(self.parete, 1.3, forza=0.8, lucido=0.6)
            self.primo_piano = stile.gomma(self.primo_piano, 1.3, forza=0.9, lucido=0.8)
            self.lampada = stile.gomma(self.lampada, 0.8)

    @staticmethod
    def _foglia(d, x, y, l, ang, col, rng=None):
        a = math.radians(ang)
        tip = (x + l * math.cos(a), y + l * math.sin(a))
        n = (-math.sin(a) * l * 0.28, math.cos(a) * l * 0.28)
        mid = (x + l * 0.5 * math.cos(a), y + l * 0.5 * math.sin(a))
        pts = [(x, y), (mid[0] + n[0], mid[1] + n[1]), tip, (mid[0] - n[0], mid[1] - n[1])]
        d.polygon(pts, fill=col + (255,), outline=INK)
        d.line([(x, y), tip], fill=tuple(int(c * 0.7) for c in col) + (255,), width=4)
        d.line(pts + [pts[0]], fill=INK, width=4)

    def _pianta(self, d, x, base, rng, h=520):
        for k in range(16):
            ang = -90 + rng.uniform(-70, 70)
            l = rng.uniform(h * 0.4, h * 0.8)
            col = rng.choice([(70, 140, 80), (90, 170, 90), (60, 120, 70), (110, 180, 100)])
            self._foglia(d, x + rng.uniform(-30, 30), base - 60, l, ang, col)
        d.polygon([(x - 120, base - 120), (x + 120, base - 120), (x + 90, base), (x - 90, base)], fill=(190, 100, 60, 255), outline=INK)
        d.line([(x - 120, base - 120), (x + 120, base - 120), (x + 90, base), (x - 90, base), (x - 120, base - 120)], fill=INK, width=7)
        d.rectangle([x - 130, base - 140, x + 130, base - 110], fill=(210, 120, 74, 255), outline=INK, width=6)

    def _parete(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (60, 90, 70, 255))
        d = ImageDraw.Draw(img)
        mask = Image.new("L", (w, h), 255)
        md = ImageDraw.Draw(mask)
        # tetto e pareti di vetro: grandi archi trasparenti
        for x in range(0, w, 475):
            box = [x + 20, 120, x + 455, 1040]
            md.rounded_rectangle(box, 200, fill=40)
        d.rectangle([0, 0, w, 60], fill=(40, 60, 50, 255))
        # muretto di mattoni
        d.rectangle([0, 1040, w, self.PAV], fill=(150, 80, 60, 255))
        for y in range(1040, self.PAV, 50):
            off = 0 if (y // 50) % 2 else 50
            for x in range(-off, w, 100):
                d.rectangle([x, y, x + 98, y + 48], outline=(110, 56, 44, 255), width=4)
        d.rectangle([0, 1030, w, 1060], fill=(200, 200, 190, 255), outline=INK, width=6)
        # pavimento di mattonelle
        d.rectangle([0, self.PAV, w, h], fill=(120, 100, 80, 255))
        for x in range(0, w, 120):
            d.line([x, self.PAV, x - 80, h], fill=(90, 74, 60, 255), width=5)
        for y in (1650, 1760, 1880):
            d.line([0, y, w, y], fill=(90, 74, 60, 255), width=5)
        img.putalpha(mask)
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for x in range(0, w, 475):
            box = [x + 20, 120, x + 455, 1040]
            d.rounded_rectangle(box, 200, outline=(220, 230, 220, 255), width=14)
            d.line([x + 237, 130, x + 237, 1040], fill=(220, 230, 220, 255), width=8)
            d.line([x + 24, 600, x + 451, 600], fill=(220, 230, 220, 255), width=8)
        # rampicanti che scendono dall'alto
        rng = random.Random(5)
        for x in range(60, w, 230):
            yy = 60
            while yy < 900:
                yy += rng.randint(40, 70)
                d.line([x, yy - 60, x + 10 * math.sin(yy / 60), yy], fill=(60, 110, 60, 255), width=6)
                self._foglia(d, x, yy, 50, rng.choice([20, 160]), (90, 160, 90))
        img.alpha_composite(ov)
        d = ImageDraw.Draw(img)
        # piante grandi lungo il muretto
        for name, x in self.TAVOLI.items():
            self._pianta(d, x, self.PAV, random.Random(x), 600)
        # macchie d'inchiostro blu su una foglia (indizio)
        mx, my = self.MACCHIE
        self._foglia(d, mx - 80, my + 80, 240, -40, (100, 176, 96))
        for dx, dy, r in ((0, 0, 14), (34, -26, 9), (60, -50, 12), (-12, 18, 6), (80, -64, 5)):
            d.ellipse([mx + dx - r, my + dy - r, mx + dx + r, my + dy + r], fill=(30, 40, 120, 255))
        # porte
        for x0 in (20, w - 250):
            d.rounded_rectangle([x0, 300, x0 + 230, self.PAV], 14, fill=(70, 100, 80, 255), outline=INK, width=8)
            d.ellipse([x0 + 55, 420, x0 + 175, 540], fill=(30, 30, 60, 255), outline=(220, 230, 220, 255), width=8)
        return img, mask

    def _davanti(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        rng = random.Random(8)
        for x in (200, 1200, 2150, 3150):
            for k in range(9):
                self._foglia(d, x + rng.uniform(-60, 60), h + 40, rng.uniform(180, 300), -90 + rng.uniform(-60, 60),
                             rng.choice([(50, 110, 60), (70, 140, 70)]))
        return img

    def _lampada(self):
        img = Image.new("RGBA", (200, 420), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.line([100, 0, 100, 250], fill=(60, 60, 60, 255), width=5)
        for k in range(5):
            d.ellipse([60 + k * 16, 250 + (k % 2) * 30, 80 + k * 16, 270 + (k % 2) * 30], fill=(255, 240, 150, 255), outline=INK, width=3)
        return img


class Teatrino:
    """Il teatrino delle marionette: velluto cremisi, palco con sipario, poltroncine e oblò in alto."""
    WW, HH = 3300, 1920
    PAV = 1560
    SEDUTI = 1385
    CORRIDOIO = 1790
    TAVOLI = {"A": 650, "B": 1700, "C": 2750}   # grammofono, palco, poltroncina di Tomo
    BORTOLO = 2950
    BANCONE = 2950
    FINESTRE = [650, 2750]
    LAMPADE = [1100, 2300]
    PALCO = (1150, 2250, 1180)   # x0, x1, quota del piano del palco

    def __init__(self, gomma=True):
        self.parete, self.mask = self._parete()
        self.primo_piano = self._davanti()
        self.lampada = self._lampada()
        if gomma:
            import stile
            self.parete = stile.gomma(self.parete, 1.3, forza=0.8, lucido=0.6)
            self.primo_piano = stile.gomma(self.primo_piano, 1.3, forza=0.9, lucido=0.8)
            self.lampada = stile.gomma(self.lampada, 0.8)

    @staticmethod
    def _poltroncina(d, x, base, s=1.0):
        w = 150 * s
        d.rounded_rectangle([x - w, base - 330 * s, x + w, base - 120 * s], 50, fill=(170, 30, 50, 255), outline=INK, width=7)
        for k in (-1, 0, 1):
            d.line([x + k * w * 0.5, base - 300 * s, x + k * w * 0.5, base - 150 * s], fill=(130, 20, 36, 255), width=5)
        d.rounded_rectangle([x - w - 20, base - 150 * s, x + w + 20, base - 60 * s], 26, fill=(190, 40, 60, 255), outline=INK, width=7)
        for sx in (-1, 1):
            d.rectangle([x + sx * (w - 10) - 12, base - 70 * s, x + sx * (w - 10) + 12, base], fill=(200, 160, 70, 255), outline=INK, width=5)

    def _parete(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (120, 20, 40, 255))
        d = ImageDraw.Draw(img)
        mask = Image.new("L", (w, h), 255)
        md = ImageDraw.Draw(mask)
        # velluto a pieghe verticali
        for x in range(0, w, 90):
            d.rectangle([x, 60, x + 44, self.PAV], fill=(140, 28, 50, 255))
            d.line([x + 44, 60, x + 44, self.PAV], fill=(96, 14, 30, 255), width=5)
        d.rectangle([0, 0, w, 70], fill=(60, 14, 26, 255))
        d.rectangle([0, 60, w, 100], fill=(210, 170, 80, 255), outline=INK, width=6)
        # oblò in alto
        for x in self.FINESTRE:
            md.ellipse([x - 170, 250, x + 170, 590], fill=0)
            d.ellipse([x - 190, 230, x + 190, 610], outline=(210, 170, 80, 255), width=24)
            d.ellipse([x - 200, 220, x + 200, 620], outline=INK, width=6)
        # boiserie in basso
        d.rectangle([0, 1180, w, self.PAV], fill=(100, 50, 30, 255))
        for x in range(0, w, 300):
            d.rounded_rectangle([x + 30, 1220, x + 270, self.PAV - 40], 14, outline=(150, 90, 50, 255), width=6)
        d.rectangle([0, 1165, w, 1195], fill=(210, 170, 80, 255), outline=INK, width=6)
        # pavimento: moquette rossa con passatoia
        d.rectangle([0, self.PAV, w, h], fill=(110, 30, 40, 255))
        d.rectangle([0, 1680, w, 1860], fill=(150, 40, 56, 255))
        for y in (1680, 1860):
            d.line([0, y, w, y], fill=(210, 170, 80, 255), width=8)
        # palco
        x0, x1, yp = self.PALCO
        d.rectangle([x0 - 40, 140, x1 + 40, yp], fill=(30, 14, 30, 255))
        # fondale con luna e stelle di cartone
        d.ellipse([x1 - 300, 300, x1 - 160, 440], fill=(250, 230, 150, 255), outline=INK, width=6)
        for sx, sy in ((x0 + 120, 330), (x0 + 330, 260), (x0 + 520, 380), (x1 - 420, 520)):
            d.regular_polygon((sx, sy, 26), 5, fill=(250, 220, 110, 255), outline=INK)
        # una marionetta appesa ai fili, ferma al centro del palco
        mx = (x0 + x1) // 2
        for dx in (-50, 0, 50):
            d.line([mx + dx, 140, mx + dx * 0.6, 760], fill=(220, 220, 220, 255), width=2)
        d.rectangle([mx - 90, 130, mx + 90, 150], fill=(150, 100, 50, 255), outline=INK, width=4)
        d.ellipse([mx - 50, 700, mx + 50, 800], fill=(240, 210, 170, 255), outline=INK, width=6)
        d.rounded_rectangle([mx - 60, 800, mx + 60, 990], 20, fill=(60, 90, 160, 255), outline=INK, width=6)
        d.line([mx - 30, 990, mx - 40, 1120], fill=INK, width=14)
        d.line([mx + 30, 990, mx + 40, 1120], fill=INK, width=14)
        d.ellipse([mx - 24, 740, mx - 10, 754], fill=INK)
        d.ellipse([mx + 10, 740, mx + 24, 754], fill=INK)
        # tende rosse ai lati, raccolte
        for lato in (-1, 1):
            xe = x0 if lato < 0 else x1
            pts = [(xe - lato * 0, 140), (xe + lato * 260, 140), (xe + lato * 120, 700), (xe + lato * 170, yp), (xe, yp)]
            d.polygon(pts, fill=(200, 30, 50, 255), outline=INK)
            d.line(pts + [pts[0]], fill=INK, width=7)
            for k in (60, 130, 200):
                d.line([xe + lato * k, 150, xe + lato * (k * 0.5 + 20), 700, xe + lato * (k * 0.6 + 40), yp - 10],
                       fill=(150, 20, 36, 255), width=6)
            d.ellipse([xe + lato * 100 - 30, 680, xe + lato * 100 + 30, 740], fill=(230, 190, 80, 255), outline=INK, width=5)
        # arco d'oro e insegna
        d.rounded_rectangle([x0 - 70, 110, x1 + 70, 180], 20, fill=(220, 180, 80, 255), outline=INK, width=7)
        d.text(((x0 + x1) // 2, 146), "TEATRINO", font=_font_tit(54), fill=(120, 20, 40, 255), anchor="mm")
        # piano del palco
        d.rectangle([x0 - 80, yp, x1 + 80, yp + 60], fill=(160, 100, 50, 255), outline=INK, width=7)
        d.rectangle([x0 - 80, yp + 60, x1 + 80, self.PAV], fill=(120, 70, 36, 255), outline=INK, width=7)
        for k in range(6):
            xx = x0 - 20 + k * (x1 - x0 + 40) / 5
            d.ellipse([xx - 18, yp + 10, xx + 18, yp + 46], fill=(255, 230, 140, 255), outline=INK, width=4)
        # poltroncina di Tomo
        self._poltroncina(d, self.TAVOLI["C"], self.SEDUTI + 30)
        # porte
        for x0_ in (20, w - 250):
            d.rounded_rectangle([x0_, 300, x0_ + 230, self.PAV], 14, fill=(90, 30, 40, 255), outline=INK, width=8)
            d.ellipse([x0_ + 170, 900, x0_ + 200, 930], fill=(220, 180, 80, 255), outline=INK, width=4)
        img.putalpha(mask)
        return img, mask

    def _davanti(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        # schienali delle poltroncine della prima fila, di spalle
        for x in (300, 1000, 2400, 3050):
            d.rounded_rectangle([x - 170, h - 170, x + 170, h + 60], 60, fill=(160, 26, 46, 255), outline=INK, width=8)
            d.line([x - 120, h - 120, x + 120, h - 120], fill=(120, 18, 34, 255), width=6)
        return img

    def _lampada(self):
        img = Image.new("RGBA", (200, 420), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.line([100, 0, 100, 220], fill=(160, 120, 50, 255), width=6)
        d.ellipse([40, 210, 160, 260], fill=(220, 180, 80, 255), outline=INK, width=5)
        for k, xx in enumerate((50, 100, 150)):
            d.line([xx, 260, xx, 300], fill=(160, 120, 50, 255), width=5)
            d.ellipse([xx - 16, 296, xx + 16, 340], fill=(255, 240, 170, 255), outline=INK, width=4)
        return img


def _font_tit(size):
    import os
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "font", "AbrilFatface-Regular.ttf"), size)


class Osservatorio:
    """La carrozza osservatorio: cupola di vetro a spicchi, la grande mappa del cielo e il telescopio d'ottone.
    Sull'oculare del telescopio c'è una ditata d'inchiostro blu (l'indizio dell'Episodio 7)."""
    WW, HH = 3300, 1920
    PAV = 1560
    SEDUTI = 1385
    CORRIDOIO = 1790
    TAVOLI = {"A": 700, "B": 1650, "C": 2650}   # Lente, mappa, telescopio
    BORTOLO = 2950
    BANCONE = 2950
    FINESTRE = [700, 1650, 2600]
    LAMPADE = [1150, 2150]
    MAPPA = (1650, 820)          # centro della mappa del cielo
    OCULARE = (2470, 1250)       # dove si guarda nel telescopio

    def __init__(self, gomma=True):
        self.parete, self.mask = self._parete()
        self.primo_piano = self._davanti()
        self.lampada = self._lampada()
        if gomma:
            import stile
            self.parete = stile.gomma(self.parete, 1.3, forza=0.8, lucido=0.6)
            self.primo_piano = stile.gomma(self.primo_piano, 1.3, forza=0.9, lucido=0.8)
            self.lampada = stile.gomma(self.lampada, 0.8)

    @staticmethod
    def stella(d, x, y, r, fill, outline=INK, width=4):
        pts = []
        for i in range(10):
            a = math.radians(-90 + 36 * i)
            rr = r if i % 2 == 0 else r * 0.42
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        d.polygon(pts, fill=fill, outline=outline)
        if width:
            d.line(pts + [pts[0]], fill=outline, width=width)

    def _parete(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (40, 46, 90, 255))
        d = ImageDraw.Draw(img)
        mask = Image.new("L", (w, h), 255)
        md = ImageDraw.Draw(mask)
        # cupola di vetro: tutto il cielo in alto è trasparente
        md.rectangle([0, 60, w, 1060], fill=0)
        img.putalpha(mask)
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.rectangle([0, 0, w, 70], fill=(30, 34, 60, 255))
        # spicchi d'argento della cupola
        for x in range(0, w + 1, 330):
            d.line([x, 60, x + (x - w / 2) * 0.08, 1060], fill=(200, 206, 226, 255), width=14)
        for y in (330, 700):
            d.line([0, y, w, y], fill=(200, 206, 226, 255), width=10)
        img.alpha_composite(ov)
        d = ImageDraw.Draw(img)
        # parete bassa blu notte con stelline d'argento
        d.rectangle([0, 1060, w, self.PAV], fill=(36, 40, 86, 255))
        rng = random.Random(4)
        for _ in range(60):
            x, y = rng.randrange(w), rng.randrange(1100, self.PAV - 20)
            self.stella(d, x, y, rng.randint(6, 12), (200, 206, 226, 255), width=0)
        d.rectangle([0, 1045, w, 1075], fill=(200, 206, 226, 255), outline=INK, width=6)
        # pavimento di legno scuro con la rosa dei venti
        d.rectangle([0, self.PAV, w, h], fill=(70, 50, 50, 255))
        for x in range(0, w, 140):
            d.line([x, self.PAV, x - 90, h], fill=(50, 36, 36, 255), width=5)
        # mappa del cielo, appesa davanti al vetro
        mx, my = self.MAPPA
        d.line([mx - 300, 60, mx - 300, my - 280], fill=(200, 206, 226, 255), width=6)
        d.line([mx + 300, 60, mx + 300, my - 280], fill=(200, 206, 226, 255), width=6)
        d.rounded_rectangle([mx - 360, my - 290, mx + 360, my + 290], 20, fill=(20, 30, 70, 255), outline=(214, 180, 90, 255), width=16)
        d.rounded_rectangle([mx - 372, my - 302, mx + 372, my + 302], 24, outline=INK, width=6)
        rng = random.Random(9)
        pts = [(mx - 250, my - 150), (mx - 120, my - 200), (mx, my - 90), (mx + 130, my - 170), (mx + 250, my - 60),
               (mx + 170, my + 120), (mx - 60, my + 170), (mx - 220, my + 80)]
        d.line(pts + [pts[0]], fill=(120, 140, 200, 255), width=4)
        for x, y in pts:
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(250, 230, 150, 255), outline=INK, width=3)
        for _ in range(30):
            x, y = mx + rng.randint(-320, 320), my + rng.randint(-250, 250)
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(220, 220, 240, 255))
        # i buchi a stella già fatti con il punzone (come sui biglietti)
        for x, y in ((mx - 160, my + 20), (mx + 60, my + 60), (mx + 220, my - 200)):
            self.stella(d, x, y, 26, (8, 8, 16, 255), outline=(214, 180, 90, 255), width=3)
        d.text((mx, my + 240), "CIELO DI FONDOVALLE", font=_font_tit(40), fill=(214, 180, 90, 255), anchor="mm")
        # telescopio d'ottone su colonna, puntato verso la cupola
        tx = self.TAVOLI["C"]
        d.polygon([(tx - 140, self.PAV + 40), (tx + 140, self.PAV + 40), (tx + 60, 1300), (tx - 60, 1300)], fill=(90, 70, 60, 255), outline=INK)
        d.line([(tx - 140, self.PAV + 40), (tx + 140, self.PAV + 40), (tx + 60, 1300), (tx - 60, 1300), (tx - 140, self.PAV + 40)], fill=INK, width=7)
        d.ellipse([tx - 60, 1230, tx + 60, 1330], fill=(200, 160, 80, 255), outline=INK, width=7)
        ang = math.radians(-35)
        L = 760
        ax, ay = tx, 1270
        def tubo(r0, r1, l0, l1, col):
            ca, sa = math.cos(ang), math.sin(ang)
            nx, ny = -sa, ca
            p = [(ax + ca * l0 + nx * r0, ay + sa * l0 + ny * r0), (ax + ca * l1 + nx * r1, ay + sa * l1 + ny * r1),
                 (ax + ca * l1 - nx * r1, ay + sa * l1 - ny * r1), (ax + ca * l0 - nx * r0, ay + sa * l0 - ny * r0)]
            d.polygon(p, fill=col, outline=INK)
            d.line(p + [p[0]], fill=INK, width=7)
        tubo(70, 110, -60, L, (210, 168, 84, 255))
        tubo(116, 116, L - 40, L + 10, (180, 140, 60, 255))
        tubo(40, 50, -260, -60, (190, 150, 70, 255))
        # oculare con la ditata d'inchiostro blu
        ox_, oy_ = self.OCULARE
        d.ellipse([ox_ - 44, oy_ - 44, ox_ + 44, oy_ + 44], fill=(150, 190, 220, 255), outline=INK, width=7)
        for dx, dy, r in ((-8, 4, 16), (12, -10, 10), (4, 18, 7)):
            d.ellipse([ox_ + dx - r, oy_ + dy - r, ox_ + dx + r, oy_ + dy + r], fill=(30, 40, 130, 255))
        # porte
        for x0_ in (20, w - 250):
            d.rounded_rectangle([x0_, 1080, x0_ + 230, self.PAV], 14, fill=(50, 56, 100, 255), outline=INK, width=8)
            d.ellipse([x0_ + 170, 1300, x0_ + 200, 1330], fill=(200, 206, 226, 255), outline=INK, width=4)
        return img, mask

    def _davanti(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        # ringhiera d'argento in primo piano
        for x in range(0, w, 260):
            d.rounded_rectangle([x - 10, h - 200, x + 10, h + 20], 6, fill=(190, 196, 220, 255), outline=INK, width=5)
        d.rounded_rectangle([-20, h - 214, w + 20, h - 188], 12, fill=(200, 206, 226, 255), outline=INK, width=6)
        return img

    def _lampada(self):
        img = Image.new("RGBA", (200, 420), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.line([100, 0, 100, 240], fill=(200, 206, 226, 255), width=4)
        d.ellipse([60, 230, 140, 310], fill=(255, 240, 180, 255), outline=INK, width=5)
        for k in range(4):
            a = math.radians(45 + k * 90)
            d.line([100 + 46 * math.cos(a), 270 + 46 * math.sin(a), 100 + 70 * math.cos(a), 270 + 70 * math.sin(a)], fill=(255, 240, 180, 255), width=5)
        return img


class VagonePostale:
    """Il vagone postale: casellari pieni di lettere, sacchi della posta, finestrini a ghigliottina e luci verdi."""
    WW, HH = 3300, 1920
    PAV = 1560
    SEDUTI = 1385
    CORRIDOIO = 1790
    TAVOLI = {"A": 700, "B": 1650, "C": 2650}   # casellario, bancone di smistamento, sacchi
    BORTOLO = 2950
    BANCONE = 2950
    FINESTRE = [650, 2650]
    LAMPADE = [1150, 2150]
    SACCHI = 2650

    def __init__(self, gomma=True):
        self.parete, self.mask = self._parete()
        self.primo_piano = self._davanti()
        self.lampada = self._lampada()
        if gomma:
            import stile
            self.parete = stile.gomma(self.parete, 1.3, forza=0.8, lucido=0.6)
            self.primo_piano = stile.gomma(self.primo_piano, 1.3, forza=0.9, lucido=0.8)
            self.lampada = stile.gomma(self.lampada, 0.8)

    @staticmethod
    def busta(d, x, y, w, h, col=(246, 236, 210, 255), ang=0):
        d.rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=col, outline=INK, width=3)
        d.line([(x - w / 2, y - h / 2), (x, y + h * 0.1), (x + w / 2, y - h / 2)], fill=INK, width=3)

    @staticmethod
    def sacco(d, x, base, s=1.0):
        w, h = 170 * s, 260 * s
        d.polygon([(x - w * 0.8, base), (x - w, base - h * 0.5), (x - w * 0.5, base - h), (x + w * 0.5, base - h),
                   (x + w, base - h * 0.5), (x + w * 0.8, base)], fill=(190, 160, 110, 255), outline=INK)
        d.line([(x - w * 0.8, base), (x - w, base - h * 0.5), (x - w * 0.5, base - h), (x + w * 0.5, base - h),
                (x + w, base - h * 0.5), (x + w * 0.8, base), (x - w * 0.8, base)], fill=INK, width=7)
        d.ellipse([x - w * 0.35, base - h - 30 * s, x + w * 0.35, base - h + 20 * s], fill=(170, 140, 90, 255), outline=INK, width=6)
        d.text((x, base - h * 0.45), "POSTA", font=_font_tit(int(48 * s)), fill=(150, 40, 40, 255), anchor="mm")

    def _parete(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (60, 86, 70, 255))
        d = ImageDraw.Draw(img)
        mask = Image.new("L", (w, h), 255)
        md = ImageDraw.Draw(mask)
        d.rectangle([0, 0, w, 90], fill=(40, 56, 46, 255))
        d.rectangle([0, 80, w, 110], fill=(190, 150, 80, 255), outline=INK, width=6)
        # finestrini a ghigliottina
        for x in self.FINESTRE:
            md.rounded_rectangle([x - 230, 260, x + 230, 900], 40, fill=0)
            d.rounded_rectangle([x - 250, 240, x + 250, 920], 50, outline=(120, 80, 40, 255), width=26)
            d.rounded_rectangle([x - 262, 228, x + 262, 932], 56, outline=INK, width=6)
            d.line([x - 240, 580, x + 240, 580], fill=(120, 80, 40, 255), width=18)
        # casellario centrale pieno di lettere
        cx0, cx1, cy0, cy1 = 1050, 2250, 200, 1100
        d.rectangle([cx0 - 30, cy0 - 30, cx1 + 30, cy1 + 30], fill=(130, 84, 44, 255), outline=INK, width=8)
        rng = random.Random(12)
        nc, nr = 8, 6
        cw, ch = (cx1 - cx0) / nc, (cy1 - cy0) / nr
        for i in range(nc):
            for j in range(nr):
                x0, y0 = cx0 + i * cw, cy0 + j * ch
                d.rectangle([x0 + 6, y0 + 6, x0 + cw - 6, y0 + ch - 6], fill=(60, 36, 20, 255), outline=(90, 56, 30, 255), width=4)
                for k in range(rng.randint(0, 3)):
                    col = rng.choice([(246, 236, 210, 255), (230, 220, 250, 255), (250, 220, 200, 255), (220, 240, 220, 255)])
                    self.busta(d, x0 + cw / 2 + rng.randint(-14, 14), y0 + ch - 34 - k * 12, cw * 0.6, ch * 0.45, col)
                d.rectangle([x0 + cw / 2 - 30, y0 + 10, x0 + cw / 2 + 30, y0 + 26], fill=(230, 210, 150, 255))
        # bancone di smistamento
        bx = self.TAVOLI["B"]
        d.rectangle([bx - 520, 1300, bx + 520, 1350], fill=(170, 110, 60, 255), outline=INK, width=7)
        d.rectangle([bx - 500, 1350, bx + 500, self.PAV], fill=(130, 84, 44, 255), outline=INK, width=7)
        for x in range(int(bx - 500), int(bx + 500), 200):
            d.rectangle([x + 20, 1380, x + 180, self.PAV - 30], outline=(100, 64, 34, 255), width=5)
        for k, x in enumerate((bx - 380, bx - 200, bx + 120, bx + 330)):
            self.busta(d, x, 1285, 110, 60, ang=0)
        # timbro e cuscinetto sul bancone
        d.rectangle([bx + 180, 1270, bx + 260, 1300], fill=(40, 40, 120, 255), outline=INK, width=4)
        # boiserie
        d.rectangle([0, 1160, w, 1190], fill=(190, 150, 80, 255), outline=INK, width=6)
        # pavimento a listoni
        d.rectangle([0, self.PAV, w, h], fill=(120, 84, 56, 255))
        for x in range(0, w, 150):
            d.line([x, self.PAV, x - 90, h], fill=(90, 60, 40, 255), width=5)
        # sacchi della posta
        for k, (dx, s) in enumerate(((-160, 1.0), (60, 1.15), (230, 0.9))):
            self.sacco(d, self.SACCHI + dx, self.PAV + 30 - k * 4, s)
        # porte
        for x0_ in (20, w - 250):
            d.rounded_rectangle([x0_, 300, x0_ + 230, self.PAV], 14, fill=(70, 100, 80, 255), outline=INK, width=8)
            d.ellipse([x0_ + 170, 900, x0_ + 200, 930], fill=(190, 150, 80, 255), outline=INK, width=4)
        img.putalpha(mask)
        return img, mask

    def _davanti(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        rng = random.Random(21)
        for _ in range(14):
            x = rng.randrange(0, w)
            self.busta(d, x, h - rng.randint(20, 90), 130, 74, rng.choice([(246, 236, 210, 255), (230, 220, 250, 255)]))
        return img

    def _lampada(self):
        img = Image.new("RGBA", (200, 420), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.line([100, 0, 100, 230], fill=(40, 40, 40, 255), width=5)
        d.pieslice([30, 200, 170, 330], 180, 360, fill=(60, 130, 80, 255), outline=INK, width=5)
        d.ellipse([84, 254, 116, 286], fill=(255, 240, 170, 255), outline=INK, width=3)
        return img


class VagoneGiocattoli:
    """Il vagone dei giocattoli: carta da parati a righe, mensole piene di giocattoli, cavallo a dondolo e un trenino sul pavimento."""
    WW, HH = 3300, 1920
    PAV = 1560
    SEDUTI = 1385
    CORRIDOIO = 1790
    TAVOLI = {"A": 700, "B": 1650, "C": 2650}
    BORTOLO = 2950
    BANCONE = 2950
    FINESTRE = [1650]
    LAMPADE = [1000, 2300]

    def __init__(self, gomma=True):
        self.parete, self.mask = self._parete()
        self.primo_piano = self._davanti()
        self.lampada = self._lampada()
        if gomma:
            import stile
            self.parete = stile.gomma(self.parete, 1.3, forza=0.8, lucido=0.6)
            self.primo_piano = stile.gomma(self.primo_piano, 1.3, forza=0.9, lucido=0.8)
            self.lampada = stile.gomma(self.lampada, 0.8)

    @staticmethod
    def _cubo(d, x, y, s, col, lett):
        d.rounded_rectangle([x - s, y - 2 * s, x + s, y], 10, fill=col, outline=INK, width=6)
        d.text((x, y - s), lett, font=_font_tit(int(s * 1.3)), fill=(255, 255, 255, 255), anchor="mm")

    def _parete(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (250, 220, 200, 255))
        d = ImageDraw.Draw(img)
        mask = Image.new("L", (w, h), 255)
        md = ImageDraw.Draw(mask)
        for x in range(0, w, 120):
            d.rectangle([x, 90, x + 60, self.PAV], fill=(244, 196, 180, 255))
        d.rectangle([0, 0, w, 90], fill=(120, 60, 80, 255))
        d.rectangle([0, 80, w, 110], fill=(230, 180, 90, 255), outline=INK, width=6)
        # finestrino tondo centrale
        x = self.FINESTRE[0]
        md.ellipse([x - 220, 220, x + 220, 660], fill=0)
        d.ellipse([x - 245, 195, x + 245, 685], outline=(230, 180, 90, 255), width=26)
        d.ellipse([x - 258, 182, x + 258, 698], outline=INK, width=6)
        # mensole con giocattoli
        rng = random.Random(30)
        for (x0, x1) in ((140, 1250), (2050, 3160)):
            for yy in (520, 900):
                d.rectangle([x0, yy, x1, yy + 30], fill=(170, 110, 70, 255), outline=INK, width=6)
                xx = x0 + 70
                while xx < x1 - 80:
                    kind = rng.choice(["cubo", "palla", "orso", "trottola"])
                    if kind == "cubo":
                        self._cubo(d, xx, yy, 44, rng.choice([(220, 80, 80, 255), (80, 140, 220, 255), (90, 170, 90, 255)]), rng.choice("ABCT"))
                        xx += 130
                    elif kind == "palla":
                        d.ellipse([xx - 50, yy - 100, xx + 50, yy], fill=(250, 200, 70, 255), outline=INK, width=6)
                        d.arc([xx - 50, yy - 100, xx + 50, yy], 200, 340, fill=(220, 80, 80, 255), width=14)
                        xx += 140
                    elif kind == "orso":
                        d.ellipse([xx - 60, yy - 110, xx + 60, yy], fill=(180, 130, 80, 255), outline=INK, width=6)
                        d.ellipse([xx - 46, yy - 190, xx + 46, yy - 96], fill=(180, 130, 80, 255), outline=INK, width=6)
                        for sx in (-1, 1):
                            d.ellipse([xx + sx * 40 - 18, yy - 200, xx + sx * 40 + 18, yy - 164], fill=(180, 130, 80, 255), outline=INK, width=5)
                            d.ellipse([xx + sx * 18 - 6, yy - 156, xx + sx * 18 + 6, yy - 144], fill=INK)
                        d.ellipse([xx - 12, yy - 130, xx + 12, yy - 114], fill=INK)
                        xx += 160
                    else:
                        d.polygon([(xx - 55, yy - 70), (xx + 55, yy - 70), (xx, yy)], fill=(150, 90, 200, 255), outline=INK)
                        d.line([(xx - 55, yy - 70), (xx + 55, yy - 70), (xx, yy), (xx - 55, yy - 70)], fill=INK, width=6)
                        d.rectangle([xx - 8, yy - 110, xx + 8, yy - 70], fill=(150, 90, 200, 255), outline=INK, width=4)
                        xx += 140
        # carillon sotto il finestrino
        cx = self.FINESTRE[0]
        d.rounded_rectangle([cx - 160, 1180, cx + 160, 1330], 14, fill=(200, 80, 110, 255), outline=INK, width=7)
        d.ellipse([cx - 60, 1110, cx + 60, 1190], fill=(250, 230, 160, 255), outline=INK, width=6)
        d.line([cx, 1040, cx, 1110], fill=INK, width=8)
        d.ellipse([cx - 26, 1000, cx + 26, 1052], fill=(250, 200, 210, 255), outline=INK, width=5)
        # boiserie
        d.rectangle([0, 1340, w, self.PAV], fill=(150, 90, 110, 255))
        d.rectangle([0, 1330, w, 1360], fill=(230, 180, 90, 255), outline=INK, width=6)
        # pavimento a scacchi pastello
        for i, x in enumerate(range(0, w, 160)):
            for j, y in enumerate(range(self.PAV, h, 120)):
                col = (240, 230, 210, 255) if (i + j) % 2 else (200, 220, 230, 255)
                d.rectangle([x, y, x + 160, y + 120], fill=col)
        # binari del trenino giocattolo
        d.line([0, 1640, w, 1640], fill=(140, 140, 150, 255), width=8)
        d.line([0, 1670, w, 1670], fill=(140, 140, 150, 255), width=8)
        for x in range(0, w, 60):
            d.line([x, 1632, x, 1678], fill=(150, 100, 60, 255), width=10)
        # cavallo a dondolo
        hx = self.TAVOLI["C"]
        d.arc([hx - 260, 1340, hx + 260, 1640], 20, 160, fill=(170, 110, 70, 255), width=24)
        d.rounded_rectangle([hx - 150, 1300, hx + 120, 1400], 40, fill=(250, 250, 250, 255), outline=INK, width=7)
        d.polygon([(hx + 90, 1320), (hx + 170, 1180), (hx + 250, 1210), (hx + 200, 1300), (hx + 130, 1360)], fill=(250, 250, 250, 255), outline=INK)
        d.line([(hx + 90, 1320), (hx + 170, 1180), (hx + 250, 1210), (hx + 200, 1300), (hx + 130, 1360)], fill=INK, width=7)
        d.ellipse([hx + 186, 1200, hx + 204, 1218], fill=INK)
        for k in range(5):
            d.ellipse([hx + 120 - k * 14, 1200 + k * 22, hx + 160 - k * 14, 1240 + k * 22], fill=(220, 80, 80, 255), outline=INK, width=4)
        for sx in (-120, -40, 30, 100):
            d.line([(hx + sx, 1390), (hx + sx * 1.2, 1520)], fill=INK, width=18)
        # porte
        for x0_ in (20, w - 250):
            d.rounded_rectangle([x0_, 300, x0_ + 230, self.PAV], 14, fill=(150, 90, 110, 255), outline=INK, width=8)
            d.ellipse([x0_ + 170, 900, x0_ + 200, 930], fill=(230, 180, 90, 255), outline=INK, width=4)
        img.putalpha(mask)
        return img, mask

    def _davanti(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        rng = random.Random(33)
        for x in range(150, w, 520):
            self._cubo(d, x + rng.randint(-60, 60), h + 10, 70, rng.choice([(220, 80, 80, 255), (80, 140, 220, 255), (90, 170, 90, 255), (250, 190, 60, 255)]), rng.choice("FTIC"))
        return img

    def _lampada(self):
        img = Image.new("RGBA", (200, 420), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.line([100, 0, 100, 250], fill=(60, 40, 40, 255), width=4)
        for k, col in enumerate(((250, 120, 120, 255), (120, 180, 250, 255), (250, 220, 100, 255))):
            d.ellipse([40 + k * 40, 240 + (k % 2) * 30, 100 + k * 40, 300 + (k % 2) * 30], fill=col, outline=INK, width=4)
        return img


class Tender:
    """Il tender: il vagone del carbone dietro la locomotiva. Pareti di ferro chiodato, tetto aperto sul buio
    della galleria, una montagna di carbone con la pala, e la porta della locomotiva col bagliore del fuoco."""
    WW, HH = 3300, 1920
    PAV = 1560
    SEDUTI = 1385
    CORRIDOIO = 1790
    TAVOLI = {"A": 700, "B": 1650, "C": 2300}    # porta, centro, mucchio di carbone
    BORTOLO = 2950
    BANCONE = 2950
    FINESTRE = [1100, 2100]
    LAMPADE = [900, 1900]
    CARBONE = (2300, 1300)       # dove spuntano le pagine bruciate

    def __init__(self, gomma=True):
        self.parete, self.mask = self._parete()
        self.primo_piano = self._davanti()
        self.lampada = self._lampada()
        if gomma:
            import stile
            self.parete = stile.gomma(self.parete, 1.3, forza=0.8, lucido=0.6)
            self.primo_piano = stile.gomma(self.primo_piano, 1.3, forza=0.9, lucido=0.8)
            self.lampada = stile.gomma(self.lampada, 0.8)

    def _parete(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (70, 74, 82, 255))
        d = ImageDraw.Draw(img)
        mask = Image.new("L", (w, h), 255)
        md = ImageDraw.Draw(mask)
        # tetto aperto: una striscia di cielo della galleria sopra le pareti
        md.rectangle([0, 0, w, 170], fill=0)
        d.rectangle([0, 160, w, 200], fill=(40, 40, 46, 255), outline=INK, width=6)
        # lamiere chiodate
        for x in range(0, w, 300):
            d.rectangle([x, 200, x + 300, self.PAV], fill=(76, 80, 90, 255) if (x // 300) % 2 else (66, 70, 80, 255), outline=INK, width=5)
            for y in range(240, self.PAV - 20, 90):
                for xx in (x + 24, x + 276):
                    d.ellipse([xx - 9, y - 9, xx + 9, y + 9], fill=(120, 124, 134, 255), outline=INK, width=3)
        # finestrini a oblò
        for x in self.FINESTRE:
            md.ellipse([x - 150, 330, x + 150, 630], fill=0)
            d.ellipse([x - 172, 308, x + 172, 652], outline=(150, 110, 60, 255), width=24)
            d.ellipse([x - 184, 296, x + 184, 664], outline=INK, width=6)
        # porta verso la locomotiva, col bagliore del fuoco
        x0 = w - 300
        d.rounded_rectangle([x0, 330, x0 + 260, self.PAV], 16, fill=(50, 40, 36, 255), outline=INK, width=8)
        d.rounded_rectangle([x0 + 40, 420, x0 + 220, 720], 12, fill=(255, 150, 60, 255), outline=INK, width=6)
        d.rectangle([x0 + 40, 560, x0 + 220, 580], fill=INK)
        d.text((x0 + 130, 290), "LOCOMOTIVA", font=_font_tit(42), fill=(255, 206, 90, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
        # porta verso i vagoni
        d.rounded_rectangle([40, 330, 280, self.PAV], 16, fill=(90, 60, 40, 255), outline=INK, width=8)
        d.ellipse([220, 900, 250, 930], fill=(214, 166, 62, 255), outline=INK, width=4)
        # pavimento di ferro striato
        d.rectangle([0, self.PAV, w, h], fill=(56, 56, 62, 255))
        for x in range(-200, w, 80):
            d.line([x, self.PAV + 20, x + 40, self.PAV + 60], fill=(80, 80, 90, 255), width=8)
            d.line([x + 40, h - 200, x + 80, h - 160], fill=(80, 80, 90, 255), width=8)
        d.line([0, self.PAV, w, self.PAV], fill=INK, width=8)
        # la montagna di carbone
        cx = self.TAVOLI["C"]
        pts = [(cx - 620, self.PAV + 10), (cx - 420, 1180), (cx - 160, 980), (cx + 60, 930), (cx + 300, 1050), (cx + 520, 1250), (cx + 620, self.PAV + 10)]
        d.polygon(pts, fill=(30, 30, 36, 255))
        d.line(pts, fill=INK, width=8)
        rng = random.Random(16)
        for _ in range(140):
            x = rng.randint(cx - 560, cx + 560)
            ytop = 1000 + abs(x - cx - 40) * 0.6
            y = rng.randint(int(ytop), self.PAV - 10)
            r = rng.randint(18, 40)
            d.polygon([(x - r, y), (x - r // 3, y - r), (x + r, y - r // 2), (x + r // 2, y + r // 2)],
                      fill=rng.choice([(40, 40, 48, 255), (54, 54, 64, 255), (24, 24, 30, 255)]), outline=INK)
            d.line([(x - r // 3, y - r), (x + r // 4, y - r // 2)], fill=(110, 110, 130, 255), width=4)
        # pagine bruciacchiate che spuntano dal carbone
        px, py = self.CARBONE
        for k, (dx, dy, a) in enumerate(((-60, 0, -14), (50, 30, 10), (-10, 60, 4))):
            pg = Image.new("RGBA", (160, 200), (0, 0, 0, 0))
            pd = ImageDraw.Draw(pg)
            pd.polygon([(10, 10), (150, 14), (146, 120), (120, 150), (130, 190), (40, 186), (14, 150)], fill=(240, 226, 196, 255), outline=INK)
            pd.line([(120, 150), (130, 190), (40, 186), (14, 150)], fill=(60, 30, 20, 255), width=10)
            for yy in (50, 80, 110):
                pd.line([(30, yy), (126, yy)], fill=(190, 176, 150, 255), width=4)
            pg = pg.rotate(a, expand=True, resample=Image.BICUBIC)
            img.alpha_composite(pg, (px + dx - pg.width // 2, py + dy - pg.height // 2))
        # la pala appoggiata
        d.line([(cx - 700, 1540), (cx - 560, 1060)], fill=(130, 90, 50, 255), width=26)
        d.polygon([(cx - 740, 1560), (cx - 640, 1560), (cx - 660, 1460), (cx - 730, 1450)], fill=(120, 124, 134, 255), outline=INK)
        img.putalpha(mask)
        return img, mask

    def _davanti(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        rng = random.Random(61)
        for x in range(100, w, 380):
            r = rng.randint(50, 80)
            y = h + 20
            d.polygon([(x - r, y), (x - r // 3, y - r), (x + r, y - r // 2), (x + r // 2, y + r // 2)], fill=(30, 30, 36, 255), outline=INK)
        return img

    def _lampada(self):
        img = Image.new("RGBA", (200, 420), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.line([100, 0, 100, 260], fill=(40, 40, 40, 255), width=5)
        d.polygon([(60, 260), (140, 260), (160, 330), (40, 330)], fill=(60, 60, 66, 255), outline=INK)
        d.ellipse([70, 310, 130, 370], fill=(255, 220, 140, 255), outline=INK, width=4)
        return img


class Locomotiva:
    """La cabina della locomotiva: il fondo della caldaia con i manometri, la bocca del forno accesa,
    la grande leva del regolatore, il fischietto, e i finestrini davanti sul buio della galleria."""
    WW, HH = 3300, 1920
    PAV = 1560
    SEDUTI = 1385
    CORRIDOIO = 1790
    TAVOLI = {"A": 700, "B": 1650, "C": 2500}    # porta, forno, leva
    BORTOLO = 2950
    BANCONE = 2950
    FINESTRE = [500, 2850]
    LAMPADE = [1100, 2200]
    LEVA = (2500, 1050)          # dove è appeso il biglietto firmato

    def __init__(self, gomma=True):
        self.parete, self.mask = self._parete()
        self.primo_piano = self._davanti()
        self.lampada = self._lampada()
        if gomma:
            import stile
            self.parete = stile.gomma(self.parete, 1.3, forza=0.8, lucido=0.6)
            self.primo_piano = stile.gomma(self.primo_piano, 1.3, forza=0.9, lucido=0.8)
            self.lampada = stile.gomma(self.lampada, 0.8)

    def _parete(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (52, 40, 40, 255))
        d = ImageDraw.Draw(img)
        mask = Image.new("L", (w, h), 255)
        md = ImageDraw.Draw(mask)
        # cabina di legno scuro e ferro
        d.rectangle([0, 0, w, 150], fill=(30, 24, 24, 255))
        d.rectangle([0, 140, w, 180], fill=(110, 70, 40, 255), outline=INK, width=6)
        for x in self.FINESTRE:
            md.rounded_rectangle([x - 230, 260, x + 230, 700], 40, fill=0)
            d.rounded_rectangle([x - 256, 234, x + 256, 726], 50, outline=(110, 70, 40, 255), width=26)
            d.rounded_rectangle([x - 268, 222, x + 268, 738], 56, outline=INK, width=6)
            d.line([x, 240, x, 720], fill=(110, 70, 40, 255), width=16)
        # fondo della caldaia: grande cerchio di ferro con i rivetti
        cx, cy = self.TAVOLI["B"], 960
        d.ellipse([cx - 640, cy - 640, cx + 640, cy + 640], fill=(40, 70, 58, 255), outline=INK, width=10)
        for k in range(36):
            a = math.radians(k * 10)
            x, y = cx + 600 * math.cos(a), cy + 600 * math.sin(a)
            d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(214, 166, 62, 255), outline=INK, width=3)
        # manometri d'ottone
        for i, (mx, my, r) in enumerate(((cx - 300, 620, 110), (cx, 520, 130), (cx + 300, 620, 110))):
            d.ellipse([mx - r - 18, my - r - 18, mx + r + 18, my + r + 18], fill=(214, 166, 62, 255), outline=INK, width=6)
            d.ellipse([mx - r, my - r, mx + r, my + r], fill=(250, 246, 236, 255), outline=INK, width=4)
            for k in range(9):
                a = math.radians(150 + k * 30)
                d.line([(mx + (r - 22) * math.cos(a), my + (r - 22) * math.sin(a)), (mx + (r - 6) * math.cos(a), my + (r - 6) * math.sin(a))], fill=INK, width=4)
            a = math.radians(200 + i * 70)
            d.line([(mx, my), (mx + (r - 30) * math.cos(a), my + (r - 30) * math.sin(a))], fill=(200, 40, 40, 255), width=8)
            d.ellipse([mx - 12, my - 12, mx + 12, my + 12], fill=INK)
        # tubi d'ottone
        d.line([(cx - 560, 800), (cx - 300, 760), (cx - 300, 730)], fill=(214, 166, 62, 255), width=26)
        d.line([(cx + 560, 800), (cx + 300, 760), (cx + 300, 730)], fill=(214, 166, 62, 255), width=26)
        # bocca del forno con il fuoco
        d.rounded_rectangle([cx - 260, 1060, cx + 260, 1440], 40, fill=(30, 24, 24, 255), outline=INK, width=10)
        d.rounded_rectangle([cx - 210, 1110, cx + 210, 1400], 30, fill=(255, 120, 40, 255), outline=INK, width=6)
        for k in range(7):
            fx = cx - 180 + k * 60
            d.polygon([(fx - 34, 1400), (fx, 1170 + (k % 3) * 40), (fx + 34, 1400)], fill=(255, 210, 80, 255))
        # la leva del regolatore (a destra)
        lx, ly = self.LEVA
        d.rounded_rectangle([lx - 70, 1300, lx + 70, self.PAV], 14, fill=(60, 60, 66, 255), outline=INK, width=6)
        d.line([(lx, 1320), (lx + 140, 900)], fill=(150, 150, 160, 255), width=40)
        d.line([(lx, 1320), (lx + 140, 900)], fill=INK, width=6)
        d.ellipse([lx + 100, 850, lx + 190, 940], fill=(200, 40, 40, 255), outline=INK, width=6)
        # fischietto con la cordicella
        d.line([(cx + 700, 180), (cx + 700, 700)], fill=(230, 220, 200, 255), width=8)
        d.ellipse([cx + 680, 690, cx + 720, 730], fill=(214, 166, 62, 255), outline=INK, width=4)
        # pavimento di assi e lamiera
        d.rectangle([0, self.PAV, w, h], fill=(70, 50, 40, 255))
        for x in range(0, w, 180):
            d.line([x, self.PAV, x, h], fill=(50, 34, 28, 255), width=6)
        d.line([0, self.PAV, w, self.PAV], fill=INK, width=8)
        # porta verso il tender
        d.rounded_rectangle([20, 800, 240, self.PAV], 16, fill=(90, 60, 40, 255), outline=INK, width=8)
        img.putalpha(mask)
        return img, mask

    def _davanti(self):
        w, h = self.WW, self.HH
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rectangle([0, h - 40, w, h], fill=(40, 30, 26, 255))
        return img

    def _lampada(self):
        img = Image.new("RGBA", (200, 420), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.line([100, 0, 100, 240], fill=(40, 40, 40, 255), width=5)
        d.rounded_rectangle([60, 240, 140, 340], 12, fill=(214, 166, 62, 255), outline=INK, width=5)
        d.rectangle([75, 260, 125, 320], fill=(255, 230, 150, 255))
        return img
